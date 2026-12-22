"""Consulta a alíquota anual e seu fundamento legal na mesma pergunta."""

import re
from uuid import uuid4
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ..cadprev.calculo_patronal import contem_regra_do_dobro, quadro_da_conversa
from .artigo_declarado_no_draa import pedir_artigos_do_quadro
from .composicao_do_total_df import ARTIGO_59
from .leitura_pdfs_ct import blocos_do_pdf, documentos_do_catalogo, normalizar
from .norma_identificada import atos_mencionados, menciona_ente

VALOR = re.compile(r"\b(?:patrona(?:l|is)|(?:aliquotas?|contribuic(?:ao|oes)) do ente)\b")
FUNDAMENTO = re.compile(r"\b(?:leis?|normas?|legislacao|dispositivos?|fundamentos?(?: (?:lega(?:l|is)|juridicos?))?|base legal|embasamento legal)\b")


def pede_valor_e_fundamento(pergunta):
    texto = normalizar(pergunta)
    # A pergunta só sobre a norma, a referência declarada ou um cadastro diário
    # conserva sua rota própria. As duas partes podem vir em qualquer ordem.
    if not VALOR.search(texto) or not FUNDAMENTO.search(texto):
        return False
    if re.search(r"\b(?:somente|apenas|exclusivamente|sem consultar|nao (?:busque|consulte)|"
                 r"compare|comparar|versus|historico|csv|faiss|vetorial|crp|dipr|parcelamento|comparacao|rgps|rpc)\b|"
                 r"\b(?:normas?|referencias?) declaradas?\b|\b\d{1,2}/\d{1,2}/\d{4}\b|\b\d{4}-\d\d-\d\d\b", texto):
        return False
    if atos_mencionados(texto) or re.search(r"\be (?:d[oea]|n[oa]) (?!ente\b|rpps\b|lei\b|norma\b)", texto):
        return False
    partes = re.split(
        r"\s+e\s+|[?;]|,\s*(?=(?:qual|quais|cite|indique|com)\b)|"
        r"\s+com\s+(?=(?:a |o )?(?:respectiv[ao] )?(?:base|fundamento|embasamento|lei|norma)\b)", texto)
    return any(VALOR.search(p) and not FUNDAMENTO.search(p) for p in partes)


def pedir_draa_da_pergunta(pergunta):
    if not pede_valor_e_fundamento(pergunta):
        return None
    texto = normalizar(pergunta)
    anos = set(re.findall(r"\b(?:19|20)\d{2}\b", texto))
    if len(anos) > 1 or re.search(r"\b(?:atualiz\w*|refac\w*|novamente|compar\w*|plano financeiro|plano previdenciario)\b", texto):
        return None  # O modelo conserva filtros adicionais e instruções de atualização.
    try:
        entes = {d.ente for d in documentos_do_catalogo().values()}
    except (OSError, ValueError, KeyError, BadZipFile, ParseError):
        return None
    lugares = [ente for ente in entes if menciona_ente(texto, ente)]
    if len(lugares) != 1:
        return None
    nome, _, uf = lugares[0].partition("/")
    filtros = {"tipo_consulta": "draa", "ente": nome, "uf": "DF" if nome == "Distrito Federal" else uf,
               "exercicio": int(next(iter(anos), 0)), "categoria": "Todas", "data_referencia": "",
               "fonte_draa": "automatica", "atualizar": False}
    return AIMessage(content="", tool_calls=[{"name": "consulta_api_cadprev", "args": filtros, "id": str(uuid4())}])


def fundamento_apos_quadro(mensagens):
    ultima = mensagens[-1]
    if not isinstance(ultima.artifact, dict) or ultima.name not in {"consulta_api_cadprev", "consulta_csv_cadprev"}:
        return None
    pergunta = next((m.text for m in reversed(mensagens) if isinstance(m, HumanMessage)), "")
    if not pede_valor_e_fundamento(pergunta):
        return None
    ferramenta = ultima
    if ultima.name == "consulta_csv_cadprev":
        # O CSV completa a API no próprio turno. Um CSV histórico ou independente tem outro fluxo.
        if len(mensagens) < 3 or not isinstance(mensagens[-3], ToolMessage):
            return None
        ferramenta = mensagens[-3]
        if ultima.artifact.get("chamada_api_combinada") != ferramenta.tool_call_id:
            return None
    if (ferramenta.name != "consulta_api_cadprev" or ferramenta.status != "success"
            or not isinstance(ferramenta.artifact, dict) or ferramenta.artifact.get("tipo_consulta") != "draa"):
        return None
    quadro = quadro_da_conversa(mensagens)
    if not quadro:
        return None
    ente, texto = quadro
    nome = ente["municipio"] if ente["uf"] == "DF" else f"{ente['municipio']}/{ente['uf']}"
    if not menciona_ente(normalizar(pergunta), nome):
        return None
    exercicio = re.search(r"^Exercício (?:consultado|do DRAA): (\d{4})\.", texto, re.M)
    anos_pedidos = set(re.findall(r"\b(?:19|20)\d{2}\b", pergunta))
    if not exercicio or anos_pedidos - {exercicio[1]}:
        return None
    pedido = pedir_artigos_do_quadro(ente, texto, exercicio[1], pergunta)
    pedido.response_metadata["fundamento_no_turno"] = ultima.tool_call_id
    return pedido


def conferir_lei_alteradora(pedido, resultados):
    """Quando o caput do DF identifica a lei que o alterou, confira o ato indicado."""
    if len(pedido.tool_calls) != 1 or len(resultados) != 1:
        return None
    chamada, = pedido.tool_calls
    retorno, = resultados
    if (chamada["name"] != "consulta_texto" or chamada["args"].get("ente") != "Distrito Federal"
            or retorno.tool_call_id != chamada["id"] or retorno.status != "success" or not isinstance(retorno.artifact, list)):
        return None
    for fonte, _, trecho in blocos_do_pdf(retorno.text, retorno.artifact):
        if not ARTIGO_59.fullmatch(fonte) or not contem_regra_do_dobro(trecho, "Distrito Federal", "59"):
            continue
        alteradora = re.search(r"\(artigo alterado\(a\) pelo\(a\) lei complementar (\d+) de \d{2}/\d{2}/(\d{4})\)",
                               normalizar(trecho))
        if alteradora:
            filtros = {**chamada["args"], "norma": f"LC {alteradora[1]}/{alteradora[2]}"}
            nova = {"name": "consulta_texto", "args": filtros, "id": str(uuid4())}
            return AIMessage(content="", tool_calls=[nova], response_metadata={"alteradora_do_quadro": True}), False
        return None, True  # Há regra recuperada, mas o caput não identifica outro ato.
    return None
