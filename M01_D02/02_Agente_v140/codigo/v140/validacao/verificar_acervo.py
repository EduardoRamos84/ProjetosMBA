"""Protege os identificadores do acervo contra renumerações da versão do agente."""
import hashlib
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v140 import pesquisa_vetorial as pv

class Acervo(unittest.TestCase):
    def test_identidade(self):
        # Só alterar a referência após conferir intencionalmente um novo acervo no Drive.
        identidade = "\n".join([pv.MAPA.as_posix(),pv.REVISAO,pv.SHA_MAPA])
        self.assertEqual(hashlib.sha256(identidade.encode()).hexdigest(),
                         "b652f0598169ec3ddd6ed9869613c691f4616ed82cfd938c691dfeab2baaa4a5", "Confira o caminho, a revisão e o hash do catálogo no Drive.")

if __name__=="__main__":
    unittest.main()
