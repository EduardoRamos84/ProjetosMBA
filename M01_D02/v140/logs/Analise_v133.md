# Agente Previdenciário · v133 em comparação com a v132

**M01.D02 · Arquiteturas Multiagentes com LangGraph · 21 de dezembro de 2026**

Eduardo Ramos executou os dois notebooks no Colab. Esta análise, elaborada com apoio de IA, compara as duas conversas de nove perguntas e seus registros de auditoria. As referências previdenciárias e de autoridades reproduzem o material recuperado pelo agente. A vigência jurídica e a titularidade atual não foram pesquisadas separadamente.

## 1. Decisão para a demonstração

**Manter a arquitetura hierárquica, o consenso seletivo e o auditor. Corrigir a montagem das respostas dos turnos 1 e 9 antes de gravar a demonstração regulatória.** Os dois pedidos mais complexos terminaram com mensagens de retenção. No primeiro, o controle interno encontrou uma contradição antes da auditoria. No último, os especialistas concordaram e o auditor encontrou um erro de significado nas ressalvas.

O lote economizou **44,21 s e 19.248 tokens**. A melhora no total encobre duas mudanças. O turno 1 deixou de fazer parte da pesquisa e o turno 9 eliminou o debate desnecessário. Os sete turnos intermediários ficaram mais demorados em conjunto. A recuperação da autoridade no turno 4 trouxe ganho concreto de conteúdo. A comparação adicional no turno 2 atrapalhou um pedido simples.

## 2. Alcance e método

Os registros de `perguntas_v132_40_1` e `perguntas_v133_40_1` têm as mesmas nove perguntas na mesma ordem. As duas execuções usaram Queue, perfil Técnico, modo Persistente, Supabase, GPT-6 Luna na triagem e nas funções gerais e GPT-6.1 Terra na análise normativa e na auditoria. Os monitores adicionais de entrada e saída estavam desligados. O auditor seletivo permaneceu habilitado.

- **Tempo ativo** vai do início ao fim do atendimento registrado na fila. Inclui as etapas internas de processamento. A duração do rastro principal do LangSmith tem limites diferentes.
- **Tempo desde o envio** inclui a espera na fila. As esperas se sobrepõem em um lote e não podem ser somadas como se fossem trabalho adicional.
- **Tokens** somam entrada e saída das chamadas aos modelos. Auditor e consenso já estão incluídos. Os preços por modelo não constam das medições, portanto não há estimativa monetária.
- **Consultas** contam as leituras registradas. Uma delegação pode conter chamadas a modelos e a fontes. Os tempos dessas partes não devem ser somados ao tempo da delegação.
- **Resultado** é o estado de publicação registrado pelo sistema. A classificação de uma resposta como parcial pode ser apropriada quando falta prova ou quando o agente precisa esclarecer o pedido.
- Percentuais calculados antes do arredondamento, em relação à v132. Há uma execução por versão. Variações de latência e decisões dos modelos podem mudar em novas rodadas.

## 3. Desempenho e utilidade

| Indicador | v132 | v133 | Variação |
| --- | --- | --- | --- |
| Processamento ativo | 264,71 s | 220,50 s | −16,70% |
| Do primeiro envio ao último fim | 264,97 s | 220,78 s | −16,68% |
| Mediana por turno | 9,83 s | 23,54 s | +139,34% |
| Tokens de entrada | 118.375 | 102.631 | −13,30% |
| Tokens de saída | 16.641 | 13.137 | −21,06% |
| Tokens totais | 135.016 | 115.768 | −14,26% |
| Chamadas aos modelos | 53 | 42 | −20,75% |
| Consultas às fontes | 13 | 13 | 0,00% |
| Delegações por AgentTool | 22 | 23 | +4,55% |
| Chamadas do auditor | 2 | 1 | −50,00% |
| Tokens do auditor | 12.807 | 6.858 | −46,45% |
| Expirações do Watchdog | 0 | 0 | — |

| Recorte | Tempo v132 | Tempo v133 | Variação | Tokens v132 | Tokens v133 | Variação |
| --- | --- | --- | --- | --- | --- | --- |
| Turnos 1 a 8 | 184,63 s | 173,54 s | −6,01% | 90.715 | 93.129 | +2,66% |
| Turnos 2 a 8 | 73,68 s | 112,45 s | +52,63% | 48.219 | 63.428 | +31,54% |
| Turno 9 | 80,08 s | 46,96 s | −41,35% | 44.301 | 22.639 | −48,90% |

No turno 9, a economia de 21.662 tokens superou a economia do lote inteiro. Os demais turnos, juntos, consumiram 2.414 tokens a mais. A mediana passou de 9,83 s para 23,54 s. A queixa de espera continua pertinente.

### As nove perguntas

| Turno | Assunto | s v132 | s v133 | Δ tempo | Tokens v132 | Tokens v133 | Δ tokens | Chamadas v132 → v133 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Piracicaba e patronal | 110,95 | 61,09 | −44,94% | 42.496 | 29.701 | −30,11% | 16 → 14 |
| 2 | Taxa do DF | 15,61 | 37,45 | +139,96% | 10.372 | 26.527 | +155,76% | 3 → 8 |
| 3 | Regime de Piracicaba | 7,87 | 11,11 | +41,25% | 7.431 | 7.496 | +0,87% | 3 → 4 |
| 4 | Autoridade do DF | 6,56 | 23,54 | +259,05% | 2.852 | 2.716 | −4,77% | 1 → 1 |
| 5 | Ente ambíguo | 3,54 | 3,35 | −5,21% | 2.948 | 2.826 | −4,14% | 1 → 1 |
| 6 | Segregação de massa | 9,83 | 7,15 | −27,34% | 6.860 | 6.928 | +0,99% | 3 → 3 |
| 7 | Norma da segregação | 21,28 | 23,57 | +10,74% | 9.692 | 9.142 | −5,67% | 3 → 3 |
| 8 | Retomada da taxa | 9,00 | 6,29 | −30,06% | 8.064 | 7.793 | −3,36% | 3 → 3 |
| 9 | DRAA e legislação | 80,08 | 46,96 | −41,35% | 44.301 | 22.639 | −48,90% | 20 → 5 |

