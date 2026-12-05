"""Verificación de la Herramienta «Binomio de Newton y término general» (ALG.BINOM).

Los renglones de la demostración hablan de n, k, a, b genéricos y de «n factores»: la máquina no los
resuelve sola, así que se cubren con comprobaciones explícitas (desarrollo simbólico para n = 0…10,
conteo de elecciones, identidad de los exponentes, casos particulares con su contraejemplo n = 0) y
se comprueban las cifras de «Cuándo sirve» y «Cuándo no sirve» (incluidas las citas a MEXT 2009, 2014 y
2017). También se comprueban p ≠ q, coeficiente 0 si k no es admisible, convención de k,
Σ C(n, k) r^k en el Resultado, |x| < 1 en la serie y remisiones a los tres oficiales.

Uso:  python contenido/herramientas/ALG.BINOM/verificar.py
"""
import sys
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a, b, al, be = V.simbolos("x a b alpha beta")
C = sp.binomial


def binomio(m, u, v):
    """Lado derecho del teorema: Σ_{k=0}^{m} C(m, k) u^(m−k) v^k."""
    return sum(C(m, j) * u ** (m - j) * v**j for j in range(m + 1))


# =============================================================================================
# Resultado y demostración
# =============================================================================================
teorema = all(sp.expand((a + b) ** m - binomio(m, a, b)) == 0 for m in range(0, 11))
V.ok(teorema, "teorema del binomio: (a + b)^m = Σ C(m, k) a^(m−k) b^k, con a y b simbólicos, m = 0, …, 10",
     en=("herramienta", r"Sumando para $k = 0, 1, \dots, n$ se obtiene la fórmula del Resultado"))
V.ok(sp.expand((a + b) ** 3) == a**3 + 3 * a**2 * b + 3 * a * b**2 + b**3
     and len(sp.Poly(sp.expand((a + b) ** 6), a, b).terms()) == 7,
     "resultado: n + 1 términos, k = 0, …, n (ejemplos n = 3: 1, 3, 3, 1; n = 6: 7 términos)")
V.ok(all(sp.factorial(m) / (sp.factorial(m - j) * sp.factorial(j)) == C(m, j) for m in range(13) for j in range(m + 1)),
     "resultado: C(n, k) = n!/((n − k)! k!) para 0 ≤ k ≤ n ≤ 12")
V.ok(all(sp.expand((a + b) ** m - sp.Mul(*[(a + b)] * m)) == 0 for m in range(1, 9)),
     "(a + b)^n es el producto de n factores (a + b)",
     en=("herramienta", r"con $n$ factores"))
# Renglones 2 y 3: elegir b en exactamente k de n factores
V.ok(all(sum(1 for e in product((0, 1), repeat=m) if sum(e) == j) == C(m, j) for m in range(0, 11) for j in range(m + 1))
     and all(len(list(combinations(range(m), j))) == C(m, j) for m in range(0, 11) for j in range(m + 1)),
     "elegir b en k de n factores: C(n, k) maneras (conteo directo, n ≤ 10)",
     en=("herramienta", r"se eligen de $\binom{n}{k}$ maneras"))
V.ok(all(sp.expand(sp.Mul(*[(b if i in c else a) for i in range(m)]) - a ** (m - j) * b**j) == 0
         for m in range(1, 8) for j in range(m + 1) for c in combinations(range(m), j)),
     "cada elección de k factores con b da el producto a^(n−k) b^k (el producto conmuta)",
     en=("herramienta", r"es $a^{n-k} b^k$"))
# Renglón 5: exponente de x en el término general, para una malla de n, p, q
def termino(m, j, pp, qq):
    return C(m, j) * (al * x**pp) ** (m - j) * (be * x**qq) ** j


V.ok(all(sp.expand(termino(m, j, pp, qq) - C(m, j) * al ** (m - j) * be**j * x ** (pp * (m - j) + qq * j)) == 0
         for m in range(0, 7) for j in range(m + 1) for pp in range(-3, 4) for qq in range(-3, 4)),
     "T_{k+1} con a = αx^p y b = βx^q: C(n, k) α^(n−k) β^k x^(p(n−k) + qk) (n ≤ 6, p y q de −3 a 3)",
     en=(r"herramienta", r"T_{k+1} = \binom{n}{k}\,\alpha^{n-k}\beta^k\,x^{p(n-k) + qk}"))
