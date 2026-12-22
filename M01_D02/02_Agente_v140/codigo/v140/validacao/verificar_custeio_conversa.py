"""Bloco 40. Casos sintéticos, sem credenciais, tráfego externo ou arquivos pessoais."""
from copy import deepcopy
from decimal import Decimal
from unittest import TestCase
from langchain_core.messages import AIMessage, ToolMessage
from v140.contexto_35 import conciliar
from v140.custeio_conversa import (API, CSV, ARQUIVOS, PORTAL, REFERENCIA, COMPONENTES,
    RespostaPrevidenciaria, apresentar_planos, escopo, solicitar, extrato, recuperar, ler_resposta)
from .casos_35 import intencao, decidir
from .verificar_router_112 import entrada
from .verificar_memoria_ente import consulta
from . import verificar_abertura_110 as abertura


def caso(texto="E a contribuição patronal em 2024?", passado=None, numero=2,
         tema="contribuição patronal", ano="2024", conversa="teste", **filtros):
    q = entrada(texto, numero, conversa)
    msgs = [*(consulta() if passado is None else passado), q]
    i = intencao("consultar", "declaracao_previdenciaria", filter_topic=tema,
                 filter_period=ano, is_follow_up=True, **filtros)
    p, ref = conciliar(dict(intents=[i.model_dump()], pendencia="nenhuma"), q, msgs)
    q.additional_kwargs["referencia_116"] = ref
    g = dict(pedido=q.id, contexto_116=ref, recortes_35=p["intents"],
             entrada=dict(acao="permitir"), router_35=dict(decidir(p), pedido=q.id))
    return dict(messages=msgs, guarda_28=g)


def pendente(rejeitada=False):
    obj = RespostaPrevidenciaria(
        regime="A esclarecer", fontes=[],
        assunto="Fontes e limites de aplicação" if rejeitada else "Identificação do ente",
        resposta=("Não consegui comprovar a resposta com as fontes desta consulta."
                  if rejeitada else "Qual é o nome do ente e a UF para esta consulta?"),
        limitacoes=(["Fonte sem identificação conferível no cadastro, nos PDFs ou nos trechos do índice."]
                    if rejeitada else []))
    return AIMessage(content=obj.model_dump_json())


def ativos():
    h = caso()["messages"] + [pendente()]
    return caso("E a dos servidores ativos?", h, 3, tema="contribuição dos ativos",
                filter_group="servidores ativos")


def ler(s, dupla=False):
    rec = escopo(s)
    p = solicitar(s)
    ente = s["messages"][1].artifact["ente"]
    valores = (17, 16, 1) if rec.grupo == "Ente" else (7,)
    planos = {nome: {k: {Decimal(v)} for k, v in zip(COMPONENTES[rec.grupo], valores)}
              for nome in ("Financeiro", "Previdenciário")}
    s["messages"].append(p)
    if dupla:
        p.tool_calls[0]["args"]["fonte_draa"] = "comparar"
        p.tool_calls.append(dict(name=CSV, id="csv", args=rec.filtros(), type="tool_call"))
    for c in p.tool_calls:
        api = c["name"] == API
        nome = rec.nome + "/" + rec.uf
        a = dict(ente=ente.copy(), ferramenta=c["name"], categoria=rec.grupo, exercicio=rec.ano)
        if api:
            nome += " · CNPJ " + rec.cnpj
            origem = ("API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?"
                      f"nr_cnpj_entidade={rec.cnpj}&dt_exercicio={rec.ano}")
            a.update(tipo_consulta="draa", origem_draa="API CADPREV",
                     fonte_draa=c["args"]["fonte_draa"])
        else:
            origem = f"CSV CADPREV — {ARQUIVOS[0]} — referência {REFERENCIA:%d/%m/%Y} — {PORTAL}"
            a.update(arquivos_csv=[ARQUIVOS[0]])
        tipo = "consultado" if api else "do DRAA"
        linhas = [nome, f"Exercício {tipo}: {rec.ano}. Categoria: {rec.grupo}.",
                  "Envio selecionado: 2024-04-19 10:30:00 (Documentos Digitalizados).",
                  *apresentar_planos(planos, rec.grupo)]
        a["fontes"] = [origem]
        obj = RespostaPrevidenciaria(regime="RPPS", assunto="Custeio e contribuições",
            resposta="\n".join(linhas), fontes=[origem], limitacoes=[])
        m = ToolMessage(name=c["name"], content=obj.model_dump_json(), tool_call_id=c["id"], artifact=a)
        s["messages"].append(m)
    return s


