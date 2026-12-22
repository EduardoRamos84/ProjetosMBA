# Conferência de portabilidade e memória · v140

**Eduardo Andrade Ramos · M01.D02 · Instituto Infnet · 22/12/2026**

A distribuição parte da revisão de024fba do repositório ProjetosMBA. A consolidação do código, os ensaios locais e esta nota tiveram assistência de IA. A R4 acadêmica da pasta 04, o E3 e os documentos de avaliação foram preservados.

## Preservação dos notebooks

| Notebook | Células | Células de código | Controles de formulário |
| --- | ---: | ---: | ---: |
| Principal da pasta principal | 1.202 | 383 | 717 |
| Principal em codigo/v140 | 1.202 | 383 | 717 |
| Auxiliar da pasta auxiliar | 411 | 134 | 422 |
| Auxiliar em codigo/v140/validacao | 411 | 134 | 422 |

Foram conferidos os identificadores, a ordem, os tipos, os metadados das células e a quantidade de controles. Os dois principais e os dois auxiliares foram inicializados em processos locais separados. As dependências já estavam instaladas e o acesso aos provedores ficou desligado. A 40J foi aberta sem autorização de cobrança. Os auxiliares abriram a comparação J desativada, os painéis 40.6D a 40.6G e os quatro casos da 41.1.

## O que mudou

- As quatro entradas usam ProjetosMBA. A 41B e a 41.2 internas iniciam na v140. A configuração do índice nacional e o banco local deixaram de depender das pastas do autor.
- O Streamlit usa a pasta de código dos notebooks. A montagem preserva as 18 definições do grafo. A auditoria lê 26 células do principal interno. O identificador da tarefa acompanha a retomada de uma revisão humana mesmo após falha do especialista.
- A interface mantém fila, confirmação de UF, histórico e preferência entre conversas. Os dados do perfil local ficam separados do Colab e da R4.
- A cópia para avaliação exclui bancos pessoais, chaves, saídas de sessão e o MP4. Os três CSVs de custeio são reconstruídos sem perda e conferidos contra os resumos originais antes de entrar em uso.

## Evidências e alcance

A regressão local de memória, custeio e revisão de conversas passou nos 46 casos. Na reprodução dos cinco turnos da demonstração, o Bloco 40 recuperou o Distrito Federal após a pergunta sobre o histórico. A interface também vinculou o pedido de CNPJ ao mesmo ente. O procedimento verificou o destino da consulta, sem validar o número cadastral em serviço externo. A bateria inclui outros entes e situações ambíguas. As conversas particulares não acompanham o projeto.

Para repetir a verificação de integridade, use **python -B conferir_projeto.py** na pasta codigo. Os comandos de instalação e testes ficam no LEIA_ME. A conferência é local e não comprova disponibilidade de provedores, execução em nuvem ou equivalência de respostas de modelos externos.
