"""Componentes da v140 · pesquisa_supervisionada. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

def interpretar_lote_12(papel, historico, leituras, config):
    pergunta = turno(historico)[0].text
    fontes = fontes_do_papel_48(leituras, papel, pergunta)
    pedido = next((m for m in reversed(historico) if isinstance(m, AIMessage) and m.tool_calls), None)
    contexto = contexto_publico_48([*historico, *leituras])
    if pedido:
        contexto["delegacao"] = pedido.response_metadata.get("delegacao_48", {})
    parecer = decidir_papel_48(papel, {"devolver": "Interpretar as leituras e devolver a conclusão e suas lacunas."},
                               pergunta, contexto, fontes, config)
    return [m.model_copy(update={"response_metadata": {**m.response_metadata, "entrega_48": parecer}}) for m in leituras]


def consultar_com_agente_cadastral_48(state, config: RunnableConfig):
    coleta = consultar_cadastro_12(state, config)
    leituras = interpretar_lote_12("cadastro", state["messages"], coleta["retornos_cadastro"], config)
    return {"messages": leituras, "retornos_cadastro": leituras}


def conferir_documentos_12(state: EstadoDocumental12, config: RunnableConfig):
    pedido = state["historico"][-1]
    leituras = conferir_lote_12(pedido.tool_calls, state["leituras"])
    return {"leituras": interpretar_lote_12("normas", state["historico"], leituras, config)}


def adaptar_documental_12(subgrafo):
    # O adaptador deixa explícitos o grafo invocado e a tradução do estado.
    def delegar_documentos_12(state: EstadoSupervisor12, config: RunnableConfig):
        historico = mensagens_da_equipe_12(state["messages"], "documental")
        parecer = subgrafo.invoke({"historico": historico}, config=config)
        return {"retornos_documentais": parecer["leituras"]}
    return delegar_documentos_12


def reunir_leituras_12(state: EstadoSupervisor12):
    leituras = [*state.get("retornos_cadastro", []), *state.get("retornos_documentais", [])]
    ordenadas = conferir_lote_12(state["messages"][-1].tool_calls, leituras)
    return {"messages": ordenadas, "retornos_cadastro": [], "retornos_documentais": []}


def supervisionar_12(state: EstadoAtendimento12, config: RunnableConfig):
    historico = list(state["messages"])
    ultima = historico[-1]
    leituras = []
    if isinstance(ultima, AIMessage) and ultima.tool_calls:
        lote = [*state.get("guardadas_48", []), *state.get("retornos_cadastro", []), *state.get("retornos_documentais", [])]
        if state.get("destinos_adiados_48"):
            # O supervisor já escolheu ouvir as equipes em sequência. Nenhum par pedido/retorno é quebrado.
            return {"destinos": state["destinos_adiados_48"], "destinos_adiados_48": [], "guardadas_48": lote,
                    "retornos_cadastro": [], "retornos_documentais": [], "retorno_direto": True}
        leituras = conferir_lote_12(ultima.tool_calls, lote)
        historico.extend(leituras)
    decisao = decidir_supervisao_12({**state, "messages": historico}, config)
    base = decisao["messages"][0]
    destinos = decisao["destinos"]
    pergunta = turno(historico)[0].text
    pareceres = []
    for m in turno(historico):
        if isinstance(m, ToolMessage):
            entrega = m.response_metadata.get("entrega_48")
            if entrega and entrega not in pareceres:
                pareceres.append(entrega)
    opcoes = {d: "Ouvir primeiro a equipe " + d for d in destinos}
    if len(destinos) > 1:
        opcoes["juntas"] = "Delegar às duas equipes no mesmo passo."
    if not destinos:
        opcoes["publicar"] = "Consolidar a resposta e as evidências recebidas."
    contexto = contexto_publico_48(historico, base)
    contexto.update(entregas=pareceres[-6:], ferramentas=[{"nome": c["name"], "argumentos": c["args"]} for c in base.tool_calls])
    escolha = decidir_papel_48("supervisor", opcoes, pergunta, contexto, passagens_das_entregas_48(pareceres), config)
    adiados = []
    if destinos:
        if escolha["acao"] != "juntas":
            adiados = [d for d in destinos if d != escolha["acao"]]
            destinos = [escolha["acao"]]
        base = base.model_copy(update={"response_metadata": {**base.response_metadata, "delegacao_48": escolha}})
    else:
        base = compor_com_provas_48(base, pareceres, escolha, pergunta)
    return {**decisao, "messages": [*leituras, base], "destinos": destinos, "evento_48": escolha,
            "destinos_adiados_48": adiados, "guardadas_48": [],
            "retornos_cadastro": [], "retornos_documentais": [], "retorno_direto": True}


def encaminhar_12(state: EstadoSupervisor12):
    return state["destinos"] or ["FINISH"]


# Cadastro compartilha messages. A decisão após cada lote retorna ao Supervisor,
# que mantém o histórico e delega a próxima ação à equipe correspondente.
cadastro_builder_12 = StateGraph(EstadoAtendimento12, input_schema=ReActState, output_schema=SaidaCadastro12)
cadastro_builder_12.add_node("model", modelo_cadastro_12)
cadastro_builder_12.add_node("tools", consultar_com_agente_cadastral_48)
cadastro_builder_12.add_edge(START, "model")
cadastro_builder_12.add_conditional_edges("model", tools_condition)
cadastro_builder_12.add_edge("tools", "model")
cadastro_12 = cadastro_builder_12.compile()

documental_builder_12 = StateGraph(EstadoDocumental12)
documental_builder_12.add_node("pesquisar_documentos", pesquisar_documentos_12)
documental_builder_12.add_node("conferir_leituras", conferir_documentos_12)
documental_builder_12.add_edge(START, "pesquisar_documentos")
documental_builder_12.add_edge("pesquisar_documentos", "conferir_leituras")
documental_builder_12.add_edge("conferir_leituras", END)
documental_12 = documental_builder_12.compile()
delegar_documentos_12 = adaptar_documental_12(documental_12)

def construir_supervisor_12(*, retomar_fluxo_anterior=False):
    pai = StateGraph(EstadoAtendimento12)
    no_supervisor = decidir_supervisao_12 if retomar_fluxo_anterior else supervisionar_12
    pai.add_node("supervisor", no_supervisor)
    pai.add_node("cadastro", cadastro_12)
    pai.add_node("documental", delegar_documentos_12)
    pai.add_edge(START, "supervisor")
    pai.add_conditional_edges("supervisor", encaminhar_12,
                              {"cadastro": "cadastro", "documental": "documental", "FINISH": END})
    if retomar_fluxo_anterior:
        # Um checkpoint antigo pode ter o nó reunir_leituras na fila de execução.
        pai.add_node("reunir_leituras", reunir_leituras_12)
        pai.add_edge("cadastro", "reunir_leituras")
        pai.add_edge("documental", "reunir_leituras")
        pai.add_edge("reunir_leituras", "supervisor")
    else:
        pai.add_edge("cadastro", "supervisor")
        pai.add_edge("documental", "supervisor")
    return pai
