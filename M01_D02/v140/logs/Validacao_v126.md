# Verificação local da v126 · Bloco 37

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 20/12/2026 · Brasília**

[Principal](https://colab.research.google.com/drive/1McmDM6Jr0Na_B0TMG8NMfFwSdHZ6G3Ah#scrollTo=inicio19) · [37I.2](https://colab.research.google.com/drive/1McmDM6Jr0Na_B0TMG8NMfFwSdHZ6G3Ah#scrollTo=b37i-2-codigo) · [37J](https://colab.research.google.com/drive/1McmDM6Jr0Na_B0TMG8NMfFwSdHZ6G3Ah#scrollTo=b37j-codigo) · [37K](https://colab.research.google.com/drive/1McmDM6Jr0Na_B0TMG8NMfFwSdHZ6G3Ah#scrollTo=b37k-codigo) · [37K.1B](https://colab.research.google.com/drive/1McmDM6Jr0Na_B0TMG8NMfFwSdHZ6G3Ah#scrollTo=b37k-fidelidade-codigo) · [Auxiliar](https://colab.research.google.com/drive/1m3hQhBFu74EN1nxXZE7WWqOsdU1qzKhw#scrollTo=aux-inicio) · [37.3E](https://colab.research.google.com/drive/1m3hQhBFu74EN1nxXZE7WWqOsdU1qzKhw#scrollTo=lab37-resiliencia-codigo) · [37.6E](https://colab.research.google.com/drive/1m3hQhBFu74EN1nxXZE7WWqOsdU1qzKhw#scrollTo=lab37-fidelidade-codigo)

Os 492 testes Python únicos passaram em ambiente local, incluindo 12 testes específicos da v126. Dois testes de interface em JavaScript também passaram. Em ensaio separado com modelos simulados no serviço, foi observada a sequência proposta provisória → FAIL → reversão → nova proposta → PASS → efetivação. Principal e auxiliar releram o mesmo resultado. A 37I.2 gerou a imagem com 9 nós e 15 conexões. Os registros reais da v125 foram utilizados apenas para conferência e reprodução local de partes da síntese. Não houve execução da v126 com provedores reais, envio ao LangSmith ou medição de economia.

## Resultados e limites

| Verificação | Evidência observada |
|---|---|
| Estrutura | Principal 967 → 970 e auxiliar 276 → 279. IDs, ordem relativa, tipos, saídas, definições e opções anteriores preservados. Validação nbformat nos dois cadernos. |
| Síntese cadastral isolada | No registro da primeira consulta, os dois planos apresentaram 0,50% sem a negativa incompatível. Foram mantidos envio de 31/03/2026, referência do CSV em 06/11/2026 e consulta em 20/12/2026. |
| Síntese normativa isolada | A partir das provas salvas da segunda consulta, foram recuperados a conclusão e o trecho elegível de 1.187 caracteres. A verificação local não apontou falha nas duas sínteses. A avaliação real pelo Terra continua em aberto. |
| Resiliência | Exercícios de sucesso, cancelamento, formato inválido, mudança de instrução, ausência de suporte, esgotamento e veto. Nenhuma nova fonte foi aberta pela correção. |
| Serviço simulado | Duas chamadas ao auditor e uma ao redator no caminho de correção de conteúdo. Uma só efetivação após PASS. |
| Leitura cruzada | Em ambientes separados foram usados uma cópia do banco de dois turnos e um segundo banco de controle. 37K, 37K.1B e 37.6E selecionaram a conversa pedida. Dispensa no primeiro turno e FAIL no segundo. |
| Interface | Testes locais de avisos e pausa com Node.js. Imagem da 37I.2 gerada pelo desenho de topologia do projeto, com alternativa textual se o recurso gráfico falhar. |

## Como reproduzir os controles

Na pasta que contém o pacote v126, com as dependências do projeto e os dados comuns disponíveis, executar `python -m unittest v126.validacao.verificar_resiliencia_126` para os 12 testes novos. O total de 492 reúne os casos dos módulos verificar*.py, deduplicados pelo identificador do unittest. Diferenças de descoberta impedem atribuir todo o aumento sobre contagens históricas à v126.

[Controles de resiliência](../validacao/verificar_resiliencia_126.py) · [Serviço](../validacao/verificar_servico_125.py) · [Síntese](../sintese_126.py) · [Política](../resiliencia_37.py) · [Análise da v125](Analise_v125.md)

A próxima comparação real deve usar uma conversa nova e somente as duas perguntas de controle, com modelos, fontes, opções e ordem equivalentes. Conferir conteúdo antes de comparar chamadas, tokens e tempo. A diferença entre as amostras de 31 e dois turnos impede inferir melhora por porcentagens agregadas. Não repetir consultas pagas para ler evidências.
