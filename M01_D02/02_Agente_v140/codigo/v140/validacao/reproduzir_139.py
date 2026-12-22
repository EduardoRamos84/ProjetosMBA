"""Reprodução sem acesso aos provedores. Executar em M01_D02.
python -B -m v140.validacao.reproduzir_139 BANCO_137 LOGS_137 FILA_137 BANCO_138 LOGS_138 FILA_138
As cópias fechadas dos dois lotes são entradas de validação, nunca do agente.
"""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json, re, sys, shutil, tempfile
from unittest.mock import patch
from . import reproduzir_138 as antes
from .reproduzir_138 import r,sv,cc,sintetizar,evidencias_independentes,reconstruir
from .. import ligacao_41, painel_bloco
from ..fidelidade_37 import nivel

def ler(f):
    return json.loads(f.read_text(encoding='utf-8'))

def conferir_lote(traces,fila):
    fs=sorted((ler(f) for f in traces.glob('trace32_*.json')),key=lambda t:t['turno'])
    q=ler(fila)
    assert not q['pendentes'] and q['situacao']=='livre'
    ped=[x['pedido'] for x in q['eventos'] if x['evento']=='recebida']
    perguntas=(Path(__file__).resolve().parents[1]/'documentacao/Perguntas_40J_v140.txt').read_text().splitlines()
    assert len(ped)==len(fs)==len(r.ds)==len(perguntas)==9
    spans=[]
    for i,(d,f,p,q) in enumerate(zip(r.ds,fs,ped,perguntas),1):
        assert d['thread']=='cooperacao_31I_perguntas_v138_40_1' and f['projeto']=='M01-D02-v138'
        assert d['turno']==f['turno']==i and d['id']==p==f['pedido']
        assert d['pergunta'].strip()==q.strip() and d['final']['resposta'].strip()
        assert d['status']==f['estado']==('retida' if i==9 else 'parcial' if i in (1,5,7) else 'aprovada')
        assert d['fidelidade_37']['status']=={1:'PASS',9:'FAIL'}.get(i,'dispensada')
        assert not d['resiliencia_38']['timeouts']
        assert [m.tool_call_id for m in r.seq(i) if isinstance(m,cc.ToolMessage)]==d['leituras']
        spans.extend(f['spans'])
    llm=[x for x in spans if x['tipo']=='llm']
    deleg=[x for x in spans if x['tipo']=='tool' and x['nome'].startswith('agenttool_')]
    assert (len(spans),len(llm),sum(x['tokens'] for x in llm),len(deleg))==(405,36,107904,23)
    r.out('v138 · 9 perguntas, 9 respostas, fila fechada, 405 operações, 36 chamadas, 107904 tokens e 23 delegações.')

def previa(app,i):
    s=r.state(i)
    if i in (1,9):
        v=sintetizar(app,i)
        m=cc.AIMessage(content=v.model_dump_json())
    elif i==2:
        m=app.supervisionar_19(s,{}).update['messages'][-1]
    else:
        # T3 teve uma delegação ao cadastro. Reler o retorno real e validar a
        # resposta conservada, sem fingir uma nova chamada ao especialista.
        assert app.supervisionar_19(s,{}).goto=='equipe_cadastral'
        m=cc.AIMessage(content=sv.Resposta.model_validate(r.ds[i-1]['final']).model_dump_json())
    a=app.auditoria_do_turno_21(s)
    a['inicial']=sv.ler_resposta(m.text).model_dump()
    s.update(candidata_21=m,auditoria_21=a)
    controle=app.conferir_resposta_21(s)
    assert controle.goto=='entregar' and not controle.update['auditoria_21']['erros']
    s.update(controle.update)
    rec=app.entregar_21(s)['auditoria_21']
    risco=nivel(s['guarda_28'])[0]
    assert rec['status']==('parcial' if i in (9,1) else 'aprovada')
    assert risco==('regulatorio' if i in (9,1) else '')
    r.out('Prévia local',i,rec['status'],risco or 'rotina','· sem decisão externa')
    return sv.Resposta.model_validate(rec['final'])

