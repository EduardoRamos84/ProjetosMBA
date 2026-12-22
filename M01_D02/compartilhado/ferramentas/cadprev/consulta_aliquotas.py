"""Lê as alíquotas do CADPREV e seleciona os registros por categoria, data e plano."""

import json
import re
from datetime import date, datetime
from decimal import Decimal
from http.client import HTTPException
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen


URL_ALIQUOTAS = "https://apicadprev.trabalho.gov.br/RPPS_ALIQUOTA"
TAMANHO_PAGINA = 100
CATEGORIAS = ("Ente", "Ativos", "Aposentados", "Pensionistas")


def ler_paginas(
    cnpj: str, urls: list[str], atualizacoes: dict[str, set[str]],
    *, url_base: str | None = None, exercicio: int | None = None,
) -> list[dict]:
    """Lê o recurso histórico por padrão. Os recursos anuais recebem também o exercício."""
    # O parâmetro da API usa os 14 dígitos. A entrada do terminal também aceita a máscara.
    cnpj = cnpj.strip()
    if not re.fullmatch(r"[0-9]{14}|[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2}", cnpj):
        raise ValueError("Informe os 14 dígitos do CNPJ, com ou sem a máscara usual.")
    cnpj = re.sub(r"[./-]", "", cnpj)

    registros = []
    paginas_vistas = set()
    while True:
        # O offset indica quantos registros já foram lidos. A URL fica no log
        # antes da requisição para identificar a página mesmo se ela falhar.
        offset = len(registros)
        parametros = {"nr_cnpj_entidade": cnpj, "limit": TAMANHO_PAGINA, "offset": offset}
        if exercicio is not None:
            parametros["dt_exercicio"] = exercicio
        url = f"{url_base or URL_ALIQUOTAS}?{urlencode(parametros)}"
        urls.append(url)
        with urlopen(url, timeout=45) as resposta:
            corpo = json.load(resposta)

        # Uma lista vazia é um resultado possível quando o serviço confirma a consulta.
        if not isinstance(corpo, dict) or corpo.get("success") is not True:
            raise ValueError("A API não confirmou o sucesso da consulta.")
        pagina = corpo.get("data")
        if not isinstance(pagina, list) or len(pagina) > TAMANHO_PAGINA:
            raise ValueError("A lista de registros recebida é inválida.")
        paginacao = {"offset": offset, "limit": TAMANHO_PAGINA, "count": len(pagina)}
        for campo, esperado in paginacao.items():
            if campo in corpo and str(corpo[campo]) != str(esperado):
                raise ValueError(f"O valor de {campo} diverge da página esperada.")

        # Conferimos a identidade de cada registro antes de juntá-lo aos do mesmo ente.
        for registro in pagina:
            if not isinstance(registro, dict):
                raise ValueError("A API devolveu um registro inválido.")
            identificador = str(registro.get("nr_cnpj_entidade", ""))
            if not re.fullmatch(r"[0-9]{1,14}", identificador) or identificador.zfill(14) != cnpj:
                raise ValueError("A API devolveu um registro sem o CNPJ solicitado.")
            if exercicio is not None and str(registro.get("dt_exercicio")) != str(exercicio):
                raise ValueError("A API devolveu um registro sem o exercício solicitado.")

        # Uma página cheia exige outra requisição. Se a API repetir o conteúdo
        # com outro offset, encerramos a consulta para evitar contar os dados duas vezes.
        assinatura = tuple(sorted(json.dumps(item, sort_keys=True) for item in pagina))
        if assinatura in paginas_vistas:
            raise ValueError("A API repetiu uma página. A leitura ficou incompleta.")
        paginas_vistas.add(assinatura)
        registros.extend(pagina)
        for tipo in ("api", "dados"):
            for prefixo in ("data_atualizacao_", "dt_atualizacao_"):
                valor = corpo.get(prefixo + tipo)
                if valor:
                    atualizacoes[tipo].add(str(valor))
        if len(pagina) < TAMANHO_PAGINA:
            break
        sleep(1.05)

    return registros


