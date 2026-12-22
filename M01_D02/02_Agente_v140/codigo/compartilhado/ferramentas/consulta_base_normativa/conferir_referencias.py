"""Confere páginas de PDFs e trechos do FAISS com o material retornado neste turno."""

import json
import re
from typing import TextIO

from ..cadprev.calculo_patronal import conta_patronal
from .artigos_dos_trechos import ROTULO_NACIONAL, conferir_fontes_dos_artigos, textos_entregues
from .clausula_de_vigencia import completar_clausula
from .composicao_do_total_df import (
    ARTIGO_59, ARTIGO_ALTERADOR, conferir_composicao_do_df, paginas_da_regra_do_df, recuperar_custeio_parcial_df,
)
from .composicao_patronal_municipal import TETO_DA_TAXA, conferir_composicao_municipal, textos_por_assunto
from .fontes_draa_da_conversa import apoio_draa_da_conversa
from .historico_artigo_5 import conferir_artigo_cinco
from .historico_do_artigo import alvo_explicito, conferir_historico, data_do_teto_no_quadro, ler_alteradora, trecho_da_alteradora
from .intervalos_de_paginas import chave_da_pagina, conferir_intervalos
from .leitura_pdfs_ct import blocos_do_pdf, normalizar
from .pendencia_de_custeio import orientar_divisao, parcelas_com_percentual, remissoes_das_parcelas
from .publicacao_no_diario import conferir_publicacao
from .sintese_da_busca import proposta_apos_repeticao
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from compartilhado.saida_estruturada import RespostaPrevidenciaria
from pydantic import ValidationError

# Cada referência identifica uma página. Aceita as grafias p., pág. e página.
MARCA_PAGINA = r"(?:pp?\.|p[áa]g(?:ina)?s?\.?)"
CITACAO = re.compile(
    r"\b(?:LC|Lei Complementar)\s+(?:n[.º°]+\s*)?(?P<lei>\d+/\d{4}),\s*"
    r"(?:art\.|artigo)\s*(?P<artigo>\d+(?:-[A-Z]+)?)(?:[º°])?"
    r"(?:,\s*(?:inciso\s+)?(?P<inciso>[IVXLCDM]+))?,\s*"
    rf"{MARCA_PAGINA}\s*(?P<pagina>\d+)\b"
    r"(?!\s*(?:[-‐‑‒–—/,]|a\b|até\b|e\b)\s*\d)",
    re.IGNORECASE,
)
PAGINA = re.compile(rf"\b(?:{MARCA_PAGINA}|fls?\.)\s*(?:n[º°.]\s*)?\d", re.IGNORECASE)
# Fonte qualificada pelo ente, exatamente como foi devolvida pelo catálogo de PDFs.
PDF_DO_CATALOGO = re.compile(
    r"PDF \[[^]\n]+\] [^\n;]+?, art\. \d+(?:-[A-Z])?(?:, inciso [IVXLCDM]+)?, p\. [1-9]\d*"
    r"(?!\d|\s*(?:[-‐‑‒–—/,]|a\b|até\b|e\b)\s*\d)"
)
CITACAO_ABREVIADA_PDF = re.compile(
    r"\bno\s+PDF\s+da\s+LC\s+(?P<lei>\d+/\d{4})\s*,\s*"
    r"(?:na\s+)?página\s+(?P<pagina>[1-9][0-9]*)\b"
    r"(?!\.\d|\s*(?:[-‐‑‒–—/,+:]|a\b|à\b|até\b|e\b|ou\b)\s*\d)",
    re.IGNORECASE,
)
CITACAO_PAGINA_EM_FRASE = re.compile(
    r"(?:^|(?<=[.!?;]))\s*(?:em separado[,:]\s*)?(?:o\s+(?:cabeçalho\s+do\s+)?)?"
    r"art\.\s*(?P<artigo>\d+(?:-[A-Z]+)?)\s+da\s+LC\s+(?P<lei>\d+/\d{4})"
    r"\s+aparece\s+na\s+página\s+(?P<pagina>[1-9]\d*)\s+do\s+PDF"
    r"(?=\s*(?:\Z|[.;!?]))",
    re.IGNORECASE | re.MULTILINE,
)

CITACAO_TRECHO = re.compile(
    r"\b(?:LC|Lei Complementar)\s+(?P<lei>\d+/\d{4}),\s*trecho\s+(?P<numero>\d+)\b",
    re.IGNORECASE,
)

# O modelo pode identificar a lei e a página numa frase e o artigo no campo fontes.
PAGINA_DO_TRECHO = re.compile(
    r"(?:^|(?<=[.!?;]))\s*O trecho (?:disponível )?da (?:LC|Lei Complementar) "
    r"(?:n[.º°o]*\s*)?(?P<lei>[\d.]+/\d{4}) (?:está|consta) na página "
    r"(?P<pagina>[1-9]\d*) do PDF(?=\s*(?:[.!?](?!\d)|$))", re.I,
)


def catalogar_fontes_do_contexto(texto: str) -> dict[str, str]:
    """Relaciona cada código da bibliografia do contexto aos links ali registrados."""
    bibliografia = texto.partition("<fontes>")[2].partition("</fontes>")[0]
    fontes = {}
    for entrada in re.split(r"(?=^\[F\d+\] )", bibliografia, flags=re.MULTILINE):
        cabecalho = re.match(r"(\[F\d+\]) ", entrada)
        if cabecalho:
            rotulo = f"Contexto {cabecalho[1]}"
            links = re.findall(r"^https?://\S+", entrada, re.MULTILINE)
            descricao = " ".join(entrada[cabecalho.end():].partition("\nhttp")[0].split())
            titulo = re.split(r" \(|, arts?\. |(?<=[a-zà-ÿ0-9”])\. ", descricao, maxsplit=1)[0].rstrip(".")
            fontes[rotulo] = " — ".join([rotulo, titulo, *links])
    return fontes


