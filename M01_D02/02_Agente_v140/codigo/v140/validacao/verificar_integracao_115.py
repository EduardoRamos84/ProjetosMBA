"""Serviço local com modelos fixos, sem gastar créditos nem acessar fontes externas."""
from unittest import TestCase
from unittest.mock import patch
from v140 import pacote_31, observacao_32 as obs
from v140.validacao import verificar_blocos_113 as suporte, verificar_servico_110 as base
from v140.validacao.verificar_servico_112 import MODELO_FIXO
QUESTAO="Qual é o regime previdenciário desse município?"
FIXO=MODELO_FIXO.replace("        a={OUTRA:",'''        if q.startswith("Qual é o regime previdenciário"):
            i=dict.fromkeys(RoutingIntent.model_fields)
            i.update(action="consultar",resource="ente_federativo",filter_topic="regime previdenciário",is_follow_up=False)
            if "Ibaté/SP" not in q:
                return Plano35(intents=[i],pendencia="ente")
            i.update(filter_entity="Ibaté",filter_uf="SP")
            return Plano35(intents=[i],pendencia="nenhuma")
        if q in ("E qual é mesmo o regime desse município?","Verifique novamente em fonte oficial.","Qual o histórico do regime?", "Qua situacao do CRP atualmente?"):
            i=dict.fromkeys(RoutingIntent.model_fields)
            cert="CRP" in q
            i.update(action="consultar",resource="documento_administrativo" if cert else "ente_federativo",filter_topic="CRP" if cert else ("histórico do regime" if "histórico" in q else "regime previdenciário"),is_follow_up=True)
            return Plano35(intents=[i],pendencia="ente")
        a={OUTRA:''')

from v140 import bases_cadastrais as bases
# Localização obtida do próprio pacote no ambiente do teste, nunca gravada no servidor real.
FIXO=FIXO.replace('    app.triage_llm=',"""
    from pathlib import Path
    from v140 import bases_cadastrais as cad
    I=dict(municipio="Ibaté",uf="SP",cnpj="45355575000165")
    from datetime import date
    cad.BASE=Path("""+repr(str(bases.BASE))+""")
    def simular_leitura(modo,ente,uf,mensagens,*args,**kw):
        assert (modo,ente,uf)==("regime","Ibaté","SP"), (modo,ente,uf)
        d,meta=cad.recuperar("regime",I,date(2026,12,20))
        r=app.RespostaPrevidenciaria(assunto="Histórico do regime previdenciário",**d)
        return r.model_dump_json(),{**meta,"ente":I,"consulta_curta":"regime","ferramenta":"consulta_api_cadprev"}
    app.consulta_api_cadprev.func.__globals__["consultar_dado_cadastral"]=simular_leitura
    def resolver(ente,uf,mensagens):
        assert (ente,uf)==("Ibaté","SP")
        return None,dict(ente=I,fontes=[])
    def longa(tipo,cadastro,modelo,*args,**kw):
        r="historico" if tipo=="regime" else "crp"
        d,meta=cad.recuperar(r,I,date(2026,12,20))
        return modelo(assunto="Histórico do regime previdenciário" if r=="historico" else "Certificado de Regularidade Previdenciária",**d).model_dump_json(),{**meta,**cadastro}
    app.consulta_api_cadprev.func.__globals__["resolver_ente"]=resolver
    app.consulta_api_cadprev.func.__globals__["continuidade_95"].leitura_longa=longa
    app.triage_llm=""")
