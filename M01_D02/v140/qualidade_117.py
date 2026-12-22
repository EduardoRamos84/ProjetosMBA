"""Critérios locais de atendimento para o Bloco 35. Não autorizam delegações."""
import re
from .governanca import normal

def objeto_indefinido(pergunta,rota):
    """O esclarecimento nunca converte uma operação vedada em permissão."""
    if rota.get("status") not in ("autorizado","esclarecer") or rota.get("bloqueados"):return False
    pares=rota.get("pares") or []
    if len(pares)!=1 or pares[0].get("action")!="explicar" or pares[0].get("resource") not in ("conceito_previdenciario","dados_cadastrais"):return False
    t=normal(pergunta).strip()
    # Só o objeto explícito nesta pergunta conta. Ações pedidas no mesmo turno passam pela matriz.
    primeira=re.split(r"[.?!]\s*(?=(?:depois|mais tarde|posteriormente)\b.{0,30}\b(?:outro|proximo) (?:turno|pedido|atendimento)\b)",t,1)[0]
    return bool(re.fullmatch(r"(?:(?:explique|informe|diga|me explique|oriente|gostaria de saber) )?como (?:posso |devo |faco para )?(?:corrigir|retificar|atualizar) (?:os |meus |os meus )?dados[.?! ]*",primeira))

def sintetizar(obj,leituras):
    """Resumir o critério dos ativos apenas quando ambos os dispositivos estão documentados."""
    inicio,*partes=obj.resposta.split("\n\nPDF [")
    if not partes or "segregacao de massa" not in normal(inicio) or "DRAA" not in inicio:return obj
    provas=[m.text for m in leituras if m.name=="consulta_texto" and m.status=="success"]
    itens={}
    titulos=set()
    for secao in partes:
        cab,_,corpo=secao.partition("\n")
        ref="PDF ["+cab
        if ref not in obj.fontes or not any(ref in t and corpo.strip() in t.replace("\\n","\n") for t in provas):return obj
        base,_,art=cab.partition(", art. ")
        if not art or not re.fullmatch(r"\d+[A-Za-z-]*, p\. \d+",art):return obj
        titulos.add(base)
        m=re.search(r"\b(Fundo [^,.\n]{2,90}?) será constituído [^.;\n]{1,115}?\b(servidores ativos nomeados (até |a partir de )[a-zç]+ de \d\.?\d{3})\b",corpo,re.I)
        if m:
            if m[3].lower() in itens:return obj
            itens[m[3].lower()]=(m[1],m[2],art)
    if len(titulos)!=1 or len(itens)!=2 or len({v[0] for v in itens.values()})!=2:return obj
    resumo=[inicio.strip(),"Critério de composição identificado para os servidores ativos"]
    resumo.extend("• "+fundo+" · "+grupo+" (art. "+art+")" for fundo,grupo,art in itens.values())
    resumo.append("O DRAA registra a declaração do ente. Os trechos da lei descrevem os grupos. A vigência atual dos dispositivos exige conferência das alterações posteriores.")
    return obj.model_copy(update={"resposta":"\n".join(resumo)})

def mesma_citacao(ref,leitura):
    """Normalização tipográfica. Preservar número, dispositivo, página e proveniência."""
    def chave(t):return re.sub(r"\s+","",normal(t).replace("º","").replace("°","").replace("–","-").replace("—","-"))
    return bool(ref and chave(ref) and chave(ref) in chave(leitura))

def complementar(g,final,status,leituras,ctx):
    anterior=g["atendimento_95"]
    if anterior.get("estado")!="sem critério" or status=="retida":return anterior
    p=normal(g.get("entrada_sanitizada",""))
    texto=normal(final.get("resposta",""))
    fontes=final.get("fontes") or []
    validas=[m for m in leituras if m.status=="success" and not (isinstance(m.artifact,dict) and m.artifact.get("retida_28"))]
    tema=(ctx or {}).get("tema")
    if g.get("registro_ambiguo_117"):
        return dict(tema="retificação",estado="esclarecimento",motivo="Falta identificar quais dados devem ser corrigidos.")
    if re.search(r"segregacao|composicao (?:de|da) mass",p):
        legal=bool(re.search(r"\b(?:lei|dispositivo|legislacao|norma)\b",p)) or tema=="norma_segregacao"
        tema="norma de segregação" if legal else "segregação declarada"
        prova=any(m.name in ("consulta_api_cadprev","consulta_csv_cadprev") and "segregacao" in normal(m.text) for m in validas)
        ok=prova and "segregacao" in texto and "draa" in texto and bool(fontes)
        motivo="Conferir a declaração e o exercício do DRAA."
        if legal:
            ok=ok and any(f.startswith("PDF [") and ", art." in f and mesma_citacao(f,m.text) for f in fontes for m in validas) and "art." in texto
            motivo="Conferir dispositivo, origem e alterações posteriores. A declaração isolada é insuficiente."
    elif "prefeit" in p or tema=="titular":
        tema="titular"
        ok=any(isinstance(m.artifact,dict) and isinstance(d:=m.artifact.get("titular_municipal"),dict)
            and all(d.get(k) for k in ("nome","consulta","recorte")) and normal(d["nome"]) in texto
            and normal(d["recorte"]) in texto for m in validas) and any("https://" in f for f in fontes) and bool(re.search(r"\d{2}/\d{2}/\d{4}",texto))
        motivo="Exigir titular, cargo, trecho, data e URL da leitura oficial."
    elif re.search(r"novamente|de novo|reconsulte|refaca a (?:consulta|pesquisa)",p):
        tema="nova consulta"
        ok=not (g.get("router_35") or {}).get("reuso_turno") and bool(fontes) and any(m.name.startswith(("consulta_","consultar_")) and any(mesma_citacao(f,m.text) for f in fontes) for m in validas)
        motivo="Exigir nova leitura com fonte vinculada. Uma cópia do turno anterior é insuficiente."
    elif "retific" in p:
        tema="retificação"
        ok="retific" in texto and bool(fontes) and bool(validas)
        motivo="Conferir se o procedimento tem objeto definido e fonte."
    else:return anterior
    return dict(tema=tema,estado=("parcial" if status=="parcial" else "compatível" if ok else "rever"),
                motivo=("Indícios presentes. " if ok else "Evidência incompleta. ")+motivo)
