"""Complementa a resposta com a cláusula de vigência da norma citada no turno."""

import os
import re
from itertools import groupby
from pathlib import Path

from langchain_core.tools import tool

from .norma_identificada import atos_mencionados
from .conferencia_temporal_cv import DATA_DA_CONSULTA
from .leitura_pdfs_ct import (
    MAX_CARACTERES, blocos_do_pdf, contem_clausula_de_vigencia, normalizar,
    normalizar_titulo, palavras, pesquisar_pdfs,
)


NUMERO_DA_LEI = re.compile(r"\b(?:lc|lei(?: complementar| ordinaria)?|decreto)\s+(?:n\.?[º°]?\s*)?"
                           r"(\d+/\d{4})\b")


def documento(fonte):
    # Os rótulos recebidos aqui já passaram pela conferência da página ou do trecho.
    rotulo = fonte.partition(" — ")[0]
    if ", art. " in rotulo:
        return rotulo.rsplit(", art. ", 1)[0]
    if ".md, trecho " in rotulo:
        return rotulo.rsplit(", trecho ", 1)[0]
    return ""


def escolher_documento(pergunta, citadas, evidencias):
    normas = {documento(f) for f in citadas if documento(f)}
    if len(normas) == 1:
        unica = normas.pop()
        pedidas = atos_mencionados(pergunta)
        if len(pedidas) == 1 and not unica.endswith(".md") and atos_mencionados(unica) != pedidas:
            return ""
        return unica
    pergunta = normalizar_titulo(pergunta)
    numeros = set(NUMERO_DA_LEI.findall(pergunta))
    mencionadas = {norma for norma in normas if numeros.intersection(
        re.findall(r"\b\d+/\d{4}\b", normalizar_titulo(norma)))}
    pede_taxa_em_separado = any("taxa de administracao" in parte and not NUMERO_DA_LEI.search(parte)
                                for parte in pergunta.split("?"))
    if len(mencionadas) == 1 and not pede_taxa_em_separado:
        return next(iter(mencionadas))
    # Em uma pergunta composta, o artigo da lei de origem e o ato que deu
    # nova redação podem vir juntos. Para a taxa, procure o ato que mudou o teto.
    alteradoras = set()
    if "taxa de administracao" in pergunta:
        for fonte in citadas:
            texto = normalizar(evidencias.get(fonte.partition(" — ")[0], ""))
            if ("taxa de administracao" in texto and "redacao" in texto
                    and re.search(r"passa(?:m)? a vigorar", texto)):
                alteradoras.add(documento(fonte))
    if len(alteradoras) == 1:
        return alteradoras.pop()
    return mencionadas.pop() if len(mencionadas) == 1 else ""


def paginas_com_clausula(paginas):
    # Um artigo pode começar em uma página e trazer os efeitos na seguinte.
    # Conserve a sequência do mesmo dispositivo, sem unir páginas distantes.
    artigos = {}
    for fonte, texto in paginas.items():
        artigo, _, pagina = fonte.rpartition(", p. ")
        if pagina.isdecimal():
            artigos.setdefault(artigo, []).append((int(pagina), fonte, texto))
    encontradas = {}
    for partes in artigos.values():
        for _, bloco in groupby(enumerate(sorted(partes)), key=lambda item: item[1][0] - item[0]):
            sequencia = {fonte: texto for _, (_, fonte, texto) in bloco}
            if contem_clausula_de_vigencia(" ".join(sequencia.values())):
                encontradas.update(sequencia)
    return encontradas


@tool
def buscar_clausula_no_pdf(ente: str, norma: str) -> tuple[dict, str]:
    """Procura uma disposição de vigência ou efeitos exclusivamente no PDF identificado."""
    texto, referencias = pesquisar_pdfs("vigência", ente, norma, clausula=True)
    paginas = {f: corpo for f, _, corpo in blocos_do_pdf(texto, set(referencias))}
    aviso = texto.splitlines()[0] if not referencias or texto.startswith("Limite de texto") else ""
    return paginas_com_clausula(paginas), aviso


