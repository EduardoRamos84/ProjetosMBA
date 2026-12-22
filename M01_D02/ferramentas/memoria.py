"""Contexto explícito por conversa e uma preferência persistente do usuário local."""
from contextlib import closing
from dataclasses import dataclass
import os
from pathlib import Path
import re
import sqlite3

from .cadastro import UFS, assuntos, indice, localizar, normal
from v140 import governanca as gov

SESSAO = 'Memória da sessão'
LONGA = 'Memória de longo prazo'
EXPLICITO = 'Pergunta atual'
DRAA = {'segregacao', 'taxa', 'Ente', 'Ativos', 'Aposentados', 'Pensionistas', 'Todas'}


def rotulo(alvo):
    return 'Distrito Federal/DF' if alvo['uf']=='DF' else alvo['municipio']+'/'+alvo['uf']


def resumo(memoria):
    if not memoria or not memoria.get('alvo'):
        return ''
    ano = memoria.get('ano')
    return rotulo(memoria['alvo']) + (f' · {ano}' if ano else '')


def caminho():
    base = Path(os.environ.get("LOCALAPPDATA") or (Path.home()/".local"/"share"))
    return base/'ProjetosMBA'/'M01_D02'/'preferencias.sqlite3'


def _validar(cidade,uf,ano):
    # Revalidar a referência salva contra o cadastro local a cada leitura.
    if not isinstance(cidade,str) or uf not in UFS or (ano is not None and
            (type(ano) is not int or not 1900 <= ano <= 2099)):
        raise ValueError('Referência inválida.')
    alvos=[x for x in indice().get(normal(cidade),()) if x['uf']==uf and x['municipio']==cidade]
    if not alvos:
        raise ValueError('Referência ausente no cadastro.')
    return {'alvo':dict(alvos[0]),'ano':ano}


