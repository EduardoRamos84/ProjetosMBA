"""Identificação municipal para o agente: IBGE, esclarecimento de UF e SICONFI."""

import re
from http.client import HTTPException
from typing import Annotated
from uuid import uuid4

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langgraph.prebuilt import InjectedState
from compartilhado.saida_estruturada import RespostaPrevidenciaria

from .consulta_cnpj_ente_siconfi import consultar_cnpj_ente_siconfi
from .consulta_id_ente_ibge import buscar_municipios, normalizar_nome


def ente_retomado(mensagens: list[BaseMessage]) -> dict:
    """Confere o alvo da triagem sem usar o texto de uma resposta como cadastro."""
    perguntas = [i for i, m in enumerate(mensagens) if isinstance(m, HumanMessage)]
    if len(perguntas) < 2:
        return {}
    fim = perguntas.pop()
    atual = mensagens[fim].additional_kwargs
    ref = atual.get("referencia_116") or {}
    fila = atual.get("fila_26") or {}
    conversa, numero = fila.get("conversa"), fila.get("turno")
    cnpj = ref.get("cnpj")
    if (not conversa or not isinstance(numero, int) or ref.get("origem") != "conversa"
            or ref.get("multiplo") or not ref.get("ente") or not ref.get("uf")
            or (cnpj and not re.fullmatch(r"[0-9]{14}", str(cnpj)))):
        return {}
    alvo = (normalizar_nome(ref["ente"]), ref["uf"], cnpj)
    origem = ref.get("turno_origem")
    for inicio in reversed(perguntas):
        dados = mensagens[inicio].additional_kwargs
        vinculo = dados.get("fila_26") or {}
        if vinculo.get("conversa") != conversa or vinculo.get("turno") != numero - 1:
            return {}
        numero -= 1
        anterior = dados.get("referencia_116") or {}
        if anterior.get("multiplo") or (anterior.get("ente") and
                (normalizar_nome(anterior["ente"]), anterior.get("uf")) != alvo[:2]):
            return {}
        # Consultas sobre o histórico podem ficar entre o pedido e a leitura.
        # O texto de uma resposta nunca fornece o cadastro.
        encontrado = {}
        for m in mensagens[inicio + 1:fim]:
            if not isinstance(m, ToolMessage) or m.name not in {
                    "identificar_municipio", "consulta_api_cadprev", "consulta_csv_cadprev"}:
                continue
            a = m.artifact if isinstance(m.artifact, dict) else {}
            e = a.get("ente")
            if (m.status != "success" or a.get("retida_28") or a.get("opcoes")
                    or not isinstance(e, dict) or a.get("sem_evidencia") or a.get("so_pista")):
                return {}
            numero_cnpj = re.sub(r"\D", "", str(e.get("cnpj") or ""))
            if (normalizar_nome(e.get("municipio") or ""), e.get("uf"), numero_cnpj) != alvo:
                return {}
            encontrado = e
        if numero == origem:
            if encontrado:
                local = {"municipio": encontrado["municipio"], "uf": encontrado["uf"]}
                # Outras leituras usam os identificadores para limitar o escopo.
                # A pergunta pelo próprio CNPJ exige um resultado novo.
                if ref.get("tema") != "cnpj":
                    local["cnpj"] = cnpj
                    if "codigo_ibge" in encontrado:
                        local["codigo_ibge"] = encontrado["codigo_ibge"]
                return local
            # Se ainda não houve cadastro, um único Nome/UF escrito pelo usuário
            # pode delimitar uma nova busca de CNPJ. Nunca fornece a resposta.
            if not cnpj and ref.get("tema") == "cnpj":
                texto = normalizar_nome(dados.get("complemento_35") or mensagens[inicio].text)
                literal = rf"(?<!\w){re.escape(alvo[0])}\s*/\s*{re.escape(alvo[1].lower())}\b"
                if re.search(literal, texto) and len(re.findall(r"/\s*[a-z]{2}\b", texto)) == 1:
                    return {"municipio": ref["ente"], "uf": ref["uf"]}
            # Uma repetição após um esclarecimento pode apontar a outro turno de retomada.
            if anterior.get("origem") != "conversa" or anterior.get("cnpj") != cnpj:
                return {}
            origem = anterior.get("turno_origem")
        elif encontrado or anterior.get("ente") or anterior.get("candidato"):
            return {}
        fim = inicio
    return {}


def cadastro_da_sessao(mensagens: list[BaseMessage]) -> dict:
    for m in reversed(mensagens):
        if isinstance(m, ToolMessage) and m.name in {"identificar_municipio", "consulta_api_cadprev", "consulta_csv_cadprev"}:
            if m.status == "success" and isinstance(m.artifact, dict):
                return m.artifact
            return {}
    return {}


def opcoes_pendentes(mensagens: list[BaseMessage]) -> dict:
    """Considera somente a identificação do turno imediatamente anterior ao atual."""
    for mensagem in reversed(mensagens):
        if isinstance(mensagem, HumanMessage):
            break
        if isinstance(mensagem, ToolMessage) and mensagem.name in {"identificar_municipio", "consulta_api_cadprev", "consulta_csv_cadprev"}:
            return mensagem.artifact or {}
    return {}


