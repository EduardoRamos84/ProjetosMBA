"""Testes sem chamadas externas para o tratamento das provas do turno."""
from unittest import TestCase
from .verificar_conciliacao_131 import mensagens
from .. import provas_138 as p, supervisao as sv, conciliacao_131 as cc
from ..criterios_127 import cobertura_draa
from ..sintese_126 import extrato_cadastral


def cache():
    ms=mensagens()
    a=ms[-1].artifact
    consulta="Última consulta completa à API para este ente e exercício: 30/06/2025 09:30:00 -0300."
    a.update(origem_draa=p.CACHE,fonte_draa="automatica",data_sucesso_draa=consulta)
    ms[1].tool_calls[0]["args"]["fonte_draa"]="automatica"
    obj=sv.ler_resposta(ms[-1].text)
    ms[-1].content=obj.model_copy(update=dict(resposta=obj.resposta+"\n"+consulta+"\nFonte consultada: "+p.CACHE+".")).model_dump_json()
    return ms


class Cobertura(TestCase):
    def test_base_nao_nega_artigo(self):
        self.assertTrue(p.ressalva_do_calculo(
            "o extrato nao comprova a base efetivamente usada para a taxa. art. 73 fixa a base.",
            "«art. 73. texto recuperado.»",{"73"}))

    def test_sem_citacao_literal(self):
        for corpo in ["art. 73 é citado", "«art. 74. texto.»", "«art. 730. texto.»"]:
            self.assertFalse(p.ressalva_do_calculo("nao confirma a base usada. art. 73.",corpo,{"73"}))

    def test_duas_duvidas_conservam_veto(self):
        for item in ("texto ausente","nao foi localizado","transcricao incompleta","citacao errada","pagina incorreta",
                     "sem prova do artigo","teor duvidoso","inciso desconhecido","falta confirmar o dispositivo"):
            self.assertFalse(p.ressalva_do_calculo(
                "nao confirma o periodo efetivamente usado. art. 73. "+item,"«art. 73. texto.»",{"73"}))

    def test_nao_confundir_com_outro_artigo(self):
        self.assertFalse(p.ressalva_do_calculo("nao comprova a base usada. art. 8 e art. 9.",
                                               "«art. 8. texto.»",{"8","9"}))

    def test_cache_identificado(self):
        ms=cache()
        m=extrato_cadastral(ms)
        self.assertIn(p.CACHE,m.text)
        self.assertIn("0,80%",m.text)
        self.assertIn("0,85%",m.text)
        v=sv.ler_resposta(m.text)
        self.assertEqual(len(v.fontes),1)
        self.assertTrue(cobertura_draa(ms,v,sv.avaliar(m,ms)))

    def test_data_e_origem_do_cache(self):
        for campo,valor in (("data_sucesso_draa",""),("origem_draa","origem não identificada"),
                ("atualizar",True),("recorte_parcial",True),("fonte_draa","api"),("quadro_api",{})):
            ms=cache()
            ms[-1].artifact[campo]=valor
            self.assertIsNone(extrato_cadastral(ms),campo)

    def test_cache_fora_do_pedido(self):
        for frase in (" Sem cache.", " Consulte diretamente a API.", " Quero uma nova consulta."):
            ms=cache()
            ms[0].content+=frase
            self.assertIsNone(extrato_cadastral(ms))

    def test_cadastro_divergente(self):
        for k,v in (("uf","RJ"),("municipio","Outro"),("cnpj","9"*14)):
            ms=cache()
            ms[-1].artifact["ente"][k]=v
            self.assertIsNone(extrato_cadastral(ms))

    def test_avisos_nao_intercambiaveis(self):
        self.assertEqual(p.pendencia_cadastral("Regime: não confirmado.","2025"),"regime")
        self.assertEqual(p.pendencia_cadastral("Contribuição patronal em 2025: não localizada.","2025"),"patronal")
        for l in ("Regime: não confirmado pela legislação.", "Contribuição patronal em 2026: não localizada.",
                  "Vigência não confirmada.", "Regime: não confirmado. Falta transcrição."):
            self.assertIsNone(p.pendencia_cadastral(l,"2025"))

    def test_referencia_distinta(self):
        aviso="A vigência das alíquotas não está comprovada; a LC nº 37/2020, art. 4, é indicada apenas como norma declarada para a base de cálculo."
        alvo={"norma":"Lei Complementar 37/2020","artigo":"4"}
        self.assertEqual(len(p.separar_referencia([aviso],alvo)),2)
        for l in [aviso.replace("37/","370/"),aviso.replace("art. 4","art. 41"),aviso.replace("indicada","contestada")]:
            self.assertEqual(p.separar_referencia([l],alvo),[l])

    def test_recurso_do_regime(self):
        cnpj="12345678901234"
        url="API CADPREV — https://apicadprev.trabalho.gov.br/"+p.REGIME+"?nr_cnpj_entidade="+cnpj
        self.assertTrue(p.origem_certa(url,cnpj))
        for s in (url+"#parte",url+"&nr_cnpj_entidade="+cnpj,url.replace(cnpj,"1"*14),
                  url.replace(p.REGIME,"DRAA_PLANO_CUSTEIO"),"IBGE — identificação"):
            self.assertFalse(p.origem_certa(s,cnpj))

    def test_sem_prova_nao_retirar_ressalvas(self):
        v=sv.ler_resposta(cache()[-1].text)
        self.assertIs(p.revisar_omissoes(v,{},set(),"regime e patronal"),v)
        self.assertIs(p.completar_cadastro({"pergunta":"regime e patronal"},v),v)

    def test_ressalva_apenas_no_escopo_normativo(self):
        l=["Falta comprovar a vigência do dispositivo."]
        self.assertTrue(p.pendencia_normativa("Compare o DRAA com a norma vigente.", l))
        self.assertFalse(p.pendencia_normativa("Qual o valor declarado no DRAA?",l))
        self.assertFalse(p.pendencia_normativa("Compare o DRAA com a norma vigente.",["Valor conferido."]))
