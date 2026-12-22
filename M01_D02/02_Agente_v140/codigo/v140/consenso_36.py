"""Aula 7, item 6. Debater apoio a uma proposição, sem calcular médias de direitos ou alíquotas."""
import re
from .governanca import normal, mascarar
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from math import isfinite

CAD="AgenteCadastral"
NOR="AgenteNormativo"
TEM="AgenteDocumentalTemporal"
PESOS={"cadastro":{CAD:.45,NOR:.30,TEM:.25},"norma":{CAD:.25,NOR:.45,TEM:.30}}
TOLERANCIA=.05
MAX_RODADAS=5

class Debate(TypedDict,total=False):
    criterio:str
    proposicao:str
    fonte:str
    apoio:dict
    pesos:dict
    motivos:dict
    abstencoes:list
    evidencia:bool
    tolerancia:float
    limite:int
    rodadas:list
    decisao:str
    fatores:dict
    pares:dict
    falha:dict
    modo:str
    modelos:dict

def medir(s):
    if s.get("falha"):
        return {"decisao":"revisão"}
    a=s["apoio"]
    p=s["pesos"]
    ativos=[k for k,x in a.items() if x is not None]
    if len(ativos)<2 or not any(k in a for k in p):
        return {"decisao":"abstenção"}
    total=sum(p[k] for k in ativos)
    media=sum(a[k]*p[k] for k in ativos)/total
    dif=max(a[k] for k in ativos)-min(a[k] for k in ativos)
    hist=s["rodadas"]+[dict(rodada=len(s["rodadas"])+1,apoio=dict(a),pesos={k:p[k]/total for k in ativos},
                        media=round(media,6),dispersao=round(dif,6),justificativas=dict(s["motivos"]),
                        fatores=dict(s.get("fatores",{})),pares=dict(s.get("pares",{})))]
    if s.get("criterio")=="suficiencia" and dif<=s["tolerancia"]+1e-12:
        d="suficiente" if s["evidencia"] and media+1e-12>=.70 else "revisão"
    elif s.get("modo")=="autônomo" and len(hist)==1 and dif==0:
        d="sem divergência comparável"
    elif dif<=s["tolerancia"]:
        d="confirmado" if s["evidencia"] and media>=.70 else "revisão"
    elif len(hist)>=s["limite"]:d="limite"
    elif not s["evidencia"]:d="revisão"
    else:d="reavaliar"
    return {"rodadas":hist,"decisao":d}

def revisar(s):
    """Revisão determinística. Só se reconsidera a leitura após reencontrar o valor na fonte."""
    media=s["rodadas"][-1]["media"]
    novo,motivos,fatores={},{},{}
    for papel,v in s["apoio"].items():
        if v is None:novo[papel]=None;continue
        fator=.75 if v<media else .35
        fatores[papel]=fator
        novo[papel]=round(v+fator*(media-v),7)
        motivos[papel]=("Aumenta o apoio após confronto com o trecho" if v<media else
                        "Pondera a ressalva dos pares e mantém a evidência")+f" · fator {fator:.2f}"
    return {"apoio":novo,"motivos":motivos,"fatores":fatores}

def construir(revisor=revisar):
    g=StateGraph(Debate)
    g.add_node("ponderar",medir)
    g.add_node("revisar_posicoes",revisor)
    g.add_edge(START,"ponderar")
    g.add_conditional_edges("ponderar",lambda s:"revisar" if s["decisao"]=="reavaliar" else "fim",
                            {"revisar":"revisar_posicoes","fim":END})
    g.add_edge("revisar_posicoes","ponderar")
    return g.compile(name="consenso_ponderado")

PROTOCOLO=construir()

