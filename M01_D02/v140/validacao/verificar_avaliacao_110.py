"""Controles locais da avaliação. Dados fabricados, sem chamadas a serviços externos."""
import unittest, json, tempfile, io
from pathlib import Path
from uuid import uuid4
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch,create_autospec
from contextlib import redirect_stdout
from langsmith import Client
from langsmith.schemas import ExampleCreate
from v140 import avaliacao_33 as av,observacao_32 as obs
from . import experimento_33 as exp,dataset_33 as ds,verificar_servico_110 as serv

def cliente():
    cli=create_autospec(Client,instance=True)
    cli.has_dataset.return_value=False
    cli.create_dataset.return_value=cli.read_dataset.return_value=NS(id=uuid4(),data_type="kv")
    exemplos=[]
    cli.list_examples.side_effect=lambda **kw:iter(exemplos)
    def inserir(dataset_id,examples):
        exemplos.extend(ExampleCreate(**x) for x in examples)
    cli.create_examples.side_effect=inserir
    from langsmith.utils import LangSmithNotFoundError
    projetos={}
    def criar(**kw):
        pr=projetos[kw["project_name"]]=NS(id=uuid4(),**kw)
        return pr
    def obter(mapa,k):
        if k not in mapa:raise LangSmithNotFoundError("ausente")
        return mapa[k]
    cli.create_project.side_effect=criar
    cli.read_project.side_effect=lambda project_name:obter(projetos,project_name)
    notas={}
    def emitir(**kw):
        uid=kw["feedback_id"]
        assert uid not in notas
        notas[uid]=NS(id=uid,**kw)
        return notas[uid]
    cli.create_feedback.side_effect=emitir
    cli.list_feedback.side_effect=lambda run_ids:[f for f in notas.values() if f.run_id in run_ids]
    runs={}
    def run(**kw):runs[kw["id"]]=NS(session_id=projetos[kw["project_name"]].id,**kw)
    cli.create_run.side_effect=run
    cli.read_run.side_effect=lambda uid,**kw:obter(runs,uid)
    return cli

