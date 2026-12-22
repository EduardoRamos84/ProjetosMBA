"""Bloco 40. Continuação de uma consulta anual de contribuição civil.

A conversa fornece a identidade e o exercício. As alíquotas e suas referências
vêm exclusivamente das ferramentas do pedido atual.
"""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import re

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from compartilhado.ferramentas.identificacao_municipio.identificar_municipio import ente_retomado
from compartilhado.ferramentas.cadprev.consulta_draa import COMPONENTES, apresentar_planos
from compartilhado.ferramentas.cadprev.leitura_csv_cadprev import ARQUIVOS, PORTAL, REFERENCIA
from .autonomia_35 import API, CSV, local, pedido, restrito, vigentes
from .conciliacao_131 import referencia_api
from .estabilidade_130 import limpo, mesmo, meta
from .provas_138 import CACHE, cache_valido
from .saida_estruturada import RespostaPrevidenciaria
from .supervisao import ler_resposta

# A rota curta não pode reduzir um pedido jurídico, suplementar ou de comparação.
_GRUPOS = {"Ente": r"patronal|do ente", "Ativos": r"ativos?",
           "Aposentados": r"aposentados?", "Pensionistas": r"pensionistas?"}
_TERMOS = set(("e a o as os de da do dos das em no na nos nas desse deste municipio ente "
               "qual quais foi foram sao para por ao me informe mostre quanto contribui "
               "contribuicao contribuicoes aliquota aliquotas percentual percentuais "
               "patronal normal total composicao componentes segurado segurados servidor servidores "
               "ativo ativos aposentado aposentados pensionista pensionistas ano exercicio "
               "draa declarada declarado declaradas declarados cadprev fonte fontes planos plano "
               "ambos cada financeiro previdenciario").split())


@dataclass(frozen=True)
class Recorte:
    nome: str
    uf: str
    cnpj: str
    ano: int
    grupo: str

    def filtros(self):
        return dict(ente=self.nome, uf=self.uf, exercicio=self.ano,
                    categoria=self.grupo, data_referencia="")


def _grupo(texto):
    grupos = [g for g, padrao in _GRUPOS.items() if re.search(r"\b(?:" + padrao + r")\b", texto)]
    return grupos[0] if len(grupos) == 1 else ("vários" if grupos else None)


_RECURSOS = {"dados_financeiros", "declaracao_previdenciaria"}


def _ano_comprovado(mensagens, nome, uf, cnpj):
    # Apenas o DRAA efetivamente lido e entregue no pedido imediatamente anterior.
    if not mensagens or not isinstance(mensagens[-1], AIMessage) or mensagens[-1].tool_calls:
        return
    final = ler_resposta(mensagens[-1].text)
    lidas = [m for m in mensagens if isinstance(m, ToolMessage)]
    chamadas = [c for m in mensagens if isinstance(m, AIMessage) for c in m.tool_calls]
    if not final or final.limitacoes or len(lidas) != 1 or len(chamadas) != 1:
        return
    m, c = lidas[0], chamadas[0]
    a, b = meta(m), c["args"]
    ano = b.get("exercicio")
    e = a.get("ente")
    if (c["name"] != API or m.name != API or m.status != "success" or not c["id"]
            or m.tool_call_id != c["id"] or b.get("tipo_consulta") != "draa"
            or not mesmo(e, nome, uf) or e.get("cnpj") != cnpj or b.get("uf") != uf
            or limpo(b.get("ente")) != limpo(nome) or type(ano) is not int
            or any(a.get(k) for k in ("opcoes", "faltam", "erro", "retida_28", "sem_evidencia"))
            or (a.get("escopo_v18") or {}).get("ano", a.get("exercicio")) != ano):
        return
    corpo = ler_resposta(m.text)
    if corpo and not corpo.limitacoes and any(f in corpo.fontes and f in final.fontes and
            referencia_api(f, "DRAA_PLANO_CUSTEIO", cnpj, ano) for f in a.get("fontes", [])):
        return str(ano)


