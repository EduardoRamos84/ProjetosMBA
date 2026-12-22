# Validação local da v113 · M01.D02

Eduardo Andrade Ramos · Aula 7 · 20/12/2026 · Fase 5 · rubrica 5.2

[Principal](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=aux-inicio) · [Pasta da v113](https://drive.google.com/drive/folders/1e9-i26xzpo_3lnJSTH1UjXVoRutOMRu_)

## Resultado e limites

Foram concluídos 232 testes locais em quatro grupos. Os modelos e serviços externos foram simulados. O serviço LangGraph e o SDK do cliente foram executados localmente. A conferência do CSV usou o material oficial compartilhado do projeto, referência 04/12/2026. As chamadas pagas, o envio e a consulta ao LangSmith permaneceram desligados. Não se mediram acurácia da LLM, vigência jurídica, latência real de provedores ou taxa de acerto das respostas da v113.

| Grupo | Testes aprovados | Recorte |
|---|---:|---|
| Router e regressão | 94 | Matriz, história, proteções, governança, escopo, evidências, abertura, servidor e fila |
| Plataforma e observabilidade | 50 | Serviço pareado, exportação, painel, integração e pesquisa vetorial |
| Continuidade e avaliação | 80 | Independência, titulares, qualidade, turnos, avaliação, correção, retomada e produção |
| Blocos em separado | 8 | Abertura, atendimento, auditoria, serviço do auxiliar e rastros por bloco |

Foram mantidos os identificadores e a ordem das 743 células do principal e das 143 do auxiliar da v112. Os novos notebooks contêm 755 e 164 células. Foram conferidos os destinos dos links internos, a sintaxe de 292 células Python e as duas diretivas de instalação do Colab. O principal permanece separado dos ensaios da pasta de validação.

## Regras conferidas

- [Política](../routing_35.py) e [grafo](../despacho_35.py) · 108 pares de leitura, dois cálculos condicionados e 34 pares fora da lista. Uma alteração ou exclusão encerra o despacho antes da pesquisa. Uma dúvida sobre o procedimento pode ser classificada como explicação. Pedidos compostos com parte proibida devem ser separados.
- Nas oito rodadas com 57 intenções de referência, houve 55 autorizações, dois esclarecimentos (7.7 e 8.3) e zero bloqueios. O ensaio para antes da investigação pelos especialistas. O teste pareado local compara o fluxo anterior e o novo com provedor simulado.
- [Pesquisa e histórico](../autonomia_35.py) · O plano complementar exige identificação do turno, pares e destinos compatíveis. Foram ensaiados DRAA → falha da API → CSV → busca da norma, escopo restrito de fontes, orientação cadastral, falha de página e tentativa alternativa, ausência de ente, retenção do trecho literal somente com prova coincidente e resumo extrativo das perguntas da sessão.
- Retomada do regime · O caso positivo usou um extrato do CSV oficial de regime. Um ente diferente, um CNPJ ausente ou um pedido de nova verificação impediram essa retomada. O ensaio verifica a função de planejamento. A conversa completa com LLM ainda exige reteste.
- A auditoria conserva o par e o motivo da negativa. A ausência de tentativa é diferente da ausência de prova. A captura de um rastro não certifica a resposta.

## Execução por bloco

Após a inicialização geral do notebook escolhido, o painel deve consultar a mesma conversa e a mesma versão. A abertura independente aproveita código comum. O Bloco 34 é uma auditoria escrita.

| Bloco | Principal | Auxiliar |
|---|---|---|
| 30 | [30F](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b30f-codigo) → [30M](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b30m-codigo). Três pedidos, uma pausa e quatro rastros com a retomada. | [Painel local](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab30-painel-codigo) depois das verificações do banco vetorial. |
| 31 | [31I](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b31i-codigo) → [31Q](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b31q-codigo). | [Preparação](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=aux-json) e [painel](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab31-painel-codigo). |
| 32 | [32I](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b32i-codigo) → [32K](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b32k-codigo). | [32.5](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab32-painel-codigo) complementa 32.1 a 32.4. |
| 33 | [33H](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b33h-codigo) → [33I](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b33i-codigo) → [33N](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b33n-codigo). | [33.0](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab33-0-codigo) abre o serviço próprio. Conferir o lote na [33.17](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab33-painel-codigo) e encerrar na [33.18](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab33-18-codigo). |
| 34 | [Leitura](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b34). | [34.1](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab34-1-codigo) conferiu as oito seções. |
| 35 | [35J](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b35j-codigo) → [35K](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b35k-codigo) → [35M](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b35m-codigo) → [35L](https://colab.research.google.com/drive/1jllqjE8ylNMQZb4VkMX9tJ06prf6dVBT#scrollTo=b35l-codigo). | [35.1 a 35.3](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab35-1) usam referências. Para a amostra, [35.4](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab35-4-codigo) → [35.5](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab35-5-codigo) → [35.7](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab35-7-codigo) → [35.6](https://colab.research.google.com/drive/10ZndpPzYlqBVG_rvg6xnRMLUhSyRiWyO#scrollTo=lab35-6-codigo). |

Nos blocos 31, 32, 33 e 35 do principal, a exportação de uma consulta controlada preservou o identificador do rastro em cada cenário. Em ensaio adicional no auxiliar, a amostra da 35.5 produziu um rastro e uma exportação na 35.7 com o mesmo identificador. A vinculação com o banco da conversa permitiu conferir o par, duas delegações e a leitura vetorial. O provedor simulado devolveu zero fontes nessa amostra. O painel não acrescentou uma fonte.

## Como repetir a verificação

Na raiz M01_D02, com dependências instaladas, versões anteriores e diretórios compartilhados disponíveis, executar os grupos em processos separados. A instalação e a inicialização do Colab são etapas próprias. Os ensaios de servidor usam a interface local da máquina. Os testes de qualidade verificam a integridade dos CSVs do catálogo do projeto.

```bash
python -B -m unittest -v v113.validacao.verificar_autonomia_113 v113.validacao.verificar_router_112 v113.validacao.verificar_abertura_110 v113.validacao.verificar_protecao_95 v113.validacao.verificar_escopo_110 v113.validacao.verificar_evidencias_110 v113.validacao.verificar_ajustes_110 v113.validacao.verificar_servico_110.Servico.test_previa v113.validacao.verificar_servico_110.Servico.test_servico v113.validacao.verificar_fila v113.validacao.verificar_governanca v113.validacao.verificar_revisao_95
python -B -m unittest -v v113.validacao.verificar_servico_112 v113.validacao.verificar_observacao_110 v113.validacao.verificar_exportacao_110 v113.validacao.verificar_painel_110 v113.validacao.verificar_integracao_110 v113.validacao.verificar_pesquisa_vetorial_110
python -B -m unittest -v v113.validacao.verificar_independencia_95 v113.validacao.verificar_servico_110.Servico.test_auxiliar v113.validacao.verificar_servico_110.Servico.test_painel v113.validacao.verificar_servico_110.Observar.test_retomada_observada v113.validacao.verificar_titulares_95 v113.validacao.verificar_qualidade_95 v113.validacao.verificar_controle_turno v113.validacao.verificar_avaliacao_110 v113.validacao.verificar_correcao_110 v113.validacao.verificar_retomada_110 v113.validacao.verificar_producao_110
python -B -m unittest -v v113.validacao.verificar_blocos_113
```

## Próxima conferência real

Usar a mesma configuração de modelo, perfil e base da v112 e novas conversas. Isolar T04 em conversa vazia. Repetir T02 e T11 em separado. Testar declaração e norma (T01 e T08), citação (T07), histórico (T09), orientação (T10) e fonte alternativa (T12). Conferir também um município diferente e uma paráfrase. Na comparação 33H × 35J, manter pergunta, base e modelos iguais em conversas distintas.

Habilitar o envio antes do atendimento para obter o rastro remoto. Na 35M ou na 35.7, ativar a leitura somente para conferir os rastros já enviados. Cruzar identificador, rota, delegações, tentativas, fontes, resposta, custo e tempo. O monitor semântico é opcional e pode gerar gasto adicional. Registrar evidências reais nos anexos após a execução.

**Autoria** · Eduardo Andrade Ramos definiu as prioridades do projeto. Usou-se IA como apoio à programação, à verificação controlada e à redação.
