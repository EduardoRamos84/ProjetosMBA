"""Bloco 21. Controles observáveis sobre a proposta e as leituras do atendimento."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import unicodedata
from .bases_cadastrais import conferir_recorte
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from .saida_estruturada import RespostaPrevidenciaria as Resposta

LIMITE = 3
CAD = {"consulta_api_cadprev", "consulta_csv_cadprev"}
WEB = "consultar_fonte_oficial_web"
PERC = r"-?\d+(?:[.,]\d+)?\s*%"
URL = r"https?://[^\s\]<>\"»\\]+"
PENDENTE = r"\bpendente\b|sem confirmacao|nao foi possivel|nao foi confirmad|nao foram confirmad|nao consegui|nao encontrei|falta (?:um|uma|comprovar)|inconclusiv|nao confirmad|nao permitiu confirmar"


def chave(texto):
    return " ".join(unicodedata.normalize("NFKD", str(texto)).encode("ascii","ignore").decode().lower().split())


def unicos(itens):
    saida = {}
    for item in itens:
        if str(item).strip():
            saida.setdefault(chave(item), item)
    return list(saida.values())


def centesimos(valor):
    if valor is None:
        return None
    try:
        d = Decimal(str(valor).strip().rstrip("%").replace(",", ".")) * 100
        if not d.is_finite() or d != d.to_integral_value() or abs(d) > 100000000:
            return None
        return int(d)
    except (InvalidOperation, ValueError):
        return None


def percentual(n):
    return "sem dado" if n is None else f"{Decimal(n)/100:.2f}%".replace(".", ",")


def conferir_patronal(ente: int | None, taxa: int | None, total: int | None) -> str:
    """Confere valores em centésimos de ponto percentual."""
    if ente is None or taxa is None or total is None:
        return 'incompleto'
    if ente < 0 or taxa < 0 or total < 0:
        return 'invalido'
    if ente + taxa == total:
        return 'confere'
    return 'diverge'


def ler_resposta(texto):
    try:
        return Resposta.model_validate_json(texto)
    except ValueError:
        return None


def separar(mensagens):
    i = next(i for i in reversed(range(len(mensagens))) if isinstance(mensagens[i], HumanMessage))
    return mensagens[i], [m for m in mensagens[i+1:] if isinstance(m, ToolMessage) and m.status == "success"]


def extrair_planos(texto):
    """Dois formatos da ferramenta. Não juntar envios, fontes, períodos ou planos."""
    linhas = {}
    plano = None
    for original in texto.splitlines():
        l = chave(original)
        # A normalização remove o separador tipográfico usado nos quadros.
        if re.match(r"^(?:envio |exercicio |base de |fonte |[a-z ]+/[a-z]{2}\b)", l):
            plano = None
        isolado = re.fullmatch(r"plano (financeiro|previdenciario)", l)
        if isolado:
            plano = isolado[1]
            continue
        marcado = re.search(r"\bplano (financeiro|previdenciario)\b", l)
        destino = marcado[1] if marcado else plano
        if not destino:
            continue
        if re.match(r"^(aliquota patronal total|ente federativo - total)\b", l):
            campo = "total"
        elif re.match(r"^componente\s*(?:[-–:]\s*)?ente federativo\b", l):
            campo = "ente"
        elif re.match(r"^componente\s*(?:[-–:]\s*)?taxa de administracao\b", l):
            campo = "taxa"
        elif re.match(r"^taxa de administracao\s+plano", l):
            campo = "taxa"
        elif l.startswith("componente"):
            campo = "outra_parcela"
        else:
            continue
        numeros = re.findall(PERC, l)
        valor = centesimos(numeros[0]) if len(numeros) == 1 else None
        linhas.setdefault(destino, {}).setdefault(campo, []).append(valor)
    return linhas


def conferir_leituras(leituras):
    contas = []
    for m in leituras:
        if m.name not in CAD:
            continue
        obj = ler_resposta(m.text)
        if not obj:
            continue
        dados = m.artifact if isinstance(m.artifact, dict) else {}
        local = dados.get("ente") if isinstance(dados.get("ente"), dict) else {}
        texto = obj.resposta
        ano = re.search(r"(?:exercicio (?:consultado|do draa):|draa(?: civil)?)\s*(\d{4})", chave(texto))
        fonte = next((f for f in obj.fontes if "CADPREV" in f.upper() and "CUSTEIO" in f.upper()), None)
        fonte = fonte or next((f for f in obj.fontes if "CADPREV" in f.upper()), None)
        for plano, linha in extrair_planos(texto).items():
            if not ("total" in linha or "ente" in linha):
                continue
            def unico(k):
                v = linha.get(k, [])
                return v[0] if len(v) == 1 else None
            e, t, s = unico("ente"), unico("taxa"), unico("total")
            # A própria declaração identifica as parcelas como componentes da linha.
            r = conferir_patronal(e, t, s)
            envios = re.findall(r"(?mi)^Envio selecionado: (.+)$", texto)
            bases = re.findall(r"(?mi)^\s*Plano " + plano.replace("ario", "[áa]rio") + r": (.+)$", texto)
            escopo = dados.get("escopo_v18") or {}
            ano_pedido = escopo.get("ano") or dados.get("exercicio")
            cnpj = re.sub(r"\D", "", str(local.get("cnpj") or ""))
            ids = {re.sub(r"\D", "", k) for k in re.findall(r"(?i)(?:CNPJ |nr_cnpj_entidade=)([.\d/-]+)", texto + " " + (fonte or ""))}
            if len(envios)>1 or len(bases)>1 or (ids and ids != {cnpj}) or (ano_pedido and ano and str(ano_pedido)!=ano[1]):
                r = "incompleto"
            if ("outra_parcela" in linha or not (ano and fonte and local.get("cnpj"))
                    or not re.search(r"componente", texto, re.I)):
                r = "incompleto"
            datas = re.findall(r"(?mi)^Data da consulta: (\d{2}/\d{2}/\d{4})", texto)
            contas.append(dict(consulta=datas[0] if datas else None, cnpj=local.get("cnpj"), exercicio=ano[1] if ano else None,
                plano=plano, envio=envios[0] if len(envios)==1 else None, base=bases[0] if len(bases)==1 else "componentes da mesma linha", parcela=e, taxa=t, total=s, resultado=r, origem=fonte,
                leitura=m.tool_call_id))
    return contas


def suporte(mensagens, fontes):
    """Lê somente retornos de ferramentas. Para retomadas, exige uma referência coincidente."""
    pergunta, agora = separar(mensagens)
    textos, usados = [], []
    correntes = {m.tool_call_id for m in agora}
    anteriores = 0
    for m in reversed(mensagens):
        if isinstance(m, HumanMessage):
            anteriores += 1
            if anteriores > 5:
                break
        if not isinstance(m, ToolMessage) or m.status != "success":
            continue
        dados = m.artifact if isinstance(m.artifact, (dict, list)) else {}
        if isinstance(dados, dict):
            # Um endereço listado apenas como candidato não comprova a abertura do documento.
            dados = {k:v for k,v in dados.items() if k not in {"candidatos", "eventos_web", "consultas", "pendencias"}}
        apoio = json.dumps(dados, ensure_ascii=False, default=str)
        parte = m.text + "\n" + apoio
        estruturada = ler_resposta(m.text)
        if estruturada:
            parte = "\n".join([estruturada.resposta, *estruturada.fontes, apoio])
        if m.tool_call_id not in correntes:
            from .recorte import permite_anterior
            if not permite_anterior(m,agora,pergunta):continue
            # Uma nova consulta do mesmo tipo substitui leituras anteriores de uma URL nacional.
            if m.name in {"identificar_municipio",WEB} and any(t.name==m.name for t in agora):
                if isinstance(dados,dict) and (m.name=="identificar_municipio" or dados.get("titular_municipal")):continue
            if not any(len(f)>12 and f in parte for f in fontes):
                continue
        textos.append(parte)
        usados.append(m.tool_call_id)
        if not agora and len(usados) >= 6:
            break
    return "\n".join(textos), usados


def urls(texto):
    return {s.rstrip(".,;)") for s in re.findall(URL, texto)}


def limites_coerentes(itens, texto, comprovado):
    resultado = []
    for frase in unicos(itens):
        n = chave(frase)
        # Uma lacuna normativa não invalida uma leitura cadastral já comprovada.
        declaracao = "draa" in n or ("cadprev" in n and "percentuais declarados" in n and "plano" in n)
        if comprovado and (declaracao or "percentual declarado" in n) and re.search(
                r"nao confirmam .*percentual declarado|percentuais declarados.*nao estao .*comprovados",n):
            resultado.append("O DRAA confirma os valores declarados. A aplicação legal por plano permanece pendente de conferência.")
            continue
        if comprovado and declaracao and re.search(
                r"(?:nao confirmam|nao informam|falta prova cadastral|sem prova cadastral|nao comprovam)", n):
            if re.search(r"vigencia|normativ|legal|aliquota patronal suplementar|aplicacao", n):
                resultado.append("O DRAA confirma os valores declarados. A aplicação legal por plano permanece pendente de conferência.")
            if "suplementar" in n:
                resultado.append("A contribuição suplementar requer comprovação própria.")
            continue
        resultado.append(frase)
    return unicos(resultado)


def ordenar_historico(texto):
    """Ordenação estável de cada sequência de atos datados. Cabeçalhos e períodos separam as séries."""
    if "Períodos cadastrados:" not in texto:
        return texto
    saida, serie = [], []
    def fechar():
        saida.extend(linha for _, linha in sorted(serie, key=lambda par: par[0]))
        serie.clear()
    for linha in texto.splitlines(keepends=True):
        m = re.match(r"^\s*• .+? \((\d{2}/\d{2}/\d{4})\) ", linha)
        if m:
            try:
                dia = datetime.strptime(m[1], "%d/%m/%Y")
            except ValueError:
                pass
            else:
                serie.append((dia, linha.rstrip("\r\n")))
                continue
        fechar()
        saida.append(linha.rstrip("\r\n"))
    fechar()
    return "\n".join(saida)


def padronizar(resposta):
    """Retira só repetições do mesmo trecho e dispositivo no mesmo grupo."""
    saida, vistos, linhas = [], set(), resposta.splitlines()
    i = 0
    while i < len(linhas):
        l = linhas[i]
        if not l.strip():
            vistos.clear()
        if l.startswith("Dispositivo relacionado") and i+1<len(linhas):
            # As formas com e sem o prefixo PDF podem identificar o mesmo ato.
            cab = re.sub(r"PDF \[[^\]]+\]\s*", "", l)
            par = (chave(cab), chave(linhas[i+1]))
            if par in vistos:
                i += 2
                continue
            vistos.add(par)
        saida.append(l)
        i += 1
    return "\n".join(saida)


def comprovar_declaracao(texto, mensagens, fontes):
    # Para perguntas que retomam rubricas, cotejar cada tripla com o mesmo ente e ano.
    cab = re.search(r"^(.+?)\s+·\s+DRAA (?:civil )?(\d{4})", texto)
    if not cab or "Percentual declarado" not in texto:
        return False
    grupos = {}
    envios = set()
    for m in mensagens:
        if not isinstance(m, ToolMessage) or m.name not in CAD or m.status!="success":
            continue
        r = ler_resposta(m.text)
        if not r or not r.resposta.startswith(cab[1] + " · DRAA civil " + cab[2]):
            continue
        def identidade(f):
            return re.sub(r"(\.csv)\s+(?:· recorte|— referência)\s+(?=\d{2}/\d{2}/\d{4} — )",r"\1 ",f,flags=re.I)
        if not any("CADPREV" in f.upper() and "CUSTEIO" in f.upper() and identidade(f) in {identidade(v) for v in fontes} for f in r.fontes):
            continue
        # A API pode separar a data da hora por espaço ou T no mesmo envio.
        for envio in re.findall(r"(?mi)^Envio selecionado: (.+)$", r.resposta):
            envios.add(re.sub(r"^(\d{4}-\d\d-\d\d) (?=\d\d:\d\d:\d\d)", r"\1T", envio.strip()))
        if len(envios)>1:
            return False
        for l in r.resposta.splitlines():
            p = l.split(" · ")
            if len(p)==3 and p[1].startswith("plano ") and re.fullmatch(PERC,p[2]):
                grupos.setdefault((chave(p[0]),chave(p[1])), set()).add(centesimos(p[2]))
    conferidos = []
    for titulo, linha in re.findall(r"(?m)^([^\n]+)\nPercentual declarado · ([^\n]+)", texto):
        for plano, valor in re.findall(r"(plano [^:|]+):\s*("+PERC+")",linha):
            conferidos.append(grupos.get((chave(titulo),chave(plano)))=={centesimos(valor)})
    return bool(conferidos and all(conferidos))


def compactar_ressalvas_95(itens):
    """Reter dados, falhas e datas. Agrupar apenas lacunas do mesmo assunto e do mesmo ente."""
    saida, vistos = [], set()
    for frase in unicos(itens):
        n = chave(frase)
        escopo = re.match(r"^(.+?/[a-z]{2})\b", n)
        tema = None
        if escopo and re.search(r"\b(?:prefeitur[ae]|prefeit[oa])\b",n) and re.search(
                r"sem confirmacao|falta (?:fonte|prova)|nao foi possivel confirmar",n) and not re.search(
                r"\d|http|diverg|lei\b|decreto|cadprev|ibge|dipr|eleicao|mandato|exoner",n):
            tema = "titular atual"
        if not re.search(r"\d|http|[?=]", n):
            if "vigencia" in n and "atualizacao" in n and "api cadprev" in n and ("rpps" in n or "regime" in n):
                tema = "atualizacao e vigencia do rpps"
            elif re.search(r"\bprefeit[oa]\b", n) and escopo and re.search(r"sem confirmacao|falta (?:fonte|prova)", n) and not re.search(r"lei|documento|ato |cadprev|ibge", n):
                tema = "titular atual"
            elif n.startswith("rpc:") and re.search(r"defin|defina", n) and "falta" in n and not re.search(r"lei|artigo|decreto",n):
                tema = "definicao de rpc"
        if tema:
            grupo = (escopo[1] if escopo else "", tema)
            if grupo in vistos:
                continue
            vistos.add(grupo)
        saida.append(frase)
    return saida

def situacao_crp_95(obj, leituras):
    """Conferir a situação expressa na leitura atual, sem deduzir vigência da data de validade."""
    if not re.search(r"\bcrp\b", chave(obj.resposta + " " + obj.assunto)) and "certificado de regularidade" not in chave(obj.assunto):
        return obj
    # O campo VALIDO do extrato é datado. A ressalva de atualidade não contradiz o CSV.
    provas_csv = [m for m in leituras if m.name=="consulta_api_cadprev" and m.status=="success"
                  and isinstance(m.artifact,dict) and m.artifact.get("recurso_csv_95")=="crp"]
    if len(provas_csv)==1:
        m = provas_csv[0]
        r = ler_resposta(m.text)
        if (r and r.resposta==obj.resposta and r.fontes==obj.fontes and conferir_recorte(m,"crp",r)
                and not any(re.search("diverg|conflito", chave(l)) for l in obj.limitacoes)):
            return obj
    texto = obj.resposta
    limites = list(obj.limitacoes)
    padrao = r"(?im)^CRP\s+([\d./-]+)\s*[—–:-]\s*(vigente|vencido)\b"
    situacao = re.search(padrao, texto)
    duvida = any(re.search(r"nao ha confirmacao|nao confirma|nao comprova|sem confirmacao|nao (?:foi|e) possivel|falta (?:confirmar|comprovar)", chave(l))
                 for l in limites)
    if situacao:
        fontes = set(obj.fontes)
        provas = []
        for m in leituras:
            if m.name != "consulta_api_cadprev":
                continue
            origem = ler_resposta(m.text)
            if not origem or not any("RPPS_CRP" in f for f in fontes.intersection(origem.fontes)):
                continue
            dados = origem.resposta
            registrado = re.search(padrao, dados)
            periodo = re.search(r"Validade até:\s*(\d{2}/\d{2}/\d{4})", dados)
            acesso = re.search(r"Data da consulta:\s*(\d{2}/\d{2}/\d{4})", dados)
            if registrado and acesso and periodo and registrado.groups() == situacao.groups():
                try:
                    fim, dia = (datetime.strptime(x[1], "%d/%m/%Y").date() for x in (periodo, acesso))
                except ValueError:
                    continue
                if (situacao[2] == "vigente" and fim < dia) or periodo[1] not in texto:
                    continue
                if origem.limitacoes or re.search(r"Data da consulta:\s*(?!"+re.escape(acesso[1])+r")\d", texto):
                    continue
                provas.append(acesso[1])
        if len(set(provas)) == 1:
            # Retirar somente ressalvas que negam a leitura confirmada do mesmo dia.
            def incompativel(l):
                n = chave(l)
                return (n.startswith("nao ha confirmacao") and ("crp" in n or "consulta ao cadprev" in n)
                        and provas[0] in n and "validade" in n and "situacao" in n
                        and not re.search(r"judicial|suspens|revog|diverg|outr[oa] (?:fonte|certificado)|cancelamento", n))
            limites = [l for l in limites if not incompativel(l)]
            divergencia = any(re.search(r"nao ha confirmacao|sem confirmacao|divergen|suspens|nao (?:confirma|comprova)|cancelamento", chave(l))
                              for l in limites)
            if divergencia:
                texto = re.sub(padrao, lambda m: f"CRP {m[1]} — situação pendente de confirmação", texto)
            else:
                texto = re.sub(padrao, lambda m: f"CRP {m[1]} — situação indicada no CADPREV em {provas[0]} · {m[2]}", texto)
        else:
            texto = re.sub(padrao, lambda m: f"CRP {m[1]} — situação pendente de confirmação", texto)
            if not duvida:
                limites.append("Situação do CRP pendente de confirmação em leitura atual do CADPREV.")
    elif duvida and re.search(r"\b(?:vigente|valido|vencido)\b", chave(texto)):
        texto = "A situação do CRP permanece pendente de confirmação."
    texto = re.sub(r"(?m)^Data de atualização (.+?): (.+?) \(última referência registrada no projeto para o CRP\)\.$",
                   r"Atualização \1 não informada nesta consulta. Referência histórica do projeto · \2.", texto)
    return obj.model_copy(update={"resposta": texto, "limitacoes": limites})

def pedido_crp_95(pergunta):
    """Distingue certificado de um ente e pergunta conceitual sobre o CRP."""
    p = chave(pergunta).strip(" .?!")
    return bool(re.search(r"\b(?:crp|certificado de regularidade previdenciaria)\b",p)
        and re.search(r"\b(?:situacao|atual|atualmente|valido|vigente|validade|vencimento|regular|venceu|emissao)\b",p)
        and not re.search(r"\b(?:conceito|significa|o que e|para que serve|prazo geral|como emitir|requisitos para|todos os|validade de um)\b",p))

def conferir_crp_95(pergunta, obj, leituras):
    """A situação só pode ser atribuída a uma consulta identificada neste turno."""
    import re
    if not pedido_crp_95(pergunta):
        return obj
    # Para o extrato, conservar o teor cadastral sem atribuir situação atual.
    candidatos = [m for m in leituras if m.name=="consulta_api_cadprev" and m.status=="success"
                  and isinstance(m.artifact,dict) and m.artifact.get("recurso_csv_95")=="crp"]
    if len(candidatos)==1 and not re.search(r"\b(?:compar\w+|draa|legislacao|lei|fundamento|aliquota|dois|ambos)\b",chave(pergunta)):
        m = candidatos[0]
        r = ler_resposta(m.text)
        local = m.artifact.get("ente") or {}
        rotulo = chave(local.get("municipio","")+"/"+local.get("uf",""))
        explicitos = re.findall(r"\b([\w '’-]+?/[a-z]{2})\b",chave(pergunta))
        if (r and conferir_recorte(m,"crp",r) and r.resposta==obj.resposta and r.fontes==obj.fontes
                and all(t.endswith(rotulo) for t in explicitos)
                and not any(re.search("diverg|conflito",chave(l)) for l in obj.limitacoes)):
            return r
    provas = []
    for m in leituras:
        if m.name != "consulta_api_cadprev" or m.status != "success":
            continue
        r = ler_resposta(m.text)
        if not r or not any("RPPS_CRP" in f for f in r.fontes):
            continue
        local = ((m.artifact or {}).get("ente") or {}) if isinstance(m.artifact,dict) else {}
        if not local.get("municipio") or not local.get("uf"):
            continue
        cnpj = re.sub(r"\D","",str(local.get("cnpj","")))
        cnpjs = re.findall(r"nr_cnpj_entidade=(\d+)", " ".join(r.fontes))
        if cnpjs and (not cnpj or set(cnpjs)!={cnpj}):
            continue
        alvo = re.search(r"\b(?:crp|certificado de regularidade previdenciaria)\s+(?:de|do|da|em|no|na|para)\s+(?:municipio de )?([\w '’-]+?)/([a-z]{2})\b", chave(pergunta))
        if alvo and (not chave(local.get("municipio","")) or
                alvo[1]!=chave(local["municipio"]) or chave(local.get("uf"))!=alvo[2]):
            continue
        cab = re.search(r"(?im)^CRP\s+([\d./-]+)\s*[—–:-]\s*(vigente|vencido)\b",r.resposta)
        datas = [re.search(rotulo+r"\s*(\d{2}/\d{2}/\d{4})",r.resposta)
                 for rotulo in ("Emissão:", "Validade até:", "Data da consulta:")]
        if not cab or not all(datas) or r.limitacoes:
            continue
        try:
            emissao, validade, acesso = (datetime.strptime(d[1],"%d/%m/%Y").date() for d in datas)
        except ValueError:
            continue
        if emissao > min(acesso, validade) or (cab[2].lower()=="vigente" and validade<acesso):
            continue
        if cab[2].lower()=="vencido" and validade>acesso:
            continue
        provas.append(r)
    if len(provas)==1 and not any(re.search(r"diverg|suspens|revog|cancelamento|conflito",chave(l)) for l in obj.limitacoes):
        registro = provas[0]
        # Preservar a resposta completa do CADPREV em pedidos exclusivamente cadastrais.
        if not re.search(r"\b(?:compar\w+|draa|legislacao|lei|fundamento|aliquota|dois|ambos)\b",chave(pergunta)):
            return situacao_crp_95(registro,leituras)
        return obj
    limite = "Situação do CRP pendente de confirmação em leitura atual do CADPREV."
    anteriores = [l for l in obj.limitacoes if not re.search(r"falta (?:fonte|prova).*crp|situacao do crp pendente",chave(l))]
    if re.search(r"\b(?:compar\w+|draa|legislacao|lei|fundamento|aliquota|dois|ambos)\b",chave(pergunta)):
        return obj.model_copy(update={"limitacoes":unicos(anteriores+[limite])})
    # Não substituir um pedido de desambiguação do cadastro por uma falsa conclusão.
    texto = obj.resposta if "?" in obj.resposta and "UF" in obj.resposta else "Não foi possível confirmar a situação do CRP solicitado."
    return obj.model_copy(update={"assunto":"Certificado de Regularidade Previdenciária",
        "regime":"RPPS", "resposta":texto, "fontes":[], "limitacoes":unicos(anteriores+[limite])})

def conclusoes_opostas_95(texto):
    """Examinar cada início de parecer antes de remover os separadores na normalização."""
    tomadas = {m[1] for linha in re.split(r"[·\n]",texto) if (m:=re.match(r"^(nao|sim)\.",chave(linha)))}
    return tomadas=={"nao","sim"}


def incompletude_95(ressalva):
    """Uma lacuna de prova impede que a confirmação seja automática."""
    p = chave(ressalva)
    return bool(re.search(
        r"nao (?:foi|esta|consta|contem|inclui|traz|abrange|mostra|exibe|permite|permitem|comprova|confirma|cobre|apresenta|e possivel)"
        r"|ausen|falta[m]? (?:a |o |uma? )?(?:prova|evidencia|parte|confirmar|confirmacao|trecho|texto)"
        r"|incomplet|truncad|sem (?:confirmacao|prova|suporte)|ficou de fora|restante.{0,30}pendente", p))


def lacunas_pedido_95(pergunta, obj):
    """Separar declaração e norma. O estado só pode ser aprovado se a solicitação estiver coberta."""
    p, corpo = chave(pergunta), chave(obj.resposta)
    faltam = []
    # Uma ressalva de ausência que ainda conflita com o corpo impede aprovação automática.
    for l in obj.limitacoes:
        ressalva = chave(l)
        artigos = set(re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)\b",ressalva))
        citados = set(re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)\b",corpo))
        mesma_unidade = bool(artigos & citados) or (not artigos and citados and
            re.search(r"\b(?:inciso|caput|dispositivo|paragrafo|recorte|passagem)\b",ressalva))
        aplicacao = bool(re.search(r"(?:falta (?:prova|confirmacao) da |pendente de )(?:vigencia|aplicabilidade|regra de transicao)",ressalva))
        # A data de aplicação e o cálculo não negam por si a presença do artigo.
        escopo_distinto=bool(re.search(r"falta (?:prova|confirmacao) d[ao] (?:vigencia|base efetivamente|proporcionalidade|periodo)",ressalva)
            and not re.search(r"(?:texto|trecho|dispositivo).{0,30}(?:ausente|incompleto|nao confere|nao foi localizado)",ressalva))
        if (re.match(r"^confirmar se (?:o texto d[ao] |a redacao d[ao] )?art(?:igo|\.)?\s*\d+ (?:estava |esta |continua )?vigente\b",ressalva)
            and not re.search(r"\b(?:ausent\w*|incomplet\w*|diverg\w*|nao localiz\w*|sem (?:texto|trecho)|nao foi|falta (?:texto|trecho)|incompativel)\b",ressalva)):
            escopo_distinto=True
        from .evidencias_134 import alcance_distinto
        from .provas_138 import ressalva_do_calculo
        if mesma_unidade and (alcance_distinto(ressalva) or ressalva_do_calculo(ressalva,obj.resposta.lower(),artigos)):escopo_distinto=True
        from .escopo_139 import duvida_de_aplicacao
        if mesma_unidade and not escopo_distinto:
            escopo_distinto=duvida_de_aplicacao(ressalva,obj.resposta,artigos)
        if mesma_unidade and not escopo_distinto and incompletude_95(ressalva):
            from .conciliacao_140 import somente_aplicacao
            escopo_distinto=somente_aplicacao(ressalva,obj.resposta,artigos)
        if mesma_unidade and not escopo_distinto and incompletude_95(ressalva) and not (aplicacao and
                "aplicacao individual pendente" in chave(" ".join(obj.limitacoes))):
            faltam.append("Falta confirmar a correspondência do dispositivo citado com a prova disponível.")
        if "faixa" in corpo and re.search(r"falta[m]? (?:fonte|prova)|sem (?:fonte|prova)",ressalva) and re.search(r"formula|faixa|calculo",ressalva):
            faltam.append("Falta confirmar a correspondência do cálculo com a prova disponível.")
    if conclusoes_opostas_95(obj.resposta):
        faltam.append("Conclusões incompatíveis. Falta confirmar uma resposta única.")
    if "progressiv" in p and "aliquota" in p and "calcul" in p and (
            "faixa" not in corpo or not re.search(r"cada |somam|soma |incid|aplicad[ao] sobre",corpo)):
        faltam.append("Falta confirmar o cálculo por faixas.")
    if pedido_crp_95(pergunta) and (
            not any("RPPS_CRP" in f for f in obj.fontes) or
            "situacao indicada no cadprev em" not in corpo or
            "validade ate" not in corpo or "emissao" not in corpo):
        faltam.append("Situação do CRP pendente de confirmação em leitura atual do CADPREV.")
    if "draa" in p and "taxa de administracao" in p and re.search(r"\b(?:compar\w+|confront\w+|versus)\b", p):
        artigos = re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)", p)
        if "draa" not in corpo or "%" not in corpo or any(
                nome in p and not re.search(r"\bplano "+nome+r"\b", corpo)
                for nome in ("financeiro", "previdenciario")):
            faltam.append("Falta comprovar a declaração dos planos solicitados no DRAA.")
        referencias = chave(" ".join(obj.fontes))
        norma = re.findall(r"(\d[\d.]*/\d{4})", p)
        if (not re.search(r"teto|limite|supera|inferior|igual|exced|%\s*(?:=|<|>)\s*\d", corpo)
                or any(not re.search(r"\bart(?:igo)?\.?\s*"+re.escape(a)+r"\b", corpo) for a in artigos)
                or any(n.replace(".", "") not in referencias.replace(".", "") for n in norma)
                or ("pagina" in p and not re.search(r"\b(?:pagina|p\.)\s*\d", corpo))
                or ("expressao" in p and not re.search(r"\bate\s*\d|no maximo|expressao",corpo))):
            faltam.append("Falta concluir a comparação com o dispositivo solicitado e indicar a referência documental.")
    return faltam


def avaliar(proposta, mensagens):
    pergunta, leituras = separar(mensagens)
    obj = ler_resposta(proposta.text)
    if obj is None:
        return dict(erros=["formato"], contas=[], pendencias=["Formato inválido."], comprovado=False)
    texto = obj.resposta
    n = chave(texto)
    base, ids = suporte(mensagens, obj.fontes)
    falhas, faltas = [], []
    # Uma chave de passagem do especialista não é uma citação pública.
    # A ausência de vínculo mantém o veto antes da entrega.
    from .criterios_136 import _ALVO
    if any(_ALVO.search(s) for s in (texto,*obj.limitacoes)):
        falhas.append("citacao_sem_apoio")
    contas = conferir_leituras(leituras)
    valores = extrair_planos(texto)
    if not contas and re.search(r"patronal", chave(pergunta.text)) and re.search(PERC, texto):
        # Retomar apenas o quadro citado, do mesmo ente e período. Nunca juntar dados de dois turnos.
        for m in reversed(mensagens):
            if not isinstance(m, ToolMessage) or m.tool_call_id not in ids:
                continue
            candidatas = conferir_leituras([m])
            if candidatas and all(c["origem"] in obj.fontes for c in candidatas):
                contas = candidatas
                break
    multiplas = len({c["leitura"] for c in contas})>1
    if multiplas:
        faltas.append("Há mais de um quadro. As composições foram conferidas separadamente.")
    for c in contas:
        if c["resultado"] in ("diverge","invalido"):
            falhas.append("conflito_declaracao")
        elif c["resultado"] == "incompleto":
            faltas.append("Composição não verificável para o plano " + c["plano"] + ".")
        elif not multiplas:
            declarados = valores.get(c["plano"], {})
            for campo in ("total","ente","taxa"):
                if campo in declarados and declarados[campo] != [c["parcela" if campo=="ente" else campo]]:
                    falhas.append("valor_patronal")
            for plano, valor in re.findall(r"(?m)^plano (financeiro|previdenciario)\s*[:\-]?\s*("+PERC+")",
                                            "\n".join(chave(l) for l in texto.splitlines())):
                # Na comparação de taxa, o valor isolado por plano é a parcela, não a patronal total.
                assunto_taxa = ("taxa de administracao" in chave(pergunta.text)
                                and not re.search(r"patronal|total do ente", chave(pergunta.text)))
                medida = "taxa" if assunto_taxa else "total"
                if plano == c["plano"] and centesimos(valor) != c[medida]:
                    falhas.append("valor_patronal")
    comprovado = comprovar_declaracao(texto, mensagens, obj.fontes)
    if ordenar_historico(texto)!=texto:
        falhas.append("cronologia")
    if limites_coerentes(obj.limitacoes, texto, comprovado) != obj.limitacoes or padronizar(texto)!=texto:
        falhas.append("redundancia_ou_ressalva")
    apoio = chave(base.replace("\\n"," "))
    for trecho in re.findall(r"[«“]([^»”]{24,})[»”]", texto):
        if chave(trecho) not in apoio and not re.search(r"\[…\]|\.\.\.", trecho):
            falhas.append("citacao_sem_apoio")
    for fonte in obj.fontes:
        ref = re.sub(r"^PDF \[[^\]]+\]\s*", "", fonte)
        if re.fullmatch(r".+, art\. [^,]+, p\. \d+",ref) and chave(ref) not in apoio:
            falhas.append("citacao_sem_apoio")
    if urls(" ".join([texto,*obj.fontes])) - urls(base):
        falhas.append("fonte_nao_lida")
    if not obj.fontes and not re.search(PENDENTE,n) and re.search(r"\d+([.,]\d+)?\s*%|\bart\.\s*\d|lei n[°º]?\s*\d", n):
        falhas.append("falta_fonte")
    fontes_normativas = []
    for m in mensagens:
        if isinstance(m, ToolMessage) and m.name in {"consulta_texto","consulta_vetorial",WEB} and m.tool_call_id in ids:
            if isinstance(m.artifact, dict) and m.artifact.get("sem_evidencia"):
                continue
            trecho = m.text + " " + json.dumps(m.artifact,ensure_ascii=False,default=str)
            if any(f in trecho or re.sub(r"^PDF \[[^\]]+\]\s*", "", f) in trecho or (urls(f) & urls(trecho)) for f in obj.fontes if f.strip()):
                fontes_normativas.append(chave(trecho))
    normas = " ".join(fontes_normativas)
    tetos = re.findall(r"\bate\s+("+PERC+")", normas)
    teto = re.search(r"\bate\s+("+PERC+")", normas)
    if len({centesimos(t) for t in tetos}) > 1:
        teto = None
    if re.search(r"\b(?:a lei|a norma|o artigo) (?:obriga|exige|impoe|determina|fixa)\b",n) and not normas:
        falhas.append("falta_fonte")
    if teto and any(k in chave(pergunta.text+" "+texto) for k in ("teto", "taxa de administracao", "percentual", "cobranca")):
        if n.startswith(("sim.", "sim,")) and re.search(r"obriga|exatamente|cobranca exata", chave(pergunta.text)):
            falhas.append("teto_como_obrigacao")
    if tetos and re.search(r"taxa de administracao|teto|percentual",chave(pergunta.text+" "+texto)):
        for linha in re.split(r"(?<=[.!?])\s+|\n",texto):
            x=chave(linha)
            if re.search(r"obriga(?:torio|toria)?\b|deve(?:m)? cobrar|fixa exatamente|exige (?:a )?cobranca|imp[oõ]e a cobranca",x):
                if not re.search(r"\bnao\b|sem obrigacao|ate\s*\d|limite maximo",x):
                    falhas.append("teto_como_obrigacao" if teto else "citacao_sem_apoio")
    if re.search(r"\b(?:vigente|em vigor)\s+(?:hoje|atualmente)|\bvigencia (?:legal )?confirmada\b",n) and not re.search(
            r"nao (?:esta )?(?:vigente|em vigor)|sem vigencia confirmada",n):
        if not normas or not re.search(r"vigencia|vigente|em vigor|entra em vigor", normas):
            falhas.append("vigencia_sem_prova")
    faltas.extend(lacunas_pedido_95(pergunta.text, obj))
    for alvo in pergunta.additional_kwargs.get("regime_atual_95",[]):
        rotulo = alvo["municipio"]+"/"+alvo["uf"]
        if not any(m.name=="consulta_api_cadprev" and m.status=="success" and isinstance(m.artifact,dict)
                   and m.artifact.get("consulta_curta")=="regime"
                   and ("RPPS_REGIME_PREVIDENCIARIO" in m.text or conferir_recorte(m,"regime",ler_resposta(m.text)) or
                        (m.artifact.get("fonte_regime_csv") and "CSV oficial · Regime Previdenciário Atual dos Entes Federativos — "+m.artifact["fonte_regime_csv"] in m.text))
                   and all(chave((m.artifact.get("ente") or {}).get(k,""))==chave(v) for k,v in alvo.items())
                   and (r:=ler_resposta(m.text)) and r.regime in {"RGPS","RPPS"}
                   and chave(rotulo+" · "+r.regime) in chave(obj.resposta) for m in leituras):
            faltas.append("Falta confirmar o regime atual de "+rotulo+".")
    for alvo in pergunta.additional_kwargs.get("historico_95",[]):
        rotulo = alvo["municipio"]+"/"+alvo["uf"]
        if chave(rotulo) not in chave(obj.resposta) or not any(
               m.name=="consulta_api_cadprev" and m.status=="success" and isinstance(m.artifact,dict)
               and ("RPPS_REGIME_PREVIDENCIARIO" in m.text or conferir_recorte(m,"historico",ler_resposta(m.text))) and "Períodos cadastrados:" in m.text and
               all(chave((m.artifact.get("ente") or {}).get(k,""))==chave(v) for k,v in alvo.items())
               for m in leituras):
            faltas.append("Falta confirmar o histórico de "+rotulo+".")
    if pedido_crp_95(pergunta.text) and not any(
            m.name == "consulta_api_cadprev" and m.status=="success" and ("RPPS_CRP" in m.text or conferir_recorte(m,"crp",ler_resposta(m.text))) for m in leituras):
        faltas.append("Falta a leitura do CRP para o ente do turno.")
    if any(re.search(r"\bfalta (?:uma )?(?:fonte|evidencia)\b|a pesquisa nao confirmou|nenhuma leitura confirmou|pendente de confirmacao",chave(l)) for l in obj.limitacoes):
        faltas.append("Há itens sem confirmação nas leituras do turno.")
    if any(re.search(r"nao ha confirmacao|sem confirmacao|falta (?:concluir|comprovacao|confirmar|confirmacao individual)|nao (?:foi possivel|confirmou|comprovou)|indisponivel|nao (?:permite|permitiu) confirmar", chave(l))
           for l in obj.limitacoes):
        faltas.append("Há itens sem confirmação nas leituras do turno.")
    if re.search(PENDENTE,n):
        faltas.append("Há ponto sem confirmação documental.")
    if any(re.search(r"falta (?:um |uma )?(?:ato|prova|documento)|\bpendentes?\b|nao (?:foi possivel|consta entre)|original.*nao foi conferido|vigencia.*exigem? conferencia",chave(l)) for l in obj.limitacoes):
        faltas.append("Conferir as limitações registradas nas fontes.")
    return dict(erros=unicos(falhas),contas=contas,pendencias=unicos(faltas),
                comprovado=comprovado,leituras=ids,teto=teto[1] if teto else None)


def corrigir(obj, controle, mensagens):
    """Reparos objetivos por equipe. Uma declaração divergente nunca é recalculada como se fosse correta."""
    erros = controle["erros"]
    texto = ordenar_historico(padronizar(obj.resposta))
    limites = limites_coerentes(obj.limitacoes, texto, controle.get("comprovado"))
    if "valor_patronal" in erros and "taxa de administracao" not in chave(separar(mensagens)[0].text):
        ids = {c["leitura"] for c in controle["contas"] if c["resultado"]=="confere"}
        if len(ids)==1:
            original=next((ler_resposta(m.text) for m in reversed(mensagens) if isinstance(m, ToolMessage) and m.tool_call_id in ids),None)
            if original:
                return original
    if "teto_como_obrigacao" in erros:
        # Não introduzir um novo número nem apagar o documento indicado no restante da resposta.
        frases = re.split(r"(?<=[.!?])(?=\s)|\n",texto)
        manter = [f for f in frases if not re.search(
            r"obriga|devem? cobrar|fixa exatamente|exige (?:a )?cobranca|impoe a cobranca",chave(f))]
        texto = "O trecho consultado estabelece um teto de até " + controle["teto"] + ". A declaração por plano não comprova uma cobrança exata obrigatória."
        texto += "\n" + "\n".join(l.strip() for l in manter if l.strip() and not chave(l).startswith(("sim.", "sim,")))
    if "vigencia_sem_prova" in erros:
        texto = "A vigência atual não foi confirmada pelas leituras disponíveis."
        limites.append("A declaração administrativa, isoladamente, não comprova a vigência de uma norma.")
    fontes = unicos(obj.fontes)
    if padronizar(obj.resposta)!=obj.resposta:
        formas = {re.sub(r"^PDF \[[^\]]+\]\s*", "", f) for f in fontes if f.startswith("PDF [")}
        fontes = [f for f in fontes if f not in formas]
    return obj.model_copy(update=dict(resposta=texto.strip(),limitacoes=unicos(limites),fontes=fontes))


def evento(origem, destino, tipo, **dados):
    return dict(sender_id=origem,recipient_id=destino,message_type=tipo,
                timestamp=datetime.now(timezone.utc).isoformat(),data_payload=dados)


def integridade(eventos):
    campos={"sender_id","recipient_id","message_type","timestamp","data_payload"}
    return bool(eventos and all(campos<=set(e) and all(e.get(k) for k in campos) for e in eventos)
                and eventos[0]["message_type"]=="pergunta"
                and any(e["message_type"]=="proposta" for e in eventos)
                and any(e["message_type"]=="verificacao" for e in eventos)
                and eventos[-1]["message_type"]=="entrega")


def resumo(arquivo):
    with sqlite3.connect(Path(arquivo).resolve().as_uri()+"?mode=ro",uri=True) as db:
        if not db.execute("select 1 from sqlite_master where name='auditoria_21'").fetchone():
            return []
        registros = []
        for bruto, digest in db.execute("SELECT conteudo, digest FROM auditoria_21 ORDER BY rowid"):
            if sha256(bruto.encode()).hexdigest()!=digest:
                raise ValueError("A auditoria contém registro alterado.")
            registros.append(json.loads(bruto))
        return registros


def pausar(db, thread, turno, segundos):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS pausas_21 (thread TEXT, turno INTEGER, segundos REAL)")
        db.execute("INSERT INTO pausas_21 VALUES (?,?,?)",(thread,turno,segundos))


def registrar(db, thread, turno, registro, duracao, ocultar):
    """Só acrescenta registros de entregas concluídas, nunca regrava o histórico."""
    if not registro or registro.get("status") is None:
        return
    pausa = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='pausas_21'").fetchone()
    if pausa:
        duracao += db.execute("SELECT COALESCE(SUM(segundos),0) FROM pausas_21 WHERE thread=? AND turno=?", (thread,turno)).fetchone()[0]
    info = ocultar({**registro, "thread":thread, "turno":turno, "latencia_s":round(duracao,3)})
    info["trilha_completa"]=integridade(info["eventos"])
    bruto=json.dumps(info,ensure_ascii=False,sort_keys=True)
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS auditoria_21 (id TEXT PRIMARY KEY, conteudo TEXT NOT NULL, digest TEXT NOT NULL)")
        for acao in ("UPDATE","DELETE"):
            db.execute(f"CREATE TRIGGER IF NOT EXISTS proibir_{acao}_21 BEFORE {acao} ON auditoria_21 "
                       "BEGIN SELECT RAISE(ABORT,'Histórico de auditoria protegido'); END")
        if info.get("governanca_28"):
            ultimo=db.execute("SELECT digest FROM auditoria_21 ORDER BY rowid DESC LIMIT 1").fetchone()
            info["anterior_95"]=ultimo[0] if ultimo else ""
            bruto=json.dumps(info,ensure_ascii=False,sort_keys=True)
        db.execute("INSERT INTO auditoria_21 VALUES (?,?,?)",(info["id"],bruto,sha256(bruto.encode()).hexdigest()))


def indicadores(registros):
    def taxa(pares):
        return f"{sum(pares)}/{len(pares)}" if pares else "não aplicável"
    if not registros:
        return {}
    contas=[c["resultado"]=="confere" for r in registros for c in r["contas"] if c["resultado"]!="incompleto"]
    return {"Turnos":len(registros),
            "Aprovação sem pendências nos controles":taxa([r["status"]=="aprovada" for r in registros]),
            "Composições conferidas sem divergência":taxa(contas),
            "Composições incompletas":sum(c["resultado"]=="incompleto" for r in registros for c in r["contas"]),
            "Completas na data-base":sum(r["status"]=="datada" for r in registros),
            "Entregas parciais":sum(r["status"]=="parcial" for r in registros),
            "Conclusões retidas":sum(r["status"]=="retida" for r in registros),
            "Intervenções humanas no cálculo":sum("revisao_humana" in r for r in registros),
            "Trilhas completas":taxa([r["trilha_completa"] for r in registros]),
            "Turnos com alteração do texto ou das ressalvas":sum(r["alterada"] for r in registros),
            "Revisões pelas equipes":sum(r["revisoes"] for r in registros),
            "Latência média em segundos":round(sum(r["latencia_s"] for r in registros)/len(registros),3)}


MOTIVOS = {
    "cronologia": "Os atos de um período cadastrado estavam fora da ordem de data.",
    "conflito_declaracao": "As parcelas da própria declaração divergem do total ou são inválidas.",
    "valor_patronal": "A resposta não reproduz os valores do plano consultado.",
    "teto_como_obrigacao": "O texto converte um limite em cobrança obrigatória.",
    "redundancia_ou_ressalva": "Há repetição ou ressalva incompatível com a declaração.",
    "fonte_nao_lida": "O endereço citado não aparece nas leituras permitidas.",
    "citacao_sem_apoio": "Não consegui localizar o trecho ou dispositivo citado na leitura.",
    "falta_fonte": "Falta uma referência que sustente a afirmação.",
    "vigencia_sem_prova": "Falta sustentação documental para a vigência atual.",
    "formato": "A proposta não segue o formato de resposta do agente."
}


def descrever_conta(c):
    plano = {"previdenciario": "Previdenciário", "financeiro": "Financeiro"}[c["plano"]]
    itens = " + ".join(percentual(c[k]) for k in ("parcela", "taxa"))
    if c["resultado"] in ("confere", "diverge"):
        itens += " = " + percentual(c["parcela"] + c["taxa"])
    elif c["resultado"] == "incompleto":
        itens = "composição não verificável"
    consulta = (" · consulta " + c["consulta"]) if c.get("consulta") else ""
    return f"{plano} · {itens} · total declarado {percentual(c['total'])} · {c['resultado']}{consulta}"
