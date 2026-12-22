"""Escolha de modelo por responsabilidade e medições locais sem texto de usuários."""
from contextlib import contextmanager
from contextvars import ContextVar
from time import perf_counter
import os
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableLambda, RunnableConfig

LUNA="OpenAI · GPT-6 Luna"
TERRA="OpenAI · GPT-6.1 Terra"
GROQ="Groq · GPT-OSS 120B"
HAIKU="Anthropic · Claude Haiku 5.5"
SONNET="Anthropic · Claude Sonnet 5.5"
NEON="Google · Gemini 4 Neon"
CARBON="Google · Gemini 4 Carbon"
OPCOES={
    LUNA:("gpt-6-luna","OPENAI_API_KEY"),
    TERRA:("gpt-6.1-terra","OPENAI_API_KEY"),
    GROQ:("openai/gpt-oss-120b","GROQ_API_KEY"),
    HAIKU:("claude-haiku-5-5","ANTHROPIC_API_KEY"),
    SONNET:("claude-sonnet-5-5","ANTHROPIC_API_KEY"),
    NEON:("gemini-4-neon","GEMINI_API_KEY"),
    CARBON:("gemini-4-carbon","GEMINI_API_KEY"),
}
ESTADO=ContextVar("atendimento_30", default=None)

@contextmanager
def turno(modo,modelos):
    from langsmith import tracing_context
    if modo not in ("FAISS","SUPABASE","HIBRIDO"):
        raise ValueError("Confira a seleção de base.")
    token=ESTADO.set(dict(modo=modo,modelos=modelos.copy(),eventos=[]))
    try:
        # Traçados externos exigem uma política própria de sanitização e autorização.
        with tracing_context(enabled=False):
            yield
    finally:
        ESTADO.reset(token)

def resumo():
    atual=ESTADO.get()
    if atual is None:
        return {"modo":"FAISS","modelos":{},"eventos":[]}
    return {**atual,"eventos":list(atual["eventos"])}

def evento(etapa,**dados):
    atual=ESTADO.get()
    if atual is not None:
        atual["eventos"].append(dict(etapa=etapa,**dados))

class Medidas(BaseCallbackHandler):
    """Recebe apenas os contadores da chamada. Ausência de uso informado permanece nula."""
    def __init__(self):
        self.uso={}
    def on_llm_end(self,response,**kwargs):
        msg=getattr(response.generations[0][0],"message",None)
        self.uso=getattr(msg,"usage_metadata",None) or {}

def _gemini(modelo,esquema,mensagens,medidas):
    from google import genai
    sistema="\n".join(m.text for m in mensagens if m.type=="system")
    entrada="\n".join(m.text for m in mensagens if m.type!="system")
    with genai.Client(api_key=os.environ["GEMINI_API_KEY"]) as cliente:
        r=cliente.interactions.create(model=modelo,store=False,system_instruction=sistema,input=entrada,
            response_format={"type":"text","mime_type":"application/json","schema":esquema.model_json_schema()})
    uso=getattr(r,"usage",None)
    medidas.uso=dict(input_tokens=getattr(uso,"total_input_tokens",None),
                     output_tokens=getattr(uso,"total_output_tokens",None),
                     total_tokens=getattr(uso,"total_tokens",None))
    return esquema.model_validate_json(r.output_text)

def vincular(opcao,esquema):
    modelo,_=OPCOES[opcao]
    if opcao in (TERRA,LUNA):
        from langchain_openai import ChatOpenAI
        llm=ChatOpenAI(model=modelo,use_responses_api=opcao==TERRA,store=False,max_retries=1,
                       reasoning_effort="medium" if opcao==TERRA else "none")
        return llm.with_structured_output(esquema,method="json_schema")
    if opcao==GROQ:
        from langchain_groq import ChatGroq
        return ChatGroq(model=modelo,temperature=0,max_retries=1).with_structured_output(
            esquema,method="function_calling")
    if opcao in (HAIKU,SONNET):
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=modelo,max_tokens=8192,max_retries=1).with_structured_output(
            esquema,method="json_schema" if opcao==SONNET else "function_calling")
    raise ValueError("Modelo sem adaptador.")

def configurar(principal,triagem,normativo,carregar):
    if triagem not in (LUNA,GROQ,HAIKU,NEON) or normativo not in (TERRA,LUNA,GROQ,SONNET,CARBON):
        raise ValueError("Modelo não disponível para esse papel.")
    def fabrica(opcao,papel):
        modelo,secret=OPCOES[opcao]
        def contrato(esquema):
            def chamar(mensagens,config:RunnableConfig):
                from langchain_core.runnables.config import merge_configs
                carregar(secret)
                medidas=Medidas()
                inicio=perf_counter()
                sucesso=False
                try:
                    if opcao in (NEON,CARBON) and principal in (NEON,CARBON):
                        from langchain_google_genai import ChatGoogleGenerativeAI
                        cliente=ChatGoogleGenerativeAI(model=modelo,google_api_key=os.environ[secret],
                            max_retries=1).with_structured_output(esquema,method="json_schema")
                        obj=cliente.invoke(mensagens,config=merge_configs(config,{"callbacks":[medidas]}))
                    elif opcao in (NEON,CARBON):
                        obj=_gemini(modelo,esquema,mensagens,medidas)
                    else:
                        cliente=vincular(opcao,esquema)
                        obj=cliente.invoke(mensagens,config=merge_configs(config,{"callbacks":[medidas]}))
                    if obj is None:
                        raise ValueError("O modelo não produziu a estrutura esperada.")
                    valor=esquema.model_validate(obj)
                    sucesso=True
                    return valor
                finally:
                    evento(papel,modelo=modelo,contrato=esquema.__name__,sucesso=sucesso,
                           ms=round(1000*(perf_counter()-inicio)),**{k:medidas.uso.get(k) for k in
                              ("input_tokens","output_tokens","total_tokens")})
            return RunnableLambda(chamar)
        return contrato
    return (fabrica(triagem,"triagem"),fabrica(normativo,"normativo"),
            dict(triagem=OPCOES[triagem][0],normativo=OPCOES[normativo][0],demais=OPCOES[principal][0]))

def conferir_secrets(triagem,normativo,modo,carregar):
    for secret in dict.fromkeys(OPCOES[o][1] for o in (triagem,normativo)):
        carregar(secret)
    if modo in ("SUPABASE","HIBRIDO"):
        for k in ("SUPABASE_URL","SUPABASE_PUBLISHABLE_KEY"):
            carregar(k)
        from .vetores_30 import credenciais
        credenciais()
    elif modo!="FAISS":
        raise ValueError("Base desconhecida.")
