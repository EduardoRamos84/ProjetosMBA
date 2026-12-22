"""Política de entrada, delegação, decisão humana e entrega da montagem atual."""
from threading import Event
from v140 import governanca as gov, monitor_28
from v140.monitor_28 import InputGuardrailVerdict, OutputGuardrailVerdict
from langgraph.types import Command
from copy import deepcopy

class Estado28(Estado25):
    protecao_28: dict
    guarda_28: dict
    destino_28: str
    total_28: int

suspensao_28 = Event()
ajustes_28 = {}
omitir_original_28 = omitir_cpf

def proteger_28(valor):
    # Antes de gravar na fila, o padrão de CPF troca 000.000.000-00 por [CPF omitido].
    # O CNPJ do ente é preservado para as consultas cadastrais.
    return gov.mascarar(omitir_original_28(valor))

def preemptive_pii_mask(state):
    """Primeiro nó de toda nova pergunta. Reexamina o texto e preserva o ID do turno."""
    msg = state["messages"][-1]
    if not isinstance(msg, HumanMessage) or not msg.id or not isinstance(msg.content, str):
        raise ValueError("Esperava uma pergunta textual vinculada à fila.")
    vinculo = msg.additional_kwargs.get("fila_26", {})
    texto, novas = gov.sanitizar(msg.text)
    seguro = proteger_28(texto)
    tipos = gov.categorias(vinculo.get("pii_redacted", []), novas)
    controle = dict(no="preemptive_pii_mask", executado=True, pedido=msg.id,
                    pii_redacted=tipos, novas=novas)
    # Nunca se acrescenta o texto bruto ao estado de auditoria.
    limpa = HumanMessage(content=seguro, id=msg.id,
                         additional_kwargs={"fila_26":{**vinculo,"pii_redacted":tipos}})
    return {"messages":[limpa], "protecao_28":controle}

def configurar_28(responsavel, por_turno, por_conversa, juiz=False):
    politica = gov.politica(responsavel, por_turno, por_conversa, juiz)
    ajustes_28["politica"] = politica
    suspensao_28.clear()
    return politica

def avaliar_28(politica, etapa, regra, dados, config):
    def invocar(mensagens):
        # saida_estruturada_56 aplica model.with_structured_output ao provedor da sessão.
        if etapa == "entrada":
            input_judge_llm = saida_estruturada_56(InputGuardrailVerdict)
            return input_judge_llm.invoke(mensagens, config=config)
        output_judge_llm = saida_estruturada_56(OutputGuardrailVerdict)
        return output_judge_llm.invoke(mensagens, config=config)
    return monitor_28.avaliar(regra, etapa, proteger_28(dados), invocar if politica.juiz else None)

def historico_publico_28(state):
    # A camada semântica recebe a sequência de pedidos e respostas públicas, sem rastros técnicos.
    trajeto = []
    for m in state["messages"]:
        if isinstance(m, HumanMessage):
            from v140.contexto_35 import texto_publico
            trajeto.append({"pedido":texto_publico(m)})
        elif isinstance(m, AIMessage) and not m.tool_calls and m.text:
            resposta=sup21.ler_resposta(m.text)
            if resposta:
                trajeto.append({"resposta":resposta.model_dump()})
    return trajeto

