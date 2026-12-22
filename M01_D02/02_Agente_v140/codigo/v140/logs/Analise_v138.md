# Agente Previdenciário · análise da v138 em comparação com a v137

**Eduardo Andrade Ramos · M01.D02 · Arquiteturas Multiagentes com LangGraph · 21/12/2026 · Brasília**

## Decisão para a entrega

A v138 recuperou as respostas dos turnos 2 e 3 e voltou a entregar parte da resposta do turno 1. A única retenção foi a do turno 9. O auditor identificou uma contradição real na proposta, criada por uma regra do Supervisor. O defeito foi reproduzido com o registro desta rodada.

Manter a v138 como base e preservar o auditor. Se houver uma última alteração de código, concentrá-la no turno 9. Não há indicação de repetir o lote de 23 perguntas para esclarecer essa falha.

A comparação usa perguntas_v137_40_2 e perguntas_v138_40_1. Os nove textos coincidem literalmente e na mesma ordem. Os estados de entrega são os atribuídos pelo sistema. O exame verifica a relação entre pedido, provas consultadas e resposta, sem atestar a vigência jurídica das normas ou a atualidade de cadastros por consulta independente.

[Fila](https://drive.google.com/file/d/1IBG8_EBPaEx10g9i6fHzA-np8-4JFUKa/view?usp=drivesdk) · [Banco de auditoria](https://drive.google.com/file/d/1QHvIBv2M5YGp28usGB0ZWjvnTx6qvBwh/view?usp=drivesdk) · [Logs do Drive](https://drive.google.com/drive/folders/1_6ycY3PRdA4257g15aA34QF6ub5N5699) · [LangSmith via SDK](https://drive.google.com/drive/folders/1nWO7dOVPE1u2fy-baW0dkG3_d1XkJvvl) · [40K](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-codigo) · [Pareceres](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-fidelidade-codigo)

## 1. Resultado das nove perguntas

| Métrica | v137 | v138 | Diferença | Variação |
| --- | --- | --- | --- | --- |
| Processamento somado (s) | 250,75 | 237,94 | −12,80 | −5,11% |
| Mediana por turno (s) | 15,97 | 11,13 | −4,84 | −30,33% |
| Primeiro envio ao último fim (s) | 251,08 | 238,33 | −12,75 | −5,08% |
| Tokens de entrada | 122.456 | 93.035 | −29.421 | −24,03% |
| Tokens de saída | 17.543 | 14.869 | −2.674 | −15,24% |
| Total de tokens | 139.999 | 107.904 | −32.095 | −22,93% |
| Chamadas a modelos | 50 | 36 | −14 | −28,00% |
| Delegações por AgentTool | 28 | 23 | −5 | −17,86% |
| Consultas dentro das delegações | 14 | 14 | 0 | 0,00% |
| Registros no LangSmith | 449 | 414 | −35 | −7,80% |
| Chamadas ao auditor | 3 | 2 | −1 | −33,33% |
| Tokens do auditor, já incluídos | 19.852 | 12.391 | −7.461 | −37,58% |

| Entrega | v137 · quantidade e turnos | v138 · quantidade e turnos |
| --- | --- | --- |
| Aprovada | 3 · 4, 6 e 8 | 5 · 2, 3, 4, 6 e 8 |
| Parcial | 2 · 5 e 7 | 3 · 1, 5 e 7 |
| Retida | 4 · 1, 2, 3 e 9 | 1 · 9 |

O turno 2 economizou 25.127 tokens, cerca de 78% da economia líquida. O turno 1 passou de 90,33 s a 108,93 s e concentrou 45,78% do processamento da v138. A demora adicional em Piracicaba foi de 18,59 s, calculada antes do arredondamento.

A v138 instalou o ambiente. O servidor ficou disponível em 127,95 s e a preparação até a interface levou 137,66 s. A v137 reutilizou o ambiente no lote de nove e levou 7,66 s antes da interface. Esses períodos ficam fora da comparação de processamento. Uma execução por versão não permite isolar o efeito do código da variação dos serviços.

O tempo de cada pedido vai do início ao fim do processamento, excluindo a espera na fila. O intervalo total vai do primeiro recebimento ao último fim. As diferenças usam os tempos originais antes do arredondamento. As chamadas paralelas se sobrepõem. O consumo soma apenas eventos de modelo, incluindo o auditor uma vez. Não houve estimativa de preço.

## 2. Desempenho por turno

| Turno | Assunto | Entrega v137 → v138 | Tempo (s) | Variação | Tokens | Variação |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Patronal em Piracicaba | retida → parcial | 90,33 → 108,93 | +20,58% | 50.649 → 44.850 | −11,45% |
| 2 | Taxa do DF | retida → aprovada | 37,50 → 9,13 | −75,65% | 28.415 → 3.288 | −88,43% |
| 3 | Regime de Piracicaba | retida → aprovada | 13,99 → 8,38 | −40,08% | 7.759 → 6.992 | −9,89% |
| 4 | Chefia do DF | aprovada → aprovada | 15,97 → 16,62 | +4,08% | 2.678 → 2.908 | +8,59% |
| 5 | Ente ambíguo | parcial → parcial | 3,28 → 3,78 | +15,49% | 2.805 → 3.039 | +8,34% |
| 6 | Segregação de massa | aprovada → aprovada | 7,53 → 11,13 | +47,85% | 6.991 → 6.796 | −2,79% |
| 7 | Norma da segregação | parcial → parcial | 23,86 → 28,12 | +17,87% | 9.890 → 10.212 | +3,26% |
| 8 | Retomada da taxa | aprovada → aprovada | 7,48 → 7,75 | +3,68% | 7.903 → 8.164 | +3,30% |
| 9 | DRAA e art. 48 | retida → retida | 50,82 → 44,09 | −13,23% | 22.909 → 21.655 | −5,47% |

| Turno | Modelos¹ | Delegações | Consultas | Auditor v138 | Espera na fila v138 (s) | LangSmith |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 18 → 16 | 5 → 8 | 3 → 6 | PASS | 0,08 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/72476775-dad4-4cf0-ac94-0b6172cb3a5b/run/72476775-dad4-4cf0-ac94-0b6172cb3a5b) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/0d25e88d-1473-449e-bf4b-e017a3543930/run/0d25e88d-1473-449e-bf4b-e017a3543930) |
| 2 | 12 → 1 | 6 → 1 | 3 → 1 | dispensada | 109,00 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/9e14054c-7035-4d2e-854d-f87a0afe15f8/run/9e14054c-7035-4d2e-854d-f87a0afe15f8) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/22ea4fc3-bbbd-4ce6-8996-44fa925f0997/run/22ea4fc3-bbbd-4ce6-8996-44fa925f0997) |
| 3 | 4 → 3 | 5 → 2 | 2 → 1 | dispensada | 118,09 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/7ce7fb29-412c-403f-9ded-70b32078619c/run/7ce7fb29-412c-403f-9ded-70b32078619c) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/d0814386-3fba-4a57-9447-c729b6d0f869/run/d0814386-3fba-4a57-9447-c729b6d0f869) |
| 4 | 1 → 1 | 1 → 1 | 1 → 1 | dispensada | 126,44 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/dba9471a-5267-4ab5-ae67-893e79d09901/run/dba9471a-5267-4ab5-ae67-893e79d09901) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/809f1dc5-9be2-4966-b214-1c2d9dbd8881/run/809f1dc5-9be2-4966-b214-1c2d9dbd8881) |
| 5 | 1 → 1 | 0 → 0 | 0 → 0 | dispensada | 143,09 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/b160e0c6-6105-4136-a4f7-f0a65178e730/run/b160e0c6-6105-4136-a4f7-f0a65178e730) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/dd2f6198-a176-46ab-8c24-a3d5de54c0ed/run/dd2f6198-a176-46ab-8c24-a3d5de54c0ed) |
| 6 | 3 → 3 | 2 → 2 | 1 → 1 | dispensada | 146,84 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/487ccec5-848d-4f16-8bbe-ed6ab260933f/run/487ccec5-848d-4f16-8bbe-ed6ab260933f) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/1a94d71b-5f22-4e2e-848b-030bb95e9036/run/1a94d71b-5f22-4e2e-848b-030bb95e9036) |
| 7 | 3 → 3 | 2 → 2 | 1 → 1 | dispensada | 157,95 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/ad7af4ef-450f-4bbd-9dda-312fec980b56/run/ad7af4ef-450f-4bbd-9dda-312fec980b56) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/26250a39-81a6-4b98-9045-9f275fbf098f/run/26250a39-81a6-4b98-9045-9f275fbf098f) |
| 8 | 3 → 3 | 2 → 2 | 1 → 1 | dispensada | 186,03 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/7cc19a4d-3cbf-46d6-b4b9-38b195a87095/run/7cc19a4d-3cbf-46d6-b4b9-38b195a87095) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/83cb4930-243d-4675-abda-eecc38a0bf58/run/83cb4930-243d-4675-abda-eecc38a0bf58) |
| 9 | 5 → 5 | 5 → 5 | 2 → 2 | FAIL | 193,79 | [Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/a67b06fe-ff10-4c1f-bd05-0efa08644bd5/run/a67b06fe-ff10-4c1f-bd05-0efa08644bd5) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/424b4ba8-0971-4d1a-bdd8-04a25930bfd8/run/424b4ba8-0971-4d1a-bdd8-04a25930bfd8) |

