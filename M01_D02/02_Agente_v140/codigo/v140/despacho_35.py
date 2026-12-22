"""Integração do Agent Router ao grafo hierárquico do atendimento."""
import json
from copy import deepcopy
from time import perf_counter
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.types import Command, interrupt
from .routing_35 import CAPABILITY_GRAPH, INSTRUCAO, Plano35, decidir

def areas(pares):
    permitidas=set()
    for p in pares:
        d=CAPABILITY_GRAPH.get((p["action"],p["resource"]))
        if d is None or d!=p["destino"]:
            return set()
        if d in ("C","C★","C+N","CO"):
            permitidas.add("cadastro")
        if d in ("N","N+T","C+N","CO"):
            permitidas.add("normas")
    return permitidas

def custeio_confirmado(contas,fontes):
    from .supervisao import conferir_patronal
    return bool(contas) and all(
        all(c.get(k) for k in ("cnpj","exercicio","plano","envio","base","leitura","origem")) and
        c["origem"] in fontes and c.get("resultado")=="confere" and
        conferir_patronal(c.get("parcela"),c.get("taxa"),c.get("total"))=="confere"
        for c in contas)

def mensagens(ns,state,*,triagem=False):
    # Apenas falas públicas do thread. Não reenviar ferramentas, credenciais ou estado interno.
    falas=ns["historico_publico_28"](state)
    historico=[]
    for f in falas[:-1]:
        if "pedido" in f:
            historico.append({"pedido":f["pedido"][:1400]})
        else:
            r=f["resposta"]
            historico.append({k:str(r[k])[:1200] for k in ("regime","assunto","resposta","fontes") if k in r})
    if len(historico)>24:
        historico=historico[:2]+historico[-22:]
    dados={"historico":historico, "pedido_atual":state["guarda_28"]["entrada_sanitizada"]}
    from .contexto_35 import anterior
    ref=anterior(state["messages"],ns["turno"](state["messages"])[0])
    if triagem:
        from .continuidade_124 import contexto_router,sinal
        dados["historico"]=contexto_router(historico,dados["pedido_atual"],ref)
        pista=sinal(dados["pedido_atual"])
        if pista:dados["dimensao_a_conferir"]=pista
    if not triagem and state["guarda_28"].get("ancora_37"):
        dados["instrucao_ancorada"]=state["guarda_28"]["ancora_37"]
    if ref:
        dados["referencia_da_sessao"]={k:v for k,v in ref.items() if k in ("ente","uf","turno","multiplo","tema","periodo","recurso") and v}
    from .continuidade_123 import mencao,referencia_proxima
    q=ns["turno"](state["messages"])[0]
    candidato=mencao(q)
    if candidato and not q.additional_kwargs.get("complemento_35"):
        tema=referencia_proxima(q,state["messages"],ref)
        if tema:
            dados["possivel_continuacao"]=dict(tema=tema,nome_mencionado=candidato[0],
                                                uf_explicita=candidato[1] or None)
    return HumanMessage(content=ns["proteger_28"](json.dumps(dados,ensure_ascii=False)))

