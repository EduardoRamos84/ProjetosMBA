"""P110. Isolamento de versões, blocos e conversas, sem provedor externo."""
import json
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from .verificar_router_112 import intencao,entrada
from .verificar_blocos_113 import auxiliar
from ..contexto_35 import conciliar,anterior,resolver_confirmacao
from .. import pacote_31,observacao_32
from .verificar_servico_110 import Servico
from ..validacao.equivalencia_115 import verificar
from ..montagem import IMPLANTADOS

class Continuidade(TestCase):
    def setUp(self):
        self.q=entrada("Pesquise a lei e a declaração de Itu/SP",1)
        self.q2=entrada("Qual a situação do CRP atualmente?",2)
        self.itens=[intencao(a,r,filter_entity="Itu",filter_uf="SP").model_dump() for a,r in
                    (("pesquisar","legislacao"),("consultar","declaracao_previdenciaria"))]
    def referenciar(self):
        p=dict(intents=self.itens,pendencia="nenhuma")
        mantido,ref=conciliar(p,self.q,[self.q])
        self.assertEqual(mantido,p)
        self.q.additional_kwargs["referencia_116"]=ref
        return anterior([self.q,self.q2],self.q2)
    def test_mesmo_ente_e_dois_assuntos(self):
        ref=self.referenciar()
        self.assertEqual((ref["ente"],ref["uf"],ref["intencoes"]),("Itu","SP",2))
        i=intencao("consultar","dados_cadastrais",filter_topic="CRP",is_follow_up=True).model_dump()
        p,ctx=conciliar(dict(intents=[i],pendencia="ente"),self.q2,[self.q,self.q2])
        self.assertEqual(ctx["ente"],"Itu")
        self.assertEqual(p["pendencia"],"nenhuma")
    def test_multiplos(self):
        for key,val in (("filter_uf","RJ"),("filter_entity","Outro"),("filter_entity",None)):
            antes=dict(self.itens[0])
            self.itens[0][key]=val
            self.assertTrue(self.referenciar()["multiplo"])
            self.itens[0]=antes
    def test_outra_sessao(self):
        self.q2.additional_kwargs["fila_26"]["conversa"]="outra"
        self.assertFalse(self.referenciar())
    def test_confirmacao_vinculada(self):
        pausa=dict(tipo="complemento_router_35",pedido_35="p",ente_confirmavel="Itu/SP")
        frase="é do mesmo ente que estamos falando, não mudou"
        self.assertEqual(resolver_confirmacao(pausa,frase),"Itu/SP")
        for t in ("mesmo ente de outra cidade","outro município","Araras/SP"):
            self.assertEqual(resolver_confirmacao(pausa,t),t)
        for campo in pausa:
            parcial=dict(pausa)
            parcial.pop(campo)
            self.assertEqual(resolver_confirmacao(parcial,frase),frase)
    def test_recorte_antes_do_limite(self):
        with TemporaryDirectory() as d:
            for n in IMPLANTADOS:
                (Path(d)/f"trace32_{n}.json").write_text(json.dumps(dict(origem_bloco=n,inicio_utc=n)))
            for n in IMPLANTADOS:
                self.assertEqual([x["origem_bloco"] for x in observacao_32.ler(d,limite=1,bloco=n)],[n])

class Independencia(TestCase):
    def test_mesmo_nome(self):
        s=Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        s.b.m.fontes.clear()
        destinos=set()
        for n in IMPLANTADOS:
            mod=s.b.m.criar(n)
            self.addCleanup(mod.canal_22.pool.shutdown,wait=False)
            thread,banco,fila=mod.caminhos_26("sessao_identica")
            self.assertEqual(banco.parent.name,f"bloco_{n}")
            self.assertFalse(banco.exists())
            self.assertFalse(fila.exists())
            banco.write_bytes(b"")
            fila.write_text("[]")
            destinos.add(banco)
            self.assertEqual(mod.BLOCO_ORIGEM,n)
            self.assertIsNotNone(mod.construtor_da_fila)
        self.assertEqual(len(destinos),len(IMPLANTADOS))
    def test_ordem(self):
        verificar()
        c=json.loads(next(pacote_31.BASE.glob("*.ipynb")).read_text())["cells"]
        mapa={x["id"]:"".join(x["source"]).splitlines()[0] for x in c if x["source"]}
        ids=list(mapa)
        papeis=["30e 31h 32h 33g 35i","30h 31k 32g 33g-1 35i-1","30f 31i 32i 33h 35j",
                "30m 31q 32k 33n 35k","30g 31j 32j 33k 35k-2","30i 31l 32l 33k-1 35k-3",
                "30j 31m 32m 33k-2 35k-4","30k 31n 32n 33k-3 35k-5","30l 31o 32o 33k-4 35k-6"]
        pos={}
        for linha in papeis:
            linha+=" "+linha.split()[-1].replace("35","36")
            self.assertEqual(len({mapa["b"+x].split(" · ",1)[-1] for x in linha.split()}),1)
            for x in linha.split():
                self.assertGreater(ids.index("b"+x),pos.get(x[:2],0))
                pos[x[:2]]=ids.index("b"+x)
        self.assertTrue(all(k in auxiliar() for k in ("lab34-1-codigo","lab35-6-codigo","lab35-7-codigo","lab36-consenso-codigo","lab36-debate-codigo","lab36-trilha-codigo","lab36-6a-codigo","lab36-7-codigo")))
