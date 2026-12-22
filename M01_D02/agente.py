"""Ponto de entrada comum ao Streamlit, à linha de comando e aos ensaios."""
from pathlib import Path
import json
import os
import tempfile
from time import perf_counter
from uuid import uuid4

# As sessões desta interface mantêm a telemetria local, inclusive no laboratório.
os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false")
from dotenv import dotenv_values
from preparar_base import preparar, ROOT
from v140 import governanca as gov
from ferramentas.bloco_40 import OBRIGATORIAS, OPCIONAIS, LABS, executar


def segredos():
    # Variáveis do ambiente prevalecem sobre um arquivo local opcional.
    local = dotenv_values(ROOT/".env", interpolate=False) if (ROOT/".env").is_file() else {}
    return {k: (os.environ.get(k) or local.get(k) or '').strip() for k in OBRIGATORIAS+OPCIONAIS}


def pendentes():
    valores=segredos()
    return [k for k in OBRIGATORIAS if not valores[k]]


class Conversa:
    def __init__(self):
        self.nome = 'st_'+uuid4().hex
        self.memoria = {}
        self.historico = []
        self.pausa = None
        self.temporario = tempfile.TemporaryDirectory(prefix="rpps_conversa_")
        self.dados = Path(self.temporario.name)
        self.ocupado=False
        self.perfil=None

    def limpar(self):
        self.temporario.cleanup()

    def responder(self,pergunta,modo,*,autorizar=False,perfil='Técnico',operador='Eduardo Ramos',decisao=None):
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
            if modo=="local":
                from ferramentas.cadastro import consultar
                resultado=consultar(pergunta,self.memoria)
                self.memoria=resultado.pop('memoria',{})
            elif modo=="online":
                extra={}
                if decisao:
                    if not self.pausa:
                        raise ValueError("Não há uma autorização em aberto.")
                    extra=dict(pedido=self.pausa["pedido"],pausa_id=self.pausa['pausa']['id'],decisao=decisao)
                    limpo=self.pausa["pergunta"]
                resultado=executar(self.dados,self.nome,numero,limpo,modo=modo,segredos=segredos(),
                    autorizado=autorizar,perfil=perfil,operador=operador,**extra)
            else:
                raise ValueError("Modo não reconhecido.")
            self.perfil=(modo,perfil,operador)
            resultado.update(pergunta=limpo,turno=numero,tempo=round(perf_counter()-inicio,2),modo=modo)
            if resultado.get('pausa'):
                self.pausa=resultado
            else:
                self.pausa=None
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
