"""Leitura por endereço no acervo nacional d47e245, sem abrir índices de vetores."""
import gzip
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path
from time import perf_counter
from urllib.parse import quote

from compartilhado.ferramentas.consulta_base_normativa.artigos_da_mesma_lei_cv import identidade_do_titulo
from compartilhado.ferramentas.consulta_base_normativa.artigos_dos_trechos import CABECALHO, numero_artigo

COMMIT = "d47e24519601409b8366f2e635b18b06f9d2cdd0"
HASH_ESTADO = "3a73bceca2fd68f79827a1f57c3b39e1a35ab0093a714bd72de0af01c693f0ac"
from .catalogo_117 import localizar
CATALOGO = localizar(Path(__file__).parent)


@lru_cache(maxsize=1)
def catalogo():
    with gzip.open(CATALOGO, "rt", encoding="utf-8") as arquivo:
        return json.load(arquivo)


@lru_cache(maxsize=2)
def lotes(pasta):
    dados = (pasta / "estado_fragmentacao.json").read_bytes()
    if hashlib.sha256(dados).hexdigest() != HASH_ESTADO:
        raise ValueError("O estado da fragmentação difere da cópia conferida do acervo.")
    return json.loads(dados)["lotes"]


def ler_lote(pasta, lote, campo):
    nome = lote[campo]
    dados = (pasta / nome).read_bytes()
    if hashlib.sha256(dados).hexdigest() != lote["arquivos_sha256"][nome]:
        raise ValueError("A integridade de um lote do acervo não foi confirmada.")
    return [json.loads(linha) for linha in gzip.decompress(dados).splitlines()]


@lru_cache(maxsize=64)
def localizar(pasta, caminho, sha):
    # Os lotes desta edição estão ordenados pelo SHA do documento. A chave completa
    # e o caminho são conferidos antes de usar o registro encontrado.
    partes = lotes(pasta)
    inicio, fim = 0, len(partes) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        docs = ler_lote(pasta, partes[meio], "arquivo_documentos")
        if sha < docs[0]["sha"]:
            fim = meio - 1
        elif sha > docs[-1]["sha"]:
            inicio = meio + 1
        else:
            for doc in docs:
                if doc["sha"] == sha and doc["caminho_exemplo"] == caminho and doc["cobertura_literal_corpo"]:
                    return meio, doc
            break
    raise ValueError("O caminho e a identidade da lei não coincidiram com o lote nacional.")


@lru_cache(maxsize=8)
def corpo_do_documento(pasta, numero_lote, sha, hash_corpo):
    partes = ler_lote(pasta, lotes(pasta)[numero_lote], "arquivo_trechos")
    trechos = sorted((t for t in partes if t["sha_documento"] == sha), key=lambda t: t["indice"])
    fim = 0
    texto = []
    for t in trechos:
        a, b = t["inicio_corpo"], t["fim_corpo"]
        if not a <= fim <= b or b - a != len(t["texto"]):
            raise ValueError("O documento tem intervalos de texto incompatíveis.")
        texto.append(t["texto"][fim - a:])
        fim = b
    corpo = "".join(texto)
    if hashlib.sha256(corpo.encode()).hexdigest() != hash_corpo:
        raise ValueError("O texto reconstituído difere da origem.")
    return corpo, [(t["inicio_corpo"], t["fim_corpo"], t["indice"]) for t in trechos]


# Endereços do inventário d47e245. O texto vem dos lotes originais do FAISS.
ENDERECOS = {
    "CF/1988": (517, "constituicao.md", "7640b498b022aaa94babf7772fd225f6780606e2"),
    "EC 103/2019": (1100, "federal/_recuperacoes_tabelas_series_20261020_001/emc-103-2019-11-12.md",
                    "fafb2d38e62a8ea383c31fabeb20bbb98a4977f4"),
}

def identificar_carta(texto):
    from unicodedata import normalize
    n = normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    alvos = set()
    if re.search(r"\b(?:cf|crfb|constituicao (?:federal|da republica))\b(?!\s*(?:/|de )\s*(?!1988|88)\d)", n):
        alvos.add("CF/1988")
    if re.search(r"\b(?:ec|emenda constitucional)\s*(?:n[.o ]*)?103\s*(?:/|-|de )\s*(?:20)?19\b", n):
        alvos.add("EC 103/2019")
    if len(alvos) != 1 or re.search(r"\badct\b|disposicoes constitucionais transitorias", n):
        return None
    return next(iter(alvos))