def debater(proposicao,fonte,apoio,motivos,*,evidencia,natureza="cadastro",limite=MAX_RODADAS,tolerancia=TOLERANCIA,consultar=None,comum=None):
    if not isinstance(limite,int) or not 1<=limite<=MAX_RODADAS or not 0<=tolerancia<=.1:raise ValueError("Confira limites.")
    if set(apoio)!=set(PESOS[natureza]) or any(x is not None and (not isfinite(x) or not 0<=x<=1) for x in apoio.values()):
        raise ValueError("Confira os papéis e o intervalo de apoio.")
    grafo=PROTOCOLO
    if consultar is not None:
        from .debate_36 import ajustar
        grafo=construir(lambda estado: ajustar(consultar,comum,estado))
    return grafo.invoke(dict(criterio=(comum or {}).get("criterio","presenca"),
        modo="autônomo" if consultar is not None else
                            ("reprodução controlada" if evidencia else "conferência documental"),
        modelos=dict(getattr(consultar,"modelos",{})),proposicao=proposicao,fonte=fonte,apoio=apoio,pesos=PESOS[natureza],
        motivos=motivos,abstencoes=[k for k,v in apoio.items() if v is None],evidencia=evidencia is True,
        tolerancia=tolerancia,limite=limite,rodadas=[]))

def campos(obj,caminho=()):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k=="valor_lido" and isinstance(v,str) and 3<=len(v.strip())<=180:
                yield ".".join(caminho[-2:]),str(obj.get("ano") or ""),v.strip()
            elif isinstance(v,(list,dict)) and len(caminho)<10:
                yield from campos(v,caminho+(str(k),))
    elif isinstance(obj,list):
        for v in obj:yield from campos(v,caminho)

def posicoes(pareceres,valor):
    """Ausência explícita e citação literal são posições. Silêncio não vale voto."""
    apoio,motivos={},{}
    for papel in PESOS["cadastro"]:
        p=pareceres.get(papel) or {}
        t=normal(p.get("resumo",""))
        cita=bool(re.search(r"(?<!\w)"+re.escape(normal(valor))+r"(?!\w)",t))
        nega=bool(re.search(r"\b(?:nao (?:informa|apresenta|exibe|contem|traz|consta|mostra)|sem) (?:o )?valor (?:declarado|do campo|registrado|informado)\b|\bvalor declarado (?:ausente|nao (?:consta|informado))\b",t))
        if cita==nega:
            apoio[papel]=None;motivos[papel]="Abstenção por posição ausente ou ambígua."
        else:
            apoio[papel]=float(cita)
            motivos[papel]="Cita o valor do campo." if cita else "Relata ausência do valor declarado."
    return apoio,motivos

def resolver(caso,pareceres,conflitos,*,consultar=None):
    from .controle_consenso import OrcamentoEsgotado
    medidor=getattr(consultar,"medidor",None)
    try:
        rel=_resolver(caso,pareceres,conflitos,consultar=consultar)
    except OrcamentoEsgotado as erro:
        rel=dict(tarefa=caso["task_id"],decisao="limite",motivo=str(erro),debates=[])
    if medidor:
        if not conflitos:
            rel.setdefault("criterio",medidor.opcoes["criterio"])
        rel["consumo"]=medidor.relatorio()
        if medidor.motivo:
            rel.update(decisao="limite",motivo=medidor.motivo)
            for debate in rel["debates"]:
                debate["decisao"]="limite"
    if rel["decisao"]=="sem divergência comparável":
        if rel["debates"] and rel["debates"][0].get("rodadas"):
            rel.update(situacao="acordo inicial",motivo="Posições ativas coincidentes na primeira medição.")
        else:
            rel.update(situacao="sem evidência elegível",motivo="Sem campo único vinculado ao ente, à origem e à leitura do turno.")
    elif rel["decisao"]=="abstenção":
        rel.update(situacao="pareceres insuficientes",motivo="Menos de dois participantes ativos.")
    else:rel["situacao"]=rel["decisao"]
    if rel.get("criterio")=="suficiencia" and rel.get("convergiu"):
        fase="após debate" if rel.get("houve_debate") else "na avaliação inicial"
        rel["situacao"]=f"convergência {fase} · "+rel["decisao"]
    return rel

