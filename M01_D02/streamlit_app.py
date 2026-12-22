"""Interface de avaliação e operação do Agente Previdenciário."""
import json
from pathlib import Path
import sys
from html import escape
from zipfile import BadZipFile

import streamlit as st

RAIZ=Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0,str(RAIZ))
st.set_page_config(page_title="Agente Previdenciário · RPPS",page_icon=":material/account_balance:",
                   layout="wide",initial_sidebar_state="expanded")
from agente import Conversa, pendentes, laboratorio
from preparar_base import preparar
from v140 import governanca as gov


@st.cache_resource(show_spinner="Conferindo os recortes do CADPREV…")
def iniciar():
    return preparar(verificar=True)


st.markdown("""<style>
[data-testid="stAppViewContainer"] .block-container {max-width:1080px;padding-top:2.7rem;padding-bottom:6.5rem}
[data-testid="stSidebar"] {border-right:1px solid #d8e6e5}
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
div.stButton>button {border-radius:10px;text-align:left}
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
    with st.chat_message('assistant',avatar=':material/account_balance:'):
        estado=r.get('status','registrada')
        st.caption(f"Turno {r['turno']}    ·    {estado.upper()}    ·    {r['tempo']:.2f} s".replace('.',','))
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
    st.markdown('<div class="marca"><small>INFNET  /  M01.D02</small><strong>Agente<br>Previdenciário</strong></div>',unsafe_allow_html=True)
    modo=st.radio("Ambiente",['Consulta local','Agente v140 · APIs','Laboratório'],key='area',on_change=limpar)
    if modo!='Laboratório':
        st.button("Nova conversa",key="nova",icon=":material/add:",use_container_width=True,on_click=limpar)
    sessao=SS.sessao
    perfil='Técnico'
    operador='Eduardo Ramos'
    habilitado=True
    if modo=='Agente v140 · APIs':
        perfil=st.selectbox("Perfil",['Técnico','Orientativo'],disabled=bool(sessao.perfil))
        operador=st.text_input("Responsável pela revisão",value="",placeholder="Seu nome",disabled=bool(sessao.perfil))
        falta=pendentes()
        if falta:
            st.warning("O atendimento externo requer configuração local.")
            st.code("\n".join(falta),language=None)
            st.caption("Consulte o arquivo .env.exemplo. Nunca informe chaves na conversa.")
        try:gov.politica(operador,16,320,False)
        except ValueError:
            falta.append('responsável')
            st.caption("Informe o nome do responsável pela revisão.")
        habilitado=st.checkbox("Autorizo consultas com possível cobrança",key="autorizar",disabled=bool(falta)) and not falta
    elif modo=='Consulta local':
        st.caption(f"{n_bases} arquivos oficiais do CADPREV")
        st.caption("Cadastro e CRP · 04/12/2026  \nDeclarações do DRAA · 06/11/2026")
        if sessao.memoria.get('alvo'):
            ente=sessao.memoria['alvo']
            st.markdown("**Ente em contexto**")
            st.text(ente['municipio']+' / '+ente['uf'])
            st.caption("Exercício do DRAA · "+str(sessao.memoria.get('ano')))
    else:
        st.caption("Grafo real do Bloco 40. Serviços externos e modelos simulados.")
    if sessao.historico:
        st.download_button("Baixar conversa",json.dumps(sessao.historico,indent=2,ensure_ascii=False),
                           file_name="consulta_rpps.json",mime='application/json',icon=":material/download:")
    st.divider()
    st.markdown("**Material da disciplina**")
    for destino,titulo in [('documentacao/eduardo_ramos_ai-agents_langgraph-multiagent.pdf','Relatório técnico'),('evidencias/E3_Avaliacao_e_Monitoramento_v140.zip','Avaliação e rastros')]:
        p=RAIZ/destino
        if p.exists():
            st.download_button(titulo,p.read_bytes(),file_name=p.name,use_container_width=True,icon=':material/download:')
    st.caption("Eduardo Andrade Ramos  \nArquiteturas Multiagentes com LangGraph")

st.markdown('<div class="eyebrow">RPPS &nbsp; / &nbsp; AGENTE PREVIDENCIÁRIO</div>',unsafe_allow_html=True)
if modo=='Laboratório':
    st.title("Auditoria de uma resposta")
    st.write("Execute o grafo do Bloco 40 com os cenários de validação da v140. A norma, a pergunta e as respostas dos modelos são fictícias. A decisão de publicação passa pelo Supervisor.")
    st.info("Ensaio sem credenciais. Os resultados não servem como fonte jurídica.")
    a,b=st.columns(2)
    ok=a.button("Executar caso de aprovação",key='lab_ok',icon=":material/check_circle:",use_container_width=True)
    veto=b.button("Executar caso de veto",key='lab_veto',icon=":material/block:",use_container_width=True)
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
    if not habilitado:
        st.info("Para usar modelos externos, complete a configuração e autorize o custo na barra lateral. A consulta local e o laboratório funcionam sem chaves.")
else:
    st.markdown('<span class="pill">Dados locais · Sem chamadas pagas</span>',unsafe_allow_html=True)
    st.write("Consulte o regime, CNPJ, CRP, histórico, segregação de massa ou custeio de um ente. Informe o município e a UF ou indique o Distrito Federal.")
    st.caption("O fluxo local usa regras de interpretação e o AgentTool cadastral da v140. A pesquisa jurídica fica no modo Agente v140 · APIs.")

if not sessao.historico and not sessao.pausa:
    st.markdown("#### Experimente uma pergunta")
    exemplos=[("Regime previdenciário","Qual o regime previdenciário de Piracicaba/SP?"),("Taxa de administração","Qual a taxa de administração do DF no DRAA de 2026?"),("Segregação de massa","O DF tem segregação de massa em 2026?")]
    for col,(nome,q) in zip(st.columns(3),exemplos):
        with col:
            with st.container(border=True):
                st.markdown('**'+nome+'**')
                st.caption(q)
                st.button("Consultar",key="pergunta_"+nome,icon=":material/arrow_forward:",disabled=not habilitado,
                          use_container_width=True,on_click=preparar_exemplo,args=(q,))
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
msg=st.chat_input("Faça sua pergunta sobre o RPPS…",key='entrada',max_chars=4000,disabled=not habilitado or bool(pend))
msg=SS.pop("pendente",None) or msg
if decisao:
    msg=pend['pergunta']
if msg and habilitado:
    with st.chat_message('user'):
        st.text(gov.preparar_envio(msg,gov.mascarar))
    try:
        with st.spinner("Consultando o grafo da v140…" if online else "Conferindo o cadastro e as fontes…"):
            sessao.responder(msg,'online' if online else 'local',autorizar=bool(online and habilitado),
                             perfil=perfil,operador=operador,decisao=decisao)
    except Exception as exc:
        st.error("O atendimento foi interrompido. Nenhum pedido foi reenviado automaticamente. Confira as configurações ou abra uma nova conversa. Tipo de ocorrência · "+type(exc).__name__)
    else:
        st.rerun()
