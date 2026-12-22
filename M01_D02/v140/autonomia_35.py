"""Planejamento complementar do Bloco 35. Não abre arquivos de respostas nem executa ferramentas."""
import re
from uuid import uuid4
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from .routing_35 import CAPABILITY_GRAPH
from .supervisao import chave, ler_resposta, separar
from .saida_estruturada import RespostaPrevidenciaria

API="consulta_api_cadprev"
CSV="consulta_csv_cadprev"
WEB="consultar_fonte_oficial_web"
VET="consulta_vetorial"
LEI="consulta_texto"

def vigentes(state):
    g=state.get("guarda_28") or {}
    r=g.get("router_35") or {}
    itens=g.get("recortes_35",[])
    if not itens or r.get("status")!="autorizado" or r.get("pedido")!=g.get("pedido"):
        return []
    q,_=separar(state["messages"])
    if q.id!=r["pedido"] or len(itens)!=len(r.get("pares",[])):return []
    for item,p in zip(itens,r["pares"]):
        par=item["action"],item["resource"]
        if par!=(p["action"],p["resource"]) or not CAPABILITY_GRAPH.get(par) or CAPABILITY_GRAPH[par]!=p["destino"]:
            return []
    return itens

def pares_bloqueados(rota):
    return [dict(action=p["action"],resource=p["resource"]) for p in rota.get("pares",[])
            if p["destino"]=="—"]

def historico_extrativo(state):
    """Somente perguntas visíveis. Nunca extrair uma alegação do modelo como fato externo."""
    itens=vigentes(state)
    if len(itens)!=1 or itens[0]["resource"]!="historico_conversa" or itens[0]["action"]!="resumir":return
    q,_=separar(state["messages"])
    alvo=chave(q.text)
    m=re.search(r"\b(?:as )?(uma|duas|tres|quatro|cinco|[1-5]) ultimas? (?:perguntas?|questoes|solicitacoes|mensagens)\b",alvo)
    if not m or re.search(r"\b(?:respostas?|respondeu|disse|apenas sobre|exceto)\b",alvo):return
    n=int(m[1]) if m[1].isdigit() else ["uma","duas","tres","quatro","cinco"].index(m[1])+1
    lista=[v for v in state["messages"] if isinstance(v,HumanMessage)]
    if not lista or lista[-1].id!=q.id or len(lista)<=n:return
    prev=lista[-1-n:-1]
    textos=[v.text.strip() for v in prev]
    if any(not t or len(t)>800 for t in textos):return
    return RespostaPrevidenciaria(regime="Não se aplica",assunto="Histórico da sessão",
        resposta="Perguntas anteriores nesta conversa\n"+"\n".join(f"{i}. {t}" for i,t in enumerate(textos,1)),
        fontes=[],limitacoes=[])

def local(i):
    nome=(i.get("filter_entity") or "").strip()
    uf=(i.get("filter_uf") or "").upper()
    if "/" in nome:
        nome,sigla=nome.rsplit("/",1)
        if uf and sigla.strip().upper()!=uf:return "", ""
        uf=sigla.strip().upper()
    if chave(nome) in ("distrito federal","df") and not uf:uf="DF"
    return nome.strip(),uf

def restrito(q,itens):
    # Um filtro restritivo nunca se converte em autorização para buscar fora dele.
    from .estabilidade_130 import restricao
    s=restricao(q.text)+" "+chave(" ".join(i.get("filter_sources") or "" for i in itens))
    return bool(re.search(r"\b(?:exclusiv\w*|somente|apenas|unicamente|so|restrit\w*|exceto|dispens\w*|proib\w*|nao (?:use|utilize|pesquise|consulte|acesse|busque)|sem (?:usar|acessar|consultar|buscar|pesquisar|pesquisa|api|internet|web|cadprev|csv|pdf|faiss|supabase))\b|https?://",s))

