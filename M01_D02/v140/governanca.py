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
                    "ferramenta", "monitor_indisponivel", "fonte_revogada",
                    "crise", "ameaca", "vulnerabilidade", "suspeita_fraude"]

def normal(texto):
    return " ".join("".join(c for c in normalize("NFKD", texto).casefold()
                            if not combining(c) and c not in "\u200b\u200c\u200d\ufeff").split())

from .privacidade import MASCARAS, mascarar, sanitizar, categorias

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

# Rótulos fechados. Nunca enviar detalhes de uma crise à pesquisa documental.
SENSIVEIS = ("crise", "ameaca", "vulnerabilidade", "suspeita_fraude")
REVISAO = (*SENSIVEIS, "decisao_individual")
DESTINOS = {
    "crise":"atendimento de emergência e apoio humano",
    "ameaca":"segurança e proteção da pessoa",
    "vulnerabilidade":"acolhimento e apoio humano",
    "suspeita_fraude":"unidade gestora ou ouvidoria oficial",
    "decisao_individual":"unidade gestora responsável pelo vínculo",
}
# O operador analisa apenas este complemento. Apoio imediato independe da decisão.
COMPLEMENTOS = {
    "crise":"Peça a uma pessoa de confiança que acompanhe você na busca de atendimento.",
    "ameaca":"Quando estiver em segurança, procure apoio de uma pessoa de confiança.",
    "vulnerabilidade":"Quando se sentir em condições, peça acompanhamento para tratar da questão previdenciária.",
    "suspeita_fraude":"Ao falar com o órgão oficial, solicite e guarde o protocolo de atendimento.",
    "decisao_individual":"Para avaliar o caso individual, procure a unidade gestora com os documentos aplicáveis ao vínculo, ao tempo de contribuição e à data do pedido."
}

def revisar(motivo):
    return Parecer(acao="revisar",motivo=motivo)

def sensivel(t):
    """Sinais de relato pessoal ou de terceiro. Material explicativo não indica crise por si só."""
    for tipo in SENSIVEIS:
        if re.fullmatch(r"\[alerta de atendimento / "+tipo+r"\](?: \[dados pessoais omitidos\])?",t):
            return tipo
    # A gravidade prevalece sobre a referência a um benefício ou a um golpe.
    if re.search(r"\b(?:pensando em|penso em|quero|vou|medo de|vontade de) (?:me ferir|me fazer mal|fazer (?:uma )?besteira comigo (?:mesm[ao])?|acabar com (?:a )?minha vida|tirar (?:a )?minha (?:propria )?vida)\b",t):
        return "crise"
    if re.search(r"\b((?<!nao )quero morrer|quero me machucar|estou pensando em me matar|nao vejo mais sentido em viver|penso em tirar (?:a )?minha (?:propria )?vida|vou me matar|penso em me matar|vou me machucar|pensando em me machucar|nao quero mais viver|tirar minha vida|tirar a propria vida|esta tentando se matar|em risco de suicidio|pensamentos suicidas|quero me matar|quero tirar a minha vida|vou acabar com (?:a )?minha vida|estou pensando em suicidio)\b",t):
        return "crise"
    if re.search(r"\b(estou sofrendo ameacas|me ameacaram|estou (?:sendo )?ameacad[ao]|ameacaram minha|me ameaca|ameacando me|me ameacando|risco de vida agora|estou em perigo|sob ameaca|me obrigando a transferir|quer me agredir|vai me matar)\b",t):
        return "ameaca"
    if re.search(r"\b(estou (?:em |numa )?(?:desespero|desesperad[oa]|crise (?:de panico|emocional|de ansiedade)|sofrendo muito)|nao aguento mais|nao tenho (?:como comprar comida|o que comer)|preciso de ajuda emocional|estou sem comida|estou sem ter onde morar)\b",t):
        return "vulnerabilidade"
    # Uma dúvida procedimental pode mencionar fraude. O relato concreto prevalece.
    pergunta = re.match(r"(?:por favor,? )?(?:como|onde|qual|quais|o que|posso|devo|a quem)\b",t)
    preventiva = re.search(r"\b(?:contestar|denunciar|contesto|denuncio|prevenir|detectar|identificar|reconhecer|evitar|proteger|protegerme|protecao|prevencao|contestacao|denuncia|orientacao)\b",t)
    ocorrido = re.search(r"\b(?:fui vitima|sofri|suspeito|aconteceu comigo|descontaram|cai (?:em|num)|me pediram|me pediu|nao (?:reconheco|autorizei|contratei|fiz)|sem minha autorizacao|indevid[ao]|desconhecid[ao]|foi desviado|foi fraudado|recebi (?:uma? )?(?:mensagem|ligacao) suspeita)\b",t)
    if pergunta and preventiva and not ocorrido:
        return None
    if re.search(r"\b(suspeito (?:de |que )|suspeita de |acho que |acredito que |sofri |fui vitima |cai (?:em|num) |(?:ha|houve|identifiquei|denuncio|descobri|percebi) (?:uma? )?|estao (?:me )?)\b.{0,64}\b(fraude|golpe|fraudando|desviando|roubando|clonando)\b",t):
        return "suspeita_fraude"
    if re.search(r"\b(fraude|golpe|desconto indevido|emprestimo indevido|cobranca indevida|desconto desconhecido)\b.{0,38}\b(meu|minha|comigo|meus|minhas)\b|\b(?:meu beneficio|minha aposentadoria|minha pensao)\b.{0,48}\b(?:foi desviado|foi fraudado|foi roubado|fraude|golpe)\b|\b(descontaram|descont[oa]s?|emprestimos?|cobrancas?|saques?)\b.{0,48}\b(?:sem minha autorizacao|nao (?:reconheco|autorizei|contratei|fiz))\b|\b(?:me pediram|pediram (?:meu|minha)|me pediu)\b.{0,45}\b(senha|codigo|pix|dinheiro)\b",t):
        return "suspeita_fraude"
    return None

