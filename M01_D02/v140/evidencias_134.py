"""Controles locais do Supervisor. O material de origem permanece na trilha."""
import re
from decimal import Decimal
from .estabilidade_130 import limpo

def mesmo_objeto(normas,itens):
    """Unir somente pedidos complementares de pesquisa da mesma contribuição."""
    if len(normas)==1:return True
    if len(normas)!=2:return False
    recursos={i["resource"] for i in normas}
    if recursos=={"legislacao"}:
        # Pesquisa e comparação podem citar a mesma legislação. Exigir um par
        # de ações complementares também no cadastro e um recorte unívoco.
        acoes={i["action"] for i in normas}
        if acoes not in ({"pesquisar","comparar"},{"pesquisar","verificar"}):return False
        confronto=next(iter(acoes-{"pesquisar"}))
        cadastro=[i for i in itens if i["resource"]=="declaracao_previdenciaria"]
        if len(cadastro)!=2 or {i["action"] for i in cadastro}!={"consultar",confronto}:return False
        if confronto=="verificar":
            temas={limpo(i.get("filter_topic")) for i in normas+cadastro if i["action"]==confronto}
            if len(temas)!=1 or not re.search(r"\b(?:divergencia|confronto|comparacao)\b",next(iter(temas))):return False
        if any(not i.get("filter_entity") or i.get("filter_sources") or i.get("filter_law")
               or i.get("filter_article") or i.get("is_follow_up") for i in itens):return False
        from .autonomia_35 import local
        if len({limpo(local(i)[0]) for i in itens})!=1 or len({local(i)[1] for i in itens if local(i)[1]})>1:return False
        if not all(i.get("filter_period") for i in cadastro):return False
        if any(i.get(k) for i in itens for k in ("filter_group","filter_plan","filter_regime","tipo_calculo")):return False
    elif recursos!={"legislacao","dispositivo_legal"}:return False
    if any(i["action"] not in ("consultar","pesquisar","comparar","identificar","verificar") for i in normas):return False
    for k in ("filter_period","filter_group","filter_plan","filter_regime","filter_uf","filter_cnpj"):
        if len({limpo(i[k]) for i in itens if i.get(k)})>1:return False
    for i in itens:
        if i["resource"]=="ente_federativo":continue
        if i["resource"] not in {"legislacao","dispositivo_legal","declaracao_previdenciaria","dados_financeiros"}:return False
        t=limpo(i.get("filter_topic"))
        if not re.search(r"\bpatronal\b|contribuicao do ente\b",t):return False
        if re.search(r"suplementar|amortizacao|segurado|servidor|ativo|pensao|pensionista|aposentad|militar|beneficio|taxa de administracao",t):return False
    return True

def primeiro_cadastro(state):
    """Somente para um pedido explícito, restrito ao dado e à origem, com triagem autorizada."""
    from .autonomia_35 import vigentes,tentativas,local,pedido,restrito,API
    from .contexto_35 import valido
    itens=vigentes(state)
    g=state.get("guarda_28") or {}
    if (len(itens)!=1 or (state.get("correcao_21") or {}).get("ativa") or g.get("bloqueio")
        or g.get("esclarecimento_35") or g.get("entrada",{}).get("acao")!="permitir"):return
    i=itens[0]
    q,ls=tentativas(state["messages"])
    if ls or restrito(q,itens) or i["resource"]!="declaracao_previdenciaria" or i["action"]!="consultar":return
    if any(i.get(k) for k in ("filter_cnpj","filter_law","filter_article","filter_regime","tipo_calculo","is_follow_up")):return
    if limpo(i.get("filter_sources")) not in ("","draa","cadprev","draa cadprev"):return
    nome,uf=local(i)
    ano=str(i.get("filter_period") or "")
    p=limpo(q.text)
    if not valido(nome,uf) or not re.fullmatch(r"(?:19|20)\d{2}",ano):return
    if (not re.search(r"\b"+re.escape(limpo(nome))+r"\b",p) or set(re.findall(r"\d+",p))!={ano}
        or any(uf0!=limpo(uf) for uf0 in re.findall(r"/([a-z]{2})\b",p))):return
    if any(i.get(k) and limpo(i[k]) not in p for k in ("filter_plan","filter_group")):return
    if not all(s in p for s in ("draa","taxa de administracao","financeiro","previdenciario","plano","fonte")):return
    if not re.search(r"\b(?:apenas|somente) (?:o |os )?dados? cadastra(?:l|is)\b",p):return
    resto=p.replace(limpo(nome)," ").replace("/"+limpo(uf)," ")
    if set(re.findall("[a-z]+",resto))-set(("a o os as de do da dos das em no na nos nas qual quais e sao para por ao informe informar mostre diga traga consulte consultar quero preciso saber apenas somente segundo conforme fonte fontes dado dados cadastral cadastrais cadprev draa taxa administracao declarada declaradas valor valores percentual percentuais plano planos financeiro previdenciario ambos dois cada exercicio ano respectiva respectivo com sua suas seus respectivos").split()):return
    return pedido(API,dict(tipo_consulta="draa",ente=nome,uf=uf,categoria="Ente",exercicio=int(ano),
        fonte_draa="automatica",atualizar=False,data_referencia=""),"pedido cadastral simples · comparar se faltar evidência")

