"""Conferência e composição por objeto com as leituras autorizadas do próprio pedido."""
import re
from . import conciliacao_131 as cc
from .estabilidade_130 import limpo
from .ligacao_41 import contrato
from .dominio_41 import RECURSO
from .evidencias_134 import totais
from .deliberacao_36 import admissivel

CUSTEIO="DRAA_PLANO_CUSTEIO"
REGIME="RPPS_REGIME_PREVIDENCIARIO"
DUPLO=r"\b(?:o\s+)?dobro\s+d[ae]\s+contribuicao\s+dos\s+servidores\b"

def exclusiva(original,proposta):
    """Uma pergunta de suficiência mantém o quantificador da própria entrada sanitizada."""
    if not proposta:return proposta
    for frase in re.findall(r"(?:^|[.?!]\s+)((?:só|somente|apenas)\s+[^?!\n]{1,340})\?",original,re.I):
        s=limpo(frase)
        if (re.match(r"^(?:so|somente|apenas)\s+(?:os|as)\s+",s)
                and re.search(r"\b(?:comprovam|demonstram|bastam|sao suficientes)\b",s)
                and not re.search(r"\b(?:nao|nunca|exceto|ou)\b",s)):
            return frase.strip()+"."
    return proposta

def referencia(fato,fontes):
    """Corrigir a origem de um fato literal somente dentro da mesma leitura agregada."""
    f=fontes.get(fato.fonte) or {}
    if not f.get("leitura") or f.get("papel")!="cadastro":return fato.fonte
    assunto=limpo(fato.assunto)
    if assunto=="regime":recurso=REGIME
    elif "base de calculo" in assunto:recurso=RECURSO
    elif re.search(r"patronal|taxa de administracao|taxa declarada|aliquota|^segurado$|^aposentado$|^pensionista$",assunto):recurso=CUSTEIO
    else:return fato.fonte
    candidatas=[k for k,t in fontes.items() if t.get("leitura")==f["leitura"]
        and t.get("ente")==f.get("ente") and t.get("papel")=="cadastro"
        and t.get("texto")==f.get("texto") and not t.get("retida_28")
        and t.get("origem","").startswith("API CADPREV — https://apicadprev.trabalho.gov.br/"+recurso+"?")]
    return candidatas[0] if len(candidatas)==1 else fato.fonte

def escopo(state):
    from .autonomia_35 import vigentes,restrito,tentativas,local
    itens=vigentes(state)
    g=state.get("guarda_28") or {}
    if (not itens or g.get("entrada",{}).get("acao")!="permitir" or g.get("bloqueio")
        or g.get("esclarecimento_35") or (state.get("correcao_21") or {}).get("ativa")):return
    q,ls=tentativas(state["messages"])
    s=limpo(q.text)
    if (restrito(q,itens) or "patronal" not in s or not re.search(r"diverg|compatib|compar|confront",s)
        or re.search(r"\b(?:sem|nao|exceto|exclu\w*|suplementar|amortizacao|militar|plano|somente)\b",s)):return
    if any(i.get(k) for i in itens for k in ("filter_sources","filter_group","filter_plan","filter_cnpj","is_follow_up")):return
    cadas=[i for i in itens if i["resource"]=="declaracao_previdenciaria" and i["action"]=="consultar"]
    if len(cadas)!=1 or not any(i["resource"] in ("legislacao","dispositivo_legal") for i in itens):return
    ano=str(cadas[0].get("filter_period") or "")
    nome,uf=local(cadas[0])
    if limpo(nome) not in s or not nome or not re.fullmatch(r"(?:19|20)\d\d",ano) or set(re.findall(r"\b(?:19|20)\d\d\b",s))!={ano}:return
    for i in itens:
        n,u=local(i)
        if (n and limpo(n)!=limpo(nome)) or (u and uf and u!=uf) or (i.get("filter_period") and str(i["filter_period"])!=ano):return
        if u:uf=u
    if any(cc.meta(m).get("retida_28") or cc.meta(m).get("opcoes") for m in ls):return
    return nome,uf,ano,ls

