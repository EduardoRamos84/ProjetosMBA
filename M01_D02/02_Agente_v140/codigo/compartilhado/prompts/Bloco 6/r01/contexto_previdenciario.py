"""Contexto fornecido para o exercício. Base conceitual do agente previdenciário."""

# Guarda o material conceitual fornecido ao agente.
CONTEXTO = """
A previdência social brasileira está organizada em três grandes eixos:
Regime Geral de Previdência Social (RGPS), Regimes Próprios de
Previdência Social (RPPS) e Regime de Previdência Complementar (RPC).

1. REGIME GERAL DE PREVIDÊNCIA SOCIAL (RGPS)

O RGPS é um regime público de previdência social, de caráter
contributivo e de filiação obrigatória para os trabalhadores
enquadrados nas categorias de segurados obrigatórios.

Administração:
O RGPS é gerenciado pelo Instituto Nacional do Seguro Social (INSS),
autarquia federal responsável pelo reconhecimento e manutenção
dos benefícios previdenciários.

Público atendido:
- Trabalhadores da iniciativa privada com carteira assinada.
- Trabalhadores autônomos e contribuintes individuais.
- Empregados domésticos.
- Trabalhadores avulsos.
- Segurados especiais, incluindo trabalhadores rurais.
- Servidores públicos ocupantes exclusivamente de cargos em comissão.
- Servidores públicos contratados temporariamente.
- Empregados públicos.
- Servidores titulares de cargos efetivos vinculados a entes
  federativos que não possuem RPPS.

Pessoas que não exercem atividade remunerada enquadrada como
segurado obrigatório também podem participar como segurados
facultativos, observadas as condições legais.

Características:
- Possui abrangência nacional.
- É administrado no âmbito federal.
- Oferece benefícios previdenciários, como aposentadorias,
  pensão por morte e benefícios por incapacidade.
- Possui regras próprias de contribuição e concessão de benefícios.

Fundamentação legal:
Constituição Federal de 1988, artigo 201.
Leis Federais nº 8.212/1991 e nº 8.213/1991.

2. REGIMES PRÓPRIOS DE PREVIDÊNCIA SOCIAL (RPPS)

O RPPS é o regime público de previdência destinado aos servidores
públicos titulares de cargos efetivos vinculados aos regimes
próprios instituídos pelos respectivos entes federativos.

Administração:
Cada RPPS possui uma unidade gestora de natureza pública,
responsável pela administração do respectivo regime previdenciário.

Os RPPS são organizados no âmbito da União, dos estados,
do Distrito Federal e dos municípios que possuem regime próprio.

Público atendido:
- Servidores públicos titulares de cargos efetivos vinculados ao RPPS.
- Aposentados amparados pelo respectivo regime.
- Pensionistas vinculados ao respectivo regime.

Características:
- Possui caráter contributivo e solidário.
- Deve observar o equilíbrio financeiro e atuarial.
- Recebe contribuições do ente federativo e dos segurados,
  observadas as disposições legais aplicáveis.
- Assegura aposentadorias e pensão por morte.
- Possui regras constitucionais e legislação específica aplicável
  ao respectivo ente federativo.
- A existência de um RPPS depende de sua instituição legal.
- A Constituição Federal veda a instituição de novos RPPS,
  conforme o artigo 40, parágrafo 22.

Nem todo servidor público está vinculado a um RPPS.
Servidores temporários, empregados públicos e ocupantes
exclusivamente de cargos em comissão estão vinculados ao RGPS.
Servidores titulares de cargos efetivos de entes que não possuem
RPPS também estão vinculados ao RGPS.

Fundamentação legal:
Constituição Federal de 1988, artigo 40.
Lei Federal nº 9.717/1998.

2.1. EXEMPLO FICTÍCIO DE CONTRIBUIÇÃO PROGRESSIVA POR FAIXAS

Nesse exemplo didático, a alíquota de cada faixa incide sobre a parcela
da base de contribuição que estiver dentro dessa faixa.

Considere uma base de R$ 4.000,00 e duas faixas fictícias.

- Até R$ 2.000,00, aplique 8% aos primeiros R$ 2.000,00. Resultado de R$ 160,00.
- Acima de R$ 2.000,00, aplique 12% aos R$ 2.000,00 restantes. Resultado de R$ 240,00.
- Some os valores das faixas. A contribuição do exemplo é de R$ 400,00.
- Divida R$ 400,00 pela base de R$ 4.000,00. A alíquota efetiva do exemplo é de 10%.

Os valores e percentuais acima são fictícios. Para um cálculo concreto,
consulte na legislação do ente a base de contribuição, as faixas e as
alíquotas aplicáveis ao período.

3. REGIME DE PREVIDÊNCIA COMPLEMENTAR (RPC)

O RPC tem como finalidade proporcionar proteção previdenciária
complementar, mediante formação de reservas destinadas ao
pagamento dos benefícios contratados.

Características:
- A adesão do participante é facultativa.
- É organizado de forma autônoma em relação aos regimes básicos.
- Baseia-se na constituição de reservas previdenciárias.
- Os benefícios dependem das regras e condições do plano contratado.
- Pode complementar a proteção previdenciária de pessoas
  vinculadas ao RGPS ou ao RPPS.

O RPC possui dois segmentos principais:

3.1. PREVIDÊNCIA COMPLEMENTAR ABERTA

É operada por Entidades Abertas de Previdência Complementar
(EAPC) e sociedades seguradoras autorizadas.

Público atendido:
Pessoas físicas que desejam contratar planos de previdência
complementar disponíveis no mercado.

Administração:
Entidades abertas e seguradoras autorizadas.

Fiscalização:
Superintendência de Seguros Privados (SUSEP).

3.2. PREVIDÊNCIA COMPLEMENTAR FECHADA

É operada por Entidades Fechadas de Previdência Complementar
(EFPC), também conhecidas como fundos de pensão.

Público atendido:
- Empregados de empresas patrocinadoras.
- Servidores públicos vinculados a planos patrocinados.
- Associados ou membros de entidades instituidoras,
  conforme as condições do plano.

Administração:
Entidades Fechadas de Previdência Complementar.

Fiscalização:
Superintendência Nacional de Previdência Complementar (PREVIC).

A previdência complementar dos servidores públicos pode ser
instituída pelos entes federativos conforme a legislação aplicável.
Sua instituição pode produzir efeitos sobre o limite dos
benefícios do RPPS, conforme as regras constitucionais,
a legislação do ente e a situação individual do servidor.

Fundamentação legal:
Constituição Federal de 1988, artigos 40 e 202.
Lei Complementar Federal nº 109/2001.

4. DIFERENÇAS ENTRE OS REGIMES

RGPS:
- Natureza: previdência pública.
- Administração: INSS.
- Abrangência: nacional.
- Filiação: obrigatória para segurados obrigatórios,
  admitindo segurados facultativos.

RPPS:
- Natureza: previdência pública.
- Administração: unidade gestora do respectivo ente federativo.
- Abrangência: servidores e beneficiários vinculados ao regime.
- Filiação: obrigatória para servidores efetivos abrangidos.

RPC:
- Natureza: previdência complementar.
- Administração: entidades abertas ou fechadas.
- Abrangência: participantes dos respectivos planos.
- Adesão: facultativa.

O RGPS e o RPPS são regimes previdenciários básicos.
O RPC possui caráter complementar e não substitui
automaticamente a proteção previdenciária básica.

4.1. CUSTEIO E TAXA DE ADMINISTRAÇÃO

A contribuição do segurado, a contribuição patronal normal e a contribuição
suplementar para amortização de déficit têm finalidades distintas. A alíquota
é um percentual aplicado sobre uma base. O valor recolhido é expresso em dinheiro.
A taxa de administração financia despesas de organização e funcionamento da
unidade gestora do RPPS. Referências gerais: Portaria MTP nº 1.467/2022,
arts. 2º, XVI, e 84.

O DRAA registra dados declarados para determinado ente e exercício. Um
percentual declarado em determinado plano e um teto previsto em lei
respondem a perguntas diferentes. Para atribuir um percentual à lei,
é preciso identificar o dispositivo e o que sua redação efetivamente fixa.

5. LIMITAÇÕES DAS INFORMAÇÕES

Este contexto apresenta conceitos gerais da previdência
social brasileira.

Não apresenta:
- Alíquotas reais de entes ou de planos específicos.
- Requisitos detalhados para concessão de aposentadorias.
- Valores atualizados de benefícios.
- Legislação específica de estados e municípios.
- Datas de vigência das normas locais.
- Regras individuais de transição.

Essas informações exigem análise da legislação aplicável
ao regime, ao ente federativo e ao período consultado.

6. FONTES DE REFERÊNCIA

Constituição Federal de 1988:
Artigos 40, 201 e 202.
https://www4.planalto.gov.br/legislacao/portal-legis/legislacao-1/constituicao

Ministério da Previdência Social - RPPS:
https://www.gov.br/previdencia/pt-br/assuntos/rpps/regimes-proprios

Ministério da Previdência Social - Previdência Complementar:
https://www.gov.br/previdencia/pt-br/assuntos/previdencia-complementar

Ministério da Previdência Social - Conceitos de Previdência Complementar:
https://www.gov.br/previdencia/pt-br/assuntos/previdencia-complementar/o-que-e-previdencia-complementar-1
""".strip()
