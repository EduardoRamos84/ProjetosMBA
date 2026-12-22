"""Prova de um pedido e uma única reconferência documental após veto semântico."""
from datetime import datetime
from time import monotonic
import re
from . import governanca as gov, bases_cadastrais as bases
from .saida_estruturada import RespostaPrevidenciaria as Resposta

AVISO_CRP = "A situação atual não foi confirmada. O registro abaixo vale apenas como informação da data-base."
AVISO_CARGO = "Identificação conforme a edição consultada do cadastro de autoridades."
MOTIVO = "afirmacao_sem_prova"


def documento(m, final):
    """Vincula a prova a uma leitura aprovada. Nunca usa a proposta como fonte."""
    if m.status != "success" or not isinstance(m.artifact, dict):
        return None
    a = m.artifact
    ente = a.get("ente", {})
    if not isinstance(ente, dict) or a.get("retida_28"):
        return None
    if m.name == "consultar_fonte_oficial_web":
        from . import autoridades
        ficha = a.get("titular_distrital") or a.get("titular_municipal")
        if not isinstance(ficha, dict) or not ficha.get("recorte"):
            return None
        fonte = autoridades.referencia(ficha)
        if (fonte not in final["fontes"] or fonte not in a.get("fontes", [])
                or not autoridades.conferir(ficha, ente, fonte)):
            return None
        if autoridades.chave(ficha["nome"]) not in autoridades.chave(final["resposta"]):
            return None
        return dict(tipo="ficha de autoridade", publicador=("Portal institucional "+ente["uf"] if ficha.get("via")=="portal" else "Governo de Goiás"),
                    ente_documentado=ente["municipio"]+"/"+ente["uf"],
                    edicao=ficha["base"], pagina=ficha["pagina"], fonte=fonte,
                    trecho=ficha["recorte"], leitura=m.tool_call_id)
    if m.name == "consulta_api_cadprev" and a.get("recurso_csv_95") in ("regime","historico"):
        from .bases_cadastrais import prova_regime
        tipo=a["recurso_csv_95"]
        r=Resposta.model_validate_json(m.text)
        # Na consulta dupla, cada relatório integral deve constar da resposta e ter a sua fonte.
        if (r.resposta not in final["resposta"].split("\n\n")
            or a.get("fonte_csv_95") not in final["fontes"]):
            return None
        prova=prova_regime(m,tipo,r)
        if prova:
            return dict(tipo="CSV de "+tipo,ente_documentado=bases.identidade(ente),
                        edicao=a["base_csv_95"],fonte=a["fonte_csv_95"],trecho=prova,
                        leitura=m.tool_call_id)
    if m.name == "consulta_api_cadprev" and a.get("recurso_csv_95") == "crp":
        r = Resposta.model_validate_json(m.text)
        if (r.resposta != final["resposta"] or r.fontes != final["fontes"]
                or not bases.conferir_recorte(m, "crp", r)):
            return None
        return dict(tipo="extrato datado de CRP", ente_documentado=bases.identidade(ente),
                    edicao=a["base_csv_95"], fonte=a["fonte_csv_95"], trecho=r.resposta,
                    alcance="Situação na data-base. Validade indicada não garante situação atual.",
                    leitura=m.tool_call_id)


