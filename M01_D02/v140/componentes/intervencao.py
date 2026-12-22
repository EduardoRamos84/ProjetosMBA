"""Definições da 25A à 25D para a montagem independente do Bloco 26."""

from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal, TypedDict
from langgraph.types import Command, interrupt

class Pedido25(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    tipo: Literal["autorizacao_25"] = "autorizacao_25"
    caso: str = Field(min_length=1)
    etapa: Literal["arbitragem", "conferência", "demonstração"]
    pergunta: str
    motivo: str
    proposta: str = Field(min_length=1)
    fontes: list[str]
    evidencias: list[str]
    alternativas: list[str]
    limite: str

class Decisao25(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    pedido: str
    acao: Literal["aprovar", "rejeitar", "editar"]
    texto: str = ""
    fonte: str = ""

class Estado25(Estado24):
    pedido_revisao_25: dict

def chave_pedido_25(pedido):
    # Vincula a escolha a esta pergunta, proposta e conjunto de evidências.
    return sha256(pedido.model_dump_json().encode()).hexdigest()

def redacao_segura_25(texto):
    # A edição pode solicitar verificação. Uma nova afirmação factual exige nova pesquisa.
    return bool(re.fullmatch(
        r"(?:solicito|peço) (?:conferir|verificar|revisar) "
        r"(?:a vigência|a composição|a base de cálculo|a data|os valores)"
        r"(?: da norma| do DRAA| do documento| da fonte selecionada)?[.]?", texto, re.I))

def validar_decisao_25(pedido, valor):
    d = Decisao25.model_validate(valor)
    if d.pedido != chave_pedido_25(pedido):
        raise ValueError("A decisão pertence a outra revisão.")
    if d.acao == "editar":
        if (d.texto not in pedido.alternativas and not redacao_segura_25(d.texto)) or d.fonte not in pedido.fontes:
            raise ValueError("Use uma redação e uma fonte exibidas nesta revisão.")
    elif d.texto or d.fonte:
        raise ValueError("Texto e fonte só podem acompanhar uma edição.")
    return d

def montar_pedido_25(caso, etapa, pergunta, motivo, fontes, evidencias, proposta, limite):
    fontes = list(dict.fromkeys(str(f) for f in fontes if f))
    return Pedido25(**omitir_cpf(dict(
        caso=caso, etapa=etapa, pergunta=pergunta, motivo=motivo, proposta=proposta,
        fontes=fontes, evidencias=evidencias, limite=limite,
        alternativas=[
            "A comprovação é insuficiente. Solicito conferência do documento original.",
            "Mantenho o ponto em aberto até a conferência das fontes indicadas."
        ])))

def pedir_25(pausa):
    """A entrada ocorre fora do grafo, após a gravação do checkpoint."""
    p = Pedido25.model_validate(pausa)
    print("\n=== HUMAN-IN-THE-LOOP ·", p.etapa, "===")
    print("Pergunta ·", p.pergunta, "\nMotivo ·", p.motivo)
    for trecho in p.evidencias:
        print("Evidência ·", trecho)
    for i, fonte in enumerate(p.fontes, 1):
        print(f"Fonte {i} · {fonte}")
    print("Proposta em revisão ·", p.proposta, "\nLimite ·", p.limite)
    print("DECISÃO · escolha o que fazer com a proposta")
    opcoes = {"1":"aprovar", "2":"rejeitar", "3":"editar", "4":"pausar"}
    while True:
        print("\n[1] Aprovar a proposta   [2] Rejeitar   [3] Editar com fonte   [4] Pausar")
        valor = input("Sua decisão · ").strip().lower()
        acao = opcoes.get(valor, valor)
        if acao in ("pausar", "sair"):
            return None
        if acao not in ("aprovar", "rejeitar", "editar"):
            print("Escolha 1, 2, 3 ou 4. Nenhuma decisão foi registrada.")
            continue
        dados = dict(pedido=chave_pedido_25(p), acao=acao)
        if acao == "editar":
            if not p.fontes:
                print("Edição indisponível sem fonte verificável. Escolha outra ação.")
                continue
            textos = {str(i):t for i,t in enumerate(p.alternativas, 1)}
            fontes = {str(i):f for i,f in enumerate(p.fontes, 1)}
            print("EDIÇÃO · 1 de 2 · escolha a redação. Digite voltar para rever a decisão ou 4 para pausar.")
            for i, texto in textos.items():
                print(f"Redação {i} · {texto}")
            print("Ou escreva um pedido de conferência, como ‘Solicito verificar a vigência da norma.’")
            while True:
                red = input("Redação [1, 2 ou pedido de conferência] · ").strip()
                if red.casefold() in {"pausar","sair","4"}:
                    return None
                if red.casefold()=="voltar" or red in textos or red in p.alternativas or redacao_segura_25(red):
                    break
                print("Redação inválida. Escolha 1 ou 2 ou escreva um pedido de conferência permitido.")
            if red.casefold()=="voltar":
                continue
            print("EDIÇÃO · 2 de 2 · selecione o documento. Para pausar, digite sair.")
            for i, fonte in fontes.items():
                print(f"Fonte {i} · {fonte}")
            while True:
                ref = input("Número da fonte ou voltar · ").strip().casefold()
                if ref in {"sair","pausar"}:
                    return None
                if ref == "voltar" or ref in fontes:
                    break
                print("Fonte inválida. Escolha um número exibido · " + ", ".join(fontes))
            if ref == "voltar":
                continue
            dados.update(texto=textos.get(red, red), fonte=fontes[ref])
        try:
            return validar_decisao_25(p, dados).model_dump()
        except ValueError:
            print("A decisão não corresponde ao pedido de revisão. Nenhuma decisão foi gravada.")

def decidir_25(p, valor):
    d = validar_decisao_25(p, valor)
    if d.acao == "rejeitar":
        efeito = "Proposta rejeitada. Conclusão contestada retida."
    elif d.acao == "editar":
        efeito = d.texto + " Fonte para revisão · " + d.fonte
    else:
        efeito = p.proposta
    return dict(pedido=p.model_dump(), decisao=d.model_dump(), efeito=efeito,
                registrado_em=datetime.now(timezone.utc).isoformat())

def autorizar_25(p):
    # Ao retomar, o LangGraph recomeça o nó. Antes de interrupt não há escrita nem consulta.
    valor = interrupt(p.model_dump())
    return decidir_25(p, valor)

def revisar_arbitragem_25(state):
    caso = state["caso"]
    avaliacao=state.get("consenso_36") or {}
    if avaliacao.get("criterio")=="suficiencia" and not state["conflitos"]:
        from v140.consenso_36 import resumo
        linhas=[l for l in resumo(avaliacao) if " · entrada " not in l]
        p=montar_pedido_25(caso["task_id"],"conferência",caso["pergunta"],
            avaliacao.get("motivo") or "A suficiência das evidências requer revisão.",
            [f["origem"] for f in caso["fontes"].values()],linhas,
            "Conservar a ressalva e solicitar a conferência da evidência.",
            "A autorização mantém a conclusão sem prova em aberto.")
        item=autorizar_25(p)
        return {"revisao":{"acao":item["decisao"]["acao"],"texto":item["efeito"],"intervencao_25":item}}
    p = montar_pedido_25(caso["task_id"], "arbitragem", caso["pergunta"],
        f"Conflito sem solução ou confiança inferior a {LIMIAR_ARBITRO_19:.0%}.",
        [v["origem"] for v in caso["fontes"].values()],
        linhas_do_arbitro_19(state["arbitragem"]) or [d["proposicao"] for d in (state.get("consenso_36") or {}).get("debates",[])],
        "Relatar a divergência e preservar a ressalva até confirmar a fonte.",
        "A autorização não confirma nenhum dos valores em disputa.")
    item = autorizar_25(p)
    return {"revisao": {"acao":item["decisao"]["acao"], "texto":item["efeito"],
                        "intervencao_25":item}}

def conferir_25(state):
    comando = conferir_22(state)
    dados = dict(comando.update or {})
    a = dados["auditoria_21"]
    # Identificar decisões deste turno pelo retorno da cooperação, sem herdar o turno anterior.
    anteriores = [e["data_payload"].get("revisao") for e in a["eventos"]
                  if e["sender_id"] == "cooperar" and e["message_type"] == "retorno"]
    a["intervencoes_25"] = [d["intervencao_25"] for d in anteriores
                             if isinstance(d, dict) and d.get("intervencao_25")]
    dados["pedido_revisao_25"] = {}
    if comando.goto != "revisao_humana_21":
        return Command(update=dados, goto=comando.goto)
    # O controle de custeio já apurou a divergência por plano, envio e exercício.
    plano_ok = any(c["resultado"] == "confere" for c in a["contas"])
    proposta = ("Liberar somente os planos conferidos e ressalvar a divergência." if plano_ok
                else "Informar a divergência e reter todos os totais não conferidos.")
    p = montar_pedido_25(a["id"], "conferência", a["pergunta"], "Composição declarada divergente.",
        [c["origem"] for c in a["contas"]], [sup21.descrever_conta(c) for c in a["contas"]],
        proposta, "Nenhuma decisão libera uma soma divergente ou inválida.")
    dados["pedido_revisao_25"] = p.model_dump()
    a["eventos"].append(sup21.evento("conferir_resposta", "autorizar_entrega", "solicitacao", pedido=p.model_dump()))
    return Command(update=dados, goto="autorizar_entrega")

def revisar_conta_25(state):
    p = Pedido25.model_validate(state["pedido_revisao_25"])
    item = autorizar_25(p)
    a = auditoria_do_turno_21(state)
    a["revisao_humana"] = item["decisao"]
    a.setdefault("intervencoes_25", []).append(item)
    a["eventos"].append(sup21.evento("autorizar_entrega", "entregar", "decisao", **item))
    return {"auditoria_21": a, "pedido_revisao_25": {}}

def entregar_25(state):
    # O resultado passa primeiro pelos mesmos controles da 24H.
    resultado = entregar_24(state)
    a = resultado["auditoria_21"]
    itens = a.get("intervencoes_25", [])
    if not itens:
        return resultado
    obj = RespostaPrevidenciaria.model_validate(a["final"])
    for item in itens:
        p = Pedido25.model_validate(item["pedido"])
        d = validar_decisao_25(p, item["decisao"])
        if decidir_25(p, d.model_dump())["efeito"] != item["efeito"]:
            raise ValueError("Efeito incompatível com a decisão registrada.")
    rejeitada = any(i["decisao"]["acao"] == "rejeitar" for i in itens)
    arbitragem = any(i["pedido"]["etapa"] == "arbitragem" for i in itens)
    if rejeitada or arbitragem:
        # Uma correção posterior da equipe não pode reintroduzir o ponto contestado.
        a["status"] = "retida"
        obj = obj.model_copy(update={
            "resposta": ("Proposta rejeitada na revisão humana." if rejeitada else
                         "As fontes divergem. A conclusão contestada permanece retida."),
            "limitacoes": sup21.unicos(obj.limitacoes + ["A divergência requer conferência documental."])})
    notas = ["Revisão humana · " + i["decisao"]["acao"] + " · " + i["efeito"] for i in itens]
    if rejeitada:
        notas = ["Revisão humana · a rejeição prevaleceu sobre qualquer proposta de liberação."]
    obj = obj.model_copy(update={"limitacoes":sup21.unicos(obj.limitacoes + notas)})
    msg = resultado["messages"][-1].model_copy(update={"content":obj.model_dump_json()})
    a.update(final=obj.model_dump(), alterada=obj.model_dump() != a["inicial"])
    a["eventos"][-1]["data_payload"].update(status=a["status"], fontes=obj.fontes,
                                           alterada=a["alterada"], revisoes_humanas=len(itens))
    validar_entrega_24(a, msg)
    resultado["messages"] = [msg]
    return resultado

extensoes_95.update(pedir_25=pedir_25, revisar_arbitragem_25=revisar_arbitragem_25)
ETAPAS_24["autorizar_entrega"] = ("Supervisor", "Conferindo a autorização de entrega.")

def construir_atendimento_25(*, entrada_fila=None):
    g = StateGraph(Estado25)
    supervisor, cadastro = "supervisionar_atendimento", "equipe_cadastral"
    descobrir, conferir = "descobrir_capacidade", "conferir_resposta"
    rotas = (cadastro, descobrir, "cooperar", conferir)
    g.add_node(supervisor, supervisionar_24, destinations=("triagem_previdenciaria", *rotas))
    g.add_node("triagem_previdenciaria", triar_24, destinations=rotas)
    if entrada_fila is None:
        g.add_edge(START, supervisor)
    else:
        g.add_node("conferir_entrada_26", entrada_fila)
        g.add_edge(START, "conferir_entrada_26")
        g.add_edge("conferir_entrada_26", supervisor)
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
    g.add_node(conferir, conferir_25, destinations=(cadastro, descobrir, "autorizar_entrega", "entregar"))
    g.add_node("autorizar_entrega", revisar_conta_25)
    g.add_edge("autorizar_entrega", "entregar")
    g.add_node("entregar", entregar_25)
    g.add_edge("entregar", END)
    return g
