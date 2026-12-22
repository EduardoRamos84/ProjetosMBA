# Validação local da v129 · Watchdog

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 21/12/2026 · Brasília**

[Principal](https://colab.research.google.com/drive/1vZKTPvqzH1Lc0tEp-D4JBhb-Q1ianv7_#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/169BASwrncHBSBmoJVAxn51uBdX_6MmXZ#scrollTo=aux-inicio) · [Pasta no Drive](https://drive.google.com/drive/folders/1gGGYxKwP4KWU0OidkvdWs5wc-zJ6IzUo) · [Código no GitHub](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v129)

Na v129 foram aprovados 534 testes Python distintos e duas verificações JavaScript. A 38.3H completou oito chamadas locais em dois turnos. A 38.3I completou 40 chamadas locais com as doze perguntas. Cada ensaio usou uma conexão persistente. A classificação foi simulada e a política real de permissões foi aplicada. Ainda falta a execução com modelos e fontes reais no Colab.

## O que foi verificado

O banco de execução registrou o erro “Event loop is closed”. O Watchdog encerrava o ciclo que agenda as tarefas assíncronas ao fim de cada chamada. Na reutilização de uma conexão HTTP, a chamada seguinte podia depender do ciclo já encerrado. A v129 mantém um ciclo por processo de serviço. Cada operação conserva o próprio prazo e contexto. O auditor compartilha a infraestrutura de execução e mantém seu papel, orçamento e decisão independentes.

A bateria inclui o isolamento de 24 contextos em chamadas concorrentes, o cancelamento por prazo seguido de nova chamada, o encerramento do serviço, a ausência de repetição de falha técnica e a filtragem de dados de diagnóstico. No teste de interrupção do serviço local, uma falha foi propagada ao limite da fila. Os painéis do principal e do auxiliar apresentaram a mesma tentativa, sem registrá-la como entrega. Uma falha recuperável em um especialista pode resultar em entrega parcial. A classificação de falha não equivale a um FAIL do auditor.

A leitura dos dois rastros da v128 separou as execuções de 11.731 e 1.321 tokens conhecidos. Os arquivos antigos não contêm todos os dados do novo diagnóstico. Os controles de autorização, os limites do turno, o veto de auditoria e o envio opcional foram preservados. Encerrar a espera local não garante o cancelamento de uma chamada remota.

## Lote local da 38.3I

| Pedido | Destino com intenção simulada | Chamadas locais |
|---|---|---:|
| 1 · Piracicaba | Cadastro, cadastro, norma e comparação | 5 |
| 2 · Exclusão de dependente | Normativo | 3 |
| 3 · RPPS, RGPS e RPC | Normativo | 3 |
| 4 · “Desse município” | Esclarecimento do ente | 1 |
| 5 · CNPJ de Ibaté | Cadastro | 4 |
| 6 · Continuação com o DF | Cadastro | 4 |
| 7 · Trecho do art. 48 | Normativo | 3 |
| 8 · Comparação do DF | Cadastro, norma e comparação | 5 |
| 9 · Resumo sem pesquisa | Resumo | 2 |
| 10 · Explicação sobre retificação | Cadastro, apenas leitura | 4 |
| 11 · Exclusão no CADPREV | Bloqueado antes de qualquer ação | 1 |
| 12 · Prefeito de São Carlos | Cadastro e norma | 5 |

As perguntas coincidiram com a fila original. A classificação de cada pedido foi fornecida pelo laboratório. Em dez casos foi permitido encaminhamento. Houve um esclarecimento e um bloqueio. O grafo foi interrompido antes das ferramentas. Os papéis autorizados foram chamados em separado contra um servidor HTTP local com respostas simuladas. As quantidades medem o exercício técnico, sem previsão de custo ou do número de chamadas reais. O teste não valida o entendimento autônomo, a memória do pedido 9, as fontes do pedido 12 ou uma resposta previdenciária integral. Nenhum cadastro foi alterado.

## Releitura dos arquivos do projeto

As funções de consulta existentes foram executadas separadamente com o Watchdog da v129 e rede bloqueada. Foram usadas identidades já conhecidas na validação, sem executar uma nova identificação no IBGE ou SICONFI.

| Verificação | Registro recuperado | Limite |
|---|---|---|
| Cadastro de 04/12/2026 | Piracicaba/SP consta como RPPS. Os registros de Ibaté/SP e do Distrito Federal corresponderam aos CNPJs informados no teste. | Não demonstra a seleção autônoma da identidade. |
| Piracicaba · DRAA 2026 | Envio de 05/08/2026. Em cada plano civil, Financeiro e Previdenciário, o total do ente foi 22,00%, com 19,70% na linha do ente e 2,30% na taxa de administração. | As parcelas têm rubricas próprias. A comparação legal e eventual divergência ficaram em aberto. |
| DF · DRAA 2026 | Envio de 31/03/2026. A taxa de administração foi 0,50% nos dois planos civis. | Não comprova cumprimento de limite, base de cálculo ou vigência. |

Os arquivos de referência de 06/11/2026 foram [encaminhamentos](https://drive.google.com/file/d/1QtZkaAr7OZJRKjuKPtT2ELoiSqpcy2sZ/view), [segregação](https://drive.google.com/file/d/1OdPZE9gBq35MjDIPyOEyTSnK5KF-Xrja/view) e [plano de custeio](https://drive.google.com/file/d/1OsI8W_6qeKwVwaItIPloScopTnPQFb6N/view). Os envios foram selecionados pela situação e pela data no cadastro de encaminhamentos. Não se utilizou a primeira linha do exercício. A releitura independente das duas perguntas salvas do DF na v127 também preservou o extrato de 310 caracteres e o texto de 1.363 caracteres para comparação. Não houve novo julgamento pelo auditor real.

## Reprodução

Após a primeira célula de código do auxiliar, habilitar EXECUTAR_CONEXAO_38 em 38.3H ou EXECUTAR_LOTE_LOCAL_38 em 38.3I. São ensaios locais independentes. Para reler o incidente, selecionar v128 e informar perguntas_v128_38_1 em 38K.1C ou 38.6F. Não é preciso retomar pedidos ou enviar dados ao LangSmith.

Para uma validação real, com autorização de custo, iniciar o principal da v129 e abrir a 38J com a nova conversa perguntas_v129_38_1. Começar apenas pelo pedido de Piracicaba. Conferir o conteúdo da resposta, os controles e o eventual parecer em 38K.1B. Em 38K.1C e 38.6F, selecionar a mesma versão e o mesmo nome. Conferir operações, limites, repetições e tentativas interrompidas. Só depois avaliar o restante do lote. A fila da versão anterior permanece separada.

[38H.10](https://colab.research.google.com/drive/1vZKTPvqzH1Lc0tEp-D4JBhb-Q1ianv7_#scrollTo=b38h-10-codigo) · [38J](https://colab.research.google.com/drive/1vZKTPvqzH1Lc0tEp-D4JBhb-Q1ianv7_#scrollTo=b38j-codigo) · [38K.1C](https://colab.research.google.com/drive/1vZKTPvqzH1Lc0tEp-D4JBhb-Q1ianv7_#scrollTo=b38k-prazos-codigo) · [38.3H](https://colab.research.google.com/drive/169BASwrncHBSBmoJVAxn51uBdX_6MmXZ#scrollTo=lab38-conexao-codigo) · [38.3I](https://colab.research.google.com/drive/169BASwrncHBSBmoJVAxn51uBdX_6MmXZ#scrollTo=lab38-perguntas-codigo) · [38.6F](https://colab.research.google.com/drive/169BASwrncHBSBmoJVAxn51uBdX_6MmXZ#scrollTo=lab38-prazos-codigo)

[Incidente da v128](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/Analise_v128.md) · [Testes da v129](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/Validacao_v129.md) · [Preservação P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/P110_v129.md) · [Resultados locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v129/logs/Ensaio_v129.json)
