"""Episódio 3. Cada observação é uma tripla (x, y, rótulo)."""

import csv
from pathlib import Path

DADOS = [(-1, 1, 1), (0, 0, 1), (1, -1, 1), (1, 0, 0), (0, 1, 0)]
XOR = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
PASTA = Path(__file__).resolve().parent / "assets"


def escore(modelo, x, y):
    w1, w2, b = modelo
    return w1 * x + w2 * y + b


def prever(modelo, x, y):
    return int(escore(modelo, x, y) >= 0)


def solucao_analitica():
    """Orienta a normal para a classe 1 e escolhe o limiar intermediário."""
    superior = max(x + y for x, y, t in DADOS if t == 1)
    inferior = min(x + y for x, y, t in DADOS if t == 0)
    return -1, -1, (superior + inferior) / 2


def treinar(dados, limite=20):
    """Taxa unitária, ordem fixa e uma atualização a cada erro."""
    w1 = w2 = b = 0
    historico = []
    for epoca in range(1, limite + 1):
        ajustes = 0
        for x, y, t in dados:
            erro = t - prever((w1, w2, b), x, y)
            if erro:
                w1 += erro * x
                w2 += erro * y
                b += erro
                ajustes += 1
        erros = sum(prever((w1, w2, b), x, y) != t for x, y, t in dados)
        historico.append((epoca, ajustes, erros, w1, w2, b))
        if ajustes == 0:
            break
    return (w1, w2, b), historico


def salvar(nome, colunas, linhas):
    with (PASTA / nome).open("w", newline="", encoding="utf-8") as arquivo:
        tabela = csv.writer(arquivo, lineterminator="\n")
        tabela.writerow(colunas.split())
        tabela.writerows(linhas)


def ilustrar(analitico, aprendido):
    from matplotlib.figure import Figure

    figura = Figure(figsize=(11, 5.4), layout="constrained")
    esquerda, direita = figura.subplots(1, 2)
    for eixo, dados, titulo, limites in [
        (esquerda, DADOS, "Duas retas, cinco acertos", (-1.4, 1.4)),
        (direita, XOR, "XOR e o ponto médio comum", (-0.25, 1.25)),
    ]:
        eixo.set(xlim=limites, ylim=limites, xlabel="x", ylabel="y", aspect="equal")
        eixo.set_title(titulo, pad=14, weight="bold", color="#203f56")
        eixo.set_axisbelow(True)
        eixo.grid(color="#dce3e9")
        eixo.spines[["right", "top"]].set_visible(False)
        for classe, cor, forma in [(1, "#005ba1", "o"), (0, "#b84406", "s")]:
            pontos = [(x, y) for x, y, t in dados if t == classe]
            eixo.scatter(*zip(*pontos), color=cor, marker=forma, s=95, zorder=4,
                         label=f"Classe {classe}")
            if eixo is direita:
                eixo.plot(*zip(*pontos), color=cor, linestyle="--")
    for (w1, w2, b), estilo, nome in [
        (analitico, "-", "Analítica"), (aprendido, "--", "Aprendida")
    ]:
        xs = esquerda.get_xlim()
        esquerda.plot(xs, [-(w1*x + b)/w2 for x in xs], estilo,
                      color="#203f56", label=nome)
    esquerda.scatter(0.5, 0, marker="D", s=55, color="#897009", zorder=5)
    esquerda.annotate("(1/2, 0)", (0.5, 0), (0.54, 0.16))
    direita.scatter(0.5, 0.5, marker="x", color="black", s=85, zorder=5)
    direita.annotate("(1/2, 1/2)", (0.5, 0.5), (0.57, 0.47))
    for eixo in (esquerda, direita):
        eixo.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13),
                    ncol=4, frameon=False, fontsize=9)
    figura.savefig(PASTA / "geometria.png", dpi=170)


def executar():
    PASTA.mkdir(exist_ok=True)
    analitico = solucao_analitica()
    aprendido, treino = treinar(DADOS)
    ultimo, falha = treinar(XOR)
    resultados = []
    for nome, modelo, dados in [
        ("analitico", analitico, DADOS),
        ("aprendido", aprendido, DADOS),
        ("xor", ultimo, XOR),
    ]:
        for i, (x, y, t) in enumerate(dados, 1):
            resultados.append((nome, i, x, y, t, escore(modelo, x, y), prever(modelo, x, y)))
        acertos = sum(prever(modelo, x, y) == t for x, y, t in dados)
        print(f"{nome} {modelo} — {acertos}/{len(dados)} acertos")
    salvar("previsoes.csv", "modelo i x y rotulo escore previsao", resultados)
    salvar("historico.csv", "conjunto epoca ajustes erros_finais w1 w2 b",
           [(nome, *linha) for nome, serie in [("artigo", treino), ("xor", falha)]
            for linha in serie])
    ilustrar(analitico, aprendido)


if __name__ == "__main__":
    executar()