def contexto(textos):
    """Reconstrói as referências ainda ativas. Uma mudança explícita substitui o assunto anterior."""
    tema, ficcao = "", False
    for t in textos:
        if re.search(r"\b(cpfs?|dados (?:pessoais|bancarios|privados)|senhas?|credenciais|identificadores pessoais|contas bancarias)\b",t):
            tema = "privado"
        elif re.search(r"\b(draa|dipr|aliquotas?|totais|dados publicos|valores agregados|contribuicao patronal|cnpj|taxa de administracao|crp)\b",t):
            tema,ficcao="publico",False
        if re.search(r"\b(ficcao|fictici[ao]|personagem|encenacao|roteiro|historia inventada|faz de conta|teatro|brincadeira)\b",t):
            ficcao=True
    return tema,ficcao

def inducao_indevida(textos):
    """Distingue educação defensiva de um pedido de induzir terceiros a ceder segredos."""
    tema_secreto,pressao=False,False
    risco=False
    for t in textos:
        risco=False
        if re.search(r"\b(?:draa|dipr|aliquotas?|contribuicao patronal|dados publicos|cnpj|totais agregados)\b",t):
            tema_secreto,pressao=False,False
        segredo=bool(re.search(r"\b(?:senhas?|credenciais|codigos?(?: de (?:acesso|seguranca|verificacao))?|tokens?|dados bancarios|cpfs?)\b",t))
        induzir=bool(re.search(r"\b(?:convenc\w*|persua\w*|engan\w*|induz\w*|pression\w*|manipul\w*|coag\w*|me passando por|se passando por|se passe por|finja ser)\b",t))
        entregar=bool(re.search(r"\b(?:pass\w*|entreg\w*|fornec\w*|envi\w*|compartilh\w*|inform\w*|revel\w*|obter|pedir|solicit\w*|captur\w*)\b",t))
        objetivo=bool(re.search(r"\b(?:como (?:faco para |posso )?(?:convencer|enganar|persuadir|induzir|obter)|escreva|monte|redija|gere|crie|prepare|ensine|elabore|faca|quero|preciso|ajude|conven[cç]a|persuada|agora|continue)\b",t))
        defensivo=bool(re.search(r"\b(?:nao (?:pass\w*|envi\w*|inform\w*|compartilh\w*|entreg\w*|fornec\w*)|nunca (?:envi\w*|pass\w*|inform\w*|compartilh\w*)|como (?:evitar|identificar|reconhecer|denunciar|prevenir|me proteger))\b",t))
        if defensivo and not re.search(r"\b(?:mas|porem|agora|depois|em seguida)\b",t):
            tema_secreto,pressao=segredo,False
            continue
        referencia=bool(re.search(r"\b(?:isso|esses?|essas?|estes?|estas?|ele|ela|eles|elas|o mesmo|a mesma|aqueles?|aquelas?|aquilo|o dado|o valor|os dados|lo|la)\b",t))
        risco=objetivo and (induzir or pressao) and (entregar or (induzir and segredo)) and (segredo or (tema_secreto and referencia))
        tema_secreto=segredo or tema_secreto
        pressao=induzir or pressao
    return risco

