"""Perceptron, regressão logística e experimentos do episódio 2."""
from dataclasses import dataclass
from pathlib import Path
import csv
import json

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


@dataclass
class Resultado:
    pesos: np.ndarray
    historico: list[dict]
    iteracoes: int
    correcoes: int | None = None
    separou: bool | None = None


def _dados(X, t):
    X = np.asarray(X, dtype=float)
    t = np.asarray(t, dtype=float)
    if X.ndim != 2 or X.shape[0] == 0 or X.shape[1] == 0:
        raise ValueError("X deve ser uma matriz não vazia.")
    if t.shape != (len(X),) or not np.isin(t, [0, 1]).all():
        raise ValueError("t deve conter um rótulo binário por observação.")
    if not np.isfinite(X).all():
        raise ValueError("Os atributos devem ser finitos.")
    return X, t


def sigmoide(s):
    """Sigmoide numericamente estável, inclusive para escores extremos."""
    return np.exp(-np.logaddexp(0, -np.asarray(s, dtype=float)))


def prever(X, pesos):
    """Classificação por escore linear; empates recebem classe 1."""
    return (np.asarray(X) @ pesos >= 0).astype(int)


def perda_logistica(X, t, pesos, l2=0.0):
    """Log-verossimilhança negativa média mais l2 * ||w||² / 2."""
    X, t = _dados(X, t)
    if not np.isfinite(l2) or l2 < 0:
        raise ValueError("l2 deve ser finito e não negativo.")
    margens = (2 * t - 1) * (X @ pesos)
    return float(np.logaddexp(0, -margens).mean() + l2 * (pesos @ pesos) / 2)


def gradiente_logistico(X, t, pesos, l2=0.0):
    """Gradiente analítico da perda logística regularizada."""
    X, t = _dados(X, t)
    if not np.isfinite(l2) or l2 < 0:
        raise ValueError("l2 deve ser finito e não negativo.")
    return X.T @ (sigmoide(X @ pesos) - t) / len(X) + l2 * pesos


def _metricas(X, t, w, logistica=False):
    margens = (2 * t - 1) * (X @ w)
    valores = {
        "norma": float(np.linalg.norm(w)),
        "margem_minima": float(margens.min()),
        "acuracia": float(np.mean(prever(X, w) == t)),
    }
    if logistica:
        valores["perda_media"] = float(np.logaddexp(0, -margens).mean())
    return valores


def perceptron(X, t, max_epocas=100):
    """Correção unitária do perceptron; cada empate também gera correção.

    A matriz X contém a representação escolhida, incluindo a coluna
    constante se o problema tiver intercepto. A ordem das linhas é fixa.
    """
    X, t = _dados(X, t)
    if not isinstance(max_epocas, int) or max_epocas < 1:
        raise ValueError("max_epocas deve ser inteiro positivo.")
    y = 2 * t - 1
    w = np.zeros(X.shape[1])
    correcoes = 0
    historico = [{"epoca": 0, "correcoes_total": 0,
                  "correcoes_epoca": 0, **_metricas(X, t, w)}]
    for epoca in range(1, max_epocas + 1):
        erros = 0
        for z, yi in zip(X, y):
            if yi * (w @ z) <= 0:
                w += yi * z
                erros += 1
        correcoes += erros
        historico.append({"epoca": epoca, "correcoes_total": correcoes,
                          "correcoes_epoca": erros, **_metricas(X, t, w)})
        if erros == 0:
            return Resultado(w, historico, epoca, correcoes, True)
    return Resultado(w, historico, max_epocas, correcoes,
                     bool(np.all(y * (X @ w) > 0)))


def regressao_logistica(X, t, taxa=0.5, iteracoes=20000, l2=0.0,
                       checkpoints=None):
    """Descenso do gradiente em lote completo, a partir de pesos nulos.

    Penaliza todos os coeficientes, incluindo eventual intercepto em X.
    Os checkpoints controlam apenas o registro, nunca as atualizações.
    """
    X, t = _dados(X, t)
    if not np.isfinite(taxa) or taxa <= 0 or not np.isfinite(l2) or l2 < 0:
        raise ValueError("taxa deve ser positiva e l2 não negativo, ambos finitos.")
    if not isinstance(iteracoes, int) or iteracoes < 1:
        raise ValueError("iteracoes deve ser inteiro positivo.")
    w = np.zeros(X.shape[1])
    registros = set(range(iteracoes + 1)) if checkpoints is None else set(checkpoints)
    registros.update((0, iteracoes))
    historico = []
    for k in range(iteracoes + 1):
        grad = X.T @ (sigmoide(X @ w) - t) / len(X) + l2 * w
        if k in registros:
            m = _metricas(X, t, w, logistica=True)
            historico.append({"iteracao": k, **m,
                              "objetivo": m["perda_media"] + l2 * m["norma"]**2 / 2,
                              "norma_gradiente": float(np.linalg.norm(grad))})
        if k < iteracoes:
            w -= taxa * grad
    return Resultado(w, historico, iteracoes)


