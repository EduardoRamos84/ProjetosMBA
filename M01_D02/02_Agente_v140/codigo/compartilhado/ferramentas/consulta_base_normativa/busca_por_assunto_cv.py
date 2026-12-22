"""Busca semântica em todas as partes do FAISS nacional do LeisBrasil."""

import os
from pathlib import Path
from urllib.parse import quote

import faiss
import numpy as np
from compartilhado.callbacks_do_agente import registrar_uso_vetorial
from openai import OpenAI, OpenAIError

from .artigos_da_mesma_lei_cv import artigos_da_pergunta, cabecalhos_com_texto, identidade_do_titulo, localizar_artigos
from .conferencia_temporal_cv import conferir_candidatos
from .faiss_nacional_cv import (
    DIMENSOES, K_CANDIDATOS_FAISS, MODELO, AcervoNacional, caminho_no_escopo, prefixos_do_ente,
)
from .leis_federais_cv import buscar_artigos_federais, pede_lei_federal
from .leitura_pdfs_ct import normalizar, normalizar_ente
from .selecao_de_trechos_cv import TOTAL_TRECHOS_SELECIONADOS, selecionar_trechos

PASTA_PADRAO = Path(__file__).resolve().parents[3] / "dados" / "faiss_nacional"


def vetorizar_pergunta(cliente, pergunta):
    resposta = cliente.embeddings.create(model=MODELO, dimensions=DIMENSOES, input=pergunta)
    registrar_uso_vetorial("embedding", MODELO, getattr(resposta, "usage", None))
    vetor = np.asarray([resposta.data[0].embedding], dtype=np.float32)
    if vetor.shape != (1, DIMENSOES) or not np.isfinite(vetor).all():
        raise ValueError("O vetor da pergunta é incompatível com o FAISS nacional.")
    norma = np.linalg.norm(vetor)
    if not np.isfinite(norma) or norma == 0:
        raise ValueError("A norma do vetor da pergunta é inválida.")
    faiss.normalize_L2(vetor)
    return vetor


def referencia(trecho):
    origem = trecho["origem"]
    return f"{quote(origem['caminho'])}, trecho {origem['indice_no_documento']}"


def prefixos_da_norma(ente: str) -> list[str]:
    """Traduz o ente pedido para a organização dos arquivos do LeisBrasil."""
    if normalizar(ente) in {"uniao", "federal", "brasil"}:
        return ["federal/"]
    if normalizar(ente) in {"df", "distrito federal", "distrito federal/df"}:
        return prefixos_do_ente({"ambito": "distrital", "uf": "DF"})
    nome, separador, uf = ente.rpartition("/")
    if not separador or not nome.strip():
        raise ValueError("Informe o ente da norma como Município/UF, Estado/UF ou Distrito Federal.")
    ambito = "estadual" if normalizar(nome) == "estado" else "municipal"
    return prefixos_do_ente({"ambito": ambito, "ente": normalizar_ente(nome), "uf": uf.strip().upper()})


