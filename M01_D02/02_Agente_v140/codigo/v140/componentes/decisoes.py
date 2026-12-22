"""Componentes da v140 · decisoes. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

from langgraph.types import Command
def entrada_rede_14(state) -> Literal["consultar_cadastro", "pesquisar_normas"]:
    """Escolhe apenas o ponto de entrada, pela primeira fonte mencionada no pedido."""
    texto = normalizar_nome(state["messages"][-1].text)
    fonte = re.search(r"\b(?:cnpj|cadprev|draa|dipr|segregacao|regime|prefeit[oa]s?|pdfs?|faiss|artigo|art|leis?|normas?|legislacao|base legal)\b", texto)
    if fonte and fonte[0] in {"pdf", "pdfs", "faiss", "artigo", "art", "lei", "leis", "norma", "normas", "legislacao", "base legal"}:
        return "pesquisar_normas"
    return "consultar_cadastro"


def pedido_segregacao_14(historico):
    """A referência documental vem da declaração do próprio ente e exercício."""
    pergunta = normalizar_nome(historico[-1].text).strip(" ?!.")
    partes = re.fullmatch(
        r"(?:(?:o|a) )?(.+?) (?:tem|possui|mantem) segregacao de massa(?: civil)?"
        r"(?: (?:em |no draa (?:de )?)(\d{4}))?\s*[,?]?\s*e qual (?:a )?(norma|lei|artigo|dispositivo)"
        r" (?:trata disso|trata dessa questao|trata do assunto|a fundamenta|regula isso)", pergunta)
    if partes:
        ente, ano, objeto = partes.groups()
        normalizada = f"Qual {objeto} trata da segregação de massa de {ente}" + (f" em {ano}" if ano else "")
        return continuar_norma_cadastral([*historico[:-1], HumanMessage(content=normalizada)])
    return None


def concluir_rede_14(historico, proposta=None, pedido_taxa=None, prefeitos=None):
    estado = {"messages": historico, "proposta": proposta, "pedido_taxa": pedido_taxa,
              "entes_prefeitos": prefeitos}
    estado.update(conferir_evidencias(estado))
    return responder_consulta(estado)["messages"][0]


class EstadoRede14(ReActState):
    entrada_48: str
    pedido_48: AIMessage | None
    retornos_48: dict
    entregas_48: list[dict]
    revisores_48: list[str]
    selecionada_48: str
    repasse_48: str
    evento_48: dict


def area_da_chamada_48(chamada):
    if chamada["name"] == WEB_OFICIAL and normalizar_nome(chamada["args"].get("assunto", "")) in {"prefeito", "dirigente"}:
        return "cadastro"
    return "cadastro" if responsavel_12[chamada["name"]] == "cadastro" else "normas"


def tarefa_da_chamada_15(chamada):
    if chamada["name"] == WEB_OFICIAL:
        return "consultar_titulares" if area_da_chamada_48(chamada) == "cadastro" else "consultar_portal_oficial"
    return {"identificar_municipio": "identificar_ente", API18: "ler_declaracao", CSV18: "ler_declaracao",
            "consulta_texto": "consultar_pdf", "consulta_vetorial": "consultar_acervo"}[chamada["name"]]


def estudo_do_turno_48(historico, config):
    atual = turno(historico)
    alvo = atual[0].additional_kwargs.get("pedido_95")
    if alvo and "declaracao_26" in extensoes_95:
        return extensoes_95["declaracao_26"](atual, alvo)
    proposta = decisao_dos_prefeitos_12(historico)
    if proposta is None and len(atual) == 1:
        proposta = pedido_segregacao_14(historico)
    pedido = next((m for m in reversed(atual) if isinstance(m, AIMessage) and m.tool_calls), None)
    if proposta is None and pedido:
        composto = pedido.response_metadata.get("pedido_composto_26", {})
        leituras = {m.name: m for m in atual if isinstance(m, ToolMessage)}
        if (globals().get("BLOCO_ORIGEM") in (38,40) and set(composto.get("campos",[]))=={"draa","pdf"}
            and pedido.response_metadata.get("contingencia_38") and CSV18 in leituras and "consulta_texto" not in leituras):
            return atender_itens_26(atual,composto)
        if set(composto.get("campos", [])) == {"draa", "pdf"} and {API18, "consulta_texto"} <= leituras.keys():
            artefato = leituras[API18].artifact or {}
            if isinstance(artefato, dict) and not (artefato.get("opcoes") and not artefato.get("ente")):
                return concluir_rede_14(historico, pedido_taxa=composto)
        if MARCA_NORMA in pedido.response_metadata:
            proposta = continuar_norma_cadastral(historico)
    if proposta is None:
        proposta = geral_ou_reativo_31({"messages": historico}, config)
    return proposta if proposta.tool_calls else concluir_rede_14(historico, proposta)


def escopo_da_consulta_48(state):
    """Repassa somente a identidade já conferida para o planejamento do pedido."""
    from v140.contexto_35 import pergunta_independente
    from v140.autonomia_35 import vigentes, local, restrito
    from compartilhado.ferramentas.identificacao_municipio.identificar_municipio import ente_retomado

    historico = state["messages"]
    atual = turno(historico)
    if pergunta_independente(state):
        return atual
    pergunta = atual[0]
    ref = pergunta.additional_kwargs.get("referencia_116")
    if not ref or ref.get("origem") != "conversa" or len(atual) != 1 or len(historico) < 3:
        return historico
    itens = vigentes(state)
    if (len(itens) != 1 or not itens[0].get("is_follow_up") or restrito(pergunta, itens)
            or ref != state["guarda_28"].get("contexto_116")):
        return historico
    ultima = historico[-2]
    if not isinstance(ultima, AIMessage) or ultima.tool_calls:
        return historico
    meta = ultima.response_metadata
    contexto = meta.get("contexto_v18") or {}
    if ((meta.get(MEMORIA_26) or {}).get("ente") or contexto.get("locais")
            or contexto.get("pendente") or contexto.get("opcoes_uf") or meta.get("opcoes_26")):
        return historico
    ente = ente_retomado(historico)
    nome, uf = local(itens[0])
    if not ente or normalizar_nome(nome) != normalizar_nome(ente["municipio"]) or uf != ente["uf"]:
        return historico
    # A camada 26 lê o último turno. A cópia é transitória e não retorna
    # ao checkpoint. Não herdar tema, exercício, alíquotas ou fontes.
    apoio = ultima.model_copy(update={"response_metadata": {**meta, MEMORIA_26: {"ente": ente}}})
    return [*historico[:-2], apoio, pergunta]


def preparar_consulta_48(state, config):
    historico = state["messages"]
    pergunta = turno(historico)[0]
    if not pergunta.id:
        raise ValueError("A entrada do grafo precisa de um ID de mensagem.")
    dados = {k: v for k, v in state.items() if k.endswith("_48")}
    if dados.get("entrada_48") != pergunta.id:
        dados = {"entrada_48": pergunta.id, "pedido_48": None, "retornos_48": {},
                 "entregas_48": [], "revisores_48": [], "repasse_48": "", "selecionada_48": "", "evento_48": {}}
    pedido = dados["pedido_48"]
    custeio = globals().get("BLOCO_ORIGEM") == 40
    if custeio:
        from v140.custeio_conversa import solicitar, extrato
        # Também protege a retomada de um planejamento interrompido antes da leitura.
        if (pedido and not pedido.tool_calls and not dados["retornos_48"]
                and not dados["entregas_48"] and not dados["revisores_48"]
                and (state.get("resultado_19") or {}).get("task_id") != pergunta.id):
            leitura = solicitar(state, pedido)
            if leitura:
                dados.update(pedido_48=leitura, selecionada_48="")
                return dados
    if pedido is None or (pedido.tool_calls and len(dados["retornos_48"]) == len(pedido.tool_calls)):
        # No Bloco 19, retome a pesquisa documental já indicada antes da consulta cadastral.
        retomar = pedido.response_metadata.get("retomar_pesquisa_19") if pedido else None
        from v140.autonomia_35 import planejar
        novo = None
        if custeio and not retomar:
            novo = extrato(state) if pedido else solicitar(state)
            if pedido and novo is None:
                from v140.historico_conversa import extrato_historico
                from v140.conferencia_conversa import crp_atual
                novo=crp_atual(state) or extrato_historico(state,pedido,consolidar_historicos_30)
                from v140.autonomia_35 import vigentes
                from v140.provas_138 import regime_literal
                itens=vigentes(state)
                if (novo is None and len(itens)==1 and itens[0]["action"] in ("consultar","identificar")
                        and itens[0]["resource"]=="ente_federativo"):
                    novo=regime_literal(state,itens[0],rotina=True)
            if novo is None:
                from v140.normas_conversa import planejar_rubricas
                novo=planejar_rubricas(state, CATALOGO)
        if novo is None and not retomar and not pedido:
            if globals().get("BLOCO_ORIGEM") in (38,40):
                from v140.evidencias_134 import primeiro_cadastro
                novo=primeiro_cadastro(state)
            if novo is None:novo=planejar(state,None,iniciar=True)
        # O modelo identifica o tema. A rota especializada conserva as fontes originais.
        if novo is None and not retomar and not pedido:
            from v140.autonomia_35 import titular_do_executivo
            alvo=titular_do_executivo(state)
            if alvo:
                novo=abrir_pedido18({"modo":"prefeito","pedido_titular_95":True},historico,alvo)
        if novo is None and pedido and not retomar:
            from v140.watchdog_38 import oferecer
            novo=oferecer(state,pedido,dados["retornos_48"])
        if globals().get("BLOCO_ORIGEM") in (38,40) and novo is None and pedido and not retomar:
            from v140.conciliacao_131 import direta,apoio_web
            from v140.composicao_135 import complemento
            from v140.criterios_136 import fonte_completa,remissao
            novo=direta(state) or fonte_completa(state)
            if novo is None:
                novo=complemento(state,remissao(state,apoio_web(state)))
        if novo is None:
            escopo = escopo_da_consulta_48(state)
            novo = AIMessage.model_validate(retomar) if retomar else estudo_do_turno_48(escopo, config)
            if not novo.tool_calls and not retomar:
                novo=planejar(state,novo)
        if custeio and not pedido and not novo.tool_calls:
            novo = solicitar(state, novo) or novo
        if pedido and not retomar:
            from v140.watchdog_38 import contingencia
            novo=contingencia(state,pedido,dados["retornos_48"],novo)
        if novo.tool_calls:
            from v140.contexto_35 import vincular_apoio
            novo=vincular_apoio(state,novo)
            # Para consultar CNPJ, a memória só delimita a busca. A rota 18
            # deve ler o cadastro devolvido agora, inclusive se vier sem dados.
            meta = novo.response_metadata
            ctx = meta.get(MARCA18) or {}
            if (ctx.get("modo") == "cnpj" and ctx.get("identidade_final")
                    and len(novo.tool_calls) == 1 and novo.tool_calls[0]["name"] == "identificar_municipio"):
                novo = novo.model_copy(update={"response_metadata": {
                    **meta, MARCA18: {**ctx, "identidade_final": False}}})
            if globals().get("BLOCO_ORIGEM") in (38,40):
                from v140.estabilidade_130 import vetor
                novo=vetor(state,novo)
                from v140.agenttool_40 import priorizar_dispositivo
                novo=priorizar_dispositivo(state,novo,buscar_documento)
            if globals().get("BLOCO_ORIGEM") in (35,36,37,38,40) and not retomar and not pedido:
                from v140.continuidade_123 import consulta_normativa
                from v140.autonomia_35 import vigentes,tentativas
                q,ls=tentativas(state["messages"])
                if (not (state.get("correcao_21") or {}).get("ativa") and
                    not novo.response_metadata.get("norma_do_cadastro") and
                    all(c["name"] in (API18,CSV18) for c in novo.tool_calls)):
                    alternativa=consulta_normativa(state,vigentes(state),q,ls)
                    if alternativa:novo=alternativa
            if globals().get("BLOCO_ORIGEM") in (38,40) and not retomar:
                from v140.composicao_135 import planejar_custeio
                novo=planejar_custeio(state,novo)
            # Uma leitura nova da mesma área requer nova devolução após este lote.
            areas = {area_da_chamada_48(c) for c in novo.tool_calls}
            dados["revisores_48"] = [r for r in dados["revisores_48"] if r not in areas]
        dados.update(pedido_48=novo, retornos_48={}, selecionada_48="")
    return dados


def chamadas_abertas_48(dados):
    return {c["id"]: c for c in dados["pedido_48"].tool_calls if c["id"] not in dados["retornos_48"]}


def leituras_atuais_48(state, dados):
    atuais = [m for m in turno(state["messages"]) if isinstance(m, ToolMessage)]
    vistos = {m.tool_call_id for m in atuais}
    return [*atuais, *(m for i, m in dados["retornos_48"].items() if i not in vistos)]


def obter_decisao_48(state, dados, papel, opcoes, config, *, publicacao_rede=False):
    mensagens = state["messages"]
    pergunta = turno(mensagens)[0].text
    leituras = leituras_atuais_48(state, dados)
    fontes = fontes_do_papel_48(leituras, papel, pergunta, dados["pedido_48"])
    fontes.update(passagens_das_entregas_48(dados["entregas_48"]))
    contexto = contexto_publico_48(mensagens, dados["pedido_48"])
    if dados["pedido_48"].response_metadata.get("decisao_19"):
        contexto["decisao_19"] = True
    if publicacao_rede:
        contexto["publicacao_rede"] = True
    if (papel != "supervisor" or (state.get("guarda_28") or {}).get("router_35")) and state.get("triagem"):
        contexto["triagem"] = state["triagem"]
    contexto["entregas"] = dados["entregas_48"][-6:]
    if globals().get("BLOCO_ORIGEM") in (38,40) and contexto["entregas"]:
        from v140.agenttool_40 import simplificar_entregas
        contexto["entregas"]=simplificar_entregas(contexto["entregas"],fontes)
    anterior = dados.get("evento_48", {})
    if anterior:
        contexto["ultima_delegacao"] = anterior
    return decidir_papel_48(papel, opcoes, pergunta, contexto, fontes, config)


def executar_leitura_48(state, dados, chave, config):
    pedido = dados["pedido_48"]
    chamada = chamadas_abertas_48(dados)[chave]
    from v140.dupla import individualizar
    parcial = individualizar(pedido, chamada)
    if (globals().get("BLOCO_ORIGEM") in (38,40) and len(pedido.tool_calls)>1 and chamada["name"]==API18
        and chamada["args"].get("tipo_consulta")=="regime" and not any(chamada["args"].get(k) for k in ("data_referencia","exercicio","atualizar"))):
        parcial=parcial.model_copy(update={"response_metadata":{**parcial.response_metadata,"consulta_curta":"regime"}})
    entrada = [*state["messages"], parcial]
    area = area_da_chamada_48(chamada)
    config = {**config, "metadata":{**(config.get("metadata") or {}), "executor_95":area}}
    from v140.watchdog_38 import ler
    def invocar():
        if area == "normas":
            from v140.pesquisa_vetorial import escopo_da_leitura
            with escopo_da_leitura(pedido, chamada):
                lote = pesquisar_documentos_12({"historico": entrada}, config)["leituras"]
        else:
            lote = executar_ferramentas({"messages": entrada}, config)["messages"]
        return conferir_lote_12([chamada], lote)[0]
    leitura=ler(chamada,invocar,parcial.response_metadata.get("contingencia_38"))
    if globals().get("BLOCO_ORIGEM") in (38,40) and leitura.name==CSV18:
        from v140.estabilidade_130 import estruturar
        leitura=estruturar(leitura)
        origem=parcial.response_metadata.get("contingencia_38")
        if origem and leitura.status=="success" and isinstance(leitura.artifact,dict):
            leitura=leitura.model_copy(update={"artifact":{**leitura.artifact,"reserva_130":origem}})
    if (globals().get("BLOCO_ORIGEM")==40 and chamada["name"]==API18
            and (pedido.response_metadata.get("dirigida_95")=="historico" or
                 (pedido.response_metadata.get("pedido_v18") or {}).get("modo") in ("historico","historico_unico"))):
        from v140.historico_conversa import ampliar
        ampliada=ampliar(chamada,leitura)
        if ampliada:
            # A evidência completa também passa pelo verificador do Bloco 21.
            leitura=leitura.model_copy(update={"content":ampliada.model_dump_json(),
                "artifact":{**leitura.artifact,"resumo_original_40":leitura.text}})
    retornos = {**dados["retornos_48"], chave: leitura}
    atualizacao = {"retornos_48": retornos, "repasse_48": "", "selecionada_48": ""}
    if len(retornos) == len(pedido.tool_calls):
        # Só o lote completo entra na conversa. O checkpoint mantém as leituras parciais por ID.
        atualizacao["messages"] = [pedido, *conferir_lote_12(pedido.tool_calls, list(retornos.values()))]
    return atualizacao


def acoes_de_leitura_48(abertas, area):
    return {i: {"ferramenta": c["name"], "parametros": c["args"]}
            for i, c in abertas.items() if area_da_chamada_48(c) == area}
