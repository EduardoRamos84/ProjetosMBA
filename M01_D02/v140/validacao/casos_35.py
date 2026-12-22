"""Bloco 35 · controles separados do pacote de atendimento. Sem consultas na importação."""
import ast
from collections import Counter
from itertools import product
import json
from pathlib import Path
from v140.routing_35 import ACOES, RECURSOS, RoutingIntent, Plano35, CAPABILITY_GRAPH, decidir

BASE=Path(__file__).resolve().parents[1]

def rodadas():
    nb=json.loads(next(BASE.glob("M01_D02_Agente_*.ipynb")).read_text(encoding="utf-8"))
    s=next("".join(c["source"]) for c in nb["cells"] if c.get("id")=="b21g-codigo")
    no=next(n for n in ast.parse(s).body if isinstance(n,ast.Assign)
            and getattr(n.targets[0],"id","")=="RODADAS_70")
    lista=ast.literal_eval(no.value)
    if list(map(len,lista))!=[11,3,6,8,6,7,7,9]:
        raise ValueError("Reexaminar as oito rodadas da 21G.")
    return lista

def intencao(a,r,**campos):
    d=dict.fromkeys(RoutingIntent.model_fields)
    d.update(action=a,resource=r,filter_topic="Tema ilustrativo",is_follow_up=False,
             tipo_calculo="soma_custeio" if a=="calcular" else None)
    d.update(campos)
    return RoutingIntent.model_validate(d)

def verificar_matriz():
    resultados=Counter()
    for a,r in product(ACOES,RECURSOS):
        plano=Plano35(intents=[intencao(a,r)],pendencia="nenhuma")
        d=decidir(plano)
        esperado=a not in ("alterar","excluir","calcular") or (a=="calcular" and
                   r in ("declaracao_previdenciaria","dados_financeiros"))
        if (d["status"]=="autorizado")!=esperado:
            raise ValueError((a,r))
        resultados[d["pares"][0]["destino"]]+=1
    if resultados!=Counter({"C":47,"C★":2,"N":25,"S":13,"C+N":12,"N+T":2,"CO":9,"—":34}):
        raise ValueError(resultados)
    return dict(resultados)

# Classificação de referência revisável, fornecida exclusivamente ao ensaio.
# O primeiro número é o índice da ação, o segundo o índice do recurso. Base zero.
REFERENCIAS=[
    ["1.2","9.2","1.2","2.4","6.5","2.4","5.2+5.5","3.5+6.10","3.5","0.9","6.9"],
    ["1.1","1.1","0.9"],
    ["1.1","1.1","1.1","6.4","0.9","0.9"],
    ["1.1","1.7","2.4","1.2","1.2","1.2","2.4","1.1"],
    ["1.1","1.7","2.4","1.3","1.1","2.4"],
    ["5.6","3.5","2.4","3.5","1.2","1.2","2.4"],
    ["2.4","7.6","5.6","7.6","7.4","7.6","referencia"],
    ["7.4","7.6","ente","1.4","7.4","7.6","5.6","5.6","7.6"]]

def referencias():
    for r,perguntas in enumerate(rodadas(),1):
        for t,(pergunta,chave) in enumerate(zip(perguntas,REFERENCIAS[r-1],strict=True),1):
            intents=[]
            if chave not in ("referencia","ente"):
                for par in chave.split("+"):
                    a,b=map(int,par.split("."))
                    intents.append(intencao(ACOES[a],RECURSOS[b],filter_topic=pergunta))
            plano=Plano35(intents=intents,pendencia="nenhuma" if intents else chave)
            yield r,t,pergunta,plano

def cobertura():
    return [{"rodada":r,"turno":t,"pedido":q,**decidir(p)} for r,t,q,p in referencias()]

