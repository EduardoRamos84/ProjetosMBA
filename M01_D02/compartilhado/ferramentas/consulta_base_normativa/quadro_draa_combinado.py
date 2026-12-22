"""Recupera do turno anterior os dados de custeio que a API e o CSV exibiram."""

import csv
from datetime import datetime

from ..cadprev.comparacao_cadprev import confrontar_envios, planos_guardados, preencher_lacunas
from ..cadprev.consulta_draa import apresentar_planos
from ..cadprev.leitura_csv_cadprev import ARQUIVOS, ENVIOS, PORTAL, REFERENCIA, SEGREGACAO, consultar_ano


def linhas_patronais(texto):
    return [l for l in texto.splitlines() if l.startswith(("Plano ", "  Alíquota patronal total:", "  Componente —"))]


def linhas_por_plano(planos, categoria):
    return [linha for nome, quadro in planos.items()
            for linha in linhas_patronais("\n".join(apresentar_planos({nome: quadro}, categoria)))]


def completar_com_csv(apoio, api, csv_tool, publicado, ano):
    dados = csv_tool.artifact
    ente = api.artifact["ente"]
    filtros = api.artifact.get("proxima_csv", {})
    if (dados.get("ente") != ente or str(dados.get("exercicio")) != ano
            or filtros.get("exercicio") != dados["exercicio"] or dados.get("data_referencia") != ""
            or filtros.get("categoria") != dados.get("categoria") or dados.get("categoria") not in ("Ente", "Todas")
            or publicado.regime != "RPPS" or publicado.assunto != "Custeio e contribuições"):
        return None

    # Só fontes presentes no retorno publicado e no registro das ferramentas podem acompanhá-lo.
    fontes_csv = {nome: f"CSV CADPREV — {nome} — referência {REFERENCIA:%d/%m/%Y} — {PORTAL}"
                  for nome in dados.get("arquivos_csv", []) if nome in (ENVIOS, SEGREGACAO, *ARQUIVOS)}
    visiveis = set(publicado.fontes).intersection(dados.get("fontes", []))
    fontes_csv = {n: f for n, f in fontes_csv.items() if f in visiveis}
    if (not set(apoio.fontes).issubset(visiveis) or ENVIOS not in fontes_csv
            or fontes_csv.keys().isdisjoint(ARQUIVOS)):
        return None

    anterior = api.artifact.get("quadro_api")
    if not anterior or not anterior.get("envio") or not apoio.referencia_envio:
        return None
    try:
        data_api = datetime.fromisoformat(anterior["envio"])
        if "quadro_csv" in dados:
            guardado = dados["quadro_csv"]
            if not guardado or not guardado.get("envio"):
                return None
            envio = datetime.fromisoformat(guardado["envio"])
            planos = planos_guardados(guardado)
        else:
            # Registros da R35 conservam os filtros, o vínculo e a resposta publicada.
            _, envio, planos = consultar_ano(ente, int(ano), dados["categoria"], [], [])
        planos_api, lacunas, pendencias = confrontar_envios(anterior, envio, planos)
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, csv.Error):
        return None
    if pendencias or envio is None or f"Envio selecionado: {data_api.isoformat(sep=' ')} (" not in api.text:
        return None
    instante_csv = envio.isoformat(sep=" ")

    # O turno anterior já formatou o resultado. Há duas apresentações possíveis:
    # quadros separados por fonte ou um quadro único com cada complemento identificado.
    parte_api, separador, parte_csv = publicado.resposta.partition("\nAcervo CSV CADPREV\n")
    if separador:
        if f"Envio selecionado: {instante_csv} (" not in parte_csv:
            return None
        da_api, do_csv = linhas_patronais(parte_api), linhas_patronais(parte_csv)
        oficiais_api = linhas_patronais("\n".join(apresentar_planos(planos_api, dados["categoria"])))
        # O CSV apresenta um plano por vez; a API pode reunir planos idênticos.
        oficiais_csv = linhas_por_plano(planos, dados["categoria"])
        if da_api != oficiais_api or do_csv != oficiais_csv:
            return None
        if da_api == do_csv:
            resumo = ["Composição declarada no DRAA (API e CSV):", *da_api]
        else:
            resumo = ["Composição declarada no DRAA por fonte:", "API CADPREV", *da_api, "CSV CADPREV", *do_csv]
    else:
        if (not lacunas or f"Envio do CSV: {instante_csv}." not in publicado.resposta
                or f"Quadro complementado para o envio da API de {data_api:%d/%m/%Y %H:%M:%S}." not in publicado.resposta):
            return None
        preencher_lacunas(planos_api, planos, lacunas)
        oficiais = linhas_por_plano(planos_api, dados["categoria"])
        if oficiais != linhas_patronais(publicado.resposta):
            return None
        resumo = ["Composição declarada no DRAA (quadro complementado):", *oficiais]
        resumo.extend(l for l in publicado.limitacoes if l.startswith("Componente obtido no CSV:"))
    if not any(l.startswith("  Alíquota patronal total:") for l in resumo):
        return None

    segregacao = [l for l in publicado.resposta.splitlines() if l.startswith("Segregação de massa civil:")]
    if SEGREGACAO in fontes_csv:
        if segregacao:
            resumo.extend(segregacao)
        else:
            fontes_csv.pop(SEGREGACAO)
    if data_api.date() != envio.date():
        apoio.referencia_envio = (f"DRAA de {ano}, com envio registrado em {data_api:%d/%m/%Y} pela API "
                                  f"e em {envio:%d/%m/%Y} pelo CSV")
    apoio.fontes.extend(fontes_csv.values())
    apoio.custeio = "\n".join(resumo)
    if apoio.base_declarada:
        apoio.base_declarada = "Referência declarada na API para a base de cálculo do ente:\n" + apoio.base_declarada
    consulta = "consultado neste turno para" if apoio.mesmo_turno else "retomado da consulta anterior de"
    apoio.origem = f"DRAA {consulta} {apoio.ente}, exercício {ano} (API CADPREV e CSV)."
    rodape = dados.get("rodape_cadprev", "")
    ultima = api.artifact.get("data_sucesso_draa", "")
    apoio.datas = "\n".join(v for v in (ultima, rodape) if v and v in publicado.resposta)
    return apoio
