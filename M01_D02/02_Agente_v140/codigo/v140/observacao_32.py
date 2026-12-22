"""Bloco 32. Eventos nativos da execução real, sem transportar prompts ou documentos."""
from contextvars import ContextVar
from datetime import datetime, timezone, timedelta
from pathlib import Path
from threading import RLock
from uuid import UUID, uuid4
from time import perf_counter, sleep
import json
import re
import os
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableConfig

ATIVO=ContextVar("monitor_do_run_32",default=None)
PROJETO="M01-D02-v140"
def nome_seguro(x,padrao):
    return x if isinstance(x,str) and re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_.:-]{0,73}",x) else padrao

def sinal(etapa,**campos):
    t=ATIVO.get()
    if t is not None:
        t.marcar(etapa,**campos)

def configuracao(cfg):
    t=ATIVO.get()
    if t is None:return cfg
    return RunnableConfig(**{**cfg,"callbacks":[*cfg["callbacks"],t],"tags":["v140","agente"],
                            "run_name":"grafo_previdenciario","metadata":{"bloco":32}})

class LocalSpanTracer(BaseCallbackHandler):
    """Um callback por run. Também captura os filhos das equipes e das ferramentas."""
    run_inline=True
    def __init__(self):
        self.trava=RLock()
        self.inicio=perf_counter()
        self.spans={}
        self.ignorados={}
        self.marcas=[]
    def marcar(self,etapa,**campos):
        permitidos={"autorizado","bloqueado","esclarecer","indisponivel","DF","FEDERAL","LOCAL","INDEFINIDO","SUPABASE","FAISS","HIBRIDO","fora do recorte","indisponível","prazo esgotado",
                    "retomada","explicita","sem_retomada","aprovada","parcial","retida","datada",
                    "permitir","reter","prazo","acesso","conexao","outra","simulado","antes","depois","erro"}
        dados={k:v for k,v in campos.items() if k in {"intencoes","delegacoes","ms_router","bloqueios","reuso_turno","sem_leitura","ente","escopo","origem","artigo","fontes","estado",
            "consultas","usado","trecho","candidatos","esclarecer","falha_web","juiz","provas","revalidado","filtro_por_trecho","citacao_literal","regime_rpps","tema_taxa_administracao","reuso","web","entrada","saida","selecionados","tokens","vinculos"}
            and (isinstance(v,(bool,int)) or (isinstance(v,str) and v in permitidos))}
        if etapa.startswith("agenttool_"):
            dados["duracao_ms"]=max(0,int(campos.get("ms_router",0)))
            dados.pop("ms_router",None)
            if campos.get("estado") in ("erro","confirmado"):dados["estado"]=campos["estado"]
        if etapa=="resiliencia_38":
            for k,v in campos.items():
                if k in {"chamadas","timeouts","repeticoes","contingencias"} and type(v)==int and 0<=v<=100:dados[k]=v
                if k=="estado" and v in ("concluida","suspensao","contrato_decisao","prazo_decisao","prazo_turno","limite_operacoes"):dados[k]=v
        if etapa in {"resumo_consenso","consenso_ponderado"}:
            # Somente medidas e categorias fechadas. Pareceres e fontes ficam na trilha local.
            categorias={"criterio":{"suficiencia","presenca"},
                        "modo":{"autônomo","histórico","reprodução controlada","conferência documental","verificação da prova"},
                        "estado":{"suficiente","confirmado","revisão","limite","arbitragem","acordo inicial",
                                  "sem divergência comparável","sem evidência elegível","pareceres insuficientes",
                                  "abstenção","abstenção · prova incompatível","abstenção · recortes múltiplos"}}
            for fase in ("na avaliação inicial","após debate"):
                for resultado in ("suficiente","revisão"):
                    categorias["estado"].add(f"convergência {fase} · {resultado}")
            for k,v in campos.items():
                if k in categorias and isinstance(v,str) and v in categorias[k]:dados[k]=v
                if k in {"rodadas","chamadas","abstencoes"} and type(v) is int and 0<=v<=15:dados[k]=v
                if k in {"media_final","dispersao"} and type(v) in (int,float) and 0<=v<=1:dados[k]=v
                if k=="debate" and isinstance(v,bool):dados[k]=v
        with self.trava:
            self.marcas.append(dict(etapa=nome_seguro(etapa,"evento"),**dados))
    def _abrir(self,tipo,nome,run_id,pai):
        with self.trava:
            while str(pai) in self.ignorados:pai=self.ignorados[str(pai)]
            self.spans[str(run_id)]={"id":str(run_id),"pai":str(pai) if pai else None,"tipo":tipo,
                "nome":nome_seguro(nome,tipo),"inicio":round((perf_counter()-self.inicio)*1000,3),
                "estado":"aberto","ms":0,"in":0,"out":0,"tokens":0}
    def _fechar(self,run_id,erro=None,uso=None):
        with self.trava:
            x=self.spans.get(str(run_id))
            if not x:return
            x["ms"]=round(max(0,(perf_counter()-self.inicio)*1000-x["inicio"]),3)
            x["estado"]="ok" if erro is None else "erro"
            if erro is not None:x["erro"]=nome_seguro(type(erro).__name__,"Exception")
            if uso:
                x["in"]=int(uso.get("input_tokens") or uso.get("prompt_tokens") or 0)
                x["out"]=int(uso.get("output_tokens") or uso.get("completion_tokens") or 0)
                x["tokens"]=int(uso.get("total_tokens") or x["in"]+x["out"])
    def on_chain_start(self,serialized,inputs,*,run_id,parent_run_id=None,name=None,metadata=None,**kw):
        nome=name or (serialized or {}).get("name") or "chain"
        no=(metadata or {}).get("langgraph_node")
        if str(nome).startswith(("Runnable","_write","ChannelWrite","Branch","__")):
            with self.trava:self.ignorados[str(run_id)]=str(parent_run_id) if parent_run_id else None
            return
        self._abrir("node" if no==nome else "chain",nome,run_id,parent_run_id)
    def on_tool_start(self,serialized,input_str,*,run_id,parent_run_id=None,**kw):
        self._abrir("tool",(serialized or {}).get("name","tool"),run_id,parent_run_id)
    def on_llm_start(self,serialized,prompts,*,run_id,parent_run_id=None,metadata=None,**kw):
        self._abrir("llm",(metadata or {}).get("ls_model_name") or (serialized or {}).get("name","llm"),run_id,parent_run_id)
    def on_chat_model_start(self,serialized,messages,**kw):
        self.on_llm_start(serialized,None,**kw)
    def on_llm_end(self,response,*,run_id,**kw):
        g=response.generations
        msg=getattr(g[0][0],"message",None) if g and g[0] else None
        uso=getattr(msg,"usage_metadata",None) or (response.llm_output or {}).get("token_usage",{})
        self._fechar(run_id,uso=uso)
    def on_chain_end(self,outputs,*,run_id,**kw):self._fechar(run_id)
    def on_tool_end(self,output,*,run_id,**kw):
        erro_delegacao=isinstance(output,dict) and output.get("status")=="SPECIALIST_ERROR"
        self._fechar(run_id, RuntimeError() if getattr(output,"status",None)=="error" or erro_delegacao else None)
    def on_chain_error(self,error,*,run_id,**kw):self._fechar(run_id,error)
    on_tool_error=on_chain_error
    on_llm_error=on_chain_error
    def pacote(self):
        with self.trava:
            return dict(spans=[x.copy() for x in self.spans.values()],marcas=list(self.marcas),
                        ms=round((perf_counter()-self.inicio)*1000,3))
    def print_report(self,titulo):
        imprimir(dict(self.pacote(),caso=titulo))

