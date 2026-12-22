"""Contexto explícito por conversa e uma preferência persistente do usuário local."""
from contextlib import closing
from dataclasses import dataclass
import os
from pathlib import Path
import re
import sqlite3

from .cadastro import UFS, assuntos, indice, localizar, normal
from v140 import governanca as gov
from .declaracao import completar_draa
from .confirmacao import (EscolhaUF, criar_escolha, molde_da_consulta, sigla_isolada, PALAVRAS_CURTAS)

SESSAO = 'Memória da sessão'
LONGA = 'Memória de longo prazo'
EXPLICITO = 'Pergunta atual'
CONFIRMADA = 'UF confirmada'
DRAA = {'segregacao', 'taxa', 'Ente', 'Ativos', 'Aposentados', 'Pensionistas', 'Todas'}


def rotulo(alvo):
    return 'Distrito Federal/DF' if alvo['uf']=='DF' else alvo['municipio']+'/'+alvo['uf']


def resumo(memoria):
    if not memoria or not memoria.get('alvo'):
        return ''
    ano = memoria.get('ano')
    return rotulo(memoria['alvo']) + (f' · {ano}' if ano else '')


def caminho():
    from .historico import raiz
    return raiz()/'preferencias.sqlite3'


def _antiga():
    return caminho().parent.parent/'Streamlit_140_R2'/'preferencias.sqlite3'


def _validar(cidade,uf,ano):
    if not isinstance(cidade,str) or uf not in UFS or (ano is not None and
            (type(ano)!=int or not 1900<=ano<=2099)):
        raise ValueError('Referência inválida.')
    alvos=[a for a in indice().get(normal(cidade),()) if a['uf']==uf and a['municipio']==cidade]
    if len(alvos)!=1:raise ValueError('Ente inválido.')
    return {'alvo':dict(alvos[0]),'ano':ano}


def _tabelas(db):
    db.execute('CREATE TABLE IF NOT EXISTS preferencia(id INTEGER PRIMARY KEY, municipio TEXT,uf TEXT,exercicio INTEGER)')
    db.execute('CREATE TABLE IF NOT EXISTS referencias(id TEXT PRIMARY KEY, municipio TEXT,uf TEXT,exercicio INTEGER,temas TEXT,ativa INTEGER)')


def salvar(memoria):
    import json
    a,ano=memoria['alvo'],memoria.get('ano')
    cidade,uf=a['municipio'],a['uf']
    _validar(cidade,uf,ano)
    f=caminho()
    f.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    temas=[t for t in memoria.get('temas',[]) if t in NOMES_TEMAS]
    chave=a['cnpj']+'-'+str(ano or 0)
    with closing(sqlite3.connect(f)) as db,db:
        _tabelas(db)
        db.execute('UPDATE referencias SET ativa=0')
        db.execute('INSERT OR REPLACE INTO referencias VALUES(?,?,?,?,?,1)',(chave,cidade,uf,ano,json.dumps(temas)))
        db.execute('INSERT OR REPLACE INTO preferencia VALUES(1,?,?,?)',(cidade,uf,ano))


def referencias():
    import json
    if not caminho().is_file():return {}
    with closing(sqlite3.connect(caminho())) as db,db:
        _tabelas(db)
        return {k:dict(_validar(c,u,a),temas=json.loads(t),ativa=bool(ativa)) for k,c,u,a,t,ativa in
            db.execute('SELECT * FROM referencias ORDER BY ativa DESC,municipio,exercicio DESC')}


def importar_r3():
    if not _antiga().is_file():return False
    with closing(sqlite3.connect(_antiga().resolve().as_uri()+'?mode=ro',uri=True)) as db:
        row=db.execute('SELECT municipio,uf,exercicio FROM preferencia WHERE id=1').fetchone()
    if row:salvar(_validar(*row))
    return bool(row)


