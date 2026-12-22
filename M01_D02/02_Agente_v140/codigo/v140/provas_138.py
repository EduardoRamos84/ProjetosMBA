"""Vínculos entre afirmações e leituras do turno. Sem consulta externa."""
import re
from urllib.parse import urlparse,parse_qs
from datetime import datetime
from .estabilidade_130 import limpo,local_valido

CACHE="SQLite local — origem API CADPREV"
REGIME="RPPS_REGIME_PREVIDENCIARIO"

def ressalva_do_calculo(s,corpo,artigos):
    """Uma dúvida exclusiva sobre execução não apaga uma transcrição literal."""
    if len(artigos)!=1:return False
    artigo=next(iter(artigos))
    if not re.search(r"«\s*art(?:igo)?\.?\s*"+re.escape(artigo)+r"\b[^»]+»",corpo):return False
    # Classificar o objeto da negativa e exigir a passagem no corpo.
    # Qualquer dúvida adicional sobre autoria, identificação ou teor conserva o veto.
    if re.search(r"\b(?:trecho|texto|transcri\w*|citacao|pagina|correspondencia|teor|redacao|inciso|caput|dispositivo|"
                 r"ausen\w*|incomplet\w*|duvid\w*|trunc\w*|incompativ\w*|diverg\w*|incert\w*|penden\w*|ilegivel|"
                 r"invalid\w*|omit\w*|contest\w*|contrad\w*|desconhecid\w*|errad\w*|localiz\w*|incorret\w*)\b",s):
        return False
    negativas=list(re.finditer(r"\b(?:nao|nem|nunca|sem|falt\w*)\b",s))
    if len(negativas)!=1:return False
    alvo=re.split(r"[;.!?]|\b(?:mas|enquanto|porem)\b",s[negativas[0].start():],maxsplit=1)[0].strip()
    return bool(re.fullmatch(
        r"(?:nao (?:comprova|confirma|demonstra|informa|identifica)|falta (?:confirmar|comprovar|verificar)|sem prova d[ao]) "
        r"(?:[ao] )?(?:base(?: de calculo)?|periodo(?: de apuracao)?|calculo) "
        r"(?:efetivamente |realmente )?(?:usad|utilizad|aplicad|adotad|realizad)[ao]"
        r"(?: (?:para|n[oa]) (?:o calculo d[ao] |a |o )?(?:taxa(?: de administracao)?|contribuicao|apuracao|calculo))?",alvo))


def cache_valido(a,b,t):
    if a.get("origem_draa")!=CACHE or a.get("fonte_draa")!="automatica" or b.get("fonte_draa")!="automatica":return False
    if a.get("atualizar") or a.get("proxima_csv"):return False
    carimbo=a.get("data_sucesso_draa") or ""
    if [x for x in t.splitlines() if x.startswith("Última consulta completa")]!=[carimbo]:return False
    if [x for x in t.splitlines() if x.startswith("Fonte consultada:")]!=["Fonte consultada: "+CACHE+"."]:return False
    try:dt=datetime.strptime(carimbo,"Última consulta completa à API para este ente e exercício: %d/%m/%Y %H:%M:%S %z.")
    except (TypeError,ValueError):return False
    return "Data da consulta: "+dt.strftime("%d/%m/%Y")+"." in t.splitlines()