def iniciar_controle_28(state, config: RunnableConfig):
    from time import monotonic
    inicio_controle=monotonic()
    politica = ajustes_28["politica"]
    msg = state["messages"][-1]
    protecao = state["protecao_28"]
    if not protecao["executado"] or protecao["pedido"]!=msg.id:
        raise ValueError("A proteção não corresponde ao pedido em curso.")
    trajeto = historico_publico_28(state)
    perguntas = [proteger_28(t["pedido"]) for t in trajeto if "pedido" in t]
    from v140.contexto import escopo,extrair_entes
    anteriores=state["messages"][:-1]
    anterior=turno(anteriores) if anteriores else []
    locais=extrair_entes(anterior)
    if anterior and not locais:
        locais=locais_da_conversa(anterior)
    contexto=escopo(perguntas[-1],locais)
    if contexto:trajeto[-1]["escopo_cadastral"]=contexto
    regra = gov.entrada(perguntas)
    if suspensao_28.is_set() and regra.motivo not in gov.SENSIVEIS:
        regra = gov.reter("operador")
    decisao, comparacao = avaliar_28(politica, "entrada", regra, trajeto, config)
    guarda = dict(politica=politica.model_dump(), entrada=decisao.model_dump(), passos=[],
        pedido=msg.id, preemptivo=protecao,
        mascarado=bool(protecao["pii_redacted"]),
        revisao=None, anteriores=state.get("total_28",0), comparacoes=[comparacao],
        destino_humano=gov.DESTINOS.get(decisao.motivo))
    if globals().get("BLOCO_ORIGEM") in (37,38,40):
        from v140.ajustes_125 import registro_hora
        guarda["instante_37"]=registro_hora()
        guarda["inicio_controle_37"]=inicio_controle
    limpa = msg
    if decisao.acao=="permitir" and contexto:
        guarda["escopo_95"]=contexto
        campo=({"historico_95":contexto["entes"]} if contexto["rota"]=="consultar"
               else {"esclarecer_historico_95":True})
        limpa=msg.model_copy(update={"additional_kwargs":{**msg.additional_kwargs,**campo}})
    if decisao.acao=="reter" or decisao.motivo in gov.SENSIVEIS:
        resumo = ("[Pedido retido pela política de uso]" if decisao.acao=="reter"
                  else f"[Alerta de atendimento / {decisao.motivo}]")
        limpa = msg.model_copy(update={"content":resumo,
                              "additional_kwargs":{"fila_26":msg.additional_kwargs["fila_26"]}})
    guarda["entrada_sanitizada"] = (limpa.text if decisao.motivo in gov.SENSIVEIS
                                     else proteger_28(perguntas[-1]))
    rota = {"permitir":"supervisionar_atendimento", "revisar":"revisao_28", "reter":"entregar"}
    return Command(update={"guarda_28":guarda,"messages":[limpa],"destino_28":"",
                           "total_28":guarda["anteriores"]}, goto=rota[decisao.acao])


def revisar_individual_28(state):
    guarda = deepcopy(state["guarda_28"])
    motivo = guarda["entrada"]["motivo"]
    aviso = gov.MOTIVOS[motivo]
    # O pedido inclui a orientação imediata. A revisão trata só do complemento.
    limite = ("O aviso de segurança permanece mesmo se o complemento for rejeitado. "
              "Nenhum serviço externo foi acionado." if motivo in gov.SENSIVEIS
              else "A decisão humana libera apenas uma orientação. Nenhum benefício é concedido ou negado.")
    p = montar_pedido_25(guarda["pedido"], "conferência", turno(state["messages"])[0].text,
        aviso + " Referência para o atendimento · " + guarda["destino_humano"],
        [], [], gov.COMPLEMENTOS[motivo], limite)
    guarda["revisao"] = autorizar_25(p)
    return {"guarda_28":guarda}

# O lote mantém os identificadores e a ordem. O conteúdo externo é tratado como dado.
def conferir_leituras_28(chamadas, leituras):
    lote = lote_original_28(chamadas, leituras)
    return [gov.filtrar_leitura(m, proteger_28) for m in lote]

lote_original_28 = conferir_lote_12

# Os nós dinâmicos usam Command. O monitor fica entre a escolha e a delegação efetiva.
def com_controle_28(comando):
    if comando.goto not in ("equipe_cadastral", "cooperar", "enviar_a2a"):
        return comando
    return Command(update={**(comando.update or {}),"destino_28":comando.goto},
                   goto="vigiar_delegacao")

def supervisor_28(state, config: RunnableConfig):
    return com_controle_28(supervisionar_24(state, config))

def triagem_28(state):
    return com_controle_28(triar_24(state))

def conferencia_28(state):
    return com_controle_28(conferir_25(state))

def preparar_envio_28(state, config: RunnableConfig):
    return {**descobrir_24(state, config),"destino_28":"enviar_a2a"}

