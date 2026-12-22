"""Critérios comuns ao atendimento e à releitura. Não consulta rede nem histórico de outros pedidos."""
import re
from decimal import Decimal

# Só se admite uma ressalva de aplicação quando a negativa tem objeto explícito.
# Separar por fronteira de oração preserva a abreviação "art." e os decimais.
_CAMPO = (r"(?:vigencia(?: juridica)?|aplicabilidade|periodo(?: de apuracao)?|"
          r"base(?: de calculo)?|calculo|proporcionalidade)")
_REF = r"(?:artigo|art)\.?\s*\d+(?:-[a-z])?\b"
_NEG = re.compile(r"\b(?:nao|nem|sem|falt\w*|nunca|ausen\w*|incert\w*|penden\w*)\b")
_PASSIVA = re.compile(r"^(?:a |o )?"+_CAMPO+r"(?: (?:da|do|de|das|dos|para|em|na|no) [\w. ]+?)?"
    r" nao (?:foi|esta|ficou|e) (?:verificad|comprovad|demonstrad|confirmad|estabelecid)[ao](?: \((?:[\w. ]|\([\w. ]+\))+\))?$")
_ATIVA = re.compile(r"^(?:[\w. ]+? )?nao (?:informa|indica|confirma|demonstra|comprova|esclarece|estabelece|permite confirmar)"
    r"(?:, (?:neste|nesse|no) (?:recorte|trecho|periodo),)? (?:a |o |sua |seu |a sua |o seu )?"+_CAMPO+
    r"(?: (?:em|para|no|na|do|da|dos|das|de) [\w. ]+)?$")
_FALTA = re.compile(r"^(?:falta (?:prova|confirmacao|comprovacao) d[ao]|sem (?:prova|confirmacao) d[ao]|"
    r"falta (?:verificar|comprovar|confirmar) [ao]) "+_CAMPO+r"(?: (?:em|para|no|na|do|da|de) [\w. ]+)?$")
_RISCO = re.compile(r"\b(?:incomplet\w*|trunc\w*|diverg\w*|incompativ\w*|contrad\w*|duvid\w*|"
    r"incorret\w*|ilegivel|omit\w*|ausen\w*|revog\w*|adulter\w*|errad\w*|fals\w*|invalid\w*|"
    r"correspond\w*|autoria|origem|integridade|localiz\w*|contest\w*|incert\w*)\b")

def somente_aplicacao(ressalva, corpo, artigos):
    """Escopo de uma única citação completa. Não altera nem elimina as ressalvas.
    A prova literal continua sendo exigida pelo verificador de suporte.
    """
    # A normalização de caracteres converte o ordinal masculino em "o".
    ressalva=re.sub(r"\b(art(?:igo)?\.?\s*\d+)o\b",r"\1",ressalva)
    referidos=set(re.findall(r"\bart(?:igo)?\.?\s*(\d+(?:-[a-z])?)\b",ressalva))
    if len(referidos)!=1 or (artigos and artigos!=referidos) or _RISCO.search(ressalva):return False
    artigos=referidos
    numero=re.escape(next(iter(artigos)))
    unidade=r"art(?:igo)?\.?\s*"+numero+r"[º°]?(?![\w-])"
    citacoes=re.findall(r"«\s*("+unidade+r"[^«»]+)»",corpo,re.I)
    if (len(citacoes)!=1 or len(citacoes[0].strip())<24 or re.search(r"\.\.\.|…",citacoes[0])
        or len(re.findall(_REF,ressalva))!=1):return False
    partes=re.split(r"\s*;\s*|(?<!\bart)\.\s+(?=[a-z])",ressalva.strip().rstrip("."))
    # O dispositivo pode definir uma relação entre contribuições sem informar
    # a alíquota numérica aplicável. Exigir a citação e cada objeto da negativa.
    sem_valor=False
    for trecho in partes:
        trecho=trecho.strip().rstrip(".")
        if re.fullmatch(r"[\w., /-]*?\bart(?:igo)?\.?\s*"+numero+
            r",? nao (?:informa|indica|fixa|estabelece|traz)(?: nesta passagem| neste trecho)? "
            r"a aliquota(?: legal)? (?:dos servidores|dos segurados|do ente)",trecho):
            if len(_NEG.findall(trecho))!=1 or "%" in citacoes[0]:return False
            sem_valor=True
            continue
        if sem_valor and re.fullmatch(
            r"sem (?:esse percentual|essa aliquota)(?: e sem prova da vigencia(?: da regra)?(?: em \d{4})?)?, "
            r"nao e possivel (?:comparar|confrontar) (?:a declaracao|os valores|o percentual)"
            r"(?: com a (?:contribuicao|aliquota)(?: legal)?(?: aplicavel)?)?",trecho):
            continue
        if len(_NEG.findall(trecho))!=1:return False
        if re.search(r"\b(?:e|ou|mas|porem|embora|exceto|salvo)\b",trecho):return False
        if re.search(r"\b(?:prova|confirmacao|comprovacao) d[ao] (?:texto|trecho|citacao|dispositivo|art\w*)\b",trecho):return False
        if not (_ATIVA.fullmatch(trecho) or _PASSIVA.fullmatch(trecho) or _FALTA.fullmatch(trecho)):
            return False
    return True

