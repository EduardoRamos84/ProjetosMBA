# Agente Previdenciário

**Eduardo Andrade Ramos · Instituto Infnet · M01.D02 · 26E4_3**  
Arquiteturas Multiagentes com LangGraph

O projeto atende consultas sobre regimes próprios de previdência social (RPPS). O Supervisor pode encaminhar uma pergunta à equipe cadastral ou normativa, conferir a origem da informação e submeter a resposta a revisão. O cadastro mostra o que foi declarado pelo ente em um período. A análise de vigência exige evidência documental.

[Começar pelo relatório técnico](documentacao/eduardo_ramos_ai-agents_langgraph-multiagent.pdf) · [Guia rápido](LEIA_ME.txt) · [Pasta no Drive](https://drive.google.com/drive/folders/1XiFLrWYm-tsDRQxOQbYK6pK0B84RquUE) · [Repositório](https://github.com/EduardoRamos84/ProjetosMBA/tree/main/M01_D02)

## Roteiro de avaliação

| Material | Onde começar |
| --- | --- |
| [Notebook principal](principal/M01_D02_Agente_Previdenciario_Final.ipynb) | Construção do agente em 1.202 células. O [guia do 40J](documentacao/M01_D02_Guia_40J_v140.pdf) explica o atendimento final. |
| [Notebook auxiliar](auxiliar/M01_D02_Agente_Previdenciario_Final.ipynb) | Validações em 411 células. O [guia do auxiliar](documentacao/M01_D02_Guia_Auxiliar_v140.pdf) orienta a execução e a leitura das saídas. |
| [Comparação com a v139](evidencias/M01_D02_Analise_v140_vs_v139.pdf) | Respostas, controles, tempo e uso dos modelos na execução consolidada. |
| [Avaliação e monitoramento · E3](evidencias/E3_Avaliacao_e_Monitoramento_v140.zip) | Extraia em outra pasta. Consulte Evidencias/Execucao_v140, Avaliacao_33, Avaliadores, Incidentes e Integridade. Os rastros exportados podem ser examinados sem acesso à conta do autor. |
| [Referência congelada](v140/) | Os 300 arquivos da v140 estão cobertos pelo [manifesto de integridade](evidencias/v140.sha256). Os dois nomes internos de notebook são necessários à montagem original. |

Os dois notebooks de apresentação têm o mesmo nome em pastas diferentes. Mantêm a ordem e a identificação das células. A abertura e os caminhos foram adaptados para esta distribuição. As saídas de execução ficam nas evidências. Os guias e textos históricos podem mencionar o ambiente original do autor. Para abrir a cópia, use os caminhos indicados nesta página.

## Executar o Streamlit no computador

1. Baixe **M01_D02_Streamlit.zip** na pasta do Drive ou use **Code → Download ZIP** no GitHub. Extraia a pasta inteira para um diretório local e particular. Abra a pasta **M01_D02** que contém `streamlit_app.py`.
2. Use Python 3.12 de 64 bits. No Windows, clique duas vezes em **INICIAR_STREAMLIT.bat**. No Linux ou macOS, abra o terminal nessa pasta e rode `sh iniciar_streamlit.sh`. A primeira execução precisa de internet, espaço para as bibliotecas e permissão de escrita. O iniciador cria um ambiente Python separado na pasta de dados do usuário.
3. Mantenha o terminal aberto e use [a página local](http://127.0.0.1:8501). Para encerrar, pressione **Ctrl+C**. Cada nova conversa limpa o histórico em uso. Baixe uma cópia do diálogo pelo menu lateral antes de trocar de modo, se desejar preservá-lo.

### O que cada modo executa

| Modo | Funcionamento | Acesso |
| --- | --- | --- |
| **Consulta local** | Um grafo reduzido interpreta o assunto por regras e chama o AgentTool cadastral da v140 para ler os CSVs do CADPREV. Mostra origem, limites e percurso. | Sem chave ou modelo externo |
| **Laboratório** | O grafo do Bloco 40 processa dois cenários artificiais de auditoria. Em PASS o Supervisor libera a resposta. Em FAIL ele retém o rascunho. | Sem chave, com modelos e fontes simulados |
| **Agente v140 · APIs** | O aplicativo monta o serviço da v140, usa o grafo do Bloco 40 com o Supervisor, delegações, memória em SQLite por sessão e auditoria seletiva. | Conexão externa, credenciais e autorização de custo |

Experimente **Qual o regime previdenciário de Piracicaba/SP?** e, na mesma conversa, **E a contribuição patronal em 2026?**. Depois consulte **Qual a taxa de administração do DF no DRAA de 2026?** para observar a mudança de ente. Abra **Fontes consultadas** e **Ver percurso e controles**.

O modo local atende um ente e um exercício por vez. Os recortes são de **06/11/2026** para o DRAA e de **04/12/2026** para cadastro, regime e CRP. Perguntas sobre vigência de lei ou atendimento conceitual exigem o modo com serviços. Os dados do laboratório são fictícios. Nenhuma resposta publicada nas evidências é consultada pelo aplicativo para responder perguntas livres.

### Configurar o agente com serviços externos

Em uma cópia particular fora do Drive compartilhado, defina as variáveis de ambiente ou copie `.env.exemplo` para `.env` ao lado de `streamlit_app.py`. Preencha apenas no seu computador.

| Variável | Uso |
| --- | --- |
| `OPENAI_API_KEY` | Acesso aos modelos configurados na v140, incluindo gpt-6-luna e gpt-6.1-terra, e aos embeddings. |
| `SUPABASE_URL` e `SUPABASE_PUBLISHABLE_KEY` | Acesso a uma base PGVector autorizada e populada, com a tabela e a função de consulta compatíveis com [o esquema do projeto](v140/supabase_30.sql). |
| `BRAVE_SEARCH_API_KEY` e `TAVILY_API_KEY` | Busca na Web, conforme a ferramenta habilitada. Opcionais. |

Selecione **Agente v140 · APIs**, escolha o perfil, informe o responsável pela revisão e só então marque **Autorizo consultas com possível cobrança**. O envio de uma pergunta pode acionar várias chamadas e encaminhar texto a serviços externos. Evite dados pessoais. Verifique os acessos e os custos da sua conta antes de usar. O rastreamento remoto no LangSmith permanece desligado na interface. A aplicação não distribui credenciais, a base privada do Supabase nem o índice nacional completo.

### Execução manual e conferência

No terminal, dentro de **M01_D02**, use um ambiente virtual Python 3.12. Se a porta 8501 estiver ocupada, use `--server.port=8502` na última linha e abra a porta selecionada.

```bash
python -m pip install -r requirements.txt
python -B conferir_projeto.py
python -m streamlit run streamlit_app.py --server.address=127.0.0.1 --server.port=8501
```

A conferência verifica a v140, a estrutura dos notebooks de apresentação, os oito CSVs e o E3. Rode antes de editar ou executar os notebooks. O GitHub e o ZIP incluem os três CSVs maiores compactados individualmente. O iniciador, o aplicativo e os notebooks preparam esses arquivos no primeiro uso. As pastas no Drive já trazem os oito CSVs descompactados.

Os testes a seguir usam o ambiente da interface. Não exigem chamadas pagas.

```bash
python -B -m testes.testar_interface
python -B -m testes.testar_grafo
python -B -m testes.testar_servidor
```

O primeiro interage com a interface, o segundo executa dois turnos com modelos simulados e o terceiro sobe um servidor local em uma porta temporária. Para executar a demonstração acadêmica original, use um **ambiente separado** com `python -m pip install -r requisitos_locais.txt` e depois `python -B demonstrar_sem_chaves.py`. Esse roteiro usa o servidor de desenvolvimento do LangGraph e lê os registros de incidentes diretamente do E3.

## Usar os notebooks no Colab

1. Em seu próprio Drive, extraia ou copie a distribuição completa para **Meu Drive/ProjetosMBA/M01_D02**. Confira se as pastas principal, auxiliar, v140, compartilhado e dados ficam lado a lado. Use uma cópia com permissão de escrita para os registros.
2. Abra primeiro **principal/M01_D02_Agente_Previdenciario_Final.ipynb** no Colab. Execute a inicialização e siga o guia do 40J. No fim, encerre o serviço pela célula 40L.
3. Para os ensaios e as releituras, abra **auxiliar/M01_D02_Agente_Previdenciario_Final.ipynb** em outro ambiente e siga o guia do auxiliar. Os registros do E3 permitem conferir a execução original sem repetir as chamadas.
4. Configure eventuais credenciais nos Secrets do Colab. Revise os controles de custo antes das células que usam APIs. Evite executar indiscriminadamente todos os blocos históricos.

A interface Streamlit é uma extensão local posterior ao congelamento. O relatório e o E3 descrevem a execução acadêmica original. Os resultados do laboratório da interface são ensaios de funcionamento.
