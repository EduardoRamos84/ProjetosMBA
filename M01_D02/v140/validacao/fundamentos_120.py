"""Verificações didáticas opcionais. Não faz parte do pacote de atendimento."""
import json
from io import StringIO
from pathlib import Path
from unittest import TestLoader, TextTestRunner

BASE=Path(__file__).resolve().parents[1]
# Uma referência de célula é localização, não prova da execução do atendimento.
REFERENCIAS={
 1:("Estado, isolamento, alteração e tratamento do histórico",
    "b4a b4b b4c b4d b5a b5b b5c b5g-v07 b6-base-prompts b6-llm-base"),
 2:("ReAct, primeira ferramenta, busca semântica, Reflexion e replanejamento",
    "b7-grafo b7-atender b8a b8b b9-prova b9c b10a b10c b11b b11c b11d"),
 3:("Supervisor, cinco workflows, cooperação, arbitragem e TDG",
    "b12b b13b b14b b15b b16c b17a b18b b19-grafo b19-revisao b20e-codigo b21d-codigo"),
 4:("A2A, streaming, autorização e retomada. ACP tem justificativa no 23",
    "b22a-codigo b22b-codigo b22d-codigo b24a-codigo b24b-codigo b24f-codigo b25c-codigo b25f-codigo"),
 5:("Queue, guardrails, avaliação de risco e controle humano",
    "b26f-codigo b26g-codigo b28f-codigo b28g-codigo b29f-codigo b29i-codigo b29k-codigo"),
 6:("Bases vetoriais, serviço, observação e avaliação",
    "b30f-codigo b30m-codigo b31i-codigo b31q-codigo b32i-codigo b32k-codigo b33h-codigo b33i-codigo b33n-codigo"),
 7:("Auditoria, Agent Router e consenso",
    "b35j-codigo b35k-1-codigo b36h-1-codigo b36j-codigo b36k-consenso-codigo"),
}

