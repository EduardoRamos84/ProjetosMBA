"""Pesquisa por expressão nos PDFs selecionados no catálogo do acervo."""

import re
import unicodedata
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from openpyxl import load_workbook
from pypdf import PdfReader
from pypdf.errors import PdfReadError

CATALOGO = Path(__file__).resolve().parents[3] / "dados" / "acervo_textual" / "Catalogo.xlsx"
SELECAO_INICIAL = {"DF-001", "DF-002"}
# Nestes artigos, os incisos introduzem mudanças na LC 769/2008.
ARTIGOS_ALTERADORES = {"LC 932/2017": "44", "LC 970/2020": "1"}
NUMERO_ARTIGO = r"([0-9]+(?:[-‑][A-Z])?)"
INICIO_ARTIGO = re.compile(
    rf"^(?:Art\.\s*{NUMERO_ARTIGO}(?:\.?[º°o]\.?|\.)|ARTIGO\s+{NUMERO_ARTIGO}(?:\.?[º°o])?\s*[-–—.])(?=\s|$)",
    re.IGNORECASE,
)
PEDIDO_ARTIGO = re.compile(rf"^(?:art\.?|artigo)\s*{NUMERO_ARTIGO}(?:\.?[°ºo])?\.?$", re.IGNORECASE)
MAX_CARACTERES = 30000
DIVISAO_DA_LEI = re.compile(
    r"(?:TÍTULO|CAPÍTULO|Seção|Subseção|ANEXO) (?:[IVXLCDM]+|ÚNICO|ÚNICA)"
)
INCISO_ALTERADOR = re.compile(
    r"^([IVXLCDM]+) [-–] (?:o art\.|é acrescido o seguinte art\.) (\d+(?:-[A-Z]+)?)\b"
)
DATA_ASSINATURA = re.compile(r"^Brasília, \d{1,2} de \w+ de \d{4}\b")
# Em edições agrupadas de Piracicaba, a mesma página pode conter atos diferentes.
TITULO_NO_DIARIO = re.compile(
    r"^(LEI COMPLEMENTAR|LEI|DECRETO)\s*N[.º°O]+\s*([\d.]+),\s*DE (?:\d{1,2}|1º) DE "
)
ASSINATURA_PIRACICABA = re.compile(
    r"^Prefeitura do Município\s*de\s*[^,]{1,24},\s*(?:em\s+)?\d{1,2}\s+de ", re.IGNORECASE
)
Paginas = dict[int, list[str]]


class Dispositivo(NamedTuple):
    artigo: str
    inciso: str = ""
    artigo_alterado: str = ""


class Documento(NamedTuple):
    ente: str
    lei: str
    caminho: Path


def documentos_do_catalogo() -> dict[str, Documento]:
    documentos = {}
    with closing(load_workbook(CATALOGO, read_only=True, data_only=True)) as planilha:
        if "Catálogo" not in planilha.sheetnames:
            raise ValueError("A aba Catálogo está ausente.")
        linhas = iter(planilha["Catálogo"].values)
        campos = {"Referência", "Documento", "Cópia no pacote"}
        cabecalho = next((linha for linha in linhas if campos.issubset(linha)), None)
        if cabecalho is None:
            raise ValueError("Confira as colunas Referência, Documento e Cópia no pacote.")

        for valores in linhas:
            linha = dict(zip(cabecalho, valores))
            chave = linha.get("Referência")
            if "Buscar" in cabecalho:
                if str(linha.get("Buscar")).strip().casefold() != "sim":
                    continue
            elif chave not in SELECAO_INICIAL:
                continue

            lei = linha.get("Documento")
            caminho = linha.get("Cópia no pacote")
            if not chave or not lei or not isinstance(caminho, str) or Path(caminho).suffix.lower() != ".pdf":
                raise ValueError(f"Confira a referência, o documento e o caminho do PDF na linha de {chave}.")
            if chave in documentos:
                raise ValueError(f"A referência {chave} aparece duas vezes no catálogo.")
            documentos[chave] = Documento(linha.get("Ente") or linha.get("Abrangência") or "Distrito Federal", lei, CATALOGO.parent / caminho)

    if "Buscar" not in cabecalho and SELECAO_INICIAL.difference(documentos):
        raise ValueError("Confira as referências DF-001 e DF-002 no catálogo.")
    if not documentos:
        raise ValueError("A seleção está vazia. Marque Sim na coluna Buscar.")
    return documentos


