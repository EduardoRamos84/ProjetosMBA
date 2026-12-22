"""Exportação explícita de resultados resumidos, sem perguntas, respostas ou registros brutos."""
import json
from pathlib import Path
from datetime import datetime,timezone
from uuid import uuid4
from .privacidade import mascarar

def salvar_29(pasta,tipo,resultados,modelo=None):
    if not resultados or tipo not in ("auditoria","cenarios","impacto","impacto_atual"):
        raise ValueError("Escolha uma avaliação concluída.")
    local=Path(pasta)/"logs"
    local.mkdir(parents=True,exist_ok=True)
    agora=datetime.now(timezone.utc)
    destino=local/(tipo+"_"+agora.strftime("%Y%m%dT%H%M%S")+"_"+uuid4().hex[:8]+".json")
    dados=[]
    for r in resultados:
        item=dict(r)
        if "responsavel" in item:
            item["responsavel_declarado"]=item.pop("responsavel")!="AUSENTE"
            item["id"]=item["id"][:10]
        dados.append(item)
    doc=dict(versao="v140",tipo=tipo,instante_utc=agora.isoformat(),modelo_solicitado=modelo,resultados=dados)
    with destino.open("x",encoding="utf-8") as f:
        json.dump(mascarar(doc),f,ensure_ascii=False,indent=2)
    print("Resumo salvo ·",destino)
    return destino