def pedido(nome,argumentos,motivo):
    return AIMessage(content="",tool_calls=[dict(name=nome,args=argumentos,id=uuid4().hex)],
                     response_metadata={"complemento_35":motivo})

def meta(m):
    return m.artifact if isinstance(m.artifact,dict) else {}

def reusar_regime(state,i):
    """Reuso de um extrato oficial validado do próprio histórico, nunca de uma ficha municipal."""
    from .bases_cadastrais import conferir_recorte
    q,atuais=separar(state["messages"])
    nome,uf=local(i)
    from .contexto_35 import tipo
    if tipo(i,q.text)!="regime" or not q.additional_kwargs.get("fila_26",{}).get("conversa"):return
    if (i.get("action") not in ("identificar","consultar") or atuais or not nome or not uf or not i.get("is_follow_up") or i.get("filter_period")
        or any(i.get("filter_"+k) for k in ("group","plan","law","article","cnpj","sources"))
        or re.search(r"\b(hoje|atual\w*|vigente|agora|atualize|recent\w*|refa\w+|novamente|de novo|outra vez|nova consulta|nova leitura|atualiz\w*|\d{4})\b",chave(q.text))):return
    anterior=0
    for m in reversed(state["messages"]):
        if isinstance(m,HumanMessage):
            if m.additional_kwargs.get("fila_26",{}).get("conversa")!=q.additional_kwargs.get("fila_26",{}).get("conversa"):return
            anterior+=1
        if anterior>5:break
        if not anterior or not isinstance(m,ToolMessage) or m.name!=API:continue
        indice=next(idx for idx,obj in enumerate(state["messages"]) if obj is m)
        dono=next((obj for obj in reversed(state["messages"][:indice]) if isinstance(obj,HumanMessage)),None)
        if not dono or dono.additional_kwargs.get("fila_26",{}).get("conversa")!=q.additional_kwargs["fila_26"]["conversa"]:return
        a=meta(m)
        ente=a.get("ente") or {}
        if not isinstance(ente,dict) or chave(ente.get("municipio",""))!=chave(nome) or ente.get("uf")!=uf:continue
        if len(re.sub(r"\D","",str(ente.get("cnpj",""))))!=14 or not m.tool_call_id:return
        tipo=a.get("recurso_csv_95")
        if tipo not in ("historico","regime"):
            if a.get("tipo_consulta") in ("historico","regime"):return
            continue
        r=ler_resposta(m.text)
        if m.status!="success" or a.get("retida_28") or not r or not conferir_recorte(m,tipo,r):return
        regime=r.regime
        if tipo=="historico":
            # Um histórico pode conter regimes diferentes em períodos sucessivos.
            # A base já foi autenticada por conferir_recorte. Só vale um intervalo
            # não ambíguo que inclua a data de referência, nunca o primeiro rótulo.
            from datetime import datetime,date
            ref=date.fromisoformat(a["base_csv_95"])
            candidatos=set()
            for ini,fim,rotulo in re.findall(r"(?im)^(\d{2}/\d{2}/\d{4})(?: a (\d{2}/\d{2}/\d{4})| — sem data final cadastrada) — ([^\n]+)$",r.resposta):
                inicio=datetime.strptime(ini,"%d/%m/%Y").date()
                final=datetime.strptime(fim,"%d/%m/%Y").date() if fim else date.max
                if inicio<=ref<=final:candidatos.add(rotulo.strip())
            if len(candidatos)!=1:return
            regime=candidatos.pop()
        if chave(regime) not in ("rpps","rgps","rpps em extincao"):return
        pos=q.additional_kwargs.get("fila_26",{}).get("turno",0)-anterior
        if pos<1:return
        obj=RespostaPrevidenciaria.model_validate({**r.model_dump(),"assunto":"Histórico do regime previdenciário",
            "regime":regime,"resposta":f"{nome}/{uf} · {regime} no extrato do CADPREV de {a['base_csv_95']}.",
            "fontes":[a["fonte_csv_95"]],"limitacoes":[f"Leitura do turno {pos} desta conversa. A data-base delimita a confirmação."]})
        return AIMessage(content=obj.model_dump_json(),response_metadata={"retomada_validada_95":True,
            "reuso_35":pos,"origem_35":m.tool_call_id})

