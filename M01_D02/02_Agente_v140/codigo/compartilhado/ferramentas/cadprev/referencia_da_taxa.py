"""Confere citações na linha da taxa do envio civil. Preserva o assunto das outras citações."""

import csv
import re
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from langchain_core.messages import AIMessage
from compartilhado.saida_estruturada import RespostaPrevidenciaria

from ..consulta_base_normativa.leitura_pdfs_ct import normalizar, normalizar_titulo
from ..consulta_base_normativa.norma_identificada import atos_mencionados
from .consulta_draa import SITUACAO
from .datas_cadprev import datas_para_memoria, rodape_das_bases
from .leitura_csv_cadprev import PASTA, PORTAL, REFERENCIA, SEGREGACAO
from .linhas_custeio_csv import ARQUIVOS, colunas_csv
from .referencias_draa import TABELAS, ler_tabela_do_envio

MARCA = "conferencia_taxa_cadprev"
TAXA = "Taxa de Administração"
ARTIGO = re.compile(r"\bart(?:igo)?\.?\s*(\d+[a-z]?(?:-[a-z])?)", re.I)


def pedido_da_ferramenta(mensagens, nome):
    ultima = mensagens[-1]
    if isinstance(ultima, AIMessage) and len(ultima.tool_calls) == 1 and ultima.tool_calls[0]["name"] == nome:
        return ultima.response_metadata.get(MARCA)


def percentual(valor):
    try:
        numero = Decimal(str(valor).replace(",", "."))
        return numero if numero.is_finite() else None
    except InvalidOperation:
        return None


def referencia(tipo, numero, data, dispositivo):
    texto = str(numero or "").strip()
    if not re.fullmatch(r"\d+(?:\.\d{3})*(?:/\d{4})?", texto):
        return ""
    ano = re.search(r"\b(?:19|20)\d{2}\b", str(data))
    if "/" not in texto and ano:
        texto += "/" + ano.group()
    artigo = str(dispositivo or "").strip()
    return f"{tipo or 'Norma'} {texto}" + (f", {artigo}" if artigo and artigo.upper() != "NULL" else "")


def corresponde(ref, alvo):
    if not ref:
        return False
    if not alvo:
        return bool(atos_mencionados(ref))
    atos = atos_mencionados(alvo)
    artigos = set(ARTIGO.findall(normalizar_titulo(alvo)))
    return bool(atos) and atos == atos_mencionados(ref) and artigos <= set(ARTIGO.findall(normalizar_titulo(ref)))


def novo_resultado():
    return {"citacoes": {}, "observacoes": [], "fontes": [], "falhas": [], "datas": {}}


def anotar(resultado, plano, ref, alvo):
    if corresponde(ref, alvo):
        refs = resultado["citacoes"].setdefault(plano, [])
        if ref not in refs:
            refs.append(ref)
    elif ref:
        resultado["observacoes"].append(f"Plano {plano} — referência declarada para a taxa: {ref}. "
                                       "A identificação da referência solicitada ficou pendente.")