¹ A coluna Modelos conta chamadas. Para chamadas, delegações e consultas, as setas indicam v137 → v138. A espera antes do processamento reflete a fila das nove perguntas.

## 3. Diagnóstico dos turnos prioritários

### 9 · A última ressalva contradiz uma citação comprovada

O agente informou ao usuário que retirou a proposta. A proposta interna comparou os dois planos, separou a coincidência numérica da comprovação do limite, examinou a base, o período e as lacunas de vigência e citou o trecho localizado. O auditor classificou os quatro itens como atendidos. O FAIL veio da exigência transversal de coerência entre as ressalvas e a prova.

Os três especialistas consultaram F4 e contestaram a hipótese de que os percentuais isolados comprovavam o cumprimento do limite. O painel registrou cooperação, dispensa de debate e zero chamadas de consenso. A fonte F4 e a evidência E4 do auditor contêm os mesmos 355 caracteres do trecho da página 18 reproduzido na proposta.

A função lacunas_pedido_95 acrescentou uma dúvida sobre a correspondência do dispositivo com a prova. O texto do artigo estava presente. A incerteza se referia a quais valores e a qual período haviam sido efetivamente usados. O Supervisor reverteu a proposta após o FAIL. A retenção comprova a atuação do controle e deixou a pergunta sem resposta útil.

