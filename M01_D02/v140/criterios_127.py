"""Regras puras do Bloco 37. Conferem o recorte e não acionam fontes ou modelos."""
import re
from .governanca import normal
from .saida_estruturada import RespostaPrevidenciaria

def classe_csv(fonte):
    """A classificação usa o nome do arquivo, nunca uma palavra solta da URL."""
    nome=normal(fonte.split("http")[0])
    if not nome.startswith("csv cadprev"):return ""
    if re.search(r"\bplano (?:de )?custeio(?: lei)?\b",nome):return "custeio"
    if "encaminhamento do draa" in nome:return "envio"
    if "segregacao de massa" in nome:return "segregacao"
    return ""

def separar_csv(referencias,texto):
    """Separar arquivos de um retorno composto. None preserva retornos de outro formato."""
    grupos={k:[] for k in ("custeio","envio","segregacao")}
    for fonte in referencias:
        chave=classe_csv(fonte)
        if chave:grupos[chave].append(fonte)
    if not isinstance(texto,str) or not any(grupos.values()) or not re.search(r"(?im)^(?:Acervo CSV CADPREV|.+ · DRAA civil \d{4} · CSV CADPREV)",texto):
        return None
    secao=texto.split("Acervo CSV CADPREV\n")[-1].strip().splitlines()
    if not secao:return []
    comuns=[secao[0]] if "/" in secao[0] else []
    saida={k:[] for k in grupos}
    plano=""
    for linha in secao[1:]:
        s=normal(linha.strip())
        if s.startswith(("exercicio do draa:", "base csv cadprev","recorte do csv:", "data da consulta:")):
            comuns.append(linha)
        elif s.startswith("envio selecionado:"):saida["envio"].append(linha)
        elif s.startswith("segregacao de massa"):saida["segregacao"].append(linha)
        elif re.fullmatch(r"plano (?:financeiro|previdenciario)",s):
            plano=linha
        elif (" · plano " in s and "%" in s) or (plano and "%" in s and s.startswith(("componente","aliquota","contribuicao","taxa de administracao"))):
            if plano and plano not in saida["custeio"]:saida["custeio"].append(plano)
            saida["custeio"].append(linha)
    return [(grupos[k][0],"\n".join(comuns+linhas)) for k,linhas in saida.items() if linhas and len(grupos[k])==1]

def situacao_csv(m):
    """Não propagar o erro de outra ferramenta para um quadro CSV recuperado."""
    a=m.artifact if isinstance(m.artifact,dict) else {}
    if (m.name!="consulta_csv_cadprev" or m.status!="success" or
            any(a.get(k) for k in ("retida_28","sem_evidencia","so_pista","erro","opcoes"))):return None
    try:obj=RespostaPrevidenciaria.model_validate_json(m.text)
    except ValueError:return None
    pares=separar_csv(obj.fontes,obj.resposta) or []
    if not any(classe_csv(f)=="custeio" and "%" in t for f,t in pares):return None
    bases=set(re.findall(r"(?:recorte do csv:|referência do acervo local:)\s*(\d{2}/\d{2}/\d{4})",obj.resposta,re.I))
    return dict(diagnostico="csv_recuperado",base=next(iter(bases)) if len(bases)==1 else None)

def cobertura_combinada(mensagens,obj,controle):
    """Para consulta literal, o total patronal fica fora do objeto da taxa.
    Conservar os avisos de composição no histórico. Não encobrir divergência.
    """
    from .conciliacao_131 import API,CSV,ToolMessage,meta
    from .sintese_126 import extrato_cadastral
    fontes=[m for m in mensagens if isinstance(m,ToolMessage)]
    from .provas_138 import sequencia
    ids=[m.tool_call_id for m in fontes]
    local=sequencia(fontes)
    if not local:
        if [m.name for m in fontes]!=[API,CSV]:return
        api,csv=fontes
        if meta(csv).get("chamada_api_combinada")!=api.tool_call_id:return
    if any(c.get("resultado") not in ("confere","incompleto") for c in controle.get("contas",[])):return
    permitidas={"Há mais de um quadro. As composições foram conferidas separadamente.",
        "Composição não verificável para o plano previdenciario.",
        "Composição não verificável para o plano financeiro.",
        "Conferir as limitações registradas nas fontes."}
    if set(controle.get("pendencias",[]))-permitidas:return
    prova=extrato_cadastral(mensagens)
    if not prova or prova.response_metadata.get("extrato_131")!=ids:return
    if obj!=RespostaPrevidenciaria.model_validate_json(prova.text):return
    if local and len(ids)==1:
        if len(obj.fontes)!=1 or obj.limitacoes or controle.get("pendencias"):return
        return dict(leituras=ids,fontes=obj.fontes,escopo="Taxa declarada por plano em cópia datada da API",avisos=[])
    if len(obj.fontes)!=2 or sum(classe_csv(f)=="custeio" for f in obj.fontes)!=1:return
    if any(normal(aviso) not in {
          "consulta aos dados declarados. vigencia juridica nao verificada.",
          "os horarios de envio diferem entre as fontes. a coincidencia dos percentuais nao confirma a identidade dos envios."
          } for aviso in obj.limitacoes):return
    return dict(leituras=ids,fontes=obj.fontes,
                escopo="Taxa de administração declarada por plano em dois extratos conferidos",avisos=list(obj.limitacoes))

