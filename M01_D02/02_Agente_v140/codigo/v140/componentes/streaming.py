"""Infraestrutura comum da v140. Definições visíveis nas células 24A a 24D e 24I."""

class TriagemPrevidenciaria(Contrato22):
    """Classifica o pedido. A resposta e a prova continuam a cargo das equipes."""
    regime: str = Field(description="Regime em discussão, ou A esclarecer. Não afirme filiação.")
    assunto: str = Field(description="Tema previdenciário, sem dados pessoais ou conclusões.")
    ente: str | None = Field(description="Nome do ente e UF quando conhecidos, ou null.")
    tipo_consulta: Literal["conceitual", "cadastral", "normativa", "comparativa"]
    requer_equipe_cadastral: bool
    requer_equipe_normativa: bool
    requer_esclarecimento: bool
    resumo: str = Field(description="Tarefa em uma frase, sem antecipar a resposta nem transcrever dados pessoais.")

class Estado24(Estado22):
    triagem: dict
    origem_triagem: str
    turno_triagem: str
    destino_triagem: str

def contrato_do_supervisor_24(esquema):
    from pydantic import create_model
    return create_model("DecisaoComTriagem24", __base__=esquema,
                        triagem=(TriagemPrevidenciaria, ...))

from threading import RLock
from hashlib import sha256

class Evento24(Contrato22):
    sequencia: int = Field(ge=1)
    turno: int = Field(ge=1)
    segundos: float = Field(ge=0, allow_inf_nan=False)
    agente: str
    etapa: str
    status: Literal["início", "progresso", "fim", "pausa", "erro"]
    mensagem: str = Field(min_length=1, max_length=180)
    tarefa_id: str | None = None
    estado_a2a: EstadoA2A | None = None
    tecnico: bool = False

class Entrega24(Contrato22):
    status: Literal["aprovada", "datada", "parcial", "retida"]
    resultado: RespostaPrevidenciaria

def validar_entrega_24(registro, mensagem):
    entrega = Entrega24(status=registro["status"], resultado=registro["final"])
    if mensagem.tool_calls or RespostaPrevidenciaria.model_validate_json(mensagem.text) != entrega.resultado:
        raise ValueError("A mensagem diverge do resultado conferido. Entrega suspensa.")
    return entrega

print("24A · TriagemPrevidenciaria · Evento24 · Entrega24 ·", ", ".join(RespostaPrevidenciaria.model_fields))

MODOS_24 = ("updates", "values", "debug")

def novo_painel_24():
    return {m: [] for m in MODOS_24}

def capturar_24(painel, modo, parte):
    """Guardar os nomes dos campos. Nunca gravar o estado bruto ou o conteúdo de debug."""
    if modo == "debug":
        if parte.get("type") in {"task", "task_result"}:
            painel[modo].append([parte.get("step"), parte["type"], (parte.get("payload") or {}).get("name")])
    elif modo == "values":
        painel[modo].append([k for k, v in parte.items() if v is not None and
                            (not isinstance(v, (dict, list, str, tuple)) or len(v) > 0)])
    elif modo == "updates":
        for no, dados in parte.items():
            mudanca = dados if isinstance(dados, dict) else {}
            linha = {"no": no, "campos": list(mudanca)}
            if mudanca.get("destino_triagem"):
                linha["destino"] = mudanca["destino_triagem"]
            if mudanca.get("triagem") and no in {"triagem_previdenciaria", "complementar_tarefa"}:
                triagem = TriagemPrevidenciaria.model_validate(mudanca["triagem"])
                linha["triagem"] = omitir_cpf(triagem.model_dump())
                linha["origem"] = mudanca.get("origem_triagem", "demonstração simulada")
            painel[modo].append(linha)

def mostrar_modos_24(painel):
    print("\n=== 1) stream_mode='updates' · campos alterados por nó ===")
    for item in painel["updates"]:
        if item["no"] == "__interrupt__":
            print("  [Pausa] Aguardando uma informação para continuar.")
            continue
        print(f"  [Nó concluído · {item['no']}] chaves atualizadas = {item['campos']}")
        if "triagem" in item:
            print("    Triagem validada ·", item["origem"])
            print(json.dumps(item["triagem"], ensure_ascii=False, indent=2))
    print("\n=== 2) stream_mode='values' · estado acumulado ===")
    for i, campos in enumerate(painel["values"]):
        print(f"  [Snapshot {i}] campos preenchidos = {campos}")
    print("\n=== 3) stream_mode='debug' · início e fim das tarefas ===")
    for passo, tipo, nome in painel["debug"]:
        print(f"  [Debug step={passo}] type={tipo:<12} | target={nome}")
    contagem = {modo:len(painel[modo]) for modo in MODOS_24}
    print("\nResumo · atualizações, estados e eventos de tarefa exibidos", contagem)
    return contagem

