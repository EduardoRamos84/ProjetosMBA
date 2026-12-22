"""Comparar os nove registros e reprocessar etapas puras, sem serviços externos.

python -B -m v140.validacao.reproduzir_135 BASE_V134 TRACE32_V134 BASE_V133 TRACE32_V133
Use cópias confiáveis de conversas encerradas. As simulações não alteram os registros.
"""
from . import reproduzir_131 as r, reproduzir_134 as anterior
from .. import composicao_135 as cp,conciliacao_131 as cc,supervisao as sv
from .. import deliberacao_36 as debate
from ..ligacao_41 import contrato
from ..padroes_41 import comparar
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json,sys

def ler(banco,logs,n):
    r.abrir(banco)
    perguntas=(Path(__file__).resolve().parents[1]/"documentacao/Perguntas_40J_v140.txt").read_text().splitlines()
    linhas=[json.loads(f.read_text()) for f in Path(logs).glob("trace32_*.json")]
    assert len(perguntas)==len(linhas)==len(r.ds)==9
    consumo=delegacoes=chamadas=0
    for i,(d,tr,q) in enumerate(zip(r.ds,sorted(linhas,key=lambda t:t["turno"]),perguntas),1):
        assert tr["turno"]==i and tr["pedido"]==d["id"] and d["pergunta"].strip()==q.strip()
        assert tr["projeto"]==f"M01-D02-v{n}" and d["final"]["resposta"].strip()
        assert len(r.seq(i))>=1+len(d["leituras"])
        assert (d["status"]=="retida")==(i in (1,9))
        assert d["fidelidade_37"]["status"]=={1:"FAIL" if n==134 else "retida",9:"FAIL"}.get(i,"dispensada")
        for s in tr["spans"]:
            if s["tipo"]=="llm":
                consumo+=s["tokens"]
                chamadas+=1
            if s["tipo"]=="tool" and s["nome"].startswith("agenttool_"):delegacoes+=1
        r.out("Registro histórico",n,i,d["status"],"leituras",len(d["leituras"]))
    assert (consumo,delegacoes,chamadas)=={134:(124129,25,41),133:(115768,23,42)}[n]
    r.out("Histórico",n,consumo,"tokens",delegacoes,"delegações",chamadas,"chamadas")
    return deepcopy(r.resultado(1)["caso"])

def compor(app,n):
    a=anterior.sintetizar(app,1)
    assert '13/10/1967' in a.resposta and a.regime=="RPPS" and a.limitacoes
    for p in cc.PLANOS:
        assert any("Plano "+p in l and all(x in l for x in ("19,70%","2,30%","22,00%")) for l in a.resposta.splitlines())
    if n==134:
        assert all(x in a.resposta for x in ("Art. 5º","dobro","recorte do ente","vigência"))
        assert not any(x in a.resposta for x in ("ConnectError","11,00%","sem acesso","sem pesquisa"))
        assert all(any(k in x for x in a.fontes) for k in (cp.REGIME,cp.CUSTEIO,cp.RECURSO,"PDF ["))
    else:
        assert "Art. 5º A contribuição" not in a.resposta
    b=anterior.sintetizar(app,9)
    assert b.resposta.count("0,50%")>=2 and all(k in b.resposta for k in
        ("Confronto das bases","proventos e pensões","ativos","Período","exercício financeiro anterior","Vigência","proporcional","não prova descumprimento"))
    v=r.resultado(9)
    caso=v["caso"]
    js=[j for lote in r.dados("juizos_36") if lote for j in lote if j["tarefa"]==caso["task_id"]]
    assert len(js)==3 and all(j["juizo"]["posicao"]=="contesta" for j in js)
    postura={e["sender"]:e["payload"] for e in v["episodic_memory"]}
    rel=debate.avaliar(caso,postura,js,[],lambda *a,**k:(_ for _ in ()).throw(AssertionError("debate indevido")))
    assert not rel["debates"] and not rel["divergencia_material"]
    assert cp.exclusiva(caso["pergunta"],caso["ancora_37"]["proposicao"])=="Só os percentuais declarados comprovam o cumprimento do limite."
    assert r.seq(4)[2].artifact.get("titular_distrital") and r.ds[3]["final"]["fontes"]
    assert r.seq(7)[1].tool_calls[0]["args"]["expressao"]=="Art. 73" and r.ds[6]["final"]["limitacoes"]
    if n==134:
        assert len(r.ds[1]["leituras"])==1 and json.loads(cc.direta(r.state(2)).text)["resposta"].count("0,50%")==2
    r.out(n,"T1 e T9 recompostos e conferidos localmente. Rota T2, registros T4/T7 e convergência examinados.")

