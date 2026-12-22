"""Reconhece a repetição de um PDF no caso de custeio já conferível em Piracicaba."""

import re
from decimal import Decimal

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from compartilhado.saida_estruturada import RespostaPrevidenciaria
from .fontes_draa_da_conversa import apoio_draa_anterior
from .historico_do_artigo import ALTERADORA, ENTE, LEI_BASE
from .leitura_pdfs_ct import blocos_do_pdf, normalizar
from .reutilizar_consulta_texto import chave_da_consulta, consultas_respondidas


# Delimite o pedido inteiro. Um segundo ente, outro artigo ou uma questão adicional
# devem continuar disponíveis para pesquisa. Data e percentuais vêm da pergunta.
DATA = r"\d{2}/\d{2}/\d{4}"
ARTIGO = r"(?:art\.?|artigo) 5[º°]? da (?:lc|lei complementar) 219/2008"
LOCAL = r"(?:em|de) piracicaba/sp"
REDACAO = re.compile(
    rf"(?:em (?P<antes>{DATA}),? )?qual (?:"
    rf"redacao do {ARTIGO} (?:estava vigente|vigorava) {LOCAL}|"
    rf"(?:era )?a redacao vigente do {ARTIGO} {LOCAL})"
    rf"(?: em (?P<depois>{DATA}))?"
)
PARCELAS = re.compile(
    r"(?:havia|existia) (?:algum |uma? )?(?:dispositivo|norma|lei)(?: vigente)? "
    r"(?:nessa data )?que (?:previsse|fixasse|estabelecesse) "
    r"(?P<ente>\d+(?:[.,]\d+)?)\s*% para o ente e "
    r"(?P<taxa>\d+(?:[.,]\d+)?)\s*% para a taxa de administracao"
)
FONTES = re.compile(r"(?:(?:cite|indique|informe) as (?:fontes|evidencias)(?: para cada conclusao)?"
                    r"(?: e (?:indique|explique) o que ficou sem comprovacao)?)?[.!]?")
ARTIGOS = ((LEI_BASE, 5), (ALTERADORA, 1), (ALTERADORA, 2))


def proposta_apos_repeticao(pedido, historico):
    if len(pedido.tool_calls) != 1 or pedido.tool_calls[0]["name"] != "consulta_texto" or pedido.invalid_tool_calls:
        return None
    inicio = next((i for i in range(len(historico) - 1, -1, -1) if isinstance(historico[i], HumanMessage)), None)
    if inicio is None:
        return None
    turno = historico[inicio:]
    partes = [parte.strip() for parte in normalizar(turno[0].text).split("?")]
    if len(partes) != 3 or not FONTES.fullmatch(partes[2]):
        return None
    redacao = REDACAO.fullmatch(partes[0])
    parcelas = PARCELAS.fullmatch(partes[1])
    if not redacao or not parcelas or len([data for data in redacao.groups() if data]) != 1:
        return None
    data = redacao["antes"] or redacao["depois"]

    concluidas = consultas_respondidas(turno, {"consulta_texto"})
    anterior = concluidas.get(chave_da_consulta(pedido.tool_calls[0]))
    if anterior is None:
        return None
    # Uma falha, uma leitura truncada ou uma fonte vetorial adicional exige
    # avaliação pelo fluxo normal, inclusive quando o último pedido é repetido.
    for item in turno:
        if not isinstance(item, ToolMessage):
            continue
        if item.status != "success" or item.text.startswith(("Consulta incompleta", "Limite de texto")):
            return None
        if item.name == "consulta_vetorial" and not (
                isinstance(item.artifact, dict) and item.artifact.get("sem_evidencia") is True
                and item.artifact.get("cobertura") and not item.artifact.get("fontes")):
            return None

    paginas = {fonte: corpo for resultado in concluidas.values()
               for fonte, _, corpo in blocos_do_pdf(resultado.text, resultado.artifact)}
    base = normalizar(" ".join(corpo for fonte, corpo in paginas.items()
                               if fonte.startswith(f"PDF [{ENTE}] {LEI_BASE}, art. 5, p. ")))
    if not all(trecho in base for trecho in ("dobro da contribuicao", "§ 1", "§ 2")):
        return None
    # A LC 435 que introduziu o art. 7º-A e o art. 7º da lei de origem também
    # apareceram na pesquisa validada. Se houver outro dispositivo, deixe o
    # modelo avaliar o que ele acrescenta antes de escolher as fontes finais.
    conhecidos = (*ARTIGOS, (LEI_BASE, 7), ("Lei complementar 435/2022", 2))
    prefixos = tuple(f"PDF [{ENTE}] {lei}, art. {numero}, p. " for lei, numero in conhecidos)
    if any(not f.startswith(prefixos) for f in paginas):
        return None
    fontes = []
    for norma, artigo in ARTIGOS:
        prefixo = f"PDF [{ENTE}] {norma}, art. {artigo}, p. "
        lidas = sorted(f for f in paginas if f.startswith(prefixo))
        if not lidas:
            return None
        fontes.extend(lidas)
    if not set(anterior.artifact).issubset(fontes):
        return None
    proposta = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
                                      resposta="", fontes=fontes, limitacoes=[])
    apoio = apoio_draa_anterior(historico, proposta)
    if not apoio or apoio.ente != ENTE or not apoio.referencia_envio.endswith("enviado em " + data):
        return None
    for recurso in ("DRAA_PLANO_CUSTEIO", "DRAA_BASE_CALCULO_ENTE"):
        if not any(f"/{recurso}?" in fonte for fonte in apoio.fontes):
            return None
    planos = [linha for linha in apoio.resumo.splitlines() if linha.startswith("Plano ") and "Norma declarada:" not in linha]
    for campo, rotulo in (("ente", "Ente Federativo"), ("taxa", "Taxa de Administração")):
        valores = re.findall(rf"^  Componente — {rotulo}: (\d+(?:,\d+)?)%$", apoio.resumo, re.M)
        esperado = Decimal(parcelas[campo].replace(",", "."))
        if not planos or len(valores) != len(planos) or any(Decimal(v.replace(",", ".")) != esperado for v in valores):
            return None
    return AIMessage(content=proposta.model_dump_json())
