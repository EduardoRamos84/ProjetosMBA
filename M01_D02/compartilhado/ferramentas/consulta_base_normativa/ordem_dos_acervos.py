"""Organiza cada pesquisa normativa no FAISS e complementa as lacunas com PDFs locais."""

import re
from decimal import Decimal
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from compartilhado.saida_estruturada import RespostaPrevidenciaria
from .artigo_declarado_no_draa import pedir_artigos_do_quadro
from .artigos_da_mesma_lei_cv import artigos_da_pergunta, cabecalhos_com_texto, identidade_do_titulo
from .artigos_dos_trechos import CITACAO_ARTIGOS, numero_artigo, textos_entregues
from .fundamento_dos_segurados import (
    categorias_pendentes, descricao_do_escopo, escopo_dos_segurados, filtros_dos_segurados,
)
from .leitura_pdfs_ct import PEDIDO_ARTIGO, normalizar, normalizar_ente, normalizar_titulo
from .norma_identificada import ATO, atos_mencionados
from .reutilizar_consulta_texto import chave_da_consulta

ACERVOS = {"consulta_vetorial", "consulta_texto"}


def chamada(nome, argumentos):
    return {"name": nome, "args": argumentos, "id": str(uuid4())}


def termos_locais(pergunta):
    literais = re.findall(r'["“]([^"”]+)["”]', pergunta)
    termos = ["contribuição patronal", "taxa de administração", "segregação de massa",
              "base de cálculo", "aposentadoria", "pensão", "contribuição", "alíquota"]
    artigos = re.findall(r"\bart(?:igo|\.)\s*\d+(?:-[A-Z])?", pergunta, re.I)
    return list(dict.fromkeys([*artigos, *literais, *(t for t in termos if normalizar(t) in normalizar(pergunta))])) or [pergunta.strip(" ?!.")]


def ordenar_consultas(pedido, mensagens):
    if not any(c["name"] in ACERVOS for c in pedido.tool_calls) or pedido.response_metadata.get("pdfs_locais"):
        return pedido
    pergunta = next(m.text for m in reversed(mensagens) if isinstance(m, HumanMessage))
    vetoriais = [c for c in pedido.tool_calls if c["name"] == "consulta_vetorial"]
    locais = [c for c in pedido.tool_calls if c["name"] == "consulta_texto"]
    outras = [c for c in pedido.tool_calls if c["name"] not in ACERVOS]
    por_ente = {}
    for c in locais:
        por_ente.setdefault(c["args"].get("ente", ""), []).append(c["args"])
    for ente, filtros in por_ente.items():
        if any(normalizar(c["args"].get("ente_da_norma", "")) == normalizar(ente) for c in vetoriais):
            continue
        referencias = list(dict.fromkeys(" ".join(filter(None, (f.get("norma"), f.get("expressao"))))
                                         for f in filtros))
        busca = {"pergunta": pergunta + " " + ". ".join(referencias), "ente_da_norma": ente}
        if pedido.response_metadata.get("artigo_do_draa"):
            busca.update(objetivo="aliquota_patronal", expressoes_pdf=["contribuição patronal", "taxa de administração"])
            busca["pergunta"] += " " + pedido.response_metadata.get("exercicio_da_busca", "")
        vetoriais.append(chamada("consulta_vetorial", busca))
    planos = {}
    escopo = None
    atos_pedidos = list(ATO.finditer(normalizar_titulo(pergunta)))
    for posicao, c in enumerate(vetoriais):
        ente = c["args"].get("ente_da_norma", "")
        filtros = [f for e, grupo in por_ente.items() if normalizar(e) == normalizar(ente) for f in grupo]
        if not filtros and len(atos_pedidos) == 1 and ente and len(vetoriais) == 1:
            norma = atos_pedidos[0][0]
            filtros = [{"ente": ente, "norma": norma, "expressao": f"Art. {n}."}
                       for _, n in artigos_da_pergunta(pergunta)]
            if not filtros:
                filtros = [{"ente": ente, "norma": norma, "expressao": "", "ler_norma": True}]
        # Os pares vêm da pergunta ou do quadro do DRAA e conservam a lei de cada artigo.
        args = dict(c["args"])
        if len(vetoriais) == 1 and not outras and not pedido.response_metadata.get("artigo_do_draa"):
            escopo = escopo_dos_segurados(mensagens, args)
            if escopo:
                args["objetivo"] = "geral"
                args["ente_da_norma"] = escopo["ente"]
                args["pergunta"] = (pergunta + "\nFundamento legal das alíquotas de contribuição dos segurados.\n"
                                    + descricao_do_escopo(escopo))
                locais_validos = {normalizar_ente(escopo["ente"])}
                if escopo["ente"] == "Distrito Federal":
                    locais_validos.update({"df", "distrito federal/df"})
                filtros = [f for f in filtros if normalizar_ente(f.get("ente", "")) in locais_validos]
        artigos = []
        for filtro in filtros:
            artigo = PEDIDO_ARTIGO.fullmatch(filtro.get("expressao", ""))
            if artigo and filtro.get("norma"):
                ref = {"norma": filtro["norma"], "artigo": numero_artigo(artigo[1])}
                if ref not in artigos:
                    artigos.append(ref)
        args.pop("referencias_artigos", None)
        if artigos:
            args["referencias_artigos"] = artigos
        vetoriais[posicao] = {**c, "args": args}
        planos[c["id"]] = filtros
    meta = {**pedido.response_metadata, "faiss_primeiro": planos}
    if escopo:
        meta["segurados"] = escopo
    return AIMessage(content=pedido.content, tool_calls=[*outras, *vetoriais], response_metadata=meta)


