"""Confere o caput da taxa do IPASP no texto consolidado e no índice de leis da Câmara."""

import csv
import hashlib
import json
import re
from contextlib import closing
from datetime import date, datetime
from io import BytesIO, StringIO
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from openpyxl import load_workbook
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .composicao_patronal_municipal import MESES_NORMALIZADOS, TETO_DA_TAXA
from .leitura_pdfs_ct import CATALOGO, blocos_do_pdf, normalizar, pesquisar_pdfs

ENTE = "Piracicaba/SP"
LEI_BASE = "Lei complementar 219/2008"
ALTERADORA = "Lei complementar 438/2022"
ARTIGO = r"7[º°o]?\s*[-‑–]?\s*a\b"
ROTULO = "caput do art. 7º-A da LC 219/2008"
PASTA_CAMARA = CATALOGO.parent / "historico_piracicaba"
DATA = re.compile(r"\b(?:\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2} de [a-z]+ de \d{4})\b")
NOME_ARTIGO = rf"(?:art\.|artigo)\s*{ARTIGO}"
TEMA = re.compile(r"\b(?:219(?:/2008|/08|, de)|438(?:/2022|/22|, de)|ipasp|rpps|previdenc\w*|pensionistas?|aposentad\w*)\b")


def copia_confere(dados, sha, *, textual=False):
    if hashlib.sha256(dados).hexdigest() == sha:
        return True
    # O Git pode converter somente as quebras de linha entre Linux e Windows.
    if textual:
        lf = dados.replace(b"\r\n", b"\n")
        return any(hashlib.sha256(versao).hexdigest() == sha for versao in (lf, lf.replace(b"\n", b"\r\n")))
    return False


def ler_data(valor):
    if "/" in valor:
        return datetime.strptime(valor, "%d/%m/%Y").date()
    if " de " in valor:
        dia, mes, ano = valor.split(" de ")
        return date(int(ano), MESES_NORMALIZADOS.index(mes) + 1, int(dia))
    return date.fromisoformat(valor)


def pedido_compativel(pedido):
    lugares = re.findall(r"\b([a-z]+)\s*/\s*([a-z]{2})\b", pedido)
    if any((cidade, uf) != ("piracicaba", "sp") for cidade, uf in lugares):
        return False
    if re.search(r"§|\b(?:paragrafo|inciso)\b", pedido) and "caput" not in pedido:
        return False
    if re.search(NOME_ARTIGO, pedido):
        lei = re.search(rf"{NOME_ARTIGO}\s+da\s+(?:lc|lei complementar)\s+(?:n[º°.]?\s*)?(\d+/\d{{4}})", pedido)
        if lei and lei[1] != LEI_BASE.split()[-1]:
            return False
    return True


def alvo_explicito(pergunta, citadas):
    pedido = normalizar(pergunta)
    if not pedido_compativel(pedido):
        return False
    if not (DATA.search(pedido) and re.search(NOME_ARTIGO, pedido)
            and re.search(r"\b(?:alter|revog|redac|vigen|vigor|efeit)\w*", pedido)):
        return False
    leis = {LEI_BASE, ALTERADORA}
    return any(f.startswith(f"PDF [{ENTE}] {lei}, art. ") for f in citadas for lei in leis) and (
        "219/2008" in pedido or "438/2022" in pedido or "ipasp" in pedido or "piracicaba" in pedido)


def ler_alteradora():
    texto, fontes = pesquisar_pdfs("art. 1", ENTE, ALTERADORA)
    return {f: t for f, _, t in blocos_do_pdf(texto, fontes)}


def data_do_teto_no_quadro(pergunta, apoio, textos):
    """Retoma a data do envio quando a busca de fundamento encontrou o caput da taxa do IPASP."""
    if not apoio or apoio.ente != ENTE or DATA.search(normalizar(pergunta)):
        return ""
    envio = re.fullmatch(r"DRAA de \d{4}, enviado em (\d{2}/\d{2}/\d{4})", apoio.referencia_envio)
    if not envio:
        return ""
    for fonte, texto in textos.items():
        corpo = normalizar(texto)
        if (fonte.startswith(f"PDF [{ENTE}] ") and re.search(NOME_ARTIGO, corpo)
                and TETO_DA_TAXA.search(corpo) and "ipasp" in corpo):
            return envio[1]
    return ""


