# M01.D02 · Verificação da v110

19/12/2026 · Aula 6 · Observabilidade, avaliação e regressão

Em 19/12/2026, a v110 passou a ser a base implementada. A última rodada do aluno conferida em Colab é o reteste dirigido DS-05 da v109, concluído às 20h14 de Brasília. Na v110 foram realizados ensaios locais e uma releitura documental. A publicação do lote da v108 continua sem confirmação remota completa.

[Principal v110](https://colab.research.google.com/drive/1Oq2A1fSN9MEsbIoxAjy74VvixIQuO7QG#scrollTo=inicio19) · [Painel 33I](https://colab.research.google.com/drive/1Oq2A1fSN9MEsbIoxAjy74VvixIQuO7QG#scrollTo=b33i-codigo) · [Auxiliar v110](https://colab.research.google.com/drive/1uJzwLATQXSmHWSIcNOYvnKmZMB6dK0j6#scrollTo=aux-inicio) · [33.11](https://colab.research.google.com/drive/1uJzwLATQXSmHWSIcNOYvnKmZMB6dK0j6#scrollTo=lab33-11-codigo) · [33.14](https://colab.research.google.com/drive/1uJzwLATQXSmHWSIcNOYvnKmZMB6dK0j6#scrollTo=lab33-14-codigo) · [33.16](https://colab.research.google.com/drive/1uJzwLATQXSmHWSIcNOYvnKmZMB6dK0j6#scrollTo=lab33-16-codigo) · [Pasta](https://drive.google.com/drive/folders/16P9M47WFL1ty-ZeWOQEsl0DMpWH3szx2)

## Experimentos de origem

A pergunta de continuação do DF foi repetida com o contexto original em duas conversas independentes. Os dois lotes usam a mesma referência, os mesmos modelos, o perfil Técnico e o Supabase. Na v108, B omitiu a palavra inicial “do” e alegou falta de confirmação apesar da passagem recuperada. Na v109, B passou de 0 a 1 e A manteve 1. A citação corresponde ao trecho 20 do art. 48 da LC 932/2017 do DF. A consulta revalidou um candidato e selecionou um trecho em cada continuação.

| Medida na continuação | v108 A | v108 B | v109 A | v109 B |
|---|---|---|---|---|
| Nota de resposta | 1 | 0 | 1 | 1 |
| Primeira ferramenta | Vetorial | Vetorial | Vetorial | Vetorial |
| Rota, equipe e três medidas de trajetória | Corretas | Corretas | Corretas | Corretas |
| Transcrição literal | Sim | Não | Sim | Sim |
| Duração do turno | 10,66 s | 12,17 s | 13,91 s | 11,72 s |
| Tokens | 8.032 | 8.445 | 8.253 | 8.333 |

A nota cobre a segunda pergunta. O primeiro turno da variante B permaneceu parcial nas duas versões. A igualdade exata entre as saídas da v109 explica o empate. O avaliador reaproveitou uma nota por igualdade de resposta e evidência. Um único par não autoriza uma conclusão geral sobre a superioridade das instruções.

[Lote v108](https://drive.google.com/file/d/1GnvvEvCfQUldFJ6bVBXWhLmFdUKOgeoW/view) · [Reteste v109](https://drive.google.com/file/d/1vjsaUXLo5h6JlFlsBhMN2o3KmYKx4sGd/view) · [Placar](https://drive.google.com/file/d/1oJiONGBbozrtT2jjr3gRFp2lpG0cVwB2/view) · [Respostas](https://drive.google.com/file/d/1mZO99YEcGELptUBvzyHEmBCKDRoEXh8k/view) · [Recibo parcial](https://drive.google.com/file/d/1LP0Kvv8ZLWk6lXiPhmPwYuMubvM-rlTM/view) · [Revisão](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/logs/Revisao_DS05_v110.json) · [Simulação](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/logs/Simulacao_Aula6_v110.json) · [Testes](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/logs/Validacao_v110.md)

Quatro rastreamentos do reteste · [A1](https://drive.google.com/file/d/1qhMJQL6SVvJ-pKHI8mt3H69iWkstbIGB/view) · [A2](https://drive.google.com/file/d/1TltLQxYKXvnylS2WeVayNky1c6xou5ME/view) · [B1](https://drive.google.com/file/d/1NqDgBuvxFCFejSnGDjLXjOeAmBhtewAG/view) · [B2](https://drive.google.com/file/d/1BC-IpodUlZzremzfZ6DCJn04t_LeTMv8/view)

## Diagnóstico e retomada pela 33.14

Os recibos do SDK confirmam quatro rastreamentos da v109 com 32 registros cada. A publicação comparativa da v108 ficou parcial em A/DS-02. A execução de origem tinha 8 resultados e 68 notas esperadas. O recibo da v109 confirmou zero execuções e zero notas dessa publicação. A primeira gravação pode ter ocorrido antes da falha. O recibo contém apenas ValueError e não identifica a causa.

A 33.14 da v110 distingue consulta remota, retomada e exportação local. Confere a identidade do projeto, o exemplo, o conteúdo, a ordem e o término. Preserva os registros divergentes e informa os campos envolvidos. Após o envio, repete somente a leitura em intervalos limitados. As notas têm identificadores estáveis e só são enviadas para execuções conferidas. O recibo registra a etapa, as contagens e uma descrição segura da falha.

O módulo [recuperacao_33.py](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/validacao/recuperacao_33.py) usa runs.retrieve com campos explícitos. Há um caminho de compatibilidade para versões ou rotas sem suporte. O modo de consulta não cria dataset, exemplos, projetos, execuções ou notas no serviço. A confirmação depende do conteúdo de cada registro. O número de linhas planejadas não equivale ao número confirmado.

## Incidente e comparativo da 33.16

A 33.16 reconstrói o incidente da v108 e o reteste da v109 a partir dos dois arquivos originais e dos oito rastreamentos. Um controle sem gabarito sinaliza a combinação de citação revalidada e alegação de insuficiência. A revisão documental compara a transcrição com a referência. Como o DS-05 já constava do conjunto, ele foi reutilizado. O exemplo de feedback é fictício, retrospectivo e armazenado separadamente. O exercício demonstra o ciclo da Aula 6 em ambiente acadêmico. A evidência de monitoramento em produção da rubrica 4.6 permanece em aberto.

A [releitura](Revisao_DS05_v110.json) e a [simulação](Simulacao_Aula6_v110.json) são arquivos independentes. O [verificador](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/validacao/ciclo_33.py) valida os dois lotes por SHA-256 e exige as duas sequências de turnos, os identificadores, as ferramentas, a referência comum e as provas da resposta do reteste. O alerta foi reaplicado depois do atendimento. A sequência de criação de um caso novo continua disponível nas células 33J, 33L, 33.13 e 33.15.

## Ensaios locais

Foram aprovadas 253 execuções de testes locais, distribuídas entre 220 de componentes, cinco de servidor, 11 de avaliação, nove de integração e oito específicas da retomada. O PGVector local passou nos testes de persistência e consulta. No navegador, as nove abas da 33I exibiram a conversa da v108 com o lote da v109. As células do principal e do auxiliar passaram pela transformação IPython e compilação. Foram preservadas as 696 células do principal e as 119 do auxiliar na ordem original. Com a 33.16 e seus textos, o auxiliar tem 122 células.

A simulação com o cliente LangSmith 0.18.0 e transporte controlado usou o lote original. A consulta inicial não gravou registros. O envio simulou oito execuções e 68 notas. A segunda passagem reutilizou as oito, mantendo os mesmos totais. Uma leitura tardia foi repetida sem novo envio. Uma saída com a chave opcional de falha nula omitida foi aceita. As divergências de conteúdo, exemplo, ordem e encerramento permaneceram pendentes e identificadas no recibo. Nenhum segredo ou acesso à conta real foi necessário para esses ensaios.

O ensaio integrado abriu cada lote nas células 33.11 e 33.12, exportou os pacotes, verificou os controles da 33.14 e a separação da 33.16 em pastas temporárias. As assinaturas dos arquivos originais permaneceram iguais. A execução do painel foi observada em Chromium. A conta do LangSmith não foi consultada pelo assistente.

[Verificações da retomada](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/validacao/verificar_retomada_110.py) · [Integração](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v110/validacao/verificar_integracao_110.py)

## Ordem para conferência no Colab

1. Abrir o auxiliar da v110, executar 1 · Carregar o atendimento e 33.1. A leitura do histórico dispensa as etapas 2 a 4 do servidor e a 33.10.
2. Na 33.11, selecionar v108 e manter LOTE_33 vazio. Conferir o identificador 3d3399c5400f46ba856fd5dbc43d7860.
3. Na 33.14, marcar CONFERIR_LANGSMITH_33 e EXPORTAR_PACOTE_33. Deixar REENVIAR_33 desligado. O SDK usa o Secret do Colab e pode consumir cota.
4. Caso o recibo indique apenas ausências confirmadas, desmarcar a conferência e marcar REENVIAR_33. Executar só a 33.14 e conferir os totais. Se houver divergências ou erro de acesso, preservar o recibo e analisar o campo indicado.
5. Executar a 33.16 para ver os dois lotes. SALVAR_CICLO_33 permite guardar uma nova cópia local. Para consultar o reteste isolado na 33.11, escolher v109. O identificador é e0682fcaa3a94e278f69d15b97bf9177.

A retomada pode escrever no LangSmith e consumir cota. Nenhum desses passos requer nova chamada ao modelo. A confirmação real da publicação e o monitoramento em produção permanecem em aberto.
