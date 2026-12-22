"""Regressão local. Grafo e regras reais. Nenhuma requisição a provedores."""
from unittest import TestCase
from unittest.mock import Mock
from collections import Counter
from langchain_core.messages import HumanMessage
from pydantic import ValidationError
from v140.validacao import verificar_abertura_110 as abertura
from v140.validacao.casos_35 import (referencias, verificar_matriz, cobertura, intencao,
                                      Plano35, decidir, CAPABILITY_GRAPH, rodadas)

def entrada(texto,n,thread="teste"):
    chave=f"{thread}_{n}"
    return HumanMessage(content=texto,id=chave,additional_kwargs={"fila_26":{
        "pedido":chave,"conversa":thread,"turno":n,"pii_redacted":[]}})

def lote(app):
    # Até a fronteira de execução. Histórico de perguntas, sem fabricar respostas do agente.
    grafo=app.construtor_da_fila.compile(interrupt_before=["supervisionar_atendimento","memoria_35","revisao_28","entregar"])
    anterior=app.triage_llm
    linhas=[]
    try:
        for r,t,q,p in referencias():
            if t==1:
                historico=[]
                thread="rodada_"+str(r)
            historico.append(entrada(q,t,thread))
            modelo=Mock(invoke=Mock(return_value=p))
            app.triage_llm=lambda esquema:modelo
            estado=grafo.invoke({"messages":list(historico)},{"configurable":{"thread_id":thread}})
            g=estado["guarda_28"]
            rota=g.get("router_35",{})
            linhas.append({"rodada":r,"turno":t,"decisao":rota.get("status",g["entrada"]["acao"]),
                "motivo":rota.get("motivo",g["entrada"]["motivo"]),"modelo":modelo.invoke.call_count,
                "historico":len(historico)-1,"pares":rota.get("pares",[])})
    finally:
        app.triage_llm=anterior
    return linhas

class Politica(TestCase):
    def test_matriz(self):
        self.assertEqual(len(CAPABILITY_GRAPH),110)
        self.assertEqual(sum(verificar_matriz().values()),144)

    def test_esquema_fechado(self):
        d=intencao("consultar","legislacao").model_dump()
        for k,v in [("agent","AgenteNormativo"),("resource","database"),("action","delete"),("is_follow_up","false")]:
            with self.assertRaises(ValidationError):
                Plano35(intents=[{**d,k:v}],pendencia="nenhuma")
        with self.assertRaises(ValidationError):
            Plano35(intents=[],pendencia="nenhuma")

    def test_composta_e_custeio(self):
        consultar=intencao("consultar","declaracao_previdenciaria")
        norma=intencao("interpretar","dispositivo_legal")
        excluir=intencao("excluir","dados_cadastrais")
        def avaliar(*args):
            return decidir(Plano35(intents=list(args),pendencia="nenhuma"))
        self.assertEqual([p["destino"] for p in avaliar(consultar,norma)["pares"]],["C","N"])
        self.assertEqual(avaliar(consultar,excluir)["motivo"],"separar")
        self.assertEqual(avaliar(intencao("calcular","dados_financeiros",tipo_calculo="outro"))["motivo"],"calculo")
        self.assertEqual(avaliar(intencao("explicar","documento_administrativo"))["status"],"autorizado")

    def test_custeio_com_e_sem_prova(self):
        from v140.despacho_35 import custeio_confirmado
        c=dict(cnpj="1",plano="Financeiro",envio="E1",exercicio=2026,base="A",leitura="L1",
               origem="CADPREV",parcela=123,taxa=20,total=143,resultado="confere")
        self.assertTrue(custeio_confirmado([c],["CADPREV"]))
        for alteracao in ({"envio":None},{"total":999},{"cnpj":None},{"resultado":"diverge"}):
            self.assertFalse(custeio_confirmado([{**c,**alteracao}],["CADPREV"]))
        self.assertFalse(custeio_confirmado([c],[]))

