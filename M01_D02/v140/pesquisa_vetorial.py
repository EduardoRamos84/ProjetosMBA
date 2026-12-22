"""Consulta o inventário técnico antes de gastar uma chamada de embedding."""
import csv
from functools import lru_cache
import hashlib
import io
import json
import os
from pathlib import Path
from queue import Queue, Empty
import subprocess
import sys
from threading import Thread
from time import monotonic
from types import SimpleNamespace
from contextlib import contextmanager
from contextvars import ContextVar

_vinculo = ContextVar("vinculo_fonte_110",default=None)

@contextmanager
def escopo_da_leitura(pedido, chamada):
    plano = pedido.response_metadata.get("pesquisa_geral_62") or {}
    args = chamada.get("args") or {}
    contexto = plano.get("contexto_110") or {}
    usar = (chamada.get("name")=="consulta_vetorial" and plano.get("retomou_32") and contexto
            and args.get("ente_da_norma")==contexto["ente"] and args.get("pergunta")==plano.get("pergunta"))
    token = _vinculo.set((contexto,args["pergunta"]) if usar else None)
    try:
        yield
    finally:
        _vinculo.reset(token)

# Mesmo inventário e revisão que originaram o índice nacional. Nenhuma lei é lida aqui.
REVISAO = "d47e24519601409b8366f2e635b18b06f9d2cdd0"
# O identificador temporal pertence ao acervo. Preservá-lo ao trocar a versão do agente.
MAPA = Path("catalogos/20261101T212540_839565Z/mapas/20261101T213147_897203Z/mapa_diretorios.csv")
SHA_MAPA = "8803484f00f06c640da259538b47b2c6124126c63e73861e1a6a104b7e37d09d"


@lru_cache(maxsize=2)
def _prefixos_municipais(caminho, assinatura):
    """A assinatura do arquivo invalida a cópia em RAM se ele mudar."""
    bruto = caminho.read_bytes()
    if hashlib.sha256(bruto).hexdigest() != SHA_MAPA:
        raise ValueError("Mapa diferente do inventário conferido.")
    linhas = csv.DictReader(io.StringIO(bruto.decode("utf-8-sig")))
    prefixos = set()
    for linha in linhas:
        partes = linha["diretorio"].split("/")
        if (linha["extensao"] == ".md" and len(partes) >= 3 and partes[0] == "municipais"
                and int(linha["arquivos"]) > 0):
            prefixos.add("/".join(partes[:3]) + "/")
    if not prefixos:
        raise ValueError("Mapa municipal vazio.")
    return frozenset(prefixos)


def consultar_cobertura(ente):
    """Somente uma ausência comprovada dispensa a busca. O mapa nunca é fonte jurídica."""
    if not ente or "/" not in ente:
        return "fora_do_escopo"
    try:
        from compartilhado.ferramentas.consulta_base_normativa.busca_por_assunto_cv import prefixos_da_norma
        from compartilhado.ferramentas.consulta_base_normativa.faiss_nacional_cv import MANIFESTO_SHA256
        prefixos = prefixos_da_norma(ente.strip())
        if len(prefixos) != 1 or not prefixos[0].startswith("municipais/"):
            return "fora_do_escopo"
        acervo = Path(os.environ["FAISS_NACIONAL_PASTA"])
        manifesto = (acervo / "indice_faiss_nacional_v1" / "manifesto_faiss.json").read_bytes()
        if (hashlib.sha256(manifesto).hexdigest() != MANIFESTO_SHA256
                or json.loads(manifesto)["configuracao"]["commit"] != REVISAO):
            return "indeterminada"
        caminho = acervo.parent / MAPA
        st = caminho.stat()
        mapa = _prefixos_municipais(caminho, (st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino))
        return "presente" if prefixos[0] in mapa else "ausente"
    except (OSError, ValueError, TypeError, KeyError, ImportError, RuntimeError, csv.Error):
        return "indeterminada"


