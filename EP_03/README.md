# Episódio 3 — O perceptron de um único neurônio no plano

Duas retas classificam corretamente os cinco pontos da [nota de aula](perceptron.pdf). Por que elas discordam sobre o ponto $(1/2,0)$?

![Comparação das fronteiras e das diagonais do XOR](assets/geometria.png)

## Três experimentos

1. A solução analítica compara a soma das coordenadas com $1/2$. Os pesos são $(-1,-1)$ e o viés é $1/2$. A margem vale $1/(2\sqrt{2})$.
2. O treinamento começa com pesos e viés nulos. Para cada exemplo na ordem da Tabela 1, calculamos o erro $e=t-a$ e somamos $e(x,y,1)$ a $(w_1,w_2,b)$. A taxa de aprendizagem é 1. A segunda época termina sem erros de classificação e a terceira confirma a convergência sem ajustes. Os pesos são os mesmos da solução analítica, mas o viés é zero. A reta passa pelos três círculos e a margem é nula.
3. No XOR, o rótulo é 1 quando as entradas binárias diferem. O último modelo acerta 2 de 4 pontos após 20 épocas. A impossibilidade de separar as classes por uma reta decorre das diagonais no gráfico. O escore no centro é a média dos escores nas extremidades de cada diagonal. Pelos círculos, essa média teria de ser não negativa. Pelos quadrados, teria de ser negativa. As duas condições são incompatíveis.

No losango do painel esquerdo, a solução analítica dá escore zero e prevê 1 pela convenção da Eq. (4). A reta aprendida dá escore $-1/2$ e prevê 0. Os cinco rótulos de treinamento permitem ambas as soluções.

## Reprodução

Na pasta deste episódio, com Python 3.11 ou superior e um ambiente virtual ativo, execute

```bash
python -m pip install -r requirements.txt
python perceptron.py
```

O [módulo](perceptron.py) regenera a [figura](assets/geometria.png), as [previsões por ponto](assets/previsoes.csv) e o [histórico por época](assets/historico.csv). A coluna `ajustes` conta as atualizações durante a passagem pelos dados. A coluna `erros_finais` avalia todos os pontos com os parâmetros ao fim da época.

| Função | Resultado |
| --- | --- |
| `escore`, `prever` | Soma ponderada com viés e respectiva classe. |
| `solucao_analitica` | Pesos e viés calculados pelas somas extremas das classes. |
| `treinar` | Parâmetros finais e histórico de ajustes. |
| `salvar`, `ilustrar` | Tabelas CSV e gráfico comparativo. |
| `executar` | Execução dos três experimentos e geração dos arquivos. |

O [fonte LaTeX](perceptron.tex) inclui as figuras em TikZ. Para recompilar a nota e resolver as referências cruzadas, execute `pdflatex perceptron.tex` duas vezes.
