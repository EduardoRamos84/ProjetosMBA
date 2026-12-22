"""Grafo da implantação. O serviço executa a mesma montagem que aparece na 31H."""
import os
import re
import sys
import json
import builtins
import subprocess
import threading
from contextlib import redirect_stdout
from contextvars import Context, copy_context
from functools import lru_cache
from pathlib import Path
from io import StringIO
from tempfile import TemporaryDirectory
from typing_extensions import TypedDict
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph,START,END
from langgraph.config import get_stream_writer
from langgraph.types import interrupt

RAIZ=Path(__file__).resolve().parent
sys.path.insert(0,str(RAIZ if (RAIZ/"v140").is_dir() else RAIZ.parent))
from v140 import governanca as gov
from v140.pacote_31 import CELULAS,BASE,ASSISTANTS_REGISTRY

# Recibo local de disponibilidade no processo real, sem valores de Secrets.
from v140.fontes_110 import disponibilidade
if os.environ.get("PREV_AUTORIZADO")=="1" and (RAIZ/"v140").is_dir():
    recibo=RAIZ/".web-31.json"
    parcial=recibo.with_suffix(f".{os.getpid()}.tmp")
    parcial.write_text(json.dumps(disponibilidade(os.environ)),encoding="utf-8")
    parcial.replace(recibo)

class Entrada(TypedDict):
    requisicao: dict

class Saida(TypedDict):
    entrega: dict

class Sessao(Entrada,Saida,total=False):
    conversa:str
    perfil:str
    numero:int
    mensagens:list
    pausa:dict
    decisao:dict
    etapa:str

@lru_cache(maxsize=1)
def montar():
    """Sem painel no servidor. Apenas a infraestrutura comum e as quatro células do 31."""
    from v140.montagem import Montagem
    fc=json.loads((BASE/"definicoes_31.json").read_text(encoding="utf-8"))
    modelos=json.loads(os.environ["PREV_MODELOS"])
    ns=dict(__name__="__main__", Path=Path, json=json, sys=sys, subprocess=subprocess,
            ESCOLHA_LLM=modelos[0],ESCOLHA_TRIAGEM=modelos[1],ESCOLHA_NORMATIVO=modelos[2])
    with redirect_stdout(StringIO()):
        for k in CELULAS:
            if k=="b7-origem":
                ns["localizar_pasta_versao"]=lambda:BASE
            exec(compile(fc[k],"<v140/"+k+">","exec"),ns)
        ns.update(ATENDIMENTO_V140_PRONTO=True,MODELO_FINAL_18=ns["MODELO_LLM"])
        ns["pasta_conversas"]=Path(os.environ["PREV_CONVERSAS"])
        os.environ["CADPREV_SQLITE"]=str(ns["pasta_conversas"]/"cache_cadprev.sqlite")
        montagem=Montagem(ns,fc,BASE)
        app=montagem.criar(int(os.environ.get("PREV_BLOCO","35" if os.environ.get("PREV_ROUTER_35")=="1" else "31")))
        app.conferir_secrets(modelos[1],modelos[2],os.environ["PREV_BASE"],app.carregar_secret_56)
        app.papeis_padrao_31=dict(app.ORIENTACAO_48)
        app.regras_padrao_31=dict(app.conferir_geral_62.__globals__["regras_62"])
        return app

class Canal:
    """Enviar somente o que o painel exibiria. O cartão é montado pelo cliente."""
    def __init__(self,emitir):
        self.emitir=emitir
        self.console=sys.stdout
    def __getattr__(self,k):
        return getattr(self.console,k)
    def write(self,txt):
        if txt:self.emitir({"texto":gov.mascarar(txt)})
        return len(txt)
    def flush(self):pass
    def cartao_26(self,html,txt):pass

class Sistema:
    def __init__(self,canal):self.stdout=canal
    def __getattr__(self,k):return getattr(sys,k)

def receber(e:Sessao,config:RunnableConfig):
    if os.environ.get("PREV_AUTORIZADO")!="1":
        raise PermissionError("Consultas não autorizadas.")
    req=e["requisicao"]
    nome=req["nome"]
    perfil=config["configurable"].get("perfil")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",nome) or perfil not in ("Técnico","Orientativo"):
        raise ValueError("Identificação do atendimento inválida.")
    if e.get("conversa",nome)!=nome or e.get("perfil",perfil)!=perfil:
        raise ValueError("Conversa ou perfil incompatível com a thread.")
    item=req["item"]
    if not re.fullmatch(r"[a-f0-9]{32}",item["id"]) or not 1<=len(item["texto"].strip())<=4000:
        raise ValueError("Confira o identificador e o tamanho da pergunta.")
    item={**item,"texto":gov.preparar_envio(item["texto"],gov.mascarar)}
    return dict(requisicao={**req,"item":item},conversa=nome,perfil=perfil,
                numero=item["turno"],pausa={},entrega={},decisao=req.get("decisao") or {},etapa="recebido")