class Conversa(TestCase):
    def test_duas_categorias_e_turno_parcial(self):
        for s, grupo in [(caso(), "Ente"), (ativos(), "Ativos")]:
            c, = solicitar(s).tool_calls
            self.assertEqual(c["name"], API)
            self.assertEqual(c["args"]["categoria"], grupo)
            self.assertEqual(c["args"]["exercicio"], 2024)
            self.assertEqual(c["args"]["ente"], "Bom Jesus")

    def test_ano_novo_e_ano_incompativel(self):
        s = caso("E a contribuição patronal em 2025?", ano="2025")
        self.assertEqual(escopo(s).ano, 2025)
        self.assertIsNone(escopo(caso("E a contribuição patronal em 2025?")))
        self.assertIsNone(escopo(caso("E a patronal em 2024 e 2025?")))
        s = ativos()
        s["messages"][-3].additional_kwargs["referencia_116"]["periodo"] = "2020"
        self.assertIsNone(escopo(s))

    def test_ente_em_outra_uf_e_outra_conversa(self):
        h = consulta() + consulta("Bom Jesus", "RS", 2)
        self.assertEqual(escopo(caso(passado=h, numero=3)).uf, "RS")
        self.assertIsNone(solicitar(caso(conversa="outra")))
        self.assertIsNone(solicitar(caso(passado=[])))
        self.assertIsNone(solicitar(caso(passado=consulta() + [consulta(uf="RS")[1]])))

    def test_limites_da_rota(self):
        for t in ["E a patronal suplementar em 2024?", "E a patronal e a dos ativos em 2024?",
                  "E a patronal em 2024 segundo a lei?", "E a patronal em 2024 sem API?",
                  "E a patronal em 2024 do plano financeiro?", "E a patronal em 2024 de outro ente?"]:
            with self.subTest(pergunta=t):
                self.assertIsNone(solicitar(caso(t)))
        for f in [dict(filter_sources="CSV"), dict(filter_group="ativos"),
                  dict(filter_plan="Financeiro"), dict(filter_law="Lei local")]:
            # Conferir o filtro efetivamente autorizado, após a conciliação do contexto.
            s = caso()
            s["guarda_28"]["recortes_35"][0].update(f)
            self.assertIsNone(solicitar(s))

    def test_autorizacoes(self):
        for k, v in [("entrada", dict(acao="reter")), ("destino_humano", "revisao"),
                     ("ancora_37", dict(pedido="teste_2", risco="regulatorio")),
                     ("router_35", dict(status="bloqueado")), ("bloqueio", True)]:
            s = caso()
            s["guarda_28"][k] = v
            self.assertIsNone(solicitar(s))
        self.assertIsNone(solicitar(dict(caso(), correcao_21=dict(ativa=True))))

    def test_uma_leitura_sem_repetir(self):
        s = caso()
        p = solicitar(s, pendente())
        self.assertEqual(len(p.tool_calls), 1)
        self.assertIsNone(solicitar(s, p))
        s["messages"].append(p)
        self.assertIsNone(solicitar(s, pendente()))
        self.assertIsNone(solicitar(ler(caso()), pendente()))

    def test_fonte_sem_quadro(self):
        s = ler(caso())
        m = s["messages"][-1]
        obj = ler_resposta(m.text)
        obj.resposta = "Sem quadro de custeio recuperado na API para este exercício."
        m.content = obj.model_dump_json()
        self.assertIsNone(recuperar(s, pendente(True)))
        self.assertIsNone(solicitar(s, pendente()))

    def test_diagnostico_sem_prosa_e_sem_parametros(self):
        from v140.custeio_conversa import diagnostico_local
        for ref, nome in [("F8", "F8"), ("https://example.invalid/?x=privado", "rótulo livre")]:
            m = pendente(True)
            m.response_metadata["diagnostico_referencia"] = dict(
                referencia_rejeitada=ref, referencias_propostas=["F1", ref], resposta_original="privado")
            d = diagnostico_local(m)
            self.assertEqual((d["rotulo"], d["posicao"]), (nome, 2))
            self.assertNotIn("privado", str(d))
            self.assertEqual(len(d["sha256"]), 64)

    def test_sem_dados_do_turno_nao_reconstruir(self):
        self.assertIsNone(recuperar(ativos(), pendente(True)))
        self.assertIsNone(extrato(caso(passado=ler(caso())["messages"], numero=3)))

    def test_composicao_confere_por_plano(self):
        s = ler(caso())
        self.assertEqual(extrato(s).text.count("17,00%"), 2)
        m = s["messages"][-1]
        m.content = m.text.replace("16,00%", "15,00%", 1)
        self.assertIsNone(extrato(s))

    def test_referencia_invalida_e_duas_leituras(self):
        s = ler(ativos(), True)
        r = recuperar(s, pendente(True))
        o = ler_resposta(r.text)
        self.assertEqual(len(o.fontes), 2)
        self.assertEqual(o.resposta.count("7,00%"), 2)
        self.assertNotIn("Não consegui", o.resposta)
        self.assertIn("Vigência jurídica", o.limitacoes[0])
        self.assertIsNone(recuperar(s, r))

    def test_fontes_divergentes_e_incompletas(self):
        s = ler(ativos(), True)
        csv = s["messages"].pop()
        self.assertIsNone(extrato(s))
        csv.content = csv.text.replace("7,00%", "9,00%", 1)
        s["messages"].append(csv)
        self.assertIsNone(recuperar(s, pendente(True)))

    def test_leituras_sem_correspondencia(self):
        base = ler(ativos())
        for chave, valor in [("categoria", "Ente"), ("exercicio", 2023), ("fontes", []),
                             ("retida_28", True), ("quadro_api", {}), ("sem_evidencia", True)]:
            s = deepcopy(base)
            s["messages"][-1].artifact[chave] = valor
            self.assertIsNone(extrato(s))
        for trecho, novo in [("7,00%", "109,00%"), ("Plano Financeiro", "Plano Previdenciário"),
                             ("apicadprev.trabalho.gov.br", "example.invalid")]:
            s = deepcopy(base)
            m = s["messages"][-1]
            m.content = m.text.replace(trecho, novo)
            self.assertIsNone(extrato(s))
        base["messages"][-1].tool_call_id = "outra_leitura"
        self.assertIsNone(extrato(base))

    def test_preservar_conflito_e_revisao(self):
        for chave in ("conflitos", "arbitragem", "human_escalation_required", "revisao"):
            s = ler(ativos())
            s["resultado_19"] = dict(task_id=s["guarda_28"]["pedido"],
                caso=dict(base=ler_resposta(pendente(True).text).model_dump()), **{chave: True})
            self.assertIsNone(recuperar(s, pendente(True)))


