"""Lê na API CADPREV as referências de base de cálculo do mesmo envio do DRAA."""

from datetime import datetime
from http.client import HTTPException

from .consulta_aliquotas import ler_paginas
from .consulta_draa import API, SITUACAO, consultar_draa, instante_envio
from .datas_cadprev import rodape_das_bases


TABELAS = {
    "DRAA_BASE_CALCULO_ENTE": "Base de cálculo da contribuição do ente",
    "DRAA_CONTRIBUICAO": "Base de contribuição do custo normal",
}


def ler_tabela_do_envio(tabela, cnpj, exercicio, envio, atualizacoes):
    """Lê uma tabela de referências sem repetir a seleção do demonstrativo."""
    fontes = []
    por_plano = {}
    try:
        registros = ler_paginas(cnpj, fontes, atualizacoes,
                                url_base=f"{API}/{tabela}", exercicio=exercicio)
        for linha in registros:
            if linha["te_situacao"] != SITUACAO or linha["tp_massa"] != "Civil":
                continue
            if instante_envio(linha) != envio:
                continue
            plano = linha["tp_plano"]
            if not isinstance(plano, str) or not plano.strip():
                raise ValueError("Registro civil do envio sem identificação do plano.")
            por_plano.setdefault(plano.strip(), []).append(linha)
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as erro:
        return {"fontes": fontes, "por_plano": {}, "erro": f"Leitura inconclusiva de {tabela}: {erro}"}
    return {"fontes": fontes, "por_plano": por_plano, "erro": ""}


def consultar_referencias_draa(cnpj: str, exercicio: int | str | None = None) -> dict:
    # A consulta já usada pelo agente escolhe o envio digitalizado mais recente
    # do exercício e informa os planos civis encontrados no custeio desse envio.
    draa = consultar_draa(cnpj, exercicio, categoria="Ente")
    envio = draa["envio"]
    resultado = {
        "exercicio": draa["exercicio"], "envio": envio, "planos": set(draa["planos"]),
        "fontes_custeio": draa["fontes"], "atualizacoes": draa["atualizacoes"],
        "avisos": [aviso for aviso in (draa["aviso"], draa["erro"]) if aviso],
        "tabelas": {}, "falha": bool(draa["erro"]),
    }
    if envio is None:
        return resultado

    # Cada tabela mantém seus registros e URLs. Se uma falhar, a outra ainda
    # pode identificar a norma. O leitor confere o CNPJ, o exercício e a paginação.
    for tabela in TABELAS:
        leitura = ler_tabela_do_envio(tabela, cnpj, draa["exercicio"], envio, resultado["atualizacoes"])
        resultado["tabelas"][tabela] = leitura
        resultado["planos"].update(leitura["por_plano"])
        if leitura["erro"]:
            resultado["falha"] = True
    return resultado


def campo(linha: dict, nome: str) -> str:
    """Deixa visível um campo ausente ou nulo, preservando o que o ente declarou."""
    valor = linha.get(nome)
    texto = "" if valor is None else str(valor).strip()
    if not texto or texto.casefold() == "null":
        return "não informado"
    return texto


def data_da_norma(linha):
    data = campo(linha, "dt_norma_fundamento")
    try:
        return datetime.fromisoformat(data).strftime("%d/%m/%Y")
    except ValueError:
        return data  # Preserva o conteúdo recebido, inclusive "não informado".


def descrever_base_do_ente(leitura, planos):
    """Relaciona cada base e dispositivo ao plano exibido no quadro patronal."""
    linhas = ["Base de cálculo do ente declarada no DRAA (API CADPREV):"]
    if leitura["erro"]:
        return [*linhas, leitura["erro"]]
    for plano in planos:
        registros = leitura["por_plano"].get(plano, [])
        if not registros:
            linhas.append(f"  Plano {plano}: sem referência neste envio.")
        for linha in registros:
            linhas.append(f"  Plano {plano}: {campo(linha, 'no_base_calculo')}. "
                          f"Norma declarada: {campo(linha, 'no_tipo_norma')}, "
                          f"nº {campo(linha, 'nr_norma_fundamento')}, "
                          f"data {data_da_norma(linha)}, dispositivo: {campo(linha, 'te_dispositivo_norma')}.")
    return linhas


def descrever_referencias(resultado: dict) -> list[str]:
    envio = resultado["envio"]
    linhas = [f"Exercício do DRAA: {resultado['exercicio']}"]
    if envio is not None:
        linhas.append(f"Envio selecionado: {envio.isoformat(sep=' ')} ({SITUACAO})")
    linhas.extend(resultado["avisos"])
    linhas.extend(f"Fonte do envio/custeio: {url}" for url in resultado["fontes_custeio"])

    # O mesmo ato pode aparecer nas duas tabelas. A legenda, o plano e a base
    # permitem conferir exatamente a que registro pertence cada dispositivo.
    for tabela, leitura in resultado["tabelas"].items():
        linhas.extend(["", f"{tabela} — {TABELAS[tabela]}"])
        linhas.extend(f"Fonte da consulta: {url}" for url in leitura["fontes"])
        if leitura["erro"]:
            linhas.append(leitura["erro"])
            continue
        if not resultado["planos"]:
            linhas.append("Nenhum plano civil identificado para este envio.")
        for plano in sorted(resultado["planos"]):
            linhas.append(f"Plano {plano} — massa civil")
            registros = leitura["por_plano"].get(plano, [])
            if not registros:
                linhas.append("  Nenhum registro nesta tabela para o plano e o envio selecionados.")
            for linha in registros:
                linhas.append(f"  Base de cálculo: {campo(linha, 'no_base_calculo')}")
                if tabela == "DRAA_CONTRIBUICAO":
                    linhas.append(f"  Beneficiário: {campo(linha, 'tp_beneficiario')}")
                linhas.extend([
                    f"  Tipo de norma: {campo(linha, 'no_tipo_norma')} | "
                    f"Número: {campo(linha, 'nr_norma_fundamento')} | Data: {data_da_norma(linha)}",
                    f"  Dispositivo declarado: {campo(linha, 'te_dispositivo_norma')}",
                ])

    linhas.extend(["", "Escopo: referências declaradas da base de cálculo.",
                   "Fundamento legal da alíquota patronal: não verificado neste teste.",
                   rodape_das_bases("API CADPREV", resultado["atualizacoes"])])
    return linhas
