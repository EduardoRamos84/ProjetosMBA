"""Busca de titulares no cadastro público. Conserva uma seção mínima sem contatos pessoais."""
import re
import unicodedata
from datetime import date, datetime
from html.parser import HTMLParser
from threading import Lock
from urllib.parse import urljoin, urlsplit
import httpx
from time import sleep
from pypdfium2 import PdfDocument, PdfiumError
from compartilhado.ferramentas.fontes_oficiais.leitura_web import baixar

_trava = Lock()
PORTAL = "https://goias.gov.br/governo/cadastro-de-autoridade/"
# Uma edição antiga não basta para responder no presente. Limite operacional, sem efeito jurídico.
JANELA = 45

def chave(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.casefold())
                   if unicodedata.category(c) != "Mn").strip()

def oficial(url, pdf=False):
    u = urlsplit(url)
    if u.scheme != "https" or u.netloc != "goias.gov.br" or not u.path.startswith("/governo/"):
        return False
    return not pdf or bool(re.fullmatch(
        r"/governo/wp-content/uploads/(?:[\w-]+/)*cadastro[-_]de[-_]autoridades[\w-]*\.pdf", u.path, re.I))

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, nome, attrs):
        if nome in ("a", "object", "embed"):
            url = urljoin(PORTAL, dict(attrs).get({"a":"href","object":"data","embed":"src"}[nome]) or "")
            if oficial(url, True):
                self.links.add(url)

def linha_do_cargo(texto, local):
    return [(c,n) for c,n,_,_ in extrair_ficha(texto,local)]

def extrair_ficha(texto, local):
    """Isola uma ficha pelo cabeçalho, pela jurisdição e pelo rótulo exato do cargo."""
    linhas = [" ".join(s.split()) for s in texto.splitlines() if s.strip()]
    alvo = chave(local["municipio"])
    df = local["uf"] == "DF" and alvo in {"df", "distrito federal"}
    if not df and local["uf"] != "GO":
        return []
    saidas = []
    for i, inicio in enumerate(linhas):
        if df:
            if chave(inicio) != "distrito federal":
                continue
        elif not re.fullmatch(re.escape(alvo)+r"\s*[–—-]\s*\d{1,2}/\d{2}(?:\s+.*)?", chave(inicio)):
            continue
        janela = linhas[i:i+10]
        for j, linha in enumerate(janela[1:], 1):
            if re.search(r"\s[–—-]\s*\d{1,2}/\d{2}(?:\s|$)", linha) and not re.match(r"^(?:Prefeit[oa]|Governador[a]?)\b", linha, re.I):
                break
            cargo = r"Governadora?" if df else r"Prefeit[oa]"
            achou = re.fullmatch(r"("+cargo+r")\s+([^()–—\d,;:@]{3,100}?)(?:\s*\([^()]*\))?\s+[–—-]\s+.+", linha, re.I)
            if not achou:
                if re.match(r"^(?:Vice|Prefeit[oa]|Governadora?)\b", linha, re.I):
                    break
                continue
            trecho = chave(" ".join(janela[:j]))
            sitio = re.sub(r"[^a-z0-9]", "", alvo)+".go.gov.br"
            if (df and ("palacio do buriti" not in trecho or ".df.gov.br" not in trecho)
                    or not df and not re.search(r"(?<![\w-])"+re.escape(sitio)+r"\b", trecho)):
                break
            nome = achou[2].strip()
            if re.fullmatch(r"[^\W\d_]+(?:['’ -][^\W\d_]+){1,9}", nome) and not re.search(
                    r"\b(vice|interin[oa]|ex|afastad[oa]|em exercicio|gabinete|substitut[oa])\b", chave(nome)):
                # Citar só o trecho literal do cargo e nome. Não guardar contatos, partido ou aniversário.
                literal = linha[:achou.end(2)].strip()
                if df:
                    sitio_df = re.search(r"\b[a-z0-9.-]+\.df\.gov\.br\b", trecho)
                    if not sitio_df:break
                    cabecalho = [inicio, "Palácio do Buriti", sitio_df[0]]
                else:
                    # Preservar o marcador original de município para a reextração.
                    marcador = re.match(r"^.+?\s*[–—-]\s*\d{1,2}/\d{2}", inicio)
                    if not marcador: break
                    cabecalho = [marcador[0], sitio]
                secao = "\n".join(cabecalho+[literal+" – […]"])
                saidas.append((achou[1].lower(), nome.title() if nome.isupper() else nome,
                               cabecalho[0] + " […] " + literal, secao))
            break
    return saidas