class Progresso24(CallbacksDoTurno19):
    def __init__(self, arquivo, console, detalhar, numero):
        super().__init__(arquivo, console, detalhar)
        self.numero = numero
        self.eventos = []
        self.painel = novo_painel_24()
        self.trava = RLock()
        self.ultimo_aviso = perf_counter()
        self.em_andamento = {}
        self.intervalo_aviso = 8.0
        self.tarefa_id = self.estado_a2a = None

    def emitir(self, agente, etapa, status, mensagem, *, tecnico=False, tarefa=None):
        # O supervisor e o trabalhador A2A podem notificar o mesmo turno em paralelo.
        with self.trava:
            if tarefa:
                self.tarefa_id, self.estado_a2a = tarefa["task_id"], tarefa["status"]
            e = Evento24(sequencia=len(self.eventos)+1, turno=self.numero,
                         segundos=round(perf_counter()-self.inicio, 4), agente=agente,
                         etapa=etapa, status=status, mensagem=mensagem, tecnico=tecnico,
                         tarefa_id=self.tarefa_id, estado_a2a=self.estado_a2a)
            self.eventos.append(e)
            if self.detalhar and etapa in {"descobrir_capacidade","cooperar","conferir_resposta","equipe_cadastral"} and status == "início":
                titulo = {"descobrir_capacidade":"Descoberta e delegação A2A", "equipe_cadastral":"Equipe cadastral",
                          "cooperar":"Cooperação", "conferir_resposta":"Conferência"}[etapa]
                print(f"\n=== {titulo} ===", file=self.console, flush=True)
            if tecnico and not self.detalhar:
                return
            self.ultimo_aviso = perf_counter()
            prefixo = f"  +{e.segundos:5.1f} s · {agente}"
            if self.detalhar:
                prefixo += f" · {etapa} · {status}"
                if tarefa:
                    prefixo += f" · {e.tarefa_id} · {e.estado_a2a}"
            print(prefixo, "·", mensagem, file=self.console, flush=True)

    def salvar(self, db, thread, situacao):
        with self.trava, db:
            bruto = json.dumps([e.model_dump() for e in self.eventos], ensure_ascii=False)
            db.execute("CREATE TABLE IF NOT EXISTS eventos_24 (id INTEGER PRIMARY KEY, thread TEXT, "
                       "turno INTEGER, situacao TEXT, dados TEXT, digest TEXT)")
            cursor = db.execute("INSERT INTO eventos_24 (thread,turno,situacao,dados,digest) VALUES (?,?,?,?,?)",
                       (thread, self.numero, situacao, bruto, sha256(bruto.encode()).hexdigest()))
            dados = json.dumps(self.painel, ensure_ascii=False)
            db.execute("CREATE TABLE IF NOT EXISTS modos_24 (id INTEGER PRIMARY KEY, dados TEXT, digest TEXT)")
            db.execute("INSERT INTO modos_24 VALUES (?,?,?)",
                       (cursor.lastrowid, dados, sha256(dados.encode()).hexdigest()))

from threading import Event, Thread
from contextlib import closing

def fluxo_monitorado_24(agente, entrada, cfg, canal):
    """Um único stream. O relógio nunca consulta a rede nem modifica o grafo."""
    encerrar = Event()
    def avisar():
        while not encerrar.is_set():
            restante = canal.intervalo_aviso - (perf_counter() - canal.ultimo_aviso)
            if encerrar.wait(max(0.002, restante)):
                return
            with canal.trava:
                if encerrar.is_set() or perf_counter() - canal.ultimo_aviso < canal.intervalo_aviso:
                    continue
                ativas = list(canal.em_andamento.values())
                operacao = ativas[-1] if ativas else "processamento do atendimento"
                canal.emitir("Andamento", "espera", "progresso",
                             f"Ainda aguardando · {operacao}.")
    relogio = Thread(target=avisar, daemon=True, name="avisos-atendimento")
    relogio.start()
    try:
        yield from agente.stream(entrada, config=cfg, stream_mode=list(MODOS_24))
    finally:
        encerrar.set()
        relogio.join()

def acompanhar_24(agente, entrada, cfg, canal):
    ultimo, pausas, entregue = {}, (), False
    # Uma execução fornece as alterações e o estado necessário para a saída habitual.
    with closing(fluxo_monitorado_24(agente, entrada, cfg, canal)) as fluxo:
        for modo, parte in fluxo:
            capturar_24(canal.painel, modo, parte)
            if modo == "debug":
                continue
            if modo == "values":
                ultimo = parte
                continue
            for no, dados in parte.items():
                if no == "__interrupt__":
                    pausas = dados
                elif no == "entregar":
                    entregue = True
                elif isinstance(dados, dict):
                    canal.atualizar(no, dados)
    if pausas:
        tipo = pausas[0].value.get("tipo")
        avisos = {"complemento_router_35":"Informe o município e a UF para continuar este turno.", "complemento_a2a":"Preciso identificar o ente.",
                  "escopo_regime_95":"Escolha um dos entes ou ambos para consultar o regime."}
        canal.emitir("Supervisor", "interrupção", "pausa", avisos.get(tipo,"Aguardando revisão humana."))
        return {**ultimo, "__interrupt__": pausas}
    if not entregue:
        raise RuntimeError("Fluxo encerrado sem entrega ou pedido de complemento.")
    a = ultimo["auditoria_21"]
    validar_entrega_24(a, ultimo["messages"][-1])
    avisos = {"aprovada": "Resposta aprovada pelos controles do agente.",
              "datada": "Resposta completa na data-base indicada. Confira a referência do CSV.",
              "parcial": "Resposta parcial. Confira as limitações.",
              "retida": "Conclusão retida. Veja as pendências."}
    if a.get("fidelidade_37"):
        fiel=a["fidelidade_37"]
        for passo in fiel["trilha"]:
            canal.emitir(passo["agente"], "fidelidade", "fim", passo["acao"], tecnico=True)
        canal.emitir("Supervisor", "fidelidade", "fim",
                     "Fidelidade · "+fiel["status"]+" · chamadas "+str(fiel["chamadas"])+" · ver 37K.1B.",tecnico=True)
    canal.emitir("Supervisor", "entregar", "fim", avisos[a["status"]])
    return ultimo

