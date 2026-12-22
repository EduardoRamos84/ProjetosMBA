# V127 · Resultados da validação local

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 21/12/2026 · Brasília**

Na validação local, passaram 503 testes Python distintos, dos quais 11 são novos, e duas verificações da interface em JavaScript. A reprodução do segundo turno utilizou a proposta e as sete provas da v126, conferidas pelos identificadores de integridade. A reorganização da ressalva ocorreu sem chamar o redator. Foram simulados dois segundos pareceres. PASS efetivou a proposta revisada e FAIL manteve a retenção. A etapa de preparação da nova síntese também foi conferida separadamente. Não houve uso de API paga, envio ao LangSmith ou execução real da v127 no Colab.

## Verificações

| Área | Resultado observado |
|---|---|
| Estrutura | 37 blocos. 973 e 282 células. O grafo da 37I.2 tem 9 nós e 15 conexões. |
| Cadastro | Os dois percentuais do registro anterior foram reaproveitados com origem de custeio. O erro HTTP da API permaneceu independente da leitura válida do CSV. |
| Completude | O pedido literal foi reconhecido como coberto. Pedido ampliado, origem incompatível e pendência específica não recebem essa classificação automática. |
| Comparação | A reprodução local da síntese colocou o exercício anterior no corpo em forma condicional. Foram mantidas duas ressalvas distintas sobre aplicação da base e vigência. A conferência anterior ao modelo não apontou erro. |
| Nova avaliação | Com a proposta salva da v126 e o parecer original, a revisão destacou a terceira ressalva. Apenas o segundo parecer foi simulado em cada caminho. |
| Segurança | Verificações de veto, alteração de provas, ausência de apoio, citação inválida e ano incompatível. A falha não publica conteúdo. |
| Interface | Controles de avisos e de pausa testados com Node.js. Releitura consistente dos dois turnos nos dois cadernos. |

## Como reproduzir

Na pasta que contém o pacote v127, usar `python -m unittest v127.validacao.verificar_criterios_127` para os 11 testes desta revisão. O total geral considera os módulos verificar*.py da pasta de validação, sem repetir identificadores de unittest. O laboratório [37.3F](https://colab.research.google.com/drive/11tzxcrKzcpz7C_1VcOs9G2iAKfwKOe0b#scrollTo=lab37-criterios-codigo) reúne seis cenários de demonstração.

Os registros de 2026 foram usados como amostra histórica de avaliação. Não foram incorporados ao atendimento. Para aferir resultado real, conferir a resposta central, o período e eventuais lacunas antes de comparar tokens, chamadas e latência.

[Critérios](../criterios_127.py) · [Verificações](../validacao/verificar_criterios_127.py) · [Auditoria](../fidelidade_37.py) · [P110](P110_v127.md) · [Execução anterior](Analise_v126.md)
