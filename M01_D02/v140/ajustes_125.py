"""Regras gerais da entrega. Nenhuma resposta depende de um município ou de um documento fixo."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import re
from .governanca import normal

BR=ZoneInfo("America/Sao_Paulo")

def registro_hora(instante=None):
    valor=instante or datetime.now(timezone.utc)
    if valor.tzinfo is None:raise ValueError("Informe o fuso do registro.")
    return dict(utc=valor.astimezone(timezone.utc).isoformat(),
                local=valor.astimezone(BR).isoformat(),data=valor.astimezone(BR).date().isoformat())

def hoje():
    return datetime.now(BR).date()

def classificar_servico(texto):
    t=normal(texto)
    if re.search(r"\b(?:http(?: error)?|status|erro)\s*[:=]?\s*5\d\d\b",t):return "falha_servidor"
    if re.search(r"\b(?:timeout|timed out|tempo esgotado|prazo excedido)\b",t):return "tempo_esgotado"
    if re.search(r"\b(?:sem registro|nenhum registro|nao localizado|sem dados)\b",t):return "sem_registro"
    return "sem_diagnostico"

def diagnosticar(leituras):
    eventos=[]
    for m in leituras:
        if m.name not in ("consulta_api_cadprev","consulta_csv_cadprev"):continue
        a=m.artifact if isinstance(m.artifact,dict) else {}
        if a.get("retida_28"):continue
        tipo=classificar_servico(" ".join(str(t) for t in (m.text,a.get("diagnostico_95",""),a.get("erro",""))))
        if a.get("incidente_38")=="prazo_esgotado":tipo="tempo_esgotado"
        fonte=a.get("fonte_csv_95")
        if m.name=="consulta_csv_cadprev" and m.status=="success" and not a.get("sem_evidencia"):
            fonte=fonte or "CSV do turno"
        from .criterios_127 import situacao_csv
        separado=situacao_csv(m) or {}
        eventos.append(dict(leitura=m.tool_call_id,canal=m.name,estado=m.status,
                            diagnostico=separado.get("diagnostico",tipo),fonte_alternativa=fonte,
                            base=separado.get("base") or a.get("base_csv_95")))
    return eventos

def organizar(obj,exigencias,revisao=""):
    """Conservar a substância. Só destacar texto já produzido e reunir ressalvas equivalentes."""
    limites=[]
    vistos=set()
    destaque=None
    from .criterios_127 import agrupar_ressalvas
    for item in agrupar_ressalvas(obj.limitacoes):
        chave=normal(item).strip(" .")
        # Uma menção de plano, período ou fonte específica não é descartada.
        chave=re.sub(r"\b(efetivamente )?(usad[ao]|utilizad[ao]|aplicad[ao])\b","aplicada",chave)
        chave=re.sub(r"\b(falta prova de|falta confirmar|sem prova de)\b","pendente",chave)
        if chave in vistos:continue
        vistos.add(chave)
        limites.append(item)
        if item==revisao and revisao:destaque=item
        elif not revisao and exigencias and re.search(
            r"\b(?:nao (?:basta[m]?|comprova[m]?|demonstra[m]?|permite[m]? (?:confirmar|concluir))|insuficiente[s]? para)\b",chave):
            if destaque is None and not re.search(r"\b(?:nao (?:basta|comprova|demonstra)\w*|insuficient\w*)\b",normal(obj.resposta)) and not re.search(r"data (?:do recorte|da consulta)",chave):
                destaque=item
    texto=obj.resposta
    if destaque and destaque not in texto and not destaque.startswith("Revisão humana"):
        if revisao and "\n\n" in texto:
            primeira,resto=texto.split("\n\n",1)
            texto="\n\n".join([primeira,destaque,resto])
        else:
            texto=destaque+"\n\n"+texto
        limites.remove(destaque)
    return obj.model_copy(update=dict(resposta=texto,limitacoes=limites))

def recorte_planos(grupo,ente):
    """Normalizar só os conjuntos completos. Um sufixo de regra exige a mesma jurisdição."""
    from .deliberacao_36 import chave,ente_canonico,grupo_comum
    texto=grupo_comum(grupo)
    alvo=chave(ente_canonico(ente))
    if not alvo:return texto
    x=re.fullmatch(r"(.+?)(?:;\s*regra do rpps/(.+))?",texto)
    if not x:return texto
    if x[2] and chave(ente_canonico(x[2]))!=alvo:return texto
    partes=re.split(r"\s+e\s+|\s*,\s*",x[1])
    if len(partes)!=2:return texto
    nomes=[re.sub(r"^planos? ","",p) for p in partes]
    return "planos financeiro e previdenciario" if set(nomes)=={"financeiro","previdenciario"} else texto