def filtro_atendido(filtro, blocos):
    """Confere a norma e o artigo dentro do mesmo trecho selecionado pelo FAISS."""
    norma, expressao = filtro.get("norma", ""), filtro.get("expressao", "")
    for bloco in blocos.values():
        titulo, _, corpo = bloco.partition("\n")
        if norma:
            atos = atos_mencionados(norma)
            if atos and identidade_do_titulo(titulo) not in atos:
                continue
            if not atos and normalizar_titulo(norma) not in normalizar_titulo(titulo):
                continue
        artigo = PEDIDO_ARTIGO.fullmatch(expressao)
        if artigo and numero_artigo(artigo[1]) in cabecalhos_com_texto(corpo):
            return True
        if not artigo and corpo.strip() and (not expressao or normalizar(expressao) in normalizar(corpo)):
            return True
    return False


# Os números decidem apenas se é preciso ler mais fontes. A síntese ainda confere
# a norma, o plano e a vigência. Uma menção de percentual solta não cobre uma parcela.
RUBRICAS = {
    "Alíquota patronal total": r"(?:aliquota patronal(?: total)?|contribuicao patronal total|total patronal)",
    "Componente — Ente Federativo": r"(?:parcela (?:do ente|patronal)|custo normal)",
    "Componente — Taxa de Administração": r"(?:taxa (?:de administracao|administrativa)|custeio administrativo)",
}


def exercicio_do_quadro(quadro, argumentos, pergunta):
    """Confere se a pesquisa patronal usa o ente e o exercício do demonstrativo."""
    if not quadro or argumentos.get("objetivo") != "aliquota_patronal":
        return None
    ente, demonstrativo = quadro
    nome = normalizar_ente(f"{ente['municipio']}/{ente['uf']}")
    nomes = {nome, "df", "distrito federal"} if nome == "distrito federal/df" else {nome}
    if normalizar_ente(argumentos.get("ente_da_norma", "")) not in nomes:
        return None
    exercicio = re.search(r"^Exercício (?:consultado|do DRAA): (\d{4})\.", demonstrativo, re.M)
    if not exercicio:
        return None
    periodos = re.findall(r"\b(?:em|para|exercicio(?: do draa)?|ano)[: ]+(?:de )?((?:19|20)\d{2})\b",
                          normalizar(pergunta + " " + argumentos.get("pergunta", "")))
    if any(ano != exercicio[1] for ano in periodos):
        return None

    return exercicio[1]


def rubricas_pendentes(demonstrativo, textos):
    corpos = [normalizar(re.sub(r"~~.*?~~", "", t, flags=re.S).replace("*", "")) for t in textos]
    faltantes = set()
    for rotulo, termo in RUBRICAS.items():
        valores = re.findall(rf"^  {rotulo}: (\d+(?:,\d+)?)%", demonstrativo, re.M)
        if not valores:
            continue
        esperados = {Decimal(v.replace(",", ".")) for v in valores}
        expressao = rf"\b{termo}\b\s*[:=–—-]?\s*(?:(?:e|sera|fica|fixad[ao]|em|de)\s+)*([0-9]+(?:[,.][0-9]+)?)\s*(?:%|por cento)"
        encontrados = {Decimal(v.replace(",", ".")) for corpo in corpos for v in re.findall(expressao, corpo)}
        if len(esperados) != 1 or encontrados != esperados:
            faltantes.add(rotulo)
    return faltantes


