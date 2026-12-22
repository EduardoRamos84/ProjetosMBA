"""Ensaios sem rede. Dados fictícios ficam fora do notebook e do atendimento."""
import unittest
from contextlib import ExitStack
from time import monotonic
from unittest.mock import patch, Mock
from langchain_core.messages import HumanMessage, ToolMessage
from v140 import escopo_normativo as esc, pesquisa_vetorial as pv, vetores_30 as pg, auditoria_30
from v140.validacao import verificar_abertura_110 as abertura
from compartilhado.ferramentas.consulta_base_normativa import busca_por_assunto_cv as busca
from compartilhado import callbacks_do_agente as cb

PERGUNTA = ("No Distrito Federal, segundo o art. 48 da Lei Complementar nº 932/2017, qual é o limite "
    "da taxa de administração do RPPS e qual é a base de cálculo? Consulte o acervo vetorial, "
    "transcreva o trecho entre aspas e indique a fonte.")
OUTRA = "No DF, transcreva o art. 12 da LC 321/2017 sobre taxa de administração. Consulte o acervo vetorial."
FICTICIO = "Art. 12. A taxa de administração do RPPS incide sobre as despesas de demonstração."

class Escopos(unittest.TestCase):
    def test_federal_com_distrito(self):
        for s in ["No DF, o que diz a Lei Federal 9.717/1998?", "No Distrito Federal, o que diz o art. 40 da Constituição Federal?",
                  "Qual o alcance nacional da LC Federal 123/2006?", "Quais as diferenças entre RPPS e RGPS?"]:
            self.assertEqual(esc.destino_normativo(s),"União")
    def test_locais(self):
        for q in [PERGUNTA,OUTRA,"Qual é a regra da lei distrital?", "Distrito Federal/DF, qual a lei local?"]:
            self.assertEqual(esc.destino_normativo(q),"Distrito Federal")
        for local in ["Ibaté/SP","São José do Rio Preto/SP","Rio de Janeiro/RJ"]:
            self.assertEqual(esc.destino_normativo("Em "+local+", qual é o regime?"),local)
    def test_misto(self):
        for s in ["Compare o DF e Ibaté/SP.", "Qual a lei municipal?",
                  "Compare a Lei Federal nº 9.717/1998 com a LC 123/2017 no DF."]:
            self.assertIsNone(esc.destino_normativo(s))
    def test_negacao(self):
        self.assertFalse(esc.preferencia_vetorial("Não consulte o acervo vetorial."))
        self.assertTrue(esc.preferencia_vetorial(PERGUNTA))
        self.assertFalse(esc.preferencia_vetorial("Sem usar o FAISS."))
    def test_literal(self):
        prova=dict(ferramenta="consulta_vetorial",trecho=FICTICIO)
        self.assertEqual(esc.incluir_citacao(OUTRA,"Resumo","Trecho sem apoio com mais de vinte e quatro caracteres.",prova),"Resumo")
        self.assertEqual(esc.incluir_citacao(OUTRA,FICTICIO,FICTICIO,prova),"«"+FICTICIO+"»")
        self.assertEqual(esc.incluir_citacao("Sem transcrição.","Resumo",FICTICIO,prova),"Resumo")

