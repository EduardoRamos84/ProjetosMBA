"""Exemplos artificiais para exercitar a separação das dúvidas e a identidade do envio."""
from copy import deepcopy
from itertools import permutations
from unittest import TestCase
from .. import supervisao as sv
from ..conciliacao_140 import somente_aplicacao, documento_do_alvo
from ..composicao_135 import conciliar_leituras,CUSTEIO,RECURSO
from ..ligacao_41 import selecionar_41

class Ressalvas(TestCase):
    texto="«Art. 72. A regra estabelece a base do exercício anterior.»"
    aviso="A vigência jurídica do cadastro não foi verificada (consulta (API)); a passagem do art. 72 não informa, neste recorte, sua vigência."
    def avaliar(self,l,t=None):
        return somente_aplicacao(sv.chave(l),t or self.texto,{'72'})
    def test_separar_objetos(self):
        self.assertTrue(self.avaliar(self.aviso))
        obj=sv.Resposta(regime='RPPS',assunto='Custeio e contribuições',resposta=self.texto,fontes=['Livro'],limitacoes=[self.aviso])
        self.assertEqual(sv.lacunas_pedido_95('Verificar o art. 72.',obj),[])
        self.assertEqual(obj.limitacoes,[self.aviso])
    def test_outros_identificadores(self):
        t=self.texto.replace("72.","250º")
        self.assertTrue(somente_aplicacao(sv.chave(self.aviso.replace("72","250º")),t,set()))
    def test_sem_artigo(self):
        for s in ['Art. 72. A regra estabelece a base do exercício anterior.',self.texto.replace('72','720'),self.texto.replace('72','72-A'),self.texto+self.texto,self.texto.replace('regra','…')]:
            with self.subTest(s=s):self.assertFalse(self.avaliar(self.aviso,s))
    def test_duvida_documental_na_mesma_ressalva(self):
        for s in ['o texto está truncado','a origem não foi confirmada','não foi localizada a citação',
                  'o inciso está ausente','a página é incorreta','a transcrição diverge','a vigência é duvidosa',
                  'o art. 33 não foi encontrado','não foi possível confirmar a correspondência da passagem']:
            with self.subTest(s=s):self.assertFalse(self.avaliar(self.aviso+'; '+s))
    def test_conservar_negativa_de_texto(self):
        self.assertFalse(self.avaliar("O texto do art. 72 não foi confirmado; falta prova da vigência."))
    def test_duvida_da_aliquota(self):
        self.assertTrue(self.avaliar("O art. 72 não informa a alíquota dos servidores."))
        self.assertFalse(self.avaliar("O art. 72 não informa a alíquota dos servidores.",self.texto.replace('base','base de 4%')))
    def test_aplicacao_e_incerteza_sobre_o_artigo(self):
        self.assertFalse(self.avaliar("O art. 72 não informa a alíquota dos servidores; não há prova do artigo."))
    def test_referencia_diferente(self):
        self.assertFalse(self.avaliar(self.aviso.replace("72","73")))
    def test_preservar_negativas_desconhecidas(self):
        self.assertFalse(self.avaliar("A vigência não foi demonstrada; o art. 72 não foi traduzido."))

def exemplo(categoria,leitura,recurso=RECURSO):
    titular="Exemplo/XX"
    cab=f"{titular} · CNPJ 12345678000190\nExercício consultado: 2025. Categoria: {categoria}.\nEnvio selecionado: 2025-05-05 13:24:00.000 (Origem).\n"
    secao="  Alíquota patronal total: 16,00% (Ente Federativo - Total)\n  Componente — Ente Federativo: 15,00%\n  Componente — Taxa de Administração: 1,00%\n"
    if categoria=="Todas":corpo="Plano Previdenciário e Financeiro\n"+secao+"  Segurados Ativos: 8,00%\n"
    else:corpo="".join("Plano "+p+"\n"+secao for p in ["Financeiro","Previdenciário"])
    bases="Base de cálculo do ente declarada no DRAA (API CADPREV):\n"+"".join(
        "  Plano "+p+": Teste. Norma declarada: Lei Complementar, nº 12, data 12/02/2020, dispositivo: artigo 8.\n"
        for p in ["Previdenciário","Financeiro"])
    return dict(origem="API CADPREV — https://apicadprev.trabalho.gov.br/"+recurso+"?nr_cnpj_entidade=12345678000190&limit=100&offset=0&dt_exercicio=2025",
         leitura=leitura,texto=cab+corpo+bases+"Alíquotas civis declaradas no DRAA. Vigência jurídica não verificada.\n",ente=titular)

