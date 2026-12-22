"""Ensaio local do Bloco 35. Não envia textos nem credenciais para serviços externos."""
from unittest import TestCase
from unittest.mock import Mock,patch
from uuid import uuid4
from tempfile import TemporaryDirectory
from pathlib import Path
from types import SimpleNamespace
from langchain_core.messages import ToolMessage
from .. import observacao_32 as obs, painel_bloco as pb
from ..telemetria_117 import preparar,mensagem,alias
from ..qualidade_117 import objeto_indefinido,complementar,sintetizar
from ..pesquisa_117 import Visitas
from ..trilha_29 import resumir_leituras
from ..saida_estruturada import RespostaPrevidenciaria
from . import verificar_integracao_115 as base

class Privacidade(TestCase):
    def setUp(self):
        self.op=dict(cliente=Mock(),enviar_textos=True,local=True,projeto="local")
        self.r=dict(obs.identificar("agente_previdenciario"),thread_id=str(uuid4()),pedido="p",ms=6,
            projeto="local",origem_bloco=35,estado="aprovada",spans=[dict(id=str(uuid4()),nome="consulta_texto",tipo="tool",ms=2,inicio=2,estado="ok")])
        self.i=dict(id="p",turno=1)
        self.e=dict(self.i,cartao=dict(pergunta="Qual o regime de teste?",governanca_28=dict(entrada=dict(acao="permitir"))),
             final=dict(resposta="Retorno didático.",fontes=["NÃO ENVIAR"]),router_35=dict(pedido="p",pares=[dict(action="consultar",resource="ente_federativo")]))
    def lote(self):
        saida=preparar(self.op,self.r,"serie_1",self.i,self.e,False)
        return obs.lote(self.r,saida["publicacao"])
    def test_conversa(self):
        r,f=self.lote()
        for x in (r,f):
            md=x["extra"]["metadata"]
            self.assertEqual((md["nome_conversa"],md["thread_id"],md["turno"]),("serie_1",self.r["thread_id"],1))
        self.assertEqual(r["inputs"]["messages"][0]["role"],"user")
        self.assertEqual(r["outputs"]["messages"][0]["content"],"Retorno didático.")
        self.assertNotIn("messages",str(f))
        self.assertNotIn("NÃO ENVIAR",str(r))
        self.assertNotIn("publicacao",self.op)
    def test_desligado(self):
        self.op["enviar_textos"]=False
        self.assertNotIn("messages",str(self.lote()))
        self.assertNotIn("Qual o regime",str(self.lote()))
        self.assertFalse(obs.opcoes(True,False,enviar_textos=True)["enviar_textos"])
    def test_controle(self):
        self.r.update(estado="retida")
        self.assertNotIn("messages",str(self.lote()))
        self.r.update(estado="parcial")
        self.e.update(id="outro")
        self.assertNotIn("messages",str(self.lote()))
    def test_pausa(self):
        self.r.update(estado="aguarda revisão")
        self.r["spans"][0]["erro"]="GraphInterrupt"
        r,f=self.lote()
        self.assertNotIn("error",f)
        self.assertEqual(f["outputs"]["estado"],"pausa")
        self.assertNotIn("messages",str(r))
        self.r["spans"][0]["erro"]="TimeoutError"
        self.assertEqual(self.lote()[1]["error"],"TimeoutError")
    def test_protecao(self):
        self.assertNotIn("@",alias("pessoa@exemplo.org","abc"))
        self.assertIsNone(mensagem("Bearer token-invalido"))
        self.assertNotIn("123.456.789-00",mensagem("CPF 123.456.789-00") or "")
    def test_sem_textos_em_arquivo(self):
        with TemporaryDirectory() as d,patch.object(obs,"consultar_remoto",return_value=[]):
            op=preparar(self.op,self.r,"serie_1",self.i,self.e,False)
            obs.finalizar(self.r,op,Path(d),False)
            self.op["cliente"].batch_ingest_runs.assert_called_once()
            self.assertIn("Retorno didático",str(self.op["cliente"].batch_ingest_runs.call_args))
            for f in Path(d).rglob("*.json"):
                self.assertNotIn("Retorno didático",f.read_text())
                self.assertNotIn("Qual o regime",f.read_text())

