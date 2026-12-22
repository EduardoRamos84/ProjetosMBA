"""Bloco 38. Ensaios locais sem chaves, faturamento, busca externa ou escrita de conversa."""
import asyncio,time,json
from unittest import TestCase
from langchain_core.messages import HumanMessage,SystemMessage,AIMessage,ToolMessage
from pydantic import BaseModel,ValidationError
from .. import watchdog_38 as w,integridade_128 as integro
from ..autonomia_35 import API,CSV,pedido
from ..supervisao import lacunas_pedido_95
from ..sintese_126 import extrato_cadastral
from ..saida_estruturada import RespostaPrevidenciaria
from .verificar_criterios_127 import cadastro,complementar,NOTA,ART
from .verificar_resiliencia_126 import simular

class Contrato(BaseModel):
    valor:int

class Modelo:
    def __init__(self,seq):
        self.seq=iter(seq)
        self.prompts=[]
    async def ainvoke(self,entrada,config):
        self.prompts.append([m.text for m in entrada])
        obj=next(self.seq)
        if isinstance(obj,Exception):raise obj
        return obj

def formatar(seq,**op):
    cliente=Modelo(seq)
    with w.escopo(op) as s:
        try:w.extrair("cadastro",cliente,Contrato,[SystemMessage(content="Não alterar a fonte."),HumanMessage(content="Consulta.")],{})
        except (w.Limite38,ValidationError,PermissionError):pass
        return s.relatorio(),cliente.prompts

def leitura(falha,restricao="",veto=False):
    q=HumanMessage(content="Consulte o DRAA de Itu/SP de 2024. "+restricao,id="p1")
    a=dict(ente="Itu",uf="SP",exercicio=2024,categoria="Ente")
    req=pedido(API,dict(**a,tipo_consulta="draa"),"teste")
    c=req.tool_calls[0]
    def provedor():
        if falha=="prazo":time.sleep(.15)
        return ToolMessage(content="HTTP Error 500" if falha=="http" else "ok",name=API,tool_call_id=c["id"])
    with w.escopo(dict(api=.02 if falha=="prazo" else 2)) as s:
        m=w.ler(c,provedor)
        par=dict(action="consultar",resource="declaracao_previdenciaria")
        g=dict(pedido=q.id,bloqueio=veto,recortes_35=[dict(**par, filter_entity="Itu",filter_uf="SP",filter_topic="DRAA",filter_period="2024",is_follow_up=False)],
               router_35=dict(status="autorizado",pedido=q.id,pares=[dict(**par,destino="C")]))
        state=dict(messages=[q,req,m],guarda_28=g)
        alternativa=w.oferecer(state,req,{c["id"]:m})
        if falha=="prazo" and not restricao and not veto and alternativa is None:raise AssertionError("Contingência não proposta")
        if alternativa is None:alternativa=w.contingencia(state,req,{c["id"]:m},pedido(CSV,a,"teste do plano"))
        origem=alternativa.response_metadata.get("contingencia_38")
        if origem:
            chamada=alternativa.tool_calls[0]
            fonte=cadastro()[-1].model_copy(update={"tool_call_id":chamada["id"]})
            w.ler(chamada,lambda:fonte,origem)
        return s.relatorio(),m

def demonstrar_128():
    out={}
    for nome in ("normal","prazo","http"):
        r,_=leitura(nome)
        out[nome]=dict(resultados=[e["resultado"] for e in r["eventos"]],contingencias=r["contingencias"],
            timeouts=r["timeouts"],p99_ms=r["p99_ms"],taxa_timeout=r["taxa_timeout"])
    for nome,seq in (("formato recuperado",[{},{"valor":"x"},{"valor":3}]),("tentativas esgotadas",[{}, {}, {}]),
                     ("veto",[PermissionError()])):
        r,_=formatar(seq)
        out[nome]=dict(estrategias=[e["estrategia"] for e in r["eventos"]],
            resultado=r["eventos"][-1]["resultado"],taxa_recuperacao=r["taxa_recuperacao"])
    for caso in ("omissão","novo veto","sem apoio"):
        with w.escopo():
            a,_=simular(caso)
            out[caso]=dict(entrega=a["status"],auditor=a["fidelidade_37"]["status"])
    return out

