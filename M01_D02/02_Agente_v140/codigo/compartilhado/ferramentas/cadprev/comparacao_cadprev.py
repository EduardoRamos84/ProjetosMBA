"""Confronta dois envios do DRAA sem misturar exercícios, percentuais ou planos."""

from datetime import datetime, timedelta
from decimal import Decimal

from .consulta_draa import apresentar_planos, completo


def guardar_quadro(envio, planos):
    # A memória do grafo recebe apenas texto, listas e dicionários.
    return {
        "envio": envio.isoformat() if envio else None,
        "planos": {p: {c: [str(v) if v is not None else None for v in valores]
                       for c, valores in quadro.items()} for p, quadro in planos.items()},
    }


def planos_guardados(quadro):
    return {p: {c: {Decimal(v) if v is not None else None for v in valores}
                for c, valores in componentes.items()} for p, componentes in quadro["planos"].items()}


def confrontar_envios(anterior, envio_csv, planos_csv):
    envio_api = datetime.fromisoformat(anterior["envio"]) if anterior["envio"] else None
    planos = planos_guardados(anterior)
    if not planos or not planos_csv:
        return planos, [], ["Uma das fontes não forneceu um quadro de custeio para confrontar."]

    # Alguns envios aparecem com três horas de diferença. Nesse caso exigimos
    # também pelo menos um componente comum, com valor único e igual nas fontes.
    divergencias, lacunas = [], []
    tem_valor_comum = False
    for plano, quadro in planos_csv.items():
        for componente, valores in quadro.items():
            api = planos.get(plano, {}).get(componente, set()) - {None}
            csv = valores - {None}
            if api and csv:
                tem_valor_comum = True
                if api != csv or len(api) != 1:
                    divergencias.append(f"{plano} — {componente}")
            elif not api and len(csv) == 1 and None not in valores:
                lacunas.append((plano, componente, valores))

    mesmo_envio = envio_api is not None and envio_api == envio_csv
    if envio_api and envio_csv == envio_api - timedelta(hours=3):
        mesmo_envio = tem_valor_comum and not divergencias
    avisos = []
    if not mesmo_envio:
        avisos.append("Correspondência entre os envios não confirmada.")
    if divergencias:
        avisos.append("Valores divergentes em: " + ", ".join(divergencias) + ".")
    return planos, lacunas, avisos


def preencher_lacunas(planos, planos_csv, lacunas):
    for plano, componente, valores in lacunas:
        if plano not in planos:
            planos[plano] = {c: set() for c in planos_csv[plano]}
        planos[plano][componente] = valores


def conferir_draa(anterior, envio_csv, planos_csv, categoria, comparar):
    planos, lacunas, avisos = confrontar_envios(anterior, envio_csv, planos_csv)
    if not planos or not planos_csv:
        return [], avisos
    if comparar:
        if not avisos and completo(planos) and planos == planos_csv:
            return ["Os percentuais declarados coincidem nos planos e componentes consultados."], []
        cobertura_api = {(p, c) for p, q in planos.items() for c, v in q.items() if v - {None}}
        cobertura_csv = {(p, c) for p, q in planos_csv.items() for c, v in q.items() if v - {None}}
        if cobertura_api != cobertura_csv:
            avisos.append("A cobertura de planos ou componentes difere entre os quadros apresentados.")
        return [], avisos
    if avisos or not lacunas:
        return [], avisos

    # Mantemos os percentuais da API. Só preenchemos componentes vazios com
    # valor único do mesmo envio; o usuário consegue ver quais vieram do CSV.
    preencher_lacunas(planos, planos_csv, lacunas)
    avisos.extend(f"Componente obtido no CSV: {plano} — {componente}." for plano, componente, _ in lacunas)
    envio_api = datetime.fromisoformat(anterior["envio"])
    resultado = [f"Quadro complementado para o envio da API de {envio_api:%d/%m/%Y %H:%M:%S}."]
    for plano, quadro in planos.items():
        resultado.extend(apresentar_planos({plano: quadro}, categoria))
    return resultado, avisos
