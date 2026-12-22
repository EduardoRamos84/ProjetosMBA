"""Conserva o formato do pedido cadastral usado pelos Blocos 26 e 40."""
import re


def completar_draa(tema, texto, nome, ano):
    """Só para uma pergunta curta, um assunto e um ano. Restrições adicionais seguem intactas."""
    if not ano or tema not in ('Ente','Ativos','taxa'):
        return ''
    s=re.sub(r'\b(?:em|no exercicio de|no ano de|de|para) (?:19|20)\d{2}\b',' ',texto)
    s=' '.join(s.split())
    s=re.sub(r'^(?:e )?(?:qual (?:e |foi |era )?)?(?:o valor da )?(?:a )?', '',s)
    artigo='do' if nome.endswith('/DF') else 'de'
    if tema=='Ente' and re.fullmatch(r'(?:(?:contribuicao|aliquota) )?(?:patronal|do ente)(?: normal)?',s):
        assunto='contribuição patronal'+(' normal' if s.endswith('normal') else '')
    elif tema=='Ativos' and re.fullmatch(r'(?:(?:contribuicao|aliquota) )?(?:dos )?(?:(?:segurados|servidores) )?ativos',s):
        assunto='contribuição dos servidores ativos'
    elif tema=='taxa' and re.fullmatch(r'(?:aliquota da )?taxa (?:de )?(?:administracao|adm)',s):
        assunto='taxa de administração'
    else:
        return ''
    return f'Qual é a {assunto} {artigo} {nome} em {ano}?'


def pedido_estruturado(texto):
    # A patronal já tem reconhecimento direto na v140. As duas formas abaixo
    # completam só as consultas simples de ativos e da taxa. O grafo continua
    # responsável por decidir, obter a declaração e conferir as evidências.
    m=re.fullmatch(r'Qual é a (taxa de administração|contribuição dos servidores ativos) '
                   r'(?:de|do) ([^/?!,;:\n]{1,95})/([A-Z]{2}) em ((?:19|20)\d\d)\?',texto)
    if not m or not re.fullmatch(r"[^\W\d_]+(?:[ ’'\-][^\W\d_]+)*",m[2]):
        return None
    taxa=m[1]=='taxa de administração'
    return dict(municipio=m[2],uf=m[3],exercicio=int(m[4]),normal=False,
                categoria='Ente' if taxa else 'Ativos',rubrica='taxa' if taxa else 'ativos')


def vincular_pedido(controle,texto):
    """Apenas no subprocesso de um pedido. Preserva toda a validação nativa."""
    alvo=pedido_estruturado(texto)
    if not alvo:
        return
    original=controle.pedido
    def pedido(atual,anterior):
        nativo=original(atual,anterior)
        if nativo or atual!=texto:
            return nativo
        return dict(alvo)
    controle.pedido=pedido
