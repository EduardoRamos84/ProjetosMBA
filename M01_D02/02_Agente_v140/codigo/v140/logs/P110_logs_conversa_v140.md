# M01.D02 · v140 · Saídas em TXT por conversa

**Eduardo Andrade Ramos · 30/12/2026 · ProjetosMBA**

## Onde ficam os arquivos

Com a gravação de TXT ligada, a pasta `codigo/v140/logs` recebe arquivos nomeados pela conversa. O exemplo abaixo usa uma conversa fictícia. Em uma retomada, as novas execuções acrescentam seções aos mesmos arquivos. Cada seção identifica o TXT original da célula.

| Arquivo | Momento da gravação | Conteúdo |
| --- | --- | --- |
| `teste_01_respostas.txt` | A cada entrega da 40J | Turno, situação, pergunta sanitizada, resposta apresentada, fontes e limitações disponíveis |
| `teste_01_40J_execucao.txt` | Fechamento da 40J | Saída textual da execução no modo selecionado |
| `teste_01_40K_auditoria.txt` | Fechamento da 40K | Saída da leitura da conversa selecionada da v140, conforme os controles de exibição |

O TXT de respostas usa o cartão de entrega. Uma resposta retida conserva o aviso entregue ao usuário. Uma pausa sem entrega não gera resposta. A leitura de outra versão continua no TXT por célula. As três saídas são privadas. Os arquivos de sessão, as credenciais, os bancos e as conversas reais ficam fora do pacote de distribuição.

## Preservação P110

A base de comparação é a revisão `d438533` no ProjetosMBA e as cópias em uso no Drive. Foram comparados os identificadores, a posição de cada célula, os tipos, os metadados, as definições, os parâmetros, os contadores e as saídas. As verificações de sintaxe, formato e links internos passaram. Os seis acréscimos por principal abrangem três células de código e três de orientação. Todos os controles anteriores permaneceram na ordem original.

| Notebook | Células | Código | Controles | Links internos | Destinos ausentes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Principal de atendimento | 1.202 | 383 | 717 | 507 | 0 |
| Principal interno | 1.202 | 383 | 717 | 507 | 0 |
| Auxiliar de atendimento | 411 | 134 | 422 | 228 | 0 |
| Auxiliar interno | 411 | 134 | 422 | 228 | 0 |

Os dois auxiliares ficaram idênticos em bytes. A distribuição mantém as autorizações originais desmarcadas. Os notebooks de uso no Drive conservam os parâmetros e as saídas anteriores. Por isso, a assinatura do principal interno e os manifestos que dependem dela são calculados separadamente em cada cópia. A conferência continua ativa, inclusive para os 300 arquivos do congelamento e a avaliação E3.

## Validação local

Foram usadas cópias de duas conversas executadas por Eduardo em 30/12, uma com oito turnos e outra com um. Os bancos foram lidos em modo somente leitura. Foram conferidos os nove vínculos entre conversa, pedido, turno, situação e rastro, além das respostas presentes nos TXT de origem. A reprodução local recuperou seis arquivos nomeados. Os nove registros de resposta mantiveram a ordem, o texto entregue, as fontes e as limitações. Os originais permaneceram intactos.

Os dois principais passaram por ensaios locais com servidor local, modelos e fontes simulados, um no modo Técnico e o outro no modo Usuário. Foram confirmados os três TXT e os JSON de execução, rastro, monitor e exportação. A bateria específica cobre retomada, interrupção, seleção da conversa, nomes inválidos, privacidade e falha de escrita sem bloquear o monitor.

A suíte local passou em 761 testes, incluindo os oito específicos dos TXT. A demonstração sem chaves repetiu 36 testes com sucesso. Os cenários comparativos que simulam um resultado inconclusivo mantiveram essa classificação. O painel do Streamlit leu as 26 células de auditoria.

Para reproduzir a conferência na pasta `02_Agente_v140/codigo`, use o ambiente de testes da entrega. Na cópia de uso do Drive, acrescente `--em-uso` ao primeiro comando.

~~~bash
python -B conferir_projeto.py
python -B validar_suite.py logs_conversa
python -B validar_suite.py
python -B demonstrar_sem_chaves.py
~~~

O ensaio local teve apoio de IA e não consumiu APIs comerciais. A reprodução dos dois atendimentos exige os seus registros privados. A conferência cobre a gravação e a preservação dos dados. O mérito jurídico das respostas e uma nova execução no Colab conectado ficaram fora deste teste.
