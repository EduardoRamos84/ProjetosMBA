# Agente Previdenciário · análise da v136 em comparação com a v135

**M01.D02 · Arquiteturas Multiagentes com LangGraph · 21 de dezembro de 2026 · Brasília**

Execução real de Eduardo Ramos no Colab. O recorte da v136 é exclusivamente `perguntas_v136_40_1`. A referência é `perguntas_v135_40_1`. As nove perguntas coincidem, inclusive na ordem. A análise distingue o que foi entregue na 40J, as propostas que o Supervisor reteve e os diagnósticos locais sobre os registros salvos.

[Atendimento na 40J](https://drive.google.com/file/d/1zVQINP-TOCl34jqtGoV845I9xn9sbHF6/view) · [Conferência na 40K](https://drive.google.com/file/d/1r2CHnbTNGJclVCvCp5bCp7sq3Dbho9Vw/view) · [Pareceres detalhados](https://drive.google.com/file/d/1LLh0F8NSWiiXAeL5ptLcZHeclMFQnT10/view) · [Auditoria no auxiliar](https://drive.google.com/file/d/1iFk4dn3nZXbLYEDdMqYBzgpENE5s_Y20/view)

## 1. O que mudou para o usuário

**A resposta sobre Piracicaba passou de retida para parcial.** No turno 1, o auditor aceitou a descrição do regime e do custeio, com duas lacunas declaradas. Ainda faltou localizar a norma que fixa as alíquotas e averiguar a divergência.

**Houve uma regressão na resposta sobre a taxa do DF no turno 2.** A API, o CSV e os três especialistas apontaram 0,50% por plano. O texto da proposta negava a confirmação do dado na mesma linha em que exibia o valor. O controle de coerência bloqueou a entrega. No turno 8, o agente conseguiu publicar os mesmos percentuais.

**O turno 9 permaneceu retido.** Os três especialistas concordaram que a igualdade numérica era insuficiente. A referência interna que motivara uma das objeções da v135 foi resolvida. O Supervisor ainda acrescentou uma ressalva que punha em dúvida a citação literal presente na prova. O auditor marcou o quarto requisito como contradito.

As duas versões entregaram conteúdo ou pediram esclarecimento em sete turnos. A v136 teve uma aprovação integral a menos. Os turnos 1 e 9 economizaram juntos 51,71 s, mas os demais consumiram 32,88 s a mais. A economia líquida foi de **18,83 s**, com acréscimo de **18.610 tokens**. Uma rodada por versão permite comparar os registros, sem demonstrar um ganho permanente de velocidade.

| Indicador | v135 | v136 | Variação |
| --- | --- | --- | --- |
| Processamento somado | 319,22 s | 300,39 s | −5,90% |
| Mediana por turno | 12,45 s | 15,18 s | +21,99% |
| Tempo do lote após o primeiro envio | 319,64 s | 300,78 s | −5,90% |
| Tokens de entrada | 111.826 | 130.904 | +17,06% |
| Tokens de saída | 17.676 | 17.208 | −2,65% |
| Tokens totais | 129.502 | 148.112 | +14,37% |
| Chamadas aos modelos | 45 | 49 | +8,89% |
| Leituras registradas como ferramentas de fonte | 16 | 13 | −18,75% |
| Delegações AgentTool | 27 | 27 | igual |
| Chamadas do auditor | 1 | 2 | +100,00% |
| Tokens do auditor, já incluídos | 7.274 | 15.644 | +115,07% |
| Registros relidos pelo SDK do LangSmith | 434 | 444 | +2,30% |
| Expirações do Watchdog | 0 | 0 | igual |
| Aprovadas / parciais / retidas | 5 / 2 / 2 | 4 / 3 / 2 | −1 / +1 / 0 |

Os modelos receberam 19.078 tokens adicionais de entrada. A geração de saída caiu 468 tokens. O turno 2 respondeu por 13.129 tokens extras, equivalentes a 70,55% do aumento total. O turno 1 acrescentou 5.627. Os outros sete, juntos, economizaram 146. O consumo em tokens não foi convertido em dinheiro.

## 2. As nove respostas

| Turno | Entrega v135 → v136 | Tempo v135 → v136 | Δ tempo | Tokens v135 → v136 | Δ tokens |
| --- | --- | --- | --- | --- | --- |
| 1 · Piracicaba e patronal | retida → parcial | 166,22 → 131,70 s | −20,76% | 59.006 → 64.633 | +9,54% |
| 2 · Taxa do DF | aprovada → retida | 12,45 → 32,17 s | +158,48% | 9.758 → 22.887 | +134,55% |
| 3 · Regime de Piracicaba | aprovada → aprovada | 13,18 → 8,37 s | −36,49% | 7.589 → 7.299 | −3,82% |
| 4 · Chefia do Executivo do DF | aprovada → aprovada | 10,86 → 15,18 s | +39,76% | 2.699 → 2.857 | +5,85% |
| 5 · Ente ambíguo | parcial → parcial | 3,17 → 3,68 s | +16,09% | 2.825 → 2.989 | +5,81% |
| 6 · Segregação de massa | aprovada → aprovada | 8,92 → 9,84 s | +10,34% | 7.013 → 7.049 | +0,51% |
| 7 · Norma da segregação | parcial → parcial | 31,11 → 42,28 s | +35,90% | 9.945 → 9.821 | −1,25% |
| 8 · Retomada da taxa | aprovada → aprovada | 6,99 → 8,04 s | +14,95% | 7.876 → 8.132 | +3,25% |
| 9 · DRAA e art. 48 | retida → retida | 66,31 → 49,11 s | −25,93% | 22.791 → 22.445 | −1,52% |

**1 · Regime, patronal e legislação de Piracicaba.** A resposta informou RPPS desde 13/10/1967, sem data final cadastrada. Para cada plano, informou 22,00% no DRAA de 2026, compostos de 19,70% do ente e 2,30% de taxa de administração. A referência à LC 219/2008, art. 5º, foi identificada como declaração sobre a base do ente. Faltou o texto legal para a comparação das alíquotas. Há cinco limitações na tela, com repetições que tornam a resposta mais longa do que o necessário.

**2 · Dado cadastral e fonte do DF.** A interface exibiu uma retenção por contradição. Os dois valores estavam disponíveis, mas não foram entregues. A falha comprometeu uma pergunta simples que a v135 respondia diretamente.

**3 · Regime de Piracicaba.** A resposta passou do texto curto “RPPS” a uma identificação com município, histórico, data de consulta e origem CADPREV. Traz mais contexto e foi mais rápida. Não tratou a ausência da data de encerramento como ausência de regime.

**4 · Pergunta sobre o prefeito do DF.** A resposta informou que a fonte identifica a chefia como governadora e reproduziu o nome Celina Leão Hizim Ferreira. O agente indicou a edição de 21/12/2026 do Cadastro de Autoridades do Governo de Goiás, p. 84. É uma resposta apoiada no documento consultado e datada. A fonte é de outra unidade federativa. Uma fonte direta do DF reforçaria a conferência.

**5 · “Qual a norma vigente que determina esse regime previdenciário?”** O agente pediu que o usuário escolhesse entre Piracicaba e Distrito Federal. A pergunta sobre regime e a pergunta mais recente apontavam para entes diferentes. A classificação parcial é apropriada para esse esclarecimento. Não houve leitura de fonte nem delegação.

**6 · Segregação de massa no DF.** Recuperou do CSV do DRAA civil de 2026 o campo “Instituida neste Exercicio ou Mantida”, com referência do acervo em 06/11/2026. A entrega sustenta a existência declarada. Esse campo sozinho não distingue instituição no ano de manutenção de uma situação anterior.

**7 · “Qual norma trata dessa questão?”** Preservou o contexto de segregação, retomou a LC 769/2008, art. 73, e transcreveu a passagem sobre os fundos financeiro e previdenciário. Indicou as páginas 24 a 26 do PDF e explicitou que a vigência exige conferência. O vínculo com o tema foi mantido. A leitura do PDF aumentou de 5,84 para 17,35 s e explica boa parte da demora adicional.

**8 · Alíquota da taxa de administração.** Retomou DF e exercício de 2026. Publicou 0,50% em cada plano e declarou o uso de cache SQLite de origem API CADPREV. A última verificação registrada coincide, até o segundo, com a consulta do turno 2. É uma boa evidência de continuidade e reaproveitamento do dado cadastral.

**9 · Comparação entre o DRAA e o art. 48.** A interface comunicou a retirada da proposta. O usuário não recebeu a comparação. A análise interna recuperada do histórico consta na seção 5, com o motivo da reversão.

## 3. Turno 1 · O alcance do PASS e a pesquisa interrompida

O [parecer de fidelidade](https://drive.google.com/file/d/1LLh0F8NSWiiXAeL5ptLcZHeclMFQnT10/view) distingue dois itens atendidos e duas lacunas declaradas. O auditor aceitou que a entrega fosse explícita sobre o que faltou. O PASS não atesta que a legislação foi localizada ou que há conformidade.

| Pedido | Parecer | Evidência ou lacuna |
| --- | --- | --- |
| Identificar o regime | Atendido | E3 · RPPS, data inicial e ausência de data final. |
| Consultar a patronal | Atendido | E14 · componentes dos dois planos. E15 · base do ente declarada. |
| Localizar a legislação aplicável | Lacuna declarada | E15 aponta um artigo para a base. A norma que fixa as alíquotas não foi comprovada. |
| Verificar divergência | Lacuna declarada | Faltam texto aplicável e confirmação de vigência. Não há base para concluir em nenhum sentido. |

A v135 reteve a síntese antes da auditoria. Na v136, os três pareceres reconheceram a falta de prova normativa. O auditor usou 9.109 tokens e o Supervisor efetivou a entrega parcial. Descontada a nova auditoria, o turno consumiu 55.524 tokens, 3.482 a menos que na v135.

**Onde a busca parou.** A v135 registrou consultas a PDF e Web. A v136 registrou três consultas à API e uma leitura vetorial no rastro das ferramentas. O inventário informou falta de cobertura municipal. O monitor registrou três tentativas vetoriais sem prova, duas delas com duração inferior a 4 ms. Não há registro de consulta ao PDF ou à Web no turno 1 da v136. A redução do tempo ocorreu junto com essa redução da cobertura da pesquisa.

**Diagnóstico local.** A [triagem](https://drive.google.com/file/d/1SCD3Pnkmyyoj-SdbaK1TDdoyq6D9QuAt/view) autorizou pesquisar legislação e comparar legislação como duas intenções sobre a contribuição patronal. Ao usar os registros salvos, a função [mesmo_objeto](https://github.com/EduardoRamos84/MBA/blob/e097c82b19bbf6008cadcf87006983deed2acc82/M01_D02/v136/evidencias_134.py#L6-L19) recusou o par de recursos iguais. Quando recebe dois pedidos normativos, ela espera um recurso de legislação e outro de dispositivo. Por isso, [apoio_web](https://github.com/EduardoRamos84/MBA/blob/e097c82b19bbf6008cadcf87006983deed2acc82/M01_D02/v136/conciliacao_131.py#L124-L184) não propôs a continuação para PDF nessa configuração. Isso identifica um impedimento na rota de apoio. A disponibilidade do texto em uma pesquisa adicional continua desconhecida.

| Janela do turno 1 | v135 | v136 | Chamadas aos modelos | Tokens |
| --- | --- | --- | --- | --- |
| Até o primeiro parecer começar | 140,43 s | 86,63 s | 19 → 18 | 47.673 → 45.069 |
| Três pareceres em paralelo | 23,19 s | 27,05 s | 3 → 3 | 11.333 → 10.455 |
| Fim dos pareceres até o fim do rastro | 0,75 s | 15,90 s | 0 → 1 | 0 → 9.109 |
| Fora do rastro e dentro do processamento | 1,84 s | 2,13 s | — | — |

O servidor da 40J ficou disponível em 117,75 s na v136 e em 129,88 s na v135. O preparo completo até a interface, que já inclui o servidor, passou de 142,33 para 128,20 s. Do início do log da célula até o primeiro retorno decorreram aproximadamente 318,60 s na v135 e 264,65 s na v136, incluindo a operação da interface. Esses tempos de preparação ficam fora do processamento dos nove pedidos.

## 4. Turno 2 · Por que a resposta cadastral foi retida

A pergunta pedia apenas o dado e a fonte. A v135 usou uma consulta à API, três chamadas aos modelos e uma delegação. A v136 usou API e CSV, oito chamadas aos modelos e cinco delegações. O tempo aumentou 19,73 s.

1. O retorno da API e o trecho do CSV indicam 0,50% para cada plano. Os horários de envio exibidos pelas duas fontes diferem em três horas. A concordância dos percentuais é verificável sem presumir que os horários representam o mesmo instante.
2. A ferramenta do CSV devolveu um quadro combinado. O vínculo registrado aponta para a leitura da API do mesmo turno. O texto começa com “API CADPREV” e contém uma segunda seção com o CSV.
3. Na conferência local, [extrato_api](https://github.com/EduardoRamos84/MBA/blob/e097c82b19bbf6008cadcf87006983deed2acc82/M01_D02/v136/conciliacao_131.py#L42-L108) esperava o nome do ente na primeira linha do retorno do CSV. O formato combinado não passou por essa condição. A extração direta ficou indisponível.
4. Os três especialistas concordaram com os valores. A proposta inicial preservou um título que dizia “não consigo confirmar o dado cadastral” ao lado de 0,50% para cada plano. O controle de coerência impediu a publicação e o Supervisor manteve o veto. O auditor externo não foi chamado.

**A correção precisa preservar esse veto.** Para aproveitar a leitura combinada, convém validar o vínculo entre as duas chamadas, separar as seções e conferir ente, exercício, categoria, plano, envio e valores. Se as fontes divergirem, a saída precisa indicar a divergência. Se forem compatíveis, o texto deve usar um rótulo neutro para o campo confirmado.

## 5. Turno 9 · O que os especialistas apuraram e o que o auditor rejeitou

**Proposta interna, retirada antes da entrega.** A proposta comparou os 0,50% dos dois planos com o limite numérico de até 0,5% no trecho recuperado da LC 932/2017, art. 48, p. 18. Explicou que a igualdade numérica é insuficiente para concluir pelo cumprimento do limite. A diferença de descrição entre as bases também é insuficiente para afirmar descumprimento.

O DRAA traz a base do ente relativa às remunerações de contribuição de ativos. O trecho citado considera remunerações, proventos e pensões do exercício financeiro anterior, com cobrança proporcional às receitas dos fundos. Ainda faltavam provas da base realmente usada para a taxa, do período de apuração, da proporcionalidade e da redação vigente. Essa é uma leitura dos documentos guardados pelo agente, sem atualização jurídica independente.

| Item examinado pelo auditor | v135 | v136 | Fundamento na v136 |
| --- | --- | --- | --- |
| Comparar os percentuais | Atendido | Atendido | E5 e E7 mostram valores declarados e limite numérico. |
| Avaliar se os valores bastam | Atendido | Atendido | A proposta afasta a conclusão automática. |
| Conferir base, período e vigência | Atendido | Atendido | E6 e E7 permitem identificar os limites da prova. |
| Citar os trechos examinados | Atendido | Contradito | A ressalva final questiona a correspondência do artigo transcrito em E7. |

**Consenso.** Os pareceres Cadastral, Normativo e Documental Temporal contestaram a mesma hipótese de que os percentuais bastariam. Havia uma passagem normativa elegível, F7. A equipe já concordava. A [dispensa do debate](https://drive.google.com/file/d/1z8FbpcTQIlPU9xj4JM3pBiF58pMlP53l/view) seguiu a regra de exigir posições opostas fundamentadas sobre o mesmo recorte. Nos turnos 1 e 2 não havia documento normativo elegível. O lote teve zero chamadas e zero tokens adicionais de debate. Os pareceres dos especialistas foram contabilizados normalmente.

**Como surgiu a contradição.** Na v135 o auditor apontou duas falhas, a ressalva sobre o dispositivo e uma referência interna F5.3 sem correspondência verificável. Na v136 a proposta identificou a origem do DRAA e o PDF por nome. O novo parecer deixou de apontar a referência F5.3. A outra falha persistiu.

A sexta limitação da proposta inicial veio do especialista Documental Temporal. Ela cita o art. 48 e termina com “Falta prova de cálculo sobre essa base normativa e desse período.” O trecho questiona a aplicação do cálculo. Ao conferir cada limitação separadamente com os registros salvos, somente essa sexta ativou o aviso da função [lacunas_pedido_95](https://github.com/EduardoRamos84/MBA/blob/e097c82b19bbf6008cadcf87006983deed2acc82/M01_D02/v136/supervisao.py#L468-L492). A [conferência do Supervisor](https://github.com/EduardoRamos84/MBA/blob/e097c82b19bbf6008cadcf87006983deed2acc82/M01_D02/v136/componentes/conferencia.py#L443-L459) incorporou uma ressalva adicional à proposta submetida ao auditor.

> Falta confirmar a correspondência do dispositivo citado com a prova disponível.

O artigo constava literalmente em E7. O auditor considerou a ressalva incompatível com o corpo da proposta, emitiu FAIL e o Supervisor reverteu a entrega. A troca de lugar da ressalva não resolveria a contradição. O controle deve distinguir a presença da citação, a vigência da norma e a prova de aplicação do cálculo. Uma correção de conteúdo deve passar por nova auditoria.

| Janela do turno 9 | v135 | v136 | Chamadas aos modelos | Tokens |
| --- | --- | --- | --- | --- |
| Até o primeiro parecer começar | 7,17 s | 7,39 s | 1 → 1 | 4.311 → 4.862 |
| Três pareceres em paralelo | 22,64 s | 20,54 s | 3 → 3 | 11.206 → 11.048 |
| Fim dos pareceres até o fim do rastro | 35,19 s | 19,84 s | 1 → 1 | 7.274 → 6.535 |
| Fora do rastro e dentro do processamento | 1,32 s | 1,34 s | — | — |

A duração da chamada do auditor registrada no parecer passou de 33,55 para 18,44 s. Essa diferença explica cerca de 15,12 dos 17,20 s economizados no turno. Os tokens do auditor caíram de 7.274 para 6.535. As demais chamadas somaram 383 tokens a mais e a economia líquida foi de 346. A melhora de tempo não mudou a entrega.

## 6. Fila, rastreamento e auditoria

As perguntas entraram juntas, com execução em sequência e fila vazia ao final. A coluna de processamento da seção 2 usa o intervalo entre início e fim do pedido. A espera vai do recebimento ao início. As esperas de pedidos diferentes se sobrepõem e não devem ser somadas.

| Turno | Espera v135 → v136 | Envio até retorno v135 → v136 | Chamadas aos modelos | Delegações | LangSmith | SDK v136 no Drive |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0,08 → 0,06 s | 166,30 → 131,77 s | 22 → 22 | 9 → 8 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/e05338a0-e3df-4b7a-8da3-57ebe0ff304a/run/e05338a0-e3df-4b7a-8da3-57ebe0ff304a) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/a7440f8c-270d-480c-be7d-d8397cf3d492/run/a7440f8c-270d-480c-be7d-d8397cf3d492) | [133 registros](https://drive.google.com/file/d/139NGVWF7VewWx27Sog0-qjrnbU5aDS3d/view) |
| 2 | 166,31 → 131,77 s | 178,75 → 163,94 s | 3 → 8 | 1 → 5 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/34995e40-0d2a-489a-a5b4-5ca94d1e497a/run/34995e40-0d2a-489a-a5b4-5ca94d1e497a) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/9e2f61df-3e40-483e-8a5a-fe71a591d0ad/run/9e2f61df-3e40-483e-8a5a-fe71a591d0ad) | [62 registros](https://drive.google.com/file/d/1K2687JTdVslxRrD5V-oZRUNn78Yjf16d/view) |
| 3 | 178,75 → 163,92 s | 191,94 → 172,29 s | 4 → 3 | 5 → 2 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/ae6ab438-a0cb-40b6-8dfa-cfae5cdcd47b/run/ae6ab438-a0cb-40b6-8dfa-cfae5cdcd47b) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/488dad7f-3dfc-4259-846d-7bac6e2a7800/run/488dad7f-3dfc-4259-846d-7bac6e2a7800) | [35 registros](https://drive.google.com/file/d/1bkc57_vx9NhG6RKfzQ-VLcuHyvcNfbVi/view) |
| 4 | 191,93 → 172,27 s | 202,80 → 187,45 s | 1 → 1 | 1 → 1 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/61fd3561-e948-492a-ac53-6eefc42bf985/run/61fd3561-e948-492a-ac53-6eefc42bf985) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/f4e5816e-084d-45d2-b030-f1fa867728fe/run/f4e5816e-084d-45d2-b030-f1fa867728fe) | [27 registros](https://drive.google.com/file/d/1maHKnSadNK-70Yij3gz2XgcsDQTXHSke/view) |
| 5 | 202,78 → 187,47 s | 205,95 → 191,15 s | 1 → 1 | 0 → 0 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/b5670db2-f25b-403d-9ed3-10ba69cf8b98/run/b5670db2-f25b-403d-9ed3-10ba69cf8b98) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/b749d756-f16b-4c39-ac37-d65146b965b5/run/b749d756-f16b-4c39-ac37-d65146b965b5) | [15 registros](https://drive.google.com/file/d/1bxvn4TxSPBZkqIVlFpYUsdlzNYg8tOg1/view) |
| 6 | 205,94 → 191,14 s | 214,85 → 200,98 s | 3 → 3 | 2 → 2 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/e9f7385d-ff4f-4918-bb68-16b2f840c1e4/run/e9f7385d-ff4f-4918-bb68-16b2f840c1e4) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/340f39f4-ffa1-41c7-bd7c-f7e7cb0ab2c6/run/340f39f4-ffa1-41c7-bd7c-f7e7cb0ab2c6) | [35 registros](https://drive.google.com/file/d/1-m1jocUbQQmWWUeqtKhF1Sy1x-mtzFkX/view) |
| 7 | 214,84 → 200,96 s | 245,95 → 243,24 s | 3 → 3 | 2 → 2 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/a60a4fcd-26fd-4fb8-bc3a-5e16c04cb613/run/a60a4fcd-26fd-4fb8-bc3a-5e16c04cb613) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/5deb90e6-342d-4b5d-ba1f-de6fb0c43a58/run/5deb90e6-342d-4b5d-ba1f-de6fb0c43a58) | [39 registros](https://drive.google.com/file/d/1m2fF_djn2BYz1ipzLNxSIKDBja9mRXmL/view) |
| 8 | 245,95 → 243,23 s | 252,94 → 251,27 s | 3 → 3 | 2 → 2 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/a953b8d2-c9e0-4ad3-ac7d-b728e5013a60/run/a953b8d2-c9e0-4ad3-ac7d-b728e5013a60) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/11338b6e-110d-4e69-9678-782772bf05d3/run/11338b6e-110d-4e69-9678-782772bf05d3) | [35 registros](https://drive.google.com/file/d/128EcFXIlgcRJuSzUqGkOsv19xA7akoj-/view) |
| 9 | 252,95 → 251,26 s | 319,26 → 300,38 s | 5 → 5 | 5 → 5 | [v135](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/ab404ba2-ca91-4aa6-a015-199062d9351f/trace/79d680ac-ccbb-413a-aeb7-496aecc719ef/run/79d680ac-ccbb-413a-aeb7-496aecc719ef) · [v136](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/3d31a050-5609-4c86-96e8-bca556801b85/trace/06e3f6c9-e86a-4e1d-b2ab-92c0e08cfd0b/run/06e3f6c9-e86a-4e1d-b2ab-92c0e08cfd0b) | [63 registros](https://drive.google.com/file/d/1Sa3wzVHPjjl7B94IGDR0RwlpdUbwyvWk/view) |

O turno 9 aguardou 251,26 s e processou por 49,11 s. O intervalo do seu próprio envio ao retorno foi de 300,38 s. O lote levou 300,78 s, contado a partir do envio do turno 1. As variações foram calculadas sobre os valores sem arredondamento.

**Origem da conferência.** Usei as nove exportações da 40K com releitura confirmada pelo SDK do LangSmith para cada versão, sem abrir o painel ao vivo. Cruzei os identificadores e a hierarquia das operações, os marcos, a duração e os tokens com os rastros locais. Os 444 registros da v136 e os 434 da v135 coincidiram com os respectivos registros esperados. Não houve erro registrado nos rastros. Isso confirma a consistência do registro técnico. A avaliação do conteúdo depende também do atendimento e do histórico persistido.

Na v136, o envio de textos públicos estava habilitado com filtros. Os turnos 2 e 9 tiveram somente telemetria no lote do LangSmith. As propostas retidas foram examinadas no histórico SQLite da conversa, em leitura local. Na v135, esse filtro atingiu os turnos 1 e 9. A análise local examinou os dados já gravados e as condições de seleção e conferência. Não houve nova geração de resposta, consulta paga nem alteração dos notebooks ou dos registros do projeto.

**Principal e auxiliar.** As saídas da 40K e do auxiliar coincidem quanto ao consenso, às decisões, à ausência de expiração e às delegações. O auxiliar releu a conversa. Seus relatórios não são novas execuções das nove perguntas. O Watchdog registrou 48 operações monitoradas na v136, das quais 33 de especialistas e 15 de ferramentas. O LangSmith registrou 49 chamadas aos modelos. Os conjuntos medidos são diferentes. Não houve repetição por prazo, contingência ou recuperação. As 13 leituras da tabela inicial contam operações de ferramenta de fonte no rastro, sem contar as delegações que as envolveram.

| Decisão de fidelidade | Turnos v135 | Turnos v136 | Efeito na v136 |
| --- | --- | --- | --- |
| PASS | — | 1 | Publicação parcial com as lacunas declaradas. |
| Veto anterior à auditoria | 1 | 2 | Retenção por contradição. Nenhuma chamada ao auditor. |
| Dispensa | 2 a 8 | 3 a 8 | Aprovadas 3, 4, 6 e 8. Parciais 5 e 7. |
| FAIL | 9 | 9 | Supervisor retirou a proposta. |

O auditor GPT-6.1 Terra fez duas chamadas na v136, totalizando 15.644 tokens já incluídos no lote. Contando todos os papéis, o GPT-6 Luna passou de 37 chamadas e 98.340 tokens para 41 e 110.449. O GPT-6.1 Terra manteve oito chamadas e passou de 31.162 para 37.663 tokens.

## 7. Próximas correções sugeridas

1. **Turno 9.** Separar a validação da citação das verificações de cálculo, período, proporcionalidade e vigência. Preservar a retenção quando o artigo realmente faltar ou divergir. Reauditar a resposta completa após qualquer mudança.
2. **Turno 2.** Aceitar o retorno combinado somente quando cada seção estiver vinculada à leitura correta. Impedir que um rótulo de dúvida sobreviva à confirmação do campo. Medir se a pergunta cadastral volta a ser resolvida sem pareceres adicionais.
3. **Turno 1.** Permitir a continuação da pesquisa quando duas ações sobre legislação tiverem o mesmo objeto e escopo compatível. Testar também entes, grupos e exercícios divergentes. Seguir a referência declarada apenas como pista, localizar a regra de custeio e separar a comprovação das alíquotas da comprovação da base. Consolidar limitações equivalentes.
4. **Regressão.** Verificar os dois formatos de leitura desta comparação, o contexto dos turnos 3 a 8 e a manutenção das proteções, da autonomia dos agentes e da P110. Usar perguntas e percentuais históricos somente para avaliação, sem fixar respostas por ente.

## 8. Documentos para conferência

**Principal v136**  
[40J](https://drive.google.com/file/d/1zVQINP-TOCl34jqtGoV845I9xn9sbHF6/view) · [40K](https://drive.google.com/file/d/1r2CHnbTNGJclVCvCp5bCp7sq3Dbho9Vw/view) · [40K.1](https://drive.google.com/file/d/1SCD3Pnkmyyoj-SdbaK1TDdoyq6D9QuAt/view) · [40K.1A](https://drive.google.com/file/d/1criO3R_QMhsyZnbbpE6rZF12YM01lHBF/view) · [40K.1B](https://drive.google.com/file/d/1LLh0F8NSWiiXAeL5ptLcZHeclMFQnT10/view) · [40K.1C](https://drive.google.com/file/d/1vIvnqsuJYQuZELQNfrI9i2L94OVanUd4/view) · [40K.1D](https://drive.google.com/file/d/1_YpUB_0-pSAKqP8yEkXBZn425AjaEk7Z/view) · [40L](https://drive.google.com/file/d/1siSs8xxGm05ftW-8D23i0gL-3M9kxwL_/view)

**Auxiliar v136**  
[40.6D · Consenso](https://drive.google.com/file/d/1z8FbpcTQIlPU9xj4JM3pBiF58pMlP53l/view) · [40.6E · Fidelidade](https://drive.google.com/file/d/1iFk4dn3nZXbLYEDdMqYBzgpENE5s_Y20/view) · [40.6F · Resiliência](https://drive.google.com/file/d/13PeQE0b3cpbSwkBBSZ7JOjHl67jblQSb/view) · [40.6G · Delegações](https://drive.google.com/file/d/1jkUTL54h8v5fr6gvP3Z2LKRBEyygBRG7/view)

**Execução e referência**  
[Fila v136](https://drive.google.com/file/d/19LetAXNvmZ1-fWvCo-WjBomGqbJfoCG6/view) · [Principal v136](https://colab.research.google.com/drive/1A-LXgj2-9Nd69b42eoqMZvwgaER91JVC) · [Auxiliar v136](https://colab.research.google.com/drive/1JgZdXpQwt_l6prYqvFdVeA9z6pzWta-c) · [40J da v135](https://drive.google.com/file/d/1gBsD0VnupdBaS7_wcTCLW25NjJq2FHLG/view) · [40K da v135](https://drive.google.com/file/d/1PMPs-T8-_47_XuH_7xabtGoYIUl3Eok1/view) · [Pareceres da v135](https://drive.google.com/file/d/1Xfb76RoQBXDi6NOVlMXmkucdmBJKz0uW/view)

Análise elaborada com apoio de IA a partir da execução de Eduardo Ramos. Os links exigem as permissões originais. As informações de cadastro, autoridades e legislação refletem os trechos documentados pelo agente nessa execução.