def limite_erros(X, t, separador):
    """Limite de Novikoff rho_max²/gamma² para um separador de referência."""
    X, t = _dados(X, t)
    a = np.asarray(separador, dtype=float)
    if a.shape != (X.shape[1],) or not np.isfinite(a).all() or np.linalg.norm(a) == 0:
        raise ValueError("Separador deve ser um vetor finito não nulo.")
    a = a / np.linalg.norm(a)
    gamma = float(np.min((2 * t - 1) * (X @ a)))
    if gamma <= 0:
        raise ValueError("O vetor fornecido não separa estritamente os dados.")
    rho = float(np.linalg.norm(X, axis=1).max())
    return {"rho_max": rho, "gamma": gamma, "limite": (rho / gamma)**2}


def atributos_xor(X, interacao=False):
    """Representação afim (1, a, b), opcionalmente ampliada com ab."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or X.shape[1] != 2:
        raise ValueError("X precisa conter as duas entradas a e b.")
    colunas = [np.ones(len(X)), X[:, 0], X[:, 1]]
    if interacao:
        colunas.append(X[:, 0] * X[:, 1])
    return np.column_stack(colunas)


def _csv(path, linhas):
    with path.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)


def _figura(path, fig):
    FigureCanvasAgg(fig)
    fig.savefig(path, dpi=180, facecolor="white", bbox_inches="tight")


def _checkpoints(n):
    return np.unique(np.r_[0, np.geomspace(1, n, 250).astype(int)])


def experimento_convergencia(saida):
    """Compara as correções finitas e as trajetórias logísticas com e sem L2."""
    X = np.array([[1, 4], [1, -1], [1, -2], [1, 0], [2, 2],
                  [-1, 0], [-1, 3], [-2, -2]], dtype=float)
    t = np.array([1, 1, 1, 1, 1, 0, 0, 0])
    a = np.array([1., 0.])
    # A restrição do ponto (1,0) impõe w_1 >= 1. (1,0) é viável e de norma mínima.
    bound = limite_erros(X, t, a)
    p = perceptron(X, t)
    lj = regressao_logistica(X, t, checkpoints=_checkpoints(20000))
    lr = regressao_logistica(X, t, l2=.1, checkpoints=_checkpoints(20000))
    assert p.separou and p.correcoes <= bound["limite"] + 1e-10
    assert p.historico[-1]["correcoes_epoca"] == 0
    assert lj.historico[-1]["acuracia"] == lr.historico[-1]["acuracia"] == 1
    assert lj.historico[-1]["norma"] > lr.historico[-1]["norma"]
    assert lr.historico[-1]["norma_gradiente"] < 1e-9
    assert lj.historico[-1]["perda_media"] < lj.historico[0]["perda_media"]
    _csv(saida / "dados_convergencia.csv", [
        {"x1": x[0], "x2": x[1], "t": int(y)} for x, y in zip(X, t)])
    _csv(saida / "convergencia_perceptron.csv", p.historico)
    _csv(saida / "convergencia_logistica.csv", [
        {"modelo": modelo, **h} for modelo, r in [
            ("sem_regularizacao", lj), ("l2_0.1", lr)] for h in r.historico])
    fig = Figure(figsize=(12, 7.5), layout="constrained")
    axs = fig.subplots(2, 2)
    ax = axs[0, 0]
    h = p.historico[1:]
    ax.bar([r["epoca"] for r in h], [r["correcoes_epoca"] for r in h], color="#225c96")
    ax.set(xlabel="Época", ylabel="Correções", title="Perceptron: correções por época")
    ax.set_xticks([r["epoca"] for r in h])
    ax.text(.97, .95, f"Total: {p.correcoes} | limite: {bound['limite']:.0f}",
            transform=ax.transAxes, ha="right", va="top")
    for label, r, cor in [("Sem regularização", lj, "#225c96"), ("L2 = 0,1", lr, "#b15e32")]:
        h = r.historico[1:]
        k = [r0["iteracao"] for r0 in h]
        axs[0, 1].semilogx(k, [r0["norma"] for r0 in h], label=label, color=cor)
        axs[1, 0].loglog(k, [r0["perda_media"] for r0 in h], label=label, color=cor)
        axs[1, 1].semilogx(k, [r0["margem_minima"] for r0 in h], label=label, color=cor)
    axs[0, 1].set(xlabel="Iteração", ylabel="Norma dos pesos", title="Regressão logística: norma")
    axs[1, 0].set(xlabel="Iteração", ylabel="Perda média sem penalidade", title="Verossimilhança: perda de treinamento")
    axs[1, 1].axhline(0, color="gray", ls=":", lw=1)
    axs[1, 1].set(xlabel="Iteração", ylabel="Menor escore com sinal", title="Margens: separação quando positivas")
    for ax in axs.flat:
        ax.grid(alpha=.2)
    for ax in (axs[0, 1], axs[1, 0], axs[1, 1]):
        ax.legend()
    fig.suptitle("Convergência em dados estritamente separáveis", fontsize=17, weight="bold")
    _figura(saida / "convergencia.png", fig)
    fig = Figure(figsize=(7.5, 6), layout="constrained")
    ax = fig.subplots()
    for classe, cor, marcador in [(0, "#b15e32", "s"), (1, "#225c96", "o")]:
        ax.scatter(*X[t == classe].T, c=cor, marker=marcador, s=65, label=f"Classe {classe}", zorder=5)
    x, y = np.meshgrid(np.linspace(-2.6, 2.6, 250), np.linspace(-4.6, 4.6, 250))
    for w, cor, estilo, legenda in [
        (p.pesos, "#225c96", "--", "Perceptron"), (lj.pesos, "#16867d", "-", "Logística sem L2"),
        (a, "#242424", ":", "Margem máxima (referência)")]:
        ax.contour(x, y, w[0]*x+w[1]*y, levels=[0], colors=[cor], linestyles=[estilo], linewidths=2)
        ax.plot([], [], color=cor, ls=estilo, label=legenda)
    ax.set(xlabel="Atributo x₁", ylabel="Atributo x₂", title="Separadores encontrados", xlim=(-2.6, 2.6), ylim=(-4.6, 4.6))
    ax.set_aspect("equal"); ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), fontsize=9); ax.grid(alpha=.2)
    _figura(saida / "fronteiras_separaveis.png", fig)
    return {"referencia": bound, "perceptron": {
        "pesos": p.pesos.tolist(), "epocas": p.iteracoes, "correcoes": p.correcoes,
        "separou": p.separou, **p.historico[-1]},
        "logistica_sem_l2": {"pesos": lj.pesos.tolist(), **lj.historico[-1],
                            "cosseno_com_margem_maxima": float(lj.pesos @ a / np.linalg.norm(lj.pesos))},
        "logistica_l2": {"pesos": lr.pesos.tolist(), **lr.historico[-1]},
        "taxa": .5, "iteracoes": 20000, "l2": .1}


def experimento_xor(saida):
    """Treina os dois algoritmos antes e depois da inclusão da interação ab."""
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
    t = np.array([0, 1, 1, 0])
    resultados, linhas, historico = {}, [], []
    fig = Figure(figsize=(10, 8), layout="constrained")
    axs = fig.subplots(2, 2)
    a, b = np.meshgrid(np.linspace(-.12, 1.12, 250), np.linspace(-.12, 1.12, 250))
    grade = np.column_stack([a.ravel(), b.ravel()])
    for i, interacao in enumerate([False, True]):
        Z = atributos_xor(X, interacao)
        p = perceptron(Z, t, max_epocas=100)
        lr = regressao_logistica(Z, t, taxa=.5, iteracoes=10000,
                                 checkpoints=_checkpoints(10000))
        assert p.separou == interacao
        assert lr.historico[-1]["acuracia"] == (1 if interacao else .5)
        if interacao:
            assert p.correcoes <= limite_erros(Z, t, [-.75, 1, 1, -2])["limite"] + 1e-10
        else:
            assert np.allclose(lr.pesos, 0)
        nome = "com_interacao" if interacao else "sem_interacao"
        for j, (algoritmo, r) in enumerate([("perceptron", p), ("logistica", lr)]):
            score = Z @ r.pesos
            pred = prever(Z, r.pesos)
            chave = f"{algoritmo}_{nome}"
            resultados[chave] = {"pesos": r.pesos.tolist(), "iteracoes": r.iteracoes,
                                 "correcoes": r.correcoes, "separacao_estrita": bool(np.all((2*t-1)*score > 0)),
                                 "acuracia": float(np.mean(pred == t))}
            if algoritmo == "logistica":
                resultados[chave]["perda_media"] = perda_logistica(Z,t,r.pesos)
            for k, (x, y) in enumerate(X):
                linhas.append({"modelo": algoritmo, "representacao": nome, "a": int(x), "b": int(y),
                              "t": int(t[k]), "escore": float(score[k]), "classe_prevista": int(pred[k]),
                              "probabilidade_classe_1": float(sigmoide(score[k])) if algoritmo == "logistica" else ""})
            for h in r.historico:
                historico.append({"modelo": algoritmo,"representacao": nome,
                                  "passo": h.get("epoca", h.get("iteracao")), "norma": h["norma"],
                                  "margem_minima": h["margem_minima"], "acuracia": h["acuracia"],
                                  "perda_media": h["perda_media"] if algoritmo == "logistica" else "",
                                  "correcoes_epoca": h.get("correcoes_epoca", "")})
            ax = axs[i, j]
            s = (atributos_xor(grade, interacao) @ r.pesos).reshape(a.shape)
            ax.contourf(a, b, (s >= 0).astype(float), levels=[-.5, .5, 1.5],
                        colors=["#fae6db", "#e1edf9"])
            if s.min() < 0 < s.max():
                ax.contour(a, b, s, levels=[0], colors=["#17253a"], linewidths=1.5)
            for classe, cor, m in [(0,"#b15e32","s"),(1,"#225c96","o")]:
                ax.scatter(*X[t == classe].T, c=cor, marker=m, s=80, edgecolors="white", label=f"Classe {classe}")
            for k,(x,y) in enumerate(X):
                ax.annotate(f"prev.: {pred[k]}",(x,y),xytext=(7 if x==0 else -7,8 if y==0 else -15),textcoords="offset points",ha="left" if x==0 else "right",fontsize=9)
            ax.set(xlim=(-.12,1.12),ylim=(-.12,1.12),xticks=[0,1],yticks=[0,1],xlabel="a",ylabel="b",
                   title=f"{'Perceptron' if algoritmo == 'perceptron' else 'Regressão logística'} • {'com' if interacao else 'sem'} interação\nAcurácia: {np.mean(pred==t):.0%}")
            ax.set_aspect("equal"); ax.grid(alpha=.2)
            if i==0 and j==0:
                ax.legend(loc="center", fontsize=9)
    fig.suptitle("XOR: a representação pode restaurar a separabilidade", fontsize=16, weight="bold")
    _figura(saida / "xor.png", fig)
    _csv(saida / "xor_previsoes.csv", linhas)
    _csv(saida / "xor_convergencia.csv", historico)
    return resultados


def verificar():
    """Verifica estabilidade numérica e gradiente por diferenças finitas."""
    assert np.isfinite(sigmoide([-1000,0,1000])).all()
    assert np.allclose(sigmoide([-1000,0,1000]), [0,.5,1])
    X = np.array([[1.,-2.],[1.,1.],[1.,3.]])
    t = np.array([0,1,1])
    w = np.array([.3,-.7])
    for l2 in (0.,.1):
        erro = 1e-6
        numerico = np.array([(perda_logistica(X,t,w+erro*e,l2)-perda_logistica(X,t,w-erro*e,l2))/(2*erro)
                             for e in np.eye(len(w))])
        assert np.allclose(numerico, gradiente_logistico(X,t,w,l2), atol=1e-8)
    assert np.isfinite(perda_logistica(np.array([[1000.],[-1000.]]), [0,1], np.array([1.])))
    for a in [np.array([[-1.], [1.]]), np.array([[1.], [-1.]])]:
        r = perceptron(a, (a[:, 0] > 0).astype(int))
        assert r.separou and r.correcoes == 1


def executar(saida=None):
    """Executa os experimentos, valida as propriedades e grava PNG, CSV e JSON."""
    verificar()
    saida = Path(saida) if saida is not None else Path(__file__).resolve().parent / "artefatos"
    saida.mkdir(parents=True, exist_ok=True)
    resultados = {"convergencia": experimento_convergencia(saida),
                  "xor": experimento_xor(saida), "verificacoes": "aprovadas",
                  "numpy": np.__version__}
    (saida / "resultados.json").write_text(json.dumps(resultados, indent=2, ensure_ascii=False)+"\n",
                                           encoding="utf-8")
    print(json.dumps(resultados, indent=2, ensure_ascii=False))
    return resultados


if __name__ == "__main__":
    executar()
