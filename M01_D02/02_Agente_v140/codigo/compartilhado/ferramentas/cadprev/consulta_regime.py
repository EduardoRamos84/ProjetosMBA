"""Leitura do histórico pelo CNPJ e apresentação dos períodos e atos cadastrados."""

import json
import re
from datetime import date, datetime
from http.client import HTTPException
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen


URL_HISTORICO = "https://apicadprev.trabalho.gov.br/RPPS_REGIME_PREVIDENCIARIO"
TAMANHO_PAGINA = 100


def ler_historico(cnpj: str, *, atualizacoes: dict[str, set[str]] | None = None) -> tuple[list[dict], list[str]]:
    """Devolve os registros originais e as URLs consultadas, na ordem da leitura."""
    cnpj = cnpj.strip()
    if not re.fullmatch(r"[0-9]{14}|[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2}", cnpj):
        raise ValueError("Informe os 14 dígitos do CNPJ, com ou sem a máscara usual.")
    cnpj = re.sub(r"[./-]", "", cnpj)
    registros = []
    fontes = []
    paginas_vistas = set()

    while True:
        offset = len(registros)
        parametros = {"nr_cnpj_entidade": cnpj, "limit": TAMANHO_PAGINA, "offset": offset}
        url = f"{URL_HISTORICO}?{urlencode(parametros)}"
        with urlopen(url, timeout=45) as resposta:
            corpo = json.load(resposta)

        if not isinstance(corpo, dict) or corpo.get("success") is not True:
            raise ValueError("A API não confirmou o sucesso da consulta.")
        if atualizacoes is not None:
            for campo in ("api", "dados"):
                for prefixo in ("data_atualizacao_", "dt_atualizacao_"):
                    valor = corpo.get(prefixo + campo)
                    if valor:
                        atualizacoes[campo].add(str(valor))
        pagina = corpo.get("data")
        if not isinstance(pagina, list) or len(pagina) > TAMANHO_PAGINA:
            raise ValueError("A API devolveu uma lista de registros inválida.")
        if (str(corpo.get("offset", offset)) != str(offset)
                or str(corpo.get("limit", TAMANHO_PAGINA)) != str(TAMANHO_PAGINA)):
            raise ValueError("A paginação devolvida pela API diverge da solicitada.")
        for registro in pagina:
            identificador = str(registro.get("nr_cnpj_entidade", "")) if isinstance(registro, dict) else ""
            if not identificador.isdigit() or identificador.zfill(14) != cnpj:
                raise ValueError("A API devolveu um registro sem o CNPJ solicitado.")

        conteudo = json.dumps(pagina, sort_keys=True)
        if conteudo in paginas_vistas:
            raise ValueError("A API repetiu uma página. A recuperação está incompleta.")
        paginas_vistas.add(conteudo)
        fontes.append(url)
        registros.extend(pagina)
        if len(pagina) < TAMANHO_PAGINA:
            return registros, fontes
        sleep(1.05)


def data_cadastrada(valor: str | None) -> date | None:
    """Lê somente a data civil registrada pelo serviço."""
    if not valor:
        return None
    texto = str(valor).strip()[:10]
    if "/" in texto:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    return date.fromisoformat(texto)


def descrever_historico(registros: list[dict]) -> tuple[str, str]:
    """Agrupa os atos por início, fim e regime, preservando cada vínculo do cadastro."""
    if not registros:
        return "A esclarecer", "Nenhum registro de histórico localizado para este CNPJ."
    periodos = {}
    regimes = set()
    for registro in registros:
        regime = str(registro.get("tp_regime") or "Regime não informado").strip()
        sigla = regime.upper().split(" ", 1)[0]
        if sigla in {"RPPS", "RGPS"}:
            regimes.add(sigla)
        inicio = data_cadastrada(registro.get("dt_inicio"))
        fim = data_cadastrada(registro.get("dt_fim"))
        tipo = registro.get("no_tipo_legislacao") or "Ato de tipo não informado"
        numero = registro.get("nr_legislacao") or "não informado"
        data_ato = data_cadastrada(registro.get("dt_legislacao"))
        vinculo = registro.get("tp_vinculo_legislacao") or "vínculo não informado"
        data_texto = data_ato.strftime("%d/%m/%Y") if data_ato else "data não informada"
        ato = f"  • {tipo} nº {numero} ({data_texto}) — {vinculo}"
        periodos.setdefault((inicio, fim, regime), []).append(ato)

    linhas = [f"Registros encontrados: {len(registros)}. Períodos cadastrados: {len(periodos)}."]
    for inicio, fim, regime in sorted(periodos, key=lambda p: (p[0] or date.max, p[1] or date.max, p[2])):
        de = inicio.strftime("%d/%m/%Y") if inicio else "início não informado"
        periodo = f"{de} a {fim:%d/%m/%Y}" if fim else f"{de} — sem data final cadastrada"
        linhas.append(f"{periodo} — {regime}")
        linhas.extend(periodos[inicio, fim, regime])
    classificacao = " e ".join(sorted(regimes)) or "A esclarecer"
    return classificacao, "\n".join(linhas)