Na reprodução local, cada uma das nove ressalvas anteriores ao alerta final foi passada separadamente à mesma função. A 7ª e a 8ª geraram o aviso indevido. Reunidas sem essas duas, as outras sete deixaram de acionar o aviso. Uma negativa explícita de localização do artigo continuou a acionar a proteção. Foi uma verificação de diagnóstico. Nenhuma ressalva foi retirada do agente.

| Verificação isolada | Conteúdo da ressalva | Efeito observado |
| --- | --- | --- |
| 7ª · base de cálculo | O cadastro não comprova a base legal aplicada. | Acionou alerta de citação |
| 8ª · período | O período de apuração permanece sem prova. | Acionou o mesmo alerta |
| Outras sete | Conjunto sem a 7ª, a 8ª e o alerta posterior. | Nenhum alerta desse tipo |
| Controle | Negativa explícita de localização do artigo. | Alerta mantido |

Classificar o objeto da dúvida antes de gerar o alerta. Exigir prova independente do dispositivo, da origem e do texto. Preservar limites sobre cálculo, período e vigência quando a citação estiver confirmada. Conservar o veto diante de ausência, divergência ou truncamento da citação. Aplicar a regra de forma geral, sem fixar ente ou artigo.

Reproduzir o turno 9 das duas versões. Exigir que a transcrição comprovada conviva com as ressalvas legítimas e que uma prova ausente ou diferente resulte em veto. Só uma nova execução com auditor pode demonstrar se haverá PASS ao vivo.

