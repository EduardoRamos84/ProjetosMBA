"""Localiza municípios pelo nome oficial, com ou sem a UF."""

import json
import re
import unicodedata
from urllib.request import urlopen

BASE_IBGE = "https://servicodados.ibge.gov.br/api/v1/localidades"


def normalizar_nome(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(letra for letra in texto if not unicodedata.combining(letra))
    return " ".join(texto.casefold().split())


def buscar_municipios(nome: str, uf: str) -> tuple[list[dict], str]:
    nome = normalizar_nome(nome)
    uf = uf.strip().upper()
    if not nome or (uf and not re.fullmatch(r"[A-Z]{2}", uf)):
        raise ValueError("Informe o nome do município e, se conhecida, a sigla da UF.")
    if nome in {"df", "distrito federal", "brasilia"} and uf in {"", "DF"}:
        url = f"{BASE_IBGE}/estados/DF"
        with urlopen(url, timeout=45) as resposta:
            estado = json.load(resposta)
        if estado.get("sigla") != "DF" or estado.get("id") != 53:
            raise ValueError("O IBGE não confirmou o Distrito Federal.")
        return [{"municipio": estado["nome"], "uf": "DF", "codigo_ibge": estado["id"]}], url
    caminho = f"estados/{uf}/municipios" if uf else "municipios"
    url = f"{BASE_IBGE}/{caminho}?view=nivelado"
    with urlopen(url, timeout=45) as resposta:
        registros = json.load(resposta)
    if not isinstance(registros, list) or not registros:
        raise ValueError("O IBGE não devolveu a lista de localidades esperada.")
    encontrados = []
    for registro in registros:
        oficial = registro["municipio-nome"]
        if normalizar_nome(oficial) == nome:
            sigla = registro["UF-sigla"]
            codigo = registro["municipio-id"]
            if not re.fullmatch(r"[A-Z]{2}", sigla) or not re.fullmatch(r"[0-9]{7}", str(codigo)):
                raise ValueError("O IBGE devolveu um município com código ou UF inválidos.")
            if not uf or sigla == uf:
                encontrados.append({"municipio": oficial, "uf": sigla, "codigo_ibge": int(codigo)})
    return sorted(encontrados, key=lambda item: item["uf"]), url
