"""Retoma o quadro do DRAA e decide a próxima consulta dentro do ciclo ReAct."""

import re
from datetime import datetime

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import ValidationError
from compartilhado.saida_estruturada import RespostaPrevidenciaria

from ..cadprev.calculo_patronal import quadro_da_conversa
from ..cadprev.datas_cadprev import rodape_das_bases
from ..cadprev.referencia_da_taxa import (
    ARTIGO, MARCA, TAXA, corresponde, descrever_resultado, novo_resultado, percentual,
)
from .artigos_dos_trechos import CABECALHO, textos_entregues
from .faiss_nacional_cv import prefixos_do_ente
from .leitura_pdfs_ct import blocos_do_pdf, normalizar, normalizar_titulo
from .norma_identificada import ATO
from .ordem_dos_acervos import chamada

API, CSV, VETOR, PDF = "consulta_api_cadprev", "consulta_csv_cadprev", "consulta_vetorial", "consulta_texto"


def local(escopo):
    ente = escopo["ente"]
    return "Distrito Federal" if ente["uf"] == "DF" else f"{ente['municipio']}/{ente['uf']}"


def ato_e_artigo(texto):
    texto = normalizar_titulo(texto)
    atos = list(ATO.finditer(texto))
    artigos = set(ARTIGO.findall(texto))
    if len(atos) == 1 and len(artigos) <= 1:
        return atos[0].group().upper() + (", art. " + artigos.pop() if artigos else "")
    return ""


# Nó de raciocínio — Trecho 2.1 — Retomar os valores do quadro do DRAA
# Esta função auxiliar do nó model recupera ente, CNPJ, exercício, envio e taxa
# por plano. Valores conflitantes para o mesmo plano impedem o reúso do quadro.
def escopo_do_quadro(mensagens):
    quadro = quadro_da_conversa(mensagens)
    if not quadro:
        return None
    ente, texto = quadro
    ano = re.search(r"^Exercício (?:consultado|do DRAA): (\d{4})\b", texto, re.M)
    envio = re.search(r"^Envio selecionado: ([\dT: .-]+) \(", texto, re.M)
    if not ano or not envio or not ente.get("cnpj"):
        return None
    valores = {}
    for plano, bloco in re.findall(r"^Plano ([^\n]+)\n((?: +[^\n]+\n?)+)", texto, re.M):
        valor = re.search(r"Componente — Taxa de Administração: (\d+(?:[,.]\d+)?)%\s*$", bloco, re.M)
        if valor:
            for nome in plano.split(" e "):
                if nome in valores and valores[nome] != valor[1]:
                    return None
                valores[nome] = valor[1]
    if valores:
        cadastro = next(m for m in reversed(mensagens) if isinstance(m, ToolMessage) and m.name in (API, CSV))
        return {"ente": ente, "ano": int(ano[1]), "envio": datetime.fromisoformat(envio[1]).isoformat(),
                "origem_envio": "api" if cadastro.name == API else "csv", "valores": valores}


def resposta_da_taxa_declarada(mensagens):
    """Recorta apenas o pedido de taxa. O ToolMessage completo fica no SQLite."""
    pergunta = next((m.text for m in reversed(mensagens) if isinstance(m, HumanMessage)), "")
    texto = normalizar_titulo(pergunta)
    if not re.search(r"\btaxa (?:de administracao|administrativa)\b", texto):
        return None
    if re.search(r"\b(?:patronal|suplementar|normal|total|segurados|servidores|segregacao|base|"
                 r"aliquotas|composicao|demais|outras|contribuicao|contribuicoes|compare|comparar|"
                 r"diferenca|evolucao|variacao|lei|norma|artigo|fundamento|calcule|regime|crp)\b", texto):
        return None
    # Uma comparação explícita entre fontes ou exercícios precisa do quadro completo.
    if ("api" in texto and "csv" in texto) or len(set(re.findall(r"\b(?:19|20)\d{2}\b", texto))) > 1:
        return None
    quadro = escopo_do_quadro(mensagens)
    if not quadro:
        return None
    ultima = mensagens[-1]
    resposta = RespostaPrevidenciaria.model_validate_json(ultima.text)
    valores = quadro["valores"]
    planos = [p for p in ("Financeiro", "Previdenciário") if normalizar(p) in texto]
    if not planos:
        planos = list(valores)
    linhas = [f"{local(quadro)} · DRAA {quadro['ano']} · taxa de administração declarada"]
    for plano in planos:
        valor = valores.get(plano)
        linhas.append(f"Plano {plano}: {valor}%" if valor else f"Plano {plano}: dado ausente no retorno.")
    linhas.append(f"Cobertura: {sum(p in valores for p in planos)} de {len(planos)} planos.")
    for linha in resposta.resposta.splitlines():
        if linha.startswith(("Última consulta completa", "Fonte consultada:", "Data de atualização da API")):
            linhas.append(linha)
        elif ultima.name == CSV and linha.startswith("Base CSV CADPREV"):
            linhas.append(linha)
    resposta.resposta = "\n".join(linhas)
    fontes = [f for f in resposta.fontes if "DRAA_PLANO_CUSTEIO" in f or f.startswith("CSV CADPREV")]
    if fontes:
        resposta.fontes = fontes
    return AIMessage(content=resposta.model_dump_json())