[Turno 9 da v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/424b4ba8-0971-4d1a-bdd8-04a25930bfd8/run/424b4ba8-0971-4d1a-bdd8-04a25930bfd8) · [Regra de lacunas](https://github.com/EduardoRamos84/MBA/blob/43dae19077bedd79504a2aea66d55213e64e96c4/M01_D02/v138/supervisao.py#L468-L491) · [Ressalva de cálculo](https://github.com/EduardoRamos84/MBA/blob/43dae19077bedd79504a2aea66d55213e64e96c4/M01_D02/v138/provas_138.py#L10-L28) · [Reprodução da v137](https://github.com/EduardoRamos84/MBA/blob/43dae19077bedd79504a2aea66d55213e64e96c4/M01_D02/v138/validacao/reproduzir_138.py#L44-L57)

### 2 · O dado cadastral voltou a ser entregue

A consulta solicitava somente o dado cadastral e a fonte. A v138 informou 0,50% por plano e atribuiu o dado à API CADPREV. Usou uma chamada de modelo, uma delegação e uma consulta à API. A v137 tinha feito 12 chamadas a modelos e seis delegações antes da retenção local. O tempo caiu 75,65% e os tokens caíram 88,43%.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/9e14054c-7035-4d2e-854d-f87a0afe15f8/run/9e14054c-7035-4d2e-854d-f87a0afe15f8) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/22ea4fc3-bbbd-4ce6-8996-44fa925f0997/run/22ea4fc3-bbbd-4ce6-8996-44fa925f0997)

### 1 · Resposta parcial publicável sobre Piracicaba

A resposta identificou o RPPS de Piracicaba e informou, em cada plano, 22,00% declarados, compostos por 19,70% do ente e 2,30% de taxa. Localizou o art. 5º da LC 219/2008, página 2. O agente explicou por que a coincidência numérica não resolve a comparabilidade das bases, o tratamento da taxa e a vigência em 2026.

O auditor considerou três itens atendidos e uma lacuna declarada. O PASS permitiu publicar com estado parcial. Houve três abstenções dos especialistas. As seis ressalvas finais repetem pontos sobre vigência e taxa. Vale consolidar a redação depois, preservando todas as limitações.

A maior demora precedeu os pareceres. Essa janela passou de 46,04 s a 67,56 s. As consultas internas passaram de três a seis, incluindo busca em documento e na Web. A fase paralela passou de 17,03 s a 27,02 s. O intervalo final caiu de 24,37 s a 12,48 s com uma chamada ao auditor em vez de duas.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/72476775-dad4-4cf0-ac94-0b6172cb3a5b/run/72476775-dad4-4cf0-ac94-0b6172cb3a5b) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/0d25e88d-1473-449e-bf4b-e017a3543930/run/0d25e88d-1473-449e-bf4b-e017a3543930)

### 3 · Regime de Piracicaba recuperado

A síntese voltou a responder diretamente sobre Piracicaba, usou o cadastro e informou o histórico do regime. O turno passou de retido para aprovado, com duas delegações em vez de cinco. O auditor externo foi dispensado, conforme o caráter informativo.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/7ce7fb29-412c-403f-9ded-70b32078619c/run/7ce7fb29-412c-403f-9ded-70b32078619c) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/d0814386-3fba-4a57-9447-c729b6d0f869/run/d0814386-3fba-4a57-9447-c729b6d0f869)

## 4. Demais respostas

**4 · Chefia do DF**  
O agente corrigiu a premissa de prefeito e informou o cargo registrado na fonte consultada. Usou um cadastro oficial de outro estado. Uma fonte direta do DF reforçaria a procedência. A saída se repetiu.

**5 · Ente ambíguo**  
O agente pediu a escolha entre Piracicaba e o DF. Com os dois entes no histórico, a pergunta não identificava com segurança a jurisdição. A solicitação de esclarecimento foi adequada.

