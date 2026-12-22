# Revisão dos cadernos e da documentação · v115

Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 7 · 20/12/2026

**Decisão** · Manter uma solução hierárquica com despacho por intenção. O Bloco 32 era uma referência melhor para localizar auditorias, enquanto o 33 acrescentou avaliação e o 35, controle de capacidades. O Router não exigiu retirar a fila, os gráficos, o histórico ou as avaliações. A v114 deixava parte desses recursos sem acesso equivalente dentro do 35. A revisão restaura os acessos no próprio bloco e distingue o atendimento atual das demonstrações anteriores.

## O que vale preservar desde o começo

| Bloco | Papel na construção | Aplicação atual ou limite |
|---|---|---|
| 1 | Persona e exemplos | Orientar a linguagem e separar conceitos de consultas por ente. Exemplos não são fonte de fatos atuais. |
| 2 | Estado e grafo | Manter transições e retornos explícitos. |
| 3 | Checkpoint e thread | Associar a retomada ao pedido e à mesma sessão. |
| 4 | SQLite | Preservar o histórico auditável e separar conversas. |
| 5 | Histórico | Recuperar contexto próximo e exigir a prova original para repetir fatos. |
| 6 | Modelo, cadeia e roteamento | Comparar o primeiro roteamento com o contrato do 35. |
| 7 | Ferramentas e ReAct | Conservar o ciclo de pesquisa e leitura. |
| 8 | Primeira ferramenta fixa | Manter como referência de latência, sem impor uma fonte única a todos os pedidos. |
| 9 | Seleção semântica | Reaproveitar a avaliação de pertinência. Nunca usar similaridade como autorização. |
| 10 | Reflexion | Usar falhas observáveis para orientar correções limitadas. |
| 11 | Plano e execução | Medir cobertura de solicitações compostas. Pendente o fechamento de Piracicaba. |
| 12 | Supervisor e subgrafos | Coordenar o trabalho após a autorização. |
| 13 | Sequential | Preservar a comparação de ordem e custo. |
| 14 | Network | Referência para a delegação lateral e seus riscos. |
| 15 | Hierarchical | Base selecionada para supervisão das equipes Cadastral e Normativa. |
| 16 | Reflection | Distinguir revisor e autor da resposta. |
| 17 | Hybrid | Preservar o estudo de combinação e o controle de ciclos. |
| 18 | Integração da Fase 2 | Reutilizar o percurso de identificação de titulares e consulta às fontes. |
| 19 | Cooperação e conflito | Recuperar tempos por ferramenta. A arbitragem não demonstra consenso ponderado. |
| 20 | Testes da composição patronal | Preservar a distinção entre cálculo e evidência normativa. |
| 21 | Auditoria da entrega | Manter a bateria histórica de oito rodadas e 57 entradas. O auxiliar lê a lista. Nenhuma resposta dessa lista serve ao atendimento. |
| 22 | A2A | Conservar a troca estruturada e a validação de complementos do usuário. |
| 23 | ACP | Preservar a análise de aplicabilidade. Sem transações econômicas no escopo. |
| 24 | Resposta estruturada e transmissão progressiva | Recuperar a auditoria do atendimento, da resposta e das ferramentas. |
| 25 | Intervenção humana | Diferenciar completar um dado, autorizar e revisar uma proposta. |
| 26 | Queue | Manter ordem, avisos, painel, teclado e pedido pendente. |
| 27 | Escolha da fila | Manter a justificativa e os limites de concorrência. |
| 28 | Governança | Conservar proteção prévia, isolamento de leituras e validação da saída. |
| 29 | Responsabilização | Conservar histórico, decisões, risco, trajetória e supervisão humana. |
| 30 | Busca vetorial | Conservar FAISS, Supabase e modo híbrido. A cobertura documental e o erro histórico de FAISS continuam em revisão. |
| 31 | Plataforma | Preservar assistentes, threads, execuções, servidor e perfis. 31I permanece como chave técnica de persistência. |
| 32 | Observabilidade | Expor títulos 32A–C e 32F individualmente e padronizar a leitura local. |
| 33 | Avaliação | Repor grafo ético, trajetória, impacto, divergências e histórico. Manter feedback, incidentes e experimentos. |
| 34 | Auditoria arquitetural | Manter o diagnóstico datado da v110 e vincular a recomendação ao 35. É uma auditoria documental. |
| 35 | Despacho | Integrar atendimento, governança e avaliação. A primeira leitura ocorre só após autorização. |

## Onde encontrar a mesma operação

| Operação | 30 | 31 | 32 | 33 | 35 |
|---|---|---|---|---|---|
| Perguntas livres | F | I | I | H | J |
| Resultado local e rastreamento | M | Q | K | N | K |
| Fila e decisões | G | J | J | K | K.2 |
| Grafo ético | H | K | G | G.1 | I.1 |
| Trajetórias | I | L | L | K.1 | K.3 |
| Uso e impacto | J | M | M | K.2 | K.4 |
| Divergências | K | N | N | K.3 | K.5 |
| Histórico | L | O | O | K.4 | K.6 |
| Encerramento | Painel | P | P | M | L |

Na 35K.1, conferir as rotas e delegações. Na 35K.7 a 35K.10, consultar o monitor, registrar opinião, revisar incidente e exportar evidências do monitor. A exportação da 35K trata dos rastros. A avaliação com gabarito e a comparação de experimentos continuam na seção 33 do auxiliar. Os controles de escrita e as avaliações pagas são opcionais.

## Auxiliar e documentos

O auxiliar concentra os exercícios de segurança, autonomia, impacto, persistência, servidor, observabilidade, avaliação e inspeção da arquitetura. Preservaram-se os destinos históricos e a referência ao fluxo 31 para comparação. A seção 35 ganhou controles de origem identificados por AUX_35, resumo por sessão, verificação estrutural e inspeção das entregas. A referência ao Bloco 21 é proposital. Evita duplicar as 57 perguntas. Nada obriga a repetir toda a bateria.

O relatório distingue resultados medidos e preparação da versão. O Anexo A registra rastros e confirmações. O Anexo B analisa a qualidade das respostas e o emprego das fontes. O novo Anexo C substitui o roteiro da v113 como guia de uso, preservando o documento histórico. Os guias de versões antigas descrevem a execução original. Para repetir hoje, usar os atalhos da v115.

**Limites que permanecem** · Verificação visual no Colab, reconferência de fontes ao vivo, custo e tempo de páginas oficiais, tratamento dos pedidos compostos, revisão das exceções por ente e generalização da pesquisa. Para a Fase 5, ainda cabem consenso ponderado, auditoria ou resiliência, AgentTool e comparação de frameworks. A estrutura atual não comprova sozinha esses itens.
