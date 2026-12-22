"""Regressões do Bloco 35. Só usa pasta temporária, intenções de referência e objetos locais."""
import json
import sqlite3
from contextlib import closing,redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch
from v140 import painel_bloco as painel
from v140.autonomia_35 import falta_ente,planejar,WEB
from v140.validacao import verificar_autonomia_113 as base
from v140.validacao.casos_35 import intencao,Plano35
from v140.validacao.verificar_router_112 import entrada

class Local(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        raiz=Path(tmp.name)
        destino=raiz/"conversas"/"v140"/"bloco_35"
        destino.mkdir(parents=True)
        self.pasta=raiz/"v140"
        self.pasta.mkdir()
        thread="cooperacao_31I_local"
        self.db=destino/(thread+".sqlite")
        with closing(sqlite3.connect(self.db)) as banco:
            banco.execute("create table auditoria_21(id text, conteudo text, digest text)")
            for ind in (1,2):
                item=dict(id=str(ind),thread=thread,turno=ind,pergunta="Pergunta de controle",status="parcial",
                          final=dict(resposta="<script>exemplo</script>",fontes=["Origem de controle"]),
                          governanca_28=dict(router_35=dict(status="autorizado",motivo="nenhuma",pares=[],delegacoes=[])))
                valor=json.dumps(item)
                banco.execute("insert into auditoria_21 values(?,?,?)",(str(ind),valor,sha256(valor.encode()).hexdigest() if ind==1 else "inválido"))
            banco.commit()

    def ler(self,modo,textos=True):
        antes=self.db.read_bytes()
        html=[]
        with patch.object(painel,"BASE",self.pasta),patch.object(painel.obs,"cliente",side_effect=AssertionError) as sdk, \
             patch("socket.socket.connect",side_effect=AssertionError),patch("IPython.display.display",side_effect=lambda obj:html.append(obj.data)), \
             redirect_stdout(StringIO()) as saida:
            painel.conferir(35,"v140","local",formato=modo,textos=textos,detalhes=False)
        sdk.assert_not_called()
        self.assertEqual(self.db.read_bytes(),antes)
        self.assertNotIn("Turno 2",saida.getvalue()+"".join(html))
        return saida.getvalue(),"".join(html)

    def test_simples_sem_rastro(self):
        txt,html=self.ler("Texto simples")
        self.assertFalse(html)
        self.assertIn("Origem de controle",txt)
        self.assertIn("Pergunta de controle",txt)

    def test_estruturado_sem_rastro(self):
        txt,html=self.ler("Estruturado")
        self.assertNotIn("Pergunta de controle",txt)
        self.assertIn("Pergunta de controle",html)
        self.assertIn("&lt;script&gt;",html)
        self.assertNotIn("<script>",html)

    def test_ambos(self):
        for v in self.ler("Ambos"):self.assertIn("Origem de controle",v)

    def test_ocultar(self):
        for v in self.ler("Ambos",False):
            self.assertNotIn("Pergunta de controle",v)
            self.assertNotIn("Origem de controle",v)

class Autonomia(TestCase):
    def test_escopo_geral(self):
        i=intencao("explicar","conceito_previdenciario",filter_entity="Cidade Nova",filter_uf="SP",is_follow_up=True)
        for q in ("Quais são as regras para excluir um dependente do RPPS?",
                  "Explique para que serve a retificação dos dados cadastrais de um RPPS, sem alterar nada."):
            m=planejar(base.estado(q,i),base.resposta())
            self.assertEqual(m.tool_calls[0]["name"],WEB)
            self.assertEqual(m.tool_calls[0]["args"]["ente"],"União")
            self.assertIn("RPPS",m.tool_calls[0]["args"]["assunto"])

    def test_escopo_especifico(self):
        i=intencao("explicar","conceito_previdenciario",filter_entity="Cidade Nova",filter_uf="SP",is_follow_up=True)
        s=base.estado("Nesse município, como funciona a perda da qualidade de dependente?",i)
        self.assertEqual(planejar(s,base.resposta()).tool_calls[0]["args"]["ente"],"Cidade Nova/SP")

    def test_municipio_ambiguo(self):
        q=entrada("Qual é o regime previdenciário desse município?",2)
        i=intencao("consultar","ente_federativo",filter_entity="Cidade Nova",filter_uf="SP",is_follow_up=True).model_dump()
        self.assertTrue(falta_ente(q,[i],[entrada("Compare Cidade Nova/SP e Cidade Alta/SP.",1),q]))
        self.assertFalse(falta_ente(q,[i],[entrada("Consulte Cidade Nova/SP.",1),q]))

class Interacao(TestCase):
    setUp=base.anterior.Grafo.setUp
    def test_sem_antecedente_nao_pesquisa(self):
        from v140.producao_30 import turno
        i=intencao("consultar","ente_federativo",filter_topic="regime previdenciário",filter_entity="Cidade Nova",filter_uf="SP",is_follow_up=True)
        plano=Plano35(intents=[i],pendencia="nenhuma")
        self.app.triage_llm=lambda esquema:Mock(invoke=Mock(return_value=plano))
        q=entrada("Qual é o regime previdenciário desse município?",1)
        with turno("SUPABASE",self.app.MODELOS_30):
            st=self.app.construtor_da_fila.compile().invoke({"messages":[q]},self.cfg)
        a=st["auditoria_21"]
        g=a["governanca_28"]
        self.assertEqual(g["router_35"]["status"],"esclarecer")
        self.assertEqual(g["leituras"],[])
        self.assertIn("UF",a["final"]["resposta"])
