"""Passagem pelo grafo real da v140 com rede bloqueada e provedores simulados."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from agente import Conversa
from preparar_base import preparar, ROOT
from ferramentas import memoria as mem
from testes import testar_fluxo_40 as fluxo


def testar():
    os.chdir(ROOT)
    preparar(verificar=True)
    with TemporaryDirectory() as d, patch.dict(os.environ,{'LOCALAPPDATA':d}), \
         patch.object(fluxo.pacote_31,'preparar',fluxo.criar), \
         patch('agente.executar',side_effect=fluxo.consultar_sem_rede) as envio:
        fluxo.arq=Path(d)/'servicos_ficticios.json'
        for primeiro,verificar in (('Qual é o CNPJ de Piracicaba/SP?', '29.076.130/0001-90'),
                                    ('Qual é a contribuição patronal de Piracicaba/SP em 2026?', '2026')):
            c=Conversa()
            envio.reset_mock()
            def pedir(q):
                kwargs=dict(autorizar=True,credenciais=fluxo.FAKE)
                r=c.responder(q,'online',**kwargs)
                if r.get('pausa'):
                    assert r['pausa']['tipo']=='autorizacao_25'
                    r=c.responder(q,'online',decisao={'escolha':'aprovar','redacao':'','fonte':1},**kwargs)
                return r
            try:
                a=pedir(primeiro)
                assert not a.get('pausa') and a.get('turno_grafo')==1
                chamadas=envio.call_count
                b=pedir('e de Valenca?')
                assert b['opcoes_uf']==['BA','RJ'] and envio.call_count==chamadas
                r=pedir('RJ')
                assert r['contexto']['origem']==mem.CONFIRMADA and r['turno_grafo']==2
                assert envio.call_args.args[3]==primeiro.replace('Piracicaba/SP','Valença/RJ')
                print('Retomada',envio.call_args.args[3],r['status'],r['final']['resposta'][:140],flush=True)
                assert verificar in r['final']['resposta']
                assert 'identificar_municipio' in r['ferramentas'] if 'CNPJ' in primeiro else 'consulta_api_cadprev' in r['ferramentas']
                chamadas=envio.call_count
                assert c.responder('sair','online')['status']=='encerrada'
                assert envio.call_count==chamadas and not c.dados.exists()
            finally:
                c.limpar()
    print('OK · UF, consulta completa ao Bloco 40 e encerramento sem novo turno. Sem chamadas externas.')


if __name__=='__main__':
    testar()