class Router35:
    def __init__(self,ns):
        self.ns=ns

    def adicionar(self,g):
        g.add_node("controle_entrada",self.entrada,destinations=("agent_router","revisao_28","entregar"))
        g.add_node("agent_router",self.extrair)
        g.add_edge("agent_router","despacho_35")
        g.add_node("despacho_35",self.despachar,
                   destinations=("supervisionar_atendimento","blocked_handler","esclarecer_35","memoria_35"))
        g.add_node("memoria_35",self.memoria,destinations=("conferir_resposta","blocked_handler"))
        g.add_node("blocked_handler",self.encerrar)
        g.add_edge("blocked_handler","entregar")
        g.add_node("esclarecer_35",self.completar,destinations=("controle_entrada","entregar"))

    def entrada(self,state,config: RunnableConfig):
        c=self.ns["iniciar_controle_28"](state,config)
        if c.goto!="supervisionar_atendimento":
            return c
        return Command(update=c.update,goto="agent_router")

    def extrair(self,state,config: RunnableConfig):
        g=deepcopy(state["guarda_28"])
        inicio=perf_counter()
        try:
            esquema,regra=Plano35,INSTRUCAO
            if self.ns.get("BLOCO_ORIGEM") in (37,38,40):
                from .fidelidade_37 import Plano37, ANCORAGEM, ancorar
                esquema,regra=Plano37,INSTRUCAO+ANCORAGEM
            revisao=(self.ns.get("BLOCO_ORIGEM")==40 and g.get("entrada",{}).get("acao")=="permitir"
                     and not g.get("bloqueio") and not g.get("destino_humano"))
            if revisao:
                from .revisao_triagem import ORIENTACAO
                regra+=ORIENTACAO
            modelo=self.ns["triage_llm"](esquema)
            from .watchdog_38 import extrair
            resposta=extrair("router",modelo,esquema,[SystemMessage(content=regra),mensagens(self.ns,state,triagem=True)],config,revisao=revisao)
            if esquema is not Plano35:
                ancorar(g,resposta)
            plano=resposta.model_dump(include={"intents","pendencia"})
        except Exception:
            # A saída incompleta ou a indisponibilidade do modelo não dão acesso ao fluxo anterior.
            plano=None
        g["extracao_35"]=plano
        g["ms_35"]=round(1000*(perf_counter()-inicio),2)
        return {"guarda_28":g}

    def despachar(self,state):
        g=deepcopy(state["guarda_28"])
        from .contexto_35 import conciliar
        atual=self.ns["turno"](state["messages"])[0]
        plano,ref=conciliar(g.pop("extracao_35",None),atual,state["messages"])
        rota=decidir(plano) if plano else dict(status="indisponivel",motivo="falha",pares=[])
        from .autonomia_35 import pares_bloqueados
        rota["bloqueados"]=pares_bloqueados(rota)
        rota.update(pedido=g["pedido"],ms=g.pop("ms_35"),delegacoes=[])
        g["router_35"]=rota
        atual=self.ns["turno"](state["messages"])[0]
        if atual.id!=g["pedido"]:
            raise ValueError("O plano pertence a outro turno.")
        if rota["status"]=="autorizado":
            from .autonomia_35 import falta_ente
            if ref.get("origem") not in ("conversa","complemento") and falta_ente(atual,plano["intents"],state["messages"]):
                rota.update(status="esclarecer",motivo="ente")
        from .qualidade_117 import objeto_indefinido
        if objeto_indefinido(g.get("entrada_sanitizada",atual.text),rota):
            rota.update(status="esclarecer",motivo="ambiguidade")
            g["registro_ambiguo_117"]=True
        if atual.additional_kwargs.get("complemento_35"):
            if rota["status"]=="esclarecer" and rota["motivo"]=="ente":
                g["complemento_nao_resolvido_116"]=True
            rota["complemento_recebido"]=True
        if rota["status"]!="autorizado":
            return Command(update={"guarda_28":g},
                           goto="esclarecer_35" if rota["status"]=="esclarecer" else "blocked_handler")
        alvos=areas(rota["pares"])
        intencoes=Plano35.model_validate(plano).intents
        # Os filtros estruturados pertencem ao estado deste pedido. Não expor os valores na telemetria.
        g["recortes_35"]=[i.model_dump() for i in intencoes]
        def juntar(campo):
            return " e ".join(dict.fromkeys(getattr(i,campo) for i in intencoes if getattr(i,campo)))
        tema=juntar("filter_topic")
        entes=list(dict.fromkeys(i.filter_entity+("/"+i.filter_uf if i.filter_uf and "/" not in i.filter_entity else "")
                                for i in intencoes if i.filter_entity))
        tipo=("comparativa" if len(alvos)==2 or any(i.action=="comparar" for i in intencoes)
              else "cadastral" if "cadastro" in alvos else "conceitual" if not alvos or
              all(i.resource=="conceito_previdenciario" for i in intencoes) else "normativa")
        # O texto protegido segue intacto. O resumo transmite os filtros aos agentes que recebem a triagem.
        recortes=[]
        for i in intencoes:
            filtros={k.removeprefix("filter_"):v for k,v in i.model_dump().items()
                     if k.startswith("filter_") and v}
            recortes.append(i.action+" "+i.resource+" "+json.dumps(filtros,ensure_ascii=False))
        tri=self.ns["TriagemPrevidenciaria"](
            regime=juntar("filter_regime") or "A esclarecer",assunto=tema,ente=" e ".join(entes) or None,
            tipo_consulta=tipo,requer_equipe_cadastral="cadastro" in alvos,
            requer_equipe_normativa="normas" in alvos,requer_esclarecimento=False,
            resumo=" · ".join(dict.fromkeys(recortes)))
        update=dict(guarda_28=g,triagem=self.ns["omitir_cpf"](tri.model_dump()),
                    origem_triagem="Agent Router · Bloco "+str(self.ns.get("BLOCO_ORIGEM",35)),turno_triagem=atual.id,destino_triagem="")
        if ref:
            g["contexto_116"]=ref
            # O mesmo identificador evita transformar a retomada em uma segunda pergunta.
            atual=atual.model_copy(update={"additional_kwargs":{**atual.additional_kwargs,"referencia_116":ref}})
            update["messages"]=[atual]
        if alvos and len(intencoes)==1:
            from .autonomia_35 import planejar
            from .recorte import vinculo
            antiga=planejar({**state,**update,"messages":state["messages"]},None)
            if antiga and antiga.response_metadata.get("origem_35"):
                fonte=next(m for m in state["messages"] if isinstance(m,ToolMessage)
                           and m.tool_call_id==antiga.response_metadata["origem_35"])
                update["messages"]=[atual.model_copy(update={"additional_kwargs":{**atual.additional_kwargs,
                    "provas_retomadas_95":[vinculo(fonte)]}})]
                rota["reuso_turno"]=antiga.response_metadata["reuso_35"]
        return Command(update=update,goto="supervisionar_atendimento" if alvos else "memoria_35")

    def memoria(self,state,config: RunnableConfig):
        # O próprio Supervisor responde com a conversa visível, sem acionar provedores de pesquisa.
        ns=self.ns
        from .autonomia_35 import historico_extrativo
        obj=historico_extrativo(state)
        if obj is not None:
            return self.proposta_memoria(state,obj)
        try:
            modelo=ns["triage_llm"](ns["RespostaPrevidenciaria"])
            instrucao="Como Supervisor, use exclusivamente o histórico público desta sessão. Não adicione fatos nem invente referências. Se faltar informação, peça a referência."
            resp=modelo.invoke([SystemMessage(content=instrucao),mensagens(ns,state)],config=config)
            obj=ns["RespostaPrevidenciaria"].model_validate(resp)
        except Exception:
            g=deepcopy(state["guarda_28"])
            g["router_35"].update(status="indisponivel",motivo="falha")
            return Command(update={"guarda_28":g},goto="blocked_handler")
        return self.proposta_memoria(state,obj)

    def proposta_memoria(self,state,obj):
        ns=self.ns
        a=ns["auditoria_do_turno_21"](state)
        a["inicial"]=obj.model_dump()
        a["eventos"].append(ns["sup21"].evento("supervisionar_atendimento","conferir_resposta","proposta",revisao=0,turno=a["id"]))
        return Command(update={"auditoria_21":a,"candidata_21":AIMessage(content=obj.model_dump_json()),
                               "tarefa_22":{},"correcao_21":{}},goto="conferir_resposta")

    def completar(self,state):
        """O dado pertence ao mesmo pedido. Retomar nunca libera uma operação bloqueada."""
        g=state["guarda_28"]
        r=g["router_35"]
        q=self.ns["turno"](state["messages"])[0]
        vinculo=q.additional_kwargs.get("fila_26",{})
        if (r["status"]!="esclarecer" or r["motivo"]!="ente" or not vinculo.get("interativo_35")
                or q.additional_kwargs.get("complemento_35") or not q.id or q.id!=g["pedido"]):
            return Command(update=self.encerrar(state),goto="entregar")
        req={"tipo":"complemento_router_35","pedido_35":q.id,"municipio_uf":True,
             "pergunta":"Qual é o município e a UF? Informe Cidade/UF e clique em Responder à pausa."}
        from .contexto_35 import anterior, valido, resolver_confirmacao
        ref=anterior(state["messages"],q)
        from .continuidade_123 import mencao
        nome_novo=mencao(q)
        if nome_novo:
            req["pergunta"]="Confirme o município mencionado e sua UF no formato Cidade/UF."
        if not nome_novo and not ref.get("multiplo") and valido(ref.get("ente"),ref.get("uf")):
            req["ente_confirmavel"]=ref["ente"]+"/"+ref["uf"]
            req["pergunta"]+=" Para confirmar "+req["ente_confirmavel"]+", diga “mesmo ente”."
        volta=interrupt(req)
        if not isinstance(volta,dict) or any(volta.get(k)!=v for k,v in req.items()):
            raise ValueError("Complemento sem vínculo com a pergunta.")
        valor=volta.get("ente")
        if isinstance(valor,str):valor=resolver_confirmacao(req,valor)
        if not isinstance(valor,str) or not self.ns["formato_municipal_95"](valor):
            raise ValueError("Informe o município e a UF no formato Cidade/UF.")
        cidade,uf=valor.strip().rsplit("/",1)
        ente=cidade.strip()+"/"+uf.upper()
        # O reducer substitui a pergunta pelo mesmo ID. Repassar pelos controles
        # de entrada, extração estruturada e matriz, sem chamar especialista aqui.
        nova=q.model_copy(update={"content":q.text+"\nMunicípio informado pelo usuário · "+ente,
            "additional_kwargs":{**q.additional_kwargs,"complemento_35":ente}})
        return Command(update={"messages":[nova]},goto="controle_entrada")

    def encerrar(self,state):
        g=deepcopy(state["guarda_28"])
        if g["router_35"]["status"]=="esclarecer":
            g["esclarecimento_35"]=True
        else:
            g["bloqueio"]=self.ns["gov"].reter("ferramenta").model_dump()
        return {"guarda_28":g,"destino_28":""}

    def vigiar(self,state,config: RunnableConfig):
        # Ponto comum da delegação inicial, nova pesquisa, correção e complemento A2A.
        ns=self.ns
        g=deepcopy(state["guarda_28"])
        rota=g["router_35"]
        alvo=state["destino_28"]
        turno=ns["turno"](state["messages"])
        equipes=areas(rota["pares"])
        valido=(rota["status"]=="autorizado" and bool(equipes) and
                rota["pedido"]==g["pedido"]==turno[0].id==state.get("turno_triagem"))
        revisao=None
        if alvo=="cooperar":
            # A revisão só examina material retornado neste turno. Não cria uma nova ferramenta.
            revisao=("verificar","evidencias")
            permitido=bool(any(isinstance(m,ToolMessage) for m in turno) and
                           CAPABILITY_GRAPH.get(revisao)=="CO")
        else:
            papel={"equipe_cadastral":"cadastro","enviar_a2a":"normas"}.get(alvo)
            permitido=papel in equipes
            correcao=state.get("correcao_21") or {}
            escopo=alvo=="enviar_a2a" and state.get("modo_22")=="escopo"
            if correcao.get("ativa"):
                chamadas=[correcao["leitura"]] if correcao.get("leitura") else []
            elif not escopo and state.get("pedido_48") and state.get("entrada_48")==g["pedido"]:
                chamadas=list(ns["chamadas_abertas_48"](state).values())
            else:
                chamadas=[]
            if any(c.get("name") not in ns["responsavel_12"] for c in chamadas):
                permitido=False
            elif chamadas:
                lote=[c for c in chamadas if ns["area_da_chamada_48"](c)==papel]
                permitido=permitido and bool(lote)
                # A identificação é dependência auxiliar de uma busca local, nunca permissão genérica de cadastro.
                if (papel=="cadastro" and equipes=={"normas"} and lote and
                    all(c["name"]=="identificar_municipio" for c in lote)):
                    revisao=("identificar","ente_federativo")
                    permitido=CAPABILITY_GRAPH.get(revisao)=="C"
                elif papel=="cadastro" and equipes=={"normas"} and lote and not correcao.get("ativa"):
                    from .contexto_35 import apoio_normativo
                    par=("consultar","declaracao_previdenciaria")
                    if CAPABILITY_GRAPH.get(par)=="C" and apoio_normativo(state,chamadas,turno):
                        revisao=par
                        permitido=True
            # Uma explicação cadastral pode necessitar da leitura de uma orientação oficial.
            # Conferir a capacidade auxiliar e restringi-la à ferramenta web do mesmo escopo.
            if papel=="normas" and equipes=={"cadastro"} and len(rota["pares"])==1:
                p=rota["pares"][0]
                if (p["action"],p["resource"])==("explicar","dados_cadastrais"):
                    revisao=("pesquisar","legislacao")
                    permitido=bool(CAPABILITY_GRAPH.get(revisao)=="N" and not escopo and
                        ((chamadas and all(c.get("name")=="consultar_fonte_oficial_web" for c in chamadas))
                         or (not chamadas and any(isinstance(m,ToolMessage) and m.name=="consultar_fonte_oficial_web" for m in turno))))
        passo=dict(destino=alvo,autorizado=bool(valido and permitido))
        if revisao:
            passo["apoio"]=list(revisao)
        rota["delegacoes"].append(passo)
        if not passo["autorizado"]:
            rota.update(status="bloqueado",motivo="delegacao")
            return Command(update={"guarda_28":g},goto="blocked_handler")
        return ns["vigiar_delegacao_28"]({**state,"guarda_28":g},config)

def instalar(ns):
    router=Router35(ns)
    grafo=ns["construir_atendimento_31"](router)
    ns.update(router_35=router,construtor_final_35=grafo,construtor_da_fila=grafo)
    ns["ETAPAS_24"].update(agent_router=("Intenção","Interpretando o pedido e o contexto."),
        despacho_35=("Despacho","Conferindo as capacidades autorizadas."),
        memoria_35=("Supervisor","Consultando apenas a conversa atual."),
        esclarecer_35=("Contexto","Identificando o que precisa ser esclarecido."),
        blocked_handler=("Controle","Interrompendo o despacho."))

