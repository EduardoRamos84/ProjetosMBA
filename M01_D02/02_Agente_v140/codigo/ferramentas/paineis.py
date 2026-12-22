"""Navegação e comandos da extensão. Nenhum comando remoto é disparado por uma simples troca de tela."""
from datetime import datetime
from html import escape
from pathlib import Path
import importlib.util
import os
import json
import re
import io
import sys
import zipfile
import streamlit as st
from . import visual as ui, historico as arq, memoria as mem, opcoes as opt, auditoria as au

PAGINAS=['Atendimento','Histórico','Auditoria 40K','Arquitetura']
SS=st.session_state


def navegar(pagina):
    SS.pagina=pagina
    for k in ('autorizar','pendente','detalhe_40','envio_ls','texto_ls','monitor_remoto','juiz_semantico','permitir_custo','permitir_ls'):
        SS.pop(k,None)


def ir():
    pagina=SS.get('pagina',PAGINAS[0])
    with st.container(key='nav40',horizontal=True,gap='small'):
        for i,p in enumerate(PAGINAS):
            st.button(p,key='aba'+str(i),type='primary' if pagina==p else 'secondary',
                      on_click=navegar,args=(p,))
    return pagina


def trocar(uid):
    try:nova=arq.retomar(uid)
    except (ValueError,OSError):
        SS.falha_arquivo='O histórico mudou. Atualize a página.'
        return
    if 'sessao' in SS:SS.sessao.limpar()
    for k in list(SS):
        if k in ('entrada','perfil','responsavel','chave_ui','url_ui','publica_ui','acesso_temporario','nome_j','avulsa','lote','modalidade','pagina') or k.startswith('opt_'):
            SS.pop(k,None)
    SS.sessao=nova
    SS.area='Agente v140 · APIs' if nova.modo=='online' else 'Consulta local'
    if nova.perfil:
        SS.perfil=nova.perfil[1]
        SS.responsavel=nova.perfil[2]
    navegar('Atendimento')


def recentes(ativa):
    itens=arq.listar()
    if not itens:return
    ui.secao('Conversas recentes')
    with st.container(key='recentes'):
        for item in itens[:4]:
            s=item['titulo']
            if len(s)>39:s=s[:37]+'…'
            st.button(('● ' if ativa.uid==item['id'] and not ativa.encerrada else '')+s,
                    key='abrir_'+item['id'],on_click=trocar,args=(item['id'],),width='stretch')
        st.button('Ver histórico completo',key='todos',on_click=navegar,args=('Histórico',),width='stretch')


def escolher_ref(chave):
    mem.salvar(mem.referencias()[chave])
    SS.usar_longa=True


def painel_referencias():
    refs=mem.referencias()
    if refs:
        for k,d in refs.items():
            tema=', '.join(mem.NOMES_TEMAS[t] for t in d.get('temas',[]) if t in mem.NOMES_TEMAS)
            with st.container(border=True):
                a,b,c=st.columns([3,1,1],vertical_alignment='center')
                a.markdown('**'+mem.resumo(d)+'**')
                a.caption((tema or 'Sem assunto específico')+(' · ativa' if d['ativa'] else ''))
                b.button('Ativa' if d['ativa'] else 'Usar',disabled=d['ativa'],key='usar_'+k,on_click=escolher_ref,args=(k,),width='stretch')
                c.button('Remover',key='remover_'+k,on_click=mem.apagar,args=(k,),width='stretch')
    else:st.info('Nenhuma referência salva. Consulte um ente e clique em Salvar referência.')
    if mem._antiga().is_file() and st.button('Copiar a referência da R3',key='r3_import'):
        if mem.importar_r3():st.rerun()
        st.caption('A R3 não tem uma preferência ativa.')
    st.caption('A referência ativa só entra em uma nova pergunta compatível quando você permite. Uma nova cidade informada tem prioridade.')


