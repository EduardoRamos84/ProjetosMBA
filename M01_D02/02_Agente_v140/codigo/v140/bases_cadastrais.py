"""Contingência nacional do CADPREV. A data de consulta não altera a data-base."""
from datetime import date, datetime
from pathlib import Path
import csv
import hashlib
import io
import json
import re
import unicodedata

BASE = Path(__file__).resolve().parents[1] / "dados" / "cadprev"
PORTAL = ("https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/"
          "estatisticas-informacoes-dos-rpps")
CAMPOS = {
    "regime": ("CNPJ","UF","ENTE","REGIME"),
    "historico": ("CNPJ","UF","ENTE","REGIME","DATA DE INICIO DO REGIME","DATA DE FIM DO REGIME",
                  "Tipo de Documento","Número(sem Ano)","Data do Documento"),
    "crp": ("nr_cnpj_entidade","sg_uf","no_ente","nr_crp","dt_emissao","dt_validade","DS_SITUACAO","tp_crp"),
}
def chave(s):
    return " ".join(unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower().split())

def igual(a,b,uf):
    def nome(s):
        n=chave(s)
        if uf=="DF" and n in ("df","governo do distrito federal","distrito federal"):return "distrito federal"
        return n.removeprefix("municipio de ")
    return nome(a)==nome(b)

def arquivo(tipo, hoje):
    for pasta in sorted(BASE.glob("????-??-??"),reverse=True):
        try: ref=date.fromisoformat(pasta.name)
        except ValueError:continue
        if ref>hoje or not (pasta/"catalogo.json").is_file():continue
        meta=json.loads((pasta/"catalogo.json").read_text(encoding="utf-8"))
        if meta["referencia"]!=ref.isoformat() or meta["origem"]!=PORTAL:raise ValueError("Origem ou referência divergente.")
        item=meta["recursos"].get(tipo)
        if not item:continue
        nome=item["arquivo"]
        if Path(nome).name!=nome or not nome.endswith(".csv"):raise ValueError("Arquivo inespecífico.")
        f=pasta/nome
        if f.is_symlink() or f.stat().st_size>25_000_000:raise ValueError("Arquivo fora dos limites.")
        dados=f.read_bytes()
        if hashlib.sha256(dados).hexdigest()!=item["sha256"]:raise ValueError("CSV diferente da publicação conferida.")
        return ref,item,dados
    raise ValueError("Sem publicação local para este recurso e data.")

def ler(tipo, local, hoje):
    ref,item,dados=arquivo(tipo,hoje)
    tabela=csv.DictReader(io.StringIO(dados.decode("utf-8-sig"), newline=""),delimiter=";")
    campos=CAMPOS[tipo]
    cab=tabela.fieldnames or []
    if len(cab)!=len(set(cab)) or not set(campos)<=set(cab):raise ValueError("Cabeçalho incompatível.")
    cnpj=re.sub(r"[./ -]","",str(local.get("cnpj","")))
    if not re.fullmatch(r"\d{14}",cnpj):raise ValueError("CNPJ não confirmado.")
    linhas=[]
    for r in tabela:
        if re.sub(r"[./ -]","",r[campos[0]] or "")!=cnpj:continue
        if None in r or not all(r.get(k) is not None for k in campos):raise ValueError("Linha incompleta.")
        if r[campos[1]].strip()!=local["uf"] or not igual(r[campos[2]],local["municipio"],local["uf"]):
            raise ValueError("Nome ou UF diverge do CNPJ.")
        linhas.append([r[k].strip() for k in campos[3:]])
    if not linhas:raise ValueError("O recorte não contém este CNPJ.")
    origem=f"CSV CADPREV · {item['arquivo']} · referência {ref:%d/%m/%Y} — {PORTAL}"
    return ref,linhas,origem

def data(s):
    if s in ("","NULL"):return None
    if "/" in s:return datetime.strptime(s,"%d/%m/%Y").date()
    return datetime.fromisoformat(s).date()

