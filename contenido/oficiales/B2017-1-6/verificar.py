"""Verificación de MEXT 2017 · Sección 1 · Pregunta 6 (B2017-1-6).

La Solución declara (x, y, z) = (2, 3, 6) («% verif»): sus renglones se comprueban solos con esos
valores, y aquí se confirma la terna de forma independiente (búsqueda exhaustiva con la acotación de
la Herramienta, sin repetir el razonamiento del texto). La generalización, la matemática detrás
(máximos con 3, 4 y 5 sumandos), los dos métodos, la Trampa, las prácticas y la cita a
otro oficial se cubren con comprobaciones explícitas.

Uso:  python contenido/oficiales/B2017-1-6/verificar.py      (código de salida 0 = verde)
"""
import math
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, y, z, n, c, a, b, m = V.simbolos("x y z n c a b m")


def sols(n_sum, total, lo=1, cur=(), estricto=False):
    """Todas las soluciones x1 ≤ … ≤ xn (o <, si estricto) de 1/x1 + … + 1/xn = total en naturales.

    Acotación exhaustiva: 1/total < x1 ≤ n/total (con n sumandos); el resto, recursivo.
    """
    if n_sum == 1:
        if total.numerator == 1 and total.denominator >= lo:
            yield cur + (total.denominator,)
        return
    xmin = max(lo, math.floor(1 / total) + 1)
    xmax = math.floor(n_sum / total)
    for xv in range(xmin, xmax + 1):
        yield from sols(n_sum - 1, total - Fr(1, xv), xv + 1 if estricto else xv, cur + (xv,), estricto)


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
todas = list(sols(3, Fr(1), 1))
estrictas = list(sols(3, Fr(1), 1, estricto=True))
fuerza_bruta = [(i, j, k) for i in range(1, 80) for j in range(i + 1, 80) for k in range(j + 1, 300)
                if Fr(1, i) + Fr(1, j) + Fr(1, k) == 1]
V.ok(estrictas == [(2, 3, 6)] == fuerza_bruta,
     "búsqueda exhaustiva: la única terna x < y < z con 1/x + 1/y + 1/z = 1 es (2, 3, 6)")
V.confirmar("solucion", "x", 2)
V.confirmar("solucion", "y", 3)
V.confirmar("solucion", "z", 6)
V.clave([2, 3, 6])
# cotas del texto: 1/c < x < 3/c con c = 1
V.ok(Fr(1) / 1 < 2 < Fr(3) / 1 and Fr(1, 1) == 1,
     "cotas de la Solución con c = 1: 1 < x < 3 ⇒ x = 2 (único natural)")
