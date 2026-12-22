"""Períodos da leitura atual do CADPREV. O resumo do regime sozinho não comprova a série."""
from datetime import datetime
import re
from langchain_core.messages import AIMessage, ToolMessage
from .autonomia_35 import API, meta
from .estabilidade_130 import limpo, local_valido
from .provas_138 import origens_regime
from .supervisao import ler_resposta, ordenar_historico

_DATA = r"\d{2}/\d{2}/\d{4}"
_PERIODO = re.compile(rf"({_DATA})(?: a ({_DATA})| — sem data final cadastrada) — (RPPS|RGPS)")


def periodos(detalhe):
    """Valida cada período, o total de vínculos e a ordem cronológica sem fundir registros."""
    if not isinstance(detalhe, str) or not detalhe:
        return
    linhas = detalhe.splitlines()
    contagem = re.fullmatch(r"Registros encontrados: (\d{1,7})\. Períodos cadastrados: (\d{1,7})\.", linhas[0])
    if not contagem:
        return
    lista, vinculos, total = [], 0, 0
    for linha in linhas[1:]:
        if re.fullmatch(r"  • .+ nº .+ \((?:" + _DATA + r"|data não informada)\) — .+", linha):
            if not lista:
                return
            vinculos += 1
            total += 1
            continue
        m = _PERIODO.fullmatch(linha)
        if not m or (lista and not vinculos):
            return
        try:
            inicio = datetime.strptime(m[1], "%d/%m/%Y")
            fim = datetime.strptime(m[2], "%d/%m/%Y") if m[2] else None
        except ValueError:
            return
        if (fim and fim < inicio) or (lista and (not lista[-1][1] or inicio <= lista[-1][1])):
            return
        lista.append((inicio, fim, m[3]))
        vinculos = 0
    if vinculos and (total, len(lista)) == (int(contagem[1]), int(contagem[2])):
        return lista


def ampliar(item, m):
    """Conserva a mensagem original e reconstrói apenas o extrato vinculado ao mesmo ID."""
    if (not isinstance(m, ToolMessage) or not item.get("id") or m.tool_call_id != item["id"]
            or item["name"] != API or m.name != API or m.status != "success"):
        return
    a, b = meta(m), item["args"]
    e = a.get("ente")
    if (not local_valido(e) or a.get("ferramenta") != API or a.get("consulta_curta") != "regime"
            or limpo(e["municipio"]) != limpo(b.get("ente")) or b.get("tipo_consulta") != "regime"
            or (b.get("uf") and e["uf"] != b["uf"]) or b.get("exercicio") or b.get("data_referencia")
            or any(a.get(k) for k in ("opcoes", "aguarda_ente", "erro", "retida_28", "sem_evidencia",
                                      "so_pista", "recorte_parcial", "incidente_38", "corte_do_documento_95"))):
        return
    obj = ler_resposta(m.text)
    detalhe = a.get("historico_regime")
    serie = periodos(detalhe)
    if not obj or obj.limitacoes or not serie or serie[-1][1] or serie[-1][2] != obj.regime:
        return
    titulo = f"O regime de {e['municipio']}/{e['uf']} é {obj.regime}."
    atual = f"{obj.regime} desde {serie[-1][0]:%d/%m/%Y}, sem data final cadastrada."
    fontes = origens_regime(m, obj.fontes, obj.resposta)
    if (not fontes or obj.resposta.splitlines()[:1] != [titulo] or atual not in obj.resposta.splitlines()
            or "Períodos cadastrados:" in obj.resposta):
        return
    resumo = f"{e['municipio']}/{e['uf']} · CADPREV · CNPJ {e['cnpj']}"
    rodape = obj.resposta.split("Fonte consultada:", 1)[-1]
    return obj.model_copy(update=dict(regime=" e ".join(sorted({r[2] for r in serie})),
        resposta=resumo + "\n" + ordenar_historico(detalhe) + "\nFonte consultada:" + rodape, fontes=fontes,
        limitacoes=["Os atos são referências cadastrais. A vigência jurídica exige leitura das normas."]))