def sequencia(lidas):
    """Distinguir o cache isolado e a releitura independente do CSV."""
    from .conciliacao_131 import API,CSV,meta
    if not lidas or any(m.name not in (API,CSV) for m in lidas):return False
    if any(meta(m).get(k) for m in lidas for k in ("recorte_parcial","corte_do_documento_95","aguarda_ente","retida_28","incidente_38")):return False
    cache=[m for m in lidas if m.name==API and meta(m).get("origem_draa")==CACHE]
    api=[m for m in lidas if m.name==API and m not in cache]
    csv=[m for m in lidas if m.name==CSV]
    if csv and lidas[-1] is not csv[0]:return False
    if cache and lidas[0] is not cache[0]:return False
    if len(cache)>1 or len(api)>1 or len(csv)>1:return False
    if len(lidas)==1:return bool(cache)
    if not csv or meta(csv[0]).get("chamada_api_combinada"):return False
    c=meta(csv[0])
    if not c.get("quadro_csv"):return False
    if not api:return bool(cache)
    a=meta(api[0])
    prox=a.get("proxima_csv") or {}
    e=c.get("ente") or {}
    if not (a.get("origem_draa")=="API CADPREV" and a.get("quadro_api")):return False
    if not prox:return a.get("fonte_draa") in ("api","automatica")
    return bool(isinstance(prox,dict) and a.get("fonte_draa")=="comparar" and not prox.get("data_referencia")
                and all(prox.get(k)==c.get(k) for k in ("exercicio","categoria"))
                and all(not prox.get(k) or prox[k]==e.get(dest) for k,dest in (("ente","municipio"),("uf","uf"))))


def origem_certa(f,cnpj):
    if not f.startswith("API CADPREV — https://apicadprev.trabalho.gov.br/"+REGIME+"?"):return False
    u=urlparse(f.partition(" — ")[2])
    return not u.fragment and parse_qs(u.query,keep_blank_values=True).get("nr_cnpj_entidade")==[cnpj]

def origens_regime(m,refs,t):
    """A identificação do ente fica disponível em sua própria leitura."""
    a=m.artifact if isinstance(m.artifact,dict) else {}
    if not t.startswith("O regime de "):
        if a.get("tipo_consulta")=="draa" and " · CNPJ " in t.split("\n",1)[0]:
            # No quadro do DRAA, a identificação do ente não atesta os valores de custeio.
            from .conciliacao_131 import referencia_api
            e=a.get("ente") or {}
            if not local_valido(e) or not a.get("exercicio"):return []
            fontes=[f for f in refs if f in (a.get("fontes") or []) and any(
                referencia_api(f,r,e["cnpj"],a["exercicio"]) for r in
                ("DRAA_PLANO_CUSTEIO","DRAA_BASE_CALCULO_ENTE","DRAA_ENCAMINHAMENTO"))]
            if fontes:return fontes
        return refs
    e=a.get("ente") or {}
    if m.status!="success" or not local_valido(e) or any(a.get(k) for k in ("erro","retida_28","sem_evidencia","opcoes","recorte_parcial","so_pista")):return []
    if not t.startswith("O regime de "+e["municipio"]+"/"+e["uf"]+" é "):return []
    if "Fonte consultada: API CADPREV ("+REGIME+")." not in t.splitlines():return []
    diretas=[f for f in refs if f in (a.get("fontes") or []) and origem_certa(f,e["cnpj"])]
    return diretas if len(diretas)==1 else []


