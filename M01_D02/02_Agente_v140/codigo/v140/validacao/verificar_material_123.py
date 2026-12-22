"""Regressões sem rede. Os dados de controle não são carregados pelo atendimento."""
from unittest import TestCase
from unittest.mock import Mock, patch
from copy import deepcopy
from langchain_core.messages import AIMessage,ToolMessage
from .verificar_consenso_36 import suporte
from .verificar_suficiencia_122 import ModeloDidatico
from .verificar_integracao_121 import fabricar
from .verificar_router_112 import entrada,intencao
from ..consenso_36 import CAD,NOR,TEM,PESOS,resumo
from ..debate_36 import criar_consultor
from ..controle_consenso import limites
from ..deliberacao_36 import avaliar,selecionar,vincular_documentos,admissivel,conciliar_ressalvas
from ..contexto_35 import conciliar,anterior
from ..continuidade_123 import mencao,consulta_normativa
from ..routing_35 import decidir
from ..autonomia_35 import planejar

def caso():
    base=dict(regime="RPPS",assunto="Organização, gestão e fiscalização",
             resposta="A regra posterior alcança o grupo analisado no exercício consultado.",
             fontes=[],limitacoes=["A vigência requer verificação."])
    fontes={}
    for n,txt in enumerate(["O registro assinala manutenção no exercício de 2026.",
        "O novo prazo alcança as admissões anteriores à publicação deste ato.",
        "Ficam ressalvados os vínculos sujeitos à disposição transitória."],1):
        fontes["F"+str(n)]=dict(ente="Ente/SP",leitura="r"+str(n),texto=txt,
            origem="Declaração anual" if n==1 else f"PDF [Ente/SP] Ato de controle {n}, art. 1º",
            papel="cadastro" if n==1 else "normas",documento=n>1)
    base["fontes"]=[f["origem"] for f in fontes.values()]
    return dict(ente="Ente/SP",data_consulta="2026-12-20",task_id="controle",simulado=False,
                fontes=fontes,base=base,pergunta="A nova regra se aplica ao grupo em 2026?",
                escopo_36=dict(leituras=["r1","r2","r3"],recursos=["legislacao"],autorizados=["Ente/SP"]),
                campos_36=[],antecedentes=[])

def opinioes(c):
    j=[]
    for a,k,p,m in [(CAD,"F1","sustenta","O cadastro aponta manutenção para o período."),
                    (NOR,"F2","sustenta","A regra posterior abrange o ingresso anterior."),
                    (TEM,"F3","contesta","A exceção transitória preserva o tratamento anterior.")]:
        j.append(dict(autor=a,tarefa=c["task_id"],juizo=dict(questao="aplicabilidade",
            posicao=p,grupo="geral",periodo="2026",fonte=k,passagem=c["fontes"][k]["texto"],motivo=m)))
    return j

def pareceres(js):
    return {j["autor"]:dict(resumo=j["juizo"]["motivo"],fatos=[],pendencias=[]) for j in js}

def executar(c,js,modelo=None,conflitos=None,**op):
    m=modelo or ModeloDidatico((.90,.96,.52),(.55,.7,.45))
    if modelo is None:m.referencias=["F2","F3"]
    f=fabricar(m,com_uso=False)
    consultor=criar_consultor(f,f,dict(demais="controle",normativo="controle"),{},limites(criterio="suficiencia",**op))
    return avaliar(c,pareceres(js),js,conflitos or [],consultor)

def demonstrar():
    c=caso()
    js=opinioes(c)
    leitura=deepcopy(js)
    for j in leitura:j["juizo"].update(questao="leitura",posicao="sustenta")
    return executar(c,leitura),executar(c,js)

