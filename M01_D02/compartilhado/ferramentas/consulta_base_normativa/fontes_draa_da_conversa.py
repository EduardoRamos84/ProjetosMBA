"""Liga a pesquisa jurídica ao quadro da API CADPREV obtido nesta pergunta ou exibido na anterior."""

import re
from dataclasses import dataclass, field
from decimal import Decimal
from urllib.parse import parse_qs

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import ValidationError

from compartilhado.saida_estruturada import RespostaPrevidenciaria
from ..cadprev.calculo_patronal import valores_por_plano
from ..cadprev.consulta_draa import API
from ..cadprev.consulta_regime import data_cadastrada
from .artigo_declarado_no_draa import PERCENTUAL_RETOMADO, retoma_fundamento
from .continuar_busca_normativa import pergunta_sobre_total_patronal
from .fundamento_dos_segurados import valores_do_quadro
from .leitura_pdfs_ct import normalizar, normalizar_ente
from .quadro_draa_combinado import completar_com_csv

ANO_DO_DRAA = re.compile(r"\b(?:draa(?: do exercicio)?|exercicio|ano|total|aliquota|percentual)"
                         r"\s+(?:de\s+)?((?:19|20)\d{2})\b")


@dataclass
class ApoioDraa:
    fontes: list[str]
    origem: str
    custeio: str
    datas: str
    referencia_envio: str = ""
    ente: str = ""
    base_declarada: str = ""
    mesmo_turno: bool = False
    fontes_por_descricao: dict[str, str] = field(default_factory=dict)
    dos_segurados: bool = False

    @property
    def resumo(self):
        return "\n".join(filter(None, (self.custeio, self.base_declarada)))


def fontes_do_recurso(quadro, dados, recurso, cnpj, ano):
    """Confere as URLs que a ferramenta registrou e que foram exibidas ao usuário."""
    fontes = []
    for fonte in quadro.fontes:
        endereco, _, parametros = fonte.partition("?")
        if endereco != f"API CADPREV — {API}/{recurso}" or fonte not in dados.get("fontes", []):
            continue
        filtros = parse_qs(parametros, keep_blank_values=True)
        if filtros.get("nr_cnpj_entidade") == [cnpj] and filtros.get("dt_exercicio") == [ano]:
            fontes.append(fonte)
    return list(dict.fromkeys(fontes))


def vincular_descricoes_do_total(propostas, ente, ano, quadro_api, fonte_custeio):
    """Liga uma descrição do total à URL já conferida para o CNPJ e o exercício."""
    # A proposta pode omitir o ano. Nesse caso, vale o exercício único do
    # DRAA retomado. Um ano escrito, o nome do ente e a UF precisam coincidir.
    local = re.escape(normalizar_ente(ente))
    rotulo = re.compile(
        rf"api cadprev\s*[-–—:]\s*draa(?: (?:de )?{ano})? (?:de|do|da) "
        rf"(?:municipio de )?{local}(?:,? (?:exercicio (?:de )?|de ){ano})?\s*"
        r"\((?:(?:exibe|informa|declara|registra) (?:a )?)?aliquota patronal total"
        r"(?: de|:)?\s*(\d+(?:[.,]\d+)?)\s*%\)"
    )
    descritas = {}
    for proposta in propostas:
        mencao = rotulo.fullmatch(normalizar(proposta))
        if mencao:
            descritas[proposta] = Decimal(mencao[1].replace(",", "."))
    if not descritas:
        return {}

    # A descrição não distingue planos. O total tem de constar na resposta
    # da própria API em todos eles, inclusive se o CSV complementou a conversa.
    planos = valores_por_plano(quadro_api)
    linhas_de_total = sum(linha.startswith("  Alíquota patronal total:") for linha in quadro_api.splitlines())
    if linhas_de_total != len(planos):
        return {}
    totais = {p.get("Alíquota patronal total") for p in planos.values()}
    return {texto: fonte_custeio for texto, valor in descritas.items() if totais == {valor}}


