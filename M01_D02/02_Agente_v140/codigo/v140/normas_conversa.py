"""Bloco 40. Pesquisa de normas por rubrica, sem transportar dispositivos entre temas."""
import re
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from .autonomia_35 import LEI, VET, WEB, local, meta, pedido, restrito, tentativas, vigentes
from .estabilidade_130 import limpo
from .saida_estruturada import RespostaPrevidenciaria

_RUBRICAS = {
    "taxa de administração": r"\btaxa (?:de )?administrativa\b|\btaxa de administracao\b",
    "contribuição patronal normal": r"\bpatronal\b|\bcontribuicao (?:do ente|do empregador|patronal)\b",
    "contribuição dos servidores": r"\bservidor(?:es)?\b",
}
_ART = re.compile(r"(?im)^[ *#\t]*Art(?:igo|\.)\s*\d+[º°]?(?:-[A-Z])?\b")
_AUSENTE = "O catálogo local de PDFs não está disponível nesta execução. Essa ausência não comprova inexistência de norma."


def catalogo_disponivel(caminho):
    try:
        return caminho.is_file() and caminho.stat().st_size > 0
    except OSError:
        return False


def sem_catalogo():
    return _AUSENTE, {"sem_evidencia": True, "catalogo_ausente_40": True,
                      "evidencias_documentais": [], "fontes": [], "pendencias": [_AUSENTE]}


def _grupos(texto):
    return [g for g, p in _RUBRICAS.items() if re.search(p, limpo(texto))]


def filtros(itens, ctx):
    """Preservar os filtros comuns, sem reunir exercícios nem expandir pedidos restritos."""
    conjunto = {}
    for campo in ("filter_period", "filter_plan", "filter_group"):
        opcoes = {limpo(i.get(campo)) for i in itens if i.get(campo)}
        if len(opcoes)>1:
            return
        conjunto[campo] = next(iter(opcoes), "")
    ano = conjunto["filter_period"]
    if ano and (not re.fullmatch(r"(?:19|20)\d{2}",ano) or str(ctx.get("periodo") or "") != ano):
        return
    nomes = {"financeiro":"Financeiro", "previdenciario":"Previdenciário"}
    classes = {"ente":"ente", "ente federativo":"ente", "servidores":"servidores",
               "servidores ativos":"ativos", "ativos":"ativos", "pensionistas":"pensionistas",
               "aposentados":"aposentados"}
    def traduzir(texto, opcoes):
        if not texto:
            return []
        partes = re.split(r"\s*[,;/]\s*|\s+e\s+",texto)
        if all(i in opcoes for i in partes):
            return list(dict.fromkeys(opcoes[i] for i in partes))
    planos = traduzir(re.sub(r"\bplanos? ", "", conjunto["filter_plan"]),nomes)
    grupos = traduzir(conjunto["filter_group"],classes)
    if planos is None or grupos is None:
        return
    return dict(exercicio=ano, planos=planos, grupos=grupos)


def detalhe(f, grupo):
    partes = []
    if f["exercicio"]:
        partes.append("exercício "+f["exercicio"])
    if f["planos"]:
        partes.append("planos " + " e ".join(f["planos"]))
    if grupo == "contribuição dos servidores":
        partes.extend(g for g in f["grupos"] if g!="ente")
    elif grupo == "contribuição patronal normal" and "ente" in f["grupos"]:
        partes.append("ente federativo")
    return " · ".join(partes)


