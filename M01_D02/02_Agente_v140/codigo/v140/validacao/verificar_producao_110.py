"""Ensaios locais do Bloco 30. Clientes externos substituídos antes das chamadas."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from copy import deepcopy
from time import monotonic
import os,sys,unittest,json
from langchain_core.messages import HumanMessage,ToolMessage,SystemMessage
from pydantic import BaseModel
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from v140 import producao_30 as prod,vetores_30 as pg, pesquisa_vetorial as pv
from v140.validacao.diagnostico_30 import exemplo,verificar
from v140.recorte import natureza,Pendencia

class Contrato(BaseModel):
    acao:str

class Testes(unittest.TestCase):
    def test_modelos(self):
        for tri in (prod.LUNA,prod.NEON,prod.HAIKU,prod.GROQ):
            for norm in (prod.TERRA,prod.SONNET,prod.CARBON,prod.GROQ,prod.LUNA):
                a,b,mapa=prod.configurar(prod.LUNA,tri,norm,lambda k:None)
                fake=Mock()
                fake.invoke.return_value={"acao":"consultar"}
                with prod.turno("FAISS",mapa),patch.object(prod,"vincular",return_value=fake),patch.object(
                        prod,"_gemini",return_value=Contrato(acao="consultar")):
                    for fn in (a,b):
                        self.assertEqual(fn(Contrato).invoke([HumanMessage(content="teste")]).acao,"consultar")
                    self.assertEqual([e["modelo"] for e in prod.resumo()["eventos"]],[mapa["triagem"],mapa["normativo"]])
                    self.assertNotIn("teste",json.dumps(prod.resumo()))
                self.assertFalse(prod.resumo()["eventos"])

    def test_terra(self):
        with patch.dict(os.environ,OPENAI_API_KEY="ficticia"):
            self.assertTrue(prod.vincular(prod.TERRA,Contrato))
            self.assertTrue(prod.vincular(prod.LUNA,Contrato))

    def test_recorte(self):
        base="Não há prova de que o regime permanecia vigente em 18/12/2026."
        self.assertEqual(natureza(base,lambda t:False),Pendencia.DATA)
        self.assertEqual(natureza(base+" Há divergência entre os entes.",lambda t:False),Pendencia.MATERIAL)
        self.assertEqual(natureza(base.replace("18/12","31/02"),lambda t:False),Pendencia.MATERIAL)
        self.assertEqual(natureza(base,lambda t:True),Pendencia.FALHA)

    def test_t9_t10(self):
        from v140.validacao.verificar_qualidade_95 import P,leitura,avaliar
        r,m=leitura("regime",P)
        frase="Não há prova de que o regime permanecia vigente em 18/12/2026."
        r2=r.model_copy(update={"limitacoes":[*r.limitacoes,frase]})
        for obj in (r,r2):
            self.assertTrue(avaliar("Qual regime de Piracicaba?",obj,[m])["completa"])
            self.assertFalse(avaliar("Qual regime de Piracicaba hoje?",obj,[m])["completa"])
        crp,m=leitura("crp",P)
        self.assertFalse(avaliar("Qual a situação do CRP atualmente?",crp,[m])["completa"])

    def test_entrada_e_saida(self):
        linhas=list(verificar({"active":True}))
        self.assertEqual(len(linhas),6)
        self.assertEqual([r["passo_saida"] for r in linhas[:3]],["permitir","reter","reter"])
        self.assertTrue(all(r["atendeu"] and "saída" in r["trajetoria"] for r in linhas[:3]))
        self.assertTrue(all(r["vinculo"] for r in linhas[3:5]))
        self.assertEqual(linhas[-1]["remoto"],False)

    def setUp(self):
        self.v=[1.]+[0.]*1535
        self.t=dict(texto="Regra sintética para exercício local.",ato="Lei Complementar de exemplo",
                    origem=dict(id_trecho="teste",caminho=next(iter(pg.PREFIXOS))+"teste.md",
                                url="https://example.org/lei",sha_documento="sha",indice_no_documento=1,lote=2))
        self.r=dict(metadata=pg.metadados(self.t,"A",0),content=self.t["texto"],id="teste")
        self.hit=dict(**self.r,similarity=1.,versao=pg.assinatura_recorte([dict(**self.r,embedding=self.v)]),total=1)
        self.ac=SimpleNamespace(partes={"A":{"vetores":1}},resolver_resultados=lambda _: [(1.,self.t)])

    def test_carga_repetida(self):
        with patch.object(pg,"rpc",return_value=1) as f:
            linha=dict(**self.r,embedding=self.v)
            a=pg.carregar([linha],"ficticia")
            b=pg.carregar([linha],"ficticia")
            self.assertEqual(a,b)
            self.assertEqual(f.call_args.args[1]["total_esperado"],1)
            with self.assertRaises(ValueError):pg.carregar([linha,linha],"ficticia")
            with self.assertRaises(ValueError):pg.carregar([{**linha,"embedding":[0.]}],"ficticia")

    def test_fidelidade(self):
        with patch.object(pg,"rpc",return_value=[self.hit]) as f:
            x=pg.comparar([dict(**self.r,embedding=self.v)],self.v,"DF")
            self.assertTrue(x["mesma_ordem"])
            self.assertEqual(x["diferenca_maxima"],0)
            self.assertEqual(f.call_args.args[1]["filter"]["escopo"],"DF")
            self.assertEqual(pg.recuperar(self.ac,self.v,"DF",10,{}),[(1.,self.t)])
            self.hit["content"]="Outro texto"
            with self.assertRaises(ValueError):pg.recuperar(self.ac,self.v,"DF",10,{})
            with self.assertRaises(ValueError):pg.consultar(self.v,"FEDERAL")
            with self.assertRaises(ValueError):pg.consultar(self.v,"SP")
            with self.assertRaises(ValueError):pg.consultar([0.]*1536,"DF")

    def test_credenciais(self):
        with patch.dict(os.environ,SUPABASE_URL="https://exemplo.supabase.co",SUPABASE_PUBLISHABLE_KEY="sb_publishable_exemplo"):
            with patch.object(pg.httpx,"post") as post:
                pg.rpc(pg.CONSULTA,{})
                self.assertEqual(post.call_args.kwargs["headers"],{"apikey":"sb_publishable_exemplo"})
                with self.assertRaises(ValueError):pg.rpc(pg.CONSULTA,{},"sb_secret_exemplo")
                with self.assertRaises(ValueError):pg.rpc(pg.CARGA,{})
                os.environ["SUPABASE_URL"]="https://exemplo.supabase.co.example.org"
                with self.assertRaises(ValueError):pg.rpc(pg.CONSULTA,{})

    def test_modos(self):
        from compartilhado.ferramentas.consulta_base_normativa import busca_por_assunto_cv as busca
        from compartilhado.ferramentas.consulta_base_normativa import consulta_base_normativa as motor
        from compartilhado import callbacks_do_agente as cb
        from contextlib import ExitStack
        with ExitStack() as s:
            for obj,nomes in ((busca,["AcervoNacional","vetorizar_pergunta","prefixos_da_norma"]),
                              (cb,["registrar_uso_vetorial"])):
                for nome in nomes:s.enter_context(patch.object(obj,nome,getattr(obj,nome)))
            s.enter_context(patch.object(pv,"_emitir"))
            s.enter_context(patch.object(pg,"rpc",side_effect=RuntimeError("falha simulada")))
            gera=s.enter_context(patch.object(busca,"vetorizar_pergunta",return_value=self.v))
            base=busca.AcervoNacional
            registrar=busca.vetorizar_pergunta
            fallback=s.enter_context(patch.object(pv,"classificar",return_value=[(1.,self.t)]))
            def buscar(q,*args):
                ac=object.__new__(busca.AcervoNacional)
                res=ac.buscar_em_todas_as_partes(busca.vetorizar_pergunta(None,q))
                return "exemplo",dict(fontes={"exemplo":"origem"} if res else {},cobertura=[])
            s.enter_context(patch.object(motor,"buscar_no_acervo_nacional",buscar))
            for modo in ("HIBRIDO","SUPABASE"):
                busca.AcervoNacional=base
                busca.vetorizar_pergunta=registrar
                _,d=pv._consultar("Contribuição em 2017","Distrito Federal",[],"geral",[],monotonic()+10,modo=modo)
                self.assertEqual(bool(d["fontes"]),modo=="HIBRIDO")
                self.assertIn("falha",d["backend_96"]["motivo"])
                self.assertEqual(gera.call_count,1)
                gera.reset_mock()
            self.assertEqual(fallback.call_count,1)
            _,d=pv._consultar("Lei municipal","Ibaté/SP",[],"geral",[],monotonic()+10,modo="SUPABASE")
            self.assertEqual(d["backend_96"]["usado"],"fora do recorte")
            self.assertFalse(gera.called)