def resumo_plano(linhas):
    """Exigir uma linha por componente e a soma literal do próprio plano."""
    campos=("Alíquota patronal total","Componente — Ente Federativo","Componente — Taxa de Administração")
    valores=[]
    for i,nome in enumerate(campos):
        itens=[x for x in linhas if x.startswith(nome+": ")]
        if len(itens)!=1:return
        exp=r"(\d{1,3}(?:[.,]\d{1,6})?)%"+(r"(?: \(Ente Federativo - Total\))?" if i==0 else "")
        m=re.fullmatch(exp,itens[0].split(": ",1)[1])
        if not m:return
        valores.append(Decimal(m[1].replace(",",".")))
    if valores[0]==valores[1]+valores[2]:return tuple(valores)

def dados_comuns(caso,f,recurso):
    """Chave de conciliação do envio. Horário de consulta não é o identificador do envio."""
    from .ligacao_41 import contrato
    from .conciliacao_131 import referencia_api,PLANOS
    if any(f.get(k) for k in ("recorte_parcial","retida_28","so_pista","corte_do_documento_95","sem_evidencia","incidente_38","erro")):return
    if not f.get("leitura") or not f.get("origem"):return
    t=f.get("texto","")
    if not isinstance(t,str) or t.count(" · CNPJ ")!=1 or t.count("Exercício consultado:")!=1:return
    d=contrato(t,f["origem"])
    if not d or d["ente"]!=caso.get("ente") or not referencia_api(f["origem"],recurso,d["cnpj"],d["ano"]):return
    if f.get("ente") and f["ente"]!=d["ente"]:return
    m=re.search(r"(?m)^Exercício consultado: (\d{4})\. Categoria: (Ente|Todas)\.$",t)
    envios=re.findall(r"(?m)^Envio selecionado: (.+)$",t)
    if not m or len(envios)!=1 or not re.match(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}",envios[0]):return
    marca="\nBase de cálculo do ente declarada no DRAA (API CADPREV):\n"
    if t.count(marca)!=1:return
    inicio,resto=t.split(marca)
    bases=resto.split("\nAlíquotas civis")[0].strip().splitlines()
    if len(bases)!=2 or {b.strip().split(": ",1)[0] for b in bases}!={"Plano "+p for p in PLANOS}:return
    if any(": " not in b or not b.split(": ",1)[1].strip() for b in bases):return
    blocos=re.split(r"(?m)^Plano ([^\n]+)$",inicio)
    if len(blocos[0].strip().splitlines())!=3:return
    itens={};grupos={}
    for titulo,corpo in zip(blocos[1::2],blocos[2::2]):
        linhas=[l.strip() for l in corpo.splitlines() if l.strip()]
        outros=[l for l in linhas if re.fullmatch(r"(?:Segurados Ativos|Aposentados e Pensionistas|Aposentados|Pensionistas): [\d,.]+%",l)]
        if m[2]=="Ente" and outros:return
        if len({l.split(":")[0] for l in outros})!=len(outros) or len(linhas)-len(outros)!=3:return
        valores=resumo_plano(linhas)
        if not valores:return
        for plano in titulo.strip().split(" e "):
            if plano in itens:return
            itens[plano]=valores
            grupos[plano]=tuple(sorted(outros))
    if set(itens)!=set(PLANOS):return
    comuns=(f["origem"],d["cnpj"],d["ano"],envios[0],itens,sorted(x.strip() for x in bases))
    return m[2],comuns,grupos

def conciliar_envio(caso,candidatas,recurso):
    """Validar todas as leituras. Nunca votar entre envios ou somar fragmentos distintos."""
    if len(candidatas)<2:return
    ids=set();resumos={};opcoes={};comum=None
    for f in candidatas:
        dados=dados_comuns(caso,f,recurso)
        if not dados or f["leitura"] in ids:return
        ids.add(f["leitura"])
        categoria,chave,grupos=dados
        if comum is not None and comum!=chave:return
        if categoria in resumos and resumos[categoria]!=grupos:return
        comum=chave
        resumos[categoria]=grupos
        opcoes.setdefault(categoria,[]).append(f)
    # O mesmo identificador vence para custeio e base, independentemente da ordem.
    return min(opcoes.get("Todas") or opcoes["Ente"],key=lambda f:f["leitura"])

def documento_do_alvo(docs,alvo):
    """Selecionar pelo cabeçalho e pelo início do dispositivo, não por menção interna."""
    from .estabilidade_130 import limpo
    if not alvo:return
    prefixo="pdf ["+limpo(alvo["ente"])+"] "+limpo(alvo["norma"])+", "
    artigo=re.escape(limpo(alvo["artigo"]))
    inicio=r"^art(?:igo)?\.?\s*"+artigo+r"(?:[º°.]|o)?(?:\s|$)"
    candidatos=[]
    for f in docs:
        o=limpo(f["origem"])
        if not o.startswith(prefixo):continue
        identificado=re.match(r"art(?:igo)?\.?\s*"+artigo+r"(?:,|\s|$)",o[len(prefixo):])
        conteudo=re.match(inicio,f["texto"].strip(),re.I)
        if bool(identificado)!=bool(conteudo):return
        if identificado:candidatos.append(f)
    if len(candidatos)==1:return candidatos[0]
