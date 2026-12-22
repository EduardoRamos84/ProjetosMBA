"""Bloco 40. Classificação estrita com um reparo limitado e diagnóstico sem conteúdo."""
import re

from pydantic import ValidationError
from .routing_35 import RoutingIntent
from .estabilidade_130 import limpo

# As chaves são mensagens fixas dos validadores do próprio contrato.
_REGRAS = {
    "Informe o assunto de forma concisa.": ("filter_topic", "Resuma o assunto e limite cada filtro a 600 caracteres."),
    "Identifique a operação de cálculo somente quando solicitada.":
        ("tipo_calculo", "Use tipo_calculo só com calcular. A consulta a um valor declarado não pede cálculo."),
    "Inconsistência entre intenções e pendência.":
        ("intents/pendencia", "Limite a 32 intenções. Se faltar contexto, indique a pendência adequada."),
    "Confira as obrigações da instrução.":
        ("exigencias", "Enumere até 32 obrigações. Uma intenção sem pendência exige ao menos uma."),
    "Identifique separadamente os requisitos.":
        ("exigencias/proposicao", "Use requisitos de 1 a 360 caracteres e proposição de até 600 ou nula."),
}

ORIENTACAO = """
Consulte valores declarados sem inventar cálculos. Use tipo_calculo nulo nas leituras.
Retome o ente só se for inequívoco. Pedido de histórico não se limita ao regime atual.
Se o grupo de servidores, o ente ou o exercício forem ambíguos, sinalize a pendência.
Perguntas sobre várias alíquotas devem enumerar as rubricas pedidas no tópico. Não
herde lei ou artigo de outra matéria. Mantenha os limites de fontes e a avaliação de risco.
"""


def diagnosticar(erro, esquema):
    """Só devolve nomes conhecidos, índices pequenos e categorias técnicas."""
    from .fidelidade_37 import Plano37
    if esquema is not Plano37 or not isinstance(erro, ValidationError):
        return [], ""
    nomes = set(Plano37.model_fields) | set(RoutingIntent.model_fields)
    falhas, instrucoes = [], []
    # A entrada é inspecionada em memória. Nem valor nem mensagem livre vão ao evento.
    erros = erro.errors(include_url=False)
    aceita = 0 < len(erros) <= 8
    for item in erros[:8]:
        caminho = [str(p) for p in item["loc"] if
                   (type(p) is int and 0 <= p <= 32) or p in nomes]
        tipo = item["type"]
        causa = (item.get("ctx") or {}).get("error")
        regra = _REGRAS.get(str(causa)) if type(causa) is ValueError else None
        if tipo == "value_error" and regra:
            campo, dica = regra
            dados = item.get("input")
            if isinstance(dados, dict):
                pedidos = dados.get("intents", [dados])
                if isinstance(pedidos, list) and any(isinstance(i, dict) and
                        i.get("action") in ("alterar", "excluir", "calcular") for i in pedidos):
                    aceita = False
                if campo == "exigencias/proposicao":
                    campo = "proposicao" if len(dados.get("proposicao") or "") > 600 else "exigencias"
                if campo == "intents/pendencia":
                    campo = "intents"
            if campo == "filter_topic" and isinstance(dados, dict):
                # Na validação do modelo inteiro, Pydantic pode apontar só para a intenção.
                campo = next((k for k in RoutingIntent.model_fields
                              if isinstance(item["input"].get(k), str) and len(item["input"][k]) > 600), campo)
            caminho.append(campo)
            instrucoes.append(dica)
        else:
            aceita = False
        falhas.append(dict(campo=".".join(caminho) or "plano", tipo=tipo if tipo in {
            "value_error", "literal_error", "missing", "extra_forbidden", "string_type",
            "list_type", "bool_type", "model_type", "json_invalid"} else "estrutura"))
    return falhas, " ".join(dict.fromkeys(instrucoes)) if aceita else ""


def esclarecer(texto, motivo, padrao):
    if motivo not in ("referencia", "ambiguidade", "periodo", "falha"):
        return padrao
    q = limpo(texto).strip(" .!?")
    if re.fullmatch(r"(?:e )?(?:(?:a|as) )?(?:aliquotas? )?(?:dos? )?servidores?", q):
        return "Você quer as alíquotas dos servidores ativos, dos aposentados, dos pensionistas ou dos três grupos? Informe também o ente e o exercício se mudaram."
    if re.fullmatch(r"(?:e )?(?:a )?(?:(?:aliquota|contribuicao) )?patronal", q):
        return "Para qual ente e exercício deseja consultar a contribuição patronal normal? Indique também se deseja a suplementar."
    if re.fullmatch(r"(?:qual (?:e )?)?(?:o )?historico do regime(?: previdenciario)? d[aeo] [a-z /'-]+", q):
        return "Confirme o nome do ente e a UF para consultar os períodos do histórico previdenciário."
    return padrao