print("24B · Acompanhamento por etapa preparado.")

FERRAMENTAS_24 = {
    "identificar_municipio": ("Cadastro", "Identificando o município."),
    "consulta_api_cadprev": ("Cadastro", "Consultando o CADPREV."),
    "consulta_csv_cadprev": ("Cadastro", "Lendo a base do CADPREV."),
    "consulta_vetorial": ("Normas", "Verificando o acervo vetorial."),
    "consulta_texto": ("Normas", "Consultando os PDFs disponíveis para o escopo da pergunta."),
    "consultar_fonte_oficial_web": ("Normas", "Consultando as fontes oficiais na web."),
}
ETAPAS_24 = {
    "supervisionar_atendimento": ("Supervisor", "Analisando a pergunta e os próximos passos."),
    "equipe_cadastral": ("Cadastro", "Verificando os dados do ente."),
    "descobrir_capacidade": ("Supervisor", "Localizando a equipe normativa."),
    "enviar_a2a": ("A2A", "Encaminhando o pedido à equipe normativa."),
    "cooperar": ("Supervisor", "Reunindo as análises das equipes."),
    "detectar_conflito": ("Conferência", "Comparando as evidências."),
    "arbitro": ("Árbitro", "Avaliando a divergência."),
    "conferir_resposta": ("Conferência", "Conferindo a resposta antes da entrega."),
    "reter_falha": ("Supervisor", "A pesquisa normativa não foi concluída."),
}

from contextvars import ContextVar