def escopo(state):
    """Confere a autorização, o turno de origem e o ano, inclusive após resposta parcial."""
    itens = vigentes(state)
    g = state.get("guarda_28") or {}
    if (len(itens) != 1 or (state.get("correcao_21") or {}).get("ativa")
            or g.get("entrada", {}).get("acao") != "permitir" or g.get("bloqueio")
            or g.get("esclarecimento_35") or g.get("destino_humano")):
        return
    ancora = g.get("ancora_37") or {}
    if ancora and (ancora.get("pedido") != g.get("pedido") or ancora.get("risco") != "rotina"
                   or ancora.get("proposicao")):
        return
    i = itens[0]
    if (i["action"] != "consultar" or i["resource"] not in _RECURSOS
            or any(i.get(k) for k in ("tipo_calculo", "filter_law", "filter_article", "filter_plan"))
            or i.get("filter_regime") not in (None, "", "RPPS")
            or limpo(i.get("filter_sources")) not in ("", "cadprev", "draa", "draa cadprev")):
        return
    msgs = state["messages"]
    pos = [j for j, m in enumerate(msgs) if isinstance(m, HumanMessage)]
    if not pos:
        return
    q = msgs[pos[-1]]
    ref = q.additional_kwargs.get("referencia_116") or {}
    if (q.id != g.get("pedido") or ref != g.get("contexto_116") or restrito(q, itens)
            or ref.get("multiplo") or ref.get("recurso") != i["resource"]):
        return
    nome, uf = local(i)
    if not nome or not uf or (limpo(ref.get("ente")), ref.get("uf")) != (limpo(nome), uf):
        return
    texto = limpo(q.text).strip(" .!?")
    if texto != limpo(q.additional_kwargs.get("original_95", q.text)).strip(" .!?"):
        return
    anos = re.findall(r"\b(?:19|20)\d{2}\b", texto)
    ano = str(i.get("filter_period") or "")
    cnpj = ""
    anterior = {}
    if ref.get("origem") == "conversa" and i.get("is_follow_up") and len(pos) >= 2:
        ente = ente_retomado(msgs[:pos[-1] + 1])
        if not mesmo(ente, nome, uf) or ente.get("cnpj") != ref.get("cnpj"):
            return
        cnpj = ente["cnpj"]
        anterior = msgs[pos[-2]].additional_kwargs.get("referencia_116") or {}
        if not anos:
            if (anterior.get("recurso") not in _RECURSOS or anterior.get("uf") != uf
                    or limpo(anterior.get("ente")) != limpo(nome)):
                return
            previo = str(anterior.get("periodo") or "")
            if anterior.get("recurso") != i["resource"]:
                # Entre rótulos diferentes, exija uma pergunta anterior sobre contribuição.
                tema_previo = limpo(msgs[pos[-2]].text)
                if not re.search(r"\b(?:patronal|contribuic\w+|aliquotas?|draa)\b", tema_previo):
                    return
            if not previo:
                previo = _ano_comprovado(msgs[pos[-2]:pos[-1]], nome, uf, cnpj)
            if ano and ano != previo:
                return
            ano = previo
    elif ref.get("origem") == "pergunta":
        alvo = re.escape(limpo(nome)) + r"\s*/\s*" + re.escape(uf.lower())
        texto, ocorrencias = re.subn(r"\b" + alvo + r"\b", " ", texto)
        if ocorrencias != 1 or not anos:
            return
    else:
        return
    if (ref.get("periodo") and str(ref["periodo"]) != ano):
        return
    if (not re.fullmatch(r"(?:19|20)\d{2}", ano) or (anos and anos != [ano])
            or (i.get("filter_cnpj") and re.sub(r"\D", "", i["filter_cnpj"]) != cnpj)):
        return
    resto = re.sub(r"\b(?:19|20)\d{2}\b", " ", texto)
    if re.search(r"[^a-z ,.?!\-]", resto) or set(re.findall("[a-z]+", resto)) - _TERMOS:
        return
    if ("financeiro" in resto) != ("previdenciario" in resto):
        return
    grupo = _grupo(resto)
    # Na continuação sem subgrupo, detalhar os três grupos civis. A ferramenta
    # usa "Todas", mas o quadro de resposta não deve repetir a parte patronal.
    if (grupo is None and anterior.get("recurso") in _RECURSOS
            and re.fullmatch(r"e (?:as? )?(?:aliquotas? |contribuic(?:ao|oes) )?dos servidores",resto.strip())
            and limpo(i.get("filter_group")) in ("servidores","servidores civis")
            and "servidores" in limpo(i.get("filter_topic"))
            and _grupo(limpo(i.get("filter_topic"))) is None
            and not re.search(r"militar|suplementar|vigencia|legislacao|dipr|taxa|historica",limpo(i.get("filter_topic")))):
        return Recorte(nome,uf,cnpj,int(ano),"Todas")
    if grupo not in _GRUPOS or (grupo != "Ente" and not re.search(r"contribui|aliquota|percentual", resto)
                     and anterior.get("recurso") not in _RECURSOS):
        return
    tema = limpo(i.get("filter_topic"))
    if re.search(r"suplementar|vigencia|legislacao|aliquota historica|dipr|militar|taxa de administracao", tema):
        return
    if i.get("filter_group") and _grupo(limpo(i["filter_group"])) != grupo:
        return
    if _grupo(tema) not in (None, grupo):
        return
    return Recorte(nome, uf, cnpj, int(ano), grupo)


