"""Conecta a consulta anual de custeio à conversa e à memória do grafo."""

import sqlite3
from datetime import date, datetime, timezone
from decimal import InvalidOperation
from http.client import HTTPException

from compartilhado.saida_estruturada import RespostaPrevidenciaria

from . import cache_draa
from .consulta_aliquotas import ler_paginas
from .datas_cadprev import datas_para_memoria, rodape_das_bases
from .consulta_draa import COMPONENTES, apresentar_planos, completo, consultar_draa, resolver_exercicio
from .comparacao_cadprev import guardar_quadro
from .consulta_regime import URL_HISTORICO, data_cadastrada
from .leitura_csv_cadprev import PORTAL, REFERENCIA, consultar_segregacao
from .pedido_draa import pede_segregacao_civil, pergunta_do_draa
from .referencias_draa import descrever_base_do_ente, ler_tabela_do_envio


def regime_na_consulta(cnpj: str, hoje: date, urls: list[str]) -> str:
    # O LangChain verificava o regime na data da consulta, mesmo quando o exercício
    # do DRAA era anterior. Incluímos os dois limites de cada período cadastrado.
    linhas = ler_paginas(cnpj, urls, {"api": set(), "dados": set()}, url_base=URL_HISTORICO)
    regimes = set()
    for linha in linhas:
        inicio = data_cadastrada(linha.get("dt_inicio"))
        fim = data_cadastrada(linha["dt_fim"])
        regime = str(linha.get("tp_regime") or "").strip().upper()
        if not regime or not inicio or (fim and fim < inicio):
            return "A esclarecer"
        if inicio <= hoje and (fim is None or hoje <= fim):
            regimes.add(regime)
    if regimes == {"RPPS"}:
        return "RPPS"
    if regimes == {"RGPS"}:
        return "RGPS"
    return "A esclarecer"


def consultar_fontes(cnpj, ano, hoje):
    """Consulta a API, deixando as falhas de regime e de custeio visíveis."""
    urls_regime = []
    api = {"envio": None, "planos": {}, "fontes": [], "atualizacoes": {}, "aviso": "", "erro": ""}
    base = {"por_plano": {}, "fontes": [], "erro": ""}
    try:
        regime = regime_na_consulta(cnpj, hoje, urls_regime)
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as erro:
        api["erro"] = f"Não foi possível confirmar o regime no CADPREV: {erro}."
        return "A esclarecer", urls_regime, api, base
    if regime != "RPPS":
        api["aviso"] = f"O cadastro não confirmou RPPS na data da consulta. Regime: {regime}."
        return regime, urls_regime, api, base

    # Os recursos do DRAA já devolvem todos os componentes na mesma página.
    # Guardamos o quadro civil completo e recortamos a resposta só no final.
    api = consultar_draa(cnpj, ano, "Todas")
    if api["envio"] and api["planos"]:
        base = ler_tabela_do_envio("DRAA_BASE_CALCULO_ENTE", cnpj, ano, api["envio"], api["atualizacoes"])
    return regime, urls_regime, api, base


