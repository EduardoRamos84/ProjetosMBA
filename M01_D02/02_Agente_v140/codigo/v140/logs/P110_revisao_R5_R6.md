# M01.D02 · Revisão da v140 após as conversas R5 e R6

**22/12/2026 · ProjetosMBA · Bloco 40**

O principal Final registrou quatro retenções na R6. Nos testes locais, as respostas sobre o CRP e o histórico de Piracicaba passaram pela conferência. As duas perguntas sobre normas seguiram sujeitas às provas disponíveis e ao parecer do auditor.

## Execução original no Colab

| Conversa | Turnos | Aprovadas | Parciais | Retidas | Tempo somado | Tokens registrados |
|---|---:|---:|---:|---:|---:|---:|
| v140_R5 | 3 | 3 | 0 | 0 | 15,448 s | 8.145 |
| v140_R6 | 16 | 11 | 1 | 4 | 224,284 s | 148.176 |

Os totais somam os turnos originais. A classificação indica o estado da entrega. A aprovação pelo sistema não certifica o mérito jurídico. As conversas têm perguntas e tamanhos diferentes.

## Quatro correções

| Frente | Mudança | Resultado local na R6 |
|---|---|---|
| 1. Referências e CRP | Antes de substituir um código interno na ressalva, o agente confere pedido, ente, leitura, fonte e trecho. Para o CRP, distingue consulta, emissão e validade das atualizações da API e dos dados. | Nos turnos 6 e 7 foi possível identificar a origem da ressalva e apresentar o certificado com as datas da leitura. Os testes rejeitaram referências sem prova, datas incoerentes, duplicidade e conflito. |
| 2. Histórico do regime | O agente valida a origem, a quantidade de registros e a ordem dos atos por período, inclusive quando revê a resposta. O CSV é verificado contra seu próprio recorte. | A segunda conferência preservou os 10 atos de Piracicaba no turno 8 e os 43 registros em três períodos do DF e de Ibaté no turno 16. |
| 3. Normas de várias alíquotas | A pesquisa mantém o ente, o exercício, os planos e os grupos compatíveis e separa taxa de administração, patronal normal e contribuição dos servidores. | No turno 15 foram simuladas três consultas vetoriais e três na web, sem catálogo local de PDFs. Nenhuma herdou o artigo da segregação. Os retornos antigos deixaram as três rubricas sem prova suficiente. |
| 4. Respostas objetivas | Para identificar a norma, o agente pode mostrar o trecho inicial pertinente com indicação do corte. Preserva a leitura integral e as fontes. Na continuação sobre servidores, exibe ativos, aposentados e pensionistas por plano. | No turno 11, o texto caiu de 4.065 para 544 caracteres e manteve o art. 73, as fontes e a ressalva. No 14, passou de 1.380 para 412 caracteres, sem repetir a parte patronal. |

Os tamanhos medem o campo de resposta. Para medir tempo e tokens após a revisão, é necessária nova execução conectada. A pesquisa por rubrica pode exigir mais chamadas.

## Uso dos registros e limites dos testes

As cópias locais dos dois bancos SQLite foram abertas para leitura. Foram conferidas a sequência dos turnos, a cadeia de integridade das auditorias e a correspondência entre as respostas armazenadas e os registros das execuções. As somas de verificação dos bancos permaneceram iguais. Os arquivos individuais das conversas e as credenciais ficaram fora da atualização.

Foram reproduzidos o roteamento registrado e a etapa de conferência dos **19 turnos**. Nos casos afetados, o código refez a resposta ou o planejamento com dados das leituras. Todos os 19 chegaram à etapa de entrega sem erro do verificador local. O auditor ainda pode vetar a entrega.

Foram executadas 11 simulações do fluxo até a decisão de entrega com retornos controlados de ferramentas e modelos. A R5 preservou as três respostas de regime, patronal e ativos. Na R6, foram exercitados os turnos 7, 8, 11, 13, 14, 16 e dois cenários do 15. No turno 6 também foram testados os dois pareceres a partir do estado salvo.

| Turno da R6 | Decisão na simulação | Limite |
|---|---|---|
| 6 · Segregação de Piracicaba | Com PASS, resposta parcial com duas pendências. Com FAIL, resposta retida. | A indicação cadastral da LC 219/2008, art. 6º, não bastou para confirmar o texto legal nem a vigência. |
| 7 e 8 · CRP e histórico | Aprovadas. | O certificado corresponde à leitura original. A situação atual exige consulta nova. |
| 11 · Norma do DF | Parcial. | A vigência continuou em aberto. |
| 13 e 14 · Contribuições do DF | Aprovadas. | Os valores vieram das leituras do DRAA. |
| 15 · Normas das alíquotas | Com os retornos antigos e FAIL, a entrega foi retida. Em um ensaio separado, um trecho fictício sobre uma rubrica e PASS produziram uma resposta parcial. | Faltam fontes reais para comprovar as três rubricas e a aplicação por grupo, plano e exercício. A prova fictícia serviu somente ao teste. |
| 16 · Histórico de dois entes | Aprovada. | O ensaio verificou a preservação dos períodos e dos atos da leitura. |

