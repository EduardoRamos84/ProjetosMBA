"""Conferência independente de credenciais, modelos e frameworks de IA."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json
from preparar_base import preparar, ROOT


AGENTE = ROOT.parent
EVIDENCIAS = ROOT / "evidencias"
ORIGINAIS = "evidencias/originais_memoria_v140.zip"
OUTROS_ORIGINAIS = "evidencias/originais_revisao_R3_R4.zip"
ADICIONAIS = {
    "v140/watchdog_38.py",
    "v140/despacho_35.py",
    "v140/pacote_31.py",
    "v140/provas_138.py",
    "v140/componentes/defesa_atendimento.py",
}
REVISADOS = ADICIONAIS | {
    "v140/componentes/conferencia.py", "v140/contexto_35.py", "v140/componentes/decisoes.py",
    "v140/M01_D02_Agente_Previdenciario_v0_140.ipynb",
    "v140/validacao/M01_D02_Validacao_Etica_e_Seguranca_v0_140.ipynb",
}
ATIVOS = REVISADOS | {
    "v140/historico_conversa.py",
    "v140/normas_conversa.py",
    "v140/revisao_triagem.py",
    "v140/validacao/verificar_revisao_conversas.py",
    "compartilhado/ferramentas/identificacao_municipio/identificar_municipio.py",
    "v140/custeio_conversa.py", "v140/validacao/verificar_custeio_conversa.py",
    "v140/validacao/verificar_memoria_ente.py",
    "conferir_projeto.py", "requisitos_locais.txt", ORIGINAIS, OUTROS_ORIGINAIS, "evidencias/memoria_v140.sha256",
}


PORTABILIDADE = "evidencias/originais_portabilidade.zip"
COOPERACAO = "v140/componentes/cooperacao.py"
REVISADOS.add(COOPERACAO)
ATIVOS.update({
    "v140/logs_conversa.py", "v140/validacao/verificar_logs_conversa.py",
    "v140/conferencia_conversa.py",
    "v140/validacao/verificar_conferencia_conversa.py",
    "v140/componentes/cooperacao.py",
    "preparar_base.py",
    "dados/acervo_faiss_nacional.json",
    "compartilhado/acervo_faiss.py",
    "compartilhado/ferramentas/consulta_base_normativa/busca_por_assunto_cv.py",
    "compartilhado/ferramentas/cadprev/cache_draa.py",
    "evidencias/originais_portabilidade.zip",
    "evidencias/streamlit_v140.sha256",
    "evidencias/revisao_R3_R4.sha256",
})


def conferir_streamlit():
    vistos = set()
    for linha in (EVIDENCIAS/"streamlit_v140.sha256").read_text(encoding="utf-8").splitlines():
        soma, nome = linha.split("  ", 1)
        arq = (ROOT/nome).resolve()
        if nome in vistos or not arq.is_relative_to(ROOT) or sha256(arq.read_bytes()).hexdigest() != soma:
            raise ValueError("Confira a distribuição do Streamlit · " + nome)
        vistos.add(nome)
    from ferramentas.retomada import conferir as conferir_compartilhados
    if len(vistos) != 44 or "streamlit_app.py" not in vistos:
        raise ValueError("Manifesto do Streamlit incompleto.")
    print("Streamlit ·", len(vistos), "arquivos e", conferir_compartilhados(), "módulos compartilhados conferidos.")


def conferir_memoria():
    """Verificar o código em uso e, separadamente, os 300 originais do E3."""
    linhas = (EVIDENCIAS/"entrega_v140.sha256").read_text(encoding="utf-8").splitlines()
    nomes = set()
    for linha in linhas:
        soma, nome = linha.split("  ", 1)
        if nome not in ATIVOS or nome in nomes or not (ROOT/nome).resolve().is_relative_to(ROOT):
            raise ValueError("Entrada inesperada na revisão de memória · " + nome)
        if sha256((ROOT/nome).read_bytes()).hexdigest() != soma:
            raise ValueError("Confira o arquivo da revisão de memória · " + nome)
        nomes.add(nome)
    if nomes != ATIVOS:
        raise ValueError("Manifesto incompleto da revisão de memória.")
    print("Memória e abertura no Colab ·", len(nomes), "arquivos da distribuição conferidos.")

    manifesto = (EVIDENCIAS/"v140.sha256").read_text(encoding="utf-8").splitlines()
    vistos = set()
    with ZipFile(ROOT/ORIGINAIS) as originais, ZipFile(ROOT/OUTROS_ORIGINAIS) as adicionais, ZipFile(ROOT/PORTABILIDADE) as portaveis:
        if portaveis.testzip() or set(portaveis.namelist()) != {COOPERACAO, "conferir_projeto.py", "preparar_base.py"}:
            raise ValueError("Confira os originais da revisão de portabilidade.")
        if (adicionais.testzip() is not None or set(adicionais.namelist()) != ADICIONAIS
                or len(adicionais.namelist()) != len(ADICIONAIS)):
            raise ValueError("Confira o arquivo de originais da revisão R3 e R4.")
        if originais.testzip() is not None:
            raise ValueError("Cópia dos originais ilegível.")
        for linha in manifesto:
            soma, caminho = linha.split("  ", 1)
            nome = caminho.removeprefix("M01_D02/")
            arq = ROOT/nome
            if nome in vistos or not arq.resolve().is_relative_to(ROOT/"v140"):
                raise ValueError("Caminho inesperado no manifesto · " + caminho)
            fonte = portaveis if nome == COOPERACAO else adicionais if nome in ADICIONAIS else originais
            dados = fonte.read(nome) if nome in REVISADOS else arq.read_bytes()
            if sha256(dados).hexdigest() != soma:
                raise ValueError("Confira a cópia de " + caminho)
            vistos.add(nome)
    if len(vistos) != 300 or not REVISADOS <= vistos:
        raise ValueError("Manifesto incompleto da v140.")
    print("Base v140 ·", len(vistos - REVISADOS), "originais em uso e",
          len(REVISADOS), "originais nos ZIPs das revisões. Total de", len(vistos), "conferidos.")


def conferir(em_uso=False):
    conferir_memoria()
    conferir_streamlit()
    for pasta,ref in [('principal','v140'),('auxiliar','v140/validacao')]:
        nome='M01_D02_Agente_Previdenciario_Final.ipynb'
        copia=json.loads((AGENTE/pasta/nome).read_text(encoding='utf-8'))['cells']
        original=json.loads(next((ROOT/ref).glob('*.ipynb')).read_text(encoding='utf-8'))['cells']
        def ids(cells):
            return [(i['id'],i['cell_type']) for i in cells]
        if ids(copia)!=ids(original):
            raise ValueError('Células ausentes ou fora de ordem em '+pasta)
        if any(c.get('outputs') or c.get('execution_count') is not None for c in copia):
            if not em_uso:
                raise ValueError('Esta cópia já foi executada ou alterada em '+pasta)
            executadas = sum(bool(c.get('outputs')) or c.get('execution_count') is not None for c in copia)
            print(pasta, '·', len(copia), 'células na ordem original. Há', executadas,
                  'células com saídas ou contadores. A cópia em uso não foi certificada como limpa.')
            continue
        print(pasta,'·',len(copia),'células na ordem original, sem saídas de sessão.')
    print('CADPREV ·',preparar(verificar=True),'recortes conferidos.')
    with ZipFile(EVIDENCIAS/'E3_Avaliacao_e_Monitoramento_v140.zip') as z:
        errado=z.testzip()
        if errado:
            raise ValueError('E3 · erro de leitura em '+errado)
        if z.read('Evidencias/Integridade/v140.sha256')!=(EVIDENCIAS/'v140.sha256').read_bytes():
            raise ValueError('Manifesto do E3 diferente da referência.')
        print('E3 ·',len(z.namelist()),'itens legíveis e manifesto conferido.')


if __name__=='__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--em-uso", action="store_true",
                        help="Relatar saídas das cópias de atendimento sem apagar o histórico.")
    conferir(em_uso=parser.parse_args().em_uso)
