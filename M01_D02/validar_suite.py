"""Regressão local dos módulos de validação da entrega v140."""
import os
for chave in list(os.environ):
    if chave.upper().endswith(("_API_KEY","_TOKEN","_SECRET","_PASSWORD")) or chave.upper().startswith(("GOOGLE_", "LANGSMITH_", "LANGCHAIN_", "SUPABASE_", "OPENAI_", "ANTHROPIC_", "GROQ_")):
        os.environ.pop(chave, None)
os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false", PYTHONDONTWRITEBYTECODE="1")
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
import unittest,pathlib,sys,os
os.environ["LANGSMITH_TRACING"]="false"
os.environ["LANGCHAIN_TRACING_V2"]="false"
def flatten(s):
 for t in s:
  if isinstance(t,unittest.TestSuite):yield from flatten(t)
  else:yield t
ps=sorted("v140.validacao."+p.stem for p in pathlib.Path("v140/validacao").glob("verificar*.py") if not sys.argv[1:] or any(s in p.stem for s in sys.argv[1:]))
s=unittest.defaultTestLoader.loadTestsFromNames(ps)
ts={t.id():t for t in flatten(s)}
print(len(ts),flush=True)
res=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(ts.values()))
sys.exit(not res.wasSuccessful())
