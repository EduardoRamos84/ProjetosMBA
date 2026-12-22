"""Consulta o recorte oficial incluído nesta versão do exercício."""

import csv
from datetime import datetime
from pathlib import Path

from .consulta_aliquotas import CATEGORIAS, descrever_selecao, percentuais_do_dia, selecionar_aliquotas
from .consulta_draa import SITUACAO, apresentar_planos, completo, montar_quadro
from .datas_cadprev import REFERENCIA_CSV as REFERENCIA
from .linhas_custeio_csv import ARQUIVOS, ler_linhas

PASTA = Path(__file__).resolve().parents[3] / "dados" / "cadprev" / REFERENCIA.isoformat()
HISTORICO = "1.1 Aliquota.csv"
ENVIOS = "11-Encaminhamento do DRAA.csv"
SEGREGACAO = "28-Segregação de Massa.csv"
PORTAL = ("https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/"
          "estatisticas-informacoes-dos-rpps")


def linhas_do_ente(arquivo, ente, chave_cnpj, chave_uf, obrigatorias):
    """Confere o cabeçalho e retorna somente as linhas da identidade confirmada."""
    with (PASTA / arquivo).open(encoding="utf-8-sig", newline="") as entrada:
        leitor = csv.DictReader(entrada, delimiter=";")
        if not {chave_cnpj, chave_uf, *obrigatorias}.issubset(leitor.fieldnames or []):
            raise ValueError(f"Colunas obrigatórias ausentes em {arquivo}.")
        linhas = [r for r in leitor if r[chave_cnpj] == ente["cnpj"]]
    if any(r[chave_uf] != ente["uf"] for r in linhas):
        raise ValueError(f"A UF do registro diverge da identificação do ente em {arquivo}.")
    return linhas


def consultar_dia(ente, dia, categoria, fontes, avisos):
    campos = {"ds_plano_segregacao", "no_sujeito_passivo", "dt_inicio_vigencia",
              "dt_fim_vigencia", "vl_aliquota"}
    registros = linhas_do_ente(HISTORICO, ente, "nr_cnpj_entidade", "sg_uf", campos)
    fontes.append(HISTORICO)
    linhas = [f"Alíquotas cadastradas para {dia:%d/%m/%Y}."]
    if not registros:
        avisos.append("O CSV de alíquotas não contém registros desse ente.")
        return linhas, {}

    # No CSV, NULL representa um fim em aberto. Situação atual e data histórica
    # podem diferir, por isso a seleção usa os limites do período cadastrado.
    for registro in registros:
        if registro["dt_fim_vigencia"] == "NULL":
            registro["dt_fim_vigencia"] = None
    percentuais = {}
    grupos = CATEGORIAS if categoria == "Todas" else (categoria,)
    if categoria == "Aposentados e pensionistas":
        grupos = ("Aposentados", "Pensionistas")
    for grupo in grupos:
        planos, alertas = selecionar_aliquotas(registros, grupo, dia)
        linhas.extend([f"Categoria: {grupo}", *descrever_selecao(registros, planos, mostrar_periodo=True)])
        avisos.extend(alertas)
        percentuais[grupo] = percentuais_do_dia(registros, planos)
    if dia > REFERENCIA:
        avisos.append("A data solicitada é posterior ao recorte. Alterações posteriores não estão cobertas.")
    return linhas, percentuais


def consultar_segregacao(ente, ano, fontes, avisos):
    # A segregação é declarada por exercício e massa. Uma informação ausente
    # fica visível mesmo quando conseguimos ler as alíquotas do demonstrativo.
    segregacao = set()
    try:
        registros = linhas_do_ente(SEGREGACAO, ente, "CNPJ", "UF", {"Exercicio", "Tipo de Massa", "Segregacao de Massa"})
        fontes.append(SEGREGACAO)
        segregacao = {r["Segregacao de Massa"] for r in registros
                      if r["Exercicio"] == str(ano) and r["Tipo de Massa"] == "Civil"}
    except (OSError, ValueError, csv.Error) as erro:
        avisos.append(f"{SEGREGACAO}: {erro}")
    if len(segregacao) == 1 and not segregacao.intersection({"", "NULL", None}):
        return segregacao, "Segregação de massa civil: " + next(iter(segregacao)) + "."
    avisos.append("Segregação de massa civil ausente ou inconclusiva no exercício.")
    return segregacao, ""


def consultar_ano(ente, ano, categoria, fontes, avisos):
    # Primeiro escolhemos o envio no cadastro de encaminhamentos. Se o custeio
    # desse envio estiver vazio, um demonstrativo anterior não pode ocupar seu lugar.
    envios = linhas_do_ente(ENVIOS, ente, "CNPJ", "UF", {"Exercício", "Data de Envio", "Situação do DRAA"})
    fontes.append(ENVIOS)
    datas = [datetime.fromisoformat(r["Data de Envio"]) for r in envios
             if r["Exercício"] == str(ano) and r["Situação do DRAA"] == SITUACAO]
    linhas = [f"Exercício do DRAA: {ano}. Categoria: {categoria}."]
    envio = max(datas, default=None)
    if envio:
        linhas.append(f"Envio selecionado: {envio.isoformat(sep=' ')} ({SITUACAO}).")
    segregacao, declaracao = consultar_segregacao(ente, ano, fontes, avisos)
    if declaracao:
        linhas.append(declaracao)
    if not envio:
        avisos.append(f"Nenhum envio com situação {SITUACAO} para esse exercício no recorte.")
        return linhas, None, {}

    # O geral é lido primeiro. Se faltarem planos ou componentes, os arquivos
    # seguintes podem completar o mesmo envio. O plano vem da coluna de cada linha.
    acumuladas, planos = [], {}
    for arquivo in ARQUIVOS:
        try:
            lidas = ler_linhas(PASTA / arquivo, ente["cnpj"], ano)
            candidato = montar_quadro(acumuladas + lidas, envio, categoria)
        except (OSError, ValueError, csv.Error) as erro:
            avisos.append(f"{arquivo}: {erro}")
            continue
        acumuladas.extend(lidas)
        planos = candidato
        fontes.append(arquivo)
        dois_planos = {"Financeiro", "Previdenciário"}.issubset(planos)
        if completo(planos) and (dois_planos or segregacao == {"Não Possui"}):
            break

    for plano, quadro in planos.items():
        linhas.extend(apresentar_planos({plano: quadro}, categoria))
    if not planos:
        avisos.append("Nenhum custeio civil recuperado para o envio selecionado.")
    elif segregacao.intersection({"Instituida neste Exercicio ou Mantida", "Revisada neste Exercicio"}):
        for plano in sorted({"Financeiro", "Previdenciário"}.difference(planos)):
            avisos.append(f"Plano {plano} sem custeio recuperado para o envio.")
    return linhas, envio, planos
