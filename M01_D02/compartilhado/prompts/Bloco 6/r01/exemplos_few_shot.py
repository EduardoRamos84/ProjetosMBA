"""Exemplos de decisão e de redação. As evidências de cada ente ficam nos arquivos de fontes."""

EXEMPLOS_ROTEAMENTO = """Pergunta: Como diferenciar previdência aberta e fechada?
Rota: direta
Pergunta: Quanto o município declarou no demonstrativo para os servidores ativos?
Rota: dados_ente
Pergunta: Em qual artigo da lei municipal aparece a cobrança?
Rota: legislacao
Pergunta: Qual contribuição está em vigor neste município?
Rota: legislacao
Pergunta: Qual o percentual patronal de um município, sem dizer a fonte?
Rota: direta"""

EXEMPLOS_RESPOSTA = {
    "direta": """Pergunta: Trabalho na prefeitura. Isso identifica meu regime?
Resposta: Preciso saber o tipo de vínculo. Para cargo efetivo, também importa
se há amparo pelo regime próprio do ente.""",
    "legislacao": """Pergunta: O artigo diz que a cobrança pode chegar a um limite.
Isso determina a cobrança daquele fundo?
Resposta: O trecho permite identificar um máximo. Para afirmar quanto foi
aplicado ao fundo, preciso de um documento que registre essa informação.""",
}
