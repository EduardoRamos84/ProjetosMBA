"""Reúne a distribuição da M01.D02 sem extrair dados nem substituir arquivos."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from tempfile import NamedTemporaryFile
import shutil

PASTA = Path(__file__).resolve().parent
NOME = "ProjetosMBA_M01_D02_Final.zip"
SHA = "47274f7ad7a14d30dafb7344e2eb796a4f3c78f3aa001a26d148f01264c78566"


def conferir(arquivo):
    if arquivo.stat().st_size != 19145303 or sha256(arquivo.read_bytes()).hexdigest() != SHA:
        raise ValueError("Confira se todas as partes são desta mesma entrega.")
    with ZipFile(arquivo) as z:
        if len(z.namelist()) != 471 or z.testzip() is not None:
            raise ValueError("O ZIP está incompleto.")


def reunir():
    alvo = PASTA / NOME
    if not alvo.exists():
        tmp = NamedTemporaryFile(dir=PASTA, delete=False)
        temp = Path(tmp.name)
        try:
            with tmp:
                for parte in PARTES:
                    with (PASTA / (NOME + parte)).open("rb") as entrada:
                        shutil.copyfileobj(entrada, tmp)
            conferir(temp)
            if not alvo.exists():
                temp.rename(alvo)
        finally:
            temp.unlink(missing_ok=True)
    conferir(alvo)
    print("ZIP conferido e pronto para envio", alvo)


PARTES = (".001", ".002")
if __name__ == "__main__":
    reunir()
