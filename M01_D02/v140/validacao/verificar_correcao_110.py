"""Regressões offline da v140. O servidor nunca empacota a pasta de validação."""
import json,os,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch,Mock
import httpx
from langchain_core.messages import AIMessage,HumanMessage,ToolMessage
from v140 import canal_31 as canal, fontes_110 as fontes, producao_30 as prod
from v140 import pesquisa_documental as doc
from v140.conferir_referencias import conferir_resposta
from v140.saida_estruturada import RespostaPrevidenciaria as R
from v140.validacao import verificar_abertura_110 as abertura

class Testes(unittest.TestCase):
    def test_pdf_e_vetor(self):
        ref="PDF [Município/SP] Lei 3014/2016, art. 1, p. 1"
        trecho="Art. 1º Texto fictício para conferência documental, sem efeito jurídico."
        pdf=ToolMessage(name="consulta_texto",tool_call_id="a",content=ref+"\n"+trecho,
              artifact={"fontes":[ref],"evidencias_documentais":[dict(fonte=ref,trecho=trecho)]})
        vet=ToolMessage(name="consulta_vetorial",tool_call_id="b",content="Sem seleção.",
                       artifact={"fontes":{},"sem_evidencia":True})
        h=HumanMessage(content="Indique a fonte.")
        resposta=R(regime="RPPS",assunto="Fundamentos da Previdência Social",
               resposta="«"+trecho+"»",fontes=[ref],limitacoes=[])
        m=AIMessage(content=resposta.model_dump_json())
        proposta=conferir_resposta(m,[h,vet,pdf])
        self.assertIn(ref,json.loads(proposta.text)["fontes"])
        for a in ({"fontes":[ref]}, {"fontes":[ref],"evidencias_documentais":[{"fonte":ref,"trecho":trecho,"so_pista":True}]},
                  {"fontes":None},{"fontes":"texto"}):
            self.assertEqual(fontes.paginas_e_trechos(pdf.model_copy(update={"artifact":a})),({},set()))
        self.assertEqual(fontes.paginas_e_trechos(vet.model_copy(update={"artifact":{"fontes":{"trecho":"link"}}}))[0],
                         {"trecho":"link"})

    def test_artigo_e_remissao(self):
        texto="Exemplo de 50%** **Art. 48. A taxa de administração remete ao art. 31 da lei.** **Art. 49. Outro objeto."
        corpo=doc.trecho_literal("taxa de administração",{"fonte":"arquivo","trecho":texto})
        self.assertIn("«Art. 48.",corpo)
        self.assertIn("ao art. 31",corpo)
        self.assertNotIn("50%",corpo)
        self.assertNotIn("Art. 49",corpo)
        self.assertFalse(fontes.delimitar(texto,"4"))
        self.assertEqual(fontes.delimitar("Art. 2-A. Um texto.\nArt. 3. Outro texto.","2-a"),"Art. 2-A. Um texto.")

    def test_thread_pedido_e_modalidade(self):
        def ev(nome,t,p):
            return dict(conversa_id=canal.identificador(nome),thread_id=t,pedido=p,modalidade="Avulsa" if t is None else "Persistente")
        a=[ev("a","t1","1"),ev("a","t1","2"),ev("a","t1","2")]
        b=[ev("b","t2",str(i)) for i in range(20)]
        s=SimpleNamespace(conversas={"a":("Técnico","t1"),"b":("Técnico","t2")},eventos=a+b+[ev("a",None,"3"),ev("b","t1","1")])
        self.assertEqual(canal.eventos_da_conversa(s,"b"),b)
        self.assertEqual(canal.eventos_da_conversa(s,"a"),a)
        self.assertEqual(canal.eventos_da_conversa(s,"a",pedidos={"2"}),a[1:])
        self.assertEqual(len(canal.eventos_da_conversa(s,"a",True)),1)
        self.assertEqual(canal.eventos_da_conversa(s,"x"),[])

    def test_memoria(self):
        q="O terceiro regime, citado na primeira pergunta, se aplica?"
        lista=["Qual o CNPJ?"]*11+["RGPS, RPPS e RPC?"]+["RGPS e RPPS?"]*6
        nova,aviso=fontes.enumeracao(q,lista)
        self.assertFalse(nova)
        self.assertIn("turno 12",aviso)
        self.assertIn("RPC",aviso)
        self.assertIn("RPC",fontes.enumeracao(q,lista[11:])[0])
        self.assertFalse(fontes.enumeracao(q,[])[0])

    def test_chave_somente_no_cache(self):
        from compartilhado.ferramentas.fontes_oficiais import leitura_web
        cfg=((prod.LUNA,)*3,"SUPABASE",Mock(model_dump_json=lambda:"{}"),"operador","/tmp")
        env=dict(OPENAI_API_KEY="teste",SUPABASE_PUBLISHABLE_KEY="teste",SUPABASE_URL="local",
                 SUPABASE_SERVICE_ROLE_KEY="nao enviar",OUTRA="nao enviar")
        with patch.dict(os.environ,env,clear=True),patch.dict(leitura_web._secrets_web,
                BRAVE_SEARCH_API_KEY="teste-cache",TAVILY_API_KEY=None):
            filho=canal.ambiente_servidor(cfg,"teste")
            self.assertNotIn("BRAVE_SEARCH_API_KEY",os.environ)
            self.assertNotIn("SUPABASE_SERVICE_ROLE_KEY",filho)
            self.assertNotIn("OUTRA",filho)
            self.assertEqual(fontes.disponibilidade(filho),{"BRAVE":True,"TAVILY":False})
            self.assertNotIn("teste-cache",str(fontes.disponibilidade(filho)))

    def test_falhas_web(self):
        resposta=httpx.Response(429,request=httpx.Request("GET","https://example.org/"))
        for exc,tipo in [(ValueError("BRAVE_SEARCH_API_KEY indisponível."),"sem_credencial"),
                         (ValueError("sigilo"),"leitura"),(TimeoutError("sigilo"),"prazo"),
                         (httpx.ConnectError("sigilo"),"conexao"),
                         (httpx.HTTPStatusError("sigilo",request=resposta.request,response=resposta),"limite")]:
            codigo,aviso=fontes.classificar_web(exc)
            self.assertNotIn("sigilo",aviso)
            self.assertEqual(codigo,tipo)
        self.assertEqual(fontes.registrar_web({"fontes":[]}),"sem_resultado")

