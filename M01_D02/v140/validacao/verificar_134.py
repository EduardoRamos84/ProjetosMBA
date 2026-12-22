"""Controles independentes dos dados privados de execução."""
from unittest import TestCase
from copy import deepcopy
from .laboratorio_133 import amostra
from .. import evidencias_134 as e
from ..qualidade import valor_regime
from ..conciliacao_131 import confirmar_regime,contradicao
from ..padroes_41 import executar

class Qualidade134(TestCase):
    def test_igualdade_das_duas_apresentacoes(self):
        d=amostra()
        alvo=executar(d)["alvo"]
        self.assertTrue(alvo)
        for nomes in ("Previdenciário e Financeiro","Financeiro e Previdenciário"):
            t=d["extrato"].replace("Categoria: Ente.","Categoria: Todas.").replace("Previdenciário\nPlano Financeiro",nomes)
            for f in ("LangGraph","LangChain LCEL"):
                out=executar(dict(d,extrato=t),f)
                self.assertEqual(out["alvo"],alvo)
                self.assertEqual(len(out["rota"]),6)

    def test_cabecalhos_nao_confiaveis(self):
        d=amostra()
        for nome in ("Financeiro e Financeiro","Financeiro e Outro","Financeiro e Previdenciário\nPlano Financeiro","Financeiro","Financeiro e Previdenciário\nPlano Militar"):
            t=d["extrato"].replace("Previdenciário\nPlano Financeiro",nome)
            self.assertIsNone(executar(dict(d,extrato=t))["alvo"])

    def test_uma_base_e_uma_identidade(self):
        d=amostra()
        for extrato in (d["extrato"]*2,d["extrato"]+"\n  Plano Financeiro: outra base",d["extrato"].replace("Categoria: Ente.","Categoria: Ativos.")):
            self.assertIsNone(executar(dict(d,extrato=extrato))["alvo"])

    def test_dois_recursos_so_no_mesmo_objeto(self):
        itens=[dict(action=a,resource=b,filter_topic="Contribuição patronal",filter_period="2025") for a,b in
            [("pesquisar","legislacao"),("comparar","dispositivo_legal"),("consultar","declaracao_previdenciaria")]]
        self.assertTrue(e.mesmo_objeto(itens[:2],itens))
        for campo,v in (("filter_period","2021"),("filter_topic","patronal suplementar"),("filter_topic","pensão"),("resource","legislacao")):
            d=deepcopy(itens)
            d[1][campo]=v
            self.assertFalse(e.mesmo_objeto(d[:2],d))

    def test_equivalencia_regime_exige_data(self):
        valor="RPPS desde 15/01/2018, sem data final cadastrada."
        fato=dict(assunto="regime",referencia="2018-01-15",valor=valor,trecho=valor)
        self.assertEqual(valor_regime(fato).lower(),"rpps")
        for alteracao in (dict(referencia="2019-01-15"),dict(trecho="Outro"),dict(assunto="custeio")):
            self.assertEqual(valor_regime({**fato,**alteracao}),valor)

    def test_nao_reconciliar_nem_data_nem_sigla_incompativel(self):
        t="Regime previdenciário: não foi possível identificar sem consulta a fontes oficiais."
        v="RPPS desde 15/01/2018."
        self.assertNotEqual(confirmar_regime(t,v,v),t)
        for outro in ("RGPS desde 15/01/2018.","RPPS desde 01/01/2017.","sem prova"):
            self.assertEqual(confirmar_regime(t,v,outro),t)

    def test_limite_temporal_nao_e_prova_do_texto(self):
        for s in ("falta prova de que a base declarada corresponde a base legal do art. 5",
                  "a vigencia juridica do art. 5 nao foi verificada"):
            self.assertTrue(e.alcance_distinto(s))
        for s in ("falta prova da base e do texto do art. 5", "a vigencia juridica e incerta e o artigo esta incompleto",
                  "falta prova da base e o trecho nao corresponde", "falta confirmar a correspondencia do dispositivo"):
            self.assertFalse(e.alcance_distinto(s))

    def test_mantem_bloqueio_sem_prova(self):
        self.assertTrue(contradicao({"resposta":"Contribuição patronal: não foi possível consultar. · Total de 12%."}))
        self.assertTrue(contradicao({"resposta":"Regime: não foi possível identificar. · RPPS."}))

    def test_parecer_nao_pode_inventar_norma(self):
        from ..saida_estruturada import RespostaPrevidenciaria
        obj=RespostaPrevidenciaria.model_construct(resposta="Comparação numérica",fontes=[],limitacoes=["Falta prova de que o percentual declarado se refere ao exercício financeiro anterior."])
        self.assertIs(e.objeto_temporal({"fontes":{},"comparacao_taxa":obj.resposta},obj),obj)