def registrar_auditoria(r):
    t=ATIVO.get()
    if t is None:return
    if r.get("resiliencia_38"):
        c=r["resiliencia_38"]
        t.marcar("resiliencia_38",estado=c["motivo"] or "concluida",chamadas=c["chamadas"],
                 timeouts=c["timeouts"],repeticoes=c["repeticoes"],contingencias=c["contingencias"])
    if r.get("fidelidade_37"):
        aud=r["fidelidade_37"]
        t.marcar("fidelidade_37",estado=aud["status"],chamadas=aud["chamadas"],
                 modelo=aud["modelo"],tokens=aud["tokens"])
    for protocolo in r.get("consenso_36",[]):
        consumo=protocolo.get("consumo") or {}
        t.marcar("resumo_consenso",estado=protocolo.get("situacao",protocolo.get("decisao")),
                 criterio=protocolo.get("criterio"),media_final=protocolo.get("media_final"),
                 dispersao=protocolo.get("dispersao_final"),debate=protocolo.get("houve_debate"),
                 chamadas=consumo.get("chamadas"),tokens=consumo.get("tokens"))
        for item in protocolo.get("debates",[]):
            t.marcar("consenso_ponderado",estado=protocolo["decisao"],rodadas=len(item["rodadas"]),
                     abstencoes=len(item["abstencoes"]),modo=item.get("modo","histórico"))
    rota=(r.get("governanca_28") or {}).get("router_35")
    if rota:
        t.marcar("agent_router",estado=rota["status"],intencoes=len(rota["pares"]),
                 delegacoes=len(rota["delegacoes"]),ms_router=round(rota["ms"]),
                 bloqueios=len(rota.get("bloqueados",[])),reuso_turno=rota.get("reuso_turno",0),
                 sem_leitura=sum(i["sem_leitura"] for i in r.get("cobertura_35",[])))
    ente=(r.get("triagem") or {}).get("ente")
    t.marcar("triagem",ente="DF" if ente in ("Distrito Federal","Distrito Federal/DF","DF") else
             "FEDERAL" if ente in ("União","Brasil") else "LOCAL" if ente else "INDEFINIDO",
             esclarecer=bool((r.get("triagem") or {}).get("requer_esclarecimento")),
             regime_rpps=(r.get("triagem") or {}).get("regime")=="RPPS",
             tema_taxa_administracao=(r.get("triagem") or {}).get("assunto")=="Taxa de administração")
    g=r.get("governanca_28") or {}
    for e in r.get("producao_30",{}).get("eventos",[]):
        if e.get("etapa")=="vetorial":
            t.marcar("vetorial",escopo=e.get("escopo"),usado=e.get("usado"),artigo=e.get("artigo_confirmado"),
                filtro_por_trecho=e.get("filtro_por_trecho",False), revalidado=e.get("revalidado",False),
                candidatos=e.get("candidatos"),consultas=e.get("consultas_rpc",0),selecionados=e.get("selecionados",0))
        if e.get("etapa")=="web":
            # Registrar a categoria, sem mensagem de exceção, endereço ou pergunta.
            causa=e.get("falha_tipo")
            grupo={"ConnectTimeout":"prazo","ReadTimeout":"prazo","TimeoutError":"prazo",
                   "HTTPStatusError":"acesso","ReadError":"conexao","ConnectError":"conexao"}
            t.marcar("web",reuso=e.get("resultado")=="reuso",fontes=e.get("fontes",0),
                     falha_web=grupo.get(causa,"outra") if causa else None)
    for e in g.get("comparacoes",[]):
        if e.get("estado")=="avaliado":
            t.marcar("juiz_entrada" if e["etapa"]=="entrada" else "juiz_saida",
                     estado=e.get("final",{}).get("acao"),tokens=e.get("tokens",0))
    t.marcar("entrega",estado=r.get("status"),fontes=len(r.get("final",{}).get("fontes",[])),
             provas=g.get("recuperacao_95",{}).get("provas",0),
             citacao_literal=any(v.get("citacao_literal") for v in r.get("producao_30",{}).get("vinculos",[])),
             vinculos=len(r.get("producao_30",{}).get("vinculos",[])))

