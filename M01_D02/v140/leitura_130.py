"""Apresentação local dos dois cadernos. A leitura não reexecuta o atendimento."""
import ast
import io
import json
import re
import textwrap
from contextlib import contextmanager,redirect_stdout
from collections import Counter

def linha(rotulo,valor):
    s=str(valor if valor is not None else "sem medição").strip()
    if s:print(textwrap.fill(rotulo+" · "+s, width=86,subsequent_indent="  ",break_long_words=False,break_on_hyphens=False))

def lista(valores):
    return ", ".join(str(v) for v in valores) or "nenhum"

def total(grupo,chave):
    valores=[(g.get("consumo") or {}).get(chave) for g in grupo]
    return sum(valores) if all(isinstance(v,(float,int)) for v in valores) else "sem medição"

def consenso(nome,registros):
    grupos=[g for r in registros for g in r.get("consenso_36",[])]
    ativos=[r["turno"] for r in registros if any(g.get("debates") for g in r.get("consenso_36",[]))]
    linha("Resultado geral","Sem entregas para avaliar." if not registros else
          "Houve debate nos turnos "+lista(ativos) if ativos else "Nenhum debate registrado.")
    linha("Conversa",nome)
    linha("Turnos avaliados",len(registros))
    if not registros:
        linha("Próximo passo","Confira a versão, a conversa e a gravação local.")
        return
    for sim,desc in ((True,"Com cooperação"),(False,"Sem cooperação registrada")):
        linha(desc,lista(r["turno"] for r in registros if bool(r.get("consenso_36"))==sim))
    linha("Chamadas de debate",total(grupos,"chamadas"))
    linha("Tokens de debate",total(grupos,"tokens"))
    for r in registros:
        print("\nTurno",r["turno"])
        gs=r.get("consenso_36") or []
        if not gs:
            linha("Decisão","Sem cooperação registrada. O protocolo não foi acionado.")
        for g in gs:
            linha("Decisão","Consenso "+str(g.get("situacao") or g.get("decisao") or "sem registro"))
            linha("Motivo",g.get("motivo") or "Não informado.")
            if g.get("hipotese_comum"):linha("Questão examinada",g["hipotese_comum"])
            if "documentos_elegiveis" in g:linha("Documentos elegíveis",len(g["documentos_elegiveis"]))
            for ab in g.get("abstencoes",[]):linha("Abstenção de "+str(ab.get("agente")),ab.get("motivo"))
            for d in g.get("debates",[]):
                linha("Rodadas",len(d.get("rodadas",[])))
                if d.get("falha"):linha("Retenção",d["falha"])
                if d.get("fonte"):linha("Fonte",d["fonte"])
            if g.get("conflito_factual"):linha("Conflito factual","Verificar arbitragem.")
        if r.get("status"):linha("Atendimento",r["status"])

def campos(x,nivel=0):
    if isinstance(x,dict):
        for k,v in x.items():
            titulo="  "*nivel+str(k).replace("_"," ").capitalize()
            if isinstance(v,(list,dict,tuple)) and v:
                print(titulo)
                campos(v,nivel+1)
            else:linha(titulo,"nenhum" if v in ([],{}) else v)
    elif isinstance(x,(tuple,list)):
        for j,v in enumerate(x,1):
            if isinstance(v,(list,dict,tuple)):
                print("\n"+"  "*nivel+"Item",j)
                campos(v,nivel+1)
            else:linha("  "*nivel+str(j),v)
    else:print(x)

def objeto(s):
    if not s or s[0] not in "{[" or len(s)>100000:return
    try:return json.loads(s)
    except (ValueError,RecursionError):
        try:return ast.literal_eval(s)
        except (ValueError,SyntaxError,RecursionError,TypeError):return

def organizado(bruto):
    """Manter a ordem e o texto das constatações, abrindo dicionários e espaçando turnos."""
    linhas=bruto.strip().splitlines()
    if not linhas:
        linha("Resultado","Nenhuma saída textual. Verifique os controles e a visualização da célula.")
        return
    bloco=objeto(bruto.strip())
    if isinstance(bloco,(list,dict)) and bloco:
        linha("Resultado",str(len(bloco))+" itens registrados.")
        campos(bloco)
        return
    turnos=[s for s in linhas if re.match(r"^\s*Turno\s+\d+",s,re.I)]
    if turnos:linha("Registros por turno",len(turnos))
    for s in linhas:
        s=s.strip()
        if not s:continue
        if re.match(r"(?:Turno|Teste|Caso|Cenário|Pergunta|Amostra|Experimento|Rodada|Etapa)\s+\d+",s,re.I):print()
        p=re.search(r"(?:^| )(?=[\[{])",s)
        if p:
            v=objeto(s[p.end():])
            if isinstance(v,(list,dict)) and v:
                if p.start():print(s[:p.start()])
                campos(v,1)
                continue
        if len(s)>96 and " · " in s:
            for k,parte in enumerate(s.split(" · ")):
                print(textwrap.fill(parte,86,initial_indent="  " if k else "",subsequent_indent="  ",break_long_words=False,break_on_hyphens=False))
        else:print(textwrap.fill(s,86,subsequent_indent="  ",break_long_words=False,break_on_hyphens=False))

