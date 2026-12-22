"""Normalização do retorno de ferramentas, sem conteúdo previdenciário pré-carregado."""
import re
import httpx

CHAVES_WEB = ("BRAVE_SEARCH_API_KEY", "TAVILY_API_KEY")

def disponibilidade(ambiente):
    return {k.split("_")[0]:bool((ambiente.get(k) or "").strip()) for k in CHAVES_WEB}

def classificar_web(erro):
    """Não inclui cabeçalhos, URL, conteúdo de páginas ou mensagem de exceção na saída."""
    if isinstance(erro,(TimeoutError,httpx.TimeoutException)):
        return "prazo", "A consulta ao portal excedeu o prazo disponível."
    if isinstance(erro,httpx.HTTPStatusError):
        codigo=erro.response.status_code
        if codigo in (401,403):
            return "acesso_recusado", "O serviço recusou o acesso à pesquisa."
        if codigo==429:
            return "limite", "O serviço atingiu o limite de consultas."
        return "http_"+str(codigo), "O serviço web não respondeu com sucesso."
    if isinstance(erro,(httpx.TransportError,OSError)):
        return "conexao", "Não foi possível estabelecer a conexão com o portal."
    if isinstance(erro,ValueError) and str(erro).startswith("BRAVE_SEARCH_API_KEY indisponível"):
        return "sem_credencial", "Pesquisa web indisponível no processo de atendimento. Confira o acesso ao Secret do Brave."
    return "leitura", "A resposta da consulta web não pôde ser validada."

def registrar_web(dados):
    """Distingue execução da ferramenta de obtenção de uma prova."""
    from .producao_30 import evento
    falha=dados.get("falha_web_110")
    fontes=dados.get("fontes") or []
    tem_prova=bool(fontes and not dados.get("sem_evidencia") and not dados.get("so_pista"))
    estado=("parcial" if falha else "leitura") if tem_prova else (falha or "sem_resultado")
    if tem_prova and dados.get("reuso_95"):
        estado="reuso"
    dados["resultado_web_110"]=estado
    if not tem_prova and not dados.get("pendencias"):
        dados["pendencias"]=["A pesquisa não trouxe uma fonte oficial verificável."]
    local=dados.get("ente")
    municipio=local.get("municipio","") if isinstance(local,dict) else ""
    uf=local.get("uf","") if isinstance(local,dict) else ""
    rotulo=(municipio+"/"+uf) if isinstance(municipio,str) and isinstance(uf,str) and re.fullmatch(r"[A-Z]{2}",uf) and re.fullmatch(r"[A-Za-zÀ-ÿ' .-]{2,80}",municipio) else ""
    evento("web", ente=rotulo, ferramenta="consultar_fonte_oficial_web",resultado=estado,
           segundos=dados.get("tempo_total_web_s"),janela_s=dados.get("janela_busca_s"),
           origem_turno=dados.get("origem_turno_110"),motivo=falha or "",falha_tipo=dados.get("tipo_web_110",""),fontes=len(fontes))
    return estado

def paginas_e_trechos(consulta):
    """No formato documental vincula apenas páginas que têm corpo de evidência."""
    a=consulta.artifact
    if consulta.status!="success":
        return {},set()
    if isinstance(a,dict):
        fontes=a.get("fontes")
        if consulta.name=="consulta_vetorial" and isinstance(fontes,dict):
            return {k:v for k,v in fontes.items() if isinstance(k,str) and k and isinstance(v,str) and v},set()
        provas=a.get("evidencias_documentais") or []
        if not isinstance(provas,(list,tuple)):return {},set()
        paginas={p["fonte"] for p in provas if isinstance(p,dict)
                 and isinstance(p.get("fonte"),str) and p["fonte"].strip()
                 and isinstance(p.get("trecho"),str) and p["trecho"].strip() and not p.get("so_pista")}
        if isinstance(fontes,(list,tuple)):paginas.intersection_update(f for f in fontes if isinstance(f,str))
        return {},paginas
    return {},{x for x in a if isinstance(x,str)} if isinstance(a,(list,tuple,set)) else set()

# Títulos no início do bloco, após quebra ou pontuação e no Markdown do acervo.
_TITULO=re.compile(r"(?:^|(?<=[\r\n])|(?<=[.!?])(?=[ \t])|(?=\*\*Art))"
                   r"[ \t#*]*(?P<inicio>Art(?:igo\b|\.)[ \t]*(?P<n>\d+(?:[.][0-9]{3})*(?:[-‑][A-Za-z])?)"
                   r"(?:º|°|o\b)?(?:[.:-]|(?=\s|$)))",re.I)

def artigos(texto):
    marcas=list(_TITULO.finditer(texto))
    for i,m in enumerate(marcas):
        fim=marcas[i+1].start() if i+1<len(marcas) else len(texto)
        yield m["n"].casefold().replace("‑","-"),texto[m.start("inicio"):fim].strip(" *\n\r\t#")

