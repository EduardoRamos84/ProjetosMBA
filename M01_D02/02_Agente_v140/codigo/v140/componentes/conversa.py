"""Componentes da v140 · conversa. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

def solicitar_revisao_19(pausa):
    composicao = any(isinstance(c, dict) and "parcela" in c for c in pausa.get("conflitos", []))
    print("\nDivergência nos dados declarados." if composicao else "\nO árbitro solicita revisão humana.")
    print("\n".join(linhas_do_arbitro_19(pausa.get("criterios", []))))
    print(json.dumps(pausa, ensure_ascii=False, indent=2))
    if composicao:
        print("Aprovar libera só os planos conferidos. Editar registra a justificativa na auditoria. Rejeitar retém a conclusão.")
    else:
        print("Aprovar aceita a proposta do árbitro. Rejeitar retém o ponto em disputa.")
    while True:
        acao = input("aprovar, rejeitar, editar ou pausar: ").strip().lower()
        if acao == "pausar":
            return None
        if acao in {"aprovar", "rejeitar"}:
            return {"acao": acao}
        if acao == "editar":
            texto = input("Conclusão revisada e fonte: ").strip()
            if texto:
                return {"acao": acao, "texto": texto}


from html import escape
from pathlib import Path
from uuid import uuid4
from IPython import get_ipython
from time import perf_counter


class CallbacksDoTurno19(RegistroCallbacks):
    """Usa a medição do projeto e mostra o progresso sem imprimir o conteúdo bruto de ferramentas."""

    def __init__(self, arquivo, console, detalhar):
        super().__init__(arquivo)
        self.console = console
        self.detalhar = detalhar
        self.inicio = perf_counter()
        self.leituras_exibidas = set()
        self.equipes_95 = []

    def observar_equipe_95(self, nome, meta):
        if nome == (meta or {}).get("langgraph_node") and nome in ("equipe_cadastral", "equipe_normativa", "enviar_a2a"):
            if nome not in self.equipes_95:
                self.equipes_95.append(nome)

    def mostrar(self, texto):
        decorrido = perf_counter() - self.inicio
        print(f"  +{decorrido:6.1f} s · {texto}", file=self.console, flush=True)

    def on_custom_event(self, name, data, **kwargs):
        if name == "pesquisa_69" and self.detalhar:
            self.mostrar(data["mensagem"])

    def on_chain_start(self, serialized, inputs, *, name=None, metadata=None, **kwargs):
        self.observar_equipe_95(name, metadata)
        no = (metadata or {}).get("langgraph_node")
        if no == name == "equipe_normativa" and isinstance(inputs, dict):
            pedido = inputs.get("pedido_48")
            meta = getattr(pedido, "response_metadata", {})
            ctx = meta.get("pesquisa_municipal_42")
            chamada = pedido.tool_calls[0].get("id") if ctx and pedido.tool_calls else None
            if ctx and meta.get("etapa_dirigida_19") and chamada not in self.leituras_exibidas:
                self.leituras_exibidas.add(chamada)
                tema = ctx["tarefas"][ctx["i"]][0]
                self.mostrar(f"{tema} · leitura {ctx['etapa']}/3 · {pedido.tool_calls[0]['name']}")
        if no == name and no in {"descobrir_capacidade", "enviar_a2a", "receber_a2a", "complementar_tarefa", "reter_falha"}:
            t = inputs.get("tarefa_22") or {} if isinstance(inputs, dict) else {}
            self.mostrar(f"A2A · {no} · {t.get('status', '')} {t.get('task_id', '')}")
        if no == name and no in {"cooperar", "detectar_conflito", "arbitro", "revisao_humana", "sintetizar", "conferir_resposta", "revisao_humana_21", "entregar"}:
            self.mostrar("Etapa · " + no)

    def _registrar(self, evento, nome, run_id, detalhe=""):
        super()._registrar(evento, nome, run_id, detalhe)
        if self.detalhar or evento.startswith("on_tool_") or evento.endswith("_error"):
            medida = self.modelos.get(run_id)
            numero = f" · chamada {medida.numero}" if medida and evento.endswith("_start") else ""
            texto = detalhe.split(" | tool_call_id=")[0]
            rotulo = f"{PROVEDOR_LLM} · {MODELO_LLM}" if medida else nome
            self.mostrar(f"[callback] {evento} · {rotulo}{numero}{texto}")


def tempos_de_ferramentas_19(registro):
    duracoes = {}
    for nome, tempo in re.findall(r"on_tool_(?:end|error) \| ([^|]+) \|.*?duração=([0-9.]+) s", registro):
        duracoes.setdefault(nome.strip(), []).append(float(tempo))
    for nome, valores in duracoes.items():
        total = f"{sum(valores):.3f}".replace(".", ",")
        unidade = "execução" if len(valores) == 1 else "execuções"
        print(f"  • {nome} · {len(valores)} {unidade} · {total} s acumulados")


def diagnosticar_conversa_19(nome, versao):
    """Consulta as métricas já salvas pelo Bloco 19, em modo de leitura."""
    import sqlite3
    from contextlib import closing

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,60}", nome):
        raise ValueError("Nome de conversa inválido.")
    thread = "cooperacao_" + nome
    if versao not in {"v54", "v55", "v56", "v57", "v58", "v59", "v60"}:
        raise ValueError("Selecione v54, v55, v56, v57, v58, v59 ou v60.")
    raiz = pasta_conversas.parent if PROVEDOR_LLM == "openai" else pasta_conversas.parent.parent
    pasta = raiz / versao if PROVEDOR_LLM == "openai" else raiz / versao / PROVEDOR_LLM
    fonte = pasta / (thread + ".sqlite")
    if not fonte.is_file():
        print(f"Conversa da {versao} indisponível para este nome.")
        return
    with closing(sqlite3.connect(fonte.resolve().as_uri() + "?mode=ro", uri=True)) as banco:
        linhas = banco.execute("SELECT turno, texto FROM metricas_react WHERE thread=? ORDER BY turno", (thread,))
        for numero, texto in linhas:
            print(f"\nTurno {numero} · {versao} · {nome}")
            mostrar_metricas(texto, detalhar=True, recuperado=True)
            tempos_de_ferramentas_19(texto)


def texto_com_links_19(texto):
    """Escapa o conteúdo recuperado antes de transformar URLs públicas em links."""
    partes = []
    inicio = 0
    for m in re.finditer(r"""https?://[^\s<>"'\[\]]+""", texto, re.I):
        url = m[0].rstrip(".,;")
        partes.append(escape(texto[inicio:m.start()]))
        seguro = escape(url, quote=True)
        partes.append(f'<a href="{seguro}" target="_blank" rel="noopener noreferrer" '
                      f'style="color:#075985;text-decoration:underline">{seguro}</a>')
        inicio = m.start() + len(url)
    return "".join(partes) + escape(texto[inicio:])


