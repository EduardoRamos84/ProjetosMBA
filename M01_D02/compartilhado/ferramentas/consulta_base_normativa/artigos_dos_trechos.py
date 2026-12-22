"""Relaciona artigos citados individualmente ou em lista aos cabeçalhos do turno."""

import re

ROTULO_NACIONAL = r"[A-Za-z0-9_%~./-]+\.md, trecho \d+\b"
ROTULO = rf"(?:LC \d+/\d{{4}}, trecho \d+|{ROTULO_NACIONAL})"
BLOCO = re.compile(rf"^({ROTULO})\nDocumento de origem: ([^\n]+)\n", re.MULTILINE)
NUMERO = r"\d+(?:[º°o])?(?:[-‑][A-Z])?"
CABECALHO = re.compile(
    rf"^[ \t]*(?:\*{{1,2}})?Art\.[ \t]*({NUMERO})(?=[.\s*–—:]|$)",
    re.MULTILINE | re.IGNORECASE,
)
ITEM = rf"{NUMERO}(?![\wº°])"
SEPARADOR = r"(?:\s*,\s*(?:e\s+)?|\s+e\s+)"
CITACAO_ARTIGOS = re.compile(
    rf"\b(?:(?:arts\.|artigos\b)\s*(?P<lista>{ITEM}(?:{SEPARADOR}{ITEM})*)"
    rf"|(?:art\.|artigo\b)\s*(?P<unico>{ITEM}))", re.IGNORECASE,
)
LC = re.compile(
    r"\b(?:LC|Lei Complementar)\s+(?:do\s+(?:DF|Distrito Federal)\s+)?"
    r"(?:n[.º°o]*\s*)?(\d+(?:\.\d{3})*/\d{4})\b",
    re.IGNORECASE,
)
SUBDIVISAO = re.compile(r"§|\b(?:parágrafos?|incisos?|alíneas?)\b", re.IGNORECASE)
PARAGRAFO_NA_RESPOSTA = re.compile(r"parágrafo único\s+(?:prevê|dispõe|determina|estabelece)\b", re.IGNORECASE)
PARAGRAFO_DO_ARTIGO = re.compile(r"parágrafo único do[ \t]+", re.IGNORECASE)
PARAGRAFO_NA_FONTE = re.compile(
    r"^[ \t]*(?:\*{1,2})?Parágrafo único\.[ \t]+[^*\s][^\n]*", re.MULTILINE | re.IGNORECASE
)
# Evita conferir apenas o começo de um intervalo ou de uma lista não reconhecida.
CONTINUACAO = re.compile(
    r"\s*(?:[,;/–—‑-]|e\b|ou\b|e/ou\b)\s*\d|"
    r"\s*(?:a|ao|até)\s+(?:(?:o\s+)?(?:art\.\s*|artigo\s+))?\d",
    re.IGNORECASE,
)
OUTRA_NORMA = re.compile(
    r"\b(?:leis?|constituição|constituições|emenda|EC|CF|decreto|portaria|resolução|código|"
    r"medida provisória|instrução normativa|súmula|regulamento|estatuto)\b", re.IGNORECASE,
)
RETOMADA = re.compile(r"\s+(?:(?P<mesma>da\s+mesma\s+lei)|localizado)\b|\s*(?=[.;!?]|\Z)", re.IGNORECASE)
FIM_DE_ORACAO = re.compile(r"[;!?\n]|\.(?=\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ])")
QUEBRA_DE_PARAGRAFO = re.compile(r"\n[ \t]*\n")


def textos_entregues(conteudo: str, fontes: dict[str, str]) -> dict[str, str]:
    """Recorta os blocos do retorno da ferramenta, conferindo rótulo e URL."""
    conteudo = conteudo.replace("\r\n", "\n")
    blocos = list(BLOCO.finditer(conteudo))
    textos = {}
    for i, bloco in enumerate(blocos):
        rotulo, url = bloco.groups()
        if rotulo in textos or fontes.get(rotulo) != url:
            return {}
        fim = blocos[i + 1].start() if i + 1 < len(blocos) else len(conteudo)
        textos[rotulo] = conteudo[bloco.end():fim]
    return textos if textos.keys() == fontes.keys() else {}


def numero_artigo(numero: str) -> str:
    return re.sub(r"(?<=\d)[º°o]", "", numero, flags=re.IGNORECASE).upper().replace("‑", "-")


