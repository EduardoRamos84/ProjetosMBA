"""Componentes da v140 · comunicacao. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4
from pydantic import BaseModel, ConfigDict, Field, model_validator

def agora_22():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

class Contrato22(BaseModel):
    model_config = ConfigDict(extra="forbid")

class AgentSkill(Contrato22):
    id: str
    name: str
    description: str
    tags: list[str]

class AgentCapabilities(Contrato22):
    stateTransitionHistory: bool = True
    streaming: bool = False
    pushNotifications: bool = False

class AgentCard(Contrato22):
    name: str
    description: str
    url: str
    version: str = "1.0.0"
    capabilities: AgentCapabilities = Field(default_factory=AgentCapabilities)
    defaultInputModes: list[str] = Field(default_factory=lambda: ["application/json"])
    defaultOutputModes: list[str] = Field(default_factory=lambda: ["application/json"])
    skills: list[AgentSkill]

EstadoA2A = Literal["submitted", "working", "input-required", "completed", "failed"]
TRANSICOES_22 = {None: {"submitted"}, "submitted": {"working", "failed"},
                 "working": {"input-required", "completed", "failed"},
                 "input-required": {"working", "failed"}}
SUP_22 = "SupervisorAtendimento"
HABILIDADE_22 = "pesquisar_fundamento_legal"

class Mensagem22(Contrato22):
    message_id: str = Field(default_factory=lambda: uuid4().hex)
    task_id: str
    context_id: str
    sender: str
    recipient: str
    tipo: str
    timestamp: str = Field(default_factory=agora_22)
    payload: dict

class StateTransition(Contrato22):
    from_state: EstadoA2A | None
    to_state: EstadoA2A
    timestamp: str
    message_id: str

class Resultado22(Contrato22):
    evidencias: list[dict] = Field(default_factory=list)
    lacunas: list[str] = Field(default_factory=list)
    leituras: list[dict] = Field(default_factory=list)
    pareceres: list[str] = Field(default_factory=list)

class A2ATask(Contrato22):
    task_id: str = Field(default_factory=lambda: uuid4().hex)
    context_id: str
    turno_id: str
    sender: str = SUP_22
    recipient: str
    skill_id: str
    payload: dict
    status: EstadoA2A = "submitted"
    history: list[StateTransition] = Field(default_factory=list)
    messages: list[Mensagem22] = Field(default_factory=list)
    result: Resultado22 = Field(default_factory=Resultado22)

    @model_validator(mode="after")
    def conferir_vinculo(self):
        ids = set()
        for m in self.messages:
            if (m.task_id != self.task_id or m.context_id != self.context_id or
                    {m.sender, m.recipient} != {self.sender, self.recipient} or m.message_id in ids):
                raise ValueError("Mensagem duplicada ou de outra tarefa.")
            ids.add(m.message_id)
        indice = {m.message_id: i for i, m in enumerate(self.messages)}
        estado, posicao = None, -1
        for h in self.history:
            i = indice.get(h.message_id, -1)
            if (i <= posicao or h.timestamp != self.messages[i].timestamp or h.from_state != estado
                    or h.to_state not in TRANSICOES_22.get(estado, set())):
                raise ValueError("Transição fora de ordem ou sem mensagem correspondente.")
            estado, posicao = h.to_state, i
        if self.status != (estado or "submitted") or (self.messages and not self.history):
            raise ValueError("Histórico de estados inconsistente.")
        return self

    def registrar(self, tipo, dados, *, estado=None, resposta=False):
        anterior = self.status if self.history else None
        if anterior in ("completed", "failed") or (estado and estado not in TRANSICOES_22.get(anterior, set())):
            raise ValueError("Transição A2A inválida.")
        origem, destino = self.sender, self.recipient
        if resposta:
            origem, destino = destino, origem
        m = Mensagem22(task_id=self.task_id, context_id=self.context_id,
                       sender=origem, recipient=destino, tipo=tipo, payload=omitir_cpf(deepcopy(dados)))
        self.messages.append(m)
        if estado:
            self.history.append(StateTransition(from_state=anterior, to_state=estado,
                                                timestamp=m.timestamp, message_id=m.message_id))
            self.status = estado
        return m.message_id

class A2ADiscoveryRegistry:
    def __init__(self):
        self.cards = {}
        self.executores = {}

    def register(self, cartao, executor=None):
        if cartao.name in self.cards:
            raise ValueError("Cartão repetido.")
        self.cards[cartao.name] = cartao
        if executor is not None:
            self.executores[cartao.name] = executor

    def discover(self, habilidade):
        candidatos = [c for c in self.cards.values() if any(h.id == habilidade for h in c.skills)]
        if len(candidatos) != 1:
            raise LookupError("Habilidade ausente ou com mais de um responsável.")
        return candidatos[0]

    def resolver(self, tarefa):
        cartao = self.discover(tarefa.skill_id)
        if cartao.name != tarefa.recipient or cartao.name not in self.executores:
            raise ValueError("A delegação não corresponde a um serviço A2A cadastrado.")
        return self.executores[cartao.name]

def registrar_papeis_22():
    catalogo = A2ADiscoveryRegistry()
    descricoes = {
        SUP_22: "Identifica o pedido, delega e compõe a resposta.",
        "AgenteCadastral": "Identifica o ente e consulta declarações e cadastros.",
        "AgenteNormativo": "Pesquisa normas, dispositivos e documentos com fonte e trecho.",
        "AgenteDocumentalTemporal": "Examina o documento e o alcance temporal de cada alegação.",
    }
    for nome, descricao in descricoes.items():
        ids = list(ROLE_REGISTRY.get(nome, {}).get("capabilities", ["coordenar_atendimento"]))
        if nome == "AgenteNormativo":
            ids.append(HABILIDADE_22)
        habilidades = [AgentSkill(id=h, name=h.replace("_", " ").capitalize(),
                                  description=descricao, tags=[h, "previdencia"]) for h in ids]
        cartao = AgentCard(name=nome, description=descricao, url="local://" + nome, skills=habilidades)
        # O catálogo descreve os quatro papéis. Só a equipe normativa recebe tarefas A2A nesta etapa.
        executor = equipe_normativa_15 if nome == "AgenteNormativo" else None
        catalogo.register(cartao, executor)
    return catalogo

catalogo_22 = registrar_papeis_22()

from concurrent.futures import ThreadPoolExecutor
from threading import Lock

class Canal22:
    """O processo guarda as execuções ativas. O checkpoint recebe somente os dados serializáveis."""
    def __init__(self):
        self.pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="normas-a2a")
        self.pendentes = {}
        self.trava = Lock()

    def enviar(self, chave, funcao, *args):
        with self.trava:
            if chave in self.pendentes:
                raise ValueError("Envio duplicado.")
            # Transmitir também o medidor do turno à thread A2A. Cada envio usa uma cópia.
            from contextvars import copy_context
            self.pendentes[chave] = self.pool.submit(copy_context().run, funcao, *args)
        return chave

    def receber(self, chave):
        with self.trava:
            futuro = self.pendentes.get(chave)
        if futuro is None:
            raise RuntimeError("O processamento local foi interrompido. Nenhuma chamada foi repetida.")
        try:
            return futuro.result()
        finally:
            with self.trava:
                self.pendentes.pop(chave, None)

canal_22 = Canal22()

def precisa_de_ente_22(pergunta):
    """Uma solicitação de norma local admite esclarecimento antes da pesquisa."""
    p = normalizar_nome(pergunta)
    local = re.search(r"\b(?:legislacao|leis?|normas?|regras?|decreto|regulamento) (?:local|locais|municipa(?:l|is)|estadua(?:l|is))\b"
                      r"|\b(?:meu|desse|deste|nesse|neste|do|no) (?:municipio|ente)\b", p)
    norma = re.search(r"\b(?:lei|leis|normas?|legislacao|fundamento|artigo|decreto|regras?|regulamento)\b", p)
    geral = re.search(r"\b(?:em geral|em tese|conceito|para que serve|o que (?:e|sao)|todos os municipios)\b", p)
    explicito = re.search(r"/[a-z]{2}\b|\b(?:distrito federal|df|uniao)\b|https?://", p)
    taxa = (re.search(r"\btaxa de administracao\b", p) and
            re.search(r"\b(?:prevista|definida|fixada|estabelecida)\b", p) and
            not re.search(r"\b(?:geral|nacional|federal|portaria|limite nacional)\b", p))
    nomes = re.findall(r"\b(?:em|de|do|da|para|no|na)\s+([A-ZÀ-Ý][a-zà-ÿ]{2,})", pergunta)
    termos = {"administracao", "previdencia", "legislacao", "lei", "regime", "municipio", "ente"}
    nome = any(normalizar_nome(n) not in termos for n in nomes)
    indicado = re.search(r"\b(?:municipio|estado|cidade) (?:de|do|da) [a-z]", p)
    individual = (re.search(r"\bmunicipal\b",p) and re.search(r"\b(?:integralidade|paridade)\b",p)
                  and re.search(r"\b(?:ingressou|ingressei|ingresso|tenho direito|tem direito)\b",p))
    return bool(((local or taxa) and norma or individual) and not (geral or explicito or nome or indicado))

def contexto_ente_22(mensagens):
    anteriores = mensagens[:-len(turno(mensagens))]
    if not anteriores:
        return ""
    ultimo = turno(anteriores)
    locais = locais_da_conversa(ultimo)
    if len(locais) == 1 and isinstance(locais[0], dict) and locais[0].get("municipio") and locais[0].get("uf"):
        return locais[0]["municipio"] + "/" + locais[0]["uf"]
    # Aceita também o ente explicitamente fornecido no último esclarecimento desta conversa.
    return ultimo[0].additional_kwargs.get("ente_a2a", "") if not locais else ""

def registrar_leituras_22(tarefa, antes, depois):
    resultado = tarefa.result
    vistas = {r["id"] for r in resultado.leituras}
    delegadas = {c["id"]:c for envio in tarefa.messages
                 for c in envio.payload.get("chamadas", []) if c.get("id")}
    leituras = leituras_atuais_48(depois, depois)
    for m in leituras:
        chamada = delegadas.get(m.tool_call_id)
        if (not chamada or chamada["ferramenta"] != m.name or m.tool_call_id in vistas
                or m.name not in {"consulta_texto", "consulta_vetorial", WEB_OFICIAL}):
            continue
        vistas.add(m.tool_call_id)
        meta = m.artifact if isinstance(m.artifact, dict) else {}
        documentos = [d for d in leituras_municipais_42(m)
                      if d.get("fonte") and d.get("trecho") and not d.get("so_pista")]
        medidas = {}
        if meta.get("pdf_69"):
            medidas = meta["pdf_69"]
            if medidas["parcial"]:
                resultado.lacunas.append(meta["pendencias"][0])
        elif "tempo_web_s" in meta:
            medidas = dict(tempo_s=meta["tempo_web_s"], buscas=len(meta.get("consultas", [])),
                           paginas=len(meta.get("tentativas", [])), janela_atingida=meta.get("janela_atingida", False))
            medidas.update(paginas_abertas=meta.get("abertas_70"), alvo=meta.get("alvo_70", {}),
                           dispositivos_localizados=meta.get("dispositivos_70", 0),
                           trechos_individuais_separados=meta.get("individuais_70", 0),
                           remissoes=meta.get("remissoes_pesquisadas", []), sem_chave=meta.get("sem_chave_70", False))
            medidas["respostas_brave_200"] = sum(
                evento.startswith("Brave Search · HTTP 200") for evento in meta.get("eventos_web", []))
            if medidas["sem_chave"]:
                resultado.lacunas.append("Web indisponível após tentativa de acesso à credencial.")
            if medidas["janela_atingida"]:
                resultado.lacunas.append("Web · janela atingida, cobertura parcial.")
        elif meta.get("tempos_faiss"):
            medidas = meta["tempos_faiss"]
        args = chamada["argumentos"]
        resultado.leituras.append(dict(id=m.tool_call_id, ferramenta=m.name, estado=m.status,
                                        ente=omitir_cpf(args.get("ente_da_norma") or args.get("ente") or ""),
                                        trechos=len(documentos), medidas=medidas))
        for doc in documentos:
            prova = omitir_cpf(dict(leitura=m.tool_call_id, fonte=str(doc["fonte"]),
                                   trecho=str(doc["trecho"])[:900], pagina=str(doc.get("pagina") or "")))
            if prova not in resultado.evidencias:
                resultado.evidencias.append(prova)
        if m.status == "error":
            resultado.lacunas.append(f"{m.name} · falha na leitura. As evidências anteriores foram mantidas.")
        elif not documentos:
            resultado.lacunas.append(f"{m.name} · sem trecho documental identificado nesta leitura.")
        if any(meta.get(k) for k in ("busca_parcial_63", "prazo_excedido_63", "embedding_evitado_64")):
            resultado.lacunas.append(f"{m.name} · cobertura limitada. A ausência da norma não foi comprovada.")
    for item in depois.get("entregas_48", [])[len(antes.get("entregas_48", [])):]:
        resultado.pareceres.append(omitir_cpf(str(item.get("entrega") or item.get("acao") or "")))
    resultado.lacunas = list(dict.fromkeys(resultado.lacunas))

def processar_normas_22(dados, entrada, config, modo):
    """Recebe uma cópia da tarefa. Somente o nó de retorno escreve no estado principal."""
    tarefa = A2ATask.model_validate(dados)
    try:
        equipe = catalogo_22.resolver(tarefa)
        tarefa.registrar("recebimento", {"etapa": modo}, resposta=True)
        if tarefa.status != "working":
            tarefa.registrar("início", {"etapa": modo}, estado="working", resposta=True)
        if modo == "escopo":
            if not tarefa.payload.get("ente"):
                tarefa.registrar("esclarecimento", {"campo": "ente", "pergunta":
                    "Para qual ente? Informe município/UF, estado ou Distrito Federal."},
                    estado="input-required", resposta=True)
            else:
                tarefa.registrar("escopo confirmado", {"ente": tarefa.payload["ente"]}, resposta=True)
            return tarefa.model_dump(), {}
        # O subgrafo recebe os mesmos contratos de leitura e os callbacks da sessão.
        plano = getattr(entrada.get("pedido_48"), "response_metadata", {}).get("pesquisa_municipal_42")
        token = doc69.pedido_pdf.set(plano)
        try:
            if globals().get("BLOCO_ORIGEM")==40:
                from v140.agenttool_40 import equipe as agente_delegado
                ret=agente_delegado("normas",equipe,entrada,config,print)
                if ret["status"]!="OK":
                    tarefa.result.lacunas.append("SPECIALIST_ERROR · solicitar revisão humana.")
                    tarefa.registrar("falha", {"motivo":"Agente normativo indisponível."},estado="failed",resposta=True)
                    return tarefa.model_dump(),{}
                saida=ret["dados"]
            else:
                saida = equipe.invoke(entrada, config=config)
        finally:
            doc69.pedido_pdf.reset(token)
        registrar_leituras_22(tarefa, entrada, saida)
        tarefa.registrar("retorno", {"leituras": len(tarefa.result.leituras),
                          "evidencias": len(tarefa.result.evidencias), "etapa": modo}, resposta=True)
        novos = [m for m in saida["messages"] if m.id not in {x.id for x in entrada["messages"]}]
        mudancas = {k: v for k, v in saida.items() if k != "messages" and v != entrada.get(k)}
        if novos:
            mudancas["messages"] = novos
        return tarefa.model_dump(), mudancas
    except Exception as erro:
        motivo = f"Falha da equipe normativa ({type(erro).__name__})."
        tarefa.result.lacunas.append(motivo)
        tarefa.registrar("falha", {"motivo": motivo}, estado="failed", resposta=True)
        return tarefa.model_dump(), {}



def escolher_ente_95(pausa, valor):
    v = normalizar_nome(str(valor)).strip(" .!?")
    opcoes = pausa["opcoes"]
    if dois_entes_95(v):
        return opcoes
    escolhidos = [s for i,s in enumerate(opcoes,1) if v in {str(i),normalizar_nome(s),normalizar_nome(s.split("/")[0])}]
    return escolhidos if len(escolhidos)==1 else []

def escopo_regime_95(mensagens):
    atual = turno(mensagens)
    antes = mensagens[:-len(atual)]
    p = normalizar_nome(atual[0].text).strip(" .?!")
    padrao = re.fullmatch(r"(?:e |qual (?:e )?|mostre |informe )?(?:o )?"
        r"(?P<hist>historico (?:do |de )?)?regime(?: previdenciario)?(?: atual)?"
        r"(?: (?:de |dos )?(?P<par>ambos(?: os entes)?|(?:os )?dois(?: entes)?))?", p)
    if not antes or not padrao:
        return None
    # Um único ente no último turno continua sendo o foco, salvo menção expressa a ambos.
    par = locais_da_conversa(turno(antes))
    if len(par)!=2 and padrao["par"]:
        par = par_da_conversa_13(antes)
    if len(par)!=2 or not all(e.get("municipio") and e.get("uf") for e in par):
        return None
    opcoes = [e["municipio"]+"/"+e["uf"] for e in par]
    if len(set(opcoes)) != 2:
        return None
    tema = "histórico do regime" if padrao["hist"] else "regime atual"
    chave = "historico_95" if padrao["hist"] else "regime_atual_95"
    pausa = {"tipo":"escopo_regime_95","opcoes":opcoes,"task_id":atual[0].id,
             "pergunta":f"De qual ente deseja o {tema}? 1 · {opcoes[0]}, 2 · {opcoes[1]} ou 3 · ambos?"}
    escolha = opcoes if padrao["par"] else []
    while not escolha:
        volta = interrupt(pausa)
        escolha = escolher_ente_95(pausa, volta.get("ente","") if isinstance(volta,dict) else volta)
    locais = [dict(municipio=s.split("/")[0],uf=s.split("/")[1]) for s in escolha]
    return atual[0].model_copy(update={"content":atual[0].text+"\nEscopo informado pelo usuário · "+" e ".join(escolha),
        "additional_kwargs":{**atual[0].additional_kwargs,chave:locais}})

def solicitar_ente_22(pausa):
    print(pausa["pergunta"])
    while True:
        campo = "Opção, nome, ambos ou sair para pausar" if pausa.get("tipo")=="escopo_regime_95" else "Ente ou sair para pausar"
        ente = input(campo+" · ").strip()
        if ente.casefold() in {"sair", "/sair", "pausar"}:
            return None
        if pausa.get("tipo")=="escopo_regime_95":
            if escolher_ente_95(pausa,ente):
                return {**pausa,"ente":ente}
            print("Escolha um dos entes listados ou ambos.")
            continue
        from v140.contexto_35 import resolver_confirmacao
        ente = resolver_confirmacao(pausa,ente)
        if pausa.get("municipio_uf") and not formato_municipal_95(ente):
            print("Para continuar o atendimento, informe o município e a UF no formato Cidade/UF.")
            continue
        if ente_valido_22(ente):
            return {**pausa, "ente": ente}
        print("Informe o nome do ente, com UF quando for município.")


extensoes_95["solicitar_ente_22"] = solicitar_ente_22

from typing import get_type_hints

class Estado22(Estado21):
    turno_22: str
    tarefa_22: dict
    envio_22: str
    modo_22: str

def contexto_22(config):
    thread = config["configurable"]["thread_id"]
    return f"{pasta_versao.name}/{PROVEDOR_LLM}/{thread}"

def tarefa_do_turno_22(state, config):
    t = A2ATask.model_validate(state["tarefa_22"])
    if t.context_id != contexto_22(config) or t.turno_id != turno(state["messages"])[0].id:
        raise ValueError("A tarefa pertence a outra conversa ou pergunta.")
    return t

def identificar_capacidade_22(state, config: RunnableConfig):
    cartao = catalogo_22.discover(HABILIDADE_22)
    pergunta = turno(state["messages"])[0]
    anterior = state.get("tarefa_22") or {}
    if anterior.get("status") in {"working", "input-required"}:
        tarefa = tarefa_do_turno_22(state, config)
    else:
        tarefa = A2ATask(context_id=contexto_22(config), turno_id=pergunta.id,
                         recipient=cartao.name, skill_id=HABILIDADE_22,
                         payload={"pergunta": omitir_cpf(pergunta.text),
                                  "ente": pergunta.additional_kwargs.get("ente_a2a", ""),
                                  "cartao": cartao.model_dump()})
    return {"tarefa_22": tarefa.model_dump()}

def enviar_a2a_22(state, config: RunnableConfig):
    t = tarefa_do_turno_22(state, config)
    modo = state["modo_22"]
    # A referência às chamadas mantém os identificadores das ferramentas da equipe.
    if modo == "correção":
        leitura = state["correcao_21"].get("leitura")
        lote = [leitura] if leitura else []
    else:
        lote = [] if modo == "escopo" else chamadas_abertas_48(state).values()
    chamadas = [
        {"id": c["id"], "ferramenta": c["name"], "argumentos": c["args"]}
        for c in lote if area_da_chamada_48(c) == "normas"]
    entes = {str(c["args"].get("ente_da_norma") or c["args"].get("ente") or "").strip()
             for c in lote if area_da_chamada_48(c) == "normas"}
    if chamadas:
        t.payload["ente"] = omitir_cpf(" e ".join(sorted(entes - {""})))
    elif modo == "pesquisa":
        modo = "revisão"
        t.payload["ente"] = (t.payload.get("triagem") or {}).get("ente") or contexto_ente_22(state["messages"]) or ""
    pacote = {"etapa": modo, "chamadas": chamadas, "habilidade": t.skill_id,
              "pergunta": t.payload["pergunta"], "ente": t.payload["ente"]}
    if t.payload.get("triagem"):
        pacote["triagem"] = t.payload["triagem"]
    if modo == "correção":
        pacote["motivos"] = state["correcao_21"]["controle"]["erros"]
    if not t.history:
        chave = t.registrar("delegação", pacote, estado="submitted")
    else:
        chave = t.registrar("continuação", pacote)
    entrada = {k: state[k] for k in get_type_hints(EstadoHierarquico15) if k in state}
    # O trabalhador não recebe a conexão SQLite do grafo principal.
    cfg = {"callbacks": config.get("callbacks"), "recursion_limit": config.get("recursion_limit", 80)}
    canal_22.enviar(chave, processar_normas_22, t.model_dump(), entrada, cfg, modo)
    return {"tarefa_22": t.model_dump(), "envio_22": chave}

def receber_a2a_22(state, config: RunnableConfig):
    enviada = tarefa_do_turno_22(state, config)
    chave = state["envio_22"]
    try:
        registro, dados = canal_22.receber(chave)
        t = A2ATask.model_validate(registro)
        if ((t.task_id, t.context_id, t.turno_id, t.skill_id, t.recipient) !=
                (enviada.task_id, enviada.context_id, enviada.turno_id, enviada.skill_id, enviada.recipient)
                or t.messages[:len(enviada.messages)] != enviada.messages
                or enviada.messages[-1].message_id != chave):
            raise ValueError("Retorno A2A sem vínculo com a solicitação.")
    except Exception as erro:
        t, dados = enviada, {}
        motivo = f"Retorno A2A indisponível ({type(erro).__name__}). Não houve reenvio automático."
        t.result.lacunas.append(motivo)
        t.registrar("falha", {"motivo": motivo}, estado="failed", resposta=True)
    destino = {"input-required": "complementar_tarefa", "failed": "reter_falha"}.get(
        t.status, "supervisionar_atendimento")
    return Command(update={**dados, "tarefa_22": t.model_dump(), "envio_22": ""}, goto=destino)

def complementar_tarefa_22(state, config: RunnableConfig):
    t = tarefa_do_turno_22(state, config)
    ente = contexto_ente_22(state["messages"])
    p = normalizar_nome(turno(state["messages"])[0].text)
    municipal = bool("municipal" in p and re.search(r"\b(?:integralidade|paridade)\b",p))
    if municipal and (not formato_municipal_95(ente) or ente.upper().endswith("/DF")
                      or not re.search(r"\b(?:desse|neste|nesse|deste|mesmo) municipio\b",p)):
        ente = ""
    origem = "contexto do turno anterior"
    if not ente:
        # Este nó só solicita o dado. Uma retomada não repete a delegação nem a pesquisa.
        pedido = {"tipo": "complemento_a2a", "task_id": t.task_id, "context_id": t.context_id,
                  "pergunta": t.messages[-1].payload["pergunta"]}
        if municipal:
            pedido.update(municipio_uf=True,pergunta="Em qual município houve o ingresso? Informe o nome e a UF no formato Cidade/UF.")
        dado = interrupt(pedido)
        if (not isinstance(dado, dict) or any(dado.get(k) != pedido[k] for k in ("tipo","task_id","context_id"))
                or not isinstance(dado.get("ente"), str) or not ente_valido_22(dado["ente"])
                or (municipal and not formato_municipal_95(dado["ente"]))):
            raise ValueError("Complemento inválido para a tarefa pendente.")
        ente = omitir_cpf(dado["ente"].strip())
        origem = "usuário"
    t.payload["ente"] = ente
    t.registrar("complemento", {"ente": ente, "origem": origem})
    inicial = turno(state["messages"])[0]
    # add_messages atualiza a pergunta pelo ID, mantendo apenas um turno público.
    pergunta = inicial.model_copy(update={"content": f"{t.payload['pergunta']}\nEnte informado: {ente}.",
        "additional_kwargs": {**inicial.additional_kwargs, "ente_a2a": ente}})
    return {"tarefa_22": t.model_dump(), "messages": [pergunta]}

def formato_municipal_95(texto):
    """Conferir a UF antes da pesquisa municipal. A identificação do município cabe à fonte."""
    nome, _, uf = texto.strip().rpartition("/")
    return (ente_valido_22(nome) and "/" not in nome and
            uf.upper() in "AC AL AP AM BA CE ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())


def ente_valido_22(texto):
    nome = texto.strip().strip(".")
    return bool(2 <= len(nome) <= 100 and re.fullmatch(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ ’'.,-]*(?:/[A-Za-z]{2})?", nome)
                and normalizar_nome(nome) not in {"nao sei", "nao", "sim", "sair", "pausar",
                                                  "aprovar", "rejeitar", "editar", "ok", "esse", "mesmo"})

def encaminhar_22(comando, modo):
    dados = dict(comando.update or {})
    if comando.goto == "equipe_normativa":
        return Command(update={**dados, "modo_22": modo}, goto="descobrir_capacidade")
    return comando

def supervisionar_22(state, config: RunnableConfig):
    pergunta = turno(state["messages"])[0]
    novo = state.get("turno_22") != pergunta.id
    inicio = {"turno_22": pergunta.id, "tarefa_22": {}, "envio_22": "", "modo_22": ""}
    if novo:
        escolha = escopo_regime_95(state["messages"])
        if escolha is not None:
            pergunta = escolha
            state = {**state, "messages":[*state["messages"][:-1],escolha]}
            inicio["messages"] = [escolha]
    if novo and precisa_de_ente_22(pergunta.text):
        a = auditoria_do_turno_21(state)
        return Command(update={**inicio, "modo_22": "escopo", "auditoria_21": a},
                       goto="descobrir_capacidade")
    # O supervisor e as equipes continuam tomando as decisões do atendimento supervisionado.
    cfg = {**config, "configurable": {**config["configurable"], "pesquisa_69": True}}
    decisao = supervisionar_21(state, cfg)
    dados = dict(decisao.update or {})
    if novo:
        dados.update(inicio)
    elif (state.get("tarefa_22") or {}).get("status") == "working" and decisao.goto in (
            "cooperar", "conferir_resposta"):
        t = tarefa_do_turno_22(state, config)
        if not t.result.evidencias:
            t.result.lacunas.append("A tarefa terminou sem evidência documental estruturada.")
        t.registrar("resultado", {"leituras": len(t.result.leituras),
                    "fontes": list(dict.fromkeys(d["fonte"] for d in t.result.evidencias)),
                    "evidencias": len(t.result.evidencias), "lacunas": t.result.lacunas},
                    estado="completed", resposta=True)
        dados["tarefa_22"] = t.model_dump()
        dados["auditoria_21"].setdefault("tarefas_a2a", []).append(t.model_dump())
    return encaminhar_22(Command(update=dados, goto=decisao.goto), "pesquisa")

def conferir_22(state):
    candidata = state["candidata_21"]
    proposta = sup21.ler_resposta(candidata.text)
    atual = turno(state["messages"])
    pergunta = normalizar_nome(atual[0].text)
    # Não aplicar o filtro de leis locais à cronologia declarada no CADPREV.
    local = re.search(r"\b(?:aposentadoria|pensao|taxa de administracao)\b", pergunta)
    norma = re.search(r"\b(?:atos?|leis?|normas?|legislacao|fundamento|regras?|requisitos?)\b", pergunta)
    if proposta and local and norma and not re.search(r"\b(?:historico|cadprev|draa)\b", pergunta):
        provas = [d for m in atual if isinstance(m, ToolMessage) for d in leituras_municipais_42(m)]
        segura = doc69.filtrar_atribuicoes(proposta, provas, referencias_municipais_42)
        evento = "referencia_sem_comprovacao" if segura != proposta else "ressalvas_agrupadas"
        segura = segura.model_copy(update={"limitacoes": doc69.condensar_limites(segura.limitacoes)})
        if segura != proposta:
            a = auditoria_do_turno_21(state)
            a["eventos"].append(sup21.evento("conferir_resposta", "conferir_resposta",
                                             evento, fontes=segura.fontes))
            nova = candidata.model_copy(update={"content": segura.model_dump_json()})
            comando = conferir_resposta_21({**state, "auditoria_21": a, "candidata_21": nova})
            return encaminhar_22(Command(update={"candidata_21": nova, **comando.update},
                                         goto=comando.goto), "correção")
    return encaminhar_22(conferir_resposta_21(state), "correção")

def reter_falha_22(state, config: RunnableConfig):
    t = tarefa_do_turno_22(state, config)
    a = auditoria_do_turno_21(state)
    a.setdefault("tarefas_a2a", []).append(t.model_dump())
    a.pop("aguarda", None)
    resposta = RespostaPrevidenciaria(regime="A esclarecer", assunto="Fontes e limites de aplicação",
        resposta="Não foi possível concluir a delegação normativa. A conclusão permanece pendente.",
        fontes=list(dict.fromkeys(d["fonte"] for d in t.result.evidencias)),
        limitacoes=t.result.lacunas)
    a.setdefault("inicial", resposta.model_dump())
    a["eventos"].append(sup21.evento("reter_falha", "conferir_resposta", "proposta", tarefa=t.task_id))
    return {"auditoria_21": a, "candidata_21": AIMessage(content=resposta.model_dump_json()),
            "correcao_21": {}, "pedido_48": None, "retornos_48": {}}
