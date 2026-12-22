"""Continuidade por dimensão, com escopo de leitura validado pelo Router e pela sessão."""
import re
from .governanca import normal
from .routing_35 import CAPABILITY_GRAPH
from langchain_core.messages import HumanMessage

def mencao(q):
    """Uma elipse do tipo 'e de <nome>?' oferece um candidato, nunca um cadastro comprovado."""
    texto=q.additional_kwargs.get("original_95",q.text).strip(" \t\r\n.?!")
    m=re.fullmatch(r"(?:e\s+)?(?:de|do|da|em)\s+([^\W\d_][^\d_?!/,;:\n]{0,72}?)(?:\s*/\s*([a-z]{2}))?",texto,re.I)
    if not m:return
    nome=m[1].strip()
    if (not re.fullmatch(r"[^\W\d_][\w '’.-]*",nome) or
        re.search(r"\b(?:mesm[oa]|ambos|d?ess[ae]|d?est[ae]|municipio|ente|cidade|estado|e|ou|cnpj|crp|regime|lei|aliquota|cadprev|agora|hoje|ontem|novo|anterior)\b",normal(nome))):
        return
    return nome,(m[2] or "").upper()

def referencia_proxima(q,historico,ref):
    fila=q.additional_kwargs.get("fila_26") or {}
    if not fila.get("conversa") or not ref.get("ente") or ref.get("multiplo"):return
    anteriores=[]
    for h in historico:
        if not isinstance(h,HumanMessage):continue
        if h.id==q.id:break
        anteriores.append(h)
    if not anteriores:return
    h=anteriores[-1]
    outra=h.additional_kwargs.get("fila_26") or {}
    if outra.get("conversa")!=fila["conversa"] or outra.get("turno")!=ref.get("turno"):return
    if not isinstance(outra.get("turno"),int) or outra["turno"]+1!=fila.get("turno"):return
    from .contexto import inferir_tema
    return inferir_tema(h.additional_kwargs.get("original_95",h.text)) or ref.get("tema")

def trocar_ente(plano,q,historico,ref,i):
    """Manter intenção autorizada e tema. Nenhum identificador do ente anterior migra."""
    from .contexto_35 import valido
    if q.additional_kwargs.get("complemento_35"):return
    local=mencao(q)
    if not local:return
    cidade,uf=local
    if uf and not valido(cidade,uf):return
    anterior=referencia_proxima(q,historico,ref)
    if anterior not in ("cnpj","regime","historico","crp","segregacao"):return
    if i["resource"] not in ("dados_cadastrais","ente_federativo","documento_administrativo","declaracao_previdenciaria"):return
    if i["action"] not in ("identificar","consultar","verificar","pesquisar"):return
    if CAPABILITY_GRAPH.get((i["action"],i["resource"]))!="C":return
    if not i.get("is_follow_up") and not i.get("filter_entity"):return
    proposto=normal((i.get("filter_entity") or "").split("/")[0])
    if proposto and proposto not in (normal(cidade),normal(ref["ente"])):return
    if normal(cidade)==normal(ref["ente"]) and not uf:return
    if any(i.get(k) for k in ("filter_law","filter_article")):return
    if anterior=="cnpj" and i["resource"] not in ("dados_cadastrais","ente_federativo"):return
    topico={"cnpj":"CNPJ do ente","regime":"regime previdenciário","historico":"histórico do regime",
            "crp":"CRP","segregacao":"segregação de massa"}[anterior]
    i.update(filter_entity=cidade,filter_uf=uf or None,filter_cnpj=None,filter_regime=None,
             filter_topic=topico,is_follow_up=True,filter_period=ref.get("periodo"),
             filter_sources=ref.get("fontes") or i.get("filter_sources"))
    # A coleta de UF é responsabilidade da ferramenta oficial. Ela também detecta homônimos.
    return dict(plano,intents=[i],pendencia="nenhuma"),dict(tema=anterior,origem="novo_ente",
        recurso=i["resource"],periodo=i.get("filter_period"),fontes=i.get("filter_sources"),
        candidato=cidade,turno_origem=ref["turno"],**(dict(ente=cidade,uf=uf) if uf else {}))

def consulta_normativa(state,itens,q,ls):
    """Uma retomada jurídica reaproveita o assunto visível, sem permissão de consultar cadastro."""
    from .autonomia_35 import local,pedido,VET,restrito
    from .contexto_35 import valido,anterior
    if not itens or ls or restrito(q,itens) or len(itens)>6:return
    if any(i["resource"] not in ("legislacao","dispositivo_legal")
           or i["action"] not in ("consultar","verificar","pesquisar","comparar","interpretar","analisar")
           or i.get("filter_sources") or CAPABILITY_GRAPH.get((i["action"],i["resource"])) not in ("N","N+T")
           for i in itens):return
    if not (any(i.get("is_follow_up") for i in itens) or re.search(r"\b(?:dessas?|essas?|desses?|esses?)\b",normal(q.text))):return
    ref=anterior(state["messages"],q)
    if ref.get("multiplo") or not ref.get("ente"):return
    nomes=set()
    for i in itens:
        nome,uf=local(i)
        if nome and normal(nome)!=normal(ref["ente"]) or uf and uf!=ref["uf"]:return
        nomes.add((nome or ref["ente"],uf or ref["uf"]))
    if len(nomes)!=1:return
    nome,uf=nomes.pop()
    if not valido(nome,uf):return
    temas=[]
    for i in itens:
        for k in ("filter_topic","filter_law","filter_article","filter_period","filter_plan","filter_group"):
            t=i.get(k)
            if t and len(t)<200 and t not in temas:temas.append(t)
    if not temas:return
    return pedido(VET,dict(pergunta=q.text+"\nEscopo da consulta · "+" · ".join(temas)[:600],
                           ente_da_norma=nome+"/"+uf),"retomada normativa autorizada")
