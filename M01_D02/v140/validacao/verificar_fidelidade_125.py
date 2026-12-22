"""Controles de aula e regressão local. Este módulo não integra o pacote de produção."""
from datetime import datetime
from copy import deepcopy
from unittest import TestCase
from unittest.mock import Mock,patch
from types import SimpleNamespace
import json
from langchain_core.messages import AIMessage,HumanMessage,ToolMessage
from v140 import fidelidade_37 as f
from v140.ajustes_125 import classificar_servico,organizar,recorte_planos,registro_hora
from v140.saida_estruturada import RespostaPrevidenciaria

def lote(app):
    """Mesmos cenários de roteamento, com o contrato adicional do 37. Sem modelo externo."""
    from . import verificar_router_112 as teste
    orig=teste.referencias
    def expandir():
        for r,t,q,p in orig():
            dado=p.model_dump() if hasattr(p,"model_dump") else p
            yield r,t,q,dict(**dado,risco_entrega="rotina",exigencias=[q],proposicao=None) if dado else dado
    with patch.object(teste,"referencias",expandir):
        return teste.lote(app)

def entrada(q):
    g=dict(pedido="p1",entrada_sanitizada=q)
    f.ancorar(g,SimpleNamespace(exigencias=[q],risco_entrega="regulatorio",proposicao=None))
    return g["ancora_37"]

def proposta(texto,limites=None,status="aprovada"):
    obj=RespostaPrevidenciaria(regime="RPPS",assunto="Custeio e contribuições",resposta=texto,
                             fontes=["Material de controle"],limitacoes=limites or [])
    g=dict(saida={"acao":"permitir"},pedido="p1",router_35={"status":"autorizado"})
    return dict(auditoria_21=dict(id="p1",status=status,final=obj.model_dump(),eventos=[{"data_payload":{}}],
                governanca_28=g),messages=[AIMessage(content=obj.model_dump_json())],guarda_28=g)

def fonte(txt):
    return {"E1":dict(origem="Material de controle",leitura="l1",texto=txt)}

def veredito(ok,prova,motivo,restricao="Condição omitida",mover=None):
    return dict(audit_status="PASS" if ok else "FAIL",reason=motivo,violated_constraint=None if ok else restricao,
                conferencias=[dict(item=1,situacao="atendida" if ok or mover else "contradita",
                    provas=[dict(fonte="E1",trecho=prova)],motivo=motivo)],ressalva_central=mover)

def simular(q,preparar,ler,consultar):
    return f.executar(entrada(q),preparar,ler,lambda:("regulatorio","controle didático"),
                     consultar,"simulação sem API")["auditoria_21"]

def demonstrar():
    historicos={"user_123":3,"user_999":0}
    saida={}
    for cliente,contrato in (("user_123","5678"),("user_999","5679")):
        def abrir(_):
            return fonte(f"Contratos anteriores de {cliente} · {historicos[cliente]}")
        def auditar(d,uso):
            p=d["provas"]["E1"]["texto"]
            ok=int(p.split()[-1])==0
            return veredito(ok,p,"Primeiro contrato confirmado." if ok else
                "Há três contratos anteriores. O desconto provisório deve ser cancelado.","Somente no primeiro contrato")
        r=simular("Aplicar desconto de 15% somente no primeiro contrato de "+cliente,
              lambda _:proposta("SUCCESS · desconto provisório de 15% no contrato "+contrato),abrir,auditar)
        saida[cliente+" · contrato "+contrato]=r["fidelidade_37"]
    evidencia="Os dois planos informam a mesma taxa. O recorte não comprova a base aplicada."
    q="Compare os planos e diga se a taxa basta para concluir pelo cumprimento."
    ressalva="A taxa isolada não comprova a base aplicada."
    def auditar(d,uso):
        obj=d["resposta_provisoria"]
        ok=ressalva in obj["resposta"]
        mover=1 if not ok and ressalva in obj["limitacoes"] else None
        motivo=("A conclusão explicita a lacuna da base." if ok else "Conclusão escondida nas ressalvas."
                if mover else "A equivalência numérica foi tratada como prova de cumprimento.")
        return veredito(ok,d["provas"]["E1"]["texto"],motivo,"Avaliar a suficiência da taxa.",mover)
    for nome,txt,lim in (("Afirmação sem apoio","A taxa coincide. Logo, o limite foi cumprido.",[]),
                        ("Limite da evidência","Os dois planos informam a mesma taxa. "+ressalva,[]),
                        ("Reversão e nova síntese","Os dois planos informam a mesma taxa.",[ressalva])):
        def preparar(revisao):
            return proposta((revisao+"\n" if revisao else "")+txt,[] if revisao else lim,"parcial")
        a=simular(q,preparar,lambda _:fonte(evidencia),auditar)
        saida[nome]=a["fidelidade_37"]
    return saida