def conferir_complemento(app,caso):
    # Simular a decisão logo antes da primeira chamada e depois da leitura do artigo.
    s=r.state(1)
    inicial=deepcopy(s)
    inicial["messages"]=s["messages"][:1]
    original=next(m for m in s["messages"] if isinstance(m,cc.AIMessage) and any(t["args"].get("tipo_consulta")=="draa" for t in m.tool_calls))
    novo=cp.planejar_custeio(inicial,original)
    assert any(t["args"].get("categoria")=="Todas" for t in novo.tool_calls)
    assert any(t["args"].get("categoria")=="Ente" for t in original.tool_calls)
    s["messages"]=s["messages"][:-2]
    web=cc.apoio_web(s)
    assert web and web.tool_calls[0]["name"]==cc.WEB
    extra=cp.complemento(s,web)
    assert extra and extra.tool_calls[0]["name"]==cc.API and extra.tool_calls[0]["args"]["categoria"]=="Todas"
    for campo,valor in (("filter_group","Ente"),("filter_sources","PDF"),("filter_period","1997"),("filter_entity","Outro")):
        x=deepcopy(s)
        x["guarda_28"]["recortes_35"][-1][campo]=valor
        assert cp.complemento(x,web) is web
    s["messages"].append(extra)
    assert cp.complemento(s,web) is web
    f=cc.prova_cadastral(caso,cp.CUSTEIO)
    cod=next(k for k,g in caso["fontes"].items() if g==f)
    fato=SimpleNamespace(assunto="patronal total",fonte="F6")
    assert cp.referencia(fato,caso["fontes"])==cod
    obj=sv.Resposta.model_validate(r.resultado(1)["resposta"])
    for campo,antes,depois in (("texto","22,00%","23,00%"),("origem","dt_exercicio=2026","dt_exercicio=2025")):
        x=deepcopy(caso)
        x["fontes"][cod][campo]=f[campo].replace(antes,depois,1)
        assert cp.patronal(x,obj) is obj
    r.out("T1 · consulta abrangente e complemento propostos, sem rede. Filtros e duplicidade bloqueados.")

def simular(a,b):
    """Cenário controlado. O extrato anterior é uma entrada de teste, nunca uma fonte de produção."""
    caso=deepcopy(a)
    for recurso in (cp.CUSTEIO,cp.RECURSO):
        caso["fontes"]["aux_"+recurso]=deepcopy(cc.prova_cadastral(b,recurso))
    # O ID da conversa anterior tem de ser inelegível no caso original.
    assert cc.prova_cadastral(caso,cp.CUSTEIO)==cc.prova_cadastral(a,cp.CUSTEIO)
    # Para simular um segundo retorno do próprio pedido, usar um ID fictício e
    # independente. O filtro de escopo e todos os validadores de produção são mantidos.
    for recurso in (cp.CUSTEIO,cp.RECURSO):
        caso["fontes"]["aux_"+recurso]["leitura"]="complemento-simulado"
    caso["escopo_36"]["leituras"].append("complemento-simulado")
    v=cc.prova_cadastral(caso,cp.CUSTEIO)
    assert v and "Categoria: Todas" in v["texto"]
    obj=sv.Resposta.model_validate(caso["base"])
    nova=cp.patronal(caso,obj)
    assert "11,00%" in nova.resposta and "22,00%" in nova.resposta and "vigência" in nova.resposta
    caso["fontes"]["aux_"+cp.CUSTEIO]["texto"]=v["texto"].replace("22,00%","23,00%",1)
    assert not cc.prova_cadastral(caso,cp.CUSTEIO)
    r.out("Simulação separada · mesmo envio e totais compatíveis. Divergência de valor recusada.")

def executar(banco134,logs134,banco133,logs133):
    casos={}
    for n,banco,logs in ((134,banco134,logs134),(133,banco133,logs133)):
        p=Path(banco).resolve(strict=True)
        antes=sha256(p.read_bytes()).digest()
        casos[n]=ler(p,logs,n)
        t=r.Abertura()
        try:
            t.setUp()
            app=t.m.criar(40)
            compor(app,n)
            if n==134:conferir_complemento(app,casos[n])
            f=cc.prova_cadastral(casos[n],cp.RECURSO)
            a,b=comparar(contrato(f["texto"],f["origem"])).values()
            assert a==b and len(a["rota"])==6 and a["alvo"]["artigo"]=="5"
        finally:
            t.doCleanups()
            r.db.close()
        assert sha256(p.read_bytes()).digest()==antes
    simular(casos[134],casos[133])
    r.out("18 turnos conferidos. Nenhum modelo, consulta externa ou novo parecer do auditor.")

if __name__=="__main__":executar(*sys.argv[1:])
