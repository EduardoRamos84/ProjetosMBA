# M01.D02 · Validação local da v140

[Principal](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=aux-inicio) · [Pasta v140](https://drive.google.com/drive/folders/1MR4JnEI9HJZWFwVSquWxTtja2WH-2qZF) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v140)

[Guia 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/M01_D02_Guia_40J_v140.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/M01_D02_Guia_Auxiliar_v140.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/Perguntas_40J_v140.txt) · [Documentação no Drive](https://drive.google.com/drive/folders/1LQTvslmCE8G1H-on_bSQOEiija2F99VB)

[Análise da v139](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Analise_v139.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/P110_v140.md) · [Validação local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Validacao_v140.md) · [Rubricas 4.6 e 5.3](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Evidencias_4_6_e_5_3_v140.md)

**21/12/2026 · Brasília**  
Eduardo executou a v139 no Colab. A v140 foi validada localmente com registros das versões 138 e 139. Permanecem em aberto o parecer independente, a entrega efetiva das respostas e o desempenho da nova execução.

### Validação local da v140

Passaram 696 testes Python, incluindo 32 casos novos, e duas simulações de interface em Node.js. A [reprodução local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/validacao/reproduzir_140.py) verificou as dezoito perguntas, os vínculos com as duas filas e os totais históricos. A leitura preservou os dois bancos e todos os rastros. Os controles negativos incluem texto normativo adulterado ou ausente, negativa documental, envio diferente, valor incompatível, referência ambígua e turno inexistente.

Para o turno 1, a reprodução confrontou o conteúdo de dez provas na v138 e de catorze na v139. Para o 9 foram quatro provas por versão. Os dois pedidos mantiveram o risco regulatório e geraram prévias parciais. A 41B e a 41.2 funcionaram nas duas versões. A verificação local não solicita parecer externo e não mede o custo ou o tempo de uma nova conversa.

### Turno 9 · Alcance da ressalva

O auditor da [v139](https://colab.research.google.com/drive/1Dplc6dAdpX5bHw2CgeG54MvFHIszNh5D#scrollTo=b40k-fidelidade-codigo) reconheceu os seis itens pedidos. Uma ressalva combinou duas orações sobre vigência. O Supervisor associou uma negativa da primeira oração ao artigo da segunda e acrescentou uma dúvida indevida sobre a citação. Essa contradição motivou o veto.

A [conferência da v140](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/conciliacao_140.py) separa as orações e verifica a que se refere cada negativa. A [supervisão](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/supervisao.py) só dispensa o alerta de correspondência quando a citação tem apoio e a dúvida se limita à aplicação. Dúvidas sobre a localização ou o conteúdo do dispositivo continuam sob controle.

Na reprodução dos dois pedidos, o trecho do art. 48 coincidiu com os 355 caracteres da fonte F4 e da evidência E4. Permaneceram as nove ressalvas da v138 e as oito da v139. O aviso indevido deixou de aparecer. Retirar a fonte ou alterar a passagem fez a checagem detectar falta de suporte. A igualdade entre percentuais, isoladamente, segue insuficiente para comprovar o cumprimento do limite.

### Turno 1 · Composição por plano e artigo correspondente

A v139 trouxe três leituras do mesmo envio do CADPREV, uma da categoria Todas e duas de Ente. A seleção anterior admitia no máximo duas leituras nessa situação. Havia ainda dois artigos da mesma lei. A proposta acabou negando a existência de informações presentes nas próprias fontes.

A [conciliação](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/conciliacao_131.py) preserva cada leitura e exige compatibilidade de origem, ente, exercício, envio, planos, bases e valores. A leitura mais abrangente tem preferência após a concordância. Um conflito bloqueia a escolha. A [composição](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/composicao_135.py) confronta a referência cadastral com o cabeçalho e o início do dispositivo. Uma simples remissão a outro artigo não basta.

Nas duas reproduções, os dados de Piracicaba voltaram à prévia. O Financeiro e o Previdenciário registraram, cada um, 22,00% de patronal declarada, com 19,70% do ente e 2,30% de taxa. O PDF sustenta a referência à LC 219/2008, art. 5º, página 2. A vigência, o enquadramento dos grupos e a existência de divergência permanecem sem conclusão. Os valores e o artigo foram obtidos dos registros. Nenhum deles é uma resposta fixa do agente.

### Bloco 41 · Releitura no principal e no auxiliar

Na execução anterior, a [41B](https://colab.research.google.com/drive/1Dplc6dAdpX5bHw2CgeG54MvFHIszNh5D#scrollTo=b41b-codigo) e a [41.2](https://colab.research.google.com/drive/1Gln0z-hXtSRMldQvCaPlylg7lGXPb8u0#scrollTo=lab41-2-codigo) recuperaram a v138. Ao reler a própria v139, as três consultas compatíveis impediram a seleção. A [rotina compartilhada](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/ligacao_41.py) passou a conferir as mesmas leituras usadas na resposta. O nome padronizado determina a versão, com aviso quando há divergência. Nomes personalizados usam a seleção manual.

Na v140, a [41B](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b41b-codigo) e a [41.2](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab41-2-codigo) abrem em **v139, perguntas_v139_40_1, turno 1**. As reproduções da v138 e da v139 apontaram para o mesmo artigo em seis etapas idênticas de LangGraph e LangChain LCEL. Um turno inexistente continuou sem extrato. A 41.1 usa quatro cenários simulados. A equivalência dos percursos serve para avaliar o componente de ligação entre cadastro e pesquisa normativa.

A [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/P110_v140.md) manteve 1.202 células e 717 controles no principal, 411 células e 422 controles no auxiliar. As inicializações continuam independentes. Foram preservados os 80 arquivos históricos de logs e as cópias executadas da v139. As autorizações de consulta e envio ao LangSmith permanecem a cargo do operador.

### Como repetir a validação

Em M01_D02, manter v140, compartilhado, prompts/v01 e dados/acervo_faiss_nacional.json na estrutura do projeto. Os testes usam as dependências instaladas. Para cada lote, indicar o arquivo SQLite de uma cópia encerrada e confiável, uma pasta com seus nove arquivos trace32 e o arquivo da fila correspondente. Os bancos e as credenciais não são distribuídos com esta versão.

~~~bash
python -B -m unittest -v v140.validacao.verificar_140
python -B -m v140.validacao.reproduzir_140 BANCO_138 LOGS_138 FILA_138 BANCO_139 LOGS_139 FILA_139
node v140/validacao/verificar_avisos_95.js
node v140/validacao/verificar_pausa_115.js
~~~

O primeiro comando reúne os 32 casos novos. A bateria completa carrega os módulos verificar*.py do diretório de validação e executa cada identificador de teste uma vez. A reprodução adicional não faz parte dessa contagem.

### Saída da reprodução

~~~text
v138 · Nove perguntas e respostas. Operações, chamadas, tokens e delegações originais (405, 36, 107904, 23)
41B e 41.2 · Mesmo artigo e seis etapas nas duas implementações. Turno inexistente recusado. Nove rotas conferidas.
T9 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T9 · 355 caracteres iguais em F4 e E4. 9 ressalvas originais. Sem aviso indevido. Ausência e alteração detectadas.
T1 · origens, leituras e texto confrontados com 10 provas reconstruídas.
T1 · Regime, duas composições e artigo do cadastro com prova própria. Divergência e vigência permanecem sem conclusão.
T1 e T9 · Prévias parciais, risco regulatório mantido. Não houve novo parecer.
v139 · Nove perguntas e respostas. Operações, chamadas, tokens e delegações originais (447, 47, 159926, 26)
41B e 41.2 · Mesmo artigo e seis etapas nas duas implementações. Turno inexistente recusado. Nove rotas conferidas.
T9 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T9 · 355 caracteres iguais em F4 e E4. 8 ressalvas originais. Sem aviso indevido. Ausência e alteração detectadas.
T1 · origens, leituras e texto confrontados com 14 provas reconstruídas.
T1 · Regime, duas composições e artigo do cadastro com prova própria. Divergência e vigência permanecem sem conclusão.
T1 e T9 · Prévias parciais, risco regulatório mantido. Não houve novo parecer.
OK · Duas bases, duas filas e 18 rastros inalterados. Sem serviços externos.
~~~

### Verificação reproduzível dos registros acadêmicos

O [verificador local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/validacao/conferir_evidencias_139.py) recebe os arquivos originais [LS-07](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/evidencias/langsmith/v104/comparacao_A.json), [LS-08](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/evidencias/langsmith/v105/comparacao_A.json) e o [log da v122](https://drive.google.com/file/d/1JIjfciOWFI11gNSiXVnFfz87YuzKzEAo/view). A checagem confirma o escopo da busca, a versão do acervo, a seleção e a citação. Também confere os pesos, a média e a dispersão de cada rodada a partir das notas exibidas. Os valores impressos no log têm precisão limitada. A comparação admite uma diferença de até 0,001. O verificador pertence ao auxiliar técnico e fica fora do fluxo de respostas.

~~~bash
python -B -m v140.validacao.conferir_evidencias_139 LS07_JSON LS08_JSON LOG_V122_TXT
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