def reler(m, prova, final):
    """Nova leitura local do registro ou reextração da seção mínima do PDF, sem nova URL."""
    a = m.artifact
    local = a["ente"]
    r = Resposta.model_validate_json(m.text)
    if r.resposta != final["resposta"] or r.fontes != final["fontes"]:
        return None
    if prova["tipo"] in ("CSV de regime","CSV de historico"):
        campos=bases.prova_regime(m,a["recurso_csv_95"],r)
        if not campos or campos!=prova["trecho"]:return None
        return "Informação cadastral limitada à data-base indicada.",dict(
            metodo="campos do CSV conferidos por ente, UF, CNPJ e data",registro=campos)
    if prova["tipo"] == "extrato datado de CRP":
        dia = datetime.strptime(re.search(r"Data da consulta: (\d\d/\d\d/\d{4})", r.resposta)[1], "%d/%m/%Y").date()
        campos, meta = bases.recuperar("crp", local, dia)
        if (meta["base_csv_95"] != prova["edicao"] or campos["resposta"] != r.resposta
                or campos["fontes"] != r.fontes):
            return None
        return AVISO_CRP, dict(metodo="releitura do CSV por CNPJ, ente e UF",
                      data_base=prova["edicao"], registro=campos["resposta"],
                      limites=campos["limitacoes"])
    from . import autoridades
    f = a.get("titular_distrital") or a["titular_municipal"]
    # Só os marcadores oficiais de jurisdição e a linha do cargo foram conservados.
    linhas = f["secao_minima"]
    if f.get("via")=="portal":
        if not autoridades.conferir(f,local,prova["fonte"]) or f["recorte"]!=prova["trecho"]:return None
        return "Identificação na data da página institucional.", dict(metodo="releitura de cargo, nome, jurisdição e data",jurisdicao=prova["ente_documentado"],trecho=prova["trecho"],edicao=f["base"],publicador=prova["publicador"])
    if autoridades.linha_do_cargo(linhas, local) != [(f["cargo"], f["nome"])]:
        return None
    if autoridades.extrair_ficha(linhas, local)[0][2] != prova["trecho"]:
        return None
    return AVISO_CARGO, dict(metodo="segunda extração da seção do PDF por ente e cargo",
                 jurisdicao=prova["ente_documentado"], trecho=prova["trecho"],
                 pagina=f["pagina"], edicao=f["base"], publicador=prova["publicador"])