## P110 e preservação

A comparação usou a [revisão anterior do GitHub](https://github.com/EduardoRamos84/ProjetosMBA/tree/641adfba17c67f2c423442f98ee9f8bb770e30c3/M01_D02) e a versão anterior de cada arquivo do Drive. As cópias Final e internas foram verificadas individualmente.

| Por arquivo em cada destino | Cada principal | Cada auxiliar |
|---|---:|---:|
| Células | 1.202 | 411 |
| Células de código | 383 | 134 |
| Controles dos formulários | 717 | 422 |
| Definições de funções e classes | 808 | 19 |
| Links internos conferidos | 507 | 228 |
| Células ajustadas | 3 | 2 |
| Células removidas | 0 | 0 |

A validação estrutural e a compilação abrangeram as oito cópias. Foram preservados os identificadores, a ordem, os tipos, os controles com seus valores, as definições, os links internos, os metadados, os contadores e as saídas de cada destino. A distribuição mais recente de Colab e Streamlit já continha os quatro notebooks sem saídas nos dois destinos. Esse estado foi mantido. As células da revisão de portabilidade ficaram intactas.

Nos principais mudaram as células `b7c-norma`, `rotas18` e `b40j`. Nos auxiliares mudaram `lab40-6b-codigo` e `lab40-6b-leitura`. Os trechos correspondentes ficaram iguais entre as cópias. A 40.6B mostra, quando disponíveis, a conferência do CRP, os históricos, a origem da ressalva e os filtros da pesquisa. Os registros antigos continuam com seus campos originais.

Cada cópia foi aberta em processo local independente, com dependências já instaladas, credenciais fictícias e rede bloqueada. Os quatro principais montaram o Bloco 40 e os quatro auxiliares leram 3 e 16 turnos na 40.6B. A verificação de integridade conferiu 34 arquivos do manifesto da entrega, os 44 arquivos da interface e seus quatro módulos compartilhados, os 300 originais da v140, os oito recortes CADPREV e os 55 itens do E3. Dos originais, 289 permanecem em uso e 11 estão preservados nos três ZIPs de evidências. O manifesto R3/R4 continua preservado. A alteração no módulo de decisões foi registrada também nos manifestos compartilhados com o Streamlit.

## Regressão e repetição local

No primeiro ciclo, o teste de Ibaté no Bloco 35 identificou que a nova conferência exigia o formato da API para um histórico vindo do CSV. O código passou a conferir o recorte contra sua origem e ganhou um caso de teste para impedir a troca das fontes. O teste de continuidade voltou a passar.

A rodada final da distribuição integrada passou nos **753 testes** com Python 3.12.16 em 314,974 s. Os 57 testes de memória, custeio e revisão, incluindo 11 novos casos, fazem parte desse total. A demonstração sem chaves também passou nos seus 36 testes. Os cenários que simulam resultados inconclusivos mantêm essa classificação. A duração da suíte mede somente a execução local.

Os testes locais também verificaram a tela do Streamlit, o uso de AgentTool, a continuidade de uma conversa no Bloco 40 e a recuperação de contexto em outra conversa. As rotinas de memória compartilhadas passaram nos 13 testes de retomada. As verificações usaram dados locais ou retornos simulados.

Na integração, o painel recusou o novo notebook porque a verificação de integridade ainda apontava para o arquivo anterior. Foi atualizada a soma SHA-256 esperada, sem desligar a proteção. A leitura das 26 células e a exibição de seis grafos foram conferidas. Em uma cópia temporária, uma alteração de um byte foi detectada e recusada. As baterias da interface R2, R3 e R4 passaram em 10, 11 e 10 casos, respectivamente.

A pasta 04 mantém a cópia histórica acadêmica. A distribuição da pasta 05 inclui as correções e os três arquivos adicionais desta revisão. A verificação compara o conteúdo dos arquivos que não precisaram mudar com o do pacote anterior.

Na pasta `M01_D02/02_Agente_v140/codigo`, com os requisitos locais instalados, execute os comandos abaixo. Para o principal Final com saídas, acrescente a opção `--em-uso` ao primeiro comando.

~~~bash
python -B conferir_projeto.py
python -B validar_suite.py memoria_ente custeio_conversa revisao_conversas conferencia_conversa
python -B validar_suite.py
python -B demonstrar_sem_chaves.py
~~~

Esses comandos usam cenários locais e independem das conversas pessoais. A reprodução exata dos registros da R5 e da R6 exige as cópias privadas desses registros.

## Próxima verificação conectada

Encerre o servidor anterior na 40L, reinicie a sessão e execute a inicialização do principal. Na 40J, use `v140_R7` para repetir a R5 e `v140_R8` para repetir a R6, na mesma ordem. Mantenha os modelos e as configurações e anote a condição inicial do cache. As consultas externas podem gerar cobrança. Depois, confira as sessões na 40.6B do auxiliar e nos painéis 40.6D a 40.6G.

A revisão e os ensaios locais tiveram apoio de IA. A execução conectada após a revisão, os pareceres reais do auditor, o tempo, os tokens e a conferência remota do LangSmith continuam pendentes.
