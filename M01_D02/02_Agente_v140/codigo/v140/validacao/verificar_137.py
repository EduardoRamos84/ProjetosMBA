"""Verificações locais de escopo. Nenhuma consulta ao provedor."""
from copy import deepcopy
from unittest import TestCase
from .verificar_conciliacao_131 import mensagens
from .. import conciliacao_131 as cc, evidencias_134 as ev, supervisao as sv
from ..sintese_126 import extrato_cadastral
from ..criterios_127 import cobertura_draa

def dupla():
    ms=mensagens()
    api=ms[-1]
    quadro=dict(envio="2025-04-05T11:24:50",planos={p:{cc.TAXA:[v]} for p,v in zip(cc.PLANOS,["0.80","0.85"])})
    args=dict(ente="",uf="",categoria="Ente",exercicio=2025,data_referencia="")
    api.artifact.update(quadro_api=quadro,proxima_csv=args,fonte_draa="comparar")
    obj=sv.ler_resposta(api.text)
    csv=obj.resposta.replace(" · CNPJ 12345678901234","").replace("Exercício consultado","Exercício do DRAA")
    origens=[*obj.fontes,"CSV CADPREV — 23-Plano de Custeio Lei.csv — referência 30/06/2025"]
    obj=obj.model_copy(update=dict(resposta="API CADPREV\n"+obj.resposta+"\n\nAcervo CSV CADPREV\n"+csv,fontes=origens))
    meta=dict(ente=deepcopy(api.artifact["ente"]),exercicio=2025,categoria="Ente",fontes=origens,
              quadro_csv=deepcopy(quadro),chamada_api_combinada=api.tool_call_id)
    return ms+[cc.AIMessage(content="",tool_calls=[dict(name=cc.CSV,id="b",args=args)]),
               cc.ToolMessage(content=obj.model_dump_json(),name=cc.CSV,tool_call_id="b",artifact=meta)]

class Combinacao(TestCase):
    def test_taxas_diferentes_entre_planos(self):
        msg=extrato_cadastral(dupla())
        self.assertEqual(msg.response_metadata["extrato_131"],["a","b"])
        self.assertIn("Plano Financeiro · 0,80%", msg.text)
        self.assertIn("Plano Previdenciário · 0,85%", msg.text)
        self.assertEqual(len(sv.ler_resposta(msg.text).fontes),2)

    def test_identidade_e_leitura(self):
        for chave,valor in [("chamada_api_combinada","x"),("chamada_api_combinada",""),("categoria","Todas"),
                           ("exercicio",2024),("fontes",[]),("recorte_parcial",True),("retida_28",True),
                           ("quadro_csv",None),("sem_evidencia",True)]:
            with self.subTest(chave=chave):
                ms=dupla()
                ms[-1].artifact[chave]=valor
                self.assertIsNone(extrato_cadastral(ms))

    def test_cnpj_distinto(self):
        ms=dupla()
        ms[-1].artifact["ente"]["cnpj"]="9"*14
        self.assertIsNone(extrato_cadastral(ms))

    def test_trecho_repetido_incompativel(self):
        ms=dupla()
        ms[-1].content=ms[-1].text.replace("0,80%","0,30%",1)
        self.assertIsNone(extrato_cadastral(ms))

    def test_csv_divergente_mesmo_com_quadro(self):
        ms=dupla()
        a,sep,b=ms[-1].text.partition("Acervo CSV CADPREV")
        ms[-1].content=a+sep+b.replace("0,80%","0,30%")
        ms[-1].artifact["quadro_csv"]["planos"]["Financeiro"][cc.TAXA]=["0.30"]
        self.assertIsNone(extrato_cadastral(ms))

    def test_quadro_csv_divergente(self):
        ms=dupla()
        ms[-1].artifact["quadro_csv"]["planos"]["Financeiro"][cc.TAXA]=["0.30"]
        self.assertIsNone(extrato_cadastral(ms))

    def test_data_invalida(self):
        ms=dupla()
        ms[-1].artifact["quadro_csv"]["envio"]="2025-04-06T11:24:50"
        self.assertIsNone(extrato_cadastral(ms))

    def test_tres_secoes(self):
        ms=dupla()
        ms[-1].content=ms[-1].text.replace("Acervo CSV CADPREV","Acervo CSV CADPREV Acervo CSV CADPREV")
        self.assertIsNone(extrato_cadastral(ms))

    def test_limites_da_cobertura(self):
        ms=dupla()
        obj=sv.ler_resposta(extrato_cadastral(ms).text)
        self.assertTrue(cobertura_draa(ms,obj,{}))
        for controle in [dict(erros=["valor_patronal"]),dict(pendencias=["Falta uma prova."]),dict(contas=[dict(resultado="diverge")])]:
            self.assertFalse(cobertura_draa(ms,obj,controle))
        self.assertFalse(cobertura_draa(ms,obj.model_copy(update={"resposta":"Alterada"}),{}))

    def test_pedido_normativo_nao_e_extrato(self):
        ms=dupla()
        ms[0].content+=" Verifique a vigência."
        self.assertIsNone(extrato_cadastral(ms))

