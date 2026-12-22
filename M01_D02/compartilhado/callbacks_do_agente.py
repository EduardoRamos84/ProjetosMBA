"""Eventos do modelo, das ferramentas e métricas por pergunta no TXT da sessão."""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime
from threading import Lock
from time import perf_counter
from typing import TextIO
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler


_medidor_ativo = ContextVar("medidor_do_turno", default=None)


def registrar_uso_vetorial(etapa, modelo, uso):
    """Registra o uso informado pelo provedor durante uma chamada interna da busca."""
    medidor = _medidor_ativo.get()
    if medidor is None:
        return
    total = getattr(uso, "total_tokens", None)
    with medidor.escrita:
        print(f"[busca vetorial] {etapa} | {modelo} | tokens informados: {numero(total)}",
              file=medidor.arquivo, flush=True)


def numero(valor):
    return "não informado" if valor is None else f"{valor:,}".replace(",", ".")


def segundos(valor):
    return f"{valor:.3f}".replace(".", ",") + " s"


def somar_tokens(valores):
    # Uma chamada sem consumo informado deixa a soma parcial, mesmo se outra informou zero.
    conhecidos = [valor for valor in valores if valor is not None]
    if len(conhecidos) == len(valores):
        return numero(sum(conhecidos))
    if not conhecidos:
        return "não informado"
    return f"{numero(sum(conhecidos))} (parcial: {len(conhecidos)} de {len(valores)} chamadas)"


@dataclass
class MedidaDoModelo:
    numero: int
    duracao: float | None = None
    entrada: int | None = None
    saida: int | None = None
    total: int | None = None

    def ler_consumo(self, resposta):
        # Cada model.invoke do agente envia uma conversa. O mesmo consumo pode vir
        # tanto na resposta bruta do provedor quanto na mensagem do LangChain.
        geracoes = resposta.generations
        mensagem = getattr(geracoes[0][0], "message", None) if geracoes and geracoes[0] else None
        metadados = getattr(mensagem, "response_metadata", {})
        uso = (resposta.llm_output or {}).get("token_usage") or metadados.get("token_usage")
        if uso:
            # Prefira os campos originais. Se vier apenas o total, preserve a lacuna nos demais.
            self.entrada = uso.get("prompt_tokens")
            self.saida = uso.get("completion_tokens")
        else:
            uso = getattr(mensagem, "usage_metadata", None) or {}
            self.entrada = uso.get("input_tokens")
            self.saida = uso.get("output_tokens")
        self.total = uso.get("total_tokens")
        if self.total is None and self.entrada is not None and self.saida is not None:
            self.total = self.entrada + self.saida
        ferramentas = [c["name"] for c in getattr(mensagem, "tool_calls", [])]
        return "pediu " + ", ".join(ferramentas) if ferramentas else "devolveu resposta"


class RegistroCallbacks(BaseCallbackHandler):
    """Liga cada término ou exceção ao início da mesma chamada pelo run_id."""

    def __init__(self, arquivo: TextIO):
        self.arquivo = arquivo
        self.escrita = Lock()
        self.chamadas: dict[UUID, tuple[str, float]] = {}
        self.modelos: dict[UUID, MedidaDoModelo] = {}

    @contextmanager
    def medir_pergunta(self, nome_modelo: str):
        # Cada pergunta tem seu próprio total. O relógio inclui também o trabalho do grafo.
        with self.escrita:
            self.modelos.clear()
        inicio = perf_counter()
        contexto = _medidor_ativo.set(self)
        concluida = False
        try:
            yield
            concluida = True
        finally:
            _medidor_ativo.reset(contexto)
            tempo_pergunta = segundos(perf_counter() - inicio)
            with self.escrita:
                medidas = list(self.modelos.values())
                entrada = somar_tokens([m.entrada for m in medidas])
                saida = somar_tokens([m.saida for m in medidas])
                total = somar_tokens([m.total for m in medidas])
                duracoes = [m.duracao for m in medidas if m.duracao is not None]
                tempo_modelo = segundos(sum(duracoes)) if len(duracoes) == len(medidas) else "indisponível"
                chamadas = "1 chamada" if len(medidas) == 1 else f"{len(medidas)} chamadas"
                fim = "até a resposta" if concluida else "até a interrupção"
                resumo = (f"{nome_modelo} | {chamadas} | tokens: {total} | "
                          f"{tempo_modelo} no modelo | {tempo_pergunta} {fim}")
                print(f"Tokens da pergunta | entrada: {entrada} | saída: {saida}", file=self.arquivo)
                print(resumo, file=self.arquivo, flush=True)
                print(resumo)

    def _registrar(self, evento: str, nome: str, run_id: UUID, detalhe: str = "") -> None:
        hora = datetime.now().isoformat(timespec="milliseconds")
        self.arquivo.write(f"[callback] {hora} | {evento} | {nome} | id={run_id}{detalhe}\n")
        self.arquivo.flush()

    def _iniciar(self, evento: str, nome: str, run_id: UUID) -> None:
        instante = perf_counter()
        with self.escrita:
            self.chamadas[run_id] = (nome, instante)
            if evento == "on_chat_model_start":
                self.modelos[run_id] = MedidaDoModelo(numero=len(self.modelos) + 1)
            self._registrar(evento, nome, run_id)

    def _concluir(self, evento: str, run_id: UUID, erro: BaseException | None = None, resposta=None, tool_call_id=None) -> None:
        instante = perf_counter()
        with self.escrita:
            chamada = self.chamadas.pop(run_id, None)
            nome, detalhe = "chamada", " | duração indisponível"
            if chamada is not None:
                nome, inicio = chamada
                duracao = instante - inicio
                detalhe = f" | duração={duracao:.3f} s"
                # Só uma chamada ao modelo entra na conta de tokens. As ferramentas
                # continuam registrando sua própria duração no TXT.
                medida = self.modelos.get(run_id)
                if medida is not None:
                    medida.duracao = duracao
                    acao = medida.ler_consumo(resposta) if resposta is not None else "sem resposta"
                    if erro is not None:
                        acao = "falhou"
                    detalhe += (f" | chamada {medida.numero}: {acao} | entrada: {numero(medida.entrada)}"
                                f" | saída: {numero(medida.saida)} | tokens: {numero(medida.total)}")
            if tool_call_id:
                detalhe += f" | tool_call_id={tool_call_id}"
            if erro is not None:
                detalhe += f" | exceção={type(erro).__name__}"
            self._registrar(evento, nome, run_id, detalhe)

    def on_chat_model_start(self, serialized, messages, *, run_id, metadata=None, **kwargs):
        nome = (metadata or {}).get("ls_model_name") or (serialized or {}).get("name") or "modelo de chat"
        self._iniciar("on_chat_model_start", nome, run_id)

    def on_llm_end(self, response, *, run_id, **kwargs):
        self._concluir("on_llm_end", run_id, resposta=response)

    def on_llm_error(self, error, *, run_id, **kwargs):
        self._concluir("on_llm_error", run_id, error, resposta=kwargs.get("response"))

    def on_tool_start(self, serialized, input_str, *, run_id, **kwargs):
        nome = (serialized or {}).get("name") or kwargs.get("name") or "ferramenta"
        self._iniciar("on_tool_start", nome, run_id)

    def on_tool_end(self, output, *, run_id, **kwargs):
        self._concluir("on_tool_end", run_id, tool_call_id=getattr(output, "tool_call_id", None))

    def on_tool_error(self, error, *, run_id, **kwargs):
        self._concluir("on_tool_error", run_id, error)
