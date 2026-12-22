"""Integração opcional do Streamlit com o Bloco 40 em processo separado.

O ensaio usa o grafo do serviço e o banco de turnos. O código SOMENTE_TESTE
da aula bloqueia conexões externas no processo. Entradas de modelo, IBGE e
SICONFI são artificiais. Os dados da declaração vêm dos arquivos do ZIP.
Os módulos do atendimento nunca importam este ensaio.
"""
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agente import Conversa, executar
from ferramentas.bloco_40 import pacote_31
from ferramentas.cadastro import localizar, normal, assuntos, consultar
from ferramentas.memoria import DRAA, salvar, ler, SESSAO, LONGA
from preparar_base import preparar, ROOT
from v140.validacao.verificar_servico_110 import SOMENTE_TESTE
from testes.testar_configuracao import FAKE
from testes.testar_cenarios_r2 import DF, PIRACICABA

origem=pacote_31.preparar


def criar(tmp):
 p=origem(tmp)
 shutil.copytree(Path('v140/validacao'),p/'v140/validacao')
 stub="""
from pathlib import Path
ANT=montar
@lru_cache(maxsize=1)
def montar():
    app=ANT()
    from unittest.mock import Mock
    from v140.routing_35 import RoutingIntent
    dados=json.loads(Path(ARQ).read_text(encoding='utf-8'))
    def invocar(mensagens,config):
        q=json.loads(mensagens[-1].text)['pedido_atual']
        assert dados['ente'] in q and dados['uf'] in q or dados['ente']=="Distrito Federal" and dados['ente'] in q
        i=dict.fromkeys(RoutingIntent.model_fields)
        i.update(action="consultar",resource=dados['recurso'],filter_topic=dados['tema'],is_follow_up=False,filter_entity=dados['ente'],filter_uf=dados['uf'],filter_period=dados.get('ano'))
        return dict(intents=[i],pendencia="nenhuma",risco_entrega="rotina",exigencias=[q],proposicao=None)
    from compartilhado.ferramentas.identificacao_municipio import identificar_municipio as cad
    def municipios(nome,uf):
        assert cad.normalizar_nome(nome)==cad.normalizar_nome(dados['ente'])
        assert uf==dados['uf'] or (dados['uf']=='DF' and not uf)
        return [dict(municipio=dados["ente"],uf=dados["uf"],codigo_ibge=1234567)],"ibge.local"
    cad.buscar_municipios=municipios
    cad.consultar_cnpj_ente_siconfi=lambda codigo:dict(cnpj=dados["alvo"]["cnpj"],fontes=["siconfi.local"])
    app.triage_llm=lambda esquema:Mock(invoke=invocar)
    def simular(tipo,ente,uf,mensagens,*args,**kw):
        assert not uf or uf==dados['uf']
        if tipo=='regime':
            from v140 import bases_cadastrais as cadlocal
            from datetime import date
            ficha,meta=cadlocal.recuperar('regime',dados['alvo'],date(2026,12,22))
            r=app.RespostaPrevidenciaria(assunto='Histórico do regime previdenciário',**ficha)
            return r.model_dump_json(),{**meta,'ente':dados['alvo'],'consulta_curta':'regime','ferramenta':'consulta_api_cadprev'}
        if tipo=='draa':
            dados['alvo']['municipio']=dados['ente']
            dados['final']['resposta']=dados['final']['resposta'].replace('Governo do Distrito Federal/DF','Distrito Federal/DF')
            dados['final']['fontes']=['CADPREV · '+f for f in dados['final']['fontes']]
        r=app.RespostaPrevidenciaria(assunto=("Histórico do regime previdenciário" if tipo=="regime" else "Custeio e contribuições"),regime="RPPS",**dados['final'])
        return r.model_dump_json(),{'ente':dados['alvo'],'consulta_curta':tipo,'ferramenta':'consulta_api_cadprev','fontes':dados['final']['fontes'],'exercicio':int(dados['ano'] or 2026),'categoria':'Ativos' if 'ativos' in dados['tema'] else 'Ente'}
    app.consulta_api_cadprev.func.__globals__['consultar_dado_cadastral']=simular
    def draa(cadastro,mensagens,exercicio,categoria,fonte,atualizar):
        assert int(dados["ano"])==exercicio
        assert categoria==('Ativos' if 'ativos' in dados['tema'] else 'Ente')
        return simular("draa",dados['ente'],dados['uf'],mensagens)
    app.consulta_api_cadprev.func.__globals__['consultar_draa_na_sessao']=draa
    import importlib
    modulo=importlib.import_module('compartilhado.ferramentas.cadprev.consulta_api_cadprev')
    modulo.consultar_draa_na_sessao=draa
    def resolver(ente,uf,mensagens):
        return None,dict(ente=dados['alvo'],fontes=[])
    app.consulta_api_cadprev.func.__globals__['resolver_ente']=resolver
    return app
"""
 with (p/'servir_31.py').open('a',encoding='utf8') as out:
  out.write('\nARQ='+repr(str(arq))+'\n'+SOMENTE_TESTE+stub)
 return p
