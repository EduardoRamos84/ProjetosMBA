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
st.set_page_config(page_title="Memória ativa · Agente Previdenciário",page_icon="🏛️",
                   layout="wide",initial_sidebar_state="expanded")
from agente import Conversa, laboratorio, OBRIGATORIAS
from configuracao import diagnosticar
from ferramentas import memoria as mem
from preparar_base import preparar
from v140 import governanca as gov


@st.cache_resource(show_spinner="Conferindo os recortes do CADPREV…")
def iniciar():
    return preparar(verificar=True)


st.markdown("""<style>
[data-testid="stAppViewContainer"] .block-container {max-width:1080px;padding-top:2.7rem;padding-bottom:6.5rem}
[data-testid="stSidebar"] {border-right:1px solid #d8e6e5}
[data-testid="stIconMaterial"] {overflow:hidden;max-width:1.25em;white-space:nowrap}
[data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"],
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {font-size:0!important;max-width:none}
[data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"]::after {content:"‹";font:24px sans-serif}
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"]::after {content:"›";font:24px sans-serif}
.configlinha {display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:5px 12px;padding:10px 0;border-top:1px solid #e1eaed}
.configlinha code {font-size:.88rem;overflow-wrap:anywhere}
.configlinha span {color:#497481;font-size:.88rem}
.configlinha b {font-size:.93rem;max-width:100%}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.8rem}
[data-testid="stChatMessage"] {padding:1rem 1.15rem;margin:0 0 .5rem;border-radius:16px}
[data-testid="stChatMessage"] p {line-height:1.62}
h1 {font-size:clamp(1.9rem,3.45vw,2.8rem)!important;letter-spacing:-.04em;line-height:1.09!important;color:#112f46}
h2,h3 {color:#183c50;letter-spacing:-.016em}
.eyebrow {font-size:.73rem;letter-spacing:.15em;font-weight:700;color:#06675f;margin:.35rem 0 .4rem}
.marca {background:#11364a;color:white;border-radius:16px;padding:19px 20px;margin-bottom:.2rem}
.marca strong {display:block;font-size:1.22rem;line-height:1.25;letter-spacing:-.02em}
.marca small {color:#a3e6d5;letter-spacing:.14em;font-weight:650;font-size:.68rem}
.pill {display:inline-block;padding:5px 12px;border-radius:50px;font-size:.76rem;font-weight:650;color:#05605a;background:#e0f3ec;margin:.2rem 0 .4rem}
[data-testid="stChatInput"] {border-radius:15px}
/* Rótulos independentes das fontes de ícones e da tradução automática. */
:is(.stButton,.stDownloadButton,.stFormSubmitButton) button {
    box-sizing:border-box; min-height:2.75rem; height:auto; max-width:100%;
    padding:.62rem .82rem; border-radius:10px; justify-content:center;
    white-space:normal; text-align:center; line-height:1.35; overflow-wrap:anywhere;
}
:is(.stButton,.stDownloadButton,.stFormSubmitButton) button :is(div,p,span) {
    min-width:0; max-width:100%; white-space:normal; word-break:normal;
    overflow-wrap:anywhere; line-height:1.35; text-align:center;
}
:is(.stButton,.stDownloadButton,.stFormSubmitButton) button p {
    margin:0; font-size:.94rem; font-weight:550; font-family:inherit;
}
[data-testid="stSidebar"] :is(p,.marca strong,.stText) {overflow-wrap:anywhere}
[data-testid="stSidebar"] :is(.stButton,.stDownloadButton) button {width:100%}
.st-key-exemplos {container-type:inline-size}
.st-key-exemplos [data-testid="stHorizontalBlock"] {align-items:stretch}
.st-key-exemplos [data-testid="stColumn"] {min-width:0; background:#fff; border-radius:14px}
.st-key-exemplos [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
    height:100%; display:flex; flex-direction:column; gap:.85rem;
}
.st-key-exemplos [data-testid="stColumn"] [data-testid="stElementContainer"]:last-child {margin-top:auto}
.st-key-exemplos .pergunta {overflow-wrap:anywhere; color:#17394f}
.st-key-exemplos .pergunta strong {display:block;font-size:1.02rem;line-height:1.4;margin-bottom:.7rem}
.st-key-exemplos .pergunta div {font-size:.94rem;line-height:1.52;color:#506775}
.st-key-exemplos button {color:#096458;border-color:#b0d7d0;background-color:#f4fbf9}
.st-key-exemplos button:hover {border-color:#06796e;background:#e2f6ef}
@container (max-width: 715px) {
    .st-key-exemplos [data-testid="stHorizontalBlock"] {flex-direction:column}
    .st-key-exemplos [data-testid="stColumn"] {width:100%!important;flex:1 1 auto!important}
}
@media (max-width:670px) {[data-testid="stAppViewContainer"] .block-container {padding-top:3.3rem}}
</style>""",unsafe_allow_html=True)
try:
    n_bases=iniciar()