def referencias_constitucionais(pergunta):
    """Resolve citações simples. Não atribui um artigo à outra norma numa comparação."""
    from compartilhado.ferramentas.consulta_base_normativa.artigos_dos_trechos import CITACAO_ARTIGOS, ITEM
    norma = identificar_carta(pergunta)
    if not norma or re.search(r"\b(?:lei|lc|decreto|portaria|adct)\b", pergunta, re.I):
        return []
    artigos = []
    for m in CITACAO_ARTIGOS.finditer(pergunta):
        artigos.extend(re.findall(ITEM, m["lista"] or m["unico"], re.I))
    return [(norma, numero_artigo(a)) for a in dict.fromkeys(artigos)]

def distribuir_trechos_95(recortes, intervalos, caminho, url, titulo, indice, sha, fontes, documentos):
    """Atribuir cada parte do artigo ao trecho que a contém, sem duplicar sobreposições."""
    partes, vinculos = {}, {}
    for numero, inicio, literal in sorted(recortes, key=lambda r:r[1]):
        cursor, fim = inicio, inicio + len(literal)
        vinculos[numero] = []
        for a, b, j in intervalos:
            if cursor >= fim:
                break
            if b <= cursor:
                continue
            if a > cursor:
                raise ValueError("Falta um intervalo do artigo solicitado.")
            ate = min(fim,b)
            parte = literal[cursor-inicio:ate-inicio]
            cursor = ate
            if parte.strip():
                rotulo = f"{caminho}, trecho {j}"
                fontes[rotulo] = url
                documentos[rotulo] = {"lote":indice,"sha":sha}
                partes.setdefault(rotulo,[]).append(parte)
                vinculos[numero].append(rotulo)
        if cursor != fim or not vinculos[numero]:
            raise ValueError("Não foi possível conferir o artigo inteiro.")
    blocos = [f"{r}\nDocumento de origem: {url}\nNorma: {titulo}\n" + "\n".join(t)
              for r,t in partes.items()]
    return blocos, vinculos


def ler_carta(pasta, norma, referencias):
    import time
    inicio = time.perf_counter()
    indice, caminho, sha = ENDERECOS[norma]
    lote = lotes(pasta)[indice]
    doc = next((d for d in ler_lote(pasta, lote, "arquivo_documentos") if d["sha"] == sha
                and d["caminho_exemplo"] == caminho and d["cobertura_literal_corpo"]), None)
    if not doc:
        raise ValueError("Origem constitucional divergente no inventário.")
    corpo, intervalos = corpo_do_documento(pasta, indice, sha, doc["corpo_sha256"])
    # O ADCT reinicia a numeração. Os artigos transcritos na EC não são artigos próprios.
    if norma == "CF/1988":
        corpo = corpo.split("# ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS")[0]
    else:
        corpo = corpo.split("\nBrasília, em ")[0]
    titulos = [t for t in CABECALHO.finditer(corpo) if t[0].startswith("**Art.")]
    artigos, blocos, fontes, documentos, evidencias = {}, [], {}, {}, []
    url = f"https://github.com/EduardoRamos84/leis-brasil/blob/{COMMIT}/{quote(caminho)}"
    recortes = []
    for n in dict.fromkeys(numero_artigo(a) for _, a in referencias):
        pos = [j for j, m in enumerate(titulos) if numero_artigo(m[1]) == n]
        if len(pos) != 1:
            return None
        i = pos[0]
        a = titulos[i].start()
        b = titulos[i+1].start() if i+1 < len(titulos) else len(corpo)
        literal = re.split(r"(?m)^(?:#{1,6} |\*\*(?:TÍTULO |CAPÍTULO |Seção |Subseção ))", corpo[a:b])[0].strip()
        if not literal[len(titulos[i][0]):].strip(" \n.*"):
            return None
        recortes.append((n, a, literal))
        artigos[n] = literal
    blocos, vinculos = distribuir_trechos_95(recortes, intervalos, caminho, url, norma, indice, sha, fontes, documentos)
    for n, literal in artigos.items():
        origem = f"{norma} · art. {n} · {', '.join(vinculos[n])} — {url}"
        evidencias.append({"fonte":origem, "trecho":literal, "artigo":n, "norma":norma})
    return "\n\n".join(blocos), {"fontes":fontes, "documentos":documentos, "artigos_exatos_41":artigos, "trechos_por_artigo_95":vinculos,
        "norma_exata_41":norma, "constitucionais_95":evidencias,
        "cobertura":["Artigo lido no acervo nacional. Vigência a conferir."],
        "tempos_artigo_41":{"localizar e conferir":time.perf_counter()-inicio}}

