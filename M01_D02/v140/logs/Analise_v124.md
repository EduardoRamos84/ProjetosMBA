# Bloco 36 · Execução da v124 e comparação com a v123

**M01.D02 · 20/12/2026, horário de Brasília · Fase 5 · Aula 7**

Eduardo executou a 36J da v124 na conversa **perguntas_v124_36_1**. As sete entregas tiveram registro local íntegro, duas aprovadas e cinco parciais pelo sistema. Não houve pausa humana, pedido pendente na fila ou chamada de consenso. O pedido de esclarecimento no turno 3 foi uma resposta da conversa.

[Atendimento](https://drive.google.com/file/d/1oK5qm2jgHMvHMYCCBtRxiimRDlIQybH7/view) · [Resultado local](https://drive.google.com/file/d/1yO6qVd4Uw7cHMQKxQWxpsiVPd8EpE4me/view) · [Rotas](https://drive.google.com/file/d/1S0oJespH1_KxbzEzzHCKjPA2Pf_Owrzj/view) · [Consenso](https://drive.google.com/file/d/1MRUTx_HaA0LjOA-fXnht5u9gaC-zBEdm/view) · [Conversa de referência da v123](https://drive.google.com/file/d/1IXQoeF7XacF8rIITG_ny5I5AcEDomi33/view)

## Memória, ferramentas e respostas

| Turno | Pedido | Evidência da v124 |
|---|---|---|
| 1 | Regime de Piracicaba/SP | O atendimento identificou o município e informou o RPPS conforme o cadastro datado. Registrou a falha da API. A rota é cadastral e o estado foi parcial. |
| 2 | Chefia do Executivo do DF | A pesquisa em fonte oficial distinguiu o cargo de governador da expressão usada na pergunta. O ente mudou para o DF. |
| 3 | Norma desse regime | Após a pergunta de autoridade, o agente pediu o assunto ou documento a retomar. Não delegou por engano a pesquisa de Piracicaba, como na v123. |
| 4 | Segregação de massa do DF | Consulta direta ao CSV. O agente informou o campo declarado sem revisão humana. |
| 5 | Norma dessa questão | O agente conservou o ente e o tema. Consultou as ferramentas vetorial e textual. F1, F2 e F3 foram aceitas no mesmo documento. Não são três fontes independentes. A vigência permaneceu sem confirmação. |
| 6 | Valor da taxa de administração | A v123 enviou o pedido para a norma. A v124 usou o cadastro e identificou no CSV 0,50% para cada plano. O dado tem recorte próprio. |
| 7 | DRAA e art. 48 da LC 932/2017 | As rotas cadastral e normativa foram combinadas. O PDF foi examinado e F7 foi admitida. A conclusão sobre suficiência ficou nas ressalvas. |

A amostra verifica a sequência Piracicaba–DF. Ela não repete a troca Ibaté–Luziânia. A ausência de pausa não comprova, por si só, o caminho de retomada humana.

## Prova e consenso no último turno

No turno 7, o cadastro e o documento foram consultados. A resposta comparou os números dos dois planos com a passagem F7, mas deixou entre as limitações o ponto central do pedido. Os percentuais isolados não comprovam o cumprimento. Restaram lacunas sobre a base efetivamente utilizada, o período de aplicação e a vigência. A comparação foi parcial.

Na tarefa intermediária, comparar 0,50% com 0,5% descreve apenas a igualdade numérica. O Cadastral e o Documental Temporal usaram F7 e reconheceram que os percentuais, sozinhos, eram insuficientes. O Normativo se absteve no parecer e ficou fora dos juízos votantes. As descrições dos planos variaram. Este registro não demonstra um conflito escondido pelos nomes. Deve-se ensaiar separadamente o risco de excluir uma divergência verdadeira.

O protocolo teve zero chamadas e zero tokens nos sete turnos. Não existem notas de rodada nem fatores de concessão a interpretar neste atendimento. Houve conferência das condições de entrada. A negociação iterativa continua dependente de oposição real.

## Comparação de consumo

A referência é **perguntas_v123_36_3**. O pareamento foi feito por assunto e intenção. Os números de turno diferem entre conversas.

| v124 | v123 | Tokens v123 | Tokens v124 | Router v124 | Chamadas v124 | Ferramentas v124 | Segundos v124 | Estado v124 |
|---|---|---|---|---|---|---|---|---|
| 1 | 29 | 10.532 | 6.967 | 2.042 | 4 | 2 | 26,73 | parcial |
| 2 | 6 | 2.941 | 2.192 | 2.192 | 1 | 1 | 12,89 | aprovada |
| 3 | 7 | 7.100 | 2.295 | 2.295 | 1 | 0 | 2,04 | parcial |
| 4 | 21 | 8.844 | 6.565 | 2.334 | 3 | 1 | 8,02 | aprovada |
| 5 | 22 | 9.823 | 8.626 | 2.459 | 3 | 2 | 32,44 | parcial |
| 6 | 23 | 11.553 | 7.710 | 2.504 | 4 | 2 | 22,79 | parcial |
| 7 | 31 | 12.841 | 13.041 | 3.681 | 4 | 3 | 36,79 | parcial |

As sete respostas da 36J consumiram 47.396 tokens de modelo em 20 chamadas, contra 63.634 em 21 chamadas nos sete turnos correspondentes da v123. O Router passou de 32.640 para 17.507 tokens, já incluídos nos totais. O volume vetorial foi contabilizado à parte. A comparação é descritiva, com históricos diferentes e uma pergunta final ampliada.

A redução de tokens de modelo foi de 16.238 (25,5%). A entrada passou de 59.068 para 40.818 e a saída de 4.566 para 6.578. O uso vetorial passou de 21.618 para 10.090 tokens. O tempo somado foi de 162,78 s e 141,69 s, respectivamente, com 11 execuções de ferramentas em cada amostra. Não se estimou preço em dólares.

A conferência local abrangeu os sete pacotes e a base SQLite. O registro mostra sete confirmações de envio ao LangSmith e zero releituras confirmadas pelo SDK neste recorte. A avaliação local permanece independente do serviço.

## Pendências para a continuidade

| Pendência | O que se observou | Como verificar a correção |
|---|---|---|
| P103 · questão comum | No turno 7, a comparação numérica ficou no centro da proposta. O Normativo se absteve por falta de uma afirmação comum suficientemente definida. | O Supervisor explicita a afirmação a ser examinada no contexto da pergunta, sem sugerir o voto. Separar igualdade de números de suficiência de prova. Registrar a abstenção e o motivo fora da votação. |
| P103 · escopo dos pareceres | Os dois pareceres com F7 descreveram os mesmos planos com nomes diferentes. Ambos apontaram insuficiência dos números isolados. Há risco de perder uma oposição futura ao comparar nomes literalmente. | Verificar rótulos equivalentes e recortes distintos. Preservar ente, planos, população, período e proposição. Exigir duas interpretações opostas com prova do mesmo recorte. Acordo, abstenção e falta de prova não criam divergência. |
| P106 · datas | A sessão se deu em 20/12, em Brasília. A data de consulta exibida foi 21/12 em registros que atravessaram a meia-noite UTC. Uma ressalva classificou a consulta como posterior ao pedido. | Usar o mesmo instante para o caso e para a apresentação em America/Sao_Paulo. Manter o instante UTC na trilha e separar consulta, envio, data da base e vigência. Verificar a virada de dia. |
| P04 e P116 · conclusão e ressalvas | No turno 7, a resposta deixou a conclusão central entre sete limitações. Uma delas disse que faltava comparar e indicar a referência, apesar da comparação numérica e da citação. | Responder primeiro à pergunta central. Distinguir o que foi comparado, o que ficou sem prova e a origem de cada afirmação. Consolidar ressalvas repetidas e manter todas as lacunas distintas, inclusive base, período e vigência. |
| P24 · disponibilidade do CADPREV | Houve erro HTTP 500 e uso de registros CSV. A indisponibilidade de um serviço não prova ausência de dado. | Distinguir falha do servidor, expiração do prazo e ausência de registro. Manter o caminho alternativo autorizado, com fonte, data e alcance explícitos. Evitar repetição automática da mesma consulta sem critério. |

P102 · 5.2 continua em validação. A comparação entre versões da 36J não substitui o confronto entre 33H e 35J nas mesmas condições. P103 · 5.3 mantém a evidência histórica da v122 e os controles locais da v124. Falta observar uma divergência real elegível sob o critério atual, sem forçar posições.

P110 · A revisão documental preserva as 881 células do principal e as 225 do auxiliar. A execução do principal não substitui a verificação isolada das seções do auxiliar. P111 e P114 mantêm como regressão a continuidade de assunto, troca de ente e isolamento entre conversas. P112 não foi exercitada por uma pausa nesta sequência. P115 distingue envio de releitura.

Eduardo autorizou a passagem ao planejamento da Aula 8. Para o Bloco 37, propõe-se auditar a fidelidade da resposta ao pedido antes da publicação, de forma seletiva e independente, seguindo o item 1 da aula. A v125 aguarda decisão sobre a estratégia. Nenhum código ou notebook foi alterado neste registro.

[P110 da v124](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v124/logs/P110_v124.md) · [Pendências](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/M01_D02_MESTRE_AGENTE_PREVIDENCIARIO.md#7-pendências-e-critérios-de-verificação) · [Análise anterior](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v124/logs/Analise_v123.md)