def paginas(dados):
    # PDFium exige acesso serial. Não manter documentos ou textos de terceiros em cache.
    with _trava, PdfDocument(dados) as leitor:
        if not 1 <= len(leitor) <= 180:
            raise ValueError("Edição fora do formato esperado.")
        for i in range(len(leitor)):
            pagina = leitor[i]
            try:
                texto = pagina.get_textpage().get_text_bounded()
            finally:
                pagina.close()
            yield texto

def ler_pdf(dados, url, local, hoje):
    if not oficial(url, True) or not dados.startswith(b"%PDF-"):
        raise ValueError("Documento oficial inválido.")
    try:
        textos = paginas(dados)
        capa = " ".join(next(textos).split())
        data = re.search(r"Atualizado em (\d{2}/\d{2}/\d{4})", capa, re.I)
        if not data or "cadastro de autoridades" not in chave(capa):
            raise ValueError("Edição sem data ou título.")
        base = datetime.strptime(data[1], "%d/%m/%Y").date()
        if not 0 <= (hoje-base).days <= JANELA:
            raise ValueError("Edição fora da janela de consulta.")
        registros = [(i,c,n,parte,secao) for i,p in enumerate(textos,2)
                     for c,n,parte,secao in extrair_ficha(p,local)]
    except (PdfiumError,IndexError,KeyError,TypeError,OverflowError) as erro:
        raise ValueError("Leitura do cadastro incompleta.") from erro
    finally:
        textos.close()
    if len(registros) != 1:
        raise ValueError("Sem ficha única de titular.")
    pagina,cargo,nome,parte,secao = registros[0]
    return {"nome":nome, "cargo":cargo, "recorte":parte, "secao_minima":secao, "consulta":hoje.isoformat(), "base":base.isoformat(),
            "municipio":local["municipio"],"uf":local["uf"],"pagina":pagina,"url":url}

def referencia(ficha):
    if ficha.get("via")=="portal":
        return f'Página institucional · {ficha["uf"]} · {ficha["base"]} — {ficha["url"]}' 
    data = date.fromisoformat(ficha["base"]).strftime("%d/%m/%Y")
    return (f"Cadastro de Autoridades · Governo de Goiás · atualização {data} · "
            f"p. {ficha['pagina']} — {ficha['url']}#page={ficha['pagina']}")

def conferir(ficha, local, fonte):
    try:
        if ficha.get("via")=="portal":
            return (ficha==ficha_portal(ficha["secao_minima"],local,ficha["url"],date.fromisoformat(ficha["consulta"]))
                    and referencia(ficha)==fonte)
        df = local["uf"] == "DF" and chave(local["municipio"]) in {"df","distrito federal"}
        if not df and local["uf"] != "GO":
            return False
        return (ficha["uf"] == local["uf"] and chave(ficha["municipio"]) == chave(local["municipio"])
                and ficha["cargo"] in (("governador","governadora") if df else ("prefeito","prefeita"))
                and 0 < ficha["pagina"] <= 180 and oficial(ficha["url"],True)
                and 0 <= (date.fromisoformat(ficha["consulta"])-date.fromisoformat(ficha["base"])).days <= JANELA
                and fonte == referencia(ficha))
    except (KeyError, TypeError, ValueError, AttributeError):
        return False

def obter(cliente, url):
    """Repetir só o GET temporariamente indisponível, dentro do prazo da ferramenta."""
    try:
        return baixar(cliente, url)
    except httpx.HTTPStatusError as erro:
        if erro.response.status_code not in (408,500,502,503,504):
            raise
        instrucoes = erro.response.headers.get("Retry-After","1")
        if instrucoes not in ("0","1","2"):
            raise
        espera = int(instrucoes)
    except (httpx.TimeoutException,httpx.NetworkError):
        espera = 1
    sleep(espera)
    return baixar(cliente,url)

def consultar(cliente, local):
    if local["uf"] not in ("DF", "GO"):
        raise ValueError("Fora do recorte.")
    url, html, _ = obter(cliente, PORTAL)
    if not oficial(url):
        raise ValueError("Página não reconhecida.")
    links = Links()
    links.feed(html.decode("utf-8", "replace"))
    if len(links.links) != 1:
        raise ValueError("Não há uma edição inequívoca.")
    url, dados, _ = obter(cliente, next(iter(links.links)))
    return ler_pdf(dados, url, local, hoje_brasilia_125())