def ler():
    return next(({k:v for k,v in r.items() if k!='ativa'} for r in referencias().values() if r['ativa']),{})


def apagar(chave=None):
    if not caminho().is_file():return
    with closing(sqlite3.connect(caminho())) as db,db:
        _tabelas(db)
        if chave is None:
            db.execute('DELETE FROM referencias WHERE ativa=1')
        else:db.execute('DELETE FROM referencias WHERE id=?',(chave,))
        if not db.execute('SELECT 1 FROM referencias WHERE ativa=1').fetchone():
            db.execute('DELETE FROM preferencia')


@dataclass
class Contexto:
    consulta: str
    memoria: dict
    origem: str=''
    ano_usado: int | None=None
    bloquear_heranca: bool=False
    recordar: bool=False
    aviso: str=''
    varios: bool=False
    escolha: EscolhaUF | None=None
    retomada: str=''

    def registro(self):
        alvo=self.memoria.get('alvo')
        if not alvo or not self.origem:
            return {}
        dados=dict(origem=self.origem,ente=rotulo(alvo),ano=self.ano_usado,consulta=self.consulta)
        if self.retomada:
            dados.update(pergunta_pendente=self.retomada,uf_confirmada=alvo['uf'])
        return dados


# Os nomes vêm do cadastro. Só persistimos a referência escolhida pelo usuário.
NOMES_TEMAS = {
    'segregacao':'segregação de massa', 'taxa':'taxa de administração',
    'Ente':'contribuição patronal', 'Ativos':'contribuição dos servidores ativos',
    'Aposentados':'contribuição dos aposentados', 'Pensionistas':'contribuição dos pensionistas',
    'Todas':'alíquotas de contribuição', 'cnpj':'CNPJ', 'regime':'regime previdenciário',
    'historico':'histórico do regime', 'crp':'CRP'
}
LEGAL=r'\b(?:leis?|lc|decreto|artigo|art|portaria|normas?|legislacao|vigencia|legal|juridic\w*|fundamento|divergencia)\b'
REF=r'\b(?:desse|deste|nesse|neste|mesm[ao]|anterior|correspondente|salv[ao]|salvei|gravado|mencionado|citad[ao]|dessa|desta|nessa|nela|nele|dele|dela|ali|la)\b'
CONCEITO=r'^(?:o que (?:e|sao|significa)|como funciona|explique (?:o conceito|a diferenca)|qual (?:e )?a diferenca|para que serve|defina)\b'


def _recordacao(s):
    # Perguntar pelo contexto não é uma nova busca no CADPREV.
    if re.search(r'\b(?:cnpj|crp|regime|aliquota|contribuicao|patronal|taxa|lei|segregacao|endereco|prefeito|governador)\b',s):
        return False
    sujeito=r'(?:ente(?: federativo)?|municipio|cidade|localidade|estado|uf|exercicio|ano|referencia|contexto)'
    return bool(re.search(r'\b(?:qual|que|lembra|lembre|informe|diga|estamos|estavamos|consultamos)\b',s)
                and re.search(r'\b'+sujeito+r'\b',s)
                and (re.search(r'\b(?:analis\w*|consult\w*|usando|falando|tratando|vendo|pesquis\w*|estud\w*|memoria|conversa|sessao|salv\w*|grav\w*|lembra\w*|anterior|ultimo|ultima|atual|escolhi|informei|mencionei|ativo|ativa|discut\w*)\b',s)
                     or re.fullmatch(r'(?:e )?qual (?:e |era |foi )?(?:o |a )?'+sujeito,s)))