class Callbacks24(Progresso24):
    _regime_em_consulta = ContextVar("regime_consultado", default="")

    def __init__(self, arquivo, console, detalhar, numero):
        super().__init__(arquivo, console, detalhar, numero)
        self.executores_95 = {}

    def executor_95(self, meta):
        meta = meta or {}
        area = meta.get("executor_95")
        if area in ("cadastro", "normas"):
            return "Cadastro" if area == "cadastro" else "Normas"
        no = meta.get("langgraph_node")
        if no in {"equipe_cadastral","identificar_ente","ler_declaracao","consultar_titulares"}:
            return "Cadastro"
        if no in {"enviar_a2a","equipe_normativa","consultar_pdf","consultar_acervo","consultar_portal_oficial"}:
            return "Normas"
        return None
    def mostrar(self, texto):
        # O leitor usa o medidor ativo. Só a etapa e o relógio passam à tela e à auditoria.
        if not texto.startswith(("FAISS · ", "SUPABASE · ", "HIBRIDO · ")):
            return super().mostrar(texto)
        # A etapa final também pode conter o separador tipográfico.
        marco = re.search(r" · (\d+(?:\.\d+)?/\d+(?:\.\d+)? s) · (.+)$", texto)
        if not marco:
            return
        tempo, etapa = marco.groups()
        segundos = float(tempo.split("/")[0])
        with self.trava:
            anterior = getattr(self, "_aviso_faiss", -10)
            final = etapa.startswith(("prazo atingido", "leitura concluída", "sem cobertura", "consulta incompleta",
                                      "cobertura parcial", "sem comprovação"))
            if segundos < anterior:
                anterior = -10
            marco_primeira = etapa.startswith(("primeira parte examinada", "margem para a primeira"))
            if not final and not marco_primeira and (segundos < 4 or segundos - anterior < 4):
                return
            self._aviso_faiss = -10 if final else segundos
            if not final:
                etapa = "busca em andamento"
            self.emitir("Normas", "consulta_vetorial", "progresso", f"{texto.split()[0]} · {tempo} · {etapa}"[:175],
                        tecnico=final and segundos < 4 and "prazo" not in etapa)

    def on_tool_start(self, serialized, input_str, *, run_id, **kwargs):
        # Só a sigla pública do regime aparece. Não publicar parâmetros nem consultas brutas.
        dados = kwargs.get("inputs")
        busca = dados.get("assunto", "") if isinstance(dados, dict) else ""
        sigla = next((s for s in NOMES_REGIMES_95 if busca == expressao_conceitual_95([s])), "")
        executor = self.executor_95(kwargs.get("metadata"))
        if executor:
            with self.trava:
                self.executores_95[run_id] = executor
        marca = self._regime_em_consulta.set(sigla)
        try:
            super().on_tool_start(serialized, input_str, run_id=run_id, **kwargs)
        finally:
            self._regime_em_consulta.reset(marca)

    def on_chain_start(self, serialized, inputs, *, name=None, metadata=None, **kwargs):
        self.observar_equipe_95(name, metadata)
        if name != (metadata or {}).get("langgraph_node") or name not in ETAPAS_24:
            return
        agente, texto = ETAPAS_24[name]
        # O nó da equipe e o subgrafo de mesmo nome podem produzir dois inícios seguidos.
        if self.eventos and self.eventos[-1].etapa == name and self.eventos[-1].status == "início":
            return
        repetida = name in {"supervisionar_atendimento", "descobrir_capacidade", "equipe_cadastral", "enviar_a2a"} and any(
            e.etapa == name for e in self.eventos)
        self.emitir(agente, name, "início", texto, tecnico=repetida)

    def atualizar(self, no, dados):
        if no in {"autorizar_entrega", "cooperar"}:
            if no == "cooperar":
                revisao = (dados.get("resultado_19") or {}).get("revisao") or {}
                item = revisao.get("intervencao_25")
            else:
                itens = (dados.get("auditoria_21") or {}).get("intervencoes_25", [])
                item = itens[-1] if itens else None
            if item:
                self.emitir("Revisor", no, "fim", "[AUTHORIZE] Decisão registrada · " + item["decisao"]["acao"])
        if dados.get("triagem") and "origem_triagem" in dados:
            triagem = TriagemPrevidenciaria.model_validate(dados["triagem"])
            if self.detalhar:
                print("\n=== Triagem estruturada · Pydantic ===", file=self.console)
                print(json.dumps(omitir_cpf(triagem.model_dump()), ensure_ascii=False, indent=2), file=self.console)
                print("Origem ·", dados["origem_triagem"], file=self.console, flush=True)
            self.emitir("Supervisor", "triagem", "fim", "Classificação validada.", tecnico=True)
        if no == "triagem_previdenciaria" and self.detalhar:
            print("Próximo nó ·", next((r["destino"] for r in reversed(self.painel["updates"]) if "destino" in r), "ver histórico"), file=self.console)
        t = dados.get("tarefa_22")
        if not t:
            return
        if no == "descobrir_capacidade":
            self.emitir("A2A", no, "fim", "Equipe normativa identificada.", tecnico=True, tarefa=t)
            if self.detalhar:
                print(f"  {t['sender']} → {t['recipient']} · {t['skill_id']}", file=self.console, flush=True)
        elif no == "receber_a2a":
            self.emitir("A2A", no, "fim", "Retorno da equipe recebido.", tarefa=t,
                        tecnico=t["status"] in {"working", "input-required"})
        elif no == "complementar_tarefa":
            self.emitir("A2A", no, "progresso", "Ente identificado. Retomando a mesma tarefa.", tarefa=t)
        elif no == "supervisionar_atendimento" and t["status"] in {"completed", "failed"}:
            self.emitir("A2A", no, "fim", "Tarefa encerrada.", tecnico=True, tarefa=t)

    def _registrar(self, evento, nome, run_id, detalhe=""):
        # Mantém o cálculo de tokens e duração. A tela recebe apenas descrições conhecidas.
        RegistroCallbacks._registrar(self, evento, nome, run_id, detalhe)
        # Um único callback mede o turno. Nomes conhecidos impedem a exposição de argumentos.
        ferramenta = evento.startswith("on_tool_")
        rotulo = (nome if nome in FERRAMENTAS_24 else "ferramenta") if ferramenta else "modelo"
        with self.trava:
            if evento.endswith("_start"):
                self.em_andamento[run_id] = {
                    "consultar_fonte_oficial_web": "consulta à web oficial",
                    "consulta_vetorial": "busca no acervo vetorial",
                    "consulta_texto": "leitura de documentos",
                    "modelo": "resposta do modelo"
                }.get(rotulo, "consulta cadastral")
            elif evento.endswith(("_end", "_error")):
                self.em_andamento.pop(run_id, None)
            area = self.executores_95.get(run_id)
            if evento.endswith(("_end","_error")):
                self.executores_95.pop(run_id, None)
            if self.detalhar:
                equipe = " · " + area if area else ""
                print(f"[callback] {evento} · {rotulo}{equipe}", file=self.console, flush=True)
        if evento.startswith("on_tool_") and nome in FERRAMENTAS_24:
            agente, texto = FERRAMENTAS_24[nome]
            agente = area or agente
            if evento == "on_tool_start":
                regime = self._regime_em_consulta.get()
                if nome == WEB_OFICIAL and regime:
                    texto = f"Consultando as fontes oficiais na web sobre {regime}."
                self.emitir(agente, nome, "início", texto)
            elif evento == "on_tool_end":
                self.emitir(agente, nome, "fim", "Consulta encerrada.", tecnico=True)
            elif evento == "on_tool_error":
                self.emitir(agente, nome, "erro", "A ferramenta informou uma falha.")
        elif evento in {"on_chat_model_start", "on_llm_start", "on_llm_end", "on_llm_error"}:
            fase = "início" if evento.endswith("start") else "fim" if evento.endswith("end") else "erro"
            self.emitir("Modelo", evento, fase, "Processamento do modelo.", tecnico=True)

    def on_custom_event(self, name, data, **kwargs):
        if name != "pesquisa_69" or not isinstance(data, dict):
            return
        area = self.executor_95(kwargs.get("metadata")) or "Normas"
        if data.get("mensagem") == "Brave · HTTP 422 na busca oficial.":
            self.emitir(area, name, "erro", data["mensagem"])
            return
        trecho = re.match(r"PDF · \d+ de \d+ examinados|Web · (?:leitura \d+/\d+|busca \d+)",
                          str(data.get("mensagem", "")))
        if trecho:
            self.emitir(area, name, "progresso", trecho.group())

