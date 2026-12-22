"""Queue (Enqueue) por conversa. Não depende do LangGraph, de LLM ou do domínio."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from uuid import uuid4
if __package__:
    from .privacidade import sanitizar, categorias, mascarar
else:
    from privacidade import sanitizar, categorias, mascarar


# Apenas a reserva do arquivo é compartilhada. Conversas diferentes podem progredir juntas.
_abertas = set()
_reserva = Lock()


def ler_fila(arquivo):
    arquivo = Path(arquivo)
    if not arquivo.exists():
        return {"pendentes": [], "eventos": [], "situacao": "livre"}
    return json.loads(arquivo.read_text(encoding="utf-8"))


@contextmanager
def abrir_fila(arquivo, executar, avisar=print):
    """Um consumidor por arquivo nesta sessão. Ao sair, aguarda o trabalho em curso."""
    arquivo = Path(arquivo).resolve()
    with _reserva:
        if arquivo in _abertas:
            raise RuntimeError("Esta conversa já está aberta na sessão.")
        _abertas.add(arquivo)
    try:
        with ThreadPoolExecutor(max_workers=1, thread_name_prefix="fila26") as pool:
            fila = FilaConversa(arquivo, executar, avisar, pool)
            try:
                yield fila
            finally:
                fila.aguardar()
    finally:
        with _reserva:
            _abertas.remove(arquivo)


class FilaConversa:
    """O executor recebe um pedido e uma retomada opcional e devolve uma pausa ou None."""

    def __init__(self, arquivo, executar, avisar, pool):
        self.arquivo, self.executar, self.avisar = arquivo, executar, avisar
        self.pool, self.trava, self.futuro = pool, Lock(), None
        self.dados = ler_fila(arquivo)
        # Uma sessão interrompida não reinicia consultas automaticamente.
        if self.dados["pendentes"] and self.dados["situacao"] != "pausada":
            self.dados["situacao"] = "recuperar"

    def estado(self):
        with self.trava:
            return deepcopy(self.dados)

    def _gravar(self, evento, item, **campos):
        eventos = self.dados["eventos"]
        eventos.append(dict(ordem=len(eventos) + 1, evento=evento,
                            hora_utc=datetime.now(timezone.utc).isoformat(),
                            pedido=item["id"], turno=item["turno"], **campos))
        # Substituir apenas após concluir a escrita. O histórico final fica no SQLite.
        try:
            with TemporaryDirectory(dir=self.arquivo.parent) as tmp:
                novo = Path(tmp) / "fila.json"
                novo.write_text(json.dumps(self.dados, ensure_ascii=False), encoding="utf-8")
                novo.replace(self.arquivo)
        except BaseException:
            self.dados = ler_fila(self.arquivo)
            raise

    def enviar(self, texto, identificador=None, *, tipos_pii=(), lote=None, tamanho_lote=1):
        # Também cobre quem chama diretamente a fila, antes de gravar o pedido.
        texto, detectados = sanitizar(texto.strip())
        tipos = categorias(tipos_pii, detectados)
        preparar = getattr(self.executar, "preparar_entrada_28", None)
        if preparar is not None:
            texto = preparar(texto, tipos)
        if not texto:
            raise ValueError("A pergunta está vazia.")
        chave = identificador or uuid4().hex
        with self.trava:
            d = self.dados
            if any(e["pedido"] == chave for e in d["eventos"]):
                return chave
            numero = 1 + sum(e["evento"] == "recebida" for e in d["eventos"])
            item = dict(id=chave, turno=numero, texto=texto)
            if tipos:
                item["pii_redacted"] = tipos
            anteriores = len(d["pendentes"])
            d["pendentes"].append(item)
            grupo = dict(lote=lote, tamanho_lote=tamanho_lote) if lote else {}
            self._gravar("recebida", item, anteriores=anteriores, **grupo)
            if anteriores:
                self.avisar(f"Turno {numero} na fila · {anteriores} pedido(s) à frente.")
            else:
                self.avisar(f"Turno {numero} recebido.")
                self._iniciar()
            return chave

    def retomar(self, pedido, resposta=None, *, pausa_id=None):
        """O ID da pausa impede aplicar uma decisão atrasada a outra solicitação."""
        with self.trava:
            d = self.dados
            if not d["pendentes"] or d["pendentes"][0]["id"] != pedido:
                raise ValueError("O pedido não é o primeiro da fila.")
            if d["situacao"] == "pausada":
                if resposta is None or not pausa_id or d["pausa"]["id"] != pausa_id:
                    raise ValueError("Confira a pausa e a resposta antes de retomar.")
            elif d["situacao"] not in ("falha", "recuperar") or resposta is not None:
                raise ValueError("Não há uma retomada compatível com este comando.")
            self._iniciar(mascarar(resposta), pausa_id)

    def _iniciar(self, resposta=None, pausa_id=None):
        self.dados["situacao"] = "executando"
        self.futuro = self.pool.submit(self._consumir, resposta, pausa_id)

    def aguardar(self):
        with self.trava:
            futuro = self.futuro
        if futuro is not None:
            futuro.result()
        return self.estado()

    def _consumir(self, resposta, pausa_id):
        while True:
            with self.trava:
                d = self.dados
                item = d["pendentes"][0]
                repetido = any(e["pedido"] == item["id"] and e["evento"] == "início"
                               for e in d["eventos"])
                d.pop("pausa", None)
                self._gravar("retomada" if repetido else "início", item, pausa_id=pausa_id)
            # Nenhuma trava da fila permanece presa durante uma consulta.
            try:
                pausa = self.executar(dict(item), resposta, pausa_id)
            except Exception as erro:
                with self.trava:
                    self.dados["situacao"] = "falha"
                    self._gravar("falha", item, erro=type(erro).__name__)
                self.avisar(f"Falha no turno {item['turno']} ({type(erro).__name__}). "
                            "Fila preservada. Confira a causa antes de usar /retomar.")
                return
            with self.trava:
                # O checkpoint já foi fechado e gravado pelo executor.
                if pausa is not None:
                    d.update(situacao="pausada", pausa=pausa)
                    self._gravar("pausa", item, pausa_id=pausa["id"], tipo=pausa["tipo"])
                    self.avisar("Turno pausado. Use /responder para atender ao pedido pendente.")
                    return
                d["pendentes"].pop(0)
                if not d["pendentes"]:
                    d["situacao"] = "livre"
                resultado = getattr(self.executar, "resultado_95", None)
                status = resultado[1] if resultado and resultado[0] == item["id"] else None
                self._gravar("fim", item, **({"status":status} if status else {}))
                if not d["pendentes"]:
                    return
                self.avisar(f"Fila · iniciando o turno {d['pendentes'][0]['turno']}.")
                resposta = pausa_id = None
