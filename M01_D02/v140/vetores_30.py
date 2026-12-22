"""Aula 6. Recorte público verificável, RPC por cosseno e comparação de posições."""
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json
import os
import re
import httpx
import numpy as np
from .pesquisa_vetorial import _posicoes
from compartilhado.ferramentas.consulta_base_normativa.faiss_nacional_cv import (
    AcervoNacional, MODELO, DIMENSOES, MANIFESTO_SHA256, COMMIT)

SUPABASE_SETUP_SQL=Path(__file__).with_name("supabase_30.sql").read_text(encoding="utf-8").strip()
PREFIXOS={**{f"estaduais/DF/leis-complementares/{a}/":"DF" for a in (2008,2017,2026)},
          "federal/leis-ordinarias/1998/":"FEDERAL"}
RECORTE=sha256(json.dumps([MANIFESTO_SHA256,PREFIXOS,"v96-1"],sort_keys=True).encode()).hexdigest()
CONSULTA="match_documents_rpps_96"
CARGA="carga_rpps_96"

def escopo(caminho):
    return next((v for p,v in PREFIXOS.items() if caminho.startswith(p)),None)

def alvo(ente,normalizar):
    nome=normalizar(ente or "")
    if nome in {"uniao","nacional","federal","brasil"}:return "FEDERAL"
    if nome in {"df","distrito federal","distrito federal/df"}:return "DF"

def vetor(v):
    a=np.asarray(v,dtype="float32").reshape(-1)
    if a.size!=DIMENSOES or not np.isfinite(a).all() or abs(float(np.linalg.norm(a))-1)>.001:
        raise ValueError("Esperado vetor unitário de 1.536 dimensões.")
    return a

def metadados(t,nome,pos):
    o=t["origem"]
    uf=escopo(o["caminho"])
    if not uf or not o["url"] or not o["sha_documento"] or not o["id_trecho"]:
        raise ValueError("Trecho fora do recorte ou sem origem.")
    return dict(escopo=uf,ato=t["ato"],origem=o,parte=nome,posicao=pos,modelo=MODELO,
                dimensoes=DIMENSOES,manifesto=MANIFESTO_SHA256,commit=COMMIT,recorte=RECORTE)

def extrair(pasta,progresso=print):
    """Só lê artefatos conferidos do índice existente. Não gera embeddings."""
    acervo=AcervoNacional(Path(pasta))
    linhas={}
    for n,nome in enumerate(acervo.partes,1):
        pos=[int(x) for x in _posicoes(acervo,nome,list(PREFIXOS))]
        if pos:
            idx=acervo.abrir_indice(nome)
            trechos=acervo.resolver_resultados([(1.,nome,x) for x in pos])
            for i,(_,t) in zip(pos,trechos,strict=True):
                meta=metadados(t,nome,i)
                chave=t["origem"]["id_trecho"]
                if chave in linhas:raise ValueError("ID de trecho duplicado.")
                linhas[chave]=dict(id=chave,content=t["texto"],metadata=meta,
                                   embedding=vetor(idx.reconstruct(i)).tolist())
            del idx
        progresso(f"Parte {n}/{len(acervo.partes)} · {len(linhas)} trechos públicos")
    if {x["metadata"]["escopo"] for x in linhas.values()}!=set(PREFIXOS.values()):
        raise ValueError("Faltam recortes do DF ou da União.")
    return list(linhas.values())

def credenciais():
    url=os.environ.get("SUPABASE_URL","").strip().rstrip("/")
    chave=os.environ.get("SUPABASE_PUBLISHABLE_KEY","").strip()
    if not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co",url) or not chave.startswith("sb_publishable_"):
        raise ValueError("Use a URL HTTPS do projeto e a chave publicável do Supabase.")
    return url,chave

def rpc(nome,dados,escrita=None):
    url,leitura=credenciais()
    if nome==CARGA:
        if not isinstance(escrita,str) or not escrita.startswith("sb_secret_"):
            raise ValueError("Carga exige SUPABASE_SECRET_KEY em ambiente reservado.")
    elif nome!=CONSULTA or escrita is not None:
        raise ValueError("Operação não autorizada.")
    try:
        r=httpx.post(url+"/rest/v1/rpc/"+nome,json=dados,headers={"apikey":escrita or leitura},
                     timeout=30 if escrita else 8,follow_redirects=False)
        r.raise_for_status()
        return r.json()
    except (httpx.HTTPError,ValueError) as e:
        raise RuntimeError("Falha na RPC "+nome+" · "+type(e).__name__) from None

