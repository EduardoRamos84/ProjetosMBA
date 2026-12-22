# Agente Previdenciário

**Eduardo Andrade Ramos · Instituto Infnet · M01.D02 · 26E4_3**  
Arquiteturas Multiagentes com LangGraph

**[Assistir à demonstração do Agente Previdenciário no YouTube](https://youtu.be/jjs95pLkVfY)**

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

## Atalho para gravar a demonstração

Extraia a cópia completa em uma pasta nova. Execute **ABRIR_VIDEO.py** com o Python usado no projeto. A abertura verifica as duas memórias em um SQLite temporário, sem enviar perguntas a serviços externos e sem alterar o banco do usuário. O navegador abre em **127.0.0.1:8520**, ou na próxima porta livre da faixa 8520 a 8529. Use o endereço impresso no terminal.

Confira **MEMÓRIA ATIVA** no topo e o código da conversa ao lado. Em **Consulta local**, os testes de sessão e de longo prazo funcionam sem credenciais. No modo **Agente v140 · APIs**, use as configurações privadas da nova pasta e autorize possíveis custos. Depois de salvar a preferência, clique em **Nova conversa** e observe a troca de código.

## Executar o Streamlit no computador

1. Baixe **M01_D02_Streamlit.zip** na pasta do Drive ou use **Code → Download ZIP** no GitHub. Extraia a pasta inteira para um diretório local e particular. Abra a pasta **M01_D02** que contém `streamlit_app.py`.
2. Use Python 3.12 de 64 bits. No Windows, clique duas vezes em **INICIAR_STREAMLIT.bat**. No Linux ou macOS, abra o terminal nessa pasta e rode `sh iniciar_streamlit.sh`. A primeira execução precisa de internet, espaço para as bibliotecas e permissão de escrita. O iniciador cria um ambiente Python separado na pasta de dados do usuário.
3. Mantenha o terminal aberto e use o endereço indicado na janela. Por padrão é [a página local](http://127.0.0.1:8501). Se a porta estiver ocupada, o iniciador procura outra porta até 8510. Para encerrar, pressione **Ctrl+C**. Cada nova conversa limpa o histórico em uso e exige nova autorização para chamadas com custo. A preferência salva em SQLite continua disponível. Baixe uma cópia do diálogo pelo menu lateral antes de trocar de modo, se desejar preservá-lo.

Se o arquivo do Windows não abrir, execute **iniciar.py** com Python 3.12 ou 3.13. Ambos os caminhos usam o mesmo iniciador. Se necessário, abra a pasta do projeto no Explorador, digite `cmd` na barra de endereços e pressione Enter. Na janela que se abrir, execute `INICIAR_STREAMLIT.bat`. A saída ficará disponível para leitura.

### O que cada modo executa

| Modo | Funcionamento | Acesso |
| --- | --- | --- |
| **Consulta local** | Um grafo reduzido interpreta o assunto por regras e chama o AgentTool cadastral da v140 para ler os CSVs do CADPREV. Mostra origem, limites e percurso. | Sem chave ou modelo externo |
| **Laboratório** | O grafo do Bloco 40 processa dois cenários artificiais de auditoria. Em PASS o Supervisor libera a resposta. Em FAIL ele retém o rascunho. | Sem chave, com modelos e fontes simulados |
| **Agente v140 · APIs** | O aplicativo monta o serviço da v140, usa o grafo do Bloco 40 com o Supervisor, delegações, memória em SQLite por sessão e auditoria seletiva. | Conexão externa, credenciais e autorização de custo |

Experimente **Qual o regime previdenciário de Piracicaba/SP?** e, na mesma conversa, **E a contribuição patronal em 2026?**. Depois consulte **Qual a taxa de administração do DF no DRAA de 2026?** para observar a mudança de ente. Abra **Fontes consultadas** e **Ver percurso e controles**.

O modo local atende um ente e um exercício por vez. Os recortes são de **06/11/2026** para o DRAA e de **04/12/2026** para cadastro, regime e CRP. Perguntas sobre vigência de lei ou atendimento conceitual exigem o modo com serviços. Os dados do laboratório são fictícios. Nenhuma resposta publicada nas evidências é consultada pelo aplicativo para responder perguntas livres.

### Demonstrar as duas memórias no Streamlit

O mesmo recurso funciona em **Consulta local** e **Agente v140 · APIs**. A consulta local permite demonstrar a sequência sem créditos. O segundo modo exige autorização a cada conversa e continua usando o grafo do Bloco 40.

1. Em uma conversa nova, pergunte **Qual é o regime previdenciário de Piracicaba/SP?**. A resposta identifica o ente informado na pergunta.
2. Envie **E a contribuição patronal em 2026?** e depois **E a dos servidores ativos?**. Confira a indicação **Memória da sessão** e abra **Ver percurso e controles** para ver a pergunta encaminhada com o município e o período.
3. Na barra lateral, clique em **Salvar na memória de longo prazo**. Para substituir uma preferência, use **Atualizar memória de longo prazo**. Mantenha **Usar em novas conversas** marcado.
4. Clique em **Nova conversa**. A memória da sessão começa vazia e o histórico anterior deixa de aparecer. No modo com APIs, reautorize o uso. Para uma demonstração de persistência em disco, também é possível encerrar o processo, abrir o aplicativo novamente e selecionar o modo.
5. Envie **Qual é o CNPJ desse município?**. Veja **Turno 1** e **Memória de longo prazo**. A pergunta usa o ente salvo e o agente consulta o cadastro para buscar o CNPJ.
6. Para demonstrar a mudança de contexto, pergunte **Qual é o CNPJ de Ibaté/SP?** e **E o regime previdenciário?**. A menção explícita muda a sessão e preserva a preferência gravada até você atualizá-la.

A interface mantém o texto original da pergunta. Nas continuações cadastrais reconhecidas, o aplicativo completa a identificação antes de chamar o grafo. A prioridade é do ente explícito, depois da sessão e por fim da preferência salva. Nomes ambíguos exigem esclarecimento.

A gravação é opcional. O arquivo **preferencias.sqlite3** fica em **%LOCALAPPDATA%/ProjetosMBA/M01_D02** no Windows ou em **~/.local/share/ProjetosMBA/M01_D02** no Linux e no macOS. O banco guarda um município, a UF e o exercício quando informado. Ele não contém chaves, perguntas, respostas, alíquotas nem histórico. A preferência é compartilhada entre as execuções locais da mesma conta do sistema operacional. Os perfis Técnico e Orientativo alteram o estilo da resposta.

Para retirar a preferência, clique em **Apagar memória salva**. Clique também em **Nova conversa** se quiser limpar o contexto atual. Esse recurso pertence à interface posterior ao congelamento da v140.

### Configurar o agente com serviços externos

Em uma cópia particular fora do Drive compartilhado, defina as variáveis de ambiente ou copie `.env.exemplo` para `.env` ao lado de `streamlit_app.py`. Preencha apenas no seu computador.

| Variável | Uso |
| --- | --- |
| `OPENAI_API_KEY` | Acesso aos modelos configurados na v140, incluindo gpt-6-luna e gpt-6.1-terra, e aos embeddings. |
| `SUPABASE_URL` e `SUPABASE_PUBLISHABLE_KEY` | Acesso a uma base PGVector autorizada e populada, com a tabela e a função de consulta compatíveis com [o esquema do projeto](v140/supabase_30.sql). |
| `BRAVE_SEARCH_API_KEY` e `TAVILY_API_KEY` | Busca na Web, conforme a ferramenta habilitada. Opcionais. |

1. Selecione **Agente v140 · APIs**. Confira a pasta em **Diagnóstico do .env**. Se houver mais de uma cópia do projeto, vale a pasta que o programa mostra. O botão **Reler .env** atualiza a leitura e desmarca a autorização. O diagnóstico não mostra as chaves.
2. Em cada linha use `NOME=valor`. Salve como texto UTF-8. Também há suporte a arquivos do Windows em UTF-8 com BOM, UTF-16 e Windows-1252. A busca considera, em ordem, `.env`, `.env.txt`, `env` e `env.txt`. O arquivo `.env.exemplo` é apenas o modelo. As variáveis do processo prevalecem por padrão. Em caso de conflito é possível preferir o arquivo. Para o Supabase, use a URL HTTPS do projeto e a chave publicável com prefixo `sb_publishable_`.
3. Para ajustar um campo sem alterar o arquivo, abra **Preencher ou corrigir apenas nesta sessão**. Os valores informados têm prioridade até você esquecê-los ou sair do modo. O aplicativo não grava esses valores no projeto.
4. Selecione o perfil, informe seu nome em **Responsável pela revisão** na barra lateral e pressione Enter. No painel principal, marque **Autorizo consultas com possível cobrança** somente quando quiser usar os serviços. O diagnóstico verifica a presença e o formato dos dados sem testar o acesso remoto.

O envio de uma pergunta pode acionar várias chamadas e encaminhar texto a serviços externos. Evite dados pessoais. Verifique os acessos e os custos da sua conta antes de usar. O rastreamento remoto no LangSmith permanece desligado na interface. A aplicação não distribui credenciais, a base privada do Supabase nem o índice nacional completo.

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
python -B -m testes.testar_configuracao
python -B -m testes.testar_memoria
python -B -m testes.testar_grafo
python -B -m testes.testar_servidor
```

O teste de memória usa CSVs locais, um processo separado para reler o SQLite e um serviço simulado no lugar das APIs. Os demais testes verificam a interface, o carregamento de credenciais fictícias, dois turnos com modelos simulados e um servidor local em porta temporária. Para executar a demonstração acadêmica original, use um **ambiente separado** com `python -m pip install -r requisitos_locais.txt` e depois `python -B demonstrar_sem_chaves.py`. Esse roteiro usa o servidor de desenvolvimento do LangGraph e lê os registros de incidentes diretamente do E3.

## Usar os notebooks no Colab

1. Em seu próprio Drive, extraia ou copie a distribuição completa para **Meu Drive/ProjetosMBA/M01_D02**. Confira se as pastas principal, auxiliar, v140, compartilhado e dados ficam lado a lado. Use uma cópia com permissão de escrita para os registros.
2. Abra primeiro **principal/M01_D02_Agente_Previdenciario_Final.ipynb** no Colab. Execute a inicialização e siga o guia do 40J. No fim, encerre o serviço pela célula 40L.
3. Para os ensaios e as releituras, abra **auxiliar/M01_D02_Agente_Previdenciario_Final.ipynb** em outro ambiente e siga o guia do auxiliar. Os registros do E3 permitem conferir a execução original sem repetir as chamadas.
4. Configure eventuais credenciais nos Secrets do Colab. Revise os controles de custo antes das células que usam APIs. Evite executar indiscriminadamente todos os blocos históricos.

A interface Streamlit é uma extensão local posterior ao congelamento. O relatório e o E3 descrevem a execução acadêmica original. Os resultados do laboratório da interface são ensaios de funcionamento.