def totais(caso,origens):
    """Ler os três campos da mesma seção, jamais completar um plano com o outro."""
    from .conciliacao_131 import prova_cadastral,referencia_api
    from .ligacao_41 import contrato
    from .dominio_41 import planos_do_cabecalho
    rec="DRAA_PLANO_CUSTEIO"
    f=prova_cadastral(caso,rec)
    if not f or f["origem"] not in origens or f.get("recorte_parcial"):return
    t=f["texto"]
    d=contrato(t,f["origem"])
    if not d or d["ente"]!=caso.get("ente") or not referencia_api(f["origem"],rec,d["cnpj"],d["ano"]):return
    p=limpo(caso["pergunta"])
    if (set(re.findall(r"\b(?:19|20)\d{2}\b",p))!={d["ano"]} or "patronal" not in p
        or re.search(r"suplementar|amortizacao|servidor|aposentad|pensionista|militar|somente (?:o )?plano|apenas (?:o )?plano",p)):return
    if any("plano "+nome in p for nome in ("financeiro","previdenciario")) and not all(nome in p for nome in ("financeiro","previdenciario")):return
    if t.count("Exercício consultado:")!=1 or t.count(" · CNPJ ")!=1:return
    if not re.search(r"(?m)^Exercício consultado: \d{4}\. Categoria: (?:Todas|Ente)\.$",t):return
    if set(planos_do_cabecalho(t))!={"Financeiro","Previdenciário"}:return
    secoes=re.split(r"(?m)^Plano ([^\n]+)$",t.split("\nBase de cálculo do ente declarada")[0])
    linhas=[]
    for cab,bloco in zip(secoes[1::2],secoes[2::2]):
        vals=[]
        for chave in ("Alíquota patronal total","Componente — Ente Federativo","Componente — Taxa de Administração"):
            xs=[l.strip() for l in bloco.splitlines() if l.strip().startswith(chave+":")]
            if len(xs)!=1:return
            exp=r"([\d]+(?:[.,]\d+)?)%"+(r"(?: \(Ente Federativo - Total\))?" if not vals else "")
            m=re.fullmatch(exp,xs[0].split(": ",1)[-1])
            if not m:return
            vals.append(m[1])
        numeros=[Decimal(x.replace(",",".")) for x in vals]
        if any(not 0<=x<=100 for x in numeros) or numeros[0]!=sum(numeros[1:]):return
        for plano in cab.strip().split(" e "):
            linhas.append(f'Plano {plano} · {d["ano"]} · contribuição patronal total declarada de {vals[0]}% '
                          f'({vals[1]}% do ente e {vals[2]}% de taxa de administração).')
    return d["ano"],linhas

def patronal(caso,obj):
    if any("mais de um valor" in limpo(l) for l in obj.limitacoes):return obj
    pares=totais(caso,obj.fontes)
    if not pares:return obj
    ano,linhas=pares
    saida=[]
    for l in obj.resposta.splitlines():
        titulo,sep,corpo=l.partition(" · ")
        if (sep and re.fullmatch(r"(?:contribuicao |aliquota )?patronal(?: normal)?(?: declarad[ao])?(?: em | de | )?(?:"+ano+
                r")?: nao (?:foi possivel (?:consultar|confirmar|identificar|obter)(?: sem (?:acesso|consulta) (?:as? )?(?:declaracoes|fontes) oficiais)?|confirmad[ao]|localizad[ao])\.?",limpo(titulo))
            and ano in corpo and "patronal" in limpo(corpo) and not re.search(r"suplementar|vigencia|\blei\b|aposentad|servidor",limpo(corpo))
            and re.findall(r"\d+(?:[.,]\d+)?%",corpo)
            and set(re.findall(r"\d+(?:[.,]\d+)?%",corpo))==set(re.findall(r"\d+(?:[.,]\d+)?%"," ".join(linhas)))):
            saida.extend(linhas)
        elif (sep and limpo(titulo).startswith("legislacao correspondente: nao foi possivel localizar sem pesquisa em fontes oficiais")
              and re.search(r"\bnorma para a base de calculo\b",limpo(corpo))):
            saida.append("Referência da base de cálculo · "+corpo)
        elif (sep and re.fullmatch(r"divergencia: nao e possivel verificar sem comparar a declaracao de "+ano+
                r" com a legislacao aplicavel\.?",limpo(titulo)) and "divergencia" in limpo(corpo)):
            saida.append("Divergência · "+corpo)
        else:saida.append(l)
    return obj.model_copy(update={"resposta":"\n".join(saida)})

