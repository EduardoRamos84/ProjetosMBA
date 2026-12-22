"""Pesquisa exata de artigos de lei federal nos lotes do próprio índice nacional."""

import re
from functools import lru_cache

from .artigos_da_mesma_lei_cv import cabecalhos_com_texto, identidade_do_titulo
from .faiss_nacional_cv import AcervoNacional, FalhaNacional, materializar_trecho
from .leitura_pdfs_ct import normalizar_titulo

PASTAS = {"leis-ordinarias": "lei", "leis-complementares": "lei complementar"}
CAMINHO = re.compile(r"federal/(leis-ordinarias|leis-complementares)/(\d{4})/(?:lei(?:-ordinaria|-complementar)?|lc)-(\d+)-[^/]+\.md")
LEI_FEDERAL = re.compile(r"\b(?:lei(?: ordinaria| complementar)?|lc) federal\b")


@lru_cache(maxsize=2)
def catalogo_federal(pasta, assinatura):
    """Abre os metadados uma vez por acervo no processo. Só conserva leis federais."""
    acervo = AcervoNacional(pasta)
    if acervo.assinatura != assinatura:
        raise FalhaNacional("A versão do acervo mudou durante a consulta.")
    catalogo = {}
    for lote in range(len(acervo.lotes)):
        for doc in acervo.iterar_lote(lote, "arquivo_documentos"):
            caminho = CAMINHO.fullmatch(doc["caminho_exemplo"])
            if caminho:
                identidade = (PASTAS[caminho[1]], caminho[3], caminho[2])
                # Dois documentos para a mesma chave exigem desambiguação.
                catalogo[identidade] = None if identidade in catalogo else (lote, doc)
    return catalogo


def buscar_artigos_federais(acervo, referencias):
    normas = {identidade_do_titulo(norma) for norma, _ in referencias}
    if len(normas) != 1 or None in normas:
        return []
    identidade = normas.pop()
    registro = catalogo_federal(acervo.pasta, acervo.assinatura).get(identidade)
    if not registro:
        return []
    lote, doc = registro
    numeros = list(dict.fromkeys(numero for _, numero in referencias))
    melhores = {}
    for item in acervo.iterar_lote(lote, "arquivo_trechos"):
        if item["sha_documento"] != doc["sha"]:
            continue
        for numero, tamanho in cabecalhos_com_texto(item["texto"]).items():
            if numero in numeros and tamanho > melhores.get(numero, (0,))[0]:
                trecho = materializar_trecho(doc, item, lote)
                if identidade_do_titulo(trecho["ato"]) == identidade:
                    melhores[numero] = tamanho, trecho
    return [(melhores[n][1], f"Art. {n} localizado por número e ano no catálogo federal do acervo.")
            for n in numeros if n in melhores]


def pede_lei_federal(pergunta):
    return bool(LEI_FEDERAL.search(normalizar_titulo(pergunta)))
