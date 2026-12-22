"""Entrada local para a gravação. Usa as células da mesma versão do notebook principal."""
import argparse, json, re
from pathlib import Path

def preparar(nome,langsmith=False):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,60}",nome):raise ValueError("Escolha um nome curto sem espaços.")
    raiz=Path(__file__).resolve().parent
    caderno=json.loads((raiz/"M01_D02_Agente_Previdenciario_v0_140.ipynb").read_text(encoding="utf-8"))
    fontes={c["id"]:"".join(c["source"]) for c in caderno["cells"] if c["cell_type"]=="code"}
    entrada=fontes["b40j-codigo"]
    for antigo,novo in [('ENTRADA_40 = "Painel"','ENTRADA_40 = "Teclado"'),
        ('AUTORIZAR_CONSULTAS_40 = False','AUTORIZAR_CONSULTAS_40 = True'),
        ('NOME_CONVERSA_40 = "perguntas_v140_40_1"',f'NOME_CONVERSA_40 = "{nome}"'),
        ('ENVIAR_LANGSMITH_40 = False',f'ENVIAR_LANGSMITH_40 = {langsmith}')]:
        if entrada.count(antigo)!=1:raise RuntimeError("Confira a configuração da 40J.")
        entrada=entrada.replace(antigo,novo)
    return [compile(t,ident,"exec") for t,ident in [(fontes["inicio19"],"inicio19"),(entrada,"b40j-codigo"),(fontes["b40k-delegacoes-codigo"],"b40k-delegacoes-codigo")]]

def main():
    p=argparse.ArgumentParser(description="40J · consultas podem gerar cobranças nos provedores.")
    p.add_argument("--autorizar-api",action="store_true")
    p.add_argument("--langsmith",action="store_true",help="Enviar telemetria sem o texto das perguntas e respostas")
    p.add_argument("--conversa",default="video_v140_40_1")
    a=p.parse_args()
    inicio,entrada,leitor=preparar(a.conversa,a.langsmith)
    if not a.autorizar_api:
        print("Células localizadas e compiladas. Sem atendimento. Use --autorizar-api para consultas com possível custo.")
        return
    if Path.cwd().resolve()!=Path(__file__).resolve().parent.parent:raise SystemExit("Inicie na pasta M01_D02.")
    ns={"__name__":"__main__"}
    try:
        exec(inicio,ns)
        exec(entrada,ns)
        if ns.get("servidor_40"):
            from .agenttool_40 import relatar
            from .observacao_32 import ler
            from .pacote_31 import BASE
            relatar(ler(BASE/"logs",conversa=a.conversa,bloco=40,limite=100))
    finally:
        if ns.get("servidor_40"):ns["servidor_40"].fechar()
        if ns.get("montagem_95"):ns["montagem_95"].encerrar(ns)
if __name__=="__main__":main()