def imprimir(d,detalhar=True):
    spans=d.get("spans",[])
    erros=[x for x in spans if x["estado"]=="erro"]
    print("TRACE ·",d.get("caso"),"· turno",d.get("turno","—"),"·",d.get("estado",""),
          "· etapas",len(spans),"· tokens LLM informados",sum(x["tokens"] for x in spans if x["tipo"]=="llm"),
          "· etapas com erro",len(erros),"· duração",d.get("ms"),"ms")
    if detalhar:
        print(f'{"Tipo":7} {"Componente":34} {"Estado":8} {"Tempo ms":>10} {"Tokens":>7}   Detalhe')
        for x in spans:
            print(f'{x["tipo"]:7} {x["nome"][:34]:34} {x["estado"]:8} {x["ms"]:10.1f} {x["tokens"]:7}   {x.get("erro","")}')
    for x in d.get("marcas",[]):print(" · ".join([x["etapa"]]+[f"{k}={v}" for k,v in x.items() if k!="etapa"]))
    if erros:
        alvo=next((x for x in erros if x["tipo"]=="tool"),min(erros,key=lambda x:x["ms"]))
        print("Primeira ferramenta com erro ou etapa afetada ·",alvo["nome"],"·",alvo.get("erro"))
    if d.get("trace_id"):print("Trace",d["trace_id"],"· run",d.get("run_id"),"· LangSmith",d.get("remoto","desligado"))
    if d.get("url"):print(d["url"])

