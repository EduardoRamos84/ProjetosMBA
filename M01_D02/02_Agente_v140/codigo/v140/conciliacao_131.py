"""Conciliação local do Bloco 38. Trabalha exclusivamente com retornos do turno."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse, parse_qs
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from .autonomia_35 import API, CSV, LEI, VET, WEB, local, meta, pedido, restrito, vigentes, tentativas
from .estabilidade_130 import local_valido, limpo, mesmo
from .saida_estruturada import RespostaPrevidenciaria
from .criterios_127 import classe_csv
from .deliberacao_36 import admissivel

PLANOS=("Financeiro","Previdenciário")
TAXA="Taxa de Administração"
def unicos(itens):
    return list(dict.fromkeys(itens))

def referencia_api(fonte,recurso,cnpj,ano):
    if not fonte.startswith("API CADPREV — https://"):return False
    u=urlparse(fonte.partition(" — ")[2])
    q=parse_qs(u.query)
    return (u.netloc=="apicadprev.trabalho.gov.br" and u.path.strip("/")==recurso
            and q.get("nr_cnpj_entidade")==[cnpj] and q.get("dt_exercicio")==[str(ano)])

def extrair_taxas(texto,planos):
    # Uma linha literal, sem herdar números do outro plano nem da base do ente.
    secoes=re.split(r"(?m)^Plano (Financeiro|Previdenciário)[ \t]*$",texto)
    if len(set(secoes[1::2]))!=len(secoes[1::2]):return
    saida={}
    for nome,secao in zip(secoes[1::2],secoes[2::2]):
        if nome not in planos:continue
        parte=secao.split("\nBase de cálculo")[0]
        linhas=[l.strip() for l in parte.splitlines() if TAXA.lower() in l.lower()]
        if len(linhas)!=1:return
        m=re.fullmatch(r"(?:Componente — )?Taxa de Administração:\s*(\d+(?:[.,]\d+)?)%",linhas[0])
        if not m:return
        percentual=Decimal(m[1].replace(",","."))
        if not 0<=percentual<=100:return
        saida[nome]=(percentual,m[1],linhas[0])
    if set(saida)==set(planos):return saida

def secao_csv(lidas,m,resp):
    """Isolar o CSV somente quando o trecho repetido for o da chamada API vinculada."""
    a=meta(m)
    texto=resp.resposta
    vinculo=a.get("chamada_api_combinada")
    if not vinculo:
        return texto if "Acervo CSV CADPREV" not in texto.replace("\nFonte consultada: Acervo CSV CADPREV.","") else None
    if len(lidas)!=2 or lidas[-1] is not m or lidas[0].name!=API:return
    api=lidas[0]
    b=meta(api)
    if api.tool_call_id!=vinculo or not b.get("quadro_api") or not b.get("proxima_csv"):return
    if any(meta(t).get(k) for t in lidas for k in ("recorte_parcial","corte_do_documento_95","aguarda_ente")):return
    if any(a.get(k)!=b.get(k) for k in ("categoria","exercicio")):return
    if any((a.get("ente") or {}).get(k)!=(b.get("ente") or {}).get(k) for k in ("municipio","uf","cnpj")):return
    if texto.count("Acervo CSV CADPREV")!=1 or not texto.startswith("API CADPREV\n"):return
    primeira,sep,csv=texto.partition("\n\nAcervo CSV CADPREV\n")
    if not sep or not csv or re.search(r"(?m)^API CADPREV$|^Exercício consultado:",csv):return
    original=RespostaPrevidenciaria.model_validate_json(api.text)
    corpo=original.resposta.partition("\nFonte consultada:")[0].rstrip()
    if primeira!="API CADPREV\n"+corpo:return
    if not set(original.fontes)<=set(resp.fontes)<=set(a.get("fontes") or []):return
    if any(t.regime!="RPPS" for t in (original,resp)):return
    if re.search(r"diverg|incompat|nao coincidem|nao foi possivel (?:comparar|confrontar)",limpo(csv)):return
    return csv

def extrato_api(atual,lidas,planos,ano):
    """Atender apenas um pedido literal já filtrado. Um retorno divergente invalida o atalho."""
    if not atual or not isinstance(atual[0],HumanMessage) or any(isinstance(m,HumanMessage) for m in atual[1:]):return
    if re.search(r"\bcsv\b",limpo(atual[0].text)):return
    from .provas_138 import CACHE, cache_valido, sequencia
    cache=any(meta(m).get("origem_draa")==CACHE for m in lidas)
    independente=any(m.name==CSV and not meta(m).get("chamada_api_combinada") for m in lidas)
    if cache and re.search(r"\b(?:atualiz\w*|agora|diretamente|nova consulta|tempo real|sem cache)\b",limpo(atual[0].text)):return
    if (cache or independente) and not sequencia(lidas):return
    comandos=[c for m in atual if isinstance(m,AIMessage) for c in m.tool_calls]
    por_id={c["id"]:c for c in comandos}
    if not all(por_id) or len(por_id)!=len(comandos) or len(set(m.tool_call_id for m in lidas))!=len(lidas):return
    if set(por_id)!={m.tool_call_id for m in lidas}:return
    leituras=[]; chaves=set(); referencias=[]; limites=[]; datas=[]; envios={}
    for m in lidas:
        a=meta(m); e=a.get("ente") or {}; cmd=por_id[m.tool_call_id]; b=cmd["args"]
        if (m.status!="success" or not local_valido(e) or cmd["name"]!=m.name
            or str(a.get("exercicio"))!=ano or str(b.get("exercicio"))!=ano
            or a.get("categoria") not in ("Ente","Todas") or b.get("categoria","Todas")!=a["categoria"]
            or b.get("data_referencia") or b.get("atualizar") or b.get("plano") or b.get("grupo")
            or any(a.get(k) for k in ("erro","data_referencia","retida_28","opcoes","so_pista","sem_evidencia","incidente_38"))):return
        if b.get("ente"):
            alvo,sep,uf=str(b["ente"]).partition("/")
            if sep and uf!=e["uf"]:return
            if not mesmo(e,alvo,b.get("uf") or e["uf"]):return
        if b.get("uf") and b["uf"]!=e["uf"]:return
        nome=e["municipio"]+"/"+e["uf"]
        chaves.add((limpo(nome),e["cnpj"],a["categoria"]))
        try:r=RespostaPrevidenciaria.model_validate_json(m.text)
        except ValueError:return
        t=r.resposta
        if (cache or independente) and (r.regime!="RPPS" or not set(r.fontes)<=set(a.get("fontes") or [])):return
        if (cache or independente) and m.name==API and a.get("fonte_draa")!=b.get("fonte_draa","automatica"):return
        if (cache or independente) and m.name==CSV and t.splitlines().count("Fonte consultada: Acervo CSV CADPREV.")!=1:return
        if m.name==API:
            if (a.get("tipo_consulta")!="draa" or b.get("tipo_consulta")!="draa" or
                b.get("fonte_draa","automatica") not in ("api","automatica","comparar")
                or not (a.get("origem_draa")=="API CADPREV" or cache_valido(a,b,t))
                or t.split("\n")[0]!=nome+" · CNPJ "+e["cnpj"]):return
            refs=[f for f in r.fontes if referencia_api(f,"DRAA_PLANO_CUSTEIO",e["cnpj"],ano)]
            if any(f not in a.get("fontes",[]) for f in refs):return
            fonte="API CADPREV"
            quadro=a.get("quadro_api")
        elif m.name==CSV:
            if a.get("chamada_api_combinada") and meta(lidas[0]).get("proxima_csv")!=b:return
            t=secao_csv(lidas,m,r)
            if not t or t.split("\n")[0]!=nome:return
            refs=[f for f in r.fontes if classe_csv(f)=="custeio"]
            fonte="CSV CADPREV"
            quadro=a.get("quadro_csv")
            if not quadro:return
        else:return
        if len(refs)!=1 or re.findall(r"(?m)^Exercício (?:consultado|do DRAA): (\d{4})\. Categoria: (\w+)\.",t)!=[(ano,a["categoria"])]:return
        env=re.findall(r"(?m)^Envio selecionado: (\d{4}-\d\d-\d\d [\d.:]+)",t)
        consultas=re.findall(r"(?m)^Data da consulta: (\d\d/\d\d/\d{4})\.?$",t)
        if len(env)!=1 or len(consultas)!=1:return
        taxas=extrair_taxas(t,planos)
        if not taxas:return
        try:
            data=datetime.fromisoformat(env[0])
            datetime.strptime(consultas[0],"%d/%m/%Y")
            if quadro is not None:
                if datetime.fromisoformat(quadro["envio"])!=data:return
                for p in planos:
                    vs=quadro["planos"][p][TAXA]
                    if not isinstance(vs,list) or len(vs)!=1 or Decimal(str(vs[0]).replace(",","."))!=taxas[p][0]:return
        except (KeyError,TypeError,InvalidOperation,ValueError):return
        if fonte in envios and envios[fonte]!=data:return
        envios[fonte]=data
        referencias+=refs
        limites+=r.limitacoes
        datas.extend(l for l in t.splitlines() if l.startswith(("Data da consulta:","Última consulta completa à API","Data de atualização da API" if m.name==API else "Base CSV CADPREV")))
        leituras.append((r,taxas))
    if len(chaves)!=1 or len({d.date() for d in envios.values()})!=1:return
    r,taxas=leituras[0]
    if any(any(outro[p][0]!=taxas[p][0] for p in planos) for _,outro in leituras):return
    if any(x.name==API and (meta(x).get("proxima_csv") or meta(x).get("fonte_draa")=="comparar") for x in lidas) and "CSV CADPREV" not in envios:return
    if any(re.search(r"diverg|incompat|nao (?:consigo|confirmad|localizad|foi possivel)",limpo(l)) for l in limites):return
    linhas=[nome+" · DRAA "+ano+" · Taxa de administração declarada"]
    linhas+=["Plano "+p+" · "+taxas[p][1]+"%" for p in planos]
    linhas+=["Fonte · "+f+" · Envio selecionado: "+d.isoformat(" ") for f,d in envios.items()]
    if len(set(envios.values()))>1:
        limites.append("Os horários de envio diferem entre as fontes. A coincidência dos percentuais não confirma a identidade dos envios.")
    # O histórico técnico conserva as datas completas de cada leitura.
    if re.search(r"\b(?:apenas|somente)\b",limpo(atual[0].text)) and not re.search(r"\b(?:data|hora|envio|atualizacao)\b",limpo(atual[0].text)):
        linhas=linhas[:1+len(planos)]+["Fonte · "+" e ".join(envios)]
        if len(set(envios.values()))>1:
            linhas.extend(f+" · "+d.isoformat(" ") for f,d in envios.items())
        datas=[]
    if cache:
        copia=next(m for m in lidas if meta(m).get("origem_draa")==CACHE)
        linhas.append("Leitura em cache · "+CACHE+". "+meta(copia)["data_sucesso_draa"])
        datas=[l for l in datas if l!=meta(copia)["data_sucesso_draa"]]
    obj=r.model_copy(update=dict(resposta="\n".join(linhas+unicos(datas)),fontes=unicos(referencias),limitacoes=unicos(limites)))
    return AIMessage(content=obj.model_dump_json(),response_metadata={"extrato_131":[m.tool_call_id for m in lidas]})

def apoio_web(state):
    """Uma descoberta oficial no máximo, com ente confirmado e lacuna normativa após a busca local."""
    itens=vigentes(state)
    if not itens or len(itens)<2 or (state.get("correcao_21") or {}).get("ativa"):return
    g=state.get("guarda_28") or {}
    if g.get("bloqueio") or g.get("esclarecimento_35") or g.get("entrada",{}).get("acao")!="permitir":return
    q,ls=tentativas(state["messages"])
    if restrito(q,itens) or any(i.get("filter_sources") for i in itens):return
    if re.search(r"\b(?:offline|localmente|proibido|evite|ignorar|ignore|dispensar|exclua|sem)\b|\bnao\b.{0,40}\b(?:internet|rede|web|sites?|extern\w*)\b",limpo(q.text)):return
    if any(t.name==WEB or meta(t).get("retida_28") or meta(t).get("opcoes") for t in ls):return
    # Conferir o vínculo da leitura com o pedido, inclusive em retomadas.
    inicio=max(j for j,m in enumerate(state["messages"]) if isinstance(m,HumanMessage))
    chamadas={c["id"]:c["name"] for m in state["messages"][inicio:] if isinstance(m,AIMessage) for c in m.tool_calls}
    if any(chamadas.get(t.tool_call_id)!=t.name for t in ls) or WEB in chamadas.values():return
    normas=[i for i in itens if i["resource"] in ("legislacao","dispositivo_legal")]
    from .evidencias_134 import mesmo_objeto
    if not mesmo_objeto(normas,itens) or not any(i["resource"] in ("declaracao_previdenciaria","dados_financeiros") for i in itens):return
    # A falta de cobertura não prova a inexistência de documentos em PDF.
    if VET not in {t.name for t in ls}:return
    falta_pdf=not any(t.name==LEI for t in ls)
    if falta_pdf and not any(t.name==VET and t.status=="success" and meta(t).get("sem_evidencia")
            and meta(t).get("cobertura_municipal_64")=="ausente" for t in ls):return
    if falta_pdf and LEI in chamadas.values():return
    entidades=[meta(m)["ente"] for m in ls if m.name in (API,CSV) and m.status=="success" and local_valido(meta(m).get("ente"))]
    if not entidades or len({(e["municipio"],e["uf"],e["cnpj"]) for e in entidades})!=1:return
    e=entidades[0]
    if any(not mesmo(e,n,uf or e["uf"]) for n,uf in map(local,itens)):return
    nome=e["municipio"]+"/"+e["uf"]
    if any(i.get("filter_cnpj") and i["filter_cnpj"]!=e["cnpj"] for i in itens):return
    tema=normas[0].get("filter_topic") or ""
    if not re.search(r"contribuic|aliquota|custeio|taxa de administracao|patronal",limpo(tema+" "+q.text)):return
    for m in ls:
        if m.name not in (VET,LEI) or m.status!="success" or meta(m).get("sem_evidencia"):continue
        a=meta(m)
        itens_doc=a.get("evidencias_documentais") or a.get("documentos") or []
        texto=" ".join(str(x.get("trecho","")) for x in itens_doc if isinstance(x,dict)) or m.text
        if re.search(r"\d\s*%|\bpor cento\b",limpo(texto)) and re.search(r"aliquota|contribuic|taxa de administracao",limpo(texto)):return
    # A consulta não recebe texto de página, resposta do modelo ou endereços externos.
    anos=unicos(re.findall(r"\b(?:19|20)\d{2}\b",q.text))
    if len(anos)>1:return
    if any(i.get("filter_law") or i.get("filter_article") for i in itens):return
    termos=[t for t in unicos(re.findall(r"\b[\wÀ-ÿ]{4,}\b",tema)) if t.isalpha() and limpo(t) in
            {"contribuicao","patronal","normal","suplementar","taxa","administracao","aliquota","ativos","segurados","custeio","amortizacao"}]
    if not termos:return
    filtros=[i.get(k) for i in itens for k in ("filter_plan","filter_group","filter_period") if i.get(k)]
    if any(limpo(f) not in limpo(q.text) or not re.fullmatch(r"[A-Za-zÀ-ÿ ]{1,56}|(?:19|20)\d{2}",f) for f in filtros):return
    assunto=" ".join(unicos(["RPPS","legislação","alíquota",*termos,*anos,*filtros]))
    from .ligacao_41 import identificar
    alvo=identificar(ls,nome,e["cnpj"],anos,tema)
    if alvo:
        if falta_pdf:
            return pedido(LEI,dict(ente=nome,expressao="Art. "+alvo["artigo"],norma=alvo["norma"],ler_norma=True),
                "ato e artigo declarados · verificar o texto e a pertinência")
        return pedido(WEB,dict(ente=nome,assunto=alvo["norma"]+" "+assunto,artigo=alvo["artigo"],url=""),
            "verificar dispositivo declarado e alterações em fonte oficial")
    if falta_pdf:
        return pedido(LEI,dict(ente=nome,expressao=" ".join(termos),norma="",ler_norma=False),
                      "inventário sem cobertura municipal · conferir PDF")
    return pedido(WEB,dict(ente=nome,assunto=assunto,artigo="",url=""),"lacuna normativa após consulta local")



def direta(state):
    """Não dispensar outras obrigações para reduzir o número de chamadas."""
    itens=vigentes(state)
    if len(itens)!=1 or itens[0]["action"] not in ("consultar","identificar"):return
    if itens[0]["resource"]=="ente_federativo":
        from .provas_138 import regime_literal
        return regime_literal(state,itens[0])
    if itens[0]["resource"]!="declaracao_previdenciaria":return
    i=itens[0]
    if (state.get("correcao_21") or {}).get("ativa") or any(i.get(k) for k in ("filter_law","filter_article","filter_cnpj")):return
    g=state["guarda_28"]
    if g.get("bloqueio") or g.get("entrada",{}).get("acao")!="permitir":return
    q,ls=tentativas(state["messages"])
    from .estabilidade_130 import restricao
    filtros=[{**i,"filter_sources":restricao(i.get("filter_sources"))}]
    if any(i.get(k) and limpo(i[k]) not in limpo(q.text) for k in ("filter_plan","filter_group")):return
    if not ls or restrito(q,filtros) or not all(m.name in (API,CSV) for m in ls):return
    nome,uf=local(i)
    for m in ls:
        e=meta(m).get("ente") or {}
        if not mesmo(e,nome,uf or e.get("uf")) or str(meta(m).get("exercicio"))!=str(i.get("filter_period")):return
    from .sintese_126 import extrato_cadastral
    inicio=max(j for j,m in enumerate(state["messages"]) if isinstance(m,HumanMessage))
    msg=extrato_cadastral(state["messages"][inicio:])
    if msg and msg.response_metadata.get("extrato_131"):return msg

def confirmar_regime(titulo,resposta,trecho):
    nome,sep,resto=titulo.partition(":")
    if not sep or not re.fullmatch(r"regime(?: previdenciario)?",limpo(nome)):return titulo
    if not re.fullmatch(r"nao (?:verificado|confirmado|identificado|localizado|foi possivel identificar(?: sem consulta a fontes oficiais)?)\.?",limpo(resto)):return titulo
    # O escopo da negação pode ser apenas a data de encerramento.
    # Exigir a mesma ressalva no próprio cadastro antes de desconsiderá-la no rótulo.
    qualificacao=limpo(resposta)
    fim=r"(?:sem|nao (?:ha|consta)) data (?:final|de encerramento)(?: cadastrada| informada)?"
    if re.search(r"\b"+fim+r"\b",qualificacao):
        if not re.search(r"\b"+fim+r"\b",limpo(trecho)):return titulo
        qualificacao=re.sub(r"[,;:.]\s*"+fim+r"\.?$","",qualificacao)
    if re.search(r"\b(?:nao|sem|nunca|talvez|possivelmente|incerto|incerta|duvida)\b",qualificacao):return titulo
    datas=set(re.findall(r"\b\d{2}/\d{2}/\d{4}\b",resposta))
    if datas and not datas<=set(re.findall(r"\b\d{2}/\d{2}/\d{4}\b",trecho)):return titulo
    siglas=lambda s:set(re.findall(r"\b(?:RPPS|RGPS|RPC)\b",s))
    if len(siglas(resposta))==1 and siglas(resposta)==siglas(trecho):return nome.strip()
    return titulo

def prova_cadastral(caso,recurso):
    """Uma origem do próprio turno por recurso. O rótulo de um órgão não é fonte de outro."""
    ente=caso.get("ente")
    if not ente:return
    candidatas=[]
    for f in caso.get("fontes",{}).values():
        if f.get("papel")!="cadastro" or f.get("corte_do_documento_95") or not admissivel(caso,f):continue
        s=f.get("origem","")
        if recurso=="custeio" and classe_csv(s)=="custeio":candidatas.append(f)
        elif s.startswith("API CADPREV — https://apicadprev.trabalho.gov.br/"+recurso+"?"):candidatas.append(f)
    if recurso=="RPPS_REGIME_PREVIDENCIARIO":
        # A mesma URL pode acompanhar uma consulta de custeio. Ela não comprova o regime.
        # Conferir a passagem primária antes de decidir unicidade, sem eliminar registros.
        diretas=[]
        for f in candidatas:
            t=f["texto"]
            m=re.match("O regime de "+re.escape(ente)+r" é (RPPS|RGPS|RPC)\.",t)
            if m:
                diretas.append(f)
            elif not (t.startswith(ente+" · CNPJ ") and "\nExercício consultado:" in t
                      and not re.search(r"(?i)\b(?:RPPS|RGPS|RPC)\b",t)):
                return
        if diretas and len({(f["origem"],f["texto"]) for f in diretas})==1:return diretas[0]
        return
    if len(candidatas)==1:return candidatas[0]
    if len(candidatas)>=2:
        from .composicao_135 import conciliar_leituras
        return conciliar_leituras(caso,candidatas,recurso)

def incluir_trechos(caso,texto,fontes):
    """Pares literais de custeio e base do ente. Não inferir a base usada para a taxa."""
    pergunta=limpo(caso["pergunta"])
    if not caso.get("comparacao_taxa") or caso["comparacao_taxa"] not in texto:return texto,fontes
    if not re.search(r"base|trech|cite|transcrev",pergunta):return texto,fontes
    f=prova_cadastral(caso,"DRAA_PLANO_CUSTEIO")
    if not f or f["origem"] not in fontes:return texto,fontes
    corpo=f["texto"]
    taxas=extrair_taxas(corpo,PLANOS)
    if not taxas:return texto,fontes
    anos=re.findall(r"(?m)^Exercício consultado: (\d{4})\.",corpo)
    if len(anos)!=1 or anos[0] not in pergunta or anos[0] not in texto:return texto,fontes
    if not corpo.startswith(caso["ente"]+" · CNPJ "):return texto,fontes
    match=re.search(r" · CNPJ (\d{14})\n",corpo)
    if not match or not referencia_api(f["origem"],"DRAA_PLANO_CUSTEIO",match[1],anos[0]):return texto,fontes
    if not all(re.search(r"Plano "+p+r"\s*·\s*"+re.escape(taxas[p][1])+"%",texto) for p in PLANOS):return texto,fontes
    linhas=["Trechos do plano de custeio do DRAA · API CADPREV · "+anos[0]]
    linhas.extend("Plano "+p+" · «"+taxas[p][2]+"»" for p in PLANOS)
    b=prova_cadastral(caso,"DRAA_BASE_CALCULO_ENTE")
    if (b and b["leitura"]==f["leitura"] and b["texto"]==corpo
        and referencia_api(b["origem"],"DRAA_BASE_CALCULO_ENTE",match[1],anos[0])):
        bloco=corpo.partition("Base de cálculo do ente declarada no DRAA (API CADPREV):")[2]
        pares=re.findall(r"(?m)^[ \t]*(Plano (?:Financeiro|Previdenciário): [^\n]+?)(?: Norma declarada:|$)",bloco)
        if len(pares)==2 and all(sum(l.startswith("Plano "+p+":") for l in pares)==1 for p in PLANOS):
            linhas.append("Base de cálculo do ente declarada no DRAA · API CADPREV")
            linhas.extend("«"+l+"»" for l in pares)
            linhas.append("O campo se refere à base do ente. A base efetivamente usada para a taxa de administração exige comprovação própria.")
            fontes=unicos([*fontes,b["origem"]])
    return texto+"\n\n"+"\n".join(linhas),fontes

def reconciliar_composto(caso,obj):
    """Remover negativas superadas apenas com identidade, exercício, plano e prova coincidentes."""
    texto=obj.resposta
    ente=caso.get("ente","")
    if not ente or "/" not in ente:return obj
    origem=prova_cadastral(caso,"RPPS_REGIME_PREVIDENCIARIO")
    regime=obj.regime
    fontes=list(obj.fontes)
    if origem and re.search(r"\bregime\b",limpo(caso["pergunta"])):
        m=re.match("O regime de "+re.escape(ente)+r" é (RPPS|RGPS|RPC)\.",origem["texto"])
        if m and regime in ("A esclarecer",m[1]):
            linhas=[]
            for linha in texto.splitlines():
                nome,sep,valor=linha.partition(" · ")
                if sep and ente in valor and confirmar_regime(nome,valor,origem["texto"])!=nome:
                    linha="Regime previdenciário · "+valor
                    regime=m[1]
                    fontes.append(origem["origem"])
                linhas.append(linha)
            texto="\n".join(linhas)
            if regime=="A esclarecer" and any(l.startswith("Regime previdenciário · ") and ente in l and m[1] in l for l in linhas):
                regime=m[1]
                fontes.append(origem["origem"])
    limites=obj.limitacoes
    f=prova_cadastral(caso,"custeio") or prova_cadastral(caso,"DRAA_PLANO_CUSTEIO")
    if f and f["origem"] in fontes and not any("mais de um valor" in limpo(l) for l in limites):
        t=f["texto"]
        anos=re.findall(r"(?m)^Exercício (?:consultado|do DRAA): (\d{4})\.",t)
        if (len(anos)==1 and set(re.findall(r"\b(?:19|20)\d{2}\b",caso["pergunta"]))==set(anos)
            and (t.startswith(ente+"\n") or t.startswith(ente+" · CNPJ ")) and anos[0] in texto and "patronal" in limpo(texto)
            and not re.search(r"suplementar|ativo|aposentado|pensionista",limpo(caso["pergunta"]))):
            por_plano=re.split(r"(?m)^Plano (Financeiro|Previdenciário)[ \t]*$",t)
            pares=list(zip(por_plano[1::2],por_plano[2::2]))
            def confere(p,bloco):
                valores=re.findall(r"(?m)^\s*Alíquota patronal total: ([\d.,]+%)",bloco)
                if len(valores)!=1:return False
                # Uma porcentagem de outro plano ou de um componente não comprova o total.
                return any("Plano "+p in l and "patronal total" in limpo(l) and anos[0] in l
                    and re.search(r"(?<![\d.,])"+re.escape(valores[0]),l) for l in texto.splitlines())
            if len(pares)==2 and {p for p,_ in pares}==set(PLANOS) and all(confere(p,v) for p,v in pares):
                def corrigir(l):
                    if re.fullmatch(r"(?:pendente de confirmacao · )?(?:divergencia|comparacao|confronto)(?: entre [a-z ]{2,55})?[: ·]+"
                        r"(?:nao (?:e possivel|se pode) (?:verificar|concluir|avaliar|comparar)|inconclusiv[ao]|pendente)"
                        r" (?:sem|por falta de) (?:os )?(?:dados|valores|percentuais) declarados e (?:a )?(?:legislacao|norma|aliquota legal)(?: aplicavel)?\.?",limpo(l)):
                        return "Divergência pendente de verificação. Falta comprovar a alíquota legal aplicável ao exercício."
                    return l
                texto="\n".join(corrigir(l) for l in texto.splitlines())
                limites=unicos(corrigir(l) for l in limites)
    texto,fontes=incluir_trechos(caso,texto,fontes)
    from .evidencias_134 import patronal,objeto_temporal
    ajustada=obj.model_copy(update=dict(resposta=texto,regime=regime,limitacoes=limites,fontes=unicos(fontes)))
    from .composicao_135 import patronal as compor_patronal,comparacao
    conciliada=objeto_temporal(caso,patronal(caso,ajustada))
    from .provas_138 import completar_cadastro
    return comparacao(caso,completar_cadastro(caso,compor_patronal(caso,conciliada)))

def contradicao(obj):
    """Bloqueio conservador de negativas explícitas no mesmo campo. Preservar lacunas jurídicas."""
    texto=obj.get("resposta","")
    for l in texto.splitlines():
        trecho=limpo(l)
        if re.search(r"\b(?:vigencia|legal|normativ\w*|cumprimento|suplementar|teto|limite|base de calculo|excecao)\b",trecho):continue
        neg=r"nao (?:(?:foi possivel|consigo|posso|pude) (?:consultar|confirmar|verificar|localizar|identificar)|(?:foi )?(?:localizad|confirmad|verificad|identificad)[ao])"
        if re.search(neg+r"[^·]* · .*?\d\s*%",trecho):return "A mesma linha nega a confirmação do dado e apresenta o percentual."
        if re.search(r"regime[^·]*"+neg+r"[^·]* · .*\b(?:rpps|rgps|rpc)\b",trecho):return "A proposta nega e identifica o regime no mesmo recorte."
    if re.search(r"\bsem (?:os )?dados declarados e (?:a )?(?:legislacao|norma)",limpo(texto)) and re.search(r"(?:patronal|taxa de administracao) declarad[ao][^\n]*\d\s*%",limpo(texto)):
        return "A conclusão alega ausência dos mesmos dados declarados que a proposta informa."
    return ""

def reter_incoerencia(registro,guarda,dados):
    if registro["status"]=="retida":return
    motivo=contradicao(registro["final"])
    if not motivo:return
    obj=RespostaPrevidenciaria(regime="A esclarecer",assunto="Fontes e limites de aplicação",
        resposta="Resposta retida por contradição na síntese. Os dados precisam de conferência.",
        fontes=[],limitacoes=[motivo])
    guarda["inconsistencia_131"]=motivo
    registro.update(status="retida",final=obj.model_dump(),alterada=True,entes_cartao_95=[])
    registro["pendencias"]=unicos([*registro.get("pendencias",[]),motivo])
    registro["eventos"][-1]["data_payload"].update(status="retida",fontes=[],alterada=True)
    dados["messages"]=[AIMessage(content=obj.model_dump_json())]

def numero_recusado(texto,extras):
    """Guardar somente formatos públicos curtos e posições. Omitir números livres e identificadores."""
    indicios=[]
    for m in re.finditer(r"[+-]?\d+(?:[.,]\d+)*%?",texto):
        if m[0] not in extras:continue
        antes=limpo(texto[max(0,m.start()-32):m.start()])
        valor=m[0]
        if re.fullmatch(r"(19|20)\d{2}",valor):tipo="ano"
        elif re.fullmatch(r"\d{1,2}(?:[.,]\d{1,4})?%",valor):tipo="percentual"
        elif re.search(r"\b(?:artigo|art\.?)$",antes) and re.fullmatch(r"\d{1,4}",valor):tipo="artigo"
        elif re.search(r"\b(?:item|plano|inciso)$",antes) and re.fullmatch(r"\d{1,2}",valor):tipo="item"
        else:tipo="número protegido"
        indicios.append(dict(tipo=tipo,posicao=m.start()+1,valor=valor if tipo!="número protegido" else "omitido"))
    return indicios[:6]

