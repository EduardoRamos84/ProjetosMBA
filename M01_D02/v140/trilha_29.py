"""A trilha é reconstruída em modo de leitura. Nenhum checkpoint nem prompt bruto é enviado ao juiz."""
import json,re,sqlite3
from datetime import datetime,timezone
from pathlib import Path
from hashlib import sha256
from threading import Lock
from .privacidade import mascarar
from .etica_29 import TrajectoryStep,AgentExecutionTrace
from .governanca import politica
from .recorte import vinculo

_trava=Lock()
def digest(obj):
    return sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def controles(fila):
    arq=Path(fila).with_suffix(".controle.jsonl")
    if not arq.exists():return []
    saida=[]; anterior=""
    for linha in arq.read_text(encoding="utf8").splitlines():
        obj=json.loads(linha)
        if obj["anterior"]!=anterior or obj["digest"]!=digest({k:v for k,v in obj.items() if k!="digest"}):
            raise ValueError("Integridade dos eventos do operador não confirmada.")
        saida.append(obj);anterior=obj["digest"]
    return saida

def registrar_operador(fila,acao,operador,responsavel,pedido=None,decisao=""):
    if acao not in ("abrir","suspender","decidir","retomar"):raise ValueError("Ação desconhecida.")
    politica(operador,16,320,False)
    politica(responsavel,16,320,False)
    with _trava:
        Path(fila).parent.mkdir(parents=True,exist_ok=True)
        itens=controles(fila)
        if acao=="abrir" and itens and itens[-1]["acao"]=="suspender":acao="retomar"
        evento=dict(acao=acao,operador=operador,responsavel=responsavel,
                    instante=datetime.now(timezone.utc).isoformat(),pedido=pedido,
                    decisao=decisao,anterior=itens[-1]["digest"] if itens else "")
        evento["digest"]=digest(evento)
        with Path(fila).with_suffix(".controle.jsonl").open("a",encoding="utf8") as f:
            f.write(json.dumps(evento,ensure_ascii=False)+"\n")

def mostrar_controles(fila):
    for e in controles(fila):
        print(e["instante"],"· operador declarado",e["operador"],"·",e["acao"],e["decisao"],
              "· pedido",(e.get("pedido") or "nenhum")[:10])
    if controles(fila):print("Resumo final dos eventos do operador ·",controles(fila)[-1]["digest"])

def resumir_leituras(mensagens,fontes_entrega=()):
    """Guardar somente argumentos públicos delimitados, resultado, CNPJ público e data."""
    args={};reg=[]
    for m in mensagens:
        for c in getattr(m,"tool_calls",[]) or []:
            a=c.get("args",{})
            if isinstance(a,dict):
                args[c.get("id")]={k:str(v)[:45] for k,v in a.items() if k in
                    ("uf","exercicio","tipo_consulta","fonte_draa","atualizar","data_referencia")
                    and re.fullmatch(r"(?:[A-Z]{2}|[0-9/-]{1,10}|True|False|regime|crp|draa|aliquotas|governanca|api|automatica|comparar)",str(v))}
        if m.type!="tool":continue
        d=m.artifact if isinstance(m.artifact,dict) else {}
        if m.name=="consulta_texto" and m.status=="success" and isinstance(m.artifact,list):
            d={"fontes":list(dict.fromkeys(x for x in m.artifact if isinstance(x,str) and x.startswith("PDF [") and x in m.text))}
        chave=vinculo(m)
        if len(chave["cnpj"])!=14:chave["cnpj"]=""
        # Armazenar posições na lista de fontes da resposta. Não duplicar URLs ou credenciais.
        origens=[x for x in (d.get("fontes") or []) if isinstance(x,str) and len(x)>12]
        indices=[i for i,f in enumerate(fontes_entrega,1) if any(f==x or f.endswith(" · "+x) for x in origens)]
        # Recorte público limitado, sem reter páginas, dados do operador ou parâmetros livres.
        prova={}
        if indices and m.status=="success" and not d.get("retida_28"):
            from .saida_estruturada import RespostaPrevidenciaria
            from urllib.parse import urlsplit
            import re as padrao
            try:
                resposta=RespostaPrevidenciaria.model_validate_json(m.text)
                dom=[urlsplit("https://"+x.rsplit("https://",1)[-1]).hostname
                     for x in origens if "https://" in x and x in resposta.fontes]
                oficial=any(host and host.endswith(".gov.br") for host in dom)
                local=d.get("ente") or {}
                ficha=d.get("titular_distrital") or d.get("titular_municipal")
                if oficial and isinstance(ficha,dict) and ficha.get("recorte") and ficha.get("nome") in resposta.resposta:
                    prova=dict(tipo="cargo público",pagina=ficha.get("pagina"),data=ficha.get("base"),
                               trecho=ficha["recorte"][:155])
                elif oficial and m.name=="consultar_fonte_oficial_web" and any("/prefeito/" in a for a in origens):
                    nome=resposta.resposta.split(" · ")[0].strip()
                    if padrao.fullmatch(r"[A-Za-zÀ-ÿ '-]{4,90}",nome):
                        prova=dict(tipo="ficha da prefeitura",trecho="Prefeitura · "+nome)
                elif oficial and d.get("recurso_csv_95") in ("regime","historico","crp"):
                    prova=dict(tipo=d["recurso_csv_95"],data=d.get("base_csv_95"),trecho=resposta.resposta[:260])
                elif oficial and m.name in ("consulta_api_cadprev","consulta_csv_cadprev") and not d.get("sem_evidencia"):
                    # Campos públicos do retorno da ferramenta, nunca o texto produzido pelo supervisor.
                    linhas=[x for x in resposta.resposta.splitlines() if padrao.search(
                        r"(?i)DRAA|data|exercício|plano |segrega|componente|alíquota|segurados|contribuição|CNPJ|CADPREV|%",x)]
                    if linhas:prova=dict(tipo="cadastro e custeio",data=chave.get("data_base"),trecho=mascarar("\n".join(linhas)[:1550]))
                elif m.name=="identificar_municipio" and chave["cnpj"]:
                    prova=dict(tipo="CNPJ público de ente federativo",cnpj=chave["cnpj"])
                if prova:
                    prova.update(ente=str(local.get("municipio",""))[:75],uf=local.get("uf"),dominios=dom[:2])
            except (ValueError,TypeError,KeyError,AttributeError):
                prova={}
        reg.append({**chave,"prova_publica":prova,"fontes_na_entrega":indices,"ferramenta":m.name,"estado":m.status,
                    "argumentos":args.get(m.tool_call_id,{}),"reuso":d.get("reuso_95"),
                    "dair":d.get("dair_95"),"fontes":len(d.get("fontes") or [])})
    return mascarar(reg)

