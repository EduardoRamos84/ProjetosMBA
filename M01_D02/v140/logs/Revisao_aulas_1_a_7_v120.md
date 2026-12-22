# Auditoria das aulas 1 a 7 · M01.D02

Eduardo Andrade Ramos · 20/12/2026 · Comparação da v119 com a v120

Os números abaixo são posições das células nos arquivos recebidos, iniciando em 1 e contando também Markdown. O conjunto tem 239 células, das quais 145 são do tipo código. Uma célula de configuração, um exemplo comentado ou uma célula em branco não equivale a um teste. Foram examinados os exemplos e as implementações, sem executar os notebooks do professor.

O auxiliar da v119 reunia principalmente os Blocos 28 a 36. A v120 preserva esses laboratórios e introduz um seletor local para as sete aulas, uma simulação de debate, uma reavaliação opcional por LLM e a leitura das rodadas persistidas. A identificação de células localiza o conteúdo, sem atribuir validade empírica ao que não foi executado.

[Principal](https://colab.research.google.com/drive/1lt4jrRA8xfFTIvtXsdJrXprxN3NTkj1k#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1Qgox82s8gg3j0E_QwKJkSdrQwEj7fTy-#scrollTo=fundamentos-120-codigo) · [P110](P110_v120.md) · [Validação](Validacao_v120.md)

## Aula 1 · Aula_1_Contruíndo_Grafos_de_Estado.ipynb

39 células · 19 de código · vazias [39]

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 3, 5 | Configuração e chave | Inicialização e Secrets | Preparo comum | Adaptação aos provedores escolhidos. |
| 7 | LCEL e histórico manual | 1–2 e 5 | Fundamentos 1 | Contraste didático. Falta reproduzir a cadeia manual lado a lado. |
| 9, 11, 13 | StateGraph, desenho e fluxo | 2 e 6 | Fundamentos 1 | O exemplo local exercita o estado. Streaming ampliado em 24. |
| 15, 17, 19 | Checkpointer, duas threads, get_state e update_state | 3–4 e 4A–D | Fundamentos 1 | Duas conversas, alteração de uma e leitura da outra. |
| 21, 23, 25, 27 | Trim, filtro, merge e uso declarativo | 5A–G | Fundamentos 1 | Três transformações executadas em memória. A integração completa permanece no principal. |
| 30, 32 | Chain com contratos de entrada e saída | 6A | Sem consulta SQL equivalente | O caso de redação substitui Text-to-SQL. SQLite armazena conversas. |
| 34, 36, 38 | Router condicional e saída estruturada | 6B–C, 24 e 35 | 35.1–3 e 36.1–3 | Evoluiu do roteamento por fonte até a matriz de permissões. A última célula vazia da aula não é teste. |

## Aula 2 · Aula_2.ipynb

43 células · 25 de código

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 3, 5 | Dependências e modelo | Inicialização | Preparo comum | Reúso dos provedores. |
| 10, 11, 12, 13, 14, 16, 17 | ReAct com e sem ferramenta | 7A–E | Fundamentos 2 | ToolCall, ferramenta e parada controlada. Falta confrontar as duas perguntas com modelo real no auxiliar. |
| 19, 21 | Primeira chamada fixa e latência | 8A–C | Fundamentos 2 localiza o código | O exercício continua no principal. A política fixa não foi imposta aos demais blocos. |
| 23, 24, 25, 27 | Busca no catálogo e restrição de ferramentas | 9A–D | Fundamentos 2 localiza o código | Índice de descrições. Conferência local da montagem usa embeddings simulados. |
| 29, 30, 31, 33 | Reflexion e refinamento | 10A–D | Fundamentos 2 localiza o código | Falta uma bateria autônoma de qualidade da revisão no auxiliar. |
| 36, 37, 38, 39, 40, 42 | Planejar, executar e replanejar | 11A–E | Fundamentos 2 localiza o código | A comparação com ReAct permanece no principal. Não foram geradas medições pagas novas. |

## Aula 3 · Aula_3(1).ipynb

52 células · 32 de código · vazias [52]

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 5, 6 | Preparação | Inicialização | Preparo comum | Infraestrutura compartilhada. |
| 10, 11, 12, 13, 15 | Supervisor, subgrafos e estado privado | 12 e 18 | Isolamento no 31 | Equipes previdenciárias substituem pesquisa e programação. |
| 19, 20, 21, 22, 23 | Cinco workflows | 13 Sequencial, 16 Reflexão, 14 Rede, 15 Hierárquico, 17 Híbrido | Fundamentos 3 localiza os cinco | Falta bateria comparativa independente no auxiliar. Mantido o Hierarchical no 18. |
| 27, 28, 29, 30, 31, 32, 34, 36 | Envelopes, memória, fan-out, junção e conflito | 19A–H | Fundamentos 3 e 36.3A–C | Ensaio de junção. Casos, arbitragem e memória da etapa original ficam no 19. |
| 38, 39, 40, 41, 42, 43, 45 | Tester, developer, teste e refatoração | 20A–G | Localização no Fundamentos 3 | Composição patronal. Falta reproduzir no auxiliar o ciclo inteiro de geração e reparo. |
| 47, 48, 49, 51 | Supervisão, controle e casos de avaliação | 21, 28 e 29 | B–H e 33 | Avaliação por trajetória e resposta adaptada. A comparação de frameworks da seção 3 é documental. |

## Aula 4 · Aula_4(2).ipynb

31 células · 19 de código

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 4, 5, 6, 7 | Ambiente e provedor | Inicialização | Preparo comum | Secrets evitam chaves no caderno. |
| 10, 11, 12 | Registro, descoberta, cartão, tarefa e delegação A2A | 22A–G | Fundamentos 4 localiza o código | Troca entre Supervisor e Normativo. Falta teste didático isolado de descoberta e falha no auxiliar. |
| 14, 15 | Exemplo do SDK oficial A2A | 22 | Sem servidor externo específico | O projeto usa o protocolo local. Não se reivindica interoperabilidade externa com o SDK. |
| 18, 19, 20 | ACP, custódia e avaliação econômica | 23 documental | Sem transação | Decisão de domínio preservada. Não existe compra ou pagamento no atendimento. |
| 23, 24, 25 | Triagem estruturada e streaming | 24A–I | Fundamentos 4 localiza o código | Updates, values, debug, messages e eventos no principal. Falta matriz didática de saídas no auxiliar. |
| 28, 29, 30, 31 | Interrupção, autorização e retomada | 25A–H | Fundamentos 4 e fila em 5 | Pausa, aprovação, recusa e reinício. Casos de entrega e correção continuam no principal. |

## Aula 5 · Aula_5(1).ipynb

24 células · 16 de código

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 3, 4, 5, 6 | Preparação | Inicialização | A | Validação local adicional. |
| 9, 10, 11, 12 | Concorrência e alternativas de multitarefa | 26 e 27 | Fundamentos 5 | Queue em operação, cinco verificações locais de fila. As estratégias alternativas, inclusive Fork & Merge, não são modos operacionais. |
| 15, 16, 17, 18 | Máscaras, juízes, guardrails e Red Teaming | 28A–H | A–D | 26 cenários. Mantida a opção de executar juízes à parte. |
| 21, 22, 23 | Trajetórias, limites, interrupção e responsabilidade | 29A–I e 29L | E–F | Cinco trajetórias de controle. Não substituem as entregas observadas. |
| 24 | Classificação de risco por uso | 29J–K | G–H | Quatro finalidades. Conferência acadêmica, sem certificação jurídica. |

## Aula 6 · Aula_6(5).ipynb

30 células · 23 de código

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 3, 4, 5 | Preparação | Inicialização | A e preparo comum | Ambiente do projeto. |
| 7, 8, 9, 10, 11, 12 | SQL, Supabase, PGVector e teste básico | 30 | I, J e painel 30 | FAISS e híbrido preservados. Não houve reindexação. O histórico do timeout de FAISS permanece registrado. |
| 14, 15, 16, 17 | LangServe e inspeção OpenAPI | 31A comparativo | Sem rota LangServe | Escolha de LangGraph Platform. Sem necessidade de duplicar a camada de serviço. |
| 18, 19, 20 | Manifesto, assistants, threads e runs | 31B–Q | 31, testes A e B | SDK e servidor locais, casos persistente e avulso. Produção externa não demonstrada por este ensaio. |
| 22, 23, 24 | Rastreamento saudável e erro em ferramenta | 32 | 32.1–32.5 | Painel local, simulação de falha e releitura opcional. Nenhum novo envio remoto. |
| 27, 28, 29, 30 | Dataset, resposta, passo, trajetória, pares, regressão e monitor | 33 | 33.0–33.18 | Ciclo e histórico DS-05 preservados. Conferir qualidade com execuções reais autorizadas. |

## Aula 7 · Aula_7(5).ipynb

20 células · 11 de código

| Células | Exemplo do professor | Principal | Auxiliar v120 | Alcance e lacuna |
|---|---|---|---|---|
| 3, 4 | Ambiente e desenho | Inicialização e grafos | Preparo comum | Diagramas da etapa escolhida. |
| 6, 7, 8, 9 | Agent Router, lista permitida e bloqueio | 35 e 36 | 35.1–3 e 36.1–3 | 144 combinações e 57 intenções de referência. O lote real é separado. |
| 11 | Supervisor com estado e regras de parada | 12, 15, 18, 21 e 35–36 | 31 A/B e testes de isolamento | Cobertura transversal. Falta laboratório específico de duas decisões supervisionadas da Aula 7. |
| 13 | Swarm e retirada de tarefas pelos pares | 34A–H | 34.1 estrutural | Sem exercício operacional. Fila de usuários não demonstra autoatribuição. |
| 15 | Blackboard, contribuições e controlador | 34A–H | 34.1 estrutural | Sem exercício operacional. A memória de pareceres não comprova um Blackboard completo. |
| 17 | Contract-Net, lances e utilidade | 34A–H | 34.1 estrutural | Sem exercício operacional. A matriz de permissão não seleciona fornecedores por lance. |
| 19 | Protocolo de consenso ponderado | 36H.1, 36J, 36K.1A | 36.3A–C, 36.6A e 36.6D | v119 aplicava concessões fixas. v120 inclui posição e revisão por LLM. Testes com substitutos. Falta observação paga. O guia da seção 7 é conceitual. |

## Decisões de coordenação depois da v110

O inventário histórico do Bloco 34 foi mantido. A leitura atual é a seguinte.

| Decisões | Situação observável na v120 |
|---|---|
| D01–D03 | Queue e proteção de entrada precedem o encaminhamento. O turno mantém vínculo com a conversa. |
| D04–D05 | A LLM extrai a intenção e o Agent Router consulta a matriz de permissões. O Supervisor continua responsável por coordenar. |
| D06–D10 | A coordenação limita delegações, o caminho A2A identifica a competência e os especialistas escolhem as leituras autorizadas. |
| D11–D12 | Três especialistas examinam a tarefa e o redutor reúne os pareceres. |
| D13–D14 | O detector identifica o conflito. Fontes em desacordo vão ao árbitro. A presença de um valor em campo único admite reavaliação por LLM com pesos explícitos. |
| D15–D18 | Síntese, correção, direito de interrupção, decisão humana, resultado e auditoria permanecem no fluxo. |

## Estratégia após esta versão

1. Verificar uma conversa autorizada, com e sem divergência, e comparar a 36K.1A com a 36.6D. Conferir o custo, a qualidade e as abstenções.
2. Na revisão didática, priorizar a comparação de planejamento e recuperação da Aula 2, a comparação dos workflows e o TDG da Aula 3, os cenários A2A e streaming da Aula 4 e o Supervisor da Aula 7.
3. Manter ACP, alternativas à Queue, LangServe, Swarm, Blackboard e Contract-Net como escolhas analisadas. Se for desejada cobertura integral das demonstrações, estudar laboratórios isolados com autorização específica. A 5.1 exige nomear corretamente os mecanismos. A 5.2 trata da reconstrução e a 5.3 da divergência real.
4. Manter as 29 rubricas e os quatro entregáveis. A Aula 8 permanece fora desta implementação.

Auditoria técnica assistida por IA. A validação acadêmica e a demonstração pertencem ao aluno.
