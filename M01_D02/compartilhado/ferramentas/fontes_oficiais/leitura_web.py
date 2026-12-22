"""Descoberta e leitura de documentos públicos para o agente do notebook."""
import io
import os
import re
from datetime import datetime, timezone
from urllib.parse import urldefrag, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup
from langchain_core.messages import HumanMessage, ToolMessage
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from ..consulta_base_normativa.leitura_pdfs_ct import normalizar

class DestinoRecusado(ValueError):
    """Redirecionamento ou origem que não pode seguir para um extrator externo."""


WEB = "consultar_fonte_oficial_web"
ART = re.compile(r"(?im)^[ \t]*(?:[*#]+\s*)?Art(?:igo|\.)[ \t]*(\d+(?:[-‑][A-Za-z])?)(?:º|°|o\b)?(?=[.\s:–—-]|$)")
LIMITE_BYTES = 12_000_000
LIMITE_TEXTO = 1_200_000


def url_oficial(url):
    try:
        p = urlsplit(url)
        host = (p.hostname or "").lower()
        return (p.scheme == "https" and not p.username and not p.password and p.port in (None, 443)
                and any(host == d or host.endswith("." + d) for d in ("gov.br", "leg.br", "jus.br")))
    except ValueError:
        return False


def _secret_do_colab(nome):
    try:
        from google.colab import userdata
        return userdata.get(nome)
    except (ImportError, KeyError, RuntimeError, TimeoutError):
        return None
    except Exception as erro:
        if type(erro).__name__ in {"SecretNotFoundError", "NotebookAccessError", "TimeoutException"}:
            return None
        raise


_secrets_web = {}


def preparar_chaves_web():
    """Lê os Secrets opcionais na célula de inicialização, antes das ferramentas."""
    for nome in ("BRAVE_SEARCH_API_KEY", "TAVILY_API_KEY"):
        _secrets_web[nome] = None if os.getenv(nome) else _secret_do_colab(nome)


def chave(nome):
    valor = os.getenv(nome)
    if valor:
        return valor
    if nome in _secrets_web:
        return _secrets_web[nome]
    return _secret_do_colab(nome)


def descobrir(cliente, consulta):
    token = chave("BRAVE_SEARCH_API_KEY")
    if not token:
        raise ValueError("BRAVE_SEARCH_API_KEY indisponível para localizar URLs.")
    r = cliente.get("https://api.search.brave.com/res/v1/web/search",
                    params={"q": consulta[:400], "count": 10, "country": "BR", "search_lang": "pt-br"},
                    headers={"X-Subscription-Token": token})
    r.raise_for_status()
    urls = [a.get("url", "") for a in r.json().get("web", {}).get("results", [])]
    return list(dict.fromkeys(urldefrag(u).url for u in urls if url_oficial(u)))[:3]


def baixar(cliente, url):
    for _ in range(6):
        if not url_oficial(url):
            raise DestinoRecusado("Destino fora dos domínios oficiais admitidos.")
        with cliente.stream("GET", url, follow_redirects=False) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["location"])
                continue
            r.raise_for_status()
            dados = bytearray()
            for bloco in r.iter_bytes():
                dados.extend(bloco)
                if len(dados) > LIMITE_BYTES:
                    raise ValueError("Documento excede o limite de leitura.")
            return url, bytes(dados), r.headers.get("content-type", "")
    raise ValueError("Excesso de redirecionamentos.")


def paginas(dados, mime):
    if dados.startswith(b"%PDF"):
        pdf = PdfReader(io.BytesIO(dados))
        textos = []
        tamanho = 0
        for n, p in enumerate(pdf.pages, 1):
            texto = p.extract_text() or ""
            tamanho += len(texto)
            if tamanho > LIMITE_TEXTO:
                raise ValueError("PDF excede o limite de texto.")
            textos.append((n, texto))
        return str((pdf.metadata or {}).get("/Title", "")), textos
    if "html" not in mime and b"<html" not in dados[:3000].lower():
        raise ValueError("Formato sem leitor local.")
    html = BeautifulSoup(dados, "html.parser")
    titulo = html.title.get_text(" ", strip=True) if html.title else ""
    for tag in html.select("script,style,nav,footer,header,del,s,strike"):
        tag.decompose()
    for tag in html.select("p,div,li,br,tr,h1,h2,h3"):
        tag.insert_before("\n")
        tag.insert_after("\n")
    texto = html.get_text().strip()
    if len(texto) > LIMITE_TEXTO:
        raise ValueError("HTML excede o limite de texto.")
    return titulo, [(None, texto)]


