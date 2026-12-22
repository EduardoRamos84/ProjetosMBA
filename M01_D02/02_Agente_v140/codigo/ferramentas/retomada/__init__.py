"""Usa as mesmas fontes do Colab e verifica a cópia isolada do serviço."""
from pathlib import Path
from hashlib import sha256
from shutil import copyfile

REVISAO='de024fba19f5f5f6e65201dad607dbf3bbe5b2e2'
PASTA=Path(__file__).resolve().parent
ORIGEM=PASTA.parents[1]
NOMES=('compartilhado/ferramentas/identificacao_municipio/identificar_municipio.py',
       'v140/componentes/decisoes.py','v140/contexto_35.py','v140/validacao/verificar_memoria_ente.py')


def conferir():
    itens=(PASTA/'arquivos.sha256').read_text(encoding='utf8').splitlines()
    if len(itens)!=len(NOMES):
        raise ValueError('Manifesto de memória incompleto.')
    for nome,linha in zip(NOMES,itens):
        soma,arq=linha.split('  ',1)
        if arq!=nome or sha256((ORIGEM/nome).read_bytes()).hexdigest()!=soma:
            raise ValueError('Módulo de memória divergente. Extraia novamente o ZIP da entrega v140.')
    return len(NOMES)


def preparar_temporario(destino,com_testes=False):
    raiz=Path(destino).resolve()
    if raiz.is_relative_to(ORIGEM) or not (raiz/'v140/contexto_35.py').is_file():
        raise ValueError('A montagem requer uma cópia temporária separada.')
    conferir()
    for nome in NOMES:
        if 'validacao/' not in nome or com_testes:
            arquivo=raiz/nome
            if not arquivo.resolve().is_relative_to(raiz):
                raise ValueError('Destino inesperado para o módulo de memória.')
            copyfile(ORIGEM/nome,arquivo)
            if arquivo.read_bytes() != (ORIGEM/nome).read_bytes():
                raise ValueError("Falha na montagem da memória.")
    modulo = raiz/"v140/componentes/cooperacao.py"
    if not modulo.resolve().is_relative_to(raiz) or modulo.read_bytes() != (ORIGEM/"v140/componentes/cooperacao.py").read_bytes():
        raise ValueError("Serviço e revisão humana usam versões diferentes.")
