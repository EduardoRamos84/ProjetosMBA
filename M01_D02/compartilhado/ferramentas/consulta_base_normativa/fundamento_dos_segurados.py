"""Mantém o recorte da pergunta ao complementar a busca da contribuição dos segurados."""

import re
from decimal import Decimal

from langchain_core.messages import HumanMessage

from ..cadprev.calculo_patronal import quadro_da_conversa
from .faiss_nacional_cv import prefixos_do_ente
from .leitura_pdfs_ct import normalizar, normalizar_ente


GRUPOS = {
    "Ativos": r"\bativ[oa]s?\b",
    "Aposentados": r"\b(?:aposentad[oa]s?|inativ[oa]s?)\b",
    "Pensionistas": r"\bpensionistas?\b",
}
PERIODO = re.compile(r"\b(?:em|para|exercicio(?: do draa)?|ano|draa)\s+(?:de\s+)?((?:19|20)\d{2})\b")
PERCENTUAL = re.compile(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(?:%|por cento)")
ROTULOS = {"Segurados Ativos": ["Ativos"], "Aposentados": ["Aposentados"],
           "Pensionistas": ["Pensionistas"], "Aposentados e Pensionistas": ["Aposentados", "Pensionistas"]}


def categorias(texto):
    grupos = [g for g, padrao in GRUPOS.items() if re.search(padrao, texto)]
    if not grupos and re.search(r"\b(?:servidor(?:es)?|segurad[oa]s?)\b", texto):
        return list(GRUPOS)
    return grupos


def valores_do_quadro(texto, grupos):
    valores = {}
    plano = ""
    for linha in texto.splitlines():
        if linha.startswith("Plano "):
            plano = linha[6:]
        elif linha and not linha.startswith("  "):
            plano = ""
        elif plano:
            rubrica, _, valor = linha.strip().partition(": ")
            for grupo in ROTULOS.get(rubrica, []):
                if grupo in grupos:
                    por_plano = valores.setdefault(grupo, {})
                    anterior = por_plano.get(plano)
                    if anterior and anterior != valor:
                        por_plano[plano] = "registros divergentes no quadro"
                    else:
                        por_plano[plano] = valor
    return valores


def escopo_dos_segurados(mensagens, args):
    perguntas = [normalizar(m.text) for m in mensagens if isinstance(m, HumanMessage)]
    atual = perguntas[-1]
    if not re.search(r"\b(?:normas?|leis?|legislacao|fundament\w*|base legal|oficializ\w*)\b", atual):
        return None
    if re.search(r"\b(?:patronal|taxa de administracao|(?:aliquota|contribuicao) do ente)\b", atual):
        return None
    fala_de_valores = re.search(r"\b(?:aliquotas?|contribuic\w*|percentua[il]\w*|valores)\b", atual)
    retomada = re.fullmatch(r"(?:e )?(?:qual|quais) (?:[ea] |sao )?(?:a[s]? )?(?:normas?|leis?|fundamento)"
                            r"(?: (?:fundamenta|oficializa|ampara|estabelece)(?:m)?(?: (?:isso|esses valores|essas aliquotas))?)?[ ?!.]*", atual)
    if not (fala_de_valores or retomada):
        return None
    grupos = categorias(atual)
    quadro = quadro_da_conversa(mensagens)
    if not grupos and quadro and len(perguntas) >= 2:
        # Uma pergunta curta retoma a última categoria pedida, mesmo com Categoria: Todas no quadro.
        if re.search(r"\b(?:ess[ea]s?|est[ea]s?|fundamenta|oficializa)\b", atual) or len(atual.split()) <= 5:
            grupos = categorias(perguntas[-2])
    if not grupos:
        return None

    local = args.get("ente_da_norma", "").strip()
    if normalizar(local) in {"uniao", "brasil", "federal"} or re.search(r"\b(?:rgps|inss)\b", atual):
        return None
    anos = set(PERIODO.findall(atual))
    anos_busca = set(PERIODO.findall(normalizar(args.get("pergunta", ""))))
    if len(anos or anos_busca) > 1:
        return None
    ano = next(iter(anos or anos_busca), "")
    valores = {}
    if quadro:
        ente, texto = quadro
        nome = f"{ente['municipio']}/{ente['uf']}"
        nomes = {normalizar_ente(nome), normalizar_ente(ente["municipio"])}
        if ente["uf"] == "DF":
            nomes.add("df")
        periodo = re.search(r"^Exercício (?:consultado|do DRAA): (\d{4})\.", texto, re.M)
        # Na retomada sem local novo, o quadro é a fonte do ente e do ano, mesmo
        # que a consulta proposta pelo modelo os tenha omitido ou trocado.
        retoma_quadro = retomada and not re.search(r"/[a-z]{2}\b", atual)
        if periodo and (retoma_quadro or not local or normalizar_ente(local) in nomes):
            local = "Distrito Federal" if ente["uf"] == "DF" else nome
            if retoma_quadro and not anos:
                ano = periodo[1]
            if not ano or ano == periodo[1]:
                ano = periodo[1]
                valores = valores_do_quadro(texto, grupos)
    if normalizar_ente(local) in {"df", "distrito federal/df"}:
        local = "Distrito Federal"
    if re.search(r"\b(?:distrito federal|df)\b", atual) and normalizar(local) != "distrito federal":
        return None
    if re.search(r"/[a-z]{2}\b", atual) and normalizar_ente(local) not in atual and not (
            local == "Distrito Federal" and "distrito federal/df" in atual):
        return None
    if normalizar(local) != "distrito federal" and not re.fullmatch(r".+?/[A-Za-z]{2}", local):
        return None
    return {"ente": local, "exercicio": ano, "categorias": grupos, "valores": valores}


def descricao_do_escopo(escopo):
    linhas = [f"Ente: {escopo['ente']}. Exercício: {escopo['exercicio'] or 'não indicado'}. "
              f"Categorias: {', '.join(escopo['categorias'])}."]
    for grupo, planos in escopo["valores"].items():
        linhas.append(f"{grupo} (DRAA): " + ", ".join(f"Plano {p}: {v}" for p, v in planos.items()) + ".")
    return "\n".join(linhas)


def regras_do_faiss(escopo, blocos):
    local = escopo["ente"]
    nome, _, uf = local.rpartition("/")
    df = normalizar(local) == "distrito federal"
    prefixos = prefixos_do_ente({"ambito": "distrital" if df else "municipal", "uf": "DF" if df else uf.upper(),
                                 "ente": nome})
    for ref, texto in blocos.items():
        if not ref.startswith(tuple(prefixos)):
            continue
        corpo = re.sub(r"~~.*?~~", "", texto.partition("\n")[2], flags=re.S).replace("*", "")
        for dispositivo in re.split(r"(?im)^\s*(?=art\.\s*\d)", corpo):
            artigo = normalizar(dispositivo)
            if not artigo.startswith("art.") or re.search(r"\b(?:revogad|suspens|polici|militar)\w*", artigo):
                continue
            ano = escopo["exercicio"]
            if ano:
                anual = re.search(rf"\b(?:exercicio(?: financeiro)? de|vigente em|vigora em|aplica-se em) {ano}\b", artigo)
                intervalos = re.findall(r"\b(?:nos exercicios de|em vigor de|vigente de) (\d{4}) (?:a|ate) (\d{4})\b", artigo)
                if not anual and not any(inicio <= ano <= fim for inicio, fim in intervalos):
                    continue
            for frase in re.split(r";|(?<!\bart)\.\s+", artigo):
                taxas = PERCENTUAL.findall(frase)
                if (len(taxas) == 1 and re.search(r"\b(?:aliquota|contribuicao)\b", frase)
                        and not re.search(r"\b(?:patronal|multa|ate|isencao|exceto|excetuad\w*|nao)\b", frase)):
                    yield frase, Decimal(taxas[0].replace(",", "."))


def categorias_pendentes(escopo, blocos):
    """Omitir a leitura local exige valores atribuídos ao grupo, plano e período pedidos."""
    regras = list(regras_do_faiss(escopo, blocos))
    pendentes = []
    for grupo in escopo["categorias"]:
        planos = escopo["valores"].get(grupo, {})
        distintos = len(set(planos.values())) > 1
        for plano, valor in (planos or {"": ""}).items():
            taxas = {taxa for frase, taxa in regras if re.search(GRUPOS[grupo], frase)
                     and (("plano " not in frase and not distintos)
                          or (plano and "plano " + normalizar(plano) in frase))}
            esperado = PERCENTUAL.fullmatch(valor)
            if len(taxas) != 1 or (valor and (not esperado or Decimal(esperado[1].replace(",", ".")) not in taxas)):
                pendentes.append(grupo)
                break
    return pendentes


def filtros_dos_segurados(escopo, grupos):
    df = normalizar(escopo["ente"]) == "distrito federal"
    # No catálogo do DF as duas expressões são cabeçalhos literais do custeio.
    termos = {"Ativos": "contribuição previdenciária dos segurados ativos" if df else "servidores ativos",
              "Aposentados": "contribuição previdenciária dos segurados inativos" if df else "aposentados",
              "Pensionistas": "pensionistas"}
    if df and "Aposentados" in grupos:
        termos["Pensionistas"] = termos["Aposentados"]
    if df and "Pensionistas" in grupos and "Aposentados" not in grupos:
        termos["Pensionistas"] = "inativos e dos pensionistas"
    return [{"ente": escopo["ente"], "expressao": termo, "norma": ""}
            for termo in dict.fromkeys(termos[g] for g in grupos)]
