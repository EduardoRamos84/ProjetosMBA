"""Mesmo núcleo e contrato em duas implementações de orquestração independentes."""
from functools import lru_cache
from typing import TypedDict
from . import dominio_41 as d

class Estado(TypedDict,total=False):
    entrada: dict
    dados: dict
    rota: list[str]
    erro: str
    refs: list
    alvo: dict
    saida: dict

@lru_cache(maxsize=1)
def grafo():
    from langgraph.graph import StateGraph,START,END
    g=StateGraph(Estado)
    for f in (d.receber,d.validar,d.extrair,d.conciliar,d.preparar,d.emitir,d.recusar):
        g.add_node(f.__name__,f)
    g.add_edge(START,"receber")
    g.add_edge("receber","validar")
    for etapa,proxima in (("validar","extrair"),("extrair","conciliar"),("conciliar","preparar")):
        g.add_conditional_edges(etapa,lambda s:bool(s["erro"]),{True:"recusar",False:proxima})
    g.add_edge("preparar","emitir")
    for fim in ("emitir","recusar"):g.add_edge(fim,END)
    return g.compile(name="triagem_referencia_41")

@lru_cache(maxsize=1)
def cadeia():
    from langchain_core.runnables import RunnableLambda,RunnableBranch
    def etapa(f):
        return RunnableLambda(lambda s:{**s,**f(s)},name=f.__name__)
    def ou_recusar(proxima):
        return RunnableBranch((lambda s:bool(s["erro"]),etapa(d.recusar)),proxima)
    fim=etapa(d.preparar)|etapa(d.emitir)
    consenso=etapa(d.conciliar)|ou_recusar(fim)
    leitura=etapa(d.extrair)|ou_recusar(consenso)
    return etapa(d.receber)|etapa(d.validar)|ou_recusar(leitura)

def executar(entrada,framework="LangGraph"):
    adaptador={"LangGraph":grafo,"LangChain LCEL":cadeia}[framework]()
    # Contrato externo sem mensagens de usuário nem o cadastro completo.
    s=adaptador.invoke({"entrada":entrada})
    return {"rota":s["rota"],**s["saida"]}

def comparar(entrada):
    resultados={nome:executar(entrada,nome) for nome in ("LangGraph","LangChain LCEL")}
    for nome,r in resultados.items():
        print(nome,"·",len(r["rota"]),"etapas ·"," → ".join(r["rota"]))
        print(" ",r["decisao"],"·",r["motivo"],r["alvo"] or "")
    print("Saída e percurso iguais ·", "sim" if len({str(r) for r in resultados.values()})==1 else "não")
    return resultados
