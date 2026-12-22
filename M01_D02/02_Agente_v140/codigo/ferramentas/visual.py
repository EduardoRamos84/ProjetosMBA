"""Componentes visuais da aplicação local. Ícones vetoriais embutidos, sem CDN."""
from html import escape
from base64 import b64encode
import re

import streamlit as st
from . import memoria as mem

DESENHOS={
    'marca':'<path d="M2 9 12 3l10 6M4 10h16M6 13v5m6-5v5m6-5v5M3 21h18"/>',
    'sessao':'<path d="M3 12a9 9 0 1 0 2.6-6.4L3 8m0-5v5h5m4-1v5l3 2"/>',
    'salva':'<path d="M6 3h12v18l-6-4-6 4z"/>',
    'taxa':'<path d="m5 19 14-14"/><circle cx="7" cy="7" r="3"/><circle cx="17" cy="17" r="3"/>',
    'planos':'<path d="m2 7 10-5 10 5-10 5zm0 5 10 5 10-5M2 17l10 5 10-5"/>',
    'agente':'<path d="M12 2c0 6-4 10-10 10 6 0 10 4 10 10 0-6 4-10 10-10-6 0-10-4-10-10Z"/>',
    'identidade':'<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="11" r="2"/><path d="M5 16q3-4 6 0m3-6h5m-5 4h3"/>',
    'trava':'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 4v3"/>',
}
def icone(nome):
    cor={'marca':'#11394a','sessao':'#376174','salva':'#376174','taxa':'#3e63aa','planos':'#91572b','identidade':'#087463','trava':'#526b79'}.get(nome,'#0b7668')
    svg=('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+DESENHOS[nome]+'</svg>')


    uri=b64encode(svg.replace('currentColor',cor).encode('utf8')).decode('ascii')
    return f'<img width="22" height="22" alt="" src="data:image/svg+xml;base64,{uri}">'


def marca():
    st.html('<div class="marca" translate="no"><span>'+icone('marca')+
            '</span><div><strong>Agente RPPS</strong><small>INFNET &nbsp; / &nbsp; M01.D02</small></div></div>')


def secao(titulo):
    st.html('<div class="secao">'+escape(titulo)+'</div>')


def topo(modo,sessao):
    nome={'Consulta local':'Local · sem custo','Agente v140 · APIs':'Agente · APIs externas',
          'Laboratório':'Laboratório · simulação'}[modo]
    st.html('<div class="topo" translate="no"><div class="modo"><i></i>'+nome+
            '</div><div class="codigo">v140 · Final &nbsp; / &nbsp; Conversa '+escape(sessao.nome[3:11].upper() if sessao.nome.startswith('st_') and len(sessao.nome)==35 else sessao.nome[:42])+'</div></div>')


def memorias(sessao,salva,usar):
    def card(icone_nome,titulo,valor,vazio,ativa):
        return ('<div class="mc '+('ativa' if ativa else '')+'"><span>'+icone(icone_nome)+'</span><div><b>'+titulo+
                '</b><div translate="no">'+escape(valor or vazio)+'</div></div></div>')
    pendente=sessao.escolha_uf
    vazio=pendente.nome+' · escolha a UF' if pendente else 'Aguardando o primeiro ente'
    ref=mem.resumo(salva)
    if ref and not usar:
        ref+=' · pausada'
    st.html('<div class="memorias">'+card('sessao',mem.SESSAO,mem.resumo(sessao.memoria),vazio,bool(sessao.memoria or pendente))+
            card('salva',mem.LONGA,ref,'Nenhuma referência salva',bool(salva and usar))+'</div>')


def sugestao(nome,pergunta,arte):
    st.html('<div class="sugestao arte_'+arte+'"><span>'+icone(arte)+'</span><strong>'+escape(nome)+'</strong><div translate="no">'+
            escape(pergunta)+'</div></div>')


def privacidade(online):
    aviso=('As perguntas podem sair deste computador. O envio pode gerar cobrança.' if online else
           'Consultas locais usam os arquivos do CADPREV. Nenhuma chave é necessária.')
    st.html('<div class="privacidade">'+icone('trava')+'<span>'+aviso+' Evite dados pessoais.</span></div>')


def pergunta(texto):
    st.html('<div class="pergunta" translate="no"><b>Você</b><div>'+escape(str(texto))+'</div></div>')


def cabecalho(r,atual=False):
    origem=r.get('via','Laboratório')
    status=r.get('status','registrada')
    if status=='aguardando UF' and not atual:
        status='escolha de UF'
    temas={'aguardando UF':'pendente','parcial':'pendente','retida':'pendente'}
    duracao=f"{r['tempo']:.2f}".replace('.',',')
    st.html('<div class="cabres" translate="no"><span>'+icone('marca')+'</span><strong>Agente RPPS</strong>'+
            '<small>Turno '+str(int(r['turno']))+' &nbsp;·&nbsp; '+escape(origem)+' &nbsp;·&nbsp; '+duracao+
            ' s</small><b class="'+temas.get(status,'')+'">'+escape(status[:1].upper()+status[1:])+'</b></div>')
    ctx=r.get('contexto',{})
    if ctx:
        dados=ctx['origem']+' · '+ctx['ente']+(' · '+str(ctx['ano']) if ctx.get('ano') else '')
        st.html('<div class="origem" translate="no">'+escape(dados)+'</div>')


def texto_resposta(texto,local):
    """Preserva o texto integral. Agrupa por plano apenas no formato conhecido do cadastro."""
    cabeca,planos=[],[]
    for linha in str(texto).splitlines():
        if local and re.fullmatch(r'Plano (?:Previdenciário|Financeiro|Único|Civil)(?: · .+)?',linha.strip()):
            planos.append([])
        (planos[-1] if planos else cabeca).append(linha.strip())
    def linhas(lista):
        html=[]
        for linha in lista:
            t=escape(linha)
            if local and linha.startswith(('Fonte ·','Envio selecionado','Exercício do DRAA')):
                t='<small>'+t+'</small>'
            elif local:
                t=re.sub(r'(\b\d+[,.]\d+%|\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d\d\b)',r'<strong>\1</strong>',t)
            html.append('<div>'+t+'</div>' if t else '<br>')
        return ''.join(html)
    corpo='<div class="resposta" translate="no">'+linhas(cabeca)
    if planos:
        corpo+='<div class="planos">'+''.join('<div>'+linhas(grupo)+'</div>' for grupo in planos)+'</div>'
    st.html(corpo+'</div>')
