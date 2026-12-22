"""Ferramenta que o agente chama para consultar a API CADPREV."""

import re
from typing import Annotated, Literal

from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.prebuilt import InjectedState
from pydantic import Field
from compartilhado.saida_estruturada import RespostaPrevidenciaria

from ..identificacao_municipio.consulta_id_ente_ibge import normalizar_nome
from ..identificacao_municipio.identificar_municipio import cadastro_da_sessao, resolver_ente
from .consulta_aliquotas import consultar_aliquotas
from .consulta_crp import consultar_crp
from .consulta_regime import consultar_regime
from .draa_no_agente import consultar_draa_na_sessao
from .referencia_da_taxa import pedido_da_ferramenta, retorno_da_conferencia


def buscar_na_api_cadprev(
    tipo_consulta: Literal["crp", "regime", "aliquotas", "draa"],
    ente: str,
    uf: str,
    mensagens: Annotated[list[BaseMessage], InjectedState("messages")],
    categoria: str = Field(default_factory=str),
    data_referencia: str = Field(default_factory=str),
    exercicio: int = Field(default_factory=int),
    fonte_draa: Literal["automatica", "api", "comparar"] = Field(default_factory=lambda: "automatica"),
    atualizar: bool = Field(default_factory=bool),
) -> tuple[str, dict]:
    """Consulta CRP, regime, DRAA anual ("draa") ou alíquota cadastrada em dia específico ("aliquotas").

    Para o DF, envie ente="Distrito Federal" e uf="DF". Quando a UF for
    desconhecida, envie uf="". Para retomar o ente da sessão, envie ente e uf vazios.
    "draa": para percentuais civis em geral, atuais, sem ano ou por exercício. exercicio=0
    usa o ano do computador. Em continuação, passe o ano retomado. "Patronal", "do ente"
    ou "dos servidores" sem detalhamento usa Todas. Para parcela do ente, taxa e total patronal use Ente.
    Para esses componentes junto com alíquotas de segurados use Todas. Restrição expressa permite Ente, Ativos, Aposentados
    ou Pensionistas. Para o par, use "Aposentados e pensionistas". data_referencia vazia. fonte_draa="automatica" por padrão, "api" para somente API e "comparar" para API e CSV.
    Para somente CSV, use a ferramenta consulta_csv_cadprev. atualizar=True apenas quando o usuário pedir nova leitura das fontes.
    "aliquotas": consulta histórica por dia, com categoria e data_referencia. Para CRP
    e regime use categoria e data vazias. Na consulta histórica também pode pedir comparação ou somente API.
    Para CRP e regime use fonte_draa="automatica".
    """
    # Nó de ferramentas — Trecho 2 — Receber o pedido de conferência pela API
    # O nó model identifica a conferência nos metadados da chamada. A ferramenta
    # usa o ente e o envio daquele quadro para conferir a citação por plano.
    conferencia = pedido_da_ferramenta(mensagens, "consulta_api_cadprev")
    if conferencia:
        escopo = {**conferencia["quadro"], "alvo": conferencia["alvo"], "pendentes": conferencia["pendentes"]}
        return retorno_da_conferencia(escopo, "API")
    pedido = {"ferramenta": "consulta_api_cadprev", "tipo_consulta": tipo_consulta}
    # O grafo usa esses filtros para retomar a consulta se o IBGE pedir a UF.
    if tipo_consulta == "aliquotas":
        pedido.update(categoria=categoria, data_referencia=data_referencia, fonte_draa=fonte_draa)
    elif tipo_consulta == "draa":
        pedido.update(categoria=categoria or "Todas", exercicio=exercicio,
                      fonte_draa=fonte_draa, atualizar=atualizar)
    pergunta = next(m.text for m in reversed(mensagens) if isinstance(m, HumanMessage))
    # Uma continuação sem nome de ente usa exclusivamente o cadastro da sessão.
    if re.fullmatch(r"(?:e )?(?:o )?(?:crp|historico(?: de regimes?)?)"
                    r"(?: (?:desse|deste|do) (?:municipio|ente))?[\s?!.]*", normalizar_nome(pergunta)):
        ente, uf = "", ""
    if ente.strip():
        turno, cadastro = resolver_ente(ente, uf, mensagens)
        if not cadastro.get("ente"):
            return turno.model_dump_json(), {**cadastro, **pedido}
    else:
        cadastro = cadastro_da_sessao(mensagens)
    if not cadastro.get("ente"):
        nome, assunto = {
            "crp": ("o CRP", "Certificado de Regularidade Previdenciária"),
            "regime": ("o histórico de regimes", "Histórico do regime previdenciário"),
            "aliquotas": ("as alíquotas", "Custeio e contribuições"),
            "draa": ("o DRAA", "Custeio e contribuições"),
        }[tipo_consulta]
        opcoes = " ou ".join(f"{e['municipio']}/{e['uf']}" for e in cadastro.get("opcoes", []))
        turno = RespostaPrevidenciaria(regime="A esclarecer", assunto=assunto,
                                       resposta=f"De qual ente deseja consultar {nome}{': ' + opcoes if opcoes else ''}?",
                                       fontes=cadastro.get("fontes", []), limitacoes=[])
        return turno.model_dump_json(), {**cadastro, **pedido}

    # Com o ente confirmado, cada módulo consulta seu próprio recurso do CADPREV.
    # Um novo assunto usa as fontes de identificação do ente e as de seu próprio recurso.
    cadastro = {"ente": cadastro["ente"], "opcoes": [], "fontes": [
        f for f in cadastro["fontes"] if f.startswith(("IBGE — ", "SICONFI — "))]}
    if tipo_consulta == "draa":
        resposta, cadastro = consultar_draa_na_sessao(
            cadastro, mensagens, exercicio, categoria, fonte_draa, atualizar)
    elif tipo_consulta == "aliquotas":
        resposta, cadastro = consultar_aliquotas(cadastro, categoria, data_referencia)
        if fonte_draa == "comparar" and "consulta_dia" in cadastro:
            cadastro["proxima_csv"] = cadastro["consulta_dia"]
        elif fonte_draa == "api":
            cadastro.pop("proxima_csv", None)
    elif tipo_consulta == "crp":
        resposta, cadastro = consultar_crp(cadastro)
    else:
        resposta, cadastro = consultar_regime(cadastro)
    return resposta, {**cadastro, **pedido}