class Resiliencia38(TestCase):
    def test_exemplos(self):
        d=demonstrar_128()
        self.assertEqual(d['normal']['contingencias'],0)
        self.assertEqual(d['prazo']['resultados'],['prazo_esgotado','ok'])
        self.assertEqual(d['http']['resultados'],['falha_servidor','ok'])
        self.assertEqual(d["formato recuperado"]["taxa_recuperacao"],100)
        self.assertEqual(d["tentativas esgotadas"]["taxa_recuperacao"],0)
        self.assertEqual(d["omissão"]["auditor"],"PASS")
        for k in ("novo veto","sem apoio"):self.assertEqual(d[k]["entrega"],"retida")
    def test_sem_repetir_veto(self):
        r,p=formatar([PermissionError("não registrar")])
        self.assertEqual(len(p),1)
        self.assertNotIn("não registrar",str(r))
    def test_orcamento(self):
        r,p=formatar([{}, {}, {}],extras=1)
        self.assertEqual(len(p),2)
        r,p=formatar([{}, {}, {}],operacoes=1)
        self.assertEqual(r["motivo"],"limite_operacoes")
        self.assertEqual(len(p),1)
    def test_instrucoes(self):
        r,p=formatar([{}, {},dict(valor=4)])
        self.assertEqual(len(set(i[0] for i in p)),3)
        self.assertTrue(all(i[0].startswith("Não alterar") and i[-1]=="Consulta." for i in p))
        self.assertIsNone(r["tokens_adicionais"])
        self.assertIsNone(r["usd_adicionais"])
    def test_suspensao(self):
        with w.escopo(suspenso=lambda:True) as s:
            with self.assertRaises(PermissionError):s.reservar("api","cadastro")
    def test_recorte(self):
        for r in (leitura("http","Somente API.")[0],leitura("http",veto=True)[0]):
            self.assertEqual(r["contingencias"],0)
    def test_descartar(self):
        r,m=leitura("prazo")
        self.assertTrue(m.artifact["sem_evidencia"])
        self.assertTrue(r["eventos"][0]["descartar_retorno_tardio"])
        self.assertEqual(m.status,"error")
    def test_cancelar(self):
        async def provar():
            evento={}
            with self.assertRaises(w.Prazo):await w.vigiar(lambda:asyncio.sleep(.2),.01,evento)
            self.assertTrue(evento['cancelada_localmente'])
        asyncio.run(provar())
    def test_turno(self):
        with w.escopo(turno=.001) as s:
            time.sleep(.003)
            with self.assertRaises(w.Prazo):s.conferir()
            self.assertEqual(s.motivo,"prazo_turno")
        self.assertIsNone(w.ATUAL.get())
    def test_outra_chamada(self):
        with w.escopo():
            with self.assertRaises(ValueError):w.ler(dict(name=CSV,id="a"),lambda:cadastro()[-1])
    def test_valores(self):
        for op in [dict(api=float("inf")),dict(extras=3),dict(tentativas=0),dict(operacoes=True),dict(web=None)]:
            with self.assertRaises(ValueError):w.politica(**op)
    def test_csv(self):
        seq=cadastro()
        obj=RespostaPrevidenciaria.model_validate_json(extrato_cadastral(seq).text)
        a="Plano Financeiro: falta passagem cadastral com a taxa de administração declarada."
        l=[a,a.replace("Financeiro","Previdenciário"),"Sem prova de vigência."]
        obj=obj.model_copy(update={"limitacoes":l})
        self.assertEqual(integro.reconciliar(obj,seq)[0].limitacoes,l[1:])
        self.assertEqual(integro.reconciliar(obj.model_copy(update={"fontes":[]}),seq)[0].limitacoes,l)
        seq[-1].artifact["retida_28"]=True
        self.assertEqual(integro.reconciliar(obj,seq)[0].limitacoes,l)
    def test_vigencia(self):
        obj=RespostaPrevidenciaria.model_validate_json(extrato_cadastral(cadastro()).text)
        l="Confirmar se o texto do art. 2 estava vigente em 2024. A data não comprova vigência."
        obj=obj.model_copy(update=dict(resposta=ART,limitacoes=[l]))
        self.assertFalse(lacunas_pedido_95("Mostre o art. 2.",obj))
        self.assertTrue(integro.perde_obrigacoes(obj,obj.model_copy(update=dict(resposta="Art. 2."))))
    def test_numeros(self):
        with self.assertRaises(ValueError) as ctx:complementar(NOTA.replace("2023","2021"))
        self.assertEqual(ctx.exception.dados_seguros["valores_verificaveis"],["2021"])
    def test_p99(self):
        eventos=[dict(operacao=i,ms=i,tentativa=1,resultado="ok") for i in range(1,101)]
        self.assertEqual(w.metricas(eventos)["p99_ms"],99)
        self.assertIsNone(w.metricas([])["taxa_recuperacao"])

