"""Mapa do recorte em SQLite: textos permanecem no disco, lidos sob demanda."""

import json
import sqlite3
from collections.abc import Mapping
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def conectar(caminho, escrita=False):
    endereco = str(caminho) if escrita else Path(caminho).resolve().as_uri() + "?mode=ro&immutable=1"
    con = sqlite3.connect(endereco, uri=not escrita)
    try:
        con.execute("PRAGMA cache_size=-8192")  # 8 MiB de cache, não o corpus inteiro.
        con.execute("PRAGMA temp_store=FILE")
        yield con
    finally:
        con.close()


def criar_tabelas(con):
    con.executescript("""
        CREATE TABLE caminhos(sha TEXT NOT NULL, caminho TEXT NOT NULL, PRIMARY KEY(sha,caminho));
        CREATE TABLE vistos(sha TEXT PRIMARY KEY);
        CREATE TABLE registros(id TEXT PRIMARY KEY, sha TEXT NOT NULL, origem INTEGER NOT NULL,
            inicio INTEGER NOT NULL, texto TEXT NOT NULL, metadata TEXT NOT NULL,
            parte TEXT, posicao INTEGER);
        CREATE INDEX por_sha ON registros(sha,inicio,id);
        CREATE INDEX por_origem ON registros(origem);
        CREATE UNIQUE INDEX por_posicao ON registros(parte,posicao);
        CREATE TABLE resumo(chave TEXT PRIMARY KEY, valor TEXT NOT NULL);
    """)


def registro_da_linha(linha):
    return {"id": linha[0], "page_content": linha[1], "metadata": json.loads(linha[2])}


class RegistrosEmDisco(Mapping):
    def __init__(self, caminho, quantidade):
        self.caminho, self.quantidade = Path(caminho), quantidade

    def __len__(self):
        return self.quantidade

    def __getitem__(self, identificador):
        with conectar(self.caminho) as con:
            linha = con.execute("SELECT id,texto,metadata FROM registros WHERE id=?", (identificador,)).fetchone()
        if linha is None:
            raise KeyError(identificador)
        return registro_da_linha(linha)

    def __iter__(self):
        with conectar(self.caminho) as con:
            for (identificador,) in con.execute("SELECT id FROM registros ORDER BY id"):
                yield identificador

    def items(self):
        with conectar(self.caminho) as con:
            for linha in con.execute("SELECT id,texto,metadata FROM registros"):
                yield linha[0], registro_da_linha(linha)

    def values(self):
        for _, registro in self.items():
            yield registro

    def documento_presente(self, documento_id):
        with conectar(self.caminho) as con:
            return con.execute("SELECT 1 FROM registros WHERE sha=? LIMIT 1", (documento_id[4:],)).fetchone() is not None

    def vizinhos(self, hits):
        saida = {}
        with conectar(self.caminho) as con:
            for registro, _, _ in hits:
                saida[registro["id"]] = registro
                meta = registro["metadata"]
                sha, inicio = meta["sha_git_documento"], meta["inicio_trecho"]
                for sinal, ordem in (("<", "DESC"), (">", "ASC")):
                    sql = f"SELECT id,texto,metadata FROM registros WHERE sha=? AND inicio {sinal} ? ORDER BY inicio {ordem} LIMIT 1"
                    linha = con.execute(sql, (sha, inicio)).fetchone()
                    if linha:
                        saida[linha[0]] = registro_da_linha(linha)
        return saida


class PosicoesEmDisco(Mapping):
    def __init__(self, caminho):
        self.caminho = caminho

    def __iter__(self):
        with conectar(self.caminho) as con:
            yield from (r[0] for r in con.execute("SELECT DISTINCT parte FROM registros WHERE parte IS NOT NULL ORDER BY parte"))

    def __len__(self):
        with conectar(self.caminho) as con:
            return con.execute("SELECT COUNT(DISTINCT parte) FROM registros").fetchone()[0]

    def __getitem__(self, parte):
        with conectar(self.caminho) as con:
            resultado = {str(p): ident for p, ident in con.execute(
                "SELECT posicao,id FROM registros WHERE parte=?", (parte,))}
        if not resultado:
            raise KeyError(parte)
        return resultado
