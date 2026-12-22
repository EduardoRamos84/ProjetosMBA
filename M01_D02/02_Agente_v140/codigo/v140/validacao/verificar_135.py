"""Controles locais sem provedores, documentos externos ou identificadores reais."""
from types import SimpleNamespace
from unittest import TestCase
from contextlib import redirect_stdout
from io import StringIO
from .. import composicao_135 as c, resiliencia_37 as res, fidelidade_37 as fid
from .. import leitura_130 as leitura

class Evidencias135(TestCase):
    def test_ancora(self):
        q="Compare a norma e o cadastro. Só os percentuais comprovam a aplicação? Confira a base."
        plano=SimpleNamespace(proposicao="Os percentuais com a base comprovam.",exigencias=["Verificar o limite"],risco_entrega="regulatorio")
        g={"pedido":"t","entrada_sanitizada":q}
        fid.ancorar(g,plano)
        a=g["ancora_37"]
        self.assertEqual(a["original"],q)
        self.assertEqual(a["proposicao"],"Só os percentuais comprovam a aplicação.")
        self.assertEqual(a["selo"],fid.selo({k:v for k,v in a.items() if k!="selo"}))

    def test_qualificadores(self):
        for inicio in ("Só os","Apenas os","Somente os"):
            q=inicio+" números bastam para isso?"
            self.assertEqual(c.exclusiva(q,"Ampla"),q[:-1]+".")

    def test_sem_ampliacao(self):
        for q in ["Só os dados não comprovam o requisito?","Qual é o percentual?","Apenas os valores ou os anexos bastam?"]:
            self.assertEqual(c.exclusiva(q,"H"),"H")
        self.assertIsNone(c.exclusiva("Só os dados comprovam o fato?",None))

    def test_referencia_da_mesma_leitura(self):
        f=SimpleNamespace(assunto="patronal total",fonte="F1")
        x=dict(leitura="a",papel="cadastro",texto="origem conjunta",ente="Exemplo/XX")
        y={**x,"origem":"API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?param"}
        self.assertEqual(c.referencia(f,{"F1":x,"F2":y}),"F2")
        for k,v in [("leitura","b"),("texto","outra"),("ente","Outro/XX"),("retida_28",True)]:
            self.assertEqual(c.referencia(f,{"F1":x,"F2":{**y,k:v}}),"F1")
        self.assertEqual(c.referencia(f,{"F1":x,"F2":y,"F3":y}),"F1")

    def test_veto(self):
        with self.assertRaises(PermissionError) as captura:res.vetar("destino_da_conferencia")
        r=res.diagnostico(captura.exception,"nova_sintese")
        self.assertEqual(r,dict(causa="veto",falha="PermissionError",controle="destino_da_conferencia",etapa="nova_sintese"))

    def test_sem_texto_da_excecao(self):
        self.assertNotIn("privado",str(res.diagnostico(PermissionError("privado"),"nova_sintese")))

    def test_sem_atalho_em_contradicao(self):
        parecer=dict(origem="ComplianceAuditAgent",audit_status="FAIL",conferencias=[dict(situacao="contradita")])
        self.assertFalse(res.mutacao(parecer))

    def test_veto_no_painel(self):
        if not hasattr(leitura,"fidelidade"):self.fail("conferir função de apresentação")
        buff=StringIO()
        with redirect_stdout(buff):
            leitura.fidelidade("teste",[dict(turno=1,status="retida",fidelidade_37=dict(status="FAIL",trilha=[
                dict(agente="Supervisor",acao="correção retida",controle="destino_da_conferencia",itens=[3])]))])
        self.assertIn("destino_da_conferencia",buff.getvalue())
        self.assertIn("Requisitos da correção",buff.getvalue())
