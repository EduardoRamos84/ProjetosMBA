"""Execução direta das seções após uma nova inicialização local por cenário."""
from unittest import TestCase
from unittest.mock import patch
from .verificar_paridade_120 import Paridade as _Preparacao
from .verificar_abertura_110 import Abertura as _Principal
from .verificar_suficiencia_122 import ModeloDidatico, simular
from .verificar_integracao_121 import fabricar
from ..debate_36 import criar_consultor
from .. import painel_bloco

class Secoes(TestCase):
    def preparar(self):
        t=_Preparacao()
        self.addCleanup(t.doCleanups)
        _,_,ns,c=t.preparar()
        return ns,c
    def test_36_3a_direta(self):
        ns,c=self.preparar()
        exec(c['lab36-consenso-codigo'],ns)
        self.assertTrue(ns["reproducao_36"]["debates"][0]["rodadas"])
    def test_36_3b_direta(self):
        ns,c=self.preparar()
        exec(c['lab36-debate-codigo'],ns)
        self.assertTrue(ns["ensaio_suficiencia_36"]["houve_debate"])
        self.assertEqual(ns["ensaio_debate_36"]["decisao"],"confirmado")
    def test_36_3c_desligada(self):
        ns,c=self.preparar()
        with patch("v140.debate_36.criar_consultor",side_effect=AssertionError):
            exec(c['lab36-releitura-codigo'],ns)
        self.assertIsNone(ns["reavaliacao_36"])
        self.assertEqual(ns["CRITERIO_AMOSTRA_36"],"suficiencia")
    def test_36_3c_direta_sem_rede(self):
        ns,c=self.preparar()
        m=ModeloDidatico()
        def substituir(geral,normativo,modelos,config,opcoes):
            f=fabricar(m)
            return criar_consultor(f,f,modelos,config,opcoes)
        with patch("v140.debate_36.criar_consultor",side_effect=substituir):
            exec(c['lab36-releitura-codigo'].replace('AUTORIZAR_DEBATE_AUX_36 = False','AUTORIZAR_DEBATE_AUX_36 = True'),ns)
        r=ns["reavaliacao_36"]
        self.assertEqual(r["criterio"],"suficiencia")
        self.assertTrue(r["convergiu"])
        self.assertEqual(r["consumo"]["tokens"],len(m.chamadas)*150)
        self.assertIn("vigente",r["debates"][0]["proposicao"])
        self.assertFalse(ns["montagem_95"].ativos)
    def test_36_6d_direta(self):
        ns,c=self.preparar()
        with patch.object(painel_bloco,'historico_local',return_value=[dict(turno=1,consenso_36=[simular()])]) as ler:
            exec(c['lab36-trilha-codigo'].replace("EXIBIR_PROVA_AUX_36 = False","EXIBIR_PROVA_AUX_36 = True"),ns)
        self.assertEqual(ler.call_args.args[:2],(36,"v140"))
        self.assertFalse(ns['montagem_95'].ativos)
    def test_36k_1a_direta(self):
        t=_Principal()
        self.addCleanup(t.doCleanups)
        t.setUp()
        with patch.object(painel_bloco,'historico_local',return_value=[dict(turno=1,consenso_36=[simular()])]) as ler:
            t.c['b36k-consenso-codigo']=t.c['b36k-consenso-codigo'].replace('EXIBIR_PROVA_36 = False','EXIBIR_PROVA_36 = True')
            t.rodar("b36k-consenso-codigo")
        self.assertEqual(ler.call_args.args[:2],(36,"v140"))
        self.assertIn("nota 0.9100",t.saida.getvalue())
        self.assertFalse(t.m.ativos)
    def test_36h_1_direta(self):
        t=_Principal()
        self.addCleanup(t.doCleanups)
        t.setUp()
        t.rodar("b36h-1-codigo")
        self.assertIn('SuficienciaInicial',t.ns)
    def test_36j_configuracao(self):
        t=_Principal()
        self.addCleanup(t.doCleanups)
        t.setUp()
        t.rodar("b36j-codigo")
        self.assertEqual(t.ns['orcamento_CONSENSO_36']['criterio'],'suficiencia')
        self.assertFalse(t.ns["AUTORIZAR_CONSULTAS_36"])
    def test_persistencia_36k_e_36_6d(self):
        """Duas inicializações independentes, leitura SQLite real e nenhuma execução de atendimento."""
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from hashlib import sha256
        from contextlib import closing
        import json,sqlite3
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            nome="laboratorio_local"
            thread="cooperacao_31I_"+nome
            pasta=p/"conversas/v140/bloco_36"
            pasta.mkdir(parents=True)
            registro=dict(id="a",thread=thread,turno=1,governanca_28={"router_35":{"status":"autorizado"}},
                          consenso_36=[simular()])
            texto=json.dumps(registro,ensure_ascii=False)
            with closing(sqlite3.connect(pasta/(thread+".sqlite"))) as db:
                db.execute("CREATE TABLE auditoria_21 (id TEXT,conteudo TEXT,digest TEXT)")
                db.execute("INSERT INTO auditoria_21 VALUES (?,?,?)",("a",texto,sha256(texto.encode()).hexdigest()))
                db.commit()
            t=_Principal()
            self.addCleanup(t.doCleanups)
            t.setUp()
            with patch.object(painel_bloco,"BASE",p/"v140"):
                t.ns["NOME_CONVERSA_36"]=nome
                t.rodar("b36k-consenso-codigo")
                self.assertEqual(t.ns["registros_36"],[registro])
                self.assertFalse(painel_bloco.historico_local(35,"v140",nome))
                self.assertFalse(painel_bloco.historico_local(36,"v140","outra"))
            ns,c=self.preparar()
            with patch.object(painel_bloco,"BASE",p/"v140"):
                exec(c["lab36-trilha-codigo"].replace('CONVERSA_CONSENSO_AUX_36 = ""',
                    'CONVERSA_CONSENSO_AUX_36 = "laboratorio_local"'),ns)
                self.assertEqual(ns["registros_36"],t.ns["registros_36"])