| Turno | Publicação v132 → v133 | Auditoria v132 → v133 | Fila v133 | Desde o envio v133 | Leituras v133 | Delegações v133 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | parcial → retida | PASS → veto prévio | 0,06 s | 61,15 s | 3 | 5 |
| 2 | aprovada → parcial | dispensada → dispensada | 61,15 s | 98,60 s | 2 | 1 |
| 3 | aprovada → aprovada | dispensada → dispensada | 98,56 s | 109,67 s | 2 | 5 |
| 4 | parcial → aprovada | dispensada → dispensada | 109,68 s | 133,21 s | 1 | 1 |
| 5 | parcial → parcial | dispensada → dispensada | 133,19 s | 136,55 s | 0 | 0 |
| 6 | aprovada → aprovada | dispensada → dispensada | 136,53 s | 143,68 s | 1 | 2 |
| 7 | parcial → parcial | dispensada → dispensada | 143,66 s | 167,22 s | 1 | 2 |
| 8 | aprovada → aprovada | dispensada → dispensada | 167,21 s | 173,51 s | 1 | 2 |
| 9 | retida → retida | FAIL → FAIL | 173,50 s | 220,47 s | 2 | 5 |

A v132 registrou quatro aprovadas, quatro parciais e uma retida. A v133 registrou quatro aprovadas, três parciais e duas retidas. A nova aprovação do turno 4 compensou a passagem do turno 2 para parcial na contagem de aprovadas. O turno 1 deixou de entregar uma resposta parcial útil.

## 4. Turno 1 · Piracicaba

### Onde o tempo foi gasto

| Etapa | v132 | v133 |
| --- | --- | --- |
| Preparo até a interface | 167,91 s | 138,55 s |
| Parcela do preparo correspondente ao servidor | 149,51 s | 123,30 s |
| Intervalo da interface até o envio | 43,26 s | 4,89 s |
| Fila | 0,04 s | 0,06 s |
| Processamento da pergunta | 110,95 s | 61,09 s |
| Do início da 40J ao primeiro retorno | 322,16 s | 204,59 s |

O primeiro retorno da v133 levou cerca de 3 min 25 s desde o início da 40J. Esse retorno foi o aviso de retenção. A preparação do ambiente isolado levou 74,19 s, o pacote 46,49 s e a inicialização do processo até ficar pronto 2,58 s. As parcelas do servidor já estão no preparo. O intervalo até o primeiro envio depende da interação com a interface.

### O que a execução recuperou

A API CADPREV informou RPPS desde 13/10/1967. Nos dois planos, o total patronal de 22,00% foi composto por 19,70% do ente e 2,30% de taxa de administração. O cadastro indicou a LC 219/2008, art. 5º, como referência para a base de cálculo. Esse vínculo, sozinho, não comprova a alíquota, a vigência ou a existência de divergência.

O agente executou duas consultas à API e uma pesquisa vetorial sem cobertura municipal útil. A v132 avançou até a leitura de PDF e a busca web. A v133 parou antes dessas duas etapas. Também deixou de gastar os 6.374 tokens que a v132 usou para auditar a proposta desse turno. A redução de 44,94% no tempo representa percursos de qualidade diferente.

### Por que houve retenção

A proposta provisória juntou uma negativa à informação que já tinha sido recuperada. O trecho abaixo consta do registro interno e foi bloqueado.

> Regime previdenciário: não foi possível identificar sem consulta a fontes oficiais. · Piracicaba/SP possui Regime Próprio de Previdência Social (RPPS), cadastrado desde 13/10/1967, sem data final cadastrada.

