"""Prepara a leitura do artigo que o DRAA exibiu no turno anterior."""

import re
from decimal import Decimal
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ..cadprev.calculo_patronal import quadro_da_conversa, valores_por_plano
from .leitura_pdfs_ct import PEDIDO_ARTIGO, normalizar
from .assunto_patronal import pedir_busca_patronal


# Reconheça um pedido de fundamento do quadro atual. O restante da pergunta
# precisa tratar desse total. Outro assunto, fonte ou ente segue para o modelo.
FUNDAMENTO = r"(?:lei|norma|legislacao|artigo|dispositivo|amparo legal|base (?:legal|juridica)|fundamento(?: legal| juridico)?)"
VALOR = (r"(?:(?:o|a|[dn]?ess[ea]|d?est[ea]|do|da) )?"
         r"(?:total|percentual|aliquota|contribuicao)(?: patronal| do ente)?(?: anterior| declarado| informad[oa])?")
PEDIDO = re.compile(
    rf"(?:e )?(?:(?:em )?(?:qual|que)(?: e)?|cite|indique|informe|mostre)"
    rf" (?:a |o )?{FUNDAMENTO}(?: (?:que )?(?:fundamenta|sustenta|embasa|ampara|preve|fixa|estabelece|define|regulamenta|se baseia))?"
    rf"(?: (?:para )?{VALOR})?"
)
# O formato é o de descrever_base_do_ente. A data aqui pertence à norma,
# não ao exercício consultado. Um número sem ano precisa dessa data.
REFERENCIA = re.compile(
    r"^  Plano [^\n]+?\. Norma declarada: (?P<tipo>[^,\n]+), nº (?P<numero>\d+(?:\.\d{3})*)"
    r"(?:/(?P<ano_numero>\d{4}))?, data (?P<data>[^,\n]+), dispositivo: (?P<dispositivo>[^\n]+)\.$",
    re.MULTILINE,
)


PERCENTUAL_RETOMADO = re.compile(r"\b(?:esses?|estes?|essas?|estas?)\s+(\d+(?:[,.]\d+)?)\s*%")
VALORES_POR_PLANO = re.compile(
    r"\b(?:percentuais|aliquotas|totais|parcelas)(?: patronais| do ente)? "
    r"(?:de cada plano|em cada plano|por plano|(?:dos |nos |de ambos os )"
    r"(?:dois |diferentes )?planos)\b"
)
# Na continuação por plano, separe o pedido jurídico das instruções de busca
# e apresentação. Uma restrição de fonte ou uma nova pergunta conserva sua rota.
DATA_ENVIO = r"na data (?:des[st]e envio|do envio(?: do draa)?)"
PEDIDO_POR_PLANO = re.compile(
    rf"(?:{DATA_ENVIO},? )?(?:qual|quais)(?: e| sao)? (?:a |as |o |os )?(?:leis?|normas?|dispositivos?) "
    r"(?:que )?(?:fundament\w*|fix\w*|sustent\w*|estabelec\w*|ampar\w*) "
    rf"(?:os |as |esses |essas )?{VALORES_POR_PLANO.pattern}(?: (?:no draa|{DATA_ENVIO}))?"
)
ORIENTACAO = re.compile(
    r"(?:confira|consulte|verifique) (?:o artigo indicado|os artigos indicados|os dispositivos indicados) no draa|"
    r"(?:procure|busque|pesquise)(?: tambem)? (?:pelo|por) assunto(?: no faiss)?|"
    r"(?:explique|indique|distinga) quais percentuais (?:o texto da norma|a lei) comprova,? "
    r"quais constam do draa(?: e o que ficou pendente)?|(?:cite|indique) as fontes"
)


def retoma_fundamento(pergunta, ente, ano, quadro=""):
    frase = normalizar(pergunta).strip(" ?!.")
    # “Esses 22%” só pode ocupar o lugar de “esse total” se o valor já
    # apareceu como total patronal em cada plano do quadro mostrado.
    mencao = PERCENTUAL_RETOMADO.search(frase)
    if mencao:
        valor = Decimal(mencao[1].replace(",", "."))
        planos = valores_por_plano(quadro)
        if not planos or any(p.get("Alíquota patronal total") != valor for p in planos.values()):
            return False
        frase = frase[:mencao.start()] + "esse total" + frase[mencao.end():]
    nome = re.escape(normalizar(ente["municipio"]))
    uf = re.escape(ente["uf"].lower())
    lugar = rf"{nome}(?:\s*/\s*{uf})?"
    if uf == "df":
        lugar += "|df"
    # Retire só as menções que confirmam o ente e o exercício exibidos.
    # Por exemplo, “em 2025” continua na frase se o quadro é de 2026.
    frase = re.sub(rf"\b(?:do|da|de|no|na|em) (?:{lugar})(?=[ ?.!,;]|$)", "", frase)
    frase = re.sub(rf"\b(?:em|para|de|no exercicio de|no ano de) {ano}\b", "", frase)
    frase = " ".join(frase.split())
    if PEDIDO.fullmatch(frase):
        return True
    principal, _, restante = frase.partition("?")
    if not PEDIDO_POR_PLANO.fullmatch(principal.strip()):
        return False
    orientacoes = re.split(r"[.;!?]+|\s+e\s+(?=procure|busque|pesquise|confira|verifique|indique|cite|explique)", restante)
    return all(ORIENTACAO.fullmatch(item.strip()) for item in orientacoes if item.strip())