# Nó de raciocínio — Trecho 2.2 — Descobrir a qual norma o usuário se refere
# Para interpretar “dessa norma”, a função compara as fontes da resposta anterior
# com os trechos entregues pelo PDF ou FAISS. Uma única referência permite retomar o ato.
def memoria_documental(mensagens):
    """Aceita uma citação anterior somente se a ferramenta a entregou e a resposta a citou."""
    ultima = mensagens[-2]
    if not isinstance(ultima, AIMessage) or ultima.tool_calls:
        return {}
    indice = next((i for i in range(len(mensagens) - 2, -1, -1) if isinstance(mensagens[i], HumanMessage)), -1)
    if indice < 0:
        return {}
    try:
        resposta = RespostaPrevidenciaria.model_validate_json(ultima.text)
    except ValidationError:
        return {}
    verificadas = set()
    for msg in mensagens[indice + 1:-2]:
        if not isinstance(msg, ToolMessage) or msg.status != "success":
            continue
        if msg.name in (API, CSV, "identificar_municipio"):
            return {}
        if msg.name == PDF and isinstance(msg.artifact, list):
            for ref, _, trecho in blocos_do_pdf(msg.text, msg.artifact):
                if ref in resposta.fontes and normalizar(TAXA) in normalizar(trecho):
                    verificadas.add(ato_e_artigo(ref))
        if msg.name == VETOR and isinstance(msg.artifact, dict):
            for ref, trecho in textos_entregues(msg.text, msg.artifact.get("fontes", {})).items():
                if ref in resposta.fontes and normalizar(TAXA) in normalizar(trecho):
                    verificadas.add(ato_e_artigo(trecho.splitlines()[0]))
    verificadas.discard("")
    quadro = escopo_do_quadro(mensagens[:indice + 1]) if verificadas else None
    if quadro:
        return {"quadro": quadro, "referencia": verificadas.pop() if len(verificadas) == 1 else ""}
    return {}


def responder(texto, fontes=(), avisos=(), memoria=None):
    saida = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições", resposta=texto,
        fontes=list(dict.fromkeys(fontes)), limitacoes=list(dict.fromkeys(avisos)))
    return AIMessage(content=saida.model_dump_json(), response_metadata={MARCA: memoria} if memoria else {})


