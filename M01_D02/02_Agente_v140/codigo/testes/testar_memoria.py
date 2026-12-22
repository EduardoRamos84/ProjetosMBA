"""Comprova a troca de contexto sem usar serviços pagos ou dados do usuário."""
import os
import sys
import subprocess
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from agente import Conversa
from ferramentas import memoria as mem
from ferramentas.cadastro import consultar
from testes.testar_interface import conferir
from testes.testar_configuracao import FAKE

RAIZ=Path(__file__).resolve().parents[1]
INICIO='Qual é o regime previdenciário de Piracicaba/SP?'
PATRONAL='E a contribuição patronal em 2026?'
ATIVOS='E a dos servidores ativos?'
CNPJ='Qual é o CNPJ desse município?'


def tela(online):
    t=AppTest.from_file(str(RAIZ/'streamlit_app.py'),default_timeout=80).run()
    if online:
        t.radio(key='area').set_value('Agente v140 · APIs').run()
        t.text_input(key='responsavel').set_value('Teste local').run()
        t.checkbox(key='autorizar').check().run()
    conferir(t)
    return t


def perguntar(t,q):
    assert not t.chat_input[0].disabled
    t.chat_input[0].set_value(q).run()
    conferir(t)
    return t.session_state['sessao'].historico[-1]


def simular(pasta,nome,turno,texto,**kwargs):
    # O substituto não recebe histórico. A pergunta recebida tem de ser autossuficiente.
    assert kwargs['autorizado'] and kwargs['modo']=='online'
    r=consultar(texto, {})
    r.pop('memoria',None)
    r['status']='aprovada' if r['status']=='consultada' else r['status']
    return r


def rodada(online):
    t=tela(online)
    assert not mem.ler()
    r=perguntar(t,INICIO)
    assert r['contexto']['origem']==mem.EXPLICITO and 'RPPS' in r['final']['resposta']
    r=perguntar(t,PATRONAL)
    assert r['pergunta']==PATRONAL and r['contexto']['origem']==mem.SESSAO
    assert 'Piracicaba/SP' in r['contexto']['consulta'] and '22,00%' in r['final']['resposta']
    r=perguntar(t,ATIVOS)
    assert '2026' in r['contexto']['consulta'] and 'Piracicaba/SP' in r['final']['resposta']
    assert 'Ativos' in r['final']['resposta']
    assert not mem.caminho().exists()
    inicial=t.session_state['sessao'].nome
    t.button(key='gravar_memoria').click().run()
    conferir(t)
    assert mem.resumo(mem.ler())=='Piracicaba/SP · 2026'
    with sqlite3.connect(mem.caminho()) as banco:
        assert banco.execute('select * from preferencia').fetchall()==[(1,'Piracicaba','SP',2026)]
    # Outro processo, sem histórico nem estado do navegador.
    subprocess.run([sys.executable,'-B','-c',
        'from ferramentas import memoria as m; assert m.resumo(m.ler())=="Piracicaba/SP · 2026"'],
        cwd=RAIZ,check=True,timeout=35)
    t.button(key='nova').click().run()
    conferir(t)
    assert not t.session_state['sessao'].historico and not t.session_state['sessao'].memoria
    assert t.session_state['sessao'].nome!=inicial
    if online:
        assert t.chat_input[0].disabled
        t.checkbox(key='autorizar').check().run()
    r=perguntar(t,CNPJ)
    assert r['turno']==1 and r['contexto']['origem']==mem.LONGA
    assert '46.341.038/0001-29' in r['final']['resposta']
    r=perguntar(t,'Qual o CNPJ de Ibaté/SP?')
    assert '45.355.575/0001-65' in r['final']['resposta']
    r=perguntar(t,'E o regime previdenciário?')
    assert r['contexto']['ente']=='Ibaté/SP' and r['contexto']['origem']==mem.SESSAO
    assert mem.resumo(mem.ler())=='Piracicaba/SP · 2026'
    r=perguntar(t,'Qual é o regime de Bom Jesus?')
    assert 'Informe a UF' in r['final']['resposta'] and not r.get('contexto')
    # Uma nova conexão também lê o dado persistido.
    outro=tela(online)
    r=perguntar(outro,'Qual é o CNPJ do município que salvei?')
    assert r['contexto']['origem']==mem.LONGA and 'Piracicaba/SP' in r['final']['resposta']
    outro.button(key='apagar_memoria').click().run()
    conferir(outro)
    assert not mem.ler()
    novo=tela(online)
    r=perguntar(novo,CNPJ)
    assert not r.get('contexto') and 'Piracicaba/SP · CNPJ' not in r['final']['resposta']
    print('OK ·', 'APIs simuladas' if online else 'Consulta local', '· sessão, SQLite, reinício, nova conversa, troca e exclusão.')


if __name__=='__main__':
    with TemporaryDirectory() as d, patch.dict(os.environ,{**FAKE,'LOCALAPPDATA':d}), patch('configuracao.RAIZ',Path(d)):
        with patch('agente.executar',side_effect=simular) as envio:
            rodada(False)
            assert not envio.called
            mem.caminho().unlink(missing_ok=True)
            rodada(True)
            chamadas=envio.call_args_list
            assert [c.args[2] for c in chamadas[:4]]==[1,2,3,1]
            assert chamadas[0].args[1]==chamadas[1].args[1]!=chamadas[3].args[1]
            for c in chamadas[:4]:print('Pedido',c.args[2],c.args[3])
