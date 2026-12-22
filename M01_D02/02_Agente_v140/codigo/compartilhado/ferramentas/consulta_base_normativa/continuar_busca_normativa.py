"""Continua a busca documental quando a primeira fonte não traz evidência do ente."""

import re
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ..cadprev.calculo_patronal import quadro_da_conversa
from .artigo_declarado_no_draa import VALORES_POR_PLANO, buscar_artigo_declarado
from .assunto_patronal import pedir_busca_patronal
from .artigos_da_mesma_lei_cv import artigos_da_pergunta
from .leis_federais_cv import pede_lei_federal
from .ordem_dos_acervos import ACERVOS, apos_faiss, chamada, resposta_sem_texto, rubricas_pendentes
from .pedido_composto import conferir_lei_alteradora, pedir_draa_da_pergunta
from .norma_identificada import complementar_leitura_limitada, pedir_norma_identificada
from .leitura_pdfs_ct import PEDIDO_ARTIGO, blocos_do_pdf, normalizar, normalizar_ente, normalizar_titulo


LIMITE_LOTES_REUTILIZADOS = 3


def pergunta_sobre_total_patronal(mensagens):
    """Reconhece a retomada do total no quadro e preserva os pedidos de fonte específica."""
    perguntas = [normalizar(m.text) for m in mensagens if isinstance(m, HumanMessage)]
    assunto = perguntas[-1]
    if re.search(r"\b(?:pdfs?|paginas?|faiss|vetorial|catalogo|acervo local|documentos locais)\b", assunto):
        return False
    if re.search(r"\b(?:patronal|taxa de administracao)\b", assunto):
        return True
    if re.search(r"\b(?:ativos|aposentados|pensionistas|servidores)\b", assunto):
        return False
    # “Esse total” retoma a linha de total do DRAA. “Essa alíquota” pode ser
    # a de outro grupo, por isso conferimos também a pergunta anterior.
    if re.search(r"\btotal\b", assunto):
        return True
    retoma_percentual = re.search(r"\b(?:d?ess[ea]s?|d?est[ea]s?) (?:percentual|percentuais|aliquotas?|valores)\b",
                                  assunto)
    return (bool(retoma_percentual) and len(perguntas) >= 2
            and bool(re.search(r"\b(?:patronal|do ente)\b", perguntas[-2])))


def buscar_fundamento_por_assunto(mensagens, turno, pedido, resultados):
    """Complementa a leitura literal quando o usuário procura a lei do custeio."""
    # Uma página da norma declarada para a base pode ter sido localizada. A
    # pergunta sobre o total ainda comporta uma busca independente pelo custeio.
    artigo_declarado = pedido.response_metadata.get("artigo_do_draa")
    if {m.tool_call_id for m in resultados} != {c["id"] for c in pedido.tool_calls}:
        return None
    if not all(m.name == "consulta_texto" for m in resultados):
        return None
    # A pesquisa temática é independente do resultado de cada artigo indicado
    # no DRAA. Mesmo uma falha de leitura em um plano deixa o FAISS disponível.
    if not artigo_declarado and not all(
        m.status == "success" and isinstance(m.artifact, list)
        and m.text.startswith(("Nenhum PDF habilitado", "Nenhuma correspondência no texto extraível"))
        for m in resultados
    ):
        return None
    filtros = [c["args"] for c in pedido.tool_calls]
    if not all(c.get("norma") and PEDIDO_ARTIGO.fullmatch(c.get("expressao", "").strip()) for c in filtros):
        return None
    if not filtros or not (pedido.response_metadata.get("artigo_do_draa") or pergunta_sobre_total_patronal(mensagens)):
        return None

    # “Esse total” só leva ao FAISS com o quadro e o ente confirmados na conversa.
    pergunta = turno[0].text
    assunto = normalizar(pergunta)
    # Uma busca literal pedida pelo modelo também pode atender a uma pergunta
    # restrita a um dispositivo. Nesse caso o modelo avalia o texto ou a lacuna.
    if not artigo_declarado and re.search(
        r"\b(?:somente|apenas|exclusivamente|base de calculo)\b|"
        r"\b(?:artigo|art\.|lei(?: complementar)?|lc|decreto|portaria)\s*(?:n[º°o.]?\s*)?\d", assunto
    ):
        return None
    quadro = quadro_da_conversa(mensagens)
    if not quadro or "Alíquota patronal total:" not in quadro[1]:
        return None
    ente, texto = quadro
    alvo = f"{ente['municipio']}/{ente['uf']}"
    nomes = {normalizar(alvo)}
    if ente["uf"] == "DF":
        nomes.update({"df", "distrito federal"})
    # A UF pode ter sido omitida na busca literal. Nesse caso, o próprio quadro
    # fornece a UF. Não aproveite um artigo procurado para um ente diferente.
    nomes.add(normalizar(ente["municipio"]))
    if any(normalizar(c.get("ente", "")) not in nomes for c in filtros):
        return None
    # O ano e o assunto acompanham a busca. As expressões serão usadas nos PDFs
    # somente se o FAISS concluir a pesquisa sem evidência aplicável ao ente.
    exercicio = re.search(r"^Exercício (?:consultado|do DRAA): (\d{4})\b", texto, re.MULTILINE)
    anos_pedidos = set(re.findall(r"\b(?:em|para|exercicio(?: de)?|ano(?: de)?)\s+((?:19|20)\d{2})\b",
                                  assunto))
    if exercicio and anos_pedidos - {exercicio[1]}:
        return None
    por_plano = bool(artigo_declarado and VALORES_POR_PLANO.search(assunto))
    apenas_taxa = "taxa de administracao" in assunto and not (por_plano or re.search(r"\b(total|patronal)\b", assunto))
    vetoriais = [c["args"] for msg in turno if isinstance(msg, AIMessage) for c in msg.tool_calls
                 if c["name"] == "consulta_vetorial" and normalizar(c["args"].get("ente_da_norma", "")) in nomes]
    if any(apenas_taxa or v.get("objetivo") == "aliquota_patronal" for v in vetoriais):
        return None
    if not apenas_taxa:
        termos = ["contribuição patronal"]
        if por_plano or "taxa de administracao" in assunto or "total" in assunto:
            termos.append("taxa de administração")
        if por_plano:
            pergunta += " Contribuição patronal e taxa de administração de cada plano civil."
        return pedir_busca_patronal(alvo, pergunta, exercicio[1] if exercicio else "", termos)

    periodo = f", exercício {exercicio[1]}" if exercicio else ""
    artigos = ", ".join(f"{c['norma']} {c['expressao']}" for c in filtros)
    args = {"pergunta": f"{pergunta} Fundamento da taxa de administração de {alvo}{periodo}. Referência procurada no PDF: {artigos}.",
            "ente_da_norma": alvo, "expressoes_pdf": ["taxa de administração"]}
    chamada = {"name": "consulta_vetorial", "args": args, "id": str(uuid4())}
    return AIMessage(content="", tool_calls=[chamada], response_metadata={"busca_apos_artigo": True})


