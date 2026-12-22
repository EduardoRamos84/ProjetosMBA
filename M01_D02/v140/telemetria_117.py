"""Apenas mensagens públicas da entrega identificada. O recibo e a exportação não recebem o texto."""
import re
from .privacidade import mascarar
from .governanca import sensivel,normal

def alias(nome,identificador):
    """O nome funcional da conversa é um metadado. Evite usar dados pessoais no título."""
    nome=str(nome or "").strip()
    if (re.fullmatch(r"[\w .-]{1,100}",nome) and mascarar(nome)==nome
        and not re.search(r"(?i)\b(?:senha|password|chave|bearer|token)\b|\d{9,}|(?:lsv2|sk|gsk|ghp)[_-]",nome)):
        return nome
    return "sessao_"+str(identificador or "avulsa")[:12]

def mensagem(texto):
    if not isinstance(texto,str) or not texto.strip():return None
    if sensivel(normal(texto)) or re.search(r"(?i)(?:bearer\s+\S+|lsv2_\S+|gh[pousr]_\S+|[?&](?:key|token|sig|signature|api_key)=|password\s*[:=]|-----BEGIN |dados pessoais omitidos|alerta de atendimento)",texto):
        return None
    texto=mascarar(texto)
    texto=re.sub(r"(?<!\d)(?:\+?55\s*)?\(?\d{2}\)?[\s.-]*9?\d{4}[- .]?\d{4}(?!\d)", "[telefone omitido]",texto)
    return texto.strip()

def preparar(op,trace,nome,item,entrega,retomada):
    """Produz um lote isolado por run, sem modificar as opções do servidor."""
    if trace.get("estado")=="aguarda revisão":
        for s in trace["spans"]:
            if s.get("erro") in ("GraphInterrupt","NodeInterrupt"):
                s.pop("erro",None)
                s["estado"]="pausa"
    if op.get("cliente") is None:return op
    ligado=op.get("enviar_textos") is True
    metadados=dict(nome_conversa=alias(nome,trace.get("conversa_id")),versao="v140",
        bloco=trace.get("origem_bloco"),retomada=bool(retomada),
        pausa=trace.get("estado")=="aguarda revisão",textos_habilitados=ligado,textos_enviados=False)
    pacote={"metadados":metadados}
    saida={**op,"publicacao":pacote}
    if (not entrega or entrega.get("id")!=item.get("id") or trace.get("pedido")!=item.get("id")
        or entrega.get("turno")!=item.get("turno") or trace.get("estado") not in ("aprovada","parcial","datada","retida")):
        return saida
    r=entrega.get("router_35") or {}
    if r.get("pedido")==item.get("id"):
        metadados.update(acoes=[p["action"] for p in r.get("pares",[])],
                         recursos=[p["resource"] for p in r.get("pares",[])],
                         agentes=[d["destino"] for d in r.get("delegacoes",[]) if d.get("autorizado")],
                         reuso_turno=r.get("reuso_turno",0),complemento=bool(r.get("complemento_recebido")))
    metadados.update(ferramentas=[s["nome"] for s in trace["spans"] if s["tipo"]=="tool"])
    if not ligado or trace["estado"]=="retida":return saida
    cartao=entrega.get("cartao") or {}
    g=cartao.get("governanca_28") or {}
    if (g.get("entrada") or {}).get("acao")!="permitir":return saida
    pergunta=mensagem(cartao.get("pergunta") or g.get("entrada_sanitizada"))
    resposta=mensagem((entrega.get("final") or {}).get("resposta"))
    if pergunta and resposta:
        pacote.update(pergunta=pergunta,resposta=resposta)
        metadados["textos_enviados"]=True
    return saida
