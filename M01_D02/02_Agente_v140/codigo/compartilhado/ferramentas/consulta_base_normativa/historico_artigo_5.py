"""Compara as versões do art. 5º de Piracicaba e a eficácia da alteração no TJSP."""

import csv
import hashlib
import json
import re
from datetime import date
from io import BytesIO, StringIO
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .historico_do_artigo import DATA, ENTE, LEI_BASE, copia_confere, ler_data
from .leitura_pdfs_ct import CATALOGO, normalizar
from .publicacao_no_diario import identificar_edicao

PASTA = CATALOGO.parent / "historico_artigo_5"
ADI = "2182503-57.2020.8.26.0000"
ARTIGO = re.compile(r"\b(?:art\.?|artigo)\s*5[º°o]?(?!\w|[-‑]\w)")
BUSCAS = {"ementas.csv", "abreviada.csv", "citacao.csv", "lei.csv", "expressao.csv"}
TEMA = re.compile(r"\b(?:219/(?:08|2008)|409/(?:20|2020)|ipasp|rpps|previdenc\w*|aposentad\w*|pensionistas?)\b")
TRAMITE = {"A depender do julgamento de outra causa, de outro juízo ou declaração incidente", "Alteração de Relator",
           "Ciência Antecipada Intimação Eletrônica", "Ciência de despacho - Prazo - 5 dias", "Distribuição por Sorteio",
           "Documento", "Documentos Juntada", "Expedido Certidão", "Expedido Mandado", "Expedido Termo",
           "Juntada de petição", "Mensagem Eletrônica (e-mail) Juntada", "Parecer - Prazo - 10 Dias",
           "Petição Intermediária Juntada", "Prazo", "Processo Cadastrado", "Publicado em", "Subprocesso Cadastrado",
           "Conclusos para o Relator", "Conclusos para o Relator (Expedido Termo com Conclusão)",
           "Processo encaminhado para a Distribuição de Originários", "Processo encaminhado para o Processamento de Grupos e Câmaras"}


def ler_copia(caminho, sha):
    dados = caminho.read_bytes()
    if not copia_confere(dados, sha, textual=caminho.suffix in {".csv", ".json"}):
        raise ValueError(f"A cópia de {caminho.name} diverge da fonte conferida.")
    return dados


def conferir_indice(data, fichas, documentos, fontes):
    candidatos = set()
    if {f["arquivo"] for f in fichas} != BUSCAS or len(fichas) != len(BUSCAS):
        raise ValueError("O conjunto de pesquisas legislativas está incompleto.")
    for f in fichas:
        url = urlsplit(f["url"])
        q = parse_qs(url.query)
        if (url.hostname != "siave.camarapiracicaba.sp.gov.br" or q.get("Documento") != ["143"]
                or ler_data(q["DataInicial"][0]) > date(2008, 7, 3) or ler_data(q["DataFinal"][0]) < data):
            raise ValueError("O registro da Câmara não cobre a lei, o ente ou a data solicitada.")
        dados = ler_copia(PASTA / f["arquivo"], f["sha256"]).decode("utf-8-sig")
        atos = set()
        for linha in csv.DictReader(StringIO(dados), delimiter=";"):
            if linha["Documento"] != "Lei Complementar" or not linha["Ementa"]:
                raise ValueError("Há um registro legislativo sem identificação.")
            if ler_data(linha["Data"]) <= data and ("Assunto" in q or TEMA.search(normalizar(linha["Ementa"]))):
                atos.add(f"{linha['Numero']}/{linha['Ano']}")
        if f["arquivo"] in {"ementas.csv", "citacao.csv"} and not {"219/2008", "409/2020"} <= atos:
            raise ValueError("A pesquisa não recuperou a lei de origem e a lei que alterou o § 1º.")
        candidatos.update(atos)
        fontes.append(f"Câmara de Piracicaba, {q.get('Assunto', ['ementas de leis complementares'])[0]} — {f['url']}")
    faltam = candidatos - documentos.keys()
    if faltam:
        raise ValueError("Ato localizado que exige leitura antes da conclusão: LC " + ", LC ".join(sorted(faltam)))
    for numero in sorted(candidatos - {"219/2008", "409/2020"}):
        ficha = documentos[numero]
        if not ficha.get("leitura"):
            raise ValueError(f"Falta conferir o alcance da LC {numero}.")
        ler_copia(CATALOGO.parent / ficha["arquivo"], ficha["sha256"])
        fontes.append(f"LC {numero}, conferência dos dispositivos modificados — {ficha['url']}")
    return sorted(candidatos)


def ler_pdf(ficha):
    return PdfReader(BytesIO(ler_copia(CATALOGO.parent / ficha["arquivo"], ficha["sha256"])))


def normalizar_dispositivo(texto):
    texto = normalizar(texto).replace("°", "º")
    # Alguns leitores separam a última palavra do ponto que fecha a frase.
    return re.sub(r'(?<=[^\W\d_])\s+\.(?=$|[\s”"])', ".", texto)


