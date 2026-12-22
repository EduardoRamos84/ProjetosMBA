"""Bloco 40 · confronto entre o pedido corrente, a leitura original e as ressalvas."""
import re
from urllib.parse import urlsplit, parse_qs

from langchain_core.messages import AIMessage
from .autonomia_35 import API, CSV, vigentes, local, restrito, tentativas
from .estabilidade_130 import limpo, mesmo, meta
from .supervisao import ler_resposta, pedido_crp_95, conferir_crp_95


def impedimento(dados):
    return any(dados.get(k) for k in (
        "erro", "bloqueio", "opcoes", "aguarda_ente", "retida_28", "sem_evidencia", "so_pista",
        "recorte_parcial", "incidente_38", "corte_do_documento_95", "conflito", "divergencia",
        "esclarecimento_35", "destino_humano", "cancelado", "revogado", "suspenso"))


def fonte_do_ente(obj, mensagem, ente, recurso):
    """CNPJ e município iguais no cabeçalho, no cadastro e no endereço da consulta."""
    if not obj or not ente or not mesmo(ente, ente.get("municipio"), ente.get("uf")):
        return False
    nome, sep, doc = obj.resposta.partition("\n")[0].partition(" · CNPJ ")
    if (not sep or limpo(nome) != limpo(ente["municipio"]+"/"+ente["uf"])
            or not re.fullmatch(r"[\d./-]+", doc) or re.sub(r"\D","",doc) != ente["cnpj"]):
        return False
    fontes = [f for f in obj.fontes if recurso in f]
    if len(fontes) != 1 or fontes[0] not in (meta(mensagem).get("fontes") or []):
        return False
    u = urlsplit(fontes[0].partition(" — ")[2])
    return (u.scheme == "https" and u.netloc == "apicadprev.trabalho.gov.br"
            and u.path.strip("/") == recurso and parse_qs(u.query).get("nr_cnpj_entidade") == [ente["cnpj"]])


def crp_atual(state):
    """Extrato de um CRP, preservando o texto do CADPREV e as verificações de entrega."""
    itens = vigentes(state)
    if len(itens) != 1 or (state.get("correcao_21") or {}).get("ativa"):
        return
    i, g = itens[0], state["guarda_28"]
    q, leituras = tentativas(state["messages"])
    ancora = g.get("ancora_37") or {}
    ref = g.get("contexto_116") or {}
    if (len(leituras) != 1 or impedimento(g) or g.get("entrada",{}).get("acao") != "permitir"
            or ancora.get("pedido") != q.id or ancora.get("risco") != "rotina" or ancora.get("proposicao")
            or i["resource"] != "documento_administrativo" or i["action"] != "consultar"
            or i.get("filter_regime") not in (None,"","RPPS")
            or limpo(i.get("filter_period")) not in ("","atual","hoje","atualmente")
            or any(i.get(k) for k in ("filter_plan","filter_group","filter_law","filter_article",
                                      "filter_sources","tipo_calculo"))
            or not pedido_crp_95(q.text) or restrito(q,itens) or ref.get("multiplo")
            or ref.get("tema") != "crp" or q.additional_kwargs.get("referencia_116") != ref):
        return
    nome, uf = local(i)
    if not nome or not uf:
        return
    texto = re.sub(r"\b"+re.escape(limpo(nome))+r"(?:\s*/\s*"+re.escape(limpo(uf))+r")?\b"," ",limpo(q.text))
    palavras = set(re.findall(r"[a-z]+",texto))
    if ("crp" not in palavras or re.search(r"[^a-z ?.,!]",texto) or palavras - set(
            "qual qua como esta a o e da de do em no na situacao status crp atual atualmente hoje vigente validade".split())):
        return
    m = leituras[0]
    inicio = next(j for j,p in enumerate(state["messages"]) if p is q)
    pedidos = [c for p in state["messages"][inicio+1:] if isinstance(p,AIMessage) for c in p.tool_calls]
    if len(pedidos) != 1 or not m.tool_call_id or pedidos[0]["id"] != m.tool_call_id:
        return
    b, dados = pedidos[0]["args"], meta(m)
    e = dados.get("ente") or {}
    if (impedimento(dados) or m.status != "success" or pedidos[0]["name"] != API or m.name != API
            or dados.get("ferramenta") != API or dados.get("tipo_consulta") != "crp"
            or b.get("tipo_consulta") != "crp" or b.get("data_referencia") or b.get("exercicio")
            or not mesmo(e,nome,uf) or not mesmo(e,b.get("ente"),b.get("uf"))
            or not mesmo(e,ref.get("ente"),ref.get("uf")) or e["cnpj"] != ref.get("cnpj")
            or i.get("filter_cnpj") and re.sub(r"\D","",i["filter_cnpj"]) != e["cnpj"]):
        return
    obj = ler_resposta(m.text)
    if (not obj or obj.limitacoes or not fonte_do_ente(obj,m,e,"RPPS_CRP")
            or re.search(r"revog|suspens|cancel|anulad|diverg|conflito", limpo(obj.resposta))
            or any(len(re.findall(r"(?im)^"+k,obj.resposta)) != 1 for k in
                   (r"CRP\s+",r"Emissão:",r"Data da consulta:",r"Tipo de emissão:"))
            or obj.resposta.count("Validade até:") != 1):
        return
    # Datas de atualização da API e dos dados não substituem emissão, validade ou consulta.
    # O mesmo verificador confronta a situação explícita com as três datas do certificado.
    saida = conferir_crp_95(q.text,obj,leituras)
    if "situação indicada no CADPREV em" in saida.resposta and not saida.limitacoes:
        return AIMessage(content=saida.model_dump_json(), response_metadata={
            "extrato_131":[m.tool_call_id], "conferencia_crp_40":True,
            "contexto_v18":{"ente":e,"modo":"crp"}})


