"""Lê os diferentes cabeçalhos de custeio dos CSVs 23, 24 e 25."""

import csv
from pathlib import Path
from unicodedata import normalize

from .consulta_draa import COMPONENTES, SITUACAO

ARQUIVOS = ("23-Plano de Custeio Lei.csv", "24-Plano de Custeio Lei_FINANC.csv",
            "25-Plano de Custeio Lei_PREV.csv")

def texto_normalizado(texto: str) -> str:
    """Compara rótulos com e sem acentos, como aparecem nos arquivos."""
    return normalize("NFKD", texto.strip()).encode("ascii", "ignore").decode().casefold()


def colunas_csv(cabecalho: list[str]) -> dict[str, str]:
    """Reconhece as duas grafias de cabeçalho verificadas no acervo."""
    colunas = {}
    for original in cabecalho:
        nome = texto_normalizado(original).replace("tipo de plano", "plano")
        nome = nome.replace("tipo de contribuicao normal", "tipo contribuicao normal")
        colunas[nome] = original
    obrigatorias = {
        "cnpj", "exercicio", "data de envio", "situacao do draa", "plano",
        "tipo de massa", "tipo contribuicao normal", "aliquota",
    }
    if not obrigatorias.issubset(colunas):
        raise ValueError("Cabeçalho de custeio inválido no CSV de custeio.")
    return colunas


def ler_linhas(arquivo: Path, cnpj: str, ano: int) -> list[dict]:
    # Os três CSVs têm cabeçalhos diferentes. Traduzimos as colunas para que a mesma
    # função que monta o quadro da API também preserve zeros e divergências do acervo.
    nomes = {texto_normalizado(c): c for c in COMPONENTES["Todas"]}
    planos = {"financeiro": "Financeiro", "previdenciario": "Previdenciário"}
    linhas = []
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        leitor = csv.DictReader(entrada, delimiter=";")
        col = colunas_csv(leitor.fieldnames or [])
        for linha in leitor:
            if (linha[col["cnpj"]] != cnpj or linha[col["exercicio"]] != str(ano)
                    or linha[col["situacao do draa"]] != SITUACAO or linha[col["tipo de massa"]] != "Civil"):
                continue
            plano = linha[col["plano"]].strip()
            componente = texto_normalizado(linha[col["tipo contribuicao normal"]])
            linhas.append({
                "dt_envio": linha[col["data de envio"]], "te_situacao": SITUACAO, "tp_massa": "Civil",
                "tp_plano": planos.get(texto_normalizado(plano), plano),
                "tp_contribuicao": nomes.get(componente), "vl_aliquota": linha[col["aliquota"]],
            })
    return linhas