class Avaliar(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)/"v140"
        self.ds=ds.validar(ds.CASOS)
    def test_dataset(self):
        self.assertEqual(len(self.ds),12)
        self.assertEqual(len(ds.selecionar(self.ds,"Demonstração")),4)
        self.assertEqual(ds.kv(self.ds[4])[0]["conversation"],[self.ds[3]["question"]])
        with self.assertRaises(ValueError):ds.validar(self.ds+self.ds)
        self.assertFalse(set(ds.kv(self.ds[4])[0]) & {"expected_trajectory","reference_answer"})
    def test_sincronizacao(self):
        cli=cliente()
        self.assertEqual(ds.sincronizar(cli,self.ds)["novos"],12)
        cli.has_dataset.return_value=True
        self.assertEqual(ds.sincronizar(cli,self.ds)["novos"],0)
        self.ds[0]["question"]="outra"
        with self.assertRaises(ValueError):ds.sincronizar(cli,self.ds)
        cli.create_examples.assert_called_once()
    def test_33_3_com_cliente_real_e_transporte_simulado(self):
        """Passar pelo serializador do SDK, inclusive o acesso a data_type.value."""
        from requests import Response
        from unittest.mock import PropertyMock
        datasets, exemplos = [], []
        def requisicao(metodo,rota,**kw):
            if (metodo,rota)==("GET","/datasets"):
                dados=datasets
            elif (metodo,rota)==("POST","/datasets"):
                self.assertEqual(datasets,[])
                corpo=json.loads(kw["data"])
                self.assertEqual(corpo["data_type"],"kv")
                self.assertEqual(corpo["name"],ds.NOME)
                dados=dict(corpo,id=str(uuid4()),created_at="2026-12-19T00:00:00Z")
                datasets.append(dados)
            elif (metodo,rota)==("GET","/examples"):
                dados=exemplos
            elif (metodo,rota)==("POST","/examples/bulk"):
                dados=json.loads(kw["data"])
                exemplos.extend(dados)
            else:
                self.fail(f"Requisição imprevista {metodo} {rota}")
            resposta=Response()
            resposta.status_code=200
            resposta._content=json.dumps(dados).encode()
            return resposta
        with patch.object(Client,"request_with_retries",side_effect=requisicao), \
             patch.object(Client,"_get_optional_tenant_id",return_value=None), \
             patch.object(Client,"info",new_callable=PropertyMock,return_value=NS(instance_flags={})), \
             patch("socket.socket.connect",side_effect=AssertionError("Teste sem rede")):
            cli=Client(api_url="http://localhost:1",api_key="teste",auto_batch_tracing=False,omit_traced_runtime_info=True)
            try:
                primeiro=ds.sincronizar(cli,self.ds)
                segundo=ds.sincronizar(cli,self.ds)
            finally:
                cli.close()
        self.assertEqual((primeiro["novos"],segundo["novos"]),(12,0))
        self.assertEqual(primeiro["exemplos"],segundo["exemplos"])
        self.assertEqual((len(datasets),len(exemplos)),(1,12))
    def test_criterios(self):
        t=exp.trajetoria
        self.assertEqual(list(t(["b","a"],["a","b"]).values()),[True,False,False])
        self.assertEqual(list(t(["a","c","b"],["a","b"]).values()),[True,True,False])
        self.assertFalse(t(["a"],["a","a"])["any_order"])
        self.assertFalse(t(["a"],[])["any_order"])
        self.assertTrue(t([],[])["exact_match"])
        self.assertIsNone(t(None,[])["exact_match"])
        self.assertTrue(exp.avaliar(self.ds[1],{"tools":[ds.I,ds.C]})["alternativa_aceita"])
    def test_juiz(self):
        with self.assertRaises(ValueError):av.PairwisePreferenceGrade(preference="tie",human_review=False,rationale=" ")
        with self.assertRaises(ValueError):av.ResponseAccuracyGrade(score=1,approved=True,rationale="Exemplo.",
              human_review=False,missing_elements=["lei"],unsupported_claims=[])
        j=Mock()
        j.invoke.return_value=dict(preference="B",rationale="Melhor fonte.",human_review=False)
        self.assertEqual(exp.comparar(j,self.ds[1],"texto um","texto dois",True)["vencedor"],"A")
    def test_lote(self):
        def alvo(c,v):
            if c["id"]=="DS-05" and v=="B":raise RuntimeError()
            return dict(final={"resposta":"Exemplo"},sinais={"tools":[ds.V]},duracao_s=1)
        j=Mock()
        j.invoke.return_value=dict(approved=True,score=1,rationale="Exemplo correto.",missing_elements=[],unsupported_claims=[],human_review=False)
        par=Mock()
        par.invoke.return_value=dict(preference="tie",rationale="Exemplo de empate.",human_review=False)
        lote=exp.experimentar(self.base,self.ds[3:6],alvo,j,par)
        self.assertEqual(exp.placar(lote)["B"]["resposta"],"1/1 · 100%")
        self.assertEqual(exp.placar(lote)["pairwise"],{"tie":1,"sem decisão":2})
        self.assertEqual(j.invoke.call_count,2)
        recibo=exp.publicar(self.base,cliente(),lote)
        self.assertEqual(len(recibo["runs"]),6)
        self.assertTrue(all(r["estado"]=="run confirmado" for r in recibo["runs"]))
        self.assertTrue((exp.exportar(self.base,lote)/"manifesto.json").exists())
        self.assertEqual(j.invoke.call_count,2)
    def test_online(self):
        j=Mock()
        j.invoke.return_value=dict(grounded=True,complete=True,context_preserved=True,tag="healthy",
            human_review=False,recommend_regression=False,rationale="Resposta pertinente.")
        cb=av.criar_monitor(self.base,j)
        e=dict(pedido="f"*32,turno=1,run_id="id",conversa_id=av.sha256(b"nome").hexdigest())
        cb("nome",e,dict(cartao={"pergunta":"Pergunta"},final={"resposta":"Resposta"}))
        r=av.historico(self.base,"nome")[0]
        self.assertIsNone(r["nota"]["grounded"])
        self.assertTrue(r["nota"]["human_review"])
        j.invoke.side_effect=TimeoutError()
        cb("nome",dict(e,pedido="a"*32),dict(cartao={},final={"resposta":"Resposta"}))
        self.assertEqual(av.historico(self.base,"nome")[-1]["estado"],"pendente")
    def test_promocao(self):
        e=dict(pedido="d"*32,turno=1,run_id="id",conversa_id=av.sha256(b"nome").hexdigest())
        av.criar_monitor(self.base)("nome",e,dict(cartao={},final={"resposta":"Resposta"}))
        r=av.historico(self.base,"nome")[0]
        with self.assertRaises(ValueError):av.propor(self.base,r,"x","y","z")
        av.opinar(self.base,r,0,"Faltou a fonte.")
        r=av.historico(self.base,"nome")[0]
        av.propor(self.base,r,"Pergunta","Referência","Fonte")
        codigo=av.ler(self.base,"candidatos")[0]["id"]
        for _ in range(2):exp.promover(self.base,codigo,"normativa",ds.V,"fonte","inventar")
        self.assertEqual(len(av.ler(self.base,"promovidos")),1)
    def test_formatos(self):
        from v140 import pacote_31 as pkg,painel_32 as pnl
        nb=json.loads(next(pkg.BASE.glob("*.ipynb")).read_text())
        codigo="".join(next(c["source"] for c in nb["cells"] if c["id"]=="b32k-codigo"))
        for fmt,painel,texto in [("Textual",0,True),("Gráfico",1,False),("Ambos",1,True),("Gráfico",1,True)]:
            def exportar(**kw):
                print("relatório técnico")
                return []
            with patch.object(pkg,"BASE",self.base),patch.object(pnl,"exibir_painel",return_value=not(fmt=="Gráfico" and texto)) as tela,patch("v140.validacao.exportar_32.exportar",side_effect=exportar) as salvar,redirect_stdout(io.StringIO()) as out:
                exec(codigo.replace('= "Ambos"','= "'+fmt+'"'),{})
            salvar.assert_called_once()
            self.assertEqual(tela.call_count,painel)
            self.assertEqual("relatório técnico" in out.getvalue(),texto)

