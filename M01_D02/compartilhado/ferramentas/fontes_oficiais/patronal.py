"""Citação da rubrica patronal no mesmo envio do DRAA, por plano civil."""
import csv
import re
from datetime import datetime, timedelta
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from compartilhado.saida_estruturada import RespostaPrevidenciaria
from ..cadprev.calculo_patronal import quadro_da_conversa, valores_por_plano
from ..cadprev.referencia_da_taxa import (ARQUIVOS, PASTA, PORTAL, REFERENCIA, SITUACAO, colunas_csv,
                                           ler_tabela_do_envio, percentual, referencia)
from ..consulta_base_normativa.artigo_declarado_no_draa import pedir_artigos_do_quadro
from ..consulta_base_normativa.leitura_pdfs_ct import normalizar
from ..consulta_base_normativa.norma_identificada import menciona_ente
from ..consulta_base_normativa.ordem_dos_acervos import chamada
from .fluxo import API, CSV, EXCLUSIVA, NORMA, PATRONAL, ajustar_rota, documentos, mesmo_ente, turno

MARCA = "rubrica_patronal_v14"


def planejar(mensagens, ente_sugerido=""):
    atual = turno(mensagens)
    pergunta = atual[0].text
    texto = normalizar(pergunta)
    if EXCLUSIVA.search(texto) or not (PATRONAL.search(texto) and NORMA.search(texto)):
        return None
    anteriores = [m for m in mensagens[:mensagens.index(atual[0])] if isinstance(m, HumanMessage)]
    contexto = quadro_da_conversa(mensagens)
    esc = None
    anos = set(re.findall(r"\b(?:19|20)\d{2}\b", texto))
    if contexto:
        ente, quadro = contexto
        lugar = ente["municipio"] if ente["uf"] == "DF" else ente["municipio"] + "/" + ente["uf"]
        mesmo = (mesmo_ente(ente_sugerido, lugar) if ente_sugerido else
                 normalizar(ente["municipio"]) in texto or any(isinstance(m, ToolMessage) and m.name in (API, CSV) for m in atual))
        retomada = re.search(r"\b(?:desses?|dessas?|deste|desse|desse ente|nesse ente)\b", texto)
        if not mesmo and not ente_sugerido and retomada and anteriores and not re.search(r"/[a-z]{2}\b|\b(?:de|em) [A-ZÀ-Ú]", pergunta):
            mesmo = True
        ano = re.search(r"^Exercício (?:consultado|do DRAA): (\d{4})", quadro, re.M)
        envio = re.search(r"^Envio selecionado: ([\dT: .-]+) \(", quadro, re.M)
        if mesmo and ano and envio and (not anos or anos == {ano[1]}) and ente.get("cnpj"):
            valores = {}
            for grupo, itens in valores_por_plano(quadro).items():
                for p in grupo.split(" e "):
                    pedidos = [v for v in ("financeiro", "previdenciario") if "plano "+v in texto or "planos "+v in texto]
                    if pedidos and normalizar(p) not in texto:
                        continue
                    if "Alíquota patronal total" in itens:
                        valores[p] = str(itens["Alíquota patronal total"])
            if valores:
                esc = {"ente": ente, "ano": int(ano[1]), "envio": datetime.fromisoformat(envio[1]).isoformat(),
                       "local": lugar, "valores": valores, "pendentes": list(valores), "quadro": quadro}
    if esc:
        return pedir(API, esc)
    if not ente_sugerido and len(atual) == 1:
        locais = {d.ente for d in documentos() if menciona_ente(texto, d.ente)}
        if len(locais) == 1:
            ente_sugerido = locais.pop()
    if len(atual) == 1 and not ente_sugerido:
        return None
    if not ente_sugerido or len(anos) > 1:
        return None
    nome, _, uf = ente_sugerido.partition("/")
    args = {"ente": nome, "uf": "DF" if normalizar(nome) == "distrito federal" else uf, "tipo_consulta": "draa",
            "exercicio": int(next(iter(anos), 0)), "categoria": "Ente", "fonte_draa": "automatica"}
    return AIMessage(content="", tool_calls=[chamada(API, args)])


def pedir(nome, esc):
    args = {"ente": esc["ente"]["municipio"], "uf": esc["ente"]["uf"], "exercicio": esc["ano"], "categoria": "Ente"}
    if nome == API:
        args.update(tipo_consulta="draa", fonte_draa="api")
    return AIMessage(content="", tool_calls=[chamada(nome, args)], response_metadata={MARCA: esc})


