"""Regressão offline. Não inicia o painel nem chama modelos ou serviços.
Uso em M01_D02 com cópias de leitura de conversas já encerradas e de confiança.
python -B -m v140.validacao.reproduzir_140 BANCO_138 LOGS_138 FILA_138 BANCO_139 LOGS_139 FILA_139
"""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import json,re,shutil,sys,tempfile
from .reproduzir_138 import r,sv,cc,cp,sintetizar,evidencias_independentes,reconstruir
from .. import ligacao_41,painel_bloco
from ..fidelidade_37 import nivel
from ..revisao_115 import auditar_router

def ler(p):
    return json.loads(p.read_bytes())

def lote(versao,logs,fila):
    nome="perguntas_"+versao+"_40_1"
    esperado=(Path(__file__).resolve().parents[1]/'documentacao/Perguntas_40J_v140.txt').read_text().splitlines()
    assert [a["pergunta"] for a in r.ds]==esperado and len(esperado)==9
    dados=ler(fila)
    assert not dados['pendentes'] and dados['situacao']=='livre'
    itens=[x['pedido'] for x in dados['eventos'] if x['evento']=='recebida']
    assert len(itens)==9 and len(set(itens))==9
    traces=sorted((ler(p) for p in logs.glob('trace32_*.json')),key=lambda t:t["turno"])
    assert len(traces)==9 and len(set(t['trace_id'] for t in traces))==9
    eventos=[]
    for i,(a,t,pedido) in enumerate(zip(r.ds,traces,itens),1):
        assert a["thread"]=="cooperacao_31I_"+nome and t["projeto"]=="M01-D02-"+versao
        assert a['id']==t['pedido']==pedido and a['turno']==t['turno']==i
        assert a['status']==t['estado'] and a['final']['resposta'] and not a['resiliencia_38']['timeouts']
        assert all(x['pedido']==pedido for x in dados['eventos'] if x['turno']==i)
        assert [m.tool_call_id for m in r.seq(i) if isinstance(m,cc.ToolMessage)]==a['leituras']
        eventos.extend(t['spans'])
    for s,h in r.db.execute('SELECT conteudo,digest FROM auditoria_21'):
        assert sha256(s.encode()).hexdigest()==h
    assert [a['turno'] for a in r.ds if a['status']=='retida']==([9] if versao=='v138' else [1,9])
    chamadas=[e for e in eventos if e['tipo']=='llm']
    delegacoes=sum(e['tipo']=='tool' and e['nome'].startswith('agenttool_') for e in eventos)
    medida=(len(eventos),len(chamadas),sum(e['tokens'] for e in chamadas),delegacoes)
    assert medida=={'v138':(405,36,107904,23),'v139':(447,47,159926,26)}[versao]
    r.out(versao,'· Nove perguntas e respostas. Operações, chamadas, tokens e delegações originais',medida)

def previa(app,i):
    estado=r.state(i)
    obj=sintetizar(app,i)
    msg=cc.AIMessage(content=obj.model_dump_json())
    aud=app.auditoria_do_turno_21(estado)
    aud["inicial"]=obj.model_dump()
    estado.update(candidata_21=msg,auditoria_21=aud)
    controle=app.conferir_resposta_21(estado)
    assert controle.goto=='entregar' and not controle.update['auditoria_21']['erros']
    estado.update(controle.update)
    registro=app.entregar_21(estado)['auditoria_21']
    assert registro['status']=='parcial' and nivel(estado['guarda_28'])[0]=='regulatorio'
    entrega=sv.Resposta.model_validate(registro['final'])
    assert entrega.resposta==obj.resposta and not any('correspondência do dispositivo' in x for x in entrega.limitacoes)
    evidencias_independentes(app,i,entrega)
    return entrega

def citacao(app):
    d=r.ds[8]
    original=sv.Resposta.model_validate(d['inicial'])
    v=previa(app,9)
    assert original.resposta==v.resposta and original.fontes==v.fontes and original.limitacoes==v.limitacoes
    cita=next(x for x in re.findall('«([^»]+)»',v.resposta) if x.startswith('Art. 48.'))
    assert len(cita)==355 and cita in r.resultado(9)['caso']['fontes']['F4']['texto']
    assert cita in reconstruir(app,9)['E4']['texto']
    assert any(x and isinstance(x,list) and len(x)>2 and v.resposta[:32] in x[2].get('content','') and
               'correspondência do dispositivo' in x[2]['content'] for x in r.dados('candidata_21'))
    for aviso in ('Falta prova do art. 48.','O texto do art. 48 não foi localizado.','A transcrição do art. 48 está incompleta.'):
        assert sv.lacunas_pedido_95(d['pergunta'],v.model_copy(update={'limitacoes':v.limitacoes+[aviso]}))
    for novo,seq in [(v.resposta.replace(cita,cita.replace('Art. 48.','Art. 58.')),r.seq(9)),
                     (v.resposta,[m for m in r.seq(9) if getattr(m,'name','')!='consulta_texto'])]:
        falso=v.model_copy(update={'resposta':novo})
        assert 'citacao_sem_apoio' in sv.avaliar(cc.AIMessage(content=falso.model_dump_json()),seq)['erros']
    r.out('T9 · 355 caracteres iguais em F4 e E4.',len(v.limitacoes),'ressalvas originais. Sem aviso indevido. Ausência e alteração detectadas.')

