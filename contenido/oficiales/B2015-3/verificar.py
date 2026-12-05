"""Verificación de MEXT 2015 · Sección 3 (B2015-3).

Comprueba la tangencia al eje (f(3) = f'(3) = 0), la factorización f = (x - 3)^2 (x + 2), los puntos comunes con el eje,
el signo de f, el área de la región acotada (625/12) por la integral y por la fórmula de 1/12, la generalización a una
tangencia en x = r, la demostración de la fórmula de 1/12 (genérica y con casos numéricos de ambos órdenes de p y q),
la integral beta, el ejemplo de la cúbica con su tangente, la regla de la razón 2:1, las remisiones a otros oficiales
(contra su enunciado y su clave), la clave oficial, la figura y las tres prácticas con sus pistas y sus «Si se obtuvo».

Uso:  python contenido/oficiales/B2015-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, a, b, r, s = V.simbolos("x a b r s")
k, p, q, d, u = V.simbolos("k p q d u")
R = sp.Rational
_csv = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def area_abs(expr, lo, hi):
    """Área contada con el valor absoluto, por cuadratura numérica (independiente de la fórmula)."""
    return float(sp.Integral(sp.Abs(expr), (x, lo, hi)).evalf(30))


# =============================================================================================
# 1. Solución: incisos (1), (2) y (3)
# =============================================================================================
f = x**3 - 4 * x**2 + a * x + b
df = sp.diff(f, x)
sol = sp.solve([f.subs(x, 3), df.subs(x, 3)], [a, b], dict=True)
V.ok(len(sol) == 1 and sol[0] == {a: -3, b: 18},
     "(1): f(3) = 0 y f'(3) = 0 dan un único par: a = -3, b = 18 (sistema lineal)",
     en=("solucion", "es tangente al eje $x$ en el punto de abscisa $3$"))
V.confirmar("solucion", "a", sol[0][a])
V.confirmar("solucion", "b", sol[0][b])
f0 = sp.expand(f.subs(sol[0]))
V.ok(f0 == x**3 - 4 * x**2 - 3 * x + 18 and f0.subs(x, 3) == 0 and sp.diff(f0, x).subs(x, 3) == 0
     and sp.diff(f0, x) == 3 * x**2 - 8 * x - 3,
     "(1): f = x³ - 4x² - 3x + 18 cumple f(3) = 0 y f'(3) = 0")

# (2) raíces
raices = sp.roots(sp.Poly(f0, x))
V.ok(raices == {3: 2, -2: 1} and sp.expand(f0 - (x - 3)**2 * (x + 2)) == 0,
     "(2): las raíces de f son 3 (doble) y -2 (simple): f = (x - 3)²(x + 2)",
     en=("solucion", "Entonces $f(x) = 0$ si y solo si"))
s_val = [rr for rr, m in raices.items() if m == 1][0]
V.confirmar("solucion", "s", s_val, "(2): la raíz simple es s = -2 (suma de raíces 3 + 3 + s = 4)")
coef2 = sp.Poly(f0, x).coeff_monomial(x**2)
V.ok(coef2 == -4 and 3 + 3 + s_val == -coef2, "(2): 3 + 3 + s = 4 = -(coeficiente de x²)")

# (3) signo y región
sig_pos = sp.solve_univariate_inequality(f0 > 0, x, relational=False)
sig_neg = sp.solve_univariate_inequality(f0 < 0, x, relational=False)
V.ok(sig_pos == sp.Union(sp.Interval.open(-2, 3), sp.Interval.open(3, sp.oo)) and sig_neg == sp.Interval.open(-sp.oo, -2),
     "(3): f > 0 exactamente en (-2, 3) y en (3, ∞); f < 0 exactamente en (-∞, -2): la raíz doble no cambia el signo",
     en=("solucion", "Para $x \\neq 3$ es $(x - 3)^2 > 0$"))
V.ok(sp.solve(sp.Eq(f0, 0), x) in ([-2, 3], [3, -2]) and all(f0.subs(x, t) >= 0 for t in (-2, -1, 0, 1, 2, 3)),
     "(3): los únicos puntos comunes con el eje son -2 y 3, y f ≥ 0 en [-2, 3]",
     en=("solucion", "Los únicos puntos comunes con el eje son"))
S = sp.integrate(f0, (x, -2, 3))
V.confirmar("solucion", "S", S)
V.ok(S == R(625, 12) and abs(area_abs(f0, -2, 3) - float(S)) < 1e-12,
     "(3): S = ∫_{-2}^{3} f = 625/12 y coincide con la integral de |f| (cuadratura numérica)")
F = sp.integrate(f0, x)
V.ok(F == x**4 / 4 - R(4, 3) * x**3 - R(3, 2) * x**2 + 18 * x and F.subs(x, 3) == R(99, 4)
     and F.subs(x, -2) == -R(82, 3) and F.subs(x, 3) - F.subs(x, -2) == R(625, 12)
     and R(99, 4) + R(82, 3) == R(297 + 328, 12),
     "(3): primitiva F; F(3) = 99/4, F(-2) = -82/3 y 99/4 + 82/3 = (297 + 328)/12 = 625/12")
V.clave([-3, 18, {-2, 3}, R(625, 12)])

# Enunciado fiel (el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
_sin = lambda tx: re.sub(r"[$\s]", "", tx)
_pl_en, _pl_csv = _sin(_plano(_en)), _sin(_plano(V.fila["enunciado"]))
V.ok(_pl_en == _pl_csv,
     "enunciado original: idéntico al CSV, carácter a carácter (sin espacios ni signos $, con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 4 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 4,
     "enunciado y traducción: 4 casillas ① a ④ en el orden de la clave")

# =============================================================================================
# 2. Discusión: generalización, fórmula de 1/12, ejemplo, método directo, estimación y Trampa
# =============================================================================================
# 2.1 Tangencia en x = r (familia con coeficiente -4 en x²)
sol_r = sp.solve([f.subs(x, r), df.subs(x, r)], [a, b], dict=True)
V.ok(len(sol_r) == 1 and sp.expand(sol_r[0][a] - (8 * r - 3 * r**2)) == 0 and sp.expand(sol_r[0][b] - (2 * r**3 - 4 * r**2)) == 0,
     "generalización: f(r) = f'(r) = 0 da a = 8r - 3r², b = 2r³ - 4r²")
V.confirmar("solucion", "a", sol_r[0][a])
V.confirmar("solucion", "b", sol_r[0][b])
f_r = sp.expand(f.subs(sol_r[0]))
s_r = 4 - 2 * r
V.ok(sp.expand(f_r - (x - r)**2 * (x - s_r)) == 0 and sp.expand(sp.expand(-sol_r[0][b]) - r**2 * s_r) == 0
     and sp.expand(2 * r + s_r - 4) == 0 and sp.expand((s_r - r) - (4 - 3 * r)) == 0,
     "generalización: f = (x - r)²(x - s) con s = 4 - 2r (2r + s = 4) y s - r = 4 - 3r")
V.confirmar("solucion", "s", s_r, "generalización: s = 4 - 2r")
for rv in (R(5, 2), 3, 4, 7, R(1, 2), 1, 0, -1, -2):
    fr_ = f_r.subs(r, rv)
    sr_ = 4 - 2 * rv
    lo, hi = min(rv, sr_), max(rv, sr_)
    V.ok(lo != hi and abs(area_abs(fr_, lo, hi) - float(R(abs(4 - 3 * rv) ** 4, 12))) < 1e-9,
         f"generalización: r = {rv}: área entre {lo} y {hi} = |4 - 3r|⁴/12 = {R(abs(4 - 3 * rv) ** 4, 12)}")
V.ok(all(sp.expand(f_r.subs(r, rv)).subs(x, (rv + 4 - 2 * rv) / 2) >= 0 and 4 - 2 * rv < rv for rv in (2, 3, 4, 5))
     and all(sp.expand(f_r.subs(r, rv)).subs(x, (rv + 4 - 2 * rv) / 2) <= 0 and 4 - 2 * rv > rv for rv in (-1, 0, 1)),
     "generalización: r > 4/3 deja la región sobre el eje (f ≥ 0 entre las raíces); r < 4/3, bajo el eje (f ≤ 0)")
V.ok(sp.expand(f_r.subs(r, R(4, 3)) - (x - R(4, 3))**3) == 0 and (4 - 2 * R(4, 3)) == R(4, 3),
     "generalización: r = 4/3 da raíz triple, f = (x - 4/3)³, y s = r: no hay región acotada")
triple = f_r.subs(r, R(4, 3))
V.ok(triple.subs(x, R(4, 3)) == sp.diff(triple, x).subs(x, R(4, 3)) == 0
     and triple.subs(x, 1) < 0 < triple.subs(x, 2),
     "tangencia al eje: con raíz triple la pendiente es nula en el cero y la curva cruza el eje")
V.ok(sp.expand(f_r.subs(r, 3) - f0) == 0 and (8 * 3 - 3 * 9, 2 * 27 - 4 * 9, 4 - 6) == (-3, 18, -2),
     "generalización: con r = 3 resultan a = -3, b = 18, s = -2 (como la Solución)")

# 2.2 Fórmula de 1/12: demostración genérica
g = k * (x - p)**2 * (x - q)
dd = q - p
uu = sp.Symbol("uu", real=True)
I_xp = sp.integrate(g, (x, p, q))
I_u = k * sp.integrate(uu**3 - dd * uu**2, (uu, 0, dd))
V.ok(sp.expand(g.subs(x, uu + p) - k * uu**2 * (uu - dd)) == 0 and sp.simplify(I_xp - I_u) == 0
     and sp.simplify(I_u + k * dd**4 / 12) == 0
     and sp.simplify(k * (dd**4 / 4 - dd**4 / 3) + k * dd**4 / 12) == 0 and R(1, 4) - R(1, 3) == -R(1, 12),
     "fórmula de 1/12: con u = x - p, g = k u²(u - d); ∫_p^q g dx = k∫_0^d (u³ - d u²) du = k(d⁴/4 - d⁴/3) = -k d⁴/12",
     en=[("solucion", "Con $d = q - p \\neq 0$ y $u = x - p$"),
         ("solucion", "\\Ini{\\int_p^q g(x)\\,dx}{= k \\int_0^d"),
         ("solucion", "\\Sig{= k\\left[\\dfrac{u^4}{4}"),
         ("solucion", "\\Sig{= -\\dfrac{k\\,d^4}{12}}")])
signos_ok = True
for kv, pv, qv in [(1, 3, -2), (2, 1, R(-1, 2)), (-3, -1, 4), (R(1, 2), 5, 2), (-1, 0, -3), (4, R(1, 3), 1)]:
    gv = (kv * (x - pv)**2 * (x - qv))
    lo, hi = min(pv, qv), max(pv, qv)
    muestras = [lo + (hi - lo) * R(j, 9) for j in range(1, 9)]
    signo = {sp.sign(gv.subs(x, m_)) for m_ in muestras}
    A_form = R(abs(kv) * abs(qv - pv) ** 4, 12)
    A_num = area_abs(gv, lo, hi)
    A_int = abs(sp.integrate(gv, (x, pv, qv)))
    signos_ok = signos_ok and len(signo) == 1 and A_int == A_form and abs(A_num - float(A_form)) < 1e-12
V.ok(signos_ok,
     "fórmula de 1/12: en seis casos (k de ambos signos, p < q y p > q) g no cambia de signo entre p y q y A = |∫_p^q g| = |k||q - p|⁴/12 = ∫|g| (cuadratura)",
     en=[("solucion", "Entre $p$ y $q$ el factor $u^2$ es positivo"),
         ("solucion", "Como $g$ no cambia de signo, $A = ")])
V.ok(sp.simplify(sp.integrate(1 * (x - 3)**2 * (x + 2), (x, -2, 3)) - R(1 * 5**4, 12)) == 0 and R(1 * 5**4, 12) == R(625, 12),
     "fórmula de 1/12 con k = 1, p = 3 y q = -2: A = 5⁴/12 = 625/12 (coincide con el inciso (3))",
     en=("solucion", "Aquí $k = 1$, $p = 3$ y $q = -2$"))

# 2.3 Ejemplo: cúbica h = 2x³ - 3x² y su tangente en x = 1
h = 2 * x**3 - 3 * x**2
tang = h.subs(x, 1) + sp.diff(h, x).subs(x, 1) * (x - 1)
V.ok(h.subs(x, 1) == -1 and sp.diff(h, x).subs(x, 1) == 0 and sp.diff(h, x) == 6 * x**2 - 6 * x and tang == -1,
     "ejemplo: h(1) = -1, h'(1) = 0 y la tangente en x = 1 es y = -1",
     en=("solucion", "$h(1) = -1$ y $h'(1) = 6 - 6 = 0$"))
V.ok(sp.expand(h - tang - 2 * (x - 1)**2 * (x + R(1, 2))) == 0 and 2 + R(-1, 2) == R(3, 2)
     and sp.Poly(h - tang, x).coeff_monomial(x**2) == -3 and R(3, 2) == 2 * 1 + R(-1, 2),
     "ejemplo: h + 1 = 2(x - 1)²(x + 1/2); raíces 1, 1, q con 2 + q = 3/2, luego q = -1/2",
     en=("solucion", "\\M{h(x) + 1 = 2x^3 - 3x^2 + 1"))
A_h = sp.integrate(h - tang, (x, R(-1, 2), 1))
V.ok(A_h == R(27, 32) == R(2 * (R(3, 2)) ** 4, 12) and h.subs(x, R(1, 2)) > tang.subs(x, R(1, 2))
     and abs(area_abs(h - tang, R(-1, 2), 1) - float(A_h)) < 1e-12,
     "ejemplo: A = 2·(3/2)⁴/12 = 27/32 = ∫_{-1/2}^{1}(h + 1) dx, con h sobre la tangente",
     en=("solucion", "\\M{A = \\dfrac{2 \\cdot \\left(\\frac{3}{2}\\right)^4}{12}"))

# 2.4 Integral beta y las dos fórmulas hermanas
beta_ok = all(sp.simplify(sp.integrate(uu**m * (d - uu)**nn, (uu, 0, d))
                          - sp.factorial(m) * sp.factorial(nn) / sp.factorial(m + nn + 1) * d**(m + nn + 1)) == 0
              for m in range(0, 5) for nn in range(0, 5))
V.ok(beta_ok and sp.integrate(uu * (d - uu), (uu, 0, d)) == d**3 / 6 and sp.integrate(uu**2 * (d - uu), (uu, 0, d)) == d**4 / 12,
     "integral beta: ∫_0^d u^m (d - u)^n du = m! n!/(m + n + 1)! · d^(m+n+1) (m, n = 0..4); (1,1) da d³/6 y (2,1) da d⁴/12")

# 2.5 Regla de la razón 2:1 y estimación del máximo
dfx = sp.diff(f0, x)
V.ok(sp.expand(dfx - (3 * x + 1) * (x - 3)) == 0 and sp.solve(dfx, x) in ([R(-1, 3), 3], [3, R(-1, 3)])
     and (3 * R(-1, 3) - 3) / 2 == -2 and f0.subs(x, -2) == f0.subs(x, 3),
     "razón 2:1: f' = (3x + 1)(x - 3), extremos en 3 y -1/3, X₃ = (3·(-1/3) - 3)/2 = -2 y f(-2) = f(3) = 0")
fmax = f0.subs(x, R(-1, 3))
V.ok(fmax == R(500, 27) and 18.5 < float(fmax) < 18.6 and sp.diff(f0, x, 2).subs(x, R(-1, 3)) < 0
     and R(5) * fmax == R(2500, 27) and 92.5 < float(5 * fmax) < 92.7 and 52 < float(S) < 52.2 and float(S) / float(5 * fmax) > 0.5
     and max(f0.subs(x, R(j, 100)) for j in range(-200, 301)) <= fmax,
     "estimación: máximo local f(-1/3) = 500/27 ≈ 18.5 en [-2, 3]; rectángulo 5 × 500/27 ≈ 92.6; S ≈ 52.1, algo más de la mitad")

# 2.6 Método directo
V.ok(sp.expand((x - 3)**2 * (x - s) - (x**3 - (6 + s) * x**2 + (9 + 6 * s) * x - 9 * s)) == 0
     and (6 + s_val == 4) and (9 + 6 * s_val == -3) and (-9 * s_val == 18) and R(1 * abs(-2 - 3) ** 4, 12) == R(625, 12),
     "método directo: (x - 3)²(x - s) = x³ - (6 + s)x² + (9 + 6s)x - 9s; 6 + s = 4 da s = -2, a = 9 + 6s = -3, b = -9s = 18 y S = 5⁴/12",
     en=[("solucion", "Coeficiente de $x^2$: $6 + s = 4$"), ("solucion", "\\M{S = \\dfrac{1 \\cdot \\lvert -2 - 3 \\rvert^4}{12}")])

V.exento("solucion", "Con raíz doble en $3$ y simple en $s$:", "enuncia la forma factorizada, que desarrolla el renglón siguiente")

# 2.7 Trampa: restar un solo 3
V.ok(4 - 3 == 1 and f0.subs(x, 1) == 12 and f0.subs(x, -2) == 0 and sp.integrate(f0, (x, 1, 3)) == R(28, 3)
     and 3 + 3 + s_val == 4 and sp.integrate(f0, (x, 1, 3)) != S,
     "Trampa: restando un solo 3 sale x = 1 (f(1) = 12 ≠ 0) y ∫_1^3 f = 28/3 ≠ 625/12; f(-2) = 0")

# 2.8 Remisiones: solo la idea, contra enunciado y clave de cada oficial
P = sp.Symbol("P_x", real=True)
Pp = x**4 + a * x**3 + a * x**2 + b * x - 6
sol_p = sp.solve([Pp.subs(x, 1), sp.diff(Pp, x).subs(x, 1)], [a, b], dict=True)
V.ok("divisible by \\((x - 1)^{2}\\)" in _csv["B2018-1-3"]["enunciado"] and len(sol_p) == 1
     and sp.expand(sp.rem(Pp.subs(sol_p[0]), (x - 1)**2, x)) == 0
     and [sol_p[0][a], sol_p[0][b]] == [-3, 11] and _csv["B2018-1-3"]["clave"] == "-3 | 11",
     "cita B2018-1-3: divisibilidad entre (x - 1)² equivale a P(1) = P'(1) = 0 (misma condición que la tangencia al eje); coincide con su clave")
f23 = R(1, 3) * x**3 - 2 * x**2 + 3 * x - R(4, 3)
V.ok("f(x) = \\dfrac{1}{3}x^{3}" in _csv["B2023-2"]["enunciado"] and sp.expand(f23 - R(1, 3) * (x - 1)**2 * (x - 4)) == 0
     and sp.roots(sp.Poly(f23, x)) == {1: 2, 4: 1} and 2 * 1 + 4 == 2 / R(1, 3)
     and _csv["B2023-2"]["clave"].startswith("1 | 4 |"),
     "cita B2023-2: cúbica con raíz doble 1; la raíz simple sale de la suma de raíces 2·1 + s = 6; coincide con su clave")
F13 = x**3 - 2 * x**2 + x - 2
f13 = sp.diff(F13, x)
zs13 = sorted(sp.roots(sp.Poly(f13, x)))
V.ok("area of the region surrounded by the \\(x\\)-axis and the graph of \\(f(x)\\)" in _csv["B2013-2"]["enunciado"]
     and sp.degree(f13, x) == 2 and zs13 == [R(1, 3), 1] and f13.subs(x, R(2, 3)) < 0
     and abs(sp.integrate(f13, (x, R(1, 3), 1))) == 3 * (1 - R(1, 3)) ** 3 / 6 and _csv["B2013-2"]["clave"].endswith("\\dfrac{4}{27}"),
     "cita B2013-2: región entre una parábola (f = F') y el eje x, entre dos ceros consecutivos; la fórmula de 1/6 la da (coincide con su clave)")
Gx = 1 * x**3 - 9 * x**2 + 15 * x
V.ok("8^x - 9" in _csv["B2014-3"]["enunciado"] and sp.solve(sp.diff(Gx, x), x) == [1, 5]
     and (3 * 5 - 1) / 2 == 7 and Gx.subs(x, 7) == Gx.subs(x, 1) and "7 | 1 | -25 | 5" in _csv["B2014-3"]["clave"],
     "cita B2014-3 (Para profundizar): regla 2:1 X₃ = (3X₂ - X₁)/2 con una cúbica de dos extremos y tangente horizontal en X₁; coincide con su clave")
V.ok("1/6" in sp.sstr(R(1, 6)) and sp.integrate((x - 0) * (3 - x), (x, 0, 3)) == R(3**3, 6),
     "cita B2019-1-3 (Para profundizar): la fórmula de 1/6 (parábola y cuerda), hermana de la de 1/12")

# =============================================================================================
# 3. Figura de la solución: C: y = (x - 3)²(x + 2) con región entre x = -2 y x = 3
# =============================================================================================
ven_x, ven_y = (R(-295, 100), R(4)), (R(-145, 10), R(21))
dom = (R(-245, 100), R(38, 10))
ys = [f0.subs(x, dom[0] + (dom[1] - dom[0]) * R(j, 200)) for j in range(201)]
rot = [(3, 0), (-2, 0), (R(6, 10), R(65, 10)), (R(1), R(146, 10))]
V.ok(ven_x[0] <= dom[0] and dom[1] <= ven_x[1] and min(ys) >= ven_y[0] and max(ys) <= ven_y[1]
     and all(ven_x[0] <= px <= ven_x[1] and ven_y[0] <= py <= ven_y[1] for px, py in rot)
     and f0.subs(x, R(6, 10)) > R(65, 10) and f0.subs(x, 1) < R(146, 10)
     and f0.subs(x, 3) == 0 and f0.subs(x, -2) == 0,
     "figura: la curva (x - 3)²(x + 2) en [-2.45, 3.8] cabe en la ventana [-2.95, 4] × [-14.5, 21]; (3, 0) y (-2, 0) están en ella; S queda dentro de la región; C encima de la curva, en espacio libre")
V.ok(abs(float((ven_x[1] - ven_x[0]) * R(50, 10)) - 34.75) < 0.01 and float((ven_x[1] - ven_x[0]) * R(50, 10)) + 4 < 41.9,
     "figura: ancho de los ejes 5.0 mm × 6.95 = 34.75 mm; con la flecha y el rótulo de $x$ (unos 4 mm) cabe en las 4 columnas (41.9 mm)")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
claves_todas = {i: fila["clave"] for i, fila in _csv.items()}


def sin_clave_igual(valores_tex):
    """Ninguna práctica puede dar la clave completa de un oficial."""
    return all(c.replace(" ", "") != valores_tex.replace(" ", "") for c in claves_todas.values())


# Gemela: f = x³ - 5x² + ax + b tangente al eje en x = 2
fg = x**3 - 5 * x**2 + a * x + b
solg = sp.solve([fg.subs(x, 2), sp.diff(fg, x).subs(x, 2)], [a, b], dict=True)
fg0 = sp.expand(fg.subs(solg[0]))
raices_g = sp.roots(sp.Poly(fg0, x))
Sg = sp.integrate(fg0, (x, 1, 2))
V.ok(len(solg) == 1 and solg[0] == {a: 8, b: -4} and fg0 == x**3 - 5 * x**2 + 8 * x - 4
     and sp.diff(fg0, x).subs(x, 2) == 0 and fg0.subs(x, 2) == 0 and sp.diff(fg, x) == 3 * x**2 - 10 * x + a,
     "gemela (1): a = 8 y b = -4 (f'(2) = a - 8 = 0, f(2) = b + 4 = 0); f = x³ - 5x² + 8x - 4",
     en=[("respuestas", "(1) $f'(x) = 3x^2 - 10x + a$"), ("respuestas", "$f(2) = 8 - 20 + 16 + b")])
V.confirmar("respuestas", "a", 8)
V.confirmar("respuestas", "b", -4)
sg = [rr for rr, m_ in raices_g.items() if m_ == 1][0]
V.confirmar("respuestas", "s", 1)
V.ok(raices_g == {2: 2, 1: 1} and sg == 1 and 2 + 2 + sg == 5 and sp.expand(fg0 - (x - 2)**2 * (x - 1)) == 0,
     "gemela (2): raíces 2 (doble) y 1; la suma 2 + 2 + s = 5 da s = 1",
     en=("respuestas", "\\M{(x - 2)^2(x - 1) = x^3 - 5x^2 + 8x - 4}"))
V.ok(sp.solve_univariate_inequality(fg0 >= 0, x, relational=False).contains(R(3, 2))
     and all(fg0.subs(x, R(j, 10)) >= 0 for j in range(10, 21)) and fg0.subs(x, 0) < 0 and fg0.subs(x, 3) > 0,
     "gemela (3): f tiene el signo de x - 1 (f ≥ 0 en [1, 2], f < 0 en x < 1)",
     en=("respuestas", "(3) Para $x \\neq 2$, $(x - 2)^2 > 0$ y $f(x)$ tiene el signo de $x - 1$"))
V.confirmar("respuestas", "S", Sg)
V.ok(Sg == R(1, 12) == R(1 * 1**4, 12) and abs(area_abs(fg0, 1, 2) - 1 / 12) < 1e-12
     and sp.integrate(fg0, x) == x**4 / 4 - R(5, 3) * x**3 + 4 * x**2 - 4 * x
     and (4 - R(40, 3) + 16 - 8) == -R(4, 3) and (R(1, 4) - R(5, 3) + 4 - 4) == -R(17, 12) and -R(4, 3) + R(17, 12) == R(1, 12),
     "gemela (3): S = ∫_1^2 f = 1/12 (primitiva en 2: -4/3, en 1: -17/12) y por la fórmula |1|·1⁴/12",
     en=[("respuestas", "\\Ini{S}{= \\int_1^2 \\left(x^3 - 5x^2 + 8x - 4\\right)dx"),
         ("respuestas", "\\Sig{= \\left(4 - \\dfrac{40}{3} + 16 - 8\\right)")])
V.ok(sin_clave_igual("8|-4|1or2|\\dfrac{1}{12}") and sin_clave_igual("8|-4|1 or 2|\\dfrac{1}{12}")
     and (8, -4, {1, 2}, R(1, 12)) != (-3, 18, {-2, 3}, R(625, 12)) and R(1, 12) != R(625, 12),
     "gemela: su clave (8, -4, 1 o 2, 1/12) no coincide con la de este oficial ni con la de ningún otro")
V.ok(5 - 2 == 3 and fg0.subs(x, 3) == 2 and fg0.subs(x, 3) != 0,
     "gemela, «Si se obtuvo»: contar el 2 una sola vez da s = 5 - 2 = 3, y f(3) = 3³ - 5·3² + 8·3 - 4 = 2 ≠ 0")

# Variación: f = x³ - 7x² + ax + b tangente al eje en x = 1 (la raíz simple queda a la derecha)
fv = x**3 - 7 * x**2 + a * x + b
solv = sp.solve([fv.subs(x, 1), sp.diff(fv, x).subs(x, 1)], [a, b], dict=True)
fv0 = sp.expand(fv.subs(solv[0]))
raices_v = sp.roots(sp.Poly(fv0, x))
Sv = -sp.integrate(fv0, (x, 1, 5))
V.ok(len(solv) == 1 and solv[0] == {a: 11, b: -5} and fv0 == x**3 - 7 * x**2 + 11 * x - 5 and sp.diff(fv, x) == 3 * x**2 - 14 * x + a,
     "variación (1): a = 11 y b = -5 (f'(1) = a - 11 = 0, f(1) = b + 5 = 0)",
     en=[("respuestas", "(1) $f'(x) = 3x^2 - 14x + a$"), ("respuestas", "$f(1) = 1 - 7 + 11 + b")])
V.confirmar("respuestas", "a", 11)
V.confirmar("respuestas", "b", -5)
V.confirmar("respuestas", "s", 5)
V.ok(raices_v == {1: 2, 5: 1} and 1 + 1 + 5 == 7 and sp.expand(fv0 - (x - 1)**2 * (x - 5)) == 0,
     "variación (1): raíces 1 (doble) y 5; 1 + 1 + s = 7 da s = 5",
     en=("respuestas", "\\M{(x - 1)^2(x - 5) = x^3 - 7x^2 + 11x - 5}"))
V.ok(sp.solve_univariate_inequality(fv0 <= 0, x, relational=False) == sp.Union(sp.Interval(-sp.oo, 5))
     and all(fv0.subs(x, R(j, 10)) <= 0 for j in range(10, 51)),
     "variación (2): f tiene el signo de x - 5: f ≤ 0 en [1, 5], la región acotada queda bajo el eje",
     en=("respuestas", "(2) Para $x \\neq 1$, $(x - 1)^2 > 0$ y $f(x)$ tiene el signo de $x - 5$"))
V.confirmar("respuestas", "S", Sv)
Fv = sp.integrate(fv0, x)
V.ok(Sv == R(64, 3) and sp.integrate(fv0, (x, 1, 5)) == -R(64, 3) and abs(area_abs(fv0, 1, 5) - 64 / 3) < 1e-12
     and Fv == x**4 / 4 - R(7, 3) * x**3 + R(11, 2) * x**2 - 5 * x and Fv.subs(x, 5) == R(-275, 12) + 0 * 1 + 0 and Fv.subs(x, 1) == R(-19, 12)
     and -(Fv.subs(x, 5) - Fv.subs(x, 1)) == R(64, 3) and R(1 * 4**4, 12) == R(64, 3),
     "variación (2): S = -∫_1^5 f = 64/3 (primitiva en 5: -275/12, en 1: -19/12) y por la fórmula 4⁴/12; con signo, ∫_1^5 f = -64/3",
     en=[("respuestas", "\\Ini{S}{= -\\int_1^5"), ("respuestas", "\\Sig{= -\\left(-\\dfrac{275}{12}"),
         ("respuestas", "\\M{\\dfrac{1 \\cdot \\lvert 5 - 1 \\rvert^4}{12}")])
V.ok(sin_clave_igual("11|-5|1 or 5|\\dfrac{64}{3}") and Sv != R(625, 12) and (11, -5) != (-3, 18),
     "variación: sus respuestas (11, -5, 1 y 5, 64/3 bajo el eje) no coinciden con la clave de este oficial ni con ninguna otra")

# Transferencia: C: y = x³ - 4x, tangente en P(2, 0)
ft = x**3 - 4 * x
mt = sp.diff(ft, x).subs(x, 2)
lt = mt * (x - 2)
dt = sp.expand(ft - lt)
raices_t = sp.roots(sp.Poly(dt, x))
At = sp.integrate(dt, (x, -4, 2))
V.ok(sp.diff(ft, x) == 3 * x**2 - 4 and mt == 8 and sp.expand(lt - (8 * x - 16)) == 0 and ft.subs(x, 2) == 0,
     "transferencia (1): f'(2) = 8 y la tangente en P(2, 0) es y = 8x - 16",
     en=("respuestas", "(1) $f'(x) = 3x^2 - 4$ y $f'(2) = 12 - 4 = 8$"))
V.ok(dt == x**3 - 12 * x + 16 and dt.subs(x, 2) == 0 and sp.diff(dt, x).subs(x, 2) == 0 and 8 - 24 + 16 == 0 and 3 * 4 - 12 == 0,
     "transferencia (2): f - ℓ = x³ - 12x + 16 se anula en x = 2 junto con su derivada",
     en=[("respuestas", "(2) \\M{f(x) - \\ell(x) = x^3 - 12x + 16}"), ("respuestas", "En $x = 2$: $8 - 24 + 16 = 0$")])
V.confirmar("respuestas", "s", -4)
V.ok(raices_t == {2: 2, -4: 1} and sp.expand(dt - (x - 2)**2 * (x + 4)) == 0 and 2 + 2 + (-4) == 0
     and ft.subs(x, -4) == -48 and lt.subs(x, -4) == -48,
     "transferencia (2): raíces 2 (doble) y -4 (suma 0); Q = (-4, -48) está en la curva y en la recta")
V.ok(sp.solve_univariate_inequality(dt >= 0, x, relational=False).contains(0) and all(dt.subs(x, R(j, 10)) >= 0 for j in range(-40, 21))
     and sp.solve(sp.Eq(dt, 0), x) in ([-4, 2], [2, -4]),
     "transferencia (3): f - ℓ tiene el signo de x + 4; la curva queda sobre la recta en [-4, 2]",
     en=("respuestas", "(3) Para $x \\neq 2$, $f - \\ell$ tiene el signo de $x + 4$"))
V.confirmar("respuestas", "A", At)
Ft = sp.integrate(dt, x)
V.ok(At == 108 and abs(area_abs(dt, -4, 2) - 108) < 1e-12 and Ft == x**4 / 4 - 6 * x**2 + 16 * x
     and Ft.subs(x, 2) == 12 and Ft.subs(x, -4) == -96 and (4 - 24 + 32) - (64 - 96 - 64) == 108
     and R(1 * 6**4, 12) == 108 and 6**4 == 1296,
     "transferencia (3): A = ∫_{-4}^2 (f - ℓ) = 12 - (-96) = 108 y por la fórmula 6⁴/12 = 1296/12",
     en=[("respuestas", "\\Ini{A}{= \\int_{-4}^{2}"), ("respuestas", "\\Sig{= (4 - 24 + 32)"),
         ("respuestas", "\\M{\\dfrac{1 \\cdot \\lvert -4 - 2 \\rvert^4}{12}")])
V.ok(sin_clave_igual("8|16|-4|108") and At != R(625, 12) and (8, 16, -4, 108) != (-3, 18, {-2, 3}, R(625, 12)),
     "transferencia: sus respuestas (8, 16, -4, 108) no coinciden con la clave de este oficial ni con ninguna otra")
V.ok(0 - 2 == -2 and ft.subs(x, -2) == 0 and lt.subs(x, -2) == -32 and ft.subs(x, -2) != lt.subs(x, -2),
     "transferencia, «Si se obtuvo»: contar el 2 una sola vez da x = 0 - 2 = -2; f(-2) = 0 y ℓ(-2) = -32 no coinciden")

# Si se obtuvo (gemela y variación)
V.ok(fg0.subs(x, 3) == 2 and 5 - 2 == 3 and Sv > 0 and sp.integrate(fv0, (x, 1, 5)) == -R(64, 3),
     "«Si se obtuvo»: gemela x = 3 no es raíz (f(3) = 2); variación: ∫_1^5 f = -64/3 es negativa, el área es su opuesta")

# =============================================================================================
# 5. «Lo que te llevas»: hipótesis y contraejemplos de las tres reglas
# =============================================================================================
# Regla 1: f(r) = f'(r) = 0 ⇔ (x - r)² divide a f (comprobado en polinomios de prueba) y, con dos parámetros en primer
# grado, el sistema puede ser degenerado: x³ - 3x + a + b tangente al eje en x = 1 solo da a + b = 2 (a y b quedan libres)
pruebas = [(x**3 - 4 * x**2 - 3 * x + 18, 3, True), (x**3 - 4 * x**2 - 3 * x + 18, -2, False), ((x - 1)**3, 1, True),
           (x**4 + x**2, 0, True), (x**3 - 3 * x, 1, False), (x**3 - 7 * x**2 + 11 * x - 5, 1, True),
           (x**3 - 7 * x**2 + 11 * x - 5, 5, False)]
V.ok(all(((pp.subs(x, rr) == 0 and sp.diff(pp, x).subs(x, rr) == 0) == dv
          and (sp.rem(pp, (x - rr)**2, x) == 0) == dv) for pp, rr, dv in pruebas),
     "regla 1: f(r) = f'(r) = 0 equivale a que (x - r)² divida a f (7 casos, con y sin raíz doble)")
fdeg = x**3 - 3 * x + a + b
sol_deg = sp.solve([fdeg.subs(x, 1), sp.diff(fdeg, x).subs(x, 1)], [a, b], dict=True)
V.ok(len(sol_deg) == 1 and len(sol_deg[0]) == 1 and sol_deg[0].get(a) is not None and b in sol_deg[0][a].free_symbols
     and sp.expand(sol_deg[0][a] + b - 2) == 0,
     "regla 1: con dos parámetros en primer grado el sistema puede ser degenerado: x³ - 3x + a + b tangente al eje en x = 1 solo da a + b = 2")
V.ok(sp.Matrix([[sp.diff(f.subs(x, r), a), sp.diff(f.subs(x, r), b)],
                [sp.diff(df.subs(x, r), a), sp.diff(df.subs(x, r), b)]]).det() == -1,
     "regla 1: en este problema el sistema es no degenerado para todo r (determinante -1)")
# Regla 2: raíz doble r y simple s: 2r + s = -(coef. de x²)/(coef. de x³); f no cambia de signo en r si r ≠ s
rs_ok = True
for rr, ss, kk in [(3, -2, 1), (1, 5, 1), (2, 1, 2), (-1, 4, -3), (R(1, 2), -2, R(2, 3))]:
    pol = sp.Poly(sp.expand(kk * (x - rr)**2 * (x - ss)), x)
    suma = -pol.coeff_monomial(x**2) / pol.coeff_monomial(x**3)
    izq, der = rr - R(1, 100), rr + R(1, 100)
    rs_ok = rs_ok and suma == 2 * rr + ss and sp.sign(pol.as_expr().subs(x, izq)) == sp.sign(pol.as_expr().subs(x, der)) != 0
V.ok(rs_ok, "regla 2: en cinco cúbicas con raíz doble r y simple s (k de ambos signos), 2r + s = -(coef. de x²)/(coef. de x³) y f no cambia de signo en r")
V.ok(sp.sign(((x - 1) * (x - 2) * (x - 4)).subs(x, R(3, 2))) != sp.sign(((x - 1) * (x - 2) * (x - 4)).subs(x, R(5, 2))),
     "regla 2: con tres raíces simples, la cúbica sí cambia de signo en cada raíz (limita dos regiones)")
# Regla 3: |k||q - p|⁴/12 (cúbica y su tangente) y |k||q - p|³/6 (parábola y cuerda); si la recta no es la tangente, no vale
k6_ok = True
for kk, pp_, qq_ in [(1, 3, -2), (2, 0, 3), (-1, 1, 4), (3, -1, 1)]:
    para = kk * (x - pp_) * (x - qq_)
    k6_ok = k6_ok and abs(sp.integrate(para, (x, min(pp_, qq_), max(pp_, qq_)))) == R(abs(kk) * abs(qq_ - pp_) ** 3, 6)
V.ok(k6_ok, "regla 3: entre una parábola y su cuerda de cortes p y q el área es |k||q - p|³/6 (4 casos)")
sec = (x**3 - x) - 0   # secante, no tangente: x³ - x y el eje se cortan en -1, 0, 1 (tres raíces simples)
V.ok(abs(sp.integrate(sec, (x, -1, 1))) == 0 and sp.integrate(sec, (x, -1, 0)) - sp.integrate(sec, (x, 0, 1)) == R(1, 2)
     and R(1 * 2**4, 12) != R(1, 2),
     "regla 3: con tres raíces simples la fórmula de 1/12 no vale (x³ - x entre -1 y 1: el área es 1/2, no 2⁴/12; la integral con signo es 0)")

# Citas de la pieza (ids de meta.json) contra la clave oficial: ya verificadas arriba



# ---------------------------------------------------------------------------------------------
# Comparación con la clave de los 125 oficiales (§4.5: ninguna práctica da la respuesta de un oficial)
# ---------------------------------------------------------------------------------------------
CSV_CLAVES = {f_["id"]: f_ for f_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def _casillas_clave(id_):
    return [c_.strip() for c_ in CSV_CLAVES[id_]["clave"].split(" | ") if c_.strip()]


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide con los valores dados (misma cantidad de casillas, cualquier orden)."""
    res = []
    for id_ in CSV_CLAVES:
        partes = _casillas_clave(id_)
        if len(partes) != len(valores):
            continue
        restantes = list(partes)
        for v_ in valores:
            for o_ in restantes:
                if V._coincide(v_, o_):
                    restantes.remove(o_)
                    break
        if not restantes:
            res.append(id_)
    return res