def cartao_resposta_19(resposta, detalhar, contexto=None):
    """A apresentação usa apenas os campos já validados da resposta."""
    texto = omitir_cpf(resposta.resposta).strip()
    from v140.recorte import exibir_titulares
    texto=exibir_titulares(texto)
    regime = omitir_cpf(resposta.regime)
    assunto = omitir_cpf(resposta.assunto)
    fontes = list(dict.fromkeys(omitir_cpf(f) for f in resposta.fontes))
    limites = list(dict.fromkeys(omitir_cpf(l) for l in resposta.limitacoes))
    from v140.apresentacao import limitar_detalhes_110
    limites=limitar_detalhes_110(limites,detalhar)
    titulo, destaque, corpo, explicacao = "", "", texto, ""
    regimes = {"RPPS": "Regime Próprio de Previdência Social",
               "RGPS": "Regime Geral de Previdência Social",
               "RPC": "Regime de Previdência Complementar"}
    if re.fullmatch(r"(?:\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\d{14})", texto):
        titulo, destaque, corpo = "CNPJ do ente consultado", texto, ""
    elif texto.startswith("O regime de ") and "\n" in texto:
        destaque, _, corpo = texto.partition("\n")
    elif texto in regimes:
        titulo, destaque, corpo = "Regime previdenciário identificado", texto, ""
        explicacao = regimes[texto]
    elif len(texto) <= 90 and "\n" not in texto and "http" not in texto:
        destaque, corpo = texto, ""
    elif re.fullmatch(r"[^·\n]{2,85} · (?:Prefeitura de |indicador Prefeito de ).+", texto):
        titulo = "Nome informado pela fonte"
        destaque, _, corpo = texto.partition(" · ")

    estilo = ('font:15px/1.55 system-ui,sans-serif;color:#123d32;background:#effbf4;'
              'border:1px solid #a7d7bd;border-left:5px solid #197452;border-radius:14px;'
              'padding:18px 22px;margin:16px 0 14px;max-width:980px;overflow-wrap:anywhere')
    html = [f'<section aria-label="Resposta final do agente" style="{estilo}">',
            '<div style="font-size:12px;letter-spacing:1.5px;font-weight:750;color:#176347">'
            'RESPOSTA FINAL DO AGENTE</div>']
    from v140.apresentacao import etiquetas
    for chave,valor in etiquetas(contexto):
        html.append(f'<div style="margin-top:6px"><strong>{escape(chave)}</strong> · {escape(valor)}</div>')
    if titulo:
        html.append(f'<div style="margin-top:14px;font-weight:550">{escape(titulo)}</div>')
    if destaque:
        tamanho = "clamp(21px,4vw,31px)" if len(destaque) <= 32 else "21px"
        html.append(f'<div style="font-size:{tamanho};font-weight:750;line-height:1.25;'
                    f'margin:5px 0;font-variant-numeric:tabular-nums">{escape(destaque)}</div>')
    if explicacao:
        html.append(f'<div style="font-size:16px">{escape(explicacao)}</div>')
    if corpo:
        html.append('<div style="margin:12px 0 4px;white-space:pre-wrap;font-size:16px">'
                    + texto_com_links_19(corpo) + '</div>')
    meta = [f"<b>Assunto</b> · {escape(assunto)}"]
    if destaque != regime:
        meta.insert(0, f"<b>Regime</b> · {escape(regime)}")
    html.append('<div style="margin:16px 0 5px;border-top:1px solid #bddfcd;padding-top:10px;'
                'font-size:13px;color:#34584c">' + ' &nbsp; | &nbsp; '.join(meta) + '</div>')
    if limites:
        html.append('<div style="background:#fff8e7;color:#694509;border-radius:8px;'
                    'padding:10px 14px;margin:12px 0"><b>Limitações</b><ul style="margin:4px 0">')
        html.extend("<li>" + texto_com_links_19(l) + "</li>" for l in limites)
        html.append("</ul></div>")
    abrir = '<details style="margin-top:10px"><summary style="cursor:pointer;font-weight:600">'
    if fontes:
        html.append(abrir + f"Fontes consultadas ({len(fontes)})</summary><ul>")
        html.extend("<li>" + texto_com_links_19(f) + "</li>" for f in fontes)
        html.append("</ul></details>")
    if detalhar:
        dados = omitir_cpf(resposta.model_dump_json(indent=2))
        html.append(abrir + "JSON completo da resposta</summary>"
                    '<pre style="white-space:pre-wrap;overflow-wrap:anywhere;background:#fff;'
                    'color:#183d31;padding:12px;border-radius:8px">' + escape(dados) + "</pre></details>")
    html.append("</section>")
    return "".join(html)