def _resolver(caso,pareceres,conflitos,*,consultar=None):
    rel={"tarefa":caso["task_id"],"decisao":"sem divergência comparável","debates":[]}
    for par in conflitos:
        # Divergência entre documentos permanece com o árbitro, mesmo quando um papel pesa mais.
        a,b=par["a"],par["b"]
        votos={p:None for p in PESOS["cadastro"]}
        if a.get("autor") in votos and b.get("autor") in votos and a["autor"]!=b["autor"]:
            votos[a["autor"]]=1.;votos[b["autor"]]=0.
        fonte=a["fonte"]+" × "+b["fonte"]
        natureza="norma" if caso["fontes"][a["fonte"]].get("documento") else "cadastro"
        rel["debates"].append(debater("Comparar o mesmo recorte · "+a["assunto"],fonte,votos,
            {p:("Sem posição" if x is None else "Cita "+(a if x else b)["fonte"]) for p,x in votos.items()},
            evidencia=False,natureza=natureza))
    if conflitos:
        rel["decisao"]="arbitragem"
        return rel
    recortes=caso.get("campos_36",[])
    if len(recortes)!=1:
        if recortes:rel["decisao"]="abstenção · recortes múltiplos"
        return rel
    item=recortes[0]
    fonte=caso["fontes"].get(item["fonte"],{})
    prova=bool(item.get("ente") and normal(caso.get("ente") or "")==normal(item["ente"]) and
        item.get("ano") and fonte.get("leitura") and fonte["leitura"]==item["leitura"] and
        fonte.get("origem") and not fonte.get("so_pista") and not fonte["origem"].endswith("retorno do turno") and
        normal(item["valor"]) in normal(fonte.get("texto","")) and item["ano"] in fonte["texto"]+" "+fonte["origem"])
    if consultar is not None:
        # Não confundir, por exemplo, 10% com 110%, ou o exercício 2026 com 12026.
        prova=bool(prova and normal(fonte.get("ente") or "")==normal(item["ente"]) and
            re.search(r"(?<!\w)"+re.escape(normal(item["valor"]))+r"(?!\w)",normal(fonte["texto"])) and
            re.search(r"(?<!\d)"+re.escape(item["ano"])+r"(?!\d)",fonte["texto"]+" "+fonte["origem"]))
    pergunta="O campo "+item["campo"]+" registra o valor citado no exercício "+item["ano"]+"?"
    comum={}
    medidor=getattr(consultar,"medidor",None)
    avaliar=bool(medidor and medidor.opcoes.get("criterio")=="suficiencia")
    iniciais={}
    if consultar is None:
        if not caso.get("simulado"):
            raise ValueError("Um turno real exige o consultor dos especialistas.")
        votos,motivos=posicoes(pareceres,item["valor"])
        if not {0.,1.}.issubset(set(votos.values())):return rel
    else:
        from .debate_36 import iniciar
        # O campo deve pertencer à leitura correta. A suficiência admite documentos do mesmo caso.
        if not prova or fonte.get("documento") or fonte.get("papel")!="cadastro":
            sinais,_=posicoes(pareceres,item["valor"])
            if not {0.,1.}.issubset(set(sinais.values())):
                rel.update(decisao="abstenção · prova incompatível")
                return rel
            rel.update(decisao="revisão",motivo="Prova cadastral insuficiente ou incompatível.",
                       debates=[dict(proposicao=pergunta,fonte=item["fonte"],rodadas=[],
                            abstencoes=[],decisao="revisão",modo="verificação da prova")])
            return rel
        if len(pareceres)<2:
            if avaliar:
                rel.update(decisao="revisão",motivo="Menos de dois pareceres disponíveis para avaliar o pedido.")
            else:
                rel.update(decisao="abstenção")
            return rel
        texto=fonte["texto"]
        trecho=texto[:3600]
        comum=mascarar(dict(proposicao=pergunta,ente=item["ente"],ano=item["ano"],
                            valor=item["valor"],fonte=item["fonte"],origem=fonte["origem"],trecho=trecho))
        if avaliar:
            from .suficiencia_36 import contexto, finalizar
            comum=contexto(caso,item,comum)
            if comum is None:
                return dict(rel,decisao="revisão",motivo="Recorte ou pergunta incompletos para avaliação.")
            pergunta=comum["proposicao"]
        votos,motivos,falhas=iniciar(consultar,pareceres,comum,iniciais)
        if falhas:
            rel.update(decisao="revisão",debates=[dict(proposicao=pergunta,fonte=item["fonte"],
                modo="autônomo",falha={"rodada":1,"erros":falhas},posicoes_iniciais=votos,
                motivos=motivos,abstencoes=[k for k,v in votos.items() if v is None],
                decisao="revisão",rodadas=[],modelos=dict(getattr(consultar,"modelos",{})))])
            if avaliar:
                return finalizar(rel,rel["debates"][0],comum,iniciais,caso["pergunta"])
            return rel
    d=debater(pergunta,item["fonte"],votos,motivos,evidencia=prova,consultar=consultar,comum=comum,
        limite=consultar.medidor.opcoes["rodadas"] if getattr(consultar,"medidor",None) else MAX_RODADAS)
    d["leitura"]=item["leitura"]
    d["campo"]=item["campo"]
    d["ente"]=item["ente"]
    d["exercicio"]=item["ano"]
    if avaliar:
        return finalizar(rel,d,comum,iniciais,caso["pergunta"])
    rel.update(decisao=d["decisao"],debates=[d])
    if d["decisao"]=="confirmado":
        rel.update(valor=item["valor"],ano=item["ano"],origem=fonte["origem"])
    return rel

