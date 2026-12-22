"""Controles inteiramente locais. Nunca importados pelo pacote de atendimento."""
import asyncio
import json
import tempfile
from pathlib import Path
from threading import Event
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from .. import fidelidade_37 as f, resiliencia_37 as r, painel_bloco as painel
from ..sintese_126 import extrato_cadastral,completar_comparacao,rotulo
from .verificar_fidelidade_125 import entrada, fonte, proposta, veredito

TEXTO="A base de referência é o exercício anterior."
def simular(caso,**op):
    q="Indique o período de referência."
    base=entrada(q)
    g=dict(pedido="p1",entrada_sanitizada=q,ancora_37=base,router_35=dict(status="autorizado",pares=[]))
    if caso=="rotina":
        base["risco"]="rotina"
        base["selo"]=f.selo({k:v for k,v in base.items() if k!="selo"})
    state=dict(guarda_28=g,candidata_21=proposta("Proposta inicial.")["messages"][0],auditoria_21={})
    chamadas=[]
    def preparar(s,config):
        return proposta(json.loads(s["candidata_21"].text)["resposta"],status="retida" if caso=="veto" else "aprovada")
    class Redator:
        def with_structured_output(self,*args,**kwargs):return self
        async def ainvoke(self,msg,config):
            chamadas.append(("worker",msg[0].text))
            if caso=="prazo do redator":await asyncio.sleep(1)
            return dict(conclusao="O período é o exercício anterior.",trechos=[dict(item=1,fonte="E1",
                trecho=TEXTO if caso!="trecho falso" else "Outro exercício sem lastro.")])
    class Auditor:
        async def ainvoke(self,msg,config):
            chamadas.append(("auditor",msg[0].text))
            if caso=="prazo":await asyncio.sleep(1)
            if caso=="falha técnica":raise ValueError("valor privado que não pode ser registrado")
            if caso=="formato" and len(chamadas)==1 or caso=="formato persistente":return {}
            if caso=="citação inválida":return veredito(True,"Outro conteúdo","Não confere")
            if caso in ("normal","formato") or caso=="omissão" and len(chamadas)==3:
                return veredito(True,TEXTO,"Consta da leitura.")
            v=veredito(False,TEXTO,"Faltou o período.")
            if caso!="contradição":v["conferencias"][0]["situacao"]="omitida"
            if caso=="sem apoio":v["conferencias"][0]["provas"]=[]
            return v
    ns=dict(RESILIENCIA_37=dict(segundos=.025 if caso.startswith("prazo") else 2,**op),
            suspensao_28=Event(),MODELO_LLM="simulado",PROVEDOR_LLM="openai",model=Redator(),
            entregar_com_trilha_31=preparar,validar_entrega_24=lambda *a:None,
            conferir_resposta_21=lambda s:SimpleNamespace(goto="entregar" if caso!="novo veto" else "revisao_humana_21",update={}))
    with patch.object(f,"fabricar_auditor",return_value=Auditor()),patch.object(f,"consultar_fontes",return_value=fonte(TEXTO)):
        a=f.entregar(ns,state,{})["auditoria_21"]
    return a,chamadas

def demonstrar_resiliencia():
    casos={}
    for nome in ("normal","rotina","prazo","formato","omissão","sem apoio","veto","falha técnica","limite"):
        a,_=simular(nome)
        rel=a["fidelidade_37"]
        casos[nome]=dict(status=rel["status"],**rel["resiliencia"])
    return casos

