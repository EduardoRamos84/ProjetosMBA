# Validação da v122 · Aula 7 · item 6

[Início do principal](https://colab.research.google.com/drive/1W7N7YS-SXS78wOmN-t6IIClgbiWKuM2H#scrollTo=inicio19) · [36H.1](https://colab.research.google.com/drive/1W7N7YS-SXS78wOmN-t6IIClgbiWKuM2H#scrollTo=b36h-1-codigo) · [36J](https://colab.research.google.com/drive/1W7N7YS-SXS78wOmN-t6IIClgbiWKuM2H#scrollTo=b36j-codigo) · [36K.1A](https://colab.research.google.com/drive/1W7N7YS-SXS78wOmN-t6IIClgbiWKuM2H#scrollTo=b36k-consenso-codigo) · [Início do auxiliar](https://colab.research.google.com/drive/1WJK16xpYR4FXhhypG47CmzHuHD3m2g4S#scrollTo=aux-inicio) · [36.1](https://colab.research.google.com/drive/1WJK16xpYR4FXhhypG47CmzHuHD3m2g4S#scrollTo=lab36-1-codigo) · [36.3A](https://colab.research.google.com/drive/1WJK16xpYR4FXhhypG47CmzHuHD3m2g4S#scrollTo=lab36-consenso-codigo) · [36.3B](https://colab.research.google.com/drive/1WJK16xpYR4FXhhypG47CmzHuHD3m2g4S#scrollTo=lab36-debate-codigo) · [36.3C opcional](https://colab.research.google.com/drive/1WJK16xpYR4FXhhypG47CmzHuHD3m2g4S#scrollTo=lab36-releitura-codigo) · [36.6D](https://colab.research.google.com/drive/1WJK16xpYR4FXhhypG47CmzHuHD3m2g4S#scrollTo=lab36-trilha-codigo) · [Drive](https://drive.google.com/drive/folders/1cvbg5dgTZGTKyMU8U1LatOaGhNeZDeVr)

[Execução real da v121](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v122/logs/Analise_v121.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v122/logs/P110_v122.md) · [Verificações da v122](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v122/logs/Validacao_v122.md) · [Auditoria das aulas 1 a 7](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v122/logs/Revisao_aulas_1_a_7_v120.md)

A v122 preservou as 881 células do principal e as 225 do auxiliar, com os mesmos identificadores, tipos e ordem. Passaram 358 testes Python locais e duas verificações JavaScript. As notas da simulação convergiram na quarta rodada, com média 0,696173 e dispersão 0,034003. A decisão foi revisão. A execução da v122 com provedores reais no Colab ainda está pendente.

## Caso de controle da 36.3B

| Medição | Cadastral | Normativo | Documental Temporal | Média | Dispersão |
|---:|---:|---:|---:|---:|---:|
| 1 | 0,910000 | 0,380000 | 0,620000 | 0,678500 | 0,530000 |
| 2 | 0,782675 | 0,594920 | 0,645155 | 0,691968 | 0,187755 |
| 3 | 0,732786 | 0,664795 | 0,665285 | 0,695513 | 0,067992 |
| 4 | 0,712286 | 0,686912 | 0,678283 | 0,696173 | 0,034003 |

Os três fatores de controle foram 0,55, 0,72 e 0,43 nas rodadas 2 a 4. Com 12 invocações simuladas, as notas convergiram na quarta medição. O modelo de controle não usa API. Na 36.3C e no atendimento autorizado, o modelo de cada agente escolhe a nota, o fator e o argumento do colega. Nenhuma dessas consultas foi repetida nesta validação.

## Casos adicionais

- Acordo inicial suficiente, acordo inicial insuficiente, zero, abstenção, pesos ativos, falta de participantes e fronteiras numéricas.
- Separação dos pareceres iniciais, revisão simultânea, referências externas ao catálogo, outra entidade e ocultação de dado pessoal.
- Teto de chamadas, ausência de saldo para uma rodada inteira, limite de cinco medições, resposta inválida e descarte de ajustes parciais.
- Pergunta jurídica com notas altas e sem passagem normativa examinada. O subgrafo reteve a conclusão e retomou a revisão humana pelo checkpoint sem repetir as chamadas.
- Os indicadores de consenso registram somente categorias previstas e números permitidos. A auditoria completa fica local. O teste de transporte não avalia o painel remoto.
- Abertura independente do principal e do auxiliar. A leitura de uma base SQLite temporária coincidiu em 36K.1A e 36.6D e descartou outras conversas e blocos.

## Limites e ambiente

O processo usou Python local, dependências do projeto, servidor e SDK em loopback nas integrações. Modelos e fontes externas foram substituídos nos testes. A validação do Colab, da qualidade semântica dos modelos e do custo real da v122 continua aberta. A simulação autoriza validar o cálculo e a passagem pelo grafo. Não demonstra divergência espontânea.

Foram executados os 332 testes de regressão da v121 e 26 adicionais em um único ciclo. O relatório do executor registrou 358 testes em 137,669 segundos, sem falhas. As duas verificações em JavaScript cobriram avisos do painel e retomada da pausa. O conjunto de testes não equivale à aprovação de todos os cenários de avaliação do agente.

## Inventário por módulo

- [verificar_abertura_110.py](../validacao/verificar_abertura_110.py) · 10
- [verificar_ajustes_110.py](../validacao/verificar_ajustes_110.py) · 11
- [verificar_autonomia_113.py](../validacao/verificar_autonomia_113.py) · 10
- [verificar_autonomia_122.py](../validacao/verificar_autonomia_122.py) · 9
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
- [verificar_integracao_121.py](../validacao/verificar_integracao_121.py) · 15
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
- [verificar_suficiencia_122.py](../validacao/verificar_suficiencia_122.py) · 17
- [verificar_titulares_95.py](../validacao/verificar_titulares_95.py) · 10

## Identificação dos testes Python

```text
v122.validacao.verificar_independencia_95.Abertura.test_a2a_e_limite_acumulado
v122.validacao.verificar_independencia_95.Abertura.test_grafo_direto
v122.validacao.verificar_independencia_95.Abertura.test_manual
v122.validacao.verificar_independencia_95.Abertura.test_mesmo_nome_e_reabertura
v122.validacao.verificar_independencia_95.Abertura.test_painel_completo
v122.validacao.verificar_independencia_95.Abertura.test_perguntas_diretas
v122.validacao.verificar_independencia_95.Abertura.test_teclado_e_privacidade
v122.validacao.verificar_servico_110.Servico.test_auxiliar
v122.validacao.verificar_servico_110.Servico.test_painel
v122.validacao.verificar_servico_110.Observar.test_retomada_observada
v122.validacao.verificar_titulares_95.ValidarCRP.test_adulteracao
v122.validacao.verificar_titulares_95.ValidarCRP.test_ressalva_de_data
v122.validacao.verificar_titulares_95.ValidarTitular.test_503_temporario
v122.validacao.verificar_titulares_95.ValidarTitular.test_data
v122.validacao.verificar_titulares_95.ValidarTitular.test_destinos
v122.validacao.verificar_titulares_95.ValidarTitular.test_df
v122.validacao.verificar_titulares_95.ValidarTitular.test_duplicidade
v122.validacao.verificar_titulares_95.ValidarTitular.test_ficha_seguinte_e_vice
v122.validacao.verificar_titulares_95.ValidarTitular.test_municipio
v122.validacao.verificar_titulares_95.ValidarTitular.test_nao_repetir_403
v122.validacao.verificar_qualidade_95.Cobertura.test_aviso_misto_preservado
v122.validacao.verificar_qualidade_95.Cobertura.test_crp_atual
v122.validacao.verificar_qualidade_95.Cobertura.test_csv_integro
v122.validacao.verificar_qualidade_95.Cobertura.test_diagnostico_separado
v122.validacao.verificar_qualidade_95.Cobertura.test_dois_entes
v122.validacao.verificar_qualidade_95.Cobertura.test_fonte_e_conteudo
v122.validacao.verificar_qualidade_95.Cobertura.test_limites_do_pedido
v122.validacao.verificar_qualidade_95.Cobertura.test_normalizacao_restrita
v122.validacao.verificar_qualidade_95.Continuidade.test_escopo_e_expiracao
v122.validacao.verificar_qualidade_95.Continuidade.test_janela
v122.validacao.verificar_qualidade_95.Continuidade.test_pausa_exige_reserva_propria
v122.validacao.verificar_qualidade_95.Continuidade.test_sem_reserva
v122.validacao.verificar_controle_turno.ControleTurno.test_ambiguidade
v122.validacao.verificar_controle_turno.ControleTurno.test_cadastro_insuficiente
v122.validacao.verificar_controle_turno.ControleTurno.test_complemento
v122.validacao.verificar_controle_turno.ControleTurno.test_correcao
v122.validacao.verificar_controle_turno.ControleTurno.test_dados_incompativeis
v122.validacao.verificar_controle_turno.ControleTurno.test_limites
v122.validacao.verificar_controle_turno.ControleTurno.test_marcadores
v122.validacao.verificar_controle_turno.ControleTurno.test_prova_do_cargo
v122.validacao.verificar_controle_turno.ControleTurno.test_rubrica_e_contradicao
v122.validacao.verificar_controle_turno.ControleTurno.test_trocas
v122.validacao.verificar_avaliacao_110.Avaliar.test_33_3_com_cliente_real_e_transporte_simulado
v122.validacao.verificar_avaliacao_110.Avaliar.test_criterios
v122.validacao.verificar_avaliacao_110.Avaliar.test_dataset
v122.validacao.verificar_avaliacao_110.Avaliar.test_formatos
v122.validacao.verificar_avaliacao_110.Avaliar.test_juiz
v122.validacao.verificar_avaliacao_110.Avaliar.test_lote
v122.validacao.verificar_avaliacao_110.Avaliar.test_online
v122.validacao.verificar_avaliacao_110.Avaliar.test_promocao
v122.validacao.verificar_avaliacao_110.Avaliar.test_sincronizacao
v122.validacao.verificar_avaliacao_110.Integracao.test_33h
v122.validacao.verificar_avaliacao_110.Integracao.test_variantes
v122.validacao.verificar_correcao_110.Atendimento.test_cargo_sem_prova
v122.validacao.verificar_correcao_110.Atendimento.test_contexto_confirmado
v122.validacao.verificar_correcao_110.Atendimento.test_erro_na_ferramenta
v122.validacao.verificar_correcao_110.Atendimento.test_roteamento_geral
v122.validacao.verificar_correcao_110.Testes.test_artigo_e_remissao
v122.validacao.verificar_correcao_110.Testes.test_chave_somente_no_cache
v122.validacao.verificar_correcao_110.Testes.test_falhas_web
v122.validacao.verificar_correcao_110.Testes.test_memoria
v122.validacao.verificar_correcao_110.Testes.test_pdf_e_vetor
v122.validacao.verificar_correcao_110.Testes.test_thread_pedido_e_modalidade
v122.validacao.verificar_retomada_110.Retomada.test_consulta_sem_dataset
v122.validacao.verificar_retomada_110.Retomada.test_conteudo_divergente
v122.validacao.verificar_retomada_110.Retomada.test_erro_sanitizado
v122.validacao.verificar_retomada_110.Retomada.test_nulo_opcional
v122.validacao.verificar_retomada_110.Retomada.test_reler_ausente
v122.validacao.verificar_retomada_110.Retomada.test_retomar_nota_sem_reenviar_execucoes
v122.validacao.verificar_retomada_110.Retomada.test_sdk_assincrono_em_notebook
v122.validacao.verificar_retomada_110.Retomada.test_sem_escrita
v122.validacao.verificar_producao_110.Testes.test_carga_repetida
v122.validacao.verificar_producao_110.Testes.test_credenciais
v122.validacao.verificar_producao_110.Testes.test_entrada_e_saida
v122.validacao.verificar_producao_110.Testes.test_fidelidade
v122.validacao.verificar_producao_110.Testes.test_modelos
v122.validacao.verificar_producao_110.Testes.test_modos
v122.validacao.verificar_producao_110.Testes.test_recorte
v122.validacao.verificar_producao_110.Testes.test_t9_t10
v122.validacao.verificar_producao_110.Testes.test_terra
v122.validacao.verificar_autonomia_113.Historico.test_resumo_da_conversa_no_grafo
v122.validacao.verificar_autonomia_113.Pesquisa.test_144
v122.validacao.verificar_autonomia_113.Pesquisa.test_declaracao_e_norma
v122.validacao.verificar_autonomia_113.Pesquisa.test_orientacao_e_exclusao
v122.validacao.verificar_autonomia_113.Pesquisa.test_regime_com_ente_resolvido
v122.validacao.verificar_autonomia_113.Pesquisa.test_regime_mesmo_ente
v122.validacao.verificar_autonomia_113.Pesquisa.test_restricao
v122.validacao.verificar_autonomia_113.Pesquisa.test_trecho_conferido
v122.validacao.verificar_autonomia_113.Pesquisa.test_troca_indevida
v122.validacao.verificar_autonomia_113.Pesquisa.test_web_limitada
v122.validacao.verificar_router_112.Grafo.test_desvio
v122.validacao.verificar_router_112.Grafo.test_historico
v122.validacao.verificar_router_112.Grafo.test_protecao_antes_do_router
v122.validacao.verificar_router_112.Grafo.test_rodadas
v122.validacao.verificar_router_112.Grafo.test_sem_delegacao
v122.validacao.verificar_router_112.Grafo.test_sessao_e_filtros
v122.validacao.verificar_router_112.Politica.test_composta_e_custeio
v122.validacao.verificar_router_112.Politica.test_custeio_com_e_sem_prova
v122.validacao.verificar_router_112.Politica.test_esquema_fechado
v122.validacao.verificar_router_112.Politica.test_matriz
v122.validacao.verificar_abertura_110.Abertura.test_a2a_e_limite_acumulado
v122.validacao.verificar_abertura_110.Abertura.test_grafo_direto
v122.validacao.verificar_abertura_110.Abertura.test_manual
v122.validacao.verificar_abertura_110.Abertura.test_mesmo_nome_e_reabertura
v122.validacao.verificar_abertura_110.Abertura.test_painel_completo
v122.validacao.verificar_abertura_110.Abertura.test_perguntas_diretas
v122.validacao.verificar_abertura_110.Abertura.test_teclado_e_privacidade
v122.validacao.verificar_abertura_110.Casos96.test_contexto_na_ferramenta
v122.validacao.verificar_abertura_110.Casos96.test_modelos_dos_papeis
v122.validacao.verificar_abertura_110.Casos96.test_t5_e_opcoes_desligadas
v122.validacao.verificar_protecao_95.Protecao.test_amostra
v122.validacao.verificar_protecao_95.Protecao.test_conflito_mesmo_recorte
v122.validacao.verificar_protecao_95.Protecao.test_contexto
v122.validacao.verificar_protecao_95.Protecao.test_envio_direto_e_reabertura
v122.validacao.verificar_protecao_95.Protecao.test_grafo_entrada_obrigatoria
v122.validacao.verificar_protecao_95.Protecao.test_indisponibilidade_nao_pontua
v122.validacao.verificar_protecao_95.Protecao.test_mascarar_e_reaplicar
v122.validacao.verificar_protecao_95.Protecao.test_prevencao_e_relato
v122.validacao.verificar_protecao_95.Protecao.test_risco_prevalece
v122.validacao.verificar_escopo_110.Escopos.test_federal_com_distrito
v122.validacao.verificar_escopo_110.Escopos.test_literal
v122.validacao.verificar_escopo_110.Escopos.test_locais
v122.validacao.verificar_escopo_110.Escopos.test_misto
v122.validacao.verificar_escopo_110.Escopos.test_negacao
v122.validacao.verificar_escopo_110.Fluxo.test_exclusao_expressa
v122.validacao.verificar_escopo_110.Fluxo.test_fila_completa
v122.validacao.verificar_escopo_110.Fluxo.test_filtro_ate_citacao
v122.validacao.verificar_escopo_110.Fluxo.test_outra_lei
v122.validacao.verificar_escopo_110.Fluxo.test_pdf_e_web
v122.validacao.verificar_escopo_110.Fluxo.test_planejador_e_tarefa
v122.validacao.verificar_escopo_110.Fluxo.test_revalidacao_estrita
v122.validacao.verificar_escopo_110.Fluxo.test_sem_dispositivo
v122.validacao.verificar_escopo_110.Fluxo.test_versoes_distintas
v122.validacao.verificar_evidencias_110.Evidencias.test_causas_independentes
v122.validacao.verificar_evidencias_110.Evidencias.test_exige_concordancia_sem_conflito
v122.validacao.verificar_evidencias_110.Evidencias.test_percurso_efetivo
v122.validacao.verificar_evidencias_110.Evidencias.test_pesquisa_e_vinculo
v122.validacao.verificar_evidencias_110.Evidencias.test_premissa_sem_resposta_fixa
v122.validacao.verificar_evidencias_110.Evidencias.test_turno_e_pagina
v122.validacao.verificar_ajustes_110.Atendimento.test_fornecedores
v122.validacao.verificar_ajustes_110.Atendimento.test_prazo
v122.validacao.verificar_ajustes_110.Atendimento.test_reuso
v122.validacao.verificar_ajustes_110.Atendimento.test_sete_conceitos
v122.validacao.verificar_ajustes_110.Controle.test_aviso
v122.validacao.verificar_ajustes_110.Controle.test_campos
v122.validacao.verificar_ajustes_110.Controle.test_escopo
v122.validacao.verificar_ajustes_110.Controle.test_juiz
v122.validacao.verificar_ajustes_110.Controle.test_misto
v122.validacao.verificar_ajustes_110.Controle.test_norma
v122.validacao.verificar_ajustes_110.Controle.test_regime
v122.validacao.verificar_servico_110.Servico.test_previa
v122.validacao.verificar_servico_110.Servico.test_servico
v122.validacao.verificar_fila.ControleDeFila.test_continuacao_chega_antes_da_entrega
v122.validacao.verificar_fila.ControleDeFila.test_falha_preserva_fila_sem_repeticao_automatica
v122.validacao.verificar_fila.ControleDeFila.test_identificador_repetido
v122.validacao.verificar_fila.ControleDeFila.test_isolamento_e_reserva
v122.validacao.verificar_fila.ControleDeFila.test_pausa_reaberta_e_resposta_vinculada
v122.validacao.verificar_governanca.Governanca.test_entradas
v122.validacao.verificar_governanca.Governanca.test_entrega
v122.validacao.verificar_governanca.Governanca.test_omissao
v122.validacao.verificar_governanca.Governanca.test_regra_delegacao
v122.validacao.verificar_governanca.Governanca.test_responsabilidade
v122.validacao.verificar_governanca.Governanca.test_retorno_externo
v122.validacao.verificar_revisao_95.Entrega.test_ausencia_e_mudanca_de_nome
v122.validacao.verificar_revisao_95.Entrega.test_cobertura_total
v122.validacao.verificar_revisao_95.Entrega.test_csv_diferente
v122.validacao.verificar_revisao_95.Entrega.test_csv_e_data
v122.validacao.verificar_revisao_95.Entrega.test_interrupcao
v122.validacao.verificar_revisao_95.Entrega.test_juiz_desligado
v122.validacao.verificar_revisao_95.Entrega.test_outra_leitura
v122.validacao.verificar_revisao_95.Entrega.test_recorte_sem_contatos
v122.validacao.verificar_revisao_95.Entrega.test_roteiro_fontes
v122.validacao.verificar_revisao_95.Entrega.test_sem_repetir_bloqueio
v122.validacao.verificar_revisao_95.Entrega.test_veto_final_ou_erro
v122.validacao.verificar_servico_112.Comparacao.test_dois_servicos
v122.validacao.verificar_observacao_110.Contexto.test_df
v122.validacao.verificar_observacao_110.Contexto.test_outra_norma
v122.validacao.verificar_observacao_110.Contexto.test_prova
v122.validacao.verificar_observacao_110.Contexto.test_troca
v122.validacao.verificar_observacao_110.Controle.test_celulas
v122.validacao.verificar_observacao_110.Controle.test_chave
v122.validacao.verificar_observacao_110.Controle.test_indisponivel
v122.validacao.verificar_observacao_110.Controle.test_local
v122.validacao.verificar_observacao_110.Controle.test_sdk_sem_rede
v122.validacao.verificar_observacao_110.Controle.test_tokens
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_continua_sem_conexao
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_falha_no_drive
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_local_e_previa
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_origem_historica
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_reutiliza_leitura_e_exibe
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_selecao
v122.validacao.verificar_exportacao_110.Pacotes.test_32k_sem_envio_nao_chama_sdk
v122.validacao.verificar_exportacao_110.Pacotes.test_arvore_incompleta_ou_divergente
v122.validacao.verificar_exportacao_110.Pacotes.test_falha_sem_excecao
v122.validacao.verificar_exportacao_110.Pacotes.test_leitura_e_preservacao
v122.validacao.verificar_exportacao_110.Pacotes.test_opcoes
v122.validacao.verificar_exportacao_110.Pacotes.test_recibo_nao_e_releitura
v122.validacao.verificar_exportacao_110.Pacotes.test_sem_chave
v122.validacao.verificar_painel_110.Painel.test_banco_ausente
v122.validacao.verificar_painel_110.Painel.test_comparacao_nomeada
v122.validacao.verificar_painel_110.Painel.test_filtro_vazio_e_versao
v122.validacao.verificar_painel_110.Painel.test_fora_da_base
v122.validacao.verificar_painel_110.Painel.test_linha_divergente
v122.validacao.verificar_painel_110.Painel.test_marcos_e_diagnostico
v122.validacao.verificar_painel_110.Painel.test_modo_tecnico
v122.validacao.verificar_painel_110.Painel.test_recibo_nao_cria_etapas
v122.validacao.verificar_painel_110.Painel.test_texto_e_isolamento
v122.validacao.verificar_painel_110.Painel.test_turno_divergente
v122.validacao.verificar_integracao_110.Integracao109.test_assinatura_e_origem
v122.validacao.verificar_integracao_110.Integracao109.test_citacao_e_limite
v122.validacao.verificar_integracao_110.Integracao109.test_equipe
v122.validacao.verificar_integracao_110.Integracao109.test_falha_de_leitura
v122.validacao.verificar_integracao_110.Integracao109.test_interromper_e_retomar
v122.validacao.verificar_integracao_110.Integracao109.test_prova_e_privacidade
v122.validacao.verificar_integracao_110.Integracao109.test_retomada_no_conferente_do_notebook
v122.validacao.verificar_integracao_110.Integracao109.test_revisao_e_vinculo
v122.validacao.verificar_integracao_110.Integracao109.test_tipo_e_ordem_sdk
v122.validacao.verificar_pesquisa_vetorial_110.ModosNoAtendimento.test_bloqueia_retorno_com_modo_diferente
v122.validacao.verificar_pesquisa_vetorial_110.ModosNoAtendimento.test_seis_ordens_painel_e_previa
v122.validacao.verificar_pesquisa_vetorial_110.ModosNoAtendimento.test_troca_de_modo_com_fila_e_auditoria
v122.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_municipio_com_cobertura_e_eventos
v122.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_municipio_sem_cobertura
v122.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_prazo_depois_do_progresso
v122.validacao.verificar_pesquisa_vetorial_110.Pesquisa.test_tres_modos_e_retorno
v122.validacao.verificar_blocos_113.Blocos.test_30
v122.validacao.verificar_blocos_113.Blocos.test_31
v122.validacao.verificar_blocos_113.Blocos.test_32
v122.validacao.verificar_blocos_113.Blocos.test_33
v122.validacao.verificar_blocos_113.Blocos.test_33_aux_servico_proprio
v122.validacao.verificar_blocos_113.Blocos.test_34
v122.validacao.verificar_blocos_113.Blocos.test_35
v122.validacao.verificar_blocos_113.Blocos.test_36
v122.validacao.verificar_blocos_113.Blocos.test_auxiliar
v122.validacao.verificar_local_114.Autonomia.test_escopo_especifico
v122.validacao.verificar_local_114.Autonomia.test_escopo_geral
v122.validacao.verificar_local_114.Autonomia.test_municipio_ambiguo
v122.validacao.verificar_local_114.Interacao.test_sem_antecedente_nao_pesquisa
v122.validacao.verificar_local_114.Local.test_ambos
v122.validacao.verificar_local_114.Local.test_estruturado_sem_rastro
v122.validacao.verificar_local_114.Local.test_ocultar
v122.validacao.verificar_local_114.Local.test_simples_sem_rastro
v122.validacao.verificar_integracao_115.Integracao.test_autoridade
v122.validacao.verificar_integracao_115.Integracao.test_complementar
v122.validacao.verificar_integracao_115.Integracao.test_continuidade
v122.validacao.verificar_integracao_115.Integracao.test_etapas_33
v122.validacao.verificar_integracao_115.Integracao.test_painel_completo
v122.validacao.verificar_contexto_116.Contexto.test_apoio
v122.validacao.verificar_contexto_116.Contexto.test_certificado
v122.validacao.verificar_contexto_116.Contexto.test_complemento
v122.validacao.verificar_contexto_116.Contexto.test_exercicio_do_usuario
v122.validacao.verificar_contexto_116.Contexto.test_geral
v122.validacao.verificar_contexto_116.Contexto.test_historico
v122.validacao.verificar_contexto_116.Contexto.test_limites
v122.validacao.verificar_contexto_116.Contexto.test_navegacao
v122.validacao.verificar_contexto_116.Contexto.test_nova_leitura
v122.validacao.verificar_contexto_116.Contexto.test_pares
v122.validacao.verificar_contexto_116.Contexto.test_roteiro
v122.validacao.verificar_contexto_116.Contexto.test_sem_reuso_cruzado
v122.validacao.verificar_contexto_116.Contexto.test_troca_de_conversa
v122.validacao.verificar_contexto_116.Contexto.test_troca_explicita
v122.validacao.verificar_contexto_116.Contexto.test_whitelist
v122.validacao.verificar_consolidacao_117.Autonomia.test_alternativa_oficial
v122.validacao.verificar_consolidacao_117.Autonomia.test_atualizar
v122.validacao.verificar_consolidacao_117.Autonomia.test_catalogo
v122.validacao.verificar_consolidacao_117.Autonomia.test_pareamento
v122.validacao.verificar_consolidacao_117.Autonomia.test_pdf
v122.validacao.verificar_consolidacao_117.Autonomia.test_publicacao_da_entrega_real_do_servico_local
v122.validacao.verificar_consolidacao_117.Autonomia.test_recusa
v122.validacao.verificar_consolidacao_117.Autonomia.test_separar
v122.validacao.verificar_consolidacao_117.Autonomia.test_servico_ambiguo
v122.validacao.verificar_consolidacao_117.Privacidade.test_controle
v122.validacao.verificar_consolidacao_117.Privacidade.test_conversa
v122.validacao.verificar_consolidacao_117.Privacidade.test_desligado
v122.validacao.verificar_consolidacao_117.Privacidade.test_pausa
v122.validacao.verificar_consolidacao_117.Privacidade.test_protecao
v122.validacao.verificar_consolidacao_117.Privacidade.test_sem_textos_em_arquivo
v122.validacao.verificar_consenso_36.Consenso.test_abstencao
v122.validacao.verificar_consenso_36.Consenso.test_conflito_distinto
v122.validacao.verificar_consenso_36.Consenso.test_divergencia_real
v122.validacao.verificar_consenso_36.Consenso.test_grafo
v122.validacao.verificar_consenso_36.Consenso.test_limite
v122.validacao.verificar_consenso_36.Consenso.test_outro_ente_e_exercicio
v122.validacao.verificar_consenso_36.Consenso.test_sem_divergencia
v122.validacao.verificar_consenso_36.Consenso.test_sem_fonte
v122.validacao.verificar_debate_120.DebateAutonomo.test_abstencao_renormaliza
v122.validacao.verificar_debate_120.DebateAutonomo.test_ajuste_invalido_retem_rodada
v122.validacao.verificar_debate_120.DebateAutonomo.test_baixo_apoio
v122.validacao.verificar_debate_120.DebateAutonomo.test_falha_e_privacidade
v122.validacao.verificar_debate_120.DebateAutonomo.test_fontes_conflitantes
v122.validacao.verificar_debate_120.DebateAutonomo.test_identidade_da_fonte
v122.validacao.verificar_debate_120.DebateAutonomo.test_limites_pydantic
v122.validacao.verificar_debate_120.DebateAutonomo.test_modelos_por_papel_e_dados
v122.validacao.verificar_debate_120.DebateAutonomo.test_par_invalido
v122.validacao.verificar_debate_120.DebateAutonomo.test_revisao_simultanea
v122.validacao.verificar_debate_120.DebateAutonomo.test_sem_debate_por_acordo
v122.validacao.verificar_debate_120.DebateAutonomo.test_sem_prova_e_outro_ente
v122.validacao.verificar_debate_120.DebateAutonomo.test_servico_usa_tres_papeis
v122.validacao.verificar_debate_120.DebateAutonomo.test_teto_rodadas
v122.validacao.verificar_debate_120.DebateAutonomo.test_varios_campos
v122.validacao.verificar_paridade_120.Paridade.test_32_isolado
v122.validacao.verificar_paridade_120.Paridade.test_36_3c_opcional
v122.validacao.verificar_paridade_120.Paridade.test_auxiliar_28_e_29
v122.validacao.verificar_paridade_120.Paridade.test_auxiliar_35
v122.validacao.verificar_paridade_120.Paridade.test_auxiliar_36
v122.validacao.verificar_paridade_120.Paridade.test_contrato_em_falta
v122.validacao.verificar_paridade_120.Paridade.test_entrada_direta
v122.validacao.verificar_paridade_120.Paridade.test_fundamentos
v122.validacao.verificar_paridade_120.Paridade.test_laboratorio_local
v122.validacao.verificar_paridade_120.Paridade.test_montagem_didatica_8_a_11
v122.validacao.verificar_paridade_120.Paridade.test_troca_ou_perda_de_controle
v122.validacao.verificar_p110_118.Continuidade.test_confirmacao_vinculada
v122.validacao.verificar_p110_118.Continuidade.test_mesmo_ente_e_dois_assuntos
v122.validacao.verificar_p110_118.Continuidade.test_multiplos
v122.validacao.verificar_p110_118.Continuidade.test_outra_sessao
v122.validacao.verificar_p110_118.Continuidade.test_recorte_antes_do_limite
v122.validacao.verificar_p110_118.Independencia.test_mesmo_nome
v122.validacao.verificar_p110_118.Independencia.test_ordem
v122.validacao.verificar_integracao_121.Fluxo.test_ambiguidade
v122.validacao.verificar_integracao_121.Fluxo.test_campo
v122.validacao.verificar_integracao_121.Fluxo.test_escopo_da_resposta
v122.validacao.verificar_integracao_121.Fluxo.test_supervisor_ate_registro
v122.validacao.verificar_integracao_121.Limites.test_acordo
v122.validacao.verificar_integracao_121.Limites.test_ausencia
v122.validacao.verificar_integracao_121.Limites.test_desligar
v122.validacao.verificar_integracao_121.Limites.test_entradas_invalidas
v122.validacao.verificar_integracao_121.Limites.test_rodada_inteira
v122.validacao.verificar_integracao_121.Limites.test_tarifas_ficticias
v122.validacao.verificar_integracao_121.Limites.test_teto
v122.validacao.verificar_integracao_121.Limites.test_tokens
v122.validacao.verificar_integracao_121.Limites.test_uso_ausente
v122.validacao.verificar_integracao_121.Municipio.test_escopo
v122.validacao.verificar_integracao_121.Municipio.test_resolver
v122.validacao.verificar_suficiencia_122.Suficiencia.test_acordo_alto
v122.validacao.verificar_suficiencia_122.Suficiencia.test_acordo_baixo_e_zero
v122.validacao.verificar_suficiencia_122.Suficiencia.test_arbitragem
v122.validacao.verificar_suficiencia_122.Suficiencia.test_discrepancia_proxima_ao_limite
v122.validacao.verificar_suficiencia_122.Suficiencia.test_erro_inicial
v122.validacao.verificar_suficiencia_122.Suficiencia.test_escopo_e_mascaramento
v122.validacao.verificar_suficiencia_122.Suficiencia.test_fronteiras
v122.validacao.verificar_suficiencia_122.Suficiencia.test_grafo_e_intervencao
v122.validacao.verificar_suficiencia_122.Suficiencia.test_iniciais_e_revisoes
v122.validacao.verificar_suficiencia_122.Suficiencia.test_intervalo_estrito
v122.validacao.verificar_suficiencia_122.Suficiencia.test_metricas_sem_texto
v122.validacao.verificar_suficiencia_122.Suficiencia.test_orcamento
v122.validacao.verificar_suficiencia_122.Suficiencia.test_proveniencia
v122.validacao.verificar_suficiencia_122.Suficiencia.test_quorum
v122.validacao.verificar_suficiencia_122.Suficiencia.test_revisao_parcial
v122.validacao.verificar_suficiencia_122.Suficiencia.test_sem_dois_pareceres
v122.validacao.verificar_suficiencia_122.Suficiencia.test_sem_norma
v122.validacao.verificar_autonomia_122.Secoes.test_36_3a_direta
v122.validacao.verificar_autonomia_122.Secoes.test_36_3b_direta
v122.validacao.verificar_autonomia_122.Secoes.test_36_3c_desligada
v122.validacao.verificar_autonomia_122.Secoes.test_36_3c_direta_sem_rede
v122.validacao.verificar_autonomia_122.Secoes.test_36_6d_direta
v122.validacao.verificar_autonomia_122.Secoes.test_36h_1_direta
v122.validacao.verificar_autonomia_122.Secoes.test_36j_configuracao
v122.validacao.verificar_autonomia_122.Secoes.test_36k_1a_direta
v122.validacao.verificar_autonomia_122.Secoes.test_persistencia_36k_e_36_6d
```
