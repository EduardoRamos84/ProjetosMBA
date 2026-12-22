"""Componentes da v140 · conferencia. Carregados em espaço próprio por montagem.py.
As definições de estudo correspondentes permanecem visíveis no notebook.
"""

from copy import deepcopy
from v140 import supervisao as sup21
from langgraph.types import Command, interrupt


class Estado21(EstadoAtendimento19):
    candidata_21: AIMessage | None
    auditoria_21: dict


def auditoria_do_turno_21(state):
    pergunta, leituras = sup21.separar(state["messages"])
    a = state.get("auditoria_21") or {}
    if a.get("id") == pergunta.id and a:
        return deepcopy(a)
    original = pergunta.additional_kwargs.get("original_95", pergunta.text)
    evento = sup21.evento("usuario", "supervisionar_atendimento", "pergunta", texto=original)
    if "original_95" in pergunta.additional_kwargs:
        evento["data_payload"].update(interpretada=pergunta.text, pedido=pergunta.additional_kwargs.get("pedido_95"))
    return dict(id=pergunta.id, pergunta=original, eventos=[evento], contas=[],
                revisoes=0, tentativas=[], leituras=[], status=None)


def registrar_retorno_21(state, a):
    origem = a.pop("aguarda", None)
    if not origem:
        return
    if origem == "cooperar":
        resultado = state["resultado_19"]
        for envelope in resultado.get("episodic_memory", []):
            a["eventos"].append(sup21.evento(envelope["sender"], "detectar_conflito",
                "parecer", envelope=envelope))
        dados = {k: resultado.get(k) for k in ("task_id", "conflitos", "arbitragem", "revisao")}
        if resultado.get("consenso_36"):
            debate=resultado["consenso_36"]
            a.setdefault("consenso_36",[]).append(debate)
            a["eventos"].append(sup21.evento("detectar_conflito","consenso_ponderado","revisão",decisao=debate["decisao"],tarefa=debate["tarefa"]))
    else:
        leituras = sup21.separar(state["messages"])[1]
        leituras += list((state.get("retornos_48") or {}).values())
        novas = {}
        for m in leituras:
            if m.tool_call_id not in a["leituras"]:
                novas[m.tool_call_id] = {"ferramenta": m.name, "estado": m.status}
        a["leituras"].extend(novas)
        dados = {"leituras": novas, "revisao": a["revisoes"], "equipe": origem}
    a["eventos"].append(sup21.evento(origem, "supervisionar_atendimento", "retorno", **dados))


def supervisionar_21(state, config: RunnableConfig):
    a = auditoria_do_turno_21(state)
    registrar_retorno_21(state, a)
    revisao = state.get("correcao_21") or {}
    if revisao.get("pronta"):
        candidata = AIMessage.model_validate(revisao["candidata"])
        dados = {"correcao_21": {}}
    else:
        comando = supervisionar_19(state, config)
        dados = dict(comando.update or {})
        if comando.goto != END:
            a["aguarda"] = comando.goto
            a["eventos"].append(sup21.evento("supervisionar_atendimento", comando.goto,
                "delegacao", tarefa=comando.goto, turno=a["id"]))
            return Command(update={**dados, "auditoria_21": a}, goto=comando.goto)
        # Ainda não enviar a proposta ao histórico que o usuário e a próxima pergunta leem.
        candidata = dados.pop("messages")[-1]
        obj = sup21.ler_resposta(candidata.text)
        a["inicial"] = obj.model_dump() if obj else {"formato": "inválido"}
    a["eventos"].append(sup21.evento("supervisionar_atendimento", "conferir_resposta",
        "proposta", revisao=a["revisoes"], turno=a["id"]))
    return Command(update={**dados, "candidata_21": candidata, "auditoria_21": a},
                   goto="conferir_resposta")

extensoes_95["sup21"] = sup21

def proxima_leitura_21(state, erros):
    if not set(erros).intersection({"fonte_nao_lida", "falta_fonte", "vigencia_sem_prova", "citacao_sem_apoio"}):
        return None
    atual = turno(state["messages"])
    pergunta = atual[0].text
    if EXCLUSIVA.search(normalizar_nome(pergunta)) or re.search(
            r"https?://|\b(?:sem|exceto|somente|apenas|exclusivamente|nao use|nao consulte)\b", sup21.chave(pergunta)):
        return None
    proibidas = set(fontes_do_pedido_9(pergunta)[1])
    permitidas = {"consulta_texto", WEB_OFICIAL} - proibidas
    for m in atual:
        plano = getattr(m, "response_metadata", {}).get("pesquisa_geral_62")
        if plano:
            permitidas.intersection_update(plano["fontes"])
    chamadas = [c for m in atual if isinstance(m, AIMessage) for c in m.tool_calls]
    locais = {str(c["args"].get("ente_da_norma") or c["args"].get("ente") or "").strip()
              for c in chamadas if c["name"] in {"consulta_vetorial", "consulta_texto", WEB_OFICIAL}}
    locais.discard("")
    if len(locais) != 1:
        return None
    ente = locais.pop()
    fontes = {c["name"] for c in chamadas}
    if "consulta_texto" in permitidas and "consulta_vetorial" in fontes and "consulta_texto" not in fontes and WEB_OFICIAL not in fontes:
        return chamada_42("consulta_texto", ente=ente, expressao=pergunta[:360], por_assunto=True)
    if WEB_OFICIAL in permitidas and {"consulta_vetorial", "consulta_texto"} <= fontes and WEB_OFICIAL not in fontes:
        return chamada_42(WEB_OFICIAL, ente=ente, assunto=pergunta[:360], url="", artigo="")
    return None


