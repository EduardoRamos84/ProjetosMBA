"""Interface de avaliação e operação do Agente Previdenciário."""
import json
import sqlite3
from pathlib import Path
import sys
from html import escape
from zipfile import BadZipFile

import streamlit as st

RAIZ=Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0,str(RAIZ))
st.set_page_config(page_title="Agente RPPS · v140 Final",page_icon="🏛️",
                   layout="wide",initial_sidebar_state="auto")
from agente import Conversa, comando_sair, laboratorio, OBRIGATORIAS
from configuracao import diagnosticar
from ferramentas import memoria as mem, visual as ui
from ferramentas import paineis as painel, historico as arq, opcoes as opt
from ferramentas import fila_interativa as fila, avisos
from preparar_base import preparar
from v140 import governanca as gov


@st.cache_resource(show_spinner="Conferindo os recortes do CADPREV…")
def iniciar():
    return preparar(verificar=True)


st.html(RAIZ/'ferramentas/tela.css')
try:
    n_bases=iniciar()
except (OSError,ValueError,BadZipFile):
    st.error("A base está ausente ou diferente da distribuição. Extraia a pasta completa em um diretório novo e execute preparar_base.py.")
    st.stop()

SS=st.session_state
if 'trabalho' in SS:fila.tela(st,SS)
if 'ajustes_fila' in SS:
    for k,v in SS.pop('ajustes_fila').items():SS[k]=v
if SS.pop('fim_atendimento',False):avisos.avisar()
if 'sessao' not in SS:
    SS.sessao=Conversa(persistir=True)


def encerrar():
    SS.sessao.encerrar()


if SS.sessao.encerrada:
    # Sempre antes da criação dos widgets. Nenhum segredo digitado passa à próxima conversa.
    for k in ('laboratorio','pendente','ocorrencia','autorizar','entrada','acesso_temporario',
              'preferir_arquivo','chave_ui','url_ui','publica_ui','responsavel','aviso_memoria','erro_memoria'):
        SS.pop(k,None)


def limpar():
    SS.sessao.limpar()
    SS.sessao=Conversa(persistir=SS.get('modalidade','Persistente')!='Avulsa')
    painel.navegar('Atendimento')
    for k in list(SS):
        if k in ('nome_j','lote','falha_arquivo') or k.startswith('opt_'):SS.pop(k,None)
    for k in ('laboratorio','pendente','ocorrencia','autorizar','entrada'):
        SS.pop(k,None)


def esquecer():
    limpar()
    for k in ('acesso_temporario','preferir_arquivo','chave_ui','url_ui','publica_ui','responsavel'):
        SS.pop(k,None)


def voltar_local():
    esquecer()
    SS.area='Consulta local'


def revogar():
    SS.pop("autorizar",None)
    SS.pop("pendente",None)


def usar_acesso():
    # Os três campos opcionais ficam apenas na sessão do navegador atual.
    novos = {k:(SS.get(campo) or '').strip() for k,campo in zip(
        OBRIGATORIAS, ('chave_ui','url_ui','publica_ui')) if (SS.get(campo) or '').strip()}
    if novos:
        SS.acesso_temporario={**SS.get('acesso_temporario',{}),**novos}
    revogar()


