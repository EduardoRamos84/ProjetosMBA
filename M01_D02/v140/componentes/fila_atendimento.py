"""Fila, pausas e interface. O construtor é fornecido pela montagem em curso."""
from v140.fila import abrir_fila, ler_fila
from v140 import controle_turno as controle

def caminhos_26(nome):
    thread = identificador_conversa_19("31I" if BLOCO_ATIVO_95==31 else f"{BLOCO_ATIVO_95}F", nome)
    banco = pasta_conversas / (thread + ".sqlite")
    return thread, banco, banco.with_suffix(".fila.json")

def conferir_entrada_26(state, config: RunnableConfig):
    # A ordem é verificada antes de consultar qualquer fonte.
    msg = state["messages"][-1]
    chave = msg.additional_kwargs.get("fila_26", {})
    if (not isinstance(msg, HumanMessage) or chave.get("pedido") != msg.id
            or chave.get("conversa") != config["configurable"]["thread_id"]
            or chave.get("turno") != sum(isinstance(m, HumanMessage) for m in state["messages"])):
        raise ValueError("O pedido não corresponde ao turno desta conversa.")
    # A fila só entrega este pedido depois de salvar o turno anterior.
    antes = state["messages"][:-1]
    texto = controle.interpretar(msg.text)
    anterior = controle.recorte_anterior(turno(antes)) if antes else None
    if (state.get("auditoria_21") or {}).get("status") == "retida":
        anterior = None
    alvo = controle.pedido(texto, anterior)
    # Reaproveitar a leitura de pedidos explícitos já existente no atendimento.
    if not alvo and re.search(r"patronal", texto, re.I) and not re.search(r"resumindo|total da patronal", texto, re.I):
        direto = consulta_declaracao_42([msg.model_copy(update={"content":texto})], antes)
        if (direto and direto.response_metadata.get("pedido_draa_42") and texto.count("/") == 1
                and len(set(re.findall(r"\b(?:19|20)\d{2}\b",texto))) <= 1):
            alvo = {**direto.response_metadata["pedido_draa_42"], "rubrica":"patronal",
                    "normal":"patronal normal" in sup21.chave(texto)}
    campos = {**msg.additional_kwargs, "original_95":msg.text, "pedido_95":alvo}
    # Com o mesmo ID, o redutor atualiza a mensagem sem contar outro turno.
    return {"messages":[msg.model_copy(update={"content":texto, "additional_kwargs":campos})]}

def consultar_declaracao_26(atual, alvo):
    if "esclarecer" in alvo:
        falta = alvo["esclarecer"]
        texto = (f"Para consultar {falta}, informe o município, a UF e a contribuição desejada."
                 if isinstance(falta, int) else "Informe um único exercício, o município, a UF e a contribuição desejada.")
        aviso = controle.pendente(texto)
        return AIMessage(content=aviso.model_dump_json(), response_metadata={"contexto_ausente_95":True})
    meta = {"pedido_draa_42":alvo}
    if len(atual) == 1:
        chamada = chamada_42(API18, tipo_consulta="draa", ente=alvo["municipio"], uf=alvo["uf"],
                             exercicio=alvo["exercicio"], categoria=alvo["categoria"])
        return AIMessage(content="", tool_calls=[chamada], response_metadata=meta)
    leituras = [m for m in atual if isinstance(m, ToolMessage)]
    if len(leituras)==1:
        filtros = controle.complemento(alvo, leituras[0])
        if filtros:
            return AIMessage(content="", tool_calls=[chamada_42(CSV18, **filtros)], response_metadata=meta)
    resposta, confirmado = controle.declaracao(alvo, leituras)
    if confirmado:
        meta["draa_42"] = confirmado
    else:
        meta["bloqueado_95"] = True
    return AIMessage(content=resposta.model_dump_json(), response_metadata=meta)

extensoes_95.update(declaracao_26=consultar_declaracao_26, conferir_26=controle.conferir)

ETAPAS_24["conferir_entrada_26"] = ("Fila", "Conferindo a ordem do pedido nesta conversa.")

def pausa_atual_26(estado):
    if len(estado.interrupts) != 1:
        raise ValueError("Confira as interrupções do atendimento na auditoria.")
    interrupcao = estado.interrupts[0]
    ponto = estado.config["configurable"]["checkpoint_id"]
    # Não copiar a proposta e as evidências para o arquivo da fila.
    return {"id": ponto + "/" + interrupcao.id,
            "tipo": interrupcao.value.get("tipo", "revisão")}