def _turno(state):
    msgs = state["messages"]
    inicio = max(j for j, m in enumerate(msgs) if isinstance(m, HumanMessage))
    return msgs[inicio:]


def solicitar(state, proposta=None):
    """Um único pedido ao CADPREV, sempre pelo supervisor e pelo controle de delegação."""
    if proposta is not None and (proposta.tool_calls or proposta.invalid_tool_calls or any(proposta.response_metadata.get(k)
            for k in ("bloqueado_95", "retomada_validada_95", "contingencia_38"))):
        return
    rec = escopo(state)
    if not rec or len(_turno(state)) != 1:
        return
    if proposta is None and not rec.cnpj:
        return
    if proposta is not None:
        obj = ler_resposta(proposta.text)
        if (not obj or obj.fontes or obj.regime != "A esclarecer"
                or obj.assunto not in ("A esclarecer", "Identificação do ente", "Fontes e limites de aplicação", "Custeio e contribuições")):
            return
    args = dict(rec.filtros(), tipo_consulta="draa", fonte_draa="automatica", atualizar=False)
    msg = pedido(API, args, "DRAA anual do ente e grupo autorizados")
    msg.response_metadata["custeio_40"] = "retomada" if proposta is None else "recuperação sem leitura"
    return msg


def _quadro(texto, grupo):
    """Aceita uma linha por campo e plano, nunca o primeiro percentual encontrado."""
    nomes = {"Ente Federativo - Total": "Alíquota patronal total",
             "Ente Federativo": "Componente — Ente Federativo",
             "Taxa de Administração": "Componente — Taxa de Administração"}
    blocos = re.split(r"(?m)^Plano ([^\n]+)$", texto)
    if grupo=="Todas" and len(blocos)==3 and blocos[1]=="Previdenciário e Financeiro":
        blocos=[blocos[0],"Previdenciário",blocos[2],"Financeiro",blocos[2]]
    if len(blocos) != 5 or set(blocos[1::2]) != {"Financeiro", "Previdenciário"}:
        return
    planos = {}
    for plano, bloco in zip(blocos[1::2], blocos[2::2]):
        campos = planos[plano] = {}
        if grupo=="Todas":
            bloco = re.sub(r"(?m)^[ \t]*Aposentados e Pensionistas: (\d+(?:[,.]\d+)?%)$",
                           r"Aposentados: \1\nPensionistas: \1", bloco)
        for campo in COMPONENTES[grupo]:
            nome = nomes.get(campo, campo)
            linhas = [s.strip() for s in bloco.splitlines() if s.strip().startswith(nome + ":")]
            sufixo = r" \(Ente Federativo - Total\)" if campo == "Ente Federativo - Total" else ""
            reg = r": (\d+(?:[,.]\d+)?)%" + sufixo
            m = re.fullmatch(re.escape(nome) + reg, linhas[0]) if len(linhas) == 1 else None
            if not m:
                return
            valor = Decimal(m[1].replace(",", "."))
            if not 0 <= valor <= 100:
                return
            campos[campo] = {valor}
        if grupo in ("Ente","Todas"):
            total, parcela, taxa = (next(iter(campos[k])) for k in COMPONENTES["Ente"])
            if total != parcela + taxa:
                return
    return planos