def complementos_do_quadro(quadro, argumentos, blocos, pergunta):
    exercicio = exercicio_do_quadro(quadro, argumentos, pergunta)
    if not blocos or not exercicio:
        return []
    ente, demonstrativo = quadro
    if not rubricas_pendentes(demonstrativo, [b.partition("\n")[2] for b in blocos.values()]):
        return []
    leitura = pedir_artigos_do_quadro(ente, demonstrativo, exercicio, pergunta)
    filtros = [c["args"] for c in leitura.tool_calls if c["name"] == "consulta_texto"
               and not filtro_atendido(c["args"], blocos)]
    local = argumentos["ente_da_norma"]
    termos = argumentos.get("expressoes_pdf") or ["contribuição patronal", "taxa de administração"]
    filtros.extend({"ente": local, "expressao": termo, "norma": ""} for termo in termos)
    return filtros


def apos_faiss(pedido, resultados, pergunta, quadro=None):
    if re.search(r"\b(?:apenas|somente|exclusivamente|so)\s+(?:(?:n[oa]|[oa]|pel[oa])\s+)?(?:faiss|(?:acervo|busca|consulta|indice) vetorial)\b|"
                 r"\b(?:sem (?:consultar |usar )?(?:os )?pdfs|nao (?:consulte|use) (?:os )?pdfs)\b", normalizar(pergunta)):
        return None
    por_id = {m.tool_call_id: m for m in resultados}
    filtros = []
    for c in pedido.tool_calls:
        if c["name"] != "consulta_vetorial":
            continue
        # Os PDFs locais cobrem três entes e não são uma fonte do texto federal.
        if normalizar(c["args"].get("ente_da_norma", "")) in {"uniao", "brasil", "federal"}:
            continue
        r = por_id[c["id"]]
        artefato = r.artifact if r.status == "success" and isinstance(r.artifact, dict) else {}
        blocos = textos_entregues(r.text, artefato.get("fontes", {}))
        previstos = pedido.response_metadata["faiss_primeiro"][c["id"]]
        if escopo := pedido.response_metadata.get("segurados"):
            pendentes = categorias_pendentes(escopo, blocos)
            filtros.extend(filtros_dos_segurados(escopo, pendentes))
            filtros.extend(f for f in previstos if not filtro_atendido(f, blocos)
                           or re.search(r"\b(?:paginas?|integra)\b", normalizar(pergunta)))
            continue
        # Sem um pedido literal já planejado, leia a referência do DRAA antes de varrer os PDFs.
        if not blocos and artefato.get("sem_evidencia") and not previstos and len(pedido.tool_calls) == 1:
            exercicio = exercicio_do_quadro(quadro, c["args"], pergunta)
            if exercicio:
                leitura = pedir_artigos_do_quadro(*quadro, exercicio, pergunta)
                if leitura.response_metadata.get("artigo_do_draa"):
                    leitura.response_metadata.update(pdfs_locais=True, conferir_parcelas_apos_artigo=True,
                                                    expressoes_pedidas=c["args"].get("expressoes_pdf") or [])
                    return leitura
        pede_pagina = re.search(r"\b(?:paginas?|integra)\b", normalizar(pergunta))
        filtros.extend(f for f in previstos if pede_pagina or not filtro_atendido(f, blocos))
        filtros.extend(complementos_do_quadro(quadro, c["args"], blocos, pergunta))
        if not blocos or (pede_pagina and not previstos):
            args = c["args"]
            sugestoes = artefato.get("consultas_textuais", [])
            if sugestoes:
                filtros.extend(sugestoes)
            elif args.get("expressoes_pdf") or not previstos:
                for termo in args.get("expressoes_pdf") or termos_locais(pergunta):
                    filtros.append({"ente": args.get("ente_da_norma", ""), "expressao": termo, "norma": ""})
    unicas = {}
    for filtro in filtros:
        c = chamada("consulta_texto", filtro)
        unicas.setdefault(chave_da_consulta(c), c)
    if not unicas:
        return None
    meta = {k: v for k, v in pedido.response_metadata.items() if k != "faiss_primeiro"}
    return AIMessage(content="", tool_calls=list(unicas.values()), response_metadata={**meta, "pdfs_locais": True})


