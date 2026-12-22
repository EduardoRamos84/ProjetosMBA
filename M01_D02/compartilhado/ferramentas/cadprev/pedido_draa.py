"""Confere o recorte solicitado antes de executar a consulta anual do DRAA."""

import re

from langchain_core.messages import HumanMessage

from ..identificacao_municipio.consulta_id_ente_ibge import normalizar_nome
from ..identificacao_municipio.identificar_municipio import opcoes_pendentes


def pergunta_do_draa(mensagens):
    for indice in reversed(range(len(mensagens))):
        if not isinstance(mensagens[indice], HumanMessage):
            continue
        texto = mensagens[indice].text.strip()
        if re.fullmatch(r"[A-Za-z]{2}", texto):
            anterior = opcoes_pendentes(mensagens[:indice])
            if any(opcao["uf"] == texto.upper() for opcao in anterior.get("opcoes", [])):
                continue  # A UF completa a pergunta que originou a identificação.
        return normalizar_nome(texto)
    return ""


def pede_segregacao_civil(pergunta):
    return bool(re.search(r"\bsegregacao\b", pergunta)
                and not re.search(r"\b(?:sem|dispens[oe]|ignore) (?:a |informar a )?segregacao\b", pergunta)
                and not re.search(r"\b(?:massa |segregacao )militar\b", pergunta))


def conferir_categoria_draa(pedido, mensagens):
    anuais = [c for c in pedido.tool_calls
              if (c["name"] == "consulta_csv_cadprev" or
                  (c["name"] == "consulta_api_cadprev" and c["args"].get("tipo_consulta") == "draa"))
              and not c["args"].get("data_referencia")]
    if not anuais:
        return pedido
    pergunta = pergunta_do_draa(mensagens)
    # Exclua um grupo ou componente que o usuário pediu para omitir.
    grupo = (r"(?:taxa de administracao|total patronal|parcela do ente|(?:segurados |servidores )?ativos|"
             r"aposentad[oa]s?|inativ[oa]s?|pensionistas?|segurados|servidores)")
    artigo = r"(?:(?:os?|as?) )?"
    pergunta = re.sub(rf"\b(?:sem(?: incluir)?|exceto|ignore|exclua|nao inclua) {artigo}{grupo}\b"
                      rf"(?: (?:e|nem|ou) {artigo}{grupo}\b)*", "", pergunta)
    # O pedido geral "qual é a alíquota patronal?" continua com o quadro geral.
    parcela = re.search(r"\b(?:parcela|parte|componente|cota)(?: patronal| (?:do|a cargo do) (?:ente|empregador))\b", pergunta)
    total = re.search(r"\b(?:total patronal|(?:aliquota|contribuicao) patronal total|total do ente)\b", pergunta)
    taxa = re.search(r"\btaxa (?:de administracao|administrativa)\b", pergunta)
    composicao = re.search(r"\bcomposicao (?:da (?:aliquota|contribuicao) |do total )?patronal\b", pergunta)
    # Uma base de cálculo sobre a folha dos ativos não pede a alíquota dos ativos.
    grupos = re.sub(r"(?:folha(?: de pagamento)?|remunerac(?:ao|oes)(?: de contribuicao)?|salarios) d[oe]s? "
                    r"(?:servidores|segurados)(?: ativos| aposentados| pensionistas)?\b", "", pergunta)
    inclui_segurados = re.search(r"\b(?:ativos|inativos|aposentados|pensionistas|segurados|servidores)\b", grupos)
    if inclui_segurados and len(anuais) > 1:
        return pedido  # As chamadas podem ter recortes diferentes por ente ou grupo.
    if parcela or total or taxa or composicao:
        categoria = "Todas" if inclui_segurados else "Ente"
    elif (len(anuais) == 1
          and re.search(r"\b(?:aposentad[oa]s?|inativ[oa]s?)\b", grupos)
          and re.search(r"\bpensionistas?\b", grupos)):
        # Um só pedido conserva o ente, o exercício e as duas categorias no mesmo envio.
        outros = re.search(r"\b(?:ativ[oa]s?|patronal|todas|todos)\b", grupos)
        categoria = "Todas" if outros else "Aposentados e pensionistas"
    else:
        return pedido
    if all(c["args"].get("categoria") == categoria for c in anuais):
        return pedido
    chamadas = [{**c, "args": {**c["args"], "categoria": categoria}} if c in anuais else c
                for c in pedido.tool_calls]
    # Na próxima rodada o provedor recebe as mesmas chamadas que o ToolNode executou.
    extras = {k: v for k, v in pedido.additional_kwargs.items() if k != "tool_calls"}
    return pedido.model_copy(update={"tool_calls": chamadas, "additional_kwargs": extras})
