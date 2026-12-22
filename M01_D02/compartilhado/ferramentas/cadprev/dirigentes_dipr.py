"""Confere a identificação do ente e da unidade gestora no DIPR completo."""
import io
import os
import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from ..consulta_base_normativa.leitura_pdfs_ct import normalizar
from ..fontes_oficiais.leitura_web import LIMITE_BYTES, baixar, url_oficial

BIMESTRES = ("JAN/FEV", "MAR/ABR", "MAI/JUN", "JUL/AGO", "SET/OUT", "NOV/DEZ")
CNPJ = r"(?:\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\d{14})"
DATA = r"\d{2}/\d{2}/\d{4}"
ERROS_DOCUMENTO = (OSError, ValueError, httpx.HTTPError, PyPdfError)


@dataclass
class EnvioDIPR:
    ano: int
    bimestre: int
    envio: datetime
    fonte: str
    titulares: dict


def campo(bloco, rotulo):
    m = re.search(rf"(?im)^[ \t]*{rotulo}:[ \t]*([^\r\n]+)", bloco)
    if not m:
        return ""
    # Corte apenas no rótulo da próxima coluna. Dois espaços em “Presidente
    # do Conselho” ainda fazem parte do cargo e precisam ser conferidos.
    valor = re.split(r"\s+(?=(?:CPF|CNPJ|Cargo|Data In[ií]cio de Gest[aã]o|E-mail|Telefone|Fax)\s*:)",
                     m[1].strip(), maxsplit=1, flags=re.I)[0]
    if rotulo == "Cargo" and re.match(r"\s*(?:d[oa]s? |vice|adjunt|conselho|comit[eê])", bloco[m.end():], re.I):
        return ""
    return " ".join(valor.split())


def ler_dipr(dados, fonte, cnpj, anos, validar_nome):
    if not dados.startswith(b"%PDF") or len(dados) > LIMITE_BYTES:
        return None
    paginas = PdfReader(io.BytesIO(dados), strict=False).pages
    if not paginas:
        return None
    capa = paginas[0].extract_text(extraction_mode="layout") or ""
    if "demonstrativo de informacoes previdenciarias e repasses" not in normalizar(capa):
        return None
    ente = re.search(r"(?ims)^\s*ENTE\s*$(.*?)^\s*REPRESENTANTE LEGAL DO ENTE\s*$", capa)
    numero = re.search(rf"\bCNPJ:\s*({CNPJ})\b", ente[1], re.I) if ente else None
    periodo = re.search(r"Exerc[ií]cio:\s*(\d{4})\s+Bimestre:\s*([A-Z]{3}/[A-Z]{3})\b", capa, re.I)
    if not numero or re.sub(r"\D", "", numero[1]) != cnpj or not periodo:
        return None
    ano, meses = int(periodo[1]), periodo[2].upper()
    if ano not in anos or meses not in BIMESTRES:
        return None

    # O horário de envio fica no cabeçalho das páginas seguintes. A data
    # de impressão no rodapé não identifica uma retificação.
    bimestre = BIMESTRES.index(meses) + 1
    horario = None
    if len(paginas) > 1:
        cabecalho = paginas[1].extract_text(extraction_mode="layout") or ""
        m = re.search(rf"{meses}\s*-\s*{ano}\s+({DATA}\s+\d{{2}}:\d{{2}}:\d{{2}})", cabecalho, re.I)
        if m:
            horario = datetime.strptime(" ".join(m[1].split()), "%d/%m/%Y %H:%M:%S")
    if not horario:
        bloco = re.split(r"RESPONS[ÁA]VEL PELO ENVIO", capa, flags=re.I)
        m = re.search(rf"(?im)^\s*Data de(?: envio)?\s*:?\s*({DATA})\s*$", bloco[-1]) if len(bloco) > 1 else None
        if not m:
            return None
        horario = datetime.strptime(m[1], "%d/%m/%Y")
    if horario.date() > date.today() or date(ano, 2*bimestre-1, 1) > horario.date():
        return None

    titulares = {}
    secoes = re.split(r"(?im)^\s*(REPRESENTANTE LEGAL DO ENTE|UNIDADE GESTORA DO RPPS|"
                      r"REPRESENTANTE LEGAL DA UNIDADE GESTORA|RESPONS[ÁA]VEL PELO ENVIO)\s*$", capa)
    for titulo, bloco in zip(secoes[1::2], secoes[2::2]):
        papel = {"REPRESENTANTE LEGAL DO ENTE": "prefeito",
                 "REPRESENTANTE LEGAL DA UNIDADE GESTORA": "presidente"}.get(titulo.upper())
        if not papel:
            continue
        cargo = campo(bloco, "Cargo")
        aceito = (r"prefeit[oa](?: municipal)?" if papel == "prefeito" else
                  r"(?:(?:diretor[a]?|superintendente)[ -]+)?president[ea](?: (?:do|da) (?:instituto|autarquia|unidade gestora|rpps)(?: de previdencia(?: municipal)?)?)?")
        nome = validar_nome(campo(bloco, "Nome"))
        if nome and re.fullmatch(aceito, normalizar(cargo)):
            titulares[papel] = (nome, cargo)
    return EnvioDIPR(ano, bimestre, horario, str(fonte), titulares)