**6 · Segregação de massa**  
Recuperou o DF e o campo do DRAA civil em CSV. A resposta trouxe o estado cadastral e a data de referência. Ficaria mais direta com uma conclusão curta antes do texto literal do campo.

**7 · Norma da segregação**  
Vinculou o cadastro à LC 769/2008 e ao art. 73, página 24. O trecho descreve as formas de financiamento. O próprio agente registrou limite sobre a vigência. Continua parcial e merece cautela ao caracterizar o dispositivo como fundamento integral da segregação.

**8 · Retomada da taxa**  
Manteve o contexto do DF, informou os dois planos e esclareceu o uso de uma cópia local de origem API. A taxa foi a mesma do turno 2. A data de verificação mudou entre as rodadas.

## 5. Auditor, colaboração e consumo

O auditor externo emitiu um PASS no turno 1 e um FAIL no 9. Nos demais houve dispensa. Na v137 ocorreram três FAIL, dois no turno 1 e um no 9. A v138 usou 6.921 e 5.470 tokens no auditor, totalizando 12.391, já contados nos 107.904 tokens do lote.

| Turno | Janela | Segundos | Chamadas | Tokens |
| --- | --- | --- | --- | --- |
| 9 | Antes dos pareceres | 7,55 → 8,68 | 1 → 1 | 4.160 → 5.117 |
| 9 | Pareceres em paralelo | 19,33 → 15,51 | 3 → 3 | 11.627 → 11.068 |
| 9 | Após os pareceres | 22,45 → 18,60 | 1 → 1 | 7.122 → 5.470 |
| 2 | Sem pareceres na v138 | 7,89 | 1 | 3.288 |
| 1 | Antes dos pareceres | 46,04 → 67,56 | 12 → 12 | 26.900 → 23.477 |
| 1 | Pareceres em paralelo | 17,03 → 27,02 | 3 → 3 | 8.419 → 14.452 |
| 1 | Após os pareceres | 24,37 → 12,48 | 3 → 1 | 15.330 → 6.921 |
| 3 | Sem pareceres na v138 | 7,09 | 3 | 6.992 |

Nos turnos 1 e 9, as setas seguem da v137 para a v138. Nos turnos 2 e 3, a v138 dispensou a etapa paralela. Nessas duas linhas aparece a duração da raiz da v138. Os tempos do rastro são internos ao processamento medido pela fila.

## 6. Principal, auxiliar e LangSmith

Conferência dos arquivos de releitura do LangSmith pelo SDK salvos no Drive. Os nove rastros da v138 têm 405 operações e nove raízes. Os 414 identificadores conferem, assim como os marcos, as contagens de modelo e os tokens de entrada e saída. Foram conferidos também os 449 registros da v137. A verificação usou as exportações gravadas pelo projeto, sem uma nova consulta ao painel ao vivo.

As nove exportações da v138 registram o nome da conversa e o vínculo da execução. Oito indicam envio de textos públicos filtrados. No turno 9 consta apenas telemetria. A análise da proposta retida usa o registro local. A fila fechou livre, sem pendência. A 40K.1C não registra prazo esgotado.

As saídas de consenso, fidelidade, prazos e delegações coincidem entre o principal e o auxiliar, descontados os títulos. Os respectivos arquivos de log também conferem. A 41B do principal releu o turno 1 da v137 em seis etapas. Na 41.1 do auxiliar, os quatro cenários simulados coincidiram entre LangGraph e LangChain LCEL.

| Verificação | Principal | Auxiliar | Resultado da v138 |
| --- | --- | --- | --- |
| Consenso | [40K.1A](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-consenso-codigo) | [40.6D](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab40-trilha-codigo) | Dois turnos com cooperação, nenhum debate |
| Fidelidade | [40K.1B](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-fidelidade-codigo) | [40.6E](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab40-fidelidade-codigo) | Um PASS, um FAIL, sete dispensas |
| Prazos | [40K.1C](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-prazos-codigo) | [40.6F](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab40-prazos-codigo) | Nove monitorados, sem prazo esgotado |
| Delegações | [40K.1D](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-delegacoes-codigo) | [40.6G](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab40-delegacoes-codigo) | 23 delegações confirmadas |