def vincular_ressalvas(state, candidata, passagens):
    """Resolver uma limitação do cadastro sem usá-lo como prova de texto legal."""
    from .criterios_136 import _ALVO
    obj = ler_resposta(candidata.text)
    if not obj or _ALVO.search(obj.resposta) or not any(_ALVO.search(s) for s in obj.limitacoes):
        return
    itens = vigentes(state)
    q, leituras = tentativas(state["messages"])
    g = state.get("guarda_28") or {}
    res = state.get("resultado_19") or {}
    caso = res.get("caso") or {}
    if (len(itens)!=1 or impedimento(g) or g.get("entrada",{}).get("acao") != "permitir"
            or (g.get("contexto_116") or {}).get("tema") != "norma_segregacao"
            or res.get("task_id") != q.id or caso.get("task_id") != q.id or caso.get("pergunta") != q.text
            or caso.get("simulado") or restrito(q,itens) or any(res.get(k) for k in
               ("conflitos","arbitragem","revisao","human_escalation_required"))):
        return
    nome, uf = local(itens[0])
    if not nome or not uf:
        return
    novas = []
    for aviso in obj.limitacoes:
        refs = list(_ALVO.finditer(aviso))
        if not refs:
            novas.append(aviso)
            continue
        if len(refs)!=1 or not re.search(r"\bo trecho F\d+\.\d+ não (?:informa|contém|identifica|comprova) ",aviso,re.I):
            return
        ref = refs[0]
        f = (caso.get("fontes") or {}).get(ref[1]) or {}
        lidas = [m for m in leituras if m.tool_call_id and m.tool_call_id==f.get("leitura")]
        if (len(lidas)!=1 or f.get("papel")!="cadastro" or impedimento(f)
                or f.get("ente")!=caso.get("ente") or limpo(caso.get("ente"))!=limpo(nome+"/"+uf)):
            return
        m = lidas[0]
        d = meta(m)
        csv = ler_resposta(m.text)
        if (m.name!=CSV or m.status!="success" or impedimento(d) or not mesmo(d.get("ente"),nome,uf)
                or d.get("consulta_curta")!="segregacao" or not csv or csv.limitacoes
                or f.get("origem") not in obj.fontes or f["origem"] not in csv.fontes
                or not f["origem"].startswith("CSV CADPREV — ") or f.get("texto")!=csv.resposta):
            return
        trecho = passagens(ref[1],csv.resposta).get(ref[0])
        if not trecho or trecho not in " ".join(csv.resposta.split()):
            return
        novas.append(_ALVO.sub("do CSV do CADPREV",aviso))
    dados = obj.model_copy(update={"limitacoes":novas})
    return candidata.model_copy(update={"content":dados.model_dump_json()})