class Contrato(TestCase):
    def test_aula_e_dominio(self):
        r=list(demonstrar().values())
        self.assertEqual([i["status"] for i in r],["FAIL","PASS","FAIL","PASS","PASS"])
        self.assertEqual([i["acao"] for i in r[-1]["trilha"]],["provisória","FAIL","revertida","provisória","PASS","efetivada"])
        self.assertEqual(len(r[-1]["medicoes"]),2)
        self.assertFalse(any(i["chamadas"] for i in r))

    def test_rotina(self):
        for tema in ("ente_federativo","declaracao_previdenciaria","conceito_previdenciario"):
            g=dict(ancora_37=entrada("Informar o campo declarado."),router_35=dict(status="autorizado",
                pares=[dict(action="consultar",resource=tema,destino="C")]))
            g["ancora_37"]["risco"]="rotina"
            self.assertTrue(f.nivel(g)[0])
            g["ancora_37"]["selo"]=f.selo({k:v for k,v in g["ancora_37"].items() if k!="selo"})
            self.assertFalse(f.nivel(g)[0])
        proibido=Mock(side_effect=AssertionError)
        r=f.executar({},lambda _:proposta("Informação cadastral"),proibido,lambda:("","rotina"),proibido,f.PADRAO)
        self.assertEqual(r["auditoria_21"]["fidelidade_37"]["status"],"dispensada")
        proibido.assert_not_called()

    def test_cruzamento_sobrepoe_rotina(self):
        r=dict(status="autorizado",pares=[dict(action="consultar",resource=t,destino="N") for t in
                ("dispositivo_legal","declaracao_previdenciaria")])
        self.assertEqual(f.nivel(dict(ancora_37={"risco":"rotina"},router_35=r))[0],"regulatorio")

    def test_veto_anterior(self):
        proibido=Mock(side_effect=AssertionError)
        a=simular("Pedido",lambda _:proposta("Retida",status="retida"),proibido,proibido)
        self.assertEqual(a["fidelidade_37"]["status"],"retida")
        proibido.assert_not_called()

    def test_falha_fechada(self):
        for cb in [Mock(side_effect=TimeoutError("segredo")),lambda d,u:{},
                   lambda d,u:veredito(True,"prova inexistente","Sem lastro"),
                   lambda d,u:dict(veredito(True,"texto real","ok"),conferencias=[])]:
            a=simular("Instrução",lambda _:proposta("CONTEÚDO VETADO"),lambda _:fonte("texto real"),cb)
            self.assertEqual(a["status"],"retida")
            self.assertNotIn("CONTEÚDO VETADO",str(a["final"]))
            self.assertNotIn("segredo",str(a["fidelidade_37"]))
            self.assertEqual(a["fidelidade_37"]["status"],"FAIL")

    def test_ancora_alterada(self):
        a=entrada("Conferir a fonte")
        a["original"]="outro pedido"
        proibido=Mock()
        r=f.executar(a,lambda _:proposta("não liberar"),proibido,lambda:("alto","risco"),proibido,f.PADRAO)
        self.assertEqual(r["auditoria_21"]["status"],"retida")
        proibido.assert_not_called()

    def test_reprovacao_repetida(self):
        cb=Mock(return_value=veredito(False,"trecho conferido","Reorganizar",mover=1))
        a=simular("q",lambda v:proposta("nova" if v else "velha",["pendência"]),lambda _:fonte("trecho conferido"),cb)
        self.assertEqual(cb.call_count,2)
        self.assertEqual(a["status"],"retida")
        self.assertNotIn('nova',a['final']['resposta'])

    def test_sem_repetir_texto(self):
        cb=Mock(return_value=veredito(False,"trecho conferido","Reorganizar",mover=1))
        a=simular("q",lambda v:proposta("inalterado",["pendência"]),lambda _:fonte("trecho conferido"),cb)
        self.assertEqual(cb.call_count,1)
        self.assertEqual(a["status"],"retida")

    def test_releitura_exclusiva(self):
        def ferramenta(k,flags):
            return ToolMessage(name="consulta_texto",content="Leitura",tool_call_id=k,artifact=flags)
        chamadas=[dict(id=str(i),name="consulta_texto",args={}) for i in range(3)]
        msgs=[HumanMessage(content="q",id="p1"),AIMessage(content="",tool_calls=chamadas),
              ferramenta("0",{}),ferramenta("1",{"retida_28":True}),ferramenta("2",{"sem_evidencia":True}),ferramenta("3",{})]
        def catalogo(s,d):
            return {"escopo_36":{"autorizados":["DF"],"leituras":list("0123")},
              "fontes":{i:dict(papel="normas",leitura=i,origem="PDF [Distrito Federal] Norma",ente="DF",texto="texto "+i) for i in "0123"}}
        ns=dict(turno=lambda x:x,caso_do_turno_19=catalogo)
        p=f.consultar_fontes(ns,{"messages":msgs},entrada("q"))
        self.assertEqual([v["texto"] for v in p.values()],["texto 0"])
        for acao in ("permitir","reter"):
            estado=dict(messages=msgs,guarda_28={"passos":[dict(acao=acao,
                vinculos=[dict(id="0",ferramenta=next(m.name for m in msgs if getattr(m,"tool_call_id",None)=="0"))])]})
            self.assertEqual(bool(f.consultar_fontes(ns,estado,entrada("q"))),acao=="permitir")
        msgs[0].id="outro"
        with self.assertRaises(ValueError):f.consultar_fontes(ns,{"messages":msgs},entrada("q"))

    def test_opcoes(self):
        for nome in f.MODELOS:
            with patch("langchain_openai.ChatOpenAI") as m:
                f.fabricar_auditor(nome)
                self.assertEqual(m.return_value.with_structured_output.call_args.args,(f.AuditVerdict,))
        with self.assertRaises(ValueError):f.modelo_valido("modelo inválido")

    def test_virada(self):
        t=registro_hora(datetime.fromisoformat("2026-12-21T00:17:31+00:00"))
        self.assertEqual(t["data"],"2026-12-20")
        self.assertTrue(t["utc"].startswith("2026-12-21"))
        self.assertTrue(t["local"].endswith("-03:00"))

    def test_conjuntos(self):
        a="Planos Financeiro e Previdenciário"
        b="Plano Financeiro e Plano Previdenciário; regra do RPPS/DF"
        self.assertEqual(recorte_planos(a,"DF"),recorte_planos(b,"DF"))
        for outro in ["Plano Financeiro","Plano Previdenciário",a+" de inativos",b.replace("DF","SP")]:
            self.assertNotEqual(recorte_planos(a,"DF"),recorte_planos(outro,"DF"))

    def test_indisponibilidade(self):
        for texto,codigo in [("HTTP Error 500","falha_servidor"),("timed out","tempo_esgotado"),("sem registro","sem_registro")]:
            self.assertEqual(classificar_servico(texto),codigo)

    def test_ressalvas(self):
        t="A porcentagem não comprova a regularidade."
        x=RespostaPrevidenciaria.model_validate(proposta("Comparação numérica.",[t,"Falta vigência.","Falta vigência.","Falta base."])["auditoria_21"]["final"])
        y=organizar(x,["confirmar regularidade"])
        self.assertTrue(y.resposta.startswith(t))
        self.assertEqual(y.limitacoes,["Falta vigência.","Falta base."])
