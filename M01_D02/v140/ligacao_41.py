"""Ponte entre a consulta composta do Supervisor e o contrato do Bloco 41."""
import re
from .autonomia_35 import API,meta
from .saida_estruturada import RespostaPrevidenciaria
from .dominio_41 import RECURSO

VERSOES_41=("v132","v133","v134","v135","v136","v137","v138","v139","v140")

def selecionar_41(versao,nome):
    """Usar a versão incorporada no nome padrão e nunca procurar nomes parecidos."""
    nome=nome.strip()
    padrao=re.fullmatch(r"perguntas_(v[0-9]+)_([0-9]+)_([0-9]+)",nome)
    if not padrao:
        return versao,nome
    indicada,bloco,_=padrao.groups()
    if bloco!="40" or indicada not in VERSOES_41:
        raise ValueError("Selecione uma conversa do Bloco 40 de uma das versões disponíveis.")
    return indicada,nome


def contrato(texto,origem):
    m=re.match(r"([^\n]+) · CNPJ (\d{14})\nExercício consultado: (\d{4})\.",texto)
    if not m:return {}
    return dict(ente=m[1],cnpj=m[2],ano=m[3],origem=origem,extrato=texto)

def identificar(ls,nome,cnpj,anos,tema):
    from .padroes_41 import executar
    from .estabilidade_130 import limpo
    if len(anos)!=1 or not re.search(r"patronal|contribuicao do ente",limpo(tema)) or re.search(
        r"suplementar|servidores|segurados|amortizacao|aposentados|pensionistas",limpo(tema)):return
    opcoes=[]
    for m in ls:
        if m.name!=API or m.status!="success" or meta(m).get("retida_28"):continue
        try:r=RespostaPrevidenciaria.model_validate_json(m.text)
        except ValueError:continue
        for origem in r.fontes:
            if ("/"+RECURSO+"?" not in origem or origem not in (meta(m).get("fontes") or [])):continue
            d=contrato(r.resposta,origem)
            if (d.get("ente"),d.get("cnpj"),d.get("ano"))!=(nome,cnpj,anos[0]):return
            opcoes.append(dict(d,leitura=m.tool_call_id))
    if len(opcoes)==1:return executar(opcoes[0])["alvo"]
    if len(opcoes)>=2:
        # Duas categorias só apontam para a mesma referência se envio,
        # componentes, planos, base e dispositivo forem compatíveis.
        from .composicao_135 import conciliar_leituras
        if any(meta(m).get(k) for m in ls if m.name==API
               for k in ("so_pista","recorte_parcial","sem_evidencia","corte_do_documento_95")):return
        provas=[dict(texto=d["extrato"],origem=d["origem"],leitura=d["leitura"]) for d in opcoes]
        if not conciliar_leituras({"ente":nome},provas,RECURSO):return
        alvos=[executar(d)["alvo"] for d in opcoes]
        if alvos[0] and all(x==alvos[0] for x in alvos):return alvos[0]

def recuperar(versao,nome,turno):
    """Ler o extrato do pedido selecionado sem desserializar objetos Python executáveis."""
    from .painel_bloco import historico_local,BASE
    from .conciliacao_131 import prova_cadastral
    import sqlite3,msgpack
    from contextlib import closing
    if versao not in VERSOES_41 or not re.fullmatch(r"[\w .-]{1,150}",nome) or not isinstance(turno,int):return
    ids={d["id"] for d in historico_local(40,versao,nome,100) if d.get("turno")==turno}
    if len(ids)!=1:return
    raiz=(BASE.parent/"conversas"/versao).resolve()
    arquivos=[(p/"bloco_40"/("cooperacao_31I_"+nome+".sqlite")).resolve() for p in [raiz,*raiz.iterdir()] if p.is_dir()]
    def ext(code,b):
        if code in (4,5,6,2):return msgpack.unpackb(b,ext_hook=ext,strict_map_key=False)
    contratos=[]
    for f in arquivos:
        if not f.is_relative_to(raiz) or not f.is_file():continue
        with closing(sqlite3.connect(f.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            for b, in db.execute("SELECT value FROM writes WHERE channel='resultado_19' ORDER BY rowid DESC"):
                try:r=msgpack.unpackb(b,ext_hook=ext,strict_map_key=False)
                except (ValueError,TypeError):continue
                if not isinstance(r,dict) or r.get("task_id") not in ids:continue
                caso=r.get("caso") or {}
                if caso.get("task_id") not in ids:continue
                base=prova_cadastral(caso,RECURSO)
                if base:contratos.append(contrato(base["texto"],base["origem"]))
    if contratos and all(x==contratos[0] for x in contratos):return contratos[0]

def mostrar(versao,nome,turno):
    from .padroes_41 import comparar
    try:
        correta,nome=selecionar_41(versao,nome)
    except ValueError as erro:
        print(erro)
        return
    if correta!=versao:
        print(f"A conversa indica {correta}. A seleção {versao} foi ajustada para esta leitura.")
    versao=correta
    d=recuperar(versao,nome,turno)
    if not d:
        print("Seleção examinada ·",versao,nome,"· turno",turno)
        print("Sem extrato inequívoco. Confira versão, nome e turno de uma conversa persistente encerrada. Use 41.1 do auxiliar para o exemplo simulado.")
        return
    print("Bloco 40 ·",versao,"·",nome,"· turno",turno,"· leitura local")
    return comparar(d)
