"""Prova de abertura do servidor real em porta local temporária, seguida de parada."""
import os
from pathlib import Path
import socket
import subprocess
import sys
from time import sleep, monotonic
import urllib.request

def verificar():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        porta=sock.getsockname()[1]
    base=f'http://127.0.0.1:{porta}'
    raiz=Path(__file__).resolve().parents[1]
    cli=[sys.executable,'-B','-m','streamlit','run','streamlit_app.py','--server.address=127.0.0.1',
          '--server.port='+str(porta),'--server.headless=true','--browser.gatherUsageStats=false']
    p=subprocess.Popen(cli,cwd=raiz)
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        limite=monotonic()+60
        while True:
            if p.poll() is not None:
                raise RuntimeError("Servidor finalizado prematuramente.")
            try:
                with op.open(base+'/_stcore/health',timeout=3) as r:
                    assert r.status==200 and r.read().strip()==b'ok'
                    print("Saúde do Streamlit · HTTP 200 · ok")
                break
            except OSError:
                if monotonic()>limite:raise
                sleep(.4)
        with op.open(base,timeout=5) as r:
            assert r.status==200 and b'<html' in r.read().lower()
        print("Página inicial · HTTP 200")
    finally:
        p.terminate()
        try:p.wait(timeout=8)
        except subprocess.TimeoutExpired:p.kill();p.wait()

if __name__=='__main__':
    verificar()
