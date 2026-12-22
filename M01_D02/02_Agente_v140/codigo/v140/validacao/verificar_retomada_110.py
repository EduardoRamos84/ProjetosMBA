"""Regressão da 33.14. Todas as respostas do serviço são simuladas."""
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from uuid import uuid4
import asyncio,tempfile,unittest,json
from .verificar_avaliacao_110 import cliente
from . import recuperacao_33 as rec, experimento_33 as exp,dataset_33 as ds
from .. import avaliacao_33 as av

class Retomada(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.b=Path(t.name)/"v140";self.b.mkdir()
        self.cli=cliente()
        def alvo(c,v):
            return dict(final={"resposta":"teste controlado"},sinais={"tools":c["expected_trajectory"]},trace_id=str(uuid4()))
        self.lote=exp.experimentar(self.b,ds.CASOS[1:3],alvo)
        self.sono=patch("time.sleep").start()
        self.addCleanup(patch.stopall)
    def publicar(self):
        r=rec.publicar(self.b,self.cli,self.lote)
        self.cli.has_dataset.return_value=True
        return r
    def test_consulta_sem_dataset(self):
        with self.assertRaises(ValueError):rec.consultar(self.b,self.cli,self.lote)
        self.cli.create_dataset.assert_not_called()
        self.cli.create_project.assert_not_called()
        self.cli.create_run.assert_not_called()
    def test_sem_escrita(self):
        self.publicar()
        self.cli.reset_mock()
        r=rec.consultar(self.b,self.cli,self.lote)
        self.assertEqual(r["estado"],"confirmado")
        for x in ("create_dataset","create_examples","create_project","create_run","create_feedback"):
            getattr(self.cli,x).assert_not_called()
    def test_reler_ausente(self):
        ler=self.cli.read_run.side_effect
        def tardio(uid,**kw):
            if self.cli.read_run.call_count in (2,3):raise rec.LangSmithNotFoundError("atraso")
            return ler(uid,**kw)
        self.cli.read_run.side_effect=tardio
        r=self.publicar()
        self.assertEqual(r["runs"][0]["tentativas"],3)
        self.assertEqual(self.cli.create_run.call_count,4)
        self.assertEqual(r["estado"],"confirmado")
    def test_conteudo_divergente(self):
        self.publicar()
        ler=self.cli.read_run.side_effect
        def alterar(uid,**kw):
            r=ler(uid,**kw);r.outputs={"resposta":"divergente"}
            return r
        self.cli.read_run.side_effect=alterar
        self.cli.reset_mock()
        r=self.publicar()
        self.assertEqual(r["estado"],"parcial")
        self.assertEqual(r["runs"][0]["divergencias"],["outputs"])
        self.cli.create_run.assert_not_called()
        self.cli.create_feedback.assert_not_called()
    def test_erro_sanitizado(self):
        self.cli.create_run.side_effect=ValueError("Token ou material confidencial 3xSAMPLE")
        with self.assertRaises(ValueError):self.publicar()
        r=av.ler(self.b,"recibos")[0]
        self.assertEqual(r["runs"][0]["etapa"],"criar execução")
        self.assertNotIn("3xSAMPLE",json.dumps(r))
        self.assertEqual(r["confirmadas"],0)
    def test_nulo_opcional(self):
        self.publicar()
        ler=self.cli.read_run.side_effect
        def sem_nulo(uid,**kw):
            r=ler(uid,**kw);r.outputs.pop("falha",None);return r
        self.cli.read_run.side_effect=sem_nulo
        self.assertEqual(self.publicar()["estado"],"confirmado")
    def test_sdk_assincrono_em_notebook(self):
        class Canal:
            async def retrieve(self,uid,**kw):
                self.args=kw
                return NS(id=uid)
        class Cliente:
            runs=Canal()
        c=Cliente()
        async def celula():
            with rec.leitor(c) as ler:
                for i in range(2):
                    u=uuid4()
                    self.assertEqual(ler(u,uuid4(),datetime.now(timezone.utc)).id,str(u))
                    self.assertIn("REFERENCE_EXAMPLE_ID",c.runs.args["selects"])
        asyncio.run(celula())
    def test_retomar_nota_sem_reenviar_execucoes(self):
        self.publicar()
        ler=self.cli.list_feedback.side_effect
        def parcial(**kw):
            todos=ler(**kw)
            return todos[1:]
        self.cli.list_feedback.side_effect=parcial
        self.cli.reset_mock()
        r=rec.consultar(self.b,self.cli,self.lote)
        self.assertEqual(r["confirmadas"],4)
        self.assertEqual(r["estado"],"parcial")
        self.assertEqual(r["notas_esperadas"]-r["notas_confirmadas"],4)
        self.cli.create_feedback.assert_not_called()
        self.cli.create_run.assert_not_called()