def delimitar(texto, numero="", padrao=None, normalizar=str.casefold):
    itens=list(artigos(texto))
    if not itens:return "" if numero else texto
    if numero:
        alvo=str(numero).casefold().replace("‑","-")
        return next((corpo for n,corpo in itens if n==alvo),"")
    if padrao:
        trecho=next((corpo for _,corpo in itens if re.search(padrao,normalizar(corpo))),None)
        if trecho:return trecho
        anterior=texto[:_TITULO.search(texto).start()]
        if re.search(padrao,normalizar(anterior)):return anterior.strip(" *\n\r\t#")
    return itens[0][1]

def enumeracao(pergunta, anteriores):
    """A primeira mensagem pode ser de outro assunto. Nunca assumir outra lista em silêncio."""
    ordinal=re.search(r"\b(primeiro|segundo|terceiro)\s+regime\b",pergunta,re.I)
    if not ordinal:return None
    pos=("primeiro","segundo","terceiro").index(ordinal[1].lower())
    primeira=bool(re.search(r"\bprimeira\s+(?:pergunta|mensagem)\b",pergunta,re.I))
    candidatos=[]
    for i,t in enumerate(anteriores,1):
        lista=list(dict.fromkeys(re.findall(r"\b(?:RGPS|RPPS|RPC)\b",t.upper())))
        if len(lista)>=2 and len(lista)>pos:candidatos.append((i,lista[pos]))
    if not candidatos:return ("","Informe a sigla do regime ou indique a pergunta em que ele foi listado.")
    i,sigla=candidatos[0] if primeira and candidatos[0][0]==1 else candidatos[-1]
    if primeira and i!=1:
        return ("",f"Você se refere a {sigla}, na lista do turno {i}? A primeira mensagem da conversa não contém essa enumeração.")
    nova=pergunta[:ordinal.start()]+sigla+pergunta[ordinal.end():]
    return re.sub(r",?\s*(?:citado|mencionado|indicado)\s+na\s+primeira\s+(?:pergunta|mensagem)\s*,?", " ",nova,flags=re.I),""

def identificar_ato_vetorial(d, dados):
    """Conferir o cabeçalho do próprio documento, a URL, o escopo e o tipo no catálogo."""
    from datetime import date
    import re
    backend=dados.get("backend_96") or {}
    if not isinstance(backend,dict) or backend.get("usado")!="SUPABASE":return d
    chave,sep,url=d["fonte"].partition(" — ")
    if not sep or not (dados.get("origens_supabase_98") or {}).get(chave):return d
    caminho=chave.split(", trecho ")[0]
    if not re.fullmatch(r"https://github\.com/[^/]+/[^/]+/blob/[a-f0-9]{40}/"+re.escape(caminho),url):return d
    tipo=re.fullmatch(r"estaduais/([A-Z]{2})/leis-complementares/(\d{4})/lc-(\d+)-(\d{4}-\d\d-\d\d)\.md",caminho)
    if not tipo or tipo[1]!=backend.get("escopo") or tipo[2]!=tipo[4][:4]:return d
    linhas=d["trecho"].strip().splitlines()
    if len(linhas)<3 or linhas[0].strip()!="Documento de origem: "+url:return d
    nome=re.fullmatch(r"Norma: Lei Complementar n[º°] ([\d.]+), de (\d\d)/(\d\d)/(\d{4})",linhas[1].strip(),re.I)
    if not nome or nome[1].replace(".","")!=tipo[3]:return d
    try: dia=date(int(nome[4]),int(nome[3]),int(nome[2]))
    except ValueError:return d
    if dia.isoformat()!=tipo[4] or not any(True for _ in artigos("\n".join(linhas[2:]))):return d
    return {**d,"ato":f"Lei Complementar {tipo[3]}/{tipo[2]}","jurisdicao_110":tipo[1]}

def auditar_web(registro, mensagens):
    """Distingue fontes recuperadas, aceitas pelo filtro e citadas na entrega."""
    final=registro.get("final") or {}
    citadas=set(final.get("fontes") or [])
    provas=[]
    for m in mensagens:
        if m.type!="tool" or m.name!="consultar_fonte_oficial_web":continue
        a=m.artifact if isinstance(m.artifact,dict) else {}
        fontes={s for s in (a.get("fontes") or []) if isinstance(s,str) and s.strip()} if m.status=="success" else set()
        usadas={s for s in fontes if any(f==s or f.endswith(" · "+s) for f in citadas)}
        situacao=("isolada" if a.get("retida_28") else "erro" if m.status!="success" else
                  "reuso" if a.get("reuso_95") else "parcial" if a.get("isoladas_110") else
                  "aceita" if fontes else "sem evidência")
        provas.append(dict(etapa="controle_web",resultado=situacao,aceitas=len(fontes),citadas=len(usadas),
                           isoladas=a.get("isoladas_110",0),origem_turno=a.get("origem_turno_110")))
    registro["producao_30"]["eventos"].extend(provas)