def pesquisa_do_mesmo_ente_e_exercicio(atual, ente, ano, resposta):
    # Os filtros das chamadas executadas identificam a jurisdição da pesquisa.
    # Uma busca geral, mista ou de outro ente não herda as fontes municipais.
    alvo = f"{ente['municipio']}/{ente['uf']}"
    nomes = {normalizar(alvo)}
    if normalizar(alvo) == "distrito federal/df":
        nomes.update({"df", "distrito federal"})
    pedidos = {c["id"]: c for m in atual if isinstance(m, AIMessage) for c in m.tool_calls}
    consultas = [m for m in atual if isinstance(m, ToolMessage)]
    pesquisou_ente = False
    for consulta in consultas:
        chamada = pedidos.get(consulta.tool_call_id)
        if not chamada or chamada["name"] != consulta.name or consulta.name not in {"consulta_texto", "consulta_vetorial"}:
            return False
        campo = "ente" if consulta.name == "consulta_texto" else "ente_da_norma"
        nome = normalizar_ente(chamada["args"].get(campo, ""))
        # Uma tentativa sem ente que terminou sem achar PDF não trouxe evidência
        # de outra jurisdição. Outra busca do turno precisa confirmar o ente.
        if (not nome and consulta.name == "consulta_texto" and consulta.status == "success"
                and consulta.artifact == [] and consulta.text.startswith(
                    ("Nenhum PDF habilitado", "Nenhuma correspondência no texto extraível"))):
            continue
        if nome not in nomes:
            # Com o nome sem UF, só aceite PDFs cujos rótulos confirmam a
            # jurisdição inteira. Isso também protege municípios homônimos.
            rotulos = consulta.artifact
            if not (consulta.name == "consulta_texto" and nome == normalizar(ente["municipio"])
                    and isinstance(rotulos, list) and rotulos
                    and all(normalizar(r).startswith(f"pdf [{normalizar(alvo)}] ") for r in rotulos)):
                return False
        if consulta.name == "consulta_vetorial":
            anos_da_busca = ANO_DO_DRAA.findall(normalizar(chamada["args"].get("pergunta", "")))
            if any(valor != ano for valor in anos_da_busca):
                return False
        pesquisou_ente = True

    # Anos de leis, como 219/2008, não são exercícios do DRAA.
    pergunta = normalizar(atual[0].text)
    for local in re.finditer(r"/\s*([a-z]{2})\b", pergunta):
        municipio = normalizar(ente["municipio"])
        if local[1] != ente["uf"].lower() or not re.search(rf"\b{re.escape(municipio)}\s*$", pergunta[:local.start()]):
            return False
    anos_pedidos = ANO_DO_DRAA.findall(pergunta)
    anos_pedidos.extend(re.findall(r"\b(?:em|para|referente a)\s+((?:19|20)\d{2})\b", pergunta))
    anos_pedidos.extend(re.findall(r"\b(?:em|para)\s+\d{1,2}/\d{1,2}/(\d{4})\b", pergunta))
    anos_citados = ANO_DO_DRAA.findall(normalizar(resposta))
    return pesquisou_ente and all(valor == ano for valor in [*anos_pedidos, *anos_citados])


def apoio_draa_da_conversa(historico, turno):
    """Vincula o primeiro pedido jurídico ao retorno CADPREV que o originou."""
    inicio = next((i for i in reversed(range(len(historico))) if isinstance(historico[i], HumanMessage)), None)
    if inicio is None:
        return None
    atual = historico[inicio:]
    for i, pedido in enumerate(atual):
        if not isinstance(pedido, AIMessage) or not (origem := pedido.response_metadata.get("fundamento_no_turno")):
            continue
        if i < 3 or not isinstance(atual[i-1], ToolMessage) or atual[i-1].tool_call_id != origem:
            return None
        retornos = [m for m in atual[:i] if isinstance(m, ToolMessage)]
        chamadas = {c["id"]: c for m in atual[:i] if isinstance(m, AIMessage) for c in m.tool_calls}
        if any(chamadas.get(m.tool_call_id, {}).get("name") != m.name for m in retornos):
            return None
        return apoio_do_quadro(retornos, [atual[0], *atual[i:]], turno, mesmo_turno=True)
    return apoio_draa_anterior(historico, turno)