def revisar_pela_equipe_21(state, config, papel):
    tarefa = state["correcao_21"]
    controle = tarefa["controle"]
    candidata = AIMessage.model_validate(tarefa["candidata"])
    obj = sup21.ler_resposta(candidata.text)
    novas = []
    chamada = tarefa.get("leitura")
    if chamada:
        pedido = AIMessage(content="", tool_calls=[chamada])
        dados = {"pedido_48": pedido, "retornos_48": {}}
        novas = executar_leitura_48(state, dados, chamada["id"], config)["messages"]
        leitura = novas[-1]
        if leitura.status == "success" and not (isinstance(leitura.artifact, dict) and leitura.artifact.get("sem_evidencia")):
            # Só acrescentar um trecho efetivamente lido. A nova versão volta à mesma conferência.
            itens = leituras_municipais_42(leitura)
            item = next((e for e in itens if e.get("fonte") and e.get("trecho")), None)
            if item:
                obj = obj.model_copy(update={
                    "resposta": "Trecho localizado na revisão\n«" + item["trecho"][:850] + "»",
                    "fontes": [item["fonte"]],
                    "limitacoes": ["A leitura adicional documenta o trecho. A conclusão original continua pendente."]})
    else:
        obj = sup21.corrigir(obj, controle, state["messages"])
    nova = candidata.model_copy(update={"content": obj.model_dump_json()})
    resultado = {"pronta": True, "papel": papel, "candidata": nova.model_dump()}
    dados = {"correcao_21": resultado}
    if novas:
        dados["messages"] = novas
    return Command(update=dados, goto=END)


def ressalvas_prefeituras_95(obj, leituras, limites):
    """A consulta à ficha e a prova de exercício em uma data são evidências distintas."""
    fichas = {}
    for m in leituras:
        if m.name!=WEB_OFICIAL or m.status!="success" or not isinstance(m.artifact,dict):
            continue
        local = m.artifact.get("ente") or {}
        ficha = m.artifact.get("titular_municipal") or {}
        if not isinstance(local,dict) or not isinstance(ficha,dict):
            continue
        if not all(local.get(c) for c in ("municipio","uf","cnpj")) or not ficha.get("nome"):
            continue
        try:
            data = date.fromisoformat(ficha.get("consulta",""))
        except (TypeError,ValueError):
            continue
        alvo = local["municipio"]+"/"+local["uf"]
        nome = sup21.chave(ficha["nome"])
        rotulo = sup21.chave(alvo)
        retorno = sup21.ler_resposta(m.text)
        if not retorno or nome not in sup21.chave(retorno.resposta):
            continue
        if not any(sup21.chave(l).startswith(rotulo+" ") and nome in sup21.chave(l)
                   for l in obj.resposta.splitlines()):
            continue
        from v140.autoridades import conferir as conferir_cadastro_95
        if not any((f.startswith("Prefeitura · ficha do cargo — https://") or conferir_cadastro_95(ficha,local,f)) and f in retorno.fontes
                   and any(sup21.chave(s).startswith(rotulo+" ") and s.endswith(f) for s in obj.fontes)
                   for f in m.artifact.get("fontes",[])):
            continue
        from v140.controle_turno import conferir_prefeito
        do_ente = [x for x in leituras if isinstance(x.artifact,dict)
                   and isinstance(x.artifact.get("ente"),dict)
                   and x.artifact["ente"].get("cnpj")==local["cnpj"]]
        prova = conferir_prefeito((local["municipio"],local["uf"]),do_ente)
        if prova.fontes and nome in sup21.chave(prova.resposta):
            fichas[rotulo] = (alvo, data)
    saida = []
    for item in limites:
        if any(sup21.chave(item)==sup21.chave(f"{alvo} · O cadastro não confirmou a identificação do cargo.")
               for alvo,dia in fichas.values()):
            continue
        # Agrupar só ausências genéricas. Divergências, documentos, períodos e falhas ficam intactos.
        generica = re.fullmatch(r"(.+?/[a-z]{2})[ :·]+falta (?:passagem de )?fonte(?: citavel)? que "
            r"(?:confirme|comprove) (?:o nome de )?quem (?:exerce|ocupa|ocupava|exercia) a prefeitura"
            r"(?: na data (?:solicitada|consultada)| atualmente)?\.?", sup21.chave(item))
        if generica and generica[1] in fichas:
            continue
        lacuna = re.fullmatch(r"(.+?/[a-z]{2})[ :·]+falta (?:passagem de )?fonte(?: citavel)? que "
            r"(?:confirme|comprove) (?:o nome de )?quem (?:exercia|ocupava) a prefeitura em "
            r"(\d{4}-\d\d-\d\d)\.?", sup21.chave(item))
        if lacuna:
            rotulo, dia = lacuna.groups()
            if rotulo in fichas and fichas[rotulo][1].isoformat()==dia:
                continue
            prefixo = re.match(r"^(.+?/[A-Za-z]{2})\b", item)
            item = (prefixo[1] if prefixo else rotulo)+" · exercício do cargo em "+dia+" sem confirmação."
        if item not in saida:
            saida.append(item)
    # A fonte e a data já acompanham cada nome. Manter lacunas legais e temporais específicas.
    return list(dict.fromkeys(saida))