def configurar(ajustes):
    obrig=opt.exigidas(opt.validar(ajustes))
    temporario=SS.get('acesso_temporario',{})
    cfg=diagnosticar(temporario,preferir_arquivo=bool(SS.get('preferir_arquivo')),opcoes=ajustes)
    if cfg.conflito:
        st.checkbox("Usar o .env quando houver valores diferentes no ambiente",key='preferir_arquivo',
                    on_change=revogar,disabled=bool(sessao.perfil))
    if not cfg.pronta:
        st.subheader("Conferir o acesso às APIs")
        st.write("Abra o arquivo indicado abaixo, ajuste os campos pendentes e clique em **Reler .env**. A conferência é local e não consome créditos.")
    with st.expander("Diagnóstico do .env",expanded=not cfg.pronta):
        st.caption("Arquivo usado pelo Streamlit" if cfg.arquivo else "Local procurado pelo Streamlit")
        st.text(str(RAIZ/(cfg.arquivo or '.env')))
        if cfg.arquivo:
            st.caption(f"{cfg.linhas} de {len(obrig)} nomes obrigatórios reconhecidos no arquivo. Os valores ficam ocultos.")
        for k in obrig:
            falha=cfg.problemas.get(k)
            cor='#995204' if falha else '#086e5f'
            st.markdown('<div class="configlinha"><code translate="no">'+k+'</code><span>'+
                escape(cfg.origem[k])+'</span><b style="color:'+cor+'">'+
                escape(falha or "Formato aceito")+'</b></div>',unsafe_allow_html=True)
        for aviso in cfg.avisos:
            st.caption(aviso)
        st.caption("A conferência verifica a presença e o formato. O acesso aos provedores depende da conta e será usado ao enviar uma pergunta autorizada.")
        st.button("Reler .env",key='reler',on_click=revogar)
    if not sessao.perfil:
        with st.expander("Preencher ou corrigir apenas nesta sessão"):
            st.caption("Opcional. Use somente no seu computador. Preencha apenas o que deseja substituir. Não envie chaves na conversa.")
            with st.form('credenciais_locais',clear_on_submit=True):
                st.text_input("Chave da OpenAI",type='password',key='chave_ui',autocomplete="off")
                st.text_input("URL do projeto Supabase",type='password',key='url_ui',autocomplete="off")
                st.text_input("Chave publicável do Supabase",type='password',key='publica_ui',autocomplete="off")
                st.form_submit_button("Usar nesta sessão",on_click=usar_acesso)
    if temporario:
        st.button("Esquecer chaves da sessão e limpar conversa",key="esquecer",on_click=esquecer)
    return cfg


def salvar_referencia():
    try:
        mem.salvar(SS.sessao.memoria)
        SS.usar_longa=True
        SS.aviso_memoria='Referência salva. Abra uma nova conversa para testar.'
    except (ValueError,KeyError,OSError,sqlite3.Error):
        SS.erro_memoria='Não consegui gravar a preferência local. Confira a permissão de escrita.'


def esquecer_referencia():
    try:
        mem.apagar()
        SS.pop('usar_longa',None)
        SS.aviso_memoria='Preferência apagada. A conversa atual foi mantida.'
    except (OSError,sqlite3.Error):
        SS.erro_memoria='Não consegui apagar a preferência local.'


def quadro_memoria(sessao):
    try:
        salva=mem.ler()
    except (ValueError,OSError,sqlite3.Error):
        st.warning("Não foi possível ler o SQLite local. A memória da sessão continua disponível.")
        salva={}
    ui.secao("Referência local")
    ativa=mem.resumo(sessao.memoria)
    if ativa:
        st.html('<div class="indicador" translate="no"><b>Memória da sessão</b>'+escape(ativa)+'</div>')
    if salva:
        st.html('<div class="indicador" translate="no"><b>Memória de longo prazo</b>'+escape(mem.resumo(salva))+'</div>')
    if not sessao.encerrada and (not ativa or ativa!=mem.resumo(salva) or sessao.memoria.get("temas")!=salva.get("temas")):
        st.button("Atualizar referência" if salva else "Salvar referência",
                  key='gravar_memoria',on_click=salvar_referencia,width='stretch',disabled=not ativa)
    if salva:
        if 'usar_longa' not in SS:
            SS.usar_longa=True
        usar=st.checkbox('Usar em novas conversas',key='usar_longa')
        st.button('Apagar referência salva',on_click=esquecer_referencia,key='apagar_memoria',width='stretch')
    else:
        usar=False
    if 'aviso_memoria' in SS:
        st.caption(SS.pop('aviso_memoria'))
    if 'erro_memoria' in SS:
        st.error(SS.pop('erro_memoria'))
    st.caption('A referência guarda o ente, a UF, o ano e os temas. Gerencie as referências em Histórico.')
    return salva,usar


