"""Executa os casos da revisão de024fba em uma cópia descartável da v140."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from ferramentas.retomada import preparar_temporario

RAIZ=Path(__file__).resolve().parents[1]


def executar():
    env={k:v for k,v in os.environ.items() if not k.upper().endswith(('_API_KEY','_TOKEN','_SECRET','_PASSWORD'))
         and not k.upper().startswith(('OPENAI_', 'SUPABASE_', 'LANGSMITH_', 'LANGCHAIN_', 'PREV_','PYTHONPATH'))}
    env.update(LANGSMITH_TRACING='false',LANGCHAIN_TRACING_V2='false',PYTHONUTF8='1')
    with TemporaryDirectory(prefix='rpps_teste_retomada_') as pasta:
        destino=Path(pasta)
        for nome in ('v140','v86','prompts','compartilhado'):
            shutil.copytree(RAIZ/nome,destino/nome,ignore=shutil.ignore_patterns('__pycache__','*.sqlite*','.env*'))
        (destino/'dados').mkdir()
        shutil.copyfile(RAIZ/'dados/acervo_faiss_nacional.json',destino/'dados/acervo_faiss_nacional.json')
        # O início comum agora verifica o preparador e os oito recortes do CADPREV.
        # Use apenas os dados da distribuição e mantenha a cópia temporária isolada.
        shutil.copyfile(RAIZ/'preparar_base.py',destino/'preparar_base.py')
        shutil.copyfile(RAIZ/'dados/arquivos.json',destino/'dados/arquivos.json')
        import json
        for nome in json.loads((destino/'dados/arquivos.json').read_text(encoding='utf8')):
            alvo=(destino/nome).resolve()
            if not alvo.is_relative_to(destino/'dados/cadprev') or alvo.suffix!='.csv':
                raise ValueError('Caminho cadastral inesperado')
            origem=RAIZ/nome
            alvo.parent.mkdir(parents=True,exist_ok=True)
            pacote = origem.parent/'custeio.xz'
            if pacote.is_file() and origem.name[:3] in ('23-', '24-', '25-'):
                if not (alvo.parent/pacote.name).is_file():
                    shutil.copyfile(pacote,alvo.parent/pacote.name)
            elif origem.with_suffix('.csv.zip').is_file():
                shutil.copyfile(origem.with_suffix('.csv.zip'),alvo.with_suffix('.csv.zip'))
            else:
                shutil.copyfile(origem,alvo)
        preparar_temporario(destino,com_testes=True)
        subprocess.run([sys.executable,'-B','-m','unittest','-v','v140.validacao.verificar_memoria_ente'],
                       cwd=destino,env=env,check=True)


if __name__=='__main__':
    executar()
