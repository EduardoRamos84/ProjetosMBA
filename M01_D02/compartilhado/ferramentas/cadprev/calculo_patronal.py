"""Completa a explicação do dobro com os percentuais do DRAA exibido na conversa."""

import re
from decimal import Decimal

from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import ValidationError
from compartilhado.saida_estruturada import RespostaPrevidenciaria
from ..consulta_base_normativa.faiss_nacional_cv import prefixos_do_ente


def quadro_da_conversa(historico):
    # Considere a consulta deste turno ou a do turno imediatamente anterior.
    # Uma nova identificação, um erro ou outra consulta substitui o ente anterior.
    perguntas = 0
    for msg in reversed(historico):
        if isinstance(msg, HumanMessage):
            perguntas += 1
            if perguntas == 2:
                break
        if not isinstance(msg, ToolMessage) or msg.name not in {
            "identificar_municipio", "consulta_api_cadprev", "consulta_csv_cadprev"
        }:
            continue
        if msg.status != "success" or not isinstance(msg.artifact, dict):
            break
        if ((msg.name == "consulta_api_cadprev" and msg.artifact.get("tipo_consulta") != "draa")
                or msg.name == "identificar_municipio" or msg.artifact.get("data_referencia")):
            break
        ente = msg.artifact.get("ente") or {}
        if not isinstance(ente, dict) or not isinstance(ente.get("municipio"), str):
            break
        if not ente["municipio"].strip() or not re.fullmatch(r"[A-Z]{2}", str(ente.get("uf", ""))):
            break
        try:
            quadro = RespostaPrevidenciaria.model_validate_json(msg.text)
        except ValidationError:
            break
        if quadro.regime == "RPPS" and quadro.assunto == "Custeio e contribuições":
            return ente, quadro.resposta
        break
    return None


def valores_por_plano(quadro):
    # O mesmo formatador escreve as linhas de plano para API, SQLite e CSV.
    # Leia apenas percentuais únicos em linhas oficiais do quadro já exibido.
    # Duas apresentações de fontes diferentes permanecem separadas.
    if "\nAcervo CSV CADPREV\n" in quadro:
        quadros = [parte for parte in quadro.split("\nAcervo CSV CADPREV\n")
                   if "Alíquota patronal total:" in parte and "Plano " in parte]
        if len(quadros) != 1:
            return {}
        quadro = quadros[0]
    planos = {}
    plano = None
    for linha in quadro.splitlines():
        if linha.startswith("Plano "):
            plano = linha.removeprefix("Plano ")
            if plano in planos:
                return {}
            planos[plano] = {}
        elif linha and not linha.startswith(" "):
            plano = None
        elif plano:
            componente = re.fullmatch(
                r"  (Segurados Ativos|Alíquota patronal total): (\d+(?:,\d+)?)%(?: \(Ente Federativo - Total\))?",
                linha,
            )
            if componente:
                planos[plano][componente[1]] = Decimal(componente[2].replace(",", "."))
    return planos


def contem_regra_do_dobro(texto, municipio, artigo=None):
    numero = re.escape(artigo) if artigo is not None else r"\d+"
    # O texto da regra precisa identificar o próprio ente e estabelecer igualdade.
    # Uma referência a um teto ("até o dobro") é insuficiente para fazer a conta.
    nome = re.escape(municipio.casefold())
    regra = (rf"\bart\. {numero}[º°]?\.? a contribuição (?:previdenciária )?patronal d[oa] "
             rf"(?:município de |estado de )?{nome}"
             r"(?:, de que trata o art\. \d+[º°]?(?:, [ivxlcdm]+)?,)? é o dobro das contribuições dos servidores ativos"
             r"(?:, nos termos do art\. 2º da lei federal nº 9\.717, de 27 de novembro de 1998)?\.")

    texto = re.sub(r"~~.*?~~", "", texto, flags=re.S)
    texto = " ".join(texto.replace("*", "").casefold().split())
    return re.search(regra, texto) is not None and not re.search(r"\b(?:revogad|suspens)\w*\b", texto)


