"""Reprodução opcional com cópia fechada do SQLite da v130. Nenhuma chamada a modelo ou provedor.
Iniciar com python -B -m v140.validacao.reproduzir_131 CAMINHO. Usar apenas o banco local de confiança.
Os leitores recebem dados em memória. A comparação mantém a marca de verificação original do Supervisor.
"""
import json,sys,glob,sqlite3,collections,statistics,re,datetime,pathlib,msgpack
def js(p):return json.load(open(p))
from pathlib import Path
def abrir(caminho):
 global db, ds, msgs, ms, calls
 banco=Path(caminho).resolve(strict=True)
 db=sqlite3.connect(banco.as_uri()+'?mode=ro&immutable=1',uri=True)
 ds=[json.loads(x[0]) for x in db.execute("select conteudo from auditoria_21 order by rowid")]
 if len(ds)!=9 or [d["turno"] for d in ds]!=list(range(1,10)):raise ValueError("Use uma cópia fechada do banco de nove turnos da conversa de referência.")
 msgs=[o for m in dados("messages") if isinstance(m,list) for o in m if o and isinstance(o,list) and len(o)>=3 and isinstance(o[2],dict)]
 ms={o[2]['tool_call_id']:o[2] for o in msgs if o[1]=='ToolMessage'}
 calls={t['id']:t for o in msgs if o[1]=='AIMessage' for t in o[2].get('tool_calls',[])}
 

def txt(x,n=250):return re.sub(r'[\s]+',' ',str(x))[:n]
def ext(code,t):return msgpack.unpackb(t,ext_hook=ext,strict_map_key=False) if code in (4,5,6,2) else None
def dados(k):
 for t, in db.execute("select value from writes where channel=? order by rowid",(k,)):
  try:yield msgpack.unpackb(t,ext_hook=ext,strict_map_key=False)
  except Exception:pass
def ch(d):return list(d) if isinstance(d,dict) else type(d)
from langchain_core.messages import AIMessage,ToolMessage,HumanMessage
def guarda(i):return next(g for g in dados("guarda_28") if isinstance(g,dict) and g.get("pedido")==ds[i-1]["id"] and g.get("recortes_35"))
def seq(i):
 d=ds[i-1]; seq=[next(HumanMessage(**o[2]) for o in msgs if o[1]=='HumanMessage' and d['pergunta'] in str(o[2].get("content","")))]
 for k in d["leituras"]:
  if not any(k==c["id"] for m in seq if isinstance(m,AIMessage) for c in m.tool_calls):seq.append(next(AIMessage(**o[2]) for o in msgs if o[1]=='AIMessage' and any(c['id']==k for c in o[2].get("tool_calls",[]))))
  seq.append(ToolMessage(**ms[k]))
 return seq

from v140.validacao.verificar_abertura_110 import Abertura
from v140.conciliacao_131 import *
from v140 import sintese_126 as sint
from v140 import painel_bloco
from v140.estabilidade_130 import esclarecer
from v140.watchdog_38 import ATUAL
from unittest.mock import patch
from copy import deepcopy
def resultado(i):
 return next(r for r in dados('resultado_19') if r and r['task_id']==ds[i-1]['id'])
def state(i):
 s=seq(i)
 a=next(m for m in reversed(s) if isinstance(m,AIMessage))
 return dict(messages=s,guarda_28=guarda(i),entrada_48=s[0].id,pedido_48=a,retornos_48={m.tool_call_id:m for m in s if isinstance(m,ToolMessage) and m.tool_call_id in [c['id'] for c in a.tool_calls]},entregas_48=[],revisores_48=[],selecionada_48="",repasse_48="",evento_48={})
def out(*args):print(*args,file=sys.stderr,flush=True)

from v140.ajustes_125 import organizar

