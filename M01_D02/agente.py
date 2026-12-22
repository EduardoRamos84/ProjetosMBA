"""Ponto de entrada comum ao Streamlit, à linha de comando e aos ensaios."""
from pathlib import Path
import json
import os
import tempfile
from time import perf_counter
from uuid import uuid4

# As sessões desta interface mantêm a telemetria local, inclusive no laboratório.
os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false")
from configuracao import diagnosticar
from ferramentas.memoria import resolver
from preparar_base import preparar, ROOT
from v140 import governanca as gov
from ferramentas.bloco_40 import OBRIGATORIAS, OPCIONAIS, LABS, executar


def segredos():
    return diagnosticar().valores


def pendentes():
    return list(diagnosticar().problemas)


class Conversa:
    def __init__(self):
        self.nome = 'st_'+uuid4().hex
        self.memoria = {}
        self.historico = []
        self.bloquear_heranca=False
        self.contexto_pausa=None
        self.pausa = None
        self.temporario = tempfile.TemporaryDirectory(prefix="rpps_conversa_")
        self.dados = Path(self.temporario.name)
        self.ocupado=False
        self.perfil=None

    def limpar(self):
        self.temporario.cleanup()

    def responder(self,pergunta,modo,*,autorizar=False,perfil='Técnico',operador='Eduardo Ramos',decisao=None,credenciais=None,memoria_salva=None):
        if self.ocupado:
            raise RuntimeError("Aguarde o pedido que está em execução.")
        if self.pausa and not decisao:
            raise ValueError("Conclua a intervenção em aberto.")
        if self.perfil and self.perfil!=(modo,perfil,operador):
            raise ValueError("Para trocar o modo, o perfil ou o responsável, inicie nova conversa.")
        if not pergunta.strip() or len(pergunta)>4000:
            raise ValueError("Envie uma pergunta com até 4.000 caracteres.")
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
                contexto=resolver(pergunta,self.memoria,salva)
            if modo=="local":
                from ferramentas.cadastro import consultar
                anterior=self.memoria if not contexto.bloquear_heranca else {}
                resultado=consultar(contexto.consulta,anterior)
                extraida=resultado.pop('memoria',{})
                if extraida.get('alvo') and contexto.origem:
                    contexto.memoria['temas']=extraida.get('temas',[])
                    if not contexto.memoria.get('ano') and contexto.memoria['temas'] and any(
                            x in ('taxa','segregacao','Ente','Ativos','Aposentados','Pensionistas','Todas')
                            for x in contexto.memoria['temas']):
                        contexto.memoria['ano']=extraida.get('ano')
            elif modo=="online":
                extra={}
                if decisao:
                    if not self.pausa:
                        raise ValueError("Não há uma autorização em aberto.")
                    extra=dict(pedido=self.pausa["pedido"],pausa_id=self.pausa['pausa']['id'],decisao=decisao)
                    limpo=self.pausa["pergunta"]
                texto=gov.preparar_envio(contexto.consulta,gov.mascarar)
                resultado=executar(self.dados,self.nome,numero,texto,modo=modo,segredos=segredos() if credenciais is None else credenciais,
                    autorizado=autorizar,perfil=perfil,operador=operador,**extra)
            else:
                raise ValueError("Modo não reconhecido.")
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
                    self.memoria=contexto.memoria
                    self.bloquear_heranca=False
                    resultado['contexto']=contexto.registro()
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
                if msg.lower().strip() in ('sair','fim'):break
                r=sessao.responder(msg,"local")
                print(*r['passos'],sep='\n')
                print(r['final']['resposta'])
                for k in ('fontes','limitacoes'):
                    print(*r['final'][k],sep='\n')
                if args.pergunta:break
        finally:
            sessao.limpar()
