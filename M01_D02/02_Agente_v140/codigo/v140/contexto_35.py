"""Vínculo de um pedido com a própria conversa. Não contém respostas por ente."""
import re
from langchain_core.messages import HumanMessage, ToolMessage
from .governanca import normal
from .routing_35 import Plano35, RoutingIntent, CAPABILITY_GRAPH
from .contexto import inferir_tema

def texto_publico(msg):
    """A pergunta original permanece disponível para a auditoria."""
    base=msg.additional_kwargs.get("original_95", msg.text)
    ente=msg.additional_kwargs.get("complemento_35")
    if ente:
        return base+"\nMunicípio informado pelo usuário · "+ente
    return base

def valido(nome,uf):
    return bool(isinstance(nome,str) and isinstance(uf,str) and
                re.fullmatch(r"[a-z][a-z '.’\-]{0,78}", normal(nome)) and
                uf.upper() in "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())

def anterior(mensagens,q):
    """Apenas identificação e escopo. Nunca usar texto da resposta como uma ficha cadastral."""
    thread=q.additional_kwargs.get("fila_26",{}).get("conversa")
    lista=[]
    for m in mensagens:
        if isinstance(m,HumanMessage):
            if m.id==q.id:break
            lista.append((m,[]))
        elif lista and isinstance(m,ToolMessage):lista[-1][1].append(m)
    for msg,ls in reversed(lista):
        vinculo=msg.additional_kwargs.get("fila_26",{})
        if thread and vinculo.get("conversa")!=thread:break
        if not thread:break
        ref=msg.additional_kwargs.get("referencia_116",{})
        if ref.get("multiplo"):return {"multiplo":True}
        vistos={}
        for l in ls:
            if l.name not in ("identificar_municipio","consulta_api_cadprev","consulta_csv_cadprev"):continue
            d=l.artifact
            # Um homônimo em aberto interrompe a busca. Não voltar ao ente anterior.
            if isinstance(d,dict) and d.get("opcoes") and not d.get("ente"):
                return {"multiplo":True}
            if not isinstance(d,dict) or l.status!="success" or d.get("retida_28"):continue
            e=d.get("ente")
            if not isinstance(e,dict):continue
            nome,uf=e.get("municipio"),e.get("uf")
            cnpj=re.sub(r"\D","",str(e.get("cnpj","")))
            if valido(nome,uf) and len(cnpj)==14:
                vistos[normal(nome),uf,cnpj]=dict(ente=nome,uf=uf,cnpj=cnpj)
        if len(vistos)>1:return {"multiplo":True}
        local=next(iter(vistos.values()),{})
        if local and ref.get("ente") and (normal(local["ente"])!=normal(ref["ente"]) or
                ref.get("uf") and local["uf"]!=ref["uf"] or ref.get("cnpj") and local["cnpj"]!=ref["cnpj"]):return {"multiplo":True}
        if local or ref.get("ente"):
            if local and ref.get("candidato") and normal(local["ente"])!=normal(ref["candidato"]):
                return {"multiplo":True}
            return {"tema":inferir_tema(msg.text),**ref,**local,"turno":vinculo.get("turno")}
        if ref.get("candidato") or ref.get("origem")=="novo_ente":
            return {}
        complemento=msg.additional_kwargs.get("complemento_35","")
        if "/" in complemento:
            nome,uf=complemento.rsplit("/",1)
            if valido(nome,uf):return dict(ente=nome,uf=uf,turno=vinculo.get("turno"))
        if "/" in msg.text and re.search(r"/[A-Za-z]{2}\b",msg.text):break
    return {}

def tipo(item,pergunta):
    tema=normal(item.get("filter_topic",""))
    assunto=normal(pergunta)+" "+tema
    if re.search(r"segregacao|composicao (?:de|da) mass",assunto):
        return "norma_segregacao" if item["resource"] in ("legislacao","dispositivo_legal") or re.search(r"\blei\b",normal(pergunta)) else "segregacao"
    if item["resource"]=="governanca" and "prefeit" in assunto:return "titular"
    if item["resource"] in ("ente_federativo","dados_cadastrais","documento_administrativo"):
        if re.search(r"\bcrp\b|certificado de regularidade previdenciaria",assunto):return "crp"
        if "regime" in assunto:
            if re.search(r"\bhistoric[oa]s?\b|linha do tempo|periodos cadastrados|evolucao do regime|sucessao de regimes",assunto):return "historico"
            return "regime"
    return inferir_tema(pergunta) or "outro"

def referencia(item,pergunta,origem,ref=None):
    nome=item.get("filter_entity") or ""
    uf=item.get("filter_uf") or ""
    if "/" in nome:nome,uf=nome.rsplit("/",1)
    if normal(nome) in ("df","distrito federal"):nome,uf="Distrito Federal","DF"
    resultado=dict(tema=tipo(item,pergunta),origem=origem,periodo=item.get("filter_period"),
                   fontes=item.get("filter_sources"),recurso=item["resource"])
    if valido(nome,uf):
        resultado.update(ente=nome,uf=uf.upper())
        if ref and normal(ref.get("ente",""))==normal(nome) and ref.get("uf")==uf.upper():
            resultado.update(cnpj=ref.get("cnpj"),turno_origem=ref.get("turno"))
    return resultado

def conciliar(plano,q,mensagens):
    """Resolver elipse apenas para leitura autorizável. A tabela é aplicada a seguir."""
    if not plano or plano["pendencia"] not in ("nenhuma","ente","referencia"):return plano,{}
    itens=plano["intents"]
    from .continuidade_124 import proteger_retomada
    ajuste=proteger_retomada(plano,q,mensagens,anterior(mensagens,q))
    if ajuste:
        novo,referencia_atual=ajuste
        return Plano35.model_validate(novo).model_dump(),referencia_atual
    if len(itens)>1:
        # Uma chave comum identifica o ente. As intenções e os períodos continuam independentes.
        locais=[i for i in itens if i.get("resource")!="conceito_previdenciario"]
        refs=[referencia(i,q.text,"pergunta") for i in locais]
        chaves={(normal(r["ente"]),r["uf"]) for r in refs if r.get("ente")}
        cnpjs={re.sub(r"\D","",i["filter_cnpj"]) for i in locais if i.get("filter_cnpj")}
        if not locais:return plano,{}
        if len(chaves)!=1 or len(cnpjs)>1 or not all(r.get("ente") for r in refs):
            return plano,{"multiplo":True}
        return plano,dict(ente=refs[0]["ente"],uf=refs[0]["uf"],origem="pergunta",
                          tema="composto",intencoes=len(itens),cnpj=next(iter(cnpjs),None))
    ref=anterior(mensagens,q)
    original=q.additional_kwargs.get("original_95",q.text)
    p=normal(original)
    complemento=q.additional_kwargs.get("complemento_35")
    # Planos sem intenção não recebem autorização inventada. A reextração vê o complemento.
    if not itens:return plano,{}
    i=dict(itens[0])
    if (i["action"],i["resource"]) not in CAPABILITY_GRAPH:return plano,{}
    from .continuidade_123 import trocar_ente
    troca=trocar_ente(plano,q,mensagens,ref,i)
    if troca:
        atualizado,r=troca
        return Plano35.model_validate(atualizado).model_dump(),r
    cadastral=i["resource"] in ("ente_federativo","dados_cadastrais","documento_administrativo")
    leitura=i["action"] in ("identificar","consultar","pesquisar","verificar")
    local=leitura and cadastral
    nome=i.get("filter_entity") or ""
    uf=i.get("filter_uf") or ""
    origem="pergunta"
    from .continuidade_124 import explicito
    expresso=explicito(nome,p)
    tema=tipo(i,original)
    demonstrativo=re.search(r"\b(?:d?ess[ea]|d?est[ea]|mesm[oa]) (?:mesm[oa] )?(?:ente|municipio|cidade|estado)\b",p)
    retoma=bool(i.get("is_follow_up") or demonstrativo or re.search(r"\b(desse|deste|dessa|novamente|de novo|outra vez)\b",p)
                or tema=="crp" and not nome)
    if complemento and leitura and "/" in complemento and i["resource"]!="conceito_previdenciario":
        cidade,sigla=complemento.rsplit("/",1)
        if not valido(cidade,sigla):return plano,{}
        if expresso and normal(nome.split("/")[0])!=normal(cidade):return dict(plano,pendencia="ambiguidade"),{}
        i.update(filter_entity=cidade,filter_uf=sigla.upper())
        origem="complemento"
    elif local and retoma and not expresso:
        if ref.get("multiplo"):return dict(plano,pendencia="ente"),{}
        if ref.get("ente"):
            from .autonomia_35 import local as local_proposto
            cidade,sigla=local_proposto(i)
            if (nome and normal(cidade)!=normal(ref["ente"])) or (sigla and sigla!=ref["uf"]):
                return dict(plano,pendencia="ente"),{}
            if i.get("filter_cnpj") and re.sub(r"\D","",i["filter_cnpj"])!=ref.get("cnpj"):
                return dict(plano,pendencia="ente"),{}
            i.update(filter_entity=ref["ente"],filter_uf=ref["uf"],is_follow_up=True)
            origem="conversa"
            # Um pedido curto de repetição só recupera o tema do turno pertinente.
            if (tema=="outro" and ref.get("tema") in ("regime","historico","crp")
                and ref.get("recurso")==i["resource"] and not ref.get("periodo") and not ref.get("fontes")
                and re.fullmatch(r"(?:por favor,? )?(?:verifique|confira|consulte|pesquise|refaca) (?:de novo|novamente|outra vez)(?: em fonte oficial)?[.!? ]*",p)):
                i["filter_topic"]={"regime":"regime previdenciário","historico":"histórico do regime","crp":"CRP"}[ref["tema"]]
        elif not nome or demonstrativo:
            return dict(plano,pendencia="ente"),{}
    elif local and expresso and not uf and normal(nome)==normal(ref.get("ente","")) and ref.get("uf"):
        i["filter_uf"]=ref["uf"]
    elif not local and not expresso and not retoma and i["resource"]=="conceito_previdenciario":
        i.update(filter_entity=None,filter_uf=None)
    if local and not i.get("filter_entity") and tema in ("regime","historico","crp") and not i.get("filter_cnpj"):
        return dict(plano,pendencia="ente"),{}
    if (plano["pendencia"]=="ente" or plano["pendencia"]=="referencia" and local and tema in ("regime","historico","crp","cnpj")) and origem in ("complemento","conversa"):
        plano=dict(plano,pendencia="nenhuma")
    resumo=referencia(i,original,origem,ref) if plano["pendencia"]=="nenhuma" else {}
    return Plano35.model_validate(dict(plano,intents=[i])).model_dump(),resumo

def apoio_normativo(state,chamadas,turno):
    """Um único CSV de apoio à pesquisa de segregação, limitado ao mesmo ente e exercício."""
    g=state["guarda_28"]
    itens=g.get("recortes_35") or []
    if len(itens)!=1 or len(chamadas)!=1:return False
    i=itens[0]
    if i["resource"] not in ("legislacao","dispositivo_legal") or i["action"] not in ("consultar","pesquisar","identificar","verificar","interpretar","analisar"):return False
    from .autonomia_35 import local,restrito
    if restrito(turno[0],itens):return False
    p=state.get("pedido_48")
    if not p:return False
    ctx=p.response_metadata.get("norma_do_cadastro") or {}
    if ctx.get("tema")!="segregacao" or not re.search("segregacao|composicao da massa|composicao de massa",normal(i["filter_topic"]+" "+turno[0].text)):return False
    c=chamadas[0];a=c.get("args") or {}
    if c.get("name")!="consulta_csv_cadprev" or a.get("somente_segregacao") is not True:return False
    if set(a)-{"ente","uf","exercicio","somente_segregacao"}:return False
    if type(a.get("exercicio"))!=int or not 1900<=a["exercicio"]<=2100 or ctx.get("ano")!=a["exercicio"]:return False
    anos=set(re.findall(r"\b(?:19|20)\d{2}\b",i.get("filter_period") or ""))
    if not anos:
        anos=set(re.findall(r"\b(?:exercicio|ano|em|para)\s+(?:de\s+)?((?:19|20)\d{2})\b",normal(turno[0].text)))
    if anos and anos!={str(a["exercicio"])}:return False
    nome,uf=local(i)
    if not valido(nome,uf) or normal(a.get("ente",""))!=normal(nome) or a.get("uf","").upper()!=uf:return False
    return not any(isinstance(t,ToolMessage) and t.name==c["name"] for t in turno)

def vincular_escopo(state,proposta):
    """Resolver um marcador genérico somente com um recorte autorizado do mesmo turno."""
    from .autonomia_35 import vigentes,local
    if not proposta or not any(c["name"]=="consulta_vetorial" for c in proposta.tool_calls):return proposta
    itens=vigentes(state)
    if len(itens)!=1 or itens[0]["resource"] not in ("legislacao","dispositivo_legal"):return proposta
    nome,uf=local(itens[0])
    if not valido(nome,uf) or normal(nome) in ("municipio","cidade","ente","uniao","estado","municipio de"):return proposta
    calls=[]
    corrigidos=[]
    for c in proposta.tool_calls:
        args=c["args"]
        if c["name"]=="consulta_vetorial":
            alvo=normal(args.get("ente_da_norma") or "")
            m=re.fullmatch(r"(?:municipio|cidade|ente|municipio de|nome do municipio|esse ente|este ente)?(?: */ *([a-z]{2}))?",alvo)
            consulta=normal(args.get("pergunta") or "")
            if (m and m[1] in (None,"uf",uf.lower())
                and not re.search(r"\b(?:uniao|federal|rgps|estadual)\b",consulta)
                and all(x==uf.lower() for x in re.findall(r"/([a-z]{2})\b",consulta))
                and ("/" not in consulta or normal(nome+"/"+uf) in consulta)):
                args={**args,"ente_da_norma":nome+"/"+uf}
                corrigidos.append(c["id"])
        calls.append(dict(c,args=args))
    if not corrigidos:return proposta
    return proposta.model_copy(update={"tool_calls":calls,"response_metadata":{
        **proposta.response_metadata,"escopo_vetorial_121":corrigidos}})

def vincular_apoio(state,proposta):
    """Completar somente filtros ausentes na chamada interna. O vigia confere o lote inteiro."""
    g=state.get("guarda_28") or {}
    proposta=vincular_escopo(state,proposta)
    itens=g.get("recortes_35") or []
    if not proposta or len(itens)!=1 or not proposta.response_metadata.get("norma_do_cadastro"):return proposta
    from .autonomia_35 import local
    nome,uf=local(itens[0])
    if not valido(nome,uf):return proposta
    calls=[]
    for c in proposta.tool_calls:
        a=c["args"].copy()
        if c["name"]=="consulta_csv_cadprev" and a.get("somente_segregacao") and (not a.get("ente") or normal(a["ente"])==normal(nome)):
            a.update(ente=nome,uf=a.get("uf") or uf)
        calls.append(dict(c,args=a))
    return proposta.model_copy(update={"tool_calls":calls})

def verificar_objeto(ctx,criterio,final,leituras):
    """Veto de qualidade. Os outros controles e as retenções continuam independentes."""
    if not ctx or ctx.get("multiplo"):return
    assunto=ctx.get("tema")
    texto=normal(final.get("resposta",""))
    if assunto=="historico" and not re.search(r"periodos cadastrados|(?:\d{2}/\d{2}/\d{4}).{0,28}(?:sem data final| a \d{2}/\d{2}/\d{4})",texto):
        return "Faltou apresentar os períodos do histórico do regime. A situação atual isolada não responde à pergunta."
    def leitura_crp(t):
        if t.name not in ("consulta_api_cadprev","consulta_csv_cadprev") or t.status!="success":return False
        d=t.artifact if isinstance(t.artifact,dict) else {}
        if d.get("retida_28"):return False
        return (normal(str(d.get("tipo_consulta","")))=="crp" or
                d.get("recurso_csv_95")=="crp" or "crp" in normal(t.text))
    if assunto=="crp" and not any(leitura_crp(t) for t in leituras):
        return "Faltou consultar a situação do certificado para o ente identificado."
    if assunto in ("regime","historico","crp") and criterio.get("estado")=="esclarecimento" and ctx.get("ente"):
        return "O ente já foi informado. A consulta ficou incompleta."

def pergunta_independente(state):
    """Evita associar uma orientação geral a um titular do turno anterior."""
    itens=(state.get("guarda_28") or {}).get("recortes_35",[])
    if not itens or len(itens)!=1:return False
    i=itens[0]
    return (i["resource"]=="conceito_previdenciario" and not i.get("is_follow_up")
            and not i.get("filter_entity") and not i.get("filter_cnpj"))


def resolver_confirmacao(pedido,valor):
    """Só permite confirmar o valor calculado pelo servidor para esta pausa."""
    if pedido.get("tipo")!="complemento_router_35" or not pedido.get("pedido_35"):return valor
    cidade=pedido.get("ente_confirmavel","")
    if "/" not in cidade or not valido(*cidade.rsplit("/",1)):return valor
    t=" ".join(re.sub(r"[,!.?]"," ",normal(valor)).split())
    confirma=r"(?:(?:sim|e|continua|estou falando) )?(?:(?:do|o|no|a|da|na) )?mesm[oa] (?:ente|municipio|cidade)(?: (?:de )?que (?:estamos falando|falamos|mencionei))?(?: nao mudou)?"
    return cidade if re.fullmatch(confirma,t) else valor
