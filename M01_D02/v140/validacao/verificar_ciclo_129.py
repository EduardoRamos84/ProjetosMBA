"""P110 · ciclo, cancelamento, transporte HTTP e diagnóstico antes de uma eventual entrega."""
import asyncio, json, socket, threading, time, tempfile
from pathlib import Path
from contextvars import ContextVar
from concurrent.futures import ThreadPoolExecutor
from unittest import TestCase
from unittest.mock import patch
from .. import ciclo_129 as ciclo,incidentes_129 as incidentes,watchdog_38 as w
from .. import observacao_32 as obs
from . import verificar_servico_110 as base,verificar_servico_128 as serv,verificar_paridade_120 as par
from . import laboratorio_129 as lab

class Ciclo(TestCase):
    def test_http_persistente(self):
        with patch.object(socket.socket,"connect",base.local):
            r=lab.regressao()
        self.assertEqual((r["chamadas"],r["conexoes"]),(8,1))
        self.assertEqual([v[2] for v in r["passos"]],list(range(1,9)))

    def test_paralelo(self):
        contexto=ContextVar("conversa")
        async def ler():
            await asyncio.sleep(.01)
            return contexto.get(),id(asyncio.get_running_loop())
        def chamada(n):
            contexto.set(n)
            return ciclo.executar(lambda _:ler(),2,{})
        with ThreadPoolExecutor(max_workers=6) as grupo:
            dados=list(grupo.map(chamada,range(24)))
        self.assertEqual([v for v,_ in dados],list(range(24)))
        self.assertEqual(len({i for _,i in dados}),1)

    def test_prazo_nao_fecha_ciclo(self):
        cancelada=threading.Event()
        async def lenta():
            try:await asyncio.sleep(.6)
            finally:cancelada.set()
        with self.assertRaises(TimeoutError):ciclo.executar(lambda t:w.vigiar(lenta,t,{}),.015,{})
        self.assertTrue(cancelada.wait(1))
        self.assertEqual(ciclo.executar(lambda _:asyncio.sleep(.001,result="ok"),1,{}),"ok")

    def test_encerramento(self):
        c=ciclo.CicloDoServico()
        self.assertEqual(c.executar(lambda _:asyncio.sleep(.001,result=3),1,{}),3)
        c.fechar()
        c.fechar()
        self.assertFalse(c.thread.is_alive())
        with self.assertRaises(RuntimeError):c.executar(lambda _:asyncio.sleep(.1),1,{})

    def test_dociclo_ativo(self):
        async def principal():
            return ciclo.executar(lambda _:asyncio.sleep(.01,result=5),1,{})
        self.assertEqual(asyncio.run(principal()),5)

    def test_falha_nao_repete(self):
        class Cliente:
            n=0
            async def ainvoke(self,mensagens,config):
                self.n+=1
                raise RuntimeError("Event loop is closed")
        cliente=Cliente()
        with w.escopo() as s:
            with self.assertRaises(RuntimeError) as erro:s.modelo("cadastro",cliente,lab.ContratoLocal,[],{})
            r=incidentes.diagnosticar(erro.exception,s)
        self.assertEqual(cliente.n,1)
        self.assertEqual(r["codigo"],"ciclo_fechado")
        self.assertEqual(r["eventos"][0]["resultado"],"ciclo_fechado")

    def test_privacidade(self):
        with w.escopo() as s:
            e=s.reservar("especialista","dado-confidencial")
            e.update(resultado="dado-confidencial",texto="dado-confidencial")
            r=incidentes.diagnosticar(RuntimeError("dado-confidencial"),s)
            self.assertNotIn("dado-confidencial",json.dumps(r))
            self.assertEqual(r["codigo"],"falha_tecnica")

    def test_conversas(self):
        from hashlib import sha256
        with tempfile.TemporaryDirectory() as p:
            for n,(nome,bloco) in enumerate([("x",38),("x",38),("x",37),("y",38)]):
                d=dict(inicio_utc=str(n),estado="falha",local=True,trace_id=str(n),turno=1,origem_bloco=bloco,caso="teste",
                    conversa_id=sha256(nome.encode()).hexdigest(),spans=[dict(tipo="llm",tokens=7),dict(tipo="llm",tokens=0)])
                Path(p,"trace32_"+str(n)+".json").write_text(json.dumps(d))
            itens=incidentes.interrompidas(p,"x")
            self.assertEqual([r["trace"] for r in itens],["0","1"])
            self.assertTrue(all(r["parcial"] and r["tokens"]==7 and r["medidos"]==1 for r in itens))
            self.assertFalse(incidentes.interrompidas(p,""))

    def test_doze_no_auxiliar(self):
        t=par.Paridade()
        self.addCleanup(t.doCleanups)
        s,pasta,ns,cel=t.preparar()
        with patch.object(socket.socket,"connect",base.local):
            for k,controle in (("lab38-conexao-codigo","EXECUTAR_CONEXAO_38"),("lab38-perguntas-codigo","EXECUTAR_LOTE_LOCAL_38")):
                exec(cel[k].replace(controle+" = False",controle+" = True"),ns)
        r=ns["lote_local_38"]
        self.assertEqual((len(r["turnos"]),r["conexoes"]),(12,1))
        self.assertEqual(r["chamadas"],sum(i["monitoradas"] for i in r["turnos"]))
        self.assertEqual(r["turnos"][0]["rotas"],["C","C","N","CO"])
        self.assertEqual(r["turnos"][0]["papeis"][:3],["supervisor","cadastro","cadastro"])
        self.assertEqual(r["turnos"][3]["estado"],"esclarecer")
        self.assertEqual(r["turnos"][10]["estado"],"bloqueado")
        self.assertEqual(r["turnos"][10]["papeis"],[])
        self.assertEqual(r["turnos"][8]["rotas"],["S"])
        self.assertEqual(sum(i["estado"]=="autorizado" for i in r["turnos"]),10)

    def test_interrupcao_servidor(self):
        t=par.Paridade()
        self.addCleanup(t.doCleanups)
        s,pasta,ns,cel=t.preparar()
        s.b.m.base["pasta_conversas"]=s.b.raiz/"conversas"/"v140"
        s.ns["pasta_conversas"]=s.b.m.base["pasta_conversas"]
        falha=serv.NOVO+'''
montar_anterior129=montar
@lru_cache(maxsize=1)
def montar():
    app=montar_anterior129()
    from v140.watchdog_38 import ATUAL
    def interromper(*a,**kw):
        def falhar():raise RuntimeError("Event loop is closed")
        s=ATUAL.get()
        return s.executar(s.reservar("especialista","cadastro"),falhar)
    # Erro propagado ao limite da fila. Falhas internas recuperáveis podem gerar entrega parcial.
    original=app.executor_26
    def fabricar(*a,**kw):
        interromper.modo_vetorial=original(*a,**kw).modo_vetorial
        return interromper
    app.executor_26=fabricar
    return app
'''
        s.stack.enter_context(patch.object(serv.b.suporte,'SOMENTE_TESTE',serv.b.suporte.SOMENTE_TESTE+falha))
        k="b38j-codigo"
        s.c[k]=s.c[k].replace("AUTORIZAR_CONSULTAS_38 = False","AUTORIZAR_CONSULTAS_38 = True").replace('ENTRADA_38 = "Painel"','ENTRADA_38 = "Teclado"')
        with patch("builtins.input",side_effect=[base.OUTRA,"sair"]):s.b.rodar(k)
        self.addCleanup(s.ns["servidor_38"].fechar)
        s.b.rodar("b38k-prazos-codigo")
        exec(cel["lab38-prazos-codigo"].replace('CONVERSA_PRAZOS_AUX_38 = ""','CONVERSA_PRAZOS_AUX_38 = "perguntas_v140_38_1"'),ns)
        registros=s.ns["interrupcoes_38"]
        self.assertEqual(len(registros),1,s.b.saida.getvalue()[-1200:])
        self.assertEqual(registros[0]["causa"],"ciclo_fechado",registros)
        self.assertEqual(registros[0]["papel"],"cadastro")
        self.assertIn("A retomada pode gerar nova cobrança",s.b.saida.getvalue())
        self.assertEqual(registros,ns["interrupcoes_AUX_38"])
        self.assertFalse(s.ns["registros_prazos_38"])