def ler_rubrica(nome, mensagens):
    esc = mensagens[-1].response_metadata.get(MARCA)
    if not esc:
        return None
    envio = datetime.fromisoformat(esc["envio"])
    refs, avisos, fontes = {}, [], []
    def conferir(plano, rubrica, valor, instante, dados, csv_local=False):
        if plano not in esc["pendentes"] or normalizar(str(rubrica)) != "ente federativo - total":
            return
        if instante != envio and not (csv_local and instante == envio - timedelta(hours=3)):
            avisos.append(f"Plano {plano}: envio diferente ({instante}); linha descartada.")
            return
        if percentual(valor) != percentual(esc["valores"][plano]):
            avisos.append(f"Plano {plano}: alíquota divergente ({valor}); linha descartada.")
            return
        ref = referencia(*dados)
        if ref and ref not in refs.setdefault(plano, []):
            refs[plano].append(ref)
    if nome == API:
        leitura = ler_tabela_do_envio("DRAA_PLANO_CUSTEIO", esc["ente"]["cnpj"], esc["ano"], envio, {})
        fontes.extend(leitura["fontes"])
        if leitura["erro"]:
            avisos.append(leitura["erro"])
        for plano, linhas in leitura["por_plano"].items():
            for r in linhas:
                conferir(plano, r.get("tp_contribuicao"), r.get("vl_aliquota"), envio, [r.get(k) for k in
                         ("no_tipo_norma", "nr_norma_fundamento", "dt_norma_fundamento", "te_dispositivo_norma")])
    else:
        for arquivo in ARQUIVOS:
            try:
                with (PASTA / arquivo).open(encoding="utf-8-sig", newline="") as f:
                    leitor = csv.DictReader(f, delimiter=";")
                    col = colunas_csv(leitor.fieldnames or [])
                    for r in leitor:
                        if (r[col["cnpj"]] != esc["ente"]["cnpj"] or r[col["exercicio"]] != str(esc["ano"])
                            or r[col["uf"]] != esc["ente"]["uf"] or normalizar(r[col["tipo de massa"]]) != "civil"
                            or normalizar(r[col["situacao do draa"]]) != normalizar(SITUACAO)):
                            continue
                        conferir(r[col["plano"]], r[col["tipo contribuicao normal"]], r[col["aliquota"]],
                                 datetime.fromisoformat(r[col["data de envio"]]), [r.get(col.get(k)) for k in
                                 ("tipo da norma", "numero da norma", "data da norma", "dispositivo da norma")], True)
                fontes.append(f"{arquivo} · {REFERENCIA:%d/%m/%Y} · {PORTAL}")
            except (OSError, csv.Error, KeyError, ValueError) as e:
                avisos.append(f"{arquivo}: leitura inconclusiva ({type(e).__name__}).")
    d = {"citacoes": refs, "avisos": list(dict.fromkeys(avisos)), "fontes": fontes}
    linhas = [f"{esc['local']} · {esc['ano']} · envio {esc['envio']} · Ente Federativo - Total"]
    for plano in esc["pendentes"]:
        linhas.append(f"Plano {plano}: " + (", ".join(refs.get(plano, [])) or "referência da rubrica pendente."))
    r = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições", resposta="\n".join(linhas),
                              fontes=fontes, limitacoes=d["avisos"])
    return r.model_dump_json(), {MARCA: d}


def continuar(mensagens):
    m = mensagens[-1]
    if isinstance(m, HumanMessage):
        return planejar(mensagens)
    if not isinstance(m, ToolMessage) or len(mensagens) < 2 or not isinstance(mensagens[-2], AIMessage):
        return None
    pedido = mensagens[-2]
    esc = pedido.response_metadata.get(MARCA)
    if not esc:
        return None
    dados = (m.artifact or {}).get(MARCA, {}) if isinstance(m.artifact, dict) else {}
    esc = {**esc, "refs": {**esc.get("refs", {}), **dados.get("citacoes", {})},
           "avisos": [*esc.get("avisos", []), *dados.get("avisos", [])],
           "fontes": [*esc.get("fontes", []), *dados.get("fontes", [])]}
    esc["pendentes"] = [p for p in esc["pendentes"] if not esc["refs"].get(p)]
    if m.name == API and esc["pendentes"]:
        return pedir(CSV, esc)
    pergunta = turno(mensagens)[0].text
    refs = [r for grupo in esc["refs"].values() for r in grupo]
    chamadas = []
    for r in dict.fromkeys(refs):
        ato = re.match(r"(.+?\d+/\d{4}).*?\bart(?:igo|\.)\s*(\d+(?:-[A-Z])?)\b", r, re.I)
        if ato:
            chamadas.append(chamada("consulta_texto", {"ente": esc["local"], "norma": ato[1], "expressao": "Art. "+ato[2]+"."}))
    proxima = AIMessage(content="", tool_calls=chamadas) if chamadas else pedir_artigos_do_quadro(esc["ente"], esc["quadro"], str(esc["ano"]), pergunta)
    return ajustar_rota(proxima, mensagens)

def incluir_conferencia(res, mensagens):
    if res.tool_calls:
        return res
    retornos = [m for m in turno(mensagens) if isinstance(m, ToolMessage) and
                isinstance(m.artifact, dict) and MARCA in m.artifact]
    if not retornos:
        return res
    saida = RespostaPrevidenciaria.model_validate_json(res.text)
    esc = next((m.response_metadata[MARCA] for m in turno(mensagens) if isinstance(m, AIMessage) and MARCA in m.response_metadata), {})
    if esc:
        declarados = ", ".join(f"{p}: {v.replace('.', ',')}%" for p, v in esc["valores"].items())
        saida.resposta += f"\nDRAA de {esc['local']}, exercício {esc['ano']}, envio {esc['envio']} · alíquota patronal total declarada · {declarados}."
    for m in retornos:
        d = m.artifact[MARCA]
        leitura = RespostaPrevidenciaria.model_validate_json(m.text)
        if leitura.resposta not in saida.resposta:
            saida.resposta += "\n" + leitura.resposta
        saida.fontes.extend(d.get("fontes", []))
        saida.limitacoes.extend(d.get("avisos", []))
    saida.fontes = list(dict.fromkeys(saida.fontes))
    saida.limitacoes = list(dict.fromkeys(saida.limitacoes))
    return res.model_copy(update={"content": saida.model_dump_json()})
