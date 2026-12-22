"""Ponto de entrada comum ao Streamlit, à linha de comando e aos ensaios."""
from pathlib import Path
import json
import os
import tempfile
from contextlib import nullcontext
from ferramentas import historico as arq, opcoes as opts
from ferramentas.memoria import NOMES_TEMAS
import re
from time import perf_counter
from uuid import uuid4

# As sessões desta interface mantêm a telemetria local, inclusive no laboratório.
os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false")
from configuracao import diagnosticar
from ferramentas.memoria import resolver, resumo, SESSAO, LONGA, CONFIRMADA, LEGAL, DRAA
from preparar_base import preparar, ROOT
from v140 import governanca as gov
from ferramentas.bloco_40 import OBRIGATORIAS, OPCIONAIS, LABS, executar


def segredos():
    return diagnosticar().valores


def pendentes():
    return list(diagnosticar().problemas)


def resposta_contexto(ctx):
    # Esta resposta é uma leitura do estado real da aplicação, sem LLM.
    from ferramentas.cadastro import resposta
    if ctx.aviso:
        r=resposta(ctx.aviso)
        if ctx.escolha:
            r['opcoes_uf']=sorted(ctx.escolha.opcoes)
            r['status']='aguardando UF'
        r['passos']=['Confirmação do contexto · sem consulta externa']
    else:
        texto='Ente em análise' if ctx.origem==SESSAO else 'Referência salva neste computador'
        temas=', '.join(NOMES_TEMAS[t] for t in ctx.memoria.get('temas',[]) if t in NOMES_TEMAS)
        r=resposta(texto+' · '+resumo(ctx.memoria)+(' · '+temas if temas else '')+'.','contexto',[ctx.origem])
        r['passos']=['Leitura de contexto · '+ctx.origem+' · sem consulta externa']
    r['via']='Memória' if ctx.recordar else 'Confirmação'
    return r


def conferir_referencia(ctx,resultado):
    """Somente quando o grafo pede novamente um ente conhecido. Nunca substitui o parecer."""
    from ferramentas.cadastro import consultar, normal, assuntos
    if resultado.get('status')!='parcial' or ctx.origem not in (SESSAO,LONGA,CONFIRMADA) or resultado.get('pausa'):
        return
    if any(str(c.get('estado','')).lower() in ('fail','veto','retida','reprovada') for c in resultado.get('controles',[])):
        return
    texto=normal(ctx.consulta)
    if not assuntos(texto) or re.search(LEGAL,texto) or re.search(r'\b(?:somente|exclusiva\w*|apenas|nao use|sem csv|web|api|em tempo real)\b',texto):
        return
    mensagem=normal(str((resultado.get('final') or {}).get('resposta','')))
    if len(mensagem)>300 or not re.search(r'\b(?:qual|informe|indique|especifique|preciso|confirme)\b.+?\b(?:ente|municipio|cidade|uf)\b',mensagem):
        return
    try:
        local=consultar(ctx.consulta)
    except (ValueError, OSError, KeyError):
        return
    if local.get('status')=='consultada' and local.get('final',{}).get('fontes') and local.get('memoria',{}).get('alvo',{}).get('cnpj')==ctx.memoria['alvo']['cnpj']:
        resultado['conferencia_local']=local['final']


def comando_sair(texto):
    """Só reconhece o comando isolado, preservando perguntas sobre sair do RPPS."""
    return isinstance(texto,str) and bool(re.fullmatch(r'/?sair[.!]?',texto.strip(),re.I))


