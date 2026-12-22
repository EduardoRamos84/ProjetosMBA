"""Bloco 38. Decisões locais de recuperação, sem abrir ferramentas ou ampliar permissões."""
import re
from decimal import Decimal
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
from .governanca import normal
from .saida_estruturada import RespostaPrevidenciaria
from .autonomia_35 import API,CSV,VET

def limpo(x):
    return " ".join(normal(str(x or "")).split())

def meta(m):
    return m.artifact if isinstance(m.artifact,dict) else {}

def restricao(texto):
    """Distinguir limite de fonte de uma condição sobre o conteúdo da resposta."""
    s=limpo(texto)
    s=re.sub(r"\b(?:so|apenas|somente|unicamente) (?=(?:(?:o|a|os|as) )?(?:percentuais|porcentagens|porcentuais|numeros|valores|dados? cadastra(?:l|is)|aliquotas|resultado|resumo|resposta|totais)\b)","",s)
    return s

def local_valido(e):
    return isinstance(e,dict) and bool(e.get("municipio") and re.fullmatch("[A-Z]{2}",str(e.get("uf","")))
        and re.fullmatch(r"\d{14}",str(e.get("cnpj",""))))

def mesmo(e,nome,uf):
    if not local_valido(e) or not nome or not uf:return False
    n=limpo(nome)
    return (n==limpo(e["municipio"]) or n=="df" and limpo(e["municipio"])=="distrito federal") and limpo(e["uf"])==limpo(uf)

def ler_quadro(m):
    """Apenas uma leitura de custeio civil com envio, identidade, ano e fonte inequívocos."""
    a=meta(m)
    if (m.name!=CSV or m.status!="success" or not local_valido(a.get("ente")) or
        a.get("categoria") not in ("Todas","Ente") or not a.get("exercicio") or
        any(a.get(k) for k in ("retida_28","opcoes","data_referencia","sem_evidencia","so_pista","chamada_api_combinada"))):
        return
    from .criterios_127 import classe_csv
    try:r=RespostaPrevidenciaria.model_validate_json(m.text)
    except ValueError:return
    e=a["ente"]
    linhas=r.resposta.splitlines()
    if not linhas or limpo(linhas[0])!=limpo(e["municipio"]+"/"+e["uf"]):return
    if len([f for f in r.fontes if classe_csv(f)=="custeio"])!=1:return
    anos=re.findall(r"(?m)^Exercício do DRAA: (\d{4})\.",r.resposta)
    envios=re.findall(r"(?m)^Envio selecionado: (\d{4}-\d\d-\d\d [\d.:]+)",r.resposta)
    if anos!=[str(a["exercicio"])] or len(envios)!=1:return
    from datetime import datetime
    try:datetime.fromisoformat(envios[0])
    except ValueError:return
    planos={}; atual=None
    for l in linhas:
        if l.startswith("Plano "):
            atual=l[6:].strip()
            if atual not in ("Financeiro","Previdenciário") or atual in planos:return
            planos[atual]={}
        if not atual:continue
        x=re.fullmatch(r"\s*(?:Componente — )?(Taxa de Administração|Ente Federativo|Alíquota patronal total):\s*(\d+(?:[.,]\d+)?)%(?: \(Ente Federativo - Total\))?\s*",l)
        if x:
            nome="Ente Federativo - Total" if x[1]=="Alíquota patronal total" else x[1]
            if nome in planos[atual] or Decimal(x[2].replace(",","."))>100:return
            planos[atual][nome]=[x[2].replace(",",".")]
    if planos and all(planos.values()):return dict(envio=envios[0],planos=planos)

def estruturar(m):
    if not isinstance(m,ToolMessage) or "quadro_csv" in meta(m):return m
    quadro=ler_quadro(m)
    return m.model_copy(update={"artifact":{**meta(m),"quadro_csv":quadro}}) if quadro else m

def vetor(state,pedido):
    """Correção do rótulo municipal apenas se a intenção e a UF forem compatíveis."""
    from .autonomia_35 import vigentes,local
    itens=vigentes(state)
    nomes={local(i)[0] for i in itens if local(i)[0]}
    ufs={local(i)[1] for i in itens if local(i)[1]}
    if len(nomes)!=1 or len(ufs)>1:return pedido
    n=next(iter(nomes))
    if not n or limpo(n) in ("municipio","uniao","estado","df","distrito federal"):return pedido
    alteradas=[]
    for c in pedido.tool_calls:
        b=c["args"]
        if c["name"]==VET:
            s=str(b.get("ente_da_norma") or "")
            r=re.fullmatch(r"munic[ií]pio(?: de (.+?))?\s*/\s*([a-z]{2})",s.strip(),re.I)
            if r and (not ufs or r[2].upper() in ufs) and (not r[1] or limpo(r[1])==limpo(n)):
                if r[1] or re.search(r"\b"+re.escape(limpo(n))+r"\b",limpo(b.get("pergunta"))):
                    c={**c,"args":{**b,"ente_da_norma":n+"/"+r[2].upper()}}
        alteradas.append(c)
    return pedido.model_copy(update={"tool_calls":alteradas}) if alteradas!=pedido.tool_calls else pedido