def pesquisar_assunto_nacional(
    pergunta: str, ente_da_norma: str = "", expressoes_pdf: list[str] | None = None,
    *, referencias: list[tuple[str, str]] | None = None,
) -> tuple[str, dict | list]:
    """Pesquisa o índice completo e entrega os trechos selecionados com referências de origem."""
    if not pergunta.strip():
        return "Consulta incompleta. Informe a pergunta para a busca nacional.", []
    pasta = Path(os.environ.get("FAISS_NACIONAL_PASTA", "").strip() or PASTA_PADRAO)
    ente = ente_da_norma.strip()
    referencias = referencias or artigos_da_pergunta(pergunta)
    if not ente and referencias and pede_lei_federal(pergunta):
        ente = "União"
    try:
        prefixos = prefixos_da_norma(ente) if ente else []
    except (ValueError, RuntimeError) as erro:
        return f"Consulta incompleta. Filtro de ente inválido: {erro}", []
    aviso_selecao = ""
    try:
        acervo = AcervoNacional(pasta)
        estado = acervo.conferir_disponibilidade()
        if estado["arquivos_ausentes"]:
            return (f"Consulta incompleta. Arquivos ausentes no acervo nacional: {estado['arquivos_ausentes']}. "
                    f"Pasta: {pasta}. Primeiro ausente: {estado['exemplos_ausentes'][0]}.", [])
        with OpenAI(max_retries=0) as cliente:
            vetor = vetorizar_pergunta(cliente, pergunta)
            resultados = acervo.buscar_em_todas_as_partes(vetor, k=K_CANDIDATOS_FAISS)
            # A busca continua nacional. Se foi pedida a lei do próprio ente, o
            # caminho de origem decide quais candidatos podem chegar ao seletor.
            aplicaveis = [t for _, t in resultados
                          if not prefixos or caminho_no_escopo(t["origem"]["caminho"], prefixos)]
            exatos = localizar_artigos(acervo, aplicaveis, referencias) if ente and referencias else []
            federal_exata = prefixos == ["federal/"] and bool(referencias)
            if federal_exata:
                cobertos = {(identidade_do_titulo(t["ato"]), n) for t, _ in exatos
                            for n in cabecalhos_com_texto(t["texto"])}
                faltantes = {}
                for norma, numero in referencias:
                    if (identidade_do_titulo(norma), numero) not in cobertos:
                        faltantes.setdefault(norma, []).append((norma, numero))
                for grupo in faltantes.values():
                    exatos.extend(buscar_artigos_federais(acervo, grupo))
                # Com norma e artigo explícitos, um candidato apenas temático não serve de fonte.
                aplicaveis = []
            # Um trecho pode cobrir dois artigos. Reserve uma só vaga e preserve o limite da seleção.
            if type(TOTAL_TRECHOS_SELECIONADOS) is not int or TOTAL_TRECHOS_SELECIONADOS < 1:
                raise ValueError("O limite de trechos selecionados deve ser um inteiro positivo.")
            entregues = {}
            for trecho, motivo in exatos:
                entregues.setdefault(trecho["origem"]["id_trecho"], (trecho, motivo))
                if len(entregues) == TOTAL_TRECHOS_SELECIONADOS:
                    break
            # O seletor por assunto ocupa as vagas restantes; o ranking registrado continua o original.
            restantes = sorted((t for t in aplicaveis if t["origem"]["id_trecho"] not in entregues),
                               key=lambda t: t["origem"]["id_trecho"])
            candidatos = dict(enumerate(restantes, start=1))
            todos = [*restantes, *(trecho for trecho, _ in entregues.values())]
            conferencias, resumo = conferir_candidatos(pergunta, dict(enumerate(todos, start=1)))
            vagas = TOTAL_TRECHOS_SELECIONADOS - len(entregues)
            if candidatos and vagas:
                try:
                    escolhas = selecionar_trechos(cliente, pergunta, candidatos, quantidade=vagas,
                                                  conferencias_temporais={i: c for i, c in conferencias.items()
                                                                         if i in candidatos})
                except (OpenAIError, ValueError) as erro:
                    if not entregues:
                        raise
                    aviso_selecao = f"Seleção adicional por assunto incompleta ({type(erro).__name__})."
                    escolhas = []
                for escolha in escolhas:
                    trecho = candidatos[escolha.id]
                    entregues[trecho["origem"]["id_trecho"]] = (trecho, escolha.motivo)
    except OpenAIError as erro:
        return f"Consulta incompleta. A API da busca nacional retornou {type(erro).__name__}.", []
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, ImportError) as erro:
        return (f"Consulta incompleta. Confira FAISS_NACIONAL_PASTA ({pasta}) e os arquivos do "
                f"acervo nacional. Detalhe: {erro}", [])

    fontes, blocos, selecao = {}, [], []
    documentos = {}
    for ordem, (trecho, motivo) in enumerate(entregues.values(), start=1):
        rotulo = referencia(trecho)
        url = trecho["origem"]["url"]
        fontes[rotulo] = url
        origem = trecho["origem"]
        if "lote" in origem:
            documentos[rotulo] = {"lote": origem["lote"], "sha": origem["sha_documento"]}
        blocos.append(f"{rotulo}\nDocumento de origem: {url}\nNorma: {trecho['ato']}\n{trecho['texto']}")
        selecao.append(f"{ordem}º | {rotulo} | {motivo}")
    artefato = {
        "fontes": fontes,
        "cobertura": [f"{len(acervo.partes)} partes pesquisadas | {estado['vetores']} vetores | {len(resultados)} candidatos"],
        "candidatos": [f"{i}º | {referencia(t)} | cosseno {score:.6f}"
                       for i, (score, t) in enumerate(resultados, start=1)],
        "selecao": selecao,
    }
    if federal_exata:
        cobertos = {(identidade_do_titulo(t["ato"]), n) for t, _ in entregues.values()
                    for n in cabecalhos_com_texto(t["texto"])}
        sem_texto = [f"art. {n} da {norma}" for norma, n in referencias
                     if (identidade_do_titulo(norma), n) not in cobertos]
        if sem_texto:
            aviso = "Dispositivos federais sem texto confirmado nesta resposta: " + ", ".join(sem_texto) + "."
            artefato["cobertura"].append(aviso)
            if blocos:
                blocos.insert(0, aviso)
    if aviso_selecao:
        artefato["cobertura"].append(aviso_selecao)
        blocos.insert(0, aviso_selecao)
    if documentos:
        artefato["documentos"] = documentos
    if conferencias:
        artefato["conferencia_temporal"] = [resumo, *conferencias.values()]
    if not blocos:
        alvo = f" para {ente}" if ente else ""
        aviso = f"Busca vetorial concluída sem evidência aplicável{alvo} entre os candidatos recuperados."
        artefato["sem_evidencia"] = True
        if ente and expressoes_pdf:
            # Cada expressão vai para a ferramenta textual com o ente explícito.
            # Um pedido exclusivo ao FAISS chega com a lista de expressões vazia.
            artefato["consultas_textuais"] = [
                {"ente": ente, "expressao": termo.strip(), "norma": ""}
                for termo in expressoes_pdf if termo.strip()
            ]
        return (aviso + " " + artefato["cobertura"][-1] if federal_exata else aviso), artefato
    return "\n\n".join(blocos), artefato
