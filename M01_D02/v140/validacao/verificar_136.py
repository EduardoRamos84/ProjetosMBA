"""Casos locais sintéticos, sem modelo, rede ou declaração de vigência."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from .. import conciliacao_131 as cc, criterios_136 as ev, evidencias_134 as ev134
from .. import supervisao as sv


class CampoRegime(unittest.TestCase):
    def setUp(self):
        self.rotulo="Regime previdenciário: não verificado."
        self.fonte="O regime de Exemplo/ES é RPPS.\nRPPS desde 03/07/1995, sem data final cadastrada."
        self.valor="Exemplo/ES está vinculado a RPPS desde 03/07/1995; não há data final cadastrada."

    def test_data_sem_negacao_do_regime(self):
        self.assertEqual(cc.confirmar_regime(self.rotulo,self.valor,self.fonte),"Regime previdenciário")

    def test_negacao_real(self):
        for valor in [self.valor.replace("está","não está"),self.valor.replace("está","talvez esteja"),
                      self.valor.replace("está","possivelmente está"),self.valor.replace("RPPS","RPPS ou RGPS")]:
            self.assertEqual(cc.confirmar_regime(self.rotulo,valor,self.fonte),self.rotulo)

    def test_exige_a_mesma_data(self):
        self.assertEqual(cc.confirmar_regime(self.rotulo,self.valor,self.fonte.replace("1995","1996")),self.rotulo)

    def test_sem_ressalva_no_cadastro(self):
        self.assertEqual(cc.confirmar_regime(self.rotulo,self.valor,self.fonte.split(",")[0]),self.rotulo)

    def test_contradicao_ainda_bloqueia(self):
        self.assertTrue(cc.contradicao(dict(resposta=self.rotulo+" · "+self.valor)))


class Provas(unittest.TestCase):
    def test_periodo_distinto(self):
        s="o art. 32 qualifica a base pelo exercicio financeiro anterior, o draa identifica exercicio 2024, mas nao comprova o periodo efetivamente usado no calculo."
        self.assertTrue(ev134.alcance_distinto(s))

    def test_artigo_ausente(self):
        for l in ["nao foi localizado o art. 33", "falta prova da vigencia e o texto esta incompleto",
                  "o trecho nao corresponde ao dispositivo", "falta o texto do art. 33"]:
            self.assertFalse(ev134.alcance_distinto(l))

    def test_regra_nao_apaga_pendencia_real(self):
        obj=SimpleNamespace(resposta="Foi citado o art. 21.",limitacoes=["Falta confirmar o texto do art. 21."])
        self.assertTrue(sv.lacunas_pedido_95("Verificar o art. 21",obj))

    def test_sem_prova_nao_troca_codigo(self):
        obj=sv.Resposta(regime="RPPS",assunto="Custeio e contribuições",resposta="Avaliação.",
                       fontes=[],limitacoes=["Falta confirmação da vigência jurídica aplicável ao exercício 2024; F3.1 informa que ela não foi verificada."])
        self.assertIs(ev.documentar({"fontes":{}},obj,lambda *_:{}),obj)

    def test_sem_permissao(self):
        self.assertIsNone(ev.fonte_completa({"messages":[],"guarda_28":{"bloqueio":True}}))

    def test_outro_ente_na_remissao(self):
        web=cc.pedido(cc.WEB,dict(ente="Exemplo/ES",artigo="",url=""),"pesquisa")
        with patch.object(ev,"contexto",return_value=({"municipio":"Outro","uf":"ES"},"2024",[],[])):
            self.assertIs(ev.remissao({},web),web)

    def test_artigo_do_cadastro_prevalece(self):
        web=cc.pedido(cc.WEB,dict(ente="Exemplo/ES",artigo="22",url=""),"pesquisa")
        self.assertIs(ev.remissao({},web),web)

    def test_remissao_de_outro_diploma(self):
        cab="PDF [Exemplo/ES] Lei 112/2010, art. 32, p. 2"
        web=cc.pedido(cc.WEB,dict(ente="Exemplo/ES",artigo="",url=""),"pesquisa")
        doc=cc.ToolMessage(name=cc.LEI,tool_call_id="f",artifact=[cab],content=cab+"\nArt. 32. Aplica-se o art. 12 da Lei 121/2014.")
        with patch.object(ev,"contexto",return_value=({"municipio":"Exemplo","uf":"ES"},"2024",[doc],[])):
            self.assertIs(ev.remissao({},web),web)

    def test_remissao_no_mesmo_diploma(self):
        cab="PDF [Exemplo/ES] Lei 112/2010, art. 32, p. 2"
        web=cc.pedido(cc.WEB,dict(ente="Exemplo/ES",artigo="",url=""),"pesquisa")
        doc=cc.ToolMessage(name=cc.LEI,tool_call_id="f",artifact=[cab],content=cab+"\nArt. 32. Aplica-se o art. 12 desta Lei.")
        with patch.object(ev,"contexto",return_value=({"municipio":"Exemplo","uf":"ES"},"2024",[doc],[])):
            c=ev.remissao({},web).tool_calls[0]
            self.assertEqual(c["args"]["expressao"],"Art. 12")
            self.assertEqual(c["args"]["norma"],"Lei 112/2010")
            self.assertEqual(c["name"],cc.LEI)



class Rastreabilidade(unittest.TestCase):
    def setUp(self):
        self.origem="PDF [Exemplo/ES] Lei 112/2010, art. 32, p. 2"
        self.trecho="Art. 32. A cobrança depende do período de apuração."
        self.doc=dict(ente="Exemplo/ES",leitura="turno-a",papel="normas",documento=True,
                      origem=self.origem,texto=self.trecho)
        self.caso=dict(ente="Exemplo/ES",fontes={"F23":self.doc},
                       escopo_36=dict(autorizados=["Exemplo/ES"],leituras=["turno-a"]))
        self.obj=sv.Resposta(regime="RPPS",assunto="Custeio e contribuições",resposta="Apuração pendente.",
                             fontes=[],limitacoes=["F23.2 trata do período de apuração."])
    def converter(self):
        return ev.documentar(self.caso,self.obj,lambda k,t:{k+".2":self.trecho})

    def test_citacao_com_origem(self):
        obj=self.converter()
        self.assertEqual(obj.fontes,[self.origem])
        self.assertIn(self.origem,obj.limitacoes[0])
        self.assertIn("F23.2",self.obj.limitacoes[0])

    def test_cabecalho_incompativel(self):
        self.doc["origem"]=self.origem.replace("Exemplo/ES","Outro/ES")
        self.assertIs(self.converter(),self.obj)

    def test_sem_leitura_valida(self):
        self.doc["leitura"]="turno-b"
        self.assertIs(self.converter(),self.obj)

    def test_prova_parcial_ou_retida(self):
        for atributo in ("retida_28","sem_evidencia","so_pista","recorte_parcial","corte_do_documento_95"):
            with patch.dict(self.doc,{atributo:True}):
                self.assertIs(self.converter(),self.obj)

    def test_passagem_fora_da_fonte(self):
        self.doc["texto"]="Outro texto."
        self.assertIs(self.converter(),self.obj)

    def test_duas_citacoes_uma_invalida(self):
        self.obj.limitacoes[0]+=" F29.1 trata do total."
        self.assertIs(self.converter(),self.obj)

    def test_sem_chave_interna_na_entrega(self):
        obj=cc.AIMessage(content=self.obj.model_dump_json())
        resultado=sv.avaliar(obj,[cc.HumanMessage(content="Cite a fonte da apuração.")])
        self.assertIn("citacao_sem_apoio",resultado["erros"])

    def test_outras_formas_de_pedir_prova(self):
        for s in ("o cadastro nao demonstra o periodo de apuracao do tributo.",
                  "o art. 8 define o limite, falta comprovar o periodo utilizado na apuracao."):
            self.assertTrue(ev134.alcance_distinto(s))
        self.assertFalse(ev134.alcance_distinto("nao comprova o periodo de apuracao e falta o texto do art. 8."))

    def test_data_de_encerramento_e_negacoes(self):
        titulo="Regime: não verificado."
        fonte="O regime de Exemplo/ES é RGPS. Sem data final cadastrada."
        self.assertEqual(cc.confirmar_regime(titulo,"Exemplo/ES adota RGPS. Não consta data de encerramento.",fonte),"Regime")
        for frase in ("Exemplo/ES nunca adotou RGPS.", "Exemplo/ES não adota RGPS, sem data final cadastrada.",
                      "Exemplo/ES adota RPPS. Não consta data de encerramento."):
            self.assertEqual(cc.confirmar_regime(titulo,frase,fonte),titulo)

if __name__=="__main__":unittest.main()