class Fluxo(unittest.TestCase):
    def setUp(self):
        b=abertura.Abertura()
        self.addCleanup(b.doCleanups)
        b.setUp()
        b.isolar()
        b.ns["ativar_bloco_95"](30)
        self.b=b
        self.v=b.ns
        self.amb=b.ns["planejar_geral_62"].__globals__
        self.cfg={"configurable":{"thread_id":"validacao_local"}}
        self.stack=ExitStack()
        self.addCleanup(self.stack.close)
        self.tmp=b.raiz
    def primeiro(self,pergunta,destino="geral",fontes=None):
        h=HumanMessage(id="pergunta-local",content=pergunta)
        estado={"messages":[h]}
        plano=self.v["PlanoGeral62"](destino=destino,consultas=["RPPS e taxa de administração"],
            atualidade=False,somente=fontes or ["consulta_vetorial"],excluir=[])
        with patch.dict(self.amb,planejador_62=Mock(invoke=Mock(return_value=plano))):
            estado.update(self.v["supervisionar_24"](estado,self.cfg).update)
            estado.update(self.v["triar_24"](estado).update)
            estado.update(self.v["descobrir_24"](estado,self.cfg))
        return estado
    def test_planejador_e_tarefa(self):
        for destino in ("geral","atendimento"):
            d=self.primeiro(PERGUNTA,destino)
            chamada,=d["pedido_48"].tool_calls
            self.assertEqual(chamada["args"],dict(pergunta=PERGUNTA,ente_da_norma="Distrito Federal",
                referencias_artigos=[dict(norma="lei complementar 932/2017",artigo="48")]))
            self.assertEqual(d["triagem"]["ente"],"Distrito Federal")
            self.assertEqual(d["tarefa_22"]["payload"]["triagem"]["ente"],"Distrito Federal")
    def test_pdf_e_web(self):
        for fonte in ("consulta_texto","consultar_fonte_oficial_web"):
            p=PERGUNTA.split(" Consulte")[0]
            plano=dict(ente_norma=esc.destino_normativo(p),pergunta=p,regimes_95=[],consultas=["busca"],
                       atual=False,fontes=[fonte],exigidas=[fonte],urls=[],pedir_web=False)
            with patch.dict(self.amb,planejar_geral_62=Mock(return_value=plano)):
                msg=self.v["pesquisar_geral_62"]([HumanMessage(content=p)],[],self.cfg)
            self.assertEqual(msg.tool_calls[0]["args"]["ente"],"Distrito Federal")
    def preparar(self,com_artigo=True,outra_versao=False,outra_lei=False,ids_reais=False):
        def codigo(i):return str(i+1)*64 if ids_reais else "ex"+str(i)
        tmp=self.tmp
        for rel in ("manifesto_faiss.json","estado_fragmentacao.json","preparacao_batch_v1/estado_preparacao.json"):
            (tmp/rel).parent.mkdir(exist_ok=True)
            (tmp/rel).touch()
        t=[]
        for i in range(2):
            numero="444" if outra_lei else "321"
            t.append(dict(texto=FICTICIO if i and com_artigo else "Art. 1º A finalidade desta norma é ilustrativa.",
                ato=f"Lei Complementar nº {numero}, de 04/09/2017",origem=dict(id_trecho=codigo(i),
                    indice_no_documento=i,sha_documento="abc",lote=0,
                    caminho=f"estaduais/DF/leis-complementares/2017/lc-{numero}.md",url="https://example.org/ato")))
        def lote(i):
            return [dict(id=codigo(i),metadata=pg.metadados(t[i],"A",i),content=t[i]["texto"],
                   similarity=1.,versao=("b" if i and outra_versao else "a")*64,total=2)]
        class Local:
            def __init__(self,_):
                self.indices=self.pasta=tmp
                self.manifesto={"vetores_indexados":2}
                self.partes={"A":{"vetores":2}}
            def resolver_resultados(self,pos):
                return [(1.,t[i]) for s,n,i in pos]
        for mod,nome in ((cb,"registrar_uso_vetorial"),(busca,"prefixos_da_norma")):
            self.stack.enter_context(patch.object(mod,nome,getattr(mod,nome)))
        self.stack.enter_context(patch.object(busca,"AcervoNacional",Local))
        self.stack.enter_context(patch.object(busca,"OpenAI"))
        self.stack.enter_context(patch.object(pv,"_emitir"))
        self.stack.enter_context(patch.object(busca,"selecionar_trechos",side_effect=AssertionError("Seleção temática indevida")))
        self.emb=self.stack.enter_context(patch.object(busca,"vetorizar_pergunta",return_value=[1.]+[0.]*1535))
        self.rpc=self.stack.enter_context(patch.object(pg,"rpc",side_effect=[lote(1)] if outra_lei else [lote(0),lote(1)]))
    def ler(self,argumentos):
        return pv._consultar(argumentos["pergunta"],argumentos["ente_da_norma"],[],"geral",
                             argumentos["referencias_artigos"],monotonic()+30,modo="SUPABASE")
    def test_revalidacao_estrita(self):
        self.preparar(ids_reais=True)
        _,lote=list(self.rpc.side_effect)
        base=dict(id_trecho="2"*64,versao="a"*64,escopo="DF",url="https://example.org/ato")
        def consultar(vinculo):
            self.rpc.side_effect=[lote]
            return pv._consultar(OUTRA,"Distrito Federal",[],"geral",
                [dict(norma="lei complementar 321/2017",artigo="12")],
                monotonic()+20,modo="SUPABASE",vinculo_110=vinculo)[1]
        for alteracao in [dict(versao="b"*64),dict(escopo="FEDERAL"),dict(url="https://example.org/outra"),
                          dict(id_trecho="3"*64)]:
            with self.subTest(alteracao=alteracao):
                d=consultar({**base,**alteracao})
                self.assertFalse(d.get("fontes"))
                self.assertFalse(d["backend_96"]["revalidado"])
        d=consultar(base)
        self.assertTrue(d.get("fontes"))
        self.assertTrue(d["backend_96"]["revalidado"])
    def test_exclusao_expressa(self):
        q="No DF, segundo o art. 12 da LC 321/2017, qual a base? Não consulte o acervo vetorial."
        plano=self.v["PlanoGeral62"](destino="geral",consultas=["RPPS"],atualidade=False,
            somente=["consulta_vetorial","consulta_texto"],excluir=[])
        with patch.dict(self.amb,planejador_62=Mock(invoke=Mock(return_value=plano))):
            self.assertEqual(self.v["planejar_geral_62"](q,[],self.cfg)["fontes"],["consulta_texto"])

    def test_filtro_ate_citacao(self):
        d=self.primeiro(OUTRA)
        h=d["messages"][0]
        ai=d["pedido_48"]
        c,=ai.tool_calls
        self.preparar()
        texto,dados=self.ler(c["args"])
        self.emb.assert_called_once()
        self.assertEqual(self.rpc.call_count,2)
        a,b=[x.args[1] for x in self.rpc.call_args_list]
        self.assertEqual(a["filter"]["escopo"],"DF")
        self.assertEqual(b["filter"]["ato"],"Lei Complementar nº 321, de 04/09/2017")
        self.assertEqual(a["query_embedding"],b["query_embedding"])
        self.assertTrue(dados["backend_96"]["artigo_confirmado"])
        self.assertEqual(dados["backend_96"]["selecionados"],1)
        m=ToolMessage(name=c["name"],tool_call_id=c["id"],content=texto,artifact=dados)
        atual=[h,ai,m]
        parecer=self.v["ParecerGeral62"](regime="RPPS",assunto="Custeio e contribuições",completo=True,
                  afirmacoes=[dict(leitura="L1",resposta="O RPPS usa a base ilustrativa.",trecho=FICTICIO)],
                  nova_busca="",pendencia="")
        with patch.dict(self.amb,conferente_62=Mock(invoke=Mock(return_value=parecer))):
            resposta=self.v["pesquisar_geral_62"](atual,[],self.cfg)
        final=self.v["RespostaPrevidenciaria"].model_validate_json(resposta.text).model_dump()
        self.assertIn("«"+FICTICIO+"»",final["resposta"])
        r=dict(status="aprovada",governanca_28={},id=h.id,final=final,
               producao_30=dict(modo="SUPABASE",eventos=[dict(etapa="vetorial",**dados["backend_96"])]))
        auditoria_30.vincular_entrega(r,atual)
        self.assertEqual(r["producao_30"]["vinculos"],[dict(fonte=1,trecho="ex1",citacao_literal=True)])
    def test_fila_completa(self):
        # A Queue e o grafo rodam de fato. No lugar do processo externo, interpretar o JSON
        # recebido pela thread e executar o leitor com RPC, acervo e modelos fictícios.
        import io,json,os
        from unittest.mock import MagicMock
        self.preparar()
        b=self.b
        enviados=[]
        processo=MagicMock()
        processo.poll.return_value=0
        class Entrada(io.StringIO):
            def write(self,linha):
                pedido=json.loads(linha)
                enviados.append(pedido)
                resultado=pv._consultar(**pedido)
                processo.stdout=io.StringIO(json.dumps(dict(resultado=resultado))+"\n")
                return super().write(linha)
        processo.stdin=Entrada()
        plano=self.v["PlanoGeral62"](destino="geral",consultas=["Taxa de administração do RPPS"],
            atualidade=False,somente=["consulta_vetorial"],excluir=[])
        parecer=self.v["ParecerGeral62"](regime="RPPS",assunto="Custeio e contribuições",completo=True,
                  afirmacoes=[dict(leitura="L1",resposta="O RPPS usa a base ilustrativa.",trecho=FICTICIO)],
                  nova_busca="",pendencia="")
        def papel(papel,operacoes,pergunta,contexto,fontes,config):
            acao="publicar" if "publicar" in operacoes else "devolver"
            self.assertIn(acao,operacoes)
            return dict(papel=papel,acao=acao,origem="simulação",reparos=[],entrega="Conferência local.",
                        citacoes=[],itens_publicos=list(contexto.get("itens_publicos",{})) if acao=="publicar" else [])
        b.c["b30f-codigo"]=b.c["b30f-codigo"].replace('ENTRADA_30 = "Painel"','ENTRADA_30 = "Teclado"').replace(
            'MODO_VETORIAL_30 = "FAISS"','MODO_VETORIAL_30 = "SUPABASE"')
        with patch.dict(os.environ,SUPABASE_URL="https://exemplo.supabase.co",
                        SUPABASE_PUBLISHABLE_KEY="sb_publishable_exemplo"), \
             patch.dict(self.amb,planejador_62=Mock(invoke=Mock(return_value=plano)),
                        conferente_62=Mock(invoke=Mock(return_value=parecer))), \
             patch.dict(self.v["obter_decisao_48"].__globals__,decidir_papel_48=papel), \
             patch.object(pv.subprocess,"Popen",return_value=processo), \
             patch("builtins.input",side_effect=[OUTRA,"sair"]):
            b.rodar("b30f-codigo")
            inicio=b.saida.tell()
            b.rodar("b30g-codigo")
            auditoria=b.saida.getvalue()[inicio:]
        self.assertEqual(len(enviados),1,b.saida.getvalue()[-1500:])
        self.assertEqual(enviados[0]["ente"],"Distrito Federal")
        self.assertEqual(enviados[0]["modo"],"SUPABASE")
        self.assertEqual(enviados[0]["refs"],[dict(norma="lei complementar 321/2017",artigo="12")])
        self.assertEqual(self.rpc.call_args.args[1]["filter"]["escopo"],"DF")
        self.assertIn("Vínculo com Supabase · fonte 1 · trecho ex1 · citação literal sim",auditoria)
        self.assertIn("pedidos por concluir · 0",auditoria)

    def test_sem_dispositivo(self):
        self.preparar(com_artigo=False)
        _,d=self.ler(esc.parametros_da_busca(OUTRA,[],"Distrito Federal")[0])
        self.assertFalse(d["fontes"])
        self.assertFalse(d["backend_96"]["artigo_confirmado"])
    def test_versoes_distintas(self):
        self.preparar(outra_versao=True)
        _,d=self.ler(esc.parametros_da_busca(OUTRA,[],"Distrito Federal")[0])
        self.assertFalse(d["fontes"])
        self.assertIn("falha",d["backend_96"]["motivo"])
    def test_outra_lei(self):
        self.preparar(outra_lei=True)
        _,d=self.ler(esc.parametros_da_busca(OUTRA,[],"Distrito Federal")[0])
        self.assertFalse(d["fontes"])
        self.assertFalse(d["backend_96"]["artigo_confirmado"])

if __name__=="__main__":unittest.main()