V.ok(all(pp * (m - j) + qq * j == pp * m + (qq - pp) * j for m in range(7) for j in range(m + 1)
         for pp in range(-3, 4) for qq in range(-3, 4)),
     "resultado: el exponente p(n − k) + qk = pn + (q − p)k es lineal en k")
# Un caso concreto: el exponente de x en (x³ + 1/x²)^5 baja de 15 a −10 de cinco en cinco
d5 = sp.expand((x**3 + 1 / x**2) ** 5)
V.ok(all(d5.coeff(x, 15 - 5 * j) == C(5, j) for j in range(6)),
     "resultado (ejemplo): en (x³ + 1/x²)^5 el coeficiente de x^(15 − 5k) es C(5, k)")
# Renglones 6 y 7: casos particulares
V.ok(all(sum(C(m, j) for j in range(m + 1)) == 2**m for m in range(0, 20)),
     "Σ C(n, k) = 2^n (n = 0, …, 19)",
     en=("herramienta", r"\sum_{k=0}^{n} \binom{n}{k} = (1 + 1)^n = 2^n"))
V.ok(all(sum((-1) ** j * C(m, j) for j in range(m + 1)) == 0 for m in range(1, 20))
     and sum((-1) ** j * C(0, j) for j in range(1)) == 1 and sp.Integer(0) ** 3 == 0,
     "Σ (−1)^k C(n, k) = 0 si n ≥ 1 (n = 1, …, 19); con n = 0 la suma vale 1 (contraejemplo a n ≥ 1)",
     en=("herramienta", r"\sum_{k=0}^{n} (-1)^k \binom{n}{k} = (1 - 1)^n = 0"))


# --- Hipótesis del Resultado y corolarios -----------------------------------------------------------
kk, pp_, qq_, mm_ = V.simbolos("k p q m")
# Σ C(n, k) r^k = (1 + r)^n con r simbólico (el renglón «Con a = 1 y b = r»)
V.ok(all(sp.expand(sum(C(m, j) * 1 ** (m - j) * sp.Symbol("r") ** j for j in range(m + 1)) - (1 + sp.Symbol("r")) ** m) == 0
         for m in range(0, 12)),
     "Σ C(n, k) 1^(n−k) r^k = (1 + r)^n con r simbólico (n = 0, …, 11): a = 1 y b = r",
     en=("herramienta", r"Con $a = 1$ y $b = r$"))
# Intercambiar los papeles de a y b: el término con k factores b es el de n − k factores a
V.ok(all(sp.expand(binomio(m, a, b) - binomio(m, b, a)) == 0 and C(m, j) == C(m, m - j)
         and sp.expand(C(m, j) * a ** (m - j) * b**j - C(m, m - j) * b ** (m - (m - j)) * a ** (m - j)) == 0
         for m in range(0, 10) for j in range(m + 1)),
     "intercambiar a y b: T_{k+1}(a, b) = T_{n−k+1}(b, a) porque C(n, k) = C(n, n − k) (n ≤ 9)",
     en=("herramienta", r"Intercambiar los papeles de $a$ y $b$"))
# Exponente lineal con p ≠ q: despejar k; con p = q no hay nada que despejar
V.ok(sp.solve(pp_ * (sp.Symbol("n") - kk) + qq_ * kk - mm_, kk) == [(pp_ * sp.Symbol("n") - mm_) / (pp_ - qq_)]
     and all(sp.expand(p0 * (m0 - j0) + p0 * j0 - p0 * m0) == 0 for p0 in range(-3, 4) for m0 in range(7) for j0 in range(m0 + 1)),
     "p ≠ q: k = (pn − m)/(p − q); con p = q el exponente vale pn para todo k (nada que despejar)")
