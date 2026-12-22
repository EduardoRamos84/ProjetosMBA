# Validação local da v116 · Continuidade no Bloco 35

Eduardo Andrade Ramos · M01.D02 · Aula 7 · 20/12/2026

[Início do principal](https://colab.research.google.com/drive/1xn6S1Ew_S9XGRh3AqIPAz9l6Mo4TEeX3#scrollTo=inicio19) · [35J](https://colab.research.google.com/drive/1xn6S1Ew_S9XGRh3AqIPAz9l6Mo4TEeX3#scrollTo=b35j-codigo) · [35K](https://colab.research.google.com/drive/1xn6S1Ew_S9XGRh3AqIPAz9l6Mo4TEeX3#scrollTo=b35k-codigo) · [Auxiliar](https://colab.research.google.com/drive/1GOhhgd9OmyWeD8qMZ5hCP0GS54_jLhks#scrollTo=aux-inicio) · [Roteiro](https://colab.research.google.com/drive/1GOhhgd9OmyWeD8qMZ5hCP0GS54_jLhks#scrollTo=lab35-5a-codigo) · [Comparação](https://colab.research.google.com/drive/1GOhhgd9OmyWeD8qMZ5hCP0GS54_jLhks#scrollTo=lab35-6c-codigo) · [Diagnóstico da v115](Analise_v115.md)

## Preservação

Os 804 identificadores de célula do principal e os 170 do auxiliar da v115 permanecem na mesma ordem relativa. O principal continua com 804 células. O auxiliar chegou a 176 com o roteiro 35.5A e a leitura local 35.6C. A conferência de sintaxe, links internos e paridade dos controles encontrou os 35 blocos, 19 controles da 35J e dez etapas opcionais da 35K. O histórico dos blocos anteriores e a v115 permanecem disponíveis. No pacote de distribuição, autorizações de uso de provedores, envio remoto e monitor adicional ficam desligados.

## Testes locais

Passaram 260 testes distintos de Python, distribuídos em seis grupos de 80, 94, 50, 8, 8 e 20 casos. As repetições de depuração não foram somadas. O último grupo reúne cinco testes de integração e quinze de contexto e autonomia. Duas simulações adicionais em JavaScript cobriram avisos e o campo de pausa. São ensaios com dependências controladas, inclusive o serviço executado localmente. Não houve chamada paga, verificação de titular atual nem acesso ao painel remoto da v116.

| Prova | Resultado e limite |
|---|---|
| Matriz e referência | 110 autorizações, 34 recusas. As 57 intenções de referência resultaram em 55 autorizações e 2 esclarecimentos, sem bloqueio. Não mede a interpretação de um modelo ao vivo. |
| Pausa, memória e fonte | Em cinco turnos com Ibaté/SP, a retomada chegou ao cadastro. A repetição reutilizou prova vinculada ao primeiro pedido. A atualização chamou novamente a ferramenta. Histórico trouxe períodos e CRP trouxe o certificado. O serviço recebeu dados do CSV do projeto com a interface externa simulada. |
| Fila | Com duas perguntas, o complemento preservou o ID e a pergunta original do primeiro pedido. O segundo continuou na ordem da fila. |
| Proteções | Rejeitaram-se mudança de ente, UF, exercício, lote múltiplo, parâmetros extras, fonte restrita e repetição do apoio. A conversa de outro identificador não forneceu prova reutilizável. Um novo ente explícito prevaleceu sobre a memória. |
| Busca institucional | Em páginas simuladas, a navegação alcançou o gabinete pelo menu do portal e validou cargo e nome associados. A extração recusou atalhos fora do domínio no ensaio. Nada disso confirma quem exerce o cargo em Matão. |
| Principal e auxiliar | A 35J recebeu consulta e ação vedada. A 35K e suas dez opções foram exercitadas em ambiente controlado. No auxiliar, a amostra, o rastro e a exportação local compartilharam o identificador. O roteiro interativo também recebeu uma entrada simulada. A leitura 35.6C localizou as 16 posições da v115, sem ausências. |

## Reprodução dirigida

Foram reconstituídos os 16 pedidos das quatro conversas da v115 até a fronteira de despacho, com intenções gravadas e respostas controladas do classificador após o complemento. Nos casos 4.2 e 4.3 simulou-se a presença do município no histórico da sessão. Os 16 chegaram ao Supervisor. Em 1.3 e 2.3 o vigia liberou somente o CSV de apoio do mesmo ente e exercício. Em 1.4 e 2.4, o plano levou Piracicaba/SP ao CRP. Em 1.5 e 2.5 selecionou histórico. Nos turnos 3.1 e 4.1 a pausa recebeu Matão/SP. Em 4.3 a chamada levou a opção de atualização.

A reprodução não executou as 16 pesquisas nem atribuiu nota factual às saídas da v116. O teste não comprova o dispositivo da lei local, o CRP vigente ou a autoridade em exercício. P102 e P110 a P114 permanecem abertas para a execução real.

## Como conferir

No diretório que contém v116, com as dependências do projeto, execute a verificação focada com o comando a seguir. O serviço de ensaio usa modelos controlados.

~~~bash
python -m unittest -v v116.validacao.verificar_contexto_116 v116.validacao.verificar_integracao_115
node v116/validacao/verificar_avisos_95.js
node v116/validacao/verificar_pausa_115.js
~~~

Para a comparação real, consulte o Anexo C, seção C.5. Conserve os nomes das sessões e as datas-base. Registre qualidade, tempo e evidência em separado. Uma pesquisa que falha deve manter explícita a lacuna.
