# v132 · Protocolo de verificação local

[Principal](https://colab.research.google.com/drive/1Sigkn9CEeWhrq1OTXyYiIy2oZxaj0d-F#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/13kkCxtfkZUSUvARve-U74qmbMaGZmWer#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/1Ro6IXuK0kpSRz-a5lgbcRnv4peMbKO0y) · [GitHub](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v132/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v132/documentacao/M01_D02_Guia_40J_v132.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v132/documentacao/M01_D02_Guia_Auxiliar_v132.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v132/documentacao/Perguntas_40J_v132.txt)

[Comparação v131 e v130](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v132/logs/Analise_v131.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v132/logs/P110_v132.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v132/logs/Validacao_v132.md)

A validação local reuniu 565 testes Python distintos e duas verificações JavaScript, com serviços locais e provedores simulados. A reprodução separada abriu o banco fechado da v131 em modo somente leitura e conferiu nove perguntas, respostas, decisões anteriores e o vínculo das leituras. Nenhum modelo pago foi chamado. Nenhum rastro novo foi enviado ao LangSmith.

## Ambiente e reprodução

A bateria executou os casos de unittest de validacao/verificar*.py, sem duplicar identificadores importados. Os testes de serviço usaram conexão local e modelos simulados. A abertura isolada bloqueia rede e substitui credenciais por valores fictícios. Os dois ensaios com Node.js exercitaram notificações, privacidade, deduplicação e retomada da entrada durante pausas. As verificações do serviço 40 e do contrato também passaram em nova execução isolada de 15 testes, já incluídos no total.

Na pasta M01_D02, execute os comandos com uma cópia fechada e de confiança do banco. O último comando só prepara a entrada do terminal. A cópia do SQLite não integra a distribuição.

```bash
python -B -m unittest v132.validacao.verificar_agenttool_132 v132.validacao.verificar_servico_132
python -B -m v132.validacao.reproduzir_132 CAMINHO_DO_SQLITE
node v132/validacao/verificar_avisos_95.js
node v132/validacao/verificar_pausa_115.js
python -m v132.terminal_40
```

Origem · perguntas_v131_38_1. SHA-256 do arquivo antes e depois da reprodução · `f1a5e63817861be54ff906254a45a9151319523ec34a8cfcbf55833416c9f681`.

## Resultado da reprodução

Nos dois percursos, 38 e 40, a síntese recomposta do turno 1 manteve RPPS no campo e no texto, com o total de 22,00% recuperado. O planejamento solicitou PDF e, após retorno vazio simulado, propôs web sem URL fixa. A existência de uma norma aplicável continua por verificar. O turno 2 produziu um extrato de 235 caracteres com os dois percentuais e duas fontes. No 7, o índice simulado com zero, um e dois candidatos só priorizou o PDF no caso único. O turno 9 manteve a referência ao art. 48 e o limite de interpretação sobre a base.

No subgrafo de cooperação do Bloco 40, os pareceres históricos dos turnos 1 e 9 passaram pelas três AgentTools. Ao retirar o parecer normativo em cada caso, a simulação preservou as outras duas entregas e pausou para revisão humana antes da síntese. A conferência foi feita no subgrafo. Uma execução de ponta a ponta no Colab ainda precisa demonstrar o resultado para o usuário.

```text
Histórico 1 retida FAIL 4 leituras
Histórico 2 parcial dispensada 2 leituras
Histórico 3 aprovada dispensada 2 leituras
Histórico 4 aprovada dispensada 1 leituras
Histórico 5 parcial dispensada 0 leituras
Histórico 6 aprovada dispensada 1 leituras
Histórico 7 parcial dispensada 2 leituras
Histórico 8 aprovada dispensada 1 leituras
Histórico 9 parcial PASS 2 leituras
38 T1 · pedido PDF e, após vazio simulado, web sem endereço pré-fixado
38 T 1 · recomposição sem julgamento · 1149 caracteres · 9 fontes
38 T 9 · recomposição sem julgamento · 1522 caracteres · 3 fontes
38 T2 · extrato com dois planos · 235 caracteres · 2 fontes
38 T7 · índice simulado com a referência real. PDF único priorizado. Zero ou dois mantêm vetor.
40 T1 · pedido PDF e, após vazio simulado, web sem endereço pré-fixado
40 T 1 · recomposição sem julgamento · 1149 caracteres · 9 fontes
40 T 9 · recomposição sem julgamento · 1522 caracteres · 3 fontes
40 T2 · extrato com dois planos · 235 caracteres · 2 fontes
40 T7 · índice simulado com a referência real. PDF único priorizado. Zero ou dois mantêm vetor.
40 T 1 · três delegações · pareceres históricos aceitos
40 T 1 · três delegações · falha simulada e pausa humana
40 T 9 · três delegações · pareceres históricos aceitos
40 T 9 · três delegações · falha simulada e pausa humana
SQLite original preservado. Sem envio a provedores.
```

## Escopo da conclusão

A v132 foi testada localmente. A última execução de referência com provedores é a v131 no Colab. O desempenho da v132 e a decisão do auditor sobre novas respostas continuam em aberto. O ensaio valida o vínculo entre a pergunta, as leituras e os agentes e a interrupção na falha. Ele não produz uma nova decisão independente do auditor, validação jurídica externa ou medição da latência dos provedores. O mecanismo de simulação de falha não é utilizado no atendimento normal.

P116 permanece aberta. Conferir o conteúdo antes de comparar velocidade. Separar preparação da interface, espera na fila, processamento, duração do grafo e custo dos modelos. Não somar os tempos dos pais e dos filhos nem os tokens do auditor duas vezes.

Eduardo Andrade Ramos · M01.D02 · 21/12/2026 · Brasília. Redação e programação com auxílio de IA (ChatGPT). A execução no Colab, a demonstração, a revisão e a entrega acadêmica cabem ao autor.
