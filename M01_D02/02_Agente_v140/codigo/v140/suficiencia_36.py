"""Suficiência para responder ao pedido. Só recortes já autorizados no mesmo caso."""
import re
from pydantic import BaseModel, ConfigDict, Field
from .privacidade import mascarar
from .governanca import normal

class SuficienciaInicial(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True, allow_inf_nan=False)
    score: float | None = Field(ge=0, le=1, description=(
        "Grau de sustentação da resposta ao pedido no escopo do campo. Zero é prova insuficiente. "
        "Um é cobertura integral. Use null apenas quando não puder avaliar."))
    fontes: list[str] = Field(description="IDs dos recortes efetivamente examinados. Não invente fontes.")
    exige_norma: bool = Field(description="A conclusão pedida depende de fundamento jurídico?")
    rationale: str = Field(min_length=5, max_length=480, description=(
        "Justificativa pública breve. Diga o que o recorte sustenta e qual lacuna limita a conclusão."))

ORIENTACAO = (
    "Avalie a suficiência do conjunto para responder à pergunta no escopo do campo, "
    "ente e exercício. A presença literal do valor já foi verificada. "
    "Julgue o alcance, a pertinência e as lacunas dos trechos. Leve em conta a sua especialidade. "
    "As referências de um parecer sem passagem correspondente são alegações a verificar. "
    "Uma declaração não demonstra sozinha vigência, instituição, manutenção ou direito. "
    "Diferencie pedido cadastral e pedido de fundamento jurídico. "
    "As notas medem suficiência, nunca probabilidade de um direito. Não force acordo nem divergência. "
)

def contexto(caso, item, comum):
    """Acrescenta passagens documentais da mesma entidade, sem buscar ou injetar leis."""
    chave = item["fonte"]
    fonte = caso["fontes"][chave]
    trecho = fonte["texto"]
    if len(trecho)>3600:
        achado = re.search(re.escape(item["valor"]), trecho, re.I)
        if not achado:
            return None
        inicio = max(0, achado.start()-1500)
        trecho = trecho[inicio:inicio+3600]
    if normal(item["valor"]) not in normal(trecho):
        return None
    pergunta = caso.get("pergunta","").strip()
    if not pergunta or len(pergunta)>2400:
        return None
    documentos = {}
    omitidos = 0
    for codigo, f in caso["fontes"].items():
        if (not f.get("documento") or f.get("papel")!="normas"
            or not f.get("leitura") or not f.get("origem") or not f.get("texto")
            or f.get("so_pista") or f.get("retida_28") or f.get("sem_evidencia")
            or f["origem"].endswith("retorno do turno")
            or normal(f.get("ente") or "")!=normal(item["ente"])):
            continue
        if len(documentos)>=3:
            omitidos += 1
            continue
        documentos[codigo] = dict(origem=f["origem"][:280], trecho=f["texto"][:1200],
            corte=bool(f.get("corte_do_documento_95") or len(f["texto"])>1200))
    return mascarar({**comum, "criterio":"suficiencia", "trecho":trecho, "campo":item["campo"],
        "corte_cadastro":bool(fonte.get("corte_do_documento_95") or len(trecho)<len(fonte["texto"])),
        "proposicao":f"Em que medida as evidências de {item['ente']} para {item['ano']} "
            f"sustentam a resposta sobre {item['campo']} ao pedido «{pergunta}»?",
        "documentos":documentos, "documentos_fora_do_limite":omitidos})

def validar_nota(parecer, comum):
    ids = set(parecer.fontes)
    if not ids.issubset({comum["fonte"], *comum["documentos"]}):
        raise ValueError("Fonte fora da leitura.")
    if parecer.score is not None and not ids:
        raise ValueError("Nota sem indicação da evidência examinada.")
    return {"score":parecer.score, "fontes":sorted(ids), "exige_norma":parecer.exige_norma}

def finalizar(rel, debate, dados, iniciais, pergunta):
    """A conclusão permanece sujeita aos controles documentais e à revisão humana."""
    ativos = [v for v in iniciais.values() if v["score"] is not None]
    docs = dados["documentos"]
    normativa = bool(re.search(r"\b(vigen\w*|vigor|juridic\w*|fundament\w*|legal|lei|leis|normativ\w*)\b",
                               normal(pergunta))) or any(v["exige_norma"] for v in ativos)
    referencias = {k for v in ativos for k in v["fontes"]}
    debate.update(criterio="suficiencia", avaliacoes_iniciais=iniciais, exige_norma=normativa,
        documentos=list(docs), documentos_fora_do_limite=dados["documentos_fora_do_limite"],
        trechos_cortados=[k for k,v in docs.items() if v["corte"]]+([dados["fonte"]] if dados["corte_cadastro"] else []))
    hist = debate["rodadas"]
    ultima = hist[-1] if hist else {}
    convergiu = bool(hist and decisao_convergente(debate,ultima))
    debate.update(convergiu=convergiu, houve_debate=len(hist)>1)
    decisao = debate["decisao"]
    if debate.get("falha"):
        motivo="Avaliação incompleta. A rodada inválida não alterou as posições."
    elif decisao=="limite":
        motivo="Limite de rodadas sem convergência."
    elif len(ativos)<2:
        motivo="Menos de dois pareceres aptos a avaliar a suficiência."
    elif not convergiu or decisao!="suficiente":
        motivo="Apoio abaixo do mínimo de 0,70. Preservar as ressalvas e solicitar revisão."
    elif normativa and not (referencias & set(docs)):
        motivo="A conclusão jurídica requer passagem normativa examinada. O cadastro isolado não a sustenta."
        decisao="revisão"
    else:
        motivo="Evidências suficientes no escopo avaliado. Mantêm-se as verificações de fonte e vigência."
    if decisao=="abstenção":
        decisao="revisão"
    debate["decisao"]=decisao
    rel.update(criterio="suficiencia", decisao=decisao, motivo=motivo, debates=[debate],
               campo_conferido=True, convergiu=convergiu, houve_debate=len(hist)>1)
    if hist:
        rel["media_final"]=ultima["media"]
        rel["dispersao_final"]=ultima["dispersao"]
    return rel

def decisao_convergente(debate, ultima):
    # Um limite atingido a 0,0500004 não pode parecer convergência após arredondamento.
    return (not debate.get("falha") and debate["decisao"]!="limite"
            and ultima["dispersao"]<=debate["tolerancia"])
