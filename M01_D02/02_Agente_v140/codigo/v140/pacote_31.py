"""Prepara o projeto do Agent Server a partir das definições da v140."""
from pathlib import Path
import json
import shutil

BASE=Path(__file__).resolve().parent
CELULAS=("b39e649e","9dfa4fc9","sqlite-funcao","b7-origem","leitores18","b7a-contratos",
         "b7-instrucao","b7c-norma","rotas18","memoria19","regime20","b7c-model-node",
         "leitura26","contexto26","itens26","revisar26","b7-grafo","b7-atender",
         )

GRAFO="agente_previdenciario"
ASSISTANTS_REGISTRY={
    "Técnico":{"assistant_name":"Previdência · Técnico","prompt_version":"v01",
           "response_style":"Detalhe a conclusão por item solicitado. Diferencie a fonte e o período de cada dado."},
    "Orientativo":{"assistant_name":"Previdência · Orientativo","prompt_version":"v01",
           "response_style":"Use linguagem simples e direta. Explique siglas e apresente primeiro o que o usuário precisa saber."},
}

def gerar_manifesto(pasta):
    langgraph_config = {
        "dependencies": ["."],
        "graphs": {GRAFO: "./servir_31.py:grafo"},
        "auth": {"path": "./acesso_31.py:auth"},
        "env": ".env",
    }
    if langgraph_config!=json.loads((BASE/"langgraph.json").read_text(encoding="utf-8")):
        raise ValueError("O manifesto da versão difere do carregado pelo serviço.")
    arq=Path(pasta)/"langgraph.json"
    arq.write_text(json.dumps(langgraph_config,indent=2)+"\n",encoding="utf-8")
    return arq

def preparar(destino):
    raiz=Path(destino).resolve()
    if raiz.is_relative_to(BASE.parent) or (raiz.exists() and any(raiz.iterdir())):
        raise ValueError("Escolha uma pasta vazia fora do projeto.")
    raiz.mkdir(parents=True,exist_ok=True)
    def copiar(arq,relativo):
        alvo=raiz/relativo
        alvo.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(arq,alvo)
    gerar_manifesto(raiz)
    for nome in ("requirements.txt","acesso_31.py","servir_31.py"):
        copiar(BASE/nome,nome)
    # Colab usa o Drive montado. Cada tarefa copia um caminho distinto para a pasta nova.
    # Todas terminam antes da leitura das definições. Propagar falhas impede servir pacote parcial.
    from concurrent.futures import ThreadPoolExecutor
    modulos=[arq for arq in [*BASE.glob("*.py"),*(BASE/"componentes").glob("*.py"),BASE/"supabase_30.sql"]
             if arq.name not in ("acesso_31.py","servir_31.py","canal_31.py")]
    with ThreadPoolExecutor(max_workers=4) as fila:
        tarefas=[fila.submit(copiar,arq,arq.relative_to(BASE.parent)) for arq in modulos]
        for tarefa in tarefas:tarefa.result()
    if __package__:from .catalogo_117 import localizar
    else:from catalogo_117 import localizar
    copiar(localizar(BASE),"v140/dados/catalogo_federal.json.gz")
    for modulo in ("compartilhado","prompts/v01"):
        for arq in (BASE.parent/modulo).rglob("*.py"):
            copiar(arq,arq.relative_to(BASE.parent))
    copiar(BASE.parent/"dados/acervo_faiss_nacional.json","dados/acervo_faiss_nacional.json")
    # O acervo é opcional. Exclusivamente o catálogo do projeto e PDFs sob a mesma raiz.
    acervo=BASE.parent/"dados/acervo_textual"
    catalogo=acervo/"Catalogo.xlsx"
    if (catalogo.is_file() and not acervo.is_symlink() and not catalogo.is_symlink()
            and acervo.resolve().is_relative_to(BASE.parent.resolve())):
        for arquivo in acervo.rglob("*"):
            if (arquivo.is_file() and not arquivo.is_symlink() and arquivo.resolve().is_relative_to(acervo.resolve())
                    and (arquivo==catalogo or arquivo.suffix.lower()==".pdf")):
                copiar(arquivo,arquivo.relative_to(BASE.parent))
    for pasta in ("compartilhado","v140"):
        (raiz/pasta/"__init__.py").touch(exist_ok=True)
    (raiz/".env").touch(mode=0o600,exist_ok=False)
    caderno=json.loads((BASE/"M01_D02_Agente_Previdenciario_v0_140.ipynb").read_text(encoding="utf-8"))
    fontes={c.get("id",c["metadata"].get("id")):"".join(c["source"]) for c in caderno["cells"] if c["cell_type"]=="code"}
    selecionadas={k:fontes[k] for k in CELULAS}
    for k,txt in selecionadas.items():
        compile(txt,k,"exec")
    (raiz/"v140/definicoes_31.json").write_text(json.dumps(selecionadas,ensure_ascii=False),encoding="utf-8")
    return raiz

if __name__=="__main__":
    import sys
    if len(sys.argv)!=2:
        raise SystemExit("Informe o diretório de destino.")
    print(preparar(sys.argv[1]))