def extrair(cliente, url):
    token = chave("TAVILY_API_KEY")
    if not token:
        raise ValueError("TAVILY_API_KEY indisponível para a extração complementar.")
    r = cliente.post("https://api.tavily.com/extract", headers={"Authorization": "Bearer " + token},
                     json={"urls": [url], "extract_depth": "basic", "format": "text"})
    r.raise_for_status()
    for item in r.json().get("results", []):
        if urldefrag(item.get("url", "")).url == urldefrag(url).url:
            texto = item.get("raw_content") or ""
            if texto and len(texto) <= LIMITE_TEXTO:
                return "", [(None, texto)]
    raise ValueError("Extração sem texto verificável para a URL solicitada.")


def selecionar(doc, ente, assunto, artigo):
    """Localiza cabeçalhos no documento e preserva os trechos com suas páginas."""
    titulo, partes = doc["titulo"], doc["paginas"]
    nome = normalizar(ente.split("/")[0]).removeprefix("municipio de ")
    if nome == "df":
        nome = "distrito federal"
    escopo = normalizar(titulo + " " + " ".join(t[:3500] for _, t in partes[:2]))
    sigla = ente.rpartition("/")[2].strip().lower() if "/" in ente else ""
    if len(sigla) == 2:
        estados = dict(zip("ac al ap am ba ce df es go ma mt ms mg pa pb pr pe pi rj rn rs ro rr sc sp se to".split(),
            "acre|alagoas|amapa|amazonas|bahia|ceara|distrito federal|espirito santo|goias|maranhao|mato grosso|mato grosso do sul|minas gerais|para|paraiba|parana|pernambuco|piaui|rio de janeiro|rio grande do norte|rio grande do sul|rondonia|roraima|santa catarina|sao paulo|sergipe|tocantins".split("|")))
        dominio = (urlsplit(doc["url"]).hostname or "").split(".")
        if sigla not in dominio and not re.search(r"\b" + re.escape(sigla) + r"\b", escopo) and "estado de " + estados.get(sigla, "?") not in escopo:
            return []
    if nome and nome not in {"uniao", "federal", "brasil"} and nome not in escopo:
        return []
    # O número do artigo pode existir em várias leis do mesmo ente.
    from ..consulta_base_normativa.norma_identificada import ATO
    from ..consulta_base_normativa.leitura_pdfs_ct import normalizar_titulo
    identificacao = normalizar_titulo(titulo + " " + doc["url"] + " " + " ".join(t[:1200] for _, t in partes[:1]))
    if not re.search(r"\b(?:lei|decreto|portaria|resolucao|emenda|constituicao|instrucao normativa|diario oficial|lc)\b", identificacao.replace("_", " ")):
        return []
    solicitadas = list(ATO.finditer(normalizar_titulo(assunto)))
    if solicitadas:
        if not any(re.search(r"(?<!\d)" + re.escape(a[2]) + r"(?!\d).{0,100}?" + a[3], identificacao) for a in solicitadas):
            return []
    if re.search(r"/(?:noticias?|news|imprensa)/", doc["url"], re.I) or re.search(r"not[ií]cias?\s*[|–—-]", titulo, re.I):
        return []
    alvo = re.sub(r"(?i)^(?:artigo|art\.?)\s*", "", artigo.strip()).strip(". º°").casefold()
    termos = set(re.findall(r"[a-z]{4,}", normalizar(assunto))) - {
        "qual", "quais", "norma", "oficial", "dispositivo", "artigo", "exercicio", "para", "sobre", "plano",
        "valor", "esses", "essas", "dessa", "dessas", "fixa", "trata", "distrito", "federal"}
    texto = "\n".join(t for _, t in partes)
    limites = []
    inicio = 0
    for pagina, parte in partes:
        limites.append((inicio, inicio + len(parte), pagina))
        inicio += len(parte) + 1
    encontrados = []
    itens = list(ART.finditer(texto))
    for i, m in enumerate(itens):
        if alvo and alvo != m[1].casefold():
            continue
        fim = itens[i + 1].start() if i + 1 < len(itens) else len(texto)
        literal = texto[m.start():fim].strip()
        pontos = len(termos & set(re.findall(r"[a-z]+", normalizar(literal))))
        if not alvo and not pontos:
            continue
        # O recorte exibido nunca é apresentado como íntegra quando houve corte.
        fisicas = [p for a, b, p in limites if p and a < m.start() + min(len(literal), 5500) and b > m.start()]
        encontrados.append((pontos, {"artigo": m[1], "paginas": fisicas, "trecho": literal[:5500],
                                     "parcial": len(literal) > 5500}))
    return [e for _, e in sorted(encontrados, key=lambda x: -x[0])[:2]]


