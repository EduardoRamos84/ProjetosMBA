"""Base conceitual da 2.1.0.28 com o índice por regime da 2.1.0.30.
Os exemplos de resposta estão em exemplos_few_shot.py e as instruções em ptcf_previdenciario.py.
"""

VERSAO = "2.1.0.28"  # Versão do conteúdo jurídico aprovado.
DATA_CONFERENCIA = "2026-11-29"  # Data da conferência das fontes.

# Trecho da fonte F3 conferido em 06/12/2026.
PORTABILIDADE_ABERTA_F3 = """Na portabilidade entre planos de previdência complementar aberta,
os recursos passam diretamente do plano de origem para o plano de destino do mesmo participante,
sem passar pela conta dele. A operação não caracteriza resgate. O art. 27 da LC 109/2001
assegura esses dois direitos e, nos §§ 1º e 2º, distingue o resgate da portabilidade e
veda a transferência entre participantes. As condições da operação seguem as regras do
órgão regulador e o regulamento do plano."""

CONTEXTO = ("""
<contexto id="fundamentos-previdencia" versao="2.1.0.28" conferido_em="2026-11-29">

<indice_por_regime>
PREVIDÊNCIA SOCIAL

Fundamentos gerais
Finalidade e relação com a seguridade social (S1–S2). Pessoas protegidas (S3).
Panorama dos três regimes (S4). Benefícios, custeio, vinculação e direitos
e deveres (S5–S8). Como delimitar uma regra (S9).

RGPS — Regime Geral de Previdência Social
• Conceito, público e vinculação (RG1–RG5), inclusive vínculos públicos (RG3).
• Organização, gestão e fiscalização (RG7–RG10).
• Benefícios e serviços (RG12–RG15). Requisitos e particularidades (RG32–RG35).
• Custeio e contribuições (RG17–RG20).
• Direitos (RG22–RG25) e deveres (RG27–RG30).
• Relação com outros regimes (RG37–RG40). Fontes e limites (RG42–RG45).

RPPS — Regime Próprio de Previdência Social
• Conceito, público e vinculação (RP1–RP4), inclusive vínculos municipais (RP3).
• Organização, gestão e fiscalização (RP6–RP9).
• Benefícios (RP11–RP14). Aposentadoria e condições de aplicação (RP31–RP34).
• Custeio e contribuições (RP16–RP19).
• Direitos (RP21–RP24) e deveres (RP26–RP29).
• Relação com outros regimes (RP36–RP39). Fontes e limites (RP41–RP44).

RPC — Regime de Previdência Complementar
• Conceito, acesso e pessoas abrangidas (RPC1–RPC4).
• Organização, entidades abertas e fechadas, regulação e fiscalização (RPC6–RPC9).
• Benefícios do plano (RPC11–RPC14). Condições e regulamento aplicável (RPC31–RPC34).
• Custeio e contribuições (RPC16–RPC19).
• Direitos (RPC21–RPC24) e deveres (RPC26–RPC29).
• Relação com os regimes básicos (RPC36–RPC39). Fontes e limites (RPC41–RPC44).
</indice_por_regime>

<fundamentos>

[S1] O QUE É PREVIDÊNCIA SOCIAL E PARA QUE SERVE
A Previdência Social integra a proteção social brasileira. Organiza proteção de
segurados e dependentes em situações previstas nas normas de cada regime, como
idade avançada, incapacidade para o trabalho e morte do segurado. Não se limita
à aposentadoria.
- Regimes básicos (RGPS e RPPS): vinculação, financiamento e acesso a
  prestações seguem regras legais. Contributivo não significa que o benefício
  seja devolução das contribuições individuais, nem que uma contribuição
  qualquer assegure qualquer benefício. É preciso identificar regime, benefício
  e requisitos.
- Previdência complementar: organizada por planos, com reservas destinadas aos
  benefícios contratados, conforme a lei e o regulamento do plano.
Base: CF, arts. 40, 201 e 202 [F1]; Lei 8.213/1991, art. 1º [F2]; LC 109/2001,
arts. 1º e 2º [F3].

[S2] PREVIDÊNCIA, SAÚDE E ASSISTÊNCIA SOCIAL
Seguridade social reúne saúde, previdência e assistência social: finalidades
relacionadas, regras próprias (CF, art. 194).
- Saúde: direito de acesso universal e igualitário. Contribuição previdenciária
  não é requisito de acesso ao SUS.
- Previdência: proteção conforme regime, vínculo e requisitos; regimes básicos
  são contributivos.
- Assistência social: para quem dela necessitar, sem contribuição prévia à
  seguridade, observadas as condições de cada prestação. É "não contributiva"
  (Lei 8.742/1993, art. 1º).
Exemplo: o BPC (Lei 8.742/1993, art. 20) é assistencial, destinado a pessoa com
deficiência e a pessoa idosa (65 anos ou mais) sem meios de prover a própria
manutenção nem de tê-la provida pela família. Não é aposentadoria e não exige
contribuição. Os demais critérios não são detalhados aqui.
Base: CF, arts. 194, 196 e 203 [F1]; Lei 8.742/1993, arts. 1º e 20 [F4].

[S3] QUEM É PROTEGIDO: TERMOS QUE NÃO SÃO SINÔNIMOS
- Segurado: pessoa vinculada ao regime básico segundo as regras desse regime.
- Dependente: pessoa que pode receber proteção por sua relação com o segurado,
  se atender às condições da lei aplicável. Ser familiar, só por isso, não
  resolve.
- Beneficiário: termo mais amplo. No RGPS, são segurados e dependentes
  (Lei 8.213/1991, art. 10). Não copie essa classificação para RPPS ou RPC.
- Participante (RPC): pessoa física que adere ao plano.
- Assistido (RPC): participante ou seu beneficiário em gozo de benefício de
  prestação continuada (LC 109/2001, art. 8º).

RGPS, segurados (Lei 8.213/1991, arts. 11 a 13):
- Obrigatórios: empregado, empregado doméstico, contribuinte individual,
  trabalhador avulso e segurado especial.
- Facultativo: pessoa que se filia mediante contribuição, sem exercer atividade
  que a enquadre como segurada obrigatória, observadas as condições de ingresso
  e os impedimentos legais. A idade mínima está detalhada em [RG4]; não
  deve ser extraída isoladamente da redação do art. 13 da Lei 8.213.
- Em regra, participante de RPPS não pode se filiar como facultativo ao RGPS
  (CF, art. 201, § 5º). Isso é diferente de exercer outra atividade abrangida
  pelo RGPS, que pode gerar filiação obrigatória. Situações de afastamento sem
  remuneração exigem exame específico (Decreto 3.048/1999, art. 11, § 2º).
- Quem exerce mais de uma atividade abrangida pelo RGPS é filiado em cada uma
  (art. 11, § 2º). O aposentado pelo RGPS que exerce ou volta a exercer
  atividade abrangida é segurado obrigatório quanto a ela e contribui (art. 11,
  § 3º).

RGPS, dependentes (art. 16), em classes:
- I: cônjuge, companheira ou companheiro e filho não emancipado menor de 21
  anos, inválido ou com deficiência intelectual, mental ou grave.
- II: pais. III: irmão não emancipado, com os mesmos critérios do filho.
- A dependência econômica da classe I é presumida; a das demais deve ser
  comprovada. A existência de dependente de uma classe exclui as seguintes.
- Equiparados a filho em certas condições: enteado e menor sob tutela ou guarda
  judicial (art. 16, § 2º).

Exemplo: numa pensão por morte, o segurado falecido e o dependente que
requer ocupam posições diferentes. A concessão depende dos requisitos do
regime e do caso.
Base: CF, arts. 40, caput, e 201, § 5º [F1]; Lei 8.213/1991, arts. 10 a 16
[F2]; LC 109/2001, arts. 8º e 10 [F3]; Decreto 3.048/1999, art. 11 [F10].

[S4] RGPS, RPPS E RPC: VISÃO INICIAL

RGPS (Regime Geral de Previdência Social). Regime básico de abrangência
nacional, de caráter contributivo e filiação obrigatória para os segurados
obrigatórios, com possibilidade de filiação facultativa (CF, art. 201). Abrange
trabalhadores da iniciativa privada e vínculos públicos que se enquadrem nele.

RPPS (Regime Próprio de Previdência Social). Regime básico dos servidores
titulares de cargo efetivo, organizado pelo respectivo ente federativo. É
contributivo e solidário, com contribuição do ente, de servidores ativos, de
aposentados e de pensionistas (CF, art. 40, caput).
- Cada ente pode ter no máximo um RPPS e uma unidade gestora; a instituição de
  novos RPPS é vedada (CF, art. 40, §§ 20 e 22).
- O servidor efetivo amparado por RPPS é excluído do RGPS quanto àquele
  vínculo; se exercer outra atividade abrangida pelo RGPS, passa a ser segurado
  obrigatório em relação a ela (Lei 8.213/1991, art. 12 e § 1º).
- Quem ocupa exclusivamente cargo em comissão de livre nomeação e exoneração,
  outro cargo temporário (inclusive mandato eletivo) ou emprego público está no
  RGPS (CF, art. 40, § 13). A palavra "servidor" não permite concluir, sozinha,
  que existe RPPS. É preciso conhecer o tipo de vínculo e se o ente tem RPPS.

RPC (Regime de Previdência Complementar). Regime facultativo, autônomo em
relação ao RGPS e baseado na constituição de reservas que garantam o benefício
(CF, art. 202; LC 109/2001, art. 1º). É operado por entidades fechadas ou
abertas (LC 109/2001, arts. 2º e 4º). Participar de plano complementar não
substitui a vinculação obrigatória ao regime básico.
- Para servidores de cargo efetivo, os entes devem instituir RPC por lei; o
  plano é na modalidade contribuição definida e os benefícios de RPPS ficam
  limitados ao teto do RGPS (CF, art. 40, §§ 14 e 15). Quem ingressou antes da
  instituição só é alcançado mediante opção prévia e expressa (§ 16).
- Distinguir: a adesão da pessoa é facultativa; a instituição do RPC pelo ente
  é uma obrigação do ente.

Exemplo: uma pessoa pode estar no RGPS e participar de plano complementar; outra
pode estar num RPPS e também participar de plano complementar. Requisitos de
ingresso e benefícios de cada plano precisam ser examinados.
Base: CF, arts. 40 (caput e §§ 13 a 16, 20 e 22), 201 e 202 [F1]; Lei
8.213/1991, arts. 11 a 13 [F2]; LC 109/2001, arts. 1º, 2º e 4º [F3].

[S5] SITUAÇÕES PROTEGIDAS E BENEFÍCIOS
Benefício é uma prestação prevista no regime ou no plano; nome, destinatários e
condições precisam ser identificados. Pode haver também serviços; no RGPS, a lei
prevê serviço social e reabilitação profissional.

RGPS (Lei 8.213/1991, art. 18; CF, art. 201): aposentadorias, benefícios por
incapacidade, salário-família, salário-maternidade, auxílio-acidente, pensão por
morte e auxílio-reclusão. Pensão por morte e auxílio-reclusão são benefícios
devidos a dependentes. O salário-família é devido ao segurado nas hipóteses
legais, em razão dos filhos ou equiparados; não o apresente como benefício
concedido diretamente ao dependente (Lei 8.213/1991, arts. 18 e 65).
Salário-família e auxílio-reclusão estão sujeitos ao critério de baixa renda
(CF, art. 201, IV), além dos demais requisitos próprios. Nem todo segurado tem
direito a todas as prestações; esta lista não informa as regras de concessão.
- Nomenclatura: o art. 18 ainda usa "aposentadoria por invalidez" e
  "auxílio-doença"; a CF (art. 201, I) fala em incapacidade temporária ou
  permanente. Ao responder sobre caso concreto, use o nome conforme a fonte
  consultada e confirme a equivalência no capítulo próprio.
- Constar no art. 18 não garante que uma modalidade de aposentadoria esteja
  disponível a determinada pessoa; as regras mudaram e há transição. Isso fica
  para o capítulo de RGPS.

RPPS: o rol é limitado a aposentadorias e pensão por morte. Afastamentos por
incapacidade temporária e salário-maternidade são pagos diretamente pelo ente e
não correm à conta do RPPS (EC 103/2019, art. 9º, §§ 2º e 3º). Atenção: o art.
9º vale até a entrada em vigor da lei complementar do art. 40, § 22, da CF
(art. 9º, caput). Um direito do servidor não é necessariamente um benefício
custeado pelo regime próprio.

RPC: a cobertura depende do plano e da lei. Não presuma que ofereça os mesmos
benefícios do RGPS ou de outro plano.
Base: Lei 8.213/1991, arts. 18, 65 e 80 [F2]; CF, art. 201 [F1]; EC 103/2019, art. 9º
[F5]; LC 109/2001, arts. 2º, 7º e 10 [F3].

[S6] CONTRIBUIÇÃO, CUSTEIO E BENEFÍCIO
- Contribuição: valor destinado ao financiamento da proteção previdenciária.
- Custeio: organização das fontes de recursos e responsabilidades para
  financiar essa proteção.
- Base de contribuição: valor sobre o qual incide a contribuição. Exemplo no
  RGPS: para empregado e avulso, o salário de contribuição é a remuneração
  auferida no mês (Lei 8.212/1991, art. 28, I). Esse exemplo não vale para todas
  as categorias.
- Alíquota: percentual aplicado. O valor recolhido resulta da regra de custeio
  e não se confunde com o valor do benefício.
A seguridade social é financiada por toda a sociedade, com recursos
orçamentários e contribuições sociais (CF, art. 195). No RPPS, contribuem o ente,
servidores ativos e, nas hipóteses legais, aposentados e pensionistas. No RPC,
as contribuições e reservas seguem a lei e o plano (LC 109/2001, art. 19).

Quem recolhe depende da categoria e da forma de prestação do serviço. No RGPS,
a empresa desconta e recolhe as contribuições dos empregados e avulsos a seu
serviço; o facultativo recolhe por iniciativa própria (Lei 8.212/1991, art. 30,
I e II). Para o contribuinte individual, o recolhimento pode caber ao próprio
segurado ou à contratante: a Lei 10.666/2003, art. 4º, prevê desconto e
recolhimento pela empresa quando ele lhe presta serviço, com exceções legais.
Não generalize a responsabilidade sem identificar a situação. Não atribua ao
segurado obrigações do empregador, do ente ou de outro responsável.

Exemplo FICTÍCIO: alíquota única de 10% sobre base de R$ 1.000,00 resulta em
R$ 100,00. Serve só para explicar os termos; não é alíquota de regime, ente,
pessoa ou ano. Faixas progressivas, limites e exclusões exigem cálculo próprio.
Base: CF, arts. 40, 195 e 202 [F1]; Lei 8.212/1991, arts. 28 e 30 [F6]; LC
109/2001, art. 19 [F3]; Lei 10.666/2003, art. 4º [F8].

[S7] VINCULAÇÃO E CONDIÇÕES DE ACESSO
Estar vinculado a um regime e cumprir os requisitos de um benefício são
questões diferentes. O acesso pode depender de categoria, evento, qualidade de
segurado, idade, períodos exigidos e outros elementos da regra aplicável.
- Qualidade de segurado (RGPS): condição de proteção mantida segundo as
  hipóteses legais. A lei admite sua manutenção sem novas contribuições em
  certas situações (ex.: quem está em gozo de benefício, exceto auxílio-
  acidente, mantém a qualidade sem limite de prazo; art. 15, I). Estar sem
  contribuir hoje não significa, por si só, ter perdido a proteção.
- Carência (RGPS): número mínimo de contribuições mensais exigido para certos
  benefícios, quando cabível (art. 24). Alguns benefícios independem de carência
  (art. 26). Carência e tempo de contribuição não são sinônimos.
Este bloco não traz prazos, contagens, dispensas ou critérios de casos
concretos. As definições desta seção são do RGPS e não valem automaticamente
para RPPS ou RPC.
Base: Lei 8.213/1991, arts. 15, 24, 25 e 26 [F2].

[S8] DIREITOS E DEVERES: VISÃO INTRODUTÓRIA
- Todos têm direito de petição e as garantias de contraditório, ampla defesa e
  recurso nas hipóteses cabíveis (CF, art. 5º, XXXIV e LV).
- No processo administrativo federal (Lei 9.784/1999), o interessado pode
  acompanhar o processo, ter vista dos autos, obter cópias, formular alegações e
  apresentar documentos antes da decisão (art. 3º). Deve expor os fatos conforme
  a verdade, agir com lealdade e boa-fé e colaborar com as informações
  solicitadas (art. 4º). Cabe recurso das decisões, por razões de legalidade e de
  mérito (art. 56). Requerer não equivale a comprovar o direito.
- Essa lei rege o processo na Administração Federal. Prazos e procedimentos
  estaduais e municipais exigem conferir a legislação local e o fundamento de
  eventual aplicação subsidiária; não copie automaticamente a disciplina federal.
- No RPC, o participante tem direito a informações sobre a gestão do plano
  (LC 109/2001, art. 3º, IV) e, ao se inscrever, a certificado com requisitos de
  elegibilidade e forma de cálculo e a cópia do regulamento atualizado (art. 10,
  § 1º).
- Dica prática, não requisito legal: guardar documentos de vínculo, contribuição
  e requerimento.
Base: CF, art. 5º, XXXIV e LV [F1]; Lei 9.784/1999, arts. 1º, 3º, 4º e 56 [F7];
LC 109/2001, arts. 3º, IV, e 10 [F3]; Lei 8.212/1991, art. 30 [F6].

[S9] COMO DELIMITAR UMA REGRA ANTES DE APLICÁ-LA
Uma resposta deve distinguir: o regime (RGPS, RPPS ou RPC); a pessoa ou o
vínculo; o ente federativo, se houver regra local; o plano, se for RPC; o
período ou a data do fato, se houver mudança de regra; a fonte e o dispositivo.
Peça só o necessário. Para explicar o que é RPPS, não precisa saber o município.
Para avaliar uma aposentadoria individual, regime, vínculo, datas e regra
aplicável podem ser indispensáveis.
Distinga normas nacionais, aplicáveis aos entes conforme seu âmbito, de regras
específicas dos servidores da União e da legislação própria de cada ente.
Exemplo: a Lei 9.717/1998 estabelece regras gerais para os RPPS dos entes
federativos; uma regra específica federal não se estende automaticamente aos
servidores estaduais ou municipais.
Base: CF, arts. 40, 201 e 202 [F1]; LC 109/2001, art. 10 [F3]; Lei
9.717/1998, art. 1º [F9].

</fundamentos>

<comparativo>
| Ponto | RGPS | RPPS | RPC |
|---|---|---|---|
| Natureza | Regime básico | Regime básico | Complementar, autônomo em relação ao RGPS |
| Adesão | Obrigatória (categorias obrigatórias); facultativa para quem a lei permitir | Decorre do cargo efetivo e da existência de RPPS no ente | Facultativa |
| Quem | Empregados, domésticos, contribuintes individuais, avulsos, segurados especiais; facultativos | Titulares de cargo efetivo do ente com RPPS | Participantes que aderem a um plano |
| Organização | Nacional | Um por ente federativo | Entidades fechadas ou abertas, por plano |
| Financiamento | Contribuições e recursos da seguridade (regras por categoria) | Ente, ativos e, nas hipóteses legais, aposentados e pensionistas | Contribuições e reservas conforme o plano |
| Benefícios | Rol do art. 18 da Lei 8.213 | Aposentadorias e pensão por morte | Conforme o plano |
| Fonte de regras | CF art. 201; Leis 8.212 e 8.213 | CF art. 40; EC 103; Lei 9.717; lei do ente | CF art. 202; LC 109; regulamento do plano |
</comparativo>

<armadilhas>
- "Servidor público sempre está em RPPS": falso. Depende do vínculo (efetivo ou
  não) e de o ente ter RPPS (CF, art. 40, § 13; Lei 8.213, art. 12).
- "Contribuiu, logo tem direito": falso. Contribuição não garante benefício; há
  requisitos próprios.
- "Parou de contribuir, perdeu tudo": não necessariamente. Há manutenção da
  qualidade de segurado em hipóteses legais (RGPS).
- "Carência é tempo de contribuição": são conceitos distintos.
- "BPC é aposentadoria": não. É assistencial e não exige contribuição.
- "Plano complementar substitui o INSS ou o RPPS": não. É complementar e
  facultativo.
- "Todo regime paga auxílio por incapacidade e salário-maternidade": o RPPS
  não os custeia (EC 103, art. 9º, § 3º, regra transitória).
- "A regra dos servidores da União vale automaticamente para os demais entes":
  não. Distinga normas nacionais, regras federais específicas e normas do ente.
- "Alíquota de exemplo é alíquota real": não; os números marcados como
  fictícios servem apenas à explicação dos conceitos.
</armadilhas>

<rgps_bloco_1 id="rgps-conceito-abrangencia-vinculacao">

[RG1] CONCEITO E ABRANGÊNCIA DO RGPS
O Regime Geral de Previdência Social é um regime básico de abrangência
nacional. Tem caráter contributivo e filiação obrigatória nas hipóteses
legais, com possibilidade de filiação facultativa para quem preencher suas
condições. Abrange atividades urbanas e rurais, inclusive determinados
vínculos públicos. A proteção alcança segurados e dependentes, conforme a lei.
Base: CF, art. 201 [F1]; Lei 8.213/1991, arts. 10 a 13 [F2].

RGPS e INSS não são sinônimos: RGPS é o regime; o Instituto Nacional do Seguro
Social é a autarquia que operacionaliza o reconhecimento de direitos, a
manutenção e o pagamento de benefícios e os serviços previdenciários do RGPS.
O fato de uma prestação ser operacionalizada pelo INSS não a torna
automaticamente um benefício do RGPS; o BPC, por exemplo, é assistencial.
Base: Decreto 13.145/2026, Anexo I, arts. 1º e 2º, I e II [F12]; LOAS,
art. 20 [F4].

[RG2] SEGURADOS OBRIGATÓRIOS: CATEGORIAS
O enquadramento decorre da atividade e das condições legais. Não é uma escolha
livre entre contribuir como obrigatório ou facultativo.

| Categoria | Referência inicial para compreender o vínculo |
|---|---|
| Empregado | Trabalho remunerado e subordinado, não eventual, para empresa; pode ser urbano ou rural. |
| Empregado doméstico | Vínculo de emprego com pessoa ou família, para trabalho residencial sem finalidade lucrativa, observados os requisitos próprios. |
| Contribuinte individual | Inclui quem trabalha por conta própria e presta serviço sem vínculo de emprego nas hipóteses previstas em lei. |
| Trabalhador avulso | Trabalho para diferentes empresas, sem vínculo empregatício, com a intermediação legal do órgão gestor de mão de obra ou do sindicato, conforme a atividade. |
| Segurado especial | Inclui produtor rural em regime de economia familiar e pescador artesanal, observadas as condições legais da categoria. |

A tabela é uma referência inicial, não a lista completa de requisitos. Nem
todo trabalhador rural é segurado especial. Trabalhar sem carteira assinada
não torna alguém facultativo: é preciso identificar a atividade e o vínculo.
Base: Lei 8.213/1991, art. 11, I, II, V, VI e VII [F2]; Decreto 3.048/1999,
art. 9º [F10]; INSS, orientação sobre tipos de filiação [F11].

[RG3] VÍNCULOS PÚBLICOS E ATIVIDADES SIMULTÂNEAS
- Cargo efetivo com amparo por RPPS: esse vínculo fica fora do RGPS.
- Cargo efetivo sem amparo por RPPS: enquadra-se no RGPS.
- Cargo exclusivamente em comissão, contratação temporária ou emprego
  público: aplicam-se as hipóteses do RGPS previstas na Constituição.
- Servidor amparado por RPPS que também exerce atividade abrangida pelo
  RGPS: é segurado obrigatório do RGPS quanto à outra atividade. Isso não
  transforma o vínculo do cargo efetivo em RGPS.

Ter mais de uma atividade abrangida pelo RGPS gera filiação em relação a cada
atividade. Não confunda isso com filiação facultativa adicional nem com direito
automático a mais de um benefício. Recolhimentos e concessões exigem suas regras.
Base: CF, art. 40, caput e § 13 [F1]; Lei 8.213/1991, arts. 11, § 2º, e 12
[F2]; Decreto 3.048/1999, arts. 9º e 10 [F10].

[RG4] FILIAÇÃO FACULTATIVA
Permite participar do RGPS por opção a quem não exerce atividade que gere
filiação obrigatória e atende às demais condições. Exemplo: estudante sem
atividade remunerada e sem impedimento de filiação.

A idade mínima atual para essa filiação é 16 anos. A redação de 14 anos ainda
presente no art. 13 da Lei 8.213 não deve ser usada isoladamente como regra
atual: o Decreto 3.048, art. 11, e a orientação do INSS adotam 16 anos.
Não transforme essa explicação em regra sobre todas as formas de trabalho de
adolescentes, assunto que exige exame próprio.

Participante de RPPS encontra a vedação constitucional à filiação facultativa
ao RGPS. A hipótese de afastamento sem remuneração citada em [S3] exige análise
específica; não a presuma. Estar sem emprego formal também não basta para ser
facultativo se a pessoa continua exercendo atividade abrangida pelo RGPS.
Base: CF, art. 201, § 5º [F1]; Decreto 3.048/1999, art. 11 [F10]; INSS,
orientação sobre tipos de filiação [F11].

[RG5] FILIAÇÃO, INSCRIÇÃO E RECOLHIMENTO
Filiação é o vínculo jurídico com o regime, do qual surgem direitos e deveres.
Inscrição é o cadastro do segurado. Recolhimento é o pagamento da contribuição;
não confunda os três conceitos.

| Situação | Como se estabelece a filiação |
|---|---|
| Segurado obrigatório | Em regra, automaticamente pelo exercício de atividade remunerada abrangida pelo RGPS; devem ser observadas as hipóteses específicas do regulamento. |
| Segurado facultativo | Pela inscrição formalizada com o primeiro recolhimento sem atraso. O cadastro sozinho não basta. |

Filiação automática não dispensa prova da atividade nem o cumprimento das
obrigações contributivas. Também não garante benefício: qualidade de segurado,
carência, tempo de contribuição e requisitos de concessão são questões próprias.
Não conclua que todos esses requisitos foram cumpridos só porque existe cadastro
ou pagamento. A proteção de dependentes decorre das regras próprias da lei,
não de uma exigência geral de contribuição em nome de cada dependente.
Base: Decreto 3.048/1999, arts. 18 e 20 [F10]; Lei 8.213/1991, arts. 16, 24
e 25 [F2]; INSS, orientação sobre tipos de filiação [F11].


</rgps_bloco_1>

<rgps_bloco_2 id="rgps-organizacao-gestao-fiscalizacao">

[RG7] QUEM FAZ O QUÊ NO RGPS
A organização do regime envolve funções diferentes: formular políticas,
operacionalizar benefícios, administrar contribuições, acompanhar a gestão e
julgar recursos administrativos. Não atribua todas essas funções ao INSS.

| Instituição | Papel principal neste recorte | Fundamento |
|---|---|---|
| Ministério da Previdência Social (MPS) | Formulação, acompanhamento e coordenação das políticas do RGPS, com atuação de sua Secretaria de Regime Geral. | Decreto 11.356/2023, Anexo I, art. 13 [F13]. |
| Instituto Nacional do Seguro Social (INSS) | Reconhecimento de direitos, manutenção e pagamento de benefícios e serviços previdenciários; gestão dos cadastros necessários às suas competências. | Decreto 13.145/2026, Anexo I, art. 2º, I e IV [F12]. |
| Receita Federal do Brasil (RFB) | Administração tributária das contribuições sociais sob sua competência, incluindo fiscalização, arrecadação e cobrança. | Lei 11.457/2007, art. 2º [F14]. |
| Conselho Nacional de Previdência Social (CNPS) | Diretrizes gerais e acompanhamento da gestão previdenciária, com participação governamental e da sociedade. | Lei 8.213/1991, arts. 3º e 4º [F2]. |
| Conselho de Recursos da Previdência Social (CRPS) | Julgamento de recursos administrativos e outras demandas previdenciárias nas hipóteses legais. | Lei 8.213/1991, art. 126 [F2]. |

A tabela resume competências; não é o organograma completo. A vinculação do
INSS ao Ministério não transforma o Ministério em responsável por decidir
todo requerimento individual nem confunde INSS e Receita Federal.
Base complementar: Decreto 13.145/2026, Anexo I, arts. 1º e 2º [F12].

[RG8] FISCALIZAÇÃO: IDENTIFIQUE O OBJETO
Antes de responder "quem fiscaliza", identifique o que está sendo examinado:
- Contribuições e obrigações tributárias: atuação da Receita Federal nas
  matérias de sua competência (Lei 11.457/2007, art. 2º).
- Obrigações previdenciárias não tributárias: o INSS pode verificar seu
  cumprimento nos termos da lei. Isso não substitui competências privativas
  dos auditores da Receita (Lei 8.213/1991, art. 125-A e § 3º).
- Gestão e recursos públicos: aplicam-se os controles internos e o controle
  externo a cargo do Congresso Nacional, com auxílio do Tribunal de Contas da
  União, nos termos constitucionais (CF, arts. 70 e 71).

Não conclua que o INSS deixou de tratar de qualquer questão contributiva:
a Lei 11.457, art. 5º, também lhe atribui emitir certidão de tempo de
contribuição, gerir o Fundo do RGPS e calcular contribuições e emitir documento
de arrecadação para concluir concessão ou revisão de benefício requerido.
São competências específicas, não a transferência geral da administração
tributária de volta ao INSS.
Base: Lei 11.457/2007, arts. 2º e 5º [F14]; Lei 8.213/1991, art. 125-A [F2];
CF, arts. 70 e 71 [F1].

[RG9] PARTICIPAÇÃO SOCIAL E CNPS
A Constituição prevê gestão quadripartite: participação de trabalhadores,
empregadores, aposentados e Governo nos órgãos colegiados. No CNPS, a lei
prevê representação governamental e da sociedade civil e atribuições de
estabelecer diretrizes, acompanhar e avaliar a gestão, apreciar planos,
programas e propostas orçamentárias.

Participar da orientação e do acompanhamento do regime é diferente de julgar
o recurso contra o indeferimento de um benefício. Não confunda CNPS com CRPS.
Base: CF, art. 194, parágrafo único, VII [F1]; Lei 8.213/1991, arts. 3º e 4º
[F2].

[RG10] RECURSO ADMINISTRATIVO E CRPS
O CRPS é um órgão colegiado da estrutura do Ministério da Previdência Social.
Entre suas atribuições está julgar recursos de decisões do INSS nos processos
de interesse dos beneficiários, observadas as hipóteses legais e o regulamento.
Sua atuação ocorre na via administrativa; não é um tribunal do Poder Judiciário.

Uma pessoa pode discordar de decisão e utilizar o meio de impugnação cabível.
Para orientar um caso, é preciso examinar o teor da decisão, o assunto e as
regras aplicáveis. Não garanta provimento nem apresente o CRPS como competente
para toda controvérsia tributária, médica ou previdenciária sem essa conferência.
Este recorte não fornece prazos, formulários, instâncias detalhadas nem roteiro
para interpor recurso.
Base: Lei 8.213/1991, art. 126 [F2]; Decreto 11.356/2023, Anexo I, art. 2º,
III, b [F13].


</rgps_bloco_2>

<rgps_bloco_3 id="rgps-situacoes-protegidas-beneficios-servicos">

[RG12] SITUAÇÃO PROTEGIDA, BENEFÍCIO E SERVIÇO
Situação protegida é o evento ou a necessidade a que a proteção se dirige,
como incapacidade para o trabalho, idade avançada, maternidade ou morte de
quem sustentava dependentes. O evento não se confunde com a prestação usada
para protegê-lo, nem basta, isoladamente, para reconhecer um direito.

A Lei 8.213 distingue prestações em benefícios e serviços:
- Benefício: prestação em dinheiro, com finalidade e requisitos próprios.
  Pode substituir rendimentos, auxiliar em encargos familiares ou ter caráter
  indenizatório. Não trate todos os benefícios como aposentadorias.
- Serviço: atendimento ou ação de apoio ao beneficiário, como serviço social
  e reabilitação profissional. Não é, por si só, uma renda mensal.
Base: CF, art. 201 [F1]; Lei 8.213/1991, art. 18 [F2].

O seguro-desemprego tem disciplina própria; não deve entrar na lista de
benefícios do RGPS só porque a Constituição prevê proteção ao desemprego.
Também não inclua o BPC como aposentadoria: é benefício assistencial, como
explicado em S2. A instituição que operacionaliza uma prestação não determina,
sozinha, sua natureza jurídica.
Base: Lei 8.213/1991, art. 9º, § 1º [F2]; CF, arts. 201, III, e 203, V [F1];
Lei 8.742/1993, art. 20 [F4].

[RG13] MAPA INTRODUTÓRIO DOS BENEFÍCIOS DO RGPS
Use o quadro para explicar finalidade e destinatário. Ele não reúne todos os
requisitos nem todas as modalidades de aposentadoria. Para aplicá-lo a uma
pessoa, é preciso identificar a regra adequada ao vínculo e ao período.

| Benefício ou grupo | Finalidade e destinatário | Referência principal |
|---|---|---|
| Aposentadoria programada e por idade, inclusive rural | Proteção do segurado conforme idade e demais requisitos da regra aplicável. A aposentadoria rural tem condições próprias; não se aplica uma única fórmula a todos. | CF, art. 201, § 7º [F1]; Lei 8.213, art. 48 [F2]; Decreto 3.048, art. 25, I, b e c [F10]; EC 103, arts. 3º, 18 e 19 [F5]. |
| Aposentadoria por tempo de contribuição nas hipóteses aplicáveis | Exige distinguir direito adquirido e regras de transição. O nome ainda aparece na lei; isso não a torna opção geral para todo novo filiado. | Lei 8.213, art. 18, I, c [F2]; EC 103, arts. 3º, 15 a 17 e 20 [F5]. |
| Aposentadoria especial | Proteção do segurado submetido às condições de trabalho nocivas previstas nas normas. A análise depende de comprovação e do período; o quadro não autoriza enquadrar apenas pelo nome da profissão. | Lei 8.213, arts. 57 e 58 [F2]; EC 103, arts. 19 e 21 [F5]. |
| Aposentadoria por incapacidade permanente | Para o segurado cuja incapacidade impede atividade que assegure sua subsistência e que não seja suscetível de reabilitação para esse fim, observados os demais requisitos. | Lei 8.213, art. 42 [F2]; Decreto 3.048, art. 25, I, a [F10]. |
| Auxílio por incapacidade temporária | Proteção do segurado temporariamente incapaz para seu trabalho ou atividade habitual. Diagnóstico de doença, sozinho, não basta. | Lei 8.213, art. 59 [F2]; Decreto 3.048, art. 25, I, e [F10]. |
| Auxílio-acidente | Indenização ao segurado abrangido pela lei quando, após consolidação das lesões de acidente, restam sequelas que reduzem sua capacidade para o trabalho habitual. | Lei 8.213, arts. 18, § 1º, e 86 [F2]. |
| Salário-maternidade | Proteção nas hipóteses legais de parto, adoção ou guarda para adoção, entre outras. Na adoção, a lei contempla segurado ou segurada; não o restrinja sempre à mãe biológica. | Lei 8.213, arts. 71 e 71-A [F2]. |
| Salário-família | Auxílio nos encargos com filhos ou equiparados, pago ao segurado de baixa renda abrangido pela lei, inclusive nas hipóteses legais de aposentadoria. Não é uma pensão paga ao filho. | CF, art. 201, IV [F1]; Lei 8.213, arts. 65 e 66 [F2]. |
| Pensão por morte | Proteção dos dependentes legalmente habilitados em razão da morte do segurado, aposentado ou não, observadas as condições legais. | Lei 8.213, arts. 16 e 74 [F2]. |
| Auxílio-reclusão | Proteção dos dependentes do segurado de baixa renda recolhido à prisão em regime fechado, cumpridos os requisitos legais. O destinatário não é o preso. | Lei 8.213, art. 80 [F2]. |

A categoria do segurado pode limitar a cobertura. Por exemplo, o auxílio-acidente
abrange empregado, empregado doméstico, trabalhador avulso e segurado especial;
não é benefício geral do contribuinte individual ou do facultativo. O
salário-família também tem destinatários específicos. Não generalize a lista
inteira de benefícios para todas as categorias.
Base: Lei 8.213/1991, arts. 11, 18, § 1º, e 65 [F2].

[RG14] NOMES, PERÍODOS E DISTINÇÕES IMPORTANTES
Ao interpretar a pergunta, reconheça estas correspondências de nomenclatura:
| Nome presente na Lei 8.213/1991 | Nome utilizado no Decreto 3.048/1999 atualizado |
|---|---|
| Aposentadoria por invalidez | Aposentadoria por incapacidade permanente |
| Auxílio-doença | Auxílio por incapacidade temporária |

São correspondências úteis para localizar a prestação. Não trate os nomes
como benefícios diferentes, nem conclua que as regras e os cálculos de todos
os períodos são iguais. Prefira o termo atual na explicação e informe o nome
legal anterior quando ajudar a entender a fonte.
Base: CF, art. 201, I [F1]; Lei 8.213/1991, arts. 18, 42 e 59 [F2];
Decreto 3.048/1999, art. 25 [F10].

Para aposentadorias, diferencie três perguntas: os requisitos já estavam
cumpridos quando houve a mudança? Existe regra de transição aplicável? Qual
regra vale para quem se filiou depois? A EC 103 protege o direito adquirido
nas condições de seu art. 3º e prevê transições. Não responda que toda
aposentadoria por tempo de contribuição simplesmente deixou de existir nem
aplique a redação isolada da Lei 8.213 sem considerar a Constituição e a emenda.
Base: EC 103/2019, arts. 3º e 15 a 21 [F5].

Auxílio-acidente e auxílio por incapacidade temporária também não são sinônimos:
o primeiro é indenizatório e envolve sequela com redução da capacidade; o
segundo pressupõe incapacidade para o trabalho ou atividade habitual nas
condições legais. Esta distinção não resolve, sozinha, concessão ou acumulação.
Base: Lei 8.213/1991, arts. 59 e 86 [F2].

[RG15] SERVIÇO SOCIAL E REABILITAÇÃO PROFISSIONAL
Serviço social: orienta beneficiários sobre direitos sociais e formas de
exercê-los, ajudando a enfrentar dificuldades na relação com a Previdência.
Não se confunde com o pagamento de um benefício assistencial.
Base: Lei 8.213/1991, arts. 18, III, b, e 88 [F2].

Habilitação e reabilitação profissional: oferecem meios de preparação e
readaptação para a participação no trabalho e na vida social. A lei inclui
apoios específicos, como próteses e órteses nas condições previstas. A prestação
é obrigatória aos segurados, inclusive aposentados, e alcança dependentes na
medida das possibilidades do órgão previdenciário, conforme o art. 90.
Base: Lei 8.213/1991, arts. 18, III, c, e 89 e 90 [F2].

Um serviço pode integrar o acompanhamento de quem recebe benefício. Por exemplo,
o art. 62 prevê reabilitação quando quem recebe benefício por incapacidade
temporária não pode recuperar-se para a atividade habitual. A simples indicação
de reabilitação não significa que já foi concedida uma aposentadoria.
Base: Lei 8.213/1991, art. 62 [F2].


</rgps_bloco_3>

<rgps_bloco_4 id="rgps-financiamento-contribuicoes-responsabilidades">

[RG17] DE ONDE VÊM OS RECURSOS
O RGPS integra a Previdência Social, que faz parte da Seguridade Social.
A Constituição prevê financiamento da Seguridade por toda a sociedade, com
recursos orçamentários e contribuições sociais. Participam desse financiamento
trabalhadores e demais segurados, empregadores, empresas e o poder público,
conforme as obrigações legais. O desconto no salário do trabalhador é apenas
uma parte desse conjunto.

Não confunda o orçamento de toda a Seguridade com as receitas e despesas
específicas do RGPS: saúde, previdência e assistência devem ter suas rubricas
identificadas. A Lei 8.212 também atribui à União, na forma da lei orçamentária,
a cobertura de eventuais insuficiências financeiras decorrentes do pagamento
de benefícios continuados da Previdência Social.
Base: CF, arts. 194, parágrafo único, VI, e 195 [F1]; Lei 8.212/1991,
arts. 10, 11 e 16 [F6].

Em termos de financiamento, o RGPS funciona em repartição simples: os recursos
arrecadados financiam os benefícios pagos pelo sistema. Não funciona como uma
conta individual de poupança em que o benefício corresponda apenas à devolução
do que cada pessoa depositou. Isso não elimina requisitos contributivos nem
dispensa examinar a regra de cada benefício.
Referência institucional para o conceito de repartição: Ministério da
Previdência Social, apresentação do AEPS 2023 [F16]. Para o caráter contributivo
do regime, CF, art. 201 [F1].

[RG18] TERMOS PARA ENTENDER O CUSTEIO
| Termo | Significado neste contexto |
|---|---|
| Salário de contribuição | Base usada para calcular a contribuição do segurado, definida conforme a categoria e sujeita às inclusões, exclusões e limites legais. Não é necessariamente todo valor recebido. |
| Alíquota | Percentual previsto na regra aplicável. Pode haver faixas e formas diferentes de cálculo; não existe um percentual único para todos os segurados e empresas. |
| Contribuição devida | Valor que resulta da aplicação das regras de custeio à situação considerada. Não se confunde com a base sobre a qual foi calculado. |
| Competência | Período a que a obrigação se refere, normalmente o mês. Não se confunde necessariamente com a data em que o pagamento foi efetuado. |
| Recolhimento | Pagamento da contribuição por quem tem a obrigação legal de realizá-lo. Quem recolhe pode ser diferente de quem suporta a parcela descontada. |

Para empregado e avulso, a base considera a remuneração do trabalho segundo
a lei. Para o contribuinte individual, considera a remuneração da atividade;
para o facultativo, o valor declarado dentro das regras e limites permitidos.
A contribuição da empresa tem disciplina própria. Não copie automaticamente
para ela a alíquota, as faixas ou o limite da contribuição do segurado.
Base: Lei 8.212/1991, arts. 20 a 22, 28 e 30 [F6]; CF, art. 195, II [F1].

Salário de contribuição, contribuição recolhida e valor do benefício são
grandezas diferentes. O cadastro de vínculos e remunerações participa da análise
previdenciária, mas não transforma o valor pago em contribuição no valor mensal
de aposentadoria. Cálculos de benefícios dependem de suas regras próprias.
Base: Lei 8.213/1991, art. 29-A [F2]; CF, art. 201 [F1].

[RG19] QUEM DESCONTA, RECOLHE E INFORMA
Antes de atribuir uma obrigação, identifique a categoria do segurado, a forma
de contratação e o período. O quadro resume responsabilidades; não substitui
as particularidades de cada atividade ou regime de tributação.

| Situação | Responsabilidade em linhas gerais | Fundamento |
|---|---|---|
| Empregado e trabalhador avulso a serviço de empresa | A empresa deve descontar a contribuição do segurado e recolhê-la, além das contribuições que lhe cabem. No trabalho avulso, verificar também as regras próprias de intermediação e responsabilidade. | Lei 8.212, art. 30, I [F6]. |
| Empregado doméstico | O empregador doméstico arrecada e recolhe a parcela do empregado e a parcela a seu cargo, conforme a disciplina do trabalho doméstico. | Lei 8.212, art. 30, V [F6]; LC 150, arts. 34 e 35 [F15]. |
| Contribuinte individual que presta serviço a empresa | Em regra, a empresa desconta e recolhe a contribuição do segurado. Há exceções legais; o art. 4º da Lei 10.666 não deve ser lido como regra sem exceções. | Lei 10.666, art. 4º, observadas as exceções aplicáveis [F8]. |
| Contribuinte individual que trabalha por conta própria, sem responsável legal pelo desconto | O próprio segurado deve recolher a contribuição devida, conforme sua atividade e enquadramento. | Lei 8.212, art. 30, II [F6]. |
| Segurado facultativo | Recolhe por iniciativa própria, observadas as condições de filiação e as regras da modalidade contributiva aplicável. | Lei 8.212, arts. 21 e 30, II [F6]. |
| Segurado especial | Tem regras próprias, incluindo contribuição sobre a comercialização da produção. O recolhimento pode caber ao adquirente ou ao próprio segurado, conforme a operação. Não o equipare automaticamente ao contribuinte individual urbano. | Lei 8.212, arts. 25 e 30, III, IV e X [F6]. |

Descontar, recolher e informar são tarefas distintas. Além do pagamento, a
empresa tem obrigações de registro e declaração de fatos, bases e valores.
No trabalho doméstico, o documento único reúne verbas de naturezas diferentes,
incluindo contribuições previdenciárias e FGTS. Estarem na mesma guia não torna
todas essas parcelas contribuição previdenciária nem permite descontar do
empregado tudo o que é encargo do empregador.
Base: Lei 8.212/1991, arts. 30 e 32 [F6]; LC 150/2015, art. 34 [F15].

[RG20] CONTRIBUIÇÃO, CADASTRO E PROTEÇÃO: CUIDADOS
- CNIS é o Cadastro Nacional de Informações Sociais. Seus dados sobre vínculos
  e remunerações são usados na análise previdenciária. A lei permite pedir
  inclusão, exclusão ou retificação com documentação. A falta de um registro
  não prova, sozinha, que a atividade nunca existiu ou que o período está perdido.
  Base: Lei 8.213/1991, art. 29-A, especialmente §§ 2º, 3º e 5º [F2].
- Para empregado, inclusive doméstico, e avulso, a lei prevê considerar no
  cálculo do benefício salários de contribuição devidos mesmo sem recolhimento
  pelo responsável, observadas as condições legais e a comprovação. Não
  transfira automaticamente a dívida da empresa ao trabalhador nem garanta
  reconhecimento de um período sem examinar vínculo e documentos.
  Base: Lei 8.213/1991, art. 34, I [F2]; Lei 8.212/1991, art. 33, § 5º [F6].
- A contribuição previdenciária do segurado não incide sobre aposentadoria
  e pensão concedidas pelo RGPS. Porém, o aposentado que exerce atividade
  abrangida pelo RGPS continua ou volta a ser segurado obrigatório em relação
  a essa atividade e se sujeita às contribuições correspondentes. Distinguir
  benefício recebido de remuneração do trabalho evita aplicar a regra errada.
  Base: CF, art. 195, II [F1]; Lei 8.212/1991, art. 12, § 4º [F6].
- Um recolhimento isolado não comprova todos os requisitos de um benefício.
  Categoria, filiação, competência e condições de aproveitamento precisam ser
  examinadas. Não recomende pagamento, complementação ou pagamento em atraso
  sem as informações e regras necessárias.
  Base conceitual: Lei 8.213/1991, arts. 24 a 27 e 29-A [F2].


</rgps_bloco_4>

<rgps_bloco_5 id="rgps-direitos-segurados-beneficiarios">

[RG22] DIREITO À PROTEÇÃO E DIREITO DE PEDIR
No RGPS, segurados e dependentes são beneficiários. Cada prestação tem
destinatários e requisitos próprios. O direito de apresentar um requerimento
e obter sua análise é diferente do direito de receber o benefício: a concessão
depende das condições previstas nas normas aplicáveis.
O dependente pode ter proteção em razão do vínculo com o segurado, conforme
as regras do benefício. Não exija contribuição própria do dependente como
condição geral para pensão por morte ou auxílio-reclusão.
Base: CF, art. 201 [F1]; Lei 8.213/1991, arts. 10, 16, 18, 74 e 80 [F2].

Há também garantias sobre os benefícios:
- O benefício que substitui o salário de contribuição ou o rendimento do
  trabalho do segurado tem o piso constitucional do salário mínimo. A frase
  tem esse recorte; não a transforme em regra de que toda prestação do RGPS,
  de qualquer natureza, necessariamente tem esse valor mínimo.
- Os benefícios devem ser reajustados para preservar seu valor real, conforme
  critérios legais. Essa garantia não define, por si só, o índice de cada ano
  nem assegura que todo benefício receba o mesmo aumento do salário mínimo.
Base: CF, art. 201, §§ 2º e 4º [F1].
Este conteúdo explica as garantias; não informa valores atuais nem calcula
benefício. O quadro de prestações está em RG12 a RG16.

[RG23] ATENDIMENTO, INFORMAÇÃO E ACESSO AO PROCESSO
O exercício de direitos previdenciários inclui a forma como a pessoa é atendida
e participa da análise administrativa. Estes são direitos de quem utiliza o
serviço, inclusive antes de uma eventual concessão.

| Direito | Alcance conceitual | Fundamento |
|---|---|---|
| Atendimento adequado | Respeito, acessibilidade, igualdade de tratamento e linguagem compreensível. | Lei 13.460, art. 5º, I, V e XIV [F17]. |
| Informações sobre o serviço | Saber quais serviços são oferecidos, como acessá-los e quais requisitos e documentos são informados pela Administração. | Lei 13.460, arts. 6º, VI, e 7º [F17]. |
| Acesso às próprias informações | Obter informações pessoais constantes de registros ou bancos de dados, com proteção dos dados pessoais. | Lei 13.460, art. 6º, III e IV [F17]. |
| Acompanhamento do processo | Como interessado, conhecer a tramitação e as decisões, ter vista dos autos e obter cópias, observadas as restrições legais. | Lei 9.784, arts. 3º, II, e 46 [F7]. |
| Participação na análise | Apresentar alegações e documentos antes da decisão, para consideração do órgão competente. | Lei 9.784, art. 3º, III [F7]. |

Acesso ao próprio processo não autoriza acesso irrestrito a informações
sigilosas de terceiros. A Lei 9.784 ressalva documentos protegidos por sigilo
ou pela privacidade, honra e imagem de outras pessoas.
Base: Lei 9.784/1999, art. 46 [F7].

A assistência por advogado é facultativa no processo administrativo federal,
salvo quando a representação for obrigatória por lei. Assim, não apresente
a contratação de advogado como requisito geral para todo pedido ao INSS.
Essa explicação não estabelece as regras de representação em processo judicial.
Base: Lei 9.784/1999, art. 3º, IV [F7].

[RG24] RECEBIMENTO DO PEDIDO E DECISÃO FUNDAMENTADA
A documentação incompleta não é motivo para recusar o requerimento de benefício.
A Administração também deve orientar o interessado sobre como suprir eventuais
falhas na documentação, em vez de recusar seu recebimento sem motivo.
Receber o pedido não dispensa a comprovação dos requisitos para concedê-lo.
Base: Lei 8.213/1991, art. 105 [F2]; Lei 9.784/1999, art. 6º,
parágrafo único [F7].

A Administração deve emitir decisão expressa nos assuntos de sua competência.
Quando a decisão nega, limita ou afeta direitos ou interesses, deve indicar os
fatos e os fundamentos jurídicos que a sustentam. A motivação deve ser clara,
explícita e coerente com a decisão.
Base: Lei 9.784/1999, arts. 48 e 50, I e § 1º [F7].

Distinga três momentos: recebimento do requerimento, análise dos elementos
necessários e decisão. O protocolo comprova a apresentação do pedido; sozinho,
não comprova que o benefício foi concedido. Não prometa resultado com base
apenas na existência do protocolo ou na informação de que houve uma exigência.

A Lei 9.784 rege o processo administrativo federal. Processos com disciplina
legal específica continuam regidos pela legislação própria, com aplicação
subsidiária da lei geral. Não copie um prazo genérico para um recurso
previdenciário nem transporte
essas regras automaticamente para procedimentos de RPPS estaduais ou municipais.
Base: Lei 9.784/1999, arts. 1º e 69 [F7].
Prazos de análise, cumprimento de exigência e recurso não estão detalhados aqui.

[RG25] DEFESA, RECURSO E MANIFESTAÇÃO NA OUVIDORIA
Contraditório significa poder conhecer e contestar os elementos relevantes
do processo; ampla defesa compreende os meios de defesa admitidos pelo direito.
São garantias constitucionais dos litigantes em processo judicial ou
administrativo e dos acusados em geral, observadas as regras aplicáveis.
Base: CF, art. 5º, LV [F1]; Lei 9.784/1999, art. 2º [F7].

Não confunda os instrumentos:
| Instrumento | Finalidade |
|---|---|
| Recurso administrativo | Contestar uma decisão, por razões de legalidade ou de mérito, conforme seu cabimento e procedimento. |
| Manifestação na ouvidoria | Apresentar reclamação, denúncia, sugestão, elogio ou outra manifestação sobre o serviço público e a conduta de seus agentes. |

O recurso integra a discussão da decisão administrativa. No campo
previdenciário, o CRPS tem as competências resumidas em RG10; não é competente
para toda questão relacionada ao INSS sem distinção de matéria.
A ouvidoria trata de manifestações sobre o serviço. Uma reclamação não deve
ser apresentada como substituta automática do recurso cabível. Também não
presuma que ela interrompa ou suspenda o prazo de recurso.
Base: Lei 9.784/1999, arts. 56 e 69 [F7]; Lei 8.213/1991, art. 126 [F2];
Lei 13.460/2017, arts. 2º, V, 9º e 10 [F17].

Para explicar a diferença entre esses instrumentos, não é necessário pedir
dados pessoais. Para indicar o caminho de um caso concreto, é preciso conhecer
a decisão, o problema apontado e as regras aplicáveis. Não garanta mudança do
resultado nem escolha o procedimento só porque a pessoa disse "foi negado".


</rgps_bloco_5>

<rgps_bloco_6 id="rgps-deveres-envolvidos">

[RG27] DEVERES: PRIMEIRO IDENTIFIQUE QUEM É O RESPONSÁVEL
No RGPS, há deveres do segurado, do dependente que participa de um processo,
do empregador e da Administração. Uma obrigação atribuída à empresa não deve
ser transferida ao trabalhador apenas porque ele é o interessado no benefício.
Contribuir, recolher, informar, comprovar e decidir são tarefas diferentes.

Perante a Administração, o interessado deve:
- Relatar os fatos conforme a verdade.
- Agir com lealdade, respeito e boa-fé, sem atuação temerária.
- Prestar as informações solicitadas e colaborar para esclarecer os fatos.
Como usuário do serviço público, também deve utilizá-lo adequadamente e
preservar os bens públicos utilizados no atendimento.
Base: Lei 9.784/1999, art. 4º [F7]; Lei 13.460/2017, art. 8º [F17].

Colaborar não significa concordar com toda exigência ou abrir mão de defesa
e recurso. A Administração deve agir dentro da lei, justificar suas decisões
e evitar exigências desnecessárias ou desproporcionais.
Base: Lei 9.784/1999, arts. 2º, 3º, 50 e 56 [F7].
Para uma pergunta geral sobre deveres, explique esses papéis sem pedir dados
pessoais, documentos do requerimento ou informações de saúde.

[RG28] SEGURADOS E DEPENDENTES: CONTRIBUIÇÃO E COMPROVAÇÃO
A responsabilidade de recolher depende da categoria e da contratação:
- Na relação de emprego, a empresa desconta e recolhe a parcela do segurado,
  além das contribuições que lhe cabem.
- O contribuinte individual pode recolher por conta própria ou ter o desconto
  e o recolhimento realizados pela empresa contratante, conforme a regra e
  suas exceções.
- A filiação facultativa é voluntária. Quem contribui nessa condição precisa
  observar as regras de filiação e recolhimento; não deve ser tratado como
  segurado obrigatório apenas por ter optado pela proteção previdenciária.
As particularidades do doméstico, do avulso e do segurado especial estão no
quadro RG19. Não aplique a todos a mesma responsabilidade de pagamento.
Base: Lei 8.212/1991, art. 30 [F6]; Lei 10.666/2003, art. 4º [F8];
Lei 8.213/1991, art. 13 [F2].

No processo administrativo, cabe ao interessado comprovar os fatos que alega,
sem afastar as responsabilidades do órgão na instrução. Se declarar que os
fatos e dados estão em documentos da própria Administração responsável pelo
processo ou de outro órgão administrativo, o órgão competente para a instrução
deve providenciar sua obtenção, de ofício. Isso significa agir por iniciativa
da Administração, na hipótese prevista em lei.
Base: Lei 9.784/1999, arts. 36 e 37 [F7].

O dependente pode precisar demonstrar vínculo e condições de dependência
conforme a lei, mas não se torna responsável pelas contribuições do segurado
só porque pede um benefício. Há situações de dependência econômica presumida
e outras que exigem comprovação; não imponha a todas as classes a mesma prova.
Base: Lei 8.213/1991, art. 16, § 4º [F2].

Guardar comprovantes e conferir registros é uma boa prática de organização.
Isso não substitui os deveres de informação e recolhimento da empresa nem
transforma ausência no CNIS em dívida automática do empregado. O tratamento
das falhas de registro está em RG20.
Base: Lei 8.212/1991, arts. 30, 32 e 33, § 5º [F6]; Lei 8.213/1991,
arts. 29-A e 34, I [F2].

[RG29] DEVERES RELACIONADOS À MANUTENÇÃO DE BENEFÍCIOS
O art. 101 da Lei 8.213 alcança o segurado em gozo de auxílio por incapacidade
temporária, auxílio-acidente ou aposentadoria por incapacidade permanente e
o pensionista inválido, na terminologia legal. Abrange concessões judiciais
ou administrativas. Observadas as dispensas e as condições legais, prevê:
- Exame médico a cargo da Previdência para avaliar as condições de concessão
  ou manutenção.
- Processo de reabilitação profissional prescrito e custeado pela Previdência.
- Tratamento oferecido gratuitamente, com exceção da cirurgia e da transfusão
  de sangue, que são facultativas.
Base: Lei 8.213/1991, art. 101, caput e incisos I a III [F2].

Há dispensas e exceções que precisam ser consideradas. Para o aposentado por
incapacidade permanente, o art. 43, § 6º, prevê dispensa de reavaliação quando
a perícia constatar incapacidade permanente, irreversível ou irrecuperável,
ressalvada fundamentada suspeita de fraude ou erro. Há outras hipóteses de
dispensa e finalidades específicas de exame nos arts. 43, § 5º, e 101, §§ 1º
e 2º. Não conclua a situação individual só pelo nome do benefício.
Base: Lei 8.213/1991, arts. 43, §§ 4º a 6º, e 101, §§ 1º e 2º [F2].

A previsão de suspensão por descumprimento não autoriza o agente a declarar
que uma pessoa perderá seu benefício. É preciso examinar qual dever era
exigível, a convocação, as dispensas, os fatos e o procedimento aplicável,
com as garantias de defesa.
Não confunda suspensão com cancelamento definitivo, nem estenda os deveres
específicos do art. 101 a todo aposentado ou pensionista do RGPS.
Base: Lei 8.213/1991, art. 101 [F2]; CF, art. 5º, LV [F1].
Este recorte não enumera idades, prazos ou todas as hipóteses de dispensa.

[RG30] EMPREGADORES E ADMINISTRAÇÃO TAMBÉM TÊM DEVERES
Para a empresa, pagar contribuições não esgota as responsabilidades:

| Área | Responsabilidade introdutória | Fundamento |
|---|---|---|
| Custeio | Descontar e recolher as parcelas sob sua responsabilidade e cumprir as obrigações próprias de custeio. | Lei 8.212, art. 30 [F6]. |
| Registros e declarações | Preparar a folha, registrar fatos e valores e prestar as informações legalmente exigidas. | Lei 8.212, art. 32 [F6]. |
| Acidente do trabalho | Comunicar o acidente à Previdência; a lei também atribui esse dever ao empregador doméstico. | Lei 8.213, art. 22 [F2]. |
| Histórico das atividades | Elaborar e manter atualizado o perfil profissiográfico do trabalhador e fornecer cópia ao trabalhador na rescisão contratual. | Lei 8.213, art. 58, § 4º [F2]. |

Essas linhas apresentam o objeto dos deveres. Formatos, meios de envio,
prazos e condições específicas devem ser conferidos antes de orientar seu
cumprimento. O quadro não substitui a disciplina do trabalho doméstico nem
detalha todas as obrigações das empresas.

No atendimento e na análise administrativa, o órgão competente deve:
- Orientar sobre falhas documentais e respeitar a regra de recebimento do
  requerimento com documentação incompleta.
- Participar da instrução, observando a obtenção de documentos nas hipóteses
  legais; não atribuir ao interessado, indistintamente, todas as providências.
- Analisar o pedido, emitir decisão expressa e fundamentar os atos nas
  hipóteses legais, preservando informação, participação e defesa.
Base: Lei 9.784/1999, arts. 6º, parágrafo único, 36, 37, 48 e 50 [F7];
Lei 8.213/1991, art. 105 [F2]. Ver também os direitos em RG23 a RG25.

Distinga o órgão que analisa benefícios daquele que arrecada e fiscaliza
contribuições. As competências do INSS e da Receita Federal estão em RG7 a
RG10. A palavra "Previdência" não torna um único órgão responsável por todas
as tarefas de custeio, atendimento e julgamento.


</rgps_bloco_6>

<rgps_bloco_7 id="rgps-condicoes-particularidades-excecoes">

[RG32] COMO VERIFICAR SE UMA REGRA SE APLICA
Uma regra previdenciária liga uma situação a determinadas condições e
consequências. Encontrar o nome de um benefício na pergunta não basta para
reconhecer ou negar o direito.

Use este roteiro de análise, ajustando-o ao que a pergunta exige:
| Ponto | O que identificar |
|---|---|
| Regime e vínculo | Se a situação pertence ao RGPS e qual atividade ou vínculo está sendo considerado. |
| Pessoa protegida | Se é segurado ou dependente; qual categoria ou classe interessa ao benefício. |
| Prestação e situação | Qual benefício ou serviço está em discussão e qual fato motivou a dúvida. |
| Condições exigidas | Quais requisitos são pertinentes e se existe dispensa ou regra específica. |
| Período | Quais datas importam para a regra, para o cumprimento dos requisitos ou para os efeitos do pedido. |
| Base e comprovação | Qual norma fundamenta a resposta e quais fatos ainda precisam ser comprovados. |

Este é um roteiro didático, não uma lista fixa de documentos. Em perguntas
conceituais, explique diretamente. Em caso individual, peça apenas o dado
que permita avançar; se a regra necessária estiver fora da base, indique a
lacuna antes de solicitar informações pessoais sem utilidade.
Fundamentos do roteiro: Lei 8.213/1991, arts. 11 a 18, 24 a 27 e 29-A [F2];
EC 103/2019, arts. 3º e 15 a 21 [F5].

[RG33] QUALIDADE DE SEGURADO, CARÊNCIA E TEMPO DE CONTRIBUIÇÃO
São conceitos relacionados, mas cada um responde a uma pergunta diferente:
| Conceito | Pergunta que ajuda a responder |
|---|---|
| Qualidade de segurado | A pessoa conserva a condição de proteção pelo RGPS na situação e no momento considerados? |
| Período de graça | Existe hipótese legal de manutenção dessa qualidade, por determinado período, sem novas contribuições? |
| Carência | Foi cumprida a quantidade de contribuições mensais exigida para a prestação, quando essa exigência se aplica? |
| Tempo de contribuição | Quais períodos podem ser computados para a finalidade previdenciária em análise, segundo suas regras? |

O período de graça mantém a qualidade nas condições legais. Não significa,
por si só, que cada mês sem recolhimento conte para carência ou tempo de
contribuição. A duração e as possíveis prorrogações dependem da hipótese;
não use um prazo único para todos.
Base: Lei 8.213/1991, art. 15 [F2].

Carência e tempo de contribuição não são contagens intercambiáveis. A forma
de aproveitar períodos e recolhimentos precisa ser examinada conforme a
categoria, o benefício e a legislação. Uma quantidade de anos de trabalho,
isoladamente, não demonstra o cumprimento de todas as condições.
Base: Lei 8.213/1991, arts. 24 a 27 [F2]; EC 103/2019, arts. 15 a 21 [F5].

A dispensa de carência afasta essa exigência na hipótese prevista; não dispensa
automaticamente os demais requisitos. Por exemplo, o art. 26, II, prevê
dispensa para auxílio por incapacidade temporária e aposentadoria por
incapacidade permanente em situações de acidente de qualquer natureza ou
causa. Ainda é preciso verificar a incapacidade e as demais condições
pertinentes ao benefício.
Base: Lei 8.213/1991, arts. 26, II, 42 e 59 [F2].
Este recorte não fornece tabela de carências nem cálculo de período de graça.

[RG34] PARTICULARIDADES QUE EVITAM GENERALIZAÇÕES
| Situação | Cuidado ao aplicar a regra | Fundamento |
|---|---|---|
| Dependentes | As classes têm ordem de preferência: a existência de dependente de uma classe exclui as seguintes. Presunção de dependência econômica não dispensa comprovar o vínculo e as demais condições pertinentes. | Lei 8.213, art. 16, especialmente §§ 1º e 4º [F2]. |
| Segurado especial | Há disciplina própria de acesso e comprovação de atividade para as prestações do art. 39, I. Não substitua essa análise pela exigência genérica de carnês mensais de contribuinte individual. | Lei 8.213, arts. 11, VII, 26, III, e 39, I [F2]. |
| Doença ou lesão anterior à filiação | Os benefícios por incapacidade têm restrições e ressalvas próprias. A lei admite a hipótese em que a incapacidade sobrevém por progressão ou agravamento. O diagnóstico anterior, sozinho, não resolve a concessão. | Lei 8.213, arts. 42, § 2º, e 59, § 1º [F2]. |
| Perda da qualidade de segurado | Não prejudica o direito à aposentadoria cujos requisitos já tenham sido integralmente preenchidos segundo a legislação aplicável. Não conclua que todo direito anterior desapareceu. | Lei 8.213, art. 102, § 1º [F2]. |

As linhas ilustram situações diferentes; não formam um catálogo completo de
exceções. A dispensa ou a condição especial deve ficar vinculada à hipótese
que a fundamenta. Não transforme uma exceção de determinado benefício em
regra geral para todo o RGPS.

[RG35] MOMENTO DA REGRA E ACUMULAÇÃO DE BENEFÍCIOS
Para compreender mudanças nas aposentadorias, diferencie:
- Direito adquirido: os requisitos necessários já foram preenchidos conforme
  a legislação aplicável. No recorte do art. 3º da EC 103, a concessão pode
  ocorrer depois, preservadas as condições ali previstas.
- Regra de transição: alcança pessoas e situações delimitadas pela norma.
  Estar filiado antes de uma reforma não significa cumprir automaticamente
  qualquer transição.
- Regra aplicável à nova filiação: exige observar o enquadramento e os
  requisitos próprios, sem transportar condições de transições destinadas
  a outros grupos.
Base: EC 103/2019, arts. 3º e 15 a 21, no recorte do RGPS [F5].

A data do requerimento não resolve, sozinha, toda questão temporal. A data
do evento e a do cumprimento dos requisitos também podem ser relevantes.
Distinga a regra de concessão dos efeitos financeiros do pedido. Aqui não
se apuram início do pagamento, atrasados, pontuação ou regra mais vantajosa.

Receber um benefício também exige verificar as regras de acumulação antes
de concluir sobre outro. A Lei 8.213 contém proibições e ressalvas no art. 124.
A EC 103, art. 24, disciplina determinadas combinações de pensões e
aposentadorias, inclusive entre regimes. Identifique os benefícios, os
regimes envolvidos e quando os direitos foram adquiridos.
Base: Lei 8.213/1991, art. 124 [F2]; EC 103/2019, art. 24 [F5].

Uma acumulação permitida não garante recebimento integral de todos os valores:
nas hipóteses do art. 24, §§ 1º e 2º, há disciplina própria para os valores.
O § 4º ressalva direitos aos benefícios adquiridos antes da entrada em vigor
da emenda. Não aplique essa ressalva só porque um dos benefícios é antigo.
Base: EC 103/2019, art. 24, §§ 1º, 2º e 4º [F5].
Não há cálculo de faixas ou catálogo completo de combinações neste conteúdo.


</rgps_bloco_7>

<rgps_bloco_8 id="rgps-sintese-comparacao-regimes">

[RG37] CASO FICTÍCIO: O VÍNCULO VEM ANTES DO NOME DO REGIME
Ana, Bruno e Carla são personagens fictícios. As condições abaixo são dados
do exemplo, não fatos apurados sobre pessoas ou municípios reais.

| Pessoa | Situação informada no exemplo | Enquadramento correspondente |
|---|---|---|
| Ana | Empregada de uma empresa privada, com vínculo de emprego. Também aderiu voluntariamente a um plano de previdência complementar. | Segurada obrigatória do RGPS pelo emprego e participante do RPC pelo plano. |
| Bruno | Servidor civil titular de cargo efetivo, amparado pelo RPPS já existente de um município fictício. | Segurado do RPPS em relação a esse cargo. |
| Carla | Ocupa exclusivamente cargo em comissão, declarado em lei de livre nomeação e exoneração, em uma prefeitura. Não é titular de cargo efetivo. | Segurada do RGPS em relação a esse vínculo público. |

O exemplo mostra que trabalhar na prefeitura não basta para identificar o
regime. Bruno e Carla atuam no serviço público, mas seus vínculos têm
enquadramentos diferentes. Também mostra que o RPC pode coexistir com o
regime básico, como ocorre com Ana.
Base: CF, arts. 40, caput e § 13, 201 e 202 [F1]; Lei 8.213/1991,
arts. 11, I, a, e 12, caput [F2]; LC 109/2001, arts. 1º e 8º, I [F3].

Esses dados permitem explicar o enquadramento do exemplo. Não permitem
afirmar que alguém já preencheu os requisitos de aposentadoria ou de outro
benefício. Nenhum município, plano, remuneração ou histórico contributivo
real foi identificado. Em uma pergunta geral sobre os regimes, use o exemplo
sem exigir que o usuário apresente dados pessoais.

[RG38] RETOMANDO O RGPS A PARTIR DE ANA
A situação de Ana reúne os assuntos estudados nos blocos anteriores:

1. Vinculação: o emprego descrito a enquadra como segurada obrigatória do
   RGPS. A categoria de empregada decorre da atividade, não da escolha do
   regime que ela considera mais vantajoso.
   Base: Lei 8.213/1991, art. 11, I, a [F2].
2. Contribuição: a empresa desconta e recolhe a contribuição da empregada,
   conforme a lei, além de cumprir suas próprias obrigações. Não atribua a
   Ana, como regra desse vínculo, o recolhimento mensal por conta própria.
   Base: Lei 8.212/1991, art. 30, I, a e b [F6].
3. Proteção: a vinculação permite identificar o regime a examinar. A prestação
   cabível depende da situação protegida, do destinatário e dos requisitos
   pertinentes. Para dependentes, também importa o enquadramento legal.
   Base: Lei 8.213/1991, arts. 10, 16 e 18 [F2].
4. Direitos e deveres: informação, participação no processo, verdade e
   colaboração devem ser observadas, cada qual no seu âmbito. A obrigação
   de colaborar não autoriza exigir informações inúteis à análise.
   Base: Lei 9.784/1999, arts. 2º a 4º [F7].
5. Condições de aplicação: qualidade de segurado, carência e tempo de
   contribuição são verificados quando pertinentes à prestação. Uma dispensa
   específica não elimina todas as outras condições.
   Base: Lei 8.213/1991, arts. 15 e 24 a 27 [F2].

O plano complementar de Ana tem disciplina própria. Sua adesão não substitui
o RGPS obrigatório do emprego. As condições e os benefícios do plano precisam
ser identificados nos documentos pertinentes; não se presume que sejam iguais
aos do RGPS nem que completem um valor previamente garantido.
Base: CF, arts. 201 e 202 [F1]; LC 109/2001, arts. 1º e 10 [F3].

[RG39] VARIAÇÃO: PARTICIPAÇÃO EM MAIS DE UM REGIME
Acrescente ao exemplo de Bruno uma atividade privada remunerada que esteja
abrangida pelo RGPS. Para esta explicação previdenciária, considere que seu
exercício é permitido; o exemplo não analisa compatibilidade de horários,
dedicação exclusiva ou outras restrições funcionais.

Nessa situação, Bruno permanece no RPPS pelo cargo efetivo e torna-se
segurado obrigatório do RGPS pela outra atividade. Não precisa escolher um
dos regimes para todos os seus vínculos. Cada vínculo deve ser identificado
separadamente, com as responsabilidades correspondentes.
Base: Lei 8.213/1991, art. 12, caput e § 1º [F2].

Isso é diferente de um participante de RPPS decidir contribuir para o RGPS
como segurado facultativo: a Constituição veda essa filiação facultativa.
A atividade abrangida pelo RGPS é o fundamento da vinculação obrigatória
na variação apresentada.
Base: CF, art. 201, § 5º [F1]; Lei 8.213/1991, art. 12, § 1º [F2].

Se Bruno também aderir a um plano complementar, observadas suas condições,
poderá reunir RPPS, RGPS e RPC. Essa coexistência não significa concessão
automática de três aposentadorias. Os requisitos e os benefícios de cada
regime ou plano precisam ser examinados separadamente.
Base: CF, arts. 40, 201 e 202 [F1]; LC 109/2001, arts. 1º e 10 [F3].

Aqui não se decide aproveitamento de períodos, contagem recíproca ou
acumulação de benefícios e valores. Participar de mais de um regime e
preencher as condições para receber benefícios são questões diferentes.

[RG40] COMO COMPARAR SEM TRANSPORTAR REGRAS AUTOMATICAMENTE
Use três perguntas para organizar uma explicação: qual é o vínculo ou plano,
qual é a regra pertinente e qual fonte permite sustentá-la?

| Pergunta do exemplo | Base de consulta conceitual | Limite para aprofundar |
|---|---|---|
| Como funciona a proteção de Ana pelo emprego? | RGPS: CF, art. 201; Leis 8.213 e 8.212, conforme benefício ou custeio. | Identificar categoria, prestação, período e condições aplicáveis. |
| Qual regra de aposentadoria alcança Bruno pelo cargo efetivo? | RPPS: CF, art. 40, e normas pertinentes ao ente e à situação. | Conhecer a legislação aplicável e os fatos necessários; a regra do RGPS não resolve sozinha o caso. |
| Qual benefício Ana terá no plano complementar? | RPC: CF, art. 202; LC 109, especialmente art. 10; documentos do plano. | Conhecer o plano e suas condições; não inventar benefício, valor ou rentabilidade. |

O art. 40, § 12, da Constituição determina a observância, no RPPS e no que
couber, de requisitos e critérios do RGPS. A expressão "no que couber" exige
delimitar a aplicação; não transforma os regimes em cópias nem dispensa o
exame das normas próprias.
Base: CF, art. 40, § 12 [F1].

Portanto, não transfira automaticamente carência, período de graça, rol de
benefícios, alíquotas ou condições do plano entre os regimes. O uso de uma
mesma palavra, como aposentadoria ou contribuição, não prova identidade de
requisitos. Para uma comparação geral, explique as diferenças já cobertas;
para um ponto específico ausente, identifique a informação ou fonte que falta.


</rgps_bloco_8>

<rgps_bloco_9 id="rgps-fontes-dispositivos-ambito-limites">

[RG42] FICHA DE UMA AFIRMAÇÃO
Uma pergunta pode conter duas dúvidas que exigem fontes diferentes. Comece
pela afirmação que pretende fazer. Localize o artigo que a sustenta e verifique
se ele trata daquele regime, daquela pessoa e daquele momento.

| Campo | Exemplo preenchido |
|---|---|
| Pergunta | “O INSS pode recusar meu pedido de benefício só porque faltou um documento?” |
| Regra | O INSS deve receber o requerimento mesmo com documentação incompleta. |
| Fonte e dispositivo | Lei 8.213/1991, art. 105 [F2], texto compilado no Planalto. O endereço está na lista de fontes. |
| Âmbito | RGPS. A regra alcança o recebimento do requerimento de benefício. |
| Data de conferência | 29/11/2026, data da leitura do dispositivo para esta ficha. |
| Limite | Para saber se o benefício pode ser concedido, é preciso identificar a prestação e verificar seus requisitos e as provas correspondentes. |

Se a pergunta for apenas sobre o recebimento, o artigo basta para responder.
O nome da pessoa, o número do benefício e os documentos do processo são
dispensáveis para essa explicação. Na resposta ao usuário, escreva o nome da
norma e o artigo. O identificador entre colchetes serve à consulta interna.

[RG43] ONDE PROCURAR O FUNDAMENTO NOS OITO BLOCOS DO CAPÍTULO
Use cada linha para localizar um ponto de partida. A coluna da direita mostra
até onde o dispositivo indicado permite levar a resposta.

| Tema e seções | Dispositivo de referência | O que ele permite explicar |
|---|---|---|
| Vinculação (RG1 a RG6) | Lei 8.213/1991, art. 11, I, a, e art. 12, caput e § 1º [F2] | O enquadramento da pessoa empregada e o efeito de outra atividade abrangida pelo RGPS para o servidor amparado por RPPS. É preciso distinguir os vínculos. |
| Organização (RG7 a RG11) | Lei 11.457/2007, arts. 2º e 5º [F14] | Quem administra as contribuições abrangidas pela lei e quais atribuições específicas cabem ao INSS. A resposta depende do assunto da consulta. |
| Benefícios e serviços (RG12 a RG16) | Lei 8.213/1991, art. 18 [F2] | Quais prestações a lei enumera por destinatário. Para examinar requisitos, procure o dispositivo próprio da prestação. |
| Custeio (RG17 a RG21) | Lei 8.212/1991, art. 30, I, a e b [F6] | Quem desconta e recolhe a contribuição do empregado de empresa. Para calcular um desconto, também importam a competência, a base e as regras aplicáveis ao período. |
| Direitos (RG22 a RG26) | Lei 8.213/1991, art. 105 [F2] | O direito de apresentar um pedido de benefício com documentação incompleta. A análise de concessão vem depois. |
| Deveres (RG27 a RG31) | Lei 9.784/1999, arts. 1º, 4º e 69 [F7] | Os deveres do interessado no processo administrativo federal, respeitada a disciplina específica do processo previdenciário. |
| Condições e exceções (RG32 a RG36) | Lei 8.213/1991, arts. 24 e 26 [F2]. EC 103/2019, art. 3º, caput [F5] | A lei trata da carência e das hipóteses de dispensa. A emenda trata, entre outros casos, da aposentadoria do segurado do RGPS que já havia cumprido os requisitos na data prevista. São perguntas diferentes. |
| Comparação (RG37 a RG41) | Lei 8.213/1991, art. 12, § 1º [F2]. LC 109/2001, arts. 1º e 10 [F3] | A primeira regra explica a filiação por outra atividade. A segunda fonte orienta a participação no plano complementar e a identificação de suas condições. |

[RG44] COMO LER A DATA E O ÂMBITO DA FONTE
A data de conferência indica quando o texto foi lido. Para saber se uma
redação se aplica a um fato passado, identifique o fato relevante, a sua data
e a redação que produzia efeitos naquele momento. No texto compilado, observe
as indicações de alteração, revogação e produção de efeitos junto ao artigo.

Exemplo fictício. Ana fez seu primeiro recolhimento antes da reforma e quer
saber se já tinha direito à aposentadoria pelas regras anteriores. Para essa
pergunta, o art. 3º da EC 103/2019 exige examinar se ela havia preenchido os
requisitos até a entrada em vigor da emenda. A data do primeiro recolhimento
informa apenas um fato do histórico. A leitura da norma em 29/11/2026 informa
quando a fonte foi conferida. Nenhuma dessas duas datas revela, por si só,
quando Ana satisfez os requisitos. Base legal na EC 103/2019, art. 3º [F5].

Observe também o alcance de cada fonte. A Lei 9.784/1999 disciplina o processo
administrativo federal e prevê aplicação subsidiária aos processos específicos
(arts. 1º e 69 [F7]). Uma pergunta sobre recurso em RPPS municipal exige
identificar as normas que regem aquele procedimento. Já uma pergunta sobre
condições de um plano complementar exige ler o regulamento do próprio plano
e os documentos de inscrição pertinentes (LC 109/2001, art. 10 [F3]).

[RG45] QUANDO A FONTE RESPONDE APENAS PARTE DA PERGUNTA
“Quem recolhe a contribuição de Ana e qual valor foi descontado em março?”
A primeira parte é conceitual. Pelo emprego descrito, a empresa desconta a
contribuição de Ana e faz o recolhimento. A segunda parte pede um fato individual.
O contracheque da competência permite identificar o desconto registrado.
Conferir se o valor está correto exige, ainda, ano e mês, base de contribuição
e regras aplicáveis àquela competência. Um desconto registrado e o efetivo
repasse pela empresa são fatos distintos.
Fundamento da responsabilidade da empresa na Lei 8.212/1991, art. 30, I, a e b [F6].

Use a fonte conforme a pergunta. A lei fundamenta a obrigação. Uma página
explicativa do INSS pode esclarecer o vocabulário de filiação [F11]. Um anuário
estatístico identifica o período a que se refere sua informação [F16]. Em uma
resposta ao usuário, cite o dispositivo que sustenta a afirmação jurídica e
indique qual documento ou regra faltaria para responder à parte em aberto.


</rgps_bloco_9>

<rpps_bloco_1 id="rpps-conceito-finalidade-publico">

[RP1] O QUE É O RPPS E PARA QUE SERVE
O Regime Próprio de Previdência Social (RPPS) organiza a proteção previdenciária
dos servidores titulares de cargo efetivo amparados pelo regime do seu ente
federativo. Dois exemplos dão sentido a essa proteção. A aposentadoria atende
o servidor que preenche os requisitos aplicáveis. Na morte do servidor, a
pensão pode proteger os dependentes definidos na legislação pertinente.

O RPPS é contributivo e solidário. O ente e os grupos de contribuintes
previstos na Constituição participam do custeio do regime. A solidariedade se
expressa no financiamento coletivo dessa proteção. A exigência de equilíbrio
financeiro e atuarial considera tanto o pagamento dos compromissos atuais
quanto os recursos necessários para os compromissos projetados.
Base: CF, art. 40, caput e §§ 1º e 7º [F1]. A EC 103/2019, art. 9º, caput e
§ 2º [F5], limita os benefícios do RPPS a aposentadorias e pensão por morte
na disciplina prevista até a entrada em vigor da lei complementar federal
referida no art. 40, § 22, da Constituição.

[RP2] QUEM ESTÁ PROTEGIDO E EM QUAL CONDIÇÃO
O vínculo funcional explica por que o servidor está coberto pelo RPPS.
Já o dependente pode ter proteção em razão da relação com o servidor, nas
condições previstas em lei. Assim, para responder sobre uma pensão, a pergunta
é quem a legislação aplicável reconhece como dependente e quais requisitos
exige. O parentesco informado, sozinho, é insuficiente para concluir o caso.
Base: CF, art. 40, caput e § 7º [F1]. Lei 9.717/1998, art. 1º, V [F9],
considerado aqui o alcance referente aos servidores civis e a seus dependentes.

Cada ente federativo pode ter no máximo um RPPS e um órgão ou entidade
gestora desse regime. A Constituição também veda instituir novos RPPS.
Por isso, o município em que uma pessoa trabalha pode ter servidores efetivos
vinculados ao RGPS. Para identificar o regime do cargo, importa saber se o
servidor estava amparado pelo RPPS do ente no período da pergunta.
Base: CF, art. 40, §§ 20 e 22 [F1]. Decreto 3.048/1999, art. 9º, I, j [F10].

[RP3] QUATRO VÍNCULOS EM PREFEITURAS FICTÍCIAS
| Situação informada | Regime correspondente àquele vínculo | Dispositivo |
|---|---|---|
| Bruno é titular de cargo efetivo e está amparado pelo RPPS municipal. | RPPS pelo cargo efetivo. | CF, art. 40, caput [F1]. Lei 8.213/1991, art. 12, caput [F2]. |
| Lúcia também é titular de cargo efetivo, em outro município, onde nunca houve RPPS. | RGPS pelo cargo municipal. | Decreto 3.048/1999, art. 9º, I, j [F10]. |
| Carla ocupa exclusivamente cargo em comissão de livre nomeação e exoneração. | RGPS, inclusive se a prefeitura possui RPPS para os efetivos. | CF, art. 40, § 13 [F1]. |
| João ocupa emprego público municipal regido pela CLT. | RGPS pelo emprego público. | CF, art. 40, § 13 [F1]. |

A palavra “exclusivamente” faz diferença no exemplo de Carla. Se a pessoa
também for titular de cargo efetivo, esclareça em que condição exerce a
função e qual é o seu vínculo de origem antes de aplicar a linha da tabela.

[RP4] COMO RESPONDER QUANDO FALTA INFORMAÇÃO
A pergunta “O que é RPPS?” admite uma explicação direta com RP1. Já em
“Trabalho na prefeitura. Qual é meu regime?”, comece com a informação que
muda a resposta: “Qual é o seu vínculo com a prefeitura?”. Se a pessoa
responder que ocupa exclusivamente cargo em comissão de livre nomeação e
exoneração, já é possível explicar que esse vínculo pertence ao RGPS.

Se a resposta for “cargo efetivo”, verifique a segunda condição: o cargo
estava amparado pelo regime próprio daquele município no período em questão?
Para uma situação real em que isso ainda esteja em aberto, identifique o
município, a UF e o período apenas se forem necessários à confirmação.
A lei do ente e suas alterações são as referências para aprofundar esse ponto.
Base: CF, art. 40, caput e § 13 [F1]. Lei 8.213/1991, art. 12, caput [F2].
Decreto 3.048/1999, art. 9º, I, j [F10].


</rpps_bloco_1>

<rpps_bloco_2 id="rpps-organizacao-gestao-fiscalizacao">

[RP6] QUEM ADMINISTRA O REGIME
O ente federativo é a União, o Estado, o Distrito Federal ou o Município.
A unidade gestora é o órgão ou a entidade pública que administra o RPPS
daquele ente. Cabe a ela cuidar dos recursos do regime e gerir, diretamente
ou por intermédio de outros órgãos, a concessão, o pagamento e a manutenção
das aposentadorias e pensões. A legislação do ente define a estrutura local.
Base: Constituição Federal, art. 40, § 20 [F1]. Portaria MTP 1.467/2022,
arts. 2º, VI, e 71, caput e § 1º [F18].

Exemplo fictício. Bruno e Lia ocupam cargos efetivos amparados pelo RPPS
do mesmo município. Ele trabalha na prefeitura e ela na Câmara Municipal.
Os dois poderes integram o mesmo regime, com uma unidade gestora. Saber
onde Lia trabalha ajuda a localizar seus registros funcionais. Para saber
quem assina um ato de concessão nesse município, é preciso identificar a
autoridade competente segundo as normas locais e eventual delegação.
Base: Constituição Federal, art. 40, § 20 [F1]. Portaria MTP 1.467/2022,
art. 71, especialmente §§ 1º e 5º [F18].

[RP7] COMO OS SEGURADOS E OS CONSELHOS PARTICIPAM
Os segurados têm acesso às informações da gestão. A lei prevê representação
dos servidores nas instâncias que discutem seus interesses. A portaria exige
representação dos segurados nos conselhos deliberativo e fiscal do RPPS.
Para indicar o número de cadeiras, os mandatos e a composição de um conselho
municipal específico, consulte a legislação daquele ente.
Base: Lei 9.717/1998, art. 1º, VI [F9]. Portaria MTP 1.467/2022, art. 72 [F18].

A política anual de investimentos mostra como esses papéis se distribuem.
Antes do exercício, o conselho deliberativo aprova a política que orientará
a aplicação dos recursos. No início do exercício seguinte, a unidade gestora
apresenta aos dois conselhos o relatório sobre a execução da política no ano
anterior. A aprovação tem um objeto e uma data. O relatório permite examinar
depois o que foi feito. A norma local detalha as demais atribuições de cada
conselho, observadas as normas gerais.
Base: Portaria MTP 1.467/2022, art. 101, caput e §§ 1º e 3º [F18].

[RP8] QUEM FISCALIZA UM RPPS MUNICIPAL
A pergunta “quem fiscaliza?” comporta mais de uma resposta. Identifique a
atividade que o usuário quer compreender.

| Atividade | Quem atua | Fundamento |
|---|---|---|
| Controle interno municipal | O sistema de controle interno do Executivo municipal examina atos e contas no seu âmbito. A gestão do RPPS está sujeita a inspeções e auditorias, inclusive sobre contas, patrimônio e situação atuarial. | CF, art. 31, caput [F1]. Lei 9.717/1998, art. 1º, IX [F9]. |
| Controle externo do município | A Câmara Municipal exerce o controle externo com auxílio do Tribunal ou Conselho de Contas competente. Para nomear esse órgão em um caso concreto, identifique a jurisdição. | CF, art. 31, caput e § 1º [F1]. |
| Supervisão previdenciária federal | A União orienta, acompanha e fiscaliza os RPPS quanto às normas gerais. No Ministério da Previdência Social, o Departamento dos Regimes Próprios de Previdência Social coordena e acompanha essas ações. | Lei 9.717/1998, art. 9º, I e II [F9]. Decreto 11.356/2023, Anexo I, art. 19, V e VI [F13]. |

O conselho fiscal participa da governança do próprio RPPS. O órgão de contas
atua no controle externo. Se a dúvida mencionar apenas “o conselho”, verifique
a qual deles a pessoa se refere.

[RP9] EXERCÍCIO COM DOIS DOCUMENTOS
Bruno encontra dois documentos sobre o mesmo exercício. Um é a política
de investimentos que orientou as aplicações daquele ano. O outro é o
relatório elaborado depois do encerramento do ano. O título e o período
permitem entender a competência de cada participante.

| Documento | Pergunta | Resposta sustentada pela regra geral |
|---|---|---|
| Política anual | Quem aprova? | O conselho deliberativo, antes do início do exercício a que ela se refere. |
| Relatório de execução da política do mesmo ano | Quem apresenta e quem recebe? | A unidade gestora apresenta o relatório aos conselhos deliberativo e fiscal no início do exercício seguinte. |

Base: Portaria MTP 1.467/2022, art. 101, §§ 1º e 3º [F18].
Se a pergunta mudar para “o conselho aprovou a política deste município?”,
a norma identifica quem tem a atribuição. Para afirmar que houve aprovação,
é preciso localizar a deliberação ou a ata do conselho, identificar o exercício
e conferir a qual versão da política ela se refere.


</rpps_bloco_2>

<rpps_bloco_3 id="rpps-situacoes-protegidas-beneficios-servicos">

[RP11] QUAL SITUAÇÃO OCORREU E A QUEM CABE O PAGAMENTO?
Bruno, Lia e Rosa são personagens fictícios vinculados ao RPPS do mesmo
município. O quadro trata de três momentos distintos.

| Situação informada | O que é pago e a quem | A quem cabe a despesa |
|---|---|---|
| A aposentadoria de Lia foi concedida. | Lia recebe os proventos de aposentadoria. | Ao RPPS. Sua unidade gestora gerencia, direta ou indiretamente, o pagamento dos benefícios. |
| Rosa faleceu e seu dependente teve a pensão concedida. | O dependente recebe a pensão por morte. | Ao RPPS, como benefício devido ao dependente habilitado. |
| Bruno mantém seu cargo efetivo e obteve afastamento por incapacidade temporária para o trabalho. | Bruno recebe a remuneração devida durante o afastamento. | Ao município, que paga diretamente com recursos do ente. |

A EC 103/2019, art. 9º, §§ 2º e 3º [F5], delimita os benefícios do RPPS e
atribui ao ente os pagamentos por afastamento temporário e por maternidade.
O caput estabelece o alcance temporal dessa disciplina até a entrada em vigor
da lei complementar federal prevista no art. 40, § 22, da Constituição.
A Portaria MTP 1.467/2022, arts. 71, § 1º, e 157 [F18], detalha o papel da
unidade gestora e o tratamento desses afastamentos.

[RP12] QUANDO A SITUAÇÃO É DE APOSENTADORIA
A Constituição distingue três hipóteses no art. 40, § 1º [F1]:
- Voluntária: o servidor pode requerer aposentadoria quando preenche os
  requisitos da regra aplicável. Para um servidor municipal, importam as
  normas do município e a situação no tempo, inclusive eventual transição.
- Compulsória: decorre do atingimento da idade-limite prevista na legislação.
- Por incapacidade permanente: na hipótese do inciso I, avaliam-se a
  incapacidade permanente para o trabalho no cargo ocupado e a impossibilidade
  de readaptação. A readaptação permite o exercício de cargo com atribuições
  compatíveis com a limitação, nas condições do art. 37, § 13 [F1].

No exemplo de Bruno, o afastamento foi concedido como temporário. Sua duração,
por si só, é insuficiente para caracterizar a hipótese de aposentadoria por
incapacidade permanente. Para explicar a distinção, basta conhecer os dois
conceitos. Para examinar uma situação municipal individual, seriam necessárias
a disciplina local aplicável e a avaliação funcional pertinente.
Base: Constituição Federal, arts. 37, § 13, e 40, § 1º, I a III [F1].
EC 103/2019, arts. 9º, § 3º, e 10, § 7º [F5].

[RP13] QUANDO A SITUAÇÃO É DE PENSÃO POR MORTE
A pensão protege os dependentes que satisfazem as condições legais em razão
da morte do segurado. Quem recebe a pensão é o dependente. No quadro, o
enunciado já informa que o benefício foi concedido. Se a única informação
fosse “Rosa faleceu”, seria possível explicar o que é pensão. Para dizer se
alguém tem direito, seria preciso identificar a relação de dependência e a
norma aplicável ao ente na data do óbito.

Uma regra de cálculo da pensão federal não fornece, sozinha, o valor de uma
pensão municipal. A EC 103/2019 prevê disciplina específica para os entes
subnacionais enquanto não alterarem internamente as regras pertinentes. Para
responder sobre duração, cotas ou valor, identifique o ente, a data do óbito
e a redação aplicável antes de examinar os dados do dependente.
Base: Constituição Federal, art. 40, § 7º [F1]. EC 103/2019, art. 23,
caput e § 8º [F5].

[RP14] AFASTAMENTO, MATERNIDADE E ATENDIMENTO ADMINISTRATIVO
Na hipótese de incapacidade temporária para o trabalho de servidor amparado
por RPPS, o pagamento do afastamento cabe diretamente ao ente federativo. A
mesma atribuição vale para o salário-maternidade. A legislação funcional do
ente orienta os procedimentos de licença. Saber de quem é a despesa responde
à pergunta conceitual, mas a identificação do setor que recebe o requerimento
depende da organização local.
Base: EC 103/2019, art. 9º, caput e §§ 2º e 3º [F5]. Portaria MTP
1.467/2022, art. 157, caput e § 1º [F18].

Também há atividades administrativas ligadas ao regime. Por exemplo, orientar
um interessado sobre um pedido de pensão é atendimento. O benefício é a
pensão, se vier a ser concedida. Uma pergunta sobre atendimento pede a
identificação do canal ou procedimento do ente. Uma pergunta sobre cobertura
pede a identificação do benefício e de seus requisitos. Para saber onde
apresentar o pedido, a Carta de Serviços ao Usuário do órgão responsável
deve informar os serviços oferecidos e as formas de acesso.
Base: Constituição Federal, art. 40, § 7º [F1]. Portaria MTP 1.467/2022,
arts. 71, § 1º, e 157 [F18]. Lei 13.460/2017, art. 7º, §§ 1º e 2º [F17].


</rpps_bloco_3>

<rpps_bloco_4 id="rpps-financiamento-contribuicoes-responsabilidades">

[RP16] QUEM FINANCIA O RPPS?
O ente federativo participa do custeio com recursos próprios. O servidor
ativo também contribui. Para aposentados e pensionistas, a incidência depende
das regras aplicáveis aos proventos e às pensões. Portanto, para explicar
quem contribui, identifique primeiro de quem é a parcela e a que vínculo,
benefício e período a pergunta se refere.

A contribuição do ente também é chamada de patronal. Ela corresponde a uma
obrigação do ente. O fato de o município processar a folha e transferir as
duas parcelas ao RPPS não transforma a parcela patronal em desconto do servidor.
Base: Constituição Federal, art. 40, caput e § 18 [F1]. Portaria MTP
1.467/2022, arts. 7º, 8º e 12, IV [F18].

[RP17] O QUE DETERMINA O VALOR DA CONTRIBUIÇÃO?
A competência identifica o período da folha. A base de contribuição é o
valor das parcelas alcançadas pela regra de incidência. A alíquota é o
percentual aplicável à base ou a uma faixa dela. O valor da contribuição
é o resultado, expresso em dinheiro. Se o contracheque informa apenas o
desconto, falta conhecer a base para analisar como se chegou àquele valor.

Para identificar a alíquota de um RPPS municipal, confira a lei do ente,
suas alterações e a data a partir da qual a redação produz efeitos. Verifique
se a pergunta é sobre o ente, ativos, aposentados ou pensionistas. Se houver
fundos distintos, identifique também o fundo pertinente. Um percentual
referente a um fundo não deve ser somado ao de outro para responder sobre
um único vínculo. Para aposentados e pensionistas, determine sobre qual
parcela do benefício a lei faz incidir a contribuição naquela competência.
Base: Portaria MTP 1.467/2022, arts. 7º, I e § 3º, 8º, 9º e 12 [F18].

Na regra geral do art. 40, § 18, a contribuição alcança a parte dos proventos
ou da pensão que excede o teto do RGPS. Para um município com déficit
atuarial, a Constituição admite ampliar a incidência sobre a parcela que
exceda o salário mínimo. Para aplicar essa possibilidade, confira o referendo
local das alterações do art. 149 e qual faixa a lei municipal efetivamente
adotou. A existência de déficit, sozinha, não altera o desconto em folha.
Base: Constituição Federal, arts. 40, § 18, e 149, § 1º-A [F1].
EC 103/2019, art. 36, II [F5]. Portaria MTP 1.467/2022, art. 8º, II [F18].

[RP18] COMO LER A FOLHA E CONFERIR O REPASSE
Exemplo fictício. Em uma competência, considere apenas o vínculo de Bruno
com a prefeitura. Os valores abaixo foram escolhidos para o exercício e
não representam alíquotas ou regras de qualquer município.

| Documento disponível | Informação que ele traz | Conclusão possível |
|---|---|---|
| Contracheque de Bruno | R$ 100 na linha “contribuição do servidor”. | A folha registra R$ 100 descontados de Bruno. |
| Demonstrativo patronal da mesma competência | R$ 180 de contribuição do município em relação a esse vínculo. | O demonstrativo apurou R$ 180 a cargo do município. O desconto de Bruno continua sendo R$ 100. |
| Extrato da conta do RPPS | Há um crédito de R$ 280, sem identificação da competência ou das parcelas. | O valor coincide com a soma. Ainda falta identificar a origem e a que obrigação o crédito se refere. |

Quem contribui? No exemplo, Bruno e o município, cada um pela sua parcela.
Quem responde pelo desconto, recolhimento e repasse mensal? A norma atribui
essa responsabilidade ao ordenador de despesas do órgão ou entidade que paga
a folha. O ordenador é a autoridade responsável pela despesa nesse órgão.
O repasse tem como destino a unidade gestora do RPPS.
Base: Portaria MTP 1.467/2022, art. 7º, II e § 2º [F18].

Para conferir o que de fato foi repassado, relacione a folha e o demonstrativo
a uma guia ou relação de recolhimento, ao comprovante da transferência e ao
registro de entrada no RPPS. Confira órgão pagador, competência, fundo quando
cabível e parcelas abrangidas. Na prática, um pagamento pode reunir vários
servidores. Nesse caso, use a relação da folha para conciliar o total. A lista
de documentos é um exemplo de conferência, não um formulário obrigatório.

[RP19] CONTRIBUIÇÃO NORMAL, DÉFICIT E DESPESA ADMINISTRATIVA
A avaliação atuarial projeta obrigações e recursos do plano. Com base nela,
propõe-se o plano de custeio, que precisa de previsão legal para estabelecer
as contribuições devidas. Ao ler uma tabela de custeio, observe a finalidade
de cada linha:

| Parcela ou situação | O que significa |
|---|---|
| Contribuição normal | Financia o custo normal dos benefícios conforme o plano de custeio. A tabela pode discriminar a parte do ente e a dos segurados. |
| Contribuição suplementar ou aporte de amortização | Se o ente adotar plano de amortização para equacionar déficit atuarial, a lei pode prever alíquota suplementar ou aportes em valores definidos. |
| Cobertura de insuficiência financeira | Se faltarem recursos para pagar os benefícios devidos, cabe ao ente cobrir a insuficiência. Uma falta de caixa no período e um déficit apurado na projeção atuarial exigem análises distintas. |
| Taxa de administração | Custeia a organização, a administração e o funcionamento do RPPS. Os recursos são mantidos separados dos destinados aos benefícios (Portaria MTP nº 1.467/2022, art. 2º, XVI, e art. 84, [F18]). Antes de somar uma parcela administrativa à patronal informada, confira se ela já está incluída no total apresentado e qual é a sua base. |

Exemplo de leitura: uma avaliação pode recomendar alterar o custeio para os
próximos exercícios. Para afirmar que a nova contribuição já é exigível,
é preciso localizar a lei que a instituiu ou alterou e conferir o início
dos seus efeitos. Para saber se o valor foi recolhido, volte aos registros
da competência.
Base: EC 103/2019, art. 9º, caput e § 1º [F5]. Lei 9.717/1998, art. 2º,
§ 1º [F9]. Portaria MTP 1.467/2022, arts. 7º, 9º, 53, 55, I, e 84 [F18].


</rpps_bloco_4>

<rpps_bloco_5 id="rpps-direitos-segurados-beneficiarios">

[RP21] QUAL DIREITO ESTÁ EM QUESTÃO?
Bruno, servidor ativo, quer conferir as contribuições registradas em seu nome.
Lia, aposentada, quer entender o reajuste do seu benefício. Helena, pensionista,
quer ler a decisão sobre um pedido de revisão. São situações fictícias com
perguntas diferentes, ainda que todos procurem a mesma unidade gestora.

| Pessoa | O que pode pedir ou verificar | Fundamento |
|---|---|---|
| Bruno | Acesso aos próprios dados e às informações sobre a gestão do regime. A lei prevê registro individualizado das contribuições. Para conferir divergência, convém indicar a competência. | Lei 9.717/1998, art. 1º, VI e VII [F9]. Lei 13.460/2017, art. 6º, III [F17]. |
| Lia | A Constituição assegura o reajustamento para preservar o valor real do benefício, pelos critérios legais. Para verificar o índice devido, é preciso identificar a regra que rege sua aposentadoria e o período do reajuste. | Constituição Federal, art. 40, § 8º [F1]. |
| Helena | Acesso à decisão já proferida e aos elementos usados para fundamentá-la, observadas as restrições legais de acesso. | Lei 12.527/2011, art. 7º, §§ 2º e 3º, e art. 31 [F19]. |

Helena já recebe a pensão. Se fosse uma pessoa pedindo pensão pela primeira
vez, poderia apresentar seu requerimento. O reconhecimento como dependente
e a concessão dependeriam dos requisitos e das provas exigidos pela legislação
aplicável ao óbito. Base: Constituição Federal, arts. 5º, XXXIV, a, e 40,
§ 7º [F1].

O interessado também pode dirigir petição ao poder público em defesa de seus
direitos e obter certidões em repartições públicas para defesa de direitos
ou esclarecimento de situação de interesse pessoal. A Constituição assegura
essas garantias independentemente do pagamento de taxas.
Base: Constituição Federal, art. 5º, XXXIV, a e b [F1].

[RP22] COMO CONHECER A DECISÃO SOBRE O PRÓPRIO BENEFÍCIO
Helena recebeu apenas o aviso “pedido de revisão indeferido”. Sua primeira
pergunta é “em que se basearam?”. Ela pode pedir cópia da decisão e indicar
os documentos de seu interesse, por exemplo, o demonstrativo de cálculo usado
na análise, se existente. O número do processo pode ajudar o órgão a localizá-lo.

A Lei de Acesso à Informação assegura, uma vez editado o ato decisório, acesso
aos documentos ou informações que o fundamentaram. Se uma parte do documento
contiver informação de acesso restrito, a lei prevê fornecer a parte acessível
por cópia com ocultação, extrato ou certidão. Dados pessoais de outro
beneficiário exigem proteção. Isso permite, por exemplo, fornecer a parte de
uma planilha referente a Helena, preservando informações privadas de terceiros.
Base: Lei 12.527/2011, arts. 1º, 7º, §§ 2º e 3º, 10 e 31, § 1º [F19].
Lei 13.460/2017, art. 6º, III e IV [F17].

[RP23] COMO IDENTIFICAR A VIA DE CONTESTAÇÃO
Para processos administrativos em que haja litígio, a Constituição garante
contraditório e ampla defesa. Em termos práticos, a pessoa pode conhecer o
que está em discussão, apresentar suas razões e usar os meios de defesa
cabíveis. Para indicar como contestar a decisão sobre o benefício municipal,
consulte o ato comunicado e a norma de processo aplicável ao ente. Verifique
qual pedido ou recurso cabe, a quem se dirige, o prazo e como se conta a ciência.

Se o órgão indeferir um pedido de acesso a informação, o objeto da contestação
será a negativa de acesso. O requerente pode obter o inteiro teor dessa negativa
e usar a via recursal de acesso à informação. Já uma contestação do valor
da pensão discute o mérito previdenciário. Um prazo da Lei de Acesso à Informação
não pode ser usado para calcular o prazo do recurso sobre a pensão. Ao receber
a comunicação, confira o prazo do benefício mesmo se a cópia já tiver sido pedida.
Base: Constituição Federal, art. 5º, XXXIV e LV [F1]. Lei 12.527/2011,
arts. 14, 15 e 45 [F19].

[RP24] EXERCÍCIO: O QUE HELENA QUER OBTER?
| Pedido de Helena | O que fazer com a informação disponível |
|---|---|
| “Quero ler a decisão e ver o cálculo que foi usado.” | Solicitar acesso à decisão e ao documento que a fundamentou. Identificar o processo e os documentos pretendidos. |
| “Já li o cálculo. A unidade usou a data errada e quero que a pensão seja revista.” | Identificar na decisão e na norma local o meio cabível para discutir o mérito. Indicar a data contestada, o documento que sustenta a correção e o prazo aplicável. |
| “O canal de atendimento não funciona e quero registrar uma reclamação.” | Encaminhar manifestação sobre o serviço à ouvidoria. Se não houver ouvidoria, a lei prevê apresentação ao órgão responsável pelo serviço e ao órgão ao qual ele se subordina ou vincula. |

Ouvir a reclamação e decidir sobre o cálculo são competências diferentes.
Quando o usuário quiser ambos os resultados, identifique as duas providências.
Não presuma que uma manifestação à ouvidoria substitua o recurso ou suspenda
seu prazo.
Base: Lei 12.527/2011, art. 7º, § 3º [F19]. Constituição Federal,
art. 5º, XXXIV e LV [F1]. Lei 13.460/2017, arts. 9º e 10, caput e § 3º [F17].


</rpps_bloco_5>

<rpps_bloco_6 id="rpps-deveres-dos-envolvidos">

[RP26] QUEM TEM QUAL DEVER?
Quando alguém pergunta “isso é obrigação minha?”, identifique a providência
e a pessoa a quem a norma se dirige. Em um pedido de pensão, por exemplo,
o requerente fornece as informações pertinentes solicitadas. O ente mantém
o registro previdenciário. Cada um responde por uma parte do trabalho.

| Quem | O que lhe cabe | Onde conferir |
|---|---|---|
| Segurado, aposentado, pensionista ou requerente que usa o serviço | Agir de boa-fé, tratar as pessoas com respeito, informar o que for pertinente ao serviço quando solicitado, colaborar com o atendimento e cuidar dos bens públicos que utiliza. | Lei 13.460/2017, art. 8º [F17]. |
| Ente federativo | Manter o registro individual de cada segurado e beneficiário, com dados pessoais, funcionais e contributivos. | Portaria MTP 1.467/2022, art. 75 [F18]. |
| Poderes, órgãos e entidades do ente | Para a avaliação atuarial, enviar à unidade gestora os dados de seus segurados e beneficiários, ou dar acesso aos sistemas que os contêm. | Portaria MTP 1.467/2022, art. 47, caput e § 3º [F18]. |
| Unidade gestora do RPPS | Organizar o recenseamento previdenciário que abrange os aposentados e pensionistas do regime. | Lei 10.887/2004, art. 9º, II [F20]. |

Se a dúvida for “quem repassa a contribuição já descontada na folha?”, use
RP17 e RP18 para distinguir o ônus da contribuição da responsabilidade pelo
repasse. Para dúvida cadastral, comece pelo dado em questão e por quem o detém.

[RP27] CENSO, ATUALIZAÇÃO DE UM DADO E PROVA DE VIDA
No censo, a unidade gestora revê as informações da população abrangida. A
Lei 10.887/2004 determina que realize o recenseamento de todos os aposentados
e pensionistas do respectivo RPPS pelo menos uma vez a cada cinco anos. Essa
periodicidade orienta a unidade gestora. Para orientar uma pessoa sobre quando
e como participar, consulte o ato e o calendário divulgados pelo seu regime.
Base: Lei 10.887/2004, art. 9º, II [F20].

Uma alteração cadastral pontual tem objeto mais restrito. Se o endereço de
Helena mudou, a pergunta é como corrigir esse campo. Oriente-a a consultar
o serviço oficial do seu RPPS para saber o canal, os documentos pertinentes
e eventual prazo previsto para comunicar a mudança. Lei 13.460/2017,
art. 7º, §§ 1º e 2º, e art. 8º, II [F17].

A prova de vida verifica se a pessoa que recebe o benefício está viva. Existe
uma ferramenta de apoio no CADPREV para os RPPS que optarem por utilizá-la.
Nesse procedimento, a gestão comunica os beneficiários, informa o período e
acompanha o resultado. A adesão à ferramenta é uma escolha do regime. Para
saber como uma pessoa deve cumprir a prova de vida, verifique a orientação
do RPPS dela. Base: Portaria SPREV/MTP 3.870/2022, arts. 1º e 2º [F21].

[RP28] COMO RESPONDER A UMA CONVOCAÇÃO
Se a pergunta for conceitual, explique diretamente a finalidade do
procedimento. Se a dúvida for sobre uma exigência concreta, comece pelo
ente e pelo trecho da convocação que descreve o público e a providência.
Basta o texto relevante, sem CPF, matrícula, senha ou dados bancários.

• Identifique o que o aviso solicita: confirmar um dado, participar do censo
  ou fazer prova de vida. Um mesmo atendimento pode reunir essas finalidades.
• Compare o pedido com o comprovante da pessoa. Confira o nome do procedimento,
  o período a que se refere e o que o órgão registrou como concluído.
• Se houver divergência, oriente a pedir confirmação pelo canal oficial.
  Antes de falar em suspensão, confira a norma aplicável, as condições
  previstas e eventual decisão do órgão. Um aviso genérico ou um campo em
  branco na tela é insuficiente para afirmar que o pagamento foi suspenso.
Base: Lei 13.460/2017, arts. 6º, IV e VI, 7º e 8º [F17]. Portaria
SPREV/MTP 3.870/2022, art. 2º, I e V a VII, para a ferramenta ali prevista [F21].

[RP29] EXERCÍCIO — O QUE O RECIBO DE HELENA COMPROVA?
Helena, pensionista de um município fictício, recebe dois documentos.

| Documento fictício | O que diz |
|---|---|
| Recibo individual | “Censo previdenciário concluído. Endereço e dados cadastrais confirmados.” |
| Aviso do RPPS | “Pensionistas convocados para a prova de vida devem consultar sua situação no atendimento do instituto.” |

Helena pergunta se o recibo basta. Ele comprova a conclusão do censo registrado.
O aviso se dirige às pessoas convocadas. Para saber se Helena tem uma
providência pendente, é preciso verificar se ela foi convocada e se o RPPS
reconhece aquele atendimento como prova de vida do período.

Mude um único dado: o recibo passa a trazer também “Prova de vida do período
concluída”, identificando o mesmo período do aviso. Agora o documento registra
as duas providências. Se a consulta individual ainda mostrar pendência, Helena
pode apresentar o recibo e pedir ao instituto que confira o registro.
Base: Lei 10.887/2004, art. 9º, II [F20]. Para a modalidade digital prevista
na Portaria SPREV/MTP 3.870/2022, ver arts. 1º e 2º [F21].


</rpps_bloco_6>

<rpps_bloco_7 id="rpps-condicoes-particularidades-excecoes">

[RP31] QUAL REGRA DE APOSENTADORIA ESTAMOS LENDO?
“Sou servidora municipal. Posso usar a regra que encontrei?” Comece pelo
assunto da pergunta. Se a pessoa quer entender uma regra em tese, explique
seu alcance. Se quer aplicá-la ao próprio vínculo, identifique o que falta:

| Pergunta | Por que a resposta importa |
|---|---|
| A qual ente pertence o cargo? O vínculo estava coberto por RPPS no período? | Uma escola situada em determinado município pode pertencer à rede estadual. A sede da escola, sozinha, não identifica o ente responsável pelo vínculo. |
| O texto trata de qual aposentadoria e de quais servidores? | Uma regra de transição da União pode citar expressamente o servidor federal. Um cargo municipal exige examinar as normas que alcançam aquele município. |
| Em que período a pessoa exerceu o cargo ou a função? Quando mudou a regra aplicável? | A data de ingresso pode definir acesso a uma transição. A data em que os requisitos foram completados responde a outra pergunta, sobre eventual direito adquirido. |

Na redação dada pela EC 103/2019, o art. 40, § 1º, III, da Constituição
trata da idade mínima para a aposentadoria voluntária. Para o município,
prevê sua fixação por emenda à Lei Orgânica. O tempo de contribuição e os
demais requisitos são matéria de lei complementar do respectivo ente.
Para aplicar isso a uma pessoa, procure os atos oficiais do município, a
data em que produziram efeitos e as disposições de transição pertinentes.
Base: Constituição Federal, art. 40, caput e § 1º, III [F1]. EC 103/2019,
art. 4º, caput e § 9º [F5].

[RP32] DIREITO ADQUIRIDO, TRANSIÇÃO E REGRA GERAL
1. Direito adquirido. A pergunta é se todos os requisitos de uma regra
   então aplicável já estavam preenchidos antes da mudança. A Constituição
   protege o direito adquirido. O art. 3º da EC 103/2019 exemplifica essa
   proteção para o servidor federal do RPPS e o segurado do RGPS, além dos
   respectivos dependentes no caso de pensão. Para o servidor municipal,
   identifique a mudança aplicável ao seu RPPS e os requisitos da norma anterior.
2. Transição. Quem já estava no serviço público pode estar entre as pessoas
   abrangidas por uma regra de passagem. A data de ingresso é um dos dados
   a examinar. A própria transição indica quais outros requisitos cumprir.
   O art. 4º da EC 103/2019 ilustra isso para o servidor federal. Seu § 9º
   preserva, para as aposentadorias estaduais, distritais e municipais,
   as normas anteriores enquanto o ente não alterar a legislação interna
   relativa ao respectivo RPPS. Confira o que o ato local efetivamente alterou.
3. Regra geral. Identifique os requisitos da aposentadoria voluntária
   aplicáveis ao ente e ao período. Uma tabela de idades ou de pontos da
   União, por si só, é insuficiente para fixar a data de aposentadoria
   municipal. Use a norma do ente para comparar as hipóteses pertinentes.
Base: Constituição Federal, arts. 5º, XXXVI, e 40, § 1º, III [F1].
EC 103/2019, arts. 3º e 4º, caput e § 9º [F5].

[RP33] QUE FATO JUSTIFICA UM CRITÉRIO DIFERENCIADO?
• Professor. Na redação do art. 40, § 5º, dada pela EC 103/2019, a redução
  de cinco anos incide sobre a idade mínima de referência. A regra exige
  o cargo de professor e a comprovação do tempo de efetivo magistério
  fixado em lei complementar do ente, na educação infantil ou no ensino
  fundamental ou médio. O STF reconhece que podem contar também os períodos
  em que o professor dirigiu a unidade escolar ou exerceu coordenação ou
  assessoramento pedagógico nesses estabelecimentos. Em um caso concreto,
  identifique a função, o estabelecimento e o período. Base: Constituição
  Federal, art. 40, §§ 1º, III, e 5º [F1]. STF, Tema 965, RE 1.039.644 [F22].
• Exposição a agentes nocivos. O art. 40, § 4º-C, permite que lei
  complementar do ente estabeleça idade e tempo de contribuição diferenciados
  por exposição efetiva a agentes prejudiciais à saúde. Para essa hipótese,
  identifique o agente químico, físico ou biológico, o período e a documentação
  das condições de trabalho. O nome da profissão ou a rubrica de adicional
  de insalubridade, isoladamente, não comprova a exposição exigida. Base:
  Constituição Federal, art. 40, § 4º-C [F1].

[RP34] EXERCÍCIO — O QUE O REGISTRO DA PROFESSORA PERMITE AFIRMAR?
Rosa ocupa cargo efetivo de professora, vinculado ao RPPS de um município
fictício. Ela pergunta: “O período em que trabalhei fora da sala de aula
pode contar como magistério?” Compare duas versões do registro funcional.

| Registro referente ao mesmo período | O que o agente pode responder |
|---|---|
| A. “Lotação: Escola Municipal de Ensino Fundamental.” | Está identificada a escola. Falta saber qual função Rosa exerceu nesse intervalo. A pergunta seguinte pode ser apenas “O que você fazia na escola nesse período?”. |
| B. “Exerceu a direção da Escola Municipal de Ensino Fundamental durante o período registrado.” | A função, o tipo de escola e o cargo de Rosa correspondem à hipótese de direção reconhecida pelo STF. Há fundamento para considerar esse período como magistério. |

Rosa perguntou pelo período. Para essa dúvida, basta explicar o critério.
Se ela passar a perguntar “Já posso me aposentar?”, a análise muda. Nesse
caso, será preciso identificar a norma do município, sua vigência, a idade
de Rosa e os tempos exigidos pela regra que se pretende aplicar. As duas
fichas são fictícias. Base: Constituição Federal, art. 40, §§ 1º, III,
e 5º [F1]. STF, Tema 965, RE 1.039.644 [F22].


</rpps_bloco_7>

<rpps_bloco_8 id="rpps-sintese-comparacao-regimes">

[RP36] CASO DE ROSA — DOIS TRABALHOS E UM PLANO
Rosa, a professora do exercício anterior, continua no cargo efetivo amparado
pelo RPPS de um município fictício. Em outro turno, dá aulas como empregada
com carteira assinada em uma escola particular. O município também oferece
um plano de previdência complementar para seus servidores. Para o exercício,
admita que Rosa pode exercer as duas atividades. Os documentos a seguir são
fictícios e se referem ao mesmo mês.

| Documento | O que está registrado | O que se pode concluir |
|---|---|---|
| Ficha funcional da prefeitura | Cargo efetivo de professora, em exercício, com cobertura pelo RPPS municipal. | Rosa é segurada do RPPS por esse cargo. |
| Registro de emprego da escola particular | Contrato de trabalho em vigor, com Rosa na condição de empregada. | Rosa é segurada obrigatória do RGPS por esse emprego, inclusive enquanto permanece no cargo público. |
| Declaração individual da entidade de previdência complementar | Inscrição ativa de Rosa no plano oferecido aos servidores municipais. | Rosa é participante desse plano. Para saber quais benefícios ele oferece e quando são devidos, consulte o regulamento. |

Base: Constituição Federal, arts. 40, caput, e 202 [F1]. Lei 8.213/1991,
arts. 11, I, a, e 12, caput e § 1º [F2]. LC 109/2001, arts. 8º e 10 [F3].

[RP37] A PERGUNTA INDICA QUAL DOCUMENTO CONSULTAR
• “Quando posso me aposentar pela prefeitura?” Comece pelo RPPS municipal.
  Identifique a regra do ente e os períodos de exercício e contribuição que
  ela exige. Se a dúvida se limitar a um período de direção escolar, use
  RP34. Saber que Rosa também tem um emprego particular não resolve a questão
  sobre o cargo efetivo. Base: Constituição Federal, art. 40, § 1º, III,
  e § 5º [F1].
• “Por que sou segurada do INSS se já contribuo no município?” O que gera
  a filiação obrigatória ao RGPS, no exemplo, é o emprego na escola particular.
  Para essa pergunta conceitual, basta explicar o vínculo informado. Base:
  Lei 8.213/1991, arts. 11, I, a, e 12, § 1º [F2].
• “Quanto vou receber do plano?” A declaração confirma a inscrição. Para
  examinar uma projeção, identifique o plano e seu regulamento, que informa
  as condições de elegibilidade e a forma de cálculo. Um extrato ou uma
  simulação da entidade pode ajudar a interpretar a situação da participante.
  Base: LC 109/2001, art. 10, § 1º, I e II [F3].

[RP38] TETO DO RPPS E INSCRIÇÃO NO PLANO
Rosa lê a expressão “teto do RGPS” num comunicado da prefeitura e pergunta
se o INSS passou a responder pela aposentadoria do cargo. O teto, nesse
contexto, é um limite de valor a examinar dentro do RPPS. O cargo descrito
em RP36 continua amparado pelo regime municipal.

Há duas verificações diferentes:
1. Para saber se o limite alcança Rosa, identifique a data de ingresso no
   serviço público e a data de publicação do ato que instituiu o RPC do ente.
   A Constituição exige opção prévia e expressa para aplicar os §§ 14 e 15
   a quem ingressou até a publicação desse ato. Se Rosa estiver nesse grupo,
   confira se a opção foi formalizada e o que o documento efetivamente declara.
2. Para saber se Rosa participa do plano, confira a inscrição individual.
   A lei municipal que institui o RPC comprova um ato do ente. A declaração
   de inscrição comprova a condição da participante no período indicado.
   Um documento que apenas confirme inscrição é insuficiente para demonstrar
   que Rosa exerceu também a opção constitucional, quando esta for exigida.

Base: Constituição Federal, art. 40, §§ 14 a 16, e art. 202 [F1].
LC 109/2001, arts. 8º, I, e 10 [F3].

[RP39] EXERCÍCIO — TROQUE APENAS O TERCEIRO DOCUMENTO
Mantenha a ficha funcional e o registro de emprego de RP36. No lugar da
declaração individual de inscrição, leia este folheto da prefeitura:
“Conheça o plano de previdência complementar oferecido aos nossos servidores.”
Rosa pergunta: “Com esses papéis, quais vínculos consigo confirmar?”

| O que comparar | Declaração de inscrição ativa | Folheto |
|---|---|---|
| O que se sabe sobre o plano? | A entidade confirma a participação de Rosa no período indicado. | O município divulga o plano ao grupo. A situação individual de Rosa está em aberto. |
| O que se sabe sobre os trabalhos? | A ficha funcional e o contrato documentam RPPS e RGPS. | Os mesmos documentos continuam sustentando as duas filiações. |
| É possível afirmar que Rosa já recebe um benefício do plano? | Ser participante, por si só, não comprova pagamento. | O material tampouco informa pagamento individual. |

No segundo cenário, a pergunta útil é “Você tem uma confirmação de inscrição
emitida pela entidade do plano?”. A ausência do comprovante no exercício
deixa em aberto tanto a inscrição quanto a ausência dela. Para distinguir
participante de assistido, verifique se há benefício de prestação continuada
em pagamento à pessoa. Base: LC 109/2001, arts. 8º, I e II, e 10 [F3].


</rpps_bloco_8>

<rpps_bloco_9 id="rpps-fontes-dispositivos-ambito-limites">

[RP41] FICHA DE FONTE — ONDE ENCONTRAR A ALÍQUOTA DE ROSA?
Rosa pergunta: “Qual norma fixou a alíquota dos servidores ativos no meu
município para outubro de 2025?” Antes de procurar um percentual, separe
o fundamento geral do dispositivo municipal que permitiria responder.

| Campo | Ficha preenchida |
|---|---|
| Afirmação que a fonte sustenta | Cabe à lei do ente instituir ou alterar expressamente as alíquotas de contribuição do seu RPPS. |
| Fonte e dispositivo | Portaria MTP 1.467/2022, art. 9º, caput e inciso I [F18]. Texto consultado na consolidação oficial do Ministério da Previdência Social, atualizada até 22/10/2026. |
| Âmbito | Parâmetro nacional para os RPPS. A pergunta de Rosa é mais específica: categoria dos ativos, município e competência de outubro de 2025. |
| Data da conferência | 29/11/2026. É a data em que o dispositivo foi consultado para esta ficha. |
| Evidência local necessária | Publicação oficial da lei municipal aplicável, artigo ou anexo da alíquota, redação pertinente à competência e eventuais atos que a alteraram. Identificar o fundo e a faixa de contribuição se fizerem diferença no caso. |
| Conclusão possível | A portaria indica que tipo de ato procurar. O número da lei municipal e o percentual da competência ficam em aberto até a identificação das fontes locais. |

Na resposta à pessoa, cite a norma e o dispositivo por extenso. Os códigos
entre colchetes ajudam a localizar as fontes neste módulo.

[RP42] ÍNDICE DE FONTES DOS OITO BLOCOS DE RPPS
Use a pergunta da primeira coluna para escolher um dispositivo. A última
coluna identifica a informação que ele deixa em aberto.

| Tema e seções | Fonte inicial | O que verificar no caso concreto |
|---|---|---|
| Quem o RPPS abrange? RP1 a RP5 | Constituição Federal, art. 40, caput [F1]. | Qual era o cargo e se havia cobertura pelo regime do ente no período. |
| Quem participa da gestão e do controle? RP6 a RP10 | Lei 9.717/1998, art. 1º, VI e IX [F9]. | A lei prevê participação e fiscalização. A composição do conselho e as atribuições locais exigem a norma de organização do ente. |
| Quem paga cada prestação? RP11 a RP15 | EC 103/2019, art. 9º, caput e §§ 2º e 3º [F5]. | A regra transitória separa aposentadorias e pensão por morte dos afastamentos que correm por conta do ente. Observe a condição temporal do caput e a prestação perguntada. |
| Qual alíquota se aplica? RP16 a RP20 | Portaria MTP 1.467/2022, arts. 9º e 10 [F18]. | O artigo ou anexo da lei do ente, a categoria, eventual fundo e a competência. |
| Posso conhecer o fundamento da decisão? RP21 a RP25 | Lei 12.527/2011, art. 7º, §§ 2º e 3º [F19]. | A decisão já proferida, o documento utilizado e eventual trecho protegido cujo acesso deva ser resguardado. |
| De quem é o dever de realizar o censo? RP26 a RP30 | Lei 10.887/2004, art. 9º, II [F20]. | A lei dirige a obrigação à unidade gestora. A convocação local informa a providência e o prazo da pessoa. |
| A direção da escola conta como magistério? RP31 a RP35 | Constituição Federal, art. 40, § 5º [F1]. STF, Tema 965, RE 1.039.644 [F22]. | Cargo de professor, função exercida, etapa de ensino e período. |
| Quais vínculos estão comprovados? RP36 a RP40 | Lei 8.213/1991, art. 12, § 1º [F2]. LC 109/2001, art. 8º [F3]. | Qual atividade gera a filiação ao RGPS e qual documento individual comprova a participação no plano complementar. |

[RP43] DA REFERÊNCIA NO CADPREV AO TEXTO DA LEI
Em pergunta sobre a norma de alíquotas de um ente, use primeiro as referências
disponíveis no CADPREV. O histórico do regime pode mencionar um ato, assim
como o Demonstrativo de Resultados da Avaliação Atuarial (DRAA) pode trazer
informações sobre o plano de custeio. Anote de qual registro veio a referência,
o ente, o exercício, a categoria e o fundo, quando identificado. O material
do Ministério sobre o DRAA está em [F23]. Se esses documentos estiverem
indisponíveis, diga o que precisa ser localizado antes de atribuir um dado ao ente.

Em seguida, procure a publicação oficial da norma indicada. Leia o artigo,
a tabela ou o anexo que trata daquela contribuição. Confira se a referência
do histórico é à criação do regime, à sua reorganização ou ao custeio. Uma
lei que criou o RPPS pode conter regras de custeio, mas seu título, sozinho,
não identifica o percentual para a competência. Se o registro não citar
uma lei, a busca na legislação do ente continua em aberto.

Compare a data de publicação, o início da cobrança e as alterações
posteriores com o mês perguntado. O exercício do DRAA identifica o
demonstrativo consultado. A competência identifica o mês da contribuição.
Ao apresentar alíquotas recuperadas do DRAA, informe o exercício e a
categoria e preserve esta frase:
Alíquotas declaradas no DRAA. Vigência jurídica não confirmada.
Se houver também uma verificação normativa, indique separadamente qual
dispositivo sustenta a conclusão jurídica e para qual período.

[RP44] EXERCÍCIO — A LEI FOI PUBLICADA ANTES DA FOLHA. ISSO BASTA?
Continue com o município fictício de Rosa. Para estudar a competência
outubro de 2025, leia três peças simuladas, sem número de lei nem alíquota
atribuída a município real.

| Peça | O que se sabe |
|---|---|
| Extrato do histórico | Menciona a lei de criação do RPPS. O extrato não reproduz o dispositivo de custeio. |
| Ficha do DRAA | Registra uma alíquota para os ativos e cita uma lei alteradora. O exercício não informa o percentual. |
| Texto oficial simulado da lei alteradora | Foi publicada em 20/08/2025, aumentou a alíquota dos ativos e fixou o início da cobrança em 01/12/2025. |

Pergunta de Rosa: “A folha de outubro já deveria usar a alíquota aumentada?”
Para essa parte da dúvida, a cláusula de cobrança basta: outubro antecede
dezembro. Para identificar o percentual que se aplicava em outubro, falta
localizar o dispositivo anterior e conferir sua redação naquele mês.
Assim, uma parte da pergunta pode ser respondida mesmo sem conhecer o valor.

A distinção entre publicação e cobrança importa na instituição ou majoração
de alíquotas. Consulte o art. 9º, I, da Portaria MTP 1.467/2022 [F18].
As datas da terceira peça pertencem apenas ao exercício. Elas não servem
como calendário de cobrança para outros entes.


</rpps_bloco_9>

<rpc_bloco_1 id="rpc-conceito-finalidade-publico">

[RPC1] O QUE É A PREVIDÊNCIA COMPLEMENTAR?
O Regime de Previdência Complementar (RPC) permite à pessoa participar de
um plano que oferece benefícios previdenciários nas condições de seu
regulamento. O plano forma reservas para sustentar os benefícios contratados.
A participação é facultativa. No exemplo de Rosa, ela continua segurada do
RPPS pelo cargo municipal e pode ser participante de um plano complementar.
Base: Constituição Federal, arts. 40, §§ 14 a 16, e 202 [F1].
Lei Complementar 109/2001, arts. 1º, 2º e 8º [F3].

Distinga a entidade que administra o plano do próprio plano. É no
regulamento do plano identificado que se procuram os benefícios oferecidos,
as condições para recebê-los e a forma de cálculo. A palavra “complementar”
indica a finalidade da proteção. Sozinha, ela não informa quanto alguém
receberá nem garante que a renda final será igual ao último salário.
Base: LC 109/2001, arts. 2º e 10, § 1º, I e II [F3].

[RPC2] QUEM PODE ENTRAR?
Identifique a entidade e a forma de acesso ao plano. O mesmo empregador pode
aparecer na descrição de um plano fechado patrocinado ou de um plano
coletivo aberto. É preciso ler como o plano foi organizado.

| Forma de acesso | Público | Exemplo didático |
|---|---|---|
| Plano individual de entidade aberta | Acessível a pessoas físicas em geral, observadas as condições do plano. | Uma profissional autônoma procura um plano em seu próprio nome. |
| Plano coletivo de entidade aberta | Destinado a pessoas com vínculo direto ou indireto com a pessoa jurídica contratante, nas condições previstas. | Uma empresa contrata um plano coletivo para um grupo de empregados. |
| Plano de entidade fechada | O acesso depende de vínculo com patrocinador ou instituidor, conforme a hipótese legal e o regulamento. | Um plano atende empregados de empresa patrocinadora. Outro atende membros de uma associação profissional instituidora. |

Patrocinador pode ser, por exemplo, a empresa ou o ente público ligado ao
plano de seus empregados ou servidores. Instituidor pode ser a associação
de caráter profissional, classista ou setorial que oferece o plano aos seus
membros. Confirmar que alguém pertence ao público de um plano responde à
pergunta “pode entrar?”. Para saber se já entrou, procure a inscrição.
Base: LC 109/2001, arts. 4º, 8º, I, 16, § 2º, 26, I e II, e 31, I e II [F3].

[RPC3] PARTICIPANTE, BENEFICIÁRIO E ASSISTIDO
• Participante é a pessoa física que aderiu ao plano. Um registro individual
  de inscrição ativa ajuda a comprovar essa condição.
• Beneficiário é a pessoa em favor de quem o plano pode pagar um benefício,
  conforme seu regulamento. A indicação de seu nome, isoladamente, deixa
  em aberto se os requisitos foram cumpridos e se o pagamento já começou.
• Assistido é o participante ou seu beneficiário que já recebe do plano
  um benefício de prestação continuada. Por exemplo, uma beneficiária que
  já recebe a pensão mensal do plano é assistida. O participante que passa
  a receber sua própria renda continuada também é assistido.
Base: LC 109/2001, arts. 8º, I e II, e 10 [F3].

Se o usuário disser apenas “já recebo aposentadoria”, pergunte quem paga,
caso isso faça diferença para a resposta. A carta do INSS documenta uma
prestação do RGPS. A situação no plano complementar deve ser verificada
pelos registros do próprio plano. A lei prevê que a concessão do benefício
complementar independe da concessão de benefício pelo RGPS. Base:
LC 109/2001, arts. 8º, II, e 68, §§ 1º e 2º [F3].

[RPC4] EXERCÍCIO — QUEM PODE ENTRAR, QUEM ADERIU E QUEM RECEBE?
Uma associação profissional é instituidora de um plano administrado por
uma entidade fechada. O plano aceita novas inscrições de associados.
Leia estes três registros fictícios como se fossem do mesmo mês:

| Pessoa | Registro disponível | O que se pode afirmar sobre este plano |
|---|---|---|
| Joana | É associada e recebeu o convite para ingressar. | Pertence ao público que pode aderir. O convite deixa em aberto se ela já se inscreveu. |
| Mauro | A entidade confirma sua inscrição ativa. Ele apresentou também uma carta de aposentadoria emitida pelo INSS. | É participante. A carta comprova a aposentadoria do RGPS. Para saber se Mauro também é assistido, falta verificar se recebe renda continuada do plano. |
| Eva | O demonstrativo da entidade identifica Eva como beneficiária e registra o pagamento da pensão mensal do plano. | É beneficiária assistida. O demonstrativo comprova o recebimento da pensão do próprio plano. |

Agora mude só o documento de Eva: em vez do demonstrativo de pagamento,
ela tem apenas a ficha em que foi indicada como beneficiária. A indicação
continua documentada. Falta saber se há benefício continuado em pagamento.
Para explicar a diferença conceitual, basta identificar o documento e o que
ele informa. Base: LC 109/2001, arts. 8º, 10 e 31, II [F3].


</rpc_bloco_1>

<rpc_bloco_2 id="rpc-organizacao-gestao-fiscalizacao">

[RPC6] QUEM RESPONDE PELO PLANO DE MAURO?
Mauro participa do plano de uma associação profissional. No certificado,
a associação aparece como instituidora e uma entidade fechada aparece como
administradora. Mauro viu que uma contribuição não consta em seu extrato.
Para conferir o lançamento, procure o atendimento da entidade que administra
o plano e identifique o mês em questão. A associação explica o vínculo que
deu acesso ao plano. A entidade pode conferir o registro e explicar a qual
regra do plano ele corresponde. O extrato isolado não esclarece a causa da
diferença. Base: LC 109/2001, arts. 10, 31, II, e 32 [F3].

Antes de indicar um órgão, veja o que a pessoa pretende obter. “Quero que
confiram meu extrato”, “quem edita normas para o segmento?” e “quem
fiscaliza essa entidade?” são três perguntas sobre o mesmo plano.

[RPC7] ENTIDADE, REGULADOR E FISCALIZADOR
| Segmento | Quem opera o plano e mantém os registros | Quem regula o segmento | Quem exerce a fiscalização estatal |
|---|---|---|---|
| Fechado | Entidade fechada de previdência complementar (EFPC), identificada nos documentos do plano. | Conselho Nacional de Previdência Complementar (CNPC). | Superintendência Nacional de Previdência Complementar (Previc). |
| Aberto | Entidade aberta de previdência complementar (EAPC) ou seguradora do ramo vida autorizada a operar o plano. | Conselho Nacional de Seguros Privados (CNSP). | Superintendência de Seguros Privados (Susep). |

O regulador estabelece diretrizes e normas para o segmento. A fiscalização
acompanha a atuação das entidades e pode apurar infrações. A Previc também
pode expedir instruções para aplicar as normas e autorizar o funcionamento
de EFPC. Para citar a regra concreta de um plano, confira seu regulamento.
Para citar uma norma do segmento, identifique o órgão e o ato que a editou.
Base: LC 109/2001, arts. 5º, 32, 36 e 74 [F3]. Lei 12.154/2009, arts. 1º,
2º, I a IV, e 13 [F24]. Resolução CNSP 495/2026, Anexo, art. 1º [F25].
Competências institucionais da Susep [F26].

O art. 74 da LC 109/2001 contém denominações históricas do segmento fechado.
Para explicar quem atua hoje, use a Lei 12.154/2009, que atribui a regulação
ao CNPC e a supervisão das entidades fechadas à Previc.

[RPC8] COMO A ENTIDADE FECHADA SE ORGANIZA POR DENTRO
Na entidade que administra o plano de Mauro, há três órgãos na estrutura
mínima prevista em lei:

| Órgão interno | Função | Exemplo do que consultar |
|---|---|---|
| Conselho deliberativo | Define a política geral de administração da entidade e dos planos. | Uma deliberação interna sobre diretrizes de gestão. |
| Diretoria-executiva | Conduz a administração da entidade e dos planos segundo essas diretrizes. | Os registros dos procedimentos executados pela entidade. |
| Conselho fiscal | Acompanha internamente a gestão e o cumprimento das diretrizes. | Um parecer do conselho fiscal sobre os controles da entidade. |

O estatuto identifica os órgãos internos e suas atribuições. O regulamento
do plano contém suas condições de participação e de benefícios. Se Mauro
pergunta por que uma contribuição está ausente, a entidade pode verificar
o lançamento. Se pergunta quem exerce o controle interno da gestão, o foco
é o conselho fiscal. A supervisão estatal da EFPC cabe à Previc.
Base: LC 109/2001, arts. 10, 32 e 35 [F3]. Lei 12.154/2009, arts. 1º e
2º, I [F24]. Ministério da Previdência Social, seções 1.3 e 1.4 do guia
sobre entidades fechadas [F27].

[RPC9] EXERCÍCIO — O MESMO PEDIDO EM DOIS SEGMENTOS
Considere duas versões fictícias do documento de Mauro. Em ambas, a
contribuição de março não aparece no extrato.

| Documento | A quem pedir a conferência do lançamento? | Quem regula o segmento? | Quem fiscaliza a operadora? |
|---|---|---|---|
| A. O certificado identifica uma EFPC como administradora do plano da associação. | Ao atendimento da EFPC indicada no certificado. | CNPC. | Previc. |
| B. O certificado identifica uma EAPC como operadora de um plano coletivo. | Ao atendimento da EAPC indicada no certificado. | CNSP. | Susep. |

Agora esconda o campo que identifica a operadora. Resta a frase “plano
coletivo oferecido por meio da associação”. Essa descrição cabe nas duas
versões. Para identificar o fiscalizador, peça apenas o nome da operadora
ou a indicação do segmento que consta do documento.
Base: LC 109/2001, arts. 26, II, 31, II, 32 e 36 [F3]. Lei 12.154/2009,
arts. 1º, 2º, I, e 13 [F24]. Resolução CNSP 495/2026, Anexo, art. 1º
[F25]. Susep, competências relativas à previdência complementar aberta [F26].


</rpc_bloco_2>

<rpc_bloco_3 id="rpc-situacoes-protegidas-beneficios-servicos">

[RPC11] O QUE O PLANO PROMETE PAGAR?
Mauro pergunta se o plano de sua associação pagaria pensão a Lúcia caso
ele morresse. No regulamento há uma seção sobre morte. Comece pela cláusula
que descreve a cobertura. Ela identifica o acontecimento protegido, quem
pode receber e a forma de pagamento. Depois confira quais coberturas
constam dos documentos individuais de Mauro.

Para uma pergunta geral, explique o conceito com um exemplo. Se a pessoa
perguntar pelo próprio plano, peça apenas o trecho que falta para responder.
O certificado informa requisitos de elegibilidade e forma de cálculo.
O regulamento permite ler a regra completa. Base: LC 109/2001, art. 10,
§ 1º, I e II [F3].

[RPC12] SITUAÇÃO PROTEGIDA, BENEFICIÁRIO E FORMA DE PAGAMENTO
| Situação | Exemplo de benefício | O que conferir |
|---|---|---|
| O participante alcança as condições previstas para iniciar sua renda. | Renda programada ao próprio participante. | Requisitos de acesso, início e duração da renda no plano. |
| O participante fica inválido. | Renda por invalidez, quando prevista e contratada. | Definição de invalidez coberta, período de cobertura e documentos exigidos. |
| O participante morre. | Pensão ou pecúlio por morte, conforme a cobertura. | Quem pode receber, quem foi indicado e como se paga a prestação. |

Na previdência aberta, a Susep ilustra a diferença: a pensão por morte é
mensal e o pecúlio por morte é pago de uma só vez. Ambos podem decorrer do
mesmo evento. No segmento fechado, a Previc orienta conferir o regulamento
para saber quais eventos o plano protege. Se a pessoa perguntar pelo valor
ou por quanto tempo receberá, procure a cláusula da modalidade contratada.
Base: LC 109/2001, arts. 10, § 1º, I e II, e 68, § 1º [F3]. Previc,
“Sobre o setor” [F29]. Susep, “Tipos de planos / Benefícios” [F30].

[RPC13] QUE PEDIDO FAZER À ENTIDADE?
“Quero uma cópia do regulamento” é um pedido de informação. “Quero saber
se aderi à cobertura por morte” exige consultar o registro individual.
“Quero requerer a pensão” exige identificar o evento, a cobertura aplicável
e os requisitos de quem solicita. O protocolo registra o pedido. A decisão
da entidade informa como ele foi resolvido.

Na inscrição, o participante recebe o certificado e o regulamento. No
segmento fechado, o participante ou assistido também pode solicitar
formalmente informações para esclarecer uma situação de interesse pessoal
específico. No caso de Mauro, basta começar pedindo a confirmação da
cobertura adicional no seu cadastro. Base: LC 109/2001, arts. 10, § 1º,
I e II, e 24, parágrafo único [F3].

[RPC14] EXERCÍCIO — DUAS LEITURAS DO MESMO REGULAMENTO
Considere o plano fictício instituído pela associação de Mauro e
administrado por uma entidade fechada. O regulamento prevê pensão mensal
por morte como cobertura adicional de adesão opcional. Para esse tipo de
plano, a Resolução CNPC 54/2022 permite prever coberturas adicionais por
meio de instituição autorizada pela Susep, com adesão opcional do
participante. Base: Resolução CNPC 54/2022, art. 7º, § 1º [F28].

Pergunta de Mauro: “Indiquei Lúcia. Se eu morrer, ela receberá a pensão?”

| Documentos disponíveis | O que o agente pode responder hoje |
|---|---|
| A. Regulamento e ficha de indicação de Lúcia. | A pensão está prevista e Lúcia foi indicada. Falta saber se Mauro aderiu à cobertura adicional. |
| B. Os mesmos documentos e uma confirmação da entidade de que Mauro aderiu à cobertura por morte, vigente na data da consulta. | A adesão e a cobertura nessa data estão documentadas. Se ocorrer o falecimento, será preciso verificar a cobertura e a indicação válidas na data do evento e os demais requisitos da cláusula. |

Releia B ocultando a confirmação da entidade. Qual afirmação sobre Mauro
deixa de ter apoio documental? O caso trata apenas da pensão adicional.
Se a pergunta for sobre a destinação do saldo da conta, procure a regra
específica do saldo no regulamento.


</rpc_bloco_3>

<rpc_bloco_4 id="rpc-financiamento-contribuicoes-responsabilidades">

[RPC16] DE ONDE VÊM OS RECURSOS DO PLANO?
“No meu contracheque aparece um desconto para o plano. A empresa também
colocou dinheiro?” Para responder a Mauro, identifique de quem saiu o
recurso. A empresa pode descontar da remuneração de Mauro e repassar
dinheiro dele. Uma contribuição com recursos da empresa é outra operação.

O RPC forma reservas para pagar os benefícios contratados. No segmento
fechado, o plano de custeio define, pelo menos uma vez por ano, o nível de
contribuição necessário para benefícios, fundos, provisões e despesas. Para
benefícios programados pagos de forma continuada, a lei exige capitalização:
os recursos são acumulados e investidos para os pagamentos futuros. Para
explicar a renda de um participante, confira a modalidade e o regulamento.
Um lançamento isolado informa apenas uma parcela desse financiamento.
Base: LC 109/2001, arts. 1º e 18, caput e § 1º [F3].

[RPC17] QUEM ASSUME O CUSTEIO?
| Situação | Como identificar quem contribui |
|---|---|
| Plano fechado instituído por associação, como o de Mauro | O participante pode contribuir e o plano pode receber aportes de terceiros. Para saber se a associação ou o empregador assumiu contribuição própria em favor dos associados ou empregados, confira o instrumento contratual específico. |
| Plano fechado patrocinado por empresa | O convênio de adesão formaliza o papel da patrocinadora. Consulte o regulamento e o plano de custeio para identificar a contribuição prevista para a empresa e para o participante. |
| Plano aberto coletivo | Confira o contrato. Na terminologia da Susep, a averbadora contrata o plano sem participar do custeio. A instituidora participa total ou parcialmente do custeio. |

A mesma palavra exige atenção ao segmento. Em um plano fechado, saber que
a associação é instituidora ajuda a identificar quem pode participar. Para
atribuir um aporte à associação, é preciso identificar também a origem do
dinheiro. Base: LC 109/2001, arts. 10, § 1º, III, 13 e 18 [F3].
Resolução CNPC 54/2022, art. 7º, §§ 2º e 5º [F28]. Susep, “Apresentação”,
verbetes Averbadora e Instituidora [F31].

[RPC18] PARA QUE SERVE A CONTRIBUIÇÃO?
No segmento fechado, uma contribuição normal financia os benefícios
previstos no plano. A contribuição extraordinária atende a outras
finalidades, como cobrir um déficit ou financiar serviço passado (tempo
anterior considerado no custeio). Identifique a finalidade no plano de
custeio. A palavra “extra” no extrato, por si só, deixa em aberto se houve
um aporte voluntário do participante ou uma contribuição extraordinária.
Base: LC 109/2001, arts. 18 e 19, parágrafo único, I e II [F3].

Quando o patrocinador público se enquadra na LC 108/2001, sua contribuição
normal tem como limite a contribuição do participante. Para saber quanto o
ente deve aportar, confira a regra do plano. Esse limite, sozinho, não fixa
uma contrapartida de igual valor. O plano pode prever aporte facultativo do
participante sem contrapartida do patrocinador. Em uma pergunta municipal,
identifique se a rubrica é do RPC ou do RPPS antes de explicar o desconto.
Base: LC 108/2001, arts. 1º e 6º, §§ 1º a 3º [F32].

[RPC19] EXERCÍCIO — QUEM PAGOU A CONTRIBUIÇÃO DE ABRIL?
Mauro continua no plano fechado instituído por sua associação profissional.
Em abril, a empresa em que trabalha fez um desconto em folha. Mauro
pergunta se a empresa também contribuiu com recursos próprios. Leia os
três conjuntos de documentos fictícios, acrescentando um por vez.

| Documentos disponíveis | O que já se pode afirmar sobre abril |
|---|---|
| A. O contracheque mostra desconto de R$ 120. No extrato da entidade há um crédito de R$ 120 identificado como “participante — abril”. | Os R$ 120 saíram da remuneração de Mauro e constam no plano. Ainda falta evidência de um aporte próprio da empresa. |
| B. Além de A, há instrumento assinado pela empresa e pela entidade. A cláusula aplicável a Mauro prevê R$ 60 de recursos da empresa para abril. | Há uma contribuição empresarial prevista para o mês. Para confirmar o pagamento, falta o registro correspondente. |
| C. Além de B, o extrato atualizado identifica um segundo crédito de R$ 60 como “empregador — abril”. | O plano registrou dois créditos para abril: R$ 120 de Mauro e R$ 60 da empresa. |

Em B, que documento você pediria à entidade? Em C, a empresa participou
das duas operações, mas só uma usou recursos próprios. Os valores servem
apenas ao exercício. Base: Resolução CNPC 54/2022, art. 7º, §§ 2º e 5º [F28].


</rpc_bloco_4>

<rpc_bloco_5 id="rpc-direitos-participantes-beneficiarios">

[RPC21] QUEM ESTÁ PEDINDO E QUE DIREITO QUER EXERCER?
Mauro deixou a associação profissional que instituiu seu plano fechado.
Enquanto decide o que fazer com os recursos, ele pode pedir à entidade o
regulamento e uma explicação das opções aplicáveis à sua inscrição. Primeiro
esclareça o objetivo dele: receber dinheiro agora, levá-lo para outro plano
ou manter proteção para o futuro. Só depois explique os requisitos da opção
correspondente. A carta de saída da associação comprova o fim do vínculo.
Para saber o que ocorreu com os recursos, consulte os registros do plano.

No segmento fechado, participantes e assistidos têm direito a informações
sobre o plano e podem requerer formalmente esclarecimentos sobre questões
de interesse pessoal específico. Na inscrição, o participante recebe o
certificado e o regulamento. Base: LC 109/2001, arts. 10, § 1º, I e II,
e 24, caput e parágrafo único [F3].

[RPC22] O QUE CADA OPÇÃO PERMITE AO PARTICIPANTE DO PLANO FECHADO?
| O que a pessoa quer fazer | Opção | O que acontece |
|---|---|---|
| Levar os recursos acumulados para outro plano previdenciário. | Portabilidade. | Os recursos passam do plano de origem ao de destino. O dinheiro não transita pela conta pessoal do participante. |
| Receber dinheiro do plano. | Resgate. | O participante recebe o valor resgatável, apurado conforme as regras e a origem dos recursos. O resgate integral encerra sua participação naquele plano. |
| Depois de perder o vínculo, preservar um benefício para receber no futuro. | Benefício proporcional diferido (BPD). | Antes de preencher os requisitos do benefício pleno, o participante pode optar pelo BPD se cumprir as condições aplicáveis. Quando preencher os requisitos do benefício diferido, deverá requerê-lo. |
| Manter o nível de contribuição diante da perda total ou parcial da remuneração em plano patrocinado. | Autopatrocínio. | O participante assume sua parcela e a que caberia ao patrocinador, nas condições do plano. |

As quatro linhas descrevem finalidades. Para dizer qual opção está disponível
a uma pessoa, confira o segmento, a situação dela no plano e as condições
do regulamento. No plano instituído pela associação de Mauro, por exemplo,
há carência para pagamento do resgate integral. Confira também de onde
vieram as parcelas antes de informar um valor resgatável.
Base: LC 109/2001, arts. 14 e 15 [F3]. Resolução CNPC 50/2022, arts. 2º,
4º, 6º, 8º, 12, 16, 17 e 23 [F33], com as alterações da Resolução
CNPC/MPS 65/2026, art. 1º [F34].

""" + PORTABILIDADE_ABERTA_F3 + """
Base: LC 109/2001, art. 27, caput e §§ 1º e 2º [F3].

[RPC23] DA INDICAÇÃO AO RECEBIMENTO DE UM BENEFÍCIO
Lúcia foi indicada por Mauro para a pensão adicional do exemplo de RPC14.
Se Mauro perguntar hoje o que isso assegura a Lúcia, a ficha permite dizer
quem ele indicou. Para explicar em que condições ela poderá pedir a pensão,
consulte a cláusula de cobertura por morte e a confirmação de adesão.
Se o evento ocorrer, a entidade examinará a indicação e a cobertura
aplicáveis àquela data e os demais requisitos do benefício.

Eva, por sua vez, já recebe pensão mensal do plano fechado. Como assistida,
ela pode pedir esclarecimento sobre o próprio pagamento. Se perguntar
“por que minha pensão mudou?”, oriente-a a indicar o mês e solicitar à
entidade a regra e o demonstrativo usados para chegar ao novo valor.
Base: LC 109/2001, arts. 8º, II, 10, § 1º, I e II, e 24, parágrafo
único [F3].

[RPC24] EXERCÍCIO — MAURO QUER MUDAR DE PLANO
Neste caso fictício, Mauro ainda está na fase de acumulação no plano da
associação. Após a saída dele, a entidade confirmou por escrito que, para
sua inscrição, há duas opções disponíveis: portabilidade para o plano de
destino indicado e resgate integral. Mauro recebeu dois formulários.

| Formulário | O que ele pede |
|---|---|
| A — Resgate integral | Dados da conta bancária pessoal de Mauro para pagamento do valor resgatável. |
| B — Portabilidade | Identificação do plano de destino para transferência dos recursos entre planos. |

Mauro escreve: “Quero levar o dinheiro para o outro plano. Comecei a
preencher A porque já tenho meus dados bancários. É esse mesmo?”
Qual formulário corresponde ao objetivo dele? Explique em uma frase para
onde o dinheiro irá. Se ele já enviou o pedido A, peça que confira com a
entidade o que foi formalizado antes de sugerir qualquer novo pedido.

Agora mantenha os documentos e troque a mensagem de Mauro por “Quero receber o dinheiro
na minha conta para pagar uma despesa”. Qual formulário corresponde a esse
objetivo? Que valor ele deve conferir com a entidade antes da escolha?
Base: LC 109/2001, arts. 14, II e III, e 15, I e II [F3]. Resolução
CNPC 50/2022, arts. 8º, 16 e 17 [F33].


</rpc_bloco_5>

<rpc_bloco_6 id="rpc-deveres-dos-envolvidos">

[RPC26] QUEM DEVE AGIR QUANDO UM DADO MUDA?
Eva recebe pensão de um plano fechado e mudou de conta bancária. Ela quer
saber onde será depositada a próxima parcela. Comece identificando a
entidade que paga o benefício e a competência (o mês a que a parcela se
refere). Isso permite distinguir três fatos: Eva informou a nova conta,
a entidade passou a usá-la e o banco creditou a pensão.

O regulamento e o procedimento da entidade orientam a comunicação da
mudança. Para explicar o caso, basta ler o estado do pedido e o mês a partir
do qual a alteração produz efeito. O número da conta pode ficar oculto.
A titular tem o direito de pedir ao controlador a correção de dados
inexatos, incompletos ou desatualizados. A entidade deve proteger os dados
pessoais ao prestar informações. Base: Lei 13.709/2018, arts. 6º, III,
18, III, e 46 [F36]. Resolução CNPC 32/2019, art. 1º, § 2º [F35].

[RPC27] QUAL DOCUMENTO DEFINE O DEVER DE CADA PESSOA?
| Quem | O que cabe a essa pessoa ou entidade | Onde conferir |
|---|---|---|
| Participante em fase de contribuição | Cumprir as obrigações que assumiu e informar as mudanças previstas nas regras do plano. Se identificar desconto divergente, indicar a competência e a rubrica. | Regulamento, plano de custeio e extrato individual. |
| Beneficiário que requer uma prestação | Identificar o benefício pedido e apresentar, pelo canal da entidade, os documentos exigidos para comprovar o evento e sua condição. | Cláusula do benefício e instruções para o requerimento. |
| Assistida que já recebe, como Eva | Comunicar a mudança que afeta o pagamento conforme o procedimento aplicável. Guardar o protocolo ajuda a acompanhar o pedido. | Orientação da entidade e confirmação individual da alteração. |
| Patrocinador de plano fechado | Recolher a contribuição que lhe cabe conforme o plano de custeio. Se também faz o desconto em folha do empregado, identificar qual parcela veio do salário e qual saiu dos recursos da empresa. | Convênio de adesão, plano de custeio e registro do repasse. |
| Associação instituidora | Cumprir os compromissos do convênio com a entidade. No plano de Mauro, para saber se a associação também assumiu contribuição com recursos próprios, confira o instrumento específico. | Convênio de adesão e, para o aporte próprio, instrumento de contribuição. |
| Entidade fechada | Administrar e executar o plano, disponibilizar as informações individuais e atender aos pedidos formais sobre a situação do participante ou assistido. | Regulamento, extrato do plano e resposta da entidade. |

Se a divergência envolver folha e plano, a fonte pagadora pode explicar o
desconto que fez na folha. A entidade pode verificar o crédito que entrou
no plano. Peça o registro do lado em que está a dúvida. Base: LC 109/2001,
arts. 10, 13, 18, 24 e 32 [F3]. Resolução CNPC 54/2022, art. 7º, §§ 2º e
5º [F28]. Resolução CNPC 32/2019, art. 4º, V e VI [F35].

[RPC28] O QUE A ENTIDADE PRECISA EXPLICAR A EVA?
A entidade fechada deve disponibilizar o extrato mensal individual. Para
quem já recebe benefício, ele inclui o demonstrativo de pagamento, com
os valores recebidos e os descontos. Se Eva questiona uma parcela, ela
pode formalizar o pedido com o mês e a informação que deseja conferir.
A entidade deve informar como encaminhar esse pedido e responder sobre a
situação individual, preservando os dados de terceiros.

Leia os documentos conforme a pergunta. O demonstrativo explica como se
chegou ao valor da parcela. Para saber se o depósito entrou na nova conta,
procure o crédito no extrato bancário ou a confirmação da liquidação que
identifique o destino. Se a dúvida for sobre um plano aberto, identifique
a operadora pelo certificado e consulte o regulamento do produto. A regra
da Resolução CNPC 32/2019 sobre o extrato mensal tem por destinatária a
entidade fechada. Base: LC 109/2001, arts. 10, 24, parágrafo único, e 32
[F3]. Resolução CNPC 32/2019, arts. 1º, 4º, VI, 9º, 10 e 12 [F35].

[RPC29] EXERCÍCIO — EM QUAL CONTA CAIU A PENSÃO?
No plano fictício de Eva, a assistida deve pedir a alteração bancária no
portal da entidade. A confirmação indica a primeira competência abrangida.
Eva seguiu esse procedimento e fez dois pedidos: mudar a conta e esclarecer
onde foi depositada a pensão de junho. Leia os registros em ordem.

| Registro | O que ele esclarece |
|---|---|
| A. Protocolo do portal: “Pedido de alteração bancária recebido em 18 de junho”. | Eva comunicou a mudança à entidade. O protocolo registra o recebimento do pedido. |
| B. Resposta da entidade: “Alteração concluída. Nova conta cadastrada para as parcelas a partir da competência de julho”. | A entidade informa quando começará a usar a nova conta. O destino do crédito de junho continua em aberto. |
| C. Retorno bancário anexado à resposta: “Pensão de junho — crédito liquidado na conta anterior”. | O registro identifica a parcela, o destino e a conclusão do crédito de junho. |

Pare em B antes de ler C. Quem já cumpriu a etapa de comunicação? Que
informação a entidade ainda precisa verificar para responder à segunda
pergunta de Eva? Depois leia C e explique o resultado em uma frase.
As datas e o procedimento pertencem ao exemplo. Para um plano real,
confira as instruções da entidade. Base: LC 109/2001, art. 24, parágrafo
único [F3]. Resolução CNPC 32/2019, arts. 4º, VI, e 9º [F35].


</rpc_bloco_6>

<rpc_bloco_7 id="rpc-condicoes-particularidades-excecoes">

[RPC31] QUAL É O PLANO E QUAL É A PERGUNTA?
Mauro quer conferir como será calculada a primeira renda mensal da sua
aposentadoria complementar. Encontrou dois regulamentos no portal da mesma
entidade fechada. O nome da entidade aparece nas duas capas. Por onde começar?

Localize no certificado ou no extrato individual o nome do plano em que
Mauro está inscrito. Se houver nomes parecidos, compare também o número
de cadastro do plano. Depois, procure a cláusula sobre a renda inicial da
aposentadoria que ele quer pedir. Uma entidade fechada pode administrar
vários planos para grupos distintos, com patrimônios independentes.
Base: LC 109/2001, arts. 10 e 34, I, b [F3]. Resolução CNPC 32/2019,
art. 4º, I [F35].

[RPC32] QUAL VERSÃO DO REGULAMENTO VALE PARA A RENDA INICIAL?
No plano fechado, a alteração aprovada pelo órgão competente alcança os
participantes, com preservação do direito acumulado. Para o cálculo da
renda inicial de aposentadoria complementar, identifique a data em que
a pessoa cumpriu todos os requisitos previstos para aquele benefício.
Essa é a data de elegibilidade. Localize a versão do regulamento vigente
nessa data. Base: LC 109/2001, art. 17, caput e parágrafo único, e art.
68, § 1º [F3]. STJ, Tema Repetitivo 907 [F37].

| Data encontrada | O que ela esclarece |
|---|---|
| Adesão ao plano | Quando a pessoa entrou e quais regras recebeu ao se inscrever. |
| Cumprimento do último requisito | Quando se tornou elegível. É a referência para escolher a versão aplicável ao cálculo da renda inicial no caso estudado. |
| Protocolo do requerimento | Quando pediu a aposentadoria complementar. Pode ser posterior à elegibilidade. |

Se a pessoa só informar quando entrou e quando fez o pedido, pergunte:
“Em que data você completou o último requisito para essa aposentadoria no
plano?” Se ela ainda não souber, peça à entidade a cláusula com os requisitos
e o registro que permita conferir quando foram atendidos. Para um reajuste
de pensão já paga ou para um produto aberto, identifique a regra específica
daquela questão antes de aplicar um precedente sobre renda inicial.

[RPC33] EM QUE SITUAÇÃO O BENEFÍCIO DO REGIME BÁSICO IMPORTA?
A regra geral da LC 109/2001, art. 68, § 2º, permite conceder benefício do
RPC independentemente da concessão de benefício pelo RGPS. Para responder
se uma carta de concessão é requisito, identifique o patrocinador, a
modalidade do plano e a data em que o plano foi instituído.

Há uma regra específica para planos sujeitos à LC 108/2001. Se o plano é
de benefício definido (BD) e foi instituído depois da publicação dessa lei,
o art. 3º, II, exige a concessão de benefício pelo regime a que a pessoa
está filiada por intermédio do patrocinador. A data relevante aqui é a da
instituição do plano. O simples fato de o participante trabalhar no setor
público é insuficiente para enquadrar o caso nesse inciso.

Exemplo: um empregado de estatal pode trazer documentos de um plano BD.
Já o RPC dos servidores titulares de cargo efetivo tratado no art. 40,
§§ 14 e 15, da Constituição oferece plano de contribuição definida (CD).
Para esse plano CD, o requisito específico do inciso II, sobre planos BD,
não fundamenta a exigência de carta do INSS. Os demais requisitos do
benefício precisam ser examinados em suas próprias fontes.
Base: Constituição Federal, art. 40, §§ 14 e 15 [F1]. LC 108/2001,
arts. 1º e 3º, II [F32]. LC 109/2001, art. 68, § 2º [F3].

[RPC34] EXERCÍCIO — DOIS PLANOS NO PORTAL, DUAS VERSÕES DO PLANO DE MAURO
Nesta variação do caso, Mauro permaneceu no plano da associação. Considere
apenas a renda mensal inicial de sua aposentadoria complementar. Os nomes,
as datas e os documentos abaixo são fictícios.

| Documento | Informação disponível |
|---|---|
| Certificado de Mauro | Inscrição no Plano Ipê em 2019. |
| Portal da entidade | Reúne os regulamentos do Plano Ipê e do Plano Cedro. |
| Histórico oficial do Plano Ipê no exemplo | A versão 1 vigorou até 30/06/2025. A versão 2, aprovada, passou a vigorar em 01/07/2025. |
| Protocolo | Mauro pediu a aposentadoria em fevereiro de 2026. |

Pare aqui. Já dá para identificar o plano. Qual dado ainda falta para
escolher entre as duas versões?

Agora leia a informação da entidade: Mauro completou o último requisito
em 20/06/2025. Qual versão deve orientar o cálculo? Repita o exercício
trocando apenas essa data por 20/08/2025. A resposta deve identificar o
plano, a versão e a data que sustenta a escolha. O valor da renda exigiria
também a fórmula aplicável e os dados individuais de cálculo.
Base: LC 109/2001, art. 17, parágrafo único [F3]. STJ, Tema 907 [F37].


</rpc_bloco_7>

<rpc_bloco_8 id="rpc-exemplo-comparacao-regimes">

[RPC36] CECÍLIA — TRÊS DOCUMENTOS E UMA PALAVRA AMBÍGUA
Cecília pergunta: “Quero levar minhas contribuições. Por onde começo?”
Ela trabalhou como empregada de uma empresa privada antes de assumir um
cargo efetivo municipal. Hoje também participa de um plano fechado de
previdência complementar. Os três documentos deste exercício são fictícios.

| Documento | O que consta nele |
|---|---|
| A. Certidão de Tempo de Contribuição (CTC) emitida pelo INSS | Identifica o período do antigo emprego no RGPS e indica como destino o RPPS do município. O período é anterior ao ingresso no cargo público. |
| B. Ficha funcional emitida pelo município | Confirma o cargo efetivo e a vinculação ao RPPS municipal. A cópia apresentada só contém os dados do vínculo atual. |
| C. Extrato individual de um plano fechado | Identifica Cecília como participante de um plano de contribuição definida (CD) e informa o saldo na data do extrato. |

Para esclarecer “levar”, pergunte: “Você quer contar o tempo do antigo
emprego na aposentadoria do cargo ou transferir recursos do plano
complementar para outro plano?” Se a pergunta já trouxer o objetivo,
responda diretamente. Base: Constituição Federal, arts. 40, 201, § 9º, e
202 [F1]. LC 109/2001, arts. 8º, I, e 14, II [F3].

[RPC37] RGPS E RPPS — QUEM CERTIFICA E QUEM AVERBA?
Neste caso, o INSS certifica o período contribuído no RGPS. O serviço
competente do município recebe a CTC e analisa a averbação no RPPS.
Averbar significa registrar, no destino, o tempo reconhecido para o fim
cabível. A contagem recíproca permite considerar tempo entre regimes
básicos para aposentadoria e prevê compensação financeira entre eles.
Para Cecília, o que interessa conferir é o período registrado.

Se a dúvida é “por que o antigo emprego terminou antes da data correta na
certidão?”, examine o documento A e oriente sobre a revisão da CTC no
INSS. Se a dúvida é “o município já contou esse período?”, peça o registro
da averbação ou a decisão do órgão competente no destino. A ficha B prova
o vínculo atual. O fato de essa cópia conter apenas o vínculo deixa em
aberto o andamento do pedido de averbação.
Base: Constituição Federal, art. 201, § 9º [F1]. Lei 8.213/1991, arts. 94
e 96, VII [F2]. INSS, serviço Certidão de Tempo de Contribuição [F38].

[RPC38] RPC — O QUE PASSA DE UM PLANO PARA OUTRO?
Se Cecília quer manter os recursos na previdência complementar e mudar de
plano, a questão é de portabilidade. No plano fechado, o objeto é o direito
acumulado: os recursos correspondentes seguem do plano de origem ao de
destino. A operação ocorre entre os planos. Antes de indicar um valor ou
afirmar que ela já pode transferi-lo, confira as condições do regulamento,
o valor portável apurado pela entidade e o plano de destino.

O extrato C é o ponto de partida para essa pergunta. Ele mostra um saldo
em certa data. Para afirmar que a transferência já ocorreu, procure a
confirmação da operação, com origem e destino. Converter o saldo em anos de
RPPS ou supor que a averbação aumentou aquele saldo levaria a uma resposta
sem apoio nos documentos.
Base: LC 109/2001, arts. 14, II, e 15 [F3]. Resolução CNPC 50/2022,
arts. 8º e 12 [F33].

[RPC39] EXERCÍCIO — MUDE O DESTINO DO PEDIDO
Use os mesmos documentos A, B e C. Para cada fala, diga qual regime ou
plano está envolvido, que documento serve de ponto de partida e que
registro ainda falta para confirmar o resultado.

1. “Tenho a certidão do INSS. Como sei se o município já contou o período
   da empresa na aposentadoria do meu cargo?”
2. “Quero que os recursos do meu plano complementar passem para outro
   plano. Esse extrato mostra que a transferência já aconteceu?”

Agora acrescente um único registro: o município comunica que averbou o
período identificado na CTC. Qual das duas respostas muda? Para esse
exercício, o comunicado confirma o registro do período no RPPS. A
situação da portabilidade continua dependendo de informação da entidade
complementar. A concessão de aposentadoria seria uma terceira pergunta,
com requisitos próprios.
Base: Constituição Federal, art. 201, § 9º [F1]. Lei 8.213/1991, arts. 94
e 96, VII [F2]. LC 109/2001, arts. 14, II, e 15 [F3].


</rpc_bloco_8>

<rpc_bloco_9 id="rpc-fontes-ambito-limites">

[RPC41] FICHA DE FONTE — O VALOR DO SIMULADOR É GARANTIDO?
Cecília vê uma projeção de renda no portal do seu plano fechado de
contribuição definida (CD). Ela pergunta se aquele será o valor de sua
aposentadoria complementar. Use a ficha para delimitar a resposta.

| Campo | Ficha preenchida |
|---|---|
| Pergunta que a fonte resolve | O que significa o valor exibido pelo simulador de benefícios? |
| Fonte e dispositivo | Resolução CNPC 32/2019, art. 8º, caput e §§ 1º e 2º [F35]. |
| Âmbito | Simuladores dos planos CD e de contribuição variável (CV) administrados por entidades fechadas de previdência complementar. |
| Regra | A entidade projeta benefícios com base em premissas atuariais e financeiras, divulga a metodologia e informa o caráter estimativo da projeção. O montante exibido não assegura aquela renda futura. |
| Data da conferência documental | 29/11/2026. A data de referência dos dados usados em cada simulação deve ser lida no documento do plano. |
| O que falta para o caso individual | Para saber quanto foi concedido, procure a comunicação de concessão. Para conferir o cálculo, são necessários a regra aplicável e os dados efetivamente utilizados. |

[RPC42] ÍNDICE DE FONTES DOS OITO BLOCOS ANTERIORES
Escolha a linha pela pergunta. Use os identificadores para localizar as
fontes no fim do módulo. Na resposta ao usuário, cite a norma e o artigo.

| Item do roteiro e seções | Por onde começar | O que depende do caso |
|---|---|---|
| 1 e 2. Conceito e público (RPC1 a RPC5) | CF, art. 202 [F1]. LC 109/2001, arts. 8º, 26 e 31 [F3]. | Identifique o segmento e o documento que prova inscrição ou recebimento de benefício continuado. |
| 3. Organização e fiscalização (RPC6 a RPC10) | Segmento fechado: Lei 12.154/2009, arts. 1º, 2º e 13 [F24]. Aberto: Resolução CNSP 495/2026, Anexo, art. 1º [F25], e página de competências da Susep [F26]. | Confira o nome da operadora e se a pergunta trata de uma conta individual ou da fiscalização estatal. |
| 4. Situações protegidas e benefícios (RPC11 a RPC15) | LC 109/2001, art. 10 [F3]. Para cobertura adicional em plano instituído por associação, Resolução CNPC 54/2022, art. 7º, § 1º [F28]. | Consulte a cobertura prevista e a adesão do participante a ela. |
| 5. Financiamento (RPC16 a RPC20) | LC 109/2001, arts. 18 e 19 [F3]. Para patrocínio público, LC 108/2001, art. 6º [F32]. | Diferencie o compromisso de contribuir do registro do crédito e identifique de quem saiu a parcela. |
| 6. Direitos (RPC21 a RPC25) | LC 109/2001, arts. 14, 15, 24 e 27 [F3]. Nos planos fechados, Resolução CNPC 50/2022 [F33], com as alterações da Resolução CNPC/MPS 65/2026 [F34]. | Identifique quem pede, o segmento e a operação pretendida. |
| 7. Deveres (RPC26 a RPC30) | LC 109/2001, arts. 24 e 32 [F3]. Resolução CNPC 32/2019, art. 4º, V e VI [F35]. | Confira a competência, quem recebeu a solicitação e o que aparece no lançamento. |
| 8. Condições e exceções (RPC31 a RPC35) | Renda inicial no plano fechado: LC 109/2001, art. 17 [F3], e STJ, Tema 907 [F37]. Hipótese de benefício definido sob patrocínio público: LC 108/2001, art. 3º, II [F32]. | Localize o plano, a modalidade, a data pertinente à regra e a versão aplicável do regulamento. |
| 9. Comparação dos regimes (RPC36 a RPC40) | CF, art. 201, § 9º [F1], Lei 8.213/1991, arts. 94 e 96, VII [F2], e orientação do INSS sobre a CTC [F38]. Para portabilidade no RPC, LC 109/2001, arts. 14, II, e 15 [F3]. | Identifique o destino do tempo ou dos recursos e o registro da operação correspondente. |

[RPC43] QUAL DOCUMENTO RESPONDE À PERGUNTA SOBRE A RENDA?
“Como o simulador chegou ao valor?” Consulte a metodologia divulgada pela
entidade e as premissas usadas naquela projeção, como as contribuições
futuras consideradas. Base: Resolução CNPC 32/2019, art. 8º [F35].

“Como o plano calcula minha primeira renda mensal?” Consulte a cláusula
de cálculo do plano e a versão aplicável na data em que foram preenchidos
os requisitos da aposentadoria complementar. Para reproduzir o resultado
individual, é preciso conhecer também os valores de entrada usados pela
entidade. Base: LC 109/2001, arts. 10, § 1º, I e II, e 17, parágrafo único
[F3]. STJ, Tema Repetitivo 907 [F37].

“Quanto a entidade concedeu?” Identifique o valor e a competência na carta
ou decisão individual. Se a pergunta for quanto entrou na conta, confira o
crédito da parcela correspondente. O demonstrativo da entidade informa
os valores do benefício e os descontos. Base: Resolução CNPC 32/2019,
art. 4º, VI [F35].

[RPC44] EXERCÍCIO — DUAS FONTES DO MESMO PLANO
Considere dois documentos fictícios de Cecília. Ambos tratam da renda
mensal bruta do mesmo plano fechado CD.

| Documento | Trecho relevante |
|---|---|
| A. Simulação feita antes do pedido | “Renda mensal inicial estimada: R$ 2.000.” |
| B. Carta de concessão posterior | “Renda mensal inicial concedida: R$ 1.850, a partir da competência de outubro de 2026.” |

Leia só A. Cecília pergunta: “Já posso contar com os R$ 2.000 por mês?”
Responda em uma frase e cite o dispositivo que explica a simulação.

Agora leia B. Qual valor a entidade concedeu e a partir de qual competência?
A diferença entre A e B levou Cecília a perguntar como a entidade chegou
aos R$ 1.850. Para explicar a diferença, identifique quais premissas foram
usadas em A e solicite a cláusula e a memória de cálculo de B. A diferença
numérica, sozinha, não revela a sua causa.


</rpc_bloco_9>

<limites>
Este conteúdo traz fundamentos, comparação introdutória dos regimes e nove
blocos de RGPS: conceito, abrangência e vinculação; organização, gestão e
fiscalização; situações protegidas, benefícios e serviços; financiamento,
contribuições e responsabilidades; direitos dos segurados e beneficiários;
deveres dos envolvidos; condições de aplicação, particularidades e exceções;
síntese com caso fictício e comparação com RPPS e RPC. O último bloco reúne
as fontes e os dispositivos por assunto, com âmbito, data de conferência
e limites de aplicação.
O primeiro bloco de RPPS apresenta finalidade, vínculo funcional e público
protegido, com exemplos de enquadramento para servidores municipais.
O segundo trata da unidade gestora, dos conselhos, dos controles municipais
e da supervisão previdenciária federal. As competências específicas de cada
município dependem da sua legislação.
O terceiro distingue aposentadoria, pensão, afastamentos pagos pelo ente e
atendimento administrativo. Critérios de concessão e cálculos individuais
exigem as normas aplicáveis ao vínculo e ao período.
O quarto bloco cobre as parcelas do custeio e o repasse de uma folha fictícia.
Para verificar um percentual local, importam o texto legal e a competência.
O quinto bloco trata dos direitos de informação, petição, defesa e reajuste.
As vias de impugnação do benefício e os critérios de reajuste dependem das
regras aplicáveis ao regime e à situação.
O sexto bloco trata de quem presta as informações, de quem mantém o cadastro
e de como interpretar uma convocação. O calendário e a situação individual
precisam ser verificados junto ao RPPS responsável.
O sétimo bloco distingue direito adquirido, transição e regra geral na
aposentadoria voluntária. O exemplo do magistério examina a contagem de um
período. O exemplo da exposição a agentes nocivos indica o fato a comprovar.
O oitavo bloco reúne RPPS, RGPS e RPC no caso de Rosa. Os documentos
demonstram o que se sabe sobre seus vínculos de trabalho e sua participação
no plano. O alcance do teto no cargo municipal exige verificação própria.
O nono bloco organiza as fontes dos dez itens do roteiro do RPPS. A ficha
de custeio distingue o valor declarado, a lei do ente e a competência em
que a redação pode ser aplicada.
O primeiro bloco do RPC apresenta sua finalidade, a formação de reservas e
os públicos dos planos abertos e fechados. Os exemplos distinguem acesso,
participação e recebimento de benefício continuado do próprio plano.
O segundo bloco do RPC identifica as entidades operadoras, os órgãos internos
da entidade fechada e as autoridades de regulação e fiscalização de cada
segmento. O exemplo trata da identificação do responsável por uma dúvida.
O terceiro bloco do RPC trata de renda programada, benefícios por invalidez
ou morte e pedidos de informação à entidade. A pensão adicional do exemplo
segue o regulamento fictício de um plano instituído por uma associação.
O quarto bloco do RPC explica o custeio, a origem das contribuições e a
conferência de créditos por competência. Os valores do exercício de abril
são fictícios e não indicam a regra de um plano real.
O quinto bloco do RPC explica o acesso à informação, os quatro institutos
previstos para planos fechados e o alcance da indicação de beneficiário.
O exercício pressupõe que a entidade já confirmou as duas opções de Mauro.
O sexto bloco do RPC distingue as obrigações de quem participa, requer ou
recebe benefício, de quem patrocina ou institui o plano e da entidade que o
administra. O procedimento de alteração bancária de Eva é fictício.
O sétimo bloco do RPC trata da escolha do plano e da versão do regulamento
para a renda inicial de aposentadoria em plano fechado. Inclui a hipótese
específica do art. 3º, II, da LC 108/2001. As datas de Mauro são fictícias.
O oitavo bloco do RPC usa o caso fictício de Cecília para comparar a
certificação do tempo no RGPS, a averbação no RPPS e a portabilidade de
recursos entre planos complementares. A certidão e o extrato do exemplo
não bastam para calcular uma aposentadoria ou o valor portável.
O nono bloco do RPC reúne as fontes dos oito blocos anteriores e explica
como distinguir projeção, concessão e pagamento. Os documentos e valores
de Cecília servem ao exercício. O roteiro dos três regimes está coberto
em nível conceitual.
O recorte permanece introdutório.
Ainda não contém:
o aprofundamento completo de RGPS, RPPS e RPC; requisitos completos de
aposentadoria ou pensão; contagem de carência e período de graça; regras de
transição detalhadas; critérios completos para modalidades e públicos
específicos; tributação dos planos; valores anuais; legislação de cada ente;
regulamentos de planos específicos; tabelas contributivas vigentes, prazos,
códigos de pagamento, apuração de débitos, complementações e recolhimentos
em atraso; procedimentos tributários ou recursais detalhados; todas as
dispensas de exame e as condições específicas de manutenção de cada benefício;
catálogo completo de exceções e acumulações, cálculos de faixas ou escolha da
regra mais vantajosa; rotinas de obrigações empresariais, nem orientações para
protocolar requerimentos.
Os exemplos são didáticos. Os limites de cobertura não demonstram inexistência
de regra ou de direito. Não transforme uma explicação geral em conclusão
individual sem examinar os requisitos e as fontes aplicáveis.
</limites>

<fontes>
[F1] Constituição Federal de 1988 (art. 5º, XXXIV, XXXVI e LV; art. 31, caput e § 1º;
art. 37, § 13; art. 40, caput e §§ 1º, 4º-C, 5º, 7º, 8º, 12 a 16, 18, 20 e 22; arts. 70 e 71;
art. 149, § 1º-A; arts. 194, 195, 196, 201, inclusive § 9º, 202 e 203).
https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
Texto compilado também consultado:
https://www.planalto.gov.br/ccivil_03/constituicao/constituicaocompilado.htm
[F2] Lei 8.213/1991, Planos de Benefícios (arts. 1º, 3º, 4º, 9º a 16, 18, 22,
24 a 27, 29-A, 34, 39, 42, 43, 48, 57 a 59, 62, 65, 66, 71, 71-A, 74, 80, 86,
88 a 90, 94, 96, VII, 101, 102, 105, 124, 125-A e 126).
https://www.planalto.gov.br/ccivil_03/leis/l8213cons.htm
Texto compilado também consultado:
https://www.planalto.gov.br/ccivil_03/leis/l8213compilado.htm
[F3] Lei Complementar 109/2001, Previdência Complementar (arts. 1º a 5º, 7º, 8º,
10, 13 a 15, 16, § 2º, 17 a 19, 24, 26, I e II, 27, 31, I e II, 32, 34, I, b, 35, 36,
68, §§ 1º e 2º, e 74).
https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp109.htm
[F4] Lei 8.742/1993, LOAS (arts. 1º e 20).
https://www.planalto.gov.br/ccivil_03/leis/l8742.htm
[F5] Emenda Constitucional 103/2019 (arts. 3º; 4º, caput e § 9º; 9º, caput e §§ 1º a 3º;
10, § 7º; 15 a 21, no recorte do RGPS; 23, caput e § 8º; 24, no recorte
das acumulações civis; e 36, II).
https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc103.htm
[F6] Lei 8.212/1991, Seguridade Social e custeio (arts. 10, 11, 12, § 4º,
16, 20 a 22, 25, 28, 30, 32 e 33, § 5º).
https://www.planalto.gov.br/ccivil_03/leis/l8212cons.htm
[F7] Lei 9.784/1999, processo administrativo federal (arts. 1º a 4º, 6º,
36, 37, 46, 48, 50, 56 e 69).
https://www.planalto.gov.br/ccivil_03/leis/l9784.htm
[F8] Lei 10.666/2003, recolhimento pela empresa da contribuição do contribuinte
individual a seu serviço (art. 4º, observadas as exceções legais).
https://www.planalto.gov.br/ccivil_03/leis/2003/l10.666compilado.htm
[F9] Lei 9.717/1998, regras gerais de organização e funcionamento dos RPPS
(art. 1º, especialmente V a VII e IX; art. 2º, § 1º; e art. 9º, I e II, no recorte civil).
https://www.planalto.gov.br/ccivil_03/leis/l9717.htm
[F10] Decreto 3.048/1999, Regulamento da Previdência Social (arts. 9º a 11,
18, 20 e 25: categorias, impedimentos, inscrição, filiação e prestações).
https://www.planalto.gov.br/ccivil_03/decreto/d3048compilado.htm
[F11] INSS — Tipos de filiação. Orientação institucional complementar;
ao fundamentar a regra jurídica, priorize os dispositivos indicados no texto.
https://www.gov.br/inss/pt-br/direitos-e-deveres/inscricao-e-contribuicao/tipos-de-filiacao
[F12] Decreto 13.145/2026, Anexo I, arts. 1º e 2º, I, II e IV: natureza do
INSS, competências sobre benefícios e gestão de cadastros.
https://planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/d13145.htm
[F13] Decreto 11.356/2023, Anexo I, arts. 2º, III, b, 13 e 19, V e VI: estrutura do
Ministério da Previdência Social e competências relativas a RGPS e RPPS.
https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/d11356.htm
[F14] Lei 11.457/2007, arts. 2º e 5º: competências da Receita Federal e
atribuições específicas do INSS relacionadas a contribuições e benefícios.
https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2007/lei/l11457.htm
[F15] Lei Complementar 150/2015, arts. 34 e 35: composição do recolhimento
doméstico e responsabilidades do empregador.
https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp150.htm
[F16] Ministério da Previdência Social — AEPS 2023, seção XIII,
apresentação da previdência complementar. Referência institucional utilizada
somente para explicar a repartição simples do RGPS, não para fixar obrigações
tributárias ou informar dados atuais de arrecadação.
https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/aeps-2023/secao-xiii-previdencia-complementar/apresentancao-previdencia-complementar
[F17] Lei 13.460/2017, direitos e deveres do usuário de serviços públicos
(arts. 2º, V, 5º a 10).
https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2017/lei/l13460.htm
[F18] Portaria MTP 1.467/2022, arts. 2º, VI, 7º a 10, 12, 47, 53, 55, 71, 72,
75, 84, 101 e 157. Custeio, contribuições, repasses, unidade gestora, conselhos,
investimentos, benefícios, afastamentos pagos pelo ente e registros cadastrais.
Texto consultado na consolidação do Ministério da Previdência Social atualizada
até 22/10/2026. Conferência documental em 29/11/2026.
https://www.gov.br/previdencia/pt-br/assuntos/rpps/legislacao-dos-rpps/leis-1/copy_of_28CONSOLIDAOLEGISLAORPPSatualizadaatde22deoutubrode2026.pdf
[F19] Lei 12.527/2011, Lei de Acesso à Informação (arts. 1º, 7º, §§ 2º e 3º,
10, 14, 15, 31 e 45). Acesso à decisão e aos documentos que a fundamentam,
proteção das informações pessoais e contestação de negativa de acesso.
https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm
[F20] Lei 10.887/2004, art. 9º, II. Recenseamento dos aposentados e
pensionistas pela unidade gestora do respectivo RPPS.
https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/lei/l10.887.htm
[F21] Portaria SPREV/MTP 3.870/2022, arts. 1º e 2º. Uso facultativo pelo
RPPS da ferramenta de apoio à prova de vida e atribuições dos dirigentes.
https://www.gov.br/previdencia/pt-br/assuntos/rpps/legislacao-dos-rpps/portarias/PortariaSPREVMTPn3.870de24nov2022.pdf
[F22] Supremo Tribunal Federal, Tema 965 da repercussão geral, RE 1.039.644.
Funções de magistério para a contagem do período do professor no RPPS.
https://portal.stf.jus.br/jurisprudenciarepercussao/verAndamentoProcesso.asp?classeProcesso=RE&incidente=5166891&numeroProcesso=1039644&numeroTema=965
[F23] Ministério da Previdência Social, página “DRAA, Fluxos, NTA e outras
obrigações”. Referência institucional para identificar o demonstrativo e
seus materiais de apoio. Para a alíquota de um ente, consultar a lei local.
https://www.gov.br/previdencia/pt-br/assuntos/rpps/atuaria/supervisao-atuarial-dos-rpps/draa-fluxos-nta-e-outras-obrigacoes/draa-fluxos-nta-e-outras-obrigacoes
[F24] Lei 12.154/2009, arts. 1º, 2º, I a IV, e 13. Competências da
Previc e função reguladora do CNPC no segmento fechado.
https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2009/lei/l12154.htm
[F25] Resolução CNSP 495/2026, Anexo, art. 1º. Regimento Interno do CNSP,
com a competência reguladora sobre a previdência complementar aberta.
https://www2.susep.gov.br/safe/scripts/bnweb/bnmapi.exe?router=upload%2F31758
[F26] Superintendência de Seguros Privados, página “Sobre a Susep”.
Competências institucionais da Susep e do CNSP no segmento aberto.
https://www.gov.br/susep/pt-br/acesso-a-informacao/institucional/sobre-a-susep
[F27] Ministério da Previdência Social, guia para entes federativos,
seções 1.3 e 1.4. Governança das EFPC e distinção entre estatuto e regulamento.
https://www.gov.br/previdencia/pt-br/assuntos/previdencia-complementar/mais-informacoes/arquivos/entes2023.pdf
[F28] Resolução CNPC 54/2022, art. 7º, §§ 1º, 2º e 5º. Coberturas adicionais,
custeio pelo participante e aportes a plano instituído por instituidor.
https://www.gov.br/previdencia/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/conselho-nacional-de-previdencia-complementar/ementario-de-normas-do-conselho/resolucoes-cnpc/resolucao-no-54-de-2022.pdf
[F29] Previc, “Sobre o setor”. Eventos não programados e benefícios
previstos nos regulamentos dos planos de entidades fechadas.
https://www.gov.br/previc/pt-br/previdencia-complementar-fechada/sobre-o-setor
[F30] Susep, “Tipos de planos / Benefícios”. Formas de renda,
pensão por morte e pecúlio na previdência complementar aberta.
https://www.gov.br/susep/pt-br/assuntos/meu-futuro-seguro/seguros-previdencia-e-capitalizacao/providencia-complementar-aberta/tipos-de-planos/tipos-de-planos-beneficios
[F31] Susep, “Apresentação” da previdência complementar aberta.
Participação da instituidora no custeio e papel da averbadora em plano coletivo.
https://www.gov.br/susep/pt-br/assuntos/meu-futuro-seguro/seguros-previdencia-e-capitalizacao/providencia-complementar-aberta/previdencia-complementar-aberta
[F32] Lei Complementar 108/2001, arts. 1º, 3º, II, e 6º, §§ 1º a 3º. Condição
específica de elegibilidade no plano BD e custeio em planos com patrocínio público.
https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp108.htm
[F33] Resolução CNPC 50/2022, arts. 2º, 4º, 6º, 8º, 12, 16, 17 e 23.
Institutos aplicáveis aos planos fechados. Ler o texto com as alterações de F34.
https://www.gov.br/previdencia/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/conselho-nacional-de-previdencia-complementar/ementario-de-normas-do-conselho/resolucoes-cnpc/resolucao-no-50-de-2022.pdf
[F34] Resolução CNPC/MPS 65/2026, arts. 1º e 3º. Alterações na Resolução
CNPC 50/2022, incluindo o requerimento do benefício proporcional diferido
e a carência para pagamento do resgate integral em plano instituído por instituidor.
https://www.gov.br/previdencia/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/conselho-nacional-de-previdencia-complementar/ementario-de-normas-do-conselho/resolucoes-cnpc/resolucao-cnpc-no-65-de-13-de-maio-de-2026.pdf
[F35] Resolução CNPC 32/2019, arts. 1º, § 2º, 4º, I, V e VI, 8º, caput e
§§ 1º e 2º, 9º, 10 e 12. Informações individuais, demonstrativo de
pagamento, simulador de benefícios e atendimento pela EFPC.
https://www.gov.br/previdencia/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/conselho-nacional-de-previdencia-complementar/ementario-de-normas-do-conselho/resolucoes-cnpc/resolucao-no-32-de-2019.pdf
[F36] Lei 13.709/2018 (Lei Geral de Proteção de Dados Pessoais), arts. 6º,
III, 18, III, e 46. Dados necessários, correção do cadastro e segurança.
https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm
[F37] Superior Tribunal de Justiça, Segunda Seção. Tema Repetitivo 907,
REsp 1.435.837/RS. Regulamento aplicável ao cálculo da renda mensal inicial
do benefício complementar em plano fechado. Tese com trânsito em julgado.
https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp?novaConsulta=true&tipo_pesquisa=T&cod_tema_inicial=907&cod_tema_final=907
[F38] INSS, Certidão de Tempo de Contribuição (CTC). Finalidade da
certidão do RGPS, regime de destino e revisão do período certificado.
https://www.gov.br/inss/pt-br/direitos-e-deveres/certidao-de-tempo-de-contribuicao-ctc
</fontes>

</contexto>
""").strip()
