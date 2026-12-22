"""Vínculo entre o que se pede, o que se confirma e o que se publica."""
import re
from .governanca import normal
from .saida_estruturada import RespostaPrevidenciaria
from .criterios_127 import classe_csv,numeros

def reconciliar(obj,atual):
    """Uma negativa só perde efeito perante o mesmo extrato integral e sua fonte única."""
    if not atual or not obj.limitacoes:return obj,""
    from .sintese_126 import extrato_cadastral
    msg=extrato_cadastral(atual)
    if not msg:return obj,""
    prova=RespostaPrevidenciaria.model_validate_json(msg.text)
    if (prova.resposta.strip()!=obj.resposta.strip() or set(prova.fontes)!=set(obj.fontes)
        or len(prova.fontes)!=1 or classe_csv(prova.fontes[0])!="custeio"):return obj,""
    confirmados=set(re.findall(r"(?m)^plano (financeiro|previdenciario) · \d+(?:[.,]\d+)?%$","\n".join(normal(l) for l in prova.resposta.splitlines())))
    manter=[]
    for l in obj.limitacoes:
        m=re.fullmatch(r"plano (financeiro|previdenciario): falta passagem cadastral com a taxa de administracao declarada\.?",normal(l.strip()))
        if not m or m[1] not in confirmados or l in prova.limitacoes:manter.append(l)
    if manter==obj.limitacoes:return obj,""
    return obj.model_copy(update={"limitacoes":manter}),"Negativa de passagem superada pelo quadro de custeio e pelo texto do mesmo plano e envio."

def perde_obrigacoes(obj,nova):
    a,b=normal(obj.resposta),normal(nova.resposta)
    if numeros(a)-numeros(b):return True
    marcadores=(r"nao (?:comprov|bast|demonstr|permit)\w*",r"exercicio (?:financeiro )?anterior",
                r"base (?:de calculo|efetivamente)",r"proporcional\w*",r"vigencia",r"pensoes",r"proventos")
    if any(re.search(p,a) and not re.search(p,b) for p in marcadores):return True
    return any(" ".join(t.split()) not in " ".join(b.split()) for t in re.findall(r"«([^»]+)»",a))

def agrupar(limites,par,passagem):
    """Agrupar avisos do mesmo recorte sem apagar particularidades de outras fontes ou planos."""
    if not par:return limites
    artigo=re.search(r"(?i)\bart(?:igo|\.)\s*(\d+)\b",passagem)
    if not artigo:return limites
    ano,anterior=par
    temas={"vigencia":[],"base":[]}
    for item in limites:
        s=normal(item)
        if re.search(r"[%/]|\b(?:exceto|salvo|porem|mas|diverg\w*|incompativel|lei|inciso|revog\w*|plano (?:financeiro|previdenciario))\b",s):continue
        if not re.match(r"^(?:falta prova |confirmar |obter os valores )",s):continue
        if "vigencia" in s and re.search(r"\bart\.?\s*"+artigo[1]+r"\b",s) and str(ano) in s and numeros(s)<={str(ano),artigo[1]}:
            if "alterac" in s:temas["vigencia"].append(item)
        elif (re.search(r"\bbase (?:de calculo )?efetivamente (?:usada|aplicada|utilizada)",s)
              and "exercicio financeiro anterior" in s and not numeros(s)):
            temas["base"].append(item)
    # Os qualificadores permanecem literais. Só se remove a introdução repetida.
    saida=[]
    for item in limites:
        grupo=next((l for l in temas.values() if item in l and len(l)>1),None)
        if not grupo:saida.append(item)
        elif grupo[0]==item:
            texto=item.rstrip(".")+"."
            for outra in grupo[1:]:
                parte=re.sub(r"^Falta prova da base de cálculo efetivamente (?:usada|aplicada|utilizada) e (?:de |dos )?", "",outra)
                if parte!=outra:parte="Falta comprovar também "+parte
                texto+=" "+parte
            saida.append(texto)
    return saida
