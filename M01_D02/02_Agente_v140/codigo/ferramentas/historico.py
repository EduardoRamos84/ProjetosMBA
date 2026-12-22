"""Arquivo privado no perfil local. O SQLite do grafo e o da interface têm finalidades distintas."""
from contextlib import contextmanager, closing
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import json
import os
import re
import shutil
import sqlite3

from .memoria import Contexto
from .confirmacao import EscolhaUF
from v140 import governanca as gov


def raiz():
    return Path(os.getenv('LOCALAPPDATA') or Path.home()/'.local/share')/'AgenteRPPS'/'Streamlit_140_Final'


def pasta(uid):
    if not re.fullmatch('[a-f0-9]{32}',uid):
        raise ValueError('Identificador inválido.')
    p=raiz()/'conversas'/uid
    if p.is_symlink() or not p.resolve().is_relative_to(raiz().resolve()):
        raise ValueError('Diretório de conversa inválido.')
    return p


@contextmanager
def banco():
    raiz().mkdir(mode=0o700,parents=True,exist_ok=True)
    with closing(sqlite3.connect(raiz()/'historico.sqlite3',timeout=6)) as db, db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA secure_delete=ON')
        db.execute('''CREATE TABLE IF NOT EXISTS conversas(
           id TEXT PRIMARY KEY,nome TEXT UNIQUE COLLATE NOCASE,titulo TEXT,modo TEXT,
           revisao INTEGER,alterada TEXT,total INTEGER,pendente INTEGER,dados TEXT)''')
        yield db


def titulo_seguro(s):
    if not s or len(s)>90 or gov.mascarar(s)!=s or re.search(r'(?i)(?:sk-|sb_publishable_|lsv2_|bearer |senha|password|api_key)',s):
        raise ValueError('Escolha um título curto sem dados pessoais ou credenciais.')
    return ' '.join(s.split())


def listar(modo=None,busca=''):
    with banco() as db:
        itens=[dict(r) for r in db.execute('SELECT id,nome,titulo,modo,revisao,alterada,total,pendente FROM conversas ORDER BY alterada DESC')]
    return [r for r in itens if (not modo or r['modo']==modo) and busca.casefold() in (r['titulo']+' '+r['nome']).casefold()]


def renomear(uid,titulo):
    titulo=titulo_seguro(titulo.strip())
    with banco() as db:
        db.execute('UPDATE conversas SET titulo=? WHERE id=?',(titulo,uid))


@contextmanager
def trava(uid):
    # Uma aba desatualizada nunca pode iniciar um segundo pedido pago para o mesmo turno.
    base=raiz()/'travas'
    pasta(uid)
    base.mkdir(exist_ok=True,parents=True)
    with closing(sqlite3.connect(base/(uid+'.sqlite'),timeout=.2)) as db,db:
        db.execute('BEGIN IMMEDIATE')
        yield


def excluir(uid):
    with trava(uid), banco() as db:
        dest=pasta(uid)
        if dest.is_dir():
            shutil.rmtree(dest)
        db.execute('DELETE FROM conversas WHERE id=?',(uid,))


def representar(c):
    d={k:getattr(c,k) for k in ('memoria','turnos_grafo','historico','bloquear_heranca','pausa',
                              'perfil','ajustes','pendente_envio','lote','suspensa')}
    for k in ('escolha_uf','contexto_pausa'):
        obj=getattr(c,k)
        d[k]=asdict(obj) if obj else None
    return json.dumps(d,ensure_ascii=False,allow_nan=False)


def retomar(uid):
    from agente import Conversa
    with banco() as db:
        row=db.execute('SELECT * FROM conversas WHERE id=?',(uid,)).fetchone()
    if not row or not pasta(uid).is_dir():
        raise ValueError('Conversa não localizada.')
    c=Conversa(persistir=True)
    c.uid=uid
    c.dados=pasta(uid)
    c.nome,c.revisao,c.modo,c.titulo=row['nome'],row['revisao'],row['modo'],row['titulo']
    d=json.loads(row['dados'])
    for k in ('memoria','turnos_grafo','historico','bloquear_heranca','pausa','ajustes',
              'pendente_envio','lote','suspensa'):
        setattr(c,k,d[k])
    c.perfil=tuple(d['perfil']) if d['perfil'] else None
    if d['escolha_uf']:
        c.escolha_uf=EscolhaUF(**d['escolha_uf'])
    if d['contexto_pausa']:
        ctx=d['contexto_pausa']
        if ctx['escolha']:ctx['escolha']=EscolhaUF(**ctx['escolha'])
        c.contexto_pausa=Contexto(**ctx)
    return c


def conferir(c):
    if c.revisao:
        with banco() as db:
            r=db.execute('SELECT revisao FROM conversas WHERE id=?',(c.uid,)).fetchone()
        if not r or r[0]!=c.revisao:
            raise ValueError('Outra aba atualizou esta conversa. Reabra pelo histórico.')


def gravar(c):
    if not c.persistir:return
    c.dados.mkdir(parents=True,exist_ok=True,mode=0o700)
    dados=representar(c)
    valores=(datetime.now(timezone.utc).isoformat(),len(c.historico),
             int(bool(c.pausa or c.escolha_uf or c.pendente_envio or c.lote)),dados)
    with banco() as db:
        if not c.revisao:
            c.titulo=c.titulo or (c.pendente_envio or {}).get('pergunta','')[:65] or c.nome
            db.execute('INSERT INTO conversas VALUES(?,?,?,?,1,?,?,?,?)',
                      (c.uid,c.nome,c.titulo,c.modo,*valores))
        else:
            up=db.execute('''UPDATE conversas SET revisao=revisao+1,alterada=?,total=?,pendente=?,dados=?
                             WHERE id=? AND revisao=?''',(*valores,c.uid,c.revisao))
            if not up.rowcount:raise ValueError('Reabra a versão atual do histórico.')
    c.revisao+=1