def fidelidade(nome,rs):
    cont=Counter((r.get("fidelidade_37") or {}).get("status","sem registro") for r in rs)
    linha("Resultado geral"," · ".join(f"{s} {n}" for s,n in cont.items()))
    linha("Conversa",nome)
    linha("Turnos avaliados",len(rs))
    for r in rs:
        a=r.get("fidelidade_37") or {}
        print("\nTurno",r["turno"])
        linha("Veredito",a.get("status","sem registro"))
        linha("Publicação",r.get("status","verificar entrega"))
        if not a:continue
        linha("Motivo",a.get("motivo"))
        for ev in a.get("trilha",[]):
            linha(ev["agente"],ev["acao"])
            p=ev.get("parecer") or {}
            if p.get("reason"):linha("Justificativa",p["reason"])
            if p.get("violated_constraint"):linha("Restrição",p["violated_constraint"])
            if p.get("falha"):linha("Falha",p["falha"])
            if ev.get("controle"):linha("Controle que reteve a correção",ev["controle"])
            if ev.get("itens"):linha("Requisitos da correção",lista(ev["itens"]))
            if ev.get("detalhe"):
                linha("Motivo técnico",ev["detalhe"])
                if ev["detalhe"]=="numero_sem_suporte":
                    linha("Campo",ev.get("campo","sem registro"))
                    for n in ev.get("ocorrencias_131",[]):
                        linha("Número sem suporte",f"{n['tipo']} · {n['valor']} · posição {n['posicao']}")
                    if not ev.get("ocorrencias_131"):
                        linha("Detalhe disponível",ev.get("valores_verificaveis") or "Valor não registrado na versão de origem")
        linha("Chamadas do auditor",a.get("chamadas"))
        linha("Tokens já incluídos no turno",a.get("tokens"))

def prazos(nome,rs):
    linha("Conversa",nome)
    linha("Turnos salvos",len(rs))
    amostra=[r for r in rs if r.get("resiliencia_38")]
    linha("Turnos monitorados",len(amostra))
    linha("Prazos esgotados",sum(r["resiliencia_38"]["timeouts"] for r in amostra) if amostra else None)
    for r in rs:
        print("\nTurno",r["turno"])
        a=r.get("resiliencia_38") or {}
        linha("Situação",r.get("status"))
        if not a:
            print("Sem medição do Watchdog.")
            continue
        for k,t in (("timeouts","Prazos esgotados"),("repeticoes","Novas tentativas"),("contingencias","Alternativas"),("recuperacoes","Recuperações")):
            linha(t,a.get(k))
        if a.get("motivo"):linha("Motivo",a["motivo"])

@contextmanager
def leitura(titulo,espaco,modo="geral",sufixo=""):
    """Não alterar os dados, os gráficos, as exceções ou as opções de detalhamento."""
    print("\n"+titulo+"\n")
    bruto=io.StringIO()
    try:
        with redirect_stdout(bruto):yield
    except BaseException:
        print(bruto.getvalue(),end="")
        raise
    texto=bruto.getvalue()
    completo=espaco.get("DETALHES_TECNICOS",False) or espaco.get("DETALHES_TECNICOS_130",False)
    try:
        if modo=="consenso" and "registros_"+sufixo in espaco:
            consenso(espaco["nome_debate_"+sufixo],espaco["registros_"+sufixo])
            completo=completo or espaco.get(("EXIBIR_PROVA_AUX_" if "Auditar" in titulo and ".6" in titulo else "EXIBIR_PROVA_")+sufixo)
        elif modo=="fiel" and espaco.get("historico_fidelidade_"+sufixo):
            fidelidade(espaco["nome_fidelidade_"+sufixo],espaco["historico_fidelidade_"+sufixo])
            completo=completo or espaco.get("DETALHAR_FIDELIDADE_"+sufixo)
        elif modo=="prazo" and espaco.get("registros_prazos_"+sufixo):
            prazos(espaco["nome_prazos_"+sufixo],espaco["registros_prazos_"+sufixo])
            if not completo:
                print("\nMedições e tentativas interrompidas\n")
                detalhar=espaco.get("DETALHAR_PRAZOS_"+sufixo)
                recorte=texto.partition("Amostra local")
                organizado(texto if detalhar or not recorte[1] else recorte[1]+recorte[2])
        else:organizado(texto)
    except (KeyError,ValueError,AttributeError,TypeError,IndexError):
        print("Formato de registro anterior. Consulte a saída original.")
        completo=True
    if completo and texto.strip():print("\nDetalhes técnicos · saída original\n\n"+texto.rstrip())