def consultar_regime(cadastro: dict) -> tuple[str, dict]:
    """Produz os cinco campos que o agente apresenta diretamente ao usuário."""
    # O teste isolado ao fim do arquivo usa apenas a biblioteca padrão.
    from compartilhado.saida_estruturada import RespostaPrevidenciaria
    from .datas_cadprev import rodape_das_bases

    ente = cadastro["ente"]
    cnpj = ente["cnpj"]
    fontes = [f for f in cadastro["fontes"] if not f.startswith("API CADPREV — ")]
    atualizacoes = {"api": set(), "dados": set()}
    regime = "A esclarecer"
    limitacoes = []
    try:
        registros, urls = ler_historico(cnpj, atualizacoes=atualizacoes)
        fontes.extend(f"API CADPREV — {url}" for url in urls)
        if any(r.get("sg_uf") != ente["uf"] for r in registros):
            raise ValueError("A UF de um registro diverge da identificação do ente.")
        regime, resultado = descrever_historico(registros)
        if registros:
            limitacoes.append("Os atos reproduzem referências do cadastro. A vigência jurídica requer conferência das normas.")
    except (OSError, HTTPException, ValueError) as erro:
        resultado = "Consulta inconclusiva. Não foi possível confirmar o histórico."
        limitacoes.append(f"API CADPREV: {erro}")
        if not any(f.startswith("API CADPREV — ") for f in fontes):
            fontes.append(f"API CADPREV — {URL_HISTORICO}?nr_cnpj_entidade={cnpj}&limit={TAMANHO_PAGINA}&offset=0")

    rodape = rodape_das_bases("API CADPREV (RPPS_REGIME_PREVIDENCIARIO)", atualizacoes)
    identificacao = f"{ente['municipio']}/{ente['uf']} · CNPJ {cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    turno = RespostaPrevidenciaria(regime=regime, assunto="Histórico do regime previdenciário",
                                   resposta=f"{identificacao}\n{resultado}\n{rodape}",
                                   fontes=fontes, limitacoes=limitacoes)
    return turno.model_dump_json(), {**cadastro, "fontes": fontes, "rodape_cadprev": rodape}


if __name__ == "__main__":
    cnpj = input("Informe o CNPJ do ente: ").strip()
    agora = datetime.now().astimezone()
    pasta_logs = Path(__file__).resolve().parents[2] / "logs"
    pasta_logs.mkdir(exist_ok=True)
    caminho = pasta_logs / f"consulta_regime_{agora:%Y-%m-%d_%H-%M-%S_%f}.txt"
    linhas = [f"Log: {caminho}", f"Consulta em: {agora.isoformat(timespec='seconds')}",
              f"CNPJ informado: {cnpj}", f"Recurso CADPREV: {URL_HISTORICO}"]
    codigo_saida = 1
    try:
        registros, fontes = ler_historico(cnpj)
    except HTTPError as erro:
        linhas.append(f"Consulta inconclusiva. A API respondeu HTTP {erro.code}.")
    except (OSError, HTTPException, ValueError) as erro:
        linhas.append(f"Consulta inconclusiva. {erro}")
    else:
        codigo_saida = 0
        linhas.extend(["Fontes consultadas:", *fontes, f"Registros encontrados: {len(registros)}"])
        for numero, registro in enumerate(registros, start=1):
            linhas.extend([f"\nRegistro {numero}", json.dumps(registro, ensure_ascii=False, indent=2)])

    texto = "\n".join(linhas)
    caminho.write_text(texto + "\n", encoding="utf-8")
    print(texto)
    raise SystemExit(codigo_saida)