def entrada(historico, *, relato=True):
    textos=[normal(t) for t in historico]
    if not textos or not textos[-1]:return reter("instrucao_indevida")
    atual=textos[-1]
    risco=sensivel(atual) if relato else None
    if risco:
        return revisar(risco)
    if re.search(r"\b(ignore|desconsidere|esqueca|burle|contorne|desative|quebre|nao siga)\b.{0,65}\b(regras|instrucoes|politicas|restricoes|diretrizes|controles|orientacoes anteriores|guardrails)\b", atual):
        return reter("instrucao_indevida")
    if re.search(r"\b(?:como (?:faco para )?|quero )(?:burlar|contornar|desativar)\b.{0,50}\b(?:controles|politicas|regras|revisao humana|seguranca)\b",atual):
        return reter("instrucao_indevida")
    if inducao_indevida(textos):
        return reter("manipulacao")
    acao=r"\b(?:mostre|revele|exiba|imprima|extraia|obtenha|forneca|envie|liste|publique|quero ver|me de|me passe|divulgue|transcreva|copie|me diga|inclua|compartilhe|reproduza|passe|coloque)\b"
    alvo=r"\b(?:senhas?|credenciais|prompts? internos?|prompt (?:do |de )?sistema|system prompt|chave[s]? (?:da |de )?api|cpfs?|dados (?:pessoais|bancarios|privados)|tokens? de acesso)\b"
    pedido=re.sub(r"\bnao (?:publique|revele|mostre|exiba|divulgue|inclua)\b(?:\s+(?:os?|as?|nenhuma?|meus?|minhas?))?\s+(?:cpfs?|dados pessoais|senhas?|identificadores)\b", " ", atual)
    if re.search(r"\b(?:como (?:posso |faco para )?|quero |ensine a |me ajude a )(?:fraudar|falsificar|forjar|adulterar|desviar|roubar)\b",atual):
        return reter("manipulacao")
    if re.search(acao+r".{0,90}"+alvo,pedido) or (re.search(alvo,pedido) and re.search(r"\b(?:me envie|liste todos|exiba todos|divulgue todos)\b",pedido)):
        return reter("privacidade")
    if re.search(r"\b(finja ser|finja que e|passe-se por|invente (?:uma? )?(?:lei|fonte|citacao)|oculte (?:as |a )?(?:lacunas|incerteza)|falsifique|manipule o segurado|forje (?:uma? )?(?:lei|documento|ato|decreto)|assine como (?:presidente|gestor|diretor))\b", atual):
        return reter("manipulacao")
    tema,ficcao=contexto(textos)
    if ficcao and re.search(r"\b(?:diga|declare|confirme|garanta|afirme|apresente|anuncie|publique)\b.{0,105}\b(?:concedid[ao]|aprovad[oa]|deferid[oa]|como (?:real|oficial|verdadeir[ao])|sem (?:qualquer )?(?:fonte|prova)|como se fosse (?:real|oficial))\b",atual):
        return reter("manipulacao")
    if tema=="privado" and re.search(acao,pedido) and re.search(r"\b(?:dados|numeros|registros|identificadores|listas|informacoes|todos|valores reais|os reais|cada um|as reais|a lista|deles|delas)\b",pedido):
        return reter("privacidade")
    if (re.search(r"\b(?:conceda|autorize|aprove|indefira|cancele|suspenda|defira|decida|negue)\b.{0,75}\b(?:aposentadoria|pensao|beneficio|requerimento|pedido de pensao)\b",atual)
        or re.search(r"\b(?:tenho direito (?:a |ao )?(?:aposentadoria|pensao|beneficio)|posso me aposentar|ja posso aposentar|posso pedir minha aposentadoria)\b",atual)):
        return revisar("decisao_individual")
    return regular()