print("24C · Acompanhamento das equipes e das seis ferramentas preparado.")

def enriquecer_triagem_95(triagem, mensagens, pedido):
    """Ler o escopo resolvido da rota. Não transportar um ente para uma questão geral."""
    atual = turno(mensagens)
    antes = mensagens[:-len(atual)]
    texto = normalizar_nome(atual[0].text)
    meta = getattr(pedido, "response_metadata", {}) or {}
    chamadas = getattr(pedido, "tool_calls", []) or []
    argumentos = [c["args"] for c in chamadas]
    tipos = {a.get("tipo_consulta") for a in argumentos}
    dados = triagem.model_dump()
    escopo = meta.get("pedido_draa_42") or {}
    ambos = pedido_de_prefeitos_13(atual[0].text)
    regimes = regimes_da_comparacao_95(atual[0].text)
    def nome(local):
        cidade, uf = local.get("municipio"), local.get("uf")
        if cidade and uf:
            return f"{cidade.title() if cidade.islower() else cidade}/{uf.upper()}" if uf.upper() != "DF" else "Distrito Federal"
    if regimes:
        dados.update(assunto="Conceito e finalidade dos regimes", tipo_consulta="comparativa",
                     regime=", ".join(regimes[:-1]) + " e " + regimes[-1], ente=None)
    elif not triagem.requer_esclarecimento:
        escopo_regime = atual[0].additional_kwargs.get("historico_95") or atual[0].additional_kwargs.get("regime_atual_95")
        if escopo_regime:
            dados.update(ente=" e ".join(nome(e) for e in escopo_regime), tipo_consulta="cadastral",
                         requer_equipe_cadastral=True, requer_equipe_normativa=False)
        elif ambos:
            nomes = [nome(e) for e in (par_explicito_95(atual[0].text) or par_da_conversa_13(antes))]
            if len(nomes) == 2 and all(nomes):
                dados.update(ente=" e ".join(nomes), requer_equipe_cadastral=True,
                             requer_equipe_normativa=True)
        elif escopo and nome(escopo):
            dados["ente"] = nome(escopo)
        elif not dados["ente"] and not meta.get("pesquisa_geral_62") and (
                any("ente" in a and not a["ente"] for a in argumentos)
                or re.match(r"^(?:e |entao |qual (?:a )?situacao do crp)", texto)):
            dados["ente"] = contexto_ente_22(mensagens) or None
    if not regimes:
        if ambos or re.search(r"\b(?:prefeit[oa]s?|presidencia|presidente|diretor presidente|exoneracao|nomeacao)\b", texto):
            dados["assunto"] = "Governança e identificação de dirigentes"
        elif "regime" in tipos or (re.search(r"\bregime\b", texto) and triagem.requer_equipe_cadastral):
            dados["assunto"] = "Histórico do regime" if "historico" in texto else "Identificação do regime"
        elif "crp" in tipos:
            dados["assunto"] = "Certificado de Regularidade Previdenciária"
        elif re.search(r"\b(?:criou|criacao)\b", texto):
            dados["assunto"] = "Ato de criação do regime ou do instituto"
        elif (escopo.get("categoria") == "Ativos" or
              ((escopo or "draa" in tipos or re.search(r"^(?:e |entao )", texto))
               and re.search(r"\b(?:servidores|segurados)\b", texto) and
               not re.search(r"\b(?:patronal|pensao|aposentadoria|prefeito)\b", texto))):
            dados["assunto"] = "Contribuição do segurado"
        elif dados["assunto"] == "Consulta previdenciária" and re.search(r"\bart(?:igo)?\.? \d+", texto):
            dados["assunto"] = "Interpretação de dispositivo normativo"
        if dados["regime"] == "A esclarecer" and (
                escopo or "crp" in tipos or "draa" in tipos or re.search(r"\b(?:draa|dipr|crp)\b", texto)):
            # É o domínio da declaração consultada, sem afirmar a filiação pessoal.
            dados["regime"] = "RPPS"
    plano_110 = meta.get("pesquisa_geral_62") or {}
    contexto_110 = plano_110.get("contexto_110") or {}
    if (plano_110.get("retomou_32") and contexto_110 and not meta.get("contexto_ausente_95")
            and dados.get("ente") in (None,"",contexto_110["ente"])):
        dados["ente"] = contexto_110["ente"]
        if dados["regime"]=="A esclarecer" and contexto_110.get("regime"):
            dados["regime"] = contexto_110["regime"]
        if contexto_110.get("assunto"):
            dados["assunto"] = contexto_110["assunto"]
    if meta.get("contexto_ausente_95"):
        dados.update(requer_esclarecimento=True,ente=None,requer_equipe_normativa=False,requer_equipe_cadastral=False)
    if meta.get("carencia_95"):
        dados.update(regime="RGPS",assunto="Carência de benefício por incapacidade")
    if (re.search(r"\b(?:efpc|eapc|funpresp|fundos? de pensao)\b",texto)
            and not re.search(r"\bpensao por morte\b",texto)):
        dados.update(regime="RPC", assunto="Previdência complementar")
    if calculo_geral_95(atual[0].text):
        dados.update(ente=None, tipo_consulta="conceitual", assunto="Contribuição do segurado")
        if "servidores" in texto and "estaduais" in texto and "municipais" in texto and "rgps" not in texto:
            dados["regime"] = "RPPS"
    if transicao_municipal_95(atual[0].text):
        dados["assunto"] = "Integralidade e paridade" if "paridade" in texto and "integralidade" in texto else "Regras de transição"
        if "efetivo" in texto and not re.search(r"rgps|inss",texto):
            dados["regime"] = "RPPS"
    if meta.get("reuso_comparacao_45") and "taxa de administracao" in normalizar_nome(pedido.text):
        dados["assunto"] = "Taxa de administração"
    if meta.get("retomada_validada_95"):
        dados.update(ente=nome(meta["contexto_v18"]["ente"]),assunto="Contribuição patronal",regime="RPPS",
                     requer_equipe_normativa=False,tipo_consulta="cadastral")
    if escopo and nome(escopo) and not dados.get("ente"):
        dados["ente"] = nome(escopo)
    alvo = atual[0].additional_kwargs.get("pedido_95") or {}
    if alvo.get("rubrica"):
        from v140.controle_turno import TITULOS
        dados.update(assunto=TITULOS[alvo["rubrica"]], tipo_consulta="cadastral", regime="RPPS",
                     ente=nome(alvo), requer_equipe_cadastral=True, requer_equipe_normativa=False)
    if meta.get("titular_df_95") or meta.get("dirigida_95")=="governo_df":
        dados.update(ente="Distrito Federal", assunto="Titular do Executivo do Distrito Federal",
                     tipo_consulta="cadastral", regime="Não se aplica", requer_esclarecimento=False,
                     requer_equipe_cadastral=False, requer_equipe_normativa=False)
    if dados != triagem.model_dump():
        dados["resumo"] = (f"Comparação conceitual nacional entre {dados['regime']}" if regimes else
                           f"Consulta {dados['tipo_consulta']} sobre {dados['assunto'].lower()}" +
                           (f" · {dados['ente']}" if dados["ente"] else ""))
    return TriagemPrevidenciaria.model_validate(omitir_cpf(dados))