def _ler(rec, msg, chamada):
    a, b = meta(msg), chamada["args"]
    ente = a.get("ente")
    if (msg.status != "success" or msg.name != chamada["name"] or msg.name != a.get("ferramenta")
            or not mesmo(ente, rec.nome, rec.uf) or (rec.cnpj and ente["cnpj"] != rec.cnpj)
            or any(a.get(k) for k in ("retida_28", "opcoes", "aguarda_ente", "sem_evidencia", "so_pista",
                "recorte_parcial", "incidente_38", "corte_do_documento_95", "data_referencia", "chamada_api_combinada"))
            or b.get("somente_segregacao") or b.get("data_referencia")
            or limpo(b.get("ente")) != limpo(rec.nome) or b.get("uf") != rec.uf
            or any(a.get(k) != v or b.get(k) != v for k, v in (("categoria", rec.grupo), ("exercicio", rec.ano)))):
        return
    obj = ler_resposta(msg.text)
    if not obj or obj.regime != "RPPS" or obj.assunto != "Custeio e contribuições":
        return
    texto = obj.resposta
    fontes = [f for f in obj.fontes if f in (a.get("fontes") or [])]
    nome = ente["municipio"] + "/" + rec.uf
    if msg.name == API:
        if (a.get("tipo_consulta") != "draa" or b.get("tipo_consulta") != "draa"
                or a.get("origem_draa") != "API CADPREV" and not cache_valido(a, b, texto)
                or a.get("fonte_draa") != b.get("fonte_draa") or obj.limitacoes):
            return
        fontes = [f for f in fontes if referencia_api(f, "DRAA_PLANO_CUSTEIO", ente["cnpj"], rec.ano)]
        nome += " · CNPJ " + ente["cnpj"]
        tipo, chave = "consultado", "quadro_api"
    elif msg.name == CSV:
        if any(l != "Consulta aos dados declarados. Vigência jurídica não verificada." for l in obj.limitacoes):
            return
        aceitas = {f"CSV CADPREV — {arq} — referência {REFERENCIA:%d/%m/%Y} — {PORTAL}"
                   for arq in ARQUIVOS if arq in (a.get("arquivos_csv") or [])}
        fontes = [f for f in fontes if f in aceitas]
        tipo, chave = "do DRAA", "quadro_csv"
    else:
        return
    linhas = texto.splitlines()
    if (len(fontes) != 1 or len(linhas) < 3 or limpo(linhas[0]) != limpo(nome)
            or linhas[1] != f"Exercício {tipo}: {rec.ano}. Categoria: {rec.grupo}."
            or sum(s.startswith("Exercício ") for s in linhas) != 1):
        return
    datas = re.findall(r"(?m)^Envio selecionado: ([0-9:. -]+) \(Documentos Digitalizados\)\.$", texto)
    if len(datas) != 1:
        return
    planos = _quadro(texto, rec.grupo)
    if not planos:
        return
    try:
        envio = datetime.fromisoformat(datas[0])
        if chave in a:
            quadro = a[chave]
            if (not isinstance(quadro, dict) or datetime.fromisoformat(quadro["envio"]) != envio
                    or set(quadro["planos"]) != set(planos)):
                return
            for p, valores in planos.items():
                for k, numerico in valores.items():
                    itens = quadro["planos"][p][k]
                    if not isinstance(itens, list) or len(itens) != 1 or {Decimal(str(itens[0]))} != numerico:
                        return
    except (ValueError, TypeError, KeyError, ArithmeticError):
        return
    return planos, fontes[0], envio, ente


