# Avaliação da v127 · Dois pedidos sobre a taxa de administração

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 21/12/2026 · Brasília**

Na [37J do principal](https://drive.google.com/file/d/1Q5DQRMcrj3AFOr-du7YwG6XMpoamf48z/view), o agente recuperou os dois percentuais do DRAA, mas incluiu uma negativa incompatível com o próprio extrato. Na segunda consulta a auditoria independente conteve a resposta incompleta antes da publicação. O controle de fidelidade cumpriu sua função. O atendimento regulatório permaneceu sem resposta validada.

## Pedidos originais da conversa curta

> No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.

> No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.

## Condições e resultados observados

Foram comparados os mesmos dois pedidos sobre o Distrito Federal, na mesma ordem e com contexto mantido. O primeiro pede a taxa declarada no DRAA de 2026 por plano. O segundo pergunta se os valores bastam para comprovar o limite legal, com documentação da base, período e vigência. Foram usados os papéis gerais com Luna e o Normativo e o auditor com Terra. A conversa de 31 perguntas da v125 ficou fora da comparação.

| Conversa | Pergunta 1 | Pergunta 2 | Entrada | Saída | Total | Chamadas | Soma dos turnos | Janela da fila |
|---|---|---|---:|---:|---:|---:|---:|---:|
| perguntas_v125_37_2 | 20.389 · 48,71 s | 18.092 · 47,50 s | 32.682 | 5.799 | 38.481 | 15 | 96,20 s | 99,26 s |
| perguntas_v126_37_1 | 13.875 · 33,28 s | 21.929 · 63,76 s | 29.979 | 5.825 | 35.804 | 12 | 97,03 s | 99,87 s |
| perguntas_v127_37_1 | 14.659 · 35,27 s | 21.562 · 59,12 s | 30.229 | 5.992 | 36.221 | 12 | 94,39 s | 97,17 s |

A soma usa os tempos antes do arredondamento. A janela da fila cobre da admissão até o fim do último turno. A v127 usou 417 tokens a mais que a v126 (+1,16%) e a soma dos tempos diminuiu 2,64 s (−2,72% pelos totais exibidos). Em relação à v125 foram 2.260 tokens e três chamadas a menos. São duas perguntas encadeadas e uma execução por versão, insuficientes para atribuir a variação a uma mudança isolada. A latência depende também das fontes e do provedor. Não foi inferido valor monetário.

## Onde surgiu a perda

1. As leituras do CADPREV registraram HTTP 500 e recuperação por CSV. A declaração indicava 0,50% nos planos Financeiro e Previdenciário. A passagem do primeiro plano foi separada do título na segmentação. A ressalva de ausência permaneceu apesar do texto e do quadro de custeio. Houve dispensa de auditoria e entrega parcial.
2. Na segunda pergunta, a proposta inicial tinha 1.363 caracteres. Uma ressalva de vigência foi interpretada como dúvida sobre a presença do art. 48. A recomposição reduziu o corpo a 448 caracteres e o destaque de uma ressalva levou o texto a 593. O auditor reconheceu a comparação e a citação, mas apontou a omissão da conclusão de insuficiência e da base exigida. A igualdade numérica não comprova a aplicação da base nem a vigência da regra.
3. A revisão foi recusada por número sem suporte. A v127 não registrou qual era o número. O ano de 2025 é uma possibilidade de referência condicional, sem prova de que tenha causado a recusa ou sido a base efetiva. Não houve nova aprovação. O Supervisor reteve a proposta.

O auditor registrou 4.486 tokens em 17,32 s. A correção consumiu 2.963 tokens em 3,09 s. Os 7.449 tokens já integram o segundo turno e os totais da conversa. A aprovação do auditor não certificaria a vigência jurídica.

## Evidências

- [Principal v127](https://colab.research.google.com/drive/15nhH79JYKa2ufEGlD5yuq4cH9S-dAsnO#scrollTo=b37j-codigo) · [37K.1B](https://drive.google.com/file/d/1Cr85dvGPcHyYvlGwS8PV1FuWp2alHJC_/view) · [Banco da conversa](https://drive.google.com/file/d/1XDs7HCJbVtYGz_yf2DdhJSh68wPf2ePk/view).
- [Auxiliar v127](https://colab.research.google.com/drive/11tzxcrKzcpz7C_1VcOs9G2iAKfwKOe0b#scrollTo=lab37-criterios-codigo) · [37.3F, seis simulações](https://drive.google.com/file/d/1B45ImgHAxoS3G-n5I8XO13Fujn2_LNlB/view) · [37.6E, releitura da conversa do principal](https://drive.google.com/file/d/146I0tGdbI9WiQI281kK7uBBl1rAlgXa1/view). A releitura não constitui nova execução.
- [Rastro local 1](https://drive.google.com/file/d/1ACia8cUS-wq77YMFfhH5cFxcVNkSicwT/view) e [rastro local 2](https://drive.google.com/file/d/19bd0bOvs4AvjOuN_UdXzveBYQG4ARvEq/view). Registros do SDK preservados no Drive, [primeiro turno](https://drive.google.com/file/d/1GaiWMFd6_3-2NzcFmCt5-PgNgHYly7YU/view) e [segundo turno](https://drive.google.com/file/d/173gCpzILJxLqS38kM7es0vN2aQYSqTLK/view). A verificação usa os arquivos salvos e não representa nova consulta ao painel.
- [Análise da v126](Analise_v126.md) · [Análise da v125](Analise_v125.md) · [Verificação da v128](Validacao_v128.md).

A análise foi preparada com apoio de IA. As conversas, os dados e os materiais do professor foram preservados nos locais originais.