def preparar_exemplo(p):
    SS.pendente=p


def trilha(r):
    audit=next((x for x in r.get('controles',[]) if x.get('etapa')=='fidelidade_37'),{})
    nomes={'agenttool_cadastro':'Equipe cadastral','agenttool_normas':'Equipe normativa',
           'agenttool_temporal':'Especialista temporal'}
    atos=r.get('ferramentas',[])
    delegacoes=[x for x in atos if x in nomes]
    if audit.get('estado'):
        st.caption("Parecer independente · "+str(audit['estado']))
    with st.expander("Ver percurso e controles",expanded=r.get('modo','').startswith('lab')):
        if r.get('turno_grafo'):
            st.caption('Bloco 40 · chamada '+str(r['turno_grafo'])+' desta conversa')
        for campo,rotulo in [('execucao','Execução'),('rastro','Rastreamento'),('monitor','Avaliação do turno')]:
            if r.get(campo):
                st.caption(rotulo)
                st.json(r[campo],expanded=False) if isinstance(r[campo],(dict,list)) else st.text(str(r[campo]))
        ctx=r.get('contexto',{})
        if ctx.get('origem') and r.get('via') not in ('Memória','Confirmação'):
            st.caption("Pergunta encaminhada para consulta")
            st.text(ctx['consulta'])
        if 'passos' in r:
            for passo in r['passos']:st.text(passo)
        elif delegacoes:
            for i,t in enumerate(delegacoes,1):
                st.write(f"{i}. Supervisor → {nomes[t]} → Supervisor")
        elif not atos:
            st.caption("Nenhuma delegação registrada.")
        outros=[t for t in atos if t not in nomes]
        if outros:st.caption("Consultas registradas · "+" · ".join(outros))
        for c in r.get('controles',[]):
            rotulo={'fidelidade_37':'Auditoria de fidelidade','resiliencia_38':'Controle de tempo',
                    'agent_router':'Roteamento','resumo_consenso':'Consenso'}.get(c['etapa'],c['etapa'])
            v=[str(c.get('estado') or 'registrado')]
            if 'chamadas' in c:v.append(str(c['chamadas'])+' chamadas')
            if 'timeouts' in c:v.append(str(c['timeouts'])+' prazos esgotados')
            st.text(rotulo+" · "+" · ".join(v))


def saida(r):
    fim=r.get('final',{})
    with st.container(key='retorno_'+str(r['turno']),border=True):
        atual=bool(sessao.escolha_uf and sessao.historico and r is sessao.historico[-1])
        ui.cabecalho(r,atual)
        ctx=r.get("contexto",{})
        if ctx.get("uf_confirmada") and r.get("via")!='Confirmação':
            st.html('<div class="retomada" translate="no"><b>Consulta retomada</b>'+escape(ctx['consulta'])+'</div>')
        if r.get('status')=='retida':
            st.warning(fim.get('resposta','A publicação foi retida.'))
        else:
            ui.texto_resposta(fim.get('resposta',''),r.get('modo')=='local')
        for limite in fim.get('limitacoes') or []:
            st.caption("Limite · "+str(limite))
        if fim.get('fontes'):
            with st.expander("Fontes consultadas",expanded=False):
                for fonte in fim['fontes']:
                    st.text(str(fonte))
        local=r.get('conferencia_local')
        if local:
            st.markdown("**Conferência separada no CADPREV local**")
            st.caption("O Bloco 40 pediu uma identificação já conhecida. A leitura abaixo usa os arquivos locais e preserva o parecer original.")
            ui.texto_resposta(local['resposta'],True)
            with st.expander("Fontes da conferência local"):
                for fonte in local['fontes']:
                    st.text(str(fonte))
        if modo!="Agente v140 · APIs" or opcoes.get("tecnico"):trilha(r)


