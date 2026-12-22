"""Verifica as memórias sem usar a preferência pessoal. Atalho compatível com o anterior."""
from pathlib import Path
import sys
import os
import subprocess
import tempfile

PASTA=Path(__file__).resolve().parent


def conferir():
    # Neste processo a base de preferências aponta apenas para o diretório de ensaio.
    with tempfile.TemporaryDirectory(prefix='rpps_validacao_') as t:
        os.environ['LOCALAPPDATA']=t
        from ferramentas import memoria as m
        from ferramentas.retomada import conferir as conferir_retomada
        conferir_retomada()
        from agente import Conversa
        from ferramentas.cadastro import indice
        if Path(m.__file__).resolve().parent.parent != PASTA:
            raise RuntimeError("A memória carregada pertence a outra instalação.")
        if Path(sys.modules[Conversa.__module__].__file__).resolve().parent != PASTA:
            raise RuntimeError("O agente pertence a outra instalação.")
        if 'v140 · Final' not in (PASTA/'ferramentas/visual.py').read_text(encoding='utf-8'):
            raise RuntimeError("A tela da versão nova não foi encontrada. Extraia a pasta completa.")
        alvo=next(itens[0] for nome,itens in indice().items() if len(itens)==1 and len(nome)>6 and itens[0]['uf']!='DF')
        c=m.resolver("Qual o regime de "+m.rotulo(alvo)+"?",{},{})
        d=m.resolver("E a contribuição patronal em 2026?",c.memoria,{})
        if d.origem!=m.SESSAO or m.rotulo(alvo) not in d.consulta:
            raise RuntimeError("A memória de sessão não passou na conferência.")
        h=m.resolver("E de Valenca?",d.memoria,{})
        i=m.resolver("RJ",{}, {},h.escolha)
        if not h.escolha or i.origem!=m.CONFIRMADA or "Valença/RJ" not in i.consulta or "2026" not in i.consulta or "patronal" not in i.consulta:
            raise RuntimeError("Falha ao retomar o assunto após a escolha da UF.")
        f=m.resolver("Qual o valor da alíquota da taxa de administração?",d.memoria,{})
        g=m.resolver("Qual era o ente federativo que estávamos analisando?",f.memoria,{})
        if not g.recordar or g.memoria.get('ano')!=2026 or m.rotulo(g.memoria['alvo'])!=m.rotulo(alvo):
            raise RuntimeError("Falha ao reter o ente depois de uma pergunta sobre a conversa.")
        m.salvar(g.memoria)
        e=m.resolver("Qual é o CNPJ desse município?",{},m.ler())
        if e.origem!=m.LONGA or m.rotulo(alvo) not in e.consulta:
            raise RuntimeError("Falha na recuperação do SQLite de ensaio.")
        print('OK · memória da sessão, confirmação da UF e leitura de outra conversa em SQLite. Ensaio sem APIs.',flush=True)


if __name__=='__main__':
    try:
        os.chdir(PASTA)
        sys.path.insert(0,str(PASTA))
        if '--conferir' in sys.argv[1:]:
            conferir()
        else:
            from iniciar import main
            codigo=main()
            if codigo:
                raise RuntimeError('O iniciador retornou o código '+str(codigo))
    except KeyboardInterrupt:
        print("Aplicação encerrada.")
    except (ImportError,RuntimeError,OSError,subprocess.CalledProcessError) as exc:
        print("Não foi possível iniciar a apresentação.",exc,flush=True)
        if '--conferir' not in sys.argv[1:] and sys.stdin.isatty():
            input("Pressione Enter para fechar.")
        sys.exit(1)
