"""Apresentação da 26F. O consumidor, os checkpoints e a política de fila continuam no agente."""
from contextlib import redirect_stdout
from html import escape
from pathlib import Path
from threading import Lock
from uuid import uuid4, uuid5, UUID
import json
import sys

from .fila import abrir_fila


class Saida:
    """Encaminha o texto ao TXT da célula e os eventos de tela ao painel da conversa."""
    def __init__(self, console, ocultar):
        self.console, self.ocultar = console, ocultar
        self.gravar = getattr(console, "gravador", None)
        self.trava = Lock()
        self.canal_26 = Lock()
        self.eventos = []
        self.cartoes = []
        self.erro_log = False

    def __getattr__(self, nome):
        # O Colab consulta atributos do console ao trocar mensagens com o navegador.
        return getattr(self.console, nome)

    def _registrar(self, texto):
        if self.gravar and not self.erro_log:
            try:
                self.gravar(texto)
            except (OSError, ValueError):
                self.erro_log = True

    def write(self, texto):
        if isinstance(texto,str) and " | tokens: " in texto:texto=texto.replace(" no modelo | "," acumulados no modelo | ")
        if texto:
            with self.trava:
                limpo = self.ocultar(texto)
                self._registrar(limpo)
                self.eventos.append(("texto", limpo))
        return len(texto)

    def flush(self):
        self.console.flush()

    def cartao_26(self, html, texto):
        # O único HTML dinâmico vem de cartao_resposta_19, que escapa os campos.
        with self.trava:
            self._registrar(texto + "\n")
            self.eventos.append(("cartao", html))
            self.cartoes.append(html)

    def retirar(self):
        with self.trava:
            eventos, self.eventos = self.eventos, []
        partes, lote = [], []
        for tipo, valor in eventos:
            if tipo == "texto":
                lote.append(valor.replace("Use /responder para atender ao pedido pendente.", "Use o formulário da pausa.")
                                  .replace("antes de usar /retomar.", "antes de usar Retomar pedido."))
            else:
                if lote:
                    partes.append(("texto", "".join(lote)))
                    lote.clear()
                partes.append((tipo, valor))
        if lote:
            partes.append(("texto", "".join(lote)))
        return partes


def lotes_95(eventos):
    """Somente um fim confirmado conta como entrega. Uma pausa pertence ao mesmo pedido."""
    from datetime import datetime
    grupos, donos = {}, {}
    for e in eventos:
        id_ = e["pedido"]
        if e["evento"] == "recebida" and e.get("lote"):
            g = grupos.setdefault(e["lote"], dict(id=e["lote"], numero=len(grupos)+1,
                primeiro=e["turno"], previstas=e["tamanho_lote"], recebidas=0, concluidas=0,
                pausas=0, revisoes=0, retidas=0, datadas=0, parciais=0, inicio=e["hora_utc"], segundos=0))
            g["recebidas"] += 1
            donos[id_] = g
        elif id_ in donos:
            g = donos[id_]
            if e["evento"] == "pausa":
                g["pausas"] += 1
                g["revisoes"] += int(e.get("tipo") not in ("complemento_a2a","escopo_regime_95","complemento_router_35"))
            if e["evento"] == "fim":
                g["concluidas"] += 1
                g["retidas"] += int(e.get("status")=="retida")
                g["parciais"] += int(e.get("status")=="parcial")
                g["datadas"] += int(e.get("status")=="datada")
                g["segundos"] = max(0, round((datetime.fromisoformat(e["hora_utc"])-
                                             datetime.fromisoformat(g["inicio"])).total_seconds()))
                del donos[id_]
    return list(grupos.values())


