"""Apoio à pesquisa documental do Bloco 22. Sem chamadas de rede ou modelo."""
from contextvars import ContextVar
import re
from compartilhado.ferramentas.identificacao_municipio.consulta_id_ente_ibge import normalizar_nome as normalizar

# Cada tarefa usa seu próprio contexto. Não retemos a pergunta nem resultados entre conversas.
pedido_pdf = ContextVar("pedido_pdf_69", default=None)
JANELA_PDF_S = 25.0
LOTE_PDF = 8
LIMITE_PDF = 24

ASSUNTOS = {
    "taxa de administração": r"\btaxa (?:de )?administrativa\b|\btaxa de administracao\b|\bdespesas administrativas\b",
    "contribuição patronal": r"\b(?:aliquota|contribuicao)(?: previdenciaria)? (?:patronal|do ente|do municipio|do estado|do distrito federal)\b",
    "contribuição suplementar": r"\b(?:aliquota|contribuicao)(?: patronal)? suplementar\b",
}

def foco(pergunta):
    p = normalizar(pergunta)
    alvos = [t for t, padrao in ASSUNTOS.items() if re.search(padrao, p)]
    return alvos[0] if len(alvos) == 1 else ""

def municipio_sem_uf(pergunta):
    p = normalizar(pergunta)
    if (re.search(r"/[a-z]{2}\b|\b(?:distrito federal|df|uniao|apenas|exclusivamente|somente|exceto|sem|compare|nao use)\b|https?://", p)
            or not re.search(r"\b(?:lei|leis|normas?|atos?|legislacao|regras?|requisitos?)\b", p)
            or not re.search(r"\b(?:aposentadoria|pensao|vigente|vigencia)\b", p)):
        return ""
    m = re.search(r"\b(?:servidores(?: publicos)?(?: municipais)?|municipio|cidade|rpps|prefeitura) (?:de|do|da) "
                  r"([a-z][a-z' -]{1,65})[.?! ]*$", p)
    if not m or re.search(r"\b(?:e|ou|previdencia|regime|estados?|servidores|municipios?|rpps|brasil)\b", m[1]):
        return ""
    return " ".join(pergunta.strip(" .?!\n").split()[-len(m[1].split()):])

def prioridade(doc, assunto, referencias, identificar):
    nome = normalizar(doc.lei)
    citada = bool(referencias & identificar(doc.lei))
    classe = nome.startswith(("lc ", "lei complementar ", "lei "))
    if assunto in ("aposentadoria", "pensao") or "transicao" in assunto:
        classe |= nome.startswith("emenda ")
    return (not citada, not bool(re.search(r"previdenc|rpps|custeio", nome)),
            not classe, nome)

def peso(assunto, texto):
    p = normalizar(texto)
    if not assunto or not re.search(ASSUNTOS[assunto], p):
        return 0
    if re.search(r"\b(?:previdencia complementar|[a-z]*previcom|rpc)\b", p) and not re.search(
            r"\b(?:regime proprio|rpps)\b", p):
        return 0
    return (1 + 4 * bool(re.search(r"\d(?:[\d.,]*)\s*%|por cento", p))
            + 2 * bool(re.search(r"\b(?:rpps|regime proprio|segurados|previdenciari[ao])\b", p))
            + int(assunto == "taxa de administração" and "taxa de administracao" in p))

def recortar(assunto,d):
    from .fontes_110 import delimitar
    if not d.get("trecho") or d.get("so_pista"):return d
    alvo=re.search(r"(?i)\bart(?:igo|\.)\s*(\d+(?:-[a-z])?)",d.get("fonte","").partition(" — ")[0])
    trecho=delimitar(d["trecho"],alvo[1] if alvo else "",ASSUNTOS[assunto],normalizar)
    if not trecho and alvo and not re.search(r"(?i)\bart(?:igo|\.)\s*\d+",d["trecho"]):
        trecho=d["trecho"]
    return {**d,"trecho":trecho}

def pertinentes(assunto, leituras):
    leituras=[recortar(assunto,d) for d in leituras]
    return sorted((d for d in leituras if not d.get("so_pista") and d.get("fonte")
                   and re.search(r"\bart(?:igo|\.)\s*\d", d["fonte"]+" "+d.get("trecho", ""), re.I)
                   and peso(assunto, d.get("trecho", ""))),
                  key=lambda d: -peso(assunto, d["trecho"]))

def selecionar(assunto, leituras, identificar):
    """Liga as cláusulas de eficácia aos atos que contêm a matéria pesquisada."""
    regras = pertinentes(assunto, leituras)
    atos = set()
    for d in regras[:4]:
        atos.update(identificar(d.get("ato") or d["fonte"]))
    vinculadas = [d for d in leituras if not d.get("so_pista") and d not in regras
                  and atos.intersection(identificar(d.get("ato") or d["fonte"]))
                  and (d.get("situacao_oficial") or re.search(
                      r"vigor|vigenc|eficac|produz.{0,18}efeitos|revog|altera", normalizar(d["trecho"])))]
    return regras, vinculadas

def trecho_literal(assunto, regra):
    texto = " ".join(recortar(assunto,regra)["trecho"].split())
    m = re.search(ASSUNTOS[assunto], normalizar(texto))
    inicio = max(0, m.start()-120) if m and len(texto)>1100 else 0
    fim = inicio + 1100
    recorte = texto[inicio:fim]
    if inicio or fim<len(texto):
        return f"Excerto do dispositivo · {regra['fonte']}\n«{recorte}»"
    return f"Dispositivo localizado · {regra['fonte']}\n«{recorte}»"