def patronal(app,versao):
    v=previa(app,1)
    caso=deepcopy(r.resultado(1)['caso'])
    orig=deepcopy(caso)
    f,b,d=cp.vincular(caso)
    assert caso==orig and f['leitura']==b['leitura'] and d['ano']=='2026'
    assert all(k in v.resposta for k in ('RPPS','Plano Previdenciário','Plano Financeiro','219/2008','art. 5','vigência','divergência'))
    assert all(v.resposta.count(x)==2 for x in ('22,00%','19,70%','2,30%'))
    assert not re.search('não localizada|legislação correspondente: não identificada',v.resposta,re.I)
    assert 'Art. 5º' in v.resposta and 'Art. 14.' not in v.resposta
    assert any('vigência' in x for x in v.limitacoes)
    if versao=='v138':
        assert v.resposta==r.ds[0]['final']['resposta']
    else:
        assert len(cp.documentos(caso))==2
        assert 'não localizada' in caso['base']['resposta']
        assert len(caso['fontes'])==14
        for recurso in (cp.CUSTEIO,cp.RECURSO):
            z=[e for e in caso['fontes'].values() if '/'+recurso+'?' in e['origem']]
            assert len(z)==3 and cp.conciliar_leituras(caso,z,recurso)==cp.conciliar_leituras(caso,z[::-1],recurso)
            for a,b in [('22,00%','23,00%'),('artigo 5.','artigo 6.'),('2026-08-05','2026-08-06'),('Plano Financeiro','Plano Previdenciário')]:
                outras=deepcopy(z)
                assert a in outras[-1]['texto']
                outras[-1]['texto']=outras[-1]['texto'].replace(a,b,1)
                assert not cp.conciliar_leituras(caso,outras,recurso),a
        assert caso==orig
    r.out('T1 · Regime, duas composições e artigo do cadastro com prova própria. Divergência e vigência permanecem sem conclusão.')

def releitura(banco,versao):
    nome='perguntas_'+versao+'_40_1'
    with tempfile.TemporaryDirectory() as tmp,patch.object(painel_bloco,'BASE',Path(tmp)/'v140'):
        dest=Path(tmp)/'conversas'/versao/'bloco_40'
        dest.mkdir(parents=True)
        shutil.copyfile(banco,dest/('cooperacao_31I_'+nome+'.sqlite'))
        with redirect_stdout(StringIO()):
            rotas=auditar_router(versao,nome,40)
        assert len(rotas)==9 and all(not item['divergencias'] for item in rotas)
        for escolha in [versao,'v140']:
            s=StringIO()
            with redirect_stdout(s):ret=ligacao_41.mostrar(escolha,nome,1)
            assert ret and len(ret)==2 and 'Saída e percurso iguais · sim' in s.getvalue()
            assert s.getvalue().count('6 etapas')==2 and all(t['alvo']['artigo']=='5' for t in ret.values())
            assert 'Bloco 40 · '+versao in s.getvalue()
            if escolha!=versao:assert 'foi ajustada' in s.getvalue()
        assert not ligacao_41.recuperar(versao,nome,98)
    r.out('41B e 41.2 · Mesmo artigo e seis etapas nas duas implementações. Turno inexistente recusado. Nove rotas conferidas.')

def executar(*args):
    if len(args)!=6:raise SystemExit(__doc__)
    caminhos=[Path(p).resolve(strict=True) for p in args]
    entradas=[f for p in caminhos for f in (list(p.glob('trace32_*.json')) if p.is_dir() else [p])]
    def resumo():return [sha256(f.read_bytes()).hexdigest() for f in entradas]
    inicio=resumo()
    try:
        for versao,(banco,logs,fila) in zip(('v138','v139'),(caminhos[:3],caminhos[3:])):
            r.abrir(banco)
            t=r.Abertura()
            try:
                lote(versao,logs,fila)
                releitura(banco,versao)
                t.setUp();app=t.m.criar(40)
                citacao(app)
                patronal(app,versao)
                r.out('T1 e T9 · Prévias parciais, risco regulatório mantido. Não houve novo parecer.')
            finally:
                r.db.close()
                t.doCleanups()
    finally:assert resumo()==inicio
    r.out('OK · Duas bases, duas filas e 18 rastros inalterados. Sem serviços externos.')

if __name__=="__main__":executar(*sys.argv[1:])