def historico():
    st.title('Histórico',anchor=False)
    st.caption('Conversas e referências ficam neste perfil do computador. Quem usa a mesma conta do sistema pode acessá-las.')
    t1,t2=st.tabs(['Conversas','Memória de longo prazo'])
    with t2:painel_referencias()
    with t1:
        a,b=st.columns([2,1])
        filtro=a.text_input('Buscar pelo título ou identificador',placeholder='Digite um nome ou um trecho…',key='busca_hist')
        area=b.selectbox('Ambiente',['Todos','Agente v140 · APIs','Consulta local'],key='esc_hist')
        itens=arq.listar({'Todos':None,'Consulta local':'local','Agente v140 · APIs':'online'}[area],filtro)
        if not itens:st.info('Nenhuma conversa persistente encontrada para este filtro.')
        for item in itens:
            uid=item['id']
            with st.container(border=True):
                a,b=st.columns([4,1],vertical_alignment='center')
                a.html('<div class="hist-tit" translate="no">'+escape(item['titulo'])+'</div>')
                data=datetime.fromisoformat(item['alterada']).astimezone().strftime('%d/%m/%Y · %Hh%M')
                a.caption(('Bloco 40' if item['modo']=='online' else 'Local')+' · '+str(item['total'])+' turnos · '+data+
                          (' · Aguardando ação' if item['pendente'] else ''))
                b.button('Reabrir',key='reabrir_'+uid,on_click=trocar,args=(uid,),width='stretch')
                with st.expander('Gerenciar conversa'):
                    st.text(item['nome'])
                    nome=st.text_input('Título',value=item['titulo'],max_chars=90,key='tit_'+uid)
                    if st.button('Renomear',key='ren_'+uid):
                        try:
                            arq.renomear(uid,nome)
                            if SS.sessao.uid==uid:SS.sessao.titulo=nome
                            st.rerun()
                        except ValueError as e:st.warning(str(e))
                    excluir=st.checkbox('Excluir a conversa, as pausas e as evidências locais desta cópia',key='check_'+uid)
                    if st.button('Excluir definitivamente',key='del_'+uid,disabled=not excluir):
                        arq.excluir(uid)
                        if SS.sessao.uid==uid:
                            from agente import Conversa
                            SS.sessao=Conversa(persistir=True)
                            SS.pop('autorizar',None)
                        SS.pop('detalhe_40',None)
                        st.rerun()


def revogar():
    SS.pop('autorizar',None)
    SS.pop('pendente',None)


