"""Delimita o que o art. 59 do DF explica sobre a composição declarada no DRAA."""

import re

from ..cadprev.calculo_patronal import contem_regra_do_dobro
from .pendencia_de_custeio import orientar_divisao, parcelas_com_percentual, remissoes_das_parcelas


ARTIGO_59 = re.compile(r"LC 769/2008, art\. 59, p\. \d+")
ARTIGO_ALTERADOR = re.compile(r"LC 932/2017, art\. 44, inciso II, p\. \d+")

ARTIGO_48 = re.compile(r"LC 932/2017, art\. 48, p\. \d+")
TETO_DO_DF = re.compile(
    r"\bart\. 48\. a taxa de administração devida ao órgão gestor único do rpps/df é de até "
    r"(\d+(?:[,.]\d+)?)\s*% do valor total das remunerações, proventos e pensões dos segurados "
    r"vinculados ao rpps/df relativo ao exercício financeiro anterior\b", re.I,
)


def paginas_da_regra_do_df(textos):
    """Seleciona as páginas do caput quando a leitura tratou apenas desse artigo e da alteração."""
    if any(not (ARTIGO_59.fullmatch(f) or ARTIGO_ALTERADOR.fullmatch(f)) for f in textos):
        return []
    regras = [f for f, texto in textos.items() if contem_regra_do_dobro(texto, "Distrito Federal", "59")]
    if not any(ARTIGO_59.fullmatch(f) for f in regras):
        return []
    return sorted(regras, key=lambda f: not bool(ARTIGO_59.fullmatch(f)))


def recuperar_custeio_parcial_df(turno, apoio, paginas):
    """Recompõe o fundamento do quadro do DF só com dispositivos identificados no texto entregue."""
    if not apoio or apoio.ente != "Distrito Federal/DF" or not apoio.custeio:
        return []
    regras = paginas_da_regra_do_df({f: t for f, t in paginas.items() if ARTIGO_59.fullmatch(f)})
    linhas = []
    if regras:
        linhas.append(f"{regras[0]} — A contribuição patronal do Distrito Federal é o dobro "
                      "das contribuições dos servidores ativos.")

    tetos = {}
    for fonte, texto in paginas.items():
        if ARTIGO_48.fullmatch(fonte):
            redacao = " ".join(re.sub(r"~~.*?~~", "", texto, flags=re.S).replace("*", "").split())
            teto = TETO_DO_DF.search(redacao)
            if teto and not re.search(r"\b(?:revogad|suspens)\w*", redacao, re.I):
                tetos[fonte] = teto[1].replace(".", ",")
    fontes = list(regras)
    if tetos and len(set(tetos.values())) == 1:
        fonte, teto = next(iter(tetos.items()))
        linhas.append(f"{fonte} — A taxa de administração tem teto de {teto}% do valor total das "
                      "remunerações, proventos e pensões dos segurados vinculados ao RPPS/DF "
                      "no exercício financeiro anterior.")
        fontes.extend(tetos)
    if fontes:
        linhas.extend(["", "Percentuais declarados no plano de custeio do DRAA", apoio.custeio])
        turno.resposta = "\n".join(linhas)
        turno.limitacoes = ["Os trechos confirmados não comprovam a divisão exata entre as parcelas "
                            "declaradas no DRAA, a vigência no exercício ou a aplicação em folha."]
    return fontes


def conferir_composicao_do_df(turno, apoio, textos_citados):
    """Na síntese que atribui percentuais, vincula cada informação à sua fonte."""
    # O apoio já confirmou que esta pergunta jurídica se refere ao mesmo DRAA.
    if turno.regime != "RPPS" or (apoio is None and turno.assunto != "Custeio e contribuições"):
        return False
    alegacao = " ".join([turno.resposta, *turno.limitacoes])
    quadro_atual = apoio and apoio.mesmo_turno and apoio.ente == "Distrito Federal/DF" and apoio.custeio
    if not quadro_atual and ("%" not in alegacao or not re.search(
            r"taxa\s+(?:de\s+)?administra|composição|parcelas?", alegacao, re.I)):
        return False

    # Esta conferência é específica do art. 59 e de sua redação alteradora.
    # Uma resposta que cita outra norma precisa considerar também seu conteúdo.
    if not any(ARTIGO_59.fullmatch(f) for f in textos_citados):
        return False
    if any(not (ARTIGO_59.fullmatch(f) or ARTIGO_ALTERADOR.fullmatch(f)) for f in textos_citados):
        return False
    regras = [f for f, texto in textos_citados.items() if contem_regra_do_dobro(texto, "Distrito Federal", "59")]

    # Reconheça a regra apenas quando consta da página lida. Citar só uma
    # continuação do artigo não autoriza afirmar que o caput foi recuperado.
    redacao = "O art. 59 da LC 769/2008"
    if regras:
        if any(ARTIGO_ALTERADOR.fullmatch(f) for f in regras):
            redacao += ", na redação dada pelo art. 44, inciso II, da LC 932/2017,"
        redacao += " estabelece que a contribuição patronal do Distrito Federal é o dobro da contribuição dos servidores ativos."
    else:
        redacao = "As páginas citadas do art. 59 da LC 769/2008 não confirmaram a regra do dobro para o Distrito Federal."

    # Copie os componentes só do demonstrativo conferido do mesmo ente.
    # O DRAA pode ter valores diferentes em cada plano ou exercício.
    linhas = [redacao]
    limitacoes = []
    if quadro_atual or (apoio and "Distrito Federal/DF," in apoio.origem
                       and "  Componente — Taxa de Administração:" in apoio.resumo):
        demonstrativo = apoio.referencia_envio or "DRAA"
        linhas.append(f"Composição declarada no plano de custeio do {demonstrativo}:")
        if quadro_atual:
            linhas = [linhas[-1], apoio.custeio, "", redacao]
            if apoio.base_declarada:
                linhas.append("Referência declarada no DRAA para a base de cálculo do ente:")
                linhas.extend("  " + l for l in apoio.base_declarada.splitlines() if l.startswith("Plano "))
        else:
            linhas.extend(l for l in apoio.custeio.splitlines()
                          if l.startswith(("Plano ", "  Alíquota patronal total:", "  Componente — ")))
    else:
        limitacoes.append("A conversa não forneceu um quadro conferido do DRAA do DF com os componentes deste total.")

    # Mencionar uma taxa no PDF não comprova automaticamente uma divisão
    # numérica. Deixe explícito quando o próprio trecho exige análise adicional.
    parcelas = parcelas_com_percentual(textos_citados)
    if parcelas:
        # Mostre o trecho que quantifica uma parcela. O modelo não pode substituir
        # esses valores pelos do quadro nem descartar uma previsão já recuperada.
        linhas.extend(f"{fonte}\n{texto.strip()}" for fonte, texto in textos_citados.items())
    if len(parcelas) < 2:
        if any(re.search(r"taxa\s+(?:de\s+)?administra", texto, re.I) for texto in textos_citados.values()):
            limite = "O trecho menciona taxa de administração. A correspondência entre essa previsão e os percentuais do total exige conferência específica."
        else:
            limite = "A divisão entre a parcela do ente e a taxa de administração carece de comprovação legal específica nos trechos citados."
        limitacoes.append(limite)
        linhas.append(orientar_divisao("Distrito Federal", remissoes_das_parcelas(textos_citados), parcelas))
    limitacoes.append("A consulta não confirmou a vigência no exercício nem a aplicação em folha.")
    turno.resposta = "\n".join(linhas)
    turno.limitacoes = limitacoes
    return True