def buscar_artigo_declarado(mensagens):
    # O agente devolve o quadro pronto na AIMessage logo após a ToolMessage.
    # Uma resposta intermediária, outra pergunta ou uma falha encerra a retomada.
    if (len(mensagens) < 4 or not isinstance(mensagens[-1], HumanMessage)
            or not isinstance(mensagens[-2], AIMessage) or not isinstance(mensagens[-3], ToolMessage)
            or mensagens[-3].name not in {"consulta_api_cadprev", "consulta_csv_cadprev"}
            or mensagens[-2].text != mensagens[-3].text):
        return None
    quadro = quadro_da_conversa(mensagens)
    if not quadro:
        return None
    ente, texto = quadro
    exercicios = set(re.findall(r"^Exercício (?:consultado|do DRAA): (\d{4})\.", texto, re.MULTILINE))
    if len(exercicios) != 1 or not re.search(r"^  Alíquota patronal total: \d+(?:,\d+)?%", texto, re.M):
        return None
    exercicio = exercicios.pop()
    if not retoma_fundamento(mensagens[-1].text, ente, exercicio, texto):
        return None

    # Se a pergunta não nomeia o total, confira se a pergunta anterior era
    # patronal antes de interpretar, por exemplo, “qual é a lei?”.
    pergunta = normalizar(mensagens[-1].text)
    anterior = next((normalizar(m.text) for m in reversed(mensagens[:-1]) if isinstance(m, HumanMessage)), "")
    quadro_patronal = re.search(r"\b(?:patronal|do ente)\b", anterior)
    if "patronal" not in pergunta and not quadro_patronal:
        if "total" not in pergunta or re.search(r"\b(?:ativos|aposentados|pensionistas|servidores)\b", anterior):
            return None

    return pedir_artigos_do_quadro(ente, texto, exercicio, mensagens[-1].text)


def pedir_artigos_do_quadro(ente, texto, exercicio, pergunta):
    """Lê os dispositivos declarados para a base. Sem dispositivo, busca o custeio por assunto."""
    alvo = f"{ente['municipio']}/{ente['uf']}" if ente["uf"] != "DF" else ente["municipio"]
    chamadas = {}
    for ref in REFERENCIA.finditer(texto):
        # A consulta por artigo lê o dispositivo inteiro, inclusive um inciso
        # ou parágrafo indicado após a vírgula na declaração.
        cabecalho = re.split(r"\s*(?:,\s*(?=inciso|parágrafo|alínea|§)|(?=§))",
                             ref["dispositivo"], maxsplit=1, flags=re.I)[0].strip()
        artigo = PEDIDO_ARTIGO.fullmatch(cabecalho)
        data = re.fullmatch(r"\d{2}/\d{2}/(\d{4})", ref["data"])
        ano = ref["ano_numero"] or (data[1] if data else "")
        if not artigo or not ano or (data and data[1] != ano) or normalizar(ref["tipo"]) == "nao informado":
            continue
        tipo = "LC" if normalizar(ref["tipo"]) in {"lc", "lei complementar"} else ref["tipo"]
        numero = ref["numero"].replace(".", "")
        norma = f"{tipo} {numero}/{ano}"
        expressao = f"Art. {artigo[1].upper().replace('‑', '-')}."
        # Dois planos podem declarar o mesmo artigo, ou normas diferentes.
        chave = (normalizar(norma), expressao)
        if chave not in chamadas:
            filtros = {"ente": alvo, "norma": norma, "expressao": expressao}
            chamadas[chave] = {"name": "consulta_texto", "args": filtros, "id": str(uuid4())}

    if chamadas:
        return AIMessage(content="", tool_calls=list(chamadas.values()), response_metadata={"artigo_do_draa": True,
                         "exercicio_da_busca": f"Exercício do DRAA: {exercicio}."})
    # O dispositivo pode ser só um número, ou o envio pode omitir a norma.
    # A pergunta pede o fundamento do custeio e o quadro já identificou o ente.
    return pedir_busca_patronal(alvo, pergunta, exercicio, ["contribuição patronal"])