def atingiu_limite_de_reuso(turno):
    """Conta os últimos lotes consecutivos formados só por resultados já obtidos."""
    lotes = 0
    for mensagem in reversed(turno):
        if isinstance(mensagem, ToolMessage):
            meta = mensagem.response_metadata
            reutilizada = meta.get("pdf_reutilizado") or meta.get("vetorial_reutilizada")
            if mensagem.status != "success" or not reutilizada:
                break
        elif isinstance(mensagem, AIMessage) and mensagem.tool_calls:
            lotes += 1
            if lotes == LIMITE_LOTES_REUTILIZADOS:
                return True
        else:
            break
    return False


def sigla_da_expressao(expressao, pergunta):
    """Identifica uma sigla comum à pergunta e à expressão composta que falhou."""
    termos = set(re.findall(r"\b\w+\b", normalizar(expressao)))
    if len(termos) < 2 or any(c.isdigit() for c in expressao):
        return None
    literais = re.findall(r"""["“‘']([^"”’']+)["”’']""", pergunta)
    if normalizar(expressao) in {normalizar(t) for t in literais}:
        return None
    if re.search(r"\b(?:literalmente|sem reformular|(?:expressao|frase|termo|texto) (?:literal|exat[oa])|"
                 r"(?:busque|buscar|pesquise|pesquisar|procure|procurar) exatamente)\b", normalizar(pergunta)):
        return None
    siglas = set(re.findall(r"\b[A-Z]{3,}\b", pergunta + " " + expressao))
    # “ipasp como autarquia” também identifica o nome quando vem em minúsculas.
    nomes = re.findall(r"\b([a-z]{3,}) como autarquia\b", normalizar(pergunta))
    siglas.update(nome.upper() for nome in nomes)
    palavras_pergunta = set(re.findall(r"\b\w+\b", normalizar(pergunta)))
    genericas = {"RPPS", "RGPS", "RPC", "PDF", "PDFS", "DRAA", "CADPREV", "INSS", "CNPJ", "CSV",
                 "AUTARQUIA", "INSTITUTO", "LEI"}
    comuns = [s for s in siglas - genericas if s.lower() in termos and s.lower() in palavras_pergunta]
    return comuns[0] if len(comuns) == 1 else None