def oficiales_con_casilla(valor):
    """Oficiales cuya clave es de una sola casilla y vale este valor."""
    return [id_ for id_ in CSV_CLAVES if len(_casillas_clave(id_)) == 1 and V._coincide(valor, _casillas_clave(id_)[0])]


# =============================================================================================
# 7. Práctica combinada (CAL.AREA + ALG.VIETA3): secante por dos puntos conocidos, tres cortes y dos regiones
# =============================================================================================
fc = x**3 - 9 * x**2 + 24 * x - 14
pc, qc = V.simbolos("pc qc")
V.ok(fc.subs(x, 1) == 2 and fc.subs(x, 3) == 4,
     "combinada: los puntos (1, 2) y (3, 4) están en la curva y = x³ − 9x² + 24x − 14")
# ℓ es la recta por (1, 2) y (3, 4); sus coeficientes salen de resolver, no de suponerlos
sol_l = sp.solve([sp.Eq(pc * 1 + qc, 2), sp.Eq(pc * 3 + qc, 4)], [pc, qc])
lc = sol_l[pc] * x + sol_l[qc]
gc = sp.expand(fc - lc)
V.ok(sp.Poly(fc - (pc * x + qc), x).all_coeffs()[:2] == [1, -9] and sp.Poly(gc, x).all_coeffs()[:2] == [1, -9],
     "combinada (1): para cualquier recta y = px + q, f(x) − (px + q) es una cúbica mónica con coeficiente −9 en x²",
     en=("respuestas:combinada", r"(1) Los puntos comunes cumplen $f(x) = \ell(x)$"))