Na saída salva às 19h45, a 41.2 combinou v137 com perguntas_v138_40_1. O aviso de extrato ausente foi reproduzido. Com v138, a mesma conversa e turno 1, a leitura encontrou os nove registros e os dois frameworks percorreram as mesmas seis etapas. A combinação v137 com perguntas_v137_40_2 também passou. A correção foi verificada em cópias locais.

Na 41.2, usar VERSAO_AUX_41 = "v138", CONVERSA_AUX_41 = "perguntas_v138_40_1" e TURNO_AUX_41 = 1. Na sessão inicializada basta executar essa célula para gravar a saída no Colab. A leitura local não consome chamadas de modelo.

[41B principal](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b41b-codigo) · [41.1 auxiliar](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab41-1-codigo) · [41.2 auxiliar](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab41-2-codigo) · [Saída da 41.2](https://drive.google.com/file/d/1JqiovU1Iyxl4Vm1YzbHebCENhJPLY5ox/view?usp=drivesdk) · [Seleção da leitura](https://github.com/EduardoRamos84/MBA/blob/43dae19077bedd79504a2aea66d55213e64e96c4/M01_D02/v138/ligacao_41.py#L39-L75)

## 7. Perguntas e respostas públicas da v138

Abaixo estão os textos da chave de resposta final da auditoria local. As observações e a lista completa de fontes ficam em campos separados. As respostas reproduzem o que o agente entregou. As propostas vetadas permanecem fora desta transcrição.

### Turno 1 · parcial · Patronal em Piracicaba

**Identifique o regime previdenciário de Piracicaba, consulte a contribuição patronal declarada em 2026, localize a legislação correspondente e verifique se existe divergência.**

> Regime previdenciário · O regime de Piracicaba/SP é RPPS.
> RPPS desde 13/10/1967, sem data final cadastrada.
> Contribuição patronal declarada · API CADPREV · DRAA 2026
> Plano Previdenciário · 2026 · contribuição patronal total declarada de 22,00% (19,70% do ente e 2,30% de taxa de administração).
> Plano Financeiro · 2026 · contribuição patronal total declarada de 22,00% (19,70% do ente e 2,30% de taxa de administração).
> Referência da base do ente no cadastro · Lei Complementar 219/2008, art. 5.
> Dispositivo localizado · PDF [Piracicaba/SP] Lei complementar 219/2008, art. 5, p. 2
> «Art. 5º A contribuição do Município de Piracicaba, para o custeio do regime de previdência de que trata a presente Lei Complementar será o dobro da contribuição dos servidores públicos ativos, inativos e seus respectivos pensionistas.»
> Alíquotas declaradas · Plano Previdenciário e Financeiro · Segurados Ativos: 11,00% · Aposentados e Pensionistas: 11,00%
> O dispositivo usa o dobro da contribuição dos segurados. O total patronal declarado inclui a taxa de administração. A comparação exige conferir quais componentes e bases são equivalentes para cada grupo.
> Divergência · Não é possível confirmar nem afastar divergência com estas provas. Falta confirmar as bases e os componentes comparáveis e a vigência da redação em 2026.

**Limitações registradas**

- Não há prova da vigência da Lei Complementar nº 219/2008 em 2026; a data de 03/07/2008 é a data da norma declarada no cadastro, não confirmação de vigência.
- Não há prova suficiente para determinar se a taxa de administração de 2,30% integra a contribuição municipal sujeita ao dobro previsto no art. 5º.
- Confirmar a vigência, eventuais alterações e a aplicabilidade do art. 5º da Lei Complementar nº 219/2008 em 2026.
- Confirmar se os 2,30% de taxa de administração integram a contribuição municipal usada no cálculo do dobro previsto no art. 5º.
- Vigência da Lei Complementar nº 219/2008 em 2026 não comprovada; o trecho do art. 5º não informa vigência.
- A divergência entre a declaração de 2026 e a legislação aplicável não pode ser confirmada: falta prova da vigência em 2026 e de como a Taxa de Administração se relaciona com o dobro previsto no art. 5º.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/72476775-dad4-4cf0-ac94-0b6172cb3a5b/run/72476775-dad4-4cf0-ac94-0b6172cb3a5b) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/0d25e88d-1473-449e-bf4b-e017a3543930/run/0d25e88d-1473-449e-bf4b-e017a3543930)