def descrever_atualizacoes(atualizacoes: dict[str, set[str]]) -> list[str]:
    linhas = []
    for tipo, titulo in (("api", "da API"), ("dados", "dos dados")):
        datas = sorted(atualizacoes[tipo])
        texto = ", ".join(datas) if datas else "não informada neste recurso"
        if len(datas) > 1:
            texto = "datas divergentes entre páginas: " + texto
        linhas.append(f"Data de atualização {titulo}: {texto}.")
    return linhas


def ler_aliquotas(cnpj: str, log: list[str]) -> list[dict]:
    # O teste do terminal e a ferramenta do agente usam o mesmo leitor de páginas.
    urls = []
    atualizacoes = {"api": set(), "dados": set()}
    try:
        registros = ler_paginas(cnpj, urls, atualizacoes)
    finally:
        log.extend(f"URL consultada: {url}" for url in urls)
    log.extend(descrever_atualizacoes(atualizacoes))
    return registros


def ler_data(valor: str) -> date:
    # A vigência é comparada pelo dia civil. O horário recebido do CADPREV
    # não muda o dia de início ou fim do período.
    try:
        if "/" in valor:
            return datetime.strptime(valor, "%d/%m/%Y").date()
        return datetime.fromisoformat(valor).date()
    except ValueError:
        raise ValueError(f"Data inválida: {valor!r}. Use DD/MM/AAAA ou AAAA-MM-DD.") from None


def normalizar_categoria(valor: str) -> str:
    categoria = valor.strip().capitalize()
    if categoria not in CATEGORIAS:
        raise ValueError("Categoria inválida. Escolha " + ", ".join(CATEGORIAS) + ".")
    return categoria


def selecionar_aliquotas(
    registros: list[dict], categoria: str, data_consulta: date
) -> tuple[dict[str, list[int]], list[str]]:
    """Devolve os números dos registros selecionados por plano e os avisos da leitura."""
    por_plano: dict[str, list[int]] = {}
    avisos = []
    categoria = normalizar_categoria(categoria)

    for numero, registro in enumerate(registros, start=1):
        # Cada plano encontrado no ente ganha uma lista. Uma lista vazia permite
        # mostrar que o plano existe mesmo sem alíquota dessa categoria na data.
        plano = str(registro.get("ds_plano_segregacao") or "").strip() or "Plano não informado"
        candidatos = por_plano.setdefault(plano, [])
        sujeito = str(registro.get("no_sujeito_passivo") or "").strip()
        if sujeito.casefold() != categoria.casefold():
            continue

        # Fim explicitamente em branco deixa o período aberto. Um campo ausente,
        # uma data ilegível ou um período invertido ficam identificados no TXT.
        try:
            inicio = ler_data(str(registro["dt_inicio_vigencia"]).strip())
            fim_bruto = registro["dt_fim_vigencia"]
            fim_texto = "" if fim_bruto is None else str(fim_bruto).strip()
            fim = ler_data(fim_texto) if fim_texto else None
        except (KeyError, ValueError):
            avisos.append(f"Registro {numero} ({plano}) excluído: data ausente ou inválida.")
            continue
        if fim is not None and fim < inicio:
            avisos.append(
                f"Registro {numero} ({plano}) excluído: fim {fim:%d/%m/%Y} "
                f"anterior ao início {inicio:%d/%m/%Y}."
            )
            continue

        # As duas pontas do intervalo contam. Um registro hoje marcado como
        # NÃO VIGENTE ainda pode responder a uma pergunta sobre uma data passada.
        if inicio <= data_consulta and (fim is None or data_consulta <= fim):
            candidatos.append(numero)
    return por_plano, avisos


