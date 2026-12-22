"""Reprodução offline das nove perguntas. Uso no diretório que contém a v140.
python -B -m v140.validacao.reproduzir_138 BASE_SQLITE PASTA_DOS_NOVE_TRACE32 FILA_JSON
Usar cópias fechadas e confiáveis. O teste não consulta modelos nem cria pareceres.
"""
import json
import re
import sys
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from . import reproduzir_131 as r
from .reproduzir_134 import sintetizar
from .reproduzir_136 import parcial, evidencias_independentes
from .. import conciliacao_131 as cc, supervisao as sv, composicao_135 as cp, provas_138 as provas
from ..criterios_127 import cobertura_draa
from ..fidelidade_37 import consultar_fontes


def historico(pasta, fila):
    perguntas=(Path(__file__).resolve().parents[1]/"documentacao/Perguntas_40J_v140.txt").read_text().splitlines()
    traces=sorted((json.loads(p.read_bytes()) for p in pasta.glob('trace32_*.json')),key=lambda x:x['turno'])
    lotes=json.loads(fila.read_bytes())
    assert not lotes['pendentes']
    pedidos=[e['pedido'] for e in lotes['eventos'] if e['evento']=='recebida']
    assert len(traces)==len(r.ds)==len(pedidos)==len(perguntas)==9
    spans=[]
    for i,(d,t,q,id_) in enumerate(zip(r.ds,traces,perguntas,pedidos),1):
        assert d['thread']=='cooperacao_31I_perguntas_v137_40_2' and t['projeto']=='M01-D02-v137'
        assert d['turno']==t['turno']==i and t['pedido']==d['id']==id_
        assert d['pergunta'].strip()==q.strip() and d['final']['resposta'].strip()
        assert d['status']==('retida' if i in (9,2,1,3) else 'parcial' if i in (5,7) else 'aprovada')
        assert d['fidelidade_37']['status']=={1:'FAIL',2:'retida',3:'retida',9:'FAIL'}.get(i,'dispensada')
        assert not d['resiliencia_38']['timeouts']
        assert [m.tool_call_id for m in r.seq(i) if isinstance(m,cc.ToolMessage)]==d['leituras']
        spans.extend(t['spans'])
    uso=[s['tokens'] for s in spans if s['tipo']=='llm']
    delegacoes=[s for s in spans if s['tipo']=='tool' and s['nome'].startswith('agenttool_')]
    assert (len(spans),len(uso),sum(uso),len(delegacoes))==(440,50,139999,28)
    r.out("v137 · 9 perguntas, 9 respostas, fila fechada, 440 operações, 50 chamadas, 139999 tokens e 28 delegações.")


def reconstruir(app,i):
    s=r.state(i)
    pedido=r.ds[i-1]["id"]
    s["guarda_28"]=[g for g in r.dados("guarda_28") if isinstance(g,dict)
                    and g.get("pedido")==pedido and g.get("recortes_35")][-1]
    return consultar_fontes(vars(app),s,dict(pedido=pedido))


def comparar(app):
    v=sintetizar(app,9)
    artigo=next(x for x in re.findall("«([^»]+)»",v.resposta) if x.startswith("Art. 48."))
    assert len(artigo)==355 and any(artigo in f['texto'] for f in reconstruir(app,9).values())
    assert all(x in v.resposta for x in ("0,50%","proventos e pensões","exercício financeiro anterior","proporcional"))
    assert len(v.limitacoes)>=8 and all(any(x in l for l in v.limitacoes) for x in ('vigência','base efetivamente','período'))
    assert not any("correspondência do dispositivo" in l for l in v.limitacoes)
    for l in ('O texto do art. 48 não foi localizado.', 'Falta prova do art. 48.'):
        alterada=v.model_copy(update=dict(limitacoes=[*v.limitacoes,l]))
        assert sv.lacunas_pedido_95(r.seq(9)[0].text,alterada)
    evidencias_independentes(app,9,v)
    r.out("T9 · 355 caracteres literais preservados. Incerteza sobre o texto continua detectável.")


