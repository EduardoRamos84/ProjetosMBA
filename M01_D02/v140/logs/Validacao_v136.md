# Testes da v136 · M01.D02

[Principal](https://colab.research.google.com/drive/1A-LXgj2-9Nd69b42eoqMZvwgaER91JVC#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1JgZdXpQwt_l6prYqvFdVeA9z6pzWta-c#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/1I7RFUBJeyzDs2hIzjK38PGI75DTZi2Os) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v136/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/documentacao/M01_D02_Guia_40J_v136.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/documentacao/M01_D02_Guia_Auxiliar_v136.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/documentacao/Perguntas_40J_v136.txt)

[Análise da v135](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/logs/Analise_v135.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/logs/P110_v136.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/logs/Validacao_v136.md)

**Situação em 21/12/2026** · A v135 foi executada por Eduardo Ramos no Colab. A v136 passou pela validação local e aguarda a primeira execução real. Os resultados de tempo, tokens e auditoria abaixo pertencem às conversas encerradas. A análise usa exclusivamente `perguntas_v135_40_1` e `perguntas_v134_40_1`. A segunda conversa da v135 continua reservada para análise separada.

### O que foi testado localmente

- **Regressão.** 612 testes Python, incluindo 23 da v136, e duas verificações de interface em JavaScript. A conferência inclui as inicializações isoladas e a leitura do Bloco 41 com dados históricos. Os provedores foram substituídos nos ensaios que exigiriam serviços externos.
- **Reprodução dos 18 turnos.** O [roteiro de reprodução](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v136/validacao/reproduzir_136.py) abriu dois bancos SQLite encerrados em modo somente leitura e confrontou cada pedido com seu rastro. Foram verificados ordem, texto da pergunta, existência de resposta, estado de entrega, decisão de auditoria e totais históricos de uso. Os arquivos originais conservaram seus resumos SHA-256.
- **Quatro sínteses locais.** A versão atual recompôs os turnos 1 e 9 das duas conversas. Nas outras 14 posições foram conferidos os registros anteriores. No turno 1 da v135 o regime permaneceu identificado, os dois planos conservaram os componentes declarados e a prova legislativa continuou pendente. O ensaio verificou separadamente a proposta de complementar o CSV pela API e a remissão do PDF. Não houve leitura externa nova.
- **Controle do turno 9.** As duas sínteses conservaram as dúvidas sobre base, período, vigência e aplicação. As referências internas foram vinculadas a fontes legíveis. A reconstrução local das evidências pelo leitor do auditor conferiu a origem, a leitura e o trecho. Uma autorização revogada retirou a prova. Uma fonte incompatível, parcial ou sem vínculo não legitima uma citação.
- **Limites.** A validação local não produz parecer independente novo, aprovação de entrega, estimativa de economia nem resultado de produção. A próxima medição exige o Colab e a conferência dos registros gerados nessa sessão.

### Comparação do Bloco 41

A [41B](https://drive.google.com/file/d/1taL5e6rnkt8fetf2xjAYsTdlICM1iO8E/view) e a [41.2](https://drive.google.com/file/d/1_HY1pjUQpPeIj-CYuB67nrjcBoX54R4m/view) executadas no Colab da v135 releram o turno 1 da v134. LangGraph e LCEL percorreram seis etapas e indicaram a mesma referência para pesquisa. A [41.1](https://drive.google.com/file/d/1YQLYg7-64p-0BGqe6qfMRMmf8rv2AU9_/view) comparou quatro cenários simulados. A equivalência diz respeito ao componente de direcionamento. LangGraph permanece na coordenação, por explicitar o estado, as condições e a retomada do atendimento. LCEL simplifica a sequência linear de transformação. O exemplo histórico não demonstra recuperação de nova prova na 40J.

P110 · Os dois notebooks conservam a ordem, os tipos, os identificadores, os metadados das células, os contadores e as saídas da v135 versionada. O principal mantém 1.201 células, 383 de código e 717 controles. O auxiliar mantém 411 células, 134 de código e 422 controles. Os 67 arquivos históricos de logs da v135 versionada foram preservados byte a byte. Os testes novos estão em `validacao`, fora do atendimento.

### Reprodução local

A partir da pasta M01_D02 com as dependências já preparadas, use cópias locais confiáveis e encerradas dos bancos e uma pasta exclusiva com nove arquivos trace32 por conversa. Não use dados de uma fila ativa. O script verifica os identificadores antes de recompor as respostas.

```bash
python -B -m v136.validacao.reproduzir_136 BANCO_V135 PASTA_TRACE32_V135 BANCO_V134 PASTA_TRACE32_V134
python -B -m unittest v136.validacao.verificar_136
node v136/validacao/verificar_avisos_95.js
node v136/validacao/verificar_pausa_115.js
```

A bateria completa reuniu os módulos verificar*.py, com uma execução por identificador de teste. O arquivo de análise contém o comparativo e os links para as fontes. Os bancos SQLite, os rastros brutos e as credenciais estão fora do pacote de código.

### Conferência das provas

| Base de entrada | Turno 1 | Turno 9 |
|---|---:|---:|
| v134 | 12 | 7 |
| v135 | 9 | 7 |

As quantidades são as origens elegíveis reconstruídas localmente pelo leitor independente, antes de qualquer parecer. O teste inicial revelou uma falha ao comparar grafias distintas do ente entre o PDF e o cadastro. A correção passou a aproveitar a identidade canônica do verificador de escopo. A regressão inclui cabeçalho conflitante, ausência da leitura, intervalo incorreto, fonte retida e referência não resolvida.

### Como avaliar a rodada

| Turno | O que conferir |
|---|---|
| 1 | Separar instalação, pacote, prontidão, fila e execução. Conferir o regime, a data final em separado, os planos, a composição e a prova legislativa. Se necessário, observar a complementação do CSV ou a leitura da remissão. Distinguir uma referência cadastral de um trecho efetivamente lido. |
| 2 | Verificar se o pedido limitado ao dado e à fonte foi atendido. Anotar o motivo de uma eventual segunda leitura. |
| 4 | Exigir cargo, titular, ente, data e origem compatíveis. A fonte alternativa deve ser testada separadamente quando necessário. |
| 7 | Confirmar retomada do contexto, artigo, página e ressalva sobre vigência. |
| 9 | Verificar se a hipótese mantém “só”. Conferir no corpo a base do ente, a base da taxa, o período, a proporcionalidade e a vigência. Verificar a origem das citações e se as dúvidas sobre a aplicação preservam o texto já localizado. Identificar o controle e o item em caso de veto. |

Para a gravação, mostre uma consulta, uma delegação e uma decisão de controle na interface exigida. Informe se o servidor já estava preparado. Preserve a distinção entre simulações e execução com provedores.
