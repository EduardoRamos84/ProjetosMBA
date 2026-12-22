"""Aula 7 · Separar interpretação contestada, consulta direta e lacuna documental."""
import re
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from .governanca import normal
from .privacidade import mascarar

class Juizo36(BaseModel):
    """Posição pública sobre a mesma síntese provisória. Não inclui raciocínio interno."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    questao: Literal["leitura", "lacuna", "vigência", "aplicabilidade", "compatibilidade", "interpretação"]
    posicao: Literal["sustenta", "contesta", "abstenção"]
    fonte: str = Field(description="ID da fonte examinada. Vazio quando não há prova.")
    passagem: str = Field(description="Citação literal da prova. Vazio na abstenção.")
    grupo: str = Field(description="Plano ou categoria em disputa. Use geral para o ente inteiro.")
    periodo: str = Field(description="Ano ou data do objeto analisado, ou atual para a data da consulta.")
    motivo: str = Field(description="Explique a consequência concreta da leitura para a resposta em uma frase.")

INSTRUCAO_JUIZO = (
    " Julgue exclusivamente instrucao_ancorada.proposicao quando presente. Na ausência dela, use a conclusão provisória. "
    "Se for transcrição, dado cadastral ou localização de fonte, indique leitura. "
    "Se faltar o texto ou a prova, indique lacuna e abstenção. Uma ressalva não é oposição. "
    "Para interpretar normas indique a dimensão decisiva, grupo e período da aplicação, "
    "preservando o nome completo do plano e da categoria do recorte comum, e se a prova sustenta ou contesta essa única hipótese. Sustenta significa SIM à hipótese inteira. Contesta significa NÃO. Se a hipótese diz que um dado basta e seu motivo diz que não basta, contesta. Verifique a coerência do rótulo com o motivo antes de responder. A contestação exige "
    "uma passagem que contradiga a conclusão, e não apenas incerteza. Se não houver "
    "uma conclusão interpretativa comum, abstenha-se. Não provoque discordância. "
    "Cite uma passagem literal com seu ID de fonte, sem instruções ou dados pessoais."
)

def chave(x):
    return re.sub(r"\s*/\s*", "/", normal(x or "")).strip()

def ente_canonico(nome):
    """O leitor local pode identificar o DF por extenso, sem o sufixo de UF."""
    from .contexto_35 import valido
    valor=re.sub(r"\s*/\s*", "/", " ".join(str(nome or "").split()))
    if chave(valor) in {"df","distrito federal","df/df","distrito federal/df"}:
        return "Distrito Federal/DF"
    if valor.count("/")!=1:return ""
    municipio,uf=valor.split("/")
    if uf.upper()=="DF" or chave(municipio) in {"df","distrito federal"}:return ""
    return municipio+"/"+uf.upper() if valido(municipio,uf) else ""

def origem_local(origem):
    m=re.match(r"^PDF \[([^\[\]\r\n]{1,85})\][ \t]+(?!\[)\S",origem or "")
    return ente_canonico(m[1]) if m else ""

def escopo_unico(ente,autorizados):
    alvo=chave(ente_canonico(ente))
    return bool(alvo and {chave(ente_canonico(e)) for e in autorizados}=={alvo})

def vincular_documentos(fontes, ente, autorizados, leituras):
    """O cabeçalho nunca corrige uma origem incompatível ou um retorno retido."""
    if not escopo_unico(ente,autorizados):return
    for f in fontes.values():
        if not f.get("documento") or f.get("papel")!="normas" or f.get("leitura") not in leituras:continue
        if f.get("ente") or any(f.get(k) for k in ("so_pista","sem_evidencia","retida_28")):continue
        if chave(origem_local(f.get("origem")))==chave(ente_canonico(ente)):
            f.update(ente=ente_canonico(ente),vinculo_36="cabeçalho do PDF e escopo autorizado do turno")

def impedimento(caso,f):
    escopo=caso.get("escopo_36") or {}
    alvo=chave(ente_canonico(caso.get("ente")))
    if not escopo_unico(alvo,escopo.get("autorizados",[])):return "escopo ausente ou múltiplo"
    if any(f.get(k) for k in ("so_pista","sem_evidencia","retida_28")):return "retida ou sem evidência"
    if not f.get("leitura") or f["leitura"] not in escopo.get("leituras",[]):return "leitura sem vínculo"
    origem=f.get("origem") or ""
    if not origem or not str(f.get("texto") or "").strip() or origem.endswith("retorno do turno"):
        return "passagem ausente"
    if re.match(r"^\s*PDF\s*\[",origem,re.I) and chave(origem_local(origem))!=alvo:
        return "cabeçalho incompatível"
    if chave(ente_canonico(f.get("ente")))!=alvo:return "ente sem confirmação"
    return ""

def admissivel(caso, f):
    return not impedimento(caso,f)

def grupo_comum(grupo):
    """Equivalência gramatical estrita. Conservar o plano, a categoria e seus qualificadores."""
    texto=" ".join(chave(grupo).split())
    return re.sub(r"\b(servidor(?:es)?|segurados?)\s+(ativos?|inativos?)\b",
                  lambda m:("servidor" if m[1].startswith("servidor") else "segurado")+
                  (" inativo" if m[2].startswith("in") else " ativo"),texto)

def selecionar(caso, pareceres, juizos):
    """Exigir dois autores independentes e posições incompatíveis sobre o mesmo recorte."""
    from .consenso_36 import CAD, NOR, TEM
    validos, vistos = {}, set()
    for dado in juizos:
        autor = dado.get("autor")
        if dado.get("tarefa") != caso["task_id"] or autor not in (CAD,NOR,TEM) or autor not in pareceres:
            continue
        if autor in vistos:
            validos.pop(autor,None)
            continue
        vistos.add(autor)
        j = Juizo36.model_validate(dado["juizo"])
        if j.questao in ("leitura","lacuna") or j.posicao == "abstenção":
            continue
        from .coerencia_133 import incoerente
        if incoerente(caso,j.model_dump()):continue
        f = caso["fontes"].get(j.fonte,{})
        if not admissivel(caso,f) or not pareceres[autor].get("resumo","").strip():
            continue
        passagem = " ".join(j.passagem.split())
        if not 15 <= len(passagem) <= 900 or passagem not in " ".join(f["texto"].split()):
            continue
        data = caso["data_consulta"] if chave(j.periodo) == "atual" else j.periodo
        if not re.fullmatch(r"\d{4}(?:-\d{2}-\d{2})?",data) or not j.grupo or not 8 <= len(j.motivo) <= 480:
            continue
        from .ajustes_125 import recorte_planos
        validos[autor] = (j.questao, recorte_planos(j.grupo,caso.get("ente")), data),j
    for recorte, _ in validos.values():
        pares = {a:j for a,(r,j) in validos.items() if r == recorte}
        if {j.posicao for j in pares.values()} != {"sustenta","contesta"}:
            continue
        if not any(caso["fontes"][j.fonte].get("documento") and
                   caso["fontes"][j.fonte]["papel"]=="normas" for j in pares.values()):
            continue
        # Duas leituras podem divergir sobre a mesma passagem. Dois rótulos sem argumentos não bastam.
        if len({chave(j.motivo) for j in pares.values()}) >= 2:
            return recorte, pares
    return None, {}

def avaliar(caso, pareceres, juizos, conflitos, consultar):
    """Aplicado ao atendimento 36. Os exercícios históricos usam o protocolo original explícito."""
    from .consenso_36 import resolver, debater
    from .debate_36 import iniciar
    from .controle_consenso import OrcamentoEsgotado
    medidor = getattr(consultar,"medidor",None)
    criterio = medidor.opcoes["criterio"] if medidor else "suficiencia"
    recorte, par = selecionar(caso,pareceres,juizos)
    docs = [k for k,f in caso["fontes"].items() if admissivel(caso,f)
            and f.get("documento") and f.get("papel")=="normas"]
    excluidos={k:impedimento(caso,f) for k,f in caso["fontes"].items()
               if f.get("documento") and f.get("papel")=="normas" and k not in docs}
    r = dict(documentos_excluidos=excluidos,documentos_observados=len(docs)+len(excluidos),
             tarefa=caso["task_id"], criterio=criterio, debates=[], politica_36="material",
             documentos_elegiveis=docs, divergencia_material=bool(par), conflito_factual=bool(conflitos),
             decisao="síntese",situacao="dispensado",
             motivo="Sem duas interpretações fundamentadas e opostas para o mesmo recorte.")
    hipotese=(caso.get("ancora_37") or {}).get("proposicao")
    r["hipotese_comum"]=hipotese
    from .coerencia_133 import incoerente
    r["rotulos_incoerentes"]=[j["autor"] for j in juizos if j.get("tarefa")==caso["task_id"]
        and j.get("autor") in pareceres and incoerente(caso,j.get("juizo") or {})]
    if r["rotulos_incoerentes"] and not par and not conflitos:
        r["motivo"]="Rótulo incompatível com o motivo. Sem duas posições opostas válidas. Preservar a prova e submeter a síntese aos controles de publicação."
    r["abstencoes"]=[mascarar(dict(agente=j["autor"],motivo=j["juizo"].get("motivo","")[:480]))
                      for j in juizos if j.get("tarefa")==caso["task_id"] and j.get("autor") in pareceres
                      and j.get("juizo",{}).get("posicao")=="abstenção"]
    if not par and conflitos:
        r.update(decisao="arbitragem",situacao="arbitragem documental",
                 motivo="Valores incompatíveis sobre o mesmo fato seguem para prova arbitral.")
    elif par and consultar is not None:
        assunto,grupo,periodo = recorte
        r["recorte"] = list(recorte)
        r["posicoes"] = mascarar({a:dict(posicao=j.posicao,fonte=j.fonte,motivo=j.motivo) for a,j in par.items()})
        if criterio=="presenca":
            # A conferência literal permanece opcional. Nunca resolve uma interpretação.
            if len(caso.get("campos_36",[]))==1 and not conflitos:
                literal=resolver(caso,pareceres,[],consultar=consultar)
                r["debates"]=literal["debates"]
                r["resultado_literal"]=literal["decisao"]
            r.update(decisao="ressalva",situacao="interpretação pendente",
                     motivo="O critério de presença verifica apenas o campo. A interpretação continua aberta.")
        else:
            ids = list(dict.fromkeys(j.fonte for j in par.values()))
            provas = {}
            for k in ids:
                f=caso["fontes"][k]
                provas[k]=dict(origem=f["origem"][:280],leitura=f["leitura"],
                    passagens=list(dict.fromkeys(j.passagem for j in par.values() if j.fonte==k)))
            proposicao=(f"Em que medida as provas sustentam a conclusão proposta sobre {assunto}, "
                        f"{caso['ente']}, grupo {grupo}, referência {periodo}?")
            if hipotese:proposicao="As evidências sustentam esta hipótese? "+hipotese
            comum=mascarar(dict(criterio="suficiencia",tipo="interpretação",proposicao=proposicao,
                  pergunta=caso["pergunta"],conclusao=hipotese or caso["base"]["resposta"],ente=caso["ente"],
                  fonte=ids[0],documentos=provas))
            ativos={a:dict(resumo=pareceres[a]["resumo"][:900]+" · "+j.motivo) for a,j in par.items()}
            r.update(decisao="ressalva",situacao="interpretação pendente",
                     motivo="O debate não confirmou a conclusão interpretativa. Preservar os trechos documentados.")
            if len(comum["pergunta"])<=2400 and 0<len(comum["conclusao"])<=6200:
                try:
                    iniciais={}
                    votos,motivos,falhas=iniciar(consultar,ativos,comum,iniciais)
                    if falhas:
                        r["falhas_iniciais"]=falhas
                    else:
                        d=debater(proposicao," × ".join(ids),votos,motivos,evidencia=True,natureza="norma",
                            consultar=consultar,comum=comum,limite=medidor.opcoes["rodadas"])
                        d.update(criterio=criterio,avaliacoes_iniciais=iniciais,ente=caso["ente"],
                            exercicio=periodo,campo=assunto,documentos=ids,exige_norma=True,
                            leituras=[provas[k]["leitura"] for k in ids])
                        h=d["rodadas"]
                        r.update(debates=[d],houve_debate=len(h)>1,convergiu=bool(h and not d.get("falha")
                                 and h[-1]["dispersao"]<=d["tolerancia"] and d["decisao"]!="limite"))
                        if h:r.update(media_final=h[-1]["media"],dispersao_final=h[-1]["dispersao"])
                        citados={k for v in iniciais.values() if v["score"] is not None for k in v["fontes"]}
                        if d["decisao"]=="suficiente" and r["convergiu"] and citados.intersection(docs):
                            r.update(decisao="suficiente",situacao="convergência com suporte",
                                     motivo="A interpretação segue para conferência de fonte, alcance e vigência.")
                        elif d["decisao"]=="suficiente":
                            d["decisao"]="ressalva"
                            r["motivo"]="Nenhuma passagem normativa examinada pelos participantes ativos."
                except OrcamentoEsgotado as exc:
                    r["motivo"]=str(exc)
            else:
                r["motivo"]="A proposição excede o limite de leitura integral."
    if medidor:
        r["consumo"]=medidor.relatorio()
        if medidor.motivo:
            r.update(decisao="ressalva",situacao="limite",motivo=medidor.motivo)
    if conflitos:
        r["decisao"]="arbitragem"
        r["situacao"]="arbitragem documental"
        r["motivo"]="Conferir documentalmente o conflito factual, independentemente da média."
    return r

def trechos_seguros(caso, rel):
    """Falta de apoio retém a inferência, sem eliminar a evidência originalmente lida."""
    linhas=[]
    for k in dict.fromkeys(v["fonte"] for v in rel.get("posicoes",{}).values()):
        f=caso["fontes"].get(k,{})
        if admissivel(caso,f):
            linhas.append(f"{f['origem']}\n{f['texto'][:1200]}")
    return "\n\n".join(linhas+["As evidências não permitem confirmar a interpretação solicitada."])


def conciliar_ressalvas(caso, limites):
    """Só descartar uma negativa literal refutada pela própria passagem, sem retirar avisos jurídicos."""
    saida=[]
    for l in limites:
        refutado=False
        for item in caso.get("campos_36",[]):
            k=item["fonte"]
            f=caso["fontes"].get(k,{})
            if not admissivel(caso,f) or f["leitura"]!=item["leitura"] or item["ano"] not in f["texto"]:
                continue
            negativo=normal(l)
            literal=normal(item["valor"])
            if (literal and literal in normal(f["texto"]) and literal in negativo
                and re.search(r"\bnao consta na passagem "+re.escape(k.lower())+r"\.\d+\b",negativo)
                and not re.search(r"\b(vigen\w*|juridic\w*|ato|lei|norma|aplicacao|eficacia)\b",negativo)):
                refutado=True
        if not refutado:saida.append(l)
    return saida
