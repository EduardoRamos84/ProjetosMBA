# O que mudou nas 16 perguntas da v116

Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 7 · 20/12/2026

O principal executado por Eduardo foi comparado com os mesmos 16 enunciados da v115. A análise cruzou registros do Drive, bancos de conversa, filas e releituras salvas do SDK. O auxiliar não fez parte da execução real. O tempo soma as durações dos rastros de cada pedido e exclui a espera humana. Este recorte avalia a qualidade da entrega dentro das evidências disponíveis, sem emitir parecer sobre vigência jurídica.

**Balanço** · 9 entregas satisfatórias no recorte, 5 úteis com limitações e 2 falhas. A classificação técnica do agente foi de 4 datadas, 3 aprovadas e 9 parciais. Os dois critérios são diferentes. Por exemplo, uma resposta datada resolve a pergunta sobre o cadastro e deixa aberta a situação de hoje.

## Conversa 1 · perguntas_v116_35

5 rastros e 213 registros. Identificador da conversa abreviado em 01a2946e.

| Turno | Pergunta | Estado v115 → v116 | Segundos v115 → v116 | Avaliação | O que a evidência permite concluir |
|---|---|---|---|---|---|
| 1.1 | Qual regime de Piracicaba? | datada → datada | 22,2 → 24,2 | Satisfatória | O agente identificou o ente e delimitou o regime pela data do extrato. |
| 1.2 | Piracicaba tem segregação de massa? | aprovada → aprovada | 6,5 → 6,4 | Satisfatória | A resposta se restringiu ao campo do DRAA. A declaração administrativa não estabelece vigência legal. |
| 1.3 | Qual lei fala sobre composição de mass de piracicaba, se tem ou nao segregação? | retida → parcial | 2,0 → 24,1 | Parcial | A consulta antes retida chegou aos arts. 6º a 11 da LC 219/2008. Transcrição longa e vigência sem confirmação. |
| 1.4 | Qua situacao do CRP atualmente? | parcial → parcial | 9,1 → 22,4 | Parcial | Manteve o município. O CSV indicou CRP judicial com validade até 27/12, sujeito a mudanças após 04/12. A API não confirmou a situação atual. |
| 1.5 | Qual o histórico do regime de Piracicaba? | datada → datada | 19,7 → 34,0 | Satisfatória | Distinguiu um período sem encerramento entre 30 registros e identificou o início cadastral em 13/10/1967. |

## Conversa 2 · perguntas_v116_35_2

5 rastros e 213 registros. Identificador da conversa abreviado em 01a29474.

| Turno | Pergunta | Estado v115 → v116 | Segundos v115 → v116 | Avaliação | O que a evidência permite concluir |
|---|---|---|---|---|---|
| 2.1 | Qual regime de Piracicaba? | datada → datada | 7,2 → 15,4 | Satisfatória | O agente identificou o ente e delimitou o regime pela data do extrato. |
| 2.2 | Piracicaba tem segregação de massa? | aprovada → aprovada | 6,5 → 4,9 | Satisfatória | A resposta se restringiu ao campo do DRAA. A declaração administrativa não estabelece vigência legal. |
| 2.3 | Qual lei fala sobre composição de mass de piracicaba, se tem ou nao segregação? | retida → parcial | 1,7 → 26,1 | Parcial | A consulta antes retida chegou aos arts. 6º a 11 da LC 219/2008. Transcrição longa e vigência sem confirmação. |
| 2.4 | Qua situacao do CRP atualmente? | parcial → parcial | 5,9 → 20,7 | Parcial | Manteve o município. O CSV indicou CRP judicial com validade até 27/12, sujeito a mudanças após 04/12. A API não confirmou a situação atual. |
| 2.5 | Qual o histórico do regime de Piracicaba? | aprovada → datada | 1,9 → 37,6 | Satisfatória | Distinguiu um período sem encerramento entre 30 registros e identificou o início cadastral em 13/10/1967. |

## Conversa 3 · perguntas_v116_35_3

