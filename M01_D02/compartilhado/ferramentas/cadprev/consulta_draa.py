"""Consulta isolada das alíquotas civis declaradas no DRAA de um exercício."""

import re
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from http.client import HTTPException
from pathlib import Path

if not __package__:
    # Ao usar a seta do VS Code neste arquivo, o Python também precisa encontrar a pasta ferramentas.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from compartilhado.ferramentas.cadprev.consulta_aliquotas import descrever_atualizacoes, ler_paginas
from compartilhado.ferramentas.identificacao_municipio.consulta_cnpj_ente_siconfi import consultar_cnpj_ente_siconfi
from compartilhado.ferramentas.identificacao_municipio.consulta_id_ente_ibge import buscar_municipios


API = "https://apicadprev.trabalho.gov.br"
SITUACAO = "Documentos Digitalizados"
COMPONENTES = {
    "Ente": ("Ente Federativo - Total", "Ente Federativo", "Taxa de Administração"),
    "Ativos": ("Segurados Ativos",),
    "Aposentados": ("Aposentados",),
    "Pensionistas": ("Pensionistas",),
}
COMPONENTES["Todas"] = tuple(item for grupo in COMPONENTES.values() for item in grupo)
COMPONENTES["Aposentados e pensionistas"] = ("Aposentados", "Pensionistas")


def resolver_exercicio(exercicio: int | str | None) -> int:
    # O terminal pode enviar um campo vazio. O agente anterior usava 0 para o mesmo pedido.
    ano_atual = date.today().year
    texto = "" if exercicio is None else str(exercicio).strip()
    if texto in ("", "0"):
        return ano_atual
    if not (len(texto) == 4 and texto.isascii() and texto.isdigit()
            and 1900 <= int(texto) <= ano_atual):
        raise ValueError(f"Informe um exercício entre 1900 e {ano_atual}.")
    return int(texto)


def instante_envio(registro: dict) -> datetime:
    try:
        return datetime.fromisoformat(str(registro.get("dt_envio")))
    except ValueError:
        raise ValueError("O CADPREV devolveu um envio sem data e horário legíveis.") from None


def montar_quadro(custeio: list[dict], envio: datetime, categoria: str) -> dict:
    # Um mesmo exercício pode ter vários envios e massas. Cada plano civil do envio
    # escolhido ganha um quadro, inclusive se faltar um dos componentes procurados.
    componentes = COMPONENTES[categoria]
    planos = {}
    for linha in custeio:
        if linha.get("te_situacao") != SITUACAO or linha.get("tp_massa") != "Civil":
            continue
        if instante_envio(linha) != envio:
            continue
        plano = str(linha.get("tp_plano") or "").strip()
        if not plano:
            raise ValueError("O envio tem um registro civil sem identificação do plano.")
        if plano not in planos:
            planos[plano] = {nome: set() for nome in componentes}
        nome = linha.get("tp_contribuicao")
        if nome in componentes:
            # Usamos o percentual declarado. Valores repetidos contam uma vez,
            # valores distintos ficam visíveis e um campo vazio nunca vira zero.
            try:
                valor = Decimal(str(linha.get("vl_aliquota")).replace(",", "."))
            except InvalidOperation:
                valor = None
            planos[plano][nome].add(valor if valor is not None and valor.is_finite() else None)
    return planos


