"""Interpretação e conferência do Bloco 26. Sem chamadas de rede ou estado compartilhado."""
import re
from datetime import date
from . import supervisao as sup
from . import autoridades
from .saida_estruturada import RespostaPrevidenciaria as Resposta

API, CSV = "consulta_api_cadprev", "consulta_csv_cadprev"
# O espaço após o marcador distingue uma lista de um sinal ou número no texto.
MARCADOR = re.compile(r"^(?:[-*+•–—‣▪]|\d{1,2}[.)])[ \t]+(?=[^\W\d_])")
ANO = r"((?:19|20)\d{2})"
LOCAL = r"([a-z][a-z' -]*?)/([a-z]{2})"
CORRECAO = re.compile(
    r"(?:(?:corrigindo|correcao|retificando|na verdade|quis dizer|corrija|altere)"
    r"[, :]*|(?:e |era |quero |para |em ))"
    r"(?:(?:eu )?(?:quero saber|quero|era|seria|e|quis dizer|considere|o correto e) )?"
    r"(?:(?:de|do|em|no|para|para o|o) )?(?:(?:ano|exercicio)(?: de)? )?" + ANO)
TEMAS = {"patronal": "Ente", "ativos": "Ativos", "taxa": "Ente"}
TITULOS = {"patronal": "Contribuição patronal", "ativos": "Contribuição dos segurados ativos",
           "taxa": "Taxa de administração"}
PREFEITO = re.compile(r"(?:(?:qual|quem) (?:e )?)?(?:o |a )?(?:nome d[oa] )?"
                      r"(?:atual )?prefeit[oa](?: atual)? (?:de|do|da|em) "
                      r"(?:municipio de )?" + LOCAL + r"(?: hoje| atualmente)?")
PATRONAL = re.compile(r"(?:(?:qual (?:e |foi )?|informe |mostre )?(?:a )?)"
                       r"(?:contribuicao|aliquota) patronal(?: normal)?(?: declarada(?: no draa)?)?"
                       r" (?:de|do|da|em|para) (?:municipio de )?" + LOCAL +
                       r" (?:em|de|no exercicio de|no ano de) " + ANO)
def interpretar(texto):
    return MARCADOR.sub("", texto.strip(), count=1)

def numeros(s):
    return re.sub(r"\D", "", str(s or ""))

def mesmo_ente(esperado, local):
    if not isinstance(local, dict):
        return False
    return (all(esperado.get(k) and sup.chave(esperado[k]) == sup.chave(local.get(k, ""))
                for k in ("municipio", "uf"))
            and all(not esperado.get(k) or numeros(esperado[k]) == numeros(local.get(k))
                    for k in ("cnpj", "codigo_ibge")))

def recorte_anterior(bloco):
    """Só o turno imediatamente anterior e concluído pode ser antecedente."""
    if not bloco or not isinstance(bloco[-1], sup.AIMessage) or bloco[-1].tool_calls:
        return None
    meta = bloco[-1].response_metadata
    if meta.get("bloqueado_95"):
        return None
    alvo = meta.get("recorte_95") or meta.get("draa_42")
    if not isinstance(alvo,dict) or not all(alvo.get(k) for k in ("municipio", "uf", "exercicio", "categoria", "cnpj")):
        return None
    dados = [m.artifact for m in bloco if isinstance(m, sup.ToolMessage) and m.name in sup.CAD
             and m.status == "success" and isinstance(m.artifact, dict)]
    if not dados and not meta.get("retomada_validada_95"):
        return None
    if any(isinstance(m,sup.ToolMessage) and m.name in sup.CAD and m.status!="success" for m in bloco):
        return None
    if any(not mesmo_ente(alvo, d.get("ente")) or d.get("exercicio") != alvo["exercicio"]
           or d.get("categoria") != alvo["categoria"] for d in dados):
        return None
    tema = alvo.get("rubrica") or {"Ente":"patronal", "Ativos":"ativos"}.get(alvo["categoria"])
    if tema not in TEMAS or TEMAS[tema] != alvo["categoria"]:
        return None
    # Lista explícita para jamais levar dados ou valores de um quadro para outro.
    campos = ("municipio","uf","exercicio","categoria","cnpj","codigo_ibge","normal")
    return {**{k:alvo[k] for k in campos if k in alvo}, "rubrica":tema}

