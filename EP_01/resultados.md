# Saídas dos algoritmos

## Inteiro ausente

Entrada: `[4, 8, 9, 5, 10, 3, 6, 1, 2]`. Intervalo: 1 a 10. Ausente esperado: 7.

| Método | Resultado |
| --- | --- |
| `ausente_por_busca` | 7 |
| `ausente_por_conjunto` | 7 |
| `ausente_por_soma` | 7 |
| `ausente_por_xor` | 7 |

## Anagramas

| Primeiro | Segundo | São anagramas? |
| --- | --- | --- |
| listen | silent | sim |
| aabbcc | baccab | sim |
| banana | abaann | sim |
| abc | abcd | não |
| A | a | não |

Frequências de `banana`: `{'b': 1, 'a': 3, 'n': 2}`.

## Classificação

| Valor | apply | select |
| --- | --- | --- |
| 0 | Low | Low |
| 500 | Low | Low |
| 501 | Medium | Medium |
| 1000 | Medium | Medium |
| 1001 | High | High |
| 1999 | High | High |

## Submatrizes

Matriz de entrada:

```text
[[ 1  2  3  3]
 [ 3  4  5  2]
 [ 6  7  8  9]
 [ 9 10 11  2]]
```

Blocos 3 × 2: 6 = (4 − 3 + 1)(4 − 2 + 1).
Ordem: percorre as colunas e depois avança uma linha. Índices começam em zero.

Bloco 1, origem (0, 0):

```text
[[1 2]
 [3 4]
 [6 7]]
```

Bloco 2, origem (0, 1):

```text
[[2 3]
 [4 5]
 [7 8]]
```

Bloco 3, origem (0, 2):

```text
[[3 3]
 [5 2]
 [8 9]]
```

Bloco 4, origem (1, 0):

```text
[[ 3  4]
 [ 6  7]
 [ 9 10]]
```

Bloco 5, origem (1, 1):

```text
[[ 4  5]
 [ 7  8]
 [10 11]]
```

Bloco 6, origem (1, 2):

```text
[[ 5  2]
 [ 8  9]
 [11  2]]
```
