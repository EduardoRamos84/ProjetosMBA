# Validação local da v124 · 20/12/2026

[Início do principal](https://colab.research.google.com/drive/1lA2Eaakks4rwAGtDVVvK8hKXhtkQNx1H#scrollTo=inicio19) · [36H.1](https://colab.research.google.com/drive/1lA2Eaakks4rwAGtDVVvK8hKXhtkQNx1H#scrollTo=b36h-1-codigo) · [36J](https://colab.research.google.com/drive/1lA2Eaakks4rwAGtDVVvK8hKXhtkQNx1H#scrollTo=b36j-codigo) · [36K.1A](https://colab.research.google.com/drive/1lA2Eaakks4rwAGtDVVvK8hKXhtkQNx1H#scrollTo=b36k-consenso-codigo) · [Início do auxiliar](https://colab.research.google.com/drive/1ONkTfJ5RH0zsMoEK0Ekp3FuBYNfT6Iuj#scrollTo=aux-inicio) · [36.1](https://colab.research.google.com/drive/1ONkTfJ5RH0zsMoEK0Ekp3FuBYNfT6Iuj#scrollTo=lab36-1-codigo) · [36.3A](https://colab.research.google.com/drive/1ONkTfJ5RH0zsMoEK0Ekp3FuBYNfT6Iuj#scrollTo=lab36-consenso-codigo) · [36.3B](https://colab.research.google.com/drive/1ONkTfJ5RH0zsMoEK0Ekp3FuBYNfT6Iuj#scrollTo=lab36-debate-codigo) · [36.3C opcional](https://colab.research.google.com/drive/1ONkTfJ5RH0zsMoEK0Ekp3FuBYNfT6Iuj#scrollTo=lab36-releitura-codigo) · [36.6D](https://colab.research.google.com/drive/1ONkTfJ5RH0zsMoEK0Ekp3FuBYNfT6Iuj#scrollTo=lab36-trilha-codigo) · [Drive](https://drive.google.com/drive/folders/1sG3vkR2mUhLtd8rBQJFstC61Q39g6diy)

A v124 preservou 881 células no principal e 225 no auxiliar, com os mesmos identificadores, tipos e ordem. Passaram 410 testes Python, dos quais 24 novos, e duas verificações JavaScript. O coletor do Bloco 36 recebeu um retorno de ferramenta simulado. Em duas inicializações independentes, a 36K.1A e a 36.6D recuperaram a mesma trilha SQLite. A v124 aguarda uso real no Colab. A validação local não executou consultas pagas nem enviou dados ao LangSmith.

## O que foi verificado

| Cenário | Resultado observado |
|---|---|
| Cabeçalhos do DF dos turnos 22 e 31 da v123 | O identificador canônico foi reconhecido. As passagens jurídicas reais não foram julgadas neste teste. |
| Coletor do Bloco 36 | Um retorno simulado de consulta_texto foi admitido para DF e Distrito Federal. O mesmo retorno sob outro ente foi rejeitado. |
| Acordo com duas passagens fictícias | F2 e F3 elegíveis. Zero chamada de consenso. |
| Divergência com o mesmo conjunto | Cinco medições, 15 invocações simuladas, apoio 0,77998 e dispersão 0,027725. Fatores de controle de 0,55 no Cadastral, 0,70 no Normativo e 0,45 no Temporal. |
| Memória e escopo | Referência a regime após cargo pede esclarecimento. A continuação sobre a norma da segregação conserva o DF. O teste do artigo 12 manteve os filtros de lei e acervo. |
| Isolamento | Troca de ente, outra conversa, outro bloco, leitura antiga, referência ambígua e origem retida cobertos. |
| Governança | Matriz de capacidades, operação vedada, intervenção, fila, supervisão, A2A, auditoria e rastreamento opcional preservados. |
| Interface | Passaram duas verificações JavaScript para avisos e pausa do Router. |

Os testes de roteamento usam planos estruturados de controle. A interpretação livre de uma pergunta nova, a qualidade da recuperação, o custo e o tempo reais exigem observação em uso. Uma falha intermediária na continuação de artigo foi corrigida antes da última execução da bateria completa.

## Conferência curta no Colab

Executar primeiro [Inicialização comum do Agente Previdenciário](https://colab.research.google.com/drive/1lA2Eaakks4rwAGtDVVvK8hKXhtkQNx1H#scrollTo=inicio19). Na [36J](https://colab.research.google.com/drive/1lA2Eaakks4rwAGtDVVvK8hKXhtkQNx1H#scrollTo=b36j-codigo), escolher Persistente, manter o registro local e usar perguntas_v124_36_1 em uma sessão nova. Autorizar consultas apenas para o teste real, que pode gerar cobrança. Fazer as perguntas na ordem, na mesma conversa.

1. Qual é o regime previdenciário de Piracicaba/SP?
2. Quem é o prefeito do DF?
3. Qual a norma vigente que determina esse regime previdenciário?
4. O DF tem segregação de massa?
5. Qual norma trata dessa questão?
6. Qual o valor da alíquota da taxa de administração?
7. No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.

Na terceira pergunta, observar se o Router pede o contexto do regime em vez de consultar automaticamente o município antigo. Na quinta, conferir o vínculo dos PDFs com o DF. Na sexta, verificar a procura de valor declarado e a distinção entre valor e teto. Na última, verificar as duas fontes e eventuais lacunas. A falta de uma passagem não justifica criar oposição.

Após encerrar o atendimento, verificar a 36K.1 para o roteamento e a 36K.1A para o consenso. A 36L encerra o serviço. A primeira célula do auxiliar permite abrir a 36.6D com o nome da conversa. A 36.3B é uma simulação gratuita independente. A 36.3C não é necessária aqui.

## Distribuição dos testes Python

| Módulo | Testes aprovados |
|---|---:|
| [verificar_abertura_110](../validacao/verificar_abertura_110.py) | 10 |
| [verificar_ajustes_110](../validacao/verificar_ajustes_110.py) | 11 |
| [verificar_autonomia_113](../validacao/verificar_autonomia_113.py) | 10 |
| [verificar_autonomia_122](../validacao/verificar_autonomia_122.py) | 9 |
| [verificar_avaliacao_110](../validacao/verificar_avaliacao_110.py) | 11 |
| [verificar_blocos_113](../validacao/verificar_blocos_113.py) | 9 |
| [verificar_consenso_36](../validacao/verificar_consenso_36.py) | 8 |
| [verificar_consolidacao_117](../validacao/verificar_consolidacao_117.py) | 15 |
| [verificar_contexto_116](../validacao/verificar_contexto_116.py) | 15 |
| [verificar_controle_turno](../validacao/verificar_controle_turno.py) | 10 |
| [verificar_correcao_110](../validacao/verificar_correcao_110.py) | 10 |
| [verificar_debate_120](../validacao/verificar_debate_120.py) | 15 |
| [verificar_escopo_110](../validacao/verificar_escopo_110.py) | 14 |
| [verificar_escopo_124](../validacao/verificar_escopo_124.py) | 24 |
| [verificar_evidencias_110](../validacao/verificar_evidencias_110.py) | 6 |
| [verificar_exportacao_110](../validacao/verificar_exportacao_110.py) | 13 |
| [verificar_fila](../validacao/verificar_fila.py) | 5 |
| [verificar_governanca](../validacao/verificar_governanca.py) | 6 |
| [verificar_independencia_95](../validacao/verificar_independencia_95.py) | 7 |
| [verificar_integracao_110](../validacao/verificar_integracao_110.py) | 9 |
| [verificar_integracao_115](../validacao/verificar_integracao_115.py) | 5 |
| [verificar_integracao_121](../validacao/verificar_integracao_121.py) | 15 |
| [verificar_local_114](../validacao/verificar_local_114.py) | 8 |
| [verificar_material_123](../validacao/verificar_material_123.py) | 28 |
| [verificar_observacao_110](../validacao/verificar_observacao_110.py) | 10 |
| [verificar_p110_118](../validacao/verificar_p110_118.py) | 7 |
| [verificar_painel_110](../validacao/verificar_painel_110.py) | 10 |
| [verificar_paridade_120](../validacao/verificar_paridade_120.py) | 11 |
| [verificar_pesquisa_vetorial_110](../validacao/verificar_pesquisa_vetorial_110.py) | 7 |
| [verificar_producao_110](../validacao/verificar_producao_110.py) | 9 |
| [verificar_protecao_95](../validacao/verificar_protecao_95.py) | 9 |
| [verificar_qualidade_95](../validacao/verificar_qualidade_95.py) | 12 |
| [verificar_retomada_110](../validacao/verificar_retomada_110.py) | 8 |
| [verificar_revisao_95](../validacao/verificar_revisao_95.py) | 11 |
| [verificar_router_112](../validacao/verificar_router_112.py) | 10 |
| [verificar_servico_110](../validacao/verificar_servico_110.py) | 5 |
| [verificar_servico_112](../validacao/verificar_servico_112.py) | 1 |
| [verificar_suficiencia_122](../validacao/verificar_suficiencia_122.py) | 17 |
| [verificar_titulares_95](../validacao/verificar_titulares_95.py) | 10 |
| Total | 410 |

[P110](P110_v124.md) · [Base de comparação](Analise_v123.md)
