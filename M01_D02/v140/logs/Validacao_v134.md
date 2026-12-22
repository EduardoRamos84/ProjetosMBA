# Testes da v134 · M01.D02

[Principal](https://colab.research.google.com/drive/1P-imKd7K09PjyYFO1TwmgFcPjBkSKZGP#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1wBFdtSpyzoNy5q6z3AS73adE963xNQFX#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/1QtkrbNYZhI8Hhx6CxxmU8ylLEHEcPmAI) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v134/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v134/documentacao/M01_D02_Guia_40J_v134.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v134/documentacao/M01_D02_Guia_Auxiliar_v134.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v134/documentacao/Perguntas_40J_v134.txt)

[Análise da v133](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v134/logs/Analise_v133.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v134/logs/P110_v134.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v134/logs/Validacao_v134.md)

**Versão de trabalho v134.** A última execução com provedores conferida foi a v133, realizada por Eduardo no Colab em 21/12/2026. A v134 passou por ensaios locais com as cópias encerradas da v133 e da v132. Ainda faltam as nove perguntas da v134 no Colab, os pareceres novos e a releitura remota. Não há previsão de consumo, tempo ou aprovação inferida a partir dos testes.

### Testes da v134 e limites da evidência

A bateria local reuniu 581 testes Python, incluindo nove novos, e duas verificações JavaScript. Aberturas independentes e serviços locais usaram substitutos de modelos. As cópias das conversas foram abertas em modo de leitura e o hash dos bancos permaneceu inalterado. Os registros da v133 cobrem nove pedidos e nove rastros, 115.768 tokens históricos e 23 delegações. A v132 serviu como controle de compatibilidade.

1. No primeiro turno, a proposta de leitura do PDF passou a apontar para o art. 5º da LC 219/2008 conforme a referência do cadastro. Uma falta de trecho simulada manteve o artigo no pedido de busca web. Nenhuma página externa foi aberta nesse ensaio. A recomposição manteve RPPS, data, dois planos e composição, sem a negativa contraditória e sem afirmar vigência.
2. No segundo, a primeira chamada proposta usou modo automático. O teste simulou esse modo no retorno histórico da API. Foram preservadas duas taxas e uma fonte. A comparação histórica com duas fontes continuou disponível. Pedidos adicionais, anos incompatíveis e restrições bloquearam o atalho.
3. Nos turnos 4 e 7, foram conferidos os registros históricos da autoridade e do dispositivo. O laboratório de indisponibilidade usa páginas simuladas.
4. No nono, três posições compatíveis dispensaram o debate. A recomposição conservou os planos e o artigo, corrigiu a atribuição temporal ao campo da base e preservou as pendências de aplicação. Não foi gerado novo parecer. O teste com a v132 também preservou a possibilidade de debate em um cenário de oposição simulada.
5. Após as inicializações independentes, 41A, 41B, 41.1 e 41.2 foram conferidas em sessões locais com cópia temporária da conversa v133. Os testes adversos cobriram ambiguidade de planos, origem, data, escopo da norma e permanência do veto.

### Rubrica 5.6 · Aula 8

O componente transforma a referência de uma base declarada em um pedido de pesquisa com ente, norma e artigo. Na 41A, a implementação LangGraph expõe estados e desvios, enquanto o LangChain LCEL compõe executáveis e ramificações. As duas versões compartilham as regras de domínio. A cadeia não chama o grafo. O uso de LCEL facilita o isolamento do componente. A opção por LangGraph no atendimento mantém o encadeamento com as interrupções, a retomada e os controles do Supervisor.

Na execução da v133, a 41B e a 41.2 usaram o extrato da v132, com planos separados. A 41.1 demonstrou os quatro casos simulados. O extrato gerado na 40J da v133 apresentou os dois planos juntos e categoria Todas. A integração foi revista na v134. O direcionamento requer duas referências individuais compatíveis, inclusive quando há um cabeçalho comum.

| Entrada da comparação | LangGraph | LangChain LCEL | Evidência |
|---|---|---|---|
| Planos separados na v132 | 6 etapas | 6 etapas | Colab v133 e releitura local v134 |
| Cabeçalho combinado na v133 | 6 etapas | 6 etapas | Releitura local v134 |
| CNPJ ausente ou ano incompatível | 3 etapas | 3 etapas | Simulação |
| Atos divergentes | 5 etapas | 5 etapas | Simulação |

O sucesso da comparação prova a equivalência dos caminhos examinados. O texto do artigo e sua vigência ainda dependem de pesquisa própria.

P110 conferida contra os notebooks versionados da v133. O principal preserva 1.201 células, 383 de código e 717 controles. O auxiliar preserva 411 células, 134 de código e 422 controles. Os 61 registros históricos versionados foram conservados byte a byte.

### Reprodução local

A partir da pasta M01_D02, com as dependências preparadas, utilize cópias confiáveis e fechadas de cada conversa. Use uma pasta de nove trace32 por execução. As verificações locais com substitutos de modelos não medem custo ou qualidade de uma nova resposta de provedor.

```bash
python -B -m v134.validacao.reproduzir_134 BANCO_V133 PASTA_TRACE32_V133
python -B -m v134.validacao.reproduzir_133 BANCO_V132 PASTA_TRACE32_V132
python -B -m unittest v134.validacao.verificar_134
node v134/validacao/verificar_avisos_95.js
node v134/validacao/verificar_pausa_115.js
```

### Como avaliar a rodada

| Turno | O que conferir |
|---|---|
| 1 | Separar instalação, pacote, prontidão, fila e execução. Conferir a data, os planos, a composição e a prova legislativa. Distinguir uma referência cadastral de um trecho efetivamente lido. |
| 2 | Verificar se o pedido limitado ao dado e à fonte foi atendido. Anotar o motivo de uma eventual segunda leitura. |
| 4 | Exigir cargo, titular, ente, data e origem compatíveis. A fonte alternativa deve ser testada separadamente quando necessário. |
| 7 | Confirmar retomada do contexto, artigo, página e ressalva sobre vigência. |
| 9 | Confrontar hipótese e pareceres. Separar a base do ente, a base da taxa, o período, a proporcionalidade e a vigência. Ler a decisão final do auditor. |

Para a gravação, mostre uma consulta, uma delegação e uma decisão de controle na interface exigida. Informe se o servidor já estava preparado. Preserve a distinção entre simulações e execução com provedores.