def consultar(ente, assunto, url, artigo, mensagens, cliente=None):
    urls = [urldefrag(url.strip()).url] if url.strip() else []
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    registro = {"data_acesso": agora, "descoberta": "URL informada" if urls else "Brave",
                "documentos": [], "evidencias": [], "pendencias": [], "tentativas": []}
    if urls and not url_oficial(urls[0]):
        registro["pendencias"].append("Informe uma URL HTTPS em gov.br, leg.br ou jus.br.")
        return registro["pendencias"][0], registro
    cache, buscas = {}, {}
    for m in reversed(mensagens):
        if isinstance(m, HumanMessage):
            break
        if isinstance(m, ToolMessage) and m.name == WEB and isinstance(m.artifact, dict):
            for d in m.artifact.get("documentos", []):
                for u in (d["url"], d["pedido"]):
                    cache.setdefault(u, d)
            if m.artifact.get("consulta") and m.artifact.get("candidatos"):
                buscas.setdefault(m.artifact["consulta"], m.artifact["candidatos"])
    consulta = f"{ente} {assunto} {artigo} legislação RPPS".strip()
    if cliente is None:
        with httpx.Client(timeout=18, headers={"User-Agent": "ConsultaRPPS/0.14"}) as c:
            return consultar(ente, assunto, url, artigo, mensagens, cliente=c)
    try:
        if not urls:
            registro["consulta"] = consulta
            urls = buscas.get(consulta) or descobrir(cliente, consulta)
            registro["candidatos"] = urls
        for pedido in urls:
            doc = cache.get(pedido)
            registro["tentativas"].append(pedido)
            destino = pedido
            if doc is None:
                try:
                    destino, dados, mime = baixar(cliente, pedido)
                    titulo, partes = paginas(dados, mime)
                    doc = {"url": destino, "pedido": pedido, "titulo": titulo, "paginas": partes,
                           "provedor": "Leitor local", "acesso": agora}
                except DestinoRecusado as erro:
                    registro["pendencias"].append(str(erro))
                    continue
                except (httpx.HTTPError, ValueError, OSError, KeyError, PyPdfError) as erro:
                    registro["pendencias"].append(f"Leitura local de {pedido}: {type(erro).__name__}.")
            evidencias = selecionar(doc, ente, assunto, artigo) if doc else []
            texto_local = " ".join(t for _, t in doc["paginas"]) if doc else ""
            leitura_insuficiente = (not texto_local.strip() or
                (not ART.search(texto_local) and (len(texto_local.strip()) < 160 or
                re.search(r"javascript|enable scripts|verifica[cç][aã]o de seguran[cç]a", texto_local, re.I))))
            noticia = re.search(r"/(?:noticias?|news|imprensa)/", destino, re.I)
            if not evidencias and leitura_insuficiente and not noticia and pedido not in cache and url_oficial(destino):
                try:
                    titulo, partes = extrair(cliente, destino)
                    alternativo = {"url": destino, "pedido": pedido, "titulo": (doc or {}).get("titulo") or titulo,
                                   "paginas": partes, "provedor": "Tavily Extract basic", "acesso": agora}
                    alternativas = selecionar(alternativo, ente, assunto, artigo)
                    if alternativas or not doc:
                        doc, evidencias = alternativo, alternativas
                except (httpx.HTTPError, ValueError, KeyError) as erro:
                    registro["pendencias"].append(str(erro) if isinstance(erro, ValueError) else f"Extração indisponível ({type(erro).__name__}).")
            if doc:
                registro["documentos"].append(doc)
            for e in evidencias:
                registro["evidencias"].append({**e, "url": doc["url"], "titulo": doc["titulo"],
                    "acesso": doc["acesso"], "provedor": doc["provedor"], "reutilizado": pedido in cache})
            if evidencias:
                break
    except (httpx.HTTPError, ValueError, KeyError) as erro:
        registro["pendencias"].append(str(erro) if isinstance(erro, ValueError) else f"Busca indisponível ({type(erro).__name__}).")
    linhas = []
    for e in registro["evidencias"]:
        pag = ", ".join(map(str, e["paginas"]))
        linhas += [f"{e['titulo'] or 'Documento oficial'} · art. {e['artigo']}" + (f" · p. {pag}" if pag else ""),
                   e["trecho"], f"{e['provedor']} · {e['acesso']} · {e['url']}"]
        if e["parcial"]:
            linhas.append("Trecho parcial do dispositivo.")
    if not linhas:
        registro["pendencias"].append("Dispositivo aplicável pendente de confirmação.")
    return "\n".join([*linhas, *registro["pendencias"]]), registro
