"""Confere no Diário vinculado à norma o título do ato e a data da edição."""

import hashlib
import re
from contextlib import closing
from datetime import date
from io import BytesIO
from urllib.parse import urldefrag, urlsplit
from zipfile import BadZipFile

from langchain_core.tools import tool
from openpyxl import load_workbook
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .composicao_patronal_municipal import MESES_NORMALIZADOS, datas_de_publicacao
from .leitura_pdfs_ct import CATALOGO, normalizar


DATA_EXTENSO = r"(\d{1,2})(?:º|°)? de (\w+) de\s*(\d{4})"


def extratos_vinculados(ente, norma):
    with closing(load_workbook(CATALOGO, read_only=True, data_only=True)) as livro:
        linhas = iter(livro["Versões e arquivos"].values)
        campos = next(linhas)
        extratos = []
        for valores in linhas:
            ficha = dict(zip(campos, valores))
            if (ficha["Ente"] == ente and ficha["Documento"] == norma
                    and ficha["Natureza da versão"] == "Extrato de páginas do Diário Oficial"):
                extratos.append(ficha)
        return extratos


def ler_pagina(ficha):
    link = ficha["Link do arquivo ou origem"]
    url, fragmento = urldefrag(link)
    folha = re.fullmatch(r"page=([1-9]\d*)", fragmento)
    endereco = urlsplit(url)
    if not (folha and endereco.scheme == "https" and (endereco.hostname or "").endswith(".gov.br")):
        raise ValueError("O catálogo não identifica a página da edição oficial.")
    pagina = int(folha[1])
    caminho = CATALOGO.parent / ficha["Cópia no pacote"]
    if not caminho.is_file():
        raise ValueError("O extrato do Diário Oficial não está disponível nos PDFs locais.")
    conteudo = caminho.read_bytes()
    if hashlib.sha256(conteudo).hexdigest() != ficha["SHA-256"]:
        raise ValueError("A cópia local diverge do extrato catalogado.")
    if str(ficha["Observação da fonte"]).strip() != str(pagina) or ficha["Páginas PDF"] != 1:
        raise ValueError("A correspondência de páginas do extrato requer conferência.")
    texto = PdfReader(BytesIO(conteudo)).pages[0].extract_text() or ""
    return texto, pagina, "extrato local conferido pelo SHA-256 do catálogo"


def data_do_texto(campos):
    dia, mes, ano = campos
    return date(int(ano), MESES_NORMALIZADOS.index(mes) + 1, int(dia))


def identificar_edicao(texto, ente, norma):
    linhas = [normalizar(linha) for linha in texto.splitlines() if linha.strip()]
    municipio, uf = normalizar(ente).rsplit("/", 1)
    cidade = re.escape(municipio)
    cabecalho = "\n".join(linhas[:8])
    numero = re.search(r"\bano\s+[ivxlcdm\d]+\s+n[º°.]\s*([\d.]+)\b", cabecalho)
    local = rf"{cidade},\s*{uf}\s*[•·-]\s*(?:[\w-]+,\s*)?"
    if re.search(rf"municipio de {cidade}\s*[-/]\s*{uf}\b", cabecalho):
        local = rf"(?:{local}|{cidade},\s*)"
    data_edicao = re.search(rf"^{local}{DATA_EXTENSO}\s*$", cabecalho, re.M)
    ato = re.fullmatch(r"(lei complementar|lei ordinaria|decreto(?: municipal)?) ([\d.]+)/(\d{4})", normalizar(norma))
    if not (ato and numero and data_edicao):
        raise ValueError("Cabeçalho, ente ou identificação do ato sem confirmação.")
    tipo = {"lei ordinaria": "lei(?: ordinaria)?", "decreto municipal": "decreto(?: municipal)?"}.get(ato[1], ato[1])
    padrao = rf"{tipo}\s*n[º°.]+\s*([\d.]+),\s*de {DATA_EXTENSO}\.?$"
    titulos = [m for linha in linhas if (m := re.fullmatch(padrao, linha))
               and m[1].replace(".", "") == ato[2].replace(".", "") and m[4] == ato[3]]
    if len(titulos) != 1 or re.search(r"\b(?:republica(?:cao|da|do|-se)|retifica(?:cao|-se)|errata)\b", "\n".join(linhas)):
        raise ValueError("Publicação original do ato não identificada de forma inequívoca na página.")
    publicada = data_do_texto(data_edicao.groups())
    if publicada < data_do_texto(titulos[0].groups()[1:]):
        raise ValueError("A edição é anterior à data do ato.")
    return publicada, numero[1], data_edicao.group(), titulos[0].group()


