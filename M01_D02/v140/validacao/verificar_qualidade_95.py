"""Testes locais da classificação, contingência e separação entre resposta e diagnóstico."""
import unittest
from unittest.mock import Mock, patch
from datetime import date
from langchain_core.messages import HumanMessage, ToolMessage
from v140 import bases_cadastrais as bases, continuidade_cadprev as cad, qualidade as q
from v140.saida_estruturada import RespostaPrevidenciaria as R

I=dict(municipio="Ibaté",uf="SP",cnpj="45355575000165")
P=dict(municipio="Piracicaba",uf="SP",cnpj="46341038000129")
D=dict(municipio="Distrito Federal",uf="DF",cnpj="00394601000126")
DIA=date(2026,12,18)
AVISO="Há itens sem confirmação nas leituras do turno."

def leitura(tipo,local):
    dados,meta=bases.recuperar(tipo,local,DIA)
    r=R(assunto="Histórico do regime previdenciário" if tipo!="crp" else "Certificado de Regularidade Previdenciária",**dados)
    m=ToolMessage(content=r.model_dump_json(),artifact={**meta,"ente":local},
                  name="consulta_api_cadprev",tool_call_id=local["uf"])
    return r,m

def avaliar(p,r,ms,pendencias=(AVISO,)):
    return q.cobertura(HumanMessage(content=p),r,ms,dict(erros=[],pendencias=list(pendencias)))

class Cobertura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r,cls.m=leitura("regime",I)
        cls.h,cls.hm=leitura("historico",I)

    def test_normalizacao_restrita(self):
        f=dict(assunto="Regime previdenciário",valor="RPPS no cadastro de 04/12/2026",referencia="2026-12-04")
        self.assertEqual(q.valor_regime(f),"rpps")
        for outras in (dict(referencia="2026-10-04"),dict(assunto="Taxa de administração"),
                       dict(valor="14% no cadastro de 04/12/2026"),dict(valor="RPPS a confirmar")):
            fato={**f,**outras}
            self.assertEqual(q.valor_regime(fato),fato["valor"])

    def test_csv_integro(self):
        self.assertEqual(avaliar("Qual o regime de Ibaté?",self.r,[self.m]),dict(bases=["2026-12-04"],completa=True))
        self.assertTrue(avaliar("Me traga o histórico do regime previdenciário.",self.h,[self.hm])["completa"])

    def test_limites_do_pedido(self):
        for pedido in ("Qual regime de Ibaté hoje?", "Qual regime de Piracicaba?", "Qual regime de Ibaté/GO?",
                       "Qual regime de Ibaté e do DF?", "Qual regime de Ibaté e a lei de criação?",
                       "Qual o histórico de Ibaté?", "Qual regime de Ibaté agora?", "E a validade?"):
            with self.subTest(pedido=pedido):
                self.assertFalse(avaliar(pedido,self.r,[self.m])["completa"])

    def test_dois_entes(self):
        p="Agora me traga o histórico do DF e de Ibaté/SP."
        d,m=leitura("historico",D)
        self.assertFalse(avaliar(p,d,[m])["completa"])
        par=d.model_copy(update={"resposta":d.resposta+"\n\n"+self.h.resposta,"fontes":d.fontes+self.h.fontes,
                                 "limitacoes":d.limitacoes+self.h.limitacoes})
        self.assertTrue(avaliar(p,par,[m,self.hm])["completa"])
        self.assertIsNone(avaliar(p,d,[m,self.hm]))

    def test_fonte_e_conteudo(self):
        for mudanca in (dict(fontes=[]),dict(resposta="RPPS")):
            self.assertIsNone(avaliar("Qual regime de Ibaté?",self.r.model_copy(update=mudanca),[self.m]))
        falso=self.m.model_copy(update=dict(artifact={**self.m.artifact,"base_csv_95":"2026-12-18"}))
        self.assertIsNone(avaliar("Qual regime de Ibaté?",self.r,[falso]))

    def test_crp_atual(self):
        r,m=leitura("crp",P)
        self.assertFalse(avaliar("Qual a situação do CRP atualmente?",r,[m])["completa"])

    def test_aviso_misto_preservado(self):
        l="API CADPREV: HTTP Error 500: Internal Server Error. Há outra ressalva."
        r=self.r.model_copy(update=dict(limitacoes=[l]))
        info=avaliar("Qual regime de Ibaté?",r,[self.m])
        self.assertFalse(info["completa"])
        self.assertIn(l,q.mensagem(r,info,[]).limitacoes)
        self.assertFalse(avaliar("Qual regime de Ibaté?",self.r,[self.m],["Outra ressalva"])["completa"])

    def test_diagnostico_separado(self):
        for erro in ("API CADPREV · PrazoWeb77.","API CADPREV: HTTP Error 500: Internal Server Error",
                     "API CADPREV · HTTP 500, HTTP 500."):
            r=self.r.model_copy(update=dict(limitacoes=self.r.limitacoes+[erro]))
            m=self.m.model_copy(update=dict(content=r.model_dump_json()))
            diag=q.diagnosticos([m])
            self.assertTrue(diag[0]["ocorrencias"])
            info=avaliar("Qual regime de Ibaté?",r,[m])
            self.assertTrue(info["completa"])
            saida=q.mensagem(r,info,diag)
            self.assertNotIn(erro,saida.limitacoes)
            self.assertIn("04/12/2026",saida.limitacoes[0])

