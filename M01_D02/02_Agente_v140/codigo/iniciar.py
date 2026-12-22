"""Inicia uma cópia local do aplicativo e guarda o ambiente fora do projeto."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import socket
import venv

RAIZ = Path(__file__).resolve().parent


def porta_disponivel(inicio=8560):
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


def main(porta_inicial=8560,verificar_memoria=True):
    if sys.version_info[:2] not in ((3,12),(3,13)) or sys.maxsize <= 2**32:
        print("Para usar o iniciador, instale o Python 3.12 de 64 bits.")
        return 2
    os.chdir(RAIZ)
    print("Agente RPPS · v140 · Final ·",RAIZ,flush=True)
    print("Python ·",sys.version.split()[0],flush=True)
    for nome in ("configuracao.py","streamlit_app.py","preparar_base.py","v140/pacote_31.py","requirements.txt",
                 "ferramentas/memoria.py","ferramentas/confirmacao.py","ferramentas/tela.css","ferramentas/visual.py","dados/arquivos.json",
                 "ABRIR_VIDEO.py",".streamlit/config.toml","ferramentas/paineis.py","ferramentas/historico.py",
                 "ferramentas/avisos.py","ferramentas/transporte.py","ferramentas/fila_interativa.py",
                 "ferramentas/opcoes.py","ferramentas/auditoria.py","ferramentas/leitura.py"):
        if not (RAIZ/nome).is_file():
            print("Falta",nome,"na pasta do projeto. Extraia a distribuição completa antes de abrir.")
            return 2
    config=next((c for c in (".env",".env.txt","env","env.txt") if (RAIZ/c).is_file()),None)
    print("Configuração local ·",config or "arquivo opcional não encontrado",flush=True)
    os.environ.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    os.environ.pop("PYTHONPATH", None)
    os.environ.pop("PYTHONHOME", None)
    home = Path(os.environ.get("LOCALAPPDATA") or (Path.home()/".local"/"share"))
    env = home/"AgenteRPPS"/"Streamlit_140_Final"/("venv-"+sys.implementation.cache_tag)
    py = env/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    marca = env/"dependencias.sha256"
    requisitos = RAIZ/"requirements.txt"
    resumo = hashlib.sha256(requisitos.read_bytes()).hexdigest()
    novo=not py.is_file()
    if novo:
        print("Preparando o ambiente do projeto em",env, flush=True)
        venv.create(env, with_pip=True)
    if novo or not marca.exists() or marca.read_text().strip() != resumo:
        print("Instalando as dependências. Na primeira vez é preciso ter internet.",flush=True)
        subprocess.run([str(py), "-m", "pip", "install", "-r", str(requisitos)], check=True)
        subprocess.run([str(py), "-m", "pip", "check"], check=True)
        marca.write_text(resumo, encoding="ascii")
    if '--extras' in sys.argv[1:]:
        opcoes={'1':('Agent Server', ['langgraph-cli[inmem]==0.5.2','langgraph-api[inmem]==0.20.4']),
                '2':('Groq',['langchain-groq>=1,<2']),'3':('Anthropic',['langchain-anthropic>=1,<2']),
                '4':('Gemini na triagem ou nas normas',['google-genai>=3.12,<4']),
                '5':('Gemini como principal',['langchain-google-genai>=4'])}
        print('Selecione os complementos que pretende usar.')
        for k,(nome,_) in opcoes.items():print(k,'-',nome)
        escolha=input('Digite os numeros com espacos ou Enter para sair. ').replace(',',' ').split()
        if not escolha:return 0
        if any(k not in opcoes for k in escolha) or ('4' in escolha and '5' in escolha):
            print('Escolha os itens da lista. A opcao 5 ja inclui o SDK do Google.')
            return 1
        extras=[pacote for k in escolha for pacote in opcoes[k][1]]
        subprocess.run([str(py),'-m','pip','install','-r',str(requisitos),*extras],check=True)
        subprocess.run([str(py),'-m','pip','check'],check=True)
        print('Complementos prontos. Inicie novamente pelo INICIAR_STREAMLIT.bat.')
        return 0
    subprocess.run([str(py), "-B", "preparar_base.py"], check=True)
    if verificar_memoria:
        subprocess.run([str(py),"-B",str(RAIZ/"ABRIR_VIDEO.py"),"--conferir"],check=True)
        print("Confira v140 · Final e as duas memórias no topo da página.", flush=True)
    porta=porta_disponivel(porta_inicial)
    if porta!=porta_inicial:
        print(f"A porta {porta_inicial} já está ocupada. Use a nova página abaixo.",flush=True)
    print(f"Abra http://127.0.0.1:{porta} no navegador se ele não abrir sozinho.", flush=True)
    print("Para encerrar, pressione Ctrl+C nesta janela.", flush=True)
    return subprocess.call([str(py),"-B","-m","streamlit","run","streamlit_app.py",
        "--server.address=127.0.0.1", f"--server.port={porta}","--server.headless=false",
        "--browser.serverAddress=127.0.0.1",f"--browser.serverPort={porta}","--browser.gatherUsageStats=false"])


if __name__ == "__main__":
    for canal in (sys.stdout,sys.stderr):
        if hasattr(canal,"reconfigure"):
            canal.reconfigure(errors="replace")
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Aplicação encerrada.")
    except (OSError, subprocess.CalledProcessError) as e:
        print("Falha ao iniciar. Confira a mensagem acima e o guia LEIA_ME.txt.", e)
        sys.exit(1)
