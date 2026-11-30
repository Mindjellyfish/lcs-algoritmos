"""Tres algoritmos para la subsecuencia común más larga (LCS).

Versión A - recursiva directa (sin memorización)
Versión B - divide y conquista (algoritmo de Hirschberg)
Versión C - programación dinámica tabular

Todas devuelven una LCS (la cadena), no solo su longitud.
No se usa ninguna librería externa.
"""


# --------------------------------------------------------------------------
# Versión A: recursiva directa. T(n,m) = O(2^(n+m)) en el peor caso.
# --------------------------------------------------------------------------
def lcs_recursivo(x: str, y: str) -> str:
    def rec(i: int, j: int) -> str:
        if i == len(x) or j == len(y):
            return ""
        if x[i] == y[j]:
            return x[i] + rec(i + 1, j + 1)
        a = rec(i + 1, j)
        b = rec(i, j + 1)
        return a if len(a) >= len(b) else b

    return rec(0, 0)


# --------------------------------------------------------------------------
# Versión C: programación dinámica tabular. T = O(nm), S = O(nm).
# --------------------------------------------------------------------------
def lcs_dp(x: str, y: str) -> str:
    n, m = len(x), len(y)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        xi = x[i]
        fila, sig = L[i], L[i + 1]
        for j in range(m - 1, -1, -1):
            if xi == y[j]:
                fila[j] = sig[j + 1] + 1
            else:
                a, b = sig[j], fila[j + 1]
                fila[j] = a if a >= b else b
    # reconstrucción de la solución
    res, i, j = [], 0, 0
    while i < n and j < m:
        if x[i] == y[j]:
            res.append(x[i])
            i += 1
            j += 1
        elif L[i + 1][j] >= L[i][j + 1]:
            i += 1
        else:
            j += 1
    return "".join(res)


# --------------------------------------------------------------------------
# Versión B: Hirschberg. T = O(nm), S = O(min(n,m)) auxiliar.
# --------------------------------------------------------------------------
def _ultima_fila(x: str, y: str) -> list:
    """Longitudes LCS de x con cada prefijo de y, usando solo dos filas."""
    prev = [0] * (len(y) + 1)
    for xi in x:
        cur = [0] * (len(y) + 1)
        for j in range(1, len(y) + 1):
            if xi == y[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                a, b = prev[j], cur[j - 1]
                cur[j] = a if a >= b else b
        prev = cur
    return prev


def lcs_hirschberg(x: str, y: str) -> str:
    n, m = len(x), len(y)
    if n == 0 or m == 0:
        return ""
    if n == 1:
        return x if x in y else ""
    mid = n // 2
    izq = _ultima_fila(x[:mid], y)                       # prefijos
    der = _ultima_fila(x[mid:][::-1], y[::-1])           # sufijos (invertidos)
    # punto de corte k de y que maximiza izq[k] + der[m-k]
    k = max(range(m + 1), key=lambda j: izq[j] + der[m - j])
    return lcs_hirschberg(x[:mid], y[:k]) + lcs_hirschberg(x[mid:], y[k:])


ALGORITMOS = {
    "A": lcs_recursivo,
    "B": lcs_hirschberg,
    "C": lcs_dp,
}
