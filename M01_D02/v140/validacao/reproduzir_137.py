"""Ensaios com cópias fechadas e confiáveis. Uso a partir do diretório de versões:
python -B -m v140.validacao.reproduzir_137 BANCO_1 PASTA_TRACE_1 BANCO_2 FILA_2
As simulações não emitem pareceres nem alteram os registros ou a fila.
"""
from pathlib import Path
from hashlib import sha256
from collections import deque
from copy import deepcopy
from unittest.mock import patch
import sys,json,sqlite3
from . import reproduzir_131 as r, reproduzir_134 as v134
from .reproduzir_136 import parcial,evidencias_independentes
from .. import conciliacao_131 as cc, supervisao as sv
from ..criterios_127 import cobertura_draa
from ..retomada_137 import recuperar_plano


def historico(logs):
    traces=sorted((json.loads(p.read_text()) for p in logs.glob("trace32_*.json")),key=lambda x:x["turno"])
    ref=Path(__file__).resolve().parents[1]/"documentacao/Perguntas_40J_v140.txt"
    perguntas=ref.read_text().strip().splitlines()
    assert len(traces)==len(perguntas)==len(r.ds)==9
    tokens=llm=delegacoes=0
    for i,(d,t,pergunta) in enumerate(zip(r.ds,traces,perguntas),1):
        assert d["thread"]=="cooperacao_31I_perguntas_v136_40_1" and t["projeto"]=="M01-D02-v136"
        assert d["turno"]==i==t["turno"] and t["pedido"]==d["id"]
        assert d["pergunta"].strip()==pergunta.strip() and d["final"]["resposta"].strip()
        assert d["status"]==("parcial" if i in (1,5,7) else "retida" if i in (2,9) else "aprovada")
        assert d["fidelidade_37"]["status"]=={1:"PASS",2:"retida",9:"FAIL"}.get(i,"dispensada")
        assert len(r.seq(i))>=1+len(d["leituras"])
        for sp in t['spans']:
            if sp['tipo']=='llm':
                tokens+=sp['tokens']
                llm+=1
            if sp['tipo']=='tool' and sp['nome'].startswith('agenttool_'):delegacoes+=1
    assert (tokens,llm,delegacoes)==(148112,49,27)
    r.out("Nove entradas e retornos vinculados a nove rastros. Histórico da v136",tokens,llm,delegacoes)


def prioridades(app):
    obj=v134.sintetizar(app,9)
    assert all(k in obj.resposta for k in ("0,50%","art. 48","proventos e pensões","exercício financeiro anterior"))
    assert any("cálculo" in x for x in obj.limitacoes) and any("vigência" in x for x in obj.limitacoes)
    assert not any("correspondência do dispositivo" in x for x in obj.limitacoes)
    evidencias_independentes(app,9,obj)
    r.out("T9 · Citação preservada. Cálculo e vigência em aberto. Sem novo parecer.")
    s=r.state(2)
    assert cc.direta(s)
    z=app.supervisionar_19(s,{}).update['messages'][-1]
    v=sv.ler_resposta(z.text)
    assert v.resposta.count("0,50%")==2 and len(v.fontes)==2 and not z.tool_calls
    assert "12:52:48" in v.resposta and "09:52:48" in v.resposta and any("horários" in x for x in v.limitacoes)
    controle=sv.avaliar(z,r.seq(2))
    assert not controle["erros"] and cobertura_draa(r.seq(2),v,controle)
    s["messages"][-1].artifact["chamada_api_combinada"]="incompatível"
    assert not cc.direta(s)
    r.out("T2 · Dois planos, duas fontes, horários distintos. Vínculo quebrado recusado.")
    for j in (5,len(r.seq(1))):
        s=parcial(j)
        m=app.preparar_consulta_48(s,{})['pedido_48']
        assert len(m.tool_calls)==1
        c=m.tool_calls[0]
        assert c['name']==cc.LEI and c['args']['norma'].lower()=="lei complementar 219/2008"
        assert c["args"]["expressao"]=="Art. 5" and c["args"]["ler_norma"]
        st=deepcopy(s)
        st["guarda_28"]["recortes_35"][-1]["filter_period"]="2000"
        assert cc.apoio_web(st) is None
        falha=cc.ToolMessage(name=cc.LEI,content="sem trecho",tool_call_id=c["id"])
        s["messages"].extend([m,falha])
        s.update(pedido_48=m,retornos_48={c["id"]:falha})
        proximo=app.preparar_consulta_48(s,{})['pedido_48']
        assert proximo.tool_calls and proximo.tool_calls[0]["name"]=="consultar_fonte_oficial_web"
    r.out("T1 · PDF direcionado em dois pontos e Web após retorno vazio simulado. Escopo divergente recusado.")


def interrompido(app,banco,fila):
    r.db=sqlite3.connect(banco.as_uri()+"?mode=ro&immutable=1",uri=True)
    ds=[json.loads(x[0]) for x in r.db.execute("select conteudo from auditoria_21 order by rowid")]
    assert len(ds)==17 and all(d["thread"]=="cooperacao_31I_perguntas_v136_40_2" for d in ds)
    q=json.loads(fila.read_text())["pendentes"]
    assert [x["turno"] for x in q]==list(range(18,41))
    def ultimo(ch):return deque(r.dados(ch),maxlen=1)[0]
    assert "tool_calls" in str(ultimo("__error__"))
    def msg(x):return dict(AIMessage=r.AIMessage,HumanMessage=r.HumanMessage,ToolMessage=r.ToolMessage)[x[1]](**x[2])
    h,_,t=deque(r.dados("messages"),maxlen=3)
    s={k:ultimo(k) for k in ("entrada_48","triagem","guarda_28","correcao_21","resultado_19","evento_48",
        "revisores_48","entregas_48","tarefa_22","selecionada_48","repasse_48","auditoria_21")}
    s.update(messages=[msg(x) for x in h+t],pedido_48=msg(ultimo('pedido_48')),
             retornos_48={k:msg(v) for k,v in ultimo('retornos_48').items()})
    atual=app.turno(s['messages'])
    assert atual[0].text==q[0]['texto'] and atual[-2].response_metadata.get('complemento_35')
    plano=recuperar_plano(atual)
    assert plano and plano["pergunta"]==atual[0].text
    with patch.dict(app.pesquisar_geral_62.__globals__,conferir_geral_62=lambda *_:(None,[],[],["simulação sem prova"])):
        comando=app.supervisionar_21(deepcopy(s),{})
        assert comando.goto=="cooperar" and isinstance(comando.update["pedido_48"],r.AIMessage)
    with patch.dict(app.tentar_pesquisa_62.__globals__,pesquisar_geral_62=lambda *_:None):
        parcial=app.tentar_pesquisa_62(atual,[],{})
        assert isinstance(parcial,r.AIMessage) and not parcial.tool_calls and sv.ler_resposta(parcial.text).limitacoes
    r.out("T18 · O Supervisor avançou para cooperar com verificação simulada. Nenhum novo atendimento.")


def executar(*args):
    banco,logs,extra,fila=[Path(p).resolve(strict=True) for p in args]
    def assinaturas():return [sha256(p.read_bytes()).hexdigest() for p in (banco,extra,fila)]
    antes=assinaturas()
    r.abrir(banco)
    t=r.Abertura()
    try:
        historico(logs)
        t.setUp()
        app=t.m.criar(40)
        prioridades(app)
        r.db.close()
        interrompido(app,extra,fila)
    finally:
        r.db.close()
        t.doCleanups()
        assert antes==assinaturas()
    r.out("OK · cópias inalteradas")

if __name__=="__main__":executar(*sys.argv[1:])
