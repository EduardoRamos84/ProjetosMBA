"""Seleção de dispositivos e leitura de uma página de diário indicada durante a consulta."""
import re
import shutil
import subprocess
import unicodedata
from io import BytesIO
from pathlib import Path


def normalizar(texto):
    return " ".join(unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower().split())


def papel_dispositivo(texto):
    s = normalizar(texto)
    if (re.search(r"\b(?:institui|fica instituido|cria|fica criado|reorganiza|reestrutura|fica reestruturado)\b", s)
            and re.search(r"\b(?:regime proprio|regime de previdencia|instituto de previdencia|rpps)\b", s)):
        return "organização"
    if re.search(r"\b(?:esta|a presente) lei\b.{0,85}\bentr\w* em vigor\b", s):
        return "eficácia"
    return ""


def ocr_da_pagina(dados, pagina):
    """Renderiza só a página citada. A imagem e o texto permanecem em memória."""
    import pypdfium2 as pdfium

    with pdfium.PdfDocument(bytes(dados)) as pdf:
        folha = pdf[pagina - 1]
        escala = min(2.6, 2250 / max(folha.get_size()))
        imagem = folha.render(scale=escala).to_pil().convert("RGB")
    exe = shutil.which("tesseract")
    if not exe and Path("C:/Program Files/Tesseract-OCR/tesseract.exe").is_file():
        exe = "C:/Program Files/Tesseract-OCR/tesseract.exe"
    if exe:
        buffer = BytesIO()
        imagem.save(buffer, format="PNG")
        try:
            for idioma in ("por", "eng"):
                r = subprocess.run([exe, "stdin", "stdout", "-l", idioma, "--psm", "6"],
                                   input=buffer.getvalue(), capture_output=True, timeout=18, check=False)
                if r.returncode == 0 and r.stdout.strip():
                    return r.stdout.decode("utf-8", "replace")
        except (OSError, subprocess.TimeoutExpired):
            pass
    import numpy as np
    from rapidocr_onnxruntime import RapidOCR
    if not hasattr(ocr_da_pagina, "_motor"):
        ocr_da_pagina._motor = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=2)
    linhas, _ = ocr_da_pagina._motor(np.asarray(imagem))
    return "\n".join(linha[1] for linha in linhas or [])


def unir_passagens(anteriores, novas):
    """Uma transcrição do mesmo dispositivo aparece uma vez, mesmo com resumos diferentes."""
    resultado = {}
    for linha in [*anteriores, *novas]:
        citacao = re.search(r"«(.+?)»\s*\[(.+)\]\s*$", linha, re.S)
        chave = tuple(" ".join(p.split()) for p in citacao.groups()) if citacao else linha
        resultado[chave] = linha
    return list(resultado.values())

# Leitura das leis por estrutura do documento. O ente serve apenas de filtro de origem.
from functools import lru_cache
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from compartilhado.ferramentas.consulta_base_normativa.leitura_pdfs_ct import (
    CATALOGO, Dispositivo, Paginas, TITULO_NO_DIARIO, DIVISAO_DA_LEI, INCISO_ALTERADOR,
    INICIO_ARTIGO, PEDIDO_ARTIGO, MAX_CARACTERES, documentos_do_catalogo,
    normalizar_ente, normalizar_titulo, palavras, contem_clausula_de_vigencia,
)

ASSINATURA_MUNICIPAL = re.compile(
    r"^Prefeitura (?:do Município )?de [^,]{1,90},\s*(?:em\s+)?\d{1,2}\s+de ", re.I
)
DATA_ASSINATURA = re.compile(r"^[A-ZÀ-Ý][^,0-9]{1,80}, \d{1,2} de \w+ de \d{4}\b")


def ler_dispositivos(leitor: PdfReader, lei: str, ente: str = "") -> dict[Dispositivo, Paginas]:
    dispositivos: dict[Dispositivo, Paginas] = {}
    atual = None
    total_paginas = len(leitor.pages)
    organica = lei.startswith("Lei Orgânica")

    norma_municipal = None
    if lei:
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
                if dispositivos and ASSINATURA_MUNICIPAL.match(linha):
                    return dispositivos
            # Nas coletâneas de leis orgânicas a numeração recomeça em outro ato.
            if organica and dispositivos and normalizar(linha) in {
                "ato das disposicoes transitorias", "das disposicoes transitorias",
                "disposicoes transitorias", "ato das disposicoes constitucionais transitorias",
            }:
                return dispositivos
            if dispositivos and DATA_ASSINATURA.match(linha):
                return dispositivos
            if DIVISAO_DA_LEI.fullmatch(linha):
                atual = None
                continue

            if atual:
                inciso = INCISO_ALTERADOR.match(linha)
                if inciso:
                    atual = Dispositivo(atual.artigo, inciso.group(1), inciso.group(2))
                elif atual.inciso and linha.startswith("Parágrafo único.") and atual.artigo_alterado:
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


@lru_cache(maxsize=8)
def artigos_do_pdf(caminho: Path, lei: str, ente: str, tamanho: int, modificado: int):
    # Tamanho e data invalidam a entrada quando o arquivo local é substituído.
    with caminho.open("rb") as pdf:
        return ler_dispositivos(PdfReader(pdf), lei, ente)


def buscar_no_acervo_textual(expressao: str, ente: str = "", norma: str = "", *, clausula=False, ler_norma=False) -> tuple[str, list[str]]:
    if not ente.strip():
        return "Informe o ente e a UF para delimitar os PDFs.", []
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

    titulo = palavras(norma)
    documentos = [d for d in catalogo.values() if normalizar_ente(ente) == normalizar_ente(d.ente) and titulo <= palavras(d.lei)]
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

        titulo_fonte = f"PDF [{doc.ente}] {doc.lei}"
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
                alteracao = f" (altera o art. {dispositivo.artigo_alterado} da norma citada)"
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
