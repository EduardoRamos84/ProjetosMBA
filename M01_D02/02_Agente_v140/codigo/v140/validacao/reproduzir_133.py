"""Releitura opcional. python -B -m v140.validacao.reproduzir_133 CAMINHO_SQLITE [PASTA_TRACE32].
Sem provedores. Exige a cópia fechada da conversa da v132. Não imprime seu conteúdo.
"""
from . import reproduzir_131 as r
from .. import deliberacao_36 as delib,coerencia_133 as coer,conciliacao_131 as conc
from ..padroes_41 import comparar
from ..ligacao_41 import contrato
from . import exportar_32 as exp
from pathlib import Path
from copy import deepcopy
import sys,hashlib,json

def executar(file,logs=None):
    p=Path(file).resolve(strict=True)
    inicio=hashlib.sha256(p.read_bytes()).digest()
    r.abrir(p)
    t=r.Abertura()
    try:
        t.setUp()
        a=t.m.criar(40)
        perguntas=(Path(__file__).resolve().parents[1]/"documentacao/Perguntas_40J_v140.txt").read_text().splitlines()
        for i,doc in enumerate(r.ds,1):
            assert doc["pergunta"].strip()==perguntas[i-1].strip() and doc["final"]["resposta"].strip()
            assert doc["fidelidade_37"]["status"]=={1:"PASS",9:"FAIL"}.get(i,"dispensada")
            assert (doc["status"]=="retida")== (i==9)
            assert len(r.seq(i))>=len(doc["leituras"])+1
            r.out("v132",i,doc["status"],doc["fidelidade_37"]["status"],len(doc["leituras"]),"leituras")
        st=r.state(1)
        for fim in (5,7):
            st["messages"]=r.seq(1)[:fim]
            novo=conc.apoio_web(st)
            assert novo, fim
            ch=novo.tool_calls[0]
            r.out("T1 ·",ch["name"],ch["args"])
            assert ch["name"]==(conc.LEI if fim==5 else conc.WEB)
            assert "219/2008" in str(ch["args"]) and "5" in str(ch["args"])
        m=r.seq(1)[3];x=json.loads(m.content)
        d=contrato(x["resposta"],x["fontes"][-1])
        for entrada,n in [(d,6),({**d,"cnpj":""},3),({**d,"ano":"1900"},3),
                   ({**d,"extrato":d["extrato"].replace("artigo 5","artigo 6",1)},5)]:
            resultados=list(comparar(entrada).values())
            assert resultados[0]==resultados[1] and len(resultados[0]["rota"])==n
            r.out("41 · equivalência",n,"etapas",resultados[0]["decisao"])
        z=r.resultado(1)
        obj=conc.RespostaPrevidenciaria.model_validate(z["resposta"])
        curto=coer.resumir(z["caso"],obj)
        r.out("T1 · ressalvas",len(obj.limitacoes),len(curto.limitacoes))
        assert len(curto.limitacoes)<len(obj.limitacoes) and curto.fontes==obj.fontes
        taxa=json.loads(conc.direta(r.state(2)).text)
        assert taxa["resposta"].count("0,50%")==2 and taxa["fontes"]
        assert r.seq(7)[1].tool_calls[0]["args"]["expressao"]=="Art. 73"
        assert not r.seq(4)[2].artifact.get("titular_distrital")
        r.out("T2 · dois planos preservados. T4 · falha real sem nome. T7 · artigo no pedido histórico.")
        z=r.resultado(9);caso=z["caso"]
        v=deepcopy(z)
        julgamentos=[e for grupo in r.dados("juizos_36") if grupo for e in grupo if e["tarefa"]==caso["task_id"]]
        assert len(julgamentos)==3
        pareceres={e["sender"]:e["payload"] for e in v["episodic_memory"]}
        rel=delib.avaliar(caso,pareceres,julgamentos,[],lambda *a,**k:(_ for _ in ()).throw(AssertionError("Debate indevido")))
        r.out("T9",rel["rotulos_incoerentes"],rel["decisao"],len(rel["debates"]))
        assert len(rel["rotulos_incoerentes"])==2 and not rel["divergencia_material"] and not rel["debates"]
        v.update(a.comparar_fatos_19(v))
        for decisao in (rel,dict(rel,decisao="ressalva",posicoes=z["consenso_36"]["posicoes"],motivo="Teste de interpretação pendente.")):
            v["consenso_36"]=decisao
            resposta=a.sintetizar_19(v)["resposta"]
            y=resposta["resposta"]
            r.out("T9 · síntese",decisao["decisao"],len(y),len(resposta["fontes"]))
            assert all(s in y for s in ("0,50%","Financeiro","Previdenciário","48","anterior","Remunerações","vigência")),y[:1400]
            assert any("DRAA_BASE_CALCULO_ENTE" in f for f in resposta["fontes"])
        opostos=deepcopy(julgamentos)
        for j in opostos:
            if j["juizo"]["posicao"]=="sustenta":
                j["juizo"]["motivo"]="Os percentuais bastam para demonstrar o limite porque considero idênticas as bases."
        assert delib.selecionar(caso,pareceres,opostos)[1]
        r.out("T9 · divergência de interpretação construída para controle continua elegível.")
        if logs:
            spans=[]
            for f in Path(logs).glob("trace32_*.json"):
                d=json.loads(f.read_text())
                itens=exp.locais(d)
                spans.extend(x for x in itens if x["tipo"]=="tool" and x["nome"] in exp.FERRAMENTAS_40)
            r.out("Exportação local · delegações",len(spans))
            assert len(spans)==22
        t.m.encerrar(t.ns)
    finally:
        t.doCleanups()
        r.db.close()
    assert hashlib.sha256(p.read_bytes()).digest()==inicio
    r.out("SQLite preservado · sem novo parecer nem chamada a provedor.")
if __name__=="__main__":executar(*sys.argv[1:])