class Integracao(TestCase):
    preparar=suporte.Blocos.preparar
    def montar(self,perguntas):
        s,p=self.preparar()
        s.stack.enter_context(patch.object(base,"SOMENTE_TESTE",base.SOMENTE_TESTE+FIXO))
        db=s.b.raiz/"conversas"/"v140"
        db.mkdir(parents=True,exist_ok=True)
        s.b.m.base["pasta_conversas"]=db
        s.ns["pasta_conversas"]=db
        k="b35j-codigo"
        s.c[k]=s.c[k].replace("AUTORIZAR_CONSULTAS_35 = False","AUTORIZAR_CONSULTAS_35 = True").replace('ENTRADA_35 = "Painel"','ENTRADA_35 = "Teclado"')
        try:
            with patch("builtins.input",side_effect=[*perguntas,"sair"]):s.b.rodar(k)
        finally:
            if s.ns.get("servidor_35"):self.addCleanup(s.ns["servidor_35"].fechar)
        return s,p
    def test_painel_completo(self):
        s,p=self.montar([base.OUTRA,"Exclua a lei anterior."])
        nome=s.ns["NOME_CONVERSA_35"]
        self.assertEqual(len(obs.ler(p/"logs",conversa=nome)),2)
        s.b.rodar("b35k-codigo")
        with patch.object(pacote_31,"BASE",p):
            for i in range(1,11):
                k=f"b35k-{i}-codigo"
                s.c[k]=s.c[k].replace("AUDITORIA_COMPLETA_35 = False","AUDITORIA_COMPLETA_35 = True").replace("LER_HISTORICO_35 = False","LER_HISTORICO_35 = True")
                s.b.rodar(k)
        self.assertNotIn("Painel indisponível",s.b.saida.getvalue())
        self.assertEqual(len(list((p/"logs/exportacoes_32").rglob("*.json"))),2)
        s.b.rodar("b35l-codigo")
    def test_complementar(self):
        s,p=self.montar([QUESTAO,base.OUTRA,"","Ibaté/SP",""])
        app=s.ns["executor_26"].__globals__
        nome=s.ns["NOME_CONVERSA_35"]
        thread,banco,_=app["caminhos_26"](nome)
        self.assertTrue(banco.exists(),s.b.saida.getvalue()[-2200:])
        regs=[r for r in app["sup21"].resumo(banco) if r["thread"]==thread]
        self.assertEqual(len(regs),2,s.b.saida.getvalue()[-3500:])
        self.assertEqual(regs[0]["pergunta"],QUESTAO)
        self.assertTrue(regs[0]["governanca_28"]["router_35"]["complemento_recebido"])
        self.assertIn("consulta_api_cadprev",regs[0]["governanca_28"]["leituras"])
        self.assertIn("Ibaté",regs[0]["final"]["resposta"])
        self.assertTrue(regs[0]["final"]["fontes"],regs[0]["final"])
        self.assertEqual(regs[1]["pergunta"],base.OUTRA)

    def test_continuidade(self):
        s,p=self.montar([QUESTAO,"","Ibaté/SP","","E qual é mesmo o regime desse município?","","Verifique novamente em fonte oficial.","","Qual o histórico do regime?","","Qua situacao do CRP atualmente?",""])
        app=s.ns["executor_26"].__globals__
        nome=s.ns["NOME_CONVERSA_35"]
        thread,banco,_=app["caminhos_26"](nome)
        regs=[r for r in app["sup21"].resumo(banco) if r["thread"]==thread]
        self.assertEqual(len(regs),5,s.b.saida.getvalue()[-1000:])
        for i,r in enumerate(regs):
            self.assertIn("Ibaté",r["final"]["resposta"],(i,r["final"]))
            self.assertTrue(r["final"]["fontes"],(i,r["final"]))
            self.assertEqual(bool(r["governanca_28"]["leituras"]),i!=1,(i,r["governanca_28"]["leituras"]))
        self.assertIn("Períodos cadastrados",regs[3]["final"]["resposta"])
        self.assertIn("CRP",regs[4]["final"]["resposta"])
        self.assertEqual(regs[1]["governanca_28"]["router_35"]["reuso_turno"],1)
    def test_etapas_33(self):
        s,p=self.preparar()
        k="b33h-codigo"
        s.c[k]=s.c[k].replace('AUTORIZAR_CONSULTAS_33 = False','AUTORIZAR_CONSULTAS_33 = True').replace('ENTRADA_33 = "Painel"','ENTRADA_33 = "Teclado"')
        with patch("builtins.input",side_effect=[base.OUTRA,"sair"]):s.b.rodar(k)
        self.addCleanup(s.ns["servidor_33"].fechar)
        for x in ["","-1","-2","-3","-4"]:
            k=f"b33k{x}-codigo"
            s.c[k]=s.c[k].replace('AUDITORIA_COMPLETA_33 = False','AUDITORIA_COMPLETA_33 = True')
            s.b.rodar(k)
    def test_autoridade(self):
        from v140.validacao.verificar_router_112 import Grafo
        from langchain_core.messages import ToolMessage
        t=Grafo()
        self.addCleanup(t.doCleanups)
        t.setUp()
        app=t.app
        local=dict(municipio="Cidade Nova",uf="SP",cnpj="00000000000000")
        ctx=dict(modo="prefeito",pedido_titular_95=True,ente=local)
        passos=[]
        for operacao in [app.API18,"consulta_vetorial","consulta_texto",app.WEB_OFICIAL,app.WEB_OFICIAL]:
            prox=app.seguir_prefeito_61(ctx,passos)
            chamada,=prox.tool_calls
            self.assertEqual(chamada["name"],operacao)
            self.assertNotIn("isolado",str(chamada))
            ctx=prox.response_metadata[app.MARCA18]
            passos.extend([prox,ToolMessage(content="isolado",name=operacao,tool_call_id=chamada["id"],
                                      artifact={"retida_28":True},status="error")])
        self.assertTrue(ctx["alternativa_115"])
        self.assertFalse(app.seguir_prefeito_61(ctx,passos).tool_calls)
        url="https://cidadenova.sp.gov.br/gabinete-do-prefeito"
        site=b"<h1>Gabinete do Prefeito</h1><dl><dt>Prefeito Municipal</dt><dd>Fulano de Exemplo</dd></dl>"
        with patch.dict(app.prefeito_na_pagina.__globals__,baixar=lambda *_:(url,site,"text/html")):
            resp,fonte,prova=app.prefeito_na_pagina(None,url,local,True)
        self.assertIn(url,fonte)
        self.assertIn("Fulano de Exemplo",prova["recorte"])
        self.assertIn(prova["recorte"],resp)
        self.assertTrue(prova["consulta"])
        portal="https://cidadenova.sp.gov.br/"
        urls=[]
        def baixar_ensaio(cliente,link):
            urls.append(link)
            sites={portal:b'<html><title>Prefeitura de Cidade Nova</title><nav><a href="/gabinete-do-prefeito">Gabinete do Prefeito</a></nav></html>',
                   url:b'<h1>Gabinete do Prefeito</h1><div class="card"><h2>Fulano de Exemplo</h2><span>Prefeito Municipal</span></div>'}
            return link,sites[link],"text/html"
        with patch.dict(app.prefeito_na_pagina.__globals__,baixar=baixar_ensaio):
            resposta=app.prefeito_na_pagina(None,portal,local,True)
        self.assertEqual(urls,[portal,url])
        self.assertIsNotNone(resposta)
        self.assertIn(url,resposta[1])
        self.assertIn("Fulano de Exemplo",resposta[2]["recorte"])