def regime_literal(state,item,*,rotina=False):
    """Distinguir identificação municipal de informação do regime no retorno da API."""
    from . import conciliacao_131 as cc
    from .supervisao import ler_resposta
    from .estabilidade_130 import mesmo
    g=state["guarda_28"]
    if (g.get("bloqueio") or g.get("esclarecimento_35") or g.get("entrada",{}).get("acao")!="permitir"
        or (state.get("correcao_21") or {}).get("ativa")):return
    if any(v for k,v in item.items() if k not in {"action","resource","filter_topic","filter_entity","filter_uf"}):return
    temas=("regime","regime previdenciario")
    if rotina:temas+=("regime cadastrado","regime previdenciario cadastrado")
    if limpo(item.get("filter_topic")) not in temas:return
    nome,uf=cc.local(item)
    if not nome or (not uf and not rotina):return
    ms=state["messages"]
    atual=ms[max(i for i,m in enumerate(ms) if isinstance(m,cc.HumanMessage)):]
    inicio=r"qual (?:e )?(?:o )?" if rotina else r"qual (?:e )?o "
    sem_uf=not uf
    if rotina:
        from .autonomia_35 import vigentes, restrito
        ancora=g.get("ancora_37") or {}
        if (vigentes(state)!=[item] or restrito(atual[0],[item]) or g.get("destino_humano")
                or ancora.get("risco")!="rotina" or ancora.get("proposicao")
                or ancora.get("pedido")!=atual[0].id):return
    if sem_uf:
        # A resolução sem UF exige identificação inequívoca e a mesma chave na consulta seguinte.
        ids_ente=[m for m in atual if isinstance(m,cc.ToolMessage) and m.name=="identificar_municipio"]
        if len(ids_ente)!=1 or not local_valido(cc.meta(ids_ente[0]).get("ente")):return
        uf=cc.meta(ids_ente[0])["ente"]["uf"]
    if not re.fullmatch(inicio+r"regime(?: previdenciario)? (?:de |do |da )?(?:municipio de )?"
                        +re.escape(limpo(nome))+r"(?:/"+re.escape(limpo(uf))+r")?[?.]?",limpo(atual[0].text)):return
    lidas=[m for m in atual if isinstance(m,cc.ToolMessage)]
    if [m.name for m in lidas] not in ([cc.API],["identificar_municipio",cc.API]):return
    comandos=[c for m in atual if isinstance(m,cc.AIMessage) for c in m.tool_calls]
    ids=[m.tool_call_id for m in lidas]
    if not all(ids) or len(set(ids))!=len(ids) or ids!=[c["id"] for c in comandos]:return
    for m,c in zip(lidas,comandos):
        a=cc.meta(m)
        e=a.get("ente")
        if (m.status!="success" or c["name"]!=m.name or not mesmo(e,nome,uf)
            or any(a.get(k) for k in ("erro","sem_evidencia","retida_28","opcoes","aguarda_ente",
                "so_pista","recorte_parcial","corte_do_documento_95","incidente_38"))):return
        b=c["args"]
        if limpo(b.get("ente") or b.get("municipio"))!=limpo(nome):return
        if b.get("uf")!=uf and not (sem_uf and m.name=="identificar_municipio" and not b.get("uf")):return
    if len({cc.meta(m)["ente"]["cnpj"] for m in lidas})!=1:return
    if b.get("tipo_consulta")!="regime" or b.get("data_referencia") or b.get("exercicio"):return
    obj=ler_resposta(m.text)
    if not obj or obj.regime not in ("RPPS","RGPS","RPC") or obj.limitacoes:return
    titulo="O regime de "+e["municipio"]+"/"+e["uf"]+" é "+obj.regime+"."
    if obj.resposta.splitlines()[:1]!=[titulo]:return
    if set(re.findall(r"\b(?:RPPS|RGPS|RPC)\b",obj.resposta))!={obj.regime}:return
    refs=origens_regime(m,obj.fontes,obj.resposta)
    if not refs:return
    return cc.AIMessage(content=obj.model_copy(update=dict(fontes=refs)).model_dump_json(),
                        response_metadata={"extrato_131":ids,"campo_138":"regime cadastrado",
                            **({"memoria_turno_26":{"ente":e,"tema":"regime"}} if rotina else {})})


def pendencia_cadastral(linha,ano):
    """Reconhecer somente negativas isoladas de disponibilidade do campo."""
    s=limpo(linha)
    s=re.sub(r"^pendente de confirmacao\s*[·-]?\s*","",s)
    if re.fullmatch(r"regime(?: previdenciario)?: nao (?:consigo confirmar|foi possivel confirmar|confirmado)"
                    r"(?: sem consulta a fontes oficiais(?: atualizadas)?)?\.?",s):return "regime"
    if re.fullmatch(r"contribuicao patronal(?: declarada)?(?: em "+ano+r")?: nao (?:localizada|confirmada)"
                    r"(?: nesta conversa)?(?:; e necessario consultar a declaracao oficial(?: do municipio ou do rpps)?)?\.?",s):
        return "patronal"


