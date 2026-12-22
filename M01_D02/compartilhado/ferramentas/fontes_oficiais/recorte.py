"""Usa o recorte assinado do ente quando disponível para pesquisa por assunto."""
import os
import sqlite3
from pathlib import Path

from openai import OpenAI, OpenAIError
from ..consulta_base_normativa.assunto_patronal import consulta_patronal
from ..consulta_base_normativa.busca_por_assunto_cv import referencia, vetorizar_pergunta
from ..consulta_base_normativa.conferencia_temporal_cv import conferir_candidatos
from ..consulta_base_normativa.consulta_base_normativa import buscar_no_acervo_nacional
from ..consulta_base_normativa.faiss_nacional_cv import AcervoNacional
from ..consulta_base_normativa.leitura_pdfs_ct import normalizar
from ..consulta_base_normativa.selecao_de_trechos_cv import selecionar_trechos


def localizar(ente):
    pasta = Path(os.environ.get("FAISS_NACIONAL_PASTA", ""))
    if not (pasta / "recortes_bloco28_v2").is_dir():
        return None
    nome, _, uf = ente.rpartition("/")
    if normalizar(ente) in {"df", "distrito federal", "distrito federal/df"}:
        escopo = {"ambito": "distrital", "ente": "Distrito Federal", "uf": "DF"}
    elif nome and len(uf) == 2 and normalizar(nome) != "estado":
        escopo = {"ambito": "municipal", "ente": nome, "uf": uf.upper()}
    else:
        return None
    acervo = AcervoNacional(pasta)
    if acervo.caminho_recorte(escopo).is_file():
        return acervo, escopo
    return None


def disponivel(ente):
    try:
        return bool(localizar(ente))
    except (OSError, KeyError, ValueError, RuntimeError):
        return False


def buscar(pergunta, ente, expressoes_pdf, objetivo, referencias_artigos):
    try:
        par = localizar(ente) if not referencias_artigos else None
        if not par:
            return buscar_no_acervo_nacional(pergunta, ente, expressoes_pdf, objetivo, referencias_artigos)
        acervo, escopo = par
        recorte = acervo.carregar_recorte(escopo)
        if objetivo == "aliquota_patronal":
            pergunta, expressoes_pdf = consulta_patronal(pergunta, ente, expressoes_pdf)
        candidatos = {}
        with OpenAI(max_retries=0) as cliente:
            hits = acervo.buscar(recorte, lambda meta, texto: True,
                                 lambda: vetorizar_pergunta(cliente, pergunta)[0])
            for i, (hit, _, _) in enumerate(hits, 1):
                m = hit["metadata"]
                candidatos[i] = {"ato": m["titulo"], "texto": hit["page_content"],
                    "origem": {"caminho": m["caminho"], "url": m["url"], "indice_no_documento": m["indice_no_documento"],
                               "id_trecho": hit["id"], "sha_documento": m["sha_git_documento"]}}
            tempos, resumo = conferir_candidatos(pergunta, candidatos)
            selecao = selecionar_trechos(cliente, pergunta, candidatos, conferencias_temporais=tempos)
        fontes, blocos = {}, []
        for item in selecao:
            t = candidatos[item.id]
            rotulo = referencia(t)
            fontes[rotulo] = t["origem"]["url"]
            blocos.append(f"{rotulo}\nDocumento de origem: {fontes[rotulo]}\nNorma: {t['ato']}\n{t['texto']}")
        d = {"fontes": fontes, "cobertura": [f"Recorte verificado de {ente}: {recorte['trechos']} trechos, {len(hits)} candidatos."],
             "sem_evidencia": not bool(blocos), "conferencia_temporal": [resumo, *tempos.values()] if tempos else [],
             "consultas_textuais": [{"ente": ente, "expressao": termo, "norma": ""} for termo in expressoes_pdf or []]}
        return "\n\n".join(blocos) or f"Busca no recorte de {ente} sem evidência aplicável.", d
    except (OSError, sqlite3.Error, RuntimeError, ValueError, KeyError, OpenAIError) as e:
        return f"Consulta incompleta ao recorte de {ente} ({type(e).__name__}).", []
