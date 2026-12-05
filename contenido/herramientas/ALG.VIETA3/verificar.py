"""Verificación de la Herramienta «Intersección de una cúbica y una recta» (ALG.VIETA3).

La demostración usa letras libres (x₁, x₂, x₃, m, n): los renglones que no son identidades se cubren
aquí con comprobaciones explícitas (coeficientes del producto, rectas concretas con suma de raíces
−b/a, raíces complejas, tangencia) y se comprueban los ejemplos de «Cuándo sirve» y de «Cuándo no
sirve» y los datos de la figura.

También se comprueban la existencia de la tercera raíz real y la multiplicidad de la tangencia
(división exacta por (x − x₁)(x − x₂) y por (x − x₁)²), la recta por un punto de la curva, la recta horizontal, la parábola en
lugar de la recta y las remisiones a otros oficiales, cada una contra su clave oficial.

Se comprueban además el contraejemplo de la hipótesis «dos raíces reales» (y = x³ con y = 1), la
condición x₂ ≠ x₁ de la recta horizontal (distinto salvo en el punto de inflexión estacionario, con su contraejemplo y = x³ con
y = 0) y la comprobación de que la realidad de x₃ se justifica una sola vez.

Uso:  python contenido/herramientas/ALG.VIETA3/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def clave_de(i):
    return [s.strip() for s in probs[i]["clave"].split("|")]


x, a, b, c, d, m, n, x1, x2, x3 = V.simbolos("x a b c d m n x_1 x_2 x_3")
F = a * x**3 + b * x**2 + c * x + d

# ---------------------------------------------------------------------------------------------
# Resultado y demostración
# ---------------------------------------------------------------------------------------------
inter = sp.expand(F - (m * x + n))
PI = sp.Poly(inter, x)
V.ok(sp.expand(inter - (a * x**3 + b * x**2 + (c - m) * x + (d - n))) == 0
     and PI.coeff_monomial(x**3) == a and PI.coeff_monomial(x**2) == b,
     "f(x) = mx + n ⇔ ax³ + bx² + (c − m)x + (d − n) = 0: los mismos a y b que f",
     en=("herramienta", "Los puntos comunes cumplen"))

prod = sp.expand(a * (x - x1) * (x - x2) * (x - x3))
P = sp.Poly(prod, x)
V.ok(P.coeff_monomial(x**3) == a
     and sp.expand(P.coeff_monomial(x**2) + a * (x1 + x2 + x3)) == 0
     and sp.expand(P.coeff_monomial(x) - a * (x1 * x2 + x1 * x3 + x2 * x3)) == 0
     and sp.expand(P.coeff_monomial(1) + a * x1 * x2 * x3) == 0,
     "a(x − x₁)(x − x₂)(x − x₃) = ax³ − a(x₁ + x₂ + x₃)x² + a(x₁x₂ + x₁x₃ + x₂x₃)x − a x₁x₂x₃",
     en=("herramienta", "- s_1 x^2 + s_2 x - s_3"))

# Teorema del factor, con rectas concretas: si x₁, x₂, x₃ son las raíces de f(x) − (mx + n), entonces
# f(x) − (mx + n) = a(x − x₁)(x − x₂)(x − x₃). No es una identidad en las letras libres: se comprueba en casos.
cubica = 3 * x**3 - 5 * x**2 + 2 * x - 7           # a = 3, b = −5: −b/a = 5/3
rectas = [(0, 0), (1, 2), (-4, 9), (sp.Rational(1, 2), -3), (10, 1)]
for mm, nn in rectas:
    pol = sp.Poly(cubica - (mm * x + nn), x)
    raices = pol.nroots(n=30)
    producto = sp.Poly(sp.expand(3 * sp.prod([x - r for r in raices])), x)
    V.ok(all(abs(complex(u) - complex(v)) < 1e-12 for u, v in zip(producto.all_coeffs(), pol.all_coeffs()))
         and abs(sum(complex(r) for r in raices) - 5 / 3) < 1e-12,
         f"cúbica 3x³ − 5x² + 2x − 7 y recta y = ({mm})x + ({nn}): f − l = 3(x − x₁)(x − x₂)(x − x₃) y la suma es 5/3 = −b/a")
V.ok(sp.expand(inter - prod) != 0 and sp.degree(inter, x) == 3,
     "con letras libres, ax³ + … = a(x − x₁)(x − x₂)(x − x₃) no es una identidad: vale solo si x₁, x₂, x₃ son las raíces "
     "(comprobado arriba con cinco rectas)",
     en=("herramienta", "g(x) = a(x - x_1)(x - x_2)(x - x_3)"))

V.ok(sp.expand(sp.solve(sp.Eq(b, P.coeff_monomial(x**2)), b)[0] + a * (x1 + x2 + x3)) == 0
     and sp.simplify(-b / a - (x1 + x2 + x3)) != 0
     and sp.simplify((-b / a - (x1 + x2 + x3)).subs(b, -a * (x1 + x2 + x3))) == 0,
     "b = −a(x₁ + x₂ + x₃) ⇔ x₁ + x₂ + x₃ = −b/a (dividiendo entre a ≠ 0)",
     en=("herramienta", "$b = -a s_1$, de donde"))
V.ok(sp.expand(-a * x1 * x2 * x3 - P.coeff_monomial(1)) == 0
     and sp.expand(a * (x1 * x2 + x1 * x3 + x2 * x3) - P.coeff_monomial(x)) == 0
     and PI.coeff_monomial(x) == c - m and PI.coeff_monomial(1) == d - n,
     "los coeficientes de x y el independiente de la cúbica de intersección son c − m y d − n: dependen de m y n",
     en=("herramienta", "$c - m = a s_2$ y $d - n = -a s_3$"))
V.ok(sp.solve(sp.Eq(x1 + x2 + x3, -b / a), x3) == [-b / a - x1 - x2],
     "x₁ + x₂ + x₃ = −b/a ⇔ x₃ = −b/a − x₁ − x₂ (y es real si a, b, x₁, x₂ lo son: suma y resta de reales)",
     en=("herramienta", "x_3 = -\\dfrac{b}{a} - x_1 - x_2"))
V.ok(sp.expand(F.subs(x, x3) - (m * x3 + n) - (inter.subs(x, x3))) == 0,
     "en una raíz x₃ de la cúbica de intersección, f(x₃) = m x₃ + n: la ordenada se lee en la curva o en la recta",
     en=("herramienta", "La ordenada del tercer punto es $f(x_3)$"))

# Las raíces complejas también cuentan: x³ − 3x² + 1 = 20 tiene una raíz real y dos complejas conjugadas
rs = sp.Poly(x**3 - 3 * x**2 + 1 - 20, x).nroots(n=30)
V.ok(sum(1 for r in rs if abs(sp.im(r)) < 1e-12) == 1 and abs(sum(complex(r) for r in rs) - 3) < 1e-12,
     "x³ − 3x² − 19 = 0 tiene una raíz real y dos complejas, y las tres suman 3 = −b/a: de ahí «con dos intersecciones reales»")

# ---------------------------------------------------------------------------------------------
# Existencia de la tercera raíz real y multiplicidad de la tangencia
# ---------------------------------------------------------------------------------------------
fp_ = sp.diff(F, x)
# (a) dos abscisas distintas x₁ ≠ x₂: la recta por (x₁, f(x₁)) y (x₂, f(x₂)) da g = f − l divisible entre (x − x₁)(x − x₂),
#     y el cociente es a(x − x₃) con x₃ = −b/a − x₁ − x₂ (real si lo son a, b, x₁, x₂)
m12 = sp.cancel((F.subs(x, x2) - F.subs(x, x1)) / (x2 - x1))
n12 = sp.expand(F.subs(x, x1) - m12 * x1)
g12 = sp.expand(F - (m12 * x + n12))
q12, r12 = sp.div(sp.Poly(sp.together(g12), x), sp.Poly((x - x1) * (x - x2), x))
q12e = sp.simplify(q12.as_expr())
V.ok(sp.simplify(g12.subs(x, x1)) == 0 and sp.simplify(g12.subs(x, x2)) == 0
     and sp.simplify(r12.as_expr()) == 0
     and sp.simplify(q12e - a * (x - (-b / a - x1 - x2))) == 0 and sp.degree(q12e, x) == 1,
     "x₁ ≠ x₂ raíces de g: (x − x₁)(x − x₂) divide a g y el cociente es a(x − x₃), con x₃ = −b/a − x₁ − x₂",
     en=("herramienta", r"Si $x_1 \neq x_2$ son raíces de $g$"))
# (b) tangente en x₁: m = f′(x₁), g(x₁) = g′(x₁) = 0, (x − x₁)² divide a g y el cociente es a(x − x₃), x₃ = −b/a − 2x₁
mt = fp_.subs(x, x1)
nt = sp.expand(F.subs(x, x1) - mt * x1)
gt = sp.expand(F - (mt * x + nt))
qt, rt = sp.div(sp.Poly(gt, x), sp.Poly((x - x1)**2, x))
qte = sp.simplify(qt.as_expr())
V.ok(sp.simplify(gt.subs(x, x1)) == 0 and sp.simplify(sp.diff(gt, x).subs(x, x1)) == 0
     and sp.expand(sp.diff(gt, x) - (fp_ - mt)) == 0
     and sp.simplify(rt.as_expr()) == 0 and sp.simplify(qte - a * (x - (-b / a - 2 * x1))) == 0,
     "tangente en x₁ (m = f′(x₁)): g(x₁) = g′(x₁) = 0, (x − x₁)² divide a g y el tercer cero es x₃ = −b/a − 2x₁",
     en=("herramienta", "Si la recta es tangente en $x_1$, $m = f'(x_1)$"))
# (c) si x₃ coincide con x₁ (x₁ ≠ x₂), x₁ es raíz doble de g: la recta es tangente allí
gx = sp.expand(a * (x - x1)**2 * (x - x2))
V.ok(sp.simplify(sp.diff(gx, x).subs(x, x1)) == 0 and sp.simplify(sp.Poly(gx, x).coeff_monomial(x**2) / a + (2 * x1 + x2)) == 0
     and sp.simplify(sp.Poly(gx, x).coeff_monomial(x**2) / a + (x1 + x2 + x1)) == 0,
     "Resultado: si x₃ = x₁, g = a(x − x₁)²(x − x₂): g′(x₁) = 0 y la recta es tangente en x₁ (no hay otro punto)")

# ---------------------------------------------------------------------------------------------
# Cuándo sirve
# ---------------------------------------------------------------------------------------------
g = x**3 - 3 * x
V.ok(sp.diff(g, x).subs(x, 1) == 0 and g.subs(x, 1) == -2,
     "cuándo sirve: la tangente a x³ − 3x en x₁ = 1 es y = −2")
V.ok(sp.expand((x - 1)**2 * (x + 2)) == x**3 - 3 * x + 2 == sp.expand(g + 2)
     and 2 * 1 + (-2) == 0 == -sp.Poly(g, x).coeff_monomial(x**2) / sp.Poly(g, x).coeff_monomial(x**3),
     "cuándo sirve: x³ − 3x + 2 = (x − 1)²(x + 2); 2x₁ + x₂ = 2 − 2 = 0 = −b/a, con b = 0")
cub0 = x**3 - 6 * x**2 + 8 * x
raices_m = sp.solve(cub0 - 3 * x, x)
V.ok(sorted(raices_m) == [0, 1, 5] and sp.Rational(1 + 5, 2) == 3 == sp.Rational(6 - 0, 2),
     "cuándo sirve: con x₁ = 0 las otras dos abscisas suman −b/a − x₁ = 6 y el punto medio es 3 (en y = 3x valen 1 y 5)")
V.ok(sp.expand((x - 3) * (x + 1) * (x - 1)) == x**3 - 3 * x**2 - x + 3 and 3 + (-1) + 1 == 3,
     "cuándo sirve (comprobación): x³ − 3x² − x + 3 = (x − 3)(x + 1)(x − 1), con suma 3 = −b/a")

# --- Punto conocido de la curva, recta horizontal y remisiones (todas contra su clave oficial) ---
# Recta por (x₁, f(x₁)), un punto de la curva: g = (x − x₁)(a x² + (b + a x₁) x + …); las otras dos abscisas suman −b/a − x₁
m0, n0 = V.simbolos("m_0 n_0")
g_pto = sp.expand(F - (m0 * x + n0)).subs(n0, sp.expand(F.subs(x, x1) - m0 * x1))
qp, rp_ = sp.div(sp.Poly(sp.expand(g_pto), x), sp.Poly(x - x1, x))
V.ok(sp.simplify(rp_.as_expr()) == 0 and sp.degree(qp.as_expr(), x) == 2
     and sp.simplify(-qp.coeff_monomial(x) / qp.coeff_monomial(x**2) - (-b / a - x1)) == 0
     and F.subs(x, 0) == d,
     "cuándo sirve (punto conocido de la curva): las otras dos abscisas suman −b/a − x₁; el origen está en la curva si y solo si d = 0")
cuad = sp.Poly(x**2 - 6 * x + 8 - m0, x)
V.ok(sp.discriminant(cuad.as_expr(), x) == 4 + 4 * m0 and sp.discriminant(cuad.as_expr(), x).subs(m0, -2) < 0,
     "cuándo sirve: la cuadrática que queda puede no tener raíces reales (en x³ − 6x² + 8x = mx, D = 4 + 4m < 0 si m < −1): «si esos cortes existen»")
# Parábola en lugar de recta: g = f − (px² + qx + r) tiene coeficiente de x² igual a b − p, y la suma es −(b − p)/a
p0, q0, r0 = V.simbolos("p_0 q_0 r_0")
gpar = sp.Poly(sp.expand(F - (p0 * x**2 + q0 * x + r0)), x)
V.ok(gpar.coeff_monomial(x**3) == a and gpar.coeff_monomial(x**2) == b - p0
     and (-(b - p0) / a).subs({a: 1, b: 0, p0: 1}) == 1,
     "cuándo no sirve: con una parábola px² + qx + r, la suma es −(b − p)/a (en x³ − 3x = x²: a = 1, b = 0, p = 1, suma 1)")
# Recta horizontal tangente en x₁ (f′(x₁) = 0): tercera abscisa −b/a − 2x₁
gk = sp.expand(F - F.subs(x, x1))
V.ok(sp.simplify(sp.expand(gk.subs(c, -(3 * a * x1**2 + 2 * b * x1))) - sp.expand(a * (x - x1)**2 * (x - (-b / a - 2 * x1)))) == 0
     and sp.simplify(fp_.subs(c, -(3 * a * x1**2 + 2 * b * x1)).subs(x, x1)) == 0,
     "cuándo sirve (recta horizontal): si f′(x₁) = 0 (c = −3a x₁² − 2b x₁), f(x) − f(x₁) = a(x − x₁)²(x − x₂) con x₂ = −b/a − 2x₁")
# Con f′(x₁) = 0: x₂ = −b/a − 2x₁ coincide con x₁ solo en el punto de inflexión estacionario (f″(x₁) = 0, x₁ = −b/(3a));
# en cualquier otro caso es un extremo local (f″(x₁) ≠ 0) y la horizontal vuelve a cortar la gráfica en otro punto
c_est = -(3 * a * x1**2 + 2 * b * x1)
f2_x1 = sp.diff(F, x, 2).subs(x, x1)
V.ok(sp.simplify((-b / a - 2 * x1) - x1 + 3 * (x1 + b / (3 * a))) == 0
     and sp.simplify(f2_x1 - 6 * a * (x1 + b / (3 * a))) == 0
     and sp.solve(sp.Eq(-b / a - 2 * x1, x1), x1) == [-b / (3 * a)] and sp.solve(sp.Eq(f2_x1, 0), x1) == [-b / (3 * a)],
     "recta horizontal: x₂ = −b/a − 2x₁ es distinto de x₁ salvo si x₁ = −b/(3a), es decir, f″(x₁) = 0 (punto de inflexión estacionario)")
# Contraejemplo del punto de inflexión estacionario: y = x³ con y = 0: f′(0) = 0, x₁ = 0 = −b/(3a) y no hay otro punto común
_cubo = sp.Poly(x**3, x)                         # a = 1, b = 0: x₂ = −b/a − 2x₁ con x₁ = 0
V.ok(sp.diff(x**3, x).subs(x, 0) == 0 and sp.diff(x**3, x, 2).subs(x, 0) == 0
     and -_cubo.coeff_monomial(x**2) / _cubo.coeff_monomial(x**3) - 2 * 0 == 0
     and sp.roots(_cubo) == {0: 3},
     "contraejemplo: x³ = 0 tiene la triple raíz 0 (f′(0) = f″(0) = 0, x₂ = x₁ = 0): la horizontal y = 0 no vuelve a cortar la gráfica")
# Contraejemplo de la hipótesis «dos raíces reales»: x³ = 1 tiene una sola abscisa común real, 1 ≠ 0 = −b/a, y las otras dos son complejas
_P1 = sp.Poly(x**3 - 1, x)
rr1 = _P1.nroots(n=30)
reales1 = [r_ for r_ in rr1 if abs(sp.im(r_)) < 1e-12]
V.ok(len(reales1) == 1 and abs(complex(reales1[0]) - 1) < 1e-12 and abs(sum(complex(r_) for r_ in rr1)) < 1e-12
     and abs(complex(reales1[0]) + _P1.coeff_monomial(x**2) / _P1.coeff_monomial(x**3)) > 0.5,
     "contraejemplo: y = x³ con y = 1 solo corta en x = 1 (≠ 0 = −b/a); las tres raíces de x³ − 1 = 0, dos complejas, suman 0: la suma exige contar todas")
# B2014-3: y = X³ − 9X² + 15X, máximo local 7 en X = 1; vuelve a valer 7 en X = 9 − 2 = 7, extremo del intervalo 1 ≤ X ≤ 7
XX = sp.Symbol("X")
yX = XX**3 - 9 * XX**2 + 15 * XX
V.ok(clave_de("B2014-3")[:3] == ["X^3 - 9X^2 + 15X", "7", "1"] and sp.diff(yX, XX).subs(XX, 1) == 0 and yX.subs(XX, 1) == 7
     and sp.expand(yX - 7) == sp.expand((XX - 1)**2 * (XX - 7)) and 9 - 2 * 1 == 7
     and r"0 \le x \le \log_2 7" in probs["B2014-3"]["enunciado"],
     "B2014-3: la cúbica en X toca y = 7 en X = 1 (máximo local) y vuelve a valer 7 en X = 9 − 2 = 7 (clave: máximo local 7 en X = 1; intervalo 1 ≤ X ≤ 7)")
# B2015-3: tangente al eje x en x = 3, x³ − 4x² + ax + b: tercera raíz 4 − 6 = −2 (clave −2 o 3)
a3, b3 = sp.symbols("a_3 b_3")
sol15 = sp.solve([(x**3 - 4 * x**2 + a3 * x + b3).subs(x, 3), sp.diff(x**3 - 4 * x**2 + a3 * x + b3, x).subs(x, 3)], [a3, b3])
V.ok(sol15 == {a3: -3, b3: 18} and sp.expand((x - 3)**2 * (x + 2)) == x**3 - 4 * x**2 - 3 * x + 18 and 4 - 2 * 3 == -2
     and clave_de("B2015-3")[:3] == ["-3", "18", "-2 or 3"],
     "B2015-3: raíz doble 3 y suma 4: la tercera raíz es 4 − 6 = −2 (clave: a = −3, b = 18; puntos comunes con el eje x: −2 o 3)")
# B2023-2: f = x³/3 − 2x² + 3x − 4/3 = (x − 1)²(x − 4)/3: f(1) = f′(1) = 0 y la tercera raíz es 6 − 2 = 4 (clave 1 | 4)
f23 = x**3 / 3 - 2 * x**2 + 3 * x - sp.Rational(4, 3)
V.ok(f23.subs(x, 1) == 0 and sp.diff(f23, x).subs(x, 1) == 0 and -sp.Rational(-2, 1) / sp.Rational(1, 3) - 2 * 1 == 4
     and sp.expand(f23 - (x - 1)**2 * (x - 4) / 3) == 0 and clave_de("B2023-2")[:2] == ["1", "4"],
     "B2023-2: raíz doble 1 y suma de raíces −b/a = 6: la tercera es 6 − 2 = 4 (clave: (x − 1)²(x − 4)/3)")
# B2006-3: C: y = 2x³ (b = 0); la tangente en t que pasa por P(p, 2p³): p + 2t = 0, t = −p/2, pendiente 6t² = 3p²/2 (clave)
pm, tm = sp.symbols("p t", real=True)
tang_t = 6 * tm**2 * (x - tm) + 2 * tm**3
V.ok(sp.expand(tang_t.subs(x, pm) - 2 * pm**3 + 2 * (tm - pm)**2 * (2 * tm + pm)) == 0
     and sp.solve(pm + 2 * tm, tm) == [-pm / 2] and sp.simplify(6 * (-pm / 2)**2 - sp.Rational(3, 2) * pm**2) == 0
     and clave_de("B2006-3")[0] == r"\dfrac{3}{2}p^2",
     "B2006-3: raíces p, t, t de 2x³ − (recta) con b = 0: p + 2t = 0, t = −p/2 y pendiente 6t² = 3p²/2 (clave)")
# B2024-2 (3): f₋₁ = x³ − 2x² − 2x + 1 = (x + 1)(x² − 3x + 1), α + β = 3; sin término en x², la tercera raíz de bx³ − cx + 1 es −3
f24 = x**3 - 2 * x**2 - 2 * x + 1
b4, c4 = sp.Rational(1, 3), sp.Rational(8, 3)
V.ok(f24.subs(x, -1) == 0 and sp.expand(f24 - (x + 1) * (x**2 - 3 * x + 1)) == 0 and 2 - (-1) == 3
     and sp.Poly(b4 * x**3 - c4 * x + 1, x).coeff_monomial(x**2) == 0 and 0 - 3 == -3
     and (b4 * (-3)**3 - c4 * (-3) + 1) == 0 and clave_de("B2024-2")[-2:] == [r"\dfrac{1}{3}", r"\dfrac{8}{3}"],
     "B2024-2 (3): las raíces de f₋₁ suman 2 y α + β = 3; sin término en x², la tercera raíz de bx³ − cx + 1 es −3 (clave: b = 1/3, c = 8/3)")


# ---------------------------------------------------------------------------------------------
# Cuándo no sirve
# ---------------------------------------------------------------------------------------------
rp = sp.solve(x**3 - 3 * x - x**2, x)
V.ok(sp.expand(x**3 - 3 * x - x**2) == x**3 - x**2 - 3 * x and len(rp) == 3 and all(r.is_real for r in rp)
     and sp.simplify(sum(rp) - 1) == 0 and sp.Poly(g, x).coeff_monomial(x**2) == 0,
     "cuándo no sirve: x³ − 3x = x² da x³ − x² − 3x = 0, con tres raíces reales de suma 1 y no 0 = −b/a")
rq = sp.solve(x**3 - 3 * x - 2 * x, x)
V.ok(sorted(rq, key=float) == [-sp.sqrt(5), 0, sp.sqrt(5)] and sp.simplify(sum(rq)) == 0
     and sp.expand(x * (x**2 - 5)) == x**3 - 5 * x,
     "cuándo no sirve: x³ − 3x = 2x tiene la raíz 0 y las otras dos, ±√5, suman 0 pero solo salen de x² − 5 = 0")
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f in texto for f in ("$x^3 - 3x = x^2$ da $x^3 - x^2 - 3x = 0$", "$x^3 - 3x = 2x$", "$\\pm\\sqrt{5}$",
                              "$x^2 - 5 = 0$", "$x^3 - 3x + 2 = (x - 1)^2(x + 2)$",
                              "$-(b - p)/a$", "$x_2 = -b/a - 2x_1$", "$2x_1 + x_2 = -b/a$",
                              "raíz al menos doble de $f(x) - k$")),
     "el texto de «Cuándo sirve» y «Cuándo no sirve» usa exactamente los ejemplos comprobados")

# La realidad de x₃ se justifica una sola vez (en el renglón del cociente) y el caso del punto de inflexión estacionario
# y la sentencia sobre B2024-2 están donde corresponde (ítem de la recta horizontal y primer ítem)
_dem = texto.split(r"\begin{Demostracion}")[1].split(r"\end{Demostracion}")[0]
_items = texto.split(r"\begin{CuandoSirve}")[1].split(r"\end{CuandoSirve}")[0].split(r"\item")
V.ok(_dem.count("$x_3$ real") == 1 and _dem.count("$x_3$ es real") == 0
     and "punto de inflexión estacionario" in _items[3] and r"\VerProblema{B2024-2}" in _items[1]
     and r"\VerProblema{B2024-2}" not in _items[3],
     "texto: x₃ real se justifica una vez; el punto de inflexión estacionario va en el ítem horizontal y B2024-2, en el primero")

# ---------------------------------------------------------------------------------------------
# Figura (figuras/herramienta.tex): f = x³/4 − x²/2 − x + 9/2, recta y = x/4 + 3
# ---------------------------------------------------------------------------------------------
Fg = sp.Rational(1, 4) * x**3 - sp.Rational(1, 2) * x**2 - x + sp.Rational(9, 2)
Lg = x / 4 + 3
V.ok(sp.expand(Fg - Lg - sp.Rational(1, 4) * (x + 2) * (x - 1) * (x - 3)) == 0,
     "figura: f − l = (x + 2)(x − 1)(x − 3)/4; abscisas −2, 1 y 3")
pts = [(-2, sp.Rational(5, 2)), (1, sp.Rational(13, 4)), (3, sp.Rational(15, 4))]
V.ok(all(Fg.subs(x, u) == v == Lg.subs(x, u) for u, v in pts),
     "figura: (−2, 2.5), (1, 3.25) y (3, 3.75) están en la curva y en la recta (coordenadas del .tex)")
V.ok((r"$y = \frac{1}{4}x^3 - \frac{1}{2}x^2 - x + \frac{9}{2}$" in texto) and (r"$y = \frac{1}{4}x + 3$" in texto),
     "pie de la figura: da la ecuación de la cúbica (x³/4 − x²/2 − x + 9/2) y de la recta (x/4 + 3) de figuras/herramienta.tex")
V.ok(-2 + 1 + 3 == 2 == -sp.Poly(Fg, x).coeff_monomial(x**2) / sp.Poly(Fg, x).coeff_monomial(x**3),
     "pie de la figura: x₁ + x₂ + x₃ = 2 = −b/a")
V.ok(-3.2 < Fg.subs(x, -2.9) and Fg.subs(x, 3.8) < 7.6 and 0 < Lg.subs(x, -2.8) and Lg.subs(x, 3.9) < 7.6
     and Fg.subs(x, 0) == sp.Rational(9, 2),
     "figura: la curva (x de −2.9 a 3.8) y la recta caben en la ventana x ∈ [−3, 4.2], y ∈ [−3.2, 7.6]")

V.fin()
