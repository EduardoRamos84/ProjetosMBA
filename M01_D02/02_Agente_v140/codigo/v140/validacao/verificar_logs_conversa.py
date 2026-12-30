"""Regressão isolada dos TXT do Bloco 40. Utiliza apenas conversas fictícias."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch
import json

from v140.logs_conversa import RegistroConversa


class TesteLogsConversa(TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        self.origem = self.raiz / "celula_7.txt"
        self.origem.write_text("Teste de execução\n", encoding="utf-8")
        self.reg = RegistroConversa(self.origem, "amostra_40", "40J")
        self.evento = dict(pedido="a", turno=1)
        self.dados = dict(id="a", turno=1, status="parcial", cartao=dict(pergunta="Questão?"),
                          final=dict(regime="RPPS", assunto="Teste", resposta="Linha 1\nLinha 2",
                                     fontes=["Documento"], limitacoes=["Conferir a data."]))

    def entregar(self):
        self.reg.registrar_resposta("amostra_40", self.evento, self.dados)

    def test_resposta_e_fontes_antes_de_fechar(self):
        self.entregar()
        texto = self.reg.respostas.read_text(encoding="utf-8")
        for trecho in ("Turno 1 · parcial", "Questão?", "Linha 1\nLinha 2", "Documento", "Conferir a data."):
            self.assertIn(trecho, texto)
        self.assertNotIn('"resposta":', texto)

    def test_tres_txt_historico_e_json(self):
        arq = self.raiz / "trace32_exemplo.json"
        arq.write_bytes(b'{"teste": 1}')
        self.entregar()
        auditoria = RegistroConversa(self.origem, "amostra_40", "40K")
        with redirect_stdout(StringIO()):
            self.reg.concluir()
            self.origem.write_text("Auditoria 1\n", encoding="utf-8")
            auditoria.concluir()
            self.origem.write_text("Auditoria 2\n", encoding="utf-8")
            RegistroConversa(self.origem, "amostra_40", "40K").concluir()
        self.assertEqual({f.name for f in self.raiz.glob("amostra*")}, {
            "amostra_40_40J_execucao.txt", "amostra_40_40K_auditoria.txt", "amostra_40_respostas.txt"})
        self.assertEqual(arq.read_bytes(), b'{"teste": 1}')
        self.assertEqual(self.origem.read_text(encoding="utf-8"), "Auditoria 2\n")
        texto = auditoria.destino.read_text(encoding="utf-8")
        self.assertLess(texto.index("Auditoria 1"), texto.index("Auditoria 2"))
        self.assertNotIn("Questão?", texto)

    def test_nova_sessao_e_mesmo_nome(self):
        self.entregar()
        self.reg = RegistroConversa(self.origem, "amostra_40", "40J")
        self.dados["turno"] = self.evento["turno"] = 2
        self.entregar()
        texto = self.reg.respostas.read_text(encoding="utf-8")
        self.assertEqual(texto.count("Turno "), 2)
        self.assertLess(texto.index("Turno 1"), texto.index("Turno 2"))

    def test_sem_vazamento(self):
        self.dados["cartao"].update(governanca_28={"entrada": {"acao": "reter"}})
        self.dados["final"]["resposta"] = "Contato teste@example.org"
        self.entregar()
        texto = self.reg.respostas.read_text(encoding="utf-8")
        self.assertNotIn("Questão?", texto)
        self.assertNotIn("@", texto)
        self.assertIn("Pedido retido", texto)

    def test_nome_e_vinculo(self):
        for nome in ("", "../fora", "a/b", "a\\b", "..", "12345678901", "a"*161):
            with self.assertRaises(ValueError):
                RegistroConversa(self.origem, nome, "40J")
        with self.assertRaises(ValueError):
            self.reg.registrar_resposta("outra", self.evento, self.dados)
        self.dados["id"] = "b"
        with self.assertRaises(ValueError):
            self.entregar()
        self.assertFalse(self.reg.respostas.exists())

    def test_pausa_nao_libera_resposta(self):
        self.dados["sem_retomada"] = True
        self.entregar()
        self.assertFalse(self.reg.respostas.exists())

    def test_falha_de_txt_preserva_monitor(self):
        monitor = Mock(return_value=123)
        executor = SimpleNamespace(apos_entrega_33=monitor)
        self.reg.acompanhar(executor)
        with patch("v140.logs_conversa._anexar", side_effect=OSError), redirect_stdout(StringIO()) as aviso:
            self.assertEqual(executor.apos_entrega_33("amostra_40", self.evento, self.dados), 123)
        monitor.assert_called_once_with("amostra_40", self.evento, self.dados)
        self.assertIn("Aviso", aviso.getvalue())

    def test_espelho_e_selecao_dos_dois_principais(self):
        raiz = Path(__file__).resolve().parents[1]
        for pasta in (raiz, raiz.parent.parent / "principal"):
            nb = json.loads(next(pasta.glob("*.ipynb")).read_text(encoding="utf-8"))
            fontes = {c["id"]: "".join(c["source"]) for c in nb["cells"]}
            self.assertIn('vincular_40(NOME_CONVERSA_40, "40J"', fontes["b40j-codigo"])
            self.assertIn('vincular_40(nome_trace_40, "40K")', fontes["b40k-codigo"])
            ip = SimpleNamespace(display_pub=SimpleNamespace(publish=Mock()), execution_count=1)
            ns = {}
            with patch("IPython.get_ipython", return_value=None), redirect_stdout(StringIO()):
                exec(fontes["logs-config"], ns)
                self.assertIsNone(ns["_log_v140"])
                espelho = ns["LogDasCelulas"](ip, self.raiz)
                espelho.iniciar()
                try:
                    espelho.vincular_40("outra", "40K")
                    print("Início da auditoria")
                    ip.display_pub.publish({"text/plain": "Detalhes"})
                finally:
                    espelho.finalizar(SimpleNamespace(error_in_exec=KeyboardInterrupt()))
                espelho.iniciar()
                try:
                    print("Não deve entrar na auditoria")
                finally:
                    espelho.finalizar()
            texto = (self.raiz / "outra_40K_auditoria.txt").read_text(encoding="utf-8")
            self.assertIn("Início da auditoria", texto)
            self.assertIn("Detalhes", texto)
            self.assertIn("KeyboardInterrupt", texto)
            self.assertNotIn("Não deve", texto)