def conta_patronal(turno, historico, textos_citados, *, retomou_draa=False):
    """Prepara a conta do dobro e esclarece a ressalva sobre a alíquota dos ativos."""
    if not textos_citados or (not retomou_draa and turno.assunto != "Custeio e contribuições"):
        return ""
    anterior = quadro_da_conversa(historico)
    if not anterior:
        return ""
    ente, quadro = anterior
    anos = set(re.findall(r"^Exercício (?:consultado|do DRAA): (\d{4})\.", quadro, re.M))
    if len(anos) != 1:
        return ""
    ano = anos.pop()
    # No FAISS, o caminho identifica a jurisdição. No catálogo de PDFs, só o
    # DF usa o rótulo abreviado "LC ...". Nos demais entes, confira nome e UF.
    df = ente["uf"] == "DF" and ente["municipio"].casefold() == "distrito federal"
    prefixos = prefixos_do_ente({"ambito": "distrital" if df else "municipal",
                                "uf": ente["uf"], "ente": ente["municipio"]})
    prefixos.append(f"PDF [{ente['municipio']}/{ente['uf']}] ")
    if df:
        prefixos.append("LC ")
    if not any(rotulo.startswith(tuple(prefixos)) and contem_regra_do_dobro(texto, ente["municipio"])
               for rotulo, texto in textos_citados.items()):
        return ""
    pergunta = next((m.text for m in reversed(historico) if isinstance(m, HumanMessage)), "")
    if not re.search(r"\b(total|patronal|percentual|alíquota|dobro|cálculo|conta)\b", pergunta, re.I):
        return ""
    # Um pedido por outro exercício exige seu próprio quadro. Ignore o ano de
    # citações como LC 769/2008 ao identificar o exercício pedido na pergunta.
    anos_pedidos = set(re.findall(r"(?<![/\d])\b(?:19|20)\d{2}\b", pergunta))
    if anos_pedidos - {ano}:
        return ""

    grupos = {}
    valores_dos_planos = valores_por_plano(quadro)
    for plano, valores in valores_dos_planos.items():
        ativos = valores.get("Segurados Ativos")
        total = valores.get("Alíquota patronal total")
        if ativos is not None and total is not None:
            grupos.setdefault((ativos, total), []).append(plano)
    if not grupos:
        # No recorte “Ente”, a regra pode estar no PDF mesmo quando o quadro
        # não exibe a alíquota dos ativos necessária para refazer a conta.
        if retomou_draa and valores_dos_planos and all(
            "Alíquota patronal total" in valores and "Segurados Ativos" not in valores
            for valores in valores_dos_planos.values()
        ):
            aviso = ("A conferência numérica do dobro requer a alíquota dos servidores ativos "
                     "de cada plano. Esse dado não apareceu no quadro consultado.")
            if aviso not in turno.limitacoes:
                turno.limitacoes.append(aviso)
        return ""
    # Uma conta que o modelo já mostrou na forma de equação basta
    # quando os planos têm os mesmos valores e o resultado coincide com o total.
    if len(grupos) == 1:
        ativos, total = next(iter(grupos))
        if 2 * ativos == total and len(grupos[(ativos, total)]) == len(valores_dos_planos):
            # Todos os planos têm o mesmo resultado. Se reaparecer a ressalva
            # observada no TXT, preserve a dúvida jurídica e identifique o dado disponível.
            ajustar_ressalva_dos_ativos(turno, ativos, ano, quadro, len(valores_dos_planos))
        for a, b, c, d in re.findall(
            r"(?:\b2\s*[×x*]\s*(\d+(?:[.,]\d+)?)\s*%\s*=\s*(\d+(?:[.,]\d+)?)\s*%|"
            r"(\d+(?:[.,]\d+)?)\s*%\s*[×x*]\s*2\s*=\s*(\d+(?:[.,]\d+)?)\s*%)",
            turno.resposta, re.I,
        ):
            if (Decimal((a or c).replace(",", ".")) == ativos and
                    Decimal((b or d).replace(",", ".")) == total == 2 * ativos):
                return ""
    linhas = [f"{ente['municipio']}/{ente['uf']} — conferência com o DRAA de {ano}."]
    for (ativos, total), planos in grupos.items():
        calculado = 2 * ativos
        resultado = "coincide com o" if calculado == total else "difere do"
        conta = f"2 × {ativos:f}% = {calculado:f}%".replace(".", ",")
        declarado = f"{total:f}%".replace(".", ",")
        titulo = "Plano " if len(planos) == 1 else "Planos "
        linhas.append(f"{titulo}{' e '.join(planos)} — {conta} (dobro dos ativos). "
                      f"O resultado {resultado} total patronal declarado de {declarado}.")
    bloco = "\n".join(linhas)
    return "" if bloco in turno.resposta else bloco


def ajustar_ressalva_dos_ativos(turno, ativos, ano, quadro, quantidade_planos):
    """Distingue o percentual declarado da confirmação de sua incidência."""
    percentual = f"{ativos:f}%".replace(".", ",")
    padrao = re.compile(
        r"A regra do dobro não permite,? (?:isoladamente,? )?verificar a conta dos? "
        r"(?P<parcela>\d+(?:[.,]\d+)?%) sem confirmar a alíquota dos servidores ativos "
        r"aplicável e a incidência correspondente[.]?", re.I,
    )
    parcelas = [linha for linha in quadro.splitlines() if linha.startswith("  Componente — Ente Federativo: ")]
    for i, ressalva in enumerate(turno.limitacoes):
        caso = padrao.fullmatch(ressalva.strip())
        if caso and parcelas == [f"  Componente — Ente Federativo: {caso['parcela']}"] * quantidade_planos:
            turno.limitacoes[i] = (
                f"O DRAA informou {percentual} para os ativos em {ano}. "
                f"A incidência efetiva no exercício e o fundamento da parcela do ente "
                f"de {caso['parcela']} ainda dependem de comprovação documental."
            )