def artigo_cinco(ficha, descricao, fontes):
    achados = []
    for numero, pagina in enumerate(ler_pdf(ficha).pages, 1):
        # As duas versões da lei têm uma coluna. A posição das letras permite
        # reagrupar palavras que a extração simples pode dividir no meio.
        linhas = pagina.extract_text(extraction_mode="layout").splitlines()
        texto = "\n".join(" ".join(linha.split()) for linha in linhas)
        trecho = re.search(r"^Art\. 5[º°]\s+(.+?)(?=^\s*(?:CAPÍTULO|Art\. 6[º°])|\Z)", texto, re.M | re.S)
        if trecho:
            partes = re.split(r"\s*§\s*\d+[º°]\s*", trecho[1].strip())
            if len(partes) == 3 and re.findall(r"§\s*(\d+)[º°]", trecho[1]) == ["1", "2"]:
                achados.append((numero, [normalizar_dispositivo(s) for s in partes]))
    if len(achados) != 1:
        raise ValueError(f"O art. 5º, com caput e dois parágrafos, não foi identificado na {descricao}.")
    pagina, partes = achados[0]
    fontes.append(f"LC 219/2008, art. 5º, {descricao}, p. {pagina} — {ficha['url']}#page={pagina}")
    return partes


def comparar_redacoes(documentos, fontes):
    caput, original, segundo = artigo_cinco(documentos["219/2008"], "redação original", fontes)
    caput_atual, novo, segundo_atual = artigo_cinco(documentos["consolidada"], "compilação", fontes)
    if (caput != caput_atual or segundo != segundo_atual or "dobro da contribuicao" not in caput
            or "guia propria" not in segundo or not re.search(r"emenda constitucional n\.?º\s*41", original)):
        raise ValueError("As versões divergem do histórico conferido do caput ou dos parágrafos.")
    diario = documentos["409/2020"]
    pagina = ler_pdf(diario).pages[0].extract_text() or ""
    publicada, edicao = conferir_texto_do_diario(pagina, novo)
    fontes.append(f"Diário Oficial de Piracicaba, edição {edicao}, p. 1, LC 409/2020 — {diario['url']}#page=1")
    return publicada