def trecho_da_alteradora(textos):
    prefixo = f"PDF [{ENTE}] {ALTERADORA}, art. 1, p. "
    for fonte, texto in textos.items():
        if not fonte.startswith(prefixo):
            continue
        corpo = normalizar(texto)
        vinculo = rf"caput do {NOME_ARTIGO} da lei complementar n[º°.]?\s*219, de 0?3 de julho de 2008"
        nova = re.search(rf'{NOME_ARTIGO}\.\s*(a taxa de administracao .*?exercicio financeiro anterior)\.', corpo)
        if nova and re.search(vinculo, corpo) and "passa a vigorar" in corpo:
            return nova[1]
    return ""


def comparar_tetos_do_caput(textos, caput):
    """Vincula o teto da redação anterior à lei citada pela própria alteradora."""
    atual = TETO_DA_TAXA.match(caput.removeprefix("a "))
    if not atual:
        return None
    antecessoras = set()
    for fonte, texto in textos.items():
        if not fonte.startswith(f"PDF [{ENTE}] {ALTERADORA}, art. 1, p. "):
            continue
        corpo = normalizar(texto)
        if caput in corpo:
            antecessoras.update(re.findall(
                rf"caput do {NOME_ARTIGO} da lei complementar n[º°.]?\s*219, de 0?3 de julho de 2008, "
                r"acrescido pela lei complementar n[º°.]?\s*(\d+), (?:de )?\d{1,2} de [a-z]+ de (\d{4}), passa a vigorar", corpo))
    if len(antecessoras) != 1:
        return None
    numero, ano = antecessoras.pop()
    anterior = f"Lei complementar {numero}/{ano}"
    if anterior == ALTERADORA:
        return None
    inclusao = (rf"lei complementar n[º°.]?\s*219, de 0?3 de julho de 2008(?: e suas alteracoes)?,? "
                rf"fica acrescida dos arts?\. {ARTIGO}[^:.;]*:\s*[“\"]?{NOME_ARTIGO}\.\s*a ")
    valores = set()
    for fonte, texto in textos.items():
        if fonte.startswith(f"PDF [{ENTE}] {anterior}, art. "):
            corpo = normalizar(texto)
            for cabecalho in re.finditer(inclusao, corpo):
                teto = TETO_DA_TAXA.match(corpo, cabecalho.end())
                if teto:
                    valores.add(teto[1])
    if len(valores) != 1:
        return None
    return anterior, valores.pop(), atual[1]


def ler_consolidacao():
    with closing(load_workbook(CATALOGO, read_only=True, data_only=True)) as livro:
        linhas = iter(livro["Versões e arquivos"].values)
        campos = next(linhas)
        fichas = [f for linha in linhas if (f := dict(zip(campos, linha)))["Ente"] == ENTE
                  and f["Documento"] == LEI_BASE and f["Natureza da versão"] == "Reprodução consolidada pesquisável"]
    if len(fichas) != 1:
        raise ValueError("A reprodução consolidada da lei não está identificada de forma única.")
    ficha = fichas[0]
    conteudo = (CATALOGO.parent / ficha["Cópia no pacote"]).read_bytes()
    if hashlib.sha256(conteudo).hexdigest() != ficha["SHA-256"]:
        raise ValueError("O PDF consolidado diverge da cópia catalogada.")
    pdf = PdfReader(BytesIO(conteudo))
    if not re.search(r"piracicaba-sp lei complementar n[º°.]? 219, de 3 de julho de 2008", normalizar(pdf.pages[0].extract_text() or "")):
        raise ValueError("O título da lei ou o ente diverge do catálogo.")
    encontrados = []
    for numero, pagina in enumerate(pdf.pages, 1):
        texto = pagina.extract_text() or ""
        for m in re.finditer(rf"^\s*{NOME_ARTIGO}\.?\s+(.+?)(?=\n\s*(?:§|Art\.|Parágrafo único)|\Z)",
                             texto, re.I | re.M | re.S):
            encontrados.append((numero, normalizar(m[1])))
    if len(encontrados) != 1:
        raise ValueError("O PDF não identifica um único caput na lei consolidada.")
    pagina, trecho = encontrados[0]
    fonte = f"Texto consolidado de {ENTE}, {LEI_BASE}, art. 7º-A, p. {pagina} — {ficha['Link do arquivo ou origem']}#page={pagina}"
    return trecho, fonte