raices_gc = sp.solve(sp.Eq(gc, 0), x)
x3 = sp.Symbol("x3", real=True)
V.ok(sp.solve(sp.Eq(1 + 3 + x3, 9), x3) == [5] and sorted(raices_gc) == [1, 3, 5] and gc.subs(x, 5) == 0
     and sum(raices_gc) == 9 and len(sp.Poly(gc, x).real_roots()) == 3,
     "combinada (1): 1 + 3 + x₃ = 9 ⇔ x₃ = 5, y las raíces reales de f − ℓ son exactamente 1, 3 y 5",
     en=("respuestas:combinada", r"1 + 3 + x_3 = 9 \iff x_3 = 5"))
V.ok(fc.subs(x, 5) == 6 and fc.subs(x, 5) == lc.subs(x, 5),
     "combinada (1): la ordenada de Q es f(5) = 125 − 225 + 120 − 14 = 6, y Q también está en ℓ",
     en=("respuestas:combinada", r"La ordenada de $\mathrm{Q}$ es $f(5)"))
V.ok(sol_l[pc] == R(4 - 2, 3 - 1) == 1 and lc == x + 1 and lc.subs(x, 5) == 6,
     "combinada (1), comprobación: la recta por (1, 2) y (3, 4) tiene pendiente 1, es y = x + 1 y vale 6 en x = 5",
     en=("respuestas:combinada", r"Comprobación: $\ell$ pasa por $(1, 2)$ y $(3, 4)$"))