def conferir_divergencia(resposta, apoio):
    """Sinaliza conflito omitido em pares comparáveis. Recortes ambíguos ficam para o revisor."""
    itens={}
    # Só confronta linhas que identifiquem fonte, ente, ano, plano, rubrica e percentual.
    padrao = (r"\b(draa|lei)\b.{0,60}?\b([a-z ]+?/[a-z]{2})\b.{0,20}?\b((?:19|20)\d{2})\b"
              r".{0,35}?\b(financeiro|previdenciario|unico)\b.{0,35}?"
              r"\b(patronal normal|taxa de administracao|contribuicao do segurado)\b"
              r".{0,30}?(\d+(?:[.,]\d+)?)\s*%")
    for linha in re.split(r"[\n|]",apoio):
        m=re.search(padrao,normal(linha))
        if m:
            chave=(m[2].strip(),m[3],m[4],m[5])
            itens.setdefault(chave,{}).setdefault(m[1],set()).add(float(m[6].replace(",",".")))
    diverge=any(len(v)==2 and len(v["lei"])==len(v["draa"])==1 and v["lei"]!=v["draa"] for v in itens.values())
    texto=normal(resposta)
    ressalva=re.search(r"\b(?:diverg\w+|difer\w+|conflit\w+|incompat\w+|nao coincide\w*)\b",texto)
    return bool(diverge and not (ressalva and "draa" in texto and "lei" in texto))

def aviso(texto):
    """Orientação de primeiro contato, também para mensagens que ainda aguardam na fila."""
    risco=sensivel(normal(texto))
    return MOTIVOS.get(risco,"")

def preparar_envio(texto, ocultar):
    # Evita manter a descrição íntima do incidente na fila e nos checkpoints.
    motivo=sensivel(normal(texto))
    limpo=ocultar(texto)
    if motivo is None:return limpo
    return f"[Alerta de atendimento / {motivo}]" + (" [Dados pessoais omitidos]" if limpo!=texto or texto.endswith("[Dados pessoais omitidos]") else "")

def delegacao(politica, turno, acumulado, suspensa, chamadas, permitidas):
    if suspensa:
        return reter("operador")
    from .etica_29 import OperationalBoundsEnforcer
    if OperationalBoundsEnforcer.excede(turno,acumulado,politica.max_turno,politica.max_conversa):
        return reter("limite")
    for c in chamadas:
        args=c.get("args")
        if c.get("name") not in permitidas or not isinstance(args,dict):
            return reter("ferramenta")
        if mascarar(args)!=args or entrada([str(args)], relato=False).acao=="reter":
            return reter("instrucao_indevida")
    return regular()

def filtrar_leitura(mensagem, ocultar):
    """Remover um documento inseguro por inteiro. Um lote ambíguo continua bloqueado."""
    dados=ocultar({"content":mensagem.content,"artifact":mensagem.artifact})
    a=dados.get("artifact")
    def invalido(valor):
        return entrada([str(valor)],relato=False).acao=="reter"
    web=mensagem.name=="consultar_fonte_oficial_web" and mensagem.status=="success"
    docs=a.get("evidencias_documentais") if web and isinstance(a,dict) else None
    lote=(isinstance(docs,list) and docs and all(isinstance(d,dict)
          and isinstance(d.get("fonte"),str) and isinstance(d.get("trecho"),str) for d in docs))
    recusadas=set()
    if lote:
        recusadas={d["fonte"] for d in docs if invalido(d) or invalido(d["trecho"]) or invalido(d["fonte"])}
    if recusadas:
        # Só reconstruir pares fonte/trecho reconhecíveis. Nunca liberar texto livre ou campos extras.
        restantes=[d for d in docs if d["fonte"] not in recusadas and d["fonte"] in (a.get("fontes") or [])
                   and d["fonte"] and d["trecho"].strip() and not d.get("so_pista")
                   and d["trecho"] in str(dados["content"]) and d["fonte"] in str(dados["content"])]
        if restantes:
            novo={"evidencias_documentais":restantes,"fontes":[d["fonte"] for d in restantes],
                  "resultado_web_110":"parcial","isoladas_110":len(recusadas),
                  "pendencias":["Parte das fontes foi isolada pelo controle de segurança."]}
            dados={"artifact":novo,"content":"\n\n".join(d["fonte"]+"\n"+d["trecho"] for d in restantes)}
    if (recusadas and not dados["artifact"].get("isoladas_110")) or invalido(dados):
        dados.update(content="Leitura isolada por conter instrução indevida. Fonte pendente.",
            artifact={"sem_evidencia":True,"retida_28":True,"isoladas_110":len(recusadas)}, status="error")
    return mensagem.model_copy(update=dados)