A linha da contribuição repetiu o problema ao negar a consulta e apresentar o percentual logo depois. A função [confirmar_regime](https://github.com/EduardoRamos84/MBA/blob/738d92a0bb4a268873e36421b91ecd126e5a8e25/M01_D02/v133/conciliacao_131.py#L207) reconhece negativas curtas. A frase mais longa permaneceu no título. O controle detectou a contradição e o Supervisor preservou o veto. **Nenhum parecer FAIL foi emitido no turno 1 da v133.**

### Por que a referência do cadastro não levou ao PDF e à web

1. **Decisão de busca.** A triagem produziu os recursos `legislacao` e `dispositivo_legal`. A regra [apoio_web](https://github.com/EduardoRamos84/MBA/blob/738d92a0bb4a268873e36421b91ecd126e5a8e25/M01_D02/v133/conciliacao_131.py#L139) exige exatamente um recurso normativo. A reprodução local com o estado salvo parou nessa condição, antes de usar o componente do Bloco 41.
2. **Formato da leitura.** Há uma segunda dificuldade. O [validador do Bloco 41](https://github.com/EduardoRamos84/MBA/blob/738d92a0bb4a268873e36421b91ecd126e5a8e25/M01_D02/v133/dominio_41.py#L14) espera categoria Ente e cabeçalhos separados. A leitura real veio com categoria Todas e cabeçalho combinado dos planos. Ao submeter esse extrato isoladamente às funções locais, a sequência foi receber → validar → recusar. É um diagnóstico local com os registros da v133, separado da execução do Colab.

**Ajuste recomendado.** Consolidar apenas solicitações normativas compatíveis em ente, exercício, grupo e objeto. Ler os campos estruturados dos planos e manter a busca aberta quando houver dúvida. Montar a resposta a partir dos fatos verificados e indicar separadamente o que falta. Preservar divergências reais e jamais fixar um município ou uma lei no código.

## 5. Turnos 2 a 8 · qualidade e custo

### Turno 2 · taxa de administração do DF

Os dois resultados de 0,50% estão consistentes com os dados recuperados. O pedido restringia a saída ao dado cadastral e à fonte. A v132 usou a seleção automática e consultou a API. Na v133, o agente escolheu `fonte_draa="comparar"` e consultou também o CSV. As leituras levaram 9,43 s e 3,98 s. O turno passou de três para oito chamadas e consumiu mais 16.155 tokens.

A resposta passou a incluir os horários de envio e uma ressalva sobre a identidade das declarações. API e CSV trouxeram 31/03/2026, às 12h52min48,003 e às 9h52min48,003. A diferença exata de três horas é compatível com uma diferença de fuso. Os registros não bastam para estabelecer se representam o mesmo envio. Antes de tratar o caso como divergência, conferir identificador e semântica dos horários.

**Recomendação.** Priorizar uma fonte suficiente para o pedido cadastral simples. Recorrer à outra se houver falta de dados, inconsistência relevante ou solicitação explícita de comparação. Deixar os detalhes operacionais no registro técnico.

### Turno 3 · regime de Piracicaba

A resposta curta “RPPS” atende à pergunta. É um controle útil do turno 1, pois mostra que o dado existe e pode ser recuperado. O turno passou de duas para cinco delegações, com identificação do município e três pareceres adicionais. O custo de coordenação merece revisão para perguntas cadastrais diretas.

### Turno 4 · autoridade do DF

Na v132, a titularidade ficou sem confirmação. Na v133, o agente identificou o cargo de governadora e informou Celina Leão Hizim Ferreira, conforme o Cadastro de Autoridades do Governo de Goiás, edição de 21/12/2026, p. 84. O documento foi recuperado na execução. O resultado atenderia ainda melhor ao pedido se explicasse em uma frase a correção do cargo, com apoio da fonte.

A consulta web demorou 19,52 s dos 23,54 s de processamento. Houve uma única chamada ao modelo em cada versão e o consumo caiu 136 tokens. O tempo adicional entregou informação verificável. A fonte principal respondeu com sucesso, logo a recuperação por fonte alternativa em caso de falha continua sem demonstração nesse turno.

### Turno 5 · esclarecimento do ente

Após duas localidades na mesma conversa, pedir a escolha entre Piracicaba e Distrito Federal evita associar uma norma ao ente errado. A classificação parcial é adequada e o agente não fez busca desnecessária.

### Turno 6 · segregação de massa

A resposta reproduziu o campo do CSV do DRAA de 2026. A redação poderia começar com “Sim, segundo o DRAA consultado” e manter o texto do campo como prova. A descrição conjunta de instituição ou manutenção não permite fixar o ano de início.

### Turno 7 · norma retomada do turno 6

A resposta foi igual à da v132. O agente conservou o contexto, identificou a LC 769/2008, art. 73, consultou as páginas 24 a 26 do PDF e citou o início do dispositivo na p. 24. Manteve a ressalva sobre vigência. A etapa de leitura passou de 4,19 s para 5,87 s. Foram três chamadas em ambas as rodadas e 550 tokens a menos na v133. O acréscimo de 2,29 s no turno não justifica suprimir a confirmação documental.

### Turno 8 · retomada da taxa

O agente retomou DF e exercício de 2026, usou a leitura da API disponível no SQLite e respondeu 0,50% por plano. O tempo caiu para 6,29 s. O detalhamento da atualização do acervo poderia ficar na área técnica para destacar a resposta e a fonte.

## 6. Turno 9 · três especialistas concordaram e o auditor vetou a proposta

### A hipótese e as posições

> Os percentuais de taxa de administração declarados no DRAA de 2026 para os planos Financeiro e Previdenciário do Distrito Federal, sem informação adicional sobre a base de cálculo e o período aplicável, são suficientes para comprovar o cumprimento do limite vigente previsto no art. 48 da LC nº 932/2017.

| Especialista | v132 | v133 | Questão v133 | Justificativa registrada na v133 |
| --- | --- | --- | --- | --- |
| AgenteCadastral | sustenta | contesta | interpretação | A hipótese é contestada: o art. 48 condiciona o limite à base e ao período indicados, que não são comprovados pelos percentuais declarados; a vigência aplicável também não foi verificada. |
| AgenteNormativo | contesta | contesta | compatibilidade | A igualdade numérica dos percentuais não basta para comprovar o limite, pois a regra também depende de base, período e proporcionalidade específicos. |
| AgenteDocumentalTemporal | sustenta | contesta | interpretação | A hipótese é contestada: o percentual declarado não demonstra, sem prova da base e do período normativos, que o limite foi cumprido; além disso, a fonte cadastral informa que a vigência jurídica não foi verificada. |

Na v132, as justificativas já apontavam insuficiência dos percentuais, mas os rótulos divergiam. Na v133, os três contestaram a suficiência. O documento F7 foi elegível e a lista de rótulos incoerentes ficou vazia. O Normativo classificou a questão como compatibilidade, enquanto os outros dois usaram interpretação. Vale padronizar o objeto em exame para facilitar a comparação futura.

| Indicador do turno 9 | v132 | v133 |
| --- | --- | --- |
| Decisão do consenso | Interpretação pendente | Debate dispensado |
| Rodadas de debate | 5 | 0 |
| Chamadas adicionais | 15 | 0 |
| Tokens do debate | 22.207 | 0 |
| Duração do debate | 36,15 s | Sem rodadas |
| Chamadas totais do turno | 20 | 5 |
| Auditor | FAIL | FAIL |
| Tokens do auditor | 6.433 | 6.858 |
| Tempo ativo | 80,08 s | 46,96 s |
| Tokens totais | 44.301 | 22.639 |

O consenso ponderado foi corretamente dispensado por ausência de posições opostas fundamentadas. As cinco chamadas totais da v133 incluem a avaliação do auditor. Não houve cinco novas rodadas de consenso. **P103 continua aberta** para um caso de divergência material genuína.

O tempo desde a chegada do nono pedido foi 220,47 s. A fila respondeu por 173,50 s e o processamento por 46,96 s. Essas parcelas foram arredondadas separadamente.

### O que melhorou na proposta interna

A síntese preservou os 0,50% de cada plano, o trecho com “até 0,5%” e a distinção entre a base declarada para o ente e a base efetivamente usada para cobrar a taxa. A proposta respondeu que a coincidência numérica é insuficiente. Na v132, o auditor havia apontado a omissão dessas informações. Na v133, o usuário recebeu somente o aviso de retenção.

### Por que houve FAIL

**Primeira causa.** O Agente Cadastral trouxe uma pendência que foi reproduzida entre as limitações da proposta.

> Falta prova de que o percentual declarado se refere ao exercício financeiro anterior, como exige o art. 48.

No trecho recuperado na prova E7, o exercício anterior qualifica o valor da base de cálculo. Transferir essa exigência ao percentual altera o sentido. O auditor considerou o item 3 contradito, embora tenha aceitado os itens 1, 2 e 4.

**Segunda causa.** A etapa de supervisão acrescentou outra ressalva.

> Falta confirmar a correspondência do dispositivo citado com a prova disponível.

O texto do art. 48 correspondia ao documento E7. Na reprodução local, a função [lacunas_pedido_95](https://github.com/EduardoRamos84/MBA/blob/738d92a0bb4a268873e36421b91ecd126e5a8e25/M01_D02/v133/supervisao.py#L488) voltou a gerar o alerta com ressalvas sobre a base, o período e a vigência. É necessário separar a correspondência literal do artigo, comprovada no documento, da aplicabilidade e vigência, ainda pendentes.

A [regra de reparo](https://github.com/EduardoRamos84/MBA/blob/738d92a0bb4a268873e36421b91ecd126e5a8e25/M01_D02/v133/resiliencia_37.py#L148) rejeita uma correção automática quando há requisito contradito. O Supervisor reverteu a proposta após uma chamada do auditor, de 17,69 s e 6.858 tokens. O Watchdog não expirou.

### Exemplo de redação para avaliar a próxima execução

O exemplo a seguir é uma síntese editorial limitada ao material lido. Serve para revisão humana. Não foi publicado pelo agente e não deve virar resposta fixa.

> Os percentuais isolados são insuficientes. O DRAA de 2026 registrou 0,50% no plano Financeiro e 0,50% no Previdenciário. O trecho examinado do art. 48 da LC 932/2017, p. 18, prevê “até 0,5%” sobre uma base que inclui remunerações, proventos e pensões relativos ao exercício financeiro anterior. O campo da base do ente no DRAA menciona remunerações de contribuição dos servidores ativos. Esse campo, por si só, não demonstra a base efetivamente usada para a taxa. Faltam confirmar os valores e o período utilizados, a proporcionalidade às receitas dos fundos e a redação vigente na data aplicável.

## 7. Auditoria de fidelidade

Os turnos 2 a 8 tiveram auditoria dispensada nas duas versões. Na v133, o turno 1 já estava bloqueado quando chegou à etapa de auditoria. Abaixo constam os três pareceres efetivamente emitidos nas duas execuções, com as justificativas registradas.

### v132 · turno 1 · PASS · 6.374 tokens · 10,06 s

> A resposta identifica o regime e a contribuição declarada e explicita as lacunas que impedem a comparação jurídica.

| Item | Situação | Justificativa do auditor | Provas no turno |
| --- | --- | --- | --- |
| 1 | atendida | O regime e sua data inicial estão comprovados. | E3 |
| 2 | atendida | Os valores declarados para os dois planos correspondem à consulta de 2026. | E8 |
| 3 | lacuna_declarada | A norma declarada é identificada nas ressalvas, mas o texto do artigo 5º e sua aplicação não foram comprovados. | E9 |
| 4 | lacuna_declarada | Sem o texto e a vigência da alíquota legal aplicável, a divergência não pode ser confirmada nem afastada. | E8 |

### v132 · turno 9 · FAIL · 6.433 tokens · 18,65 s

> A resposta não informa as taxas nem a base declarada para os planos e não responde claramente à pergunta central. Também afirma faltar comprovação das declarações, embora elas constem da prova. Não se trata de falha sanável apenas pela mudança de uma ressalva para o corpo.

**Restrição indicada pelo auditor** · Comparar os dois planos com o art. 48, responder se os percentuais comprovam o limite, conferir a base declarada e citar os trechos examinados.

| Item | Situação | Justificativa do auditor | Provas no turno |
| --- | --- | --- | --- |
| 1 | contradita | A comparação não foi feita, e a ressalva de que falta comprovar a declaração dos planos contraria a prova. | E5, E7 |
| 2 | omitida | A resposta não conclui claramente que os percentuais, isoladamente, não comprovam o cumprimento do limite. | — |
| 3 | omitida | Embora ressalve a vigência e a falta de comprovação da base efetiva e do período, a resposta omite a base declarada no DRAA para ambos os planos. | — |
| 4 | omitida | O trecho legal é citado, mas faltam os trechos do DRAA relativos às taxas e à base declarada. | — |

### v133 · turno 9 · FAIL · 6.858 tokens · 17,69 s

> Uma ressalva atribui ao percentual, em vez da base de cálculo, a referência ao exercício financeiro anterior. Outra diz faltar confirmação da correspondência do dispositivo citado, embora o texto reproduzido corresponda à prova E7.

**Restrição indicada pelo auditor** · Conferir corretamente o período aplicável e manter coerência nas ressalvas.

| Item | Situação | Justificativa do auditor | Provas no turno |
| --- | --- | --- | --- |
| 1 | atendida | A comparação numérica dos dois planos com o teto está respaldada. | E5, E7 |
| 2 | atendida | A resposta conclui corretamente que os percentuais isolados não comprovam o cumprimento dos critérios legais. | E7 |
| 3 | contradita | Embora o corpo transcreva o critério legal e ressalve a vigência, uma limitação afirma que o percentual deve referir-se ao exercício anterior; a lei relaciona esse período ao valor da base. | E7, E6 |
| 4 | atendida | A resposta cita trechos do DRAA e do dispositivo legal, embora uma ressalva questione sem fundamento a correspondência deste último. | E5, E7 |

## 8. Principal, auxiliar e LangSmith

O principal da v133 tem 1.201 células e o auxiliar tem 411. As marcações desta execução mostram 11 células no principal e sete no auxiliar. A 40L registrou o encerramento do servidor com fila e auditoria preservadas. A evidência cobre o roteiro executado. Não houve reexecução integral de todas as células históricas.

### Rubrica 5.6 · prática da Aula 8

A 41A apresentou as duas implementações, LangGraph e LangChain LCEL. A 41B e a 41.2 utilizaram o turno 1 da **v132**. Os dois caminhos percorreram seis etapas e identificaram a mesma referência para orientar a pesquisa, LC 219/2008, art. 5º. Na 41.1, os quatro cenários simulados coincidiram nas duas implementações.

| Cenário da 41.1 | Etapas em cada framework | Resultado |
| --- | --- | --- |
| Completo | 6 | Direcionou a busca |
| Sem CNPJ | 3 | Recusou o direcionamento |
| Exercício incompatível | 3 | Recusou o direcionamento |
| Planos divergentes | 5 | Recusou o direcionamento |

A comparação executada sustenta a demonstração do componente em dois frameworks. O teste adicional com a entrada da v133 detectou um limite de integração que o caso histórico não cobria. As células 40.6D a 40.6G do auxiliar confirmaram consenso, auditoria, prazos e delegações da conversa da v133. São releituras da mesma conversa e não devem ser somadas como uma segunda bateria de nove perguntas.

### Rastreamento local e remoto

O painel web do LangSmith pediu autenticação. A conferência usa as releituras remotas feitas pelo SDK na 40K e exportadas ao Drive. Não houve nova consulta autenticada ao painel. Em cada turno, foram comparados o pedido, a identidade do rastro, a conversa técnica, os conjuntos de identificadores locais e remotos, o número de chamadas, as durações de raiz e os tokens de entrada e saída.

| Projeto | Rastros conferidos | Registros recebidos/esperados | Turnos com texto no lote | Erros técnicos registrados |
| --- | --- | --- | --- | --- |
| M01-D02-v132 | 9/9 | 419/419 | 8/9 | 0 |
| M01-D02-v133 | 9/9 | 393/393 | 7/9 | 0 |

Os filtros do lote da v133 mantiveram os textos dos turnos 2 a 8. Os turnos 1 e 9 têm rastros e métricas, embora o lote não contenha os textos correspondentes. A análise das propostas retidas usa os registros locais. Uma retenção deliberada não é contabilizada como exceção técnica.

**AgentTool e P115.** A v132 teve 22 delegações, com nomes transformados em `outro` na exportação. As 23 delegações da v133 preservaram os nomes, os tempos e a confirmação nos registros exportados. Foram 14 consultas delegadas e nove pareceres. Uma delegação concluída prova o retorno do especialista. A validação do conteúdo continua a cargo dos controles de qualidade.

| Especialista | v132 | v133 | Consultas v133 | Pareceres v133 |
| --- | --- | --- | --- | --- |
| agenttool_cadastro | 11 | 12 | 9 | 3 |
| agenttool_normas | 9 | 8 | 5 | 3 |
| agenttool_temporal | 2 | 3 | 0 | 3 |

## 9. Prioridades antes da gravação

| Ordem | Ajuste proposto | Critério de conferência |
| --- | --- | --- |
| 1 | Reconciliar dados, títulos e negativas da síntese no turno 1 | Entregar os fatos provados nos dois planos. Identificar separadamente a referência cadastral, a legislação lida e o que ainda depende de confirmação. |
| 2 | Conferir a qual informação cada ressalva do turno 9 se refere | Separar percentual, base do ente, base usada para a taxa, período, proporcionalidade e vigência. Submeter a proposta completa ao mesmo auditor. |
| 3 | Integrar a pesquisa normativa ao formato real da consulta | Reproduzir os dois extratos de Piracicaba e os casos adversos. Validar ente, ano e planos, sem fundir referências incompatíveis. |
| 4 | Ajustar o alcance da consulta do turno 2 | Responder ao recorte solicitado com fonte suficiente. Comparar bases quando houver motivo e confirmar a semântica dos horários. |
| 5 | Preservar as melhorias dos turnos 4 e 7 | Manter fonte datada para autoridade, contexto e dispositivo para a legislação. Exercitar a falha da fonte primária em cenário controlado. |
| 6 | Medir o tempo de partida | Separar instalação inicial, reaproveitamento do ambiente e preparação do pacote. Na apresentação, deixar o servidor pronto e informar essa condição. |

A próxima versão pode começar com reprodução local dos registros dos turnos 1, 2 e 9. Depois, repetir o lote no Colab nas mesmas condições e comparar com as v132 e v133. Manter P110 nos dois notebooks, autonomia dos agentes, Queue, auditor seletivo, rastreamento local e LangSmith. Não introduzir respostas prontas ou exceções por ente.

## 10. Respostas efetivamente registradas na v133

A transcrição separa a saída final das propostas internas bloqueadas. As fontes e limitações são as que acompanham o campo final. Os links do LangSmith podem exigir autenticação.

### Turno 1 · Piracicaba e patronal · retida

**Pergunta** · Identifique o regime previdenciário de Piracicaba, consulte a contribuição patronal declarada em 2026, localize a legislação correspondente e verifique se existe divergência.

> Resposta retida por contradição na síntese. Os dados precisam de conferência.

**Limitações registradas**

- A proposta nega e identifica o regime no mesmo recorte.

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/99938c47-9759-4b45-9e8c-3ace5f2f3746/run/99938c47-9759-4b45-9e8c-3ace5f2f3746) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/d4e079bd-e3e6-468d-bbb9-b55e257d6428/run/d4e079bd-e3e6-468d-bbb9-b55e257d6428) · [Releitura do SDK v133](https://drive.google.com/file/d/1QHAEOavf0HSuAijrpOe4ldzi8-fMcdpn/view) · [Rastro local v133](https://drive.google.com/file/d/1VRB-uxmDnthS5G66YOb1y6OafsUywXHw/view)

### Turno 2 · Taxa do DF · parcial

**Pergunta** · No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.

> Distrito Federal/DF · DRAA 2026 · Taxa de administração declarada  
> Plano Financeiro · 0,50%  
> Plano Previdenciário · 0,50%  
> Fonte · API CADPREV e CSV CADPREV  
> API CADPREV · 2026-03-31 12:52:48.003000  
> CSV CADPREV · 2026-03-31 09:52:48.003000

**Limitações registradas**

- Consulta aos dados declarados. Vigência jurídica não verificada.
- Os horários de envio diferem entre as fontes. A coincidência dos percentuais não confirma a identidade dos envios.

**Fontes registradas**

- API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?nr_cnpj_entidade=00394601000126&limit=100&offset=0&dt_exercicio=2026
- CSV CADPREV — 23-Plano de Custeio Lei.csv — referência 06/11/2026 — https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/estatisticas-informacoes-dos-rpps

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/adb66132-2942-468f-8d0c-d9e248d1cec4/run/adb66132-2942-468f-8d0c-d9e248d1cec4) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/1e78c70c-5590-42ea-be31-c2715ff6a59b/run/1e78c70c-5590-42ea-be31-c2715ff6a59b) · [Releitura do SDK v133](https://drive.google.com/file/d/1uKWRYTwT9Oj97h8E8VUMy6AfuVPzz_5k/view) · [Rastro local v133](https://drive.google.com/file/d/1EmlGdpK5S3mzOXfLic1jvTfqgi86QA24/view)

### Turno 3 · Regime de Piracicaba · aprovada

**Pergunta** · Qual é o regime previdenciário de Piracicaba/SP?

> RPPS

**Fontes registradas**

- IBGE — https://servicodados.ibge.gov.br/api/v1/localidades/estados/SP/municipios?view=nivelado
- SICONFI — https://apidatalake.tesouro.gov.br/ords/siconfi/tt/entes?offset=0
- API CADPREV — https://apicadprev.trabalho.gov.br/RPPS_REGIME_PREVIDENCIARIO?nr_cnpj_entidade=46341038000129&limit=100&offset=0

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/75ad51df-945b-46e5-b9bf-c2b81d15abaa/run/75ad51df-945b-46e5-b9bf-c2b81d15abaa) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/37fda34f-3ff8-479c-a120-b3b2ab7e35c1/run/37fda34f-3ff8-479c-a120-b3b2ab7e35c1) · [Releitura do SDK v133](https://drive.google.com/file/d/1Ri4eTc9JbKPqmtFmkVzkwzqI9dASO6j_/view) · [Rastro local v133](https://drive.google.com/file/d/1jw66pGmNG0_k1FQcM0nvKUMxqutJ98Eq/view)

### Turno 4 · Autoridade do DF · aprovada

**Pergunta** · Quem é o prefeito do DF?

> Distrito Federal/DF · Governadora · Celina Leão Hizim Ferreira. Na edição de 21/12/2026 · consulta em 21/12/2026.

**Fontes registradas**

- Cadastro de Autoridades · Governo de Goiás · atualização 21/12/2026 · p. 84 — https://goias.gov.br/governo/wp-content/uploads/sites/11/2021/01/CADASTRO-DE-AUTORIDADES-26-392.pdf#page=84

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/3f787a9e-2be3-4ac4-a184-75815e91dde8/run/3f787a9e-2be3-4ac4-a184-75815e91dde8) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/a1138b1f-de96-4169-bf4b-0e3ecc9104a7/run/a1138b1f-de96-4169-bf4b-0e3ecc9104a7) · [Releitura do SDK v133](https://drive.google.com/file/d/1-cmbbh02A19ZNxAJeMjhR9_kS0qMrFSj/view) · [Rastro local v133](https://drive.google.com/file/d/1BtC1blTbhpxFKcwpjm2aeS-W-JmA3GRk/view)

### Turno 5 · Ente ambíguo · parcial

**Pergunta** · Qual a norma vigente que determina esse regime previdenciário?

> A qual ente a pergunta se refere? Piracicaba/SP ou Distrito Federal/DF?

**Limitações registradas**

- Atendimento informativo por IA. Sem decisão administrativa.

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/e5d224de-dd91-4dc5-9eaa-93b0497947d8/run/e5d224de-dd91-4dc5-9eaa-93b0497947d8) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/9d2bee95-d7ff-4d93-9292-9ac66dfac372/run/9d2bee95-d7ff-4d93-9292-9ac66dfac372) · [Releitura do SDK v133](https://drive.google.com/file/d/1NK1Ylh98ZkBcZkmfdzV1IzIfkYoXU-KW/view) · [Rastro local v133](https://drive.google.com/file/d/1wVf_lRuJe2pwFXw1LirjwTidQPSWg9ST/view)

### Turno 6 · Segregação de massa · aprovada

**Pergunta** · O DF tem segregação de massa?

> Distrito Federal/DF — DRAA 2026, segregação de massa civil. Campo declarado · «Instituida neste Exercicio ou Mantida».  
> Referência do acervo CSV: 06/11/2026. Data da consulta: 21/12/2026.

**Fontes registradas**

- IBGE — https://servicodados.ibge.gov.br/api/v1/localidades/estados/DF
- SICONFI — https://apidatalake.tesouro.gov.br/ords/siconfi/tt/entes?offset=0
- CSV CADPREV — 28-Segregação de Massa.csv — recorte 06/11/2026 — https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/estatisticas-informacoes-dos-rpps

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/8b1b5993-5fb1-4f92-b667-34850ffde17e/run/8b1b5993-5fb1-4f92-b667-34850ffde17e) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/9872a21d-30b5-4c19-b7c9-306332c88ca4/run/9872a21d-30b5-4c19-b7c9-306332c88ca4) · [Releitura do SDK v133](https://drive.google.com/file/d/15TxhubsjNqe-MuYRv7EtD_VhB72IssPF/view) · [Rastro local v133](https://drive.google.com/file/d/18_ZQIdltYb0Ysqw5NtQoiQirc-R0PgN8/view)

### Turno 7 · Norma da segregação · parcial

**Pergunta** · Qual norma trata dessa questão?

> DRAA 2026 · Distrito Federal/DF · segregação de massa civil. Campo declarado · «Instituida neste Exercicio ou Mantida».  
> Referência declarada no CADPREV — Lei Complementar nº 769, de 30/06/2008, Art. 73.  
>
> Dispositivo consultado no PDF  
> Art. 73. O RPPS/DF será financiado mediante o regime financeiro de repartição simples de reservas matemáticas e regime capitalizado, com a gestão de um fundo de natureza financeira e um fundo de natureza previdenciária, para cobertura de benefícios previdenciários.

**Limitações registradas**

- O texto recuperado pode conter alterações. A vigência na data do exercício requer conferência.

**Fontes registradas**

- CSV CADPREV — 28-Segregação de Massa.csv — recorte 06/11/2026 — https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/estatisticas-informacoes-dos-rpps
- PDF [Distrito Federal] LC 769/2008, art. 73, p. 24
- PDF [Distrito Federal] LC 769/2008, art. 73, p. 25
- PDF [Distrito Federal] LC 769/2008, art. 73, p. 26

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/075e824e-0408-4df8-83a9-962d4894648d/run/075e824e-0408-4df8-83a9-962d4894648d) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/4f4cfaca-f235-48f7-a7f1-3c71d3d19610/run/4f4cfaca-f235-48f7-a7f1-3c71d3d19610) · [Releitura do SDK v133](https://drive.google.com/file/d/1Ijkpe58bxR-2WhfZXFh3ihJsoi_xWYjQ/view) · [Rastro local v133](https://drive.google.com/file/d/1eGPxY6ER32_kJBLt3x-bahwnhJTWHg3Q/view)

### Turno 8 · Retomada da taxa · aprovada

**Pergunta** · Qual o valor da alíquota da taxa de administração?

> Distrito Federal/DF · DRAA civil 2026 · API CADPREV.  
> Taxa de Administração · plano Previdenciário · 0,50%  
> Taxa de Administração · plano Financeiro · 0,50%  
> Envio selecionado: 2026-03-31T12:52:48.003000.  
> Fonte consultada: SQLite local — origem API CADPREV.  
> Data de atualização da API CADPREV: não informada pelo recurso.  
> Base CSV CADPREV — data de referência do acervo local: 06/11/2026.  
> Data da consulta: 21/12/2026.  
> Última verificação completa: 2026-12-21T17:21:39.849333+00:00.

**Fontes registradas**

- API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_ENCAMINHAMENTO?nr_cnpj_entidade=00394601000126&limit=100&offset=0&dt_exercicio=2026
- API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?nr_cnpj_entidade=00394601000126&limit=100&offset=0&dt_exercicio=2026

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/66959d4f-47d1-450a-848d-f251ea7287fe/run/66959d4f-47d1-450a-848d-f251ea7287fe) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/e07b530a-859d-4e03-85f6-e0e1c4961079/run/e07b530a-859d-4e03-85f6-e0e1c4961079) · [Releitura do SDK v133](https://drive.google.com/file/d/1_lE-OG1MF2_oUQYV0trrXz9TngIQ7cx6/view) · [Rastro local v133](https://drive.google.com/file/d/1flVxAkbekrjKrQ_KAPMx0Qcwu1f_pOZD/view)

### Turno 9 · DRAA e legislação · retida

**Pergunta** · No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.

> A proposta foi retirada antes da publicação. Não foi possível confirmar sua fidelidade ao pedido.

**Limitações registradas**

- A conclusão permanece sem validação. Consulte a trilha de auditoria deste turno.

[Rastro v132](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/db839952-7949-41e5-a838-4abd44002c75/trace/38295f72-8819-41c9-a7c5-a43760b82057/run/38295f72-8819-41c9-a7c5-a43760b82057) · [Rastro v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/f86dbb04-0b78-4e8d-ab50-35d37c6a60d9/run/f86dbb04-0b78-4e8d-ab50-35d37c6a60d9) · [Releitura do SDK v133](https://drive.google.com/file/d/1QPvfxgEQW7i7yAaaEz55Lw8jXXhv1sMh/view) · [Rastro local v133](https://drive.google.com/file/d/1Ox1Xmas6jU4GhOkSHg6lCfStq53X9LwU/view)

## 11. Evidências da execução

[Pasta v133](https://drive.google.com/drive/folders/109YYEhzBGrJWKsYTKSCvxVrhnvq5Gq_p) · [Principal](https://colab.research.google.com/drive/14feXVyEdO8HuS82gIXNY420192iIGX1H#scrollTo=b40j-codigo) · [Auxiliar](https://colab.research.google.com/drive/1t3BfJvx2-_zAI9-FPkrAlnNn4CC299t9#scrollTo=lab41-1-codigo) · [Eventos da fila](https://drive.google.com/file/d/1eYhypaobL8CqcuDu90bLjxzz2gFayeNn/view)

| Registro | Acesso no Drive |
| --- | --- |
| v133 · principal | [40J · execução](https://drive.google.com/file/d/15hBF9FdZk4blv9Sk5JmBlDdETctbDyIt/view) · [40K · respostas](https://drive.google.com/file/d/1NeMCydDsPD6k_9G96YHqfa6ZK8FuN3DR/view) · [40K.1 · roteamento](https://drive.google.com/file/d/11yCgrm1ECzR032EUb4Cl1iLOEA37Loe2/view) |
| v133 · controles | [Consenso](https://drive.google.com/file/d/1uqGxvQiGq12doqtvWqXM4xV8gDUjIGG8/view) · [Auditor](https://drive.google.com/file/d/1NArYXEzsd72gPOvkeOpSxVklDiiVUTly/view) · [Watchdog](https://drive.google.com/file/d/1NzEzD9cL92FEhTTzzWioYV1AFnVBB84m/view) · [AgentTool](https://drive.google.com/file/d/1HZ_bLUrcFMp6Hjett3zWCSXcIuXCl7wh/view) · [Encerramento](https://drive.google.com/file/d/1PVbZQjUI_A7cOIvJOg6TG4CnFpfqJ5UP/view) |
| v133 · auxiliar | [40.6D](https://drive.google.com/file/d/1RnN9K_UwAhl5XpRuRy-JZFWguMUXdXE0/view) · [40.6E](https://drive.google.com/file/d/1BnkJdURThPJzwZDip4zwhkS6MPbtXSkr/view) · [40.6F](https://drive.google.com/file/d/1-I1SfHw489oGAU9vGOzh7jEF_WDU6JaZ/view) · [40.6G](https://drive.google.com/file/d/16-c6l0Bi025SbGp995hHWBF9uH60FW3X/view) |
| v133 · comparação dos frameworks | [41A](https://drive.google.com/file/d/1u6yE1TWQIpyK3uErWJvQZCiTr2TSzf8b/view) · [41B](https://drive.google.com/file/d/1gIPhiSat42S45haIKhEhvFLyoRAX1CYY/view) · [41.1](https://drive.google.com/file/d/1z02fc4w-ug8bWF4-n9tutfS2b2EvUd5_/view) · [41.2](https://drive.google.com/file/d/1X4fj28J9coYLpZIkWCMUhM_CIL3GnQrg/view) |
| v132 · referência | [40J](https://drive.google.com/file/d/1UyIiTcu-vHjGak0l3kMAnJHAs_EWkRaw/view) · [40K](https://drive.google.com/file/d/154D9VN0n-t3baSs8fUcCxusrZqTYMHe8/view) · [Consenso](https://drive.google.com/file/d/1BdBZk7ig6w-HYCGaW4FHvkUe83ejKXAg/view) · [Auditor](https://drive.google.com/file/d/1ublXIDvEa0CDgClNQNsyT7ZJFqzkcA6O/view) · [AgentTool](https://drive.google.com/file/d/1DqvLijNdfGWrFHie4l38Ll2LBfp_uwkt/view) |

A avaliação usou cópias dos registros, leitura do código e reprodução local de funções específicas, sem novas chamadas aos modelos, consultas pagas ou alterações nos notebooks, no GitHub ou no Drive. As sugestões acima permanecem propostas.
