# M01.D02 · Guia do auxiliar · v140

[Principal](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=aux-inicio) · [Pasta v140](https://drive.google.com/drive/folders/1MR4JnEI9HJZWFwVSquWxTtja2WH-2qZF) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v140)

[Guia 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/M01_D02_Guia_40J_v140.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/M01_D02_Guia_Auxiliar_v140.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/Perguntas_40J_v140.txt) · [Documentação no Drive](https://drive.google.com/drive/folders/1LQTvslmCE8G1H-on_bSQOEiija2F99VB)

[Análise da v139](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Analise_v139.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/P110_v140.md) · [Validação local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Validacao_v140.md) · [Rubricas 4.6 e 5.3](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Evidencias_4_6_e_5_3_v140.md)

**21/12/2026 · Brasília**  
Eduardo executou a v139 no Colab. A v140 foi validada localmente com registros das versões 138 e 139. Permanecem em aberto o parecer independente, a entrega efetiva das respostas e o desempenho da nova execução.

### Conferência do auxiliar

1. Abra o [auxiliar](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=aux-inicio) em sessão própria e inicialize o caderno. A [41.1](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab41-1-codigo) compara quatro cenários simulados. Para reler a conversa histórica no [Bloco 41.2](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab41-2-codigo), mantenha v139, perguntas_v139_40_1 e turno 1. A leitura local dispensa chamadas de modelo.
2. Após encerrar o lote novo no principal, releia v140 e perguntas_v140_40_1. Confira [40.6D](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab40-trilha-codigo), [40.6E](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab40-fidelidade-codigo), [40.6F](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab40-prazos-codigo) e [40.6G](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab40-delegacoes-codigo). Compare com os painéis da mesma conversa no principal.
3. A 41.2 também pode usar o novo lote depois de encerrado. Confira a versão impressa, o turno e o nome. Se o pedido não tiver um extrato inequívoco, preserve a indicação de falta de evidência. A releitura não exige reenviar as perguntas.

### Bloco 41 · Releitura no principal e no auxiliar

Na execução anterior, a [41B](https://colab.research.google.com/drive/1Dplc6dAdpX5bHw2CgeG54MvFHIszNh5D#scrollTo=b41b-codigo) e a [41.2](https://colab.research.google.com/drive/1Gln0z-hXtSRMldQvCaPlylg7lGXPb8u0#scrollTo=lab41-2-codigo) recuperaram a v138. Ao reler a própria v139, as três consultas compatíveis impediram a seleção. A [rotina compartilhada](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/ligacao_41.py) passou a conferir as mesmas leituras usadas na resposta. O nome padronizado determina a versão, com aviso quando há divergência. Nomes personalizados usam a seleção manual.

Na v140, a [41B](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b41b-codigo) e a [41.2](https://colab.research.google.com/drive/1JUR1lQIl1Rtngh8As4XGJfuqP3UZyIrV#scrollTo=lab41-2-codigo) abrem em **v139, perguntas_v139_40_1, turno 1**. As reproduções da v138 e da v139 apontaram para o mesmo artigo em seis etapas idênticas de LangGraph e LangChain LCEL. Um turno inexistente continuou sem extrato. A 41.1 usa quatro cenários simulados. A equivalência dos percursos serve para avaliar o componente de ligação entre cadastro e pesquisa normativa.

A [conferência da v139](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/logs/Analise_v139.md) confrontou os nove rastros locais com as exportações relidas do LangSmith pelo SDK da 40K. Os 447 eventos e nove raízes somaram 456 registros. Identificadores, marcos e tokens coincidiram. Sete rastros incluíram textos filtrados. Os turnos 1 e 9 enviaram somente telemetria. As propostas retidas e os pareceres foram lidos no banco local.

Os quatro painéis da 40K.1A até a 40K.1D coincidiram com a 40.6D até a 40.6G do auxiliar, descontados os títulos. A 40K.1 ficou sem saída salva no Colab. A conferência local da rota encontrou oito autorizações, um pedido de esclarecimento e nenhuma divergência com a matriz. A fila terminou livre e o servidor foi encerrado.

### Conferência do principal

1. Em sessão própria, acione a [inicialização](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=inicio19). Se desejar reler a execução anterior, use a 41A e a [41B](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b41b-codigo) com v139, perguntas_v139_40_1 e turno 1.
2. Para a rodada nova, abra a [40J](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b40j-codigo) e use **perguntas_v140_40_1**. Mantenha o perfil Técnico, o modo Persistente, SUPABASE e Queue. Para a comparação, preserve os modelos da v139. Consultas reais podem consumir créditos. A autorização e as opções do LangSmith são independentes.
3. Envie as [nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v140/documentacao/Perguntas_40J_v140.txt) na ordem original uma única vez. Aguarde a fila ficar livre. Confira a [40K](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b40k-codigo) com a versão v140 e compare com v139, perguntas_v139_40_1.
4. Examine a rota, o [consenso](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b40k-consenso-codigo), a [auditoria](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b40k-fidelidade-codigo), os prazos e as delegações. Observe se no turno 9 o artigo está apoiado pela leitura, se permanecem as lacunas de aplicação e qual foi o parecer independente. No 1, confira os componentes por plano e o artigo indicado pelo cadastro. Verifique se as incertezas sobre vigência e divergência foram mantidas.
5. Finalize o servidor na [40L](https://colab.research.google.com/drive/1OCMCJuy25sDw-xn9dMzjw3HPSmxX_Lnj#scrollTo=b40l-codigo) após o encerramento dos pedidos.