def resposta_sem_texto(mensagens, turno):
    """O número de uma norma pode ser declarado ou informado, mesmo sem artigo recuperado."""
    from .fontes_draa_da_conversa import apoio_draa_da_conversa

    retornos = [m for m in turno if isinstance(m, ToolMessage) and m.name in ACERVOS]
    planos = {ident: filtros for msg in turno if isinstance(msg, AIMessage)
              for ident, filtros in msg.response_metadata.get("faiss_primeiro", {}).items()}
    if not retornos:
        return None
    for r in retornos:
        if r.status != "success":
            continue
        if r.name == "consulta_texto" and r.artifact:
            return None
        if r.name == "consulta_vetorial" and isinstance(r.artifact, dict) and r.artifact.get("fontes"):
            blocos = textos_entregues(r.text, r.artifact["fontes"])
            filtros = planos.get(r.tool_call_id) or []
            if blocos and (not filtros or any(filtro_atendido(f, blocos) for f in filtros)
                            or any(isinstance(m, AIMessage) and m.response_metadata.get("artigo_do_draa") for m in turno)):
                return None
    pergunta = turno[0].text
    resposta = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
                                      resposta="", fontes=[], limitacoes=[])
    apoio = apoio_draa_da_conversa(mensagens, resposta)
    partes = []
    escopo = next((m.response_metadata["segurados"] for m in turno if isinstance(m, AIMessage)
                   and m.response_metadata.get("segurados")), None)
    if escopo:
        partes.append(descricao_do_escopo({**escopo, "valores": escopo["valores"] if apoio else {}}))
        if apoio:
            partes.extend(filter(None, (apoio.referencia_envio, apoio.origem, apoio.datas)))
            resposta.fontes.extend(apoio.fontes)
    elif apoio:
        if apoio.mesmo_turno and apoio.custeio:
            partes.extend([apoio.referencia_envio, apoio.custeio])
            resposta.fontes.extend(apoio.fontes)
        for linha in apoio.base_declarada.splitlines():
            plano, _, restante = linha.partition(":")
            _, declarada, referencia = restante.partition("Norma declarada: ")
            if declarada:
                partes.append(f"{plano.strip()} — {referencia.strip()}")
        if apoio.base_declarada:
            partes.insert(0, f"Referências declaradas para a base de cálculo no DRAA de {apoio.ente}.")
            resposta.fontes.extend(f for f in apoio.fontes if "DRAA_BASE_CALCULO_ENTE" in f)
    else:
        resposta.assunto = "Fontes e limites de aplicação"
        if re.search(r"\bRPPS\b|regime próprio", pergunta, re.I):
            resposta.regime = "RPPS"
        elif re.search(r"\b(?:RGPS|INSS)\b", pergunta, re.I):
            resposta.regime = "RGPS"
        else:
            resposta.regime = "Fundamentos gerais"
    if not escopo and not (apoio and apoio.base_declarada):
        # Uma lei sugerida pelo modelo não é uma referência declarada pelo ente.
        citadas = [m[0] for m in ATO.finditer(normalizar_titulo(pergunta))]
        if citadas:
            partes.append("Norma indicada na pergunta: " + ", ".join(dict.fromkeys(citadas)) + ".")
            artigos = [m[0] for m in CITACAO_ARTIGOS.finditer(pergunta)]
            if artigos:
                partes.append("Dispositivos mencionados na pergunta: " + ", ".join(dict.fromkeys(artigos)) + ".")
        else:
            partes.append("Sem referência normativa identificada nos dados consultados.")
    partes.append("Texto legal não recuperado nos acervos consultados.")
    resposta.resposta = "\n".join(filter(None, partes))
    falhas = [m.text for m in retornos if m.status == "error" or m.text.startswith("Consulta incompleta")]
    lacunas = [m.text for m in retornos if m.name == "consulta_texto" and
               m.text.startswith(("Nenhum PDF habilitado", "Nenhuma correspondência no texto extraível"))]
    lacunas.extend(m.text for m in retornos if m.name == "consulta_vetorial"
                   and isinstance(m.artifact, dict) and m.artifact.get("sem_evidencia"))
    resposta.limitacoes = list(dict.fromkeys([*falhas, *lacunas])) or [
        "Os trechos recuperados não confirmaram o dispositivo solicitado."
    ]
    resposta.fontes = list(dict.fromkeys(resposta.fontes))
    return AIMessage(content=resposta.model_dump_json())
