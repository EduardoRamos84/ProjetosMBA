"""Verificações opcionais da 26A com exemplos fictícios, sem chave, rede ou LLM.

Com as dependências do notebook, execute na pasta v140
python validacao/verificar_controle_turno.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from v140 import controle_turno as c

ENTE = dict(municipio="Vila Exemplo", uf="SP", cnpj="00000000000000", codigo_ibge=9999999)
ALVO = dict(ENTE, exercicio=2026, categoria="Ente", rubrica="patronal")
FONTE = "CSV CADPREV — custeio fictício"
PERGUNTA = "Qual a contribuição patronal de Vila Exemplo/SP em 2026?"

def mensagem(texto=PERGUNTA, alvo=ALVO):
    return HumanMessage(content=texto,additional_kwargs={"fila_26":{"turno":1},"pedido_95":alvo})

def quadro(ano=2026):
    texto = (f"Vila Exemplo/SP\nExercício do DRAA: {ano}. Categoria: Ente.\n"
             f"Envio selecionado: {ano}-04-12\nPlano Financeiro\n"
             "  Alíquota patronal total: 15,00%\n  Componente — Ente Federativo: 13,00%\n"
             "  Componente — Taxa de Administração: 2,00%")
    obj=c.Resposta(regime="RPPS",assunto="Custeio e contribuições",resposta=texto,
                   fontes=[FONTE],limitacoes=[])
    dados=dict(ente=ENTE.copy(),exercicio=ano,categoria="Ente",fontes=[FONTE])
    return ToolMessage(content=obj.model_dump_json(),name=c.CSV,artifact=dados,tool_call_id="exemplo")

def proposta(texto):
    return AIMessage(content=c.pendente(texto).model_dump_json())

class ControleTurno(unittest.TestCase):
    def test_marcadores(self):
        for s in ("- ","• ","* ","– ","1. ","2) "):
            self.assertEqual(c.interpretar(s+PERGUNTA),PERGUNTA)
        for s in ("Lei nº 9.717/1998, art. 1º", "São João-d'Oeste/SC", "-5%", "- 5%", "1.467/2022"):
            self.assertEqual(c.interpretar(s),s)

    def test_trocas(self):
        self.assertEqual(c.pedido(PERGUNTA,None)["municipio"],"Vila Exemplo")
        proximo=c.pedido("E a de Outra Vila/MG?",ALVO)
        self.assertEqual((proximo["municipio"],proximo["uf"],proximo["exercicio"]),("Outra Vila","MG",2026))
        self.assertFalse({"cnpj","codigo_ibge"} & proximo.keys())
        self.assertEqual(c.pedido("E a dos servidores ativos?",ALVO)["categoria"],"Ativos")
        self.assertEqual(c.pedido("E a taxa de administração?",ALVO)["rubrica"],"taxa")

    def test_correcao(self):
        a=AIMessage(content=quadro().text,response_metadata={"recorte_95":dict(ALVO,valor="15,00%")})
        anterior=c.recorte_anterior([mensagem(),quadro(),a])
        novo=c.pedido("Corrigindo, quero saber de 2025.",anterior)
        self.assertEqual(novo["exercicio"],2025)
        for k in ("municipio","uf","cnpj","categoria","rubrica"):
            self.assertEqual(novo[k],ALVO[k])
        self.assertNotIn("valor",novo)
        self.assertIsNone(c.declaracao(novo,[quadro(2026)])[1])
        self.assertEqual(c.declaracao(novo,[quadro(2025)])[1]["exercicio"],2025)

    def test_ambiguidade(self):
        self.assertIn("esclarecer",c.pedido("Corrigindo, quero saber de 2025.",None))
        self.assertIn("esclarecer",c.pedido("Corrigindo, 2025 ou 2024?",ALVO))
        b=quadro()
        b.artifact["ente"]["municipio"]="Outra Vila"
        a=AIMessage(content=quadro().text,response_metadata={"recorte_95":ALVO})
        self.assertIsNone(c.recorte_anterior([mensagem(),quadro(),b,a]))
        a.response_metadata["bloqueado_95"]=True
        self.assertIsNone(c.recorte_anterior([mensagem(),quadro(),a]))

    def test_limites(self):
        self.assertIsNone(c.pedido("Qual a finalidade da taxa de administração?",ALVO))
        self.assertIsNone(c.pedido("A lei obriga a cobrar o total?",ALVO))
        self.assertIsNone(c.pedido("Compare a patronal de Vila Exemplo/SP e Outra Vila/MG em 2026.",ALVO))
        final=proposta("Outro atendimento")
        self.assertIs(c.conferir(final,[HumanMessage(content=PERGUNTA)])[0],final)

    def test_dados_incompativeis(self):
        for k,v in (("exercicio",2025),("categoria","Ativos"),("fontes",[]),("data_referencia","01/01/2026")):
            m=quadro()
            m.artifact[k]=v
            self.assertIsNone(c.declaracao(ALVO,[m])[1],k)
        for k,v in (("municipio","Outra Vila"),("uf","MG"),("cnpj","11111111111111"),("codigo_ibge",1111111)):
            m=quadro()
            m.artifact["ente"][k]=v
            self.assertIsNone(c.declaracao(ALVO,[m])[1],k)
        for a,b in (("Vila Exemplo","Nova Vila Exemplo"),("2026","2025"),("Categoria: Ente","Categoria: Ativos")):
            m=quadro()
            m.content=m.text.replace(a,b)
            self.assertIsNone(c.declaracao(ALVO,[m])[1],a)

    def test_complemento(self):
        api=quadro()
        api.name=c.API
        api.tool_call_id="origem"
        api.artifact["proxima_csv"]=dict(ente="",uf="",categoria="Ente",exercicio=2026)
        self.assertEqual(c.complemento(ALVO,api)["exercicio"],2026)
        for k,v in (("exercicio",2025),("categoria","Ativos"),("ente","Outra Vila"),("data_referencia","10/10/2026")):
            m=api.model_copy(deep=True)
            m.artifact["proxima_csv"][k]=v
            self.assertIsNone(c.complemento(ALVO,m))
        csv=quadro()
        csv.artifact["chamada_api_combinada"]="outra"
        self.assertIsNone(c.declaracao(ALVO,[api,csv])[1])

    def test_rubrica_e_contradicao(self):
        pedido=dict(ALVO,rubrica="taxa")
        resposta,_=c.conferir(proposta("Não tenho acesso. Total de 35%."),[mensagem("E a taxa de administração?",pedido),quadro()])
        obj=c.sup.ler_resposta(resposta.text)
        self.assertIn("2,00%",obj.resposta)
        self.assertEqual(obj.fontes,[FONTE])
        for trecho in ("15,00%","13,00%","35%","Não tenho acesso"):
            self.assertNotIn(trecho,obj.resposta)
        self.assertIn("normal",str(c.declaracao(dict(ALVO,normal=True),[quadro()])[0].limitacoes))

    def test_cadastro_insuficiente(self):
        m=quadro()
        m.name="identificar_municipio"
        r,_=c.conferir(proposta("Código IBGE: 1111111"),[mensagem(),m])
        self.assertTrue(r.response_metadata["bloqueado_95"])
        self.assertNotIn("1111111",r.text)
        self.assertNotIn("%",r.text)
        self.assertTrue(c.ids_divergem("Código IBGE: 1111111",[ENTE]))
        self.assertFalse(c.ids_divergem("Código IBGE: 9999999",[ENTE]))

    def test_prova_do_cargo(self):
        h=mensagem("Quem é o prefeito de Vila Exemplo/SP?",None)
        f="Prefeitura · ficha do cargo — https://exemplo.invalid/prefeito"
        obj=c.Resposta(regime="Não se aplica",assunto="Identificação do ente",
                       resposta="Pessoa Fictícia · Prefeitura de Vila Exemplo/SP",fontes=[f],limitacoes=[])
        web=ToolMessage(content=obj.model_dump_json(),name=c.sup.WEB,tool_call_id="web",artifact=dict(ente=ENTE,fontes=[f]))
        candidato=proposta("Ato de pessoal sem relação com a pergunta")
        r,_=c.conferir(candidato,[h,web])
        self.assertNotIn("Ato de pessoal",r.text)
        self.assertNotIn("Pessoa Fictícia",r.text)
        web.artifact["titular_municipal"]=dict(nome="Pessoa Fictícia",consulta="2026-01-01")
        r,_=c.conferir(candidato,[h,web])
        self.assertIn("Pessoa Fictícia",r.text)
        self.assertNotIn("Ato de pessoal",r.text)
        web.artifact["ente"]=dict(ENTE,municipio="Outra Vila")
        self.assertNotIn("Pessoa Fictícia",c.conferir(candidato,[h,web])[0].text)

if __name__=="__main__":
    unittest.main(verbosity=2)
