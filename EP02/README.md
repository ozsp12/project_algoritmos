# Episódio 2 — Perceptrons, regressão logística e modelagem preditiva

Estudo histórico e matemático do perceptron, de seu teorema de convergência e da regressão logística em dados separáveis. A nota demonstra o exercício 4.14 de Bishop, explora a geometria das fronteiras de decisão, o problema XOR e suas aplicações à modelagem preditiva.

A versão em português adapta integralmente a nota originalmente publicada em inglês no projeto Computer Science, conservando as demonstrações, os exemplos numéricos e as referências bibliográficas. A gravação original, em inglês, está disponível no [YouTube (AI Talks)](https://www.youtube.com/watch?v=hxrooUrWyNA).

| Arquivo | Conteúdo |
| --- | --- |
| [perceptrons_e_regressao_logistica.pdf](perceptrons_e_regressao_logistica.pdf) | Nota técnica em português |
| [perceptrons_e_regressao_logistica.tex](perceptrons_e_regressao_logistica.tex) | Fonte LaTeX |
| [figures/](figures/) | Cinco figuras com legendas e rótulos em português |
| [gerar_figuras.py](gerar_figuras.py) | Código para reproduzir as figuras |
| [requirements.txt](requirements.txt) | Dependências para reproduzir as figuras |
| [perceptrons_e_regressao_logistica_source.zip](perceptrons_e_regressao_logistica_source.zip) | Fonte LaTeX, figuras e código de geração |

## Reprodução

A partir deste diretório:

```sh
python -m pip install -r requirements.txt
python gerar_figuras.py
latexmk -xelatex perceptrons_e_regressao_logistica.tex
```

O PDF pode ser compilado diretamente com as figuras fornecidas. Os títulos das obras citadas foram mantidos no idioma original para facilitar a identificação das referências.