def artigos_retomados_por_paragrafo(resposta, mencoes):
    """Identifica o artigo nomeado diretamente ou retomado na frase seguinte."""
    retomados = set()
    for subdivisao in SUBDIVISAO.finditer(resposta):
        inicio = subdivisao.start()
        direto = PARAGRAFO_DO_ARTIGO.match(resposta, inicio)
        if direto:
            artigo = next((m for m in mencoes if m.start() == direto.end() and m["unico"]), None)
            if artigo is None:
                return None
            retomados.add(artigo.start())
            continue
        fronteira = re.search(r"\.[ \t]+O[ \t]+$", resposta[:inicio], re.IGNORECASE)
        if not fronteira or not PARAGRAFO_NA_RESPOSTA.match(resposta, inicio):
            return None
        fim = fronteira.start()
        comeco = 0
        for separador in FIM_DE_ORACAO.finditer(resposta, 0, fim):
            comeco = separador.end()
        antecedentes = [m for m in mencoes if comeco <= m.start() < fim]
        if len(antecedentes) != 1 or not antecedentes[0]["unico"]:
            return None
        frase = resposta[comeco:fim]
        sem_normas = re.sub(r"\bda mesma lei\b", "", LC.sub("", frase), flags=re.IGNORECASE)
        if len({lei[1] for lei in LC.finditer(frase)}) > 1 or OUTRA_NORMA.search(sem_normas):
            return None
        retomados.add(antecedentes[0].start())
    return retomados


def paragrafo_unico_do_artigo(texto: str, numero: str) -> str | None:
    """Delimita o artigo no próprio trecho antes de procurar o parágrafo."""
    artigos = list(CABECALHO.finditer(texto))
    indices = [i for i, artigo in enumerate(artigos) if numero_artigo(artigo[1]) == numero]
    if len(indices) != 1:
        return None
    i = indices[0]
    fim = artigos[i + 1].start() if i + 1 < len(artigos) else len(texto)
    corpo = texto[artigos[i].end():fim]
    corpo = re.split(r"(?m)^[ \t]*#{1,6}[ \t]+", corpo, maxsplit=1)[0]
    paragrafos = list(PARAGRAFO_NA_FONTE.finditer(corpo))
    if len(paragrafos) != 1:
        return None
    return paragrafos[0][0].strip("* \t\r")


def lei_da_mencao(mencao, resposta, leis, lei_do_turno):
    """Usa o mesmo qualificador de lei para todos os números de uma enumeração."""
    depois = resposta[mencao.end():]
    tem_qualificador = re.match(r"\s+(?:da|do|de)\s+", depois, re.IGNORECASE)
    antes = set()
    apos = set()
    for norma in leis:
        if norma.start() >= mencao.end() and re.fullmatch(
            r"\s*(?:,|d[ae])?\s*", resposta[mencao.end():norma.start()], re.IGNORECASE
        ):
            apos.add(norma[1].replace(".", ""))
        if norma.end() <= mencao.start() and re.fullmatch(
            r"\s*,\s*", resposta[norma.end():mencao.start()]
        ):
            antes.add(norma[1].replace(".", ""))
    if tem_qualificador and not apos:
        return None
    explicitas = antes | apos
    if explicitas:
        return next(iter(explicitas)) if len(explicitas) == 1 else None
    return lei_do_turno


def lei_da_retomada(mencao, anterior, lei_anterior, resposta, leis_por_numero):
    """Confere uma menção curta com uma identificação expressa do mesmo artigo."""
    retomada = RETOMADA.match(resposta, mencao.end())
    if not lei_anterior or not mencao["unico"] or not retomada:
        return None
    numero = numero_artigo(mencao["unico"])
    if leis_por_numero.get(numero) != {lei_anterior}:
        return None
    if not retomada["mesma"]:
        numeros_anteriores = re.findall(NUMERO, anterior["lista"] or anterior["unico"], re.IGNORECASE)
        if numero not in {numero_artigo(item) for item in numeros_anteriores}:
            return None

    # Inclui a oração do antecedente para detectar duas leis comparadas lado a lado.
    inicio = 0
    for limite in FIM_DE_ORACAO.finditer(resposta, 0, anterior.start()):
        inicio = limite.end()
    fim = FIM_DE_ORACAO.search(resposta, retomada.end())
    contexto = resposta[inicio:mencao.start()] + " " + resposta[retomada.end():fim.start() if fim else None]
    leis_no_contexto = {lei[1].replace(".", "") for lei in LC.finditer(contexto)}
    if leis_no_contexto != {lei_anterior} or OUTRA_NORMA.search(LC.sub("", contexto)):
        return None
    return lei_anterior


