"""Prática sem rede. A simulação injeta decisões em memória e nunca altera o grafo em uso."""
import json,sqlite3
from pathlib import Path
from contextlib import closing
from langchain_core.messages import AIMessage,HumanMessage
from langgraph.graph import StateGraph,START,END
from ..agenttool_40 import AgentTool,Encargo

def historico(pasta):
    from ..painel_bloco import historico_local
    ds=historico_local(38,"v131","perguntas_v131_38_1",limite=100)
    if len(ds)!=9:
        print("Esperados nove registros íntegros. Encontrados",len(ds),"· confira conversas/v131 e o bloco_38 no Drive.")
    for d in ds:
        print("Turno",d["turno"],"·",d["status"],"·",d["fidelidade_37"]["status"],"·",d['latencia_s'],"s internos")
    return ds

def comparar(base):
    from ..agenttool_40 import PAPEIS
    from langgraph.prebuilt import tools_condition
    print("Simulação de contratos · nenhum modelo ou serviço externo. Sem veredito real.")
    saidas={}
    for tipo in ("sucesso","recusa","falha"):
        def simular():
            if tipo=="falha":raise TimeoutError("indisponibilidade controlada")
            return {"situacao":"recusa" if tipo=="recusa" else "sucesso"}
        def decisor(state):
            return {"messages":[AIMessage(content=simular()["situacao"])]}
        # Mesmo esquema e nó de ferramentas do ReAct. Substituição local do decisor, sem mudar a 7E.
        g=StateGraph(base["ReActState"])
        g.add_node("model",decisor)
        g.add_node("tools",base["executar_ferramentas"])
        g.add_edge(START,"model")
        g.add_conditional_edges("model",tools_condition)
        g.add_edge("tools","model")
        try:
            individual=g.compile().invoke({"messages":[HumanMessage(content="Ensaio local")]})["messages"][-1].text
        except TimeoutError:individual="turno interrompido"
        at=AgentTool("normas",Encargo(tarefa=tipo,operacao="consulta"),lambda cfg:simular())
        ret=at.delegar()
        primario=AgentTool("cadastro",Encargo(tarefa=tipo,operacao="consulta"),
            lambda cfg:{"situacao":"leitura preservada"}).delegar()
        hier=ret["dados"].get("situacao",ret["status"])
        print(tipo,"· individual",individual,"· AgentTool",hier,"· cadastro",primario["status"],
              "· decisão",ret.get("acao",hier))
        saidas[tipo]=(individual,hier,primario["status"])
    return saidas