class Atendimento:
    """Confirma cada envio gravado. Nunca trata uma pergunta como autorização."""
    def __init__(self, fila, saida, ler_pausa, decidir, suspensao=None):
        self.suspensao = suspensao
        self.avisos = []
        self._iniciar(fila, saida, ler_pausa, decidir)
        if suspensao is not None:
            from . import governanca as gov
            for item in fila.estado()["pendentes"]:
                self.alertar(gov.aviso(item["texto"]))

    def alertar(self, mensagem):
        if mensagem and mensagem not in self.avisos:
            self.avisos.append(mensagem)

    def _iniciar(self, fila, saida, ler_pausa, decidir):
        self.fila, self.saida = fila, saida
        self.ler_pausa, self.decidir = ler_pausa, decidir
        self.fechando = False
        self.pausa = self.pedido = None
        self.ticket = uuid4().hex
        self.recibo = None

    def quadro(self):
        dados = self.fila.estado()
        situacao, itens = dados["situacao"], dados["pendentes"]
        futuro = self.fila.futuro
        if futuro is not None and futuro.done() and futuro.exception() is not None:
            # Uma falha de gravação exige reabrir o arquivo, sem novo envio automático.
            futuro.result()
        pausa = dados.get("pausa") if situacao == "pausada" else None
        if pausa != self.pausa:
            self.pedido = self.ler_pausa(dados) if pausa else None
            self.pausa = pausa
        ativo = bool(itens) and situacao == "executando"
        final = self.fechando and not ativo
        quadro = dict(orientacoes=list(self.avisos), estado=situacao, encerrando=self.fechando, fim=final,
                      total=len(itens), espera=max(0, len(itens)-int(ativo)),
                      entregues=sum(e["evento"] == "fim" for e in dados["eventos"]),
                      pendentes=[dict(turno=p["turno"], texto=p["texto"][:150]) for p in itens],
                      primeiro=itens[0]["id"] if itens else None,
                      ticket=self.ticket, recibo=self.recibo, eventos=self.saida.retirar(),
                      erro_log=self.saida.erro_log, pausa=pausa, pedido=self.saida.ocultar(self.pedido))
        if self.suspensao is not None:
            quadro["lotes"] = lotes_95(dados["eventos"])
            quadro["ocorrencia"] = len(dados["eventos"]) if situacao in ("falha","recuperar") else 0
            if situacao=="falha":
                quadro["ocorrencia"] = next((e["ordem"] for e in reversed(dados["eventos"]) if e["evento"]=="falha"),0)
        self.recibo = None
        return quadro

    def receber(self, evento):
        if not evento or self.fechando or evento.get("ticket") != self.ticket:
            return
        ticket, self.ticket = self.ticket, uuid4().hex
        acao = evento.get("acao")
        recibo = self.recibo = dict(acao=acao, aceitas=0, erro="", aviso="")
        dados = self.fila.estado()
        if acao == "suspender" and self.suspensao is not None:
            self.suspensao.set()
            if hasattr(self.suspensao,"operador"):
                from .trilha_29 import registrar_operador
                registrar_operador(self.fila.arquivo,"suspender",self.suspensao.operador,
                    self.suspensao.responsavel,dados["pendentes"][0]["id"] if dados["pendentes"] else None)
            recibo["aviso"]="Novas delegações suspensas. Encerre e reabra o painel para voltar a pesquisar."
            self.saida.write("Suspensão solicitada pelo operador. A chamada em curso pode terminar.\n")
            return
        if acao == "encerrar":
            self.fechando = True
            self.saida.write("\nEntrada encerrada. Aguardando a conclusão ou a próxima pausa.\n")
            return
        if acao in {"enviar", "lote"}:
            texto = evento["texto"].strip()
            linhas = [texto] if acao == "enviar" else [s.strip() for s in texto.splitlines() if s.strip()]
            if not texto:
                recibo["erro"] = "Escreva uma pergunta antes de enviar."
                return
            if getattr(getattr(self.fila,"executar",None),"limite_31",None) and any(len(l)>4000 for l in linhas):
                recibo["erro"]="Cada pergunta aceita até 4.000 caracteres. Nenhum pedido enviado."
                return
            for i, linha in enumerate(linhas):
                identificador = uuid5(UUID(ticket), str(i)).hex
                try:
                    if self.suspensao is not None:
                        from . import governanca as gov
                        # Dar o aviso no recebimento, mesmo com outro turno em pausa.
                        seguro, tipos = gov.sanitizar(linha)
                        self.alertar(gov.aviso(seguro))
                        limpo = gov.preparar_envio(seguro, self.saida.ocultar)
                        grupo = dict(lote=ticket,tamanho_lote=len(linhas)) if acao=="lote" else {}
                        self.fila.enviar(limpo, identificador, tipos_pii=tipos, **grupo)
                    else:
                        self.fila.enviar(self.saida.ocultar(linha), identificador)
                except OSError:
                    recibo["restante"] = "\n".join(linhas[i:]) if acao == "lote" else texto
                    recibo["erro"] = "Falha ao salvar. Confira a fila e o acesso ao Drive antes de reenviar."
                    break
                recibo["aceitas"] += 1
            if recibo["aceitas"]:
                numeros = [e["turno"] for e in self.fila.estado()["eventos"] if e["evento"] == "recebida"]
                a, b = numeros[-recibo["aceitas"]], numeros[-1]
                recibo["aviso"] = f"Turno {b} recebido." if a == b else f"Turnos {a} a {b} recebidos em ordem."
            return
        try:
            if not dados["pendentes"] or dados["pendentes"][0]["id"] != evento.get("primeiro"):
                raise ValueError("O primeiro pedido mudou. Confira a fila.")
            primeiro = evento["primeiro"]
            if acao == "retomar" and dados["situacao"] in {"recuperar", "falha"}:
                self.fila.retomar(primeiro)
                recibo["aviso"] = "Recuperação solicitada para o mesmo turno."
            elif (acao == "responder" and dados["situacao"] == "pausada"
                  and self.pausa == dados["pausa"] and evento.get("pausa_id") == self.pausa["id"]):
                try:
                    resposta = self.decidir(self.pedido, evento)
                except (ValueError,KeyError,TypeError):
                    if not self.pedido.get("municipio_uf"):raise
                    dica=" Ou confirme “mesmo ente”." if self.pedido.get("ente_confirmavel") else " Não há referência única para confirmar."
                    recibo["erro"]="A pausa continua aberta. Informe Cidade/UF."+dica
                    return
                if self.suspensao is not None and hasattr(self.suspensao,"operador"):
                    from .trilha_29 import registrar_operador
                    registrar_operador(self.fila.arquivo,"decidir",self.suspensao.operador,
                         self.suspensao.responsavel,primeiro,evento.get("escolha") if evento.get("escolha") in
                         ("aprovar","rejeitar","editar") else "complemento")
                self.fila.retomar(primeiro, self.saida.ocultar(resposta), pausa_id=self.pausa["id"])
                self.pausa = self.pedido = None
                recibo["aviso"] = "Resposta à pausa recebida. O mesmo turno será retomado."
            else:
                raise ValueError("A situação mudou. Confira o pedido pendente.")
        except (ValueError, KeyError, TypeError):
            recibo["erro"] = "Confira se a pausa ainda está ativa e se o pedido, a opção e os campos correspondem a ela."