def descrever_selecao(
    registros: list[dict], por_plano: dict[str, list[int]], *, mostrar_periodo: bool = False
) -> list[str]:
    linhas = ["Resultado por plano:"]
    if not por_plano:
        return linhas + ["O CADPREV não retornou registros para este CNPJ."]

    # Mostramos todos os registros que cobrem a data. Se dois períodos se
    # sobrepõem, o TXT permite conferir ambos antes de escolher uma alíquota.
    for plano, numeros in por_plano.items():
        if not numeros:
            linhas.append(f"{plano} — sem registro válido para a categoria e a data.")
            continue
        linhas.append(plano)
        if len(numeros) > 1:
            linhas.append("  Há períodos sobrepostos. A seleção de uma única alíquota é inconclusiva.")
        for numero in numeros:
            registro = registros[numero - 1]
            valor = str(registro.get("vl_aliquota", "")).strip()
            if re.fullmatch(r"[0-9]+(?:[.,][0-9]+)?", valor):
                percentual = valor.replace(".", ",") + "%"
            else:
                percentual = "percentual ausente ou inválido"
            linha = f"  Registro {numero} — {percentual}"
            if mostrar_periodo:
                inicio = ler_data(str(registro["dt_inicio_vigencia"]).strip())
                fim = str(registro["dt_fim_vigencia"] or "").strip()
                termino = f"até {ler_data(fim):%d/%m/%Y}" if fim else "sem fim cadastrado"
                linha += f" (início {inicio:%d/%m/%Y}, {termino})"
            linhas.append(linha)
    return linhas


def percentuais_do_dia(registros, por_plano):
    """Guarda os percentuais selecionados por plano para conferir API e CSV."""
    valores = {}
    for plano, indices in por_plano.items():
        encontrados = []
        for numero in indices:
            texto = str(registros[numero - 1].get("vl_aliquota", "")).strip().replace(",", ".")
            if re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", texto):
                encontrados.append(format(Decimal(texto).normalize(), "f"))
            else:
                encontrados.append(None)
        valores[plano] = encontrados
    return valores


def descrever_registros(registros: list[dict]) -> list[str]:
    if not registros:
        return ["Registros encontrados: 0", "O CADPREV não retornou registros para este CNPJ."]

    # A legenda mostra quais campos apareceram em pelo menos um registro da consulta.
    # Os registros completos abaixo preservam os valores e os campos adicionais da API.
    campos = set()
    for registro in registros:
        campos.update(registro)
    linhas = [f"Registros encontrados: {len(registros)}", "Campos para leitura:"]
    for rotulo, campo in (
        ("Categoria", "no_sujeito_passivo"),
        ("Plano", "ds_plano_segregacao"),
        ("Percentual", "vl_aliquota"),
        ("Início da vigência", "dt_inicio_vigencia"),
        ("Fim da vigência", "dt_fim_vigencia"),
        ("Situação cadastrada", "id_vigente"),
    ):
        descricao = campo if campo in campos else f"{campo} (ausente neste retorno)"
        linhas.append(f"  {rotulo}: {descricao}")
    for numero, registro in enumerate(registros, start=1):
        linhas.extend([f"\nRegistro {numero}", json.dumps(registro, ensure_ascii=False, indent=2)])
    return linhas