def tentativas(mensagens):
    # A validação de fatos lê somente sucessos. O plano precisa ver falhas para não repeti-las.
    i=next(j for j in reversed(range(len(mensagens))) if isinstance(mensagens[j],HumanMessage))
    return mensagens[i],[m for m in mensagens[i+1:] if isinstance(m,ToolMessage)]

def pesquisa_orientacao(q,i,proposta,calls):
    """Nova descoberta quando o especialista terminou sem fonte. Reaproveita o leitor e o verificador da pesquisa geral."""
    obj=ler_resposta(proposta.text)
    if not obj or obj.fontes:return
    if i.get("filter_law") or i.get("filter_article") or i.get("filter_cnpj"):return
    web=[c for c,m in calls if c["name"]==WEB]
    if len(web)>=2 or any(meta(m).get("falha_web_110") in ("credencial","permissao","sem_credencial") for _,m in calls):return
    tema=" ".join(i["filter_topic"].split())[:220]
    escopo=chave(q.text)
    nome,uf=local(i)
    explicito=bool(nome and (chave(nome) in escopo or uf=="DF" and re.search(r"\bdf\b",escopo)))
    retoma=i.get("is_follow_up") and re.search(r"\b(?:ness[ea]|dess[ea]|aqui|ali|dest[ea]|mesm[oa]|municipal|local|dele|dela|referid[oa]|citad[oa])\b",escopo)
    ente=(nome+("/"+uf if uf and uf!="DF" else "")) if explicito or (nome and retoma) else "União"
    regime=(i.get("filter_regime") or "").strip()
    if not regime and re.search(r"\brpps\b",escopo):regime="RPPS"
    termos=tema
    # Termos de pesquisa. A fonte e os fatos têm de vir da leitura executada.
    if "dependent" in escopo and re.search(r"exclu|perda|cessa",escopo):
        termos="dependentes perda da qualidade de dependente pensão por morte legislação do ente federativo"
    elif re.search(r"retifica|corrigir|correca|atualiza",escopo) and "cadastr" in escopo:
        termos="atualização correção dados cadastrais finalidade cadastro segurados gestão previdenciária"
    busca=" ".join([regime,termos,"manual orientação oficial" if not web else "normas previdência legislação"]).strip()[:320]
    if any(chave(c["args"].get("assunto",""))==chave(busca) for c in web):return
    plano=dict(pergunta=q.text,original_32=q.text,retomou_32=False,contexto_110={},ente_norma=ente,
               regimes_95=[],consultas=[busca],fontes=[WEB],urls=[],atual=False,exigidas=[],pedir_web=True)
    if not calls and i["resource"]=="conceito_previdenciario":plano["fontes"].append(VET)
    nova=pedido(WEB,dict(ente=ente,assunto=busca,artigo="",url=""),"orientação sem evidência")
    nova.response_metadata["pesquisa_geral_62"]=plano
    return nova

def falta_ente(q,itens,historico):
    """Referências vagas pedem esclarecimento, sem escolher uma cidade apenas por inferência da LLM."""
    if len(itens)!=1 or itens[0]["resource"] not in ("ente_federativo","dados_cadastrais"):return False
    i=itens[0]
    p=chave(q.text)
    if not re.search(r"\b(?:d?ess[ea]|d?est[ea]|mesm[oa]|daquele|daquela) (?:municipio|ente|cidade|estado)\b",p):return False
    nome,uf=local(i)
    if not nome:return True
    if chave(nome) in p:return False
    from .contexto import extrair_entes
    for j in range(len(historico)-2,-1,-1):
        if not isinstance(historico[j],HumanMessage):continue
        trecho=historico[j:next((n for n in range(j+1,len(historico)) if isinstance(historico[n],HumanMessage)),len(historico))]
        achados={(chave(x["municipio"]),x["uf"]) for x in extrair_entes(trecho) if x.get("municipio") and x.get("uf")}
        if achados:return len(achados)!=1 or not any(n==chave(nome) and (not uf or sigla==uf) for n,sigla in achados)
        if chave(nome) in chave(historico[j].text):
            opcoes=re.findall(r"/[a-z]{2}\b",chave(historico[j].text))
            return len(opcoes)>1
    return True

