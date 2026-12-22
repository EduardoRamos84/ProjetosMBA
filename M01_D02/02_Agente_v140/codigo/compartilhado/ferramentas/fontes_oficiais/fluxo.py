"""Regras de encaminhamento e vista do histórico para a versão 0.14."""
import json
import re
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables.config import RunnableConfig
from compartilhado.saida_estruturada import RespostaPrevidenciaria
from ..cadprev.calculo_patronal import quadro_da_conversa, valores_por_plano
from ..cadprev.referencia_da_taxa import MARCA
from ..consulta_base_normativa.artigo_declarado_no_draa import pedir_artigos_do_quadro
from ..consulta_base_normativa.leitura_pdfs_ct import PEDIDO_ARTIGO, documentos_do_catalogo, palavras, normalizar
from ..consulta_base_normativa.ordem_dos_acervos import chamada, ordenar_consultas
from ..consulta_base_normativa.norma_identificada import atos_mencionados
from .leitura_web import WEB, url_oficial

PDF, VETOR, API, CSV = "consulta_texto", "consulta_vetorial", "consulta_api_cadprev", "consulta_csv_cadprev"
URL = re.compile(r'https://[^\s<>"\]]+')
EXCLUSIVA = re.compile(r'\b(apenas|somente|exclusivamente|sem consultar|sem usar|nao use|nao consulte|sem web)\b')
PATRONAL = re.compile(r'\bpatronal\b|\bpatronais\b')
NORMA = re.compile(r'\b(norma\w*|lei|leis|oficializa\w*|dispositivo\w*|fundamento\w*|base legal)\b')


def turno(mensagens):
    i = next(i for i in range(len(mensagens)-1, -1, -1) if isinstance(mensagens[i], HumanMessage))
    return mensagens[i:]


def documentos():
    try:
        return [d for d in documentos_do_catalogo().values() if d.caminho.is_file()]
    except (OSError, ValueError, KeyError, ParseError, BadZipFile):
        return []


def mesmo_ente(a, b):
    return bool(a and b) and palavras(a) == palavras(b)


def pdf_exato(ente, norma, expr, docs):
    if not ente or not norma or not PEDIDO_ARTIGO.fullmatch(expr.strip()):
        return None
    alvos = [d for d in docs if mesmo_ente(ente, d.ente) and palavras(norma) == palavras(d.lei)]
    if len(alvos) == 1:
        return {"ente": alvos[0].ente, "norma": alvos[0].lei, "expressao": expr}
    return None


def oficial_no_pedido(pergunta):
    return next((u for u in (x.rstrip(".,;)") for x in URL.findall(pergunta)) if url_oficial(u)), "")


def chamada_web(ente, assunto, url="", artigo=""):
    return chamada(WEB, {"ente": ente, "assunto": assunto, "url": url, "artigo": artigo})