def cliente():
    from langsmith import Client
    chave=os.getenv("LANGSMITH_API_KEY")
    if not chave:
        try:
            from google.colab import userdata
            chave=userdata.get("LANGSMITH_API_KEY")
        except Exception:pass
    if not chave:raise RuntimeError("Configure LANGSMITH_API_KEY nos Secrets do Colab ou desmarque LangSmith.")
    return Client(api_key=chave,auto_batch_tracing=False,timeout_ms=8000,omit_traced_runtime_info=True)

def opcoes(local=True,remoto=False,projeto=PROJETO,*,enviar_textos=False):
    if remoto and not re.fullmatch(r"[A-Za-z0-9_.-]{1,70}",projeto):
        raise ValueError("Use letras, números, ponto, hífen ou sublinhado no nome do projeto.")
    return {"local":bool(local),"projeto":projeto if remoto else None,"cliente":cliente() if remoto else None,
            "enviar_textos":remoto is True and enviar_textos is True}

def identificar(caso,turno=1):
    return dict(trace_id=str(uuid4()),caso=caso,turno=turno,inicio_utc=datetime.now(timezone.utc).isoformat())

def lote(d,publicacao=None):
    """Converte os spans em runs do SDK. A raiz e os filhos têm tempos reais e um trace_id comum."""
    raiz=UUID(d["trace_id"])
    data=datetime.fromisoformat(d["inicio_utc"])
    ids={};registros=[]
    publicacao=publicacao or {}
    dados=publicacao.get("metadados") or {}
    def inserir(uid,pai,nome,tipo,ini,ms,estado,meta,erro=None,uso=None):
        tempo=data+timedelta(milliseconds=ini)
        ordem=tempo.strftime("%Y%m%dT%H%M%S%fZ")+str(uid)
        if pai:ordem=ids[pai]+"."+ordem
        ids[uid]=ordem
        item=dict(id=uid,trace_id=raiz,dotted_order=ordem,session_name=d["projeto"],
            name=nome,run_type=tipo,start_time=tempo,end_time=tempo+timedelta(milliseconds=ms),
            tags=["v140","simulado" if d["caso"].startswith("simulacao") else "atendimento"],
            inputs={},outputs={"estado":estado},extra={"metadata":meta})
        if d.get("thread_id"):meta["thread_id"]=d["thread_id"]
        if dados:
            meta.update({k:dados[k] for k in ("nome_conversa","versao","bloco")})
            meta["turno"]=d["turno"]
            if not pai:
                meta.update(dados)
                if dados.get("textos_enviados"):
                    item["inputs"]["messages"]=[{"role":"user","content":publicacao["pergunta"]}]
                    item["outputs"]["messages"]=[{"role":"assistant","content":publicacao["resposta"]}]
            if estado=="pausa":meta["pausa"]=True
        if pai:item["parent_run_id"]=pai
        if erro:item["error"]=erro
        if uso:
            item["outputs"]["usage_metadata"]=uso
            item["extra"]["metadata"]["usage_metadata"]=uso
        registros.append(item)
    meta={k:d.get(k) for k in ("turno","run_id","thread_id","pedido","perfil","base","caso")}
    meta["marcos"]=d.get("marcas",[])
    inserir(raiz,None,d["caso"],"chain",0,d["ms"],d["estado"],meta,d.get("erro"))
    for s in d["spans"]:
        pai=UUID(s["pai"]) if s.get("pai") else raiz
        uso={"input_tokens":s["in"],"output_tokens":s["out"],"total_tokens":s["tokens"]} if s["tipo"]=="llm" else None
        extra={"tipo":s["tipo"],"ms":s["ms"]}
        if uso:extra["ls_model_name"]=s["nome"]
        inserir(UUID(s["id"]),pai if pai in ids else raiz,s["nome"],
                "chain" if s["tipo"]=="node" else s["tipo"],s["inicio"],s["ms"],s["estado"],extra,s.get("erro"),uso)
    return registros