def ler_historico_extenso(item, m):
    """Validar o histórico extenso da API sem misturar períodos nem modificar a leitura."""
    from .conferencia_conversa import fonte_do_ente, impedimento
    a, b = meta(m), item["args"]
    e = a.get("ente")
    if (not local_valido(e) or impedimento(a) or a.get("ferramenta") != API or m.name != API
            or m.status != "success" or item["name"] != API or not item.get("id") or item["id"] != m.tool_call_id
            or b.get("tipo_consulta") != "regime" or a.get("tipo_consulta") != "regime"
            or b.get("exercicio") or b.get("data_referencia") or (b.get("uf") and e["uf"] != b["uf"])
            or limpo(b.get("ente")) != limpo(e["municipio"])):
        return
    obj = ler_resposta(m.text)
    if (not fonte_do_ente(obj,m,e,"RPPS_REGIME_PREVIDENCIARIO")
            or obj.assunto != "Histórico do regime previdenciário"
            or any(re.search(r"diverg|conflit|incomplet|pendente|truncad",limpo(l)) for l in obj.limitacoes)):
        return
    cab, _, resto = obj.resposta.partition("\n")
    detalhe, sep, final = resto.partition("\nFonte consultada:")
    serie = periodos(detalhe)
    if (not serie or not sep or "RPPS_REGIME_PREVIDENCIARIO" not in final or "•" in final
            or "Períodos cadastrados:" in final
            or set(re.findall(r"\b(?:RPPS|RGPS)\b",obj.regime)) != {s[2] for s in serie}):
        return
    try:
        for data in re.findall(r"(?m)^  • .+ \((\d{2}/\d{2}/\d{4})\) — ",detalhe):
            datetime.strptime(data,"%d/%m/%Y")
    except ValueError:
        return
    return obj.model_copy(update={"resposta":cab+"\n"+ordenar_historico(detalhe)+sep+final})


def conferir(item, atual):
    """Recusa retorno repetido ou atribuído a outra chamada e mantém a leitura completa legada."""
    leituras = [m for m in atual if isinstance(m, ToolMessage) and m.tool_call_id == item["id"]]
    pedidos = [c for m in atual if isinstance(m, AIMessage) for c in m.tool_calls if c["id"] == item["id"]]
    if len(leituras) != 1 or not item["id"] or pedidos != [item]:
        return
    m = leituras[0]
    a = meta(m)
    if any(a.get(k) for k in ("opcoes", "retida_28", "erro", "sem_evidencia", "aguarda_ente", "recorte_parcial")):
        return
    if a.get("resumo_original_40"):
        original = m.model_copy(update={"content":a["resumo_original_40"]})
        completo = ampliar(item, original)
        return completo if completo and completo == ler_resposta(m.text) else None
    if a.get("historico_regime") and "Períodos cadastrados:" not in m.text:
        return ampliar(item, m)
    if a.get("tipo_consulta")=="regime" and "Períodos cadastrados:" in m.text:
        # O retorno de contingência usa a mesma ferramenta, com prova no recorte do CSV.
        if a.get("recurso_csv_95") == "historico":
            from .bases_cadastrais import conferir_recorte
            obj = ler_resposta(m.text)
            return obj if conferir_recorte(m, "historico", obj) else None
        return ler_historico_extenso(item,m)
    return ler_resposta(m.text)


def extrato_historico(state, chamada, consolidar):
    """Pula a síntese livre apenas no pedido literal completo, sem comparação ou interpretação."""
    from .autonomia_35 import vigentes, local, restrito, tentativas
    itens = vigentes(state)
    g = state["guarda_28"]
    ancora = g.get("ancora_37") or {}
    if (not itens or len(itens) != len(chamada.tool_calls) or g.get("bloqueio")
            or g.get("entrada", {}).get("acao") != "permitir" or g.get("destino_humano")
            or (state.get("correcao_21") or {}).get("ativa") or g.get("esclarecimento_35")
            or chamada.response_metadata.get("dirigida_95") != "historico"
            or ancora.get("risco") != "rotina" or ancora.get("proposicao")
            or ancora.get("pedido") != g["pedido"]):
        return
    q, lidas = tentativas(state["messages"])
    if len(lidas) != len(itens) or restrito(q, itens):
        return
    for i, c in zip(itens, chamada.tool_calls):
        nome, uf = local(i)
        b = c["args"]
        if (i["resource"] != "ente_federativo" or i["action"] != "consultar"
                or any(v for k,v in i.items() if k not in {"resource", "action", "filter_topic", "is_follow_up",
                                                          "filter_entity", "filter_uf"})
                or limpo(i["filter_topic"]) not in ("historico do regime", "historico do regime previdenciario")
                or limpo(nome) != limpo(b.get("ente")) or (uf and uf != b.get("uf"))
                or c["name"] != API or b.get("tipo_consulta") != "regime"):
            return
    resumo = consolidar(chamada, state["messages"])
    ids = [c["id"] for c in chamada.tool_calls]
    if (not resumo.response_metadata.get("itens_pendentes") and len(set(ids)) == len(ids)
            and len(resumo.response_metadata.get("itens_respondidos", [])) == len(ids)
            and all(meta(m).get("resumo_original_40") or ler_historico_extenso(c,m)
                    for c,m in zip(chamada.tool_calls,lidas))):
        return resumo.model_copy(update={"response_metadata": {**resumo.response_metadata, "extrato_131": ids}})
