"""Execute da raiz do projeto com python -B -m v140.validacao.reproduzir_132 CAMINHO.
O SQLite fechado da v131 é aberto em modo imutável. Abertura bloqueia a rede.
A releitura não gera novos pareceres. A simulação de PDF vazio é identificada na saída.
"""
import sys,json,hashlib
from pathlib import Path
from copy import deepcopy
from langchain_core.messages import AIMessage, ToolMessage
from . import reproduzir_131 as r
from ..conciliacao_131 import prova_cadastral, apoio_web, LEI, WEB, direta
from .. import diagnostico_39 as d, observacao_32 as obs
from .laboratorio_132 import comparar

def executar(file):
    caminho=Path(file).resolve(strict=True)
    inicio=hashlib.sha256(caminho.read_bytes()).digest()
    r.abrir(caminho)
    perguntas=(Path(__file__).resolve().parents[1]/"documentacao/Perguntas_40J_v140.txt").read_text(encoding="utf-8").splitlines()
    for i,doc in enumerate(r.ds,1):
        assert doc["pergunta"].strip()==perguntas[i-1].strip()
        assert doc["final"]["resposta"].strip()
        assert doc["fidelidade_37"]["status"]=={1:"FAIL",9:"PASS"}.get(i,"dispensada")
        assert doc["status"]=="retida" if i==1 else doc["status"]!="retida"
        assert len(r.seq(i))>=len(doc["leituras"])+1
        r.out("Histórico",i,doc["status"],doc["fidelidade_37"]["status"],len(doc["leituras"]),"leituras")
    t=r.Abertura()
    try:
        t.setUp()
        assert len(d.inventario(t.m.base)["ferramentas"])==6
        assert comparar(t.m.base)["falha"]==("turno interrompido","SPECIALIST_ERROR","OK")
        for bloco in (38,40):
            a=t.m.criar(bloco)
            st=r.state(1)
            p=a.preparar_consulta_48(st,{})["pedido_48"]
            assert len(p.tool_calls)==1 and p.tool_calls[0]['name']==LEI
            sem=ToolMessage(content="Sem trecho.",name=LEI,artifact={"sem_evidencia":True},tool_call_id=p.tool_calls[0]["id"])
            st["messages"].extend((p,sem))
            st.update(pedido_48=p,retornos_48={sem.tool_call_id:sem})
            w=a.preparar_consulta_48(st,{})["pedido_48"]
            assert w.tool_calls[0]["name"]==WEB and not w.tool_calls[0]["args"]["url"]
            r.out(bloco,"T1 · pedido PDF e, após vazio simulado, web sem endereço pré-fixado")
            recurso="RPPS_REGIME_PREVIDENCIARIO"
            c=deepcopy(r.resultado(1)["caso"])
            f=prova_cadastral(c,recurso)
            assert f
            c["fontes"]["outra"]={**f,"texto":f["texto"].replace("RPPS","RGPS")}
            assert not prova_cadastral(c,recurso)
            for i in (1,9):
                st=r.state(i)
                v=r.resultado(i)
                c=v["caso"]
                msg=AIMessage(content=json.dumps(c["base"],ensure_ascii=False),response_metadata=dict(comparacao_taxa=c['comparacao_taxa']))
                v["caso"]=a.caso_do_turno_19(st,dict(entrada_48=st["entrada_48"],pedido_48=msg))
                v.update(a.comparar_fatos_19(v))
                y=a.sintetizar_19(v)["resposta"]
                texto=y["resposta"]
                assert y["regime"]=="RPPS" and y["fontes"]
                if i==1:assert "RPPS" in texto and "22,00%" in texto
                else:assert "48" in texto and "base" in texto and "0,50%" in texto
                r.out(bloco,"T",i,"· recomposição sem julgamento ·",len(texto),"caracteres ·",len(y["fontes"]),"fontes")
            st=r.state(2)
            y=json.loads(direta(st).text)
            assert y["resposta"].count("0,50%")==2 and y["fontes"]
            r.out(bloco,"T2 · extrato com dois planos ·",len(y["resposta"]),"caracteres ·",len(y["fontes"]),"fontes")
            from types import SimpleNamespace
            from unittest.mock import patch
            from ..agenttool_40 import priorizar_dispositivo
            s7=r.state(7)
            q,v,_,pdf,_=r.seq(7)
            s7["messages"]=[q]
            args=pdf.tool_calls[0]["args"]
            doc=SimpleNamespace(ente=args["ente"],lei=args["norma"])
            for lista in ([],[doc],[doc,doc]):
                with patch.dict(a.buscar_documento.__globals__,documentos=lambda:lista):
                    encaminhado=priorizar_dispositivo(s7,v,a.buscar_documento)
                    if len(lista)==1:
                        assert encaminhado.tool_calls[0]["name"]==LEI and encaminhado.tool_calls[0]["args"]==args
                    else:assert encaminhado==v,(len(lista),encaminhado.tool_calls)
            r.out(bloco,"T7 · índice simulado com a referência real. PDF único priorizado. Zero ou dois mantêm vetor.")
            if bloco==40:
                for i in (1,9):
                    z=r.resultado(i)
                    caso=deepcopy(z['caso'])
                    caso.update(simulado=True,pareceres={role:next(e['payload'] for e in z['episodic_memory'] if e['sender']==key) for role,key in a.PAPEIS_19.items()})
                    for falha in (False,True):
                        if falha:caso['pareceres'].pop('normas')
                        tr=obs.LocalSpanTracer()
                        res=a.cooperacao_19.invoke({"caso":caso,"episodic_memory":[]},config={'callbacks':[tr]})
                        spans=[e for e in tr.pacote()['spans'] if e['tipo']=='tool']
                        assert {e["nome"] for e in spans}=={"agenttool_normas","agenttool_cadastro","agenttool_temporal"}
                        assert sum(e["estado"]=="erro" for e in spans)==int(falha)
                        assert sum(e["status"]=="done" for e in res["episodic_memory"])==3-int(falha)
                        if falha:
                            assert res.get("__interrupt__") and res["human_escalation_required"] and not res.get("resposta")
                        else:assert res["resposta"]["regime"]=="RPPS"
                        r.out(bloco,"T",i,"· três delegações ·", "falha simulada e pausa humana" if falha else "pareceres históricos aceitos")
            t.m.encerrar(t.ns)
    finally:
        t.doCleanups()
        r.db.close()
    assert inicio==hashlib.sha256(caminho.read_bytes()).digest()
    r.out("SQLite original preservado. Sem envio a provedores.")
if __name__=="__main__":executar(sys.argv[1])
