"""33I · Leitura integrada do monitor, fila, rastreamento e experimentos. Sem acesso à rede."""
from datetime import datetime
from html import escape
from pathlib import Path
import json, re
from . import avaliacao_33 as av, observacao_32 as obs, painel_32 as painel
from .validacao import experimento_33 as exp

def fila(base,versao,nome):
    if not re.fullmatch(r"[\w .-]{1,160}",nome):return {}
    raiz=(base.parent/"conversas"/versao).resolve()
    instantes={}
    for arquivo in raiz.glob("**/cooperacao_31I_"+nome+".fila.json"):
        if not arquivo.resolve().is_relative_to(raiz):continue
        try:
            for e in json.loads(arquivo.read_text(encoding="utf-8"))["eventos"]:
                hora=datetime.fromisoformat(e["hora_utc"])
                instantes.setdefault(e["pedido"],{}).setdefault(e["evento"],hora)
        except (ValueError,KeyError,OSError,TypeError):continue
    return {k:round((v["início"]-v["recebida"]).total_seconds(),2)
            for k,v in instantes.items() if {"início","recebida"}<=v.keys()}

def consultar(base,origem,nome,bloco=None):
    if origem not in ("v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):raise ValueError("Selecione v108, v109, v110, v111, v112, v113, v114, v115, v116, v117, v118, v119, v120, v121, v122, v123, v124, v125, v126 ou v140.")
    dados=av.historico(base,nome,Path(base) if origem=="v140" else Path(base).parent/origem)
    return [r for r in dados if bloco is None or r.get("origem_bloco",bloco)==bloco]

def preparar(base,versao,nome,linhas,textos=False,origem_lote="Automática",codigo=""):
    if versao not in ("v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):raise ValueError("Origem inválida.")
    base=Path(base)
    origem=base if versao=="v140" else base.parent/versao
    avisos=[]
    escopos={r.get("origem_bloco") for r in linhas}
    traces=obs.ler(origem/"logs",conversa=nome,limite=100,bloco=next(iter(escopos)) if len(escopos)==1 else None)
    por_id={t["trace_id"]:t for t in traces}
    auditorias=painel._auditorias(base,versao,nome,traces)
    esperas=fila(base,versao,nome)
    itens=[]
    if len(traces)==100:avisos.append("Detalhes dos 100 rastreamentos mais recentes.")
    for r in linhas:
        d=por_id.get(r.get("trace_id"),{})
        if d and (d.get("pedido")!=r["pedido"] or d.get("run_id")!=r.get("run_id") or d.get("turno")!=r.get("turno")):
            avisos.append("Um trace divergente foi separado da entrega.")
            d={}
        t=auditorias.get(r["pedido"],{}) if d else {}
        item={}
        if d.get("local") and d.get("spans"):
            try:item=painel._registro(d,versao,t,textos,None)
            except (ValueError,KeyError,TypeError,AttributeError):avisos.append("Rastreamento local incompleto.")
        nota=dict(r.get("nota") or {})
        fb=dict(r.get("feedback") or {})
        if textos:
            nota["rationale"]=painel._texto(nota.get("rationale"),500)
            fb["comentario"]=painel._texto(fb.get("comentario"),500)
        else:
            nota.pop("rationale",None);fb.pop("comentario",None)
        etapas=[i for i in traces if i.get("pedido")==r["pedido"] and i.get("estado")=="aguarda revisão"]
        item.update(t=r.get("turno"),pedido=r["pedido"],trace=r.get("trace_id"),remoto=r.get("remoto"),
            nota=nota,feedback=fb,candidato=r.get("candidato"),avaliacao=r["estado"],modelo=r.get("modelo"),
            sdk_avaliacao=r.get("sdk"),juiz_ms=r.get("juiz_ms"),espera=esperas.get(r["pedido"]),
            pausas=len(etapas),pausa_ms=sum(i.get("ms",0) for i in etapas),
            trechos=[painel._texto(x,1600) for x in (r.get("prova") or {}).get("trechos",[])] if textos else [])
        itens.append(item)
    comparacao={}
    try:lote=exp.carregar(base,origem_lote,codigo)
    except (ValueError,KeyError,OSError) as e:
        avisos.append("Lote indisponível ou alterado. Confira a 33.11.")
        lote=None
    if lote:
        recibos=exp.listar_recibos(base,lote)
        recibo=max(recibos,key=lambda r:r.get("fim",""),default={})
        linhas_ab=[]
        for l in lote["resultados"]:
            par=l.get("pairwise") or {}
            a=dict(id=l["id"],status=l["status"],vencedor=par.get("vencedor"),motivo=painel._texto(par.get("rationale"),500) if textos else "")
            for k in "AB":
                resultado=l[k]
                a[k]=dict(nota=resultado["metricas"].get("resposta"),status=resultado.get("status"),
                          revisao=resultado.get("nota",{}).get("human_review"),metricas=resultado["metricas"],
                          tools=resultado.get("sinais",{}).get("tools"),trace=resultado.get("trace_id"),
                          final=painel._texto(resultado.get("final",{}).get("resposta"),3000) if textos else "",
                          motivo=painel._texto(resultado.get("nota",{}).get("rationale"),500) if textos else "")
            linhas_ab.append(a)
        comparacao=dict(id=lote["id"],versao=lote["versao"],placar=exp.placar(lote),casos=linhas_ab,
            publicacao=recibo.get("estado","sem recibo localizado"),
            confirmados=sum(x.get("estado")=="run confirmado" for x in recibo.get("runs",[])),
            feedback=sum(x.get("feedback_confirmados",0) for x in recibo.get("runs",[])))
    if not itens:avisos.append("Nenhuma entrega nesta conversa. Selecione outra origem ou consulte o experimento.")
    if textos and any(not x.get("audit") for x in itens):avisos.append("Há entregas sem auditoria SQLite vinculada. Texto indisponível nesses turnos.")
    return dict(itens=itens,versao=versao,ab=comparacao,textos=textos,avisos=list(dict.fromkeys(avisos)))

def html(dados):
    modelo=Path(__file__).with_name("painel_33.html").read_text(encoding="utf-8")
    serie=json.dumps(dados,ensure_ascii=True,allow_nan=False,separators=(",",":")).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    documento=modelo.replace("/*DADOS_33*/",serie)
    return ('<div><iframe title="33I · Observabilidade e avaliação" sandbox="allow-scripts" referrerpolicy="no-referrer" '
        'style="border:0;width:100%;height:870px;display:block" srcdoc="'+escape(documento,quote=True)+'"></iframe></div>')

def mostrar(*args,**kwargs):
    from IPython.display import HTML, display
    dados=preparar(*args,**kwargs)
    display(HTML(html(dados)))
    return bool(dados["itens"] or dados["ab"])