class Material(TestCase):
    def setUp(self):
        self.c=caso()
        self.j=opinioes(self.c)
    def dispensar(self):
        r=executar(self.c,self.j)
        self.assertEqual((r["decisao"],r["consumo"]["chamadas"]),("síntese",0))
    def test_oposicao_e_pesos(self):
        direto,r=demonstrar()
        self.assertEqual(direto["consumo"]["chamadas"],0)
        self.assertTrue(r["convergiu"] and r["houve_debate"])
        self.assertEqual(r["decisao"],"suficiente")
        h=r["debates"][0]["rodadas"]
        self.assertEqual(h[0]["pesos"],PESOS["norma"])
        self.assertEqual(h[1]["fatores"],{CAD:.55,NOR:.7,TEM:.45})
        self.assertLessEqual(h[-1]["dispersao"],.05)
        self.assertIn("contesta"," ".join(resumo(r)))
    def test_somente_normas(self):
        self.j=self.j[1:]
        del self.c["fontes"]["F1"]
        r=executar(self.c,self.j)
        self.assertTrue(r["houve_debate"])
        self.assertAlmostEqual(r["debates"][0]["rodadas"][0]["pesos"][NOR],.6)
    def test_mesma_conclusao(self):
        self.j[-1]["juizo"]["posicao"]="sustenta"
        self.dispensar()
    def test_lacuna_isolada(self):
        self.j[-1]["juizo"]["questao"]="lacuna"
        self.dispensar()
    def test_sem_prova(self):
        self.j[-1]["juizo"]["passagem"]="Citação ausente nos documentos que foram lidos."
        self.dispensar()
    def test_escopo(self):
        for k,v in [("periodo","2025"),("grupo","outro"),("questao","vigência"),("fonte","F99")]:
            with self.subTest(k=k):
                self.j=opinioes(self.c)
                self.j[-1]["juizo"][k]=v
                self.dispensar()
    def test_autor_unico(self):
        self.j[-1]["autor"]=NOR
        self.dispensar()
    def test_outra_tarefa(self):
        self.j[-1]["tarefa"]="anterior"
        self.dispensar()
    def test_outra_leitura(self):
        self.c["escopo_36"]["leituras"].remove("r3")
        self.dispensar()
    def test_municipio_incompativel(self):
        self.c["fontes"]["F3"]["ente"]="Ente/RJ"
        self.dispensar()
    def test_cabecalho_incompativel(self):
        self.c["fontes"]["F3"]["origem"]="PDF [Outro/SP] Lei"
        self.dispensar()
    def test_prova_retida(self):
        for k in ("so_pista","sem_evidencia","retida_28"):
            self.c=caso()
            self.c["fontes"]["F3"][k]=True
            self.dispensar()
    def test_sem_orcamento(self):
        r=executar(self.c,self.j,chamadas=0)
        self.assertEqual((r["decisao"],r["consumo"]["chamadas"]),("ressalva",0))
    def test_factual_sempre_arbitro(self):
        r=executar(self.c,self.j,conflitos=[{"a":{},"b":{}}])
        self.assertEqual(r["decisao"],"arbitragem")
        self.assertEqual(executar(self.c,[],conflitos=[{"a":{},"b":{}}])["consumo"]["chamadas"],0)
    def test_vincular_seis_trechos(self):
        f={f"F{i}":dict(self.c["fontes"]["F2"],ente="",origem=f"PDF [Ente/SP] Documento {i}") for i in range(2,8)}
        vincular_documentos(f,"Ente/SP",{"Ente/SP"},{"r2"})
        self.assertEqual(sum(admissivel(self.c,x) for x in f.values()),6)
    def test_vinculo_nao_inventado(self):
        f=dict(self.c["fontes"]["F2"],ente="")
        for alvos,leituras in [({"Ente/SP"},set()),({"Ente/SP","Outro/SP"},{"r2"}),(set(),{"r2"})]:
            vincular_documentos({"F2":f},"Ente/SP",alvos,leituras)
            self.assertEqual(f["ente"],"")
    def test_limites_reais_preservados(self):
        self.c["campos_36"]=[dict(ano="2026",valor="manutenção",fonte="F1",leitura="r1")]
        notas=["O valor manutenção não consta na passagem F1.1.","A vigência requer prova."]
        self.assertEqual(conciliar_ressalvas(self.c,notas),notas[1:])
    def test_baixo_sem_pausa(self):
        m=ModeloDidatico((.11,.12,.10))
        r=executar(self.c,self.j,m)
        self.assertEqual(r["decisao"],"ressalva")
        self.assertTrue(r["convergiu"])
    def test_grafo_completo(self):
        s=suporte.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        app=s.b.m.criar(36)
        self.addCleanup(app.canal_22.pool.shutdown,wait=False)
        def fabricante(m):
            f=fabricar(m,com_uso=False)
            def gerar(schema):
                if schema is app.Parecer36:
                    def inv(msg,config):
                        papel=config["run_name"]
                        j=next(i for i in self.j if i["autor"]==papel)
                        return dict(**pareceres(self.j)[papel],juizo=j["juizo"])
                    return Mock(invoke=inv)
                return f(schema)
            return gerar
        for modo in ("acordo","debate","insuficiente"):
            self.j=opinioes(self.c)
            m=ModeloDidatico((.98,.93,.52) if modo!="insuficiente" else (.1,.12,.13))
            m.referencias=["F2","F3"]
            if modo=="acordo":self.j[-1]["juizo"]["posicao"]="sustenta"
            fab=fabricante(m)
            with patch.dict(app.ponderar_36.__globals__,dict(specialist_llm=fab,saida_estruturada_56=fab,
                      LIMITES_DEBATE_36=limites(criterio="suficiencia"))):
                r=app.cooperacao_19.invoke(dict(caso=self.c,episodic_memory=[]))
            self.assertNotIn("__interrupt__",r)
            d=r["consenso_36"]
            self.assertEqual(len(r["juizos_36"]),3)
            if modo=="acordo":
                self.assertEqual(d["consumo"]["chamadas"],0)
                self.assertEqual(r["resposta"]["resposta"],self.c["base"]["resposta"])
            elif modo=="debate":
                self.assertEqual(d["decisao"],"suficiente")
                self.assertTrue(d["houve_debate"])
            else:
                self.assertIn("Ficam ressalvados",r["resposta"]["resposta"])
                self.assertNotIn(self.c["base"]["resposta"],r["resposta"]["resposta"])
            a={"aguarda":"cooperar","eventos":[]}
            app.registrar_retorno_21({"resultado_19":r},a)
            self.assertEqual(a["consenso_36"][0],d)