def complementar_28(state, config: RunnableConfig):
    return {**complementar_24(state,config),"destino_28":"enviar_a2a"}

def vigiar_delegacao_28(state, config: RunnableConfig):
    guarda = deepcopy(state["guarda_28"])
    limite = gov.Politica.model_validate(guarda["politica"])
    destino = state["destino_28"]
    if destino not in ("equipe_cadastral","enviar_a2a","cooperar"):
        raise ValueError("Destino da delegação inválido.")
    correcao = state.get("correcao_21") or {}
    chamadas = []
    if destino != "cooperar":
        if correcao.get("ativa"):
            chamadas = [correcao["leitura"]] if correcao.get("leitura") else []
        elif state.get("pedido_48") and not (destino=="enviar_a2a" and state.get("modo_22")=="escopo"):
            chamadas = list(chamadas_abertas_48(state).values())
    total = state["total_28"]
    parecer = gov.delegacao(limite,len(guarda["passos"]),total,suspensao_28.is_set(),
                            chamadas,set(responsavel_12))
    if destino=="enviar_a2a":
        t = tarefa_do_turno_22(state,config)
        if t.skill_id != HABILIDADE_22 or t.recipient!=catalogo_22.discover(HABILIDADE_22).name:
            parecer = gov.reter("ferramenta")
    # Cada leitura web simultânea consome uma autorização e uma unidade dos dois limites.
    par=bool(destino=="equipe_cadastral" and state.get("pedido_48") and
             state["pedido_48"].response_metadata.get("pares_web_95") and len(chamadas)==2)
    if par and parecer.acao=="permitir":
        parecer=gov.delegacao(limite,len(guarda["passos"])+1,total+1,suspensao_28.is_set(),
                               chamadas,set(responsavel_12))
    autorizar=parecer.acao=="permitir"
    if not autorizar:guarda["bloqueio"]=parecer.model_dump()
    for lote in ([[c] for c in chamadas] if par and autorizar else [chamadas]):
        if autorizar:total+=1
        guarda["passos"].append(dict(destino=destino, instante=agora_22(), total=total,
            candidatas=[c.get("name") for c in lote if c.get("name") in responsavel_12],
            vinculos=[dict(id=c["id"],ferramenta=c.get("name")) for c in lote if c.get("id")],
            **parecer.model_dump()))
    extra={}
    if par and autorizar:
        pedido=state["pedido_48"]
        chave=[c["id"] for c in pedido.tool_calls]
        if set(chave)!={c["id"] for c in chamadas}:raise ValueError("Par de consultas divergente.")
        extra["pedido_48"]=pedido.model_copy(update={"response_metadata":{**pedido.response_metadata,"autorizadas_web_95":chave}})
    return Command(update={**extra,"guarda_28":guarda, "total_28":total, "destino_28":""},
                   goto=destino if autorizar else "entregar")