def apoio_draa_anterior(historico, turno):
    """Reutiliza somente o DRAA imediatamente anterior a uma busca jurídica do mesmo ente."""
    perguntas = [i for i, m in enumerate(historico) if isinstance(m, HumanMessage)]
    if len(perguntas) < 2 or turno.regime != "RPPS":
        return None
    anterior = historico[perguntas[-2] + 1:perguntas[-1]]
    atual = historico[perguntas[-1]:]
    pergunta = normalizar(atual[0].text)
    # Uma continuação curta como “Qual é a lei?” pode retomar a base declarada
    # sem repetir a palavra “total”. A síntese deve atribuir essa retomada ao DRAA.
    retomou_draa = (("draa" in pergunta or "draa" in normalizar(turno.resposta))
                    and re.search(r"\b(?:lei|norma|fundament\w*|base de calculo|dispositivo)\b", pergunta)
                    and not re.search(r"\b(?:pdfs?|paginas?|faiss|vetorial|catalogo|acervo local)\b", pergunta))
    citou_percentual = PERCENTUAL_RETOMADO.search(pergunta) is not None
    buscou_artigo_do_quadro = any(isinstance(m, AIMessage) and m.response_metadata.get("artigo_do_draa") for m in atual)
    segurados = any(isinstance(m, AIMessage) and m.response_metadata.get("segurados", {}).get("valores") for m in atual)
    if not (segurados or buscou_artigo_do_quadro or pergunta_sobre_total_patronal(historico) or retomou_draa or citou_percentual):
        return None

    # A última ferramenta precisa ter produzido a resposta exibida. Só atravesse
    # um CSV se ele tiver sido o complemento da chamada à API neste mesmo turno.
    retornos = [m for m in anterior if isinstance(m, ToolMessage)]
    if not retornos or not isinstance(anterior[-1], AIMessage) or anterior[-1].text != retornos[-1].text:
        return None
    return apoio_do_quadro(retornos, atual, turno)


