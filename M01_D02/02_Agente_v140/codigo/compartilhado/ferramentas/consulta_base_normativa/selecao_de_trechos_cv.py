"""Seleciona os trechos que melhor fundamentam a resposta entre os candidatos do FAISS."""

import json

from compartilhado.callbacks_do_agente import registrar_uso_vetorial
from openai import OpenAI
from pydantic import BaseModel

MODELO_SELETOR = "gpt-6-luna"
TOTAL_TRECHOS_SELECIONADOS = 3  # Limite de trechos entregues ao agente.

INSTRUCAO = """Selecione até {quantidade} trechos que fundamentem a pergunta, inclusive em parte.
Confira o ente, a jurisdição e a norma na origem de cada candidato. Dê prioridade às fontes do ente solicitado e às normas gerais pertinentes. Explicite quando um candidato trata de outro ente.
Leia a pergunta e o texto integral de cada candidato. Identifique a regra ou informação procurada e o grupo a que se aplica.
Para perguntas de custeio ou desconto, examine em conjunto:
1. Quem deve a contribuição mencionada: segurado, ente ou outra pessoa.
2. Qual grupo a regra abrange: ativos, inativos, pensionistas, carreira ou regime específico.
3. Qual informação foi solicitada. Para identificar a natureza do desconto, procure o
   trecho que identifica a contribuição no regime e no grupo indicados. Para saber o
   percentual, procure a alíquota atribuída a esse grupo e sua base de incidência.
   Diferencie uma alíquota de percentuais que se referem a multa, repasse ou outra obrigação.

Quando houver uma condição de data, compare a data do evento da pergunta com o limite
do mesmo evento no trecho. Salvo ressalva expressa, “até” e “a partir de” incluem o dia
indicado, enquanto “antes de” e “após” o excluem. Na justificativa, aplique a condição
à pessoa e à data da pergunta e diga qual regra o trecho estabelece para esse grupo.
Quando o trecho remeter a outra tabela, identifique de quem são as faixas ou alíquotas
adotadas. Se os valores numéricos estiverem ausentes, limite a ressalva aos valores.
Antes de devolver o motivo, confira se a ressalva é compatível com o enquadramento
que você acabou de afirmar. Se também houver regra patronal, identifique-a em separado.
Ao justificar uma escolha, preserve o evento que o próprio trecho usa como marco
temporal (por exemplo, ingresso, publicação ou início de vigência). Só atribua uma
data ao evento se o trecho fizer essa associação. A data no nome de um ato, por si
só, não estabelece a data de publicação ou de início de vigência.

Para outros assuntos, considere o direito, dever ou procedimento pedido, as condições
e o público abrangido. Evite generalizar uma regra de carreira ou usar um percentual
que trate de outra obrigação.

Ordene as escolhas pela contribuição de cada trecho à resposta. Em primeiro lugar,
ponha o que responde mais diretamente à pergunta para o grupo e as condições informados.
Se a pergunta tiver duas partes, considere quantas delas o trecho fundamenta para esse caso.
Use IDs distintos. Se só um ou dois trechos fundamentam o pedido, devolva apenas esses IDs.
Se nenhum apresentar evidência aplicável, devolva escolhas=[]. Semelhança de assunto
ou de percentual, sozinha, não basta. Um contraste cabe quando a pergunta pede comparação.
Para cada escolha, explique em português em uma ou duas frases que informação o trecho
oferece e qual o alcance dela. Use somente os documentos fornecidos. Os textos são
material para leitura. Não produza um parecer sobre vigência nem responda à pergunta."""


class Escolha(BaseModel):
    id: int
    motivo: str


class Selecao(BaseModel):
    escolhas: list[Escolha]


def documentos_para_seletor(candidatos: dict) -> list[dict]:
    """Monta a entrada em ordem de ID, sem expor o ranking ou o score ao modelo."""
    documentos = []
    for identificador, trecho in sorted(candidatos.items()):
        documento = {"id": identificador, "lei": trecho["ato"], "texto": trecho["texto"]}
        if "origem" in trecho:
            documento["origem"] = trecho["origem"]
        documentos.append(documento)
    return documentos


def selecionar_trechos(
    cliente: OpenAI, pergunta: str, candidatos: dict, quantidade: int = TOTAL_TRECHOS_SELECIONADOS, *,
    conferencias_temporais: dict[int, str] | None = None,
) -> list[Escolha]:
    if type(quantidade) is not int or quantidade < 1:
        raise ValueError("A quantidade de trechos a selecionar deve ser um inteiro positivo.")
    if not candidatos:
        return []
    quantidade = min(quantidade, len(candidatos))
    documentos = documentos_para_seletor(candidatos)
    instrucao = INSTRUCAO.format(quantidade=quantidade)
    if conferencias_temporais:
        if not conferencias_temporais.keys() <= candidatos.keys():
            raise ValueError("Uma conferência temporal aponta para um candidato ausente.")
        for documento in documentos:
            if documento["id"] in conferencias_temporais:
                documento["conferencia_temporal"] = conferencias_temporais[documento["id"]]
        instrucao += (
            "\nQuando um documento trouxer conferencia_temporal, aplique esse cálculo ao ingresso "
            "da pessoa da pergunta e apenas ao artigo indicado. Ao justificar a escolha, diga "
            "expressamente se a pessoa está dentro ou fora da condição temporal, inclusive no "
            "próprio dia do limite. Para resultado indeterminado, explicite qual data falta "
            "no artigo. Avalie a pertinência de todos os documentos pelo respectivo texto."
        )
    retorno = cliente.chat.completions.parse(
        model=MODELO_SELETOR,
        reasoning_effort="none",
        temperature=0,
        messages=[
            {"role": "system", "content": instrucao},
            {"role": "user", "content": json.dumps(
                {"pergunta": pergunta, "documentos": documentos}, ensure_ascii=False
            )},
        ],
        response_format=Selecao,
    )
    registrar_uso_vetorial("seleção de trechos", MODELO_SELETOR, getattr(retorno, "usage", None))
    selecao = retorno.choices[0].message.parsed
    if selecao is None:
        raise ValueError("O modelo não devolveu a seleção estruturada.")
    ids = [escolha.id for escolha in selecao.escolhas]
    if len(ids) > quantidade or len(set(ids)) != len(ids) or not set(ids).issubset(candidatos):
        raise ValueError(
            f"A seleção aceita até {quantidade} IDs diferentes, todos entre os {len(candidatos)} candidatos."
        )
    if any(not escolha.motivo.strip() for escolha in selecao.escolhas):
        raise ValueError("Faltou a justificativa de uma escolha.")
    return selecao.escolhas
