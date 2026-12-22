"""Ensaio com modelos substituídos. A amostra e os fatores de controle ficam fora do serviço."""
import json
from copy import deepcopy
from unittest import TestCase
from unittest.mock import Mock, patch
from pydantic import ValidationError
from ..consenso_36 import CAD,NOR,TEM,resolver
from ..debate_36 import ConsensusAdjustment,PosicaoInicial,criar_consultor
from .verificar_consenso_36 import amostra,PARECERES,suporte

class ModeloControle:
    def __init__(self, fatores=(.70,.60,.75), abstencao=None):
        self.fatores=dict(zip((CAD,NOR,TEM),fatores))
        self.chamadas=[]
        self.abstencao=abstencao
        self.pos={CAD:"presente",NOR:"presente",TEM:"ausente"}
    def __call__(self,papel,esquema,dados):
        self.chamadas.append((papel,esquema.__name__,deepcopy(dados)))
        if esquema is PosicaoInicial:
            return dict(position="abstenção" if papel==self.abstencao else self.pos[papel],
                        rationale=f"Leitura de controle de {papel} em {dados['fonte']}.")
        par=next(iter(dados["pares"]))
        return dict(adjustment_factor=self.fatores[papel],peer=par,
                    rationale=f"Na rodada {dados['rodada']}, considerei a leitura de {par} sobre o campo.")
def exemplo(modelo=None):
    return resolver(amostra(),PARECERES,[],consultar=modelo or ModeloControle())

