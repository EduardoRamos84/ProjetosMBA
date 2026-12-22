"""Testes da 32K com dados sintéticos, sem rede nem gravação na conversa do aluno."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from hashlib import sha256
from unittest.mock import patch
from uuid import uuid4
from v140 import painel_32 as p, observacao_32 as obs
from v140.validacao import exportar_32 as ex


class Painel(unittest.TestCase):
    def setUp(self):
        pasta=tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base=Path(pasta.name)/"v140"
        self.base.mkdir()
        self.nome="sessao"
        self.d=dict(caso="agente_previdenciario",local=True,trace_id=str(uuid4()),turno=1,
            inicio_utc="2026-12-19T12:00:00+00:00",estado="parcial",ms=100,pedido="p1",
            conversa_id=sha256(b"sessao").hexdigest(),remoto="desligado",
            spans=[dict(id=str(uuid4()),pai=None,tipo="chain",nome="grafo_previdenciario",
                        inicio=0,ms=95,estado="ok",tokens=0,**{"in":0,"out":0})],
            marcas=[dict(etapa="entrega",fontes=0,estado="parcial")])
        self.t=dict(id="p1",turno=1,thread="cooperacao_31I_sessao",pergunta="Pergunta restrita",
                    triagem=dict(requer_esclarecimento=True),
                    final=dict(resposta="email@exemplo.com </script><img src=x> 123.456.789-00",fontes=["Fonte original"]),
                    producao_30=dict(eventos=[dict(etapa="web",falha_tipo="ConnectTimeout")]))
    def gravar(self,v="v140",ok=True):
        pasta=self.base.parent/"conversas"/v/"openai"
        if v=="v140":pasta=pasta/"bloco_31"
        pasta.mkdir(parents=True)
        arq=pasta/"cooperacao_31I_sessao.sqlite"
        x=json.dumps(self.t)
        with closing(sqlite3.connect(arq)) as db:
            db.execute("create table auditoria_21(id text primary key,conteudo text,digest text)")
            db.execute("insert into auditoria_21 values(?,?,?)",("p1",x,sha256(x.encode()).hexdigest() if ok else "inválido"))
            db.commit()
        return arq
    def painel(self,**kw):
        with patch.object(obs,"cliente",side_effect=AssertionError("SDK")):
            return p.preparar_painel(self.base,[self.d],"v140",conversa=self.nome,**kw)
    def test_modo_tecnico(self):
        f=self.gravar()
        antes=f.read_bytes()
        resultado=self.painel()
        self.assertTrue(resultado["itens"][0]["esclarecer"])
        self.assertEqual(resultado["itens"][0]["web"][0]["falha_web"],"prazo")
        for x in ("Pergunta restrita","Fonte original","exemplo.com","sessao"):
            self.assertNotIn(x,json.dumps(resultado))
        self.assertEqual(antes,f.read_bytes())
    def test_texto_e_isolamento(self):
        self.gravar()
        html=p.html_painel(self.painel(textos=True))
        self.assertIn('sandbox="allow-scripts"',html)
        self.assertIn("Pergunta restrita",html)
        for x in ("email@exemplo.com","123.456.789-00","&lt;img src=x","allow-same-origin"):
            self.assertNotIn(x,html)
    def test_banco_ausente(self):
        self.assertFalse(self.painel(textos=True)["itens"][0]["audit"])
        self.assertFalse((self.base.parent/"conversas").exists())
    def test_linha_divergente(self):
        self.gravar(ok=False)
        self.assertFalse(self.painel(textos=True)["itens"][0]["audit"])
    def test_turno_divergente(self):
        self.gravar()
        self.d["turno"]=2
        self.assertFalse(self.painel(textos=True)["itens"][0]["audit"])
    def test_recibo_nao_cria_etapas(self):
        self.d["local"]=False
        self.assertFalse(self.painel()["itens"])
    def test_comparacao_nomeada(self):
        self.gravar()
        self.gravar("v106")
        log=self.base.parent/"v106/logs"
        log.mkdir(parents=True)
        (log/"trace32_amostra.json").write_text(json.dumps(dict(self.d,trace_id=str(uuid4()))))
        a,b=self.painel(comparar="v106",outra_conversa=self.nome)["itens"]
        self.assertIsNotNone(a["par"])
        self.assertEqual(a["par"],b["par"])
        self.assertNotEqual(a["grupo"],b["grupo"])
        self.assertEqual(b["sdk"],"sem releitura")
    def test_filtro_vazio_e_versao(self):
        self.assertFalse(p.preparar_painel(self.base,[],"v140")["itens"])
        with self.assertRaises(ValueError):
            p.preparar_painel(self.base,[],"../")
    def test_marcos_e_diagnostico(self):
        self.t["final"]["fontes"]=[]
        tracer=obs.LocalSpanTracer()
        token=obs.ATIVO.set(tracer)
        try:
            obs.registrar_auditoria(self.t)
        finally:
            obs.ATIVO.reset(token)
        marcos=ex.marcas(tracer.pacote()["marcas"])
        resultado=" ".join(ex.diagnosticar([],marcos))
        self.assertIn("esclarecimento",resultado)
        self.assertIn("prazo",resultado)
        self.assertNotIn("Entrega sem fonte",resultado)
        self.assertNotIn("Pergunta",json.dumps(marcos))
    def test_fora_da_base(self):
        resultado=ex.diagnosticar([], [{"etapa":"vetorial","selecionados":0,"usado":"fora do recorte"}])
        self.assertIn("fora do recorte",resultado[0])
        self.assertEqual(len(resultado),1)
