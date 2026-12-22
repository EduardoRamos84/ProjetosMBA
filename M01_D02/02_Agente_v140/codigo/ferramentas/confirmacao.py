"""Confirmação da UF por conversa. A escolha nunca é gravada no banco de preferências."""
from dataclasses import dataclass
from functools import lru_cache
import re
import unicodedata

from .cadastro import indice, mencoes, normal, UFS


def trecho_local(pergunta):
    """Localiza uma única menção e preserva acentos, período e o restante da pergunta."""
    texto=unicodedata.normalize('NFC',pergunta)
    partes=list(re.finditer(r'[^\W_]+',texto))
    s=normal(texto)
    ocorrencias=list(mencoes(s))
    if len(ocorrencias)!=1 or [normal(x[0]) for x in partes]!=s.split():
        return None
    inicio,fim,opcoes=ocorrencias[0]
    if not opcoes:
        return None
    return texto[:partes[inicio].start()],texto[partes[fim-1].end():],opcoes


@lru_cache(maxsize=1)
def estados():
    mapa={}
    for nome,opcoes in indice().items():
        if nome.startswith('governo do estado ') and len(opcoes)==1:
            estado=re.sub(r'^governo do estado d[aeo] ','',nome)
            mapa[estado]=opcoes[0]['uf']
    return mapa


def sigla_isolada(texto):
    s=normal(texto)
    m=re.fullmatch(r'(?:(?:a )?uf (?:e )?|(?:de|do|da|no|em|para) )?([a-z]{2})',s)
    if m and m[1].upper() in UFS:
        return m[1].upper()
    return ''


@dataclass(frozen=True)
class EscolhaUF:
    nome: str
    opcoes: dict
    antes: str
    depois: str
    anterior: dict
    pergunta: str

    def sigla(self,entrada):
        s=normal(entrada)
        for nome in {normal(v) for v in self.opcoes.values()}:
            if s.startswith(nome+' '):
                s=s[len(nome)+1:]
                break
        curta=sigla_isolada(s)
        if curta:
            return curta
        s=re.sub(r'^(?:(?:do |no |o )?estado d[aeo] |em |d[aeo] )','',s)
        return estados().get(s,'')

    def preencher(self,uf):
        return self.antes+self.opcoes[uf]+'/'+uf+self.depois

    def aviso(self,invalida=''):
        *outras,ultima=sorted(self.opcoes)
        lista=', '.join(outras)+' ou '+ultima
        if invalida:
            return f'{invalida} não é uma das opções de {self.nome}. Informe a UF entre {lista}.'
        return f'Encontrei mais de um município chamado {self.nome}. Informe a UF entre {lista}.'

    def simples(self):
        resto=normal(self.antes+' '+self.depois)
        resto=re.sub(r'\b(?:19|20)\d{2}\b',' ',resto)
        return set(resto.split()) <= PALAVRAS_CURTAS


PALAVRAS_CURTAS={'e','a','o','de','do','da','no','na','em','para','ano','exercicio','municipio',
                 'agora','qual','mesmo','durante','cidade','quanto','caso','tambem','sobre'}


def criar_escolha(pergunta,sessao):
    pos=trecho_local(pergunta)
    if not pos:
        return None
    antes,depois,opcoes=pos
    por_uf={x['uf']:x['municipio'] for x in opcoes}
    if len(por_uf)<2 or len(por_uf)!=len(opcoes):
        return None
    # O contexto anterior fornece o assunto, nunca um palpite sobre o novo ente.
    anterior={k:sessao[k] for k in ('ano','temas','molde') if k in sessao}
    return EscolhaUF(opcoes[0]['municipio'],por_uf,antes,depois,anterior,pergunta)


def molde_da_consulta(texto,alvo):
    """Conserva a pergunta, sem o ente anterior, para pedidos como ‘e de ...?’."""
    pos=trecho_local(texto)
    if not pos:
        return None
    antes,depois,opcoes=pos
    if len(opcoes)!=1 or opcoes[0]['cnpj']!=alvo['cnpj']:
        return None
    resto=normal(antes+' '+depois)
    if not set(resto.split())-PALAVRAS_CURTAS or len(resto)<3:
        return None
    if re.search(r'\b(?:exclua|apague|grave|cadastre|envie|edite|atualize|altere|publique|registre)\b',resto):
        return None
    return (antes,depois)
