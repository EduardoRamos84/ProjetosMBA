"""Bloco 40. Propostas de leitura validadas e referências documentais do próprio turno."""
import re
from . import conciliacao_131 as cc
from . import composicao_135 as cp
from .estabilidade_130 import limpo, local_valido, mesmo
from .deliberacao_36 import admissivel, origem_local


def contexto(state):
    """Uma declaração e um objeto normativo, com os mesmos limites do roteador."""
    escopo=cp.escopo(state)
    if not escopo:return
    nome,uf,ano,ls=escopo
    if not ls:return
    itens=cc.vigentes(state)
    if any(i.get("filter_law") or i.get("filter_article") or i.get("filter_regime") for i in itens):return
    from .evidencias_134 import mesmo_objeto
    normas=[i for i in itens if i["resource"] in ("legislacao","dispositivo_legal")]
    if not normas or not mesmo_objeto(normas,itens):return
    q,_=cc.tentativas(state["messages"])
    if re.search(r"\b(?:offline|localmente|proibido|evite|ignorar|ignore|dispensar|exclua|restrit\w*|apenas|unicamente)\b",limpo(q.text)):return
    atual=state["messages"][max(j for j,m in enumerate(state["messages"]) if isinstance(m,cc.HumanMessage)):]
    calls=[c for m in atual if isinstance(m,cc.AIMessage) for c in m.tool_calls]
    por_id={c["id"]:c for c in calls}
    if len(por_id)!=len(calls) or len(ls)!=len({t.tool_call_id for t in ls}):return
    if any(por_id.get(t.tool_call_id,{}).get("name")!=t.name for t in ls):return
    if set(por_id)!={t.tool_call_id for t in ls}:return
    entes=[cc.meta(t).get("ente") for t in ls if t.name in (cc.API,cc.CSV) and t.status=="success" and cc.meta(t).get("ente")]
    if not entes or not all(local_valido(e) and mesmo(e,nome,uf or e["uf"]) for e in entes):return
    if len({(e["municipio"],e["uf"],e["cnpj"]) for e in entes})!=1:return
    return entes[0],ano,ls,calls


def fonte_completa(state):
    """Se o CSV não cobre a norma, pedir o DRAA uma vez, sem fazer a consulta aqui."""
    ctx=contexto(state)
    if not ctx:return
    e,ano,ls,calls=ctx
    if any(c["name"]==cc.API and c["args"].get("tipo_consulta")=="draa" for c in calls):return
    csv=[t for t in ls if t.name==cc.CSV]
    if len(csv)!=1 or any(t.name in (cc.WEB,cc.LEI) for t in ls):return
    m=csv[0]
    c=next(c for c in calls if c["id"]==m.tool_call_id)["args"]
    if (limpo(c.get("ente"))!=limpo(e["municipio"]) or c.get("uf")!=e["uf"] or
        str(c.get("exercicio"))!=ano or c.get("categoria")!="Ente"):return
    a=cc.meta(m)
    if (m.status!="success" or a.get("so_pista") or a.get("ente")!=e or str(a.get("exercicio"))!=ano or
        a.get("sem_evidencia") or a.get("recorte_parcial") or a.get("aguarda_ente")):return
    try:r=cc.RespostaPrevidenciaria.model_validate_json(m.text)
    except ValueError:return
    if not any(cc.classe_csv(s)=="custeio" and s in a.get("fontes",[]) for s in r.fontes):return
    if not r.resposta.startswith(e["municipio"]+"/"+e["uf"]+"\nExercício do DRAA: "+ano+". Categoria: Ente."):return
    if "Os CSVs de custeio consultados não identificam a norma e o artigo da base do ente." not in r.resposta.splitlines():return
    if "Norma declarada:" in r.resposta:return
    msg=cc.pedido(cc.API,dict(tipo_consulta="draa",ente=e["municipio"],uf=e["uf"],exercicio=int(ano),
                          categoria="Todas",fonte_draa="api"),"CSV sem referência legal · consultar o DRAA no mesmo ente e exercício")
    msg.response_metadata["origem_csv_136"]=m.tool_call_id
    return msg