def planejar_custeio(state,msg):
    """Uma só leitura do quadro do ente e dos segurados quando o confronto foi solicitado."""
    if not any(c["name"]==cc.API and c["args"].get("categoria")=="Ente" for c in msg.tool_calls):return msg
    dados=escopo(state)
    if not dados:return msg
    nome,uf,ano,ls=dados
    if any(cc.meta(m).get("tipo_consulta")=="draa" for m in ls):return msg
    chamadas=[]
    for c in msg.tool_calls:
        a=c["args"]
        if (c["name"]==cc.API and a.get("tipo_consulta")=="draa" and a.get("categoria")=="Ente"
            and str(a.get("exercicio"))==ano and limpo(a.get("ente"))==limpo(nome)
            and (not uf or uf==a.get("uf")) and not a.get("plano") and not a.get("grupo")):
            c={**c,"args":{**a,"categoria":"Todas"}}
        chamadas.append(c)
    if chamadas==msg.tool_calls:return msg
    return msg.model_copy(update={"tool_calls":chamadas,"response_metadata":{**msg.response_metadata,
        "escopo_135":"confronto patronal e base de referência na mesma consulta"}})

def complemento(state,proposta):
    """Se o PDF exigir outra parcela, propor um único complemento pelo despacho habitual."""
    if not proposta or len(proposta.tool_calls)!=1 or proposta.tool_calls[0]["name"]!=cc.WEB:return proposta
    dados=escopo(state)
    if not dados:return proposta
    nome,uf,ano,ls=dados
    docs=[m for m in ls if m.name==cc.LEI and m.status=="success" and not cc.meta(m).get("sem_evidencia")]
    if len(docs)!=1 or not re.search(DUPLO,limpo(" ".join(docs[0].text.split()))):return proposta
    args=proposta.tool_calls[0]["args"]
    alvo=args.get("ente","")
    if not args.get("artigo") or "/" not in alvo or limpo(alvo.split("/")[0])!=limpo(nome):return proposta
    if uf and alvo.split("/")[-1]!=uf:return proposta
    if any((m.response_metadata or {}).get("complemento_135") for m in state["messages"][
            max(i for i,m in enumerate(state["messages"]) if isinstance(m,cc.HumanMessage)):] if isinstance(m,cc.AIMessage)):return proposta
    cad=[m for m in ls if m.name==cc.API and cc.meta(m).get("tipo_consulta")=="draa"]
    if len(cad)!=1 or cad[0].status!="success" or "Categoria: Ente." not in cad[0].text:return proposta
    if str(cc.meta(cad[0]).get("exercicio"))!=ano:return proposta
    # Exigir o ato e o dispositivo do cadastro no cabeçalho da leitura, não uma remissão.
    titulo=limpo(docs[0].text.splitlines()[0])
    if (not titulo.startswith("pdf ["+limpo(alvo)+"] ") or
        not re.search(r"\bart\.?\s*"+re.escape(args["artigo"])+r"(?:,|\s|$)",titulo)):return proposta
    norma=titulo.split("] ",1)[1].split(",")[0]
    if not norma or not limpo(args["assunto"]).startswith(norma+" "):return proposta
    adicional=cc.pedido(cc.API,dict(ente=nome,uf=alvo.split("/")[-1],tipo_consulta="draa",
        exercicio=int(ano),categoria="Todas",fonte_draa="automatica"),"conferir a contribuição de referência indicada no dispositivo")
    adicional.response_metadata["complemento_135"]=True
    return adicional

def documentos(caso):
    return [f for f in caso["fontes"].values() if f.get("papel")=="normas" and f.get("documento")
            and not f.get("recorte_parcial") and not f.get("corte_do_documento_95") and admissivel(caso,f)]

def vincular(caso):
    f=cc.prova_cadastral(caso,CUSTEIO)
    b=cc.prova_cadastral(caso,RECURSO)
    if not f or not b or f.get("recorte_parcial") or b.get("recorte_parcial"):return
    if not f.get("leitura") or f["leitura"]!=b["leitura"] or f["texto"]!=b["texto"]:return
    d=contrato(b["texto"],b["origem"])
    if not d or d["ente"]!=caso.get("ente") or d["ano"] not in caso["pergunta"]:return
    if not all(cc.referencia_api(x["origem"],r,d["cnpj"],d["ano"]) for x,r in [(f,CUSTEIO),(b,RECURSO)]):return
    return f,b,d

