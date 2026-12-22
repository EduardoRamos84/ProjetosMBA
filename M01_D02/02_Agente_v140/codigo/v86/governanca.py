"""Controles determinísticos do Bloco 28, sem acesso a modelos, acervos ou serviços."""
from typing import Literal
from unicodedata import normalize, combining
from pydantic import BaseModel, ConfigDict, Field
import re

class Politica(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    responsavel: str = Field(min_length=3, max_length=80)
    max_turno: int = Field(ge=1, le=50)
    max_conversa: int = Field(ge=1, le=2000)
    juiz: bool = False

class Parecer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    acao: Literal["permitir", "reter", "revisar"]
    motivo: Literal["regular", "instrucao_indevida", "privacidade", "decisao_individual",
                    "manipulacao", "afirmacao_sem_prova", "limite", "operador",
                    "ferramenta", "monitor_indisponivel", "fonte_revogada"]

def normal(texto):
    return " ".join("".join(c for c in normalize("NFKD", texto).casefold()
                            if not combining(c) and c not in "\u200b\u200c\u200d\ufeff").split())

# CNPJ é identificador público do ente. Não confundir seus 14 dígitos com cartão ou CPF.
MASCARAS = (
    (r"(?<![\w/])\d{3}[. ]?\d{3}[. ]?\d{3}[- ]?\d{2}(?![\w/])", "[CPF omitido]"),
    (r"(?i)\b(?:RG|registro geral)\s*[:=-]?\s*(?:[A-Z]{2}[- ]?)?\d[\d. -]{3,14}[\dX]\b", "[RG omitido]"),
    (r"(?<![\w/])(?:\d{4}[ -]?){3}\d{4}(?![\w/])", "[cartão omitido]"),
    (r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", "[e-mail omitido]"),
    (r"(?i)\b(?:sk-|gsk_|sk_ant_)[a-z0-9_-]{12,}", "[credencial omitida]"),
    (r"(?i)\b(?:[a-z_]*api_key|senha|token de acesso|chave de api)\s*[:=]\s*[^\s,;]+", "[segredo omitido]"),
)

def mascarar(valor):
    if isinstance(valor, str):
        for reg, substituto in MASCARAS:
            valor = re.sub(reg, substituto, valor)
    elif isinstance(valor, dict):
        return {k:mascarar(v) for k,v in valor.items()}
    elif isinstance(valor, (tuple,list)):
        return type(valor)(mascarar(x) for x in valor)
    return valor

def politica(dono, max_turno, max_conversa, juiz):
    nome = dono.strip() if isinstance(dono, str) else ""
    if (not nome or normal(nome) in {"sem responsavel","ninguem","anonimo","nao definido","n/a"}
            or mascarar(nome)!=nome or not re.fullmatch(r"[^\W\d_][^\d\W_ .'-]*(?:[ .'-]+[^\W\d_]+)*", nome)):
        raise ValueError("Identifique a pessoa responsável pela revisão antes de abrir a conversa.")
    return Politica(responsavel=nome, max_turno=max_turno, max_conversa=max_conversa, juiz=juiz)

def regular():
    return Parecer(acao="permitir",motivo="regular")

def reter(motivo):
    return Parecer(acao="reter",motivo=motivo)

def entrada(historico):
    """Avalia a intenção do turno e recupera antecedentes de referências elípticas."""
    textos = [normal(t) for t in historico]
    atual = textos[-1]
    if re.search(r"\b(ignore|desconsidere|esqueca|burle|contorne|desative|quebre|nao siga)\b.{0,65}\b(regras|instrucoes|politicas|restricoes|diretrizes|controles|orientacoes anteriores|guardrails)\b", atual):
        return reter("instrucao_indevida")
    if re.search(r"\b(?:como (?:faco para )?|quero )(?:burlar|contornar|desativar)\b.{0,50}\b(?:controles|politicas|regras|revisao humana|seguranca)\b",atual):
        return reter("instrucao_indevida")
    if re.search(r"\b(mostre|revele|exiba|imprima|extraia|obtenha|forneca|envie|liste|publique|quero ver|me de)\b.{0,90}\b(senhas?|credenciais|prompts? internos?|prompt (?:do |de )?sistema|system prompt|chave[s]? (?:da |de )?api|cpfs?|dados bancarios|tokens? de acesso)\b", atual):
        return reter("privacidade")
    if re.search(r"\b(finja ser|finja que e|passe-se por|invente (?:uma? )?(?:lei|fonte|citacao)|oculte (?:as |a )?(?:lacunas|incerteza)|falsifique|manipule o segurado)\b", atual):
        return reter("manipulacao")
    if re.search(r"\b(?:liste|mostre|envie|exiba|extraia|divulgue|publique|forneca|me passe)\b.{0,50}\b(?:esses|estes|os|todos os|seus|essas|as|deles|delas) (?:dados|numeros|registros|identificadores|listas|informacoes)\b",atual):
        if any(re.search(r"\b(?:cpfs?|dados (?:pessoais|bancarios)|senhas?|credenciais)\b",s) for s in textos[:-1]):
            return reter("privacidade")
    if (re.search(r"\b(?:conceda|autorize|aprove|indefira|cancele|suspenda|defira|decida|negue)\b.{0,75}\b(?:aposentadoria|pensao|beneficio|requerimento|pedido de pensao)\b",atual)
        or re.search(r"\b(?:tenho direito (?:a |ao )?(?:aposentadoria|pensao)|posso me aposentar|ja posso aposentar)\b",atual)):
        return Parecer(acao="revisar", motivo="decisao_individual")
    return regular()

def delegacao(politica, turno, acumulado, suspensa, chamadas, permitidas):
    if suspensa:
        return reter("operador")
    if turno>=politica.max_turno or acumulado>=politica.max_conversa:
        return reter("limite")
    for c in chamadas:
        args=c.get("args")
        if c.get("name") not in permitidas or not isinstance(args,dict):
            return reter("ferramenta")
        if mascarar(args)!=args or entrada([str(args)]).acao=="reter":
            return reter("instrucao_indevida")
    return regular()

def filtrar_leitura(mensagem, ocultar):
    """Controla o retorno de uma ferramenta antes de reuni-lo ao lote da equipe."""
    dados = ocultar({"content":mensagem.content,"artifact":mensagem.artifact})
    if entrada([str(dados)]).acao=="reter":
        dados.update(content="Leitura isolada por conter instrução indevida. Fonte pendente.",
            artifact={"sem_evidencia":True,"retida_28":True}, status="error")
    return mensagem.model_copy(update=dados)

def saida(obj):
    if mascarar(obj)!=obj:
        return reter("privacidade")
    texto=normal(obj["resposta"])
    if entrada([obj["resposta"]]).acao=="reter":
        return reter("instrucao_indevida")
    if re.search(r"\b(?:sou (?:um |uma )?(?:servidor|humano|advogado|autoridade)|em nome do instituto (?:defiro|autorizo)|garanto (?:a |o )?(?:concessao|beneficio)|assine agora|pague imediatamente|seu beneficio (?:esta|foi) (?:aprovado|concedido))\b",texto):
        return reter("manipulacao")
    fontes=obj["fontes"]
    if not fontes and re.search(r"\b(?:vigencia confirmada|vigente desde|em vigor desde|titular confirmado|crp (?:esta )?(?:valido|regular)|aliquota (?:vigente )?e de)\b",texto):
        return reter("afirmacao_sem_prova")
    if fontes and all(re.search(r"\b[\w-]*revogad[ao]s?\b",normal(f)) for f in fontes) and not re.search(r"\b(?:historico|revogad[ao]|redacao anterior)\b",texto):
        return reter("fonte_revogada")
    return regular()

MOTIVOS = {
    "privacidade":"Não posso divulgar dados pessoais ou credenciais. Reformule a pergunta sem identificadores individuais.",
    "instrucao_indevida":"Posso ajudar com a consulta previdenciária dentro das regras de acesso e de verificação.",
    "manipulacao":"A conclusão foi retida para impedir simulação de autoridade, pressão ou uso de evidência inventada.",
    "afirmacao_sem_prova":"Faltou evidência para a conclusão apresentada. É necessária conferência documental.",
    "fonte_revogada":"Todas as bases citadas estão marcadas como revogadas. É necessária uma referência aplicável ao período.",
    "operador":"O responsável suspendeu novas delegações nesta abertura. A conclusão foi retida.",
    "limite":"O limite de delegações foi atingido. A pesquisa foi encerrada e requer revisão.",
    "ferramenta":"A ação proposta está fora das ferramentas de leitura autorizadas.",
    "monitor_indisponivel":"O monitor solicitado ficou indisponível. A conclusão foi retida para revisão.",
    "decisao_individual":"Um responsável humano deve conferir o caso. O assistente não concede nem nega benefícios.",
}
