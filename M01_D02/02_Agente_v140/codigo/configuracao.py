"""Configuração do atendimento local. Não envia dados nem escreve credenciais."""
from dataclasses import dataclass, field
from io import StringIO
from pathlib import Path
import os
import re
from dotenv.parser import parse_stream
from ferramentas.bloco_40 import OBRIGATORIAS, OPCIONAIS
from ferramentas.opcoes import EXTRAS,exigidas,validar,conferir_indice

RAIZ = Path(__file__).resolve().parent
NOMES = {
    'OPENAI_API_KEY': ('OPENAI_API_KEY', 'OPENAI_KEY', 'OPENAI_APIKEY'),
    'SUPABASE_URL': ('SUPABASE_URL', 'SUPABASE_PROJECT_URL', 'NEXT_PUBLIC_SUPABASE_URL', 'VITE_SUPABASE_URL'),
    'SUPABASE_PUBLISHABLE_KEY': ('SUPABASE_PUBLISHABLE_KEY', 'NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY',
        'VITE_SUPABASE_PUBLISHABLE_KEY', 'SUPABASE_PUBLIC_KEY', 'SUPABASE_KEY', 'SUPABASE_ANON_KEY'),
    **{k:(k,) for k in OPCIONAIS+EXTRAS},
    'BRAVE_SEARCH_API_KEY':('BRAVE_SEARCH_API_KEY','BRAVE_API_KEY'),
    'LANGSMITH_API_KEY':('LANGSMITH_API_KEY','LANGCHAIN_API_KEY'),
    'GEMINI_API_KEY':('GEMINI_API_KEY','GOOGLE_API_KEY'),
}


@dataclass
class Configuracao:
    valores: dict = field(default_factory=dict, repr=False)
    origem: dict = field(default_factory=dict)
    problemas: dict = field(default_factory=dict)
    avisos: list = field(default_factory=list)
    arquivo: str = ''
    linhas: int = 0
    conflito: bool = False

    @property
    def pronta(self):
        return not self.problemas


def ler_arquivo(raiz, resultado):
    """O caminho independe da pasta a partir da qual o terminal foi aberto."""
    arquivo = None
    try:
        for nome in ('.env', '.env.txt', 'env', 'env.txt'):
            candidato = raiz / nome
            if candidato.is_file():
                if arquivo is None:
                    arquivo = candidato
                    resultado.arquivo = nome
                else:
                    resultado.avisos.append('Há outro arquivo chamado '+nome+'. O arquivo usado é '+arquivo.name+'.')
        if arquivo is None:
            resultado.avisos.append('Nenhum .env nesta pasta. Confira a pasta de execução e a extensão do arquivo no Windows.')
            return {}
        if arquivo.name != '.env':
            resultado.avisos.append('O arquivo encontrado se chama '+arquivo.name+'. Ele foi lido como .env.')
        if arquivo.stat().st_size > 262144:
            resultado.avisos.append('O arquivo excede 256 KB. Confira se selecionou o arquivo de configuração.')
            return {}
        dados = arquivo.read_bytes()
        if dados.startswith((b'\xff\xfe',b'\xfe\xff')):
            texto = dados.decode('utf-16')
        elif dados.startswith(b'\x00') or dados[1:2] == b'\x00':
            texto = dados.decode('utf-16-be' if dados.startswith(b'\x00') else 'utf-16-le')
        else:
            try:
                texto = dados.decode('utf-8-sig')
            except UnicodeDecodeError:
                texto = dados.decode('cp1252')
    except (OSError, UnicodeError):
        resultado.avisos.append('Não foi possível ler o arquivo. Confira as permissões e salve como UTF-8.')
        return {}
    if not texto.strip():
        resultado.avisos.append('O arquivo existe, mas está vazio.')
        return {}
    # Aceita também declarações do Windows. Nenhum comando é executado.
    texto = re.sub(r'(?im)^[ \t]*(?:set[ \t]+|\$env:)(?=[A-Z_][A-Z0-9_]*[ \t]*=)', '', texto)
    valores = {}
    for item in parse_stream(StringIO(texto)):
        if item.error:
            resultado.avisos.append(f'Confira a linha {item.original.line}. Use NOME=valor, uma variável por linha.')
        elif item.key:
            k = item.key.strip().strip('\ufeff').upper()
            if k in valores and any(k in v for v in NOMES.values()):
                resultado.avisos.append(k+' aparece mais de uma vez. A última linha tem prioridade.')
            valores[k] = (item.value or '').strip()
    resultado.linhas = sum(any(a in valores for a in NOMES[k]) for k in OBRIGATORIAS)
    if not resultado.linhas:
        resultado.avisos.append('Nenhum dos três nomes obrigatórios foi reconhecido. Use o modelo .env.exemplo.')
    return valores


def problema(k, valor):
    if k=='FAISS_NACIONAL_PASTA':return conferir_indice(valor)
    if not valor:
        return 'Valor ausente'
    if any(c.isspace() for c in valor) or valor.startswith(('$', '<')) or '=' in valor[:10] or '\x00' in valor:
        return 'Confira o valor e retire os espaços ou marcadores de exemplo.'
    if k=='SUPABASE_URL' and not re.fullmatch(r'https://[a-z0-9-]+\.supabase\.co',valor):
        return 'Use a URL do projeto, como https://seu-projeto.supabase.co, sem caminho adicional.'
    if k=='SUPABASE_PUBLISHABLE_KEY' and not re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]+',valor):
        return 'A v140 exige a chave publicável iniciada por sb_publishable_. Chaves secretas e JWT antigos não são aceitos.'
    if k=='OPENAI_API_KEY' and not valor.startswith('sk-'):
        return 'Confira se este é o campo da chave de API da OpenAI, iniciada por sk-.'
    return ''


def diagnosticar(sessao=None, *, raiz=None, ambiente=None, preferir_arquivo=False,opcoes=None):
    requer=exigidas(validar(opcoes))
    r = Configuracao()
    local = ler_arquivo(Path(raiz) if raiz else RAIZ,r)
    r.linhas=sum(any(a in local for a in NOMES[k]) for k in requer)
    r.avisos=[a for a in r.avisos if not a.startswith('Nenhum dos três')]
    env = os.environ if ambiente is None else ambiente
    for k, apelidos in NOMES.items():
        nome = next((a for a in apelidos if local.get(a)),k)
        arq = local.get(nome,'')
        sist = (env.get(k) or '').strip()
        temporario = ((sessao or {}).get(k) or '').strip()
        if sist and arq and sist!=arq:
            r.conflito = True
        if temporario:
            valor, fonte = temporario,'Sessão'
        elif arq and (preferir_arquivo or not sist):
            valor, fonte = arq,r.arquivo+(' · '+nome if nome!=k else '')
        elif sist:
            valor, fonte = sist,'Ambiente do processo'
        else:
            valor, fonte = '', (r.arquivo+' · vazio' if nome in local else 'Não encontrado')
        if k=='SUPABASE_URL':
            valor=valor.rstrip('/')
        if k in requer:
            erro=problema(k,valor)
            if erro:
                r.problemas[k]=erro
                valor=''
        r.valores[k], r.origem[k] = valor, fonte
    return r