# k no admisible ⇒ coeficiente 0: (x³ + 1/x²)^6 no tiene término constante; (x² + 1/x)^6 tiene x⁴ pero no x⁵
V.ok(sp.expand((x**3 + 1 / x**2) ** 6).coeff(x, 0) == 0 and sp.Rational(18, 5) not in sp.Integers
     and sp.expand((x**2 + 1 / x) ** 6).coeff(x, 5) == 0 and sp.Rational(7, 3) not in sp.Integers,
     "k no admisible (18/5 o 7/3 no es entero) ⇒ el coeficiente de esa potencia de x es 0")
# Serie de (1 + x)^(−1): vale para |x| < 1 (x = 1/2 converge a 2/3; x = 2 no converge)
def parcial(xv, nn):
    return sum((-xv) ** j for j in range(nn + 1))


V.ok(abs(float(parcial(sp.Rational(1, 2), 40)) - 2 / 3) < 1e-9 and abs(float(parcial(sp.Rational(-1, 3), 40)) - 1.5) < 1e-9
     and abs(parcial(2, 12)) > 1000 and abs(parcial(2, 13)) > 1000 and parcial(2, 12) != sp.Rational(1, 3),
     "(1 + x)^(−1) = Σ (−x)^j: converge a 2/3 en x = 1/2 y a 3/2 en x = −1/3, pero diverge en x = 2 (|x| < 1)")