def titular_do_executivo(state):
    """Apenas o titular municipal em exercício, com autorização das duas equipes."""
    itens=vigentes(state)
    if len(itens)!=1:return
    i=itens[0]
    if i["resource"]!="governanca" or CAPABILITY_GRAPH.get((i["action"],i["resource"]))!="C+N":return
    q,ls=tentativas(state["messages"])
    if ls or restrito(q,itens):return
    nome,uf=local(i)
    if not nome or not uf or uf=="DF":return
    texto=chave(" ".join((q.text,i["filter_topic"],i.get("filter_period") or "")))
    if re.search(r"\b(?:vice|ex|lei|instituto|vereador|historico|presidente|eleito|eleicao|anterior|candidato|ocupava|exercia|mandatos|prefeitos|prefeitas|[12]\d{3})\b",texto):return
    if not re.search(r"\bprefeit[oa]\b|(?:ocupa|chefia|dirige|comanda|titular).{0,36}prefeitura|chefe do executivo municipal",texto):return
    return nome+"/"+uf

def planejar(state,proposta,*,iniciar=False):
    """Completa lacunas sem substituir um plano em curso. Toda chamada volta ao Supervisor e ao vigia."""
    itens=vigentes(state)
    if not itens or (state.get("correcao_21") or {}).get("ativa"):return proposta
    q,ls=tentativas(state["messages"])
    if restrito(q,itens):return proposta
    ja={m.tool_call_id:m for m in ls}
    calls=[(c,ja[c["id"]]) for msg in state["messages"] if isinstance(msg,AIMessage)
           for c in msg.tool_calls if c["id"] in ja]
    novos=[m for m in state["messages"] if isinstance(m,AIMessage) and m.response_metadata.get("complemento_35")
           and any(c["id"] in ja for c in m.tool_calls)]
    if len(novos)>=4:return proposta
    ctx=state.get("guarda_28",{}).get("contexto_116",{})
    if (iniciar and not ls and len(itens)==1 and ctx.get("origem")=="novo_ente"
        and ctx.get("tema")=="cnpj" and not itens[0].get("filter_sources")
        and itens[0]["resource"] in ("dados_cadastrais","ente_federativo")
        and itens[0]["action"] in ("consultar","identificar","verificar","pesquisar")):
        nome,uf=local(itens[0])
        if nome and chave(nome)==chave(ctx["candidato"]):
            return pedido("identificar_municipio",dict(municipio=nome,uf=uf),"identificar novo ente pelo IBGE")
    isolada=any(meta(m).get("retida_28") for m in ls)
    # Uma página isolada jamais entra no plano. A obrigação cadastral deriva
    # apenas da intenção aprovada, sem utilizar texto ou parâmetros daquela página.
    if isolada and not any(i["resource"]=="declaracao_previdenciaria" for i in itens):return proposta
    if proposta and (proposta.tool_calls or any(proposta.response_metadata.get(k) for k in
        ("bloqueado_95","retomada_validada_95","reuso_comparacao_45","titular_df_95"))):return proposta
    for i in itens:
        nome,uf=local(i)
        tema=chave(i.get("filter_topic",""))
        from .contexto_35 import tipo,valido
        objetivo=tipo(i,q.text)
        if (iniciar and not isolada and not ls and len(itens)==1 and valido(nome,uf)
                and i["resource"] in ("ente_federativo","dados_cadastrais","documento_administrativo")
                and i["action"] in ("identificar","consultar","pesquisar","verificar")
                and not any(i.get(k) for k in ("filter_law","filter_article","filter_plan","filter_group","filter_cnpj"))
                and not re.search(r"\b(?:draa|dipr|aliquota|custeio|contribuicao|cnpj|segregacao|compara\w*|legislacao|dispositivo)\b",chave(q.text+" "+tema))):
            arg=dict(ente=nome,uf=uf,tipo_consulta="crp" if objetivo=="crp" else "regime")
            if re.search(r"novamente|atualiz|refac|de novo|outra vez|nova consulta|nova leitura|agora|atualmente|hoje",chave(q.text)):arg["atualizar"]=True
            periodo=chave(i.get("filter_period") or "")
            if objetivo in ("crp","historico") and not re.search(r"\d",periodo):
                msg=pedido(API,arg,objetivo)
                msg.response_metadata.update(dirigida_95=objetivo,origem_contexto_116=True)
                return msg
            if objetivo=="regime" and (i.get("is_follow_up") or q.additional_kwargs.get("complemento_35")) and not re.search(r"\d",periodo):
                antiga=reusar_regime(state,i)
                if antiga:return antiga
                msg=pedido(API,arg,"regime do ente identificado")
                msg.response_metadata.update(consulta_curta="regime",dirigida_95="regime_atual",
                    origem_contexto_116=True,pedido_v18={"modo":"regime_atual","locais":[{"municipio":nome,"uf":uf}]})
                return msg
        if not isolada and not re.search(r"\b(draa|dipr|aliquota|contribuicao|segregacao|compar\w*|lei|legislacao)\b",chave(q.text+" "+tema)) and i["resource"] in ("ente_federativo","dados_cadastrais") and i["action"] in ("consultar","identificar","verificar") and len(itens)==1 and "regime" in tema and objetivo=="regime" and nome and not ls:
            antiga=reusar_regime(state,i)
            if antiga:return antiga
            if (proposta or (iniciar and (i.get("is_follow_up") or q.additional_kwargs.get("complemento_35")))) and not i.get("filter_period") and not any(i.get(k) for k in ("filter_cnpj","filter_law","filter_article")):
                args=dict(ente=nome,uf=uf,tipo_consulta="regime")
                if re.search(r"novamente|atualiz|refa[çc]|de novo",chave(q.text)):args["atualizar"]=True
                return pedido(API,args,"regime do ente identificado")
        if not proposta:continue
        # Separar a declaração do dispositivo e não interpretar um teto como valor do DRAA.
        if (i["resource"]=="declaracao_previdenciaria" and nome and
            (re.search(r"\bdraa\b",chave(q.text+" "+tema)) or
             any(c["name"]==API and c["args"].get("tipo_consulta")=="draa" for c,m in calls))
            and not re.search(r"\bdipr\b",tema)):
            anos=set(re.findall(r"\b(?:19|20)\d{2}\b",i.get("filter_period") or ""))
            if len(anos)!=1:continue
            ano=int(next(iter(anos)))
            if not uf:
                siglas={c["args"]["uf"] for c,m in calls if c["name"] in (API,CSV)
                        and chave(c["args"].get("ente",""))==chave(nome)
                        and str(c["args"].get("exercicio"))==str(ano) and c["args"].get("uf")}
                if len(siglas)>1:continue
                if siglas:uf=next(iter(siglas))
            def mesmo(a):
                return (chave(a.get("ente","").split("/")[0] or nome)==chave(nome) and
                        (a.get("uf") or uf)==uf and str(a.get("exercicio"))==str(ano))
            api=[(c,m) for c,m in calls if c["name"]==API and c["args"].get("tipo_consulta")=="draa" and mesmo(c["args"])]
            csv=[m for c,m in calls if c["name"]==CSV and mesmo(c["args"])]
            if csv:continue
            args=dict(ente=nome,uf=uf,exercicio=ano,categoria="Todas")
            if not api:
                return pedido(API,{**args,"tipo_consulta":"draa","atualizar":True},"declaração pendente")
            from .qualidade import diagnosticos
            def sem_quadro(m):
                a=meta(m)
                return (m.status=="error" or diagnosticos([m]) or a.get("sem_evidencia") or
                        (a.get("proxima_csv") and not a.get("quadro_api")))
            if (not any(c["args"].get("fonte_draa")=="api" for c,m in api)
                and all(sem_quadro(m) for c,m in api) and not any(meta(m).get("retida_28") or meta(m).get("aguarda_ente") for _,m in api)):
                args["categoria"]=api[-1][0]["args"].get("categoria") or "Todas"
                return pedido(CSV,args,"contingência da declaração anual")
    if isolada or not proposta:return proposta
    if len(itens)==1 and itens[0]["action"]=="explicar" and itens[0]["resource"] in ("conceito_previdenciario","dados_cadastrais"):
        extra=pesquisa_orientacao(q,itens[0],proposta,calls)
        if extra:return extra
    # Uma lacuna de leitura normativa pode gerar uma pesquisa complementar, nunca uma liberação.
    if len(itens)==1 and not itens[0].get("filter_sources"):
        from .continuidade_123 import consulta_normativa
        extra=consulta_normativa(state,itens,q,ls)
        if extra:return extra
        if (itens[0]["resource"] in ("legislacao","dispositivo_legal") and ls
            and all(t.name in (API,CSV,"identificar_municipio") for t in ls)
            and not any(meta(t).get("opcoes") for t in ls)):
            nome,uf=local(itens[0])
            if valido(nome,uf):
                return pedido(VET,dict(pergunta=q.text,ente_da_norma=nome+"/"+uf),"falta a fonte normativa")
    # Cobertura inversa, caso só a equipe cadastral tenha atuado.
    if len(itens)>1 and not any(m.name in (VET,LEI,WEB) for m in ls):
        norma=next((i for i in itens if i["resource"] in ("legislacao","dispositivo_legal")),None)
        if norma:
            nome,uf=local(norma)
            return pedido(VET,dict(pergunta=q.text,ente_da_norma=nome+("/"+uf if uf else "")),"fundamento pendente")
    consultas=[(c,m) for c,m in calls if c["name"]==WEB]
    if len(consultas)==1:
        c,m=consultas[0]
        a=c["args"]
        if ((m.status=="error" or meta(m).get("sem_evidencia") or
            not (meta(m).get("evidencias") or meta(m).get("fontes") or meta(m).get("documentos")))):
            # Trocar a URL direta por descoberta. Se a descoberta inicial já falhou,
            # formular uma busca distinta sem forçar município, cargo ou sítio fixo.
            busca={**a,"url":""}
            if not a.get("url"):
                if meta(m).get("expirou_110") or meta(m).get("falha_web_110") in ("credencial","permissao"):return proposta
                tema=next((i["filter_topic"] for i in itens if i.get("filter_topic")),a.get("assunto",""))
                busca["assunto"]=(tema+" publicação oficial")[:300]
                if chave(busca["assunto"])==chave(a.get("assunto","")):return proposta
            return pedido(WEB,busca,"descoberta de outra fonte oficial")

    return proposta