def configurar_fontes_do_contexto(modulo):
    global FONTES_DO_CONTEXTO, PORTABILIDADE_ABERTA_F3
    FONTES_DO_CONTEXTO = catalogar_fontes_do_contexto(modulo["CONTEXTO"])
    PORTABILIDADE_ABERTA_F3 = modulo["PORTABILIDADE_ABERTA_F3"]


def rotulo_da_fonte(citacao: re.Match) -> str:
    rotulo = f"LC {citacao['lei']}, art. {citacao['artigo'].upper()}"
    if citacao["inciso"]:
        rotulo += f", inciso {citacao['inciso'].upper()}"
    return f"{rotulo}, p. {int(citacao['pagina'])}"


def tem_pagina_sem_referencia(texto: str, paginas: set[str], propostas_pdf: set[str]) -> bool:
    """Verifica cada menção de página no texto sem mudar a resposta do modelo."""
    def conferir_frase(mencao: re.Match) -> str:
        fonte = f"LC {mencao['lei']}, art. {mencao['artigo'].upper()}, p. {mencao['pagina']}"
        if fonte in paginas and fonte in propostas_pdf:
            return " "
        return mencao.group()

    def completar_abreviada(mencao: re.Match) -> str:
        lei = f"LC {mencao['lei']}, "
        pagina = f", p. {mencao['pagina']}"
        fontes = [fonte for fonte in paginas if fonte.startswith(lei) and fonte.endswith(pagina)]
        if len(fontes) == 1 and fontes[0] in propostas_pdf:
            return fontes[0]
        return mencao.group()

    # As citações completas já passaram pela conferência de lei, dispositivo e página.
    def conferir_pagina_do_trecho(mencao: re.Match) -> str:
        norma = f"lc {mencao['lei'].replace('.', '')}, "
        fim = f", p. {mencao['pagina']}"
        origens, citadas = set(), set()
        for rotulo in paginas:
            ente, _, nome = rotulo.rpartition("] ")
            chave = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", chave_da_pagina(nome))
            if chave.startswith(norma) and chave.endswith(fim):
                origens.add(ente)
                if rotulo in propostas_pdf:
                    citadas.add(rotulo)
        return " " if len(origens) == 1 and len(citadas) == 1 else mencao.group()

    texto_para_conferencia = PAGINA_DO_TRECHO.sub(conferir_pagina_do_trecho, texto)
    texto_para_conferencia = CITACAO_PAGINA_EM_FRASE.sub(conferir_frase, texto_para_conferencia)
    texto_para_conferencia = CITACAO_ABREVIADA_PDF.sub(completar_abreviada, texto_para_conferencia)
    restante = CITACAO.sub(" ", PDF_DO_CATALOGO.sub(" ", texto_para_conferencia))
    return PAGINA.search(restante) is not None


def recuperar_turno_duplicado(texto: str) -> RespostaPrevidenciaria | None:
    """Aceita duas cópias textuais do mesmo objeto, com espaço JSON opcional entre elas."""
    espacos_json = " \t\r\n"
    texto = texto.strip(espacos_json)
    try:
        objeto, fim = json.JSONDecoder().raw_decode(texto)
    except (ValueError, RecursionError):
        return None

    primeira_copia = texto[:fim]
    restante = texto[fim:].lstrip(espacos_json)
    if not isinstance(objeto, dict) or restante != primeira_copia:
        return None

    try:
        return RespostaPrevidenciaria.model_validate_json(primeira_copia)
    except ValidationError:
        return None


def registrar_diagnostico_referencia(mensagem: AIMessage, arquivo: TextIO) -> None:
    vinculos = mensagem.response_metadata.get("fontes_draa_por_descricao")
    if vinculos:
        print("Descrição do DRAA e fonte de custeio conferida:", json.dumps(vinculos, ensure_ascii=False),
              file=arquivo, flush=True)
    proposta = mensagem.response_metadata.get("resposta_antes_da_leitura_dirigida")
    if proposta:
        print("Resposta que alegava ausência da norma recuperada:", json.dumps(proposta, ensure_ascii=False),
              file=arquivo, flush=True)
    repeticao = mensagem.response_metadata.get("sintese_apos_repeticao")
    if repeticao:
        print("Síntese após pedido repetido de PDF:", json.dumps(repeticao, ensure_ascii=False), file=arquivo, flush=True)
    vigencia = mensagem.response_metadata.get("clausula_de_vigencia")
    if vigencia:
        print("Cláusula de vigência:", json.dumps(vigencia, ensure_ascii=False), file=arquivo, flush=True)
    publicacao = mensagem.response_metadata.get("publicacao_no_diario")
    if publicacao:
        print("Publicação no Diário Oficial:", json.dumps(publicacao, ensure_ascii=False), file=arquivo, flush=True)
    artigo_cinco = mensagem.response_metadata.get("historico_artigo_5")
    if artigo_cinco:
        print("Histórico do art. 5º:", json.dumps(artigo_cinco, ensure_ascii=False), file=arquivo, flush=True)
    historico_artigo = mensagem.response_metadata.get("historico_do_artigo")
    if historico_artigo:
        print("Histórico do artigo:", json.dumps(historico_artigo, ensure_ascii=False), file=arquivo, flush=True)
    municipal = mensagem.response_metadata.get("conferencia_composicao_municipal")
    if municipal:
        print("Conferência do artigo municipal e da origem dos componentes do DRAA.", file=arquivo)
        print(json.dumps(municipal, ensure_ascii=False, indent=2), file=arquivo, flush=True)
    composicao = mensagem.response_metadata.get("conferencia_composicao_df")
    if composicao:
        print("Conferência do art. 59 e da origem dos componentes.", file=arquivo)
        print(json.dumps(composicao, ensure_ascii=False, indent=2), file=arquivo, flush=True)
    diagnostico = mensagem.response_metadata.get("diagnostico_referencia")
    if diagnostico is not None:
        print("Diagnóstico da referência rejeitada", file=arquivo)
        print(json.dumps(diagnostico, ensure_ascii=False, indent=2), file=arquivo, flush=True)