def ligar_ressalvas_95(obj, leituras):
    """Ligar a menção de artigo ao ato lido, sem presumir vigência nem misturar diplomas."""
    referencias = list(obj.fontes)
    faltas = []
    docs = [e for m in leituras for e in leituras_municipais_42(m)
            if e.get("fonte") and not e.get("so_pista") and not ato_individual_47(e)
            and (m.name != WEB_OFICIAL or leitor_web_31.url_oficial(e.get("url","")))]
    for aviso in obj.limitacoes:
        t = normalizar_nome(aviso)
        arts = set(re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)\b",t))
        atos = atos_mencionados(aviso)
        organica = bool(re.search(r"lei organica|\blom\b",t))
        for art in arts:
            achadas = set()
            for doc in docs:
                ref = doc["fonte"]
                rotulo = normalizar_nome(ref)
                if not re.search(r"\bart(?:igo)?\.?\s*"+re.escape(art)+r"(?!\d|-[a-z])",rotulo):
                    continue
                if organica and "lei organica" not in rotulo:
                    continue
                if atos and not atos.intersection(atos_mencionados(doc.get("ato") or ref)):
                    continue
                achadas.add(ref)
            if len(achadas)==1 and (organica or atos or achadas.intersection(referencias)):
                referencias.extend(sorted(achadas-set(referencias)))
            elif not achadas.intersection(referencias):
                faltas.append(f"Art. {art} · referência pendente de identificação inequívoca no material examinado.")
    if referencias==obj.fontes and not faltas:
        return obj
    texto = obj.resposta
    novas = referencias[len(obj.fontes):]
    if novas:
        texto += "\nLeituras citadas nas ressalvas, sem confirmação de aplicabilidade:\n" + "\n".join("• "+f for f in novas)
    return obj.model_copy(update={"fontes":referencias, "resposta":texto,
        "limitacoes":sup21.unicos(obj.limitacoes+faltas)})


