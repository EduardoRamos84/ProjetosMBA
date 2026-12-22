"""Diagnóstico local. Nunca fornece à fila uma resposta ou uma autorização de retomada."""
from hashlib import sha256
from . import observacao_32 as obs

AVISOS={
    "ciclo_fechado":"O ciclo assíncrono da conexão foi encerrado. Encerre o serviço e confira a versão antes de retomar.",
    "prazo_esgotado":"O prazo da operação foi atingido. Confira o último recurso e o tempo registrado.",
    "conexao":"Falha de conexão. Confira a disponibilidade do serviço.",
    "orcamento":"Limite de operações atingido. Confira a sequência de chamadas.",
    "veto":"Operação impedida por um controle. Confira a autorização antes de prosseguir.",
    "estrutura":"O retorno não satisfez o contrato. Confira as tentativas do turno.",
    "falha_tecnica":"O processamento foi interrompido. Confira a última etapa registrada.",
}
def codigo(erro):
    from .watchdog_38 import Limite38
    from .resiliencia_37 import causa
    if isinstance(erro,RuntimeError) and str(erro) in ("Event loop is closed","Ciclo de eventos indisponível.","Serviço assíncrono encerrado."):
        return "ciclo_fechado"
    if isinstance(erro,Limite38):return "orcamento"
    if isinstance(erro,ConnectionError):return "conexao"
    tipo=causa(erro)
    if tipo in ("formato_invalido","estrutura_invalida"):return "estrutura"
    return tipo if tipo in AVISOS else "falha_tecnica"

def diagnosticar(erro,controle):
    from .watchdog_38 import CANAIS,ESTRATEGIAS
    from math import isfinite
    # Só rótulos e números da instrumentação. Exceções, chaves, mensagens e fontes ficam de fora.
    rel=controle.relatorio() if controle else {}
    eventos=[]
    for e in rel.get("eventos",[]):
        linha={}
        for k in ("operacao","tentativa","ms","limite_s","tokens","entrada","saida","usd","contingencia_de"):
            v=e.get(k)
            linha[k]=v if type(v) in (float,int) and isfinite(v) and v>=0 else None
        for k,permitidos in (("canal",set(CANAIS.values())|{"especialista"}),
                ("papel",set(CANAIS)|{"cadastro","temporal","normas","supervisor","router","cadastral"}),
                ("estrategia",ESTRATEGIAS),("resultado",set(AVISOS)|{"ok","sem_prova","falha_servidor","sem_registro",
                "formato_invalido","estrutura_invalida","pendente","invariante","vinculo"})):
            linha[k]=e[k] if e.get(k) in permitidos else "outro"
        eventos.append(linha)
    return dict(codigo=codigo(erro),eventos=eventos,parcial=True)

def resumo(trace):
    """Uma linha por execução interrompida, inclusive em caso de retomada do mesmo pedido."""
    def classe(x):return [e for e in trace.get("spans",[]) if e.get("tipo")==x]
    modelos=classe("llm")
    conhecidos=[m for m in modelos if type(m.get("tokens"))==int and m["tokens"]>0]
    ferramentas=classe("tool")
    f=trace.get("incidente_129") or {}
    causa=f.get("codigo","sem_detalhe")
    if causa not in AVISOS:causa="sem_detalhe"
    eventos=f.get("eventos") or []
    return dict(turno=trace.get("turno"),trace=trace["trace_id"],ms=trace.get("ms"),causa=causa,
                papel=eventos[-1]["papel"] if eventos else "sem detalhe",monitoradas=len(eventos) if f else None,
                modelos=len(modelos),medidos=len(conhecidos),ferramentas=len(ferramentas),
                tokens=sum(x["tokens"] for x in conhecidos) if conhecidos else None,
                parcial=len(conhecidos)!=len(modelos),eventos=eventos)

def interrompidas(pasta,nome,limite=100,bloco=38):
    if not nome:return []
    identificador=sha256(nome.encode()).hexdigest()
    unicos={}
    for t in obs.ler(pasta,conversa=nome,bloco=bloco,limite=limite):
        if (t.get("conversa_id")==identificador and t.get("local") is True and t.get("origem_bloco")==bloco
            and t.get("estado") in ("falha","interrompido") and t.get("trace_id")):
            unicos[t["trace_id"]]=resumo(t)
    return list(unicos.values())

def exibir(pasta,nome,detalhar=False,bloco=38):
    if not nome:
        print("Para ler interrupções, informe o nome da conversa.")
        return []
    linhas=interrompidas(pasta,nome,bloco=bloco)
    print("Interrupções em rastros locais ·",nome,"·",len(linhas),"· últimas 100 execuções disponíveis")
    for r in linhas:
        print("Turno",r["turno"],"·",r["trace"],"·",r["ms"],"ms ·",r["causa"],"·",r["papel"],
              "· chamadas medidas",r["medidos"],"de",r["modelos"],"· tokens observados",r["tokens"],
              "· ferramentas",r["ferramentas"])
        if detalhar:
            for e in r["eventos"]:print("  ",e["papel"],e["estrategia"],e["resultado"],e["ms"],"ms")
    if linhas:
        print("As tentativas não são entregas. Medidas ausentes não equivalem a consumo zero.")
    return linhas

def exibir_40(pasta,nome,detalhar=False):
    return exibir(pasta,nome,detalhar,bloco=40)
