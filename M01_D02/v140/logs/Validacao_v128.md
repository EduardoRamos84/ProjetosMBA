# Verificação da v128 · Bloco 38

**Eduardo Andrade Ramos · M01.D02 · Fase 5 · Aula 8 · 21/12/2026 · Brasília**

**v128 · Bloco 38 · validação local** · [Principal](https://colab.research.google.com/drive/1ptbezI_AObn8ypxgCModYS33umJm4-KL#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1RJIAqwJHEnhly_NsGnMay8zsrrLbyNJe#scrollTo=aux-inicio) · [Pasta no Drive](https://drive.google.com/drive/folders/1S8diJxuSzMilh6-Xdw-stWc4OFtLx6hX) · [Código no GitHub](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v128)

Foram aprovados 524 testes Python distintos e duas verificações JavaScript. Foram exercitadas separadamente, após a inicialização de cada caderno, as 36 células de código novas do principal e as 21 do auxiliar. O serviço local usou modelos e fontes simulados. Foram conferidos dispensa, PASS, FAIL e releitura nos dois cadernos.

P110 · Foram preservados todos os IDs, tipos, ordem relativa, controles e saídas dos notebooks versionados. Principal de 973 para 1.083 células, auxiliar de 282 para 345. Os 42 arquivos históricos de logs foram mantidos sem alteração.

## Conferência dos dois turnos salvos

Na reprodução local dos registros da v127, o extrato da pergunta 1 permaneceu com 310 caracteres e três ressalvas pertinentes. Na pergunta 2 foram preservados os 1.363 caracteres da proposta durante os ajustes e a organização. Foram conferidos os seis vínculos de evidência com os registros do auditor. Esse ensaio não produz novo parecer.

A negativa de ausência foi removida apenas no plano cujo valor e fonte coincidiram. Os avisos de indisponibilidade e de vigência foram mantidos. As duas passagens passaram a conter títulos e taxas. Em teste separado, o agrupamento das seis ressalvas com artigo e exercício comuns produziu quatro grupos. Não foi liberada a proposta histórica nem alterado o seu veredito.

## Ensaios gratuitos

[38.3G](https://colab.research.google.com/drive/1RJIAqwJHEnhly_NsGnMay8zsrrLbyNJe#scrollTo=lab38-watchdog-codigo) · [38H.5](https://colab.research.google.com/drive/1ptbezI_AObn8ypxgCModYS33umJm4-KL#scrollTo=b38h-5) · [38J](https://colab.research.google.com/drive/1ptbezI_AObn8ypxgCModYS33umJm4-KL#scrollTo=b38j-codigo) · [38K.1B](https://colab.research.google.com/drive/1ptbezI_AObn8ypxgCModYS33umJm4-KL#scrollTo=b38k-fidelidade-codigo) · [38K.1C](https://colab.research.google.com/drive/1ptbezI_AObn8ypxgCModYS33umJm4-KL#scrollTo=b38k-prazos-codigo) · [38.6F](https://colab.research.google.com/drive/1RJIAqwJHEnhly_NsGnMay8zsrrLbyNJe#scrollTo=lab38-prazos-codigo)

| Ensaio | Resultado local |
|---|---|
| Fonte no prazo, HTTP 500 e demora simulada | A chamada normal não gerou contingência. A falha e a espera expirada foram diferenciadas. O CSV de reserva foi vinculado à origem. |
| Fonte exclusiva ou bloqueio | Não se registrou contingência autorizada. |
| Falha de estrutura e duas novas instruções | O contrato foi recuperado no terceiro retorno simulado. O pedido original permaneceu nas três mensagens. |
| Tentativas esgotadas, suspensão, vínculo trocado e prazo do turno | A execução foi interrompida ou o dado recusado. |
| Auditoria crítica | O fluxo de correção exigiu nova aprovação. O novo veto e a falta de apoio impediram a entrega. |
| Serviço, gravação e releitura | Foram verificados a dispensa, o PASS, o FAIL e a igualdade dos dados entre os notebooks. |

Os ensaios estão em [verificar_resiliencia_128.py](../validacao/verificar_resiliencia_128.py) e [verificar_servico_128.py](../validacao/verificar_servico_128.py). As verificações anteriores continuam disponíveis. Na primeira rodada faltava a cópia local da base cadastral de 04/12/2026 e foi identificada uma diferença entre a 31F e a montagem compartilhada. Foi recuperada a base do projeto, alinhada a 31F e corrigida a seleção entre cliente síncrono e assíncrono antes da verificação final.

## Limites

Prazos iniciais em segundos por chamada monitorada, sujeitos ao saldo do turno. API e CSV usam 15, vetores e PDF usam 30, web e modelo estruturado usam 45. Até três tentativas por operação elegível e duas repetições adicionais compartilhadas, com limite de 32 chamadas monitoradas por execução do turno. A auditoria mantém orçamento próprio de 45 s por chamada, 120 s por etapa e 240 s por turno. Há cancelamento local de tarefa assíncrona e descarte de resposta síncrona tardia. O provedor pode cobrar a requisição já enviada.

As métricas de 38K.1C e 38.6F são locais. O P99 usa o posto superior de 99% dos tempos monitorados. A taxa de timeout divide as expirações pelas chamadas. A recuperação divide operações com formato corrigido pelas operações com erro de formato inicial. Uma estrutura válida não garante aprovação de mérito. Sem denominador ou medição, o valor é indisponível. Sem tarifa conferida não há estimativa monetária.

P04 e P116 continuam em refinamento. É necessário conferir a resposta final, a suficiência da prova, os tempos e o custo em uma amostra real da v128. Não houve execução paga, envio ao LangSmith, validação no Colab ou submissão acadêmica da v128 nesta etapa. A rubrica 5.5 requer diagnóstico e redesenho com AgentTool e permanece separada. A P100 continua posterior à entrega.

Foi utilizado apoio de IA para desenvolvimento, revisão e documentação.

