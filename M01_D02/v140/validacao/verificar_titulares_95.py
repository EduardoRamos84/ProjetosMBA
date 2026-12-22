"""Regressões locais com fichas sintéticas. Não consultam a rede nem modelos."""
from datetime import date
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from langchain_core.messages import ToolMessage
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from v140 import autoridades as a, supervisao as s, bases_cadastrais as b
from v140.saida_estruturada import RespostaPrevidenciaria as R

GO = dict(municipio="Vila Escola",uf="GO")
DF = dict(municipio="Distrito Federal",uf="DF")
DIA = date(2026,12,18)
URL = "https://goias.gov.br/governo/wp-content/uploads/2026/Cadastro-de-Autoridades-1.pdf"
CAPA = "CADASTRO DE AUTORIDADES 2026\nAtualizado em 18/12/2026"
MUN = "VILA ESCOLA – 01/05 www.vilaescola.go.gov.br\nPrefeita MARIA EXEMPLO – Partido – 04/04\nVice OUTRA PESSOA – 01/01"
DIST = "DISTRITO FEDERAL\nPalácio do Buriti\nwww.exemplo.df.gov.br\nGovernadora Nome Fictício – Partido – 03/04"

class ValidarTitular(unittest.TestCase):
    def ler(self, *textos):
        with patch.object(a,"paginas",lambda d:(v for v in textos)):
            return a.ler_pdf(b"%PDF-1.7",URL,GO,DIA)

    def test_municipio(self):
        ficha = self.ler(CAPA,MUN)
        self.assertEqual(ficha["nome"],"Maria Exemplo")
        self.assertTrue(a.conferir(ficha,GO,a.referencia(ficha)))
        self.assertNotIn("Vice",str(ficha))
        self.assertFalse(a.conferir(ficha,DF,a.referencia(ficha)))
        self.assertFalse(a.conferir(ficha,GO,a.referencia(ficha)+"x"))

    def test_df(self):
        self.assertEqual(a.linha_do_cargo(DIST,DF),[("governadora","Nome Fictício")])
        self.assertFalse(a.linha_do_cargo(DIST.replace("Governadora","Vice-Governadora"),DF))
        self.assertFalse(a.linha_do_cargo(DIST.replace("DISTRITO FEDERAL","OUTRA UF"),DF))

    def test_ficha_seguinte_e_vice(self):
        self.assertFalse(a.linha_do_cargo(MUN.replace("Prefeita","Vice-Prefeita"),GO))
        self.assertFalse(a.linha_do_cargo(MUN.replace("Prefeita","OUTRA VILA – 01/09\nPrefeita"),GO))
        self.assertFalse(a.linha_do_cargo(MUN.replace("vilaescola","outravila"),GO))
        self.assertFalse(a.linha_do_cargo(MUN,dict(GO,uf="SP")))

    def test_duplicidade(self):
        with self.assertRaises(ValueError):self.ler(CAPA,MUN,MUN)

    def test_data(self):
        for data in ("","01/01/2026","19/12/2026","32/12/2026"):
            with self.assertRaises(ValueError):self.ler(CAPA.replace("18/12/2026",data),MUN)

    def test_destinos(self):
        links=a.Links()
        for url in (URL,URL.replace("goias.gov.br","goias.gov.br.exemplo.net"),URL.replace("https:","http:"),URL.replace("Cadastro","Outro")):
            links.feed(f'<a href="{url}">Baixar</a>')
        self.assertEqual(links.links,{URL})
        with patch.object(a,"baixar",return_value=(a.PORTAL,b"<html/>","text/html")):
            with self.assertRaises(ValueError):a.consultar(None,GO)

    def test_503_temporario(self):
        req = a.httpx.Request("GET",a.PORTAL)
        erro = a.httpx.HTTPStatusError("indisponível",request=req,response=a.httpx.Response(503,request=req))
        leitura = (a.PORTAL,b"ok","text/html")
        with patch.object(a,"baixar",side_effect=[erro,leitura]) as baixar, patch.object(a,"sleep"):
            self.assertEqual(a.obter(None,a.PORTAL),leitura)
            self.assertEqual(baixar.call_count,2)
        with patch.object(a,"baixar",side_effect=[erro,erro]) as baixar, patch.object(a,"sleep"):
            with self.assertRaises(a.httpx.HTTPStatusError):a.obter(None,a.PORTAL)
            self.assertEqual(baixar.call_count,2)

    def test_nao_repetir_403(self):
        req = a.httpx.Request("GET",a.PORTAL)
        erro = a.httpx.HTTPStatusError("recusado",request=req,response=a.httpx.Response(403,request=req))
        with patch.object(a,"baixar",side_effect=erro) as baixar:
            with self.assertRaises(a.httpx.HTTPStatusError):a.obter(None,a.PORTAL)
            self.assertEqual(baixar.call_count,1)

class ValidarCRP(unittest.TestCase):
    def setUp(self):
        local = dict(municipio="Piracicaba",uf="SP",cnpj="46341038000129")
        dados,meta=b.recuperar("crp",local,DIA)
        self.r=R(**dados,assunto="Certificado de Regularidade Previdenciária")
        self.m=ToolMessage(content=self.r.model_dump_json(),name="consulta_api_cadprev",
                           tool_call_id="origem",artifact={**meta,"ente":local})
        self.p="Qual a situação do CRP de Piracicaba/SP?"

    def revisar(self,proposta):
        return s.conferir_crp_95(self.p,s.situacao_crp_95(proposta,[self.m]),[self.m])

    def test_ressalva_de_data(self):
        proposta=self.r.model_copy(update={"limitacoes":self.r.limitacoes+["Não há confirmação no dia de hoje."]})
        self.assertEqual(self.revisar(proposta),self.r)
        self.assertTrue(self.r.limitacoes)

    def test_adulteracao(self):
        for parte in ("ente","conteudo","fonte"):
            self.setUp()
            if parte=="ente":self.m.artifact["ente"]["uf"]="GO"
            if parte=="conteudo":self.m.content=self.m.content.replace("JUDICIAL","NORMAL")
            if parte=="fonte":self.m.artifact["fonte_csv_95"]="origem diferente"
            self.assertNotIn("986875-255354",self.revisar(self.r).resposta)

if __name__=="__main__":
    unittest.main()
