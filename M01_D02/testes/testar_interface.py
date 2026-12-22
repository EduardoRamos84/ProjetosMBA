"""Testes do Streamlit com o AppTest. Sem consumo de API."""
import os
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from agente import OBRIGATORIAS, OPCIONAIS

def conferir(t):
    assert not t.exception, [str(e) for e in t.exception]
    assert not t.error, [x.value for x in t.error]

def testar():
    a=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'streamlit_app.py'),default_timeout=90).run()
    conferir(a)
    print('Página',a.title[0].value)
    a.button(key='pergunta_Regime previdenciário').click().run()
    conferir(a)
    h=a.session_state['sessao'].historico
    assert len(h)==1 and 'RPPS' in h[0]['final']['resposta'] and h[0]['ferramentas']==['agenttool_cadastro']
    print('Regime e AgentTool conferidos.')
    a.chat_input[0].set_value('E a contribuição patronal em 2026?').run()
    conferir(a)
    h=a.session_state['sessao'].historico
    assert len(h)==2 and '22,00%' in h[1]['final']['resposta'] and "Piracicaba" in h[1]['final']['resposta']
    print('Contexto e composição de Piracicaba conferidos.')
    a.chat_input[0].set_value('Qual a taxa de administração do DF no DRAA de 2026?').run()
    conferir(a)
    assert a.session_state['sessao'].historico[-1]['final']['resposta'].count("0,50%")==2
    print('Mudança para o DF conferida.')
    a.chat_input[0].set_value('E qual é o prefeito do DF?').run()
    conferir(a)
    ultima=a.session_state['sessao'].historico[-1]
    assert ultima['status']=='parcial' and not ultima.get('ferramentas')
    a.chat_input[0].set_value('Qual o regime de Bom Jesus?').run()
    conferir(a)
    assert 'Informe a UF' in a.session_state['sessao'].historico[-1]['final']['resposta']
    print('Pedido fora do escopo e município homônimo conferidos.')
    a.button(key='nova').click().run()
    conferir(a)
    assert not a.session_state['sessao'].historico
    a.radio(key='area').set_value("Agente v140 · APIs").run()
    conferir(a)
    assert a.chat_input[0].disabled and not a.session_state['sessao'].historico
    a.text_input[0].set_value('Pessoa de teste').run()
    conferir(a)
    assert a.chat_input[0].disabled
    print('Conversa limpa e API sem autorização bloqueada.')
    a.radio(key='area').set_value("Laboratório").run()
    conferir(a)
    for k,veredito in [('lab_ok','PASS'),('lab_veto','FAIL')]:
        a.button(key=k).click().run()
        conferir(a)
        r=a.session_state['laboratorio']
        assert next(x for x in r['controles'] if x['etapa']=='fidelidade_37')['estado']==veredito
        assert ('agenttool_normas' in r['ferramentas'] and (r['status']=='retida')==(veredito=='FAIL'))
        if veredito=='FAIL':
            assert 'base ilustrativa' not in str(r)
        print('Grafo, AgentTool e auditoria',veredito,r['status'])
    a.radio(key='area').set_value("Consulta local").run()
    conferir(a)
    print('OK · interface')

if __name__=='__main__':
    with patch.dict(os.environ,{k:'' for k in OBRIGATORIAS+OPCIONAIS}):
        testar()