def buscar_exato(pasta, referencias):
    """None permite à ferramenta usar o fluxo habitual para referências fora do catálogo."""
    if not referencias:
        return None
    cartas = {identificar_carta(n) for n, _ in referencias}
    if len(cartas) == 1 and None not in cartas:
        try:
            return ler_carta(pasta, cartas.pop(), referencias)
        except (OSError, ValueError, IndexError, KeyError, EOFError) as erro:
            aviso = f"Não foi possível conferir o artigo constitucional no acervo. {erro}"
            return aviso, {"fontes":{}, "erro_artigo_41":aviso, "sem_evidencia":True}
    ids = {identidade_do_titulo(norma) for norma, _ in referencias}
    if len(ids) != 1 or None in ids:
        return None
    tipo, num, ano = ids.pop()
    chave = f"{tipo} {num}/{ano}"
    inicio = perf_counter()
    try:
        alvo = catalogo().get(chave)
    except (OSError, ValueError, EOFError) as erro:
        aviso = f"Falha ao abrir o catálogo federal da versão. {erro}"
        return aviso, {"fontes": {}, "erro_artigo_41": aviso, "tempos_artigo_41": {"abrir catálogo": perf_counter() - inicio}}
    if not alvo:
        return None
    caminho, sha = alvo
    url = f"https://github.com/EduardoRamos84/leis-brasil/blob/{COMMIT}/{quote(caminho)}"
    fase = "localização do documento"
    try:
        indice, doc = localizar(pasta, caminho, sha)
        localizado = perf_counter()
        fase = "leitura e conferência do artigo"
        corpo, intervalos = corpo_do_documento(pasta, indice, sha, doc["corpo_sha256"])
        titulos = list(CABECALHO.finditer(corpo))
        artigos, blocos, fontes, documentos = {}, [], {}, {}
        recortes = []
        for numero in dict.fromkeys(numero_artigo(n) for _, n in referencias):
            posicoes = [i for i, t in enumerate(titulos) if numero_artigo(t[1]) == numero]
            if len(posicoes) != 1:
                return None  # artigo ambíguo ou com outra forma de numeração
            i = posicoes[0]
            a = titulos[i].start()
            b = titulos[i + 1].start() if i + 1 < len(titulos) else len(corpo)
            literal = corpo[a:b].strip()
            if not corpo[titulos[i].end():b].strip(" \n.*"):
                return None
            recortes.append((numero, a, literal))
            artigos[numero] = literal
        blocos, vinculos = distribuir_trechos_95(recortes, intervalos, caminho, url, doc['metadados']['titulo'], indice, sha, fontes, documentos)
        return "\n\n".join(blocos), {"fontes": fontes, "documentos": documentos, "artigos_exatos_41": artigos, "trechos_por_artigo_95":vinculos,
            "norma_exata_41": chave, "cobertura": ["Leitura por lei e artigo no acervo nacional do projeto."],
            "tempos_artigo_41": {"localizar": localizado - inicio, "ler e conferir": perf_counter() - localizado}}
    except (OSError, ValueError, KeyError, EOFError) as erro:
        aviso = f"Consulta ao acervo interrompida na etapa de {fase}. {erro}"
        return aviso, {"fontes": {}, "erro_artigo_41": aviso, "tempos_artigo_41": {fase: perf_counter() - inicio}}


def limpar_cache_de_leitura():
    for fn in (catalogo, lotes, localizar, corpo_do_documento):
        fn.cache_clear()
