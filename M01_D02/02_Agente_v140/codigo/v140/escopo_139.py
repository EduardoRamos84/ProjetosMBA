"""Distingue uma lacuna de aplicação de uma dúvida sobre uma citação.

O texto e as ressalvas originais continuam na proposta. A regra só decide
se há motivo para *acrescentar* uma dúvida documental. A conferência literal
com a leitura da ferramenta e o parecer independente continuam obrigatórios
nos respectivos pontos do fluxo.
"""
import re

# A anotação pode conter mais de uma oração. Recusar o atalho se alguma
# delas também questionar a identidade, a origem ou a integridade do texto.
_DOCUMENTO = re.compile(
    r"\b(?:trecho|texto|citacao|redacao|teor|transcri\w*|transcrit\w*|fonte|origem|autoria|fals[oa]|"
    r"documento|pagina|inciso|caput|paragrafo|dispositivo|passagem|versao|"
    r"correspond\w*|localiz\w*|ausen\w*|trunc\w*|incomplet\w*|ilegivel|"
    r"diverg\w*|duvid\w*|contest\w*|incert\w*|omit\w*|penden\w*|"
    r"incompativ\w*|inconsisten\w*|contrad\w*|equivoc\w*|incorret\w*|"
    r"errad\w*|inexisten\w*|invalida\w*|desconhec\w*|desatualiz\w*)\b")
_OBJETO = (r"(?:base(?: de calculo)?(?: legal| normativa| aplicavel| prevista)?"
           r"|periodo(?: de apuracao| de referencia)?|exercicio(?: financeiro)?"
           r"|proporcionalidade(?: da cobranca)?|calculo|vigencia)")
# A negação deve reger a base, o período ou a aplicação. Mencionar o
# artigo em outra oração, por si só, não satisfaz esse teste.
_ATIVA = re.compile(
    r"\b(?:nao (?:comprova[m]?|confirma[m]?|demonstra[m]?|evidencia[m]?|informa[m]?) "
    r"|falta (?:confirmar|comprovar|verificar|demonstrar) |sem prova d[ao] )"
    r"(?:[ao] )?"+_OBJETO+r"\b")
_PASSIVA = re.compile(
    r"\b"+_OBJETO+r"(?: (?:da|do|das|dos|de|para|na|no) [a-z0-9]+(?: [a-z0-9]+){0,4})? "
    r"nao (?:foi|esta|ficou|e) (?:comprovad|confirmad|verificad|demonstrad|informad)[oa]\b")


def duvida_de_aplicacao(ressalva, corpo, artigos):
    """Recebe a ressalva normalizada e o corpo com os delimitadores originais."""
    if len(artigos)!=1 or _DOCUMENTO.search(ressalva):
        return False
    numero=re.escape(next(iter(artigos)))
    unidade=r"art(?:igo)?\.?\s*"+numero+r"(?![\w-])"
    if len(re.findall(r"\b"+unidade,ressalva))!=1:
        return False
    citacoes=re.findall(r"«\s*("+unidade+r"[^«»]+)»",corpo,re.I)
    if len(citacoes)!=1 or len(citacoes[0].strip())<24 or re.search(r"\.\.\.|…",citacoes[0]):
        return False
    # Um contraste nominal como "não a vigência" qualifica o alcance da
    # frase anterior. Não ignorar uma segunda negativa verbal ou falta de prova.
    s=re.sub(r",\s*nao (?:a vigencia|o periodo|a base de calculo)\.?$","",ressalva)
    if len(re.findall(r"\b(?:nao|nem|sem|nunca|falt\w*)\b",s))!=1:
        return False
    return bool(_ATIVA.search(s) or _PASSIVA.search(s))
