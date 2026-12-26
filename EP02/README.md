# Episódio 2 — Perceptrons, regressão logística e modelagem preditiva

Estudo histórico e matemático do perceptron, de seu teorema de convergência e da regressão logística em dados separáveis. A nota demonstra o exercício 4.14 de Bishop, explora a geometria das fronteiras de decisão, o problema XOR e suas aplicações à modelagem preditiva.

A versão em português adapta integralmente a nota originalmente publicada em inglês no projeto Computer Science, conservando as demonstrações, os exemplos numéricos e as referências bibliográficas. A gravação original, em inglês, está disponível no [YouTube (AI Talks)](https://www.youtube.com/watch?v=hxrooUrWyNA).

| Arquivo | Conteúdo |
| --- | --- |
| [perceptrons_e_regressao_logistica.pdf](perceptrons_e_regressao_logistica.pdf) | Nota técnica em português |
| [perceptrons_e_regressao_logistica.tex](perceptrons_e_regressao_logistica.tex) | Fonte LaTeX |
| [figures/](figures/) | Cinco figuras com legendas e rótulos em português |
| [algoritmos.py](algoritmos.py) | Implementações do perceptron e da regressão logística; experimentos reproduzíveis |
| [artefatos/](artefatos/) | Resultados dos experimentos em PNG, CSV e JSON |
| [gerar_figuras.py](gerar_figuras.py) | Código para reproduzir as figuras |
| [requirements.txt](requirements.txt) | Dependências para reproduzir as figuras |

## Reprodução

A partir deste diretório:

```sh
python -m pip install -r requirements.txt
python algoritmos.py
python gerar_figuras.py
latexmk -xelatex perceptrons_e_regressao_logistica.tex
```

O PDF pode ser compilado diretamente com as figuras fornecidas. Os títulos das obras citadas foram mantidos no idioma original para facilitar a identificação das referências.

## Experimentos computacionais

Em amostras sintéticas, com inicialização nula e ordem fixa, o perceptron faz correções unitárias quando o escore com sinal é menor ou igual a zero. A regressão logística usa descenso do gradiente em lote completo, com perda média e regularização L2 opcional de todos os coeficientes. A coluna constante, quando necessária, é fornecida explicitamente na matriz de atributos.

| Experimento | Resultado | Artefatos |
| --- | --- | --- |
| Convergência do perceptron | 6 correções (limite de Novikoff: 17); terceira época sem correções | [CSV](artefatos/convergencia_perceptron.csv), [gráfico](artefatos/convergencia.png) |
| Regressão logística em dados separáveis | Após 20.000 iterações, norma 8,912 sem L2 e 1,543 com L2 = 0,1; ambas com 100% de acurácia de treinamento | [CSV](artefatos/convergencia_logistica.csv), [fronteiras](artefatos/fronteiras_separaveis.png) |
| XOR | Ambos os modelos: 50% sem interação; 100% com o atributo ab. O perceptron realiza 400 correções em 100 épocas sem interação, e 29 com a representação ampliada | [previsões](artefatos/xor_previsoes.csv), [histórico](artefatos/xor_convergencia.csv), [gráfico](artefatos/xor.png) |

Os [dados separáveis](artefatos/dados_convergencia.csv) e os [resultados completos](artefatos/resultados.json) permitem verificar os números. Os gráficos ilustram resultados em amostras de treinamento, não desempenho de generalização. A divergência assintótica da norma logística sem regularização é demonstrada no PDF; o experimento ilustra a tendência em um número finito de iterações. O resultado de 50% no XOR refere-se à inicialização e à ordem utilizadas, não a um limite universal de acurácia para classificadores afins.

### Funções do módulo

| Função | Finalidade |
| --- | --- |
| `sigmoide`, `prever` | Probabilidades logísticas e classificação por escore |
| `perda_logistica`, `gradiente_logistico` | Função objetivo e gradiente |
| `perceptron`, `regressao_logistica` | Treinamento a partir de pesos nulos e registro das métricas |
| `limite_erros` | Limite teórico de Novikoff para separador fornecido |
| `atributos_xor` | Representação afim, com ou sem termo de interação |
| `experimento_convergencia`, `experimento_xor` | Experimentos e geração de artefatos |
| `verificar`, `executar` | Verificações numéricas e execução completa |

A execução verifica a estabilidade da sigmoide, o gradiente por diferenças finitas, o limite de correções e os comportamentos esperados dos modelos. Não utiliza bibliotecas de aprendizado de máquina.