# Nó de raciocínio — Trecho 2.3 — Identificar a pergunta sobre a norma da taxa
# A menção direta à taxa ou uma retomada como “esse valor” pode iniciar a
# conferência. Uma pergunta sobre outro componente segue o fluxo geral do agente.
def iniciar(mensagens):
    pergunta = normalizar_titulo(mensagens[-1].text)
    if not re.search(r"\b(?:norma|lei|fundamento|citacao|cita|dispositivo|artigo|art|lc|referencia)\b", pergunta):
        return None
    anteriores = [m for m in mensagens[:-1] if isinstance(m, HumanMessage)]
    anterior = normalizar(anteriores[-1].text) if anteriores else ""
    explicita = normalizar(TAXA) in pergunta
    retoma = re.search(r"\b(?:dess[ae]|ess[ae]|dest[ae]|est[ae])s?\b", pergunta)
    ultima = mensagens[-2] if len(mensagens) >= 2 else None
    memoria = ultima.response_metadata.get(MARCA, {}) if isinstance(ultima, AIMessage) else {}
    anterior_exclusiva = normalizar(TAXA) in anterior and not re.search(
        r"\b(?:patronal|segregacao|segurados|parcelas do ente)\b", anterior)
    if not explicita and not (retoma and (memoria or anterior_exclusiva)):
        return None
    if re.search(r"\b(?:patronal|aposentados|pensionistas|segurados ativos|ativos|segregacao|redacao|vigencia|vigente|base de calculo do ente|parcela do ente|para o ente)\b", pergunta):
        return None
    # Nó de raciocínio — Trecho 2.4 — Interpretar a ordem e as restrições de fonte
    # “Procure na API e, se faltar, no CSV” limita a conferência ao CADPREV.
    # Uma pergunta aberta admite pesquisa documental após as consultas cadastrais.
    sem_exclusoes = re.sub(r"\b(?:sem|nao use|nao consulte) (?:usar |consultar )?(?:o |os? |a |as )?"
                           r"(?:faiss|pdfs?|vetorial|texto)(?: (?:nem|e|ou) (?:os? )?(?:faiss|pdfs?|vetorial|texto))*",
                           "", pergunta)
    fontes = set(re.findall(r"\b(?:api|csv|faiss|pdfs?|vetorial|texto)\b", sem_exclusoes))
    if re.search(r"\b(?:nao use|ignore|sem usar|sem consultar|exclua)\b", sem_exclusoes):
        return None
    cadastrais = fontes & {"api", "csv"}
    if fontes - cadastrais:
        return None  # A R2 já trata pedidos exclusivos dos acervos normativos.
    restrita = bool(cadastrais or re.search(r"\b(?:apenas|somente|so|exclusivamente) (?:no |o )?cadprev\b", pergunta)
                    or sem_exclusoes != pergunta)
    if not memoria and retoma and anterior_exclusiva and len(mensagens) >= 3:
        memoria = memoria_documental(mensagens)
    escopo = dict(memoria.get("quadro") or escopo_do_quadro(mensagens) or {})
    if not escopo:
        if restrita or retoma:
            return responder("Para conferir essa citação, informe ou consulte o quadro da taxa de administração "
                             "com o ente, o exercício e o plano.")
        return None
    # Nó de raciocínio — Trecho 2.5 — Conferir o ente, o exercício e os planos retomados
    # Antes de reutilizar os valores, o Python verifica os dados citados na pergunta.
    # Retirar o ato do texto evita confundir o ano da lei com o exercício do DRAA.
    sem_ato = ATO.sub("", pergunta)
    anos = set(re.findall(r"\b(?:19|20)\d{2}\b", sem_ato))
    ente = escopo["ente"]
    outro_local = re.search(r"\b(?:de|do|da|em)\s+([a-z][a-z -]*?)/([a-z]{2})\b", pergunta)
    outro_uf = any(uf != ente["uf"].lower() for uf in re.findall(r"\b(?:do|de|da|em)\s+(df|sp|rj|mg|rs|pr|sc|go|ba|ce|pe|am|pa|al|ap|es|ma|mt|ms|pb|pi|rn|ro|rr|se|to|ac)\b", pergunta))
    mudou = outro_local and not outro_local[1].endswith(normalizar(ente["municipio"]))
    cidade = re.search(r"(?:taxa de administracao|municipio|cidade) (?:de|do|da) ([a-z ]+?)(?:[?.,/]| em | no exercicio|$)", pergunta)
    cidade_nova = cidade and not cidade[1].startswith(("plano", "rpps", "ente", "exercicio", "ano")) and (
        cidade[1].strip() not in {normalizar(ente["municipio"]), ente["uf"].lower()})
    cnpjs = {re.sub(r"\D", "", n) for n in re.findall(r"\b(?:\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})\b", pergunta)}
    if anos - {str(escopo["ano"])} or mudou or outro_uf or cidade_nova or cnpjs - {ente["cnpj"]}:
        return responder("Consulte primeiro o quadro da taxa de administração do ente e exercício agora indicados.")
    planos = [p for p in escopo["valores"] if re.search(rf"\b{re.escape(normalizar(p))}\b", pergunta)]
    pedidas = set(re.findall(r"\b(?:financeiro|previdenciario)\b", pergunta))
    if pedidas - {normalizar(p) for p in planos}:
        return responder("O quadro anterior não contém todos os planos indicados. Consulte o DRAA desses planos.")
    if planos:
        escopo["valores"] = {p: escopo["valores"][p] for p in planos}
    # Nó de raciocínio — Trecho 2.6 — Definir a citação e a primeira ferramenta
    # Se “dessa norma” ficou ambíguo, o agente pede o ato ao usuário. Com o escopo
    # definido, começa pela API, salvo quando o pedido determina apenas o CSV.
    alvo = ato_e_artigo(pergunta)
    if not alvo and re.search(r"\b(?:dessa|desta|essa|esta|daquela) (?:lei|norma)\b", pergunta):
        alvo = memoria.get("referencia", "")
        if not alvo:
            return responder("Qual norma e, se aplicável, qual artigo deseja conferir no CADPREV?")
    etapa = {"quadro": escopo, "alvo": alvo, "restrita": restrita, "usar_csv": not restrita or "csv" in fontes
             or not cadastrais, "pendentes": list(escopo["valores"])}
    primeira = CSV if cadastrais == {"csv"} else API
    return solicitar(primeira, etapa)


