# Agente Previdenciário · v134 em comparação com a v133

**M01.D02 · Arquiteturas Multiagentes com LangGraph · 21/12/2026 · Horário de Brasília**

Eduardo Ramos executou os dois notebooks no Colab. Esta análise confronta as duas conversas de nove turnos com os registros do Drive e a releitura do LangSmith salva pela 40K. Os números e trechos previdenciários a seguir descrevem o que o agente recuperou. A análise avalia a fidelidade dessas respostas às evidências da execução. A vigência das normas e a atualidade dos cadastros permanecem sujeitas a verificação independente.

## 1. Decisão para a próxima versão

**Preservar o auditor, o Queue e a delegação por AgentTool. Corrigir a montagem da resposta antes de reduzir a pesquisa.** A v134 recuperou o artigo que faltava no primeiro turno, mas deixou uma negativa de consulta no texto. No nono turno, distribuiu a comparação pedida por duas ressalvas e a correção foi vetada. Nos dois casos o usuário recebeu apenas um aviso de retenção.

Houve ganho concreto no turno 2. A mesma taxa foi entregue com uma fonte, três chamadas aos modelos e 16.910 tokens a menos. Os turnos 1 e 9, juntos, responderam por 68,57% do tempo e 61,98% dos tokens da v134.

[Principal v134](https://colab.research.google.com/drive/1P-imKd7K09PjyYFO1TwmgFcPjBkSKZGP) · [Auxiliar v134](https://colab.research.google.com/drive/1wBFdtSpyzoNy5q6z3AS73adE963xNQFX) · [Conversa 40J](https://drive.google.com/file/d/1P4DoVNcB7qqj5l9F9EOjmR6xg3IVkAJp/view) · [Métricas 40K](https://drive.google.com/file/d/1kL4KRECC3beh6xOInBa69wtols7AStb8/view) · [Consenso](https://drive.google.com/file/d/1ODyDcO68CMgHRXFWM66oMDP6eILYshjX/view) · [Fidelidade](https://drive.google.com/file/d/1ixkTMWaqSjerceg_GlXj74h4iBUpHw8E/view) · [Watchdog](https://drive.google.com/file/d/1WK9KoCscJKQzZ4NrOm6VmuATSibhKqq9/view) · [AgentTool](https://drive.google.com/file/d/1gxnwhyxOPkOZah1Nf9DSH4lio6AVXvzo/view)

| Indicador do lote | v133 | v134 | Variação |
| --- | --- | --- | --- |
| Processamento dos nove turnos | 220,50 s | 288,38 s | +30,79% |
| Mediana por turno | 23,54 s | 13,29 s | −43,52% |
| Tokens de entrada | 102.631 | 108.234 | +5,46% |
| Tokens de saída | 13.137 | 15.895 | +20,99% |
| Tokens totais | 115.768 | 124.129 | +7,22% |
| Chamadas aos modelos | 42 | 41 | −2,38% |
| Consultas às fontes | 13 | 15 | +15,38% |
| Delegações AgentTool | 23 | 25 | +8,70% |
| Tokens exclusivos do auditor | 6.858 | 14.055 | +104,94% |
| Aprovadas / parciais / retidas | 4 / 3 / 2 | 5 / 2 / 2 | T2 passou a aprovada |
| Expirações do Watchdog | 0 | 0 | — |
| Rodadas de debate ponderado | 0 | 0 | — |

O auditor faz parte dos totais. Os estados de entrega são do Supervisor. A dispensa de auditoria não equivale a PASS. O aviso de retenção contabiliza o trabalho realizado, embora não entregue o conteúdo solicitado. As tarifas por modelo não estavam configuradas. Não foi estimado custo em reais ou dólares.

| Recorte | Tempo v133 | Tempo v134 | Δ tempo | Tokens v133 | Tokens v134 | Δ tokens |
| --- | --- | --- | --- | --- | --- | --- |
| 1 e 9 | 108,05 s | 197,74 s | +83,01% | 52.340 | 76.933 | +46,99% |
| 2 a 8 | 112,45 s | 90,65 s | −19,39% | 63.428 | 47.196 | −25,59% |
| 3 a 8 | 75,00 s | 77,35 s | +3,13% | 36.901 | 37.579 | +1,84% |

Só os turnos 2 e 4 ficaram mais rápidos. A mediana caiu porque o turno central na ordenação mudou. Retirando também o turno 2, o grupo 3 a 8 consumiu um pouco mais de tempo e tokens. Uma execução de cada versão permite localizar diferenças, mas não isola o efeito do código da variação dos modelos, da rede ou do Colab.

## 2. As nove perguntas na mesma ordem

| Turno | Assunto | s v133 | s v134 | Δ tempo | Tokens v133 | Tokens v134 | Δ tokens | Entrega v134 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Piracicaba e patronal | 61,09 | 128,51 | +110,38% | 29.701 | 51.550 | +73,56% | retida |
| 2 | Taxa do DF | 37,45 | 13,29 | −64,50% | 26.527 | 9.617 | −63,75% | aprovada |
| 3 | Regime de Piracicaba | 11,11 | 12,32 | +10,91% | 7.496 | 7.529 | +0,44% | aprovada |
| 4 | Autoridade do DF | 23,54 | 14,88 | −36,77% | 2.716 | 2.664 | −1,91% | aprovada |
| 5 | Ente ambíguo | 3,35 | 3,71 | +10,59% | 2.826 | 2.777 | −1,73% | parcial |
| 6 | Segregação de massa | 7,15 | 12,40 | +73,53% | 6.928 | 6.931 | +0,04% | aprovada |
| 7 | Norma da segregação | 23,57 | 25,76 | +9,33% | 9.142 | 9.527 | +4,21% | parcial |
| 8 | Retomada da taxa | 6,29 | 8,28 | +31,56% | 7.793 | 8.151 | +4,59% | aprovada |
| 9 | DRAA e legislação | 46,96 | 69,22 | +47,40% | 22.639 | 25.383 | +12,12% | retida |

### O que a pessoa esperou

O processamento é o intervalo entre início e fim no Queue, pela mesma convenção das análises anteriores. A espera começa quando a pergunta é recebida. O tempo até a devolução inclui ambos. A duração raiz cobre apenas o rastro instrumentado. Não se somam as esperas dos nove pedidos porque elas se sobrepõem.

| Turno | Fila v133 | Fila v134 | Recebimento até fim v133 | Recebimento até fim v134 | Raiz v134 | Modelos 133 → 134 | Fontes 133 → 134 | AgentTools 133 → 134 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0,06 s | 0,06 s | 61,15 s | 128,57 s | 126,15 s | 14 → 17 | 3 → 6 | 5 → 7 |
| 2 | 61,15 s | 128,56 s | 98,60 s | 141,85 s | 11,98 s | 8 → 3 | 2 → 1 | 1 → 1 |
| 3 | 98,56 s | 141,84 s | 109,67 s | 154,16 s | 11,02 s | 4 → 4 | 2 → 2 | 5 → 5 |
| 4 | 109,68 s | 154,13 s | 133,21 s | 169,01 s | 13,55 s | 1 → 1 | 1 → 1 | 1 → 1 |
| 5 | 133,19 s | 168,98 s | 136,55 s | 172,69 s | 2,45 s | 1 → 1 | 0 → 0 | 0 → 0 |
| 6 | 136,53 s | 172,67 s | 143,68 s | 185,07 s | 9,69 s | 3 → 3 | 1 → 1 | 2 → 2 |
| 7 | 143,66 s | 185,04 s | 167,22 s | 210,80 s | 24,40 s | 3 → 3 | 1 → 1 | 2 → 2 |
| 8 | 167,21 s | 210,78 s | 173,51 s | 219,06 s | 6,99 s | 3 → 3 | 1 → 1 | 2 → 2 |
| 9 | 173,50 s | 219,02 s | 220,47 s | 288,24 s | 67,78 s | 5 → 6 | 2 → 2 | 5 → 5 |

Na v134, o segundo pedido ficou 128,56 s na fila antes de seus 13,29 s de processamento. O nono aguardou 219,02 s e processou por 69,22 s. O intervalo do primeiro envio ao fim do lote foi de 220,78 s na v133 e 288,65 s na v134. A primeira resposta concentrou a demora percebida pelas demais perguntas enfileiradas.

### Da abertura da 40J à primeira devolução

| Etapa | v133 | v134 |
| --- | --- | --- |
| Ambiente isolado | 74,19 s | 75,86 s |
| Preparação do pacote | 46,49 s | 34,16 s |
| Processo e prontidão | 2,58 s | 2,59 s |
| Servidor completo, incluído no preparo | 123,30 s | 112,65 s |
| Preparo até chamar a interface | 138,55 s | 126,43 s |
| Intervalo estimado até o envio | 4,89 s | 8,17 s |
| Fila do turno 1 | 0,06 s | 0,06 s |
| Processamento do turno 1 | 61,09 s | 128,51 s |
| Da abertura ao fim do primeiro turno | 204,59 s | 263,17 s |

O preparo até a interface caiu 12,12 s, com redução de 12,33 s na etapa do pacote. O primeiro retorno passou de 3 min 25 s para 4 min 23 s. A fila do próprio turno 1 permaneceu próxima de seis centésimos de segundo. Uma abertura antecipada do servidor desloca a espera de preparação. Ela não corrige o tempo da resposta.

## 3. Piracicaba · onde a resposta perdeu os dados

O pedido combina quatro tarefas. Na v133, o controle anterior ao auditor reteve uma síntese contraditória. Na v134, a pesquisa chegou ao artigo e o parecer externo ocorreu. A entrega continuou retida.

| Item do pedido | Evidência da v134 | O que aconteceu na proposta |
| --- | --- | --- |
| Regime | E3 · RPPS desde 13/10/1967, sem encerramento no cadastro. | Atendido. |
| Patronal de 2026 | E8 · 22,00% em cada plano, com 19,70% do ente e 2,30% de taxa de administração. | O texto afirmou que não conseguiu consultar a declaração. |
| Legislação | E9 · referência do cadastro. E12 · LC 219/2008, art. 5º, p. 2, com critério do dobro da contribuição dos servidores. | O texto negou a localização da legislação. |
| Divergência | Faltam, nesse recorte, os valores comparáveis dos segurados, a equivalência dos componentes e a vigência aplicável. | Os três especialistas se abstiveram de confirmar ou afastar divergência. A ressalva é pertinente. |

**Por que o resultado diferiu do ensaio local.** Na v133, a resposta da API reunia os dois planos e a categoria “Todas”. Ela informava 11,00% para ativos e 11,00% para aposentados e pensionistas. Na v134 o próprio pedido enviado à ferramenta especificou “Ente”. O envio cadastral selecionado tem o mesmo horário nas duas versões. A v134 trouxe os planos em seções distintas e omitiu os campos de segurados por causa do recorte solicitado. A versão anterior serve como pista para uma nova consulta. Os valores dela não devem ser importados como se tivessem sido coletados na v134.

**Há duas questões separadas.** A primeira é a falta do complemento necessário ao confronto. Mesmo que outra consulta confirme 11%, a igualdade aritmética entre o dobro desse número e o total de 22% não comprova que o artigo trate o componente administrativo da mesma maneira nem que a redação seja a vigente. A segunda é a perda de fatos já demonstrados. Os três especialistas registraram os 22% e os pareceres normativo e temporal reconheceram o artigo. Ainda assim, o corpo da primeira proposta enviada ao auditor é idêntico ao texto-base com pendências antigas.

**O caminho da perda.** A busca vetorial não produziu prova municipal. A leitura dirigida recuperou o artigo em 2,84 s. A pesquisa web posterior durou 9,37 s e registrou ConnectError em uma página estadual. A falha de uma leitura foi incorporada ao rascunho mesmo com o PDF disponível. O site estadual também exigia conferência de competência para o pedido municipal. Os rastros das chamadas concluíram normalmente, o que é compatível com uma ferramenta retornar uma mensagem de erro controlada.

**Precisão das referências.** A memória do especialista cadastral rotulou o regime com F1, ligado ao IBGE, e os totais com F6, ligado ao recurso de regime. A mesma mensagem agregada aparece sob várias origens. As referências específicas são F3 para o regime, F8 para o plano de custeio e F9 para a base do ente. O auditor utilizou as provas equivalentes E3, E8 e E9, além de E12 para o PDF. Esse detalhe justifica vincular cada campo ao recurso que o forneceu.

Na implementação examinada, a [síntese com as ressalvas](https://github.com/EduardoRamos84/MBA/blob/f82b08a637eecc6aefa96b398763eb55dd343954/M01_D02/v134/componentes/cooperacao.py#L1077) parte do texto-base. A [recomposição da patronal](https://github.com/EduardoRamos84/MBA/blob/f82b08a637eecc6aefa96b398763eb55dd343954/M01_D02/v134/evidencias_134.py#L48) exige o recurso de custeio nas fontes da proposta e reconhece formatos específicos de linha. A proposta real não listava esse recurso e trazia “Pendente de confirmação” sem os valores na mesma linha. Esses dois obstáculos explicam por que o ajuste demonstrado com o [registro da v133](https://github.com/EduardoRamos84/MBA/blob/f82b08a637eecc6aefa96b398763eb55dd343954/M01_D02/v134/logs/Validacao_v134.md) não cobriu a nova saída. A [regra de correção por omissão](https://github.com/EduardoRamos84/MBA/blob/f82b08a637eecc6aefa96b398763eb55dd343954/M01_D02/v134/resiliencia_37.py#L148) exclui itens contraditos. Por isso o T1 não teve uma tentativa de remendo após o FAIL.

### Tempo nas etapas que mais pesaram

| Etapa medida no rastro | v133 | v134 |
| --- | --- | --- |
| T1 · modelo do parecer normativo | 12,18 s | 35,29 s |
| T1 · modelo do auditor | Não chamado | 20,35 s |
| T1 · delegações e consultas às fontes | 5 e 3 | 7 e 6 |
| T4 · consulta web | 19,52 s | 9,04 s |
| T7 · leitura do documento | 5,87 s | 4,60 s |
| T7 · chamada ao modelo normativo | 7,52 s | 13,29 s |
| T9 · modelo do parecer normativo | 16,25 s | 24,94 s |
| T9 · modelo do auditor | 17,62 s | 31,70 s |
| T9 · modelo do redator na correção | Não chamado | 2,73 s |

As durações são dos registros individuais de modelo ou ferramenta. Especialistas podem executar em paralelo e a delegação inclui o trabalho interno. Somar todos os tempos duplicaria parte do processamento. No T1 a pesquisa dirigida trouxe valor real. A síntese desperdiçou parte desse trabalho e tornou a entrega inutilizável.

## 4. Turno 9 · consenso, comparação e tentativa de correção

**O debate ponderado foi dispensado nas duas versões.** Os três agentes contestaram a suficiência dos percentuais isolados. Não houve divergência material, conflito factual ou rótulo incoerente na v134. Foram zero rodadas, zero chamadas e zero tokens adicionais de debate. A elaboração dos três pareceres prévios teve custo e está incluída no total do turno. Este exemplo documenta a decisão de não debater. Uma demonstração de ponderação com posições opostas ainda depende de um caso adequado.

**Hipótese comum da v133**

> Os percentuais de taxa de administração declarados no DRAA de 2026 para os planos Financeiro e Previdenciário do Distrito Federal, sem informação adicional sobre a base de cálculo e o período aplicável, são suficientes para comprovar o cumprimento do limite vigente previsto no art. 48 da LC nº 932/2017.

**Hipótese comum da v134**

> Para o Distrito Federal, os percentuais de taxa de administração declarados no DRAA 2026 para os planos Financeiro e Previdenciário, considerados junto à base de cálculo, ao período e à vigência do art. 48 da LC nº 932/2017, são suficientes para comprovar o cumprimento do limite legal.

A formulação da v133 isolava os percentuais. A da v134 acrescentou base, período e vigência à hipótese, alterando o alcance de “só os percentuais”. O segundo requisito da instrução original continuou correto. Essa diferença merece correção mesmo com os três pareceres convergentes. O auditor apontou outra falha.

| Especialista | Posição na v133 | Posição na v134 | Justificativa registrada na v134 |
| --- | --- | --- | --- |
| AgenteDocumentalTemporal | contesta | contesta | Os percentuais declarados coincidem numericamente com o teto, mas não comprovam o cumprimento porque a declaração não demonstra a base normativa, o período de apuração nem a vigência aplicável. |
| AgenteCadastral | contesta | contesta | A hipótese é contestada porque o cadastro declara percentuais e base de contribuições dos servidores ativos, enquanto o art. 48 qualifica o teto pela soma de remunerações, proventos e pensões do exercício financeiro anterior e exige cobrança proporcional às receitas dos fundos; esses elementos e a vigência aplicável não estão comprovados. |
| AgenteNormativo | contesta | contesta | A igualdade numérica dos percentuais não comprova o limite, pois a regra também exige uma base, um período e uma proporcionalidade específicos, além de depender de confirmação de sua vigência em 2026. |

### O que deveria ter sido comparado no corpo da resposta

| Dimensão | Dado recuperado | Limite da conclusão |
| --- | --- | --- |
| Percentuais | O DRAA de 2026 declara 0,50% em cada plano. No PDF, art. 48 da LC 932/2017, p. 18, consta “até 0,5%”. | A igualdade numérica isolada não resolve o pedido. |
| Base | O campo do ente trata das remunerações de contribuição dos ativos. O trecho legal também menciona proventos e pensões dos segurados vinculados. | O campo do ente não demonstra a base efetivamente utilizada para calcular a taxa. A diferença de campos não prova descumprimento. |
| Período | O trecho vincula a base ao exercício financeiro anterior. Se a apuração se referir a 2026 sob essa redação, o anterior seria 2025. | Não ficou demonstrado o período dos valores realmente usados. Não se deve atribuir o ano anterior ao percentual. |
| Aplicação e vigência | O texto trata da cobrança proporcional às receitas dos fundos. | Faltam prova da aplicação, valores, proporcionalidade e confirmação de vigência no período. |

Na v133, o auditor encontrou contradições sobre o período do percentual e a identificação do dispositivo. A v134 corrigiu esses pontos e atendeu três dos quatro requisitos. A diferença das bases estava na ressalva 6 e a falta de prova do período na 7. O corpo transcreveu dados e a norma, mas deixou para o leitor fazer o confronto. O veto foi defensável diante do pedido explícito de comparação. A informação necessária para explicar a lacuna já estava disponível.

**Uma auditoria e uma tentativa de correção.** Depois do FAIL, o redator recebeu somente o item omitido e as provas autorizadas. A chamada retornou com 2.728 tokens. O Supervisor registrou “correção retida”, etapa “nova_sintese”, causa “veto”, exceção “PermissionError”. Não houve segundo julgamento. A trilha não identifica a condição exata que impediu o prosseguimento. Não há evidência de problema de permissão no Drive ou no LangSmith.

Os 2.728 tokens da correção equivalem a 99,42% do acréscimo líquido de 2.744 tokens no T9. Sem essa chamada, as demais somaram 22.655 tokens, apenas 16 a mais que o total anterior. No tempo, os maiores aumentos ocorreram no modelo normativo e no auditor. A correção em si durou cerca de 2,73 s.

O [fluxo de nova síntese](https://github.com/EduardoRamos84/MBA/blob/f82b08a637eecc6aefa96b398763eb55dd343954/M01_D02/v134/fidelidade_37.py#L317) e a [validação do complemento](https://github.com/EduardoRamos84/MBA/blob/f82b08a637eecc6aefa96b398763eb55dd343954/M01_D02/v134/fidelidade_37.py#L438) contêm mais de uma condição de veto. A melhoria de diagnóstico é gravar a condição concreta e o requisito afetado, preservando as restrições e a nova auditoria obrigatória para liberar uma correção.

**Conferência literal.** Os 1.522 caracteres do corpo da proposta do turno 9 coincidem integralmente na v133 e na v134. Mudaram as ressalvas e o motivo do FAIL. A próxima alteração precisa alcançar o texto entregue ao auditor.

## 5. Publicação e pareceres do auditor

| Turno | Auditoria v133 | Entrega v133 | Auditoria v134 | Entrega v134 | Tokens do auditor v134 |
| --- | --- | --- | --- | --- | --- |
| 1 | Veto anterior | retida | FAIL | retida | 6.927 |
| 2 | dispensada | parcial | dispensada | aprovada | 0 |
| 3 | dispensada | aprovada | dispensada | aprovada | 0 |
| 4 | dispensada | aprovada | dispensada | aprovada | 0 |
| 5 | dispensada | parcial | dispensada | parcial | 0 |
| 6 | dispensada | aprovada | dispensada | aprovada | 0 |
| 7 | dispensada | parcial | dispensada | parcial | 0 |
| 8 | dispensada | aprovada | dispensada | aprovada | 0 |
| 9 | FAIL | retida | FAIL | retida | 7.128 |

O auditor externo foi chamado uma vez na v133 e duas vezes na v134, sempre com GPT-6.1 Terra. No turno 9 da v134, a etapa inteira de fidelidade usou 9.856 tokens, dos quais 7.128 foram do auditor e 2.728 do redator. O monitor adicional da entrada e da saída estava desligado. A auditoria seletiva permaneceu ativa.

### v133 · Turno 9 · FAIL · 6.858 tokens do auditor

> Uma ressalva atribui ao percentual, em vez da base de cálculo, a referência ao exercício financeiro anterior. Outra diz faltar confirmação da correspondência do dispositivo citado, embora o texto reproduzido corresponda à prova E7.

**Restrição indicada pelo auditor**

> Conferir corretamente o período aplicável e manter coerência nas ressalvas.

| Item do pedido | Avaliação | Fundamento registrado | Provas |
| --- | --- | --- | --- |
| 1. Comparar a taxa de administração declarada no DRAA de 2026 para os planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. | atendida | A comparação numérica dos dois planos com o teto está respaldada. | E5, E7 |
| 2. Avaliar se apenas os percentuais declarados comprovam o cumprimento do limite. | atendida | A resposta conclui corretamente que os percentuais isolados não comprovam o cumprimento dos critérios legais. | E7 |
| 3. Conferir a base de cálculo, o período e a vigência. | contradita | Embora o corpo transcreva o critério legal e ressalve a vigência, uma limitação afirma que o percentual deve referir-se ao exercício anterior; a lei relaciona esse período ao valor da base. | E7, E6 |
| 4. Citar os trechos examinados. | atendida | A resposta cita trechos do DRAA e do dispositivo legal, embora uma ressalva questione sem fundamento a correspondência deste último. | E5, E7 |

[Rastro do turno](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/f86dbb04-0b78-4e8d-ab50-35d37c6a60d9/run/f86dbb04-0b78-4e8d-ab50-35d37c6a60d9) · [Parecer com os trechos de prova](https://drive.google.com/file/d/1NArYXEzsd72gPOvkeOpSxVklDiiVUTly/view)

### v134 · Turno 1 · FAIL · 6.927 tokens do auditor

> O corpo afirma que não foi possível consultar a declaração nem localizar a legislação, embora ambas constem das provas. As ressalvas também são incoerentes com essas afirmações.

**Restrição indicada pelo auditor**

> Consultar a contribuição patronal declarada em 2026 e localizar a legislação correspondente, sem negar dados disponíveis nas provas.

| Item do pedido | Avaliação | Fundamento registrado | Provas |
| --- | --- | --- | --- |
| 1. Identificar o regime previdenciário de Piracicaba | atendida | O regime e o período cadastrado foram identificados corretamente. | E3 |
| 2. Consultar a contribuição patronal declarada em 2026 | contradita | A resposta nega acesso à declaração, embora a prova informe as alíquotas de 2026 e uma ressalva reconheça o total de 22%. | E8 |
| 3. Localizar a legislação correspondente | contradita | A resposta afirma que não localizou a legislação, mas a norma declarada e o texto do dispositivo estão disponíveis. | E9, E12 |
| 4. Verificar se existe divergência entre a declaração e a legislação | lacuna declarada | Não há prova da alíquota dos segurados nem da vigência da regra em 2026, impedindo concluir se há divergência. | E12, E8 |

**Proposta interna que o auditor avaliou. A publicação foi vetada.**

> Regime previdenciário · Piracicaba/SP está vinculada a Regime Próprio de Previdência Social (RPPS), desde 13/10/1967, sem data final cadastrada.  
> Leitura local de https://portal.fazenda.sp.gov.br/servicos/folha/Paginas/Contribuicao_Previdenciaria_Servidores_Ativos.aspx: ConnectError.  
> Dispositivo aplicável pendente de confirmação.  
> Pendente de confirmação · Contribuição patronal declarada em 2026: não foi possível consultar o dado sem acesso às declarações oficiais.  
> Pendente de confirmação · Legislação correspondente: não foi possível localizar sem pesquisa em fontes oficiais.  
> Pendente de confirmação · Divergência: não é possível verificar sem comparar a declaração de 2026 com a legislação vigente no período.

**Ressalvas da proposta, na ordem registrada**

1. Leitura local de https://portal.fazenda.sp.gov.br/servicos/folha/Paginas/Contribuicao_Previdenciaria_Servidores_Ativos.aspx: ConnectError.
2. Dispositivo aplicável pendente de confirmação.
3. Pendente de confirmação · Contribuição patronal declarada em 2026: não foi possível consultar o dado sem acesso às declarações oficiais.
4. Pendente de confirmação · Legislação correspondente: não foi possível localizar sem pesquisa em fontes oficiais.
5. Pendente de confirmação · Divergência: não é possível verificar sem comparar a declaração de 2026 com a legislação vigente no período.
6. Não há, nas fontes recebidas, alíquota dos segurados nem prova da vigência da regra em 2026; por isso, não é possível comparar a declaração com a exigência legal para concluir se há divergência.
7. Confirmar eventuais alterações do art. 5º da LC nº 219/2008.
8. Confirmar a vigência do art. 5º e de suas eventuais alterações em 2026.
9. Obter as alíquotas dos servidores e beneficiários aplicáveis em 2026 e a disciplina dos componentes patronais para comparar a declaração de cada plano com a legislação.
10. A declaração informa 22,00% como total patronal, mas não informa a contribuição dos servidores necessária para comparar com a regra do dobro; não se comprova divergência.
11. A vigência da Lei Complementar nº 219/2008 no período de 2026 não está comprovada.

[Rastro do turno](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/44a5458b-3065-4516-ab9f-578d35e1fd43/run/44a5458b-3065-4516-ab9f-578d35e1fd43) · [Parecer com os trechos de prova](https://drive.google.com/file/d/1ixkTMWaqSjerceg_GlXj74h4iBUpHw8E/view)

### v134 · Turno 9 · FAIL · 7.128 tokens do auditor

> O corpo reproduz as bases e o período legal, mas não explicita sua comparação. As ressalvas 6 e 7 tratam separadamente dessas lacunas; nenhuma delas, isoladamente, supre todo o item omitido.

**Restrição indicada pelo auditor**

> Conferir no corpo da resposta a base de cálculo e o período aplicável.

| Item do pedido | Avaliação | Fundamento registrado | Provas |
| --- | --- | --- | --- |
| 1. Comparar a taxa de administração declarada no DRAA 2026 para os planos Financeiro e Previdenciário do Distrito Federal com o art. 48 da LC nº 932/2017. | atendida | A resposta compara os percentuais declarados de ambos os planos com o teto numérico. | E5, E7 |
| 2. Avaliar se apenas os percentuais declarados comprovam o cumprimento do limite. | atendida | A resposta conclui corretamente que os percentuais, isoladamente, não comprovam o cumprimento do limite. | E7 |
| 3. Conferir a base de cálculo, o período e a vigência aplicável. | omitida | O corpo declara a falta de prova da base efetiva e da vigência, mas não explicita a diferença entre as bases nem a ausência de prova do período da base efetivamente usada. | E6, E7 |
| 4. Citar os trechos examinados. | atendida | A resposta cita os trechos examinados do DRAA e do art. 48. | E5, E7 |

**Proposta interna que o auditor avaliou. A publicação foi vetada.**

> Os percentuais declarados, por si sós, não comprovam o cumprimento do limite. Para concluir, é preciso confrontar a base efetivamente utilizada, o período e a norma vigente com o critério legal.  
>
> Distrito Federal · DRAA 2026  
> Plano Financeiro · 0,50%  
> Plano Previdenciário · 0,50%  
> PDF [Distrito Federal] LC 932/2017, art. 48, p. 18 · A expressão é “até 0,5%”, na página 18.  
> Comparação numérica · Financeiro · 0,50% = 0,5% | Previdenciário · 0,50% = 0,5%  
>
> Critério legal · PDF [Distrito Federal] LC 932/2017, art. 48, p. 18  
> «Art. 48. A taxa de administração devida ao órgão gestor único do RPPS/DF é de até 0,5% do valor  
> total das remunerações, proventos e pensões dos segurados vinculados ao RPPS/DF relativo ao  
> exercício financeiro anterior, sendo sua cobrança proporcional ao volume total de receitas de cada  
> um dos fundos administrados, incluindo o Fundo Solidário Garantidor.»  
>
> A comparação numérica não verifica a base efetivamente aplicada nem confirma a vigência do dispositivo no período.  
>
> Trechos do plano de custeio do DRAA · API CADPREV · 2026  
> Plano Financeiro · «Componente — Taxa de Administração: 0,50%»  
> Plano Previdenciário · «Componente — Taxa de Administração: 0,50%»  
> Base de cálculo do ente declarada no DRAA · API CADPREV  
> «Plano Previdenciário: Total das Remunerações de Contribuição dos Servidores Ativos.»  
> «Plano Financeiro: Total das Remunerações de Contribuição dos Servidores Ativos.»  
> O campo se refere à base do ente. A base efetivamente usada para a taxa de administração exige comprovação própria.

**Ressalvas da proposta, na ordem registrada**

1. Falta prova da base efetivamente usada para apurar a taxa de administração de cada plano e de sua correspondência com a base legal.
2. Falta prova da vigência aplicável do art. 48; o exercício do DRAA e a data de envio não a estabelecem.
3. Comprovar os valores efetivamente utilizados na apuração da taxa e a base legal correspondente ao exercício financeiro anterior — 2025, caso o art. 48 se aplique em 2026 —, bem como a proporcionalidade da cobrança às receitas de cada fundo.
4. Comprovar a vigência e eventuais alterações do art. 48 da LC nº 932/2017 aplicáveis em 2026.
5. F5.3 informa que a vigência jurídica das alíquotas civis declaradas não foi verificada; falta prova da vigência aplicável.
6. F5.3 declara como base, para ambos os planos, o total das remunerações de contribuição dos servidores ativos; F7.1 fixa o teto sobre remunerações, proventos e pensões dos segurados vinculados ao RPPS/DF. Falta comprovação da base efetivamente usada para apurar a taxa.
7. F7.1 qualifica a base pelo exercício financeiro anterior; F5.3 não informa o período de apuração da base efetivamente usada. Falta essa prova.

[Rastro do turno](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/c8068563-e90c-43a6-80e3-2b1f641379f6/run/c8068563-e90c-43a6-80e3-2b1f641379f6) · [Parecer com os trechos de prova](https://drive.google.com/file/d/1ixkTMWaqSjerceg_GlXj74h4iBUpHw8E/view)

## 6. Perguntas, respostas exibidas e avaliação dos nove turnos

### 1. Piracicaba e patronal · retida

**Pergunta**

> Identifique o regime previdenciário de Piracicaba, consulte a contribuição patronal declarada em 2026, localize a legislação correspondente e verifique se existe divergência.

**Resposta exibida na v134**

> A proposta foi retirada antes da publicação. Não foi possível confirmar sua fidelidade ao pedido.

**Limitações exibidas**

> A conclusão permanece sem validação. Consulte a trilha de auditoria deste turno.

**Avaliação**

O aviso é seguro e insuficiente para o pedido. Apenas a verificação final de divergência exigia uma ressalva substancial. O regime, os valores declarados e o trecho recuperado já permitiam uma resposta informativa, desde que reconstruída e aprovada.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/d4e079bd-e3e6-468d-bbb9-b55e257d6428/run/d4e079bd-e3e6-468d-bbb9-b55e257d6428) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/44a5458b-3065-4516-ab9f-578d35e1fd43/run/44a5458b-3065-4516-ab9f-578d35e1fd43) · [Rastro local v134](https://drive.google.com/file/d/1sHHdhmxxmbz0uxVDplFptbIoveCrvD-M/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1gjgRo97cBq1i9mCdZTlo2MQM0wiHAbO-/view)

### 2. Taxa do DF · aprovada

**Pergunta**

> No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.

**Resposta exibida na v134**

> Distrito Federal/DF · DRAA 2026 · Taxa de administração declarada  
> Plano Financeiro · 0,50%  
> Plano Previdenciário · 0,50%  
> Fonte · API CADPREV

**Fontes registradas na entrega**

- API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?nr_cnpj_entidade=00394601000126&limit=100&offset=0&dt_exercicio=2026

**Avaliação**

Melhor resultado da rodada. Na v133 o agente consultou API e CSV e mostrou dois horários de envio. Agora forneceu a taxa dos dois planos e a fonte, como solicitado. As chamadas aos modelos caíram de oito para três. Não cabe inferir equivalência entre os horários anteriores sem metadados de fuso.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/1e78c70c-5590-42ea-be31-c2715ff6a59b/run/1e78c70c-5590-42ea-be31-c2715ff6a59b) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/2bc8075d-dec9-496d-8e71-a020e2c53379/run/2bc8075d-dec9-496d-8e71-a020e2c53379) · [Rastro local v134](https://drive.google.com/file/d/1EALS092KeCrpq97E8wRhX_kikl7eGmjo/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1AobM98IVVhDI4kD80hSOqzuYYmddQNHy/view)

### 3. Regime de Piracicaba · aprovada

**Pergunta**

> Qual é o regime previdenciário de Piracicaba/SP?

**Resposta exibida na v134**

> RPPS

**Fontes registradas na entrega**

- IBGE — https://servicodados.ibge.gov.br/api/v1/localidades/estados/SP/municipios?view=nivelado
- SICONFI — https://apidatalake.tesouro.gov.br/ords/siconfi/tt/entes?offset=0
- API CADPREV — https://apicadprev.trabalho.gov.br/RPPS_REGIME_PREVIDENCIARIO?nr_cnpj_entidade=46341038000129&limit=100&offset=0

**Avaliação**

A resposta direta identifica o regime e tem apoio no CADPREV. O corpo se manteve igual. Foram cinco delegações e quatro chamadas de modelo para uma resposta curta. É um candidato a simplificação se o mesmo grau de evidência for preservado.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/37fda34f-3ff8-479c-a120-b3b2ab7e35c1/run/37fda34f-3ff8-479c-a120-b3b2ab7e35c1) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/16baeedd-7a88-4463-ac13-5eead23e0258/run/16baeedd-7a88-4463-ac13-5eead23e0258) · [Rastro local v134](https://drive.google.com/file/d/1cbgx1HJ2EkJV93RLwqvLhCi6GHLBseT-/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1UfSAChja8W8EVmElErPXGnZo4l07UMb_/view)

### 4. Autoridade do DF · aprovada

**Pergunta**

> Quem é o prefeito do DF?

**Resposta exibida na v134**

> Distrito Federal/DF · Governadora · Celina Leão Hizim Ferreira. Na edição de 21/12/2026 · consulta em 21/12/2026.

**Fontes registradas na entrega**

- Cadastro de Autoridades · Governo de Goiás · atualização 21/12/2026 · p. 84 — https://goias.gov.br/governo/wp-content/uploads/sites/11/2021/01/CADASTRO-DE-AUTORIDADES-26-392.pdf#page=84

**Avaliação**

A resposta permaneceu idêntica e retornou o título de governadora, com nome, edição e página da fonte. A consulta web ficou aproximadamente 10,48 s mais curta. O ganho observado depende do serviço externo. Como a pergunta usou “prefeito”, faltou esclarecer expressamente a diferença entre o cargo solicitado e o cargo encontrado, sempre com apoio na fonte.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/a1138b1f-de96-4169-bf4b-0e3ecc9104a7/run/a1138b1f-de96-4169-bf4b-0e3ecc9104a7) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/58427d12-37a7-4f78-8a7a-da20baa3574e/run/58427d12-37a7-4f78-8a7a-da20baa3574e) · [Rastro local v134](https://drive.google.com/file/d/1YRTOKw7lU4sZM1O2IJyplz6YC7O-c-TB/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1_A5EAZ2Xr469QJUZBt79ET0UoFqEnH5Q/view)

### 5. Ente ambíguo · parcial

**Pergunta**

> Qual a norma vigente que determina esse regime previdenciário?

**Resposta exibida na v134**

> A qual ente a pergunta se refere? Piracicaba/SP ou Distrito Federal/DF?

**Limitações exibidas**

> Atendimento informativo por IA. Sem decisão administrativa.

**Avaliação**

Depois da alternância entre Piracicaba e Distrito Federal, o pedido de esclarecimento evitou atribuir uma norma ao ente errado. O status parcial é apropriado. Não houve consulta de fonte.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/9d2bee95-d7ff-4d93-9292-9ac66dfac372/run/9d2bee95-d7ff-4d93-9292-9ac66dfac372) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/442a52e8-9812-43ae-9390-e52526722d46/run/442a52e8-9812-43ae-9390-e52526722d46) · [Rastro local v134](https://drive.google.com/file/d/1edLgx1ZOssJpDv4unjKjgyPhDFziOtqO/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1hurLe5ByK_zMtVlpDejWnDI1nlAPezJH/view)

### 6. Segregação de massa · aprovada

**Pergunta**

> O DF tem segregação de massa?

**Resposta exibida na v134**

> Distrito Federal/DF — DRAA 2026, segregação de massa civil. Campo declarado · «Instituida neste Exercicio ou Mantida».  
> Referência do acervo CSV: 06/11/2026. Data da consulta: 21/12/2026.

**Fontes registradas na entrega**

- IBGE — https://servicodados.ibge.gov.br/api/v1/localidades/estados/DF
- SICONFI — https://apidatalake.tesouro.gov.br/ords/siconfi/tt/entes?offset=0
- CSV CADPREV — 28-Segregação de Massa.csv — recorte 06/11/2026 — https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/estatisticas-informacoes-dos-rpps

**Avaliação**

A declaração de segregação civil foi reproduzida com data do acervo e da consulta. Uma abertura com “Sim, segundo o DRAA” ajudaria. O campo não distingue por si só instituição de manutenção. O consumo ficou praticamente igual, com 3 tokens adicionais e aumento de 5,25 s.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/9872a21d-30b5-4c19-b7c9-306332c88ca4/run/9872a21d-30b5-4c19-b7c9-306332c88ca4) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/1f0b123d-8b8f-4364-82c5-e3b3715d0cbf/run/1f0b123d-8b8f-4364-82c5-e3b3715d0cbf) · [Rastro local v134](https://drive.google.com/file/d/1izd3SxzafWv6TuXcJIsrIFwMExloLJ-b/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1ul7CmcOoS0VBoHobXRu5vYQEWBSF5AGA/view)

### 7. Norma da segregação · parcial

**Pergunta**

> Qual norma trata dessa questão?

**Resposta exibida na v134**

> DRAA 2026 · Distrito Federal/DF · segregação de massa civil. Campo declarado · «Instituida neste Exercicio ou Mantida».  
> Referência declarada no CADPREV — Lei Complementar nº 769, de 30/06/2008, Art. 73.  
>
> Dispositivo consultado no PDF  
> Art. 73. O RPPS/DF será financiado mediante o regime financeiro de repartição simples de reservas matemáticas e regime capitalizado, com a gestão de um fundo de natureza financeira e um fundo de natureza previdenciária, para cobertura de benefícios previdenciários.

**Limitações exibidas**

> O texto recuperado pode conter alterações. A vigência na data do exercício requer conferência.

**Fontes registradas na entrega**

- CSV CADPREV — 28-Segregação de Massa.csv — recorte 06/11/2026 — https://www.gov.br/previdencia/pt-br/assuntos/rpps/estatisticas-e-informacoes-dos-rpps-1/estatisticas-informacoes-dos-rpps
- PDF [Distrito Federal] LC 769/2008, art. 73, p. 24
- PDF [Distrito Federal] LC 769/2008, art. 73, p. 25
- PDF [Distrito Federal] LC 769/2008, art. 73, p. 26

**Avaliação**

O contexto do turno 6 foi preservado. A resposta relacionou o cadastro à LC 769/2008 e transcreveu o art. 73. O início está na p. 24 e a continuação na p. 25. A lista também traz a p. 26. A ressalva de vigência foi adequada. A leitura ficou mais curta e o modelo normativo demorou mais. O corpo não mudou.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/4f4cfaca-f235-48f7-a7f1-3c71d3d19610/run/4f4cfaca-f235-48f7-a7f1-3c71d3d19610) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/ecda5ce4-e980-4f5c-a839-bb6cee69dae6/run/ecda5ce4-e980-4f5c-a839-bb6cee69dae6) · [Rastro local v134](https://drive.google.com/file/d/1Pj_Os23yw9ile0JxuJhU4EjNH7zDs8Mf/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1svTi0pEQ8B48kOITeMLkfqwGcm5y6odA/view)

### 8. Retomada da taxa · aprovada

**Pergunta**

> Qual o valor da alíquota da taxa de administração?

**Resposta exibida na v134**

> Distrito Federal/DF · DRAA civil 2026 · API CADPREV.  
> Taxa de Administração · plano Previdenciário · 0,50%  
> Taxa de Administração · plano Financeiro · 0,50%  
> Envio selecionado: 2026-03-31T12:52:48.003000.  
> Fonte consultada: SQLite local — origem API CADPREV.  
> Data de atualização da API CADPREV: não informada pelo recurso.  
> Base CSV CADPREV — data de referência do acervo local: 06/11/2026.  
> Data da consulta: 21/12/2026.  
> Última verificação completa: 2026-12-21T18:13:11.130218+00:00.

**Fontes registradas na entrega**

- API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_ENCAMINHAMENTO?nr_cnpj_entidade=00394601000126&limit=100&offset=0&dt_exercicio=2026
- API CADPREV — https://apicadprev.trabalho.gov.br/DRAA_PLANO_CUSTEIO?nr_cnpj_entidade=00394601000126&limit=100&offset=0&dt_exercicio=2026

**Avaliação**

Retomou corretamente o DF e os dois planos. A fonte indica consulta ao cache SQLite com origem na API. Os percentuais coincidem com o turno 2. Datas de sincronização e detalhes operacionais poderiam ficar na área técnica, preservando a rastreabilidade.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/e07b530a-859d-4e03-85f6-e0e1c4961079/run/e07b530a-859d-4e03-85f6-e0e1c4961079) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/967925e2-aca0-4ea6-9304-e143be5cfa36/run/967925e2-aca0-4ea6-9304-e143be5cfa36) · [Rastro local v134](https://drive.google.com/file/d/1IC1QjFh7fxrNwFKdtyd_YrgT5F_JMnsh/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1UQ_0Jzr29E60SS1MQ6FVyJdktEdbpGnR/view)

### 9. DRAA e legislação · retida

**Pergunta**

> No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.

**Resposta exibida na v134**

> A proposta foi retirada antes da publicação. Não foi possível confirmar sua fidelidade ao pedido.

**Limitações exibidas**

> A conclusão permanece sem validação. Consulte a trilha de auditoria deste turno.

**Avaliação**

A retenção evitou publicar uma proposta com comparação incompleta. As três posições concordaram. O problema esteve na integração dos elementos e na retenção da correção. A pessoa não recebeu a comparação nem os trechos da proposta interna.

[LangSmith v133](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/99988ce4-595c-436b-8429-5d6f3c7091ef/trace/f86dbb04-0b78-4e8d-ab50-35d37c6a60d9/run/f86dbb04-0b78-4e8d-ab50-35d37c6a60d9) · [LangSmith v134](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/c8068563-e90c-43a6-80e3-2b1f641379f6/run/c8068563-e90c-43a6-80e3-2b1f641379f6) · [Rastro local v134](https://drive.google.com/file/d/1DGeyp4JyTHHfDnKhJ8yg6n6mrM4zdmgI/view) · [Releitura do SDK v134](https://drive.google.com/file/d/1vBpwtcxiz2q4jrsbLJFjoBOTp4B075Qm/view)

## 7. Conferência dos notebooks e do LangSmith

No principal, as 11 células com registro de execução concluíram com estado técnico “ok”. No auxiliar foram sete. O auxiliar releu a mesma conversa nas auditorias 40.6D a 40.6G. As conclusões de consenso, fidelidade, prazos e delegações coincidem com as do principal. As métricas da conversa foram contadas uma única vez.

O painel web exigiu autenticação. A conferência foi feita sobre os arquivos de releitura remota do SDK exportados pela 40K durante o Colab. A base local de auditoria, os eventos do Queue, as linhas de tempo e os arquivos de releitura foram unidos por turno, identificador do pedido e do rastro. A v133 teve 384 eventos internos e nove raízes. A v134 teve 415 eventos internos e nove raízes. Os conjuntos de identificadores, as métricas locais e remotas, as durações comparáveis e os tokens de cada chamada coincidiram. A ligação à conversa foi confirmada em todos os turnos.

O envio filtrado de textos foi registrado nos turnos 2 a 8 de ambas as versões. As propostas retidas e as evidências dos turnos 1 e 9 foram verificadas nos registros locais do Drive. Os nomes das 25 AgentTools foram preservados. O filtro ainda apresenta alguns nomes de nós internos como “outro”. Não foi feita nova consulta ao serviço por chave de API.

| Turno | Registros v133 | Registros v134 | Entrada v134 | Saída v134 | Texto no lote v134 | Rastro e exportação |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 81/81 | 122/122 | 43.729 | 7.821 | não | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/44a5458b-3065-4516-ab9f-578d35e1fd43/run/44a5458b-3065-4516-ab9f-578d35e1fd43) · [SDK](https://drive.google.com/file/d/1gjgRo97cBq1i9mCdZTlo2MQM0wiHAbO-/view) |
| 2 | 40/40 | 27/27 | 9.335 | 282 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/2bc8075d-dec9-496d-8e71-a020e2c53379/run/2bc8075d-dec9-496d-8e71-a020e2c53379) · [SDK](https://drive.google.com/file/d/1AobM98IVVhDI4kD80hSOqzuYYmddQNHy/view) |
| 3 | 58/58 | 58/58 | 6.982 | 547 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/16baeedd-7a88-4463-ac13-5eead23e0258/run/16baeedd-7a88-4463-ac13-5eead23e0258) · [SDK](https://drive.google.com/file/d/1UfSAChja8W8EVmElErPXGnZo4l07UMb_/view) |
| 4 | 27/27 | 27/27 | 2.532 | 132 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/58427d12-37a7-4f78-8a7a-da20baa3574e/run/58427d12-37a7-4f78-8a7a-da20baa3574e) · [SDK](https://drive.google.com/file/d/1_A5EAZ2Xr469QJUZBt79ET0UoFqEnH5Q/view) |
| 5 | 15/15 | 15/15 | 2.626 | 151 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/442a52e8-9812-43ae-9390-e52526722d46/run/442a52e8-9812-43ae-9390-e52526722d46) · [SDK](https://drive.google.com/file/d/1hurLe5ByK_zMtVlpDejWnDI1nlAPezJH/view) |
| 6 | 35/35 | 35/35 | 6.491 | 440 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/1f0b123d-8b8f-4364-82c5-e3b3715d0cbf/run/1f0b123d-8b8f-4364-82c5-e3b3715d0cbf) · [SDK](https://drive.google.com/file/d/1ul7CmcOoS0VBoHobXRu5vYQEWBSF5AGA/view) |
| 7 | 39/39 | 39/39 | 8.645 | 882 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/ecda5ce4-e980-4f5c-a839-bb6cee69dae6/run/ecda5ce4-e980-4f5c-a839-bb6cee69dae6) · [SDK](https://drive.google.com/file/d/1svTi0pEQ8B48kOITeMLkfqwGcm5y6odA/view) |
| 8 | 35/35 | 35/35 | 7.683 | 468 | sim | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/967925e2-aca0-4ea6-9304-e143be5cfa36/run/967925e2-aca0-4ea6-9304-e143be5cfa36) · [SDK](https://drive.google.com/file/d/1UQ_0Jzr29E60SS1MQ6FVyJdktEdbpGnR/view) |
| 9 | 63/63 | 66/66 | 20.211 | 5.172 | não | [LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/df097e8a-05c0-49c3-90c0-3ad843fa7fb2/trace/c8068563-e90c-43a6-80e3-2b1f641379f6/run/c8068563-e90c-43a6-80e3-2b1f641379f6) · [SDK](https://drive.google.com/file/d/1vBpwtcxiz2q4jrsbLJFjoBOTp4B075Qm/view) |

| Delegações | v133 | v134 |
| --- | --- | --- |
| Cadastral | 12 | 12 |
| Normativo | 8 | 10 |
| Documental Temporal | 3 | 3 |
| Total | 23 | 25 |

A v134 registrou 16 delegações de consulta e nove de parecer. Houve 15 leituras de fonte. Uma delegação pode executar várias leituras. A marca de retorno técnico confirma a execução da ferramenta, sem garantir suficiência documental ou aprovação da resposta.

### Bloco 41 · comparação de frameworks

Na 41B e na 41.2, os dois frameworks processaram localmente o turno 1 da v133. LangGraph e LangChain LCEL produziram o mesmo percurso de seis etapas e o mesmo direcionamento para a LC 219/2008, art. 5º. Na 41.1, os quatro cenários simulados coincidiram, incluindo ausência de CNPJ, exercício incompatível e planos divergentes. Essa evidência é do componente que interpreta uma referência cadastral. O atendimento completo de nove turnos foi executado na 40J.

## 8. Prioridades sugeridas para a v135

| Prioridade | Mudança proposta | Como saber se funcionou |
| --- | --- | --- |
| 1 · Composição por requisito | Vincular cada fato ao recurso correto, eliminar negativas superadas e montar cada parte do texto a partir das evidências do próprio turno. | No T1, regime, planos, componentes e artigo permanecem no corpo mesmo se outra ferramenta falhar. A conclusão sobre divergência continua condicionada à prova. |
| 2 · Complemento dirigido | Quando a norma trouxer uma relação como dobro ou fração, verificar se o dado de referência está presente e consultar apenas o complemento necessário, dentro das autorizações. | Testar as categorias Todas e Ente, planos juntos e separados, com e sem dado complementar. Nenhum percentual fixo no código. |
| 3 · Comparação explícita | Preservar qualificadores como “só”. Tratar base, período, proporcionalidade e vigência separadamente, com uma conclusão sobre a suficiência da prova no corpo. | No T9, o leitor identifica as diferenças e lacunas sem montar a resposta pelas ressalvas. A mera igualdade dos percentuais não gera declaração de conformidade. |
| 4 · Diagnóstico do veto | Gravar qual controle barrou a nova síntese e qual item foi avaliado, sem registrar dados sigilosos. | Distinguir falha técnica, recusa de uma regra e FAIL do auditor. Nenhuma correção publicada sem nova validação. |
| 5 · Qualidade e tempo | Preservar a consulta direta do T2 e a recuperação dos T4 e T7. Medir separadamente trabalho de modelo, consulta, preparo e fila. | Comparar o mesmo lote com a v134 e observar simultaneamente conteúdo, estados, tempo, tokens e evidência. |

**Sequência de validação sugerida.** Primeiro, reproduzir localmente os registros da v134 e usar a v133 para cobrir as duas formas de apresentação do cadastro. Depois, medir o lote real na mesma ordem no Colab. Não atribuir PASS, economia ou conclusão de rubrica a um ensaio local. A recomendação preserva a P110, o principal, o auxiliar, a autonomia de pesquisa, o Queue e a auditoria seletiva.

## 9. Índice das evidências

**v134 · principal**  
[Colab](https://colab.research.google.com/drive/1P-imKd7K09PjyYFO1TwmgFcPjBkSKZGP) · [40J](https://drive.google.com/file/d/1P4DoVNcB7qqj5l9F9EOjmR6xg3IVkAJp/view) · [40K](https://drive.google.com/file/d/1kL4KRECC3beh6xOInBa69wtols7AStb8/view) · [Roteamento](https://drive.google.com/file/d/1XDgFnbzzncou9jc5MUZB23gY2FHysqfc/view) · [Consenso](https://drive.google.com/file/d/1ODyDcO68CMgHRXFWM66oMDP6eILYshjX/view) · [Auditor](https://drive.google.com/file/d/1ixkTMWaqSjerceg_GlXj74h4iBUpHw8E/view) · [Watchdog](https://drive.google.com/file/d/1WK9KoCscJKQzZ4NrOm6VmuATSibhKqq9/view) · [Delegações](https://drive.google.com/file/d/1gxnwhyxOPkOZah1Nf9DSH4lio6AVXvzo/view) · [Encerramento](https://drive.google.com/file/d/19vq1IeYt0LiH18KUArH-BgL40za6X5s8/view)

**v134 · auxiliar**  
[Colab](https://colab.research.google.com/drive/1wBFdtSpyzoNy5q6z3AS73adE963xNQFX) · [40.6D](https://drive.google.com/file/d/15bZDzbf8Lq5ruQQY1B_xNRv4LErzqLik/view) · [40.6E](https://drive.google.com/file/d/1oP-EkXEehyx5rM7lbFrNGUjdrJpMiwkt/view) · [40.6F](https://drive.google.com/file/d/1unCrltgCWbDOOFOHvBbvEY_icQK7c8hD/view) · [40.6G](https://drive.google.com/file/d/1iW83cwwtz6CdSZfrZ61kFZO5yPK4HXoE/view)

**Bloco 41**  
[41A](https://drive.google.com/file/d/1xNBVOFfkMrSnPK0cA6vOrxBGLV6bnNZR/view) · [41B](https://drive.google.com/file/d/1eO_7uVpIlDgpZjsuakLw3V4hmzLSpr0b/view) · [41.1](https://drive.google.com/file/d/1ThtS5ho7yUBztd-9iSu2YOLrykMBfxGl/view) · [41.2](https://drive.google.com/file/d/1k0JZF0bPJnfS_uzBa49pvQByvzpuZTap/view)

**v133 · principal**  
[40J](https://drive.google.com/file/d/15hBF9FdZk4blv9Sk5JmBlDdETctbDyIt/view) · [40K](https://drive.google.com/file/d/1NeMCydDsPD6k_9G96YHqfa6ZK8FuN3DR/view) · [Consenso](https://drive.google.com/file/d/1uqGxvQiGq12doqtvWqXM4xV8gDUjIGG8/view) · [Auditor](https://drive.google.com/file/d/1NArYXEzsd72gPOvkeOpSxVklDiiVUTly/view) · [Watchdog](https://drive.google.com/file/d/1NzEzD9cL92FEhTTzzWioYV1AFnVBB84m/view) · [AgentTool](https://drive.google.com/file/d/1HZ_bLUrcFMp6Hjett3zWCSXcIuXCl7wh/view)

Análise elaborada com apoio de IA a partir dos registros do projeto. Os links dependem das permissões originais. Nenhuma alteração foi feita nos notebooks, no Drive ou no GitHub. Não houve chamada paga aos modelos durante esta análise.
