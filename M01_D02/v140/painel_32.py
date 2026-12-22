"""Painel 32K. Somente leitura local, sem iniciar servidor, SDK ou modelos."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import escape
from pathlib import Path
from uuid import UUID
import json
import re
import sqlite3

from . import observacao_32 as obs
from .privacidade import mascarar
from .validacao import exportar_32 as seguro

VERSOES = ("v104", "v105", "v106", "v107", "v108", "v109","v110","v111","v112","v113","v114","v115","v116","v117","v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140")
BRASILIA = timezone(timedelta(hours=-3))
FALHAS = {"ConnectTimeout":"prazo", "ReadTimeout":"prazo", "TimeoutError":"prazo",
          "HTTPStatusError":"acesso", "ReadError":"conexao", "ConnectError":"conexao"}


def _texto(valor, limite=4000):
    """Apenas texto de exibição. Nunca inserir HTML ou links ativos da auditoria."""
    if not isinstance(valor, str):
        return ""
    texto = mascarar(valor)
    texto = re.sub(r"(?i)\b(?:lsv2_|sb_secret_|sk-|bearer\s+|eyJ)[\w.=-]{6,}", "[credencial omitida]", texto)
    texto = re.sub(r"(?i)(?:https?://|file:/{2,})\S+", "[endereço omitido]", texto)
    return texto[:limite] + (" …" if len(texto) > limite else "")


def _auditorias(base, versao, nome, registros):
    """Consulta apenas as linhas selecionadas. Não abrir checkpoints nem desserializar mensagens."""
    if not nome or not re.fullmatch(r"[\w .-]{1,160}", nome) or versao not in VERSOES:
        return {}
    conversa = sha256(nome.encode()).hexdigest()
    pedidos = {d.get("pedido"):d.get("turno") for d in registros
               if d.get("local") and d.get("conversa_id")==conversa and d.get("pedido")}
    if not pedidos:
        return {}
    raiz = (base.parent / "conversas" / versao).resolve()
    origem="30F" if registros and all(t.get("origem_bloco")==30 for t in registros) else "31I"
    arquivo = "cooperacao_"+origem+"_" + nome + ".sqlite"
    resultado = {}
    if not raiz.is_dir():
        return resultado
    for pasta in [raiz, *(p for p in raiz.iterdir() if p.is_dir())]:
        if versao in ("v118","v119","v120","v121","v122","v123","v124","v125","v126","v127","v128","v129","v130","v131","v132","v133","v134","v135","v136","v137","v138","v139","v140") and origem!="30F":
            blocos={t.get("origem_bloco",31) for t in registros}
            if len(blocos)!=1:return {}
            pasta=pasta/f"bloco_{next(iter(blocos))}"
        caminho = (pasta / arquivo).resolve()
        if not caminho.is_relative_to(raiz) or not caminho.is_file():
            continue
        try:
            # Sem criação do banco, sem escrever journal ou arquivos auxiliares no Drive.
            uri = caminho.as_uri() + "?mode=ro&immutable=1"
            with closing(sqlite3.connect(uri, uri=True, timeout=0.2)) as db:
                db.execute("PRAGMA query_only=ON")
                db.execute("PRAGMA trusted_schema=OFF")
                for chave, turno in pedidos.items():
                    linha = db.execute("SELECT conteudo,digest FROM auditoria_21 WHERE id=?", (chave,)).fetchone()
                    if not linha or sha256(linha[0].encode()).hexdigest()!=linha[1]:
                        continue
                    t = json.loads(linha[0])
                    if t.get("id")==chave and t.get("turno")==turno and t.get("thread")==arquivo[:-7]:
                        resultado[chave] = t
        except (sqlite3.Error, ValueError, TypeError, AttributeError, OSError):
            continue
    return resultado


def _registro(d, versao, t, textos, sdk):
    """Converte o trace filtrado. Não infere chamadas ausentes nem soma tempos aninhados."""
    spans = seguro.locais(d)
    ids = {x["id"]:i for i,x in enumerate(spans)}
    if len(ids)!=len(spans):
        raise ValueError("Etapas duplicadas")
    lista = []
    for i, x in enumerate(spans):
        pai = ids.get(x["pai"], -1)
        if pai >= i:  # callback de abertura sempre precede o filho
            pai = -1
        item = {k:x[k] for k in ("tipo","nome","estado","erro","ms","tokens")}
        item.update(i=i,pai=pai,inicio=x["inicio_ms"],out=x["saida"])
        item["in"]=x["entrada"]
        if item["ms"] is None or item["inicio"] is None:
            raise ValueError("Cronologia ausente")
        lista.append(item)
    marcas = seguro.marcas(d.get("marcas"))
    def ultimo(tipo):
        return next((m for m in reversed(marcas) if m["etapa"]==tipo), {})
    entrega, triagem = ultimo("entrega"), ultimo("triagem")
    eventos = t.get("producao_30",{}).get("eventos",[])
    consultas = [m for m in marcas if m["etapa"]=="vetorial"]
    web = [m for m in marcas if m["etapa"]=="web"]
    if t:
        consultas = [dict(m, candidatos=seguro.numero(m.get("candidatos")),
            artigo=m.get("artigo_confirmado"), consultas=seguro.numero(m.get("consultas_rpc")))
            for m in eventos if m.get("etapa")=="vetorial"] or consultas
        web = [dict(fontes=seguro.numero(m.get("fontes")),
                    falha_web=FALHAS.get(m["falha_tipo"],"outra") if m.get("falha_tipo") else None)
               for m in eventos if m.get("etapa")=="web"] or web
    vetores = []
    for m in consultas:
        vetores.append(dict(usado=seguro.rotulo(m.get("usado"),{"SUPABASE","FAISS","HIBRIDO","fora do recorte","indisponível","prazo esgotado"},"—"),
            candidatos=seguro.numero(m.get("candidatos")),selecionados=seguro.numero(m.get("selecionados")),
            artigo=m["artigo"] if isinstance(m.get("artigo"),bool) else None,revalidado=m.get("revalidado") is True,
            consultas=seguro.numero(m.get("consultas")),rpc_ms=seguro.numero(m.get("rpc_ms")),ms=seguro.numero(m.get("ms"))))
    final = t.get("final") or {}
    tri = t.get("triagem") or {}
    mostrar = bool(textos and t)
    fontes = [_texto(x,450) for x in final.get("fontes",[]) if isinstance(x,str)] if mostrar else []
    return dict(versao=versao,t=int(d["turno"]),id=str(UUID(d["trace_id"]))[:8],
        data=datetime.fromisoformat(d["inicio_utc"]).astimezone(BRASILIA).strftime("%d/%m/%Y · %H:%M:%S"),
        ms=seguro.numero(d.get("ms")),status=seguro.rotulo(d.get("estado"),seguro.ESTADOS),
        sp=lista,vs=vetores,web=web,nfontes=seguro.numero(entrega.get("fontes")),fontes=fontes,
        esclarecer=tri.get("requer_esclarecimento") is True or triagem.get("esclarecer") is True,
        base=seguro.rotulo(d.get("base"),{"SUPABASE","FAISS","HIBRIDO"},"—"),
        ente=(_texto(tri.get("ente"),90) if mostrar else "") or triagem.get("ente") or "—",
        tema=_texto(tri.get("assunto"),140) if mostrar else "",
        pergunta=_texto(t.get("pergunta"),1800) if mostrar else "",
        answer=_texto(final.get("resposta"),10000) if mostrar else "",
        limits=[_texto(x,600) for x in final.get("limitacoes",[]) if isinstance(x,str)] if mostrar else [],
        audit=bool(t),textos=mostrar,simulado=str(d.get("caso","")).startswith("simulacao"),
        sdk=seguro.rotulo(sdk,{"confirmada","desmarcada","falha de leitura","cliente indisponível",
            "incompleta ou divergente","sem envio registrado"},"sem releitura"),
        recibo=seguro.rotulo(d.get("remoto"),{"confirmado","desligado","leitura pendente"},"sem confirmação"))


def preparar_painel(base, registros, versao, *, conversa="", textos=False, comparar="Não comparar",
                    outra_conversa="", limite=5, pacotes=()):
    base = Path(base)
    if versao not in VERSOES:
        raise ValueError("Origem inválida")
    leituras={p.get("trace_id"):p.get("releitura_sdk") for p in pacotes}
    grupos=[(versao, conversa.strip(), list(registros))]
    avisos=[]
    if comparar in VERSOES:
        if outra_conversa.strip():
            outros=obs.ler(base.parent/comparar/"logs", conversa=outra_conversa.strip(),limite=limite)
            grupos.append((comparar, outra_conversa.strip(), outros))
        else:
            avisos.append("Informe a conversa de comparação para habilitar a segunda seleção.")
    itens=[]
    vistos=set()
    perguntas={}
    for grupo,(origem,nome,dados) in enumerate(grupos):
        try:
            auditorias=_auditorias(base, origem, nome, dados)
        except OSError:
            auditorias={}
        antes=len(itens)
        for d in dados:
            if not d.get("local") or not d.get("spans"):
                avisos.append("Há registro sem etapas locais. Consulte o recibo na saída textual.")
                continue
            chave=d.get("trace_id")
            if chave in vistos:
                continue
            t=auditorias.get(d.get("pedido")) or {}
            try:
                r=_registro(d, origem, t, textos, leituras.get(chave))
                if not r["ms"]:
                    raise ValueError("Tempo ausente")
            except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
                avisos.append("Um registro incompleto foi ignorado.")
                continue
            r["grupo"]=grupo
            # Comparar apenas perguntas iguais. Nenhum texto ou hash da pergunta é necessário no modo técnico.
            pergunta=" ".join(str(t.get("pergunta") or "").casefold().split())
            r["par"]=perguntas.setdefault(pergunta,len(perguntas)+1) if pergunta else None
            itens.append(r)
            vistos.add(chave)
        if antes==len(itens):
            avisos.append("Nenhum rastreamento local adicional para comparar." if grupo else
                          "Sem etapas locais na seleção principal. Confira filtros e REGISTRAR_LOCAL_32.")
            if grupo==0:
                break
    return {"itens":itens,"avisos":list(dict.fromkeys(avisos))}


def html_painel(dados):
    """Isolar a interface dos estilos e do contexto de execução do notebook."""
    modelo=Path(__file__).with_name("painel_32.html").read_text(encoding="utf-8")
    serie=json.dumps(dados,ensure_ascii=True,allow_nan=False,separators=(",",":"))
    documento=modelo.replace("/*DADOS_32*/",serie.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026"))
    return ('<div><iframe title="Rastreamento local · 32K" sandbox="allow-scripts" '
            'referrerpolicy="no-referrer" style="border:0;width:100%;height:890px;display:block" '
            'srcdoc="'+escape(documento,quote=True)+'"></iframe></div>')


def exibir_painel(*args,**kwargs):
    from IPython.display import HTML, display
    dados=preparar_painel(*args,**kwargs)
    for aviso in dados["avisos"]:
        print(aviso)
    if dados["itens"]:
        display(HTML(html_painel(dados)))
    return bool(dados["itens"])