class Atendimento(unittest.TestCase):
    def setUp(self):
        b=abertura.Abertura()
        self.addCleanup(b.doCleanups)
        b.setUp()
        self.a=b.m.criar(31)

    def test_cargo_sem_prova(self):
        with patch.dict(self.a.cargo_distrital_95.__globals__,ler_cadastro_publico_95=lambda l:(None,None)):
            t,d=self.a.cargo_distrital_95({"uf":"DF"})
            self.assertFalse(d["fontes"])
            self.assertNotIn("art. 32",t)
            self.assertNotIn("governador",t)
            self.assertTrue(json.loads(t)["limitacoes"])

    def test_contexto_confirmado(self):
        q=HumanMessage(content="O terceiro regime, citado na primeira pergunta, é obrigatório?")
        hist=[HumanMessage(content="Qual é o CNPJ?"),HumanMessage(content="Compare RPPS, RGPS e RPC.")]
        m=self.a.conferir_contexto_95([q],hist)
        self.assertIn("turno 2",m.text)
        self.assertIn("RPC",self.a.retomar_regime_52("Sim.",hist+[q]))
        self.assertIn("RGPS",self.a.retomar_regime_52("RGPS",hist+[q]))

    def test_erro_na_ferramenta(self):
        q=HumanMessage(content="Diferenças entre os regimes?")
        ai=AIMessage(content="",response_metadata={"pesquisa_geral_62":{"pergunta":q.text}},
               tool_calls=[dict(name=self.a.WEB_OFICIAL,id="id01",args=dict(assunto="regimes",ente="União",url="",artigo=""))])
        def falhar(*args):raise ValueError("BRAVE_SEARCH_API_KEY indisponível para localizar URLs.")
        with prod.turno("SUPABASE",{}),patch.dict(self.a.web_geral_62.__globals__,buscar_urls_30=falhar):
            from langgraph.graph import StateGraph, START, END, MessagesState
            grafo=StateGraph(MessagesState)
            grafo.add_node("consulta",self.a.executar_ferramentas)
            grafo.add_edge(START,"consulta")
            grafo.add_edge("consulta",END)
            m=grafo.compile().invoke({"messages":[q,ai]},{"configurable":{"thread_id":"web"}})["messages"][-1]
            self.assertEqual(m.status,"error")
            self.assertEqual(m.artifact["resultado_web_110"],"sem_credencial")
            self.assertNotIn("ValueError",m.text)
            self.assertEqual(prod.resumo()["eventos"][-1]["motivo"],"sem_credencial")

    def test_roteamento_geral(self):
        def plano(pergunta,limite):
            modelo=self.a.PlanoGeral62(destino="geral",consultas=["pergunta"],atualidade=False,somente=limite,excluir=[])
            with patch.dict(self.a.planejar_geral_62.__globals__,planejador_62=Mock(invoke=Mock(return_value=modelo))):
                return self.a.planejar_geral_62(pergunta,[],{})["fontes"]
        with prod.turno("SUPABASE",{}):
            q="Qual a diferença entre RGPS, RPPS e RPC?"
            self.assertEqual(plano(q,[])[0],self.a.WEB_OFICIAL)
            self.assertNotIn(self.a.WEB_OFICIAL,plano(q+" Sem web.",[]))
            self.assertEqual(plano(q,["consulta_vetorial"]),["consulta_vetorial"])

if __name__=="__main__":unittest.main()
