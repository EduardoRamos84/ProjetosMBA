"""Ensaios locais do painel com o controlador real, sem rede, modelos ou credenciais."""
from pathlib import Path
import io
import sys
import unittest
from tempfile import TemporaryDirectory
from threading import Event
from contextlib import ExitStack

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v140.painel_26 import Atendimento, Saida
from v140.fila import abrir_fila


class Painel(unittest.TestCase):
    def setUp(self):
        self.pasta = TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.caminho = Path(self.pasta.name) / "fila.json"
        self.contexto = ExitStack()
        self.addCleanup(self.contexto.close)
        self.saida = Saida(io.StringIO(), lambda s: s.replace("sensível","oculto") if isinstance(s,str) else s)
        self.turnos = []

    def abrir(self, rotina):
        self.fila = self.contexto.enter_context(abrir_fila(self.caminho, rotina, self.saida.write))
        self.ui = Atendimento(self.fila, self.saida, lambda d: {"tipo":"decisao"},
                              lambda p,e: {"acao":e["escolha"]})
        return self.ui.quadro()

    def enviar(self, acao, **opcoes):
        self.ui.receber(dict(acao=acao, ticket=self.ui.ticket, **opcoes))
        return self.ui.quadro()

    def test_sexta_e_lote_ate_onze(self):
        liberar = Event()
        def processar(item,*args):
            self.turnos.append(item["texto"])
            if not liberar.wait(5):
                raise TimeoutError
        self.abrir(processar)
        try:
            for n in range(1,6):
                self.enviar("enviar",texto=str(n))
            q = self.enviar("lote",texto="6\n7\n\n8\r\n9\n10\n11")
            self.assertEqual((q["espera"],q["total"],q["recibo"]["aceitas"]),(10,11,6))
            self.assertEqual(q["estado"],"executando")
            self.assertFalse(self.enviar("encerrar")["fim"])
            self.enviar("enviar",texto="12")
        finally:
            liberar.set()
        self.fila.aguardar()
        q=self.ui.quadro()
        self.assertTrue(q["fim"])
        self.assertEqual((q["espera"],q["total"],q["entregues"]),(0,0,11))
        self.assertEqual(self.turnos,list(map(str,range(1,12))))

    def test_recibo_unico_e_pergunta_multilinha(self):
        q=self.abrir(lambda item,*_: self.turnos.append(item["texto"]))
        e=dict(acao="enviar",texto="A\nsensível",ticket=q["ticket"])
        self.ui.receber(e)
        self.ui.receber(e)
        self.fila.aguardar()
        self.assertEqual(self.turnos,["A\noculto"])
        self.assertNotIn("sensível",self.caminho.read_text())
        self.assertTrue(self.enviar("lote",texto=" \n ")["recibo"]["erro"])

    def test_pausa_nao_autoriza_por_pergunta_e_reabre(self):
        def processar(item,resposta,pausa):
            self.turnos.append((item["turno"],resposta))
            if not resposta and item["turno"]==1:
                return {"id":"p1","tipo":"decisao"}
        self.abrir(processar)
        self.enviar("enviar",texto="A")
        self.fila.aguardar()
        q=self.enviar("enviar",texto="aprovar")
        self.assertEqual((q["estado"],q["espera"]),("pausada",2))
        self.assertTrue(self.enviar("encerrar")["fim"])
        self.contexto.close()
        q=self.abrir(processar)
        self.assertEqual(q["pausa"]["id"],"p1")
        self.assertTrue(self.enviar("responder",primeiro=q["primeiro"],pausa_id="antiga",escolha="aprovar")["recibo"]["erro"])
        self.assertEqual(self.turnos,[(1,None)])
        self.enviar("responder",primeiro=q["primeiro"],pausa_id="p1",escolha="rejeitar")
        self.fila.aguardar()
        self.assertEqual(self.turnos,[(1,None),(1,{"acao":"rejeitar"}),(2,None)])

    def test_falha_exige_retomada(self):
        def processar(item,*args):
            self.turnos.append(item["turno"])
            if len(self.turnos)==1:
                raise OSError
        self.abrir(processar)
        self.enviar("lote",texto="a\nb")
        self.assertEqual(self.fila.aguardar()["situacao"],"falha")
        self.contexto.close()
        q=self.abrir(processar)
        self.assertEqual(q["estado"],"recuperar")
        self.assertEqual(self.turnos,[1])
        self.enviar("retomar",primeiro=q["primeiro"])
        self.fila.aguardar()
        self.assertEqual(self.turnos,[1,1,2])

    def test_falha_parcial_no_lote(self):
        self.abrir(lambda item,*_: self.turnos.append(item["texto"]))
        original = self.fila.enviar
        def incompleto(texto,chave):
            if texto=="B": raise OSError
            return original(texto,chave)
        self.fila.enviar=incompleto
        r=self.enviar("lote",texto="A\nB\nC")["recibo"]
        self.assertEqual(r["aceitas"],1)
        self.assertTrue(r["erro"])
        self.fila.enviar=original
        self.enviar("lote",texto="B\nC")
        self.fila.aguardar()
        self.assertEqual(self.turnos,["A","B","C"])

    def test_cartoes_e_txt(self):
        txt=io.StringIO()
        self.saida.gravar=txt.write
        self.saida.write("sensível")
        self.saida.cartao_26("<section>Resposta</section>","Resposta")
        self.assertEqual(self.saida.retirar(),[("texto","oculto"),("cartao","<section>Resposta</section>")])
        self.assertEqual(txt.getvalue(),"ocultoResposta\n")
        self.assertEqual(self.saida.retirar(),[])


if __name__=="__main__":
    unittest.main(verbosity=2)