def preservar_trecho(state,candidata):
    """Restituir um trecho perdido na síntese quando o resultado e a leitura literal coincidem."""
    from compartilhado.ferramentas.consulta_base_normativa.artigos_da_mesma_lei_cv import artigos_da_pergunta
    itens=vigentes(state)
    if not any(i["resource"]=="dispositivo_legal" for i in itens):return
    pergunta,ls=separar(state["messages"])
    obj=ler_resposta(candidata.text)
    res=state.get("resultado_19") or {}
    caso=res.get("caso") or {}
    if (not obj or not pergunta.id or res.get("task_id")!=pergunta.id or caso.get("task_id")!=pergunta.id
        or caso.get("pergunta")!=pergunta.text or state.get("correcao_21") or caso.get("simulado")
        or any(res.get(k) for k in ("conflitos","arbitragem","revisao","human_escalation_required"))):return
    if not re.search(r"nao (?:consigo|consegui|foi possivel|ha prova)|sem identificacao conferivel",chave(obj.resposta)):return
    refs=artigos_da_pergunta(pergunta.text)
    if len(refs)!=1:return
    art=refs[0][1]
    for env in res.get("episodic_memory",[]):
        if (env.get("sender")!="AgenteNormativo" or env.get("task_id")!=pergunta.id
            or env.get("status")!="done"):continue
        for fato in (env.get("payload") or {}).get("fatos",[]):
            fonte=caso.get("fontes",{}).get(fato.get("fonte"),{})
            rot=fonte.get("origem","")
            texto=" ".join(fato.get("trecho","").split())
            if (not texto or not 32<=len(texto)<=1100 or not fonte.get("documento") or fonte.get("papel")!="normas"
                or not re.match(r"^Art\.?\s*"+re.escape(art)+r"\b",texto,re.I)
                or texto not in " ".join(fonte.get("texto","").split()) or rot not in obj.fontes):continue
            m=next((m for m in ls if m.tool_call_id==fonte.get("leitura") and m.status=="success"),None)
            if not m or meta(m).get("sem_evidencia") or meta(m).get("retida_28"):continue
            pdf=re.fullmatch(r"PDF \[([^\]\n]+)\] (.+), p\. \d+",rot)
            if m.name==LEI and pdf and artigos_da_pergunta(pdf[2])==refs:
                if chave(pdf[1]) not in chave(pergunta.text) and not (
                    chave(pdf[1])=="distrito federal" and re.search(r"\bdf\b",chave(pergunta.text))):continue
                partes=m.text.split(rot+"\n")
                if len(partes)!=2 or texto not in " ".join(partes[1].split("\nPDF [",1)[0].split()):continue
            elif m.name==VET:
                # O identificador do texto e a passagem devem pertencer à mesma referência.
                if len(obj.fontes)!=1 or texto not in " ".join(m.text.split()) or rot not in m.text:continue
                if artigos_da_pergunta(rot+" "+texto)!=refs:continue
            else:continue
            notas=["O trecho comprova a redação consultada. A vigência na data de interesse exige conferência."]
            if any(i["resource"]=="declaracao_previdenciaria" for i in itens):
                notas.append("A norma não comprova a taxa declarada por plano no DRAA. A comparação permanece pendente.")
            novo=obj.model_copy(update={"resposta":"Trecho da norma consultada\n«"+texto+"»",
                "fontes":[rot],"limitacoes":list(dict.fromkeys(notas+[s for s in obj.limitacoes
                if not re.search("sem identificacao conferivel|nao consigo confirmar.*literal",chave(s))]))})
            return candidata.model_copy(update={"content":novo.model_dump_json()})

def cobertura(state):
    """Alcance das leituras, sem equiparar ferramenta executada a resposta comprovada."""
    itens=vigentes(state)
    if not itens:return []
    _,ls=tentativas(state["messages"])
    cada=[]
    for i in itens:
        r=i["resource"]
        alvo=({"declaracao_previdenciaria":{API,CSV},"dispositivo_legal":{VET,LEI,WEB},
               "legislacao":{VET,LEI,WEB},"governanca":{API,VET,LEI,WEB}}).get(r)
        if not alvo:continue
        visitas=[m for m in ls if m.name in alvo]
        if r=="declaracao_previdenciaria":
            ids={c["id"] for u in state["messages"] if isinstance(u,AIMessage) for c in u.tool_calls
                 if c["name"]==CSV or c["args"].get("tipo_consulta") in ("draa","dipr","aliquotas")}
            visitas=[m for m in visitas if m.tool_call_id in ids]
        cada.append(dict(recurso=r,chamadas=len(visitas),sem_leitura=not visitas))
    return cada
