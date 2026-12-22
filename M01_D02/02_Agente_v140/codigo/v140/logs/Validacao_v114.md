# M01.D02 · Validação da v114

Eduardo Andrade Ramos · Fase 5 · Aula 7 · 20 de dezembro de 2026

[Início do principal](https://colab.research.google.com/drive/1QGQky68e0QimQs6Dl9ukr8UN0pzttwGv#scrollTo=inicio19) · [35K](https://colab.research.google.com/drive/1QGQky68e0QimQs6Dl9ukr8UN0pzttwGv#scrollTo=b35k-codigo) · [Auxiliar](https://colab.research.google.com/drive/1uOxkrhqGsEFuQQ0lBFD3fUvGpRhepOHp#scrollTo=aux-inicio) · [35.6](https://colab.research.google.com/drive/1uOxkrhqGsEFuQQ0lBFD3fUvGpRhepOHp#scrollTo=lab35-6-codigo) · [Drive](https://drive.google.com/drive/folders/1sx-cNrBagKSq76mtrlFg2spe0-Vw8Xg3) · [Análise da v113](Analise_v113.md)

## Como conferir o resultado local

Na 35J, o registro local vem ligado e o envio ao LangSmith vem desligado. Uma conversa nova com os modelos pode consumir APIs pagas. Quem só quer rever uma conversa persistente pode ir da inicialização diretamente à 35K.

| Campo da 35K | Valor para rever a sessão completa da v113 |
|---|---|
| VERSAO_TRACE_35 | v113 |
| CONVERSA_TRACE_35 | perguntas_v113_35_2 |
| TRACE_ID_35 | Vazio para ver vários turnos |
| ULTIMOS_35 | 20 inclui os 12 turnos da conversa |
| FORMATO_SAIDA_35 | Texto simples, Estruturado ou Ambos |
| MOSTRAR_TEXTOS_35 | True em sessão privada. Limpar as saídas antes de compartilhar |
| DETALHAR_35 | False para leitura direta. True para ver intenções, delegações e leituras |
| LER_LANGSMITH_35 | False |
| EXPORTAR_EVIDENCIAS_35 | False para somente leitura. O padrão True grava os pacotes técnicos locais |

O texto e os cartões usam a mesma auditoria. A versão estruturada inclui o painel de rastreamento se os registros existirem. Sem rastros, a conversa persistida ainda permite exibir as perguntas, respostas e fontes. Sem conversa persistida, o painel de rastros pode mostrar as medidas disponíveis, sem inventar o texto original. O uso da pasta de conversas aqui é exclusivo da avaliação.

Para outra sessão da v114, voltar à versão atual e deixar o nome vazio para usar o da 35J. No auxiliar, a 35.5 produz a amostra, a 35.6 permite avaliar e a 35.7 retoma pausas ou encerra. A leitura remota opcional exige um rastro já enviado e credencial da sessão.

## 240 testes locais aprovados

| Grupo | Total | O que foi verificado |
|---|---:|---|
| Roteamento e regressão | 94 | Autorizações, 144 combinações, entradas de referência, proteção, escopo, evidências, abertura, fila e serviço |
| Plataforma e observabilidade | 50 | Execução pareada, exportação, painel, integração e pesquisa vetorial |
| Continuidade e avaliação | 80 | Independência, titulares, qualidade, turnos, avaliação e retomada |
| Blocos 30 a 35 | 8 | Fluxos do principal, serviço próprio do auxiliar e auditoria documental do Bloco 34 |
| [Controles específicos da v114](../validacao/verificar_local_114.py) | 8 | Três formatos, ocultação, integridade, escopo geral e específico, ambiguidade e interação sem pesquisa |

Nos testes do serviço, o servidor LangGraph e o cliente local se comunicaram na própria máquina. Modelos e provedores externos foram simulados. A prova pareada passou após a correção do diretório temporário do ensaio para reproduzir a pasta persistente e a atualização da verificação da mensagem de bloqueio. Os testes continuam separados do principal.

O principal tem 752 células e o auxiliar, 164. As três células separadas da antiga 35M foram incorporadas ao conjunto da 35K. Conferiram-se os identificadores e links internos, as referências entre os notebooks, os módulos Python e a sintaxe de 291 células Python. Duas células de instalação usam a diretiva %pip do Colab.

## Verificações adicionais, fora da contagem

- A célula 35K foi executada nos três formatos com cópias privadas dos 12 turnos e rastros da v113. O cliente remoto e a conexão de rede foram impedidos no ensaio. Cada execução reuniu 12 pacotes. A saída simples veio sem painel. A estruturada apresentou 12 cartões e o painel local. A opção Ambos produziu as duas saídas. A consulta funcionou também depois da retirada dos rastros na cópia temporária.
- Uma amostra controlada do auxiliar percorreu a sequência 35.1 a 35.7. A exportação da 35.6 preservou o identificador do rastro. O teste verificou a ligação com o histórico local.
- T04 da v113 passou novamente pelo grafo com intenção e evidência gravadas. O contrato aceitou a resposta sobre Piracicaba/SP com a fonte do primeiro turno e a referência de 04/12/2026. Sem antecedente, o grafo pediu ente e UF e não chamou ferramentas.
- T02 e T10 geraram propostas de consulta oficial em escopo geral. T08 gerou plano para DRAA de 2026 por plano e leitura do art. 48 da LC 932/2017. Os planos foram verificados sem consultar provedores. A pesquisa e o conteúdo final desses três casos exigem nova validação com serviços reais.

A releitura dos registros históricos não altera o resultado da v113. Não houve chamadas pagas, envio, consulta nova ao LangSmith ou execução da v114 no Colab pelo assistente. Continuam pendentes a comparação controlada 33H × 35J e a conferência humana de suficiência das fontes.
