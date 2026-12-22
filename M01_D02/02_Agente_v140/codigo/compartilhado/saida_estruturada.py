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
            "Resposta sustentada pelo contexto permitido, pelos retornos das "
            "ferramentas ou pelo histórico, conforme o pedido. Inclua os dados, "
            "os cálculos sustentados e sua explicação. Preserve as listas por plano."
        )
    )
    fontes: list[str] = Field(
        description=(
            "Referências efetivamente disponíveis no contexto ou nos retornos "
            "das ferramentas. Para o contexto, use Contexto [F1], por exemplo. "
            "Para PDF ou FAISS, copie o cabeçalho devolvido neste turno. "
            "O conferidor acrescenta os links registrados. Use lista vazia quando "
            "não houver fontes disponíveis."
        )
    )
    limitacoes: list[str] = Field(
        description=(
            "Informações ausentes, falhas de consulta e limites relevantes da "
            "conclusão. Use lista vazia quando não houver limitações identificadas."
        )
    )