def consultar_draa_na_sessao(cadastro, mensagens, exercicio, categoria, fonte, atualizar):
    ente = cadastro["ente"]
    cnpj = ente["cnpj"]
    identificacao = f"{ente['municipio']}/{ente['uf']} · CNPJ {cnpj}"
    fontes = [f for f in cadastro["fontes"] if f.startswith(("IBGE — ", "SICONFI — "))]
    apoio = {"ente": ente, "opcoes": [], "fontes": fontes}
    categoria = categoria.strip().capitalize() or "Todas"
    try:
        ano = resolver_exercicio(exercicio)
        if categoria not in COMPONENTES:
            raise ValueError("Categoria de custeio não reconhecida.")
        componentes = COMPONENTES[categoria]
    except ValueError as erro:
        turno = RespostaPrevidenciaria(regime="A esclarecer", assunto="Custeio e contribuições",
            resposta=identificacao, fontes=fontes, limitacoes=[str(erro)])
        return turno.model_dump_json(), apoio

    agora = datetime.now(timezone.utc)
    origem = "API CADPREV"
    avisos = []
    registro = None
    ultima_leitura = None
    usar_cache = False
    try:
        registro = cache_draa.ler(cnpj, ano)
        if registro:
            ultima_leitura = datetime.fromisoformat(registro["verificado_em"])
        # Comparação, pedido exclusivo de API ou atualização explícita consultam
        # a fonte externa. Ler o último sucesso também preserva a data se ela falhar.
        if registro and fonte == "automatica" and not atualizar and cache_draa.recente(registro, agora):
            planos = cache_draa.planos_do_registro(registro, categoria)
            envio = datetime.fromisoformat(registro["envio"])
            regime, base = registro["regime"], registro["base_ente"]
            urls_regime, urls_custeio = registro["fontes_regime"], registro["fontes_custeio"]
            datas = registro["atualizacoes"]
            origem = "SQLite local — origem API CADPREV"
            usar_cache = True
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, InvalidOperation) as erro:
        avisos.append(f"Falha ao ler o SQLite local: {erro}.")

    falha_api = False
    if not usar_cache:
        regime, urls_regime, api, base = consultar_fontes(cnpj, ano, date.today())
        envio, urls_custeio = api["envio"], api["fontes"]
        planos = {p: {c: quadro.get(c, set()) for c in componentes} for p, quadro in api["planos"].items()}
        datas = datas_para_memoria(api["atualizacoes"])
        falha_api = bool(api["erro"] or api["aviso"])
        avisos.extend(m for m in (api["erro"], api["aviso"]) if m)
        # Uma leitura parcial continua útil neste turno. Somente um sucesso
        # completo substitui o registro em disco e inicia um novo prazo de consulta.
        novo = cache_draa.montar_registro(ente, api, base, urls_regime, agora, fontes)
        try:
            if novo:
                ultima_leitura = agora
                cache_draa.gravar(novo)
            elif registro:
                cache_draa.pedir_nova_leitura(cnpj, ano, agora)
        except (OSError, sqlite3.Error) as erro:
            avisos.append(f"Falha ao atualizar o SQLite local: {erro}.")

    # O recorte do grupo serve tanto à resposta quanto à comparação com o CSV.
    # Um único plano mantém a regra anterior de conferir a segregação no CSV.
    falha_atualizacao = bool(base["erro"]) and (atualizar or registro is not None)
    incompleto = falha_api or falha_atualizacao or not completo(planos) or len(planos) == 1
    precisa_csv = regime != "RGPS" and (fonte == "comparar" or (fonte == "automatica" and incompleto))
    linhas = [identificacao, f"Exercício consultado: {ano}. Categoria: {categoria}."]
    if envio:
        linhas.append(f"Envio selecionado: {envio.isoformat(sep=' ')} (Documentos Digitalizados).")
    linhas_base = []
    fontes = fontes + [f"API CADPREV — {url}" for url in [*urls_regime, *urls_custeio]]
    if planos:
        linhas.extend(apresentar_planos(planos, categoria))
        if categoria in ("Todas", "Ente"):
            linhas_base = descrever_base_do_ente(base, planos)
            linhas.extend(linhas_base)
            fontes.extend(f"API CADPREV — {url}" for url in base["fontes"])
        linhas.append("Alíquotas civis declaradas no DRAA. Vigência jurídica não verificada.")
    else:
        linhas.append("Sem quadro de custeio recuperado na API para este exercício.")

    origem_resposta = origem
    if regime != "RGPS" and not precisa_csv and pede_segregacao_civil(pergunta_do_draa(mensagens)):
        if fonte == "api":
            avisos.append("Segregação de massa civil não verificada pelos recursos da API consultados.")
        else:
            arquivos = []
            _, declaracao = consultar_segregacao(ente, ano, arquivos, avisos)
            if declaracao:
                linhas.append(f"{declaracao} (CSV CADPREV, exercício {ano}.)")
            if arquivos:
                fontes.extend(f"CSV CADPREV — {nome} — referência {REFERENCIA:%d/%m/%Y} — {PORTAL}" for nome in arquivos)
                origem_resposta += " e acervo CSV CADPREV (segregação civil)"

    data_sucesso = ""
    if ultima_leitura:
        instante = ultima_leitura.astimezone()
        data_sucesso = f"Última consulta completa à API para este ente e exercício: {instante:%d/%m/%Y %H:%M:%S %z}."
        linhas.append(data_sucesso)
    rodape = rodape_das_bases(origem_resposta, datas)
    turno = RespostaPrevidenciaria(regime=regime, assunto="Custeio e contribuições",
        resposta="\n".join([*linhas, rodape]), fontes=fontes, limitacoes=avisos)
    apoio.update(fontes=fontes, rodape_cadprev=rodape, datas_api=datas, origem_draa=origem,
                 data_sucesso_draa=data_sucesso)
    if precisa_csv:
        apoio["quadro_api"] = guardar_quadro(envio, planos)
        apoio["base_ente_api"] = linhas_base
        apoio["proxima_csv"] = {"ente": "", "uf": "", "categoria": categoria,
                                "exercicio": ano, "data_referencia": ""}
    return turno.model_dump_json(), apoio