def ler_dispositivos(leitor: PdfReader, lei: str, ente: str = "") -> dict[Dispositivo, Paginas]:
    dispositivos: dict[Dispositivo, Paginas] = {}
    atual = None
    total_paginas = len(leitor.pages)
    organica = lei.startswith("Lei Orgânica")

    norma_municipal = None
    if ente == "Piracicaba/SP":
        identificador = re.fullmatch(r"Lei (ordinária|complementar) (\d+)/\d{4}", lei, re.IGNORECASE)
        if identificador:
            tipo = "LEI COMPLEMENTAR" if identificador[1].casefold() == "complementar" else "LEI"
            norma_municipal = (tipo, identificador[2])
    lendo_ato = True
    encontrou_titulo = False

    for pagina, folha in enumerate(leitor.pages, start=1):
        for linha in (folha.extract_text() or "").splitlines():
            linha = " ".join(linha.split())
            if not linha or linha == f"{pagina} / {total_paginas}":
                continue
            if norma_municipal:
                titulo = TITULO_NO_DIARIO.match(linha)
                if titulo:
                    lendo_ato = (titulo[1], titulo[2].replace(".", "")) == norma_municipal
                    if encontrou_titulo and not lendo_ato:
                        return dispositivos
                    encontrou_titulo = encontrou_titulo or lendo_ato
                if not lendo_ato:
                    continue
                if dispositivos and ASSINATURA_PIRACICABA.match(linha):
                    return dispositivos
            # Nas coletâneas de leis orgânicas a numeração recomeça em outro ato.
            if organica and dispositivos and normalizar(linha) in {
                "ato das disposicoes transitorias", "das disposicoes transitorias",
                "disposicoes transitorias", "ato das disposicoes constitucionais transitorias",
            }:
                return dispositivos
            if DATA_ASSINATURA.match(linha):
                return dispositivos
            if DIVISAO_DA_LEI.fullmatch(linha):
                atual = None
                continue

            if atual and atual.artigo == ARTIGOS_ALTERADORES.get(lei):
                inciso = INCISO_ALTERADOR.match(linha)
                if inciso:
                    atual = Dispositivo(atual.artigo, inciso.group(1), inciso.group(2))
                elif lei == "LC 970/2020" and linha.startswith("Parágrafo único. Fica mantido o Plano de Benefícios"):
                    atual = Dispositivo(atual.artigo)

            inicio = INICIO_ARTIGO.match(linha)
            if inicio:
                numero = (inicio[1] or inicio[2]).upper().replace("‑", "-")
                # O cabeçalho reproduzido continua dentro do inciso que o anunciou.
                if atual is None or numero != atual.artigo_alterado:
                    atual = Dispositivo(numero)
            if atual is not None:
                paginas = dispositivos.setdefault(atual, {})
                paginas.setdefault(pagina, []).append(linha)

    return dispositivos


def normalizar(texto: str) -> str:
    texto = texto.replace("-\n", "-")
    texto = unicodedata.normalize("NFD", texto.casefold())
    sem_acentos = "".join(letra for letra in texto if not unicodedata.combining(letra))
    return " ".join(sem_acentos.split())


def normalizar_ente(ente: str) -> str:
    """Mantém nome e UF ao comparar as grafias Município de X/UF e X/UF."""
    return normalizar(ente).removeprefix("municipio de ")


def contem_clausula_de_vigencia(texto: str) -> bool:
    # "Passa a vigorar com a seguinte redação" introduz uma alteração de artigo.
    # Aqui procuramos uma disposição sobre a entrada em vigor ou os efeitos do próprio ato.
    artigo = normalizar(texto.replace("*", ""))
    sujeito = r"(?:(?:esta|essa|a presente) (?:lei(?: complementar)?|portaria|resolucao|emenda)|(?:este|o presente) decreto)"
    evento = (r"(?:(?:entra|entrara) em vigor|(?:produz|produzira) (?:seus )?efeitos|"
              r"(?:tem|tera) vigencia a partir|passa a vigorar a partir)")
    return bool(re.search(rf"\b{sujeito} {evento}\b|\b(?:entra|entrara) em vigor {sujeito}\b", artigo))


def blocos_do_pdf(conteudo, referencias):
    for bloco in conteudo.split("\n\n"):
        fonte, separador, restante = bloco.partition("\nArquivo: ")
        if separador and fonte in referencias:
            arquivo, _, texto = restante.partition("\n")
            yield fonte, arquivo, texto


def normalizar_titulo(titulo: str) -> str:
    """Aceita números de norma com ou sem os pontos de milhar."""
    return re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", normalizar(titulo))