def ajustar_rota(pedido, mensagens):
    if not pedido.tool_calls:
        return pedido
    atual = turno(mensagens)
    pergunta = atual[0].text
    texto = normalizar(pergunta)
    exclusivo = EXCLUSIVA.search(texto)
    contexto = pedido.response_metadata
    if exclusivo or contexto.get("pdfs_locais"):
        return pedido if contexto.get(MARCA) else ordenar_consultas(pedido, mensagens)
    if not any(c["name"] in (PDF, VETOR) for c in pedido.tool_calls):
        return pedido
    if any(isinstance(m, ToolMessage) and m.name == WEB for m in atual):
        return pedido if contexto.get(MARCA) else ordenar_consultas(pedido, mensagens)
    docs = documentos()
    novas = []
    mudou = False
    for c in pedido.tool_calls:
        args = c["args"]
        nome = c["name"]
        if nome not in (PDF, VETOR):
            novas.append(c)
            continue
        ente = args.get("ente") or args.get("ente_da_norma", "")
        url = oficial_no_pedido(pergunta)
        pares = args.get("referencias_artigos", [])
        referencias = [(r["norma"], "Art. " + r["artigo"] + ".") for r in pares] if nome == VETOR else [(args.get("norma", ""), args.get("expressao", ""))]
        filtros = [pdf_exato(ente, norma, expr, docs) for norma, expr in referencias]
        if filtros and all(filtros) and not (contexto.get(MARCA) and len(filtros) != 1):
            for f in filtros:
                novas.append(chamada(PDF, f))
            mudou = True
        elif url or (ente and not any(mesmo_ente(ente, d.ente) for d in docs)
                     and not recorte_disponivel(ente) and normalizar(ente) not in {"uniao", "federal", "brasil"}) or re.search(r"\b(?:alteracao recente|recem.publicada|publicada hoje)\b", texto):
            assunto = args.get("pergunta") or " ".join(filter(None, [pergunta, args.get("norma"), args.get("expressao")]))
            numero = PEDIDO_ARTIGO.fullmatch(args.get("expressao", "").strip())
            artigo = pares[0]["artigo"] if len(pares) == 1 else (numero[1] if numero else "")
            if not url:
                alvos = atos_mencionados(assunto)
                anteriores = [e for m in reversed(mensagens) if isinstance(m, ToolMessage) and m.name == WEB
                              for e in evidencias_web(m.artifact) if e.get("titulo")]
                url = next((e["url"] for e in anteriores if alvos and atos_mencionados(e["titulo"]) == alvos
                            and normalizar(ente.split("/")[0]) in normalizar(e["titulo"])), "")
            novas.append(chamada_web(ente, assunto, url, artigo))
            mudou = True
        else:
            novas.append(c)
    if not mudou:
        return pedido if contexto.get(MARCA) else ordenar_consultas(pedido, mensagens)
    # Um ID para cada pedido efetivamente executado, inclusive na retomada do SQLite.
    unicas = {}
    for c in novas:
        unicas.setdefault((c["name"], json.dumps(c["args"], sort_keys=True)), c)
    meta = {**contexto, "rota_por_evidencia": True}
    if all(c["name"] == WEB for c in unicas.values()) and not oficial_no_pedido(pergunta):
        meta["pedido_antes_web"] = pedido.tool_calls
    if all(c["name"] == PDF for c in unicas.values()):
        meta["pdfs_locais"] = True
    return pedido.model_copy(update={"tool_calls": list(unicas.values()), "response_metadata": meta})


def recorte_disponivel(ente):
    from .recorte import disponivel
    return disponivel(ente)


def evidencias_web(artefato):
    """Passagens com fonte identificada, tanto em HTML quanto em PDF."""
    if not isinstance(artefato, dict):
        return []
    return [e for e in (artefato.get("evidencias") or [])
            if isinstance(e, dict) and e.get("url") and e.get("trecho")]


def paginas_web(evidencia):
    paginas = evidencia.get("paginas")
    if isinstance(paginas, (list, tuple)):
        return tuple(str(p) for p in paginas if p is not None)
    return (str(paginas),) if isinstance(paginas, (str, int)) and paginas else ()