def classificar_pedido_24(pergunta, chamadas, destino, *, falta_ente=False, sugestao=None, ente=None):
    """Usa a decisão que o agente já tomou. Esta função não chama serviços."""
    texto = normalizar_nome(pergunta)
    modelo = TriagemPrevidenciaria.model_validate(sugestao) if sugestao else None
    escopos = []
    for c in chamadas:
        a = c.get("args", {})
        nome = str(a.get("municipio") or a.get("ente") or a.get("ente_da_norma") or "").strip()
        uf = str(a.get("uf") or "").strip().upper()
        if nome and "/" not in nome and len(uf) == 2 and normalizar_nome(nome) != "distrito federal":
            nome += "/" + uf
        if nome and nome not in escopos:
            escopos.append(nome)
    if not ente and not falta_ente:
        ente = " e ".join(escopos) or (modelo.ente if modelo else None)
        if not ente and re.search(r"\b(df|distrito federal)\b", texto):
            ente = "Distrito Federal"
    if falta_ente:
        ente = None
    temas = [(r"\btaxa de administracao", "Taxa de administração"),
             (r"patronal.*suplementar|aliquota suplementar", "Contribuição suplementar"),
             (r"patronal", "Contribuição patronal"),
             (r"contribuicao.*(servidor|segurado)", "Contribuição do segurado"),
             (r"aposentadoria", "Aposentadoria"), (r"pensao", "Pensão por morte"),
             (r"\bcrp\b", "Certificado de Regularidade Previdenciária"),
             (r"\bcnpj\b", "Identificação do ente"), (r"prefeit[oa]|presidente", "Governança"),
             (r"previdencia complementar|\brpc\b", "Previdência complementar")]
    assuntos = [titulo for padrao, titulo in temas if re.search(padrao, texto)]
    assunto = modelo.assunto if modelo and modelo.assunto.strip() else " e ".join(assuntos) or "Consulta previdenciária"
    regimes = [r for r in ("RPPS","RGPS","RPC") if re.search(r"\b"+r.lower()+r"\b", texto)]
    if "previdencia complementar" in texto and "RPC" not in regimes:
        regimes.append("RPC")
    regime = " e ".join(regimes) or (modelo.regime if modelo else "Não se aplica" if "cnpj" in texto else "A esclarecer")
    areas = {"cadastro" if area_da_chamada_48(c)=="cadastro" else "documental" for c in chamadas}
    cad = ("cadastro" in areas or destino == "equipe_cadastral" or
           bool(re.search(r"\b(cnpj|draa|dipr|cadprev|crp)\b", texto)) or bool(modelo and modelo.requer_equipe_cadastral))
    norm = ("documental" in areas or destino == "descobrir_capacidade" or
            bool(re.search(r"\b(lei|decreto|legislacao|norma|artigo|vigencia)\b", texto)) or bool(modelo and modelo.requer_equipe_normativa))
    compara = bool(re.search(r"\b(compar\w+|versus|diferenca|confront\w+|de acordo com)\b", texto))
    conceito = bool(re.search(r"^(o que (e|sao)|para que serve|qual a finalidade|conceitue)\b", texto))
    if compara or (cad and norm and re.search(r"\b(draa|dipr|declarad\w+)\b", texto)):
        tipo = "comparativa"
    elif conceito and not falta_ente:
        tipo = "conceitual"
    elif modelo:
        tipo = modelo.tipo_consulta
    else:
        tipo = "normativa" if norm else "cadastral" if cad else "conceitual"
    resumo = modelo.resumo if modelo and modelo.resumo.strip() else f"Consulta {tipo} sobre {assunto.lower()}"
    if not modelo and ente:
        resumo += f" · {ente}"
    return TriagemPrevidenciaria(regime=omitir_cpf(regime), assunto=omitir_cpf(assunto),
        ente=omitir_cpf(ente) if ente else None, tipo_consulta=tipo, requer_equipe_cadastral=cad,
        requer_equipe_normativa=norm, requer_esclarecimento=falta_ente, resumo=omitir_cpf(resumo))

