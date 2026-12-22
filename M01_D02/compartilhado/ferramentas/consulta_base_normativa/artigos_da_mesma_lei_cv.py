"""Localiza cabeçalhos nos trechos de uma lei já identificada pelo FAISS."""

import re
from collections import defaultdict

from .artigos_dos_trechos import CABECALHO, CITACAO_ARTIGOS, CONTINUACAO, NUMERO, numero_artigo
from .leitura_pdfs_ct import normalizar_titulo
from .norma_identificada import ATO, atos_mencionados


def identidade_do_titulo(titulo):
    # A data por extenso ou em formato DD/MM/AAAA faz parte do título do acervo.
    # Uma lei citada depois do título (por exemplo, na ementa) não identifica o documento.
    titulo = normalizar_titulo(titulo.removeprefix("Norma: "))
    titulo = re.sub(r",?\s+de\s+\d{1,2}(?:/\d{1,2}/|(?:º)? de [a-z]+ de )(\d{4})\b", r"/\1", titulo, count=1)
    ato = ATO.match(titulo)
    return next(iter(atos_mencionados(ato[0]))) if ato else None


def artigos_da_pergunta(pergunta):
    atos = atos_mencionados(pergunta)
    mencoes = list(CITACAO_ARTIGOS.finditer(pergunta))
    if len(atos) != 1 or any(CONTINUACAO.match(pergunta, m.end()) for m in mencoes):
        return []
    tipo, numero, ano = atos.pop()
    return [(f"{tipo} {numero}/{ano}", numero_artigo(n)) for m in mencoes
            for n in re.findall(NUMERO, m["lista"] or m["unico"], re.I)]


def cabecalhos_com_texto(texto):
    """Mede o texto de cada artigo dentro do trecho, sem contar citações ou cabeçalhos isolados."""
    artigos = list(CABECALHO.finditer(texto))
    tamanhos = {}
    for pos, artigo in enumerate(artigos):
        fim = artigos[pos + 1].start() if pos + 1 < len(artigos) else len(texto)
        corpo = texto[artigo.end():fim].strip(" .:*–—-\n\r\t")
        if corpo:
            numero = numero_artigo(artigo[1])
            tamanhos[numero] = max(len(corpo), tamanhos.get(numero, 0))
    return tamanhos


def localizar_artigos(acervo, candidatos, referencias):
    """Lê cada lote necessário uma vez. Todas as origens vêm de candidatos do próprio ente."""
    pedidos = {}
    for norma, numero in referencias:
        identidade = identidade_do_titulo(norma)
        if identidade and re.fullmatch(NUMERO, numero, re.I):
            pedidos.setdefault((identidade, numero_artigo(numero)), None)
    if not pedidos:
        return []

    por_norma = defaultdict(dict)
    for trecho in candidatos:
        identidade = identidade_do_titulo(trecho["ato"])
        origem = trecho["origem"]
        if identidade and "lote" in origem and "sha_documento" in origem:
            chave = (origem["lote"], origem["sha_documento"], origem["caminho"])
            por_norma[identidade].setdefault(chave, []).append(trecho)

    por_lote = defaultdict(dict)
    for identidade, numero in pedidos:
        documentos = por_norma[identidade]
        if len(documentos) != 1:  # Duas versões distintas exigem evidência de qual delas aplicar.
            continue
        (lote, sha, _), trechos = next(iter(documentos.items()))
        achados = [(cabecalhos_com_texto(t["texto"]).get(numero, 0), t) for t in trechos]
        tamanho, trecho = max(achados, key=lambda item: item[0])
        if tamanho:
            pedidos[identidade, numero] = (trecho, f"Art. {numero} localizado no candidato vetorial.")
        else:
            _, numeros = por_lote[lote].setdefault(sha, (trechos[0], {}))
            numeros[numero] = (identidade, numero)

    # O lote tem outros documentos. Só abrimos a procura por cabeçalho depois de conferir o SHA.
    for lote, documentos in por_lote.items():
        melhores = {}
        for registro in acervo.iterar_lote(lote, "arquivo_trechos"):
            dados = documentos.get(registro["sha_documento"])
            if dados is None:
                continue
            base, numeros = dados
            texto = registro["texto"]
            for numero, tamanho in cabecalhos_com_texto(texto).items():
                chave = numeros.get(numero)
                if chave is None or tamanho <= melhores.get(chave, 0):
                    continue
                if len(texto) != registro["fim_corpo"] - registro["inicio_corpo"]:
                    raise ValueError("Intervalo inconsistente no trecho do artigo identificado.")
                melhores[chave] = tamanho
                origem = {**base["origem"], "id_trecho": registro["id"], "indice_no_documento": registro["indice"]}
                trecho = {**base, "texto": texto, "origem": origem}
                motivo = (f"Art. {numero} localizado nos trechos da mesma lei, a partir do candidato "
                          f"de índice {base['origem']['indice_no_documento']}.")
                pedidos[chave] = (trecho, motivo)

    return [achado for achado in pedidos.values() if achado]