def consultar_aliquotas(cadastro: dict, categoria: str, data_referencia: str) -> tuple[str, dict]:
    """Usa o CNPJ confirmado e entrega ao grafo a seleção e as fontes deste turno."""
    # O script isolado continua executável apenas com a biblioteca padrão.
    from compartilhado.saida_estruturada import RespostaPrevidenciaria
    from .datas_cadprev import datas_para_memoria, rodape_das_bases

    ente = cadastro["ente"]
    cnpj = ente["cnpj"]
    fontes = [f for f in cadastro["fontes"] if not f.startswith("API CADPREV — ")]
    identificacao = f"{ente['municipio']}/{ente['uf']} · CNPJ {cnpj}"
    cat = categoria.strip()
    referencia = data_referencia.strip()

    # Quando falta um filtro, devolvemos a pergunta antes de acessar o CADPREV.
    try:
        if not cat or not referencia:
            faltam = []
            if not cat:
                faltam.append("a categoria (Ente, Ativos, Aposentados ou Pensionistas)")
            if not referencia:
                faltam.append("a data de referência da alíquota")
            raise ValueError("Informe " + " e ".join(faltam) + ".")
        categoria = normalizar_categoria("Ente" if cat.casefold() == "patronal" else cat)
        dia = date.today() if referencia.casefold() == "hoje" else ler_data(referencia)
    except ValueError as erro:
        turno = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
                                       resposta=f"{identificacao}\n{erro}", fontes=fontes, limitacoes=[])
        return turno.model_dump_json(), {"ente": ente, "opcoes": [], "fontes": fontes}

    # A seleção é a mesma do teste isolado. A lista de fontes guarda inclusive
    # a URL da última tentativa se a leitura falhar em uma página intermediária.
    valores = {}
    urls = []
    atualizacoes = {"api": set(), "dados": set()}
    try:
        registros = ler_paginas(cnpj, urls, atualizacoes)
        if any(r.get("sg_uf") != ente["uf"] for r in registros):
            raise ValueError("A UF de um registro diverge da identificação do ente.")
        por_plano, limitacoes = selecionar_aliquotas(registros, categoria, dia)
        resultado = descrever_selecao(registros, por_plano, mostrar_periodo=True)
        # Uma chamada HTTP bem-sucedida ainda pode ter plano vazio, períodos
        # sobrepostos ou um campo de alíquota inválido.
        valores = percentuais_do_dia(registros, por_plano)
    except (OSError, HTTPException, ValueError) as erro:
        resultado = ["Consulta inconclusiva. Não foi possível confirmar as alíquotas."]
        limitacoes = [f"API CADPREV: {erro}"]

    fontes.extend(f"API CADPREV — {url}" for url in urls)
    rodape = rodape_das_bases("API CADPREV (RPPS_ALIQUOTA)", atualizacoes)
    linhas = [identificacao, f"Categoria: {categoria}. Data de referência: {dia:%d/%m/%Y}.",
              *resultado, rodape]
    turno = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
                                   resposta="\n".join(linhas), fontes=fontes, limitacoes=limitacoes)
    apoio = {"ente": ente, "opcoes": [], "fontes": fontes, "rodape_cadprev": rodape,
             "percentuais_dia": valores, "datas_api": datas_para_memoria(atualizacoes),
             "consulta_dia": {"ente": "", "uf": "", "categoria": categoria, "exercicio": 0,
                              "data_referencia": dia.isoformat()}}
    if not valores or any(len(v) != 1 or None in v for v in valores.values()):
        apoio["proxima_csv"] = apoio["consulta_dia"]
    return turno.model_dump_json(), apoio


if __name__ == "__main__":
    # O CNPJ identifica o ente na API. A categoria e a data são filtros locais.
    cnpj = input("Informe o CNPJ do ente: ").strip()
    categoria = input("Categoria (Ente, Ativos, Aposentados ou Pensionistas): ").strip().capitalize()
    data_digitada = input("Data da vigência (DD/MM/AAAA ou AAAA-MM-DD): ").strip()
    agora = datetime.now().astimezone()
    pasta_logs = Path(__file__).resolve().parents[2] / "logs"
    pasta_logs.mkdir(exist_ok=True)
    caminho = pasta_logs / f"consulta_aliquotas_{agora:%Y-%m-%d_%H-%M-%S_%f}.txt"
    linhas = [
        f"Log: {caminho}",
        f"Data da consulta: {agora.isoformat(timespec='seconds')}",
        f"CNPJ informado: {cnpj}",
        f"Categoria: {categoria}",
        f"Data de referência da vigência: {data_digitada}",
        "Fonte consultada: API CADPREV (RPPS_ALIQUOTA).",
    ]

    # Só aplicamos o filtro depois de ler todas as páginas. O terminal mostra
    # a seleção e o TXT também guarda os registros originais na mesma numeração.
    detalhes = []
    codigo_saida = 1
    try:
        data_consulta = ler_data(data_digitada)
        categoria = normalizar_categoria(categoria)
        registros = ler_aliquotas(cnpj, linhas)
        por_plano, avisos = selecionar_aliquotas(registros, categoria, data_consulta)
    except HTTPError as erro:
        linhas.append(f"Consulta inconclusiva. A API respondeu HTTP {erro.code}.")
    except (OSError, HTTPException, ValueError) as erro:
        linhas.append(f"Consulta inconclusiva. {erro}")
    else:
        linhas.extend(descrever_selecao(registros, por_plano))
        if avisos:
            linhas.extend(["Avisos sobre os períodos da categoria:", *avisos])
        detalhes = descrever_registros(registros)
        codigo_saida = 0

    caminho.write_text("\n".join(linhas + detalhes) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    raise SystemExit(codigo_saida)
