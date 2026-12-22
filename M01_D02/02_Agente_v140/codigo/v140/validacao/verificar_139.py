"""Casos locais de aplicação da regra, prova documental e releitura do Bloco 41."""
from unittest import TestCase
from unittest.mock import patch
from .. import supervisao as sv, ligacao_41 as ponte
from ..escopo_139 import duvida_de_aplicacao

class Escopo(TestCase):
    base='A apuração não comprova a base legal do art. 73, que inclui diversas parcelas.'
    periodo='O período de apuração da taxa declarada não está comprovado. O exercício delimita a base do art. 73, não a vigência.'
    texto='«Art. 73. A contribuição é apurada sobre a base do exercício anterior.»'

    def considera(self,s,corpo=None,arts=None):
        return duvida_de_aplicacao(sv.chave(s),self.texto if corpo is None else corpo,{'73'} if arts is None else arts)

    def test_base_legal(self):
        self.assertTrue(self.considera(self.base))

    def test_periodo_em_voz_passiva(self):
        self.assertTrue(self.considera(self.periodo))

    def test_aplicacao_sem_ente_fixo(self):
        self.assertTrue(self.considera('O demonstrativo não confirma a base de cálculo prevista no artigo 182.',
            '«Artigo 182. A base considera as parcelas do período de apuração.»',{'182'}))

    def test_sem_trecho(self):
        for c in ('','Art. 73. A regra se aplica.', '«Art. 73.»','«Art. 73. Uma regra parcialmente transcrita […]»'):
            self.assertFalse(self.considera(self.base,c))

    def test_outra_unidade(self):
        for n in ('73-A','730','7','173'):
            self.assertFalse(self.considera(self.base,self.texto.replace('73',n)))

    def test_unidades_ambiguas(self):
        self.assertFalse(self.considera(self.base+' Ver também o art. 10.',arts={'10','73'}))
        self.assertFalse(self.considera(self.base,self.texto+self.texto))

    def test_contestacao_documental(self):
        for caso in ('Texto ausente.', 'Citação incompleta.', 'Transcrição inválida.', 'Passagem não confirmada.',
                     'Página incorreta.', 'Sem prova documental.', 'A origem diverge.', 'Teor incerto.',
                     'O dispositivo está truncado.', 'A redação não foi localizada.', 'Falta comprovar a autoria.'):
            with self.subTest(caso=caso):
                self.assertFalse(self.considera(self.base+' '+caso))

    def test_duas_negativas(self):
        self.assertFalse(self.considera(self.periodo+' Não há confirmação independente.'))

    def test_negativa_sobre_artigo(self):
        self.assertFalse(self.considera('O demonstrativo não comprova o art. 73 relativo à base.'))

    def test_preservar_ressalvas(self):
        avisos=[self.base,self.periodo]
        obj=sv.Resposta(assunto='Custeio e contribuições',regime='RPPS',resposta=self.texto,fontes=['Exemplo de leitura'],limitacoes=avisos)
        self.assertFalse(sv.lacunas_pedido_95('Verificar o art. 73',obj))
        self.assertEqual(obj.limitacoes,avisos)
        for x in ('Não foi localizado o texto do art. 73.','Falta prova do art. 73.'):
            self.assertTrue(sv.lacunas_pedido_95('Verificar o art. 73',obj.model_copy(update={'limitacoes':avisos+[x]})))

class Leitura(TestCase):
    def test_corrige_versao(self):
        self.assertEqual(ponte.selecionar_41('v137','perguntas_v138_40_1'),('v138','perguntas_v138_40_1'))

    def test_versao_antiga(self):
        self.assertEqual(ponte.selecionar_41('v138','perguntas_v137_40_2')[0],'v137')

    def test_versao_atual(self):
        self.assertEqual(ponte.selecionar_41('v138',' perguntas_v140_40_2 '),('v140','perguntas_v140_40_2'))

    def test_personalizada(self):
        self.assertEqual(ponte.selecionar_41('v134','meu lote v138'),('v134','meu lote v138'))

    def test_nao_trocar_bloco(self):
        for nome in ['perguntas_v138_36_1','perguntas_v888_40_1']:
            with self.assertRaises(ValueError):ponte.selecionar_41('v138',nome)

    def test_sem_busca_em_outras_pastas(self):
        with patch.object(ponte,'recuperar',return_value=None) as buscar,patch('builtins.print') as imp:
            self.assertIsNone(ponte.mostrar("v137","perguntas_v138_40_1",1))
            buscar.assert_called_once_with('v138','perguntas_v138_40_1',1)
            self.assertIn('v138',str(imp.call_args_list[0]))