with st.sidebar:
    ui.marca()
    modo=st.radio("Ambiente",['Consulta local','Agente v140 · APIs','Laboratório'],
                  key='area',on_change=esquecer,label_visibility='collapsed')
    if modo!='Laboratório':
        st.button("Nova conversa",key="nova",width="stretch",on_click=limpar)
        if not SS.sessao.encerrada:
            st.button("Encerrar conversa",key="encerrar",width="stretch",on_click=encerrar)
            st.caption('Digite “sair” para encerrar a conversa.')
            with st.expander("Opções da conversa"):
                st.radio("Modalidade",["Persistente","Avulsa"],key="modalidade",horizontal=True,
                         on_change=limpar,disabled=bool(SS.sessao.revisao or SS.sessao.historico or SS.sessao.pausa))
                if SS.sessao.persistir:
                    if SS.sessao.revisao:st.text(SS.sessao.nome)
                    else:st.text_input('Nome opcional da conversa',key='nome_j',max_chars=60,placeholder='Ex. Pesquisa_01')
                    st.caption('O histórico fica salvo neste computador. Use nomes sem dados pessoais.')
                else:st.caption('Cada nova pergunta começa sem o contexto anterior. O conteúdo desta aba é descartado ao encerrar.')
    sessao=SS.sessao
    preferencia,usar=quadro_memoria(sessao) if modo!='Laboratório' and sessao.persistir else ({},False)
    salva=preferencia if usar else {}
    perfil='Técnico'
    operador='Eduardo Ramos'
    habilitado=True
    if modo=='Agente v140 · APIs' and not sessao.encerrada:
        ui.secao("Revisão")
        if sessao.perfil:
            if 'perfil' not in SS:SS.perfil=sessao.perfil[1]
            if 'responsavel' not in SS:SS.responsavel=sessao.perfil[2]
        perfil=st.selectbox("Perfil",['Técnico','Orientativo'],key="perfil",disabled=bool(sessao.perfil))
        operador=st.text_input("Responsável pela revisão",key="responsavel",placeholder="Seu nome",
                               disabled=bool(sessao.perfil),on_change=revogar)
        try:
            gov.politica(operador,16,320,False)
            identificado=True
        except ValueError:
            identificado=False
            st.caption("Digite seu nome e pressione Enter.")
        st.caption("Autorize o uso no painel principal.")
    elif modo=='Laboratório':
        st.caption("Grafo real do Bloco 40. Serviços externos e modelos simulados.")
    painel.recentes(sessao)
    ui.secao("Arquivos")
    if sessao.historico:
        st.download_button("Baixar conversa",json.dumps(sessao.historico,indent=2,ensure_ascii=False),
                           file_name="consulta_rpps.json",mime='application/json',width='stretch')

    for destino,titulo in [('documentacao/eduardo_ramos_ai-agents_langgraph-multiagent.pdf','Relatório técnico'),('evidencias/E3_Avaliacao_e_Monitoramento_v140.zip','Avaliação e rastros')]:
        p=RAIZ/destino
        if p.exists():
            st.download_button(titulo,p.read_bytes(),file_name=p.name,width="stretch")
    if modo=='Consulta local':
        st.caption(f"{n_bases} arquivos do CADPREV  \nCadastro e CRP · 04/12/2026  \nDRAA · 06/11/2026")
    st.caption("Eduardo Andrade Ramos  \nArquiteturas Multiagentes com LangGraph")

pagina=painel.ir()
if SS.get('falha_arquivo'):st.warning(SS.pop('falha_arquivo'))
if pagina!='Atendimento':
    {'Histórico':painel.historico,'Auditoria 40K':painel.auditar,'Arquitetura':painel.arquitetura}[pagina]()
    st.stop()

if sessao.encerrada:
    st.title("Conversa encerrada",anchor=False)
    if sessao.persistir and sessao.revisao:
        st.write("O histórico e as confirmações pendentes ficaram salvos neste computador.")
        st.button("Retomar esta conversa",key="retomar_ultima",on_click=painel.trocar,args=(sessao.uid,))
    else:st.write("O atendimento foi finalizado.")
    if preferencia:
        st.write("A referência de longo prazo continua salva neste computador.")
    if modo=='Agente v140 · APIs':
        st.caption("A autorização de uso das APIs foi desligada.")
    st.button("Iniciar nova conversa",key="reabrir",type="primary",on_click=limpar)
    st.stop()

