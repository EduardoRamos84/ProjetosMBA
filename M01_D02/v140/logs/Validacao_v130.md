# Avaliação local da v130 · Bloco 38

**Eduardo Andrade Ramos · M01.D02 · Aula 8 · 21/12/2026 · Brasília**

[Principal](https://colab.research.google.com/drive/19Pg98u7FvvYPMm8sm85ofy3oI8LoMP1g#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1JDdRIH3S2W77Stfv0Qm0kU6d8i8M7ZWf#scrollTo=aux-inicio) · [Pasta no Drive](https://drive.google.com/drive/folders/1aUJFQoa8dMHXI1dIvEStNZ1Vm_YmqFdw) · [GitHub](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v130) · [Guia da 38J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v130/documentacao/M01_D02_Guia_38J_v130.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v130/documentacao/M01_D02_Guia_Auxiliar_v130.pdf)

Foram aprovados 541 testes Python distintos e duas verificações JavaScript em ambiente local. A releitura de registros e as simulações não utilizaram modelos pagos. A v130 permanece sem execução confirmada no Colab ou no LangSmith.

## Releitura e simulação

| Turno anterior | O que foi verificado localmente na v130 | Limite da evidência |
|---|---|---|
| 1 · Piracicaba | O lote com regime, DRAA e vetor permitiu uma solicitação de CSV para o mesmo exercício e categoria. A indicação municipal incompleta foi normalizada para Piracicaba/SP. | A seleção da lei e a conclusão de divergência dependem de prova normativa. |
| 2 · DF | A síntese extraiu 0,50% em cada plano do texto do CSV salvo com o envio e a fonte. A resposta contraditória antiga foi sinalizada. | Conferência cadastral da leitura anterior. |
| 5 · contexto | A pergunta de esclarecimento apresentou Piracicaba/SP e Distrito Federal/DF, que apareceram na mesma conversa. | Não se atribuiu a um ente a norma do outro. |
| 8 · retomada | A solicitação alternativa conservou a identidade e o grupo da consulta de valores. A falha antiga foi sinalizada para revisão. | Não se mediu a disponibilidade atual da API ou do CSV. |
| 9 · comparação | Com a modalidade automática e expiração simulada, o fluxo prosseguiu para o PDF. A prova CSV do turno 2 foi inserida somente no ensaio, como se retornasse da nova chamada. A conferência aceitou os dois planos. | Não houve novo parecer do auditor ou prova de cumprimento legal. |

As seis células de consenso, fidelidade e prazo dos dois cadernos foram exercitadas com nove registros fornecidos localmente aos leitores. O consenso mostrou cooperação nos turnos 1, 3, 7 e 9, sem debate. A fidelidade distinguiu sete dispensas e dois vetos. Os prazos mostraram oito expirações. O ensaio verificou a apresentação sem reenvio ao provedor.

## Verificação técnica

Em 16 verificações de seleção vazia ou desconhecida nas revisões e opiniões dos blocos 35 a 38, foi confirmada a ausência de gravação com controles simulados. Os ensaios adicionais foram mantidos em validacao/verificar_estabilidade_130.py. Foram avaliados restrições de fontes, duplicação após expiração, filtros de exercício e grupo, isolamento de conversas, sinalização de respostas sem conteúdo, preservação de exceções e leitura com ou sem detalhes. Os testes de apresentação legados que verificam a saída bruta passaram a solicitar os detalhes originais.

Iniciar pela primeira célula de código de cada caderno. Manter DETALHES_TECNICOS_130 desligado para a leitura organizada. Quando necessário, ligar a opção na inicialização para acrescentar a impressão original. Usar as opções de prova e detalhamento do painel para inspecionar os registros. A seleção gráfica existente foi mantida.

Para consultar registros anteriores, escolher a versão v129 e a conversa perguntas_v129_38_1 nos leitores compatíveis. Na 38K.1A, a versão acompanha a seleção de leitura da sessão. No auxiliar, a 38.6D recebeu um seletor de versão. Para revisar um incidente na 38K.9, identificar o candidato na conversa da 38K.7. Sem ID válido, a revisão não é gravada.

P116 permanece aberta. Em uma execução autorizada no Colab, usar perguntas_v130_38_1 com os mesmos nove pedidos, ordem, modelos, limites e opções de pesquisa da v129. Separar tempo de fila, processamento, esperas e tokens. Conferir especialmente a norma de Piracicaba, a suficiência das provas do DF e a distinção entre entrega parcial, aprovação e veto. O ganho de velocidade e a redução de consumo ainda não foram medidos. A rubrica 5.5, sobre AgentTool, permanece para uma etapa posterior. P100 prevê Python/VS Code e Docker local após a entrega.

[38J](https://colab.research.google.com/drive/19Pg98u7FvvYPMm8sm85ofy3oI8LoMP1g#scrollTo=b38j-codigo) · [38K.1A](https://colab.research.google.com/drive/19Pg98u7FvvYPMm8sm85ofy3oI8LoMP1g#scrollTo=b38k-consenso-codigo) · [38K.1B](https://colab.research.google.com/drive/19Pg98u7FvvYPMm8sm85ofy3oI8LoMP1g#scrollTo=b38k-fidelidade-codigo) · [38K.1C](https://colab.research.google.com/drive/19Pg98u7FvvYPMm8sm85ofy3oI8LoMP1g#scrollTo=b38k-prazos-codigo) · [38K.9](https://colab.research.google.com/drive/19Pg98u7FvvYPMm8sm85ofy3oI8LoMP1g#scrollTo=b38k-9-codigo) · [38.6D](https://colab.research.google.com/drive/1JDdRIH3S2W77Stfv0Qm0kU6d8i8M7ZWf#scrollTo=lab38-trilha-codigo) · [38.6E](https://colab.research.google.com/drive/1JDdRIH3S2W77Stfv0Qm0kU6d8i8M7ZWf#scrollTo=lab38-fidelidade-codigo) · [38.6F](https://colab.research.google.com/drive/1JDdRIH3S2W77Stfv0Qm0kU6d8i8M7ZWf#scrollTo=lab38-prazos-codigo)
