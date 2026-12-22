"""Consulta temática da norma de custeio, sem pressupor a lei ou o percentual."""

from uuid import uuid4

from langchain_core.messages import AIMessage

from .leitura_pdfs_ct import normalizar


TERMOS_PDF = ("contribuição patronal", "cobertura do custo normal", "contribuição mensal compulsória")


def consulta_patronal(pergunta, ente, expressoes_pdf):
    tema = (f"{ente}. RPPS. Norma que fixa a alíquota patronal do ente federativo. "
            "Contribuição previdenciária a cargo do empregador público para cobertura do custo normal.")
    termos = list(expressoes_pdf or [])
    if termos:  # Uma lista vazia preserva a consulta exclusiva ao FAISS.
        presentes = {normalizar(termo.strip()) for termo in termos}
        termos.extend(termo for termo in TERMOS_PDF if normalizar(termo) not in presentes)
    return f"{tema} {pergunta}", termos


def pedir_busca_patronal(ente, pergunta, exercicio, expressoes_pdf):
    periodo = f" Exercício do DRAA: {exercicio}." if exercicio else ""
    filtros = {"pergunta": pergunta + periodo, "ente_da_norma": ente,
               "objetivo": "aliquota_patronal", "expressoes_pdf": expressoes_pdf}
    chamada = {"name": "consulta_vetorial", "args": filtros, "id": str(uuid4())}
    return AIMessage(content="", tool_calls=[chamada])
