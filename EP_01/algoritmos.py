from pathlib import Path
from random import Random
from timeit import Timer
import hashlib
import json
import platform

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


def gerar_sequencia(n=100, ausente=None, semente=42):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError('n deve ser um inteiro positivo.')
    sorteio = Random(semente)
    if ausente is None:
        ausente = sorteio.randint(1, n)
    if not isinstance(ausente, int) or isinstance(ausente, bool) or not 1 <= ausente <= n:
        raise ValueError('O ausente deve ser um inteiro entre 1 e n.')
    numeros = [valor for valor in range(1, n + 1) if valor != ausente]
    sorteio.shuffle(numeros)
    return numeros, ausente


def ausente_por_busca(numeros):
    for valor in range(1, len(numeros) + 2):
        if valor not in numeros:
            return valor


def ausente_por_conjunto(numeros):
    presentes = set(numeros)
    for valor in range(1, len(numeros) + 2):
        if valor not in presentes:
            return valor


def ausente_por_soma(numeros):
    n = len(numeros) + 1
    return n * (n + 1) // 2 - sum(numeros)


def ausente_por_xor(numeros):
    resultado = len(numeros) + 1
    for indice, valor in enumerate(numeros, start=1):
        resultado ^= indice ^ valor
    return resultado


def contar_caracteres(texto):
    frequencias = {}
    for caractere in texto:
        frequencias[caractere] = frequencias.get(caractere, 0) + 1
    return frequencias


def sao_anagramas(primeiro, segundo):
    return contar_caracteres(primeiro) == contar_caracteres(segundo)


def extrair_submatrizes(matriz, linhas, colunas):
    matriz = np.asarray(matriz)
    if matriz.ndim != 2:
        raise ValueError('A matriz deve ter duas dimensões.')
    if any(not isinstance(v, int) or isinstance(v, bool) for v in (linhas, colunas)):
        raise ValueError('As dimensões dos blocos devem ser inteiras.')
    n, m = matriz.shape
    if not (1 <= linhas <= n and 1 <= colunas <= m):
        raise ValueError('O bloco deve caber na matriz e ter dimensões positivas.')
    return np.stack([
        matriz[i:i + linhas, j:j + colunas]
        for i in range(n - linhas + 1)
        for j in range(m - colunas + 1)
    ])


def gerar_dados(n=1000, semente=42):
    return pd.Series(np.random.default_rng(semente).integers(0, 2000, n), name='valor')


def classificar_valor(valor):
    if valor > 1000:
        return 'High'
    if valor > 500:
        return 'Medium'
    return 'Low'


def classificar_com_apply(valores):
    return valores.apply(classificar_valor)


def classificar_com_select(valores):
    classes = np.select([valores > 1000, valores > 500], ['High', 'Medium'], default='Low')
    return pd.Series(classes, index=valores.index, name=valores.name)


def medir_tempos(metodos, entrada, repeticoes=7, chamadas=3):
    if repeticoes < 1 or chamadas < 1:
        raise ValueError('Repetições e chamadas devem ser positivas.')
    registros = []
    for funcao in metodos.values():
        funcao(entrada)
    for repeticao in range(1, repeticoes + 1):
        ordem = list(metodos.items())
        Random(repeticao).shuffle(ordem)
        for nome, funcao in ordem:
            segundos = Timer(lambda: funcao(entrada)).timeit(number=chamadas) / chamadas
            registros.append((nome, repeticao, chamadas, segundos))
    return pd.DataFrame(registros, columns=['metodo', 'repeticao', 'chamadas', 'segundos'])


def comparar_buscas(tamanhos=(10, 100, 1000, 3000), semente=42):
    metodos = {'busca': ausente_por_busca, 'conjunto': ausente_por_conjunto,
               'soma': ausente_por_soma, 'xor': ausente_por_xor}
    resultados = []
    for n in tamanhos:
        numeros, esperado = gerar_sequencia(n, ausente=n, semente=semente)
        if any(funcao(numeros) != esperado for funcao in metodos.values()):
            raise RuntimeError('Os métodos de busca discordam do resultado esperado.')
        tempos = medir_tempos(metodos, numeros)
        resultados.append(tempos.assign(problema='inteiro ausente', n=n))
    return pd.concat(resultados, ignore_index=True)


def comparar_classificacoes(tamanhos=(10, 100, 1000, 10000, 100000), semente=42):
    metodos = {'apply': classificar_com_apply, 'select': classificar_com_select}
    resultados = []
    for n in tamanhos:
        valores = gerar_dados(n, semente)
        pd.testing.assert_series_equal(metodos['apply'](valores), metodos['select'](valores))
        tempos = medir_tempos(metodos, valores)
        resultados.append(tempos.assign(problema='classificação', n=n))
    return pd.concat(resultados, ignore_index=True)


