"""Obtém o CNPJ do ente no SICONFI usando o código IBGE confirmado."""

import json
import re
import time
from collections.abc import Callable
from urllib.parse import urlencode
from urllib.request import urlopen

# Define o endereço do cadastro de entes do SICONFI.
URL_ENTES = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/entes"


def consultar_cnpj_ente_siconfi(  # Busca o CNPJ usando o código IBGE.
    codigo_ibge: int,  # Recebe o código confirmado na busca anterior.
    *,  # Os parâmetros seguintes são passados pelo nome.
    fontes: list[str] | None = None,  # Recebe a lista compartilhada de fontes.
    registrar: Callable[[str], None] = print,  # Recebe a função que registra cada consulta.
) -> dict:  # Retorna os dados cadastrais em um dicionário.
    """Percorre o cadastro até encontrar uma correspondência exata por cod_ibge.

    O filtro é conferido no cliente; não presumimos que ?id_ente filtre /entes.
    O cadastro pode identificar o DF com uf=BR: a chave usada é cod_ibge.
    """
    fontes = fontes if fontes is not None else []  # Reusa a lista de fontes ou cria uma nova.
    codigo = str(codigo_ibge).strip()  # Converte o código em texto para comparar os registros.
    if not codigo.isdigit():  # Verifica se o código contém somente dígitos.
        raise ValueError("Código IBGE inválido.")  # Sinaliza um código IBGE inválido.

    offset = 0  # Inicia a leitura na primeira página.
    paginas_vistas: set[str] = set()  # Guarda as páginas já vistas para detectar repetição.
    while True:  # Percorre as páginas do cadastro de entes.
        url = f"{URL_ENTES}?{urlencode({'offset': offset})}"  # Monta a URL com a posição inicial desta página.
        fontes.append(url)  # Guarda o endereço da fonte.
        registrar(f"[SICONFI] GET {url}")  # Registra a chamada ao SICONFI.
        with urlopen(url, timeout=45) as resposta:  # Abre a resposta com limite de 45 segundos.
            corpo = json.load(resposta)  # Lê o JSON retornado pela API.
        # Confere se a resposta contém uma lista em items.
        if not isinstance(corpo, dict) or not isinstance(corpo.get("items"), list):
            # Sinaliza um retorno fora do formato esperado.
            raise ValueError("Resposta inválida no cadastro de entes do SICONFI.")
        pagina = corpo["items"]  # Extrai os registros da página atual.
        assinatura = json.dumps(pagina, sort_keys=True)  # Representa a página em JSON para comparar repetições.
        if pagina and assinatura in paginas_vistas:  # Verifica se uma página com dados já foi lida.
            # Interrompe a busca quando a paginação se repete.
            raise ValueError("O SICONFI repetiu uma página; consulta incompleta.")
        paginas_vistas.add(assinatura)  # Marca a página atual como já consultada.

        # Filtra pelo código IBGE, que identifica o ente.
        encontrados = [r for r in pagina if str(r.get("cod_ibge")).strip() == codigo]
        if len(encontrados) > 1:  # Detecta mais de um registro com o mesmo código.
            # Sinaliza que o cadastro retornou resultados ambíguos.
            raise ValueError("Código IBGE com mais de um registro no SICONFI.")
        if encontrados:  # Verifica se o ente apareceu nesta página.
            registro = encontrados[0]  # Seleciona o único registro correspondente.
            # Retira espaços e sinais da formatação do CNPJ.
            cnpj = re.sub(r"[.\s/-]", "", str(registro.get("cnpj") or ""))
            if not re.fullmatch(r"[0-9]{1,14}", cnpj):  # Confere se o retorno tem até 14 dígitos.
                raise ValueError("O SICONFI não retornou um CNPJ válido.")  # Sinaliza um CNPJ fora do formato esperado.
            cnpj = cnpj.zfill(14)  # Preserva zeros iniciais de um campo numérico.
            if len(set(cnpj)) == 1:  # Detecta CNPJ composto por um único dígito repetido.
                raise ValueError("CNPJ inválido no cadastro do SICONFI.")  # Rejeita o identificador inválido.
            return {  # Reúne o resultado cadastral para a próxima consulta.
                "codigo_ibge": int(codigo),  # Devolve o código IBGE como inteiro.
                "cnpj": cnpj,  # Devolve o CNPJ completo como texto.
                "ente_siconfi": registro.get("ente"),  # Guarda o nome do ente no SICONFI.
                "fontes": fontes,  # Devolve os endereços das páginas consultadas.
            }
        if not corpo.get("hasMore"):  # Verifica se a API sinalizou o fim da paginação.
            # Informa que o código não apareceu no cadastro.
            raise ValueError(f"Código IBGE {codigo} não localizado no SICONFI.")
        if not pagina:  # Detecta página vazia com indicação de continuação.
            # Interrompe uma paginação que ficou inconsistente.
            raise ValueError("O SICONFI indicou mais páginas, mas retornou página vazia.")
        offset += len(pagina)  # Avança pelo número de registros recebidos.
        time.sleep(1.05)  # Respeita o limite de uma requisição por segundo.