def reserva(state,anterior,retornos):
    """Apenas um DRAA elegível, inclusive num lote heterogêneo. Não repetir a consulta."""
    from .autonomia_35 import vigentes,local,tentativas,restrito,pedido
    itens=vigentes(state)
    if not itens or (state.get("guarda_28") or {}).get("bloqueio") or (state.get("correcao_21") or {}).get("ativa"):return
    q,ls=tentativas(state["messages"])
    if restrito(q,itens) or any(i.get("filter_sources") for i in itens) or any(t.name==CSV or meta(t).get("retida_28") for t in ls):return
    elegiveis=[c for c in anterior.tool_calls if c["name"]==API and c["args"].get("tipo_consulta")=="draa"]
    if len(elegiveis)!=1:return
    c=elegiveis[0];b=c["args"]
    m=retornos.get(c["id"])
    if not m or m.name!=API or m.tool_call_id!=c["id"] or not any(
        t.name==m.name and t.tool_call_id==m.tool_call_id and meta(t)==meta(m) and t.status==m.status for t in ls):return
    a=meta(m)
    if (not a.get("operacao_38") or a.get("incidente_38") not in ("prazo_esgotado","falha_servidor")
        or any(a.get(k) for k in ("opcoes","quadro_api","retida_28")) or b.get("data_referencia")
        or b.get("fonte_draa","automatica")!="automatica" or b.get("categoria","Todas") not in ("Ente","Todas")):return
    nome,uf,ano=b.get("ente"),b.get("uf"),b.get("exercicio")
    if not nome or not re.fullmatch("[A-Z]{2}",uf or "") or not re.fullmatch("(19|20)[0-9]{2}",str(ano)):return
    if a.get("ente") and not mesmo(a["ente"],nome,uf):return
    md=anterior.response_metadata
    ctx=md.get("pedido_v18") or {}
    comp=md.get("pedido_composto_26") or {}
    if ctx and not (ctx.get("modo")=="valores" and ctx.get("ano")==ano and mesmo(ctx.get("ente"),nome,uf)):return
    if comp and (comp.get("ano")!=ano or limpo(comp.get("nome"))!=limpo(nome) or comp.get("uf")!=uf):return
    aceito=False
    for i in itens:
        if i["resource"] not in ("declaracao_previdenciaria","dados_financeiros"):continue
        n,u=local(i)
        if (limpo(n)!=limpo(nome) or (u and u!=uf) or i.get("filter_cnpj") or
            i.get("filter_period") and str(i["filter_period"]).strip()!=str(ano)):return
        if i["resource"]=="dados_financeiros" and not (ctx and i.get("is_follow_up")):return
        if i.get("filter_period") or ctx:aceito=True
    if not aceito or any(i.get("filter_group") and re.search(r"militar|pension|aposentad|servidor|ativ[oa]",limpo(i["filter_group"])) for i in itens):return
    novo=pedido(CSV,dict(ente=nome,uf=uf,exercicio=ano,categoria=b.get("categoria","Todas")),"reserva DRAA autorizada")
    novo.response_metadata.update({k:md[k] for k in ("pedido_v18","pedido_composto_26","etapa_dirigida_19","revisao_26","confirmados_31","rotulos_126","fontes_31") if k in md})
    novo.response_metadata["contingencia_38"]=a["operacao_38"]
    return novo

def taxas_reserva(pedido,api,m):
    from .criterios_127 import classe_csv
    a=meta(api);b=meta(m)
    if (not a.get("operacao_38") or a.get("operacao_38")!=b.get("reserva_130")
        or a.get("incidente_38") not in ("prazo_esgotado","falha_servidor") or a.get("retida_28")
        or not mesmo(b.get("ente"),pedido["nome"],pedido["uf"]) or b.get("exercicio")!=pedido["ano"]
        or a.get("ente") and a["ente"].get("cnpj")!=b["ente"]["cnpj"]):return
    quadro=ler_quadro(m)
    if not quadro:return
    valores={}
    for p in pedido["planos"]:
        v=quadro["planos"].get(p,{}).get("Taxa de Administração")
        if not v:return
        valores[p]=v[0].replace(".",",")
    r=RespostaPrevidenciaria.model_validate_json(m.text)
    fontes=[f for f in r.fontes if classe_csv(f) in ("envio","custeio")]
    return {"valores":valores},fontes,["CSV CADPREV · Envio selecionado: "+quadro["envio"]]

