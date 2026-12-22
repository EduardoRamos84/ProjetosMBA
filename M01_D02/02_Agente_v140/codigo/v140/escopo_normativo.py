"""Preserva a jurisdição e o dispositivo indicados pelo usuário na pesquisa geral."""
import re
from compartilhado.ferramentas.consulta_base_normativa.artigos_da_mesma_lei_cv import artigos_da_pergunta
from compartilhado.ferramentas.consulta_base_normativa.leitura_pdfs_ct import normalizar
from compartilhado.ferramentas.consulta_base_normativa.norma_identificada import atos_mencionados
from .artigos_federais import referencias_constitucionais

FEDERAL = re.compile(
    r"\b(?:(?:lei(?: ordinaria| complementar)?|lc|norma|decreto|portaria|legislacao|constituicao) federal"
    r"|(?:lei|norma|legislacao) da uniao|cf/88|emenda constitucional|portaria (?:mtp|mps))\b")
DISTRITO = re.compile(r"\b(?:df|distrito federal|distrita(?:l|is))\b")
UFS = set("AC AL AP AM BA CE ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
VETOR = re.compile(r"\b(?:(?:acervo|banco|indice|base|busca|pesquisa|consulta) vetorial|faiss|supabase|pgvector)\b")

def preferencia_vetorial(pergunta):
    """Mantém as exclusões expressas mesmo se o plano sugerir uma busca vetorial."""
    p = normalizar(pergunta)
    mencoes = list(VETOR.finditer(p))
    if not mencoes:
        return None
    negacao = (r"\b(?:sem|exceto|evite|ignore|exclua|nao (?:use|consulte|acesse|pesquise))"
               r"(?: (?:usar|consultar|acessar|pesquisar|o|a|no|na|pelo|pela))* $")
    return not any(re.search(negacao, p[:m.start()]) for m in mencoes)

def _municipios(texto):
    # Somente nome e UF expressos. Não inferir o município de acordo com PDFs disponíveis.
    for m in re.finditer(r"(?<!\w)([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ’' -]*?)/([a-zA-Z]{2})\b", texto):
        uf = m[2].upper()
        if uf not in UFS:
            continue
        nome = re.split(r"\b(?:munic[ií]pio de|cidade de|prefeitura de|rpps de|em|para)\s+",
                        m[1], flags=re.I)[-1].strip()
        if nome == m[1].strip():
            qualificado = re.search(r"\b(?:de|do|da|no|na)\s+([A-ZÀ-Ý][A-Za-zÀ-ÿ’' -]+)$", nome)
            if qualificado:
                nome = qualificado[1].strip()
        if nome and normalizar(nome) not in {"rpps","rgps","rpc","lc","cf"}:
            yield nome + "/" + uf

def destino_normativo(pergunta):
    """None devolve a decisão ao agente capaz de separar pedidos de vários entes."""
    p = normalizar(re.sub(r"https?://\S+", "", pergunta))
    entes = set(_municipios(re.sub(r"https?://\S+", "", pergunta)))
    if DISTRITO.search(p):
        entes.add("Distrito Federal")
    federal = FEDERAL.search(p) or referencias_constitucionais(pergunta)
    if federal:
        if entes and (len(atos_mencionados(pergunta)) > 1 or re.search(
                r"\b(?:compar\w*|confront\w*|versus|distrital|municipal|norma local|lei local)\b", p)):
            return None
        return "União"
    if len(entes) > 1 or (entes and re.search(r"\buniao\b", p)):
        return None
    if entes:
        return next(iter(entes))
    if re.search(r"\b(?:lei|norma|legislacao|decreto) (?:local|municipal|estadual)\b",p):
        return None
    return "União"

def parametros_da_busca(pergunta, consultas, ente):
    """A reescrita não substitui uma referência explícita e não inventa números."""
    refs = artigos_da_pergunta(pergunta)
    if refs:
        return [dict(ente_da_norma=ente, pergunta=pergunta,
                     referencias_artigos=[dict(norma=n, artigo=a) for n,a in dict.fromkeys(refs)])]
    if ente != "União":
        return [dict(ente_da_norma=ente, pergunta=pergunta)]
    return [dict(ente_da_norma=ente, pergunta=q) for q in consultas]

def incluir_citacao(pergunta, texto, literal, prova):
    """Só anexa a passagem conferida na mesma leitura e solicitada pelo usuário."""
    p = normalizar(pergunta)
    if (prova["ferramenta"] != "consulta_vetorial" or
        not re.search(r"\b(?:transcreva|transcricao|entre aspas|cite literalmente)\b",p)
        or re.search(r"\b(?:sem (?:transcrever|transcricao|aspas)|nao (?:transcreva|cite))\b",p)
        or not 24 <= len(literal) <= 1100 or re.search(r"https?://|Documento de origem:|Contexto \[",literal,re.I)
        or literal not in prova["trecho"]):
        return texto
    if re.search(r'["“«][^"”»]{24,}["”»]',texto):
        return texto
    if literal in texto:
        return texto.replace(literal, "«"+literal+"»", 1)
    return texto + "\n«" + literal + "»"

def retomar_dispositivo(pergunta, anteriores):
    """Herda apenas a referência documental de um único pedido anterior publicado."""
    from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
    import json
    p=normalizar(pergunta)
    anafora=r"\b(?:des[st][ae]s?|nes[st][ae]s?|es[st][ae]s?|mesm[ao]) (?:limite|percentual|artigo|norma|regra|aliquota|dispositivo|taxa|lei|base|trecho)\b"
    if not re.search(anafora,p):return pergunta
    if (atos_mencionados(pergunta) or FEDERAL.search(p) or DISTRITO.search(p) or list(_municipios(pergunta))
        or re.search(r"\b(?:art(?:igo)?\s*\d|uniao|federal|municipio|estado|rgps|rpc|outro|outra|compar\w*|lei|decreto|portaria)\b",p.replace("dessa lei","").replace("desta lei",""))
        or re.search(r"\b(?:de|do|da|em|no|na|para)\s+[A-ZÀ-Ý][a-zà-ÿ]+",pergunta)
        or re.search(r"\b(?:no|na|em|para) (?!qual|que|mesm[oa]|calculo|trecho|resposta|fonte|artigo|texto|norma|base|lei|ano|periodo)\w+",p)
        or re.search(r"\b(?:cnpj|prefeito|governador|certificado|crp|salario minimo|aposentadoria|pensao por morte|cadprev)\b",p)
        or preferencia_vetorial(pergunta) is False):
        return pergunta
    i=next((n for n in range(len(anteriores)-1,-1,-1) if isinstance(anteriores[n],HumanMessage)),None)
    if i is None:return pergunta
    anterior=anteriores[i].text
    ente=destino_normativo(anterior)
    refs=list(dict.fromkeys(artigos_da_pergunta(anterior)))
    if not ente or len(refs)!=1 or len(atos_mencionados(anterior))!=1:return pergunta
    if ente=="União" and not FEDERAL.search(normalizar(anterior)):return pergunta
    ultimo=anteriores[-1]
    if not isinstance(ultimo,AIMessage) or ultimo.tool_calls:return pergunta
    try:resp=json.loads(ultimo.text)
    except (ValueError,TypeError):return pergunta
    if not isinstance(resp,dict) or not resp.get("fontes") or not resp.get("resposta"):return pergunta
    leituras=[m for m in anteriores[i+1:] if isinstance(m,ToolMessage) and m.name=="consulta_vetorial"
              and m.status=="success" and not (isinstance(m.artifact,dict) and m.artifact.get("retida_28"))]
    if not leituras:return pergunta
    # Exigir que a resposta anterior cite uma das fontes que a ferramenta realmente trouxe.
    citadas=[str(f) for f in resp["fontes"]]
    def vinculada(m):
        if not isinstance(m.artifact,dict):return False
        fs=m.artifact.get("fontes")
        return isinstance(fs,dict) and any(isinstance(u,str) and u.startswith("https://") and
            any(u==f or f.endswith(" — "+u) for f in citadas) for u in fs.values())
    if not any(map(vinculada,leituras)):return pergunta
    norma,art=refs[0]
    texto=f"{pergunta} Referência do turno anterior · {ente}, art. {art} da {norma}."
    if preferencia_vetorial(anterior) and not re.search(r"\b(?:web|internet|pdf|site)\b",p):
        texto+=" Consulte o acervo vetorial."
    return texto


def contexto_de_continuacao(anteriores, ente):
    """Usar após retomar_dispositivo. Só identifica a fonte publicada no turno imediato."""
    import json
    from langchain_core.messages import HumanMessage, ToolMessage, AIMessage
    i = next((n for n in range(len(anteriores)-1,-1,-1) if isinstance(anteriores[n],HumanMessage)),None)
    if i is None or not isinstance(anteriores[-1],AIMessage) or anteriores[-1].tool_calls:
        return {}
    pedido = anteriores[i].text
    if destino_normativo(pedido) != ente:
        return {}
    try:
        final = json.loads(anteriores[-1].text)
    except (ValueError,TypeError):
        return {}
    if not isinstance(final,dict) or not final.get("resposta") or not isinstance(final.get("fontes"),list):
        return {}
    fontes = final["fontes"]
    unicos = set()
    for m in anteriores[i+1:]:
        if not isinstance(m,ToolMessage) or m.name!="consulta_vetorial" or m.status!="success":
            continue
        d = m.artifact if isinstance(m.artifact,dict) else {}
        b = d.get("backend_96") or {}
        if (d.get("retida_28") or d.get("sem_evidencia") or b.get("usado")!="SUPABASE"
                or b.get("artigo_confirmado") is not True or not b.get("selecionados")):
            continue
        for chave, uid in (d.get("origens_supabase_98") or {}).items():
            url = (d.get("fontes") or {}).get(chave)
            if (isinstance(url,str) and url.startswith("https://") and
                (chave+" — "+url in fontes or (fontes==[url] and len(d["fontes"])==1)) and
                all(isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) for x in (uid,b.get("versao")))):
                unicos.add((uid,b["versao"],b.get("escopo"),url))
    if len(unicos)!=1:
        return {}
    uid,versao,escopo,url = unicos.pop()
    regime = final.get("regime")
    from v140.saida_estruturada import RespostaPrevidenciaria
    try:
        categoria = RespostaPrevidenciaria.model_validate(final).assunto
    except ValueError:
        categoria = None
    assunto = categoria
    if "taxa de administracao" in normalizar(pedido):
        assunto = "Taxa de administração"
    return dict(ente=ente, categoria=categoria, id_trecho=uid, versao=versao, escopo=escopo, url=url,
                regime=regime if regime in ("RPPS","RGPS","RPC") else None,
                assunto=assunto if isinstance(assunto,str) and 0<len(assunto)<=100 else None)
