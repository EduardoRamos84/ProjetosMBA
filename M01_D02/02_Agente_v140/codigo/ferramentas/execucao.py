"""Um processo isolado por operação. Nunca persiste as chaves na configuração da conversa."""
from pathlib import Path
from contextlib import redirect_stdout
import json
import os
import sys
import traceback


def rodar(req):
    sys.path.insert(0,str(Path.cwd()))
    import servir_31 as servico
    from transporte import Canal, plataforma, Acompanhamento
    from v140 import governanca as gov, pacote_31, observacao_32 as obs, avaliacao_33 as av
    from v140.fila import abrir_fila
    from v140.trilha_29 import registrar_operador
    from v140.telemetria_117 import alias
    if req['modo'] in ('lab_ok','lab_veto'):
        from v140.validacao.verificar_servico_110 import OUTRA, SOMENTE_TESTE
        from v140.validacao.verificar_servico_132 import NOVO
        exec(compile(SOMENTE_TESTE+NOVO,'<laboratorio da v140>','exec'),servico.__dict__)
        servico.reprovar=req['modo']=='lab_veto'
        req['texto']=OUTRA
    if req['modo']=='online' and not req.get('decisao'):
        from v140 import controle_turno
        from declaracao import vincular_pedido
        vincular_pedido(controle_turno,req['texto'])
    cfg=req['opcoes']
    nome=req['nome']
    p=req['pedido']
    perfil=req['perfil']
    app=servico.montar()
    pasta=Path(os.environ['PREV_CONVERSAS'])
    base=pasta.parents[2]/'v140'
    base.mkdir(exist_ok=True,parents=True)
    pacote_31.BASE=base
    thread,banco,arquivo=app.caminhos_26(nome)
    politica=json.loads(os.environ['PREV_POLITICA'])
    operador=os.environ['PREV_OPERADOR']
    app.preparar_politica_31(nome,politica['responsavel'],operador,politica['max_turno'],politica['max_conversa'],politica['juiz'])
    canal=Canal(cfg,perfil,nome,servico,pasta)
    remoto=bool(cfg.get('remoto'))
    opc=obs.opcoes(cfg['local'],remoto,cfg['projeto'],enviar_textos=bool(cfg.get('textos'))) if cfg['local'] or remoto else None
    if opc:opc['bloco']=40
    resultado={}
    erros=[]
    def estado_pausa():
        with app.abrir_checkpoint_sqlite(banco) as db:
            g=app.construtor_da_fila.compile(checkpointer=db)
            st=g.get_state({'configurable':{'thread_id':thread}})
            pa=app.pausa_atual_26(st)
        return pa,app.ler_pausa_26({'pendentes':[{'id':p}],'pausa':pa},nome)
    def executar(item,decisao,pausa_id):
        try:
            if item['id']!=p or item['turno']!=req['turno']:raise ValueError('Pedido divergente.')
            if decisao and not cfg['plataforma']:
                canal.pausas[nome]={'pedido':p,'id':pausa_id}
            if cfg['acompanhar']:
                from types import SimpleNamespace
                real=canal.api
                class Acrescentar:
                    runs=Acompanhamento(real.runs)
                    def __getattr__(self,nome):return getattr(real,nome)
                canal.api=Acrescentar()
            dados=canal.executar(nome,perfil,cfg['avulsa'],cfg['tecnico'],cfg['acompanhar'],
                                  item,decisao,pausa_id,monitor=opc)
            resultado.update(dados)
            if dados.get('pausa'):
                return {k:dados['pausa'][k] for k in ('id','tipo')}
            executar.resultado_95=(p,dados['status'])
        except Exception as exc:
            erros.append(exc)
            raise
    try:
        with plataforma(canal,cfg,nome,perfil), abrir_fila(arquivo,executar) as fila:
            estado=fila.estado()
            if req.get('decisao'):
                pa,proposta=estado_pausa()
                if pa['id']!=req['pausa_id']:raise ValueError('Confirmação desatualizada.')
                resposta=app.decidir_26(proposta,req['decisao'])
                registrar_operador(arquivo,'decidir',operador,politica['responsavel'],p,req['decisao'].get('escolha','complemento'))
                fila.retomar(p,resposta,pausa_id=pa['id'])
            elif req.get('recuperar') and estado['pendentes']:
                if estado['pendentes'][0]['id']!=p:raise ValueError('Outro turno aguarda atendimento.')
                if estado['situacao']=='pausada':resultado.update(pausa=estado['pausa'])
                else:fila.retomar(p)
            elif req.get('recuperar') and any(e['pedido']==p and e['evento']=='fim' for e in estado['eventos']):
                reg=next(x for x in app.sup21.resumo(banco) if x['id']==p)
                resultado.update(id=p,turno=reg['turno'],status=reg['status'],final=reg['final'],recuperado=True)
            else:
                if estado['pendentes']:raise ValueError('Conclua a fila anterior.')
                fila.enviar(req['texto'],identificador=p)
            fila.aguardar()
            if erros:raise erros[0]
        if not resultado:raise RuntimeError('Sem entrega.')
        evento=canal.eventos[-1] if canal.eventos else {}
        recibo=evento.get('observacao_32',{})
        trilha=[]
        marcas=[]
        if recibo.get('trace_id') and cfg['local']:
            tr=obs.ler(base/'logs',conversa=nome,trace_id=recibo['trace_id'],bloco=40,limite=1)
            if tr:
                trilha=[s['nome'] for s in tr[0].get('spans',[]) if s.get('tipo')=='tool']
                marcas=[{k:m[k] for k in ('etapa','estado','chamadas','timeouts','repeticoes','tokens') if k in m}
                     for m in tr[0]['marcas'] if m.get('etapa') in ('fidelidade_37','agent_router','resiliencia_38','resumo_consenso')]
        out={'ferramentas':trilha,'controles':marcas,'rastro':recibo,'execucao':evento}
        if resultado.get('pausa'):
            pa,proposta=estado_pausa()
            out['pausa']=dict(pa,pedido=p,campos={k:proposta[k] for k in ('tipo','pergunta','mensagem','opcoes','alternativas','motivo','fontes','texto','resumo','proposta','ente','orientacao') if proposta.get(k)})
        else:
            if resultado.get('id')!=p or resultado.get('turno',1)!=req['turno']:raise RuntimeError('Entrega inválida.')
            if banco.is_file() and not cfg['avulsa']:
                registros=app.sup21.resumo(banco)
                reg=next(x for x in reversed(registros) if x['id']==p and x['thread']==thread)
                auditor=reg.get('fidelidade_37') or {}
                for marca in marcas:
                    if marca['etapa']=='fidelidade_37' and auditor:
                        marca.update(estado=auditor.get('status'),chamadas=auditor.get('chamadas',0))
            fim=resultado.get('final',{})
            if resultado['status']=='retida':
                fim={'resposta':'O Supervisor reteve a proposta. Nenhum rascunho foi publicado.'+(' Abra uma conversa persistente para revisão humana.' if cfg['avulsa'] else ''),'fontes':[],'limitacoes':[]}
            out.update(status=resultado['status'],final=fim,roteamento=resultado.get('router_35'),base=cfg['base'])
            if evento and not resultado.get('sem_retomada'):
                try:
                    juiz=av.modelo(cfg['modelo_monitor']).with_structured_output(av.OnlineGrade) if cfg['monitor'] else None
                    ant={}
                    if banco.is_file() and not cfg['avulsa']:
                        anteriores=[t for t in registros if t.get('thread')==thread and t['turno']<reg['turno'] and t.get('final')]
                        if anteriores:
                            t=anteriores[-1]
                            ant[nome]=dict(pergunta=t.get('pergunta',''),resposta=t['final'].get('resposta','')[:1200])
                    monitor=av.criar_monitor(base,juiz,(opc or {}).get('cliente'),cfg['modelo_monitor'],ant)
                    monitor(nome,evento,resultado)
                    out['monitor']=av.escolher(av.historico(base,nome),p)
                except Exception as e:out['monitor']={'estado':'pendente','erro':type(e).__name__}
        return gov.mascarar(out)
    finally:
        if opc and opc.get('cliente'):opc['cliente'].close()


if __name__=='__main__':
    req=json.loads(sys.stdin.buffer.read().decode('utf-8'))
    try:
        with redirect_stdout(sys.stderr):resultado=rodar(req)
    except Exception as erro:
        if os.getenv('RPPS_DIAG_TESTE') or req['modo'].startswith('lab') and os.getenv('DIAG_LOCAL'):
            traceback.print_exc()
        resultado={'erro':type(erro).__name__}
    sys.stdout.buffer.write(json.dumps(resultado,ensure_ascii=False).encode())
