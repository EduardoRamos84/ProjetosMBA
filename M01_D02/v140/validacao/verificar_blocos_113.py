"""Execução por bloco em ambiente local. Serviços no loopback, fontes e modelos simulados."""
from contextlib import ExitStack,redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from v140 import observacao_32 as obs,painel_bloco as painel,pacote_31,avaliacao_33
from v140.validacao import verificar_servico_110 as suporte
from v140.validacao.verificar_servico_112 import MODELO_FIXO
from v140.validacao.verificar_auditoria_111 import inspecionar_34

def auxiliar():
    return {c["id"]:"".join(c["source"]) for c in json.loads(next((pacote_31.BASE/"validacao").glob("*.ipynb")).read_text())["cells"] if c["cell_type"]=="code"}

class Blocos(TestCase):
    def preparar(self):
        s=suporte.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        st=ExitStack()
        self.addCleanup(st.close)
        pasta=s.b.raiz/"v140"
        pasta.mkdir()
        final=obs.finalizar
        def registrar(d,op,destino,tecnico=True):
            assert not op.get("cliente")
            return final(d,op,pasta/"logs",tecnico)
        st.enter_context(patch.object(obs,"finalizar",registrar))
        st.enter_context(patch.object(obs,"__file__",str(pasta/"observacao_32.py")))
        st.enter_context(patch.object(painel,"BASE",pasta))
        st.enter_context(patch.object(avaliacao_33,"criar_monitor",return_value=None))
        return s,pasta

    def principal(self,n,cel,vis):
        s,pasta=self.preparar()
        k="b"+str(n)+cel+"-codigo"
        if n in (35,36):s.stack.enter_context(patch.object(suporte,"SOMENTE_TESTE",suporte.SOMENTE_TESTE+MODELO_FIXO))
        s.c[k]=s.c[k].replace(f"AUTORIZAR_CONSULTAS_{n} = False",f"AUTORIZAR_CONSULTAS_{n} = True").replace(
            f'ENTRADA_{n} = "Painel"',f'ENTRADA_{n} = "Teclado"')
        with patch("builtins.input",side_effect=[suporte.OUTRA,"sair"]):
            s.b.rodar(k)
        servidor=s.ns["servidor_"+str(n)]
        self.addCleanup(servidor.fechar)
        registros=obs.ler(pasta/"logs",conversa=s.ns["NOME_CONVERSA_"+str(n)])
        self.assertEqual(len(registros),1)
        self.assertEqual(registros[0]["origem_bloco"],n)
        self.assertTrue(registros[0]["spans"])
        self.assertEqual(registros[0]["remoto"],"desligado")
        cell="b"+str(n)+vis+"-codigo"
        if n==32:
            with patch.object(pacote_31,"BASE",pasta):s.b.rodar(cell)
        else:s.b.rodar(cell)
        gravados=list((pasta/"logs/exportacoes_32").rglob("*.json"))
        self.assertEqual(len(gravados),1,s.b.saida.getvalue()[-190:])
        self.assertEqual(json.loads(gravados[0].read_text())["trace_id"],registros[0]["trace_id"])
        self.assertNotIn(suporte.OUTRA,gravados[0].read_text())
        self.assertNotIn("Painel indisponível",s.b.saida.getvalue())

    def test_31(self):self.principal(31,"i","q")
    def test_32(self):self.principal(32,"i","k")
    def test_33(self):self.principal(33,"h","n")
    def test_36(self):self.principal(36,"j","k")
    def test_35(self):self.principal(35,"j","k")

    def test_30(self):
        b=suporte.abertura.Abertura()
        self.addCleanup(b.doCleanups)
        b.setUp()
        b.isolar()
        pasta=b.raiz/"v140"
        pasta.mkdir()
        with patch.object(pacote_31,"BASE",pasta),patch.object(painel,"BASE",pasta),patch.object(obs,"__file__",str(pasta/"observacao_32.py")):
            b.simular_painel()
            regs=obs.ler(pasta/"logs",conversa=b.ns["NOME_CONVERSA_30"])
            self.assertEqual(len(regs),4)  # Três pedidos e uma retomada após pausa humana.
            self.assertEqual(len({r["pedido"] for r in regs}),3)
            self.assertEqual(sum(r["estado"]=="pausa" for r in regs),1)
            self.assertTrue(all(d["origem_bloco"]==30 and d["spans"] for d in regs))
            b.rodar("b30m-codigo")
            self.assertEqual(len(b.ns["pacotes_30"]),4)
            self.assertNotIn("Painel indisponível",b.saida.getvalue())

    def test_34(self):
        self.assertEqual(inspecionar_34(pacote_31.BASE)["seções"],8)
        buf=StringIO()
        with redirect_stdout(buf):exec(auxiliar()["lab34-1-codigo"],{"PASTA":pacote_31.BASE})
        self.assertIn("seções · 8",buf.getvalue())

    def test_auxiliar(self):
        cells=auxiliar()
        for b,ks in [(30,["i-codigo","j-codigo","lab30-painel-codigo"]),
                     (31,["aux-json","aux-servidor","aux-executar","lab31-painel-codigo","aux-encerrar"]),
                     (32,["lab32-painel-codigo"]),(33,["lab33-0-codigo","lab33-1-codigo","lab33-painel-codigo","lab33-18-codigo"]),
                     (36,["lab36-1-codigo","lab36-2-codigo","lab36-3-codigo","lab36-4-codigo","lab36-5-codigo","lab36-6-codigo","lab36-7-codigo"]),
                     (35,["lab35-1-codigo","lab35-2-codigo","lab35-3-codigo","lab35-4-codigo","lab35-5-codigo","lab35-6-codigo","lab35-7-codigo"])]:
            with self.subTest(bloco=b):
                s,pasta=self.preparar()
                ns={"__name__":"__main__"}
                exec(cells["aux-inicio"],ns)
                self.addCleanup(ns["montagem_95"].encerrar,ns)
                for k in ks:exec(compile(cells[k],k,"exec"),ns)
                if b==35:self.assertEqual(len(ns["entrada_35"]),57)

    def test_33_aux_servico_proprio(self):
        s,pasta=self.preparar()
        c=auxiliar()
        ns={"__name__":"__main__"}
        exec(c["aux-inicio"],ns)
        self.addCleanup(ns["montagem_95"].encerrar,ns)
        ns["montagem_95"].base["pasta_conversas"]=s.b.raiz
        exec(c["lab33-0-codigo"].replace("AUTORIZAR_API_LAB33 = False","AUTORIZAR_API_LAB33 = True"),ns)
        serv=ns["servidor_lab33"]
        self.addCleanup(lambda: serv.fechar() if serv.ativo() else None)
        nom="lab33_restrito"
        th=serv.abrir(nom,"Técnico")
        r=ns["executar_lab33"](serv.assistentes["Técnico"],suporte.OUTRA,th)
        t=obs.ler(pasta/"logs",conversa=nom)
        self.assertEqual(t[0]["run_id"],r["run_id"])
        self.assertEqual(t[0]["origem_bloco"],33)
        exec(c["lab33-18-codigo"].replace('ENCERRAR_33 = False','ENCERRAR_33 = True'),ns)
        self.assertFalse(serv.ativo())