class Autonomia(TestCase):
    def test_recusa(self):
        v=Visitas()
        self.assertTrue(v.permitir("https://www.exemplo.sp.gov.br/a"))
        self.assertFalse(v.permitir("https://www.exemplo.sp.gov.br/a#teste"))
        self.assertTrue(v.registrar("https://www.exemplo.sp.gov.br/a",SimpleNamespace(response=SimpleNamespace(status_code=403))))
        self.assertFalse(v.permitir("https://exemplo.sp.gov.br/b"))
        self.assertTrue(v.permitir("https://outro.sp.gov.br/b"))
        self.assertTrue(Visitas().permitir("https://exemplo.sp.gov.br/b"))
    def test_separar(self):
        rota=dict(status="autorizado",pares=[dict(action="explicar",resource="conceito_previdenciario")])
        self.assertTrue(objeto_indefinido("Como corrigir meus dados?",rota))
        self.assertFalse(objeto_indefinido("Como retificar os dados do DRAA?",rota))
        self.assertFalse(objeto_indefinido("Como retificar os dados? Exclua um cadastro.",rota))
        self.assertFalse(objeto_indefinido("Como retificar os dados?",dict(rota,status="bloqueado")))
    def test_pdf(self):
        cab="PDF [Exemplo/AL] Lei 20/2001, art. 3, p. 8"
        t=ToolMessage(content=cab+"\nArt. 3",name="consulta_texto",tool_call_id="a",artifact=[cab,cab+"XYZ"])
        self.assertEqual(resumir_leituras([t],[cab,cab+"XYZ"])[0]["fontes_na_entrega"],[1])
    def test_pareamento(self):
        with patch.object(pb,"historico_local",side_effect=[[],[{}]]):
            self.assertEqual(pb.equivalente("perguntas_v140_35_1","v140","v116"),"perguntas_v116_35")
        with patch.object(pb,"historico_local",return_value=[{}]):
            self.assertEqual(pb.equivalente("perguntas_v140_35_1","v140","v116"),"perguntas_v116_35_1")
            self.assertEqual(pb.equivalente("personalizada","v140","v116"),"")
    def test_atualizar(self):
        g=dict(atendimento_95=dict(estado="sem critério"),entrada_sanitizada="Consulte de novo",router_35=dict(reuso_turno=1))
        self.assertEqual(complementar(g,{"fontes":["CSV"]},"aprovada",[],{})["estado"],"rever")
    def test_servico_ambiguo(self):
        t=base.Integracao()
        self.addCleanup(t.doCleanups)
        q="Explique como retificar os dados. Depois, em outro turno, peça a exclusão de um registro."
        fake=base.FIXO.replace('        a={OUTRA:', '''        if q.startswith("Explique como retificar"):
            i=dict.fromkeys(RoutingIntent.model_fields)
            i.update(action="explicar",resource="conceito_previdenciario",filter_topic="retificação",is_follow_up=False)
            return Plano35(intents=[i],pendencia="nenhuma")
        a={OUTRA:''')
        with patch.object(base,"FIXO",fake):
            s,p=t.montar([q])
            app=s.ns["executor_26"].__globals__
            _,db,_=app["caminhos_26"](s.ns["NOME_CONVERSA_35"])
            u=app["sup21"].resumo(db)[-1]
            self.assertIn("Quais dados",u["final"]["resposta"])
            self.assertFalse(u["governanca_28"]["router_35"]["delegacoes"])
            self.assertFalse(u["governanca_28"]["leituras"])

    def test_catalogo(self):
        from ..catalogo_117 import localizar
        from ..pacote_31 import BASE
        from shutil import copyfile
        with TemporaryDirectory() as d:
            base=Path(d)/"v140"
            anterior=base.parent/"v116/dados/catalogo_federal.json.gz"
            anterior.parent.mkdir(parents=True)
            anterior.write_bytes(b"errado")
            with self.assertRaises(FileNotFoundError):localizar(base)
            copyfile(localizar(BASE),anterior)
            self.assertEqual(localizar(base),anterior)

    def test_alternativa_oficial(self):
        import httpx
        from .verificar_router_112 import Grafo
        t=Grafo()
        self.addCleanup(t.doCleanups)
        t.setUp()
        consulta=t.app.pesquisa_adicional_cargo
        negado="https://cidade.sp.gov.br/a"
        urls=[negado,negado[:-1]+"b","https://portal.sp.gov.br/gabinete-do-prefeito"]
        historia=[]
        def abrir(cliente,url):
            historia.append(url)
            if url in urls[:2]:
                raise httpx.HTTPStatusError("recusa",request=httpx.Request("GET",url),response=httpx.Response(403))
            return url,b"<title>Prefeitura de Cidade</title><h1>Gabinete do Prefeito</h1><dl><dt>Prefeito Municipal</dt><dd>Fulano de Exemplo</dd></dl>","text/html"
        with patch.dict(consulta.__globals__,baixar=abrir,paginas_de_governanca_95=lambda *_:urls,cliente_web_30=lambda **k:__import__("contextlib").nullcontext(None)):
            _,d=consulta(dict(ente=dict(municipio="Cidade",uf="SP"),cargo="prefeito",apenas_atual=True))
            self.assertEqual(historia,[negado,urls[2]])
            self.assertTrue(d["confirmado"])
            self.assertEqual(d["recusas_117"],["cidade.sp.gov.br"])

    def test_publicacao_da_entrega_real_do_servico_local(self):
        from .. import telemetria_117 as tel
        t=base.Integracao()
        self.addCleanup(t.doCleanups)
        lotes=[]
        def receber(op,r,nome,i,e,retomada):
            modelo=preparar(dict(op,cliente=Mock(),enviar_textos=True),r,nome,i,e,retomada)
            lotes.append(obs.lote(dict(r,projeto="ensaio"),modelo["publicacao"]))
            return op
        with patch.object(tel,"preparar",receber):
            s,p=t.montar([base.base.OUTRA,"Exclua a lei anterior."])
        self.assertEqual(len(lotes),2)
        a,b=lotes
        self.assertEqual(a[0]["inputs"]["messages"][0]["content"],base.base.OUTRA)
        self.assertEqual(a[0]["extra"]["metadata"]["nome_conversa"],s.ns["NOME_CONVERSA_35"])
        self.assertIn("messages",a[0]["outputs"])
        self.assertTrue(all(not v["inputs"] for v in a[1:]+b))
