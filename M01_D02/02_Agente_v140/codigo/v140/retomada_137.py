"""Vínculo de pesquisa e seleção do histórico de delegações."""
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from copy import deepcopy
import re


def recuperar_plano(atual):
    """Só atravessar complementos concluídos no mesmo turno."""
    retornos=set()
    for m in reversed(atual):
        if isinstance(m,HumanMessage):
            return None
        if isinstance(m,ToolMessage):
            retornos.add((m.tool_call_id,m.name))
        if isinstance(m,AIMessage) and m.tool_calls:
            if any((x["id"],x["name"]) not in retornos for x in m.tool_calls):
                return None
            plano=m.response_metadata.get("pesquisa_geral_62")
            if plano:
                return deepcopy(plano) if isinstance(plano,dict) else None
            if not m.response_metadata.get("complemento_35"):
                return None


def selecionar(campo,ns,auxiliar=False):
    """Respeitar o filtro manual e, em branco, o último painel da sessão."""
    opcoes=([("nome_prazos_AUX_40","VERSAO_PRAZOS_AUX_40"),
             ("nome_fidelidade_AUX_40","VERSAO_FIDELIDADE_AUX_40"),
             ("nome_trace_AUX_40","VERSAO_TRACE_AUX_40"),("nome_lab40","")]
            if auxiliar else [("nome_trace_40","VERSAO_TRACE_40"),("NOME_CONVERSA_40","")])
    for nome,ver in opcoes:
        previa=str(ns.get(nome) or "").strip()
        if previa and (not campo.strip() or campo.strip()==previa):
            versao=ns.get(ver,"v140")
            if not re.fullmatch(r"v[0-9]+",versao):
                raise ValueError("Confira a versão selecionada para a consulta.")
            return versao,previa
    return "v140",campo.strip() or "perguntas_v140_40_1"
