"""Aula 8, item 5. Contrato de pesquisa de ato declarado. Só biblioteca padrão."""
from datetime import datetime
import re
from urllib.parse import urlparse,parse_qs

RECURSO="DRAA_BASE_CALCULO_ENTE"

def receber(s):
    d=s.get("entrada")
    return {"rota":["receber"],"dados":d if isinstance(d,dict) else {},"erro":""}

def validar(s):
    d=s["dados"]
    erro=""
    for k,exp in (("ente",r"[A-Za-zÀ-ÿ' .-]{2,85}/[A-Z]{2}"),("cnpj",r"\d{14}"),
                  ("ano",r"(?:19|20)\d{2}"),("origem",r"API CADPREV — https://[^\s]+"),("extrato",r"[\s\S]{1,60000}")):
        if not isinstance(d.get(k),str) or not re.fullmatch(exp,d[k]):
            erro=f"Campo ausente ou inválido · {k}"
            break
    if not erro:
        try:
            u=urlparse(d["origem"].split(" — ")[1])
            q=parse_qs(u.query,keep_blank_values=True)
            ok=(u.netloc=="apicadprev.trabalho.gov.br" and u.path=="/"+RECURSO
                and q.get("nr_cnpj_entidade")==[d["cnpj"]] and q.get("dt_exercicio")==[d["ano"]]
                and u.scheme=="https" and not u.fragment
                and any(d["extrato"].startswith(f'{d["ente"]} · CNPJ {d["cnpj"]}\nExercício consultado: {d["ano"]}. Categoria: {cat}.\n') for cat in ("Ente","Todas"))
                and d["extrato"].count("Exercício consultado:")==1
                and d["extrato"].count(" · CNPJ ")==1)
        except ValueError:ok=False
        if not ok:erro="Origem, ente ou exercício incompatível"
    return {"rota":[*s["rota"],"validar"],"erro":erro}

def extrair(s):
    t=s["dados"]["extrato"]
    linhas=t.partition("Base de cálculo do ente declarada no DRAA (API CADPREV):\n")[2].splitlines()
    refs=[]
    if (t.count("Base de cálculo do ente declarada no DRAA (API CADPREV):")!=1
        or sum(x.strip().startswith("Plano ") for x in linhas)!=2):
        return {"rota":[*s["rota"],"extrair"],"refs":[],"erro":"Seções de planos ambíguas"}
    for linha in linhas:
        if not linha.strip().startswith("Plano "):break
        m=re.fullmatch(r"\s*Plano (Financeiro|Previdenciário): .+? Norma declarada: (Lei Complementar|Lei Ordinária|Lei), nº (\d{1,7}), data (\d{2}/\d{2}/\d{4}), dispositivo: (?:artigo|art\.?)\s*(\d{1,5}(?:-[a-z])?)[º°]?\.?",linha,re.I)
        if not m:refs=[];break
        plano,tipo,num,data,art=m.groups()
        try:dia=datetime.strptime(data,"%d/%m/%Y").date()
        except ValueError:refs=[];break
        if dia.year>int(s["dados"]["ano"]) or not int(num) or art=="0":refs=[];break
        refs.append((plano.casefold(),tipo.title(),num,dia.isoformat(),art.upper()))
    return {"rota":[*s["rota"],"extrair"],"refs":refs,"erro":"" if refs else "Sem referência completa"}

def planos_do_cabecalho(texto):
    """Aceitar somente duas seções distintas ou um único par explicitamente nomeado."""
    base=texto.split("\nBase de cálculo do ente declarada")[0]
    cab=re.findall(r"(?m)^Plano ([^\n]+)$",base)
    nomes=[p for linha in cab for p in linha.strip().split(" e ")]
    if any(p not in ("Financeiro","Previdenciário") for p in nomes) or len(nomes)!=len(set(nomes)):return []
    return nomes

def conciliar(s):
    refs=s["refs"]
    planos=[r[0] for r in refs]
    cab=planos_do_cabecalho(s["dados"]["extrato"])
    if len(cab)!=2:return {"rota":[*s["rota"],"conciliar"],"erro":"Planos incompletos ou atos divergentes"}
    ok=(len(set(planos))==len(planos) and sorted(planos)==sorted(p.casefold() for p in cab)
        and len({r[1:] for r in refs})==1)
    return {"rota":[*s["rota"],"conciliar"],"erro":"" if ok else "Planos incompletos ou atos divergentes"}

def preparar(s):
    _,tipo,num,data,art=s["refs"][0]
    return {"rota":[*s["rota"],"preparar"],"alvo":{"ente":s["dados"]["ente"],
        "norma":f"{tipo} {num}/{data[:4]}","artigo":art,"data":data}}

def emitir(s):
    return {"rota":[*s["rota"],"emitir"],"saida":{"decisao":"direcionar","alvo":s["alvo"],
        "motivo":"Referência do cadastro. Texto, alíquota e vigência exigem prova própria."}}

def recusar(s):
    return {"rota":[*s["rota"],"recusar"],"saida":{"decisao":"manter busca aberta","alvo":None,"motivo":s["erro"]}}