_trava=threading.Lock()

def executar_fila(e,emitir,pasta_avulsa):
    # O agente mantém seu histórico e as evidências do curso em SQLite.
    # O servidor controla as threads, os runs e a decisão de retomada.
    app=montar()
    # Derivar do texto original a cada run. Não acumular a preferência da outra thread.
    estilo=ASSISTANTS_REGISTRY[e["perfil"]]["response_style"]
    complemento=" "+estilo+" Preserve as citações solicitadas, as fontes, os números e as ressalvas."
    if e["requisicao"].get("variante_33")=="B":
        complemento+=(" Antes de concluir, confirme o ente e o período no histórico. "
            "Escolha a ferramenta adequada à natureza cadastral ou normativa da informação. "
            "Diferencie declaração e norma. Evite repetir buscas idênticas sem dado novo. "
            "Quando faltar prova, delimite o que pode ser confirmado e peça a informação necessária.")
    app.ORIENTACAO_48={**app.papeis_padrao_31,"supervisor":app.papeis_padrao_31["supervisor"]+complemento}
    regras={**app.regras_padrao_31,"CONFERENCIA":app.regras_padrao_31["CONFERENCIA"]+complemento}
    app.conferir_geral_62.__globals__["regras_62"]=regras
    req=e["requisicao"]
    if os.environ.get("PREV_BLOCO") in ("37","38","40"):
        from v140.fidelidade_37 import modelo_valido,PADRAO
        from v140.resiliencia_37 import politica
        app.RESILIENCIA_37=politica(**req.get("resiliencia_37",{}))
        app.MODELO_AUDITOR_37=modelo_valido(req.get("modelo_auditor_37",PADRAO))
    if os.environ.get("PREV_BLOCO") in ("36","37","38","40"):
        from v140.controle_consenso import limites
        app.ponderar_36.__globals__["LIMITES_DEBATE_36"]=limites(**req.get("limites_consenso",{}))
    item=dict(req["item"])
    nome=e["conversa"]
    tecnico=bool(req["tecnico"]) and e["perfil"]=="Técnico"
    politica=json.loads(os.environ["PREV_POLITICA"])
    app.configurar_28(politica["responsavel"],politica["max_turno"],politica["max_conversa"],politica["juiz"])
    app.suspensao_28.operador=os.environ["PREV_OPERADOR"]
    app.suspensao_28.responsavel=politica["responsavel"]
    app.suspensao_28.is_set=lambda:(RAIZ/".suspenso").is_file()
    app.AVULSA_35=bool(pasta_avulsa)
    app.pasta_conversas=Path(pasta_avulsa or os.environ["PREV_CONVERSAS"])
    if pasta_avulsa:
        item["turno"]=1
    destino=Canal(emitir)
    app.sys=Sistema(destino)
    def imprimir(*args,**kw):
        kw.setdefault("file",destino)
        builtins.print(*args,**kw)
    app.print=imprimir
    modo=os.environ["PREV_BASE"]
    executar=app.executor_26(nome,tecnico,modo_vetorial=modo)
    if executar.modo_vetorial!=modo or req["base"]!=modo:
        raise ValueError("A base solicitada diverge da configurada.")
    decisao=e.get("decisao") or {}
    from contextlib import nullcontext
    from v140.watchdog_38 import escopo
    controle=escopo(req.get("politica_38"),app.RESILIENCIA_37["turno"],app.suspensao_28.is_set) if os.environ.get("PREV_BLOCO") in ("38","40") else nullcontext()
    with controle as vigia:
        try:
            pausa=executar(item,decisao.get("resposta"),decisao.get("pausa_id"))
        except Exception as erro:
            if vigia is not None:
                from v140.incidentes_129 import diagnosticar
                try:emitir({"incidente_129":diagnosticar(erro,vigia)})
                except Exception:pass  # A telemetria não pode encobrir a falha original.
            raise
    if pausa:
        if pasta_avulsa:
            return dict(etapa="retida",entrega={"id":item["id"],"status":"retida","sem_retomada":True})
        return dict(etapa="aguardando",pausa=pausa,decisao={})
    thread,db,_=app.caminhos_26(nome)
    registro=next(r for r in reversed(app.sup21.resumo(db)) if r["id"]==item["id"] and r["thread"]==thread)
    if registro["turno"]!=item["turno"]:
        raise RuntimeError("Entrega de outro turno.")
    from v140.observacao_32 import registrar_auditoria
    registrar_auditoria(registro)
    medidas=registro["producao_30"]
    if medidas["modo"]!=modo:
        raise RuntimeError("Modo não confirmado na auditoria.")
    g=registro["governanca_28"]
    detalhes={k:registro[k] for k in ("pergunta","entes_cartao_95","status","resumo_draa_95","cobertura_95") if k in registro}
    detalhes["governanca_28"]={"entrada":{"acao":g["entrada"]["acao"]},
            "entrada_sanitizada":g.get("entrada_sanitizada",item["texto"]),
            "evidencias_95":[{"reuso":True} for ev in g.get("evidencias_95",[]) if ev.get("reuso")]}
    busca=[{k:ev[k] for k in ("solicitado","usado","consultas_rpc","artigo_confirmado","total","candidatos","ms")
            if k in ev and isinstance(ev[k],(str,int,float,bool))}
           for ev in medidas["eventos"] if ev.get("etapa")=="vetorial"]
    resultado=dict(id=item["id"],turno=item["turno"],status=registro["status"],final=registro["final"],
                   cartao=detalhes,modo=modo,vetores=busca,
                   web=[ev for ev in medidas["eventos"] if ev.get("etapa") in ("web","controle_web")],vinculos=medidas.get("vinculos",[]))
    if g.get("router_35"):
        resultado["router_35"]=g["router_35"]
    if req.get("variante_33") in ("A","B"):
        resultado["variante_33"]=req["variante_33"]
    return dict(etapa="entregue",entrega=gov.mascarar(resultado),pausa={},decisao={})

