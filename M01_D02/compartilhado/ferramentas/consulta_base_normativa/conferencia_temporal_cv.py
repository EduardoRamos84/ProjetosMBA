"""Confere a data de ingresso na PCDF nos dispositivos reconhecidos do acervo nacional."""

import re
from datetime import date

MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")
DATA_NO_LIMITE = re.compile(r"(até|a partir de) (\d{1,2}) de (\w+) de (\d{4})\b")
PUBLICACAO = "a partir da data de publicação da Emenda Constitucional nº 103,"
CAMINHO_PCDF = "estaduais/DF/leis-complementares/2026/lc-1067-2026-04-28.md"
ARTIGOS_PCDF = {
    52: "ingressaram nas carreiras da Polícia Civil ",
    53: "ingressaram nas carreiras da Polícia Civil do Distrito Federal ",
    55: "cujo ingresso tenha ocorrido ",
}
RESULTADO = {True: "dentro", False: "fora", None: "indeterminado"}
DATA_DA_CONSULTA = re.compile(r"\b(?:\d{1,2}/\d{1,2}/\d{4}|\d{1,2} de \w+ de \d{4})\b")
PCDF = r"(?:pcdf|polícia civil do (?:df|distrito federal)(?: \(pcdf\))?)"
NA_PCDF = rf"(?:na|nas carreiras da|na carreira da) {PCDF}"
EVENTO = r"(?:ingressou|ingresso)"
EM = r"(?:em|no dia|na data de)"
ANTES_DA_DATA = re.compile(rf"\b(?:{EVENTO} {NA_PCDF}|{PCDF},? (?:que |com )?{EVENTO}) {EM}$")


def data_ingresso_pcdf(consulta: str) -> date | None:
    texto = " ".join(consulta.casefold().split())
    datas = list(DATA_DA_CONSULTA.finditer(texto))
    if len(datas) != 1 or re.search(r"\b(?:não|nunca|sem) (?:ter )?ingress", texto):
        return None
    data = datas[0]
    antes = texto[:data.start()].rstrip()
    depois = texto[data.end():].lstrip()
    if re.match(r"(?:ou (?:antes|depois|após|mais (?:cedo|tarde))|em diante)\b", depois):
        return None
    if not (ANTES_DA_DATA.search(antes) or
            (re.search(rf"\b{EVENTO} {EM}$", antes) and re.match(rf"{NA_PCDF}\b", depois))):
        return None
    try:
        valor = data.group()
        if "/" in valor:
            dia, mes, ano = map(int, valor.split("/"))
        else:
            dia_txt, mes_txt, ano_txt = valor.split(" de ")
            dia, mes, ano = int(dia_txt), MESES.index(mes_txt) + 1, int(ano_txt)
        return date(ano, mes, dia)
    except ValueError:
        return None


def ler_limite(texto: str, artigo: int, inicio: str) -> tuple[str, str, date | None]:
    cabecalho = f"Art. {artigo}. "
    linhas = [linha.strip("* ") for linha in texto.splitlines()]
    caputs = [linha for linha in linhas if linha.startswith(cabecalho)]
    if len(caputs) != 1 or caputs[0].count(inicio) != 1:
        raise ValueError(f"Não foi possível identificar uma única condição de ingresso no art. {artigo}.")
    caput = caputs[0]
    condicao = caput.split(inicio, 1)[1]
    if condicao.startswith(PUBLICACAO):
        return caput, "publicação", None
    correspondencia = DATA_NO_LIMITE.match(condicao)
    if correspondencia is None:
        raise ValueError(f"Condição temporal não reconhecida no art. {artigo}: {condicao}")
    operador, dia, mes, ano = correspondencia.groups()
    if mes not in MESES:
        raise ValueError(f"Mês não reconhecido no art. {artigo}: {mes}.")
    return caput, operador, date(int(ano), MESES.index(mes) + 1, int(dia))


def comparar_ingresso(ingresso: date, operador: str, limite: date | None) -> tuple[bool | None, str]:
    if operador == "publicação" and limite is None:
        return None, "a data de publicação não está expressa no caput"
    if limite is None:
        raise ValueError("Falta a data do limite.")
    if operador == "até":
        return ingresso <= limite, f"{ingresso:%d/%m/%Y} <= {limite:%d/%m/%Y}"
    if operador == "a partir de":
        return ingresso >= limite, f"{ingresso:%d/%m/%Y} >= {limite:%d/%m/%Y}"
    raise ValueError(f"Operador não reconhecido: {operador}.")


def conferencia_do_artigo(ingresso: date, texto: str, artigo: int, inicio: str) -> str:
    _, operador, limite = ler_limite(texto, artigo, inicio)
    resultado, calculo = comparar_ingresso(ingresso, operador, limite)
    condicao = f"{operador} {limite:%d/%m/%Y}" if limite else "a partir da publicação da emenda"
    return (f"Art. {artigo} | ingresso em {ingresso:%d/%m/%Y} | condição: {condicao} | "
            f"comparação: {calculo} | resultado: {RESULTADO[resultado]}")


def conferir_candidatos(consulta: str, candidatos: dict) -> tuple[dict[int, str], str]:
    ingresso = data_ingresso_pcdf(consulta)
    if ingresso is None:
        return {}, "A expressão de busca não identificou uma data única e explícita de ingresso na PCDF."
    conferencias = {}
    for identificador, trecho in candidatos.items():
        if trecho["origem"]["caminho"] != CAMINHO_PCDF:
            continue
        linhas = [linha.strip("* ") for linha in trecho["texto"].splitlines()]
        calculos = []
        for artigo, inicio in ARTIGOS_PCDF.items():
            if any(linha.startswith(f"Art. {artigo}. ") for linha in linhas):
                try:
                    calculos.append(conferencia_do_artigo(ingresso, trecho["texto"], artigo, inicio))
                except ValueError:
                    calculos.append(f"Art. {artigo}: condição temporal indeterminada neste trecho.")
        if calculos:
            conferencias[identificador] = " | ".join(calculos)
    return conferencias, (f"Ingresso na PCDF em {ingresso:%d/%m/%Y}. "
                          f"Conferências enviadas ao seletor: {len(conferencias)}.")
