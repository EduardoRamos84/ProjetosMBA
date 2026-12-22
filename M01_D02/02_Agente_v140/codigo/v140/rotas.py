"""Diagnósticos da origem, cobertura e tempo que acompanham o registro de entrega."""
import re
from .bases_cadastrais import chave
from .qualidade import diagnosticos


def rotas(leituras, meta):
    saida = []
    if meta.get("retomada_validada_95"):
        saida.append("Regime · evidência da sessão · sem nova consulta" if meta.get("reuso_35") else "DRAA · reuso do envio validado na conversa · sem nova consulta")
    falhas = {d["chamada"]:d["ocorrencias"] for d in diagnosticos(leituras)}
    for m in leituras:
        a = m.artifact if isinstance(m.artifact,dict) else {}
        erros = falhas.get(m.tool_call_id,[])
        if a.get("retida_28"):
            saida.append("Leitura isolada pelo controle de segurança")
            continue
        if m.name == "consultar_fonte_oficial_web":
            if a.get("reuso_95"):
                saida.append(f"Cache da conversa · ficha oficial revalidada · turno {a.get('origem_turno_110','anterior')} · sem nova busca web")
            else:
                segundos = a.get("tempo_total_web_s")
                duracao = f" · {segundos:.2f} s" if isinstance(segundos,(int,float)) else ""
                saida.append("Web oficial · "+("erro" if m.status=="error" else "consulta concluída")+duracao)
            continue
        if m.name not in ("consulta_api_cadprev","consulta_csv_cadprev"):
            continue
        if m.status!="success":
            saida.append("CADPREV · ferramenta sem retorno utilizável")
            continue
        if m.name=="consulta_csv_cadprev":
            saida.append("CADPREV · leitura do acervo CSV · conferir a referência na fonte")
            continue
        if a.get("dair_95"):
            causa=str(a["dair_95"])
            saida.append("DAIR · "+("API em pausa · sem nova chamada" if causa.startswith("pausa")
                                   else "API · "+(causa if causa in ("tempo limite","leitura concluída") else "conferir diagnóstico")))
            continue
        if a.get("recurso_csv_95"):
            recurso=a["recurso_csv_95"]
            dia = "-".join(str(a.get("base_csv_95","")).split("-")[::-1]).replace("-","/")
            causa = ("API em pausa · sem nova chamada" if "pausa temporária" in erros else
                     "API · "+(", ".join(erros) or "sem confirmação"))
            saida.append(f"CADPREV · {recurso} · {causa} → CSV oficial de {dia}")
        elif "sqlite local" in chave(m.text) or a.get("cache_hit") is True or a.get("cache_95") is True:
            saida.append("CADPREV · cache SQLite do DRAA · origem API")
        elif erros:
            saida.append("CADPREV · API · "+", ".join(erros))
        elif a.get("proxima_csv"):
            saida.append("CADPREV · consulta inicial sem quadro completo · complemento CSV solicitado")
        elif any("api cadprev" in chave(f) or "api-cadprev" in chave(f) for f in a.get("fontes",[]) if isinstance(f,str)):
            saida.append("CADPREV · retorno com referência à API")
        else:
            saida.append("CADPREV · origem específica não registrada")
    return saida


def total_declarado(mensagem, pergunta, obj, controle):
    """Um resumo só herda os totais que o leitor já validou para o último envio."""
    if not obj or controle.get("erros") or not mensagem.response_metadata.get("retomada_validada_95"):
        return False
    p=chave(pergunta.text).strip(" .?!")
    if not re.fullmatch(r"(?:entao[, ]*)?(?:resumindo[, ]*)?(?:qual (?:foi|e) )?o total da patronal (?:em|de) cada plano",p):
        return False
    if not any("custeio" in chave(f) and "cadprev" in chave(f) for f in obj.fontes):
        return False
    linhas = obj.resposta.splitlines()
    if (len(linhas)<3 or not re.fullmatch(r".+/[A-Z]{2} · DRAA \d{4} · Total patronal declarado",linhas[0])
            or not re.fullmatch(r"Envio selecionado: \d{4}-\d\d-\d\d.*",linhas[-1])):
        return False
    planos=set()
    for item in linhas[1:-1]:
        m=re.fullmatch(r"Plano (Financeiro|Previdenciário) · (\d{1,3},\d{2})%",item)
        if not m or m[1] in planos or float(m[2].replace(",","."))>100:
            return False
        planos.add(m[1])
    if len(planos)!=2:
        return False
    contextuais = ("consulta aos dados declarados. vigencia juridica nao verificada.",
        "uma das fontes nao forneceu um quadro de custeio para confrontar.",
        "falta confirmar se a parcela do ente corresponde a contribuicao patronal normal.",
        "rpps identifica o dominio do draa. o regime atual do ente esta pendente de confirmacao.",
        "percentuais declarados no draa. a vigencia juridica requer confirmacao.",
        "ha itens sem confirmacao nas leituras do turno.", "conferir as limitacoes registradas nas fontes.")
    for l in [*obj.limitacoes,*controle.get("pendencias",[])]:
        if chave(l) in contextuais: continue
        if re.fullmatch(r"nao foi possivel confirmar o regime no cadprev: http error 50[0234]: [a-z ]+\.?",chave(l)):continue
        return False
    return True
