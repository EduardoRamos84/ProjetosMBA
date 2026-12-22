"""Conferência independente dos arquivos LS-07, LS-08 e do log do Bloco 36.
Executar como módulo com três caminhos locais. Não importado pelo agente.
"""
from pathlib import Path
from decimal import Decimal as D
from hashlib import sha256
import json,re,sys

def conferir(ls07,ls08,debate):
    a,b,c=[Path(p).read_bytes() for p in (ls07,ls08,debate)]
    x,y=json.loads(a),json.loads(b)
    antigo=next(i for i in x["execucoes"] if i["versao"]=="v104" and i["turno"]==2)
    novo=next(i for i in y["execucoes"] if i["turno"]==2)
    assert antigo["consulta_vetorial"]["pergunta"]==novo["consulta_vetorial"]["pergunta"]
    v,w=(i['evento_vetorial'] for i in (antigo,novo))
    assert v["versao"]==w["versao"] and v["total"]==w["total"]==1112
    assert v['escopo']==w['escopo']=='DF' and not v["artigo_confirmado"] and w["artigo_confirmado"]
    assert (v["candidatos"],v['selecionados'],v["consultas_rpc"])==(20,0,2)
    assert (w["candidatos"],w['selecionados'],w["consultas_rpc"])==(1,1,1)
    assert w["revalidado"] and w["filtro_por_trecho"] and novo["citacao_conferida_na_leitura_do_turno"]
    assert antigo["status"]=='parcial' and novo['estado']=='aprovada'
    print("4.6 · Mesma pergunta e mesmo acervo. Antes 20 candidatos e 0 selecionados. Depois 1 selecionado e citação conferida.")
    print(y['ambiente'])
    texto=c.decode('utf-8').replace('\r\n','\n')
    assert 'perguntas_v122_36_1' in texto
    trecho=texto.split('\nTurno 2\n',1)[1].split('\nTurno 3\n',1)[0]
    assert 'decisão · revisão' in trecho and 'mínimo 0,70' in trecho
    partes=re.split(r'(?m)^Rodada (\d+) · apoio ([0-9.]+) · dispersão ([0-9.]+)',trecho)
    assert len(partes)==13
    for n in range(1,13,4):
        numero,apoio,dispersao,bloco=partes[n:n+4]
        dados=re.findall(r'(?m)^  (Agente\w+) · nota ([0-9.]+) · peso ([0-9.]+)%',bloco)
        assert len(dados)==3 and len({j for j,_,_ in dados})==3
        assert all(f"{j} · fontes ['F1']" in trecho for j,_,_ in dados)
        assert sum(D(p) for _,_,p in dados)==100
        media=sum(D(x)*D(p)/100 for _,x,p in dados)
        notas=[D(x) for _,x,_ in dados]
        assert abs(media-D(apoio))<=D('0.001') and abs(max(notas)-min(notas)-D(dispersao))<=D('0.001')
        if numero=='1':
            assert sum(x>=D('0.70') for x in notas)==2 and D(dispersao)>D('0.05')
        print('5.3 · Rodada',numero,'· apoio registrado',apoio,'· dispersão',dispersao,'· média pelas notas exibidas',media)
    assert numero=='3' and D(dispersao)<=D('0.05') and D(apoio)<D('0.70')
    print("Convergência com revisão. A diferença de notas não determina a posição sobre o fato.")
    for nome,dados in zip(['LS-07','LS-08','Bloco 36'],[a,b,c]):
        print(nome,sha256(dados).hexdigest())

if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit(__doc__)
    conferir(*sys.argv[1:])
