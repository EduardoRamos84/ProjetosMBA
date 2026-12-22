"""Carregamento por demanda. Cada montagem recebe um espaço próprio de funções e grafos."""
import sys
from types import ModuleType
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from uuid import uuid4

# O Bloco 29 usa componentes Python em um espaço próprio. Suas únicas células de montagem são 29A a 29D.
CELULAS = {
    12: ("b12a", "papeis48", "b12b"),
    13: ("b13a", "b13-papeis", "b13b"),
    14: ("b14a", "b14b"),
    15: ("b15a", "b15b"),
    16: ("b16a", "b16b", "b16c"),
    17: ("b17a",),
    18: ("b18b",),
    19: ("b19a", "b19b", "b19c", "b19d", "b19-revisao"),
    **{n: tuple(f"b{n}{l}-codigo" for l in "abcd") for n in (20, 21, 22, 24, 25, 26, 28, 29, 30)}
}
SERVICOS = ("consultas", "evidencias")
EQUIPES = SERVICOS + ("decisoes", "equipes")
COOPERACAO = EQUIPES + ("cooperacao", "conversa")
COMPONENTES = {
    12: (),
    13: ("consultas",),
    14: SERVICOS,
    15: SERVICOS + ("decisoes",),
    16: SERVICOS,
    17: SERVICOS + ("pesquisa_supervisionada", "reflexao"),
    18: EQUIPES,
    19: EQUIPES,
    20: COOPERACAO,
    21: COOPERACAO,
    22: COOPERACAO + ("conferencia",),
    29: COOPERACAO + ("conferencia", "comunicacao", "streaming", "intervencao",
                      "fila_atendimento", "defesa_atendimento"),
    28: COOPERACAO + ("conferencia", "comunicacao", "streaming", "intervencao"),
    26: COOPERACAO + ("conferencia", "comunicacao", "streaming", "intervencao"),
    25: COOPERACAO + ("conferencia", "comunicacao", "streaming"),
    24: COOPERACAO + ("conferencia", "comunicacao"),
}

COMPONENTES[30] = COMPONENTES[29]
# A implantação tem montagem própria. Não executa nenhuma célula do Bloco 30.
IMPLANTADOS = (31,32,33,35,36,37,38,40)
for n in IMPLANTADOS:
    COMPONENTES[n], CELULAS[n] = COMPONENTES[30], ()
COMPONENTES[28] += ("fila_26",)

class Montagem:
    """Compartilha só a infraestrutura. As células de uso continuam no Colab."""
    def __init__(self, base, fontes, pasta):
        self.base = {k: v for k, v in base.items() if not k.startswith("__")}
        self.fontes = fontes
        self.pasta = Path(pasta)
        self.ativos = {}
        self.manual = None
        self.estudo = None
        self.concluido = None
        self.ultimo = None
        self.publicados = {}

    def criar(self, numero, montar=True):
        nome = f"v140._sessao_{numero}_{uuid4().hex}"
        modulo = ModuleType(nome)
        sys.modules[nome] = modulo
        ns = vars(modulo)
        ns.update(self.base, BLOCO_ORIGEM=numero, BLOCO_ATIVO_95=31 if numero in IMPLANTADOS else numero, extensoes_95={})
        if numero in IMPLANTADOS and "pasta_conversas" in ns:
            pasta=Path(ns["pasta_conversas"])
            if pasta.name!=f"bloco_{numero}":pasta=pasta/f"bloco_{numero}"
            pasta.mkdir(parents=True,exist_ok=True)
            ns["pasta_conversas"]=pasta
        ns["COMPONENTES_95"] = COMPONENTES[numero]
        try:
            with redirect_stdout(StringIO()):
                for item in COMPONENTES[numero]:
                    arq = self.pasta / "componentes" / f"{item}.py"
                    exec(compile(arq.read_text(encoding="utf-8"), str(arq), "exec"), ns)
                if montar:
                    if numero in IMPLANTADOS:
                        arq=self.pasta/"componentes"/"implantacao.py"
                        exec(compile(arq.read_text(encoding="utf-8"),str(arq),"exec"),ns)
                    for chave in CELULAS[numero]:
                        exec(compile(self.fontes[chave], f"<v140/{chave}>", "exec"), ns)
                    if numero in (35,36,37,38,40):
                        from .despacho_35 import instalar
                        instalar(ns)
            return modulo
        except BaseException:
            sys.modules.pop(nome, None)
            raise

    def disponibilizar(self, numero, destino, *, manual=False):
        if self.manual == self.concluido == numero and not manual:
            return
        if self.estudo is not None:
            canal = destino.get("canal_22") if self.manual in (22, 24, 25, 26, 28, 29, 30, 31) else None
            if canal is not None and getattr(canal, "pool", None) is not None:
                canal.pool.shutdown(wait=False)
            sys.modules.pop(self.estudo.__name__, None)
            self.estudo = self.concluido = None
        if manual:
            mod = self.criar(numero, montar=False)
            self.estudo = mod
            self.manual = numero
        else:
            self.manual = None
            if numero not in self.ativos:
                self.ativos[numero] = self.criar(numero)
            mod = self.ativos[numero]
        # Um nome de outra montagem nunca é condição para abrir este bloco.
        for k, v in self.publicados.items():
            if destino.get(k) is v and k not in self.base:
                destino.pop(k, None)
        self.publicados = {k: v for k, v in vars(mod).items() if not k.startswith("__")
                           and k not in ("MODO_VETORIAL_30","MODO_VETORIAL_31")  # Campo editável do Colab, nunca da montagem.
                           and (k not in self.base or v is not self.base[k])}
        destino.update(self.publicados)
        self.ultimo = numero

    def finalizar_preparo(self, numero):
        if self.manual == numero:
            self.concluido = numero

    def encerrar(self, destino):
        if self.estudo is not None:
            canal = destino.get("canal_22") if self.manual in (22, 24, 25, 26, 28, 29, 30, 31) else None
            if canal is not None:
                canal.pool.shutdown(wait=False)
            sys.modules.pop(self.estudo.__name__, None)
        for mod in self.ativos.values():
            canal = vars(mod).get("canal_22")
            if canal is not None:
                canal.pool.shutdown(wait=False)
            sys.modules.pop(mod.__name__, None)
        self.ativos.clear()