def completar_cadastro(caso,obj):
    """Reconstruir só os itens de cadastro provados. A referência no DRAA não atesta vigência."""
    from . import composicao_135 as cp, conciliacao_131 as cc
    from .padroes_41 import executar
    q=limpo(caso.get("pergunta"))
    if not all(s in q for s in ("regime","patronal")) or not re.search(r"legisla|norma|lei\b",q):return obj
    if re.search(r"militar|suplementar|amortiza|beneficio|historico|exclusiv|exceto|apenas|somente",q):return obj
    if not re.search(r"diverg|compatib|compar|confront",q):return obj
    par=cp.vincular(caso)
    reg=cc.prova_cadastral(caso,REGIME)
    if not par or not reg or reg.get("recorte_parcial"):return obj
    f,b,d=par
    if not origem_certa(reg["origem"],d["cnpj"]):return obj
    if not reg["texto"].startswith("O regime de "+d["ente"]+" é RPPS.\n") or obj.regime not in ("RPPS","A esclarecer"):return obj
    if re.search(r"\b(?:RGPS|RPC)\b",reg["texto"]+" "+obj.resposta):return obj
    totais=cp.totais(caso,[f["origem"]])
    if not totais:return obj
    ano,linhas=totais
    if len(linhas)!=2 or not all(sum(l.startswith("Plano "+p+" ·") for l in linhas)==1 for p in cc.PLANOS):return obj
    corpo=obj.resposta.splitlines()
    campos={pendencia_cadastral(x,ano) for x in [*corpo,*obj.limitacoes]}-{None}
    if not campos or any(re.search(r"mais de um valor|conflito|incompativ|valores divergentes",limpo(x))
                         for x in obj.limitacoes):return obj
    if any("%" in l and l not in linhas for l in corpo if "patronal" in limpo(l)):return obj
    corpo=[l for l in corpo if not pendencia_cadastral(l,ano)]
    inicio=[]
    if "regime" in campos:
        inicio=[reg["texto"].splitlines()[0],*[l for l in reg["texto"].splitlines() if l.startswith("RPPS desde ")]]
    if "patronal" in campos:
        inicio+=["Contribuição patronal declarada · API CADPREV · DRAA "+ano,*linhas]
    avisos=[x for x in obj.limitacoes if not pendencia_cadastral(x,ano)]
    if not any(x.get("papel")=="normas" for x in caso["fontes"].values()):
        alvo=executar(d)["alvo"]
        if alvo:
            # Uma referência cadastrada não equivale a ter lido o ato.
            # Separar os objetos para que a incerteza sobre a regra não negue o cadastro.
            avisos=separar_referencia(avisos,alvo)
            corpo=[re.sub(r"^Legislação correspondente: não identificada sem acesso às fontes oficiais\. · (?=O DRAA )","",l) for l in corpo]
            if not any("base de cálculo" in l.lower() for l in corpo):
                inicio.append("Referência declarada para a base do ente · "+alvo["norma"]+", art. "+alvo["artigo"]+".")
        if not any("vigencia" in limpo(x) for x in avisos):
            avisos.append("Falta comprovar a regra de custeio vigente em "+ano+" para avaliar eventual divergência.")
    refs=[reg["origem"],f["origem"],b["origem"]]
    refs.extend(x for x in obj.fontes if not x.startswith(("IBGE — ","SICONFI — ")) and "/DRAA_ENCAMINHAMENTO?" not in x)
    return obj.model_copy(update=dict(resposta="\n".join(cc.unicos(inicio+corpo)),regime="RPPS",
                                      fontes=cc.unicos(refs),limitacoes=cc.unicos(avisos)))


def separar_referencia(avisos,alvo):
    """Preservar o teor das duas orações, distinguindo base declarada e regra de custeio."""
    partes=[]
    lei=re.search(r"(\d+/\d{4})$",alvo["norma"])
    for aviso in avisos:
        a,sep,b=aviso.partition("; ")
        # A abreviação de artigo contém ponto. Usar o final da oração de cadastro.
        dado,sep2,resto=b.partition("base de cálculo.")
        if (sep and sep2 and lei and re.search(r"\baliquotas?\b",limpo(a)) and "vigencia" in limpo(a)
            and not re.search(r"\bart(?:igo)?\b",limpo(a))
            and re.fullmatch(r"(?:a )?(?:lc|lei complementar) (?:n[oº]?\.? )?"+re.escape(lei[1])
                    +r", art(?:igo)?\.? "+re.escape(alvo["artigo"])+r",? e indicada apenas como norma declarada para a",limpo(dado))):
            partes.extend([a+". "+resto.strip(),b[0].upper()+dado[1:]+sep2])
        else:partes.append(aviso)
    return partes


