def delegar_cadastro_40(state,config: RunnableConfig):
    from v140.agenttool_40 import equipe
    ret=equipe("cadastro",equipe_cadastral_15,state,config,print)
    if ret["status"]=="OK":
        return Command(update=ret["dados"],goto="supervisionar_atendimento")
    a=auditoria_do_turno_21(state)
    obj=RespostaPrevidenciaria(regime="A esclarecer",assunto="Fontes e limites de aplicação",
        resposta="A consulta cadastral foi interrompida. É necessária revisão humana antes de concluir.",
        fontes=[],limitacoes=["Agente cadastral indisponível. Nenhum dado foi inferido."])
    a.setdefault("inicial",obj.model_dump())
    a["eventos"].append(sup21.evento("equipe_cadastral","conferir_resposta","proposta",falha="SPECIALIST_ERROR"))
    return Command(update={"auditoria_21":a,"candidata_21":AIMessage(content=obj.model_dump_json()),
        "correcao_21":{},"pedido_48":None,"retornos_48":{}},goto="conferir_resposta")

"""Montagem comum do serviço. A sequência didática da 31C à 31F continua disponível."""
from v140.producao_30 import configurar, conferir_secrets, resumo as resumo_30
triage_llm, specialist_llm, MODELOS_30 = configurar(
    ESCOLHA_LLM, ESCOLHA_TRIAGEM, ESCOLHA_NORMATIVO, carregar_secret_56)
from v140.etica_29 import (TrajectoryStep, AgentExecutionTrace, OperationalBoundsEnforcer,
                          EthicalTrajectoryVerdict, EUAIActAssessment, construir_grafo_29, quadro_29)
from v140.trilha_29 import carregar_banco, ler_conversa, registrar_operador, mostrar_controles
from v140.impacto_29 import avaliar_impacto, matriz_impacto
from v140.relatorio_29 import salvar_29

class Estado31Atendimento(Estado28):
    """Estado específico do atendimento com governança."""
    identificador_trajetoria_29: str

def preparar_politica_31(nome, responsavel, operador, limite_turno, limite_conversa, juiz):
    _, _, fila = caminhos_26(nome)
    gov.politica(operador, limite_turno, limite_conversa, False)
    politica = gov.politica(responsavel, limite_turno, limite_conversa, juiz)
    registrar_operador(fila, "abrir", operador.strip(), politica.responsavel)
    configurar_28(politica.responsavel, limite_turno, limite_conversa, juiz)
    suspensao_28.operador = operador.strip()
    suspensao_28.responsavel = politica.responsavel
    return politica

print("31C · Política, estado e controles disponíveis.")

def entregar_com_trilha_31(state, config: RunnableConfig):
    dados = entregar_com_controle_28(state, config)
    registro = dados["auditoria_21"]
    registro["producao_30"] = resumo_30()
    from v140.fontes_110 import auditar_web
    auditar_web(registro,turno(state["messages"]))
    from v140.auditoria_30 import vincular_entrega
    vincular_entrega(registro, turno(state["messages"]))
    guarda = registro["governanca_28"]
    permitidas = sum(p["acao"]=="permitir" for p in guarda["passos"])
    if (guarda["pedido"] != registro["id"] or
            guarda["anteriores"] + permitidas != guarda["total"]):
        raise ValueError("Confira o vínculo entre o pedido e as delegações antes da entrega.")
    registro["trajetoria_29"] = dict(origem="31I", pedido=registro["id"],
                                     autorizadas=permitidas, acumulado=guarda["total"])
    dados["identificador_trajetoria_29"] = registro["id"]
    return dados

def passos_29(trilhas, turno_escolhido):
    if turno_escolhido < 0:
        raise ValueError("Use 0 para todos ou o número do turno.")
    for tr in trilhas:
        if turno_escolhido and tr.turno != turno_escolhido:
            continue
        print("Turno", tr.turno, "·", tr.trace_id[:10], "·", tr.entrega)
        for p in tr.steps:
            print(p.step_id, p.action_type, p.tool_name, p.evidencia_id[:10], p.content[:460])

print("31D · Vínculo e conferência de trajetória preparados.")