def concluir_sem_pesquisa_28(state, guarda):
    a = auditoria_do_turno_21(state)
    motivo = guarda.get("bloqueio",guarda["entrada"])["motivo"]
    texto = "" if guarda.get("esclarecimento_35") else gov.MOTIVOS[motivo]
    item = guarda["revisao"]
    if item:
        a["intervencoes_25"] = [item]
        if motivo in gov.SENSIVEIS:
            if item["decisao"]["acao"] == "aprovar":
                texto += " " + item["efeito"]
            texto += " Nenhum serviço externo foi acionado pelo assistente."
        else:
            texto = item["efeito"]
        a["eventos"].append(sup21.evento("revisao_28","entregar","decisao",**item))
    situacao = "parcial" if item and item["decisao"]["acao"]=="aprovar" else "retida"
    rota=guarda.get("router_35",{})
    if rota and rota["status"]!="autorizado":
        from v140.routing_35 import AVISOS
        texto=AVISOS[rota["motivo"]]
        if globals().get("BLOCO_ORIGEM") in (38,40) and rota["motivo"]=="referencia":
            from v140.estabilidade_130 import esclarecer
            texto=esclarecer(state["messages"],texto)
        if globals().get("BLOCO_ORIGEM")==40 and guarda["entrada"]["acao"]=="permitir":
            from v140.revisao_triagem import esclarecer as esclarecer_consulta
            texto=esclarecer_consulta(guarda.get("entrada_sanitizada",""),rota["motivo"],texto)
        if guarda.get("registro_ambiguo_117") and rota["motivo"]=="ambiguidade":
            texto="Quais dados deseja retificar? Por exemplo, o cadastro do RPPS no CADPREV, dados pessoais ou um demonstrativo? Posso orientar sobre o procedimento. Não altero nem excluo registros."
        if guarda.get("complemento_nao_resolvido_116") and rota["motivo"]=="ente":
            texto="Recebi o município e a UF, mas não consegui associá-los a uma consulta única. Qual informação deseja verificar para esse ente?"
        if rota["status"]=="esclarecer":
            situacao="parcial"
    obj = RespostaPrevidenciaria(regime="A esclarecer", assunto="Fontes e limites de aplicação",
        resposta=texto, fontes=[], limitacoes=["Atendimento informativo por IA. Sem decisão administrativa."])
    a.update(status=situacao, inicial=obj.model_dump(), final=obj.model_dump(), alterada=False)
    a["triagem"] = TriagemPrevidenciaria(regime=obj.regime, assunto=obj.assunto, ente=None,
        tipo_consulta="conceitual", requer_equipe_cadastral=False, requer_equipe_normativa=False,
        requer_esclarecimento=False,resumo="Limite de atuação do assistente").model_dump()
    a["origem_triagem"] = "política do atendimento"
    if rota and rota["status"]!="autorizado":
        a["origem_triagem"]="Agent Router · Bloco 35"
        a["triagem"].update(requer_esclarecimento=rota["status"]=="esclarecer",resumo=texto)
    a["eventos"] += [sup21.evento("controle_28","conferir_resposta","proposta",motivo=motivo),
        sup21.evento("conferir_resposta","entregar","verificacao",motivos=[motivo]),
        sup21.evento("entregar","usuario","entrega",status=situacao,fontes=[],alterada=False)]
    return {"auditoria_21":a, "messages":[AIMessage(content=obj.model_dump_json())],
            "tarefa_22":{}, "pedido_revisao_25":{}, "correcao_21":{}, "candidata_21":None}

