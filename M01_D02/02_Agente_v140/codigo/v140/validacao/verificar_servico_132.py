"""P110 · serviço local real, respostas simuladas, isoladas do pacote de atendimento."""
from unittest import TestCase
from unittest.mock import patch
from . import verificar_blocos_113 as b, verificar_servico_112 as a, verificar_paridade_120 as par

NOVO=a.MODELO_FIXO.replace('return Plano35(intents=[i],pendencia="nenhuma")','return dict(intents=[i],pendencia="nenhuma",risco_entrega="regulatorio",exigencias=[q],proposicao=None)')
NOVO+='''
from v140 import fidelidade_37 as f40
class Simulado:
    def invoke(self,mensagens,config):
        dados=json.loads(mensagens[-1].text)
        p=dados["provas"]["E1"]["texto"].strip()[:75]
        if reprovar:
            return dict(audit_status="FAIL",violated_constraint="Condição omitida",reason="Faltou conferir o requisito.",
                ressalva_central=None,conferencias=[dict(item=1,situacao="omitida",provas=[],motivo="Omissão.")])
        return dict(audit_status="PASS",violated_constraint=None, reason="Condição conferida no registro.",
            ressalva_central=None,conferencias=[dict(item=1,situacao="atendida",provas=[dict(fonte="E1",trecho=p)],motivo="Leitura conferida.")])
f40.fabricar_auditor=lambda modelo:Simulado()
reprovar=False
'''

class Servico40(TestCase):
    def contexto(self):
        t=par.Paridade()
        self.addCleanup(t.doCleanups)
        return t.preparar()

    def test_auxiliar_servico(self):
        t=par.Paridade()
        self.addCleanup(t.doCleanups)
        with patch.object(par,"MODELO_FIXO",NOVO):t._rodar_servico(40)

    def test_auxiliar_isolado(self):
        s,pasta,ns,cel=self.contexto()
        for k in [k for k in cel if k.startswith("lab40-") and k.endswith("-codigo")]:
            with self.subTest(celula=k):
                local={"__name__":"__main__"}
                exec(cel["aux-inicio"],local)
                local["montagem_95"].base["pasta_conversas"]=s.b.raiz/"conversas"/"v140"
                try:exec(compile(cel[k],k,"exec"),local)
                finally:local["montagem_95"].encerrar(local)
        self.assertFalse(ns["montagem_95"].ativos)

    def rodar(self,status):
        s,pasta,ns,cel=self.contexto()
        s.b.m.base["pasta_conversas"]=s.b.raiz/"conversas"/"v140"
        s.ns["pasta_conversas"]=s.b.m.base["pasta_conversas"]
        extra=NOVO.replace("reprovar=False","reprovar="+str(status=="FAIL"))
        if status=="dispensada":extra=extra.replace('risco_entrega="regulatorio"','risco_entrega="rotina"')
        s.stack.enter_context(patch.object(b.suporte,'SOMENTE_TESTE',b.suporte.SOMENTE_TESTE+extra))
        k="b40j-codigo"
        s.c[k]=s.c[k].replace("AUTORIZAR_CONSULTAS_40 = False","AUTORIZAR_CONSULTAS_40 = True").replace('ENTRADA_40 = "Painel"','ENTRADA_40 = "Teclado"')
        if status=="FAIL":s.c[k]=s.c[k].replace('MODELO_AUDITOR_40 = "gpt-6.1-terra"','MODELO_AUDITOR_40 = "gpt-6.2-sol"')
        with patch("builtins.input",side_effect=[b.suporte.OUTRA,'sair']):s.b.rodar(k)
        self.addCleanup(s.ns['servidor_40'].fechar)
        for passo in ('b40k-codigo','b40k-fidelidade-codigo'):s.b.rodar(passo)
        exec(cel["lab40-fidelidade-codigo"],ns)
        h=s.ns['historico_fidelidade_40']
        self.assertTrue(h,s.b.saida.getvalue()[-1300:])
        self.assertEqual(h,ns['historico_fidelidade_AUX_40'])
        self.assertIn('fidelidade_37',h[-1],s.b.saida.getvalue()[-1200:])
        self.assertTrue(h[-1]["resiliencia_38"]["chamadas"]>0)
        s.b.rodar("b40k-prazos-codigo")
        exec(cel["lab40-prazos-codigo"],ns)
        self.assertEqual(s.ns["medidas_40"],ns["medidas_AUX_40"])
        audit=h[-1]['fidelidade_37']
        self.assertEqual(audit['status'],status,str(audit)+s.b.saida.getvalue()[-1100:])
        self.assertEqual(audit["modelo"],"gpt-6.2-sol" if status=="FAIL" else "gpt-6.1-terra")
        self.assertEqual(audit["instante"]["data"],audit["instante"]["local"][:10])
        if status=="dispensada":
            self.assertEqual(audit["chamadas"],0)
            return
        self.assertEqual(audit["chamadas"],1)
        self.assertEqual(audit["trilha"][1]["parecer"]["origem"],"ComplianceAuditAgent")
        self.assertEqual(h[-1]["status"]=="retida",status=="FAIL")

    def test_principal_isolado(self):
        s,pasta,ns,cel=self.contexto()
        for k in [k for k in s.c if k.startswith("b40") and k.endswith("-codigo")]:
            with self.subTest(celula=k):
                from .verificar_abertura_110 import Abertura
                c=Abertura()
                try:
                    c.setUp()
                    c.rodar(k)
                finally:c.doCleanups()

    def test_dispensa(self):self.rodar("dispensada")
    def test_pass(self):self.rodar("PASS")
    def test_fail(self):self.rodar("FAIL")
