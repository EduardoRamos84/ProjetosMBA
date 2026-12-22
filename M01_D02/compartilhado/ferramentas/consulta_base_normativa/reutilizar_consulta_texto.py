"""Reúso de buscas normativas dentro da mesma pergunta do usuário."""

import json

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables.config import RunnableConfig


def chave_da_consulta(chamada):
    # Omissão de um filtro opcional tem o mesmo efeito que seu valor padrão.
    # A ordem das expressões para o PDF é preservada no resultado vetorial.
    if chamada["name"] == "consulta_texto":
        padroes = {"ente": "", "norma": "", "ler_norma": False}
    else:
        padroes = {"ente_da_norma": "", "expressoes_pdf": [], "objetivo": "geral", "referencias_artigos": []}
    filtros = {**padroes, **chamada["args"]}
    return chamada["name"], json.dumps(filtros, sort_keys=True, ensure_ascii=False)


def busca_concluida(mensagem):
    if mensagem.status != "success":
        return False
    dados = mensagem.artifact
    if mensagem.name == "consulta_texto":
        return isinstance(dados, list) and bool(dados)
    # Um FAISS pesquisado sem evidência traz a cobertura e pode indicar PDFs.
    # A falha técnica, mesmo retornada como texto pela ferramenta, não traz cobertura.
    return (isinstance(dados, dict) and bool(dados.get("cobertura"))
            and (bool(dados.get("fontes")) or dados.get("sem_evidencia") is True))


def consultas_respondidas(historico, ferramentas):
    # Percorremos só a pergunta atual. Pelo ID ligamos cada resposta aos
    # argumentos que o modelo enviou, inclusive em lotes com várias ferramentas.
    retornos = {}
    por_consulta = {}
    for mensagem in reversed(historico):
        if isinstance(mensagem, HumanMessage):
            break
        if isinstance(mensagem, ToolMessage) and mensagem.name in ferramentas:
            if busca_concluida(mensagem):
                retornos[mensagem.tool_call_id] = mensagem
        elif isinstance(mensagem, AIMessage):
            for chamada in mensagem.tool_calls:
                resultado = retornos.pop(chamada["id"], None)
                if resultado is not None and resultado.name == chamada["name"]:
                    por_consulta.setdefault(chave_da_consulta(chamada), resultado)
    return por_consulta


def com_reuso_de_consultas(no_ferramentas, ferramentas):
    def executar(state, config: RunnableConfig):
        mensagens = state["messages"]
        pedido = mensagens[-1]
        chamadas = pedido.tool_calls
        if not any(c["name"] in ferramentas for c in chamadas):
            return no_ferramentas.invoke(state, config=config)

        # Envie os pedidos novos ao ToolNode e mantenha os demais na ordem
        # original. Ferramentas fora do reúso são sempre executadas.
        por_consulta = consultas_respondidas(mensagens[:-1], ferramentas)
        previstas = set(por_consulta)
        pendentes = []
        for chamada in chamadas:
            if chamada["name"] not in ferramentas:
                pendentes.append(chamada)
                continue
            chave = chave_da_consulta(chamada)
            if chave not in previstas:
                pendentes.append(chamada)
                previstas.add(chave)
        if len(pendentes) == len(chamadas):
            return no_ferramentas.invoke(state, config=config)

        def executar_lote(lote):
            parcial = pedido.model_copy(update={"tool_calls": lote})
            entrada = {**state, "messages": [*mensagens[:-1], parcial]}
            return no_ferramentas.invoke(entrada, config=config)["messages"]

        executadas = {}
        if pendentes:
            executadas = {m.tool_call_id: m for m in executar_lote(pendentes)}

        # Cada ID solicitado recebe uma resposta. Uma cópia tem ID de mensagem
        # novo para que o grafo conserve também o primeiro retorno.
        respostas = []
        for chamada in chamadas:
            nome = chamada["name"]
            resultado = executadas.get(chamada["id"])
            if nome in ferramentas:
                chave = chave_da_consulta(chamada)
                if resultado is None:
                    anterior = por_consulta[chave]
                    if nome == "consulta_vetorial" and not busca_concluida(anterior):
                        resultado = executar_lote([chamada])[0]
                    else:
                        marca = "pdf_reutilizado" if nome == "consulta_texto" else "vetorial_reutilizada"
                        resultado = anterior.model_copy(update={
                            "id": None, "tool_call_id": chamada["id"],
                            "response_metadata": {**anterior.response_metadata, marca: True},
                        })
                por_consulta[chave] = resultado
            respostas.append(resultado)
        return {"messages": respostas}

    return executar


def com_reuso_de_pdf(no_ferramentas):
    """Configuração usada pelo agente desde a R7."""
    return com_reuso_de_consultas(no_ferramentas, {"consulta_texto"})