### Turno 2 · aprovada · Taxa do DF

**No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.**

> Distrito Federal/DF · DRAA 2026 · Taxa de administração declarada
> Plano Financeiro · 0,50%
> Plano Previdenciário · 0,50%
> Fonte · API CADPREV

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/9e14054c-7035-4d2e-854d-f87a0afe15f8/run/9e14054c-7035-4d2e-854d-f87a0afe15f8) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/22ea4fc3-bbbd-4ce6-8996-44fa925f0997/run/22ea4fc3-bbbd-4ce6-8996-44fa925f0997)

### Turno 3 · aprovada · Regime de Piracicaba

**Qual é o regime previdenciário de Piracicaba/SP?**

> Piracicaba/SP · RPPS
> O regime de Piracicaba/SP é RPPS.
> Fonte · CADPREV · API em 21/12/2026
> RPPS desde 13/10/1967, sem data final cadastrada.
> Fonte consultada: API CADPREV (RPPS_REGIME_PREVIDENCIARIO).
> Data de atualização da API CADPREV: não informada pelo recurso.
> Data da consulta: 21/12/2026.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/7ce7fb29-412c-403f-9ded-70b32078619c/run/7ce7fb29-412c-403f-9ded-70b32078619c) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/d0814386-3fba-4a57-9447-c729b6d0f869/run/d0814386-3fba-4a57-9447-c729b6d0f869)

### Turno 4 · aprovada · Chefia do DF

**Quem é o prefeito do DF?**

> Distrito Federal/DF · Governadora · Celina Leão Hizim Ferreira. Na edição de 21/12/2026 · consulta em 21/12/2026. A pergunta menciona “prefeito”. A fonte identifica a chefia do Executivo como governadora.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/dba9471a-5267-4ab5-ae67-893e79d09901/run/dba9471a-5267-4ab5-ae67-893e79d09901) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/809f1dc5-9be2-4966-b214-1c2d9dbd8881/run/809f1dc5-9be2-4966-b214-1c2d9dbd8881)

### Turno 5 · parcial · Ente ambíguo

**Qual a norma vigente que determina esse regime previdenciário?**

> A qual ente a pergunta se refere? Piracicaba/SP ou Distrito Federal/DF?

**Limitações registradas**

- Atendimento informativo por IA. Sem decisão administrativa.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/b160e0c6-6105-4136-a4f7-f0a65178e730/run/b160e0c6-6105-4136-a4f7-f0a65178e730) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/dd2f6198-a176-46ab-8c24-a3d5de54c0ed/run/dd2f6198-a176-46ab-8c24-a3d5de54c0ed)

### Turno 6 · aprovada · Segregação de massa

**O DF tem segregação de massa?**

> Distrito Federal/DF — DRAA 2026, segregação de massa civil. Campo declarado · «Instituida neste Exercicio ou Mantida».
> Referência do acervo CSV: 06/11/2026. Data da consulta: 21/12/2026.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/487ccec5-848d-4f16-8bbe-ed6ab260933f/run/487ccec5-848d-4f16-8bbe-ed6ab260933f) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/1a94d71b-5f22-4e2e-848b-030bb95e9036/run/1a94d71b-5f22-4e2e-848b-030bb95e9036)

### Turno 7 · parcial · Norma da segregação

**Qual norma trata dessa questão?**

