"""Leitura do FAISS nacional já construído. Não gera embeddings de documentos.

O recorte é um mapa de textos e posições, não outro índice vetorial.
Preparação demorada fica fora do turno do agente; busca abre uma parte por vez.
"""

import gzip
import hashlib
import json
import re
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory, TemporaryFile
from threading import Event, RLock, Timer
from urllib.parse import quote

COMMIT = "d47e24519601409b8366f2e635b18b06f9d2cdd0"
MODELO = "text-embedding-3-small"
DIMENSOES = 1536
K_CANDIDATOS_FAISS = 10  # Máximo de trechos no ranking nacional, somadas todas as partes.
K_CANDIDATOS_RECORTE = 4  # Padrão da busca em um recorte previamente preparado.
MANIFESTO_SHA256 = "3eb0aad4d0f5ed738f2990a03b885903501b1b42cebf447f0530d67a94c9e814"
VERSAO_RECORTE = 2
TRAVA = RLock()
_hashes = {}


class FalhaNacional(ValueError):
    """Configuração/integridade; nunca equivale à inexistência de uma norma."""


def sha256(dados):
    return hashlib.sha256(dados).hexdigest()


def arquivo_seguro(pasta, nome):
    if not isinstance(nome, str) or Path(nome).name != nome or "\\" in nome or nome in {"", ".", ".."}:
        raise FalhaNacional("Nome de arquivo inválido no manifesto.")
    caminho = pasta / nome
    if caminho.resolve().parent != pasta.resolve():
        raise FalhaNacional("Arquivo aponta para fora da pasta do acervo.")
    return caminho


def conferir_hash(caminho, esperado):
    if not isinstance(esperado, str) or not re.fullmatch(r"[a-f0-9]{64}", esperado):
        raise FalhaNacional(f"Hash ausente/inválido: {caminho.name}.")
    st = caminho.stat()
    chave = (str(caminho.resolve()), st.st_size, st.st_mtime_ns, st.st_ctime_ns)
    # Cache limitado a este processo e invalidado se o arquivo mudar.
    if _hashes.get(chave) != esperado:
        calculado = hashlib.sha256()
        with caminho.open("rb") as arquivo:
            for bloco in iter(lambda: arquivo.read(4 * 1024 * 1024), b""):
                calculado.update(bloco)
        if calculado.hexdigest() != esperado:
            raise FalhaNacional(f"Hash divergente: {caminho.name}.")
        _hashes[chave] = esperado


def ler_json_conferido(caminho, esperado):
    conferir_hash(caminho, esperado)
    return json.loads(caminho.read_bytes())


def publicar(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=caminho.parent, suffix=".tmp", delete=False) as arq:
        temporario = Path(arq.name)
        arq.write(dados)
    try:
        temporario.replace(caminho)
    finally:
        temporario.unlink(missing_ok=True)