def vista_modelo(mensagens):
    """Deduplica apenas o mesmo texto com a mesma identidade documental."""
    vistos, saida = {}, []
    ultimo_cadastro = None
    filtros = {}
    for m in mensagens:
        if isinstance(m, HumanMessage):
            ultimo_cadastro = None
        if isinstance(m, AIMessage) and not m.tool_calls and ultimo_cadastro and m.text == ultimo_cadastro.text:
            m = m.model_copy(update={"content": f"Resposta idêntica ao quadro integral no retorno {ultimo_cadastro.tool_call_id}."})
        if isinstance(m, AIMessage):
            filtros.update({c["id"]: c["args"] for c in m.tool_calls if c["name"] == PDF})
        if isinstance(m, ToolMessage):
            ultimo_cadastro = m if m.name in (API, CSV) else None
            if m.name == PDF and isinstance(m.artifact, list):
                identidade = tuple(m.artifact)
            elif m.name == VETOR and isinstance(m.artifact, dict):
                fontes = m.artifact.get("fontes")
                identidade = json.dumps(fontes, ensure_ascii=False, sort_keys=True) if fontes else ()
            elif m.name == WEB and isinstance(m.artifact, dict):
                identidade = tuple((e["url"], paginas_web(e), e.get("artigo") or "", tuple(e.get("itens_31") or ()))
                                   for e in evidencias_web(m.artifact))
            else:
                identidade = ()
            blocos = []
            texto = m.text
            # Só se recorta a leitura quando há norma e artigo específicos. Avisos ficam no texto.
            if m.name == PDF and identidade:
                args = filtros.get(m.tool_call_id, {})
                numero = PEDIDO_ARTIGO.fullmatch(args.get("expressao", "").strip())
                if numero and args.get("norma"):
                    partes = texto.split("\n\n")
                    alvo = re.compile(r"\bart\.\s*" + re.escape(numero[1]) + r"(?![\w-])", re.I)
                    relevantes = [b for b in partes if alvo.search(b.partition("\n")[0])]
                    if relevantes:
                        texto = "\n\n".join(b if b in relevantes or "\nArquivo: " not in b else
                            b.partition("\n")[0] + " [outro dispositivo, disponível no SQLite]" for b in partes)
            for bloco in texto.split("\n\n"):
                chave = (m.name, identidade, bloco)
                if identidade and len(bloco) > 160 and chave in vistos:
                    blocos.append(f"[Trecho idêntico ao do retorno {vistos[chave]}.]")
                else:
                    blocos.append(bloco)
                    if identidade:
                        vistos[chave] = m.tool_call_id
            m = m.model_copy(update={"content": "\n\n".join(blocos), "artifact": None})
        saida.append(m)
    return saida


def resposta_web(mensagens):
    atual = turno(mensagens)
    if not isinstance(atual[-1], ToolMessage) or atual[-1].name != WEB:
        return None
    lote = next(m for m in reversed(atual) if isinstance(m, AIMessage) and m.tool_calls)
    if not all(c["name"] == WEB for c in lote.tool_calls):
        return None
    originais = lote.response_metadata.get("pedido_antes_web")
    resultados = atual[atual.index(lote)+1:]
    if originais and not any(evidencias_web(m.artifact) for m in resultados):
        # A falta de uma chave web ou de um recorte preparado não exclui o índice nacional.
        originais = [chamada(c["name"], c["args"]) for c in originais]
        meta = {k: v for k, v in lote.response_metadata.items() if k not in {"pedido_antes_web", "origens_chamadas"}}
        retomada = AIMessage(content="", tool_calls=originais, response_metadata=meta)
        return retomada if MARCA in meta else ordenar_consultas(retomada, mensagens)
    base = lote.response_metadata.get("resposta_anterior")
    quadro = quadro_da_conversa(mensagens)
    if base:
        resp = RespostaPrevidenciaria.model_validate_json(base)
    else:
        resp = RespostaPrevidenciaria(regime="A esclarecer", assunto="Fontes e limites de aplicação", resposta="", fontes=[], limitacoes=[])
        if quadro and all(mesmo_ente(c["args"]["ente"], quadro[0]["municipio"] + ("/"+quadro[0]["uf"] if quadro[0]["uf"] != "DF" else "")) for c in lote.tool_calls):
            resp.regime = "RPPS"
            resp.resposta = quadro[1]
    tem_dispositivo = False
    for m in resultados:
        d = m.artifact if isinstance(m.artifact, dict) else {}
        evidencias = evidencias_web(d)
        for e in evidencias:
            ref = e.get("titulo") or "Documento oficial"
            if e.get("artigo"):
                ref += f", art. {e['artigo']}"
                tem_dispositivo = True
            paginas = ", ".join(paginas_web(e))
            if paginas:
                ref += f", p. {paginas}"
            resp.resposta += f"\n{ref} — {e['trecho']}"
            resp.fontes.append(" · ".join(filter(None, [ref, e.get("provedor"), e.get("acesso"), e["url"]])))
            if e.get("parcial"):
                resp.limitacoes.append("Trecho parcial do dispositivo.")
            if not e.get("artigo"):
                continue
            if re.search(r"\bat[eé]\s+\d+(?:[,.]\d+)?\s*%", e["trecho"], re.I):
                resp.resposta += "\nO dispositivo contém um teto percentual."
            elif re.search(r"\b(?:dobro|triplo|duas vezes)\b", e["trecho"], re.I):
                resp.resposta += "\nO dispositivo contém uma fórmula. A apuração exige conferir a parcela de referência."
            elif "base de calculo" in normalizar(e["trecho"]):
                resp.resposta += "\nO dispositivo trata da base de cálculo. A fixação do percentual por plano requer conferência."
        resp.limitacoes.extend(d.get("pendencias", []) or ([] if evidencias else ["Leitura oficial inconclusiva."]))
    if not resp.resposta.strip():
        resp.resposta = "A busca oficial ficou sem dispositivo aplicável confirmado."
    elif tem_dispositivo:
        resp.limitacoes.append("A vigência e a aplicação do trecho à rubrica, ao plano e ao exercício dependem de conferência.")
    resp.fontes = list(dict.fromkeys(resp.fontes))
    resp.limitacoes = list(dict.fromkeys(resp.limitacoes))
    return AIMessage(content=resp.model_dump_json())