# =============================================================================================
# Cuándo sirve
# =============================================================================================
probs = {rr["id"]: rr for rr in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
p14 = probs["B2014-1-2"]
aa = sp.Symbol("a")
Tc = sp.expand(sp.expand((x**3 + aa / x**2) ** 5).coeff(x, 0))
V.ok("constant term" in p14["enunciado"] and "-270" in p14["enunciado"] and Tc == 10 * aa**3
     and sp.solveset(sp.Eq(Tc, -270), aa, sp.S.Reals) == sp.FiniteSet(-3) and p14["respuesta_oficial"].strip() == "-3",
     "cita: MEXT 2014 · 1-(2) pide el término constante de (x³ + a/x²)^5 = −270 (clave oficial −3)")
p09 = probs["B2009-1-2"]
p17 = probs["B2017-1-5"]
T09 = sp.expand((2 * x**4 + 1 / x**3) ** 7).coeff(x, 0)
V.ok("constant term" in p09["enunciado"] and T09 == 280 and p09["respuesta_oficial"].strip() == "280",
     "cita: MEXT 2009 · 1-(2) pide el término constante de (2x⁴ + 1/x³)^7 (coeficientes numéricos; clave oficial 280)")
V.ok("sum" in p17["enunciado"] and sum(C(10, j) for j in range(11)) == 1024 and p17["respuesta_oficial"].strip() == "1024"
     and sum(C(m, j) * 1**j for m in (10,) for j in range(m + 1)) == 2**10,
     "cita: MEXT 2017 · 1-(5) suma los C(10, k) con r = 1: (1 + 1)^10 (clave oficial 1024)")
# Suma con potencias: Σ C(n, k) r^k = (1 + r)^n; si falta un extremo se resta
V.ok(all(sum(C(m, j) * rr**j for j in range(m + 1)) == (1 + rr) ** m
         for m in range(0, 12) for rr in (2, 3, -1, sp.Rational(1, 2)))
     and sum(C(8, j) * 2**j for j in range(1, 9)) == 3**8 - 1,
     "cuándo sirve: Σ C(n, k) r^k = (1 + r)^n y, sin el término k = 0, (1 + r)^n − 1 (ejemplo n = 8, r = 2)")
# Suma de coeficientes y alternada
P = sp.expand((3 - x) ** 7)
V.ok(P.subs(x, 1) == 2**7 and P.subs(x, -1) == 4**7 and sum(P.coeff(x, j) for j in range(8)) == 128,
     "cuándo sirve: suma de coeficientes de (3 − x)^7 = P(1) = 2^7 = 128 y P(−1) = 4^7 = 16384")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
V.ok(sp.series(1 / (1 + x), x, 0, 5).removeO() == 1 - x + x**2 - x**3 + x**4
     and sp.series(sp.sqrt(1 + x), x, 0, 4).removeO() == 1 + x / 2 - x**2 / 8 + x**3 / 16,
     "cuándo no sirve: (1 + x)^(−1) = 1 − x + x² − ⋯ (infinitos términos) y (1 + x)^(1/2) = 1 + x/2 − x²/8 + ⋯",
     en=("herramienta", r"$(1 + x)^{-1} = 1 - x + x^2 - \cdots$"))
# Matrices que no conmutan: (A + B)² = A² + AB + BA + B² ≠ A² + 2AB + B²
MA = sp.Matrix([[1, 1], [0, 1]])
MB = sp.Matrix([[1, 0], [1, 1]])


def producto_ordenado(w):
    """Producto de los factores elegidos en orden: 0 → A, 1 → B."""
    r = sp.eye(2)
    for e in w:
        r = r * (MA if e == 0 else MB)
    return r


V.ok(MA * MB != MB * MA
     and (MA + MB) ** 2 == MA**2 + MA * MB + MB * MA + MB**2
     and (MA + MB) ** 2 != MA**2 + 2 * MA * MB + MB**2
     and all((MA + MB) ** m == sum((producto_ordenado(w) for w in product((0, 1), repeat=m)), sp.zeros(2))
             for m in range(1, 6)),
     "cuándo no sirve: con A = [[1, 1], [0, 1]] y B = [[1, 0], [1, 1]] (AB ≠ BA), (A + B)² = A² + AB + BA + B² "
     "≠ A² + 2AB + B²; (A + B)^m es la suma de los 2^m productos ordenados (desarrollo producto a producto, m ≤ 5)",
     en=("herramienta", r"AB \neq BA"))
# Lo que la sustitución no da: Σ k C(n, k) (derivar antes) y Σ C(n, k)² (comparar coeficientes)
t = sp.Symbol("t")
V.ok(all(sp.diff((1 + t) ** m, t).subs(t, 1) == sum(j * C(m, j) for j in range(m + 1)) == m * 2 ** (m - 1)
         for m in range(1, 15)),
     "cuándo no sirve: Σ k C(n, k) = n 2^(n−1) (derivando (1 + t)^n y evaluando en t = 1), n = 1, …, 14",
     en=("herramienta", r"k\binom{n}{k} = n\,2^{n-1}"))
V.ok(all(sp.expand((1 + t) ** m * (1 + t) ** m - (1 + t) ** (2 * m)) == 0
         and sp.expand((1 + t) ** m * (1 + t) ** m).coeff(t, m)
         == sum(C(m, j) * C(m, m - j) for j in range(m + 1))
         == sum(C(m, j) ** 2 for j in range(m + 1)) == C(2 * m, m)
         for m in range(0, 15))
     and sum(C(10, j) ** 2 for j in range(11)) == 184756 == C(20, 10),
     "cuándo no sirve: [x^n] (1 + x)^n (1 + x)^n = Σ C(n, k) C(n, n − k) = Σ C(n, k)² = C(2n, n), "
     "n = 0, …, 14 (n = 10: 184756)",
     en=("herramienta", r"\binom{n}{k}^2 = \binom{2n}{n}"))
# La sustitución x = r en (1 + x)^n solo da Σ C(n, k) r^k; con r = 1 (el valor que tienta) da 2^n, que
# difiere de las dos sumas para n ≥ 3 (con n = 2 coinciden por azar: 2·2 = 4 = 2²)
V.ok(all(sum(j * C(m, j) for j in range(m + 1)) != 2**m and C(2 * m, m) != 2**m for m in range(3, 15)),
     "cuándo no sirve: para n = 3, …, 14, Σ k C(n, k) = n 2^(n−1) y Σ C(n, k)² = C(2n, n) difieren de 2^n "
     "(lo que da la sustitución r = 1)")
V.ok(all(sp.expand((1 + t) ** m - sum(C(m, j) * t**j for j in range(m + 1))) == 0 for m in range(0, 12)),
     "cuándo no sirve: sustituir x = r en (1 + x)^n = Σ C(n, k) x^k da Σ C(n, k) r^k (n ≤ 11)")

V.fin()
