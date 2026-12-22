# Atendimento no Colab · v120

Eduardo Andrade Ramos · M01.D02 · 20/12/2026 · Análise posterior à execução

A execução da v120 no Colab registrou nove perguntas em três conversas, com três respostas classificadas localmente como aprovadas e seis parciais. Foram 66 chamadas de modelo, 135.248 tokens e 17 chamadas de ferramenta. As nove entregas tiveram confirmação do SDK salva. O consenso não realizou chamadas de modelo. A 36.3C foi executada com a autorização desligada.

| Conversa persistente | Perguntas | Modelos | Ferramentas | Tokens | Duração |
|---|---|---|---|---|---|
| [perguntas_v120_36_1](https://drive.google.com/file/d/1W5qO9xSB582FArW1dqH39jVfZ9x43O_h/view?usp=drivesdk) | 3 · Piracicaba | 21 | 5 | 45.776 | 71,507 s |
| [perguntas_v120_36_2](https://drive.google.com/file/d/1DFc8kDYZ7zNdpJRXMGH0LLmECE0Vf9jI/view?usp=drivesdk) | 3 · Piracicaba | 21 | 5 | 45.979 | 45,716 s |
| [perguntas_v120_36_3](https://drive.google.com/file/d/1G-4h4s7qqfZZ15cLyz-R6YDiah_dARb5/view?usp=drivesdk) | 3 · Barueri | 24 | 7 | 43.493 | 55,416 s |
| Total | 9 | 66 | 17 | 135.248 | 172,639 s |

Os arquivos registram 127.880 tokens de entrada e 7.368 de saída. O Luna teve 60 invocações e o Terra teve seis. A soma dos segundos corresponde ao tempo dos atendimentos. Não há dedução de valor faturado. Os nove rastros têm confirmação pelo SDK, com nove raízes e 452 etapas internas. As filas concluíram sem pendências. Os arquivos de execução e seus bancos permaneceram na v120. Não se enviaram novamente dados ao LangSmith.

## Evidência por turno

| Turno | Resultado local | Chamadas | Tokens | Diagnóstico |
|---|---|---|---|---|
| 1.1 | parcial | 6 | 13.438 | Quadro completo. Consenso recebeu lista sem campos. |
| 1.2 | aprovada | 5 | 14.176 | Leitura curta com valor estruturado. Sem cooperação. |
| 1.3 | parcial | 10 | 18.162 | Pesquisa normativa sem trecho. Marcador genérico na busca vetorial. |
| 2.1 | parcial | 6 | 13.515 | Quadro completo. Consenso recebeu lista sem campos. |
| 2.2 | aprovada | 5 | 14.168 | Leitura curta com valor estruturado. Sem cooperação. |
| 2.3 | parcial | 10 | 18.296 | Pesquisa normativa sem trecho. Marcador genérico na busca vetorial. |
| 3.1 | aprovada | 3 | 5.003 | Leitura curta com valor estruturado. Sem cooperação. |
| 3.2 | parcial | 6 | 13.479 | Quadro completo. Consenso recebeu lista sem campos. |
| 3.3 | parcial | 15 | 25.011 | Pesquisa normativa sem trecho. Marcador genérico na busca vetorial. |

A primeira e a segunda conversa repetiram as três perguntas sobre Piracicaba. O caso 2.3 da v117 ficou fora desta bateria. A indicação de aprovação nos turnos 1.2 e 2.2 não garante que a resposta explicou a distinção temporal solicitada. O rótulo da declaração foi repetido sem explicitar seu limite. Nas buscas de lei, o histórico preservou a cidade na triagem, mas a ferramenta recebeu Município/SP em quatro chamadas. Os PDFs não forneceram trecho pertinente. O retorno de custeio também incluiu alíquotas que não haviam sido solicitadas e avisos de falha da API.

Na [36.3A](https://drive.google.com/file/d/1oSuY5BjIZ2_0CrxDAPKMoHNOlbx-5Nb3/view?usp=drivesdk), os fatores de reprodução foram 0,35, 0,35 e 0,75. Na [36.3B](https://drive.google.com/file/d/1Zd3Aww8SfoIDxmPiz3tEYWKFretCOcuD/view?usp=drivesdk), o modelo de controle usou 0,70, 0,60 e 0,75. Ambos chegaram à quarta medição. O [registro da 36.3C](https://drive.google.com/file/d/12cEL3njDp4MY5K17IzHYQkegvAVM4uVm/view?usp=drivesdk) confirma que os modelos estavam desligados. A [36K.1A](https://drive.google.com/file/d/1i417l-SRH4wtVhjKenjm1FrF6W1A4BlV/view?usp=drivesdk) e a [36.6D](https://drive.google.com/file/d/1bwNyX3kbu-5q2WwyXZ6JXFBf_CmeTGWs/view?usp=drivesdk) mostraram os mesmos três turnos da primeira conversa, sem ajustes. A análise das demais usou os outros dois bancos.

[Integração e ensaios da v121](Validacao_v121.md) · [Independência das células](P110_v121.md)
