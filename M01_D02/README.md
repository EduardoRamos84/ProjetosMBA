# Agente Previdenciário

**Eduardo Andrade Ramos**  
Instituto Infnet · M01.D02 · Arquiteturas Multiagentes com LangGraph · v140

[**Assistir à demonstração**](https://youtu.be/jjs95pLkVfY) · [**Ler o relatório final**](01_Relatorio_e_Anexos/eduardo_ramos_ai-agents_langgraph-multiagent.pdf) · [**Executar os notebooks**](LEIA_ME.txt)

## Relatório e anexos

| Documento | O que consultar |
| --- | --- |
| [Relatório técnico](01_Relatorio_e_Anexos/eduardo_ramos_ai-agents_langgraph-multiagent.pdf) | Arquitetura, decisões técnicas, resultados e limites. As páginas 14 e 15 reúnem as 29 rubricas. |
| [Anexo A — LangSmith](01_Relatorio_e_Anexos/ANEXO_A_LANGSMITH.pdf) | Rastros de execução e diagnóstico de incidentes. |
| [Anexo B — Avaliação](01_Relatorio_e_Anexos/ANEXO_B_AVALIACAO.pdf) | Critérios, experimentos e análise das respostas. |
| [Anexo C — Roteiro e grafos](01_Relatorio_e_Anexos/ANEXO_C_ROTEIRO_E_GRAFOS.pdf) | Ordem de execução e organização dos agentes. |

## Versão final v140

1. O [notebook principal](02_Agente_v140/principal/M01_D02_Agente_Previdenciario_Final.ipynb) conduz o atendimento. Use a 40J para conversar, a 40K para examinar o resultado e a 40L para encerrar o servidor.
2. O [notebook auxiliar](02_Agente_v140/auxiliar/M01_D02_Agente_Previdenciario_Final.ipynb) verifica a mesma conversa em outra sessão. A 41.1 demonstra quatro cenários simulados. A 41.2 relê um turno com extrato compatível.

Siga o [LEIA_ME](LEIA_ME.txt) antes de executar. Os dois notebooks têm o mesmo nome e ficam em pastas distintas. Para usar o Colab, mantenha a pasta [02_Agente_v140](02_Agente_v140/) completa. As consultas externas podem gerar cobrança.

Para conferir os resultados sem credenciais, baixe o [registro de avaliação e monitoramento](02_Agente_v140/codigo/evidencias/E3_Avaliacao_e_Monitoramento_v140.zip). A [referência congelada](02_Agente_v140/codigo/v140/) conserva os 300 arquivos do [manifesto de integridade](02_Agente_v140/codigo/evidencias/v140.sha256).

[Entrega no Google Drive](https://drive.google.com/drive/folders/1XiFLrWYm-tsDRQxOQbYK6pK0B84RquUE)
