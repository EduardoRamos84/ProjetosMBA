"""Regressões da interface, com armazenamento isolado e sem serviços externos."""
import os
import sys
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

from agente import Conversa
from ferramentas import auditoria as au, historico as h, memoria as m, opcoes as op, fila_interativa as fila
from testes.testar_memoria import INICIO, PATRONAL, ATIVOS, CNPJ, perguntar, tela, simular
from testes.testar_configuracao import FAKE
from testes.testar_interface import conferir
from configuracao import diagnosticar
from v140.producao_30 import GROQ
from ferramentas.bloco_40 import ambiente


class TesteR4(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p=Path(temp.name)
        variaveis=patch.dict(os.environ,LOCALAPPDATA=temp.name,**FAKE)
        variaveis.start()
        self.addCleanup(variaveis.stop)
        api=patch('agente.executar',side_effect=simular)
        self.simulado=api.start()
        self.addCleanup(api.stop)

    def test_01_reinicio_real(self):
        c=Conversa(persistir=True)
        c.nomear('Persistencia_01')
        c.responder(INICIO,'local')
        c.responder(PATRONAL,'local')
        m.salvar(c.memoria)
        c.responder('E de Valença?', 'local')
        c.responder('sair','local')
        codigo="""
from ferramentas import historico as h, memoria as m
import sys
from agente import Conversa
c=h.retomar(sys.argv[1])
r=c.responder('RJ','local')
assert 'patronal de Valença/RJ em 2026' in r['contexto']['consulta']
assert r['turno']==4 and r['contexto']['uf_confirmada']=='RJ'
nova=Conversa(persistir=True)
r=nova.responder('E a dos servidores ativos?','local',memoria_salva=m.ler())
assert r['contexto']['origem']==m.LONGA and r['turno']==1 and 'Piracicaba/SP' in r['contexto']['consulta'] and '2026' in r['contexto']['consulta']
"""
        subprocess.run([sys.executable,'-B','-c',codigo,c.uid],check=True,timeout=90)
        self.assertEqual(h.retomar(c.uid).historico[-1]['contexto']['ente'],'Valença/RJ')
        self.assertEqual(len(h.listar()),2)

    def test_02_aba_antiga_exclusao(self):
        c=Conversa(True)
        c.nomear('historico')
        c.responder(INICIO,'local')
        antiga=h.retomar(c.uid)
        c.responder(PATRONAL,'local')
        with self.assertRaises(ValueError):antiga.responder(CNPJ,'local')
        with self.assertRaises(ValueError):Conversa(True).nomear('Historico')
        h.renomear(c.uid,'Exercício')
        self.assertEqual(h.listar(busca='EXER')[0]['id'],c.uid)
        h.excluir(c.uid)
        with self.assertRaises(ValueError):h.retomar(c.uid)
        self.assertFalse(c.dados.exists())

    def test_03_varias_referencias(self):
        c=Conversa(True)
        for q in [INICIO,'Qual é o CNPJ de Valença/BA?']:
            c.responder(q,'local')
            m.salvar(c.memoria)
        self.assertEqual(len(m.referencias()),2)
        self.assertEqual(m.resumo(m.ler()),'Valença/BA')
        m.apagar()
        self.assertFalse(m.ler())
        self.assertEqual(len(m.referencias()),1)
        h.excluir(c.uid)
        self.assertEqual(len(m.referencias()),1)

    def test_04_reabrir_streamlit(self):
        t=tela(True)
        t.text_input(key='nome_j').input('Conversa_B40').run()
        perguntar(t,INICIO)
        perguntar(t,PATRONAL)
        t.button(key='gravar_memoria').click().run()
        perguntar(t,'E de Valenca?')
        c=t.session_state['sessao']
        t.button(key='encerrar').click().run()
        t.button(key='aba1').click().run()
        conferir(t)
        t.button(key='reabrir_'+c.uid).click().run()
        conferir(t)
        self.assertFalse(t.checkbox(key='autorizar').value)
        self.assertEqual(t.text_input(key='responsavel').value,'Teste local')
        self.assertEqual(t.session_state['sessao'].nome,'Conversa_B40')
        t.checkbox(key='autorizar').check().run()
        self.assertIn('Valença/RJ em 2026',perguntar(t,'RJ')['contexto']['consulta'])
        self.assertEqual(self.simulado.call_count,3)
        t.button(key='nova').click().run()
        t.checkbox(key='autorizar').check().run()
        self.assertEqual(perguntar(t,ATIVOS)['contexto']['origem'],m.LONGA)
        self.assertNotIn('teste-offline',h.representar(t.session_state['sessao']))

    def test_05_modalidade_avulsa(self):
        t=tela(False)
        t.radio(key='modalidade').set_value('Avulsa').run()
        perguntar(t,INICIO)
        r=perguntar(t,PATRONAL)
        self.assertEqual(r['status'],'parcial')
        self.assertFalse(r.get('contexto') or r.get('ferramentas'))
        self.assertNotIn('Piracicaba/SP',str(r))
        self.assertFalse(h.listar())
        t.button(key='encerrar').click().run()
        t.button(key='nova').click().run()
        conferir(t)
        self.assertFalse(h.listar())

    def test_06_envio_interrompido(self):
        c=Conversa(True)
        self.simulado.side_effect=RuntimeError('Ensaio controlado')
        with self.assertRaises(RuntimeError):c.responder(INICIO,'online',autorizar=True)
        c=h.retomar(c.uid)
        pedido=c.pendente_envio['id']
        self.simulado.side_effect=simular
        with self.assertRaises(ValueError):c.responder(INICIO,'online',autorizar=True)
        r=c.responder(INICIO,'online',autorizar=True,recuperar=True)
        self.assertEqual(r['turno_grafo'],1)
        self.assertEqual(self.simulado.call_args.kwargs['pedido'],pedido)
        self.assertIsNone(h.retomar(c.uid).pendente_envio)

    def test_07_contexto_da_fila(self):
        t=tela(False)
        t.text_area(key='lote').set_value('\n'.join([INICIO,PATRONAL,'e de valenca?',CNPJ])).run()
        t.button(key='enfileirar').click().run()
        conferir(t)
        c=t.session_state['sessao']
        self.assertTrue(c.escolha_uf and c.lote==[CNPJ])
        perguntar(t,'RJ')
        t.button(key='prosseguir_fila').click().run()
        conferir(t)
        self.assertTrue(not c.lote and '29.076.130/0001-90' in c.historico[-1]['final']['resposta'])
        self.assertEqual(len(h.retomar(c.uid).historico),5)

    def test_08_duas_perguntas_durante_envio(self):
        entrou=Event()
        libera=Event()
        def pausar(*a,**kw):
            entrou.set()
            assert libera.wait(5)
            return simular(*a,**kw)
        self.simulado.side_effect=pausar
        c=Conversa(True)
        v=fila.Atendimento(c,[INICIO],dict(autorizar=True))
        v.thread.start()
        self.assertTrue(entrou.wait(5))
        self.assertTrue(v.adicionar(PATRONAL))
        self.assertTrue(v.adicionar(ATIVOS))
        libera.set()
        self.assertTrue(v.fim.wait(10) and not v.erro,v.erro)
        self.assertFalse(v.adicionar('Teste'))
        self.assertEqual([t['pergunta'] for t in h.retomar(c.uid).historico],[INICIO,PATRONAL,ATIVOS])

    def test_09_politicas(self):
        c=Conversa(True)
        c.responder(INICIO,'online',autorizar=True,opcoes=dict(remoto=True,textos=True,juiz=True,monitor=True))
        d=h.retomar(c.uid).ajustes
        self.assertFalse(any(d.get(k) for k in ('remoto','textos','monitor','juiz')))
        with self.assertRaises(ValueError):op.validar(dict(textos=True))
        cfg=diagnosticar(raiz=self.p,ambiente=FAKE,opcoes=dict(remoto=True,triagem=GROQ,base='HIBRIDO'))
        self.assertTrue({'GROQ_API_KEY','LANGSMITH_API_KEY','FAISS_NACIONAL_PASTA'}<=set(cfg.problemas))
        env=ambiente(dict(FAKE,LANGSMITH_API_KEY='ficticia'),self.p,'Teste local',False)
        self.assertNotIn('LANGSMITH_API_KEY',env)
        for k,nome in [('40K','LER_LANGSMITH_40'),('40K.4','AUTORIZAR_IMPACTO_40')]:
            with self.assertRaises(PermissionError):au.executar(k,c,{nome:True})
        with self.assertRaises(ValueError):fila.validar_lote(['ok','senha=exemplo'])
        self.assertFalse(any(valor in h.representar(c) for valor in FAKE.values()))

    def test_10_pausa_humana(self):
        c=Conversa(True)
        self.simulado.side_effect=lambda *a,**k:dict(pausa=dict(tipo='revisao',id='abc',campos={}),pedido=k['pedido'])
        c.responder(INICIO,'online',autorizar=True)
        c.encerrar()
        c=h.retomar(c.uid)
        self.assertTrue(c.pausa and c.contexto_pausa)
        with self.assertRaises(ValueError):c.responder(CNPJ,'online',autorizar=True)
        self.simulado.side_effect=simular
        r=c.responder(INICIO,'online',autorizar=True,decisao={'escolha':'aprovar'})
        self.assertTrue(r['turno_grafo']==1 and self.simulado.call_args.kwargs['pausa_id']=='abc')
        self.assertIsNone(h.retomar(c.uid).pausa)

if __name__=='__main__':unittest.main(verbosity=2)
