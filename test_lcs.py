"""Juego de tests: las tres versiones deben coincidir en longitud y devolver
una subsecuencia válida de ambas cadenas."""
import random
import unittest
from lcs import lcs_recursivo, lcs_hirschberg, lcs_dp


def es_subsecuencia(s: str, t: str) -> bool:
    it = iter(t)
    return all(c in it for c in s)


def lcs_fuerza_bruta(x: str, y: str) -> int:
    """Oráculo independiente: prueba todas las subsecuencias de x."""
    mejor = 0
    n = len(x)
    for mask in range(1 << n):
        s = "".join(x[i] for i in range(n) if mask >> i & 1)
        if len(s) > mejor and es_subsecuencia(s, y):
            mejor = len(s)
    return mejor


class TestLCS(unittest.TestCase):
    casos = [
        ("", "", 0), ("abc", "", 0), ("", "abc", 0), ("abc", "abc", 3),
        ("abc", "def", 0), ("AGGTAB", "GXTXAYB", 4), ("ABCBDAB", "BDCABA", 4),
        ("a", "a", 1), ("a", "b", 0), ("aaaa", "aa", 2),
    ]

    def test_casos_conocidos(self):
        for x, y, esperado in self.casos:
            for f in (lcs_recursivo, lcs_hirschberg, lcs_dp):
                r = f(x, y)
                self.assertEqual(len(r), esperado, (f.__name__, x, y))
                self.assertTrue(es_subsecuencia(r, x) and es_subsecuencia(r, y))

    def test_aleatorios_contra_fuerza_bruta(self):
        rnd = random.Random(1)
        for _ in range(150):
            x = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(0, 10)))
            y = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(0, 10)))
            esperado = lcs_fuerza_bruta(x, y)
            for f in (lcs_recursivo, lcs_hirschberg, lcs_dp):
                r = f(x, y)
                self.assertEqual(len(r), esperado, (f.__name__, x, y))
                self.assertTrue(es_subsecuencia(r, x) and es_subsecuencia(r, y))

    def test_hirschberg_igual_dp_en_grandes(self):
        rnd = random.Random(2)
        for n in (50, 120, 300):
            x = "".join(rnd.choice("ACGT") for _ in range(n))
            y = "".join(rnd.choice("ACGT") for _ in range(n + 7))
            a, b = lcs_hirschberg(x, y), lcs_dp(x, y)
            self.assertEqual(len(a), len(b))
            self.assertTrue(es_subsecuencia(a, x) and es_subsecuencia(a, y))


if __name__ == "__main__":
    unittest.main()
