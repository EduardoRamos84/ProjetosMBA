"""Limites temporários para o CADPREV. Só guarda horários e contadores de falhas, nunca dados de entes."""
from collections import deque
from threading import Lock
from time import monotonic
import re
import csv
from . import bases_cadastrais as bases

def natureza(tipo):
    # A leitura curta e o histórico dependem do mesmo recurso remoto.
    return "regime" if tipo in ("regime","historico") else "crp"

def falha_temporaria(texto):
    return bool(re.search(r"(?i)\b(?:HTTP(?: Error)?[ :]+(?:408|500|502|503|504)|PrazoWeb77|TimeoutError|"
                          r"ReadTimeout|ConnectTimeout|timed out|ConnectionResetError|ConnectionRefusedError)\b",texto))

class Disponibilidade:
    """Estado em memória, por recurso e por inicialização. Uma nova consulta reavalia o prazo."""
    def __init__(self, relogio=monotonic, janela=120, pausa=90):
        self.agora, self.janela, self.pausa = relogio, janela, pausa
        self._trava = Lock()
        self._falhas = {}
        self._ate = {}

    def em_pausa(self, tipo):
        k = natureza(tipo)
        with self._trava:
            return self._ate.get(k,0)>self.agora()

    def registrar(self, tipo, falhou):
        k = natureza(tipo)
        with self._trava:
            if not falhou:
                self._falhas.pop(k,None)
                self._ate.pop(k,None)
                return
            agora = self.agora()
            fila = self._falhas.setdefault(k,deque(maxlen=2))
            fila.append(agora)
            if len(fila)==2 and agora-fila[0]<=self.janela:
                self._ate[k] = agora+self.pausa
                fila.clear()

def contingencia(tipo, local):
    """A abreviação de prazo só é segura se o extrato desta consulta estiver íntegro."""
    try:
        return bases.recuperar(tipo,local)
    except (ValueError, OSError, KeyError, TypeError, csv.Error):
        return None

def extrato(backup, tipo, cadastro, modelo, motivo):
    campos, metadados = backup
    assunto = "Certificado de Regularidade Previdenciária" if tipo=="crp" else "Histórico do regime previdenciário"
    obj = modelo(assunto=assunto,**campos)
    return obj.model_dump_json(), {**cadastro,**metadados,"aguarda_ente":False,
             "rodape_cadprev":obj.resposta.splitlines()[-1],"diagnostico_95":motivo}

def leitura_longa(tipo, cadastro, modelo, consultar, limitar, circuito, *, renovar=False, apenas_api=False):
    """A identificação já terminou. Limitar somente a espera pela API, sem repetir o resolvedor."""
    recurso = "historico" if tipo=="regime" else tipo
    reserva = None if apenas_api else contingencia(recurso,cadastro["ente"])
    if reserva and not renovar and circuito.em_pausa(recurso):
        return extrato(reserva,recurso,cadastro,modelo,"Pausa temporária após falhas repetidas do recurso")
    try:
        if reserva and not renovar:
            texto, meta = limitar(lambda:consultar(cadastro),prazo=10)
        else:
            texto, meta = consultar(cadastro)
    except (TimeoutError,ConnectionError) as erro:
        circuito.registrar(recurso,True)
        if not reserva:
            raise
        return extrato(reserva,recurso,cadastro,modelo,type(erro).__name__)
    obj = modelo.model_validate_json(texto)
    falhas = [l for l in obj.limitacoes if falha_temporaria(l)]
    circuito.registrar(recurso,bool(falhas))
    if apenas_api:
        return bases.sem_rodape_generico(obj,meta)
    if falhas:
        meta = {**meta,"diagnostico_95":" · ".join(falhas)}
    # O leitor original recusa contradições de dados, CNPJ incorreto e registros ambíguos.
    return bases.complementar(tipo,texto,meta,modelo)