ui.topo(modo,sessao)
if modo=='Laboratório':
    st.title("Auditoria de uma resposta")
    st.write("Execute o grafo do Bloco 40 com os cenários de validação da v140. A norma, a pergunta e as respostas dos modelos são fictícias. A decisão de publicação passa pelo Supervisor.")
    st.info("Ensaio sem credenciais. Os resultados não servem como fonte jurídica.")
    a,b=st.columns(2)
    ok=a.button("Executar caso de aprovação",key='lab_ok',width="stretch")
    veto=b.button("Executar caso de veto",key='lab_veto',width="stretch")
    if ok or veto:
        SS.pop('laboratorio',None)
        with st.spinner("Executando o grafo e conferindo o parecer…"):
            try:
                SS.laboratorio=laboratorio('lab_ok' if ok else 'lab_veto')
            except Exception as e:
                st.error("A validação não pôde ser concluída. Confira as dependências com o roteiro local. "+type(e).__name__)
    if SS.get('laboratorio'):
        st.subheader('Resultado do ensaio')
        saida(SS.laboratorio)
    st.stop()

online=modo=='Agente v140 · APIs'
st.title('Atendimento previdenciário' if online else 'Consulta ao CADPREV',anchor=False)
if not sessao.historico:
    explicacao=("Pesquise dados cadastrais e normas com as equipes do Bloco 40. Consultas autorizadas podem gerar custos." if online else
        "Informe o município e a UF ou o Distrito Federal. Nas próximas perguntas, você pode omitir o ente.")
    st.html('<div class="intro">'+explicacao+'</div>')
opcoes={'avulsa':not sessao.persistir}
if sessao.persistir:ui.memorias(sessao,preferencia,usar)
else:st.info('Modo avulso · novas perguntas independentes, sem gravação no histórico.')
if online:
    opcoes,valido=painel.definir(sessao)
    cfg=configurar(opcoes if valido else {})
    if not cfg.pronta:
        st.button("Usar consulta local sem chaves",key="ir_local",on_click=voltar_local)
    elif not identificado:
        st.info("Informe seu nome em **Responsável pela revisão**, na barra lateral, e pressione Enter.")
    habilitado=st.checkbox("Autorizo consultas com possível cobrança",key="autorizar",
                           disabled=not (cfg.pronta and identificado and valido)) and cfg.pronta and identificado and valido
    if cfg.pronta and identificado and not habilitado:
        st.caption("Marque a autorização para liberar a pergunta. Somente o envio pode usar os serviços externos.")

recuperar=False
if online and sessao.revisao:
    if st.button('Retomar delegações' if sessao.suspensa else 'Suspender delegações',key='suspender'):
        try:sessao.suspender(not sessao.suspensa)
        except (OSError,ValueError,RuntimeError) as exc:st.warning('Reabra a conversa pelo histórico para alterar a suspensão.')
        else:st.rerun()
    if sessao.suspensa:
        st.warning('Atendimento suspenso pelo operador.')
        habilitado=False
if sessao.pendente_envio:
    st.warning('Um pedido foi interrompido. Recuperar busca o resultado existente ou retoma a execução. Pode haver cobrança.')
    st.text(sessao.pendente_envio['pergunta'])
    recuperar=st.button('Recuperar pedido',key='recuperar',disabled=not habilitado)
    if not recuperar:habilitado=False

if habilitado and not sessao.historico and not sessao.pausa and not recuperar:
    st.subheader("Retome a consulta ou escolha outro ente" if salva else "Por onde quer começar?",anchor=False)
    exemplos=[("Regime previdenciário","Qual o regime previdenciário de Piracicaba/SP?","marca"),
              ("Taxa de administração","Qual a taxa de administração do DF no DRAA de 2026?","taxa"),
              ("Segregação de massa","O Distrito Federal tem segregação de massa em 2026?","planos")]
    if salva:
        exemplos=[("Referência salva","Qual é o CNPJ desse ente?","identidade")]+exemplos[:2]
    with st.container(key="exemplos"):
        for col,(nome,q,arte) in zip(st.columns(3,border=True,gap='medium'),exemplos):
            with col:
                ui.sugestao(nome,q,arte)
                st.button("Consultar",key="pergunta_"+nome,width="stretch",on_click=preparar_exemplo,args=(q,))
    ui.privacidade(online)
