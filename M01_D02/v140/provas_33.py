"""Recortes verificáveis da leitura atual. Sem gabarito ou dependência de um ente fixo."""
import re,unicodedata
from .privacidade import mascarar
from .fontes_110 import artigos

def chave(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c)).lower().split())

def recortar_base(plano,leituras,pedidos):
    """Somente transcrição de uma base explícita e inequívoca já identificada na consulta."""
    q=chave(plano.get("original_32",""))
    if not (plano.get("retomou_32") and len(pedidos)==1 and not plano.get("atual") and not plano.get("pedir_web")
            and "base de calculo" in q and re.search(r"\b(?:apenas|somente) (?:o )?trecho\b",q)):return None
    if re.search(r"\b(?:outro|outra|exceto|vigente|compare|alteracao|explique|revogad\w*)\b",q):return None
    n=str(pedidos[0][1]).casefold()
    pares=set()
    for d in leituras.values():
        if not d.get("artigo_validado_110") or d.get("ferramenta")!="consulta_vetorial":continue
        for num,art in artigos(d["trecho"]):
            if num!=n or re.search(r"revogad|redacao anterior|sem efeito",chave(art)):continue
            # Delimitar a expressão que depende diretamente do percentual. Não deduzir valores.
            achados=re.findall(r"(?i)\d+(?:[.,]\d+)?\s*%\s+((?:d[ao]s?|sobre (?:o|a|os|as))\s+[^.;\n*%]{24,420}?)(?=,\s+(?:sendo|ficando|observad|devendo)|[.;])",art)
            if len(achados)!=1 or "%" in art[art.index(achados[0])+len(achados[0]):]:return None
            literal=achados[0].strip()
            if literal and literal in art and not re.search(r"\b(?:art\.|https?|www\.)",literal,re.I):
                pares.add((literal,d["fonte"]))
    if len(pares)==1:return next(iter(pares))
    return None

def limpar_limite(obj):
    """Excluir somente o cabeçalho vazio do artigo seguinte dentro da citação."""
    def recorte(m):
        novo=re.sub(r"(?i)(?<=[.!?])[\s*#]+Art(?:igo|\.)\s+\d+(?:º|°)?(?:-[a-z])?[.:]?[\s*#]*$","",m[2])
        return m[1]+novo+m[3]
    texto=re.sub(r'([«“"])([^»”"]{24,6000})([»”"])',recorte,obj.resposta)
    return obj.model_copy(update={"resposta":texto}) if texto!=obj.resposta else obj

def prova_da_fonte(m,final):
    """Usar somente leituras autorizadas do turno e documentos associados à fonte da entrega."""
    d=m.artifact if isinstance(m.artifact,dict) else {}
    if m.status!="success" or d.get("retida_28") or d.get("sem_evidencia"):return ""
    fontes=final.get("fontes") or []
    if m.name=="consulta_vetorial":
        for nome,url in (d.get("fontes") or {}).items():
            if not url or not any(f in (nome,nome+" — "+url) for f in fontes):continue
            _,ok,corpo=m.text.partition(nome+"\nDocumento de origem: "+url+"\nNorma: ")
            if not ok:continue
            corpo=corpo.partition("\n")[2]
            for outra in d["fontes"]:
                corpo=corpo.partition("\n\n"+outra+"\nDocumento de origem: ")[0]
            trechos=re.findall(r'[«“"]([^»”"]{24,})[»”"]',final.get("resposta",""))
            blocos=list(artigos(corpo))
            for _,art in blocos:
                if any(chave(c) in chave(art) for c in trechos):
                    pos=next((art.find(c) for c in trechos if c in art),0)
                    ini=max(0,pos-260)
                    return mascarar(art[ini:ini+1600])
            if len(blocos)==1:return mascarar(blocos[0][1][:1600])
    return ""