def consultar_sem_rede(pasta,nome,turno,texto,**kw):
 s=normal(texto)
 alvo,duv=localizar(s)
 assert alvo, (texto,duv)
 tema=assuntos(s)[0]
 ano='2026' if '2026' in texto and tema in DRAA else None
 recurso={'cnpj':'dados_cadastrais','regime':'ente_federativo','segregacao':'ente_federativo'}.get(tema,'declaracao_previdenciaria')
 assunto={'cnpj':'CNPJ','regime':'regime previdenciário','Ente':'contribuição patronal','Ativos':'contribuição dos servidores ativos','taxa':'taxa de administração','segregacao':'segregação de massa'}[tema]
 ref='Distrito Federal' if alvo['uf']=='DF' else alvo['municipio']
 arq.write_text(json.dumps(dict(tema=assunto,ente=ref,uf=alvo['uf'],alvo=alvo,ano=ano,pergunta=texto,recurso=recurso,final=consultar(texto.replace('taxa de administração','contribuição patronal'))['final'])))
 return executar(pasta,nome,turno,texto,**kw)


def testar():
    global arq
    os.chdir(ROOT)
    preparar(verificar=True)
    with TemporaryDirectory() as d, patch.dict(os.environ,{'LOCALAPPDATA':d}), \
          patch.object(pacote_31,'preparar',criar), patch('agente.executar',side_effect=consultar_sem_rede):
        arq=Path(d)/'servicos_ficticios.json'
        for lote in (DF, (*PIRACICABA, DF[-1]), (DF[-1],)):
            c=Conversa()
            try:
                print('Nova conversa de ensaio',flush=True)
                for q in lote:
                    r=c.responder(q,'online',autorizar=True,credenciais=FAKE,memoria_salva=ler())
                    if r.get('pausa'):
                        # Decisão fictícia apenas no grafo sem rede montado acima.
                        assert r['pausa']['tipo']=='autorizacao_25'
                        print('Simulando o retorno de uma revisão humana.',flush=True)
                        r=c.responder(q,'online',autorizar=True,credenciais=FAKE,memoria_salva=ler(),
                                      decisao={'escolha':'aprovar','redacao':'','fonte':1})
                    assert not r.get('pausa') and r['status'] in ('aprovada','parcial','contexto')
                    texto=r['final']['resposta']
                    print(r['turno'],q,r['status'],r['contexto']['origem'],flush=True)
                    if q==DF[-1]:
                        assert ('00.394.601/0001-26' if lote==DF else '46.341.038/0001-29') in texto
                        assert r['contexto']['origem']==(LONGA if len(lote)==1 else SESSAO)
                        assert 'identificar_municipio' in r['ferramentas']
                    if q in (DF[1],DF[2],PIRACICABA[1],PIRACICABA[2]):
                        assert 'consulta_api_cadprev' in r['ferramentas'] and r['status']=='aprovada'
                        assert r['contexto']['origem']==SESSAO
                        assert r['contexto']['ano']==2026
                    if q==DF[3]:
                        assert r['via']=='Memória' and 'Distrito Federal' in texto
                salvar(c.memoria)
            finally:
                c.limpar()
    print('OK · integração do Bloco 40 com provedores simulados e dados locais.')


if __name__=='__main__':
    testar()
