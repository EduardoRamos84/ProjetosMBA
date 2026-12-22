# Testes da v135 · M01.D02

[Principal](https://colab.research.google.com/drive/1qiCUSjD1bc7lFfp2rcgQdF-ENDUO6Cjn#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/17gM_mzUMRLAAqukqwsrhdFZU-__0iCrZ#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/15g4_1lUaVGwSp32FMlYKbt9nBhF3I-gp) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v135/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v135/documentacao/M01_D02_Guia_40J_v135.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v135/documentacao/M01_D02_Guia_Auxiliar_v135.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v135/documentacao/Perguntas_40J_v135.txt)

[Análise da v134](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v135/logs/Analise_v134.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v135/logs/P110_v135.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v135/logs/Validacao_v135.md)

**Versão de trabalho v135.** Eduardo Ramos executou a v134 no Colab em 21/12/2026. A v135 foi verificada localmente com os registros encerrados das versões 134 e 133. A execução com os modelos reais, a nova auditoria e a leitura remota da v135 estão pendentes. Não se atribuem economia, PASS ou conclusão de rubrica a uma reprodução local.

### Testes locais e limites da evidência

A bateria reuniu 589 testes Python e duas verificações JavaScript. As bases encerradas foram abertas em modo somente leitura, com conferência da integridade antes e depois. Conferiram-se as nove perguntas de cada versão, as entregas salvas, os registros do auditor, os rastros e os totais de tokens. Os valores históricos medem as versões anteriores.

1. Recompôs-se a resposta dos turnos 1 e 9 nas duas versões. Na v134 reapareceram os planos, o dispositivo e a ressalva de insuficiência dos dados. Na v133 não se fabricou o artigo ausente. No turno 9 a comparação ficou no corpo da proposta.
2. A proposta de complemento foi verificada sem abrir nenhuma fonte. Um cenário separado simulou a segunda leitura compatível e recusou uma alteração do total. As duas conversas permaneceram independentes nas reproduções.
3. Foram conferidos o pedido direto do segundo turno, a autoridade do quarto, a referência do sétimo e a ausência de oposição material no nono. Uma convergência anterior não determina como novos especialistas responderão.
4. Inicializações locais independentes executaram 41A, 41B, 41.1 e 41.2 usando uma cópia temporária do registro da v134. O Colab e os modelos reais da v135 permanecem pendentes.

### Rubrica 5.6 · um componente em dois frameworks

Na v134, a 41B e a 41.2 compararam uma conversa encerrada da v133. Os dois percursos tiveram seis etapas e chegaram ao mesmo artigo indicado pelo cadastro. A 41.1 confirmou quatro cenários simulados. Na v135, o padrão é a conversa encerrada da v134. A referência v133 continua disponível para conferir o cabeçalho conjunto.

| Entrada | LangGraph | LangChain LCEL | Evidência |
|---|---|---|---|
| Cabeçalho conjunto da v133 | 6 etapas | 6 etapas | Colab da v134 e leitura local |
| Planos separados da v134 | 6 etapas | 6 etapas | Leitura local na v135 |
| CNPJ ausente ou exercício incompatível | 3 etapas | 3 etapas | Simulação |
| Referências divergentes | 5 etapas | 5 etapas | Simulação |

LCEL encadeia transformações e ramificações com pouco código de coordenação. LangGraph explicita estados, desvios, interrupções e retomada. Por isso o atendimento permanece no grafo. A equivalência observada é do componente de leitura da referência cadastral. Ela não valida juridicamente o ato nem compara o desempenho de dois agentes completos.

P110 conferida contra a v134 versionada. O principal preservou 1.201 células, 383 de código e 717 controles. O auxiliar preservou 411 células, 134 de código e 422 controles. Os 64 arquivos históricos em logs foram conservados byte a byte.

### Reprodução local

A partir da pasta M01_D02, com as dependências preparadas, utilize cópias confiáveis e fechadas de cada conversa. Use uma pasta de nove trace32 por execução. As verificações locais com substitutos de modelos não medem custo ou qualidade de uma nova resposta de provedor.

```bash
python -B -m v135.validacao.reproduzir_135 BANCO_V134 PASTA_TRACE32_V134 BANCO_V133 PASTA_TRACE32_V133
python -B -m v135.validacao.reproduzir_134 BANCO_V133 PASTA_TRACE32_V133
python -B -m unittest v135.validacao.verificar_135
node v135/validacao/verificar_avisos_95.js
node v135/validacao/verificar_pausa_115.js
```

### Como avaliar a rodada

| Turno | O que conferir |
|---|---|
| 1 | Separar instalação, pacote, prontidão, fila e execução. Conferir a data, os planos, a composição e a prova legislativa. Distinguir uma referência cadastral de um trecho efetivamente lido. |
| 2 | Verificar se o pedido limitado ao dado e à fonte foi atendido. Anotar o motivo de uma eventual segunda leitura. |
| 4 | Exigir cargo, titular, ente, data e origem compatíveis. A fonte alternativa deve ser testada separadamente quando necessário. |
| 7 | Confirmar retomada do contexto, artigo, página e ressalva sobre vigência. |
| 9 | Verificar se a hipótese mantém “só”. Conferir no corpo a base do ente, a base da taxa, o período, a proporcionalidade e a vigência. Identificar o controle e o item no caso de veto. |

Para a gravação, mostre uma consulta, uma delegação e uma decisão de controle na interface exigida. Informe se o servidor já estava preparado. Preserve a distinção entre simulações e execução com provedores.