class Resiliencia(TestCase):
    def test_matriz(self):
        d=demonstrar_resiliencia()
        self.assertEqual([x["status"] for x in d.values()],["PASS","dispensada","FAIL","PASS","PASS","FAIL","retida","FAIL","FAIL"])
        self.assertEqual([x["chamadas"] for x in d.values()],[1,0,1,2,3,1,0,1,3])
        self.assertTrue(d["prazo"]["eventos"][0]["cancelada_localmente"])
        self.assertTrue(d["omissão"]["recuperada"])
        self.assertEqual(d["prazo"]["timeouts"],1)
    def test_mutacao_e_ancora(self):
        a,c=simular("omissão")
        self.assertEqual([x[0] for x in c],["auditor","worker","auditor"])
        self.assertEqual(c[0][1],c[-1][1])
        self.assertIn(TEXTO,a["final"]["resposta"])
        r=a["fidelidade_37"]
        self.assertEqual(r["chamadas"],2)
        self.assertEqual(r["selo_publicacao"],f.selo(a["final"]))
        self.assertIn("revertida",[x["acao"] for x in r["trilha"]])
    def test_formato(self):
        a,c=simular("formato")
        self.assertNotEqual(c[0][1],c[1][1])
        self.assertIsNone(a["fidelidade_37"]["resiliencia"]["usd"])
        self.assertEqual(a["fidelidade_37"]["chamadas"],2)
    def test_retencoes(self):
        for k,n in [("contradição",1),("sem apoio",1),("trecho falso",2),("novo veto",2),("formato persistente",2),
                    ("prazo do redator",2),("limite",3),("citação inválida",1),("falha técnica",1)]:
            with self.subTest(caso=k):
                a,c=simular(k)
                self.assertEqual(len(c),n)
                self.assertEqual(a["status"],"retida")
                self.assertNotIn("Proposta inicial",str(a["final"]))
                self.assertNotIn("valor privado",str(a))
    def test_classificar(self):
        a,_=simular("citação inválida")
        d=a["fidelidade_37"]["trilha"][1]["parecer"]
        self.assertEqual((d["etapa"],d["causa"]),("validacao","citacao_invalida"))
    def test_opcao(self):
        for k in ["omissão","formato"]:
            a,c=simular(k,corrigir=False)
            self.assertEqual((len(c),a["status"]),(1,"retida"))
    def test_orcamento(self):
        for dados in [dict(segundos=-1),dict(turno=1),dict(tarifas={"worker":[1]}),dict(etapa=float("nan"))]:
            with self.assertRaises(ValueError):r.politica(**dados)
        with self.assertRaises(r.Prazo):r.Relogio({},-1000).conferir()
    def test_escopo(self):
        with self.assertRaises(PermissionError):r.Relogio({},suspenso=lambda:True).conferir()
    def test_rotulo(self):
        item="Plano X: não consigo confirmar o percentual declarado."
        self.assertEqual(rotulo(item,"2,10%.","Plano X informa 2,10%"),"Plano X")
        self.assertEqual(rotulo(item,"2,10%.","Plano X informa 12,10%"),item)
        item="Plano X: não consigo confirmar a vigência."
        self.assertEqual(rotulo(item,"2,10%.","Plano X informa 2,10%"),item)
    def test_filtrar_conversa(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(painel,"BASE",Path(temp)/"v140"):
            raiz=Path(temp)/"conversas/v140/bloco_37"
            raiz.mkdir(parents=True)
            for nome in ("a","b"):(raiz/("cooperacao_31I_"+nome+".sqlite")).touch()
            self.assertEqual(painel.escolher_37("v140"),("",[]))
            self.assertEqual(painel.escolher_37("v140","b","a")[0],"b")
            with self.assertRaises(ValueError):painel.escolher_37("v140","../x")
    def test_artigo(self):
        origem="PDF [Ibaté/SP] Norma de controle, art. 2, p. 3"
        trecho="Art. 2. Até 2% da base do exercício anterior."
        f1=dict(papel="normas",documento=True,ente="Ibaté/SP",origem=origem,texto=trecho,leitura="k1")
        caso=dict(ente="Ibaté/SP",pergunta="Os dados comprovam o cumprimento?",fontes={"F1":f1},base={"fontes":[origem]},
            comparacao_taxa="Comparação",escopo_36=dict(autorizados=["Ibaté/SP"],leituras=["k1"]))
        t="Comparação · "+origem
        saida,limites=completar_comparacao(caso,t,["Outra lacuna."])
        self.assertIn(trecho,saida)
        self.assertTrue(saida.startswith("Os percentuais"))
        self.assertEqual(limites,["Outra lacuna."])
        for flag in ("so_pista","corte_do_documento_95","retida_28"):
            with patch.dict(f1,{flag:True}):self.assertEqual(completar_comparacao(caso,t,[])[0],t)
    def test_csv_vinculado(self):
        m=ToolMessage(content=json.dumps(dict(regime="RPPS",assunto="Custeio e contribuições",
            resposta="Exercício do DRAA: 2025\nPlano Financeiro\nComponente — Taxa de Administração: 1,25%\nEnvio selecionado: 2025-02-03",
            fontes=["CSV CADPREV · Plano de Custeio"],limitacoes=["Falha HTTP 500","Vigência pendente."])),
            name="consulta_csv_cadprev",tool_call_id="l",artifact=dict(ente=dict(municipio="Itu",uf="SP",cnpj="12345678901234"),
            categoria="Ente",exercicio=2025,quadro_csv=dict(envio="2025-02-03",planos={"Financeiro":{"Taxa de Administração":["1.25"]}})))
        q="No DRAA de 2025 de Itu/SP, qual a taxa de administração do plano Financeiro?"
        ai=AIMessage(content="",tool_calls=[dict(name=m.name,args={},id="l")])
        def extrato(s):return extrato_cadastral([HumanMessage(content=s),ai,m])
        resp=json.loads(extrato(q).text)
        self.assertIn("1,25%",resp["resposta"])
        self.assertEqual(len(resp["limitacoes"]),2)
        for s in [q.replace("2025","2026"),q.replace("SP","MG"),q+" Compare com a lei.",q+" E a suplementar?",q+" E o plano Previdenciário?"]:
            self.assertIsNone(extrato(s))
        with patch.dict(m.artifact,retida_28=True):self.assertIsNone(extrato(q))
