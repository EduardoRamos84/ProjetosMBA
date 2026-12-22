"""Demonstração com dados artificiais. Não importa credenciais do Colab."""
import os
for chave in list(os.environ):
    if chave.upper().endswith(("_API_KEY","_TOKEN","_SECRET","_PASSWORD")) or chave.upper().startswith(("GOOGLE_", "LANGSMITH_", "LANGCHAIN_", "SUPABASE_", "OPENAI_", "ANTHROPIC_", "GROQ_")):
        os.environ.pop(chave, None)
os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false", PYTHONDONTWRITEBYTECODE="1")
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
import unittest
from v140.validacao.laboratorio_133 import laboratorio
from v140.validacao.dataset_33 import CASOS, validar
from v140.validacao.conferir_evidencias_139 import conferir

if __name__ == "__main__":
    print("1/4  •  Bloco 41  |  LangGraph e LangChain com quatro entradas artificiais",flush=True)
    laboratorio()
    print("2/4  •  Esquema do dataset do Bloco 33  | ",len(validar(CASOS)),"casos",flush=True)
    print("3/4  •  Incidentes  |  Releitura local de evidências históricas",flush=True)
    # Os incidentes acompanham a cópia do professor dentro do E3.
    from tempfile import TemporaryDirectory
    from zipfile import ZipFile
    with TemporaryDirectory() as tmp, ZipFile("evidencias/E3_Avaliacao_e_Monitoramento_v140.zip") as e3:
        arquivos=[]
        for nome in ("LS07_v104.json", "LS08_v105.json", "Consenso_v122.txt"):
            arq=Path(tmp)/nome
            arq.write_bytes(e3.read("Evidencias/Incidentes/"+nome))
            arquivos.append(arq)
        conferir(*arquivos)
    print("4/4  •  Serviço de desenvolvimento local com modelos simulados e testes de conciliação",flush=True)
    nomes = ["v140.validacao.verificar_servico_132.Servico40.test_"+x for x in ("dispensa","pass","fail")]
    nomes += ["v140.validacao.verificar_133.Revisao.test_celulas_isoladas","v140.validacao.verificar_140"]
    resultado = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(nomes))
    if not resultado.wasSuccessful():
        raise SystemExit(1)
    print("Demonstração concluída. Consultas e vereditos simulados não validam fatos previdenciários.")