def _cobertura_com_prazo(ente, segundos):
    # Uma leitura lenta do Drive também consome o prazo total da ferramenta.
    if not ente or "/" not in ente:
        return "fora_do_escopo"
    fila = Queue()
    Thread(target=lambda: fila.put(consultar_cobertura(ente)), daemon=True).start()
    try:
        return fila.get(timeout=max(0, segundos))
    except Empty:
        return "indeterminada"


def _emitir(**evento):
    print(json.dumps(evento, ensure_ascii=True, allow_nan=False), flush=True)


def _progresso(texto):
    from compartilhado.callbacks_do_agente import _medidor_ativo
    medidor = _medidor_ativo.get()
    if hasattr(medidor, "mostrar"):
        medidor.mostrar(texto)
        if hasattr(medidor, "arquivo"):
            with medidor.escrita:
                print(texto, file=medidor.arquivo, flush=True)
    else:
        print(texto, flush=True)


def _incompleta(motivo, prazo=False, modo="FAISS"):
    motivo = motivo.removeprefix("Consulta incompleta. ").strip()
    texto = f"Consulta incompleta ao {modo}. {motivo} A existência da norma continua em aberto."
    return texto, {"sem_evidencia": True, "fontes": {}, "cobertura": [texto],
                   "prazo_excedido_63": prazo, "busca_parcial_63": True}


def _acompanhar(processo, pedido, fila):
    # A leitura dos pipes não pode bloquear o relógio do atendimento.
    try:
        with processo.stdin as entrada:
            entrada.write(json.dumps(pedido) + "\n")
        with processo.stdout as saida:
            for linha in saida:
                try:
                    evento = json.loads(linha)
                except ValueError:
                    continue
                if isinstance(evento, dict):
                    fila.put(evento)
    except (OSError, ValueError):
        pass
    finally:
        fila.put(None)