from .ajustes_125 import hoje as hoje_brasilia_125

def dominio_portal(local,url):
    u=urlsplit(url)
    uf=local["uf"].lower()
    if u.scheme!="https" or not re.fullmatch(r"[a-z]{2}",uf) or u.netloc!=u.hostname:return False
    municipio=re.sub("[^a-z0-9]","",chave(local["municipio"]))
    sufixo=(uf if uf=="df" and municipio=="distritofederal" else municipio+"."+uf)+".gov.br"
    return u.hostname==sufixo or u.hostname.endswith("."+sufixo)

def ficha_portal(texto,local,url,hoje):
    """Exige uma ficha institucional datada. Notícia, vice, busca e fragmento isolado não bastam."""
    if not dominio_portal(local,url) or not re.search(r"/(?:governador[a]?|prefeit[ao]|gabinete|quem-e-quem)(?:[-/]|$)",urlsplit(url).path,re.I):return
    linhas=[" ".join(l.split()) for l in texto.splitlines() if l.strip()]
    cargo=r"Governadora?" if local["uf"]=="DF" else r"Prefeit[oa]"
    rotulo=re.escape(local["municipio"])
    datas=set()
    pares=set()
    for i,l in enumerate(linhas):
        dt=re.search(r"(?i)^(?:última atualização|atualização|atualizad[ao] em)\s*:?\s*(\d\d/\d\d/\d{4})\b",l)
        if dt:datas.add(dt[1])
        m=re.fullmatch(r"("+cargo+r")(?:(?: de| do| da) "+rotulo+r")?\s*(?:[:–—-] (.+))?",l,re.I)
        if m and i+1<len(linhas):
            nome=m[2] or linhas[i+1]
            if re.fullmatch(r"[A-ZÀ-Ý][a-zà-ÿ'-]+(?: (?:de |da |do |dos |das |e )?[A-ZÀ-Ý][a-zà-ÿ'-]+){1,5}",nome) and not re.search(
                    r"(?i)governo|palácio|gabinete|vice|secretari|município|telefone|distrito federal|prefeitura",nome):
                pares.add((m[1].casefold(),nome))
    if len(pares)!=1 or len(datas)!=1 or not any(chave(l)==chave(local["municipio"]) or
        re.fullmatch(r"(?:Governo|Prefeitura|"+cargo+r") (?:do|da|de) "+rotulo,l,re.I) for l in linhas):return
    base=datetime.strptime(datas.pop(),"%d/%m/%Y").date()
    if not 0<=(hoje-base).days<=JANELA:return
    papel,nome=pares.pop()
    trecho=papel.capitalize()+" · "+nome
    return dict(via="portal",municipio=local["municipio"],uf=local["uf"],cargo=papel,nome=nome,
        base=base.isoformat(),consulta=hoje.isoformat(),pagina=None,url=url,recorte=trecho,
        secao_minima=f'{local["municipio"]}\n{papel.capitalize()}\n{nome}\nAtualização {base:%d/%m/%Y}')

def alternativa(cliente,local,descobrir):
    from bs4 import BeautifulSoup
    cargo="governador" if local["uf"]=="DF" else "prefeito"
    busca=f'{local["municipio"]} {local["uf"]} gabinete {cargo} quem é quem site:{local["uf"].lower()}.gov.br'
    candidatos=[]
    for link in descobrir(cliente,busca):
        if dominio_portal(local,link) and link not in candidatos:candidatos.append(link)
        if len(candidatos)==2:break
    fichas=[]
    for link in candidatos:
        try:
            url,dados,mime=baixar(cliente,link)
            if not dominio_portal(local,url) or "html" not in mime.lower():continue
            soup=BeautifulSoup(dados,"html.parser")
            for tag in soup.select("script,style,nav,footer,noscript"):tag.decompose()
            f=ficha_portal(soup.get_text("\n",strip=True),local,url,hoje_brasilia_125())
            if f and conferir(f,local,referencia(f)):fichas.append(f)
        except (httpx.HTTPError,ValueError,OSError):continue
    if len({(f["cargo"],f["nome"]) for f in fichas})==1:return max(fichas,key=lambda f:f["base"])