def continuar_identificacao(mensagens: list[BaseMessage]) -> AIMessage | None:
    """Retoma a consulta quando a resposta é uma das UFs oferecidas no turno anterior."""
    atual = mensagens[-1]
    if not isinstance(atual, HumanMessage) or not re.fullmatch(r"[A-Za-z]{2}", atual.text.strip()):
        return None
    anterior = opcoes_pendentes(mensagens[:-1])
    opcoes = anterior.get("opcoes", [])
    uf = atual.text.strip().upper()
    opcoes_da_uf = [opcao for opcao in opcoes if opcao["uf"] == uf]
    if not opcoes_da_uf:
        return None
    ferramenta = anterior.get("ferramenta", "identificar_municipio")
    municipio = opcoes_da_uf[0]["municipio"]
    if ferramenta in {"consulta_api_cadprev", "consulta_csv_cadprev"}:
        # “RJ” completa apenas a localidade. O tipo de consulta e os filtros já
        # escolhidos pelo modelo, inclusive o exercício do DRAA, seguem no pedido.
        campos = ("tipo_consulta", "categoria", "data_referencia", "exercicio", "fonte_draa", "atualizar")
        argumentos = {campo: anterior[campo] for campo in campos if campo in anterior}
        argumentos.update(ente=municipio, uf=uf)
    else:
        argumentos = {"municipio": municipio, "uf": uf}
    return AIMessage(content="", tool_calls=[{
        "name": ferramenta, "id": str(uuid4()),
        "args": argumentos,
    }])


def resolver_ente(municipio: str, uf: str, mensagens: list[BaseMessage]) -> tuple[RespostaPrevidenciaria, dict]:
    """Obtém um ente confirmado, uma lista de opções ou a limitação da consulta."""
    indice = next(i for i in reversed(range(len(mensagens))) if isinstance(mensagens[i], HumanMessage))
    texto = mensagens[indice].text.strip()
    municipio = municipio.strip()
    uf = uf.strip().upper()
    ente_confirmado = None
    fontes = []
    opcoes = []
    limitacoes = []
    etapa = "IBGE"
    identificacao = ""
    try:
        # Uma sugestão do modelo não basta. A UF pode estar no pedido ou
        # em uma identificação anterior conferida para o mesmo nome.
        if normalizar_nome(texto) == normalizar_nome(municipio) or not re.search(
            rf"(?<!\w){re.escape(uf)}(?!\w)", texto, re.IGNORECASE
        ):
            salvo = ente_retomado(mensagens)
            if not salvo or normalizar_nome(salvo["municipio"]) != normalizar_nome(municipio) or salvo["uf"] != uf:
                uf = ""
        anteriores = opcoes_pendentes(mensagens[:indice]) if texto.upper() == uf else {}
        if anteriores.get("opcoes"):
            opcoes = anteriores["opcoes"]
            fontes = list(anteriores["fontes"])
            encontrados = [item for item in opcoes if item["uf"] == uf]
        else:
            encontrados, url = buscar_municipios(municipio, uf)
            fontes.append(f"IBGE — {url}")
        if len(encontrados) == 1:
            ente = encontrados[0]
            opcoes = []
            codigo = ente["codigo_ibge"]
            identificacao = f"{ente['municipio']}/{ente['uf']}\nCódigo IBGE: {codigo}"
            etapa = "SICONFI"
            dados = consultar_cnpj_ente_siconfi(codigo)
            cnpj = dados["cnpj"]
            ente_confirmado = {**ente, "cnpj": cnpj}
            formatado = f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
            resposta = f"{identificacao}\nCNPJ do ente: {formatado}"
            fontes.append(f"SICONFI — {dados['fontes'][-1]}")
        elif encontrados or opcoes:
            opcoes = encontrados or opcoes
            alternativas = [f"{item['municipio']}/{item['uf']}" for item in opcoes]
            lista = ", ".join(alternativas[:-1]) + " ou " + alternativas[-1]
            resposta = f"A qual município você se refere: {lista}?"
        else:
            local = f"{municipio}/{uf}" if uf else municipio
            resposta = f"Não encontrei “{local}” na lista consultada do IBGE. Pode conferir a grafia?"
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as erro:
        resposta = identificacao or "Não foi possível concluir a identificação do município."
        limitacoes = [f"Consulta incompleta no {etapa}: {erro}"]
    turno = RespostaPrevidenciaria(regime="Não se aplica", assunto="Identificação do ente",
                                   resposta=resposta, fontes=fontes, limitacoes=limitacoes)
    return turno, {"opcoes": opcoes, "fontes": fontes, "ente": ente_confirmado}


def buscar_cadastro_municipal(
    municipio: str, uf: str, mensagens: Annotated[list[BaseMessage], InjectedState("messages")],
) -> tuple[str, dict]:
    """Identifica o ente no IBGE e busca seu CNPJ no SICONFI. Use uf vazia quando omitida."""
    turno, cadastro = resolver_ente(municipio, uf, mensagens)
    return turno.model_dump_json(), cadastro