def referencias_do_pdf(consulta: ToolMessage, arquivos=None) -> tuple[dict[str, str], dict[str, str]]:
    """Relaciona o texto e as grafias aceitas ao cabeçalho entregue para cada página."""
    textos_por_pagina = {}
    formas_de_citar = {}
    paginas = set(consulta.artifact or [])
    for cabecalho, arquivo, texto in blocos_do_pdf(consulta.text, paginas):
        textos_por_pagina[cabecalho] = texto
        rotulos = [cabecalho]
        # Só as leis complementares do DF recebem o título curto “LC ...” no catálogo local.
        if consulta.name == "consulta_texto" and consulta.status == "success" and cabecalho.startswith("LC "):
            rotulos.append(f"PDF [Distrito Federal] {cabecalho}")
        for rotulo in rotulos:
            if arquivos is not None and consulta.name == "consulta_texto" and consulta.status == "success" and arquivo:
                arquivos.setdefault(arquivo, {})[chave_da_pagina(rotulo)] = (cabecalho, texto)
            formas_de_citar[rotulo] = cabecalho
            for traco in ("—", "–", "-"):
                formas_de_citar[f"{rotulo} {traco} {arquivo}"] = cabecalho
                formas_de_citar[f"{rotulo} {traco} Arquivo: {arquivo}"] = cabecalho
    return textos_por_pagina, formas_de_citar


def conferir_referencias(mensagem: AIMessage, historico: list[BaseMessage]) -> AIMessage:
    if not mensagem.tool_calls:
        return conferir_resposta(mensagem, historico)
    proposta = proposta_apos_repeticao(mensagem, historico)
    if proposta is None:
        return mensagem
    # O mesmo conferidor monta a resposta a partir dos documentos. Havendo uma
    # pendência no histórico ou na publicação, repasse o pedido original ao grafo.
    final = conferir_resposta(proposta, historico)
    meta = final.response_metadata
    if (not meta.get("conferencia_composicao_municipal")
            or meta.get("historico_artigo_5", {}).get("resultado") != "redacao_original_sustentada"
            or meta.get("historico_do_artigo", {}).get("resultado") != "sem_alteracao_localizada"
            or meta.get("publicacao_no_diario", {}).get("resultado") != "confirmada"):
        return mensagem
    return final.model_copy(update={"response_metadata": {
        **meta, "sintese_apos_repeticao": mensagem.tool_calls[0],
    }})


def responder_com_quadro_declarado(turno, apoio, pergunta):
    """Usa só os dados conferidos do DRAA quando falta um trecho normativo."""
    pergunta_sobre_base = "base de calculo" in normalizar(pergunta)
    if apoio.base_declarada:
        base = (apoio.base_declarada + "\nA busca não recuperou o texto do dispositivo indicado para a base de cálculo."
                "\nSem esse texto, fica pendente verificar se a norma descreve essa base e se fixa algum percentual.")
        secoes = (base, apoio.custeio) if pergunta_sobre_base else (apoio.custeio, base)
        turno.resposta = "\n\n".join(secao for secao in secoes if secao)
        if apoio.custeio:
            turno.limitacoes.append("A busca não confirmou o fundamento legal dos percentuais declarados.")
        momento = "na data do envio" if apoio.referencia_envio else "à época do DRAA"
        turno.limitacoes.append(f"Permanece pendente confirmar a redação vigente {momento}.")
    elif pergunta_sobre_base:
        turno.resposta = ("Os dados conferidos do DRAA não identificam a norma declarada para a base "
                          "de cálculo do ente.\n\n" + apoio.custeio)
        turno.limitacoes.append("Faltam o texto do dispositivo e a confirmação de sua vigência.")
    else:
        turno.resposta = apoio.resumo
        turno.limitacoes.append("A busca documental deste turno não confirmou o fundamento legal do total.")
        if apoio.referencia_envio and any(f.startswith("CSV CADPREV — ") for f in apoio.fontes):
            turno.limitacoes.append("Permanece pendente localizar o dispositivo que sustenta o total e as "
                                     "parcelas e confirmar sua redação vigente na data do envio.")
    if not pergunta_sobre_base and "  Componente — Taxa de Administração:" in apoio.custeio:
        turno.resposta += "\n" + orientar_divisao(apoio.ente)


