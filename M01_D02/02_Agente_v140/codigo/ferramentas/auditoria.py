"""Entrada da 40K. Isola os dados de cada conversa e seleciona apenas as células da distribuição."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import hashlib
import re
import ast
import os
import sys
import shutil
import subprocess
from functools import lru_cache
from .bloco_40 import RAIZ, completar
from .opcoes import validar, PAPEIS
from v140.pacote_31 import preparar
from v140.producao_30 import OPCOES

CELULAS=dict(zip(['40A','40B','40C','40D','40E','40F','40G','40H','40I','40I.1','40I.2',
   '40K','40K.1','40K.1A','40K.1B','40K.1C','40K.1D','40K.2','40K.3','40K.4','40K.5','40K.6','40K.7','40K.8','40K.9','40K.10'],
   [*range(1110,1143,3),*range(1146,1189,3)]))
LOCAL=[k for k in CELULAS if k.startswith('40K')]
PAGOS={'AUTORIZAR_AUDITOR_40','AUTORIZAR_IMPACTO_40','AUTORIZAR_HISTORICO_40'}
REMOTOS={'LER_LANGSMITH_40','ENVIAR_OPINIAO_40'}
PADROES={'MOSTRAR_TEXTOS_40':False,'EXPORTAR_EVIDENCIAS_40':False,
          'LER_HISTORICO_40':True,'TURNO_40':0,'TURNO_HISTORICO_40':0,'EXPORTAR_40':True}


@lru_cache(maxsize=1)
def ler_celulas():
    conteudo=(RAIZ/'v140/M01_D02_Agente_Previdenciario_v0_140.ipynb').read_bytes()
    if hashlib.sha256(conteudo).hexdigest()!='fedd637f0b3e828729fdb1de0ce22eb92bd554780a1b939da07397be3956acb6':
        raise ValueError('O notebook distribuído foi modificado. Restaure a cópia do ZIP.')
    n=json.loads(conteudo)
    saida={}
    for codigo,i in CELULAS.items():
        s=''.join(n['cells'][i]['source'])
        titulo=''.join(n['cells'][i-1]['source']).splitlines()[0].lstrip('# ')
        campos={}
        for l in s.splitlines():
            if '#@param' not in l:continue
            antes,tipo=l.split('#@param',1)
            nome,valor=antes.split('=',1)
            nome=nome.strip()
            opcoes=json.loads(tipo) if tipo.strip().startswith('[') else []
            campos[nome]=(PADROES.get(nome,ast.literal_eval(valor.strip())),opcoes)
        saida[codigo]=dict(titulo=titulo,codigo=s,campos=campos)
    return saida


def preparacao(codigos,params):
    for codigo in codigos:
        if codigo not in CELULAS:raise ValueError('Célula não permitida.')
    campos={k:v for cod in codigos for k,v in ler_celulas()[cod]['campos'].items()}
    dados={}
    for k,(valor,opcoes) in campos.items():
        v=params.get(k,valor)
        if type(v)!=type(valor) or (opcoes and v not in opcoes):
            raise ValueError('Opção inválida em '+k)
        if k=='ULTIMOS_40' and not 1<=v<=100:raise ValueError('Use de 1 a 100 turnos.')
        if k.startswith('TURNO_') and v<0:raise ValueError('Turno inválido.')
        if isinstance(v,str) and len(v)>4000:raise ValueError('Texto acima do limite de 4.000 caracteres.')
        if v and (k.startswith('CONVERSA') or k in ('CONSULTAR_40','COMPARAR_CONVERSA_40','ID_LOTE_PAINEL_40','TRACE_ID_40')) and not re.fullmatch('[A-Za-z0-9_-]{1,100}',v):
            raise ValueError('Identificador inválido.')
        if isinstance(v,str) and re.search(r'(?i)(?:sk-(?:proj-)?|sb_(?:secret|publishable)_|gsk_|lsv2_|gh[pousr]_)[a-z0-9_-]{10,}|(?:api_key|senha|password)\s*[:=]|bearer\s+\S+',v):
            raise ValueError('Remova credenciais do formulário de avaliação.')
        dados[k]=v
    return dados


def copiar_dados(dados,projeto):
    # Somente registros de leitura. Nunca importar scripts, credenciais ou objetos de checkpoints de terceiros.
    for sub in ('v140/logs','conversas/v140','v140/avaliacao_33'):
        origem=Path(dados)/sub
        if not origem.is_dir():continue
        for f in origem.rglob('*'):
            if not f.is_file() or f.suffix not in ('.json','.jsonl','.sqlite') or f.is_symlink():continue
            if f.suffix=='.sqlite' and not f.name.startswith('cooperacao_'):continue
            if not f.resolve().is_relative_to(origem.resolve()):continue
            dst=projeto/sub/f.relative_to(origem)
            dst.parent.mkdir(parents=True,exist_ok=True)
            if not dst.exists():shutil.copyfile(f,dst)


def executar(codigos,conversa=None,params=None,*,credenciais=None,autorizar_pagamento=False,
             autorizar_remoto=False,comparar=None,detalhar=False):
    if isinstance(codigos,str):codigos=[codigos]
    params=preparacao(codigos,params or {})
    pago=any(params.get(k) for k in PAGOS)
    remoto=any(params.get(k) for k in REMOTOS)
    if pago and not autorizar_pagamento:raise PermissionError('Autorize o custo da auditoria.')
    if remoto and not autorizar_remoto:raise PermissionError('Autorize a comunicação com o LangSmith.')
    cfg=validar(conversa.ajustes if conversa else {})
    nome=conversa.nome if conversa else 'estudo'
    if not re.fullmatch('[a-zA-Z0-9_-]{1,60}',nome):raise ValueError('Nome inválido.')
    env={k:os.environ[k] for k in ('PATH','HOME','SYSTEMROOT','SystemRoot','USERPROFILE','WINDIR','LANG','APPDATA',
          'LOCALAPPDATA','TMP','TMPDIR','TEMP','SSL_CERT_FILE','TIKTOKEN_CACHE_DIR') if k in os.environ}
    chaves=set()
    if pago:chaves.add(OPCOES[cfg['principal']][1])
    if remoto:chaves.add('LANGSMITH_API_KEY')
    for chave in chaves:
        if not (credenciais or {}).get(chave):raise ValueError('Configure '+chave+' no .env.')
        env[chave]=credenciais[chave]
    env.update(PREV_BLOCO='40',PREV_BASE=cfg['base'],PREV_MODELOS=json.dumps([cfg[k] for k in PAPEIS]),
               PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',LANGSMITH_TRACING='false',LANGCHAIN_TRACING_V2='false')
    if os.getenv('RPPS_DIAG_TESTE'):env['RPPS_DIAG_TESTE']='1'
    with TemporaryDirectory(prefix='rpps_leitura_') as tmp:
        proj=preparar(tmp)
        completar(proj)
        for html in ('painel_32.html','painel_33.html'):
            shutil.copyfile(RAIZ/'v140'/html,proj/'v140'/html)
        if conversa:copiar_dados(conversa.dados,proj)
        if comparar:copiar_dados(comparar.dados,proj)
        env['PREV_CONVERSAS']=str(proj/'conversas'/'v140'/'bloco_40')
        logs=proj/'v140'/'logs'
        anteriores=set(logs.rglob('*.json'))
        req={'nome':nome,'celulas':{k:ler_celulas()[k]['codigo'] for k in codigos},
             'params':params,'detalhes':detalhar,'rede':remoto or pago}
        proc=subprocess.run([sys.executable,'-B',str(RAIZ/'ferramentas/leitura.py')],cwd=proj,env=env,
              input=json.dumps(req).encode(),stdout=subprocess.PIPE,
              stderr=None if env.get('RPPS_DIAG_TESTE') else subprocess.DEVNULL,timeout=1800 if pago else 140)
        if proc.returncode:raise RuntimeError('Não foi possível iniciar a leitura da 40K.')
        saida=json.loads(proc.stdout)
        saida['arquivos']=[]
        if conversa and conversa.persistir:
            for arq in sorted(set(logs.rglob('*.json'))-anteriores):
                alvo=conversa.dados/'v140'/'logs'/arq.relative_to(logs)
                alvo.parent.mkdir(parents=True,exist_ok=True)
                if not alvo.exists():shutil.copyfile(arq,alvo)
                saida['arquivos'].append(arq.relative_to(logs).as_posix())
        return saida
