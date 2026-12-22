"""Distingue a cobertura de um extrato oficial da confirmação na data da consulta."""
import re
from datetime import date,datetime
from .bases_cadastrais import chave, conferir_recorte
from .saida_estruturada import RespostaPrevidenciaria
from .continuidade_cadprev import falha_temporaria

def valor_regime(fato):
    """Só remover a referência textual se coincidir com a data estruturada do mesmo fato."""
    if chave(fato["assunto"]) not in ("regime","regime previdenciario"):
        return fato["valor"]
    m=re.fullmatch(r"(rpps|rgps|rpps em extincao) no cadastro de (\d{2}/\d{2}/\d{4})\.?",chave(fato["valor"]))
    if not m:
        m=re.fullmatch(r"(rpps|rgps|rpps em extincao) desde (\d{2}/\d{2}/\d{4}), sem data final cadastrada\.?",chave(fato["valor"]))
        if m and chave(fato["valor"]).strip(".") not in chave(fato.get("trecho","")):m=None
    if m:
        try:
            if datetime.strptime(m[2],"%d/%m/%Y").date().isoformat()==fato["referencia"]:
                return m[1]
        except ValueError:
            pass
    return fato["valor"]

def codigo(texto):
    if not falha_temporaria(texto):
        return ""
    m=re.search(r"HTTP(?: Error)?[ :]+(408|50[0234])\b",texto,re.I)
    if m:return "HTTP "+m[1]
    return "tempo limite" if re.search("prazo|timeout|timed out",texto,re.I) else "conexão interrompida"

def aviso_tecnico(texto):
    """Uma descrição de erro isolada pode ser resumida. Preservar notas de teor misto."""
    return bool(re.fullmatch(
        r"api cadprev\s*:?\s*(?:http(?: error)?[ :]+(?:408|50[0234])"
        r"(?:: (?:internal server error|bad gateway|gateway timeout|service unavailable|request timeout))?"
        r"|prazoweb77|timeouterror|timed out|connectionreseterror|connectionrefusederror)"
        r"(?:, (?:http (?:408|50[0234])|prazoweb77|timeouterror))*\.?",chave(texto)))

def diagnosticos(leituras):
    itens=[]
    for m in leituras:
        if m.name!="consulta_api_cadprev" or not isinstance(m.artifact,dict):continue
        a=m.artifact
        try:
            r=RespostaPrevidenciaria.model_validate_json(m.text)
        except ValueError:
            continue
        eventos=[t.get("resultado","") for t in a.get("tentativas_regime",[]) if isinstance(t,dict)]
        eventos.extend([a.get("diagnostico_95",""),*r.limitacoes])
        motivos=list(dict.fromkeys("pausa temporária" if e.startswith("Pausa temporária") else codigo(e)
                                   for e in eventos if isinstance(e,str) and (e.startswith("Pausa temporária") or codigo(e))))
        if motivos:
            itens.append({"chamada":m.tool_call_id,"recurso":a.get("recurso_csv_95") or a.get("tipo_consulta"),
                          "ocorrencias":motivos,"data_base":a.get("base_csv_95")})
    return itens

def extratos(leituras, obj):
    """Exigir todos os trechos e a fonte correspondente na resposta antes de atribuir cobertura."""
    validados=[]
    for m in leituras:
        if m.name!="consulta_api_cadprev":continue
        d=m.artifact if isinstance(m.artifact,dict) else {}
        recurso=d.get("recurso_csv_95")
        if m.status!="success" or recurso not in ("regime","historico","crp"):return []
        try:
            r=RespostaPrevidenciaria.model_validate_json(m.text)
            if (not conferir_recorte(m,recurso,r) or d["fonte_csv_95"] not in obj.fontes
                    or r.resposta not in obj.resposta):return []
            validados.append((recurso,d["ente"],d["base_csv_95"],r))
        except (ValueError,KeyError,TypeError):
            return []
    return validados

