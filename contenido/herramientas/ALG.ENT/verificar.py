"""Verificación de la Herramienta «Ecuaciones en números enteros» (ALG.ENT).

Los renglones de la demostración son implicaciones con letras (x, y, z, a, b, p, q, k, g, m, n) y
afirmaciones de divisibilidad que la máquina no comprueba sola: se cubren con comprobaciones
exhaustivas en mallas de enteros (incluidos los casos frontera, como x = y = z o k = 0), con
identidades simbólicas y con la identidad de Bézout. También se comprueban los contraejemplos de
«Cuándo no sirve» y las citas de «Cuándo sirve» contra sus enunciados y claves oficiales.

Uso:  python contenido/herramientas/ALG.ENT/verificar.py
"""
import sys
from fractions import Fraction as Fr
from itertools import permutations
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
a, b, p, q, k, r, t, m_ = V.simbolos("a b p q k r t m")
x, y = V.simbolos("x y")

# =============================================================================================
# Resultado y demostración · 1. Acotar (n sumandos, n ≥ 2)
# =============================================================================================
def no_decrecientes(n, N, estricto=False):
    """Todas las n-tuplas x1 ≤ … ≤ xn (o <, si estricto) de naturales con xn < N."""
    def rec(pref, lo):
        if len(pref) == n:
            yield tuple(pref)
            return
        for v in range(lo, N):
            yield from rec(pref + [v], v + 1 if estricto else v)
    yield from rec([], 1)


cotas = True
orden = True
casos_n = 0
for n_, N_ in ((2, 40), (3, 24), (4, 14), (5, 9)):
    for xs in no_decrecientes(n_, N_):
        c = sum(Fr(1, v) for v in xs)
        orden &= all(Fr(1, xs[i + 1]) <= Fr(1, xs[i]) for i in range(n_ - 1))
        cotas &= (c <= Fr(n_, xs[0])) and (xs[0] <= n_ / c) and (Fr(1, xs[0]) < c) and (xs[0] > 1 / c)
        cotas &= ((c <= Fr(n_, xs[0])) == (xs[0] <= n_ / c)) and ((Fr(1, xs[0]) < c) == (xs[0] > 1 / c))   # equivalencias
        casos_n += 1
    for xs in no_decrecientes(n_, N_, estricto=True):
        c = sum(Fr(1, v) for v in xs)
        cotas &= (c < Fr(n_, xs[0])) and (xs[0] < n_ / c)                                                  # estricta si x1 < … < xn
V.ok(orden and casos_n > 5000, f"x1 ≤ … ≤ xn ⇒ 1/xn ≤ … ≤ 1/x1 (n = 2, 3, 4, 5; {casos_n} n-tuplas de naturales)",
     en=("herramienta", "x_1 \\le \\dots \\le x_n \\implies"))
V.ok(cotas, "resultado y demostración: 1/c < x1 ≤ n/c (y x1 < n/c si x1 < … < xn), con c = Σ 1/xi (n = 2, 3, 4, 5)",
     en=[("herramienta", "\\le \\dfrac{n}{x_1} \\iff x_1 \\le \\dfrac{n}{c}"),
         ("herramienta", "\\dfrac{1}{x_1} < c \\iff x_1 > \\dfrac{1}{c}")])
V.ok(Fr(1, 3) * 3 == 1 and 3 <= Fr(3) / 1 and (3, 3, 3) in set(no_decrecientes(3, 5)),
     "resultado: la cota x1 ≤ n/c se alcanza con x1 = x2 = x3 = 3 y c = 1 (por eso es estricta solo si x1 < … < xn)")
# n sumandos: fijada x1, queda la misma ecuación con n − 1 sumandos y c' = c − 1/x1 (se comprueba con c = 1, n = 4)
V.ok(all(sum(Fr(1, v) for v in xs[1:]) == 1 - Fr(1, xs[0]) for xs in no_decrecientes(4, 14)
         if sum(Fr(1, v) for v in xs) == 1),
     "cuándo sirve: fijada x1, el resto cumple la misma ecuación con n − 1 sumandos y c' = c − 1/x1 (c = 1, n = 4)")