def identidade(local):
    c=re.sub(r"\D","",local["cnpj"])
    return f"{local['municipio']}/{local['uf']} · CNPJ {c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}"

def recuperar(tipo, local, hoje=None):
    hoje=hoje or hoje_brasilia_125()
    ref,linhas,origem=ler(tipo,local,hoje)
    fontes=[origem]
    ressalvas=["A API não confirmou a situação na data da consulta. O CSV documenta apenas a data-base indicada."]
    regime="A esclarecer"
    if tipo=="crp":
        if len(linhas)!=1:raise ValueError("CRPs múltiplos exigem conferência.")
        numero,emissao,validade,forma,estado=linhas[0]
        inicio,fim=data(emissao),data(validade)
        if not (inicio and fim and inicio<=min(ref,fim) and re.fullmatch(r"[\d./-]+",numero)
                and chave(forma) in {"administrativo","judicial"} and chave(estado) in {"valido","vencido"}):
            raise ValueError("Dados do certificado não confirmados.")
        resposta=(f"CRP {numero} · {forma} · campo de situação no arquivo de {ref:%d/%m/%Y} · {estado}.\n"
                  f"Emissão · {inicio:%d/%m/%Y} · validade indicada até {fim:%d/%m/%Y}.")
        if fim<hoje:resposta+=" O prazo indicado já terminou."
        ressalvas.append("Verificar renovação, suspensão ou cancelamento na fonte atual antes de usar o certificado.")
    else:
        if any(t[0] not in {"RPPS","RGPS","RPPS em Extinção"} for t in linhas):
            raise ValueError("Regime de cadastro desconhecido.")
        if tipo=="regime":
            if len({t[0] for t in linhas})!=1:raise ValueError("Regimes conflitantes para o mesmo ente.")
            regime=linhas[0][0].split()[0]
            resposta=f"{local['municipio']}/{local['uf']} · {linhas[0][0]} no cadastro de {ref:%d/%m/%Y}."
        else:
            grupos={}
            for reg,ini,fim,doc,num,dia in linhas:
                ini,fim,dia=data(ini),data(fim),data(dia)
                if not ini or (fim and fim<ini):raise ValueError("Período cadastral inconsistente.")
                if ini>ref:continue
                ato=f"{doc} nº {num}" if doc not in ("","NULL") and num not in ("","NULL") else "Ato sem identificação completa"
                grupos.setdefault((ini,fim or date.max,reg),set()).add((dia or date.max,ato))
            if not grupos:raise ValueError("Nenhum período até a data-base.")
            regime=" e ".join(sorted({k[2].split()[0] for k in grupos}))
            partes=[f"Registros encontrados: {len(linhas)}. Períodos cadastrados: {len(grupos)}."]
            for (ini,fim,reg),atos in sorted(grupos.items()):
                ate=f"a {fim:%d/%m/%Y}" if fim!=date.max else "— sem data final cadastrada"
                partes.append(f"{ini:%d/%m/%Y} {ate} — {reg}")
                for dia,ato in sorted(atos):
                    partes.append(f"  • {ato} ({dia:%d/%m/%Y}) — referência cadastral" if dia!=date.max else "  • "+ato+" (data não informada)")
            resposta="\n".join(partes)
            ressalvas.append("Os atos são referências do cadastro. A associação ao período não comprova criação ou vigência jurídica.")
    texto=(identidade(local)+f"\nCADPREV · base de {ref:%d/%m/%Y}\n"+resposta+
           f"\nData da consulta: {hoje:%d/%m/%Y}.")
    if tipo=="regime":
        # A classificação vem da única linha validada. Preservar o estado de extinção.
        nome=f"{local['municipio']}/{local['uf']}"
        texto=(f"O regime de {nome} é {linhas[0][0]} no cadastro de {ref:%d/%m/%Y}.\n"
               f"Fonte · CADPREV · CSV de {ref:%d/%m/%Y}\n{identidade(local)}\nData da consulta: {hoje:%d/%m/%Y}.")
    return dict(resposta=texto, regime=regime,fontes=fontes,limitacoes=ressalvas),dict(
        base_csv_95=ref.isoformat(), recurso_csv_95=tipo, fonte_csv_95=origem, fontes=fontes)