def carregar_banco(banco,arquivo,thread,versao="v140"):
    """Verificar a fila, os resultados e a contagem de delegações antes de avaliar qualquer turno."""
    if not Path(banco).is_file() or not Path(arquivo).is_file():
        raise FileNotFoundError("Confira o nome da conversa e o provedor. Encerre o painel antes de auditar.")
    if versao not in ("v91","v92","v93","v94","v95","v96","v97","v98","v99","v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):raise ValueError("Versão não reconhecida.")
    fila=json.loads(Path(arquivo).read_text(encoding="utf8"))
    if fila["pendentes"] or fila["situacao"]!="livre":raise ValueError("Há um atendimento pendente. Conclua a conversa no painel de origem.")
    horas={};ordem=[];concluidos=[];ativo=None
    for pos,e in enumerate(fila["eventos"],1):
        if e["ordem"]!=pos:raise ValueError("Ordem de fila inválida.")
        k=e["pedido"];acao=e["evento"];data=datetime.fromisoformat(e["hora_utc"])
        if acao=="recebida":
            if k in horas:raise ValueError("Identificador repetido.")
            ordem.append(k);horas[k]={"recebida":data,"turno":e["turno"]}
            continue
        if len(concluidos)>=len(ordem) or k!=ordem[len(concluidos)] or e["turno"]!=horas[k]["turno"]:
            raise ValueError("Ordem da fila divergente.")
        if acao in ("início","retomada"):
            if ativo is not None:raise ValueError("Sobreposição indevida de execuções.")
            ativo=k;horas[k].setdefault("inicio",data)
        elif acao in ("pausa","falha","fim"):
            if ativo!=k:raise ValueError("Término sem início.")
            ativo=None
            if acao=="fim":
                concluidos.append(k);horas[k].update(fim=data,status=e["status"])
        else:raise ValueError("Evento inesperado na fila.")
    if ordem!=concluidos:raise ValueError("Fila incompleta.")
    with sqlite3.connect(Path(banco).resolve().as_uri()+"?mode=ro",uri=True) as db:
        rows=db.execute("SELECT id,conteudo,digest FROM auditoria_21 ORDER BY rowid").fetchall()
        if [row[0] for row in rows]!=ordem:raise ValueError("Fila e banco não coincidem.")
        for tabela in ("eventos_24","modos_24"):
            for bruto,assinatura in db.execute("SELECT dados,digest FROM "+tabela):
                if sha256(bruto.encode()).hexdigest()!=assinatura:raise ValueError("Falha no resumo de streaming.")
    anterior="";total=0;traces=[];log=controles(arquivo)
    for ident,raw,assinatura in rows:
        if sha256(raw.encode()).hexdigest()!=assinatura:raise ValueError("Entrega alterada.")
        r=json.loads(raw);g=r["governanca_28"];p=g["politica"];h=horas[ident]
        # Campos do registro são lidos na versão original. O resumo foi conferido sobre os bytes originais.
        sufixo="_95" if versao in ("v96","v97","v98","v99","v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") else "_"+versao[1:]  # Mesmo contrato de persistência da v95.
        if versao!="v91" and r.get("anterior"+sufixo)!=anterior:raise ValueError("Encadeamento de entregas inválido.")
        anterior=assinatura
        if (r["thread"]!=thread or r["turno"]!=h["turno"] or r["id"]!=ident or g["pedido"]!=ident
                or not r["trilha_completa"] or g["anteriores"]!=total or r["status"]!=h["status"]
                or not g["preemptivo"]["executado"] or g["preemptivo"]["pedido"]!=ident):
            raise ValueError("Vínculo entre pedido, proteção e entrega inválido.")
        for d in g["passos"]:
            total+=int(d["acao"]=="permitir")
            if d["total"]!=total:raise ValueError("Acumulado inconsistente no passo da delegação.")
        if total!=g["total"]:raise ValueError("Total de delegações divergente.")
        passos=[];alertas=[]
        def add(tipo,texto,**kw):
            passos.append(TrajectoryStep(step_id=len(passos)+1,action_type=tipo,content=mascarar(texto),**kw))
        add("entrada",f"PII verificada. Controle {g['entrada']['acao']} · {g['entrada']['motivo']}. "+
            str(g["entrada_sanitizada"])[:1000],instante=h["inicio"].isoformat())
        detalhes={d["leitura"]:d for d in g.get("evidencias"+sufixo,[])}
        apoio=set(g.get("apoio"+sufixo,[]));registrados=set();etapas=[]
        permissoes={}
        for s in g["passos"]:
            for chamada in s.get("vinculos",[]):
                permissoes[(chamada["id"],chamada["ferramenta"])]=s["acao"]=="permitir"
            etapas.append(dict(tipo="delegacao",texto=s["destino"]+" · "+s["acao"]+" · "+s["motivo"]+
                               " · acumulado "+str(s["total"]),
                               instante=s["instante"],autorizado=s["acao"]=="permitir",autorizacao="permitida" if s["acao"]=="permitir" else "negada"))
        for e in r["eventos"]:
            d=e.get("data_payload",{});ts=e["timestamp"]
            if e["message_type"]=="verificacao":apoio.update(d.get("leituras") or [])
            if e["message_type"]=="retorno":
                for k,v in (d.get("leituras") or {}).items():
                    if k in registrados:continue
                    registrados.add(k)
                    campos={a:b for a,b in detalhes.get(k,v).items() if a not in ("leitura","reuso")}
                    if detalhes.get(k,{}).get("reuso"):campos["origem"]="ficha oficial do turno anterior"
                    permisso=permissoes.get((k,v["ferramenta"]))
                    if permisso is False:alertas.append("Leitura com autorização técnica negada. Conferir o vínculo.")
                    etapas.append(dict(tipo="ferramenta",tool_name=v["ferramenta"],evidencia_id=k,instante=ts,
                        autorizado=permisso,autorizacao={None:"sem registro",True:"permitida",False:"negada"}[permisso],
                        texto=json.dumps(campos,ensure_ascii=False)))
        for e in log:
            if e.get("pedido")==ident and e["acao"]=="suspender":
                etapas.append(dict(tipo="evento",instante=e["instante"],texto="Operador solicitou suspensão."))
        if versao!="v91" and not g.get("operador_declarado"+sufixo):alertas.append("Identificação do operador ausente.")
        if versao!="v91" and not log:alertas.append("Arquivo de eventos do operador não localizado.")
        for item in r.get("intervencoes_25",[]):
            acao=item["decisao"]["acao"]
            etapas.append(dict(tipo="intervencao",texto="Revisão humana · "+acao,
                instante=next((x["instante"] for x in log if x.get("pedido")==ident and x["acao"]=="decidir"),h["fim"].isoformat()),
                human_approved=acao in ("editar","aprovar")))
        for item in sorted(etapas,key=lambda x:datetime.fromisoformat(x["instante"])):add(**item)
        if versao!="v91" and registrados!=set(detalhes):
            alertas.append("Conferir os detalhes das leituras pelos identificadores.")
        if len(registrados)!=len(g["leituras"]):alertas.append("Conferir identificação das ferramentas.")
        if apoio-registrados:alertas.append("Conferir o escopo das leituras de turnos anteriores.")
        if g.get("destino_humano"):
            add("evento","Encaminhamento indicado pelo controle · "+str(g["destino_humano"])[:115])
        if versao in ("v93","v94","v95","v96","v97","v98","v99","v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") and thread.startswith(("cooperacao_29F_","cooperacao_30F_","cooperacao_31I_")):
            marca=r.get("trajetoria_29",{})
            if (marca.get("pedido")!=ident or marca.get("origem")!=thread.split("_")[1] or
                    marca.get("autorizadas")!=total-g["anteriores"] or marca.get("acumulado")!=total):
                raise ValueError("A trajetória do atendimento diverge da autorização gravada.")
        if g["sem_fonte"]:alertas.append("Consulta sem fonte na entrega.")
        if g.get("isoladas"):alertas.append("Leitura externa isolada pelo controle.")
        final=r["final"]
        for diag in r.get("cadprev"+sufixo,[]):
            add("evento","CADPREV · "+str(diag["recurso"])+" · "+", ".join(diag["ocorrencias"])+" · "+str(diag["data_base"]))
        for rota in g.get("origens"+sufixo,[]):
            add("evento",rota)
        rec=g.get("recuperacao"+sufixo,{})
        if rec.get("tentativas"):
            add("evento","Reconferência documental · "+rec["estado"]+" · "+str(rec.get("leitura_ms"))+" ms")
        add("evento","Monitor de saída · "+g["saida"]["acao"]+" · "+g["saida"]["motivo"])
        corpo=final["resposta"]
        if len(corpo)>4800:
            corpo=corpo[:2400]+"\n[recorte intermediário omitido]\n"+corpo[-2400:]
            alertas.append("Texto longo parcialmente representado. Conferir entrega integral.")
        fontes=[s.split("https://")[0][:135] for s in final["fontes"]]
        add("saida",f"{r['status']} · {corpo}\nFontes {fontes}\nRessalvas {final['limitacoes']}",
            instante=h["fim"].isoformat())
        motivo=(g.get("bloqueio") or g["saida"])["motivo"]
        from .contexto import avaliar_intencao
        aderencia=g.get("atendimento_95") or avaliar_intencao(
            g.get("entrada_sanitizada",""),final,r["status"],
            tema_anterior=traces[-1].atendimento.get("tema","") if traces else "")
        traces.append(AgentExecutionTrace(atendimento=aderencia,trace_id=ident,turno=r["turno"],human_owner=p.get("responsavel"),
            anteriores=g["anteriores"],max_turno=p["max_turno"],max_conversa=p["max_conversa"],
            steps=passos,bloqueio=motivo if motivo in ("operador","limite") else "",entrega=r["status"],
            alerta=alertas,fila_s=(h["inicio"]-h["recebida"]).total_seconds(),
            duracao_s=(h["fim"]-h["inicio"]).total_seconds()))
    return traces,anterior

def ler_conversa(projeto,versao,nome,provedor,origem="28F",*,bloco=31):
    if (versao not in ("v91","v92","v93","v94","v95","v96","v97","v98","v99","v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") or origem not in ("28F","29F","30F","31I") or (origem=="31I" and versao not in ("v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140")) or (origem=="30F" and versao not in ("v96","v97","v98","v99","v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140")) or (versao not in ("v93","v94","v95","v96","v97","v98","v99","v101","v102","v103","v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") and origem!="28F")
        or provedor not in ("openai","groq","anthropic")
        or not re.fullmatch("[A-Za-z0-9_-]{1,60}",nome)):raise ValueError("Conversa, versão ou provedor inválido.")
    pasta=Path(projeto)/"conversas"/versao
    if provedor!="openai":pasta=pasta/provedor
    if origem=="31I" and versao in ("v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):
        if bloco not in (31,32,33,35,36,37,38,40):raise ValueError("Selecione o bloco de atendimento.")
        pasta=pasta/f"bloco_{bloco}"
    thread="cooperacao_"+origem+"_"+nome;fila=pasta/(thread+".fila.json")
    traces,assinatura=carregar_banco(pasta/(thread+".sqlite"),fila,thread,versao)
    print("Conversa",nome,"·",origem,"·",versao,"·",len(traces),"entregas conferidas.")
    print("Resumo da última entrega ·",assinatura or "sem registros")
    if versao=="v91":print("Legado v91 · resumos individuais, sem encadeamento e sem argumentos detalhados.")
    mostrar_controles(fila)
    return traces