def pesquisar_camara(data, publicada):
    """Usa o intervalo do pedido oficial de exportação. A data do índice não define efeitos."""
    fichas = json.loads((PASTA_CAMARA / "consultas.json").read_text(encoding="utf-8"))
    necessarias = {"ementas.csv", "numero_da_lei.csv", "data_da_lei.csv", "dispositivo.csv", "lei_alteradora.csv"}
    if {f["arquivo"] for f in fichas} != necessarias or len(fichas) != len(necessarias):
        raise ValueError("Falta uma das pesquisas da Câmara previstas no acervo.")
    registros = {}
    fontes = []
    data_do_ato = None
    for ficha in fichas:
        url = urlsplit(ficha["url"])
        parametros = parse_qs(url.query)
        if (url.hostname != "siave.camarapiracicaba.sp.gov.br" or parametros.get("Documento") != ["143"]
                or url.path != "/Documentos/Exportar"):
            raise ValueError("A exportação não identifica as leis complementares da Câmara de Piracicaba.")
        inicio = ler_data(parametros["DataInicial"][0])
        fim = ler_data(parametros["DataFinal"][0])
        if inicio > publicada or fim < data:
            raise ValueError(f"O período pesquisado na Câmara ({inicio:%d/%m/%Y} a {fim:%d/%m/%Y}) não cobre a conferência.")
        dados = (PASTA_CAMARA / ficha["arquivo"]).read_bytes()
        if not copia_confere(dados, ficha["sha256"], textual=True):
            raise ValueError("Uma das exportações da Câmara diverge da cópia registrada.")
        linhas = csv.DictReader(StringIO(dados.decode("utf-8-sig")), delimiter=";")
        if not {"Documento", "Numero", "Ano", "Data", "Ementa"}.issubset(linhas.fieldnames or []):
            raise ValueError("A exportação da Câmara não trouxe os campos necessários.")
        termo = parametros.get("Assunto", [""])[0]
        controle = False
        for linha in linhas:
            if linha["Documento"] != "Lei Complementar" or not linha["Ementa"]:
                raise ValueError("Registro legislativo incompleto na Câmara.")
            ementa = normalizar(linha["Ementa"])
            numero = f"{linha['Numero']}/{linha['Ano']}"
            dia = ler_data(linha["Data"])
            if numero == ALTERADORA.split()[-1] and "219/2008" in ementa and re.search(NOME_ARTIGO, ementa):
                if data_do_ato and dia != data_do_ato:
                    raise ValueError("Os registros da Câmara divergem na identificação da lei alteradora.")
                controle = True
                data_do_ato = dia
            elif termo or TEMA.search(ementa):
                registros[(dia, numero)] = linha["Ementa"]
        if ficha["arquivo"] in {"ementas.csv", "numero_da_lei.csv", "dispositivo.csv"} and not controle:
            raise ValueError("A busca não recuperou a própria lei que deu redação ao caput.")
        descricao = f"texto {termo}" if termo else "ementas do período"
        fontes.append(f"Câmara de Piracicaba, leis complementares, {descricao} — {ficha['url']}")
    if data_do_ato > publicada:
        raise ValueError("A data do ato indexado diverge da edição do Diário.")
    candidatos = [f"LC {numero} ({dia:%d/%m/%Y}) — {ementa}" for (dia, numero), ementa
                  in sorted(registros.items()) if data_do_ato <= dia <= data]
    return candidatos, fontes


