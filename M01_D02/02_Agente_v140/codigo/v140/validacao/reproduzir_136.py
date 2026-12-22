"""Releitura isolada das conversas já encerradas. Banco e rastros não são distribuídos.
python -B -m v140.validacao.reproduzir_136 BASE_V135 LOGS_V135 BASE_V134 LOGS_V134
Use cópias locais confiáveis, uma pasta de nove trace32 por rodada. Não há envio a modelos.
"""
from copy import deepcopy
from pathlib import Path
from hashlib import sha256
import sys,json,re
from . import reproduzir_131 as r, reproduzir_134 as v134, reproduzir_135 as v135
from .. import criterios_136 as ev, conciliacao_131 as cc, composicao_135 as cp, supervisao as sv
from ..deliberacao_36 import avaliar


def conferir(n,pasta):
    registros=sorted((json.loads(p.read_text()) for p in Path(pasta).glob('trace32_*.json')),key=lambda x:x["turno"])
    assert len(registros)==len(r.ds)==9
    perguntas=(Path(__file__).resolve().parents[1]/'documentacao/Perguntas_40J_v140.txt').read_text().strip().splitlines()
    assert len(perguntas)==9
    tokens=modelos=delegados=0
    for i,(tr,d,q) in enumerate(zip(registros,r.ds,perguntas),1):
        assert tr["projeto"]==f"M01-D02-v{n}" and d["thread"]==f"cooperacao_31I_perguntas_v{n}_40_1"
        assert i==d["turno"]==tr["turno"] and d["id"]==tr["pedido"]
        assert q.strip()==d["pergunta"].strip() and d["final"]["resposta"].strip()
        assert d["status"]==("retida" if i in (1,9) else "parcial" if i in (5,7) else "aprovada")
        assert d["fidelidade_37"]["status"]=={1:'FAIL' if n==134 else 'retida',9:'FAIL'}.get(i,'dispensada')
        assert not d["resiliencia_38"]["timeouts"]
        assert len(r.seq(i))>=1+len(d["leituras"])
        for s in tr["spans"]:
            if s["tipo"]=="llm":
                tokens+=s["tokens"]
                modelos+=1
            if s["tipo"]=="tool" and s["nome"].startswith("agenttool_"):delegados+=1
        r.out("Registro histórico",n,i,d["status"],d["fidelidade_37"]["status"])
    assert (tokens,modelos,delegados)=={135:(129502,45,27),134:(124129,41,25)}[n]
    r.out("Histórico",n,tokens,"tokens",modelos,"chamadas",delegados,"delegações")


def parcial(j):
    s=r.state(1)
    s["messages"]=s["messages"][:j]
    s["pedido_48"]=next(x for x in reversed(s["messages"]) if isinstance(x,cc.AIMessage))
    ids={c["id"] for c in s["pedido_48"].tool_calls}
    s["retornos_48"]={x.tool_call_id:x for x in s["messages"] if isinstance(x,cc.ToolMessage) and x.tool_call_id in ids}
    return s


def rotas(app):
    s=parcial(5)
    m=app.preparar_consulta_48(s,{})["pedido_48"]
    assert len(m.tool_calls)==1
    c=m.tool_calls[0]
    assert c["name"]==cc.API and c["args"]==dict(tipo_consulta="draa",categoria="Todas",
        ente="Piracicaba",uf="SP",exercicio=2026,fonte_draa="api")
    assert m.response_metadata["origem_csv_136"]==s["messages"][3].tool_call_id
    # O histórico não fornece o retorno da chamada nova. Não o tomar de outra conversa.
    falha=cc.ToolMessage(name=cc.API,tool_call_id=c["id"],status="error",content="indisponível")
    antes=deepcopy(s);antes["messages"].extend([m,falha])
    assert ev.fonte_completa(antes) is None
    for k,val in [("filter_sources","CSV"),("filter_period","2001"),("filter_law","Lei 123"),
                  ("filter_group","aposentados"),("filter_entity","Outro"),("filter_plan","Financeiro")]:
        erro=deepcopy(s);erro["guarda_28"]["recortes_35"][-1][k]=val
        assert ev.fonte_completa(erro) is None
    erro=deepcopy(s);erro["messages"][3].artifact["ente"]["cnpj"]="0"*14
    assert ev.fonte_completa(erro) is None
    # Examinar também o ramo da v135 que chegou ao PDF sem obter a referência pela API.
    s=parcial(7)
    msg=app.preparar_consulta_48(s,{})["pedido_48"]
    c=msg.tool_calls[0]
    assert c["name"]==cc.LEI and c["args"]["norma"].lower()=="lei complementar 219/2008"
    assert c["args"]["expressao"]=="Art. 5" and c["args"]["ler_norma"]
    web=cc.apoio_web(s)
    for fim in (" e art. 9º desta Lei Complementar"," salvo disposição contrária"):
        erro=deepcopy(s);erro["messages"][-1].content+=fim
        assert ev.remissao(erro,web) is web
    s["messages"].extend([msg,cc.ToolMessage(name=cc.LEI,content="sem trecho",tool_call_id=c["id"])])
    assert ev.remissao(s,web) is web
    r.out("T1 · API após CSV incompleto e remissão no PDF propostas em ramos independentes. Nenhuma consulta executada.")