except (OSError,ValueError,BadZipFile):
    st.error("A base está ausente ou diferente da distribuição. Extraia a pasta completa em um diretório novo e execute preparar_base.py.")
    st.stop()

SS=st.session_state
if 'sessao' not in SS:
    SS.sessao=Conversa()


def limpar():
    SS.sessao.limpar()
    SS.sessao=Conversa()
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


def configurar():
    temporario=SS.get('acesso_temporario',{})
    cfg=diagnosticar(temporario,preferir_arquivo=bool(SS.get('preferir_arquivo')))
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
            st.caption(f"{cfg.linhas} de 3 nomes obrigatórios reconhecidos no arquivo. Os valores ficam ocultos.")
        for k in OBRIGATORIAS:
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
        SS.aviso_memoria='Referência salva em SQLite neste computador.'
    except (ValueError,KeyError,OSError,sqlite3.Error):
        SS.erro_memoria='Não consegui gravar a preferência local. Confira a permissão de escrita.'


def esquecer_referencia():
    try:
        mem.apagar()
        SS.pop('usar_longa',None)
        SS.aviso_memoria='Preferência apagada. Nova conversa também limpa a memória da sessão.'
    except (OSError,sqlite3.Error):
        SS.erro_memoria='Não consegui apagar a preferência local.'


def quadro_memoria(sessao):
    try:
        salva=mem.ler()
    except (ValueError,OSError,sqlite3.Error):
        st.warning("Não foi possível ler o SQLite local. A memória da sessão continua disponível.")
        salva={}
    with st.container(border=True,key='quadro_memoria',gap='small'):
        st.markdown("**Memória da sessão**")
        ativa=mem.resumo(sessao.memoria)
        if ativa:
            st.markdown('<span class="pill" translate="no">'+escape(ativa)+'</span>',unsafe_allow_html=True)
        else:
            st.caption('Sem ente nesta conversa.')
        st.markdown("**Memória de longo prazo**")
        if salva:
            st.caption('SQLite local · '+mem.resumo(salva))
        else:
            st.caption('Sem preferência salva.')
        if ativa and ativa!=mem.resumo(salva):
            st.button('Atualizar memória de longo prazo' if salva else 'Salvar na memória de longo prazo',
                      key='gravar_memoria',on_click=salvar_referencia,width='stretch')
        if salva:
            if 'usar_longa' not in SS:
                SS.usar_longa=True
            usar=st.checkbox('Usar em novas conversas',key='usar_longa')
            st.button('Apagar memória salva',on_click=esquecer_referencia,key='apagar_memoria',width='stretch')
        else:
            usar=False
        if 'aviso_memoria' in SS:
            st.caption(SS.pop('aviso_memoria'))
        if 'erro_memoria' in SS:
            st.error(SS.pop('erro_memoria'))
        st.caption('Só o ente, a UF e o exercício são gravados ao salvar. A preferência pertence à conta local deste computador.')
    return salva if usar else {}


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
        ctx=r.get('contexto',{})
        if ctx.get("origem") in (mem.LONGA,mem.SESSAO):
            st.caption("Pergunta com o contexto aplicado")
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
    with st.chat_message('assistant'):
        estado=r.get('status','registrada')
        st.caption(f"Turno {r['turno']}    ·    {estado.upper()}    ·    {r['tempo']:.2f} s".replace('.',','))
        ctx=r.get('contexto') or {}
        if ctx:
            dados=ctx['origem']+' · '+ctx['ente']+(' · '+str(ctx['ano']) if ctx.get('ano') else '')
            st.markdown('<div class="pill" translate="no">'+escape(dados)+'</div>',unsafe_allow_html=True)
        if estado=='retida':
            st.warning(fim.get("resposta","A publicação foi retida."))
        else:
            linhas=[]
            for trecho in str(fim.get('resposta','')).splitlines():
                bloco=escape(trecho.strip())
                if trecho.startswith('Plano '):
                    bloco='<strong>'+bloco+'</strong>'
                linhas.append(bloco)
            st.markdown('<div style="line-height:1.6;overflow-wrap:anywhere">'+
                        '<br>'.join(linhas)+'</div>',unsafe_allow_html=True)
        if fim.get("limitacoes"):
            for s in fim['limitacoes']:st.caption("Limite · "+str(s))
        if fim.get('fontes'):
            with st.expander("Fontes consultadas",expanded=False):
                for fonte in fim['fontes']:st.text(str(fonte))
        trilha(r)


