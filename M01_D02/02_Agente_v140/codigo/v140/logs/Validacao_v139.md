# M01.D02 · Validação local da v139

[Principal](https://colab.research.google.com/drive/1Dplc6dAdpX5bHw2CgeG54MvFHIszNh5D#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1Gln0z-hXtSRMldQvCaPlylg7lGXPb8u0#scrollTo=aux-inicio) · [Pasta v139](https://drive.google.com/drive/folders/1UJ-skYKzmtH5BH_Kxh6tR0rm-BZKgsRV) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v139)

[Guia 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/documentacao/M01_D02_Guia_40J_v139.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/documentacao/M01_D02_Guia_Auxiliar_v139.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/documentacao/Perguntas_40J_v139.txt) · [Documentação no Drive](https://drive.google.com/drive/folders/1kykX4MKEIgcjkANd_2G-TwC24_4qx1QS)

[Análise da v138](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/Analise_v138.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/P110_v139.md) · [Validação local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/Validacao_v139.md) · [Rubricas 4.6 e 5.3](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/Evidencias_4_6_e_5_3_v139.md)

**21/12/2026 · Brasília**  
Eduardo executou a v138 no Colab. A v139 foi conferida localmente com os registros da v137 e da v138, sem novas consultas a provedores. O parecer externo e o desempenho da v139 dependem de uma nova execução com serviços reais.

### Validação local da v139

Foram aprovados 664 testes Python, incluindo 16 novos, e duas simulações de interface com Node.js. A [reprodução dos dois lotes](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/validacao/reproduzir_139.py) preservou duas bases de conversas, duas filas e 18 rastros de entrada. As verificações incluem os vínculos entre pergunta, pedido, origem e turno. A reprodução do turno 3 da v138 conferiu o despacho e o retorno registrado da equipe, sem solicitar novo parecer. Os turnos 4 a 8 foram conferidos com o histórico. A leitura do 7 depende da consulta do 6.

Com as provas anteriores, os turnos 9 e 1 seguiram para prévia parcial com risco regulatório. Os turnos 2 e 3 tiveram prévia aprovada. São resultados locais. A aprovação pública, os tokens e o tempo da v139 ainda precisam ser medidos em execução real.

### Turno 9 · Quando a prova existe e a aplicação permanece incerta

A fonte F4 e a leitura independente E4 sustentaram os mesmos 355 caracteres citados na proposta da v138. A regra de conferência interpretou como dúvida sobre a citação duas ressalvas referentes à base efetivamente aplicada e ao período de apuração. A frase acrescentada pelo Supervisor provocou o FAIL, mesmo com o trecho presente.

Na [v139](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/escopo_139.py), a classificação observa o objeto da negativa e exige uma transcrição delimitada e uma referência inequívoca. Uma contestação documental conserva o controle. A [verificação de suporte](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/supervisao.py) continua confrontando a proposta com a leitura da ferramenta. O auditor independente permanece ativo para risco regulatório.

Na reprodução, ficaram intactos o corpo da proposta, as fontes e as nove ressalvas originais. A décima, produzida pela regra anterior, deixou de ser gerada. A prévia ficou parcial por limites de aplicação e vigência. Uma transcrição alterada e a retirada da prova foram detectadas nos controles negativos. Nenhuma resposta ou referência de ente foi fixada no atendimento.

### Releitura no Bloco 41

A [41.2 anterior](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=lab41-2-codigo) combinou v137 com perguntas_v138_40_1 e não encontrou o extrato. A [41B](https://colab.research.google.com/drive/1Dplc6dAdpX5bHw2CgeG54MvFHIszNh5D#scrollTo=b41b-codigo) e a [41.2](https://colab.research.google.com/drive/1Gln0z-hXtSRMldQvCaPlylg7lGXPb8u0#scrollTo=lab41-2-codigo) começam em **v138, perguntas_v138_40_1, turno 1**. Para nomes no padrão perguntas_vNNN_40_lote, a [rotina de leitura](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/ligacao_41.py) identifica a versão no nome e avisa se o seletor divergir. Nomes personalizados seguem a escolha manual. Uma busca sem extrato encerra a leitura na conversa selecionada.

Os pares v137 com perguntas_v137_40_2 e v138 com perguntas_v138_40_1 coincidiram nas seis etapas de LangGraph e LangChain LCEL. Ao reproduzir a seleção divergente, a v139 recuperou o registro da v138. A 41.1 continua sendo uma simulação independente. A equivalência do componente não mede a qualidade jurídica das respostas.

A [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/P110_v139.md) preservou 1.202 células no principal e 411 no auxiliar, com 717 e 422 controles, respectivamente. Os dois cadernos mantêm inicialização própria, histórico de blocos e rastreamento. Os 76 arquivos anteriores de logs ficaram idênticos. As cópias executadas permanecem na v138. A v139 parte da base versionada, com as opções de autorização e de envio de texto sob controle do operador.

### Como repetir a validação

Em M01_D02, manter v139, compartilhado, prompts/v01 e dados/acervo_faiss_nacional.json na estrutura do projeto. Os testes usam as dependências instaladas. Para cada lote, indicar o arquivo SQLite de uma cópia encerrada e confiável, uma pasta com seus nove arquivos trace32 e o arquivo da fila correspondente. Os bancos e as credenciais não são distribuídos com esta versão.

~~~bash
python -B -m unittest -v v139.validacao.verificar_139
python -B -m v139.validacao.reproduzir_139 BANCO_137 LOGS_137 FILA_137 BANCO_138 LOGS_138 FILA_138
node v139/validacao/verificar_avisos_95.js
node v139/validacao/verificar_pausa_115.js
~~~

O primeiro comando reúne os 16 casos novos. A bateria completa carrega os módulos verificar*.py do diretório de validação e executa cada identificador de teste uma vez. A reprodução adicional não faz parte dessa contagem.

### Saída da reprodução

~~~text
v137 · 9 perguntas, 9 respostas, fila fechada, 440 operações, 50 chamadas, 139999 tokens e 28 delegações.
T9 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T9 · 355 caracteres literais preservados. Incerteza sobre o texto continua detectável.
T2 · Cache isolado e percurso completo conferidos. Nove alterações incompatíveis recusadas.
T1 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T1 · Dois planos e regime conferidos. Vigência e divergência pendentes. PDF e Web apenas propostos.
T3 · Identificação e regime separados. Sete alterações incompatíveis recusadas.
Prévia local 9 parcial regulatorio · sem decisão externa
Prévia local 2 aprovada rotina · sem decisão externa
Prévia local 1 parcial regulatorio · sem decisão externa
Prévia local 3 aprovada rotina · sem decisão externa
T4 a T8 · As cinco respostas anteriores passaram sem alteração com o contexto da conversa.
OK · Cópias de entrada inalteradas. Nenhuma chamada externa ou votação nova.
v138 · 9 perguntas, 9 respostas, fila fechada, 405 operações, 36 chamadas, 107904 tokens e 23 delegações.
Prévia local 9 parcial regulatorio · sem decisão externa
T9 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T9 · Mesma resposta e fontes da proposta, 355 caracteres íntegros. Nove ressalvas preservadas. Citação ausente ou alterada detectada.
Prévia local 2 aprovada rotina · sem decisão externa
Prévia local 1 parcial regulatorio · sem decisão externa
Prévia local 3 aprovada rotina · sem decisão externa
T4 a T8 · As cinco respostas anteriores passaram sem alteração com o contexto da conversa.
41.2 · Duas origens e seleção divergente conferidas. Saídas e percursos coincidentes.
OK · Duas bases, duas filas e 18 rastros inalterados. Sem novas chamadas a provedores nem parecer artificial.
~~~

### Verificação reproduzível dos registros acadêmicos

O [verificador local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/validacao/conferir_evidencias_139.py) recebe os arquivos originais [LS-07](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/evidencias/langsmith/v104/comparacao_A.json), [LS-08](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/evidencias/langsmith/v105/comparacao_A.json) e o [log da v122](https://drive.google.com/file/d/1JIjfciOWFI11gNSiXVnFfz87YuzKzEAo/view). A checagem confirma o escopo da busca, a versão do acervo, a seleção e a citação. Também confere os pesos, a média e a dispersão de cada rodada a partir das notas exibidas. Os valores impressos no log têm precisão limitada. A comparação admite uma diferença de até 0,001. O verificador pertence ao auxiliar técnico e fica fora do fluxo de respostas.

~~~bash
python -B -m v139.validacao.conferir_evidencias_139 LS07_JSON LS08_JSON LOG_V122_TXT
~~~

~~~text
4.6 · Mesma pergunta e mesmo acervo. Antes 20 candidatos e 0 selecionados. Depois 1 selecionado e citação conferida.
Colab e Agent Server de desenvolvimento com serviços remotos
5.3 · Rodada 1 · apoio registrado 0.637 · dispersão 0.170 · média pelas notas exibidas 0.637500
5.3 · Rodada 2 · apoio registrado 0.639 · dispersão 0.064 · média pelas notas exibidas 0.638550
5.3 · Rodada 3 · apoio registrado 0.639 · dispersão 0.024 · média pelas notas exibidas 0.639270
Convergência com revisão. A diferença de notas não determina a posição sobre o fato.
LS-07 150cc0bf19a7abe1ebdf78ac49fd61bf28dee439423cf47f637354cf144001ee
LS-08 fb21b8a5a160295d83900a5e32129fe7e29b6e62eab7995763b51185ce97ae15
Bloco 36 29973a068f246d3534f74cd06c625d8d3089bddd6bf9c5ab705246261fb7909d
~~~

Projeto e execução no Colab por Eduardo Andrade Ramos. Apoio de IA, com ChatGPT, na programação, conferência dos registros, validação local e organização da documentação. A avaliação acadêmica e a submissão permanecem sob responsabilidade do aluno.
