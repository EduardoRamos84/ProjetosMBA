# Incidente de Piracicaba · Bloco 38

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 21/12/2026 · Brasília**

A 38J da v128 registrou duas interrupções no primeiro dos 12 pedidos de perguntas_v128_38_1, sobre Piracicaba. Foram medidos 13.052 tokens em oito das dez chamadas, em 34,704 s de processamento acumulado. As tentativas pertencem ao mesmo turno. Não houve resposta publicada, comparação legislativa concluída ou parecer do auditor.

| Execução da v128 | Entrada | Saída | Tokens conhecidos | Chamadas medidas | Tempo |
|---|---:|---:|---:|---:|---:|
| Primeira | 10.451 | 1.280 | 11.731 | 7 de 8 | 19,026 s |
| Retomada | 1.204 | 117 | 1.321 | 1 de 2 | 15,678 s |
| Acumulado | 11.655 | 1.397 | 13.052 | 8 de 10 | 34,704 s |

Os tokens são parciais. A soma das durações exclui a espera entre as tentativas. Não foi estimado um custo monetário. O retorno de consulta_api_cadprev consumiu 13,681 s na retomada, já incluídos nos 15,678 s. Houve recuperação cadastral pelo arquivo local de 04/12/2026. Não houve leitura completa do DRAA desse turno. A saída da 38.3G no auxiliar da v128 corresponde a nove cenários simulados.

| Identificador de rastreamento | Arquivo salvo |
|---|---|
| d69452f6-f695-4cbc-a2b6-35d3d5147a59 | [Primeira execução](https://drive.google.com/file/d/11QigAn7NzGyFe-4iteiaZEn4mQq6MQkl/view) |
| d9fc486b-0e91-48a0-8051-7336aadbd6a6 | [Retomada](https://drive.google.com/file/d/19xu4il0DaVLF4ZwIYzlLAFjTPRDPaQCQ/view) |

A [saída de 38J](https://drive.google.com/file/d/1K6G-CPosGCHOr0X4EGHk-5PjqdEAFqhc/view) registra a confirmação do envio de telemetria ao LangSmith. A conferência foi feita nos registros salvos, sem nova consulta ao painel remoto. A causa específica foi lida nos registros de erro do banco local. A v128 pode mostrar “sem detalhe” na releitura dos rastros. Os painéis novos separam interrupções de entregas, sem contar novamente a mesma execução. [Saída da 38.3G](https://drive.google.com/file/d/10M5c5kdntqxzF9uEldZbaiZjGug8WQRk/view).

## Reprodução técnica

O banco de execução registrou o erro “Event loop is closed”. O Watchdog encerrava o ciclo que agenda as tarefas assíncronas ao fim de cada chamada. Na reutilização de uma conexão HTTP, a chamada seguinte podia depender do ciclo já encerrado. A v129 mantém um ciclo por processo de serviço. Cada operação conserva o próprio prazo e contexto. O auditor compartilha a infraestrutura de execução e mantém seu papel, orçamento e decisão independentes.

Em um servidor HTTP local com conexão persistente e respostas simuladas, o caminho da v128 completou a primeira e a terceira chamadas e falhou na segunda e na quarta. A reprodução isola o defeito de transporte. Aumentar o prazo deixaria a causa intacta. Não foi acrescentada repetição automática para esse erro. O diagnóstico novo registra o papel, a etapa, a categoria de falha e as medições disponíveis sem incluir mensagens brutas ou credenciais.

[Incidente da v128](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/Analise_v128.md) · [Testes da v129](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/Validacao_v129.md) · [Preservação P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/P110_v129.md) · [Resultados locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/Ensaio_v129.json)
