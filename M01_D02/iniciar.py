"""Inicia uma cópia local do aplicativo e guarda o ambiente fora do projeto."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import venv

RAIZ = Path(__file__).resolve().parent


def main():
    if sys.version_info[:2] not in ((3,12),(3,13)):
        print("Para usar o iniciador, instale o Python 3.12 de 64 bits.")
        return 2
    os.chdir(RAIZ)
    os.environ.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    os.environ.pop("PYTHONPATH", None)
    os.environ.pop("PYTHONHOME", None)
    home = Path(os.environ.get("LOCALAPPDATA") or (Path.home()/".local"/"share"))
    env = home/"ProjetosMBA"/"M01_D02"/("venv-"+sys.implementation.cache_tag)
    py = env/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    marca = env/"dependencias.sha256"
    requisitos = RAIZ/"requirements.txt"
    resumo = hashlib.sha256(requisitos.read_bytes()).hexdigest()
    if not py.is_file():
        print("Preparando o ambiente do projeto em",env, flush=True)
        venv.create(env, with_pip=True)
    if not marca.exists() or marca.read_text().strip() != resumo:
        print("Instalando as dependências. Na primeira vez é preciso ter internet.",flush=True)
        subprocess.run([str(py), "-m", "pip", "install", "-r", str(requisitos)], check=True)
        subprocess.run([str(py), "-m", "pip", "check"], check=True)
        marca.write_text(resumo, encoding="ascii")
    subprocess.run([str(py), "-B", "preparar_base.py"], check=True)
    print("Para encerrar, pressione Ctrl+C nesta janela.", flush=True)
    return subprocess.call([str(py),"-B","-m","streamlit","run","streamlit_app.py",
        "--server.address=127.0.0.1", "--server.port=8501","--server.headless=false",
        "--browser.serverAddress=127.0.0.1","--browser.gatherUsageStats=false"])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Aplicação encerrada.")
    except (OSError, subprocess.CalledProcessError) as e:
        print("Falha ao iniciar. Confira a mensagem acima e o guia LEIA_ME.txt.", e)
        sys.exit(1)
