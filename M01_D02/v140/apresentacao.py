"""Dados do próprio turno para o cartão, histórico e transcrição sanitizada."""
import re
from .privacidade import mascarar

def identificar(leituras, resposta):
    nomes={}
    so_cnpj = re.fullmatch(r"(?:\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})",resposta.strip())
    for msg in leituras:
        if msg.status!="success" or not isinstance(msg.artifact,dict):continue
        local=msg.artifact.get("ente")
        if not isinstance(local,dict):continue
        uf=local.get("uf","")
        nome=local.get("municipio","")
        doc=re.sub(r"\D","",str(local.get("cnpj","")))
        if not nome or not isinstance(nome,str) or not re.fullmatch(r"[A-Z]{2}",str(uf)) or len(doc)!=14:continue
        if so_cnpj and doc!=re.sub(r"\D","",resposta):continue
        nomes[doc]=f"{nome}/{uf}"
    return list(dict.fromkeys(nomes.values()))

def etiquetas(contexto):
    if not contexto:return []
    g=contexto.get("governanca_28",{})
    p=g.get("entrada_sanitizada",contexto.get("pergunta",""))
    if g.get("entrada",{}).get("acao")=="reter":p="[Pedido retido pela política de uso]"
    nomes=contexto.get("entes_cartao_95",[])
    campos=[("Pergunta",mascarar(str(p)))] if p else []
    if contexto.get("resumo_draa_95") and contexto.get("status")=="aprovada":
        campos.append(("Cobertura","Totais declarados por plano · sem conclusão de vigência"))
    if contexto.get("status")=="datada":
        campos.append(("Cobertura","Completa na data-base do CSV"))
    elif contexto.get("status")=="parcial" and contexto.get("cobertura_95"):
        campos.append(("Cobertura","Parcial · confira o que falta confirmar"))
    if any(x.get("reuso") for x in g.get("evidencias_95",[])):
        campos.append(("Origem","Ficha oficial validada no turno anterior desta conversa"))
    if nomes:campos.append(("Ente" if len(nomes)==1 else "Entes",mascarar(" e ".join(nomes))))
    return campos

def priorizar_csv(obj):
    """Manter o diagnóstico, as origens e todas as parcelas, com o dado recuperado à frente."""
    t=obj.resposta
    if not any("CSV CADPREV" in f for f in obj.fontes):return obj
    partes=re.split(r"\n\n(?=Acervo CSV CADPREV|[^\n]{1,95} · DRAA civil \d{4} · CSV CADPREV)",t,maxsplit=1)
    if (len(partes)!=2 or not re.search("Nenhum plano civil confirmado|Sem quadro de custeio recuperado",partes[0])
        or "%" not in partes[1] or "API CADPREV" not in partes[0]):return obj
    return obj.model_copy(update={"resposta":partes[1]+"\n\nDiagnóstico da consulta inicial\n"+partes[0]})


def limitar_detalhes_110(limites, detalhar):
    """Preservar o diagnóstico integral na auditoria e em modo Técnico."""
    if detalhar:return limites
    novos=[]
    for linha in limites:
        if re.search(r"HTTP(?:StatusError| Error| \d{3})|Timeout|ProtocolError|ValueError|ConnectError|ConnectionError|Janela de busca web",linha,re.I):
            prefixo=re.split(r"Web · |Leitura API incompleta|https?://|HTTP|(?:\w*Timeout\w*|\w+Error)\b|Janela de busca",linha,1)[0].strip(" |·:")
            linha=(prefixo+" " if prefixo else "")+"Uma consulta externa ficou incompleta. Confira as fontes disponíveis."
        novos.append(linha)
    return list(dict.fromkeys(novos))