class Continuidade(unittest.TestCase):
    def setUp(self):
        self.t=100
        self.c=cad.Disponibilidade(lambda:self.t)
        self.c.registrar("regime",True)

    def test_janela(self):
        self.t+=121
        self.c.registrar("historico",True)
        self.assertFalse(self.c.em_pausa("regime"))
        self.c.registrar("regime",False)
        self.c.registrar("regime",True)
        self.assertFalse(self.c.em_pausa("historico"))

    def test_escopo_e_expiracao(self):
        self.c.registrar("historico",True)
        self.assertTrue(self.c.em_pausa("regime"))
        self.assertFalse(self.c.em_pausa("crp"))
        self.assertFalse(cad.Disponibilidade().em_pausa("regime"))
        self.t+=90
        self.assertFalse(self.c.em_pausa("regime"))
        for erro in ("HTTP 403","HTTP 404","CNPJ diferente","Valor divergente"):
            self.assertFalse(cad.falha_temporaria(erro))

    def test_pausa_exige_reserva_propria(self):
        self.c.registrar("regime",True)
        remoto=Mock(side_effect=TimeoutError)
        limitar=Mock()
        with patch.object(cad,"contingencia",side_effect=lambda tipo,local:bases.recuperar(tipo,local,DIA)):
            for local in (I,P):
                texto,meta=cad.leitura_longa("regime",dict(ente=local),R,remoto,limitar,self.c)
                self.assertIn(local["municipio"],R.model_validate_json(texto).resposta)
                self.assertEqual(meta["ente"],local)
            remoto.assert_not_called()
            limitar.assert_not_called()
            cad.leitura_longa("regime",dict(ente=I),R,remoto,limitar,self.c,renovar=True)
            remoto.assert_called_once()
            with self.assertRaises(TimeoutError):
                cad.leitura_longa("regime",dict(ente=I),R,remoto,limitar,self.c,apenas_api=True)

    def test_sem_reserva(self):
        self.c.registrar("regime",True)
        remoto=Mock(side_effect=TimeoutError)
        with patch.object(bases,"recuperar",side_effect=ValueError("CSV inválido")),self.assertRaises(TimeoutError):
            cad.leitura_longa("regime",dict(ente=I),R,remoto,Mock(),self.c)
        remoto.assert_called_once()

if __name__=="__main__":
    unittest.main()