def ler_sdk(cli,d,esperado):
    # A API de consultas do SDK é assíncrona. O Colab já possui um loop em execução.
    import asyncio
    from types import SimpleNamespace
    pid=str(cli.read_project(project_name=d["projeto"]).id)
    async def buscar():
        inicio=datetime.fromisoformat(d["inicio_utc"])-timedelta(minutes=5)
        campos=["ID","TRACE_ID","PARENT_RUN_IDS","NAME","RUN_TYPE","START_TIME","END_TIME",
                "ERROR","TOTAL_TOKENS","EXTRA","METADATA"]
        registros=[]
        async for r in cli.runs.query(project_ids=[pid],trace_id=d["trace_id"],selects=campos,
                                     min_start_time=inicio, page_size=min(100,esperado+1)):
            dados=dict(r.extra or {})
            if r.metadata:dados["metadata"]=r.metadata
            registros.append(SimpleNamespace(id=r.id,trace_id=r.trace_id,
                parent_run_id=(r.parent_run_ids or [None])[-1],name=r.name,run_type=r.run_type,
                start_time=r.start_time,end_time=r.end_time,error=r.error,extra=dados,total_tokens=r.total_tokens))
            if len(registros)>esperado:break
        if len(registros)==esperado and not d.get("url"):
            try:
                link=await cli.runs.get_url(d["trace_id"],project_id=pid,trace_id=d["trace_id"])
                if link.url and link.url.startswith("https://"):d["url"]=link.url
            except Exception:pass
        return registros
    def executar():
        if not hasattr(_estado,"loop"):_estado.loop=asyncio.new_event_loop()
        return _estado.loop.run_until_complete(buscar())
    return _pool.submit(executar).result()

from concurrent.futures import ThreadPoolExecutor
from threading import local
_estado=local()
_pool=ThreadPoolExecutor(max_workers=1,thread_name_prefix="leitura_langsmith")

def consultar_remoto(cli,d,tentativas=3):
    """Confirma IDs e hierarquia no projeto. Uma solicitação de envio não é uma leitura."""
    esperado=d["quantidade"]
    runs=[]
    for tentativa in range(tentativas):
        try:
            runs=ler_sdk(cli,d,esperado)
        except Exception:
            if tentativa==tentativas-1:raise
            sleep(0.5*(tentativa+1))
            continue
        if len(runs)==esperado:break
        if tentativa<tentativas-1:sleep(0.6*(tentativa+1))
    ids={str(r.id) for r in runs}
    raiz=next((r for r in runs if str(r.id)==d["trace_id"]),None)
    ok=bool(raiz and len(ids)==esperado and all(str(r.trace_id)==d["trace_id"] and
        (r is raiz or str(r.parent_run_id) in ids) and r.end_time for r in runs))
    if d.get("ids") and ids!=set(d["ids"]):ok=False
    d["remoto"]="confirmado" if ok else "leitura pendente"
    return runs