def retomar_pdf_por_sigla(turno, pedido, resultados):
    """Uma busca literal sem correspondências pode tentar a sigla no mesmo ente e norma."""
    def chave(args):
        return (normalizar_ente(args.get("ente", "")), normalizar_titulo(args.get("norma", "")),
                normalizar(args.get("expressao", "")))

    sem_texto = {r.tool_call_id for r in resultados if r.name == "consulta_texto" and r.status == "success"
                 and not r.artifact and r.text.startswith("Nenhuma correspondência no texto extraível")}
    if not sem_texto:
        return None
    tentadas = {chave(c["args"]) for m in turno if isinstance(m, AIMessage)
                for c in m.tool_calls if c["name"] == "consulta_texto"}
    novas = []
    for c in pedido.tool_calls:
        args = c["args"]
        if c["id"] not in sem_texto or not args.get("ente", "").strip() or args.get("ler_norma"):
            continue
        sigla = sigla_da_expressao(args["expressao"], turno[0].text)
        if sigla:
            filtros = {**args, "expressao": sigla}
            ident = chave(filtros)
            if ident not in tentadas:
                novas.append(chamada("consulta_texto", filtros))
                tentadas.add(ident)
    if novas:
        return AIMessage(content="", tool_calls=novas, response_metadata=pedido.response_metadata)
    return None


def pedir_artigo_federal(pergunta):
    texto = normalizar(pergunta)
    if re.search(r"\b(?:pdfs?|cadprev|draa|csv|municipal|estadual|distrital|compare|comparar|sem consultar|sem ferramentas|sem pesquisa|contexto fornecido|apenas no contexto|somente no contexto)\b", texto):
        return None
    if pede_lei_federal(pergunta) and artigos_da_pergunta(pergunta):
        consulta = pergunta
    elif (re.search(r"\b(?:inss|rgps)\b", texto) and "carencia" in texto
          and re.search(r"incapacidade temporaria|auxilio[- ]doenca", texto)
          and not re.search(r"\b(?:lei|decreto|portaria|artigo|art\.|apenas no contexto|sem ferramentas|sem pesquisa)\b", texto)):
        consulta = pergunta + " Pesquise a regra e as dispensas nos arts. 25 e 26 da Lei Federal nº 8.213/1991."
    else:
        return None
    args = {"pergunta": consulta, "ente_da_norma": "União"}
    return AIMessage(content="", tool_calls=[chamada("consulta_vetorial", args)])


def complementar_artigos_do_quadro(mensagens, pedido, resultados):
    """Depois dos artigos declarados, pesquise só as rubricas que a leitura deixou em aberto."""
    quadro = quadro_da_conversa(mensagens)
    if not quadro:
        return None
    # Uma rubrica ausente no artigo de um dos planos não é confirmada pelo artigo de outro plano.
    por_id = {r.tool_call_id: r for r in resultados}
    faltantes = set()
    complementos = []
    for c in pedido.tool_calls:
        r = por_id[c["id"]]
        textos_do_artigo = [t for _, _, t in blocos_do_pdf(r.text, r.artifact)] if (
            r.status == "success" and isinstance(r.artifact, list)) else []
        faltantes.update(rubricas_pendentes(quadro[1], textos_do_artigo))
        individual = pedido.model_copy(update={"tool_calls": [c]})
        alteradora = conferir_lei_alteradora(individual, [r])
        if alteradora and alteradora[0]:
            complementos.extend(alteradora[0].tool_calls)
    ente = pedido.tool_calls[0]["args"]["ente"]
    termos = [t for t in pedido.response_metadata.get("expressoes_pedidas", [])
             if normalizar(t) not in {"contribuicao patronal", "taxa de administracao"}]
    if faltantes & {"Alíquota patronal total", "Componente — Ente Federativo"}:
        termos.append("contribuição patronal")
    if "Componente — Taxa de Administração" in faltantes:
        termos.append("taxa de administração")
    complementos.extend(chamada("consulta_texto", {"ente": ente, "norma": "", "expressao": termo})
                        for termo in dict.fromkeys(termos))
    if complementos:
        return AIMessage(content="", tool_calls=complementos, response_metadata={"pdfs_locais": True})
    return None


