"""Regressões da v140. Trechos sintéticos, rede bloqueada e cliente remoto substituído."""
import io
import json
import socket
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import ExitStack, redirect_stdout
from time import monotonic
from unittest.mock import patch
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from v140 import auditoria_30, premissa_30, pesquisa_vetorial as pv, vetores_30 as pg
from v140.saida_estruturada import RespostaPrevidenciaria
from compartilhado.ferramentas.consulta_base_normativa import busca_por_assunto_cv as busca

class Evidencias(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(socket.socket,'connect',side_effect=AssertionError('Rede bloqueada')))
        self.p = HumanMessage(id="x",content="No Distrito Federal, o que o art. 72 da Lei Complementar nº 123/2017 define sobre o limite de despesas?")
        self.fonte = "PDF [Distrito Federal] LC 123/2017, art. 72, p. 8"
        self.citacao = "Art. 72. A prestação de contas será acompanhada de demonstrativo no exercício seguinte."
        self.m = ToolMessage(name="consulta_texto",content=self.fonte+"\n"+self.citacao,
                             tool_call_id="t",artifact=[self.fonte])
        self.obj = RespostaPrevidenciaria(regime="A esclarecer",assunto="Fontes e limites de aplicação",
            resposta="Pendente de confirmação · «Um número sem prova no documento recebido.»",
            fontes=[self.fonte],limitacoes=["Pendente de confirmação · 8%"])
        self.c = AIMessage(content=self.obj.model_dump_json())
        self.f = dict(papel="normas", documento=True, leitura="t", origem=self.fonte, texto=self.citacao)
        self.caso = dict(task_id="x",pergunta=self.p.text,fontes={"F1":self.f})
        fato = dict(fonte="F1",trecho=self.citacao,valor="exercício seguinte")
        self.especialistas = [dict(sender=k,task_id="x",status="done",
            payload=dict(resumo="O art. 72 trata da prestação de contas, não do limite de despesas.",fatos=[fato]))
            for k in ("AgenteNormativo","AgenteDocumentalTemporal")]
        self.res = dict(caso=self.caso,task_id="x",episodic_memory=self.especialistas)
        self.state = dict(messages=[self.p,self.m],resultado_19=self.res)

    def test_premissa_sem_resposta_fixa(self):
        revisada, origem = premissa_30.propor(self.state,self.c)
        self.assertIn(self.citacao,revisada.text)
        self.assertIn("prestação de contas",revisada.text)
        self.assertNotIn("8%",revisada.text)
        self.assertEqual(origem,self.fonte)

    def test_turno_e_pagina(self):
        self.res["task_id"]="outro"
        self.assertIsNone(premissa_30.propor(self.state,self.c))
        self.res["task_id"]="x"
        self.m.content=self.fonte+"\nOutro trecho.\nPDF [Distrito Federal] LC 123/2017, art. 72, p. 9\n"+self.citacao
        self.assertIsNone(premissa_30.propor(self.state,self.c))
        self.m.content=self.fonte+"\n"+self.citacao
        self.m.status="error"
        self.assertIsNone(premissa_30.propor(self.state,self.c))

    def test_exige_concordancia_sem_conflito(self):
        self.res["conflitos"]=[{"pendente":True}]
        self.assertIsNone(premissa_30.propor(self.state,self.c))
        self.res["conflitos"]=[]
        self.especialistas[1]["payload"]["resumo"]="Falta confirmar o teor."
        self.assertIsNone(premissa_30.propor(self.state,self.c))

    def test_causas_independentes(self):
        g=dict(entrada={"acao":"permitir"},saida={"acao":"permitir"})
        r=dict(status="retida",governanca_28=g,erros=["citacao_sem_apoio"])
        self.assertIn("documental", auditoria_30.causa_retencao(r))
        g["saida"]={"acao":"reter","motivo":"insegura"}
        self.assertIn("segurança", auditoria_30.causa_retencao(r))
        g["bloqueio"]={"acao":"reter","motivo":"limite"}
        self.assertIn("limite",auditoria_30.causa_retencao(r))
        g["entrada"]={"acao":"reter","motivo":"revisão"}
        self.assertIn("entrada",auditoria_30.causa_retencao(r))

    def test_percurso_efetivo(self):
        self.assertEqual(auditoria_30.rotulo_busca(dict(usado="SUPABASE",versao="x",candidatos=1)), "Supabase")
        self.assertNotIn("FAISS",auditoria_30.rotulo_busca({}))
        self.assertEqual(auditoria_30.rotulo_busca(dict(solicitado="HIBRIDO",usado="FAISS")),"Híbrido · FAISS")
        self.assertIn("Supabase → FAISS",auditoria_30.rotulo_busca(dict(solicitado="HIBRIDO",usado="FAISS",rpc_ms=0)))

    def test_pesquisa_e_vinculo(self):
        # Uma única posição. O seletor deve reconhecer o dispositivo desta pergunta.
        tmp=Path(self.stack.enter_context(TemporaryDirectory()))
        for rel in ("manifesto_faiss.json","estado_fragmentacao.json","preparacao_batch_v1/estado_preparacao.json"):
            (tmp/rel).parent.mkdir(exist_ok=True)
            (tmp/rel).touch()
        t=dict(texto="**"+self.citacao+"**",ato="Lei Complementar nº 123, de 03/10/2017",
               origem=dict(id_trecho="id-local",indice_no_documento=3,sha_documento="ref",lote=2,
                           caminho="estaduais/DF/leis-complementares/2017/lc-123.md",url="https://example.org/ato"))
        linha=dict(id="id-local",metadata=pg.metadados(t,"A",0),content=t["texto"],
                   similarity=1.,versao="1"*64,total=1)
        class Local:
            def __init__(self,_):
                self.indices=self.pasta=tmp
                self.manifesto={"vetores_indexados":1}
                self.partes={"A":{"vetores":1}}
            def resolver_resultados(self,pos):
                return [(1.,t)]
        from compartilhado import callbacks_do_agente as cb
        # O leitor real roda em processo próprio. Restaurar os módulos ao encerrar o ensaio.
        for mod,nome in ((busca,"vetorizar_pergunta"),(cb,"registrar_uso_vetorial")):
            self.stack.enter_context(patch.object(mod,nome,getattr(mod,nome)))
        self.stack.enter_context(patch.object(busca,"AcervoNacional",Local))
        self.stack.enter_context(patch.object(busca,"OpenAI"))
        self.stack.enter_context(patch.object(busca,"vetorizar_pergunta",return_value=[1.]+[0.]*1535))
        self.stack.enter_context(patch.object(pv,"_emitir"))
        self.stack.enter_context(patch.object(busca,"selecionar_trechos",side_effect=AssertionError("Dispositivo não identificado")))
        rpc=self.stack.enter_context(patch.object(pg,"rpc",return_value=[linha]))
        texto,dados=pv._consultar(self.p.text,"Distrito Federal",[],"geral",[],monotonic()+30,modo="SUPABASE")
        self.assertEqual(rpc.call_args.args[0],pg.CONSULTA)
        self.assertEqual(rpc.call_args.args[1]["filter"]["escopo"],"DF")
        self.assertIn(self.citacao,texto)
        self.assertEqual(dados["backend_96"]["selecionados"],1)
        evento=dict(etapa="vetorial",**dados["backend_96"])
        m=ToolMessage(content=texto, name="consulta_vetorial",tool_call_id="z",artifact=dados)
        r=dict(status="aprovada",governanca_28={},id="x",final={"resposta":"«"+self.citacao+"»",
            "fontes":list(dados["fontes"])},producao_30={"modo":"SUPABASE","eventos":[evento]})
        def conferir():
            auditoria_30.vincular_entrega(r,[self.p,m])
            return r["producao_30"]["vinculos"]
        self.assertEqual(conferir(),[dict(fonte=1,trecho="id-local",citacao_literal=True)])
        nome = next(iter(dados["fontes"]))
        r["final"]["fontes"] = [nome+" — https://example.org/errada"]
        self.assertFalse(conferir())
        r["final"]["fontes"] = [nome+" — "+dados["fontes"][nome]]
        self.assertTrue(conferir()[0]["citacao_literal"])
        with redirect_stdout(io.StringIO()) as tela:
            auditoria_30.mostrar_resultado(r)
        self.assertIn("citação literal sim",tela.getvalue())
        r["final"]["resposta"]="«Outro conteúdo que não aparece na norma.»"
        self.assertFalse(conferir()[0]["citacao_literal"])
        r["final"]["fontes"]=[self.fonte]
        self.assertFalse(conferir())
        r["final"]["fontes"]=list(dados["fontes"])
        r["status"]="retida"
        self.assertFalse(conferir())
        r["status"]="aprovada"
        evento["versao"]="2"*64
        self.assertFalse(conferir())
        self.assertNotIn(self.citacao,json.dumps(r["producao_30"],ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
