"""Componentes da v140 · evidencias. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

class EstadoSequencial13(ReActState):
    proposta: AIMessage | None
    entes_prefeitos: list[dict] | None
    pedido_taxa: dict | None
    parecer: dict | None


def coletar_prefeitos_13(historico, config):
    if par_explicito_95(historico[-1].text):
        lote = []
        for _ in range(12):
            pedido = decisao_dos_prefeitos_12([*historico,*lote])
            if not pedido.tool_calls:
                return {"messages":lote,"proposta":pedido,"pedido_taxa":None,"parecer":None}
            lote.append(pedido)
            execucao = executar_ferramentas({"messages":[*historico,*lote]},config)["messages"]
            lote.extend(conferir_lote_12(pedido.tool_calls,execucao))
        raise GraphRecursionError("Limite da consulta de titulares atingido.")
    locais, chamadas, esclarecer = preparar_prefeitos_12(historico)
    if esclarecer is not None:
        return {"messages": [], "proposta": esclarecer, "pedido_taxa": None, "parecer": None}
    lote = []
    for inicial in chamadas:
        ctx = inicial.response_metadata[MARCA18]
        for _ in range(4):
            chamada = seguir_prefeito_61(ctx, lote)
            if not chamada.tool_calls:
                break
            lote.append(chamada)
            try:
                leituras = executar_ferramentas({"messages":[*historico,*lote]},config)["messages"]
            except (httpx.HTTPError, OSError) as erro:
                acao = chamada.tool_calls[0]
                leituras = [ToolMessage(content=f"Falha de acesso à fonte ({type(erro).__name__}).",
                                        name=acao["name"],tool_call_id=acao["id"],status="error")]
            lote.extend(conferir_lote_12(chamada.tool_calls,leituras))
    return {"messages": lote, "proposta": None, "pedido_taxa": None,
            "entes_prefeitos": locais, "parecer": None}


def consultar_fontes(state: EstadoSequencial13, config: RunnableConfig):
    """Reúne leituras com a política da 12D e conserva os pares pedido/retorno."""
    historico = list(state["messages"])
    if isinstance(historico[-1], HumanMessage) and pedido_de_prefeitos_13(historico[-1].text):
        return coletar_prefeitos_13(historico, config)
    inicio = len(historico)
    for _ in range(config.get("recursion_limit", 64)):
        proposta = geral_ou_reativo_31({"messages": historico}, config)
        if not proposta.tool_calls:
            return {"messages": historico[inicio:], "proposta": proposta,
                    "pedido_taxa": None, "parecer": None}

        historico.append(proposta)
        equipes = list(dict.fromkeys(responsavel_12[c["name"]] for c in proposta.tool_calls))
        lote = []
        for equipe in equipes:
            if equipe == "cadastro":
                lote.extend(consultar_cadastro_12({"messages": historico}, config)["retornos_cadastro"])
            else:
                selecionadas = mensagens_da_equipe_12(historico, equipe)
                lote.extend(pesquisar_documentos_12({"historico": selecionadas}, config)["leituras"])
        historico.extend(conferir_lote_12(proposta.tool_calls, lote))

        pedido = proposta.response_metadata.get("pedido_composto_26", {})
        if set(pedido.get("campos", [])) == {"draa", "pdf"}:
            leituras = {m.name: m for m in historico[inicio:] if isinstance(m, ToolMessage)}
            cadastro = leituras.get(API18)
            dados = cadastro.artifact if cadastro and isinstance(cadastro.artifact, dict) else {}
            if {API18, "consulta_texto"} <= leituras.keys() and not (dados.get("opcoes") and not dados.get("ente")):
                return {"messages": historico[inicio:], "proposta": None,
                        "pedido_taxa": pedido, "parecer": None}
    raise GraphRecursionError("O coletor atingiu o limite de rodadas de consulta.")


def conferir_evidencias(state: EstadoSequencial13):
    """Confere os resultados no escopo do turno antes de liberá-los ao redator."""
    atual = turno(state["messages"])
    pedidos = [c for m in atual if isinstance(m, AIMessage) for c in m.tool_calls]
    leituras = conferir_lote_12(pedidos, [m for m in atual if isinstance(m, ToolMessage)])
    if state.get("entes_prefeitos"):
        return {"parecer": conferir_prefeitos_13(state["entes_prefeitos"], atual, leituras)}
    pedido = state["pedido_taxa"]
    if pedido:
        fontes = {m.name: m for m in leituras}
        parecer = conferir_taxa_e_pdf(pedido, fontes)
        return {"parecer": parecer}

    proposta = state["proposta"]
    resposta = RespostaPrevidenciaria.model_validate_json(proposta.text)
    # As regras específicas já aplicadas pela 12D incluem a conferência de citações,
    # a memória da conversa e os pedidos de esclarecimento.
    limites = list(resposta.limitacoes)
    for leitura in leituras:
        if leitura.status == "error":
            limites.append(f"A ferramenta {leitura.name} devolveu erro neste turno.")
    linhas = [resposta.resposta]
    itens = []
    if proposta.response_metadata.get("campo_unico") and re.fullmatch(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", resposta.resposta):
        cadastros = {m.artifact["ente"].get("cnpj") for m in leituras if m.name == "identificar_municipio"
                     and m.status == "success" and isinstance(m.artifact, dict) and m.artifact.get("ente")}
        if cadastros:
            if cadastros == {re.sub(r"\D", "", resposta.resposta)}:
                itens.append("CNPJ conferido no retorno de identificação do ente.")
            else:
                linhas = ["O CNPJ não pôde ser confirmado no cadastro consultado."]
                limites.extend(linhas)
    referencias = list(dict.fromkeys(resposta.fontes))
    limites = list(dict.fromkeys(limites))
    return {"parecer": {"regime": resposta.regime, "assunto": resposta.assunto,
                        "linhas": linhas, "fontes": referencias, "pendencias": limites, "itens_conferidos": itens}}


def responder_consulta(state: EstadoSequencial13):
    """Monta a resposta pública a partir dos campos liberados pelo conferidor."""
    parecer = state["parecer"]
    if state["pedido_taxa"]:
        final = redigir_taxa_e_pdf(parecer)
        dados = memoria_do_turno_26([*turno(state["messages"]), final])
        if dados and parecer["teto"]:
            dados["teto_confirmado"] = parecer["teto"]
        final = final.model_copy(update={"response_metadata": {**final.response_metadata, MEMORIA_26: dados}})
    else:
        resposta = RespostaPrevidenciaria(regime=parecer["regime"], assunto=parecer["assunto"],
                      resposta="\n".join(parecer["linhas"]), fontes=parecer["fontes"],
                      limitacoes=parecer["pendencias"])
        if state.get("entes_prefeitos"):
            final = AIMessage(content=resposta.model_dump_json(),
                              response_metadata={"contexto_v18": {"locais": state["entes_prefeitos"]}})
        else:
            final = state["proposta"].model_copy(update={"content": resposta.model_dump_json()})
    return {"messages": [final], "entes_prefeitos": None, "proposta": None, "pedido_taxa": None, "parecer": None}

def leituras_do_turno_13(mensagens, proposta=None):
    leituras = {}
    atual = turno(mensagens)
    if proposta and proposta.response_metadata.get("reuso_comparacao_45") and len(mensagens) > len(atual):
        atual = turno(mensagens[:-len(atual)])
    for i, m in enumerate((m for m in atual if isinstance(m, ToolMessage)), 1):
        try:
            corpo = RespostaPrevidenciaria.model_validate_json(m.text)
            texto, fontes = corpo.resposta, corpo.fontes
        except ValidationError:
            texto, fontes = m.text, []
        documentos = leituras_municipais_42(m)
        if documentos and re.search(r"regras?|requisitos?|dependentes|quem pode", turno(mensagens)[0].text, re.I):
            # Atos individuais já puderam fornecer pistas ao pesquisador. Envie à revisão a base da resposta geral.
            gerais = [e for e in documentos if not ato_individual_47(e)]
            if len(gerais) < len(documentos):
                documentos = gerais
                texto = "\n\n".join(e["fonte"] + "\n" + e["trecho"] for e in gerais)
                fontes = [e["fonte"] for e in gerais]
        if isinstance(m.artifact, dict) and isinstance(m.artifact.get("fontes"), dict):
            fontes = [*fontes, *[v for v in m.artifact["fontes"].values() if isinstance(v, str)]]
        fontes = list(dict.fromkeys([*fontes, *[d["fonte"] for d in documentos if d.get("fonte")]]))
        leituras[f"F{i}"] = {"ferramenta": m.name, "status": m.status, "texto": texto, "fontes": fontes,
                              "documentos": documentos}
    return leituras