def mostrar_saida_19(estado, detalhar):
    from IPython.display import display

    mensagem = estado["messages"][-1]
    if not isinstance(mensagem, AIMessage) or mensagem.tool_calls:
        raise RuntimeError("O atendimento ainda aguarda uma resposta final.")
    resposta = RespostaPrevidenciaria.model_validate_json(mensagem.text)
    resultado = estado.get("resultado_19", {})
    if mensagem.response_metadata.get("protocolo_19") == resultado.get("task_id") and resultado.get("task_id"):
        print("\n" + cabecalho_cooperacao_19(resultado))

    # O Colab exibe a versão visual. O log TXT recebe o texto completo no mesmo evento.
    from v140.apresentacao import etiquetas
    contexto = estado.get("auditoria_21") if globals().get("BLOCO_ATIVO_95") in (28,29,30,31) else None
    linhas = ["\nResposta final do agente", *[f"{k} · {t}" for k,t in etiquetas(contexto)], f"Regime · {resposta.regime}   |   Assunto · {resposta.assunto}",
              "", resposta.resposta]
    for rotulo, itens in (("Fontes", resposta.fontes), ("Limitações", resposta.limitacoes)):
        if itens:
            linhas.append("\n" + rotulo)
            linhas.extend("  • " + item for item in dict.fromkeys(itens))
    if detalhar:
        linhas.append("\nJSON completo da resposta\n" + resposta.model_dump_json(indent=2))
    texto = omitir_cpf("\n".join(linhas))
    # Somente a 26F com painel recebe o cartão e o texto em canais separados.
    if hasattr(sys.stdout, "cartao_26"):
        sys.stdout.cartao_26(cartao_resposta_19(resposta, detalhar, contexto), texto)
    elif get_ipython() is None:
        print(texto)
    else:
        display({"text/html": cartao_resposta_19(resposta, detalhar, contexto), "text/plain": texto}, raw=True)


