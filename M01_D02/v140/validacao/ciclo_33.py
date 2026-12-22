"""Aula 6. Verificação documental de um incidente e demonstração didática separada."""
from datetime import datetime
from pathlib import Path
import json,re
from .dataset_33 import CASOS,validar
from .recuperacao_33 import carregar,LOTE_108,LOTE_109
from .. import avaliacao_33 as av

def _turnos(base,lote,caso,versao):
    r=caso[versao]
    ids=[*r["contexto_ids"],r["trace_id"]]
    if len(ids)!=2 or len(set(ids))!=2:raise ValueError("Confira os dois turnos do caso.")
    pasta=Path(base).parent/lote["versao"]/"logs"
    traces=[json.loads((pasta/f"trace32_{uid}.json").read_text(encoding="utf-8")) for uid in ids]
    for i,t in enumerate(traces):
        if (t["trace_id"]!=ids[i] or t["thread_id"]!=r["thread_id"] or t["turno"]!=i+1
            or not t["local"] or t["conversa_id"]!=traces[0]["conversa_id"]
            or t["quantidade"]!=len(set(t["ids"]))):
            raise ValueError("Rastreamento inconsistente. Confira versão e turno.")
    t=traces[-1]
    ferramentas=[s["nome"] for s in sorted(t["spans"],key=lambda s:s["inicio"]) if s["tipo"]=="tool"]
    if t["run_id"]!=r["run_id"] or ferramentas!=r["sinais"]["tools"]:
        raise ValueError("A trajetória salva pertence a outra execução.")
    return dict(turnos=ids,pedido=t["pedido"],estados=[x["estado"] for x in traces],
        confirmacoes_sdk=[x["remoto"] for x in traces],registros=sum(x["quantidade"] for x in traces),
        ferramentas=ferramentas,nota=r["metricas"].get("resposta"),justificativa=r.get("nota",{}).get("rationale"),
        nota_reutilizada=r.get("nota_reutilizada",False),tempo_s=r["duracao_s"],tokens=r["sinais"]["tokens"])

def sinal_sem_gabarito(resultado):
    """Monitor determinístico para releitura. Considera a resposta e as ferramentas, sem gabarito."""
    final=resultado.get("final") or {}
    texto=final.get("resposta","")
    leituras=resultado.get("sinais",{}).get("vetorial",[])
    prova=bool(final.get("fontes")) and any(x.get("revalidado") and x.get("artigo")
          and x.get("selecionados")==1 for x in leituras)
    ressalva=bool(re.search("evidência insuficiente|não encontrei evidência suficiente|nenhuma leitura confirmou",
                         " ".join([texto,*final.get("limitacoes",[])]),re.I))
    alerta=bool(prova and ressalva and "«" in texto)
    return dict(revisar=alerta,tag="ressalva com passagem recuperada" if alerta else "sem esse sinal",
        rationale="Há uma citação revalidada junto da alegação de insuficiência. A suficiência exige revisão." if alerta
        else "Não houve contradição desse tipo. A exatidão é avaliada separadamente.")

def _caso(lote):
    pares=[(d,r) for d,r in zip(lote["dataset"],lote["resultados"]) if d["id"]==r["id"]=="DS-05"]
    if len(pares)!=1:raise ValueError("O caso dirigido precisa ser único.")
    return pares[0]

