"""Ensaios sem provedor. Nenhum parecer de controle é importado pelo atendimento."""
from unittest import TestCase
from unittest.mock import patch
from copy import deepcopy
from pydantic import ValidationError
from .verificar_consenso_36 import amostra, PARECERES, suporte
from .verificar_integracao_121 import fabricar
from ..controle_consenso import limites
from ..consenso_36 import resolver, resumo, CAD, NOR, TEM
from ..suficiencia_36 import SuficienciaInicial
from ..debate_36 import criar_consultor, ConsensusAdjustment

def caso_laboratorio():
    c=amostra()
    c["pergunta"]=("Em que medida os registros disponíveis sustentam a conclusão de que a "
        "segregação da massa civil permanece vigente no ente e exercício consultados?")
    return c

class ModeloDidatico:
    def __init__(self, notas=(.91,.38,.62), fatores=(.55,.72,.43)):
        self.notas=dict(zip((CAD,NOR,TEM),notas))
        self.fatores=dict(zip((CAD,NOR,TEM),fatores))
        self.chamadas=[]
        self.referencias=["F1"]
        self.norma=False
    def __call__(self,papel,esquema,dados):
        self.chamadas.append((papel,esquema.__name__,deepcopy(dados)))
        if esquema is SuficienciaInicial:
            motivos={CAD:"F1 informa o campo no exercício.",NOR:"O registro isolado deixa o fundamento em aberto.",
                     TEM:"O rótulo de F1 não identifica o início da medida."}
            return dict(score=self.notas[papel],fontes=self.referencias,exige_norma=self.norma,rationale=motivos[papel])
        assert esquema is ConsensusAdjustment
        par=next(iter(dados["pares"]))
        return dict(adjustment_factor=self.fatores[papel],peer=par,
                    rationale=f"Controle · {par} foi considerado na rodada {dados['rodada']}.")

def simular(modelo=None,caso=None,conflitos=None,**config):
    f=fabricar(modelo or ModeloDidatico(),com_uso=False)
    c=criar_consultor(f,f,dict(demais="controle local",normativo="controle local"),{},
                      limites(criterio="suficiencia",**config))
    return resolver(caso or caso_laboratorio(),PARECERES,conflitos or [],consultar=c)

