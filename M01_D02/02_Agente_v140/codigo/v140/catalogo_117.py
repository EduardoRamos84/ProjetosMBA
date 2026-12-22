"""Índice de localização de artigos federais do acervo d47e245. Leitura sem modificação."""
from hashlib import sha256

def localizar(base):
    relativo="dados/catalogo_federal.json.gz"
    for arq in (base/relativo,base.parent/"v116"/relativo):
        if arq.is_file() and sha256(arq.read_bytes()).hexdigest()=="4a2a6a78d70d4c453f7744820cc1b8b950246da24a1e49f5d0d349ac589a68b6":
            return arq
    raise FileNotFoundError("Confira a montagem do Drive e o índice federal original em v116/dados ou v140/dados.")
