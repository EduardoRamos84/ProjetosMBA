"""Leitura local posterior ao atendimento. Não disponibiliza fatos para os agentes."""
from collections import Counter
from . import painel_bloco as painel
from .routing_35 import CAPABILITY_GRAPH
from .despacho_35 import areas

def auditar_router(versao,nome,bloco=35):
    linhas=painel.historico_local(bloco,versao,nome,100)
    if not linhas:print("Sem auditoria persistente para a seleção.")
    saida=[]
    for a in linhas:
        g=a.get("governanca_28",{})
        r=g.get("router_35") or {}
        falhas=[]
        pares=r.get("pares",[])
        destinos=areas(pares)
        for p in pares:
            permitido=CAPABILITY_GRAPH.get((p["action"],p["resource"]))
            if p["destino"]!=(permitido or "—"):falhas.append("destino diferente da matriz")
            if not permitido and r.get("status")=="autorizado":falhas.append("par ausente")
        if r and r.get("pedido")!=a["id"]:falhas.append("identificador do pedido")
        if r.get("status")=="autorizado" and not pares:falhas.append("autorização sem intenção")
        if r.get("motivo") in ("vedada","ente") and (g.get("leituras") or g.get("passos")):falhas.append("atividade antes de liberação")
        for d in r.get("delegacoes",[]):
            if not d["autorizado"]:continue
            papel={"enviar_a2a":"normas","equipe_cadastral":"cadastro"}.get(d["destino"])
            apoio=tuple(d.get("apoio",[]))
            if apoio and not CAPABILITY_GRAPH.get(apoio):falhas.append("apoio sem registro")
            if papel and papel not in destinos and not apoio:falhas.append("equipe fora do escopo")
        resultado=dict(turno=a["turno"],status=r.get("status","controle anterior ao Router"),pares=pares,
                       leituras=g.get("leituras",[]),delegacoes=r.get("delegacoes",[]),
                       reuso=r.get("reuso_turno"),complemento=bool(r.get("complemento_recebido")),
                       motivo=r.get("motivo"),divergencias=sorted(set(falhas)))
        print("Turno",a["turno"],"·",resultado["status"],"·",resultado["motivo"] or "sem despacho")
        for p in pares:print("  ",p["action"],"·",p["resource"],"→",p["destino"])
        print("  Leituras",resultado["leituras"],"· reuso",resultado["reuso"],"· complemento",resultado["complemento"])
        for d in resultado["delegacoes"]:print("  ",d["destino"],"·","permitida" if d["autorizado"] else "retida",d.get("apoio",""))
        if falhas:print("  Revisar",resultado["divergencias"])
        saida.append(resultado)
    return saida

def consolidar(resultados):
    sessoes={}
    for r in resultados:
        k=r["conversa"]
        grupo=sessoes.setdefault(k,{"entregas":0,"estados":Counter(),"ms":0,"tokens":0,"sem_medicao":0,"rotas":Counter()})
        grupo["entregas"]+=1
        grupo["estados"][r["status"]]+=1
        grupo["ms"]+=r["tempo_total_ms"]
        grupo["rotas"][(r.get("router") or {}).get("status","sem Router")]+=1
        if r.get("tokens_medidos") is None:grupo["sem_medicao"]+=1
        else:grupo["tokens"]+=r["tokens_medidos"]
    for nome,g in sessoes.items():
        print(nome,"·",g["entregas"],"entregas ·",dict(g["estados"]),"·",dict(g["rotas"]),
              "·",round(g["ms"]/1000,2),"s · tokens medidos",g["tokens"],"· sem medida",g["sem_medicao"])
    print("Total observado ·",len(sessoes),"sessões ·",len(resultados),"turnos")
    return sessoes

def examinar_sessoes(nomes,bloco=35):
    resumo={}
    for nome in dict.fromkeys(nomes):
        linhas=painel.historico_local(bloco,"v140",nome,100)
        rota=auditar_router("v140",nome,bloco) if bloco in (35,36,37,38,40) else []
        dados=[]
        for a in linhas:
            g=a.get("governanca_28",{})
            dados.append(dict(turno=a["turno"],estado=a["status"],fontes=len(a["final"]["fontes"]),
                leituras=g.get("leituras",[]),intervencoes=len(a.get("intervencoes_25") or []),
                complemento=bool((g.get("router_35") or {}).get("complemento_recebido")),
                cobertura=a.get("cobertura_35",[]),isoladas=g.get("isoladas",[])))
        resumo[nome]=dict(roteamento=rota,entregas=dados)
        print(nome,"·",len(linhas),"entregas",dados)
    if not nomes:print("Informe os nomes das sessões ou abra uma bateria já executada.")
    return resumo