def conferir_portabilidade_aberta(pergunta, turno, fontes_contextuais, conferidas, textos):
    """Reconstrói a parte sustentada pela F3 e pelos parágrafos citados aplicáveis ao segmento."""
    consulta = normalizar(pergunta)
    if not (re.search(r"\bportabilidade\b", consulta) and re.search(r"\babert[oa]s?\b|\beapc\b", consulta)):
        return False
    if turno.regime != "RPC" or re.search(r"\b(?:fechad[oa]s?|efpc|rpps|rgps)\b", consulta):
        return False

    # Uma restrição explícita ao acervo impede usar a base conceitual como substituta.
    so_acervo = re.search(r"\b(?:somente|apenas|exclusivamente|so)\b.{0,45}\b(?:faiss|indice|acervo|trechos|pdfs?)\b"
                          r"|\bsem (?:usar |consultar )?(?:o )?contexto\b", consulta)
    f3 = FONTES_DO_CONTEXTO["Contexto [F3]"]
    # Só use a F3 quando ela constar entre as fontes já validadas deste turno.
    if fontes_contextuais and f3 not in fontes_contextuais:
        return False
    usar_f3 = f3 in fontes_contextuais and not so_acervo
    partes = [" ".join(PORTABILIDADE_ABERTA_F3.split())] if usar_f3 else []
    fontes = [f3] if usar_f3 else []
    for referencia in conferidas:
        rotulo = referencia.partition(" — ")[0]
        corpo = textos.get(rotulo, "").partition("\n")[2]
        for paragrafo in corpo.split("\n\n"):
            literal = " ".join(paragrafo.replace("*", "").split())
            texto = normalizar(literal)
            # Exija uma menção que situe a operação no segmento aberto. O nome da
            # entidade receptora ou a lista de destinos de um plano fechado não bastam.
            if ("portabilidade" in texto and "~~" not in texto
                    and not re.search(r"\bfechad[oa]s?\b", texto)
                    and re.search(r"\b(?:entre planos (?:de previdencia (?:complementar )?)?abertos?"
                                  r"|entre planos de previdencia (?:complementar )?aberta"
                                  r"|(?:nos|aos) planos (?:abertos|de previdencia (?:complementar )?aberta)"
                                  r"|no segmento aberto|na previdencia complementar aberta)\b", texto)):
                partes.append(literal)
                fontes.append(referencia)
    if not partes:
        if not (conferidas or so_acervo):
            return False
        partes.append("Os trechos citados não confirmaram as condições da portabilidade entre planos abertos.")
    turno.resposta = "\n\n".join(dict.fromkeys(partes))
    turno.fontes = list(dict.fromkeys(fontes))
    turno.limitacoes = []
    if not any(f != f3 for f in fontes):
        turno.limitacoes.append("Faltou um trecho aplicável que detalhe as condições da operação entre planos abertos.")
    return True


