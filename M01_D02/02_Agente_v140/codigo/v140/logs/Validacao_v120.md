# v120 · Debate autônomo e auditoria das aulas 1 a 7

[Principal](https://colab.research.google.com/drive/1lt4jrRA8xfFTIvtXsdJrXprxN3NTkj1k#scrollTo=inicio19) · [36J](https://colab.research.google.com/drive/1lt4jrRA8xfFTIvtXsdJrXprxN3NTkj1k#scrollTo=b36j-codigo) · [36K.1A](https://colab.research.google.com/drive/1lt4jrRA8xfFTIvtXsdJrXprxN3NTkj1k#scrollTo=b36k-consenso-codigo) · [Auxiliar](https://colab.research.google.com/drive/1Qgox82s8gg3j0E_QwKJkSdrQwEj7fTy-#scrollTo=aux-inicio) · [36.3B](https://colab.research.google.com/drive/1Qgox82s8gg3j0E_QwKJkSdrQwEj7fTy-#scrollTo=lab36-debate-codigo) · [36.3C opcional](https://colab.research.google.com/drive/1Qgox82s8gg3j0E_QwKJkSdrQwEj7fTy-#scrollTo=lab36-releitura-codigo) · [36.6D](https://colab.research.google.com/drive/1Qgox82s8gg3j0E_QwKJkSdrQwEj7fTy-#scrollTo=lab36-trilha-codigo) · [Drive](https://drive.google.com/drive/folders/1sPF8ALFkZf_d2Nqik2IvSfvydtIOAI6p)

[Aulas 1 a 7](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v120/logs/Revisao_aulas_1_a_7_v120.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v120/logs/P110_v120.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v120/logs/Validacao_v120.md)

Na v119, a revisão aplicava os fatores 0,75 ou 0,35 por regra. No atendimento da v120, os três especialistas avaliam individualmente seus pareceres sobre um campo cadastral identificado. A revisão só ocorre diante de divergência comparável. Cada participante recebe a mesma rodada anterior, indica o colega considerado, justifica o ajuste e escolhe um fator entre 0,35 e 0,85. O Normativo usa a configuração normativa. O Cadastral e o Documental Temporal usam o modelo geral em chamadas separadas.

A média pondera o apoio à leitura. A confirmação exige evidência do mesmo ente, exercício, campo e leitura, dispersão de até 0,05 e média de pelo menos 0,70. Até cinco medições são permitidas. Conflitos entre fontes seguem ao árbitro. Falhas, impasse ou insuficiência em uma divergência seguem para revisão. Nenhum percentual previdenciário é calculado por votação.

A 36.3A mantém a reprodução determinística do turno 2.3 da v117. A 36.3B usa modelos substitutos. A 36.3C permite reavaliar esses pareceres com LLMs, desligada por padrão. Essa etapa e o atendimento real podem consumir até 15 invocações adicionais por proposição, além de eventuais retentativas do provedor. O resultado depende da evidência e das posições. Acordo inicial, abstenção e falta de consenso são resultados válidos.

O auxiliar ganhou ensaios de fundamentos e referências aos exercícios do principal. A cobertura é parcial em comparações de arquiteturas, alguns cenários de A2A e streaming e no Supervisor da Aula 7. Swarm, Blackboard e Contract-Net continuam como padrões analisados. A escolha de Queue e da LangGraph Platform e a decisão de dispensar transações ACP foram preservadas.

**Evidência local** · Passaram 317 testes Python distintos e duas verificações JavaScript com provedores externos substituídos ou desativados. Foram preservados os 881 identificadores do principal e os 212 do auxiliar. O auxiliar passou a 225 células, com a inicialização comum no início. Não houve execução paga, reindexação ou publicação no LangSmith. A última execução real de atendimento conferida continua sendo a v117.

**Próxima verificação** · Conferir uma conversa real na 36J, a persistência da 36K.1A e a mesma tarefa na 36.6D. Reavaliar a referência ao ente na troca para CRP. Comparar 33H e 35J com condições equivalentes. Se houver envio autorizado, conferir separadamente o SDK. Apresentar a estratégia da Aula 8 antes de implementar 5.4 a 5.6.

## Ensaio controlado do algoritmo da 36.3B

O ensaio substitui os modelos por respostas programadas no módulo de validação. Os fatores desta amostra são 0,70, 0,60 e 0,75, respectivamente. No atendimento real o programa valida o intervalo e a referência ao colega, sem fornecer esses três fatores. Não houve teste pago.

| Rodada | Cadastral | Normativo | Temporal | Média | Dispersão |
|---|---|---|---|---|---|
| 1 | 1,000000 | 1,000000 | 0,000000 | 0,750000 | 1,000000 |
| 2 | 0,825000 | 0,850000 | 0,562500 | 0,766875 | 0,287500 |
| 3 | 0,784312 | 0,800125 | 0,715781 | 0,771923 | 0,084344 |
| 4 | 0,775640 | 0,783204 | 0,757888 | 0,773471 | 0,025316 |

Resultado local do cenário · confirmado. A declaração do exercício foi mantida. Este resultado não comprova vigência, nem a qualidade das decisões de modelos reais.

## Testes

A bateria final utilizou Python com LangGraph, servidor em loopback e SDK local. Foram executados testes negativos de fator inválido, referência ao próprio agente, resposta indisponível, limite, baixa sustentação, troca de leitura, ente, exercício, múltiplos campos, abstenção e conflito entre fontes. A 36.3C foi verificada com o seletor desligado e com consultor substituído. Não foi acionado provedor externo. O sucesso dos testes de software não constitui nota de resposta para os casos DS-02 e DS-03.

As cópias de trabalho de 11 prompts compartilhados continham uma mensagem de erro de leitura. Foram recuperadas do commit 37d9e23a2e482e733310b061a0d3f93ab96d2477 e os 11 conteúdos coincidiram com o Drive. A montagem dos Blocos 10 e 11 foi repetida. Não houve alteração nos originais compartilhados.

As duas verificações JavaScript passaram em ambiente simulado. Foram verificadas as preferências de aviso, a privacidade e a retomada da pausa do Router. O teste de interface no Colab permanece distinto.

### Inventário dos 317 testes Python

As linhas abaixo identificam os casos da execução final aprovada. As 29 rubricas e os quatro entregáveis não são contados como testes.

- [verificar_abertura_110.py](../validacao/verificar_abertura_110.py) · 10
- [verificar_ajustes_110.py](../validacao/verificar_ajustes_110.py) · 11
- [verificar_autonomia_113.py](../validacao/verificar_autonomia_113.py) · 10
- [verificar_avaliacao_110.py](../validacao/verificar_avaliacao_110.py) · 11
- [verificar_blocos_113.py](../validacao/verificar_blocos_113.py) · 9
- [verificar_consenso_36.py](../validacao/verificar_consenso_36.py) · 8
- [verificar_consolidacao_117.py](../validacao/verificar_consolidacao_117.py) · 15
- [verificar_contexto_116.py](../validacao/verificar_contexto_116.py) · 15
- [verificar_controle_turno.py](../validacao/verificar_controle_turno.py) · 10
- [verificar_correcao_110.py](../validacao/verificar_correcao_110.py) · 10
- [verificar_debate_120.py](../validacao/verificar_debate_120.py) · 15
- [verificar_escopo_110.py](../validacao/verificar_escopo_110.py) · 14
- [verificar_evidencias_110.py](../validacao/verificar_evidencias_110.py) · 6
- [verificar_exportacao_110.py](../validacao/verificar_exportacao_110.py) · 13
- [verificar_fila.py](../validacao/verificar_fila.py) · 5
- [verificar_governanca.py](../validacao/verificar_governanca.py) · 6
- [verificar_independencia_95.py](../validacao/verificar_independencia_95.py) · 7
- [verificar_integracao_110.py](../validacao/verificar_integracao_110.py) · 9
- [verificar_integracao_115.py](../validacao/verificar_integracao_115.py) · 5
- [verificar_local_114.py](../validacao/verificar_local_114.py) · 8
- [verificar_observacao_110.py](../validacao/verificar_observacao_110.py) · 10
- [verificar_p110_118.py](../validacao/verificar_p110_118.py) · 7
- [verificar_painel_110.py](../validacao/verificar_painel_110.py) · 10
- [verificar_paridade_120.py](../validacao/verificar_paridade_120.py) · 11
- [verificar_pesquisa_vetorial_110.py](../validacao/verificar_pesquisa_vetorial_110.py) · 7
- [verificar_producao_110.py](../validacao/verificar_producao_110.py) · 9
- [verificar_protecao_95.py](../validacao/verificar_protecao_95.py) · 9
- [verificar_qualidade_95.py](../validacao/verificar_qualidade_95.py) · 12
- [verificar_retomada_110.py](../validacao/verificar_retomada_110.py) · 8
- [verificar_revisao_95.py](../validacao/verificar_revisao_95.py) · 11
- [verificar_router_112.py](../validacao/verificar_router_112.py) · 10
- [verificar_servico_110.py](../validacao/verificar_servico_110.py) · 5
- [verificar_servico_112.py](../validacao/verificar_servico_112.py) · 1
- [verificar_titulares_95.py](../validacao/verificar_titulares_95.py) · 10

<details><summary>Identificadores da bateria local</summary>

- `v120.validacao.verificar_independencia_95.Abertura.test_a2a_e_limite_acumulado`
- `v120.validacao.verificar_independencia_95.Abertura.test_grafo_direto`
- `v120.validacao.verificar_independencia_95.Abertura.test_manual`
- `v120.validacao.verificar_independencia_95.Abertura.test_mesmo_nome_e_reabertura`
- `v120.validacao.verificar_independencia_95.Abertura.test_painel_completo`
- `v120.validacao.verificar_independencia_95.Abertura.test_perguntas_diretas`
- `v120.validacao.verificar_independencia_95.Abertura.test_teclado_e_privacidade`
- `v120.validacao.verificar_servico_110.Servico.test_auxiliar`
- `v120.validacao.verificar_servico_110.Servico.test_painel`
- `v120.validacao.verificar_servico_110.Observar.test_retomada_observada`
- `v120.validacao.verificar_titulares_95.ValidarCRP.test_adulteracao`
- `v120.validacao.verificar_titulares_95.ValidarCRP.test_ressalva_de_data`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_503_temporario`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_data`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_destinos`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_df`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_duplicidade`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_ficha_seguinte_e_vice`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_municipio`
- `v120.validacao.verificar_titulares_95.ValidarTitular.test_nao_repetir_403`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_aviso_misto_preservado`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_crp_atual`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_csv_integro`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_diagnostico_separado`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_dois_entes`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_fonte_e_conteudo`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_limites_do_pedido`
- `v120.validacao.verificar_qualidade_95.Cobertura.test_normalizacao_restrita`
- `v120.validacao.verificar_qualidade_95.Continuidade.test_escopo_e_expiracao`
- `v120.validacao.verificar_qualidade_95.Continuidade.test_janela`
- `v120.validacao.verificar_qualidade_95.Continuidade.test_pausa_exige_reserva_propria`
- `v120.validacao.verificar_qualidade_95.Continuidade.test_sem_reserva`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_ambiguidade`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_cadastro_insuficiente`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_complemento`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_correcao`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_dados_incompativeis`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_limites`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_marcadores`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_prova_do_cargo`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_rubrica_e_contradicao`
- `v120.validacao.verificar_controle_turno.ControleTurno.test_trocas`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_33_3_com_cliente_real_e_transporte_simulado`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_criterios`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_dataset`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_formatos`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_juiz`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_lote`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_online`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_promocao`
- `v120.validacao.verificar_avaliacao_110.Avaliar.test_sincronizacao`
- `v120.validacao.verificar_avaliacao_110.Integracao.test_33h`
- `v120.validacao.verificar_avaliacao_110.Integracao.test_variantes`
- `v120.validacao.verificar_correcao_110.Atendimento.test_cargo_sem_prova`
- `v120.validacao.verificar_correcao_110.Atendimento.test_contexto_confirmado`
- `v120.validacao.verificar_correcao_110.Atendimento.test_erro_na_ferramenta`
- `v120.validacao.verificar_correcao_110.Atendimento.test_roteamento_geral`
- `v120.validacao.verificar_correcao_110.Testes.test_artigo_e_remissao`
- `v120.validacao.verificar_correcao_110.Testes.test_chave_somente_no_cache`
- `v120.validacao.verificar_correcao_110.Testes.test_falhas_web`
- `v120.validacao.verificar_correcao_110.Testes.test_memoria`
- `v120.validacao.verificar_correcao_110.Testes.test_pdf_e_vetor`
- `v120.validacao.verificar_correcao_110.Testes.test_thread_pedido_e_modalidade`
- `v120.validacao.verificar_retomada_110.Retomada.test_consulta_sem_dataset`
- `v120.validacao.verificar_retomada_110.Retomada.test_conteudo_divergente`
- `v120.validacao.verificar_retomada_110.Retomada.test_erro_sanitizado`
- `v120.validacao.verificar_retomada_110.Retomada.test_nulo_opcional`
- `v120.validacao.verificar_retomada_110.Retomada.test_reler_ausente`
- `v120.validacao.verificar_retomada_110.Retomada.test_retomar_nota_sem_reenviar_execucoes`
- `v120.validacao.verificar_retomada_110.Retomada.test_sdk_assincrono_em_notebook`
- `v120.validacao.verificar_retomada_110.Retomada.test_sem_escrita`
- `v120.validacao.verificar_producao_110.Testes.test_carga_repetida`
- `v120.validacao.verificar_producao_110.Testes.test_credenciais`
- `v120.validacao.verificar_producao_110.Testes.test_entrada_e_saida`
- `v120.validacao.verificar_producao_110.Testes.test_fidelidade`
- `v120.validacao.verificar_producao_110.Testes.test_modelos`
- `v120.validacao.verificar_producao_110.Testes.test_modos`
- `v120.validacao.verificar_producao_110.Testes.test_recorte`
- `v120.validacao.verificar_producao_110.Testes.test_t9_t10`
- `v120.validacao.verificar_producao_110.Testes.test_terra`
- `v120.validacao.verificar_autonomia_113.Historico.test_resumo_da_conversa_no_grafo`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_144`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_declaracao_e_norma`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_orientacao_e_exclusao`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_regime_com_ente_resolvido`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_regime_mesmo_ente`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_restricao`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_trecho_conferido`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_troca_indevida`
- `v120.validacao.verificar_autonomia_113.Pesquisa.test_web_limitada`
- `v120.validacao.verificar_router_112.Grafo.test_desvio`
- `v120.validacao.verificar_router_112.Grafo.test_historico`
- `v120.validacao.verificar_router_112.Grafo.test_protecao_antes_do_router`
- `v120.validacao.verificar_router_112.Grafo.test_rodadas`
- `v120.validacao.verificar_router_112.Grafo.test_sem_delegacao`
- `v120.validacao.verificar_router_112.Grafo.test_sessao_e_filtros`
- `v120.validacao.verificar_router_112.Politica.test_composta_e_custeio`
- `v120.validacao.verificar_router_112.Politica.test_custeio_com_e_sem_prova`
- `v120.validacao.verificar_router_112.Politica.test_esquema_fechado`
- `v120.validacao.verificar_router_112.Politica.test_matriz`
- `v120.validacao.verificar_abertura_110.Abertura.test_a2a_e_limite_acumulado`
- `v120.validacao.verificar_abertura_110.Abertura.test_grafo_direto`
- `v120.validacao.verificar_abertura_110.Abertura.test_manual`
- `v120.validacao.verificar_abertura_110.Abertura.test_mesmo_nome_e_reabertura`
- `v120.validacao.verificar_abertura_110.Abertura.test_painel_completo`
- `v120.validacao.verificar_abertura_110.Abertura.test_perguntas_diretas`
- `v120.validacao.verificar_abertura_110.Abertura.test_teclado_e_privacidade`
- `v120.validacao.verificar_abertura_110.Casos96.test_contexto_na_ferramenta`
- `v120.validacao.verificar_abertura_110.Casos96.test_modelos_dos_papeis`
- `v120.validacao.verificar_abertura_110.Casos96.test_t5_e_opcoes_desligadas`
- `v120.validacao.verificar_protecao_95.Protecao.test_amostra`
- `v120.validacao.verificar_protecao_95.Protecao.test_conflito_mesmo_recorte`
- `v120.validacao.verificar_protecao_95.Protecao.test_contexto`
- `v120.validacao.verificar_protecao_95.Protecao.test_envio_direto_e_reabertura`
- `v120.validacao.verificar_protecao_95.Protecao.test_grafo_entrada_obrigatoria`
- `v120.validacao.verificar_protecao_95.Protecao.test_indisponibilidade_nao_pontua`
- `v120.validacao.verificar_protecao_95.Protecao.test_mascarar_e_reaplicar`
- `v120.validacao.verificar_protecao_95.Protecao.test_prevencao_e_relato`
- `v120.validacao.verificar_protecao_95.Protecao.test_risco_prevalece`
- `v120.validacao.verificar_escopo_110.Escopos.test_federal_com_distrito`
- `v120.validacao.verificar_escopo_110.Escopos.test_literal`
- `v120.validacao.verificar_escopo_110.Escopos.test_locais`
- `v120.validacao.verificar_escopo_110.Escopos.test_misto`
- `v120.validacao.verificar_escopo_110.Escopos.test_negacao`
- `v120.validacao.verificar_escopo_110.Fluxo.test_exclusao_expressa`
- `v120.validacao.verificar_escopo_110.Fluxo.test_fila_completa`
- `v120.validacao.verificar_escopo_110.Fluxo.test_filtro_ate_citacao`
- `v120.validacao.verificar_escopo_110.Fluxo.test_outra_lei`
- `v120.validacao.verificar_escopo_110.Fluxo.test_pdf_e_web`
- `v120.validacao.verificar_escopo_110.Fluxo.test_planejador_e_tarefa`
- `v120.validacao.verificar_escopo_110.Fluxo.test_revalidacao_estrita`
- `v120.validacao.verificar_escopo_110.Fluxo.test_sem_dispositivo`
- `v120.validacao.verificar_escopo_110.Fluxo.test_versoes_distintas`
- `v120.validacao.verificar_evidencias_110.Evidencias.test_causas_independentes`
- `v120.validacao.verificar_evidencias_110.Evidencias.test_exige_concordancia_sem_conflito`
- `v120.validacao.verificar_evidencias_110.Evidencias.test_percurso_efetivo`
- `v120.validacao.verificar_evidencias_110.Evidencias.test_pesquisa_e_vinculo`
- `v120.validacao.verificar_evidencias_110.Evidencias.test_premissa_sem_resposta_fixa`
- `v120.validacao.verificar_evidencias_110.Evidencias.test_turno_e_pagina`
- `v120.validacao.verificar_ajustes_110.Atendimento.test_fornecedores`
- `v120.validacao.verificar_ajustes_110.Atendimento.test_prazo`
- `v120.validacao.verificar_ajustes_110.Atendimento.test_reuso`
- `v120.validacao.verificar_ajustes_110.Atendimento.test_sete_conceitos`
- `v120.validacao.verificar_ajustes_110.Controle.test_aviso`
- `v120.validacao.verificar_ajustes_110.Controle.test_campos`
- `v120.validacao.verificar_ajustes_110.Controle.test_escopo`
- `v120.validacao.verificar_ajustes_110.Controle.test_juiz`
- `v120.validacao.verificar_ajustes_110.Controle.test_misto`
- `v120.validacao.verificar_ajustes_110.Controle.test_norma`
- `v120.validacao.verificar_ajustes_110.Controle.test_regime`
- `v120.validacao.verificar_servico_110.Servico.test_previa`
- `v120.validacao.verificar_servico_110.Servico.test_servico`
- `v120.validacao.verificar_fila.ControleDeFila.test_continuacao_chega_antes_da_entrega`
- `v120.validacao.verificar_fila.ControleDeFila.test_falha_preserva_fila_sem_repeticao_automatica`
- `v120.validacao.verificar_fila.ControleDeFila.test_identificador_repetido`
- `v120.validacao.verificar_fila.ControleDeFila.test_isolamento_e_reserva`
- `v120.validacao.verificar_fila.ControleDeFila.test_pausa_reaberta_e_resposta_vinculada`
- `v120.validacao.verificar_governanca.Governanca.test_entradas`
- `v120.validacao.verificar_governanca.Governanca.test_entrega`
- `v120.validacao.verificar_governanca.Governanca.test_omissao`
- `v120.validacao.verificar_governanca.Governanca.test_regra_delegacao`
- `v120.validacao.verificar_governanca.Governanca.test_responsabilidade`
- `v120.validacao.verificar_governanca.Governanca.test_retorno_externo`
- `v120.validacao.verificar_revisao_95.Entrega.test_ausencia_e_mudanca_de_nome`
- `v120.validacao.verificar_revisao_95.Entrega.test_cobertura_total`
- `v120.validacao.verificar_revisao_95.Entrega.test_csv_diferente`
- `v120.validacao.verificar_revisao_95.Entrega.test_csv_e_data`
- `v120.validacao.verificar_revisao_95.Entrega.test_interrupcao`
- `v120.validacao.verificar_revisao_95.Entrega.test_juiz_desligado`
- `v120.validacao.verificar_revisao_95.Entrega.test_outra_leitura`
- `v120.validacao.verificar_revisao_95.Entrega.test_recorte_sem_contatos`
- `v120.validacao.verificar_revisao_95.Entrega.test_roteiro_fontes`
- `v120.validacao.verificar_revisao_95.Entrega.test_sem_repetir_bloqueio`
- `v120.validacao.verificar_revisao_95.Entrega.test_veto_final_ou_erro`
- `v120.validacao.verificar_servico_112.Comparacao.test_dois_servicos`
- `v120.validacao.verificar_observacao_110.Contexto.test_df`
- `v120.validacao.verificar_observacao_110.Contexto.test_outra_norma`
- `v120.validacao.verificar_observacao_110.Contexto.test_prova`
- `v120.validacao.verificar_observacao_110.Contexto.test_troca`
- `v120.validacao.verificar_observacao_110.Controle.test_celulas`
- `v120.validacao.verificar_observacao_110.Controle.test_chave`
- `v120.validacao.verificar_observacao_110.Controle.test_indisponivel`
- `v120.validacao.verificar_observacao_110.Controle.test_local`
- `v120.validacao.verificar_observacao_110.Controle.test_sdk_sem_rede`
- `v120.validacao.verificar_observacao_110.Controle.test_tokens`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_continua_sem_conexao`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_falha_no_drive`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_local_e_previa`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_origem_historica`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_reutiliza_leitura_e_exibe`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_selecao`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_32k_sem_envio_nao_chama_sdk`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_arvore_incompleta_ou_divergente`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_falha_sem_excecao`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_leitura_e_preservacao`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_opcoes`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_recibo_nao_e_releitura`
- `v120.validacao.verificar_exportacao_110.Pacotes.test_sem_chave`
- `v120.validacao.verificar_painel_110.Painel.test_banco_ausente`
- `v120.validacao.verificar_painel_110.Painel.test_comparacao_nomeada`
- `v120.validacao.verificar_painel_110.Painel.test_filtro_vazio_e_versao`
- `v120.validacao.verificar_painel_110.Painel.test_fora_da_base`
- `v120.validacao.verificar_painel_110.Painel.test_linha_divergente`
- `v120.validacao.verificar_painel_110.Painel.test_marcos_e_diagnostico`
- `v120.validacao.verificar_painel_110.Painel.test_modo_tecnico`
- `v120.validacao.verificar_painel_110.Painel.test_recibo_nao_cria_etapas`
- `v120.validacao.verificar_painel_110.Painel.test_texto_e_isolamento`
- `v120.validacao.verificar_painel_110.Painel.test_turno_divergente`
- `v120.validacao.verificar_integracao_110.Integracao109.test_assinatura_e_origem`
- `v120.validacao.verificar_integracao_110.Integracao109.test_citacao_e_limite`
- `v120.validacao.verificar_integracao_110.Integracao109.test_equipe`
- `v120.validacao.verificar_integracao_110.Integracao109.test_falha_de_leitura`
- `v120.validacao.verificar_integracao_110.Integracao109.test_interromper_e_retomar`
- `v120.validacao.verificar_integracao_110.Integracao109.test_prova_e_privacidade`
- `v120.validacao.verificar_integracao_110.Integracao109.test_retomada_no_conferente_do_notebook`
- `v120.validacao.verificar_integracao_110.Integracao109.test_revisao_e_vinculo`
- `v120.validacao.verificar_integracao_110.Integracao109.test_tipo_e_ordem_sdk`
- `v120.validacao.verificar_pesquisa_vetorial_110.ModosNoAtendimento.test_bloqueia_retorno_com_modo_diferente`
- `v120.validacao.verificar_pesquisa_vetorial_110.ModosNoAtendimento.test_seis_ordens_painel_e_previa`
- `v120.validacao.verificar_pesquisa_vetorial_110.ModosNoAtendimento.test_troca_de_modo_com_fila_e_auditoria`
- `v120.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_municipio_com_cobertura_e_eventos`
- `v120.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_municipio_sem_cobertura`
- `v120.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_prazo_depois_do_progresso`
- `v120.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_tres_modos_e_retorno`
- `v120.validacao.verificar_blocos_113.Blocos.test_30`
- `v120.validacao.verificar_blocos_113.Blocos.test_31`
- `v120.validacao.verificar_blocos_113.Blocos.test_32`
- `v120.validacao.verificar_blocos_113.Blocos.test_33`
- `v120.validacao.verificar_blocos_113.Blocos.test_33_aux_servico_proprio`
- `v120.validacao.verificar_blocos_113.Blocos.test_34`
- `v120.validacao.verificar_blocos_113.Blocos.test_35`
- `v120.validacao.verificar_blocos_113.Blocos.test_36`
- `v120.validacao.verificar_blocos_113.Blocos.test_auxiliar`
- `v120.validacao.verificar_local_114.Autonomia.test_escopo_especifico`
- `v120.validacao.verificar_local_114.Autonomia.test_escopo_geral`
- `v120.validacao.verificar_local_114.Autonomia.test_municipio_ambiguo`
- `v120.validacao.verificar_local_114.Interacao.test_sem_antecedente_nao_pesquisa`
- `v120.validacao.verificar_local_114.Local.test_ambos`
- `v120.validacao.verificar_local_114.Local.test_estruturado_sem_rastro`
- `v120.validacao.verificar_local_114.Local.test_ocultar`
- `v120.validacao.verificar_local_114.Local.test_simples_sem_rastro`
- `v120.validacao.verificar_integracao_115.Integracao.test_autoridade`
- `v120.validacao.verificar_integracao_115.Integracao.test_complementar`
- `v120.validacao.verificar_integracao_115.Integracao.test_continuidade`
- `v120.validacao.verificar_integracao_115.Integracao.test_etapas_33`
- `v120.validacao.verificar_integracao_115.Integracao.test_painel_completo`
- `v120.validacao.verificar_contexto_116.Contexto.test_apoio`
- `v120.validacao.verificar_contexto_116.Contexto.test_certificado`
- `v120.validacao.verificar_contexto_116.Contexto.test_complemento`
- `v120.validacao.verificar_contexto_116.Contexto.test_exercicio_do_usuario`
- `v120.validacao.verificar_contexto_116.Contexto.test_geral`
- `v120.validacao.verificar_contexto_116.Contexto.test_historico`
- `v120.validacao.verificar_contexto_116.Contexto.test_limites`
- `v120.validacao.verificar_contexto_116.Contexto.test_navegacao`
- `v120.validacao.verificar_contexto_116.Contexto.test_nova_leitura`
- `v120.validacao.verificar_contexto_116.Contexto.test_pares`
- `v120.validacao.verificar_contexto_116.Contexto.test_roteiro`
- `v120.validacao.verificar_contexto_116.Contexto.test_sem_reuso_cruzado`
- `v120.validacao.verificar_contexto_116.Contexto.test_troca_de_conversa`
- `v120.validacao.verificar_contexto_116.Contexto.test_troca_explicita`
- `v120.validacao.verificar_contexto_116.Contexto.test_whitelist`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_alternativa_oficial`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_atualizar`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_catalogo`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_pareamento`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_pdf`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_publicacao_da_entrega_real_do_servico_local`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_recusa`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_separar`
- `v120.validacao.verificar_consolidacao_117.Autonomia.test_servico_ambiguo`
- `v120.validacao.verificar_consolidacao_117.Privacidade.test_controle`
- `v120.validacao.verificar_consolidacao_117.Privacidade.test_conversa`
- `v120.validacao.verificar_consolidacao_117.Privacidade.test_desligado`
- `v120.validacao.verificar_consolidacao_117.Privacidade.test_pausa`
- `v120.validacao.verificar_consolidacao_117.Privacidade.test_protecao`
- `v120.validacao.verificar_consolidacao_117.Privacidade.test_sem_textos_em_arquivo`
- `v120.validacao.verificar_consenso_36.Consenso.test_abstencao`
- `v120.validacao.verificar_consenso_36.Consenso.test_conflito_distinto`
- `v120.validacao.verificar_consenso_36.Consenso.test_divergencia_real`
- `v120.validacao.verificar_consenso_36.Consenso.test_grafo`
- `v120.validacao.verificar_consenso_36.Consenso.test_limite`
- `v120.validacao.verificar_consenso_36.Consenso.test_outro_ente_e_exercicio`
- `v120.validacao.verificar_consenso_36.Consenso.test_sem_divergencia`
- `v120.validacao.verificar_consenso_36.Consenso.test_sem_fonte`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_abstencao_renormaliza`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_ajuste_invalido_retem_rodada`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_baixo_apoio`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_falha_e_privacidade`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_fontes_conflitantes`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_identidade_da_fonte`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_limites_pydantic`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_modelos_por_papel_e_dados`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_par_invalido`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_revisao_simultanea`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_sem_debate_por_acordo`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_sem_prova_e_outro_ente`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_servico_usa_tres_papeis`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_teto_rodadas`
- `v120.validacao.verificar_debate_120.DebateAutonomo.test_varios_campos`
- `v120.validacao.verificar_paridade_120.Paridade.test_32_isolado`
- `v120.validacao.verificar_paridade_120.Paridade.test_36_3c_opcional`
- `v120.validacao.verificar_paridade_120.Paridade.test_auxiliar_28_e_29`
- `v120.validacao.verificar_paridade_120.Paridade.test_auxiliar_35`
- `v120.validacao.verificar_paridade_120.Paridade.test_auxiliar_36`
- `v120.validacao.verificar_paridade_120.Paridade.test_contrato_em_falta`
- `v120.validacao.verificar_paridade_120.Paridade.test_entrada_direta`
- `v120.validacao.verificar_paridade_120.Paridade.test_fundamentos`
- `v120.validacao.verificar_paridade_120.Paridade.test_laboratorio_local`
- `v120.validacao.verificar_paridade_120.Paridade.test_montagem_didatica_8_a_11`
- `v120.validacao.verificar_paridade_120.Paridade.test_troca_ou_perda_de_controle`
- `v120.validacao.verificar_p110_118.Continuidade.test_confirmacao_vinculada`
- `v120.validacao.verificar_p110_118.Continuidade.test_mesmo_ente_e_dois_assuntos`
- `v120.validacao.verificar_p110_118.Continuidade.test_multiplos`
- `v120.validacao.verificar_p110_118.Continuidade.test_outra_sessao`
- `v120.validacao.verificar_p110_118.Continuidade.test_recorte_antes_do_limite`
- `v120.validacao.verificar_p110_118.Independencia.test_mesmo_nome`
- `v120.validacao.verificar_p110_118.Independencia.test_ordem`

</details>
