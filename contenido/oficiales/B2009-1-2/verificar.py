"""Verificación de MEXT 2009 · Sección 1 · Pregunta 2 (B2009-1-2).

Término constante de (2x^4 + 1/x^3)^7. Todo se contrasta con el desarrollo completo de SymPy
(polinomios de Laurent expandidos y coeficientes de x^e) y con el término general escrito aparte.
Las cadenas con el rótulo T_{k+1}, las equivalencias con letras y las listas de valores no las entiende la
máquina sola: cada una se cubre aquí con una comprobación explícita (en=(archivo, fragmento)).

La Solución y las prácticas usan la convención de la Herramienta (k cuenta los factores del segundo
sumando, T_{k+1} = C(n, k) α^(n−k) β^k; aquí k = 4 y el coeficiente C(7, 4)·2³), con la equivalencia
k' = 7 − k de la otra asignación. También se comprueban la Trampa con los dos errores (35 y 560), la
condición de existencia «p − q divide a pn» (con p > 0 > q) y el método directo con exponentes fraccionarios.

Uso:  python contenido/oficiales/B2009-1-2/verificar.py      (código de salida 0 = verde)
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k, kp, n, y, r, c14, al, be = V.simbolos("x k kp n y r c14 alpha beta")
p, q = V.simbolos("p q")
R = sp.Rational
binom = sp.binomial
datos = Path(__file__).resolve().parents[3] / "datos" / "problemas.csv"
filas = {(f.get("id") or f.get("﻿id")): f for f in csv.DictReader(open(datos, encoding="utf-8"))}


def coef(expr, e):
    """Coeficiente de x**e en el desarrollo completo de un polinomio de Laurent."""
    return sp.expand(expr).coeff(x, e)


def termino_general_ok(pa, ea, pb, eb, N_, exp_simple, coef_simple):
    """C(N,i)(pa x^ea)^(N−i) (pb x^eb)^i = C(N,i) coef_simple(i) · x^exp_simple(i) para todo i = 0..N
    (i cuenta los factores del segundo sumando, como en la Herramienta)."""
    return all(sp.simplify(binom(N_, i) * (pa * x**ea)**(N_ - i) * (pb * x**eb)**i
                           - binom(N_, i) * coef_simple(i) * x**exp_simple(i)) == 0 for i in range(N_ + 1))


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = (2 * x**4 + 1 / x**3)**7
V.ok(all(coef(f, 28 - 7 * i) == binom(7, i) * 2**(7 - i) for i in range(8)) and sp.expand(f).as_ordered_terms().__len__() == 8,
     "SymPy: el desarrollo completo tiene 8 términos, de coeficientes C(7,k) 2^(7−k) y exponentes 28 − 7k",
     en=("solucion", "\\M{T_{k+1} = \\binom{7}{k}\\,(2x^4)^{7-k} \\left(\\dfrac{1}{x^3}\\right)^{k}}"))
V.ok(termino_general_ok(2, 4, 1, -3, 7, lambda i: 28 - 7 * i, lambda i: 2**(7 - i))
     and all(sp.simplify((2 * x**4)**(7 - i) * (1 / x**3)**i - 2**(7 - i) * x**(4 * (7 - i)) * x**(-3 * i)) == 0 for i in range(8)),
     "(2x⁴)^(7−k) (1/x³)^k = 2^(7−k) x^(4(7−k)) · x^(−3k) = 2^(7−k) x^(28 − 7k) para k = 0, …, 7",
     en=("solucion", "\\SigA{= \\binom{7}{k}\\,2^{7-k}\\,x^{28 - 7k}}"))
V.ok(sp.expand(4 * (7 - k) - 3 * k - (28 - 7 * k)) == 0 and sp.expand(28 - 4 * k - 3 * k - (28 - 7 * k)) == 0,
     "exponentes: 4(7 − k) − 3k = 28 − 4k − 3k = 28 − 7k", en=("solucion", "exponentes: $4(7 - k) - 3k = 28 - 7k$"))
k_sol = sp.solve(sp.Eq(28 - 7 * k, 0), k)
V.ok(k_sol == [4], "28 − 7k = 0 ⇔ k = 4 (única solución)", en=("solucion", "\\newline \\M{28 - 7k = 0 \\iff k = 4}"))
V.ok(0 <= k_sol[0] <= 7 and k_sol[0].is_integer, "k = 4 es entero y 0 ≤ 4 ≤ 7", en=("solucion", "es entero y está entre 0 y 7"))
V.ok(binom(7, 4) == binom(7, 3) == 35 == R(7 * 6 * 5, 3 * 2 * 1) and 2**3 == 8 and 35 * 8 == 280 == binom(7, 4) * 2**(7 - 4),
     "C(7,4)·2³ = 35 · 8 = 280, con C(7,4) = C(7,3) = 35",
     en=[("solucion", "\\M{\\binom{7}{4}\\,2^3 = 35 \\cdot 8 = 280}"),
         ("solucion", "\\binom{7}{4} = \\binom{7}{3} = \\dfrac{7 \\cdot 6 \\cdot 5}{3 \\cdot 2 \\cdot 1} = 35")])
V.ok([28 - 7 * i for i in range(8)] == [28, 21, 14, 7, 0, -7, -14, -21] and [i for i in range(8) if 28 - 7 * i == 0] == [4],
     "exponentes 28, 21, 14, 7, 0, −7, −14, −21; solo k = 4 da 0")
V.ok(coef(f, 0) == 280, "SymPy: el término constante del desarrollo completo es 280")
V.clave([coef(f, 0)])
V.ok(float(V.fila["puntos"]) == 10 and int(float(V.fila["casillas"])) == 1,
     "nota de la respuesta: una sola casilla con los 10 puntos del problema")
# Convención (Estrategia): k cuenta los factores 1/x³ del segundo sumando; es la de la Herramienta T_{k+1} = C(n,k) α^(n−k) β^k
V.ok(binom(7, 4) * 2**(7 - 4) * 1**4 == 280 and coef(sp.expand(binom(7, 4) * (2 * x**4)**(7 - 4) * (1 / x**3)**4), 0) == 280,
     "convención de la Herramienta: α x^p = 2x⁴ (7 − k = 3 factores), β x^q = 1/x³ (k = 4 factores)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: (α x^p + β x^q)^n con p > 0 > q, n entero positivo y k en el segundo sumando
V.ok(all(sp.simplify((al * x**p)**(n - k) * (be * x**q)**k - al**(n - k) * be**k * x**(p * n - (p - q) * k))
         .subs({p: pp, q: qq, n: nn, k: kk, al: 3, be: 5}) == 0
         for pp, qq, nn, kk in [(4, -3, 7, 4), (2, -1, 6, 4), (3, -2, 5, 2), (1, -5, 9, 0)])
     and sp.expand(p * (n - k) + q * k - (p * n - (p - q) * k)) == 0,
     "generalización: (α x^p)^(n−k) (β x^q)^k = α^(n−k) β^k x^(pn − (p−q)k), con cuatro ternas (p, q, n) de control",
     en=[("solucion", r"\Ini{T_{k+1}}{= \binom{n}{k}\,(\alpha x^p)^{n-k}"), ("solucion", r"\Sig{= \binom{n}{k}\,\alpha^{n-k} \beta^{k}"),
         ("solucion", "agrupar los exponentes: $p(n - k) + qk$")])
V.ok(sp.solve(sp.Eq((p - q) * k, p * n), k) == [p * n / (p - q)], "generalización: (p − q)k = pn ⇔ k = pn/(p − q)",
     en=("solucion", "Constante: $(p - q)k = pn$"))
V.ok(R(4 * 7, 4 - (-3)) == 4, "generalización: con p = 4, q = −3, n = 7, k = 4·7/(4 + 3) = 4")
V.ok(binom(7, 4) * 2**(7 - 4) * 1**4 == 280, "generalización: con α = 2, β = 1, C(7,4)·2³·1⁴ = 280")
# Existencia del término constante: 0 < pn/(p − q) < n siempre (p > 0 > q); solo falla la integridad ((p − q) divide a pn)
V.ok(all(0 < R(pp * nn, pp - qq) < nn for pp in range(1, 9) for qq in range(-8, 0) for nn in range(1, 13)),
     "0 < pn/(p − q) < n para p > 0 > q y n entero positivo (pn/(p − q) < n ⇔ p < p − q ⇔ q < 0)")
V.ok(all((sp.expand((2 * x**pp + 1 / x**(-qq)) ** nn).coeff(x, 0) != 0) == ((pp * nn) % (pp - qq) == 0)
         for pp in range(1, 6) for qq in range(-5, 0) for nn in range(1, 9)),
     "el término constante existe (coeficiente ≠ 0) si y solo si (p − q) divide a pn (p ≤ 5, −q ≤ 5, n ≤ 8)")
# Contraejemplo de la hipótesis p > 0 > q: con p y q del mismo signo el exponente nunca se anula
V.ok(all(coef((2 * x**pp + 3 * x**qq) ** nn, 0) == 0 for pp in range(1, 5) for qq in range(1, 5) for nn in range(1, 7))
     and all(coef((2 * x**(-pp) + 3 * x**(-qq)) ** nn, 0) == 0 for pp in range(1, 5) for qq in range(1, 5) for nn in range(1, 7))
     and coef((2 * x**4 + 3 * x**(-3)) ** 7, 0) != 0,
     "contraejemplo de p > 0 > q: con p y q del mismo signo (ambos positivos o ambos negativos) no hay término constante; "
     "con signos opuestos sí (n ≤ 6)")
g8 = (2 * x**4 + 1 / x**3)**8
V.ok(coef(g8, 0) == 0 and 4 * 8 - 3 * 0 == 32 and sp.solve(32 - 7 * k, k) == [R(32, 7)] and not R(32, 7).is_integer
     and sp.expand(4 * (8 - k) - 3 * k - (32 - 7 * k)) == 0 and 32 % 7 != 0,
     "generalización: con n = 8 el exponente es 32 − 7k, sin solución entera, y el término constante del desarrollo es 0")
V.ok(sp.solve(sp.Eq(p * n - (p - q) * k, r), k) == [(p * n - r) / (p - q)] and coef(f, 14) == binom(7, 2) * 2**5
     and 28 - 7 * 2 == 14,
     "generalización: el coeficiente de x^r exige pn − (p − q)k = r (comprobado con r = 14, k = 2: C(7,2)·2⁵)")
# Citas a otros problemas, contra su clave oficial
c14 = sp.symbols("c14", real=True)
t14 = sp.expand((x**3 + c14 / x**2)**5)
V.ok("constant term" in filas["B2014-1-2"]["enunciado"] and "-270" in filas["B2014-1-2"]["enunciado"]
     and [i for i in range(6) if 15 - 5 * i == 0] == [3] and t14.coeff(x, 0) == 10 * c14**3
     and sp.solve(sp.Eq(t14.coeff(x, 0), -270), c14) == [-3] and filas["B2014-1-2"]["clave"].strip() == "-3",
     "cita: MEXT 2014 · 1-(2) es el término constante de (x³ + a/x²)^5 con valor dado: el exponente 15 − 5k fija k = 3 "
     "y da una ecuación para a (clave oficial −3)")
V.ok("sum" in filas["B2017-1-5"]["enunciado"] and sum(binom(10, i) for i in range(11)) == 2**10
     and filas["B2017-1-5"]["clave"].strip() == "1024",
     "cita: MEXT 2017 · 1-(5) suma una fila completa de coeficientes binomiales (clave oficial 1024)")

# 2.2 La matemática detrás
V.ok(binom(7, 4) == 35 and 7 - 4 == 3, "combinatoria: 4 de 7 factores aportan 1/x³; los otros 3 aportan 2x⁴",
     en=("solucion", "Se eligen 4 de los 7 factores"))
V.ok(sp.simplify((2 * x**4)**3 * (1 / x**3)**4 - 8) == 0 and 4 * 3 - 3 * 4 == 0 and 2**3 == 8,
     "combinatoria: (2x⁴)³ (1/x³)⁴ = 8x¹²·x⁻¹² = 8", en=("solucion", "Cada una da"))
V.ok(35 * 8 == 280, "combinatoria: 35 · 8 = 280")
# La otra asignación: k' = 7 − k cuenta los factores 2x⁴; exponente 7k' − 21, k' = 3; mismo término (C(7,3) = C(7,4))
V.ok(sp.expand(4 * kp - 3 * (7 - kp) - (7 * kp - 21)) == 0 and sp.solve(7 * kp - 21, kp) == [3] and 7 - 4 == 3
     and binom(7, 3) == binom(7, 4)
     and all(sp.simplify(binom(7, i) * (2 * x**4)**(7 - i) * (1 / x**3)**i - binom(7, 7 - i) * (2 * x**4)**(7 - i) * (1 / x**3)**i) == 0
             for i in range(8))
     and binom(7, 3) * 2**3 == 280,
     "otra asignación: k' = 7 − k (factores 2x⁴): 7k' − 21 = 0 ⇒ k' = 3, y C(7,3)·2³ = 280 es el mismo término (C(7,3) = C(7,4))")
V.ok(sp.simplify((2 * x**4 + 1 / x**3) - (2 * x**7 + 1) / x**3) == 0
     and sp.simplify((2 * x**4 + 1 / x**3)**7 - (2 * x**7 + 1)**7 / x**21) == 0,
     "factor común: 2x⁴ + 1/x³ = (2x⁷ + 1)/x³ y (…)⁷ = (2x⁷ + 1)⁷/x²¹")
V.ok(sp.expand((2 * x**7 + 1)**7).coeff(x, 21) == 280 and sp.expand((2 * y + 1)**7).coeff(y, 3) == binom(7, 3) * 2**3 == 280
     and 7 * 3 == 21,
     "factor común: coeficiente de x²¹ en (2x⁷ + 1)⁷ = coeficiente de y³ en (2y + 1)⁷ = 280")
V.ok(sum(binom(7, i) * 2**(7 - i) for i in range(8)) == 3**7 == 2187 == f.subs(x, 1),
     "evaluar en x = 1: suma de coeficientes (2 + 1)⁷ = 3⁷ = 2187")

# 2.3 Método directo y desarrollo completo
V.ok(4 * 3 - 3 * 4 == 0 and 3 + 4 == 7 and sp.expand(4 * (7 - k) - 3 * k - (28 - 7 * k)) == 0 and sp.solve(4 * (7 - k) - 3 * k, k) == [4]
     and [(7 - i, i) for i in range(8) if 4 * (7 - i) - 3 * i == 0] == [(3, 4)],
     "directo: balance de exponentes, 4·3 − 3·4 = 0 con 3 factores 2x⁴ y 4 factores 1/x³ (k = 4); es el único reparto",
     en=("solucion", "con $3$ factores del primero y $4$ del segundo, $4 \\cdot 3 - 3 \\cdot 4 = 0$"))
V.ok(binom(7, 4) * 2**3 == 280, "directo: C(7,4)·2³ = 280", en=("solucion", "Coeficiente: $\\binom{7}{4}\\,2^3 = 280$"))
# Alcance «también con exponentes fraccionarios»: el mismo balance resuelve (√x − 2/x²)^10 (práctica de transferencia)
zz = sp.symbols("zz", positive=True)
V.ok(R(1, 2) * (10 - 2) - 2 * 2 == 0 and sp.expand((zz - 2 / zz**4) ** 10).coeff(zz, 0) == 180
     and [i for i in range(11) if R(1, 2) * (10 - i) - 2 * i == 0] == [2],
     "alcance del método directo: el balance (1/2)(10 − k) − 2k = 0 con exponentes fraccionarios da k = 2 y 180 (práctica c)")
V.ok([binom(7, i) * 2**(7 - i) for i in range(8)] == [128, 448, 672, 560, 280, 84, 14, 1] and [binom(7, i) for i in range(8)] == [1, 7, 21, 35, 35, 21, 7, 1],
     "coeficientes C(7,k)·2^(7−k) = 128, 448, 672, 560, 280, 84, 14, 1 (fila 7 de Pascal: 1, 7, 21, 35, 35, 21, 7, 1)",
     en=("solucion", r"Coeficientes $\binom{7}{k}\,2^{7-k}$"))
V.ok([28 - 7 * i for i in range(8)] == [28, 21, 14, 7, 0, -7, -14, -21] and [i for i in range(8) if 28 - 7 * i == 0] == [4],
     "exponentes del desarrollo completo; solo k = 4 da 0", en=("solucion", r"Exponentes $28 - 7k$: "))
V.ok(sum(binom(7, i) * 2**(7 - i) for i in range(8)) == 2187 == 3**7 and 128 + 448 + 672 + 560 + 280 + 84 + 14 + 1 == 2187,
     "suma de coeficientes = 2187 = 3⁷ (valor en x = 1)",
     en=("solucion", r"Su suma es $2187 = 3^7$"))
V.ok(len([binom(7, i) * 2**(7 - i) for i in range(8)]) == 8 == len([28 - 7 * i for i in range(8)]),
     "el desarrollo completo tiene ocho coeficientes, cada uno un producto C(7,k)·2^(7−k) (prosa del método general)")
V.ok(binom(7, 4) * 2**3 == 280 and 28 - 7 * 4 == 0, "el exponente 0 es el del quinto término, k = 4: 280")

# =============================================================================================
# 3. Trampa: 35 (olvidar 2³) y 560 (elevar el 2 al índice k = 4)
# =============================================================================================
V.ok(binom(7, 4) == 35 and coef((x**4 + 1 / x**3)**7, 0) == 35 and 35 != 280,
     "Trampa: 35 = C(7,4) es el término constante de (x⁴ + 1/x³)⁷, otro binomio")
V.ok(binom(7, 4) * 2**4 == 560 == 35 * 2**4 and coef(f, 7) == 560 and 28 - 7 * 3 == 7 and binom(7, 3) * 2**(7 - 3) == 560
     and 7 - 4 == 3 and 2**3 == 8,
     "Trampa: C(7,4)·2⁴ = 560 (2 elevado al índice k = 4); coincide con el coeficiente del término vecino, el de x⁷ (k = 3)")
V.ok(4 * 3 - 3 * 4 == 0 and 2**3 == 8 and 35 * 8 == 280 and 35 % 8 != 0 and 560 == 35 * 2**4 and 560 != 280,
     "Trampa, comprobación: 3 factores 2x⁴ y 4 factores 1/x³ dan x¹²·x⁻¹² = x⁰ y 2³ = 8; 35 olvida el 8 y 560 = 35·2⁴ lo eleva a k")
V.ok(all(sp.expand(binom(7, i) * 2**(7 - i)) != 280 for i in range(8) if i != 4) and 280 % 8 == 0 and 560 % 8 == 0,
     "Trampa: el 560 también es múltiplo de 8, por lo que «múltiplo de 8» no basta; solo el conteo de factores lo detecta")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex), con k en el segundo sumando
# =============================================================================================
# Gemela: (3x² + 1/x)^6
g = (3 * x**2 + 1 / x)**6
V.ok(all(coef(g, 12 - 3 * i) == binom(6, i) * 3**(6 - i) for i in range(7)) and len(sp.expand(g).as_ordered_terms()) == 7,
     "gemela: el desarrollo completo tiene 7 términos, de coeficientes C(6,k) 3^(6−k) y exponentes 12 − 3k",
     en=("respuestas", "\\Ini{T_{k+1}}{= \\binom{6}{k}\\,(3x^2)^{6-k}"))
V.ok(termino_general_ok(3, 2, 1, -1, 6, lambda i: 12 - 3 * i, lambda i: 3**(6 - i)) and sp.expand(2 * (6 - k) - k - (12 - 3 * k)) == 0
     and sp.expand(12 - 2 * k - k - (12 - 3 * k)) == 0,
     "gemela: (3x²)^(6−k) (1/x)^k = 3^(6−k) x^(2(6−k) − k) = 3^(6−k) x^(12 − 3k)",
     en=[("respuestas", "\\Sig{= \\binom{6}{k}\\,3^{6-k}\\,x^{2(6 - k) - k}}"), ("respuestas", "\\Sig{= \\binom{6}{k}\\,3^{6-k}\\,x^{12 - 3k}}")])
V.ok(sp.solve(sp.Eq(12 - 3 * k, 0), k) == [4], "gemela: 12 − 3k = 0 ⇔ k = 4", en=("respuestas", "\\M{12 - 3k = 0 \\iff k = 4}"))
V.ok(binom(6, 4) == binom(6, 2) == 15 == R(6 * 5, 2 * 1) and 3**2 == 9 and 15 * 9 == 135 == coef(g, 0),
     "gemela: C(6,4)·3² = 15 · 9 = 135 = término constante de SymPy",
     en=("respuestas", "\\M{\\binom{6}{4}\\,3^2 = 15 \\cdot 9 = 135}"))
V.ok([12 - 3 * i for i in range(7)] == [12, 9, 6, 3, 0, -3, -6] and [i for i in range(7) if 12 - 3 * i == 0] == [4],
     "gemela: exponentes 12, 9, 6, 3, 0, −3, −6; solo k = 4 da 0", en=("respuestas", "Los exponentes $12 - 3k$"))
V.ok(coef(g, 0) == 135 and coef(g, 0) != coef(f, 0), "gemela: respuesta ① 135, distinta de la del oficial (280)")
V.ok(binom(6, 4) * 3**4 == 1215 == 15 * 81 and 12 - 3 * 4 == 0 and 6 - 4 == 2 and binom(6, 4) * 3**2 == 135,
     "gemela, «Si se obtuvo 1215»: elevar el 3 al índice k = 4 (3⁴ en vez de 3^(6−4) = 3²)")

# Variación: (x² − 2/x)^9
h = (x**2 - 2 / x)**9
V.ok(all(coef(h, 18 - 3 * i) == binom(9, i) * (-2)**i for i in range(10)) and len(sp.expand(h).as_ordered_terms()) == 10,
     "variación: el desarrollo completo tiene 10 términos, de coeficientes C(9,k)(−2)^k y exponentes 18 − 3k",
     en=("respuestas", "\\Ini[(1)]{T_{k+1}}{= \\binom{9}{k}\\,(x^2)^{9-k}"))
V.ok(all(sp.simplify((x**2)**(9 - i) * (-2 / x)**i - (-2)**i * x**(2 * (9 - i) - i)) == 0
         and sp.simplify((-2)**i * x**(2 * (9 - i) - i) - (-2)**i * x**(18 - 3 * i)) == 0 for i in range(10))
     and sp.expand(2 * (9 - k) - k - (18 - 3 * k)) == 0 and sp.expand(18 - 2 * k - k - (18 - 3 * k)) == 0,
     "variación: (x²)^(9−k) (−2/x)^k = (−2)^k x^(2(9−k) − k) = (−2)^k x^(18 − 3k)",
     en=[("respuestas", "\\Sig{= \\binom{9}{k}\\,(-2)^k\\,x^{2(9 - k) - k}}"), ("respuestas", "\\Sig{= \\binom{9}{k}\\,(-2)^k\\,x^{18 - 3k}}")])
V.ok(sp.solve(sp.Eq(18 - 3 * k, 6), k) == [4], "variación: 18 − 3k = 6 ⇔ k = 4", en=("respuestas", "\\M{18 - 3k = 6 \\iff k = 4}"))
V.ok(binom(9, 4) == 126 == R(9 * 8 * 7 * 6, 4 * 3 * 2 * 1) and (-2)**4 == 16 and 126 * 16 == 2016 == coef(h, 6),
     "variación (1): C(9,4)(−2)⁴ = 126 · 16 = 2016 = coeficiente de x⁶ de SymPy",
     en=("respuestas", "\\M{\\binom{9}{4}\\,(-2)^4 = 126 \\cdot 16 = 2016}"))
V.ok(sp.solve(sp.Eq(18 - 3 * k, 5), k) == [R(13, 3)] and 13 % 3 != 0,
     "variación (2): 18 − 3k = 5 ⇔ 3k = 13, sin solución entera", en=("respuestas", "\\M{18 - 3k = 5 \\iff 3k = 13}"))
V.ok(coef(h, 5) == 0 and all((18 - 3 * i) % 3 == 0 for i in range(10)),
     "variación (2): los exponentes 18 − 3k son múltiplos de 3 y SymPy da coeficiente 0 en x⁵",
     en=[("respuestas", "13 no es múltiplo de 3")])
V.ok([18 - 3 * i for i in range(10)] == [18, 15, 12, 9, 6, 3, 0, -3, -6, -9] and 5 not in [18 - 3 * i for i in range(10)],
     "variación (2): exponentes 18, 15, 12, 9, 6, 3, 0, −3, −6, −9",
     en=("respuestas", "Los exponentes, para $k = 0, 1, \\dots, 9$"))
V.ok(coef(h, 6) == 2016 and coef(h, 6) not in (280, 135) and coef(h, 6) != coef(f, 0),
     "variación: ninguna respuesta coincide con la del oficial")
V.ok(binom(9, 5) * (-2)**5 == -4032 == 126 * (-32) and 2 * 4 - 5 == 3 and coef(h, 3) == -4032,
     "variación, «Si se obtuvo −4032»: es el coeficiente de x³ (4 factores x², 5 factores −2/x)")

# Transferencia: (√x − 2/x²)^10, con z = √x (z > 0) para que SymPy maneje los exponentes fraccionarios
z = sp.symbols("z", positive=True)
tt = sp.expand((z - 2 / z**4)**10)  # √x = z y x² = z⁴: x^e = z^(2e)
exps = [R(10 - i, 2) - 2 * i for i in range(11)]
V.ok(exps == [5 - R(5, 2) * i for i in range(11)]
     and all(tt.coeff(z, int(2 * e)) == binom(10, i) * (-2)**i for i, e in enumerate(exps)) and len(tt.as_ordered_terms()) == 11,
     "transferencia: el desarrollo completo (con z = √x) tiene 11 términos, de coeficientes C(10,k)(−2)^k y exponentes 5 − 5k/2",
     en=("respuestas", "\\Ini[(1)]{T_{k+1}}{= \\binom{10}{k}\\,(x^{1/2})^{10-k}"))
V.ok(all(sp.simplify(sp.sqrt(x)**(10 - i) * (-2 / x**2)**i - (-2)**i * x**(R(10 - i, 2) - 2 * i)) == 0 for i in range(11))
     and sp.simplify(R(1, 2) * (10 - k) - 2 * k - (5 - R(5, 2) * k)) == 0 and sp.simplify(5 - k / 2 - 2 * k - (5 - R(5, 2) * k)) == 0,
     "transferencia: (x^(1/2))^(10−k) (−2x^(−2))^k = (−2)^k x^((10−k)/2 − 2k) = (−2)^k x^(5 − 5k/2)",
     en=[("respuestas", "\\Sig{= \\binom{10}{k}\\,(-2)^k\\,x^{\\frac{10 - k}{2} - 2k}}"),
         ("respuestas", "\\Sig{= \\binom{10}{k}\\,(-2)^k\\,x^{5 - \\frac{5k}{2}}}")])
V.ok(sp.solve(sp.Eq(5 - R(5, 2) * k, 0), k) == [2], "transferencia (1): 5 − 5k/2 = 0 ⇔ k = 2",
     en=("respuestas", "\\M{5 - \\dfrac{5k}{2} = 0 \\iff k = 2}"))
V.ok(binom(10, 2) == 45 == R(10 * 9, 2 * 1) and (-2)**2 == 4 and 45 * 4 == 180 == tt.coeff(z, 0),
     "transferencia (1): C(10,2)(−2)² = 45 · 4 = 180 = término independiente de SymPy",
     en=("respuestas", "\\M{\\binom{10}{2}\\,(-2)^2 = 45 \\cdot 4 = 180}"))
enteros = [i for i in range(11) if (5 - R(5, 2) * i).is_integer]
V.ok(enteros == [0, 2, 4, 6, 8, 10] and all((5 - R(5, 2) * i).is_integer == (i % 2 == 0) for i in range(11)),
     "transferencia (2): 5 − 5k/2 es entero ⇔ k es par; son 6 valores",
     en=[("respuestas", "es entero si y solo si $k$ es par"), ("respuestas", "6 términos")])
V.ok([5 - R(5, 2) * i for i in enteros] == [5, 0, -5, -10, -15, -20],
     "transferencia (2): exponentes enteros 5, 0, −5, −10, −15, −20 (el 0 es el de k = 2)",
     en=("respuestas", "Sus exponentes son"))
V.ok(sp.solve(10 - 3 * k, k) == [R(10, 3)] and not R(10, 3).is_integer and sp.expand((10 - k) - 2 * k - (10 - 3 * k)) == 0,
     "transferencia, «Si se obtuvo: no hay término independiente»: con √x tomado como x el exponente es 10 − 3k, sin raíz entera")
V.ok(180 not in (280, 135, 2016), "transferencia: ninguna respuesta coincide con la del oficial")

# =============================================================================================
# 4 bis. Prácticas adicionales (practica.tex, tras la transferencia): combinada (d) y números con
# intención (f). Las respuestas no coinciden con la clave de ningún oficial; cada cifra se contrasta
# con SymPy y la propiedad de la intención se comprueba contra el desarrollo completo.
# =============================================================================================


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(datos, encoding="utf-8-sig"))}


def sin_coincidencia(nombre, resp):
    """Ninguna clave oficial es igual al conjunto de respuestas, ni está contenida en él (si tiene varias
    casillas), ni, si la práctica tiene una sola respuesta, es esa respuesta."""
    resp = {_norm_clave(t_) for t_ in resp}
    iguales = [i for i, cl in _claves.items() if set(cl) == resp]
    contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= resp]
    unica = [i for i, cl in _claves.items() if len(resp) == 1 and cl == tuple(resp)]
    V.ok(not iguales and not contenidas and not unica,
         f"práctica {nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")


kk_, = V.simbolos("kk_")


def tiene_constante(a_, ea, b_, eb, nn):
    """¿(a_ x^ea + b_ x^eb)^nn tiene término constante? (desarrollo completo)"""
    return coef((a_ * x**ea + b_ * x**eb) ** nn, 0) != 0


# ---- Combinada (d): coeficientes de (1 + 2x)^n y desigualdad de segundo grado (CUA.DESIG)
ck = lambda nn, kk: coef((1 + 2 * x) ** nn, kk)  # noqa: E731
V.ok(all(ck(nn, kk) == binom(nn, kk) * 2**kk for nn in range(0, 13) for kk in range(0, nn + 1)),
     "combinada: el coeficiente de x^k en (1 + 2x)^n es C(n, k)·2^k (n = 0, …, 12)",
     en=("respuestas:combinada", r"c_k = \binom{n}{k}\,2^k,\quad c_4 = 16\binom{n}{4},\quad c_2 = 4\binom{n}{2}"))
V.ok(all(ck(nn, 4) * 1 == 16 * binom(nn, 4) and ck(nn, 2) == 4 * binom(nn, 2) for nn in range(4, 13))
     and sp.simplify(sp.expand_func(16 * binom(n, 4) - 20 * binom(n, 2)) - 4 * (sp.expand_func(4 * binom(n, 4)) - 5 * sp.expand_func(binom(n, 2)))) == 0,
     "combinada (1): c_4 > 5c_2 ⇔ 16C(n,4) > 20C(n,2) ⇔ 4C(n,4) > 5C(n,2)",
     en=("respuestas:combinada", r"c_4 > 5c_2 \iff 4\binom{n}{4} > 5\binom{n}{2}"))
V.ok(sp.simplify(sp.expand_func(binom(n, 4)) - (n - 2) * (n - 3) / 12 * sp.expand_func(binom(n, 2))) == 0
     and all(binom(nn, 4) == R((nn - 2) * (nn - 3), 12) * binom(nn, 2) for nn in range(4, 20)),
     "combinada (1): C(n,4) = (n − 2)(n − 3)/12 · C(n,2)",
     en=("respuestas:combinada", r"\binom{n}{4} = \dfrac{(n - 2)(n - 3)}{12}\binom{n}{2}"))
V.ok(sp.expand((n - 2) * (n - 3) - 15) == n**2 - 5 * n - 9
     and sp.expand(3 * ((n - 2) * (n - 3) / 3 - 5)) == n**2 - 5 * n - 9,
     "combinada (1): (n − 2)(n − 3)/3 > 5 ⇔ (n − 2)(n − 3) > 15 ⇔ n² − 5n − 9 > 0",
     en=("respuestas:combinada", r"\dfrac{(n - 2)(n - 3)}{3} > 5 \iff n^2 - 5n - 9 > 0"))
V.ok(sp.discriminant(n**2 - 5 * n - 9, n) == 25 + 36 == 61 and set(sp.solve(n**2 - 5 * n - 9, n)) == {(5 - sp.sqrt(61)) / 2, (5 + sp.sqrt(61)) / 2},
     "combinada (1): D = 25 + 36 = 61, n = (5 ± √61)/2",
     en=("respuestas:combinada", r"D = 25 + 36 = 61,\quad n = \dfrac{5 \pm \sqrt{61}}{2}"))
sol_n = [nn for nn in range(4, 80) if ck(nn, 4) > 5 * ck(nn, 2)]
V.ok(7 < sp.sqrt(61) < 8 and 6 < (5 + sp.sqrt(61)) / 2 < R(13, 2) and sol_n == list(range(7, 80))
     and 6**2 - 5 * 6 - 9 == -3 and 7**2 - 5 * 7 - 9 == 5,
     "combinada (1): 7 < √61 < 8, la raíz positiva está entre 6 y 6.5; el conjunto {n ≥ 4: c_4 > 5c_2} es {7, 8, …} (n = 4, …, 79)",
     en=("respuestas:combinada", r"Como $7 < \sqrt{61} < 8$"))
V.ok(ck(6, 4) == 240 == 16 * 15 and 5 * ck(6, 2) == 300 == 20 * 15 and ck(7, 4) == 560 == 16 * 35 and 5 * ck(7, 2) == 420 == 20 * 21
     and 240 < 300 and 560 > 420,
     "combinada (1): n = 6 → c_4 = 240 < 300 = 5c_2; n = 7 → c_4 = 560 > 420 = 5c_2",
     en=("respuestas:combinada", r"con $n = 6$, $c_4 = 240 < 300 = 5c_2$"))
V.ok(all(sp.simplify(sp.expand_func(binom(10, kk + 1) * 2 ** (kk + 1) / (binom(10, kk) * 2**kk)) - 2 * (10 - kk) / (kk + 1)) == 0 for kk in range(0, 10))
     and all(R(binom(10, kk + 1) * 2 ** (kk + 1), binom(10, kk) * 2**kk) == R(2 * (10 - kk), kk + 1) for kk in range(10)),
     "combinada (2): c_{k+1}/c_k = 2(10 − k)/(k + 1) para k = 0, …, 9",
     en=("respuestas:combinada", r"\dfrac{c_{k+1}}{c_k} = \dfrac{2\,(10 - k)}{k + 1}"))
V.ok(sp.solveset(2 * (10 - kk_) > kk_ + 1, kk_, sp.S.Reals) == sp.Interval.open(-sp.oo, R(19, 3))
     and sp.expand(20 - 2 * kk_ - (kk_ + 1)) == 19 - 3 * kk_
     and [kk for kk in range(10) if R(2 * (10 - kk), kk + 1) > 1] == list(range(0, 7)),
     "combinada (2): 2(10 − k)/(k + 1) > 1 ⇔ 20 − 2k > k + 1 ⇔ k < 19/3 (k = 0, …, 6)",
     en=("respuestas:combinada", r"\dfrac{2\,(10 - k)}{k + 1} > 1 \iff 20 - 2k > k + 1 \iff k < \dfrac{19}{3}"))
cs = [ck(10, kk) for kk in range(11)]
V.ok(cs == [binom(10, kk) * 2**kk for kk in range(11)] and cs.index(max(cs)) == 7 and max(cs) == 15360
     and all(cs[i] < cs[i + 1] for i in range(7)) and all(cs[i] > cs[i + 1] for i in range(7, 10)) and cs.count(max(cs)) == 1,
     "combinada (2): c_0 < ⋯ < c_7 > c_8 > ⋯ > c_10, con máximo único c_7 = 15360",
     en=("respuestas:combinada", r"Los coeficientes crecen hasta $c_7$"))
V.ok(binom(10, 7) == 120 and 2**7 == 128 and 120 * 128 == 15360 == cs[7],
     "combinada (2): c_7 = C(10,7)·2⁷ = 120·128 = 15360",
     en=("respuestas:combinada", r"c_7 = \binom{10}{7}\,2^7 = 120 \cdot 128 = 15360"))
V.ok(cs[6] == 210 * 64 == 13440 and cs[8] == 45 * 256 == 11520 and cs[6] < cs[7] > cs[8],
     "combinada (2): c_6 = 13440 y c_8 = 11520 son menores que c_7",
     en=("respuestas:combinada", r"c_6 = 210 \cdot 64 = 13440"))
V.ok(R(2 * (10 - 6), 6 + 1) == R(8, 7) > 1 and cs[7] > cs[6] and cs[6] == 13440,
     "combinada, «Si se obtuvo c_6 = 13440»: con k = 6, c_7/c_6 = 8/7 > 1, así que c_7 > c_6")
# La combinada usa de verdad los dos sub-temas: sin la desigualdad no se decide cuándo c_4 > 5c_2 ni dónde crece c_k
V.ok(sp.Poly(n**2 - 5 * n - 9, n).degree() == 2 and sp.discriminant(n**2 - 5 * n - 9, n) > 0
     and not sp.sqrt(61).is_integer,
     "combinada: (1) es una desigualdad de segundo grado en n con raíces irracionales (CUA.DESIG): hay que decidir entre n = 6 y n = 7")
sin_coincidencia("combinada", {r"n\ge7", "15360"})

# ---- Números con intención (f): (2x⁴ + 1/x³)^n y n múltiplo de 7 = 4 + 3 (exponentes primos entre sí)
V.ok(all(coef((2 * x**4 + x**-3) ** nn, 4 * nn - 7 * kk) == binom(nn, kk) * 2 ** (nn - kk) for nn in range(1, 10) for kk in range(nn + 1)),
     "intención: T_{k+1} = C(n,k) 2^(n−k) x^(4n − 7k), con k = factores 1/x³ (n = 1, …, 9)",
     en=[("respuestas:intencion", r"\Ini{T_{k+1}}{= \binom{n}{k}\,(2x^4)^{n-k}\left(\dfrac{1}{x^3}\right)^{k}}"),
         ("respuestas:intencion", r"\Sig{= \binom{n}{k}\,2^{n-k}\,x^{4n - 7k}}")])
con_14 = [nn for nn in range(1, 31) if tiene_constante(2, 4, 1, -3, nn)]
V.ok(con_14 == [7, 14, 21, 28] and sp.gcd(4, 3) == 1 and sp.gcd(7, 4) == 1 and 4 + 3 == 7
     and all(tiene_constante(2, 4, 1, -3, nn) == (nn % 7 == 0) for nn in range(1, 31)),
     "intención (1): (2x⁴ + 1/x³)^n tiene término constante exactamente cuando 7 | n (n = 1, …, 30: 7, 14, 21, 28); propiedad: 4 y 3 coprimos, 4 + 3 = 7",
     en=[("respuestas:intencion", r"\M{4n - 7k = 0 \iff 7k = 4n}"),
         ("respuestas:intencion", r"Como $7$ no divide a $4$"),
         ("respuestas:intencion", r"Para $n \le 30$")])
V.ok([(nn, R(4 * nn, 7)) for nn in con_14] == [(7, 4), (14, 8), (21, 12), (28, 16)] and all(0 <= R(4 * nn, 7) <= nn for nn in con_14),
     "intención (1): con n = 7m, k = 4m = 4n/7, entre 0 y n: k = 4, 8, 12, 16")
c14 = coef((2 * x**4 + x**-3) ** 14, 0)
V.ok(c14 == 192192 == binom(14, 8) * 2**6 == 3003 * 64 and binom(14, 8) == binom(14, 6) == 3003 and 4 * 14 - 7 * 8 == 0,
     "intención (2): el término constante de (2x⁴ + 1/x³)^14 es C(14,8)·2⁶ = 3003·64 = 192192 (k = 8)",
     en=("respuestas:intencion", r"\binom{14}{8}\,2^{6} = 3003 \cdot 64 = 192192"))
V.ok(all(coef(sp.expand((2 * x**4 + x**-3) ** nn), 0) == 0 for nn in (1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13)),
     "intención: contraejemplo, con n no múltiplo de 7 (1–6, 8–13) el término constante es 0")
V.ok(all((coef((2 * x**4 + x**-2) ** nn, 0) != 0) == (nn % 3 == 0) for nn in range(1, 31))
     and min(nn for nn in range(1, 31) if tiene_constante(2, 4, 1, -2, nn)) == 3 and 3 % 6 != 0,
     "intención (3): (2x⁴ + 1/x²)^n tiene término constante exactamente cuando 3 | n; el menor es n = 3, que no es múltiplo de 4 + 2 = 6",
     en=[("respuestas:intencion", r"\M{4n - 6k = 0 \iff 3k = 2n}"),
         ("respuestas:intencion", r"Con $n = 3$ y $k = 2$"),
         ("respuestas:intencion", r"$n = 3$ no es múltiplo de $4 + 2 = 6$")])
V.ok(all(sp.expand(4 * (nn - kk) - 2 * kk - (4 * nn - 6 * kk)) == 0 for nn in range(1, 5) for kk in range(nn + 1))
     and all(coef((2 * x**4 + x**-2) ** nn, 4 * nn - 6 * kk) == binom(nn, kk) * 2 ** (nn - kk) for nn in range(1, 9) for kk in range(nn + 1)),
     "intención (3): T_{k+1} = C(n,k) 2^(n−k) x^(4n − 6k) (n = 1, …, 8)",
     en=[("respuestas:intencion", r"\Ini[(3)]{T_{k+1}}{= \binom{n}{k}\,2^{n-k}\,x^{4(n - k) - 2k}}"),
         ("respuestas:intencion", r"\Sig{= \binom{n}{k}\,2^{n-k}\,x^{4n - 6k}}")])
V.ok(not R(4, 6).is_integer and not R(8, 6).is_integer and 4 * 3 - 6 * 2 == 0,
     "intención (3): con n = 1 y n = 2, 6k = 4 y 6k = 8 no tienen solución entera")
# La propiedad «n múltiplo de la suma de los exponentes» vale con exponentes primos entre sí y falla si no lo son
parejas_coprimas = [(4, 3), (3, 2), (2, 1), (5, 3), (5, 2)]
V.ok(all(tiene_constante(2, p_, 1, -q_, nn) == (nn % (p_ + q_) == 0) for p_, q_ in parejas_coprimas for nn in range(1, 25)),
     "intención: con exponentes primos entre sí (4,3), (3,2), (2,1), (5,3), (5,2), hay término constante ⇔ (p + q) | n (n = 1, …, 24)")
V.ok(tiene_constante(2, 4, 1, -2, 3) and 3 % (4 + 2) != 0 and not any(sp.gcd(p_, q_) == 1 for p_, q_ in [(4, 2)]),
     "intención: contraejemplo, con (4, 2), de máximo común divisor 2, n = 3 tiene término constante y 6 ∤ 3")
# La gemela (3x² + 1/x)^6 conserva la propiedad: exponentes 2 y 1 primos entre sí, 2 + 1 = 3 divide a 6
V.ok(sp.gcd(2, 1) == 1 and 6 % (2 + 1) == 0 and tiene_constante(3, 2, 1, -1, 6) and coef((3 * x**2 + 1 / x) ** 6, 0) == 135
     and all(tiene_constante(3, 2, 1, -1, nn) == (nn % 3 == 0) for nn in range(1, 25)),
     "gemela: (3x² + 1/x)^6 conserva la propiedad del oficial: exponentes 2 y −1 coprimos, n = 6 múltiplo de 2 + 1 = 3, y el término constante es 135")
V.ok(sp.expand((2 * x**4 + x**-3) ** 4).coeff(x, 0) == 0 and sorted(4 * 4 - 7 * kk for kk in range(5)) == [-12, -5, 2, 9, 16],
     "intención, «Si se obtuvo n = 4, 8, 12, …»: con n = 4 los exponentes son 16, 9, 2, −5, −12 y ninguno es 0")
sin_coincidencia("intención (1)", {"7", "14", "21", "28"})
sin_coincidencia("intención (2)", {"192192"})
sin_coincidencia("intención (3)", {"3"})

V.fin()