def pedido(texto, anterior):
    """Nenhum valor ou trecho do pedido anterior é transferido para um novo exercício."""
    p = sup.chave(texto).strip(" .!?")
    def nome_original(nome):
        # Preservar a grafia e os acentos do ente ao preparar a ferramenta.
        esquerda=texto.rsplit("/",1)[0].strip().split()
        trecho=" ".join(esquerda[-len(nome.split()):])
        return trecho if sup.chave(trecho)==nome else nome
    direto = PATRONAL.fullmatch(p)
    if direto:
        municipio, uf, ano = direto.groups()
        return dict(municipio=nome_original(municipio), uf=uf.upper(), exercicio=int(ano), normal="patronal normal" in p,
                    categoria="Ente", rubrica="patronal")
    troca = re.fullmatch(r"e (?:a |o )?(?:de|do|da|em) (?:municipio de )?"+LOCAL, p)
    ano = CORRECAO.fullmatch(p)
    correcao = re.match(r"corrig|correcao|retific|na verdade|quis dizer|era |altere", p)
    if correcao and len(set(re.findall(ANO,p))) > 1 and re.search(r"\bou\b",p):
        return {"esclarecer":"o exercício correto"}
    if not anterior:
        if ano and correcao:
            return {"esclarecer":int(ano[1])}
        return None
    if ano:
        return {**anterior, "exercicio":int(ano[1]), "resumo":False}
    if troca:
        return dict(municipio=nome_original(troca[1]), uf=troca[2].upper(), exercicio=anterior["exercicio"], normal=anterior.get("normal",False),
                    categoria=anterior["categoria"], rubrica=anterior["rubrica"])
    for tema, padrao in (
        ("ativos",r"(?:(?:a |as )?(?:contribuicao |aliquotas? )?d[oa]s? )?(?:servidores|segurados) ativos"),
        ("taxa",r"(?:a )?taxa de administracao"),
        ("patronal",r"(?:a )?(?:contribuicao |aliquota )?patronal(?: normal)?")):
        if re.fullmatch(r"(?:e )?(?:qual (?:e |foi )?)?"+padrao, p):
            return {**anterior, "categoria":TEMAS[tema], "rubrica":tema, "normal":"patronal normal" in p, "resumo":False}
    return None

def leitura_compativel(alvo, msg):
    d = msg.artifact if isinstance(msg.artifact,dict) else {}
    if not (msg.name in sup.CAD and msg.status == "success" and mesmo_ente(alvo, d.get("ente"))
            and len(numeros(d["ente"].get("cnpj"))) == 14 and d.get("exercicio")==alvo["exercicio"]
            and d.get("categoria")==alvo["categoria"] and not d.get("data_referencia")):
        return False
    obj = sup.ler_resposta(msg.text)
    if not obj:
        return False
    s = sup.chave(obj.resposta)
    anos = re.findall(r"exercicio (?:do draa|consultado)\s*:\s*(\d{4})", s)
    cats = re.findall(r"categoria:\s*([a-z]+)", s)
    rotulo = sup.chave(alvo["municipio"]+"/"+alvo["uf"])
    locais = {sup.chave(l.split(" · ",1)[0]) for l in obj.resposta.splitlines()
              if re.fullmatch(LOCAL,sup.chave(l.split(" · ",1)[0]))}
    return (locais=={rotulo} and set(anos)=={str(alvo["exercicio"])}
            and set(cats)=={sup.chave(alvo["categoria"])} and not ids_divergem(obj.resposta, [d["ente"]]))

