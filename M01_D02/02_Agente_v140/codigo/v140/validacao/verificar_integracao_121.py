"""Testes locais de integração e de limites. Sem credenciais, sem acesso externo."""
from unittest import TestCase
from unittest.mock import Mock,patch
from types import SimpleNamespace
import json
from langchain_core.messages import HumanMessage,AIMessage,ToolMessage
from langchain_core.outputs import LLMResult,ChatGeneration
from .verificar_consenso_36 import amostra,PARECERES,suporte
from .verificar_debate_120 import ModeloControle
from ..debate_36 import criar_consultor
from ..consenso_36 import resolver,CAD,NOR,TEM,resumo
from ..controle_consenso import limites
from ..evidencia_36 import valores,elegivel,candidatas,concisa
from ..contexto_35 import vincular_apoio
from ..routing_35 import CAPABILITY_GRAPH

def fabricar(m,com_uso=True):
    def modelo(esquema):
        def inv(msg,config):
            agente=config["run_name"].split(".")[1]
            if com_uso:
                resp=AIMessage(content="",usage_metadata={"input_tokens":120,"output_tokens":30,"total_tokens":150})
                retorno=LLMResult(generations=[[ChatGeneration(message=resp)]])
                from ..controle_consenso import Consumo
                callbacks=config["callbacks"]
                for cb in getattr(callbacks,"handlers",callbacks):
                    if isinstance(cb,Consumo):cb.on_llm_end(retorno)
            return m(agente,esquema,json.loads(msg[-1].content))
        return Mock(invoke=inv)
    return modelo

def ensaio(op,modelo=None,com_uso=True):
    m=modelo or ModeloControle()
    fab=fabricar(m,com_uso)
    c=criar_consultor(fab,fab,{"demais":"geral","normativo":"normativo"},{},op)
    return resolver(amostra(),PARECERES,[],consultar=c)

class Limites(TestCase):
    def test_tokens(self):
        r=ensaio(limites())
        self.assertEqual(r['consumo']['tokens'],1800)
        self.assertIsNone(r['consumo']['usd_estimado'])
        self.assertEqual(r["consumo"]["chamadas"],12)
        self.assertEqual([m['agente'] for m in r['consumo']['medicoes']],[CAD,NOR,TEM]*4)
        self.assertIn("entrada 120"," ".join(resumo(r)))
    def test_teto(self):
        r=ensaio(limites(2,15))
        self.assertEqual((r['decisao'],r['consumo']['chamadas']),("limite",6))
    def test_rodada_inteira(self):
        r=ensaio(limites(5,5))
        self.assertEqual((r['decisao'],r['consumo']['chamadas']),("limite",3))
        self.assertEqual(len(r['debates'][0]['rodadas']),1)
    def test_desligar(self):
        r=ensaio(limites(5,0))
        self.assertEqual((r['decisao'],r['consumo']['chamadas']),("limite",0))
    def test_tarifas_ficticias(self):
        r=ensaio(limites(5,15,.0001,{"demais":[1,2],"normativo":[2,3]}))
        self.assertEqual(r['consumo']['chamadas'],1)
        self.assertAlmostEqual(r['consumo']['usd_estimado'],.00018)
        self.assertEqual(r['decisao'],"limite")
        self.assertNotIn("valor",r)
    def test_uso_ausente(self):
        r=ensaio(limites(5,15,1,{"demais":[1,2],"normativo":[2,3]}),com_uso=False)
        self.assertEqual(r['consumo']['chamadas'],1)
        self.assertIsNone(r['consumo']['tokens'])
        self.assertIsNone(r['consumo']['usd_estimado'])
        self.assertEqual(r['decisao'],"limite")
    def test_acordo(self):
        m=ModeloControle()
        m.pos[TEM]="presente"
        r=ensaio(limites(),m)
        self.assertEqual(r["situacao"],"acordo inicial")
        self.assertEqual(r['consumo']['chamadas'],3)
    def test_entradas_invalidas(self):
        for op in [(0,15),(6,10),(3,16),(True,2),(3,-1),(2,7,.5,{}),(1,1,float('nan'))]:
            with self.assertRaises(ValueError):limites(*op)
    def test_ausencia(self):
        r=resolver(dict(task_id="teste"),{},[],consultar=ModeloControle())
        self.assertEqual(r["situacao"],"sem evidência elegível")

class Municipio(TestCase):
    def caso(self,alvo="Município/SP",quant=1,texto="Itu/SP, lei municipal",atual=True):
        h=HumanMessage(id="x",content="Qual legislação a fundamenta?")
        p=dict(action="pesquisar",resource="legislacao")
        r=dict(status="autorizado",pedido="x" if atual else "y",pares=[dict(**p,destino=CAPABILITY_GRAPH[tuple(p.values())])]*quant)
        g=dict(router_35=r,pedido="x",recortes_35=[dict(**p,filter_entity="Itu",filter_uf="SP")]*quant)
        msg=AIMessage(content="",tool_calls=[dict(id="tc",name="consulta_vetorial",args=dict(ente_da_norma=alvo,pergunta=texto))])
        out=vincular_apoio(dict(guarda_28=g,messages=[h]),msg)
        self.assertEqual(msg.tool_calls[0]["args"]["ente_da_norma"],alvo)
        return out.tool_calls[0]["args"]["ente_da_norma"]
    def test_resolver(self):self.assertEqual(self.caso(),"Itu/SP")
    def test_escopo(self):
        for x in ("Município/RJ","União","Outro/SP"):
            self.assertEqual(self.caso(x),x)
        for kw in [dict(quant=2),dict(atual=False),dict(texto="lei federal"),dict(texto="Outro/SP")]:
            self.assertEqual(self.caso(**kw),"Município/SP")