def extrato(app):
    for n in (3,7):
        s=deepcopy(r.state(2))
        ms=s['messages']=s['messages'][:n]
        s.update(pedido_48=ms[-2],retornos_48={ms[-1].tool_call_id:ms[-1]})
        msg=app.supervisionar_19(s,{}).update['messages'][-1]
        v=sv.ler_resposta(msg.text)
        assert not msg.tool_calls and msg.response_metadata.get("extrato_131")==[m.tool_call_id for m in ms if isinstance(m,cc.ToolMessage)]
        assert v.resposta.count("0,50%")==2 and all("Plano "+p in v.resposta for p in cc.PLANOS)
        assert provas.CACHE in v.resposta and len(v.fontes)==(1 if n==3 else 2)
        c=sv.avaliar(msg,ms)
        assert not c["erros"] and cobertura_draa(ms,v,c)
        assert not cobertura_draa(ms,v,dict(c,erros=['contradição']))
        if n==7:
            assert all(x in v.resposta for x in ('12:52:48','09:52:48'))
            assert any("horários" in l for l in v.limitacoes)
    for nome in ('vinculo','ente','ano','parcial','taxa','exercicio','ordem','chamada','origem'):
        s=deepcopy(r.state(2))
        ms=s["messages"]
        assert cc.direta(s),nome
        m=ms[-1]
        if nome=='vinculo':m.artifact['chamada_api_combinada']='errado'
        if nome=='ente':m.artifact['ente']['cnpj']='0'*14
        if nome=='ano':m.artifact['exercicio']=2024
        if nome=='parcial':ms[2].artifact['recorte_parcial']=True
        if nome=='taxa':
            m.content=m.text.replace('0,50%','0,80%')
            for t in m.artifact['quadro_csv']['planos'].values():t[cc.TAXA]=['0.80']
        if nome=='exercicio':ms[4].artifact['proxima_csv']['exercicio']=2024
        if nome=='ordem':ms[1:]=ms[3:]+ms[1:3]
        if nome=='chamada':ms[2].tool_call_id='errada'
        if nome=='origem':ms[2].artifact['data_sucesso_draa']=''
        assert not cc.direta(s),nome
    r.out("T2 · Cache isolado e percurso completo conferidos. Nove alterações incompatíveis recusadas.")


def composto(app):
    c=r.resultado(1)["caso"]
    v=sintetizar(app,1)
    assert all(v.resposta.count(x)==2 for x in ('22,00%','19,70%','2,30%'))
    assert c["ente"] in v.resposta and 'RPPS desde' in v.resposta
    assert not any(provas.pendencia_cadastral(l,"2026") for l in [*v.resposta.splitlines(),*v.limitacoes])
    assert any('vigência' in l for l in v.limitacoes) and any('divergência' in l for l in v.limitacoes)
    assert all(f.startswith('API CADPREV') for f in v.fontes)
    evidencias_independentes(app,1,v)
    pr=reconstruir(app,1)
    usados={k for k,f in pr.items() if f['origem'] in v.fontes}
    t=next(f['texto'] for f in pr.values() if cp.CUSTEIO in f['origem'])
    trecho=t.partition('Base de cálculo do ente')[0].strip()
    # Simular a montagem posterior à correção. Não simular um PASS.
    obj=v.model_copy(update=dict(resposta=v.resposta+"\n«"+trecho+"»",limitacoes=[*c['base']['limitacoes'],'Verificar a vigência.']))
    assert provas.revisar_omissoes(obj,pr,usados,c['pergunta']).limitacoes==['Verificar a vigência.']
    assert provas.revisar_omissoes(obj,pr,set(),c['pergunta'])==obj
    sem_total={k for k in usados if cp.CUSTEIO not in pr[k]['origem']}
    assert any("patronal" in l for l in provas.revisar_omissoes(obj,pr,sem_total,c["pergunta"]).limitacoes)
    for j in (5,len(r.seq(1))):
        s=parcial(j)
        msg=app.preparar_consulta_48(s,{})['pedido_48']
        chamada,=msg.tool_calls
        assert chamada['name']==cc.LEI and chamada['args']['ler_norma']
        assert chamada['args']['norma']=='Lei Complementar 219/2008' and chamada['args']['expressao']=='Art. 5'
        for chave,valor in [('filter_period','2000'),('filter_entity','Outro'),('filter_topic','outro objeto')]:
            diferente=deepcopy(s)
            diferente['guarda_28']['recortes_35'][-1][chave]=valor
            assert cc.apoio_web(diferente) is None
        falha=cc.ToolMessage(name=cc.LEI,content='sem trecho',tool_call_id=chamada['id'])
        s['messages'].extend([msg,falha])
        s.update(pedido_48=msg,retornos_48={falha.tool_call_id:falha})
        seguinte=app.preparar_consulta_48(s,{})['pedido_48']
        assert seguinte.tool_calls[0]['name']==cc.WEB
    r.out("T1 · Dois planos e regime conferidos. Vigência e divergência pendentes. PDF e Web apenas propostos.")


