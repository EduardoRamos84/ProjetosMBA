"""Esquema da resposta final do agente previdenciário."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RespostaPrevidenciaria(BaseModel):
    """Classificação do pedido, resposta, fontes e limitações do turno."""

    model_config = ConfigDict(extra="forbid")

    regime: Literal[
        "RGPS", "RPPS", "RPC",
        "RGPS e RPPS", "RGPS e RPC", "RPPS e RPC", "RGPS, RPPS e RPC",
        "Fundamentos gerais", "A esclarecer", "Não se aplica",
    ] = Field(description="Regime ou combinação de regimes pertinente ao pedido.")
    assunto: Literal[
        "Conceito e finalidade do regime", "Fundamentos da Previdência Social",
        "Vinculação e público protegido", "Organização, gestão e fiscalização",
        "Benefícios e requisitos", "Custeio e contribuições", "Direitos e deveres",
        "Fontes e limites de aplicação", "Histórico da sessão", "Fora do escopo",
        "A esclarecer", "Identificação do ente", "Certificado de Regularidade Previdenciária",
        "Histórico do regime previdenciário",
    ] = Field(description="Tema principal da pergunta previdenciária.")
    resposta: str = Field(
        description=(
            "Use evidências obtidas pelas ferramentas para afirmações factuais. "
            "Use o histórico para a memória da conversa e para entender referências. "
            "Inclua cálculos sustentados e preserve as listas por plano."
        )
    )
    fontes: list[str] = Field(
        description=(
            "Copie as referências das leituras realizadas. Para PDF ou FAISS, use o "
            "cabeçalho devolvido pela ferramenta. Nunca cite instruções ou exemplos. "
            "Devolva lista vazia quando não houver leituras que sustentem a resposta."
        )
    )
    limitacoes: list[str] = Field(
        description=(
            "Informações ausentes, falhas de consulta e limites relevantes da "
            "conclusão. Use lista vazia quando não houver limitações identificadas."
        )
    )