def consultar_draa(cnpj: str, exercicio: int | str | None = None, categoria: str = "Todas") -> dict:
    """Resolve o exercício, seleciona o envio e consulta o custeio civil pelo CNPJ."""
    ano = resolver_exercicio(exercicio)
    categoria = categoria.strip().capitalize() or "Todas"
    if categoria not in COMPONENTES:
        raise ValueError("Categoria inválida. Opções: " + ", ".join(COMPONENTES))

    urls = []
    atualizacoes = {"api": set(), "dados": set()}
    resultado = {
        "exercicio": ano, "categoria": categoria, "envio": None, "planos": {},
        "fontes": urls, "atualizacoes": atualizacoes, "aviso": "", "erro": "",
    }
    try:
        # Primeiro escolhemos o encaminhamento digitalizado mais recente do ano.
        envios = ler_paginas(
            cnpj, urls, atualizacoes, url_base=f"{API}/DRAA_ENCAMINHAMENTO", exercicio=ano,
        )
        digitalizados = [instante_envio(r) for r in envios if r.get("te_situacao") == SITUACAO]
        envio = max(digitalizados, default=None)
        if envio is None:
            resultado["aviso"] = f"Nenhum envio com {SITUACAO} localizado em {ano}."
            return resultado

        # A segunda consulta só é necessária quando sabemos exatamente qual envio usar.
        resultado["envio"] = envio
        custeio = ler_paginas(
            cnpj, urls, atualizacoes, url_base=f"{API}/DRAA_PLANO_CUSTEIO", exercicio=ano,
        )
        resultado["planos"] = montar_quadro(custeio, envio, categoria)
        if not resultado["planos"]:
            resultado["aviso"] = "Nenhum registro de custeio civil localizado neste envio."
    except (OSError, HTTPException, ValueError, TypeError) as erro:
        resultado["erro"] = f"Consulta inconclusiva. {erro}"
    return resultado


def completo(planos: dict) -> bool:
    return bool(planos) and all(len(v) == 1 and None not in v
                                for quadro in planos.values() for v in quadro.values())


def descrever_valores(valores: set) -> str:
    numeros = sorted(v for v in valores if v is not None)
    if not numeros:
        return "percentual ausente ou inválido" if valores else "não consta no retorno do DRAA"
    # O formato mantém até as casas adicionais da fonte, sem arredondar o percentual.
    percentuais = []
    for valor in numeros:
        casas = max(2, -valor.as_tuple().exponent)
        percentuais.append(f"{valor:.{casas}f}%".replace(".", ","))
    texto = " / ".join(percentuais)
    if len(numeros) > 1:
        texto = "valores divergentes: " + texto
    if None in valores:
        texto += " (há também registro sem percentual válido)"
    return texto


def apresentar_planos(planos: dict, categoria: str) -> list[str]:
    # Para reunir os dois planos, os seis componentes precisam estar presentes,
    # sem divergências e iguais em ambos. Os demais planos mantêm o nome do cadastro.
    nomes = ["Previdenciário", "Financeiro"]
    ordem = [p for p in nomes if p in planos] + sorted(set(planos).difference(nomes))
    quadros = [(nome, planos[nome]) for nome in ordem]
    if categoria == "Todas" and all(p in planos for p in nomes):
        prev, fin = (planos[p] for p in nomes)
        if prev == fin and all(len(v) == 1 and None not in v for v in prev.values()):
            quadros = [("Previdenciário e Financeiro", prev)] + quadros[2:]

    linhas = []
    for plano, quadro in quadros:
        linhas.append(f"Plano {plano}")
        # Dentro de cada plano, aposentados e pensionistas podem ter a mesma alíquota.
        apos = quadro.get("Aposentados", set())
        reunir = len(apos) == 1 and None not in apos and apos == quadro.get("Pensionistas")
        for componente, valores in quadro.items():
            if reunir and componente == "Pensionistas":
                continue
            nome = "Aposentados e Pensionistas" if reunir and componente == "Aposentados" else componente
            valor = descrever_valores(valores)
            if componente == "Ente Federativo - Total":
                linhas.append(f"  Alíquota patronal total: {valor} (Ente Federativo - Total)")
            elif componente in ("Ente Federativo", "Taxa de Administração"):
                linhas.append(f"  Componente — {nome}: {valor}")
            else:
                linhas.append(f"  {nome}: {valor}")
    return linhas


