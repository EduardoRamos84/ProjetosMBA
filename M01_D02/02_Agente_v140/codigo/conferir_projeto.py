"""Conferência independente de credenciais, modelos e frameworks de IA."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json
from preparar_base import preparar, ROOT


AGENTE = ROOT.parent
EVIDENCIAS = ROOT / "evidencias"


def conferir():
    manifesto=(EVIDENCIAS/'v140.sha256').read_text(encoding='utf-8').splitlines()
    assert len(manifesto)==300
    for linha in manifesto:
        soma, nome=linha.split('  ',1)
        arq=ROOT/nome.removeprefix('M01_D02/')
        if not arq.resolve().is_relative_to(ROOT/'v140') or sha256(arq.read_bytes()).hexdigest()!=soma:
            raise ValueError('Confira a cópia de '+nome)
    print('v140 original ·',len(manifesto),'arquivos idênticos ao manifesto de congelamento.')
    for pasta,ref in [('principal','v140'),('auxiliar','v140/validacao')]:
        nome='M01_D02_Agente_Previdenciario_Final.ipynb'
        copia=json.loads((AGENTE/pasta/nome).read_text(encoding='utf-8'))['cells']
        original=json.loads(next((ROOT/ref).glob('*.ipynb')).read_text(encoding='utf-8'))['cells']
        def ids(cells):
            return [(i['id'],i['cell_type']) for i in cells]
        if ids(copia)!=ids(original):
            raise ValueError('Células ausentes ou fora de ordem em '+pasta)
        if any(c.get('outputs') or c.get('execution_count') is not None for c in copia):
            raise ValueError('Esta cópia já foi executada ou alterada em '+pasta)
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
    conferir()
