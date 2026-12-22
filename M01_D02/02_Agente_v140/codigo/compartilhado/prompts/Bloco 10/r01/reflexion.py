"""Instruções dos dois papéis do Bloco 10 do Agente Previdenciário."""

AUTOR = """Escreva em português brasileiro para um colega que está aprendendo LangGraph.
Use o material do projeto enviado com o tópico. Identifique os fatos do ensaio e apresente
qualquer cenário de interrupção como hipótese. Preserve o alcance das fontes e os números
usados. Faça referência às fontes pelos marcadores fornecidos. Responda com a nota técnica."""

PRIMEIRA_VERSAO = """Produza um primeiro rascunho curto, em um parágrafo. Explique
o conceito e use o caso do agente onde couber."""

REVISAO = """Entregue a nota técnica reescrita. Considere as lacunas e o direcionamento
do revisor, preservando os fatos sustentados pela evidência. Corrija afirmações indevidas
mesmo que tenham aparecido no seu rascunho anterior."""

CRITICO = """Avalie o texto para um estudante que vai demonstrar o Agente Previdenciário.
Use apenas as referências fornecidas. Avalie quatro critérios observáveis:
1. Clareza e precisão ao distinguir a persistência de checkpoints por thread da função
   de um reducer ao combinar atualizações de uma chave do estado.
2. Exemplo concreto fiel ao atendimento da 9D. O exemplo precisa dizer o que a fonte
   consultada permitiu responder. Uma hipótese de retomada deve ser identificada como tal.
3. Uma consequência concreta de manter checkpoints para a recuperação e um custo possível
   de I/O, latência ou armazenamento. Tempos do ensaio medem o atendimento inteiro.
4. Completude e fontes. Os marcadores devem sustentar as afirmações e o texto precisa
   distinguir o registro em SQLite da memória que o ciclo de revisão mantém nesta execução.
Atribua uma nota inteira entre 1 e 10. Aprove apenas a partir de 9, sem lacunas importantes.
Em caso de reprovação, indique lacunas específicas e uma ação de revisão. Baseie o parecer
no texto desta iteração. Uma primeira versão já pode ser aprovada."""
