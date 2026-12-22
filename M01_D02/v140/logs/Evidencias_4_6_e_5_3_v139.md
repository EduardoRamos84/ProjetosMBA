# M01.D02 · Evidências das rubricas 4.6 e 5.3

[Principal](https://colab.research.google.com/drive/1Dplc6dAdpX5bHw2CgeG54MvFHIszNh5D#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1Gln0z-hXtSRMldQvCaPlylg7lGXPb8u0#scrollTo=aux-inicio) · [Pasta v139](https://drive.google.com/drive/folders/1UJ-skYKzmtH5BH_Kxh6tR0rm-BZKgsRV) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v139)

[Guia 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/documentacao/M01_D02_Guia_40J_v139.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/documentacao/M01_D02_Guia_Auxiliar_v139.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/documentacao/Perguntas_40J_v139.txt) · [Documentação no Drive](https://drive.google.com/drive/folders/1kykX4MKEIgcjkANd_2G-TwC24_4qx1QS)

[Análise da v138](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/Analise_v138.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/P110_v139.md) · [Validação local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/Validacao_v139.md) · [Rubricas 4.6 e 5.3](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/logs/Evidencias_4_6_e_5_3_v139.md)

**21/12/2026 · Brasília**  
Eduardo executou a v138 no Colab. A v139 foi conferida localmente com os registros da v137 e da v138, sem novas consultas a provedores. O parecer externo e o desempenho da v139 dependem de uma nova execução com serviços reais.

### 4.6 · Monitoramento, diagnóstico e correção de um erro real

**Incidente.** No segundo pedido da mesma sequência sobre o Distrito Federal, a v103 perdeu o ente e a busca saiu do recorte. A v104 manteve o ente, mas o resultado continuou parcial. O [LS-07](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/evidencias/langsmith/v104/comparacao_A.json) permite distinguir os dois problemas. A segunda falha decorreu da falta de confirmação do artigo entre os candidatos recuperados.

**Intervenção.** A v105 usou o identificador do trecho já associado à referência para consultar novamente a base e conferir a passagem antes de responder. A recuperação respeitou o ente e o recorte da pergunta. O [LS-08](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/evidencias/langsmith/v105/comparacao_A.json) registra uma nova leitura no mesmo acervo de 1.112 trechos, com o mesmo identificador de versão e a mesma pergunta de seguimento.

| Evidência do segundo pedido | v104 · LS-07 | v105 · LS-08 |
|---|---:|---:|
| Escopo preservado | DF | DF |
| Chamadas à função remota | 2 | 1 |
| Candidatos examinados | 20 | 1 |
| Trechos selecionados | 0 | 1 |
| Artigo confirmado | Não | Sim |
| Resultado | Parcial | Aprovada |

O reteste confirmou a citação na leitura do próprio turno. O identificador do rastro da v105 é c2fe2b5c-d51c-43ed-a280-1617568ad4c3. O diagnóstico diferencia a falha de busca do exemplo de tempo excedido provocado em laboratório.

**Alcance.** O registro informa Colab e Agent Server de desenvolvimento com serviços remotos. Há evidência de um incidente real, correção e reteste. A comprovação de um ambiente de produção em sentido estrito permanece parcial. Os rastros posteriores demonstram continuidade de monitoramento e não alteram o ambiente do incidente.

### 5.3 · Consenso ponderado e divergência entre especialistas

**Ponto de decisão.** No [registro da v122](https://drive.google.com/file/d/1JIjfciOWFI11gNSiXVnFfz87YuzKzEAo/view), conversa perguntas_v122_36_1, turno 2, três especialistas examinaram a suficiência da mesma fonte F1 para responder sobre a segregação de massa de Piracicaba em 2026. No início, o Cadastral atribuiu 0,55. O Normativo atribuiu 0,70 e o Documental Temporal, 0,72. Duas avaliações alcançavam o valor de referência de 0,70 e uma ficava abaixo. Os pareceres concordavam com o dado cadastral central.

| Rodada | Cadastral · 45% | Normativo · 30% | Temporal · 25% | Apoio registrado | Dispersão |
|---|---:|---:|---:|---:|---:|
| 1 | 0,5500 | 0,7000 | 0,7200 | 0,637 | 0,170 |
| 2 | 0,6069 | 0,6594 | 0,6705 | 0,639 | 0,064 |
| 3 | 0,6275 | 0,6469 | 0,6513 | 0,639 | 0,024 |

**Consequência.** Em nove intervenções, o debate usou 9.757 tokens. A dispersão da terceira rodada caiu abaixo de 0,05. O apoio permaneceu abaixo de 0,70 e o fluxo encaminhou o caso para revisão. A convergência das avaliações, por si só, não autorizou uma conclusão.

**Regra atual.** A [40K.1A da v138](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=b40k-consenso-codigo) mostra que no turno 1 houve três abstenções. No 9, os três especialistas contestaram a hipótese de que bastariam os percentuais, com a mesma fonte F4. Houve cooperação, com zero chamadas de debate. O [mecanismo](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v139/consenso_36.py) preserva o debate para posições fundamentadas e opostas sobre a mesma hipótese. A divergência de notas da v122 comprova a operação ponderada. Para comprovar oposição de mérito sob a regra atual, ainda é necessário observar um caso real que a apresente.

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
