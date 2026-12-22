"""Adaptador para o grafo do notebook. Sem modificação do código congelado."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import os
import subprocess
import sys
import uuid
from v140 import pacote_31, governanca
from v140.producao_30 import LUNA, TERRA

RAIZ = Path(__file__).resolve().parents[1]
OBRIGATORIAS = ('OPENAI_API_KEY','SUPABASE_URL','SUPABASE_PUBLISHABLE_KEY')
OPCIONAIS = ('TAVILY_API_KEY','BRAVE_SEARCH_API_KEY')
LABS = ('lab_ok','lab_veto')

def ambiente(secrets, pasta, operador, lab):
    copiar = ('PATH','HOME','USERPROFILE','SystemRoot','WINDIR','TEMP','TMP','TMPDIR','LANG',
              'SSL_CERT_FILE','TIKTOKEN_CACHE_DIR','LOCALAPPDATA','APPDATA')
    env = {k:os.environ[k] for k in copiar if k in os.environ}
    if lab:
        env.update(OPENAI_API_KEY='credencial-local-ficticia',SUPABASE_URL='https://exemplo.supabase.co',
                   SUPABASE_PUBLISHABLE_KEY='sb_publishable_exemplo')
        if os.getenv('DIAG_LOCAL')=='1':
            env['DIAG_LOCAL']='1'
    else:
        if any(not secrets.get(k) for k in OBRIGATORIAS):
            raise ValueError('Configure os três segredos antes de iniciar o atendimento.')
        env.update({k:secrets[k] for k in OBRIGATORIAS+OPCIONAIS if secrets.get(k)})
    politica=governanca.politica(operador,16,320,False)
    env.update(PREV_AUTORIZADO='1',PREV_MODELOS=json.dumps([LUNA,LUNA,TERRA]),
               PREV_OPERADOR=operador, PREV_CONVERSAS=str(pasta), PREV_POLITICA=politica.model_dump_json(),
               PREV_BASE='SUPABASE', PREV_BLOCO='40', PREV_ROUTER_35='1', TZ='America/Sao_Paulo',
               LANGSMITH_TRACING='false',LANGCHAIN_TRACING_V2='false',LANGGRAPH_CLI_NO_ANALYTICS='1',
               LANGGRAPH_DISABLE_ANALYTICS='true',PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    return env


def executar(pasta, nome, turno, texto, *, modo, segredos=None, autorizado=False,
             perfil='Técnico', operador='Eduardo Ramos', pedido=None, pausa_id=None, decisao=None):
    lab = modo in LABS
    if not lab and (modo!='online' or not autorizado):
        raise PermissionError("As consultas externas estão desligadas.")
    if perfil not in ('Técnico','Orientativo'):
        raise ValueError('Perfil inválido.')
    destino=Path(pasta).resolve()/'bloco_40'
    destino.mkdir(exist_ok=True,parents=True)
    env=ambiente(segredos or {},destino,operador,lab)
    req=dict(modo=modo, nome=nome, turno=turno, texto=texto, perfil=perfil,
             pedido=pedido or uuid.uuid4().hex, pausa_id=pausa_id, decisao=decisao)
    with TemporaryDirectory(prefix='rpps_40_') as tmp:
        projeto=pacote_31.preparar(tmp)
        if lab:
            shutil.copytree(RAIZ/'v140/validacao',projeto/'v140/validacao',ignore=shutil.ignore_patterns('__pycache__','*.ipynb'))
        else:
            def vincular(a,b):
                try:
                    os.link(a,b)
                except OSError:
                    shutil.copyfile(a,b)
            shutil.copytree(RAIZ/'dados/cadprev',projeto/'dados/cadprev',copy_function=vincular,
                            ignore=shutil.ignore_patterns('*.zip'))
        proc=subprocess.run([sys.executable,'-B',str(RAIZ/'ferramentas/execucao.py')],cwd=projeto,env=env,
                  input=json.dumps(req).encode(),stdout=subprocess.PIPE,timeout=330,
                  stderr=None if lab and env.get('DIAG_LOCAL') else subprocess.DEVNULL)
    if proc.returncode:
        raise RuntimeError("O processo do bloco 40 não concluiu.")
    r=json.loads(proc.stdout)
    if r.get("erro"):
        raise RuntimeError("O bloco 40 interrompeu esta execução ("+r['erro']+"). Confira o ambiente, as dependências e a disponibilidade dos serviços.")
    r['pedido']=req['pedido']
    return r