V.ok(sorted(yv for yv in range(3, 4)) == [3] and all(Fr(1, 2) < Fr(2, yv) for yv in (3,)) and not Fr(1, 2) < Fr(2, 4),
     "cotas de la Solución: 1/2 < 2/y ⇔ y < 4 (y = 4 da 2/4 = 1/2, no estricta)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: con ≤ hay tres ternas
V.ok(todas == [(2, 3, 6), (2, 4, 4), (3, 3, 3)],
     "generalización: con x ≤ y ≤ z las soluciones de 1/x + 1/y + 1/z = 1 son (2, 3, 6), (2, 4, 4) y (3, 3, 3)",
     en=("solucion", "$y = 3$ da $z = 6$"))
V.excepcion("solucion", "$y = 3$ da $z = 6$", "renglón con dos ramas (y = 3 y y = 4): cada una se comprueba en la comprobación explícita siguiente")
V.ok(Fr(1, 2) - Fr(1, 3) == Fr(1, 6) and Fr(1, 2) - Fr(1, 4) == Fr(1, 4) and 6 >= 3 and 4 >= 4
     and [yv for yv in range(3, 12) if Fr(1, 2) <= Fr(2, yv)] == [3, 4],
     "generalización, x = 2: 1/2 ≤ 2/y ⇔ y ≤ 4; y = 3 da z = 6 y y = 4 da z = 4 (z ≥ y)")
# x = 2 con x ≤ y solo da y ≥ 2: el caso y = 2 se descarta porque 1/2 + 1/z > 1/2 para todo z natural
# (exigiría 1/z = 0); así y ≥ 3 y, con 1/2 ≤ 2/y, y ∈ {3, 4}. Se comprueba el renglón entero, caso frontera incluido.
V.ok(all(Fr(1, 2) + Fr(1, zv) > Fr(1, 2) for zv in range(2, 10000))
     and not any(Fr(1, 2) + Fr(1, zv) == Fr(1, 2) for zv in range(2, 10000))
     and sorted({yv for yv in range(2, 200) for zv in range(yv, 2000) if Fr(1, yv) + Fr(1, zv) == Fr(1, 2)}) == [3, 4]
     and all(yv >= 3 for yv in range(2, 200) if yv != 2) and Fr(1, 2) <= Fr(2, 3) and Fr(1, 2) <= Fr(2, 4) and not Fr(1, 2) <= Fr(2, 5),
     "generalización, x = 2: y = 2 se descarta (1/2 + 1/z > 1/2, sin z natural); queda y ≥ 3 y 1/2 ≤ 2/y da y ∈ {3, 4}",
     en=("solucion", "e $y \\ne 2$, pues"))
V.ok(all(Fr(1, i) + Fr(1, j) + Fr(1, k) == 1 for i, j, k in todas)
     and [t for t in todas if len(set(t)) < 3] == [(2, 4, 4), (3, 3, 3)],
     "generalización: las dos ternas nuevas repiten un número")
# cota con n sumandos: x1 ≤ n/c
V.ok(all(t[0] <= Fr(len(t)) / 1 for nn in (3, 4, 5) for t in sols(nn, Fr(1))),
     "generalización: con n sumandos y c = 1, x1 ≤ n (n = 3, 4, 5)")

# 2.2 La matemática detrás: máximos con 3, 4 y 5 sumandos y ejemplo con cuatro (las tres ternas están en 2.1)
maximos = {nn: max(t[-1] for t in sols(nn, Fr(1))) for nn in (3, 4, 5)}
V.ok([maximos[nn] for nn in (3, 4, 5)] == [6, 42, 1806],
     "matemática detrás: con x1 ≤ … ≤ xn y c = 1, el mayor denominador es 6, 42 y 1806 para n = 3, 4, 5 (búsqueda exhaustiva)")
V.ok(Fr(1, 2) + Fr(1, 3) + Fr(1, 7) + Fr(1, 42) == 1 and (2, 3, 7, 42) in set(sols(4, Fr(1))),
     "matemática detrás: 1/2 + 1/3 + 1/7 + 1/42 = 1 es una solución con cuatro sumandos")

# 2.3 Método directo y método general
V.ok(sp.simplify(1 / m - (1 / (m + 1) + 1 / (m * (m + 1)))) == 0 and Fr(1, 2) == Fr(1, 3) + Fr(1, 6),
     "método directo y regla 2: 1/m = 1/(m + 1) + 1/(m(m + 1)) (identidad) y con m = 2, 1/2 = 1/3 + 1/6")
V.ok(sp.expand(y * z - 2 * y - 2 * z + 4 - (y - 2) * (z - 2)) == 0
     and sp.simplify((1 / y + 1 / z - sp.Rational(1, 2)) * 2 * y * z - (2 * z + 2 * y - y * z)) == 0,
     "método general: 1/y + 1/z = 1/2 ⇔ yz − 2y − 2z = 0 ⇔ (y − 2)(z − 2) = 4 (identidades)",
     en=[("solucion", "\\iff yz - 2y - 2z = 0"), ("solucion", "yz - 2y - 2z + 4 = 4 \\iff (y - 2)(z - 2) = 4")])
pares4 = [(u, 4 // u) for u in range(1, 5) if 4 % u == 0 and u <= 4 // u]
V.ok(pares4 == [(1, 4), (2, 2)] and [(2 + u, 2 + w) for u, w in pares4 if u < w] == [(3, 6)],
     "método general: 4 = 1·4 = 2·2; solo 1·4 tiene factores distintos ⇒ (y, z) = (3, 6)",
     en=("solucion", "de $4 = 1 \\cdot 4 = 2 \\cdot 2$ solo"))
V.ok(sp.expand((y - m) * (z - m) - m**2 - (y * z - m * y - m * z)) == 0
     and sp.simplify((1 / y + 1 / z - 1 / m) * m * y * z - (m * z + m * y - y * z)) == 0,
     "regla 2: 1/y + 1/z = 1/m ⇔ yz − my − mz = 0 ⇔ (y − m)(z − m) = m² (letra m: en la regla 1, n es el número de sumandos)")
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
e25 = probs["B2025-1-6"]
V.ok("a(b + 1) = 2(b + 4)" in e25["enunciado"] and sp.expand(a * (b + 1) - 2 * (b + 4) - ((a - 2) * (b + 1) - 6)) == 0
     and "(i) -7" in e25["respuesta_oficial"] and "(ii) 5" in e25["respuesta_oficial"],
     "cita: MEXT 2025 · Sección 1 · Pregunta 6 es a(b + 1) = 2(b + 4), que se factoriza como (a − 2)(b + 1) = 6 (clave oficial −7 y 5)")

_regla2 = all((Fr(1, yv) + Fr(1, zv) == Fr(1, mv)) == ((yv - mv) * (zv - mv) == mv * mv)
              for mv in range(1, 9) for yv in range(1, 120) for zv in range(1, 120))
V.ok(_regla2, "regla 2 con y, z, m naturales: 1/y + 1/z = 1/m ⇔ (y − m)(z − m) = m² (m ≤ 8, y, z ≤ 119, incluidos y = m o z = m)")
_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
V.ok(r"\frac{1}{y} + \frac{1}{z} = \frac{1}{m}" in _sol and r"\frac{1}{n}" not in _sol and r"\dfrac{1}{n}" not in _sol
     and "Conviene saber de memoria" not in _sol,
     "letras: n solo cuenta sumandos (regla 1); el denominador de la regla 2 y del atajo es m; la Matemática detrás no repite las ternas")
e12 = probs["B2012-1-5"]
V.ok("n^2 - 18n + 77" in e12["enunciado"] and "prime" in e12["enunciado"] and e12["clave"].strip() == "5"
     and sp.expand((x - 7) * (x - 11) - (x**2 - 18 * x + 77)) == 0
     and [nv for nv in range(1, 60) if sp.isprime((nv - 7) * (nv - 11))] == [6, 12],
     "cita: MEXT 2012 · Sección 1 · Pregunta 5 es p = (n − 7)(n − 11) primo, con un factor igual a ±1 (n = 6 y 12; clave oficial)")
e08 = probs["B2008-1-5"]
V.ok("x + y = 96" in e08["enunciado"] and "greatest common divisor" in e08["enunciado"] and [t_.strip() for t_ in e08["clave"].split("|")] == ["16", "80"]
     and [(m_ * 16, (6 - m_) * 16) for m_ in range(1, 3) if math.gcd(m_, 6 - m_) == 1] == [(16, 80)],
     "cita: MEXT 2008 · Sección 1 · Pregunta 5 (x + y = 96, mcd 16) se reduce a pocos casos y la condición x < y deja (16, 80) (clave oficial)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(Fr(1, 2) + Fr(1, 4) + Fr(1, 4) == 1 and not (2 < 4 < 4) and Fr(1, 2) - Fr(1, 4) == Fr(1, 4),
     "Trampa: (2, 4, 4) cumple la ecuación pero no 4 < 4")
V.excepcion("solucion", "$4 < 4$", "desigualdad falsa a propósito: la comprobación de la Trampa muestra que (2, 4, 4) incumple el orden")
V.ok(sorted((yv, zv) for yv in range(3, 5) for zv in range(yv, 100) if Fr(1, yv) + Fr(1, zv) == Fr(1, 2)) == [(3, 6), (4, 4)],
     "Trampa: 1/y + 1/z = 1/2 con 2 < y ≤ z tiene las soluciones (3, 6) y (4, 4)")
V.ok(Fr(1, 3) * 3 == 1 and 3 + 0 == 3 and not (3 < 3), "Trampa: (3, 3, 3) también cumple la ecuación y repite el número")
V.ok(list(sols(2, Fr(1, 2), 3, estricto=True)) == [(3, 6)] and Fr(3 + 2 + 1, 6) == 1 and 2 < 3 < 6,
     "Trampa: con x = 2 y 2 < y < z, 1/y + 1/z = 1/2 solo admite (3, 6); comprobación 2 < 3 < 6")

# =============================================================================================
# 4. Prácticas y sus soluciones
# =============================================================================================
# Gemela: 1/x + 1/y + 1/z = 5/6, x < y < z
g = list(sols(3, Fr(5, 6), 1, estricto=True))
g_bruta = [(i, j, k) for i in range(1, 60) for j in range(i + 1, 80) for k in range(j + 1, 400)
           if Fr(1, i) + Fr(1, j) + Fr(1, k) == Fr(5, 6)]
V.ok(g == [(2, 4, 12)] == g_bruta, "gemela: la única terna x < y < z con suma 5/6 es (2, 4, 12)")
V.confirmar("respuestas", "x", 2)
V.confirmar("respuestas", "y", 4)
V.confirmar("respuestas", "z", 12)
V.ok((2, 4, 12) != (2, 3, 6), "gemela: la respuesta (2, 4, 12) no es la del oficial (2, 3, 6)")
V.ok(Fr(6, 5) < 2 < Fr(18, 5) and Fr(6, 5) < 3 < Fr(18, 5) and not Fr(6, 5) < 1 and not 4 < Fr(18, 5),
     "gemela: 6/5 < x < 18/5 deja x = 2 y x = 3",
     en=("respuestas", "Candidatos: los naturales 2 y 3"))
V.ok(Fr(5, 6) - Fr(1, 3) == Fr(1, 2) and Fr(1, 2) < Fr(2, 3) and Fr(1, 2) >= Fr(2, 4)
     and [yv for yv in range(4, 10) if Fr(1, 2) < Fr(2, yv)] == [] and list(sols(2, Fr(1, 2), 4, estricto=True)) == [],
     "gemela: x = 3 ⇒ 1/y + 1/z = 1/2 con y > 3 no tiene solución (exige y < 4)",
     en=("respuestas", "Si $x = 3$"))
V.ok(Fr(5, 6) - Fr(1, 2) == Fr(1, 3) and sorted(yv for yv in range(3, 20) if Fr(1, 3) < Fr(2, yv)) == [3, 4, 5],
     "gemela: x = 2 ⇒ 1/y + 1/z = 1/3 y 1/3 < 2/y ⇔ y < 6; con y > 2, y ∈ {3, 4, 5}")
V.ok((Fr(1, 3) - Fr(1, 3) == 0) and (Fr(1, 3) - Fr(1, 5) == Fr(2, 15)) and Fr(15, 2) == Fr(15, 2)
     and (Fr(1, 3) - Fr(1, 4) == Fr(1, 12)),
     "gemela: y = 3 ⇒ 1/z = 0; y = 5 ⇒ 1/z = 2/15 (z = 7.5); y = 4 ⇒ 1/z = 1/12 (z = 12)")
V.ok(Fr(1, 2) + Fr(1, 5) + Fr(1, 8) == Fr(33, 40) and Fr(33, 40) != Fr(5, 6) and Fr(15, 2) == Fr('7.5'),
     "gemela, «Si se obtuvo (2, 5, 8)»: z = 7.5 se redondeó a 8 y la suma es 33/40 ≠ 5/6")

# Variación: 1/x + 1/y = 1/6 con x < y
v = list(sols(2, Fr(1, 6), 1, estricto=True))
v_bruta = [(i, j) for i in range(1, 100) for j in range(i + 1, 500) if Fr(1, i) + Fr(1, j) == Fr(1, 6)]
V.ok(v == [(7, 42), (8, 24), (9, 18), (10, 15)] == v_bruta, "variación: los pares x < y con 1/x + 1/y = 1/6 son (7, 42), (8, 24), (9, 18), (10, 15)")
V.ok(Fr(1, 12) < Fr(1, 9) < Fr(1, 6) and all(6 < xv < 12 for xv, _ in v),
     "variación: 6 < x < 12")
V.ok(all(Fr(6 * xv, xv - 6) == yv for xv, yv in v) and Fr(66, 5).denominator != 1 and Fr(6 * 11, 11 - 6) == Fr(66, 5),
     "variación: y = 6x/(x − 6) da 42, 24, 18, 15 para x = 7, 8, 9, 10 y 66/5 para x = 11",
     en=("respuestas", "\\M{y = \\dfrac{6x}{x - 6}}"))
V.ok(sp.simplify(1 / x + 1 / y - sp.Rational(1, 6) + ((x - 6) * (y - 6) - 36) / (6 * x * y)) == 0
     and sp.expand((x - 6) * (y - 6) - 36 - (x * y - 6 * x - 6 * y)) == 0,
     "variación: 1/x + 1/y = 1/6 ⇔ xy − 6x − 6y = 0 ⇔ (x − 6)(y − 6) = 36 (identidades: 1/x + 1/y − 1/6 = −[(x − 6)(y − 6) − 36]/(6xy))",
     en=("respuestas", "\\M{xy - 6x - 6y = 0"))
V.ok(sorted((6 + u, 6 + 36 // u) for u in range(1, 37) if 36 % u == 0 and u < 36 // u) == [(7, 42), (8, 24), (9, 18), (10, 15)]
     and [(u, 36 // u) for u in range(1, 37) if 36 % u == 0 and u < 36 // u] == [(1, 36), (2, 18), (3, 12), (4, 9)]
     and [u for u in range(1, 37) if 36 % u == 0 and u == 36 // u] == [6] and 6 + 6 == 12
     and all(0 < xv - 6 < yv - 6 for xv, yv in v),
     "variación: con 0 < x − 6 < y − 6, (x − 6, y − 6) ∈ {(1, 36), (2, 18), (3, 12), (4, 9)}, que dan los mismos cuatro pares; 6·6 (factores iguales) daría x = y = 12",
     en=("respuestas", "de donde $(x - 6,\\ y - 6)$ es"))
V.ok(Fr(1, 12) + Fr(1, 12) == Fr(1, 6) and not 12 < 12 and Fr(6 * 11, 11 - 6).denominator == 5,
     "variación, «Si se obtuvo»: x = y = 12 cumple la ecuación pero no x < y; para x = 11, y = 66/5 no es entero")

# Transferencia: abc = a + b + c con a < b < c
t = [(i, j, k) for i in range(1, 60) for j in range(i + 1, 60) for k in range(j + 1, 400) if i * j * k == i + j + k]
V.ok(t == [(1, 2, 3)], "transferencia: la única terna a < b < c con abc = a + b + c es (1, 2, 3)")
V.ok(all(i * j < 3 for i, j, k in t) and 1 * 2 * 3 == 6 == 1 + 2 + 3 and 1 < 2 < 3 and (3 > 2),
     "transferencia: a + b + c < 3c ⇒ ab < 3; ab = 2 ⇒ (a, b) = (1, 2); 2c = 3 + c ⇒ c = 3; comprobación 6 = 6")
V.ok(sorted((i, j) for i in range(1, 4) for j in range(i, 4) if i * j in (1, 2)) == [(1, 1), (1, 2)]
     and [(i, j) for i in range(1, 4) for j in range(i + 1, 4) if i * j in (1, 2)] == [(1, 2)],
     "transferencia: ab ∈ {1, 2} con a < b da solo (1, 2)",
     en=("respuestas", "El producto $ab$ vale 1 o 2"))
V.ok(sp.solve(sp.Eq(2 * sp.Symbol("w"), 3 + sp.Symbol("w")), sp.Symbol("w")) == [3],
     "transferencia: 1 · 2 · c = 1 + 2 + c ⇒ c = 3")
V.ok((1, 2, 3) != (2, 3, 6) and 6 != 33 * 0 + 1, "prácticas: ninguna respuesta coincide con la del oficial (2, 3, 6)")


# =============================================================================================
# 3b. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
from math import prod  # noqa: E402

filas = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def _no_choca(*valores):
    """La respuesta no es la clave completa de ningún oficial ni contiene la clave completa de uno de varias casillas."""
    mias = [str(sp.nsimplify(v)) for v in valores]
    for k in ([c_.strip() for c_ in f["clave"].split("|")] for f in filas.values()):
        if len(k) == 1 and len(mias) == 1 and k == mias:
            return False
        if len(k) >= 2 and all(c_ in mias for c_ in k):
            return False
    return True


def divisores_(k):
    return [dv for dv in range(1, k + 1) if k % dv == 0]


def tau_(k):
    """τ por la fórmula del producto (rápido para exponentes grandes)."""
    return prod(e + 1 for e in sp.factorint(k).values())


def pares_N(k):
    """Pares ordenados (x, y) de naturales con 1/x + 1/y = 1/k, por búsqueda directa (x entre k + 1 y k² + k)."""
    res = []
    for xv in range(k + 1, k * k + k + 1):
        # 1/y = 1/k − 1/x = (x − k)/(kx), de modo que y = kx/(x − k) debe ser entero
        if (k * xv) % (xv - k) == 0:
            res.append((xv, (k * xv) // (xv - k)))
    return res


def factorizaciones(m_, minimo=2):
    """Todas las formas de escribir m_ como producto no decreciente de enteros >= minimo."""
    res = [[m_]] if m_ >= minimo else []
    for f_ in range(minimo, int(m_**0.5) + 1):
        if m_ % f_ == 0:
            res += [[f_] + r_ for r_ in factorizaciones(m_ // f_, f_)]
    return res


# --- Combinada (d): ALG.ENT con ALG.DIV — 1/x + 1/y = 1/30 ------------------------------------
P30 = pares_N(30)
V.ok(all(((Fr(1, xv) + Fr(1, yv) == Fr(1, 30)) == ((xv - 30) * (yv - 30) == 900))
         for xv in range(1, 1000) for yv in range(1, 1000) if (xv - 30) * (yv - 30) == 900 or xv + yv < 200),
     "combinada: 1/x + 1/y = 1/30 ⇔ 30y + 30x = xy ⇔ (x − 30)(y − 30) = 900 (con x, y naturales)",
     en=[("respuestas:combinada", r"\M{\dfrac{1}{x} + \dfrac{1}{y} = \dfrac{1}{30} \iff 30y + 30x = xy}"),
         ("respuestas:combinada", r"\M{xy - 30x - 30y = 0 \iff (x - 30)(y - 30) = 900}")])
V.ok(sp.expand((x - 30) * (y - 30) - 900 - (x * y - 30 * x - 30 * y)) == 0
     and sp.simplify((1 / x + 1 / y - sp.Rational(1, 30)) * 30 * x * y - (30 * y + 30 * x - x * y)) == 0,
     "combinada: (1/x + 1/y − 1/30)·30xy = 30y + 30x − xy y (x − 30)(y − 30) − 900 = xy − 30x − 30y")
V.ok(all(xv > 30 and yv > 30 for xv, yv in P30) and not [xv for xv in range(1, 31) if any(Fr(1, xv) + Fr(1, yv) == Fr(1, 30) for yv in range(1, 3000))],
     "combinada: toda solución cumple x > 30 e y > 30 (ningún x ≤ 30 admite y)",
     en=("respuestas:combinada", r"$\dfrac{1}{x} < \dfrac{1}{30}$ y $\dfrac{1}{y} < \dfrac{1}{30}$"))
V.ok(all((xv - 30) > 0 and (yv - 30) > 0 and (xv - 30) * (yv - 30) == 900 for xv, yv in P30),
     "combinada: x − 30 e y − 30 son enteros positivos de producto 900",
     en=("respuestas:combinada", "Los factores $x - 30$ e $y - 30$ son enteros positivos"))
V.ok(sorted(P30) == sorted((30 + dv, 30 + 900 // dv) for dv in divisores_(900)) and len({(30 + dv) for dv in divisores_(900)}) == len(divisores_(900)),
     "combinada: los pares son exactamente (30 + d, 30 + 900/d) con d | 900, uno por divisor (sin repetir)",
     en=("respuestas:combinada", "Cada divisor positivo $d$ de 900 da un solo par"))
V.ok(9 * 100 == 900 and sp.factorint(900) == {2: 2, 3: 2, 5: 2},
     "combinada: 900 = 9·100 = 2²·3²·5²", en=("respuestas:combinada", r"$900 = 9 \cdot 100 = 2^2 \cdot 3^2 \cdot 5^2$"))
V.ok(tau_(900) == (2 + 1) * (2 + 1) * (2 + 1) == 27 == len(divisores_(900)) == len(P30),
     "combinada: τ(900) = 27 y hay 27 pares ordenados",
     en=[("respuestas:combinada", r"\M{\tau(900) = (2 + 1)(2 + 1)(2 + 1) = 27}"), ("respuestas:combinada", "Hay 27 pares ordenados")])
V.ok([(xv, yv) for xv, yv in P30 if xv == yv] == [(60, 60)] and [r_ for r_ in sp.solve((x - 30)**2 - 900, x) if r_ > 30] == [60] and 30**2 == 900
     and [xv for xv in range(31, 2000) if (xv - 30) ** 2 == 900] == [60],
     "combinada: x = y solo en (60, 60): (x − 30)² = 900 con x > 30 da x = 60",
     en=("respuestas:combinada", "coinciden solo si $x = y$"))
sin_igual = [(xv, yv) for xv, yv in P30 if xv != yv]
V.ok(len(sin_igual) == 26 and all((yv, xv) in P30 for xv, yv in sin_igual) and len([1 for xv, yv in P30 if xv < yv]) == 13
     and 27 - 1 == 26 and 26 // 2 == 13,
     "combinada: los 26 pares con x ≠ y forman 13 parejas {(x, y), (y, x)}, con 13 pares x < y",
     en=("respuestas:combinada", "Los otros $27 - 1 = 26$ pares"))
V.ok(len([1 for xv, yv in P30 if xv <= yv]) == 14 == 13 + 1,
     "combinada: pares con x ≤ y: 13 + 1 = 14", en=("respuestas:combinada", "Con $x \\le y$: $13 + 1 = 14$"))
V.ok((31, 930) in P30 and 930 == 30 * 31 and Fr(1, 31) + Fr(1, 930) == Fr(30 + 1, 930) == Fr(1, 30),
     "combinada: comprobación d = 1 → (31, 930): 1/31 + 1/930 = 31/930 = 1/30",
     en=("respuestas:combinada", "Comprobación: $d = 1$ da"))
V.ok(len([1 for xv, yv in P30 if xv < yv]) == 13 and tau_(900) % 2 == 1 and (60, 60) in P30
     and tau_(900) / 2 != int(tau_(900) / 2),
     "combinada, «Si se obtuvo 13»: son los pares con x < y; falta (60, 60) porque 900 es un cuadrado y τ(900) = 27 es impar")
V.ok(_no_choca(27, 14) and _no_choca(27) and _no_choca(14) and len(pares_N(6)) != 27,
     "combinada: la respuesta (27 pares ordenados, 14 con x ≤ y) no es la clave de un oficial")

# --- Inversa (e): N(n) = τ(n²) — N(n) = 3 y N(n) = 25 -------------------------------------------
V.ok(all(((Fr(1, xv) + Fr(1, yv) == Fr(1, 7)) == ((xv - 7) * (yv - 7) == 49)) for xv in range(1, 120) for yv in range(1, 120)
         if (xv - 7) * (yv - 7) == 49 or xv + yv < 60)
     and sp.expand((x - n) * (y - n) - n**2 - (x * y - n * x - n * y)) == 0
     and sp.simplify((1 / x + 1 / y - 1 / n) * n * x * y - (n * y + n * x - x * y)) == 0,
     "inversa: 1/x + 1/y = 1/n ⇔ ny + nx = xy ⇔ (x − n)(y − n) = n² (identidad simbólica y comprobación con n = 7)",
     en=("respuestas:inversa", r"\M{\dfrac{1}{x} + \dfrac{1}{y} = \dfrac{1}{n} \iff (x - n)(y - n) = n^2}"))
V.ok(all(xv > nv and yv > nv for nv in range(1, 40) for xv, yv in pares_N(nv)),
     "inversa: toda solución cumple x > n e y > n (n < 40)",
     en=("respuestas:inversa", r"$\dfrac{1}{x}$ y $\dfrac{1}{y}$ son menores que $\dfrac{1}{n}$"))
V.ok(all(sorted(pares_N(nv)) == sorted((nv + dv, nv + nv * nv // dv) for dv in divisores_(nv * nv)) for nv in range(1, 40)),
     "inversa: los pares son (n + d, n + n²/d) con d | n², uno por divisor (n < 40)",
     en=("respuestas:inversa", "Cada divisor positivo $d$ de $n^2$ da un solo par"))
V.ok(all(len(pares_N(nv)) == tau_(nv * nv) for nv in range(1, 60)),
     "inversa: N(n) = τ(n²) (n < 60, por búsqueda directa de los pares)",
     en=("respuestas:inversa", r"\M{N(n) = \tau(n^2)}"))
V.ok(all(tau_(nv * nv) == prod(2 * e + 1 for e in sp.factorint(nv).values()) for nv in range(2, 400)),
     "inversa: N(n) = (2a₁ + 1)⋯(2a_k + 1) si n = p₁^a₁⋯p_k^a_k (n < 400)",
     en=("respuestas:inversa", r"\M{N(n) = (2a_1 + 1) \cdots (2a_k + 1)}"))
V.ok(all((len(pares_N(nv)) == 3) == (prod(2 * e + 1 for e in sp.factorint(nv).values()) == 3) for nv in range(2, 40)),
     "inversa (1): N(n) = 3 equivale a (2a₁ + 1)⋯(2a_k + 1) = 3 (n < 40)",
     en=("respuestas:inversa", r"(1) \M{(2a_1 + 1) \cdots (2a_k + 1) = 3}"))
V.ok(factorizaciones(3, 3) == [[3]] and all(prod(f_) >= 9 for m_ in range(9, 200, 2) for f_ in factorizaciones(m_, 3) if len(f_) >= 2)
     and all(2 * a_ + 1 >= 3 for a_ in range(1, 10)),
     "inversa (1): 3 solo se escribe como producto de factores impares ≥ 3 de una manera, [3]; dos o más factores ≥ 3 valen al menos 9",
     en=("respuestas:inversa", "el producto tiene un solo factor"))
V.ok(sp.solve(sp.Eq(2 * a + 1, 3), a) == [1] and [nv for nv in range(2, 200) if tau_(nv * nv) == 3 and len(sp.factorint(nv)) == 1
                                                   and list(sp.factorint(nv).values()) == [1]] == list(sp.primerange(2, 200)),
     "inversa (1): τ(n²) = 3 con un solo primo: 2a₁ + 1 = 3 ⇔ a₁ = 1, es decir, n primo (n < 200)",
     en=("respuestas:inversa", "$k = 1$ y $2a_1 + 1 = 3$"))
V.ok(all(len(pares_N(pr)) == 2 * 1 + 1 == 3 for pr in sp.primerange(2, 40))
     and [nv for nv in range(1, 200) if tau_(nv * nv) == 3] == list(sp.primerange(2, 200)),
     "inversa (1): N(p) = 2·1 + 1 = 3 para todo primo p, y solo para ellos (n < 200)",
     en=("respuestas:inversa", "todo primo da $N(p) = 2 \\cdot 1 + 1 = 3$"))
V.ok([nv for nv in range(1, 31) if len(pares_N(nv)) == 3] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29] == list(sp.primerange(2, 31))
     and 31 > 30 and sp.isprime(31),
     "inversa (1): por búsqueda directa, los n ≤ 30 con N(n) = 3 son los primos 2, 3, 5, 7, 11, 13, 17, 19, 23, 29",
     en=("respuestas:inversa", "Primos hasta 30"))
V.ok(sorted(pares_N(2)) == [(3, 6), (4, 4), (6, 3)] and (2 - 2, 2 - 2) == (0, 0) and divisores_(4) == [1, 2, 4]
     and sorted((2 + dv, 2 + 4 // dv) for dv in divisores_(4)) == [(3, 6), (4, 4), (6, 3)],
     "inversa (1): con n = 2, (x − 2)(y − 2) = 4 da (3, 6), (4, 4) y (6, 3)",
     en=("respuestas:inversa", "Comprobación con $n = 2$"))
V.ok(all((len(pares_N(nv)) == 25) == (prod(2 * e + 1 for e in sp.factorint(nv).values()) == 25) for nv in range(2, 60)),
     "inversa (2): N(n) = 25 equivale a (2a₁ + 1)⋯(2a_k + 1) = 25 (n < 60)",
     en=("respuestas:inversa", r"(2) \M{(2a_1 + 1) \cdots (2a_k + 1) = 25}"))
V.ok(sorted(factorizaciones(25, 3)) == [[5, 5], [25]] and sp.factorint(25) == {5: 2},
     "inversa (2): 25 = 5² solo se escribe como producto de factores ≥ 3 de dos maneras: 25 y 5·5",
     en=("respuestas:inversa", "$25 = 25$ o $25 = 5 \\cdot 5$"))
V.ok(2 * 12 + 1 == 25 and 2**12 == 4096 and tau_(4096**2) == 25 and tau_(2**24) == 25,
     "inversa (2): forma 25: 2a₁ + 1 = 25, a₁ = 12, n = p¹²; el menor es 2¹² = 4096, con N = 25",
     en=("respuestas:inversa", "Forma $25$"))
V.ok(2 * 2 + 1 == 5 and 2**2 * 3**2 == 36 and tau_(36**2) == 25
     and min(p_**2 * q_**2 for p_ in sp.primerange(2, 30) for q_ in sp.primerange(2, 30) if p_ < q_) == 36,
     "inversa (2): forma 5·5: a₁ = a₂ = 2, n = p²q²; el menor es 2²·3² = 36, con N = 25",
     en=("respuestas:inversa", "Forma $5 \\cdot 5$"))
V.ok(36**2 == 1296 == 2**4 * 3**4 and tau_(1296) == 5 * 5 == 25 and 36 < 4096,
     "inversa (2): N(36) = τ(1296) = 5·5 = 25 con 1296 = 2⁴·3⁴; 36 < 4096",
     en=("respuestas:inversa", "El menor es $n = 36$"))
menores = [nv for nv in range(1, 4100) if tau_(nv * nv) == 25]
V.ok(menores[0] == 36 and 4096 in menores and len(pares_N(36)) == 25 and all(nv >= 36 for nv in menores),
     "inversa (2): por búsqueda directa (n < 4100), el menor n con N(n) = 25 es 36; 4096 también la cumple, pero es mayor")
V.ok(len(pares_N(36)) == 25 and tau_(36**2) == 25 and all(len(pares_N(nv)) != 25 for nv in range(1, 36)),
     "inversa (2): N(36) = 25 contando los pares uno a uno, y ningún n < 36 la cumple")
V.ok([nv for nv in range(1, 31) if tau_(nv) == 3] == [4, 9, 25]
     and [nv for nv in range(1, 31) if any(nv == p * p for p in sp.primerange(2, 31))] == [4, 9, 25]
     and [tau_(nv * nv) for nv in (4, 9, 25)] == [5] * 3
     and all(len(pares_N(nv)) == 5 for nv in (4, 9, 25)),
     "inversa, «Si se obtuvo 4, 9 y 25»: los n ≤ 30 con τ(n) = 3 son exactamente los p² ≤ 30 (4, 9, 25; 49 > 30), "
     "y para ellos N(n) = τ(n²) = 5, no 3")
V.ok(_no_choca(2, 3, 5, 7, 11, 13, 17, 19, 23, 29) and _no_choca(36) and _no_choca(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 36)
     and not {2, 3, 6} == {len(P30), 14, 36},
     "inversa: ninguna respuesta (primos hasta 30; 36) es la clave de un oficial (la del oficial es 2, 3, 6)")

V.fin()
