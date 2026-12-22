"""Bloco 40 · Casos locais, sem credenciais, sem bancos pessoais e sem provedores."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from pydantic import ValidationError
from v140.autonomia_35 import API, VET, WEB, LEI
from v140.custeio_conversa import escopo as selecionar
from v140.fidelidade_37 import Plano37
from v140.historico_conversa import conferir, periodos
from v140.normas_conversa import planejar_rubricas, sem_catalogo
from v140.provas_138 import regime_literal
from v140.revisao_triagem import esclarecer
from v140.saida_estruturada import RespostaPrevidenciaria
from v140.watchdog_38 import escopo, extrair
from .casos_35 import decidir, intencao
from .verificar_custeio_conversa import caso
from .verificar_router_112 import entrada


class Triagem(TestCase):
    def setUp(self):
        self.plano = Plano37(intents=[intencao("consultar","ente_federativo")], pendencia="nenhuma",
                             risco_entrega="rotina", exigencias=["Requisito de ensaio"], proposicao=None)
        self.erro = self.plano.model_dump()
        self.erro["intents"][0]["tipo_calculo"] = "outro"
        self.erro["intents"][0]["filter_entity"] = "CONTEUDO_PRIVADO"
        self.modelo = Mock(spec=["invoke"])

    def chamar(self, respostas, revisao=True, papel="router"):
        self.modelo.invoke.side_effect = respostas
        return extrair(papel, self.modelo, Plano37, [SystemMessage(content="Instrução inicial")], {},
                       revisao=revisao)

    def test_corrigir_sem_expor(self):
        with escopo() as w:
            self.assertEqual(self.chamar([self.erro, self.plano]), self.plano)
            self.assertEqual(w.relatorio()["recuperacoes"], 1)
            self.assertEqual(w.eventos[0]["validacao_40"], [
                dict(campo="intents.0.tipo_calculo", tipo="value_error")])
            self.assertNotIn("CONTEUDO_PRIVADO", str(w.eventos)+str(self.modelo.mock_calls))
            self.assertIn("tipo_calculo", self.modelo.invoke.call_args.args[0][0].text)

    def test_duas_invalidas_encerram(self):
        with escopo() as w, self.assertRaises(ValidationError):
            self.chamar([self.erro, self.erro, self.plano])
        self.assertEqual(len(w.eventos), 2)

    def test_limites_obrigatorios(self):
        for op in ({"extras":0}, {"tentativas":1}):
            with escopo(op) as w, self.assertRaises(ValidationError):
                self.chamar([self.erro, self.plano])
            self.assertEqual(len(w.eventos), 1)

    def test_sem_reparo_de_outro_papel(self):
        for revisao,papel in ((False,"router"), (True,"normas")):
            with escopo() as w, self.assertRaises(ValidationError):
                self.chamar([self.erro, self.plano], revisao, papel)
            self.assertEqual(len(w.eventos), 1)

    def test_matriz_apos_nova_classificacao(self):
        bloqueada = self.plano.model_copy(update={"intents":[intencao("excluir","dados_cadastrais")]})
        with escopo():
            p = self.chamar([self.erro, bloqueada])
        self.assertEqual(decidir(p.model_dump(include={"intents","pendencia"}))["status"], "bloqueado")

    def test_operacao_vedada_nao_gera_nova_tentativa(self):
        self.erro["intents"][0]["action"] = "alterar"
        with escopo() as w, self.assertRaises(ValidationError):
            self.chamar([self.erro, self.plano])
        self.assertEqual(len(w.eventos),1)

    def test_esclarecer_ou_bloquear(self):
        q = "E as dos servidores?"
        self.assertIn("pensionistas", esclarecer(q,"ambiguidade","padrão"))
        self.assertEqual(esclarecer(q,"vedada","veto"),"veto")


def estado(item, perguntas):
    q = perguntas[-1]
    plano = dict(intents=[item.model_dump()], pendencia="nenhuma")
    guarda = dict(pedido=q.id, entrada={"acao":"permitir"}, recortes_35=plano["intents"],
                  router_35=dict(decidir(plano), pedido=q.id), ancora_37=dict(pedido=q.id, risco="rotina"),
                  contexto_116=dict(ente="Vila Exemplo", uf="SP"))
    return dict(messages=perguntas, guarda_28=guarda)


class Cadastro(TestCase):
    def setUp(self):
        self.ente = dict(municipio="Vila Exemplo",uf="SP",cnpj="1"*14)
        self.fonte = "API CADPREV — https://apicadprev.trabalho.gov.br/RPPS_REGIME_PREVIDENCIARIO?nr_cnpj_entidade="+"1"*14
        self.detalhe = ("Registros encontrados: 3. Períodos cadastrados: 2.\n"
            "01/01/1980 a 31/12/1999 — RGPS\n  • LEI nº 1 (01/01/1980) — Criação\n"
            "01/01/2000 — sem data final cadastrada — RPPS\n"
            "  • LEI nº 3 (01/01/2002) — Reestruturação\n  • LEI nº 2 (01/01/2000) — Criação")
        obj = RespostaPrevidenciaria(regime="RPPS", assunto="Histórico do regime previdenciário",
            resposta=("O regime de Vila Exemplo/SP é RPPS.\nRPPS desde 01/01/2000, sem data final cadastrada.\n"
                      "Fonte consultada: API CADPREV (RPPS_REGIME_PREVIDENCIARIO)."), fontes=[self.fonte],limitacoes=[])
        self.p = AIMessage(content="",tool_calls=[dict(id="a",name=API,args=dict(
            tipo_consulta="regime",ente="Vila Exemplo",uf="SP"))])
        self.c = self.p.tool_calls[0]
        self.m = ToolMessage(content=obj.model_dump_json(),tool_call_id="a",name=API,
            artifact=dict(ente=self.ente, ferramenta=API,consulta_curta="regime",fontes=[self.fonte],
                          historico_regime=self.detalhe))

    def test_incluir_periodos_e_ordenar_atos(self):
        r = conferir(self.c,[self.p,self.m])
        self.assertEqual(r.regime,"RGPS e RPPS")
        self.assertLess(r.resposta.index("LEI nº 2"), r.resposta.index("LEI nº 3"))
        self.assertEqual(r.resposta.count("•"), 3)
        self.assertNotIn("Períodos cadastrados",self.m.text)

    def test_recusar_id_sem_vinculo_ou_repetido(self):
        for ms in ([self.m],[self.p,self.m,self.m],[self.p,self.p,self.m],[self.p]):
            self.assertIsNone(conferir(self.c,ms))

    def test_recusar_cnpj_uf_veto_e_conflito(self):
        for atualizacao in (dict(ente={**self.ente,"cnpj":"2"*14}),dict(ente={**self.ente,"uf":"PR"}),
                dict(erro=True),dict(retida_28=True),dict(opcoes=["A","B"]),dict(fontes=[]),
                dict(historico_regime=self.detalhe.replace("RPPS","RGPS"))):
            m = deepcopy(self.m)
            m.artifact.update(atualizacao)
            self.assertIsNone(conferir(self.c,[self.p,m]))

    def test_recusar_cortes_datas_e_sobreposicao(self):
        for ruim in (self.detalhe.replace("encontrados: 3","encontrados: 4"),
                     self.detalhe.replace("cadastrados: 2","cadastrados: 3"),
                     self.detalhe.replace("31/12/1999","01/02/2000"),
                     self.detalhe.replace("31/12/1999","31/02/1999")):
            self.assertIsNone(periodos(ruim))

    def test_regime_sem_uf_exige_identificacao(self):
        i=intencao("consultar","ente_federativo",filter_entity="Vila Exemplo",filter_topic="regime cadastrado").model_dump()
        q=entrada("Qual regime de Vila Exemplo?",1)
        s=estado(intencao("consultar","ente_federativo",filter_entity="Vila Exemplo",filter_topic="regime cadastrado"),[q])
        s["messages"].extend([self.p,self.m])
        self.assertIsNone(regime_literal(s,i,rotina=True))
        t=AIMessage(content="",tool_calls=[dict(name="identificar_municipio", id="i",
                                                args=dict(municipio="Vila Exemplo",uf=""))])
        r=ToolMessage(content="Identificação",name="identificar_municipio",tool_call_id="i",
                      artifact=dict(ente=self.ente))
        s["messages"][1:1]=[t,r]
        self.assertIn("RPPS",regime_literal(s,i,rotina=True).text)
        r.artifact["opcoes"]=["Vila Exemplo/PR"]
        self.assertIsNone(regime_literal(s,i,rotina=True))

    def test_rotina_financeira(self):
        s=caso()
        g=s["guarda_28"]
        g["recortes_35"][0]["resource"]=g["router_35"]["pares"][0]["resource"]="dados_financeiros"
        g["contexto_116"]["recurso"]="dados_financeiros"
        self.assertEqual(selecionar(s).grupo,"Ente")
        g["ancora_37"]=dict(pedido=g["pedido"],risco="financeiro")
        self.assertIsNone(selecionar(s))


class Normas(TestCase):
    def setUp(self):
        tema = "taxa de administração, contribuição patronal e alíquotas dos servidores"
        item = intencao("pesquisar","legislacao",filter_topic=tema,filter_entity="Vila Exemplo",
                        filter_uf="SP", is_follow_up=True)
        ms=[entrada(q,j+1) for j,q in enumerate(["O que diz o art. 888 da lei anterior?",
             "Qual a taxa de administração?", "E a alíquota patronal?", "E as dos servidores?",
             "Quais normas tratam dessas alíquotas, de todas que eu perguntei?"])]
        ms[1].additional_kwargs["referencia_116"]=dict(ente="Vila Exemplo",uf="SP")
        self.s=estado(item,ms)
        self.s["guarda_28"]["ancora_37"]["risco"]="regulatorio"
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.catalogo=Path(temp.name)/"Catalogo.xlsx"

    def proxima(self):
        return planejar_rubricas(self.s,self.catalogo)

    def ler(self, n, positivo=False):
        for j in range(n):
            p=self.proxima()
            self.assertEqual(len(p.tool_calls),1)
            c=p.tool_calls[0]
            self.assertNotIn("888",str(c["args"]))
            conteudo, a = "Sem texto disponível", dict(sem_evidencia=True)
            if positivo and not j:
                url="https://exemplo.invalid/ensaio"
                ref="local, trecho 1"
                conteudo=(ref+"\nDocumento de origem: "+url+"\nNorma: Ato de ensaio\n"
                          "Art. 5º A taxa de administração será limitada ao percentual definido na tabela.")
                a=dict(fontes={ref:url})
            m=ToolMessage(content=conteudo,name=c["name"],tool_call_id=c["id"],artifact=a)
            self.s["messages"].extend([p,m])

    def test_nao_herdar_artigo_e_expor_lacunas(self):
        self.ler(6)
        r=self.proxima()
        self.assertFalse(r.tool_calls)
        self.assertEqual(r.text.count("pendente de confirmação"),3)
        self.assertTrue(r.response_metadata["catalogo_ausente_40"])
        self.assertEqual([m.tool_calls[0]["name"] for m in self.s["messages"] if isinstance(m,AIMessage)],
                         [VET]*3+[WEB]*3)
        self.assertNotIn("/tmp",str(sem_catalogo()))

    def test_trecho_somente_na_rubrica_com_prova(self):
        self.ler(5,True)
        obj=RespostaPrevidenciaria.model_validate_json(self.proxima().text)
        self.assertEqual(len(obj.fontes),1)
        self.assertIn("Art. 5º",obj.resposta)
        self.assertEqual(obj.resposta.count("pendente de confirmação"),2)

    def test_acervo_opcional_quando_disponivel(self):
        self.catalogo.write_bytes(b"ensaio de presenca")
        self.ler(3)
        self.assertEqual(self.proxima().tool_calls[0]["name"],LEI)

    def test_preservar_filtro_e_outra_sessao(self):
        g=self.s["guarda_28"]
        i=g["recortes_35"][0]
        for k in ("filter_sources","filter_law","filter_period","filter_article"):
            i[k]="restrição"
            self.assertIsNone(self.proxima())
            i[k]=None
        self.s["messages"][2].additional_kwargs["fila_26"]["conversa"]="outra"
        self.assertIsNone(self.proxima())

    def test_nao_contornar_veto(self):
        self.ler(1)
        self.s["messages"][-1].artifact["retida_28"]=True
        self.assertIsNone(self.proxima())
