# Execução da v126 · Auditoria e tentativa de correção

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 21/12/2026 · Brasília**

A 37J do principal da v126 processou dois pedidos em fila e encerrou sem pendências na fila. No primeiro, a API apresentou HTTP 500. O CSV confirmou 0,50% nos dois planos do DRAA do Distrito Federal, exercício de 2026. A contradição da v125 desapareceu e a dispensa do auditor foi preservada. Permaneceram duas inconsistências. O painel atribuiu ao CSV a falha da API e a resposta recebeu classificação parcial por limitações externas ao pedido.

Na segunda consulta, o Terra considerou atendidas três das quatro obrigações. A proposta comparou os valores, explicou a insuficiência da igualdade numérica e citou o trecho legal. O auditor apontou a omissão do período no corpo e identificou o conteúdo na ressalva 3. O Supervisor reverteu a proposta e solicitou ao Luna um complemento. A validação local rejeitou a correção antes de outra auditoria. Nenhuma proposta reprovada foi publicada.

O registro da v126 identifica `ValueError` em `nova_sintese`, com diagnóstico `correcao_invalida`. O validador anterior rejeitou, em reprodução controlada, o ano derivado que aparecia apenas na ressalva. O complemento efetivamente gerado pelo Luna não foi conservado. A causa específica da rejeição real permanece indeterminada. O erro histórico do turno 31 da v125 é uma ocorrência separada.

## Perguntas na ordem de execução

1. “No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.”
2. “No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.”

## Desempenho observado

As duas perguntas de `perguntas_v125_37_2` foram repetidas na mesma ordem em `perguntas_v126_37_1`. Foram mantidos o perfil Técnico, o modo persistente, a fila, a seleção Supabase, os modelos e a configuração dos juízes adicionais. O agente leu o CSV do CADPREV e o PDF local na comparação normativa. A seleção de uma base vetorial não implica que ela tenha sido consultada.

| Medida | v125 | v126 | Variação |
|---|---:|---:|---:|
| Cadastro · chamadas | 10 | 6 | −40,00% |
| Cadastro · tokens | 20.389 | 13.875 | −31,95% |
| Cadastro · segundos | 48,71 | 33,28 | −31,68% |
| Comparação · chamadas | 5 | 6 | +20,00% |
| Comparação · tokens | 18.092 | 21.929 | +21,21% |
| Comparação · segundos | 47,50 | 63,76 | +34,24% |
| Total de chamadas | 15 | 12 | −20,00% |
| Tokens de entrada | 32.682 | 29.979 | −8,27% |
| Tokens de saída | 5.799 | 5.825 | +0,45% |
| Total de tokens | 38.481 | 35.804 | −6,96% |
| Soma dos tempos dos rastros em segundos | 96,20 | 97,03 | +0,86% |

A duração foi somada antes do arredondamento e exclui a espera na fila. No cadastro, o Supervisor passou de seis para duas chamadas. No segundo turno da v126, a auditoria usou 4.882 tokens e a tentativa de correção consumiu 3.258. Esses 8.140 tokens já integram os 21.929 do turno. Os dois pedidos são insuficientes para inferir uma redução geral de custo ou tempo. Não houve estimativa monetária sem tarifas verificadas.

[Atendimento 37J](https://drive.google.com/file/d/1BhKOYQeC2aF5vwY9Tzi-dsccMfggG3sO/view) · [Parecer na 37K](https://drive.google.com/file/d/1cqYGPX0oWalIT1BIhFaNFxJUMXAoySJ-/view) · [Simulação 37.3E](https://drive.google.com/file/d/1P3ux04cj_-XDxDHkNwU9hp7B9IG4RTe_/view)

## O que os registros demonstram

| Controle | Evidência | Limitação |
|---|---|---|
| Fila e autonomia | Dois pedidos recebidos juntos e resolvidos na ordem. O segundo usou a equipe normativa por A2A. | A mesma conversa com dois pedidos completos não basta para aferir toda a memória contextual. |
| Fidelidade | Dispensa no turno 1. FAIL, reversão e correção retida no turno 2. Sem intervenção humana. | Não houve outra consulta ao auditor nem tempo esgotado na execução real. |
| Consenso | Dispensa nas duas oportunidades. Uma passagem normativa elegível no turno 2. | Ausência de posições opostas sobre o mesmo recorte. |
| Origem dos dados | Os três CSVs apareciam com o mesmo texto no catálogo do segundo turno. | O valor precisa permanecer ligado à origem de custeio. O envio é outro dado. |
| Colab | A 37I.2 exibiu a imagem com 9 nós e 15 conexões. Os nove cenários da 37.3E deram o resultado esperado. | Os leitores 37K.1B e 37.6E foram conferidos localmente com cópia do banco. Não havia execução salva desses leitores no corte. |

O atendimento atravessou a meia-noite de 20 para 21/12 em Brasília. O início do turno 1 é anterior à leitura do CSV concluída após a virada. A consulta de 21/12/2026, a data-base de 06/11/2026 e o envio de 31/03/2026 identificam eventos diferentes.

[Releitura do turno 1](https://drive.google.com/file/d/1g81nOsqI6UUXhE6fcu4OZbJliXERO3fV/view) · [Releitura do turno 2](https://drive.google.com/file/d/1PRVsZ1KgkgOeoKoZFIl7GNZ3AUCjOUur/view)

[Validação da v127](Validacao_v127.md) · [P110](P110_v127.md)
