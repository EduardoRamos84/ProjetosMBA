"""Recuperação conservadora de uma correção de premissa. Sem consulta adicional."""
import re
from .supervisao import chave, separar, ler_resposta
from compartilhado.ferramentas.consulta_base_normativa.artigos_da_mesma_lei_cv import artigos_da_pergunta

def _temas(resumo):
    # Extrair somente o contraste afirmado pelo especialista. Nunca publicar o parecer livre.
    m = re.search(r"\btrata (?:da|do|de|das|dos) ([a-z ]{3,72}?),? (?:e )?nao "
                  r"(?:da|do|de|das|dos) ([a-z ]{3,72})(?=[.;:(,]|$)", chave(resumo))
    if not m:
        return None
    return tuple(x.strip() for x in m.groups())

def _frase_literal(tema, trecho):
    # Os termos que nomeiam o assunto têm de vir da passagem, na mesma ordem.
    palavras = re.findall(r"[^\W\d_]+", trecho, re.UNICODE)
    termos = tema.split()
    for i in range(len(palavras)):
        if chave(palavras[i]) != termos[0]:
            continue
        for fim in range(i+len(termos), min(len(palavras), i+len(termos)+2)+1):
            frase = " ".join(palavras[i:fim])
            if frase not in trecho or chave(palavras[fim-1]) != termos[-1]:
                continue
            if re.fullmatch(r"(?: \w+){0,2} ".join(map(re.escape,termos)), chave(frase)):
                return frase
    return ""

def propor(state, candidata):
    """Exigir dois pareceres do pedido, referência única e passagem literal na mesma leitura."""
    obj = ler_resposta(candidata.text)
    pergunta, leituras = separar(state["messages"])
    res = state.get("resultado_19") or {}
    caso = res.get("caso") or {}
    if (not obj or not pergunta.id or res.get("task_id") != pergunta.id
            or caso.get("task_id") != pergunta.id or caso.get("pergunta") != pergunta.text
            or res.get("conflitos") or res.get("arbitragem") or res.get("revisao")
            or res.get("human_escalation_required") or caso.get("simulado")
            or state.get("correcao_21") or caso.get("comparacao_taxa")):
        return
    referencias = artigos_da_pergunta(pergunta.text)
    if len(referencias) != 1 or re.search(r"\b(?:compar\w+|draa|cadprev|inciso|paragrafo|vigente|atualmente)\b|§",
                                          chave(pergunta.text)):
        return
    pareceres = {}
    for e in res.get("episodic_memory", []):
        if e.get("task_id") != pergunta.id or e.get("status") != "done" or e["sender"] in pareceres:
            return
        pareceres[e["sender"]] = e.get("payload") or {}
    norma = pareceres.get("AgenteNormativo", {})
    temporal = chave(pareceres.get("AgenteDocumentalTemporal", {}).get("resumo", ""))
    temas = _temas(norma.get("resumo", ""))
    if not temas or temas[1] not in chave(pergunta.text) or temas[1] not in temporal:
        return
    if not re.search(r"\bnao (?:da|do|de|das|dos) "+re.escape(temas[1])+r"\b", temporal):
        return
    artigo = referencias[0][1]
    if not re.search(r"\bart\.? "+re.escape(artigo)+r"\b", temporal):
        return
    for fato in norma.get("fatos", []):
        fonte = caso.get("fontes", {}).get(fato.get("fonte"), {})
        rotulo = fonte.get("origem", "")
        trecho = " ".join(fato.get("trecho","").split())
        # Apenas uma fonte documental já citada, do mesmo ente e da mesma norma.
        pdf = re.fullmatch(r"PDF \[([^\]\n]+)\] (.+), p\. \d+", rotulo)
        if (not pdf or chave(pdf[1]) not in chave(pergunta.text)
                or artigos_da_pergunta(pdf[2]) != referencias or rotulo not in obj.fontes
                or not fonte.get("documento") or fonte.get("papel") != "normas"
                or not 32 <= len(trecho) <= 900 or temas[1] in chave(trecho)
                or not re.match(r"^Art\.?\s+"+re.escape(artigo)+r"\b",trecho,re.I)
                or trecho not in " ".join(fonte.get("texto","").split())
                or not fato.get("valor") or fato["valor"] not in trecho):
            continue
        leitura = next((m for m in leituras if m.tool_call_id == fonte.get("leitura")
                        and m.name == "consulta_texto" and m.status == "success"), None)
        if not leitura or isinstance(leitura.artifact,dict) and any(
                leitura.artifact.get(k) for k in ("sem_evidencia","retida_28")):
            continue
        # Um artigo em outra página não respalda a indicação desta página.
        partes = leitura.text.split(rotulo+"\n")
        if len(partes)!=2 or trecho not in " ".join(partes[1].split("\nPDF [",1)[0].split()):
            continue
        assunto = _frase_literal(temas[0], trecho)
        if not assunto or not all(p in re.findall(r"[a-z]+", temporal) for p in temas[0].split()):
            continue
        notas = [x for x in obj.limitacoes if not chave(x).startswith("pendente de confirmacao")
                 and "%" not in x and "«" not in x and "“" not in x]
        notas.append("Falta confirmar a regra solicitada em dispositivo próprio. A leitura não estabelece a vigência atual.")
        texto = (f"O trecho consultado do art. {artigo} trata de {assunto}. "
                 f"A passagem não confirma a premissa da pergunta.\n\n«{trecho}»")
        revista = obj.model_copy(update={"resposta":texto, "fontes":[rotulo],"limitacoes":notas})
        return candidata.model_copy(update={"content":revista.model_dump_json()}), rotulo
