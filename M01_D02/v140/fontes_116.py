"""Navegação institucional limitada. Os links encontrados são candidatos, nunca comprovação."""
import re
from urllib.parse import urljoin,urlsplit
from .governanca import normal

def atalhos_cargo(html,origem,dominio):
    base=urlsplit(origem)
    if base.scheme!="https" or base.hostname not in (dominio,"www."+dominio):return []
    destinos=[]
    for a in html.select("a[href]"):
        rotulo=normal(a.get_text(" ",strip=True) or a.get("aria-label","") or a.get("title",""))
        if not re.fullmatch(r"(?:gabinete d[oa] |conheca [oa] |[oa] )?prefeit[oa](?: municipal)?",rotulo):continue
        try:
            href=urljoin(origem,a["href"]).split("#")[0]
            d=urlsplit(href)
            if (d.scheme!="https" or d.netloc.lower()!=base.hostname or d.query or
                href.rstrip("/")==origem.split("#")[0].rstrip("/") or not re.fullmatch(r"/[a-zA-Z0-9_./-]{1,160}",d.path)
                or re.search(r"vice|noticia|arquivo|galeria|eleic|anterior|\.pdf|download|\.\.",d.path,re.I)):continue
        except ValueError:continue
        if href not in destinos:destinos.append(href)
        if len(destinos)==2:break
    return destinos

def pares_cargo(html):
    for bloco in html.select(".card, .cartao, .pessoa"):
        campos=list(bloco.stripped_strings)
        if len(campos)==2:
            for cargo,nome in [campos,campos[::-1]]:
                if re.fullmatch("prefeit[oa]( municipal)?",normal(cargo.strip(": "))):
                    yield cargo,nome
