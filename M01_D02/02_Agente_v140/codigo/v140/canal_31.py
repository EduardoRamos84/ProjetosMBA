"""Transporte da fila da 31I pelo SDK. O grafo só é executado no Agent Server."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
from uuid import uuid4
import atexit
import json
import os
import secrets
import socket
import subprocess
import sys
import time
import httpx
from langgraph_sdk import get_sync_client
from . import pacote_31, governanca as gov
from .fila import ler_fila
from .saida_estruturada import RespostaPrevidenciaria

def preparar_python(modelos):
    req=pacote_31.BASE/"requirements.txt"
    opcionais={"Groq":"langchain-groq>=1,<2","Google":"google-genai>=3.12,<4","Anthropic":"langchain-anthropic>=1,<2"}
    extras=[pacote for provedor,pacote in opcionais.items() if any(s.startswith(provedor) for s in modelos)]
    if modelos[0].startswith("Google"):
        extras=[x for x in extras if x!=opcionais["Google"]]+["langchain-google-genai>=4"]
    chave=sha256(req.read_bytes()+str((extras,sys.version)).encode()).hexdigest()[:15]
    pasta=Path(gettempdir())/f"agente104-{os.getuid()}-{chave}"
    if pasta.is_symlink() or (pasta.exists() and pasta.stat().st_uid!=os.getuid()):
        raise RuntimeError("Diretório de instalação inválido.")
    pasta.mkdir(mode=0o700,exist_ok=True)
    py=pasta/"bin/python"
    instalar=not ((pasta/"ok").is_file() and (pasta/"bin/langgraph").is_file() and py.is_file())
    print("Ambiente isolado ·", "instalação necessária" if instalar else "reutilizado",flush=True)
    if instalar:
        print("Preparando o Agent Server em ambiente isolado. A primeira instalação pode levar alguns minutos.",flush=True)
        env={k:v for k,v in os.environ.items() if k not in ("PYTHONPATH","PYTHONHOME")}
        subprocess.run([sys.executable,"-m","venv","--without-pip",str(pasta)],check=True,env=env)
        subprocess.run([sys.executable,"-m","pip","--python",str(py),"install","-q","-r",str(req),*extras],check=True,env=env)
        subprocess.run([str(py),"-c","import langgraph_api,langgraph_cli,langgraph_sdk,langgraph"],check=True,env=env)
        (pasta/"ok").touch()
    return py

def configuracao(modelos,modo,politica,operador,conversas):
    if modo not in ("SUPABASE","FAISS","HIBRIDO"):raise ValueError("Base inválida.")
    gov.politica(operador,politica.max_turno,politica.max_conversa,False)
    return (tuple(modelos),modo,politica,operador,str(Path(conversas).resolve()))

def ambiente_servidor(config,token):
    from .producao_30 import OPCOES
    modelos,modo,politica,operador,pasta=config
    chaves={"OPENAI_API_KEY",*(OPCOES[m][1] for m in modelos)}
    if modo in ("SUPABASE","HIBRIDO"):chaves.update(("SUPABASE_URL","SUPABASE_PUBLISHABLE_KEY"))
    for k in chaves:
        if not os.environ.get(k):raise RuntimeError("Confira o Secret "+k+" no Colab.")
    # O processo recebe chaves de leitura e dos provedores escolhidos. Sem chave de escrita ou de tracing.
    comuns={"PATH","HOME","LANG","TMPDIR","SSL_CERT_FILE","TIKTOKEN_CACHE_DIR","FAISS_NACIONAL_PASTA",
            "BRAVE_SEARCH_API_KEY","TAVILY_API_KEY"}
    env={k:os.environ[k] for k in chaves|comuns if os.environ.get(k)}
    from compartilhado.ferramentas.fontes_oficiais import leitura_web
    from .fontes_110 import CHAVES_WEB
    for chave in CHAVES_WEB:
        valor=(os.environ.get(chave) or "").strip()
        if not valor:
            try: valor=(leitura_web.chave(chave) or "").strip()
            except Exception: valor=""
        if valor:env[chave]=valor
        else:env.pop(chave,None)
    env.update(TZ="America/Sao_Paulo",PREV_AUTORIZADO="1",PREV_SESSAO=token,PREV_MODELOS=json.dumps(modelos),PREV_BASE=modo,
               PREV_OPERADOR=operador,PREV_CONVERSAS=pasta,PREV_POLITICA=politica.model_dump_json(),
               LANGGRAPH_CLI_NO_ANALYTICS="1",LANGGRAPH_DISABLE_ANALYTICS="true",LANGSMITH_TRACING="false",
               LANGCHAIN_TRACING_V2="false",PYTHONNOUSERSITE="1",PYTHONUNBUFFERED="1")
    return env

ASSISTANTS_REGISTRY=pacote_31.ASSISTANTS_REGISTRY

class Servidor:
    def __init__(self,config,*,router35=False):
        self.router35=router35
        modelos,self.modo,politica,operador,pasta=config
        self.config=config
        self.sessao=uuid4().hex
        self.assistentes={}
        self.conversas={}
        self.pausas={}
        self.filas=set()
        self.eventos=[]
        self.opcoes_32=None
        self.processo=None
        self.tmp=TemporaryDirectory(prefix="servidor_prev140_")
        try:
            t0=time.perf_counter()
            Python=preparar_python(modelos)
            t1=time.perf_counter()
            token=secrets.token_urlsafe(48)
            env=ambiente_servidor(config,token)
            env["PREV_ROUTER_35"]="1" if router35 else "0"
            sufixo=Path(env["PREV_CONVERSAS"]).name
            env["PREV_BLOCO"]=sufixo[6:] if sufixo in {"bloco_31","bloco_32","bloco_33","bloco_35","bloco_36","bloco_37","bloco_38","bloco_40"} else ("35" if router35 else "31")
            self.bloco=int(env["PREV_BLOCO"])
            self.raiz=pacote_31.preparar(self.tmp.name)
            for d in ("cadprev","acervo_textual"):
                fonte=pacote_31.BASE.parent/"dados"/d
                if fonte.is_dir():(self.raiz/"dados"/d).symlink_to(fonte,target_is_directory=True)
            with socket.socket() as livre:
                livre.bind(("127.0.0.1",0))
                porta=livre.getsockname()[1]
            self.url=f"http://127.0.0.1:{porta}"
            self.log=self.raiz/"inicio.log"
            t2=time.perf_counter()
            with self.log.open("w") as log:
                self.processo=subprocess.Popen([str(Python.parent/"langgraph"),"dev","--host","127.0.0.1",
                    "--port",str(porta),"--no-browser","--no-reload","--n-jobs-per-worker","1",
                    "--server-log-level","warning"],cwd=self.raiz,env=env,stdout=log,stderr=subprocess.STDOUT)
            # A verificação de prontidão tolera arranque a frio. Nunca repetir a criação ou a pergunta.
            with httpx.Client(base_url=self.url,trust_env=False,timeout=httpx.Timeout(20,connect=3)) as http:
                prazo=time.monotonic()+180
                while time.monotonic()<prazo:
                    if not self.ativo():raise RuntimeError("O servidor terminou durante a inicialização.")
                    try:
                        if http.get("/ok",timeout=2).status_code==200:break
                    except httpx.TransportError:pass
                    time.sleep(.5)
                else:raise TimeoutError("O Agent Server não respondeu em 180 segundos. Confira o log de inicialização. Nenhum pedido foi reenviado.")
                self.anonimo=http.post("/threads",json={}).status_code
                if self.anonimo not in (401,403):raise RuntimeError("A verificação de acesso falhou.")
            t3=time.perf_counter()
            self.tempos_inicio={"ambiente":round(t1-t0,2),"pacote":round(t2-t1,2),"processo e prontidão":round(t3-t2,2)}
            print("Início do Agent Server (s) ·",self.tempos_inicio,flush=True)
            self.api=get_sync_client(url=self.url,headers={"Authorization":"Bearer "+token},timeout=600)
            for perfil,opcoes in ASSISTANTS_REGISTRY.items():
                r=self.api.assistants.create(pacote_31.GRAFO,name=opcoes["assistant_name"],
                    config={"configurable":{"perfil":perfil,**opcoes}})
                if r["graph_id"]!=pacote_31.GRAFO:raise ValueError("Grafo inesperado.")
                self.assistentes[perfil]=r["assistant_id"]
            recibo=self.raiz/".web-31.json"
            self.web=json.loads(recibo.read_text(encoding="utf-8")) if recibo.is_file() else {}
            atexit.register(self.fechar)
        except BaseException:
            self.fechar()
            raise

    def ativo(self):
        return self.processo is not None and self.processo.poll() is None

    def fechar(self):
        atexit.unregister(self.fechar)
        if self.ativo():
            self.processo.terminate()
            try:self.processo.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.processo.kill()
                self.processo.wait()
        if hasattr(self,"api") and hasattr(self.api,"close"):self.api.close()
        self.tmp.cleanup()

    def pendentes(self):
        return [a.name for a in self.filas if ler_fila(a)["pendentes"]]

    def abrir(self,nome,perfil):
        if nome in self.conversas:
            anterior,thread=self.conversas[nome]
            if perfil!=anterior:raise ValueError("Ao trocar de assistant, use outro nome de conversa.")
            return thread
        thread=self.api.threads.create(metadata={"versao":"v140","origem":{31:"31I",32:"32I",33:"33H",35:"35J",36:"36J",37:"37J",38:"38J",40:"40J"}[self.bloco]})["thread_id"]
        self.conversas[nome]=(perfil,thread)
        return thread

    def executar(self,nome,perfil,avulsa,tecnico,acompanhar,item,resposta,pausa_id,*,monitor=None):
        thread=None if avulsa else self.abrir(nome,perfil)
        if not self.ativo():raise RuntimeError("O servidor encerrou. Reabra a 31I.")
        if avulsa and resposta:raise ValueError("A consulta avulsa não mantém checkpoint.")
        if not avulsa and nome in self.pausas and resposta is None and self.pausas[nome]["pedido"]==item["id"]:
            return {"pausa":self.pausas[nome]}
        if not avulsa and nome in self.pausas and resposta is None:
            raise ValueError("Conclua a pausa antes de continuar.")
        decisao={"pedido":item["id"],"resposta":gov.mascarar(resposta),"pausa_id":pausa_id} if resposta is not None else None
        if decisao and nome in self.pausas:
            if self.pausas[nome]["id"]!=pausa_id or self.pausas[nome]["pedido"]!=item["id"]:
                raise ValueError("A decisão não corresponde ao pedido.")
            args={"command":{"resume":decisao}}
        else:
            req=dict(nome=nome,item=gov.mascarar(item),avulsa=avulsa,tecnico=tecnico,base=self.modo,decisao=decisao)
            if getattr(self,"bloco",31) in (37,38,40):
                from .fidelidade_37 import modelo_valido, PADRAO
                from .resiliencia_37 import politica
                if self.bloco in (38,40):
                    from .watchdog_38 import politica as politica38
                    req["politica_38"]=politica38(**getattr(self,"politica_38",{}))
                req["resiliencia_37"]=politica(**getattr(self,"resiliencia_37",{}))
                req["modelo_auditor_37"]=modelo_valido(getattr(self,"modelo_auditor_37",PADRAO))
            if getattr(self,"bloco",31) in (36,37,38,40):
                from .controle_consenso import limites
                req["limites_consenso"]=limites(**getattr(self,"limites_consenso",{}))
            if monitor:req["observar_32"]=True
            # Só a conversa isolada do experimento recebe a variante. Não aceitar instruções externas.
            variante=getattr(self,"variantes_33",{}).get(nome)
            if variante in ("A","B"):req["variante_33"]=variante
            args={"input":{"requisicao":req}}
        if avulsa:args["on_completion"]="delete"
        else:args["multitask_strategy"]="enqueue"
        evento=dict(origem_bloco=getattr(self,"bloco",31),sessao=self.sessao,conversa_id=identificador(nome),thread_id=thread,assistant_id=self.assistentes[perfil],perfil=perfil,
                    modalidade="Avulsa" if avulsa else "Persistente",pedido=item["id"],posicao=item["turno"],
                    origem="retomada" if decisao else "pergunta",base_configurada=self.modo,etapas=[],status="iniciado")
        if monitor:
            from . import observacao_32 as obs
            trace=obs.identificar("agente_previdenciario",item["turno"])
            trace.update(spans=[],marcas=[],origem_bloco=monitor.get("bloco",getattr(self,"bloco",35 if self.router35 else 31)),pedido=item["id"],thread_id=thread,perfil=perfil,base=self.modo,conversa_id=evento["conversa_id"])
        self.eventos.append(evento)
        def criado(meta):
            evento["run_id"]=meta.get("run_id")
            if avulsa:evento["temporaria"]=meta.get("thread_id")
        inicio=time.monotonic()
        entrega=None
        pausa=None
        try:
            for msg in self.api.runs.stream(thread,self.assistentes[perfil],**args,on_run_created=criado,
                                             stream_mode=["updates","custom"],langsmith_tracing=False):
                if getattr(self,"bloco",31) in (38,40) and msg.event=="custom" and isinstance(msg.data,dict) and "incidente_129" in msg.data:
                    from .incidentes_129 import AVISOS
                    incidente=msg.data["incidente_129"]
                    if isinstance(incidente,dict) and incidente.get("codigo") in AVISOS:
                        evento["causa_129"]=incidente["codigo"]
                        if monitor and monitor.get("local"):trace["incidente_129"]=incidente
                if monitor and msg.event=="custom" and isinstance(msg.data,dict) and "observacao_32" in msg.data:
                    dados=msg.data["observacao_32"]
                    deslocamento=max(0,(time.monotonic()-inicio)*1000-dados["ms"])
                    for etapa in dados["spans"]:
                        trace["spans"].append(dict(etapa,inicio=round(deslocamento+etapa["inicio"],3)))
                    trace["marcas"].extend(dados["marcas"])
                if msg.event=="error":
                    raise RuntimeError("Falha no Agent Server. Consulte a 31J antes de retomar.")
                if msg.event=="metadata":evento["run_id"]=msg.data.get("run_id",evento.get("run_id"))
                if msg.event=="custom" and acompanhar and isinstance(msg.data,dict) and "texto" in msg.data:
                    print(gov.mascarar(msg.data["texto"]),end="",flush=True)
                if msg.event!="updates":continue
                for nome_no,conteudo in msg.data.items():
                    evento["etapas"].append(nome_no)
                    if nome_no=="__interrupt__" and conteudo:pausa=conteudo[0]["value"]
                    if nome_no=="atendimento_31" and isinstance(conteudo,dict) and conteudo.get("entrega"):entrega=conteudo["entrega"]
            if not evento.get("run_id"):raise RuntimeError("O SDK não identificou o run.")
            if pausa:
                if avulsa or pausa["pedido"]!=item["id"]:raise ValueError("Pausa sem vínculo.")
                self.pausas[nome]=pausa
                evento["status"]="aguarda revisão"
                return {"pausa":pausa}
            if not entrega or entrega["id"]!=item["id"]:raise ValueError("Entrega sem vínculo com o pedido.")
            if not avulsa:self.pausas.pop(nome,None)
            evento.update(messages_in_thread=entrega.get("messages_in_thread"),status=entrega["status"],turno=entrega.get("turno",1),
                          web=entrega.get("web",[]),vetores=entrega.get("vetores",[]),vinculos=entrega.get("vinculos",[]))
            if "variante_33" in entrega:evento["variante_33"]=entrega["variante_33"]
            return entrega
        except BaseException as exc:
            evento.update(status="falha",erro=type(exc).__name__)
            if getattr(self,"bloco",31) in (38,40) and isinstance(exc,Exception):
                from .incidentes_129 import AVISOS,codigo
                causa=evento.setdefault("causa_129",codigo(exc))
                print("Interrupção ·",causa,"·",AVISOS[causa])
                print(f"Consulte {self.bloco}K.1C. A fila permanece preservada. A retomada pode gerar nova cobrança.")
                if monitor and monitor.get("local"):
                    trace.setdefault("incidente_129",dict(codigo=causa,parcial=True,eventos=[]))
            raise
        finally:
            evento["duracao_s"]=round(time.monotonic()-inicio,3)
            if monitor:
                trace.update(ms=round((time.monotonic()-inicio)*1000,3),estado=evento["status"],run_id=evento.get("run_id"))
                if evento.get("erro"):trace["erro"]=evento["erro"]
                try:
                    from .telemetria_117 import preparar
                    op_run=preparar(monitor,trace,nome,item,entrega,decisao is not None)
                    evento["observacao_32"]=obs.finalizar(trace,op_run,pacote_31.BASE/"logs",tecnico)
                except Exception as exc:
                    evento["observacao_32"]={"erro":type(exc).__name__}
                    print("Falha de observabilidade. A fila preserva o resultado do atendimento.")
            # Um arquivo novo por run. Nenhuma pergunta ou resposta é gravada neste resumo.
            salvar(self,[evento],prefixo="run31")
            if tecnico:print("Run ·",evento.get("run_id","sem ID"),"·",evento["status"],"·",evento["duracao_s"],"s")

def checkpoints(s,thread_id):
    """Paginar a API de histórico sem contar snapshots repetidos."""
    if thread_id is None:return 0
    ids=set()
    antes=None
    while True:
        pagina=s.api.threads.get_history(thread_id,limit=100,before=antes)
        if not pagina:return len(ids)
        for estado in pagina:
            ids.add(estado["checkpoint"]["checkpoint_id"])
        if len(pagina)<100:return len(ids)
        proximo=pagina[-1]["checkpoint"]["checkpoint_id"]
        if proximo==antes:raise RuntimeError("A página de checkpoints se repetiu.")
        antes=proximo

def identificador(nome):
    from hashlib import sha256
    return sha256(nome.encode("utf-8")).hexdigest()

def eventos_da_conversa(s,nome,avulsa=False,pedidos=None):
    # Incluir as duas execuções do mesmo pedido quando houve interrupção e retomada.
    chave=identificador(nome)
    thread=None if avulsa else s.conversas.get(nome,(None,None))[1]
    if not avulsa and not thread:return []
    return [e for e in s.eventos if e.get("conversa_id")==chave
            and e.get("thread_id")==thread and e.get("pedido")
            and e.get("modalidade")==("Avulsa" if avulsa else "Persistente")
            and (pedidos is None or e["pedido"] in pedidos)]

def salvar(s,eventos=None,prefixo="31J"):
    logs=pacote_31.BASE/"logs"
    logs.mkdir(parents=True,exist_ok=True)
    arq=logs/(prefixo+"_"+s.sessao+"_"+str(time.time_ns())+".json")
    obj={"versao":"v140","anonimo":s.anonimo,"assistentes":s.assistentes,
         "eventos":s.eventos if eventos is None else eventos}
    arq.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
    return arq

def obter(atual,config,*,router35=False):
    if atual is not None and atual.ativo():
        if config==atual.config:
            from .fontes_110 import disponibilidade
            if disponibilidade(ambiente_servidor(config,""))!=atual.web:
                raise ValueError("A disponibilidade da pesquisa mudou. Conclua a fila, encerre em 31P e reabra a 31I.")
            return atual
        if atual.pendentes() or atual.pausas:
            raise ValueError("Conclua os pedidos pendentes na configuração anterior antes de trocar.")
        # Não extinguir uma thread existente ao editar um campo sem avisar.
        raise ValueError("A configuração mudou. Encerre o servidor em 31P e abra a 31I com os novos campos.")
    return Servidor(config,router35=True) if router35 else Servidor(config)

class Executor:
    limite_31=4000
    def __init__(self,servidor,app,nome,perfil,modalidade,tecnico,acompanhar):
        self.s,self.app,self.nome=servidor,app,nome
        self.perfil=perfil
        self.avulsa=modalidade=="Avulsa"
        self.tecnico=tecnico
        self.acompanhar=acompanhar
        self.monitor=getattr(servidor,"opcoes_32",None)
        self.modo_vetorial=servidor.modo
        self.rotulo_31=f"{perfil} · {modalidade} · {servidor.modo} · {app['ESCOLHA_LLM']}"
        self.preparar_entrada_28=lambda txt,tipos:gov.preparar_envio(txt,app["omitir_cpf"])
        if not self.avulsa:servidor.abrir(nome,perfil)
        servidor.filas.add(app["caminhos_26"](nome)[2])
    def __call__(self,item,resposta,pausa_id):
        dados=self.s.executar(self.nome,self.perfil,self.avulsa,self.tecnico,self.acompanhar,item,resposta,pausa_id,**({"monitor":self.monitor} if self.monitor else {}))
        if "pausa" in dados:
            p=dados["pausa"]
            return {"id":p["id"],"tipo":p["tipo"]}
        self.ultima_rota_35=dados.get("router_35")
        if self.tecnico and self.ultima_rota_35:
            r=self.ultima_rota_35
            print("Agent Router ·",r["status"],"·",r["motivo"],"·",r["ms"],"ms")
            for p in r["pares"]:
                print(p["action"],"·",p["resource"],"→",p["destino"])
            print("Delegações verificadas ·",len(r["delegacoes"]))
        self.resultado_95=(item["id"],dados["status"])
        if dados.get("sem_retomada"):
            print("A resposta foi retida. Use Persistente para uma revisão humana com retomada.")
            return
        from .apresentacao import etiquetas
        from IPython.display import display
        obj=RespostaPrevidenciaria.model_validate(dados["final"])
        self.ultima_resposta=obj.resposta
        contexto=dados["cartao"]
        html=self.app["cartao_resposta_19"](obj,self.tecnico,contexto)
        linhas=["Resposta final do agente",*[f"{k} · {v}" for k,v in etiquetas(contexto)],
                f"Regime · {obj.regime} | Assunto · {obj.assunto}",obj.resposta]
        for titulo,itens in (("Fonte",obj.fontes),("Limitação",obj.limitacoes)):
            linhas.extend(f"{titulo} · {t}" for t in itens)
        if self.tecnico:linhas.append(obj.model_dump_json(indent=2))
        texto=gov.mascarar("\n".join(linhas))
        if hasattr(sys.stdout,"cartao_26"):sys.stdout.cartao_26(html,texto)
        else:display({"text/html":html,"text/plain":texto},raw=True)
        if getattr(self,"apos_entrega_33",None):
            try:
                evento=next(e for e in reversed(self.s.eventos) if e["pedido"]==item["id"])
                self.apos_entrega_33(self.nome,evento,dados)
            except Exception as exc:
                print("Monitor 33 pendente ·",type(exc).__name__,"· entrega preservada.")

@contextmanager
def abertura(servidor,app,avulsa):
    # Reaproveita o sinal de suspensão do painel. A leitura é feita também pelo processo do servidor.
    marca=servidor.raiz/".suspenso"
    marca.unlink(missing_ok=True)
    sinal=app["suspensao_28"]
    original=sinal.set
    anterior=app["pasta_conversas"]
    def sinalizar():
        marca.touch()
        original()
    sinal.set=sinalizar
    temp=TemporaryDirectory(prefix="fila_avulsa_") if avulsa else None
    if temp:app["pasta_conversas"]=Path(temp.name)
    try:yield
    finally:
        app["pasta_conversas"]=anterior
        sinal.set=original
        if temp:
            servidor.filas={p for p in servidor.filas if p.parent!=Path(temp.name)}
            temp.cleanup()

def alteracoes_110(atual, config):
    if atual is None or not atual.ativo():
        return []
    rotulos=("modelos", "base vetorial", "política", "operador", "pasta de conversas")
    mudancas=[]
    for rotulo,antes,depois in zip(rotulos,atual.config,config):
        if antes==depois:
            continue
        if rotulo=="política":
            for campo,nome in (("juiz","juiz semântico"),("max_turno","limite do turno"),
                               ("max_conversa","limite da conversa"),("responsavel","responsável")):
                if getattr(antes,campo)!=getattr(depois,campo):mudancas.append(nome)
        else:
            mudancas.append(rotulo)
    return mudancas

def abrir_pelo_formulario(atual,config,reiniciar=False,*,bloco=31):
    """Nada é encerrado com interrupção pendente ou sem escolha explícita."""
    mudancas=alteracoes_110(atual,config)
    if atual is not None and atual.ativo() and (getattr(atual,"router35",False) is True)!=(bloco in (35,36,37,38,40)):
        mudancas.append("grafo do atendimento")
    if atual is not None and atual.ativo() and not mudancas:
        from .fontes_110 import disponibilidade
        if disponibilidade(ambiente_servidor(config,""))!=atual.web:
            mudancas.append("disponibilidade da pesquisa")
    if mudancas:
        print("Configuração alterada · "+", ".join(mudancas))
        if atual.pendentes() or atual.pausas:
            print("Servidor mantido. Restaure os valores anteriores e conclua a fila e as decisões em aberto.")
            return None
        if not reiniciar:
            if bloco in (35,36,37,38,40):
                print(f"Servidor mantido. Para trocar, marque REINICIAR_{bloco} e execute a {bloco}J ou encerre na {bloco}L.")
                return None
            print(f"Servidor mantido. Para aplicar a mudança, marque REINICIAR_{bloco} e execute a {bloco}I ou encerre na {bloco}P.")
            return None
        atual.fechar()
        atual=None
        print("Servidor anterior encerrado. A fila e a auditoria em disco foram preservadas.")
    return obter(atual,config,router35=True) if bloco in (35,36,37,38,40) else obter(atual,config)
