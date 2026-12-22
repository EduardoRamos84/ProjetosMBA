# Validação da v133 · M01.D02

[Principal](https://colab.research.google.com/drive/14feXVyEdO8HuS82gIXNY420192iIGX1H#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1t3BfJvx2-_zAI9-FPkrAlnNn4CC299t9#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/109YYEhzBGrJWKsYTKSCvxVrhnvq5Gq_p) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v133/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/documentacao/M01_D02_Guia_40J_v133.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/documentacao/M01_D02_Guia_Auxiliar_v133.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/documentacao/Perguntas_40J_v133.txt)

[Análise da v132](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/logs/Analise_v132.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/logs/P110_v133.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/logs/Validacao_v133.md)

A versão de trabalho é a **v133**. A última execução com provedores examinada foi a **v132**, feita por Eduardo no Colab. A v133 foi testada localmente com os registros da v132 e com simulações identificadas. Faltam a execução da v133 no Colab e a conferência do SDK. Não há tempo, consumo ou novo veredito real da v133.

### Ensaios locais

A suíte de regressão com 565 testes Python e os sete novos testes passaram. As duas verificações JavaScript cobriram avisos e pausa. A bateria inclui serviços locais com modelos substituídos. Os exemplos de avaliações inconclusivas gerados por simulação não são notas do atendimento real.

A releitura abriu uma cópia fechada do SQLite em modo imutável, conferiu os nove pedidos, as respostas registradas, as leituras e o auditor histórico. O hash do banco permaneceu igual. Nos registros do turno 1, os parâmetros propostos para PDF e web passaram a incluir o art. 5º da LC 219/2008. O número de ressalvas na recomposição caiu de oito para quatro. O teste não recuperou novamente o documento. O turno 2 preservou os dois planos. No 4, a indisponibilidade ficou documentada e a alternativa foi testada com HTML simulado, inclusive rejeição de vice, data antiga, outra jurisdição e dois titulares. No 7, foi conferido o pedido histórico de leitura do art. 73.

No turno 9, dois rótulos incompatíveis foram registrados, sem abrir debate. A síntese comum e a recomposição com ressalva simulada preservaram os planos, a base declarada e o trecho da norma. Uma alteração controlada do parecer em sentido contrário continuou elegível para debate. Nenhum novo PASS foi inferido.

A comparação dos frameworks passou com o extrato real e três variações, além dos quatro exemplos independentes do auxiliar. As células 41A, 41B, 41.1 e 41.2 foram abertas separadamente após a inicialização de cada notebook. As duas releituras reconheceram o artigo do mesmo pedido em uma cópia temporária do banco. A exportação local reconheceu as 22 delegações dos rastros brutos.

Para reproduzir em ambiente local já preparado, a partir da pasta M01_D02, use uma cópia confiável e fechada da conversa da v132 e uma pasta contendo somente os nove rastros correspondentes.

```bash
python -B -m v133.validacao.reproduzir_133 CAMINHO_SQLITE PASTA_TRACE32
python -B -m unittest v133.validacao.verificar_133
node v133/validacao/verificar_avisos_95.js
node v133/validacao/verificar_pausa_115.js
```

A base privada da conversa, chaves e arquivos de cache não fazem parte do pacote versionado.

### Rubrica 5.6 · O que deve acontecer antes de pesquisar uma lei

A Aula 8, item 5, começa com um núcleo de domínio em Python e interrompe cedo o processamento de uma proposta de crédito inválida. O exemplo executável usa LangGraph. No agente previdenciário, adaptei o mesmo princípio à decisão que faltou no turno 1. Dado um extrato do DRAA, há prova suficiente para **direcionar a pesquisa** a um ato e artigo determinados?

O [núcleo de domínio](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/dominio_41.py) recebe ente, CNPJ, exercício, origem e extrato. Confere o recurso da API, vincula a identificação ao texto e exige coincidência das referências nos planos presentes. Só encaminha a pesquisa. Nem a alíquota legal, nem sua vigência podem ser deduzidas desse registro. Em caso de recusa, a pesquisa geral permanece disponível. O Supervisor preserva as restrições do usuário, a separação de entes e os controles de entrada.

| Critério | LangGraph | LangChain LCEL |
|---|---|---|
| Unidade de composição | Nó de um StateGraph com estado tipado | RunnableLambda em sequência |
| Controle de falha | Arestas condicionais levam ao nó de recusa | RunnableBranch escolhe a continuação ou a recusa |
| Memória da decisão | Campos do estado e percurso por nó | Dicionário atualizado em cada etapa |
| Manutenção | O desenho torna visíveis os retornos e pontos de supervisão | A cadeia fica curta para uma decisão linear e ganha aninhamento a cada desvio |
| Uso escolhido | Caminho da 40J, com o Supervisor e a auditoria existentes | Contraprova independente e execução isolada na 41B |

Os [dois adaptadores](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v133/padroes_41.py) usam o mesmo núcleo. A cadeia LCEL é uma implementação própria do LangChain, sem invocar o grafo. Os dois frameworks pertencem ao mesmo ecossistema e compartilham bibliotecas. O enunciado cita CrewAI como exemplo. A escolha de LCEL permite comparar código executado com as dependências disponíveis e manter o teste sem provedor.

| Entrada local | LangGraph | LangChain LCEL | Decisão |
|---|---:|---:|---|
| Extrato real da v132, turno 1 | 6 etapas | 6 etapas | Direcionar à LC 219/2008, art. 5º |
| CNPJ retirado | 3 etapas | 3 etapas | Recusar antes de extrair |
| Exercício diferente da origem | 3 etapas | 3 etapas | Recusar antes de extrair |
| Artigos diferentes entre planos | 5 etapas | 5 etapas | Recusar antes de preparar o alvo |

O primeiro percurso recebe, valida, extrai, concilia, prepara e emite. As demais entradas derivam de alterações controladas no mesmo extrato. Com CNPJ ausente, por exemplo, o sistema recebe, valida e recusa. A [41.1](https://colab.research.google.com/drive/1t3BfJvx2-_zAI9-FPkrAlnNn4CC299t9#scrollTo=lab41-1-codigo) também oferece uma amostra fictícia independente. A [41B](https://colab.research.google.com/drive/14feXVyEdO8HuS82gIXNY420192iIGX1H#scrollTo=b41b-codigo) lê o pedido registrado. O ensaio comparou a decisão e a sequência completa de etapas. Não mediu velocidade relativa ou custo dos frameworks.

**Decisão arquitetural.** No início, uma cadeia bastava para transformar uma entrada em resposta. Hoje o Supervisor pode retornar à pesquisa documental, esperar revisão humana, retomar uma tarefa e reter uma proposta. O estado explícito do LangGraph facilita localizar a evidência e a transição que deixaram de ocorrer, como no turno 9. Mantive LangGraph no atendimento e LCEL como verificação independente desse componente. Os agentes continuam escolhendo fontes dentro das permissões do Router. O comparativo não executa a pesquisa duas vezes.


### O que observar na próxima rodada

| Turno | Evidência a procurar |
|---|---|
| 1 | Separar instalação, pacote, prontidão, espera e processamento. Verificar o alvo da pesquisa e o texto efetivamente recuperado. |
| 2 | Preservar os dois planos e a fonte sem tarefas desnecessárias. |
| 4 | Registrar fonte, nome, cargo e data somente se houver suporte. |
| 7 | Conferir ente, referência, página, ressalva e duração. |
| 9 | Confrontar hipótese, motivos e votos. Verificar percentuais por plano, base do ente, base da taxa, período, vigência e decisão do auditor. |

Para a gravação, mostre a delegação e o controle efetivamente aplicado no terminal ou na interface exigida. A comparação da 41B complementa a demonstração. A tela de resultados de um notebook, sozinha, não demonstra o atendimento em terminal. Evite exibir segredos ou dados pessoais.
