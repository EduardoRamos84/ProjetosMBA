"""Indica a evidência que pode esclarecer uma divisão patronal ainda pendente."""

import re


# Só associe uma referência à pendência quando o próprio texto remeter a ela
# para a taxa ou para a divisão. Uma lei citada para definir o total tem outro papel.
ASSUNTO = (r"(?:taxa de administra[çc][ãa]o|custeio administrativo|parcelas patronais|"
           r"(?:divis[ãa]o|composi[çc][ãa]o) (?:da contribui[çc][ãa]o|do total)|reparti[çc][ãa]o das parcelas)")
VINCULO = (r"(?:(?:[eé]|são|ser[áa]|serão) (?:definid|previst|fixad|discriminad|estabelecid)[oa]s? "
           r"(?:n[oa]|pel[oa]|na forma d[oa])|(?:observa(?:m|r[áa]|rão)?|segue[m]?) (?:o|a)|"
           r"(?:consta(?:m|r[áa]|rão)?) d[oa]|conforme (?:(?:dispõe )?[oa] )?|nos termos d[oa])")
ATO = r"(?:lei(?: complementar| ordin[áa]ria)?|LC|decreto|resolu[çc][ãa]o|portaria)"
NUMERO = r"(?:n[.º°o]*\s*)?\d+(?:\.\d{3})*(?:/\d{4}|,? de \d{1,2} de [a-zç]+ de \d{4})?"
NORMA = rf"{ATO}\s+{NUMERO}"
PARTE = (r"(?:(?:anexo|tabela|quadro)\s+(?:[IVXLCDM]+|\d+|[úu]nic[oa]|anex[oa])|"
         r"art(?:igo|\.)\s*\d+[º°]?(?:-[A-Z])?)")
REMISSAO = re.compile(rf"\b{ASSUNTO},?\s+{VINCULO}\s*(?P<alvo>{PARTE}(?:\s+d[ao]\s+{NORMA})?|{NORMA})(?!\w)", re.I)
PERCENTUAL = r"\d+(?:[,.]\d+)?\s*(?:%|por cento)"
ROTULOS = {"taxa": r"(?:taxa (?:de administra[çc][ãa]o|administrativa)|custeio administrativo)",
           "ente": r"(?:custo normal|parcela (?:do ente|patronal))"}


def parcelas_com_percentual(textos):
    """Localiza associações expressas, sem equiparar teto, alíquota e base de cálculo."""
    parcelas = set()
    for texto in textos.values():
        texto = " ".join(texto.split())
        texto = re.sub(rf"\b(?:até|no máximo|limitad[oa] a)\s+{PERCENTUAL}", "o teto", texto, flags=re.I)
        for parcela, rotulo in ROTULOS.items():
            antes = rf"{rotulo}\s*(?:(?:é |será )?(?:fixad[oa] |definid[oa] )?(?:em |de )?|[:=–—-]\s*){PERCENTUAL}"
            depois = rf"{PERCENTUAL}\s+(?:para [oa] |d[oa] |de |a título de ){rotulo}"
            if re.search(rf"\b(?:{antes}|{depois})", texto, re.I):
                parcelas.add(parcela)
    return parcelas


def remissoes_das_parcelas(textos):
    alvos = []
    for fonte, texto in textos.items():
        for referencia in REMISSAO.finditer(" ".join(texto.split())):
            alvo = referencia["alvo"]
            origem = fonte.rsplit(", p. ", 1)[0].removeprefix("PDF ")
            indicacao = f"{alvo} (citado em {origem})"
            if indicacao not in alvos:
                alvos.append(indicacao)
    return alvos


def orientar_divisao(ente, alvos=(), parcelas=()):
    if alvos:
        return ("O texto remete a " + " e a ".join(alvos) + ". Conferir o conteúdo indicado pode "
                "esclarecer o percentual destinado à administração, sua base de cálculo "
                "e desde quando ele se aplica. A remissão, sozinha, não confirma a divisão.")
    local = "do Distrito Federal" if ente in ("Distrito Federal", "Distrito Federal/DF") else f"de {ente}"
    if parcelas:
        faltante = "a parcela do ente" if "taxa" in parcelas else "a taxa de administração"
        return (f"Para confirmar a divisão, pode ser necessário conferir na legislação de custeio {local} "
                f"o dispositivo que quantifica {faltante}, sua base de cálculo e desde quando se aplica.")
    return ("Para confirmar a divisão, pode ser necessário localizar um dispositivo ou anexo da "
            f"legislação de custeio {local} que discrimine a parcela patronal e a taxa de administração "
            "por plano. Esse texto permitiria verificar os percentuais, a base de cálculo e desde quando se aplicam.")