def palavras(titulo: str) -> set[str]:
    texto = normalizar_titulo(titulo)
    texto = re.sub(r"\blodf\b", "lei organica distrito federal", texto)
    texto = re.sub(r"\blc\b", "lei complementar", texto)
    texto = re.sub(r"\bdf\b", "distrito federal", texto)
    return set(re.findall(r"[a-z]+|[0-9]+", texto)) - {"a", "o", "do", "da", "de", "dos", "municipio", "municipal", "n", "no"}


@lru_cache(maxsize=8)
def artigos_do_pdf(caminho: Path, lei: str, ente: str, tamanho: int, modificado: int):
    # Tamanho e data invalidam a entrada quando o arquivo local é substituído.
    with caminho.open("rb") as pdf:
        return ler_dispositivos(PdfReader(pdf), lei, ente)


def pesquisar_pdfs(expressao: str, ente: str = "", norma: str = "", *, clausula=False, ler_norma=False) -> tuple[str, list[str]]:
    consulta = normalizar(expressao)
    clausula = clausula or (ler_norma and consulta == "clausula de vigencia")
    if ler_norma and not (ente.strip() and norma.strip()):
        return "Informe o ente e a norma para a leitura dirigida.", []
    if not consulta and not ler_norma:
        return "A expressão estava vazia. Informe um termo de busca.", []
    try:
        catalogo = documentos_do_catalogo()
    except (OSError, BadZipFile, ParseError, KeyError, ValueError) as erro:
        return f"Consulta incompleta. Confira o catálogo em {CATALOGO}. Detalhe: {erro}", []

    lugar, titulo = palavras(ente), palavras(norma)
    documentos = [d for d in catalogo.values() if lugar <= palavras(d.ente) and titulo <= palavras(d.lei)]
    if clausula or ler_norma:
        documentos = [d for d in documentos if normalizar_titulo(d.lei) == normalizar_titulo(norma)
                      and normalizar_ente(d.ente) == normalizar_ente(ente)]
    if {"lei", "organica"} <= titulo and "emenda" not in titulo:
        documentos = [d for d in documentos if normalizar(d.lei).startswith("lei organica")]
    if ler_norma and len(documentos) > 1:
        return "Há mais de um PDF habilitado para o mesmo ente e norma no catálogo.", []
    if not documentos:
        return "Nenhum PDF habilitado corresponde ao ente e à norma informados no catálogo.", []
    artigo = PEDIDO_ARTIGO.fullmatch(expressao.strip())
    numero = artigo[1].upper().replace("‑", "-") if artigo else None
    trechos, referencias = [], []
    total = 0
    for doc in documentos:
        try:
            st = doc.caminho.stat()
            dispositivos = artigos_do_pdf(doc.caminho, doc.lei, doc.ente, st.st_size, st.st_mtime_ns)
        except (OSError, PdfReadError) as erro:
            return f"Consulta incompleta. Não foi possível ler {doc.caminho.name}: {erro}", []

        # As três referências de LC do DF já usadas na R3 continuam válidas.
        titulo_fonte = (doc.lei if doc.ente == "Distrito Federal" and re.fullmatch(r"LC \d+/\d{4}", doc.lei)
                        else f"PDF [{doc.ente}] {doc.lei}")
        for dispositivo, paginas in dispositivos.items():
            if numero:
                if numero not in (dispositivo.artigo, dispositivo.artigo_alterado):
                    continue
            elif consulta:
                corpo = " ".join(linha for linhas in paginas.values() for linha in linhas)
                localizado = contem_clausula_de_vigencia(corpo) if clausula else consulta in normalizar(corpo)
                if not localizado:
                    continue
            referencia = f"{titulo_fonte}, art. {dispositivo.artigo}"
            alteracao = ""
            if dispositivo.inciso:
                referencia += f", inciso {dispositivo.inciso}"
                alteracao = f" (altera o art. {dispositivo.artigo_alterado} da LC 769/2008)"
            for pagina, linhas in paginas.items():
                fonte = f"{referencia}, p. {pagina}"
                bloco = f"{fonte}\nArquivo: {doc.caminho.name}\n"
                if alteracao:
                    bloco += alteracao.strip() + "\n"
                bloco += "\n".join(linhas)
                if total + len(bloco) > MAX_CARACTERES:
                    aviso = "Limite de texto do turno atingido. Refine por ente, norma ou expressão."
                    if not trechos:
                        bloco = bloco[:MAX_CARACTERES] + " […]"
                        return aviso + "\n\n" + bloco, [fonte]
                    return aviso + "\n\n" + "\n\n".join(trechos), referencias
                trechos.append(bloco)
                referencias.append(fonte)
                total += len(bloco)
    if not trechos:
        return f"Nenhuma correspondência no texto extraível dos {len(documentos)} PDF(s) consultados.", []
    return "\n\n".join(trechos), referencias