from v140.conciliacao_131 import *
from v140 import resiliencia_37 as res
from v140.validacao.verificar_criterios_127 import complementar,NOTA
def validar(t,app):
 for i in [1,2,9]:
  st=state(i)
  out("Turno",i)
  if i==2:
   for k in (3,len(seq(i))):
    mensagens=seq(i)[:k]
    st.update(messages=mensagens,pedido_48=mensagens[-2],retornos_48={mensagens[-1].tool_call_id:mensagens[-1]})
    pronto=direta(st)
    assert pronto
    z=app.supervisionar_19(st,{})
    obj=json.loads(z.update["messages"][-1].text)
    assert obj["resposta"].count("0,50%")==2 and "não consigo" not in obj["resposta"] and len(obj['fontes'])==(1 if k==3 else 2)
    out("Extrato integral",len(obj["fontes"]),z.goto)
    if k==3:
     for change in ("fonte","ano","titulo","ente","taxa","origem","duplicado"):
      ms1=deepcopy(mensagens);m=ms1[-1]
      if change=="fonte":m.artifact["retida_28"]=True
      if change=="ano":m.artifact["exercicio"]=2025
      if change=="titulo":ms1[0].content+=" Compare com a lei."
      if change=="ente":m.artifact["ente"]["uf"]="GO"
      if change=="taxa":m.content=m.text.replace("Taxa de Administração: 0,50%","Taxa de Administração: 102,50%")
      if change=="origem":m.content=m.text.replace("DRAA_PLANO_CUSTEIO","OUTRA")
      if change=="duplicado":ms1.append(m)
      assert sint.extrato_cadastral(ms1) is None,change
    else:
     ms1=deepcopy(mensagens)
     ms1[-1].content=ms1[-1].text.replace("0,50%","0,75%")
     for v in ms1[-1].artifact["quadro_csv"]["planos"].values():v["Taxa de Administração"]=["0.75"]
     assert sint.extrato_cadastral(ms1) is None
   reg=deepcopy(ds[1]);d={};g={}
   reter_incoerencia(reg,g,d)
   assert reg["status"]=="retida" and not reg["final"]["fontes"] and "0,50%" not in d['messages'][0].text
   app.validar_entrega_24(reg,d["messages"][0])
   out("Retenção residual, oito controles negativos e consistência da entrega OK")
   continue
  r=resultado(i);c=r['caso']
  if i==1:
   web=app.preparar_consulta_48(st,{})['pedido_48']
   out('Proposta web',web.tool_calls)
   assert len(web.tool_calls)==1 and web.tool_calls[0]['name']==WEB and web.tool_calls[0]['args']['url']=='' and '2026' in web.tool_calls[0]['args']['assunto']
   for change in ("vedada","rota","fonte","anterior","ambigua","coberta"):
    x=deepcopy(st)
    if change=="vedada":x["messages"][0].content+=" Sem web."
    if change=="rota":x["guarda_28"]["router_35"]["status"]="bloqueado"
    if change=="fonte":x["guarda_28"]["recortes_35"][0]["filter_sources"]="PDF"
    if change=="anterior":x['messages'].extend([web,ToolMessage(name=WEB,tool_call_id=web.tool_calls[0]['id'],content="")])
    if change=="ambigua":x['messages'][2].artifact['ente']['uf']='GO'
    if change=="coberta":x['messages'][-2].artifact['evidencias_documentais'][0]['trecho']="Alíquota patronal de 18%."
    assert not apoio_web(x),change
   out("Seis restrições de pesquisa OK")
  proposta=AIMessage(content=json.dumps(c["base"],ensure_ascii=False),response_metadata=dict(comparacao_taxa=c['comparacao_taxa']))
  novo=app.caso_do_turno_19(st,dict(entrada_48=st["entrada_48"],pedido_48=proposta))
  r["caso"]=novo
  z=app.comparar_fatos_19(r)
  r.update(z)
  y=app.sintetizar_19(r)["resposta"]
  obj=organizar(RespostaPrevidenciaria.model_validate(y),novo["ancora_37"].get("exigencias"))
  out("Resultado pré-auditoria",obj.resposta)
  assert not contradicao(obj.model_dump())
  if i==1:
   assert not any('mais de um valor' in s for s in y['limitacoes'])
   assert obj.regime=="RPPS" and "não verificado" not in obj.resposta and "22,00%" in obj.resposta
   assert "sem os dados declarados" not in str(y) and "legal aplicável" in obj.resposta
   assert app.valor_normalizado_19('19,70% (Ente Federativo - Total)')==app.valor_normalizado_19('19,7%')
   assert app.valor_normalizado_19('19,71%')!=app.valor_normalizado_19('19,7%')
   assert app.valor_normalizado_19('19,7% (suplementar)')!=app.valor_normalizado_19('19,7%')
  if i==9:
   assert obj.resposta.count("«Componente — Taxa de Administração: 0,50%»")==2 and 'base do ente' in obj.resposta
   assert 'não comprovam' in obj.resposta and "vigência" in obj.resposta and any("DRAA_BASE_CALCULO_ENTE" in f for f in obj.fontes)
   for change in ("retida_28","sem_evidencia","so_pista","corte_do_documento_95"):
    cp=deepcopy(novo)
    next(f for f in cp['fontes'].values() if "DRAA_BASE_CALCULO_ENTE" in f["origem"])[change]=True
    assert "«Plano Financeiro:" not in incluir_trechos(cp,c['base']['resposta'],c['base']['fontes'])[0]
   out("Trechos e impedimentos OK")
 for teste in (NOTA+" Art. 88.",NOTA+" 77%."):
  try:complementar(teste)
  except res.CorrecaoInvalida as err:
   out("Número recusado",err.dados_seguros)
   assert err.dados_seguros['ocorrencias_131']
  else:raise AssertionError("Número não retido")
 assert "1234567890" not in str(numero_recusado("id 1234567890",{"1234567890"}))
 out("Controle do diagnóstico OK")
