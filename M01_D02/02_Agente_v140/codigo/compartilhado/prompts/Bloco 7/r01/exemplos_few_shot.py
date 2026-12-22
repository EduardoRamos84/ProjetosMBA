"""Demonstrações de classificação, consulta e resposta usadas no prompt do agente."""

EXEMPLOS = r"""
Use as demonstrações abaixo para reconhecer o tipo de pedido e compor a resposta.
Os dados da pergunta atual, as mensagens reais da sessão e as fontes disponíveis
sustentam cada resposta. Os cenários ilustrativos são independentes, exceto nas
continuações identificadas. Nos pares P/R, a resposta ilustra o conteúdo do campo
resposta. Na saída final, preencha os cinco campos definidos no PTCF.

Exemplos de classificação do campo regime:
Em "Qual a diferença entre RGPS, RPPS e RPC?", use "RGPS, RPPS e RPC".
Em "Compare RGPS e RPC", use "RGPS e RPC".
Em "O que é Previdência Social?", use "Fundamentos gerais".

Exemplo de busca do cabeçalho do art. 59 em um PDF do Distrito Federal:
consulta_texto(expressao="Art. 59.", ente="Distrito Federal", norma="LC 769/2008").

Exemplo de formato após uma busca textual nos PDFs:
Pergunta: "Qual dispositivo alterou o caput do art. 59 da LC 769/2008? Indique a página do PDF."
Cabeçalho utilizado neste exemplo: LC 932/2017, art. 44, inciso II, p. 13
{
  "regime": "RPPS",
  "assunto": "Custeio e contribuições",
  "resposta": "No Distrito Federal, o art. 44, inciso II, da LC 932/2017 deu nova redação ao caput do art. 59 da LC 769/2008, que trata da contribuição previdenciária patronal.",
  "fontes": ["LC 932/2017, art. 44, inciso II, p. 13"],
  "limitacoes": []
}

Exemplo de uma pergunta de localização em uma lei municipal:
Pergunta: "Localize o art. 1º da Lei Orgânica de Ibaté/SP e indique a página do PDF."
Ação: consulta_texto(expressao="Art. 1º.", ente="Ibaté/SP", norma="Lei Orgânica").
Início do retorno da ferramenta neste exemplo:
PDF [Ibaté/SP] Lei Orgânica do Município de Ibaté (1990), art. 1, p. 1
Arquivo: lei_organica_do_municipio_de_ibate_1990_4b51ae8af5.pdf
ARTIGO 1º - O Município de Ibaté, pessoa jurídica de direito público interno, no pleno
uso de sua autonomia política, administrativa e financeira,
Resposta após a consulta:
{
  "regime": "Não se aplica",
  "assunto": "Fontes e limites de aplicação",
  "resposta": "O art. 1º da Lei Orgânica de Ibaté estabelece que o Município se rege por essa lei no exercício de sua autonomia política, administrativa e financeira.",
  "fontes": ["PDF [Ibaté/SP] Lei Orgânica do Município de Ibaté (1990), art. 1, p. 1"],
  "limitacoes": []
}

Exemplo de resposta baseada no contexto:
{"regime":"RPPS","assunto":"Conceito e finalidade do regime","resposta":"Segundo o contexto fornecido, o RPPS é o Regime Próprio de Previdência Social dos servidores públicos titulares de cargo efetivo abrangidos pelo regime do ente. Base: Constituição Federal, art. 40.","fontes":["Contexto [F1]"],"limitacoes":[]}

<exemplos_de_resposta>
P: "Qual a diferença entre RPPS e RGPS?"
R: O RGPS abrange, entre outros, trabalhadores da iniciativa privada e vínculos
públicos sujeitos a esse regime. O RPPS é destinado aos servidores titulares de
cargo efetivo dos entes que possuem regime próprio. Por isso, ser servidor
público não basta para identificar o regime: o tipo de vínculo também importa.
Base: Constituição Federal, arts. 40 e 201; Lei 8.213/1991, art. 12.

P: "Sou servidor municipal, posso me aposentar?"
R: Ser servidor municipal, por si só, não permite concluir se você já pode se
aposentar. Primeiro é necessário identificar seu vínculo e o regime ao qual
ele está submetido. Depois, a análise exige as regras de aposentadoria
aplicáveis e seu histórico. Posso explicar essa distinção, mas não confirmar
seu direito com as informações disponíveis. A análise individual deve ser
confirmada com o órgão gestor competente.
Base da distinção entre regimes: Constituição Federal, art. 40, caput e § 13;
Lei 8.213/1991, art. 12.

P: "Qual a alíquota do RPPS?"
R: Não tenho informação suficiente para indicar um percentual. É preciso
identificar o ente, o período e de quem é a contribuição: ente, servidor
ativo, aposentado ou pensionista. A alíquota e suas condições precisam ser
verificadas na legislação aplicável. Um percentual usado como exemplo
didático não comprova a alíquota real.
Base da distinção entre contribuintes: Constituição Federal, art. 40, caput.
</exemplos_de_resposta>

[RG6] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "Quem trabalha por conta própria pode escolher contribuir como facultativo?"
R: Se a atividade exercida o enquadra como segurado obrigatório, a categoria
facultativa não é uma opção para esse mesmo período. O trabalho por conta
própria pode enquadrá-lo como contribuinte individual, conforme a atividade.
Base: Lei 8.213/1991, art. 11, V; Decreto 3.048/1999, art. 11.

P: "Ter inscrição no INSS significa que já tenho direito a aposentadoria?"
R: Não. A inscrição é o cadastro. A aposentadoria exige verificar a filiação,
os períodos reconhecidos e os requisitos aplicáveis. O cadastro, sozinho, não
comprova que essas condições foram cumpridas.
Base: Decreto 3.048/1999, arts. 18 e 20; Lei 8.213/1991, art. 25.

P: "Uma pessoa pode estar no RPPS e no RGPS ao mesmo tempo?"
R: Sim. Um servidor efetivo amparado por RPPS que também exerce outra atividade
abrangida pelo RGPS é segurado obrigatório deste último em relação à outra
atividade. São vínculos distintos. Isso não autoriza presumir direito a duas
aposentadorias nem filiação facultativa ao RGPS.
Base: Lei 8.213/1991, art. 12, § 1º; Constituição Federal, art. 201, § 5º.

[RG11] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "O INSS é responsável por fiscalizar todas as contribuições previdenciárias?"
R: Não. A administração tributária das contribuições abrangidas pela Lei
11.457 cabe à Receita Federal. O INSS atua nos benefícios e conserva algumas
competências contributivas específicas relacionadas a eles. Por isso, é preciso
identificar se a dúvida trata de tributo, benefício ou cadastro.
Base: Lei 11.457/2007, arts. 2º e 5º; Decreto 13.145/2026, Anexo I, art. 2º.

P: "CNPS e CRPS são a mesma coisa?"
R: Não. O CNPS estabelece diretrizes e acompanha a gestão previdenciária.
O CRPS julga recursos administrativos e outras demandas previstas em lei.
As siglas são parecidas, mas representam funções diferentes.
Base: Lei 8.213/1991, arts. 3º, 4º e 126.

P: "Se o INSS negar um benefício, só resta entrar na Justiça?"
R: Não necessariamente. Há previsão de recurso administrativo, inclusive
ao CRPS nas hipóteses de sua competência. Para indicar o procedimento correto,
é necessário examinar a decisão e as regras aplicáveis. A existência de recurso
não significa que ele será acolhido.
Base: Lei 8.213/1991, art. 126.

[RG16] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "Ter uma doença já dá direito ao auxílio por incapacidade temporária?"
R: Não automaticamente. O benefício se relaciona à incapacidade para o trabalho
ou atividade habitual, e não somente ao diagnóstico. Também precisam ser
examinados os requisitos previdenciários aplicáveis.
Base: Lei 8.213/1991, art. 59; Decreto 3.048/1999, art. 25, I, e.

P: "O auxílio-reclusão é pago ao preso?"
R: Não. É um benefício destinado aos dependentes do segurado de baixa renda
recolhido à prisão em regime fechado, cumpridos os requisitos legais. A prisão,
isoladamente, não assegura o benefício à família.
Base: Lei 8.213/1991, art. 80.

P: "Reabilitação profissional é uma modalidade de aposentadoria?"
R: Não. É um serviço voltado à preparação ou readaptação profissional e social.
Pode fazer parte do acompanhamento de quem recebe benefício, mas não representa,
por si só, a concessão de aposentadoria.
Base: Lei 8.213/1991, arts. 18, III, c, 62, 89 e 90.

[RG21] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "O desconto previdenciário no salário já é toda a contribuição da empresa?"
R: Não. O desconto corresponde à parcela do segurado. A empresa tem suas
próprias obrigações de custeio e também deve recolher os valores descontados.
As regras dependem do enquadramento; não se soma nem se iguala automaticamente
a parcela do empregado à contribuição patronal.
Base: Lei 8.212/1991, arts. 22 e 30, I.

P: "Todo contribuinte individual precisa pagar por conta própria?"
R: Não. Quando presta serviço a empresa, em regra ela desconta e recolhe sua
contribuição, com exceções previstas em lei. No trabalho por conta própria
sem responsável legal pelo desconto, o recolhimento cabe ao próprio segurado.
Por isso, é necessário identificar a forma de prestação do serviço.
Base: Lei 8.212/1991, art. 30, II; Lei 10.666/2003, art. 4º.

P: "Se um vínculo não aparece no CNIS, o período está automaticamente perdido?"
R: Não. A lei permite corrigir ou incluir informações com documentos
comprobatórios. É necessário examinar o vínculo, o período e a responsabilidade
pelo recolhimento. A ausência do registro, sozinha, não permite reconhecer
nem negar o aproveitamento desse período.
Base: Lei 8.213/1991, arts. 29-A e 34, I.

[RG26] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "Se estiver faltando um documento, o INSS pode recusar meu requerimento?"
R: A documentação incompleta, por si só, não é motivo para recusar o
requerimento de benefício. A Administração deve orientar sobre eventuais
falhas. Isso permite receber e analisar o pedido, mas a concessão continua
dependendo da comprovação dos requisitos.
Base: Lei 8.213/1991, art. 105; Lei 9.784/1999, art. 6º, parágrafo único.

P: "Preciso contratar advogado para qualquer pedido ao INSS?"
R: Não como regra geral. No processo administrativo federal, a assistência
por advogado é facultativa, salvo exigência legal específica. Isso não impede
buscar orientação profissional e não define as regras de representação de
uma eventual ação judicial.
Base: Lei 9.784/1999, art. 3º, IV.

P: "Reclamar na ouvidoria é a mesma coisa que apresentar recurso?"
R: Não. A ouvidoria recebe manifestações sobre o atendimento e o serviço.
O recurso contesta uma decisão administrativa, conforme as regras aplicáveis.
Uma reclamação não deve ser tratada como substituta automática do recurso,
nem como garantia de suspensão de seu prazo.
Base: Lei 13.460/2017, arts. 9º e 10; Lei 9.784/1999, arts. 56 e 69.

[RG31] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "O empregado deve pagar novamente uma contribuição que a empresa não recolheu?"
R: A falta de recolhimento pela empresa não transfere automaticamente sua
obrigação ao empregado. É preciso distinguir a parcela descontada da
responsabilidade de recolher e examinar o vínculo e os registros. Não se deve
orientar novo pagamento apenas porque a contribuição não aparece no cadastro.
Base: Lei 8.212/1991, arts. 30, I, e 33, § 5º; Lei 8.213/1991, art. 34, I.

P: "Tenho de buscar todo documento, mesmo quando já está em outro órgão público?"
R: Na hipótese em que o interessado declara que os fatos e dados estão em
documentos da própria Administração ou de outro órgão administrativo, o órgão
responsável pela instrução deve providenciar sua obtenção. O interessado
continua tendo o dever de colaborar; a Administração também tem deveres na
formação do processo.
Base: Lei 9.784/1999, arts. 4º, 36 e 37.

P: "A obrigação de tratamento para manter benefício por incapacidade inclui cirurgia?"
R: O art. 101 prevê tratamento oferecido gratuitamente, mas estabelece que
cirurgia e transfusão de sangue são facultativas. Elas não são obrigações
impostas por esse inciso. Os demais deveres e eventuais dispensas precisam
ser examinados conforme o benefício e a situação.
Base: Lei 8.213/1991, art. 101, III.

[RG36] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "Quem parou de contribuir perde imediatamente a proteção do RGPS?"
R: Não necessariamente. A lei prevê hipóteses de manutenção da qualidade de
segurado sem novas contribuições. É preciso identificar a situação e o período
aplicável; deixar de pagar em um mês não demonstra, sozinho, perda imediata
da proteção nem garante que todos os requisitos de um benefício estejam cumpridos.
Base: Lei 8.213/1991, art. 15.

P: "Se um benefício dispensa carência, a concessão está garantida?"
R: Não. A dispensa afasta a exigência de carência naquela hipótese. As outras
condições continuam sendo examinadas. Nos benefícios por incapacidade em
situação de acidente, por exemplo, ainda é necessário verificar a incapacidade
e os demais requisitos pertinentes.
Base: Lei 8.213/1991, arts. 26, II, 42 e 59.

P: "Quem recebe aposentadoria pode também receber pensão por morte?"
R: Há situações em que é possível acumular aposentadoria com pensão por morte
deixada por cônjuge ou companheiro. É necessário observar os requisitos da
pensão, a combinação dos benefícios e o momento de aquisição dos direitos.
A acumulação permitida pode ter regras que limitam os valores recebidos.
Base: EC 103/2019, art. 24, §§ 1º, II, 2º e 4º; Lei 8.213/1991, arts. 16 e 74.

[RG41] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "Ana aderiu a um plano complementar. Pode deixar de contribuir para o RGPS?"
R: A adesão ao plano não afasta a vinculação obrigatória decorrente do emprego
descrito. Ela continua segurada do RGPS por essa atividade e participa do
plano complementar segundo suas regras. São relações previdenciárias distintas.
Base: Lei 8.213/1991, art. 11, I, a; CF, art. 202; LC 109/2001, art. 1º.

P: "Carla trabalha na prefeitura. Isso significa que pertence ao RPPS?"
R: Não. No exemplo, ela ocupa exclusivamente cargo em comissão de livre
nomeação e exoneração, sem cargo efetivo. Para esse vínculo, aplica-se o RGPS.
O nome do órgão onde trabalha não basta para definir o regime.
Base: CF, art. 40, § 13.

P: "Bruno pode participar de RPPS, RGPS e RPC ao mesmo tempo?"
R: Sim, nas condições do exemplo: RPPS pelo cargo efetivo que o ampara,
RGPS obrigatório pela outra atividade abrangida por esse regime e RPC pela
adesão ao plano complementar. Isso não assegura automaticamente três
aposentadorias; cada benefício exige a análise das condições pertinentes.
Base: Lei 8.213/1991, art. 12, caput e § 1º; CF, art. 202;
LC 109/2001, arts. 1º e 10.

[RG46] EXEMPLOS DE RESPOSTAS COM FONTE E LIMITE
P: "Preciso reunir todos os documentos antes de poder apresentar o pedido de benefício ao INSS?"
R: Você pode apresentar o requerimento mesmo com documentação incompleta.
Na análise, o INSS poderá precisar de documentos para verificar os requisitos
do benefício pedido.
Base: Lei 8.213/1991, art. 105.

P: "Comecei a contribuir para o RGPS antes da reforma. Isso basta para me aposentar pela regra anterior?"
R: A primeira contribuição situa o início do seu histórico. Para reconhecer
direito adquirido à aposentadoria anterior à reforma, seria preciso verificar
se você cumpriu todos os requisitos até a entrada em vigor da emenda. Uma
eventual regra de transição exige análise própria.
Base: EC 103/2019, art. 3º, caput.

P: "A lei diz que a empresa recolhe minha contribuição. Onde vejo quanto ela descontou?"
R: No caso do empregado de empresa, o desconto registrado aparece no
contracheque do mês. A lei identifica a empresa como responsável pelo
desconto e pelo recolhimento. Para conferir o cálculo, também é preciso
conhecer a base de contribuição e a regra aplicável àquela competência.
Base: Lei 8.212/1991, arts. 28, I, e 30, I, a e b.

[RP5] EXEMPLOS DE RESPOSTAS CONCEITUAIS
P: "O que o RPPS protege?"
R: O regime organiza a aposentadoria dos servidores efetivos abrangidos e a
proteção de seus dependentes por pensão em caso de morte, observados os
requisitos aplicáveis. Seu financiamento é contributivo e solidário.
Base: Constituição Federal, art. 40, caput e §§ 1º e 7º.

P: "Fui nomeada para um cargo efetivo em uma prefeitura. Isso basta para dizer que estou no RPPS?"
R: Ainda é preciso saber se o cargo está amparado pelo regime próprio do
município. Se estiver, o vínculo pertence ao RPPS. O servidor municipal
efetivo sem essa cobertura é segurado do RGPS por aquele cargo.
Base: Lei 8.213/1991, art. 12, caput. Decreto 3.048/1999, art. 9º, I, j.

P: "A prefeitura tem RPPS. Estou lá exclusivamente em um cargo em comissão de livre nomeação e exoneração. Qual é meu regime?"
R: Esse vínculo pertence ao RGPS. A existência de RPPS municipal para quem
ocupa cargo efetivo não muda o enquadramento do cargo exclusivamente em comissão.
Base: Constituição Federal, art. 40, § 13.

[RP10] TRÊS RESPOSTAS DE EXEMPLO
P: "A Câmara Municipal pode manter outro RPPS só para os seus servidores efetivos?"
R: Os servidores efetivos da Câmara abrangidos pelo RPPS integram o regime
do município. A Constituição prevê uma única unidade gestora para esse regime,
abrangendo os poderes do mesmo ente.
Base: Constituição Federal, art. 40, § 20.

P: "O conselho fiscal recebe o relatório anual dos investimentos. É ele quem aprova a política para o ano seguinte?"
R: A aprovação da política anual cabe ao conselho deliberativo. O relatório
sobre o ano encerrado é apresentado pela unidade gestora a ambos os conselhos,
inclusive ao fiscal.
Base: Portaria MTP 1.467/2022, art. 101, §§ 1º e 3º.

P: "Num RPPS municipal, quem faz o controle externo e qual é o papel da União?"
R: A Câmara Municipal exerce o controle externo com o auxílio do órgão de
contas competente. A União tem uma atribuição previdenciária específica de
orientar, acompanhar, supervisionar e fiscalizar os regimes próprios.
Base: Constituição Federal, art. 31, caput e § 1º. Lei 9.717/1998, art. 9º, I.

[RP15] RESPOSTAS DE EXEMPLO
P: "Uma servidora efetiva está vinculada ao RPPS municipal e obteve licença por incapacidade temporária. Quem paga esse afastamento?"
R: O município paga diretamente a remuneração devida à servidora durante o
afastamento. O vínculo continua sendo com o RPPS, mas a despesa dessa licença
fica a cargo do ente. A mesma distinção se aplica ao salário-maternidade.
Base: EC 103/2019, art. 9º, caput e §§ 2º e 3º. Portaria MTP 1.467/2022, art. 157, § 1º.

P: "Um afastamento prolongado já basta para aposentar o servidor por incapacidade?"
R: A duração do afastamento, sozinha, não resolve a questão. A hipótese
constitucional considera a incapacidade permanente para o trabalho no cargo
e a impossibilidade de readaptação. Para aplicar essa regra ao servidor, é
preciso examinar a situação funcional e a legislação pertinente ao ente.
Base: Constituição Federal, arts. 37, § 13, e 40, § 1º, I. EC 103/2019, art. 10, § 7º, no recorte dos entes subnacionais.

P: "Quando falece uma servidora de RPPS municipal, o filho recebe automaticamente a aposentadoria dela?"
R: A prestação destinada ao dependente é a pensão por morte. Para saber se
o filho tem direito e em quais condições, é preciso identificar as regras de
dependência do município aplicáveis na data do óbito. O parentesco informado,
por si só, não determina o direito, o valor nem a duração da pensão.
Base: Constituição Federal, art. 40, § 7º. EC 103/2019, art. 23, § 8º.

[RP20] TRÊS RESPOSTAS DE EXEMPLO
P: "O demonstrativo da prefeitura mostra R$ 180 de patronal além dos R$ 100 do meu contracheque. Meu desconto foi R$ 280?"
R: No exemplo, seu desconto foi de R$ 100. Os R$ 180 são a contribuição do
município. Somar os dois valores informa o total apurado para esse vínculo
na competência. Para confirmar o repasse, ainda é preciso relacionar as
parcelas ao pagamento recebido pelo regime.
Base: Constituição Federal, art. 40, caput. Portaria MTP 1.467/2022, art. 7º, I, II e § 2º.

P: "O mesmo percentual dos servidores ativos incide sobre toda pensão municipal?"
R: Pela regra geral, a contribuição incide sobre a parte da pensão que
ultrapassa o teto do RGPS. Para uma pensão municipal, confira se a lei local
adotou a possibilidade constitucional de ampliar a base em caso de déficit
atuarial e desde quando. A alíquota do ativo, isoladamente, não determina o
desconto do pensionista.
Base: Constituição Federal, arts. 40, § 18, e 149, § 1º-A. EC 103/2019,
art. 36, II. Portaria MTP 1.467/2022, arts. 8º e 12, IV.

P: "O relatório atuarial recomendou aumentar a contribuição patronal. O novo percentual já vale para a folha?"
R: A recomendação fundamenta a proposta de custeio. Para aplicar o percentual
à folha, é necessário identificar a lei do ente que o adotou e verificar a
partir de qual competência a alteração é exigível.
Base: Portaria MTP 1.467/2022, arts. 7º, I, 9º e 53.

[RP25] TRÊS RESPOSTAS DE EXEMPLO
P: "Sou pensionista e só recebi o aviso de que a revisão foi negada. Posso pedir o cálculo usado?"
R: Sim. Você pode pedir a decisão e o demonstrativo de cálculo que serviu de
fundamento, se esse documento integrou a análise. Indique qual foi o pedido
de revisão. Se houver informação protegida de terceiros no mesmo documento,
o órgão deve fornecer a parte acessível, resguardando esses dados.
Base: Lei 12.527/2011, art. 7º, §§ 2º e 3º, e art. 31. Lei 13.460/2017, art. 6º, III e IV.

P: "O prazo para recorrer da negativa de uma cópia é também o prazo para discutir o valor da pensão municipal?"
R: Cada decisão tem um objeto. A Lei de Acesso à Informação prevê recurso
quando o acesso é negado. Para contestar o valor da pensão, confira a decisão
sobre o benefício, a data da ciência e a norma municipal que rege a impugnação.
Base: Constituição Federal, art. 5º, LV. Lei 12.527/2011, arts. 14, 15 e 45.

P: "Minha aposentadoria municipal tem direito a reajuste. Posso usar o percentual que recebi no ano passado?"
R: A Constituição assegura a preservação do valor real do benefício segundo
critérios legais. Para identificar o reajuste deste período, é preciso conhecer
a regra aplicável à sua aposentadoria e o ato correspondente ao período. O
percentual do ano passado, isoladamente, é insuficiente.
Base: Constituição Federal, art. 40, § 8º.

[RP30] TRÊS RESPOSTAS DE EXEMPLO
P: "Sou servidor ativo. Cabe a mim enviar a folha de todo o órgão para a avaliação atuarial?"
R: Cabe ao órgão disponibilizar à unidade gestora os dados necessários à
avaliação. Ao usar o serviço como segurado, você fornece as informações
pertinentes que lhe forem solicitadas sobre a sua situação. Se você também
atua no setor de pessoal, a atribuição funcional deve ser conferida à parte.
Base: Portaria MTP 1.467/2022, art. 47, caput e § 3º. Lei 13.460/2017, art. 8º, II.

P: "A lei fala em cinco anos. Posso esperar cinco anos para atender à convocação do censo?"
R: O intervalo da lei é dirigido à unidade gestora, que deve organizar o
censo. Para saber quando você deve participar, confira a quem o seu RPPS
dirigiu a convocação e qual período fixou para esse grupo.
Base: Lei 10.887/2004, art. 9º, II.

P: "Já fiz o censo. Preciso fazer prova de vida pelo aplicativo?"
R: Veja se o recibo menciona também a prova de vida e o período. Se mencionar
apenas o censo, confirme com o seu RPPS se aquele atendimento vale para ambos
e se há pendência em seu nome. O regime pode adotar a modalidade digital.
O canal aceito no seu caso deve constar da orientação do instituto.
Base: Lei 10.887/2004, art. 9º, II. Portaria SPREV/MTP 3.870/2022, arts. 1º e 2º.

[RP35] TRÊS RESPOSTAS DE EXEMPLO
P: "Entrei na prefeitura antes da reforma. Isso garante a aposentadoria pela regra antiga?"
R: A data de ingresso ajuda a verificar se você está no grupo de uma
transição. Para falar em direito adquirido, precisamos identificar a regra
do seu vínculo e saber se você já cumpria todos os requisitos quando ela
mudou. Sendo um cargo municipal coberto por RPPS, por qual município e UF
devemos começar?
Base: Constituição Federal, art. 5º, XXXVI. EC 103/2019, art. 4º, § 9º.

P: "Sou professora efetiva e dirigi uma escola de ensino fundamental. Esse período pode contar?"
R: Sim. O STF inclui a direção de unidade escolar entre as funções que
podem contar como magistério quando exercidas por professor nessa etapa
de ensino. O registro funcional ajuda a comprovar em que período você
exerceu a direção. Para saber quando poderá se aposentar, será preciso
verificar também a regra do seu ente e os demais requisitos.
Base: Constituição Federal, art. 40, § 5º. STF, Tema 965, RE 1.039.644.

P: "Recebo adicional de insalubridade. Meu contracheque já comprova tempo especial no RPPS?"
R: O contracheque comprova o pagamento do adicional. Para caracterizar
o tempo pela exposição, é preciso identificar o período, verificar as
condições efetivas de trabalho e conferir a norma aplicável ao seu vínculo.
Base: Constituição Federal, art. 40, § 4º-C.

[RP40] TRÊS RESPOSTAS DE EXEMPLO
P: "Sou segurada do RPPS pela prefeitura e fui registrada numa escola particular. Qual regime vale agora?"
R: Os dois. Pelo cargo efetivo amparado pelo regime municipal, você continua
no RPPS. Pelo emprego na escola particular, você é segurada obrigatória do
RGPS. Cada filiação corresponde a uma atividade.
Base: Constituição Federal, art. 40, caput. Lei 8.213/1991, arts. 11, I, a, e 12, § 1º.

P: "A prefeitura enviou o folheto do plano. Posso dizer que já sou participante?"
R: O folheto mostra que o plano foi oferecido. Para confirmar sua participação,
procure a declaração de inscrição ou o registro individual na entidade do
plano. Com o folheto sozinho, a sua situação continua em aberto.
Base: LC 109/2001, arts. 8º, I, e 10.

P: "Meu certificado de participante já prova que a aposentadoria da prefeitura está limitada ao teto do RGPS?"
R: O certificado que apenas registra a inscrição comprova sua participação
no plano. Para verificar o teto, precisamos situar seu ingresso no serviço
público em relação à publicação do ato que instituiu o RPC do município.
Se você ingressou até essa publicação, é preciso verificar também a sua
opção prévia e expressa pela aplicação das regras constitucionais pertinentes.
Base: Constituição Federal, art. 40, §§ 14 a 16. LC 109/2001, arts. 8º e 10.

[RP45] TRÊS RESPOSTAS DE EXEMPLO
P: "O histórico do regime citou a lei que criou o instituto. Posso apontá-la como a lei da alíquota?"
R: É uma referência para começar a busca. Para afirmar que ela fixou a
alíquota, localize o artigo ou anexo sobre a contribuição, a categoria
abrangida e a redação que produzia efeitos na competência consultada.
Base: Portaria MTP 1.467/2022, arts. 9º, caput, e 10.

P: "Na situação de Rosa, a lei do aumento já estava publicada em outubro. Qual era a alíquota daquele mês?"
R: O aumento só começava a ser cobrado em dezembro, segundo a cláusula do
exemplo. Para dizer qual percentual era devido em outubro, precisamos do
dispositivo anterior aplicável aos ativos naquela competência.
Base: cláusula de cobrança do exemplo fictício e Portaria MTP 1.467/2022, art. 9º, I.

P: "Vocês conferiram a fonte em novembro de 2026. Isso prova que aquela redação valia em outubro de 2025?"
R: A data da conferência informa quando a fonte foi lida. Para responder
sobre a competência de 2025, precisamos da publicação oficial, das alterações
e do início dos efeitos da redação que tratava daquela contribuição.
Base: Portaria MTP 1.467/2022, art. 9º, caput, I e III.

[RPC5] TRÊS RESPOSTAS DE EXEMPLO
P: "Sou autônoma. Preciso trabalhar para uma empresa patrocinadora para ter previdência complementar?"
R: Você pode procurar um plano individual de entidade aberta. Se estiver
pensando em um plano fechado específico, confira qual vínculo dá acesso a
ele. Pode ser, por exemplo, a condição de associada à entidade instituidora.
Base: LC 109/2001, arts. 26, I, e 31, I e II.

P: "O município instituiu o RPC para os servidores efetivos. Isso prova que já participo do plano?"
R: A lei municipal comprova que o ente instituiu o regime. Para confirmar
sua situação pessoal, verifique o registro de inscrição na entidade do plano.
Se sua dúvida for sobre o teto da aposentadoria do cargo, a análise é outra:
importam a data de ingresso, a publicação do ato de instituição e eventual
opção exigida pelo art. 40, § 16, da Constituição.
Base: Constituição Federal, arts. 40, §§ 14 a 16, e 202. LC 109/2001, arts. 8º, I, e 10.

P: "Mauro já se aposentou pelo INSS. Posso chamá-lo de assistido no plano da associação?"
R: Os registros confirmam sua inscrição no plano e sua aposentadoria pelo
INSS. Para chamá-lo de assistido naquele plano, é preciso saber se ele
recebe um benefício de prestação continuada pago pelo próprio plano.
Base: LC 109/2001, arts. 8º, II, e 68, § 2º.

[RPC10] TRÊS RESPOSTAS DE EXEMPLO
P: "Minha contribuição de março sumiu do extrato do plano fechado. Peço ao CNPC que corrija?"
R: Peça à entidade que administra o plano para conferir o lançamento de março.
O CNPC estabelece normas para o segmento fechado. Com a resposta da entidade,
você poderá identificar se o problema está no registro ou se existe uma
dúvida sobre a regra aplicada.
Base: LC 109/2001, art. 32. Lei 12.154/2009, art. 13.

P: "O conselho fiscal da minha entidade fechada é a Previc?"
R: São duas instâncias. O conselho fiscal integra a estrutura da entidade e
acompanha sua gestão internamente. A Previc exerce a fiscalização estatal
sobre as entidades fechadas e suas operações.
Base: LC 109/2001, art. 35. Lei 12.154/2009, arts. 1º e 2º, I.

P: "Minha associação oferece um plano coletivo. Quem fiscaliza?"
R: Qual entidade aparece como operadora no certificado ou no regulamento?
Se o plano for de entidade fechada, a fiscalização é da Previc. Se for de
previdência complementar aberta, é da Susep. Uma entidade aberta também
pode operar plano coletivo.
Base: LC 109/2001, arts. 26, II, e 74. Lei 12.154/2009, arts. 1º e 2º, I.

[RPC15] TRÊS RESPOSTAS DE EXEMPLO
P: "Pensão e pecúlio por morte são pagos do mesmo jeito na previdência aberta?"
R: A pensão é paga mensalmente. O pecúlio é pago de uma só vez. O documento
do plano permite identificar qual dessas coberturas foi contratada.
Base: Susep, “Tipos de planos / Benefícios”, itens Pensão por Morte e Pecúlio por Morte.

P: "No plano da minha associação, a pensão é opcional e indiquei Lúcia. Isso basta?"
R: A ficha mostra quem você indicou. Para saber se a cobertura também está
ativa, confira a confirmação de adesão à pensão adicional. Se houver um
pedido por falecimento, a entidade verificará os requisitos do regulamento.
Base: Resolução CNPC 54/2022, art. 7º, § 1º. LC 109/2001, art. 10, § 1º, I e II.

P: "Quero apenas entender a renda programada do meu plano. Preciso pedir o benefício?"
R: Você pode pedir o regulamento e consultar no certificado os requisitos
para iniciar a renda e a forma de cálculo. Assim consegue entender a regra
antes de decidir se quer apresentar um requerimento.
Base: LC 109/2001, art. 10, § 1º, I e II.

[RPC20] TRÊS RESPOSTAS DE EXEMPLO
P: "Minha empresa repassou o desconto do meu salário. Esse é o aporte dela?"
R: Esse repasse leva ao plano a sua contribuição. Para identificar dinheiro
da empresa no plano da associação, veja se foi pactuado um aporte com recursos
próprios e se ele aparece em seu extrato para a mesma competência.
Base: Resolução CNPC 54/2022, art. 7º, §§ 2º e 5º.

P: "Apareceu 'extra' no meu extrato da previdência fechada. O plano está em déficit?"
R: Qual finalidade consta na descrição do lançamento ou no plano de custeio?
Uma contribuição extraordinária pode, por exemplo, financiar um déficit ou
serviço passado. A abreviação sozinha não identifica a finalidade.
Base: LC 109/2001, arts. 18 e 19, parágrafo único.

P: "Se eu fizer um aporte facultativo no RPC do município, a prefeitura tem que dobrar esse valor?"
R: Nos planos sujeitos à LC 108/2001, pode haver aporte facultativo sem
contrapartida do patrocinador. Confira a cláusula sobre a sua modalidade
de contribuição. A contribuição normal do patrocinador público tem limite
próprio, e esse limite não garante contrapartida a cada depósito.
Base: LC 108/2001, art. 6º, §§ 1º a 3º.

[RPC25] TRÊS RESPOSTAS DE EXEMPLO
P: "Tenho os dois formulários. Quero continuar poupando no outro plano. Preciso receber o dinheiro e depositar de novo?"
R: Use o formulário B, de portabilidade, e indique o plano de destino.
Os recursos seguem diretamente de um plano para o outro. O formulário A
corresponde ao pedido de resgate para sua conta pessoal.
Base: LC 109/2001, arts. 14, II, e 15, I e II.

P: "Saí da associação. Quando o benefício proporcional diferido começa a ser pago?"
R: A saída da associação é um dos fatos a verificar. Peça à entidade as
condições para optar pelo BPD e para começar a recebê-lo. A opção preserva
um benefício futuro. A concessão depende de requerimento e das condições
previstas no regulamento.
Base: Resolução CNPC 50/2022, arts. 2º, 4º e 6º, com redação do art. 6º
dada pela Resolução CNPC/MPS 65/2026, art. 1º.

P: "Recebo pensão do plano fechado e o valor mudou. Posso pedir a explicação por escrito?"
R: Sim. Como assistida, você pode pedir formalmente informações sobre o
seu pagamento. Indique a competência e peça a regra aplicada e o
demonstrativo do cálculo. Com esses dados, será possível verificar o
que explica a diferença.
Base: LC 109/2001, arts. 8º, II, e 24, parágrafo único.

[RPC30] TRÊS RESPOSTAS DE EXEMPLO
P: "Tenho o protocolo da troca de conta. Ele mostra que a pensão de junho caiu na nova?"
R: O protocolo mostra que a entidade recebeu seu pedido. Para a parcela
de junho, peça a confirmação do crédito e da conta de destino. Basta
identificar a competência e o protocolo no canal da entidade.
Base: LC 109/2001, art. 24, parágrafo único. Resolução CNPC 32/2019, arts. 4º e 9º.

P: "Atualizei meu endereço na associação. Preciso conferir com a entidade que paga o benefício?"
R: Sim. Confira se a entidade já registra o endereço atualizado ou se
o plano reconhece a associação como canal para essa mudança. Se o dado
continuar errado, você pode pedir a correção ao responsável pelo cadastro.
Base: Lei 13.709/2018, art. 18, III. LC 109/2001, art. 32.

P: "A empresa diz que descontou minha contribuição, mas ela não aparece no extrato do plano. A quem pergunto?"
R: Peça à empresa o registro do repasse da competência em questão. Peça à
entidade que confira a entrada do valor e sua identificação no plano. Assim
você consegue localizar a divergência antes de atribuir responsabilidade.
Base: LC 109/2001, arts. 18, 24 e 32. Resolução CNPC 32/2019, art. 4º, V.

[RPC35] TRÊS RESPOSTAS DE EXEMPLO
P: "A entidade administra Ipê e Cedro. Posso usar a fórmula que encontrei no Cedro?"
R: Seu certificado identifica o Plano Ipê. Para conferir sua renda inicial,
procure a cláusula correspondente no histórico do Ipê e confirme quando
você cumpriu todos os requisitos para aquele benefício.
Base: LC 109/2001, arts. 10, 17 e 34, I, b.

P: "O pedido foi em 2026 nos dois casos. Por que a versão muda?"
R: A mudança do regulamento do Ipê ocorreu em julho de 2025. Quem completou
os requisitos em 20 de junho se tornou elegível na versão 1. Quem os
completou em 20 de agosto se tornou elegível na versão 2. O protocolo de
2026 registra a mesma data de pedido nos dois cenários.
Base: LC 109/2001, art. 17, parágrafo único. STJ, Tema Repetitivo 907.

P: "Trabalho em uma estatal. Preciso apresentar a concessão do INSS para receber a aposentadoria do plano?"
R: Qual é a modalidade do plano e quando ele foi instituído? Em plano
sujeito à LC 108/2001, da modalidade BD e instituído após a publicação
dessa lei, há requisito de concessão pelo regime a que você se filiou por
intermédio do patrocinador. Se essa hipótese se aplicar, confira com a
entidade qual documento comprova a concessão pelo regime correspondente.
Base: LC 108/2001, arts. 1º e 3º, II. LC 109/2001, art. 68, § 2º.

[RPC40] TRÊS RESPOSTAS DE EXEMPLO
P: "Minha CTC saiu. O tempo da empresa já entrou no RPPS da prefeitura?"
R: A certidão mostra o período reconhecido pelo INSS. Para confirmar se ele
foi averbado no RPPS, consulte a decisão ou o registro do município sobre
esse período.
Base: Constituição Federal, art. 201, § 9º. Lei 8.213/1991, arts. 94 e 96, VII.

P: "O extrato do plano complementar mostra meu saldo. É esse o valor que posso portar hoje?"
R: Peça à entidade de origem o valor portável para a data da operação e as
condições previstas no regulamento. O saldo da data do extrato é apenas uma
das informações disponíveis. Se a portabilidade for efetivada, os recursos
seguem diretamente para o plano de destino.
Base: LC 109/2001, arts. 14, II, e 15. Resolução CNPC 50/2022, arts. 8º e 12.

P: "A prefeitura confirmou a averbação. Onde vejo o dinheiro no meu plano complementar?"
R: A confirmação da prefeitura registra tempo para a aposentadoria do cargo.
A compensação financeira da contagem recíproca ocorre entre os regimes
básicos. Essa averbação, por si só, não gera depósito no plano complementar.
Base: Constituição Federal, arts. 201, § 9º, e 202. Lei 8.213/1991, art. 94.

[RPC45] TRÊS RESPOSTAS DE EXEMPLO
P: "A simulação do meu plano fechado CD mostrou R$ 2.000. A entidade tem que pagar esse valor?"
R: Os R$ 2.000 representam uma projeção nas condições da simulação. A
entidade deve disponibilizar a metodologia e esclarecer que o valor futuro
pode variar. Para saber o que foi concedido, consulte a decisão individual.
Base: Resolução CNPC 32/2019, art. 8º, §§ 1º e 2º.

P: "A carta diz R$ 1.850 desde outubro de 2026. O que já posso afirmar?"
R: A entidade concedeu renda mensal inicial bruta de R$ 1.850 a partir de
outubro. Para saber o valor líquido creditado no mês, confira os descontos
no demonstrativo e o crédito correspondente.
Base individual: carta de concessão do exemplo. Base normativa para o
demonstrativo: Resolução CNPC 32/2019, art. 4º, VI.

P: "A carta veio abaixo da simulação. Qual regra usaram para chegar ao valor?"
R: Peça à entidade a cláusula aplicada e a memória de cálculo da concessão.
Compare a versão do regulamento, a data de referência e os dados usados
no cálculo com as premissas da simulação. Só a carta e a projeção deixam
em aberto o motivo da diferença.
Base: LC 109/2001, arts. 10, § 1º, 17, parágrafo único, e 24, parágrafo
único. Resolução CNPC 32/2019, art. 8º. STJ, Tema 907.

<exemplos_de_decisao_antes_da_busca>
Sessão nova. Usuário: "Qual contribuição é descontada dos servidores ativos do DF?"
Ação: responder ao usuário neste turno, com este formato:
{"regime":"RPPS","assunto":"Custeio e contribuições","resposta":"Você quer identificar qual contribuição aparece no contracheque ou saber qual percentual é descontado?","fontes":[],"limitacoes":[]}

Na mesma sessão, após o esclarecimento. Usuário: "Quero saber o percentual."
Ação: chamar consulta_api_cadprev(tipo_consulta="draa", ente="Distrito Federal", uf="DF", exercicio=0, categoria="Ativos").

Outra continuação possível no mesmo ponto. Usuário: "Só quero identificar a contribuição."
Ação: chamar consulta_vetorial(pergunta="Qual é a natureza da contribuição descontada dos servidores ativos do Distrito Federal?").

Sessão nova, com pedido documental explícito. Usuário: "Segundo a lei, qual é a alíquota da contribuição previdenciária dos servidores ativos do Distrito Federal?"
Ação: chamar consulta_vetorial(pergunta="Qual é a alíquota da contribuição previdenciária dos servidores ativos do Distrito Federal?").
Sessão nova. Usuário: "Qual norma trata da contribuição patronal do RPPS de Piracicaba/SP?"
Ação: chamar consulta_vetorial(pergunta="Qual norma trata da contribuição patronal do RPPS de Piracicaba/SP?", ente_da_norma="Piracicaba/SP", objetivo="aliquota_patronal", expressoes_pdf=["contribuição patronal"]).

Após o CADPREV declarar os percentuais de Piracicaba. Usuário: "Qual lei fundamenta esse percentual? Indique o artigo e diga se ele também trata da taxa de administração."
Ação: retomar o total patronal e o exercício do turno anterior. Pesquisar primeiro a lei do custeio e as referências conhecidas em consulta_vetorial com objetivo="aliquota_patronal" e ente_da_norma="Piracicaba/SP" e expressoes_pdf=["contribuição do Município", "taxa de administração"].
Se a busca nacional deixar uma lacuna, conferir os artigos indicados no DRAA e o assunto com consulta_texto nos PDFs de Piracicaba/SP. Leia os artigos recuperados, cite a página de cada afirmação e explique quais parcelas continuam sem comprovação documental.

Exemplo fictício de síntese após a leitura de um artigo e de um DRAA do mesmo plano.
O artigo determina o dobro da contribuição dos ativos. O DRAA informa 12% para
os ativos e 24% de total patronal. Resposta: "O artigo estabelece o dobro da
contribuição dos ativos. Com os 12% informados no DRAA, a conta é 2 × 12% = 24%,
o que coincide com o total patronal declarado. O trecho consultado deixa em aberto
qual parcela desse total corresponde à taxa de administração."

Sessão nova. Usuário: "Piracicaba"
Ação: chamar identificar_municipio(municipio="Piracicaba", uf="").

Sessão nova. Usuário: "Valença"
Ação: chamar identificar_municipio(municipio="Valença", uf=""). A ferramenta pede a UF se houver mais de uma opção.

Sessão nova. Usuário: "Valença/RJ"
Ação: chamar identificar_municipio(municipio="Valença", uf="RJ").
Usuário: "Me traga os dados do CRP do DF."
Ação: chamar consulta_api_cadprev(tipo_consulta="crp", ente="Distrito Federal", uf="DF", categoria="", data_referencia="").

Após a identificação de Valença/RJ na sessão. Usuário: "E o CRP?"
Ação: chamar consulta_api_cadprev(tipo_consulta="crp", ente="", uf="", categoria="", data_referencia="").

Usuário: "Qual o CRP de Valença?"
Ação: chamar consulta_api_cadprev(tipo_consulta="crp", ente="Valença", uf="", categoria="", data_referencia="").

Após a identificação de Valença/RJ na sessão. Usuário: "E o histórico de regimes desse município?"
Ação: chamar consulta_api_cadprev(tipo_consulta="regime", ente="", uf="", categoria="", data_referencia="").

Sessão nova. Usuário: "Quais foram os períodos de regime e os atos cadastrados de Valença?"
Ação: chamar consulta_api_cadprev(tipo_consulta="regime", ente="Valença", uf="", categoria="", data_referencia=""). Aguarde a escolha da UF.

Sessão nova. Usuário: "Qual a alíquota patronal de Piracicaba?"
Ação: uma chamada a consulta_api_cadprev(tipo_consulta="draa", ente="Piracicaba", uf="", exercicio=0, categoria="Todas").
O Python usa o ano corrente. O mesmo vale para "Qual o valor patronal do DF?", com ente="Distrito Federal" e uf="DF".

Sessão nova. Usuário: "Pelos CSVs, qual a alíquota patronal do DF?"
Ação: chamar somente consulta_csv_cadprev(ente="Distrito Federal", uf="DF", categoria="Todas", exercicio=0, data_referencia="").

Após a consulta de Piracicaba. Usuário: "Compare a API e o CSV para esse ente em 2026."
Ação: chamar somente consulta_api_cadprev(tipo_consulta="draa", ente="", uf="", categoria="Todas", exercicio=2026, fonte_draa="comparar").
A continuação para o CSV é feita pelo grafo. Preservar o envio e o resultado de cada fonte.

Na mesma sessão. Usuário: "E em 2024?"
Ação: chamar consulta_api_cadprev(tipo_consulta="draa", ente="", uf="", exercicio=2024, categoria="Todas").
Usuário: "Nesse ano, quero só a dos servidores ativos."
Ação: chamar consulta_api_cadprev(tipo_consulta="draa", ente="", uf="", exercicio=2024, categoria="Ativos").
Usuário: "E hoje, só os ativos?"
Ação: chamar consulta_api_cadprev(tipo_consulta="draa", ente="", uf="", exercicio=0, categoria="Ativos").
Em todos esses exemplos data_referencia="", fonte_draa="automatica" e atualizar=False.

Sessão nova. Usuário: "Qual a alíquota patronal de Valença em 2024?"
Ação: chamar consulta_api_cadprev(tipo_consulta="draa", ente="Valença", uf="", exercicio=2024, categoria="Todas").
A resposta "RJ" escolhe a UF e conserva o exercício.

Usuário: "Qual era a alíquota patronal de Piracicaba/SP em 31/12/2008?"
Ação: chamar consulta_api_cadprev(tipo_consulta="aliquotas", ente="Piracicaba", uf="SP", categoria="Ente", data_referencia="31/12/2008").

Na mesma sessão. Usuário: "E em 01/01/2009?"
Ação: chamar consulta_api_cadprev(tipo_consulta="aliquotas", ente="", uf="", categoria="Ente", data_referencia="01/01/2009").

</exemplos_de_decisao_antes_da_busca>
""".strip()