with st.sidebar:
    st.markdown('<div class="marca" translate="no"><small>INFNET  /  M01.D02</small><strong>Agente<br>Previdenciário</strong></div>',unsafe_allow_html=True)
    modo=st.radio("Ambiente",['Consulta local','Agente v140 · APIs','Laboratório'],key='area',on_change=esquecer)
    if modo!='Laboratório':
        st.button("Nova conversa",key="nova",width="stretch",on_click=limpar)
    sessao=SS.sessao
    perfil='Técnico'
    operador='Eduardo Ramos'
    habilitado=True
    if modo=='Agente v140 · APIs':
        perfil=st.selectbox("Perfil",['Técnico','Orientativo'],disabled=bool(sessao.perfil))
        operador=st.text_input("Responsável pela revisão",key="responsavel",placeholder="Seu nome",
                               disabled=bool(sessao.perfil),on_change=revogar)
        try:
            gov.politica(operador,16,320,False)
            identificado=True
        except ValueError:
            identificado=False
            st.caption("Digite seu nome e pressione Enter.")
        st.caption("A autorização de uso aparece no painel principal.")
    elif modo=='Consulta local':
        st.caption(f"{n_bases} arquivos oficiais do CADPREV")
        st.caption("Cadastro e CRP · 4 de dezembro de 2026  \nDRAA · 6 de novembro de 2026")
    else:
        st.caption("Grafo real do Bloco 40. Serviços externos e modelos simulados.")
    salva=quadro_memoria(sessao) if modo!='Laboratório' else {}
    if sessao.historico:
        st.download_button("Baixar conversa",json.dumps(sessao.historico,indent=2,ensure_ascii=False),
                           file_name="consulta_rpps.json",mime='application/json',width='stretch')
    st.markdown("**Material da disciplina**")
    for destino,titulo in [('documentacao/eduardo_ramos_ai-agents_langgraph-multiagent.pdf','Relatório técnico'),('evidencias/E3_Avaliacao_e_Monitoramento_v140.zip','Avaliação e rastros')]:
        p=RAIZ/destino
        if p.exists():
            st.download_button(titulo,p.read_bytes(),file_name=p.name,width="stretch")
    st.caption("Eduardo Andrade Ramos  \nArquiteturas Multiagentes com LangGraph")

if modo!='Laboratório':
    codigo=escape(sessao.nome[3:9].upper())
    destaque=escape(mem.resumo(sessao.memoria) or "Sem ente nesta conversa")
    st.markdown('<div translate="no" style="display:flex;align-items:center;flex-wrap:wrap;gap:6px 14px;margin-bottom:.3rem">'
                '<span class="pill" style="letter-spacing:.05em">MEMÓRIA ATIVA</span>'
                '<span style="font-size:.88rem;color:#345164;font-weight:600">Conversa '+codigo+'</span>'
                '<span style="font-size:.88rem;color:#45616b;overflow-wrap:anywhere">'+destaque+'</span></div>',
                unsafe_allow_html=True)
