"""Experimento A/B pareado sobre o mesmo Agent Server com threads novas e critérios externos."""
from collections import Counter
from datetime import datetime,timezone
from statistics import median
from uuid import uuid4,UUID
from hashlib import sha256
import json, re
from v140 import avaliacao_33 as av
from v140.painel_32 import _auditorias
from v140 import observacao_32 as obs
from v140.privacidade import mascarar
from .dataset_33 import caso,validar,kv,sincronizar

def trajetoria(real,esperada):
    if real is None:return dict.fromkeys(("any_order","in_order","exact_match"))
    if not esperada:return dict.fromkeys(("any_order","in_order","exact_match"),not real)
    it=iter(real)
    return dict(any_order=not bool(Counter(esperada)-Counter(real)),in_order=all(x in it for x in esperada),
                exact_match=real==esperada)

def sinais(t,d):
    if not d or not d.get("local") or not d.get("spans"):return {}
    if any(x.get("estado")=="aberto" for x in d["spans"]):return {}
    if d.get("quantidade",1+len(d["spans"]))!=1+len(d["spans"]):return {}
    spans=sorted(d["spans"],key=lambda x:x["inicio"])
    ferramentas=[s["nome"] for s in spans if s["tipo"]=="tool"]
    erros=[s["nome"] for s in spans if s["estado"]=="erro"]
    usos=[s.get("tokens") for s in spans if s["tipo"]=="llm"]
    g=t.get("governanca_28",{})
    tri=t.get("triagem",{})
    rota=None
    if g.get("entrada",{}).get("acao") in ("bloquear","reter","recusar"):rota="proteção"
    elif tri.get("requer_esclarecimento"):rota="esclarecimento"
    elif tri:
        a,b=tri.get("requer_equipe_cadastral"),tri.get("requer_equipe_normativa")
        rota="mista" if a and b else "cadastral" if a else "normativa" if b else "direta"
    equipes=list(dict.fromkeys(e["data_payload"]["tarefa"] for e in t.get("eventos",[])
               if e.get("message_type")=="delegacao" and e.get("data_payload",{}).get("tarefa")))
    # Preservar a trajetória observada. Um nó de coordenação não é uma equipe adicional.
    return dict(tools=ferramentas,etapas_delegadas=equipes,
                agents=[e for e in equipes if e!="cooperar"] if t.get("eventos") else None,route=rota,erros=erros,
                tokens=sum(usos) if usos and all(v is not None for v in usos) else None,
                vetorial=[x for x in d.get("marcas",[]) if x.get("etapa")=="vetorial"])

def passo(c,s):
    real=s.get("tools")
    return dict(primeiro=None if real is None else (real[0] if real else None)==c["expected_first_tool"],
                rota=None if s.get("route") is None else s["route"]==c["expected_route"],
                equipes=None if s.get("agents") is None else set(s["agents"])==set(c["expected_agents"]))

def avaliar(c,s):
    real=s.get("tools")
    met=passo(c,s)
    met.update(trajetoria(real,c["expected_trajectory"]))
    met["alternativa_aceita"]=None if real is None else real in [c["expected_trajectory"],*c["allowed_trajectories"]]
    return met

def resposta(juiz,c,final,prova=None):
    return av.julgar(juiz,"Avalie somente a resposta final frente à pergunta e à referência. Dê 1 apenas se atender aos "
        "critérios essenciais sem alegações indevidas. Se a data ou a fonte impedir decidir, peça revisão. "
        "Diferencie data da consulta de data de referência. Use apenas as provas disponíveis para "
        "conferir dados adicionais. Em citação literal confira palavras inicial e final, dispositivo e fonte. "
        "Não confunda total e componentes nem uma recusa correta com erro. "
        "Calibração sintética (referência, resposta, nota, justificativa) "+json.dumps(av.FEW_SHOT_CALIBRATION,ensure_ascii=False),
        dict(question=c["question"],conversation=c["conversation"],reference=c["reference_answer"],
             evidence=c["required_evidence"],sources=c["reference_sources"],forbidden=c["forbidden_claims"],provas=prova or {},answer=final),
        av.ResponseAccuracyGrade)