def executar_turno_19(agente, conexao, thread, numero, pergunta, entrada, detalhar=True):
    inicio_21 = perf_counter()
    if thread.startswith(("cooperacao_22F_", "cooperacao_24H_", "cooperacao_25G_", "cooperacao_26F_", "cooperacao_28F_", "cooperacao_29F_", "cooperacao_30F_", "cooperacao_31I_")):
        # O painel e a consulta aos Secrets usam o mesmo canal de entrada do Colab.
        from contextlib import nullcontext
        with getattr(sys.stdout, "canal_26", nullcontext()):
            credenciais_modelo_70()
            recarregar_credenciais_70()
    retomada = "" if isinstance(entrada, dict) else " · retomada"
    print("\n" + "─" * 72)
    print(f"Turno {numero}{retomada} · {PROVEDOR_LLM} · {MODELO_FINAL_18}\nPergunta · {omitir_cpf(pergunta)}\n")
    log = StringIO()
    fluxo_24 = thread.startswith(("cooperacao_24H_", "cooperacao_25G_", "cooperacao_26F_", "cooperacao_28F_", "cooperacao_29F_", "cooperacao_30F_", "cooperacao_31I_"))
    callback = (extensoes_95["Callbacks24"](log, sys.stdout, detalhar, numero) if fluxo_24
                else CallbacksDoTurno19(log, sys.stdout, detalhar))
    cfg = {"configurable": {"thread_id": thread}, "recursion_limit": 200 if thread.startswith(("cooperacao_22F_", "cooperacao_24H_", "cooperacao_25G_", "cooperacao_26F_", "cooperacao_28F_", "cooperacao_29F_", "cooperacao_30F_", "cooperacao_31I_")) else 80, "callbacks": [callback]}
    from v140.observacao_32 import configuracao as configurar_trace_32
    cfg = configurar_trace_32(cfg)
    console = StringIO()
    situacao = "interrompido"
    try:
        # A 26F recebe texto durante a execução. Não redirecionar a saída global do teclado.
        from contextlib import nullcontext
        captura = nullcontext() if thread.startswith(("cooperacao_26F_", "cooperacao_28F_", "cooperacao_29F_", "cooperacao_30F_", "cooperacao_31I_")) else redirect_stdout(console)
        with captura, callback.medir_pergunta(f"{PROVEDOR_LLM} · {MODELO_FINAL_18}"):
            if fluxo_24:
                saida = extensoes_95["acompanhar_24"](agente, entrada, cfg, callback)
            else:
                saida = agente.invoke(entrada, config=cfg)
        if saida.get("__interrupt__"):
            situacao = "aguarda revisão"
            pausa = saida["__interrupt__"][0].value
            if saida.get("auditoria_21") and pausa.get("tipo")!="escopo_regime_95":
                extensoes_95["sup21"].pausar(conexao, thread, numero, perf_counter()-inicio_21)
            if pausa.get("tipo") == "escopo_regime_95":
                situacao = "aguarda complemento"
            elif pausa.get("tipo") == "complemento_a2a":
                situacao = "aguarda complemento"
                if not fluxo_24 or detalhar:
                    print("A2A · input-required ·", pausa["task_id"], "· falta identificar o ente.")
            else:
                print("\n" + "\n".join(linhas_do_arbitro_19(pausa.get("criterios", []))))
                print("\nRevisão humana pendente. A conversa será retomada no mesmo turno.")
        else:
            if detalhar:
                if callback.equipes_95:
                    print("Equipes e canais observados ·", " · ".join(callback.equipes_95))
                percurso = percurso_do_turno_61(saida.get("messages",[]))
                if percurso:
                    print("\nFontes consultadas neste turno")
                    for local, etapas in percurso.items():
                        print(f"  {local} · " + " → ".join(etapas))
            registro_21 = saida.get("auditoria_21")
            if registro_21:
                extensoes_95["sup21"].registrar(conexao, thread, numero, registro_21, perf_counter()-inicio_21, omitir_cpf)
            if registro_21 and (not fluxo_24 or detalhar):
                print(f"\nConferência · {registro_21['status']} · revisões pelas equipes {registro_21['revisoes']}")
                for conta in registro_21["contas"]:
                    print(extensoes_95["sup21"].descrever_conta(conta))
                    print("Origem do cálculo ·", conta["origem"] or "não identificada")
            exibir_detalhes = not fluxo_24 or detalhar
            tarefas_exibidas = (registro_21 or {}).get("tarefas_a2a", []) if exibir_detalhes else []
            if registro_21 and exibir_detalhes:
                print("Mensagens na trilha ·", len(registro_21.get("eventos", [])))
                if thread.startswith(("cooperacao_22F_", "cooperacao_24H_", "cooperacao_25G_", "cooperacao_26F_", "cooperacao_28F_", "cooperacao_29F_", "cooperacao_30F_", "cooperacao_31I_")) and not tarefas_exibidas:
                    print("A2A · sem delegação normativa neste turno")
            for tarefa in tarefas_exibidas:
                print("Delegação A2A ·", tarefa["sender"], "→", tarefa["recipient"], "·", tarefa["skill_id"])
                print("A2A ·", tarefa["task_id"], "·", " → ".join(h["to_state"] for h in tarefa["history"]))
            if registro_21 and registro_21.get("intervencoes_25"):
                for item in registro_21["intervencoes_25"]:
                    print("[RESUME] · mesmo turno ·", item["decisao"]["acao"], "·", item["efeito"])
            if registro_21 and registro_21.get("governanca_28"):
                guarda = registro_21["governanca_28"]
                if detalhar:
                    from v140.monitor_28 import resumo_tecnico
                    resumo_tecnico(guarda)
                elif guarda["mascarado"]:
                    print("Privacidade · dados identificados e ocultados automaticamente.")
            mostrar_saida_19(saida if exibir_detalhes else {**saida, "resultado_19": {}}, detalhar)
            situacao = "concluído"
        return saida
    finally:
        # O callback imprime o resumo também no console. Preserve uma única cópia.
        medidas = log.getvalue().strip()
        tecnico = console.getvalue().strip()
        if medidas:
            tecnico = tecnico.removesuffix(medidas.splitlines()[-1]).strip()
        if tecnico and not fluxo_24:
            print("\nDiagnóstico do turno\n" + omitir_cpf(tecnico))
        if situacao == "aguarda complemento":
            medidas = medidas.replace("até a resposta", "até o pedido de complemento")
        if situacao == "aguarda revisão":
            medidas = medidas.replace("até a resposta", "até a pausa para revisão")
        registro = omitir_cpf(f"Turno {numero}{retomada} · {situacao} · {ESCOLHA_LLM}\n{tecnico}\n{medidas}")
        with conexao:
            conexao.execute(
                "INSERT INTO metricas_react (thread, turno, texto) VALUES (?, ?, ?) "
                "ON CONFLICT(thread, turno) DO UPDATE SET texto=metricas_react.texto || char(10) || excluded.texto",
                (thread, numero, registro),
            )
        if fluxo_24:
            callback.salvar(conexao, thread, situacao)
        if not fluxo_24 or detalhar:
            print(f"\nMétricas do turno {numero}{retomada} · {situacao}")
            for linha in medidas.splitlines():
                if thread.startswith(("cooperacao_26F_", "cooperacao_28F_", "cooperacao_29F_", "cooperacao_30F_", "cooperacao_31I_")) and " no modelo | " in linha:
                    continue  # O callback já mostrou o resumo ao vivo.
                if linha.startswith("Tokens da pergunta") or " no modelo | " in linha or linha.startswith("[busca vetorial]"):
                    print(linha.replace(" no modelo | ", " acumulados no modelo | "))
            tempos_de_ferramentas_19(medidas)
        print("─" * 72 + "\n", flush=True)