def sem_rodape_generico(obj,apoio):
    def limpar(valor):
        return "\n".join(l for l in valor.splitlines() if not l.startswith("Base CSV CADPREV"))
    meta=dict(apoio)
    if meta.get("rodape_cadprev"):meta["rodape_cadprev"]=limpar(meta["rodape_cadprev"])
    return obj.model_copy(update={"resposta":limpar(obj.resposta)}).model_dump_json(),meta

def complementar(tipo, texto, apoio, modelo):
    """Conserva a primeira leitura íntegra e não corrige contradições com informação antiga."""
    local=apoio.get("ente")
    if not local or tipo not in ("regime","crp"):return texto,apoio
    obj=modelo.model_validate_json(texto)
    if not re.search("Consulta inconclusiva|Nenhum (?:registro de histórico|CRP) localizado",obj.resposta,re.I):
        return sem_rodape_generico(obj,apoio)
    erro=chave(" ".join(obj.limitacoes))
    if any(s in erro for s in ("diverg","inconsisten","contradit","cnpj solicitado","repetid","sem numero","mais de um","incompativ","periodo invalido","cnpj diferente")):return sem_rodape_generico(obj,apoio)
    try:
        dados,extra=recuperar("historico" if tipo=="regime" else "crp",local)
    except (ValueError,OSError,KeyError,csv.Error) as exc:
        return sem_rodape_generico(obj.model_copy(update={"limitacoes":obj.limitacoes+["CSV sem confirmação · "+str(exc)]}),apoio)
    dados["limitacoes"]+=obj.limitacoes
    return obj.model_copy(update=dados).model_dump_json(),{**apoio,**extra,"rodape_cadprev":dados["resposta"].splitlines()[-1]}

def conferir_recorte(m, tipo, resposta):
    d=m.artifact if isinstance(m.artifact,dict) else {}
    if d.get("recurso_csv_95")!=tipo or not resposta or d.get("fonte_csv_95") not in resposta.fontes:return False
    try:
        dia=datetime.strptime(re.search(r"Data da consulta: (\d\d/\d\d/\d{4})",resposta.resposta)[1],"%d/%m/%Y").date()
        dados,meta=recuperar(tipo,d["ente"],dia)
    except (TypeError,OSError,ValueError,KeyError,csv.Error):return False
    return (dados["resposta"]==resposta.resposta and dados["regime"]==resposta.regime and
            meta["base_csv_95"]==d.get("base_csv_95") and meta["fonte_csv_95"] in resposta.fontes)



def prova_regime(m,tipo,resposta):
    """Resumir somente campos originais do CSV que gerou o relatório. Sem linhas de outros entes."""
    if tipo not in ("regime","historico") or not conferir_recorte(m,tipo,resposta):
        return None
    local=m.artifact["ente"]
    hoje=datetime.strptime(re.search(r"Data da consulta: (\d\d/\d\d/\d{4})",resposta.resposta)[1],"%d/%m/%Y").date()
    ref,linhas,fonte=ler(tipo,local,hoje)
    if fonte!=m.artifact["fonte_csv_95"] or ref.isoformat()!=m.artifact["base_csv_95"]:return None
    periodos=[]
    for linha in linhas:
        item={"REGIME":linha[0]}
        if tipo=="historico":
            if data(linha[1])>ref:continue
            item.update(inicio=linha[1],fim=linha[2] or None)
        if item not in periodos:periodos.append(item)
    if not periodos or len(periodos)>80:return None
    return dict(ente=identidade(local),UF=local["uf"],CNPJ=local["cnpj"],
        data_base=ref.isoformat(),periodos=periodos,registros=len(linhas))

from .ajustes_125 import hoje as hoje_brasilia_125
