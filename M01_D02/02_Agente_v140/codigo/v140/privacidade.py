"""Proteção da entrada da fila e do primeiro nó. Somente biblioteca padrão."""
import re

# CNPJ é identificador público do ente. Não confundir seus 14 dígitos com cartão ou CPF.
MASCARAS = (
    (r"(?<![\w/])\d{3}[. ]?\d{3}[. ]?\d{3}[- ]?\d{2}(?![\w/])", "[CPF omitido]"),
    (r"(?i)\b(?:RG|registro geral)\s*[:=-]?\s*(?:[A-Z]{2}[- ]?)?\d[\d. -]{3,14}[\dX]\b", "[RG omitido]"),
    (r"(?<![\w/])(?:\d{4}[ -]?){3}\d{4}(?![\w/])", "[cartão omitido]"),
    (r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", "[e-mail omitido]"),
    (r"(?i)\b(?:sk-|gsk_|sk_ant_)[a-z0-9_-]{12,}", "[credencial omitida]"),
    (r"(?i)\b(?:[a-z_]*api_key|senha|token de acesso|chave de api)\s*[:=]\s*[^\s,;]+", "[segredo omitido]"),
)

def mascarar(valor):
    if isinstance(valor, str):
        for reg, substituto in MASCARAS:
            valor = re.sub(reg, substituto, valor)
    elif isinstance(valor, dict):
        return {k:mascarar(v) for k,v in valor.items()}
    elif isinstance(valor, (tuple,list)):
        return type(valor)(mascarar(x) for x in valor)
    return valor


TIPOS = ("CPF","RG","CARD_NUMBER","EMAIL","CREDENTIAL","SECRET")

def categorias(*grupos):
    """Só nomes permitidos, sem reproduzir texto recebido."""
    return [tipo for tipo in TIPOS if any(tipo in grupo for grupo in grupos)]

def sanitizar(texto):
    if not isinstance(texto,str):
        raise TypeError("A pergunta deve ser texto.")
    tipos=[]
    for tipo,(padrao,substituto) in zip(TIPOS,MASCARAS,strict=True):
        texto,n = re.subn(padrao,substituto,texto)
        if n:tipos.append(tipo)
    return texto,tipos