def _recorte(state):
    itens = vigentes(state)
    g = state.get("guarda_28") or {}
    if (not itens or len(itens) > len(_RUBRICAS) or g.get("bloqueio") or g.get("destino_humano")
            or g.get("entrada", {}).get("acao") != "permitir" or g.get("esclarecimento_35")
            or (state.get("correcao_21") or {}).get("ativa")):
        return
    q, lidas = tentativas(state["messages"])
    ancora = g.get("ancora_37") or {}
    if (ancora.get("pedido") != q.id or ancora.get("risco") not in ("rotina", "regulatorio")
            or restrito(q, itens) or any(meta(m).get("retida_28") for m in lidas)):
        return
    if any(i["resource"] not in ("legislacao", "dispositivo_legal")
           or i["action"] not in ("pesquisar", "identificar", "consultar")
           or any(i.get(k) for k in ("filter_law", "filter_article",
                                     "filter_sources", "tipo_calculo", "filter_cnpj"))
           or i.get("filter_regime") not in (None, "", "RPPS") for i in itens):
        return
    locais = {local(i) for i in itens}
    if len(locais) != 1:
        return
    nome, uf = locais.pop()
    ctx = g.get("contexto_116") or {}
    if (not nome or not re.fullmatch("[A-Z]{2}", uf) or ctx.get("multiplo")
            or limpo(ctx.get("ente")) != limpo(nome) or ctx.get("uf") != uf):
        return
    f = filtros(itens,ctx)
    if f is None:
        return
    texto = limpo(q.text)
    temas = " ".join(i["filter_topic"] for i in itens)
    tema = limpo(temas)
    for grupo in ("ativos","aposentados","pensionistas"):
        if re.search(r"\b"+grupo+r"\b",tema) and grupo not in f["grupos"]:
            return
    if f["exercicio"]:
        tema = re.sub(r"\b"+f["exercicio"]+r"\b","",tema)
    if (not re.search(r"\b(?:leis?|normas?|legislacao)\b", texto) or "aliquota" not in texto
            or re.search(r"\d|\b(?:artigo|art|lc|mesma|vigencia|vigente|compare|verifique|suplementar|"
                         r"inativos?|militares?|transcreva|calcule|"
                         r"segregacao|url|web|pdf|faiss|supabase|publicacao|revog\w*|teto|exceto)\b",
                         texto+" "+tema) or re.search(r"\b(?:aposentad\w*|pensionistas?|ativos?)\b",texto)):
        return
    grupos = _grupos(temas)
    if (len(grupos) < 2 or ("ente" in f["grupos"] and "contribuição patronal normal" not in grupos)
            or set(f["grupos"])-{"ente"} and "contribuição dos servidores" not in grupos):
        return
    # Conferir o tópico com o que o usuário pediu, nunca com a resposta ou com um artigo anterior.
    falas = [m for m in state["messages"] if isinstance(m, HumanMessage)]
    if any(t in texto.split() for t in ("inciso", "comparar", "explique", "analise", "analise,",
                                        "calcular", "quem", "valor", "valores", "historico", "exclua")):
        return
    explicitas = set(_grupos(texto))
    if not explicitas and re.fullmatch(
            r"(?:quais|qual|que) (?:as? )?(?:normas?|leis?) (?:que )?(?:tratam?|fundamentam?|regulam?) "
            r"(?:dessas|destas|das) aliquotas(?: anteriores)?(?:,? (?:de )?todas(?: (?:as )?que (?:eu )?perguntei)?)?[?.]?", texto):
        for m in reversed(falas[:-1][-6:]):
            if ((m.additional_kwargs.get("fila_26") or {}).get("conversa") !=
                    (q.additional_kwargs.get("fila_26") or {}).get("conversa")):
                return
            anterior = m.additional_kwargs.get("referencia_116") or {}
            if anterior and (anterior.get("multiplo") or anterior.get("uf") != uf
                    or limpo(anterior.get("ente")) != limpo(nome)):
                break
            # Perguntas retidas podem delimitar o tema. Não fornecem valores nem autorização.
            if not anterior and not re.fullmatch(
                    r"e (?:a |as )?(?:aliquota |contribuicao )?(?:patronal|dos servidores)[?.]?", limpo(m.text)):
                break
            if f["exercicio"] and anterior.get("periodo") and str(anterior["periodo"]) != f["exercicio"]:
                return
            achados = _grupos(m.text)
            if not achados:
                break
            explicitas.update(achados)
    if set(grupos) != explicitas:
        return
    return nome+"/"+uf, grupos, q, lidas


def _passagens(m):
    a = meta(m)
    if m.status != "success" or any(a.get(k) for k in (
            "erro", "sem_evidencia", "retida_28", "so_pista", "incidente_38", "corte_do_documento_95")):
        return
    if m.name == VET and isinstance(a.get("fontes"), dict):
        # Cada trecho precisa do seu próprio cabeçalho e URL. Ignorar fragmentos sem início de artigo.
        blocos = re.split(r"(?m)^(?=.+, trecho \d+\s*$)", m.text)
        for bloco in blocos:
            linhas = bloco.splitlines()
            if len(linhas) < 4:
                continue
            url = a["fontes"].get(linhas[0])
            if (isinstance(url, str) and url.startswith("https://") and linhas[1] == "Documento de origem: "+url
                    and linhas[2].startswith("Norma: ")):
                yield linhas[2][7:], url, "\n".join(linhas[3:])
    elif m.name in (LEI, WEB):
        for e in a.get("evidencias_documentais" if m.name == LEI else "evidencias") or []:
            if not isinstance(e, dict) or e.get("parcial"):
                continue
            fonte, titulo, trecho = e.get("fonte") or e.get("url"), e.get("ato") or e.get("titulo"), e.get("trecho")
            if not all(isinstance(k, str) and k.strip() for k in (fonte, titulo, trecho)):
                continue
            if m.name == WEB and (not fonte.startswith("https://") or not any(
                    d.get("url")==fonte and d.get("titulo")==titulo for d in a.get("documentos",[]) if isinstance(d,dict))):
                continue
            if m.name == LEI and (not fonte.startswith("PDF [") or fonte not in (a.get("fontes") or [])):
                continue
            if m.name == WEB and e.get("artigo") and not re.match(
                    r"^[ *#\t]*Art(?:igo|\.)\s*"+re.escape(str(e["artigo"]))+r"(?!\d|-[A-Za-z])",trecho,re.I):
                continue
            if trecho in m.text:
                yield titulo, fonte, trecho


