"""Ensaios locais, sem credenciais ou transação. Todos os recortes são fictícios."""
import io,unittest
from contextlib import redirect_stdout
from langchain_core.messages import AIMessage, HumanMessage,ToolMessage
from v140.estabilidade_130 import alerta,esclarecer,repetida,API,CSV,ler_quadro
from v140.autonomia_35 import restrito
from v140.leitura_130 import leitura
from v140.sintese_126 import rotulo

class Estabilidade(unittest.TestCase):
    def test_fontes(self):
        for texto in ("Use apenas a API.","Não use o CSV.","Sem pesquisar, resuma.","Só os percentuais, sem CSV.","Somente fontes oficiais."):
            self.assertTrue(restrito(HumanMessage(texto),[]),texto)
        for texto in ("Informe apenas o dado cadastral e a fonte.","Só os percentuais comprovam cumprimento?"):
            self.assertFalse(restrito(HumanMessage(texto),[]),texto)

    def test_sinal(self):
        self.assertTrue(alerta({"resposta":"A ferramenta não concluiu o pedido."},[],{}))
        self.assertTrue(alerta({"resposta":"Não localizada. · 22%"},[],{}))
        self.assertFalse(alerta({"resposta":"Taxa de 1%. Não foi verificada a vigência."},[],{}))

    def test_rotulo(self):
        k="Contribuição patronal declarada em 2025: não localizada."
        val="Contribuição patronal de 18,25%."
        self.assertEqual(rotulo(k,val,"Exercício 2025 · patronal de 18,25%"),k.split(":")[0])
        self.assertEqual(rotulo(k,val,"Exercício 2024 · patronal de 18,25%"),k)
        self.assertEqual(rotulo(k,val,"Exercício 2025 · contribuição dos ativos de 18,25%"),k)

    def test_escopo(self):
        p=dict(name=API,id="x",args=dict(tipo_consulta="draa",ente="Teste",uf="SP",exercicio=2026,categoria="Ente"))
        a=AIMessage(content="",tool_calls=[p])
        t=ToolMessage(content="",tool_call_id="x",name=API,status="error",artifact=dict(incidente_38="prazo_esgotado"))
        def check(**kw):return repetida(dict(p,args={**p["args"],**kw}),[a],[a,t])
        self.assertTrue(check(uf=""))
        for kw in (dict(uf="RJ"),dict(exercicio=2025),dict(categoria="Todas"),dict(ente="Outro")):
            self.assertFalse(check(**kw))

    def test_isolamento(self):
        def pessoa(c):return HumanMessage("E esse regime?",additional_kwargs={"fila_26":{"conversa":c}})
        t=ToolMessage(content="",name=API,tool_call_id="a",artifact={"ente":{"municipio":"Exemplo","uf":"SP","cnpj":"0"*14}})
        self.assertEqual(esclarecer([pessoa(1),t,pessoa(2)],"qual?"),"qual?")
        self.assertIn("Exemplo/SP",esclarecer([pessoa(1),t,pessoa(1)],"qual?"))
        t.artifact["retida_28"]=True
        self.assertEqual(esclarecer([pessoa(1),t,pessoa(1)],"qual?"),"qual?")

    def test_consenso(self):
        saida=io.StringIO()
        e={"nome_debate_38":"teste","registros_38":[dict(turno=1,consenso_36=[])]}
        with redirect_stdout(saida):
            with leitura("38K.1A",e,"consenso","38"):print("referência original")
        self.assertIn("Turno 1",saida.getvalue())
        self.assertNotIn("referência original",saida.getvalue())
        e["DETALHES_TECNICOS_130"]=True
        with redirect_stdout(saida):
            with leitura("38K.1A",e,"consenso","38"):print("referência original")
        self.assertIn("referência original",saida.getvalue())

    def test_erro_visivel(self):
        saida=io.StringIO()
        with self.assertRaises(ValueError),redirect_stdout(saida):
            with leitura("Teste",{}):
                print("antes da falha")
                raise ValueError("ensaio")
        self.assertIn("antes da falha",saida.getvalue())

if __name__=="__main__":unittest.main()
