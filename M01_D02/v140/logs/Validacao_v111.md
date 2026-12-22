# M01.D02 · Verificação da v111

**20/12/2026 · Fase 5 · Aula 7 · Auditoria Arquitetural Pattern-First · Rubrica 5.1**

[Principal, Bloco 34](https://colab.research.google.com/drive/1wInQZdcLcydZm1rp5wHG6-OzVX85D-KN#scrollTo=b34) · [Auxiliar, 34.1](https://colab.research.google.com/drive/1GSTjTTDVxFEahwcsDsvn4WqvRZrQT5Nu#scrollTo=lab34-1) · [Pasta](https://drive.google.com/drive/folders/1CPuIdyr8H8jVmYJl6lEjn6sqKq8c61tL) · [Referência preservada](https://github.com/EduardoRamos84/MBA/tree/5f90732f66afefe2748952879af92e114470e553/M01_D02/v110)

## Recorte e método

A referência foi a árvore da v110 no fechamento da Fase 4. Os 110 arquivos da versão foram conferidos contra os objetos Git dessa revisão. Os cadernos no Drive também foram comparados. As diferenças de fonte limitaram-se a espaços em branco e seleções dos formulários da última execução. Utilizou-se o código versionado para iniciar a v111, com reenvio da 33.14 desmarcado. As saídas do Colab permanecem nos originais [principal v110](https://colab.research.google.com/drive/1Oq2A1fSN9MEsbIoxAjy74VvixIQuO7QG) e [auxiliar v110](https://colab.research.google.com/drive/1uJzwLATQXSmHWSIcNOYvnKmZMB6dK0j6).

A versão externa, a identificação da montagem, os diretórios de escrita e os seletores foram atualizados. Os nomes internos herdados, inclusive `fontes_110.py`, continuam identificando componentes anteriores. Os relatórios históricos copiados em `logs` preservam seus nomes e datas originais. A pasta de execução do Colab e as conversas anteriores continuam em seus locais de origem.

## Resultado local

| Verificação | Resultado e alcance |
|---|---|
| Notebook principal | 696 células de origem mantidas na ordem, com os mesmos identificadores. A abertura e oito seções de leitura resultam em 705 células, 225 delas de código. |
| Notebook auxiliar | 122 células de origem mantidas na ordem. A seção 34.1 contém introdução, célula independente e interpretação. Total de 125 células, 40 de código. |
| Inventário | 18 decisões, D01 a D18. O exame da 34.1 encontrou 13 módulos, 42 definições e 6 relações de chamada selecionadas. As seções 34A a 34H, os destinos de navegação e os caminhos da revisão citada foram conferidos. |
| Bateria 21G | Igualdade das 57 perguntas por texto e posição. Rodadas com 11, 3, 6, 8, 6, 7, 7 e 9 perguntas. Nenhuma reenviada. |
| Sintaxe | 97 arquivos Python e 22 células do pacote de implantação compilados. Nas duas células com comandos especiais do Colab, verificou-se a parte Python separadamente. Os três arquivos de script JS/MJS passaram por verificação de sintaxe com Node. |
| Histórico e seleção | Ensaio isolado das funções de leitura, com o recibo real da v110 em diretório temporário e dois registros sintéticos para seleção de versão. Confirmaram-se as 8 execuções e 68 notas já registradas, a separação por lote e a leitura das origens v110 e v111. Sem chamada do SDK. |
| Integridade dos arquivos | Os 111 arquivos da v111 anteriores a este registro foram relidos por metadados no Drive e conferidos por SHA-256 com as cópias locais. |

## Como reproduzir a conferência estrutural

Com a pasta completa, abra a 34.1 ou execute `python -B v111/validacao/verificar_auditoria_111.py` a partir da pasta M01_D02. O roteiro utiliza a biblioteca padrão do Python. Ele inspeciona arquivos e ligações selecionadas. A identificação dos padrões depende também da análise escrita nas seções 34A a 34H.

## Limites

A v111 não foi executada no Colab nesta etapa. Não houve consultas previdenciárias, chamadas pagas, novo envio de notas ou testes do futuro Agent Router. O último atendimento dirigido do DS-05 permanece na v109. A [confirmação do lote v108 pela v110](https://github.com/EduardoRamos84/MBA/blob/5f90732f66afefe2748952879af92e114470e553/M01_D02/evidencias/langsmith/v110/recibo_33_14.json) prevalece sobre os registros parciais anteriores. A ressalva de produção da rubrica 4.6 continua vigente. A conclusão de cada rubrica e a nota acadêmica cabem ao professor.