# Nó de raciocínio — Trecho 2.7 — Montar a chamada que o nó tools vai executar
# Para a API ou o CSV, a mensagem leva o quadro nos metadados. Para o FAISS,
# a pergunta inclui ente, exercício, valores por plano e referências já encontradas.
# Para os PDFs locais, a pesquisa usa o ente e a expressão “taxa de administração”.
def solicitar(nome, etapa):
    quadro = etapa["quadro"]
    if nome in (API, CSV):
        args = {"ente": "", "uf": "", "exercicio": quadro["ano"], "categoria": "Ente"}
        if nome == API:
            args.update(tipo_consulta="draa", fonte_draa="api")
    elif nome == VETOR:
        contexto = ", ".join(f"plano {p} {v}%" for p, v in quadro["valores"].items())
        refs = [ref for fonte in ("api", "csv") for grupo in etapa.get(fonte, {}).get("citacoes", {}).values()
                for ref in grupo]
        args = {"ente_da_norma": local(quadro), "objetivo": "geral", "expressoes_pdf": [TAXA.lower()],
                "pergunta": f"Qual norma disciplina a taxa de administração do RPPS de {local(quadro)} "
                            f"no exercício {quadro['ano']} ({contexto})? Verificar teto e percentual aplicado. "
                            + " ".join(dict.fromkeys([*refs, etapa["alvo"]]))}
        pares = {}
        for ref in [*refs, etapa["alvo"]]:
            texto = normalizar_titulo(ref)
            ato, artigo = ATO.search(texto), ARTIGO.search(texto)
            if ato and artigo:
                pares[(ato.group(), artigo[1])] = {"norma": ato.group(), "artigo": artigo[1]}
        args["referencias_artigos"] = list(pares.values())
    else:
        args = {"ente": local(quadro), "expressao": TAXA.lower(), "norma": ""}
    pedido = chamada(nome, args)
    motivo = f"Python — conferência da taxa de administração, {local(quadro)}, exercício {quadro['ano']}"
    return AIMessage(content="", tool_calls=[pedido], response_metadata={
        MARCA: etapa, "origens_chamadas": {pedido["id"]: motivo}})