else:
    st.markdown('<div class="eyebrow">RPPS &nbsp; / &nbsp; AGENTE PREVIDENCIÁRIO</div>',unsafe_allow_html=True)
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
st.title('Atendimento previdenciário' if online else 'Consulta ao CADPREV')
if online:
    st.markdown('<span class="pill">Bloco 40 · LangGraph · Supabase</span>',unsafe_allow_html=True)
    st.write("Pesquise dados cadastrais e normas com o Supervisor e as equipes da v140. As perguntas podem ser encaminhadas a provedores externos.")
    cfg=configurar()
    if not cfg.pronta:
        st.button("Usar consulta local sem chaves",key="ir_local",on_click=voltar_local)
    elif not identificado:
        st.info("Informe seu nome em **Responsável pela revisão**, na barra lateral, e pressione Enter.")
    habilitado=st.checkbox("Autorizo consultas com possível cobrança",key="autorizar",
                           disabled=not (cfg.pronta and identificado)) and cfg.pronta and identificado
    if cfg.pronta and identificado and not habilitado:
        st.caption("Marque a autorização para liberar a pergunta. Apenas o envio usa os serviços externos.")
else:
    st.markdown('<span class="pill">Dados locais · Sem chamadas pagas</span>',unsafe_allow_html=True)
    st.write("Consulte o regime, CNPJ, CRP, histórico, segregação de massa ou custeio de um ente. Informe o município e a UF ou indique o Distrito Federal.")
    st.caption("O fluxo local usa regras de interpretação e o AgentTool cadastral da v140. A pesquisa jurídica fica no modo Agente v140 · APIs.")

if habilitado and not sessao.historico and not sessao.pausa:
    if salva:
        st.info('Nova conversa. A memória de longo prazo está disponível para perguntas sem ente. ' + mem.resumo(salva))
    st.markdown("#### Experimente uma pergunta")
    exemplos=[("Regime previdenciário","Qual o regime previdenciário de Piracicaba/SP?"),("Taxa de administração","Qual a taxa de administração do DF no DRAA de 2026?"),("Segregação de massa","O DF tem segregação de massa em 2026?")]
    with st.container(key="exemplos"):
        for col,(nome,q) in zip(st.columns(3,border=True,gap='medium'),exemplos):
            with col:
                st.markdown('<div class="pergunta" translate="no"><strong>'+escape(nome)+
                            '</strong><div>'+escape(q)+'</div></div>',unsafe_allow_html=True)
                st.button("Consultar",key="pergunta_"+nome,width="stretch",
                          on_click=preparar_exemplo,args=(q,))
    st.caption("Não informe senhas, chaves ou dados pessoais.")
for r in sessao.historico:
    with st.chat_message('user'):st.text(r['pergunta'])
    saida(r)

pend=sessao.pausa
decisao=None
if pend:
    st.warning("O grafo aguarda sua intervenção. Confira os dados antes de continuar.")
    campos=pend['pausa'].get('campos',{})
    st.json(campos)
    with st.form('retomar'):
        if pend['pausa']['tipo'] in ('complemento_a2a','escopo_regime_95','complemento_router_35'):
            ente=st.text_input("Ente e UF ou opção solicitada")
            if st.form_submit_button("Enviar complemento",disabled=not habilitado) and ente.strip():
                decisao={'ente':ente}
        else:
            escolha=st.radio('Decisão humana',['rejeitar','aprovar','editar'],horizontal=True)
            redacao=st.text_area('Texto revisado, em caso de edição')
            fonte=st.number_input('Número da fonte, em caso de edição',min_value=1,value=1)
            if st.form_submit_button("Confirmar decisão",disabled=not habilitado):
                decisao={'escolha':escolha,'redacao':redacao,'fonte':int(fonte)}
msg=st.chat_input("Faça sua pergunta sobre o RPPS…" if habilitado else "Conclua as etapas de acesso acima para perguntar",key='entrada',max_chars=4000,disabled=not habilitado or bool(pend))
msg=SS.pop("pendente",None) or msg
if decisao:
    msg=pend['pergunta']
if msg and habilitado:
    with st.chat_message('user'):
        st.text(gov.preparar_envio(msg,gov.mascarar))
    try:
        with st.spinner("Consultando o grafo da v140…" if online else "Conferindo o cadastro e as fontes…"):
            sessao.responder(msg,'online' if online else 'local',autorizar=bool(online and habilitado),
                             perfil=perfil,operador=operador,decisao=decisao,
                             credenciais=cfg.valores if online else None,memoria_salva=salva)
    except Exception as exc:
        st.error("O atendimento foi interrompido. Nenhum pedido foi reenviado automaticamente. Confira as configurações ou abra uma nova conversa. Tipo de ocorrência · "+type(exc).__name__)
    else:
        st.rerun()
