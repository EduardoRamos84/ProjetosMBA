"""Configuração local em pasta temporária. Todas as credenciais são artificiais."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from configuracao import diagnosticar
from agente import OBRIGATORIAS, OPCIONAIS
from testes.testar_interface import conferir

FAKE = {'OPENAI_API_KEY':'sk-'+'teste-offline',
        'SUPABASE_URL':'https://exemplo.supabase.co',
        'SUPABASE_PUBLISHABLE_KEY':'sb_publishable_'+'teste-local'}
TEXTO = '\n'.join(f'{k}="{v}"' for k,v in FAKE.items())
APP = Path(__file__).resolve().parents[1]/'streamlit_app.py'


def conferir_arquivo(pasta):
    for nome, cod in [('.env','utf-8'),('.env','utf-8-sig'),('.env','utf-16'),
                      ('.env.txt','utf-16-le'),('env','cp1252'),('env.txt','utf-8')]:
        f=pasta/nome
        f.write_bytes(('# Acesso privado · revisão\r\n'+TEXTO).encode(cod))
        r=diagnosticar(raiz=pasta,ambiente={})
        assert r.pronta and r.arquivo==nome and all(r.valores[k]==v for k,v in FAKE.items())
        assert not any(v in repr(r) for v in FAKE.values())
        f.unlink()
    f=pasta/'.env'
    f.write_text(TEXTO.replace("OPENAI_API_KEY","$env:OPENAI_KEY").replace("SUPABASE_URL","set SUPABASE_PROJECT_URL")
                 .replace("SUPABASE_PUBLISHABLE_KEY","SUPABASE_KEY"),encoding='utf8')
    r=diagnosticar(raiz=pasta,ambiente={})
    assert r.pronta and r.linhas==3
    r=diagnosticar(raiz=pasta,ambiente={'SUPABASE_URL':'endereco-invalido'})
    assert not r.pronta and r.conflito
    r=diagnosticar(raiz=pasta,ambiente={'SUPABASE_URL':'endereco-invalido'},preferir_arquivo=True)
    assert r.pronta and r.conflito
    f.write_text(TEXTO.replace('sb_publishable_', 'sb_secret_'),encoding='utf8')
    r=diagnosticar(raiz=pasta,ambiente={})
    assert 'SUPABASE_PUBLISHABLE_KEY' in r.problemas and not r.valores['SUPABASE_PUBLISHABLE_KEY']
    f.unlink()
    print('OK · codificações Windows, nomes de arquivo, apelidos, seleção da origem e recusa de chave secreta.')


def novo():
    a=AppTest.from_file(str(APP),default_timeout=40).run()
    a.radio(key='area').set_value('Agente v140 · APIs').run()
    a.text_input(key='responsavel').set_value('Pessoa de teste').run()
    conferir(a)
    return a


def conferir_tela(pasta):
    a=novo()
    assert a.chat_input[0].disabled and a.checkbox(key='autorizar').disabled
    f=pasta/'.env'
    f.write_text(TEXTO,encoding='utf-8-sig')
    a.button(key='reler').click().run()
    conferir(a)
    assert not a.checkbox(key='autorizar').disabled and a.chat_input[0].disabled
    a.checkbox(key='autorizar').check().run()
    conferir(a)
    assert not a.chat_input[0].disabled
    assert not any(v in str(x.value) for v in FAKE.values() for x in [*a.markdown,*a.caption,*a.text])
    a.button(key='nova').click().run()
    assert a.chat_input[0].disabled and not a.checkbox(key='autorizar').value
    print('OK · arquivo reconhecido após correção sem reiniciar, chaves ocultas e autorização independente.')
    f.unlink()
    a.button(key='reler').click().run()
    conferir(a)
    assert a.chat_input[0].disabled
    for widget,k in zip(('chave_ui','url_ui','publica_ui'),OBRIGATORIAS):
        a.text_input(key=widget).set_value(FAKE[k])
    next(b for b in a.button if b.label=='Usar nesta sessão').click().run()
    conferir(a)
    assert not a.checkbox(key='autorizar').disabled and not f.exists()
    assert not any(os.environ.get(k) for k in FAKE)
    a.checkbox(key='autorizar').check().run()
    conferir(a)
    assert not a.chat_input[0].disabled
    # O pedido termina em uma função simulada. Nenhuma consulta de rede.
    retorno={'status':'aprovada','final':{'resposta':'Ensaio sem rede.','fontes':[],'limitacoes':[]}}
    with patch('agente.executar',return_value=retorno) as envio:
        a.chat_input[0].set_value('Qual o regime de Piracicaba/SP?').run()
        conferir(a)
        assert envio.call_count==1
        assert all(envio.call_args.kwargs['segredos'][k]==v for k,v in FAKE.items())
        assert not any(v in str(a.session_state['sessao'].historico) for v in FAKE.values())
    a.button(key='esquecer').click().run()
    conferir(a)
    assert not a.session_state['sessao'].historico and 'acesso_temporario' not in a.session_state
    assert a.chat_input[0].disabled
    a.button(key='ir_local').click().run()
    conferir(a)
    assert a.title[0].value=='Consulta ao CADPREV' and not a.chat_input[0].disabled
    print('OK · sessão isolada, repasse ao serviço simulado, limpeza e volta à consulta local.')


if __name__=='__main__':
    with TemporaryDirectory() as d, patch.dict(os.environ,{k:'' for k in OBRIGATORIAS+OPCIONAIS}):
        with patch('configuracao.RAIZ',Path(d)):
            conferir_arquivo(Path(d))
            conferir_tela(Path(d))
