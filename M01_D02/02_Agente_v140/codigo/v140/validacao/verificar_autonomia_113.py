"""Ensaios controlados sem credenciais reais. Nenhum exemplo é enviado à aplicação."""
from unittest import TestCase
from unittest.mock import patch,Mock
from langchain_core.messages import AIMessage,ToolMessage
from v140.validacao.verificar_router_112 import entrada
from v140.validacao.casos_35 import intencao,verificar_matriz
from v140.autonomia_35 import planejar,pares_bloqueados,cobertura,API,CSV,WEB,VET,LEI,preservar_trecho
from v140.routing_35 import decidir,Plano35
from v140.saida_estruturada import RespostaPrevidenciaria
from v140.validacao import verificar_router_112 as anterior

def resposta():
    o=RespostaPrevidenciaria(regime="A esclarecer",assunto="Fontes e limites de aplicação",
        resposta="Não consegui comprovar a resposta com as fontes desta consulta.",fontes=[],limitacoes=[])
    return AIMessage(content=o.model_dump_json())

def estado(texto,*intencoes):
    q=entrada(texto,1)
    plano=Plano35(intents=list(intencoes),pendencia="nenhuma")
    rota=decidir(plano)
    rota["pedido"]=q.id
    return dict(messages=[q],guarda_28=dict(pedido=q.id,router_35=rota,recortes_35=plano.model_dump()["intents"]))

def leitura(s,p,erro=False,artefato=None,texto="Resposta",fonte=None):
    c=p.tool_calls[0]
    r=ToolMessage(name=c["name"],content=texto,tool_call_id=c["id"],
        status="error" if erro else "success",artifact=artefato or {})
    s["messages"].extend([p,r])
    return r

def declarar():
    return intencao("consultar","declaracao_previdenciaria",filter_period="2026",filter_entity="Cidade Nova",filter_uf="SP",filter_topic="DRAA")

def norma():
    return intencao("consultar","dispositivo_legal",filter_topic="contribuição",filter_article="10",filter_law="LC 123/2021",filter_entity="Cidade Nova",filter_uf="SP")