def identificador_conversa_19(origem, nome):
    """O mesmo nome pode ser usado em dois blocos sem misturar o histórico."""
    if origem not in {"19F", "20G", "21F", "21G", "22F", "24H", "25G", "26F", "28F", "29F", "30F", "31I"}:
        raise ValueError("Célula de conversa desconhecida.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,60}", nome):
        raise ValueError("Use letras sem acentos, dígitos, hífen ou sublinhado.")
    return f"cooperacao_{origem}_{nome}"


def conversar_19(nome, *, origem, construtor, detalhar=True):
    thread = identificador_conversa_19(origem, nome)
    caminho = pasta_conversas / (thread + ".sqlite")
    print(f"{origem} · Conversa {nome} · usa API · digite sair para encerrar.")
    while True:
        with abrir_atendimento(caminho, construtor=construtor) as (agente, conexao):
            cfg = {"configurable": {"thread_id": thread}}
            estado = agente.get_state(cfg)
            perguntas = [m for m in estado.values.get("messages", []) if isinstance(m, HumanMessage)]
            numero = len(perguntas)
            if estado.next:
                if not perguntas:
                    raise RuntimeError("O checkpoint pendente não contém a pergunta.")
                pergunta = perguntas[-1].text
                print(f"\nTurno {numero} pendente · {omitir_cpf(pergunta)}")
                entrada = None
                if estado.interrupts:
                    pausa = estado.interrupts[0].value
                    if origem in {"22F","24H","25G"} and pausa.get("tipo") in {"complemento_a2a","escopo_regime_95","complemento_router_35"}:
                        revisao = extensoes_95["solicitar_ente_22"](pausa)
                    elif origem == "25G" and pausa.get("tipo") == "autorizacao_25":
                        print("[INTERRUPT] ·", thread, "· nó pendente ·", estado.next)
                        revisao = extensoes_95["pedir_25"](pausa)
                    else:
                        revisao = solicitar_revisao_19(pausa)
                    if revisao is None:
                        print(f"Atendimento pausado. Reabra a {origem} com o mesmo nome e provedor para retomar.")
                        return
                    entrada = Command(resume=revisao)
                else:
                    print("Execução pendente sem pedido de decisão · próximo nó ·", estado.next)
                    print("Ao retomar, o nó pendente pode repetir uma consulta.")
                    if input("Digite retomar ou sair · ").strip().lower() != "retomar":
                        return
            else:
                pergunta = input("Você: ").strip()
                if pergunta.lower() in {"sair", "/sair"}:
                    return
                if not pergunta:
                    continue
                numero += 1
                if origem in {"22F","24H","25G"}:
                    pergunta = omitir_cpf(pergunta)
                entrada = {"messages": [HumanMessage(content=pergunta, id=uuid4().hex)]}
            executar_turno_19(agente, conexao, thread, numero, pergunta, entrada, detalhar)


