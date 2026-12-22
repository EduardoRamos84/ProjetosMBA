"""Aula 8, 2.1 e 2.2. Limites por atendimento e nova instrução apenas para contrato inválido."""
import asyncio
from concurrent.futures import Future
from contextlib import contextmanager
from contextvars import ContextVar, copy_context
from threading import Lock, Thread
from time import monotonic
from math import ceil,isfinite
from copy import deepcopy
import re
from pydantic import ValidationError
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import SystemMessage,ToolMessage
from langchain_core.runnables.config import merge_configs
from .resiliencia_37 import Prazo,causa
from .controle_consenso import Consumo

ATUAL=ContextVar("atendimento_38",default=None)
CANAIS={"consulta_api_cadprev":"api","identificar_municipio":"api",
    "consulta_csv_cadprev":"csv","consulta_vetorial":"vetor",
    "consulta_texto":"pdf","consultar_fonte_oficial_web":"web"}
ESTRATEGIAS=("original","contrato_estrito","exemplo_estrutural")

def politica(api=15,csv=15,vetor=30,pdf=30,web=45,especialista=45,tentativas=3,
             extras=2,operacoes=32,tarifas=None):
    op=dict(api=api,csv=csv,vetor=vetor,pdf=pdf,web=web,especialista=especialista)
    def valido(v):
        return type(v) in (int,float) and isfinite(v) and v>0
    if any(not valido(x) or x>540 for x in op.values()):
        raise ValueError("Prazo inválido.")
    for v,a,b in ((tentativas,1,3),(extras,0,2),(operacoes,1,100)):
        if type(v)!=int or not a<=v<=b:raise ValueError("Orçamento inválido.")
    if tarifas is None:tarifas={}
    if not isinstance(tarifas,dict) or any(k not in ("normativo","demais") or
        not isinstance(p,(list,tuple)) or len(p)!=2 or not all(valido(x) for x in p)
        for k,p in tarifas.items()):raise ValueError("Confira as tarifas de entrada e saída.")
    return dict(**op,tentativas=tentativas,extras=extras,operacoes=operacoes,tarifas=tarifas)

class Limite38(RuntimeError):
    pass

async def vigiar(funcao,segundos,evento):
    """O encerramento da espera não garante cancelamento da cobrança remota."""
    if segundos<=0:raise Prazo()
    tarefa=asyncio.create_task(funcao())
    try:
        return await asyncio.wait_for(tarefa,timeout=segundos)
    except asyncio.TimeoutError as erro:
        evento["cancelada_localmente"]=tarefa.cancelled()
        raise Prazo() from erro

def sob_vigilancia(funcao,segundos,evento):
    """Chamadas síncronas usam uma thread isolada. Nenhum resultado tardio retorna ao grafo."""
    futuro=Future()
    ctx=copy_context()
    def rodar():
        try:
            valor=funcao()
            if asyncio.iscoroutine(valor):
                from .ciclo_129 import executar as no_ciclo
                pendente=valor
                try:
                    valor=no_ciclo(lambda saldo:vigiar(lambda:pendente,saldo,evento),segundos,evento)
                except BaseException:
                    import inspect
                    if inspect.getcoroutinestate(pendente)==inspect.CORO_CREATED:pendente.close()
                    raise
            futuro.set_result(valor)
        except BaseException as erro:futuro.set_exception(erro)
    if segundos<=0:raise Prazo()
    Thread(target=ctx.run,args=(rodar,),daemon=True).start()
    try:return futuro.result(timeout=segundos)
    except TimeoutError as erro:
        if not futuro.done():evento["descartar_retorno_tardio"]=True
        raise Prazo() from erro

def diagnostico(retorno):
    if not isinstance(retorno,ToolMessage):return "ok"
    a=retorno.artifact if isinstance(retorno.artifact,dict) else {}
    if a.get("retida_28"):return "veto"
    if retorno.name=="consulta_csv_cadprev":
        from .criterios_127 import situacao_csv
        if situacao_csv(retorno):return "ok"
    from .ajustes_125 import classificar_servico
    s=classificar_servico(str(a.get("diagnostico_95",""))+" "+retorno.text)
    if s=="tempo_esgotado":return "prazo_esgotado"
    if s!="sem_diagnostico" and retorno.name=="consulta_api_cadprev":return s
    if retorno.status=="error" or a.get("erro"):return "falha_tecnica"
    if a.get("sem_evidencia") or a.get("so_pista") or a.get("opcoes"):return "sem_prova"
    return "ok"

def tipo(erro):
    if isinstance(erro,Limite38):return "orcamento"
    if isinstance(erro,RuntimeError) and str(erro)=="Event loop is closed":return "ciclo_fechado"
    if getattr(erro,"code",None) in range(500,600):return "falha_servidor"
    return causa(erro)