def regime(app):
    s=r.state(3)
    m=app.supervisionar_19(s,{}).update['messages'][-1]
    obj=sv.ler_resposta(m.text)
    assert len(obj.fontes)==1 and provas.REGIME in obj.fontes[0] and not m.tool_calls
    assert 'RPPS desde' in obj.resposta and not sv.avaliar(m,s['messages'])['erros']
    caso=app.caso_do_turno_19(s,dict(pedido_48=m,entrada_48=r.ds[2]["id"]))
    fs=list(caso['fontes'].values())
    assert len(fs)==3
    assert [f['origem'] for f in fs if f['texto'].startswith('O regime de ')]==obj.fontes
    assert all("Código IBGE" in f["texto"] for f in fs if f["origem"] not in obj.fontes)
    for k in ('cnpj','fonte','erro','data','negada','corte','comando'):
        z=deepcopy(s)
        x=z['messages'][-1]
        if k=='cnpj':x.artifact['ente']['cnpj']='1'*14
        if k=='fonte':x.artifact['fontes']=[u for u in x.artifact['fontes'] if provas.REGIME not in u]
        if k=='erro':x.status='error'
        if k=='data':z['messages'][-2].tool_calls[0]['args']['data_referencia']='2025-01-01'
        if k=='negada':z['guarda_28']['bloqueio']=True
        if k=='corte':x.artifact['recorte_parcial']=True
        if k=='comando':x.tool_call_id='errado'
        assert not cc.direta(z),k
    r.out("T3 · Identificação e regime separados. Sete alterações incompatíveis recusadas.")


def classificacao_local(app):
    """Testar a conferência e a seleção de risco sem acionar um modelo."""
    from ..fidelidade_37 import nivel
    for i in (9,2,1,3):
        s=r.state(i)
        if i in (1,9):m=cc.AIMessage(content=sintetizar(app,i).model_dump_json())
        else:m=app.supervisionar_19(s,{}).update["messages"][-1]
        a=app.auditoria_do_turno_21(s)
        a["inicial"]=sv.ler_resposta(m.text).model_dump()
        s.update(candidata_21=m,auditoria_21=a)
        controle=app.conferir_resposta_21(s)
        assert controle.goto=="entregar" and not controle.update["auditoria_21"]["erros"]
        s.update(controle.update)
        previa=app.entregar_21(s)["auditoria_21"]
        risco=nivel(s["guarda_28"])[0]
        assert previa["status"]==("parcial" if i in (1,9) else "aprovada")
        assert risco==("regulatorio" if i in (1,9) else "")
        r.out("Prévia local",i,previa["status"],risco or "rotina","· sem decisão externa")


def historico_publico(app):
    """Reconstituir o contexto. O turno 7 reutiliza a leitura do cadastro efetuada no 6."""
    anterior=[]
    for i,d in enumerate(r.ds,1):
        ms=anterior+r.seq(i)
        obj=sv.Resposta.model_validate(d["final"])
        msg=cc.AIMessage(content=obj.model_dump_json())
        if i in (4,5,6,7,8):
            ajustada,_=app.ajustar_proposta_95(msg,ms)
            assert sv.ler_resposta(ajustada.text)==obj
            assert not sv.avaliar(ajustada,ms)["erros"]
            if i==7:assert "fonte_nao_lida" in sv.avaliar(ajustada,r.seq(i))["erros"]
        anterior=ms+[msg]
    r.out("T4 a T8 · As cinco respostas anteriores passaram sem alteração com o contexto da conversa.")


def executar(banco,pasta,fila):
    b,p,q=[Path(a).resolve(strict=True) for a in (banco,pasta,fila)]
    def resumo():
        return {f.name:sha256(f.read_bytes()).hexdigest() for f in [b,q,*sorted(p.glob('trace32_*.json'))]}
    antes=resumo()
    r.abrir(b)
    t=r.Abertura()
    try:
        historico(p,q)
        t.setUp()
        app=t.m.criar(40)
        for funcao in (comparar,extrato,composto,regime,classificacao_local,historico_publico):funcao(app)
    finally:
        r.db.close()
        t.doCleanups()
        assert antes==resumo()
    r.out('OK · Cópias de entrada inalteradas. Nenhuma chamada externa ou votação nova.')


if __name__=="__main__":
    executar(*sys.argv[1:])
