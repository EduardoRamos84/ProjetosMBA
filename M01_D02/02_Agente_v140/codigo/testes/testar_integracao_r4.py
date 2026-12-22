"""Integração entre 40J, SQLite, auditoria e 40L. Provedores externos simulados."""
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os
import sys
from agente import Conversa
from ferramentas import historico as hist, auditoria as au, memoria as mem
from testes import testar_fluxo_40 as f
from v140 import avaliacao_33 as av

def testar(plataforma=False):
    etapas=[]
    with ExitStack() as stack:
        d=stack.enter_context(TemporaryDirectory())
        stack.enter_context(patch.dict(os.environ,LOCALAPPDATA=d))
        stack.enter_context(patch.object(f.pacote_31,'preparar',f.criar))
        stack.enter_context(patch('agente.executar',side_effect=f.consultar_sem_rede))
        f.arq=Path(d)/'dados-ficticios.json'
        c=Conversa(persistir=True)
        c.nomear('Ensaio_R4')
        def enviar(c,q,**kw):
            r=c.responder(q,'online',autorizar=True,credenciais=f.FAKE,opcoes={'plataforma':plataforma},
                          progresso=etapas.append,**kw)
            if r.get('pausa'):
                c=hist.retomar(c.uid)
                return enviar(c,q,decisao={'escolha':'aprovar','redacao':'','fonte':1})
            print(q,r.get('turno_grafo'),r.get('status'),(r.get('execucao') or {}).get('run_id'),flush=True)
            return r

        r=enviar(c,'Qual é o CNPJ de Piracicaba/SP?')
        assert r['status']=='aprovada' and '46.341.038/0001-29' in r['final']['resposta']
        assert r['execucao']['run_id'] and r['monitor'].get('pedido')==r['pedido'],r.get('monitor')
        c=hist.retomar(c.uid)
        mem.salvar(c.memoria)
        r=enviar(c,'e de Valenca?')
        assert 'UF' in r['status'] and not r.get('turno_grafo')
        c.encerrar()
        c=hist.retomar(c.uid)
        r=enviar(c,'RJ')
        assert '29.076.130/0001-90' in r['final']['resposta']
        assert r['execucao']['run_id'] and r['turno_grafo']==2
        assert r['monitor'].get('pedido')==r['pedido'],r.get('monitor')
        assert etapas and any('evento' in e for e in etapas),etapas
        print('Etapas',etapas[-3:],flush=True)
        if plataforma:
            print('OK · SDK, servidor real autenticado na máquina, dois runs, SQLite e encerramento.')
            return
        c=hist.retomar(c.uid)
        c.suspender(True)
        c=hist.retomar(c.uid)
        assert c.suspensa
        c.suspender(False)
        seg=Conversa(persistir=True)
        r2=enviar(seg,'E qual é o CNPJ desse ente?',memoria_salva=mem.ler())
        assert r2['contexto']['origem']==mem.LONGA and '46.341.038/0001-29' in r2['final']['resposta']
        assert seg.turnos_grafo==1 and c.turnos_grafo==2 and c.nome!=seg.nome
        rel=au.executar(list(au.CELULAS),c,{'AUDITORIA_COMPLETA_40':True,'EXPORTAR_EVIDENCIAS_40':True})
        for k,v in rel['resultados'].items():
            assert not v.get('erro') and v['texto'].strip(),(k,v.get('erro'))
        assert len(rel['resultados'])==26
        assert sum(len(v['graficos']) for v in rel['resultados'].values())==6
        assert rel['resultados']['40K']['html'] and rel['resultados']['40K.7']['html']
        assert rel['arquivos'] and '2' in rel['resultados']['40K.3']['texto']
        print('26 células, 6 grafos, painéis HTML e exportação conferidos.',flush=True)
        pedido=r['pedido']
        params=dict(PEDIDO_40=pedido,OPINIAO_40='Negativa',COMENTARIO_40='Revisão de teste')
        f1=au.executar('40K.8',c,params)
        assert av.escolher(av.historico(c.dados/'v140',c.nome),pedido)['candidato'],f1
        params=dict(CANDIDATO_40=pedido,PERGUNTA_REVISADA_40='Qual é o CNPJ de Valença/RJ?',
                    GABARITO_40='Conferir o ente e a UF no CADPREV.',FONTE_40='CADPREV local',APROVAR_REVISAO_40=True)
        f2=au.executar('40K.9',c,params)
        assert any(x['pedido']==pedido for x in av.ler(c.dados/'v140','candidatos')),f2
        print('Persistência, 40K, feedback e caso de regressão conferidos. Sem envio ao LangSmith.',flush=True)
        antes=len(hist.listar())
        avulsa=Conversa()
        for q in ('Qual é o CNPJ de Piracicaba/SP?','Qual é o CNPJ de Valença/RJ?'):
            r=avulsa.responder(q,'online',autorizar=True,credenciais=f.FAKE,
                               opcoes={'avulsa':True,'local':False,'acompanhar':False})
            assert r['turno_grafo']==1 and r['status']=='aprovada'
        avulsa.encerrar()
        assert len(hist.listar())==antes
        revisao=Conversa(persistir=True)
        q=f.PIRACICABA[0]
        r=revisao.responder(q,'online',autorizar=True,credenciais=f.FAKE)
        assert r.get('pausa')
        revisao.encerrar()
        revisao=hist.retomar(revisao.uid)
        r=revisao.responder(q,'online',autorizar=True,credenciais=f.FAKE,
                           decisao={'escolha':'aprovar','redacao':'','fonte':1})
        assert not r.get('pausa') and r['turno_grafo']==1
        print('OK · dois pedidos avulsos, pausa real do grafo e retomada da revisão simulada.',r['status'])
if __name__=='__main__':testar('--plataforma' in sys.argv[1:])
