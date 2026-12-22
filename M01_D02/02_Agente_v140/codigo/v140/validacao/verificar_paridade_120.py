"""P110 · isolamento e testes negativos sem chamar provedores."""
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import json,shutil
from . import verificar_blocos_113 as base
from .equivalencia_115 import verificar
from .verificar_servico_112 import MODELO_FIXO
from .verificar_servico_110 import OUTRA
from .. import pacote_31,observacao_32 as obs
class Paridade(TestCase):
    def test_contrato_em_falta(self):
        with TemporaryDirectory() as tmp:
            raiz=Path(tmp)
            (raiz/"validacao").mkdir()
            for pasta in (".","validacao"):
                shutil.copy(next((pacote_31.BASE/pasta).glob("*.ipynb")),raiz/pasta)
            shutil.copy(pacote_31.BASE/"validacao/estrutura_120.json",raiz/"validacao")
            for pasta,k in ((".","b36k-consenso-codigo"),(".","b36h-1-codigo"),("validacao","lab36-consenso-codigo"),
                            ("validacao","lab36-debate-codigo"),("validacao","lab36-trilha-codigo"),
                            ("validacao","lab36-7-codigo"),("validacao","lab36-6b-codigo")):
                with self.subTest(celula=k):
                    f=next((raiz/pasta).glob("*.ipynb"))
                    texto=f.read_text()
                    n=json.loads(texto)
                    n["cells"]=[c for c in n["cells"] if c["id"]!=k]
                    f.write_text(json.dumps(n))
                    with self.assertRaises((KeyError,ValueError)):verificar(raiz)
                    f.write_text(texto)
    def test_troca_ou_perda_de_controle(self):
        with TemporaryDirectory() as tmp:
            raiz=Path(tmp)
            (raiz/"validacao").mkdir()
            for pasta in (".","validacao"):
                shutil.copy(next((pacote_31.BASE/pasta).glob("*.ipynb")),raiz/pasta)
            shutil.copy(pacote_31.BASE/"validacao/estrutura_120.json",raiz/"validacao")
            f=next((raiz/"validacao").glob("*.ipynb"))
            n=json.loads(f.read_text())
            a,b=[next(i for i,c in enumerate(n["cells"]) if c["id"]==k) for k in ("lab36-4-codigo","lab36-5-codigo")]
            n["cells"][a],n["cells"][b]=n["cells"][b],n["cells"][a]
            f.write_text(json.dumps(n))
            with self.assertRaises(ValueError):verificar(raiz)
            n["cells"][a],n["cells"][b]=n["cells"][b],n["cells"][a]
            n["cells"][a]["source"]=["".join(n["cells"][a]["source"]).replace("LIMITE_CONVERSA_AUX_36 =","SEM_LIMITE =")]
            f.write_text(json.dumps(n))
            with self.assertRaises(ValueError):verificar(raiz)
    def preparar(self):
        ctx=base.Blocos()
        self.addCleanup(ctx.doCleanups)
        s,pasta=ctx.preparar()
        ns={"__name__":"__main__"}
        cel=base.auxiliar()
        exec(cel["aux-inicio"],ns)
        self.addCleanup(ns["montagem_95"].encerrar,ns)
        ns["montagem_95"].base["pasta_conversas"]=s.b.raiz/"conversas"/"v140"
        self.assertFalse(ns["montagem_95"].ativos)
        return s,pasta,ns,cel
    def test_fundamentos(self):
        s,pasta,ns,cel=self.preparar()
        exec(cel["fundamentos-120-codigo"],ns)
        self.assertEqual(ns["aula_local"],7)
    def test_laboratorio_local(self):
        s,pasta,ns,cel=self.preparar()
        for k in ("consenso","debate","6","6a","6b","6c","trilha","7"):
            exec(cel["lab36-"+k+"-codigo"],ns)
        self.assertEqual(ns["ensaio_debate_36"]["decisao"],"confirmado")
        self.assertEqual(len(ns["itens_memoria_36"]),16)
        self.assertFalse(ns["montagem_95"].ativos)
    def test_32_isolado(self):
        s,pasta,ns,cel=self.preparar()
        for k in ["lab32a","lab32b","lab32c","lab32d","lab32-painel"]:
            t=cel[k+"-codigo"]
            self.assertNotIn("ENVIAR_ENSAIO_32 = True",t)
            exec(compile(t,k,"exec"),ns)
        self.assertFalse(ns["montagem_95"].ativos)
    def _rodar_servico(self,n):
        s,pasta,ns,cel=self.preparar()
        s.stack.enter_context(patch.object(base.suporte,"SOMENTE_TESTE",base.suporte.SOMENTE_TESTE+MODELO_FIXO))
        for passo in ("4","5","6","6a","6b","6c","7"):
            k=f"lab{n}-{passo}-codigo"
            t=cel[k]
            for chave in (f"AUTORIZAR_SERVICO_{n}",f"AUTORIZAR_LOTE_{n}",f"ENCERRAR_LAB{n}"):
                t=t.replace(chave+" = False",chave+" = True")
            exec(compile(t,k,"exec"),ns)
            if passo=="4":
                servidor=ns[f"servidor_lab{n}"]
                self.addCleanup(lambda:servidor.fechar() if servidor.ativo() else None)
                self.assertEqual(servidor.bloco,n)
            if passo=="6" and n==36:
                exec(cel["lab36-trilha-codigo"],ns)
                self.assertTrue(ns["registros_36"],s.b.saida.getvalue()[-450:])
        self.assertFalse(servidor.ativo())
        self.assertEqual(list(ns["montagem_95"].ativos),[n])
        reg=obs.ler(pasta/"logs",conversa=ns[f"nome_lab{n}"],bloco=n)
        self.assertEqual(len(reg),1)
        self.assertEqual(reg[0]["remoto"],"desligado")
        self.assertEqual(len(ns[f"pacotes_AUX_{n}"]),1)
        self.assertNotIn("Painel indisponível",s.b.saida.getvalue())
    def test_auxiliar_35(self):self._rodar_servico(35)
    def test_auxiliar_36(self):self._rodar_servico(36)
    def test_36_3c_opcional(self):
        from .verificar_debate_120 import ModeloControle
        s,pasta,ns,cel=self.preparar()
        t=cel["lab36-releitura-codigo"]
        with patch('v140.debate_36.criar_consultor',return_value=ModeloControle()) as provedor:
            exec(t,ns)
            self.assertIsNone(ns["reavaliacao_36"])
            provedor.assert_not_called()
            exec(t.replace("AUTORIZAR_DEBATE_AUX_36 = False","AUTORIZAR_DEBATE_AUX_36 = True"),ns)
            provedor.assert_called_once()
            self.assertEqual(ns["reavaliacao_36"]["decisao"],"confirmado")
        self.assertFalse(ns["montagem_95"].ativos)

    def test_auxiliar_28_e_29(self):
        import re
        for seq in ("abcd","aefgh"):
            with self.subTest(inicio=seq):
                s,pasta,ns,cel=self.preparar()
                for chave in seq:
                    t=cel[chave+"-code"]
                    t=re.sub(r"(?m)^(SALVAR_\w+ = )True",r"\1False",t)
                    exec(compile(t,chave,"exec"),ns)
                    if chave=='a':ns["pasta"]=pasta
                self.assertFalse(ns["montagem_95"].ativos)

    def test_montagem_didatica_8_a_11(self):
        from langchain_core.embeddings import DeterministicFakeEmbedding
        from .verificar_abertura_110 import Abertura
        for n,g in [(8,"grafo_8"),(9,"grafo_9"),(10,"reflexion_graph"),(11,"plan_execute_graph_11")]:
            with self.subTest(bloco=n):
                ctx=Abertura()
                self.addCleanup(ctx.doCleanups)
                ctx.setUp()
                ctx.ns.update(mostrar_grafo=lambda g:None,mostrar_grafo_com_ferramentas=lambda g:None)
                with patch("langchain_openai.OpenAIEmbeddings",return_value=DeterministicFakeEmbedding(size=12)):
                    for letra in ("ab" if n==8 else "abc"):ctx.rodar(f"b{n}{letra}")
                self.assertIn("__start__",ctx.ns[g].get_graph().nodes)

    def test_entrada_direta(self):
        from .verificar_abertura_110 import Abertura
        alvos=[(7,"b7e-input"),*((i,f"b{i}d") for i in range(12,19)),(19,"b19f"),(20,"b20g-codigo"),
               (21,"b21f-codigo"),(22,"b22f-codigo"),(24,"b24h-codigo"),(25,"b25g-codigo"),
               (26,"b26f-codigo"),(28,"b28f-codigo"),(29,"b29f-codigo"),(30,"b30f-codigo")]
        for n,k in alvos:
            with self.subTest(bloco=n):
                a=Abertura()
                try:
                    a.setUp()
                    a.c[k]=a.c[k].replace('= "Painel"','= "Teclado"')
                    with patch("builtins.input",side_effect=["sair"]):a.rodar(k)
                    self.assertEqual(list(a.m.ativos),[n] if n!=7 else [])
                finally:
                    a.doCleanups()
