"""O voto continua na trilha. Uma contradição explícita não cria maioria ou oposição."""
import re
from .governanca import normal

def incoerente(caso,j):
    p=normal((caso.get("ancora_37") or {}).get("proposicao") or "")
    m=normal(j.get("motivo") or "")
    if not (re.search(r"\b(?:percentua(?:l|is)|aliquotas?|valores?)\b",p) and
            re.search(r"\b(?:sao|e) suficiente[s]? para (?:comprovar|demonstrar|provar)|\bbasta[m]? para",p)):return False
    if re.search(r"\b(?:nao|insuficiente|exceto|salvo|porem|contudo|mas)\b",p) or re.search(
            r"\b(?:porem|contudo|mas|embora|salvo|exceto|entretanto|apesar)\b",m):return False
    sujeitos=r"\b(?:percentua(?:l|is)|aliquotas?|valores?)\b(?: declarad[oa]s?)?[, ]*(?:(?:isolad[oa]s?|isoladamente|por si sos?|sozinhos?)[, ]*)?"
    nega=re.search(sujeitos+r"(?:nao (?:demonstr|comprov|prov|bast|sao suficient)|sao insuficient)",m)
    afirma=re.search(sujeitos+r"(?:bastam para|sao suficientes para|comprovam o cumprimento|demonstram o cumprimento)",m)
    return bool((nega and not afirma and j.get("posicao")=="sustenta") or
                (afirma and not nega and j.get("posicao")=="contesta"))

def preservar(caso,texto,fontes):
    """Nunca copiar a conclusão provisória sob ressalva. Só linhas de origem conferida."""
    from .conciliacao_131 import prova_cadastral,extrair_taxas,PLANOS,referencia_api
    linhas=[]
    entidades=set()
    for recurso in ("DRAA_PLANO_CUSTEIO","DRAA_BASE_CALCULO_ENTE"):
        f=prova_cadastral(caso,recurso)
        if not f:continue
        from .ligacao_41 import contrato
        d=contrato(f["texto"],f["origem"])
        if (not d or d["ente"]!=caso["ente"] or d["ano"] not in caso["pergunta"]
            or not referencia_api(f["origem"],recurso,d["cnpj"],d["ano"])):continue
        entidades.add((d["ente"],d["cnpj"],d["ano"]))
        corpo=f["texto"]
        if recurso=="DRAA_PLANO_CUSTEIO":
            if not caso.get("comparacao_taxa") or not extrair_taxas(corpo,PLANOS):continue
            pares=re.findall(r"(?ms)^Plano (Financeiro|Previdenciário)\n(?:(?!^Plano |^Base de).)*?^\s*Componente — Taxa de Administração: ([\d.,]+%)",corpo)
            if len(pares)!=2 or {p for p,_ in pares}!=set(PLANOS):continue
            linhas.extend(f"Plano {p} · Taxa de Administração declarada · {v}" for p,v in pares)
            if all(p+" · "+v in caso["comparacao_taxa"] for p,v in pares):
                linhas.append(caso["comparacao_taxa"])
        else:
            if not linhas:continue
            pares=re.findall(r"(?m)^  (Plano (?:Financeiro|Previdenciário): .+)$",corpo.partition("Base de cálculo do ente declarada")[2])
            if len(pares)!=2:continue
            linhas.extend(["Base do ente declarada no DRAA",*pares,"A base efetivamente utilizada para a taxa ainda exige comprovação."])
        fontes=[*fontes,f["origem"]]
    if len(entidades)!=1 or not linhas:return texto,fontes
    ente,_,ano=entidades.pop()
    return "\n".join([f"{ente} · DRAA {ano}",*linhas,"A igualdade numérica isolada não certifica cumprimento, período aplicável ou vigência.",texto]),list(dict.fromkeys(fontes))

def resumir(caso,obj):
    from .conciliacao_131 import prova_cadastral
    from .ligacao_41 import contrato
    from .dominio_41 import RECURSO
    from .padroes_41 import executar
    if "patronal" not in normal(caso["pergunta"]) or len(obj.limitacoes)<3:return obj
    f=prova_cadastral(caso,RECURSO)
    if not f or f["origem"] not in obj.fontes:return obj
    d=contrato(f["texto"],f["origem"])
    if d.get("ente")!=caso.get("ente"):return obj
    alvo=executar(d)["alvo"]
    if not alvo:return obj
    faltas=[s for s in obj.limitacoes if normal(s).startswith("falta o texto do art") and
        re.search(r"\bart\.\s*"+re.escape(alvo["artigo"])+r"(?!\d)",s,re.I) and
        alvo["norma"].split()[-1] in s and "aliquota legal" in normal(s)]
    if not faltas:return obj
    manter=[s for s in obj.limitacoes if s not in faltas and normal(s) not in {
        "dispositivo aplicavel pendente de confirmacao.","pendente de confirmacao · legislacao correspondente: nao localizada.",
        "divergencia pendente de verificacao. falta comprovar a aliquota legal aplicavel ao exercicio."}]
    nota=f'Cadastro · {alvo["norma"]}, art. {alvo["artigo"]}. Falta confirmar o texto e a alíquota legal aplicável para avaliar a divergência.'
    return obj.model_copy(update={"limitacoes":[nota,*manter]})