def lei_entre_parenteses(mencao, resposta, leis_por_numero):
    """Confere uma citação curta com a lei apresentada no parágrafo e citada para o artigo."""
    if not mencao["unico"]:
        return None
    antes = resposta[:mencao.start()].rstrip(" \t")
    depois = resposta[mencao.end():].lstrip(" \t")
    if not antes.endswith("(") or not depois.startswith(")"):
        return None
    candidatas = leis_por_numero.get(numero_artigo(mencao["unico"]), set())
    if len(candidatas) != 1:
        return None
    inicio = QUEBRA_DE_PARAGRAFO.split(antes)[-1]
    fim = QUEBRA_DE_PARAGRAFO.split(depois, maxsplit=1)[0]
    leis_antes = {lei[1].replace(".", "") for lei in LC.finditer(inicio)}
    leis_depois = {lei[1].replace(".", "") for lei in LC.finditer(fim)}
    if leis_antes != candidatas or leis_depois - candidatas:
        return None
    if OUTRA_NORMA.search(LC.sub("", inicio + " " + fim)):
        return None
    return next(iter(candidatas))


def lei_da_frase_anterior(mencao, resposta) -> tuple[bool, str | None]:
    """Indica se a forma local exige cabeçalho e qual lei pôde ser identificada."""
    if not mencao["unico"] or not re.match(r"[ \t]+determina\b", resposta[mencao.end():], re.IGNORECASE):
        return False, None
    antes = QUEBRA_DE_PARAGRAFO.split(resposta[:mencao.start()])[-1].replace("\n", " ")
    if not re.search(r"\bo[ \t]+$", antes, re.IGNORECASE):
        return False, None
    limites = list(FIM_DE_ORACAO.finditer(antes))
    if not limites or limites[-1][0] != ".":
        return False, None
    inicio = limites[-2].end() if len(limites) > 1 else 0
    anterior = antes[inicio:limites[-1].start()]
    norma = LC.search(anterior)
    if not norma:
        return False, None

    fim = QUEBRA_DE_PARAGRAFO.split(resposta[mencao.start():], maxsplit=1)[0]
    paragrafo = antes + fim
    leis = {item[1].replace(".", "") for item in LC.finditer(paragrafo)}
    restante = LC.sub("", paragrafo)
    outra_lc = re.search(r"\bLCs?\b|(?<![\w/])\d+(?:\.\d{3})*/\d{4}\b", restante, re.IGNORECASE)
    if len(leis) != 1 or OUTRA_NORMA.search(restante) or outra_lc:
        return True, None
    if not re.match(r"[ \t]+trata\b", anterior[norma.end():], re.IGNORECASE):
        return False, None
    return True, norma[1].replace(".", "")


