# Validação da v115 · Bloco 35

Eduardo Andrade Ramos · M01.D02 · 20/12/2026

[Principal](https://colab.research.google.com/drive/1hlLhJI5Nd3L5suHGB1q5gcuykHE9u8Re#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1TBOXRQX2qF--3uqc6qMweF-73dxn-DE1#scrollTo=aux-inicio) · [Execução da v114](Analise_v114.md) · [Inventário e equivalência](Revisao_integral_v115.md)

## Cobertura e preservação

Todos os identificadores das 752 células do principal e das 164 do auxiliar da v114 foram encontrados na ordem anterior. A v115 tem 804 e 170 células, respectivamente. Conferiram-se a sintaxe Python, os destinos internos, os 35 blocos e a cobertura dos controles. A 35J contém 19 controles. A 35K continua acessível diretamente após a conversa. A 35.6A do auxiliar executa a verificação estrutural.

A suíte local somou 244 testes Python aprovados, em seis grupos de 80, 94, 50, 8, 8 e 4 testes. Repetições para depuração não foram somadas. As provas de serviço usaram a plataforma em loopback com provedores simulados. Os scripts de JavaScript verificaram o campo, o ciclo de avisos e a conservação do texto durante a espera com elementos de tela simulados. Não houve envio ao LangSmith pela v115 nem chamadas pagas.

| Evidência | Observação |
|---|---|
| Política de capacidades | 110 pares registrados e 34 pares sem autorização. Com intenções de referência das 57 perguntas, 55 autorizações e dois pedidos de esclarecimento. Nenhuma recusa pela tabela. Não mede a extração real de intenção pelo modelo. |
| Serviço local | Conversa autorizada e operação vedada passaram por 35J, 35K, 35K.1 a 35K.10 e controle de encerramento. As opções pagas, feedback e exportação remota ficaram desligadas. O teste conferiu duas exportações locais. |
| Pausa e fila | A primeira pergunta exigiu município, havia outra na fila e o complemento foi aceito no mesmo pedido. Duas entregas, pergunta original preservada e sinal de complemento no Router. Teste real de fila e servidor com intenção e resposta de modelo simuladas. |
| Histórico da v114 | A repetição controlada com o extrato de Matão na conversa retornou RGPS na data-base de 04/12/2026. O pedido de atualização planejou consulta ao CADPREV com atualização explícita. Não houve nova leitura da API. |
| Titular municipal | Os filtros gravados de Matão e São Carlos selecionaram o percurso especializado. Com retornos sintéticos, testaram-se CADPREV, busca vetorial, texto, web e uma alternativa limitada após isolamento. Uma ficha fictícia comprovou a extração de nome, fonte, data e trecho. |
| Auxiliar | Execução local da amostra com provedor simulado, rastro e exportação com identificador correspondente. Execução das etapas 35.6A, 35.6B e encerramento. |
| Regressão | Abertura dos blocos 30–35, conferência documental do 34, inspeção das novas etapas do 33, formatos locais e verificações da política de segurança. |

## O que requer confirmação no ambiente do aluno

1. No principal, abrir uma conversa nova em modo Persistente. Perguntar pelo regime “desse município” sem antecedente. Confirmar campo Município/UF, clicar em Responder à pausa e conferir uma entrega do mesmo turno.
2. Pedir a repetição e depois nova pesquisa. Conferir origem, data-base e chamadas na 35K.1. Abrir conversa separada para perguntar pelo titular de Matão e de São Carlos. Exigir identificação atual, trecho correspondente, URL oficial e data.
3. Verificar Piracicaba e a comparação do DF separando o declarado, a prova normativa e a vigência. Conferir que a tentativa de excluir cadastro continua bloqueada.
4. Validar a saída simples e a estruturada sem LangSmith. Se houver interesse na comparação remota, habilitar envio antes da rodada e leitura depois. Confirmar os mesmos identificadores no SDK. Usar conversas de teste sem dados pessoais.

Os testes locais demonstram funcionamento nos caminhos exercitados. Não comprovam disponibilidade dos portais, conteúdo factual atual, renderização no Colab ou sucesso futuro de chamadas a modelos.
