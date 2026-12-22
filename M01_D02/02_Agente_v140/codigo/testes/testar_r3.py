"""Regressão da conversa com escolha de UF. Dados locais, nenhuma chamada paga."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
from unittest.mock import patch

from agente import Conversa, comando_sair
from ferramentas import memoria as m
from ferramentas.cadastro import indice
from preparar_base import preparar
from testes.testar_configuracao import FAKE
from testes.testar_interface import conferir
from testes.testar_memoria import tela, perguntar, simular, INICIO, PATRONAL

CNPJ='Qual é o CNPJ de Piracicaba/SP?'
MUDAR='e de Valenca?'


class ConversaR3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        preparar(verificar=True)

    def setUp(self):
        tmp=self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict(os.environ,{**FAKE,'LOCALAPPDATA':tmp}))
        self.enterContext(patch('configuracao.RAIZ',Path(tmp)))
        self.envio=self.enterContext(patch('agente.executar',side_effect=simular))
        self.c=Conversa()
        self.addCleanup(self.c.limpar)

    def local(self,q):
        return self.c.responder(q,'local',memoria_salva=m.ler())

    def test_01_pergunta_do_print(self):
        self.local(INICIO)
        self.local(PATRONAL)
        r=self.local(MUDAR)
        self.assertEqual(r['opcoes_uf'],['BA','RJ'])
        self.assertFalse(self.c.memoria)
        r=self.local('RJ')
        self.assertEqual(r['pergunta'],'RJ')
        self.assertEqual(r['contexto']['consulta'],'Qual é a contribuição patronal de Valença/RJ em 2026?')
        self.assertEqual(r['contexto']['pergunta_pendente'],MUDAR)
        self.assertEqual(r['contexto']['ano'],2026)
        self.assertEqual(r['contexto']['origem'],m.CONFIRMADA)
        self.assertEqual(r['status'],'consultada')
        self.assertIn('Valença/RJ',r['final']['resposta'])
        self.assertIn('14,50%',r['final']['resposta'])
        self.assertEqual(self.local('E o regime?')['contexto']['ente'],'Valença/RJ')
        self.envio.assert_not_called()

    def test_02_erros_e_grafia(self):
        for uf in ['rJ.', 'Valença/RJ', 'Rio de Janeiro','UF RJ']:
            self.local(CNPJ)
            self.local(MUDAR)
            self.assertIn('não é uma das opções',self.local('SP')['final']['resposta'])
            self.assertIn('opcoes_uf',self.local('ZZ'))
            r=self.local(uf)
            self.assertIn('29.076.130/0001-90',r['final']['resposta'])
            self.assertIsNone(self.c.escolha_uf)
        self.local('E de Valença?')
        self.assertIn('14.235.899/0001-36',self.local('Bahia')['final']['resposta'])

    def test_03_sem_assunto_nao_inventa(self):
        self.local(MUDAR)
        r=self.local('RJ')
        self.assertIn('Qual assunto',r['final']['resposta'])
        self.assertEqual(r['via'],'Confirmação')
        self.assertIn('29.076.130/0001-90',self.local('Qual o CNPJ?')['final']['resposta'])

    def test_04_trocar_e_cancelar(self):
        self.local(CNPJ)
        self.local(MUDAR)
        r=self.local('Qual o regime de Ibaté/SP?')
        self.assertEqual(r['contexto']['ente'],'Ibaté/SP')
        self.assertIsNone(self.c.escolha_uf)
        self.local(MUDAR)
        self.local('cancelar')
        self.assertIsNone(self.c.escolha_uf)
        self.assertNotIn('contexto',self.local('RJ'))
        self.assertFalse(self.c.memoria)

    def test_05_simulacao_de_transporte(self):
        for q in (INICIO,PATRONAL,MUDAR,'SP','rj'):
            r=self.c.responder(q,'online',autorizar=True,credenciais=FAKE)
        self.assertEqual([x.args[2] for x in self.envio.call_args_list],[1,2,3])
        self.assertEqual(self.envio.call_args.args[3],r['contexto']['consulta'])
        self.assertEqual(r['turno'],5)
        self.assertNotIn('Piracicaba',self.envio.call_args.args[3])
        self.assertIn('patronal de Valença/RJ em 2026',self.envio.call_args.args[3])
        self.assertFalse(m.caminho().exists())

    def test_06_referencia_separada(self):
        self.local(CNPJ)
        m.salvar(self.c.memoria)
        self.local(MUDAR)
        self.local('RJ')
        self.assertEqual(m.resumo(m.ler()),'Piracicaba/SP')
        self.assertEqual(m.resumo(self.c.memoria),'Valença/RJ')
        self.local(MUDAR)
        outra=Conversa()
        self.addCleanup(outra.limpar)
        self.assertNotIn('contexto',outra.responder('RJ','local',memoria_salva=m.ler()))
        self.assertTrue(self.c.escolha_uf)
        self.assertEqual(self.c.responder(' SAIR ','online')['status'],'encerrada')
        self.assertTrue(self.c.encerrada)
        self.assertFalse(self.c.historico or self.c.memoria or self.c.escolha_uf or self.c.dados.exists())
        self.assertFalse(self.c.perfil)
        self.assertEqual(m.resumo(m.ler()),'Piracicaba/SP')
        with self.assertRaises(ValueError):
            self.local('RJ')
        self.envio.assert_not_called()

    def test_07_sair_nao_dispara_consulta(self):
        for q in ('sair','SAIR!',' sair. ','/sair'):
            self.assertTrue(comando_sair(q))
        for q in ('Posso sair do RPPS?', 'sair do regime', 'como sair?', None):
            self.assertFalse(comando_sair(q))
        self.c.pausa={'pedido':'exemplo'}
        self.c.contexto_pausa=m.resolver(CNPJ,{}, {})
        self.c.responder('sair','online')
        self.assertIsNone(self.c.pausa)
        self.assertIsNone(self.c.contexto_pausa)
        self.envio.assert_not_called()

    def test_08_botoes_no_streamlit(self):
        t=tela(False)
        perguntar(t,CNPJ)
        t.button(key='gravar_memoria').click().run()
        perguntar(t,MUDAR)
        self.assertEqual(t.button(key='uf_RJ').label,'Valença/RJ')
        t.button(key='uf_RJ').click().run()
        conferir(t)
        c=t.session_state['sessao']
        self.assertEqual(c.historico[-1]['contexto']['ente'],'Valença/RJ')
        perguntar(t,MUDAR)
        t.button(key='encerrar').click().run()
        conferir(t)
        self.assertFalse(t.chat_input or c.historico or c.escolha_uf)
        from ferramentas.historico import retomar
        self.assertTrue(c.dados.exists() and retomar(c.uid).escolha_uf)
        self.assertEqual(t.title[0].value,'Conversa encerrada')
        t.button(key='reabrir').click().run()
        conferir(t)
        nova=t.session_state['sessao']
        self.addCleanup(nova.limpar)
        self.assertNotEqual(nova.nome,c.nome)
        self.assertFalse(nova.historico or nova.escolha_uf)
        self.assertEqual(perguntar(t,'Qual o CNPJ desse ente?')['contexto']['origem'],m.LONGA)
        self.assertEqual(m.resumo(nova.memoria),'Piracicaba/SP')
        self.envio.assert_not_called()

    def test_09_streamlit_online_simulado(self):
        t=tela(True)
        perguntar(t,CNPJ)
        perguntar(t,MUDAR)
        self.assertEqual(self.envio.call_count,1)
        r=perguntar(t,'RJ')
        self.assertEqual(r['contexto']['uf_confirmada'],'RJ')
        self.assertEqual(self.envio.call_args.args[3],'Qual é o CNPJ de Valença/RJ?')
        perguntar(t,MUDAR)
        t.session_state['acesso_temporario']=dict(FAKE)
        t.chat_input[0].set_value('sair').run()
        conferir(t)
        self.assertTrue(t.session_state['sessao'].encerrada)
        self.assertNotIn('acesso_temporario',t.session_state)
        self.assertFalse(t.chat_input)
        t.button(key='nova').click().run()
        conferir(t)
        self.addCleanup(t.session_state['sessao'].limpar)
        self.assertFalse(t.checkbox(key='autorizar').value)
        self.assertFalse(t.text_input(key='responsavel').value)
        self.assertTrue(t.chat_input[0].disabled)
        self.assertEqual(self.envio.call_count,2)

    def test_10_pedido_detalhado(self):
        exemplos=['Qual é a taxa de administração de Piracicaba/SP no DRAA de 2026 por plano?',
                  'Quem é o prefeito de Piracicaba/SP?',
                  'Qual o histórico do regime previdenciário de Piracicaba/SP?']
        for q in exemplos:
            a=m.resolver(q,{}, {})
            b=m.resolver(MUDAR,a.memoria,{})
            c=m.resolver('RJ',{}, {},b.escolha)
            self.assertEqual(c.consulta,q.replace('Piracicaba/SP','Valença/RJ'))

    def test_11_todas_as_escolhas_do_cadastro(self):
        total=0
        a=m.resolver(CNPJ,{}, {})
        for nome,opcoes in indice().items():
            if len(opcoes)<2 or len({x['uf'] for x in opcoes})!=len(opcoes):
                continue
            b=m.resolver('e de '+nome+'?',a.memoria,{})
            self.assertIsNotNone(b.escolha,nome)
            for x in opcoes:
                c=m.resolver(x['uf'],{}, {},b.escolha)
                self.assertEqual(c.origem,m.CONFIRMADA,(nome,x['uf'],c.aviso))
                self.assertEqual(c.memoria['alvo']['cnpj'],x['cnpj'])
                self.assertIn('CNPJ',c.consulta)
                total+=1
        print(total,'opções de UF em nomes repetidos conferidas no cadastro.')
        self.assertGreater(total,0)


if __name__=='__main__':
    unittest.main(verbosity=2)