def extrato(state):
    """Reconstrói somente dados diretamente verificáveis, sem reutilizar prosa rejeitada."""
    rec = escopo(state)
    if not rec:
        return
    atual = _turno(state)
    lidas = [m for m in atual if isinstance(m, ToolMessage)]
    if [m.name for m in lidas] not in ([API], [API, CSV], [CSV]):
        return
    chamadas = [c for m in atual if isinstance(m, AIMessage) for c in m.tool_calls]
    por_id = {c["id"]: c for c in chamadas}
    ids = [m.tool_call_id for m in lidas]
    if len(set(ids)) != len(ids) or len(chamadas) != len(ids) or set(ids) != set(por_id):
        return
    if len(ids) == 1 and (meta(lidas[0]).get("proxima_csv") or meta(lidas[0]).get("fonte_draa") == "comparar"):
        return
    dados = [_ler(rec, m, por_id[m.tool_call_id]) for m in lidas]
    if not all(dados):
        return
    planos, _, envio, ente = dados[0]
    if any(d[0] != planos or d[3] != ente for d in dados[1:]):
        return
    linhas = [f"{ente['municipio']}/{rec.uf} · DRAA {rec.ano} · Contribuição civil declarada"]
    if rec.grupo=="Todas":
        planos = {p:{k:d[k] for k in ("Segurados Ativos","Aposentados","Pensionistas")}
                  for p,d in planos.items()}
    linhas.extend(apresentar_planos(planos, rec.grupo))
    limites = ["Vigência jurídica das alíquotas não verificada."]
    if any(d[2] != envio for d in dados[1:]):
        limites.append("Os horários de envio diferem entre as fontes. A coincidência dos percentuais não confirma a identidade dos envios.")
    for m, d in zip(lidas, dados):
        a = meta(m)
        linhas.append(f"Fonte · {a.get('origem_draa') or 'CSV CADPREV'} · Envio selecionado: {d[2].isoformat(' ')}")
        if a.get("origem_draa") == CACHE:
            linhas.append(a["data_sucesso_draa"])
    obj = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
        resposta="\n".join(linhas), fontes=[d[1] for d in dados], limitacoes=limites)
    return AIMessage(content=obj.model_dump_json(), response_metadata={
        "extrato_131": ids, "custeio_40": "campos conferidos no turno",
        "memoria_turno_26": {"ente": ente, "ano": rec.ano, "tema": "draa"}})


def recuperar(state, candidata):
    """Uma referência recusada nunca valida a prosa do modelo. Refazer a partir das leituras."""
    if candidata.tool_calls or any(candidata.response_metadata.get(k) for k in
            ("bloqueado_95", "retida_28", "contingencia_38", "retomada_validada_95")):
        return
    obj = ler_resposta(candidata.text)
    if (not obj or obj.regime != "A esclarecer" or obj.assunto != "Fontes e limites de aplicação"
            or obj.resposta != "Não consegui comprovar a resposta com as fontes desta consulta."):
        return
    aviso = "Fonte sem identificação conferível no cadastro, nos PDFs ou nos trechos do índice."
    if aviso not in obj.limitacoes:
        return
    res = state.get("resultado_19") or {}
    if res.get("task_id") == (state.get("guarda_28") or {}).get("pedido"):
        if any(res.get(k) for k in ("conflitos", "arbitragem", "human_escalation_required", "revisao")):
            return
        base = (res.get("caso") or {}).get("base") or {}
        if base.get("resposta") != obj.resposta or base.get("limitacoes") != [aviso]:
            return
    elif obj.limitacoes != [aviso]:
        return
    nova = extrato(state)
    if nova and set(obj.fontes) <= set(ler_resposta(nova.text).fontes):
        nova.response_metadata["custeio_40"] = "reconstrução após referência recusada"
        return nova


def diagnostico_local(mensagem):
    """Identifica a citação recusada sem guardar o texto do modelo ou parâmetros de URLs."""
    from hashlib import sha256
    d = mensagem.response_metadata.get("diagnostico_referencia") or {}
    ref = d.get("referencia_rejeitada")
    if not isinstance(ref, str) or not ref.strip():
        return
    propostas = d.get("referencias_propostas") or []
    nome = "rótulo livre"
    if re.fullmatch(r"\[?F\d{1,4}\]?", ref.strip(), re.I):
        nome = ref.strip()
    elif re.search(r"\bDRAA_PLANO_CUSTEIO\b", ref, re.I):
        nome = "DRAA_PLANO_CUSTEIO"
    elif re.search(r"\b(?:API|CSV) CADPREV\b", ref, re.I):
        nome = "CADPREV"
    return {"posicao": propostas.index(ref) + 1 if ref in propostas else None,
            "rotulo": nome, "sha256": sha256(ref.encode("utf-8")).hexdigest()}
