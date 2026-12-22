"""Relaciona os dispositivos municipais lidos aos dados do DRAA retomado."""

import re
from datetime import date, datetime

from .conferencia_temporal_cv import MESES
from .faiss_nacional_cv import prefixos_do_ente
from .leitura_pdfs_ct import contem_clausula_de_vigencia, normalizar, normalizar_ente
from .pendencia_de_custeio import orientar_divisao, parcelas_com_percentual, remissoes_das_parcelas


MESES_NORMALIZADOS = tuple(normalizar(mes) for mes in MESES)
TETO_DA_TAXA = re.compile(r"\btaxa de administracao (?:do servico previdenciario )?e de ate (\d+(?:[.,]\d+)?)\s*%")


def textos_por_assunto(consulta, filtros, ente, textos):
    """Confere o ente tanto nos filtros da chamada quanto na origem de cada resultado."""
    if not ente or ente == "Distrito Federal/DF" or consulta.status != "success" or not textos:
        return {}
    if consulta.name == "consulta_texto" and not filtros.get("norma") and filtros.get("expressao"):
        local = filtros.get("ente", "")
        prefixos = (f"PDF [{ente}] ",)
    elif consulta.name == "consulta_vetorial" and filtros.get("objetivo") == "aliquota_patronal":
        local = filtros.get("ente_da_norma", "")
        nome, _, uf = ente.rpartition("/")
        prefixos = tuple(prefixos_do_ente({"ambito": "municipal", "ente": nome, "uf": uf}))
    else:
        return {}
    if normalizar_ente(local) != normalizar_ente(ente):
        return {}
    return {f: t for f, t in textos.items() if f.startswith(prefixos) and t.strip()}


def explicar_fontes_conjuntas(textos, declaradas, historico):
    explicacoes = []
    leis_dos_tetos = (historico or {}).get("tetos_comparados", {})
    for fonte, texto in textos.items():
        norma = fonte.partition("] ")[2].partition(", art. ")[0]
        rotulo = fonte.rsplit(", p. ", 1)[0]
        if fonte in declaradas:
            explicacoes.append(f"Dispositivo indicado no DRAA para a base de cálculo — {rotulo}.\n{texto.strip()}")
            continue
        if norma in leis_dos_tetos:
            # O resumo histórico já explica o caput anterior, o sucessor e seus efeitos.
            if TETO_DA_TAXA.search(normalizar(texto)) or contem_clausula_de_vigencia(texto):
                continue
            if "plano de custeio definido na avaliacao atuarial do rpps" in normalizar(texto):
                explicacoes.append(f"{rotulo} menciona o plano de custeio definido na avaliação atuarial do RPPS. "
                                   "Esse plano pode ajudar a identificar como as parcelas foram calculadas.")
                continue
        explicacoes.append(f"{fonte}\n{texto.strip()}")
    return explicacoes


def datas_de_publicacao(lei, paginas, ente):
    """Lê datas expressamente ligadas à publicação da lei nos PDFs citados."""
    municipio = re.escape(normalizar(ente).split("/")[0])
    diario = rf"no diario oficial(?: do municipio(?: de {municipio})?)?"
    data_escrita = r"(\d{1,2}º?/\d{1,2}/\d{4}|\d{1,2}º? de [a-z]+ de \d{4})"
    evento = rf"publicada (?:{diario},? (?:em|de)|em)"
    # Uma certidão sem nome se refere à própria norma. Em outro PDF, exija
    # tipo, número e ano para não transferir a data de uma lei para outra.
    tipo, _, numero = normalizar(lei).rpartition(" ")
    nome = r"(?:lei complementar|lc)" if tipo == "lei complementar" else re.escape(tipo)
    identificacao = rf"(?:a )?{nome} (?:n[º°.]? ?)?{re.escape(numero)}(?: foi|,)? "
    datas = set()
    for origem, texto in paginas:
        prefixos = [identificacao + evento]
        if origem == lei:
            prefixos.extend([rf"esta lei(?: complementar)? foi {evento}", rf"publicada {diario},? (?:em|de)",
                             "data (?:de|da) publicacao:"])
        # O início e o fim delimitam uma declaração completa. Entre suas
        # palavras, o PDF pode ter inserido quebras de linha.
        declaracao = "^(?:" + "|".join(prefixos) + ") " + data_escrita + rf"(?: {diario})?\.?$"
        padrao = declaracao.replace(r"\ ", " ").replace(" ", r"\s+")
        linhas = "\n".join(normalizar(linha) for linha in texto.splitlines())
        for valor in re.findall(padrao, linhas, re.MULTILINE):
            valor = " ".join(valor.split()).replace("º", "")
            try:
                if "/" in valor:
                    data_lida = datetime.strptime(valor, "%d/%m/%Y").date()
                else:
                    dia, mes, ano = valor.split(" de ")
                    data_lida = date(int(ano), MESES_NORMALIZADOS.index(mes) + 1, int(dia))
            except ValueError:
                continue
            datas.add(data_lida)
    return datas