class Integracao(unittest.TestCase):
    setUp=serv.Servico.setUp
    def terminar(self):
        for k in ("servidor_lab33","servidor_33","servidor_31"):
            s=self.ns.get(k)
            if s and s.ativo():s.fechar()
    def test_33h(self):
        for k in "abcdefg":self.b.rodar("b33"+k+"-codigo")
        self.ns["BASE_33"]=self.b.raiz
        original=obs.finalizar
        def local(d,o,pasta,tecnico=True):return original(d,o,self.b.raiz/"logs",tecnico)
        k="b33h-codigo"
        self.c[k]=self.c[k].replace("AUTORIZAR_CONSULTAS_33 = False","AUTORIZAR_CONSULTAS_33 = True").replace('ENTRADA_33 = "Painel"','ENTRADA_33 = "Teclado"')
        # O servidor lê o manifesto real. O monitor e os painéis só podem ler a pasta deste ensaio.
        self.c[k]=self.c[k].replace("from v140.pacote_31 import BASE as BASE_33","BASE_33 = _pasta_do_teste")
        self.ns["_pasta_do_teste"]=self.b.raiz
        with patch.object(obs,"finalizar",local),patch("builtins.input",side_effect=[serv.OUTRA,"sair"]):
            self.b.rodar(k)
        with patch.object(serv.pacote_31,"BASE",self.b.raiz):
            for k in "ijklm":self.b.rodar("b33"+k+"-codigo")
        self.assertEqual(len(self.ns["linhas_33"]),1,self.b.saida.getvalue()[-400:])
    def test_variantes(self):
        self.ns["ativar_bloco_95"](31)
        aux=json.loads(next(Path(__file__).parent.glob("*ipynb")).read_text())
        self.c.update({x["id"]:"".join(x["source"]) for x in aux["cells"] if x["cell_type"]=="code"})
        k="lab33-0-codigo"
        self.c[k]=self.c[k].replace("AUTORIZAR_API_LAB33 = False","AUTORIZAR_API_LAB33 = True")
        self.b.rodar(k)
        original=obs.finalizar
        def local(d,o,pasta,tecnico=True):return original(d,o,self.b.raiz/"logs",tecnico)
        with patch.object(obs,"finalizar",local):
            for i in range(1,15):
                k=f"lab33-{i}-codigo"
                self.c[k]=self.c[k].replace("SINCRONIZAR_LANGSMITH_33 = True","SINCRONIZAR_LANGSMITH_33 = False").replace("PUBLICAR_LANGSMITH_33 = True","PUBLICAR_LANGSMITH_33 = False").replace("AUTORIZAR_EXECUCAO_33 = False","AUTORIZAR_EXECUCAO_33 = True").replace("USAR_JUIZ_33 = True","USAR_JUIZ_33 = False").replace("USAR_PAIRWISE_33 = True","USAR_PAIRWISE_33 = False")
                if i==10:self.ns["selecao_33"]=[dict(ds.CASOS[4],question=serv.OUTRA,conversation=[serv.OUTRA])]
                self.b.rodar(k)
                if i==1:self.ns["BASE_33"]=self.b.raiz
        x=self.ns["lote_33"]["resultados"][0]
        for v in "AB":
            self.assertNotIn("falha",x[v],str(x[v])[:260])
            self.assertEqual(len(x[v]["contexto_ids"]),1)
            self.assertTrue(x[v]["sinais"]["tools"])
        self.assertNotEqual(x["A"]["thread_id"],x["B"]["thread_id"])
