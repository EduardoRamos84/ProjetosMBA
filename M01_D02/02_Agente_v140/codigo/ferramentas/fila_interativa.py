"""Fila por aba. O trabalho de processamento nunca acessa widgets nem compartilha chaves com outra aba."""
from threading import Thread, Event, Lock
from time import monotonic
from v140 import governanca as gov
from . import historico as arq
import re


def validar_lote(linhas):
    if not linhas or any(not p.strip() or len(p)>4000 or p.casefold().strip(' .!?/')=='sair'
            or re.search(r'(?i)(sk-|sb_(secret|publishable)_|gsk_|lsv2_|gh[pousr]_|(?:api_key|senha|password)\s*[:=]|bearer\s+)',p) for p in linhas):
        raise ValueError('Use perguntas sem credenciais, com até 4.000 caracteres por linha. Use sair apenas no chat.')
    return [gov.preparar_envio(p.strip(),gov.mascarar) for p in linhas]


class Atendimento:
    """Um único consumidor atende a fila. Confirmação, revisão e erro interrompem os envios seguintes."""
    def __init__(self,conversa,grupo,argumentos):
        if not conversa.persistir:raise ValueError('A fila exige uma conversa persistente.')
        self.conversa=conversa
        self.inicio=monotonic()
        self.fim=Event()
        self.pausar=Event()
        self.suspender=Event()
        self.trava=Lock()
        self.aberto=True
        self.etapa='Iniciando o atendimento'
        self.erro=''
        self.concluidas=0
        self.atual=None
        self.outras=[]
        self.grupo=list(grupo)
        self.thread=Thread(target=self.trabalhar,args=(dict(argumentos),),daemon=True)

    def adicionar(self,pergunta):
        q=validar_lote([pergunta])[0]
        with self.trava:
            if not self.aberto or self.pausar.is_set():return False
            self.outras.append(q)
            return True

    def relatar(self,etapa):self.etapa=etapa

    def trabalhar(self,argumentos):
        c=self.conversa
        try:
            while self.grupo and not self.pausar.is_set():
                self.atual=self.grupo.pop(0)
                r=c.responder(self.atual,'online',progresso=self.relatar,suspensao=self.suspender,**argumentos)
                self.concluidas+=1
                if c.escolha_uf or c.pausa or r.get('status') in ('erro','falha','retida','parcial'):break
                with self.trava:
                    if self.outras:
                        c.lote.extend(self.outras)
                        self.grupo.extend(self.outras)
                        self.outras=[]
                    if not self.grupo:self.aberto=False
                argumentos.update(decisao=None,recuperar=False)
                self.etapa='Preparando o próximo pedido'
        except Exception as exc:
            self.erro=type(exc).__name__
        finally:
            argumentos.clear()
            with self.trava:
                self.aberto=False
                c.lote.extend(self.outras)
            try:
                if c.revisao and (self.outras or c.lote):
                    with arq.trava(c.uid):
                        arq.conferir(c)
                        arq.gravar(c)
                if self.pausar.is_set() and c.revisao:c.suspender(True)
            except Exception as exc:self.erro=type(exc).__name__
            self.fim.set()


def tela(st,ss):
    """O temporizador repinta somente a área de andamento."""
    tarefa=ss.trabalho
    st.title('Atendimento em andamento',anchor=False)
    st.caption('Uma pergunta por vez · mantenha esta aba aberta até o fim da fila.')

    @st.fragment(run_every=.8)
    def andamento():
        if tarefa.fim.is_set():
            if tarefa.erro:ss.falha_arquivo='O atendimento foi interrompido. Reabra a conversa pelo histórico. Ocorrência · '+tarefa.erro
            if ss.pop('fechar_apos',False):tarefa.conversa.encerrar()
            ss.sessao=tarefa.conversa
            ss.pop('trabalho',None)
            ss.fim_atendimento=True
            st.rerun()
        st.caption(f'{tarefa.concluidas} concluída(s) · {monotonic()-tarefa.inicio:.0f} s')
        st.text(tarefa.atual or 'Preparando…')
        st.info(tarefa.etapa)
        with tarefa.trava:restantes=tarefa.grupo+tarefa.outras
        if restantes:
            st.markdown('**Próximas perguntas**')
            for i,p in enumerate(restantes,1):st.text(f'{i}. {p}')
        if tarefa.pausar.is_set():
            st.warning('Suspensão solicitada ao grafo.' if tarefa.suspender.is_set() else 'O pedido em execução poderá terminar. Os próximos ficarão pendentes.')
            return
        if st.button('Suspender novas delegações agora',key='suspensao_viva'):
            tarefa.suspender.set()
            tarefa.pausar.set()
            st.rerun()
        st.caption('Suspender bloqueia novas delegações assim que o grafo lê o sinal. Uma chamada já em curso pode terminar.')
        a,b=st.columns(2)
        if a.button('Pausar após este pedido',key='pausar_viva'):
            tarefa.pausar.set()
            st.rerun()
        fechar=b.button('Encerrar após este pedido',key='sair_viva')
        q=st.chat_input('Adicionar pergunta à fila ou digitar sair…',max_chars=4000,key='adicionar_viva')
        from agente import comando_sair
        if fechar or comando_sair(q):
            ss.fechar_apos=True
            tarefa.pausar.set()
            st.rerun()
        if q:
            try:
                if tarefa.adicionar(q):st.rerun()
                else:ss.falha_arquivo='A fila já terminou. Envie a pergunta novamente no chat.'
            except ValueError as e:st.warning(str(e))
    andamento()
    st.stop()
