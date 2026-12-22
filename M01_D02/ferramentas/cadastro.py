"""Consulta local real ao CADPREV. As regras de escopo não chamam um modelo."""
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import TypedDict
import csv
import re
from uuid import uuid4
from langgraph.graph import START, END, StateGraph
from v140 import agenttool_40, bases_cadastrais as bases, governanca as gov
from compartilhado.ferramentas.cadprev import leitura_csv_cadprev as leitura

DATA_REGIME = date(2026, 12, 4)
REGIMES = bases.BASE / DATA_REGIME.isoformat() / "2-Regime Entes Federativos.csv"


def normal(s):
    return re.sub(r"[^a-z0-9]+", " ", bases.chave(s)).strip()


@lru_cache(maxsize=1)
def indice():
    d = {}
    with REGIMES.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f,delimiter=";"):
            m,uf = row['ENTE'],row['UF']
            item = dict(municipio=m,uf=uf,cnpj=row['CNPJ'],regime=row['REGIME'])
            d.setdefault(normal(m),[]).append(item)
            if uf == "DF":
                for alias in ("df","distrito federal"):
                    d.setdefault(alias,[]).append(item)
    return d


def localizar(s):
    palavras=s.split()
    alvos=[]
    i=0
    while i<len(palavras):
        for j in range(min(len(palavras),i+10),i,-1):
            label=' '.join(palavras[i:j])
            if label not in indice():
                continue
            opts=indice()[label]
            if j<len(palavras) and palavras[j].upper() in UFS:
                uf=palavras[j].upper()
                opts=[v for v in opts if v['uf']==uf]
                j+=1
                if not opts:
                    return None, "O nome e a UF não coincidem no cadastro. Confira o ente informado."
            if len(opts)>1:
                return None, "Há mais de um ente com esse nome. Informe a UF entre "+", ".join(sorted(set(r["uf"] for r in opts)))+"."
            alvos.append(opts[0])
            i=j
            break
        else:
            i+=1
    if len({x["cnpj"] for x in alvos})>1:
        return None, "Esta consulta local examina um ente por vez. Qual deles deseja consultar primeiro?"
    return (alvos[0] if alvos else None),None


UFS=set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())


def assuntos(s):
    planos=[]
    for trecho,tema in [
        (r"\bcnpj\b","cnpj"),(r"\b(?:crp|certificado de regularidade)\b","crp"),
        (r"\bhistorico\b|\bdesde quando\b","historico"),
        (r"\bregime\b|\b(?:tem|possui|e um) rpps\b","regime"),
        (r"segregacao|segregada","segregacao"),
        (r"taxa (?:de )?adm|taxa administrativa","taxa"),
        (r"patronal|patronais|do ente|custeio","Ente"),
        (r"aposentad","Aposentados"),(r"pensionista","Pensionistas"),
        (r"\bativos?\b|servidor","Ativos")]:
        if re.search(trecho,s):
            planos.append(tema)
    if not planos and re.search(r"aliquot|contribuic|draa",s):
        planos.append("Todas")
    if 'historico' in planos and 'regime' in planos:
        planos.remove('regime')
    return planos


class Estado(TypedDict, total=False):
    texto:str
    memoria:dict
    avisos:list
    alvo:dict
    ano:int
    temas:list
    resultado:dict
    passos:list


def resposta(msg,status="parcial",fontes=None,limites=None):
    return {'status':status,'final':{'resposta':msg,'fontes':fontes or [],'limitacoes':limites or []}}


def distribuir(e):
    texto=e["texto"].strip()
    p=gov.entrada([texto])
    if p.acao!='permitir' or gov.mascarar(texto)!=texto:
        return {'resultado':resposta('O controle de entrada interrompeu a consulta. Use uma pergunta sobre o cadastro público de um ente, sem dados pessoais ou credenciais.','retida'),
                'passos':['Proteção de entrada · sem delegação']}
    s=normal(texto)
    alvo,pendencia=localizar(s)
    indicado=alvo
    ant=e.get('memoria') or {}
    temas=assuntos(s)
    ano=re.findall(r"\b(?:19|20)\d{2}\b",s)
    legal=bool(re.search(r'\b(lei|leis|fundamento|norma|normas|vigencia|vigente|artigo|art|legislacao|legal|divergencia|decreto|lc)\b',s))
    if pendencia:
        return {'resultado':resposta(pendencia)}
    if len(set(ano))>1:
        return {'resultado':resposta("Informe apenas um exercício por consulta local.")}
    if not alvo and ant.get("alvo") and not re.search(r"\b(?:em|de|do|da) [a-z]+ (?:sp|mg|go|rj|rs|sc|pr|ba)\b",s):
        if re.match(r"^(e |qual |quanto |essa |esse |neste |nesse |a |o |dos |das |para |no mesmo |tem |em [12]\d{3})",s) and not re.search(r"\b(?:de|em) [a-z]+(?: [a-z]+){0,4}$",s.replace('de administracao','taxa').replace('de massa','massa')):
            alvo=ant["alvo"]
    if not temas and not legal and (indicado or ano) and ant.get("temas"):
        # Só repete o assunto anterior se a nova pergunta abreviar o ente ou o ano.
        restos=s
        if indicado:
            nomes=[normal(indicado['municipio'])]
            if indicado['uf']=='DF':
                nomes+=['distrito federal','df','brasilia']
            for nome in nomes:
                restos=re.sub(r"\b"+re.escape(nome)+r"\b"," ",restos)
            restos=re.sub(r"\b"+normal(indicado['uf'])+r"\b"," ",restos)
        restos=re.sub(r"\b(?:19|20)\d{2}\b"," ",restos)
        if set(restos.split()).issubset({'e','a','o','de','do','da','no','na','em','para','ano','exercicio','municipio','agora','qual'}):
            temas=ant['temas']
    if not temas:
        return {'resultado':resposta('A consulta local cobre regime, CNPJ, CRP, histórico, segregação de massa e custeio. Para pesquisa normativa ou uma pergunta conceitual, use o modo Agente v140 com serviços externos.')}
    if not alvo:
        return {'resultado':resposta("Qual ente e UF devo consultar? Inclua o assunto na pergunta, por exemplo, “Qual é o regime de Piracicaba/SP?”")}
    mesmo=ant.get('alvo',{}).get("cnpj")==alvo["cnpj"]
    ciclo=int(ano[0]) if ano else ant.get("ano",2026) if mesmo else 2026
    avisos=[]
    if legal:
        avisos.append("O cadastro permite relatar a declaração. A norma e a vigência exigem pesquisa documental no modo Agente v140.")
    if ano and any(t in temas for t in ('regime','crp','cnpj')):
        avisos.append("Regime, CNPJ e CRP refletem a data do recorte cadastral. O exercício selecionado aplica-se ao DRAA.")
    return {'alvo':alvo,'temas':temas,'ano':ciclo,'avisos':avisos,'passos':['Supervisor · pedido cadastral autorizado']}