def percurso_do_turno_61(mensagens):
    """Mostra apenas as ferramentas com devolução no último turno, por ente."""
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
    inicio = next((i for i,m in reversed(list(enumerate(mensagens))) if isinstance(m,HumanMessage)),0)
    turno_atual = mensagens[inicio:]
    pedidos = {c["id"]:c for m in turno_atual if isinstance(m,AIMessage) for c in m.tool_calls}
    nomes = {"consulta_api_cadprev":"CADPREV", "consulta_csv_cadprev":"CSV do CADPREV",
             "consulta_vetorial":"FAISS", "consulta_texto":"PDF local", "consultar_fonte_oficial_web":"Web oficial",
             "identificar_municipio":"Identificação"}
    rotas = {}
    for m in turno_atual:
        if not isinstance(m,ToolMessage) or m.tool_call_id not in pedidos:
            continue
        c = pedidos[m.tool_call_id]
        args = c["args"]
        dados = m.artifact if isinstance(m.artifact,dict) else {}
        local = dados.get("ente")
        local = local if isinstance(local,dict) else {}
        nome = local.get("municipio") or args.get("ente_da_norma") or args.get("ente") or args.get("municipio") or "Consulta geral"
        uf = local.get("uf") or args.get("uf")
        if uf and "/" not in nome:
            nome += "/" + uf
        etapa = nomes.get(c["name"],c["name"])
        if c["name"] == "consulta_vetorial" and globals().get("BLOCO_ATIVO_95") in (30,31):
            from v140.auditoria_30 import rotulo_busca
            etapa = rotulo_busca(dados.get("backend_96") or {})
        if m.status=="error":
            etapa += " (falha)"
        elif c["name"] == "consulta_vetorial" and dados.get("embedding_evitado_64"):
            etapa = "Inventário FAISS (sem cobertura municipal, sem embedding)"
        elif dados.get("prazo_excedido_63"):
            etapa += " (prazo atingido)"
        elif dados.get("busca_parcial_63"):
            etapa += " (consulta incompleta)"
        elif c["name"]=="consulta_vetorial" and any(t in m.text.lower() for t in ("indisponível","consulta incompleta","busca vetorial suspensa")):
            etapa += " (consulta incompleta)"
        elif c["name"]=="consulta_texto" and "indisponível" in m.text.lower():
            etapa += " (indisponível)"
        elif c["name"]=="consulta_api_cadprev" and c["args"].get("tipo_consulta")=="governanca" and not dados.get("fontes"):
            etapa += " (sem confirmação)"
        elif m.response_metadata.get("vetorial_reutilizada"):
            etapa += " (já consultado neste turno)"
        elif c["name"] in ("consulta_texto","consulta_vetorial") and not (dados.get("fontes") or (isinstance(m.artifact,list) and m.artifact)):
            etapa += " (sem trecho)"
        elif c["name"]=="consultar_fonte_oficial_web" and not any(dados.get(k) for k in
                ("evidencias_documentais","evidencias","trechos_regime","fontes")):
            etapa += " (sem confirmação)"
        chave = next((n for n in rotas if n.casefold()==nome.casefold()),nome)
        rotas.setdefault(chave,[]).append(etapa)
    return rotas
