"""Verificación de MEXT 2023 · Sección 2 (B2023-2).

Comprueba la factorización de f(x) = (1/3)x^3 - 2x^2 + 3x - 4/3 = (1/3)(x - 1)^2(x - 4),
la derivada f'(x) = (x - 1)(x - 3), la vía rápida (derivar primero + Vieta), los signos y
monotonía, la clave de 11 casillas (sin kanji), la figura lateral, la discusión (proporción
2:1 general con cualquier signo de a, inflexión en el punto medio y remisiones a otros oficiales,
contra su clave), la trampa y las tres prácticas (transferencia: desigualdad con raíz doble
fraccionaria y signo frente a monotonía).

Uso:  python contenido/oficiales/B2023-2/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import comun  # noqa: E402
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k, m, r, al, be, a = V.simbolos("x k m r alpha beta a")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = R(1, 3) * x**3 - 2 * x**2 + 3 * x - R(4, 3)
fp = sp.diff(f, x)
V.ok(fp == x**2 - 4 * x + 3 and sp.factor(fp) == (x - 1) * (x - 3),
     "f'(x) = x² − 4x + 3 = (x − 1)(x − 3), con 1 < 3",
     en=[("solucion", "casillas \\cnum{5} $= 4$ y \\cnum{6} $= 3$"),
         ("solucion", "casillas \\cnum{7} $= 1$ y \\cnum{8} $= 3$")])

V.ok(f.subs(x, 1) == 0 and fp.subs(x, 1) == 0 and f.subs(x, 3) == R(-4, 3),
     "f(1) = 0, f'(1) = 0 (raíz doble x = 1) y f(3) = −4/3 ≠ 0",
     en=("solucion", "La raíz doble de $f$ anula también a $f'$"))

r_sol = sp.solve(sp.Eq(1 + 1 + r, 6), r)
V.ok(r_sol == [4] and sp.expand(f - R(1, 3) * (x - 1)**2 * (x - 4)) == 0,
     "Vieta: 1 + 1 + r = 6 ⇒ r = 4, y f(x) = (1/3)(x − 1)²(x − 4)",
     en=("solucion", "la suma de las tres raíces es $6$"))

# Signo de f(x)
V.ok(all(f.subs(x, xv) < 0 for xv in [-5, 0, R(1, 2)])
     and all(f.subs(x, xv) < 0 for xv in [R(3, 2), 2, 3, R(7, 2)])
     and all(f.subs(x, xv) > 0 for xv in [R(9, 2), 5, 10]),
     "signo de f(x): negative para x < 1 (y también en (1, 4)), positive para x > 4",
     en=[("solucion", "Como $\\dfrac{1}{3}(x - 1)^2 > 0$"),
         ("solucion", "Si $x < 1$: $x - 4 < -3 < 0$")])

# Signo de f'(x) y crecimiento
V.ok(all(fp.subs(x, xv) > 0 for xv in [-3, 0, R(1, 2)])
     and all(fp.subs(x, xv) < 0 for xv in [R(3, 2), 2, R(5, 2)])
     and all(fp.subs(x, xv) > 0 for xv in [R(7, 2), 4, 10]),
     "monotonía: increasing en (−∞, 1), decreasing en (1, 3), increasing en (3, ∞)",
     en=[("solucion", "Partimos de $f'(x) = (x - 1)(x - 3)$"),
         ("solucion", "Si $x < 1$: $x - 1 < 0$"),
         ("solucion", "Si $1 < x < 3$: $x - 1 > 0$"),
         ("solucion", "Si $x > 3$: $x - 1 > 0$")])

V.clave(
    [1, 4, "negative", "positive", 4, 3, 1, 3, "increasing", "decreasing", "increasing"],
    oficial=["1", "4", "negative", "positive", "4", "3", "1", "3", "increasing", "decreasing", "increasing"],
)
V.ok(float(V.fila["puntos"]) == 4 * 11, "nota de la respuesta: 4 pts × 11 casillas = 44 puntos")

# Figura lateral (figuras/solucion.tex): ventana x ∈ [-0.50, 4.90], y ∈ [-2.15, 1.85]
V.ok(f.subs(x, 1) == 0 and f.subs(x, 3) == R(-4, 3) and f.subs(x, 4) == 0
     and f.subs(x, 2) == R(-2, 3) and sp.diff(f, x, 2).subs(x, 2) == 0
     and -2.15 < float(f.subs(x, R(-22, 100))) < 1.85
     and -2.15 < float(f.subs(x, R(445, 100))) < 1.85,
     "figura: raíz doble (1, 0), inflexión (2, −2/3), mínimo local (3, −4/3), corte (4, 0), todo en la ventana")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(3 - 1 == 2 * (4 - 3) and sp.expand(3 * f - (x - 1) * (x**2 - 5 * x + 4)) == 0
     and sp.factor(x**2 - 5 * x + 4) == (x - 1) * (x - 4),
     "discusión: proporción 2:1 (3 − 1 = 2, 4 − 3 = 1) y división polinómica 3f(x) = (x − 1)(x² − 5x + 4)",
     en=[("solucion", "$f'(x) = x^2 - 4x + 3 = (x - 1)(x - 3)$; $f(1) = 0"),
         ("solucion", "Suma de raíces de $x^3 - 6x^2 + 9x - 4$")])

# --- Comprobación por producto, proporción 2:1 general, trampa, citas
# Comprobación rápida: producto de las raíces 1·1·4 = 4 = −(término independiente de x³ − 6x² + 9x − 4)
V.ok(1 * 1 * 4 == 4 and sp.Poly(3 * f, x).all_coeffs()[-1] == -4,
     "comprobación por producto de raíces: 1·1·4 = 4, el opuesto del término independiente −4 de 3f(x)",
     en=("solucion", "Comprobación: el producto de las raíces"))
# Proporción 2:1 general: F' = 3a(x − α)(x − β) ⇒ F(x) − F(α) = a(x − α)²(x − γ), γ = β + (β − α)/2,
# con −b/a = 3(α + β)/2; en el oficial α = 1, β = 3, γ = 4.
Fg = sp.integrate(3 * a * (x - al) * (x - be), x)
coef = sp.Poly(Fg, x).all_coeffs()
gam = be + (be - al) / 2
V.ok(sp.simplify(sp.expand(Fg - Fg.subs(x, al)) - a * (x - al)**2 * (x - gam)) == 0
     and sp.simplify(-coef[1] / coef[0] - 3 * (al + be) / 2) == 0
     and gam.subs({al: 1, be: 3}) == 4 and f.subs(x, 1) == f.subs(x, 4) == 0,
     "discusión: F(x) − F(α) = a(x − α)²(x − γ) con γ = β + (β − α)/2 y −b/a = 3(α + β)/2; aquí γ = 4 y f(1) = f(4) = 0")
# La proporción vale también con a < 0 (ejemplo: −x³ + 3x² + 9x, extremos en −1 y 3, γ = 5)
F_neg = -x**3 + 3 * x**2 + 9 * x
V.ok(sp.expand(sp.diff(F_neg, x) + 3 * (x - 3) * (x + 1)) == 0
     and sp.expand(F_neg - F_neg.subs(x, -1) + (x + 1)**2 * (x - 5)) == 0 and 3 + (3 - (-1)) / 2 == 5,
     "discusión: con a < 0 la proporción 2:1 se mantiene (−x³ + 3x² + 9x: extremos −1 y 3, valor de −1 repetido en 5)")
# Punto de inflexión en el punto medio de los extremos locales y simetría central (B2010-6)
c0, c1, c2 = sp.symbols("c0 c1 c2")
Fc = a * x**3 + c2 * x**2 + c1 * x + c0
xi = -c2 / (3 * a)
tras = sp.expand(Fc.subs(x, x + xi) - Fc.subs(x, xi))
V.ok(sp.simplify(sp.diff(Fc, x, 2).subs(x, xi)) == 0
     and sp.simplify(tras.coeff(x, 2)) == 0 and sp.simplify(tras.coeff(x, 0)) == 0
     and sp.simplify(sum(sp.solve(sp.diff(Fc, x), x)) / 2 - xi) == 0
     and sp.diff(f, x, 2).subs(x, 2) == 0 and f.subs(x, 2) == R(-2, 3) and (1 + 3) / 2 == 2,
     "discusión: la inflexión está en el punto medio de los puntos críticos y la cúbica trasladada a ella es impar (simetría central); aquí (2, −2/3)")
# Trampa: comprobación en x = 0 e intercambio de ① y ②
V.ok(f.subs(x, 0) == R(-4, 3) and fp.subs(x, 0) == 3
     and 1 * 1 * 4 == 4 and 4 * 4 * 1 == 16 and sp.expand((x - 4)**2 * (x - 1)).subs(x, 0) == -16,
     "Trampa: f(0) = −4/3 < 0 y f'(0) = 3 > 0; ①²·② = 4 con (1, 4) y 16 con el intercambio (4, 1)")

# Citas a otros oficiales (Discusión · «Dónde reaparece»), contra su clave
datos = {fila["id"]: fila for fila in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
pa, pb = sp.symbols("pa pb")
f15 = x**3 - 4 * x**2 + pa * x + pb
sol15 = sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [pa, pb])
V.ok(sol15 == {pa: -3, pb: 18} and sp.factor(f15.subs(sol15)) == (x - 3)**2 * (x + 2)
     and datos["B2015-3"]["clave"].replace(" ", "").startswith("-3|18|-2or3"),
     "cita B2015-3: cúbica tangente al eje en x = 3 ⇔ f(3) = f'(3) = 0, a = −3, b = 18 (clave oficial)")
V.ok(sp.solve(sp.Eq(3 + (-1) + x, 3), x) == [1] and datos["B2023-1-4"]["clave"].replace(" ", "") == "(1,-1)",
     "cita B2023-1-4: la tercera abscisa sale de la suma de las tres raíces, 3 + (−1) + x = 3 ⇒ x = 1 (clave oficial)")
# B2010-6: f = x³ − 12x² + 48x − 68 tiene f'(4) = f''(4) = 0, f(4) = −4; trasladada al punto (4, −4) da y = x³
f10 = x**3 - 12 * x**2 + 48 * x - 68
V.ok(sp.diff(f10, x).subs(x, 4) == 0 and sp.diff(f10, x, 2).subs(x, 4) == 0 and f10.subs(x, 4) == -4
     and sp.expand(f10.subs(x, x + 4) + 4) == x**3
     and datos["B2010-6"]["clave"].replace(" ", "") == "3|2|6|2|2|4|4|4|-4",
     "cita B2010-6: la traslación del punto de inflexión al origen da una cúbica impar (x³ − 12x² + 48x − 68 → x³) (clave oficial)")
y14 = x**3 - 9 * x**2 + 15 * x
V.ok(sp.expand(sp.diff(y14, x) - 3 * (x - 1) * (x - 5)) == 0 and y14.subs(x, 1) == 7 and y14.subs(x, 5) == -25
     and sp.factor(y14 - 7) == (x - 1)**2 * (x - 7)
     and datos["B2014-3"]["clave"].replace(" ", "").startswith("X^3-9X^2+15X|7|1|-25|5|7|0or"),
     "cita B2014-3: y' = 3(X − 1)(X − 5) (crece–decrece–crece) y el máximo local 7 se repite en X = 7 (clave oficial)")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
# Gemela (11 casillas, como el oficial): f_g(x) = (1/3)x^3 - 3x^2 + 8x - 20/3 = (1/3)(x - 2)^2(x - 5)
fg = R(1, 3) * x**3 - 3 * x**2 + 8 * x - R(20, 3)
fgp = sp.diff(fg, x)
V.ok(fgp == x**2 - 6 * x + 8 and sp.factor(fgp) == (x - 2) * (x - 4)
     and fg.subs(x, 2) == 0 and fgp.subs(x, 2) == 0 and fg.subs(x, 4) == R(-4, 3)
     and sp.expand(fg - R(1, 3) * (x - 2)**2 * (x - 5)) == 0
     and sp.solve(sp.Eq(2 + 2 + r, 9), r) == [5]
     and 2 * 2 * 5 == 20 and sp.Poly(3 * fg, x).all_coeffs()[-1] == -20
     and all(fgp.subs(x, xv) < 0 for xv in [R(5, 2), 3, R(7, 2)]),
     "gemela: f_g = (1/3)(x − 2)²(x − 5), f'_g = (x − 2)(x − 4), decreciente en (2, 4); producto de raíces 20",
     en=[("respuestas", "\\cnum{5} $= 6$, \\cnum{6} $= 8$"),
         ("respuestas", "raíz doble en $x = 2$: \\cnum{1} $= 2$"),
         ("respuestas", "la suma de raíces es $9$"),
         ("respuestas", "Si $2 < x < 4$: $x - 2 > 0$")])
V.ok(all(fg.subs(x, xv) < 0 for xv in [-3, 0, 1, R(7, 2), 4])
     and all(fg.subs(x, xv) > 0 for xv in [6, 8])
     and all(fgp.subs(x, xv) > 0 for xv in [0, 1, R(3, 2), 5, 6]),
     "gemela: negative para x < 2 y positive para x > 5; increasing en (−∞, 2), decreasing en (2, 4), increasing en (4, ∞)",
     en=[("respuestas", "Como $\\dfrac{1}{3}(x - 2)^2 > 0$ para todo $x \\neq 2$"),
         ("respuestas", "Si $x < 2$: $x - 2 < 0$"),
         ("respuestas", "Si $x > 4$: $x - 2 > 0$")])
V.ok(2 * 2 * 5 == 20 and 5 * 5 * 2 == 50 and 50 != 20 and fg.subs(x, 0) == R(-20, 3),
     "gemela, «Si se obtuvo»: intercambiar raíz doble y simple da ①²·② = 50 en lugar de 20; f_g(0) = −20/3 < 0 desmiente «positive» en ③")
V.ok([2, 5, 6, 8, 2, 4] != [1, 4, 4, 3, 1, 3],
     "gemela: casillas numéricas [2, 5, 6, 8, 2, 4] distintas del oficial [1, 4, 4, 3, 1, 3]")

# Variación: g(x) = -x^3 + 3x^2 + 9x + k
gv = -x**3 + 3 * x**2 + 9 * x + k
gvp = sp.diff(gv, x)
V.ok(sp.simplify(gvp - (-3) * (x + 1) * (x - 3)) == 0
     and all(gvp.subs(x, xv) < 0 for xv in [-3, -2, 4, 6])
     and all(gvp.subs(x, xv) > 0 for xv in [0, 1, 2]),
     "variación: g'(x) = −3(x + 1)(x − 3), decrece en (−∞, −1] y [3, ∞), crece en [−1, 3]",
     en=[("respuestas", "Signo de $g'(x)$: negativa"),
         ("respuestas", "$g$ decrece en $(-\\infty, -1]$")])
gmin = gv.subs(x, -1)
gmax = gv.subs(x, 3)
V.ok(gmin == k - 5 and gmax == k + 27
     and sp.solve(gmin, k) == [5] and sp.solve(gmax, k) == [-27]
     and sp.factor(gv.subs(k, 5)) == -(x + 1)**2 * (x - 5)
     and sp.factor(gv.subs(k, -27)) == -(x - 3)**2 * (x + 3),
     "variación: g(−1) = k − 5, g(3) = k + 27; dos soluciones reales distintas ⇔ k = 5 o k = −27",
     en=[("respuestas", "Mínimo local en $x = -1$"),
         ("respuestas", "Máximo local en $x = 3$"),
         ("respuestas", "Con exactamente dos soluciones distintas, un extremo vale $0$"),
         ("respuestas", "$k - 5 = 0 \\iff k = 5$")])
# conteo de soluciones de g(x) = 0 según k: 1 si k > 5 o k < −27; 3 si −27 < k < 5; 2 si k = 5 o k = −27
n_g = lambda kv: len(set(sp.real_roots(sp.Poly(gv.subs(k, kv), x))))  # noqa: E731
V.ok(all(n_g(kv) == 1 for kv in [-40, -28, 6, 20])
     and all(n_g(kv) == 3 for kv in [-26, -10, 0, 4])
     and n_g(5) == 2 and n_g(-27) == 2,
     "variación, conteo: g(x) = 0 tiene 1 solución real si k > 5 o k < −27, 3 si −27 < k < 5 y 2 si k = 5 o k = −27",
     en=("respuestas", "Si $k > 5$ o $k < -27$"))

# Transferencia: p(x) = 4x^3 - 12x^2 + 9x - 2 = (2x - 1)^2 (x - 2); desigualdad y signo frente a monotonía
pt = 4 * x**3 - 12 * x**2 + 9 * x - 2
ptp = sp.diff(pt, x)
V.ok(sp.expand(ptp - 3 * (2 * x - 1) * (2 * x - 3)) == 0 and sorted(sp.solve(ptp, x)) == [R(1, 2), R(3, 2)],
     "transferencia: p'(x) = 12x² − 24x + 9 = 3(2x − 1)(2x − 3), raíces 1/2 y 3/2",
     en=("respuestas", "p'(x) = 12x^2 - 24x + 9 = 3(2x - 1)(2x - 3)"))
V.ok(pt.subs(x, R(1, 2)) == 0 and ptp.subs(x, R(1, 2)) == 0 and pt.subs(x, R(3, 2)) == -2,
     "transferencia: p(1/2) = 0 = p'(1/2) (raíz doble) y p(3/2) = −2 ≠ 0",
     en=("respuestas", "raíz doble en $x = \\frac{1}{2}$"))
V.ok(sp.solve(sp.Eq(R(1, 2) + R(1, 2) + r, R(12, 4)), r) == [2]
     and sp.expand(pt - 4 * (x - R(1, 2))**2 * (x - 2)) == 0 and sp.expand(pt - (2 * x - 1)**2 * (x - 2)) == 0
     and ((2 * x - 1)**2 * (x - 2)).subs(x, 0) == -2,
     "transferencia: Vieta 1/2 + 1/2 + s = 3 ⇒ s = 2, p = 4(x − 1/2)²(x − 2) = (2x − 1)²(x − 2), p(0) = −2",
     en=[("respuestas", "Suma de raíces $\\frac{12}{4} = 3$"),
         ("respuestas", "p(x) = 4\\left(x - \\tfrac{1}{2}\\right)^2(x - 2)")])
sol_ge = sp.solve_univariate_inequality(pt >= 0, x, relational=False)
sol_neg = sp.solve_univariate_inequality(pt < 0, x, relational=False)
sol_crec = sp.solve_univariate_inequality(ptp > 0, x, relational=False)
V.ok(sol_ge == sp.Union(sp.FiniteSet(R(1, 2)), sp.Interval(2, sp.oo))
     and sol_neg == sp.Union(sp.Interval.open(-sp.oo, R(1, 2)), sp.Interval.open(R(1, 2), 2))
     and sol_crec == sp.Union(sp.Interval.open(-sp.oo, R(1, 2)), sp.Interval.open(R(3, 2), sp.oo))
     and sp.Intersection(sol_neg, sol_crec) == sp.Union(sp.Interval.open(-sp.oo, R(1, 2)), sp.Interval.open(R(3, 2), 2)),
     "transferencia: p ≥ 0 ⇔ x = 1/2 o x ≥ 2; p < 0 y p' > 0 ⇔ x < 1/2 o 3/2 < x < 2",
     en=[("respuestas", "(1) Para $x \\neq \\frac{1}{2}$, $(2x - 1)^2 > 0$"),
         ("respuestas", "$p(x) \\ge 0$ exactamente si"),
         ("respuestas", "(2) $p(x) < 0$ si $x < 2$"),
         ("respuestas", "Las dos a la vez")])
V.ok(sp.Interval.open(R(1, 2), R(3, 2)).is_subset(sol_neg) and ptp.subs(x, 1) == -3
     and sp.Interval(2, sp.oo).is_subset(sol_ge) and R(1, 2) in sol_ge,
     "transferencia, «Si se obtuvo»: x = 1/2 es solución aislada de p ≥ 0; en (1/2, 3/2) p es negativa y p'(1) = −3 < 0")
V.ok(all(sp.Poly(pt, x).all_coeffs() != sp.Poly(q_, x).all_coeffs()
         for q_ in [x**3 - 3 * x**2 + 4, x**3 - 3 * x + 2, 3 * f, 3 * fg]),
     "transferencia: cúbica nueva, distinta de la de B2014-3 (t³ − 3t² + 4), de la de ALG.VIETA3 y de las del oficial y la gemela")

# La gemela conserva la propiedad de los números del oficial (ESTANDAR §4.5): cúbica con raíz doble en un cero de f′,
# raíz simple a la derecha, derivada con raíces enteras y coeficiente principal 1/3
V.ok(sp.expand(fg - R(1, 3) * (x - 2)**2 * (x - 5)) == 0 and sp.factor(sp.diff(fg, x)) == (x - 2) * (x - 4)
     and fg.subs(x, 2) == 0 and sp.diff(fg, x).subs(x, 2) == 0 and 2 < 5 and sp.Poly(fg, x).LC() == R(1, 3)
     and fg.subs(x, 4) != 0,
     "gemela: conserva la propiedad del oficial: f = (1/3)(x − 2)²(x − 5), raíz doble x = 2 (f(2) = f'(2) = 0) con 2 < 5, f' = (x − 2)(x − 4) de raíces enteras y coeficiente principal 1/3")

# =============================================================================================
# 4. Práctica combinada: límite con (x − 4)² en el denominador (CAL.LIM) + estudio de la cúbica (CAL.CUBICA)
#    La raíz doble va en x = 4 (no en 3) para no anticipar la cúbica de B2015-3, tangente al eje en x = 3.
# =============================================================================================
qa, qb, qc, ss, tt = V.simbolos("qa qb qc ss tt")
Fq = x**3 + qa * x**2 + qb * x + qc
fcb = (x - 4)**2 * (x + 1)
fcbp = sp.diff(fcb, x)
# (1) El límite es finito solo si (x − 4)² divide a f, y entonces vale 4 − s
q_gen = sp.div(Fq, x - 4, x)
V.ok(q_gen[1] == Fq.subs(x, 4) and sp.expand(sp.div(Fq, x - 4, x)[0].subs(x, 4) - sp.diff(Fq, x).subs(x, 4)).subs(
         sp.solve(Fq.subs(x, 4), qc, dict=True)[0]) == 0,
     "combinada (1): el resto de dividir f entre x − 4 es f(4) y, con f(4) = 0, el cociente q cumple q(4) = f'(4)")
sol_abc = sp.solve([Fq.subs(x, 4), sp.diff(Fq, x).subs(x, 4), sp.diff(Fq, x, 2).subs(x, 4) / 2 - 5], [qa, qb, qc], dict=True)
V.ok(len(sol_abc) == 1 and sol_abc[0] == {qa: -7, qb: 8, qc: 16}
     and sp.expand(Fq.subs(sol_abc[0]) - fcb) == 0
     and sp.limit(Fq.subs(sol_abc[0]) / (x - 4)**2, x, 4) == 5,
     "combinada (1): la única cúbica mónica con límite 5 de f/(x − 4)² en x = 4 es a = −7, b = 8, c = 16, f = (x − 4)²(x + 1)",
     en=("respuestas:combinada", r"$4 - s = 5$, de donde $s = -1$"))
# Si f(4) ≠ 0, o si f(4) = 0 con raíz simple, el cociente no tiene límite finito (ejemplos concretos)
lim_no_cero = sp.limit((x**3 + x + 5) / (x - 4)**2, x, 4)                      # f(4) = 73 ≠ 0
lim_no_doble = sp.limit(((x - 4) * (x**2 + 1)) / (x - 4)**2, x, 4, "+")        # raíz simple en 4
lim_no_doble_izq = sp.limit(((x - 4) * (x**2 + 1)) / (x - 4)**2, x, 4, "-")
V.ok(lim_no_cero == sp.oo and lim_no_doble == sp.oo and lim_no_doble_izq == -sp.oo,
     "combinada (1): con f(4) ≠ 0 o con raíz simple en 4 el cociente por (x − 4)² no tiene límite finito (instancias: x³ + x + 5 y (x − 4)(x² + 1))",
     en=[("respuestas:combinada", r"Si $f(4) \neq 0$, el numerador tiende"),
         ("respuestas:combinada", r"Para $x \neq 4$ el cociente es")])
V.ok(sp.cancel(fcb / (x - 4)**2) == x + 1 and sp.limit(fcb / (x - 4)**2, x, 4) == 5
     and sp.cancel(((x - 4)**2 * (x - ss)) / (x - 4)**2) == x - ss and sp.limit(((x - 4)**2 * (x - ss)) / (x - 4)**2, x, 4) == 4 - ss
     and sp.solve(sp.Eq(4 - ss, 5), ss) == [-1],
     "combinada (1): (x − 4)²(x − s)/(x − 4)² = x − s, límite 4 − s; 4 − s = 5 ⇒ s = −1",
     en=("respuestas:combinada", r"\dfrac{f(x)}{(x - 4)^2} = x - s"))
V.ok(sp.expand((x - 4)**2 * (x + 1) - (x**2 - 8 * x + 16) * (x + 1)) == 0 and sp.expand((x**2 - 8 * x + 16) * (x + 1) - (x**3 - 7 * x**2 + 8 * x + 16)) == 0,
     "combinada (1): (x − 4)²(x + 1) = (x² − 8x + 16)(x + 1) = x³ − 7x² + 8x + 16",
     en=[("respuestas:combinada", r"\Ini{(x - 4)^2(x + 1)}"),
         ("respuestas:combinada", r"\Sig{= x^3 - 7x^2 + 8x + 16}")])
V.ok(fcb.subs(x, 4) == 64 - 112 + 32 + 16 == 0 and sp.expand(fcb - (x**3 - 7 * x**2 + 8 * x + 16)) == 0
     and sp.cancel(fcb / (x - 4)**2) == x + 1 and (4 + 1) == 5,
     "combinada (1): f(4) = 64 − 112 + 32 + 16 = 0 y f/(x − 4)² = x + 1 → 5",
     en=("respuestas:combinada", "Comprobación: $f(4) = 64 - 112 + 32 + 16 = 0$"))
# (2) Derivada, signo y monotonía
V.ok(sp.factor(fcbp) == (3 * x - 2) * (x - 4) and sp.expand(fcbp - (3 * x**2 - 14 * x + 8)) == 0
     and sorted(sp.solve(fcbp, x)) == [R(2, 3), 4] and R(2, 3) < 4 and sp.Poly(fcbp, x).LC() == 3 > 0,
     "combinada (2): f'(x) = 3x² − 14x + 8 = (3x − 2)(x − 4), raíces 2/3 < 4 y coeficiente principal 3 > 0",
     en=("respuestas:combinada", r"f'(x) = 3x^2 - 14x + 8 = (3x - 2)(x - 4)"))
sol_pos = sp.solve_univariate_inequality(fcbp > 0, x, relational=False)
sol_neg = sp.solve_univariate_inequality(fcbp < 0, x, relational=False)
V.ok(sol_pos == sp.Union(sp.Interval.open(-sp.oo, R(2, 3)), sp.Interval.open(4, sp.oo)) and sol_neg == sp.Interval.open(R(2, 3), 4),
     "combinada (2): f' > 0 si x < 2/3 o x > 4 y f' < 0 si 2/3 < x < 4",
     en=[("respuestas:combinada", r"$f'(x) > 0$ si $x < \dfrac{2}{3}$ o $x > 4$"),
         ("respuestas:combinada", r"$f$ crece en $\left(-\infty, \dfrac{2}{3}\right]$ y en $[4, \infty)$, y decrece")])
V.ok(all(fcb.subs(x, a_) < fcb.subs(x, b_) for a_, b_ in [(-5, R(2, 3)), (-1, 0), (4, 5), (5, 10)])           # crece en (−∞, 2/3] y [4, ∞)
     and all(fcb.subs(x, a_) > fcb.subs(x, b_) for a_, b_ in [(R(2, 3), 1), (1, 3), (3, 4)])                  # decrece en [2/3, 4]
     and fcb.subs(x, R(2, 3)) == R(500, 27) and fcb.subs(x, 4) == 0,
     "combinada (2): f crece en (−∞, 2/3] y [4, ∞) y decrece en [2/3, 4] (instancias; máximo local 500/27 en 2/3 y mínimo 0 en 4)")
sol_f_pos = sp.solve_univariate_inequality(fcb > 0, x, relational=False)
V.ok(all(((x_ - 4)**2) > 0 for x_ in [-4, 0, 2, 5]) and sp.Poly((x - 4)**2, x).LC() == 1
     and sp.cancel(fcb / (x - 4)**2) == x + 1 and sol_f_pos == sp.Union(sp.Interval.open(-1, 4), sp.Interval.open(4, sp.oo)),
     "combinada (2): (x − 4)² > 0 si x ≠ 4, luego f tiene el signo de x + 1; f > 0 ⇔ x > −1 y x ≠ 4",
     en=[("respuestas:combinada", r"Como $(x - 4)^2 > 0$ para $x \neq 4$"),
         ("respuestas:combinada", r"$f(x) > 0 \iff x > -1$ y $x \neq 4$")])
V.ok(fcb.subs(x, -2) == -36 == 36 * (-1) and (-2 - 4)**2 == 36 and fcb.subs(x, 0) == 16 == 16 * 1 and -2 < -1 < 0,
     "combinada (2): f(−2) = 36·(−1) = −36 < 0 y f(0) = 16·1 = 16 > 0, un valor a cada lado de −1",
     en=("respuestas:combinada", r"Comprobación: $f(-2) = 36 \cdot (-1) = -36 < 0$"))
# (3) Límite de f/(x + 1)² en x = −1
V.ok(sp.simplify(fcb / (x + 1)**2 - (x - 4)**2 / (x + 1)) == 0 and sp.cancel(fcb / (x + 1)) == sp.expand((x - 4)**2)
     and (-1 - 4)**2 == 25,
     "combinada (3): f(x)/(x + 1)² = (x − 4)²/(x + 1) tras cancelar un factor x + 1, con numerador → 25",
     en=[("respuestas:combinada", r"(3) Para $x \neq -1$ y $x \neq 4$"),
         ("respuestas:combinada", r"Cuando $x \to -1$, el numerador")])
lim_der = sp.limit(fcb / (x + 1)**2, x, -1, "+")
lim_izq = sp.limit(fcb / (x + 1)**2, x, -1, "-")
V.ok(lim_der == sp.oo and lim_izq == -sp.oo and lim_der != lim_izq,
     "combinada (3): el límite por la derecha es +∞, por la izquierda −∞ (distintos: el límite no existe)",
     en=[("respuestas:combinada", r"Por la derecha, $x + 1 \to 0^{+}$"),
         ("respuestas:combinada", "Los límites laterales son distintos")])
V.ok(sp.limit(fcb / (x - 4)**2, x, 4, "+") == sp.limit(fcb / (x - 4)**2, x, 4, "-") == 5
     and lim_der == sp.oo and lim_izq == -sp.oo
     and all(sp.sign(fcb.subs(x, -1 + d_)) == sp.sign(d_) for d_ in [R(-1, 10), R(1, 10)])
     and all(sp.sign(fcb.subs(x, 4 + d_)) == 1 for d_ in [R(-1, 10), R(1, 10)]),
     "combinada, párrafo final: la raíz doble en 4 da límite finito 5 con (x − 4)²; la raíz simple en −1 no lo da con (x + 1)² "
     "(límites laterales ±∞); f cambia de signo en −1 y no en 4")
# «Si se obtuvo a = −17, b = 88, c = −144»: s − 4 = 5 ⇒ s = 9
fmal = (x - 4)**2 * (x - 9)
V.ok(sp.expand(fmal - (x**3 - 17 * x**2 + 88 * x - 144)) == 0 and sp.solve(sp.Eq(ss - 4, 5), ss) == [9]
     and sp.limit(fmal / (x - 4)**2, x, 4) == -5 and -5 != 5,
     "combinada, «Si se obtuvo a = −17, b = 88, c = −144»: con s − 4 = 5, f = (x − 4)²(x − 9) tiene el cociente x − 9 y límite −5, no 5")
V.ok(fcb.subs(x, 4) == 0 and 4 > -1 and 4 not in sp.Interval.open(-1, 4) and 4 not in sp.Interval.open(4, sp.oo),
     "combinada, «Si se obtuvo f(x) > 0 si x > −1»: en x = 4, f(4) = 0 no es positiva y 4 queda fuera del conjunto")
# Distinta de la cúbica de B2015-3 (tangente al eje en x = 3)
V.ok(fcb.subs(x, 3) != 0 and sp.diff(fcb, x).subs(x, 3) != 0,
     "combinada: la raíz doble está en x = 4; x = 3 (la de B2015-3) no es raíz de f")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_probs = {rr_["id"]: rr_ for rr_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_claves = {i: tuple(_norm_clave(tk) for tk in r_["clave"].split("|")) for i, r_ in _probs.items()}
_nuevas = {
    "combinada (1)": {"-7", "8", "16"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
