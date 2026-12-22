"""M01.D02 · Bloco 20. Apoio local ao exercício da Aula 3, item 5.

O modelo fornece dados de teste e uma função aritmética restrita. A montagem do
pytest, os casos de controle e a validação ficam fora do modelo.
"""
import ast
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ESTADOS = ("confere", "diverge", "incompleto", "invalido")
# Valores sintéticos em centésimos de ponto percentual. Estes casos são imutáveis.
CONTROLES = (
    (1450, 50, 1500, "confere"), (720, 31, 750, "diverge"),
    (0, 0, 0, "confere"), (800, 0, 800, "confere"),
    (None, 15, 1200, "incompleto"), (1000, None, 1000, "incompleto"),
    (900, 10, None, "incompleto"), (-1, 20, 19, "invalido"),
    (500, -1, 499, "invalido"), (0, 0, -1, "invalido"),
    (None, -1, 0, "incompleto"), (0, 15, 15, "confere"),
)


def preparar_suite(casos):
    """Transforma dados em testes parametrizados. Nunca recebe comandos do tester."""
    if not isinstance(casos, list) or not 5 <= len(casos) <= 10:
        raise ValueError("O tester deve entregar de 5 a 10 casos.")
    tabela = {linha[:3]: linha[3] for linha in CONTROLES}
    entregas = {}
    for linha in casos:
        if not isinstance(linha, (tuple, list)) or len(linha) != 4:
            raise ValueError("Esperados três valores e um resultado por caso.")
        chave = tuple(linha[:3])
        if any(x is not None and (type(x) is not int or abs(x) > 1_000_000) for x in chave):
            raise ValueError("Use inteiros em centésimos ou null.")
        if linha[3] not in ESTADOS:
            raise ValueError("Resultado desconhecido no teste.")
        if chave in tabela and tabela[chave] != linha[3]:
            raise ValueError(f"Expectativas contraditórias para {chave}.")
        tabela[chave] = entregas[chave] = linha[3]
    if len(entregas) < 5 or set(entregas.values()) != set(ESTADOS):
        raise ValueError("São necessários cinco casos distintos e os quatro resultados.")
    linhas = [(*k, v) for k, v in tabela.items()]
    return (
        "import pytest\nfrom patronal import conferir_patronal\n\n"
        f"CASOS = {linhas!r}\n\n"
        '@pytest.mark.parametrize("ente,taxa,total,esperado", CASOS)\n'
        "def test_composicao(ente, taxa, total, esperado):\n"
        "    assert conferir_patronal(ente, taxa, total) == esperado\n"
    )


def validar_funcao(texto):
    """Aceita uma única função sem chamadas, acesso a objetos ou laços."""
    if not isinstance(texto, str) or len(texto) > 4000:
        raise ValueError("Função ausente ou longa demais.")
    trecho = re.fullmatch(r"```(?:python|py)?\s*(.*?)\s*```", texto.strip(), re.S | re.I)
    arvore = ast.parse(trecho[1] if trecho else texto.strip())
    if len(arvore.body) != 1 or not isinstance(arvore.body[0], ast.FunctionDef):
        raise ValueError("Envie apenas def conferir_patronal(ente, taxa, total).")
    f = arvore.body[0]
    args = f.args
    nomes = ["ente", "taxa", "total"]
    if (f.name != "conferir_patronal" or [a.arg for a in args.args] != nomes
            or args.posonlyargs or args.vararg or args.kwarg or args.kwonlyargs
            or args.defaults or f.decorator_list or getattr(f, "type_params", [])):
        raise ValueError("Assinatura inválida. Use conferir_patronal(ente, taxa, total).")
    for a in args.args:
        if a.annotation and ast.unparse(a.annotation) not in ("int", "int | None", "None | int"):
            raise ValueError("Anote as entradas com int | None ou omita a anotação.")
    if f.returns and ast.unparse(f.returns) != "str":
        raise ValueError("Use str como retorno ou omita a anotação.")
    corpo = f.body[:]
    if ast.get_docstring(f, clean=False) is not None:
        corpo = corpo[1:]
    permitidos = (
        ast.Module, ast.If, ast.Return, ast.IfExp, ast.Compare, ast.BoolOp,
        ast.And, ast.Or, ast.Not, ast.UnaryOp, ast.USub, ast.BinOp, ast.Add,
        ast.Is, ast.IsNot, ast.In, ast.NotIn, ast.Tuple, ast.List,
        ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
        ast.Name, ast.Load, ast.Constant,
    )
    elementos = list(ast.walk(ast.Module(body=corpo, type_ignores=[])))
    if not corpo or len(elementos) > 160:
        raise ValueError("Reduza a função à regra de conferência.")
    for no in elementos:
        if not isinstance(no, permitidos):
            raise ValueError(f"Operação fora do exercício: {type(no).__name__}.")
        if isinstance(no, ast.Name) and no.id not in nomes:
            raise ValueError("Use só ente, taxa e total.")
        if isinstance(no, ast.Constant) and no.value is not None:
            if not (no.value in ESTADOS or (type(no.value) is int and no.value == 0)):
                raise ValueError("Use apenas zero, None e os quatro estados previstos.")
    return ast.unparse(arvore) + "\n"


def _processo(pasta, argumentos):
    # O diretório temporário e -I são medidas adicionais. Não constituem uma VM.
    return subprocess.run(
        [sys.executable, "-I", "-B", *argumentos], cwd=pasta, timeout=20,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "LANG": "C.UTF-8"},
    )


def testar(codigo, casos):
    inicio = perf_counter()
    try:
        fonte = validar_funcao(codigo)
        suite = preparar_suite(casos)
        with TemporaryDirectory(prefix="tdg20_") as temp:
            pasta = Path(temp)
            (pasta / "patronal.py").write_text(fonte, encoding="utf-8")
            (pasta / "test_patronal.py").write_text(suite, encoding="utf-8")
            p = _processo(pasta, ["-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider",
                                   "--confcutdir=.", "test_patronal.py"])
            saida = (p.stdout + p.stderr).strip()
            return {"ok": p.returncode == 0, "codigo_saida": p.returncode,
                    "saida": saida[-4000:], "segundos": round(perf_counter()-inicio, 3)}
    except (SyntaxError, ValueError, RecursionError, OSError, subprocess.TimeoutExpired) as erro:
        return {"ok": False, "codigo_saida": None, "saida": str(erro)[:500],
                "segundos": round(perf_counter()-inicio, 3)}


