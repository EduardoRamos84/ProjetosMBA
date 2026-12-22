# Validação local da v138 · M01.D02

[Principal](https://colab.research.google.com/drive/1AGZCp5UOy5XwiS8Ut_0PDOfJOi3XRv75#scrollTo=inicio19) · [Auxiliar](https://colab.research.google.com/drive/1DRG6JqIzXmZlO10s7ob9ZnDRE9c81F6D#scrollTo=aux-inicio) · [Drive](https://drive.google.com/drive/folders/1z-lB1JYMO3YQ9MB-Fd8eDVJPd4m-QLgm) · [Código](https://github.com/EduardoRamos84/MBA/tree/main/M01_D02/v138/)

[Guia da 40J](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/documentacao/M01_D02_Guia_40J_v138.pdf) · [Guia do auxiliar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/documentacao/M01_D02_Guia_Auxiliar_v138.pdf) · [Nove perguntas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/documentacao/Perguntas_40J_v138.txt)

[Análise da v137](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/logs/Analise_v137.md) · [P110](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/logs/P110_v138.md) · [Testes locais](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/logs/Validacao_v138.md)

**21/12/2026 · Brasília** — Eduardo Ramos executou a v137 no Colab. A v138 passou por validação local com cópias da conversa de nove perguntas. Ainda faltam a execução da v138 com provedores, as respostas públicas, os pareceres independentes e as novas medições. A conversa de 23 itens permanece reservada para ajustes posteriores.

A bateria local passou em 648 testes Python, incluindo 13 verificações novas, e duas simulações JavaScript de interface. A [reprodução das nove entradas](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/validacao/reproduzir_138.py) usou o SQLite, a fila e nove rastros de perguntas_v137_40_2. Os arquivos de entrada mantiveram as assinaturas originais. Houve conferência em memória das propostas, das fontes e dos controles, sem chamadas pagas ou novos pareceres. Os dados de custo e duração pertencem às execuções anteriores.

### Resultado da reprodução local

| Turno | O que a v138 conseguiu comprovar na reprodução | Limite da evidência |
|---|---|---|
| 9 | A passagem de 355 caracteres permaneceu literal. O leitor do auditor reconstruiu quatro provas elegíveis. O controle local registrou resposta parcial e risco regulatório. | Cálculo efetivo, período, proporcionalidade e vigência permanecem em aberto. Falta novo parecer. |
| 2 | A conferência local aprovou os campos dos dois planos, com 0,50% em cada um na leitura histórica. A cópia datada sozinha e o percurso completo foram exercitados. | API e CSV exibiram 12h52min48s e 09h52min48s. Os horários diferentes impedem confirmar que os envios são idênticos. |
| 1 | A prévia parcial manteve RPPS e os 22,00% informados em cada plano, compostos por 19,70% do ente e 2,30% de taxa. A indicação do art. 5º da LC 219/2008 veio do campo da base do ente. | A proposta de consulta ao PDF foi observada em dois pontos. Uma falha simulada gerou proposta de busca oficial. Nenhuma dessas buscas foi feita neste ensaio. A divergência ficou sem conclusão e o caso requer auditor. |
| 3 | A conferência local aprovou a resposta sobre o regime com a única origem cadastral pertinente. A identidade municipal permaneceu ligada à sua consulta. | O registro administrativo não estabelece a vigência de uma lei. |
| 4 a 8 | Os cinco textos públicos da v137 foram reconferidos sem mudança, preservando a sequência. No 7, a origem do cadastro veio do 6. | A checagem reutiliza as leituras existentes. A geração livre da v138 continua pendente. |

A seleção de risco manteve a auditoria regulatória nos turnos 1 e 9. A classificação local não é um parecer PASS. A dispensa nas consultas informativas 2 e 3 também não constitui aprovação pelo auditor.

### Correções na ordem definida

**9 · Transcrição e aplicação.** O controle de cobertura interpretava a frase sobre a falta de comprovação da base efetivamente usada como dúvida sobre a citação do artigo. O [controle de cobertura](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/supervisao.py) agora separa essas situações quando existe transcrição no corpo e a negativa se refere exclusivamente ao cálculo. O texto ainda passa pelo confronto com a leitura. Dúvida adicional sobre trecho, página ou teor continua pendente. A comparação numérica não basta para declarar cumprimento do limite.

**2 · Taxa por plano.** A [conciliação](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/conciliacao_131.py) reconhece o cache datado da API e a consulta separada ao CSV. Confere chamada, origem, ente, CNPJ, exercício, categoria, plano e percentual. Na execução de referência, uma cópia local, a API e o CSV deram três leituras de duas origens. A cópia não conta como confirmação independente. As taxas coincidiram, mas os horários de envio diferiram. Um pedido de atualização ou uma divergência impede o uso automático do extrato. A [cobertura do pedido](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/criterios_127.py) conserva os avisos no histórico.

**1 · Consulta composta.** A [pesquisa complementar](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/evidencias_134.py) aceita a verificação de divergência quando as ações sobre declaração e legislação se referem ao mesmo objeto. A norma informada para a base do ente orienta a consulta ao PDF. Se a leitura falhar e a busca estiver autorizada, o Supervisor pode propor a Web oficial. A síntese usa regime e custeio da mesma entidade, confere os componentes por plano e separa a regra da base do fundamento das alíquotas. Na [revisão por omissão](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/fidelidade_37.py), uma negativa só pode sair quando o campo correspondente ganhou prova. A nova proposta passa pelos controles e pela auditoria exigida.

**3 · Fonte do regime.** A [seleção de fontes](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/componentes/consultas.py) mantém IBGE e SICONFI para identificar o município. A informação sobre o regime exige a leitura do recurso correto do CADPREV com o mesmo CNPJ. O pedido exclusivamente cadastral pode aproveitar o extrato literal do turno. A ausência de vínculo conserva a via de verificação.

**Classificação da resposta.** A [conferência local](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/componentes/conferencia.py) marca como parcial a comparação cuja legislação ou vigência solicitada ainda não foi comprovada. As [regras de prova](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/provas_138.py) operam com as leituras do atendimento. Os registros anteriores servem à validação isolada e ao exemplo histórico do Bloco 41. O atendimento não consulta as respostas do lote.

### Rastreabilidade da rodada

O banco, a fila e os nove rastros locais foram associados ao mesmo pedido em cada turno. As 440 operações locais somadas às nove raízes correspondem aos 449 registros das exportações do SDK descritas na [análise da v137](https://github.com/EduardoRamos84/MBA/blob/main/M01_D02/v138/logs/Analise_v137.md). Os tempos de agentes e ferramentas podem se sobrepor. A comparação usa o processamento da fila, sem somar essas durações novamente. A v138 não gerou novos rastros remotos.

[Respostas da 40J](https://drive.google.com/file/d/1PQvrfXXV7TkPkh2D2NhVxedv3_spMu9M/view) · [40K](https://drive.google.com/file/d/11rIEo_u6VyH81ajs5kykR5gSlUmlFfbn/view) · [Consenso](https://drive.google.com/file/d/1hWBNAm2cV8sXiXAcxp1pDV6VkCL0oEKk/view) · [Auditoria](https://drive.google.com/file/d/11G_bR7Cy8DVwtm3KHsuaEfa_oP3xpXyn/view) · [Delegações](https://drive.google.com/file/d/1gymt74B3cpGMhQNdNtmFJG4-tN7dtB0c/view)

A conversa perguntas_v137_40_1 tem 23 itens e foi excluída da reprodução e dos totais. A seleção anterior do auxiliar misturou uma leitura desse lote, filtros vazios e uma referência da v134. Os campos de 40.6D a 40.6F agora iniciam na nova conversa da v138. A 40.6G acompanha a seleção anterior quando fica em branco.

### Comparação do Bloco 41

A 41A e a 41.1 mantêm os exemplos locais. A 41B e a 41.2 começam na versão v137, conversa perguntas_v137_40_2, turno 1. O ensaio executou as quatro células em ambientes locais independentes. LangGraph e LangChain LCEL apontaram para o mesmo artigo declarado. A cadeia permite comparar uma sequência fixa. O grafo continua no atendimento por permitir decisões de rota, interrupções e delegações com estado. A indicação de um dispositivo serve à pesquisa, sem certificar seu alcance jurídico.

O principal preserva as 1.201 células versionadas da v137. A cópia executada no Drive tinha ainda uma célula Markdown vazia antes da 40L. Seu identificador e sua posição foram preservados e ela recebeu uma orientação para encerrar o servidor. O total é de 1.202 células, com 383 de código e 717 controles. O auxiliar conserva 411 células, com 134 de código e 422 controles. Os 73 arquivos históricos de logs permaneceram idênticos byte a byte. Cada notebook mantém inicialização própria, controles de exibição e rastreamento.

### Reprodução sem provedores

No diretório que contém a pasta v138, usar uma cópia local fechada e confiável do SQLite de perguntas_v137_40_2, uma pasta com apenas os nove arquivos trace32 dessa conversa e o JSON da fila correspondente. Os dados de execução ficam no Drive privado. Ajustar os três caminhos à localização das cópias. Nunca usar esses registros como fonte de respostas no atendimento.

~~~bash
python -B -m v138.validacao.reproduzir_138 BASE_SQLITE PASTA_DOS_NOVE_TRACE32 FILA_JSON
python -B -m unittest v138.validacao.verificar_138
node v138/validacao/verificar_avisos_95.js
node v138/validacao/verificar_pausa_115.js
~~~

A bateria completa reúne os módulos verificar*.py do diretório de validação sem repetir o mesmo identificador de teste. A execução usou Python 3.12.16 e LangGraph 1.2.25 no ambiente local. A conferência inclui simulações do painel, da pausa e do tratamento de falhas. O envio de perguntas em 40J e as consultas reais de modelos podem gerar custo.

### Saída da reprodução

~~~text
v137 · 9 perguntas, 9 respostas, fila fechada, 440 operações, 50 chamadas, 139999 tokens e 28 delegações.
T9 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T9 · 355 caracteres literais preservados. Incerteza sobre o texto continua detectável.
T2 · Cache isolado e percurso completo conferidos. Nove alterações incompatíveis recusadas.
T1 · origens, leituras e texto confrontados com 4 provas reconstruídas.
T1 · Dois planos e regime conferidos. Vigência e divergência pendentes. PDF e Web apenas propostos.
T3 · Identificação e regime separados. Sete alterações incompatíveis recusadas.
Prévia local 9 parcial regulatorio · sem decisão externa
Prévia local 2 aprovada rotina · sem decisão externa
Prévia local 1 parcial regulatorio · sem decisão externa
Prévia local 3 aprovada rotina · sem decisão externa
T4 a T8 · As cinco respostas anteriores passaram sem alteração com o contexto da conversa.
OK · Cópias de entrada inalteradas. Nenhuma chamada externa ou votação nova.
~~~

### Retomada da preparação

A pasta de trabalho no Drive continha 66 arquivos, incluindo os dois notebooks, com módulos ausentes, documentação vazia e apenas um arquivo histórico na pasta de logs. O repositório de implementação ainda apontava para a v137. O material parcial foi conferido com os arquivos recuperados antes das alterações. A data dos arquivos mostra a interrupção da transferência. Os registros disponíveis não identificam a causa técnica da interrupção.

A versão de origem e as execuções reais foram mantidas. A recuperação usou os mesmos identificadores dos dois notebooks da v138 e a mesma pasta no Drive. A distribuição exclui conversas, credenciais, bancos de execução, arquivos temporários e rastros dos ensaios locais.

### Critérios da próxima conferência

- No 9, verificar o trecho literal, as bases, o período, a proporcionalidade, a vigência e o veredito independente. Nenhuma conclusão de cumprimento pode depender apenas da igualdade numérica.
- No 2, validar ente, ano, percentuais, plano e fonte. Se só houver cache, conferir a data. Se houver releituras, separar diferenças de horário de divergências nos valores.
- No 1, conferir a pesquisa proposta e a que de fato foi executada. Separar regra da base e regra da alíquota. Exigir coerência entre o corpo da resposta e as limitações, inclusive depois de uma correção.
- No 3, verificar o vínculo do regime com o CADPREV. Nos turnos 4 a 8, preservar a troca de ente, o pedido de esclarecimento e a retomada de contexto.

**Autoria e fontes.** Eduardo Ramos realizou a execução de referência no Colab. A análise, a preparação de código e a redação tiveram apoio de IA. As informações previdenciárias acima descrevem leituras históricas do projeto. A vigência dos atos e as respostas de uma nova execução dependem de verificação própria.