def conferir_recorte_95(obj, pergunta, leituras):
    """Confrontar ressalvas com a prova do próprio turno. O parecer original fica no histórico."""
    geral = calculo_geral_95(pergunta)
    carencia = pedido_carencia_95(pergunta)
    if transicao_municipal_95(pergunta):
        vinculada = ligar_ressalvas_95(obj, leituras)
        vinculos = ["Vínculos entre ressalvas e documentos do turno conferidos."] if vinculada!=obj else []
        obj = vinculada
        # Comparar só a mesma lacuna. Preservar atos, datas, entes e requisitos distintos.
        def recorte(frase):
            p = sup21.chave(frase)
            if not (p.startswith("falta prova normativa") and "integralidade" in p and "paridade" in p):
                return None
            if re.search(r"idade minima|cargo|tempo de|pedagio|pontos|excecao|revog|contrad|prazo|diverg|url|http|vigencia d|emenda|decreto",p):
                return None
            ato = re.findall(r"\b(?:lc|lei complementar)\s*(?:n[.oº]*\s*)?(\d+/\d{4})", p)
            if len(ato)!=1 or not re.search(r"nao (?:esclarece|resolve|comprova|confirma)",p):
                return None
            # Só substituir uma observação genérica por outra que também especifique o artigo.
            return ato[0], set(re.findall(r"\b(?:19|20)\d{2}\b|\b\w+/[a-z]{2}\b|\bart(?:igo)?\.?\s*\d+",p))
        dados = [(frase,recorte(frase)) for frase in obj.limitacoes]
        manter = [frase for frase,ch in dados if not ch or not any(
            outro and ch[0]==outro[0] and ch[1]<outro[1] and "art" not in " ".join(ch[1])
            and any(i.startswith("art") for i in outro[1])
            and {i for i in ch[1] if i.isdigit()}=={i for i in outro[1] if i.isdigit()}
            and ("transicao" not in sup21.chave(frase) or "transicao" in sup21.chave(obj.resposta+" "+outra))
            for outra,outro in dados)]
        if len(manter)<len(dados):
            vinculos.append("Mantida a ressalva com identificação do dispositivo examinado.")
        # Agrupar só a lacuna repetida sobre a mesma data de ingresso. Manter qualificações e dados individuais.
        ano = ano_ingresso_95(pergunta)
        agrupadas, detalhes = [], []
        for frase in manter:
            cabeca, sep, complemento = frase.partition(";")
            normal = sup21.chave(cabeca)
            if (ano and sep and complemento.strip() and str(ano) in normal
                and re.fullmatch(r"falta prova da regra de transicao aplicavel (?:ao ingresso em |a quem ingressou em )"
                    +re.escape(str(ano))+r"(?: e|,) de seus requisitos(?: para integralidade e paridade| e da situacao funcional e previdenciaria do servidor)?",normal)):
                agrupadas.append(frase)
                detalhes.append(complemento.strip())
        if len(agrupadas)>1:
            texto = f"Falta comprovar a regra de transição aplicável ao ingresso em {ano} e seus requisitos"
            if any("integralidade e paridade" in sup21.chave(s) for s in agrupadas):
                texto += " para integralidade e paridade"
            if any("situacao funcional" in sup21.chave(s) for s in agrupadas):
                texto += ", além da situação funcional e previdenciária do servidor"
            complementos = [s[0].upper()+s[1:] for s in sup21.unicos(detalhes)]
            manter = [f for f in manter if f not in agrupadas]+[texto+". "+" ".join(complementos)]
            vinculos.append("Ressalvas do mesmo ingresso reunidas com as condições específicas.")
        if manter!=obj.limitacoes:
            return obj.model_copy(update={"limitacoes":manter}), vinculos
        return obj, vinculos
    if not (carencia or geral):
        return obj, []
    texto = sup21.chave(obj.resposta)
    notas, motivos = [], []
    if carencia:
        # Reproduzir a extração com os artigos completos e seus rótulos originais.
        conferido = False
        for m in leituras:
            if m.name != "consulta_vetorial":
                continue
            extraida = demonstrar_carencia_95(m)
            r = sup21.ler_resposta(extraida.text) if extraida else None
            if r and r.resposta == obj.resposta and r.fontes and set(r.fontes) <= set(obj.fontes):
                conferido = True
                break
        for item in obj.limitacoes:
            p = sup21.chave(item)
            # Corrigir somente ressalvas sobre o recorte já confrontado com os originais.
            arts = set(re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)\b",p))
            recorte = re.search(r"\b(?:recorte|passage\w*|trecho\w*|nao foi fornecido)\b",p)
            ressalva_de_texto = (arts == {"26"} and recorte and sup21.incompletude_95(p)
                and re.search(r"inciso ii\b|26\s*,\s*ii\b|dispensa de carencia",p))
            outro_ponto = re.search(
                r"vigenc|vigente|atualiz|diverg|alterac|revog|outro|data|conflit|lista de|individual|inciso (?!ii\b)"
                r"|\b(?:lei|decreto|portaria|segurado|reingresso|doencas?|filiacao|pericia|qualidade|prazo|alterada)\b"
                r"|\b(?:19|20)\d{2}\b|https?://|§|(?:,| e )\s*(?:i|iii|iv|v|vi)\b|\b(?:mas|tambem|porem)\b",p)
            if conferido and ressalva_de_texto and not outro_ponto:
                motivos.append("A referência e o inciso de dispensa foram reconferidos nos trechos da consulta.")
                continue
            notas.append(item)
        if not conferido and re.search(r"dispensa de carencia|independe de carencia|\bart(?:igo)?\.?\s*26\b|isencao de carencia",texto):
            notas.append("Falta confirmar a correspondência dos incisos com as referências da resposta.")
    else:
        # Considerar apenas passagens citadas na resposta, sem adotar uma tabela por omissão.
        citadas = [sup21.chave(d["trecho"]) for d in leituras_gerais_62(leituras).values()
                   if d["fonte"] in obj.fontes]
        prova = any("faixa" in t and re.search(r"somatorio|soma das|incidindo cada aliquota",t) for t in citadas)
        explica = ("faixa" in texto and re.search(r"somam|soma d|somator",texto)
                   and re.search(r"cada |aplica|incid",texto))
        apoiada = prova and explica and not re.search(r"\d\s*%|r\$\s*\d",texto)
        if "escalonad" in texto:
            apoiada = apoiada and any("escalonad" in t and "aliquota unica" in t for t in citadas)
        escopo = "As faixas, os valores e o método aplicáveis a um ente dependem de sua legislação e do período."
        for item in obj.limitacoes:
            p = sup21.chave(item)
            local = re.search(r"legislacao local|lei (?:do ente|de cada)|municipio especifico|identificar o ente|tabela.{0,50}(?:uniao|exemplo|estado|municipio|ente)|faixas aplicaveis aos regimes proprios estaduais e municipais", p)
            if (apoiada and local and not re.search(
                    r"diverg|contrad|revog|art\.|inciso|incompat|outra fonte|nao foi possivel acessar|http|prazo|excecao|incomplet|percentual incorreto|erro|desconto|isencao|contraparti", p)):
                notas.append(escopo)
                motivos.append("A definição por faixas foi localizada. A aplicação local foi delimitada.")
            else:
                notas.append(item)
        generica = "A pesquisa não confirmou todos os itens solicitados."
        if apoiada and escopo in notas and all(x in (generica,escopo) for x in notas):
            notas = [escopo]
        if not apoiada and explica:
            notas.append("Falta confirmar o suporte documental do cálculo e das modalidades descritas.")
        if apoiada and escopo not in notas:
            notas.append(escopo)
    return obj.model_copy(update={"limitacoes":sup21.unicos(notas)}), sup21.unicos(motivos)