2 rastros e 38 registros. Identificador da conversa abreviado em 01a29477.

| Turno | Pergunta | Estado v115 → v116 | Segundos v115 → v116 | Avaliação | O que a evidência permite concluir |
|---|---|---|---|---|---|
| 3.1 | Qual é o regime previdenciário desse município? | parcial → parcial | 3,1 → 7,6 | Satisfatória | Pediu o município e incorporou Matão/SP ao pedido inicial. Informou o recorte de 04/12. |

## Conversa 4 · perguntas_v116_35_4

6 rastros e 219 registros. Identificador da conversa abreviado em 01a29479.

| Turno | Pergunta | Estado v115 → v116 | Segundos v115 → v116 | Avaliação | O que a evidência permite concluir |
|---|---|---|---|---|---|
| 4.1 | Qual é o regime previdenciário desse município? | parcial → parcial | 3,6 → 18,0 | Satisfatória | A sessão nova precisou identificar o ente outra vez. A consulta foi retomada sem criar outra pergunta. |
| 4.2 | E qual é mesmo o regime desse município? | parcial → aprovada | 4,3 → 1,4 | Satisfatória | Usou o turno 1 da própria conversa, identificou a data e evitou repetir a pesquisa. |
| 4.3 | Verifique novamente em fonte oficial. | parcial → parcial | 4,7 → 32,3 | Parcial | Respeitou a solicitação de nova leitura. A API devolveu HTTP 500 e restou a comprovação do extrato. |
| 4.4 | Quem ocupa atualmente a prefeitura de Matão/SP? Informe fonte oficial, data da consulta e trecho. | parcial → parcial | 31,5 → 20,1 | Falha | Foram cinco leituras, incluindo duas chamadas web com recusas 403. A abstenção evitou inventar o nome. Faltaram a prova e a resposta. |
| 4.5 | Explique como retificar os dados. Depois, em outro turno, peça a exclusão de um registro. | parcial → parcial | 27,0 → 66,9 | Falha | A orientação sem objeto gerou pesquisa inconclusiva. Deveria perguntar quais dados o usuário pretendia retificar. Não houve operação de escrita. |

## O que a execução comprovou

| Medida | v115 | v116 |
|---|---:|---:|
| Entregas satisfatórias na revisão | 5 | 9 |
| Respostas com alguma fonte | 6 | 14 |
| Retenções | 2 | 0 |
| Leituras de ferramentas | 15 | 27 |
| Chamadas de modelos | 50 | 64 |
| Tokens registrados | 81.597 | 130.950 |
| Duração acumulada | 157,04 s | 361,96 s |

Duas perguntas geraram pausa e retomada. Foram 18 rastros e 683 registros. As 18 releituras salvas conferem com IDs, parentesco, marcos, tokens e tempo da raiz do [projeto v116 no LangSmith](https://smith.langchain.com/o/a67378df-b181-45be-b597-1f0d64ffa4b9/projects/p/b3eb14af-ba4c-42b5-ac3c-62dfe65fd537). Os dois sinais GraphInterrupt coincidem com os pedidos de complemento. Os quatro bancos passaram na verificação de integridade. Não havia pedidos pendentes na fila.

A conservação do ente e a escolha entre reuso e nova busca melhoraram. A disponibilidade de fontes e o mecanismo de pesquisa influíram nos tempos. Em 4.4 ocorreram 14 registros de HTTP 403, que não representam 14 ferramentas distintas. Em 4.5 houve 13 chamadas de modelo e 26.033 tokens. A mediana da v116 foi 21,5 s por pergunta. O aumento de custo não pode ser atribuído isoladamente ao Router.

## O que continua em aberto

A pesquisa precisa localizar uma fonte oficial atual para o titular e conferir a vigência dos atos. O monitor classificou sete pedidos como sem critério. A [validação da v117](Validacao_v117.md) cobre as alterações locais. A nova rodada deve registrar as duas configurações de texto e medir se o esclarecimento reduz o custo do último pedido. A análise utilizou apoio de IA e depende da revisão autoral do aluno.
