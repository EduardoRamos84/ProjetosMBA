# M01.D02 · Continuidade do custeio e preservação da v140

**Revisão de 22/12/2026 · ProjetosMBA · Conversa de referência v140_R2**

A revisão manteve a numeração v140 e os dois pontos de entrada do agente. Os notebooks de atendimento e os auxiliares continuam em sessões separadas. A base da comparação é o [estado anterior da distribuição](https://github.com/EduardoRamos84/ProjetosMBA/tree/b9183b359add7793e82df034b8d201e39e136090/M01_D02).

## Resultado da reprodução local

As três perguntas foram repetidas sem reformulação. O grafo do Bloco 40 usou as decisões de triagem gravadas, os dados de identificação e de regime da conversa e uma cópia do quadro anual da API CADPREV associado ao terceiro turno. A rede externa foi bloqueada. A simulação de entrada dos serviços manteve ativos o roteamento, a delegação cadastral, a conferência e o controle de entrega.

| Pergunta | Execução original no Colab | Reprodução local da revisão |
|---|---|---|
| Qual o regime previdenciário de Piracicaba/SP? | Aprovada | Aprovada. Resposta preservada, com RPPS desde 13/10/1967. |
| E a contribuição patronal em 2026? | Parcial. Pediu novamente o ente sem consultar o custeio. | Aprovada. Plano Financeiro e Plano Previdenciário com 22,00% cada, compostos de 19,70% do ente e 2,30% da taxa de administração. |
| E a dos servidores ativos? | Parcial. O agente havia lido os dois percentuais e perdeu os valores na redação. | Aprovada. Servidores ativos com 11,00% no Plano Financeiro e 11,00% no Previdenciário. |

O segundo turno original não obteve a patronal. O quadro completo gravado no terceiro turno, em 22/12/2026 às 01h19min53s de Brasília, permitiu reproduzir essa consulta. A sequência foi executada com o cache disponível e também com um banco temporário vazio, simulando a resposta da API a partir do mesmo quadro. Esses percentuais são dados declarados no DRAA. A vigência jurídica ficou sem verificação.

Em outra verificação, a proposta recusada do terceiro turno passou pela conferência com as mensagens originais das ferramentas. A entrega recuperou 11,00% por plano, a referência da API e a do arquivo 23 do CSV. Os horários de envio gravados nas duas bases diferem em três horas. A saída registra essa diferença sem presumir a identidade dos envios.

## Mudanças no atendimento e na validação

1. O supervisor usa a identificação confirmada na própria conversa, o exercício e o grupo da consulta autorizada. A memória não fornece percentuais. O segundo pedido consulta o grupo do ente e o terceiro muda para ativos.
2. Com o pedido definido e nenhuma leitura, o supervisor pode solicitar uma única consulta dirigida antes de concluir. Uma chamada já iniciada impede nova tentativa por esse mecanismo. O controle de delegação e as regras de contingência permanecem ativos.
3. A conferência usa os campos e as fontes do próprio turno. Verifica os identificadores das chamadas, município, UF, CNPJ, exercício, categoria, planos, componentes e referências. Uma citação recusada não valida o texto proposto. Se houver evidência suficiente, a conferência reconstrói a resposta e conserva a ressalva de vigência uma vez.

A rota direta se limita a solicitações cadastrais simples com os dois planos completos. As demais situações seguem o tratamento geral, inclusive pedidos normativos, ambiguidades, falhas de fonte e conflitos. O agente não recebeu respostas específicas por município.

Na 40.6B, o auxiliar permite consultar a origem do quadro, o número de leituras vinculadas e a situação da entrega. Se a validação identificar uma referência recusada ao produzir uma resposta sem fontes, a auditoria registra posição, rótulo e SHA-256, sem copiar a prosa rejeitada nem parâmetros de URL. Na execução original a referência exata não foi gravada. Esse diagnóstico foi verificado com uma citação sintética.

## Conferência P110

| Medida por arquivo | Cada principal | Cada auxiliar |
|---|---:|---:|
| Células | 1.202 | 411 |
| Células de código | 383 | 134 |
| Controles preservados, com as mesmas opções e valores | 717 | 422 |
| Links internos conferidos | 507 | 228 |
| Destinos internos ausentes | 0 | 0 |

Os identificadores, a ordem, os tipos, as definições, os metadados, os contadores e as saídas foram confrontados com cada original. A cópia de atendimento em uso no Drive conservou as três células com saídas. A versão de distribuição do GitHub continua sem essas saídas. As células alteradas têm conteúdo correspondente entre os dois principais e entre os dois auxiliares.

Os quatro caminhos foram inicializados em sessões locais isoladas, cada uma com apenas a pasta ProjetosMBA e serviços externos desativados. Foram verificados o pacote do servidor, a preparação de três arquivos compactados, os oito CSVs, a 40J com atendimento desligado, a 41A e os controles do auxiliar, incluindo 40.6A, 40.6B e 41.1. Os dois auxiliares distinguiram as três entregas originais das três reproduzidas sem alterar os bancos. O acervo vetorial externo não foi exercitado.

## Evidências e repetição

Os 724 testes automatizados passaram. A demonstração sem chaves também passou nos 36 testes que executa. O teste DS-05 provoca intencionalmente uma falha no cenário B para conferir o registro como inconclusivo. Os 28 casos específicos de memória e custeio estão incluídos no total. Há controles de outra conversa, troca de município, homônimos, ano incompatível, ausência de dados, autorização negada, divergência entre fontes, soma inconsistente e referência inválida. Os cenários simulados não medem a qualidade de novas respostas de provedores externos.

Na pasta de código, com as dependências locais instaladas, execute os comandos a seguir.

```bash
python -B conferir_projeto.py
python -B validar_suite.py memoria_ente custeio_conversa
python -B validar_suite.py
```

Caso o notebook de atendimento já contenha saídas no Drive, use `python -B conferir_projeto.py --em-uso` para relatá-las. A conferência mantém os 300 originais da v140 verificáveis, 295 em uso e 5 no arquivo de preservação. O manifesto original e os 55 itens do E3 continuam preservados. O manifesto da revisão cobre 12 arquivos em uso.

Os testes distribuídos usam dados fictícios. Os bancos da conversa e o cache pessoal ficaram fora da entrega. A reprodução com esses arquivos privados foi um ensaio local separado. Não houve nova execução conectada no Colab, chamada paga, medição de tokens da revisão ou validação remota no LangSmith.

Para comparar com a execução original, encerre eventual servidor pela 40L, reinicie a sessão, execute a inicialização comum e use na 40J um nome novo, como `v140_R2_reteste`. A execução conectada pode gerar custos. Depois do encerramento, consulte o mesmo nome na 40.6B do auxiliar.
