"""Dois turnos na mesma sessão com serviços artificiais do laboratório da v140."""
from tempfile import TemporaryDirectory
from uuid import uuid4
from ferramentas.bloco_40 import executar


def testar():
    with TemporaryDirectory() as pasta:
        conversa = 'ensaio_'+uuid4().hex
        try:
            executar(pasta,conversa,1,'consulta',modo='online',autorizado=False)
        except PermissionError:
            print('API bloqueada sem autorização.')
        else:
            raise AssertionError('Bloqueio de cobrança ausente.')
        for turno,(modo,decisao,status) in enumerate([('lab_ok','PASS','aprovada'),('lab_veto','FAIL','retida')],1):
            r = executar(pasta, conversa, turno, '', modo=modo)
            assert not r.get("pausa")
            assert r["status"]==status, r['status']
            assert 'agenttool_normas' in r["ferramentas"]
            assert any(x.get('etapa')=='fidelidade_37' and x.get('estado')==decisao for x in r['controles'])
            if decisao=='FAIL':
                assert 'base ilustrativa' not in str(r)
                assert not r['final']['fontes']
            print('Turno',turno,decisao,status)


if __name__=='__main__':
    testar()
