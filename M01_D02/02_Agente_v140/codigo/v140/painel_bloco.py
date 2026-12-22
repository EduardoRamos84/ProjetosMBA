"""Resultados e rastreamento por bloco. A leitura da conversa é exclusivamente local."""
import json
import re
import sqlite3
from contextlib import closing,redirect_stdout
from hashlib import sha256
from html import escape
from io import StringIO
from . import observacao_32 as obs
from .pacote_31 import BASE
from .painel_32 import VERSOES, exibir_painel, _auditorias, _texto
from .validacao.exportar_32 import exportar

def historico_local(bloco,versao,nome,limite=20):
    """Somente auditorias íntegras do nome escolhido. Não abre checkpoints ou executores."""
    if versao not in VERSOES or not re.fullmatch(r"[\w .-]{1,160}",nome) or not 1<=limite<=100:return []
    raiz=(BASE.parent/"conversas"/versao).resolve()
    if not raiz.is_dir():return []
    thread=("cooperacao_30F_" if bloco==30 else "cooperacao_31I_")+nome
    linhas={}
    for pasta in [raiz,*(p for p in raiz.iterdir() if p.is_dir())]:
        if versao in ("v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") and bloco!=30:pasta=pasta/f"bloco_{bloco}"
        arq=(pasta/(thread+".sqlite")).resolve()
        if not arq.is_relative_to(raiz) or not arq.is_file():continue
        try:
            with closing(sqlite3.connect(arq.as_uri()+"?mode=ro&immutable=1",uri=True,timeout=0.2)) as db:
                db.execute("PRAGMA query_only=ON")
                db.execute("PRAGMA trusted_schema=OFF")
                for uid,valor,digest in db.execute("SELECT id,conteudo,digest FROM auditoria_21 ORDER BY rowid DESC LIMIT ?",(limite,)):
                    if sha256(valor.encode()).hexdigest()!=digest:continue
                    a=json.loads(valor)
                    if a.get("thread")!=thread or a.get("id")!=uid or not isinstance(a.get("turno"),int):continue
                    if bloco in (35,36,37,38,40) and not (a.get("governanca_28") or {}).get("router_35") and not a.get("bloco_35") and not (a.get("origem_triagem")=="política do atendimento" and (a.get("governanca_28") or {}).get("entrada",{}).get("acao")!="permitir"):continue
                    linhas[uid]=a
        except (sqlite3.Error,ValueError,OSError,TypeError,AttributeError):continue
    return sorted(linhas.values(),key=lambda a:a["turno"])[-limite:]

def campos(a,textos,detalhes):
    g=a.get("governanca_28") or {}
    r=g.get("router_35") or {}
    f=a.get("final") or {}
    itens=[]
    if a.get("fidelidade_37"):
        from .fidelidade_37 import resumo as resumo_auditor
        aud=a["fidelidade_37"]
        itens.append(("Fidelidade","\n".join(resumo_auditor(aud,True)) if detalhes and textos else
                      f'{aud["status"]} · {aud["chamadas"]} chamadas · tokens {aud["tokens"]}'))
    if a.get("consenso_36"):
        from .consenso_36 import resumo
        for rel in a["consenso_36"]:
            itens.append(("Consenso ponderado","\n".join(resumo(rel)) if detalhes else rel["decisao"]))
    if textos:
        itens.extend([("Pergunta",a.get("pergunta","")),("Resposta",f.get("resposta",""))])
        itens.extend([("Fontes","\n".join(f.get("fontes") or []) or "Nenhuma fonte publicada."),
                      ("Limitações","\n".join(f.get("limitacoes") or []))])
    if not r and a.get("bloco_35"):itens.append(("Roteamento","Proteção anterior ao despacho"))
    if r:
        c=g.get("continuidade_116") or {}
        if c:
            origem=c.get("origem","")
            if c.get("turno_origem"):origem+=" · referência ao turno "+str(c["turno_origem"])
            itens.append(("Contexto",str(c.get("tema",""))+" · "+origem))
        if r.get("complemento_recebido"):itens.append(("Interação","Complemento recebido no mesmo turno"))
        itens.append(("Roteamento",r.get("status","")+" · "+r.get("motivo","")))
        for p in r.get("bloqueados",[]):
            itens.append(("[BLOQUEADO PELA WHITELIST]",p["action"]+" · "+p["resource"]))
        if r.get("reuso_turno"):itens.append(("Reuso de evidência","Turno "+str(r["reuso_turno"])))
    if detalhes:
        if r:
            itens.append(("Pares e destinos","\n".join(p["action"]+" · "+p["resource"]+" → "+p["destino"] for p in r["pares"])))
            itens.append(("Delegações"," · ".join(d["destino"]+(" ✓" if d["autorizado"] else " (negada)") for d in r["delegacoes"]) or "Nenhuma"))
            itens.append(("Cobertura das leituras","\n".join(x["recurso"]+" · "+str(x["chamadas"])+" tentativa(s)" for x in a.get("cobertura_35",[]))))
            itens.append(("Extração",str(r.get("ms","—"))+" ms"))
            for e in (a.get("producao_30") or {}).get("eventos",[]):
                if e.get("contrato")=="Plano35":itens.append(("Modelo do Router",str(e.get("modelo","—"))+" · tokens "+str(e.get("total_tokens") or "indisponíveis")))
        itens.append(("Execução"," · ".join(g.get("leituras") or []) or "Sem leitura externa registrada"))
        itens.append(("Fontes publicadas",str(len(f.get("fontes") or []))))
    return [(k,_texto(str(v),14000)) for k,v in itens if v]

