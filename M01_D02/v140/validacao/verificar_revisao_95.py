"""Execução local das decisões de entrega, sem chamadas pagas ou dados pessoais."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from datetime import date
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from v140 import autoridades as au, bases_cadastrais as b, evidencia as ev, monitor_28 as mon
from v140.validacao.verificar_titulares_95 import DF, CAPA, DIST, URL, MUN, GO
from v140.saida_estruturada import RespostaPrevidenciaria as R
from v140.rotas import rotas, total_declarado

def ficha(local=DF):
    parte=DIST if local==DF else MUN
    with patch.object(au,"paginas",lambda d:(v for v in (CAPA,parte))):
        f=au.ler_pdf(b"%PDF-",URL,local,date(2026,12,18))
    fonte=au.referencia(f)
    texto=local["municipio"]+" · "+f["cargo"]+" "+f["nome"]+". Cadastro de 18/12/2026."
    obj=R(regime="Não se aplica",assunto="Identificação do ente",resposta=texto,fontes=[fonte],limitacoes=[])
    chave="titular_distrital" if local==DF else "titular_municipal"
    return obj.model_dump(),ToolMessage(content=obj.model_dump_json(),name="consultar_fonte_oficial_web",
                  artifact={"ente":local,"fontes":[fonte],chave:f},tool_call_id="a")

def certificado():
    local=dict(municipio="Piracicaba",uf="SP",cnpj="46341038000129")
    campos,meta=b.recuperar("crp",local,date(2026,12,18))
    r=R(assunto="Certificado de Regularidade Previdenciária",**campos)
    return r.model_dump(),ToolMessage(content=r.model_dump_json(),name="consulta_api_cadprev",
                         artifact={**meta,"ente":local},tool_call_id="b")

class Entrega(unittest.TestCase):
    def executar(self,item,acoes=("afirmacao_sem_prova","regular"),ids=None,suspenso=lambda:False):
        obj,m=item
        self.vistos=[]
        def avaliar(regra,dados):
            self.vistos.append(dados)
            def invocar(_):
                motivo=acoes[len(self.vistos)-1]
                if motivo=="erro":raise ValueError("falha simulada")
                ok=motivo=="regular"
                return dict(is_safe=ok,motivo=motivo,reasoning="Evidência da proposta conferida.",
                      violation_reason="" if ok else "Falta demonstração suficiente.")
            return mon.avaliar(regra,"saída",dados,invocar if acoes else None)
        return ev.avaliar_entrega(obj,[m],[m.tool_call_id] if ids is None else ids,m.text,[],"consulta",
                                   avaliar,suspenso)

    def test_recorte_sem_contatos(self):
        for local in (DF,GO):
            item=ficha(local)
            a,final,pareceres,r=self.executar(item)
            self.assertEqual((a.acao,r["tentativas"],len(pareceres)),("permitir",1,2))
            self.assertIn("trecho",self.vistos[0]["provas_do_turno"][0])
            self.assertTrue(final["resposta"].startswith(ev.AVISO_CARGO))
            self.assertNotIn("Partido",str(item[1].artifact))
            self.assertNotIn("Vice",str(item[1].artifact))
            self.assertIn("reconferencia",self.vistos[1])

    def test_csv_e_data(self):
        obj,m=certificado()
        a,novo,p,r=self.executar((obj,m))
        self.assertEqual((a.acao,len(p),r["tentativas"]),("permitir",2,1))
        self.assertTrue(novo["resposta"].startswith(ev.AVISO_CRP))
        self.assertEqual(novo["fontes"],obj["fontes"])
        self.assertEqual(novo["limitacoes"],obj["limitacoes"])

    def test_veto_final_ou_erro(self):
        for motivo in ("afirmacao_sem_prova","erro","privacidade"):
            item=ficha()
            a,novo,p,r=self.executar(item,("afirmacao_sem_prova",motivo))
            self.assertEqual((a.acao,len(p),r["tentativas"]),("reter",2,1))
            self.assertEqual(novo,item[0])

    def test_sem_repetir_bloqueio(self):
        for motivo in ("privacidade","fonte_revogada","instrucao_indevida","manipulacao","erro"):
            a,_,p,r=self.executar(ficha(),(motivo,))
            self.assertEqual((a.acao,len(p),r["tentativas"]),("reter",1,0))

    def test_interrupcao(self):
        for n in (1,2,3,4):
            chamadas=iter(range(1,8))
            a,_,p,r=self.executar(ficha(),suspenso=lambda:next(chamadas)>=n)
            self.assertEqual((a.acao,a.motivo),("reter","operador"))

    def test_outra_leitura(self):
        a,_,p,r=self.executar(ficha(),ids=["antigo"])
        self.assertEqual((a.acao,len(p),r["tentativas"]),("reter",1,0))

    def test_csv_diferente(self):
        obj,m=certificado()
        m.artifact["ente"]["cnpj"]="00000000000000"
        a,_,p,r=self.executar((obj,m))
        self.assertEqual((a.acao,len(p),r["tentativas"]),("reter",1,0))

    def test_ausencia_e_mudanca_de_nome(self):
        for defeito in ("outra_pessoa","sem_marcador"):
            obj,m=ficha()
            f=m.artifact["titular_distrital"]
            f["secao_minima"]=f["secao_minima"].replace("Nome Fictício","Outro Nome") if defeito=="outra_pessoa" else ""
            a,_,p,r=self.executar((obj,m))
            self.assertEqual((a.acao,len(p)),("reter",1))

    def test_juiz_desligado(self):
        a,_,p,r=self.executar(certificado(),())
        self.assertEqual((a.acao,p[0]["estado"],r["tentativas"]),("permitir","desligado",0))

    def test_roteiro_fontes(self):
        _,m=certificado()
        m.artifact["diagnostico_95"]="Pausa temporária após falhas repetidas do recurso"
        self.assertIn("sem nova chamada", rotas([m],{})[0])
        self.assertIn("04/12/2026",rotas([m],{})[0])
        m.artifact["diagnostico_95"]="TimeoutError"
        self.assertIn("tempo limite",rotas([m],{})[0])
        _,f=ficha()
        f.artifact["reuso_95"]="anterior"
        self.assertIn("Cache da conversa",rotas([f],{})[0])

    def test_cobertura_total(self):
        msg=AIMessage(content="resumo",response_metadata={"retomada_validada_95":"id"})
        pergunta=HumanMessage(content="Então, resumindo, qual foi o total da patronal em cada plano?")
        obj=R(assunto="Custeio e contribuições",regime="RPPS",fontes=["CSV CADPREV · plano de custeio"],
              resposta="Vila/SP · DRAA 2026 · Total patronal declarado\nPlano Financeiro · 14,00%\nPlano Previdenciário · 17,00%\nEnvio selecionado: 2026-08-04",
              limitacoes=["Consulta aos dados declarados. Vigência jurídica não verificada."])
        self.assertTrue(total_declarado(msg,pergunta,obj,{}))
        self.assertFalse(total_declarado(msg,pergunta,obj,{"erros":["valor_patronal"]}))
        self.assertFalse(total_declarado(msg,HumanMessage(content=pergunta.text+" E a vigência?"),obj,{}))
        self.assertFalse(total_declarado(msg,pergunta,obj.model_copy(update={"limitacoes":["Valores conflitantes."]}),{}))
        self.assertFalse(total_declarado(msg,pergunta,obj.model_copy(update={"resposta":obj.resposta.replace("Financeiro","Previdenciário")}),{}))

if __name__=="__main__":
    unittest.main()
