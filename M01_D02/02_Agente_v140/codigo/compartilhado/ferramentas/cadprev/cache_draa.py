"""Guarda as leituras bem-sucedidas do DRAA anual civil da API CADPREV."""

import json
import os
import sqlite3
from calendar import monthrange
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from .comparacao_cadprev import guardar_quadro
from .consulta_draa import COMPONENTES, completo
from .datas_cadprev import datas_para_memoria

MESES_PARA_RECONSULTAR = 3


def caminho_banco():
    # Todas as versões do agente no Windows usam o mesmo arquivo. Os testes
    # podem apontar para um banco temporário sem tocar nos dados do usuário.
    padrao = (Path(r"C:\Estudos\Dados_Agente_Previdenciario") if os.name == "nt"
              else Path.home() / "Dados_Agente_Previdenciario")
    return Path(os.environ.get("CADPREV_SQLITE") or padrao / "cadprev.sqlite3")


def montar_registro(ente, api, base, fontes_regime, verificado_em, fontes_identificacao):
    """Prepara os dados para gravar depois de confirmar o RPPS na API."""
    planos = api["planos"]
    if (api["erro"] or api["aviso"] or base["erro"] or not api["envio"] or not completo(planos)
            or any(set(quadro) != set(COMPONENTES["Todas"]) for quadro in planos.values())):
        return None

    # A mesma precisão decimal da API é preservada em texto, inclusive o zero.
    # Guardamos dados e fontes. A resposta em português será montada a cada leitura.
    return {
        "ente": ente, "exercicio": api["exercicio"], "regime": "RPPS",
        "verificado_em": verificado_em.astimezone(timezone.utc).isoformat(),
        **guardar_quadro(api["envio"], planos), "base_ente": base,
        "fontes_identificacao": list(fontes_identificacao),
        "fontes_regime": list(fontes_regime), "fontes_custeio": list(api["fontes"]),
        "atualizacoes": datas_para_memoria(api["atualizacoes"]),
    }


def gravar(registro):
    # A chave preserva os envios distintos do mesmo exercício. Uma releitura
    # do mesmo envio substitui seus dados juntos, em uma única transação.
    caminho = caminho_banco()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(caminho)) as banco, banco:
        banco.execute("""CREATE TABLE IF NOT EXISTS draa_api (
            cnpj TEXT NOT NULL, exercicio INTEGER NOT NULL, envio TEXT NOT NULL,
            verificado_em TEXT NOT NULL, dados TEXT NOT NULL, revalidar_apos TEXT NOT NULL DEFAULT '',
            PRIMARY KEY (cnpj, exercicio, envio))""")
        banco.execute("""INSERT INTO draa_api (cnpj, exercicio, envio, verificado_em, dados)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (cnpj, exercicio, envio) DO UPDATE SET
                verificado_em = excluded.verificado_em, dados = excluded.dados
            WHERE excluded.verificado_em >= draa_api.verificado_em""",
            (registro["ente"]["cnpj"], registro["exercicio"], registro["envio"],
             registro["verificado_em"], json.dumps(registro, ensure_ascii=False)))


def ler(cnpj, exercicio):
    # Também devolve o último sucesso vencido. Assim podemos mostrar sua data
    # quando a API falha, sem usar automaticamente os percentuais antigos.
    caminho = caminho_banco()
    if not caminho.is_file():
        return None
    with closing(sqlite3.connect(caminho)) as banco:
        existe = banco.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='draa_api'").fetchone()
        if not existe:
            return None
        # A tentativa mais recente prevalece mesmo entre envios diferentes,
        # se dois processos concluírem suas consultas fora da ordem de início.
        linha = banco.execute("""SELECT dados, verificado_em > MAX(revalidar_apos) OVER ()
            FROM draa_api WHERE cnpj=? AND exercicio=?
            ORDER BY verificado_em DESC, envio DESC LIMIT 1""", (cnpj, exercicio)).fetchone()
    if linha:
        return {**json.loads(linha[0]), "reutilizar": bool(linha[1])}
    return None


def pedir_nova_leitura(cnpj, exercicio, inicio):
    """Conserva o último sucesso para diagnóstico após uma atualização inconclusiva."""
    with closing(sqlite3.connect(caminho_banco())) as banco, banco:
        banco.execute("""UPDATE draa_api SET revalidar_apos=MAX(revalidar_apos, ?)
            WHERE cnpj=? AND exercicio=?""",
            (inicio.astimezone(timezone.utc).isoformat(), cnpj, exercicio))


def proxima_consulta(verificado_em):
    # Conta meses no calendário do computador. Se o dia não existir no mês
    # de destino, usa seu último dia. O horário local da consulta é preservado.
    local = verificado_em.astimezone().replace(tzinfo=None)
    anos, mes_base_zero = divmod(local.month - 1 + MESES_PARA_RECONSULTAR, 12)
    ano, mes = local.year + anos, mes_base_zero + 1
    dia = min(local.day, monthrange(ano, mes)[1])
    return local.replace(year=ano, month=mes, day=dia).astimezone(timezone.utc)


def recente(registro, agora):
    leitura = datetime.fromisoformat(registro["verificado_em"])
    return registro.get("reutilizar", True) and leitura <= agora < proxima_consulta(leitura)


def planos_do_registro(registro, categoria):
    # Restaura os Decimal usados pelo formatador do agente. O filtro só atua
    # sobre a leitura e preserva os demais componentes no banco.
    return {plano: {c: {Decimal(v) for v in quadro[c]} for c in COMPONENTES[categoria]}
            for plano, quadro in registro["planos"].items()}