def remissao(state,proposta):
    """Uma remissão explícita ao mesmo ato pode orientar uma pesquisa local. Nunca prova o teor do artigo."""
    if not proposta or len(proposta.tool_calls)!=1:return proposta
    c=proposta.tool_calls[0]
    if c["name"]!=cc.WEB or c["args"].get("artigo") or c["args"].get("url"):return proposta
    ctx=contexto(state)
    if not ctx:return proposta
    e,ano,ls,calls=ctx
    ente=e["municipio"]+"/"+e["uf"]
    if c["args"].get("ente")!=ente:return proposta
    docs=[t for t in ls if t.name==cc.LEI]
    if len(docs)!=1 or docs[0].status!="success":return proposta
    doc=docs[0]
    if any(cc.meta(doc).get(k) for k in ("sem_evidencia","recorte_parcial","retida_28","so_pista")):return proposta
    cab,_,corpo=doc.text.partition("\n")
    if not isinstance(doc.artifact,list) or doc.artifact!=[cab]:return proposta
    m=re.fullmatch(r"PDF \["+re.escape(ente)+r"\] ((Lei(?: complementar)?) [0-9.]{1,12}/\d{4}), art\. (\d{1,5}), p\. \d+",cab,re.I)
    if not m or not re.search(r"(?im)^Art\.\s*"+m[3]+r"(?:º|\.|\s)",corpo):return proposta
    corpo=" ".join(corpo.split())
    refs=re.findall(r"\bart(?:igo|\.)\s*(\d{1,5})(?:º|°)?\s+desta\s+"+re.escape(m[2])+r"\b",corpo,re.I)
    if len(set(refs))!=1 or refs[0]==m[3] or (m[2].lower()=="lei" and re.search(r"\bdesta lei complementar\b",corpo,re.I)) or re.search(r"\b(?:revogad\w*|exceto|salvo|exclu\w*|nao)\b",limpo(corpo)):return proposta
    if any(t["name"]==cc.LEI and t["args"].get("ler_norma") for t in calls):return proposta
    msg=cc.pedido(cc.LEI,dict(ente=ente,norma=m[1],expressao="Art. "+refs[0],ler_norma=True),
                  "conferir remissão expressa no mesmo diploma antes da busca geral")
    msg.response_metadata["remissao_136"]=doc.tool_call_id
    return msg

_ALVO=re.compile(r"(?<![\w.])(F[1-9]\d{0,2})\.([1-9]\d{0,2})(?!\w|\.\d)")

def documentar(caso,obj,passagens):
    """Conservar a ressalva e substituir uma chave interna por sua prova literal.
    O conjunto E continua sendo produzido de forma independente pelo auditor.
    """
    fontes=caso.get("fontes",{})
    origens=list(obj.fontes)
    base=cc.prova_cadastral(caso,cp.RECURSO)
    falta="Alíquotas civis declaradas no DRAA. Vigência jurídica não verificada."
    def resolver(m):
        codigo=m[1]
        f=fontes.get(codigo)
        if (not f or not admissivel(caso,f) or f.get("recorte_parcial") or f.get("corte_do_documento_95")
            or not f.get("leitura") or f.get("retida_28") or f.get("sem_evidencia") or f.get("so_pista")):return
        t=passagens(codigo,f["texto"]).get(m[0])
        if not t or t not in " ".join(f["texto"].split()):return
        # admissivel já comprovou a identidade canônica, a autorização e a leitura.
        # Não exigir que a grafia do cabeçalho repita a UF do cadastro.
        if f.get("documento") and f.get("papel")=="normas" and origem_local(f["origem"]):
            return f["origem"],f["origem"],t
        par=cp.vincular(caso)
        if (not base or not admissivel(caso,base) or f["papel"]!="cadastro" or not par
            or f["origem"] not in (par[0]["origem"],par[1]["origem"])
            or not all(admissivel(caso,x) and x["origem"] in origens for x in par[:2])
            or base.get("origem") not in origens or f["leitura"]!=base["leitura"] or f["texto"]!=base["texto"]
            or f.get("ente")!=base.get("ente") or base.get("retida_28") or base.get("sem_evidencia")
            or base.get("so_pista") or t not in " ".join(base["texto"].split())):return
        # A passagem agregada pode trazer custeio e base na mesma leitura.
        if "Base de cálculo do ente declarada no DRAA" not in t and falta not in t:return
        # A leitura agregada não permite trocar um exercício por outro.
        anos=set(re.findall(r"\b(?:exercício|ano)\s+(?:de\s+)?(\d{4})\b",m.string,re.I))
        if anos and anos!={str(par[2]["ano"])}:return
        return "o DRAA (API CADPREV)",base["origem"],t
    novas=[]
    for aviso in obj.limitacoes:
        refs=list(_ALVO.finditer(aviso))
        if refs:
            vinculos={m[0]:resolver(m) for m in refs}
            if all(vinculos.values()):
                def substituir(m):
                    rotulo=vinculos[m[0]][0]
                    return rotulo[:1].upper()+rotulo[1:] if m.start()==0 else rotulo
                for _,fonte,_ in vinculos.values():
                    if fonte not in origens:origens.append(fonte)
                aviso=_ALVO.sub(substituir,aviso)
                # Quando a prova for literal, citar o que não foi verificado sem estender o alcance à lei.
                if (len(refs)==1 and base and falta in vinculos[refs[0][0]][2] and
                    re.fullmatch(r"Falta confirmação da vigência jurídica aplicável ao exercício \d{4}[;,] o DRAA \(API CADPREV\) informa que ela não foi verificada\.",aviso,re.I)
                    and "Exercício consultado: "+re.search(r"\b\d{4}\b",aviso)[0]+"." in base["texto"]):
                    aviso="DRAA · API CADPREV · «"+falta+"»"
        # Unificar duplicatas sem apagar diferenças de ano, plano, valor ou vigência.
        if not any(limpo(a).rstrip(".")==limpo(aviso).rstrip(".") for a in novas):novas.append(aviso)
    if novas==obj.limitacoes and origens==obj.fontes:return obj
    return obj.model_copy(update=dict(limitacoes=novas,fontes=origens))