def revisar_omissoes(obj,provas,citadas,pergunta):
    """Após integração literal, só retirar negativas de campos que a revisão de fato comprovou."""
    from . import composicao_135 as cp, conciliacao_131 as cc
    if not all(x in limpo(pergunta) for x in ("patronal","regime")):return obj
    if any(re.search(r"valores divergentes|incompativ|conflito|mais de um valor",limpo(l)) for l in obj.limitacoes):return obj
    fontes={k:f for k,f in provas.items() if f.get("papel")=="cadastro"}
    entes={f.get("ente") for f in fontes.values()}
    if len(entes)!=1 or not all(entes) or not citadas or not set(citadas)<=set(fontes):return obj
    if any(f.get("recorte_parcial") or not f.get("leitura") for f in fontes.values()):return obj
    caso=dict(ente=next(iter(entes)),pergunta=pergunta,fontes=fontes,
              escopo_36=dict(leituras=[f["leitura"] for f in fontes.values()],autorizados=list(entes)))
    par=cp.vincular(caso)
    reg=cc.prova_cadastral(caso,REGIME)
    if not par or not reg:return obj
    f,b,d=par
    if not origem_certa(reg["origem"],d["cnpj"]):return obj
    totais=cp.totais(caso,[f["origem"]])
    if not totais:return obj
    ano,linhas=totais
    if len(linhas)!=2 or obj.regime not in ("RPPS","A esclarecer"):return obj
    prova_regime=reg["texto"].splitlines()[0]
    if prova_regime!="O regime de "+d["ente"]+" é RPPS.":return obj
    confirmadas=set()
    origens={fontes[k]["origem"] for k in citadas} & set(obj.fontes)
    if (reg["origem"] in origens and prova_regime in obj.resposta
        and not re.search(r"\b(?:RGPS|RPC)\b",obj.resposta)):confirmadas.add("regime")
    if f["origem"] in origens:
        # Uma alíquota isolada nunca basta para confirmar dois planos.
        # totais() validou os dois planos, a soma e o exercício. O DRAA pode
        # registrar os dois planos na mesma seção ou em seções separadas.
        cabecalhos=re.findall(r"(?m)^(Plano [^\n]+)\n[ \t]*(Alíquota patronal total: [\d.,]+%)",f["texto"])
        inteiro=" ".join(f["texto"].split())
        citacoes=[" ".join(t.split()) for t in re.findall(r"«([^»]+)»",obj.resposta)]
        if cabecalhos and all(any(cab+" "+valor in texto and texto in inteiro
                                for texto in citacoes) for cab,valor in cabecalhos):
            confirmadas.add("patronal")
    if not confirmadas:return obj
    manter=lambda l:pendencia_cadastral(l,ano) not in confirmadas
    return obj.model_copy(update=dict(limitacoes=[l for l in obj.limitacoes if manter(l)],
        resposta="\n".join(l for l in obj.resposta.splitlines() if manter(l))))


def pendencia_normativa(pergunta,avisos):
    """O cadastro pode estar completo e a comparação jurídica ainda estar em aberto."""
    q=limpo(pergunta)
    if not re.search(r"\b(?:vigencia|vigente|legislacao|lei|norma)\b",q):return False
    if not re.search(r"\b(?:declarad\w*|draa|patronal)\b",q):return False
    if not re.search(r"\b(?:compar\w*|diverg\w*|confront\w*|cumprimento|verifique|confira)\b",q):return False
    for aviso in avisos:
        s=limpo(aviso)
        if re.search(r"\b(?:falta (?:comprovar|confirmar|verificar) a (?:vigencia|regra de custeio)"
                     r"|nao (?:ha prova|foi recebido o texto) da legislacao"
                     r"|vigencia(?: juridica)?\b[^.;]{0,65}\bnao (?:foi|esta) (?:comprovada|verificada|confirmada)"
                     r"|sem (?:a )?regra legal\b)",s):
            return True
    return False
