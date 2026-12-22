"""Ferramentas de consulta ao acervo normativo do agente."""

from typing import Literal

from pydantic import BaseModel, Field

from .assunto_patronal import consulta_patronal
from .leitura_pdfs_ct import pesquisar_pdfs


class EntradaTexto(BaseModel):
    expressao: str = Field(description="Expressão literal ou cabeçalho, por exemplo Art. 1º.")
    ente: str = Field(default_factory=str, description="Distrito Federal, Ibaté/SP ou Piracicaba/SP, se informado.")
    ler_norma: bool = Field(default=False, description="Lê o PDF exato do ente e da norma. Expressão vazia lê os artigos até o limite de texto.")
    norma: str = Field(default_factory=str, description="Nome ou número/ano da norma, por exemplo Lei Orgânica ou LC 769/2008.")


def buscar_no_acervo_textual(expressao: str, ente: str = "", norma: str = "", ler_norma: bool = False) -> tuple[str, list[str]]:
    """Localiza expressões e artigos nos PDFs do DF, de Ibaté/SP e de Piracicaba/SP.
    Separe a expressão, o ente e a norma. Use uma string vazia para um filtro desconhecido.
    """
    if ler_norma:
        return pesquisar_pdfs(expressao, ente, norma, ler_norma=True)
    return pesquisar_pdfs(expressao, ente, norma)


class ReferenciaDeArtigo(BaseModel):
    norma: str = Field(description="Tipo, número e ano da norma pedida.")
    artigo: str = Field(description="Número do artigo dessa norma, como 5 ou 7-A.")


class EntradaVetorial(BaseModel):
    referencias_artigos: list[ReferenciaDeArtigo] = Field(default_factory=list, description=(
        "Pares de norma e artigo expressamente identificados. Para busca por assunto, envie []."
    ))
    pergunta: str = Field(description="Pergunta completa, com ente, grupo, período e assunto.")
    ente_da_norma: str = Field(default_factory=str, description=(
        "Preencha quando a pergunta exigir uma norma do próprio ente. Use Município/UF, "
        "Distrito Federal, Estado/UF (ex.: Estado/SP) ou União para lei federal. Para busca geral ou comparação, envie vazio."
    ))
    expressoes_pdf: list[str] = Field(default_factory=list, description=(
        "Em pedido de norma local, informe expressões literais curtas para os PDFs, uma por assunto. "
        "Ex.: contribuição patronal e taxa de administração. Para busca geral ou exclusiva no FAISS, envie []."
    ))
    objetivo: Literal["geral", "aliquota_patronal"] = Field(default="geral", description=(
        "Use aliquota_patronal para localizar por assunto a norma que fixa a contribuição do ente. "
        "Use geral para ler um ato específico ou pesquisar somente a base de cálculo."
    ))


def buscar_no_acervo_nacional(
    pergunta: str, ente_da_norma: str = "", expressoes_pdf: list[str] | None = None, objetivo: str = "geral",
    referencias_artigos: list[ReferenciaDeArtigo] | None = None,
) -> tuple[str, dict | list]:
    """Pesquisa leis e artigos do acervo nacional (FAISS) por assunto, inclusive legislação federal do RGPS.
    Recupere o texto legal para requisitos de benefícios, regras de transição da aposentadoria por idade e por pontos,
    e fundamentos legais de alíquotas. Para legislação federal use ente_da_norma="União".
    Se o usuário pede a lei do próprio ente, informe ente_da_norma e termos para a consulta_texto.
    """
    try:
        from .busca_por_assunto_cv import pesquisar_assunto_nacional
    except ImportError as erro:
        return f"Consulta incompleta. Confira as dependências da busca por assunto ({erro.name}).", []
    if objetivo == "aliquota_patronal":
        if not ente_da_norma.strip():
            return "Consulta incompleta. Identifique o ente para buscar a norma da alíquota patronal.", []
        pergunta, expressoes_pdf = consulta_patronal(pergunta, ente_da_norma, expressoes_pdf)
    refs = [(ref.norma, ref.artigo) for ref in (referencias_artigos or [])]
    texto, dados = pesquisar_assunto_nacional(pergunta, ente_da_norma, expressoes_pdf, referencias=refs)
    if objetivo == "aliquota_patronal" and isinstance(dados, dict):
        dados = {**dados, "consulta_por_assunto": pergunta}
    return texto, dados