def identificar_ente_no_terminal(entrada: str, linhas: list[str]) -> str:
    """Recebe um nome ou CNPJ e devolve a chave que o CADPREV exige."""
    # Quem já tem o CNPJ pode digitá-lo no mesmo campo, inclusive com a máscara.
    if re.fullmatch(r"[0-9]{14}|[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2}", entrada):
        linhas.append(f"CNPJ informado diretamente: {entrada}")
        return entrada
    if not entrada or re.fullmatch(r"[0-9 ./-]+", entrada):
        raise ValueError("Informe o nome do ente ou um CNPJ de 14 dígitos.")

    # Um nome sem UF pesquisa todos os municípios. A forma Piracicaba/SP já restringe a busca.
    nome, _, uf = entrada.partition("/")
    linhas.append(f"Busca no IBGE: {entrada}")
    opcoes, url = buscar_municipios(nome, uf)
    linhas.append(f"IBGE — {url}")
    if not opcoes:
        raise ValueError(f"O IBGE não encontrou o ente “{entrada}”. Confira o nome e a UF.")

    # Para homônimos, usamos as opções já recebidas do IBGE antes de procurar o CNPJ.
    if len(opcoes) > 1:
        siglas = ", ".join(item["uf"] for item in opcoes)
        linhas.append(f"UFs encontradas para {nome}: {siglas}")
        while True:
            escolha = input(f"Qual é a UF de {nome.strip()} ({siglas})? ").strip().upper()
            if not escolha:
                raise ValueError("Consulta encerrada sem escolher a UF.")
            correspondencias = [item for item in opcoes if item["uf"] == escolha]
            if len(correspondencias) == 1:
                opcoes = correspondencias
                break
            print(f"Escolha uma das UFs apresentadas: {siglas}.")

    ente = opcoes[0]
    codigo = ente["codigo_ibge"]
    linhas.extend([f"Ente identificado: {ente['municipio']}/{ente['uf']}", f"Código IBGE: {codigo}"])
    dados = consultar_cnpj_ente_siconfi(codigo, registrar=linhas.append)
    linhas.append(f"CNPJ localizado no SICONFI: {dados['cnpj']}")
    return dados["cnpj"]


def executar_teste() -> int:
    agora = datetime.now().astimezone()
    pasta = Path(__file__).resolve().parents[2] / "logs"
    pasta.mkdir(exist_ok=True)
    caminho = pasta / f"consulta_draa_{agora:%Y-%m-%d_%H-%M-%S_%f}.txt"
    linhas = [f"Log: {caminho}", f"Data da consulta: {agora:%d/%m/%Y %H:%M:%S %z}"]

    # O mesmo resumo vai para o terminal e para o TXT, inclusive em caso de falha.
    try:
        entrada = input("Nome do ente (ex.: Piracicaba, Valença/RJ ou DF): ").strip()
        linhas.append(f"Entrada do usuário: {entrada}")
        cnpj = identificar_ente_no_terminal(entrada, linhas)
        exercicio = input("Exercício do DRAA (Enter = ano atual): ").strip()
        categoria = input("Categoria (Enter = Todas, ou Ente, Ativos, Aposentados, Pensionistas): ").strip()
        linhas.append(f"Exercício informado: {exercicio or '(em branco)'}")
        r = consultar_draa(cnpj, exercicio, categoria)
    except (OSError, HTTPException, ValueError, KeyError, TypeError, EOFError) as erro:
        linhas.append(f"Não foi possível concluir a consulta. {erro}")
        codigo = 1
    else:
        linhas.extend([f"Exercício consultado: {r['exercicio']}", f"Categoria: {r['categoria']}"])
        if r["envio"] is not None:
            linhas.append(f"Envio selecionado: {r['envio'].isoformat(sep=' ')} ({SITUACAO})")
        linhas.extend(apresentar_planos(r["planos"], r["categoria"]))
        if r["aviso"] or r["erro"]:
            linhas.append(r["aviso"] or r["erro"])
        if r["fontes"]:
            linhas.extend(["Fonte consultada: API CADPREV.", *r["fontes"]])
            linhas.extend(descrever_atualizacoes(r["atualizacoes"]))
        if r["planos"]:
            linhas.append("Alíquotas declaradas no DRAA. Vigência jurídica não verificada.")
        codigo = 1 if r["erro"] else 0
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    return codigo


if __name__ == "__main__":
    raise SystemExit(executar_teste())