def verificar_citacao(app):
    obj=previa(app,9)
    v=r.resultado(9)
    provas=reconstruir(app,9)
    cita=next(x for x in re.findall('«([^»]+)»',obj.resposta) if x.startswith('Art. 48.'))
    assert len(cita)==355 and cita in v['caso']['fontes']['F4']['texto']
    assert any(cita in e['texto'] and e['origem']==v['caso']['fontes']['F4']['origem'] for e in provas.values())
    evidencias_independentes(app,9,obj)
    # Conferir separadamente a proposta histórica antes do veto e a síntese nova.
    candidatos=[sv.Resposta.model_validate_json(x[2]['content']) for x in r.dados('candidata_21')
        if x and isinstance(x,list) and len(x)>2 and 'correspondência do dispositivo' in str(x[2].get('content',''))]
    antiga=next(x for x in candidatos if cita in x.resposta and any('correspondência do dispositivo' in s for s in x.limitacoes))
    assert obj.resposta==antiga.resposta and obj.fontes==antiga.fontes
    assert len(antiga.limitacoes)==10 and len(obj.limitacoes)==9
    assert obj.limitacoes==antiga.limitacoes[:-1] and 'correspondência do dispositivo' in antiga.limitacoes[-1]
    for item in obj.limitacoes:
        assert not sv.lacunas_pedido_95(r.seq(9)[0].text,obj.model_copy(update={'limitacoes':[item]}))
    for negativa in ['O texto do art. 48 não foi localizado.','Falta prova do art. 48.','A transcrição do art. 48 está incompleta.']:
        alterada=obj.model_copy(update={'limitacoes':obj.limitacoes+[negativa]})
        assert sv.lacunas_pedido_95(r.seq(9)[0].text,alterada)
    falsa=obj.model_copy(update={'resposta':obj.resposta.replace(cita,cita.replace('Art. 48.','Art. 58.'))})
    for texto,ms in [(falsa,r.seq(9)),(obj,[m for m in r.seq(9) if getattr(m,'name','')!='consulta_texto'])]:
        erros=sv.avaliar(cc.AIMessage(content=texto.model_dump_json()),ms)['erros']
        assert 'citacao_sem_apoio' in erros,erros
    r.out('T9 · Mesma resposta e fontes da proposta, 355 caracteres íntegros. Nove ressalvas preservadas. Citação ausente ou alterada detectada.')

def conferir_leitura(b137,b138):
    from contextlib import redirect_stdout
    from io import StringIO
    with tempfile.TemporaryDirectory() as tmp,patch.object(painel_bloco,'BASE',Path(tmp)/'v140'):
        for b,v,n in [(b137,'v137','perguntas_v137_40_2'),(b138,'v138','perguntas_v138_40_1')]:
            dest=Path(tmp)/'conversas'/v/'bloco_40'
            dest.mkdir(parents=True)
            shutil.copyfile(b,dest/('cooperacao_31I_'+n+'.sqlite'))
        for v,n in [('v137','perguntas_v137_40_2'),('v138','perguntas_v138_40_1'),('v137','perguntas_v138_40_1')]:
            s=StringIO()
            with redirect_stdout(s):
                res=ligacao_41.mostrar(v,n,1)
            assert res and len(res)==2 and 'Saída e percurso iguais · sim' in s.getvalue()
            assert all(x['alvo']['artigo']=='5' for x in res.values())
            if n=='perguntas_v138_40_1':assert 'Bloco 40 · v138' in s.getvalue()
        r.out('41.2 · Duas origens e seleção divergente conferidas. Saídas e percursos coincidentes.')

def executar(*args):
    if len(args)!=6:raise SystemExit(__doc__)
    a,b,c,d,e,f=[Path(j).resolve(strict=True) for j in args]
    arquivos=[a,c,d,f,*b.glob('trace32_*.json'),*e.glob('trace32_*.json')]
    def digests():return [sha256(i.read_bytes()).hexdigest() for i in arquivos]
    orig=digests()
    antes.executar(a,b,c)
    r.abrir(d)
    t=r.Abertura()
    try:
        conferir_lote(e,f)
        t.setUp()
        app=t.m.criar(40)
        verificar_citacao(app)
        for i in (2,1,3):
            obj=previa(app,i)
            assert obj.resposta==r.ds[i-1]['final']['resposta']
        antes.historico_publico(app)
        conferir_leitura(a,d)
    finally:
        r.db.close()
        t.doCleanups()
        assert digests()==orig
    r.out('OK · Duas bases, duas filas e 18 rastros inalterados. Sem novas chamadas a provedores nem parecer artificial.')

if __name__=='__main__':executar(*sys.argv[1:])
