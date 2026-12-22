"""Ensaio isolado. O servidor real não importa este módulo nem recebe chaves da simulação."""
from uuid import UUID
from uuid import uuid4
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph,START,END,MessagesState
from langgraph.prebuilt import ToolNode
from langsmith import tracing_context
from v140 import observacao_32 as obs

def simular(com_falha,op,pasta):
    from v140.vetores_30 import CONSULTA,DIMENSOES,consultar
    import numpy as np
    SIMULATE_TOOL_FAILURE={"active":False}
    def transporte(nome,corpo):
        if nome!=CONSULTA or corpo["filter"]["escopo"]!="DF":raise AssertionError("Escopo divergente.")
        if SIMULATE_TOOL_FAILURE["active"]:raise TimeoutError("RPC vetorial simulada · HTTP 504")
        return []
    @tool
    def consultar_supabase(escopo:str)->str:
        """Testa o contrato de leitura vetorial com um transporte local."""
        v=np.zeros(DIMENSOES,dtype=np.float32)
        v[0]=1
        registros=consultar(v,escopo,1,transporte=transporte)
        return str(len(registros))
    def triagem(state):
        return {"messages":[AIMessage(content="",tool_calls=[dict(id=uuid4().hex,name="consultar_supabase",
                args={"escopo":"DF"},type="tool_call")])]}
    grafo=StateGraph(MessagesState)
    grafo.add_node("triagem",triagem)
    grafo.add_node("ferramentas",ToolNode([consultar_supabase],handle_tool_errors=False))
    grafo.add_edge(START,"triagem")
    grafo.add_edge("triagem","ferramentas")
    grafo.add_edge("ferramentas",END)
    fluxo=grafo.compile()
    caso="simulacao_rpc_timeout" if com_falha else "simulacao_rpc_controle"
    d=obs.identificar(caso)
    d.update(thread_id=str(uuid4()),run_id=str(uuid4()),base="SUPABASE",estado="ok")
    tracer=obs.LocalSpanTracer()
    cfg=RunnableConfig(run_id=UUID(d["run_id"]),run_name=caso,tags=["simulado","rpc"],
                  metadata={"simulado":True},callbacks=[tracer],configurable={"thread_id":d["thread_id"]})
    SIMULATE_TOOL_FAILURE["active"]=bool(com_falha)
    try:
        with tracing_context(enabled=False):
            fluxo.invoke({"messages":[]},config=cfg)
    except TimeoutError:
        if not com_falha:raise
        d.update(estado="erro",erro="TimeoutError · RPC simulada · HTTP 504")
        print("Exceção capturada · TimeoutError · RPC vetorial simulada · HTTP 504")
    finally:
        SIMULATE_TOOL_FAILURE["active"]=False
    d.update(tracer.pacote())
    d["marcas"]=[dict(etapa="rpc",origem="simulado",escopo="DF",estado=d["estado"])]
    erros=[x for x in d["spans"] if x["estado"]=="erro"]
    if com_falha and not any(s["tipo"]=="tool" and s["erro"]=="TimeoutError" for s in erros):
        raise AssertionError("O timeout não atingiu a ferramenta.")
    if not com_falha and erros:raise AssertionError("Falha inesperada no controle.")
    obs.finalizar(d,op,pasta)
    if op["local"]:obs.imprimir(d)
    return d

def conferir_a(lista):
    grupos={}
    for d in lista:
        if d.get("thread_id") and d.get("local"):
            grupos.setdefault(d["thread_id"],{})[d["turno"]]=d
    for turno in grupos.values():
        if 1 not in turno or 2 not in turno:continue
        for n in [1,2]:
            d=turno[n]
            marcos=d["marcas"]
            achou=lambda etapa,**itens:any(x["etapa"]==etapa and all(x.get(k)==v for k,v in itens.items()) for x in marcos)
            print("A"+str(n),"· mesma thread ·",d['thread_id'],"·",d['estado'])
            print("Filtro DF e artigo confirmado",achou("vetorial",escopo="DF",artigo=True,usado="SUPABASE"),
                  "· referência retomada",achou("planejamento",origem="retomada",ente="DF",artigo=True),
                  "· fonte na resposta",any(x.get("etapa")=="entrega" and x.get("fontes",0)>0 for x in marcos))
        print("A2 · filtro pelo trecho e nova leitura confirmada",achou("vetorial",filtro_por_trecho=True,revalidado=True),
              "· citação vinculada",achou("entrega",citacao_literal=True),
              "· Triagem RPPS e taxa de administração",achou("triagem",regime_rpps=True,tema_taxa_administracao=True))
        print("Conferir no cartão se A2 cita somente a passagem que identifica a base de cálculo e a fonte.")
        return
    print("Execute A com registro local ou consulte os marcos do trace no LangSmith.")

def historico_a(projeto,nome):
    """Ler apenas o incidente arquivado. Sem dependência do banco durante o atendimento."""
    import sqlite3,json,re
    from contextlib import closing
    from pathlib import Path
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",nome):raise ValueError("Nome de conversa inválido.")
    thread="cooperacao_31I_"+nome
    arq=Path(projeto)/"conversas"/"v103"/(thread+".sqlite")
    if not arq.is_file():
        print("Histórico da v103 ausente neste Drive. A v140 pode ser analisada separadamente.")
        return []
    if Path(str(arq)+"-wal").exists() and Path(str(arq)+"-wal").stat().st_size:
        print("A base ainda tem alterações pendentes. Use uma cópia encerrada para a referência anterior.")
        return []
    with closing(sqlite3.connect(arq.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        registros=[json.loads(l[0]) for l in db.execute("SELECT conteudo FROM auditoria_21 ORDER BY rowid LIMIT 2")]
    resumo=[]
    for r in registros:
        if r["thread"]!=thread:raise ValueError("A conversa e o arquivo divergem.")
        eventos=[e for e in r["producao_30"]["eventos"] if e.get("etapa")=="vetorial"]
        linha=dict(turno=r["turno"],ente=r["triagem"].get("ente"),escopo=[e.get("escopo") for e in eventos],
                    mecanismo=[e.get("usado") for e in eventos],fontes=len(r["final"].get("fontes",[])),
                    estado=r["status"],segundos=r["latencia_s"])
        resumo.append(linha)
        print("Histórico local v103 ·",linha)
    return resumo
