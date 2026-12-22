"""Orçamento de uma proposição. Custos estimados pelo operador, sem tabela externa."""
from math import isfinite
from time import perf_counter
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables.config import merge_configs

def limites(rodadas=5,chamadas=15,usd=0,tarifas=None,criterio="presenca"):
    # Chamadores antigos continuam aceitos. Os formulários da v140 escolhem suficiência.
    if criterio not in ("presenca","suficiencia"):
        raise ValueError("Escolha o critério de presença ou de suficiência.")
    if type(rodadas)!=int or not 1<=rodadas<=5 or type(chamadas)!=int or not 0<=chamadas<=15:
        raise ValueError("Escolha 1 a 5 rodadas e 0 a 15 chamadas por proposição.")
    def numero(x):
        return type(x) in (int,float) and isfinite(x) and x>=0
    if tarifas is None: tarifas={}
    if not numero(usd) or not isinstance(tarifas,dict):
        raise ValueError("Confira o orçamento e as tarifas.")
    for papel,precos in tarifas.items():
        if (papel not in ("demais","normativo") or not isinstance(precos,(tuple,list)) or len(precos)!=2
            or not all(numero(x) and x>0 for x in precos)):
            raise ValueError("Use pares positivos [entrada, saída] em USD por milhão de tokens.")
    if usd and set(tarifas)!={"demais","normativo"}:
        raise ValueError("Para limitar por estimativa em USD, informe as tarifas de demais e normativo.")
    return dict(rodadas=rodadas,chamadas=chamadas,usd=usd,tarifas=tarifas,criterio=criterio)

class Consumo(BaseCallbackHandler):
    """Um contador por invocação. Não persiste mensagens nem dados de credenciais."""
    def __init__(self):
        self.entrada=self.saida=self.total=None
    def on_llm_end(self,response,**kwargs):
        g=response.generations
        msg=getattr(g[0][0],"message",None) if g and g[0] else None
        uso=getattr(msg,"usage_metadata",None) or (response.llm_output or {}).get("token_usage") or {}
        self.entrada=uso.get("input_tokens",uso.get("prompt_tokens"))
        self.saida=uso.get("output_tokens",uso.get("completion_tokens"))
        self.total=uso.get("total_tokens")
        if self.total is None and None not in (self.entrada,self.saida):
            self.total=self.entrada+self.saida

class OrcamentoEsgotado(Exception):
    pass

class Medidor:
    def __init__(self,opcoes=None):
        self.opcoes=limites(**(opcoes or {}))
        self.registros=[]
        self.motivo=""
    def autorizar(self,n):
        if len(self.registros)+n>self.opcoes["chamadas"]:
            self.motivo="limite de chamadas insuficiente para a rodada completa"
        if self.opcoes["usd"]:
            custos=[x["usd_estimado"] for x in self.registros]
            if None in custos:self.motivo="consumo indisponível para conferir o orçamento"
            elif sum(custos)>=self.opcoes["usd"]:self.motivo="limiar de custo estimado alcançado"
        if self.motivo:raise OrcamentoEsgotado(self.motivo)
    def invocar(self,fabrica,esquema,entrada,config,papel,grupo,modelo,rodada):
        self.autorizar(1)
        contador=Consumo()
        cfg=merge_configs(config or {},dict(callbacks=[contador]))
        cfg["run_name"]=f"consenso_36.{papel}.r{rodada}"
        job=fabrica(esquema)
        inicio=perf_counter()
        r=dict(agente=papel,modelo=modelo,rodada=rodada,estado="falha",usd_estimado=None)
        try:
            dado=esquema.model_validate(job.invoke(entrada,config=cfg))
            r["estado"]="recebida"
            return dado
        finally:
            r.update(entrada=contador.entrada,saida=contador.saida,tokens=contador.total,ms=round((perf_counter()-inicio)*1000,2))
            tarifa=self.opcoes["tarifas"].get(grupo)
            if tarifa and None not in (contador.entrada,contador.saida):
                r["usd_estimado"]=(contador.entrada*tarifa[0]+contador.saida*tarifa[1])/1_000_000
            self.registros.append(r)
    def relatorio(self):
        custos=[x["usd_estimado"] for x in self.registros]
        tokens=[x["tokens"] for x in self.registros]
        return dict(limites=self.opcoes,motivo=self.motivo,chamadas=len(tokens),medicoes=list(self.registros),
                    tokens=sum(tokens) if None not in tokens else None,
                    usd_estimado=sum(custos) if None not in custos else None)