# Nó de ferramentas — Trecho 2.1 — Ler o custeio e as bases do mesmo envio na API
# Cada tabela é consultada para o CNPJ e o exercício do quadro. A verificação
# usa os registros daquele envio civil e compara a taxa de cada plano com o DRAA.
def conferir_api(escopo):
    ente, envio = escopo["ente"], datetime.fromisoformat(escopo["envio"])
    resultado, datas = novo_resultado(), {"api": set(), "dados": set()}
    planos = escopo["valores"]
    for tabela in ("DRAA_PLANO_CUSTEIO", *TABELAS):
        leitura = ler_tabela_do_envio(tabela, ente["cnpj"], escopo["ano"], envio, datas)
        if (tabela == "DRAA_PLANO_CUSTEIO" and escopo["origem_envio"] == "csv"
                and not leitura["erro"] and not leitura["por_plano"]):
            # Quando o quadro veio do CSV, o horário pode diferir em três horas.
            # A alternativa só é aceita se a taxa também coincidir em todos os planos.
            outro_envio = envio + timedelta(hours=3)
            alternativa = ler_tabela_do_envio(tabela, ente["cnpj"], escopo["ano"], outro_envio, datas)
            if alternativa["erro"]:
                resultado["falhas"].append(alternativa["erro"])
            elif all({percentual(r.get("vl_aliquota")) for r in alternativa["por_plano"].get(p, [])
                      if normalizar(str(r.get("tp_contribuicao", ""))) == normalizar(TAXA)} == {percentual(v)}
                     for p, v in planos.items()):
                envio, leitura = outro_envio, alternativa
                resultado["observacoes"].append("Envio da API conciliado com o CSV pela diferença de três horas "
                                               "e pela taxa em cada plano solicitado.")
        resultado["fontes"].extend("API CADPREV — " + url for url in leitura["fontes"])
        if leitura["erro"]:
            resultado["falhas"].append(leitura["erro"])
            continue
        # Nó de ferramentas — Trecho 2.2 — Identificar a que componente pertence a citação
        # Uma referência na tabela da base de cálculo é registrada com essa descrição.
        # Para vincular o ato à taxa, procura-se a rubrica e o percentual no plano de custeio.
        for plano, valor in planos.items():
            registros = leitura["por_plano"].get(plano, [])
            if tabela == "DRAA_PLANO_CUSTEIO" and not any(
                    normalizar(str(r.get("tp_contribuicao", ""))) == normalizar(TAXA) for r in registros):
                resultado["observacoes"].append(f"{tabela}, plano {plano}: sem linha da taxa para este envio.")
            for linha in registros:
                ref = referencia(linha.get("no_tipo_norma"), linha.get("nr_norma_fundamento"),
                                 linha.get("dt_norma_fundamento"), linha.get("te_dispositivo_norma"))
                if tabela != "DRAA_PLANO_CUSTEIO":
                    if ref:
                        resultado["observacoes"].append(f"{TABELAS[tabela]}, plano {plano}: {ref}.")
                    continue
                if normalizar(str(linha.get("tp_contribuicao", ""))) != normalizar(TAXA):
                    continue
                if percentual(linha.get("vl_aliquota")) != percentual(valor):
                    resultado["falhas"].append(f"Percentual da taxa divergente no plano {plano}.")
                else:
                    anotar(resultado, plano, ref, escopo["alvo"])
                    if not ref:
                        detalhe = ("campo de norma sem identificação legível" if "nr_norma_fundamento" in linha
                                   else "linha da taxa sem campo de número da norma")
                        resultado["observacoes"].append(f"{tabela}, plano {plano}: {detalhe}.")
    resultado["datas"] = datas_para_memoria(datas)
    return resultado