class Pesquisa(TestCase):
    def test_144(self):
        self.assertEqual(verificar_matriz()["—"],34)
    def test_orientacao_e_exclusao(self):
        exp=intencao("explicar","dados_cadastrais",filter_topic="retificação cadastral")
        exc=intencao("excluir","dados_cadastrais")
        s=estado("Explique a retificação, sem alterar nada.",exp)
        self.assertEqual(planejar(s,resposta()).tool_calls[0]["name"],WEB)
        for lista in [(exc,),(exp,exc)]:
            s=estado("Exclua agora.",*lista)
            r=s["guarda_28"]["router_35"]
            self.assertEqual(r["status"],"bloqueado")
            self.assertEqual(pares_bloqueados(r),[dict(action="excluir",resource="dados_cadastrais")])
            self.assertFalse(planejar(s,resposta()).tool_calls)
    def test_declaracao_e_norma(self):
        s=estado("Compare o DRAA 2026 com a lei.",declarar(),norma())
        p=planejar(s,resposta())
        self.assertEqual(p.tool_calls[0]["name"],API)
        self.assertEqual(p.tool_calls[0]["args"]["exercicio"],2026)
        leitura(s,p,True)
        p=planejar(s,resposta())
        self.assertEqual(p.tool_calls[0]["name"],CSV)
        leitura(s,p)
        self.assertTrue(cobertura(s)[1]["sem_leitura"])
        p=planejar(s,resposta())
        self.assertEqual(p.tool_calls[0]["name"],VET)
        leitura(s,p)
        self.assertFalse(any(x["sem_leitura"] for x in cobertura(s)))
        self.assertFalse(planejar(s,resposta()).tool_calls)
    def test_restricao(self):
        for q in ["Apenas a API do DRAA.","Sem consultar a internet, explique o DRAA.","Use exclusivamente o DRAA."]:
            self.assertFalse(planejar(estado(q,declarar()),resposta()).tool_calls)
    def test_troca_indevida(self):
        s=estado("Consulte o DRAA.",declarar())
        s["guarda_28"]["router_35"]["pedido"]="outro"
        self.assertFalse(planejar(s,resposta()).tool_calls)
    def test_web_limitada(self):
        s=estado("Quem ocupa o cargo?",intencao("consultar","governanca"))
        chamada=dict(name=WEB,args=dict(ente="Cidade Nova",assunto="titular",url="https://exemplo.gov.br/",artigo=""),id="id-web")
        leitura(s,AIMessage(content="",tool_calls=[chamada]),True)
        p=planejar(s,resposta())
        self.assertEqual(p.tool_calls[0]["args"]["url"],"")
        leitura(s,p,True)
        self.assertFalse(planejar(s,resposta()).tool_calls)
    def test_regime_com_ente_resolvido(self):
        i=intencao("identificar","ente_federativo",filter_topic="regime previdenciário",filter_entity="Cidade Nova",filter_uf="SP",is_follow_up=True)
        s=estado("Qual o regime desse município?",i)
        self.assertEqual(planejar(s,resposta()).tool_calls[0]["args"]["ente"],"Cidade Nova")
        s["guarda_28"]["recortes_35"][0]["filter_entity"]=None
        self.assertFalse(planejar(s,resposta()).tool_calls)
    def test_regime_mesmo_ente(self):
        from v140.validacao.verificar_qualidade_95 import leitura as recorte,I
        _,m=recorte("regime",I)
        i=intencao("identificar","ente_federativo",filter_topic="regime previdenciário",
                   filter_entity=I["municipio"],filter_uf=I["uf"],is_follow_up=True)
        s=estado("Qual o regime desse município?",i)
        q=s["messages"][0]
        q.additional_kwargs["fila_26"]["turno"]=2
        s["messages"]=[entrada("Identifique o município.",1,"teste"),m,q]
        self.assertEqual(planejar(s,None).response_metadata["reuso_35"],1)
        q.content="Verifique novamente agora."
        self.assertIsNone(planejar(s,None))
        q.content="Qual o regime desse município?"
        s["guarda_28"]["recortes_35"][0]["filter_entity"]="Outra Cidade"
        self.assertIsNone(planejar(s,None))
        s["guarda_28"]["recortes_35"][0]["filter_entity"]=I["municipio"]
        m.artifact["ente"]={**I,"cnpj":""}
        self.assertIsNone(planejar(s,None))
    def test_trecho_conferido(self):
        s=estado("Em Cidade Nova/SP, transcreva o art. 10 da LC 123/2021.",norma())
        rot="PDF [Cidade Nova/SP] LC 123/2021, art. 10, p. 2"
        frase="Art. 10. A administração publicará o relatório anual de atividades."
        p=AIMessage(content="",tool_calls=[dict(name=LEI,id="doc",args={})])
        m=leitura(s,p,texto=rot+"\n"+frase)
        q=s["messages"][0]
        fonte=dict(origem=rot,papel="normas",documento=True,leitura="doc",texto=frase)
        env=dict(status="done",sender="AgenteNormativo",task_id=q.id,payload=dict(fatos=[dict(fonte="F1",trecho=frase)]))
        s["resultado_19"]=dict(task_id=q.id,caso=dict(task_id=q.id,pergunta=q.text,fontes={"F1":fonte}),episodic_memory=[env])
        obj=RespostaPrevidenciaria.model_validate_json(resposta().text)
        obj.fontes.append(rot)
        c=AIMessage(content=obj.model_dump_json())
        self.assertIn(frase,preservar_trecho(s,c).text)
        m.content="Outro texto."
        self.assertIsNone(preservar_trecho(s,c))

class Historico(TestCase):
    setUp=anterior.Grafo.setUp
    def test_resumo_da_conversa_no_grafo(self):
        from v140.producao_30 import turno
        plano=Plano35(intents=[intencao("resumir","historico_conversa")],pendencia="nenhuma")
        self.app.triage_llm=lambda esquema:Mock(invoke=Mock(return_value=plano))
        msgs=[entrada("Transcreva o art. 48 da LC 932/2017.",1),entrada("Compare com o DRAA de 2026.",2),
              entrada("Sem pesquisar, resuma as duas últimas perguntas que fiz nesta conversa.",3)]
        with turno("SUPABASE",self.app.MODELOS_30):
            st=self.app.construtor_da_fila.compile().invoke({"messages":msgs},self.cfg)
        a=st["auditoria_21"]
        self.assertEqual(a["governanca_28"]["leituras"],[])
        self.assertNotEqual(a["status"],"retida",a["erros"])
        self.assertIn("art. 48",a["final"]["resposta"])
        self.assertIn("DRAA",a["final"]["resposta"])
