"""Verificación de MEXT 2014 · Sección 1 · Pregunta 2 (B2014-1-2).

La máquina comprueba sola las cifras de los renglones; aquí van la clave, el término general con
letras (n, k, p, q, α, β, a), con sus hipótesis (n entero no negativo, p ≠ q) y los contraejemplos de cada una, la unicidad de la raíz real (con los casos k par: c > 0, c = 0, c < 0), el
método directo por balance de exponentes, el desarrollo completo con a simbólico, la Trampa cuantificada
(sustitución en el término original), las citas a MEXT 2009 y 2017 y las prácticas con sus soluciones.

Uso:  python contenido/oficiales/B2014-1-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a = V.simbolos("x a")
C = sp.binomial
R = sp.S.Reals
probs = {rr["id"]: rr for rr in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
claves = {i: probs[i]["respuesta_oficial"].strip() for i in probs}


def termino(n, k, base1, base2):
    """Término de lugar k + 1 de (base1 + base2)^n."""
    return C(n, k) * base1 ** (n - k) * base2**k


def coef(expr, m):
    """Coeficiente de x^m en una expresión con potencias enteras de x (positivas y negativas)."""
    return sp.expand(expr).coeff(x, m)


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
pot = sp.expand((x**3 + a / x**2) ** 5)
terminos = [sp.expand(termino(5, k, x**3, a / x**2)) for k in range(6)]
V.ok(sum(terminos) == pot and all(terminos[k] == C(5, k) * a**k * x ** (15 - 5 * k) for k in range(6)),
     "T_{k+1} = C(5, k)(x³)^(5−k)(a/x²)^k = C(5, k) a^k x^(15−5k), k = 0, …, 5 (suman la potencia desarrollada)",
     en=[("solucion", r"T_{k+1} = \binom{5}{k}\,(x^3)^{5-k}\left(\dfrac{a}{x^2}\right)^{k}"),
         ("solucion", r"= \binom{5}{k}\,a^k\,x^{3(5-k)}\,x^{-2k}"),
         ("solucion", r"= \binom{5}{k}\,a^k\,x^{15-5k}")])
V.ok(sp.solve(15 - 5 * sp.Symbol("k"), sp.Symbol("k")) == [3] and 0 <= 3 <= 5,
     "término constante: 15 − 5k = 0 ⇒ k = 3, con 0 ≤ 3 ≤ 5",
     en=("solucion", "Término constante: $15 - 5k = 0$"))
c3 = coef(pot, 0)
V.ok(c3 == 10 * a**3 and C(5, 3) == sp.factorial(5) / (sp.factorial(2) * sp.factorial(3)) == 10,
     "el coeficiente del término constante es C(5, 3) a³ = 10a³ (comprobado en el desarrollo completo)",
     en=("solucion", r"\binom{5}{3}\,a^3 = \dfrac{5!}{2!\,3!}\,a^3 = 10a^3"))
V.ok(sp.solveset(sp.Eq(10 * a**3, -270), a, R) == sp.FiniteSet(-3) and sp.solveset(sp.Eq(a**3, -27), a, R) == sp.FiniteSet(-3),
     "10a³ = −270 ⇔ a³ = −27; en los reales, a = −3 es la única solución",
     en=[("solucion", r"10a^3 = -270 \iff a^3 = -27"), ("solucion", r"\M{a = -3}")])
V.clave([sp.solveset(sp.Eq(c3, -270), a, R).args[0]])
V.ok(float(V.fila["puntos"]) == 10.0 and V.fila["casillas"] == "1", "una casilla de 10 puntos")
V.ok(sp.simplify(10 * (x**3) ** 2 * (-3 / x**2) ** 3 - (10 * x**6 * (-27) / x**6)) == 0
     and sp.simplify(10 * (x**3) ** 2 * (-3 / x**2) ** 3) == -270,
     "comprobación: 10 (x³)²(−3/x²)³ = 10 x⁶ (−27)/x⁶ = −270 (no depende de x)",
     en=("solucion", r"10\,(x^3)^2\left(\dfrac{-3}{x^2}\right)^3 = 10\,x^6\cdot\dfrac{-27}{x^6} = -270"))
V.ok(coef(sp.expand((x**3 - 3 / x**2) ** 5), 0) == -270, "con a = −3 el término constante del desarrollo completo es −270")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: (α x^p + β x^q)^n, T_{k+1} = C(n, k) α^(n−k) β^k x^(pn − (p−q)k), con n entero no negativo y p ≠ q
al, be = V.simbolos("alpha beta")
ok_gen = True
for n in range(0, 7):
    for p in range(1, 5):
        for q in range(-4, 5):
            if q == p:
                continue
            for k in range(n + 1):
                t = termino(n, k, al * x**p, be * x**q)
                if sp.simplify(t - C(n, k) * al ** (n - k) * be**k * x ** (p * n - (p - q) * k)) != 0:
                    ok_gen = False
V.ok(ok_gen, "T_{k+1} de (αx^p + βx^q)^n = C(n, k) α^(n−k) β^k x^(pn − (p−q)k) (n ≤ 6, p de 1 a 4, q de −4 a 4, p ≠ q)",
     en=[(r"solucion", r"\Ini{T_{k+1}}{= \binom{n}{k}\,(\alpha x^p)^{n-k}\,(\beta x^q)^{k}}"),
         ("solucion", r"\Sig{= \binom{n}{k}\,\alpha^{n-k} \beta^k\,x^{pn - (p-q)k}}")])
kk = sp.Symbol("k")
V.ok(all(sp.solve(sp.Symbol("e") - (p * n - (p - q) * kk), kk) == [(p * n - sp.Symbol("e")) / (p - q)]
         for p in range(1, 5) for q in range(-4, 5) for n in range(0, 7) if p != q),
     "exponente pedido m: pn − (p − q)k = m ⇔ k = (pn − m)/(p − q), con p ≠ q",
     en=("solucion", r"Exponente pedido $m$"))
# Contraejemplos de las hipótesis de la Regla 1
# (a) p = q: todos los términos tienen el mismo exponente, el exponente pedido no fija k (y no hay división por p − q)
V.ok(all(sp.expand(termino(4, j, 2 * x**3, 5 * x**3)).as_independent(x)[1] == x**12 for j in range(5))
     and [j for j in range(5) if 3 * (4 - j) + 3 * j == 12] == list(range(5))
     and sp.expand((2 * x**3 + 5 * x**3) ** 4).coeff(x, 12) == 7**4 != C(4, 2) * 2**2 * 5**2,
     "contraejemplo de p ≠ q: en (2x³ + 5x³)⁴ los cinco valores de k dan exponente 12; el exponente no determina k y el coeficiente de x¹² es 7⁴, no el de un solo término")
# (b) n no entero (o negativo): el desarrollo tiene infinitos términos y existe coeficiente ≠ 0 con «k > n»
V.ok(sp.series((1 + x) ** sp.Rational(1, 2), x, 0, 5).removeO().coeff(x, 3) != 0
     and sp.series(1 / (1 + x), x, 0, 5).removeO().coeff(x, 3) == -1,
     "contraejemplo de «n entero no negativo»: (1 + x)^(1/2) y (1 + x)^(−1) tienen coeficiente no nulo en x³ aunque k = 3 no está entre 0 y n")
V.ok(sp.Rational(3 * 5 - 0, 3 - (-2)) == 3 and sp.Rational(15 - 5, 5) == 2 and C(5, 2) == 10
     and coef(pot, 5) == 10 * a**2
     and sp.expand(termino(5, 3, al * x**3, be * x ** (-2)).subs({al: 1, be: a})) == 10 * a**3,
     "con α = 1, β = a, p = 3, q = −2, n = 5: m = 0 ⇒ k = 3; m = 5 ⇒ k = 2 y el coeficiente de x⁵ es C(5, 2) a² = 10a²")
exps5 = [15 - 5 * k for k in range(6)]
exps6 = [18 - 5 * k for k in range(7)]
V.ok(exps5 == [15, 10, 5, 0, -5, -10] and 0 in exps5 and exps6 == [18, 13, 8, 3, -2, -7, -12] and 0 not in exps6
     and coef((x**3 + a / x**2) ** 6, 0) == 0,
     "exponentes en n = 5: 15, 10, 5, 0, −5, −10; en n = 6: 18, 13, 8, 3, −2, −7, −12, sin 0 (el término constante vale 0)")
# Citas: MEXT 2009 · 1-(2) (coeficiente en el primer sumando: factor α^(n−k)) y MEXT 2017 · 1-(5) (evaluar en x = 1)
p09 = probs["B2009-1-2"]
V.ok("constant term" in p09["enunciado"] and claves["B2009-1-2"] == "280"
     and sp.expand((2 * x**4 + 1 / x**3) ** 7).coeff(x, 0) == 280
     and sp.expand(termino(7, 4, 2 * x**4, 1 / x**3)).coeff(x, 0) == C(7, 4) * 2**3,
     "cita: MEXT 2009 · 1-(2) es el término constante de (2x⁴ + 1/x³)^7, con el factor α^(n−k) del primer sumando (clave 280)")
p17 = probs["B2017-1-5"]
V.ok("sum" in p17["enunciado"] and claves["B2017-1-5"] == "1024"
     and sp.expand(sp.expand((x**3 + a / x**2) ** 5).subs(x, 1) - (1 + a) ** 5) == 0
     and sp.expand(sum(sp.expand((x**3 + a / x**2) ** 5).coeff(x, 15 - 5 * k) for k in range(6)) - (1 + a) ** 5) == 0
     and sum(C(10, k) for k in range(11)) == 2**10,
     "cita: MEXT 2017 · 1-(5) suma coeficientes binomiales (clave 1024); la suma de todos los coeficientes de (x³ + a/x²)^5 es el valor en x = 1, (1 + a)^5")

# 2.2 Unicidad de la raíz real
V.ok(sp.expand((a + 3) * (a**2 - 3 * a + 9) - (a**3 + 27)) == 0,
     "a³ + 27 = (a + 3)(a² − 3a + 9)")
V.ok(sp.discriminant(a**2 - 3 * a + 9, a) == 9 - 36 == -27 and sp.solveset(a**2 - 3 * a + 9, a, R) == sp.EmptySet,
     "a² − 3a + 9: discriminante 9 − 36 = −27 < 0, sin raíces reales",
     en=("solucion", r"\M{a^2 - 3a + 9 = 0}: discriminante $9 - 36 = -27 < 0$"))
z = sp.Symbol("z")
raices = sp.solve(z**2 - 3 * z + 9, z)
V.ok(set(raices) == {(3 + 3 * sp.sqrt(3) * sp.I) / 2, (3 - 3 * sp.sqrt(3) * sp.I) / 2}
     and sp.solveset(a**3 + 27, a, R) == sp.FiniteSet(-3),
     "las otras dos raíces de a³ = −27 son (3 ± 3√3 i)/2, no reales; la única real es −3",
     en=("solucion", r"única raíz real, $a = -3$"))
V.ok(all(len(sp.solveset(a**3 - cv, a, R)) == 1 for cv in (-27, -1, 0, 8, 125))
     and len(sp.solveset(a**2 - 27, a, R)) == 2 and sp.solveset(a**2 + 27, a, R) == sp.EmptySet,
     "k impar: a^k = c tiene una raíz real; k par: a² = 27 tiene dos (±3√3) y a² = −27 ninguna")
V.ok(all(len(sp.solveset(a**kk - cv, a, R)) == 1 for kk in (1, 3, 5, 7) for cv in (-27, -1, 0, 8, 125))
     and all(len(sp.solveset(a**kk - cv, a, R)) == 2 for kk in (2, 4, 6) for cv in (1, 8, 16, 125))
     and all(sp.solveset(a**kk, a, R) == sp.FiniteSet(0) for kk in (2, 4, 6))
     and all(sp.solveset(a**kk + 1, a, R) == sp.EmptySet and sp.solveset(a**kk - (-8), a, R) == sp.EmptySet for kk in (2, 4, 6)),
     "k par: a^k = c tiene dos raíces reales si c > 0, una (a = 0) si c = 0 y ninguna si c < 0; k impar, una (k = 1, 3, 5, 7)")

# 2.3 Método directo y general
# Balance de exponentes: 2 factores x³ (+3 cada uno) y 3 factores a/x² (−2 cada uno) con 5 factores en total
V.ok(3 * 2 - 2 * 3 == 0 and 2 + 3 == 5 and 3 * (5 - 3) - 2 * 3 == 0
     and [(i, 5 - i) for i in range(6) if 3 * i - 2 * (5 - i) == 0] == [(2, 3)],
     "método directo: balance de exponentes, 3·2 − 2·3 = 0 con 2 factores x³ y 3 factores a/x² (k = 3); es el único reparto",
     en=("solucion", r"con $5$ factores, $3 \cdot 2 - 2 \cdot 3 = 0$"))
V.ok(C(5, 3) == 10 and sp.solveset(10 * a**3 + 270, a, R) == sp.FiniteSet(-3),
     "método directo: coeficiente C(5, 3) a³ = 10a³ = −270, de donde a = −3",
     en=("solucion", r"Coeficiente: $\binom{5}{3}\,a^3 = 10a^3 = -270$"))
V.ok([C(5, k) for k in range(6)] == [1, 5, 10, 10, 5, 1], "fila 5 del triángulo de Pascal: 1, 5, 10, 10, 5, 1")
# Método general: desarrollo completo con a como letra (no parte del resultado a = −3)
des_a = x**15 + 5 * a * x**10 + 10 * a**2 * x**5 + 10 * a**3 + 5 * a**4 / x**5 + a**5 / x**10
V.ok(sp.expand((x**3 + a / x**2) ** 5 - des_a) == 0
     and [sp.expand(des_a).coeff(x, 15 - 5 * k) for k in range(6)] == [C(5, k) * a**k for k in range(6)]
     and [15 - 5 * k for k in range(6)] == [15, 10, 5, 0, -5, -10] and [C(5, k) for k in range(6)] == [1, 5, 10, 10, 5, 1],
     "método general: (x³ + a/x²)^5 = x¹⁵ + 5a x¹⁰ + 10a² x⁵ + 10a³ + 5a⁴/x⁵ + a⁵/x¹⁰, con a simbólico "
     "(coeficientes C(5, k) a^k, fila de Pascal 1, 5, 10, 10, 5, 1, exponentes 15 − 5k)",
         ("solucion", r"\M{x^{15} + 5a\,x^{10} + 10a^2x^5 + 10a^3 + 5a^4x^{-5} + a^5x^{-10}}"))
expos = [m for m in range(-12, 18) if sp.expand(des_a).coeff(x, m) != 0]
V.ok(expos == [-10, -5, 0, 5, 10, 15] and sp.expand(des_a).coeff(x, 0) == 10 * a**3
     and sum(1 for k in range(6) if 15 - 5 * k == 0) == 1
     and sp.solveset(sp.Eq(10 * a**3, -270), a, R) == sp.FiniteSet(-3),
     "método general: el único término sin x es 10a³ (exponentes 15 − 5k, solo k = 3 da 0); 10a³ = −270 ⇒ a = −3 en ℝ")
# El método general no presupone a = −3: con a simbólico reproduce el desarrollo particular con a = −3
V.ok(sp.expand(des_a.subs(a, -3) - (x**15 - 15 * x**10 + 90 * x**5 - 270 + 405 / x**5 - 243 / x**10)) == 0
     and [C(5, k) * (-3) ** k for k in range(6)] == [1, -15, 90, -270, 405, -243]
     and not des_a.free_symbols - {x, a} and a in des_a.free_symbols,
     "método general: el desarrollo depende de a (no de su valor); con a = −3 se reduce a "
     "x¹⁵ − 15x¹⁰ + 90x⁵ − 270 + 405/x⁵ − 243/x¹⁰")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.solveset(sp.Eq(10 * a, -270), a, R) == sp.FiniteSet(-27)
     and sp.simplify((a / x**2) ** 3 - a**3 / x**6) == 0 and sp.simplify((a / x**2) ** 3 - a / x**6) != 0
     and 10 * (-27) ** 3 == -196830 and 10 * (-3) ** 3 == -270 and 10 * (-27) ** 3 != -270,
     "Trampa: (a/x²)³ = a³/x⁶ y no a/x⁶; con a = −27 el término vale 10·(−27)³ = −196830 ≠ −270; con a = −3, −270")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
otras = {claves[i] for i in ("B2017-1-5", "B2014-1-2", "B2009-1-2")}
# Gemela: (x³ + a/x)^4, término constante −500 ⇒ a = −5
gp = sp.expand((x**3 + a / x) ** 4)
gt = [sp.expand(termino(4, k, x**3, a / x)) for k in range(5)]
V.ok(sum(gt) == gp and all(gt[k] == C(4, k) * a**k * x ** (12 - 4 * k) for k in range(5)),
     "gemela: T_{k+1} = C(4, k) a^k x^(12−4k), k = 0, …, 4",
     en=[("respuestas", r"T_{k+1}}{= \binom{4}{k}\,(x^3)^{4-k}\left(\dfrac{a}{x}\right)^{k}"),
         ("respuestas", r"\Sig{= \binom{4}{k}\,a^k\,x^{12-4k}}")])
V.ok(sp.solve(12 - 4 * sp.Symbol("k"), sp.Symbol("k")) == [3] and coef(gp, 0) == 4 * a**3,
     "gemela: 12 − 4k = 0 ⇒ k = 3 y el coeficiente es C(4, 3) a³ = 4a³",
     en=[("respuestas", "Término constante: $12 - 4k = 0$"), ("respuestas", r"\binom{4}{3}\,a^3 = 4a^3")])
V.ok(sp.solveset(sp.Eq(4 * a**3, -500), a, R) == sp.FiniteSet(-5) and sp.solveset(sp.Eq(a**3, -125), a, R) == sp.FiniteSet(-5),
     "gemela: 4a³ = −500 ⇔ a³ = −125, y en ℝ solo a = −5 (única raíz real)",
     en=[("respuestas", r"4a^3 = -500 \iff a^3 = -125"), ("respuestas", r"\M{a = -5}")])
V.ok(coef(sp.expand((x**3 - 5 / x) ** 4), 0) == -500 and 4 * (-5) ** 3 == 4 * (-125) == -500
     and str(-5) not in otras,
     "gemela: con a = −5 el término constante de (x³ − 5/x)^4 es −500; respuesta distinta de la de los oficiales",
     en=("respuestas", r"4\cdot(-5)^3 = 4 \cdot (-125) = -500"))
V.ok(sp.solveset(sp.Eq(4 * a, -500), a, R) == sp.FiniteSet(-125),
     "gemela, «Si se obtuvo −125»: 4a = −500 (sin elevar a a la potencia 3)")
# Variación: (2x² − 1/x)^6
vp = sp.expand((2 * x**2 - 1 / x) ** 6)
vt = [sp.expand(termino(6, k, 2 * x**2, -1 / x)) for k in range(7)]
V.ok(sum(vt) == vp and all(vt[k] == C(6, k) * 2 ** (6 - k) * (-1) ** k * x ** (12 - 3 * k) for k in range(7)),
     "variación: T_{k+1} = C(6, k) 2^(6−k) (−1)^k x^(12−3k), k = 0, …, 6",
     en=[("respuestas", r"\Ini[Término general:]{T_{k+1}}{= \binom{6}{k}\,(2x^2)^{6-k}\left(-\dfrac{1}{x}\right)^{k}}"),
         ("respuestas", r"\Sig{= \binom{6}{k}\,2^{6-k}\,(-1)^k\,x^{12-3k}}")])
exv = [12 - 3 * k for k in range(7)]
V.ok(exv == [12, 9, 6, 3, 0, -3, -6], "variación: exponentes 12, 9, 6, 3, 0, −3, −6",
     en=("respuestas", "Exponentes: $12, 9, 6, 3, 0, -3, -6$"))
V.ok(sp.solve(12 - 3 * sp.Symbol("k") - 3, sp.Symbol("k")) == [3] and coef(vp, 3) == -160 and C(6, 3) * 2**3 * (-1) ** 3 == -160 == 20 * 8 * (-1),
     "variación: coeficiente de x³ = C(6, 3)·2³·(−1)³ = 20·8·(−1) = −160 (k = 3)",
     en=[("respuestas", "Coeficiente de $x^3$: $12 - 3k = 3$"), ("respuestas", r"\binom{6}{3}\,2^3\,(-1)^3 = 20 \cdot 8 \cdot (-1) = -160")])
V.ok(sp.solve(12 - 3 * sp.Symbol("k"), sp.Symbol("k")) == [4] and coef(vp, 0) == 60 and C(6, 4) * 2**2 * (-1) ** 4 == 60 == 15 * 4 * 1,
     "variación: término constante = C(6, 4)·2²·(−1)⁴ = 15·4·1 = 60 (k = 4)",
     en=[("respuestas", "Término constante: $12 - 3k = 0$"), ("respuestas", r"\binom{6}{4}\,2^2\,(-1)^4 = 15 \cdot 4 \cdot 1 = 60")])
V.ok(sp.solve(12 - 3 * sp.Symbol("k") - 2, sp.Symbol("k")) == [sp.Rational(10, 3)] and coef(vp, 2) == 0 and 2 not in exv,
     "variación: x² exige k = 10/3, que no es entero: el coeficiente de x² es 0",
     en=("respuestas", "Término en $x^2$: $12 - 3k = 2$"))
V.ok(str(-160) not in otras and str(60) not in otras and coef(vp, 3) == -160 != 160,
     "variación: respuestas −160 y 60 distintas de las claves de los oficiales; «Si se obtuvo 160» es el valor sin el signo")
# Transferencia: coeficiente de x³ en (1 + x)²(1 + 2x)^5
tp = sp.expand((1 + x) ** 2 * (1 + 2 * x) ** 5)
cm = [C(5, m) * 2**m for m in range(6)]
V.ok(sp.expand((1 + x) ** 2 - (1 + 2 * x + x**2)) == 0, "transferencia: (1 + x)² = 1 + 2x + x²",
     en=("respuestas", r"\M{(1 + x)^2 = 1 + 2x + x^2}"))
V.ok(sp.expand((1 + 2 * x) ** 5).coeff(x, 3) == cm[3] == 80 and all(sp.expand((1 + 2 * x) ** 5).coeff(x, m) == cm[m] for m in range(6)),
     "transferencia: el coeficiente de x^m en (1 + 2x)^5 es C(5, m) 2^m",
     en=("respuestas", r"Coeficiente de $x^m$ en $(1 + 2x)^5$"))
V.ok(cm[1:4] == [10, 40, 80] and C(5, 1) == 5 and C(5, 2) == C(5, 3) == 10 and (5 * 2, 10 * 4, 10 * 8) == (10, 40, 80),
     "transferencia: c_1 = 5·2 = 10, c_2 = 10·4 = 40, c_3 = 10·8 = 80",
     en=("respuestas", r"c_1 = 5 \cdot 2 = 10"))
V.ok(cm == [1, 10, 40, 80, 80, 32] and sum(cm) == 243 == 3**5,
     "transferencia: 1 + 10 + 40 + 80 + 80 + 32 = 243 = 3^5",
     en=("respuestas", r"Comprobación de los $c_m$"))
V.ok(1 * cm[3] + 2 * cm[2] + 1 * cm[1] == 170 == tp.coeff(x, 3) and 1 * 80 + 2 * 40 + 1 * 10 == 170 and str(170) not in otras,
     "transferencia: [x³] = 1·c₃ + 2·c₂ + 1·c₁ = 80 + 80 + 10 = 170 (desarrollo completo con SymPy); distinta de las claves de los oficiales",
     en=[("respuestas", r"Coeficiente de $x^3$ del producto"), ("respuestas", r"1 \cdot 80 + 2 \cdot 40 + 1 \cdot 10 = 170")])
V.ok(cm[3] == 80, "transferencia, «Si se obtuvo 80»: es solo el coeficiente de x³ de (1 + 2x)^5")

# Variación (2), con k par: (x² + a/x³)^5, término constante 40 ⇒ a = ±2 (ejercita la Regla 3)
v2 = sp.expand((x**2 + a / x**3) ** 5)
v2t = [sp.expand(termino(5, k, x**2, a / x**3)) for k in range(6)]
V.ok(sum(v2t) == v2 and all(v2t[k] == C(5, k) * a**k * x ** (10 - 5 * k) for k in range(6)),
     "variación (2): T_{k+1} = C(5, k) a^k x^(10−5k), k = 0, …, 5",
     en=("respuestas", r"T_{k+1} = \binom{5}{k}\,(x^2)^{5-k}\left(\dfrac{a}{x^3}\right)^{k} = \binom{5}{k}\,a^k\,x^{10-5k}"))
V.ok(sp.solve(10 - 5 * sp.Symbol("k"), sp.Symbol("k")) == [2] and 0 <= 2 <= 5 and v2.coeff(x, 0) == 10 * a**2,
     "variación (2): 10 − 5k = 0 ⇒ k = 2 (par) y el término constante es C(5, 2) a² = 10a²",
     en=("respuestas", r"Término constante: $10 - 5k = 0$"))
V.ok(sp.solveset(sp.Eq(10 * a**2, 40), a, R) == sp.FiniteSet(-2, 2) and sp.solveset(sp.Eq(a**2, 4), a, R) == sp.FiniteSet(-2, 2),
     "variación (2): 10a² = 40 ⇔ a² = 4, dos raíces reales a = ±2 (k par, c = 4 > 0)",
     en=("respuestas", r"\binom{5}{2}\,a^2 = 10a^2 = 40 \iff a^2 = 4"))
V.ok(all(coef(sp.expand((x**2 + s / x**3) ** 5), 0) == 40 for s in (2, -2)) and 10 * (2) ** 2 == 10 * (-2) ** 2 == 40,
     "variación (2): con a = 2 y con a = −2 el término constante de (x² + a/x³)^5 es 40",
     en=("respuestas", r"\M{a = \pm 2}"))
V.ok(str(2) not in otras and str(-2) not in otras and 40 not in (280, -270, 1024) and sp.solveset(10 * a**2 + 40, a, R) == sp.EmptySet,
     "variación (2): respuesta distinta de las claves del bloque; con −40 no habría solución real (a² = −4)")
V.ok(sp.solveset(sp.Eq(10 * a**2, 40), a, R).intersect(sp.Interval.open(0, sp.oo)) == sp.FiniteSet(2),
     "variación (2), «Si se obtuvo a = 2»: es la raíz positiva; la negativa también cumple")

# =============================================================================================
# 4 bis. Prácticas adicionales (practica.tex, tras la transferencia): combinada (d) e inversa (e).
# Las respuestas no coinciden con la clave de ningún oficial; cada cifra se contrasta con SymPy.
# =============================================================================================
import csv  # noqa: E402

R_ = sp.Rational
s3 = sp.sqrt(3)
kk_ = sp.Symbol("kk_", integer=True)


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv", encoding="utf-8-sig"))}


def sin_coincidencia(nombre, resp):
    """Ninguna clave oficial es igual al conjunto de respuestas, ni está contenida en él (si tiene varias
    casillas), ni, si la práctica tiene una sola respuesta, es esa respuesta."""
    resp = {_norm_clave(t_) for t_ in resp}
    iguales = [i for i, cl in _claves.items() if set(cl) == resp]
    contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= resp]
    unica = [i for i, cl in _claves.items() if len(resp) == 1 and cl == tuple(resp)]
    V.ok(not iguales and not contenidas and not unica,
         f"práctica {nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")


# ---- Combinada (d): (2 + √3)^5 con el binomio y la racionalización (ALG.RACI)
pot_mas = sp.expand((2 + s3) ** 5)
pot_menos = sp.expand((2 - s3) ** 5)
V.ok(sp.expand(sum(C(5, k) * 2 ** (5 - k) * 3 ** R_(k, 2) for k in range(0, 6, 2))) == 362
     and C(5, 0) * 2**5 + C(5, 2) * 2**3 * 3 + C(5, 4) * 2 * 3**2 == 32 + 240 + 90 == 362
     and [3 ** R_(k, 2) for k in (0, 2, 4)] == [1, 3, 9],
     "combinada (1): términos con k par: C(5,0)2⁵ + C(5,2)2³·3 + C(5,4)2·3² = 32 + 240 + 90 = 362",
     en=[("respuestas:combinada", r"\M{\binom{5}{0}\,2^5 + \binom{5}{2}\,2^3 \cdot 3 + \binom{5}{4}\,2 \cdot 3^2}"),
         ("respuestas:combinada", r"\M{32 + 240 + 90 = 362}")])
V.ok(sp.simplify(sum(C(5, k) * 2 ** (5 - k) * s3**k for k in range(1, 6, 2)) - 209 * s3) == 0
     and C(5, 1) * 2**4 + C(5, 3) * 2**2 * 3 + C(5, 5) * 3**2 == 80 + 120 + 9 == 209
     and all(sp.simplify(s3**k - 3 ** ((k - 1) // 2) * s3) == 0 for k in (1, 3, 5)),
     "combinada (1): términos con k impar: (C(5,1)2⁴ + C(5,3)2²·3 + C(5,5)3²)√3 = (80 + 120 + 9)√3 = 209√3",
     en=("respuestas:combinada", r"\binom{5}{1}\,2^4 + \binom{5}{3}\,2^2 \cdot 3 + \binom{5}{5}\,3^2 = 80 + 120 + 9 = 209"))
V.ok(pot_mas == 362 + 209 * s3,
     "combinada (1): (2 + √3)^5 = 362 + 209√3 (desarrollo completo de SymPy)",
     en=("respuestas:combinada", r"\M{(2 + \sqrt{3})^5 = 362 + 209\sqrt{3}}"))
V.ok(pot_menos == 362 - 209 * s3 and all(sp.simplify((-s3) ** k - (-1) ** k * s3**k) == 0 for k in range(6)),
     "combinada (1): (2 − √3)^5 = 362 − 209√3 (el signo cambia solo con k impar)",
     en=("respuestas:combinada", r"\M{(2 - \sqrt{3})^5 = 362 - 209\sqrt{3}}"))
N_ = sp.expand(pot_mas + pot_menos)
V.ok(N_ == 724 and (362 + 209 * s3) + (362 - 209 * s3) == 724 and N_.is_integer,
     "combinada (1): N = (362 + 209√3) + (362 − 209√3) = 724, entero",
     en=("respuestas:combinada", r"N = (362 + 209\sqrt{3}) + (362 - 209\sqrt{3}) = 724"))
V.ok(sp.simplify((2 - s3) * (2 + s3) / (2 + s3) - 1 / (2 + s3)) == 0 and sp.simplify(sp.radsimp(1 / (2 + s3)) - (2 - s3)) == 0
     and sp.expand((2 + s3) * (2 - s3)) == 1 == 4 - 3,
     "combinada (2): 2 − √3 = (2 − √3)(2 + √3)/(2 + √3) = 1/(2 + √3), con (2 + √3)(2 − √3) = 4 − 3 = 1 (ALG.RACI)",
     en=("respuestas:combinada", r"2 - \sqrt{3} = \dfrac{(2 - \sqrt{3})(2 + \sqrt{3})}{2 + \sqrt{3}} = \dfrac{1}{2 + \sqrt{3}}"))
V.ok(sp.simplify((2 - s3) ** 5 - 1 / (2 + s3) ** 5) == 0 and 2 + s3 > 1 and (2 + s3) ** 5 > 1
     and 0 < 1 / (2 + s3) ** 5 < 1 and 0 < (2 - s3) ** 5 < 1 and sp.N((2 - s3) ** 5) < R_(1, 100),
     "combinada (2): (2 − √3)^5 = 1/(2 + √3)^5 y (2 + √3)^5 > 1 ⇒ 0 < (2 − √3)^5 < 1 (la cota sale del conjugado)",
     en=[("respuestas:combinada", r"\M{(2 - \sqrt{3})^5 = \dfrac{1}{(2 + \sqrt{3})^5}}"),
         ("respuestas:combinada", r"$2 + \sqrt{3} > 1$, luego $(2 + \sqrt{3})^5 > 1$")])
V.ok(sp.simplify(pot_mas - (724 - pot_menos)) == 0 and 723 < pot_mas < 724,
     "combinada (2): (2 + √3)^5 = 724 − (2 − √3)^5, entre 723 y 724",
     en=("respuestas:combinada", r"\M{(2 + \sqrt{3})^5 = 724 - (2 - \sqrt{3})^5}"))
V.ok(sp.floor(pot_mas) == 723 and abs(sp.N(209 * s3, 10) - sp.Float("361.9986188", 10)) < 1e-6
     and 361.9986 + 362 == 723.9986 and sp.N(362 + 209 * s3, 10) < 724,
     "combinada (2): la parte entera es 723; 209√3 ≈ 361.9986 y 362 + 361.9986 = 723.9986",
     en=("respuestas:combinada", r"La parte entera es $723$"))
V.ok(sp.floor(N_) == 724 and sp.floor(pot_mas) == 723 and 724 - 723 == 1,
     "combinada, «Si se obtuvo 724»: la suma N no es la parte entera de (2 + √3)^5, que es 723")
# La combinada usa de verdad los dos sub-temas: sin el binomio no hay 362 + 209√3 y sin el conjugado no se acota
V.ok(sp.simplify(1 / (2 + s3) ** 5 - (2 - s3) ** 5) == 0 and (2 + s3) ** 5 > 1,
     "combinada: (2 − √3)^5 = 1/(2 + √3)^5 (conjugado = inverso): el binomio da N y el conjugado, la cota")
sin_coincidencia("combinada (1)", {"724"})
sin_coincidencia("combinada (2)", {"723"})

# ---- Inversa (e): coeficiente de x^5 = coeficiente de x^(−5) en (x³ + a/x²)^5
ia = sp.expand((x**3 + a / x**2) ** 5)
r2 = sp.sqrt(2)
V.ok(ia == x**15 + 5 * a * x**10 + 10 * a**2 * x**5 + 10 * a**3 + 5 * a**4 * x**-5 + a**5 * x**-10
     and all(sp.expand(termino(5, k, x**3, a / x**2)) == C(5, k) * a**k * x ** (15 - 5 * k) for k in range(6)),
     "inversa: T_{k+1} = C(5, k) a^k x^(15−5k), k = 0, …, 5",
     en=[("respuestas:inversa", r"\Ini{T_{k+1}}{= \binom{5}{k}\,(x^3)^{5-k}\left(\dfrac{a}{x^2}\right)^{k}}"),
         ("respuestas:inversa", r"\Sig{= \binom{5}{k}\,a^k\,x^{15 - 5k}}")])
V.ok(sp.solve(15 - 5 * kk_ - 5, kk_) == [2] and coef(ia, 5) == 10 * a**2 and C(5, 2) == 10,
     "inversa: 15 − 5k = 5 ⇒ k = 2 y el coeficiente de x⁵ es C(5,2) a² = 10a²",
     en=("respuestas:inversa", r"Término en $x^{5}$: \M{15 - 5k = 5 \iff k = 2}"))
V.ok(sp.solve(15 - 5 * kk_ + 5, kk_) == [4] and coef(ia, -5) == 5 * a**4 and C(5, 4) == 5,
     "inversa: 15 − 5k = −5 ⇒ k = 4 y el coeficiente de x^(−5) es C(5,4) a⁴ = 5a⁴",
     en=("respuestas:inversa", r"Término en $x^{-5}$: \M{15 - 5k = -5 \iff k = 4}"))
V.ok(sp.expand(5 * a**4 - 10 * a**2) == sp.expand(5 * a**2 * (a**2 - 2)) and set(sp.solve(5 * a**4 - 10 * a**2, a)) == {0, r2, -r2},
     "inversa (1): 5a⁴ = 10a² ⇔ 5a²(a² − 2) = 0, de raíces reales 0, √2 y −√2",
     en=("respuestas:inversa", r"5a^4 = 10a^2 \iff 5a^2\,(a^2 - 2) = 0"))
V.ok(sp.solveset(sp.Eq(coef(ia, 5), coef(ia, -5)), a, R) - sp.FiniteSet(0) == sp.FiniteSet(r2, -r2)
     and coef(ia, 5).subs(a, 0) == coef(ia, -5).subs(a, 0) == 0,
     "inversa (1): con a ≠ 0, a² = 2 ⇒ a = ±√2 (dos valores reales); a = 0 anula los dos coeficientes (0 = 0) y se excluye",
     en=("respuestas:inversa", r"Con $a \neq 0$: \M{a^2 = 2}"))
V.ok(all(coef(ia, 5).subs(a, s) == coef(ia, -5).subs(a, s) == 20 for s in (r2, -r2)) and 10 * 2 == 5 * 4 == 20,
     "inversa (2): con a = ±√2, 10a² = 20 y 5a⁴ = 5·4 = 20",
     en=[("respuestas:inversa", r"\M{10a^2 = 10 \cdot 2 = 20}"), ("respuestas:inversa", r"\M{5a^4 = 5 \cdot 4 = 20}")])
V.ok(coef(ia, 5).subs(a, r2) == coef(ia, 5).subs(a, -r2) and coef(ia, -5).subs(a, r2) == coef(ia, -5).subs(a, -r2),
     "inversa (2): los dos coeficientes son pares en a: el valor común es 20 con a = √2 y con a = −√2",
     en=("respuestas:inversa", r"El valor común es $20$"))
V.ok(sp.solveset(sp.Eq(10 * a**4, 5 * a**2), a, R) - sp.FiniteSet(0) == sp.FiniteSet(1 / r2, -1 / r2)
     and coef(ia, 5).subs(a, 1 / r2) != coef(ia, -5).subs(a, 1 / r2),
     "inversa, «Si se obtuvo a = ±1/√2»: intercambiar C(5,2) = 10 y C(5,4) = 5 da 10a⁴ = 5a² ⇒ a² = 1/2, que no iguala los coeficientes")
sin_coincidencia("inversa (1)", {r"\sqrt{2}", r"-\sqrt{2}"})
sin_coincidencia("inversa (2)", {"20"})

V.fin()
