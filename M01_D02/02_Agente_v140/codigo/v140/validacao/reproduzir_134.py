"""Reproduzir localmente trechos dos nove turnos. Usar cópia fechada e confiável.
python -B -m v140.validacao.reproduzir_134 CAMINHO_SQLITE PASTA_TRACE32
Não executa pesquisa externa, modelo nem auditor. Não imprime identificadores de usuários.
"""
from . import reproduzir_131 as r
from .. import conciliacao_131 as cc,evidencias_134 as ev,supervisao as sv,deliberacao_36 as delib
from ..ligacao_41 import contrato
from ..padroes_41 import comparar
from ..validacao import exportar_32 as exp
from langchain_core.messages import AIMessage,ToolMessage
from pathlib import Path
from copy import deepcopy
from collections import Counter
import hashlib,json,sys

def sintetizar(app,n):
    v=deepcopy(r.resultado(n))
    v.update(app.comparar_fatos_19(v))
    assert not v["conflitos"] and not v.get("revisao")
    resp=app.sintetizar_19(v)["resposta"]
    obj=sv.Resposta.model_validate(resp)
    erros=sv.avaliar(AIMessage(content=obj.model_dump_json()),r.seq(n))["erros"]
    assert not erros and not cc.contradicao(resp),erros
    assert not sv.lacunas_pedido_95(v["caso"]["pergunta"],obj)
    return obj

