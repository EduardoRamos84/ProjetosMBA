"""Diagnóstico do Bloco 32. Sem contato com APIs, inclusive nos testes do SDK."""
import json
import os
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4
from langchain_core.messages import AIMessage,HumanMessage,ToolMessage
from langchain_core.outputs import ChatGeneration,LLMResult
from langsmith import Client
from v140 import observacao_32 as obs
from v140.escopo_normativo import retomar_dispositivo,artigos_da_pergunta,destino_normativo
from v140.validacao.laboratorio_32 import simular
from v140.validacao.verificar_escopo_110 import PERGUNTA

class Contexto(TestCase):
    def setUp(self):
        self.p="E qual é a base de cálculo desse limite? Repita apenas o trecho que a identifica e cite a fonte."
        self.h=[HumanMessage(content=PERGUNTA),ToolMessage(name="consulta_vetorial",tool_call_id="1",content="registro",artifact={"fontes":{"item":"https://exemplo.invalid/a"}}),
                AIMessage(content=json.dumps({"resposta":"texto de ensaio","fontes":["https://exemplo.invalid/a"]}))]
    def test_df(self):
        self.assertEqual(destino_normativo(self.p),"União")
        x=retomar_dispositivo(self.p,self.h)
        self.assertEqual(destino_normativo(x),"Distrito Federal")
        self.assertEqual(artigos_da_pergunta(x),[("lei complementar 932/2017","48")])
        self.assertNotIn("texto de ensaio",x)
    def test_troca(self):
        for texto in ["E esse limite em Luziânia/GO?", "E esse limite em Piracicaba?", "E esse limite na lei federal?", "E esse limite no art. 2º da LC 55/2000?", "O que é RPPS?", "E esse limite no RGPS?"]:
            self.assertEqual(retomar_dispositivo(texto,self.h),texto)
    def test_prova(self):
        for h in [[],self.h[:1],self.h[1:],self.h[:2],self.h+[HumanMessage(content="Outro assunto")]]:
            self.assertEqual(retomar_dispositivo(self.p,h),self.p)
        self.h[1].artifact={"retida_28":True}
        self.assertEqual(retomar_dispositivo(self.p,self.h),self.p)
    def test_outra_norma(self):
        self.h[0]=HumanMessage(content="Em Piracicaba/SP, qual o limite no art. 13 da Lei Complementar 55/2020?")
        x=retomar_dispositivo(self.p,self.h)
        self.assertEqual(destino_normativo(x),"Piracicaba/SP")
        self.assertEqual(artigos_da_pergunta(x),[("lei complementar 55/2020","13")])