def localizar(aula):
    nb=json.loads(next(BASE.glob("*v0_140.ipynb")).read_text(encoding="utf-8"))
    codigos={c["id"]:"".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code"}
    tema,chaves=REFERENCIAS[aula]
    ausentes=[k for k in chaves.split() if not codigos.get(k,"").strip()]
    if ausentes:raise ValueError(f"Aula {aula} · faltam {ausentes}")
    return dict(aula=aula,tema=tema,celulas=chaves.split())

def executar_suite(modulo):
    import importlib
    suite=TestLoader().loadTestsFromModule(importlib.import_module("."+modulo,__package__))
    saida=StringIO()
    res=TextTestRunner(stream=saida).run(suite)
    if not res.wasSuccessful() or res.testsRun==0 or res.skipped:
        raise RuntimeError(saida.getvalue()[-1500:])
    return res.testsRun

def praticar(aula):
    rel=localizar(aula)
    if aula==1:
        from langgraph.graph import StateGraph,START,END,MessagesState
        from langgraph.checkpoint.memory import InMemorySaver
        from langchain_core.messages import HumanMessage,AIMessage,merge_message_runs,filter_messages,trim_messages
        g=StateGraph(MessagesState)
        g.add_node("receber",lambda s:{"messages":[AIMessage(content="Registro local")]})
        g.add_edge(START,"receber")
        g.add_edge("receber",END)
        app=g.compile(checkpointer=InMemorySaver())
        x,y=[{"configurable":{"thread_id":n}} for n in ("primeira","segunda")]
        app.invoke({"messages":[HumanMessage(content="ente A",id="ente")]},x)
        app.invoke({"messages":[HumanMessage(content="ente B",id="ente")]},y)
        app.update_state(x,{"messages":[HumanMessage(content="ente C",id="ente")]})
        a,b=[app.get_state(c).values["messages"] for c in (x,y)]
        u=filter_messages(a,include_types=["human"])+[HumanMessage(content="exercício")]
        unidas=merge_message_runs(u)
        curta=trim_messages(a,max_tokens=1,token_counter=len,strategy="last")
        if not (a[0].content=="ente C" and b[0].content=="ente B" and len(unidas)==1
                and "exercício" in unidas[0].content and len(curta)==1 and len(a)==2):
            raise AssertionError("Falha na gestão de mensagens ou no isolamento.")
        rel["ensaio"]="Duas threads, edição isolada e três operações sobre o histórico."
    elif aula==2:
        from langchain_core.messages import AIMessage,ToolMessage
        from langchain_core.tools import tool
        from langgraph.prebuilt import ToolNode,tools_condition
        @tool
        def tamanho(texto:str)->int:
            """Conte caracteres da entrada de controle."""
            return len(texto)
        msg=AIMessage(content="",tool_calls=[dict(id="chamada",name="tamanho",args={"texto":"RPPS"})])
        from langgraph.graph import StateGraph,START,END,MessagesState
        g=StateGraph(MessagesState)
        g.add_node("tools",ToolNode([tamanho]))
        g.add_edge(START,"tools")
        g.add_edge("tools",END)
        volta=g.compile().invoke({"messages":[msg]})["messages"][-1]
        if not (tools_condition([msg])=="tools" and isinstance(volta,ToolMessage)
                and volta.content=="4" and volta.tool_call_id=="chamada"
                and tools_condition([AIMessage(content="ok")])=="__end__"):
            raise AssertionError("Falha no despacho da ferramenta.")
        rel["ensaio"]="ToolCall sintético, ToolNode, retorno vinculado e parada. Busca e planejamento apenas localizados."
    elif aula==3:
        from langgraph.graph import START,END,StateGraph
        from typing import TypedDict,Annotated
        from operator import add
        class Estado(TypedDict):
            entregas:Annotated[list,add]
            total:int
        g=StateGraph(Estado)
        for nome in ("cadastro","normas","temporal"):
            g.add_node(nome,lambda s,n=nome:{"entregas":[n]})
            g.add_edge(START,nome)
        g.add_node("conferir",lambda s:{"total":len(set(s["entregas"]))})
        g.add_edge(["cadastro","normas","temporal"],"conferir")
        g.add_edge("conferir",END)
        if g.compile().invoke({"entregas":[]})["total"]!=3:raise AssertionError("Junção incompleta.")
        rel["ensaio"]="Três ramos com reducer aditivo e junção única. Não avalia a qualidade dos pareceres."
    elif aula==4:
        from langgraph.graph import START,END,StateGraph
        from langgraph.checkpoint.memory import InMemorySaver
        from langgraph.types import interrupt,Command
        from typing import TypedDict
        class Autorizacao(TypedDict):
            liberar:bool
        g=StateGraph(Autorizacao)
        g.add_node("humano",lambda s:{"liberar":interrupt("Autorizar?") is True})
        g.add_edge(START,"humano")
        g.add_edge("humano",END)
        app=g.compile(checkpointer=InMemorySaver())
        for i,ok in enumerate((False,True)):
            cfg={"configurable":{"thread_id":f"controle-{i}"}}
            pausa=app.invoke({"liberar":False},cfg)
            if not pausa.get("__interrupt__") or app.invoke(Command(resume=ok),cfg)["liberar"] is not ok:
                raise AssertionError("Autorização não preservada.")
        rel["ensaio"]="Pausa, recusa e autorização em sessões distintas. A2A e streaming localizados no principal."
    elif aula==5:
        rel["testes_da_fila"]=executar_suite("verificar_fila")
    elif aula==6:
        from ..pacote_31 import gerar_manifesto
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as d:
            dados=json.loads(gerar_manifesto(d).read_text())
            if not dados["graphs"] or not dados["auth"]:raise AssertionError("Manifesto incompleto.")
        rel["ensaio"]="Manifesto do próprio serviço com grafo e autenticação. Etapas completas nas seções 30 a 33."
    elif aula==7:
        from .verificar_auditoria_111 import inspecionar_34
        rel["inventario"]=inspecionar_34(BASE)
        rel["ensaio"]="Leitura estrutural do 34. Despacho e consenso têm laboratórios próprios."
    return rel
