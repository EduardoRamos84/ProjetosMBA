# M01.D02 · Revisão da v140 após as conversas R3 e R4

**22 de dezembro de 2026 · Bloco 40 · ProjetosMBA**

A revisão trata quatro pontos do atendimento. A triagem pode corrigir uma inconsistência recuperável, a consulta de histórico conserva todos os períodos comprovados, a pesquisa de normas separa as alíquotas e a consulta cadastral simples usa os dados conferidos sem exigir uma nova síntese. O controle de acesso, a conferência, a auditoria seletiva e a retenção de respostas continuam ativos.

## Evidência de partida

| Conversa no principal Final | Turnos | Aprovadas | Parciais | Retidas | Tempo somado | Tokens registrados |
|---|---:|---:|---:|---:|---:|---:|
| v140_R3 | 3 | 3 | 0 | 0 | 31,147 s | 31.057 |
| v140_R4 | 16 | 8 | 4 | 4 | 209,783 s | 118.347 |

Os números são das execuções anteriores à revisão. Na R4, as falhas nos turnos 8, 13 e 14 ficaram sem contagem de tokens. O consumo total desses três turnos é desconhecido.

Os bancos originais foram lidos em modo somente leitura. Os 19 registros tiveram os identificadores e a sequência de integridade conferidos. A reprodução local usou as perguntas e o contexto dos 19 turnos, 16 planos de triagem registrados, as mensagens das ferramentas e uma cópia do cache cadastral. Os bancos, as respostas privadas, os rastros completos e as credenciais ficaram fora da distribuição.

## Resultado dos testes locais

| Conversa e turno | O que foi verificado | Resultado observado |
|---|---|---|
| R3 · 1 a 3 | Sequência completa de Piracicaba com cache preenchido e com cache inicialmente vazio. Os serviços foram simulados com os registros disponíveis. | Três entregas aprovadas em cada cenário. A primeira preservou RPPS e a data cadastrada. A segunda trouxe 22,00% por plano, com 19,70% do ente e 2,30% de taxa. A terceira trouxe 11,00% para os ativos em cada plano. |
| R4 · 1, 2, 3, 5, 7, 9, 10 e 12 | Triagem e verificação das propostas com as leituras originais. | Os recortes foram preservados e o verificador local aceitou as propostas sem erros. Não houve nova pesquisa externa. |
| R4 · 4 | Identificação sem UF explícita, seguida de leitura do regime. | Resposta aprovada com município, UF, regime, data e fonte do mesmo pedido. Homônimos ou CNPJ divergente impedem a saída direta. |
| R4 · 6 e 11 | Conferência das propostas registradas com o diagnóstico de catálogo ausente. | Em Piracicaba, a referência cadastral à LC 219/2008, art. 6º, continuou sem confirmação do texto legal. Para o DF, o trecho do art. 73 foi preservado no tema de segregação. Não se afirmou vigência atual. |
| R4 · 8 | Falha simulada seguida de intenção válida e leitura de Piracicaba reaproveitada como entrada de teste. | A consulta recuperou o ente da conversa. A entrega foi aprovada com o período e os atos ordenados. |
| R4 · 13 | Falha simulada, nova triagem e consulta patronal ao cache do DF. | Aprovada. O ano de 2026 veio da leitura e das fontes do turno 12. Ambos os planos apresentaram 28,00%, com 27,50% do ente e 0,50% de taxa. |
| R4 · 14 | Falha simulada seguida de indicação de ambiguidade. | O agente pediu para especificar ativos, aposentados, pensionistas ou os três grupos. Não houve consulta a ferramentas. |
| R4 · 15 | Planejamento das três rubricas com a conversa original e com a continuidade corrigida dos turnos 13 e 14. | Nenhuma das buscas herdou o dispositivo da segregação. Os retornos antigos, reapresentados às buscas como teste negativo, deixaram três lacunas. Um trecho fictício pertinente comprovou apenas uma rubrica em outro cenário. |
| R4 · 16 | Fluxo de entrega com as duas leituras originais e as decisões de delegação simuladas. | Aprovada com 43 registros em três períodos. DF com RPPS desde 13/04/1960. Ibaté com RGPS de 10/04/1907 a 02/12/1979 e RPPS desde 03/12/1979. |

As datas e alíquotas acima descrevem as leituras dos testes. A validação foi técnica e não constituiu parecer jurídico. Não há valores nem respostas por município incorporados ao fluxo de atendimento.

### O que o ensaio comprova

