"""Conferência local do turno após o controle de saída. Não faz chamadas externas."""
import re
from .supervisao import chave

DOCUMENTAIS = {"citacao_sem_apoio", "falta_fonte", "fonte_nao_lida", "vigencia_sem_prova",
               "conflito_declaracao", "teto_como_obrigacao"}

def causa_retencao(registro):
    if registro.get("status") != "retida":
        return ""
    g = registro.get("governanca_28", {})
    for etapa in ("entrada", "bloqueio", "saida"):
        controle = g.get(etapa) or {}
        if controle.get("acao") and controle["acao"] != "permitir":
            return f"segurança · {etapa} · {controle.get('motivo', 'revisão')}"
    motivos = sorted(DOCUMENTAIS.intersection(registro.get("erros") or []))
    if motivos:
        return "documental · " + ", ".join(motivos)
    return "outra verificação · consulte os eventos do turno"

def _coincidencias(texto, fontes, leitura):
    """Exigir a referência exata e procurar a citação apenas no bloco correspondente."""
    d = leitura.artifact
    from .fontes_110 import artigos
    citacoes = [chave(c) for c in re.findall(r'["“«]([^"”»]{24,})["”»]', texto) if len(list(artigos(c)))<=1]
    for nome, codigo in d.get("origens_supabase_98", {}).items():
        url = d.get("fontes", {}).get(nome)
        if not url or not codigo:
            continue
        inicio = nome + "\nDocumento de origem: " + url + "\nNorma: "
        _, separador, bloco = leitura.text.partition(inicio)
        if not separador:
            continue
        for outra in d["fontes"]:
            bloco = bloco.partition("\n\n"+outra+"\nDocumento de origem: ")[0]
        corpo = chave(bloco.partition("\n")[2])
        for i, fonte in enumerate(fontes, 1):
            if fonte in (nome, nome+" — "+url):
                yield {"fonte": i, "trecho": codigo,
                       "citacao_literal": any(len(c) >= 24 and c in corpo for c in citacoes)}

def vincular_entrega(registro, mensagens):
    """Não registrar o texto do documento, dados da pergunta ou credenciais no evento."""
    execucao = registro["producao_30"]
    g = registro["governanca_28"]
    motivo = causa_retencao(registro)
    if motivo and g.get("atendimento_95"):
        g["atendimento_95"]["motivo"] = motivo
    execucao["vinculos"] = []
    if motivo or not mensagens or mensagens[0].id != registro["id"]:
        return
    final = registro["final"]
    for m in mensagens:
        if m.type != "tool" or m.name != "consulta_vetorial" or m.status != "success":
            continue
        d = m.artifact if isinstance(m.artifact, dict) else {}
        b = d.get("backend_96") or {}
        if (d.get("retida_28") or d.get("sem_evidencia") or b.get("usado") != "SUPABASE"
                or not b.get("versao") or not b.get("candidatos") or not b.get("total")
                or b.get("solicitado") != execucao["modo"]):
            continue
        if not any(e.get("etapa") == "vetorial" and all(e.get(k)==b.get(k)
                   for k in ("versao","solicitado","usado","total","candidatos","escopo","artigo_confirmado"))
                   for e in execucao["eventos"]):
            continue
        for item in _coincidencias(final["resposta"], final["fontes"], m):
            if item not in execucao["vinculos"]:
                execucao["vinculos"].append(item)

def rotulo_busca(b):
    usado = b.get("usado")
    if usado=="SUPABASE" and b.get("versao") and b.get("candidatos"):
        return "Supabase" if b.get("solicitado")!="HIBRIDO" else "Híbrido · Supabase"
    if usado=="FAISS" and b.get("solicitado")=="HIBRIDO":
        return "Híbrido · FAISS" if "rpc_ms" not in b else "Híbrido · Supabase → FAISS"
    if usado in ("FAISS","catálogo federal FAISS"):
        return usado
    return "Busca vetorial · "+(b.get("solicitado") or "sem base confirmada")

def mostrar_resultado(registro):
    execucao = registro.get("producao_30", {})
    vetores = [e for e in execucao.get("eventos", []) if e["etapa"]=="vetorial"]
    if not vetores:
        print("Sem evento de busca vetorial neste turno.")
    for e in vetores:
        if e.get("solicitado") != execucao.get("modo"):
            print("Atenção · seleção e pedido de busca divergentes.")
        if "artigo_confirmado" in e and e.get("usado") == "SUPABASE":
            print("Supabase · escopo",e.get("escopo"),"· norma e artigo",
                  "confirmados" if e["artigo_confirmado"] else "sem confirmação",
                  "· consultas ao banco",e.get("consultas_rpc",0))
        if e.get("usado") == "SUPABASE":
            ok = bool(e.get("versao") and e.get("total") and e.get("candidatos"))
            print("Supabase ·", "retorno conferido" if ok else "sem retorno confirmado")
    for v in execucao.get("vinculos", []):
        print("Vínculo com Supabase · fonte", v["fonte"], "· trecho", v["trecho"],
              "· citação literal", "sim" if v["citacao_literal"] else "sem confirmação")
    if not execucao.get("vinculos") and execucao.get("modo") in ("SUPABASE","HIBRIDO"):
        print("Vínculo com Supabase · sem confirmação na resposta")
    if registro.get("correcao_premissa_98"):
        print("Proposta revista com passagem do turno ·",registro["correcao_premissa_98"])
    if causa_retencao(registro):
        print("Retenção ·", causa_retencao(registro))