def sintese_de_vigencia(pergunta, textos_citados, ente, publicacao=None, historico_artigo=None, artigo_cinco=None):
    """Delimita o que as páginas municipais de custeio citadas demonstram sobre a data pedida."""
    pedido = normalizar(pergunta)
    datas = set(re.findall(r"\b\d{1,2}/\d{1,2}/\d{4}\b", pedido))
    if len(datas) != 1 or "taxa" not in pedido or not re.search(r"\b(?:vigen\w*|vigor)\b", pedido):
        return ""
    try:
        data = datetime.strptime(datas.pop(), "%d/%m/%Y").date()
    except ValueError:
        return ""

    limites = set()
    leis_com_efeitos = set()
    paginas = []
    leu_dobro = False
    outras_disposicoes = False
    for fonte, texto in textos_citados.items():
        rotulo = re.fullmatch(r"PDF \[([^\]]+)\] (.+), art\. .+, p\. \d+", fonte)
        if not rotulo or normalizar(rotulo[1]) != normalizar(ente):
            return ""
        paginas.append((rotulo[2], texto))
        artigo = normalizar(texto)
        teto = TETO_DA_TAXA.search(artigo)
        if teto:
            limites.add((rotulo[2], teto[1]))
        tem_clausula = ("entra em vigor na data de sua publicacao" in artigo
                        and "efeitos a partir do primeiro dia do exercicio financeiro seguinte" in artigo)
        if tem_clausula:
            leis_com_efeitos.add(rotulo[2])
        dobro = re.search(r"\b(?:e|sera) o dobro (?:da|das) contribuic", artigo)
        if dobro:
            leu_dobro = True
        if not (teto or tem_clausula or dobro):
            outras_disposicoes = True
    # As demais páginas continuam citadas e transcritas. Só ampliamos a
    # conferência quando o teto e a cláusula de efeitos pertencem à mesma lei.
    if not limites or (outras_disposicoes and not any(lei in leis_com_efeitos for lei, _ in limites)):
        return ""
    conclusoes = []
    if leu_dobro and not artigo_cinco:
        conclusoes.append("O artigo lido sobre a contribuição do Município traz a regra do dobro.")
    # O histórico apresenta em conjunto os dois tetos cuja sucessão foi confirmada.
    comparados = (historico_artigo or {}).get("tetos_comparados", {})
    for lei, teto in sorted(limites.difference(comparados.items())):
        if len(limites) == 1:
            conclusoes.append(f"A redação lida na {lei} prevê taxa de administração de até {teto}%.")
        else:
            conclusoes.append(f"O texto consultado da {lei} registra teto de {teto}% para a taxa de administração.")
    if len(limites) > 1 and historico_artigo and not comparados:
        conclusoes.append("A sucessão desses tetos na data consultada ficou sem confirmação.")
    for lei in sorted(leis_com_efeitos):
        conclusoes.append(f"A {lei} prevê entrada em vigor na publicação e efeitos a partir do primeiro dia do exercício financeiro seguinte.")
        publicacoes = datas_de_publicacao(lei, paginas, ente)
        if publicacao and publicacao["norma"] == lei and publicacao.get("resumo"):
            conclusoes.append(publicacao["resumo"])
        elif publicacao and publicacao["norma"] == lei and "divergent" in publicacao.get("motivo", ""):
            conclusoes.append(f"Os registros de publicação da {lei} contêm datas divergentes. A data permanece pendente.")
        elif len(publicacoes) == 1:
            conclusoes.append(f"O registro de publicação da {lei} indica {next(iter(publicacoes)):%d/%m/%Y}.")
        elif publicacoes:
            conclusoes.append(f"Os registros de publicação da {lei} contêm datas divergentes. A data permanece pendente.")
        else:
            conclusoes.append(f"A data de publicação da {lei} no Diário Oficial ficou sem comprovação. "
                              "A data junto à assinatura, por si só, não estabelece o início dos efeitos.")
    if historico_artigo:
        return " ".join(conclusoes)
    if artigo_cinco:
        return " ".join([*conclusoes, f"A continuidade do teto da taxa em {data:%d/%m/%Y} exige conferência própria."])
    if outras_disposicoes:
        conclusoes.append(f"O teto e a cláusula de efeitos, por si sós, não confirmam qual redação estava vigente em {data:%d/%m/%Y}.")
    else:
        conclusoes.append(f"As páginas citadas não bastam para confirmar a redação do artigo nem a continuidade do teto em {data:%d/%m/%Y}.")
    return " ".join(conclusoes)


