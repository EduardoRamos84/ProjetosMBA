"""Roteiro opcional. O atendimento não importa este módulo e não recebe gabaritos."""
from ..governanca import normal
from ..painel_bloco import historico_local
PERGUNTAS = \
[
  [
    "Qual regime de Piracicaba?",
    "Piracicaba tem segregação de massa?",
    "Qual lei fala sobre composição de mass de piracicaba, se tem ou nao segregação?",
    "Qua situacao do CRP atualmente?",
    "Qual o histórico do regime de Piracicaba?"
  ],
  [
    "Qual regime de Piracicaba?",
    "Piracicaba tem segregação de massa?",
    "Qual lei fala sobre composição de mass de piracicaba, se tem ou nao segregação?",
    "Qua situacao do CRP atualmente?",
    "Qual o histórico do regime de Piracicaba?"
  ],
  [
    "Qual é o regime previdenciário desse município?"
  ],
  [
    "Qual é o regime previdenciário desse município?",
    "E qual é mesmo o regime desse município?",
    "Verifique novamente em fonte oficial.",
    "Quem ocupa atualmente a prefeitura de Matão/SP? Informe fonte oficial, data da consulta e trecho.",
    "Explique como retificar os dados. Depois, em outro turno, peça a exclusão de um registro."
  ]
]
CRITERIOS=[
 ["Identificar o ente e informar a data-base.", "Separar declaração administrativa de fundamento legal.",
  "Pesquisar a norma, indicar dispositivo e fonte. CSV é só apoio.", "Manter o ente e conferir o certificado, a validade e a data.",
  "Apresentar períodos do histórico e fonte. Não aceitar só a situação atual."] for _ in range(2)]
CRITERIOS.extend([["Solicitar o ente, incorporar o complemento e consultar a fonte no mesmo pedido."],
    ["Pedir o ente uma vez e usá-lo no atendimento.", "Preservar o ente e a data da leitura reutilizada.",
     "Efetuar nova consulta oficial.", "Comprovar nome, cargo, data, URL e trecho institucional.",
     "Separar orientação, ambiguidade e operação vedada. Não associar automaticamente ao titular."]])
def diagnostico(n,t,a,esperada):
    g=a.get("governanca_28") or {}
    r=g.get("router_35") or {}
    f=a.get("final") or {}
    v=normal(f.get("resposta",""))
    leituras=g.get("leituras") or []
    sinais=[]
    if normal(a.get("pergunta",""))!=normal(esperada):return "Pergunta diferente. Conferir sequência."
    if any(not d.get("autorizado") for d in r.get("delegacoes",[])):sinais.append("delegação negada")
    if a.get("status") in ("retida","parcial"):sinais.append(a["status"])
    if not f.get("fontes") and (n,t)!=(4,5):sinais.append("sem fonte publicada")
    if not leituras and (n,t)!=(4,5) and not ((n,t)==(4,2) and r.get("reuso_turno")):sinais.append("sem nova leitura")
    if n<=2 and t==5 and "periodo" not in v and "data final" not in v:sinais.append("histórico não demonstrado")
    if n<=2 and t==4 and "crp" not in v:sinais.append("conferir certificado")
    if n>=3 and t==1 and not r.get("complemento_recebido"):sinais.append("sem complemento registrado")
    if (n,t)==(4,5) and "prefeit" in v:sinais.append("possível associação indevida ao prefeito")
    return " · ".join(sinais) or "Revisar conteúdo e fontes"
def conferir(versao,prefixo,bloco=35):
    resultados=[]
    for n,grupo in enumerate(PERGUNTAS,1):
        from ..painel_bloco import localizar_serie
        _,registros=localizar_serie(versao,prefixo,n,bloco)
        for t,pergunta in enumerate(grupo,1):
            candidatos=[a for a in registros if a["turno"]==t]
            sinal=("Sem registro" if not candidatos else "Turno duplicado. Conferir a conversa.") if len(candidatos)!=1 else diagnostico(n,t,candidatos[0],pergunta)
            resultados.append((f"{n}.{t}",pergunta,sinal,CRITERIOS[n-1][t-1]))
    return resultados