class Fluxo(TestCase):
    def setUp(self):
        self.p="Como consta a segregação de massa civil no DRAA de 2026?"
        self.valor="Instituída no exercício ou mantida"
        self.ref="CSV CADPREV — 28-Segregação de Massa.csv — recorte 06/11/2026"
        self.texto=f"Exercício do DRAA: 2026. Categoria: Todas.\nSegregação de massa civil: {self.valor}.\nPlano Financeiro\nAlíquota patronal total: 10%"
        self.art=dict(exercicio=2026,ente=dict(municipio="Itu",uf="SP"),quadro_csv={"envio":"2026-05-18"},fontes=[self.ref])
        self.m=ToolMessage(content=self.texto,name="consulta_csv_cadprev",artifact=self.art,tool_call_id="u")
    def test_campo(self):
        self.assertEqual(valores(self.m,self.p),[("segregacao_civil","2026",self.valor)])
        self.assertFalse(valores(self.m,"Qual a contribuição?"))
        for t in [self.texto*2,self.texto.replace("2026","2024"),self.texto.replace(self.valor,"ausente")]:
            self.assertFalse(valores(self.m.model_copy(update={"content":t}),self.p))
        self.assertFalse(valores(self.m.model_copy(update={"artifact":dict(self.art,retida_28=True)}),self.p))
    def test_ambiguidade(self):
        f=dict(ente="Itu/SP",leitura="u",origem=self.ref,papel="cadastro",texto=self.texto)
        self.assertEqual(candidatas(self.m,dict(F1=f,F2=f),self.p),[])
        self.assertEqual(candidatas(self.m,dict(F1={**f,"leitura":"outra"}),self.p),[])
    def test_escopo_da_resposta(self):
        caso=dict(ente="Itu/SP",campos_36=[dict(campo="segregacao_civil",ano="2026",ente="Itu/SP",valor=self.valor)])
        for p in [self.p+" E as alíquotas?",self.p+" E a lei?","Qual o custeio?"]:
            self.assertEqual(concisa(dict(caso,pergunta=p),self.texto,[],dict(decisao="confirmado"))[0],self.texto)
        t,av=concisa(dict(caso,pergunta=self.p),self.texto,["Aviso.","Aviso."],dict(decisao="confirmado"))
        self.assertNotIn("10%",t)
        self.assertIn("não permite",t)
        self.assertEqual(av.count("Aviso."),1)
    def test_supervisor_ate_registro(self):
        s=suporte.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        app=s.b.m.criar(36)
        self.addCleanup(app.canal_22.pool.shutdown,wait=False)
        for curto in [False,True]:
            m=self.m
            if curto:
                art=dict(self.art,referencia_segregacao=dict(ano=2026,valor_lido=self.valor),consulta_curta="segregacao")
                m=m.model_copy(update={"artifact":art,"content":"Itu/SP · DRAA 2026. Campo declarado · «"+self.valor+"»."})
            mensagens=[HumanMessage(content=self.p,id="x"),AIMessage(content="",response_metadata=dict(pedido_composto_26=dict(nome="Itu",uf="SP"))),m]
            base=amostra()["base"]
            base.update(resposta=m.text,fontes=[self.ref])
            dados=dict(pedido_48=AIMessage(content=json.dumps(base)),entrada_48="x",retornos_48={})
            ns=app.supervisionar_19.__globals__
            with patch.dict(ns,dict(preparar_consulta_48=lambda *a:dados,fontes_do_papel_48=lambda *a:{"a":dict(fonte=self.ref,texto=m.text,documento=False)})):
                comando=app.supervisionar_19(dict(messages=mensagens),{})
            self.assertEqual(comando.goto,"cooperar")
            obj=comando.update["caso_19"]
            self.assertEqual(obj['campos_36'][0]['valor'],self.valor)
            controle=ModeloControle()
            fab=fabricar(controle,False)
            def parecer(papel,*a):
                return dict(resumo="Leitura presente." if papel!="temporal" else "O campo não informa o valor declarado.",fatos=[],pendencias=[])
            with patch.dict(app.ponderar_36.__globals__,dict(examinar_fontes_19=parecer,specialist_llm=fab,saida_estruturada_56=fab,LIMITES_DEBATE_36=limites())),patch.dict(app.extensoes_95,dict(examinar_fontes_19=parecer)):
                normal=app.cooperacao_19.invoke(dict(caso=obj,episodic_memory=[]))
                self.assertEqual(normal["consenso_36"]["consumo"]["chamadas"],0)
                self.assertEqual(normal["consenso_36"]["decisao"],"síntese")
                self.assertNotIn("__interrupt__",normal)
                # A medição histórica continua reproduzível em laboratório com os mesmos pareceres.
                r=app.cooperacao_19.invoke(dict(caso=dict(obj,laboratorio_36=True),episodic_memory=[]))
            audit={"aguarda":"cooperar","eventos":[]}
            app.registrar_retorno_21({"resultado_19":r},audit)
            d=audit["consenso_36"][0]
            self.assertEqual(d['decisao'],"confirmado",d)
            self.assertEqual(d['consumo']['chamadas'],12)
            self.assertEqual(d['debates'][0]['rodadas'][1]['fatores'],controle.fatores)