def conferir_resposta(mensagem: AIMessage, historico: list[BaseMessage]) -> AIMessage:
    try:
        turno = RespostaPrevidenciaria.model_validate_json(mensagem.text)
    except ValidationError as erro:
        turno = recuperar_turno_duplicado(mensagem.text)
        if turno is None:
            # O TXT precisa do conteúdo e do erro da primeira validação, antes do descarte.
            diagnostico = {
                "conteudo_recebido": mensagem.content,
                "erros_pydantic": erro.errors(include_input=False, include_url=False),
            }
            if not isinstance(mensagem.content, str):
                diagnostico["texto_validado"] = str(mensagem.text)
            if mensagem.invalid_tool_calls:
                diagnostico["chamadas_invalidas"] = mensagem.invalid_tool_calls
            if motivo := mensagem.response_metadata.get("finish_reason"):
                diagnostico["motivo_termino"] = motivo

            metadados = {**mensagem.response_metadata, "diagnostico_formato": diagnostico}
            return mensagem.model_copy(update={"content": "", "response_metadata": metadados})

        metadados = {**mensagem.response_metadata, "turno_duplicado_recuperado": True}
        mensagem = mensagem.model_copy(update={"response_metadata": metadados})

    consultas = []
    filtros_do_turno = {}
    pergunta = ""
    chamadas_dirigidas = set()
    entes_dos_artigos = {}
    fontes_do_cadastro = set()
    rodapes_cadprev = []
    chamadas_com_rodape_combinado = set()
    for item in reversed(historico):
        if isinstance(item, HumanMessage):
            pergunta = item.text
            break
        if isinstance(item, AIMessage):
            filtros_do_turno.update({c["id"]: c["args"] for c in item.tool_calls})
        if isinstance(item, AIMessage) and item.response_metadata.get("norma_identificada"):
            chamadas_dirigidas.update(c["id"] for c in item.tool_calls if c["name"] == "consulta_texto")
        if isinstance(item, AIMessage) and item.response_metadata.get("artigo_do_draa"):
            for chamada in item.tool_calls:
                if chamada["name"] == "consulta_texto" and chamada["args"].get("norma"):
                    entes_dos_artigos[chamada["id"]] = chamada["args"].get("ente")
        if isinstance(item, ToolMessage) and item.name in {"consulta_texto", "consulta_vetorial"}:
            consultas.append(item)
        if isinstance(item, ToolMessage) and item.name in {"identificar_municipio", "consulta_api_cadprev", "consulta_csv_cadprev"} and isinstance(item.artifact, dict):
            fontes_do_cadastro.update(item.artifact.get("fontes", []))
            # O histórico é lido de trás para frente. O rodapé combinado do CSV
            # já cobre a chamada da API que originou esse complemento.
            if origem := item.artifact.get("chamada_api_combinada"):
                chamadas_com_rodape_combinado.add(origem)
            rodape = item.artifact.get("rodape_cadprev")
            if rodape and item.tool_call_id not in chamadas_com_rodape_combinado:
                rodapes_cadprev.append(rodape)

    # Na continuação jurídica, os links do DRAA anterior documentam o quadro
    # declarado. Os artigos continuam sujeitos à busca documental deste turno.
    apoio = apoio_draa_da_conversa(historico, turno) if consultas else None
    if apoio:
        fontes_do_cadastro.update(apoio.fontes)

    paginas = set()
    textos_pdf = {}
    paginas_declaradas = {}
    tematicas = {}
    paginas_dirigidas = {}
    formas_de_citar_pdf = {}
    arquivos_do_turno = {}
    trechos = {}
    textos = {}
    for consulta in consultas:
        if isinstance(consulta.artifact, dict):
            fontes = consulta.artifact["fontes"]
            trechos.update(fontes)
            textos_da_consulta = textos_entregues(consulta.text, fontes)
            textos.update(textos_da_consulta)
        else:
            paginas.update(consulta.artifact or [])
            textos_da_consulta, rotulos_da_consulta = referencias_do_pdf(consulta, arquivos_do_turno)
            if consulta.tool_call_id in chamadas_dirigidas and consulta.status == "success":
                paginas_dirigidas.update(textos_da_consulta)
            ente = entes_dos_artigos.get(consulta.tool_call_id)
            if ente and consulta.name == "consulta_texto" and consulta.status == "success":
                paginas_declaradas.update({f: t for f, t in textos_da_consulta.items()
                                           if f.startswith(f"PDF [{ente}] ")})
            textos_pdf.update(textos_da_consulta)
            formas_de_citar_pdf.update(rotulos_da_consulta)
        if apoio and not consulta.text.startswith(("Consulta incompleta", "Limite de texto")):
            filtros = filtros_do_turno.get(consulta.tool_call_id, {})
            tematicas.update(textos_por_assunto(consulta, filtros, apoio.ente, textos_da_consulta))

    if apoio and apoio.mesmo_turno and apoio.ente == "Distrito Federal/DF" and not trechos:
        # O DRAA e o caput verificados bastam para conferir a composição mesmo
        # quando o modelo omite os PDFs ou atribui a divisão ao artigo.
        documentos_df = textos_pdf
        if not turno.fontes:
            # O lote local pode incluir buscas temáticas além do artigo e de sua alteração.
            documentos_df = {f: t for f, t in textos_pdf.items() if ARTIGO_59.fullmatch(f) or ARTIGO_ALTERADOR.fullmatch(f)}
        regras = paginas_da_regra_do_df(documentos_df)
        if regras and apoio.custeio:
            mensagem = mensagem.model_copy(update={"response_metadata": {
                **mensagem.response_metadata, "proposta_antes_da_composicao": turno.model_dump()}})
            turno.regime = "RPPS"
            turno.assunto = "Custeio e contribuições"
            turno.fontes = regras
            turno.resposta = apoio.custeio
            turno.limitacoes = []

    # A leitura dirigida pode ter encontrado a norma mesmo se o modelo responder
    # que ela está ausente. Nesse caso, entregue os dispositivos que a ferramenta leu.
    pdfs_lidos = [c for c in consultas if c.name == "consulta_texto" and c.artifact]
    leitura_dirigida = bool(pdfs_lidos) and all(c.tool_call_id in chamadas_dirigidas and c.status == "success"
                                                and not c.text.startswith("Limite de texto") for c in pdfs_lidos)
    if (leitura_dirigida and not trechos and textos_pdf and not apoio and not fontes_do_cadastro
            and not any(f in formas_de_citar_pdf for f in turno.fontes)
            and re.search(r"\bnao (?:\w+ ){0,3}(?:localiz|encontr|recuper)", normalizar(turno.resposta))):
        mensagem = mensagem.model_copy(update={"response_metadata": {
            **mensagem.response_metadata, "resposta_antes_da_leitura_dirigida": turno.model_dump()}})
        turno.fontes = list(textos_pdf)
        turno.resposta = "\n".join(f"{f}\n{t}" for f, t in textos_pdf.items())
        turno.limitacoes = []

    # A cópia de leitura também aceita separadores que vieram escritos como barra e n.
    texto_para_conferencia = turno.resposta.replace("\r\n", "\n").replace(r"\r\n", "\n").replace(r"\n", "\n")
    # A origem de páginas e trechos também precisa ser conferida nas limitações.
    texto_com_paginas = "\n".join([texto_para_conferencia, *turno.limitacoes])
    fontes_originais = list(turno.fontes)
    fontes, texto_com_paginas, intervalo_invalido, textos_dos_intervalos = conferir_intervalos(
        turno.fontes, texto_com_paginas, arquivos_do_turno
    )
    turno.fontes = [formas_de_citar_pdf.get(fonte, fonte) for fonte in fontes]
    if apoio and apoio.fontes_por_descricao:
        turno.fontes = [apoio.fontes_por_descricao.get(fonte, fonte) for fonte in turno.fontes]
        mensagem = mensagem.model_copy(update={"response_metadata": {
            **mensagem.response_metadata, "fontes_draa_por_descricao": apoio.fontes_por_descricao}})
    # Reúna o artigo indicado para a base e os trechos sobre a composição. Todos
    # passam pela mesma validação de referência das citações propostas pelo modelo.
    if paginas_declaradas and tematicas and apoio.custeio and apoio.base_declarada:
        complementos = [f for f, t in tematicas.items() if TETO_DA_TAXA.search(normalizar(t))
                        or parcelas_com_percentual({f: t}) or remissoes_das_parcelas({f: t})]
        if complementos or any(f.partition(" — ")[0] in tematicas for f in turno.fontes):
            turno.fontes = list(dict.fromkeys([*turno.fontes, *paginas_declaradas, *complementos]))
    citadas = list(turno.fontes)
    citadas.extend(formas_de_citar_pdf.get(m[0], m[0]) for m in PDF_DO_CATALOGO.finditer(texto_com_paginas))
    prosa_restante = PDF_DO_CATALOGO.sub(" ", texto_com_paginas)
    for padrao in (CITACAO, CITACAO_TRECHO, re.compile(ROTULO_NACIONAL)):
        citadas.extend(m.group() for m in padrao.finditer(prosa_restante))
    fontes_contextuais = []
    conferidas = []
    propostas_conferidas = set()
    aviso = ""
    fontes_parciais = []
    for citada in ([intervalo_invalido] if intervalo_invalido else citadas):
        if citada in fontes_do_cadastro:
            if citada not in fontes_contextuais:
                fontes_contextuais.append(citada)
            continue
        rotulo, separador, link = citada.strip().partition(" — ")
        if rotulo in FONTES_DO_CONTEXTO:
            fonte = FONTES_DO_CONTEXTO[rotulo]
            # Também aceite o código seguido apenas de um URL cadastrado para esse código.
            _, titulo, *links_cadastrados = fonte.split(" — ")
            if separador and citada.strip() != fonte and link not in [titulo, *links_cadastrados]:
                aviso = f"A referência indicada para {rotulo} diverge da bibliografia do contexto."
                mensagem = mensagem.model_copy(update={"response_metadata": {
                    **mensagem.response_metadata, "diagnostico_referencia": {
                        "referencia_rejeitada": citada, "referencia_cadastrada": fonte,
                    },
                }})
                break
            if fonte not in fontes_contextuais:
                fontes_contextuais.append(fonte)
            continue
        pagina = CITACAO.fullmatch(rotulo)
        trecho = CITACAO_TRECHO.fullmatch(rotulo)
        if PDF_DO_CATALOGO.fullmatch(citada):
            fonte = citada
            encontrada = fonte in paginas
        elif pagina and not separador:
            fonte = rotulo_da_fonte(pagina)
            encontrada = fonte in paginas
        elif re.fullmatch(ROTULO_NACIONAL, rotulo):
            fonte = rotulo
            encontrada = fonte in trechos and (not separador or link == trechos[fonte])
            if encontrada:
                fonte += f" — {trechos[rotulo]}"
        elif trecho:
            fonte = f"LC {trecho['lei']}, trecho {int(trecho['numero'])}"
            encontrada = fonte in trechos and (not separador or link == trechos[fonte])
            if encontrada:
                fonte += f" — {trechos[fonte]}"
        else:
            aviso = ("O intervalo citado não foi confirmado para o mesmo dispositivo e arquivo neste turno."
                     if intervalo_invalido else
                     "Fonte sem identificação conferível no contexto, nos PDFs ou nos trechos do índice.")
            diagnostico = {
                "referencia_rejeitada": citada,
                "resposta_original": turno.resposta,
                "referencias_propostas": fontes_originais,
                "limitacoes_propostas": list(turno.limitacoes),
                "paginas_recuperadas_no_turno": sorted(paginas),
                "trechos_recuperados_no_turno": dict(sorted(trechos.items())),
            }
            metadados = {**mensagem.response_metadata, "diagnostico_referencia": diagnostico}
            mensagem = mensagem.model_copy(update={"response_metadata": metadados})
            break
        if not encontrada:
            aviso = f"Referência não encontrada nos trechos deste turno: {citada}."
            if apoio and not intervalo_invalido and (pagina or PDF_DO_CATALOGO.fullmatch(citada)):
                # A síntese usa apenas páginas associadas ao arquivo e ao texto de uma leitura bem-sucedida.
                lidas = {rotulo: texto for c in consultas
                         if c.name == "consulta_texto" and c.status == "success" and isinstance(c.artifact, list)
                         for rotulo, arquivo, texto in blocos_do_pdf(c.text, c.artifact) if arquivo}
                fontes_parciais = recuperar_custeio_parcial_df(turno, apoio, lidas)
                if fontes_parciais:
                    turno.limitacoes.append(aviso)
                    diagnostico = {"referencia_rejeitada": citada, "paginas_conferidas": fontes_parciais}
                    mensagem = mensagem.model_copy(update={"response_metadata": {
                        **mensagem.response_metadata, "diagnostico_referencia": diagnostico}})
            break
        if citada in turno.fontes:
            propostas_conferidas.add(fonte)
        if fonte not in conferidas:
            conferidas.append(fonte)

    # No caso conjunto, a resposta será reconstruída a partir dos textos
    # conferidos. O vínculo de cada artigo virá da própria página ou do bloco
    # do índice, mesmo se a prosa do modelo misturar referências dos dois formatos.
    rotulos = {f.partition(" — ")[0] for f in conferidas}
    elegiveis = {**tematicas, **paginas_declaradas}
    evidencias = {**textos, **textos_pdf, **textos_dos_intervalos}
    conjunta = bool(apoio and apoio.custeio and apoio.base_declarada and rotulos & paginas_declaradas.keys()
                    and rotulos & (tematicas.keys() - paginas_declaradas.keys())
                    and set(fontes_contextuais) <= fontes_do_cadastro
                    and all(f in elegiveis and elegiveis[f] == evidencias.get(f) for f in rotulos))
    if aviso:
        fontes_contextuais.clear()
        conferidas = fontes_parciais
    elif tem_pagina_sem_referencia(texto_com_paginas, paginas, propostas_conferidas):
        aviso = "A resposta indicou uma página fora do formato de referência que permite conferi-la."
        diagnostico_pagina = {
            "resposta_original": turno.resposta,
            "referencias_propostas": fontes_originais,
            "limitacoes_propostas": list(turno.limitacoes),
            "paginas_recuperadas_no_turno": sorted(paginas),
        }
        metadados = {**mensagem.response_metadata, "diagnostico_pagina": diagnostico_pagina}
        mensagem = mensagem.model_copy(update={"response_metadata": metadados})
        # A prosa será substituída pelo aviso. Exiba só as fontes propostas no campo fontes.
        conferidas = [fonte for fonte in conferidas if fonte in propostas_conferidas]
    elif (consultas and all(c.name == "consulta_vetorial" for c in consultas)
          and conferir_portabilidade_aberta(pergunta, turno, fontes_contextuais, conferidas, textos)):
        turno.limitacoes.extend(c.text for c in consultas if c.status == "error" or c.text.startswith("Consulta incompleta"))
        return mensagem.model_copy(update={"content": turno.model_dump_json()})
    elif trechos and not conjunta:
        conferidas, diagnostico = conferir_fontes_dos_artigos(
            texto_para_conferencia, textos if textos.keys() == trechos.keys() else {}, trechos, conferidas,
            paginas_do_turno=paginas,
        )
        if diagnostico:
            metadados = {**mensagem.response_metadata, "conferencia_artigos": diagnostico}
            mensagem = mensagem.model_copy(update={"response_metadata": metadados})

    falhas = [c.text for c in consultas if c.text.startswith("Consulta incompleta")]
    # Quando os artigos do quadro e a pesquisa nacional ficaram sem texto,
    # a referência livre rejeitada não impede reconstruir a parte declarada
    # a partir das URLs do DRAA já conferidas para esse ente e exercício.
    buscou_custeio = bool(entes_dos_artigos) and any(
        c.name == "consulta_vetorial" and filtros_do_turno.get(c.tool_call_id, {}).get("objetivo") == "aliquota_patronal"
        for c in consultas
    )
    apenas_quadro = apoio is not None and (not aviso or apoio.mesmo_turno or buscou_custeio) and not paginas and not trechos
    if consultas and not conferidas and not aviso:
        if paginas or trechos:
            aviso = "A busca retornou trechos, mas a resposta não apresentou uma referência para conferência."
        else:
            # Se um PDF falhou, a ausência de resultados é inconclusiva.
            lacunas_vetoriais = [c.text for c in consultas if isinstance(c.artifact, dict)
                                 and c.artifact.get("sem_evidencia")]
            aviso = falhas[0] if falhas else consultas[0].text
            if lacunas_vetoriais:
                # A resposta registra a falta de evidência no FAISS e o resultado da leitura local.
                aviso = " ".join(dict.fromkeys([*lacunas_vetoriais, aviso]))

    if aviso and not fontes_parciais:
        # Substitua todo o texto do modelo quando a conferência rejeitar a resposta.
        turno.limitacoes = []
        if conferidas:
            turno.resposta = "As fontes abaixo tiveram sua origem conferida neste turno."
            turno.limitacoes.append("A indicação de página na redação do modelo não pôde ser conferida.")
        else:
            turno.resposta = "Não foi possível confirmar a resposta com as fontes disponíveis."
            turno.limitacoes.append(aviso)
            if apenas_quadro:
                # O demonstrativo ainda permite reproduzir os dados declarados.
                # A falta do artigo permanece explícita e não valida a prosa do modelo.
                fontes_contextuais.clear()
                responder_com_quadro_declarado(turno, apoio, pergunta)
                if buscou_custeio:
                    for c in consultas:
                        if isinstance(c.artifact, dict) and c.artifact.get("sem_evidencia") and c.text not in aviso:
                            turno.limitacoes.append(c.text)
    pendencia = mensagem.response_metadata.get("conferencia_artigos", {}).get("pendencia")
    if pendencia:
        turno.limitacoes.append(pendencia)
    turno.limitacoes = list(dict.fromkeys([*turno.limitacoes, *falhas]))
    turno.fontes = [*fontes_contextuais, *conferidas]
    if conferidas and not aviso and not pendencia:
        # Use somente as páginas ou trechos efetivamente citados e conferidos.
        citadas_pelo_modelo = [f.partition(" — ")[0] for f in conferidas if f in propostas_conferidas]
        textos_citados = {f: evidencias[f] for f in citadas_pelo_modelo if f in evidencias}
        fontes_para_clausula = list(paginas_dirigidas) or conferidas
        pergunta_clausula = pergunta
        pergunta_historico = pergunta
        data_envio = data_do_teto_no_quadro(pergunta, apoio, textos_citados) if conjunta else ""
        if data_envio:
            pergunta_historico = f"Qual redação do caput do art. 7º-A da LC 219/2008 vigorava em {apoio.ente} em {data_envio}?"
        if alvo_explicito(pergunta_historico, conferidas):
            paginas_alteradora = {f: t for f, t in evidencias.items() if trecho_da_alteradora({f: t})}
            if not paginas_alteradora:
                paginas_alteradora = ler_alteradora()
            if trecho_da_alteradora(paginas_alteradora):
                evidencias.update(paginas_alteradora)
                for fonte in paginas_alteradora:
                    if fonte not in conferidas:
                        conferidas.append(fonte)
                        turno.fontes.append(fonte)
                fontes_para_clausula = list(paginas_alteradora)
                pergunta_clausula = "Qual a data de vigência da lei alteradora?"
        clausulas, registro = completar_clausula(pergunta_clausula, fontes_para_clausula, evidencias, consultas, filtros_do_turno)
        if registro:
            mensagem = mensagem.model_copy(update={"response_metadata": {
                **mensagem.response_metadata, "clausula_de_vigencia": registro}})
        for referencia, dispositivo in clausulas.items():
            evidencias[referencia.partition(" — ")[0]] = dispositivo
            if referencia not in conferidas:
                conferidas.append(referencia)
                turno.fontes.append(referencia)
        # Uma página válida identifica a origem. Confira também o que ela explica
        # antes de publicar a atribuição dos componentes ao artigo.
        fontes_juridicas = [f.partition(" — ")[0] for f in conferidas]
        textos_juridicos = {f: evidencias[f] for f in fontes_juridicas if f in evidencias}
        publicacao = conferir_publicacao(registro.get("norma", ""), clausulas, evidencias, pergunta)
        if publicacao:
            mensagem = mensagem.model_copy(update={"response_metadata": {
                **mensagem.response_metadata, "publicacao_no_diario": publicacao}})
        historico_artigo = conferir_historico(pergunta_historico, textos_juridicos, publicacao)
        if historico_artigo:
            mensagem = mensagem.model_copy(update={"response_metadata": {
                **mensagem.response_metadata, "historico_do_artigo": historico_artigo}})
        artigo_cinco = conferir_artigo_cinco(pergunta, textos_juridicos)
        if artigo_cinco:
            mensagem = mensagem.model_copy(update={"response_metadata": {
                **mensagem.response_metadata, "historico_artigo_5": artigo_cinco}})
        chave_diagnostico = None
        if textos_juridicos.keys() == set(fontes_juridicas):
            if conferir_composicao_do_df(turno, apoio, textos_juridicos):
                chave_diagnostico = "conferencia_composicao_df"
            elif conferir_composicao_municipal(turno, apoio, textos_juridicos, paginas_declaradas, pergunta, publicacao,
                                               historico_artigo, artigo_cinco, conjunta=conjunta):
                chave_diagnostico = "conferencia_composicao_municipal"
        if chave_diagnostico:
            proposta = mensagem.response_metadata.get("proposta_antes_da_composicao", {})
            diagnostico = {"resposta_original": proposta.get("resposta", texto_para_conferencia),
                           "fontes_propostas": proposta.get("fontes", fontes_originais),
                           "paginas_conferidas": list(textos_juridicos)}
            if conjunta:
                diagnostico["artigo_indicado_no_draa"] = sorted(rotulos & paginas_declaradas.keys())
                diagnostico["normas_por_assunto"] = sorted(rotulos & tematicas.keys())
            mensagem = mensagem.model_copy(update={"response_metadata": {
                **mensagem.response_metadata, chave_diagnostico: diagnostico,
            }})
            turno.limitacoes = list(dict.fromkeys([*turno.limitacoes, *falhas]))
        if (publicacao or historico_artigo or artigo_cinco) and not chave_diagnostico:
            # Sem o resumo do DRAA, entregue os trechos verificados e o marco confirmado.
            # A prosa livre pode trazer a data da assinatura como se fosse a publicação.
            turno.resposta = "\n".join(f"{f}\n{t.strip()}" for f, t in textos_juridicos.items())
            if apoio:
                turno.resposta += "\n" + apoio.resumo
            turno.limitacoes = list(falhas)
            if historico_artigo:
                if not artigo_cinco and re.search(r"\b(?:art\.|artigo)\s*5[º°]?\b", pergunta, re.I) and "219/2008" in pergunta:
                    turno.limitacoes.append("A redação do art. 5º da LC 219/2008 na data solicitada ainda exige conferência própria.")
                if historico_artigo["resultado"] == "pendente":
                    turno.limitacoes.append(historico_artigo["motivo"])
            elif not artigo_cinco:
                data_pedida = re.search(r"\b(?:vigente|em vigor) em (\d{2}/\d{2}/\d{4})\b", normalizar(pergunta))
                if chamadas_dirigidas and data_pedida:
                    turno.limitacoes.append(f"Falta verificar alterações posteriores para confirmar a redação vigente em {data_pedida[1]}. "
                                            "Um ato que tenha modificado ou revogado o dispositivo até essa data "
                                            "pode mudar a regra aplicável ao caso.")
                else:
                    turno.limitacoes.append("A pesquisa de alterações posteriores da norma permanece pendente.")
        if publicacao.get("resumo"):
            if publicacao["resumo"] not in turno.resposta:
                turno.resposta += "\n" + publicacao["resumo"]
            turno.fontes.append(f"Diário Oficial de {publicacao['ente']}, edição {publicacao['edicao']}, "
                                f"p. {publicacao['pagina']} — {publicacao['url']}")
        elif publicacao:
            turno.limitacoes.append(f"Publicação da {publicacao['norma']}: {publicacao['motivo']}")
        if historico_artigo:
            if historico_artigo.get("tetos_comparados") and historico_artigo["resumo"] not in turno.resposta:
                turno.resposta = historico_artigo["resumo"] + "\n\n" + turno.resposta
            elif historico_artigo["resumo"] not in turno.resposta:
                turno.resposta += "\n" + historico_artigo["resumo"]
            turno.fontes.extend(historico_artigo["fontes"])
        if artigo_cinco:
            turno.resposta = artigo_cinco["resumo"] + "\n\n" + turno.resposta
            turno.fontes = list(dict.fromkeys([*turno.fontes, *artigo_cinco["fontes"]]))
            if artigo_cinco["resultado"] == "pendente":
                turno.limitacoes.append(artigo_cinco["motivo"])
        if clausulas and not publicacao and chave_diagnostico != "conferencia_composicao_municipal":
            turno.resposta += "\nCláusula de vigência localizada:\n" + "\n".join(
                f"{fonte}\n{texto.strip()}" for fonte, texto in clausulas.items())
        if registro.get("observacao"):
            turno.limitacoes.append(f"Cláusula de vigência de {registro['norma']}: {registro['observacao']}")
        conta = conta_patronal(turno, historico, textos_citados, retomou_draa=apoio is not None)
        if conta:
            turno.resposta += "\n" + conta
    # A pendência trata do vínculo entre artigo e documento. O DRAA já
    # conferido para o ente e o exercício continua sendo a fonte dos percentuais.
    if apoio and (apoio.dos_segurados or apenas_quadro or fontes_parciais or (conferidas and not aviso)):
        if apoio.dos_segurados and apoio.custeio not in turno.resposta:
            turno.resposta += "\n\nPercentuais declarados no DRAA por categoria e plano:\n" + apoio.custeio
        turno.fontes = list(dict.fromkeys([*turno.fontes, *apoio.fontes]))
        if apoio.referencia_envio and apoio.referencia_envio not in turno.resposta:
            turno.resposta += "\n" + apoio.referencia_envio + "."
        if apoio.origem not in turno.resposta:
            turno.resposta += "\n" + apoio.origem
        if apoio.datas:
            # O modelo pode ter transcrito só uma linha do rodapé. Reúna as
            # linhas confirmadas pelo DRAA no final, uma vez, na ordem da fonte.
            linhas_das_datas = set(apoio.datas.splitlines())
            corpo = [linha for linha in turno.resposta.splitlines() if linha.strip() not in linhas_das_datas]
            turno.resposta = "\n".join([*corpo, apoio.datas])
    for rodape in dict.fromkeys(rodapes_cadprev):
        if rodape not in turno.resposta:
            turno.resposta += "\n" + rodape
    return mensagem.model_copy(update={"content": turno.model_dump_json()})
