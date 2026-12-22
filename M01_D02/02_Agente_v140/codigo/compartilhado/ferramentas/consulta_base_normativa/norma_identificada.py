"""Resolve uma referência expressa pelo ente, tipo, número e ano no catálogo local."""

import re
from uuid import uuid4
from zipfile import BadZipFile
from xml.etree.ElementTree import ParseError

from langchain_core.messages import AIMessage

from .assunto_patronal import TERMOS_PDF
from .artigos_dos_trechos import CITACAO_ARTIGOS, CONTINUACAO, NUMERO, numero_artigo
from .leitura_pdfs_ct import documentos_do_catalogo, normalizar_ente, normalizar_titulo

ATO = re.compile(
    r"\b(lei complementar|lei ordinaria|lei|lc|decreto|portaria|resolucao|instrucao normativa|"
    r"ato da mesa|ato da presidencia)\s+(?:(?:municipal|distrital|federal)\s+)?"
    r"(?:(?:n\.?[º°o]?|numero)\s*)?(\d+)\s*/\s*(\d{4})\b"
)

TEMPORAL = re.compile(r"\b(?:vigor|vigentes?|vigencia|publicacao|efeitos)\b")


def atos_mencionados(texto):
    tipos = {"lc": "lei complementar", "lei ordinaria": "lei"}
    return {(tipos.get(tipo, tipo), numero, ano)
            for tipo, numero, ano in ATO.findall(normalizar_titulo(texto))}


def menciona_ente(pergunta, ente):
    nome, _, uf = normalizar_ente(ente).partition("/")
    if not uf:
        termo = r"(?:distrito federal|df)" if nome == "distrito federal" else re.escape(nome)
        return re.search(rf"\b{termo}\b", pergunta) is not None
    # Se a pergunta traz UF, ela também precisa coincidir com a do cadastro.
    mencoes = re.finditer(rf"\b{re.escape(nome)}\b(?:\s*[/(-]\s*([a-z]{{2}})\b)?", pergunta)
    return any(m[1] in (None, uf) for m in mencoes)


def pedir_norma_identificada(pergunta):
    pedido = normalizar_titulo(pergunta)
    atos = atos_mencionados(pedido)
    fonte_externa = re.search(r"\b(?:faiss|vetorial)\b|\b(?:sem|ignore|exclua) (?:os? )?pdfs?\b|"
                              r"\b(?:apenas|somente|exclusivamente|so) (?:n[ao] |[ao] )?(?:api|cadprev|csv|draa|internet)\b",
                              pedido)
    if len(atos) != 1 or fonte_externa:
        return None
    try:
        catalogo = documentos_do_catalogo()
    except (OSError, ValueError, KeyError, BadZipFile, ParseError):
        # A rota usual ainda pode consultar outras fontes ou registrar o erro de leitura.
        return None
    entes = {d.ente for d in catalogo.values()}
    entes = {ente for ente in entes if menciona_ente(pedido, ente)}
    if len(entes) != 1:
        return None
    ente = entes.pop()
    candidatas = [d for d in catalogo.values() if d.ente == ente and atos_mencionados(d.lei) == atos]
    if len(candidatas) != 1:
        return None
    # Se o artigo foi identificado, leia-o diretamente. Quando o usuário também
    # pedir a vigência, inclua a cláusula do mesmo documento, onde quer que esteja.
    artigos = []
    for mencao in CITACAO_ARTIGOS.finditer(pergunta):
        if CONTINUACAO.match(pergunta, mencao.end()):
            artigos = []  # Um intervalo incompleto pede a leitura do documento.
            break
        numeros = mencao["lista"] or mencao["unico"]
        artigos.extend(numero_artigo(n) for n in re.findall(NUMERO, numeros, re.I))
    expressoes = list(dict.fromkeys(f"Art. {n}." for n in artigos)) or [""]
    if artigos and TEMPORAL.search(pedido):
        expressoes.append("cláusula de vigência")
    return pedir_trechos(ente, candidatas[0].lei, expressoes)


def pedir_trechos(ente, norma, expressoes):
    chamadas = []
    for expressao in expressoes:
        filtros = {"ente": ente, "norma": norma, "expressao": expressao, "ler_norma": True}
        chamadas.append({"name": "consulta_texto", "args": filtros, "id": str(uuid4())})
    return AIMessage(content="", tool_calls=chamadas, response_metadata={"norma_identificada": True})


def complementar_leitura_limitada(pedido, resultados, pergunta):
    """Recupera os trechos que podem ter ficado além do limite de uma leitura integral."""
    if len(resultados) != 1 or not resultados[0].text.startswith("Limite de texto"):
        return None
    filtros = pedido.tool_calls[0]["args"]
    if filtros["expressao"]:
        return None  # Os complementos usam expressões e só são pedidos uma vez.
    assunto = normalizar_titulo(pergunta)
    termos = list(TERMOS_PDF) if "patronal" in assunto else []
    if TEMPORAL.search(assunto):
        termos.append("cláusula de vigência")
    if termos:
        return pedir_trechos(filtros["ente"], filtros["norma"], termos)
    return None