class Suficiencia(TestCase):
    def test_intervalo_estrito(self):
        def avaliar(x):
            return SuficienciaInicial(score=x,fontes=["F1"],exige_norma=False,rationale="Uma referência.").score
        for x in [None,0,.14,1]:self.assertEqual(avaliar(x),x)
        for x in [True,"0.8",-.01,1.01,float("nan"),float("inf")]:
            with self.assertRaises(ValidationError):avaliar(x)
        with self.assertRaises(ValueError):limites(criterio="outro")
    def test_iniciais_e_revisoes(self):
        m=ModeloDidatico()
        r=simular(m)
        d=r["debates"][0]
        h=d["rodadas"]
        self.assertEqual(h[0]["apoio"],m.notas)
        self.assertEqual(h[0]["fatores"],{})
        self.assertEqual(h[1]["fatores"],m.fatores)
        self.assertTrue(r["houve_debate"])
        self.assertTrue(r["convergiu"])
        self.assertEqual(r["decisao"],"revisão")
        self.assertEqual(len(h)*3,len(m.chamadas))
        self.assertLessEqual(len(m.chamadas),15)
        for a,n,x in m.chamadas:
            if x["rodada"]==1:
                self.assertEqual(x["parecer"],PARECERES[a]["resumo"])
                self.assertFalse({"pares","media","pesos","apoio"} & x.keys())
            else:
                anterior=h[x["rodada"]-2]
                self.assertNotIn(a,x["pares"])
                self.assertEqual(anterior["media"],x["media"])
                for p,y in x["pares"].items():
                    self.assertEqual(y["apoio"],anterior["apoio"][p])
                    self.assertEqual(y["justificativa"],anterior["justificativas"][p])
                novo=x["apoio"]+m.fatores[a]*(x["media"]-x["apoio"])
                self.assertAlmostEqual(novo,h[x["rodada"]-1]["apoio"][a],places=6)
        self.assertIn("nota 0.9100"," ".join(resumo(r)))
    def test_acordo_alto(self):
        r=simular(ModeloDidatico((.79,.78,.8)),amostra())
        self.assertEqual((r["decisao"],r["consumo"]["chamadas"]),("suficiente",3))
        self.assertFalse(r["houve_debate"])
        self.assertNotIn("valor",r)
    def test_fronteiras(self):
        r=simular(ModeloDidatico((.70,.70,.70)),amostra())
        self.assertEqual(r["decisao"],"suficiente")
        r=simular(ModeloDidatico((.75,.8,.78)),amostra())
        self.assertEqual(len(r["debates"][0]["rodadas"]),1)
    def test_acordo_baixo_e_zero(self):
        r=simular(ModeloDidatico((0,0,0)),amostra())
        self.assertEqual(r["decisao"],"revisão")
        self.assertTrue(r["convergiu"])
        self.assertEqual(r["debates"][0]["abstencoes"],[])
        self.assertFalse(r["houve_debate"])
    def test_quorum(self):
        r=simular(ModeloDidatico((.82,None,.83)),amostra())
        h=r["debates"][0]["rodadas"]
        self.assertAlmostEqual(h[0]["pesos"][CAD],.45/.7)
        self.assertNotIn(NOR,h[0]["pesos"])
        r=simular(ModeloDidatico((.9,None,None)),amostra())
        self.assertEqual(r["decisao"],"revisão")
        self.assertFalse(r["convergiu"])
    def test_sem_norma(self):
        r=simular(ModeloDidatico((.99,.99,.99)))
        self.assertEqual(r["decisao"],"revisão")
        self.assertIn("normativa",r["motivo"])
        self.assertTrue(r["convergiu"])
        self.assertNotIn("valor",r)
    def test_proveniencia(self):
        c=caso_laboratorio()
        f=dict(ente=c["ente"],documento=True,papel="normas",texto="Passagem do documento consultado.",
               leitura="l2",origem="Origem de controle")
        c["fontes"].update(F2=f,F3=dict(f,ente="Outro ente"),F4=dict(f,so_pista=True),F5=dict(f,retida_28=True))
        m=ModeloDidatico((.85,.87,.84))
        m.referencias=["F1","F2"]
        r=simular(m,c)
        self.assertEqual(r["decisao"],"suficiente")
        self.assertEqual(list(m.chamadas[0][2]["documentos"]),["F2"])
        self.assertNotIn("valor",r)
        m.referencias=["F3"]
        self.assertEqual(simular(m,c)["decisao"],"revisão")
        m.referencias=[]
        self.assertEqual(simular(m,c)["decisao"],"revisão")
    def test_escopo_e_mascaramento(self):
        c=amostra()
        c["pergunta"]+=" 123.456.789-01"
        m=ModeloDidatico()
        r=simular(m,c)
        self.assertNotIn("123.456.789-01",str((r,m.chamadas)))
        for k,v in [("ente","Outro ente"),("leitura","outra"),("ano","2024")]:
            c=amostra()
            c["campos_36"][0][k]=v
            self.assertEqual(simular(caso=c)["consumo"]["chamadas"],0)
    def test_erro_inicial(self):
        r=simular(ModeloDidatico((.7,1.5,.5)))
        self.assertEqual(r["decisao"],"revisão")
        self.assertEqual(r["debates"][0]["falha"]["rodada"],1)
        self.assertEqual(r["debates"][0]["rodadas"],[])
    def test_revisao_parcial(self):
        r=simular(ModeloDidatico(fatores=(.7,.22,.7)))
        self.assertEqual(r["decisao"],"revisão")
        self.assertEqual(r["debates"][0]["falha"]["rodada"],2)
        self.assertEqual(len(r["debates"][0]["rodadas"]),1)
    def test_orcamento(self):
        for teto,esperado in [(0,0),(2,0),(4,3),(7,6)]:
            r=simular(chamadas=teto)
            self.assertEqual(r["decisao"],"limite")
            self.assertEqual(r["consumo"]["chamadas"],esperado)
        r=simular(ModeloDidatico((1,0,.5),(.35,.35,.35)))
        self.assertEqual(r["decisao"],"limite")
        self.assertEqual(r["consumo"]["chamadas"],15)
    def test_arbitragem(self):
        r=simular(conflitos=[dict(a=dict(autor=CAD,fonte="F1",assunto="alíquota"),b=dict(autor=NOR,fonte="F2"))])
        self.assertEqual((r["decisao"],r["consumo"]["chamadas"]),("arbitragem",0))
    def test_grafo_e_intervencao(self):
        from langgraph.checkpoint.memory import InMemorySaver
        from langgraph.types import Command
        s=suporte.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        app=s.b.m.criar(36)
        self.addCleanup(app.canal_22.pool.shutdown,wait=False)
        for juridica in (True,False):
            caso=caso_laboratorio() if juridica else amostra()
            caso["simulado"]=False
            cfg={"configurable":{"thread_id":"prova-"+str(juridica)}}
            grafo=app.construir_cooperacao_19().compile(checkpointer=InMemorySaver())
            def parecer(papel,*a):return caso["pareceres"][papel]
            m=ModeloDidatico((.95,.62,.81))
            f=fabricar(m)
            with patch.dict(app.ponderar_36.__globals__,dict(examinar_fontes_19=parecer,specialist_llm=f,
                saida_estruturada_56=f,LIMITES_DEBATE_36=limites(criterio="suficiencia"))), \
                patch.dict(app.extensoes_95,dict(examinar_fontes_19=parecer)):
                r=grafo.invoke(dict(caso=caso,episodic_memory=[]),cfg)
                antes=len(m.chamadas)
                if juridica:
                    p=r["__interrupt__"][0].value
                    self.assertIn("normativa",p["motivo"])
                    self.assertIn("fator"," ".join(p["evidencias"]))
                    pedido=app.chave_pedido_25(app.Pedido25.model_validate(p))
                    r=grafo.invoke(Command(resume={"acao":"aprovar","pedido":pedido}),cfg)
                    self.assertEqual(len(m.chamadas),antes)
                    self.assertIn("pendente",r["resposta"]["resposta"])
                else:
                    self.assertNotIn("__interrupt__",r)
                    self.assertEqual(r["consenso_36"]["decisao"],"suficiente")
                a={"aguarda":"cooperar","eventos":[]}
                app.registrar_retorno_21({"resultado_19":r},a)
                rel=a["consenso_36"][0]
                self.assertTrue(rel["houve_debate"])
                self.assertEqual(rel["consumo"]["tokens"],antes*150)
    def test_metricas_sem_texto(self):
        from ..observacao_32 import ATIVO,LocalSpanTracer,registrar_auditoria
        t=LocalSpanTracer()
        token=ATIVO.set(t)
        try:
            r=simular()
            registrar_auditoria({"consenso_36":[r]})
            self.assertEqual(t.marcas[0]["criterio"],"suficiencia")
            self.assertEqual(t.marcas[0]["media_final"],r["media_final"])
            self.assertEqual(t.marcas[0]["chamadas"],12)
            self.assertEqual(t.marcas[1]["rodadas"],4)
            t.marcar("resumo_consenso",estado="texto livre",criterio="privado",media_final=8,
                     justificativa="informação reservada",debate="não enviar")
            self.assertEqual(t.marcas[-1],dict(etapa="resumo_consenso"))
            self.assertNotIn("Piracicaba",str(t.marcas))
        finally:
            ATIVO.reset(token)
    def test_sem_dois_pareceres(self):
        f=fabricar(ModeloDidatico())
        c=criar_consultor(f,f,dict(demais="controle",normativo="controle"),{},limites(criterio="suficiencia"))
        r=resolver(amostra(),{CAD:PARECERES[CAD]},[],consultar=c)
        self.assertEqual((r["decisao"],r["consumo"]["chamadas"]),("revisão",0))
    def test_discrepancia_proxima_ao_limite(self):
        r=simular(ModeloDidatico((.75,.8000004,.79)),amostra(),rodadas=1)
        self.assertEqual(r["decisao"],"limite")
        self.assertFalse(r["convergiu"])