def executor_26(nome, detalhar=True, *, modo_vetorial="FAISS"):
    if modo_vetorial not in ("FAISS", "SUPABASE", "HIBRIDO"):
        raise ValueError("Confira a base de pesquisa antes de iniciar a fila.")
    modo_fila = modo_vetorial
    modelos_fila = globals().get("MODELOS_30",{})
    thread, banco, _ = caminhos_26(nome)
    cfg = {"configurable": {"thread_id": thread}}

    def executar(item, resposta, pausa_id):
        with abrir_atendimento(banco, construtor_da_fila, fila_exclusiva=True) as (grafo, db):
            estado = grafo.get_state(cfg)
            humanas = [m for m in estado.values.get("messages", []) if isinstance(m, HumanMessage)]
            mesmo = bool(humanas and humanas[-1].id == item["id"])
            numero = item["turno"]
            if len(humanas) != numero - 1 + int(mesmo):
                raise ValueError("A posição da fila diverge do histórico salvo.")
            if estado.next:
                if not mesmo:
                    raise ValueError("Há outro turno pendente neste checkpoint.")
                if estado.interrupts:
                    pausa = pausa_atual_26(estado)
                    if resposta is None:
                        return pausa
                    if pausa["id"] != pausa_id:
                        raise ValueError("A pausa mudou. Consulte a conversa novamente.")
                    entrada = Command(resume=resposta)
                else:
                    if resposta is not None:
                        raise ValueError("Esta etapa não solicitou decisão.")
                    entrada = None
            elif mesmo:
                # O SQLite pode ter sido salvo antes de uma queda na gravação da fila.
                registro = estado.values.get("auditoria_21", {})
                if registro.get("id") != item["id"] or not db.execute(
                        "SELECT 1 FROM auditoria_21 WHERE id=?", (item["id"],)).fetchone():
                    raise RuntimeError("O histórico exige conferência da entrega.")
                validar_entrega_24(registro, estado.values["messages"][-1])
                executar.resultado_95 = (item["id"], registro["status"])
                print("Entrega já salva. Consulte a 35K. Nenhuma pergunta repetida." if globals().get("router_35") else "Entrega já salva. Consulte a 31J. Nenhuma pergunta repetida." if BLOCO_ATIVO_95==31 else f"Entrega já salva. Consulte a {BLOCO_ATIVO_95}G. Nenhuma pergunta repetida.")
                return None
            else:
                if resposta is not None:
                    raise ValueError("Uma decisão não pode abrir uma pergunta.")
                vinculo = dict(pedido=item["id"], conversa=thread, turno=numero)
                if globals().get("BLOCO_ATIVO_95") in (28,29,30,31):
                    vinculo["pii_redacted"] = item.get("pii_redacted", [])
                if globals().get("router_35") and not globals().get("AVULSA_35"):
                    vinculo["interativo_35"]=True
                entrada = {"messages": [HumanMessage(content=item["texto"], id=item["id"],
                                        additional_kwargs={"fila_26": vinculo})]}
            from contextlib import nullcontext
            from v140.producao_30 import turno
            with turno(modo_fila, modelos_fila) if BLOCO_ATIVO_95 in (30,31) else nullcontext():
                def atender():
                    return executar_turno_19(grafo, db, thread, numero, item["texto"], entrada, detalhar)
                if BLOCO_ATIVO_95==30 and getattr(executar,"opcoes_30",None):
                    from v140.observacao_32 import atender_local_30
                    from v140.pacote_31 import BASE
                    saida=atender_local_30(atender,executar.opcoes_30,BASE,nome,thread,item,modo_fila,detalhar)
                else:
                    saida=atender()
            salvo = grafo.get_state(cfg)
            if saida.get("__interrupt__"):
                return pausa_atual_26(salvo)
            if salvo.next or salvo.values["auditoria_21"]["id"] != item["id"]:
                raise RuntimeError("O turno ainda não tem entrega correspondente.")
            executar.resultado_95 = (item["id"], salvo.values["auditoria_21"]["status"])
            return None

    if globals().get("BLOCO_ATIVO_95") in (28,29,30,31):
        from v140 import governanca as seguranca_28
        executar.preparar_entrada_28 = lambda texto, tipos: seguranca_28.preparar_envio(texto,omitir_cpf)
    executar.modo_vetorial = modo_fila
    return executar