class Conversa:
    def __init__(self,persistir=False):
        self.uid=uuid4().hex
        self.persistir=persistir
        self.revisao=0
        self.ajustes={}
        self.titulo=''
        self.modo=''
        self.pendente_envio=None
        self.lote=[]
        self.suspensa=False
        self.nome = 'st_'+uuid4().hex
        self.memoria = {}
        self.turnos_grafo = 0
        self.historico = []
        self.bloquear_heranca=False
        self.contexto_pausa=None
        self.pausa = None
        self.temporario = None if persistir else tempfile.TemporaryDirectory(prefix="rpps_conversa_")
        self.dados = arq.pasta(self.uid) if persistir else Path(self.temporario.name)
        self.ocupado=False
        self.perfil=None
        self.escolha_uf=None
        self.encerrada=False

    def encerrar(self):
        """Fecha a sessão desta aba. A cópia persistente permanece no disco."""
        if self.ocupado:
            raise RuntimeError("Aguarde a conclusão do pedido antes de encerrar.")
        self.encerrada=True
        self.escolha_uf=self.pausa=self.contexto_pausa=self.perfil=None
        self.memoria={}
        self.historico=[]
        self.turnos_grafo=0
        self.bloquear_heranca=True
        self.pendente_envio=None
        self.lote=[]
        if self.temporario:self.temporario.cleanup()

    def limpar(self):
        self.encerrar()

    def nomear(self,nome):
        if self.revisao or self.historico:raise ValueError('O identificador de uma conversa iniciada é fixo.')
        if not re.fullmatch('[a-zA-Z0-9_-]{1,60}',nome):raise ValueError('Use até 60 letras sem acento, números, _ ou -.')
        arq.titulo_seguro(nome)
        if self.persistir and any(r['nome'].casefold()==nome.casefold() for r in arq.listar()):
            raise ValueError('Nome já usado. Selecione a conversa em Histórico ou escolha outro nome.')
        self.nome=self.titulo=nome

    def suspender(self,valor):
        from v140.trilha_29 import registrar_operador
        with arq.trava(self.uid):
            arq.conferir(self)
            if self.perfil and self.modo=='online':
                f=opts.pasta_grafo(self.dados)/('cooperacao_31I_'+self.nome+'.fila.json')
                resp=self.perfil[2]
                registrar_operador(f,'suspender' if valor else 'retomar',self.ajustes.get('executor') or resp,resp)
            self.suspensa=valor
            if self.revisao:arq.gravar(self)

    def responder(self,pergunta,modo,**kw):
        if comando_sair(pergunta) and not kw.get('decisao'):
            self.encerrar()
            return {'status':'encerrada','final':{'resposta':'Conversa encerrada.'}}
        if self.encerrada or self.ocupado:raise ValueError('Conversa indisponível.')
        if self.suspensa:raise ValueError('Retome as delegações antes de continuar.')
        if not isinstance(pergunta,str) or not pergunta.strip() or len(pergunta)>4000:
            raise ValueError('A pergunta precisa ter de 1 a 4.000 caracteres.')
        if re.search(r'(?i)(?:sk-(?:proj-)?|sb_(?:secret|publishable)_|gsk_|lsv2_|gh[pousr]_)[a-z0-9_-]{10,}|(?:api_key|senha|password)\s*[:=]|bearer\s+\S+',pergunta):
            raise ValueError('Remova credenciais antes de enviar a pergunta.')
        if modo not in ('online','local') or (self.modo and modo!=self.modo):raise ValueError('Escolha a conversa correta.')
        if modo=='online' and not kw.get('autorizar'):raise PermissionError('Autorize as consultas para prosseguir.')
        conf=opts.validar(kw.pop('opcoes',None) or self.ajustes)
        if self.persistir and conf['avulsa']:raise ValueError('Uma consulta avulsa exige uma sessão separada.')
        recuperar=kw.pop('recuperar',False)
        if self.pendente_envio and not recuperar:
            raise ValueError('Há um envio interrompido. Use a recuperação do pedido.')
        if self.pendente_envio and self.pendente_envio['pergunta']!=pergunta:
            raise ValueError('Pedido de recuperação diferente do original.')
        if self.pausa and not kw.get('decisao'):raise ValueError('Resolva a intervenção antes de continuar.')
        if self.perfil and self.perfil!=(modo,kw.get('perfil','Técnico'),kw.get('operador','Eduardo Ramos')):
            raise ValueError('Reabra com o responsável e o perfil de origem.')
        with arq.trava(self.uid) if self.persistir else nullcontext():
            arq.conferir(self)
            self.modo=modo
            self.ajustes=opts.sem_credenciais(conf)
            if not self.titulo:
                titulo=gov.preparar_envio(pergunta,gov.mascarar).strip()
                self.titulo=titulo[:61]+('…' if len(titulo)>61 else '')
            if conf['avulsa'] and not self.escolha_uf:
                self.memoria={}
                self.bloquear_heranca=True
                self.turnos_grafo=0
            r=self._processar(pergunta,modo,opcoes=conf,**kw)
            self.pendente_envio=None
            if self.lote and self.lote[0]==pergunta:self.lote.pop(0)
            arq.gravar(self)
            return r

    def _processar(self,pergunta,modo,*,opcoes,progresso=None,suspensao=None,autorizar=False,perfil='Técnico',operador='Eduardo Ramos',decisao=None,credenciais=None,memoria_salva=None):

        if not decisao and comando_sair(pergunta):
            self.encerrar()
            return {'status':'encerrada','final':{'resposta':'Conversa encerrada.'}}
        if self.encerrada:
            raise ValueError("A conversa foi encerrada. Inicie uma nova conversa.")
        if self.pausa and not decisao:
            raise ValueError("Conclua a intervenção em aberto.")
        if self.perfil and self.perfil!=(modo,perfil,operador):
            raise ValueError("Para trocar o modo, o perfil ou o responsável, inicie nova conversa.")
        if not pergunta.strip() or len(pergunta)>4000:
            raise ValueError("Envie uma pergunta com até 4.000 caracteres.")
        if modo not in ('online','local'):
            raise ValueError('Modo não reconhecido.')
        if modo=='online' and not autorizar:
            raise PermissionError('As consultas externas estão desligadas.')
        self.ocupado=True
        try:
            inicio=perf_counter()
            numero=len(self.historico)+1
            limpo=gov.preparar_envio(pergunta,gov.mascarar)
            if decisao and self.contexto_pausa:
                contexto=self.contexto_pausa
                if decisao.get('ente'):
                    novo=resolver(str(decisao['ente']),{}, {})
                    if novo.origem:
                        contexto=novo
            else:
                salva={} if self.bloquear_heranca else (memoria_salva or {})
                contexto=resolver(pergunta,self.memoria,salva,self.escolha_uf)
            if not decisao and (contexto.recordar or contexto.aviso) and not (modo=="online" and contexto.varios):
                resultado=resposta_contexto(contexto)
            elif modo=="local":
                from ferramentas.cadastro import consultar
                resultado=consultar(contexto.consulta)
                resultado['via']='CADPREV local'
                extraida=resultado.pop('memoria',{})
                if extraida.get('alvo') and contexto.origem:
                    contexto.memoria['temas']=extraida.get('temas',[])
                    if not contexto.memoria.get('ano') and DRAA.intersection(contexto.memoria['temas']):
                        contexto.memoria['ano']=extraida.get('ano')
                        contexto.ano_usado=extraida.get('ano')
            elif modo=="online":
                extra={}
                if decisao:
                    if not self.pausa:
                        raise ValueError("Não há uma autorização em aberto.")
                    extra=dict(pedido=self.pausa["pedido"],pausa_id=self.pausa['pausa']['id'],decisao=decisao)
                    limpo=self.pausa["pergunta"]
                texto=gov.preparar_envio(contexto.consulta,gov.mascarar)
                # O grafo exige turnos consecutivos. As leituras de memória locais
                # são exibidas na conversa, sem criar uma lacuna no checkpoint.
                turno_grafo=self.turnos_grafo+1
                if self.pendente_envio:
                    extra.update(pedido=self.pendente_envio['id'],recuperar=True)
                    texto=self.pendente_envio['texto']
                    contexto=resolver(texto,{}, {})
                elif self.persistir and not decisao:
                    extra['pedido']=uuid4().hex
                    self.pendente_envio=dict(id=extra['pedido'],pergunta=limpo,texto=texto)
                    self.perfil=(modo,perfil,operador)
                    arq.gravar(self)
                if progresso is not None:extra["progresso"]=progresso
                if suspensao is not None:extra["suspensao"]=suspensao
                resultado=executar(self.dados,self.nome,turno_grafo,texto,modo=modo,opcoes=opcoes,segredos=segredos() if credenciais is None else credenciais,
                    autorizado=autorizar,perfil=perfil,operador=operador,**extra)
                resultado['via']='Bloco 40'
                resultado['turno_grafo']=turno_grafo
                if not resultado.get('pausa'):
                    self.turnos_grafo=turno_grafo
                conferir_referencia(contexto,resultado)
            self.escolha_uf=contexto.escolha
            self.perfil=(modo,perfil,operador)
            resultado.update(pergunta=limpo,turno=numero,tempo=round(perf_counter()-inicio,2),modo=modo)
            if resultado.get('pausa'):
                self.contexto_pausa=contexto
                self.pausa=resultado
            else:
                self.pausa=None
                self.contexto_pausa=None
                if contexto.bloquear_heranca:
                    self.memoria={}
                    self.bloquear_heranca=True
                if contexto.origem and resultado.get("status") not in ("retida","erro","falha"):
                    self.memoria=dict(contexto.memoria)
                    self.bloquear_heranca=False
                    resultado['contexto']=contexto.registro()
                elif contexto.origem and contexto.memoria.get('alvo')!=self.memoria.get('alvo'):
                    # Uma mudança de ente que falhou não pode voltar em silêncio ao anterior.
                    self.memoria={}
                    self.bloquear_heranca=True
                self.historico.append(resultado)
            return resultado
        finally:
            self.ocupado=False


def laboratorio(modo):
    if modo not in LABS:
        raise ValueError('Escolha um ensaio local.')
    with tempfile.TemporaryDirectory(prefix='rpps_laboratorio_') as pasta:
        inicio=perf_counter()
        r=executar(pasta,'lab_'+uuid4().hex,1,'',modo=modo)
        r.update(modo=modo,turno=1,tempo=round(perf_counter()-inicio,2))
        return r


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description="Consulta cadastral sem credenciais.")
    parser.add_argument("pergunta",nargs="?")
    parser.add_argument("--laboratorio",choices=["lab_ok","lab_veto"])
    args=parser.parse_args()
    preparar()
    if args.laboratorio:
        print(json.dumps(laboratorio(args.laboratorio),ensure_ascii=False,indent=2))
    else:
        sessao=Conversa()
        try:
            while True:
                msg=args.pergunta or input('Pergunta (sair para encerrar) > ')
                if comando_sair(msg) or msg.strip().lower()=='fim':break
                r=sessao.responder(msg,"local")
                print(*r['passos'],sep='\n')
                print(r['final']['resposta'])
                for k in ('fontes','limitacoes'):
                    print(*r['final'][k],sep='\n')
                if args.pergunta:break
        finally:
            sessao.limpar()
