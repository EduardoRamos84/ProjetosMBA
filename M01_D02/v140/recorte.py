"""Vínculo das provas, natureza das ressalvas e revalidação de ficha já lida."""
from datetime import date
from enum import Enum
from time import time
import re
from .bases_cadastrais import chave
from .saida_estruturada import RespostaPrevidenciaria

class Pendencia(str, Enum):
    DATA = "atualidade"
    NORMA = "fundamentacao_legal"
    FALHA = "falha_transitoria"
    MATERIAL = "lacuna_material"

def natureza(texto, tecnica):
    """Classificação conservadora. Ressalvas desconhecidas impedem a promoção."""
    n=chave(texto)
    if tecnica(texto):
        return Pendencia.FALHA
    ressalva=re.fullmatch(r"(?:nao ha prova de que o regime permanecia vigente|nao ha confirmacao do regime) em (\d{2}/\d{2}/\d{4})\.?",n)
    if ressalva:
        from datetime import datetime
        try:
            datetime.strptime(ressalva[1],"%d/%m/%Y")
        except ValueError:
            return Pendencia.MATERIAL
        return Pendencia.DATA
    if n=="a api nao confirmou a situacao na data da consulta. o csv documenta apenas a data-base indicada.":
        return Pendencia.DATA
    if re.search(r"diverg|conflit|mais de um valor|incompat|duplic|pendente|incomplet|ausente|truncad|incorret|"
                 r"outr[oa] (?:ente|municipio)|identifica|cnpj|sem (?:dados|registros)|inconsisten|parcial",n):
        return Pendencia.MATERIAL
    # A fonte pode provar o registro sem provar o fundamento legal.
    if re.fullmatch(r"(?:os atos sao referencias do cadastro. a associacao ao periodo nao comprova criacao ou vigencia juridica"
                    r"|nao ha, nas fontes enviadas, prova da vigencia juridica do regime em outra data)\.?",n):
        return Pendencia.NORMA
    trechos=[s.strip() for s in re.split(r"[.;:]",n) if s.strip()]
    juridica=lambda s: re.search(r"\b(norma\w*|legal|legais|leis?|juridic\w*|legislacao)\b",s)
    negativa=lambda s: re.search(r"\b(sem|falta\w*|nao|necessari\w*|requer\w*|exige\w*|depende\w*)\b",s)
    if (any(juridica(s) and negativa(s) for s in trechos)
        and all((juridica(s) and negativa(s) and not re.search(r"\b(?:mas|porem|tambem|nem|erro|duvida|periodos?|uf)\b",s))
                or re.fullmatch(r"(?:o )?(?:dado|registro|regime|resultado)(?: disponivel| informado)? e (?:apenas )?cadastral",s)
                for s in trechos)):
        return Pendencia.NORMA
    return Pendencia.MATERIAL

def vinculo(m):
    d=m.artifact if isinstance(m.artifact,dict) else {}
    e=d.get("ente") or {}
    return dict(leitura=m.tool_call_id,cnpj=re.sub(r"\D","",str(e.get("cnpj",""))) if isinstance(e,dict) else "",
                recurso=d.get("recurso_csv_95"),data_base=d.get("base_csv_95"))

def permite_anterior(m,agora,pedido):
    """O título comum do CSV nacional não é uma chave de retomada."""
    d=m.artifact if isinstance(m.artifact,dict) else {}
    if d.get("recurso_csv_95"):
        if any(vinculo(t)["recurso"] for t in agora):
            return False
        # Só uma referência estruturada, originada do grafo, pode recuperar um extrato antigo.
        v=vinculo(m)
        return (len(v["cnpj"])==14 and bool(v["data_base"])
                and v in pedido.additional_kwargs.get("provas_retomadas_95",[]))
    return True

def forcar(mensagens):
    pergunta=next((str(m.text) for m in reversed(mensagens) if m.type=="human"),"")
    return bool(re.search(r"\b(?:atualiz\w*|novamente|nova (?:busca|leitura|consulta)|confirme|verifi\w*|"
                          r"reconsul\w*|refaca|agora|hoje|atual\w*|recent\w*|vigent\w*|confirma\w*|sem cache|20\d{2}|19\d{2}|dair|dipr|cadprev|exclusivamente)\b",chave(pergunta)))