# Nó de raciocínio — Trecho 2.8 — Verificar o que o artigo recuperado permite afirmar
# A função confronta os trechos entregues pela ferramenta com os valores do
# quadro. Um artigo que menciona um teto pode ser citado, mas o teto por si só
# deixa pendente a confirmação do percentual exato de cada plano no exercício.
def evidencias_documentais(msg, quadro):
    if msg.status != "success":
        return []
    if msg.name == PDF and isinstance(msg.artifact, list):
        blocos = [(ref, corpo, "") for ref, _, corpo in blocos_do_pdf(msg.text, msg.artifact)]
    elif msg.name == VETOR and isinstance(msg.artifact, dict):
        fontes = msg.artifact.get("fontes", {})
        ente = quadro["ente"]
        prefixos = prefixos_do_ente({"ambito": "distrital" if ente["uf"] == "DF" else "municipal",
                                    "ente": ente["municipio"], "uf": ente["uf"]})
        blocos = [(ref, corpo, fontes[ref]) for ref, corpo in textos_entregues(msg.text, fontes).items()
                  if ref.startswith(tuple(prefixos))]
    else:
        return []
    evidencias = []
    for ref, corpo, url in blocos:
        corpo = re.sub(r"~~.*?~~", "", corpo, flags=re.S).replace("*", "")
        artigos = list(CABECALHO.finditer(corpo))
        for i, art in enumerate(artigos):
            trecho = " ".join(corpo[art.start():artigos[i + 1].start() if i + 1 < len(artigos) else None].split())
            texto = normalizar(trecho)
            if not re.search(r"taxa de administracao\b", texto) or not re.search(r"\d\s*%", texto):
                continue
            if not re.search(r"\b(?:rpps|regime proprio|orgao gestor|unidade gestora)\b", texto):
                continue
            if re.search(r"\b(?:revogad|suspens|credenciamento|benchmark)\w*", texto):
                continue
            teto = bool(re.search(r"\b(?:ate|maxim[oa]|teto|limite|limitad[oa])\b", texto))
            # Só dispense a complementação se o dispositivo for explícito para o recorte todo.
            taxas = {percentual(v) for v in re.findall(r"(\d+(?:[,.]\d+)?)\s*%", texto)}
            valores = quadro["valores"]
            completa = (not teto and taxas == {percentual(v) for v in valores.values()} and len(taxas) == 1
                        and re.search(rf"\bexercicio (?:financeiro )?de {quadro['ano']}\b", texto)
                        and all(normalizar(p) in texto for p in valores)
                        and re.search(r"taxa de administracao.{0,100}?(?:fica fixada|e fixada|sera de|e de)\s+\d", texto))
            titulo = ato_e_artigo(ref) or ato_e_artigo(corpo.splitlines()[0] + ", art. " + art[1])
            evidencias.append({"fonte": ref, "origem": "PDF local" if msg.name == PDF else "FAISS nacional", "url": url, "trecho": trecho[:850], "teto": teto,
                               "completa": bool(completa), "referencia": titulo})
    return evidencias


# Nó de raciocínio — Trecho 2.9 — Montar a resposta com as fontes que foram consultadas
# O resultado reúne os valores do DRAA, as citações por plano e as limitações
# de cada fonte. O quadro fica disponível para uma nova pergunta na mesma sessão.
def finalizar(etapa):
    quadro = etapa["quadro"]
    linhas = [f"{local(quadro)} — DRAA {quadro['ano']}, envio {quadro['envio']}.",
              "Taxa de administração declarada: " + ", ".join(f"plano {p} {v}%" for p, v in quadro["valores"].items()) + "."]
    if etapa["alvo"]:
        linhas.append("Citação procurada: " + etapa["alvo"] + ".")
    fontes, avisos = [], list(etapa.get("avisos", []))
    for nome in ("api", "csv"):
        if nome in etapa:
            resultado = etapa[nome]
            linhas.extend(descrever_resultado(resultado, nome.upper(), resultado["planos_consultados"]))
            fontes.extend(resultado["fontes"])
            avisos.extend(resultado["falhas"])
    documentos = etapa.get("documentos", [])
    for doc in documentos:
        linhas.append(f"{doc['fonte']} — {doc['trecho']}")
        fontes.extend(f for f in (doc["fonte"], doc["url"]) if f)
    if documentos and not etapa["restrita"] and not etapa["alvo"]:
        linhas = []
        fontes = []
        for doc in documentos:
            linhas.append(f"{doc['fonte']} — {doc['trecho']}")
            fontes.append(f"{doc['origem']} — {doc['fonte']}" + (f" — {doc['url']}" if doc['url'] else ""))
        if any(d["teto"] for d in documentos):
            linhas.append("O artigo estabelece um teto. O fundamento do valor exato por plano requer confirmação.")
        if not any(d["completa"] for d in documentos):
            avisos.append("Fundamento do percentual exato por plano e exercício pendente de confirmação.")
        dados = ", ".join(f"plano {p}: {v}%" for p, v in quadro["valores"].items())
        linhas.append(f"DRAA de {local(quadro)}, exercício {quadro['ano']} — {dados}.")
        fonte_quadro = "CSV CADPREV" if quadro["origem_envio"] == "csv" else "API CADPREV"
        fontes.append(f"{fonte_quadro} — DRAA {quadro['ano']}, envio {quadro['envio']}")
        refs = {doc["referencia"] for doc in documentos if doc["referencia"]}
        return responder("\n".join(linhas), fontes, avisos, {"quadro": quadro,
                         "referencia": refs.pop() if len(refs) == 1 else ""})
    if etapa["restrita"]:
        if etapa["pendentes"]:
            linhas.append("A citação específica da taxa ficou sem confirmação no CADPREV para: "
                          + ", ".join(etapa["pendentes"]) + ".")
    elif any(d["completa"] for d in documentos):
        linhas.append("O dispositivo recuperado menciona expressamente o exercício, os planos e o percentual.")
    elif documentos:
        if any(d["teto"] for d in documentos):
            linhas.append("O texto recuperado contém um limite. A coincidência com o percentual do DRAA "
                          "não comprova a fixação desse valor exato em cada plano.")
        avisos.append("Fundamento do percentual exato por plano e exercício pendente de confirmação.")
    else:
        avisos.append("Fundamento específico da taxa não confirmado nos trechos recuperados.")
    consultadas = " e ".join(n.upper() + " CADPREV" for n in ("api", "csv") if n in etapa)
    linhas.append(rodape_das_bases(consultadas, etapa.get("api", {}).get("datas")))
    referencias = {d["referencia"] for d in documentos if d["referencia"]}
    if not referencias:
        referencias = {ato_e_artigo(ref) for nome in ("api", "csv")
                       for refs in etapa.get(nome, {}).get("citacoes", {}).values() for ref in refs} - {""}
    return responder("\n".join(linhas), fontes, avisos, {"quadro": quadro,
                     "referencia": referencias.pop() if len(referencias) == 1 else etapa["alvo"]})