def continuar_busca_normativa(mensagens):
    """Retorna a próxima chamada, se houver, e indica quando o modelo já pode concluir."""
    if isinstance(mensagens[-1], HumanMessage):
        pergunta = mensagens[-1].text
        pedido = (pedir_draa_da_pergunta(pergunta) or pedir_artigo_federal(pergunta)
                  or pedir_norma_identificada(pergunta) or buscar_artigo_declarado(mensagens))
        return pedido, False
    if not isinstance(mensagens[-1], ToolMessage):
        return None, False

    # O ToolNode pode devolver várias respostas para uma única mensagem do modelo.
    # Lemos o lote inteiro antes de decidir se faltou uma consulta textual.
    inicio = len(mensagens) - 1
    while inicio >= 0 and isinstance(mensagens[inicio], ToolMessage):
        inicio -= 1
    if inicio < 0 or not isinstance(mensagens[inicio], AIMessage):
        return None, False
    pedido = mensagens[inicio]
    resultados = mensagens[inicio + 1:]
    if {c["id"] for c in pedido.tool_calls} != {r.tool_call_id for r in resultados}:
        return None, False
    inicio_turno = next((i for i in range(inicio - 1, -1, -1) if isinstance(mensagens[i], HumanMessage)), None)
    turno = mensagens[inicio_turno:] if inicio_turno is not None else mensagens
    meta = pedido.response_metadata
    if "faiss_primeiro" in meta:
        pergunta = turno[0].text
        quadro = quadro_da_conversa(mensagens) if re.search(
            r"\b(?:lei|normas?|legislacao|artigos?|dispositivos?|fundamento|base legal)\b", normalizar(pergunta)
        ) else None
        proxima = apos_faiss(pedido, resultados, pergunta, quadro)
        if proxima is not None:
            return proxima, False
        if any(c["name"] not in ACERVOS for c in pedido.tool_calls):
            return None, False
        return resposta_sem_texto(mensagens, turno), True
    if meta.get("pdfs_locais"):
        complemento = None
        if meta.get("conferir_parcelas_apos_artigo"):
            complemento = complementar_artigos_do_quadro(mensagens, pedido, resultados)
        if meta.get("norma_identificada"):
            complemento = complementar_leitura_limitada(pedido, resultados, turno[0].text)
        if meta.get("fundamento_no_turno") and not meta.get("alteradora_do_quadro"):
            por_id = {m.tool_call_id: m for m in resultados}
            for c in pedido.tool_calls:
                if not c["args"].get("norma"):
                    continue
                individual = pedido.model_copy(update={"tool_calls": [c]})
                achado = conferir_lei_alteradora(individual, [por_id[c["id"]]])
                if achado is not None and achado[0] is not None:
                    complemento = achado[0]
                    break
        if complemento is None and isinstance(turno[0], HumanMessage):
            complemento = retomar_pdf_por_sigla(turno, pedido, resultados)
        if complemento is not None:
            complemento.response_metadata["pdfs_locais"] = True
            return complemento, False
        return resposta_sem_texto(mensagens, turno), True
    if meta.get("concluir_apos_pdfs") or meta.get("alteradora_do_quadro"):
        return None, True
    if meta.get("fundamento_no_turno"):
        alteradora = conferir_lei_alteradora(pedido, resultados)
        if alteradora is not None:
            return alteradora
    if pedido.response_metadata.get("norma_identificada") and inicio_turno is not None:
        return complementar_leitura_limitada(pedido, resultados, turno[0].text), False
    concluir_por_reuso = atingiu_limite_de_reuso(turno)
    lacunas = [m for m in resultados if m.name == "consulta_vetorial"
               and isinstance(m.artifact, dict) and m.artifact.get("sem_evidencia")]
    if not lacunas:
        busca_dirigida = (pedido.response_metadata.get("busca_apos_artigo") or
                          (len(pedido.tool_calls) == 1 and pedido.tool_calls[0]["name"] == "consulta_vetorial"
                           and pedido.tool_calls[0]["args"].get("objetivo") == "aliquota_patronal"))
        if busca_dirigida and any(
            m.status == "error" or m.text.startswith("Consulta incompleta") for m in resultados
        ):
            return None, True  # Informe a falha técnica sem anunciar ausência de norma.
        if inicio_turno is None:
            return None, False
        return buscar_fundamento_por_assunto(mensagens, turno, pedido, resultados), concluir_por_reuso

    # Um PDF pode já ter sido pesquisado antes do FAISS, ou no mesmo lote.
    # Retomamos somente as combinações de ente, norma e expressão ainda não tentadas.
    def chave(filtros):
        return tuple(normalizar(filtros.get(campo, "")) for campo in ("ente", "norma", "expressao"))

    tentadas = set()
    for mensagem in turno:
        if isinstance(mensagem, AIMessage):
            tentadas.update(chave(c["args"]) for c in mensagem.tool_calls if c["name"] == "consulta_texto")
    chamadas = []
    for lacuna in lacunas:
        for filtros in lacuna.artifact.get("consultas_textuais", []):
            consulta = chave(filtros)
            if consulta not in tentadas:
                chamadas.append({"name": "consulta_texto", "args": filtros, "id": str(uuid4())})
                tentadas.add(consulta)

    # Numa busca isolada, a próxima síntese encerra essa tentativa sem repetir
    # o FAISS. Um lote misto continua livre para completar outros assuntos.
    busca_isolada = len(pedido.tool_calls) == 1 and pedido.tool_calls[0]["name"] == "consulta_vetorial"
    if chamadas:
        pedido_pdf = AIMessage(content="", tool_calls=chamadas,
                               response_metadata={"concluir_apos_pdfs": busca_isolada})
        return pedido_pdf, False
    return None, busca_isolada or concluir_por_reuso