class Controle(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p=Path(tmp.name)
        self.s=StringIO()
        rd=redirect_stdout(self.s)
        rd.__enter__()
        self.addCleanup(rd.__exit__,None,None,None)
    def test_local(self):
        with patch.object(obs,"cliente",side_effect=AssertionError("LangSmith desligado")):
            d=simular(True,obs.opcoes(),self.p)
            e=simular(False,obs.opcoes(),self.p)
        self.assertEqual(len(obs.ler(self.p)),2)
        self.assertTrue(any(x["tipo"]=="tool" and x["estado"]=="erro" for x in d["spans"]))
        self.assertFalse([x for x in e["spans"] if x["estado"]!="ok"])
        self.assertNotEqual(e["trace_id"],d["trace_id"])
    def test_tokens(self):
        t=obs.LocalSpanTracer()
        rid=uuid4()
        t.on_chat_model_start({},[["pergunta privada"]],run_id=rid,metadata={"ls_model_name":"modelo_exemplo"})
        m=AIMessage(content="resposta privada",usage_metadata={"input_tokens":8,"output_tokens":5,"total_tokens":13})
        t.on_llm_end(LLMResult(generations=[[ChatGeneration(message=m)]]),run_id=rid)
        x=t.pacote()
        self.assertEqual(x["spans"][0]["tokens"],13)
        self.assertNotIn("privada",json.dumps(x))
    def test_sdk_sem_rede(self):
        from requests import Response
        vistos=[]
        class Servico:
            def __call__(self,req,**kw):
                r=Response()
                r.status_code=200
                r.request=req
                r.url=req.url
                body=req.body or "{}"
                if req.url.endswith("/runs/batch"):
                    vistos.extend(json.loads(body)["post"])
                    data={}
                elif "/sessions" in req.url:
                    data=[dict(id=str(uuid4()),reference_dataset_id=None,start_time="2026-12-19T00:00:00Z",name=obs.PROJETO,tenant_id=str(uuid4()))]
                elif "/runs/query" in req.url:
                    data={"runs":vistos}
                elif "/info" in req.url:data={"version":"0.16.2"}
                else:raise AssertionError(req.url)
                r._content=json.dumps(data).encode()
                return r
        import httpx2 as httpx
        async def resposta(client,request,*a,**kw):
            if request.url.path.endswith("/runs/query"):
                corpo=json.loads(request.content)
                self.assertEqual(corpo["trace_id"],vistos[0]["trace_id"])
                data={"items":[dict(r,parent_run_ids=[r["parent_run_id"]] if "parent_run_id" in r else []) for r in vistos]}
            elif request.url.path.endswith("/url"):data={"url":"https://exemplo.invalid/trace"}
            else:raise AssertionError(request.url.path)
            return httpx.Response(200,json=data,request=request)
        for local in (True,False):
            vistos.clear()
            with patch.dict(os.environ,{"LANGSMITH_API_KEY":"chave-ficticia-teste"}),patch("requests.Session.send",side_effect=Servico()),patch.object(httpx.AsyncClient,"send",resposta),patch("socket.socket.connect",side_effect=AssertionError("rede")):
                op=obs.opcoes(local,True)
                d=simular(True,op,self.p)
                if d["remoto"]!="confirmado":obs.consultar_remoto(op["cliente"],d,1)
                self.assertEqual(d["remoto"],"confirmado",str([list(v.keys()) for v in vistos[:1]]))
                self.assertEqual(len(vistos),d["quantidade"])
                self.assertNotIn("chave-ficticia",str(vistos))
                self.assertTrue(all(v["session_name"]==obs.PROJETO and not v.get("inputs") for v in vistos))
                self.assertTrue(any(x["run_type"]=="tool" and x["error"]=="TimeoutError" for x in vistos))
                self.assertTrue(all(x["trace_id"]==d["trace_id"] for x in vistos))
                recibo=obs.ler(self.p,trace_id=d["trace_id"])[0]
                self.assertEqual("spans" in recibo,local)
                with patch.object(obs,"cliente",return_value=op["cliente"]):
                    obs.analisar([recibo],True,True)
                self.assertIn("Falha na ferramenta · consultar_supabase",self.s.getvalue())
                from v140.validacao.exportar_32 import exportar
                with patch.object(obs,"__file__",str(self.p.parent/"v140/observacao_32.py")), \
                     patch.object(obs,"ler",return_value=[recibo]),patch.object(obs,"cliente",return_value=op["cliente"]):
                    e=exportar(gravar=False)[0]
                self.assertEqual(e["releitura_sdk"],"confirmada")
                self.assertEqual(e["langsmith"]["recebidos"],d["quantidade"])
                self.assertEqual(len(vistos),d["quantidade"])
                self.assertNotIn("chave-ficticia",json.dumps(e))
                self.assertIn("TimeoutError",str(e["diagnostico"]))
    def test_indisponivel(self):
        def falhou(**kw):raise TimeoutError("erro sigiloso")
        d=simular(False,{"local":True,"cliente":SimpleNamespace(batch_ingest_runs=falhou),"projeto":"demo"},self.p)
        self.assertEqual(d["estado"],"ok")
        self.assertIn("sem confirmação",d["remoto"])
        self.assertNotIn("sigiloso",str(obs.ler(self.p)))
    def test_chave(self):
        with patch.dict(os.environ,{"LANGSMITH_API_KEY":""}):
            with self.assertRaises(RuntimeError):obs.opcoes(True,True)
    def test_celulas(self):
        n=json.loads(next(Path(__file__).parent.glob("*ipynb")).read_text())
        ns={"Path":Path}
        with patch.object(obs,"__file__",str(self.p/"observacao_32.py")):
            for c in n["cells"]:
                if c["id"].startswith("lab32") and c["cell_type"]=="code":
                    exec("".join(c["source"]),ns)
        self.assertEqual(len(ns["ensaios_32"]),2)
