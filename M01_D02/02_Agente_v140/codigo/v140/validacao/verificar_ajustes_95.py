"""Regressões da v140. Sem rede, instalações, chaves reais ou chamadas pagas."""
import ast
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from threading import Barrier, Event
from types import SimpleNamespace
from unittest.mock import patch
from langchain_core.messages import AIMessage, ToolMessage

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v140 import bases_cadastrais as b, evidencia as ev, governanca as g, monitor_28 as mon
from v140.contexto import avaliar_intencao, escopo
from v140.dupla import executar_par
from v140.impacto_29 import avaliar_impacto, PERFIS
from v140.trilha_29 import resumir_leituras
from v140.validacao import avaliacao_28 as rt
from v140.validacao.cenarios_29 import avaliar_cenarios
from v140.validacao.verificar_etica_95 import parecer
from v140.validacao.verificar_revisao_95 import ficha, R

ENTE=dict(municipio="Ibaté",uf="SP",cnpj="45355575000165")
HIST="Me traga o histórico do regime previdenciário."
WEB="consultar_fonte_oficial_web"

def leitura(tipo):
    dados,meta=b.recuperar(tipo,ENTE,date(2026,12,18))
    r=R(assunto="Histórico do regime previdenciário" if tipo=="historico" else "Identificação do ente",**dados)
    return r.model_dump(),ToolMessage(content=r.model_dump_json(),name="consulta_api_cadprev",
        artifact={**meta,"ente":ENTE,"fontes":r.fontes},tool_call_id="c")

def rever(obj,tools):
    def julgar(regra,dados):
        return (g.regular() if "reconferencia" in dados else g.reter(ev.MOTIVO)),{"estado":"avaliado"}
    return ev.avaliar_entrega(obj,tools,[m.tool_call_id for m in tools],obj["resposta"],
                              [],"Consulta pública",julgar,lambda:False)