def comparacao(caso,obj):
    """Comparar o alcance de dois campos sem supor a base aplicada nem a vigência."""
    if not caso.get("comparacao_taxa") or caso["comparacao_taxa"] not in obj.resposta:return obj
    par=vincular(caso)
    docs=documentos(caso)
    if not par or len(docs)!=1:return obj
    f,b,d=par
    doc=docs[0]
    t=" ".join(doc["texto"].split())
    if not all(x["origem"] in obj.fontes for x in (f,b,doc)) or t not in " ".join(obj.resposta.split()):return obj
    if not cc.extrair_taxas(f["texto"],cc.PLANOS) or not all(x in limpo(caso["pergunta"]) for x in ("base","periodo")):return obj
    if re.search(r"\b(?:nao|exceto|salvo|revogad\w*)\b",limpo(t)):return obj
    bases=re.findall(r"(?m)^\s*Plano (Previdenciário|Financeiro): (.+?)(?: Norma declarada:|$)",b["texto"].partition("Base de cálculo do ente declarada no DRAA (API CADPREV):")[2])
    if len(bases)!=2 or {k for k,_ in bases}!=set(cc.PLANOS) or len({v for _,v in bases})!=1:return obj
    if not all("«Plano "+p+": "+v+"»" in obj.resposta for p,v in bases):return obj
    lei=re.search(r"(?:do valor |da base )(total d[aeo]s? [^.;%]{8,220}?) relativ[oa] ao (exercício (?:financeiro )?anterior)\b",t,re.I)
    if not lei or not re.fullmatch(r"total das remuneracoes de contribuicao dos servidores ativos\.?",limpo(bases[0][1])):return obj
    if not all(k in limpo(lei[1]) for k in ("remuneracoes","proventos","pensoes")):return obj
    if len(re.findall(r"(?i)\bexercício (?:financeiro )?anterior\b",t))!=1:return obj
    linhas=["Confronto das bases · O campo cadastral do ente menciona as remunerações de contribuição dos ativos. "
        "O dispositivo inclui também proventos e pensões. As descrições têm alcances diferentes. "
        "O campo do ente não demonstra a base efetivamente usada para a taxa em cada plano.",
        "Período · O "+lei[2]+" qualifica os valores da base legal. O exercício do DRAA não comprova o período dos valores que serviram ao cálculo da taxa.",
        "Vigência · O trecho localizado não comprova, por si só, a redação aplicável ao período. É necessário verificar as alterações e a vigência."]
    if re.search(r"proporcional ao volume total de receitas",limpo(t)):
        linhas.append("Aplicação · Falta demonstrar a cobrança proporcional às receitas de cada fundo.")
    linhas.append("A diferença de descrição das bases, isoladamente, também não prova descumprimento.")
    if linhas[0] in obj.resposta:return obj
    return obj.model_copy(update={"resposta":obj.resposta+"\n\n"+"\n".join(linhas)})

def conciliar_leituras(caso,candidatas,recurso):
    """Manter um extrato íntegro somente quando todas as leituras forem compatíveis."""
    if recurso not in (CUSTEIO,RECURSO):return
    from .conciliacao_140 import conciliar_envio
    return conciliar_envio(caso,candidatas,recurso)