def cobertura_draa(mensagens,obj,controle):
    """Só encerrar a pendência genérica de um pedido literal já integralmente demonstrado."""
    from .sintese_126 import extrato_cadastral
    if not obj or controle.get("erros") or not mensagens:return None
    dupla=cobertura_combinada(mensagens,obj,controle)
    if dupla:return dupla
    faltas=set(controle.get("pendencias",[]))
    if faltas-{"Há itens sem confirmação nas leituras do turno.","Conferir as limitações registradas nas fontes."}:return None
    esperado=extrato_cadastral(mensagens)
    if esperado is None:return None
    prova=RespostaPrevidenciaria.model_validate_json(esperado.text)
    if obj.resposta.strip()!=prova.resposta.strip() or set(obj.fontes)!=set(prova.fontes):return None
    if len(prova.fontes)!=1 or classe_csv(prova.fontes[0])!="custeio":return None
    if not all(x in obj.resposta for x in ("Base CSV CADPREV","Data da consulta:","Envio selecionado:")):return None
    # Uma ressalva desconhecida pode limitar o valor declarado. Na dúvida manter a pendência.
    padroes=(r"nao foi possivel confirmar o regime no cadprev: (?:http (?:error )?5\d\d(?:: [a-z ]+)?|timed out|timeout)\.?",
        r"consulta aos dados declarados\. vigencia juridica nao verificada\.?",
        r"uma das fontes nao forneceu um quadro de custeio para confrontar\.?")
    if any(not any(re.fullmatch(p,normal(l).strip()) for p in padroes) for l in [*prova.limitacoes,*obj.limitacoes]):return None
    return dict(leitura=esperado.response_metadata["extrato_csv_126"],fonte=prova.fontes[0],
        escopo="Taxa declarada por plano no envio do DRAA",avisos=list(obj.limitacoes))

def periodo_anterior(pergunta,provas):
    """Resultado condicional. A operação não identifica a base efetivamente aplicada."""
    pedido=normal(pergunta)
    anos=lambda t:set(re.findall(r"\bdraa\s+(?:civil\s+)?(?:de\s+)?((?:19|20)\d{2})\b",normal(t)))
    alvos=anos(pedido)
    if len(alvos)!=1 or re.search(r"\b(?:entre|a partir de|ate)\s+\d{4}\b|\d{4}\s*(?:e|a|ou|-)\s*\d{4}",pedido):return None
    ano=int(next(iter(alvos)))
    if ano<=1900:return None
    cad=[f for f in provas.values() if classe_csv(f.get("origem","")) in ("custeio","envio") and f.get("papel") in ("cadastro","cadastral")
            and not f.get("recorte_parcial") and not f.get("corte_do_documento_95")]
    normas=[f for f in provas.values() if f.get("papel")=="normas" and f.get("documento",True)
            and not f.get("recorte_parcial") and not f.get("corte_do_documento_95")
            and re.search(r"\bexercicio (?:financeiro )?anterior\b",normal(" ".join(f.get("texto","").split())))]
    if not cad or len(normas)!=1 or any(anos(f["texto"])!=alvos for f in cad):return None
    if len(cad)>1 and (len({f.get("leitura") for f in cad})!=1 or not cad[0].get("leitura")
                       or len({f.get("ente") for f in cad})!=1
                       or len({classe_csv(f["origem"]) for f in cad})!=len(cad)):return None
    from .deliberacao_36 import ente_canonico,chave
    a,b=cad[0],normas[0]
    if any(f.get(k) for f in (*cad,b) for k in ("retida_28","so_pista","sem_evidencia")):return None
    locais=[chave(ente_canonico(f.get("ente") or "")) for f in (a,b)]
    if not locais[0] or locais[0]!=locais[1]:return None
    if not re.search(r"\b"+re.escape(locais[0].split("/")[0].strip())+r"\b",chave(pedido)):return None
    if not re.search(r"\b(?:art\.|artigo)\s*\d",b.get("origem","")+" "+b["texto"],re.I):return None
    if re.search(r"\b(?:nao|exceto|salvo|dispensado|revogado)\b",normal(b["texto"])):return None
    return ano,ano-1

def frase_periodo(par):
    ano,anterior=par
    return (f"Se a apuração se refere a {ano}, o exercício financeiro anterior é {anterior}. "
            "A indicação do ano decorre da regra temporal. Falta comprovar qual período foi efetivamente utilizado.")

def numeros(texto):
    return set(re.findall(r"[+-]?\d+(?:[.,]\d+)*%?",texto))