def complementar_web(res, mensagens):
    atual = turno(mensagens)
    pergunta = atual[0].text
    if res.tool_calls or EXCLUSIVA.search(normalizar(pergunta)) or any(isinstance(m, ToolMessage) and m.name == WEB for m in atual):
        return res
    consultas = [c for m in atual if isinstance(m, AIMessage) for c in m.tool_calls if c["name"] in (PDF, VETOR)]
    if not consultas:
        return res
    resp = RespostaPrevidenciaria.model_validate_json(res.text)
    incompleta = not resp.fontes or any(x in normalizar(resp.resposta + " " + " ".join(resp.limitacoes)) for x in
        ("texto legal nao recuperado", "sem referencia normativa", "fundamento especifico da taxa nao confirmado", "sem evidencia aplicavel", "nao confirmaram o dispositivo"))
    if not incompleta:
        return res
    args = consultas[-1]["args"]
    ente = args.get("ente") or args.get("ente_da_norma", "")
    if not ente:
        return res
    assunto = next((c["args"]["pergunta"] for c in reversed(consultas) if c["args"].get("pergunta")), pergunta)
    return AIMessage(content="", tool_calls=[chamada_web(ente, assunto, oficial_no_pedido(pergunta))],
                     response_metadata={"resposta_anterior": res.text})

def com_reuso_web(executor):
    """Publica todos os IDs do mesmo lote. Compartilha as leituras entre pedidos web concorrentes."""
    def executar(state, config: RunnableConfig):
        historico = state["messages"]
        pedido = historico[-1]
        web = [c for c in pedido.tool_calls if c["name"] == WEB]
        if len(web) < 2:
            return executor(state, config)
        outras = [c for c in pedido.tool_calls if c["name"] != WEB]
        resultados = []
        for lote in ([outras] if outras else []) + [[c] for c in web]:
            parcial = pedido.model_copy(update={"tool_calls": lote})
            entrada = {**state, "messages": [*historico[:-1], *resultados, parcial]}
            resultados.extend(executor(entrada, config)["messages"])
        por_id = {m.tool_call_id: m for m in resultados}
        return {"messages": [por_id[c["id"]] for c in pedido.tool_calls]}
    return executar