def apresentar(linhas,formato,textos,detalhes):
    """Duas apresentações das mesmas auditorias. Dados exibidos como texto, inclusive no HTML."""
    if not linhas:return
    saida=[];cartoes=[]
    for a in linhas:
        titulo="Turno "+str(a["turno"])+" · "+str(a["status"])
        itens=campos(a,textos,detalhes)
        saida.append(titulo+"\n"+"\n".join(k+" · "+v for k,v in itens))
        corpo="".join('<div style="color:#12655e;font-weight:650;margin:12px 0 3px">'+escape(k)+'</div>'
             '<div style="white-space:pre-wrap;overflow-wrap:anywhere">'+escape(v)+'</div>' for k,v in itens)
        abrir=" open" if len(linhas)==1 else ""
        cartoes.append('<details'+abrir+' style="border:1px solid #c7d8e2;border-radius:9px;padding:12px;margin:7px 0;background:white">'
               '<summary style="cursor:pointer;font-weight:650;color:#184562">'+escape(titulo)+'</summary>'+corpo+'</details>')
    if formato!="Texto simples":
        try:
            from IPython.display import display,HTML
            display(HTML('<section style="font:14px/1.5 system-ui;color:#172f47"><h3>Resultado local</h3>'+"".join(cartoes)+'</section>'))
        except (ImportError,RuntimeError,ValueError):
            formato="Texto simples"
    if formato!="Estruturado":print("\n\n".join(saida))

def localizar_serie(versao,prefixo,n,bloco=35):
    nome=prefixo+"_"+str(n)
    dados=historico_local(bloco,versao,nome,100)
    if n==1 and not dados:
        anterior=historico_local(bloco,versao,prefixo,100)
        if anterior:return prefixo,anterior
    return nome,dados

def equivalente(nome,versao,destino):
    if destino not in VERSOES or destino==versao:return ""
    m=re.fullmatch(r"(perguntas_)"+re.escape(versao)+r"_35(?:_([1-9][0-9]*))?",nome)
    if not m:return ""
    chave,registros=localizar_serie(destino,m[1]+destino+"_35",int(m[2] or 1))
    return chave if registros else ""