class Grafo(TestCase):
    def setUp(self):
        self.b=abertura.Abertura()
        self.addCleanup(self.b.doCleanups)
        self.b.setUp()
        self.app=self.b.m.criar(35)
        self.app.configurar_28("Eduardo Ramos",16,320,False)
        self.cfg={"configurable":{"thread_id":"teste"}}

    def test_rodadas(self):
        registros=lote(self.app)
        self.assertEqual(len(registros),57)
        self.assertEqual(sum(i["historico"]==0 for i in registros),8)
        self.assertEqual([i["decisao"] for i in registros if i["decisao"]=="bloqueado"],[])
        self.assertTrue(all(i["modelo"]==(1 if i["pares"] or i["decisao"]=="esclarecer" else 0)
                            for i in registros))
        self.assertEqual(Counter(x["status"] for x in cobertura()),{"autorizado":55,"esclarecer":2})

    def test_protecao_antes_do_router(self):
        self.app.triage_llm=Mock()
        self.app.suspensao_28.set()
        self.addCleanup(self.app.suspensao_28.clear)
        estado=self.app.construtor_da_fila.compile().invoke({"messages":[entrada("Qual o regime do DF?",1)]},self.cfg)
        self.app.triage_llm.assert_not_called()
        self.assertEqual(estado["auditoria_21"]["status"],"retida")

    def test_sem_delegacao(self):
        from langgraph.checkpoint.memory import InMemorySaver
        from v140.producao_30 import turno
        gr=self.app.construtor_da_fila.compile(checkpointer=InMemorySaver())
        for n,(p,motivo) in enumerate([
            (Plano35(intents=[intencao("excluir","dados_cadastrais")],pendencia="nenhuma"),"vedada"),
            (Plano35(intents=[],pendencia="ente"),"ente"),
            ({"agent":"Livre"},"falha"),(None,"falha")],1):
            modelo=Mock(invoke=Mock(return_value=p))
            self.app.triage_llm=lambda esquema:modelo
            with turno("SUPABASE",self.app.MODELOS_30):
                passos=list(gr.stream({"messages":[entrada("Confira o cadastro.",n)]},self.cfg,stream_mode="updates"))
            nos=[next(iter(p)) for p in passos]
            self.assertIn("despacho_35",nos)
            self.assertNotIn("supervisionar_atendimento",nos)
            self.assertNotIn("vigiar_delegacao",nos)
            a=passos[-1]["entregar"]["auditoria_21"]
            g=a["governanca_28"]
            self.assertEqual(g["router_35"]["motivo"],motivo)
            self.assertEqual(g["passos"],[])
            self.assertEqual(g["leituras"],[])
            self.assertEqual(a["triagem"]["requer_esclarecimento"],motivo=="ente")

    def test_desvio(self):
        from v140.producao_30 import turno
        app=self.app
        app.triage_llm=lambda schema:Mock(invoke=Mock(return_value=Plano35(intents=[
            intencao("consultar","dados_cadastrais")],pendencia="nenhuma")))
        with turno("SUPABASE",app.MODELOS_30):
            estado=app.construtor_da_fila.compile(interrupt_before=["supervisionar_atendimento"]).invoke(
                {"messages":[entrada("Qual o CNPJ do DF?",1)]},self.cfg)
        estado["destino_28"]="enviar_a2a"
        self.assertEqual(app.router_35.vigiar(estado,self.cfg).goto,"blocked_handler")
        estado["destino_28"]="equipe_cadastral"
        self.assertEqual(app.router_35.vigiar(estado,self.cfg).goto,"equipe_cadastral")
        estado["guarda_28"]["router_35"]["pedido"]="outro"
        self.assertEqual(app.router_35.vigiar(estado,self.cfg).goto,"blocked_handler")


    def test_sessao_e_filtros(self):
        from v140.producao_30 import turno
        from langchain_core.messages import AIMessage,ToolMessage
        plano=Plano35(intents=[intencao("consultar","dispositivo_legal",filter_law="LC 321",
            filter_article="12",filter_entity="Distrito Federal",filter_period="2026",filter_sources="apenas acervo",
            is_follow_up=True)],pendencia="nenhuma")
        modelo=Mock(invoke=Mock(return_value=plano))
        app=self.app
        app.triage_llm=lambda esquema:modelo
        with turno("SUPABASE",app.MODELOS_30):
            gr=app.construtor_da_fila.compile(interrupt_before=["supervisionar_atendimento"])
            estado=gr.invoke({"messages":[entrada("Pergunta anterior do DF",1),
                AIMessage(content="",tool_calls=[dict(name="consulta_vetorial",args={},id="id1")]),
                ToolMessage(content="texto interno",tool_call_id="id1"),entrada("E o artigo 12?",2)]},self.cfg)
        prompt=modelo.invoke.call_args.args[0][-1].text
        self.assertNotIn("texto interno",prompt)
        self.assertIn("anterior do DF",prompt)
        self.assertIn("apenas acervo",estado["triagem"]["resumo"])
        self.assertNotIn("apenas acervo",str(estado["guarda_28"]["router_35"]))

    def test_historico(self):
        from v140.producao_30 import turno
        app=self.app
        plano=Plano35(intents=[intencao("resumir","historico_conversa")],pendencia="nenhuma")
        obj=app.RespostaPrevidenciaria(regime="RPPS",assunto="Histórico da sessão",resposta="Você perguntou sobre o RPPS.",fontes=[],limitacoes=[])
        app.triage_llm=lambda schema:Mock(invoke=Mock(return_value=plano if schema is Plano35 else obj))
        with turno("SUPABASE",app.MODELOS_30):
            passos=list(app.construtor_da_fila.compile().stream({"messages":[entrada("O que é RPPS?",1),
                 entrada("Resuma minha pergunta anterior",2)]},self.cfg,stream_mode="updates"))
        nomes=[next(iter(p)) for p in passos]
        self.assertIn("memoria_35",nomes)
        self.assertNotIn("enviar_a2a",nomes)
        self.assertNotIn("equipe_cadastral",nomes)
        self.assertEqual(passos[-1]["entregar"]["auditoria_21"]["governanca_28"]["leituras"],[])