def ler_pausa_26(dados, nome):
    item = dados["pendentes"][0]
    thread, banco, _ = caminhos_26(nome)
    with abrir_checkpoint_sqlite(banco) as saver:
        grafo = construtor_da_fila.compile(checkpointer=saver)
        estado = grafo.get_state({"configurable": {"thread_id": thread}})
        if (pausa_atual_26(estado) != dados["pausa"]
                or turno(estado.values["messages"])[0].id != item["id"]):
            raise ValueError("O pedido salvo e a pausa não correspondem.")
        pedido = estado.interrupts[0].value

    return pedido

def decidir_26(pedido, campos):
    # Uma pergunta comum nunca passa por esta função.
    tipo = pedido.get("tipo")
    if tipo in {"complemento_a2a", "escopo_regime_95", "complemento_router_35"}:
        from v140.contexto_35 import resolver_confirmacao
        ente = resolver_confirmacao(pedido, campos["ente"].strip())
        if tipo == "escopo_regime_95":
            valido = escolher_ente_95(pedido, ente)
        elif pedido.get("municipio_uf"):
            valido = formato_municipal_95(ente)
        else:
            valido = ente_valido_22(ente)
        if not valido:
            raise ValueError("Confira o ente ou a opção solicitada.")
        return {**pedido, "ente": ente}
    acao = campos["escolha"]
    if acao not in {"aprovar", "rejeitar", "editar"}:
        raise ValueError("Escolha uma decisão.")
    dados = {"acao": acao}
    if tipo == "autorizacao_25":
        proposta = Pedido25.model_validate(pedido)
        dados["pedido"] = chave_pedido_25(proposta)
        if acao == "editar":
            indice = int(campos["fonte"]) - 1
            if not 0 <= indice < len(proposta.fontes):
                raise ValueError("Selecione uma fonte apresentada.")
            dados.update(texto=campos["redacao"].strip(), fonte=proposta.fontes[indice])
        return validar_decisao_25(proposta, dados).model_dump()
    if acao == "editar":
        dados["texto"] = campos["redacao"].strip()
        if not dados["texto"]:
            raise ValueError("Informe a conclusão revisada e a fonte.")
    return dados

def responder_26(fila, nome):
    dados = fila.estado()
    if dados["situacao"] != "pausada":
        print("Nenhuma decisão ou complemento solicitado. Use /fila para consultar.")
        return
    item = dados["pendentes"][0]
    pedido = ler_pausa_26(dados, nome)
    print(f"Turno {item['turno']} · {item['texto']}")
    tipo = pedido.get("tipo")
    if tipo in {"complemento_a2a", "escopo_regime_95", "complemento_router_35"}:
        resposta = solicitar_ente_22(pedido)
    elif tipo == "autorizacao_25":
        resposta = pedir_25(pedido)
    else:
        resposta = solicitar_revisao_19(pedido)
    if resposta is None:
        print("Pausa mantida. A fila continua salva.")
        return
    sinal=globals().get("suspensao_28")
    if hasattr(sinal,"operador") and globals().get("BLOCO_ATIVO_95") in (28,29,30,31):
        from v140.trilha_29 import registrar_operador
        op=resposta.get("acao") if isinstance(resposta,dict) else ""
        registrar_operador(caminhos_26(nome)[2],"decidir",sinal.operador,sinal.responsavel,
                          item["id"],op if op in ("aprovar","rejeitar","editar") else "complemento")
    fila.retomar(item["id"], omitir_cpf(resposta), pausa_id=dados["pausa"]["id"])

def mostrar_fila_26(dados):
    itens = dados["pendentes"]
    print("Situação ·", dados["situacao"], "· pedidos por concluir ·", len(itens))
    for i, item in enumerate(itens):
        print("  " + ("Primeiro" if i == 0 else "Na fila"),
              "· turno", item["turno"], "·", item["id"][:8], "·", item["texto"][:100])
    if dados["situacao"] == "pausada":
        print("Use /responder para abrir o pedido pendente ou sair para manter a pausa.")
    elif dados["situacao"] in {"falha", "recuperar"}:
        print("Verifique a auditoria da fila. /retomar recupera a fila e pode repetir uma consulta incompleta.")