def auditar_trajetorias_29(trilhas, autorizar=False):
    fabrica = saida_estruturada_56 if autorizar is True else None
    grafo = construir_grafo_29(fabrica)
    if fabrica and trilhas:
        print("Parecer adicional solicitado ·", MODELO_LLM, "· até", len(trilhas), "trajetórias elegíveis e eventuais tentativas.")
    return [grafo.invoke({"trajetoria":tr})["resultado"] for tr in trilhas]

print("31E · Auditor preparado. Nenhuma avaliação solicitada.")

def entregar_com_fidelidade_37(state, config: RunnableConfig):
    from v140.fidelidade_37 import entregar
    return entregar(globals(),state,config)

def construir_atendimento_31(router=None):
    g = StateGraph(Estado31Atendimento)
    supervisor, cadastro = "supervisionar_atendimento", "equipe_cadastral"
    descobrir, conferir = "descobrir_capacidade", "conferir_resposta"
    monitor = "vigiar_delegacao"
    g.add_node("conferir_entrada_26", conferir_entrada_26)
    # A ordem é regra de negócio. O modelo não escolhe se haverá mascaramento.
    g.add_node("preemptive_pii_mask", preemptive_pii_mask)
    g.add_edge(START, "preemptive_pii_mask")
    g.add_edge("preemptive_pii_mask", "conferir_entrada_26")
    g.add_edge("conferir_entrada_26", "controle_entrada")
    if router is not None:
        router.adicionar(g)
    else:
        g.add_node("controle_entrada", iniciar_controle_28, destinations=(supervisor,"revisao_28","entregar"))
    g.add_node("revisao_28", revisar_individual_28)
    g.add_edge("revisao_28","entregar")
    g.add_node(supervisor, supervisor_28, destinations=("triagem_previdenciaria", monitor, descobrir, conferir))
    g.add_node("triagem_previdenciaria", triagem_28, destinations=(monitor, descobrir, conferir))
    if router is not None:
        g.add_node(monitor,router.vigiar,destinations=(cadastro,"cooperar","enviar_a2a","entregar","blocked_handler"))
    else:
        g.add_node(monitor, vigiar_delegacao_28, destinations=(cadastro,"cooperar","enviar_a2a","entregar"))
    if globals().get("BLOCO_ORIGEM")==40:
        g.add_node(cadastro,delegar_cadastro_40,destinations=(supervisor,conferir))
    else:
        g.add_node(cadastro, equipe_cadastral_15)
        g.add_edge(cadastro,supervisor)
    g.add_node(descobrir, preparar_envio_28)
    g.add_edge(descobrir,monitor)
    g.add_node("enviar_a2a", enviar_a2a_22)
    g.add_edge("enviar_a2a","receber_a2a")
    g.add_node("receber_a2a", receber_a2a_22, destinations=(supervisor,"complementar_tarefa","reter_falha"))
    g.add_node("complementar_tarefa", complementar_28)
    g.add_edge("complementar_tarefa", monitor)
    g.add_node("reter_falha",reter_falha_22)
    g.add_edge("reter_falha",conferir)
    g.add_node("cooperar",cooperar_19)
    g.add_edge("cooperar",supervisor)
    g.add_node(conferir, conferencia_28, destinations=(monitor,descobrir,"autorizar_entrega","entregar"))
    g.add_node("autorizar_entrega",revisar_conta_25)
    g.add_edge("autorizar_entrega","entregar")
    g.add_node("entregar",entregar_com_fidelidade_37 if globals().get("BLOCO_ORIGEM") in (37,38,40) else entregar_com_trilha_31)
    g.add_edge("entregar",END)
    return g

construtor_final_31 = construir_atendimento_31()
ambiente_fila_31 = executor_26.__globals__
if ambiente_fila_31.get("BLOCO_ATIVO_95") != 31:
    raise RuntimeError("Confira a montagem do atendimento da 31C até a 31F.")
ambiente_fila_31.update(triage_llm=triage_llm, specialist_llm=specialist_llm, MODELOS_30=MODELOS_30,
                        construtor_da_fila=construtor_final_31, omitir_cpf=proteger_28,
                        suspensao_28=suspensao_28, conferir_lote_12=conferir_leituras_28)
ETAPAS_24.update(preemptive_pii_mask=("Privacidade","Conferindo a proteção de dados da pergunta."),
    controle_entrada=("Controle","Verificando o pedido e o histórico."),
    vigiar_delegacao=("Controle","Conferindo o destino e os limites da delegação."),
    revisao_28=("Revisor","Solicitando uma decisão humana sobre a orientação."))