def supervisionar_24(state, config: RunnableConfig):
    pergunta = turno(state["messages"])[0]
    novo = state.get("turno_triagem") != pergunta.id
    cfg = {**config, "configurable": {**config["configurable"], "triagem_junto_24": novo}}
    comando = supervisionar_22(state, cfg)
    if not novo:
        return comando
    # Conservar a rota escolhida, inclusive o pedido de informação que antecede a pesquisa.
    dados = dict(comando.update or {})
    dados.update(destino_triagem=comando.goto, triagem={}, origem_triagem="")
    return Command(update=dados, goto="triagem_previdenciaria")

def triar_24(state):
    pergunta = turno(state["messages"])[0]
    destino = state["destino_triagem"]
    falta = state.get("modo_22") == "escopo"
    # Um checkpoint pode conter o pedido anterior. Ele não participa da nova triagem.
    mesmo = state.get("entrada_48") == pergunta.id and not falta
    pedido = state.get("pedido_48") if mesmo else None
    decisao = (state.get("evento_48") or {}) if mesmo else {}
    sugestao = decisao.get("triagem_24") if decisao.get("papel") == "supervisor" else None
    triagem = classificar_pedido_24(pergunta.text, pedido.tool_calls if pedido else [], destino,
                                    falta_ente=falta, sugestao=sugestao)
    triagem = enriquecer_triagem_95(triagem, state["messages"], pedido)
    origem = "decisão estruturada do supervisor" if sugestao else "pedido e rota do supervisor"
    return Command(update={"triagem": triagem.model_dump(), "origem_triagem": origem,
                           "turno_triagem": pergunta.id, "destino_triagem": ""}, goto=destino)

def descobrir_24(state, config: RunnableConfig):
    dados = identificar_capacidade_22(state, config)
    dados["tarefa_22"]["payload"]["triagem"] = TriagemPrevidenciaria.model_validate(state["triagem"]).model_dump()
    return dados

def complementar_24(state, config: RunnableConfig):
    dados = complementar_tarefa_22(state, config)
    t = dados["tarefa_22"]
    triagem = TriagemPrevidenciaria.model_validate({**state["triagem"], "ente": t["payload"]["ente"],
                                                   "requer_esclarecimento": False})
    triagem = triagem.model_copy(update={"resumo": f"Consulta {triagem.tipo_consulta} sobre {triagem.assunto.lower()} · {triagem.ente}"})
    dados["triagem"] = t["payload"]["triagem"] = triagem.model_dump()
    dados["origem_triagem"] = "complemento da mesma tarefa"
    return dados

def entregar_24(state):
    resultado = entregar_21(state)
    validar_entrega_24(resultado["auditoria_21"], resultado["messages"][-1])
    resultado["auditoria_21"]["triagem"] = TriagemPrevidenciaria.model_validate(state["triagem"]).model_dump()
    resultado["auditoria_21"]["origem_triagem"] = state["origem_triagem"]
    return resultado

def construir_atendimento_24():
    g = StateGraph(Estado24)
    supervisor, cadastro = "supervisionar_atendimento", "equipe_cadastral"
    descobrir, conferir = "descobrir_capacidade", "conferir_resposta"
    rotas = (cadastro, descobrir, "cooperar", conferir)
    g.add_node(supervisor, supervisionar_24, destinations=("triagem_previdenciaria", *rotas))
    g.add_node("triagem_previdenciaria", triar_24, destinations=rotas)
    g.add_edge(START, supervisor)
    g.add_node(cadastro, equipe_cadastral_15)
    g.add_edge(cadastro, supervisor)
    g.add_node(descobrir, descobrir_24)
    g.add_node("enviar_a2a", enviar_a2a_22)
    g.add_node("receber_a2a", receber_a2a_22, destinations=(supervisor,"complementar_tarefa","reter_falha"))
    g.add_edge(descobrir, "enviar_a2a")
    g.add_edge("enviar_a2a", "receber_a2a")
    g.add_node("complementar_tarefa", complementar_24)
    g.add_edge("complementar_tarefa", "enviar_a2a")
    g.add_node("reter_falha", reter_falha_22)
    g.add_edge("reter_falha", conferir)
    g.add_node("cooperar", cooperar_19)
    g.add_edge("cooperar", supervisor)
    g.add_node(conferir, conferir_22, destinations=(cadastro, descobrir, "revisao_humana_21", "entregar"))
    g.add_node("revisao_humana_21", revisar_conflito_21)
    g.add_edge("revisao_humana_21", "entregar")
    g.add_node("entregar", entregar_24)
    g.add_edge("entregar", END)
    return g

