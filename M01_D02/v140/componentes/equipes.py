"""Componentes da v140 · equipes. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

from functools import partial

class EstadoHierarquico15(EstadoRede14):
    """Estado compartilhado entre supervisor e equipes. Cada entrega pertence ao turno corrente."""
    triagem: dict
    encargo_19: dict
    parecer_19: dict
    correcao_21: dict


NOS_EQUIPE_48 = {"cadastro": "equipe_cadastral", "normas": "equipe_normativa"}


def supervisionar_atendimento(state: EstadoHierarquico15, config: RunnableConfig):
    dados = preparar_consulta_48(state, config)
    return delegar_ou_concluir_15(state, dados, config)


def delegar_ou_concluir_15(state, dados, config):
    abertas = chamadas_abertas_48(dados)
    if abertas:
        opcoes = {equipe: {"delegar": [c["name"] for c in abertas.values() if area_da_chamada_48(c) == equipe]}
                  for equipe in dict.fromkeys(area_da_chamada_48(c) for c in abertas.values())}
    else:
        opcoes = {equipe: "Pedir interpretação da evidência e das limitações desta especialidade."
                  for equipe in NOS_EQUIPE_48 if equipe not in dados["revisores_48"]}
        if turno(state["messages"])[0].additional_kwargs.get("regime_atual_95"):
            opcoes.pop("normas", None)
        if dados["revisores_48"]:
            opcoes["publicar"] = "Compor a resposta com as conclusões e citações conferidas das equipes."
    rota=(state.get("guarda_28") or {}).get("router_35")
    if rota:
        from v140.despacho_35 import areas
        permitidas=areas(rota["pares"])
        elegiveis={k:v for k,v in opcoes.items() if k=="publicar" or k in permitidas}
        # Sem equipe elegível, encaminhar a proposta ao controle comum antes de executá-la.
        if not elegiveis and abertas:
            return Command(update=dados,goto=NOS_EQUIPE_48[next(iter(opcoes))])
        opcoes=elegiveis or {"publicar":"Concluir com as limitações das fontes disponíveis."}
    decisao = obter_decisao_48(state, dados, "supervisor", opcoes, config)
    dados["evento_48"] = decisao
    if decisao["acao"] == "publicar":
        final = compor_com_provas_48(dados["pedido_48"], dados["entregas_48"], decisao, turno(state["messages"])[0].text)
        return Command(update={**dados, "messages": [final]}, goto=END)
    return Command(update=dados, goto=NOS_EQUIPE_48[decisao["acao"]])


def coordenar_equipe_15(state, config: RunnableConfig, *, equipe):
    papel = "cadastro" if equipe == "equipe_cadastral" else "normas"
    if (state.get("correcao_21") or {}).get("ativa"):
        return extensoes_95["revisar_pela_equipe_21"](state, config, papel)
    if state.get("encargo_19"):
        # No Bloco 19, reexaminar apenas as fontes recebidas em uma chamada privada.
        parecer = extensoes_95["examinar_fontes_19"](papel, state["encargo_19"], config)
        return Command(update={"parecer_19": parecer}, goto=END)
    opcoes = acoes_de_leitura_48(chamadas_abertas_48(state), papel)
    meta = state["pedido_48"].response_metadata
    conceitos = (meta.get("pesquisa_geral_62") or {}).get("regimes_95")
    if meta.get("etapa_dirigida_19") and (len(opcoes) <= 1 or (conceitos and papel == "normas")
            or (meta.get("pares_web_95") and papel=="cadastro")):
        if not opcoes:
            return Command(goto=END)
        chave = next(iter(opcoes))
        tarefa = tarefa_da_chamada_15(chamadas_abertas_48(state)[chave])
        return Command(update={"selecionada_48": chave}, goto=tarefa)
    if not opcoes:
        opcoes["devolver"] = "Entregar ao supervisor a conclusão própria, as passagens pertinentes e o que segue em aberto."
    decisao = obter_decisao_48(state, state, papel, opcoes, config)
    if decisao["acao"] == "devolver":
        revisores = state["revisores_48"]
        interpretou_leitura = any(area_da_chamada_48(c) == papel and c["id"] in state["retornos_48"]
                                  for c in state["pedido_48"].tool_calls)
        if not state["pedido_48"].tool_calls or interpretou_leitura:
            revisores = list(dict.fromkeys([*revisores, papel]))
        return Command(update={"entregas_48": [*state["entregas_48"], decisao],
                               "revisores_48": revisores, "evento_48": decisao}, goto=END)
    chamada = chamadas_abertas_48(state)[decisao["acao"]]
    return Command(update={"selecionada_48": chamada["id"], "evento_48": decisao}, goto=tarefa_da_chamada_15(chamada))


def executar_tarefa_15(state, config: RunnableConfig, *, tarefa):
    chave = state["selecionada_48"]
    chamada = chamadas_abertas_48(state)[chave]
    if tarefa_da_chamada_15(chamada) != tarefa:
        raise ValueError("O nó não corresponde à ferramenta selecionada pelo coordenador.")
    pedido=state["pedido_48"]
    par=pedido.response_metadata.get("pares_web_95")
    if par and globals().get("BLOCO_ATIVO_95") in (29,30,31):
        from v140.dupla import executar_par
        return executar_par(state,config,executar_leitura_48,conferir_lote_12,suspensao_28,WEB_OFICIAL)
    return executar_leitura_48(state, state, chave, config)

def montar_equipe_15(equipe, coordenador, tarefas):
    construtor = StateGraph(EstadoHierarquico15)
    construtor.add_node(coordenador, partial(coordenar_equipe_15, equipe=equipe),
                        destinations=(*tarefas, END))
    construtor.add_edge(START, coordenador)
    for tarefa in tarefas:
        construtor.add_node(tarefa, partial(executar_tarefa_15, tarefa=tarefa))
        construtor.add_edge(tarefa, coordenador)
    return construtor.compile(name=equipe)


equipe_cadastral_15 = montar_equipe_15(
    "equipe_cadastral", "coordenar_cadastro", ("identificar_ente", "ler_declaracao", "consultar_titulares"))
equipe_normativa_15 = montar_equipe_15(
    "equipe_normativa", "coordenar_normas", ("consultar_pdf", "consultar_acervo", "consultar_portal_oficial"))

def construir_hierarquico_15(cadastral, normativa):
    grafo = StateGraph(EstadoHierarquico15)
    grafo.add_node("supervisionar_atendimento", supervisionar_atendimento,
                                       destinations=("equipe_cadastral", "equipe_normativa", END))
    grafo.add_edge(START, "supervisionar_atendimento")
    for equipe in (cadastral, normativa):
        grafo.add_node(equipe.name, equipe)
        grafo.add_edge(equipe.name, "supervisionar_atendimento")
    return grafo