def assinatura_recorte(linhas):
    if not linhas or len({x["id"] for x in linhas})!=len(linhas):
        raise ValueError("Recorte vazio ou duplicado.")
    assinatura=sha256()
    for x in sorted(linhas,key=lambda r:r["id"]):
        m=x["metadata"]
        if (m["recorte"]!=RECORTE or m["origem"]["id_trecho"]!=x["id"]
            or escopo(m["origem"]["caminho"])!=m["escopo"] or not x["content"].strip()):
            raise ValueError("Versão ou procedência inválida.")
        vetor(x["embedding"])
        assinatura.update(json.dumps(x,sort_keys=True,allow_nan=False).encode())
    return assinatura.hexdigest()

def carregar(linhas,segredo):
    versao=assinatura_recorte(linhas)
    for i in range(0,len(linhas),32):
        rpc(CARGA,dict(versao_alvo=versao,lote=linhas[i:i+32]),segredo)
    total=rpc(CARGA,dict(versao_alvo=versao,lote=[],total_esperado=len(linhas)),segredo)
    if total!=len(linhas):raise ValueError("Quantidade divergente.")
    return dict(versao=versao,total=total)

def consultar(v,uf,k=10,*,ato=None,transporte=None,id_trecho=None):
    if uf not in ("DF","FEDERAL") or not 1<=k<=20:raise ValueError("Filtro inválido.")
    filtro=dict(escopo=uf,modelo=MODELO,dimensoes=DIMENSOES,recorte=RECORTE)
    if ato is not None:
        if not isinstance(ato,str) or not ato.strip():
            raise ValueError("O filtro da norma exige título identificado no retorno.")
        filtro["ato"]=ato
    if id_trecho is not None:
        if not re.fullmatch("[0-9a-f]{64}",id_trecho):
            raise ValueError("Identificador de trecho inválido.")
        # A RPC já aplica contenção JSONB em metadata, inclusive nos campos de origem.
        filtro["origem"]={"id_trecho":id_trecho}
    r=(transporte or rpc)(CONSULTA,dict(query_embedding=vetor(v).tolist(),match_count=k,filter=filtro))
    if (not isinstance(r,list) or len(r)>k or len({x["id"] for x in r})!=len(r)
        or len({(x["versao"],x["total"]) for x in r})>1):
        raise ValueError("Lote RPC inválido.")
    anterior=1.00001
    for x in r:
        m=x["metadata"]
        if (any(m.get(a)!=b for a,b in filtro.items() if a!="origem")
            or (id_trecho is not None and x["id"]!=id_trecho) or escopo(m["origem"]["caminho"])!=uf
            or m["origem"]["id_trecho"]!=x["id"] or not -1.00001<=x["similarity"]<=anterior
            or not re.fullmatch("[a-f0-9]{64}",x["versao"]) or x["total"]<len(r)):
            raise ValueError("RPC devolveu origem, ordenação ou versão inválida.")
        anterior=x["similarity"]
    return r

def recuperar(acervo,v,uf,k,diagnostico,*,ato=None,id_trecho=None):
    inicio=perf_counter()
    linhas=consultar(v,uf,k,ato=ato,id_trecho=id_trecho)
    diagnostico["rpc_ms"]=round((perf_counter()-inicio)*1000)
    if not linhas:return []
    pos=[]
    for x in linhas:
        m=x["metadata"]
        nome,i=m["parte"],m["posicao"]
        if type(i)!=int or not 0<=i<acervo.partes[nome]["vetores"]:
            raise ValueError("Posição incompatível com o manifesto.")
        pos.append((x["similarity"],nome,i))
    resultados=acervo.resolver_resultados(pos)
    for x,(_,t),(_,nome,i) in zip(linhas,resultados,pos,strict=True):
        if metadados(t,nome,i)!=x["metadata"] or x["content"]!=t["texto"]:
            raise ValueError("Texto ou origem diverge do índice conferido.")
    diagnostico.update(versao=linhas[0]["versao"],total=linhas[0]["total"],candidatos=len(linhas))
    return resultados

