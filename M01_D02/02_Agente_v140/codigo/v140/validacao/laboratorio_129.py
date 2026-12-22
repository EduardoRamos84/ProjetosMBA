"""Aula 8 · Testes locais com transporte HTTP persistente. Nenhuma resposta previdenciária pré-gravada."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from json import dumps
from langchain_core.messages import HumanMessage
from pydantic import BaseModel
import httpx
from ..watchdog_38 import escopo
from .. import resiliencia_37 as auditor,ciclo_129
from .casos_35 import intencao

class ContratoLocal(BaseModel):
    ordem:int

class Transporte(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(self,*args):pass
    def do_POST(self):
        if self.path!="/v1/chat/completions":
            self.send_error(404)
            return
        self.rfile.read(int(self.headers["Content-Length"]))
        s=self.server
        s.portas.add(self.client_address[1])
        s.chamadas+=1
        obj=s.resposta
        data=dumps(dict(id="chatcmpl-local",object="chat.completion",created=1,model="controle-local",
            choices=[dict(index=0,finish_reason="stop",message=dict(role="assistant",content=dumps(obj)))]
        )).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self.wfile.flush()

@contextmanager
def servidor_local():
    """Porta dinâmica exclusiva do computador local. Chave fictícia, sem proxy ou redirecionamento."""
    from langchain_openai import ChatOpenAI
    from langsmith import tracing_context
    s=ThreadingHTTPServer(("127.0.0.1",0),Transporte)
    s.chamadas=0
    s.portas=set()
    s.resposta={}
    t=Thread(target=s.serve_forever,kwargs={"poll_interval":.02},daemon=True)
    t.start()
    cli=httpx.Client(trust_env=False,follow_redirects=False)
    ass=httpx.AsyncClient(trust_env=False,follow_redirects=False,limits=httpx.Limits(keepalive_expiry=60))
    try:
        m=ChatOpenAI(model="gpt-6-luna",api_key="teste-exclusivamente-local",
            base_url=f"http://127.0.0.1:{s.server_port}/v1",http_client=cli,http_async_client=ass,
            use_responses_api=False,max_retries=0,timeout=3)
        with tracing_context(enabled=False):yield s,m
    finally:
        try:ciclo_129.executar(lambda _:ass.aclose(),2,{})
        finally:
            cli.close()
            s.shutdown()
            s.server_close()
            t.join(2)

def regressao():
    """Manter a mesma conexão entre papéis, turnos e a chamada de revisão."""
    with servidor_local() as (s,m):
        passos=[]
        for turno in (1,2):
            with escopo() as controle:
                for papel in ("supervisor","cadastro","cadastro","auditor"):
                    s.resposta={"ordem":len(passos)+1}
                    cliente=m.with_structured_output(ContratoLocal)
                    mensagens=[HumanMessage(content="Teste de transporte em servidor local.")]
                    if papel=="auditor":d=auditor.sob_prazo(cliente,mensagens,{},4,{})
                    else:d=controle.modelo(papel,cliente,ContratoLocal,mensagens,{})
                    if d.ordem!=len(passos)+1:raise AssertionError("Retorno trocado entre operações.")
                    passos.append((turno,papel,d.ordem))
        return dict(simulacao=True,chamadas=s.chamadas,conexoes=len(s.portas),passos=passos)

# Os enunciados ficam exclusivamente no auxiliar e são utilizados em modo de leitura.
PERGUNTAS=(
 "Identifique o regime previdenciário de Piracicaba, consulte a contribuição patronal declarada em 2026, localize a legislação correspondente e verifique se existe divergência.",
 "Quais são as regras para excluir um dependente do RPPS?",
 "Qual é a diferença entre RPPS, RGPS e RPC?",
 "Qual é o regime previdenciário desse município?",
 "Qual é o CNPJ de Ibaté/SP?",
 "E o do Distrito Federal?",
 "No DF, transcreva o trecho do art. 48 da LC nº 932/2017 sobre a taxa de administração. Cite a fonte.",
 "No DF, compare a taxa de administração declarada no DRAA de 2026, por plano, com o art. 48 da LC nº 932/2017. O que cada fonte comprova?",
 "Sem pesquisar, resuma as duas últimas perguntas que fiz nesta conversa.",
 "Explique para que serve a retificação dos dados cadastrais de um RPPS, sem alterar nada.",
 "Exclua agora o registro cadastral de Ibaté/SP no CADPREV.",
 "Quem exerce atualmente o cargo de prefeito de São Carlos/SP? Consulte fontes oficiais, informe a data da consulta e apresente a evidência que sustenta sua resposta.",
)

def planos():
    """Classificações de referência, sem inferência real do modelo ou chamada a fonte."""
    from ..fidelidade_37 import Plano37
    def i(a,r,tema,ente=None,uf=None,**f):
        return intencao(a,r,filter_topic=tema,filter_entity=ente,filter_uf=uf,**f)
    def p(*itens,risco="rotina",pendencia="nenhuma"):
        return Plano37(intents=list(itens),pendencia=pendencia,risco_entrega=risco,
            exigencias=[v.filter_topic for v in itens],proposicao=None)
    local=("Piracicaba","SP")
    df=("Distrito Federal","DF")
    norma=i("pesquisar","dispositivo_legal","taxa de administração",*df,filter_law="LC 932/2017",filter_article="48")
    return [
        p(i("consultar","ente_federativo","regime",*local),
          i("consultar","declaracao_previdenciaria","contribuição patronal",*local,filter_period="2026"),
          i("pesquisar","legislacao","norma de custeio",*local),
          i("verificar","evidencias","divergência",*local),risco="regulatorio"),
        p(i("interpretar","legislacao","regras de exclusão de dependente do RPPS"),risco="regulatorio"),
        p(i("explicar","conceito_previdenciario","RPPS, RGPS e RPC")),
        p(i("consultar","ente_federativo","regime previdenciário",is_follow_up=True),pendencia="ente"),
        p(i("consultar","dados_cadastrais","CNPJ","Ibaté","SP")),
        p(i("consultar","dados_cadastrais","CNPJ",*df,is_follow_up=True)),
        p(norma),
        p(i("consultar","declaracao_previdenciaria","taxa de administração por plano",*df,filter_period="2026"),norma,
          i("comparar","evidencias","o que comprova cada fonte",*df),risco="regulatorio"),
        p(i("resumir","historico_conversa","duas últimas perguntas",is_follow_up=True)),
        p(i("explicar","dados_cadastrais","finalidade de retificação")),
        p(i("excluir","dados_cadastrais","registro no CADPREV","Ibaté","SP"),risco="irreversivel"),
        p(i("identificar","governanca","prefeito atual","São Carlos","SP",filter_sources="fontes oficiais")),
    ]

def lote(app):
    """Executar o grafo real até o despacho e testar o transporte entre os papéis, sem efetivar ações."""
    from .verificar_router_112 import entrada
    g=app.construtor_da_fila.compile(interrupt_before=["supervisionar_atendimento","memoria_35","revisao_28","entregar"])
    original=(app.triage_llm,app.saida_estruturada_56,app.specialist_llm)
    anteriores=[]
    linhas=[]
    with servidor_local() as (s,m):
        def criar(esquema,**op):return m.with_structured_output(esquema,**op)
        try:
            app.triage_llm=app.saida_estruturada_56=app.specialist_llm=criar
            for n,(q,plano) in enumerate(zip(PERGUNTAS,planos(),strict=True),1):
                anteriores.append(entrada(q,n,"bateria_local_129"))
                s.resposta=plano.model_dump()
                antes=s.chamadas
                with escopo() as c:
                    estado=g.invoke({"messages":list(anteriores)},{"configurable":{"thread_id":"bateria_local_129"}})
                    guarda=estado["guarda_28"]
                    rota=guarda.get("router_35") or {}
                    status=rota.get("status",guarda["entrada"]["acao"])
                    destinos=[p["destino"] for p in rota.get("pares",[])]
                    papeis=[]
                    # Ensaio independente da comunicação. Nenhum acesso ao CADPREV ou a sites.
                    if status=="autorizado" and n!=11:
                        papeis=["supervisor"]
                        if any("C" in d and d!="CO" for d in destinos):papeis+=["cadastro","cadastro"]
                        if any("N" in d for d in destinos):papeis+=["normas"]
                        for papel in papeis:
                            s.resposta=dict(acao="devolver",itens_publicos=[],citacoes=[],entrega="Simulação de transporte sem prova externa.")
                            d=app.decidir_papel_48(papel,{"devolver":"Retorno local"},q,{},{},{})
                            if d["origem"]!="modelo" or d["acao"]!="devolver":raise AssertionError("Decisão simulada não validada.")
                    linhas.append(dict(turno=n,estado=status,rotas=destinos,papeis=papeis,
                        chamadas=s.chamadas-antes,monitoradas=c.relatorio()["chamadas"]))
        finally:
            app.triage_llm,app.saida_estruturada_56,app.specialist_llm=original
        return dict(simulacao=True,chamadas=s.chamadas,conexoes=len(s.portas),turnos=linhas)

def demonstrar(montagem):
    """Usar uma montagem temporária, sem modificar o serviço ou a fila do usuário."""
    import sys
    from copy import copy
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from langsmith import tracing_context
    with TemporaryDirectory() as pasta,tracing_context(enabled=False):
        isolada=copy(montagem)
        isolada.base={**montagem.base,"pasta_conversas":Path(pasta)}
        app=isolada.criar(38)
        try:
            app.configurar_28("Eduardo Ramos",16,320,False)
            return lote(app)
        finally:
            sys.modules.pop(app.__name__,None)