def conversar_teclado_26(nome, detalhar=True, *, executor_pronto=None):
    _, _, arquivo = caminhos_26(nome)
    print("35J · IA ·" if globals().get("router_35") else "31I · IA ·" if BLOCO_ATIVO_95==31 else f"{BLOCO_ATIVO_95}F · IA ·" if globals().get("BLOCO_ATIVO_95") in (28,29,30,31) else "26F ·", nome, "·", ESCOLHA_LLM, "· consultas podem gerar cobrança.")
    print("Digite perguntas em sequência. Enter aguarda a fila ou a próxima pausa.")
    print("/fila · /responder · /retomar · sair")
    with abrir_fila(arquivo, executor_pronto or executor_26(nome, detalhar)) as fila:
        mostrar_fila_26(fila.estado())
        while True:
            try:
                texto = input("Você · ").strip()
                acao = texto.casefold()
                if acao in {"sair", "/sair"}:
                    break
                if acao in {"", "/aguardar"}:
                    dados = fila.aguardar()
                    mostrar_fila_26(dados)
                    if dados["situacao"] == "pausada":
                        responder_26(fila, nome)
                elif acao == "/fila":
                    mostrar_fila_26(fila.estado())
                elif acao == "/responder":
                    responder_26(fila, nome)
                elif acao == "/retomar":
                    dados = fila.estado()
                    if dados["situacao"] in {"falha", "recuperar"}:
                        fila.retomar(dados["pendentes"][0]["id"])
                    else:
                        mostrar_fila_26(dados)
                elif acao.startswith("/"):
                    print("Comandos disponíveis · /fila, /aguardar, /responder, /retomar e /sair.")
                else:
                    if globals().get("BLOCO_ATIVO_95") in (28,29,30,31):
                        from v140 import governanca as politica_28
                        seguro, tipos = politica_28.sanitizar(texto)
                        aviso = politica_28.aviso(seguro)
                        if aviso:
                            print(aviso, "Nenhum serviço externo foi acionado pelo assistente.")
                        fila.enviar(politica_28.preparar_envio(seguro,omitir_cpf), tipos_pii=tipos)
                    else:
                        fila.enviar(omitir_cpf(texto))
            except (EOFError, KeyboardInterrupt):
                break
        print("Fechando a entrada. Os pedidos aceitos seguem até a conclusão ou a próxima pausa.")
        mostrar_fila_26(fila.aguardar())

def conversar_26(nome, detalhar=True, modo="Painel", *, executor_pronto=None):
    if modo == "Teclado":
        return conversar_teclado_26(nome, detalhar, executor_pronto=executor_pronto)
    if modo != "Painel":
        raise ValueError("Escolha Painel ou Teclado.")
    from v140.painel_26 import executar_painel, resumo_salvo
    thread, banco, arquivo = caminhos_26(nome)
    anteriores = sup21.resumo(banco) if banco.is_file() and not getattr(executor_pronto,"avulsa",False) else []
    historico = [
        dict(turno=r["turno"], pergunta=omitir_cpf(r["pergunta"]),
             cartao=cartao_resposta_19(RespostaPrevidenciaria.model_validate(r["final"]), detalhar, r if globals().get("BLOCO_ATIVO_95") in (28,29,30,31) else None))
        for r in anteriores if r["thread"] == thread
    ]
    try:
        dados, cartoes = executar_painel(
            nome, getattr(executor_pronto, "rotulo_31", ESCOLHA_LLM), arquivo, executor_pronto or executor_26(nome, detalhar), omitir_cpf,
            lambda dados: ler_pausa_26(dados, nome), decidir_26, detalhar, historico,
            suspensao=globals().get("suspensao_28") if globals().get("BLOCO_ATIVO_95") in (28,29,30,31) else None
        )
    except (KeyboardInterrupt, Exception) as erro:
        print("Painel interrompido ·", type(erro).__name__)
        print("Confira a auditoria antes de reenviar. Reabra a mesma conversa com o mesmo nome e provedor.")
        print("Se o painel estiver indisponível, selecione Teclado na célula de conversa.")
        mostrar_fila_26(ler_fila(arquivo))
        if not isinstance(erro, (KeyboardInterrupt, ImportError)):
            raise
        return
    print("Atendimento encerrado ·", nome)
    mostrar_fila_26(dados)
    resumo_salvo(nome, cartoes)