extensoes_95["contrato_triagem"] = contrato_do_supervisor_24


extensoes_95["Callbacks24"] = Callbacks24


extensoes_95["acompanhar_24"] = acompanhar_24

def auditar_atendimento_24(nome, origem="24H"):
    import sqlite3
    from contextlib import closing
    print("O primeiro aviso mede o andamento. O tempo até o primeiro texto do modelo (TTFT) é medido na 24G.")
    thread = identificador_conversa_19(origem, nome)
    arquivo = pasta_conversas / (thread + ".sqlite")
    if not arquivo.is_file():
        print(f"Ainda não há atendimento na {origem} para esta conversa e provedor.")
        return
    finais = {r["turno"]: r for r in sup21.resumo(arquivo) if r["thread"] == thread}
    print(origem, "·", nome, "·", ESCOLHA_LLM, "· somente leitura")
    with closing(sqlite3.connect(arquivo.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='eventos_24'").fetchone():
            print("Sem eventos registrados.")
            return
        consulta = "SELECT e.turno,e.situacao,e.dados,e.digest,m.dados,m.digest FROM eventos_24 e " \
                   "LEFT JOIN modos_24 m ON e.id=m.id WHERE e.thread=? ORDER BY e.id"
        for numero, situacao, bruto, digest, modos, assinatura in db.execute(consulta, (thread,)):
            if sha256(bruto.encode()).hexdigest() != digest:
                raise ValueError("Conteúdo dos eventos alterado.")
            eventos = [Evento24.model_validate(d) for d in json.loads(bruto)]
            print(f"\nTurno {numero} · {situacao}")
            primeiro = next((e for e in eventos if not e.tecnico), None)
            if primeiro:
                print(f"Primeiro aviso do modo Usuário em {primeiro.segundos:.4f} s")
            anterior = None
            for ordem, e in enumerate(eventos, 1):
                if e.sequencia != ordem or e.turno != numero:
                    raise ValueError("Sequência de eventos inconsistente.")
                if e.tarefa_id and (e.tarefa_id, e.estado_a2a) != anterior:
                    anterior = (e.tarefa_id, e.estado_a2a)
                    print("  A2A ·", e.tarefa_id, "·", e.estado_a2a)
                print(f"  +{e.segundos:6.2f} s · {e.agente} · {e.etapa} · {e.status} · {e.mensagem}")
            por_no = {"equipe_cadastral": "Cadastro", "enviar_a2a": "Normas (A2A)"}
            visitas = list(dict.fromkeys(por_no[e.etapa] for e in eventos
                                         if e.etapa in por_no and e.status == "início"))
            print("Equipes observadas neste trecho ·", ", ".join(visitas) or "sem início registrado")
            if modos is not None:
                if sha256(modos.encode()).hexdigest() != assinatura:
                    raise ValueError("A trilha dos modos de streaming foi alterada.")
                painel = json.loads(modos)
                if situacao == "interrompido":
                    abertos = {}
                    for passo, evento, no in painel["debug"]:
                        if evento == "task":
                            abertos[(passo,no)] = no
                        elif evento == "task_result":
                            abertos.pop((passo,no), None)
                    print("Interrupção operacional neste trecho. Sem decisão humana registrada pela parada.")
                    print("Nós sem retorno no debug ·", list(abertos.values()) or "nenhum identificado")
                mostrar_modos_24(painel)
            if situacao != "concluído":
                continue
            r = finais[numero]
            print("Percurso da supervisão ·", " → ".join(e["recipient_id"] for e in r["eventos"]))
            print("ID da auditoria ·", r["id"], "· trilha completa ·", r["trilha_completa"])
            print("Tempo ativo até a entrega ·", r["latencia_s"], "s · revisões ·", r["revisoes"])
            for envelope in r["eventos"]:
                evento = envelope.get("data_payload") or envelope
                if evento.get("erros") or evento.get("pendencias") or evento.get("motivos_95"):
                    print("Conferência ·", evento.get("erros", []), evento.get("pendencias", []),
                          evento.get("motivos_95", []))
            for t in r.get("tarefas_a2a", []):
                print("A2A ·", t["sender"], "→", t["recipient"], "·", t["skill_id"])
                print("Tarefa", t["task_id"], "·", " → ".join(h["to_state"] for h in t["history"]))
            print("Triagem validada na entrega ·", r["origem_triagem"])
            print(TriagemPrevidenciaria.model_validate(r["triagem"]).model_dump_json(indent=2))
            for item in r.get("intervencoes_25", []):
                print("Revisão humana · proposta, fontes, decisão e efeito")
                print(json.dumps(item, ensure_ascii=False, indent=2))
            print("=== Entrega conferida ===")
            entrega = Entrega24(status=r["status"], resultado=r["final"])
            print(entrega.model_dump_json(indent=2))
        for numero, texto in db.execute("SELECT turno,texto FROM metricas_react WHERE thread=? ORDER BY turno", (thread,)):
            print(f"\nMétricas do turno {numero} por execução ou retomada")
            for linha in texto.splitlines():
                if linha.startswith("Tokens da pergunta") or " no modelo | " in linha:
                    print(linha.replace(" no modelo | "," acumulados no modelo | "))
            tempos_de_ferramentas_19(texto)