def conferir(bloco,versao,nome="",trace="",limite=20,formato="Ambos",ler=False,
             salvar=False,textos=False,detalhes=True,comparar="Não comparar",outra_conversa=""):
    if versao not in VERSOES or bloco not in (30,31,32,33,35,36,37,38,40):raise ValueError("Confira bloco e versão.")
    formato={"Gráfico":"Estruturado","Textual":"Texto simples"}.get(formato,formato)
    if formato not in ("Ambos","Estruturado","Texto simples") or not 1<=limite<=100:raise ValueError("Confira formato e limite.")
    nome,trace=nome.strip(),trace.strip()
    if not nome and not trace:
        print("Informe a conversa ou o identificador do rastro deste bloco.")
        return []
    registros=obs.ler(BASE.parent/versao/"logs",conversa="" if trace else nome,trace_id=trace,limite=100,bloco=bloco)
    registros=[t for t in registros if t.get("origem_bloco",bloco)==bloco][-limite:]
    if trace:
        linhas=list(_auditorias(BASE,versao,nome,registros).values())
    else:
        linhas=historico_local(bloco,versao,nome,limite)
    apresentar(linhas,formato,textos,detalhes)
    if not registros:
        print("Sem rastros para este filtro. A consulta ao histórico local não exige LangSmith.")
        return []
    if not linhas:print("Sem vínculo com o banco local. Confira o nome da conversa persistente.")
    # O painel local é desenhado antes de qualquer operação opcional de rede.
    if bloco==35 and comparar in VERSOES and not outra_conversa.strip() and not trace:
        outra_conversa=equivalente(nome,versao,comparar)
        if outra_conversa:print("Comparação local ·",nome,"↔",outra_conversa)
    grafico=False
    if formato!="Texto simples":
        try:
            grafico=exibir_painel(BASE,registros,versao,conversa=nome,textos=textos,limite=limite,
                           comparar=comparar,outra_conversa=outra_conversa)
        except Exception as erro:print("Painel indisponível ·",type(erro).__name__)
    saida=StringIO()
    with redirect_stdout(saida):
        pacotes=exportar(versao=versao,registros=registros,langsmith=ler,gravar=salvar,exibir=True,detalhar=detalhes)
    if detalhes and formato!="Estruturado" or not grafico and not linhas:
        print(saida.getvalue(),end="")
    elif ler or salvar:
        for linha in saida.getvalue().splitlines():
            if "· falha na gravação ·" in linha or linha.startswith(("Pacote não concluído","SDK indisponível","Leitura remota não confirmada","Detalhe remoto indisponível")):print(linha)
    if salvar and not detalhes:
        print("Exportação local ·",len(pacotes),"pacote(s) processado(s).")
    if ler:
        for d in pacotes:print("LangSmith ·",d.get("trace_id"),"·",d.get("releitura_sdk","sem confirmação"))
        for d in pacotes:
            if d.get("vinculo_117"):print("Conversa e textos ·",d["trace_id"],d["vinculo_117"])
    return pacotes

def escolher_37(versao,nome="",preferida="",trace="",limite=100):
    """Selecionar por nome ou por vínculo inequívoco. Não misturar versões nem escolher por data."""
    if versao not in VERSOES or not 1<=limite<=100:raise ValueError("Confira a versão e o limite.")
    raiz=(BASE.parent/"conversas"/versao).resolve()
    candidatas={}
    for pasta in [raiz,*(p for p in raiz.glob("*") if p.is_dir())]:
        for arq in (pasta/"bloco_37").glob("cooperacao_31I_*.sqlite"):
            if not arq.resolve().is_relative_to(raiz):continue
            n=arq.stem[len("cooperacao_31I_"):]
            if re.fullmatch(r"[\w .-]{1,160}",n):candidatas[n]=candidatas.get(n,0)+1
    nome=nome.strip()
    if trace.strip():
        regs=obs.ler(BASE.parent/versao/"logs",trace_id=trace.strip(),limite=100,bloco=37)
        ids={t.get("conversa_id") for t in regs if t.get("origem_bloco")==37}
        matches=[n for n in candidatas if sha256(n.encode()).hexdigest() in ids]
        if nome and sha256(nome.encode()).hexdigest() not in ids:raise ValueError("O rastro não corresponde à conversa indicada.")
        if not nome and len(matches)==1:nome=matches[0]
        if not nome:
            print(versao,"· rastro sem banco local associado. Informe a conversa para conferir o parecer.")
            return "",[]
    nome=nome or preferida.strip()
    if not nome and len(candidatas)==1:nome=next(iter(candidatas))
    if not nome:
        print(versao,"· informe o nome exato da conversa. Opções locais",sorted(candidatas) or "nenhuma")
        return "",[]
    if not re.fullmatch(r"[\w .-]{1,160}",nome) or candidatas.get(nome,0)>1:
        raise ValueError("Nome de conversa inválido ou ambíguo no Bloco 37.")
    dados=historico_local(37,versao,nome,limite)
    if trace.strip():
        dados=sorted(_auditorias(BASE,versao,nome,regs).values(),key=lambda a:a["turno"])
    print(versao,"· conversa",nome,"· ID",sha256(nome.encode()).hexdigest()[:12],"· turnos lidos",len(dados),"· limite",limite)
    return nome,dados

