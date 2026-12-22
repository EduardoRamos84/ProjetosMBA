"""Disponibiliza os três CSVs grandes no primeiro uso de uma cópia do Git."""
from pathlib import Path
import json
import hashlib
import os
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def preparar(pasta=ROOT, verificar=False):
    pasta = Path(pasta).resolve()
    fontes = json.loads((pasta/"dados/arquivos.json").read_text(encoding="utf-8"))
    for nome, esperado in fontes.items():
        alvo = (pasta/nome).resolve()
        if not alvo.is_relative_to(pasta/"dados/cadprev") or alvo.suffix != ".csv":
            raise ValueError("Caminho de dados inesperado.")
        if alvo.is_file():
            if verificar and hashlib.sha256(alvo.read_bytes()).hexdigest() != esperado:
                raise ValueError("Confira a integridade de " + alvo.name)
            continue
        with zipfile.ZipFile(str(alvo)+".zip") as z:
            if z.namelist() != [alvo.name] or z.getinfo(alvo.name).file_size > 60000000:
                raise ValueError("Arquivo cadastral inesperado.")
            with z.open(alvo.name) as f:
                with tempfile.NamedTemporaryFile(dir=alvo.parent,delete=False) as t:
                    nome_tmp = Path(t.name)
                    h = hashlib.sha256()
                    while bloco := f.read(1048576):
                        h.update(bloco)
                        t.write(bloco)
        try:
            if h.hexdigest() != esperado:
                raise ValueError("O conteúdo recebido não confere com o manifesto.")
            if not alvo.exists():
                os.replace(nome_tmp, alvo)
        finally:
            nome_tmp.unlink(missing_ok=True)
    return len(fontes)


if __name__ == "__main__":
    print(preparar(verificar=True), "recortes do CADPREV conferidos.")