def vincular_artigos(
    resposta: str, textos: dict[str, str], paginas_do_turno=(), paginas_citadas=()
) -> tuple[dict[str, str], str]:
    """Só conclui a conferência quando cada artigo citado tem uma fonte identificável."""
    mencoes = list(CITACAO_ARTIGOS.finditer(resposta))
    retomados = artigos_retomados_por_paragrafo(resposta, mencoes)
    if retomados is None:
        return {}, "Citação de subdivisão exige conferir o texto do dispositivo."
    if not mencoes:
        return {}, ""
    if not textos:
        return {}, "Faltam os textos identificados dos trechos entregues."

    leis = list(LC.finditer(resposta))
    leis_nomeadas = {lei[1].replace(".", "") for lei in leis}
    leis_recebidas = {rotulo.split(",")[0][3:] for rotulo in textos}
    leis_recebidas.update(pagina.partition(", ")[0].removeprefix("LC ") for pagina in paginas_do_turno)
    # Somente páginas já citadas e conferidas podem fundamentar um artigo.
    paginas_por_artigo = {}
    for pagina in paginas_citadas:
        lei, artigo, _ = pagina.split(", ", 2)
        paginas_por_artigo.setdefault(f"{artigo} da {lei}", []).append(pagina)
    lei_do_turno = None
    if len(leis_nomeadas) == 1 and leis_nomeadas == leis_recebidas and not OUTRA_NORMA.search(LC.sub("", resposta)):
        lei_do_turno = next(iter(leis_nomeadas))

    explicitas = [lei_da_mencao(mencao, resposta, leis, None) for mencao in mencoes]
    leis_por_numero = {}
    for mencao, lei in zip(mencoes, explicitas):
        if lei:
            for item in re.findall(NUMERO, mencao["lista"] or mencao["unico"], re.IGNORECASE):
                leis_por_numero.setdefault(numero_artigo(item), set()).add(lei)

    vinculos = {}
    for indice, mencao in enumerate(mencoes):
        numeros = re.findall(NUMERO, mencao["lista"] or mencao["unico"], re.IGNORECASE)
        if CONTINUACAO.match(resposta[mencao.end():]) or (mencao["lista"] and len(numeros) < 2):
            return {}, "Intervalo ou enumeração incompleta exige conferência."
        exige_cabecalho, lei_local = lei_da_frase_anterior(mencao, resposta)
        lei = lei_local if exige_cabecalho else lei_da_mencao(mencao, resposta, leis, lei_do_turno)
        if not lei:
            lei = lei_entre_parenteses(mencao, resposta, leis_por_numero)
        if not lei and indice:
            lei = lei_da_retomada(mencao, mencoes[indice - 1], explicitas[indice - 1],
                                  resposta, leis_por_numero)
        if not lei:
            return {}, f"A lei de “{mencao[0]}” precisa de conferência."
        for item in numeros:
            numero = numero_artigo(item)
            cabecalho = f"art. {numero} da LC {lei}"
            paginas = paginas_por_artigo.get(cabecalho, [])
            if len(paginas) > 1:
                return {}, f"{cabecalho}: há mais de uma referência de PDF citada para o artigo."
            precisa_paragrafo = mencao.start() in retomados
            if paginas and not precisa_paragrafo and not exige_cabecalho:
                vinculos[cabecalho] = paginas[0]
                continue
            encontrados = [
                rotulo for rotulo, texto in textos.items()
                if rotulo.startswith(f"LC {lei}, ")
                and any(numero_artigo(m[1]) == numero for m in CABECALHO.finditer(texto))
            ]
            if len(encontrados) != 1:
                return {}, f"{cabecalho}: {len(encontrados)} trechos com o cabeçalho entre os entregues."
            rotulo = encontrados[0]
            if precisa_paragrafo:
                chave = f"parágrafo único do {cabecalho}"
                if paragrafo_unico_do_artigo(textos[rotulo], numero) is None:
                    return {}, f"{chave}: não localizado de forma única sob esse cabeçalho."
                vinculos[chave] = rotulo
            vinculos[cabecalho] = paginas[0] if paginas and not exige_cabecalho else rotulo
    return vinculos, ""


# Com fontes nacionais, uma lei pode ter homônimas em vários entes.
# O rótulo contém o caminho, e a identificação da norma vem do título entregue.
TIPO_NORMA = r"Lei Complementar|Lei Ordinária|Lei|LC|Decreto-Lei|Decreto|Portaria|Resolução|Emenda Constitucional|EC"
IDENTIDADE_NORMA = re.compile(
    rf"\b({TIPO_NORMA})\s+(?:federal\s+)?(?:n[º°o.]\s*)?([\d.]+)(?:\s*/\s*|\s*,?\s*de\s+"
    r"(?:(?:\d{1,2}/\d{1,2}/)|(?:\d{1,2}\s+de\s+\w+\s+de\s+))?)(\d{4})\b",
    re.IGNORECASE,
)


def identidade_norma(texto):
    if re.match(r"(?:Constituição (?:Federal|da República Federativa do Brasil)|CF(?:/1988|/88))\b", texto, re.I):
        return ("constituição federal", "", "1988")
    m = IDENTIDADE_NORMA.match(texto)
    if m is None:
        return None
    tipo = m[1].casefold()
    tipo = {"lc": "lei complementar", "lei ordinária": "lei", "ec": "emenda constitucional"}.get(tipo, tipo)
    return tipo, m[2].replace(".", ""), m[3]