def _risco_de_troca(s,pergunta):
    """Não confundir complementos do assunto com um novo nome geográfico."""
    if re.search(r'/\s*[A-Za-z]{2}\b',pergunta) or any(w.upper() in UFS-{'SE'} for w in s.split()):
        return True
    if re.search(r'\b(?:outro|outra|outros|outras|diferente|esqueca|ignore|nao use|sem usar|hipotetico|mude para|troque para)\b',s):
        return True
    # Após remover complementos previdenciários conhecidos, uma localidade sem
    # correspondência, mesmo se grafada incorretamente, impede a herança.
    resto=re.sub(r'\b(?:de|da|do|das|dos|no|na|em|para)(?: [oa]s?)? (?:mesm[ao] )?(?:administracao|massa|segregacao|aliquotas?|taxa|contribuic\w*|custeio|ente|municipio|cidade|estado|regime|rpps|draa|crp|cnpj|planos?|cada|exercicio|ano|referencia|regularidade|servidor\w*|segurado\w*|ativos?|inativos?|aposentado\w*|pensionista\w*|patronal|valor|cadprev|prefeitura|historico|previdencia|instituto|dados|memoria|forma|cadastro|todos|ambos|hoje|agora|um|uma|quem|quanto|que|nosso|nossa|dele|dela|la|aqui)\b',' ',s)
    return bool(re.search(r'\b(?:em|de|da|do|para|no|na) [a-z]',resto))


def _completar(q,alvo,ano):
    """Reescreve somente a pergunta que vai para o agente, sem inserir fatos."""
    ente=rotulo(alvo)
    q=q.strip()
    q=re.sub(r'^e\s+(?:a|o)\s+(d[oa]s?\s+(?:(?:servidores|segurados)\s+)?(?:ativos|inativos|aposentados|pensionistas)\b)',
             r'qual é a contribuição \1',q,flags=re.I)
    q=re.sub(r'^e\s+([ao])\s+(?=contribui|patronal|al[ií]quota|taxa|regime|cnpj|crp|segrega|hist[oó]rico)',
             r'qual é \1 ',q,flags=re.I)
    q=re.sub(r'^e\s+(?=qual|quanto|quem|quais)', '',q,flags=re.I)
    ref=(r'\b([dn])(?:ess[ae]|est[ae]|aquel[ae]|[oa])\s+(?:mesm[oa]\s+)?'
         r'(?:munic[ií]pio|ente(?: federativo)?|cidade|local|estado)\b'
         r'(?:\s+(?:que (?:eu )?salvei|salv[oa]|gravad[oa]|anterior|informad[oa]|mencionad[oa]|citad[oa]))?')
    def trocar(m):
        prep=('do ' if alvo['uf']=='DF' else 'de ') if m[1].lower()=='d' else ('no ' if alvo['uf']=='DF' else 'em ')
        return prep+ente
    q,trocou=re.subn(ref,trocar,q,flags=re.I)
    pre=[]
    if not trocou:
        pre.append(('No ' if alvo['uf']=='DF' else 'Em ')+ente)
    if ano:
        pre.append(('no' if pre else 'No')+f' exercício de {ano}')
    if pre:
        return ', '.join(pre)+', '+q[:1].lower()+q[1:]
    return q[:1].upper()+q[1:]


