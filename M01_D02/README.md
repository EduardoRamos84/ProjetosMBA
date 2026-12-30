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

Para conferir os resultados sem credenciais, baixe o [registro de avaliação e monitoramento](02_Agente_v140/codigo/evidencias/E3_Avaliacao_e_Monitoramento_v140.zip).

## TXT por conversa no Colab

Com `SALVAR_LOG_TXT` ligado, procure o nome da conversa em `02_Agente_v140/codigo/v140/logs/`. A 40J registra cada resposta entregue em `_respostas.txt` e a execução em `_40J_execucao.txt` ao fechar a célula. A 40K registra a leitura em `_40K_auditoria.txt`. O nome antes do sufixo identifica a conversa. Ao retomá-la, cada execução acrescenta uma seção.

Os TXT por célula e os JSON continuam disponíveis. Mantenha os registros pessoais fora da distribuição. A [conferência P110 dos TXT](02_Agente_v140/codigo/v140/logs/P110_logs_conversa_v140.md) apresenta os testes, os limites e os comandos de verificação.

## Streamlit e Colab

O [guia do Streamlit](02_Agente_v140/codigo/LEIA_ME_STREAMLIT.txt) explica como iniciar no computador. Para comparar com a 40J do Colab, use **Agente v140 · APIs**. A consulta local cobre dados cadastrais. O laboratório utiliza simulações. Cada ambiente mantém as próprias conversas.

A [revisão após as conversas R5 e R6](02_Agente_v140/codigo/v140/logs/P110_revisao_R5_R6.md) registra as mudanças no CRP, nos históricos e nas consultas de normas e contribuições. Ela identifica quais decisões foram simuladas e quais perguntas precisam de nova conferência com os serviços reais.

O [registro de verificação](02_Agente_v140/codigo/v140/logs/P110_entrega_v140.md) descreve a preservação dos notebooks e das versões anteriores. Dos 300 itens do [manifesto da v140](02_Agente_v140/codigo/evidencias/v140.sha256), 289 continuam em uso sem mudanças e os 11 originais restantes estão preservados em três arquivos de evidências.

O ZIP de entrega contém os componentes necessários para abrir o projeto. No GitHub e no Drive, a pasta 04 guarda o Streamlit R4 original para consulta histórica. A pasta 05 reúne a entrega final. Para a execução atual, use a pasta 02.

[Entrega no Google Drive](https://drive.google.com/drive/folders/1XiFLrWYm-tsDRQxOQbYK6pK0B84RquUE)