def definir(c):
    cfg=opt.validar(c.ajustes)
    cfg['avulsa']=not c.persistir
    def sel(label,k,opcoes,container=st):
        cfg[k]=container.selectbox(label,opcoes,index=opcoes.index(cfg[k]),key='opt_'+k,on_change=revogar)
    def num(label,chave,ref,mn,mx,col):
        ref[chave]=col.number_input(label,min_value=mn,max_value=mx,value=ref[chave],step=1,key='opt_n_'+chave,on_change=revogar)
    def tarifas(k,nomes):
        d=cfg[k]['tarifas']
        valor=st.text_input('Tarifas de '+nomes+' em USD por milhão, no formato JSON',value=json.dumps(d),key='opt_tar_'+k,on_change=revogar)
        try:cfg[k]['tarifas']=json.loads(valor or '{}')
        except ValueError:cfg[k]['tarifas']={'?':[]}
    problemas=[]
    with st.expander('Configurar o Bloco 40J'):
        a,b,d,e=st.tabs(['Modelos e fontes','Execução','Prazos e custos','LangSmith'])
        with a:
            sel('Modelo principal','principal',opt.PAPEIS['principal'])
            l,r=st.columns(2)
            sel('Triagem','triagem',opt.PAPEIS['triagem'],l)
            sel('Equipe normativa','normativo',opt.PAPEIS['normativo'],r)
            sel('Base de pesquisa','base',['SUPABASE','FAISS','HIBRIDO'],l)
            sel('Auditor de fidelidade','auditor',['gpt-6.1-terra','gpt-6-luna','gpt-6.2-sol'],r)
            if cfg['base']!='SUPABASE':
                st.caption('Defina FAISS_NACIONAL_PASTA no .env com a pasta do índice nacional da v140. O aplicativo não recria o índice.')
            else:st.caption('Pesquisa vetorial no Supabase. Brave e Tavily são opcionais para consultas web.')
        with b:
            st.caption('Em Persistente, cada turno grava o estado da conversa. Avulsa usa um grafo novo por pergunta e dispensa o histórico.')
            cfg['executor']=st.text_input('Operador declarado · em branco usa o responsável',value=cfg['executor'],key='opt_executor',on_change=revogar,disabled=bool(c.perfil))
            x,y=st.columns(2)
            num('Delegações por turno','max_turno',cfg,1,50,x)
            num('Delegações por conversa','max_conversa',cfg,1,2000,y)
            cfg['tecnico']=st.radio('Visualização',['Técnico','Usuário'],horizontal=True,index=0 if cfg['tecnico'] else 1,key='opt_tecnico',on_change=revogar)=='Técnico'
            cfg['local']=st.checkbox('Registrar rastros locais da 40K',value=cfg['local'],key='opt_local',on_change=revogar)
            cfg['acompanhar']=st.checkbox('Acompanhar etapas e tempo de execução',value=cfg['acompanhar'],key='opt_acomp',on_change=revogar)
            if c.persistir:
                st.checkbox('Receber novas perguntas durante o processamento',key='opt_fila_viva',help='Permite enfileirar novas perguntas e pausar a fila enquanto um pedido está em execução.')
            cfg['plataforma']=st.checkbox('Usar o Agent Server local da LangGraph Platform',value=cfg['plataforma'],key='opt_srv',on_change=revogar)
            st.caption('O grafo embutido é o padrão. O servidor opcional usa o SDK com autenticação em 127.0.0.1. Ele é iniciado e encerrado a cada envio. O estado persistente permanece no SQLite.')
            if cfg['plataforma'] and not (Path(sys.executable).parent/('langgraph.exe' if os.name=='nt' else 'langgraph')).is_file():
                problemas.append('O Agent Server requer o complemento da plataforma. Execute INSTALAR_EXTRAS.bat ou use o grafo embutido.')
            from .avisos import opcoes as alertas
            alertas()
            cfg['juiz']=st.checkbox('Ativar juiz semântico adicional · pode haver cobrança',key='juiz_semantico',on_change=revogar)
            cfg['monitor']=st.checkbox('Avaliar cada entrega com modelo · pode haver cobrança',key='monitor_remoto',on_change=revogar)
            if cfg['monitor']:sel('Modelo de avaliação','modelo_monitor',['gpt-6-luna','gpt-6.1-terra'])
        with d:
            st.caption('Prazos em segundos. Confira os limites dos provedores antes de aumentar o número de chamadas.')
            x,y,z=st.columns(3)
            for i,(k,l) in enumerate([('api','API'),('csv','CSV'),('vetor','Vetores'),('pdf','PDF'),('web','Web'),('especialista','Especialista')]):
                num(l,k,cfg['prazos'],1,540,(x,y,z)[i%3])
            num('Tentativas','tentativas',cfg['prazos'],1,3,x)
            num('Extras','extras',cfg['prazos'],0,2,y)
            num('Operações','operacoes',cfg['prazos'],1,100,z)
            tarifas('prazos','repetição')
            st.markdown('**Fidelidade e correção**')
            x,y,z=st.columns(3)
            for k,l,col in [('segundos','Chamada',x),('etapa','Etapa',y),('turno','Turno',z)]:
                num(l,k,cfg['fidelidade'],1,540,col)
            cfg['fidelidade']['corrigir']=st.checkbox('Correção adaptativa',value=cfg['fidelidade']['corrigir'],key='opt_adapt',on_change=revogar)
            tarifas('fidelidade','auditor e worker')
            st.markdown('**Consenso por proposição**')
            v=cfg['consenso']
            x,y,z=st.columns(3)
            num('Rodadas','rodadas',v,1,5,x)
            num('Chamadas','chamadas',v,0,15,y)
            v['usd']=z.number_input('Teto estimado em USD',min_value=0.,value=float(v['usd']),key='opt_usd',on_change=revogar)
            v['criterio']=st.selectbox('Critério',['suficiencia','presenca'],index=0 if v['criterio']=='suficiencia' else 1,key='opt_criterio',on_change=revogar)
            tarifas('consenso','demais e normativo')
            st.caption('Zero desativa o teto monetário. Para estimar custo, preencha pares de tarifas de entrada e saída. Exemplo de formato {"demais":[1,2],"normativo":[1,2]}.')
        with e:
            cfg['remoto']=st.checkbox('Autorizar o envio dos rastros ao LangSmith',key='envio_ls',on_change=revogar)
            cfg['projeto']=st.text_input('Projeto LangSmith',value=cfg['projeto'],key='opt_projeto',on_change=revogar,max_chars=70)
            cfg['textos']=st.checkbox('Incluir pergunta e resposta pública após filtragem',key='texto_ls',disabled=not cfg['remoto'],on_change=revogar) and cfg['remoto']
            st.caption('O envio é opcional e pode consumir cota. Com o envio ativo, o nome técnico da conversa acompanha os metadados. Use nomes neutros.')
    deps={'Groq':'langchain_groq','Google':'langchain_google_genai','Anthropic':'langchain_anthropic'}
    if not cfg['principal'].startswith('Google') and any(cfg[k].startswith('Google') for k in opt.PAPEIS):
        deps['Google']='google.genai' if importlib.util.find_spec('google') else 'google'
    for prefix,mod in deps.items():
        if any(cfg[k].startswith(prefix) for k in opt.PAPEIS) and not importlib.util.find_spec(mod):
            problemas.append(f'Para usar {prefix}, execute INSTALAR_EXTRAS.bat.')
    try:cfg=opt.validar(cfg)
    except (ValueError,TypeError) as e:
        problemas.append(str(e)[:140] if isinstance(e,ValueError) else 'Confira os limites informados.')
    for msg in problemas:st.warning(msg)
    return cfg,not problemas