def escopo():
    return [dict(action=a,resource=r,filter_topic="contribuição patronal",filter_entity="Exemplo",filter_period="2025")
        for a,r in (("pesquisar","legislacao"),("comparar","legislacao"),("consultar","declaracao_previdenciaria"),("comparar","declaracao_previdenciaria"))]

class Pesquisa(TestCase):
    def test_acoes_complementares(self):
        itens=escopo()
        self.assertTrue(ev.mesmo_objeto(itens[:2],itens))

    def test_outra_acao(self):
        itens=escopo()
        itens[1]["action"]="pesquisar"
        self.assertFalse(ev.mesmo_objeto(itens[:2],itens))

    def test_restricoes(self):
        for k,v in [("filter_period","2024"),("filter_entity","Outro"),("filter_group","ativo"),
                    ("filter_regime","RGPS"),("filter_sources","PDF"),("filter_law","Lei 100"),
                    ("filter_article","1"),("filter_plan","Financeiro"),("filter_topic","suplementar"),
                    ("is_follow_up",True),("filter_topic","patronal dos aposentados")]:
            itens=escopo()
            itens[1][k]=v
            self.assertFalse(ev.mesmo_objeto(itens[:2],itens),k)

    def test_duas_ufs(self):
        itens=escopo()
        itens[0]["filter_uf"]="ES"
        itens[1]["filter_uf"]="GO"
        self.assertFalse(ev.mesmo_objeto(itens[:2],itens))

    def test_pedido_incompleto(self):
        itens=escopo()[:-1]
        self.assertFalse(ev.mesmo_objeto(itens[:2],itens))

class Ressalvas(TestCase):
    def test_escopo_calculo(self):
        for texto in ("o art. 22 define a base. falta prova de calculo sobre essa base normativa e desse periodo.",
                      "art. 3. falta prova do calculo no exercicio anterior.",
                      "artigo 5. sem prova do calculo sobre a base legal."):
            self.assertTrue(ev.alcance_distinto(texto),texto)

    def test_escopo_misto(self):
        for texto in ("falta prova de calculo sobre a base e do texto do art. 6.",
                      "a citacao nao confere. falta prova do calculo no exercicio anterior.",
                      "o art. 42 esta incompleto. falta prova de calculo sobre a base.",
                      "falta prova de calculo sobre a base e do art. 42."):
            self.assertFalse(ev.alcance_distinto(texto),texto)

    def test_contradicao_persiste(self):
        self.assertTrue(cc.contradicao(dict(resposta="Plano Financeiro: não consigo confirmar o dado cadastral. · 0,80%.")))

from ..retomada_137 import recuperar_plano,selecionar

class Retomada(TestCase):
    def setUp(self):
        self.ms=[cc.HumanMessage(content="pergunta")]
        for i,(nome,meta) in enumerate([("fonte1",{"pesquisa_geral_62":{"fontes":["fonte1"]}}),
                                     ("fonte2",{"complemento_35":"complementar"})]):
            self.ms.extend([cc.AIMessage(content="",tool_calls=[dict(name=nome,id=str(i),args={})],response_metadata=meta),
                       cc.ToolMessage(name=nome,content="leitura",tool_call_id=str(i))])

    def test_plano_do_proprio_turno(self):
        a=recuperar_plano(self.ms)
        self.assertEqual(a,{"fontes":["fonte1"]})
        a["fontes"].clear()
        self.assertEqual(recuperar_plano(self.ms)["fontes"],["fonte1"])

    def test_troca_de_pergunta(self):
        self.ms.insert(3,cc.HumanMessage(content="outra"))
        self.assertIsNone(recuperar_plano(self.ms))

    def test_sem_vinculo(self):
        for indice in (2,4):
            ms=deepcopy(self.ms)
            ms[indice].tool_call_id="outro"
            self.assertIsNone(recuperar_plano(ms))
        self.ms[3].response_metadata.clear()
        self.assertIsNone(recuperar_plano(self.ms))

    def test_historico_delegacoes(self):
        ns=dict(nome_trace_40="rodada2",VERSAO_TRACE_40="v136",NOME_CONVERSA_40="rodada3")
        self.assertEqual(selecionar("",ns),("v136","rodada2"))
        self.assertEqual(selecionar("manual",ns),("v140","manual"))
        self.assertEqual(selecionar("",dict(nome_prazos_AUX_40="segunda"),True),("v140","segunda"))
        self.assertEqual(selecionar("",{}),("v140","perguntas_v140_40_1"))
        with self.assertRaises(ValueError):selecionar("",dict(ns,VERSAO_TRACE_40="../outra"))

    def test_csv_nao_solicitado(self):
        ms=dupla()
        ms[2].artifact["proxima_csv"]=dict(ms[2].artifact["proxima_csv"],ente="Outro")
        self.assertIsNone(extrato_cadastral(ms))