def mutar(mensagens,esquema,indice,erro):
    if indice==0:return list(mensagens)
    campos=", ".join(esquema.model_fields)
    texto=(f"Falha de estrutura anterior ({erro}). Entregue apenas o objeto JSON do contrato. "
        f"Respeite tipos e campos obrigatórios de {campos}. Preserve a instrução original, todas as "
        "restrições e as fontes. Não crie fatos, IDs ou autorizações.")
    if indice==2:
        texto+=(' Verifique cada campo e depois a cobertura. Exemplo de forma para um campo de '
                'lista de textos: {"campo":["texto"]}. Use somente nomes do contrato real. '
                'Devolva só o objeto final, sem explicar o processo.')
    if mensagens and isinstance(mensagens[0],SystemMessage):
        return [mensagens[0].model_copy(update={"content":mensagens[0].text+"\n"+texto}),*mensagens[1:]]
    return [SystemMessage(content=texto),*mensagens]

class Supervisor38:
    """Cada instância pertence a um único pedido. Os especialistas compartilham os limites."""
    def __init__(self,opcoes=None,turno=240,suspenso=lambda:False):
        self.op=politica(**(opcoes or {}))
        if type(turno) not in (float,int) or not 0<turno<=540:raise ValueError("Prazo do turno.")
        self.fim=monotonic()+turno
        self.suspenso=suspenso
        self.lock=Lock()
        self.eventos=[]
        self.extras=0
        self.encerrado=False
        self.motivo=""
        self.sequencia=0
    def conferir(self):
        if self.encerrado or self.suspenso():raise PermissionError()
        if monotonic()>=self.fim:
            self.motivo="prazo_turno"
            raise Prazo()
    def reservar(self,canal,papel,indice=0,grupo=None):
        with self.lock:
            self.conferir()
            if len(self.eventos)>=self.op["operacoes"]:
                self.motivo="limite_operacoes"
                raise Limite38()
            if indice:
                if self.extras>=self.op["extras"]:raise Limite38()
                self.extras+=1
            if grupo is None:
                self.sequencia+=1
                grupo=self.sequencia
            evento=dict(operacao=grupo,canal=canal,papel=papel,tentativa=indice+1,
                estrategia=ESTRATEGIAS[indice],resultado="pendente",ms=None,
                limite_s=min(self.op[canal],self.fim-monotonic()),tokens=None,usd=None)
            self.eventos.append(evento)
            return evento
    def executar(self,e,funcao,contador=None):
        inicio=monotonic()
        try:
            self.conferir()
            saldo=min(e["limite_s"],self.fim-inicio)
            valor=sob_vigilancia(funcao,saldo,e)
            self.conferir()
            if monotonic()-inicio>saldo:raise Prazo()
            e["resultado"]=diagnostico(valor)
            return valor
        except Exception as erro:
            e["resultado"]=tipo(erro)
            raise
        finally:
            e["ms"]=round((monotonic()-inicio)*1000,3)
            if contador is not None:
                e.update(entrada=contador.entrada,saida=contador.saida,tokens=contador.total)
                tarifa=self.op["tarifas"].get("normativo" if e["papel"]=="normas" else "demais")
                if tarifa and None not in (contador.entrada,contador.saida):
                    e["usd"]=(tarifa[0]*contador.entrada+tarifa[1]*contador.saida)/1e6
    def modelo(self,papel,cliente,esquema,mensagens,config,adaptar=True,*,revisao=False):
        reparo = ''
        anterior=""
        grupo=None
        for i in range(self.op["tentativas"] if adaptar else 1):
            entrada=mutar(mensagens,esquema,i,anterior)
            if reparo:
                entrada[0] = entrada[0].model_copy(update={"content":entrada[0].text+"\n"+reparo})
            medidor=Consumo()
            cfg=merge_configs(config or {},dict(callbacks=[medidor]))
            if config and config.get("run_name"):cfg["run_name"]=config["run_name"]
            e=self.reservar("especialista",papel,i,grupo)
            grupo=e["operacao"]
            try:
                def chamar():
                    if asyncio.iscoroutinefunction(getattr(cliente,"ainvoke",None)):return cliente.ainvoke(entrada,config=cfg)
                    return cliente.invoke(entrada,config=cfg)
                dado=self.executar(e,chamar,medidor)
                if dado is None:raise OutputParserException("Estrutura vazia.")
                validado=esquema.model_validate(dado)
                self.conferir()
                return validado
            except (OutputParserException,ValidationError) as erro:
                anterior=e["resultado"]=tipo(erro)
                if revisao and papel=="router":
                    from .revisao_triagem import diagnosticar
                    erros, instrucao = diagnosticar(erro, esquema)
                    if erros:e["validacao_40"]=erros
                    # Uma única reclassificação. O mesmo orçamento, prazo e matriz continuam valendo.
                    if reparo:raise
                    if (i==0 and adaptar and anterior=="invariante" and instrucao
                            and self.op["tentativas"]>1 and self.extras<self.op["extras"]):
                        e["reclassificacao_40"]=True
                        reparo=instrucao
                        continue
                if anterior not in ("formato_invalido","estrutura_invalida") or not adaptar or i+1>=self.op["tentativas"]:raise
    def relatorio(self):
        with self.lock:
            eventos=deepcopy(self.eventos)
        return dict(eventos=eventos,limites=deepcopy(self.op),motivo=self.motivo,**metricas(eventos))

