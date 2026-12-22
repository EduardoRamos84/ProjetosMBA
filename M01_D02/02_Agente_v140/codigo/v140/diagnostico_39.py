"""Aula 8 · observação do ReAct original, com checkpoint próprio. Sem chamadas na importação."""
import re
from pathlib import Path
from hashlib import sha256
from uuid import uuid4,uuid5,NAMESPACE_URL
from langchain_core.messages import HumanMessage
from . import observacao_32 as obs

def inventario(base):
    grafo=base["construtor_react"].compile().get_graph()
    return dict(nos=[n for n in grafo.nodes if not n.startswith("__")],
        ferramentas=[t.name for t in base["ferramentas"]],
        caracteres_instrucao=len(base["instrucao_react"].content),
        partes_instrucao=list(base["blocos_prompt"]))

def caminho(base,nome):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,60}",nome):raise ValueError("Escolha nome curto sem espaços.")
    pasta=Path(base["pasta_conversas"])/"bloco_39"
    pasta.mkdir(parents=True,exist_ok=True)
    return pasta/("react_"+nome+".sqlite")

def turno(base,pasta,nome,pergunta,op,detalhar=False):
    arq=caminho(base,nome)
    sessao={"configurable":{"thread_id":"react39_"+nome}}
    with base["abrir_atendimento"](arq,base["construtor_react"]) as (grafo,conn):
        hist=grafo.get_state(sessao).values.get("messages",[])
        n=1+sum(isinstance(m,HumanMessage) for m in hist)
        t=obs.LocalSpanTracer()
        evento=obs.identificar("agente_previdenciario",n)
        evento.update(pedido=uuid4().hex,base="ReAct",perfil="Técnico",origem_bloco=39,
            conversa_id=sha256(nome.encode()).hexdigest(),run_id=str(uuid4()),
            thread_id=str(uuid5(NAMESPACE_URL,"v140/bloco_39/"+nome)),estado="erro")
        class Medido:
            def stream(self,entrada,config,**kwargs):
                return grafo.stream(entrada,config={**config,"callbacks":[*config.get("callbacks",[]),t]},**kwargs)
            def __getattr__(self,k):return getattr(grafo,k)
        token=obs.ATIVO.set(t)
        try:
            base["executar_turno"](Medido(),conn,sessao,n,pergunta,detalhar=detalhar)
            evento["estado"]="concluida"
        finally:
            obs.ATIVO.reset(token)
            if op:
                evento.update(t.pacote())
                try:obs.finalizar(evento,op,Path(pasta)/"logs",True)
                except Exception as exc:print("Falha na telemetria ·",type(exc).__name__)
        return evento

def conversar(base,pasta,nome,op,detalhar=False):
    caminho(base,nome)
    print("ReAct · 39J · use dados públicos. Consultas podem consumir APIs. Digite sair para encerrar.")
    while True:
        q=input("Você: ").strip()
        if q.casefold() in ("sair","/sair"):break
        if q:turno(base,pasta,nome,q,op,detalhar)

def medidas(pasta,nome,bloco,detalhar=False):
    rs=obs.ler(Path(pasta)/"logs",conversa=nome,bloco=bloco,limite=100)
    if not rs:print("Sem rastros locais para a seleção.")
    for r in rs:
        spans=r.get("spans",[])
        llm=[s for s in spans if s["tipo"]=="llm"]
        fontes=[s["nome"] for s in spans if s["tipo"]=="tool" and not s["nome"].startswith("agenttool_")]
        print("Turno",r["turno"],"·",r["estado"],"·",len(llm),"chamadas de modelo ·",
              sum(s["tokens"] for s in llm),"tokens ·",round(r.get("ms",0)/1000,2),"s")
        print("Leituras ·",", ".join(fontes) or "nenhuma")
        if detalhar:obs.mostrar_registro(r,True)
    return rs