# =============================================================================================
# Resultado y demostración · 2. Factorizar
# =============================================================================================
V.ok(sp.expand((a - p) * (b - q) - (a * b - q * a - p * b + p * q)) == 0,
     "(a − p)(b − q) = ab − qa − pb + pq")
V.ok(sp.expand((a * b - q * a - p * b - r) - ((a - p) * (b - q) - (r + p * q))) == 0,
     "ab − qa − pb = r ⇔ (a − p)(b − q) = r + pq = k (las dos diferencias coinciden idénticamente)",
     en=("herramienta", "de donde\\newline"))
# divisores: exhaustivo para k de −40 a 40 (k ≠ 0)
casos = True
for kv in range(-40, 41):
    if kv == 0:
        continue
    pares = [(u, kv // u) for u in range(-abs(kv), abs(kv) + 1) if u != 0 and kv % u == 0]
    casos &= all(u * w == kv and u != 0 for u, w in pares)
    casos &= len(pares) == 2 * sp.divisor_count(abs(kv))
    casos &= all(w == Fr(kv, u) for u, w in pares)
    # cada divisor u da b − q = u y a = p + k/u (p = 3, q = −2 de ejemplo): es solución de ab − qa − pb = r
    pv_, qv_ = 3, -2
    for u, _ in pares:
        av_, bv_ = pv_ + Fr(kv, u), qv_ + u
        casos &= av_.denominator == 1 and av_ * bv_ - qv_ * av_ - pv_ * bv_ == kv - pv_ * qv_
V.ok(casos, "k ≠ 0: los pares enteros (u, k/u) son 2N, con N el número de divisores positivos de |k|; cada divisor u da b − q = u y a = p + k/u (−40 ≤ k ≤ 40)",
     en=("herramienta", "Cada divisor $u$ de $k$"))
V.ok(sp.simplify((a - (p + k / (b - q))) - ((a - p) * (b - q) - k) / (b - q)) == 0,
     "resultado: (a − p)(b − q) = k ⇔ a = p + k/(b − q) (b ≠ q)")
# ejemplo con p, q, k: la ecuación original y la factorizada tienen las mismas soluciones enteras
pv, qv, kv = 2, -1, 6
orig = {(av, bv) for av in range(-30, 31) for bv in range(-30, 31) if av * bv - qv * av - pv * bv == kv - pv * qv}
fact = {(av, bv) for av in range(-30, 31) for bv in range(-30, 31) if (av - pv) * (bv - qv) == kv}
V.ok(orig == fact and len(orig) == 8 == 2 * sp.divisor_count(6),
     "ejemplo (p, q, k) = (2, −1, 6): ab + a − 2b = 8 y (a − 2)(b + 1) = 6 tienen las mismas 8 soluciones")
# hipótesis k ≠ 0: con k = 0 el conjunto de soluciones es la unión de las DOS rectas a = p y b = q
cero_ok = True
for pv, qv in [(1, 2), (2, -1), (-3, 0), (0, 0)]:
    sol0 = {(av, bv) for av in range(-40, 41) for bv in range(-40, 41) if (av - pv) * (bv - qv) == 0}
    rectas = {(pv, bv) for bv in range(-40, 41)} | {(av, qv) for av in range(-40, 41)}
    cero_ok &= sol0 == rectas and any(av != pv for av, _ in sol0) and any(bv != qv for _, bv in sol0)
V.ok(cero_ok and sp.expand((1 - 1) * (b - 2)) == 0 and sp.expand((a - 1) * (2 - 2)) == 0,
     "k = 0: las soluciones de (a − p)(b − q) = 0 son exactamente las dos rectas a = p y b = q (malla |a|, |b| ≤ 40)")

# =============================================================================================
# Resultado y demostración · 3. Máximo común divisor
# =============================================================================================
M = 61
mcd_ok = True
for g in range(1, M):
    for xv in range(1, M):
        for yv in range(1, M):
            lado = gcd(xv, yv) == g
            param = xv % g == 0 and yv % g == 0 and gcd(xv // g, yv // g) == 1
            mcd_ok &= (lado == param)
            if lado:
                mv, nv = xv // g, yv // g
                mcd_ok &= (gcd(g * mv, g * nv) == g * gcd(mv, nv)) and xv + yv == g * (mv + nv) and xv * yv == g * g * mv * nv
# mcm = gmn y g | x + y; ida sin invocar la homogeneidad: si d = gcd(m, n) > 1, gd divide a x y a y y es mayor que g
mcm_ok = True
ida_ok = True
for g in range(1, 25):
    for mv in range(1, 25):
        for nv in range(1, 25):
            xv, yv = g * mv, g * nv
            d = gcd(mv, nv)
            if d == 1:
                mcm_ok &= (xv * yv // gcd(xv, yv) == g * mv * nv) and (xv + yv) % g == 0
            else:
                ida_ok &= xv % (g * d) == 0 and yv % (g * d) == 0 and g * d > g and gcd(xv, yv) != g
V.ok(mcd_ok and mcm_ok and ida_ok,
     "gcd(x, y) = g ⇔ x = gm, y = gn, gcd(m, n) = 1; entonces x + y = g(m + n), xy = g²mn, mcm = gmn y g | x + y (g, x, y ≤ 60); "
     "si d = gcd(m, n) > 1, gd divide a x y a y y supera a g, contra la maximalidad",
     en=("herramienta", "Si $\\operatorname{mcd}(x, y) = g$, entonces"))
bezout = True
for mv in range(1, 40):
    for nv in range(1, 40):
        if gcd(mv, nv) == 1:
            s_, t_, h_ = sp.gcdex(mv, nv)
            bezout &= (h_ == 1 and s_ * mv + t_ * nv == 1)
            for gv in (1, 3, 16):
                bezout &= (gv * mv) * s_ + (gv * nv) * t_ == gv
V.ok(bezout, "gcd(m, n) = 1 ⇒ ms + nt = 1 (Bézout) y x s + y t = g con x = gm, y = gn",
     en=("herramienta", "Recíprocamente, si $x = gm$"))
# implicación recíproca completa: todo divisor común de x = gm e y = gn divide a xs + yt = g, y g es divisor
# común; por tanto gcd(x, y) = g. Se comprueba la cadena entera (no solo la identidad) en una malla.
reciproca = True
for gv in range(1, 25):
    for mv in range(1, 30):
        for nv in range(1, 30):
            if gcd(mv, nv) != 1:
                continue
            xv, yv = gv * mv, gv * nv
            s_, t_, _ = sp.gcdex(mv, nv)
            comunes = [d for d in range(1, min(xv, yv) + 1) if xv % d == 0 and yv % d == 0]
            reciproca &= all(gv % d == 0 for d in comunes) and xv * s_ + yv * t_ == gv
            reciproca &= xv % gv == 0 and yv % gv == 0 and max(comunes) == gv == gcd(xv, yv)
V.ok(reciproca, "recíproca: con gcd(m, n) = 1, todo divisor común de gm y gn divide a g = xs + yt, y g lo es: "
     "gcd(gm, gn) = g (g ≤ 24; m, n ≤ 29)",
     en=("herramienta", "Todo divisor común de $x$ e $y$"))

# =============================================================================================
# Cuándo sirve: las tres citas
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# (1) MEXT 2017 · Sección 1 · Pregunta 6: 1/x + 1/y + 1/z = 1 con x < y < z, clave (2, 3, 6)
e17 = probs["B2017-1-6"]
sol17 = []
for xv in range(1, 3):                                      # x < 3/c = 3
    for yv in range(xv + 1, 7):
        rest = 1 - Fr(1, xv) - Fr(1, yv)
        if rest > 0 and rest.numerator == 1 and rest.denominator > yv:
            sol17.append((xv, yv, rest.denominator))
V.ok("x < y < z" in e17["enunciado"] and "\\dfrac{1}{x} + \\dfrac{1}{y} + \\dfrac{1}{z} = 1" in e17["enunciado"]
     and sol17 == [(2, 3, 6)] and e17["clave"].replace(" ", "") == "2|3|6",
     "cita: MEXT 2017 · Sección 1 · Pregunta 6 es 1/x + 1/y + 1/z = 1 con x < y < z; acotando queda (2, 3, 6) (clave oficial)")
# (2) MEXT 2008 · Sección 1 · Pregunta 5: x + y = 96, gcd = 16
e08 = probs["B2008-1-5"]
sol08 = [(xv, 96 - xv) for xv in range(1, 48) if gcd(xv, 96 - xv) == 16]
V.ok("greatest common divisor" in e08["enunciado"] and "x + y = 96" in e08["enunciado"] and sol08 == [(16, 80)]
     and e08["clave"].replace(" ", "") == "16|80",
     "cita: MEXT 2008 · Sección 1 · Pregunta 5 da x + y = 96 y gcd = 16; la única solución con x < y es (16, 80) (clave oficial)")
# (3) Ejemplo de «Cuándo sirve»: xy + 2x − 3y = 11 ⇔ (x − 3)(y + 2) = 5; cita a MEXT 2025 · Sección 1 · Pregunta 6 sin spoiler
V.ok(sp.expand((x * y + 2 * x - 3 * y - 11) - ((x - 3) * (y + 2) - 5)) == 0,
     "ejemplo de cuándo sirve: xy + 2x − 3y = 11 ⇔ (x − 3)(y + 2) = 5 (las diferencias coinciden idénticamente)")
sol_ej = {(xv, yv) for xv in range(-50, 51) for yv in range(-50, 51) if xv * yv + 2 * xv - 3 * yv == 11}
sol_div5 = {(3 + u, -2 + 5 // u) for u in (1, -1, 5, -5)}
V.ok(sol_ej == sol_div5 == {(4, 3), (2, -7), (8, -1), (-2, -3)},
     "ejemplo de cuándo sirve: los divisores ±1, ±5 de 5 dan exactamente las 4 soluciones enteras de xy + 2x − 3y = 11")
_herr = (Path(__file__).parent / "herramienta.tex").read_text(encoding="utf-8")
V.ok("xy + 2x - 3y = 11" in _herr and "(x - 3)(y + 2) = 5" in _herr
     and "a(b + 1)" not in _herr and "(a - 2)(b + 1)" not in _herr and "2(b + 4)" not in _herr,
     "cero spoiler: herramienta.tex ilustra con xy + 2x − 3y = 11 y no adelanta la ecuación ni la factorización de B2025-1-6")
e25 = probs["B2025-1-6"]
V.ok("a(b + 1) = 2(b + 4)" in e25["enunciado"] and sp.expand(a * (b + 1) - 2 * (b + 4) - ((a - 2) * (b + 1) - 6)) == 0
     and "(i) -7" in e25["respuesta_oficial"] and "(ii) 5" in e25["respuesta_oficial"],
     "cita: MEXT 2025 · Sección 1 · Pregunta 6 usa la misma técnica de factorización por agrupación (clave oficial)")

# (4) Cuándo sirve, ítem 1: con dos recíprocos, 1/y + 1/z = 1/m ⇔ (y − m)(z − m) = m²; orden y permutación final
m_s, = V.simbolos("m")
V.ok(sp.simplify((1 / x + 1 / y - 1 / m_s) * m_s * x * y + ((x - m_s) * (y - m_s) - m_s**2)) == 0,
     "cuándo sirve: 1/y + 1/z = 1/m ⇔ (y − m)(z − m) = m² (identidad: (1/y + 1/z − 1/m)·m·y·z = −[(y − m)(z − m) − m²])")
uni = True
for mv in range(1, 9):
    por_ec = {(yv, zv) for yv in range(1, 400) for zv in range(1, 400) if Fr(1, yv) + Fr(1, zv) == Fr(1, mv)}
    por_fac = {(mv + u, mv + mv * mv // u) for u in range(1, mv * mv + 1) if (mv * mv) % u == 0}
    uni &= por_ec == por_fac
V.ok(uni, "cuándo sirve: para m = 1, …, 8 las soluciones naturales de 1/y + 1/z = 1/m son exactamente las de (y − m)(z − m) = m² con factores positivos")
perm = sorted(tt for tt in no_decrecientes(3, 40) if sum(Fr(1, v) for v in tt) == 1)
V.ok(perm == [(2, 3, 6), (2, 4, 4), (3, 3, 3)] and len({qq for tt in perm for qq in permutations(tt)}) == 6 + 3 + 1,
     "cuándo sirve: sin orden dado se impone x ≤ y ≤ z y al final se permuta (las 3 ternas ordenadas dan 6 + 3 + 1 = 10 ternas)")
# (5) ítem 2: g divide a x + y (condición necesaria)
V.ok(all((xv + yv) % g == 0 for g in range(1, 30) for xv in range(g, 100, g) for yv in range(g, 100, g) if gcd(xv, yv) == g),
     "cuándo sirve: si gcd(x, y) = g, entonces g divide a x + y")
# (6) ítem 3: con coeficiente en el producto, 3xy + x − 6y = 7 ⇔ (x − 2)(3y + 1) = 5; el factor debe tener la forma 3y + 1
V.ok(sp.expand((3 * x * y + x - 6 * y - 7) - ((x - 2) * (3 * y + 1) - 5)) == 0,
     "cuándo sirve: 3xy + x − 6y = 7 ⇔ (x − 2)(3y + 1) = 5 (las diferencias coinciden idénticamente)")
sol_c = {(xv, yv) for xv in range(-60, 61) for yv in range(-60, 61) if 3 * xv * yv + xv - 6 * yv == 7}
V.ok(sol_c == {(7, 0), (1, -2)} and [u for u in (1, -1, 5, -5) if (u - 1) % 3 == 0] == [1, -5]
     and [u for u in (1, -1, 5, -5) if (u - 1) % 3 != 0] == [-1, 5],
     "cuándo sirve: de los divisores ±1, ±5 de 5 solo 1 y −5 tienen la forma 3y + 1: soluciones (7, 0) y (1, −2)")
V.ok("3xy + x - 6y = 7" in _herr and "(x - 2)(3y + 1) = 5" in _herr and "2ab" not in _herr and "4(b + 3)" not in _herr,
     "cero spoiler: el ejemplo con coeficiente (3xy + x − 6y = 7) no es la variación ni la gemela de B2025-1-6")
# (7) remisiones a B2012-1-5 y B2014-1-5 (mismo día, antes de esta Herramienta)
e12 = probs["B2012-1-5"]
V.ok("n^2 - 18n + 77" in e12["enunciado"] and "prime" in e12["enunciado"] and e12["clave"].strip() == "5"
     and sp.expand((x - 7) * (x - 11) - (x**2 - 18 * x + 77)) == 0
     and [nv for nv in range(1, 60) if sp.isprime((nv - 7) * (nv - 11)) and (nv - 7) * (nv - 11) > 0] == [6, 12]
     and (6 - 7) * (6 - 11) == 5 == (12 - 7) * (12 - 11),
     "cita: MEXT 2012 · Sección 1 · Pregunta 5 es p = (n − 7)(n − 11) primo con un factor ±1 (n = 6 y n = 12 dan p = 5; clave oficial)")
e14 = probs["B2014-1-5"]
V.ok("positive divisors of 600" in e14["enunciado"] and sp.divisor_count(600) == 24 == (3 + 1) * (1 + 1) * (2 + 1)
     and e14["clave"].replace(" ", "").startswith("24|"),
     "cita: MEXT 2014 · Sección 1 · Pregunta 5 cuenta los divisores positivos de 600 (24; clave oficial)")
# (8) ítem 4: señal «una expresión factorizada debe ser primo»
V.ok(all(abs(uv) == 1 or abs(wv) == 1
         for uv in range(-60, 61) for wv in range(-60, 61) if uv * wv > 1 and sp.isprime(uv * wv)),
     "cuándo sirve: si u·w es primo (u, w enteros), |u| = 1 o |w| = 1 (malla |u|, |w| ≤ 60)")
cuenta_ok = True
for pv in range(-3, 4):
    for qv in range(-3, 4):
        for kv in (-12, -7, -1, 1, 6, 12, 30):
            Nk = sp.divisor_count(abs(kv))
            todas_k = [(av, bv) for bv in range(qv - 31, qv + 32) if bv != qv and kv % (bv - qv) == 0
                       for av in [pv + kv // (bv - qv)]]
            pos_k = [(av, bv) for av, bv in todas_k if av - pv > 0 and bv - qv > 0]
            cuenta_ok &= len(todas_k) == 2 * Nk and len(pos_k) == (Nk if kv > 0 else 0)
            cuenta_ok &= all(av * bv - qv * av - pv * bv == kv - pv * qv for av, bv in todas_k)
V.ok(cuenta_ok and sp.divisor_count(600) == 24,
     "cuándo sirve: (a − p)(b − q) = k tiene 2N soluciones enteras y N con factores positivos (k > 0), N = d(|k|); p, q ∈ [−3, 3]")
# Hipótesis k > 0 del conteo con factores positivos (ítem 4 de «Cuándo sirve»): para k < 0 los dos factores tienen
# signos opuestos, así que no hay ningún par positivo; para k > 0 los pares positivos (u, w) con uw = k son d(k).
# Se comprueba con las soluciones enteras (a, b) de (a − p)(b − q) = k, buscando las de a − p > 0 y b − q > 0.
sin_pos = True
for kv in (-30, -12, -7, -1, 1, 6, 12, 30):
    pos = [(a_, b_) for a_ in range(-80, 81) for b_ in range(-80, 81)
           if (a_ - 2) * (b_ + 1) == kv and a_ - 2 > 0 and b_ + 1 > 0]
    tot = [(a_, b_) for a_ in range(-80, 81) for b_ in range(-80, 81) if (a_ - 2) * (b_ + 1) == kv]
    sin_pos &= len(tot) == 2 * sp.divisor_count(abs(kv)) and len(pos) == (sp.divisor_count(kv) if kv > 0 else 0)
V.ok(sin_pos,
     "cuándo sirve: con p = 2, q = −1 y |k| ≤ 30, (a − p)(b − q) = k tiene 2N soluciones enteras; con factores positivos hay N si k > 0 y ninguna si k < 0")
V.ok("si $k > 0$ y los factores deben ser positivos" in _herr,
     "cuándo sirve: el texto del ítem 4 pide k > 0 para el conteo con factores positivos")
# Heurística de sustituir por la extrema (ítem 1) y su límite en «Cuándo no sirve»: x² + y² + z² = 3xyz
# tiene infinitas soluciones naturales (salto de Vieta: (x, y, z) → (y, z, 3yz − x) conserva la ecuación)
z_ = sp.Symbol("z")
mk = lambda t3: t3[0] ** 2 + t3[1] ** 2 + t3[2] ** 2 == 3 * t3[0] * t3[1] * t3[2]  # noqa: E731
cadena = [(1, 1, 1), (1, 1, 2), (1, 2, 5)]
while len(cadena) < 12:
    xa, ya, za = cadena[-1]
    cadena.append(tuple(sorted((ya, za, 3 * ya * za - xa))))
V.ok(all(mk(t3) for t3 in [(1, 2, 5), (1, 5, 13), (2, 5, 29)]) and all(mk(t3) for t3 in cadena)
     and all(cadena[i][2] < cadena[i + 1][2] for i in range(2, 11))
     and sp.expand((3 * y * z_ - x) ** 2 + y ** 2 + z_ ** 2 - 3 * (3 * y * z_ - x) * y * z_
                   - (x ** 2 + y ** 2 + z_ ** 2 - 3 * x * y * z_)) == 0,
     "cuándo no sirve: x² + y² + z² = 3xyz tiene (1, 2, 5), (1, 5, 13), (2, 5, 29) y, por el salto (x, y, z) → (y, z, 3yz − x), infinitas soluciones naturales")
_buscar = sorted(t3 for t3 in no_decrecientes(3, 201) if mk(t3))
V.ok(len(_buscar) >= 8 and all(t3[0] * t3[1] <= t3[2] for t3 in _buscar),
     "cuándo no sirve: en la ecuación de Markov, sustituir por la mayor solo da xy ≤ z (sin cota; búsqueda hasta 200)")
V.ok("suele dar una cota" in _herr and "El principio vale en general" not in _herr and "abc" not in _herr,
     "cuándo sirve: sustituir por la extrema se presenta como heurística, sin afirmarlo en general ni adelantar la transferencia de B2017-1-6 (abc = a + b + c)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
V.ok(all(Fr(1, 1) + Fr(1, tv) + Fr(1, -tv) == 1 for tv in range(-60, 61) if tv != 0)
     and sp.simplify(1 / sp.Integer(1) + 1 / t - 1 / t) == 1,
     "cuándo no sirve: (1, t, −t) cumple 1/x + 1/y + 1/z = 1 para todo entero t ≠ 0 (familia infinita)")
V.ok(sp.expand(7 * (-3 + 11 * t) + 11 * (2 - 7 * t)) == 1,
     "cuándo no sirve: x = −3 + 11t, y = 2 − 7t resuelve 7x + 11y = 1 para todo t")
sols_lin = {(xv, yv) for xv in range(-150, 151) for yv in range(-150, 151) if 7 * xv + 11 * yv == 1}
V.ok(all((xv + 3) % 11 == 0 and yv == 2 - 7 * ((xv + 3) // 11) for xv, yv in sols_lin) and len(sols_lin) > 5,
     "cuándo no sirve: toda solución entera de 7x + 11y = 1 en la malla es de esa familia (y hay muchas)")
V.ok(len(sp.diophantine(7 * x + 11 * y - 1)) == 1,
     "cuándo no sirve: sympy.diophantine confirma una sola familia paramétrica para 7x + 11y = 1")
# lineal ux + vy = w: sin solución si gcd(u, v) no divide a w; si lo divide, infinitas (una familia con parámetro);
# con naturales y u, v, w positivos, y ≤ w/v y las soluciones son finitas
V.ok(sp.diophantine(2 * x + 4 * y - 1) == set()
     and not [(xv, yv) for xv in range(-60, 61) for yv in range(-60, 61) if 2 * xv + 4 * yv == 1],
     "cuándo no sirve: 2x + 4y = 1 no tiene soluciones enteras (gcd(2, 4) = 2 no divide a 1)")
lin_ok = True
for uv in range(1, 8):
    for vv in range(1, 8):
        for wv in range(1, 40):
            nat = [(xv, yv) for xv in range(1, 60) for yv in range(1, 60) if uv * xv + vv * yv == wv]
            entera = [(xv, 0) for xv in range(-200, 200) if (wv - uv * xv) % vv == 0]
            lin_ok &= (len(entera) > 0) == (wv % gcd(uv, vv) == 0)
            lin_ok &= (len(entera) > 10 if wv % gcd(uv, vv) == 0 else True)         # infinitas (muchas en la malla)
            lin_ok &= all(yv <= Fr(wv, vv) for _, yv in nat) and len(nat) <= wv // uv
nat100 = [(xv, yv) for xv in range(1, 40) for yv in range(1, 40) if 7 * xv + 11 * yv == 100]
V.ok(lin_ok and nat100 == [(8, 4)] and 11 * 9 < 100 < 11 * 10,
     "cuándo no sirve: con naturales y u, v, w positivos, y ≤ w/v y las soluciones son finitas (7x + 11y = 100: y ≤ 9 y solo (8, 4); u, v ≤ 7, w ≤ 39)")

V.fin()