def derivacao_valida(frase,par):
    if not par:return False
    ano,anterior=par
    s=normal(" ".join(frase.split()))
    padrao=rf"\bse a apuracao (?:for (?:para |de )?|se refere a |se referir a ){ano},? (?:o )?exercicio (?:financeiro )?anterior (?:e|seria) {anterior}(?=[.,; ]|$)"
    return s.count(str(anterior))==1 and bool(re.search(padrao,s))

def apresentar_ressalva(parecer,limites,texto,provas,pergunta):
    """O índice vem do parecer. O conteúdo só pode vir da própria proposta vetada."""
    i=parecer.get("ressalva_central")
    if type(i)!=int or not 1<=i<=len(limites) or parecer.get("origem")!="ComplianceAuditAgent":return ""
    if parecer.get("audit_status")!="FAIL" or any(c["situacao"]=="contradita" for c in parecer["conferencias"]):return ""
    item=limites[i-1]
    if not item.strip() or item in texto or re.search(r"https?://",item,re.I):return ""
    ausentes=[c for c in parecer["conferencias"] if c["situacao"]=="omitida"]
    if not ausentes:return item
    if len(ausentes)!=1 or not ausentes[0].get("provas"):return ""
    citadas={v["fonte"]:provas[v["fonte"]] for v in ausentes[0]["provas"] if v["fonte"] in provas}
    if not citadas:return ""
    par=periodo_anterior(pergunta,citadas)
    novos=numeros(item)-numeros(" ".join(v["trecho"] for v in ausentes[0]["provas"]))
    if novos and (not par or novos!={str(par[1])} or not derivacao_valida(item,par)):return ""
    if not re.search(r"\b(?:nao ha prova|falta|sem prova|nao comprova|nao basta|nao foi possivel|nao se comprovou)\b",normal(item)):return ""
    return item

def agrupar_ressalvas(limites):
    """Suprimir somente equivalências verificáveis. Preservar recortes e informações independentes."""
    saida=[]
    for item in limites:
        if not isinstance(item,str):continue
        marca=normal(" ".join(item.split())).strip(" .")
        marca=re.sub(r"\b(?:efetivamente )?(?:usad[ao]|utilizad[ao]|aplicad[ao])\b","aplicada",marca)
        marca=re.sub(r"^(?:falta prova de|falta confirmar|sem prova de|nao ha prova de)\b","pendente",marca)
        if not any(chave==marca for chave,_ in saida):saida.append((marca,item))
    return [item for _,item in saida]

def consolidar_comparacao(limites,par,passagem):
    """Apenas avisos negativos do mesmo dispositivo, mesmo ano e mesma comparação."""
    if not par:return agrupar_ressalvas(limites)
    artigo=re.search(r"(?i)\bart(?:igo|\.)\s*(\d+)\b",passagem)
    if not artigo:return agrupar_ressalvas(limites)
    ano,anterior=par
    comum=set("a as o os no nos na nas do dos da das um uma de e em ou para se ao a que ha nao falta prova confirmar confirme comprova demonstra efetiva efetivo efetivamente utilizado utilizada aplicada aplicavel utilizada esse esses elementos informa dado dados da fonte sem".split())
    regra=comum|set("vigencia data vigente vigentes estava esta art artigo trecho fornecido fornecida apresentado apresentada redacao aplicaveis eventuais alteracoes nem periodo relevante normativa dispositivo draa falta".split())
    custos=comum|set("base calculo exercicio financeiro anterior periodo apuracao for refere ela proporcional proporcionalidade cobranca as receitas receita entre cada fundo fundos declaracao cadastral percentuais citado draa".split())
    saida=[]
    for item in agrupar_ressalvas(limites):
        s=normal(item)
        termos=set(re.findall(r"[a-z]+",s))
        k=None
        if (re.match(r"^(?:falta |nao ha prova |a fonte normativa .*nao informa )",s)
            and not re.search(r"[%/]|\b(?:exceto|salvo|porem|mas|divergencia|incompativel)\b",s)):
            if ("vigencia" in termos or "vigente" in termos) and termos<=regra and numeros(s)<={str(ano),artigo[1]}:
                k="vigencia"
            elif ({"base","proporcional"}<=termos and termos<=custos and numeros(s)<={str(ano),str(anterior)}
                and (str(anterior) not in s or derivacao_valida(item,par))):
                k="custeio"
        saida.append((k,item))
    repetidos={k for k in ("vigencia","custeio") if sum(t==k for t,_ in saida)>1}
    textos={"vigencia":f"Falta comprovar a vigência da redação do art. {artigo[1]} em {ano} e verificar eventuais alterações aplicáveis.",
            "custeio":"Os percentuais declarados não comprovam a base de cálculo efetivamente usada, o período apurado nem a cobrança proporcional às receitas de cada fundo."}
    from .integridade_128 import agrupar
    return agrupar(list(dict.fromkeys(textos[k] if k in repetidos else item for k,item in saida)),par,passagem)