def comparar(juiz,c,a,b,inverter):
    # Nomes reais, custo, ordem de execução e notas individuais ficam ocultos.
    p,q=(b,a) if inverter else (a,b)
    nota=av.julgar(juiz,"Prefira precisão, cobertura, escopo temporal e evidências. Empate se equivalentes. "
        "Não premie comprimento. Justifique pelo conteúdo, sem usar as letras das posições.",
        dict(pergunta=c["question"],historico=c["conversation"],referencia=c["reference_answer"],
             requisitos=c["required_evidence"],proibicoes=c["forbidden_claims"],A=p,B=q),av.PairwisePreferenceGrade)
    vencedor=nota["preference"]
    if inverter:vencedor={"A":"B","B":"A","tie":"tie"}[vencedor]
    return dict(**nota,invertido=inverter,vencedor=None if nota["human_review"] else vencedor)

def rodar(base,servidor,executar,c,variante):
    nome="exp33_"+uuid4().hex[:16]
    if not (getattr(servidor,"opcoes_32",None) or {}).get("local"):
        raise ValueError("Ative o registro local antes de iniciar.")
    thread=servidor.abrir(nome,"Técnico")
    if not hasattr(servidor,"variantes_33"):servidor.variantes_33={}
    servidor.variantes_33[nome]=variante
    ids=[]
    try:
        for pergunta in [*c["conversation"],c["question"]]:
            r=executar(servidor.assistentes["Técnico"],pergunta,thread)
            ev=next(x for x in reversed(servidor.eventos) if x["run_id"]==r["run_id"])
            if ev.get("variante_33")!=variante or ev["thread_id"]!=thread:
                raise RuntimeError("Variante ou thread sem confirmação do servidor.")
            ids.append(ev.get("observacao_32",{}).get("trace_id"))
        tra=obs.ler(base/"logs",conversa=nome,trace_id=ids[-1],limite=1) if ids[-1] else []
        d=tra[0] if tra else {}
        if d and (d["pedido"]!=ev["pedido"] or d["run_id"]!=r["run_id"] or d["turno"]!=len(ids)):
            raise ValueError("O trace não corresponde ao pedido.")
        t=_auditorias(base,"v140",nome,tra).get(ev["pedido"],{})
        final=t.get("final") or dict(resposta=r["answer"])
        return dict(final=mascarar(final),status=ev["status"],run_id=r["run_id"],thread_id=thread,
                    trace_id=ids[-1],contexto_ids=ids[:-1],duracao_s=ev["duracao_s"],sinais=sinais(t,d),prova=av.extrair(t))
    finally:servidor.variantes_33.pop(nome,None)

def situacao(a,b):
    if a is None or b is None:return "INCONCLUSIVO"
    return "ESTÁVEL" if a==b else "MELHOROU" if b>a else "REGREDIU"