def analisar(alvo,ano,temas,limites):
    linhas,origens=[],[]
    nome=alvo['municipio']+'/'+alvo['uf']
    for t in temas:
        if t=='cnpj':
            linhas.append(bases.identidade(alvo))
            origens.append(REGIMES.name+" · 04/12/2026")
        elif t in ('regime','historico','crp'):
            try:
                obj,_=bases.recuperar(t,alvo,hoje=DATA_REGIME)
                texto=obj['resposta'].split('Data da consulta:')[0].strip()
                linhas.append(texto)
                origens.extend(obj['fontes'])
                limites.extend(x for x in obj['limitacoes'] if not x.startswith("A API"))
            except (FileNotFoundError,ValueError,KeyError):
                limites.append("O recorte de "+t+" não permitiu confirmar o registro.")
        elif t=='segregacao':
            _,valor=leitura.consultar_segregacao(alvo,ano,origens,limites)
            if valor:linhas.append(f'{nome} · DRAA {ano}\n'+valor)
        else:
            msgs,envio,planos=leitura.consultar_ano(alvo,ano,'Ente' if t=='taxa' else t,origens,limites)
            if t=='taxa':
                linhas.append(f"{nome} · DRAA {ano} · Taxa de administração")
                for plano,quadro in planos.items():
                    valores=quadro.get("Taxa de Administração",set())
                    if len(valores)==1 and None not in valores:
                        taxa=next(iter(valores))
                        linhas.append(f"Plano {plano} · {taxa:.2f}%".replace(".",","))
                    else:limites.append(f"Taxa não confirmada para o plano {plano}.")
            else:
                linhas.append(nome+"\n"+"\n".join(s for s in msgs if not s.startswith("Segregação de massa civil:")))
    fontes=[s+(' · 06/11/2026' if s.endswith('.csv') else '') for s in dict.fromkeys(origens)]
    return resposta("\n".join(linhas) if linhas else "Não há dados suficientes para a consulta.",
                    "parcial" if limites or not linhas else "consultada",fontes,list(dict.fromkeys(limites)))


def delegar(e):
    passos=e["passos"].copy()
    resultado=agenttool_40.despachar('cadastro','consulta',uuid4().hex,
        lambda config: analisar(e["alvo"],e["ano"],e["temas"],e["avisos"].copy()),
        {},mostrar=lambda *v:passos.append(" ".join(str(x) for x in v)))
    if resultado["status"]!="OK":
        return {'passos':passos,'resultado':resposta("A equipe cadastral não conseguiu concluir a leitura. Confira os arquivos da base local.","parcial")}
    fim=resultado["dados"]
    fim["ferramentas"]=["agenttool_cadastro"]
    return {'passos':passos,'resultado':fim,'memoria':{k:e[k] for k in ("alvo","ano","temas")}}


def compor(e):
    fim=e["resultado"].copy()
    fim['passos']=e.get('passos',[])+["Supervisor · "+fim["status"]]
    fim['memoria']=e.get('memoria',{})
    return {'resultado':fim}


def montar():
    g=StateGraph(Estado)
    g.add_node("supervisor",distribuir)
    g.add_node("equipe_cadastral",delegar)
    g.add_node("resposta",compor)
    g.add_edge(START,"supervisor")
    g.add_conditional_edges("supervisor",lambda e:"resposta" if e.get('resultado') else "equipe_cadastral")
    g.add_edge("equipe_cadastral","resposta")
    g.add_edge("resposta",END)
    return g.compile()


GRAFO=montar()


def consultar(pergunta,memoria=None):
    return GRAFO.invoke({'texto':pergunta,'memoria':memoria or {}})['resultado']