def finalizar(d,op,pasta,tecnico=True):
    """Recebe apenas os spans filtrados. Falha de telemetria não repete a pergunta."""
    d["quantidade"]=1+len(d["spans"])
    d["ids"]=[d["trace_id"]]+[s["id"] for s in d["spans"]]
    d["projeto"]=op["projeto"]
    d["local"]=op["local"]
    d["remoto"]="desligado"
    if op["cliente"] is not None:
        try:
            publicacao=op.get("publicacao") or {}
            if publicacao and op.get("enviar_textos") is not True:
                publicacao={"metadados":dict(publicacao["metadados"],textos_habilitados=False,textos_enviados=False)}
            d["textos_no_lote"]=bool(publicacao.get("metadados",{}).get("textos_enviados"))
            op["cliente"].batch_ingest_runs(create=lote(d,publicacao))
            consultar_remoto(op["cliente"],d)
        except Exception as e:
            d["remoto"]="sem confirmação · "+type(e).__name__
    recibo={k:v for k,v in d.items() if k not in {"spans","marcas"}}
    arq=Path(pasta)/("trace32_"+d["trace_id"]+".json")
    try:
        arq.parent.mkdir(parents=True,exist_ok=True)
        tmp=arq.with_suffix(".tmp")
        tmp.write_text(json.dumps(d if op["local"] else recibo,ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.replace(arq)
    except OSError:print("Não foi possível salvar o registro do atendimento. Confira o Drive.")
    if tecnico:
        print(str(d.get("origem_bloco") or 32)+" · trace",d["trace_id"],"· local",op["local"],"· LangSmith",d["remoto"])
        if "textos_no_lote" in d:print("Conteúdo do lote ·", "pergunta e resposta protegidas" if d["textos_no_lote"] else "somente telemetria")
        if d.get("url"):print(d["url"])
    return {k:recibo[k] for k in ("trace_id","local","remoto","projeto","quantidade","url") if k in recibo}

def ler(pasta,*,caso="",conversa="",trace_id="",limite=10,bloco=None):
    from hashlib import sha256
    def identificador(nome):return sha256(nome.encode("utf-8")).hexdigest()
    res=[]
    for f in Path(pasta).glob("trace32_*.json"):
        try:
            d=json.loads(f.read_text(encoding="utf-8"))
            if bloco is not None and d.get("origem_bloco",bloco)!=bloco:continue
            if trace_id and trace_id!=d["trace_id"]:continue
            if caso and not d["caso"].startswith(caso):continue
            if conversa and d.get("conversa_id")!=identificador(conversa):continue
            res.append(d)
        except (KeyError,ValueError,OSError):continue
    return sorted(res,key=lambda d:d["inicio_utc"])[-max(1,min(limite,100)):]

def mostrar_releitura(d,runs,detalhar=True):
    print("Leitura do LangSmith ·",d["remoto"],"·",len(runs),"/",d["quantidade"],d.get("url",""))
    itens=sorted(runs,key=lambda s:s.start_time)
    for x in itens:
        if not x.end_time:continue
        meta=(x.extra or {}).get("metadata",{})
        ms=(x.end_time-x.start_time).total_seconds()*1000
        if detalhar or x.error or str(x.id)==d["trace_id"]:
            print(x.run_type,x.name,"·",round(ms,1),"ms · tokens",x.total_tokens or 0,
                  "·",("erro "+str(x.error)[:45]) if x.error else "ok")
        if str(x.id)==d["trace_id"]:print("Marcos recebidos ·",meta.get("marcos",[]))
    causas=[x for x in itens if x.error and x.run_type=="tool"]
    if causas:print("Falha na ferramenta ·",causas[0].name,"·",str(causas[0].error)[:45])

def mostrar_registro(d,detalhar=True):
    if d.get("local"):imprimir(d,detalhar)
    else:print("Somente recibo ·",d["trace_id"],d["remoto"])

def analisar(lista,detalhar=True,remoto=False):
    if not lista:
        print("Nenhum registro com esses filtros. Confira o nome, o modo e a pasta logs da v140.")
        return
    cli=cliente() if remoto and any(d.get("projeto") for d in lista) else None
    for orig in lista:
        d=dict(orig)
        mostrar_registro(d,detalhar)
        if not remoto or not d.get("projeto"):continue
        try:
            runs=consultar_remoto(cli,d)
            mostrar_releitura(d,runs,detalhar)
        except Exception as exc:print("Leitura remota não confirmada ·",type(exc).__name__)

def atender_local_30(funcao, opcao, base, nome, thread, item, modo, tecnico):
    """Instrumenta a própria chamada da fila local, inclusive pausas, sem refazer a pergunta."""
    if not opcao:
        return funcao()
    from hashlib import sha256
    evento=identificar("agente_previdenciario",item["turno"])
    evento.update(pedido=item["id"],base=modo,perfil="Técnico" if tecnico else "Orientativo",
        thread_id=str(uuid4()),run_id=str(uuid4()),conversa_id=sha256(nome.encode()).hexdigest(),
        origem_bloco=30,estado="erro")
    # A conversa local usa uma chave estável não reversível. O nome e o texto não são enviados.
    from uuid import uuid5,NAMESPACE_URL
    evento["thread_id"]=str(uuid5(NAMESPACE_URL,"v140/"+thread))
    tracer=LocalSpanTracer()
    token=ATIVO.set(tracer)
    try:
        resultado=funcao()
        registro=resultado.get("auditoria_21") or {}
        if resultado.get("__interrupt__"):
            evento["estado"]="pausa"
        elif registro.get("id")==item["id"]:
            evento["estado"]=registro["status"]
            registrar_auditoria(registro)
        return resultado
    finally:
        ATIVO.reset(token)
        try:
            evento.update(tracer.pacote())
            finalizar(evento,opcao,Path(base)/"logs",tecnico)
        except Exception as exc:
            print("Falha ao registrar a observação local ·",type(exc).__name__)
