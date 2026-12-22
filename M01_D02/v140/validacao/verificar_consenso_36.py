"""Amostra de auditoria fora da execução do agente. Prova v117, conversa 2, turno 3."""
from unittest import TestCase
from ..consenso_36 import CAD,NOR,TEM,resolver,debater,posicoes
from . import verificar_servico_110 as suporte
from langchain_core.messages import HumanMessage,AIMessage,ToolMessage

PARECERES={'AgenteDocumentalTemporal': {'resumo': 'A Lei Complementar nº 219/2008, art. 6º, autoriza a constituição de dois fundos previdenciários; os arts. 7º e 8º distinguem os grupos por data de nomeação. Isso indica segregação de massa na estrutura legal, mas o cadastro fornecido não confirma se ela foi instituída ou mantida: o trecho não informa o valor declarado.', 'fatos': [], 'pendencias': []}, 'AgenteCadastral': {'resumo': 'A Lei Complementar nº 219/2008, art. 6º, autoriza a constituição de dois fundos previdenciários; os arts. 7º e 8º os distinguem por grupos de servidores. O cadastro DRAA 2026 declara a segregação de massa civil como “Instituida neste Exercicio ou Mantida”; isso é uma declaração cadastral, não prova, por si só, a vigência atual da lei.', 'fatos': [], 'pendencias': []}, 'AgenteNormativo': {'resumo': 'O CADPREV registra, no DRAA 2026 de Piracicaba/SP, segregação de massa civil como «Instituida neste Exercicio ou Mantida» (F1.1). A Lei Complementar municipal nº 219/2008 trata dos fundos e de suas fontes de recursos nos arts. 6º a 11 (F2.1 a F7.1).', 'fatos': [], 'pendencias': []}}
VALOR="Instituida neste Exercicio ou Mantida"

def amostra():
    # Identificador e pareceres da execução preservada. Objeto mínimo reconstituído para o laboratório.
    return dict(task_id="099d43c0bf2a5d6ea26b3cc8eb1f5f8e",ente="Piracicaba/SP",
        ano="2026",pergunta="Há segregação de massa?",data_consulta="2026-12-20",antecedentes=[],
        campos_36=[dict(campo="segregacao",fonte="F1",leitura="l1",ente="Piracicaba/SP",valor=VALOR,ano="2026")],
        fontes={"F1":dict(origem="CADPREV · DRAA 2026",ente="Piracicaba/SP",leitura="l1",papel="cadastro",
          texto="Segregação de massa civil · "+VALOR,documento=False)},
        base=dict(regime="RPPS",assunto="Conceito e finalidade do regime",resposta="Consulta ao DRAA.",fontes=["CADPREV · DRAA 2026"],limitacoes=["Vigência não comprovada."]),
        laboratorio_36=True,simulado=True,pareceres={k:PARECERES[p] for k,p in zip(("cadastro","normas","temporal"),(CAD,NOR,TEM))})

def reproduzir():
    return resolver(amostra(),PARECERES,[])

class Consenso(TestCase):
    def test_divergencia_real(self):
        rel=reproduzir()
        self.assertEqual(rel["decisao"],"confirmado")
        self.assertEqual(rel["valor"],VALOR)
        hist=rel["debates"][0]["rodadas"]
        self.assertEqual(hist[0]["apoio"],{CAD:1.,NOR:1.,TEM:0.})
        self.assertEqual(hist[0]["media"],.75)
        self.assertTrue(1<len(hist)<=5 and hist[-1]["dispersao"]<=.05)
    def test_sem_fonte(self):
        caso=amostra()
        caso["fontes"]["F1"]["texto"]="Informação indisponível"
        self.assertEqual(resolver(caso,PARECERES,[])["decisao"],"revisão")
    def test_outro_ente_e_exercicio(self):
        for k,v in (("ente","Itu/SP"),("ano","2024"),("leitura","outra")):
            caso=amostra()
            caso["campos_36"][0][k]=v
            self.assertEqual(resolver(caso,PARECERES,[])["decisao"],"revisão")
    def test_abstencao(self):
        votos,motivos=posicoes({CAD:PARECERES[CAD]},VALOR)
        self.assertIsNone(votos[TEM])
        self.assertEqual(debater("p","f",votos,motivos,evidencia=True)["decisao"],"abstenção")
    def test_limite(self):
        votos,motivos=posicoes(PARECERES,VALOR)
        self.assertEqual(debater("p","f",votos,motivos,evidencia=True,limite=1)["decisao"],"limite")
        with self.assertRaises(ValueError):debater("p","f",votos,motivos,evidencia=True,limite=50)
    def test_conflito_distinto(self):
        caso=amostra()
        par=dict(a=dict(autor=CAD,fonte="F1",assunto="alíquota"),b=dict(autor=NOR,fonte="F2"))
        self.assertEqual(resolver(caso,PARECERES,[par])["decisao"],"arbitragem")
    def test_sem_divergencia(self):
        self.assertEqual(resolver(amostra(),{CAD:PARECERES[CAD],NOR:PARECERES[NOR]},[])["debates"],[])
    def test_grafo(self):
        s=suporte.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        app=s.b.m.criar(36)
        self.addCleanup(app.canal_22.pool.shutdown,wait=False)
        self.assertIn("consenso_ponderado",app.cooperacao_19.get_graph().nodes)
        r=app.cooperacao_19.invoke(dict(caso=amostra(),episodic_memory=[]))
        self.assertEqual(r["consenso_36"]["decisao"],"confirmado")
        self.assertIn(VALOR,r["resposta"]["resposta"])
        self.assertIn("Vigência não comprovada.",r["resposta"]["limitacoes"])
        self.assertEqual(len(r["episodic_memory"]),3)
        anterior=s.b.m.criar(35)
        self.addCleanup(anterior.canal_22.pool.shutdown,wait=False)
        self.assertNotIn("consenso_ponderado",anterior.cooperacao_19.get_graph().nodes)