def ficha_recente(mensagens,local,agora=None):
    """Somente do turno anterior desta conversa. Uma reutilização não renova o relógio."""
    if not isinstance(local,dict) or not local.get("uf") or not local.get("municipio") or forcar(mensagens) or not re.fullmatch(r"\d{14}",str(local.get("cnpj",""))):return
    from .controle_turno import conferir_prefeito
    indices=[i for i,x in enumerate(mensagens) if x.type=="human"]
    if len(indices)<2:return
    ant=mensagens[indices[-2]:indices[-1]]
    if ant[-1].type!="ai":return
    try: saida=RespostaPrevidenciaria.model_validate_json(ant[-1].text)
    except ValueError:return
    # Uma ressalva temporal não invalida o documento com sua data original.
    def temporal(linha):
        t=chave(linha)
        if re.search(r"diverg|conflit|contrad|incompativ|desatualiz|afastad|exoner|incorret|outro ente|sem fonte|sem evidencia",t):
            return False
        return bool(re.fullmatch(
            r"(?:nao ha (?:prova|confirmacao) (?:de|do) exercicio(?: dos? cargos?)? na data da consulta)"
            r"(?: \(\d{4}-\d{2}-\d{2}\))?(?:; as fontes registram os nomes em [\d/]+ e na edicao de [\d/]+, respectivamente)?\.?",t))
    if any(not temporal(l) for l in saida.limitacoes):return
    ident=("municipio","uf","cnpj")
    fichas=[]
    for m in ant:
        if m.type!="tool" or m.name!="consultar_fonte_oficial_web":continue
        a=m.artifact if isinstance(m.artifact,dict) else {}
        ente=a.get("ente") or {}
        if not isinstance(ente,dict):return
        if a.get("retida_28"):return
        if any(ente.get(k)!=local.get(k) for k in ident):continue
        f=a.get("titular_municipal")
        if m.status!="success" or not isinstance(f,dict) or f.get("cargo","prefeito")!="prefeito":return
        if not isinstance(f.get("nome"),str):return
        fichas.append(f["nome"])
    if len(set(fichas))!=1:return
    instante=time() if agora is None else agora
    for m in reversed(ant):
        if m.type!="tool" or m.name!="consultar_fonte_oficial_web" or m.status!="success":continue
        a=m.artifact if isinstance(m.artifact,dict) else {}
        f=a.get("titular_municipal") or {}
        if not isinstance(f,dict) or not isinstance(a.get("ente"),dict):continue
        if any(a["ente"].get(k)!=local.get(k) for k in ("municipio","uf","cnpj")):continue
        if not isinstance(a.get("instante_ficha_95"),(int,float)) or not 0<=instante-a["instante_ficha_95"]<=600:return
        if f.get("consulta")!=hoje_brasilia_125().isoformat() or not f.get("nome") or a.get("reuso_95"):return
        rotulo=local["municipio"]+"/"+local["uf"]
        if not any(chave(f["nome"]) in chave(l) and chave(rotulo) in chave(l) for l in saida.resposta.splitlines()):return
        fontes={forma for x in a.get("fontes",[]) for forma in (x,rotulo+" · "+x)}
        if not fontes.intersection(saida.fontes):return
        try: ficha=RespostaPrevidenciaria.model_validate_json(m.text)
        except ValueError:return
        if not ficha.fontes or set(ficha.fontes)!=set(a["fontes"]):return
        if not any(chave(rotulo) in chave(l) for l in ficha.resposta.splitlines()):
            if not a.get("confirmado") or f.get("nome") not in ficha.resposta:return
            ficha=ficha.model_copy(update={"resposta":rotulo+" · "+ficha.resposta})
        ressalvas=[l.split(";",1)[0].replace("dos cargos","do cargo").rstrip(".")+"." for l in saida.limitacoes]
        ficha=ficha.model_copy(update={"limitacoes":list(dict.fromkeys(ficha.limitacoes+ressalvas))})
        prova=m.model_copy(update={"content":ficha.model_dump_json()})
        if not conferir_prefeito((local["municipio"],local["uf"]),[prova]).fontes:return
        return ficha.model_dump_json(),{**a,"reuso_95":m.tool_call_id,"origem_turno_110":len(indices)-1,"eventos_web":["Ficha oficial conferida no turno anterior."],"tempo_total_web_s":0.0}

def exibir_titulares(texto):
    """Ajustar só o rótulo visual, preservando o nome da prova na auditoria."""
    def nome(m):
        n=m[2]
        if n.isupper():
            n=" ".join(p.lower() if p in ("DA","DE","DO","DAS","DOS","E") else p.title() for p in n.split())
        return m[1]+"Prefeito(a) · "+n+" · Prefeitura de "
    # A contagem de referências é apenas visual. Manter íntegro o extrato validado.
    def resumir(m):
        n=m[2].count("  • ")
        return m[1]+(f" Referências exibidas por período, sem repetir o mesmo ato e data no período · {n}." if n else "")+m[2]
    texto=re.sub(r"(Registros encontrados: \d+\. Períodos cadastrados: \d+\.)(.*?)(?=\nData da consulta:)",resumir,texto,flags=re.S)
    return re.sub(r"(?m)^([^\n·]{2,90}/[A-Z]{2} · )([^·\n]{3,100}) · Prefeitura de ",nome,texto)


from .ajustes_125 import hoje as hoje_brasilia_125