def complemento(alvo, leitura):
    """Aceitar a passagem API → CSV apenas para o mesmo registro."""
    if leitura.name != API or not leitura_compativel(alvo, leitura):
        return None
    filtros = leitura.artifact.get("proxima_csv")
    if not isinstance(filtros,dict) or filtros.get("categoria")!=alvo["categoria"] or (
            filtros.get("exercicio")!=alvo["exercicio"] or filtros.get("data_referencia")):
        return None
    if filtros.get("ente") or filtros.get("uf"):
        if not mesmo_ente({"municipio":alvo["municipio"],"uf":alvo["uf"]},
                         {"municipio":filtros.get("ente"),"uf":filtros.get("uf")}):
            return None
    return {k:filtros.get(k,"") for k in ("ente","uf","categoria","exercicio","data_referencia")}

def ids_divergem(texto, locais):
    for campo, padrao in (("codigo_ibge",r"(?:codigo (?:do )?)?ibge\s*[:=]?\s*(\d{7})\b"),
                          ("cnpj",r"cnpj(?: do ente)?\s*[:=]?\s*(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})\b")):
        lidos = {numeros(e.get(campo)) for e in locais if e.get(campo)}
        if any(numeros(i) not in lidos for i in re.findall(padrao,sup.chave(texto))):
            return True
    return False

def pendente(motivo, assunto="Custeio e contribuições"):
    return Resposta(regime="A esclarecer", assunto=assunto, resposta=motivo, fontes=[],
                    limitacoes=["Pendente de confirmação com evidência do pedido atual."])

def declaracao(alvo, leituras):
    """O dado publicado vem da ferramenta do turno. Não calcular percentuais ausentes."""
    dados = [m for m in leituras if m.name in sup.CAD]
    motivo = "Não foi possível confirmar "+TITULOS[alvo["rubrica"]].lower()+" em "+(
        f"{alvo['municipio'].title()}/{alvo['uf']} no exercício de {alvo['exercicio']}.")
    if (TEMAS.get(alvo["rubrica"])!=alvo["categoria"] or not dados or
            not all(leitura_compativel(alvo,m) for m in dados)):
        return pendente(motivo), None
    m = dados[-1]
    local = m.artifact["ente"]
    if any(not mesmo_ente(local,x.artifact.get("ente")) for x in dados):
        return pendente(motivo), None
    obj = sup.ler_resposta(m.text)
    # Aceitar somente referências devolvidas pela ferramenta que forneceu o quadro.
    origem = m.artifact.get("fontes") or []
    if (not any("cadprev" in f.lower() and f in origem for f in obj.fontes)
            or set(obj.fontes).difference(origem)
            or any(numeros(cnpj)!=numeros(local["cnpj"]) for f in obj.fontes
                   for cnpj in re.findall(r"nr_cnpj_entidade=(\d+)",f))
            or obj.regime=="RGPS"):
        return pendente(motivo), None
    if len(dados)>1 and (len(dados)!=2 or dados[0].name!=API or m.name!=CSV
            or m.artifact.get("chamada_api_combinada")!=dados[0].tool_call_id):
        return pendente(motivo), None
    tema = alvo["rubrica"]
    expressao = {"ativos":r"segurados ativos", "taxa":r"taxa de administracao",
                 "patronal":r"aliquota patronal total|ente federativo - total"}[tema]
    linhas = [l.strip() for l in obj.resposta.splitlines()]
    rubricas = [l for l in linhas if re.search(expressao, sup.chave(l)) and re.search(sup.PERC,l)]
    if (not rubricas or not any(l.startswith("Plano ") for l in linhas)
            or not re.search(r"Envio selecionado:|Quadro complementado para o envio",obj.resposta)):
        sem = pendente(motivo)
        sem.fontes = obj.fontes
        sem.limitacoes = sup.unicos(sem.limitacoes+obj.limitacoes)
        return sem, None
    if tema == "taxa":
        # Separar a taxa de administração do total patronal, preservando plano e envio.
        linhas = [l for l in linhas if not re.match(r"^(?:aliquota patronal total|componente\s*[-:]?\s*ente federativo|ente federativo - total)",sup.chave(l))]
        obj = obj.model_copy(update={"resposta":"\n".join(linhas)})
    limites = list(obj.limitacoes)
    if not any("vigencia" in sup.chave(l) for l in [obj.resposta,*limites]):
        limites.append("Percentuais declarados no DRAA. A vigência jurídica requer confirmação.")
    if tema=="patronal" and alvo.get("normal") and "patronal normal" not in sup.chave(obj.resposta):
        limites.append("Falta confirmar se a parcela do ente corresponde à contribuição patronal normal.")
    if any("divergent" in sup.chave(l) or "entre os envios nao confirmada" in sup.chave(l) for l in limites):
        limites.append("Falta confirmar o percentual aplicável diante das diferenças entre as fontes.")
    if obj.regime=="A esclarecer":
        limites.append("RPPS identifica o domínio do DRAA. O regime atual do ente está pendente de confirmação.")
    return obj.model_copy(update={"regime":"RPPS","assunto":"Custeio e contribuições",
                        "limitacoes":sup.unicos(limites)}), {**alvo, **local}