def _prova(m, grupo):
    for titulo, fonte, corpo in _passagens(m):
        pontos = list(_ART.finditer(corpo))
        for j, inicio in enumerate(pontos):
            artigo = corpo[inicio.start():pontos[j+1].start() if j+1<len(pontos) else None]
            trecho = artigo.strip().splitlines()[0].strip("*# ").strip()
            s = limpo(trecho)
            if (len(trecho) > 950 or not re.search(r"[.:]$", trecho) or grupo not in _grupos(s)
                    or re.search(r"\b(?:revogad\w*|vetad\w*|suplementar)\b", s)
                    or not re.search(r"aliquota|percentual|\d\s*%", s)):
                continue
            if grupo == "contribuição dos servidores" and not re.search(
                    r"contribuic\w* (?:previdenciaria )?d[oe]s? servidor|servidor\w*.{0,48}contribui", s):
                continue
            return titulo, fonte, trecho


def planejar_rubricas(state, catalogo):
    """Uma consulta por fonte e rubrica ainda aberta, sujeita ao supervisor e ao watchdog."""
    recorte = _recorte(state)
    if not recorte:
        return
    ente, grupos, q, lidas = recorte
    escopo = filtros(vigentes(state),state["guarda_28"].get("contexto_116") or {})
    pdf = catalogo_disponivel(catalogo)
    canais = (VET, LEI, WEB) if pdf else (VET, WEB)
    inicio = next(j for j, m in enumerate(state["messages"]) if m is q)
    chamadas = [(c, m.response_metadata.get("rubrica_40")) for m in state["messages"][inicio:]
                if isinstance(m, AIMessage) for c in m.tool_calls]
    if len(chamadas) != len(lidas) or len({m.tool_call_id for m in lidas}) != len(lidas):
        return
    provas, feitos = {}, set()
    for (c, grupo), m in zip(chamadas, lidas):
        b = c["args"]
        if (not c["id"] or c["id"] != m.tool_call_id or c["name"] != m.name or grupo not in grupos
                or m.name not in (VET, LEI, WEB) or (m.name,grupo) in feitos
                or (b.get("ente_da_norma") or b.get("ente")) != ente
                or grupo not in str(b.get("pergunta") or b.get("expressao") or b.get("assunto"))
                or b.get("artigo") or b.get("referencias_artigos") or b.get("norma")):
            return
        termos = detalhe(escopo,grupo)
        if termos and termos not in str(b.get("pergunta") or b.get("expressao") or b.get("assunto")):
            return
        feitos.add((m.name,grupo))
        resultado = _prova(m,grupo)
        if resultado:
            provas[grupo] = resultado
    for canal in canais:
        for grupo in grupos:
            if grupo in provas or (canal,grupo) in feitos:
                continue
            busca = f"RPPS de {ente} · norma e artigo sobre a alíquota da {grupo}"
            complemento = detalhe(escopo,grupo)
            sufixo = " · "+complemento if complemento else ""
            busca += sufixo
            args = {VET: dict(ente_da_norma=ente, pergunta=busca),
                    LEI: dict(ente=ente, expressao=grupo+sufixo, por_assunto=True),
                    WEB: dict(ente=ente, assunto=busca, url="", artigo="")}[canal]
            nova = pedido(canal, args, "pesquisa normativa por rubrica")
            nova.response_metadata.update(rubrica_40=grupo, catalogo_ausente_40=not pdf)
            return nova
    titulo = " · ".join(p for p in [ente,escopo["exercicio"]," e ".join(escopo["planos"])] if p)
    linhas, fontes, limites = [titulo], [], []
    if escopo["grupos"]:
        linhas.append("Grupos pesquisados · "+", ".join(escopo["grupos"]))
    for grupo in grupos:
        if grupo in provas:
            titulo, fonte, trecho = provas[grupo]
            linhas.append(f"{grupo.capitalize()} · {titulo}\n«{trecho}»")
            fontes.append(fonte)
        else:
            linhas.append(f"{grupo.capitalize()} · dispositivo pendente de confirmação.")
            limites.append(f"Falta comprovar o dispositivo sobre {grupo}.")
    if fontes and any(escopo.values()):
        limites.append("A aplicação a cada grupo e plano no exercício solicitado permanece pendente de confirmação.")
    if not pdf:
        limites.append(_AUSENTE)
    limites.append("O recorte identifica apenas os dispositivos lidos. A vigência e as alterações exigem conferência própria.")
    obj = RespostaPrevidenciaria(regime="RPPS" if fontes else "A esclarecer", assunto="Custeio e contribuições",
        resposta="\n\n".join(linhas), fontes=list(dict.fromkeys(fontes)), limitacoes=limites)
    return AIMessage(content=obj.model_dump_json(), response_metadata={
        "extrato_131":[m.tool_call_id for m in lidas], "rubricas_40":grupos, "escopo_rubricas_40":escopo, "catalogo_ausente_40":not pdf})