@contextmanager
def escopo(opcoes=None,turno=240,suspenso=lambda:False):
    s=Supervisor38(opcoes,turno,suspenso)
    token=ATUAL.set(s)
    try:yield s
    finally:
        s.encerrado=True
        ATUAL.reset(token)

def extrair(papel,cliente,esquema,mensagens,config,*,revisao=False):
    s=ATUAL.get()
    if s:return s.modelo(papel,cliente,esquema,mensagens,config,revisao=revisao)
    return esquema.model_validate(cliente.invoke(mensagens,config=config))

def ler(chamada,invocar,origem=None):
    """Nenhuma chamada alternativa é executada aqui. O Router autoriza o novo pedido."""
    s=ATUAL.get()
    if s is None:return invocar()
    nome=chamada["name"]
    canal=CANAIS[nome]
    e=None
    try:
        e=s.reservar(canal,nome)
        if origem and canal=="csv" and any(x["operacao"]==origem and x["papel"]=="consulta_api_cadprev" and
                x["resultado"] in ("falha_servidor","prazo_esgotado") for x in s.eventos):
            e["contingencia_de"]=origem
        valor=s.executar(e,invocar)
        if not isinstance(valor,ToolMessage) or valor.name!=nome or valor.tool_call_id!=chamada["id"]:
            e["resultado"]="vinculo"
            raise ValueError("Leitura de outra chamada.")
        if nome=="consulta_api_cadprev" and e["resultado"] in ("prazo_esgotado","falha_servidor"):
            valor=valor.model_copy(update={"artifact":{**(valor.artifact if isinstance(valor.artifact,dict) else {}),
                "incidente_38":e["resultado"],"operacao_38":e["operacao"]}})
        return valor
    except (OSError,Prazo,Limite38) as erro:
        if isinstance(erro,PermissionError):raise
        motivo=tipo(erro)
        return ToolMessage(name=nome,tool_call_id=chamada["id"],status="error",
            content="Leitura indisponível · "+motivo,
            artifact=dict(incidente_38=motivo,operacao_38=(e or {}).get("operacao"),sem_evidencia=True))

def metricas(eventos):
    tempos=sorted(x['ms'] for x in eventos if x.get("ms") is not None)
    total=len(tempos)
    vencidos=sum(x['resultado']=="prazo_esgotado" for x in eventos)
    extras=[x for x in eventos if x['tentativa']>1]
    falhas={x['operacao'] for x in eventos if x['tentativa']==1 and (x['resultado'] in ("estrutura_invalida","formato_invalido") or x.get("reclassificacao_40"))}
    recuperadas={x['operacao'] for x in extras if x['resultado']=="ok"} & falhas
    reservas=[x for x in eventos if x.get("contingencia_de")]
    def soma(k):
        return None if any(x.get(k) is None for x in extras) else sum(x[k] for x in extras)
    return dict(chamadas=total,timeouts=vencidos,taxa_timeout=round(100*vencidos/total,2) if total else None,
        p99_ms=tempos[ceil(.99*total)-1] if total else None,contingencias=len(reservas),
        taxa_contingencia=round(100*len(reservas)/total,2) if total else None,
        retornos_alternativos=sum(e["resultado"]=="ok" for e in reservas),repeticoes=len(extras),
        erros_formato=len(falhas),recuperacoes=len(recuperadas),
        taxa_recuperacao=round(100*len(recuperadas)/len(falhas),2) if falhas else None,
        tokens_adicionais=soma("tokens"),usd_adicionais=soma("usd"))


def oferecer(state,pedido,retornos):
    """Pedir ao planejador cadastral o plano de reserva antes de gastar outra chamada."""
    s=ATUAL.get()
    if not s or not pedido or s.motivo:return
    from .estabilidade_130 import reserva as preparar_reserva
    direto=preparar_reserva(state,pedido,retornos)
    if direto:return direto
    if len(pedido.tool_calls)!=1:return
    c=pedido.tool_calls[0]
    m=retornos.get(c["id"])
    a=m.artifact if m and isinstance(m.artifact,dict) else {}
    if a.get("incidente_38")!="prazo_esgotado" or c["name"]!="consulta_api_cadprev":return
    from .autonomia_35 import planejar
    from langchain_core.messages import AIMessage
    novo=planejar(state,AIMessage(content=""))
    if novo and novo.tool_calls:
        reserva=contingencia(state,pedido,retornos,novo)
        if reserva.response_metadata.get("contingencia_38"):return reserva

