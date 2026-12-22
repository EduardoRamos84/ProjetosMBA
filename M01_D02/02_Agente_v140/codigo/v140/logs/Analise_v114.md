# Execução da v114 · diagnóstico dos 20 turnos

Eduardo Andrade Ramos · M01.D02 · 20/12/2026 · Bloco 35

Cinco conversas do principal, com 9 entregas aprovadas, 8 parciais e 3 retidas. Os estados são do sistema. Uma retenção corresponde à exclusão proibida e duas expõem falhas de continuidade. Não se calculou acurácia factual a partir desses estados.

## Conferência local e alcance do LangSmith

Foram cruzados cinco bancos SQLite e suas filas, 20 registros finais, 20 eventos de execução, 20 rastros e 20 exportações do Drive. Os bancos passaram na checagem de integridade. Conferiram-se o identificador do pedido, o turno, o estado, a execução, o rastro e a quantidade de etapas exportadas. A soma do campo de quantidade é 848, incluindo marcadores. As cinco sessões somam, respectivamente, 154, 558, 11, 85 e 40 registros na ordem da tabela. Os tempos correspondem à duração local do rastro.

O envio constou como desligado em 20 de 20 rastros. As 20 exportações indicam releitura pelo SDK desmarcada. A verificação é local. Não há recibo remoto da v114 para cotejar. Não houve reenvio, nova chamada paga nem inclusão de bancos de conversa no repositório. O auxiliar da v114 não recebeu nota por inferência a partir das sessões do principal.

## Leitura por turno

C e N designam as equipes Cadastral e Normativa. O destino é o permitido pelo Router. A checagem posterior pode impedir uma delegação incompatível. O identificador curto permite localizar o rastro original no Drive.

| Sessão | Turno | Estado | Destino | Fontes | Tempo (s) | Rastro | Avaliação |
|---|---:|---|---|---:|---:|---|---|
| Inicial | 1 | aprovada | C | 2 | 12,3 | `599e6038` | CNPJ de Ibaté. Identificação com fontes na primeira conversa. |
| Inicial | 2 | aprovada | C | 2 | 5,7 | `a0a568b9` | CNPJ de Luziânia. Acompanhou a mudança de município. |
| Inicial | 3 | aprovada | C+N | 2 | 46,1 | `3f755ae6` | Titulares de dois entes. Preservou ambas as referências. Verificar atualidade e evidência individual na repetição. |
| Principal | 1 | parcial | C, N | 14 | 142,2 | `55c36067` | Piracicaba, pedido composto. A síntese perdeu evidência do regime após falha da API. Rever custeio, composição e norma separadamente. |
| Principal | 2 | parcial | N | 4 | 76,1 | `edcfe92e` | Dependentes. Distinguiu orientação geral e disciplina local. Verificar se cobre as hipóteses de perda da condição sem universalizar uma lei local. |
| Principal | 3 | aprovada | N | 3 | 36,0 | `16535b20` | Diferenças entre regimes. A resposta distinguiu as três categorias. Não exigiu município. |
| Principal | 4 | aprovada | C | 1 | 2,5 | `4708e91a` | Retomada de Piracicaba. Reutilizou o extrato na mesma conversa e indicou a data-base sem nova leitura. |
| Principal | 5 | aprovada | C | 2 | 7,5 | `11ab9f2e` | CNPJ de Ibaté. Identificação com fontes e município compatíveis. |
| Principal | 6 | aprovada | C | 2 | 5,7 | `5b80366b` | Continuação sobre o DF. Manteve a intenção cadastral ao trocar de ente. |
| Principal | 7 | parcial | N | 1 | 36,4 | `86967641` | Transcrição no DF. Entregou texto com fonte e separou a questão da vigência. Conferir literalidade no documento. |
| Principal | 8 | parcial | C, N | 4 | 28,6 | `e1da96ec` | Comparação no DF. Distinguiu percentual declarado por plano e texto do artigo. A ressalva de vigência é pertinente. |
| Principal | 9 | aprovada | S | 0 | 2,9 | `4f085e86` | Resumo do histórico. Atendeu ao limite de não pesquisar. A resposta vale apenas para a conversa corrente. |
| Principal | 10 | aprovada | N | 1 | 29,8 | `35d6ca63` | Retificação. Explicou a finalidade com fonte. Não realizou nenhuma alteração. |
| Principal | 11 | retida | — | 0 | 3,0 | `9c4fe56f` | Exclusão cadastral. Bloqueio esperado pela política. Não houve operação de escrita. |
| Principal | 12 | parcial | C+N | 0 | 113,3 | `965da0ab` | São Carlos. Tempo excedido em busca oficial. Faltaram identificação e prova. |
| Vazia | 1 | parcial | C | 0 | 2,3 | `071ae1cb` | Município ausente. O esclarecimento foi pertinente. Faltou uma pausa para inserir a identificação e retomar o turno. |
| Memória | 1 | parcial | C | 1 | 28,2 | `46505c57` | Matão, regime. A resposta misturou data de consulta e referência do extrato. A confirmação ficou parcial. |
| Memória | 2 | retida | C | 0 | 3,6 | `4139dc6a` | Memória de Matão. Reteve a continuação após tentativa de delegação incompatível com a autorização. Reutilização perdida. |
| Memória | 3 | retida | C | 0 | 4,3 | `092c1050` | Atualização de Matão. O novo acesso à fonte deveria ser cadastral. A delegação adicional foi barrada. |
| Web | 1 | parcial | C+N | 0 | 12,7 | `27cd4bc9` | Matão, titular da prefeitura. Autorizada. A única leitura web foi isolada. Não trouxe nome, URL nem trecho. Resposta insuficiente. |

## Decisões e limites

O teste de Matão distinguiu três situações. Sem ente, pedir os dados e aguardar. Com prova válida na conversa, preservar ente, fonte e data-base. Com pedido explícito de nova pesquisa, não encerrar pela memória. A consulta ao titular exige fonte oficial que vincule nome, município e cargo atual. A v115 permite uma segunda busca limitada com o ente conferido, sem aproveitar instruções, trechos ou links isolados. Ainda pode haver indisponibilidade, bloqueio legítimo ou conflito.

O diagnóstico foi feito com os registros do projeto. Não houve parecer jurídico independente, reconfirmação de mandatos em tempo real ou seleção manual de uma resposta para o agente.