def conferir_prefeito(local, leituras):
    """Um ato de pessoal ou uma assinatura solta não comprova a titularidade."""
    cidade,uf=local
    alvo={"municipio":cidade,"uf":uf.upper()}
    cadastros=[m.artifact["ente"] for m in leituras if isinstance(m.artifact,dict)
               and isinstance(m.artifact.get("ente"),dict) and m.name in {"identificar_municipio",API}]
    if cadastros:
        if not mesmo_ente(alvo,cadastros[0]) or not all(mesmo_ente(cadastros[0],e) for e in cadastros):
            return pendente("Os cadastros consultados divergem. Falta confirmar o ente.", "Identificação do ente")
        alvo = cadastros[0]
    provas = {}
    for m in leituras:
        d=m.artifact if isinstance(m.artifact,dict) else {}
        if m.name!=sup.WEB or m.status!="success" or not mesmo_ente(alvo,d.get("ente")):
            continue
        titular=d.get("titular_municipal") or {}
        if not isinstance(titular,dict) or not isinstance(titular.get("nome"),str):
            continue
        try:
            dia=date.fromisoformat(titular.get("consulta",""))
        except (ValueError,TypeError):
            continue
        nome=titular["nome"].strip()
        r=sup.ler_resposta(m.text)
        fontes=[f for f in d.get("fontes",[]) if r and f in r.fontes and
                (f.startswith("Prefeitura · ficha do cargo — https://") or autoridades.conferir(titular,d["ente"],f))]
        rotulo=sup.chave(cidade+"/"+uf)
        if (not r or not re.search(r"(?<![a-z])"+re.escape(rotulo)+r"\b",sup.chave(r.resposta))
                or len(numeros(d["ente"].get("cnpj")))!=14 or ids_divergem(r.resposta,[d["ente"]])):
            continue
        if (r and fontes and nome and nome in r.resposta and titular.get("consulta")
                and re.fullmatch(r"[^\W\d_][^\d\n:;]{2,115}",nome) and len(nome.split())>=2):
            notas = ["O indicador do IBGE não confirmou a informação da ficha municipal."
                     for l in r.limitacoes if "ibge" in sup.chave(l) and "nao confirmou" in sup.chave(l)]
            if any(re.search("diverg|conflit|incompativ",sup.chave(l)) for l in r.limitacoes):
                return pendente("Há divergência na identificação do cargo.", "Identificação do ente")
            if d.get("reuso_95"):
                notas=list(dict.fromkeys(notas+r.limitacoes))
            provas[nome]=(d["ente"],dia.strftime("%d/%m/%Y"),fontes,notas,
                          r.resposta if (any(autoridades.conferir(titular,d["ente"],f) for f in fontes) or (nome in (titular.get("recorte") or "") and titular["recorte"] in r.resposta and dia.strftime("%d/%m/%Y") in r.resposta)) else "")
    if len(provas)!=1:
        return pendente("Não foi possível confirmar quem ocupa a prefeitura de "
                        f"{cidade.title()}/{uf.upper()} nas fontes consultadas.", "Identificação do ente")
    nome,(e,data,fontes,notas,ficha)=next(iter(provas.items()))
    return Resposta(regime="Não se aplica",assunto="Identificação do ente",fontes=fontes,
                   resposta=ficha or f"{e['municipio']}/{e['uf']} · Prefeito ou prefeita · {nome}. Consulta em {data}.",
                   limitacoes=sup.unicos(notas))