# Reconhece também o formato por extenso de uma emenda municipal.
EMENDA = re.compile(
    r"\b(?:emenda(?: (?:a |da )?lei organica)?(?: do municipio de [a-z '’-]+?)?|elo)\s+"
    r"(?:(?:n[.°o]*|numero)\s*)?(\d+)(?:\s*/\s*|\s*,?\s+de\s+(?:\d{1,2} de \w+ de )?)((?:19|20)\d{2})\b")

def atos(texto, identificar):
    return identificar(texto) | {("emenda", num, ano) for num, ano in EMENDA.findall(normalizar(texto))}

def filtrar_atribuicoes(obj, docs, identificar):
    """Bloqueia atribuições numeradas sem documento citado, inclusive em ressalvas."""
    citadas = {f.strip() for f in obj.fontes}
    validas = set()
    transcricoes = []
    for d in docs:
        if (d.get("so_pista") or not d.get("trecho", "").strip()
                or d.get("fonte", "").strip() not in citadas):
            continue
        validas.update(atos(d.get("ato") or d["fonte"], identificar))
        transcricoes.append(" ".join(d["trecho"].split()))

    def sem_prova(linha):
        # Uma remissão dentro de uma transcrição literal não identifica, por si só, o ato aplicável.
        def conferir_citacao(m):
            trecho = " ".join(m[1].replace("[…]", "").split())
            return "" if len(trecho) >= 24 and any(trecho in t for t in transcricoes) else m[0]
        texto = re.sub(r"«([^»]+)»", conferir_citacao, linha)
        return bool(atos(texto, identificar) - validas)

    resposta = obj.resposta.splitlines()
    if not any(map(sem_prova, [*resposta, *obj.limitacoes, *obj.fontes])):
        return obj
    aviso = "Identificação do ato pendente de comprovação documental."
    return obj.model_copy(update={
        "resposta": "\n".join(aviso if sem_prova(l) else l for l in resposta),
        "limitacoes": list(dict.fromkeys([l for l in obj.limitacoes if not sem_prova(l)] + [aviso])),
        "fontes": [f for f in obj.fontes if not sem_prova(f)]})


def dispositivo(d, identificar):
    """O artigo é o do próprio recorte, nunca uma remissão no meio do texto."""
    fonte = d.get("fonte", "").split(" — http")[0]
    refs = identificar(d.get("ato") or fonte)
    if len(refs) != 1 or d.get("so_pista"):
        return {}
    padrao = r"\bart(?:igo|\.)\s*(\d+(?:[-‑][a-z])?)(?:º|°|o\b)?(?=[\s.,:;–—-]|$)"
    rotulos = re.findall(padrao, fonte, re.I)
    inicio = re.match(padrao, d.get("trecho", "").lstrip(" *#\n\t"), re.I)
    if inicio:
        rotulos.append(inicio[1])
    numeros = {n.replace("‑", "-").lower() for n in rotulos}
    if len(numeros) != 1:
        return {}
    tipo, numero, ano = next(iter(refs))
    return dict(tipo=tipo, numero=numero, ano=ano, artigo=numeros.pop())


def comparar_trecho(local, oficial):
    """Compara os textos recuperados. Nenhum resultado deste teste atesta vigência."""
    def corpo(d):
        t = re.sub(r"^\s*art(?:igo|\.)\s*\d+(?:[-‑][a-z])?(?:º|°|o\b)?[.:–—\s]*", "", d["trecho"], flags=re.I)
        return " ".join(t.split())
    a, b = corpo(local), corpo(oficial)
    if a == b and len(a) >= 30:
        return "coincidente"
    if len(a) >= 30 and a in b:
        return "trecho localizado"
    return "conferência necessária"


def prioridade_referencia(ref, texto):
    """Atribui o qualificativo apenas ao ato que vem logo depois dele."""
    tipo, numero, ano = ref
    s = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", normalizar(texto))
    prefixo = r"\b" + ("(?:lei complementar|lc)" if tipo == "lei complementar" else tipo)
    marcador = r"\s+(?:(?:numero|n[.o°º]*)\s*)?" + re.escape(numero) + r"(?!\d)"
    if re.search(r"regulamentad[ao]s?\s+(?:pel[ao]\s+|por\s+)?" + prefixo + marcador, s):
        return 4
    if re.search(prefixo + r"\s+(?:municipal|distrital)" + marcador, s):
        return 3
    if re.search(prefixo + r"\s+federal" + marcador, s):
        return -1
    return 0


def condensar_limites(itens):
    """Agrupa somente avisos equivalentes. Guarda detalhes, datas e falhas de acesso."""
    unicos, vistos = [], set()
    for item in itens:
        texto = normalizar(item).strip(" .")
        chave = texto
        if not re.search(r"\d|https?://|\b(?:plano|financeiro|previdenciario|vigencia|alteracao|exceto|salvo|desde)\b", texto):
            if re.fullmatch(r"(?:a taxa efetivamente cobrada nao (?:esta|foi) comprovada|nao ha prova(?:, nas fontes (?:enviadas|fornecidas),)? da taxa efetivamente cobrada)(?: nas fontes (?:fornecidas|enviadas))?", texto):
                chave = "taxa efetiva sem prova"
        if chave and chave not in vistos:
            unicos.append(item)
            vistos.add(chave)
    # Só omita o resumo genérico se as duas lacunas específicas já estiverem visíveis.
    if all(any(normalizar(l).startswith(t + " ·") for l in unicos) for t in ("aposentadoria", "pensao")):
        unicos = [l for l in unicos if not re.fullmatch(
            r"(?:as fontes (?:fornecidas|enviadas) nao comprovam qual ato define|falta prova d[oa] ato que define) as idades e as regras (?:gerais )?de concessao de aposentadoria e pensao(?:. falta prova especifica dessas disposicoes)?[.]?",
            normalizar(l))]
    return unicos
