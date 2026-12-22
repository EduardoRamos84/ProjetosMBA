"""Resolver o alcance de uma continuação sem escolher um especialista ou uma ferramenta."""
import re
from .governanca import normal
from .routing_35 import CAPABILITY_GRAPH
from .continuidade_123 import referencia_proxima, mencao

NORMAS={"legislacao","dispositivo_legal"}
VALORES={"declaracao_previdenciaria","dados_financeiros","dados_atuariais"}

def sinal(p):
    """A distinção orienta a extração. Nenhum sinal concede capacidade."""
    t=normal(p)
    lei=bool(re.search(r"\b(?:lei|leis|lc|normas?|art(?:igo)?s?|decreto|portaria|vigencia|vigente|teto|limite|legal|juridic\w*|institui\w*|legislacao)\b",t))
    numero=bool(re.search(r"\b(?:aliquota\w*|percentua\w*|taxas?|contribuico?es|contribuicao|patronal|valor(?:es)?)\b",t))
    registro=bool(re.search(r"\b(?:draa|dipr|declarad\w*|informad\w*|cadprev|registrad\w*)\b",t))
    if lei and registro:return "comparar os objetos quando ambos forem pedidos"
    if lei:return "examinar o fundamento normativo solicitado"
    if registro or numero and re.search(r"\b(?:qual|quais|quanto|valor|percentual|aliquota|patronal)\b",t):
        return "distinguir o dado quantitativo do teto legal"
    return ""

def contexto_router(historico,pedido,ref):
    """Janela menor apenas para a triagem. O histórico integral continua no checkpoint."""
    t=normal(pedido)
    if re.search(r"\b(?:anterio\w*|historico|primeir\w*|ultim\w*|resum\w*|citad\w*|fontes?|conversa|compar\w*|perguntei|mencionei|respondeu|retom\w*|aquel\w*)\b",t):
        return historico
    if not ref.get("ente") or ref.get("multiplo"):return historico
    janela=historico[-8:]
    return [v if 'pedido' in v else {k:valor[:400] for k,valor in v.items() if k!="fontes"}
            for v in janela]

def explicito(nome,p):
    n=normal((nome or "").split("/")[0].strip())
    if n in ("distrito federal","df"):
        return bool(re.search(r"\b(?:df|distrito federal)\b",p))
    return bool(n and re.search(r"\b"+re.escape(n)+r"\b",p))

def proteger_retomada(plano,q,mensagens,ref):
    """Conservar o escopo mais próximo. Uma referência a regime requer antecedente pertinente."""
    from .autonomia_35 import local
    from .contexto_35 import referencia
    itens=plano["intents"]
    if q.additional_kwargs.get("complemento_35"):return
    if any(i["action"] in ("alterar","excluir","calcular") or
           (i["action"],i["resource"]) not in CAPABILITY_GRAPH for i in itens):return
    p=normal(q.additional_kwargs.get("original_95",q.text))
    proximo=referencia_proxima(q,mensagens,ref)
    if re.search(r"\b(?:esse|este|desse|deste|nesse|neste|aquele|daquele|mesmo) regime\b",p) and not re.search(r"\b(?:rpps|rgps|rpc|proprio|geral|complementar)\b",p):
        if proximo not in ("regime","historico") and ref.get("tema") not in ("regime","historico"):
            return dict(plano,pendencia="referencia"),{}
        if ref.get("tema") in ("titular","cnpj") or not proximo:
            return dict(plano,pendencia="referencia"),{}
    if len(itens)!=1 or itens[0]["resource"] not in NORMAS|VALORES:return
    i=dict(itens[0])
    nome,uf=local(i)
    if explicito(nome,p) or mencao(q) or i.get("filter_cnpj") or re.search(r"/[a-z]{2}\b",p):return
    if re.search(r"\b(?:primeir\w*|anterior\w*|outro|aquel\w*|ambos|compar\w*|volta\w*|retom\w*)\b",p):return
    vinculo=re.search(r"\b(?:d?ess[ea]s?|d?est[ea]s?|mesm[oa]s?|ness[ae]|nest[ae])\b",p) or re.match(r"^e (?:a|o|os|as|qual|quanto)\b",p)
    quantia=sinal(p)=="distinguir o dado quantitativo do teto legal" and bool(re.search(r"\b(?:aliquota|taxa|patronal|servidores|contribuicao)\b",p))
    if not (vinculo or i["is_follow_up"] or quantia):return
    if re.search(r"\b(?:o que e|para que serve|em geral|de modo geral|como funciona)\b",p) and not vinculo:return
    if ref.get("multiplo"):return dict(plano,pendencia="referencia"),{}
    if not proximo or not ref.get("ente") or not ref.get("uf"):
        # Uma lei identificada e um artigo explícito podem estar na conversa pública
        # mesmo sem metadados cadastrais, como em uma consulta exclusivamente jurídica.
        if vinculo and not nome:return dict(plano,pendencia="referencia"),{}
        return
    if nome and normal(nome)!=normal(ref["ente"]) and not (normal(nome)=="df" and ref["uf"]=="DF") or uf and uf!=ref["uf"]:
        # A LLM pode ter percebido uma nova cidade. Nunca substituí-la automaticamente.
        if vinculo or i.get("is_follow_up"):return dict(plano,pendencia="referencia"),{}
        return
    if not nome and re.search(r"\b(?:em|municipio de|cidade de|estado de|para o ente)\s+[a-z]",p):return
    if plano["pendencia"]=="referencia" and not (vinculo and ref.get("tema") not in ("outro","titular","cnpj",None)):return
    i.update(filter_entity=ref["ente"],filter_uf=ref["uf"],is_follow_up=True)
    if quantia and not re.search(r"\b(?:de acordo com|conforme|segundo|pela|pelo|previst[ao]|fixad[ao])\b",p):
        i.update(filter_law=None,filter_article=None)
    r=referencia(i,q.text,"conversa",ref)
    if i["resource"] in NORMAS and vinculo and r.get("tema")=="outro" and ref.get("tema")=="segregacao":
        r["tema"]="norma_segregacao"
    return dict(plano,intents=[i],pendencia="nenhuma"),r

