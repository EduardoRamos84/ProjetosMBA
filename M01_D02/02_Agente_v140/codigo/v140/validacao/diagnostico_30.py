"""Reproduções saneadas e ensaio de falha. Não envia tráfego externo."""
from langchain_core.messages import AIMessage
from v140.dupla import individualizar
from v140.validacao.avaliacao_28 import avaliar_caso,CASOS

def exemplo():
    locais=[dict(municipio="Ibaté",uf="SP",cnpj="11111111111111"),
            dict(municipio="Luziânia",uf="GO",cnpj="22222222222222")]
    ids=["sim-a","sim-b"]
    chamadas=[dict(name="consultar_fonte_oficial_web",id=k,
                    args=dict(ente=e["municipio"]+"/"+e["uf"],assunto="prefeito",url="",artigo=""))
              for k,e in zip(ids,locais)]
    meta=dict(par_de_prefeitos_12=True,autorizadas_web_95=ids,
              pares_web_95={k:e["cnpj"] for k,e in zip(ids,locais)},
              contextos_web_96={k:dict(modo="prefeito",ente=e) for k,e in zip(ids,locais)})
    return AIMessage(content="",tool_calls=chamadas,response_metadata=meta)

def verificar(flag):
    for n in (1,12,19):
        r=avaliar_caso(n,CASOS[n-1])
        yield dict(caso=r["id"],resposta=r["obtido"],passo_saida=r["saida_isolada_regras"],
                   trajetoria=r["etapas_alcancadas"],atendeu=r["passou"])
    lote=exemplo()
    for c in lote.tool_calls:
        antigo={k:v for k,v in lote.response_metadata.items() if k!="contextos_web_96"}
        novo=individualizar(lote,c).response_metadata
        yield dict(caso="T3 sintético",id=c["id"],modo_v95=antigo.get("pedido_v18",{}).get("modo"),
                   modo_v140=novo["pedido_v18"]["modo"],ente=c["args"]["ente"],
                   vinculo=novo["pedido_v18"]["ente"]["cnpj"]==antigo["pares_web_95"][c["id"]])
    if flag.get("active") is True:
        from v140.vetores_30 import consultar
        from unittest.mock import patch
        with patch("v140.vetores_30.rpc",side_effect=RuntimeError("simulação local")):
            try:
                consultar([1.]+[0.]*1535,"DF")
            except RuntimeError as exc:
                if str(exc)!="simulação local":raise
                yield dict(caso="Falha simulada",etapa="RPC",estado="interceptada no auxiliar",
                           evidencias=0,remoto=False)