def download(c):
    """Exportação explícita, sem banco de checkpoints, .env ou cliente de modelo."""
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('conversa.json',json.dumps(c.historico,ensure_ascii=False,indent=2))
        raiz=c.dados/'v140'/'logs'
        for f in raiz.rglob('*.json'):
            if f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(raiz.resolve()):
                z.write(f,'logs/'+f.relative_to(raiz).as_posix())
        fila=opt.pasta_grafo(c.dados)/('cooperacao_31I_'+c.nome+'.fila.json')
        if fila.is_file():
            z.writestr('fila_eventos.json',json.dumps(json.loads(fila.read_text(encoding='utf8'))['eventos'],ensure_ascii=False))
        for k in (fila.with_suffix('.controle.jsonl'),):
            if k.is_file():z.write(k,'operador.jsonl')
    return buf.getvalue()


def renderizar(rep):
    for chave,r in rep['resultados'].items():
        with st.expander(au.ler_celulas()[chave]['titulo'],expanded=len(rep['resultados'])==1):
            if r.get('erro'):
                st.warning('Leitura incompleta · '+r['erro']+'. Verifique se há uma entrega concluída e se os dados se referem à mesma conversa.')
            for html in r.get('html',[]):
                # O painel da aula usa um iframe interno isolado com os dados tratados pelo módulo da v140.
                st.iframe(html,height=910)
            for nome,dot in r['graficos'].items():
                st.markdown('**'+nome+'**')
                st.graphviz_chart(dot,width='stretch',height=760 if nome=='Atendimento' else 'content')
                st.download_button('Baixar grafo DOT',dot,file_name=nome+'.dot',key='grafo_'+nome)
            if r['texto']:
                st.code(r['texto'],language='python' if chave[2] in 'ABCDEFGH' else None,wrap_lines=True)
    if rep['arquivos']:
        st.success(f"{len(rep['arquivos'])} arquivo(s) gravado(s) junto à conversa.")
        st.text('\n'.join(rep['arquivos']))


def arquitetura():
    st.title('Arquitetura do Bloco 40',anchor=False)
    st.caption('Explore o grafo montado pela v140 e as funções que o compõem. A leitura é local.')
    grupos={'40I · Atendimento, serviço e consenso':['40I'],'40I.1 · Auditoria ética':['40I.1'],
            '40I.2 · Auditoria de fidelidade':['40I.2'],
            '40A a 40H · Código das delegações':[x for x in au.CELULAS if x[2] in 'ABCDEFGH']}
    chave=st.selectbox('Visualização',list(grupos),key='visual_40')
    try:
        with st.spinner('Lendo a estrutura do agente…'):
            if chave not in SS.get('grafos',{}):
                resultado=au.executar(grupos[chave])
                SS['grafos']={**SS.get('grafos',{}),chave:resultado}
            renderizar(SS.grafos[chave])
    except Exception as exc:st.error('Falha na visualização da arquitetura · '+type(exc).__name__)