class Leituras(TestCase):
    def setUp(self):
        self.caso={'ente':'Exemplo/XX'}
        self.z=[exemplo('Todas','a'),exemplo('Ente','b'),exemplo('Ente','c')]
    def rec(self,z=None):
        return conciliar_leituras(self.caso,self.z if z is None else z,RECURSO)
    def trocar(self,a,b):
        self.assertIn(a,self.z[-1]['texto'])
        self.z[-1]['texto']=self.z[-1]['texto'].replace(a,b,1)
        self.assertIsNone(self.rec())
    def test_permutacoes_e_integridade(self):
        orig=deepcopy(self.z)
        for seq in permutations(self.z):self.assertIs(self.rec(seq),self.z[0])
        self.assertEqual(self.z,orig)
    def test_custeio(self):
        xs=[exemplo('Todas','z',CUSTEIO),exemplo('Ente','a',CUSTEIO),exemplo('Ente','b',CUSTEIO)]
        self.assertIs(conciliar_leituras(self.caso,xs,CUSTEIO),xs[0])
    def test_envio(self):self.trocar('13:24:00','13:24:01')
    def test_cnpj(self):self.trocar('12345678000190','12345678000191')
    def test_ente(self):self.trocar("Exemplo/XX","Outro/XX")
    def test_exercicio(self):self.trocar("2025.","2024.")
    def test_componente(self):self.trocar("15,00%","16,00%")
    def test_dispositivo(self):self.trocar("artigo 8","artigo 7")
    def test_nome_plano(self):self.trocar('Plano Financeiro','Plano Previdenciário')
    def test_base(self):self.trocar("Teste.","Outras parcelas.")
    def test_origem(self):
        self.z[-1]['origem']=self.z[-1]['origem'].replace('gov.br','exemplo.org')
        self.assertIsNone(self.rec())
    def test_proibida(self):
        for k in ['retida_28','corte_do_documento_95','recorte_parcial','so_pista','sem_evidencia']:
            e=deepcopy(self.z);e[-1][k]=True
            self.assertIsNone(self.rec(e))
    def test_hash_leitura(self):
        self.z[-1]['leitura']='b'
        self.assertIsNone(self.rec())
    def test_taxas_dos_segurados(self):
        self.z.append(exemplo("Todas","d"))
        self.trocar("8,00%","9,00%")
    def test_soma_incompativel_em_todas(self):
        for f in self.z:f['texto']=f['texto'].replace("15,00%","18,00%")
        self.assertIsNone(self.rec())
    def test_nao_aceita_dois_planos_iguais(self):
        self.trocar('Plano Financeiro: Teste','Plano Previdenciário: Teste')
    def test_origem_em_outro_recurso(self):
        self.assertIsNone(conciliar_leituras(self.caso,self.z,CUSTEIO))

class Referencia(TestCase):
    alvo={'ente':'Exemplo/XX','norma':'Lei Complementar 12/2020','artigo':'8'}
    d=dict(origem='PDF [Exemplo/XX] Lei Complementar 12/2020, art. 8, p. 1',texto='Art. 8º As disposições seguem o exercício anterior.')
    outro=dict(origem='PDF [Exemplo/XX] Lei Complementar 12/2020, art. 19, p. 2',texto='Art. 19. Para execução do art. 8º, considerar outras parcelas.')
    def test_remissao(self):self.assertIs(documento_do_alvo([self.outro,self.d],self.alvo),self.d)
    def test_nao_usa_remissao(self):self.assertIsNone(documento_do_alvo([self.outro],self.alvo))
    def test_artigo_igual_com_duas_redacoes(self):
        self.assertIsNone(documento_do_alvo([self.d,dict(self.d,texto='Art. 8º Outro texto para o mesmo artigo.')],self.alvo))
    def test_titulo_trocado(self):
        self.assertIsNone(documento_do_alvo([self.d,dict(self.outro,texto=self.d['texto'])],self.alvo))
    def test_norma_distinta(self):
        self.assertIsNone(documento_do_alvo([self.d],dict(self.alvo,norma='Lei Complementar 12/2024')))
    def test_seletor_e_conversa(self):
        self.assertEqual(selecionar_41('v140','perguntas_v139_40_1')[0],'v139')
        self.assertEqual(selecionar_41('v139','perguntas_v140_40_1')[0],'v140')
        self.assertEqual(selecionar_41('v138','livre')[0],'v138')
