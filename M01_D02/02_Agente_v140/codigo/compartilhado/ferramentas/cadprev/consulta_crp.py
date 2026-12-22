"""Consulta o CRP do ente identificado e preserva a origem dos dados no turno."""

import json
from datetime import date, datetime
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import urlopen

from compartilhado.saida_estruturada import RespostaPrevidenciaria

from ..identificacao_municipio.consulta_id_ente_ibge import normalizar_nome
from .datas_cadprev import rodape_das_bases

URL_CRP = "https://apicadprev.trabalho.gov.br/RPPS_CRP"
TAMANHO_PAGINA = 100
# Referências do recurso RPPS_CRP informadas por Eduardo para esta versão.
# Uma data explicitamente devolvida pelo serviço prevalece no respectivo campo.
DATA_ATUALIZACAO_API = "30/03/2026"
DATA_ATUALIZACAO_DADOS = "14/11/2026"


def data_publicada(valor: str) -> date:
    try:
        return datetime.strptime(valor, "%d/%m/%Y").date()
    except ValueError:
        return date.fromisoformat(valor[:10])


def ler_certificados(cnpj: str, fontes: list[str], atualizacoes: dict[str, set[str]]) -> list[dict]:
    registros = []
    vistos = set()
    offset = 0
    while True:
        parametros = {"nr_cnpj_entidade": cnpj, "limit": TAMANHO_PAGINA, "offset": offset}
        url = f"{URL_CRP}?{urlencode(parametros)}"
        fontes.append(f"API CADPREV — {url}")
        with urlopen(url, timeout=45) as resposta:
            corpo = json.load(resposta)
        if not isinstance(corpo, dict) or corpo.get("success") is not True:
            raise ValueError("A API não confirmou o sucesso da consulta.")
        for categoria in ("api", "dados"):
            for prefixo in ("data_atualizacao_", "dt_atualizacao_"):
                valor = corpo.get(prefixo + categoria)
                if valor:
                    atualizacoes[categoria].add(data_publicada(valor).strftime("%d/%m/%Y"))
        pagina = corpo.get("data")
        if (not isinstance(pagina, list) or len(pagina) > TAMANHO_PAGINA
                or int(corpo.get("count", len(pagina))) != len(pagina)
                or int(corpo.get("offset", offset)) != offset
                or int(corpo.get("limit", TAMANHO_PAGINA)) != TAMANHO_PAGINA):
            raise ValueError("A paginação do CADPREV não pôde ser confirmada.")
        for registro in pagina:
            if not isinstance(registro, dict) or str(registro.get("nr_cnpj_entidade")) != cnpj:
                raise ValueError("A API devolveu um registro de ente diferente ou sem CNPJ.")
            numero = registro.get("nr_crp")
            if not numero or numero in vistos:
                raise ValueError("A API devolveu um certificado sem número ou repetido.")
            vistos.add(numero)
        registros.extend(pagina)
        if len(pagina) < TAMANHO_PAGINA:
            return registros
        offset += len(pagina)


def descrever_certificado(registros: list[dict], hoje: date) -> str:
    if not registros:
        return "Nenhum CRP localizado na API CADPREV para este CNPJ."
    validos = []
    por_emissao = []
    for r in registros:
        campos = [str(r["tp_crp"]).strip(), str(r["ds_situacao"]).strip()]
        situacoes = [normalizar_nome(c) for c in campos if normalizar_nome(c) in {"valido", "vigente", "vencido"}]
        tipos = [c for c in campos if normalizar_nome(c) in {"administrativo", "judicial"}]
        if len(situacoes) != 1 or len(tipos) != 1:
            raise ValueError("A API retornou situação ou tipo de emissão não reconhecido.")
        emissao = data_publicada(r["dt_emissao"])
        validade = data_publicada(r["dt_validade"])
        if validade < emissao or emissao > hoje:
            raise ValueError("As datas do certificado são inconsistentes na data da consulta.")
        vigente = situacoes[0] != "vencido"
        if vigente and validade < hoje:
            raise ValueError(f"O CRP {r['nr_crp']} consta como válido na base, com validade até {validade:%d/%m/%Y}.")
        item = (emissao, validade, str(r["nr_crp"]), tipos[0])
        por_emissao.append(item)
        if vigente:
            validos.append(item)
    if validos:
        if len(validos) > 1:
            raise ValueError("A API retornou mais de um certificado vigente para este CNPJ.")
        selecionado = validos[0]
        situacao = "vigente"
    else:
        ultima_emissao = max(i[0] for i in por_emissao)
        recentes = [item for item in por_emissao if item[0] == ultima_emissao]
        if len(recentes) != 1:
            raise ValueError("Há mais de um CRP com a última data de emissão.")
        selecionado = recentes[0]
        situacao = "vencido (última emissão localizada)"
    emissao, validade, numero, tipo = selecionado
    return (f"CRP {numero} — {situacao}.\nTipo de emissão: {tipo}.\n"
            f"Emissão: {emissao:%d/%m/%Y}. Validade até: {validade:%d/%m/%Y}.")


def consultar_crp(cadastro: dict) -> tuple[str, dict]:
    """Consulta o certificado do ente identificado pela ferramenta CADPREV."""
    confirmado = cadastro["ente"]
    cnpj = confirmado["cnpj"]
    fontes = [f for f in cadastro["fontes"] if not f.startswith("API CADPREV — ")]
    atualizacoes = {"api": set(), "dados": set()}
    hoje = date.today()
    limitacoes = []
    try:
        registros = ler_certificados(cnpj, fontes, atualizacoes)
        if any(r.get("sg_uf") != confirmado["uf"] for r in registros):
            raise ValueError("A UF retornada pela API diverge da identificação do ente.")
        resultado = descrever_certificado(registros, hoje)
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as erro:
        resultado = "Consulta inconclusiva. Não foi possível confirmar o CRP."
        limitacoes.append(f"API CADPREV: {erro}")
    rodape = rodape_das_bases(
        "API CADPREV (RPPS_CRP)", atualizacoes,
        referencias_crp={"api": DATA_ATUALIZACAO_API, "dados": DATA_ATUALIZACAO_DADOS},
    )
    nome = confirmado["municipio"] if confirmado["uf"] == "DF" else f"{confirmado['municipio']}/{confirmado['uf']}"
    mascarado = f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    turno = RespostaPrevidenciaria(regime="RPPS", assunto="Certificado de Regularidade Previdenciária",
                                   resposta=f"{nome} · CNPJ {mascarado}\n{resultado}\n{rodape}",
                                   fontes=fontes, limitacoes=limitacoes)
    return turno.model_dump_json(), {**cadastro, "fontes": fontes, "rodape_cadprev": rodape}