def recuperar_artigo(acervo, vetor_consulta, uf, k, diagnostico, referencia, ate, *, vinculo=None):
    """Confere a norma e o cabeçalho só nos trechos devolvidos pela função remota."""
    from time import monotonic
    from compartilhado.ferramentas.consulta_base_normativa.artigos_da_mesma_lei_cv import (
        identidade_do_titulo, cabecalhos_com_texto)
    from compartilhado.ferramentas.consulta_base_normativa.artigos_dos_trechos import numero_artigo
    norma, numero = referencia
    identidade = identidade_do_titulo(norma)
    artigo = numero_artigo(str(numero))
    diagnostico.update(artigo_confirmado=False, consultas_rpc=1)
    if not identidade:
        raise ValueError("Referência sem tipo, número e ano.")
    def mesma_norma(resultados):
        return [(score,t) for score,t in resultados if identidade_do_titulo(t["ato"])==identidade]
    def selecionar(itens):
        return [(s,t) for s,t in itens if artigo in cabecalhos_com_texto(t["texto"])]
    if vinculo:
        diagnostico.update(filtro_por_trecho=True, revalidado=False, consultas_rpc=0)
        if vinculo.get("escopo") != uf or monotonic() >= ate:
            diagnostico["motivo"]="escopo divergente ou prazo encerrado"
            return []
        diagnostico["consultas_rpc"]=1
        primeira=recuperar(acervo,vetor_consulta,uf,1,diagnostico,id_trecho=vinculo["id_trecho"])
        exatos=selecionar(mesma_norma(primeira))
        if (len(exatos)!=1 or diagnostico.get("versao")!=vinculo["versao"] or
                exatos[0][1]["origem"].get("url")!=vinculo["url"]):
            diagnostico["motivo"]="a nova leitura não confirmou origem, versão, norma e artigo"
            return []
        diagnostico.update(artigo_confirmado=True, revalidado=True)
        return exatos
    primeira = recuperar(acervo, vetor_consulta, uf, k, diagnostico)
    da_lei = mesma_norma(primeira)
    exatos = selecionar(da_lei)
    if primeira and not exatos and monotonic() < ate:
        # O título vem somente dos candidatos já validados, nunca de uma tabela de respostas.
        titulos = {t["ato"] for _,t in da_lei}
        titulo = next(iter(titulos)) if len(titulos)==1 else None
        if titulo or (len(primeira)==k and k<20):
            diagnostico.update(consultas_rpc=2, filtro_por_ato=bool(titulo))
            outra = {}
            segunda = recuperar(acervo, vetor_consulta, uf, 20, outra, ato=titulo)
            diagnostico["rpc_ms"] += outra["rpc_ms"]
            if segunda and any(outra[c]!=diagnostico[c] for c in ("versao","total")):
                raise ValueError("O recorte mudou entre as leituras.")
            diagnostico["candidatos"] = len({t["origem"]["id_trecho"] for _,t in primeira+segunda})
            da_lei += mesma_norma(segunda)
            exatos = selecionar(da_lei)
    if len({t["origem"]["sha_documento"] for _,t in da_lei})>1:
        diagnostico["motivo"]="mais de um documento para a mesma referência"
        return []
    if not exatos:
        diagnostico["motivo"]="norma e artigo não confirmados nos candidatos"
        return []
    diagnostico["artigo_confirmado"]=True
    return sorted(exatos,key=lambda item:cabecalhos_com_texto(item[1]["texto"])[artigo],reverse=True)

def comparar(linhas,v,uf,k=10):
    """Mesmos trechos e vetor. O tempo de RPC inclui a rede e a leitura do texto."""
    import faiss
    amostra=[x for x in linhas if x["metadata"]["escopo"]==uf]
    if not amostra:raise ValueError("Escopo ausente.")
    q=vetor(v)[None,:]
    idx=faiss.IndexFlatIP(DIMENSOES)
    idx.add(np.asarray([x["embedding"] for x in amostra],dtype="float32"))
    inicio=perf_counter()
    scores,ids=idx.search(q,min(k,len(amostra)))
    local_ms=(perf_counter()-inicio)*1000
    local={amostra[i]["id"]:float(s) for i,s in zip(ids[0],scores[0])}
    inicio=perf_counter()
    retorno=consultar(q,uf,k)
    remoto_ms=(perf_counter()-inicio)*1000
    mapa={x["id"]:x for x in amostra}
    if not retorno or retorno[0]["total"]!=len(linhas) or retorno[0]["versao"]!=assinatura_recorte(linhas) or any(
          x["content"]!=mapa[x["id"]]["content"] or x["metadata"]!=mapa[x["id"]]["metadata"] for x in retorno):
        raise ValueError("Não foi possível comparar o mesmo recorte.")
    remoto={x["id"]:x["similarity"] for x in retorno}
    comuns=local.keys() & remoto.keys()
    return dict(escopo=uf,versao=retorno[0]["versao"],trechos=len(amostra),k=len(local),
                ids_comuns=len(comuns),mesma_ordem=list(local)==list(remoto),
                diferenca_maxima=max((abs(local[i]-remoto[i]) for i in comuns),default=None),
                faiss_ms=round(local_ms,3),rpc_ms=round(remoto_ms,3),
                faiss=list(local),supabase=list(remoto))