- A triagem registrou o campo e o tipo das falhas simuladas, sem copiar valores da entrada. A resposta inválida original do modelo não foi salva na R4. Os três casos reproduziram inconsistências possíveis do contrato, sem atribuir uma causa específica aos erros históricos. Um novo erro encerra a tentativa de reparo. O prazo, a suspensão, o orçamento e a autorização continuam obrigatórios.
- Na R3, a simulação percorreu a sequência com três classificações fornecidas localmente e quatro leituras de ferramentas por rodada. As consultas simples não precisaram de pareceres adicionais. A execução original registrou 12 chamadas de modelo e quatro leituras. Essa diferença no fluxo não estabelece uma economia real de tokens ou tempo.
- No histórico, a conferência verifica o identificador da chamada, ente, UF, CNPJ, fonte, totais e datas. A ordenação cronológica ocorre dentro de cada período. A mensagem resumida permanece junto do retorno detalhado. Leituras repetidas, truncadas, bloqueadas ou conflitantes foram testadas.
- Na pesquisa conjunta, cada rubrica passa pelas fontes disponíveis até obter apoio ou esgotar o plano. Na falta do catálogo, o ensaio fez três consultas vetoriais e três buscas web simuladas. Um artigo só entra na proposta quando há texto e fonte vinculados à leitura. O auditor simulado vetou duas propostas e a entrega foi retida. Em outro cenário, uma aprovação simulada com um trecho fictício manteve duas lacunas e a entrega parcial. A confirmação real das três normas ainda depende de novas leituras.
- A pasta entregue não contém o catálogo opcional de PDFs. O servidor reconhece o catálogo e os PDFs situados em `codigo/dados/acervo_textual` quando presentes. O ensaio verificou o empacotamento com uma planilha local de teste e um arquivo de exemplo. A validação não incluiu a leitura de um novo acervo jurídico. A ausência de PDFs ou do índice externo FAISS no ambiente isolado não demonstra inexistência de lei.

## P110 e integridade

A base de comparação foi a [distribuição anterior do GitHub](https://github.com/EduardoRamos84/ProjetosMBA/tree/351006409b013ebb90e78b1a1224d7ba534a7176/M01_D02) e a versão própria de cada arquivo do Drive. Os quatro notebooks foram verificados separadamente em cada plataforma.

| Por arquivo | Cada principal | Cada auxiliar |
|---|---:|---:|
| Células | 1.202 | 411 |
| Células de código | 383 | 134 |
| Controles do formulário | 717 | 422 |
| Definições em células de código | 808 | 19 |
| Links internos de navegação conferidos | 507 | 228 |
| Células alteradas | 3 | 2 |
| Células removidas | 0 | 0 |

A conferência comparou identificadores, tipos, ordem, definições, controles, links, metadados, contadores e saídas. O principal Final do Drive conservou as três células com saídas e os parâmetros da execução anterior. A cópia do GitHub permanece limpa. As alterações correspondentes são iguais nos dois principais e nos dois auxiliares. As células do auxiliar 40.6B leram as duas conversas e exibiram um diagnóstico sintético adicional.

A abertura isolada usou apenas a pasta ProjetosMBA e incluiu as duas entradas principais, as duas auxiliares e a cópia em uso do Drive. A autorização de chamadas ficou desligada na sessão de teste. O teste de integridade conferiu os 300 arquivos do congelamento original, 290 em uso e 10 preservados nos dois arquivos ZIP. O ZIP anterior e o respectivo manifesto permaneceram intactos. Os cinco originais adicionais estão em `originais_revisao_R3_R4.zip`. O manifesto `revisao_R3_R4.sha256` cobre 23 arquivos, incluindo o ZIP e o manifesto anteriores. Os 55 itens do E3 e os oito recortes CSV foram verificados.

## Repetição

Na pasta `M01_D02/02_Agente_v140/codigo`, com as dependências locais instaladas, execute os comandos abaixo. Para o notebook com saídas já salvas, acrescente `--em-uso` ao primeiro comando.

```bash
python -B conferir_projeto.py
python -B validar_suite.py memoria_ente custeio_conversa revisao_conversas
python -B validar_suite.py
python -B demonstrar_sem_chaves.py
```

A suíte completa passou nos 742 testes em 237,873 s no ambiente local. Os 46 testes de memória, custeio e revisão, incluindo os 18 novos, fazem parte desse total. A demonstração sem chaves passou nos 36 testes que executa. Os cenários que simulam falhas para validar o registro de inconclusão conservam esse resultado intencional. O tempo da suíte mede os testes locais, sem relação direta com a latência do agente em uso.

Para medir o resultado com provedores reais, encerre o servidor na 40L, reinicie a sessão e execute a inicialização comum. Na 40J, repita a sequência da R3 em `v140_R5` e a da R4 em `v140_R6`, em conversas separadas. Use o mesmo perfil, provedor, parâmetros e condições de cache e registre o estado inicial do cache. Após encerrar, abra o auxiliar em outra sessão e consulte a 40.6B e os painéis 40.6D a 40.6G. As consultas conectadas podem gerar custos.

Revisão e testes com assistência de IA. A execução conectada após a revisão, o consumo real, o tempo e a conferência remota no LangSmith permanecem pendentes.
