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
from .retomada import preparar_temporario
from .opcoes import PAPEIS, validar, exigidas, pasta_grafo, conferir_indice

RAIZ = Path(__file__).resolve().parents[1]
OBRIGATORIAS = ('OPENAI_API_KEY','SUPABASE_URL','SUPABASE_PUBLISHABLE_KEY')
OPCIONAIS = ('TAVILY_API_KEY','BRAVE_SEARCH_API_KEY')
LABS = ('lab_ok','lab_veto')

def ambiente(secrets, pasta, operador, lab, cfg=None):
    cfg=validar(cfg)
    copiar = ('PATH','HOME','USERPROFILE','SystemRoot','WINDIR','TEMP','TMP','TMPDIR','LANG',
              'SSL_CERT_FILE','TIKTOKEN_CACHE_DIR','LOCALAPPDATA','APPDATA')
    env = {k:os.environ[k] for k in copiar if k in os.environ}
    if lab:
        env.update(OPENAI_API_KEY='credencial-local-ficticia',SUPABASE_URL='https://exemplo.supabase.co',
                   SUPABASE_PUBLISHABLE_KEY='sb_publishable_exemplo')
        if os.getenv('DIAG_LOCAL')=='1':
            env['DIAG_LOCAL']='1'
    else:
        campos=exigidas(cfg)
        if any(not secrets.get(k) for k in campos):
            raise ValueError('Confira a configuração dos serviços selecionados.')
        if 'FAISS_NACIONAL_PASTA' in campos and conferir_indice(secrets['FAISS_NACIONAL_PASTA']):raise ValueError('Confira o índice nacional da v140.')
        env.update({k:secrets[k] for k in campos+OPCIONAIS if secrets.get(k)})
    politica=governanca.politica(operador,cfg['max_turno'],cfg['max_conversa'],cfg['juiz'])
    if os.getenv('RPPS_DIAG_TESTE')=='1':env['RPPS_DIAG_TESTE']='1'
    env['PYTHONNOUSERSITE']='1'
    env.update(PREV_AUTORIZADO='1',PREV_MODELOS=json.dumps([cfg[k] for k in PAPEIS]),
               PREV_OPERADOR=cfg["executor"] or operador, PREV_CONVERSAS=str(pasta), PREV_POLITICA=politica.model_dump_json(),
               PREV_BASE=cfg['base'], PREV_BLOCO='40', PREV_ROUTER_35='1', TZ='America/Sao_Paulo',
               LANGSMITH_TRACING='false',LANGCHAIN_TRACING_V2='false',LANGGRAPH_CLI_NO_ANALYTICS='1',
               LANGGRAPH_DISABLE_ANALYTICS='true',PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    return env


def executar(pasta, nome, turno, texto, *, modo, segredos=None, autorizado=False,
             perfil='Técnico', operador='Eduardo Ramos', pedido=None, pausa_id=None, decisao=None,opcoes=None,recuperar=False,progresso=None,suspensao=None):
    cfg=validar(opcoes)
    if cfg['avulsa']:
        if decisao or recuperar:raise ValueError('Não há pausa retomável na modalidade avulsa.')
        with TemporaryDirectory(prefix='rpps_avulsa_') as local:
            return _rodar(local,nome,1,texto,modo,segredos,autorizado,perfil,operador,pedido,None,None,cfg,False,progresso,suspensao)
    return _rodar(pasta,nome,turno,texto,modo,segredos,autorizado,perfil,operador,pedido,pausa_id,decisao,cfg,recuperar,progresso,suspensao)


def completar(projeto):
    shutil.copy2(RAIZ/'v140/canal_31.py',projeto/'v140/canal_31.py')
    shutil.copytree(RAIZ/'v140/validacao',projeto/'v140/validacao',dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('__pycache__','*.ipynb'))
    preparar_temporario(projeto)
    # A plataforma também roda em um processo isolado. Aplique a mesma interpretação do texto.
    arquivo=projeto/'servir_31.py'
    alvo='    item={**item,"texto":gov.preparar_envio(item["texto"],gov.mascarar)}'
    codigo=arquivo.read_text(encoding='utf-8')
    if codigo.count(alvo)!=1:raise RuntimeError('Serviço incompatível com o adaptador da R4.')
    shutil.copy2(RAIZ/'ferramentas/declaracao.py',projeto/'declaracao_r4.py')
    arquivo.write_text(codigo.replace(alvo,alvo+'''
    if os.environ.get("RPPS_PLATAFORMA")=="1":
        from v140 import controle_turno
        from declaracao_r4 import vincular_pedido
        vincular_pedido(controle_turno,item["texto"])'''),encoding='utf-8')
    # Preservar o turno anterior da avaliação quando o processo muda entre perguntas.
    av=projeto/'v140/avaliacao_33.py'
    src=av.read_text(encoding='utf-8')
    ref='def criar_monitor(base,juiz=None,cli=None,nome_modelo=None):\n    anteriores={}'
    if src.count(ref)!=1:raise RuntimeError('Monitor incompatível.')
    av.write_text(src.replace(ref,'def criar_monitor(base,juiz=None,cli=None,nome_modelo=None,anteriores=None):\n    anteriores=dict(anteriores or {})'),encoding='utf-8')


def _rodar(pasta,nome,turno,texto,modo,segredos,autorizado,perfil,operador,pedido,pausa_id,decisao,cfg,recuperar,progresso,suspensao):
    lab = modo in LABS
    if not lab and (modo!='online' or not autorizado):
        raise PermissionError("As consultas externas estão desligadas.")
    if perfil not in ('Técnico','Orientativo'):
        raise ValueError('Perfil inválido.')
    destino=pasta_grafo(pasta).resolve()
    destino.mkdir(exist_ok=True,parents=True)
    env=ambiente(segredos or {},destino,operador,lab,cfg)
    req=dict(opcoes=cfg,recuperar=recuperar,modo=modo, nome=nome, turno=turno, texto=texto, perfil=perfil,
             pedido=pedido or uuid.uuid4().hex, pausa_id=pausa_id, decisao=decisao)
    with TemporaryDirectory(prefix='rpps_40_') as tmp:
        projeto=pacote_31.preparar(tmp)
        completar(projeto)
        if not lab:
            def vincular(a,b):
                try:
                    os.link(a,b)
                except OSError:
                    shutil.copyfile(a,b)
            shutil.copytree(RAIZ/'dados/cadprev',projeto/'dados/cadprev',copy_function=vincular,
                            ignore=shutil.ignore_patterns('*.zip'))
        def processar():
            return subprocess.run([sys.executable,'-B',str(RAIZ/'ferramentas/execucao.py')],cwd=projeto,env=env,
                  input=json.dumps(req).encode(),stdout=subprocess.PIPE,timeout=max(390,cfg['fidelidade']['turno']+310),
                  stderr=None if env.get('RPPS_DIAG_TESTE') or lab and env.get('DIAG_LOCAL') else subprocess.DEVNULL)
        if suspensao is not None or (progresso and cfg['acompanhar']):
            from concurrent.futures import ThreadPoolExecutor, wait
            with ThreadPoolExecutor(max_workers=1) as pool:
                futuro=pool.submit(processar)
                anterior=None
                while True:
                    wait([futuro],timeout=.35)
                    if suspensao is not None and suspensao.is_set():
                        (projeto/'.suspenso').touch()
                    try:
                        etapa=(projeto/'andamento.txt').read_text(encoding='utf8')[:100]
                    except OSError:etapa='Preparando o serviço local'
                    if progresso and cfg['acompanhar'] and etapa and etapa!=anterior:
                        progresso(etapa)
                        anterior=etapa
                    if futuro.done():break
                proc=futuro.result()
        else:proc=processar()
    if proc.returncode:
        raise RuntimeError("O processo do bloco 40 não concluiu.")
    r=json.loads(proc.stdout)
    if r.get("erro"):
        raise RuntimeError("O bloco 40 interrompeu esta execução ("+r['erro']+"). Confira o ambiente, as dependências e a disponibilidade dos serviços.")
    r['pedido']=req['pedido']
    return r