def resolver(pergunta, sessao, salva, escolha=None):
    """Um resolvedor para os dois modos. Só uma referência inequívoca pode ser usada."""
    neutra=Contexto(pergunta,sessao)
    if gov.mascarar(pergunta)!=pergunta or gov.entrada([pergunta]).acao!='permitir':
        return neutra
    s=normal(pergunta)
    if escolha:
        if s in ('cancelar','cancela','cancelar escolha','cancelar consulta'):
            return Contexto(pergunta,{},bloquear_heranca=True,aviso='Escolha cancelada. Você pode iniciar outra consulta.')
        uf=escolha.sigla(pergunta)
        if uf in escolha.opcoes:
            pedido=escolha.preencher(uf)
            resolvido=resolver(pedido,escolha.anterior,{})
            if resolvido.origem and resolvido.memoria['alvo']['uf']==uf:
                resolvido.origem=CONFIRMADA
                resolvido.retomada=escolha.pergunta
                if escolha.simples() and not (escolha.anterior.get('temas') or escolha.anterior.get('molde')):
                    resolvido.aviso=f'Ente confirmado · {rotulo(resolvido.memoria["alvo"])}. Qual assunto deseja consultar?'
                return resolvido
            return Contexto(pergunta,{},bloquear_heranca=True,aviso='Informe o assunto e o nome completo com a UF na mesma pergunta.')
        if uf or (not localizar(s)[0] and not criar_escolha(pergunta,{})):
            return Contexto(pergunta,{},bloquear_heranca=True,aviso=escolha.aviso(uf),escolha=escolha)
        if criar_escolha(pergunta,{}) and normal(escolha.pergunta)==s:
            return Contexto(pergunta,{},bloquear_heranca=True,aviso=escolha.aviso(),escolha=escolha)
        # Ao indicar expressamente outro ente, o usuário pode trocar o alvo
        # sem repetir a pergunta. O novo assunto, quando informado, prevalece.
        sessao=escolha.anterior
        salva={}
    elif sigla_isolada(s) and s!='df':
        return Contexto(pergunta,{},aviso='Não há escolha de UF em aberto. Informe o município e a UF junto com a pergunta.')
    alvo,duvida=localizar(s)
    temas=assuntos(s)
    legal=bool(re.search(LEGAL,s))
    if duvida:
        pendente=criar_escolha(pergunta,sessao)
        if pendente:
            return Contexto(pergunta,{},bloquear_heranca=True,aviso=pendente.aviso(),escolha=pendente)
        return Contexto(pergunta,{},bloquear_heranca=True,aviso=duvida,
                        varios=duvida.startswith('Esta consulta local examina'))
    if re.search(CONCEITO,s) and not alvo:
        return neutra
    if not alvo and re.search(r'\b(?:n[aã]o use|sem usar|ignore|esqueca) (?:a |o )?(?:memoria|historico|preferencia|referencia|ente|municipio|contexto|conversa)\b',s):
        return Contexto(pergunta,{},bloquear_heranca=True,aviso='Contexto desativado nesta conversa. Informe o ente e a UF na próxima consulta.')
    quer_salva=bool(re.search(r'\b(?:salv[ao]|salvei|gravad[oa]|longo prazo|preferencia)\b',s))
    ref=sessao if sessao.get('alvo') and not quer_salva else salva
    origem=SESSAO if ref is sessao else LONGA
    if not alvo and not legal and re.fullmatch(r'(?:e )?(?:qual (?:era|e) |retome |continuar |repita )?(?:o |a )?(?:ultimo )?(?:assunto|tema|consulta|referencia) (?:que )?(?:eu )?(?:salvei|salv[oa]|gravad[oa])',s):
        if not salva.get('alvo'):
            return Contexto(pergunta,{},recordar=True,aviso='Nenhuma referência de longo prazo está ativa.')
        return Contexto(pergunta,dict(salva),LONGA,salva.get('ano'),recordar=True)
    if not alvo and _recordacao(s):
        if not ref.get('alvo'):
            return Contexto(pergunta,{},recordar=True,aviso=(
                'Não há uma preferência disponível. Salve uma referência e habilite seu uso.' if quer_salva
                else 'Esta conversa ainda não tem um ente. Informe o nome e a UF para começar.'))
        return Contexto(pergunta,dict(ref),origem,ref.get('ano'),recordar=True)
    anos=set(re.findall(r'\b(?:19|20)\d{2}\b',s))
    if not alvo and quer_salva and not ref.get('alvo'):
        return Contexto(pergunta,{},aviso='Não há uma preferência disponível. Salve uma referência ou informe o ente e a UF.')
    if not alvo and not legal and _risco_de_troca(s,pergunta):
        if temas or re.search(r'\b(?:ente|municipio|cidade|outro|outra|ignore|esqueca)\b',s) or '/' in pergunta:
            return Contexto(pergunta,{},bloquear_heranca=True,aviso='Não identifiquei o novo ente com segurança. Informe o nome e a UF junto com a pergunta.')
        return neutra
    if not alvo and not ref.get('alvo'):
        return neutra
    if alvo:
        mesmo=alvo['cnpj']==sessao.get('alvo',{}).get('cnpj')
        anterior=sessao if mesmo else {}
        origem=EXPLICITO
    else:
        alvo=ref['alvo']
        anterior=ref
    if origem==LONGA and not temas and not legal and re.fullmatch(r'(?:e )?(?:em |no ano de |para )?(?:19|20)\d{2}',s) and ref.get('temas'):
        sessao=ref
    # Uma alteração só do ano ou só do ente repete o último assunto cadastral.
    curta=s
    for nome in (normal(alvo['municipio']),normal(alvo['uf']),*(['distrito federal','brasilia'] if alvo['uf']=='DF' else [])):
        curta=re.sub(r'\b'+re.escape(nome)+r'\b',' ',curta)
    curta=re.sub(r'\b(?:19|20)\d{2}\b',' ',curta)
    repeticao=bool(not temas and not legal and (anos or origem==EXPLICITO) and (sessao.get('temas') or sessao.get('molde'))
                   and set(curta.split()) <= PALAVRAS_CURTAS)
    if repeticao:
        temas=sessao.get('temas',[])
    referencia=bool(re.search(REF,s))
    if origem!=EXPLICITO and not (temas or referencia or (legal and s.startswith('e '))):
        return neutra
    if origem!=EXPLICITO and legal and not referencia and not s.startswith('e '):
        return neutra
    financeiro=bool(DRAA.intersection(temas) or re.search(r'\b(?:draa|exercicio)\b',s))
    ano=int(next(iter(anos))) if len(anos)==1 and financeiro and not legal else None
    herdado=anterior.get('ano') if financeiro and not legal and not anos else None
    if repeticao and not anos and financeiro:
        herdado=sessao.get('ano')
    periodo=ano or herdado
    memoria=dict(alvo=dict(alvo),ano=periodo or anterior.get('ano'),temas=temas or anterior.get('temas',[]))
    if repeticao and sessao.get('molde') and not anos and origem==EXPLICITO:
        antes,depois=sessao['molde']
        if alvo['uf']!='DF':
            antes=re.sub(r'\bdo $','de ',antes)
            antes=re.sub(r'\bno $','em ',antes)
            antes=re.sub(r'\bNo $','Em ',antes)
        efetiva=antes+rotulo(alvo)+depois
        if periodo and not re.search(r'\b(?:19|20)\d{2}\b',efetiva) and not re.search(LEGAL,normal(efetiva)):
            efetiva=f'No exercício de {periodo}, '+efetiva
    elif repeticao and temas:
        assunto=' e '.join(NOMES_TEMAS[t] for t in temas)
        simples=completar_draa(temas[0],normal(assunto),rotulo(alvo),periodo) if len(temas)==1 else ''
        efetiva=simples or _completar('Consulte '+assunto+'.',alvo,periodo or (int(next(iter(anos))) if len(anos)==1 else None))
    elif origem==EXPLICITO:
        efetiva=(f'No exercício de {herdado}, '+pergunta if herdado else pergunta)
    else:
        curta_draa=completar_draa(temas[0],s,rotulo(alvo),periodo) if len(temas)==1 and not legal and len(anos)<=1 else ''
        efetiva=curta_draa or _completar(pergunta,alvo,herdado)
    if len(efetiva)>4000:
        return Contexto(pergunta,{},aviso='A pergunta com o contexto excede o limite de 4.000 caracteres. Encurte o texto.')
    molde=molde_da_consulta(efetiva,alvo)
    if molde:
        memoria['molde']=molde
    return Contexto(efetiva,memoria,origem,periodo)