for r in sessao.historico:
    ui.pergunta(r['pergunta'])
    saida(r)

pend=sessao.pausa
if habilitado and not pend and sessao.escolha_uf:
    pedido=sessao.escolha_uf
    st.html('<div class="dica-uf">Escolha o município ou digite a sigla do estado.</div>')
    with st.container(key="opcoes_uf",horizontal=True,gap="small"):
        for uf in sorted(pedido.opcoes):
            st.button(pedido.opcoes[uf]+'/'+uf,key="uf_"+uf,on_click=preparar_exemplo,args=(uf,))
        st.button("Cancelar escolha",key="uf_cancelar",on_click=preparar_exemplo,args=('cancelar',))
elif habilitado and not pend and sessao.historico and sessao.memoria and sessao.historico[-1]['status']!='retida':
    ano=sessao.memoria.get('ano') or 2026
    temas=set(sessao.memoria.get('temas',()))
    sugestoes=[('Ente',f'E a contribuição patronal em {ano}?'),('Ativos','E a dos servidores ativos?'),
            ('cnpj','E qual é o CNPJ desse ente?'),('taxa','Qual o valor da alíquota da taxa de administração?'),
            ('regime','E o regime previdenciário?')]
    if 'segregacao' in temas:
        sugestoes.insert(0,sugestoes.pop(3))
    if sessao.historico[-1].get('via')=='Memória':
        sugestoes.insert(0,sugestoes.pop(2))
    with st.container(key="continuar",horizontal=True,gap="small"):
        for k,q in [(k,q) for k,q in sugestoes if k not in temas][:2]:
            st.button(q,key="seguir_"+k,on_click=preparar_exemplo,args=(q,))
decisao=None
if pend:
    st.warning("O grafo aguarda sua intervenção. Confira os dados antes de continuar.")
    campos=pend['pausa'].get('campos',{})
    if campos.get('pergunta'):
        st.text(str(campos['pergunta']))
    if campos.get('motivo') or campos.get('mensagem'):
        st.write(str(campos.get('motivo') or campos['mensagem']))
    if campos.get('proposta') or campos.get('texto'):
        st.text(str(campos.get('proposta') or campos['texto']))
    with st.expander("Dados da revisão e fontes",expanded=True):
        st.json(campos)
    with st.form('retomar'):
        if pend['pausa']['tipo'] in ('complemento_a2a','escopo_regime_95','complemento_router_35'):
            ente=st.text_input("Ente e UF ou opção solicitada")
            if st.form_submit_button("Enviar complemento",disabled=not habilitado) and ente.strip():
                if comando_sair(ente):
                    encerrar()
                    st.rerun()
                decisao={'ente':ente}
        else:
            escolha=st.radio('Decisão humana',['rejeitar','aprovar','editar'],horizontal=True)
            redacao=st.text_area('Texto revisado, em caso de edição')
            fonte=st.number_input('Número da fonte, em caso de edição',min_value=1,value=1)
            if st.form_submit_button("Confirmar decisão",disabled=not habilitado):
                decisao={'escolha':escolha,'redacao':redacao,'fonte':int(fonte)}
