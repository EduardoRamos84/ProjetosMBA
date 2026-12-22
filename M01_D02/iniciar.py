"""Inicia uma cópia local do aplicativo e guarda o ambiente fora do projeto."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import socket
import venv

RAIZ = Path(__file__).resolve().parent


def porta_disponivel(inicio=8501):
    for porta in range(inicio,inicio+10):
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as teste:
            if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
                teste.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            try:
                teste.bind(('127.0.0.1',porta))
            except OSError:
                continue
            return porta
    raise OSError(f"As portas locais de {inicio} a {inicio+9} estão ocupadas. Encerre uma instância anterior.")


def main(porta_inicial=8501,verificar_memoria=False):
    if sys.version_info[:2] not in ((3,12),(3,13)):
        print("Para usar o iniciador, instale o Python 3.12 de 64 bits.")
        return 2
    os.chdir(RAIZ)
    print("Aplicativo ·",RAIZ,flush=True)
    print("Python ·",sys.version.split()[0],flush=True)
    for nome in ("configuracao.py","streamlit_app.py","preparar_base.py","v140/pacote_31.py","requirements.txt"):
        if not (RAIZ/nome).is_file():
            print("Falta",nome,"na pasta do projeto. Extraia a distribuição completa antes de abrir.")
            return 2
    config=next((c for c in (".env",".env.txt","env","env.txt") if (RAIZ/c).is_file()),None)
    print("Configuração local ·",config or "arquivo opcional não encontrado",flush=True)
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
    if verificar_memoria:
        subprocess.run([str(py),"-B",str(RAIZ/"ABRIR_VIDEO.py"),"--conferir"],check=True)
        print("Abra a página que exibe MEMÓRIA ATIVA.", flush=True)
    porta=porta_disponivel(porta_inicial)
    if porta!=porta_inicial:
        print(f"A porta {porta_inicial} já está ocupada. Use a nova página abaixo.",flush=True)
    print(f"Abra http://127.0.0.1:{porta} no navegador se ele não abrir sozinho.", flush=True)
    print("Para encerrar, pressione Ctrl+C nesta janela.", flush=True)
    return subprocess.call([str(py),"-B","-m","streamlit","run","streamlit_app.py",
        "--server.address=127.0.0.1", f"--server.port={porta}","--server.headless=false",
        "--browser.serverAddress=127.0.0.1",f"--browser.serverPort={porta}","--browser.gatherUsageStats=false"])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Aplicação encerrada.")
    except (OSError, subprocess.CalledProcessError) as e:
        print("Falha ao iniciar. Confira a mensagem acima e o guia LEIA_ME.txt.", e)
        sys.exit(1)
