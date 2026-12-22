"""Regressões locais do Bloco 37. Dados fictícios e pareceres simulados, sem APIs."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import Mock
import json
from langchain_core.messages import AIMessage,HumanMessage,ToolMessage
from .. import criterios_127 as cr, resiliencia_37 as res, fidelidade_37 as f
from ..ajustes_125 import diagnosticar,organizar
from ..sintese_126 import extrato_cadastral
from ..saida_estruturada import RespostaPrevidenciaria
from .verificar_fidelidade_125 import proposta,entrada,veredito
from .verificar_resiliencia_126 import simular

PERGUNTA="Em Itu/SP, para o DRAA de 2024, confira o período de referência."
CSV="CSV CADPREV — 23-Plano de Custeio Lei.csv"
ENVIO="CSV CADPREV — 11-Encaminhamento do DRAA.csv"
SEG="CSV CADPREV — 28-Segregação de Massa.csv"
CAB="Itu/SP · DRAA civil 2024 · CSV CADPREV."
ART="Art. 2. O cálculo considera o exercício financeiro anterior."
NOTA="Não há prova do período utilizado. Se a apuração for para 2024, o exercício anterior é 2023."
def fontes():
    return dict(E1=dict(origem=CSV,ente="Itu/SP",leitura="t",texto=CAB,papel="cadastro"),
                E2=dict(origem="PDF [Itu/SP] Norma fictícia, art. 2",ente="Itu/SP",leitura="n",texto=ART,papel="normas"))
def itens():
    return [dict(fonte=k,trecho=v["texto"]) for k,v in fontes().items()]
def falha():
    v=veredito(False,ART,"Período indicado na terceira ressalva.",mover=3)
    v["conferencias"][0].update(situacao="omitida",provas=itens())
    return v
def reorganizar(novo_fail=False,sem_prova=False,trocar=False):
    auditores=[]
    def preparar(revisao):
        p=proposta("Comparação dos dados.",["Limite da amostra.","Falta a vigência.",NOTA])
        a=p["auditoria_21"]
        obj=RespostaPrevidenciaria.model_validate(a["final"])
        a["final"]=organizar(obj,[PERGUNTA],revisao).model_dump()
        p["messages"]=[AIMessage(content=json.dumps(a["final"]))]
        return p
    def ler(_):
        d=fontes()
        if trocar and auditores:d['E2']['texto']+=" Outra redação."
        return d
    def avaliar(dados,uso):
        uso.update(invocada=True,entrada=0,saida=0,tokens=0)
        auditores.append(deepcopy(dados["resposta_provisoria"]))
        if len(auditores)==2 and not novo_fail and NOTA in auditores[1]["resposta"]:
            return veredito(True,ART,"Ressalva conferida na proposta reorganizada.") | {
                "conferencias":[dict(item=1,situacao="atendida",provas=itens(),motivo="Exercício condicional.")]}
        v=falha()
        if sem_prova:v["conferencias"][0]["provas"]=[]
        return v
    redator=Mock(side_effect=AssertionError("Reorganização não pode chamar o redator."))
    resultado=f.executar(entrada(PERGUNTA),preparar,ler,lambda:("regulatorio","simulação"),
                         avaliar,"controle",corrigir=redator)
    redator.assert_not_called()
    return resultado["auditoria_21"],auditores

def complementar(texto,trechos=None):
    original=RespostaPrevidenciaria.model_validate(proposta("Comparação dos dados.")["auditoria_21"]["final"])
    dados=dict(conclusao=texto,trechos=[dict(item=1,**p) for p in itens()] if trechos is None else trechos)
    return res.integrar(original,dados,fontes(),[dict(item=1,provas=itens())],PERGUNTA)

def demonstrar_127():
    resultados={}
    for nome,reprovar in [("Ressalva indicada",False),("Segundo FAIL",True)]:
        reg,seq=reorganizar(reprovar)
        resultados[nome]=dict(resultado=reg["fidelidade_37"]["status"],auditorias=len(seq),redacoes=0,
                           motivo="reorganização local e nova avaliação")
    for chave,nome in [("omissão","Conteúdo ausente"),("sem apoio","Sem prova"),("veto","Veto prévio")]:
        a,c=simular(chave)
        resultados[nome]=dict(resultado=a["fidelidade_37"]["status"],auditorias=sum(k=="auditor" for k,_ in c),
            redacoes=sum(k=="worker" for k,_ in c),motivo=a["fidelidade_37"]["trilha"][-1]["acao"])
    try:complementar(NOTA.replace("2023","2021"))
    except res.CorrecaoInvalida as e:
        resultados["Ano incompatível"]=dict(resultado="retida",auditorias=0,redacoes=0,motivo=res.diagnostico(e,"teste")["detalhe"])
    else:raise AssertionError("Foi aceito um período sem suporte.")
    return resultados

def cadastro():
    texto=("Acervo CSV CADPREV\nItu/SP\nExercício do DRAA: 2024. Categoria: Ente.\n"
           "Envio selecionado: 2024-04-08\nSegregação de massa civil: mantida.\n"
           "Plano Financeiro\n  Componente — Taxa de Administração: 1,25%\n"
           "Base CSV CADPREV — data de referência do acervo local: 10/10/2024.\nData da consulta: 11/10/2024.")
    obj=proposta(texto,["Não foi possível confirmar o regime no CADPREV: HTTP Error 500: Internal Server Error."])["auditoria_21"]["final"]
    obj["fontes"]=[ENVIO,CSV,SEG]
    m=ToolMessage(content=json.dumps(obj),name="consulta_csv_cadprev",tool_call_id="c",artifact=dict(
      exercicio=2024,categoria="Ente",ente=dict(municipio="Itu",uf="SP",cnpj="12345678901234"),
      quadro_csv=dict(envio="2024-04-08",planos={"Financeiro":{"Taxa de Administração":["1.25"]}})))
    return [HumanMessage(content="No DRAA de 2024 de Itu/SP, qual a taxa de administração do plano Financeiro?"),
            AIMessage(content="",tool_calls=[dict(name=m.name,args={},id="c")]),m]

class Criterios(TestCase):
    def test_matriz(self):
        d=demonstrar_127()
        self.assertEqual([a["resultado"] for a in d.values()],["PASS","FAIL","PASS","FAIL","retida","retida"])
        self.assertEqual([a["redacoes"] for a in d.values()],[0,0,1,0,0,0])
    def test_reapresentacao(self):
        a,p=reorganizar()
        self.assertEqual(len(p),2)
        self.assertIn(NOTA,p[1]["resposta"])
        self.assertNotIn(NOTA,p[1]["limitacoes"])
        self.assertEqual(p[1]["limitacoes"],p[0]["limitacoes"][:2])
        self.assertEqual(a["final"],p[1])
        self.assertEqual(a["fidelidade_37"]["trilha"][3]["indice"],3)
    def test_reter(self):
        for k,n in [("sem_prova",1),("trocar",1),("novo_fail",2)]:
            a,p=reorganizar(**{k:True})
            self.assertEqual(len(p),n)
            self.assertEqual(a["status"],"retida")
            self.assertNotIn(NOTA,str(a["final"]))
    def test_ano(self):
        self.assertEqual(cr.periodo_anterior(PERGUNTA,fontes()),(2024,2023))
        self.assertIn("2023",complementar(NOTA).resposta)
        for t in (NOTA.replace("2023","2022"),"A base usada foi a de 2023.",NOTA+" Total de 9%."):
            with self.assertRaises(res.CorrecaoInvalida) as cm:complementar(t)
            self.assertEqual(cm.exception.detalhe,"numero_sem_suporte")
    def test_restricoes_temporais(self):
        for k,v in [("ente","Itu/MG"),("texto","Outro critério."),("recorte_parcial",True),("so_pista",True)]:
            fts=fontes()
            fts["E2"][k]=v
            self.assertIsNone(cr.periodo_anterior(PERGUNTA,fts))
        for q in (PERGUNTA.replace("2024","2020"),PERGUNTA+" DRAA 2023.",PERGUNTA.replace("Itu","Rio Claro")):
            self.assertIsNone(cr.periodo_anterior(q,fontes()))
    def test_motivos(self):
        for ts,codigo in [([],"itens_divergentes"),([dict(item=1,fonte="E9",trecho=ART)],"fonte_nao_autorizada"),
                           ([dict(item=1,fonte="E2",trecho="Texto divergente.")],"citacao_nao_literal")]:
            with self.assertRaises(res.CorrecaoInvalida) as cm:complementar("Análise.",ts)
            d=res.diagnostico(cm.exception,"nova_sintese")
            self.assertEqual(d["detalhe"],codigo)
            self.assertNotIn("Texto divergente",str(d))
    def test_fontes(self):
        obj=json.loads(cadastro()[-1].text)
        pares=dict(cr.separar_csv(obj["fontes"],obj["resposta"]))
        for marca,arquivo in [("1,25%",CSV),("mantida",SEG),("Envio selecionado",ENVIO)]:
            self.assertEqual([k for k,t in pares.items() if marca in t],[arquivo])
    def test_servicos(self):
        m=cadastro()[-1]
        self.assertEqual(diagnosticar([m])[0]["diagnostico"],"csv_recuperado")
        for k in ("erro","sem_evidencia","retida_28","so_pista"):
            self.assertIsNone(cr.situacao_csv(m.model_copy(update=dict(artifact={k:True}))))
    def test_pedido(self):
        seq=cadastro()
        obj=RespostaPrevidenciaria.model_validate_json(extrato_cadastral(seq).text)
        self.assertTrue(cr.cobertura_draa(seq,obj,dict(pendencias=["Conferir as limitações registradas nas fontes."])))
        self.assertFalse(cr.cobertura_draa(seq,obj,dict(erros=["divergencia"])))
        self.assertFalse(cr.cobertura_draa(seq,obj,dict(pendencias=["Falta comprovar um segundo envio."])))
        self.assertFalse(cr.cobertura_draa(seq,obj.model_copy(update=dict(limitacoes=["Valor não confirmado."])),{}))
        seq[0]=HumanMessage(content=seq[0].text+" E o regime atual?")
        self.assertFalse(cr.cobertura_draa(seq,obj,{}))
    def test_limites_distintos(self):
        textos=["Falta prova de vigência.","Não há prova de vigência.","Falta prova de vigência em 2022.","Falta prova de vigência em 2023."]
        self.assertEqual(cr.agrupar_ressalvas(textos),[textos[0],*textos[2:]])
    def test_ressalvas_do_mesmo_dispositivo(self):
        limites=["Falta prova de vigência do art. 2 em 2024.","Não há prova de que o art. 2 estava vigente em 2024.",
            "Falta prova de vigência do art. 3 em 2024.","Falta prova de vigência do art. 2 em 2021.",
            "Falta prova de cobrança proporcional no plano Financeiro."]
        nova=cr.consolidar_comparacao(limites,(2024,2023),ART)
        self.assertEqual(len(nova),4)
        self.assertEqual(nova[1:],limites[2:])
