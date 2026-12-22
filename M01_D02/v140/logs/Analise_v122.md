# Execução da v122 · análise de 20/12/2026

Eduardo executou o principal e o laboratório do auxiliar. Esta análise utiliza os registros salvos e preserva os arquivos de origem. As notas avaliam a suficiência dos recortes para a resposta, sem funcionar como probabilidade de vigência de uma lei.

## Três conversas no principal

| Conversa | Entregas | Debates | Invocações no consenso | Tokens do consenso |
|---|---:|---:|---:|---:|
| perguntas_v122_36_1 | 5 | 2 | 21 | 23.327 |
| perguntas_v122_36_2 | 5 | 0 | 0 | 0 |
| perguntas_v122_36_3 | 30 | 1 | 6 | 6.329 |
| Total | 40 | 3 | 27 | 29.656 |

A fila registrou seis pausas e seis retomadas, sem pedido pendente no encerramento. Das 40 entregas, oito saíram aprovadas, cinco datadas, 24 parciais e três retidas. São estados do sistema. Eles não representam avaliação jurídica independente. Os arquivos registram 46 rastros com confirmação remota pelo cliente local. Não houve nova conferência do painel do LangSmith.

O principal consumiu 399.060 tokens de entrada e 45.597 de saída em 178 chamadas. Dos 444.657 tokens, 26.151 de entrada e 3.505 de saída pertencem às 27 invocações do consenso, cerca de 6,67% do total. O custo em moeda ficou indeterminado sem tarifas registradas. A medição não permite prever a economia de uma futura execução.

## O que aconteceu nos três turnos com revisão

| Conversa e turno | Assunto | Cadastral | Normativo | Temporal | Média final | Dispersão final | Rodadas | Tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 · 2 | Piracicaba, segregação | 0,55 | 0,70 | 0,72 | 0,639 | 0,024 | 3 | 9.757 |
| 1 · 3 | Piracicaba, identificação da lei | 0,45 | 0,20 | 0,35 | 0,347 | 0,030 | 4 | 13.570 |
| 3 · 20 | DF, segregação | 0,75 | 0,70 | 0,65 | 0,709 | 0,038 | 2 | 6.329 |

As três colunas de especialistas mostram as notas iniciais. Os fatores abaixo seguem a ordem das revisões, a partir da segunda rodada.

| Conversa e turno | Cadastral | Normativo | Documental Temporal |
|---|---|---|---|
| 1 · 2 | 0,65 / 0,65 | 0,65 / 0,60 | 0,60 / 0,60 |
| 1 · 3 | 0,35 / 0,65 / 0,65 | 0,40 / 0,55 / 0,45 | 0,35 / 0,40 / 0,65 |
| 3 · 20 | 0,65 | 0,50 | 0,60 |

Em Piracicaba houve convergência abaixo de 0,70. No DF a média ultrapassou 0,70, mas faltava passagem normativa examinada para o alcance atribuído à conclusão. Os três turnos chegaram à revisão humana e tiveram liberação parcial. O sistema confundiu a suficiência de um registro para declarar o que consta no cadastro com a de uma prova para concluir algo sobre a vigência. A v123 separa a leitura, a busca da norma e a interpretação controvertida. Só a última pode abrir o debate.

Na continuação sobre Luziânia, o sistema ainda apresentou a opção de confirmar Ibaté/SP. Era uma pausa de identificação. A v123 mantém o assunto do turno anterior quando o contexto é seguro e consulta a identificação da nova cidade sem reutilizar a UF ou o CNPJ do ente anterior. Se houver homônimos ou dados insuficientes, a pausa continua possível.

## 36.3C do auxiliar

A reavaliação separada teve 12 invocações e 12.213 tokens em quatro medições. Notas iniciais de 0,55 no Cadastral, 0,30 no Normativo e 0,55 no Documental Temporal. O Cadastral usou 0,55 em todas as revisões, o Normativo usou 0,40, 0,40 e 0,45 e o Temporal usou 0,60 em todas. A média passou de 0,475 a 0,460 e a dispersão de 0,250 a 0,040. Os modelos puderam ajustar as próprias posições. A amostra histórica não comprova que o serviço deva iniciar um debate em toda leitura daquele campo.

## Registros de origem

[Trilha da conversa 1](https://drive.google.com/file/d/1JIjfciOWFI11gNSiXVnFfz87YuzKzEAo/view) · [Trilha da conversa 3](https://drive.google.com/file/d/1jqF6MGzG0E81WhEXv_xrsIlGVbtUapvV/view) · [Laboratório do auxiliar](https://drive.google.com/file/d/1vqgK8GHNmqZu9Pfopsck1BUN1gmNueda/view) · [Validação da nova política](Validacao_v123.md)