class Memoria(TestCase):
    def setUp(self):
        self.h=entrada("Qual CNPJ de Ibaté?",1)
        self.m=ToolMessage(content="Leitura de controle",tool_call_id="l",name="identificar_municipio",
            artifact=dict(ente=dict(municipio="Ibaté",uf="SP",cnpj="1"*14)))
        self.q=entrada("E de Luziânia?",2)
        self.i=intencao("consultar","dados_cadastrais",filter_topic="CNPJ",filter_entity="Luziânia",
            filter_uf="SP",filter_cnpj="1"*14,is_follow_up=True).model_dump()
    def preparar(self):
        h=[self.h,self.m,self.q]
        p,ref=conciliar(dict(intents=[self.i],pendencia="ente"),self.q,h)
        rota=dict(decidir(p),pedido=self.q.id)
        return dict(messages=h,guarda_28=dict(recortes_35=p["intents"],pedido=self.q.id,router_35=rota,contexto_116=ref))
    def test_muda_cidade(self):
        s=self.preparar()
        g=s["guarda_28"]
        self.assertEqual(g["router_35"]["status"],"autorizado")
        self.assertEqual(g["contexto_116"]["tema"],"cnpj")
        self.assertIsNone(g["recortes_35"][0]["filter_cnpj"])
        c=planejar(s,None,iniciar=True).tool_calls[0]
        self.assertEqual(c["name"],"identificar_municipio")
        self.assertEqual(c["args"],dict(municipio="Luziânia",uf=""))
    def test_uf_explicita(self):
        self.q=entrada("E de Luziânia/GO?",2)
        self.assertEqual(planejar(self.preparar(),None,iniciar=True).tool_calls[0]["args"]["uf"],"GO")
    def test_outra_conversa(self):
        self.q=entrada("E de Luziânia?",2,"outra")
        self.assertEqual(self.preparar()["guarda_28"]["router_35"]["status"],"esclarecer")
    def test_sem_referencia(self):
        self.h=entrada("Qual o prazo?",1)
        self.assertEqual(self.preparar()["guarda_28"]["router_35"]["status"],"esclarecer")
    def test_sem_heranca_ambigua(self):
        self.h.additional_kwargs["referencia_116"]={"multiplo":True}
        self.assertEqual(self.preparar()["guarda_28"]["router_35"]["status"],"esclarecer")
    def test_restricao(self):
        self.i["filter_sources"]="somente fonte oficial indicada"
        self.assertIsNone(planejar(self.preparar(),None,iniciar=True))
    def test_sem_escalada(self):
        self.i["action"]="excluir"
        self.assertEqual(self.preparar()["guarda_28"]["router_35"]["status"],"bloqueado")
    def test_termos_nao_sao_cidades(self):
        for p in ("E a taxa?","E do mesmo ente?","E do CRP?","E dos servidores?"):
            self.assertIsNone(mencao(entrada(p,2)))
    def test_escopo_normativo(self):
        self.i.update(resource="legislacao",filter_topic="taxa de administração",filter_entity="Ibaté",
                      filter_cnpj=None,filter_uf="SP",action="pesquisar")
        self.q=entrada("Quais normas tratam dessas alíquotas?",2)
        s=self.preparar()
        self.assertEqual(consulta_normativa(s,[self.i],self.q,[]).tool_calls[0]["name"],"consulta_vetorial")
        self.i["filter_sources"]="somente PDF"
        self.assertIsNone(consulta_normativa(s,[self.i],self.q,[]))