enfileirar=False
continuar=False
if sessao.persistir and not sessao.pendente_envio:
    if sessao.lote:
        st.info(f'{len(sessao.lote)} pergunta(s) na fila. Confira a pendência antes de continuar.')
        st.text('\n'.join(sessao.lote))
        continuar=st.button('Continuar fila',key='prosseguir_fila',disabled=bool(not habilitado or pend or sessao.escolha_uf))
        if st.button('Cancelar perguntas da fila',key='descartar'):
            with arq.trava(sessao.uid):
                arq.conferir(sessao)
                sessao.lote=[]
                arq.gravar(sessao)
            st.rerun()
    elif not pend and not sessao.escolha_uf:
        with st.expander('Fila de perguntas'):
            st.caption('Envie uma pergunta por linha. Cada consulta autorizada pode gerar custo. A fila para se houver dúvida, revisão ou erro.')
            lote=st.text_area('Perguntas em sequência',key='lote',height=110,max_chars=40000)
            enfileirar=st.button('Enviar em ordem',disabled=not habilitado,key='enfileirar')
def entrada():
    dica="Pergunte sobre o RPPS ou digite sair…"
    if sessao.escolha_uf:
        dica="Digite "+" ou ".join(sorted(sessao.escolha_uf.opcoes))+" para continuar…"
    return st.chat_input(dica if habilitado else "Conclua o acesso para perguntar",
                         key='entrada',max_chars=4000,disabled=not habilitado or bool(pend))


if not sessao.historico and not pend:
    with st.container(key="boas_vindas"):
        msg=entrada()
else:
    msg=entrada()
msg=SS.pop("pendente",None) or msg
if enfileirar:
    linhas=[p.strip() for p in lote.splitlines() if p.strip()]
    try:sessao.lote=fila.validar_lote(linhas)
    except ValueError as e:
        st.warning(str(e))
        st.stop()
if enfileirar or continuar:msg=sessao.lote[0]
elif recuperar:msg=sessao.pendente_envio['pergunta']
elif decisao:
    msg=pend['pergunta']
elif comando_sair(msg):
    encerrar()
    st.rerun()
if msg and habilitado:
    ui.pergunta(gov.preparar_envio(msg,gov.mascarar))
    try:
        espera="Verificando a escolha…" if sessao.escolha_uf else ("Consultando o grafo da v140…" if online else "Conferindo o cadastro e as fontes…")
        if not sessao.revisao and not sessao.historico and SS.get('nome_j','').strip():
            sessao.nomear(SS.nome_j.strip())
        grupo=list(sessao.lote) if enfileirar or continuar else [msg]
        argumentos=dict(autorizar=bool(online and habilitado),perfil=perfil,operador=operador,
                        decisao=decisao,opcoes=opcoes,recuperar=recuperar,
                        credenciais=cfg.valores if online else None,memoria_salva=salva)
        if online and sessao.persistir and SS.get('opt_fila_viva') and not (sessao.lote and not (continuar or enfileirar)):
            SS.ajustes_fila={k:SS[k] for k in list(SS) if k in ('area','modalidade','perfil','responsavel','autorizar','preferir_arquivo','usar_longa','envio_ls','texto_ls','monitor_remoto','juiz_semantico','opt_fila_viva')}
            SS.ajustes_fila.update(area='Agente v140 · APIs',modalidade='Persistente',perfil=perfil,responsavel=operador)
            SS.trabalho=fila.Atendimento(sessao,grupo,argumentos)
            SS.trabalho.thread.start()
            st.rerun()
        barra=st.empty()
        for i,pergunta in enumerate(grupo,1):
            with st.spinner((f'{i} de {len(grupo)} · ' if len(grupo)>1 else '')+espera,show_time=bool(opcoes.get('acompanhar',True))):
                r=sessao.responder(pergunta,'online' if online else 'local',progresso=barra.caption,**argumentos)
            if sessao.escolha_uf or sessao.pausa or r.get('status') in ('erro','retida','parcial'):break
    except ValueError as exc:
        st.warning(str(exc) if len(str(exc))<150 and 'key' not in str(exc).lower() else 'Revise o nome e a configuração da conversa.')
    except Exception as exc:
        st.error("O atendimento foi interrompido. Nenhum pedido foi reenviado automaticamente. Confira as configurações ou abra uma nova conversa. Tipo de ocorrência · "+type(exc).__name__)
    else:
        if online:SS.fim_atendimento=True
        st.rerun()