def conferir_historico(pergunta, textos, publicacao):
    """Limita a inferência ao dispositivo, ao ente e às fontes efetivamente lidos."""
    pedido = normalizar(pergunta)
    pede_artigo = re.search(NOME_ARTIGO, pedido) or "taxa de administracao" in pedido
    datas = set(DATA.findall(pedido))
    if not pedido_compativel(pedido) or not pede_artigo or not datas or not re.search(r"\b(?:vigen|vigor|alter|revog|redac|efeit)\w*", pedido):
        return {}
    caput = trecho_da_alteradora(textos)
    if not alvo_explicito(pergunta, textos) and (not caput or publicacao.get("ente") != ENTE
                                                 or publicacao.get("norma") != ALTERADORA
                                                 or publicacao.get("resultado") != "confirmada"):
        return {}
    resultado = {"ente": ENTE, "dispositivo": ROTULO, "fontes": []}
    try:
        if len(datas) != 1:
            raise ValueError("A pergunta contém mais de uma data de referência.")
        data = ler_data(datas.pop())
        resultado["data_consulta"] = data.isoformat()
        if not caput:
            raise ValueError("O artigo da lei alteradora que identifica o caput precisa ser recuperado.")
        if (publicacao.get("ente"), publicacao.get("norma")) != (ENTE, ALTERADORA):
            raise ValueError("A cláusula temporal da lei que alterou o caput precisa ser identificada.")
        if publicacao.get("resultado") != "confirmada" or not publicacao.get("inicio_efeitos"):
            raise ValueError("A publicação e o início dos efeitos da redação precisam ser comprovados.")
        efeitos = date.fromisoformat(publicacao["inicio_efeitos"])
        if data < efeitos:
            raise ValueError(f"A redação da {ALTERADORA} só produz efeitos a partir de {efeitos:%d/%m/%Y}. "
                             "Identificar a redação anterior exige outra conferência.")
        trecho, fonte = ler_consolidacao()
        resultado["fontes"].append(fonte)
        origem = re.fullmatch(r"(.+?)\.\s*\(redacao dada pela lei complementar n[º°.]?\s*(\d+), de (\d{4})\)", trecho)
        if not origem or origem[1] != caput or f"{origem[2]}/{origem[3]}" != ALTERADORA.split()[-1]:
            raise ValueError("O texto ou a atribuição do caput na versão consolidada diverge da lei alteradora.")
        candidatos, fontes = pesquisar_camara(data, date.fromisoformat(publicacao["data"]))
        resultado["fontes"].extend(fontes)
        resultado["atos_a_conferir"] = candidatos
        if candidatos:
            raise ValueError("A pesquisa identificou ato que exige leitura do dispositivo e de sua cláusula de efeitos: "
                             + "; ".join(candidatos))
        resumo = (f"O texto consolidado atribui o {ROTULO} à LC 438/2022 e reproduz a mesma redação. "
                  f"Nas leis complementares pesquisadas na Câmara de Piracicaba, não foi localizada alteração "
                  f"ou revogação posterior desse caput até {data:%d/%m/%Y}.")
        tetos = comparar_tetos_do_caput(textos, caput)
        if tetos:
            anterior, teto_anterior, teto_atual = tetos
            numero = anterior.removeprefix("Lei complementar ")
            resumo = (f"A redação anterior do {ROTULO}, introduzida pela LC {numero}, previa teto de {teto_anterior}% "
                      f"para a taxa de administração. O teto de {teto_atual}%, fixado pela LC 438/2022, "
                      f"passou a produzir efeitos em {efeitos:%d/%m/%Y} e era o aplicável em {data:%d/%m/%Y}. " + resumo)
            resultado["tetos_comparados"] = {anterior: teto_anterior, ALTERADORA: teto_atual}
        return {**resultado, "resultado": "sem_alteracao_localizada", "resumo": resumo}
    except (OSError, ValueError, KeyError, IndexError, StopIteration, TypeError, ParseError, csv.Error, BadZipFile, PdfReadError) as erro:
        motivo = str(erro)
        if isinstance(erro, FileNotFoundError):
            motivo = f"Arquivo de evidência ausente: {Path(erro.filename).name}."
        return {**resultado, "resultado": "pendente", "motivo": motivo,
                "resumo": f"A conferência histórica do {ROTULO} ficou pendente. {motivo}"}