def buscar(pergunta, ente, expressoes_pdf, objetivo, referencias_artigos, *, limite=45, margem_primeira=0):
    """O prazo engloba importações, embedding, leitura, classificação e seleção."""
    from compartilhado.callbacks_do_agente import registrar_uso_vetorial
    inicio = monotonic()
    fim = inicio + limite
    primeira_s = None
    ampliado = False
    # Orçamento extra apenas para completar a primeira parte da mesma pesquisa dirigida.
    margem = max(0, min(10, margem_primeira)) if referencias_artigos and ente and ente!="União" else 0
    pasta = Path(__file__).resolve().parent.parent
    refs = [dict(r) if isinstance(r, dict) else {"norma": r.norma, "artigo": r.artigo}
            for r in referencias_artigos or []]
    pedido = dict(pergunta=pergunta, ente=ente, termos=expressoes_pdf, objetivo=objetivo,
                  refs=refs, ate=fim - min(10, limite * 0.25),
                  margem_primeira=margem, inicio_busca=inicio)
    from v140.producao_30 import resumo, evento as registrar_evento
    modo = resumo()["modo"]
    pedido["modo"] = modo
    vinculo = _vinculo.get()
    if (vinculo and modo in ("SUPABASE","HIBRIDO") and ente==vinculo[0]["ente"]
            and pergunta==vinculo[1] and objetivo=="geral" and len(refs)==1):
        pedido["vinculo_110"] = {k:vinculo[0][k] for k in ("id_trecho","versao","escopo","url")}
    fila = Queue()
    processo = None
    def falha(motivo):
        registrar_evento("vetorial", solicitado=modo, usado="indisponível",
                         motivo="leitor sem resultado confiável", ms=round(1000*(monotonic()-inicio)))
        aviso, dados = _incompleta(motivo, modo=modo)
        dados["backend_96"] = dict(solicitado=modo, usado="indisponível")
        return aviso, dados
    verificar = bool(ente and "/" in ente)
    etapa = "conferindo a cobertura do acervo" if verificar else "iniciando leitura"
    def avisar():
        _progresso(f"{modo} · {ente or 'nacional'} · {monotonic()-inicio:.1f}/{fim-inicio:g} s · {etapa}")
    avisar()
    try:
        situacao = _cobertura_com_prazo(ente, min(5.0, limite/4))
        tempo_mapa = monotonic() - inicio
        if situacao == "ausente":
            etapa = "sem cobertura municipal neste acervo · sem embedding"
            avisar()
            texto = (f"O inventário do acervo não contém a pasta municipal de {ente}. "
                     "A existência da norma continua em aberto.")
            dados = {"fontes": {}, "sem_evidencia": True, "cobertura": [texto],
                     "cobertura_municipal_64": situacao, "embedding_evitado_64": True,
                     "revisao_acervo_64": REVISAO, "tempos_faiss": {"inventário": tempo_mapa}}
            if expressoes_pdf:
                dados["consultas_textuais"] = [
                    {"ente": ente, "expressao": t.strip(), "norma": ""}
                    for t in expressoes_pdf if t.strip()]
            registrar_evento("cobertura", solicitado=modo, usado="inventário municipal",
                             motivo="sem cobertura municipal", embedding=False)
            return texto, dados
        if situacao in {"presente", "indeterminada"}:
            etapa = ("município presente no inventário" if situacao == "presente"
                     else "cobertura indeterminada") + " · seguindo para a pesquisa"
            avisar()
        ambiente = os.environ.copy()
        for k in list(ambiente):
            if k.startswith("SUPABASE_") and (modo=="FAISS" or k not in {"SUPABASE_URL","SUPABASE_PUBLISHABLE_KEY"}):
                ambiente.pop(k)
        ambiente.update(LANGSMITH_TRACING="false",LANGCHAIN_TRACING_V2="false")
        ambiente["PYTHONPATH"] = os.pathsep.join([str(pasta), *[p for p in sys.path if p]])
        processo = subprocess.Popen([sys.executable, "-B", "-u", "-m", "v140.pesquisa_vetorial"],
            cwd=pasta, env=ambiente, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        Thread(target=_acompanhar, args=(processo, pedido, fila), daemon=True).start()
        while True:
            if monotonic() >= fim:
                if margem and not ampliado and (primeira_s is None or inicio+primeira_s>=pedido["ate"]):
                    fim = inicio + limite + margem
                    ampliado = True
                    etapa = "margem para a primeira parte e conferência dos trechos · mesma busca"
                    avisar()
                else:
                    break
            try:
                mensagem = fila.get(timeout=max(0, min(5, fim-monotonic())))
            except Empty:
                if monotonic() < fim:
                    avisar()
                continue
            if mensagem is None:
                return falha("O leitor terminou sem resultado.")
            if "primeira_s" in mensagem:
                primeira_s = mensagem["primeira_s"]
                etapa = f"primeira parte examinada em {primeira_s:.3f} s"
                avisar()
            if "etapa" in mensagem:
                etapa = mensagem["etapa"]
                avisar()
            if "uso" in mensagem:
                tipo, modelo, tokens = mensagem["uso"]
                registrar_uso_vetorial(tipo, modelo, SimpleNamespace(total_tokens=tokens))
            if "resultado" in mensagem:
                texto, dados = mensagem["resultado"]
                if not isinstance(dados, dict):
                    return falha(texto[:300])
                rastreio = dados.get("backend_96")
                if not isinstance(rastreio, dict):
                    return falha("Resultado sem identificação do mecanismo.")
                if (rastreio.get("solicitado") != modo
                        or modo=="FAISS" and rastreio.get("usado")=="SUPABASE"
                        or modo=="SUPABASE" and rastreio.get("usado") in ("FAISS","catálogo federal FAISS")):
                    return falha("O modo do leitor diverge da fila.")
                registrar_evento("vetorial",**rastreio,ms=round(1000*(monotonic()-inicio)))
                dados.setdefault("tempos_faiss", {})["consulta total"] = monotonic()-inicio
                if margem:
                    dados["prazo_dirigido_95"] = {"inicial_s":limite,"margem_s":margem,
                                                  "ampliado":ampliado,"primeira_s":primeira_s}
                if primeira_s is not None:
                    dados["tempos_faiss"]["primeira parte"] = primeira_s
                if situacao != "fora_do_escopo":
                    dados["cobertura_municipal_64"] = situacao
                    dados["tempos_faiss"]["inventário"] = tempo_mapa
                etapa = ("consulta incompleta" if dados.get("busca_parcial_63") and not dados.get("fontes") else
                         "cobertura parcial" if dados.get("busca_parcial_63") else
                         "leitura concluída" if dados.get("fontes") else "sem comprovação")
                filtro = dados.get("filtro_63") or {}
                if filtro:
                    etapa += f" · {filtro['examinadas']}/{filtro['total']} partes"
                    if filtro["examinadas"] == 0:
                        etapa += " · nenhuma parte examinada no prazo"
                avisar()
                return texto, dados
        etapa = ("prazo atingido · primeira parte não confirmada" if margem and primeira_s is None
                 else "prazo atingido · prosseguindo com as demais fontes disponíveis")
        avisar()
        registrar_evento("vetorial",solicitado=modo,usado="prazo esgotado",ms=round(1000*(monotonic()-inicio)))
        motivo = f"Limite de {fim-inicio:g} s atingido durante a pesquisa."
        if margem and primeira_s is None:
            motivo += " Não houve confirmação de leitura da primeira parte no prazo."
        texto, dados = _incompleta(motivo, prazo=True, modo=modo)
        dados["backend_96"] = dict(solicitado=modo, usado="prazo esgotado")
        dados["tempos_faiss"] = {"consulta total":monotonic()-inicio}
        if primeira_s is not None:
            dados["tempos_faiss"]["primeira parte"] = primeira_s
        if margem:
            dados["prazo_dirigido_95"] = {"inicial_s":limite,"margem_s":margem,
                                          "ampliado":ampliado,"primeira_s":primeira_s}
        return texto, dados
    except (OSError, RuntimeError, ValueError) as erro:
        return falha(f"Falha no leitor ({type(erro).__name__}).")
    finally:
        if processo is not None:
            if processo.poll() is None:
                try:
                    processo.kill()
                except ProcessLookupError:
                    pass
            try:
                processo.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                Thread(target=processo.wait, daemon=True).start()


def _posicoes(acervo, nome, prefixos):
    """Relaciona documentos do ente aos IDs reais da parte, sem presumir ordenação."""
    from concurrent.futures import ThreadPoolExecutor
    from compartilhado.ferramentas.consulta_base_normativa.faiss_nacional_cv import caminho_no_escopo
    import numpy as np

    if not prefixos:
        return np.arange(acervo.partes[nome]["vetores"], dtype="int64")
    def ler(numero):
        shas = {d["sha"] for d in acervo.iterar_lote(numero, "arquivo_documentos")
                if caminho_no_escopo(d["caminho_exemplo"], prefixos)}
        if not shas:
            return set()
        return {t["id"] for t in acervo.iterar_lote(numero, "arquivo_trechos")
                if t["sha_documento"] in shas}
    lotes = sorted({acervo.entradas[n][0] for n in acervo.partes[nome]["lotes"]})
    ids = set()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for encontrados in pool.map(ler, lotes):
            ids.update(encontrados)
    if not ids:
        return np.empty(0, dtype="int64")
    return np.asarray([i for i, identificador in enumerate(acervo.ids_parte(nome))
                       if identificador in ids], dtype="int64")


def classificar(acervo, vetor, k, prefixos, ate, estatistica, informar, *,
                margem_primeira=0, marcar_primeira=None):
    """Somente posições elegíveis entram na disputa pelas k maiores similaridades."""
    import faiss
    import numpy as np
    from compartilhado.ferramentas.consulta_base_normativa.faiss_nacional_cv import caminho_no_escopo
    melhores = []
    total = len(acervo.partes)
    estatistica.update(total=total, examinadas=0, abertas=0, elegiveis=0)
    for numero, nome in enumerate(sorted(acervo.partes), 1):
        prazo_parte = ate + (margem_primeira if numero==1 else 0)
        if monotonic() >= prazo_parte:
            break
        informar(f"parte {numero}/{total} · filtro de origem")
        posicoes = _posicoes(acervo, nome, prefixos)
        if len(posicoes):
            if monotonic() >= prazo_parte:
                break
            informar(f"parte {numero}/{total} · vetores no escopo {len(posicoes)} · leitura do índice")
            indice = acervo.abrir_indice(nome)
            try:
                seletor = faiss.IDSelectorArray(posicoes)
                n = min(k, len(posicoes))
                dist, idx = indice.search(vetor, n, params=faiss.SearchParameters(sel=seletor))
                if (len(set(idx[0])) != n or not np.isin(idx[0], posicoes).all()
                        or not np.isfinite(dist).all()):
                    raise ValueError("O índice devolveu pontuações ou posições inválidas.")
                melhores.extend((float(d), nome, int(i)) for d, i in zip(dist[0], idx[0]))
                melhores.sort(key=lambda item: (-item[0], item[1], item[2]))
                del melhores[k:]
                estatistica["abertas"] += 1
                estatistica["elegiveis"] += len(posicoes)
            finally:
                del indice
        estatistica["examinadas"] += 1
        if numero == 1 and marcar_primeira:
            marcar_primeira()
    informar(f"{estatistica['examinadas']}/{total} partes examinadas · conferindo trechos")
    resultado = acervo.resolver_resultados(melhores) if melhores else []
    if prefixos and any(not caminho_no_escopo(t["origem"]["caminho"], prefixos) for _, t in resultado):
        raise ValueError("Origem fora do escopo solicitado.")
    return resultado


def _consultar(pergunta, ente, termos, objetivo, refs, ate, margem_primeira=0, inicio_busca=None, modo="FAISS", vinculo_110=None):
    # Estas adaptações existem somente no processo desta consulta.
    import compartilhado.callbacks_do_agente as callbacks
    def registrar(etapa, modelo, uso):
        _emitir(uso=[etapa, modelo, getattr(uso, "total_tokens", None)])
        _emitir(etapa=f"{etapa} concluído")
    callbacks.registrar_uso_vetorial = registrar
    from compartilhado.ferramentas.consulta_base_normativa import busca_por_assunto_cv as busca
    from compartilhado.ferramentas.fontes_oficiais.recorte import buscar as consultar
    from v140.artigos_federais import buscar_exato, referencias_constitucionais
    if busca.normalizar(ente) == "nacional":
        ente = "União"
    constitucionais = referencias_constitucionais(pergunta)
    artigos = [(r["norma"], r["artigo"]) for r in refs] or constitucionais or busca.artigos_da_pergunta(pergunta)
    if not ente and (constitucionais or (refs and any(referencias_constitucionais(
            f"art. {r['artigo']} da {r['norma']}") for r in refs))):
        ente = "União"
    if not ente and artigos and busca.pede_lei_federal(pergunta):
        ente = "União"
    prefixos = busca.prefixos_da_norma(ente) if ente else []
    from v140.vetores_30 import alvo, recuperar, recuperar_artigo
    import re
    if modo not in {"FAISS","SUPABASE","HIBRIDO"}:raise ValueError("Base desconhecida.")
    uf=alvo(ente,busca.normalizar)
    anos=set(re.findall(r"(?<!\d)(?:19|20)\d\d(?!\d)",pergunta+" "+str(artigos)))
    disponiveis={"DF":{"2008","2017","2026"},"FEDERAL":{"1998"}}.get(uf,set())
    restrito=bool(uf and anos and anos<=disponiveis and not constitucionais)
    usar_pg=bool(modo=="SUPABASE" or (modo=="HIBRIDO" and restrito))
    diag=dict(solicitado=modo,usado="FAISS",escopo=uf)
    if modo=="HIBRIDO" and not usar_pg:diag["motivo"]="fora do recorte dirigido"
    if usar_pg and (not uf or (anos and not anos.intersection(disponiveis)) or constitucionais):
        aviso="Fora do recorte do Supabase. A existência da norma continua em aberto."
        return aviso,dict(sem_evidencia=True,fontes={},cobertura=[aviso],
                          backend_96=dict(solicitado=modo,usado="fora do recorte",escopo=uf,
                                          motivo="ente, ano ou tipo de norma fora do recorte"))
    if not usar_pg and prefixos == ["federal/"] and artigos and objetivo == "geral" and not termos:
        _emitir(etapa="conferindo lei e artigo no acervo nacional")
        exato = buscar_exato(Path(os.environ["FAISS_NACIONAL_PASTA"]), artigos)
        if exato is not None:
            exato[1]["backend_96"]={**diag,"usado":"catálogo federal FAISS"}
            return exato
    if prefixos == ["federal/"]:
        # Este leitor roda em subprocesso. Aplicar o mesmo escopo na seleção e na conferência.
        prefixos = ["federal/", "constituicao.md"]
        original = busca.prefixos_da_norma
        def escopo_com_cf(nome):
            atual = original(nome)
            return prefixos if atual == ["federal/"] else atual
        busca.prefixos_da_norma = escopo_com_cf
    origens_rpc = {}
    estatistica = {}
    class AcervoFiltrado(busca.AcervoNacional):
        def conferir_disponibilidade(self):
            # O construtor valida os manifestos. Lotes, mapas e índices são
            # validados pelo leitor original sob demanda, inclusive por SHA-256.
            estados = (self.indices / "manifesto_faiss.json",
                       self.pasta / "preparacao_batch_v1" / "estado_preparacao.json",
                       self.pasta / "estado_fragmentacao.json")
            ausentes = [str(p) for p in estados if not p.is_file()]
            return {"modo": "estados_e_leitura_sob_demanda", "arquivos_ausentes": len(ausentes),
                    "exemplos_ausentes": ausentes, "vetores": self.manifesto["vetores_indexados"]}
        def buscar_em_todas_as_partes(self, vetor, k=10):
            if usar_pg:
                diag["usado"]="SUPABASE"
                _emitir(etapa="RPC Supabase e conferência das origens")
                try:
                    if len(artigos)==1 and objetivo=="geral":
                        resultado=recuperar_artigo(self,vetor,uf,k,diag,artigos[0],ate, vinculo=vinculo_110)
                    else:
                        resultado=recuperar(self,vetor,uf,k,diag)
                    if resultado:
                        for _, trecho in resultado:
                            origens_rpc[busca.referencia(trecho)] = trecho["origem"]["id_trecho"]
                        return resultado
                    diag.setdefault("motivo","sem candidatos no recorte")
                except (KeyError,ValueError,TypeError,IndexError,RuntimeError,OSError) as erro:
                    diag["motivo"]="falha na consulta ou na origem · "+type(erro).__name__
                return []
            return classificar(self, vetor, k, prefixos, ate, estatistica,
                               lambda mensagem: _emitir(etapa=mensagem),
                               margem_primeira=margem_primeira,
                               marcar_primeira=(lambda: _emitir(primeira_s=round(monotonic()-inicio_busca, 3)))
                               if inicio_busca is not None else None)
    busca.AcervoNacional = AcervoFiltrado
    _emitir(etapa="verificando o acervo e preparando a busca")
    args=(pergunta,ente,termos,objetivo,[SimpleNamespace(**r) for r in refs])
    if usar_pg:
        from compartilhado.ferramentas.consulta_base_normativa.consulta_base_normativa import buscar_no_acervo_nacional
        # No processo isolado, limitar a confirmação de artigos aos trechos da RPC.
        original_artigos,original_federal=busca.localizar_artigos,busca.buscar_artigos_federais
        def no_recorte(acervo,trechos,referencias):
            return [(t,"Dispositivo presente no trecho recuperado.") for t in trechos if any(
                busca.identidade_do_titulo(t["ato"])==busca.identidade_do_titulo(lei)
                and numero in busca.cabecalhos_com_texto(t["texto"]) for lei,numero in referencias)]
        gerar=busca.vetorizar_pergunta
        cache={}
        def uma_vez(cliente,q):
            if q not in cache:cache[q]=gerar(cliente,q)
            return cache[q]
        busca.vetorizar_pergunta=uma_vez
        busca.localizar_artigos=no_recorte
        busca.buscar_artigos_federais=lambda *_:[]
        try:
            texto,dados=buscar_no_acervo_nacional(*args)
        finally:
            busca.localizar_artigos, busca.buscar_artigos_federais=original_artigos,original_federal
        if not isinstance(dados,dict):
            diag.update(usado="indisponível",motivo="falha de leitura, embedding ou seleção")
            return "Consulta vetorial incompleta.",dict(sem_evidencia=True,fontes={},backend_96=diag)
        if dados.get("fontes") or modo=="SUPABASE":
            aviso="Recorte parcial do Supabase · DF 2008, 2017 e 2026 ou leis ordinárias federais de 1998."
            dados["cobertura"]=[aviso,*dados.get("cobertura",[])[1:]]
            dados["origens_supabase_98"] = {nome: origens_rpc[nome]
                for nome in dados.get("fontes", {}) if nome in origens_rpc}
            diag["selecionados"] = len(dados["origens_supabase_98"])
            if diag.get("usado")=="SUPABASE" and not diag.get("versao"):
                diag["usado"]="sem retorno confirmado"
            dados["backend_96"]=diag
            if diag.get("motivo"):texto="Sem evidência no recorte. "+diag["motivo"]
            return aviso+"\n"+texto,dados
        diag.setdefault("motivo","sem trecho selecionado no recorte")
        diag["usado"]="FAISS"
        usar_pg=False
        _emitir(etapa="retomando a pesquisa nacional com o mesmo vetor")
        if monotonic()>=ate:
            diag["usado"]="prazo antes do retorno ao FAISS"
            return "Prazo vetorial esgotado.",dict(sem_evidencia=True,fontes={},backend_96=diag)
        consultar=buscar_no_acervo_nacional
    texto, dados = consultar(*args)
    if isinstance(dados,dict):dados["backend_96"]=diag
    if not isinstance(dados, dict):
        texto, falha = _incompleta(texto[:300], modo=modo)
        falha["backend_96"] = dict(solicitado=modo, usado="indisponível")
        return texto, falha
    if estatistica:
        parcial = estatistica["examinadas"] < estatistica["total"]
        resumo = ("{examinadas}/{total} partes examinadas · {abertas} índices abertos · "
                  "{elegiveis} vetores no escopo").format(**estatistica)
        dados["cobertura"] = [resumo, *dados.get("cobertura", [])[1:]]
        dados["busca_parcial_63"] = parcial
        dados["filtro_63"] = estatistica
        if parcial:
            _emitir(etapa=resumo + " · cobertura parcial por tempo")
            dados["cobertura"].append("Cobertura parcial por tempo. Conferir as demais fontes.")
            if not dados.get("fontes"):
                texto = ("Consulta incompleta ao FAISS. Sem trecho confirmado nas partes examinadas."
                         if estatistica["examinadas"] else
                         "Consulta incompleta ao FAISS. Nenhuma parte examinada no prazo. A existência da norma continua em aberto.")
    return texto, dados


if __name__ == "__main__":
    modo = "FAISS"
    try:
        pedido = json.loads(sys.stdin.readline())
        modo = pedido["modo"]
        resultado = _consultar(**pedido)
    except Exception as erro:
        resultado = _incompleta(f"Falha ao consultar o acervo ({type(erro).__name__}).",modo=modo)
        resultado[1]["backend_96"] = dict(solicitado=modo, usado="indisponível", motivo=type(erro).__name__)
    _emitir(resultado=resultado)
