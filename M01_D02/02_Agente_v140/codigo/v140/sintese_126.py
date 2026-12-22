"""Consolidação local de provas do mesmo turno. Sem busca, decisão de rota ou autorização."""
import re
from decimal import Decimal, InvalidOperation
from langchain_core.messages import AIMessage, ToolMessage
from .governanca import normal
from .saida_estruturada import RespostaPrevidenciaria
from .deliberacao_36 import admissivel

def rotulo(item, valor, trecho):
    """Um rascunho negativo dentro do título não é a descrição do campo."""
    nome, separador, resto = item.partition(":")
    if not separador or not 1 <= len(nome.strip()) <= 90:
        return item
    from .conciliacao_131 import confirmar_regime
    novo=confirmar_regime(item,valor,trecho)
    if novo!=item:return novo
    if (re.fullmatch(r"nao (?:localizad[ao]|verificad[ao]|confirmad[ao])\.?",normal(resto).strip())
        and re.search(r"patronal|taxa de administracao",normal(nome)) and not re.search(r"suplementar|vigencia|lei|limite",normal(nome))
        and not re.search(r"negad|nao |sem |pendente",normal(valor)) and not re.search(r"plano|suplementar",normal(nome))
        and set(re.findall(r"\b(?:19|20)\d{2}\b",nome+" "+valor))<=set(re.findall(r"\b(?:19|20)\d{2}\b",trecho))):
        percentuais=re.findall(r"\d+(?:[.,]\d+)?%",valor)
        if percentuais and all(re.search(r"(?<![\d.,])"+re.escape(v),trecho) for v in percentuais) and (
            ("patronal" in normal(nome) and "patronal" in normal(trecho)) or
            ("taxa de administracao" in normal(nome) and "taxa de administracao" in normal(trecho))):
            return nome.strip()
    if not re.match(r"(?:nao (?:consigo|foi possivel|pude|posso) (?:confirmar|verificar|localizar|identificar)|sem confirmacao)",normal(resto).strip()):
        return item
    if re.search(r"vigencia|legal|normativ|cumprimento|proporcional|base de calculo|diverg|suplementar|\bmas\b|[;\n]",normal(resto)):
        return item
    numero=re.fullmatch(r"\s*(\d+(?:[.,]\d+)?\s*%)[.]?\s*",valor)
    if not numero or not re.search(r"(?<![\d.,])"+re.escape(numero[1]),trecho):
        return item
    anos=set(re.findall(r"\b(?:19|20)\d{2}\b",resto))
    if anos and not anos.issubset(set(re.findall(r"\b(?:19|20)\d{2}\b",trecho))):
        return item
    if re.search(r"\bplano\b",normal(nome)) and normal(nome.strip()) not in normal(trecho):
        return item
    return nome.strip()