def escolher_38(versao,nome="",preferida="",trace="",limite=100):
    """Selecionar por nome ou por vínculo inequívoco. Não misturar versões nem escolher por data."""
    if versao not in VERSOES or not 1<=limite<=100:raise ValueError("Confira a versão e o limite.")
    raiz=(BASE.parent/"conversas"/versao).resolve()
    candidatas={}
    for pasta in [raiz,*(p for p in raiz.glob("*") if p.is_dir())]:
        for arq in (pasta/"bloco_38").glob("cooperacao_31I_*.sqlite"):
            if not arq.resolve().is_relative_to(raiz):continue
            n=arq.stem[len("cooperacao_31I_"):]
            if re.fullmatch(r"[\w .-]{1,160}",n):candidatas[n]=candidatas.get(n,0)+1
    nome=nome.strip()
    if trace.strip():
        regs=obs.ler(BASE.parent/versao/"logs",trace_id=trace.strip(),limite=100,bloco=38)
        ids={t.get("conversa_id") for t in regs if t.get("origem_bloco")==38}
        matches=[n for n in candidatas if sha256(n.encode()).hexdigest() in ids]
        if nome and sha256(nome.encode()).hexdigest() not in ids:raise ValueError("O rastro não corresponde à conversa indicada.")
        if not nome and len(matches)==1:nome=matches[0]
        if not nome:
            print(versao,"· rastro sem banco local associado. Informe a conversa para conferir o parecer.")
            return "",[]
    nome=nome or preferida.strip()
    if not nome and len(candidatas)==1:nome=next(iter(candidatas))
    if not nome:
        print(versao,"· informe o nome exato da conversa. Opções locais",sorted(candidatas) or "nenhuma")
        return "",[]
    if not re.fullmatch(r"[\w .-]{1,160}",nome) or candidatas.get(nome,0)>1:
        raise ValueError("Nome de conversa inválido ou ambíguo no Bloco 38.")
    dados=historico_local(38,versao,nome,limite)
    if trace.strip():
        dados=sorted(_auditorias(BASE,versao,nome,regs).values(),key=lambda a:a["turno"])
    print(versao,"· conversa",nome,"· ID",sha256(nome.encode()).hexdigest()[:12],"· turnos lidos",len(dados),"· limite",limite)
    return nome,dados


def escolher_40(versao,nome="",preferida="",trace="",limite=100):
    """Selecionar por nome ou por vínculo inequívoco. Não misturar versões nem escolher por data."""
    if versao not in VERSOES or not 1<=limite<=100:raise ValueError("Confira a versão e o limite.")
    raiz=(BASE.parent/"conversas"/versao).resolve()
    candidatas={}
    for pasta in [raiz,*(p for p in raiz.glob("*") if p.is_dir())]:
        for arq in (pasta/"bloco_40").glob("cooperacao_31I_*.sqlite"):
            if not arq.resolve().is_relative_to(raiz):continue
            n=arq.stem[len("cooperacao_31I_"):]
            if re.fullmatch(r"[\w .-]{1,160}",n):candidatas[n]=candidatas.get(n,0)+1
    nome=nome.strip()
    if trace.strip():
        regs=obs.ler(BASE.parent/versao/"logs",trace_id=trace.strip(),limite=100,bloco=40)
        ids={t.get("conversa_id") for t in regs if t.get("origem_bloco")==40}
        matches=[n for n in candidatas if sha256(n.encode()).hexdigest() in ids]
        if nome and sha256(nome.encode()).hexdigest() not in ids:raise ValueError("O rastro não corresponde à conversa indicada.")
        if not nome and len(matches)==1:nome=matches[0]
        if not nome:
            print(versao,"· rastro sem banco local associado. Informe a conversa para conferir o parecer.")
            return "",[]
    nome=nome or preferida.strip()
    if not nome and len(candidatas)==1:nome=next(iter(candidatas))
    if not nome:
        print(versao,"· informe o nome exato da conversa. Opções locais",sorted(candidatas) or "nenhuma")
        return "",[]
    if not re.fullmatch(r"[\w .-]{1,160}",nome) or candidatas.get(nome,0)>1:
        raise ValueError("Nome de conversa inválido ou ambíguo no Bloco 40.")
    dados=historico_local(40,versao,nome,limite)
    if trace.strip():
        dados=sorted(_auditorias(BASE,versao,nome,regs).values(),key=lambda a:a["turno"])
    print(versao,"· conversa",nome,"· ID",sha256(nome.encode()).hexdigest()[:12],"· turnos lidos",len(dados),"· limite",limite)
    return nome,dados