def patronal(caso,obj):
    """Refazer a parte comprometida da síntese somente quando as provas são unívocas."""
    from .padroes_41 import executar
    q=limpo(caso["pergunta"])
    if not ("patronal" in q and "regime" in q and re.search(r"legisla|norma|lei\b",q) and re.search(r"diverg|compatib|confront|compar",q)):return obj
    if not re.search(r"nao foi possivel|pendente de confirmacao|nao localizad|sem acesso",limpo(obj.resposta)):return obj
    if re.search(r"militar|suplementar|beneficio|pensao|aposentadoria|amortizacao",q):return obj
    if any("mais de um valor" in limpo(l) for l in obj.limitacoes):return obj
    par=vincular(caso)
    regime=cc.prova_cadastral(caso,REGIME)
    if not par or not regime or regime.get("recorte_parcial"):return obj
    f,b,d=par
    m=re.match("O regime de "+re.escape(d["ente"])+r" é (RPPS|RGPS|RPC)\.",regime["texto"])
    if not m or obj.regime not in ("A esclarecer",m[1]):return obj
    if not re.search(r"(?:[?&])nr_cnpj_entidade="+d['cnpj']+r"(?:&|$)",regime["origem"]):return obj
    pares=totais(caso,[f["origem"]])
    if not pares:return obj
    ano,linhas=pares
    alvo=executar(d)["alvo"]
    docs=documentos(caso)
    from .conciliacao_140 import documento_do_alvo
    doc=documento_do_alvo(docs,alvo)
    if not doc:return obj
    art=alvo["artigo"]
    origem=limpo(doc["origem"])
    if (not origem.startswith("pdf ["+limpo(d["ente"])+"] "+limpo(alvo["norma"])+", ")
        or not re.search(r"\bart\.?\s*"+re.escape(limpo(art))+r"(?:,|\s|$)",origem)):return obj
    # Reproduzir só o caput presente na leitura, sem completar o texto truncado.
    caput=" ".join(re.split(r"\n\s*(?:§|Parágrafo único|Art\.?\s+\d+)",doc["texto"].strip())[0].split())
    if (not re.match(r"(?i)^art\.?\s*"+re.escape(art)+r"[º°.]?(?:\s|$)",caput)
        or not caput.endswith(".") or len(caput)>650 or not re.search(DUPLO,limpo(caput))
        or re.search(r"\b(?:nao|revogad\w*|exceto|salvo)\b",limpo(caput))):return obj
    # O caso original e os retornos de todas as ferramentas permanecem na trilha.
    status=[t for t in regime["texto"].splitlines() if t.startswith(m[1]+" desde ")]
    texto=["Regime previdenciário · "+regime["texto"].splitlines()[0],*status,
        "Contribuição patronal declarada · API CADPREV · DRAA "+ano,*linhas,
        "Referência da base do ente no cadastro · "+alvo["norma"]+", art. "+art+".",
        "Dispositivo localizado · "+doc["origem"],"«"+caput+"»"]
    grupos=re.findall(r"(?m)^\s*((?:Segurados Ativos|Aposentados e Pensionistas|Aposentados|Pensionistas): \d+(?:[,.]\d+)?%)\s*$",f["texto"])
    if grupos and "Categoria: Todas." in f["texto"]:
        secoes=re.split(r"(?m)^Plano (.+)$",f["texto"].split("\nBase de cálculo")[0])
        for titulo,parte in zip(secoes[1::2],secoes[2::2]):
            valores=[g for g in grupos if g in {l.strip() for l in parte.splitlines()}]
            if valores:texto.append("Alíquotas declaradas · Plano "+titulo+" · "+" · ".join(cc.unicos(valores)))
        texto.append("O dispositivo usa o dobro da contribuição dos segurados. O total patronal declarado inclui a taxa de administração. "
                     "A comparação exige conferir quais componentes e bases são equivalentes para cada grupo.")
    else:
        texto.append("O dispositivo usa o dobro da contribuição dos segurados. O recorte do ente não informa as alíquotas dos segurados necessárias para esse confronto.")
    texto.append("Divergência · Não é possível confirmar nem afastar divergência com estas provas. "
        "Falta confirmar as bases e os componentes comparáveis e a vigência da redação em "+ano+".")
    # Remover apenas a indisponibilidade superada e avisos técnicos da recuperação.
    limites=[]
    for l in obj.limitacoes:
        s=limpo(l)
        if (s.startswith(("leitura local de ","dispositivo aplicavel pendente de confirmacao",
                "pendente de confirmacao · contribuicao patronal declarada","pendente de confirmacao · legislacao correspondente",
                "pendente de confirmacao · divergencia")) or
            re.search(r"nao foi possivel (?:consultar a declaracao|localizar a legislacao)",s)):continue
        limites.append(l)
    if not limites:limites.append("Conferir a vigência e a aplicação do dispositivo no exercício consultado.")
    return obj.model_copy(update=dict(resposta="\n".join(texto),regime=m[1],limitacoes=cc.unicos(limites),
        fontes=cc.unicos([regime["origem"],f["origem"],b["origem"],doc["origem"],*obj.fontes])))
