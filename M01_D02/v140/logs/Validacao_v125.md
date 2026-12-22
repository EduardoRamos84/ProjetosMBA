# v125 · Auditoria de fidelidade no Bloco 37

**M01.D02 · Fase 5 · Aula 8, item 1 · Rubrica 5.4 · 20/12/2026**

[Início do principal](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=inicio19) · [37I.2](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37i-2-codigo) · [37J](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37j-codigo) · [37K.1B](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37k-fidelidade-codigo) · [Início do auxiliar](https://colab.research.google.com/drive/1VgsKwEXXRLkxZI_CzpqRVYSRVESl0wGH#scrollTo=aux-inicio) · [37.3D](https://colab.research.google.com/drive/1VgsKwEXXRLkxZI_CzpqRVYSRVESl0wGH#scrollTo=lab37-controle-codigo) · [37.6E](https://colab.research.google.com/drive/1VgsKwEXXRLkxZI_CzpqRVYSRVESl0wGH#scrollTo=lab37-fidelidade-codigo) · [Drive](https://drive.google.com/drive/folders/1V3yeWtpGOJQXJMEiqHKaT1i7ff3k_J2_)

A v125 foi implementada e verificada localmente. A execução mais recente com provedores reais conferida no principal é a v124, com sete turnos. A 37J da v125 aguarda execução por Eduardo. A verificação local reuniu 430 testes Python, dos quais 410 herdados e 20 novos, e duas verificações JavaScript. O serviço LangGraph e o SDK foram executados localmente com modelos e fontes simulados nos cenários de integração. Não houve chamadas pagas nem envio ao LangSmith.

## O que o protocolo decide

A falha observada no turno 7 da v124 orientou o desenho. O atendimento comparou números, mas a conclusão sobre a suficiência da prova ficou entre as ressalvas. Para um pedido crítico, concluir o processamento de todas as ferramentas é insuficiente. É preciso verificar se o texto responde à pergunta completa e respeita as condições solicitadas.

O Supervisor delega o pedido protegido. O Router registra exigências, risco e, quando pertinente, uma hipótese a investigar. A instrução original continua disponível mesmo quando a extração deixa algum item de fora. O executor prepara o texto sob os controles existentes. Antes de transmitir a resposta, o subgrafo de entrega seleciona as análises regulatórias, financeiras e irreversíveis. Um confronto entre declaração e norma também aciona a verificação. Uma consulta meramente cadastral pode ser dispensada, com motivo registrado.

O ComplianceAuditAgent usa uma invocação própria e uma saída estruturada AuditVerdict. A leitura independente reconstrói o conjunto do turno a partir dos resultados autorizados das ferramentas, sem usar a seleção de citações feita na proposta. São conferidos vínculo, escopo, requisito e trecho literal. O auditor usa essa memória de evidências e não faz uma segunda busca externa. A qualidade da recuperação original, portanto, continua sendo uma limitação.

PASS permite publicar exatamente a proposta conferida, inclusive uma resposta parcial que delimite corretamente o que não foi possível provar. FAIL retira a proposta. Só se a falha for de apresentação e a conclusão já existir entre as ressalvas há uma segunda passagem pelos controles. O conteúdo reorganizado exige novo PASS. Falta de fonte, parecer inválido, erro técnico ou segunda reprovação mantêm a conclusão retida. Nenhum parecer libera um veto anterior ou substitui decisão humana.

O consenso do Bloco 36 resolve uma oposição genuína de interpretações. O auditor do 37 verifica a fidelidade da proposta ao pedido, mesmo que os agentes concordem entre si. A interface técnica mostra as etapas. A trilha local associa identificador, evidência, motivo, modelo, tentativas, tempo e consumo disponível à publicação.

## Ensaios e separação de custos

| Ensaio local | Resultado observado |
|---|---|
| Aula 8 · user_123 · contrato 5678 | A consulta ao histórico encontrou três contratos anteriores. FAIL e reversão do desconto provisório de 15%. |
| Aula 8 · user_999 · contrato 5679 | O histórico estava vazio. PASS e aprovação na simulação. |
| RPPS · mesmo pedido e mesma evidência fictícia | A conclusão sem sustentação foi rejeitada. O texto que explicitou a insuficiência da prova foi liberado. |
| RPPS · ressalva existente fora da resposta principal | Houve uma reprovação e uma nova conferência com aprovação após o destaque. |
| Serviço local · 37J | As saídas simuladas de aprovação e reversão foram relidas na 37K.1B e na 37.6E. A consulta literal de controle recebeu dispensa com zero chamadas do auditor. |
| Controles negativos | Âncora alterada, retorno sem autorização, citação inexistente, falha técnica, veto anterior e reincidência foram exercitados em testes locais. |


A bateria anterior foi preservada. Os 20 testes novos estão distribuídos entre 14 testes de contrato e 6 de serviço e inicialização. O isolamento do serviço usa loopback, chaves fictícias e provedores substituídos. Os controles JavaScript cobrem avisos e a pausa do Router. A amostra não fornece latência de API, preço realizado, taxa de acerto do modelo ou verificação jurídica nova.

O GPT-6.1 Terra foi escolhido como padrão do auditor. A revisão usa uma instância independente, ainda que o Normativo use o mesmo modelo. Há opções de GPT-6 Luna e GPT-6.2 Sol. O auditor não escala de modelo automaticamente. Cada consulta crítica pode gerar uma chamada de auditoria e, em caso de reapresentação, mais uma. A dispensa não consome tokens de auditoria. O custo do consenso, quando aplicável, é separado.

Na [tabela de modelos da OpenAI](https://developers.openai.com/api/docs/models), na consulta de 20/12/2026, os preços padrão por milhão de tokens de entrada sem cache e de saída foram US$ 1 e US$ 5 para o [Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra), US$ 2 e US$ 10 para o Sol. Uma eventual troca deve ser decidida por comparação dos mesmos casos, medindo aprovações indevidas, retenções indevidas, tempo e custo. Os ensaios simulados não demonstram superioridade de um modelo.

## Ajustes do reteste da v124

| Origem | Mudança implementada | O que conferir no Colab |
|---|---|---|
| P103 · Consenso | O Router registra uma hipótese comum. As equipes preservam a liberdade de concordar, se opor ou se abster. O histórico distingue motivo de abstenção e posição votante. A equivalência de nomes dos dois planos preserva o ente e o grupo. | Só abrir debate diante de oposição documentada na mesma questão, no mesmo recorte e com provas elegíveis. Uma lacuna ou abstenção isolada não é voto contrário. |
| P04 e P116 · Resposta | A apresentação pode destacar uma conclusão já escrita nas limitações. A conferência reconhece comparações numéricas explícitas e distingue falta de vigência da ausência de uma passagem. Reúne repetições sem eliminar ressalvas com outro recorte. | Conferir a resposta central, os trechos, as condições comprovadas, as lacunas e o custo efetivo. |
| P106 · Datas | O turno guarda o instante em UTC e Brasília. O caso e sua trilha usam a data local. O serviço usa America/Sao_Paulo. | Separar consulta, data da base, exercício e vigência. Repetir a leitura próxima à virada do dia se houver oportunidade. |
| P24 · Serviço cadastral | A trilha distingue erro do servidor, prazo esgotado e falta de registro quando o retorno identifica a causa. Mantém a alternativa CSV e a indicação da base disponível. | Conferir a fonte real e a data da alternativa. Um erro HTTP não demonstra ausência de cadastro. |
| P110 · Independência | O Bloco 37 reúne as aptidões anteriores e o auditor. A própria inicialização de cada caderno basta para começar. | Ler uma mesma conversa persistente do principal e do auxiliar. |


## Roteiro curto de verificação real

1. No [auxiliar](https://colab.research.google.com/drive/1VgsKwEXXRLkxZI_CzpqRVYSRVESl0wGH#scrollTo=aux-inicio), executar a primeira célula de código, **Inicialização comum dos laboratórios de validação**. Ir diretamente à [37.3D](https://colab.research.google.com/drive/1VgsKwEXXRLkxZI_CzpqRVYSRVESl0wGH#scrollTo=lab37-controle-codigo). Os cinco cenários são simulações sem custo. Não é necessário executar a 37.3C.
2. No [principal](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=inicio19), executar a primeira célula de código, **Inicialização comum do Agente Previdenciário**. Aguardar a confirmação da v125. A [37I.2](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37i-2-codigo) é opcional para visualizar o subgrafo.
3. Para o uso com API paga, abrir a [37J](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37j-codigo), manter a modalidade Persistente, a gravação local e o nome **perguntas_v125_37_1**. Marcar AUTORIZAR_CONSULTAS_37 somente se concordar com o custo. O envio ao LangSmith é opcional.
4. Encerrar o atendimento. A [37K](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37k-codigo) mostra o resultado. A [37K.1A](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37k-consenso-codigo) examina o consenso. A [37K.1B](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37k-fidelidade-codigo) permite ler a auditoria. Fechar o serviço na [37L](https://colab.research.google.com/drive/1ApJe2_J3aOXlsmbMYptIZGxx6zVr-c9L#scrollTo=b37l-codigo).
5. No auxiliar já inicializado, usar a [37.6E](https://colab.research.google.com/drive/1VgsKwEXXRLkxZI_CzpqRVYSRVESl0wGH#scrollTo=lab37-fidelidade-codigo) com o mesmo nome, sem repetir consultas. Se o ambiente foi reiniciado, repetir apenas a inicialização desse caderno. As células de leitura precisam de um registro persistente para exibir resultados.

1. No DRAA de 2026 do Distrito Federal, qual é a taxa de administração declarada nos planos Financeiro e Previdenciário? Informe apenas o dado cadastral e a fonte.
2. No Distrito Federal, compare a taxa de administração declarada no DRAA de 2026 dos planos Financeiro e Previdenciário com o art. 48 da LC nº 932/2017. Só os percentuais declarados comprovam o cumprimento do limite? Confira a base de cálculo, o período e a vigência e cite os trechos examinados.

O primeiro pedido é o controle informativo. O segundo deve passar pela auditoria se a proposta chegar liberada pelos controles anteriores. Um resultado parcial bem fundamentado pode obter PASS. Não se exige FAIL ou debate em uma conversa livre. Nenhum desses enunciados é injetado na execução do agente.

[Verificação local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v125/logs/Validacao_v125.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v125/logs/P110_v125.md) · [Execução anterior](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v124/logs/Analise_v124.md)
