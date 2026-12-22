"""Contrato verificável dos dois cadernos. Sem chamadas de modelo ou serviços."""
import ast
import json
import re
from pathlib import Path

def verificar(pasta=None):
    raiz=Path(pasta) if pasta else Path(__file__).resolve().parents[1]
    def ler(pasta):
        itens=json.loads(next(pasta.glob('*v0_140.ipynb')).read_text(encoding="utf-8"))["cells"]
        mapa={x["id"]:"".join(x["source"]) for x in itens}
        if len(mapa)!=len(itens):raise ValueError("Identificadores repetidos.")
        for x in itens:
            t=mapa[x["id"]]
            if x["cell_type"]=="code":
                ast.parse("\n".join(l for l in t.splitlines() if not l.startswith("%pip ")))
            else:
                for ident in re.findall(r"\]\(#scrollTo=([\w.-]+)",t):
                    if ident not in mapa:raise ValueError("Atalho sem destino · "+ident)
        return mapa
    p,a=ler(raiz),ler(raiz/"validacao")
    def exige(ok,msg):
        if not ok:raise ValueError("Revisar "+msg)
    for mapa,ident,titulo in ((p,"inicio19","Inicialização comum do Agente Previdenciário"),
                              (a,"aux-inicio","Inicialização comum dos laboratórios de validação")):
        chaves=list(mapa)
        exige(chaves[2]==ident and mapa[chaves[1]].splitlines()[0]=="## "+titulo,ident+" · primeira célula")
    for mapa,lista in ((p,("b36j","b36h-1","b36k-consenso")),
                       (a,("lab36-consenso","lab36-debate","lab36-releitura","lab36-4","lab36-6a","lab36-trilha"))):
        for chave in lista:
            linha=mapa[chave+"-codigo"]
            exige("ATENDIMENTO_V140_PRONTO" in linha.split("from v140",1)[0],chave+" · aviso antes da importação")
    exige("demonstrar_df()" in a["lab36-debate-codigo"],"controle do escopo")
    for i in range(1,39):
        exige(any(re.search("^## Bloco "+str(i)+r"\b",t,re.M) for t in p.values()),"Bloco "+str(i))
    padrao=None
    for k in ("30f","31i","32i","33h","35j","36j","37j","38j"):
        t=p["b"+k+"-codigo"]
        campos={l.split(" =")[0][:-3] for l in t.splitlines() if "#@param" in l}
        exige(padrao is None or padrao<=campos,k+" perdeu controles")
        exige("conversar_26(" in t and "JUIZ_SEMANTICO" in t,k)
        padrao=campos
    for k in ("30g","31j","32j","33k","35k-2","36k-2","37k-2","38k-2"):
        t=p["b"+k+"-codigo"]
        for nome in ("auditar_fila_","revisar_governanca_","auditar_atendimento_24(","intervencoes_25"):
            exige(nome in t,k+" · "+nome)
    for k in ("30m","31q","32k","33n","35k","36k","37k","38k"):
        t=p["b"+k+"-codigo"]
        for nome in ("FORMATO_SAIDA","Texto simples","Estruturado","Ambos","LER_LANGSMITH","EXPORTAR_EVIDENCIAS","COMPARAR_VERSAO"):
            exige(nome in t,k+" · "+nome)
    for b in ("30","31","32","33","35","36","37","38"):
        trecho="\n".join(v for k,v in p.items() if k.startswith("b"+b) and k.endswith("-codigo"))
        for fn in ("construir_grafo_29(","quadro_29(","avaliar_impacto(","matriz_impacto(","ler_conversa("):
            exige(fn in trecho,b+" · "+fn)
        if b in ("33","35","36","37","38"):
            for fn in ("criar_monitor(",".opinar(",".propor(","exportacoes_online"):
                exige(fn in trecho,b+" · "+fn)
    for i in range(1,11):exige("b35k-"+str(i)+"-codigo" in p,"35K."+str(i))
    for k in ("lab30-painel","lab31-painel","lab32-painel","lab33-painel","lab34-1","lab35-6","lab35-6a","lab35-6b","lab35-7"):
        exige(k+"-codigo" in a,k)
    exige("consolidar(resultados_35)" in a["lab35-6-codigo"],"bateria completa")
    for n,k,tag in ((p,"b35j","35"),(a,"lab35-4","AUX_35")):
        exige("ENVIAR_TEXTOS_LANGSMITH_"+tag+" = False" in n[k+"-codigo"] and "enviar_textos=" in n[k+"-codigo"],"controle de envio "+tag)
    exige("lab35-6c-codigo" in a and "lab35-5a-codigo" in a,"memória e autonomia")
    for n in (35,36,37,38):
        for i in range(1,11):
            exige(f"b{n}k-{i}-codigo" in p,f"{n}K.{i}")
        for passo in ("1","2","3","4","5","5a","6","6a","6b","6c","7"):
            exige(f"lab{n}-{passo}-codigo" in a,f"auxiliar {n}.{passo}")
        exige(f"consolidar(resultados_{n})" in a[f"lab{n}-6-codigo"],f"bateria do {n}")
        for mapa,chave,tag in ((p,f"b{n}j",str(n)),(a,f"lab{n}-4","AUX_"+str(n))):
            t=mapa[chave+"-codigo"]
            exige("ENVIAR_TEXTOS_LANGSMITH_"+tag+" = False" in t and "enviar_textos=" in t,tag+" · privacidade")
        for mapa,chave in ((p,f"b{n}k"),(a,f"lab{n}-6")):
            t=mapa[chave+"-codigo"]
            exige(all(x in t for x in ("FORMATO_SAIDA","LER_LANGSMITH","EXPORTAR_EVIDENCIAS","COMPARAR_VERSAO")),chave)
        exige(f"servidor_lab{n}.fechar()" in a[f"lab{n}-7-codigo"],f"encerramento {n}")
    for mapa,chave,termos in (
        (p,"b36h-1-codigo",("ConsensusAdjustment","AGENT_PERSONAS","PROTOCOLO")),
        (p,"b36k-consenso-codigo",("historico_local(36","rodadas","consenso_36")),
        (a,"lab36-consenso-codigo",("reproduzir()","rodadas")),
        (a,"lab36-debate-codigo",("exemplo(","fatores")),
        (a,"lab36-releitura-codigo",("AUTORIZAR_DEBATE_AUX_36 = False","criar_consultor","resolver(")),
        (a,"lab36-trilha-codigo",("historico_local(36","rodadas","consenso_36")),
        (a,"lab36-6a-codigo",("verificar()","equivalencia_115"))):
        exige(chave in mapa and all(x in mapa[chave] for x in termos),chave+" · consenso")
    for mapa,k,rotulo in ((p,"b36j-codigo","CONSENSO_36"),(a,"lab36-4-codigo","CONSENSO_AUX_36"),(a,"lab36-releitura-codigo","AMOSTRA_36")):
        for prefixo in ("CRITERIO_","RODADAS_","CHAMADAS_","USD_","TARIFAS_"):
            exige(prefixo+rotulo+" =" in mapa[k],k+" · "+prefixo)
        exige("criterio=CRITERIO_"+rotulo in mapa[k] and "suficiencia" in mapa[k] and "presenca" in mapa[k], k+" · escolha de critério")
        exige("orcamento_"+rotulo in mapa[k] and "limites_do_debate" in mapa[k],k+" · orçamento")
    for k in ("lab36-consenso","lab36-debate","lab36-releitura","lab36-trilha"):
        exige("aux-inicio" in a[k] and "ATENDIMENTO_V140_PRONTO" in a[k+"-codigo"],k+" · orientar a inicialização")
    ref=json.loads((raiz/"validacao"/"estrutura_120.json").read_text(encoding="utf-8"))
    for nome,base,mapa in (("principal",raiz,p),("auxiliar",raiz/"validacao",a)):
        celulas=json.loads(next(base.glob("*v0_140.ipynb")).read_text(encoding="utf-8"))["cells"]
        orig=ref[nome]
        for c in celulas:
            k=c["id"]
            if k not in orig:continue
            item=orig[k]
            exige(c["cell_type"]==item[0] and (not item[1] or mapa[k].strip()),nome+" · "+k)
            if len(item)>2:
                exige(set(item[2])<=set(re.findall(r"(?m)^([A-Za-z_0-9]+)\s*=.*#@param",mapa[k])),k+" · opções")
                exige(set(item[3])<=set(re.findall(r"(?m)^ *(?:class|def|async def) +(\w+)",mapa[k])),k+" · definições")
        exige([k for k in mapa if k in orig]==list(orig),nome+" · presença e ordem das células")
    for linha in ("30e 31h 32h 33g 35i 36i","30h 31k 32g 33g-1 35i-1 36i-1",
                  "30f 31i 32i 33h 35j 36j","30m 31q 32k 33n 35k 36k","30g 31j 32j 33k 35k-2 36k-2",
                  "30i 31l 32l 33k-1 35k-3 36k-3","30j 31m 32m 33k-2 35k-4 36k-4",
                  "30k 31n 32n 33k-3 35k-5 36k-5","30l 31o 32o 33k-4 35k-6 36k-6"):
        exige(len({p["b"+k].splitlines()[0].split(" · ",1)[-1] for k in linha.split()})==1,linha+" · nomes")
    for passo in ("2","3","4","5","5a","6","6a","6b","6c","7"):
        titulos={a[f"lab{n}-{passo}"].splitlines()[0].split(" · ",1)[-1] for n in (35,36,37)}
        exige(len(titulos)==1,"nomes nos laboratórios 35 e 36 · "+passo)
    for mapa,inicio,novo in ((p,"b36","b37"),(a,"lab36","lab37")):
        anteriores=[i for i in mapa if i.startswith(inicio)]
        espelho=[i.replace(inicio,novo,1) for i in anteriores]
        exige([i for i in mapa if i in espelho]==espelho,"Ordem do Bloco 37")
        for antigo,atual in zip(anteriores,espelho):
            if antigo.endswith("-codigo"):
                campos=lambda k:set(re.findall(r"(?m)^([A-Za-z_0-9]+)\s*=.*#@param",mapa[k]))
                exige({k.replace("36","37") for k in campos(antigo)}<=campos(atual),atual+" · controles")
                exige("ATENDIMENTO_V140_PRONTO" in mapa[atual].split("from v140",1)[0],atual+" · início")
            elif antigo not in ("b36","lab36-1") and mapa[antigo].startswith("### "):
                exige(mapa[antigo].splitlines()[0].replace("36","37")==mapa[atual].splitlines()[0],atual+" · nome")
    for mapa,novas in ((p,("b37h-2","b37i-2","b37k-fidelidade")),(a,("lab37-controle","lab37-fidelidade"))):
        for chave in novas:
            exige(all(mapa.get(chave+fim,"").strip() for fim in ("","-codigo","-leitura")),chave+" · sequência")
    for mapa,inicio,novo in ((p,"b37","b38"),(a,"lab37","lab38")):
        esperada=[k.replace(inicio,novo,1) for k in mapa if k.startswith(inicio)]
        exige([k for k in mapa if k in esperada]==esperada,novo+" · ordem")
        for k in esperada:
            if k.endswith("-codigo"):
                antigo=k.replace(novo,inicio,1)
                nomes=lambda chave:set(re.findall(r"(?m)^([A-Za-z_0-9]+)\s*=.*#@param",mapa[chave]))
                exige({campo.replace("37","38") for campo in nomes(antigo)}<=nomes(k),k+" · controles")
    for mapa,chave in ((p,"b38k-prazos"),(a,"lab38-watchdog"),(a,"lab38-prazos"),(p,"b38h-10"),(a,"lab38-conexao"),(a,"lab38-perguntas")):
        exige(all(mapa.get(chave+fim,"").strip() for fim in ("","-codigo","-leitura")),chave+" · sequência")
    return dict(principal=len(p),auxiliar=len(a),blocos=38,etapas_opcionais_37=12,controles_35=len(padrao),etapas_opcionais_35=10,
                etapas_opcionais_36=11,consenso_36="protocolo, reprodução, debate e auditoria local",
                alcance="estrutura e ordem. A execução isolada é avaliada em ensaios próprios.")
