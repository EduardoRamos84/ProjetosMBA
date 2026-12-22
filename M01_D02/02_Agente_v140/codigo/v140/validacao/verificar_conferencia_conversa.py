"""Exemplos artificiais da conferência no Bloco 40. Sem credenciais ou acesso à rede."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from langchain_core.messages import AIMessage, ToolMessage
from v140.autonomia_35 import API, CSV, WEB
from v140.conferencia_conversa import crp_atual, vincular_ressalvas
from v140.historico_conversa import conferir
from v140.normas_conversa import planejar_rubricas, _prova
from v140.custeio_conversa import _quadro
from v140.saida_estruturada import RespostaPrevidenciaria
from .verificar_revisao_conversas import estado, entrada, intencao


class Conferencia(TestCase):
    def setUp(self):
        self.ente = dict(municipio="Vila Exemplo", uf="SP", cnpj="1"*14)
        self.cab = "Vila Exemplo/SP · CNPJ 11.111.111/1111-11\n"
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.catalogo = Path(self.tmp.name)/"ausente.xlsx"

    def consulta(self, tipo, resposta, assunto, regime="RPPS"):
        crp = tipo=="crp"
        pergunta = "Qual a situação do CRP atualmente?" if crp else "Qual o histórico do regime de Vila Exemplo?"
        item = intencao("consultar","documento_administrativo" if crp else "ente_federativo",
                        filter_entity="Vila Exemplo",filter_uf="SP",filter_topic=assunto)
        q = entrada(pergunta,1)
        s = estado(item,[q])
        g = s["guarda_28"]
        g["contexto_116"].update(tema=tipo,cnpj=self.ente["cnpj"])
        q.additional_kwargs["referencia_116"]=deepcopy(g["contexto_116"])
        recurso = "RPPS_CRP" if crp else "RPPS_REGIME_PREVIDENCIARIO"
        fonte = "API CADPREV — https://apicadprev.trabalho.gov.br/"+recurso+"?nr_cnpj_entidade="+self.ente["cnpj"]
        obj = RespostaPrevidenciaria(regime=regime,assunto=assunto,resposta=self.cab+resposta,fontes=[fonte],limitacoes=[])
        c = AIMessage(content="",tool_calls=[dict(name=API,id="leitura",args=dict(ente="Vila Exemplo",uf="SP",tipo_consulta=tipo))])
        m = ToolMessage(content=obj.model_dump_json(),name=API,tool_call_id="leitura",
                        artifact=dict(ente=deepcopy(self.ente),ferramenta=API,tipo_consulta=tipo,fontes=[fonte]))
        s["messages"].extend([c,m])
        return s

    def certificado(self):
        return self.consulta("crp",
            "CRP 90-111 — vigente.\nTipo de emissão: JUDICIAL.\nEmissão: 01/03/2025. Validade até: 30/06/2025.\n"
            "Fonte consultada: API CADPREV (RPPS_CRP).\n"
            "Data de atualização da API CADPREV: 02/02/2025 (última referência registrada no projeto para o CRP).\n"
            "Data de atualização dos dados da API CADPREV: 22/03/2025 (última referência registrada no projeto para o CRP).\n"
            "Data da consulta: 10/04/2025.", "Certificado de Regularidade Previdenciária")

    def test_crp_datas_de_natureza_distinta(self):
        r = crp_atual(self.certificado())
        self.assertIn("situação indicada no CADPREV em 10/04/2025",r.text)
        self.assertIn("02/02/2025",r.text)
        self.assertIn("22/03/2025",r.text)

    def test_crp_datas_divergentes_e_cancelamento(self):
        for a,b in [("30/06/2025","01/04/2025"),("01/03/2025","11/04/2025"),
                    ("JUDICIAL","CANCELADO"),("11.111.111","22.222.222"),("=11111111111111","=11111111111112")]:
            s=self.certificado()
            m=s["messages"][-1]
            m.content=m.text.replace(a,b)
            self.assertIsNone(crp_atual(s),a)

    def test_crp_retorno_ambiguo_ou_vetado(self):
        for chave in ("retida_28","suspenso","conflito","recorte_parcial"):
            s=self.certificado()
            s["messages"][-1].artifact[chave]=True
            self.assertIsNone(crp_atual(s))
        s=self.certificado()
        s["messages"].append(deepcopy(s["messages"][-1]))
        self.assertIsNone(crp_atual(s))

    def serie(self):
        return self.consulta("regime",
            "Registros encontrados: 3. Períodos cadastrados: 2.\n01/01/1980 a 31/12/1999 — RGPS\n"
            "  • LEI nº 1 (01/01/1980) — Criação\n01/01/2000 — sem data final cadastrada — RPPS\n"
            "  • LEI nº 3 (01/01/2002) — Reestruturação\n  • LEI nº 2 (01/01/2000) — Criação\n"
            "Fonte consultada: API CADPREV (RPPS_REGIME_PREVIDENCIARIO).",
            "Histórico do regime previdenciário","RGPS e RPPS")

    def test_historico_completo_na_segunda_conferencia(self):
        ms=self.serie()["messages"]
        c=ms[1].tool_calls[0]
        bruto=ms[2].text
        r=conferir(c,ms)
        self.assertEqual(conferir(c,ms),r)
        self.assertEqual(ms[2].text,bruto)
        self.assertLess(r.resposta.index("nº 2"),r.resposta.index("nº 3"))
        self.assertEqual(r.resposta.count("•"),3)

    def test_historico_extenso_invalido(self):
        for a,b in [("2002","200X"),("encontrados: 3","encontrados: 2"),("01/01/2002","31/02/2002"),
                    ("31/12/1999","10/01/2000"),("=11111111111111","=11111111111112")]:
            ms=self.serie()["messages"]
            ms[2].content=ms[2].text.replace(a,b)
            self.assertIsNone(conferir(ms[1].tool_calls[0],ms))

    def test_api_nao_substitui_recorte_csv(self):
        ms=self.serie()["messages"]
        m=ms[2]
        m.artifact.update(recurso_csv_95="historico",fonte_csv_95="CSV CADPREV — origem ausente")
        self.assertIsNone(conferir(ms[1].tool_calls[0],ms))

    def pesquisa(self):
        frases=["Qual a taxa de administração?","E a alíquota patronal?","E as dos servidores?",
                "Quais normas tratam dessas alíquotas, de todas que eu perguntei?"]
        ms=[entrada(p,i+1) for i,p in enumerate(frases)]
        item=intencao("pesquisar","legislacao",filter_topic="Taxa de administração, patronal e contribuição dos servidores ativos, aposentados e pensionistas",
            filter_entity="Vila Exemplo",filter_uf="SP",filter_group="Ente Federativo; servidores ativos; aposentados; pensionistas",
            filter_plan="Previdenciário e Financeiro",filter_period="2024",is_follow_up=True)
        s=estado(item,ms)
        g=s["guarda_28"]
        g["ancora_37"]["risco"]="regulatorio"
        g["contexto_116"]["periodo"]="2024"
        for m in ms:m.additional_kwargs["referencia_116"]=deepcopy(g["contexto_116"])
        return s

    def test_preservar_recortes_e_lacunas(self):
        s=self.pesquisa()
        chamadas=set()
        for j in range(6):
            r=planejar_rubricas(s,self.catalogo)
            c=r.tool_calls[0]
            grupo=r.response_metadata["rubrica_40"]
            self.assertIn("2024",str(c["args"]))
            self.assertIn("Previdenciário e Financeiro",str(c["args"]))
            if grupo.endswith("servidores"):self.assertIn("pensionistas",str(c["args"]))
            chamadas.add((c["name"],grupo))
            s["messages"] += [r, ToolMessage(content="Sem documento",name=c["name"],tool_call_id=c["id"],artifact={"sem_evidencia":True})]
        f=planejar_rubricas(s,self.catalogo)
        self.assertEqual(len(chamadas),6)
        self.assertEqual(f.text.count("pendente de confirmação"),3)
        self.assertEqual(RespostaPrevidenciaria.model_validate_json(f.text).fontes,[])

    def test_nao_ignorar_filtros_incompativeis(self):
        for campo,valor in [("filter_period","2023"),("filter_plan","Indefinido"),("filter_group","militares"),("filter_article","1")]:
            s=self.pesquisa()
            s["guarda_28"]["recortes_35"][0][campo]=valor
            self.assertIsNone(planejar_rubricas(s,self.catalogo))

    def test_web_artigo_divergente(self):
        trecho="Art. 20. A taxa de administração possui percentual definido na tabela."
        e=dict(url="https://exemplo.invalid/ato",titulo="Ato",trecho=trecho,artigo="2")
        m=ToolMessage(content=trecho,name=WEB,tool_call_id="a",artifact=dict(documentos=[e],evidencias=[e]))
        self.assertIsNone(_prova(m,"taxa de administração"))

    def test_grupos_conjuntos_e_divergencia(self):
        p="  Alíquota patronal total: 18,00% (Ente Federativo - Total)\n  Componente — Ente Federativo: 17,00%\n  Componente — Taxa de Administração: 1,00%\n  Segurados Ativos: 7,00%\n"
        t="Plano Financeiro\n"+p+"  Aposentados: 8,00%\n  Pensionistas: 9,00%\nPlano Previdenciário\n"+p+"  Aposentados e Pensionistas: 6,00%"
        self.assertEqual(_quadro(t,"Todas")["Previdenciário"]["Pensionistas"],{6})
        self.assertIsNone(_quadro(t.replace("18,00%","17,00%"),"Todas"))
        self.assertIsNone(_quadro(t+"\n  Aposentados: 1,00%","Todas"))

    def test_ressalva_vinculada_e_referencia_sem_prova(self):
        q=entrada("Qual lei trata da segregação de massa de Vila Exemplo?",1)
        item=intencao("pesquisar","legislacao",filter_entity="Vila Exemplo",filter_uf="SP",filter_topic="segregação")
        s=estado(item,[q])
        s["guarda_28"]["contexto_116"]["tema"]="norma_segregacao"
        origem="CSV CADPREV — campo de segregação"
        texto="Segregação de massa declarada para o exercício consultado."
        r=RespostaPrevidenciaria(assunto="Organização, gestão e fiscalização",regime="RPPS",resposta=texto,fontes=[origem],limitacoes=[])
        m=ToolMessage(name=CSV,tool_call_id="csv",content=r.model_dump_json(),
                      artifact=dict(consulta_curta="segregacao",ente=self.ente,fontes=[origem]))
        s["messages"].append(m)
        dado=dict(leitura="csv",origem=origem,papel="cadastro",texto=texto,ente="Vila Exemplo/SP")
        s["resultado_19"]=dict(task_id=q.id,caso=dict(task_id=q.id,pergunta=q.text,ente=dado["ente"],fontes={"F5":dado}))
        def verificar(aviso):
            obj=r.model_copy(update={"limitacoes":[aviso]})
            return vincular_ressalvas(s,AIMessage(content=obj.model_dump_json()),lambda f,t:{f+".1":t})
        aviso="Composição dos grupos, o trecho F5.1 não informa esses dados."
        resultado=verificar(aviso)
        self.assertNotIn("F5.1",resultado.text)
        self.assertIn("não informa",resultado.text)
        self.assertIsNone(verificar(aviso.replace("F5.1","F5.3")))
        self.assertIsNone(verificar(aviso.replace("não informa","comprova")))
        dado["leitura"]="outra"
        self.assertIsNone(verificar(aviso))