# Nó de raciocínio — Trecho 2.10 — Decidir o próximo passo após cada mensagem
# Este é o ponto chamado por model_node na etapa 7C do notebook. Uma fala
# do usuário entra em iniciar. Um retorno só continua esta conferência se o ID
# corresponder ao pedido anterior e seus metadados identificarem a etapa.
def continuar_conferencia_da_taxa(mensagens):
    ultima = mensagens[-1]
    if isinstance(ultima, HumanMessage):
        return iniciar(mensagens)
    if not isinstance(ultima, ToolMessage) or len(mensagens) < 2:
        return None
    pedido = mensagens[-2]
    if not isinstance(pedido, AIMessage) or not pedido.tool_calls or ultima.tool_call_id != pedido.tool_calls[0]["id"]:
        return None
    contexto = pedido.response_metadata.get(MARCA)
    if not contexto or "pendentes" not in contexto:
        return None
    etapa = dict(contexto)
    if ultima.name in (API, CSV):
        # Uma citação confirmada retira o plano da lista de pendências. Se a API
        # deixou planos pendentes e o pedido admite CSV, o nó prepara esse complemento.
        resultado = (ultima.artifact or {}).get(MARCA) if isinstance(ultima.artifact, dict) else None
        if not resultado:
            resultado = novo_resultado()
            resultado["falhas"] = [f"{ultima.name}: a ferramenta não devolveu uma conferência utilizável."]
        chave = "api" if ultima.name == API else "csv"
        etapa[chave] = {**resultado, "planos_consultados": etapa["pendentes"]}
        etapa["pendentes"] = [p for p in etapa["pendentes"] if not resultado["citacoes"].get(p)]
        if ultima.name == API and etapa["pendentes"] and etapa["usar_csv"]:
            return solicitar(CSV, etapa)
        return finalizar(etapa) if etapa["restrita"] else solicitar(VETOR, etapa)
    # Na pesquisa aberta, os planos e o ato procurado continuam valendo. Um artigo
    # suficiente no FAISS permite encerrar. Caso contrário, o próximo pedido é de PDF.
    docs = evidencias_documentais(ultima, etapa["quadro"])
    if etapa["alvo"]:
        docs = [d for d in docs if corresponde(d["referencia"], etapa["alvo"])]
    etapa["documentos"] = [*etapa.get("documentos", []), *docs]
    if not docs and (ultima.status == "error" or "consulta incompleta" in normalizar(ultima.text)):
        etapa["avisos"] = [*etapa.get("avisos", []), f"{ultima.name}: consulta documental incompleta."]
    if ultima.name == VETOR and not any(d["completa"] for d in docs):
        return solicitar(PDF, etapa)
    return finalizar(etapa)