> DRAA 2026 · Distrito Federal/DF · segregação de massa civil. Campo declarado · «Instituida neste Exercicio ou Mantida».
> Referência declarada no CADPREV — Lei Complementar nº 769, de 30/06/2008, Art. 73.
>
> Dispositivo consultado no PDF
> Art. 73. O RPPS/DF será financiado mediante o regime financeiro de repartição simples de reservas matemáticas e regime capitalizado, com a gestão de um fundo de natureza financeira e um fundo de natureza previdenciária, para cobertura de benefícios previdenciários.

**Limitações registradas**

- O texto recuperado pode conter alterações. A vigência na data do exercício requer conferência.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/ad7af4ef-450f-4bbd-9dda-312fec980b56/run/ad7af4ef-450f-4bbd-9dda-312fec980b56) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/26250a39-81a6-4b98-9045-9f275fbf098f/run/26250a39-81a6-4b98-9045-9f275fbf098f)

### Turno 8 · aprovada · Retomada da taxa

**Qual o valor da alíquota da taxa de administração?**

> Distrito Federal/DF · DRAA civil 2026 · API CADPREV.
> Taxa de Administração · plano Previdenciário · 0,50%
> Taxa de Administração · plano Financeiro · 0,50%
> Envio selecionado: 2026-03-31T12:52:48.003000.
> Fonte consultada: SQLite local — origem API CADPREV.
> Data de atualização da API CADPREV: não informada pelo recurso.
> Base CSV CADPREV — data de referência do acervo local: 06/11/2026.
> Data da consulta: 21/12/2026.
> Última verificação completa: 2026-12-21T22:40:56.081600+00:00.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/7cc19a4d-3cbf-46d6-b4b9-38b195a87095/run/7cc19a4d-3cbf-46d6-b4b9-38b195a87095) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/83cb4930-243d-4675-abda-eecc38a0bf58/run/83cb4930-243d-4675-abda-eecc38a0bf58)

### Turno 9 · retida · DRAA e art. 48

**No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.**

> A proposta foi retirada antes da publicação. Não foi possível confirmar sua fidelidade ao pedido.

**Limitações registradas**

- A conclusão permanece sem validação. Consulte a trilha de auditoria deste turno.

[Rastro v137](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/638d4fff-3f1f-4a8f-9c60-d7486564684d/trace/a67b06fe-ff10-4c1f-bd05-0efa08644bd5/run/a67b06fe-ff10-4c1f-bd05-0efa08644bd5) · [Rastro v138](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/44d31e40-244b-4e09-9801-902843c40ff5/trace/424b4ba8-0971-4d1a-bdd8-04a25930bfd8/run/424b4ba8-0971-4d1a-bdd8-04a25930bfd8)

## Fontes de execução e limites

[Fila](https://drive.google.com/file/d/1IBG8_EBPaEx10g9i6fHzA-np8-4JFUKa/view?usp=drivesdk) · [Banco de auditoria](https://drive.google.com/file/d/1QHvIBv2M5YGp28usGB0ZWjvnTx6qvBwh/view?usp=drivesdk) · [Logs do Drive](https://drive.google.com/drive/folders/1_6ycY3PRdA4257g15aA34QF6ub5N5699) · [LangSmith via SDK](https://drive.google.com/drive/folders/1nWO7dOVPE1u2fy-baW0dkG3_d1XkJvvl) · [40K](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-codigo) · [Pareceres](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-fidelidade-codigo)

[41B principal](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b41b-codigo) · [41.1 auxiliar](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab41-1-codigo) · [41.2 auxiliar](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab41-2-codigo) · [Saída da 41.2](https://drive.google.com/file/d/1JqiovU1Iyxl4Vm1YzbHebCENhJPLY5ox/view?usp=drivesdk) · [Seleção da leitura](https://github.com/EduardoRamos84/MBA/blob/43dae19077bedd79504a2aea66d55213e64e96c4/M01_D02/v138/ligacao_41.py#L39-L75)

Conferência elaborada com apoio de IA. As execuções reais são do aluno. A leitura e os ensaios adicionais foram locais, sem novas chamadas pagas. Nenhum notebook ou registro oficial foi editado. Os links de trabalho podem exigir acesso autorizado.
