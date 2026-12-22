"""Regressões da 32.4. Sem modelo ou tráfego de rede."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from contextlib import ExitStack,redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch,Mock
from v140.validacao import exportar_32 as x
from v140.validacao.laboratorio_32 import simular
from v140 import observacao_32 as obs

class Pacotes(unittest.TestCase):
    def setUp(self):
        self.stack=ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(redirect_stdout(io.StringIO()))
        self.base=Path(self.stack.enter_context(tempfile.TemporaryDirectory()))/"v140"
        self.logs=self.base/"logs"
        self.stack.enter_context(patch.object(obs,"__file__",str(self.base/"observacao_32.py")))
        self.cli=Mock()
        self.cliente=self.stack.enter_context(patch.object(obs,"cliente",return_value=self.cli))
        simular(True,dict(local=True,cliente=None,projeto=None),self.logs)
        self.d=obs.ler(self.logs)[0]
        self.d.update(projeto=obs.PROJETO,remoto="confirmado",pergunta="secreto",url="https://x.invalid/secreto")
        self.f=next(self.logs.glob("trace*.json"))
        self.f.write_text(json.dumps(self.d))
        self.fila=[SimpleNamespace(parent_run_id=r.get("parent_run_id"),total_tokens=None,error=r.get("error"),
                      **{k:r[k] for k in ("name","run_type","start_time","end_time","id","trace_id","extra")})
                   for r in obs.lote(self.d)]
        self.sdk=self.stack.enter_context(patch.object(obs,"ler_sdk",return_value=self.fila))
        self.stack.enter_context(patch.object(obs,"sleep"))
    def test_leitura_e_preservacao(self):
        antes=self.f.read_bytes()
        self.fila[0].extra["metadata"]["conteudo"]="secreto"
        e=x.exportar()[0]
        self.assertEqual(e["releitura_sdk"],"confirmada")
        self.assertEqual(len(e["langsmith"]["runs"]),self.d["quantidade"])
        self.assertNotIn("secreto",json.dumps(e))
        self.assertIn("TimeoutError",str(e["diagnostico"]))
        self.assertEqual(x.exportar()[0],e)
        self.assertEqual(len(list((self.logs/"exportacoes_32").rglob("*.json"))),1)
        self.assertEqual(self.f.read_bytes(),antes)
        self.cli.batch_ingest_runs.assert_not_called()
    def test_recibo_nao_e_releitura(self):
        self.sdk.side_effect=TimeoutError("secreto")
        e=x.exportar(gravar=False)[0]
        self.assertEqual(e["recibo_original"],"confirmado")
        self.assertEqual(e["releitura_sdk"],"falha de leitura")
        self.assertNotIn("secreto",json.dumps(e))
        self.assertFalse((self.logs/"exportacoes_32").exists())
    def test_arvore_incompleta_ou_divergente(self):
        self.sdk.return_value=self.fila[:-1]
        self.assertIn("incompleta",x.exportar(gravar=False)[0]["releitura_sdk"])
        self.sdk.return_value=self.fila
        self.fila[-1].parent_run_id=self.fila[-1].id
        self.assertIn("divergente",x.exportar(gravar=False)[0]["releitura_sdk"])
    def test_opcoes(self):
        e=x.exportar(logs=False,langsmith=False,medidas=False,trajetoria=False,gravar=False)[0]
        self.cliente.assert_not_called()
        for k in ("langsmith","metricas","trajetoria","local"):
            self.assertNotIn(k,e)
        self.assertIn("diagnostico",e)
        self.assertEqual(x.exportar(conversa="outra"),[])
        with self.assertRaises(ValueError):x.exportar(versao="../")
    def test_sem_chave(self):
        self.cliente.side_effect=RuntimeError("secreto")
        e=x.exportar()[0]
        self.assertEqual(e["releitura_sdk"],"cliente indisponível")
        self.assertIn("local",e)
    def test_falha_sem_excecao(self):
        self.assertEqual(len(x.diagnosticar([],[
            dict(etapa="vetorial",artigo=False,selecionados=0),dict(etapa="entrega",fontes=0)])),2)

    def principal(self,versao="v140",conversa="",trace="",ler=True,gravar=True,detalhar=True,inicial=""):
        from v140 import pacote_31
        nb=json.loads(next(Path(__file__).parents[1].glob("*ipynb")).read_text())
        codigo="".join(next(c["source"] for c in nb["cells"] if c["id"]=="b32k-codigo"))
        opts=dict(VERSAO_TRACE_32=versao,CONVERSA_TRACE_32=conversa,TRACE_ID_32=trace,
                  LER_LANGSMITH_32=ler,EXPORTAR_EVIDENCIAS_32=gravar,DETALHAR_32=detalhar)
        import re
        for k,v in opts.items():
            codigo,n=re.subn("(?m)^"+k+" = .*?$",k+" = "+repr(v),codigo)
            self.assertEqual(n,1)
        ns={"NOME_CONVERSA_32":inicial}
        tela=io.StringIO()
        with patch.object(pacote_31,"BASE",self.base),redirect_stdout(tela):
            exec(compile(codigo,"b32k-codigo","exec"),ns)
        return ns["pacotes_32k"],tela.getvalue()

    def test_32k_reutiliza_leitura_e_exibe(self):
        with patch.object(x,"exportar",wraps=x.exportar) as exportar:
            pacotes,tela=self.principal()
            exportar.assert_called_once()
        self.sdk.assert_called_once()
        self.assertEqual(pacotes[0]["releitura_sdk"],"confirmada")
        self.assertIn("Leitura do LangSmith",tela)
        self.assertIn("Falha na ferramenta",tela)
        self.assertIn("TRACE",tela)
        self.assertEqual(x.exportar(),pacotes)
        self.assertEqual(len(list((self.logs/"exportacoes_32").rglob("*.json"))),1)
        self.cli.batch_ingest_runs.assert_not_called()

    def test_32k_local_e_previa(self):
        pacotes,tela=self.principal(ler=False,gravar=False,detalhar=False)
        self.assertEqual(pacotes[0]["releitura_sdk"],"desmarcada")
        self.assertIn("prévia sem gravação",tela)
        self.assertFalse((self.logs/"exportacoes_32").exists())
        self.cliente.assert_not_called()

    def test_32k_selecao(self):
        self.assertEqual(self.principal(inicial="outra")[0],[])
        self.assertEqual(self.principal(conversa="outra")[0],[])
        self.cliente.assert_not_called()
        pacotes,tela=self.principal(conversa="outra",trace=self.d["trace_id"])
        self.assertEqual(len(pacotes),1)
        self.sdk.assert_called_once()

    def test_32k_origem_historica(self):
        for versao in ("v104","v105"):
            pasta=self.base.parent/versao/"logs"
            pasta.mkdir(parents=True)
            original=pasta/self.f.name
            registro=dict(self.d,projeto="M01-D02-"+versao)
            original.write_text(json.dumps(registro))
            antes=original.read_bytes()
            pacotes,tela=self.principal(versao=versao,inicial="nome_atual")
            self.assertEqual(pacotes[0]["projeto"],registro["projeto"])
            self.assertEqual(original.read_bytes(),antes)
            self.assertEqual(len(list(pasta.rglob("*.json"))),1)
            self.assertEqual(len(list((self.logs/"exportacoes_32"/versao).rglob("*.json"))),1)
        with self.assertRaises(ValueError):
            self.principal(versao="..")

    def test_32k_sem_envio_nao_chama_sdk(self):
        self.f.write_text(json.dumps(dict(self.d,remoto="desligado",projeto=None)))
        pacotes,tela=self.principal()
        self.assertEqual(pacotes[0]["releitura_sdk"],"sem envio registrado")
        self.assertIn("local",pacotes[0])
        self.cliente.assert_not_called()

    def test_32k_continua_sem_conexao(self):
        self.cliente.side_effect=RuntimeError("secreto")
        pacotes,tela=self.principal()
        self.assertEqual(pacotes[0]["releitura_sdk"],"cliente indisponível")
        self.assertIn("local",pacotes[0])
        self.assertNotIn("secreto",tela)
        self.assertEqual(len(list((self.logs/"exportacoes_32").rglob("*.json"))),1)

    def test_32k_falha_no_drive(self):
        with patch.object(x,"salvar",side_effect=OSError("sigiloso")):
            pacotes,tela=self.principal()
        self.assertIn("falha na gravação",tela)
        self.assertNotIn("sigiloso",tela)
        self.assertEqual(pacotes[0]["releitura_sdk"],"confirmada")