def json_bytes(valor):
    return json.dumps(valor, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def prefixos_do_ente(ente):
    ambito, uf = ente["ambito"], ente["uf"]
    if ambito == "federal":
        return ["federal/", "constituicao.md", "reguladores/", "tratados/"]
    if not re.fullmatch(r"[A-Z]{2}", uf):
        raise FalhaNacional("UF inválida para o recorte.")
    if ambito in {"estadual", "distrital"}:
        return [f"estaduais/{uf}/"]
    if ambito == "municipal":
        from unicodedata import normalize
        nome = normalize("NFKD", ente["ente"]).encode("ascii", "ignore").decode().lower()
        nome = re.sub(r"[^a-z0-9]+", "-", nome).strip("-")
        if nome:
            return [f"municipais/{uf}/{nome}/"]
    raise FalhaNacional("Âmbito ou nome inválido para o recorte.")


def caminho_no_escopo(caminho, prefixos):
    return any(caminho.startswith(p) if p.endswith("/") else caminho == p for p in prefixos)


def materializar_trecho(doc, trecho, lote):
    caminho = doc["caminho_exemplo"]
    texto = trecho["texto"]
    if (not doc.get("cobertura_literal_corpo") or not texto.strip()
            or len(texto) != trecho["fim_corpo"] - trecho["inicio_corpo"]
            or not isinstance(caminho, str) or not caminho.endswith(".md")
            or any(p in {"", ".", ".."} for p in caminho.split("/"))):
        raise FalhaNacional("Texto ou caminho de origem inconsistente.")
    meta = doc.get("metadados") or {}
    titulo = meta.get("titulo")
    if not titulo and meta.get("tipo") and meta.get("numero"):
        ano = re.match(r"^(\d{4})(?:-|$)", str(meta.get("data", "")))
        if ano:
            titulo = f"{meta['tipo']} {meta['numero']}/{ano[1]}"
    return {
        "ato": titulo or caminho,
        "texto": texto,
        "origem": {
            "caminho": caminho, "url": f"https://github.com/EduardoRamos84/leis-brasil/blob/{COMMIT}/{quote(caminho)}",
            "fonte_registrada": meta.get("fonte"), "sha_documento": doc["sha"],
            "id_trecho": trecho["id"], "indice_no_documento": trecho["indice"], "lote": lote,
        },
    }


class AcervoNacional:
    def __init__(self, pasta):
        self.pasta = Path(pasta).expanduser().resolve()
        self.indices = self.pasta / "indice_faiss_nacional_v1"
        bruto = (self.indices / "manifesto_faiss.json").read_bytes()
        self.assinatura = sha256(bruto)
        if self.assinatura != MANIFESTO_SHA256:
            raise FalhaNacional("Manifesto diferente da base nacional conferida nesta versão.")
        self.manifesto = json.loads(bruto)
        cfg = self.manifesto["configuracao"]
        if (self.manifesto.get("concluido") is not True or
                (cfg.get("commit"), cfg.get("modelo"), cfg.get("dimensoes"),
                 cfg.get("tipo"), cfg.get("similaridade")) !=
                (COMMIT, MODELO, DIMENSOES, "IndexFlatIP", "cosseno")):
            raise FalhaNacional("Manifesto incompleto ou incompatível com o FAISS nacional conferido.")
        plano = ler_json_conferido(self.pasta / "preparacao_batch_v1" / "estado_preparacao.json",
                                  cfg["preparacao_sha256"])
        frag = ler_json_conferido(self.pasta / "estado_fragmentacao.json",
                                 plano["configuracao"]["estado_origem_sha256"])
        if (plano["configuracao"]["commit"] != COMMIT or frag["configuracao"]["commit"] != COMMIT
                or plano["configuracao"].get("modelo") != MODELO
                or plano["configuracao"].get("dimensoes") != DIMENSOES):
            raise FalhaNacional("Estados de origem pertencem a outra configuração.")
        self.lotes, self.partes = frag["lotes"], self.manifesto["partes"]
        self.entradas = {}
        for fonte in plano["fontes"]:
            origem = fonte["indice"]
            if type(origem) is not int or not 0 <= origem < len(self.lotes):
                raise FalhaNacional("Origem inválida na preparação.")
            if sum(p["entradas"] for p in fonte["partes"]) != self.lotes[origem]["trechos"]:
                raise FalhaNacional("Quantidade de trechos divergente na preparação.")
            for entrada in fonte["partes"]:
                nome = entrada["arquivo"]
                if nome in self.entradas:
                    raise FalhaNacional("Entrada repetida na preparação.")
                self.entradas[nome] = (origem, entrada["entradas"])
        nomes = [n for p in self.partes.values() for n in p["lotes"]]
        if (len(nomes) != len(set(nomes)) or set(nomes) != set(self.entradas)
                or {origem for origem, _ in self.entradas.values()} != set(range(len(self.lotes)))
                or sum(p["vetores"] for p in self.partes.values()) != self.manifesto["vetores_indexados"]
                or sum(l["trechos"] for l in self.lotes) != self.manifesto["vetores_indexados"]):
            raise FalhaNacional("Cobertura divergente entre manifesto, preparação e textos.")
        for parte in self.partes.values():
            if sum(self.entradas[n][1] for n in parte["lotes"]) != parte["vetores"]:
                raise FalhaNacional("Contagem da parte não corresponde às entradas.")

    def conferir_disponibilidade(self):
        arquivos = [arquivo_seguro(self.indices, p[c]) for p in self.partes.values()
                    for c in ("indice", "ids")]
        arquivos += [arquivo_seguro(self.pasta, l[c]) for l in self.lotes
                     for c in ("arquivo_documentos", "arquivo_trechos")]
        ausentes = [str(p) for p in arquivos if not p.is_file()]
        return {"status": "arquivos_disponiveis" if not ausentes else "arquivos_ausentes",
                "commit": COMMIT, "modelo": MODELO, "dimensoes": DIMENSOES,
                "partes": len(self.partes), "vetores": self.manifesto["vetores_indexados"],
                "arquivos_ausentes": len(ausentes), "exemplos_ausentes": ausentes[:8],
                "limite": "Verificação de presença e estados; os binários são conferidos antes de cada uso."}

    def iterar_lote(self, numero, chave):
        lote = self.lotes[numero]
        caminho = arquivo_seguro(self.pasta, lote[chave])
        conferir_hash(caminho, lote["arquivos_sha256"][caminho.name])
        quantidade = 0
        with gzip.open(caminho, "rt", encoding="utf-8") as arquivo:
            for linha in arquivo:
                quantidade += 1
                yield json.loads(linha)
        campo = "documentos" if chave == "arquivo_documentos" else "trechos"
        if quantidade != lote[campo]:
            raise FalhaNacional(f"Contagem divergente em {caminho.name}.")

    def conferir_consulta(self, ente):
        """Confere o conjunto de consulta, que dispensa Git e lotes de preparo."""
        arquivos = [arquivo_seguro(self.indices, p[c]) for p in self.partes.values()
                    for c in ("indice", "ids")]
        ausentes = [str(p) for p in arquivos if not p.is_file()]
        if ausentes:
            return {"status": "arquivos_de_consulta_ausentes", "arquivos_ausentes": len(ausentes),
                    "exemplos_ausentes": ausentes[:8]}
        recorte = self.carregar_recorte(ente)
        return {"status": "consulta_preparada", "partes_disponiveis": len(self.partes),
                "recorte": self.resumo_recorte(recorte), "arquivos_ausentes": 0,
                "limite": "Estados e hash do recorte conferidos; índices e mapas são conferidos antes da busca. "
                          "Outros entes exigem seus próprios recortes preparados."}

    def ler_lote(self, numero, chave):
        """Compatibilidade para inspeções pequenas; preparação usa iterar_lote."""
        return list(self.iterar_lote(numero, chave))

    def ids_parte(self, nome):
        parte = self.partes[nome]
        mapa = ler_json_conferido(arquivo_seguro(self.indices, parte["ids"]), parte["sha256"][parte["ids"]])
        if (not isinstance(mapa, list) or len(mapa) != parte["vetores"]
                or any(not isinstance(i, str) for i in mapa) or len(set(mapa)) != len(mapa)):
            raise FalhaNacional(f"Mapa de IDs inválido em {nome}.")
        return mapa

    def abrir_indice(self, nome):
        import faiss
        parte = self.partes[nome]
        caminho = arquivo_seguro(self.indices, parte["indice"])
        # Hash antes do leitor binário; nada de pickle/load_local.
        conferir_hash(caminho, parte["sha256"][parte["indice"]])
        indice = faiss.read_index(str(caminho))
        if (type(indice).__name__ != "IndexFlatIP" or indice.d != DIMENSOES
                or indice.ntotal != parte["vetores"] or indice.metric_type != faiss.METRIC_INNER_PRODUCT):
            raise FalhaNacional(f"Estrutura do FAISS incompatível em {nome}.")
        return indice

    def buscar_em_todas_as_partes(self, vetor, k: int = K_CANDIDATOS_FAISS):
        """Classifica os vetores de todas as partes antes de recuperar qualquer texto."""
        import numpy as np

        if type(k) is not int or k < 1:
            raise FalhaNacional("A quantidade de candidatos FAISS deve ser um inteiro positivo.")
        melhores = []
        for nome in sorted(self.partes):
            indice = self.abrir_indice(nome)
            quantidade = min(k, indice.ntotal)
            if quantidade:
                scores, posicoes = indice.search(vetor, quantidade)
                for score, posicao in zip(scores[0], posicoes[0], strict=True):
                    if not np.isfinite(score) or not 0 <= posicao < indice.ntotal:
                        raise FalhaNacional(f"Resultado inválido na parte {nome}.")
                    melhores.append((float(score), nome, int(posicao)))
            del indice
            melhores.sort(key=lambda item: (-item[0], item[1], item[2]))
            del melhores[k:]
        return self.resolver_resultados(melhores)

    def resolver_resultados(self, melhores):
        """Liga cada posição vencedora ao ID, ao lote de origem e ao Markdown."""
        por_parte = {}
        for score, nome, posicao in melhores:
            por_parte.setdefault(nome, []).append(posicao)
        ids = {}
        por_lote = {}
        for nome, posicoes in por_parte.items():
            mapa = self.ids_parte(nome)
            inicio = 0
            for entrada in self.partes[nome]["lotes"]:
                lote, tamanho = self.entradas[entrada]
                for posicao in posicoes:
                    if inicio <= posicao < inicio + tamanho:
                        ident = mapa[posicao]
                        ids[nome, posicao] = ident
                        por_lote.setdefault(lote, set()).add(ident)
                inicio += tamanho
            del mapa
        if len(ids) != len(melhores) or len(set(ids.values())) != len(melhores):
            raise FalhaNacional("Posição sem origem ou ID repetido no resultado nacional.")

        encontrados = {}
        for lote, procurados in por_lote.items():
            trechos = {}
            for trecho in self.iterar_lote(lote, "arquivo_trechos"):
                ident = trecho["id"]
                if ident in procurados:
                    if ident in trechos:
                        raise FalhaNacional("Trecho repetido no lote de origem.")
                    trechos[ident] = trecho
            if trechos.keys() != procurados:
                raise FalhaNacional("Trecho não localizado no lote indicado pelo índice.")
            shas = {t["sha_documento"] for t in trechos.values()}
            documentos = {}
            for documento in self.iterar_lote(lote, "arquivo_documentos"):
                sha = documento["sha"]
                if sha in shas:
                    if sha in documentos:
                        raise FalhaNacional("Documento repetido no lote de origem.")
                    documentos[sha] = documento
            if documentos.keys() != shas:
                raise FalhaNacional("Documento do trecho ausente no lote de origem.")
            for ident, trecho in trechos.items():
                doc = documentos[trecho["sha_documento"]]
                encontrados[ident] = materializar_trecho(doc, trecho, lote)
        return [(score, encontrados[ids[nome, posicao]]) for score, nome, posicao in melhores]

    def caminho_recorte(self, ente):
        chave = sha256(json_bytes([VERSAO_RECORTE, self.assinatura, prefixos_do_ente(ente)]))[:24]
        return self.pasta / "recortes_bloco28_v2" / (chave + ".sqlite")

    def preparar(self, ente, repositorio, progresso=print):
        """Git e textos são percorridos em fluxo; a seleção fica em SQLite local."""
        from .cache_faiss_nacional_cv import conectar, criar_tabelas
        prefixos = prefixos_do_ente(ente)
        repo = Path(repositorio).expanduser().resolve()
        comando = ["git", f"--git-dir={repo}"] if (repo / "HEAD").is_file() else ["git", "-C", str(repo)]
        progresso("[FAISS] R2: preparação incremental; textos gravados no disco temporário.")
        with TemporaryDirectory(prefix="faiss_preparo_r2_") as temporaria:
            banco = Path(temporaria) / "recorte.sqlite"
            with conectar(banco, escrita=True) as con:
                criar_tabelas(con)
                quantidade_caminhos = 0
                for cabecalho, caminho in listar_git(comando + ["ls-tree", "-r", "-z", "--full-tree", COMMIT, "--", *prefixos]):
                    modo, tipo, sha = cabecalho.split()
                    if not caminho_no_escopo(caminho, prefixos):
                        raise FalhaNacional("Caminho Git fora do ente solicitado.")
                    if tipo == "blob" and modo in {"100644", "100755"} and caminho.endswith(".md"):
                        con.execute("INSERT INTO caminhos VALUES (?,?)", (sha, caminho))
                        quantidade_caminhos += 1
                        if quantidade_caminhos % 10000 == 0:
                            con.commit()
                            progresso(f"[FAISS] Caminhos Git registrados: {quantidade_caminhos}.")
                con.commit()
                documentos_git = con.execute("SELECT COUNT(DISTINCT sha) FROM caminhos").fetchone()[0]
                progresso(f"[FAISS] Git conferido: {documentos_git} conteúdos distintos.")
                quantidade = 0
                if documentos_git:
                    for numero in range(len(self.lotes)):
                        # Somente metadados dos documentos selecionados deste lote.
                        alvos = {}
                        for doc in self.iterar_lote(numero, "arquivo_documentos"):
                            caminhos = [r[0] for r in con.execute("SELECT caminho FROM caminhos WHERE sha=? ORDER BY caminho", (doc["sha"],))]
                            if caminhos:
                                alvos[doc["sha"]] = (doc, caminhos)
                                con.execute("INSERT OR IGNORE INTO vistos VALUES (?)", (doc["sha"],))
                        if alvos:
                            for trecho in self.iterar_lote(numero, "arquivo_trechos"):
                                sha = trecho["sha_documento"]
                                if sha not in alvos:
                                    continue
                                doc, caminhos = alvos[sha]
                                texto = trecho["texto"]
                                if (not texto.strip() or len(texto) != trecho["fim_corpo"] - trecho["inicio_corpo"]
                                        or not doc.get("cobertura_literal_corpo")):
                                    raise FalhaNacional("Trecho sem correspondência literal com o corpo.")
                                meta = metadata_nacional(ente, doc, trecho, caminhos)
                                con.execute("INSERT INTO registros(id,sha,origem,inicio,texto,metadata) VALUES (?,?,?,?,?,?)",
                                            (trecho["id"], sha, numero, trecho["inicio_corpo"], texto, json_bytes(meta).decode()))
                                quantidade += 1
                        con.commit()
                        if (numero + 1) % 25 == 0 or numero + 1 == len(self.lotes):
                            progresso(f"[FAISS] Lotes: {numero + 1}/{len(self.lotes)}; trechos gravados: {quantidade}; RAM: {memoria_mib()} MiB.")
                    faltam = con.execute("SELECT COUNT(*) FROM (SELECT DISTINCT sha FROM caminhos EXCEPT SELECT sha FROM vistos)").fetchone()[0]
                    if faltam:
                        raise FalhaNacional(f"{faltam} conteúdos Git sem registro. Recorte não publicado.")
                origens = {r[0] for r in con.execute("SELECT DISTINCT origem FROM registros")}
                for numero, (nome, parte) in enumerate(self.partes.items(), 1):
                    if not any(self.entradas[n][0] in origens for n in parte["lotes"]):
                        continue
                    mapa = self.ids_parte(nome)  # No máximo uma parte, não todos os IDs.
                    inicio = 0
                    for entrada in parte["lotes"]:
                        origem, contagem = self.entradas[entrada]
                        for pos in range(inicio, inicio + contagem):
                            identificador = mapa[pos]
                            linha = con.execute("SELECT origem,parte FROM registros WHERE id=?", (identificador,)).fetchone()
                            if linha is not None:
                                if linha[0] != origem or linha[1] is not None:
                                    raise FalhaNacional("ID fora da origem prevista ou repetido entre partes.")
                                con.execute("UPDATE registros SET parte=?,posicao=? WHERE id=?", (nome, pos, identificador))
                        inicio += contagem
                    del mapa
                    con.commit()
                    progresso(f"[FAISS] Mapa de posições conferido: {numero}/{len(self.partes)} partes.")
                if con.execute("SELECT 1 FROM registros WHERE parte IS NULL LIMIT 1").fetchone():
                    raise FalhaNacional("Há trechos sem posição conferida no FAISS.")
                resumo = {"versao": VERSAO_RECORTE, "manifesto_sha256": self.assinatura,
                          "prefixos": prefixos, "documentos_git": documentos_git,
                          "documentos_com_vetores": con.execute("SELECT COUNT(DISTINCT sha) FROM registros").fetchone()[0],
                          "trechos": quantidade,
                          "partes": con.execute("SELECT COUNT(DISTINCT parte) FROM registros").fetchone()[0]}
                con.executemany("INSERT INTO resumo VALUES (?,?)", ((k, json.dumps(v)) for k,v in resumo.items()))
                con.commit()
                if con.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                    raise FalhaNacional("Banco temporário inconsistente. Recorte não publicado.")
            # SQLite é construído no disco local, não recebe escritas aleatórias no Drive.
            destino = self.caminho_recorte(ente)
            progresso(f"[FAISS] Publicando recorte: {banco.stat().st_size / 1024**2:.1f} MiB; cópia em blocos.")
            publicar_arquivo(destino, banco)
            return self.resumo_recorte(resumo)

    def carregar_recorte(self, ente):
        from .cache_faiss_nacional_cv import conectar, RegistrosEmDisco, PosicoesEmDisco
        caminho = self.caminho_recorte(ente)
        conferir_hash(caminho, caminho.with_suffix(".sha256").read_text().strip())
        with conectar(caminho) as con:
            dados = {k: json.loads(v) for k,v in con.execute("SELECT chave,valor FROM resumo")}
        if (dados.get("versao") != VERSAO_RECORTE or dados.get("manifesto_sha256") != self.assinatura
                or dados.get("prefixos") != prefixos_do_ente(ente)):
            raise FalhaNacional("Recorte pertence a outro acervo ou ente. Prepare novamente.")
        dados["registros"] = RegistrosEmDisco(caminho, dados["trechos"])
        dados["posicoes"] = PosicoesEmDisco(caminho)
        dados["banco"] = caminho
        return dados

    @staticmethod
    def resumo_recorte(recorte):
        return {"status": "recorte_pronto" if recorte["trechos"] else "sem_vetores_no_recorte",
                **{k: recorte[k] for k in ("prefixos", "documentos_git", "documentos_com_vetores", "trechos", "partes")},
                "limite": "Cobertura do recorte no commit; não certifica vigência ou todo o direito nacional."}

    def buscar(self, recorte, aceita, obter_vetor, k=K_CANDIDATOS_RECORTE, progresso=lambda _: None, resumo=None):
        """Seleção em disco; só uma parte e seus IDs entram na RAM de cada vez."""
        from .cache_faiss_nacional_cv import conectar, registro_da_linha
        if type(k) is not int or not 1 <= k <= 7:
            raise FalhaNacional("k deve estar entre 1 e 7.")
        import faiss
        import numpy as np
        resumo = resumo if resumo is not None else {}
        resumo.update(partes_no_filtro=0, partes_integridade_conferida=0, partes_pesquisadas=0)
        with TRAVA, TemporaryDirectory(prefix="faiss_consulta_r2_") as temporaria, conectar(recorte["banco"]) as origem:
            with conectar(Path(temporaria) / "selecao.sqlite", escrita=True) as selecao:
                selecao.executescript("CREATE TABLE hits(id TEXT PRIMARY KEY,sha TEXT,parte TEXT,posicao INTEGER); CREATE INDEX parte_pos ON hits(parte,posicao); CREATE TABLE documentos(sha TEXT PRIMARY KEY,metadata TEXT);")
                quantidade = 0
                for identificador, sha, texto, meta_json, parte, posicao in origem.execute("SELECT id,sha,texto,metadata,parte,posicao FROM registros"):
                    meta = json.loads(meta_json)
                    if aceita(meta, texto):
                        selecao.execute("INSERT INTO hits VALUES (?,?,?,?)", (identificador,sha,parte,posicao))
                        selecao.execute("INSERT OR IGNORE INTO documentos VALUES (?,?)", (sha,meta_json))
                        quantidade += 1
                        if quantidade % 10000 == 0:
                            selecao.commit()
                selecao.commit()
                resumo.update({"trechos_no_filtro": quantidade,
                    "documentos_no_filtro": selecao.execute("SELECT COUNT(*) FROM documentos").fetchone()[0],
                    "documentos": [json.loads(r[0]) for r in selecao.execute("SELECT metadata FROM documentos ORDER BY sha LIMIT 40")]})
                if not quantidade:
                    return []
                partes = [r[0] for r in selecao.execute("SELECT DISTINCT parte FROM hits ORDER BY parte")]
                resumo["partes_no_filtro"] = len(partes)
                for numero, nome in enumerate(partes, 1):
                    mapa = self.ids_parte(nome)
                    for pos, identificador in selecao.execute("SELECT posicao,id FROM hits WHERE parte=?", (nome,)):
                        if type(pos) is not int or not 0 <= pos < len(mapa) or mapa[pos] != identificador:
                            raise FalhaNacional("Recorte diverge do mapa de posições original.")
                    del mapa
                    indice = self.abrir_indice(nome)
                    del indice
                    resumo["partes_integridade_conferida"] = numero
                    progresso(f"[FAISS] Integridade: {numero}/{len(partes)} partes; RAM: {memoria_mib()} MiB.")
                vetor = np.asarray([obter_vetor()], dtype=np.float32)
                if vetor.shape != (1,DIMENSOES) or not np.isfinite(vetor).all() or np.linalg.norm(vetor) == 0:
                    raise FalhaNacional("Vetor de consulta inválido.")
                faiss.normalize_L2(vetor)
                hits = []
                for numero, nome in enumerate(partes, 1):
                    indice = self.abrir_indice(nome)
                    permitidas = dict(selecao.execute("SELECT posicao,id FROM hits WHERE parte=?", (nome,)))
                    ids = np.asarray(sorted(permitidas), dtype=np.int64)
                    seletor = faiss.IDSelectorArray(ids)
                    scores, posicoes = indice.search(vetor,min(k,len(ids)),params=faiss.SearchParameters(sel=seletor))
                    for score,pos in zip(scores[0],posicoes[0]):
                        if int(pos) not in permitidas or not np.isfinite(score):
                            raise FalhaNacional("Resultado FAISS fora do filtro ou score inválido.")
                        ident = permitidas[int(pos)]
                        linha = origem.execute("SELECT id,texto,metadata FROM registros WHERE id=?", (ident,)).fetchone()
                        hits.append((registro_da_linha(linha),float(score),"busca_faiss_nacional"))
                    del indice, permitidas, ids, seletor
                    hits.sort(key=lambda h: (-h[1],h[0]["id"]))
                    hits = hits[:k]
                    resumo["partes_pesquisadas"] = numero
                    progresso(f"[FAISS] Partes pesquisadas: {numero}/{len(partes)}.")
                return hits


def listar_git(comando):
    """Percorre registros NUL sem capture_output nem split de toda a árvore."""
    with TemporaryFile() as erros:
        processo = subprocess.Popen(comando,stdout=subprocess.PIPE,stderr=erros)
        expirou = Event()
        def encerrar():
            expirou.set()
            processo.kill()
        timer = Timer(180,encerrar)
        timer.daemon = True
        timer.start()
        try:
            pendente = b""
            while True:
                bloco = processo.stdout.read(65536)
                if not bloco:
                    break
                pedaços = (pendente + bloco).split(b"\0")
                pendente = pedaços.pop()
                for registro in pedaços:
                    cabecalho,caminho = registro.split(b"\t",1)
                    yield cabecalho.decode("ascii"),caminho.decode("utf-8")
            retorno = processo.wait()
            if retorno or expirou.is_set() or pendente:
                erros.seek(0)
                detalhe = erros.read(8192).decode("utf-8",errors="replace")
                raise FalhaNacional(f"Git não concluiu a listagem (código {retorno}; timeout={expirou.is_set()}): {detalhe}")
        finally:
            timer.cancel()
            if processo.poll() is None:
                processo.kill()
                processo.wait()
            processo.stdout.close()


def memoria_mib():
    """Diagnóstico Linux/Colab; não altera limites ou recursos do ambiente."""
    try:
        for linha in Path("/proc/self/status").read_text().splitlines():
            if linha.startswith("VmRSS:"):
                return round(int(linha.split()[1]) / 1024,1)
    except (OSError,ValueError):
        pass
    return "não disponível"


def publicar_arquivo(destino, origem):
    """Copia em blocos e publica somente o SQLite concluído, sem read_bytes grande."""
    destino.parent.mkdir(parents=True,exist_ok=True)
    hash_final = hashlib.sha256()
    with NamedTemporaryFile(dir=destino.parent,suffix=".tmp",delete=False) as arquivo:
        temporario = Path(arquivo.name)
        try:
            with origem.open("rb") as entrada:
                for bloco in iter(lambda: entrada.read(4*1024*1024),b""):
                    arquivo.write(bloco)
                    hash_final.update(bloco)
        except BaseException:
            arquivo.close()
            temporario.unlink(missing_ok=True)
            raise
    try:
        temporario.replace(destino)
        publicar(destino.with_suffix(".sha256"),hash_final.hexdigest().encode())
    finally:
        temporario.unlink(missing_ok=True)


def metadata_nacional(ente, doc, trecho, caminhos):
    sha,caminho,meta = doc["sha"],caminhos[0],doc.get("metadados") or {}
    return {"acervo":"faiss_nacional","documento_id":"NAC-"+sha,
        "titulo":meta.get("titulo") or caminho,"ambito":ente["ambito"],"uf":ente["uf"],"ente":ente["ente"],
        "commit":COMMIT,"sha_git_documento":sha,"sha256_fonte_texto":doc["corpo_sha256"],
        "url":f"https://github.com/EduardoRamos84/leis-brasil/blob/{COMMIT}/{quote(caminho)}",
        "fonte_registrada":meta.get("fonte"),"caminho":caminho,"caminhos_no_recorte":caminhos,
        "versao":meta.get("versao_texto"),"inicio_trecho":trecho["inicio_corpo"],"fim_trecho":trecho["fim_corpo"],
        "indice_no_documento":trecho["indice"],"pagina":None,"pagina_referencia":"Markdown sem paginação física",
        "extracao":"markdown; qualidade/OCR da origem não reavaliados",
        "situacao_declarada_na_copia":meta.get("situacao"),"vigencia_confirmada":False}
