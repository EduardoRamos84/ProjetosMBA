"""Processo isolado que usa a montagem oficial e os nós do bloco 40."""
from pathlib import Path
from contextlib import redirect_stdout
import json
import os
import sys
import traceback

def rodar(req):
    # O processo recebe como pasta atual o pacote temporário gerado pela própria v140.
    sys.path.insert(0, str(Path.cwd()))
    import servir_31 as servidor
    from langgraph.checkpoint.sqlite import SqliteSaver
    from langgraph.types import Command
    from v140 import governanca as gov, watchdog_38, resiliencia_37, controle_consenso
    # O laboratório usa exclusivamente as entradas artificiais dos testes originais.
    if req['modo'] in ('lab_ok','lab_veto'):
        from v140.validacao.verificar_servico_110 import OUTRA, SOMENTE_TESTE
        from v140.validacao.verificar_servico_132 import NOVO
        exec(compile(SOMENTE_TESTE+NOVO,'<laboratorio da v140>','exec'),servidor.__dict__)
        servidor.reprovar = req['modo']=='lab_veto'
        req['texto'] = OUTRA
    p = req['pedido']
    def pendencia(pausa_id):
        app=servidor.montar()
        thread,banco,_=app.caminhos_26(req['nome'])
        with app.abrir_checkpoint_sqlite(banco) as db:
            grafo=app.construtor_da_fila.compile(checkpointer=db)
            estado=grafo.get_state({"configurable":{"thread_id":thread}})
            pausa=app.pausa_atual_26(estado)
            if pausa['id']!=pausa_id:
                raise ValueError("A pausa não é a atual.")
        return app.ler_pausa_26({'pendentes':[{'id':p}],'pausa':pausa},req['nome'])
    if req.get('decisao'):
        proposta=pendencia(req['pausa_id'])
        decisao=servidor.montar().decidir_26(proposta,req['decisao'])
        entrada = Command(resume={'pedido':p, 'pausa_id':req['pausa_id'], 'resposta':decisao})
    else:
        item={'id':p,'texto':gov.preparar_envio(req['texto'],gov.mascarar),'turno':int(req['turno'])}
        entrada = {'requisicao':dict(nome=req['nome'],item=item,base='SUPABASE',
                 avulsa=False,tecnico=True,observar_32=True,decisao=None,
                 politica_38=watchdog_38.politica(),resiliencia_37=resiliencia_37.politica(),
                 limites_consenso=controle_consenso.limites(criterio='suficiencia'),
                 modelo_auditor_37='gpt-6.1-terra')}
    config={'configurable':{'thread_id':req['nome'],'perfil':req['perfil']}}
    out = {}
    trilha = []
    marcas = []
    with SqliteSaver.from_conn_string(str(Path(os.environ['PREV_CONVERSAS'])/'streamlit.sqlite')) as check:
        grafo=servidor.grafo.builder.compile(checkpointer=check)
        for modo,evento in grafo.stream(entrada,config=config,stream_mode=['custom','updates']):
            if modo=='custom' and isinstance(evento,dict) and 'observacao_32' in evento:
                sinais=evento['observacao_32']
                trilha += [str(s['nome']) for s in sinais['spans'] if s.get('tipo')=='tool']
                marcas += [{k:m[k] for k in ('etapa','estado','chamadas','timeouts','repeticoes','tokens') if k in m}
                           for m in sinais.get('marcas',[]) if m.get('etapa') in ('fidelidade_37','agent_router','resiliencia_38','resumo_consenso')]
            if modo=='updates':
                if evento.get('__interrupt__'):
                    out={'pausa':evento['__interrupt__'][0].value}
                if evento.get('atendimento_31',{}).get('entrega'):
                    out={'entrega':evento['atendimento_31']['entrega']}
    if not out:
        raise RuntimeError("O grafo terminou sem resultado.")
    if 'pausa' in out:
        proposta=pendencia(out['pausa']['id'])
        out['pausa']['campos']={k:proposta[k] for k in ('tipo','pergunta','mensagem','opcoes','alternativas','motivo','fontes','texto','resumo','proposta','ente','orientacao') if proposta.get(k)}
    if 'entrega' in out:
        v=out['entrega']
        if v.get('id')!=p or v.get('turno')!=req['turno']:
            raise RuntimeError("Identidade da resposta incompatível com o pedido.")
        app=servidor.montar()
        thread,banco,_=app.caminhos_26(req['nome'])
        registro=next(row for row in reversed(app.sup21.resumo(banco)) if row['id']==p and row['thread']==thread)
        auditor=registro.get('fidelidade_37') or {}
        for m in marcas:
            if m['etapa']=='fidelidade_37' and auditor:
                m.update(estado=auditor.get("status"),chamadas=auditor.get("chamadas",0))
        fim=v.get('final') or {}
        if v.get('status')=='retida':
            fim={'resposta':'O Supervisor reteve a proposta após a verificação de segurança ou fidelidade. Nenhum rascunho foi publicado.', 'fontes':[], 'limitacoes':[]}
        out={'status':v.get('status'),'final':fim}
    out.update(ferramentas=trilha,controles=marcas)
    return gov.mascarar(out)


if __name__=='__main__':
    req=json.loads(sys.stdin.buffer.read().decode('utf-8'))
    try:
        with redirect_stdout(sys.stderr):
            resultado=rodar(req)
    except Exception as erro:
        if req.get('modo') in ('lab_ok','lab_veto') and os.environ.get('DIAG_LOCAL')=='1':
            traceback.print_exc()
        resultado={'erro':type(erro).__name__}
    sys.stdout.buffer.write(json.dumps(resultado,ensure_ascii=False,default=str).encode('utf-8'))