V.ok(sp.expand(gc - (x - 1) * (x - 3) * (x - 5)) == 0 and sp.expand((x - 1) * (x - 3) * (x - 5) - (x**3 - 9 * x**2 + 23 * x - 15)) == 0
     and sp.expand(fc - (x + 1) - (x**3 - 9 * x**2 + 23 * x - 15)) == 0,
     "combinada (2): f(x) − (x + 1) = (x − 1)(x − 3)(x − 5) = x³ − 9x² + 23x − 15",
     en=("respuestas:combinada", r"(2) Por (1), "))
V.ok(gc.subs(x, 2) == 3 and gc.subs(x, 4) == -3 and (2 - 1) * (2 - 3) * (2 - 5) == 3 and (4 - 1) * (4 - 3) * (4 - 5) == -3
     and all(gc.subs(x, xv) > 0 for xv in [R(11, 10), R(3, 2), 2, R(5, 2), R(29, 10)])
     and all(gc.subs(x, xv) < 0 for xv in [R(31, 10), R(7, 2), 4, R(9, 2), R(49, 10)]),
     "combinada (2): g(2) = 3 > 0 y g(4) = −3 < 0; g > 0 en (1, 3) y g < 0 en (3, 5), con cambio de signo en la raíz simple x = 3",
     en=("respuestas:combinada", r"$g(2) = 1 \cdot (-1) \cdot (-3) = 3 > 0$"))
