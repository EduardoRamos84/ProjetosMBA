"""Ferramenta para consultar alíquotas no acervo CSV do CADPREV."""

import csv
from datetime import date
from typing import Annotated, Literal

from langchain_core.messages import BaseMessage, ToolMessage
from langgraph.prebuilt import InjectedState
from pydantic import Field
from compartilhado.saida_estruturada import RespostaPrevidenciaria

from .consulta_aliquotas import ler_data
from .consulta_draa import resolver_exercicio
from ..identificacao_municipio.identificar_municipio import cadastro_da_sessao, resolver_ente
from .comparacao_cadprev import conferir_draa, guardar_quadro
from .datas_cadprev import rodape_das_bases
from .leitura_csv_cadprev import PORTAL, REFERENCIA, consultar_ano, consultar_dia
from .referencia_da_taxa import pedido_da_ferramenta, retorno_da_conferencia


def buscar_no_csv_cadprev(
    ente: str,
    mensagens: Annotated[list[BaseMessage], InjectedState("messages")],
    uf: str = Field(default_factory=str),
    categoria: Literal["Todas", "Ente", "Ativos", "Aposentados", "Pensionistas", "Aposentados e pensionistas"] = Field(default_factory=lambda: "Todas"),
    exercicio: int = Field(default_factory=int),
    data_referencia: str = Field(default_factory=str),
) -> tuple[str, dict]:
    """Consulta alíquotas nos CSVs do CADPREV. Use quando o usuário pedir CSV ou quando o grafo encaminhar uma lacuna.
    Informe o nome do ente e só a UF indicada. Na continuação, ente e uf vazios reutilizam o cadastro.
    Pedido geral, atual ou apenas com ano usa DRAA civil. Ano omitido usa 0 (ano corrente).
    Para "patronal" ou "dos servidores" no DRAA, use Todas e mostre primeiro o total do ente.
    Para a composição patronal (parcela do ente, taxa e total), use Ente. Se incluir alíquotas de segurados, use Todas.
    Restrição explícita a um grupo, como "só os ativos", usa a categoria correspondente.
    Para os dois grupos juntos, use "Aposentados e pensionistas".
    Dia específico usa o cadastro histórico: passe data_referencia DD/MM/AAAA ou AAAA-MM-DD
    e exercicio=0. Nesse cadastro, "patronal" corresponde a Ente.
    Use "hoje" como data apenas se o usuário pedir o cadastro histórico na data de hoje.
    """
    # Nó de ferramentas — Trecho 3 — Receber os planos a conferir no CSV
    # Quando a API já confirmou um plano, o complemento recebe os demais.
    # Um pedido exclusivo de CSV começa com todos os planos solicitados.
    conferencia = pedido_da_ferramenta(mensagens, "consulta_csv_cadprev")
    if conferencia:
        escopo = {**conferencia["quadro"], "alvo": conferencia["alvo"], "pendentes": conferencia["pendentes"]}
        return retorno_da_conferencia(escopo, "CSV")
    # A entrada do usuário é o nome. IBGE e SICONFI resolvem a chave usada nos
    # arquivos. Se houver homônimos, devolvemos as opções antes de ler percentuais.
    filtros = {"categoria": categoria, "exercicio": exercicio, "data_referencia": data_referencia}
    pedido = {"ferramenta": "consulta_csv_cadprev", **filtros}
    if ente.strip():
        identificacao, cadastro = resolver_ente(ente, uf, mensagens)
        if not cadastro.get("ente"):
            return identificacao.model_dump_json(), {**cadastro, **pedido}
    else:
        cadastro = cadastro_da_sessao(mensagens)
    confirmado = cadastro.get("ente")
    if not confirmado:
        turno = RespostaPrevidenciaria(regime="A esclarecer", assunto="Identificação do ente",
            resposta="De qual ente deseja consultar as alíquotas nos CSVs?", fontes=[], limitacoes=[])
        return turno.model_dump_json(), {**cadastro, **pedido}

    # Só confrontamos a resposta da API que originou esta chamada, no mesmo
    # turno e com os mesmos filtros. Um pedido direto começa uma leitura própria.
    anterior = mensagens[-2] if len(mensagens) >= 2 else None
    api = None
    if (isinstance(anterior, ToolMessage) and anterior.name == "consulta_api_cadprev"
            and isinstance(anterior.artifact, dict)
            and anterior.artifact.get("proxima_csv") == {"ente": ente, "uf": uf, **filtros}
            and anterior.artifact.get("ente") == confirmado):
        api = RespostaPrevidenciaria.model_validate_json(anterior.text)
    envio, planos, valores_dia = None, {}, {}
    arquivos, avisos = [], []
    linhas = [f"{confirmado['municipio']}/{confirmado['uf']}"]
    try:
        # Um exercício consulta o demonstrativo anual. Um dia consulta os
        # períodos cadastrados, inclusive os que já foram encerrados.
        referencia = data_referencia.strip()
        if referencia:
            if exercicio:
                raise ValueError("Use um exercício do DRAA ou uma data de vigência por consulta.")
            dia = date.today() if referencia.casefold() == "hoje" else ler_data(referencia)
            resumo, valores_dia = consultar_dia(confirmado, dia, categoria, arquivos, avisos)
            linhas.extend(resumo)
        else:
            ano = resolver_exercicio(exercicio)
            resumo, envio, planos = consultar_ano(confirmado, ano, categoria, arquivos, avisos)
            linhas.extend(resumo)
            if planos and categoria in ("Todas", "Ente"):
                linhas.append("Os CSVs de custeio consultados não identificam a norma e o artigo da base do ente.")
    except (OSError, ValueError, csv.Error) as erro:
        avisos.append(f"Consulta incompleta: {erro}")
    # Um pedido exclusivo lê apenas o CSV. Podemos exibir datas já recebidas
    # da API para o mesmo ente e recurso, indicando que vieram da sessão.
    datas_api = None
    fonte = "Acervo CSV CADPREV"
    if api is not None:
        fonte = anterior.artifact.get("origem_draa", "API CADPREV") + " e acervo CSV CADPREV"
        datas_api = anterior.artifact.get("datas_api", {})
    else:
        recurso = "aliquotas" if data_referencia.strip() else "draa"
        for mensagem in reversed(mensagens):
            if isinstance(mensagem, ToolMessage) and mensagem.name == "consulta_api_cadprev":
                dados = mensagem.artifact or {}
                if (isinstance(dados, dict) and dados.get("ente") == confirmado
                        and dados.get("tipo_consulta") == recurso and "datas_api" in dados):
                    if any(dados["datas_api"].values()):
                        datas_api = dados["datas_api"]
                    break
    rodape = rodape_das_bases(fonte, datas_api, consulta_anterior=api is None)
    fontes = [f for f in cadastro["fontes"] if f.startswith(("IBGE — ", "SICONFI — "))] + [
        f"CSV CADPREV — {nome} — referência {REFERENCIA:%d/%m/%Y} — {PORTAL}" for nome in arquivos
    ]
    if arquivos:
        avisos.append("Consulta aos dados declarados. Vigência jurídica não verificada.")
    regime = "RPPS"
    if api is not None:
        # As duas fontes conservam os próprios registros. Quando há componentes
        # recuperáveis do mesmo envio, acrescentamos o quadro final conferido.
        regime = api.regime
        resultado, notas = [], []
        comparar = anterior.artifact.get("fonte_draa") == "comparar"
        if "quadro_api" in anterior.artifact:
            resultado, notas = conferir_draa(anterior.artifact["quadro_api"], envio, planos,
                                            categoria, comparar)
        elif "percentuais_dia" in anterior.artifact:
            api_dia = anterior.artifact["percentuais_dia"]
            csv_dia = valores_dia.get(categoria, {})
            for plano in sorted(api_dia.keys() | csv_dia.keys()):
                a, c = api_dia.get(plano, []), csv_dia.get(plano, [])
                if a and c and set(a) != set(c):
                    notas.append(f"Percentuais divergentes no cadastro histórico do plano {plano}.")
                elif bool(a) != bool(c):
                    notas.append(f"Cobertura diferente no cadastro histórico do plano {plano}.")
            if comparar and api_dia == csv_dia and api_dia and all(
                len(v) == 1 and None not in v for v in api_dia.values()
            ):
                resultado = ["Os percentuais cadastrados coincidem na data e nos planos consultados."]
        if resultado and not comparar:
            # No complemento confirmado, um quadro final evita repetir cada plano
            # três vezes. O TXT mantém os retornos individuais das ferramentas.
            linhas = [linhas[0], f"Exercício do DRAA: {ano}. Categoria: {categoria}.",
                      *resultado, f"Envio do CSV: {envio.isoformat(sep=' ')}.",
                      *(l for l in linhas if l.startswith("Segregação de massa civil:")),
                      *anterior.artifact.get("base_ente_api", [])]
            if ultima_leitura := anterior.artifact.get("data_sucesso_draa"):
                linhas.append(ultima_leitura)
        else:
            texto_api = api.resposta.removesuffix("\n" + anterior.artifact["rodape_cadprev"])
            linhas = [anterior.artifact.get("origem_draa", "API CADPREV"),
                      texto_api, "", "Acervo CSV CADPREV", *linhas, *resultado]
        avisos = [*api.limitacoes, *avisos, *notas]
        fontes = list(dict.fromkeys(api.fontes + fontes))
    linhas.append(rodape)
    turno = RespostaPrevidenciaria(regime=regime, assunto="Custeio e contribuições",
                                   resposta="\n".join(linhas), fontes=fontes, limitacoes=avisos)
    apoio = {**pedido, "ente": confirmado, "opcoes": [], "fontes": fontes,
             "arquivos_csv": arquivos, "rodape_cadprev": rodape}
    if api is not None:
        apoio["chamada_api_combinada"] = anterior.tool_call_id
        if "quadro_api" in anterior.artifact:
            apoio["quadro_csv"] = guardar_quadro(envio, planos)
    return turno.model_dump_json(), apoio
