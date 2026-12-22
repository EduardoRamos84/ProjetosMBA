# Testes da v137 · M01.D02

[Principal](https://colab.research.google.com/drive/13v1YgLGe5XMPAJhMKkai67c1opPHTBYE#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1J2tiR_b0z4ugotA56SqGnrwxQnIKZxmQ#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/1ZsMcL5zYIqr8YiabQZeqJP6j3Vd3z6VP) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v137/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v137/documentacao/M01_D02_Guia_40J_v137.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v137/documentacao/M01_D02_Guia_Auxiliar_v137.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v137/documentacao/Perguntas_40J_v137.txt)

[Análise da v136](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v137/logs/Analise_v136.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v137/logs/P110_v137.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v137/logs/Validacao_v137.md)

**Situação em 21/12/2026** · Eduardo Ramos executou o principal e o auxiliar da v136 no Colab. A v137 foi validada localmente com cópias dos registros dessas execuções. A primeira rodada da v137 com provedores, os novos pareceres, os tempos e o consumo de tokens permanecem pendentes.

### O que foi testado localmente

A bateria reuniu 635 testes Python e dois ensaios JavaScript de interface. A reprodução local vinculou as nove perguntas da primeira conversa aos retornos, às decisões e aos rastros. No turno 9, o leitor independente reconstruiu sete provas e a síntese manteve as ressalvas de cálculo e vigência sem pôr em dúvida a citação localizada. No 2, foram conferidas duas taxas de 0,50% e duas origens com horários distintos. A troca do vínculo invalidou o atalho. No 1, a rota propôs a LC 219/2008, art. 5º, em dois momentos da conversa. A simulação de PDF vazio levou a uma proposta de busca oficial.

O ensaio de continuidade avançou até o comando cooperar com conferência simulada. Os arquivos de entrada conservaram seus hashes. Não houve consulta externa de conteúdo, chamada paga, votação ou novo parecer durante os ensaios.

### Comparação do Bloco 41

No ensaio local da 41A, 41B, 41.1 e 41.2, com a seleção do turno 1 da primeira conversa da v136, LangGraph e LangChain LCEL apontaram para o mesmo artigo cadastrado. A referência orienta a pesquisa da legislação. A 41.1 preserva quatro cenários simulados. A 41B e a 41.2 conservam o exemplo padrão da v134 e permitem selecionar a v136. A estrutura hierárquica com Supervisor e AgentTool permanece no atendimento.

A P110 preserva os dois cadernos. O principal mantém 1.201 células, 383 de código e 717 controles. O auxiliar mantém 411 células, 134 de código e 422 controles. A validação comparou identificadores, ordem, tipos, metadados das células, contadores, saídas, controles e opções de versão com a v136 versionada. Os 70 arquivos históricos foram conferidos byte a byte. Cada caderno conserva a abertura própria, os blocos, a observabilidade e os controles de execução.

### Controle da pesquisa complementar

Quando há uma mudança de fonte, a última ação pode carregar apenas a instrução de complementar a pesquisa. Antes de continuar, o fluxo precisa identificar o plano da pergunta e verificar o vínculo entre o pedido e o retorno de cada ferramenta. Se essa relação não puder ser reconstruída, a conferência precisa receber uma limitação explícita.

### Como observar a continuidade

Na v137, a pesquisa pode recuperar o plano dentro do próprio turno. O histórico de outra pergunta não pode fornecer esse plano. O controle também interrompe o reaproveitamento diante de mudança de tarefa ou retorno sem vínculo. O Supervisor recebe uma mensagem estruturada se a pesquisa iniciada ficar sem proposta. Os controles de saída e o auditor mantêm o poder de veto.

Para uma verificação separada na 40J, use uma conversa nova. Observe se a busca complementar mantém a pergunta de origem e se o atendimento chega a um desfecho antes de prosseguir para o item seguinte da fila. A sessão começa com memória própria. O uso de consultas externas pode consumir créditos.

### Reprodução sem provedores

Em ambiente com as dependências instaladas, trabalhar no diretório que contém a pasta v137. Usar uma cópia fechada do primeiro banco, uma pasta com seus nove arquivos trace32, uma cópia de ensaio de continuidade e o arquivo JSON da fila correspondente. Os arquivos de entrada ficam fora da distribuição. As cópias são abertas para leitura. O ensaio usa o estado anterior à correção e substitui a etapa que consultaria o modelo.

```bash
python -B -m v137.validacao.reproduzir_137 BANCO_1 PASTA_TRACE_1 BANCO_2 FILA_2
python -B -m unittest v137.validacao.verificar_137
node v137/validacao/verificar_avisos_95.js
node v137/validacao/verificar_pausa_115.js
```

A bateria completa percorreu os módulos verificar*.py e deduplicou os identificadores de teste. Os 23 testes específicos da v137 incluem valores diferentes por plano, proveito indevido de outra chamada, vínculo do CSV, dúvida de cálculo, contestação da citação, mudança de pergunta, retorno não vinculado e seleção da conversa. A reprodução dos estados históricos foi executada em separado. O resultado de cada simulação diz respeito à lógica do programa. As respostas e os tempos da v137 com provedores continuam por medir.

### Como avaliar a rodada

| Turno | O que conferir |
|---|---|
| 1 | Separar instalação, pacote, prontidão, fila e execução. Conferir o regime, a data final em separado, os planos, a composição e a prova legislativa. Se necessário, observar a complementação do CSV ou a leitura da remissão. Distinguir uma referência cadastral de um trecho efetivamente lido. |
| 2 | Verificar se o pedido limitado ao dado e à fonte foi atendido. Se houver CSV combinado, conferir origem, vínculo e os dois horários. |
| 4 | Exigir cargo, titular, ente, data e origem compatíveis. A fonte alternativa deve ser testada separadamente quando necessário. |
| 7 | Confirmar retomada do contexto, artigo, página e ressalva sobre vigência. |
| 9 | Verificar se a hipótese mantém “só”. Conferir no corpo a base do ente, a base da taxa, o período, a proporcionalidade e a vigência. Verificar a origem das citações e se as dúvidas sobre a aplicação preservam o texto já localizado. Identificar o controle e o item em caso de veto. |

Para a gravação, mostre uma consulta, uma delegação e uma decisão de controle na interface exigida. Informe se o servidor já estava preparado. Preserve a distinção entre simulações e execução com provedores.

### Como observar a continuidade

Na v137, a pesquisa pode recuperar o plano dentro do próprio turno. O histórico de outra pergunta não pode fornecer esse plano. O controle também interrompe o reaproveitamento diante de mudança de tarefa ou retorno sem vínculo. O Supervisor recebe uma mensagem estruturada se a pesquisa iniciada ficar sem proposta. Os controles de saída e o auditor mantêm o poder de veto.

Para uma verificação separada na 40J, use uma conversa nova. Observe se a busca complementar mantém a pergunta de origem e se o atendimento chega a um desfecho antes de prosseguir para o item seguinte da fila. A sessão começa com memória própria. O uso de consultas externas pode consumir créditos.