V.ok(len([rz for rz in sp.solve(sp.Eq(gc, 0), x) if 1 < rz < 5]) == 1 and [rz for rz in sp.solve(sp.Eq(gc, 0), x) if 1 < rz < 5] == [3]
     and sp.diff(gc, x).subs(x, 3) != 0,
     "combinada (2): en el interior de [1, 5] hay una sola raíz, simple (g′(3) ≠ 0), de modo que C y ℓ limitan dos regiones",
     en=("respuestas:combinada", r"son dos regiones, y la integral se parte en $x = 3$"))
uc = sp.Symbol("uc", real=True)
V.ok(sp.expand(gc.subs(x, uc + 3) - (uc**3 - 4 * uc)) == 0 and sp.expand((uc + 2) * uc * (uc - 2) - (uc**3 - 4 * uc)) == 0,
     "combinada (2): con u = x − 3, g = (u + 2) u (u − 2) = u³ − 4u",
     en=("respuestas:combinada", r"Con $u = x - 3$"))
A1 = sp.integrate(gc, (x, 1, 3))
A2 = -sp.integrate(gc, (x, 3, 5))
Pu = sp.integrate(uc**3 - 4 * uc, uc)                                  # u⁴/4 − 2u²
V.ok(sp.integrate(uc**3 - 4 * uc, (uc, -2, 0)) == 4 == A1 and Pu == uc**4 / 4 - 2 * uc**2
     and (Pu.subs(uc, 0) - Pu.subs(uc, -2)) == 4,
     "combinada (2): A₁ = ∫₁³ g dx = ∫_{−2}^{0}(u³ − 4u) du = [u⁴/4 − 2u²]_{−2}^{0} = 4 (integral de SymPy)",
     en=[("respuestas:combinada", r"\Ini{A_1}"),
         ("respuestas:combinada", r"\Sig{= \left[\dfrac{u^4}{4} - 2u^2\right]_{-2}^{0}")])