def repetida(c,acoes,atual):
    """Bloquear duplicações por variação de UF vazia ou parâmetros acessórios após expiração."""
    if c["name"] not in (API,CSV):return False
    b=c["args"]
    anteriores={m.tool_call_id:m for m in atual if isinstance(m,ToolMessage)}
    for a in acoes:
        for t in a.tool_calls:
            d=t["args"];m=anteriores.get(t["id"])
            if not m or t["name"]!=c["name"]:continue
            if t["name"]==API and meta(m).get("incidente_38")!="prazo_esgotado":continue
            if t["name"]==CSV and (m.status!="success" or not meta(m).get("ente")):continue
            if not d.get("ente") or not d.get("uf") or (b.get("uf") or d["uf"])!=d["uf"]:continue
            if any(limpo(b.get(k))!=limpo(d.get(k)) for k in ("ente","data_referencia","tipo_consulta","exercicio","fonte_draa","somente_opcoes")):continue
            if b.get("categoria","Todas")==d.get("categoria","Todas") or d.get("categoria","Todas")=="Todas" and b.get("categoria")=="Ente":return True
    return False

def alerta(final,leituras,guarda):
    t=limpo(final.get("resposta"))
    if not t or re.search(r"^(?:a ferramenta nao concluiu o pedido|falha (?:em|na ferramenta)|nao foi possivel concluir o pedido)(?:[. !]|$)",t):
        return "Falha técnica sem resposta útil."
    for l in final.get("resposta","").splitlines():
        if re.search(r"nao (?:localizad[oa]|confirmad[oa]|verificad[oa]|consigo confirmar).*? · .*?\d[% ]?",limpo(l)):
            return "Conclusão negativa e valor na mesma linha. Conferir o recorte."
    if "taxa de administracao" in t and re.search("nao (?:consigo|foi possivel|pude) (?:confirmar|localizar|verificar).{0,60}taxa de administracao",t):
        if any(ler_quadro(m) for m in leituras if isinstance(m,ToolMessage)):
            return "A declaração recuperada requer conciliação com a resposta."
    return ""

def esclarecer(mensagens,padrao):
    """Usar somente identidades de leituras visíveis na própria conversa."""
    turns=[j for j,m in enumerate(mensagens) if isinstance(m,HumanMessage)]
    if len(turns)<2:return padrao
    q=mensagens[turns[-1]]
    conv=q.additional_kwargs.get("fila_26",{}).get("conversa")
    if not conv or not re.search(r"\b(?:esse|essa|desse|dessa|este|esta|des[ts][ea])\b",limpo(q.text)):return padrao
    nomes=[]
    for ini,fim in zip(turns[-3:-1],turns[-2:] if len(turns)>=3 else turns[-1:]):
        if mensagens[ini].additional_kwargs.get("fila_26",{}).get("conversa")!=conv:return padrao
        texto=limpo(mensagens[ini].text)
        if re.search(r"\b(?:df|distrito federal)\b",texto) and "Distrito Federal/DF" not in nomes:
            nomes.append("Distrito Federal/DF")
        for m in mensagens[ini+1:fim]:
            if not isinstance(m,ToolMessage) or m.status!="success" or m.name not in (API,CSV,"identificar_municipio"):continue
            a=meta(m);e=a.get("ente")
            if not local_valido(e) or any(a.get(k) for k in ("retida_28","opcoes","sem_evidencia")):continue
            n=e["municipio"]+"/"+e["uf"]
            if n not in nomes and re.fullmatch(r"[\w .'-]{2,80}/[A-Z]{2}",n):nomes.append(n)
    if len(nomes)==2:return "A qual ente a pergunta se refere? "+ " ou ".join(nomes)+"?"
    if len(nomes)==1:return "A pergunta se refere a "+nomes[0]+" ou a outro ente?"
    return padrao


def ativo():
    """A base é compartilhada. Apenas o escopo do Watchdog identifica o atendimento da 38J."""
    from .watchdog_38 import ATUAL
    return ATUAL.get() is not None
