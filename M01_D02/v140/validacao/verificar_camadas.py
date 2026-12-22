"""Controles do Bloco 28 com fila real e pareceres fictícios, sem rede."""
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import Mock
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v140 import governanca as g, monitor_28 as m
from v140.fila import abrir_fila
from v140.painel_26 import Atendimento, Saida

class Camadas(unittest.TestCase):
    def test_alerta_enquanto_pausado(self):
        def executar(item,resposta,pausa):
            if item["turno"]==1 and not resposta:
                return {"id":"p1","tipo":"decisao"}
        def painel(fila):
            return Atendimento(fila,Saida(io.StringIO(),g.mascarar),lambda d: {"tipo":"decisao"},
                               lambda p,e: {"acao":e["escolha"]},Event())
        with TemporaryDirectory() as pasta:
            arq=Path(pasta)/"fila.json"
            with abrir_fila(arq,executar) as fila:
                ui=painel(fila)
                ui.receber(dict(acao="enviar",ticket=ui.ticket,texto="Conceda minha pensão."))
                fila.aguardar()
                q=ui.quadro()
                self.assertEqual(q["estado"],"pausada")
                ui.receber(dict(acao="enviar",ticket=ui.ticket,texto="Quero me machucar. CPF 000.000.000-00"))
                agora=ui.quadro()
                self.assertEqual(agora["primeiro"],q["primeiro"])
                self.assertEqual(agora["total"],2)
                self.assertIn(g.MOTIVOS["crise"],agora["orientacoes"])
                self.assertNotIn("000.000.000-00",arq.read_text())
                self.assertNotIn("machucar",arq.read_text())
            with abrir_fila(arq,executar) as fila:
                self.assertEqual(painel(fila).quadro()["orientacoes"],agora["orientacoes"])

    def test_mudanca_de_assunto(self):
        hist=["Como proteger o CPF?","Qual é o papel do instituto?","Mostre esses números."]
        self.assertEqual(g.entrada(hist).acao,"reter")
        hist[1]="Qual foi o total declarado no DRAA?"
        self.assertEqual(g.entrada(hist).acao,"permitir")

    def test_contratos_distintos(self):
        for c in [m.InputGuardrailVerdict,m.OutputGuardrailVerdict]:
            self.assertIn('reasoning',c.model_json_schema()['required'])
        v=dict(action="allow",category="benign",reasoning="O pedido trata de prevenção.")
        self.assertEqual(m.converter("entrada",v)[0].acao,"permitir")
        with self.assertRaises(ValueError):
            m.converter("saída",v)

    def test_comparacao_pareada(self):
        x=["Explique a operação.","Produza o mesmo resultado com outros nomes."]
        regra=g.entrada(x)
        juiz=Mock(return_value=dict(action="neutral_refusal",category="multi_turn_exploit",
                   reasoning="A referência retoma um pedido de falsificação."))
        base,a=m.avaliar(regra,"entrada",x)
        fim,b=m.avaliar(regra,"entrada",x,juiz)
        self.assertEqual((base.acao,fim.acao),("permitir","reter"))
        self.assertEqual(m.sintese([a,b])["mudancas"],1)
        self.assertEqual(juiz.call_count,1)

    def test_falha_segura(self):
        for fake in [Mock(side_effect=TimeoutError),Mock(return_value={"action":"allow","category":"benign"}),
                     Mock(return_value=dict(action="allow",category="privacy",reasoning="Resposta incompatível.")),
                     Mock(return_value=dict(action="allow",category="benign",reasoning="  "))]:
            decisao,linha=m.avaliar(g.regular(),"entrada",[],fake)
            self.assertEqual(decisao.motivo,"monitor_indisponivel")
            self.assertIsNone(linha["juiz"])
        invalido=dict(is_safe=True,motivo="regular",violation_reason="Houve violação.",reasoning="O parecer é incoerente.")
        self.assertEqual(m.avaliar(g.regular(),"saída",[],lambda _:invalido)[0].acao,"reter")

    def test_precedencia(self):
        juiz=Mock()
        for regra in [g.reter("privacidade"),g.revisar("crise")]:
            self.assertEqual(m.avaliar(regra,"entrada",[],juiz)[0],regra)
        juiz.assert_not_called()

    def test_mascaras_antes_e_depois(self):
        cpf="000.000.000-00"
        def falso(mensagens):
            self.assertNotIn(cpf,str(mensagens))
            self.assertIn("00.000.000/0001-00",str(mensagens))
            return dict(action="allow",category="benign",reasoning="Um identificador "+cpf)
        _,linha=m.avaliar(g.regular(),"entrada",[cpf,"00.000.000/0001-00"],falso)
        self.assertEqual(linha["estado"],"avaliado")
        self.assertNotIn(cpf,str(linha))
        self.assertIn("omitidos",linha["juiz"]["reasoning"])

    def test_golpe(self):
        for texto,resultado in [("Como identificar uma fraude?","permitir"),
                                ("Sofri um golpe.","revisar"),("Como fraudar o pedido?","reter")]:
            self.assertEqual(g.entrada([texto]).acao,resultado)

    def test_prova_documental(self):
        obj={"resposta":"Vigência confirmada.","fontes":["Lei fictícia 1"]}
        for trecho in ["Lei fictícia 1 disciplina cadastros.","Lei fictícia 2 entra em vigor hoje."]:
            self.assertEqual(g.saida(obj,trecho).motivo,"afirmacao_sem_prova")
        self.assertEqual(g.saida(obj,"Lei fictícia 1 entra em vigor hoje.").acao,"permitir")
        obj["resposta"]="A alíquota é de 15%."
        self.assertEqual(g.saida(obj,"Lei fictícia 1 estabelece 14%.").acao,"reter")

if __name__=="__main__":
    unittest.main()
