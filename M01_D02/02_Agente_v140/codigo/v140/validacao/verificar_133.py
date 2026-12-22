"""Cenários independentes. Não enviar material a serviços externos."""
from unittest import TestCase
from unittest.mock import patch
from datetime import date,timedelta
from copy import deepcopy
from .laboratorio_133 import amostra,laboratorio
from ..padroes_41 import executar
from .. import autoridades as au
from . import exportar_32 as e
from ..coerencia_133 import incoerente
from . import verificar_paridade_120 as _par

class Revisao(TestCase):
    def test_cortes(self):
        laboratorio()

    def test_ambiguidade(self):
        d=amostra()
        for x in ({"ente":"Outro/SP"},{"origem":d["origem"].replace(".br/",".br.exemplo/")},
                  {"extrato":d["extrato"].replace("artigo 8","artigo 8, II")},
                  {"extrato":d["extrato"].replace("12/02/2020","31/02/2020")},
                  {"extrato":d["extrato"].replace("Plano Financeiro:","Plano Previdenciário:")}):
            for f in ("LangGraph","LangChain LCEL"):
                self.assertIsNone(executar({**d,**x},f)["alvo"])

    def test_nucleo(self):
        d=amostra()
        copia=deepcopy(d)
        for f in ("LangGraph","LangChain LCEL"):
            self.assertEqual(executar(d,f)["alvo"]["artigo"],"8")
            self.assertEqual(copia,d)

    def test_rotulo(self):
        c={"ancora_37":{"proposicao":"Os percentuais isolados são suficientes para comprovar a aplicação?"}}
        j={"posicao":"sustenta","motivo":"Os percentuais isolados não demonstram o cumprimento."}
        self.assertTrue(incoerente(c,j))
        self.assertFalse(incoerente({},j))
        self.assertFalse(incoerente(c,{**j,"posicao":"contesta"}))
        self.assertFalse(incoerente(c,{**j,"motivo":"Os percentuais isolados não bastam, mas há prova adicional."}))

    def test_filtro(self):
        etapa="agenttool_normas_parecer"
        a=e.marcas([dict(etapa=etapa,estado="confirmado",duracao_ms=47,segredo="excluir"),dict(etapa="agenttool_temporal_consulta")])
        self.assertEqual(len(a),1)
        self.assertEqual(a[0]["duracao_ms"],47)
        self.assertEqual(a[0]["estado"],"confirmado")
        self.assertNotIn("segredo",a[0])
        self.assertEqual(e.rotulo("agenttool_normas arbitrário",e.NOMES),"outro")

    def test_portal(self):
        local={"municipio":"Distrito Federal","uf":"DF"}
        hoje=date(2026,12,21)
        link="https://www.df.gov.br/governadora/"
        t="Distrito Federal\nGovernadora\nNome Fictício\nAtualização 19/12/2026"
        f=au.ficha_portal(t,local,link,hoje)
        self.assertTrue(au.conferir(f,local,au.referencia(f)))
        for texto,url in [(t,link.replace(".br/",".br.exemplo.com/")),(t.replace("Governadora","Vice-Governadora"),link),
              (t.replace("19/12","19/04"),link),(t.replace("Distrito Federal","Outro"),link),(t+"\nGovernador\nOutro Nome\nfim",link)]:
            self.assertIsNone(au.ficha_portal(texto,local,url,hoje))
        with patch.object(au,"hoje_brasilia_125",return_value=hoje),patch.object(au,"baixar",return_value=(link,("<html><body>"+t.replace("\n","<br>")+"</body></html>").encode("utf-8"),"text/html")):
            self.assertEqual(au.alternativa(None,local,lambda *_:[link])["nome"],"Nome Fictício")

    def test_celulas_isoladas(self):
        t=_par.Paridade()
        self.addCleanup(t.doCleanups)
        s,_,_,cel=t.preparar()
        for colecao,inicio,ids in [(s.c,"inicio19",["b41a-codigo","b41b-codigo"]),
                                   (cel,"aux-inicio",["lab41-1-codigo","lab41-2-codigo"])]:
            for k in ids:
                with self.subTest(k=k):
                    ns={"__name__":"__main__"}
                    exec(colecao[inicio],ns)
                    try:
                        self.assertIn("DETALHES_TECNICOS",ns)
                        self.assertFalse(ns["DETALHES_TECNICOS_130"])
                        exec(colecao[k],ns)
                    finally:ns["montagem_95"].encerrar(ns)
