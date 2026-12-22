"""Controles da Aula 7. Dados fictícios isolados do atendimento e sem acesso externo."""
from unittest import TestCase
from unittest.mock import patch
from .verificar_material_123 import caso,opinioes,executar
from .verificar_router_112 import entrada,intencao
from ..routing_35 import decidir,Plano35,INSTRUCAO
from ..deliberacao_36 import vincular_documentos,admissivel,origem_local,ente_canonico
from ..consenso_36 import resumo
from ..contexto_35 import conciliar
from ..continuidade_124 import sinal,contexto_router

def caso_df():
    c=caso()
    c["ente"]="Distrito Federal"
    c["escopo_36"]["autorizados"]=["Distrito Federal/DF"]
    for k,f in c["fontes"].items():
        if f["documento"]:
            f.update(ente="",origem="PDF [Distrito Federal] Ato de controle "+k)
        else:f["ente"]="Distrito Federal/DF"
    c["base"]["fontes"]=[f["origem"] for f in c["fontes"].values()]
    e=c["escopo_36"]
    vincular_documentos(c["fontes"],c["ente"],e["autorizados"],e["leituras"])
    return c

def demonstrar_df():
    c=caso_df()
    acordo=opinioes(c)
    acordo[-1]["juizo"]["posicao"]="sustenta"
    return executar(c,acordo),executar(c,opinioes(c))

class Alcance(TestCase):
    def test_formas_do_df(self):
        for nome in ("DF","Distrito Federal","DF/DF","DISTRITO FEDERAL / DF"):
            self.assertEqual(origem_local(f"PDF [{nome}] Ato de controle"),"Distrito Federal/DF")
    def test_formas_rejeitadas(self):
        for nome in ("Brasília","Distrito Federal/GO","DF/SP","Cidade/DF","Ente/ZZ","/SP",""):
            self.assertFalse(ente_canonico(nome))
    def test_cabecalho_real_sem_inferir_conteudo(self):
        for t in ("LC 769/2008, art. 73, p. 24","LC 932/2017, art. 48, p. 18"):
            self.assertEqual(origem_local("PDF [Distrito Federal] "+t),"Distrito Federal/DF")
    def test_acordo_e_oposicao(self):
        a,d=demonstrar_df()
        self.assertEqual(a["documentos_elegiveis"],["F2","F3"])
        self.assertEqual(a["consumo"]["chamadas"],0)
        self.assertTrue(d["houve_debate"] and d["convergiu"])
        self.assertIn("2 elegíveis"," ".join(resumo(d)))
    def test_escopo_multiplo(self):
        for autorizados in [[],["Ente/SP"],["DF","Ente/SP"],["DF",""]]:
            c=caso_df()
            c["escopo_36"]["autorizados"]=autorizados
            self.assertFalse(admissivel(c,c["fontes"]["F2"]))
    def test_origem_errada(self):
        for rotulo in ("[Outro/SP]","[Distrito Federal/GO]","[DF] [Outro/SP]","[???]","[DF"):
            c=caso_df()
            f=c["fontes"]["F3"]
            f["origem"]="PDF "+rotulo+" Lei"
            r=executar(c,opinioes(c))
            self.assertEqual(r["documentos_excluidos"]["F3"],"cabeçalho incompatível")
            self.assertFalse(r["divergencia_material"])
    def test_leitura_de_outro_turno(self):
        c=caso_df()
        c["fontes"]["F3"]["leitura"]="antiga"
        self.assertEqual(executar(c,opinioes(c))["consumo"]["chamadas"],0)
    def test_origem_retida(self):
        c=caso_df()
        c["fontes"]["F3"]["retida_28"]=True
        self.assertFalse(admissivel(c,c["fontes"]["F3"]))
    def test_variacao_gramatical(self):
        c=caso_df()
        js=opinioes(c)[1:]
        js[0]["juizo"]["grupo"]="Servidor ativo"
        js[1]["juizo"]["grupo"]="servidores ativos"
        self.assertTrue(executar(c,js)["divergencia_material"])
    def test_recortes_distintos(self):
        c=caso_df()
        for a,b in (("civil","militar"),("Plano Financeiro","Plano Previdenciário"),("geral","civil"),
                    ("servidor ativo","servidor inativo"),("ativos","ativos civis")):
            js=opinioes(c)[1:]
            js[0]["juizo"]["grupo"]=a
            js[1]["juizo"]["grupo"]=b
            self.assertFalse(executar(c,js)["divergencia_material"])
    def test_sqlite_dois_leitores(self):
        from . import verificar_autonomia_122 as lab
        t=lab.Secoes()
        self.addCleanup(t.doCleanups)
        with patch.object(lab,"simular",return_value=demonstrar_df()[1]):
            t.test_persistencia_36k_e_36_6d()