def objeto_temporal(caso,obj):
    """Corrigir a atribuição do período apenas com referência e trecho normativo únicos."""
    from .deliberacao_36 import admissivel
    if not caso.get("comparacao_taxa") or caso["comparacao_taxa"] not in obj.resposta:return obj
    fontes=[f for f in caso["fontes"].values() if f.get("papel")=="normas" and f.get("documento")
            and not f.get("recorte_parcial") and not f.get("corte_do_documento_95") and f.get("origem") in obj.fontes and admissivel(caso,f)]
    if len(fontes)!=1:return obj
    t=limpo(fontes[0]["texto"])
    if (not t or t not in limpo(obj.resposta) or re.search(r"\b(?:nao|salvo|exceto|revogad\w*)\b",t)
        or not re.search(r"% (?:do valor|da base) [^.;%]{1,220}relativ[oa] ao exercicio (?:financeiro )?anterior\b",t)):return obj
    arts=set(re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)\b",t))
    if len(arts)!=1:return obj
    if re.search(r"\b(?:percentual|aliquota) (?:declarad[oa] )?(?:deve se referir|se refere) ao exercicio (?:financeiro )?anterior",limpo(obj.resposta)):return obj
    limites=[]
    for l in obj.limitacoes:
        s=limpo(l)
        m=re.fullmatch(r"(?:falta (?:prova|confirmacao) de que |confirmar se )(?:o percentual|a aliquota) declarad[oa] se refere ao exercicio (?:financeiro )?anterior(?:, (?:como exige|conforme) o art(?:igo)?\.? (\d+(?:-[a-z])?))?\.?",s)
        if m and (not m[1] or m[1] in arts):
            l="O exercício anterior qualifica a base de cálculo. Falta comprovar o período dos valores efetivamente utilizados para a taxa."
        if l not in limites:limites.append(l)
    return obj.model_copy(update={"limitacoes":limites})

def alcance_distinto(s):
    # Uma menção ao artigo não converte dúvida sobre aplicação em falta de texto.
    if re.search(r"\b(?:nao (?:localiz|correspond|coincid|confere)|nao foi (?:encontrado|transcrito)|sem (?:prova|evidencia) do art|falta (?:prova|confirmacao) d[oa] art)",s):return False
    if re.search(r"\b(?:texto|trecho|redacao|passagem|transcricao|pagina|dispositivo|integra|inciso|caput|correspondencia|transcrit\w*|incomplet\w*|ausente|truncad\w*|diverg\w*|localizad\w*)\b",s):return False
    # Uma lacuna sobre a execução do cálculo não contesta a citação.
    # O artigo mencionado no contexto não pode ser o objeto da negativa.
    escopo=re.search(r"\b(?:falta (?:prova|comprovacao) d[eo]|sem prova d[eo]|nao (?:foi comprovado|se comprovou) o) (?:um )?calculo\b",s)
    if escopo:
        restante=s[escopo.end():].strip(" .")
        if re.search(r"\b(?:falta|nao|sem|ausencia|incert\w*|incompativel|erro|duvida|inconsisten\w*)\b",s[:escopo.start()]):return False
        return bool(re.fullmatch(r"(?:sobre|com|na|nessa|da|para|no|do) (?:[a-z]+ ){0,3}(?:base|periodo|exercicio)(?: (?:normativa|legal|de apuracao|efetivamente utilizad[ao]|anterior))?(?: e (?:desse |dessa |do |da |no |na )?(?:periodo|exercicio|base)(?: anterior)?)?",restante))
    # O período usado no cálculo pode estar sem prova mesmo com artigo transcrito.
    # Classificar o objeto da incerteza, sem depender da frase inteira do especialista.
    if re.search(r"\b(?:nao (?:comprova|confirma|demonstra|informa|identifica)|falta (?:comprovar|confirmar|demonstrar)) "
                 r"(?:o )?periodo (?:de (?:apuracao|calculo)|(?:efetivamente )?(?:usado|utilizado|considerado) (?:no calculo|na apuracao))\b",s):
        # Se houver duas lacunas, nunca ocultar uma contestação do texto ou da citação.
        return not re.search(r"\b(?:sem|falta|nao \w+)(?: [a-z]+){0,5} (?:art(?:igo)?\b|lei\b|norma\b|citacao\b)",s)
    return bool(re.search(r"(?:falta (?:prova|confirmacao) (?:d[ao] |de que a )(?:base\b|periodo\b|proporcionalidade\b|vigencia\b)|vigencia (?:juridica|aplicavel)|vigencia .{1,60}nao (?:foi|esta) (?:verificada|confirmada)|falta comprovar o periodo)",s))
