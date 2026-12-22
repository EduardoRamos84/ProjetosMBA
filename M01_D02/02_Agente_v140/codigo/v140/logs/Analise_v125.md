# Bloco 37 · O que o auditor detectou na v125

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 20/12/2026 · Brasília**

A evidência de **Instruction Fidelity Auditing** foi produzida no **principal**, na 37J da v125 executada por Eduardo. Na conversa `perguntas_v125_37_2`, o primeiro pedido era cadastral. A dispensa do auditor foi adequada, mas o texto entregue negou a confirmação dos próprios valores recuperados no CSV após falha HTTP 500. A segunda pergunta exigia uma conclusão regulatória. O auditor independente revisou a proposta contra a instrução e as provas do turno. Identificou uma de quatro obrigações atendidas, emitiu FAIL e o Supervisor reverteu a proposta. Não houve consenso ponderado nem intervenção humana nesses dois turnos.

A 37K registrou os dois resultados. A 37K.1B e a 37.6E são leitores da trilha persistida. Os relatórios desses dois leitores salvos na v125 apontavam para a conversa de 31 turnos, `perguntas_v125_37_1`. No auxiliar, a 37.3D oferece um exercício controlado.

## Perguntas de controle da conversa curta

1. “No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.”
2. “No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.”

## O que precisa melhorar

| Obrigação do segundo pedido | Resultado registrado | Critério para nova comparação |
|---|---|---|
| Comparar os dois planos | Atendida | Discriminar os dois valores e o limite examinado. |
| Dizer se a igualdade basta | Omitida | Responder diretamente no corpo do texto. |
| Examinar a base, o período e a vigência | Omitida | Identificar no trecho o que foi definido e declarar o que falta verificar. |
| Transcrever os trechos examinados | Omitida | Reproduzir somente passagens efetivamente disponíveis, com dispositivo e fonte. |

O auditor identificou em E7 o art. 48 da LC 932/2017, página 18 do documento consultado. Havia referência às remunerações, proventos e pensões, ao exercício anterior e à proporcionalidade. A conclusão sobre cumprimento não se deduz da igualdade de percentuais. O parecer indica falha de conteúdo, além da apresentação. Esta descrição se limita ao material do turno.

No primeiro turno, as dez chamadas se distribuíram entre roteamento (uma), supervisão (seis) e especialistas (três). O erro observado na consolidação motivou a revisão de `revisar_composto_26` e da síntese anterior. A resposta recuperada deve distinguir os dois planos, cada qual com 0,50% no registro, e preservar fonte, envio e datas.

## Consumo na conversa de dois turnos

| Indicador da 37J | Cadastro · turno 1 | Comparação · turno 2 | Total |
|---|---:|---:|---:|
| Chamadas de modelo | 10 | 5 | 15 |
| Tokens de entrada | 18.599 | 14.083 | 32.682 |
| Tokens de saída | 1.790 | 4.009 | 5.799 |
| Tokens totais | 20.389 | 18.092 | 38.481 |
| Parcela do auditor já incluída | 0 | 4.469 | 4.469 |
| Tempo da resposta em segundos | 48,71 | 47,50 | 96,20 |

Os tempos foram arredondados depois da soma dos valores originais. Na segunda pergunta o GPT-6.1 Terra consumiu 3.187 tokens de entrada e 1.282 de saída em 15,05 s. Representou 24,70% do segundo turno e 11,61% da conversa. O total de tokens já inclui a auditoria. Não se estimou preço sem tarifas verificadas.

[37K da v125 · dois turnos](https://drive.google.com/file/d/1Vis80pBAwIDRC7MBR5UP8ylA6UQ-lnue/view) · [Rastro 1](https://drive.google.com/file/d/1NNZk91GE8jPiSOhkEI9CLqdt_W1JFMFI/view) · [Rastro 2](https://drive.google.com/file/d/1rx0Y3kQn45gIEFuZxqR8dos-sb4pQMmx/view)

## Conversa de 31 turnos

Na conversa de 31 turnos, houve 24 dispensas, três retenções anteriores ao auditor e quatro acionamentos. Desses quatro, um recebeu PASS, dois foram rejeitados por conteúdo e um terminou em falha técnica. Foram consumidos 18.161 tokens pelo auditor nessa conversa. No turno 31, o rastro registra 4.413 tokens de auditoria em 15,70 s, seguidos por ValueError e retenção. A mensagem original não foi conservada no registro disponível. A causa exata permanece indeterminada. A análise utilizou as duas leituras salvas e o rastro individual. Não foi possível transferir o banco integral da conversa de 31 turnos.

[37K.1B da v125](https://drive.google.com/file/d/1BcAbV2Z-byLri070vPvC8K-8V8JAmxeT/view) · [37.6E da v125](https://drive.google.com/file/d/182HNK1XMJusXDMSAN1dU9bF-zBtTzS1V/view) · [Rastro 31](https://drive.google.com/file/d/14yDz1EBfj0YF9MDz34ujr9wRjP5oAbFD/view)

## Alcance

A próxima comparação real deve usar uma conversa nova e somente as duas perguntas de controle, com modelos, fontes, opções e ordem equivalentes. Conferir conteúdo antes de comparar chamadas, tokens e tempo. A diferença entre as amostras de 31 e dois turnos impede inferir melhora por porcentagens agregadas. Não repetir consultas pagas para ler evidências.

[Validação da v126](Validacao_v126.md) · [P110](P110_v126.md)
