"""Retomada do ente no Bloco 40. Dados fictícios, sem ler conversas privadas nem usar a rede."""
from unittest import TestCase
from unittest.mock import patch
from langchain_core.messages import AIMessage, ToolMessage
from v140.contexto_35 import conciliar
from v140.routing_35 import decidir
from .casos_35 import intencao
from .verificar_router_112 import entrada
from . import verificar_abertura_110 as abertura
from compartilhado.ferramentas.identificacao_municipio import identificar_municipio as cadastro


def consulta(nome="Bom Jesus", uf="PI", n=1):
    q = entrada(f"Qual o regime de {nome}/{uf}?", n)
    ente = dict(municipio=nome, uf=uf, codigo_ibge=1000000 + n, cnpj=str(n) * 14)
    t = ToolMessage(content="Leitura simulada", name="consulta_api_cadprev",
                    tool_call_id=q.id, artifact=dict(ente=ente))
    return [q, t, AIMessage(content="Consulta encerrada.")]


def historico(n=2):
    q = entrada("Qual era o ente federativo que estávamos analisando?", n)
    q.additional_kwargs["referencia_116"] = dict(recurso="historico_conversa", origem="pergunta")
    return [q, AIMessage(content="Resposta sobre o histórico, sem ficha cadastral.")]


def preparar(passado, n=3, texto="E qual é o CNPJ desse ente?", conversa="teste",
             pendencia="referencia", **filtros):
    q = entrada(texto, n, conversa)
    msgs = [*passado, q]
    i = intencao("identificar", "ente_federativo", filter_topic="CNPJ", **filtros)
    p, ref = conciliar(dict(intents=[i.model_dump()], pendencia=pendencia), q, msgs)
    q.additional_kwargs["referencia_116"] = ref
    g = dict(pedido=q.id, contexto_116=ref, recortes_35=p["intents"],
             router_35=dict(decidir(p), pedido=q.id))
    return dict(messages=msgs, guarda_28=g)


class Retomada(TestCase):
    def alvo(self, estado):
        return cadastro.ente_retomado(estado["messages"])

    def esclarecer(self, estado):
        self.assertEqual(estado["guarda_28"]["router_35"]["status"], "esclarecer")
        self.assertFalse(self.alvo(estado))

    def test_troca_de_ente_e_homonimos(self):
        for nome, uf in [("Bom Jesus", "RS"), ("Ibaté", "SP"), ("Luziânia", "GO")]:
            with self.subTest(nome=nome, uf=uf):
                s = preparar(consulta() + consulta(nome, uf, 2) + historico(3), 4)
                self.assertEqual(self.alvo(s), dict(municipio=nome, uf=uf))

    def test_nao_usa_o_texto_da_resposta(self):
        h = historico(1)
        h[-1].content = "Analisamos Bom Jesus/PI."
        self.esclarecer(preparar(h, 2))
        self.esclarecer(preparar([], 1, texto="Qual o CNPJ desta cidade?"))

    def test_isolamento_e_lacunas(self):
        h = consulta() + historico()
        self.esclarecer(preparar(h, conversa="outra"))
        self.assertFalse(self.alvo(preparar(h, n=5)))

    def test_novo_alvo_explicito(self):
        s = preparar(consulta() + historico(), texto="E o CNPJ de Ibaté/SP?",
                     filter_entity="Ibaté", filter_uf="SP", is_follow_up=True, pendencia="nenhuma")
        self.assertEqual(s["guarda_28"]["contexto_116"]["ente"], "Ibaté")
        self.assertFalse(self.alvo(s))

    def test_filtros_conflitantes(self):
        for filtro in [dict(filter_uf="RS"), dict(filter_entity="Bom Jesus/RS"),
                       dict(filter_entity="Ibaté"), dict(filter_cnpj="2"*14)]:
            with self.subTest(filtro=filtro):
                self.esclarecer(preparar(consulta() + historico(), **filtro))

    def test_ambiguidade_ou_novo_ente_sem_confirmacao(self):
        self.esclarecer(preparar(consulta() + [consulta("Ibaté", "SP")[1]] + historico()))
        for ref in [dict(multiplo=True), dict(candidato="São José", origem="novo_ente")]:
            h = consulta() + historico()
            h[-2].additional_kwargs["referencia_116"] = ref
            self.esclarecer(preparar(h))
        h = consulta() + consulta("São José", "SC", 2)
        h[-2].artifact = dict(opcoes=[dict(uf="SC"), dict(uf="SP")])
        self.esclarecer(preparar(h))

    def test_cadastro_retido_ou_invalido(self):
        for marca in ("retida_28", "sem_evidencia", "so_pista"):
            h = consulta() + historico()
            h[1].artifact[marca] = True
            self.assertFalse(self.alvo(preparar(h)))

    def test_nome_uf_do_usuario_sem_cadastro_anterior(self):
        q = entrada("Qual a legislação de Ibaté/SP?", 1)
        q.additional_kwargs["referencia_116"] = dict(ente="Ibaté", uf="SP", origem="pergunta")
        h = [q, AIMessage(content="Sem consulta cadastral.")] + historico()
        self.assertEqual(self.alvo(preparar(h)), dict(municipio="Ibaté", uf="SP"))
        q.content = "Qual a legislação?"
        self.assertFalse(self.alvo(preparar(h)))

    def test_repetir_apos_esclarecimento(self):
        s = preparar(consulta() + historico())
        h = s["messages"] + [AIMessage(content="Informe o ente e a UF.")]
        self.assertEqual(self.alvo(preparar(h, 4)), dict(municipio="Bom Jesus", uf="PI"))

    def test_uf_so_quando_comprovada(self):
        msgs = preparar(consulta() + historico())["messages"]
        with patch.object(cadastro, "buscar_municipios", return_value=([], "simulada")) as buscar:
            cadastro.resolver_ente("Bom Jesus", "PI", msgs)
            buscar.assert_called_with("Bom Jesus", "PI")
            cadastro.resolver_ente("Bom Jesus", "RS", msgs)
            buscar.assert_called_with("Bom Jesus", "")
            cadastro.resolver_ente("Bom Jesus", "PI", msgs[-1:])
            buscar.assert_called_with("Bom Jesus", "")


