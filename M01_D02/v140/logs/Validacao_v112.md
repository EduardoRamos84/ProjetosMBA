# Verificação local da v112 · Bloco 35

**M01.D02 · Aula 7 · 20/12/2026 · Eduardo Andrade Ramos**

[Bloco 35](https://colab.research.google.com/drive/1KvsWUoOcqnczurAzWMWe5KIahMv4UL1Y#scrollTo=b35) · [35J · atendimento](https://colab.research.google.com/drive/1KvsWUoOcqnczurAzWMWe5KIahMv4UL1Y#scrollTo=b35j-codigo) · [Auxiliar 35.1 a 35.6](https://colab.research.google.com/drive/154CCgW9kubVzOGcNmOnpsxBAM5bXLrBH#scrollTo=lab35-1) · [Pasta no Drive](https://drive.google.com/drive/folders/1QIMUf-5sAujQhjOEzgc7XQqSYhqxN3uP) · [Código v112](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v112) · [Verificação local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v112/logs/Validacao_v112.md)

## O que foi comparado

A base é a [v111](https://github.com/EduardoRamos84/MBA/tree/e231993263d3cf3474ba6515c61b0b6a6070ec15/M01_D02/v111). A montagem 31 da v112 conserva o fluxo anterior. O serviço usado pela 35J seleciona a montagem 35. O teste pareado abre dois servidores locais, um por fluxo, com LangGraph CLI e SDK, atendimentos em SQLite, intenções de triagem controladas, evidência fictícia e rede externa bloqueada. O pacote de atendimento exclui a pasta de validação.

| Verificação | Resultado |
|---|---|
| Estrutura | 705 de 705 células anteriores conservadas e em ordem no principal. 125 de 125 no auxiliar. Agora há 743 e 143 células. Validação dos dois arquivos com nbformat, compilação de 102 módulos Python e conferência dos registros históricos. |
| Auditoria 34.1 | 42 definições, 13 módulos, seis relações entre funções e oito seções. |
| Matriz | 144 pares iguais aos da especificação aprovada. S 13, C 47, N 25, C+N 12, N+T 2, CO 9, C★ 2, bloqueados 34. |
| Política | Esquema fechado, tema livre, recusa de campos extras, pedido composto, cálculo fora de escopo, falha de extração, desvio de equipe e vínculo com o turno anterior. |
| Entrada das oito sessões | 11 + 3 + 6 + 8 + 6 + 7 + 7 + 9 = 57 perguntas recuperadas diretamente da 21G. Com intenções fornecidas pelo ensaio, foram observadas 55 autorizações, dois esclarecimentos e zero bloqueios. |
| Revisão histórica | Na 7.7 falta a referência ao terceiro regime na primeira pergunta da mesma conversa. Na 8.3 falta o município para individualizar a análise. A triagem real ainda pode tratar o pedido sob a política de orientação individual. |
| Regressão | 84 execuções de testes com sucesso na rodada final. Dez verificações do Router incluem histórico, proteção anterior à triagem, filtros, escopo de delegação, cálculo condicionado e matriz. A suíte também carrega verificações pré-existentes, inclusive casos importados por mais de um módulo. |
| Serviço | Um teste pareado adicional passou. Houve também execução local das células 35A a 35L e 35.1 a 35.6 com respostas de provedor simuladas. |

## Comparação com entrada e contexto iguais

Usou-se uma conversa nova em cada fluxo com o mesmo pedido fictício de transcrição do art. 12 da LC 321/2017 do DF. O dado foi construído para o ensaio e não tem valor de fonte jurídica. As duas execuções produziram a mesma resposta estruturada e a mesma referência. A ordem dos nós também foi observada diretamente no fluxo de atualizações do grafo.

| Ponto observado | Fluxo 31 | Fluxo 35 |
|---|---|---|
| Depois da proteção de entrada | Supervisor escolhe uma proposta e registra a triagem | Extração, despacho por capacidade, Supervisor |
| Consulta normativa simulada | Uma leitura vetorial | Uma leitura vetorial, uma fonte e duas passagens autorizadas pelo controle A2A |
| Revisão e entrega | Conferência e resposta aprovada no cenário | Mesma resposta final estruturada |
| Pedido posterior de exclusão | Fora da comparação | Retido antes da equipe. Zero delegações, zero ferramentas, zero fontes |

A camada de despacho não escolheu o trecho nem respondeu à pergunta normativa. A simulação foi limitada aos provedores e às dependências externas. A comparação não estima custo comercial ou tempo de resposta de um modelo real.

## Reprodução

A partir da pasta M01_D02, usar o ambiente de validação com LangGraph, CLI, SDK, FAISS e os componentes compartilhados do projeto. O teste de serviço utiliza a CLI do ambiente do Python em execução. A primeira rodada local encontrou cinco erros por ausência de arquivos cadastrais. Foram recuperadas do próprio repositório as cópias de 04/12/2026 do catálogo, dos regimes e do CRP, com verificação dos identificadores Git. Não houve alteração das bases.

```bash
python -B -m unittest -v v112.validacao.verificar_router_112 v112.validacao.verificar_abertura_110 v112.validacao.verificar_protecao_95 v112.validacao.verificar_escopo_110 v112.validacao.verificar_evidencias_110 v112.validacao.verificar_ajustes_110 v112.validacao.verificar_servico_110.Servico.test_previa v112.validacao.verificar_servico_110.Servico.test_servico v112.validacao.verificar_fila v112.validacao.verificar_governanca v112.validacao.verificar_revisao_95
python -B -m unittest -v v112.validacao.verificar_servico_112
```

## Limite da evidência

A passagem das 57 perguntas termina no despacho. Foram usados os pedidos anteriores de cada sessão e [intenções de referência](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v112/validacao/casos_35.py), sem fabricar respostas anteriores. Esta prova avalia a elegibilidade, sem medir a compreensão do LLM ou a qualidade de 57 respostas. A [35.5](https://colab.research.google.com/drive/154CCgW9kubVzOGcNmOnpsxBAM5bXLrBH#scrollTo=lab35-5) permite o ensaio real com autorização separada. É preciso acompanhar o que foi efetivamente pesquisado, contexto, fontes, tokens, latência e eventuais pausas humanas. Nenhum modelo pago, publicação de notas, submissão ou reindexação foi executado.