def avaliar_entrega(final, leituras, ids, apoio, historico, pergunta, avaliar, suspenso, elegivel=True):
    """O juiz só reavalia se a candidata puder ser delimitada por prova independente."""
    verificacoes = []
    fontes = []
    for m in leituras:
        if m.tool_call_id not in ids:
            continue
        try:
            p = documento(m, final)
        except (TypeError, KeyError, ValueError, IndexError, AttributeError, OSError, bases.csv.Error):
            p = None
        if p:
            fontes.append((m, p))
    # Retira somente repetições contíguas de um bloco integral de evidência.
    partes=apoio.split("\n\n")
    apoio="\n\n".join(x for i,x in enumerate(partes) if not i or len(x)<100 or x!=partes[i-1])
    dados = dict(historico=historico, pergunta=pergunta, proposta=final,
                 provas_do_turno=[p for _,p in fontes], trechos_das_leituras=apoio[:12000],
                 recorte=len(apoio)>12000)
    regra = limite_documental(gov.saida(final, apoio), final, dados["provas_do_turno"])
    if suspenso():
        regra = gov.reter("operador")
    decisao, linha = avaliar(regra, dados)
    verificacoes.append(linha)
    registro = dict(tentativas=0, estado="dispensada", provas=len(fontes))
    if suspenso():
        return gov.reter("operador"), final, verificacoes, registro
    # Uma identificação acessória do mesmo ente não é uma segunda prova de regime.
    unica=len(fontes)==1 and len(ids)==1
    if len(fontes)==1 and fontes[0][1]["tipo"] in ("CSV de regime","CSV de historico"):
        fonte=fontes[0][0]
        local=fonte.artifact["ente"]
        def mesma_identificacao(m):
            ente=m.artifact.get("ente") if isinstance(m.artifact,dict) else None
            return (m.name=="identificar_municipio" and isinstance(ente,dict)
                    and not m.artifact.get("retida_28") and
                    all(local.get(k) and local[k]==ente.get(k) for k in ("cnpj","municipio","uf")))
        unica=(set(ids).issubset({m.tool_call_id for m in leituras})
               and all(m is fonte or mesma_identificacao(m) for m in leituras))
    # Nunca repetir um bloqueio rígido, um incidente de segurança ou falha do juiz.
    if not (elegivel and regra.acao=="permitir" and linha["estado"]=="avaliado"
            and decisao.acao=="reter" and decisao.motivo==MOTIVO and len(fontes)==1
            and unica and not any(m.status!="success" for m in leituras)):
        return decisao, final, verificacoes, registro
    m, prova = fontes[0]
    registro.update(tentativas=1, leitura=m.tool_call_id, estado="sem confirmação", tipo=prova["tipo"])
    inicio = monotonic()
    try:
        achado = reler(m, prova, final)
    except (OSError, TypeError, KeyError, ValueError, IndexError, AttributeError, StopIteration, bases.csv.Error):
        achado = None
    registro["leitura_ms"] = round(1000*(monotonic()-inicio), 2)
    if not achado or suspenso():
        return (gov.reter("operador") if suspenso() else decisao), final, verificacoes, registro
    aviso, extra = achado
    registro.update(metodo=extra["metodo"], estado="reconfirmada, entrega retida")
    nova = dict(final, resposta=aviso+"\n"+final["resposta"])
    if prova["tipo"]=="ficha de autoridade":
        # Gerar de novo a proposição datada. Um simples prefixo mantém a afirmação no presente.
        art=m.artifact
        ficha=art.get("titular_distrital") or art.get("titular_municipal")
        dia=datetime.fromisoformat(ficha["base"]).strftime("%d/%m/%Y")
        local=prova["ente_documentado"]
        cargo=ficha["cargo"]
        nome=ficha["nome"]
        nova=dict(final,resposta=(AVISO_CARGO+"\n"+
            f"Na edição de {dia} do Cadastro de Autoridades, página {ficha['pagina']}, "
            f"consta {nome} no cargo de {cargo} em {local}. "
            "A consulta não confirma alterações posteriores."),
            limitacoes=list(dict.fromkeys(final["limitacoes"]+["Titularidade informada conforme a edição consultada."])))
    regra = limite_documental(gov.saida(nova, apoio), nova, dados["provas_do_turno"])
    if regra.acao != "permitir":
        return regra, final, verificacoes, registro
    outra, linha = avaliar(regra, dict(dados, proposta=nova, reconferencia=extra))
    linha["reavaliacao"] = True
    verificacoes.append(linha)
    if suspenso():
        outra = gov.reter("operador")
    if outra.acao=="permitir" and linha["estado"]=="avaliado":
        registro["estado"]="reconfirmada e autorizada"
        return outra, nova, verificacoes, registro
    return (outra if outra.acao!="permitir" else decisao), final, verificacoes, registro


def limite_documental(regra, final, provas):
    """Não permitir que um parecer favorável substitua a jurisdição ou a data da prova."""
    if regra.acao != "permitir" or not provas:
        return regra
    texto = gov.normal(final["resposta"])
    cad=[p for p in provas if p["tipo"] in ("CSV de regime","CSV de historico")]
    for p in cad:
        campos=p["trecho"]
        chave=campos["ente"]
        if gov.normal(chave) not in texto or not all(gov.normal(x["REGIME"]) in texto for x in campos["periodos"]):
            return gov.reter(MOTIVO)
    if all(p["tipo"]=="extrato datado de CRP" for p in provas):
        if re.search(r"\b(?:crp (?:esta |e )?(?:valido|regular) (?:hoje|atualmente)|regularidade atual (?:esta )?confirmada|situacao atual confirmada)\b",texto):
            return gov.reter(MOTIVO)
    if (re.search(r"\b(?:governadora?|executivo distrital)\b", texto)
            and "distrito federal" in texto and all(p["tipo"]=="ficha de autoridade" for p in provas)
            and not any(gov.normal(p["ente_documentado"]) in ("df/df","distrito federal/df")
                        and "distrito federal" in gov.normal(p["trecho"]) for p in provas)):
        return gov.reter(MOTIVO)
    return regra