def executar(file,logs):
    p=Path(file).resolve(strict=True)
    inicio=hashlib.sha256(p.read_bytes()).digest()
    r.abrir(p)
    t=r.Abertura()
    try:
        t.setUp()
        app=t.m.criar(40)
        perguntas=(Path(__file__).resolve().parents[1]/"documentacao/Perguntas_40J_v140.txt").read_text().splitlines()
        traces=[json.loads(f.read_text()) for f in Path(logs).glob("trace32_*.json")]
        assert len(traces)==len(perguntas)==9
        nomes=Counter()
        tokens=0
        for i,(d,tr) in enumerate(zip(r.ds,sorted(traces,key=lambda z:z["turno"])),1):
            assert d["id"]==tr["pedido"] and tr["turno"]==i and tr["projeto"]=="M01-D02-v133"
            assert d["pergunta"].strip()==perguntas[i-1].strip() and d["final"]["resposta"].strip()
            assert d["fidelidade_37"]["status"]=={1:"retida",9:"FAIL"}.get(i,"dispensada")
            assert (d["status"]=="retida")== (i in (1,9))
            assert len(r.seq(i))>=len(d["leituras"])+1
            nomes.update(x["nome"] for x in exp.locais(tr) if x["tipo"]=="tool" and x["nome"] in exp.FERRAMENTAS_40)
            tokens+=sum(s["tokens"] for s in tr["spans"] if s["tipo"]=="llm")
            r.out("Histórico v133",i,d["status"],d["fidelidade_37"]["status"],len(d["leituras"]),"leituras")
        assert tokens==115768 and sorted(nomes.values())==[3,8,12]
        r.out("Rastros históricos",len(traces),tokens,dict(nomes))
        st=r.state(1)
        msg=app.preparar_consulta_48(st,{})["pedido_48"]
        ch=msg.tool_calls[0]
        assert ch["name"]==cc.LEI and ch["args"]["expressao"]=="Art. 5" and "219/2008" in ch["args"]["norma"]
        r.out("T1 · proposta para PDF",ch["args"]["norma"],ch["args"]["expressao"])
        # Apenas o insucesso do PDF é simulado neste passo.
        falta=ToolMessage(name=cc.LEI,content="Sem trecho",tool_call_id=ch["id"],artifact={"sem_evidencia":True})
        copia=deepcopy(st)
        copia["messages"].extend([msg,falta])
        web=cc.apoio_web(copia).tool_calls[0]
        assert web["name"]==cc.WEB and web["args"]["artigo"]=="5" and "219/2008" in web["args"]["assunto"]
        r.out("T1 · sem trecho simulado, proposta web com mesmo artigo")
        for k,x in (("filter_period","1998"),("filter_group","servidores"),("filter_law","Lei 2"),("filter_sources","PDF"),("filter_topic","pensão"),("filter_entity","Outro")):
            s=deepcopy(st)
            s["guarda_28"]["recortes_35"][-1][k]=x
            assert not cc.apoio_web(s),k
        v=r.resultado(1)
        f=cc.prova_cadastral(v["caso"],"DRAA_BASE_CALCULO_ENTE")
        entrada=contrato(f["texto"],f["origem"])
        for dado,ok in ((entrada,True),({**entrada,"cnpj":""},False),({**entrada,"ano":"1900"},False),
            ({**entrada,"extrato":entrada["extrato"].replace("artigo 5","artigo 3",1)},False)):
            a,b=comparar(dado).values()
            assert a==b and bool(a["alvo"])==ok
            if ok:assert a["alvo"]["artigo"]=="5" and len(a["rota"])==6
        obj=sintetizar(app,1)
        assert obj.regime=="RPPS" and "13/10/1967" in obj.resposta and obj.limitacoes
        for plano in ("Previdenciário","Financeiro"):
            l=next(l for l in obj.resposta.splitlines() if "Plano "+plano in l)
            assert all(v in l for v in ("22,00%","19,70%","2,30%"))
        assert not any("mais de um valor" in l for l in obj.limitacoes)
        r.out("T1 · regime, dois planos e composição. Lacunas jurídicas conservadas. Sem veto local de contradição.")
        s=r.state(2)
        s["messages"]=s["messages"][:1]
        for extra in (" Compare com o CSV."," Confira a lei."," Sem API."," E em outro município?"," E 2025?"):
            c=deepcopy(s)
            c["messages"][0].content+=extra
            assert not ev.primeiro_cadastro(c)
        s.update(pedido_48=None,retornos_48={})
        proposta=app.preparar_consulta_48(s,{})["pedido_48"]
        assert len(proposta.tool_calls)==1 and proposta.tool_calls[0]["args"]["fonte_draa"]=="automatica"
        # O log histórico é de uma comparação. Simular só o modo de coleta, mantendo os valores do retorno.
        retorno=deepcopy(r.seq(2)[2])
        retorno.tool_call_id=proposta.tool_calls[0]["id"]
        retorno.artifact.update(fonte_draa="automatica",proxima_csv=None)
        s["messages"].extend([proposta,retorno])
        resp=json.loads(cc.direta(s).text)
        assert resp["resposta"].count("0,50%")==2 and len(resp["fontes"])==1 and "CSV" not in resp["resposta"]
        assert len(json.loads(cc.direta(r.state(2)).text)["fontes"])==2
        r.out("T2 · modo automático simulado com o retorno real, duas taxas e uma fonte. Comparação histórica preservada.")
        assert r.seq(4)[2].artifact.get("titular_distrital") and r.ds[3]["final"]["fontes"]
        assert r.seq(7)[1].tool_calls[0]["args"]["expressao"]=="Art. 73" and r.ds[6]["final"]["limitacoes"]
        r.out("T4 e T7 · fonte da autoridade, dispositivo e ressalva verificados nos registros históricos")
        v=r.resultado(9)
        caso=v["caso"]
        js=[j for lote in r.dados("juizos_36") if lote for j in lote if j["tarefa"]==caso["task_id"]]
        assert len(js)==3 and all(j["juizo"]["posicao"]=="contesta" for j in js)
        pareceres={e["sender"]:e["payload"] for e in v["episodic_memory"]}
        rel=delib.avaliar(caso,pareceres,js,[],lambda *a,**k:(_ for _ in ()).throw(AssertionError("Debate indevido")))
        assert not rel["debates"] and not rel["divergencia_material"]
        obj=sintetizar(app,9)
        assert all(x in obj.resposta for x in ("0,50%","Financeiro","Previdenciário","48","anterior","Remunerações","vigência"))
        assert any("qualifica a base" in l for l in obj.limitacoes)
        assert not any("percentual declarado se refere" in l for l in obj.limitacoes)
        assert any("vigência" in l for l in obj.limitacoes)
        r.out("T9 · três posições compatíveis. Sem debate. Base, período, proporcionalidade e vigência separados.")
        t.m.encerrar(t.ns)
    finally:
        t.doCleanups()
        r.db.close()
    assert hashlib.sha256(p.read_bytes()).digest()==inicio
    r.out("SQLite íntegro. Nenhum novo parecer de auditor ou chamada a provedor.")
if __name__=="__main__":executar(*sys.argv[1:])
