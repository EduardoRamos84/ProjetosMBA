"""Prova pareada do serviço local. CLI e SDK reais, credenciais fictícias e rede externa bloqueada."""
from unittest import TestCase
from unittest.mock import patch
from v140.validacao import verificar_servico_110 as base

# Injetado exclusivamente no diretório temporário do teste. O pacote da aplicação omite validacao/.
MODELO_FIXO="""
servico_base=montar
@lru_cache(maxsize=1)
def montar():
    app=servico_base()
    from unittest.mock import Mock
    from v140.routing_35 import RoutingIntent,Plano35
    def invocar(mensagens,config):
        q=json.loads(mensagens[-1].text)['pedido_atual']
        a={OUTRA:"consultar","Exclua a lei anterior.":"excluir"}[q]
        i=dict.fromkeys(RoutingIntent.model_fields)
        i.update(action=a,resource="dispositivo_legal",filter_topic="taxa de administração",is_follow_up=False)
        return Plano35(intents=[i],pendencia="nenhuma")
    app.triage_llm=lambda esquema:Mock(invoke=invocar)
    return app
from v140.validacao.verificar_escopo_110 import OUTRA
"""

class Comparacao(TestCase):
    def test_dois_servicos(self):
        from v140 import avaliacao_33,observacao_32
        s=base.Servico()
        self.addCleanup(s.doCleanups)
        s.setUp()
        from v140 import painel_bloco
        pasta=s.b.raiz/"v140"
        pasta.mkdir()
        db=s.b.raiz/"conversas"/"v140"
        db.mkdir(parents=True)
        s.b.m.base["pasta_conversas"]=db
        s.ns["pasta_conversas"]=db
        s.stack.enter_context(patch.object(painel_bloco,"BASE",pasta))
        def registros(n):
            ambiente=s.ns["executor_26"].__globals__
            thread,db,_=ambiente["caminhos_26"](s.ns["NOME_CONVERSA_"+str(n)])
            return [x for x in ambiente["sup21"].resumo(db) if x["thread"]==thread]
        def executar(chave,n,perguntas):
            s.c[chave]=s.c[chave].replace(f"AUTORIZAR_CONSULTAS_{n} = False",f"AUTORIZAR_CONSULTAS_{n} = True").replace(
                f'ENTRADA_{n} = "Painel"',f'ENTRADA_{n} = "Teclado"')
            with patch("builtins.input",side_effect=[*perguntas,"sair"]):
                s.b.rodar(chave)
        executar("b31i-codigo",31,[base.OUTRA])
        antes,=registros(31)
        s.ns["servidor_31"].fechar()
        finalizar=observacao_32.finalizar
        def local(d,o,pasta,tecnico=True):
            return finalizar(d,o,s.b.raiz,tecnico)
        with patch.object(base,"SOMENTE_TESTE",base.SOMENTE_TESTE+MODELO_FIXO), \
             patch.object(observacao_32,"finalizar",local), \
             patch.object(avaliacao_33,"criar_monitor",return_value=None):
            try:
                executar("b35j-codigo",35,[base.OUTRA,"Exclua a lei anterior."])
            finally:
                if s.ns.get("servidor_35"):
                    self.addCleanup(s.ns["servidor_35"].fechar)
        depois,bloqueado=registros(35)
        self.assertNotIn("router_35",antes["governanca_28"])
        self.assertEqual(antes["pergunta"],depois["pergunta"])
        self.assertEqual(antes["final"],depois["final"])
        self.assertTrue(depois["final"]["fontes"])
        self.assertIn("Agent Router",depois["origem_triagem"])
        g=depois["governanca_28"]
        self.assertEqual(g["leituras"],["consulta_vetorial"])
        self.assertEqual(g["router_35"]["pares"][0]["destino"],"N")
        self.assertEqual([p["destino"] for p in g["router_35"]["delegacoes"]],["enviar_a2a"]*2)
        g=bloqueado["governanca_28"]
        self.assertEqual(g["router_35"]["motivo"],"vedada")
        self.assertEqual((g["leituras"],g["passos"],g["router_35"]["delegacoes"]),([],[],[]))
        s.b.rodar("b35k-codigo")
        self.assertIn("bloqueado · vedada",s.b.saida.getvalue())
        self.assertIn("BLOQUEADO PELA WHITELIST",s.b.saida.getvalue())
