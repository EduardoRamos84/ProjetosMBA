"""Regressão do Streamlit R2. Sem CLI de produção, chaves ou registros pessoais."""
import os
import sqlite3
import tempfile
from unittest.mock import patch
import unittest

from agente import Conversa
from ferramentas import memoria as m
from ferramentas.cadastro import assuntos, indice, localizar, normal
from ferramentas.declaracao import pedido_estruturado
from preparar_base import preparar
from v140 import controle_turno

DF = (
    'O Distrito Federal tem segregação de massa em 2026?',
    'Qual o valor da alíquota da taxa de administração?',
    'E qual é a contribuição dos servidores ativos?',
    'Qual era o ente federativo que estávamos analisando?',
    'E qual é o CNPJ desse ente?',
)
PIRACICABA = ('Qual o regime previdenciário de Piracicaba/SP?',
              'E a contribuição patronal em 2026?', 'E a dos servidores ativos?')


class MemoriaR2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        preparar(verificar=True)

    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ambiente=patch.dict(os.environ,{'LOCALAPPDATA':tmp.name})
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.c=self.conversa()

    def conversa(self):
        c=Conversa()
        self.addCleanup(c.limpar)
        return c

    def test_01_df_com_interrupcao_sobre_historico(self):
        h=[self.c.responder(q,'local') for q in DF]
        self.assertEqual([x['status'] for x in h],['consultada']*3+['contexto','consultada'])
        self.assertEqual(h[1]['final']['resposta'].count('0,50%'),2)
        self.assertIn('Ativos',h[2]['final']['resposta'])
        self.assertEqual(h[3]['via'],'Memória')
        self.assertIn('Distrito Federal/DF · 2026',h[3]['final']['resposta'])
        self.assertEqual(h[4]['contexto']['origem'],m.SESSAO)
        self.assertIn('00.394.601/0001-26',h[4]['final']['resposta'])
        self.assertEqual(h[4]['ferramentas'],['agenttool_cadastro'])
        self.assertTrue(h[4]['final']['fontes'])
        self.assertFalse(m.caminho().exists())

    def test_02_agrupamento_e_mudanca_de_ano(self):
        h=[self.c.responder(q,'local') for q in PIRACICABA]
        self.assertIn('22,00%',h[1]['final']['resposta'])
        self.assertIn('11,00%',h[2]['final']['resposta'])
        self.assertEqual(controle_turno.pedido(h[1]['contexto']['consulta'],None)['municipio'],'Piracicaba')
        self.assertEqual(pedido_estruturado(h[2]['contexto']['consulta'])['categoria'],'Ativos')
        r=self.c.responder('E em 2025?','local')
        self.assertIn('2025',r['contexto']['consulta'])
        self.assertIn('Ativos',r['final']['resposta'])
        self.assertEqual(self.c.memoria['ano'],2025)

    def test_03_municipio_homonimo_sem_contaminacao(self):
        self.c.responder('Qual o CNPJ de Bom Jesus/PI?', 'local')
        m.salvar(self.c.memoria)
        r=self.c.responder('Qual o CNPJ de Bom Jesus?', 'local',memoria_salva=m.ler())
        self.assertIn('Informe a UF',r['final']['resposta'])
        r=self.c.responder(DF[-1], 'local',memoria_salva=m.ler())
        self.assertNotIn('contexto',r)
        r=self.c.responder('Qual o regime de Bom Jesus/RS?', 'local',memoria_salva=m.ler())
        self.assertEqual(r['contexto']['ente'],'Bom Jesus/RS')
        self.assertEqual(m.resumo(m.ler()),'Bom Jesus/PI')

    def test_04_conceito_nao_apaga_o_ente_nem_o_ano(self):
        self.c.responder(DF[0],'local')
        r=self.c.responder('O que é a taxa de administração?', 'local')
        self.assertFalse(r.get('ferramentas'))
        self.assertNotIn('contexto',r)
        self.assertEqual(self.c.responder(DF[-1],'local')['contexto']['ente'],'Distrito Federal/DF')
        self.assertEqual(self.c.memoria['ano'],2026)

    def test_05_ano_da_norma_nao_troca_exercicio(self):
        self.c.responder(DF[0],'local')
        self.c.responder('O que diz a LC 932/2017 do DF?', 'local')
        self.assertEqual(self.c.memoria['ano'],2026)
        self.assertNotIn('2017',self.c.responder(DF[1],'local')['contexto']['consulta'])

    def test_06_ente_invalido_nao_reutiliza_anterior(self):
        self.c.responder(PIRACICABA[0],'local')
        for q in ('E o CNPJ de Piracicabba/SP?', 'Qual o CNPJ de Piracicaba/GO?', 'E o CNPJ de outra cidade?'):
            r=self.c.responder(q,'local')
            self.assertNotIn('contexto',r)
            self.assertFalse(self.c.memoria)

    def test_07_periodo_persistente_e_sessoes_isoladas(self):
        self.c.responder(DF[0],'local')
        outro=self.conversa()
        self.assertFalse(outro.responder(DF[-1],'local').get('contexto'))
        m.salvar(self.c.memoria)
        novo=self.conversa()
        h=novo.responder(DF[1],'local',memoria_salva=m.ler())
        self.assertEqual(h['contexto']['origem'],m.LONGA)
        self.assertEqual(h['contexto']['ano'],2026)
        self.assertIn('0,50%',h['final']['resposta'])
        with sqlite3.connect(m.caminho()) as db:
            self.assertEqual(db.execute('select * from preferencia').fetchall(),[(1,'Governo do Distrito Federal','DF',2026)])
        self.assertFalse(self.conversa().responder(DF[1],'local',memoria_salva={}).get('contexto'))
        m.apagar()
        self.assertFalse(m.ler())
        self.assertTrue(novo.memoria)

    def test_08_turnos_do_grafo_sem_lacunas(self):
        # Simula apenas o transporte. A montagem efetiva é testada em testar_grafo e testar_retomada.
        def transporte(*args,**kw):
            return dict(status='aprovada',final=dict(resposta='Ensaio',fontes=[],limitacoes=[]))
        with patch('agente.executar',side_effect=transporte) as envio:
            h=[self.c.responder(q,'online',autorizar=True,credenciais={}) for q in DF]
        self.assertEqual([x['turno'] for x in h],[1,2,3,4,5])
        self.assertEqual([call.args[2] for call in envio.call_args_list],[1,2,3,4])
        self.assertEqual(envio.call_args.args[3],'Qual é o CNPJ do Distrito Federal/DF?')
        self.assertEqual(pedido_estruturado(envio.call_args_list[1].args[3])['rubrica'],'taxa')
        self.assertIn('2026',envio.call_args_list[2].args[3])
        self.assertEqual(len({call.args[1] for call in envio.call_args_list}),1)

    def test_09_conferencia_local_identificada_sem_substituir_status(self):
        pedido='A qual ente você se refere? Informe o nome e a UF.'
        def transporte(*args,**kw):
            return dict(status='aprovada' if args[2]==1 else 'parcial',final=dict(resposta=pedido,fontes=[],limitacoes=[]))
        with patch('agente.executar',side_effect=transporte):
            self.c.responder(PIRACICABA[0],'online',autorizar=True,credenciais={})
            r=self.c.responder(DF[-1],'online',autorizar=True,credenciais={})
            self.assertEqual(r['status'],'parcial')
            self.assertEqual(r['final']['resposta'],pedido)
            self.assertIn('46.341.038/0001-29',r['conferencia_local']['resposta'])
        with patch('agente.executar',return_value=dict(status='retida',final=dict(resposta=pedido))):
            r=self.c.responder(DF[-1],'online',autorizar=True,credenciais={})
            self.assertNotIn('conferencia_local',r)

    def test_10_cadastro_completo_apenas_resolucao(self):
        entes={v['cnpj']:v for lista in indice().values() for v in lista}
        for cnpj,ente in entes.items():
            a=m.resolver('Qual o regime de '+m.rotulo(ente)+'?',{},{})
            b=m.resolver(PIRACICABA[1],a.memoria,{})
            c=m.resolver(DF[3],b.memoria,{})
            d=m.resolver(DF[-1],c.memoria,{})
            alvo,duvida=localizar(normal(d.consulta))
            self.assertFalse(duvida,m.rotulo(ente))
            self.assertEqual((alvo or {}).get('cnpj'),cnpj,m.rotulo(ente))
            self.assertEqual(d.memoria['ano'],2026)
            self.assertEqual(assuntos(normal(d.consulta)),['cnpj'])
        print(len(entes),'entes verificados quanto à identificação. Sem consultas externas.')


if __name__=='__main__':
    unittest.main(verbosity=2)