def evidencias_independentes(app,i,obj):
    """Mesmo leitor do auditor, sem novo parecer. Conferir a origem sem substituir F por E."""
    from ..fidelidade_37 import consultar_fontes
    caso=r.resultado(i)["caso"]
    s=r.state(i)
    guardas=[g for g in r.dados("guarda_28") if isinstance(g,dict)
             and g.get("pedido")==caso["task_id"] and g.get("recortes_35")]
    s["guarda_28"]=guardas[-1]
    evidencias=consultar_fontes(vars(app),s,dict(pedido=caso["task_id"]))
    assert evidencias
    for origem in obj.fontes:
        if not origem.startswith("PDF [") and not any(k in origem for k in (cp.CUSTEIO,cp.RECURSO)):continue
        fontes=[x for x in caso["fontes"].values() if x["origem"]==origem]
        assert any(e["origem"]==origem and e["leitura"]==x["leitura"]
                   and e["texto"]==x["texto"] and not e["recorte_parcial"]
                   for e in evidencias.values() for x in fontes),origem
    if i==9:
        assert len([v for v in evidencias.values() if v["origem"].startswith("PDF [")])==1
        assert any(cp.RECURSO in e["origem"] and "Vigência jurídica não verificada." in e["texto"]
                   for e in evidencias.values())
        # Repetir com o vínculo da leitura revogado. Não deve sobrar prova da origem removida.
        guarda=deepcopy(s["guarda_28"])
        for passo in guarda["passos"]:passo["acao"]="bloquear"
        assert not consultar_fontes(vars(app),dict(s,guarda_28=guarda),dict(pedido=caso["task_id"]))
    r.out("T"+str(i),"· origens, leituras e texto confrontados com",len(evidencias),"provas reconstruídas.")


def sintese(app,n):
    a=v134.sintetizar(app,1)
    assert a.regime=="RPPS" and "13/10/1967" in a.resposta and "22,00%" in a.resposta
    assert "não verificado" not in a.resposta and "19,70%" in a.resposta and "2,30%" in a.resposta
    if n==135:
        assert "não há data final" in a.resposta and "Art. 5º A contribuição" not in a.resposta
        assert "pendente" in a.resposta.lower() and any("art. 14" in f for f in a.fontes)
        assert not any("F9.1" in l for l in a.limitacoes)
    else:
        assert "Art. 5º" in a.resposta and "dobro" in a.resposta and "vigência" in a.resposta
    evidencias_independentes(app,1,a)
    b=v134.sintetizar(app,9)
    evidencias_independentes(app,9,b)
    assert all(x in b.resposta for x in ["0,50%","Confronto das bases","exercício financeiro anterior","proventos e pensões","proporcional","Vigência"])
    assert not any(re.search(r"\bF\d+\.\d+",l) for l in b.limitacoes)
    v=r.resultado(9);caso=v["caso"]
    if n==135:
        assert any("Vigência jurídica não verificada." in l for l in b.limitacoes)
        assert any("DRAA_BASE_CALCULO_ENTE" in f for f in b.fontes)
        # A afirmação precisa estar também no conjunto independente registrado pelo auditor.
        p=r.ds[8]["fidelidade_37"]["trilha"][1]["parecer"]
        assert any("Vigência jurídica não verificada." in x["trecho"] for t in p["conferencias"] for x in t["provas"])
        antigo=sv.Resposta.model_validate(r.ds[8]["inicial"])
        for cod in ("F5","F6"):
            invalido=deepcopy(caso)
            invalido["fontes"][cod]["leitura"]="outro-pedido"
            ref=ev.documentar(invalido,antigo,app.passagens_citaveis_19)
            assert "F5.3" in " ".join(ref.limitacoes)
        for campo,valor in [("origem","Origem incorreta"),("ente","Outro/ES"),("retida_28",True)]:
            invalido=deepcopy(caso)
            invalido["fontes"]["F5"][campo]=valor
            assert "F5.3" in " ".join(ev.documentar(invalido,antigo,app.passagens_citaveis_19).limitacoes)
        outro=antigo.model_copy(update={"limitacoes":[x.replace("2026","2020") for x in antigo.limitacoes]})
        assert "F5.3" in " ".join(ev.documentar(caso,outro,app.passagens_citaveis_19).limitacoes)
    js=[j for lote in r.dados("juizos_36") if lote for j in lote if j["tarefa"]==caso["task_id"]]
    assert len(js)==3 and all(j["juizo"]["posicao"]=="contesta" for j in js)
    postura={e["sender"]:e["payload"] for e in v["episodic_memory"]}
    resp=avaliar(caso,postura,js,[],lambda *a,**k:(_ for _ in ()).throw(AssertionError("debate indevido")))
    assert not resp["debates"] and not resp["divergencia_material"]
    assert len(r.ds[1]["leituras"])==1 and "0,50%" in r.ds[1]["final"]["resposta"]
    assert r.seq(4)[2].artifact.get("titular_distrital") and r.ds[3]["final"]["fontes"]
    assert r.seq(7)[1].tool_calls[0]["args"]["expressao"]=="Art. 73" and r.ds[6]["final"]["limitacoes"]
    r.out(n,"T1 e T9 recompostos, controle local conferido, três contestações e zero debates. Sem parecer novo.")


def executar(banco135,logs135,banco134,logs134):
    for n,banco,logs in [(135,banco135,logs135),(134,banco134,logs134)]:
        path=Path(banco).resolve(strict=True)
        h=sha256(path.read_bytes()).digest()
        r.abrir(path)
        t=r.Abertura()
        try:
            conferir(n,logs)
            t.setUp()
            app=t.m.criar(40)
            if n==135:rotas(app)
            else:v135.conferir_complemento(app,deepcopy(r.resultado(1)["caso"]))
            sintese(app,n)
        finally:
            t.doCleanups()
            r.db.close()
        assert sha256(path.read_bytes()).digest()==h
    r.out("18 turnos conferidos. Nenhuma chamada externa nem alteração dos bancos.")

if __name__=="__main__":executar(*sys.argv[1:])