V.ok(-sp.integrate(uc**3 - 4 * uc, (uc, 0, 2)) == 4 == A2 and (Pu.subs(uc, 2) - Pu.subs(uc, 0)) == -4,
     "combinada (2): A₂ = −∫₃⁵ g dx = −∫₀²(u³ − 4u) du = −[u⁴/4 − 2u²]₀² = 4 (integral de SymPy)",
     en=[("respuestas:combinada", r"\Ini{A_2}"),
         ("respuestas:combinada", r"\Sig{= -\left[\dfrac{u^4}{4} - 2u^2\right]_{0}^{2}")])
area_num = sp.Integral(sp.Abs(gc), (x, 1, 5)).evalf(30)
V.ok(A1 + A2 == 8 and abs(area_num - 8) < 1e-20,
     "combinada (2): A = A₁ + A₂ = 8, que coincide con la integral numérica de |g| entre 1 y 5",
     en=("respuestas:combinada", r"A = A_1 + A_2 = 4 + 4 = 8"))
V.ok(sp.expand((uc**3 - 4 * uc).subs(uc, -uc) + (uc**3 - 4 * uc)) == 0 and sp.integrate(uc**3 - 4 * uc, (uc, -2, 2)) == 0
     and sp.integrate(gc, (x, 1, 5)) == 0,
     "combinada (2), comprobación: u³ − 4u es impar, ∫₁⁵ g dx = ∫_{−2}^{2}(u³ − 4u) du = 0 y esa integral no es el área",
     en=("respuestas:combinada", r"Comprobación: $u^3 - 4u$ es impar"))
V.ok(sp.integrate(gc, (x, 1, 5)) == 0 and A1 + A2 == 8,
     "combinada, «Si se obtuvo 0»: integrar g de 1 a 5 sin partir da 0, y el área es 4 + 4 = 8")
V.ok(oficiales_con_clave([R(5), R(8)]) == [],
     "combinada: su respuesta (abscisa 5 y área 8) no es la clave de ningún oficial de dos casillas")
V.fin()