class Continuidade(TestCase):
    def plano(self,p,tema,alvo=None,recurso="legislacao",**kwargs):
        h=entrada("Quem é o prefeito do DF?" if tema=="titular" else "Consulta local",2)
        h.additional_kwargs["referencia_116"]=dict(ente="Distrito Federal",uf="DF",tema=tema)
        q=entrada(p,3)
        a="pesquisar" if recurso=="legislacao" else "consultar"
        i=intencao(a,recurso,filter_entity=alvo,is_follow_up=True,**kwargs)
        return conciliar(Plano35(intents=[i],pendencia="nenhuma").model_dump(),q,[h,q])
    def test_regime_sem_antecedente(self):
        p,r=self.plano("Qual a norma vigente que determina esse regime previdenciário?","titular","Piracicaba")
        self.assertEqual(decidir(p)["motivo"],"referencia")
        self.assertFalse(r)
    def test_regime_com_antecedente(self):
        p,r=self.plano("Qual norma determina esse regime previdenciário?","regime")
        self.assertEqual(r["ente"],"Distrito Federal")
        self.assertEqual(decidir(p)["status"],"autorizado")
    def test_assunto(self):
        p,r=self.plano("Qual norma trata dessa questão?","segregacao")
        self.assertEqual((r["tema"],r["turno_origem"]),("norma_segregacao",2))
        self.assertEqual(p["intents"][0]["filter_uf"],"DF")
    def test_quantia_sem_lei_herdada(self):
        p,r=self.plano("Qual valor da alíquota da taxa de administração?","norma_segregacao",
                       recurso="declaracao_previdenciaria",filter_law="ato do turno anterior",filter_article="1")
        self.assertEqual(r["uf"],"DF")
        self.assertEqual(decidir(p)["pares"][0]["destino"],"C")
        self.assertIsNone(p["intents"][0]["filter_law"])
        self.assertIsNone(p["intents"][0]["filter_article"])
    def test_lei_expressa(self):
        p,r=self.plano("E qual o teto do art. 2º da lei?","outro",filter_article="2")
        self.assertEqual(p["intents"][0]["filter_article"],"2")
        self.assertEqual(r["uf"],"DF")
    def test_ente_explicito(self):
        p,r=self.plano("E em Outro/SP?","segregacao","Outro",filter_uf="SP")
        self.assertEqual((r["ente"],r["uf"]),("Outro","SP"))
    def test_outra_sessao(self):
        h=entrada("Consulta",1,"outra")
        h.additional_kwargs["referencia_116"]=dict(ente="Distrito Federal",uf="DF",tema="regime")
        q=entrada("Qual norma determina esse regime?",2)
        i=intencao("pesquisar","legislacao",is_follow_up=True)
        p,r=conciliar(Plano35(intents=[i],pendencia="nenhuma").model_dump(),q,[h,q])
        self.assertEqual(p["pendencia"],"referencia")
        self.assertFalse(r)
    def test_fronteiras(self):
        self.assertIn("quantitativo",sinal("Qual valor da alíquota da taxa de administração?"))
        self.assertIn("normativo",sinal("Qual teto previsto em lei?"))
        self.assertIn("comparar",sinal("Compare o DRAA com a lei."))
        self.assertIn("declaracao_previdenciaria",INSTRUCAO)
    def test_janela_sem_apagar(self):
        h=[{"pedido":str(i)} for i in range(24)]
        ref={"ente":"Ente"}
        self.assertEqual(contexto_router(h,"Qual a taxa?",ref),h[-8:])
        self.assertEqual(contexto_router(h,"Quais eram as primeiras perguntas?",ref),h)
        self.assertEqual(len(h),24)