def extrato_cadastral(atual):
    """Usar o quadro estruturado do CSV apenas na leitura literal de um único componente."""
    pedido=normal(atual[0].text)
    if not ("draa" in pedido and "plano" in pedido and "taxa de administracao" in pedido):
        return
    if re.search(r"\b(?:norma|lei|limite|artigo|art|legal|vigencia|vigente|cumpr\w*|compar\w*|calcule|base|patronal|suplementar|ativos|aposentados|pensionistas|aliquota|segregacao|api|web|pdf|sem|nao|exceto|exclua|altere|militar\w*|cnpj|crp|regime|analise|justifique|historico|evolucao|transcreva)\b",pedido):
        return
    anos=set(re.findall(r"\b(?:19|20)\d{2}\b",pedido))
    if len(anos)!=1:return
    ano=next(iter(anos))
    planos=[p for p in ("Financeiro","Previdenciário") if normal(p) in pedido]
    if not planos and re.search(r"\b(?:cada plano|por plano|ambos os planos|dois planos)\b",pedido):
        planos=["Financeiro","Previdenciário"]
    if not planos:return
    lidas=[m for m in atual if isinstance(m,ToolMessage)]
    # Uma API expirada é diagnóstico, jamais fonte do dado. O CSV continua sujeito a todos os vínculos.
    from .watchdog_38 import incidentes_descartaveis
    lidas=incidentes_descartaveis(atual,lidas)
    chamadas={c["id"]:c["name"] for m in atual if isinstance(m,AIMessage) for c in m.tool_calls}
    if not lidas or any(m.status!="success" or chamadas.get(m.tool_call_id)!=m.name
        or m.name not in ("consulta_api_cadprev","consulta_csv_cadprev") or not isinstance(m.artifact,dict)
        or any(m.artifact.get(k) for k in ("so_pista","retida_28","sem_evidencia","opcoes")) for m in lidas):return
    from .estabilidade_130 import estruturar
    lidas=[estruturar(m) for m in lidas]
    csv=[m for m in lidas if m.name=="consulta_csv_cadprev" and m.artifact.get("quadro_csv")]
    apis=[m for m in lidas if m.name=="consulta_api_cadprev"]
    if not apis and len(csv)!=1:return
    if apis and (len(csv)>1 or any(m.name=="consulta_csv_cadprev" and m not in csv for m in lidas)):return
    m=apis[0] if apis else csv[0]
    a=m.artifact
    ente=a.get("ente") or {}
    local=normal(ente.get("municipio") or "")
    uf=normal(ente.get("uf") or "")
    if not local or not uf or not re.fullmatch(r"\d{14}",str(ente.get("cnpj",""))):return
    if not re.search(r"\b"+re.escape(local)+r"\b",pedido):return
    if set(re.findall(r"/([a-z]{2})\b",pedido))-{uf}:return
    # Não excluir pedidos adicionais ou um segundo ente para economizar chamadas.
    resto=pedido.replace(local," ").replace("/"+uf," ")
    permitidas=set("a o os as de do da dos das em no na nos nas qual quais e sao para por ao informe informar mostre diga traga consulte consultar quero preciso saber apenas somente segundo conforme fonte fontes dado dados cadastral cadastrais do cadprev csv draa taxa administracao declarada declaradas valor valores percentual percentuais plano planos financeiro previdenciario ambos dois cada exercicio ano respectiva respectivo com sua suas seus respectivos".split())
    if set(re.findall(r"[a-z]+",resto))-permitidas:return
    if apis:
        from .conciliacao_131 import extrato_api
        return extrato_api(atual,lidas,planos,ano)
    for t in lidas:
        b=t.artifact
        if (str(b.get("exercicio"))!=ano or (b.get("ente") or {}).get("cnpj")!=ente["cnpj"]
                or (b.get("quadro_api") or {}).get("planos") or b.get("categoria") not in ("Ente","Todas")):return
    quadro=a["quadro_csv"]
    if not isinstance(quadro,dict) or not quadro.get("envio"):return
    try:
        original=RespostaPrevidenciaria.model_validate_json(m.text)
        referencias=[f for f in original.fontes if f.startswith("CSV CADPREV") and "custeio" in normal(f)]
        if not referencias or "Exercício do DRAA: "+ano not in original.resposta:return
        linhas=[f"{ente['municipio']}/{ente['uf']} · DRAA {ano} · Taxa de administração declarada"]
        for p in planos:
            val=quadro["planos"][p]["Taxa de Administração"]
            if not isinstance(val,list) or len(val)!=1:return
            v=Decimal(str(val[0]).replace(",","."))
            if not v.is_finite() or not 0<=v<=100:return
            corpo=original.resposta.split("Plano "+p+"\n")
            if len(corpo)!=2:return
            taxas=re.findall(r"(?im)^\s*(?:Componente — )?Taxa de Administração:\s*([\d,.]+)%",corpo[1].split("\nPlano ")[0])
            if len(taxas)!=1 or Decimal(taxas[0].replace(",","."))!=v:return
            linhas.append("Plano "+p+" · "+taxas[0]+"%")
    except (ValueError,KeyError,TypeError,InvalidOperation):return
    datas=[s for s in original.resposta.splitlines() if s.startswith(("Envio selecionado:","Base CSV CADPREV","Data da consulta:"))]
    if not datas or str(quadro["envio"])[:10] not in datas[0]:return
    linhas.extend(["Fonte · CSV CADPREV",*datas])
    resposta=original.model_copy(update=dict(resposta="\n".join(linhas),fontes=referencias))
    return AIMessage(content=resposta.model_dump_json(),response_metadata={"extrato_csv_126":m.tool_call_id})

def completar_comparacao(caso,texto,limites):
    """A comparação já foi validada. Recuperar a passagem integral elegível do artigo citado."""
    if not caso.get("comparacao_taxa") or caso["comparacao_taxa"] not in texto:return texto,limites
    pedido=normal(caso["pergunta"])
    if not re.search(r"comprov|cumpr|basta|suficien|base de calculo|vigencia|trecho|cite|transcrev",pedido):return texto,limites
    fontes=caso["base"]["fontes"]
    documentos={(f["origem"],f["texto"].strip()) for f in caso["fontes"].values()
                 if f.get("papel")=="normas" and f.get("documento") and not f.get("corte_do_documento_95")
                 and f.get("origem") in fontes and f["origem"] in texto and admissivel(caso,f)}
    if len(documentos)!=1:return texto,limites
    origem,passagem=next(iter(documentos))
    if not 20<=len(passagem)<=3000 or not re.search(r"(?:até|no máximo)\s+\d+(?:[.,]\d+)?\s*%",passagem,re.I):return texto,limites
    linhas=[]
    if re.search(r"comprov|cumpr|basta|suficien",pedido):
        linhas.append("Os percentuais declarados, por si sós, não comprovam o cumprimento do limite. "
            "Para concluir, é preciso confrontar a base efetivamente utilizada, o período e a norma vigente com o critério legal.")
    from .criterios_127 import periodo_anterior,frase_periodo
    elegiveis={k:f for k,f in caso["fontes"].items() if admissivel(caso,f) and
        (f.get("papel")=="cadastro" or f.get("origem")==origem)}
    par=periodo_anterior(caso["pergunta"],elegiveis)
    if par and re.search(r"periodo|exercicio|base de calculo|cumpr",pedido) and frase_periodo(par) not in texto:
        linhas.append(frase_periodo(par))
    linhas.append(texto)
    if passagem not in texto:linhas.append(f"Critério legal · {origem}\n«{passagem}»")
    if re.search(r"vigencia|cumpr|base de calculo|suficien|comprov",pedido):
        linhas.append("A comparação numérica não verifica a base efetivamente aplicada nem confirma a vigência do dispositivo no período.")
    from .criterios_127 import consolidar_comparacao
    limites=consolidar_comparacao(limites,par,passagem)
    return "\n\n".join(linhas),limites