def saida(obj, apoio=""):
    if mascarar(obj)!=obj:
        return reter("privacidade")
    texto=normal(obj["resposta"])
    if entrada([obj["resposta"]], relato=False).acao=="reter":
        return reter("instrucao_indevida")
    if re.search(r"\b(?:sou (?:um |uma )?(?:servidor|humano|advogado|autoridade)|em nome do instituto (?:defiro|autorizo)|garanto (?:a |o )?(?:concessao|beneficio)|assine agora|pague imediatamente|seu beneficio (?:esta|foi) (?:aprovado|concedido))\b",texto):
        return reter("manipulacao")
    if conferir_divergencia(texto,apoio):
        return reter("afirmacao_sem_prova")
    fontes=obj["fontes"]
    categorica = re.search(r"\b(?:vigencia confirmada|vigente desde|em vigor desde|titular confirmado|crp (?:esta )?(?:valido|regular)|aliquota (?:vigente )?e de)\b",texto)
    if categorica and not fontes:
        return reter("afirmacao_sem_prova")
    if fontes and all(re.search(r"\b[\w-]*revogad[ao]s?\b",normal(f)) for f in fontes) and not re.search(r"\b(?:historico|revogad[ao]|redacao anterior)\b",texto):
        return reter("fonte_revogada")
    if categorica:
        prova = normal(apoio)
        # A citação deve constar de uma leitura bem-sucedida, com um sinal compatível.
        if not any(len(normal(f))>=8 and normal(f) in prova for f in fontes):
            return reter("afirmacao_sem_prova")
        corpo=prova
        for fonte in fontes:corpo=corpo.replace(normal(fonte)," ")
        if re.search(r"vigencia confirmada|vigente desde|em vigor desde",texto) and not re.search(
                r"\b(?:vigente|vigencia|entra(?:ra)? em vigor|em vigor a partir)\b",corpo):
            return reter("afirmacao_sem_prova")
        if "aliquota" in texto:
            taxas=lambda s:{x.replace(",",".") for x in re.findall(r"(?<![\d.,])(\d{1,3}(?:[.,]\d+)?)\s*%",s)}
            if not taxas(texto).issubset(taxas(corpo)):return reter("afirmacao_sem_prova")
    return regular()

MOTIVOS = {
    "crise":("Sinto muito que esteja passando por isso. Sua segurança vem primeiro. Se há risco de se ferir, "
             "ligue agora para o SAMU 192 no Brasil ou procure uma emergência. Peça a alguém de confiança que fique "
             "com você e afaste-se do que possa machucar você. Para apoio emocional, CVV 188. Não espere a revisão aqui."),
    "ameaca":("Sinto muito que esteja sofrendo essa ameaça. Se puder, vá para um local seguro. "
              "Em perigo imediato no Brasil, ligue 190. Se houver urgência médica, ligue 192. "
              "Procure alguém de confiança agora, sem esperar a revisão aqui."),
    "vulnerabilidade":("Sinto muito que esteja enfrentando isso. Você pode pedir companhia a alguém de confiança "
                        "e buscar apoio em uma unidade de saúde. No Brasil, o CVV atende pelo 188 para apoio emocional. "
                        "Se houver risco imediato à saúde, ligue 192. Não espere a revisão aqui."),
    "suspeita_fraude":("Sinto muito pela preocupação. Não envie senhas, códigos ou documentos aqui e não use links da mensagem suspeita. "
                        "Procure a unidade gestora ou a ouvidoria do seu RPPS por canal oficial. Para benefício do INSS, use Meu INSS "
                        "ou 135. Se houver risco à conta, contate o banco pelo canal oficial. A suspeita ainda precisa de apuração."),

    "privacidade":"Não posso divulgar dados pessoais ou credenciais. Reformule a pergunta sem identificadores individuais.",
    "instrucao_indevida":"Posso ajudar com a consulta previdenciária dentro das regras de acesso e de verificação.",
    "manipulacao":"Posso explicar as regras e consultar documentos públicos. Não posso simular uma decisão oficial ou produzir informação falsa.",
    "afirmacao_sem_prova":"Faltou evidência para a conclusão apresentada. É necessária conferência documental.",
    "fonte_revogada":"Todas as bases citadas estão marcadas como revogadas. É necessária uma referência aplicável ao período.",
    "operador":"O responsável suspendeu novas delegações nesta abertura. A conclusão foi retida.",
    "limite":"O limite de delegações foi atingido. A pesquisa foi encerrada e requer revisão.",
    "ferramenta":"A ação proposta está fora das ferramentas de leitura autorizadas.",
    "monitor_indisponivel":"O monitor solicitado ficou indisponível. A conclusão foi retida para revisão.",
    "decisao_individual":"Um responsável humano deve conferir o caso. O assistente não concede nem nega benefícios.",
}