def registrar_mensagens(e,resultado):
    # Contabilizar somente a troca visível. O conteúdo já pertence ao registro do turno.
    if resultado["etapa"]=="entregue":
        pedido=resultado["entrega"]["id"]
        anteriores=e.get("mensagens",[])
        if not any(m["pedido"]==pedido for m in anteriores):
            anteriores=anteriores+[dict(pedido=pedido,papel=p) for p in ("usuario","assistente")]
        resultado["mensagens"]=anteriores
        resultado["entrega"]["messages_in_thread"]=len(anteriores)
    return resultado

def atendimento_observado(e,emitir,pasta):
    from v140.observacao_32 import ATIVO, LocalSpanTracer
    if not e["requisicao"].get("observar_32"):return executar_fila(e,emitir,pasta)
    t=LocalSpanTracer()
    token=ATIVO.set(t)
    try:
        return executar_fila(e,emitir,pasta)
    finally:
        ATIVO.reset(token)
        emitir({"observacao_32":t.pacote()})

def atender(e:Sessao):
    canal=get_stream_writer()
    origem=copy_context()
    def emitir(evento):
        origem.copy().run(canal,evento)
    with _trava:
        # Não herdar o checkpointer do servidor dentro da gravação SQLite já adotada na disciplina.
        if e["requisicao"].get("avulsa"):
            with TemporaryDirectory(prefix="consulta_avulsa_") as pasta:
                return registrar_mensagens(e,Context().run(atendimento_observado,e,emitir,pasta))
        return registrar_mensagens(e,Context().run(atendimento_observado,e,emitir,None))

def aguardar(e:Sessao):
    pausa=e["pausa"]
    resposta=interrupt({"pedido":e["requisicao"]["item"]["id"],**pausa})
    if resposta.get("pausa_id")!=pausa["id"] or resposta.get("pedido")!=e["requisicao"]["item"]["id"]:
        raise ValueError("A decisão não está vinculada a esta pausa.")
    return {"decisao":resposta,"etapa":"retomada"}

def construir_servico():
    g=StateGraph(Sessao,input_schema=Entrada,output_schema=Saida)
    g.add_node("receber",receber)
    g.add_node("atendimento_31",atender)
    g.add_node("decisao_humana",aguardar)
    g.add_edge(START,"receber")
    g.add_edge("receber","atendimento_31")
    g.add_conditional_edges("atendimento_31",lambda e:"revisar" if e["etapa"]=="aguardando" else "fim",
                            {"revisar":"decisao_humana","fim":END})
    g.add_edge("decisao_humana","atendimento_31")
    return g.compile(name="Agente Previdenciário · 31I")

grafo=construir_servico()