def medir(c):
    linhas=[]
    for i in c.historico:
        e=i.get('execucao') or {}
        rec=i.get('rastro') or {}
        if not i.get('turno_grafo'):continue
        linha={'Turno':i['turno_grafo'],'Status':i['status'],'Segundos':i['tempo'],
               'Base':i.get('base','—'),'Ferramentas':len(i.get('ferramentas',[])),
               'Rastro':rec.get('remoto','desligado'),'Tokens':None}
        if rec.get('trace_id') and re.fullmatch('[0-9a-f-]{36}',rec['trace_id']):
            arq=c.dados/'v140'/'logs'/('trace32_'+rec['trace_id']+'.json')
            if arq.is_file():
                dados=json.loads(arq.read_text(encoding='utf8'))
                valores=[s['tokens'] for s in dados.get('spans',[]) if s.get('tipo')=='llm' and s.get('tokens') is not None]
                if valores:linha['Tokens']=sum(valores)
        linhas.append(linha)
    return linhas


def auditar():
    from configuracao import diagnosticar
    from v140 import avaliacao_33 as av
    st.title('Auditoria do atendimento',anchor=False)
    st.caption('40K · Selecione uma conversa do modo Agente v140 · APIs. Consultas locais e confirmações de UF ficam fora dos turnos do grafo.')
    def revogar_auditoria():
        for k in ('permitir_custo','permitir_ls','detalhe_40'):SS.pop(k,None)
    itens=[i for i in arq.listar('online') if i['total'] or i['pendente']]
    if not itens:
        st.info('Ainda não há conversas do Bloco 40. Uma conversa persistente aparecerá aqui após o primeiro envio.')
        return
    nomes={x['id']:x['titulo']+' · '+x['nome'] for x in itens}
    ident=st.selectbox('Conversa da 40J',list(nomes),format_func=nomes.get,key='alvo_aud',on_change=revogar_auditoria)
    c=arq.retomar(ident)
    if c.pausa or c.pendente_envio:
        st.warning('Existe um pedido em aberto. Para conferir a trajetória inteira, reabra a conversa e resolva a pendência.')
    linhas=medir(c)
    if linhas:
        col=st.columns(4)
        col[0].metric('Turnos do grafo',len(linhas))
        col[1].metric('Tempo médio',str(round(sum(i['Segundos'] for i in linhas)/len(linhas),2)).replace('.',',')+' s')
        v=[i['Tokens'] for i in linhas if i['Tokens'] is not None]
        col[2].metric('Tokens registrados',f'{sum(v):,}'.replace(',','.') if v else '—')
        col[3].metric('Retidas',sum(i['Status']=='retida' for i in linhas))
        with st.expander('Tempos, chamadas e tokens por turno'):
            st.dataframe(linhas,hide_index=True,width='stretch')
            st.caption('A duração inclui o processamento local. O total de tokens soma apenas os contadores informados nos rastros.')
    catalogo=au.ler_celulas()
    todos='Revisão local completa'
    k=st.selectbox('Etapa da avaliação',[todos]+au.LOCAL,format_func=lambda x:catalogo[x]['titulo'] if x!=todos else x,key='etapa_aud',on_change=revogar_auditoria)
    a=[x for x in au.LOCAL if x not in ('40K.8','40K.9','40K.10')] if k==todos else [k]
    params={}
    opcoes={s:v for x in a for s,v in catalogo[x]['campos'].items()}
    if k==todos:
        st.caption('Lê da 40K à 40K.7 sem chamadas externas. Escolha uma etapa específica para avaliar, registrar opinião, preparar uma regressão ou exportar.')
        params.update(AUDITORIA_COMPLETA_40=True,FORMATO_SAIDA_40='Texto simples',FORMATO_AVALIACAO_40='Texto simples')
    comparar=None
    if k=='40K':
        outras=[v for v in nomes if v!=ident]
        segunda=st.selectbox('Comparar com outra conversa',[None]+outras,
                               format_func=lambda v:nomes.get(v,'Sem comparação'),key='aud_segunda')
        if segunda:
            comparar=arq.retomar(segunda)
            params.update(COMPARAR_VERSAO_40='v140',COMPARAR_CONVERSA_40=comparar.nome)
    if k=='40K.5':a=['40K.4','40K.5']
    if k in ('40K.8','40K.9'):
        histor=av.historico(c.dados/'v140',c.nome)
        perguntas={r.get('pedido'):r['pergunta'] for r in c.historico if r.get('pedido')}
        validos={r['pedido']:f"Turno {r['turno']} · {perguntas.get(r['pedido'],r['pedido'])[:95]}" for r in histor if k=='40K.8' or r.get('candidato')}
        if not validos:
            st.info('Não há pedidos elegíveis. Uma opinião negativa na 40K.8 sinaliza um incidente para a 40K.9.')
            return
        chave='PEDIDO_40' if k=='40K.8' else 'CANDIDATO_40'
        params[chave]=st.selectbox('Entrega',list(validos),format_func=validos.get,key='aud_ped_'+k)
    detalhar=st.checkbox('Mostrar detalhes técnicos da leitura',key='det_aud')
    if k!=todos:
        with st.expander('Opções da célula',expanded=True):
            for s,(v,ops) in opcoes.items():
                if s in params or s.startswith(('CONVERSA','VERSAO','PROVEDOR_ORIGEM','CELULA_ORIGEM','COMPARAR','CONSULTAR_','ORIGEM_40')):
                    continue
                label=s.removesuffix('_40').replace('_',' ').capitalize()
                label={'LER_LANGSMITH_40':'Consultar o rastro no LangSmith','APROVAR_REVISAO_40':'Aprovar a criação do caso de regressão',
                       'ENVIAR_OPINIAO_40':'Enviar a opinião ao LangSmith','AUTORIZAR_AUDITOR_40':'Pedir parecer pago sobre todas as trajetórias',
                       'AUTORIZAR_HISTORICO_40':'Pedir nova auditoria paga do histórico','AUTORIZAR_IMPACTO_40':'Pedir parecer pago de impacto',
                       'MOSTRAR_TEXTOS_40':'Mostrar perguntas e respostas','TRACE_ID_40':'Filtrar por ID do rastro (opcional)',
                       'OPINIAO_40':'Sua opinião','GABARITO_40':'Resposta de referência revisada','ULTIMOS_40':'Últimos turnos',
                       'EXPORTAR_40':'Criar arquivo de avaliação contínua','EXPORTAR_EVIDENCIAS_40':'Gerar evidências locais por rastro'}.get(s,label)
                args=dict(key='aud_'+ident+'_'+s)
                if ops:valor=st.selectbox(label,ops,index=ops.index(v),**args)
                elif isinstance(v,bool):valor=st.checkbox(label,value=v,**args)
                elif isinstance(v,int):valor=st.number_input(label,value=v,min_value=1 if s=='ULTIMOS_40' else 0,max_value=100 if s=='ULTIMOS_40' else None,**args)
                else:valor=st.text_input(label,value=v,**args)
                params[s]=valor
    if k=='40K.6':
        params.update(CONVERSA_HISTORICA_40=c.nome,PROVEDOR_ORIGEM_40='openai')
        st.caption('O arquivo é o da conversa selecionada acima. O provedor efetivo aparece nos controles da 40K.2.')
    pago=any(params.get(x) for x in au.PAGOS)
    remoto=any(params.get(x) for x in au.REMOTOS)
    autoriza=not pago or st.checkbox('Autorizo o envio ao modelo e o possível custo desta análise',key='permitir_custo')
    envia=not remoto or st.checkbox('Autorizo o uso do LangSmith nesta operação',key='permitir_ls')
    token=(ident,c.revisao,k)
    if st.button('Executar avaliação' if k!=todos else 'Conferir registros',type='primary',key='executar_aud',disabled=not(autoriza and envia)):
        SS.pop('detalhe_40',None)
        try:
            cfg=diagnosticar(SS.get('acesso_temporario',{}),preferir_arquivo=bool(SS.get('preferir_arquivo')))
            with st.spinner('Conferindo os registros da conversa…'), arq.trava(ident):
                arq.conferir(c)
                rep=au.executar(a,c,params,credenciais=cfg.valores,autorizar_pagamento=bool(pago and autoriza),
                              autorizar_remoto=bool(remoto and envia),comparar=comparar,detalhar=detalhar)
            SS.detalhe_40=(token,rep)
        except ValueError as exc:st.warning(str(exc))
        except Exception as exc:st.error('A operação foi interrompida. Confira os registros e a configuração. '+type(exc).__name__)
    if SS.get('detalhe_40') and SS.detalhe_40[0]==token:renderizar(SS.detalhe_40[1])
    with st.expander('Exportar conversa e evidências'):
        st.caption('O ZIP inclui perguntas, respostas, controles e arquivos de avaliação. Confira o conteúdo antes de compartilhar.')
        st.download_button('Baixar evidências desta conversa',download(c),file_name='Evidencias_'+c.nome+'.zip',mime='application/zip',key='exportar_aud')