def resumo(rel):
    linhas=["Consenso ponderado · "+rel.get("situacao",rel["decisao"])]
    continuo=rel.get("criterio")=="suficiencia"
    if continuo:
        linhas.append("Critério · suficiência de 0 a 1 · mínimo 0,70 · tolerância 0,05")
    if rel.get("motivo"):linhas.append(rel["motivo"])
    if rel.get("politica_36")=="material":
        linhas.append("Documentos disponíveis no turno · "+(", ".join(rel["documentos_elegiveis"]) or "nenhum"))
        if "documentos_observados" in rel:
            linhas.append(f"Passagens normativas · {rel['documentos_observados']} observadas · {len(rel['documentos_elegiveis'])} elegíveis")
            for k,motivo in rel.get("documentos_excluidos",{}).items():
                linhas.append(f"{k} · excluída · {motivo}")
        if rel.get("recorte"):linhas.append("Recorte comum · "+" · ".join(rel["recorte"]))
        for agente,p in rel.get("posicoes",{}).items():
            linhas.append(f"{agente} · {p['posicao']} · {p['fonte']} · {p['motivo']}")
    if "consumo" in rel:
        c=rel["consumo"]
        def dado(v):return "indisponível" if v is None else str(v)
        linhas.append(f"Invocações do consenso · {c['chamadas']} · tokens {dado(c['tokens'])} · USD estimado {dado(c['usd_estimado'])}")
        for x in c["medicoes"]:
            linhas.append(f"Rodada {x['rodada']} · {x['agente']} · {x['modelo']} · entrada {dado(x['entrada'])} · saída {dado(x['saida'])} · {x['ms']} ms · {x['estado']}")
    for d in rel["debates"]:
        linhas.append(d["proposicao"]+" · "+d["fonte"])
        linhas.append(f"Modo · {d.get('modo','histórico')} · decisão · {d.get('decisao',rel['decisao'])}")
        if continuo and d.get("avaliacoes_iniciais") is not None:
            for papel,item in d["avaliacoes_iniciais"].items():
                linhas.append(f"  {papel} · fontes {item['fontes']} · exige norma {item['exige_norma']}")
            if d.get("abstencoes"):linhas.append("Abstenções · "+", ".join(d["abstencoes"]))
        if d.get("falha"):linhas.append("Rodada retida · "+str(d["falha"]["rodada"]))
        for r in d["rodadas"]:
            linhas.append(f"Rodada {r['rodada']} · apoio {r['media']:.3f} · dispersão {r['dispersao']:.3f}")
            if continuo:
                for papel,nota in r["apoio"].items():
                    valor="abstenção" if nota is None else f"{nota:.4f}"
                    linhas.append(f"  {papel} · nota {valor} · peso {r['pesos'].get(papel,0):.2%}")
                    if r["rodada"]==1:linhas.append("    "+r["justificativas"][papel])
            for papel,fator in r.get("fatores",{}).items():
                linhas.append(f"  {papel} · fator {fator:.3f} · par {r.get('pares',{}).get(papel,'ensaio')} · {r['justificativas'][papel]}")
    return linhas