def conferir(candidata, mensagens):
    """Aplicar os controles de entrega somente ao atendimento da fila."""
    pergunta, leituras = sup.separar(mensagens)
    dados = pergunta.additional_kwargs
    if not dados.get("fila_26"):
        return candidata, []
    alvo = dados.get("pedido_95")
    p = sup.chave(pergunta.text).strip(" .?!")
    cargo = PREFEITO.fullmatch(p)
    if not cargo:
        locais = {(sup.chave(e["municipio"]),e["uf"]) for m in leituras
                  if m.name==sup.WEB and m.status=="success" and isinstance(m.artifact,dict)
                  for e in [m.artifact.get("ente")] if isinstance(e,dict) and e.get("municipio") and e.get("uf")}
        if len(locais)==1:
            municipio,uf = next(iter(locais))
            if p.endswith(" "+municipio):
                cargo = PREFEITO.fullmatch(p+"/"+uf.lower())
    obj = sup.ler_resposta(candidata.text)
    meta = dict(candidata.response_metadata)
    if not obj:
        return candidata, []
    if alvo and alvo.get("esclarecer"):
        return candidata, ["Correção ambígua ou sem antecedente único. Esclarecimento solicitado."]
    if alvo:
        if any(m.name in sup.CAD and m.status != "success" for m in mensagens[mensagens.index(pergunta)+1:]
               if isinstance(m,sup.ToolMessage)):
            leituras=[]
        obj, validado = declaracao(alvo, leituras)
        motivo = "Ente, exercício, categoria e rubrica conferidos na leitura do turno."
        if validado:
            meta.update(recorte_95=validado, draa_42=validado)
        else:
            motivo = "Sem quadro compatível com o recorte solicitado."
            meta["bloqueado_95"]=True
    elif cargo and cargo[2]!="df":
        obj=conferir_prefeito(cargo.groups(),leituras)
        motivo="Titularidade conferida por ente, cargo, data e fonte oficial."
        if not obj.fontes:
            meta["bloqueado_95"]=True
            motivo="Identificação retida por falta de ficha compatível ou por divergência."
    else:
        locais=[m.artifact["ente"] for m in leituras if isinstance(m.artifact,dict)
                and isinstance(m.artifact.get("ente"),dict)]
        s=sup.chave(obj.resposta)
        if locais and ids_divergem(obj.resposta,locais):
            motivo="Identificador publicado divergente da leitura."
        elif "%" in s and re.search(r"nao (?:tenho|tive) acesso|sem acesso ao draa",s):
            motivo="A afirmação de falta de acesso contradiz os valores apresentados."
        else:
            return candidata, []
        obj=pendente("A proposta foi retida para conferir as informações da fonte.",obj.assunto)
        meta["bloqueado_95"]=True
    return candidata.model_copy(update={"content":obj.model_dump_json(),"response_metadata":meta}), [motivo]
