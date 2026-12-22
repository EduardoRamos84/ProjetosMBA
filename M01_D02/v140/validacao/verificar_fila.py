"""Verificação opcional do controlador. Usa somente Python, sem grafo, rede ou API.

Executar com python validacao/verificar_fila.py a partir da pasta v140.
As filas temporárias desaparecem ao fim de cada caso.
"""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fila import abrir_fila, ler_fila


class ControleDeFila(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)
        self.arquivo = self.pasta / "conversa.json"

    def abrir(self, rotina, nome=None):
        return abrir_fila(nome or self.arquivo, rotina, avisar=lambda texto: None)

    def test_continuacao_chega_antes_da_entrega(self):
        inicio, liberar = Event(), Event()
        ordem = []
        def passo(item, resposta, pausa):
            ordem.append(item["texto"])
            if len(ordem) == 1:
                inicio.set()
                if not liberar.wait(5):
                    raise TimeoutError
        with self.abrir(passo) as fila:
            fila.enviar("Consulta do ano de 2026")
            self.assertTrue(inicio.wait(5))
            try:
                fila.enviar("Correção para 2025")
                fila.enviar("Detalhar por plano")
                self.assertEqual(ordem, ["Consulta do ano de 2026"])
            finally:
                liberar.set()
        self.assertEqual(ordem, ["Consulta do ano de 2026", "Correção para 2025", "Detalhar por plano"])
        eventos = ler_fila(self.arquivo)["eventos"]
        self.assertEqual([e["evento"] for e in eventos],
                         ["recebida","início","recebida","recebida","fim","início","fim","início","fim"])

    def test_pausa_reaberta_e_resposta_vinculada(self):
        visitas = []
        def passo(item, resposta, pausa):
            visitas.append((item["turno"], resposta))
            if item["turno"] == 1 and resposta is None:
                return {"tipo": "pedido", "id": "p1"}
        with self.abrir(passo) as fila:
            a = fila.enviar("A")
            self.assertEqual(fila.aguardar()["situacao"], "pausada")
            b = fila.enviar("B")
        with self.abrir(passo) as fila:
            with self.assertRaises(ValueError):
                fila.retomar(b, "sim", pausa_id="p1")
            with self.assertRaises(ValueError):
                fila.retomar(a, "sim", pausa_id="antiga")
            self.assertEqual(visitas, [(1,None)])
            fila.retomar(a, "resposta à pausa", pausa_id="p1")
        self.assertEqual(visitas, [(1,None), (1,"resposta à pausa"), (2,None)])
        self.assertEqual(ler_fila(self.arquivo)["pendentes"], [])

    def test_falha_preserva_fila_sem_repeticao_automatica(self):
        visitas = []
        def passo(item, resposta, pausa):
            visitas.append(item["turno"])
            if len(visitas) == 1:
                raise OSError("falha simulada")
        with self.abrir(passo) as fila:
            chave = fila.enviar("A")
            fila.enviar("B")
            self.assertEqual(fila.aguardar()["situacao"], "falha")
        with self.abrir(passo) as fila:
            self.assertEqual(visitas, [1])
            fila.retomar(chave)
        self.assertEqual(visitas, [1,1,2])

    def test_isolamento_e_reserva(self):
        liberar = Event()
        with self.abrir(lambda *_: liberar.wait(5) and None) as a:
            a.enviar("A")
            try:
                with self.assertRaises(RuntimeError):
                    with self.abrir(lambda *_: None):
                        pass
                with self.abrir(lambda *_: None, self.pasta / "outra.json") as b:
                    b.enviar("B")
                    self.assertEqual(b.aguardar()["situacao"], "livre")
                self.assertEqual(a.estado()["situacao"], "executando")
            finally:
                liberar.set()

    def test_identificador_repetido(self):
        execucoes = []
        def passo(item, *_):
            execucoes.append(item["id"])
        with self.abrir(passo) as fila:
            chave = fila.enviar("Consulta")
            fila.enviar("Consulta", chave)
        with self.abrir(passo) as fila:
            fila.enviar("Consulta", chave)
        self.assertEqual(execucoes, [chave])


if __name__ == "__main__":
    unittest.main(verbosity=2)