def pdfs_no_portal_municipal(cliente, ente):
    """Segue links públicos da prefeitura para Previdência e DIPR, com até três páginas."""
    slug = re.sub(r"[^a-z0-9]", "", normalizar(ente["municipio"]))
    inicio = f"https://www.{slug}.{ente['uf'].lower()}.gov.br"
    fila, visitadas, pdfs = [inicio], set(), []
    for _ in range(3):
        if not fila:
            break
        url = fila.pop(0)
        visitadas.add(url)
        try:
            destino, dados, tipo = baixar(cliente, url)
        except ERROS_DOCUMENTO:
            continue
        if "html" not in tipo:
            continue
        dipr = []
        previdencia = []
        pagina = BeautifulSoup(dados, "html.parser")
        em_dipr = "dipr" in normalizar(" ".join(t.get_text(" ", strip=True) for t in pagina.select("title,h1,h2")))
        for a in pagina.select("a[href]"):
            href = urljoin(destino, a["href"]).split("#")[0]
            if not url_oficial(href) or href in visitadas or href in fila:
                continue
            caminho = urlsplit(href).path.lower()
            rotulo = normalizar(a.get_text(" ", strip=True) + " " + caminho)
            eh_dipr = "dipr" in rotulo or "previdenciarias e repasses" in rotulo
            if caminho.endswith(".pdf") and (eh_dipr or em_dipr):
                pdfs.append(href)
            elif eh_dipr and not caminho.endswith(".pdf"):
                dipr.append(href)
            elif re.search(r"instituto de previdencia|/ipre[a-z]*/?|/previdencia/?$", rotulo):
                previdencia.append(href)
        fila = list(dict.fromkeys([*dipr, *fila, *previdencia]))
    # Os portais frequentemente exibem vários anos. Priorize a referência mais nova.
    def periodo(url):
        anos = re.findall(r"(?:19|20)\d{2}", urlsplit(url).path)
        return max(anos, default="")
    return sorted(dict.fromkeys(pdfs), key=periodo, reverse=True)[:6]