@tool
def buscar_clausula_no_documento_nacional(caminho: str, url: str, lote: int, sha: str) -> tuple[dict, str]:
    """Lê no lote conferido os trechos do mesmo documento que originou a citação."""
    try:
        from .busca_por_assunto_cv import AcervoNacional, PASTA_PADRAO

        pasta = Path(os.getenv("FAISS_NACIONAL_PASTA", "").strip() or PASTA_PADRAO)
        acervo = AcervoNacional(pasta)
        encontrados = {}
        leu_documento = False
        tamanho = 0
        aviso = ""
        for trecho in acervo.iterar_lote(lote, "arquivo_trechos"):
            if trecho["sha_documento"] == sha:
                leu_documento = True
                if contem_clausula_de_vigencia(trecho["texto"]):
                    if tamanho + len(trecho["texto"]) > MAX_CARACTERES:
                        aviso = "Limite de texto atingido na leitura das cláusulas do documento."
                        continue
                    fonte = f"{caminho}, trecho {trecho['indice']} — {url}"
                    encontrados[fonte] = trecho["texto"]
                    tamanho += len(trecho["texto"])
        if not leu_documento:
            return {}, "Consulta incompleta. O documento citado não foi encontrado no lote indicado."
        return encontrados, aviso
    except (ImportError, OSError, ValueError, IndexError, KeyError, EOFError, RuntimeError) as erro:
        return {}, f"Consulta incompleta ao lote do acervo nacional: {erro}"


def completar_clausula(pergunta, citadas, evidencias, consultas, pedidos):
    """Retorna os trechos da própria norma e o registro da única tentativa, quando cabível."""
    pedido = normalizar(pergunta)
    pergunta_pelo_marco = re.search(
        r"\b(?:quando|em que data|em qual data|qual (?:foi |e )?a data)\b[^?]*"
        r"\b(?:publicad[ao]|publicacao|vigor|vigencia|efeitos)\b", pedido)
    if not pergunta_pelo_marco and not (DATA_DA_CONSULTA.search(pedido.replace("1º de ", "1 de ")) or re.search(r"\b\d{4}-\d{2}-\d{2}\b", pedido)):
        return {}, {}
    if not pergunta_pelo_marco and not re.search(r"\b(?:vigentes?|vigencia|vigor(?:a|ava|ou|ara|ar)?|(?:produz\w*|surt\w*) (?:seus )?efeitos)\b", pedido):
        return {}, {}
    alvo = escolher_documento(pedido, citadas, evidencias)
    if not alvo:
        return {}, {}

    links = {f: url for c in consultas if isinstance(c.artifact, dict)
             for f, url in c.artifact.get("fontes", {}).items()}
    material = {f: texto for f, texto in evidencias.items() if documento(f) == alvo}
    if alvo.endswith(".md"):
        encontradas = {f"{f} — {links[f]}": t for f, t in material.items() if f in links and contem_clausula_de_vigencia(t)}
    else:
        encontradas = paginas_com_clausula(material)
    if encontradas:
        return encontradas, {"norma": alvo, "resultado": "cláusula já lida neste turno", "referencias": list(encontradas)}

    aviso = ""
    if alvo.endswith(".md"):
        origens = {f: origem for c in consultas if isinstance(c.artifact, dict)
                   for f, origem in c.artifact.get("documentos", {}).items()}
        fonte = next((f for f in origens if documento(f) == alvo and f in links), None)
        if fonte is None:
            aviso = "O registro do trecho citado não informa o lote de origem para a leitura dirigida."
        else:
            encontradas, aviso = buscar_clausula_no_documento_nacional.invoke(
                {"caminho": alvo, "url": links[fonte], **origens[fonte]})
    else:
        pdf = re.fullmatch(r"PDF \[([^\]]+)\] (.+)", alvo)
        ente, norma = pdf.groups() if pdf else ("Distrito Federal", alvo)
        for consulta in consultas:
            filtros = pedidos.get(consulta.tool_call_id, {})
            if (consulta.name == "consulta_texto" and palavras(filtros.get("ente", "")) == palavras(ente)
                    and palavras(filtros.get("norma", "")) == palavras(norma)
                    and normalizar(filtros.get("expressao", "")) in {
                        "entra em vigor", "entrara em vigor", "clausula de vigencia", "vigencia", "produz efeitos"}):
                aviso = (consulta.text if consulta.status == "error" or consulta.text.startswith("Consulta incompleta")
                         else "A busca anterior não confirmou a cláusula na norma consultada.")
                return {}, {"norma": alvo, "resultado": "busca já realizada neste turno", "observacao": aviso}
        encontradas, aviso = buscar_clausula_no_pdf.invoke({"ente": ente, "norma": norma})

    if not encontradas and not aviso:
        aviso = "Nenhuma cláusula de vigência ou efeitos foi localizada no texto pesquisado."
    registro = {"norma": alvo, "resultado": "busca dirigida", "referencias": list(encontradas)}
    if aviso:
        registro["observacao"] = aviso
    return encontradas, registro
