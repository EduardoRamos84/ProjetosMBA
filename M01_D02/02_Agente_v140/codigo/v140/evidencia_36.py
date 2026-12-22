"""Vínculos locais da mesma leitura. Não consulta fontes fora do turno."""
import json,re
from .governanca import normal
from .consenso_36 import campos

def segregacao(pergunta):
    p=normal(pergunta)
    return bool(re.search(r"\b(segregacao|composicao (?:de|da) massa)\b",p))

def assunto_unico(pergunta):
    p=normal(pergunta)
    return segregacao(p) and not re.search(r"\b(?:lei|leis|legal|juridic\w*|norma\w*|legislacao|artigo|dispositivo|fundament\w*|vigencia|crp|regime|cnpj|prefeito|custeio|contribui\w*|aliquota\w*|taxa|percentua\w*|plano\w*|aposent\w*|pensao|compar\w*|valores|remuneracao|titular|dipr|outros|demais)\b",p)

def texto_leitura(msg):
    texto=msg.text
    try:
        obj=json.loads(texto)
        if isinstance(obj,dict):texto=obj.get("resposta","")
    except (ValueError,TypeError):pass
    return texto if isinstance(texto,str) else ""

def valores(msg,pergunta):
    a=msg.artifact
    if (msg.status!="success" or msg.name not in ("consulta_csv_cadprev","consulta_api_cadprev")
        or not isinstance(a,dict) or a.get("retida_28") or a.get("sem_evidencia")):return []
    pares=list(campos(a))
    if pares:return pares
    if (msg.name!="consulta_csv_cadprev" or not a.get("quadro_csv") or not segregacao(pergunta)):return []
    texto=texto_leitura(msg)
    ano=str(a.get("exercicio") or "")
    anos=set(re.findall(r"(?im)^Exercício do DRAA:\s*(\d{4})\b",texto))
    dados=re.findall(r"(?im)^Segregação de massa civil:[ \t]*([^\r\n]+)",texto)
    if anos!={ano} or len(dados)!=1:return []
    valor=dados[0].strip().removesuffix(".").strip()
    if not 3<=len(valor)<=180 or re.search(r"ausente|inconclus|indisponivel|nao informad|nao verificad",normal(valor)):return []
    return [("segregacao_civil",ano,valor)]

def candidatas(msg,fontes,pergunta):
    saida=[]
    for campo,ano,valor in valores(msg,pergunta):
        ids=[k for k,f in fontes.items() if f.get("leitura")==msg.tool_call_id and f.get("papel")=="cadastro"
             and f.get("ente") and not f.get("documento") and not f.get("so_pista")
             and normal(valor) in normal(f.get("texto",""))]
        if msg.name=="consulta_csv_cadprev" and "segrega" in campo:
            csv=[k for k in ids if re.search(r"28[- ]+segregacao de massa\.csv",normal(fontes[k].get("origem","")))]
            if csv:ids=csv
            elif len(ids)!=1 or any(re.search(r"\b(?:ibge|siconfi)\b",normal(fontes[k]["origem"])) for k in ids):continue
        if len(ids)!=1:continue
        k=ids[0]
        saida.append(dict(campo=campo,ano=ano,valor=valor,fonte=k,leitura=msg.tool_call_id,ente=fontes[k]["ente"]))
    return saida

def elegivel(mensagens):
    return any(valores(m,mensagens[0].text) for m in mensagens if getattr(m,"type",None)=="tool")

def concisa(caso,texto,limites,decisao):
    itens=caso.get("campos_36") or []
    if (len(itens)!=1 or not assunto_unico(caso["pergunta"]) or
        decisao.get("decisao") not in ("sem divergência comparável","confirmado","abstenção","suficiente")):return texto,limites
    item=itens[0]
    if "segrega" not in item["campo"] or normal(item["valor"]) not in normal(texto):return texto,limites
    if normal(caso.get("ente") or "")!=normal(item["ente"]) or not item["ano"]:return texto,limites
    if not re.search(r"(?m)^Segregação de massa civil:|Campo declarado ·",texto):return texto,limites
    # Reduzir somente a apresentação cadastral. Resposta bruta e provas ficam na auditoria.
    if re.search(r"(?i)\b(?:art\.|lei nº|lei complementar|Decreto nº|PDF \[)",texto):return texto,limites
    linhas=[f"{item['ente']} · DRAA {item['ano']} · Segregação de massa civil",f"Campo declarado · «{item['valor']}»."]
    valor=normal(item["valor"])
    duplo="instituid" in valor and "mantid" in valor and " ou " in valor
    if duplo:linhas.append("O campo reúne instituição e manutenção. Ele não permite determinar o ano em que a segregação começou.")
    linhas.extend(l for l in texto.splitlines() if l.startswith(("Referência do acervo CSV","Base CSV CADPREV","Data da consulta","Envio selecionado")))
    if decisao.get("decisao")=="confirmado":linhas.append("Leitura confirmada pelo consenso.")
    avisos=[]
    for l in limites:
        t=normal(l)
        if duplo and 'institui' in t and 'mantid' in t and not re.search(r'\b(?:lei|norma|artigo|vigen\w*|fonte|conflito)\b',t):continue
        if t not in {normal(x) for x in avisos}:avisos.append(l)
    if not any("vigen" in normal(x) for x in avisos):avisos.append("A declaração cadastral não comprova vigência jurídica.")
    return "\n".join(linhas),avisos