def apoio_do_quadro(retornos, atual, turno, mesmo_turno=False):
    ferramenta = retornos[-1]
    csv_tool = None
    if ferramenta.name == "consulta_csv_cadprev":
        csv_tool = ferramenta
        if (len(retornos) < 2 or csv_tool.status != "success" or not isinstance(csv_tool.artifact, dict)
                or csv_tool.artifact.get("chamada_api_combinada") != retornos[-2].tool_call_id):
            return None
        ferramenta = retornos[-2]
    if ferramenta.name != "consulta_api_cadprev" or ferramenta.status != "success":
        return None
    dados = ferramenta.artifact
    if not isinstance(dados, dict) or dados.get("tipo_consulta") != "draa":
        return None
    try:
        quadro = RespostaPrevidenciaria.model_validate_json(ferramenta.text)
        publicado = RespostaPrevidenciaria.model_validate_json(csv_tool.text) if csv_tool else quadro
    except ValidationError:
        return None
    ente = dados.get("ente") or {}
    if (not isinstance(ente, dict) or not isinstance(ente.get("municipio"), str)
            or not ente["municipio"].strip() or not re.fullmatch(r"[A-Z]{2}", str(ente.get("uf")))
            or quadro.regime != "RPPS" or quadro.assunto != "Custeio e contribuições"):
        return None
    alvo = f"{ente.get('municipio')}/{ente.get('uf')}"
    cnpj = ente.get("cnpj", "")
    linhas = quadro.resposta.splitlines()
    if not linhas or linhas[0] != f"{alvo} · CNPJ {cnpj}" or not re.fullmatch(r"[0-9]{14}", str(cnpj)):
        return None
    exercicio = re.search(r"^Exercício consultado: (\d{4})\.", quadro.resposta, re.M)
    if not exercicio:
        return None
    ano = exercicio[1]

    # O modelo pode classificar “Qual lei fundamenta esse total?” como tema de
    # fontes. Nesse caso, exija que a pergunta retome o fundamento deste quadro.
    segurados = next((m.response_metadata["segurados"] for m in atual if isinstance(m, AIMessage)
                      and m.response_metadata.get("segurados")), None)
    if not mesmo_turno and not segurados and (PERCENTUAL_RETOMADO.search(normalizar(atual[0].text)) or turno.assunto != "Custeio e contribuições"):
        if not retoma_fundamento(atual[0].text, ente, ano, quadro.resposta):
            return None
    if not pesquisa_do_mesmo_ente_e_exercicio(atual, ente, ano, "" if mesmo_turno else turno.resposta):
        return None

    # Cada recurso acompanha apenas os fatos da sua tabela. Um link visitado
    # pela API com dados vazios não basta para atribuir um valor ou uma norma.
    fontes = []
    resumo = []
    papeis = []
    custeio = fontes_do_recurso(quadro, dados, "DRAA_PLANO_CUSTEIO", cnpj, ano)
    if csv_tool and not custeio:
        return None
    if segurados and custeio:
        valores = valores_do_quadro(quadro.resposta, segurados["categorias"])
        if not valores or valores != segurados["valores"]:
            return None
        fontes.extend(custeio)
        papeis.append("percentuais dos segurados declarados em DRAA_PLANO_CUSTEIO")
        for categoria, planos in valores.items():
            resumo.extend(f"Plano {plano} — {categoria}: {valor}" for plano, valor in planos.items())
    elif not segurados and custeio and (csv_tool or re.search(r"^  Alíquota patronal total: \d+[,.]?\d*%", quadro.resposta, re.M)):
        fontes.extend(custeio)
        papeis.append("percentuais declarados em DRAA_PLANO_CUSTEIO")
        resumo.extend(l for l in linhas if l.startswith(("Plano ", "  Alíquota patronal total:", "  Componente —")))
    base = fontes_do_recurso(quadro, dados, "DRAA_BASE_CALCULO_ENTE", cnpj, ano)
    declaracoes = [l.strip() for l in linhas if l.startswith("  Plano ") and "Norma declarada:" in l
                   and re.search(r"nº\s+\d", l)]
    base_declarada = ""
    if base and declaracoes and not segurados:
        fontes.extend(base)
        papeis.append("referência declarada para a base de cálculo em DRAA_BASE_CALCULO_ENTE")
        base_declarada = "\n".join(declaracoes)
    if not fontes:
        return None
    consulta = "consultado neste turno para" if mesmo_turno else "retomado da consulta anterior de"
    origem = f"DRAA {consulta} {alvo}, exercício {ano} ({' e '.join(papeis)})."
    datas = "\n".join(dados[k] for k in ("data_sucesso_draa", "rodape_cadprev")
                      if dados.get(k) and dados[k] in quadro.resposta)
    # A data de envio vem da linha do quadro anterior, inclusive quando veio do SQLite.
    envios = [linha.removeprefix("Envio selecionado: ") for linha in linhas if linha.startswith("Envio selecionado: ")]
    referencia_envio = ""
    if len(envios) == 1:
        try:
            data = data_cadastrada(envios[0])
        except ValueError:
            data = None
        if data:
            referencia_envio = f"DRAA de {ano}, enviado em {data:%d/%m/%Y}"
    apoio = ApoioDraa(fontes, origem, "\n".join(resumo), datas, referencia_envio, alvo, base_declarada, mesmo_turno,
                     dos_segurados=bool(segurados))
    if csv_tool and not segurados:
        apoio = completar_com_csv(apoio, ferramenta, csv_tool, publicado, ano)
    if not segurados and apoio and len(custeio) == 1 and custeio[0] in apoio.fontes:
        apoio.fontes_por_descricao = vincular_descricoes_do_total(
            turno.fontes, alvo, ano, quadro.resposta, custeio[0]
        )
    return apoio
