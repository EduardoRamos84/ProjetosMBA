"""Testes offline do Bloco 38, sem dados de credenciais e sem modelo."""
import unittest
from langchain_core.messages import AIMessage,HumanMessage,ToolMessage
from . import verificar_abertura_110 as base
from ..conciliacao_131 import (numero_recusado,contradicao,reter_incoerencia,extrair_taxas,
    confirmar_regime,PLANOS,TAXA,API)
from ..sintese_126 import extrato_cadastral
from ..saida_estruturada import RespostaPrevidenciaria

def mensagens():
    ano=2025
    ente=dict(municipio="Exemplo",uf="SP",cnpj="12345678901234")
    arg=dict(ente="Exemplo",uf="SP",tipo_consulta="draa",exercicio=ano,categoria="Ente")
    fonte="API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?nr_cnpj_entidade=12345678901234&dt_exercicio=2025"
    texto=("Exemplo/SP · CNPJ 12345678901234\nExercício consultado: 2025. Categoria: Ente.\n"
        "Envio selecionado: 2025-04-05 11:24:50\nPlano Financeiro\n  Componente — Taxa de Administração: 0,80%\n"
        "Plano Previdenciário\n  Componente — Taxa de Administração: 0,85%\nData da consulta: 30/06/2025.")
    obj=RespostaPrevidenciaria(regime="RPPS",assunto="Custeio e contribuições",resposta=texto,fontes=[fonte],limitacoes=[])
    return [HumanMessage("No DRAA de 2025 de Exemplo/SP, qual a taxa de administração por plano?"),
        AIMessage(content="",tool_calls=[dict(name=API,id="a",args=arg)]),
        ToolMessage(content=obj.model_dump_json(),name=API,tool_call_id="a",artifact=dict(ente=ente,exercicio=ano,
            categoria="Ente",fontes=[fonte],tipo_consulta="draa",origem_draa="API CADPREV"))]

class Conciliacao(unittest.TestCase):
    def test_api_sem_quadro(self):
        r=extrato_cadastral(mensagens())
        self.assertIn("Plano Financeiro · 0,80%",r.text)
        self.assertIn("Plano Previdenciário · 0,85%",r.text)
        self.assertEqual(r.response_metadata["extrato_131"],["a"])
    def test_isolamento(self):
        for chave,valor in [("retida_28",True),("exercicio",2024),("sem_evidencia",True),("so_pista",True),("categoria","Segurado"),("fontes",[])]:
            ms=mensagens()
            ms[-1].artifact[chave]=valor
            self.assertIsNone(extrato_cadastral(ms))
        ms=mensagens()
        self.assertIsNone(extrato_cadastral(ms+[ms[0]]))
    def test_conflito_estrutura_texto(self):
        ms=mensagens()
        ms[-1].artifact["quadro_api"]=dict(envio="2025-04-05T11:24:50",planos={p:{TAXA:["1.0"]} for p in PLANOS})
        self.assertIsNone(extrato_cadastral(ms))
    def test_pedido_adicional(self):
        for trecho in [" Compare com o limite."," Informe a vigência."," E a contribuição dos ativos?"," Compare com o CSV."]:
            ms=mensagens()
            ms[0].content+=trecho
            self.assertIsNone(extrato_cadastral(ms))
    def test_data_e_origem(self):
        for k,v in [("30/06/2025","31/02/2025"),("2025-04-05","2025-25-05"),("0,80%","110,80%"),("Plano Financeiro","Plano Previdenciário")]:
            ms=mensagens()
            ms[-1].content=ms[-1].text.replace(k,v)
            self.assertIsNone(extrato_cadastral(ms))
    def test_campo_confirmado(self):
        k="Regime previdenciário: não verificado."
        self.assertEqual(confirmar_regime(k,"Exemplo/SP · RPPS","O regime é RPPS."),"Regime previdenciário")
        self.assertEqual(confirmar_regime(k,"Exemplo/SP · RGPS","O regime é RPPS."),k)
        self.assertEqual(confirmar_regime(k,"RPPS","RPPS e RGPS"),k)
    def test_veto(self):
        final=dict(resposta="Plano Financeiro: não consigo confirmar o dado cadastral. · 0,80%.")
        r=dict(status="parcial",eventos=[{"data_payload":{}}],final=final);g={};d={}
        reter_incoerencia(r,g,d)
        self.assertEqual(r["status"],"retida")
        self.assertNotIn("0,80%",d["messages"][0].text)
        self.assertTrue(g.get("inconsistencia_131"))
        self.assertFalse(contradicao(dict(resposta="Vigência legal não confirmada. · Taxa declarada de 0,80%.")))
    def test_diagnostico(self):
        a=numero_recusado("Art. 12, exercício 2022, 1,5% e identificador 12345678901.",{"12","2022","1,5%","12345678901"})
        self.assertEqual([x["tipo"] for x in a],["artigo","ano","percentual","número protegido"])
        self.assertNotIn("12345678901",str(a))
    def test_conflito_real(self):
        t=base.Abertura()
        try:
            t.setUp()
            f=t.m.criar(38).valor_normalizado_19
            self.assertEqual(f("16,00% (Ente Federativo - Total)"),f("16%"))
            for v in ("16,1%","16% (suplementar)","16% (ativos)","16"):
                self.assertNotEqual(f("16%"),f(v))
        finally:t.doCleanups()