class GrafoLocal(TestCase):
    def test_documento_na_cooperacao_do_bloco36(self):
        """Uma resposta de ferramenta simulada passa pelo coletor real do Bloco 36."""
        import json
        from langchain_core.messages import AIMessage,ToolMessage
        from .verificar_consenso_36 import suporte
        t=suporte.Servico()
        self.addCleanup(t.doCleanups)
        t.setUp()
        app=t.b.m.criar(36)
        self.addCleanup(app.canal_22.pool.shutdown,wait=False)
        q=entrada("Qual norma trata dessa questão?",2)
        pedido=AIMessage(content="",tool_calls=[dict(name="consulta_texto",id="leitura-1",args={"ente_da_norma":"Distrito Federal"})])
        evidencias=[dict(fonte="PDF [Distrito Federal] Documento de controle, p. 2",trecho="Esta passagem foi criada exclusivamente para controle local.")]
        leitura=ToolMessage(content="Documento de controle",name="consulta_texto",tool_call_id="leitura-1",
                            artifact={"evidencias_documentais":evidencias})
        base=AIMessage(content=json.dumps(caso_df()["base"]))
        for alvo,admitida in [("Distrito Federal",True),("DF",True),("Outro/SP",False)]:
            i=intencao("pesquisar","legislacao",filter_entity=alvo)
            p=Plano35(intents=[i],pendencia="nenhuma").model_dump()
            rota=dict(decidir(p),pedido=q.id)
            estado=dict(messages=[q,pedido,leitura],guarda_28=dict(recortes_35=p["intents"],pedido=q.id,router_35=rota))
            c=app.caso_do_turno_19(estado,dict(pedido_48=base,entrada_48=q.id))
            self.assertEqual(admissivel(c,c["fontes"]["F1"]),admitida)


class Inicializacao(TestCase):
    def test_iniciar_antes_de_importar(self):
        import json
        from pathlib import Path
        raiz=Path(__file__).resolve().parents[1]
        for pasta,ids in [(raiz,["b36h-1","b36j","b36k-consenso"]),
                         (raiz/"validacao",["lab36-consenso","lab36-debate","lab36-releitura","lab36-4","lab36-6a","lab36-trilha"])]:
            n=json.loads(next(pasta.glob("*v0_140.ipynb")).read_text(encoding="utf-8"))
            for k in ids:
                s=next("".join(c["source"]) for c in n["cells"] if c["id"]==k+"-codigo")
                with self.subTest(celula=k),self.assertRaisesRegex(RuntimeError,"[Ii]nicialização comum"):
                    exec(s,{"montagem_95":object(),"ATENDIMENTO_V123_PRONTO":True})
    def test_sem_antecedente_sem_intencoes(self):
        p,r=conciliar(dict(intents=[],pendencia="ente"),entrada("Qual norma rege esse regime?",1),[])
        self.assertEqual(p["pendencia"],"referencia")
        self.assertFalse(r)
    def test_sem_atalho_para_operacao_vedada(self):
        i=intencao("excluir","legislacao")
        p,_=conciliar(Plano35(intents=[i],pendencia="nenhuma").model_dump(),entrada("Exclua esse regime",1),[])
        self.assertEqual(decidir(p)["motivo"],"vedada")