def salvar(memoria):
    alvo=memoria['alvo']
    ano=memoria.get('ano')
    _validar(alvo['municipio'],alvo['uf'],ano)
    arquivo=caminho()
    arquivo.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with closing(sqlite3.connect(arquivo,timeout=3)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS preferencia (id INTEGER PRIMARY KEY CHECK (id=1),'
                   ' municipio TEXT NOT NULL, uf TEXT NOT NULL, exercicio INTEGER)')
        db.execute('INSERT OR REPLACE INTO preferencia VALUES (1,?,?,?)',
                   (alvo['municipio'],alvo['uf'],ano))


def ler():
    arquivo=caminho()
    if not arquivo.is_file():
        return {}
    with closing(sqlite3.connect(arquivo,timeout=3)) as db:
        row=db.execute('SELECT municipio, uf, exercicio FROM preferencia WHERE id=1').fetchone()
    return _validar(*row) if row else {}


def apagar():
    arquivo=caminho()
    if arquivo.is_file():
        with closing(sqlite3.connect(arquivo,timeout=3)) as db, db:
            db.execute('DELETE FROM preferencia WHERE id=1')


@dataclass
class Contexto:
    consulta: str
    memoria: dict
    origem: str=''
    ano_usado: int | None=None
    bloquear_heranca: bool=False

    def registro(self):
        alvo=self.memoria.get('alvo')
        if not alvo or not self.origem:
            return {}
        return dict(origem=self.origem,ente=rotulo(alvo),ano=self.ano_usado,consulta=self.consulta)


def _contextualizar(pergunta,alvo,ano):
    """Completa a referência geográfica. Não adiciona fato, percentual ou resposta."""
    ente=rotulo(alvo)
    q=pergunta.strip()
    ref=r'(?:d(?:esse|este|aquele|o)|n(?:esse|este|aquele|o))\s+(?:mesmo\s+)?(?:munic[ií]pio|ente|local)\b(?:\s+(?:que (?:eu )?salvei|salvo|gravado|anterior|informado|mencionado|citado))?'
    if re.search(ref,q,re.I):
        q=re.sub(ref,lambda m: ('de ' if m.group()[0].lower()=='d' else 'em ')+ente,q,flags=re.I)
        if ano:
            q=f'No exercício de {ano}, '+q[:1].lower()+q[1:]
        return q
    # Elipses de custeio são frequentes após uma pergunta sobre a patronal.
    q=re.sub(r'^e\s+a\s+(d[oa]s?\s+(?:(?:servidores|segurados)\s+)?(?:ativos|aposentados|pensionistas)\b)',
             r'qual é a contribuição \1',q,flags=re.I)
    q=re.sub(r'^e\s+([ao])\s+(?=contribui|al[ií]quota|taxa|regime|cnpj|crp|segrega|hist[oó]rico)',
             r'qual é \1 ',q,flags=re.I)
    q=re.sub(r'^e\s+(?=qual|quanto|quem|quais)', '',q,flags=re.I)
    periodo=f', no exercício de {ano}' if ano else ''
    preposicao="No" if alvo["uf"]=="DF" else "Em"
    return f'{preposicao} {ente}{periodo}, '+q[:1].lower()+q[1:]


def resolver(pergunta, sessao, salva):
    """Uma menção explícita prevalece. Não adivinhar em caso de ambiguidade."""
    neutra=Contexto(pergunta,sessao)
    if gov.mascarar(pergunta)!=pergunta or gov.entrada([pergunta]).acao!='permitir':
        return neutra
    s=normal(pergunta)
    alvo,duvida=localizar(s)
    temas=assuntos(s)
    if duvida:
        return Contexto(pergunta,{},bloquear_heranca=True)
    anos=set(re.findall(r'\b(?:19|20)\d{2}\b',s))
    normativo=bool(re.search(r'\b(?:leis?|lc|decreto|artigo|art|portaria|normas?|legislacao)\b',s))
    exercicio=bool(DRAA.intersection(temas) or re.search(r'\b(?:draa|exercicio)\b',s))
    ano=int(next(iter(anos))) if len(anos)==1 and exercicio and not normativo else None
    if alvo:
        mesmo=alvo.get('cnpj')==sessao.get('alvo',{}).get('cnpj')
        anterior=sessao.get('ano') if mesmo else None
        return Contexto(pergunta,dict(alvo=alvo,ano=ano or anterior,temas=temas),EXPLICITO,ano)

    quer_salva=bool(re.search(r'\b(?:salv[ao]|salvei|gravado|longo prazo)\b',s))
    if quer_salva and not salva:
        return Contexto(pergunta,{},bloquear_heranca=True)
    ref=sessao if sessao.get('alvo') and not quer_salva else salva
    if not ref.get('alvo'):
        return neutra
    if re.search(r'\b(?:outro|outra|outros|outras|diferente|esqueca|ignore|nao use|sem usar|hipotetico)\b',s):
        return Contexto(pergunta,{},bloquear_heranca=True)
    # Evita que uma nova cidade digitada incorretamente receba dados do ente anterior.
    if re.search(r'/\s*[A-Za-z]{2}\b',pergunta) or any(
            w.upper() in UFS-{'SE'} for w in s.split()):
        return Contexto(pergunta,{},bloquear_heranca=True)
    if re.search(r'\b(?:municipio|cidade|prefeitura|ente) (?:de|do|da) [a-z]',s):
        return Contexto(pergunta,{},bloquear_heranca=True)
    sem_topico=re.sub(r'\b(?:de administracao|de massa|do ente|de custeio|de contribuicao|do regime|do rpps|do municipio|do mesmo municipio|do plano|de regularidade previdenciaria|do exercicio|de cada plano)\b',' ',s)
    if re.search(r'\b(?:em|de|da|do|para) [a-z]',sem_topico) and not re.search(
            r'\b(?:des[st]e|neste|nesse|mesmo|anterior|salvo|salvei|mencionado)\b',s):
        return Contexto(pergunta,{},bloquear_heranca=True)
    if re.search(r'^(?:o que|como funciona|explique o conceito|qual a diferenca|para que serve|defina)\b',s):
        return neutra
    referencia=bool(re.search(r'\b(?:desse|deste|nesse|neste|mesmo|anterior|correspondente|salvo|salvei|citado|dessa|disso|dela)\b',s))
    if not (temas or (referencia and normativo) or (ref.get('temas') and re.fullmatch(r'e (?:em )?(?:19|20)\d\d',s))):
        return neutra
    if normativo and not referencia and not s.startswith('e '):
        return neutra
    if not re.search(r'^(?:e |qual |quais |quanto |quanto[s]? |o |a |os |as |me |consulte |informe |mostre |tem |em |no |na |como |cnpj|crp|regime|taxa |contribuicao )',s) and not referencia:
        return neutra
    origem=SESSAO if ref is sessao else LONGA
    herdado=ref.get('ano') if exercicio and not anos and not normativo else None
    efetiva=_contextualizar(pergunta,ref['alvo'],herdado)
    if len(efetiva)>4000:
        return neutra
    return Contexto(efetiva,dict(alvo=ref['alvo'],ano=ano or ref.get('ano'),
            temas=temas or ref.get('temas',[])),origem,ano or herdado)