class Integracao(TestCase):
    def test_supervisor_e_conferencia(self):
        b = abertura.Abertura()
        self.addCleanup(b.doCleanups)
        b.setUp()
        app = b.m.criar(40)
        app.configurar_28("Eduardo Ramos", 16, 320, False)
        cfg = {"configurable": {"thread_id": "teste"}}
        s = caso()
        plano = app.preparar_consulta_48(s, cfg)
        self.assertEqual(plano["pedido_48"].tool_calls[0]["args"]["categoria"], "Ente")
        s.update(plano, pedido_48=pendente())
        retomada = app.preparar_consulta_48(s, cfg)
        self.assertEqual(len(retomada["pedido_48"].tool_calls), 1)
        s = ler(ativos(), True)
        msg = pendente(True)
        from v140.custeio_conversa import diagnostico_local
        msg.response_metadata["diagnostico_referencia"] = dict(
            referencia_rejeitada="F8", referencias_propostas=["F1", "F8"])
        msg.response_metadata["referencia_recusada"] = diagnostico_local(msg)
        a = app.auditoria_do_turno_21(s)
        a["inicial"] = ler_resposta(msg.text).model_dump()
        s.update(candidata_21=msg, auditoria_21=a)
        controle = app.conferir_resposta_21(s)
        self.assertEqual(controle.goto, "entregar")
        s.update(controle.update)
        r = app.entregar_21(s)["auditoria_21"]
        self.assertEqual(r["status"], "aprovada")
        self.assertEqual(len(r["custeio_40"]["leituras"]), 2)
        self.assertEqual(r["referencia_recusada_40"]["rotulo"], "F8")
        self.assertEqual(r["final"]["resposta"].count("7,00%"), 2)