def conferir(base):
    anterior=carregar(base,"v108",LOTE_108)
    posterior=carregar(base,"v109",LOTE_109)
    if datetime.fromisoformat(anterior["fim"])>=datetime.fromisoformat(posterior["inicio"]):
        raise ValueError("Sequência temporal inválida.")
    ref,antes=_caso(anterior)
    outra,depois=_caso(posterior)
    catalogo=validar(CASOS+av.ler(base,"promovidos"))
    candidatos=[d for d in catalogo if (d["question"],d["conversation"])==(ref["question"],ref["conversation"])]
    if ref!=outra or candidatos!=[ref]:raise ValueError("Confira a referência e a unicidade no dataset.")
    if any(anterior["config"][k]!=posterior["config"][k] for k in ("modelos","perfil","base","juiz","par")):
        raise ValueError("A configuração dos experimentos mudou.")
    literal=ref["reference_answer"].split("«")[1].split("»")[0]
    fases={}
    for lote,linha in ((anterior,antes),(posterior,depois)):
        etapa=dict(lote=lote["id"],inicio=lote["inicio"],fim=lote["fim"],comparacao=linha["status"],
                   preferencia=linha["pairwise"]["vencedor"])
        for v in "AB":
            r=linha[v]
            alvo=_turnos(base,lote,linha,v)
            s=r["sinais"]
            vet=s.get("vetorial",[])
            alvo.update(monitor_reaplicado=sinal_sem_gabarito(r),
                literal=r["final"]["resposta"].strip()=="«"+literal+"» [1]",
                fonte=len(r["final"]["fontes"])==1 and "lc-932-2017-10-03.md, trecho 20" in r["final"]["fontes"][0],
                contexto=bool(len(vet)==1 and vet[0].get("escopo")=="DF" and vet[0].get("revalidado")
                    and vet[0].get("artigo") and vet[0].get("selecionados")==1),
                trajeto=all(r["metricas"].get(k) for k in ("rota","equipes","primeiro","any_order","in_order","exact_match")),
                prova_literal=any(literal in t for t in (r.get("prova") or {}).get("trechos",[])))
            etapa[v]=alvo
        fases[lote["versao"]]=etapa
    if len({i for p in fases.values() for v in "AB" for i in p[v]["turnos"]})!=8:
        raise ValueError("Os registros das variantes não são independentes.")
    erro=fases["v108"]["B"]
    def passou(v):
        x=fases["v109"][v]
        return x["nota"]==1 and x["estados"][-1]=="aprovada" and all(x[k] for k in
            ("literal","fonte","contexto","trajeto","prova_literal")) and not x["monitor_reaplicado"]["revisar"]
    ok=erro["nota"]==0 and not erro["literal"] and all(passou(v) for v in "AB")
    return dict(ambiente="Colab · experimento dirigido",caso=ref["id"],incidente=erro["turnos"][-1],
        referencia=ref["reference_answer"],origem="Releitura documental de duas execuções anteriores à v110",
        dataset="DS-05 já existente e reutilizado",total_casos=len(catalogo),retorno_automatico=erro["justificativa"],
        fases=fases,resultado="correção verificada" if ok else "revisão necessária",
        ressalva="O primeiro turno de B foi parcial nas duas versões. A nota cobre a continuação.",
        producao_comprovada=False)

def demonstrar(base):
    """Percurso didático. O único comentário é construído aqui e não sai do laboratório."""
    doc=conferir(base)
    x=doc["fases"]["v108"]["B"]
    if not x["monitor_reaplicado"]["revisar"]:raise ValueError("Sem o sinal esperado para esta demonstração.")
    return dict(tipo="SIMULAÇÃO DIDÁTICA · feedback fictício",ambiente="Colab",caso=doc["caso"],
        etapas=[
         dict(etapa="1 · detecção em releitura",trace=doc["incidente"],alerta=x["monitor_reaplicado"]["tag"]),
         dict(etapa="2 · exemplo fictício",score=0,simulado=True,
              comentario="O texto informa que falta evidência, mas apresenta uma citação incompleta. Confira a transcrição."),
         dict(etapa="3 · revisão documental",acao="Comparar trecho e fonte com a referência já curada.",referencia=doc["referencia"]),
         dict(etapa="4 · conjunto de regressão",acao=doc["dataset"],inclusoes=0),
         dict(etapa="5 · correção e reteste arquivado",acao="Delimitar a base no artigo revalidado e manter a fonte.",
              trace=doc["fases"]["v109"]["B"]["turnos"][-1],resultado=doc["resultado"])],
        limite="Simulação retrospectiva. O comentário não originou o reteste e não é um parecer humano.",
        producao_comprovada=False)

def mostrar(base,simular=False,salvar=False):
    doc=conferir(base)
    for version,f in doc["fases"].items():
        for v in "AB":
            x=f[v]
            print(version,v,"· contexto e pergunta",x["estados"],"· nota",x["nota"],
                  "· citação literal",x["literal"],"· fonte",x["fonte"],"· sinal",x["monitor_reaplicado"]["tag"])
    print(doc["caso"],"·",doc["resultado"],"·",doc["dataset"])
    print(doc["ressalva"])
    if salvar:print(av.salvar(base,"releituras",doc))
    if simular:
        didatica=demonstrar(base)
        print(didatica["tipo"])
        for passo in didatica["etapas"]:print(passo)
        print(didatica["limite"])
        if salvar:print(av.salvar(base,"simulacoes",didatica))
    return doc