def conferir_artigos_nacionais(resposta, textos, fontes, referencias, paginas):
    mencoes = list(CITACAO_ARTIGOS.finditer(resposta))
    if not mencoes:
        return referencias, {}
    # Cada vínculo requer a norma e um cabeçalho únicos. Preserva as referências
    # de origem já conferidas quando o texto exige uma interpretação adicional.
    if SUBDIVISAO.search(resposta) or paginas:
        return referencias, {"pendencia": "Conferir o vínculo do artigo com a subdivisão ou com as fontes de formatos distintos."}
    vinculos = {}
    for mencao in mencoes:
        resto = resposta[mencao.end():]
        qualificador = re.match(r"\s+d[ao]\s+", resto, re.I)
        norma = identidade_norma(resto[qualificador.end():]) if qualificador else None
        if norma is None or CONTINUACAO.match(resto):
            return referencias, {"pendencia": "A identificação de cada artigo e da respectiva norma exige conferência."}
        trechos_da_norma = {}
        for rotulo, bloco in textos.items():
            titulo, _, corpo = bloco.partition("\n")
            if identidade_norma(titulo.removeprefix("Norma: ")) == norma:
                trechos_da_norma[rotulo] = corpo
        documentos = {ref.rsplit(", trecho ", 1)[0] for ref in trechos_da_norma}
        if len(documentos) != 1:
            return referencias, {"pendencia": "A identificação da norma corresponde a mais de uma cópia ou ficou sem correspondência."}
        for numero in re.findall(NUMERO, mencao["lista"] or mencao["unico"], re.I):
            numero = numero_artigo(numero)
            alvos = [
                rotulo for rotulo, corpo in trechos_da_norma.items()
                if any(numero_artigo(m[1]) == numero for m in CABECALHO.finditer(corpo))
            ]
            if len(alvos) != 1 or f"{alvos[0]} — {fontes[alvos[0]]}" not in referencias:
                return referencias, {"pendencia": f"Conferir a norma, o ente e o cabeçalho do art. {numero} nas fontes citadas."}
            rotulo = alvos[0]
            chave = f"art. {numero} de {rotulo.split(', trecho ')[0]}"
            vinculos[chave] = rotulo
    return referencias, {"artigos": vinculos}


def conferir_fontes_dos_artigos(resposta, textos, fontes, referencias, *, paginas_do_turno=()):
    """Devolve as referências dos artigos e o histórico da conferência para o TXT."""
    if any(re.fullmatch(ROTULO_NACIONAL, ref) for ref in fontes):
        # O verificador detalhado anterior usa rótulos de leis complementares do DF.
        # Só há equivalência com o rótulo nacional quando o arquivo e o trecho são unívocos.
        aliases = {}
        for ref in fontes:
            m = re.fullmatch(r"estaduais/DF/leis-complementares/(\d{4})/lc-(\d+)-[^/]+\.md, trecho (\d+)", ref)
            if m:
                aliases[ref] = f"LC {m[2]}/{m[1]}, trecho {m[3]}"
        if len(aliases) == len(fontes) == len(set(aliases.values())) and textos.keys() == fontes.keys():
            antigos = {alias: ref for ref, alias in aliases.items()}
            equivalentes = {f"{alias} — {fontes[ref]}": f"{ref} — {fontes[ref]}" for alias, ref in antigos.items()}
            citadas = {atual: antiga for antiga, atual in equivalentes.items()}
            conteudos = {aliases[ref]: t.partition("\n")[2] for ref, t in textos.items()}
            urls = {aliases[ref]: url for ref, url in fontes.items()}
            prosa = re.sub(ROTULO_NACIONAL, lambda m: aliases.get(m[0], m[0]), resposta)
            validadas, diag = conferir_artigos_lc(
                prosa, conteudos, urls, [citadas.get(ref, ref) for ref in referencias], paginas_do_turno=paginas_do_turno
            )
            if "artigos" in diag:
                diag["artigos"] = {k: antigos.get(v, v) for k, v in diag["artigos"].items()}
                for k in ("referencias_anteriores", "outras_fontes_propostas"):
                    diag[k] = [equivalentes.get(v, v) for v in diag[k]]
            return [equivalentes.get(v, v) for v in validadas], diag
        return conferir_artigos_nacionais(resposta, textos, fontes, referencias, paginas_do_turno)
    return conferir_artigos_lc(resposta, textos, fontes, referencias, paginas_do_turno=paginas_do_turno)


def conferir_artigos_lc(resposta, textos, fontes, referencias, *, paginas_do_turno=()):
    paginas_citadas = [referencia for referencia in referencias if referencia in paginas_do_turno]
    vinculos, pendencia = vincular_artigos(resposta, textos, paginas_do_turno, paginas_citadas)
    citadas_na_prosa = set(re.findall(rf"\b{ROTULO}\b", resposta, re.IGNORECASE))
    if vinculos and not citadas_na_prosa.issubset(vinculos.values()):
        pendencia = "Há um trecho citado na resposta fora dos cabeçalhos identificados."
    if pendencia:
        return referencias, {"pendencia": pendencia}
    if not vinculos:
        return referencias, {}

    principais = [f"{ref} — {fontes[ref]}" if ref in fontes else ref for ref in vinculos.values()]
    conferidas = list(dict.fromkeys(principais + paginas_citadas))
    return conferidas, {
        "artigos": vinculos,
        "referencias_anteriores": referencias,
        "outras_fontes_propostas": [ref for ref in referencias if ref not in conferidas],
    }