def conferir_texto_do_diario(pagina, texto_compilado):
    publicada, edicao, _, _ = identificar_edicao(pagina, ENTE, "Lei complementar 409/2020")
    # O Diário tem várias colunas. A extração simples mantém a ordem do ato.
    texto = normalizar_dispositivo(re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", pagina))
    _, titulo, restante = texto.partition("lei complementar nº 409, de")
    ato, assinatura, _ = restante.partition("prefeitura do municipio de piracicaba, em")
    if not titulo or not assinatura:
        raise ValueError("A página não delimitou o início e o fim da LC 409/2020.")
    if "o § 1º do art. 5º da lei complementar nº 219" not in ato:
        raise ValueError("O art. 1º da LC 409/2020 não identificou o § 1º do art. 5º da LC 219/2008.")
    paragrafo = re.search(r'art\. 5º\s*[.…]+\s*§ 1º (.+?\.)[”"]\s*\(nr\)', ato)
    if not paragrafo:
        raise ValueError("A leitura do Diário não delimitou o texto completo do § 1º do art. 5º.")
    redacao, nota, sufixo = texto_compilado.rpartition(" (redacao dada pela lei complementar nº 409, de 2020)")
    if not nota or sufixo:
        raise ValueError("A compilação não atribuiu o § 1º do art. 5º à LC 409/2020.")
    if redacao != paragrafo[1]:
        raise ValueError(f"O § 1º diverge entre as duas leituras. Diário: {paragrafo[1]} | Compilação: {redacao}")
    clausula = ("art. 2º esta lei complementar entra em vigor na data de sua publicacao, "
                "observado o disposto no § 6º do art. 195 da constituicao federal.")
    if ato[paragrafo.end():].strip() != clausula:
        raise ValueError("O art. 2º do Diário não confirmou a cláusula de vigência e a remissão ao § 6º do art. 195.")
    return publicada, edicao


def conferir_autos(data, cadastro, fontes):
    autos = json.loads(ler_copia(PASTA / "autos_tjsp.json", cadastro["autos_sha256"]))
    agravo = json.loads(ler_copia(PASTA / "agravo_tjsp.json", cadastro["agravo_sha256"]))
    if autos["processo"] != ADI or agravo["processo"] != ADI + "/50000":
        raise ValueError("O número do processo não corresponde à ADI da LC 409/2020.")
    fontes.append(f"TJSP, ADI {ADI}, movimentações — {autos['url']}")
    movimentos = sorted(autos["movimentos"], key=lambda m: m["data"])
    if not movimentos or data > date.fromisoformat(movimentos[-1]["data"]):
        raise ValueError("As movimentações judiciais disponíveis não cobrem a data consultada.")
    liminar = None
    for m in movimentos:
        dia = date.fromisoformat(m["data"])
        if dia > data:
            break
        if m["movimento"] in TRAMITE:
            continue
        efeito = cadastro["despachos_revisados"].get(hashlib.sha256(m["teor"].encode()).hexdigest())
        if m["movimento"] != "Despacho" or not efeito:
            raise ValueError(f"Há um ato judicial de {dia:%d/%m/%Y} cujo efeito exige nova conferência.")
        if efeito == "suspensao_da_lei" and "suspender os efeitos da norma" in m["teor"]:
            liminar = dia
        elif efeito not in {"andamento", "manutencao"}:
            raise ValueError("O alcance do ato judicial precisa ser revisto.")
    if liminar is None:
        raise ValueError("A data antecede a liminar conferida. A eficácia no período anterior exige análise própria.")
    julgamento = re.fullmatch(r"(\d{2}/\d{2}/\d{4}) Julgado NEGARAM PROVIMENTO AO AGRAVO REGIMENTAL\. V\.U\.", agravo["julgamento"])
    if not julgamento:
        raise ValueError("O resultado do agravo exige nova conferência.")
    dia_agravo = ler_data(julgamento[1])
    if dia_agravo <= data:
        fontes.append(f"TJSP, agravo regimental na ADI {ADI} — {agravo['url']}")
    return liminar, dia_agravo


def conferir_artigo_cinco(pergunta, citadas):
    pedido = normalizar(pergunta)
    if not (ARTIGO.search(pedido) and re.search(r"\b(?:vig[eo]|redac|alter|efic|efeito|aplic|revog)\w*", pedido)
            and any(f.startswith(f"PDF [{ENTE}] {lei}, art. ") for f in citadas
                    for lei in (LEI_BASE, "Lei complementar 409/2020"))):
        return {}
    if any((local, uf) != ("piracicaba", "sp") for local, uf in re.findall(r"\b([a-z]+)\s*/\s*([a-z]{2})\b", pedido)):
        return {}
    mencao = re.search(ARTIGO.pattern + r"\s+da\s+(?:lei complementar|lc)\s*(?:n[º°.]?\s*)?(\d+/\d{4})", pedido)
    if mencao and mencao[1] != "219/2008":
        return {}
    if not mencao and re.search(ARTIGO.pattern + r"\s+(?:da|do)\s+(?:ec|emenda|cf|constituicao|decreto|lei)\b", pedido):
        return {}
    if not mencao and not any(f.startswith(f"PDF [{ENTE}] {LEI_BASE}, art. 5, p. ") for f in citadas):
        return {}
    datas = set(DATA.findall(pedido))
    if not datas:
        return {}
    fontes = []
    registro = {"dispositivo": "art. 5º da LC 219/2008", "ente": ENTE, "fontes": fontes}
    try:
        if len(datas) != 1:
            raise ValueError("A pergunta indica mais de uma data para a redação.")
        data = ler_data(datas.pop())
        registro["data_consulta"] = data.isoformat()
        cadastro = json.loads((PASTA / "fontes.json").read_text(encoding="utf-8"))
        publicada = comparar_redacoes(cadastro["documentos"], fontes)
        if data < publicada:
            raise ValueError("A data antecede a publicação da LC 409/2020. Esta conferência cobre a alteração de 2020 e sua suspensão.")
        registro["atos_lidos"] = conferir_indice(data, cadastro["consultas"], cadastro["documentos"], fontes)
        liminar, agravo = conferir_autos(data, cadastro, fontes)
        resumo = (f"Em {data:%d/%m/%Y}, as fontes consultadas sustentam a redação original do art. 5º da LC 219/2008. "
                  "O caput fixa a contribuição municipal no dobro da contribuição dos servidores ativos, inativos e respectivos pensionistas. O § 1º original trata da incidência sobre a parcela dos proventos e "
                  "pensões que supera o limite do RGPS e menciona o art. 5º da EC 41/2003. O § 2º trata do recolhimento "
                  "por guia própria no mês de competência, inclusive quanto ao 13º salário. "
                  f"A LC 409/2020, publicada em {publicada:%d/%m/%Y}, alterou o § 1º. "
                  f"Em {liminar:%d/%m/%Y}, o TJSP suspendeu os efeitos dessa lei na ADI {ADI}.")
        if agravo <= data:
            resumo += f" Em {agravo:%d/%m/%Y}, o Órgão Especial negou provimento ao agravo contra a liminar."
        resumo += (f" Nos andamentos consultados até {data:%d/%m/%Y}, não foi localizada decisão que afastasse a suspensão. "
                   "O art. 5º não discrimina a parcela do ente e a taxa de administração.")
        return {**registro, "resultado": "redacao_original_sustentada", "resumo": resumo}
    except (OSError, ValueError, IndexError, KeyError, TypeError, PdfReadError, csv.Error) as erro:
        motivo = f"Arquivo de evidência ausente: {Path(erro.filename).name}." if isinstance(erro, FileNotFoundError) else str(erro)
        return {**registro, "resultado": "pendente", "motivo": motivo,
                "resumo": f"A redação aplicável do art. 5º na data consultada ficou pendente. {motivo}"}