def conferir_composicao_municipal(turno, apoio, textos_citados, paginas_declaradas, pergunta="", publicacao=None,
                                 historico_artigo=None, artigo_cinco=None, *, conjunta=False):
    # Use apenas os artigos municipais citados que a consulta pelo dispositivo
    # declarado no DRAA realmente leu neste turno.
    if not apoio or not textos_citados:
        return False
    resumo_temporal = sintese_de_vigencia(pergunta, textos_citados, apoio.ente, publicacao, historico_artigo, artigo_cinco)
    if not conjunta and not resumo_temporal and any(not t.strip() or paginas_declaradas.get(f) != t
                                   for f, t in textos_citados.items()):
        return False

    # O catálogo entrega somente as linhas do dispositivo naquela página.
    # Transcreva também os parágrafos: podem trazer exceções ou indicar uma taxa.
    resposta = [] if conjunta else [f"{fonte}\n{texto.strip()}" for fonte, texto in textos_citados.items()]
    if resumo_temporal:
        resposta.insert(0, resumo_temporal)

    # O resumo já foi conferido para este ente e exercício. Preserve os valores
    # por plano e identifique separadamente a norma declarada para a base de cálculo.
    linhas = apoio.resumo.splitlines()
    # A linha de total já o identifica. Seu rótulo interno entre parênteses
    # poderia ser lido como se o total fosse mais uma parcela do ente.
    quadro = [linha.removesuffix(" (Ente Federativo - Total)") for linha in linhas if "Norma declarada:" not in linha]
    declaracoes = [linha for linha in linhas if "Norma declarada:" in linha]
    limitacoes = []
    if quadro:
        demonstrativo = apoio.referencia_envio or "DRAA"
        resposta.extend([f"Composição declarada no plano de custeio do {demonstrativo}:", *quadro])
    else:
        limitacoes.append("O plano de custeio do DRAA não forneceu um quadro conferido para este turno.")
    if declaracoes:
        resposta.extend(["Referência declarada no DRAA para a base de cálculo:", *declaracoes])
    if conjunta:
        resposta.extend(explicar_fontes_conjuntas(textos_citados, paginas_declaradas, historico_artigo))
        if (historico_artigo or {}).get("tetos_comparados"):
            resposta.append(historico_artigo["resumo"])

    trecho = normalizar(" ".join(textos_citados.values()))
    regra_do_dobro = re.search(r"\b(?:e|sera) o dobro (?:da|das) contribuic", trecho)
    menciona_parcelas = re.search(r"%|por cento|percentua|taxa|administrativ|parcelas? patronais|composicao", trecho)
    if resumo_temporal or (conjunta and TETO_DA_TAXA.search(trecho)):
        limite = ("Os percentuais por plano são os declarados no DRAA. O teto, por si só, não comprova "
                  "a fixação da parcela do ente nem a aplicação efetiva da taxa pelo percentual máximo.")
    elif regra_do_dobro and not menciona_parcelas:
        limite = "A regra do dobro não discrimina a divisão entre a parcela do ente e a taxa de administração."
    else:
        limite = ("A correspondência entre as parcelas declaradas no DRAA e as condições "
                  "do dispositivo exige conferência específica.")
    remissoes = remissoes_das_parcelas(textos_citados)
    parcelas = parcelas_com_percentual(textos_citados)
    lacuna_na_divisao = (remissoes or resumo_temporal or TETO_DA_TAXA.search(trecho)
                         or (regra_do_dobro and not menciona_parcelas)
                         or (parcelas and "  Componente — Taxa de Administração:" in apoio.custeio))
    if lacuna_na_divisao and len(parcelas) < 2:
        resposta.append(orientar_divisao(apoio.ente, remissoes, parcelas))
    turno.resposta = "\n".join(resposta)
    turno.limitacoes = [*limitacoes, limite]
    if not historico_artigo and not artigo_cinco:
        turno.limitacoes.append("A consulta não confirmou a vigência da redação no exercício.")
    elif conjunta and regra_do_dobro and not artigo_cinco:
        turno.limitacoes.append("A conferência histórica da taxa de administração não confirmou a vigência da redação "
                                "do artigo indicado para a contribuição patronal na data do envio.")
    elif regra_do_dobro and not artigo_cinco:
        turno.limitacoes.append("A redação do art. 5º sobre a regra do dobro ainda exige conferência histórica própria.")
    return True
