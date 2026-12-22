"""Prepara os oito recortes a partir da cópia do Drive, do Git ou da entrega."""
from contextlib import ExitStack
import lzma
from pathlib import Path
import json
import hashlib
import os
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def _abrir_custeio(pasta, fontes):
    """Separa linhas intercaladas 23, 24 e 25. Publica só após validar os três."""
    base = pasta / "dados/cadprev/2026-11-06"
    pacote = base / "custeio.xz"
    if not pacote.is_file():
        return
    nomes = sorted(n for n in fontes if n.startswith("dados/cadprev/2026-11-06/2")
                   and Path(n).name[:3] in {"23-", "24-", "25-"})
    alvos = [(pasta / n).resolve() for n in nomes]
    if (len(alvos) != 3 or any(a.parent != base or a.suffix != ".csv" for a in alvos)
            or [a.name[:3] for a in alvos] != ["23-", "24-", "25-"]):
        raise ValueError("Manifesto do custeio inválido.")
    if all(a.is_file() for a in alvos):
        return
    hashes = [hashlib.sha256() for _ in alvos]
    temporarios = []
    try:
        with ExitStack() as recursos:
            dados = recursos.enter_context(lzma.open(pacote, "rb"))
            saidas = []
            for alvo in alvos:
                f = recursos.enter_context(tempfile.NamedTemporaryFile(dir=base, delete=False))
                temporarios.append(Path(f.name))
                saidas.append(f)
            for i, linha in enumerate(dados):
                j = i % 3
                saidas[j].write(linha)
                hashes[j].update(linha)
                if saidas[j].tell() > 60000000:
                    raise ValueError("Tamanho de recorte inesperado.")
        if any(h.hexdigest() != fontes[nome] for h, nome in zip(hashes, nomes)):
            raise ValueError("A base de custeio diverge do manifesto.")
        for tmp, alvo in zip(temporarios, alvos):
            if not alvo.exists():
                os.replace(tmp, alvo)
    finally:
        for arquivo in temporarios:
            arquivo.unlink(missing_ok=True)


def preparar(pasta=ROOT, verificar=False):
    pasta = Path(pasta).resolve()
    fontes = json.loads((pasta/"dados/arquivos.json").read_text(encoding="utf-8"))
    _abrir_custeio(pasta, fontes)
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
