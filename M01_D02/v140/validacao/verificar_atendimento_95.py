"""Regressão local, sem modelos, rede ou gravação no acervo."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch
import io
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from v140 import bases_cadastrais as bases
from v140.apresentacao import etiquetas, identificar, priorizar_csv
from v140.fila import abrir_fila
from v140.painel_26 import Atendimento, Saida, lotes_95
from v140.privacidade import mascarar
from v140.saida_estruturada import RespostaPrevidenciaria as Resposta

DIA=date(2026,12,18)
I=dict(municipio="Ibaté",uf="SP",cnpj="45355575000165")
L=dict(municipio="Luziânia",uf="GO",cnpj="01169416000109")
P=dict(municipio="Piracicaba",uf="SP",cnpj="46341038000129")

class Cadastro(unittest.TestCase):
    def test_historico_e_identidade(self):
        d,a=bases.recuperar("historico",I,DIA)
        self.assertIn("02/12/1979",d["resposta"])
        self.assertIn("03/12/1979",d["resposta"])
        self.assertIn("04/12/2026",d["resposta"])
        self.assertIn("18/12/2026",d["resposta"])
        m=SimpleNamespace(artifact={**a,"ente":I})
        r=Resposta(**d,assunto="Histórico do regime previdenciário")
        self.assertTrue(bases.conferir_recorte(m,"historico",r))
        self.assertFalse(bases.conferir_recorte(m,"historico",r.model_copy(update={"resposta":"Outra conclusão"})))

    def test_regime_com_zero_inicial(self):
        d,_=bases.recuperar("regime",L,DIA)
        self.assertIn("01.169.416/0001-09",d["resposta"])
        self.assertIn("no cadastro de 04/12/2026",d["resposta"])

    def test_identidades_cruzadas_e_datas(self):
        for local in ({**I,"municipio":L["municipio"]},{**I,"uf":"GO"},{**I,"cnpj":"00000000000000"}):
            with self.assertRaises(ValueError):bases.recuperar("regime",local,DIA)
        with self.assertRaises(ValueError):bases.recuperar("historico",I,date(2026,12,3))

    def test_crp_datado(self):
        d,_=bases.recuperar("crp",P,DIA)
        self.assertIn("27/12/2026",d["resposta"])
        self.assertIn("JUDICIAL",d["resposta"])
        self.assertNotIn("vigente",d["resposta"].lower())

    def test_sem_troca_de_fonte(self):
        for t in ("Histórico válido recebido","Consulta inconclusiva. Dados em conflito."):
            r=Resposta(assunto="Histórico do regime previdenciário",regime="A esclarecer",
                resposta=t,limitacoes=["A UF diverge do cadastro."],fontes=[])
            s,a=bases.complementar("regime",r.model_dump_json(),{"ente":I},Resposta)
            self.assertEqual(Resposta.model_validate_json(s),r)
            self.assertNotIn("recurso_csv_95",a)

    def test_integridade(self):
        with TemporaryDirectory() as td:
            p=Path(td)/"2026-12-04"
            p.mkdir()
            (p/"catalogo.json").write_bytes((bases.BASE/p.name/"catalogo.json").read_bytes())
            (p/"2-Regime Entes Federativos.csv").write_text("alterado")
            with patch.object(bases,"BASE",Path(td)),self.assertRaisesRegex(ValueError,"diferente"):
                bases.recuperar("regime",I,DIA)

    def test_cartao(self):
        leituras=[SimpleNamespace(status="success",artifact={"ente":x}) for x in (I,L)]
        self.assertEqual(identificar(leituras,"01.169.416/0001-09"),["Luziânia/GO"])
        self.assertEqual(identificar(leituras,"ambos"),["Ibaté/SP","Luziânia/GO"])
        self.assertNotIn("000.000.000-00",str(etiquetas({"pergunta":"CPF 000.000.000-00"})))

    def test_draa(self):
        r=Resposta(regime="RPPS",assunto="Custeio e contribuições",fontes=["CSV CADPREV — quadro"],limitacoes=[],
            resposta="API CADPREV\nSem quadro de custeio recuperado\n\nAcervo CSV CADPREV\nPlano 1,20%")
        v=priorizar_csv(r)
        self.assertTrue(v.resposta.startswith("Acervo CSV"))
        self.assertIn("Sem quadro",v.resposta)
        self.assertEqual(v.fontes,r.fontes)
        self.assertEqual(priorizar_csv(v),v)

class Lote(unittest.TestCase):
    def test_lotes_e_pausa(self):
        ordem=[]
        def rotina(item,resposta,pausa):
            if item["turno"]==1 and not resposta:
                return {"id":"p1","tipo":"autorizacao_25"}
            ordem.append(item["turno"])
            rotina.resultado_95=(item["id"],["parcial","retida","aprovada"][item["turno"]-1])
        with TemporaryDirectory() as td, abrir_fila(Path(td)/"fila.json",rotina,lambda _:None) as fila:
            ui=Atendimento(fila,Saida(io.StringIO(),mascarar),lambda d:d["pausa"],lambda p,e:{"acao":"aprovar"},Event())
            def enviar(texto):
                acao=dict(acao="lote",ticket=ui.ticket,texto=texto)
                ui.receber(acao)
                ui.receber(acao)
            enviar("um\n\ndois")
            fila.aguardar()
            q=ui.quadro()
            self.assertEqual(q["estado"],"pausada")
            enviar("três")
            self.assertEqual([x["concluidas"] for x in ui.quadro()["lotes"]],[0,0])
            ui.receber(dict(acao="responder",ticket=ui.ticket,primeiro=q["primeiro"],pausa_id="p1"))
            fila.aguardar()
            a,b=ui.quadro()["lotes"]
            self.assertEqual(ordem,[1,2,3])
            self.assertEqual((a["revisoes"],a["concluidas"],a["parciais"],a["retidas"]),(1,2,1,1))
            self.assertEqual(b["concluidas"],1)
            self.assertEqual(lotes_95(fila.estado()["eventos"]),[a,b])

    def test_complemento_e_envio_incompleto(self):
        eventos=[dict(pedido="t",evento=k,turno=1,hora_utc="2026-12-18T12:30:00+00:00",tipo="complemento_a2a",
                    lote="a",tamanho_lote=2) for k in ("recebida","início","pausa","retomada","fim")]
        g=lotes_95(eventos)[0]
        self.assertEqual((g["previstas"],g["recebidas"],g["concluidas"],g["pausas"],g["revisoes"]),(2,1,1,1,0))

if __name__=="__main__":unittest.main()