def ajustar_proposta_95(candidata, mensagens):
    """Usar apenas dados já lidos. Não substituir uma comparação por uma única fonte."""
    obj = sup21.ler_resposta(candidata.text)
    if not obj:
        return candidata, []
    pergunta, leituras = sup21.separar(mensagens)
    original = obj
    motivos = []
    from v140.provas_33 import limpar_limite
    obj=limpar_limite(obj)
    if obj!=original:motivos.append("Citação delimitada antes do cabeçalho seguinte.")
    atual = turno(mensagens)
    from v140.integridade_128 import reconciliar,perde_obrigacoes
    obj,ajuste=reconciliar(obj,atual)
    if ajuste:motivos.append(ajuste)
    # A síntese não pode perder os períodos já conferidos. Nunca usar leituras de outro turno.
    historico = next((m for m in atual if isinstance(m,AIMessage)
                       and m.response_metadata.get("dirigida_95")=="historico"),None)
    if historico and not any(re.search(r"conflito|diverg",sup21.chave(l)) for l in obj.limitacoes):
        quadro = consolidar_historicos_30(historico,atual)
        if quadro.response_metadata.get("itens_respondidos"):
            obj = RespostaPrevidenciaria.model_validate_json(quadro.text)
            motivos.append("Histórico recomposto por ente com os períodos e as datas das leituras deste turno.")
    pedido = next((m.response_metadata["pedido_composto_26"] for m in atual if isinstance(m, AIMessage)
                   and m.response_metadata.get("pedido_composto_26")), None)
    if (pedido and set(pedido.get("campos", [])) == {"draa", "pdf"}
            and sup21.lacunas_pedido_95(pergunta.text, obj)):
        por_fonte = {m.name: m for m in leituras}
        if {API18, "consulta_texto"} <= por_fonte.keys() and set(por_fonte) <= {API18, CSV18, 'consulta_texto'} and len(leituras)==len(por_fonte):
            parecer = conferir_taxa_e_pdf(pedido, por_fonte)
            if parecer["comparacao_taxa"] and not parecer["pendencias"]:
                recuperada = sup21.ler_resposta(redigir_taxa_e_pdf(parecer).text)
                if recuperada and not perde_obrigacoes(obj,recuperada) and not sup21.lacunas_pedido_95(pergunta.text, recuperada):
                    obj = recuperada.model_copy(update={"limitacoes": sup21.unicos(recuperada.limitacoes + obj.limitacoes)})
                    motivos.append("Comparação recomposta com as duas leituras do turno.")
    # Reter fontes preparatórias no histórico e solicitar ato publicado para a conclusão.
    if any(preparatorio_95(f) for f in obj.fontes):
        obj = obj.model_copy(update={"resposta":"Há referência a documento preparatório. A regra depende de confirmação no ato publicado.",
              "fontes":[f for f in obj.fontes if not preparatorio_95(f)],
              "limitacoes":sup21.unicos(obj.limitacoes+["Falta confirmação em ato definitivo."])})
        motivos.append("Referência preparatória retirada da conclusão.")
    if pedido_de_prefeitos_13(pergunta.text):
        # Reunir as leituras vinculadas aos pedidos, sem perder uma das fichas na síntese.
        pedidos = [m for m in atual if isinstance(m,AIMessage) and m.response_metadata.get("par_de_prefeitos_12")]
        locais = {}
        for m in pedidos:
            ente = m.response_metadata.get(MARCA18,{}).get("ente") or {}
            if ente.get("cnpj"):
                locais[ente["cnpj"]] = ente
        if len(locais)==2 and not any(re.search("conflito|diverg",sup21.chave(l)) for l in obj.limitacoes):
            parecer = conferir_prefeitos_13(list(locais.values()),pedidos,leituras)
            if len(parecer["itens_conferidos"])==2 and len(parecer["linhas"])==2:
                assinados = [m for m in leituras if m.name==WEB_OFICIAL and m.status=="success"
                             and isinstance(m.artifact,dict) and m.artifact.get("titular_municipal")]
                if len(assinados)==2 and all(any(
                        (m.artifact.get("ente") or {}).get("cnpj")==e["cnpj"]
                        and isinstance(m.artifact["titular_municipal"],dict) and m.artifact["titular_municipal"].get("nome")
                        and m.artifact["titular_municipal"]["nome"] in linha
                        and any(f in m.text for f in m.artifact.get("fontes",[]) if f)
                        for m in assinados) for e,linha in zip(locais.values(),parecer["linhas"])):
                    obj=obj.model_copy(update={"resposta":"\n".join(parecer["linhas"]),
                        "fontes":parecer["fontes"],"limitacoes":sup21.unicos(parecer["pendencias"]+obj.limitacoes)})
                    motivos.append("Nomes reunidos pelas fichas do mesmo turno e pelos respectivos CNPJs.")
        urls = [f.split(" — ")[-1] for f in obj.fontes if " · Prefeitura · ficha do cargo — " in f]
        refs = [f for f in obj.fontes if not (f.startswith("Prefeitura · ficha do cargo — ") and f.split(" — ")[-1] in urls)]
        if refs!=obj.fontes:
            obj=obj.model_copy(update={"fontes":refs})
            motivos.append("Uma identificação por ficha municipal.")
    if sup21.conclusoes_opostas_95(obj.resposta):
        obj = obj.model_copy(update={"resposta":"Há conclusões incompatíveis. A conclusão depende de nova conferência.",
            "limitacoes":sup21.unicos(obj.limitacoes+["Falta confirmação de uma conclusão única nas fontes consultadas."])})
        motivos.append("Conclusões incompatíveis retidas.")
    coerente = sup21.situacao_crp_95(obj, leituras)
    coerente = sup21.conferir_crp_95(pergunta.text, coerente, leituras)
    if coerente != obj:
        motivos.append("Situação do CRP conferida com o registro do turno.")
    obj = coerente
    if (obj.regime=="A esclarecer" and obj.assunto=="Custeio e contribuições"
            and "patronal" in sup21.chave(obj.resposta) and "rgps" not in sup21.chave(pergunta.text)
            and not re.search(r"\b(?:rgps|rpc)\b",sup21.chave(obj.resposta))):
        # O regime identifica a declaração. Não determina a filiação de uma pessoa.
        apoio, _ = sup21.suporte(mensagens, obj.fontes)
        if re.search(r"\bdraa\b", sup21.chave(apoio)) and any(
                "cadprev" in sup21.chave(f) and "custeio" in sup21.chave(f) and f in apoio for f in obj.fontes):
            obj = obj.model_copy(update={"regime":"RPPS"})
            motivos.append("Regime identificado pelo DRAA de custeio citado no atendimento.")
    obj, recorte = conferir_recorte_95(obj, pergunta.text, leituras)
    motivos.extend(recorte)
    lacunas = sup21.lacunas_pedido_95(pergunta.text, obj)
    regimes = regimes_da_comparacao_95(pergunta.text)
    if regimes:
        ausentes = faltam_regimes_95({"regimes_95":regimes}, obj.resposta.splitlines())
        if ausentes:
            lacunas.append("Falta comprovação para comparar " + ", ".join(ausentes) + " com os demais regimes.")
    limites = sup21.compactar_ressalvas_95(obj.limitacoes + lacunas)
    if pedido_de_prefeitos_13(pergunta.text):
        limites = ressalvas_prefeituras_95(obj, leituras, limites)
        entes = par_explicito_95(pergunta.text) or par_da_conversa_13(mensagens[:-len(atual)])
        if len(entes) == 2 and all(normalizar_nome(e["municipio"]+"/"+e["uf"]) in normalizar_nome(obj.resposta) for e in entes):
            limites = [l for l in limites if not sup21.chave(l).startswith("outro ente: nao foi identificado")]
    if limites != obj.limitacoes:
        motivos.append("Cobertura do pedido e ressalvas conferidas.")
    obj = obj.model_copy(update={"limitacoes": limites})
    if obj != original:
        return candidata.model_copy(update={"content": obj.model_dump_json()}), motivos
    return candidata, []