def buscar_dipr(cliente, ente, ano, url, pesquisar, validar_nome, pasta_projeto):
    """Seleciona a competência mais recente localizada e seu último envio."""
    cnpj = ente.get("cnpj", "")
    if not re.fullmatch(r"\d{14}", cnpj):
        return []
    hoje = date.today()
    anos = [ano] if ano else [hoje.year, hoje.year - 1]
    raiz = Path(os.getenv("DIPR_PASTA") or pasta_projeto / "dados" / "dipr")
    candidatos = [p for a in anos for p in sorted((raiz / cnpj / str(a)).glob("*.pdf"))]
    if url:
        candidatos.append(url)
    encontrados = []
    if pesquisar and not url:
        encontrados = pdfs_no_portal_municipal(cliente, ente)
    candidatos.extend(encontrados)
    envios = []
    for candidato in dict.fromkeys(candidatos):
        try:
            if isinstance(candidato, Path):
                if candidato.stat().st_size > LIMITE_BYTES:
                    continue
                dados, fonte = candidato.read_bytes(), str(candidato)
            else:
                fonte, dados, _ = baixar(cliente, candidato)
            item = ler_dipr(dados, fonte, cnpj, anos, validar_nome)
            if item:
                envios.append(item)
        except ERROS_DOCUMENTO:
            continue
    if not envios:
        return []
    def dia_do_envio(item):
        return item.ano, item.bimestre, item.envio.date()
    ultimo_dia = max(map(dia_do_envio, envios))
    recentes = [e for e in envios if dia_do_envio(e) == ultimo_dia]
    ultimo_horario = max(e.envio for e in recentes)
    # Um exemplar sem hora pode ser a retificação do mesmo dia.
    return [e for e in recentes if e.envio == ultimo_horario or e.envio.time() == datetime.min.time()]


def nome_publico(valor):
    palavra = r"[^\W\d_]+(?:[-’'][^\W\d_]+)*"
    if not re.fullmatch(rf"{palavra}(?: {palavra}){{1,10}}", valor):
        return ""
    if re.search(r"\b(?:nao informado|gabinete|presidente|prefeito|municipal|secretaria|representante)\b", normalizar(valor)):
        return ""
    return valor


def prefeito_declarado(envios):
    """Somente envios da competência selecionada podem sustentar esta resposta."""
    if not envios:
        return "DIPR completo do CADPREV · nenhum exemplar correspondente confirmado entre os documentos acessíveis.", [], False
    envio = envios[0]
    periodo = f"{BIMESTRES[envio.bimestre-1]}/{envio.ano}"
    fontes = [f"DIPR {periodo}, envio {item.envio:%d/%m/%Y}, p. 1 — {item.fonte}" for item in envios]
    nomes = {normalizar(item.titulares.get("prefeito", ("", ""))[0]) for item in envios}
    if len(nomes) != 1 or "" in nomes:
        return f"DIPR {periodo} · o envio não confirma um nome único com cargo explícito de prefeito(a).", fontes, False
    nome, cargo = envio.titulares["prefeito"]
    linha = f"DIPR {periodo} · {nome}, {cargo}. Declarado no envio de {envio.envio:%d/%m/%Y}, p. 1."
    return linha, fontes, True


def indicador_prefeito_ibge(cliente, ente):
    slug = re.sub(r"[^a-z0-9]+", "-", normalizar(ente["municipio"])).strip("-")
    url = f"https://www.ibge.gov.br/cidades-e-estados/{ente['uf'].lower()}/{slug}.html"
    origem, dados, _ = baixar(cliente, url)
    html = BeautifulSoup(dados, "html.parser")
    ficha = html.find(id="responseMunicipios", attrs={"data-codigo": str(ente["codigo_ibge"])})
    valores = set()
    for item in ficha.select(".indicador") if ficha else []:
        campo, valor = item.select_one(".ind-label"), item.select_one(".ind-value")
        if campo and valor and normalizar(campo.get_text(" ", strip=True)) in {"prefeito", "prefeita"}:
            ano = valor.find("small")
            if ano:
                periodo = re.fullmatch(r"\[(\d{4})\]", ano.extract().get_text(strip=True))
                nome = nome_publico(valor.get_text(" ", strip=True))
                if nome and periodo:
                    valores.add((nome, int(periodo[1]), origem))
    return valores.pop() if len(valores) == 1 else None
