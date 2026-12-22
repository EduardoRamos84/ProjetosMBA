"""Cenários sintéticos offline. Não chama modelos nem navega na internet."""
from unittest import TestCase
from unittest.mock import patch
from bs4 import BeautifulSoup
from langchain_core.messages import AIMessage,ToolMessage
from .verificar_router_112 import intencao,entrada
from .regressao_116 import PERGUNTAS,CRITERIOS
from ..contexto_35 import (apoio_normativo,conciliar,anterior,pergunta_independente,
                           texto_publico,verificar_objeto,tipo)
from ..fontes_116 import atalhos_cargo,pares_cargo
from ..routing_35 import CAPABILITY_GRAPH

class Contexto(TestCase):
    def setUp(self):
        self.i=intencao("pesquisar","legislacao",filter_entity="Itu",filter_uf="SP",filter_topic="segregação",filter_period="2026").model_dump()
        self.q=entrada("Qual lei trata da segregação em Itu?",2)
        self.c=dict(name="consulta_csv_cadprev",args=dict(ente="Itu",uf="SP",somente_segregacao=True,exercicio=2026))
        self.s=dict(guarda_28=dict(recortes_35=[self.i]),pedido_48=AIMessage(content="",response_metadata=dict(norma_do_cadastro=dict(tema="segregacao",ano=2026))))
        self.primeira=entrada("Regime de Itu?",1)
        self.primeira.additional_kwargs["referencia_116"]=dict(ente="Itu",uf="SP",tema="regime")
    def test_apoio(self):
        self.assertTrue(apoio_normativo(self.s,[self.c],[self.q]))
        self.assertFalse(apoio_normativo(self.s,[self.c,self.c],[self.q]))
        self.assertFalse(apoio_normativo(self.s,[self.c],[self.q,ToolMessage(content="",tool_call_id="1",name=self.c["name"])]))
    def test_limites(self):
        for alt in [dict(ente="Araras"),dict(uf="RJ"),dict(exercicio=2025),dict(somente_segregacao=False),dict(planos=True)]:
            with self.subTest(**alt):
                self.assertFalse(apoio_normativo(self.s,[dict(self.c,args={**self.c["args"],**alt})],[self.q]))
        self.assertFalse(apoio_normativo(self.s,[self.c],[entrada("Use somente a lei de segregação",2)]))
    def test_exercicio_do_usuario(self):
        self.i["filter_period"]=None
        self.assertFalse(apoio_normativo(self.s,[self.c],[entrada("Segregação no exercício de 2024",2)]))
    def test_troca_de_conversa(self):
        self.assertEqual(anterior([self.primeira],entrada("E o CRP?",2,"outra")),{})
        self.assertEqual(anterior([self.primeira],self.q)["ente"],"Itu")
    def test_complemento(self):
        q=entrada("Qual o regime desse município?",1)
        v=q.text
        q.additional_kwargs.update(original_95=v,complemento_35="Itu/SP")
        self.assertEqual(q.text,v)
        self.assertIn("Itu/SP",texto_publico(q))
    def test_certificado(self):
        i=intencao("consultar","documento_administrativo",filter_topic="CRP").model_dump()
        q=entrada("Qua situacao do CRP atualmente?",2)
        p=dict(intents=[i],pendencia="ente")
        plano,ref=conciliar(p,q,[self.primeira,q])
        self.assertEqual((ref["tema"],ref["ente"],plano["pendencia"]),("crp","Itu","nenhuma"))
        self.primeira.additional_kwargs["referencia_116"]={"multiplo":True}
        self.assertEqual(conciliar(p,q,[self.primeira,q])[0]["pendencia"],"ente")
    def test_troca_explicita(self):
        i=intencao("consultar","ente_federativo",filter_topic="regime",filter_entity="Araras",filter_uf="SP",is_follow_up=True).model_dump()
        q=entrada("E o regime de Araras/SP?",2)
        self.assertEqual(conciliar(dict(intents=[i],pendencia="nenhuma"),q,[self.primeira,q])[1]["ente"],"Araras")
    def test_geral(self):
        self.i.update(resource="conceito_previdenciario",filter_entity=None,filter_uf=None,is_follow_up=False)
        self.assertTrue(pergunta_independente(self.s))
        self.i["is_follow_up"]=True
        self.assertFalse(pergunta_independente(self.s))
    def test_historico(self):
        self.i.update(resource="ente_federativo",filter_topic="regime")
        self.assertEqual(tipo(self.i,"Qual o histórico do regime?"),"historico")
        self.assertTrue(verificar_objeto({"tema":"historico"},{},{"resposta":"RPPS em 2026"},[]))
    def test_whitelist(self):
        self.assertEqual(len(CAPABILITY_GRAPH),110)
        self.assertFalse(any(a=="excluir" for a,r in CAPABILITY_GRAPH))
    def test_navegacao(self):
        html=BeautifulSoup('<nav>'+''.join(f'<a href="{x}">Gabinete da Prefeita</a>' for x in ['//fora.gov.br/a','/noticias/x','/vice-prefeito','/editar?a=b','/a','/a','/b','/c'])+'</nav>',"html.parser")
        host='itu.sp.gov.br'
        self.assertEqual(atalhos_cargo(html,"https://"+host+"/",host),['https://'+host+'/a','https://'+host+'/b'])
    def test_pares(self):
        html=BeautifulSoup('<div class="card"><span>Prefeita</span><h2>Nome Exemplo</h2></div><div class="card"><b>Vice-prefeito</b><b>Nome Dois</b></div>',"html.parser")
        self.assertEqual(list(pares_cargo(html)),[("Prefeita","Nome Exemplo")])
    def test_roteiro(self):
        self.assertEqual([len(p) for p in PERGUNTAS],[5,5,1,5])
        self.assertEqual([len(p) for p in PERGUNTAS],[len(c) for c in CRITERIOS])
    def test_nova_leitura(self):
        q=entrada("Confira de novo em fonte oficial.",2)
        self.primeira.additional_kwargs["referencia_116"].update(recurso="ente_federativo")
        i=intencao("consultar","ente_federativo",filter_topic="nova consulta",is_follow_up=True).model_dump()
        p,r=conciliar(dict(intents=[i],pendencia="ente"),q,[self.primeira,q])
        self.assertEqual((r["ente"],r["tema"]),("Itu","regime"))
    def test_sem_reuso_cruzado(self):
        from .verificar_qualidade_95 import leitura,I
        from ..autonomia_35 import reusar_regime
        _,m=leitura("regime",I)
        i=intencao("identificar","ente_federativo",filter_topic="regime",filter_entity=I["municipio"],filter_uf=I["uf"],is_follow_up=True).model_dump()
        pergunta=entrada("Qual o regime desse município?",2)
        self.assertIsNone(reusar_regime({"messages":[entrada("Qual o regime?",1,"outra"),m,pergunta]},i))
        self.assertIsNone(reusar_regime({"messages":[entrada("Qual o regime?",1),m,entrada("Confira de novo.",2)]},i))