def plotar_tempos(tempos, destino):
    figura = Figure(figsize=(12, 4.8), layout='constrained')
    FigureCanvasAgg(figura)
    for eixo, (problema, grupo) in zip(figura.subplots(1, 2), tempos.groupby('problema')):
        for metodo, dados in grupo.groupby('metodo'):
            resumo = dados.groupby('n')['segundos'].agg(['median', 'min', 'max'])
            eixo.plot(resumo.index, resumo['median'] * 1000, marker='o', label=metodo)
            eixo.fill_between(resumo.index, resumo['min'] * 1000,
                              resumo['max'] * 1000, alpha=0.12)
        eixo.set(xscale='log', yscale='log', xlabel='n',
                 ylabel='Milissegundos por chamada', title=problema.capitalize())
        eixo.grid(alpha=0.25)
        eixo.legend()
    figura.suptitle('Mediana de 7 repetições · faixa: mínimo–máximo')
    figura.savefig(destino, dpi=160)


def demonstrar_algoritmos():
    numeros, esperado = gerar_sequencia(10, ausente=7)
    texto = ['# Saídas dos algoritmos', '', '## Inteiro ausente', '',
             f'Entrada: `{numeros}`. Intervalo: 1 a 10. Ausente esperado: {esperado}.', '',
             '| Método | Resultado |', '| --- | --- |']
    for funcao in (ausente_por_busca, ausente_por_conjunto, ausente_por_soma, ausente_por_xor):
        texto.append(f'| `{funcao.__name__}` | {funcao(numeros)} |')
    texto += ['', '## Anagramas', '', '| Primeiro | Segundo | São anagramas? |',
              '| --- | --- | --- |']
    for primeiro, segundo in [('listen', 'silent'), ('aabbcc', 'baccab'),
                              ('banana', 'abaann'), ('abc', 'abcd'), ('A', 'a')]:
        resposta = 'sim' if sao_anagramas(primeiro, segundo) else 'não'
        texto.append(f'| {primeiro} | {segundo} | {resposta} |')
    texto += ['', f"Frequências de `banana`: `{contar_caracteres('banana')}`.", '',
              '## Classificação', '', '| Valor | apply | select |', '| --- | --- | --- |']
    valores = pd.Series([0, 500, 501, 1000, 1001, 1999])
    for valor, apply, select in zip(valores, classificar_com_apply(valores),
                                   classificar_com_select(valores)):
        texto.append(f'| {valor} | {apply} | {select} |')
    matriz = np.array([[1, 2, 3, 3], [3, 4, 5, 2], [6, 7, 8, 9], [9, 10, 11, 2]])
    blocos = extrair_submatrizes(matriz, 3, 2)
    texto += ['', '## Submatrizes', '', 'Matriz de entrada:', '',
              '```text', str(matriz), '```', '',
              f'Blocos 3 × 2: {len(blocos)} = (4 − 3 + 1)(4 − 2 + 1).',
              'Ordem: percorre as colunas e depois avança uma linha. Índices começam em zero.', '']
    for indice, bloco in enumerate(blocos):
        i, j = divmod(indice, 3)
        texto += [f'Bloco {indice + 1}, origem ({i}, {j}):', '', '```text', str(bloco), '```', '']
    return '\n'.join(texto)


def gerar_artefatos(destino=None):
    destino = Path(destino) if destino is not None else Path(__file__).resolve().parent
    destino.mkdir(parents=True, exist_ok=True)
    tempos = pd.concat([comparar_buscas(), comparar_classificacoes()], ignore_index=True)
    (destino / 'resultados.md').write_text(demonstrar_algoritmos(), encoding='utf-8')
    tempos.to_csv(destino / 'tempos.csv', index=False)
    plotar_tempos(tempos, destino / 'desempenho.png')
    arquivos = ['resultados.md', 'tempos.csv', 'desempenho.png']
    registro = {
        'python': platform.python_version(), 'sistema': platform.system(),
        'arquitetura': platform.machine(),
        'versoes': {'numpy': np.__version__, 'pandas': pd.__version__,
                    'matplotlib': matplotlib.__version__},
        'semente': 42, 'repeticoes': 7, 'chamadas_por_repeticao': 3,
        'buscas_n': [10, 100, 1000, 3000],
        'classificacao_n': [10, 100, 1000, 10000, 100000],
        'ausente_no_benchmark': 'n; pior caso da busca por candidatos',
        'medicao': 'timeit; aquecimento; ordem alternada; geração e validação fora do tempo',
        'unidade_csv': 'segundos por chamada; média de 3 chamadas em cada repetição',
        'sha256_modulo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'sha256_artefatos': {
            nome: hashlib.sha256((destino / nome).read_bytes()).hexdigest()
            for nome in arquivos
        },
    }
    (destino / 'execucao.json').write_text(
        json.dumps(registro, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return destino


if __name__ == '__main__':
    print(f'Artefatos gerados em: {gerar_artefatos()}')