def conferir_resposta_21(state):
    a = auditoria_do_turno_21(state)
    candidata = state["candidata_21"]
    if globals().get("BLOCO_ORIGEM") == 40:
        from v140.custeio_conversa import recuperar
        atuais = turno(state["messages"])
        pesquisas = [m.response_metadata for m in atuais if isinstance(m, AIMessage) and m.tool_calls]
        grupos = list(dict.fromkeys(p["rubrica_40"] for p in pesquisas if p.get("rubrica_40")))
        if grupos:
            a["rubricas_40"] = grupos
        if (any(p.get("catalogo_ausente_40") for p in pesquisas) or any(
                isinstance(m, ToolMessage) and isinstance(m.artifact,dict)
                and m.artifact.get("catalogo_ausente_40") for m in atuais)):
            a["catalogo_ausente_40"] = True
        recusa = candidata.response_metadata.get("referencia_recusada")
        if recusa:
            a["referencia_recusada_40"] = recusa
        if candidata.response_metadata.get("conferencia_crp_40"):
            a["crp_40"] = "Certificado e datas da consulta conferidos"
        if candidata.response_metadata.get("historicos_conferidos_30"):
            a["historicos_40"] = candidata.response_metadata.get("itens_respondidos", [])
        if candidata.response_metadata.get("escopo_rubricas_40"):
            a["escopo_rubricas_40"] = candidata.response_metadata["escopo_rubricas_40"]
        if not recusa and not any(candidata.response_metadata.get(k) for k in
                ("retida_28","bloqueado_95","contingencia_38","retomada_validada_95")):
            from v140.conferencia_conversa import vincular_ressalvas
            vinculada = vincular_ressalvas(state, candidata, passagens_citaveis_19)
            if vinculada:
                candidata = vinculada
                a["ressalva_cadastral_40"] = True
        candidata = recuperar(state, candidata) or candidata
        if candidata.response_metadata.get("custeio_40"):
            a["custeio_40"] = {
                "origem": candidata.response_metadata["custeio_40"],
                "leituras": candidata.response_metadata.get("extrato_131", []),
            }
    candidata, ajustes = ajustar_proposta_95(candidata, state["messages"])
    if "conferir_26" in extensoes_95:
        candidata, controles = extensoes_95["conferir_26"](candidata, state["messages"])
        ajustes.extend(controles)
    from v140.autonomia_35 import historico_extrativo, preservar_trecho, cobertura
    literal=preservar_trecho(state,candidata)
    if literal:
        revista,notas=ajustar_proposta_95(literal,state["messages"])
        if "conferir_26" in extensoes_95:
            revista,controles=extensoes_95["conferir_26"](revista,state["messages"])
            notas.extend(controles)
        if revista.text==literal.text and not sup21.avaliar(revista,state["messages"])["erros"]:
            candidata=revista
            ajustes.extend(["Trecho conferido no mesmo documento, pedido e leitura.",*notas])
    c = sup21.avaliar(candidata, state["messages"])
    extrato=historico_extrativo(state)
    if extrato and sup21.ler_resposta(candidata.text)==extrato and set(c["erros"])=={"falta_fonte"}:
        c["erros"]=[]
        ajustes.append("As perguntas reproduzidas coincidem integralmente com os turnos visíveis da sessão.")
    a["cobertura_35"]=cobertura(state)
    # A correção também passa pelas verificações e pelo monitor de saída do mesmo grafo.
    if globals().get("BLOCO_ATIVO_95") in (30,31) and set(c["erros"])=={"citacao_sem_apoio"}:
        from v140.premissa_30 import propor
        proposta = propor(state, candidata)
        if proposta:
            revisada, fonte = proposta
            revisada, notas = ajustar_proposta_95(revisada, state["messages"])
            if "conferir_26" in extensoes_95:
                revisada, controles = extensoes_95["conferir_26"](revisada, state["messages"])
                notas.extend(controles)
            nova = sup21.avaliar(revisada, state["messages"])
            if not nova["erros"]:
                a["correcao_premissa_98"] = fonte
                a["erros_antes_98"] = list(c["erros"])
                nova["pendencias"] = sup21.unicos(nova["pendencias"] + ["A premissa original ficou sem confirmação."])
                candidata, c = revisada, nova
                ajustes = ["Citação sem apoio substituída pela passagem conferida pelos especialistas.", *notas]
    from v140 import qualidade
    pergunta,leituras = sup21.separar(state["messages"])
    obj = sup21.ler_resposta(candidata.text)
    info = qualidade.cobertura(pergunta,obj,leituras,c)
    from v140.rotas import rotas,total_declarado
    a["cadprev_95"] = qualidade.diagnosticos(leituras)
    a["origens_95"] = rotas(leituras,candidata.response_metadata)
    a["resumo_draa_95"] = total_declarado(candidata,pergunta,obj,c)
    if a["resumo_draa_95"]:
        # Só os totais foram pedidos. Manter as demais ressalvas na resposta e no registro.
        a["ressalvas_contextuais_95"]=list(obj.limitacoes)
        c["pendencias"]=[]
        ajustes.append("Totais dos dois planos conferidos no mesmo envio do DRAA.")
    a["cobertura_95"] = info
    from v140.recorte import natureza
    a["tipos_ressalva_95"] = sorted({natureza(l,qualidade.aviso_tecnico).value
        for l in obj.limitacoes}) if obj and info else []
    if info and info["completa"]:
        c["pendencias"] = []
        ajustes.append("Pedido cadastral coberto integralmente na data da base conferida.")
    elif not c["pendencias"] and (info or any(isinstance(m.artifact,dict) and m.artifact.get("recurso_csv_95") for m in leituras)):
        c["pendencias"]=["O arquivo datado cobre apenas parte do pedido."]
    if globals().get("BLOCO_ORIGEM") in (37,38,40) and not info:
        from v140.criterios_127 import cobertura_draa
        escopo=cobertura_draa(turno(state["messages"]),obj,c)
        if escopo:
            a["cobertura_pedido_127"]=escopo
            a["pendencias_contextuais_127"]=list(c["pendencias"])
            c["pendencias"]=[]
            ajustes.append("Pedido integralmente atendido pelo envio identificado. Avisos técnicos preservados.")
    for motivo in candidata.response_metadata.get("validacao_evidencias_31", []):
        ajustes.append(str(motivo)[:240])
    for x in a["cobertura_35"]:
        if x["sem_leitura"] and not candidata.response_metadata.get("retomada_validada_95"):
            aviso="Sem leitura específica nesta rodada · "+x["recurso"].replace("_"," ")+"."
            c["pendencias"].append(aviso)
    erros = c["erros"]
    a.update(contas=c["contas"], pendencias=c["pendencias"], erros=erros)
    leitura = proxima_leitura_21(state, erros)
    destino, tarefa = "entregar", {}
    if "conflito_declaracao" in erros:
        destino = "revisao_humana_21"
    elif erros:
        reparaveis = {"cronologia", "redundancia_ou_ressalva", "valor_patronal", "teto_como_obrigacao", "vigencia_sem_prova"}
        alvo = leitura["name"] if leitura else "corrigir"
        tentativa = (alvo, tuple(erros), tuple(c.get("leituras", [])))
        assinatura = json.dumps(tentativa, ensure_ascii=False)
        if ("formato" not in erros and (leitura or reparaveis.intersection(erros))
                and a["revisoes"] < sup21.LIMITE and assinatura not in a["tentativas"]):
            destino = ("equipe_cadastral" if not leitura and set(erros) <= {"cronologia", "valor_patronal", "redundancia_ou_ressalva"}
                       else "equipe_normativa")
            a["revisoes"] += 1
            a["tentativas"].append(assinatura)
            a["aguarda"] = destino
            tarefa = dict(ativa=True, candidata=candidata.model_dump(), controle=c, leitura=leitura)
    a["eventos"].append(sup21.evento("conferir_resposta", destino, "verificacao",
        erros=erros, motivos_95=ajustes, pendencias=c["pendencias"], contas=c["contas"], leituras=c.get("leituras", []),
        tentativa=a["revisoes"], acao=leitura["name"] if leitura and tarefa else destino))
    return Command(update={"auditoria_21": a, "correcao_21": tarefa, "candidata_21": candidata}, goto=destino)