# Nó de ferramentas — Trecho 3.1 — Selecionar os registros do ente no arquivo CSV
# Os cabeçalhos variam entre os arquivos. Depois de reconhecer as colunas,
# a leitura confere CNPJ, UF, exercício e massa civil antes de aproveitar uma linha.
def conferir_arquivo(arquivo, escopo, resultado):
    ente = escopo["ente"]
    envio = datetime.fromisoformat(escopo["envio"])
    planos = {normalizar(p): p for p in escopo["pendentes"]}
    with (PASTA / arquivo).open(encoding="utf-8-sig", newline="") as entrada:
        leitor = csv.DictReader(entrada, delimiter=";")
        cab = leitor.fieldnames or []
        col = {normalizar(c): c for c in cab} if arquivo == SEGREGACAO else colunas_csv(cab)
        necessarias = {"cnpj", "uf", "exercicio", "tipo de massa"}
        if arquivo == SEGREGACAO:
            necessarias.update(("tipo da norma", "numero da norma", "data da norma", "dispositivo da norma"))
        if not necessarias <= col.keys():
            raise ValueError("cabeçalho incompleto")
        for linha in leitor:
            if linha[col["cnpj"]] != ente["cnpj"] or linha[col["exercicio"]] != str(escopo["ano"]):
                continue
            if linha[col["uf"]] != ente["uf"]:
                raise ValueError("UF divergente para o CNPJ consultado")
            if normalizar(linha[col["tipo de massa"]]) != "civil":
                continue
            ref = referencia(*(linha.get(col.get(k)) for k in (
                "tipo da norma", "numero da norma", "data da norma", "dispositivo da norma")))
            # Nó de ferramentas — Trecho 3.2 — Separar a norma da segregação e a citação da taxa
            # O arquivo de segregação descreve a divisão das massas. Nos arquivos
            # de custeio, a linha precisa corresponder ao plano pendente, à rubrica,
            # ao envio e ao percentual que o usuário está conferindo.
            if arquivo == SEGREGACAO:
                if ref:
                    resultado["observacoes"].append(f"Segregação de massa civil do exercício: {ref}.")
                continue
            plano = planos.get(normalizar(linha[col["plano"]]))
            if not plano or normalizar(linha[col["tipo contribuicao normal"]]) != normalizar(TAXA):
                continue
            if normalizar(linha[col["situacao do draa"]]) != normalizar(SITUACAO):
                continue
            instante = datetime.fromisoformat(linha[col["data de envio"]])
            # O recorte CSV também representa o envio três horas antes da API.
            # Usamos a convenção do projeto e exigimos o mesmo percentual da linha.
            if instante != envio and not (escopo["origem_envio"] == "api" and instante == envio - timedelta(hours=3)):
                continue
            if percentual(linha[col["aliquota"]]) != percentual(escopo["valores"][plano]):
                resultado["falhas"].append(f"{arquivo}: taxa divergente para o plano {plano}.")
                continue
            anotar(resultado, plano, ref, escopo["alvo"])
            if not ref:
                resultado["observacoes"].append(f"Plano {plano}: linha de custeio localizada sem citação da taxa.")


# Nó de ferramentas — Trecho 3.3 — Consolidar as leituras dos arquivos locais
# Para cada arquivo lido, o resultado guarda a fonte e a data do acervo. Uma
# falha de leitura entra nas limitações e os arquivos seguintes ainda são consultados.
def conferir_csv(escopo):
    resultado = novo_resultado()
    for arquivo in (*ARQUIVOS, SEGREGACAO):
        try:
            conferir_arquivo(arquivo, escopo, resultado)
        except (OSError, ValueError, csv.Error, TypeError) as erro:
            resultado["falhas"].append(f"Leitura inconclusiva de {arquivo}: {erro}")
        else:
            resultado["fontes"].append(f"CSV CADPREV — {arquivo} — referência {REFERENCIA:%d/%m/%Y} — {PORTAL}")
    return resultado


# Nó de ferramentas — Trecho 4 — Devolver ao nó model o texto e os dados da conferência
# O texto estruturado aparece no log. O segundo elemento da tupla vira o artifact
# da ToolMessage e permite ao nó model identificar os planos que ainda precisam de busca.
def retorno_da_conferencia(escopo, fonte):
    resultado = conferir_api(escopo) if fonte == "API" else conferir_csv(escopo)
    linhas = descrever_resultado(resultado, fonte, escopo["pendentes"])
    rodape = rodape_das_bases(fonte + " CADPREV", resultado["datas"] if fonte == "API" else None)
    turno = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
        resposta="\n".join([*linhas, rodape]), fontes=resultado["fontes"], limitacoes=resultado["falhas"])
    return turno.model_dump_json(), {"ente": escopo["ente"], "fontes": turno.fontes, MARCA: resultado}


def descrever_resultado(resultado, fonte, planos):
    linhas = []
    for plano in planos:
        refs = resultado["citacoes"].get(plano)
        if refs:
            situacao = "citação vinculada à taxa: " + " | ".join(refs)
        elif resultado["falhas"]:
            situacao = "verificação inconclusiva nas fontes consultadas"
        else:
            situacao = "citação da taxa solicitada não localizada nos registros consultados"
        linhas.append(f"{fonte} CADPREV, plano {plano} — {situacao}.")
    linhas.extend(dict.fromkeys(resultado["observacoes"]))
    return linhas
