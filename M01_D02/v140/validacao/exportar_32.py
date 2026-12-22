"""32K e 32.4 · Somente leitura do SDK. Um pacote por trace, sem dados livres da conversa."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import json
import math
import re
from v140 import observacao_32 as obs

# Listas fechadas. Não copiar outputs, inputs, mensagens de exceção, tags ou metadados arbitrários.
NOMES=set("""agente_previdenciario simulacao_rpc_timeout simulacao_rpc_controle conferir_entrada_26
conferir_resposta consulta_vetorial consultar_acervo consultar_supabase controle_entrada coordenar_cadastro
coordenar_normas descobrir_capacidade entregar enviar_a2a equipe_cadastral equipe_normativa ferramentas
grafo_previdenciario preemptive_pii_mask receber_a2a supervisionar_atendimento triagem triagem_previdenciaria
vigiar_delegacao consulta_texto identificar_municipio consulta_api_cadprev consulta_csv_cadprev
consultar_fonte_oficial_web gpt-6-luna gpt-6.1-terra gpt-4o-mini node chain tool llm""".split())
NOMES.update(v+"_"+e for v in ("v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") for e in ("supervisor","cadastro","normas"))
NOMES.update("agent_router despacho_35 memoria_35 esclarecer_35 blocked_handler".split())
ETAPAS=set("agent_router planejamento triagem vetorial entrega rpc web juiz_entrada juiz_saida".split())
FERRAMENTAS_40={"agenttool_cadastro","agenttool_normas","agenttool_temporal"}
NOMES.update(FERRAMENTAS_40 | {"triagem_referencia_41"})
ETAPAS.update(n+"_"+op for n in FERRAMENTAS_40 for op in ("consulta","parecer")
              if (n,op)!=("agenttool_temporal","consulta"))
ESTADOS=set("aprovada parcial retida datada ok erro aberto pausa".split())|{"aguarda revisão"}
TIPOS={"node","chain","llm","tool"}
ERROS={"TimeoutError","RuntimeError","ValueError","HTTPError","ConnectionError","ReadTimeout","Exception"}

def uid(x):
    return str(UUID(str(x))) if x else None

def numero(x):
    return x if type(x) in (float,int) and math.isfinite(x) and x>=0 else None

def instante(x):
    if isinstance(x,str):
        x=datetime.fromisoformat(x)
    if not isinstance(x,datetime) or x.tzinfo is None:
        return None
    return x.astimezone(timezone.utc).isoformat()

def rotulo(x,permitidos,padrao="outro"):
    return x if isinstance(x,str) and x in permitidos else padrao

def marcas(lista):
    # Mesmos campos técnicos que o rastreador local permite no envio.
    t=obs.LocalSpanTracer()
    for m in lista or []:
        if isinstance(m,dict) and m.get("etapa") in ETAPAS:
            if m["etapa"].startswith("agenttool_"):
                ms=numero(m.get("duracao_ms",m.get("ms_router")))
                t.marcar(m["etapa"],estado=m.get("estado"),ms_router=ms or 0)
            else:t.marcar(m["etapa"],**{k:v for k,v in m.items() if k!="etapa"})
    return t.pacote()["marcas"]

def linha(chave,pai,nome,tipo,ms,erro,entrada,saida,total):
    categoria=str(erro or "").split(" ",1)[0]
    return dict(id=uid(chave),pai=uid(pai),nome=rotulo(nome,NOMES),tipo=rotulo(tipo,TIPOS),
                ms=numero(ms),erro=rotulo(categoria,ERROS,"erro") if erro else None,
                entrada=numero(entrada),saida=numero(saida),tokens=numero(total))

def locais(d):
    return [dict(linha(x["id"],x.get("pai") or d["trace_id"],x.get("nome"),x.get("tipo"),x.get("ms"),
                       x.get("erro"),x.get("in"),x.get("out"),x.get("tokens")),
                 inicio_ms=numero(x.get("inicio")),estado=rotulo(x.get("estado"),ESTADOS))
            for x in d.get("spans",[])]

def remoto(runs,raiz):
    itens=[]
    marcos=[]
    for r in runs:
        if uid(r.trace_id)!=raiz:
            continue
        meta=(r.extra or {}).get("metadata") or {}
        if uid(r.id)==raiz:
            marcos=marcas(meta.get("marcos"))
        uso=meta.get("usage_metadata") or {}
        tipo="node" if meta.get("tipo")=="node" and r.run_type=="chain" else r.run_type
        ms=round((r.end_time-r.start_time).total_seconds()*1000,3) if r.end_time and r.start_time else None
        x=linha(r.id,r.parent_run_id,r.name,tipo,ms,r.error,uso.get("input_tokens"),
                uso.get("output_tokens"),r.total_tokens if r.total_tokens is not None else uso.get("total_tokens"))
        itens.append(dict(x,inicio_utc=instante(r.start_time),fim_utc=instante(r.end_time)))
    return sorted(itens,key=lambda x:(x["inicio_utc"] or "",x["id"])),marcos

def conferir_arvore(raiz,itens,spans):
    pais={x["id"]:x["pai"] for x in itens}
    if len(pais)!=len(itens) or raiz not in pais or pais[raiz] is not None:
        return False
    if spans and pais!={raiz:None,**{x["id"]:x["pai"] for x in spans}}:
        return False
    for chave in pais:
        vistos=set()
        while chave!=raiz:
            if chave in vistos or chave not in pais:
                return False
            vistos.add(chave)
            chave=pais[chave]
    return True

def metricas(itens,ms):
    modelos=[x for x in itens if x["tipo"]=="llm"]
    def somar(k):
        return sum(x[k] for x in modelos) if all(x[k] is not None for x in modelos) else None
    return dict(latencia_raiz_ms=numero(ms),chamadas_llm=len(modelos),entrada=somar("entrada"),
                saida=somar("saida"),tokens_llm=somar("tokens"),erros=sum(bool(x["erro"]) for x in itens))

def diagnosticar(itens,marcos):
    problemas=[]
    for x in itens:
        if x["erro"] and x["tipo"]=="tool":
            problemas.append("Falha na ferramenta "+x["nome"]+" · "+x["erro"])
    esclarecer=any(x["etapa"]=="triagem" and x.get("esclarecer") is True for x in marcos)
    for m in marcos:
        if m["etapa"]=="web" and m.get("falha_web"):
            aviso="Ocorrência tratada na busca web · "+str(m["falha_web"])
            if aviso not in problemas:problemas.append(aviso)
        if m["etapa"]=="vetorial" and m.get("usado")=="fora do recorte":
            problemas.append("Consulta fora do recorte da base selecionada.")
        elif m["etapa"]=="vetorial" and (m.get("artigo") is False or m.get("selecionados")==0):
            problemas.append("Leitura vetorial sem confirmação do artigo ou sem trecho selecionado.")
        if m["etapa"]=="entrega" and m.get("fontes")==0:
            problemas.append("Pedido de esclarecimento. Aguardando confirmação." if esclarecer else
                             "Entrega sem fonte. Conferir o pedido e as limitações.")
    return problemas or ["Sem alerta específico nestes campos. A correção da resposta exige conferência."]

def url_trace(registro,raiz):
    url=registro.get("url") or ""
    if isinstance(url,str) and re.fullmatch(r"https://smith\.langchain\.com/o/[a-f0-9-]{36}/projects/p/[a-f0-9-]{36}/trace/"+raiz+"/run/"+raiz,url):
        return url
    return ""

def preparar(d,versao,cli,*,logs,langsmith,medidas,trajetoria,diagnostico,exibir=False,detalhar=True):
    raiz=uid(d["trace_id"])
    caso=rotulo(d.get("caso"),NOMES)
    status=rotulo(d.get("remoto"),{"desligado","confirmado","leitura pendente"},"sem confirmação")
    spans=locais(d)
    m=marcas(d.get("marcas"))
    e=dict(formato="32.4-1",versao=versao,trace_id=raiz,run_id=uid(d.get("run_id")),
           thread_id=uid(d.get("thread_id")),inicio_utc=instante(d["inicio_utc"]),caso=caso,
           turno=numero(d.get("turno")),estado=rotulo(d.get("estado"),ESTADOS),
           registros_esperados=numero(d.get("quantidade")),recibo_original=status,
           projeto=rotulo(d.get("projeto"),{"M01-D02-v104","M01-D02-v105","M01-D02-v106","M01-D02-v107","M01-D02-v108","M01-D02-v109","M01-D02-v110","M01-D02-v111","M01-D02-v112","M01-D02-v113","M01-D02-v114","M01-D02-v115","M01-D02-v116","M01-D02-v117","M01-D02-v118","M01-D02-v119","M01-D02-v120","M01-D02-v121","M01-D02-v122","M01-D02-v123","M01-D02-v124","M01-D02-v125","M01-D02-v126","M01-D02-v140"},None),
           releitura_sdk="desmarcada")
    if logs:
        e["local"]=dict(spans=spans,marcos=m,apenas_recibo=not d.get("local"),ms=numero(d.get("ms")))
    rr=[]; mr=[]
    consulta=dict(d,url=url_trace(d,raiz))
    if exibir:
        # A tela também usa os campos técnicos filtrados, sem links livres.
        tela=dict(e,ms=numero(d.get("ms")),marcas=m,remoto=status,local=bool(d.get("local")),
                  spans=[dict(x,erro=x["erro"] or "") for x in spans],url=consulta["url"])
        obs.mostrar_registro(tela,detalhar)
    if langsmith:
        if not d.get("projeto") or status=="desligado":
            e["releitura_sdk"]="sem envio registrado"
        elif cli is None:
            e["releitura_sdk"]="cliente indisponível"
        else:
            try:
                consulta["remoto"]="pendente"
                runs=obs.consultar_remoto(cli,consulta)
                rr,mr=remoto(runs,raiz)
                if versao=="v140" and d.get("thread_id") and runs:
                    ms={str(x.id):(x.extra or {}).get("metadata",{}) for x in runs}
                    meta=ms.get(str(raiz),{})
                    e["vinculo_117"]=dict(thread_em_todas=all(v.get("thread_id")==d["thread_id"] for v in ms.values()),
                        nome_presente=bool(meta.get("nome_conversa")),textos_no_lote=meta.get("textos_enviados") is True,
                        pausa=meta.get("pausa") is True)
                completo=(consulta["remoto"]=="confirmado" and len(rr)==len(runs)==e["registros_esperados"]
                          and conferir_arvore(raiz,rr,spans))
                e["releitura_sdk"]="confirmada" if completo else "incompleta ou divergente"
                e["langsmith"]=dict(runs=rr,marcos=mr,recebidos=len(rr))
                if exibir:
                    # A exibição e o JSON usam exatamente a mesma consulta ao SDK.
                    consulta["remoto"]="confirmado" if completo else "leitura pendente"
                    try:
                        from types import SimpleNamespace
                        vistos=[SimpleNamespace(id=x["id"],run_type="chain" if x["tipo"]=="node" else x["tipo"],
                            name=x["nome"],error=x["erro"],total_tokens=x["tokens"],
                            start_time=datetime.fromisoformat(x["inicio_utc"]) if x["inicio_utc"] else None,
                            end_time=datetime.fromisoformat(x["fim_utc"]) if x["fim_utc"] else None,
                            extra={"metadata":{"marcos":mr}}) for x in rr]
                        consulta["url"]=url_trace(consulta,raiz)
                        obs.mostrar_releitura(consulta,vistos,detalhar)
                    except Exception as exc:
                        print("Detalhe remoto indisponível ·",type(exc).__name__)
            except Exception as exc:
                e["releitura_sdk"]="falha de leitura"
                if exibir:print("Leitura remota não confirmada ·",type(exc).__name__)
    url=url_trace(consulta,raiz)
    if url:e["url"]=url
    if medidas:
        e["metricas"]={}
        if d.get("local"):
            e["metricas"]["local"]=metricas(spans,d.get("ms"))
        if rr:
            ms=next((x["ms"] for x in rr if x["id"]==raiz),None)
            e["metricas"]["sdk"]=metricas(rr,ms)
    fonte="local" if d.get("local") else "sdk" if rr else "sem dados"
    itens,marcos=(spans,m) if d.get("local") else (rr,mr)
    if trajetoria:
        e["trajetoria"]=dict(origem=fonte,marcos=marcos,etapas=[
            {k:x[k] for k in ("id","pai","tipo","nome","ms","erro")} for x in itens])
    if diagnostico:
        e["diagnostico"]=dict(origem=fonte,alertas=diagnosticar(itens,marcos) if itens or marcos else ["Sem dados."])
        if d.get("local") and rr:
            e["diagnostico"]["marcos_coincidem"]=m==mr
            e["diagnostico"]["tokens_locais_e_remotos"]=[metricas(l,None)["tokens_llm"] for l in (spans,rr)]
    return e

def salvar(e,pasta):
    dados=(json.dumps(e,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    arquivo=pasta/e["versao"]/e["trace_id"]/(sha256(dados).hexdigest()+".json")
    arquivo.parent.mkdir(parents=True,exist_ok=True)
    try:
        with arquivo.open("xb") as f:
            f.write(dados)
    except FileExistsError:
        if arquivo.read_bytes()!=dados:
            raise ValueError("Pacote existente divergente. Original preservado.")
    return arquivo

def exportar(*,versao="v140",conversa="",trace_id="",limite=12,logs=True,langsmith=True,
             medidas=True,trajetoria=True,diagnostico=True,gravar=True,
             registros=None,exibir=False,detalhar=True):
    """32K fornece os registros que selecionou. A 32.4 pode filtrá-los diretamente."""
    if versao not in ("v104","v105","v106","v107","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):
        raise ValueError("Escolha v104, v105, v106, v107, v108, v109, v110, v111, v112, v113, v114, v115, v116, v117, v118, v119, v120, v121, v122, v123, v124, v125, v126 ou v140.")
    if not any((logs,langsmith,medidas,trajetoria,diagnostico)):
        raise ValueError("Selecione ao menos um conteúdo.")
    base=Path(obs.__file__).resolve().parent
    pasta=base/"logs"/"exportacoes_32"
    if registros is None:
        dados=obs.ler(base.parent/versao/"logs",conversa=conversa.strip(),
                      trace_id=uid(trace_id.strip()) or "",limite=limite)
    else:
        dados=list(registros)
        if not dados and exibir:
            print("Nenhum registro com esses filtros. Confira o nome, o modo e a pasta logs da",versao)
    pacotes=[]
    cli=None
    if langsmith and any(d.get("projeto") and d.get("remoto")!="desligado" for d in dados):
        try:
            cli=obs.cliente()
        except Exception:
            print("SDK indisponível. Confira o Secret LANGSMITH_API_KEY e a conexão no Colab.")
    try:
        for d in dados:
            try:
                e=preparar(d,versao,cli,logs=logs,langsmith=langsmith,medidas=medidas,
                           trajetoria=trajetoria,diagnostico=diagnostico,exibir=exibir,detalhar=detalhar)
                if gravar:
                    try:
                        caminho=salvar(e,pasta)
                    except (ValueError,OSError) as exc:
                        print(e["trace_id"],"· falha na gravação ·",type(exc).__name__,
                              "· prévia preservada em memória. Confira a montagem do Drive.")
                        caminho="sem gravação"
                else:
                    caminho=None
                pacotes.append(e)
                print(e["trace_id"],"· turno",e["turno"],"· SDK",e["releitura_sdk"],
                      "· registros",(e.get("langsmith") or {}).get("recebidos","—"),"/",e["registros_esperados"],
                      "·",caminho or "prévia sem gravação")
                for aviso in e.get("diagnostico",{}).get("alertas",[]):print("  ",aviso)
            except (ValueError,TypeError,AttributeError,KeyError,OSError,OverflowError) as erro:
                print("Pacote não concluído ·",type(erro).__name__,"· confira o log e o destino.")
    finally:
        if cli is not None:cli.close()
    print(len(pacotes),"de",len(dados),"pacote(s) ·",sum(e["releitura_sdk"]=="confirmada" for e in pacotes),
          "releitura(s) confirmada(s) pelo SDK.")
    if not dados:print("Nenhum registro encontrado. Confira versão, conversa, identificador e montagem do Drive.")
    return pacotes
