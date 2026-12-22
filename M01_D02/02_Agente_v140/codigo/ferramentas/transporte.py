"""Executa o grafo de implantação v140 pelo canal da 40J, no processo ou no servidor local."""
from contextlib import contextmanager
from types import SimpleNamespace
from pathlib import Path
import json
import os
import sys
import time
import uuid
import socket
import secrets
import subprocess
import shutil
import httpx
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from v140 import canal_31 as canal, pacote_31


class FluxoLocal:
    """Converte os eventos nativos do StateGraph para o mesmo leitor do SDK da v140."""
    def __init__(self,servico,arquivo,perfil):
        self.servico=servico
        self.arquivo=arquivo
        self.perfil=perfil

    def stream(self,thread,assistant,*,on_run_created,stream_mode,**args):
        ident=uuid.uuid4()
        ref=thread or str(uuid.uuid4())
        on_run_created({'run_id':str(ident),'thread_id':ref})
        cfg={'configurable':{'thread_id':ref,'perfil':self.perfil},'run_id':ident}
        entrada=Command(resume=args['command']['resume']) if args.get('command') else args['input']
        with SqliteSaver.from_conn_string(str(self.arquivo)) as check:
            grafo=self.servico.grafo.builder.compile(checkpointer=check)
            for tipo,dados in grafo.stream(entrada,config=cfg,stream_mode=stream_mode):
                if tipo=='updates' and dados.get('__interrupt__'):
                    dados=dict(dados,__interrupt__=[{'value':it.value} for it in dados['__interrupt__']])
                yield SimpleNamespace(event=tipo,data=dados)


class Canal(canal.Servidor):
    def __init__(self,cfg,perfil,nome,servico,pasta):
        self.bloco=40
        self.router35=True
        self.sessao=uuid.uuid4().hex
        self.modo=cfg['base']
        self.filas=set()
        self.pausas={}
        self.eventos=[]
        self.assistentes={perfil:'local-'+perfil}
        self.anonimo=None
        self.processo=None
        self.conversas={nome:(perfil,str(uuid.uuid5(uuid.NAMESPACE_URL,'rpps-40/'+str(pasta)+'/'+nome)))}
        self.api=SimpleNamespace(runs=FluxoLocal(servico,pasta/'streamlit.sqlite',perfil))
        self.politica_38=cfg['prazos']
        self.resiliencia_37=cfg['fidelidade']
        self.limites_consenso=cfg['consenso']
        self.modelo_auditor_37=cfg['auditor']

    def ativo(self):
        return self.processo is None or self.processo.poll() is None


@contextmanager
def plataforma(s,cfg,nome,perfil):
    if not cfg['plataforma']:
        yield
        return
    from langgraph_sdk import get_sync_client
    exe=Path(sys.executable).parent/('langgraph.exe' if os.name=='nt' else 'langgraph')
    if not exe.is_file():raise RuntimeError('Instale o complemento local da plataforma.')
    with socket.socket() as livre:
        livre.bind(('127.0.0.1',0))
        porta=livre.getsockname()[1]
    url=f'http://127.0.0.1:{porta}'
    token=secrets.token_urlsafe(48)
    env={k:v for k,v in os.environ.items() if k not in ('LANGSMITH_API_KEY','LANGCHAIN_API_KEY')}
    env.update(RPPS_PLATAFORMA="1",PREV_SESSAO=token,PYTHONUNBUFFERED='1')
    s.processo=subprocess.Popen([str(exe),'dev','--host','127.0.0.1','--port',str(porta),
        '--no-browser','--no-reload','--n-jobs-per-worker','1','--server-log-level','warning'],
        env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
        stderr=None if env.get('RPPS_DIAG_TESTE') else subprocess.DEVNULL)
    try:
        with httpx.Client(base_url=url,trust_env=False,timeout=4) as http:
            for _ in range(360):
                if not s.ativo():raise RuntimeError('Servidor encerrado no início.')
                try:
                    if http.get('/ok').status_code==200:break
                except httpx.TransportError:pass
                time.sleep(.4)
            else:raise TimeoutError('Inicialização do servidor.')
            s.anonimo=http.post('/threads',json={}).status_code
            if s.anonimo not in (401,403):raise RuntimeError('Verificação de acesso local.')
        s.api=get_sync_client(url=url,headers={'Authorization':'Bearer '+token},timeout=600)
        s.conversas.clear()
        for papel,opt in pacote_31.ASSISTANTS_REGISTRY.items():
            resp=s.api.assistants.create(pacote_31.GRAFO,name=opt['assistant_name'],
                                         config={'configurable':{'perfil':papel,**opt}})
            if resp['graph_id']!=pacote_31.GRAFO:raise RuntimeError('Grafo inesperado.')
            s.assistentes[papel]=resp['assistant_id']
        yield
    finally:
        if hasattr(s.api,'close'):s.api.close()
        if s.ativo():
            s.processo.terminate()
            try:s.processo.wait(timeout=12)
            except subprocess.TimeoutExpired:
                s.processo.kill()
                s.processo.wait()

class Acompanhamento:
    """Exibe somente nomes de etapas e contadores, sem texto parcial ou dados dos nós."""
    def __init__(self,origem):
        self.origem=origem

    def stream(self,*a,**kw):
        n=0
        ultimo=0.
        for msg in self.origem.stream(*a,**kw):
            etapa=None
            if msg.event=='updates' and isinstance(msg.data,dict):
                chave=next(iter(msg.data),'')
                etapa={'receber':'Pedido recebido','validar':'Validando o pedido','executar':'Executando o atendimento',
                       'processar':'Processando a consulta','entregar':'Conferindo a entrega',
                       '__interrupt__':'Aguardando revisão'}.get(chave,'Avançando no grafo')
            elif msg.event=='custom':
                etapa='Recebendo os controles do grafo' if 'observacao_32' in msg.data else 'Acompanhando as equipes'
            if etapa:
                n+=1
                if msg.event=='updates' or time.monotonic()-ultimo>.25:
                    try:Path('andamento.txt').write_text(f'{etapa} · evento {n}',encoding='utf-8')
                    except OSError:pass
                    ultimo=time.monotonic()
            yield msg
