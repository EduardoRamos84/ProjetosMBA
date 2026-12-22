"""Datas das fontes exibidas nas respostas do CADPREV."""

from datetime import date, datetime


# É a data do recorte distribuído com os CSVs, inclusive quando a pergunta usa só a API.
REFERENCIA_CSV = date(2026, 11, 6)


def datas_para_memoria(atualizacoes: dict) -> dict:
    """Transforma os conjuntos de datas da paginação em listas para o estado do grafo."""
    return {campo: sorted(atualizacoes.get(campo, ())) for campo in ("api", "dados")}


def descrever_data(valores, ausencia, referencia=None):
    datas = set()
    for valor in valores:
        try:
            data = datetime.strptime(valor, "%d/%m/%Y") if "/" in valor else datetime.fromisoformat(valor)
            datas.add(data.strftime("%d/%m/%Y"))
        except (ValueError, TypeError):
            return "inconclusiva (formato de data não reconhecido)"
    if len(datas) == 1:
        return datas.pop()
    if datas:
        return "inconclusiva (datas divergentes: " + ", ".join(sorted(datas)) + ")"
    if referencia:
        return f"{referencia} (última referência registrada no projeto para o CRP)"
    return ausencia


def rodape_das_bases(fonte, atualizacoes=None, *, referencias_crp=None, consulta_anterior=False):
    """Distingue a origem do resultado, a atualização de cada base e o dia da pergunta."""
    campos = {"api": "da API CADPREV", "dados": "dos dados da API CADPREV"}
    ausencia = "não informada pelo recurso"
    if atualizacoes is None or consulta_anterior:
        ausencia = "API não consultada neste pedido"
    elif not any(atualizacoes.values()) and not any((referencias_crp or {}).values()):
        # Um único aviso cobre a ausência das duas datas. Havendo data ou
        # referência para qualquer campo, os dois rótulos identificam a origem.
        del campos["dados"]
    linhas = [f"Fonte consultada: {fonte}."]
    for campo, titulo in campos.items():
        valores = (atualizacoes or {}).get(campo, [])
        texto = descrever_data(valores, ausencia, (referencias_crp or {}).get(campo))
        if consulta_anterior and valores:
            texto += " (informação da consulta anterior deste ente e recurso na sessão)"
        linhas.append(f"Data de atualização {titulo}: {texto}.")
    linhas.extend([
        f"Base CSV CADPREV — data de referência do acervo local: {REFERENCIA_CSV:%d/%m/%Y}.",
        f"Data da consulta: {date.today():%d/%m/%Y}.",
    ])
    return "\n".join(linhas)