@tool
def consultar_publicacao_no_diario(ente: str, norma: str) -> dict:
    """Procura no catálogo o Diário da norma e confere a edição na página vinculada."""
    try:
        fichas = extratos_vinculados(ente, norma)
        if not fichas:
            raise ValueError("O catálogo não indica um extrato do Diário Oficial para esta norma.")
        registros = []
        for ficha in fichas:
            texto, pagina, origem = ler_pagina(ficha)
            publicada, edicao, cabecalho, titulo = identificar_edicao(texto, ente, norma)
            link = ficha["Link do arquivo ou origem"]
            registros.append({"data": publicada.isoformat(), "edicao": edicao, "pagina": pagina, "url": link,
                              "cabecalho": cabecalho, "titulo": titulo, "origem": origem})
        if len({(r["data"], r["edicao"]) for r in registros}) != 1:
            raise ValueError("Os registros vinculados indicam edições divergentes.")
        return {"norma": norma, "ente": ente, "resultado": "confirmada", **registros[0]}
    except (ValueError, KeyError, IndexError, OSError, PdfReadError, BadZipFile) as erro:
        return {"norma": norma, "ente": ente, "resultado": "pendente", "motivo": str(erro)}


def conferir_publicacao(alvo, clausulas, evidencias, pergunta):
    pdf = re.fullmatch(r"PDF \[([^\]]+/[A-Z]{2})\] (.+)", alvo)
    texto = normalizar(" ".join(clausulas.values()))
    pergunta_publicacao = re.search(r"\b(?:quando|em que data|em qual data|qual (?:foi |e )?a data)\b[^?]*"
                                   r"\bpublic(?:acao|ad[ao])\b", normalizar(pergunta))
    if not pdf or not (pergunta_publicacao or re.search(r"\bpublicacao\b", texto)):
        return {}
    ente, norma = pdf.groups()
    registro = consultar_publicacao_no_diario.invoke({"ente": ente, "norma": norma})
    if registro["resultado"] != "confirmada":
        return registro
    publicada = date.fromisoformat(registro["data"])
    prefixo = f"PDF [{ente}] "
    paginas = [(f[len(prefixo):].rsplit(", art. ", 1)[0], t) for f, t in evidencias.items() if f.startswith(prefixo)]
    if datas_de_publicacao(norma, paginas, ente) - {publicada}:
        return {**registro, "resultado": "pendente", "motivo": "Há datas divergentes entre a edição e as certidões lidas."}
    resumo = f"O Diário Oficial de {ente}, edição nº {registro['edicao']}, p. {registro['pagina']}, publicou a {norma} em {publicada:%d/%m/%Y}."
    # Reconheça apenas a cláusula integral simples demonstrada no documento.
    # Dispositivos com exceções, prazos diferentes ou marcos adicionais exigem outra leitura.
    entrada = r"art\.\s*\d+[º°.]*\s+esta lei(?: complementar)? entra em vigor na data de sua publicacao"
    efeitos = r", produzindo (?:seus )?efeitos a partir do primeiro dia do exercicio financeiro seguinte\."
    dispositivo = re.split(r"(?<=\.)\s+(?:prefeitura\s*do municipio|publicada no diario oficial)\b", texto, maxsplit=1)[0]
    if re.fullmatch(entrada + efeitos, dispositivo):
        registro["inicio_efeitos"] = f"{publicada.year + 1:04d}-01-01"
        resumo += f" Pelo dispositivo de vigência, entrou em vigor em {publicada:%d/%m/%Y} e passou a produzir efeitos em 01/01/{publicada.year + 1}."
    elif re.fullmatch(entrada + r"\.", dispositivo):
        resumo += f" Pelo dispositivo de vigência, entrou em vigor em {publicada:%d/%m/%Y}."
    registro["resumo"] = resumo
    return registro