class DebateAutonomo(TestCase):
    def test_limites_pydantic(self):
        for v in (.35,.85):
            self.assertEqual(ConsensusAdjustment(adjustment_factor=v,peer=NOR,rationale="Evidência F1.").adjustment_factor,v)
        for v in (.34,.86,True,"0.6",float("nan"),float("inf")):
            with self.assertRaises(ValidationError):
                ConsensusAdjustment(adjustment_factor=v,peer=NOR,rationale="Evidência F1.")
        with self.assertRaises(ValidationError):
            ConsensusAdjustment(adjustment_factor=.7,peer=NOR,rationale="    ")
    def test_revisao_simultanea(self):
        m=ModeloControle()
        r=exemplo(m)
        self.assertEqual(r['decisao'],'confirmado')
        h=r['debates'][0]['rodadas']
        self.assertEqual(h[1]['apoio'],{CAD:.825,NOR:.85,TEM:.5625})
        self.assertEqual(h[1]['fatores'],m.fatores)
        self.assertEqual(h[0]["apoio"],{CAD:1.,NOR:1.,TEM:0.})
        self.assertEqual(len(m.chamadas),len(h)*3)
        self.assertLessEqual(len(h),5)
        for p,s,d in m.chamadas:
            if s=="PosicaoInicial":
                self.assertNotIn("pares",d)
                continue
            prev=h[d['rodada']-2]
            self.assertNotIn(p,d['pares'])
            self.assertEqual(d["media"],prev["media"])
            for a,v in d['pares'].items():
                self.assertEqual(v['justificativa'],prev['justificativas'][a])
                self.assertEqual(v['apoio'],prev['apoio'][a])
    def test_sem_debate_por_acordo(self):
        m=ModeloControle()
        m.pos[TEM]='presente'
        self.assertEqual(exemplo(m)['decisao'],'sem divergência comparável')
        self.assertEqual(len(m.chamadas),3)
    def test_abstencao_renormaliza(self):
        m=ModeloControle(abstencao=NOR)
        d=exemplo(m)['debates'][0]
        self.assertEqual(d['abstencoes'],[NOR])
        self.assertAlmostEqual(d['rodadas'][0]['pesos'][CAD],.45/.7)
        self.assertEqual(sum(p==NOR for p,_,_ in m.chamadas),1)
        self.assertTrue(all(NOR not in r['fatores'] for r in d['rodadas']))
    def test_teto_rodadas(self):
        m=ModeloControle((.35,.35,.35))
        r=exemplo(m)
        self.assertEqual(r['decisao'],'limite')
        self.assertEqual(len(m.chamadas),15)
        self.assertNotIn('valor',r)
    def test_baixo_apoio(self):
        m=ModeloControle((.8,.8,.8))
        m.pos[NOR]='ausente'
        self.assertEqual(exemplo(m)['decisao'],'revisão')
    def test_ajuste_invalido_retem_rodada(self):
        r=exemplo(ModeloControle((.6,.93,.8)))
        self.assertEqual(r['decisao'],'revisão')
        d=r['debates'][0]
        self.assertEqual(d['falha']['agente'],NOR)
        self.assertEqual(len(d['rodadas']),1)
        self.assertNotIn('valor',r)
    def test_falha_e_privacidade(self):
        def falha(*a):raise TimeoutError("informação confidencial")
        r=exemplo(falha)
        self.assertEqual(r["decisao"],"revisão")
        self.assertNotIn('confidencial',str(r))
        self.assertNotIn('valor',r)
    def test_sem_prova_e_outro_ente(self):
        for k,x in [('leitura','outra'),('ano','2000'),('ente','Outro/SP'),('valor','diverso')]:
            caso=amostra()
            caso["campos_36"][0][k]=x
            m=ModeloControle()
            self.assertIn(resolver(caso,PARECERES,[],consultar=m)['decisao'],('revisão','abstenção · prova incompatível'))
            self.assertFalse(m.chamadas)
    def test_identidade_da_fonte(self):
        for chave,valor in [("ente","Outro/SP"),("texto","X"+amostra()["campos_36"][0]["valor"])]:
            caso=amostra()
            caso["fontes"]["F1"][chave]=valor
            m=ModeloControle()
            self.assertEqual(resolver(caso,PARECERES,[],consultar=m)["decisao"],"revisão")
            self.assertFalse(m.chamadas)
    def test_par_invalido(self):
        m=ModeloControle()
        def eco(p,e,d):
            v=m(p,e,d)
            if e is ConsensusAdjustment:v["peer"]=p
            return v
        self.assertEqual(exemplo(eco)["decisao"],"revisão")
    def test_varios_campos(self):
        caso=amostra()
        caso["campos_36"]*=2
        m=ModeloControle()
        self.assertIn("abstenção",resolver(caso,PARECERES,[],consultar=m)["decisao"])
        self.assertFalse(m.chamadas)
    def test_fontes_conflitantes(self):
        caso=amostra()
        m=ModeloControle()
        par=dict(a=dict(autor=CAD,fonte="F1",assunto="alíquota"),b=dict(autor=NOR,fonte="F2"))
        self.assertEqual(resolver(caso,PARECERES,[par],consultar=m)['decisao'],'arbitragem')
        self.assertFalse(m.chamadas)
    def test_modelos_por_papel_e_dados(self):
        def fabrica(esquema):
            def inv(msg,config):
                self.assertNotIn("123.456.789-01",msg[-1].content)
                return {"position":"presente","rationale":"Dado 123.456.789-01"}
            return Mock(invoke=inv)
        a,b=Mock(side_effect=fabrica),Mock(side_effect=fabrica)
        consultar=criar_consultor(a,b,dict(demais='geral',normativo='especialista'),{})
        r=resolver(amostra(),{p:dict(resumo="declara 123.456.789-01") for p in PARECERES},[],consultar=consultar)
        self.assertNotIn("123.456.789-01",str(r))
        self.assertEqual((a.call_count,b.call_count),(2,1))
        self.assertEqual(r['debates'][0]['modelos'][NOR],'especialista')
    def test_servico_usa_tres_papeis(self):
        s=suporte.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        app=s.b.m.criar(36)
        self.addCleanup(app.canal_22.pool.shutdown,wait=False)
        caso=amostra()
        caso["simulado"]=False
        m=ModeloControle()
        def fabricar(schema):
            def inv(msg,config):
                papel=config['run_name'].split('.')[1]
                return m(papel,schema,json.loads(msg[-1].content))
            return Mock(invoke=inv)
        def parecer(papel,*a):return caso["pareceres"][papel]
        with patch.object(app,"examinar_fontes_19",side_effect=parecer) as leitor, \
             patch.dict(app.extensoes_95,{"examinar_fontes_19":leitor}), \
             patch.object(app,"saida_estruturada_56",side_effect=fabricar), \
             patch.object(app,"specialist_llm",side_effect=fabricar):
            r=app.cooperacao_19.invoke(dict(caso=caso,episodic_memory=[]))
        self.assertEqual(r["consenso_36"]["decisao"],"confirmado",r['consenso_36'])
        self.assertEqual(len(r['episodic_memory']),3)
        self.assertGreater(len(m.chamadas),3)
        audit={"aguarda":"cooperar","eventos":[]}
        app.registrar_retorno_21({"resultado_19":r},audit)
        self.assertEqual(audit["consenso_36"][0]["debates"][0]["rodadas"][1]["fatores"],m.fatores)
