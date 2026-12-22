"""Testes de leitura, citação, recuperação, serialização e ciclo. Nenhuma chamada paga."""
import json,tempfile,unittest
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch, PropertyMock
from langsmith import Client
from requests import Response
from .. import avaliacao_33 as av, painel_33 as painel, provas_33 as pv
from . import experimento_33 as exp, dataset_33 as ds
from .verificar_avaliacao_110 import cliente

class Integracao109(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.b=Path(t.name)/"v140"
        self.b.mkdir()
    def lote(self):
        def alvo(c,v):return dict(final={"resposta":"Teste"},trace_id="trace-"+v,sinais={"tools":c["expected_trajectory"]})
        return exp.experimentar(self.b,ds.CASOS[1:3],alvo)
    def test_tipo_e_ordem_sdk(self):
        cli=cliente()
        gravar=cli.create_run.side_effect
        corpos=[]
        def http(metodo,url,**kw):
            self.assertEqual(metodo,"POST");self.assertTrue(url.endswith("/runs"))
            x=json.loads(kw["request_kwargs"]["data"])
            self.assertEqual(x["id"],x["trace_id"])
            self.assertRegex(x["dotted_order"],r"^\d{8}T\d{12}Z"+x['id']+"$")
            self.assertTrue(x["reference_example_id"])
            corpos.append(x)
            r=Response();r.status_code=200;r._content=b"{}"
            return r
        with patch.object(Client,"request_with_retries",side_effect=http),patch.object(Client,"_get_optional_tenant_id",return_value=None),patch.object(Client,"info",new_callable=PropertyMock,return_value=NS(instance_flags={})),patch("socket.socket.connect",side_effect=AssertionError("sem rede")):
            real=Client(api_url="http://localhost:1",api_key="teste",auto_batch_tracing=False,omit_traced_runtime_info=True)
            def serializar(**kw):
                real.create_run(**kw);gravar(**kw)
            cli.create_run.side_effect=serializar
            try:exp.publicar(self.b,cli,self.lote())
            finally:real.close()
        self.assertEqual(len(corpos),4)
    def test_interromper_e_retomar(self):
        cli=cliente();lote=self.lote()
        emitir=cli.create_feedback.side_effect
        def falhar(**kw):
            if cli.create_feedback.call_count==3:raise TimeoutError()
            return emitir(**kw)
        cli.create_feedback.side_effect=falhar
        with self.assertRaises(TimeoutError):exp.publicar(self.b,cli,lote)
        self.assertEqual(av.ler(self.b,"recibos")[0]["estado"],"parcial")
        cli.has_dataset.return_value=True
        recibo=exp.publicar(self.b,cli,lote)
        self.assertEqual(recibo["estado"],"confirmado")
        qtd=cli.create_feedback.call_count
        repetido=exp.publicar(self.b,cli,lote)
        self.assertTrue(all(r["reutilizado"] for r in repetido["runs"]))
        self.assertEqual(cli.create_run.call_count,4);self.assertEqual(cli.create_feedback.call_count,qtd)
    def test_falha_de_leitura(self):
        cli=cliente();cli.read_run.side_effect=TimeoutError()
        with self.assertRaises(TimeoutError):exp.publicar(self.b,cli,self.lote())
        cli.create_run.assert_not_called()
    def test_assinatura_e_origem(self):
        p=self.b.parent/"v108"/"logs"/"avaliacao_33"/"experimentos"
        p.mkdir(parents=True);(p/"falso.json").write_text("{}")
        with self.assertRaises(ValueError):exp.carregar(self.b,"v108")
        self.assertIsNone(exp.carregar(self.b,"v140"))
    def test_citacao_e_limite(self):
        q=dict(original_32="Qual a base de cálculo? Repita apenas o trecho.",retomou_32=True)
        trecho="das receitas próprias do exercício anterior"
        d=dict(artigo_validado_110=True,ferramenta="consulta_vetorial",fonte="F",
               trecho="Art. 9. A taxa será de 2% "+trecho+", sendo paga anualmente.")
        def obter():return pv.recortar_base(q,{"L1":d},[("Lei",9)])
        self.assertEqual(obter(),(trecho,"F"))
        d["artigo_validado_110"]=False;self.assertIsNone(obter())
        d["artigo_validado_110"]=True;q["atual"]=True;self.assertIsNone(obter())
        q["atual"]=False;d["trecho"]+=" A segunda taxa será de 3% das receitas."
        self.assertIsNone(obter())
        from ..saida_estruturada import RespostaPrevidenciaria
        trecho="«Um texto integral de dispositivo suficientemente longo."
        obj=RespostaPrevidenciaria.model_construct(resposta=trecho+"** **Art. 10.»")
        self.assertEqual(pv.limpar_limite(obj).resposta,trecho+"»")
    def test_prova_e_privacidade(self):
        t={"governanca_28":{"evidencias_95":[dict(estado="success",fontes_na_entrega=[1],
            prova_publica=dict(trecho="Campo público do cadastro. CPF 333.444.555-66"))]}}
        x=av.extrair(t)
        self.assertIn("Campo público",str(x));self.assertNotIn("333.444",str(x))
        t["governanca_28"]["evidencias_95"][0]["fontes_na_entrega"]=[]
        self.assertFalse(av.extrair(t)["trechos"])
        self.assertNotIn("</script><img",painel.html({"texto":"</script><img>"}))
    def test_revisao_e_vinculo(self):
        r=dict(pedido="abc",trace_id="t1",candidato=True,origem="v108")
        av.opinar(self.b,r,0,"Comentário sintético de regressão.")
        av.propor(self.b,r,ds.CASOS[1]["question"],"Referência revisada","Fonte")
        codigo=av.ler(self.b,"candidatos")[0]["id"]
        with self.assertRaises(ValueError):exp.promover(self.b,codigo,"cadastral","t","exigência","veto")
        lote=self.lote()
        with self.assertRaises(ValueError):exp.vincular(self.b,codigo,"DS-02",lote,"Produção")
        for i in range(2):
            obj=exp.vincular(self.b,codigo,"DS-02",lote,"Colab")
        self.assertEqual(obj["resultado"],"INCONCLUSIVO")
        self.assertEqual(len(av.ler(self.b,"ciclos")),1)
    def test_equipe(self):
        eventos=[dict(message_type="delegacao",data_payload=dict(tarefa=k)) for k in ("equipe_cadastral","cooperar")]
        s=exp.sinais(dict(eventos=eventos),dict(local=True,spans=[dict(inicio=0,tipo="tool",nome="teste",estado="ok")]))
        self.assertEqual(s["agents"],["equipe_cadastral"])
        self.assertIn("cooperar",s["etapas_delegadas"])
    def test_retomada_no_conferente_do_notebook(self):
        from .verificar_escopo_110 import Fluxo
        ctx=Fluxo()
        ctx.setUp()
        self.addCleanup(ctx.doCleanups)
        v=ctx.v
        q="E qual é a base de cálculo desse limite? Repita apenas o trecho que a identifica e cite a fonte."
        plano=dict(original_32=q,retomou_32=True,pergunta=q+" Referência do turno anterior · Distrito Federal, art. 12 da lei complementar 321/2017. Consulte o acervo vetorial.",
                   atual=False,pedir_web=False,consultas=[],ente_norma="Distrito Federal")
        trecho="das remunerações do trimestre anterior"
        doc=dict(ferramenta="consulta_vetorial",fonte="Documento de demonstração",artigo_validado_110=True,
                 trecho="Art. 11. Outro assunto. **Art. 12. O limite da taxa é de 1% "+trecho+", sendo cobrada a taxa em janeiro.** **Art. 13. Disposição seguinte.")
        parecer=v["ParecerGeral62"](regime="RPPS",assunto="Custeio e contribuições",completo=False,
                  afirmacoes=[],nova_busca="",pendencia="Falta confirmação.")
        with patch.dict(ctx.amb,conferente_62=Mock(invoke=Mock(return_value=parecer))):
            f=v["conferir_geral_62"]
            r=f(plano,{"L1":doc},ctx.cfg)
            self.assertEqual(r[1],["«"+trecho+"» [1]"])
            self.assertTrue(r[0].completo)
            self.assertEqual(r[2],[doc["fonte"]])
            doc["artigo_validado_110"]=False
            self.assertFalse(f(plano,{"L1":doc},ctx.cfg)[1])
