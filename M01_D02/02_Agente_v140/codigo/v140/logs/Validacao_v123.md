# Verificação local da v123 · Bloco 36

[Início do principal](https://colab.research.google.com/drive/1TLQU4M1TZtUJxpJEo3BsgFBtuMuW1mtY#scrollTo=inicio19) · [36H.1](https://colab.research.google.com/drive/1TLQU4M1TZtUJxpJEo3BsgFBtuMuW1mtY#scrollTo=b36h-1-codigo) · [36J](https://colab.research.google.com/drive/1TLQU4M1TZtUJxpJEo3BsgFBtuMuW1mtY#scrollTo=b36j-codigo) · [36K.1A](https://colab.research.google.com/drive/1TLQU4M1TZtUJxpJEo3BsgFBtuMuW1mtY#scrollTo=b36k-consenso-codigo) · [Início do auxiliar](https://colab.research.google.com/drive/1TesOdwwG_aXkj8wmOppgzsSj_QovlJ1I#scrollTo=aux-inicio) · [36.1](https://colab.research.google.com/drive/1TesOdwwG_aXkj8wmOppgzsSj_QovlJ1I#scrollTo=lab36-1-codigo) · [36.3A](https://colab.research.google.com/drive/1TesOdwwG_aXkj8wmOppgzsSj_QovlJ1I#scrollTo=lab36-consenso-codigo) · [36.3B](https://colab.research.google.com/drive/1TesOdwwG_aXkj8wmOppgzsSj_QovlJ1I#scrollTo=lab36-debate-codigo) · [36.3C opcional](https://colab.research.google.com/drive/1TesOdwwG_aXkj8wmOppgzsSj_QovlJ1I#scrollTo=lab36-releitura-codigo) · [36.6D](https://colab.research.google.com/drive/1TesOdwwG_aXkj8wmOppgzsSj_QovlJ1I#scrollTo=lab36-trilha-codigo) · [Drive](https://drive.google.com/drive/folders/1eYeZ6JW0YNpBiDyq281uyTpPVloXezm2)

A v123 preservou as 881 células do principal e as 225 do auxiliar com os mesmos identificadores, tipos e ordem. Passaram 386 testes Python locais, incluindo 28 novos, e duas verificações JavaScript. A simulação de leitura direta usou zero invocações de consenso. A interpretação divergente convergiu na quinta medição, com apoio 0,780 e dispersão 0,028. Nenhum teste pago ou envio ao LangSmith foi executado nesta validação. A v123 ainda aguarda execução real no Colab.

## Divergência e continuidade

| Caso controlado | Resultado observado |
|---|---|
| Leitura de campo e concordância sem interpretação oposta | Dispensa e zero invocações adicionais. |
| Oposição documentada entre especialistas | Ponderação com ajuste e cinco medições. |
| Dois pareceres normativos sem campo do CADPREV | O protocolo pode deliberar com os dois participantes ativos. |
| Autoria duplicada, outra tarefa, outra leitura, prova retida ou município incompatível | O par inválido não habilitou o consenso. |
| Apoio insuficiente e falta de orçamento | Inferência limitada sem abrir uma revisão apenas por esse motivo. |
| Conflito de valores objetivos | Caminho arbitral preservado. |
| Ibaté seguido de outro município | Assunto mantido no turno seguinte. A identificação não reutilizou a UF nem o CNPJ anteriores. |
| Contexto múltiplo, outra conversa ou fonte restrita | Não houve transferência indevida de contexto ou ampliação de permissão. |
| Continuação normativa com ente único | O pedido vetorial preservou o ente autorizado. |

### Controle da 36.3B

| Medição | Apoio | Dispersão |
|---|---:|---:|
| 1 | 0,813 | 0,440 |
| 2 | 0,794 | 0,205 |
| 3 | 0,786 | 0,104 |
| 4 | 0,782 | 0,054 |
| 5 | 0,780 | 0,028 |

Na quarta medição a dispersão ainda excedia 0,05. A quinta satisfez os critérios e liberou a interpretação para as verificações seguintes. Houve 15 invocações simuladas e nenhuma cobrança. O outro caso, de leitura direta, dispensou o consenso. Os controles são exclusivos do auxiliar.

## Como conferir

Após a inicialização comum de cada caderno, conferir a 36.3B local no auxiliar e, em execução autorizada, as continuações na 36J. Comparar 36K.1A e 36.6D na mesma conversa persistente. A 5.3 aguarda oposição espontânea documentada no fluxo novo. P102 conserva a comparação 33H e 35J. Apresentar a estratégia da Aula 8 antes de a implementar.

No principal, use a primeira célula de inicialização e a 36J com autorização desligada para inspecionar a configuração. No auxiliar, execute a primeira célula de inicialização e depois diretamente a 36.3B. A 36.3C continua sendo a reavaliação histórica com autorização própria e possível cobrança. As células de auditoria leem registros persistidos.

[Análise da v122](Analise_v122.md) · [Preservação e autonomia](P110_v123.md) · [Novos ensaios](../validacao/verificar_material_123.py)

## Cobertura local

A bateria reúne 358 testes pré-existentes e 28 novos. Foram executados também os controles JavaScript de avisos e do formulário de pausa. As execuções de controle não verificam a exatidão das fontes externas, uma nova execução paga, o envio remoto nem a entrega acadêmica.

| Módulo do auxiliar | Testes executados |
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
| **Total** | **386** |