def executar_painel(nome, modelo, arquivo, executar, ocultar, ler_pausa, decidir, detalhar,
                    historico=(), avaliar=None, suspensao=None):
    """A 26F mantém o diálogo com o navegador. Somente a fila chama o executor."""
    bloco = "30" if Path(arquivo).name.startswith("cooperacao_30F_") else "29" if Path(arquivo).name.startswith("cooperacao_29F_") else ("28" if suspensao is not None else "26")
    origem = bloco+"F · Assistente de IA" if suspensao is not None else "26F"
    if Path(arquivo).name.startswith("cooperacao_31I_"):
        bloco, origem = "31", "31I · Assistente de IA · LangGraph Platform"
    if avaliar is None:
        from google.colab.output import eval_js as avaliar
        from IPython.display import HTML, display
        display(HTML(f'<div style="font:13px system-ui;color:#56756b">{origem} · Atendimento por conversa · Queue (FIFO)</div>'))
    codigo = Path(__file__).with_suffix(".js").read_text(encoding="utf-8")
    chave = "painel26_" + uuid4().hex
    inicio = dict(nome=nome, modelo=modelo, tecnico=detalhar, auditoria="31J" if bloco=="31" else bloco+"G", governanca=suspensao is not None, historico=list(historico))
    # O código de apresentação é local. Dados variáveis entram como JSON.
    avaliar(f"window.{chave} = ({codigo})({json.dumps(inicio)}), true")
    saida = Saida(sys.stdout, ocultar)
    saida.write(f"{origem} · {nome} · {modelo} · consultas podem gerar cobrança.\n")
    final = None
    try:
        # Redirecionamento restrito à duração da célula síncrona, restaurado também em erro.
        with redirect_stdout(saida), abrir_fila(arquivo, executar, avisar=print) as fila:
            sessao = Atendimento(fila, saida, ler_pausa, decidir, suspensao)
            while True:
                quadro = sessao.quadro()
                with saida.canal_26:
                    evento = avaliar(f"window.{chave}({json.dumps(quadro)})")
                if quadro["fim"]:
                    break
                sessao.receber(evento)
            final = fila.aguardar()
    finally:
        # Uma atualização de página ou interrupção não deve repetir pedidos.
        try:
            if final is not None:
                avaliar(f"delete window.{chave}")
        except Exception:
            pass
    return final, saida.cartoes


def resumo_salvo(nome, cartoes):
    """Conserva as respostas desta abertura também na cópia salva do notebook."""
    from IPython.display import HTML, display
    if cartoes:
        display(HTML("<details><summary>Respostas desta sessão · " + escape(nome) +
                     f" · {len(cartoes)}</summary>" + "".join(cartoes) + "</details>"))