extensoes_95["revisar_pela_equipe_21"] = revisar_pela_equipe_21

def revisar_conflito_21(state):
    a = auditoria_do_turno_21(state)
    caso = {"pergunta": a["pergunta"], "base": sup21.ler_resposta(state["candidata_21"].text).model_dump(),
            "fontes": {str(i): {"origem": c["origem"]} for i, c in enumerate(a["contas"], 1)}}
    # Reutilizar a pausa, o formato de decisão e o checkpoint do Bloco 19.
    contexto = {"caso": caso, "conflitos": [c for c in a["contas"] if c["resultado"] in ("diverge", "invalido")],
                "arbitragem": []}
    revisao = revisao_humana_19(contexto)["revisao"]
    a["revisao_humana"] = revisao
    a["eventos"].append(sup21.evento("revisao_humana_21", "entregar", "decisao",
                                      decisao=revisao, restricao="Não homologar composição divergente."))
    return {"auditoria_21": a}


def entregar_21(state):
    a = auditoria_do_turno_21(state)
    candidata = state["candidata_21"]
    obj = sup21.ler_resposta(candidata.text)
    status = "parcial" if a["pendencias"] else "aprovada"
    if candidata.response_metadata.get("contexto_ausente_95"):
        status="parcial"
        a["motivo_110"]="esclarecimento_pendente"
    if status=="aprovada" and obj and globals().get("BLOCO_ORIGEM") in (38,40):
        from v140.provas_138 import pendencia_normativa
        if pendencia_normativa(a["pergunta"],obj.limitacoes):
            status="parcial"
            a["pendencias"].append("A regra aplicável ou a vigência solicitada ainda exige comprovação.")
    if (status=="aprovada" and obj and re.search(r"\b(?:normas?|leis?|vigencia|vigente)\b",sup21.chave(a["pergunta"]))
        and any(re.search(r"(?:falta o restante|nao ha prova da vigencia|vigencia.{0,35}(?:nao confirm|requer confer|pendente))",
                          sup21.chave(l)) for l in obj.limitacoes)):
        status="parcial"
        a["pendencias"].append("A confirmação do dispositivo ou da vigência solicitada ficou incompleta.")
    if status=="aprovada" and (a.get("cobertura_95") or {}).get("completa"):
        status="datada"
    if a["erros"]:
        status = "retida"
        linhas = ["Não consegui confirmar a conclusão com as leituras disponíveis."]
        fontes = []
        if "conflito_declaracao" in a["erros"]:
            linhas = ["Há divergência na composição declarada. A soma não pode ser confirmada para todos os planos."]
            decisao = a["revisao_humana"]["acao"]
            linhas.append("Decisão da revisão humana · " + decisao + ". A divergência permanece registrada.")
            if decisao != "rejeitar":
                for c in a["contas"]:
                    if c["resultado"] == "confere":
                        status = "parcial"
                        linhas.append(sup21.descrever_conta(c))
                    if c["origem"]:
                        fontes.append(c["origem"])
        obj = RespostaPrevidenciaria(regime=obj.regime if obj else "A esclarecer",
            assunto=obj.assunto if obj else "A esclarecer", resposta="\n".join(linhas),
            fontes=sup21.unicos(fontes), limitacoes=[sup21.MOTIVOS.get(k, k) for k in a["erros"]])
    elif a["pendencias"]:
        avisos = [p for p in a["pendencias"] if p.startswith(("Composição","Sem leitura específica"))]
        obj = obj.model_copy(update={"limitacoes": sup21.unicos(obj.limitacoes + avisos)})
    if status!="retida":
        from v140.qualidade import mensagem
        obj = mensagem(obj,a.get("cobertura_95"),a.get("cadprev_95",[]))
    rota=(state.get("guarda_28") or {}).get("router_35",{})
    if status!="retida" and any(p["destino"]=="C★" for p in rota.get("pares",[])):
        # A permissão de calcular só admite a conferência do Bloco 21, por linha do envio.
        from v140.despacho_35 import custeio_confirmado
        if not custeio_confirmado(a["contas"],obj.fontes):
            status="parcial"
            aviso="A soma exige componentes conferidos no mesmo ente, exercício, plano, envio e linha de custeio."
            a["pendencias"].append(aviso)
            validadas=[sup21.descrever_conta(c) for c in a["contas"] if custeio_confirmado([c],obj.fontes)]
            resposta="Não foi possível confirmar toda a composição solicitada."
            if validadas:
                resposta+="\n"+"\n".join(validadas)
            obj=obj.model_copy(update={"resposta":resposta,
                "limitacoes":sup21.unicos([*obj.limitacoes,aviso])})
    a.update(status=status, final=obj.model_dump(), alterada=obj.model_dump()!=a["inicial"])
    a["eventos"].append(sup21.evento("entregar", "usuario", "entrega",
        status=status, fontes=obj.fontes, alterada=a["alterada"]))
    final = candidata.model_copy(update={"content": obj.model_dump_json(), "tool_calls": []})
    return {"messages": [final], "auditoria_21": a, "candidata_21": None, "correcao_21": {}}