def contingencia(state,pedido,retornos,novo):
    """O Supervisor só pode oferecer o CSV em rota cadastral já autorizada e no mesmo recorte."""
    s=ATUAL.get()
    if not s or len(pedido.tool_calls)!=1 or s.motivo:return novo
    from .autonomia_35 import API,CSV,vigentes,restrito,tentativas
    c=pedido.tool_calls[0]
    m=retornos.get(c["id"])
    a=m.artifact if m and isinstance(m.artifact,dict) else {}
    args=c["args"]
    if (c["name"]!=API or args.get("tipo_consulta")!="draa" or args.get("fonte_draa","automatica")!="automatica"
        or not a.get("operacao_38") or a.get("incidente_38") not in ("falha_servidor","prazo_esgotado")
        or a.get("retida_28") or a.get("quadro_api") or not m or m.tool_call_id!=c["id"]):return novo
    g=state.get("guarda_28") or {}
    if g.get("bloqueio") or (state.get("correcao_21") or {}).get("ativa"):return novo
    itens=vigentes(state)
    if not itens:return novo
    q,ls=tentativas(state["messages"])
    if restrito(q,itens) or any(i.get("filter_sources") for i in itens) or any(t.name==CSV for t in ls):return novo
    if not any(t.tool_call_id==c["id"] and t.name==API for t in ls):return novo

    if len(novo.tool_calls)!=1 or novo.tool_calls[0]["name"]!=CSV:return novo
    b=novo.tool_calls[0]["args"]
    from .governanca import normal
    if not args.get("ente") or not args.get("uf") or not args.get("exercicio"):return novo
    if not b.get("exercicio"):return novo
    if any(normal(str(b.get(k) or args[k]))!=normal(str(args[k])) for k in ("ente","uf","exercicio")):return novo
    if b.get("categoria","Todas") not in ("Todas",args.get("categoria","Todas")):return novo
    return novo.model_copy(update={"response_metadata":{**novo.response_metadata,"contingencia_38":a["operacao_38"]}})

def incidentes_descartaveis(atual,lidas):
    """Isolar apenas uma expiração técnica expressamente ligada ao CSV do mesmo recorte."""
    from langchain_core.messages import AIMessage
    falhas=[m for m in lidas if m.status=="error"]
    if len(falhas)!=1 or len(lidas)!=2:return lidas
    m=falhas[0]
    a=m.artifact if isinstance(m.artifact,dict) else {}
    if (m.name!="consulta_api_cadprev" or a.get("incidente_38")!="prazo_esgotado" or not a.get("operacao_38")
        or a.get("retida_28") or not a.get("sem_evidencia")):return lidas
    csv=next((t for t in lidas if t.name=="consulta_csv_cadprev"),None)
    if not csv or not isinstance(csv.artifact,dict):return lidas
    pedidos=[(p,c) for p in atual if isinstance(p,AIMessage) for c in p.tool_calls]
    if not any(p.response_metadata.get("contingencia_38")==a["operacao_38"] and c["id"]==csv.tool_call_id for p,c in pedidos):return lidas
    ente=csv.artifact.get("ente") or {}
    from .governanca import normal
    for p,c in pedidos:
        b=c["args"]
        if (c["id"]==m.tool_call_id and c["name"]==m.name and b.get("tipo_consulta")=="draa" and
            b.get("fonte_draa","automatica")=="automatica" and normal(b.get("ente") or "")==normal(ente.get("municipio") or "") and
            b.get("uf")==ente.get("uf") and str(b.get("exercicio"))==str(csv.artifact.get("exercicio")) and
            b.get("categoria") in ("Ente","Todas")):return [csv]
    return lidas

def painel(registros,detalhar=False):
    """Leitura de métricas apenas. Operações têm identidade local ao turno."""
    todos=[]
    for i,a in enumerate(registros):
        rel=a.get("resiliencia_38")
        if not rel:continue
        print("Turno",a.get("turno"),"· entrega",a.get("status"),"·",rel["motivo"] or "sem veto de prazo")
        for e in rel["eventos"]:
            todos.append({**e,"operacao":(i,e["operacao"])})
            if detalhar:print(e["papel"],e["estrategia"],"·",e["resultado"],"·",e["ms"],"ms · tokens",e["tokens"])
    if not todos:print("Sem entregas com métricas nesta seleção. As interrupções são lidas separadamente nos rastros locais.")
    resumo=metricas(todos)
    print("Amostra local · P99 em ms · taxas em % · None indica dado indisponível")
    print(resumo)
    return resumo
