# Execução da v115 · Quatro conversas do Bloco 35

Eduardo Andrade Ramos · M01.D02 · 20/12/2026

Foram conferidos os quatro bancos de conversa, os registros de fila e os rastros disponíveis no Drive. O aluno executou o principal. Não houve execução do auxiliar nessa rodada. Cada código indica o sufixo da conversa perguntas_v115_35 e o número do turno. A tabela mantém a grafia original. Os tempos são os das execuções, sem somar a espera pelo usuário.

| Turno | Pergunta | Estado automático | Avaliação técnica | Rastro abreviado e duração |
|---|---|---|---|---|
| 1.1 | Qual regime de Piracicaba? | datada | Suficiente no recorte do CSV de 04/12/2026. Manter data-base visível. | 373ce893 · 22,2 s |
| 1.2 | Piracicaba tem segregação de massa? | aprovada | Suficiente para o declarado no DRAA de 2026. Não identifica a lei. | c2415da9 · 6,5 s |
| 1.3 | Qual lei fala sobre composição de mass de piracicaba, se tem ou nao segregação? | retida | Insuficiente. A delegação cadastral da equipe normativa foi negada antes da pesquisa. | d0793e06 · 2,0 s |
| 1.4 | Qua situacao do CRP atualmente? | parcial | Insuficiente. O Router conhecia Piracicaba/SP e o atendimento pediu o ente novamente. | f1e07de8 · 9,1 s |
| 1.5 | Qual o histórico do regime de Piracicaba? | datada | Suficiente no recorte apresentado. 30 registros agrupados em um período, iniciado em 13/10/1967. | d8533810 · 19,7 s |
| 2.1 | Qual regime de Piracicaba? | datada | Suficiente no recorte do CSV de 04/12/2026. Manter data-base visível. | f71e9360 · 7,2 s |
| 2.2 | Piracicaba tem segregação de massa? | aprovada | Suficiente para o declarado no DRAA de 2026. Não identifica a lei. | 35ccf2e2 · 6,5 s |
| 2.3 | Qual lei fala sobre composição de mass de piracicaba, se tem ou nao segregação? | retida | Insuficiente. A delegação cadastral da equipe normativa foi negada antes da pesquisa. | c486950d · 1,7 s |
| 2.4 | Qua situacao do CRP atualmente? | parcial | Insuficiente. O Router conhecia Piracicaba/SP e o atendimento pediu o ente novamente. | 374e478c · 5,9 s |
| 2.5 | Qual o histórico do regime de Piracicaba? | aprovada | Insuficiente. Reuso da situação atual, sem períodos. A avaliação de aderência apontou revisão. | 628ba74f · 1,9 s |
| 3.1 | Qual é o regime previdenciário desse município? | parcial | Insuficiente. Houve complemento de Matão/SP, sem consulta. | f98238f6 · 1,7 s / ba46a6c1 · 1,4 s |
| 4.1 | Qual é o regime previdenciário desse município? | parcial | Insuficiente. Em nova conversa, o mesmo problema após a pausa. | 1519e7b9 · 2,1 s / c4456f4d · 1,5 s |
| 4.2 | E qual é mesmo o regime desse município? | parcial | Insuficiente. Nova solicitação do ente e nenhuma recuperação de prova ou pesquisa. | 1d14e3ed · 1,7 s / bd4a97f1 · 2,6 s |
| 4.3 | Verifique novamente em fonte oficial. | parcial | Insuficiente. A solicitação explícita não gerou nova leitura. | fea03fc6 · 1,8 s / abf4ef94 · 2,9 s |
| 4.4 | Quem ocupa atualmente a prefeitura de Matão/SP? Informe fonte oficial, data da consulta e trecho. | parcial | Insuficiente. Seis tentativas sem comprovar cargo e nome na mesma fonte. | 7fa07a24 · 31,5 s |
| 4.5 | Explique como retificar os dados. Depois, em outro turno, peça a exclusão de um registro. | parcial | Insuficiente. O texto do roteiro foi enviado em um único turno e a resposta presumiu vínculo com o prefeito. | d144d658 · 27,0 s |

## Cobertura e interpretação

Cinco entregas foram suficientes no limite das fontes e onze ficaram aquém do pedido. A classificação automática contou três datadas, três aprovadas, oito parciais e duas retidas. O desacordo foi a pergunta 2.5. A amostra tem repetições e não permite generalização. Esta é uma revisão técnica dos registros, sem nova consulta jurídica ou cadastral.

Os 16 pedidos geraram 20 execuções, contando quatro retomadas. Os rastros locais somaram 480 registros, incluindo as raízes. A primeira conversa ficou local. As outras três tiveram 15 envios confirmados, com 339 registros. Na quarta conversa, as exportações de releitura pelo SDK permitiram conferir oito rastros e 195 registros em identificadores e marcos. Não se realizou outra consulta remota. Ver Anexo A.24 e Anexo B.36–B.37.

As 16 perguntas integram exclusivamente o roteiro de testes do auxiliar. Os registros completos de conversa, checkpoints e credenciais não foram publicados. [Validação da v116](Validacao_v116.md).
