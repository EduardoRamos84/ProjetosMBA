"""TXT privados do Bloco 40. O espelho por célula e os JSON permanecem independentes."""
from pathlib import Path
import re

from .apresentacao import etiquetas
from .privacidade import mascarar


def _anexar(arquivo, texto):
    # Uma gravação por entrega ou por célula. Nunca truncar uma conversa retomada.
    if arquivo.is_symlink():
        raise ValueError("Destino TXT inválido.")
    with arquivo.open("a", encoding="utf-8", newline="\n") as saida:
        saida.write(mascarar(texto).rstrip() + "\n\n")


class RegistroConversa:
    """Uma execução de 40J ou 40K vinculada a uma única conversa."""

    def __init__(self, original, nome, bloco):
        self.original = Path(original)
        self.nome = nome.strip()
        if (not re.fullmatch(r"[\w .-]{1,160}", self.nome)
                or not self.nome.strip(". ") or mascarar(self.nome) != self.nome):
            raise ValueError("Use um nome neutro de conversa, sem dados pessoais.")
        if bloco not in ("40J", "40K"):
            raise ValueError("Bloco inválido.")
        self.bloco = bloco
        sufixo = "40J_execucao" if bloco == "40J" else "40K_auditoria"
        self.destino = self.original.with_name(f"{self.nome}_{sufixo}.txt")
        self.respostas = self.original.with_name(f"{self.nome}_respostas.txt")
        self.cabecalho = f"v140 · {self.nome} · {bloco}\nRegistro de origem · {self.original.name}\n"
        self.entregas = 0

    def registrar_resposta(self, nome, evento, dados):
        """Usar só a entrega liberada e as etiquetas já sanitizadas do cartão."""
        if self.bloco != "40J" or nome.strip() != self.nome:
            raise ValueError("Entrega de outra conversa.")
        if dados.get("sem_retomada") or "final" not in dados:
            return
        if evento["pedido"] != dados["id"] or evento["turno"] != dados["turno"]:
            raise ValueError("Entrega sem vínculo com o turno.")
        final = dados["final"]
        linhas = [f"Turno {evento['turno']} · {dados['status']}"]
        linhas.extend(f"{k} · {v}" for k, v in etiquetas(dados["cartao"]))
        linhas.extend([f"Regime · {final['regime']} | Assunto · {final['assunto']}",
                       "", final["resposta"]])
        for campo, titulo in (("fontes", "Fonte"), ("limitacoes", "Limitação")):
            linhas.extend(f"{titulo} · {valor}" for valor in final[campo])
        prefixo = "" if self.entregas else self.cabecalho + "\n"
        _anexar(self.respostas, prefixo + "\n".join(linhas))
        self.entregas += 1

    def acompanhar(self, executor):
        # O monitor original recebe exatamente a mesma entrega, inclusive se o TXT falhar.
        monitor = executor.apos_entrega_33

        def ao_entregar(nome, evento, dados):
            try:
                self.registrar_resposta(nome, evento, dados)
            except Exception as erro:
                print("Aviso · falha no TXT de respostas ·", type(erro).__name__)
            return monitor(nome, evento, dados)

        executor.apos_entrega_33 = ao_entregar

    def concluir(self):
        """Anexar a saída textual integral depois do fechamento do arquivo original."""
        texto = self.original.read_text(encoding="utf-8")
        _anexar(self.destino, self.cabecalho + "\n" + texto)
        print("TXT da conversa ·", self.destino)
        if self.entregas:
            print("TXT de respostas ·", self.respostas, "· respostas nesta execução ·", self.entregas)
