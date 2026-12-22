"""Desdobra um intervalo somente se cada página pertence ao mesmo artigo e PDF."""

import re

# Exemplo real da Groq: LC 769/2008, art. 59, p. 21‑22 (arquivo nome.pdf).
TRACOS = r"\-‐‑‒–—"
INTERVALO = re.compile(
    r"(?P<dispositivo>(?:PDF\s+\[[^\]\n]+\]\s+[^,;\n]+|(?:LC|Lei Complementar)\s+(?:n[.º°]+\s*)?\d+/\d{4}),\s*"
    r"(?:art\.|artigo)\s*\d+(?:-[A-Z]+)?[º°]?(?:,\s*inciso\s+[IVXLCDM]+)?),\s*"
    rf"(?:pp?\.|p[áa]g(?:ina)?s?\.?)\s*(?P<inicio>[1-9]\d{{0,8}})\s*(?:[{TRACOS}]|até\b|a\b)\s*"
    r"(?P<fim>[1-9]\d{0,8})\b"
    r"(?:\s*\(\s*arquivo\s*:?\s+(?P<arquivo>[^()\r\n]+?\.pdf)\s*\))?"
    rf"(?!\s*\(\s*arquivo\b|\s*(?:[{TRACOS}/,]|a\b|até\b|e\b)\s*\d)",
    re.IGNORECASE,
)


def chave_da_pagina(rotulo):
    # A Groq pode usar espaços inseparáveis entre a sigla, o ano e a página.
    chave = " ".join(rotulo.casefold().split())
    chave = re.sub(r"^lei complementar ", "lc ", chave)
    chave = re.sub(r"^lc n[.º°]+\s*", "lc ", chave)
    return re.sub(r", (?:artigo|art\.)\s*(\d+(?:-[a-z]+)?)[º°]?", r", art. \1", chave)


def paginas_do_intervalo(mencao, arquivos):
    inicio, fim = int(mencao["inicio"]), int(mencao["fim"])
    documento = mencao["arquivo"]
    resultados = []
    for arquivo, paginas in arquivos.items():
        if documento is not None and documento != arquivo:
            continue
        # Também evita percorrer números enormes que o PDF nunca devolveu.
        if not 1 <= fim - inicio + 1 <= len(paginas):
            continue
        rotulos = {}
        for numero in range(inicio, fim + 1):
            chave = chave_da_pagina(f"{mencao['dispositivo']}, p. {numero}")
            if chave not in paginas:
                break
            rotulo, texto = paginas[chave]
            rotulos[rotulo] = texto
        else:
            resultados.append(rotulos)
    # Omitir o arquivo é permitido se houver uma única origem possível.
    return resultados[0] if len(resultados) == 1 else {}


def conferir_intervalos(fontes, texto, arquivos):
    """Confere campos e prosa e conserva o texto das páginas do arquivo identificado."""
    erro = ""
    textos_selecionados = {}

    def conferir_mencao(mencao):
        nonlocal erro
        paginas = paginas_do_intervalo(mencao, arquivos)
        for pagina, trecho in paginas.items():
            if pagina in textos_selecionados and textos_selecionados[pagina] != trecho:
                erro = mencao.group()
        if not paginas:
            erro = mencao.group()
        textos_selecionados.update(paginas)
        return paginas

    expandidas = []
    for fonte in fontes:
        intervalo = INTERVALO.fullmatch(fonte.strip())
        if intervalo is None:
            expandidas.append(fonte)
        else:
            expandidas.extend(conferir_mencao(intervalo))

    texto = INTERVALO.sub(lambda m: "; ".join(conferir_mencao(m)), texto)
    return list(dict.fromkeys(expandidas)), texto, erro, textos_selecionados