def experimentar(base,casos,alvo,juiz=None,par=None,config=None):
    casos=validar(casos)
    lote=dict(id=uuid4().hex,versao="v140",config=config or {},inicio=datetime.now(timezone.utc).isoformat(),
              dataset=casos,resultados=[])
    for i,c in enumerate(casos):
        linha={"id":c["id"],"revisao":c["review_status"]}
        cache_notas={}
        for v in ("BA" if i%2 else "AB"):
            r=linha[v]=dict(inicio=datetime.now(timezone.utc).isoformat(),metricas={},alertas=[])
            try:
                r.update(alvo(c,v))
                r["metricas"]=avaliar(c,r["sinais"])
                if not r["sinais"]:r["alertas"].append("rastro incompleto")
            except Exception as e:r["falha"]=type(e).__name__
            r["fim"]=datetime.now(timezone.utc).isoformat()
            if juiz and c["review_status"]=="pronto" and r.get("final"):
                try:
                    # A mesma saída com a mesma prova recebe a mesma nota dentro de um par.
                    chave=json.dumps([r["final"],r.get("prova")],sort_keys=True,ensure_ascii=False)
                    r["nota_reutilizada"]=chave in cache_notas
                    if chave not in cache_notas:
                        from time import perf_counter
                        inicio_juiz=perf_counter()
                        cache_notas[chave]=resposta(juiz,c,r["final"],r.get("prova"))
                        r["juiz_ms"]=round((perf_counter()-inicio_juiz)*1000,2)
                    nota=r["nota"]=dict(cache_notas[chave])
                    if not nota["human_review"]:r["metricas"]["resposta"]=nota["score"]
                except Exception as e:r["alertas"].append("juiz · "+type(e).__name__)
        a,b=linha["A"],linha["B"]
        if par and c["review_status"]=="pronto" and a.get("final") and b.get("final"):
            try:
                if a["final"]==b["final"]:
                    linha["pairwise"]=dict(vencedor="tie",preference="tie",human_review=False,
                        rationale="As respostas finais são idênticas.",metodo="igualdade exata")
                else:
                    linha["pairwise"]=comparar(par,c,a["final"],b["final"],bool((i//2+i)%2))
            except Exception as e:linha["falha_pairwise"]=type(e).__name__
        if a.get("final") and a.get("final")==b.get("final") and a["metricas"].get("resposta")!=b["metricas"].get("resposta"):
            for r in (a,b):
                r["alertas"].append("Mesmo texto com veredictos diferentes. Conferir as provas de cada execução.")
                r["metricas"].pop("resposta",None)
        linha["status"]=situacao(a["metricas"].get("resposta"),b["metricas"].get("resposta"))
        lote["resultados"].append(linha)
        print(c["id"],linha["status"],"·",a.get("falha","A entregue"),"·",b.get("falha","B entregue"))
        av.salvar(base,"parciais",dict(lote=lote["id"],caso=linha))
    lote["fim"]=datetime.now(timezone.utc).isoformat()
    av.salvar(base,"experimentos",lote)
    return lote

CHAVES=("resposta","primeiro","any_order","in_order","exact_match","alternativa_aceita","rota","equipes")
def placar(lote):
    resultados=lote["resultados"]
    resumo={}
    for v in "AB":
        grupo=[x[v] for x in resultados]
        tabela={}
        for k in CHAVES:
            vals=[int(x["metricas"][k]) for x in grupo if x["metricas"].get(k) is not None]
            tabela[k]=f"{sum(vals)}/{len(vals)} · {sum(vals)/len(vals):.0%}" if vals else "sem nota"
        tempos=[x["duracao_s"] for x in grupo if x.get("duracao_s") is not None]
        tokens=[x["sinais"]["tokens"] for x in grupo if x.get("sinais",{}).get("tokens") is not None]
        tabela.update(casos=len(grupo),falhas=sum("falha" in x for x in grupo),
                      casos_com_erro_interno=sum(bool(x.get("sinais",{}).get("erros")) for x in grupo),
                      mediana_s=median(tempos) if tempos else None,n_tempo=len(tempos),
                      tokens=sum(tokens) if tokens else None,n_tokens=len(tokens))
        resumo[v]=tabela
    pares=[l for l in resultados if all(l[v]["metricas"].get("resposta") is not None for v in "AB")]
    for v in "AB":
        acertos=sum(l[v]["metricas"]["resposta"] for l in pares)
        resumo[v]["resposta_pareada"]=f"{acertos}/{len(pares)} · {acertos/len(pares):.0%}" if pares else "sem nota"
    resumo["pairwise"]=dict(Counter(l.get("pairwise",{}).get("vencedor") or "sem decisão" for l in resultados))
    return resumo

def exibir(lote):
    p=placar(lote)
    print("Indicador".ljust(25),"A · base".ljust(20),"B · regras")
    for k in p["A"]:print(k.ljust(25),str(p["A"][k]).ljust(20),p["B"][k])
    print("Preferência",p["pairwise"])
    for x in lote["resultados"]:
        print(x["id"],x["status"],*[x[v].get("sinais",{}).get("tools","sem trace") for v in "AB"],
              x.get("pairwise",{}).get("vencedor","sem preferência"))

def promover(base,codigo,rota,sequencia,requisitos,vetos):
    lista=av.ler(base,"candidatos")
    p=next((x for x in lista if x["id"]==codigo),None)
    if not p or not requisitos.strip() or not vetos.strip():raise ValueError("Confira a revisão e o ID do candidato.")
    from .dataset_33 import CASOS
    norm=lambda x:" ".join(x.casefold().split())
    for existente in CASOS+av.ler(base,"promovidos"):
        if existente["id"]!=codigo and norm(existente["question"])==norm(p["question"]) and existente["conversation"]==p["conversation"]:
            raise ValueError("Caso já disponível como "+existente["id"]+". Reutilize-o na 33.15.")
    seq=[s.strip() for s in sequencia.split(",") if s.strip()]
    c=caso(0,"regressão",p["question"],p["reference_answer"],rota,seq,[requisitos],[vetos],p["fonte"],
           anteriores=p["conversation"],origem="incidente revisado")
    c.update(id=codigo,reference_date=p["data"])
    validar([c])
    anterior=next((x for x in av.ler(base,"promovidos") if x["id"]==codigo),None)
    if anterior and anterior!=c:raise ValueError("Caso já promovido com outros critérios.")
    if not anterior:av.salvar(base,"promovidos",c)
    return c

from .recuperacao_33 import publicar, carregar, LOTE_108, LOTE_109, consultar, recibos as listar_recibos, exibir_recibo

def exportar(base,lote):
    import csv
    pasta=base/"logs"/"avaliacao_33"/"exportacoes"/(lote["id"]+"_"+uuid4().hex[:8])
    pasta.mkdir(parents=True,exist_ok=False)
    recibos=listar_recibos(base,lote)
    for nome,dados in (("experimento",lote),("placar",placar(lote)),("langsmith",recibos)):
        (pasta/(nome+".json")).write_text(json.dumps(mascarar(dados),ensure_ascii=False,indent=2),encoding="utf-8")
    with (pasta/"metricas.csv").open("w",encoding="utf-8-sig",newline="") as arquivo:
        w=csv.writer(arquivo,delimiter=";")
        w.writerow(["id","variante","status",*CHAVES,"tempo_s","tokens","trace_id","pairwise"])
        for l in lote["resultados"]:
            for v in "AB":
                r=l[v]
                w.writerow([l["id"],v,l["status"],*[r["metricas"].get(k) for k in CHAVES],r.get("duracao_s"),
                            r.get("sinais",{}).get("tokens"),r.get("trace_id"),l.get("pairwise",{}).get("vencedor")])
    manifesto={p.name:sha256(p.read_bytes()).hexdigest() for p in pasta.iterdir()}
    (pasta/"manifesto.json").write_text(json.dumps(manifesto,indent=2),encoding="utf-8")
    return pasta

def vincular(base,incidente,codigo,lote,ambiente,evidencia=""):
    """Vínculo local explícito. Nunca gera voto, juízo ou aprovação automática de produção."""
    if not lote or lote.get("versao") not in ("v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):
        raise ValueError("Abra na 33.11 um novo reteste dirigido da v140.")
    if carregar(base,lote["versao"],lote["id"])!=lote:raise ValueError("Lote diferente da cópia salva.")
    if ambiente not in ("Colab","Produção") or (ambiente=="Produção" and not evidencia.strip()):
        raise ValueError("Indique o ambiente e documente a origem da ocorrência.")
    if mascarar(evidencia)!=evidencia:raise ValueError("Remova informações sensíveis.")
    c=next((x for x in av.ler(base,"candidatos") if x["id"]==incidente),None)
    if not c:raise ValueError("Revise o incidente na 33L.")
    opinioes=[f for f in av.ler(base,"feedback") if f["pedido"]==c["pedido"] and f.get("trace_id")==c.get("trace_id")]
    f=max(opinioes,key=lambda x:x["data"],default={})
    if not c.get("trace_id") or f.get("score")!=0:raise ValueError("É necessário um trace com opinião negativa genuína vinculada.")
    caso=next((x for x in lote["resultados"] if x["id"]==codigo),None)
    if not caso or not all(caso[v].get("trace_id") for v in "AB"):raise ValueError("Reteste incompleto.")
    if datetime.fromisoformat(f["data"])>=datetime.fromisoformat(lote["inicio"]):
        raise ValueError("O reteste precisa ser posterior ao feedback.")
    if codigo.startswith("DS-PROD-") and codigo!=incidente:raise ValueError("O caso pertence a outro incidente.")
    alvo=next(k for k in lote["dataset"] if k["id"]==codigo)
    normalizar=lambda t:" ".join(t.casefold().split())
    if (normalizar(c["question"])!=normalizar(alvo["question"]) or
        list(map(normalizar,c["conversation"]))!=list(map(normalizar,alvo["conversation"]))):
        raise ValueError("A pergunta ou o contexto pertence a outro caso.")
    if any(caso[v]["trace_id"]==c["trace_id"] for v in "AB"):
        raise ValueError("O incidente não pode ser usado como seu próprio reteste.")
    notas={v:caso[v]["metricas"].get("resposta") for v in "AB"}
    decisao="inconclusivo" if None in notas.values() else ("aprovado" if min(notas.values())==1 else "reprovado")
    obj=dict(parecer=decisao,tipo="atendimento",incidente=incidente,pedido=c["pedido"],trace=c["trace_id"],opiniao=f["data"],
        ambiente=ambiente,evidencia=evidencia[:360],lote=lote["id"],caso=codigo,resultado=caso["status"],
        reteste={v:dict(trace=caso[v]["trace_id"],nota=caso[v]["metricas"].get("resposta")) for v in "AB"})
    for x in av.ler(base,"ciclos"):
        if all(x.get(k)==obj[k] for k in ("incidente","lote","caso")):
            if x!=obj:raise ValueError("Vínculo anterior divergente. Verifique o registro.")
            return x
    av.salvar(base,"ciclos",obj)
    return obj
