"""Sinais públicos de continuidade e avaliação independente do atendimento. Sem modelo."""
import re
from .governanca import normal

_HIST = re.compile(r"(?:(?:agora|entao)[, ]+)?(?:(?:me )?(?:traga|mostre|informe|apresente|exiba|liste)|qual(?: e)?|e)?\s*(?:o )?historico (?:do |de )?regime(?: previdenciario)?(?: (?:desse|deste|do mesmo) (?:ente|municipio))?")
def continuacao(texto):
    return bool(_HIST.fullmatch(normal(texto).strip(" ?.!")))

def escopo(texto, locais):
    """Usar a identificação anterior mesmo quando a publicação anterior foi retida."""
    if not continuacao(texto):
        return {}
    candidatos={}
    for e in locais:
        if not isinstance(e,dict):
            continue
        nome=str(e.get("municipio") or "").strip()
        uf=str(e.get("uf") or "").upper()
        if re.fullmatch(r"[a-z][a-z '.-]{0,74}",normal(nome)) and re.fullmatch("[A-Z]{2}",uf):
            candidatos[(normal(nome),uf)]={"municipio":nome,"uf":uf}
    alvos=list(candidatos.values())
    return {"consulta":"histórico cadastral de regime","entes":alvos,
            "rota":"consultar" if len(alvos)==1 else "esclarecer"}

def inferir_tema(pergunta):
    p=normal(pergunta)
    if "historico" in p and ("regime" in p or re.search(r"historico d[aoe] .+ e d[aoe] ",p)):
        return "historico"
    if re.search(r"\bcrp\b",p):return "crp"
    if re.search(r"\b(?:prefeit[oa]s?|prefietos|governad[oa]r[a]?|governa)\b",p):return "titular"
    if "cnpj" in p:return "cnpj"
    if "regime" in p and not re.search("conceito|diferenca|norma|leis?|juridic|o que",p):
        return "regime"
    return ""

def avaliar_intencao(pergunta,final,status,alvos=(),tema_anterior=""):
    """Indícios de aderência. Nunca libera uma saída nem modifica nota ética."""
    tema=inferir_tema(pergunta)
    if not tema and tema_anterior=="cnpj" and re.fullmatch(
            r"e d[aeo] [a-z][a-z '’-]{1,60}(?:/[a-z]{2})?",normal(pergunta).strip(" .!?")):
        tema="cnpj"
    corpo=normal(str(final.get("resposta","")))
    def resultado(estado,nota):
        return dict(tema=tema or "outro",estado=estado,motivo=nota)
    if status=="retida":
        return resultado("retida","Conferir o motivo da retenção registrado no turno.")
    if not tema:
        return resultado("sem critério","Pergunta fora dos formatos cadastrais avaliados.")
    if "?" in corpo and re.search("qual (?:e |o )?(?:ente|municipio)|municipio e (?:a )?uf|quais (?:os |sao )?municipios",corpo):
        return resultado("esclarecimento","Aguarda a identificação do ente.")
    expressoes={"historico":r"(?:periodos cadastrados|(?:19|20)\d\d.{0,50}\b(?:rgps|rpps)\b)",
        "regime":r"\b(?:rgps|rpps)\b","titular":r"prefeit|governador|prefeitura|executivo distrital",
        "crp":r"\bcrp\b.*(?:valid|situacao|emissao)","cnpj":r"(?:\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\b\d{14}\b)"}
    if not re.search(expressoes[tema],corpo):
        return resultado("rever","A resposta não apresenta o objeto cadastral pedido.")
    if tema in ("regime","historico","titular","crp","cnpj"):
        for e in alvos:
            cidade=normal(e.get("municipio",""))
            if cidade and cidade not in corpo and not (cidade in ("df","distrito federal") and re.search(r"\bdf\b|distrito federal",corpo)):
                return resultado("rever","Nem todos os entes do escopo estão na resposta.")
    if not final.get("fontes"):
        return resultado("rever","A resposta cadastral exige uma referência.")
    return resultado("parcial" if status=="parcial" else "compatível",
                     "Há indícios do tema e fonte. A verificação factual continua separada.")

def extrair_entes(mensagens):
    saida=[]
    for m in mensagens:
        d=getattr(m,"artifact",None)
        if not isinstance(d,dict) or getattr(m,"status","")!="success" or d.get("retida_28"):continue
        e=d.get("ente") or {}
        if isinstance(e,dict) and e.get("municipio") and e.get("uf") and e.get("cnpj"):
            saida.append(e)
    return saida