def run():
 t=Abertura()
 try:
  t.setUp();app=t.m.criar(38);validar(t,app)
 finally:t.doCleanups()

from pathlib import Path
import os
def verificar():
 for aux in (False,True):
  cells=js(glob.glob("v140/"+("validacao/" if aux else "")+"*ipynb")[0])["cells"]
  tabelas={c['id']:''.join(c['source']) for c in cells}
  chaves=('lab38-trilha-codigo','lab38-fidelidade-codigo','lab38-prazos-codigo') if aux else ('b38k-consenso-codigo','b38k-fidelidade-codigo','b38k-prazos-codigo')
  for i,k in enumerate(chaves):
   t=Abertura()
   try:
    t.setUp()
    ns={'__name__':'__main__'} if aux else t.ns
    if aux:exec(tabelas["aux-inicio"],ns)
    try:
     with patch.object(painel_bloco,'escolher_38',return_value=('perguntas_v130_38_1',ds)),patch.object(painel_bloco,'historico_local',return_value=ds):
      pos=t.saida.tell()
      codigo=tabelas[k].replace("perguntas_v140_38_1","perguntas_v130_38_1")
      codigo=re.sub(r'(?m)^(VERSAO_\w+_38 = )"v140"',r'\1"v130"',codigo)
      ns["selecao_leitura_38"]=("v130","perguntas_v130_38_1","",100)
      exec(codigo,ns)
      trecho=t.saida.getvalue()[pos:]
      out(k,len(trecho),trecho[:140])
      assert "Conversa · perguntas_v130_38_1" in trecho and "Turno 9" in trecho and "Formato de registro anterior" not in trecho
      if i==0:assert "1, 2, 3, 7, 9" in trecho and 'Tokens de debate · 0' in trecho
      if i==1:assert "FAIL 2" in trecho and "numero_sem_suporte" in trecho
      if i==2:assert "Prazos esgotados · 0" in trecho
    finally:
     if aux:ns['montagem_95'].encerrar(ns)
   finally:t.doCleanups()

if __name__=="__main__":
 if not __debug__:raise RuntimeError("As verificações requerem Python sem a opção -O.")
 if len(sys.argv)!=2:raise SystemExit("Informe o caminho do SQLite de perguntas_v130_38_1.")
 abrir(sys.argv[1])
 try:
  run()
  verificar()
  out("Reprodução local encerrada. Nenhum parecer novo foi emitido.")
 finally:db.close()