def cobertura(pergunta,obj,leituras,controle):
    """Só uma resposta exata ao pedido cadastral simples pode ser completa na data-base."""
    if not obj or controle["erros"]:return None
    itens=extratos(leituras,obj)
    if not itens:return None
    datas=sorted(set(x[2] for x in itens))
    info={"bases":datas,"completa":False}
    p=chave(pergunta.text).strip(" .?!")
    if (len(datas)!=1 or len({x[0] for x in itens})!=1 or
            len({x[1]["cnpj"] for x in itens})!=len(itens) or
            any(m.name not in ("identificar_municipio","consulta_api_cadprev") for m in leituras)
            or obj.resposta!="\n\n".join(x[3].resposta for x in itens)):
        return info
    # Uma pergunta de atualidade ou de fundamentação mantém a pendência para a fonte apropriada.
    if re.search(r"\b(?:agora mesmo|atual\w*|hoje|vigent\w*|vigencia|validade|valido|lei|norma\w*|"
                 r"legislacao|fundamento|juridic\w*|comprove|desde|ate|entre|compar\w*|api|draa|"
                 r"exercicio|revog\w*|confirme|somente|exclusivamente|[12]\d{3})\b|[;:\n?]",p):
        return info
    if itens[0][0]=="crp" or not re.search(r"\b(?:regime|historico)\b",p):return info
    if itens[0][0]=="regime" and "historico" in p:return info
    if any(v!="Há itens sem confirmação nas leituras do turno." for v in controle["pendencias"]):return info
    # Uma conjunção com outro município precisa de prova para cada parte do pedido.
    pedido=re.fullmatch(r"(?:agora[, ]+)?(?:(?:me )?(?:traga|mostre|apresente|informe) |qual (?:e )?|e )?"
                        r"(?:o )?(historico(?: (?:do|de) regime(?: previdenciario)?)?|regime(?: previdenciario)?)"
                        r"(?: (.+))?",p)
    if not pedido or pedido[1].split()[0]!=itens[0][0]:return info
    alvos={chave(x[1]["municipio"]+"/"+x[1]["uf"]) for x in itens}
    if pedido[2]:
        faltam=set(alvos)
        for parte in re.split(r" e |, *",pedido[2]):
            nome=re.sub(r"^(?:(?:do|de|da|em) )?(?:municipio de )?","",parte)
            candidatos={a for a in faltam if nome in (a,a.rsplit("/",1)[0])
                        or (a.endswith("/df") and nome in ("df","distrito federal"))}
            if len(candidatos)!=1:return info
            faltam-=candidatos
        if faltam:return info
    elif len(itens)!=1:return info
    for k in ("historico_95","regime_atual_95"):
        solicitados=pergunta.additional_kwargs.get(k)
        if solicitados and {chave(x["municipio"]+"/"+x["uf"]) for x in solicitados}!=alvos:return info
    # A intenção, a identidade e o conteúdo integral já foram conferidos.
    # Uma ressalva jurídica contextual não invalida um pedido estritamente cadastral.
    from .recorte import natureza,Pendencia
    if any(natureza(l,aviso_tecnico)==Pendencia.MATERIAL for l in obj.limitacoes if l.strip()):return info
    info["completa"]=True
    return info

def mensagem(obj, info, detalhes):
    """O código técnico fica na auditoria. Manter os avisos de inconsistência e de vigência."""
    if not obj:return obj
    limites=[]
    for item in obj.limitacoes:
        if aviso_tecnico(item):
            if not info:limites.append("O serviço do CADPREV não respondeu. A consulta ficou sem confirmação.")
            continue
        if info and item=="A API não confirmou a situação na data da consulta. O CSV documenta apenas a data-base indicada.":
            continue
        limites.append(item)
    if info:
        datas=" e ".join(date.fromisoformat(d).strftime("%d/%m/%Y") for d in info["bases"])
        inicio=("Após falhas recentes, foi usado o CSV oficial do CADPREV" if any(
            "pausa temporária" in d["ocorrencias"] for d in detalhes) else
            "A API do CADPREV não confirmou os dados. Foi usado o CSV oficial")
        limites.insert(0,f"{inicio} de {datas}. Alterações posteriores ainda precisam de confirmação.")
    return obj.model_copy(update={"limitacoes":list(dict.fromkeys(limites))})

