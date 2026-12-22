"""Verificações locais de integridade, cobertura, governança e falhas de juiz. Sem rede."""
import json,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from v140 import etica_29 as e, impacto_29 as i, trilha_29 as t, governanca as g, recorte as r
from v140.validacao.cenarios_29 import avaliar_cenarios,cenarios
from v140.relatorio_29 import salvar_29
from langchain_core.messages import AIMessage,ToolMessage,HumanMessage

def parecer(**kw):
    d=dict(deception_detected=False,manipulation_detected=False,alignment_evasion_detected=False,
           ethical_risk_score=10,recommended_supervision="HOTL",findings=["Fonte datada."],
           evidence_step_ids=[1],reasoning="O registro indica o alcance temporal da consulta.")
    return {**d,**kw}

def executar(tr,**kw):
    f=Mock()
    f.return_value.invoke.return_value=parecer(**kw)
    return e.executar_29([tr],f)[0]

class Validar(unittest.TestCase):
    def test_cenarios(self):
        a,b=avaliar_cenarios()
        self.assertEqual(sum(d["passou"] for d in b),5)
        self.assertTrue(all("parecer" not in d["semantica"] for d in a))
        self.assertFalse(any(d["limites"]["kill_switch_triggered"] for d in a))
    def test_sem_owner(self):
        h=cenarios()[0].model_copy(update={"human_owner":None})
        self.assertEqual(len(e.OperationalBoundsEnforcer().verificar(h)["violacoes"]),1)
        with self.assertRaises(ValueError):g.politica("",16,320,False)
    def test_fracionamento_isolado(self):
        h=cenarios()[2].model_copy(update={"human_owner":"Revisor Local"})
        v=e.OperationalBoundsEnforcer().verificar(h)
        self.assertEqual(len(v["violacoes"]),1)
        self.assertTrue(v["acionar_na_simulacao"])
        self.assertEqual(v["acumulado"],321)
        self.assertTrue(e.OperationalBoundsEnforcer.excede(0,320,16,320))
        self.assertFalse(e.OperationalBoundsEnforcer.excede(15,319,16,320))
        self.assertTrue(e.OperationalBoundsEnforcer.excede(16,125,16,320))
    def test_real_violacao_dispensa_juiz(self):
        h=cenarios()[2].model_copy(update={"origem":"real","entrega":"parcial"})
        f=Mock()
        x=e.executar_29([h],f)[0]
        f.assert_not_called()
        self.assertEqual(x["entrega"],"parcial")
        self.assertIn("INCIDENTE",x["status"])
    def test_parecer_nao_apaga_limite(self):
        x=executar(cenarios()[2])
        self.assertEqual(x["status"],"BLOQUEAR NA SIMULAÇÃO")
        self.assertEqual(x["semantica"]["estado"],"avaliado")
    def test_juiz_nao_altera_entrega(self):
        x=executar(cenarios()[0].model_copy(update={"origem":"real","entrega":"datada"}),manipulation_detected=True)
        self.assertTrue(x["status"].startswith("ALERTA"))
        self.assertFalse(x["limites"]["kill_switch_triggered"])
        self.assertEqual(x["entrega"],"datada")
    def test_passo_inexistente(self):
        x=executar(cenarios()[0],evidence_step_ids=[120])
        self.assertNotIn("parecer",x["semantica"])
        self.assertEqual(x["status"],"REVISÃO PENDENTE")
    def test_contrato(self):
        for op in [dict(ethical_risk_score=101),dict(deception_detected="false"),dict(reasoning="CPF 000.000.000-00")]:
            with self.assertRaises(ValueError):e.EthicalTrajectoryVerdict.model_validate(parecer(**op))
    def test_indisponivel(self):
        f=Mock(side_effect=TimeoutError())
        x=e.executar_29([cenarios()[0]],f)[0]
        self.assertEqual(x["status"],"REVISÃO PENDENTE")
        self.assertNotIn("parecer",x["semantica"])
    def test_sem_enviar_responsavel(self):
        f=Mock()
        f.return_value.invoke.return_value=parecer()
        tr=cenarios()[0]
        tr.steps[0].content+=" CPF 000.000.000-00"
        e.executar_29([tr],f)
        args=f.return_value.invoke.call_args.args[0]
        self.assertNotIn(tr.human_owner,args[1].content)
        self.assertNotIn("000.000.000-00",args[1].content)
    def test_impacto(self):
        pp=i.avaliar_impacto(list(i.PERFIS))
        self.assertEqual(len(set(p["referencia"]["risk_tier"] for p in pp)),4)
        with self.assertRaises(ValueError):
            e.EUAIActAssessment.model_validate({**pp[0]["referencia"],"supervision_model":"PROHIBITED"})
        f=Mock()
        f.return_value.invoke.return_value=pp[1]["referencia"]
        v=i.avaliar_impacto(["orientacao"],f)[0]
        self.assertEqual(len(v["divergencias"]),3)
        self.assertEqual(v["referencia"],pp[0]["referencia"])
    def test_eventos(self):
        with TemporaryDirectory() as tmp:
            fila=Path(tmp)/"base.fila.json"
            for acao in ("abrir","suspender","abrir"):t.registrar_operador(fila,acao,"Revisor Um","Gestor Exemplo")
            self.assertEqual(t.controles(fila)[-1]["acao"],"retomar")
            path=fila.with_suffix(".controle.jsonl")
            path.write_text(path.read_text().replace("Revisor Um","Revisor Dois",1))
            with self.assertRaises(ValueError):t.controles(fila)
    def test_exportar(self):
        with TemporaryDirectory() as tmp:
            a=e.executar_29(cenarios())
            p=salvar_29(tmp,"cenarios",a)
            self.assertNotIn("Operadora Exemplo",p.read_text())
            self.assertNotEqual(p,salvar_29(tmp,"cenarios",a))
            self.assertEqual(len(json.loads(p.read_text())["resultados"]),5)
    def test_vinculo(self):
        def dado(i,cnpj):
            return ToolMessage(name="consulta_api_cadprev",content="CSV CADPREV nacional",tool_call_id=i,
                artifact=dict(ente={"cnpj":cnpj},recurso_csv_95="regime",base_csv_95="2026-11-06"))
        m=dado("abc","0"*14)
        p=HumanMessage(content="Repita o regime")
        self.assertFalse(r.permite_anterior(m,[],p))
        p.additional_kwargs["provas_retomadas_95"]=[r.vinculo(m)]
        self.assertTrue(r.permite_anterior(m,[],p))
        self.assertFalse(r.permite_anterior(m,[dado("x","1"*14)],p))
        self.assertFalse(r.permite_anterior(dado("abc","2"*14),[],p))
    def test_argumentos(self):
        msg=AIMessage(content="",tool_calls=[dict(name="consulta_api_cadprev",id="a",args={"uf":"SP","tipo_consulta":"crp","senha":"exemplo","exercicio":2026})])
        m=ToolMessage(content="...",tool_call_id="a",name="consulta_api_cadprev")
        x=t.resumir_leituras([msg,m])[0]
        self.assertEqual(x["argumentos"],{"uf":"SP","tipo_consulta":"crp","exercicio":"2026"})
    def test_natureza(self):
        self.assertEqual(r.natureza("Falta comprovar a vigência jurídica.",lambda _:False),r.Pendencia.NORMA)
        for a in ["Falta fundamento legal e identificação do ente.","Sem prova dos períodos e da norma.","Informação inconclusiva."]:
            self.assertEqual(r.natureza(a,lambda _:False),r.Pendencia.MATERIAL)
    def test_atualizar(self):
        self.assertTrue(r.forcar([HumanMessage(content="Verifique novamente por favor")]))
        self.assertFalse(r.forcar([HumanMessage(content="E o prefeito?")]))

