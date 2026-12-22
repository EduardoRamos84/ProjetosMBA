"""Opções do formulário da célula 40J e limites de saída do transporte local."""
from pathlib import Path
from v140.producao_30 import OPCOES, LUNA,TERRA,GROQ,HAIKU,SONNET,NEON,CARBON
from v140 import watchdog_38, resiliencia_37, controle_consenso, governanca
from v140.fidelidade_37 import modelo_valido
import hashlib
import json
import re

PAPEIS={'principal':list(OPCOES),'triagem':[LUNA,GROQ,HAIKU,NEON],'normativo':[TERRA,GROQ,SONNET,CARBON,LUNA]}
PADRAO=dict(principal=LUNA,triagem=LUNA,normativo=TERRA,base='SUPABASE',tecnico=True,acompanhar=True,
            local=True,monitor=False,modelo_monitor='gpt-6-luna',auditor='gpt-6.1-terra',juiz=False,
            max_turno=16,max_conversa=320,projeto='M01-D02-v140',avulsa=False,plataforma=False,executor='',
            prazos=watchdog_38.politica(),fidelidade=resiliencia_37.politica(),
            consenso=controle_consenso.limites(criterio='suficiencia'))
EXTRAS=('LANGSMITH_API_KEY','GROQ_API_KEY','ANTHROPIC_API_KEY','GEMINI_API_KEY','FAISS_NACIONAL_PASTA')
def validar(config=None):
    cfg={**PADRAO,**(config or {})}
    if set(cfg)-set(PADRAO)-{'remoto','textos'}:raise ValueError('Opção desconhecida.')
    for k,v in PADRAO.items():
        if type(v)==bool and type(cfg[k])!=bool:raise ValueError('Opção inválida.')
    for k in PAPEIS:
        if cfg[k] not in PAPEIS[k]:raise ValueError('Modelo não disponível para esse papel.')
    if cfg['base'] not in ('FAISS','SUPABASE','HIBRIDO'):raise ValueError('Base inválida.')
    if cfg['modelo_monitor'] not in ('gpt-6-luna','gpt-6.1-terra'):raise ValueError('Monitor inválido.')
    if not re.fullmatch('[A-Za-z0-9_.-]{1,70}',cfg['projeto']):raise ValueError('Projeto LangSmith inválido.')
    if cfg['executor']:governanca.politica(cfg['executor'],cfg['max_turno'],cfg['max_conversa'],False)
    modelo_valido(cfg['auditor'])
    cfg['prazos']=watchdog_38.politica(**cfg['prazos'])
    cfg['fidelidade']=resiliencia_37.politica(**cfg['fidelidade'])
    cfg['consenso']=controle_consenso.limites(**cfg['consenso'])
    if cfg.get('textos') and not cfg.get('remoto'):raise ValueError('Envio de textos sem autorização de rastros.')
    return cfg


def exigidas(cfg):
    # OpenAI é usado também para os embeddings e o auditor.
    chaves=['OPENAI_API_KEY']
    if cfg['base']!='FAISS':chaves.extend(['SUPABASE_URL','SUPABASE_PUBLISHABLE_KEY'])
    chaves.extend(OPCOES[cfg[k]][1] for k in PAPEIS)
    if cfg.get('remoto'):chaves.append('LANGSMITH_API_KEY')
    if cfg['base']!='SUPABASE':chaves.append('FAISS_NACIONAL_PASTA')
    return tuple(dict.fromkeys(chaves))


def conferir_indice(nome):
    if not nome:return 'Aponte para a pasta existente do FAISS nacional.'
    base=Path(nome).expanduser()
    if not base.is_absolute():return 'Use o caminho completo da pasta.'
    try:
        arq=base/'indice_faiss_nacional_v1'/'manifesto_faiss.json'
        if arq.stat().st_size>20_000_000:raise ValueError()
        if hashlib.sha256(arq.read_bytes()).hexdigest()!='3eb0aad4d0f5ed738f2990a03b885903501b1b42cebf447f0530d67a94c9e814':
            return 'O manifesto não corresponde ao índice nacional da v140.'
        if not (base/'preparacao_batch_v1'/'estado_preparacao.json').is_file():raise ValueError()
    except (OSError,ValueError):
        return 'Pasta nacional incompleta ou inacessível.'
    return ''


def sem_credenciais(cfg):
    # Nem mesmo autorizações opcionais são restauradas de outra sessão do navegador.
    return {k:v for k,v in validar(cfg).items() if k in PADRAO and k not in ('monitor','juiz')}


def pasta_grafo(dados):
    return Path(dados)/'conversas'/'v140'/'bloco_40'
