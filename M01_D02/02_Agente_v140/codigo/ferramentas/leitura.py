"""Leitura da implementação didática. Processo temporário, parâmetros tipados, fontes verificadas."""
import ast
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
from types import SimpleNamespace
from hashlib import sha256
import json
import os
import sys
import subprocess
import re
import traceback


def montar():
    from v140.pacote_31 import BASE,CELULAS
    from v140.montagem import Montagem
    fontes=json.loads((BASE/'definicoes_31.json').read_text(encoding='utf-8'))
    modelos=json.loads(os.environ['PREV_MODELOS'])
    ns=dict(__name__='__main__',Path=Path,json=json,sys=sys,subprocess=subprocess,
            ESCOLHA_LLM=modelos[0],ESCOLHA_TRIAGEM=modelos[1],ESCOLHA_NORMATIVO=modelos[2])
    with redirect_stdout(StringIO()):
        for k in CELULAS:
            if k=='b7-origem':ns['localizar_pasta_versao']=lambda:BASE
            exec(compile(fontes[k],'<v140/'+k+'>','exec'),ns)
        ns.update(ATENDIMENTO_V140_PRONTO=True,MODELO_FINAL_18=ns['MODELO_LLM'],
                  pasta_conversas=Path(os.environ['PREV_CONVERSAS']))
        app=Montagem(ns,fontes,BASE).criar(40)
    ns=vars(app)
    ns.update(ativar_bloco_95=lambda n:None,pasta_projeto=BASE.parent,pasta_versao=BASE)
    return ns


def dot(desenho):
    q=lambda x:json.dumps(str(x),ensure_ascii=False)
    linhas=['digraph G {','graph [rankdir=TB, bgcolor="transparent", nodesep=0.28, ranksep=0.40]',
            'node [shape=box style="rounded,filled" fillcolor="#e1f5f0" color="#8abdb4" fontcolor="#143943" fontsize=12]',
            'edge [color="#648594" arrowsize=0.65]']
    for key,node in desenho.nodes.items():
        linhas.append(q(key)+' [label='+q(getattr(node,'name',None) or key)+']')
    for e in desenho.edges:
        linhas.append(q(e.source)+' -> '+q(e.target)+(' [style=dashed]' if e.conditional else ''))
    return '\n'.join(linhas+['}'])


def codigo(fonte,chave,campos):
    # Valores livres entram no dicionário da execução. Jamais são interpolados em Python.
    tree=ast.parse(fonte)
    for no in tree.body:
        if isinstance(no,ast.Assign) and isinstance(no.targets[0],ast.Name) and no.targets[0].id in campos:
            no.value=ast.copy_location(ast.Constant(campos[no.targets[0].id]),no.value)
    if chave=='40I':
        tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='topologia_40']
    return compile(tree,'<Bloco '+chave+'>','exec')


def ler(req):
    sys.path.insert(0,str(Path.cwd()))
    if not req['rede']:
        import socket
        def bloquear(*args,**kwargs):raise PermissionError('Leitura local.')
        socket.socket.connect=bloquear
    import IPython.display as ip
    from v140 import observacao_32 as obs
    from v140.pacote_31 import BASE
    from v140.painel_33 import consultar
    # As definições da aula inicializam clientes até na leitura. Nenhuma chave do usuário é recebida em modo local.
    from v140.producao_30 import OPCOES
    for k in ("OPENAI_API_KEY",OPCOES[json.loads(os.environ["PREV_MODELOS"])[0]][1]):
        os.environ.setdefault(k,"indisponivel-para-leitura-local")
    ns=montar()
    ns.update(NOME_CONVERSA_40=req['nome'],MODALIDADE_40='Persistente',DETALHES_TECNICOS=req['detalhes'])
    resultados={}
    for chave,fonte in req['celulas'].items():
        dados={'graficos':{},'html':[]}
        saida=StringIO()
        def capturar(*itens,**kw):
            for x in itens:
                html=getattr(x,'data','')
                if isinstance(html,str) and '<iframe' in html and 'sandbox="allow-scripts"' in html:
                    dados['html'].append(html)
        ip.display=capturar
        try:
            with redirect_stdout(saida):
                if chave=='40I':
                    exec(codigo(fonte,chave,{}),ns)
                    from servir_31 import grafo
                    from v140.consenso_36 import PROTOCOLO
                    desenhos={'Atendimento':ns['topologia_40'](),'Serviço':grafo.get_graph(xray=True),
                              'Cooperação':ns['cooperacao_19'].get_graph(),'Consenso':PROTOCOLO.get_graph()}
                elif chave=='40I.1':desenhos={'Auditoria ética':ns['construir_grafo_29']().get_graph()}
                elif chave=='40I.2':
                    from v140.fidelidade_37 import grafo_didatico
                    desenhos={'Fidelidade':grafo_didatico()}
                else:
                    desenhos={}
                    exec(codigo(fonte,chave,req['params']),ns)
                for k,d in desenhos.items():
                    dados['graficos'][k]=dot(d)
                    print(k,len(d.nodes),'nós,',len(d.edges),'conexões.')
        except Exception as exc:
            dados['erro']=type(exc).__name__
            if os.getenv('RPPS_DIAG_TESTE'):traceback.print_exc()
        dados['texto']=saida.getvalue()
        resultados[chave]=dados
    return {'resultados':resultados}


if __name__=='__main__':
    req=json.loads(sys.stdin.buffer.read().decode())
    with redirect_stdout(sys.stderr):
        rep=ler(req)
    sys.stdout.buffer.write(json.dumps(rep,ensure_ascii=False).encode())
