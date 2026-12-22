"""Leitura e envio verificável de um lote. Não importa executores nem inicializa modelos."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from uuid import UUID, uuid5, NAMESPACE_URL
import json, re
from langsmith.utils import LangSmithNotFoundError
from .. import avaliacao_33 as av
from ..privacidade import mascarar
from .dataset_33 import validar, sincronizar, kv

LOTE_108="3d3399c5400f46ba856fd5dbc43d7860"
DIGEST_108="4c20d4ced8ea315b15c7d3d9621274410e1e4b11861519732e6b26afd1eaac04"

def conferir(lote):
    if lote.get("versao") not in ("v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") or not re.fullmatch("[0-9a-f]{32}",lote["id"]):
        raise ValueError("Identificação de lote inválida.")
    casos=validar(lote["dataset"])
    if not casos or [c["id"] for c in casos]!=[r["id"] for r in lote["resultados"]]:
        raise ValueError("O lote não corresponde ao conjunto de casos.")
    for linha in lote["resultados"]:
        for v in "AB":
            r=linha[v]
            if not (r.get("final") or r.get("falha")) or datetime.fromisoformat(r["fim"])<datetime.fromisoformat(r["inicio"]):
                raise ValueError("Resultado incompleto.")
    return lote

LOTE_109="e0682fcaa3a94e278f69d15b97bf9177"
DIGEST_109="5215a25e8d2fba98487a938c0967a26fd8e52fb854a1af42a0f07ff99be7c2d4"
HISTORICO={"v108":(LOTE_108,DIGEST_108),"v109":(LOTE_109,DIGEST_109)}

def carregar(base,origem="Automática",codigo=""):
    """Leitura dos lotes conhecidos, sem editar as pastas anteriores."""
    if origem not in ("Automática","v108","v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140"):raise ValueError("Versão fora do recorte.")
    base=Path(base)
    for versao in ("v140","v139","v138","v137","v136","v135","v134","v133","v132","v131","v130","v129","v128","v127","v126","v125","v124","v123","v122","v121","v120","v119","v118","v117","v116","v115","v114","v113","v112","v111","v110"):
        if origem not in ("Automática", versao):
            continue
        pasta = base if versao == "v140" else base.parent / versao
        lotes = [x for x in av.ler(pasta, "experimentos")
                 if x.get("versao") == versao and (not codigo or x["id"] == codigo)]
        if lotes:
            return conferir(max(lotes, key=lambda x: x["fim"]))
        if origem == versao:
            return None
    for ver in ("v109","v108"):
        uid,digest=HISTORICO[ver]
        if origem not in ("Automática",ver) or (codigo and codigo!=uid):continue
        for p in (base.parent/ver/"logs"/"avaliacao_33"/"experimentos").glob("*.json"):
            raw=p.read_bytes()
            if sha256(raw).hexdigest()==digest:
                lote=conferir(json.loads(raw))
                if lote["id"]==uid and lote["versao"]==ver:return lote
        if origem==ver or codigo==uid:raise ValueError("Lote original da "+ver+" ausente ou alterado. Verifique a montagem do Drive.")
    return None

def notas(linha,v):
    r=linha[v]
    for k,val in r["metricas"].items():
        if val is not None:
            yield k,int(val),r["nota"]["rationale"] if k=="resposta" else "Comparação determinística · "+k
    par=linha.get("pairwise",{})
    pref=par.get("vencedor")
    if pref:yield "preferencia",0.5 if pref=="tie" else int(pref==v),par["rationale"]


import asyncio, time
from threading import Thread
from contextlib import contextmanager

CAMPOS=["ID","PROJECT_ID","REFERENCE_EXAMPLE_ID","TRACE_ID","DOTTED_ORDER","END_TIME","INPUTS","OUTPUTS"]
ESPERAS=(0.5,1.0,2.0)

def _legado(cli,uid,projeto,inicio):
    try:return cli.read_run(uid,project_id=projeto,start_time=inicio)
    except LangSmithNotFoundError:return None

@contextmanager
def leitor(cli):
    """O Client 0.18 expõe runs.retrieve assíncrono. Um único laço isolado por operação no Colab."""
    if not hasattr(type(cli),"runs"):
        yield lambda *a:_legado(cli,*a)
        return
    recurso=cli.runs
    if not callable(getattr(recurso,"retrieve",None)):
        yield lambda *a:_legado(cli,*a)
        return
    loop=asyncio.new_event_loop()
    def trabalhador():
        asyncio.set_event_loop(loop)
        try:loop.run_forever()
        finally:
            pendentes=asyncio.all_tasks(loop)
            for tarefa in pendentes:tarefa.cancel()
            if pendentes:loop.run_until_complete(asyncio.gather(*pendentes,return_exceptions=True))
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.run_until_complete(loop.shutdown_default_executor())
            loop.close()
    thread=Thread(target=trabalhador,daemon=True)
    thread.start()
    async def obter(uid,projeto,inicio):
        return await recurso.retrieve(str(uid),project_id=str(projeto),start_time=inicio,selects=CAMPOS)
    def ler(uid,projeto,inicio):
        try:
            return asyncio.run_coroutine_threadsafe(obter(uid,projeto,inicio),loop).result(timeout=35)
        except Exception as erro:
            status=getattr(erro,"status_code",None)
            # Um 404 da interface nova também pode significar rota não habilitada.
            if status in (404,405,501):return _legado(cli,uid,projeto,inicio)
            if isinstance(erro,LangSmithNotFoundError):return None
            raise
    try:yield ler
    finally:
        loop.call_soon_threadsafe(loop.stop)
        thread.join()

def ler_run(cli,uid,projeto,inicio):
    with leitor(cli) as ler:return ler(uid,projeto,inicio)

def diferencas(run,uid,exemplo,projeto,x,saida,ordem):
    if run is None:return ["ausente"]
    falhas=[]
    for campo,valor in (("id",uid),("trace_id",uid),("reference_example_id",exemplo)):
        if str(getattr(run,campo,None))!=str(valor):falhas.append(campo)
    pr=getattr(run,"project_id",None) or getattr(run,"session_id",None)
    if str(pr)!=str(projeto):falhas.append("project_id")
    if not getattr(run,"end_time",None):falhas.append("end_time")
    if getattr(run,"dotted_order",None)!=ordem:falhas.append("dotted_order")
    if getattr(run,"inputs",None)!=x:falhas.append("inputs")
    entregue=getattr(run,"outputs",None)
    if isinstance(entregue,dict):
        # A API pode omitir um campo opcional nulo. Nunca ignorar uma resposta diferente.
        entregue=dict(entregue)
        for k in ("falha", "trace_original"):
            if k in saida and saida[k] is None:entregue.setdefault(k,None)
    if entregue!=saida:falhas.append("outputs")
    return falhas

def conferir_run(*args):
    dif=diferencas(*args)
    if dif:raise ValueError("Conferência do run · "+", ".join(dif))

def _item(lote,linha,v):
    nome="M01-D02-33-"+lote["id"]+"-"+v
    uid=uuid5(NAMESPACE_URL,nome+"/"+linha["id"])
    r=linha[v]
    inicio=datetime.fromisoformat(r["inicio"]).astimezone(timezone.utc)
    ordem=inicio.strftime("%Y%m%dT%H%M%S%fZ")+str(uid)
    return dict(id=str(uid),nome=nome,caso=linha["id"],variante=v,inicio=r["inicio"],dotted_order=ordem,
        estado="pendente",etapa="projeto",feedback=[],feedback_esperados=len(list(notas(linha,v))),
        feedback_confirmados=0,feedback_enviados=0,feedback_ok=False,tentativas=0,divergencias=[])

def _pontuar(cli,item,linha,pr,gravar,esperas):
    uid=UUID(item["id"])
    esperadas={uuid5(uid,k):(k,pt,comentario) for k,pt,comentario in notas(linha,item["variante"])}
    item["feedback"]=[str(i) for i in esperadas]
    def listar():
        item["etapa"]="reler notas"
        atuais={str(f.id):f for f in cli.list_feedback(run_ids=[uid])}
        faltar=[];erradas=[];ok=0
        for fid,(k,pt,_) in esperadas.items():
            f=atuais.get(str(fid))
            if f is None:faltar.append(fid)
            elif str(f.run_id)!=str(uid) or f.key!=k or f.score!=pt:erradas.append(k)
            else:ok+=1
        item.update(feedback_confirmados=ok,notas_ausentes=[esperadas[i][0] for i in faltar],
                    notas_divergentes=erradas,feedback_ok=ok==len(esperadas))
        return faltar
    faltam=listar()
    if gravar and not item["notas_divergentes"]:
        for fid in faltam:
            chave,pontos,comentario=esperadas[fid]
            item["etapa"]="enviar nota "+chave
            cli.create_feedback(run_id=uid,trace_id=uid,key=chave,score=pontos,comment=mascarar(comentario),
                session_id=pr.id,start_time=datetime.fromisoformat(item["inicio"]),feedback_id=fid)
            item["feedback_enviados"]+=1
        if faltam:
            item["etapa"]="concluir envio das notas"
            cli.flush()
            for demora in (0,*esperas):
                if demora:time.sleep(demora)
                if not listar() or item["notas_divergentes"]:break
    item["etapa"]="concluído" if item["feedback_ok"] else "notas pendentes"

def _processar(cli,ler,pr,ds,c,linha,item,gravar,esperas):
    v=item["variante"]
    r=linha[v]
    uid=UUID(item["id"])
    exemplo=UUID(ds["exemplos"][c["id"]])
    inicio=datetime.fromisoformat(item["inicio"]).astimezone(timezone.utc)
    x,_=kv(c)
    saida=mascarar(dict(resposta=r.get("final"),ferramentas=r.get("sinais",{}).get("tools"),
                        trace_original=r.get("trace_id"),falha=r.get("falha")))
    item.update(exemplo=str(exemplo),projeto=str(pr.id),etapa="consulta inicial")
    run=ler(uid,pr.id,inicio)
    item.update(reutilizado=run is not None,encontrado=run is not None)
    if run is None and gravar:
        item["etapa"]="criar execução"
        cli.create_run(name="Atendimento previdenciário "+v,project_name=item["nome"],run_type="chain",
            id=uid,trace_id=uid,dotted_order=item["dotted_order"],reference_example_id=exemplo,inputs=x,outputs=saida,
            start_time=inicio,end_time=datetime.fromisoformat(r["fim"]),error=r.get("falha"),
            extra={"metadata":{"case_id":c["id"],"agent_run":r.get("run_id"),"versao":ds["versao_lote"],
                   "duracao_alvo_s":r.get("duracao_s"),"contexto_ids":r.get("contexto_ids",[])}})
        item["envio_solicitado"]=True
        item["etapa"]="concluir envio da execução"
        cli.flush()
    item["etapa"]="reler execução"
    for n,demora in enumerate((0,*esperas)):
        if demora:time.sleep(demora)
        item["tentativas"]+=1
        if n or (run is None and gravar):run=ler(uid,pr.id,inicio)
        item["encontrado"]=run is not None
        dif=diferencas(run,uid,exemplo,pr.id,x,saida,item["dotted_order"])
        item["divergencias"]=dif
        if not dif:break
        if not gravar and run is None:break
        if set(dif)&{"id","trace_id","project_id"}:break
    if dif:
        item["estado"]="ausente" if run is None else "divergente"
        item["detalhe"]="Campos a conferir · "+", ".join(dif)
        return
    item.update(estado="run confirmado",etapa="consultar notas")
    _pontuar(cli,item,linha,pr,gravar,esperas)


def _falha(exc,etapa):
    # Só dados classificados. As exceções do SDK podem conter requisição, texto, URL ou chave.
    codigo=getattr(exc,"status_code",None)
    if not isinstance(codigo,int):codigo=getattr(getattr(exc,"response",None),"status_code",None)
    detalhe="Falha ao "+etapa+". "
    if codigo in (401,403):detalhe+="Confira o Secret e o acesso ao projeto."
    elif codigo==429:detalhe+="Aguarde antes de consultar a cota novamente."
    elif isinstance(exc,TimeoutError):detalhe+="Tempo esgotado. Consulte o lote antes de reenviar."
    elif isinstance(exc,ValueError):detalhe+="Formato ou valor recusado. Confira os campos e a versão do SDK."
    else:detalhe+="Preserve o lote. Verifique a conexão e o acesso antes de reenviar."
    return dict(erro=type(exc).__name__,http=codigo if isinstance(codigo,int) else None,detalhe=detalhe)

def resumo(r):
    itens=r["runs"]
    r.update(encontradas=sum(bool(i.get("encontrado")) for i in itens),
        confirmadas=sum(i["estado"]=="run confirmado" for i in itens),
        reutilizadas=sum(bool(i.get("reutilizado")) and i["estado"]=="run confirmado" for i in itens),
        notas_esperadas=sum(i["feedback_esperados"] for i in itens),
        notas_confirmadas=sum(i["feedback_confirmados"] for i in itens))
    if (len(itens)==r["esperados"]==r["confirmadas"] and all(i["feedback_ok"] for i in itens)
        and not r.get("erro")):r["estado"]="confirmado"
    return r

def executar(base,cli,lote,*,gravar=False,esperas=ESPERAS):
    conferir(lote)
    ver=lote["versao"]
    if ver in HISTORICO and lote!=carregar(base,ver,HISTORICO[ver][0]):
        raise ValueError("Use o arquivo original intacto de "+ver+".")
    itens=[_item(lote,l,v) for v in "AB" for l in lote["resultados"]]
    recibo=dict(lote=lote["id"],versao=ver,publicador="v140",projetos={},runs=itens,
        operacao="retomada" if gravar else "consulta",estado="parcial",esperados=len(itens),
        inicio=datetime.now(timezone.utc).isoformat())
    item=None
    etapa="conferir dataset"
    try:
        ds=sincronizar(cli,lote["dataset"],somente_leitura=not gravar)
        recibo["dataset"]=ds
        ds=dict(ds,versao_lote=ver)
        projetos={}
        etapa="iniciar leitura"
        with leitor(cli) as ler:
            for i,item in enumerate(itens):
                v=item["variante"]
                indice=i%len(lote["resultados"])
                nome=item["nome"]
                if v not in projetos:
                    item["etapa"]="consultar projeto"
                    try:pr=cli.read_project(project_name=nome)
                    except LangSmithNotFoundError:
                        pr=None
                        if gravar:
                            item["etapa"]="criar projeto"
                            pr=cli.create_project(project_name=nome,reference_dataset_id=UUID(ds["dataset_id"]),
                                metadata=dict(variante=v,versao=ver,lote=lote["id"],config=lote["config"]))
                    projetos[v]=pr
                    if pr is not None:recibo["projetos"][v]=str(pr.id)
                pr=projetos[v]
                if pr is None:
                    item.update(estado="projeto ausente",detalhe="Nenhuma execução neste projeto.")
                    continue
                if str(pr.reference_dataset_id)!=ds["dataset_id"]:
                    item.update(estado="divergente",divergencias=["reference_dataset_id"],
                                detalhe="Projeto associado a outro dataset. Sem gravação.")
                    continue
                _processar(cli,ler,pr,ds,lote["dataset"][indice],lote["resultados"][indice],item,gravar,esperas)
        return recibo
    except Exception as exc:
        info=_falha(exc,item["etapa"] if item else etapa)
        if item:item.update(info)
        recibo.update(info)
        raise
    finally:
        recibo["fim"]=datetime.now(timezone.utc).isoformat()
        av.salvar(base,"recibos",resumo(recibo))

def consultar(base,cli,lote):
    return executar(base,cli,lote,gravar=False)

def publicar(base,cli,lote):
    return executar(base,cli,lote,gravar=True)

def recibos(base,lote):
    todos=[]
    for pasta in dict.fromkeys((Path(base).parent/"v109", Path(base).parent/"v110", Path(base).parent/"v111", Path(base).parent/"v112", Path(base).parent/"v113", Path(base).parent/"v114", Path(base).parent/"v115", Path(base).parent/"v116", Path(base).parent/"v117", Path(base).parent/"v118", Path(base).parent/"v119", Path(base).parent/"v120", Path(base).parent/"v121", Path(base).parent/"v122", Path(base).parent/"v123", Path(base).parent/"v124", Path(base).parent/"v125", Path(base).parent/"v126", Path(base))):
        if pasta==Path(base) and Path(base).name=="v109" and todos:continue
        todos.extend(r for r in av.ler(pasta,"recibos") if r.get("lote")==lote["id"])
    return sorted(todos,key=lambda r:r.get("fim",""))

def exibir_recibo(r):
    print("Operação",r.get("operacao","anterior"),"·",r["estado"],"· lote",r["lote"])
    print("Encontradas",r.get("encontradas","—"),"· confirmadas",r.get("confirmadas",0),"/",r["esperados"],
          "· reutilizadas",r.get("reutilizadas",0),"· notas",r.get("notas_confirmadas",0),"/",r.get("notas_esperadas","—"))
    for i in r["runs"]:
        print(i["variante"],i["caso"],"·",i["estado"],"·",i.get("etapa",""),"· notas",
              i.get("feedback_confirmados",0),"/",i.get("feedback_esperados","—"),
              i.get("detalhe",""),i.get("notas_ausentes") or "",i.get("notas_divergentes") or "")
    if r.get("erro"):print(r["erro"],r.get("http") or "",r.get("detalhe","Consulte primeiro em modo de leitura."))