class Planejamento(TestCase):
    def setUp(self):
        b = abertura.Abertura()
        self.addCleanup(b.doCleanups)
        b.setUp()
        self.app = b.m.criar(40)
        self.app.configurar_28("Eduardo Ramos", 16, 320, False)
        self.cfg = {"configurable": {"thread_id": "teste"}}

    def test_pedido_de_cnpj_preserva_o_historico(self):
        for nome, uf in [("Distrito Federal", "DF"), ("Bom Jesus", "RS"), ("Ibaté", "SP")]:
            with self.subTest(nome=nome, uf=uf):
                s = preparar(consulta(nome, uf) + historico())
                original = s["messages"][-2]
                p = self.app.preparar_consulta_48(s, self.cfg)["pedido_48"]
                self.assertEqual(len(p.tool_calls), 1)
                self.assertEqual(p.tool_calls[0]["name"], "identificar_municipio")
                self.assertEqual(p.tool_calls[0]["args"], dict(municipio=nome, uf=uf))
                self.assertFalse(p.response_metadata[self.app.MARCA18].get("identidade_final"))
                self.assertIs(original, s["messages"][-2])
                self.assertEqual(original.response_metadata, {})

    def test_respeita_o_router_e_a_restricao_de_fontes(self):
        s = preparar(consulta() + historico())
        s["guarda_28"]["router_35"]["status"] = "bloqueado"
        self.assertIs(self.app.escopo_da_consulta_48(s), s["messages"])
        s = preparar(consulta() + historico(), texto="Qual o CNPJ desse ente? Não consulte a internet.")
        self.assertIs(self.app.escopo_da_consulta_48(s), s["messages"])

    def test_resultado_vem_da_nova_consulta(self):
        s = preparar(consulta() + historico())
        pedido = self.app.preparar_consulta_48(s, self.cfg)["pedido_48"]
        dados = [dict(municipio="Bom Jesus", uf="PI", codigo_ibge=1000001)]
        for falha in (False, True):
            with self.subTest(indisponivel=falha), \
                    patch.object(cadastro, "buscar_municipios", return_value=(dados, "ibge.local")), \
                    patch.object(cadastro, "consultar_cnpj_ente_siconfi") as ler:
                if falha:
                    ler.side_effect = OSError("Serviço indisponível no ensaio")
                else:
                    ler.return_value = dict(cnpj="2"*14, fontes=["siconfi.local"])
                res, artefato = cadastro.resolver_ente("Bom Jesus", "PI", s["messages"])
                retorno = ToolMessage(content=res.model_dump_json(), name="identificar_municipio",
                                      tool_call_id=pedido.tool_calls[0]["id"], artifact=artefato)
                resultado = self.app.continuar18([*s["messages"], pedido, retorno])
                ler.assert_called_once_with(1000001)
                self.assertNotIn("11.111.111/1111-11", resultado.text)
                self.assertIn("Serviço indisponível" if falha else "22.222.222/2222-22", resultado.text)
