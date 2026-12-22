"""Aula 8 · Agent Delegates to Agent. O objeto da tarefa fica privado na delegação."""
from dataclasses import dataclass
from typing import Callable, Literal
from time import perf_counter

from pydantic import BaseModel, ConfigDict, Field
from langchain_core.tools import StructuredTool
from langchain_core.runnables import RunnableConfig
from langgraph.errors import GraphBubbleUp
from . import observacao_32 as obs

PAPEIS = {"cadastro": "Identificar o ente e examinar declarações e fatos cadastrais.",
          "normas": "Localizar e interpretar dispositivos, indicando o alcance das provas.",
          "temporal": "Conferir datas, períodos de referência, alterações e vigência."}

class Encargo(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    tarefa: str = Field(min_length=1,max_length=160,description="Identificador do pedido autorizado neste turno.")
    operacao: Literal["consulta","parecer"]

@dataclass(frozen=True)
class AgentTool:
    """O Supervisor oferece um contrato por encargo, sem expor o estado como argumento do modelo."""
    papel: str
    encargo: Encargo
    executar: Callable
    def __post_init__(self):
        if self.papel not in PAPEIS or self.papel=="temporal" and self.encargo.operacao!="parecer":
            raise ValueError("Delegação fora da competência.")
    @property
    def nome(self):
        return "agenttool_"+self.papel
    def invoke_isolated(self,tarefa:str,operacao:str,config:RunnableConfig):
        if (tarefa,operacao)!=(self.encargo.tarefa,self.encargo.operacao):
            raise ValueError("Pedido diferente do autorizado.")
        inicio=perf_counter()
        status="SPECIALIST_ERROR"
        try:
            valor=self.executar(config)
            if not isinstance(valor,dict) or not valor:
                raise ValueError("Ausência de entrega.")
            if operacao=="parecer":
                envelopes=valor.get("episodic_memory") or []
                if len(envelopes)!=1 or envelopes[0].get("task_id")!=tarefa or envelopes[0].get("status")!="done":
                    raise ValueError("Parecer ausente ou inválido.")
            status="OK"
            return dict(status=status,especialista=self.papel,tarefa=tarefa,dados=valor)
        except (GraphBubbleUp,InterruptedError):
            raise
        except Exception as erro:
            # Não incluir o texto da exceção, que pode conter a URL, credenciais ou dados pessoais.
            return dict(status=status,especialista=self.papel,tarefa=tarefa,
                        erro=type(erro).__name__,acao="revisao_humana",dados={})
        finally:
            obs.sinal(self.nome+"_"+operacao,estado="confirmado" if status=="OK" else "erro",
                      ms_router=round(1000*(perf_counter()-inicio)))
    def as_tool(self):
        return StructuredTool.from_function(func=self.invoke_isolated,name=self.nome,
            description=PAPEIS[self.papel],args_schema=Encargo)
    def delegar(self,config=None):
        # O Router e o Supervisor já escolheram o destino. Não repetir a classificação por LLM.
        cfg={k:v for k,v in (config or {}).items() if k not in ("run_id","run_name")}
        return self.as_tool().invoke(self.encargo.model_dump(),config=cfg)

def despachar(papel,operacao,tarefa,fn,config,mostrar=print):
    at=AgentTool(papel,Encargo(tarefa=tarefa,operacao=operacao),fn)
    mostrar("Supervisor →",at.nome,"·",operacao)
    resposta=at.delegar(config)
    mostrar(at.nome,"→ Supervisor ·",resposta["status"])
    return resposta

def equipe(papel,agente,estado,config,mostrar):
    pedido=estado.get("pedido_48")
    ident=estado.get("entrada_48") or getattr(pedido,"id",None) or (estado.get("guarda_28") or {}).get("pedido")
    if not ident:raise ValueError("Falta o identificador da tarefa.")
    return despachar(papel,"consulta",str(ident),lambda cfg:agente.invoke(estado,config=cfg),config,mostrar)

def relatar(registros):
    for r in registros:
        print("Turno",r["turno"],"·",r["estado"])
        spans=r.get("spans",[])
        h={s["id"]:s for s in spans}
        t=[s for s in spans if s["tipo"]=="tool" and s["nome"].startswith("agenttool_")]
        for s in t:
            print("  Supervisor →",s["nome"],"→ Supervisor ·",round(s["ms"]/1000,2),"s")
        for m in r.get("marcas",[]):
            if m.get("etapa","").startswith("agenttool_"):
                print(" ",m["etapa"],"·",m.get("estado"))
        if not t:print("  Sem AgentTool registrado. Confira o roteamento e as dispensas.")
        for s in spans:
            pai=h.get(s["pai"])
            vistos=set()
            while pai and "supervis" not in pai["nome"].lower() and pai["id"] not in vistos:
                if pai["tipo"]=="tool":pai=None;break
                vistos.add(pai["id"])
                pai=h.get(pai["pai"])
            if s["tipo"]=="llm" and pai and "supervis" in pai["nome"].lower():
                print("  Chamada do Supervisor ·",s["nome"],round(s["ms"]/1000,2),"s ·",s["tokens"],"tokens")
        print("  Ferramentas de leitura",sum(s["tipo"]=="tool" for s in spans)-len(t),"· delegações",len(t))

def simplificar_entregas(entregas,fontes):
    """Substitui a segunda cópia literal por um vínculo exato no mesmo pedido."""
    indice={(v["fonte"],v["texto"],v["documento"]):k for k,v in fontes.items()
            if k.startswith("E") and isinstance(v,dict) and isinstance(v.get("documento"),(bool,str)) and isinstance(v.get("texto"),str) and isinstance(v.get("fonte"),str)}
    def vincular(c):
        try:chave=indice.get((c["fonte"],c["trecho"],c["documento"]))
        except (KeyError,TypeError):return c
        if not chave:return c
        return {**{k:v for k,v in c.items() if k!="trecho"},"texto_na_passagem":chave}
    return [{**e,"citacoes":[vincular(c) for c in e["citacoes"]]} if e.get("citacoes") else e for e in entregas]

def priorizar_dispositivo(state,novo,buscar):
    """Só adianta uma busca se o cadastro permite identificar um único ato, artigo e PDF."""
    from .autonomia_35 import vigentes,local,tentativas,restrito,VET,LEI,WEB,meta
    from .estabilidade_130 import mesmo,local_valido
    from langchain_core.messages import AIMessage
    itens=vigentes(state)
    if len(novo.tool_calls)!=1 or len(itens)!=1 or itens[0].get("filter_sources"):return novo
    if (state.get("guarda_28") or {}).get("bloqueio") or (state.get("correcao_21") or {}).get("ativa"):return novo
    q,ls=tentativas(state["messages"])
    if restrito(q,itens) or any(meta(m).get("retida_28") for m in ls):return novo
    c=novo.tool_calls[0]
    ctx=novo.response_metadata.get("norma_do_cadastro") or {}
    ente=ctx.get("ente")
    ref=ctx.get("referencia") or {}
    if not local_valido(ente) or not mesmo(ente,*local(itens[0])):return novo
    if ref.get("estado")!="declarada" or len(ref.get("referencias") or [])!=1:return novo
    if not ls and c["name"]==VET and ctx.get("fontes"):
        try:pdf=buscar(ctx,(VET,))
        except (ValueError,KeyError,IndexError,TypeError,OSError):return novo
        if (pdf and len(pdf.tool_calls)==1 and pdf.tool_calls[0]["name"]==LEI
                and pdf.tool_calls[0]["args"].get("norma") and pdf.tool_calls[0]["args"].get("ler_norma")):
            pdf.response_metadata["pdf_prioritario_132"]=True
            return pdf
    if c["name"]==WEB and len(ls)==1 and ls[0].name==LEI and any(
            isinstance(m,AIMessage) and m.response_metadata.get("pdf_prioritario_132")
            and any(t["id"]==ls[0].tool_call_id for t in m.tool_calls) for m in state["messages"]):
        return buscar(ctx)
    if c["name"]==LEI and len(ls)==2 and [m.name for m in ls]==[LEI,VET] and any(
            isinstance(m,AIMessage) and m.response_metadata.get("pdf_prioritario_132")
            and any(t["id"]==ls[0].tool_call_id for t in m.tool_calls) for m in state["messages"]):
        return buscar(ctx,(VET,LEI))
    return novo
