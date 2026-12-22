"""Somente consultas oficiais independentes e previamente autorizadas do mesmo turno."""
from contextvars import copy_context
from concurrent.futures import ThreadPoolExecutor
from langchain_core.messages import ToolMessage

def individualizar(pedido,chamada):
    from copy import deepcopy
    import re
    meta=pedido.response_metadata
    if not meta.get("pares_web_95"):
        return pedido.model_copy(update={"tool_calls":[chamada]})
    k=chamada["id"]
    args=chamada["args"]
    ctx=deepcopy(meta.get("contextos_web_96",{}).get(k) or {})
    local=ctx.get("ente") or {}
    cnpj=local.get("cnpj")
    if (k not in meta.get("autorizadas_web_95",[]) or not re.fullmatch(r"[0-9]{14}",str(cnpj))
        or meta["pares_web_95"].get(k)!=cnpj or ctx.get("modo")!="prefeito" or ctx.get("somente_dipr")
        or not local.get("municipio") or not re.fullmatch("[A-Z]{2}",local.get("uf",""))
        or args.get("ente")!=local["municipio"]+"/"+local["uf"] or args.get("url")
        or args.get("assunto")!="prefeito" or args.get("artigo")):
        raise ValueError("Divergência entre autorização, ente e consulta de titularidade.")
    return pedido.model_copy(update={"tool_calls":[deepcopy(chamada)],
        "response_metadata":{"par_de_prefeitos_12":True,"pedido_v18":ctx}})

def executar_par(state,config,ler,conferir,suspensao,web):
    pedido=state["pedido_48"]
    chamadas=pedido.tool_calls
    vinculo=pedido.response_metadata["pares_web_95"]
    ids=[c["id"] for c in chamadas]
    if (len(chamadas)!=2 or len(set(ids))!=2 or set(ids)!=set(vinculo) or
        pedido.response_metadata.get("autorizadas_web_95")!=ids or
        len(set(vinculo.values()))!=2 or state.get("retornos_48") or
        any(c["name"]!=web or not c["args"].get("ente") or c["args"].get("url")
            or c["args"].get("assunto")!="prefeito" for c in chamadas) or
        len({c["args"]["ente"] for c in chamadas})!=2):
        raise ValueError("Lote de autoridades sem dois vínculos autorizados.")
    locais={c["id"]:individualizar(pedido,c).response_metadata["pedido_v18"]["ente"] for c in chamadas}
    def obter(k):
        if suspensao.is_set():
            return ToolMessage(name=web,tool_call_id=k,status="error",content="Operador suspendeu a leitura.")
        # O executor recebe um estado local e devolve apenas sua leitura, nunca o estado alheio.
        local={**state,"selecionada_48":k,"retornos_48":{}}
        from httpx import HTTPError
        try:
            m=ler(local,local,k,config)["retornos_48"][k]
        except (TimeoutError,ConnectionError,HTTPError):
            return ToolMessage(name=web,tool_call_id=k,status="error",content="Consulta oficial indisponível neste ente.")
        ente=(m.artifact or {}).get("ente") if isinstance(m.artifact,dict) else None
        if m.tool_call_id!=k or m.name!=web or (m.status=="success" and
                (not isinstance(ente,dict) or any(ente.get(a)!=locais[k][a] for a in ("municipio","uf","cnpj")))):
            return ToolMessage(name=web,tool_call_id=k,status="error",content="Origem da leitura não confirmada.")
        return m
    with ThreadPoolExecutor(max_workers=2,thread_name_prefix="portais") as pool:
        tarefas=[pool.submit(copy_context().run,obter,k) for k in ids]
        lidos=conferir(chamadas,[t.result() for t in tarefas])
    return {"retornos_48":{m.tool_call_id:m for m in lidos},"messages":[pedido,*lidos],
            "repasse_48":"","selecionada_48":""}
