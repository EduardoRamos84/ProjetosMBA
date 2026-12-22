"""Contratos da Aula 8. Apenas simulações locais com acesso externo bloqueado."""
import unittest,json
from unittest.mock import patch
from langchain_core.messages import AIMessage
from langchain_core.tools import StructuredTool
from langgraph.errors import GraphBubbleUp
from .. import agenttool_40 as ag, diagnostico_39 as d, observacao_32 as obs
from . import verificar_abertura_110 as v, laboratorio_132 as lab

class Delegacao(unittest.TestCase):
    def base(self):
        t=v.Abertura()
        self.addCleanup(t.doCleanups)
        t.setUp()
        return t
    def agente(self,fn):
        return ag.AgentTool("normas",ag.Encargo(tarefa="t1",operacao="consulta"),fn)
    def test_escopo(self):
        a=self.agente(lambda cfg: self.fail("Não deveria executar"))
        self.assertIsInstance(a.as_tool(),StructuredTool)
        with self.assertRaises(ValueError):a.as_tool().invoke({"tarefa":"t1","operacao":"consulta","estado":{}})
        with self.assertRaises(ValueError):a.as_tool().invoke({"tarefa":"outra","operacao":"consulta"})
        with self.assertRaises(ValueError):ag.AgentTool("temporal",a.encargo,a.executar)
        with self.assertRaises(ValueError):ag.AgentTool("auditor",a.encargo,a.executar)
    def test_erro_seguro(self):
        def falhar(cfg):raise TimeoutError("segredo")
        r=self.agente(falhar).delegar()
        self.assertEqual(r["status"],"SPECIALIST_ERROR")
        self.assertNotIn("segredo",json.dumps(r))
        self.assertFalse(r["dados"])
        self.assertEqual(self.agente(lambda cfg:{}).delegar()["status"],"SPECIALIST_ERROR")
    def test_interrupcao(self):
        def pausar(cfg):raise GraphBubbleUp("controle")
        with self.assertRaises(GraphBubbleUp):self.agente(pausar).delegar()
    def test_parecer_incompativel(self):
        a=ag.AgentTool("temporal",ag.Encargo(tarefa="t1",operacao="parecer"),
            lambda cfg:dict(episodic_memory=[dict(task_id="outro",status="done")]))
        self.assertEqual(a.delegar()["status"],"SPECIALIST_ERROR")
    def test_rastreamento(self):
        t=obs.LocalSpanTracer()
        token=obs.ATIVO.set(t)
        try:
            r=self.agente(lambda cfg:dict(autorizado=True)).delegar({"callbacks":[t]})
        finally:obs.ATIVO.reset(token)
        self.assertEqual(r["status"],"OK")
        z=t.pacote()
        self.assertEqual(z["spans"][0]["nome"],"agenttool_normas")
        self.assertEqual(z["marcas"][0]["etapa"],"agenttool_normas_consulta")
    def test_inventario_e_falha(self):
        t=self.base()
        self.assertEqual(set(d.inventario(t.m.base)["nos"]),{"model","tools"})
        self.assertEqual(lab.comparar(t.m.base)["falha"],("turno interrompido","SPECIALIST_ERROR","OK"))
    def test_39_direto(self):
        for k in ["b39c-codigo","b39d-codigo","b39i-codigo","b39j-codigo","b39k-codigo"]:
            with self.subTest(celula=k):
                t=self.base()
                try:t.rodar(k)
                finally:t.doCleanups()
    def test_39_persistencia(self):
        t=self.base()
        b=t.m.base
        with self.assertRaises(ValueError):d.caminho(b,"../fora")
        def resposta(*a,**kw):
            return {"messages":[AIMessage(content=json.dumps(dict(assunto="Conceito e finalidade do regime",regime="RPPS",resposta="Ensaio local.",fontes=[],limitacoes=[])))]}
        with patch.dict(b["model_node_7e"].__globals__,model_node=resposta):
            for i in (1,2):
                z=d.turno(b,t.raiz,"local","Pergunta de ensaio",obs.opcoes())
                self.assertEqual(z["turno"],i)
                self.assertTrue(z["spans"])
        self.assertEqual(len(d.medidas(t.raiz,"local",39,True)),2,t.saida.getvalue()[-400:])
    def test_citacoes_sem_duplicacao(self):
        cit=dict(fonte="Arquivo",trecho="prova literal",documento=True)
        e=[dict(citacoes=[cit])]
        f={"E1":dict(fonte="Arquivo",texto="prova literal",documento=True)}
        c=ag.simplificar_entregas(e,f)[0]["citacoes"][0]
        self.assertEqual(f[c["texto_na_passagem"]]["texto"],cit["trecho"])
        f["E1"]["fonte"]="Outro"
        self.assertEqual(ag.simplificar_entregas(e,f),e)
