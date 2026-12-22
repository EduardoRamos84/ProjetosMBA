# Validação local da v131

**Eduardo Andrade Ramos · M01.D02 · Aula 8 · 21/12/2026 · Brasília**

[Principal](https://colab.research.google.com/drive/1ftiLPqYJxqTI5glJ4EUd5SwS0nM-ZXE0#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1_mtgKWzJvyvuJVN0mvbaf2OxUSqPz7bB#scrollTo=aux-inicio) · [Pasta no Drive](https://drive.google.com/drive/folders/1xSQplhbPaIBWKBlONQvPidAZf9jZFiF5) · [GitHub](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v131) · [Guia da 38J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v131/documentacao/M01_D02_Guia_38J_v131.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v131/documentacao/M01_D02_Guia_Auxiliar_v131.pdf)

Foram aprovados 550 testes Python distintos e duas verificações JavaScript em ambiente local. A reprodução utilizou registros da v130 e simulações sem chamadas pagas ou envio remoto. A v131 ainda requer execução real no Colab para medir o desempenho e observar as decisões do auditor.

## Evidências utilizadas

Na conversa perguntas_v130_38_1, foram processados os mesmos nove pedidos da v129. O tempo de processamento caiu 33,5% e o consumo cresceu 11,2%. Houve quatro aprovações, três respostas parciais e duas retenções. O auditor emitiu FAIL nos turnos 1 e 9 e foi dispensado nos demais. Não houve expiração do Watchdog. A resposta parcial do turno 2 chegou ao usuário com uma contradição.

| Caso | Resultado local na v131 | Limite |
|---|---|---|
| 1 · Piracicaba | O Supervisor propôs uma busca oficial com ente e exercício, sem URL fixa. Na recomposição com os retornos originais, o RPPS foi identificado e 22,00% foi reconhecido como o mesmo total com ou sem legenda. | Foram dois ensaios independentes. Não houve acesso à web nem comprovação da alíquota legal. A divergência permanece indeterminada. |
| 2 · DF | A leitura inicial da API forneceu 0,50% nos dois planos. O conjunto das três leituras também preservou os percentuais e os dois horários de envio. A resposta contraditória antiga foi retida pelo novo controle local. | A divergência deliberada entre CSV e API impediu o resumo automático. O envio de horários diferentes ainda exige conferir o fuso caso se queira equipará-los. |
| 9 · DF | A proposta recomposta apresentou o trecho de cada plano, a base declarada do ente e o artigo consultado. A igualdade numérica continuou insuficiente para comprovar o cumprimento. | Não foi comprovada a base efetivamente usada na cobrança. O parecer histórico continua FAIL. |
| Diagnóstico | A rejeição simulada registrou a posição e a classe do número. Identificadores livres foram ocultados. | A v130 não guardou o número do turno 9. Seu valor não foi inferido. |

Foram exercitados os seis leitores de consenso, fidelidade e prazo dos dois notebooks após inicializações independentes, com os nove registros anteriores fornecidos localmente. Houve cooperação em 1, 2, 3, 7 e 9, sem debate ponderado, sete dispensas, dois vetos e zero expirações. O histórico foi mantido.

## Reprodução

A partir da raiz da disciplina, com as dependências instaladas, executar o ensaio local com a cópia do banco da conversa original. O banco contém dados de execução e permanece fora da pasta versionada.

~~~bash
python -B -m v131.validacao.reproduzir_131 CAMINHO_DO_BANCO_SQLITE_V130
python -B -m unittest v131.validacao.verificar_conciliacao_131
~~~

A reprodução abre o banco em modo de leitura, usa a preparação local com rede bloqueada e não faz novas perguntas ao agente. Os testes de números e as variações introduzidas para criar divergência, fonte retida ou restrição de busca são simulações.

P116 permanece aberta. Em execução autorizada da 38J, usar perguntas_v131_38_1 com os nove pedidos na ordem anterior, o mesmo perfil, modelos, limites, opções de busca e padrão de envio. Documentar o cache inicial. Verificar a pesquisa oficial do turno 1, a resposta efetivamente publicada no turno 2 e o novo parecer do turno 9. Conferir os tempos de fila e execução, tokens e custo quando houver tarifas verificadas. A busca externa pode gerar cobrança e elevar o tempo. Ainda não houve medição com provedores na v131. O redesenho com AgentTool da rubrica 5.5 segue separado. P100 mantém Python/VS Code e Docker local após a entrega.

[38J](https://colab.research.google.com/drive/1ftiLPqYJxqTI5glJ4EUd5SwS0nM-ZXE0#scrollTo=b38j-codigo) · [38K.1A](https://colab.research.google.com/drive/1ftiLPqYJxqTI5glJ4EUd5SwS0nM-ZXE0#scrollTo=b38k-consenso-codigo) · [38K.1B](https://colab.research.google.com/drive/1ftiLPqYJxqTI5glJ4EUd5SwS0nM-ZXE0#scrollTo=b38k-fidelidade-codigo) · [38K.1C](https://colab.research.google.com/drive/1ftiLPqYJxqTI5glJ4EUd5SwS0nM-ZXE0#scrollTo=b38k-prazos-codigo) · [38K.9](https://colab.research.google.com/drive/1ftiLPqYJxqTI5glJ4EUd5SwS0nM-ZXE0#scrollTo=b38k-9-codigo) · [38.6D](https://colab.research.google.com/drive/1_mtgKWzJvyvuJVN0mvbaf2OxUSqPz7bB#scrollTo=lab38-trilha-codigo) · [38.6E](https://colab.research.google.com/drive/1_mtgKWzJvyvuJVN0mvbaf2OxUSqPz7bB#scrollTo=lab38-fidelidade-codigo) · [38.6F](https://colab.research.google.com/drive/1_mtgKWzJvyvuJVN0mvbaf2OxUSqPz7bB#scrollTo=lab38-prazos-codigo)
