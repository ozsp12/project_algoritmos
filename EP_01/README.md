# Episódio 1

Inteiro ausente, anagramas, submatrizes e classificação de dados: exemplos curtos
para discutir correção, representação e desempenho de algoritmos.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| [algoritmos.py](algoritmos.py) | Implementações e geração dos artefatos. |
| [requirements.txt](requirements.txt) | Versões das dependências usadas. |
| [resultados.md](resultados.md) | Entradas e saídas dos quatro temas, incluindo as seis submatrizes. |
| [desempenho.png](desempenho.png) | Comparações de tempo: buscas e classificação. |
| [tempos.csv](tempos.csv) | Medições individuais que geram o gráfico. |
| [execucao.json](execucao.json) | Ambiente, parâmetros e hashes do módulo e dos artefatos. |

## Executar

Com Python 3.11 ou superior, execute nesta pasta, preferencialmente em um ambiente
virtual. O segundo comando regenera os quatro artefatos, substituindo os existentes.
Importar o módulo não gera arquivos nem executa experimentos.

```bash
python -m pip install -r requirements.txt
python algoritmos.py
```

## Funções

| Função | Entrada → saída |
| --- | --- |
| `gerar_sequencia` | n, ausente opcional e semente → lista embaralhada e ausente. |
| `ausente_por_busca` | Lista → ausente, procurando cada candidato na lista. |
| `ausente_por_conjunto` | Lista → ausente, consultando um conjunto. |
| `ausente_por_soma` | Lista → ausente, pela diferença de somas. |
| `ausente_por_xor` | Lista → ausente, por cancelamento com XOR. |
| `contar_caracteres` | Texto → dicionário de frequências. |
| `sao_anagramas` | Dois textos → booleano. |
| `extrair_submatrizes` | Matriz, linhas e colunas do bloco → array de blocos copiados. |
| `gerar_dados` | Tamanho e semente → Series de inteiros de 0 a 1999. |
| `classificar_valor` | Número → Low (≤500), Medium (≤1000) ou High (>1000). |
| `classificar_com_apply` | Series numérica → Series de classes. |
| `classificar_com_select` | Series numérica → mesmas classes, usando NumPy. |
| `medir_tempos` | Métodos e entrada → DataFrame de tempos por chamada. |
| `comparar_buscas` | Tamanhos e semente → medições dos quatro métodos. |
| `comparar_classificacoes` | Tamanhos e semente → medições de apply e select. |
| `plotar_tempos` | DataFrame de tempos e caminho → arquivo PNG. |
| `demonstrar_algoritmos` | Sem argumentos → texto Markdown com exemplos calculados. |
| `gerar_artefatos` | Pasta opcional → grava os quatro artefatos e retorna a pasta. |

As buscas pressupõem uma lista de inteiros Python distintos de 1 a n, com
exatamente um ausente e n = tamanho da lista + 1; não validam essa hipótese.
Anagramas distinguem maiúsculas, espaços e formas Unicode. A classificação recebe
Series numéricas sem valores ausentes. Submatrizes exigem blocos positivos que
caibam na matriz; o resultado mantém o dtype da entrada.

O benchmark confere as respostas antes de medir, aquece as funções e alterna sua
ordem. São sete repetições de três chamadas: o gráfico mostra a mediana e a faixa
mínimo–máximo, não um intervalo de confiança. Nas buscas, o ausente é n, o pior
caso da busca por candidatos; na classificação, n é o número de valores. Geração
de dados e validação ficam fora da medição. Os tempos dependem da máquina e não
estabelecem um vencedor universal. Os dados usam semente fixa; os tempos variam.

![Comparações de desempenho](desempenho.png)

Referências gerais: [bibliografia do projeto](../bibliografia/README.md).