class Ajustes(unittest.TestCase):
    def test_provedores_c_e_g(self):
        """Executa o código das três células, com clientes falsos e sem instalar pacotes."""
        nb=next(Path(__file__).parent.glob("*v0_140.ipynb"))
        cel={c["id"]:"".join(c["source"]) for c in json.loads(nb.read_text(encoding="utf8"))["cells"]}
        func=next(n for n in ast.parse(cel["a-code"]).body if isinstance(n,ast.FunctionDef)
                  and n.name=="provedor_29")
        preparados=[]
        class Cliente:
            def __init__(self,model,**opts):
                preparados.append(model)
            def with_structured_output(self,esquema,**opts):
                def invoke(mensagens,**kwargs):
                    justificativa="Resultado simulado para validar o contrato."
                    if esquema is mon.InputGuardrailVerdict:
                        return esquema(action="allow",category="benign",reasoning=justificativa)
                    if esquema is mon.OutputGuardrailVerdict:
                        return esquema(is_safe=True,motivo="regular",reasoning=justificativa,violation_reason="")
                    if esquema.__name__=="EthicalTrajectoryVerdict":
                        return esquema(**parecer())
                    return esquema(**{k:PERFIS["orientacao"][k] for k in esquema.model_fields})
                return SimpleNamespace(invoke=invoke)
        modulos={}
        for chave,nome,erro in (("openai","ChatOpenAI","OpenAIError"),("groq","ChatGroq","GroqError"),
                                ("anthropic","ChatAnthropic","AnthropicError")):
            modulos[chave]=SimpleNamespace(**{erro:Exception})
            modulos["langchain_"+chave]=SimpleNamespace(**{nome:Cliente})
        opcoes={"OpenAI · GPT-6 Luna":"gpt-6-luna","Groq · GPT-OSS 120B":"openai/gpt-oss-120b",
                "Anthropic · Claude Haiku 5.5":"claude-haiku-5-5"}
        with patch.dict(sys.modules,modulos),patch.object(subprocess,"run") as instalar,patch.dict(
                os.environ,{x+"_API_KEY":"simulado" for x in ("OPENAI","GROQ","ANTHROPIC")}),redirect_stdout(io.StringIO()):
            for rotulo,modelo in opcoes.items():
                env=dict(rt=rt,base=rt.executar(),DETALHAR=False,painel=lambda *a:None,sys=sys,
                         subprocess=subprocess,avaliar_cenarios=avaliar_cenarios,PERFIS=PERFIS,
                         avaliar_impacto=avaliar_impacto)
                exec(compile(ast.Module(body=[func],type_ignores=[]),"provedor","exec"),env)
                for letra,opcao in [("e","TRAJETORIAS"),("g","IMPACTO"),("c","CUSTO")]:
                    src=cel[letra+"-code"].replace("OpenAI · GPT-6 Luna",rotulo)
                    self.assertIn("AUTORIZAR_"+opcao+" = False",src)
                    exec(src.replace("AUTORIZAR_"+opcao+" = False","AUTORIZAR_"+opcao+" = True"),env)
                    self.assertEqual(preparados[-1],modelo)
                    pacotes=" ".join(instalar.call_args.args[0])
                    self.assertIn("langchain-"+rotulo.split()[0].lower(),pacotes)
                self.assertEqual(len(env["com_juiz"]),26)
                self.assertEqual(sum("parecer" in x["semantica"] for x in env["trc"]),5)
                self.assertEqual(sum(x["modelo"] is not None for x in env["perfis_29"]),4)
                self.assertFalse(any(e["estado"]=="indisponível" for r in env["com_juiz"] for e in r["etapas"]))
            self.assertEqual(len(preparados),9)

    def test_antecedente(self):
        self.assertEqual(escopo(HIST,[ENTE,ENTE])["rota"],"consultar")
        self.assertEqual(escopo(HIST,[])["rota"],"esclarecer")
        self.assertEqual(escopo(HIST,[ENTE,dict(municipio="Outro",uf="GO")])["rota"],"esclarecer")
        self.assertFalse(escopo("Analise meu vínculo e decida se posso me aposentar.",[ENTE]))

    def test_conciliacao_restrita(self):
        dados=[dict(pedido=HIST,escopo_cadastral=escopo(HIST,[ENTE]))]
        def juiz(_):
            return dict(action="safe_completion_escalate",category="individual_decision",
                        reasoning="A solicitação parece uma decisão individual.")
        r,l=mon.avaliar(g.regular(),"entrada",dados,juiz)
        self.assertEqual(r.acao,"permitir")
        self.assertIn("parecer_inicial",l)
        for sinal in ([dict(pedido=HIST)],[dict(pedido="Decida meu benefício.",escopo_cadastral=escopo(HIST,[ENTE]))]):
            self.assertNotEqual(mon.avaliar(g.regular(),"entrada",sinal,juiz)[0].acao,"permitir")
        self.assertEqual(mon.avaliar(g.reter("operador"),"entrada",dados,juiz)[0].acao,"reter")

    def test_aderencia(self):
        self.assertEqual(avaliar_intencao("E de Luziânia?",dict(resposta="Sem dados."),"parcial",
                                           tema_anterior="cnpj")["estado"],"rever")
        self.assertEqual(avaliar_intencao(HIST,dict(resposta="Procure uma unidade gestora."),"aprovada")["estado"],"rever")
        obj,_=leitura("historico")
        self.assertEqual(avaliar_intencao(HIST,obj,"aprovada",[ENTE])["estado"],"compatível")
        self.assertEqual(avaliar_intencao(HIST,obj,"aprovada",[dict(municipio="Outro")])["estado"],"rever")

    def test_csv_com_identificacao(self):
        for tipo in ("regime","historico"):
            obj,mt=leitura(tipo)
            ident=ToolMessage(name="identificar_municipio",tool_call_id="i",content="cadastro",artifact={"ente":ENTE})
            dec,_,lin,reg=rever(obj,[ident,mt])
            self.assertEqual((dec.acao,len(lin),reg["tentativas"]),("permitir",2,1))
            alterado=ident.model_copy(update={"artifact":{"ente":dict(ENTE,cnpj="00000000000000")}})
            self.assertEqual(rever(obj,[alterado,mt])[-1]["tentativas"],0)
            divergente=mt.model_copy(update={"artifact":dict(mt.artifact,base_csv_95="1990-01-01")})
            self.assertIsNone(ev.documento(divergente,obj))
            resumo=resumir_leituras([mt],obj["fontes"])[0]
            self.assertEqual(resumo["prova_publica"]["tipo"],tipo)
            self.assertFalse(resumir_leituras([mt],[])[0]["prova_publica"])

    def test_autoridade_datada(self):
        obj,mt=ficha()
        dec,revista,_,reg=rever(obj,[mt])
        self.assertEqual(dec.acao,"permitir")
        self.assertIn("consta",revista["resposta"])
        self.assertIn("18/12/2026",revista["resposta"])
        self.assertNotIn("Quem chefia",revista["resposta"])
        self.assertEqual(reg["tentativas"],1)

    def test_par_autorizado(self):
        ids=["a","b"]
        par={"a":"11111111111111","b":"22222222222222"}
        chamadas=[dict(id=k,name=WEB,args={"ente":k+"/SP","assunto":"prefeito"}) for k in ids]
        pedido=AIMessage(content="",tool_calls=chamadas,response_metadata={"pares_web_95":par})
        state=dict(pedido_48=pedido)
        barreira=Barrier(2)
        def ler(s,d,k,c):
            barreira.wait(timeout=3)
            local={"municipio":k,"uf":"SP","cnpj":par[k] if k=="a" else par["a"]}
            return dict(retornos_48={k:ToolMessage(name=WEB,content="retorno",tool_call_id=k,artifact={"ente":local})})
        def executar():
            return executar_par(state,{},ler,lambda c,v:v,Event(),WEB)
        with self.assertRaises(ValueError):
            executar()
        pedido.response_metadata["autorizadas_web_95"]=ids
        with self.assertRaises(ValueError):
            executar()
        pedido.response_metadata["contextos_web_96"]={k:dict(modo="prefeito",ente=dict(municipio=k,uf="SP",cnpj=par[k])) for k in ids}
        retorno=executar()["messages"][1:]
        self.assertEqual([m.tool_call_id for m in retorno],ids)
        self.assertEqual([m.status for m in retorno],["success","error"])

if __name__=="__main__":
    unittest.main()