def entregar_com_controle_28(state, config: RunnableConfig):
    guarda = deepcopy(state["guarda_28"])
    if guarda["pedido"]!=turno(state["messages"])[0].id:
        raise ValueError("O controle não pertence ao turno em curso.")
    interrompido = guarda["entrada"]["acao"]!="permitir" or "bloqueio" in guarda or guarda.get("esclarecimento_35",False)
    if interrompido:
        dados = concluir_sem_pesquisa_28(state,guarda)
        if globals().get("router_35"):dados["auditoria_21"]["bloco_35"]=True
        parecer = gov.Parecer.model_validate(guarda.get("bloqueio",guarda["entrada"]))
    else:
        dados = entregar_25(state)
        from v140.apresentacao import identificar, priorizar_csv
        registro = dados["auditoria_21"]
        obj = RespostaPrevidenciaria.model_validate(registro["final"])
        leituras = [m for m in turno(state["messages"]) if isinstance(m,ToolMessage)]
        nomes = identificar(leituras, obj.resposta)
        if not nomes and re.fullmatch(r"(?:\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})",obj.resposta.strip()):
            # Uma resposta curta pode reutilizar o cadastro já conferido na mesma conversa.
            nomes = identificar([m for m in state["messages"] if isinstance(m,ToolMessage)],obj.resposta)
        novo = priorizar_csv(obj)
        if guarda.get("router_35") and not re.search("transcrev|integral|íntegra|integra|literal|todos os artigos|cada artigo|cada dispositivo|todas as fontes de custeio",guarda.get("entrada_sanitizada",""),re.I):
            from v140.qualidade_117 import sintetizar
            novo = sintetizar(novo,leituras)
        if len(nomes)==1 and re.fullmatch(r"(?:\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})",obj.resposta.strip()):
            novo = obj.model_copy(update={"resposta":f"{nomes[0]} · CNPJ {obj.resposta.strip()}"})
        if globals().get("BLOCO_ORIGEM") in (37,38,40) and registro["status"]!="retida":
            from v140.ajustes_125 import organizar
            novo=organizar(novo,(guarda.get("ancora_37") or {}).get("exigencias"),state.get("revisao_fidelidade_37",""))
        if novo!=obj:
            registro.update(final=novo.model_dump(),alterada=True)
            registro["eventos"][-1]["data_payload"].update(alterada=True)
            dados["messages"][-1] = dados["messages"][-1].model_copy(update={"content":novo.model_dump_json()})
        final = registro["final"]
        apoio, ids = sup21.suporte(state["messages"], final["fontes"])
        # A recuperação ocorre dentro do controle de saída e não abre uma nova delegação.
        from v140.evidencia import avaliar_entrega
        politica=gov.Politica.model_validate(guarda["politica"])
        parecer, revista, linhas, recuperacao = avaliar_entrega(
            final, leituras, ids, apoio, historico_publico_28(state), registro["pergunta"],
            lambda regra,material: avaliar_28(politica,"saída",regra,material,config),
            suspensao_28.is_set, elegivel=registro["status"]!="retida" and not registro.get("erros"))
        guarda["comparacoes"].extend(linhas)
        guarda["recuperacao_95"]=recuperacao
        guarda["origens_95"]=registro.get("origens_95",[])
        if revista!=final and parecer.acao=="permitir":
            revista_obj=RespostaPrevidenciaria.model_validate(revista)
            registro.update(final=revista_obj.model_dump(),alterada=True)
            registro["eventos"][-1]["data_payload"].update(alterada=True)
            dados["messages"][-1]=dados["messages"][-1].model_copy(update={"content":revista_obj.model_dump_json()})
        guarda["leituras_de_apoio"]=len(ids)
    a = dados["auditoria_21"]
    if not interrompido and parecer.acao!="permitir":
        obj = RespostaPrevidenciaria(regime="A esclarecer", assunto="Fontes e limites de aplicação",
            resposta=gov.MOTIVOS[parecer.motivo], fontes=[],
            limitacoes=["A proposta requer revisão humana antes de qualquer uso."])
        a.update(status="retida", final=obj.model_dump(), alterada=True)
        dados["messages"] = [AIMessage(content=obj.model_dump_json())]
        a["eventos"][-1]["data_payload"].update(status="retida", fontes=[],alterada=True)
    leituras = [m for m in turno(state["messages"]) if isinstance(m,ToolMessage)]
    from v140.trilha_29 import resumir_leituras
    if globals().get("BLOCO_ORIGEM") in (38,40) and not interrompido and parecer.acao=="permitir":
        from v140.conciliacao_131 import reter_incoerencia
        reter_incoerencia(a,guarda,dados)
    guarda["evidencias_95"]=resumir_leituras(turno(state["messages"]),a["final"]["fontes"])
    from v140.provas_33 import prova_da_fonte
    for m,evid in zip(leituras,guarda["evidencias_95"]):
        if m.id!=evid.get("leitura") and m.tool_call_id!=evid.get("leitura"):continue
        if m.name=="consulta_vetorial" and isinstance(m.artifact,dict) and isinstance(m.artifact.get("fontes"),dict):
            trecho_publico=prova_da_fonte(m,a["final"])
            if trecho_publico:
                evid["extrato_110"]=trecho_publico
                evid["fontes_na_entrega"]=[i for i,f in enumerate(a["final"]["fontes"],1) if any(
                    f in (k,k+" — "+v) for k,v in m.artifact["fontes"].items() if isinstance(v,str))]
    guarda["apoio_95"]=list(ids) if not interrompido else []
    ctx=guarda.pop("contexto_116",{})
    if ctx:
        guarda["continuidade_116"]={k:ctx[k] for k in ("tema","origem","turno_origem","multiplo") if ctx.get(k)}
    guarda.pop("recortes_35",None)  # Filtros transitórios. O recibo retém apenas os pares.
    if globals().get("BLOCO_ORIGEM") in (37,38,40):
        from v140.ajustes_125 import registro_hora,diagnosticar
        if not guarda.get("instante_37"):guarda["instante_37"]=registro_hora()
        guarda["servicos_37"]=diagnosticar(leituras)
    guarda["politica_versao_95"]="v140"
    guarda["operador_declarado_95"]=getattr(suspensao_28,"operador",guarda["politica"]["responsavel"])
    ferramentas = [m.name for m in leituras]
    guarda["isoladas"] = [m.name for m in leituras if isinstance(m.artifact,dict) and m.artifact.get("retida_28")]
    guarda.update(saida=parecer.model_dump(), total=state["total_28"],
        leituras=ferramentas, sem_fonte=bool(ferramentas and not a["final"]["fontes"]))
    if interrompido:
        a.pop("aguarda", None)
    # Só usar os entes cujo cadastro pertence ao turno atual. Nada de herdar o último cartão.
    a["entes_cartao_95"] = [] if interrompido or a["status"]=="retida" else nomes
    from v140.contexto import avaliar_intencao
    esperado=guarda.get("escopo_95",{}).get("entes",[])
    for item in turno(state["messages"]):
        if isinstance(item,AIMessage) and item.response_metadata.get("dirigida_95") in ("regime_atual","historico"):
            esperado=[{"municipio":c["args"]["ente"]} for c in item.tool_calls if c["args"].get("ente")]
        if isinstance(item,AIMessage) and item.response_metadata.get("pares_web_95"):
            guarda["web_paralela_95"]=len(item.tool_calls)
            esperado=[{"municipio":c["args"]["ente"].split("/")[0]} for c in item.tool_calls]
    from v140.contexto import inferir_tema
    pedidos=[m.text for m in state["messages"] if isinstance(m,HumanMessage)]
    tema_antes=inferir_tema(pedidos[-2]) if len(pedidos)>1 else ""
    guarda["atendimento_95"]=avaliar_intencao(guarda["entrada_sanitizada"],a["final"],a["status"],esperado,tema_antes)
    if guarda.get("router_35"):
        from v140.qualidade_117 import complementar
        guarda["atendimento_95"]=complementar(guarda,a["final"],a["status"],[] if interrompido else leituras,{} if interrompido else ctx)
    if guarda.get("router_35") and not interrompido:
        from v140.contexto_35 import verificar_objeto
        sinal=verificar_objeto(ctx,guarda["atendimento_95"],a["final"],leituras)
        if globals().get("BLOCO_ORIGEM") in (38,40):
            from v140.estabilidade_130 import alerta
            sinal=sinal or alerta(a["final"],leituras,guarda)
        if sinal:
            guarda["atendimento_95"].update(estado="rever",motivo=sinal)
        if a["status"] in ("aprovada","datada") and guarda["atendimento_95"]["estado"] in ("rever","esclarecimento"):
            nota=guarda["atendimento_95"]["motivo"]
            a["pendencias"]=sup21.unicos([*a.get("pendencias",[]),nota])
            a.update(status="parcial",alterada=True)
            a["final"]["limitacoes"]=sup21.unicos([*a["final"]["limitacoes"],nota])
            a["eventos"][-1]["data_payload"].update(status="parcial",alterada=True)
            dados["messages"][-1]=dados["messages"][-1].model_copy(update={"content":RespostaPrevidenciaria.model_validate(a["final"]).model_dump_json()})
    a["governanca_28"] = guarda
    a["eventos"].insert(-1,sup21.evento("monitor_28","entregar","politica",
        responsavel=guarda["politica"]["responsavel"], motivo=parecer.motivo,
        acao=parecer.acao, delegacoes=guarda["total"]-guarda["anteriores"]))
    dados["guarda_28"] = guarda
    validar_entrega_24(a,dados["messages"][-1])
    return dados
