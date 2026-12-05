"""Verificación de MEXT 2018 · Sección 2 (B2018-2).

Comprueba, con SymPy y con integrales numéricas independientes:
  1. la Solución: F(x) = (x - a)^2 + (x^2 - b)^2 - r^2, tangencia = raíz doble, F = (x - t)^2 (x - u)^2,
     u = -t, a = 0, b = t^2 + 1/2, r^2 = t^2 + 1/4 y el recíproco; el área S = 5/12 - pi/8 con su arco inferior;
  2. la clave oficial, el enunciado fiel y la resolución ciega;
  3. la Discusión (circunferencia osculatriz, raíces dobles que agotan el grado, método directo con la
     fórmula de 1/6 y el segmento circular, el caso y = x^2 + x) y la Trampa;
  4. las coordenadas de las dos figuras y las citas a B2015-3, B2009-2 y B2014-2;
  5. las tres prácticas con sus soluciones y que ninguna respuesta coincide con la clave de un oficial.

Uso:  python contenido/oficiales/B2018-2/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

CARPETA = Path(__file__).resolve().parent
V = Item(__file__)
R = sp.Rational
PI = sp.pi
x, t, u, a, b, r, p, q, m, n = V.simbolos("x t u a b r p q m n")
tp = sp.Symbol("tp", positive=True)


def cubre(cond, msg, *fragmentos, archivo="solucion"):
    """V.ok con los renglones que cubre (fragmentos literales de `archivo`.tex)."""
    return V.ok(cond, msg, en=[(archivo, f) for f in fragmentos])


def integral_num(f, lo, hi):
    """Integral numérica independiente (mpmath) con 30 cifras."""
    import mpmath as mp
    mp.mp.dps = 30
    g = sp.lambdify(x, f, "mpmath")
    return mp.quad(g, [mp.mpf(sp.N(lo, 40)), mp.mpf(sp.N(hi, 40))])


def prim_arco(rr):
    """Primitiva de sqrt(rr^2 - x^2): (x sqrt(rr^2 - x^2) + rr^2 asin(x/rr)) / 2."""
    return (x * sp.sqrt(rr**2 - x**2) + rr**2 * sp.asin(x / rr)) / 2


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
F = (x - a)**2 + (x**2 - b)**2 - r**2
F_exp = x**4 + (1 - 2 * b) * x**2 - 2 * a * x + a**2 + b**2 - r**2
X_, Y_ = sp.symbols("X_ Y_", real=True)
G_circ = (X_ - a)**2 + (Y_ - b)**2 - r**2

# Parte (1) · F, su desarrollo y su derivada
cubre(sp.expand(G_circ.subs({X_: x, Y_: x**2}) - F) == 0
      and sp.expand(F - F_exp) == 0
      and sp.Poly(F_exp, x).degree() == 4 and sp.Poly(F_exp, x).LC() == 1,
      "(1): F(x) = G(x, x²) con G = (X - a)² + (Y - b)² - r²; F es mónico de grado 4",
      "El punto $(x, x^2)$ de la parábola está en la circunferencia")
dF = sp.diff(F, x)
punto_esc = (t - a) * 1 + (t**2 - b) * 2 * t
cubre(sp.expand(dF - (2 * (x - a) + 4 * x * (x**2 - b))) == 0
      and sp.expand(dF.subs(x, t) - 2 * punto_esc) == 0,
      "(1): F'(x) = 2(x - a) + 4x(x² - b) y F'(t) = 2[(t - a)·1 + (t² - b)·2t] = 2 CP·(1, 2t)",
      "Sea $\\mathrm{P}(t, t^2)$ un punto de la circunferencia")
# Tangencia ⇔ F(t) = F'(t) = 0 ⇔ (x - t)² divide a F: el resto de F entre (x - t)² es F(t) + F'(t)(x - t)
resto = sp.rem(sp.Poly(F_exp, x), sp.Poly((x - t)**2, x))
resto_esperado = sp.Poly(F.subs(x, t) + dF.subs(x, t) * (x - t), x)
# Radio perpendicular a la tangente de la parábola ⇔ F'(t) = 0, comprobado en la circunferencia final (t = 4/5)
tt_ = R(4, 5)
Cx, Cy = 0, tt_**2 + R(1, 2)
pend_circ = -(tt_ - Cx) / (tt_**2 - Cy)             # pendiente de la tangente a la circunferencia en P
cubre(sp.expand(resto.as_expr() - resto_esperado.as_expr()) == 0
      and sp.simplify(pend_circ - 2 * tt_) == 0,
      "(1): rem(F, (x - t)²) = F(t) + F'(t)(x - t): F(t) = F'(t) = 0 ⇔ (x - t)² | F; en la circunferencia final la tangente en P tiene pendiente 2t (t = 4/5)",
      "Así, $F(t) = F'(t) = 0$ equivale a que $\\mathrm{P}$ esté en la circunferencia")
# Dos raíces dobles distintas agotan el grado: el sistema G(t) = G'(t) = G(u) = G'(u) = 0, con G mónico de grado 4
c3, c2, c1, c0 = sp.symbols("c3 c2 c1 c0")
Gen = x**4 + c3 * x**3 + c2 * x**2 + c1 * x + c0
sist = [Gen.subs(x, t), sp.diff(Gen, x).subs(x, t), Gen.subs(x, u), sp.diff(Gen, x).subs(x, u)]
sol4 = sp.solve(sist, [c3, c2, c1, c0], dict=True)
P_tu = (x - t)**2 * (x - u)**2
jac = sp.Matrix(sist).jacobian([c3, c2, c1, c0])
det_jac = sp.factor(jac.det())
cubre(len(sol4) == 1 and sp.expand(Gen.subs(sol4[0]) - P_tu) == 0
      and sp.simplify(det_jac / (t - u)**4) != 0 and det_jac.subs(u, t) == 0,
      "(1): el sistema G(t) = G'(t) = G(u) = G'(u) = 0 de un mónico de grado 4 tiene determinante no nulo si t ≠ u (se anula con u = t) y su única solución es (x - t)²(x - u)²",
      "Sean $t$ y $u \\neq t$ las abscisas de los dos contactos")
coef = sp.Poly(sp.expand(P_tu), x)
cubre(sp.simplify(coef.coeff_monomial(x**3) + 2 * (t + u)) == 0
      and sp.solve(sp.Eq(coef.coeff_monomial(x**3), sp.Poly(F_exp, x).coeff_monomial(x**3)), u) == [-t]
      and sp.expand(P_tu.subs(u, -t) - (x**4 - 2 * t**2 * x**2 + t**4)) == 0
      and sp.expand(P_tu.subs(u, -t) - (x**2 - t**2)**2) == 0,
      "(1): (x - t)²(x - u)² = (x² - (t + u)x + tu)² con coeficiente de x³ igual a -2(t + u); F no tiene término cúbico ⇒ u = -t; F = (x² - t²)² = x⁴ - 2t²x² + t⁴",
      "\\Ini{(x - t)^2(x - u)^2}",
      "\\Sig{= x^4 - 2(t + u)\\,x^3 + \\cdots}",
      "$F$ no tiene término en $x^3$",
      "F(x) = (x^2 - t^2)^2 = x^4 - 2t^2x^2 + t^4")
sol_abr = sp.solve([sp.Poly(F_exp - (x**2 - t**2)**2, x).coeff_monomial(x**k) for k in (1, 2, 0)], [a, b, r**2], dict=True)
a_sol = sol_abr[0][a]
b_sol = sol_abr[0][b]
r2_sol = sol_abr[0][r**2]
cubre(sp.Poly(F_exp - (x**2 - t**2)**2, x).coeff_monomial(x) == -2 * a
      and sp.Poly(F_exp - (x**2 - t**2)**2, x).coeff_monomial(x**2) == 1 - 2 * b + 2 * t**2
      and sp.expand(sp.Poly(F_exp - (x**2 - t**2)**2, x).coeff_monomial(1) - (a**2 + b**2 - r**2 - t**4)) == 0
      and len(sol_abr) == 1,
      "(1): comparación de coeficientes de x, x² y x⁰: -2a = 0, 1 - 2b = -2t², a² + b² - r² = t⁴ (solución única)",
      "Comparando con $F(x) = x^4 + (1 - 2b)")
cubre(a_sol == 0 and sp.simplify(b_sol - (t**2 + R(1, 2))) == 0,
      "(1): a = 0, b = t² + 1/2", "se despejan $a$ y $b$")
cubre(sp.simplify(r2_sol - (t**2 + R(1, 4))) == 0
      and sp.expand((t**2 + R(1, 2))**2 - t**4 - (t**2 + R(1, 4))) == 0
      and sp.expand((t**2 + R(1, 2))**2 - (t**4 + t**2 + R(1, 4))) == 0,
      "(1): r² = b² - t⁴ = (t² + 1/2)² - t⁴ = t² + 1/4",
      "r^2 = b^2 - t^4 = \\left(t^2 + \\dfrac{1}{2}\\right)^2 - t^4")
cubre(sp.sqrt(t**2 + R(1, 4)).is_positive is True
      and sp.simplify(sp.sqrt(t**2 + R(1, 4))**2 - r2_sol) == 0,
      "(1): r = √(t² + 1/4) > 0", "raíz positiva")
# Recíproco: con a = 0, b = t² + 1/2, r² = t² + 1/4 resulta F = (x² - t²)² ≥ 0 (distancia² a C menos r²)
F_final = F.subs({a: 0, b: t**2 + R(1, 2), r: sp.sqrt(t**2 + R(1, 4))})
dist2_menos_r2 = x**2 + (x**2 - (t**2 + R(1, 2)))**2 - (t**2 + R(1, 4))
cubre(sp.expand(F_final - (x**2 - t**2)**2) == 0 and sp.expand(dist2_menos_r2 - F_final) == 0
      and sp.factor(F_final) == (x - t)**2 * (x + t)**2
      and sp.solve(sp.Eq((x**2 - tp**2)**2, 0), x) in ([-tp, tp], [tp, -tp])
      and all((z**2 - t_**2)**2 >= 0 for z in (R(-3), R(-1, 2), 0, R(7, 5)) for t_ in (R(1, 2), R(4, 5))),
      "(1): con esos valores F(x) = (x - t)²(x + t)² = |CX|² - r² ≥ 0: raíces dobles en ±t (distintas si t ≠ 0)",
      "Recíprocamente, con esos valores $F(x) = (x^2 - t^2)^2$")

# Clave oficial
V.clave([sp.Integer(0), t**2 + R(1, 2), sp.sqrt(t**2 + R(1, 4)), R(5, 12) - PI / 8])

# Parte (2)
t2 = R(1, 2)
b2 = t2**2 + R(1, 2)
r2_2 = t2**2 + R(1, 4)
rad2 = sp.sqrt(r2_2)
cubre(b2 == R(3, 4) and r2_2 == R(1, 2) and rad2 == sp.sqrt(2) / 2
      and all(sp.simplify((sg * t2)**2 + (t2**2 - b2)**2 - r2_2) == 0 for sg in (1, -1))   # (±1/2, 1/4) en la circunferencia
      and t2**2 == R(1, 4),                                                                 # y en la parábola
      "(2): t = 1/2 ⇒ a = 0, b = 3/4, r² = 1/2, r = √2/2; los contactos (±1/2, 1/4) están en la parábola y en la circunferencia",
      "Con $t = \\dfrac{1}{2}$, el resultado de (1) da")
F2 = sp.expand(F_final.subs(t, t2))
cubre(sp.expand(F2 - (x**2 - R(1, 4))**2) == 0
      and set(sp.solve(sp.Eq(F2, 0), x)) == {R(1, 2), -R(1, 2)}
      and all(F2.subs(x, z) > 0 for z in (0, R(1, 3), R(-2, 5), 1, -2)),
      "(2): F(x) = (x² - 1/4)² ≥ 0, con ceros solo en x = ±1/2",
      "\\M{F(x) = \\left(x^2 - \\dfrac{1}{4}\\right)^2 \\ge 0}")
# Arco inferior: y = 3/4 - sqrt(1/2 - x²); los puntos de la circunferencia con y ≤ 1/4 tienen |x| ≤ 1/2
arco = R(3, 4) - sp.sqrt(R(1, 2) - x**2)
sup = R(3, 4) + sp.sqrt(R(1, 2) - x**2)
puntos_bajos = [(z, arco.subs(x, z)) for z in (R(-1, 2), R(-2, 5), R(-1, 5), 0, R(1, 3), R(1, 2))]
puntos_altos_cortos = [z for z in (R(-7, 10), R(-3, 5), R(3, 5), R(7, 10)) if arco.subs(x, z) > R(1, 4)]
cubre(sp.simplify(R(1, 2) - (R(1, 4) - R(3, 4))**2 - R(1, 4)) == 0
      and arco.subs(x, R(1, 2)) == R(1, 4)
      and all(yy <= R(1, 4) for _, yy in puntos_bajos)
      and len(puntos_altos_cortos) == 4
      and all(sp.simplify(zz**2 + (yy - R(3, 4))**2 - R(1, 2)) == 0 for zz, yy in puntos_bajos),
      "(2): y = 1/4 en la circunferencia da x² = 1/2 - (1/4 - 3/4)² = 1/4; el arco y = 3/4 - √(1/2 - x²) tiene y ≤ 1/4 solo si |x| ≤ 1/2",
      "Los puntos de la circunferencia con $y \\le \\dfrac{1}{4}$")
# Valor intermedio: d(x) = arco - x² no se anula en (-1/2, 1/2) y d(0) > 0
d_x = arco - x**2
cero_d = [s_ for s_ in sp.solve(sp.Eq(F2, 0), x)]      # un cero de d es un punto común: F(x) = 0
cubre(set(cero_d) == {R(1, 2), -R(1, 2)}
      and sp.simplify(d_x.subs(x, 0) - (R(3, 4) - sp.sqrt(2) / 2)) == 0
      and d_x.subs(x, 0) > 0 and R(9, 16) > R(1, 2)
      and all(d_x.subs(x, z) > 0 for z in (R(-9, 20), R(-1, 4), R(1, 10), R(2, 5), R(49, 100)))
      and sp.simplify(sp.expand(x**2 + (x**2 - R(3, 4))**2 - R(1, 2)) - F2) == 0,
      "(2): d(x) = arco - x² sin ceros en (-1/2, 1/2) (un cero daría F = 0) y d(0) = 3/4 - √2/2 > 0 ⇔ 9/16 > 1/2",
      "En $-\\frac{1}{2} < x < \\frac{1}{2}$ la diferencia entre el arco")
# Integrales: S = ∫ (arco - x²) dx entre -1/2 y 1/2
S_def = sp.Integral(d_x, (x, -R(1, 2), R(1, 2)))
S_num = integral_num(d_x, -R(1, 2), R(1, 2))
S_exact = R(5, 12) - PI / 8
cubre(abs(S_num - sp.N(S_exact, 30)) < 1e-20 and d_x.subs(x, 0) > 0,
      "(2): S = ∫_{-1/2}^{1/2} (3/4 - √(1/2 - x²) - x²) dx = 5/12 - π/8 ≈ 0.02397 (integral numérica independiente a 20 cifras)",
      "La región acotada está entre la parábola (abajo) y el arco (arriba)")
Ipol = sp.integrate(R(3, 4) - x**2, (x, -R(1, 2), R(1, 2)))
cubre(Ipol == R(2, 3) and 2 * (R(3, 8) - R(1, 24)) == R(2, 3),
      "(2): ∫_{-1/2}^{1/2} (3/4 - x²) dx = [3x/4 - x³/3] = 2(3/8 - 1/24) = 2/3",
      "Parte polinómica:")
# Parte circular: sector de ángulo π/2 y radio² 1/2 más dos triángulos de catetos 1/2 y 1/2
rr_c = sp.sqrt(R(1, 2))
prim = prim_arco(rr_c)
dif_prim = sp.simplify(sp.diff(prim, x) - sp.sqrt(R(1, 2) - x**2))
val_circ = sp.simplify(prim.subs(x, R(1, 2)) - prim.subs(x, -R(1, 2)))
sector = R(1, 2) * R(1, 2) * (PI / 2)
triangulos = 2 * R(1, 2) * R(1, 2) * R(1, 2)
ang = sp.asin(R(1, 2) / rr_c)
cubre(dif_prim == 0 and sp.simplify(val_circ - (PI / 8 + R(1, 4))) == 0
      and sector == PI / 8 and triangulos == R(1, 4) and ang == PI / 4
      and sp.simplify(sp.Rational(1, 2) * (2 * ang)) == PI / 4 and abs(integral_num(sp.sqrt(R(1, 2) - x**2), -R(1, 2), R(1, 2)) - sp.N(PI / 8 + R(1, 4), 30)) < 1e-20
      and sp.simplify(R(1, 2) * ang + R(1, 2) * sp.sqrt(R(1, 2) - R(1, 4)) - PI / 8 - R(1, 4)) == 0
      and sp.simplify(rr_c**2 * ang + R(1, 2) * sp.sqrt(rr_c**2 - R(1, 4)) - (PI / 8 + R(1, 4))) == 0,
      "(2): la integral de √(1/2 - x²) en [-1/2, 1/2] = sector (π/8) + 2 triángulos (1/4) = π/8 + 1/4; coincide con r² arcsin(u/r) + u√(r² - u²) y con la integral numérica",
      "La parte circular es el área bajo $y = \\sqrt{\\frac{1}{2} - x^2}$",
      "\\int_{-1/2}^{1/2} \\sqrt{\\dfrac{1}{2} - x^2}\\,dx = \\dfrac{\\pi}{8} + \\dfrac{1}{4}")
cubre(sp.simplify(R(2, 3) - (PI / 8 + R(1, 4)) - S_exact) == 0 and R(2, 3) - R(1, 4) == R(5, 12),
      "(2): S = 2/3 - (π/8 + 1/4) = 5/12 - π/8",
      "\\Ini{S}{= \\dfrac{2}{3} - \\left(\\dfrac{\\pi}{8} + \\dfrac{1}{4}\\right)}")
I_cuerda = sp.integrate(R(1, 4) - x**2, (x, -R(1, 2), R(1, 2)))
cubre(I_cuerda == R(1, 6) and 0 < float(S_exact) < float(R(1, 6)) and abs(float(S_exact) - 0.024) < 5e-4,
      "(2): S ≈ 0.024 > 0 y S < 1/6 = ∫ (1/4 - x²) dx, el área entre la parábola y la cuerda y = 1/4",
      "Comprobación: $S \\approx 0.024$ es positiva")

# Respuesta impresa y claves de puntos
V.ok(R(20) / 4 == 5 and V.fila["puntos"] in ("20", "20.0") and V.fila["casillas"] in ("4", "4.0"),
     "nota de la Respuesta: 4 casillas de 5 puntos suman los 20 puntos del problema (clave oficial)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Apartado 1: familia de circunferencias; t → 0
F_t0 = sp.expand(F_exp.subs({a: 0, b: R(1, 2), r: R(1, 2)}))
curv = sp.simplify(sp.Abs(sp.diff(x**2, x, 2)) / (1 + sp.diff(x**2, x)**2)**R(3, 2))
cubre(F_t0 == x**4 and sp.expand(F_final.subs(t, 0)) == x**4 and sp.simplify(1 / curv.subs(x, 0)) == R(1, 2),
      "Discusión: con a = 0 y b = r = 1/2, F(x) = x⁴ (raíz cuádruple); el radio de curvatura de y = x² en x = 0 es 1/2",
      "Con $a = 0$ y $b = r = \\dfrac{1}{2}$")
cubre(sp.expand(x**2 + (x**2 - R(1, 2))**2 - R(1, 4) - x**4) == 0
      and sp.expand(sp.expand((0)**2 + (x**2 - R(1, 2))**2 + x**2 - R(1, 4))).subs(x, 0) == 0
      and sp.simplify(b_sol.subs(t, 0) - R(1, 2)) == 0 and sp.simplify(sp.sqrt(r2_sol.subs(t, 0)) - R(1, 2)) == 0,
      "Discusión: la circunferencia x² + (y - 1/2)² = 1/4 es el límite t → 0 de la familia (b → 1/2, r → 1/2)",
      "La circunferencia $x^2 + \\left(y - \\dfrac{1}{2}\\right)^2 = \\dfrac{1}{4}$ es la osculatriz")
# Texto del apartado: b - t² = 1/2 y r² = t² + 1/4 con catetos t y 1/2
V.ok(sp.simplify(b_sol - t**2) == R(1, 2) and sp.simplify(t**2 + R(1, 2)**2 - r2_sol) == 0,
     "Discusión: b - t² = 1/2 y r² = t² + (1/2)² (Pitágoras con catetos t y 1/2)")

# Apartado 2: dos factores al producto
g2, g1, g0 = sp.symbols("g2 g1 g0")
Gq = g2 * x**2 + g1 * x + g0
Fprod = sp.expand((x - t)**2 * Gq)
cubre(sp.Poly(Fprod, x).degree() == 4
      and sp.Poly(sp.expand((x - t)**2 * (x**2 + g1 * x + g0)), x).LC() == 1,
      "Discusión: si (x - t)² divide a F (grado 4), el cociente G tiene grado 2 (y coeficiente principal 1)",
      "Como $(x - t)^2$ divide a $F$: $F(x) = (x - t)^2\\,G(x)$")
Gu = x**2 + g1 * x + g0
Fu = sp.expand((x - t)**2 * Gu)
cond_u = [Fu.subs(x, u), sp.diff(Fu, x).subs(x, u)]
sol_g = sp.solve(cond_u, [g1, g0], dict=True)
cubre(len(sol_g) == 1 and sp.expand(Gu.subs(sol_g[0]) - (x - u)**2) == 0
      and sp.expand(sp.diff(Fu, x).subs(x, u) - (2 * (u - t) * Gu.subs(x, u) + (u - t)**2 * sp.diff(Gu, x).subs(x, u))) == 0,
      "Discusión: F(u) = F'(u) = 0 y (u - t)² ≠ 0 dan G(u) = G'(u) = 0, luego G = (x - u)²",
      "Como $(x - u)^2$ divide a $F$ y $(x - t)^2$ no se anula en $x = u \\neq t$")
cubre(sp.Poly(sp.expand((x - t)**2 * (x - u)**2), x).degree() == 4 and 4 - (2 + 2) == 0
      and sp.Poly(sp.expand((x - t)**2 * (x - u)**2), x).LC() == sp.Poly(F_exp, x).LC() == 1,
      "Discusión: F = (x - t)²(x - u)² H y 4 = 2 + 2 + deg H ⇒ H constante igual al coeficiente principal, 1",
      "$F(x) = (x - t)^2(x - u)^2H(x)$ y los grados dan")
# Un solo contacto: F = (x - t)²(x² + 2tx + s); centros sobre la normal en (t, t²)
Fq = sp.expand((x - t)**2 * (x**2 + 2 * t * x + q))
sol_q = sp.solve([sp.Poly(F_exp - Fq, x).coeff_monomial(x**k) for k in (3, 2, 1, 0)], [a, b, r**2], dict=True)
normal_ok = False
if sol_q:
    aq, bq = sol_q[0][a], sol_q[0][b]
    normal_ok = sp.simplify(aq + 2 * t * bq - (t + 2 * t**3)) == 0
V.ok(sp.Poly(sp.expand((x - t)**2 * (x**2 + p * x + q)), x).coeff_monomial(x**3) == p - 2 * t
     and sp.solve(sp.Eq(p - 2 * t, 0), p) == [2 * t] and normal_ok and len(sol_q) == 1,
     "Discusión: con un solo contacto F = (x - t)²(x² + 2tx + s) (sin término cúbico) y el centro (a, b) cumple a + 2tb = t + 2t³, la normal en (t, t²)")

# Método directo
b_normal = t**2 + (-1 / (2 * t)) * (0 - t)
cubre(sp.simplify(b_normal - (t**2 + R(1, 2))) == 0
      and sp.simplify(-1 / (2 * t) * 2 * t) == -1
      and sp.simplify(sp.Poly(F_exp.subs(a, 0), x).coeff_monomial(x)) == 0,
      "Método directo: pendiente de la normal -1/(2t) (producto con 2t = -1), corta el eje y en t² + 1/2; con a = 0, F no tiene término en x",
      "La normal en $\\mathrm{P}$ tiene pendiente $-\\dfrac{1}{2t}$",
      "Los contactos son $\\mathrm{P}(t, t^2)$ y $\\mathrm{Q}(-t, t^2)$ y el centro")
CP2 = t**2 + (t**2 - (t**2 + R(1, 2)))**2
cubre(sp.simplify(CP2 - (t**2 + R(1, 4))) == 0,
      "Método directo: r² = CP² = t² + (t² - b)² = t² + 1/4",
      "\\M{r^2 = \\mathrm{CP}^2")
p_, q_ = -R(1, 2), R(1, 2)
cubre(I_cuerda == R(1, 6) and R(1, 6) * (q_ - p_)**3 == R(1, 6)
      and sp.integrate(sp.Abs(x**2 - R(1, 4)), (x, -R(1, 2), R(1, 2))) == R(1, 6),
      "Método directo: fórmula de 1/6, (1/6)(q - p)³ con q - p = 1, vale 1/6 y coincide con ∫ (1/4 - x²) dx",
      "El área entre la parábola y la cuerda $y = \\dfrac{1}{4}$")
dist_cuerda = R(3, 4) - R(1, 4)
cos_mitad = dist_cuerda / rad2
theta = 2 * sp.acos(cos_mitad)
cubre(dist_cuerda == R(1, 2) and sp.simplify(cos_mitad - sp.sqrt(2) / 2) == 0 and sp.simplify(theta - PI / 2) == 0,
      "Método directo: distancia del centro a la cuerda 1/2, r = √2/2, cos(θ/2) = √2/2 ⇒ θ = π/2",
      "La distancia del centro a la cuerda es")
segmento = r2_2 / 2 * (theta - sp.sin(theta))
cubre(sp.simplify(segmento - (PI / 8 - R(1, 4))) == 0 and sp.simplify(R(1, 4) * (PI / 2 - 1) - (PI / 8 - R(1, 4))) == 0,
      "Método directo: segmento circular = (r²/2)(θ - sin θ) = (1/4)(π/2 - 1) = π/8 - 1/4",
      "\\text{segmento}")
# El segmento circular es el área de la zona de la circunferencia bajo la cuerda: integral numérica independiente
seg_num = integral_num(R(1, 4) - arco, -R(1, 2), R(1, 2))
cubre(abs(seg_num - sp.N(PI / 8 - R(1, 4), 30)) < 1e-20
      and sp.simplify(R(1, 6) - (PI / 8 - R(1, 4)) - S_exact) == 0
      and 0 < float(PI / 8 - R(1, 4)) < float(R(1, 6)),
      "Método directo: S = 1/6 - (π/8 - 1/4) = 5/12 - π/8; el segmento (≈ 0.1427) cabe en 1/6 y coincide con ∫ (1/4 - arco) dx",
      "\\M{S = \\dfrac{1}{6} - \\left(\\dfrac{\\pi}{8} - \\dfrac{1}{4}\\right)")
# Método general: con y = x² + x el centro no está en el eje y (a = -1/2)
Fc = sp.expand((x - a)**2 + (x**2 + x - b)**2 - r**2)
Fcuad = sp.expand((x**2 + p * x + q)**2)
sol_c = sp.solve([sp.Poly(Fc - Fcuad, x).coeff_monomial(x**k) for k in (3, 2, 1, 0)], [p, q, a, b], dict=True)
V.ok(len(sol_c) >= 1 and all(s_[a] == -R(1, 2) for s_ in sol_c) and all(s_[p] == 1 for s_ in sol_c),
     "Método general: para y = x² + x (eje x = -1/2), dos contactos obligan a a = -1/2 ≠ 0: el atajo con a = 0 no vale, la comparación de coeficientes sí")

# =============================================================================================
# 3. Trampa
# =============================================================================================
b_mal = t**2 - R(1, 2)
b_bien = t**2 + R(1, 2)
CP_bien = sp.Matrix([t, t**2 - b_bien])
CP_mal = sp.Matrix([t, t**2 - b_mal])
tang = sp.Matrix([1, 2 * t])
V.ok(sp.simplify(t**2 - t * (1 / (2 * t)) - b_mal) == 0 and sp.simplify(t**2 + (t**2 - b_mal)**2 - (t**2 + R(1, 4))) == 0
     and sp.simplify(CP_bien.dot(tang)) == 0 and sp.simplify(CP_mal.dot(tang) - 2 * t) == 0
     and sp.simplify(2 * t * (1 / (2 * t))) == 1
     and (R(1, 2) - R(1, 2)) + b_mal.subs(t, R(1, 2)) == -R(1, 4)                          # t = 1/2: b = -1/4
     and (R(1, 2) - R(1, 4)) == R(1, 4) and 2 * R(1, 2) == 1 and 1 / (2 * R(1, 2)) == 1   # pendiente de la tangente y de la «perpendicular»: ambas 1
     and R(1, 4) + 1 * (0 - R(1, 2)) == -R(1, 4),                                          # la tangente y = x - 1/4 pasa por el centro erróneo (0, -1/4)
     "Trampa: pendiente 1/(2t) da b = t² - 1/2 con r² igual; CP·(1, 2t) = 0 para b = t² + 1/2 y = 2t ≠ 0 para el valor erróneo; producto de pendientes +1, no -1; en t = 1/2 la «perpendicular» es la propia tangente y = x - 1/4")

# =============================================================================================
# 4. Enunciado fiel, figuras y citas
# =============================================================================================
V.enunciado_difiere("el CSV conserva las etiquetas (1) y (2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (CARPETA / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 4 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 4,
     "enunciado y traducción: 4 casillas ① a ④ en el orden de la clave (a, b, r, S)")


def numeros(archivo):
    return [float(s_) for s_ in re.findall(r"-?\d+\.\d+|-?\d+", (CARPETA / "figuras" / archivo).read_text(encoding="utf-8"))]


fig1 = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
t_f = R(4, 5)
b_f = t_f**2 + R(1, 2)
r_f = sp.sqrt(t_f**2 + R(1, 4))
esc1 = 15
V.ok(b_f == R(114, 100) and sp.simplify(r_f**2 - R(89, 100)) == 0 and abs(float(r_f) - 0.9434) < 1e-4
     and abs(float(r_f) * esc1 - 14.151) < 5e-4
     and "axis cs:0.8,0.64" in fig1 and "axis cs:-0.8,0.64" in fig1 and "axis cs:0,1.14" in fig1 and "radius=14.151mm" in fig1
     and "x=15mm, y=15mm" in fig1 and "xmin=-1.3, xmax=1.3, ymin=-0.2, ymax=2.25" in fig1,
     "figura solucion: t = 0.8, P(0.8, 0.64), Q(-0.8, 0.64), C(0, 1.14), r = √0.89 = 0.9434 (14.151 mm a 15 mm/unidad)")
V.ok(float(b_f - r_f) >= -0.2 and float(b_f + r_f) <= 2.25 and float(-r_f) >= -1.3 and float(r_f) <= 1.3
     and 1.18**2 <= 2.25 and (1.3 + 1.3) * esc1 <= 41.9,
     "figura solucion: la circunferencia, los puntos y la parábola caben en la ventana [-1.3, 1.3] × [-0.2, 2.25]; ancho 39 mm ≤ 41.9 mm (lateral)")
# la circunferencia dibujada toca a la parábola en P y Q: pendiente de su tangente = 2t
V.ok(t_f**2 - b_f == -R(1, 2) and t_f * 1 + (t_f**2 - b_f) * 2 * t_f == 0 and 2 * t_f == R(8, 5),
     "figura solucion: CP = (0.8, -0.5) es perpendicular a la tangente (1, 1.6) de la parábola en P")
fig2 = (CARPETA / "figuras" / "region.tex").read_text(encoding="utf-8")
esc2 = 30
V.ok("circle[radius=21.213mm]" in fig2 and abs(float(rad2) * esc2 - 21.213) < 5e-4
     and "axis cs:0,0.75" in fig2 and "axis cs:0.5,0.25" in fig2 and "axis cs:-0.5,0.25" in fig2
     and "0.75 - sqrt(0.5 - x^2)" in fig2 and "x=30mm, y=30mm" in fig2
     and "xmin=-1.1, xmax=1.1, ymin=-0.2, ymax=1.6" in fig2,
     "figura region: C(0, 3/4), r = √2/2 = 0.70711 (21.213 mm a 30 mm/unidad), contactos (±1/2, 1/4), arco 0.75 - √(0.5 - x²)")
V.ok(float(R(3, 4) + rad2) <= 1.6 and float(R(3, 4) - rad2) >= -0.2 and float(rad2) <= 1.1
     and (1.1 + 1.1) * esc2 <= 87.9 and 1.0**2 <= 1.6,
     "figura region: circunferencia (y de 0.043 a 1.457) y parábola (hasta y = 1) caben en [-1.1, 1.1] × [-0.2, 1.6]; ancho 66 mm ≤ 87.9 mm (centrada)")
guia_y = R(3, 40)      # 0.075, punto de la línea guía del rótulo S, en x = 0.25
V.ok(float(R(1, 4)**2) < float(guia_y) < float(arco.subs(x, R(1, 4))) and "axis cs:0.25,0.075" in fig2
     and arco.subs(x, R(1, 2)) == R(1, 4) and 1.07 > float(sp.sqrt(R(112, 100))) and "axis cs:-1.07,1.12" in fig2,
     "figura region: el extremo de la línea guía de S (0.25, 0.075) cae entre la parábola (0.0625) y el arco (0.0886); el rótulo y = x² queda fuera de la rama izquierda (en y = 1.12 la parábola está en x = -1.058)")

# Citas: B2015-3 (cúbica tangente al eje x en x = 3 = raíz doble), B2009-2 (circunferencia sobre la normal), B2014-2 (segmentos circulares)
PROBS = {r_["id"]: r_ for r_ in comun.leer_csv(CARPETA.parents[2] / "datos" / "problemas.csv")}
f15 = x**3 - 4 * x**2 + (-3) * x + 18
V.ok("-3 | 18" in PROBS["B2015-3"]["clave"] and f15.subs(x, 3) == 0 and sp.diff(f15, x).subs(x, 3) == 0
     and sp.factor(f15) == (x - 3)**2 * (x + 2),
     "cita B2015-3: su cúbica es tangente al eje x en x = 3, es decir, f(3) = f'(3) = 0 (raíz doble), como la lectura de tangencia de la Solución")
k_ = sp.Symbol("k_", positive=True)
sol_k = sp.solve(sp.Eq((6 - 2 * k_ - 2)**2 + (k_ - 2)**2, k_**2), k_)
V.ok(all(abs(float(s_) - float(v_)) < 1e-9 for s_, v_ in zip(sorted(sol_k), sorted([(5 - sp.sqrt(5)) / 2, (5 + sp.sqrt(5)) / 2])))
     and "\\dfrac{5-\\sqrt{5}}{2}" in PROBS["B2009-2"]["clave"].replace(" ", "")
     and sp.simplify(sp.diff(x**2 / 2, x).subs(x, 2) - 2) == 0,
     "cita B2009-2: el centro (6 - 2k, k) está en la normal x + 2y = 6 por P(2, 2) de y = x²/2 y su distancia a P es k (la clave sale de |CP| = k)")
lente = PI / 8 + R(1, 2) * (PI / 3 - sp.sin(PI / 3))
clave_14 = L.a_sympy(PROBS["B2014-2"]["clave"].split(" | ")[2], {})
V.ok(sp.simplify(lente - clave_14) == 0,
     "cita B2014-2: el área de su lente es un semidisco más un segmento circular (r²/2)(θ - sin θ), como en el método directo")

# =============================================================================================
# 5. Prácticas
# =============================================================================================
# Gemela: y = 2x²; (1) a = 0, b = 2t² + 1/4, r = √(t² + 1/16); (2) t = √3/4: b = 5/8, r = 1/2, S = 3√3/16 - π/12
F2x = (x - a)**2 + (2 * x**2 - b)**2 - r**2
F2e = 4 * x**4 + (1 - 4 * b) * x**2 - 2 * a * x + a**2 + b**2 - r**2
P2 = 4 * (x - t)**2 * (x - u)**2
coef2 = sp.Poly(sp.expand(P2), x)
cubre(sp.expand(F2x - F2e) == 0 and sp.Poly(F2e, x).LC() == 4,
      "gemela: F(x) = (x - a)² + (2x² - b)² - r² = 4x⁴ + (1 - 4b)x² - 2ax + a² + b² - r²",
      "\\Ini[(1)]{F(x)}", archivo="respuestas")
cubre(coef2.coeff_monomial(x**3) == -8 * (t + u)
      and sp.expand(P2.subs(u, -t) - (4 * x**4 - 8 * t**2 * x**2 + 4 * t**4)) == 0
      and sp.expand(P2.subs(u, -t) - 4 * (x**2 - t**2)**2) == 0,
      "gemela: 4(x - t)²(x - u)² tiene coeficiente de x³ igual a -8(t + u); sin término cúbico, u = -t y F = 4(x² - t²)²",
      "Con dos contactos, de abscisas $t$ y $u \\neq t$, $F(x) = 4(x - t)^2", archivo="respuestas")
sol2 = sp.solve([sp.Poly(F2e - 4 * (x**2 - t**2)**2, x).coeff_monomial(x**k) for k in (1, 2, 0)], [a, b, r**2], dict=True)
b2g = sol2[0][b]
r2g = sol2[0][r**2]
cubre(sp.Poly(F2e - 4 * (x**2 - t**2)**2, x).coeff_monomial(x) == -2 * a
      and sp.Poly(F2e - 4 * (x**2 - t**2)**2, x).coeff_monomial(x**2) == 1 - 4 * b + 8 * t**2
      and sp.expand(sp.Poly(F2e - 4 * (x**2 - t**2)**2, x).coeff_monomial(1) - (a**2 + b**2 - r**2 - 4 * t**4)) == 0
      and len(sol2) == 1,
      "gemela: coeficientes de x, x², x⁰: -2a = 0, 1 - 4b = -8t², a² + b² - r² = 4t⁴",
      "\\M{-2a = 0},\\qquad \\M{1 - 4b = -8t^2}", archivo="respuestas")
cubre(sol2[0][a] == 0 and sp.simplify(b2g - (2 * t**2 + R(1, 4))) == 0,
      "gemela: a = 0, b = 2t² + 1/4", "se despejan $a$ y $b$", archivo="respuestas")
cubre(sp.simplify(r2g - (t**2 + R(1, 16))) == 0
      and sp.expand((2 * t**2 + R(1, 4))**2 - 4 * t**4 - (t**2 + R(1, 16))) == 0
      and sp.expand((2 * t**2 + R(1, 4))**2 - (4 * t**4 + t**2 + R(1, 16))) == 0,
      "gemela: r² = b² - 4t⁴ = (2t² + 1/4)² - 4t⁴ = t² + 1/16",
      "\\M{r^2 = b^2 - 4t^4", archivo="respuestas")
cubre(sp.sqrt(t**2 + R(1, 16)).is_positive is True,
      "gemela: r = √(t² + 1/16) > 0", "\\M{r = \\sqrt{t^2 + \\dfrac{1}{16}}}", archivo="respuestas")
# Clave de la gemela y valores numéricos
tg = sp.sqrt(3) / 4
bg = (2 * t**2 + R(1, 4)).subs(t, tg)
rg2 = (t**2 + R(1, 16)).subs(t, tg)
cubre(tg**2 == R(3, 16) and bg == R(5, 8) and rg2 == R(1, 4) and sp.sqrt(rg2) == R(1, 2)
      and 2 * tg**2 == R(3, 8),
      "gemela (2): t = √3/4 ⇒ t² = 3/16, b = 5/8, r² = 1/4, r = 1/2; (√3/4, 3/8) está en y = 2x²",
      "(2) Con $t = \\dfrac{\\sqrt{3}}{4}$ se tiene", archivo="respuestas")
arco_g = R(5, 8) - sp.sqrt(R(1, 4) - x**2)
cubre(sp.simplify(R(1, 4) - (R(3, 8) - R(5, 8))**2 - R(3, 16)) == 0
      and sp.simplify(arco_g.subs(x, tg) - R(3, 8)) == 0 and sp.simplify(arco_g.subs(x, -tg) - R(3, 8)) == 0,
      "gemela (2): el arco inferior y = 5/8 - √(1/4 - x²) pasa por los contactos (±√3/4, 3/8); y = 3/8 da x² = 1/4 - (3/8 - 5/8)² = 3/16",
      "El arco inferior es $y = \\dfrac{5}{8}", archivo="respuestas")
dg_x = arco_g - 2 * x**2
cubre(dg_x.subs(x, 0) == R(1, 8) and all(dg_x.subs(x, z) > 0 for z in (R(-3, 10), R(-1, 5), R(1, 10), R(2, 5))),
      "gemela (2): en x = 0 el arco queda 1/8 sobre la parábola; d(x) > 0 en una muestra del intervalo",
      "En $x = 0$: \\M{\\dfrac{5}{8}", archivo="respuestas")
Sg_exact = 3 * sp.sqrt(3) / 16 - PI / 12
Sg_num = integral_num(dg_x, -tg, tg)
cubre(abs(Sg_num - sp.N(Sg_exact, 30)) < 1e-20,
      "gemela (2): S = ∫ (5/8 - √(1/4 - x²) - 2x²) dx entre ±√3/4 = 3√3/16 - π/12 ≈ 0.06296 (integral numérica independiente)",
      "\\M{S = \\int_{-\\sqrt{3}/4}^{\\sqrt{3}/4}", archivo="respuestas")
poli_g = sp.integrate(R(5, 8) - 2 * x**2, (x, -tg, tg))
cubre(sp.simplify(poli_g - sp.sqrt(3) / 4) == 0 and sp.simplify(tg**3 - 3 * sp.sqrt(3) / 64) == 0
      and sp.simplify(2 * (5 * sp.sqrt(3) / 32 - sp.sqrt(3) / 32) - sp.sqrt(3) / 4) == 0,
      "gemela (2): parte polinómica = 2(5√3/32 - √3/32) = √3/4",
      "\\Ini[Parte polinómica:]", archivo="respuestas")
ang_g = sp.asin(tg / R(1, 2))
cubre(ang_g == PI / 3 and sp.simplify(R(1, 2) * R(1, 4) * (2 * ang_g) - PI / 12) == 0
      and sp.sqrt(R(1, 4) - R(3, 16)) == R(1, 4)
      and sp.simplify(2 * R(1, 2) * tg * R(1, 4) - sp.sqrt(3) / 16) == 0
      and sp.simplify(R(1, 4) * ang_g + tg * sp.sqrt(R(1, 4) - tg**2) - (PI / 12 + sp.sqrt(3) / 16)) == 0
      and abs(integral_num(sp.sqrt(R(1, 4) - x**2), -tg, tg) - sp.N(PI / 12 + sp.sqrt(3) / 16, 30)) < 1e-20,
      "gemela (2): ángulo π/3 con el eje y (sen = √3/2), sector 2π/3 de área π/12, triángulos √3/16; la integral de √(1/4 - x²) vale π/12 + √3/16",
      "Parte circular: los radios a los contactos", "Los dos triángulos tienen catetos", archivo="respuestas")
cubre(sp.simplify(sp.sqrt(3) / 4 - (PI / 12 + sp.sqrt(3) / 16) - Sg_exact) == 0 and R(1, 4) - R(1, 16) == R(3, 16),
      "gemela (2): S = √3/4 - (π/12 + √3/16) = 3√3/16 - π/12",
      "\\Ini{S}{= \\dfrac{\\sqrt{3}}{4} - \\left(\\dfrac{\\pi}{12}", archivo="respuestas")
# «Si se obtuvo» de la gemela: b = 2t² + 1/2 es el valor de la parábola y = x²; la normal en (t, 2t²) tiene pendiente -1/(4t)
pend_n = -1 / (4 * t)
V.ok(sp.simplify(2 * t**2 + pend_n * (0 - t) - (2 * t**2 + R(1, 4))) == 0 and sp.simplify(pend_n * (2 * 2 * t) + 1) == 0,
     "gemela, «Si se obtuvo»: la normal en (t, 2t²) tiene pendiente -1/(4t) y corta el eje y a 1/4 sobre el contacto (no a 1/2)")
# Variación: circunferencia con contactos en (±t, t²) tangente a y = 1
b_v = t**2 + R(1, 2)
r_v = sp.sqrt(t**2 + R(1, 4))
rtp = sp.sqrt(tp**2 + R(1, 4))
cubre(sp.simplify(rtp - R(1, 2) - tp**2 / (rtp + R(1, 2))) == 0 and (rtp + R(1, 2)).is_positive is True
      and sp.simplify((tp**2 + R(1, 2) + rtp) - 1 - (tp**2 + tp**2 / (rtp + R(1, 2)))) == 0
      and all((b_v + r_v - 1).subs(t, z) > 0 for z in (R(1, 100), R(1, 2), 1, 5)),
      "variación: b + r > 1/2 + 1/2 = 1 para todo t > 0, luego 1 - b = r es imposible",
      "Para $t > 0$: \\M{b + r", archivo="respuestas")
cubre(all(abs(b_v.subs(t, z) - 1) == r_v.subs(t, z) for z in [sp.sqrt(2)])
      and sp.simplify(b_v.subs(t, sp.sqrt(2)) - r_v.subs(t, sp.sqrt(2)) - 1) == 0,
      "variación: tangente a la recta horizontal y = 1 ⇔ |b - 1| = r (distancia de (0, b) a y = 1)",
      "Es tangente a la recta horizontal", archivo="respuestas")
cubre(sp.simplify(b_v - 1 - (t**2 - R(1, 2))) == 0 and sp.simplify(r_v - sp.sqrt(t**2 + R(1, 4))) == 0,
      "variación: b - 1 = r equivale a t² - 1/2 = √(t² + 1/4) (b = t² + 1/2)",
      "Luego $b - 1 = r$:", archivo="respuestas")
cubre(sp.expand((t**2 - R(1, 2))**2 - (t**2 + R(1, 4))) == t**4 - 2 * t**2
      and sp.factor(t**4 - 2 * t**2) == t**2 * (t**2 - 2)
      and sp.expand((t**2 - R(1, 2))**2 - (t**4 - t**2 + R(1, 4))) == 0,
      "variación: (t² - 1/2)² = t⁴ - t² + 1/4 = t² + 1/4 ⇔ t⁴ - 2t² = 0 ⇔ t²(t² - 2) = 0",
      "Elevando al cuadrado (con", archivo="respuestas")
cubre(set(sp.solve(sp.Eq(t**4 - 2 * t**2, 0), t)) == {0, sp.sqrt(2), -sp.sqrt(2)}
      and (sp.sqrt(2)**2 - R(1, 2)) == R(3, 2) and sp.sqrt(sp.sqrt(2)**2 + R(1, 4)) == R(3, 2)
      and (0**2 - R(1, 2)) != sp.sqrt(R(1, 4)),
      "variación: t = √2 cumple t² - 1/2 = 3/2 = r sin elevar; t = 0 no cumple la ecuación original (-1/2 ≠ 1/2): solución extraña",
      "Como $t > 0$ (contactos distintos)", "Comprobación: \\M{t^2 - \\dfrac{1}{2} = \\dfrac{3}{2} = r}", archivo="respuestas")
cubre(b_v.subs(t, sp.sqrt(2)) == R(5, 2) and r_v.subs(t, sp.sqrt(2)) == R(3, 2)
      and sp.sqrt(2)**2 == 2,
      "variación: t² = 2 ⇒ b = 5/2, r = 3/2",
      "\\M{b = 2 + \\dfrac{1}{2} = \\dfrac{5}{2}", archivo="respuestas")
cubre(b_v.subs(t, tp) == tp**2 + R(1, 2) and r_v.subs(t, tp) == sp.sqrt(tp**2 + R(1, 4))
      and sp.simplify(F_final.subs(t, sp.sqrt(2)) - (x**2 - 2)**2) == 0,
      "variación: el resultado de (1) para t = √2 da a = 0, b = 5/2, r = 3/2 con F = (x² - 2)²",
      "Por el inciso (1), la circunferencia con contactos", archivo="respuestas")
V.ok(R(5, 2) - R(3, 2) == 1 and (2 == sp.sqrt(2)**2) and sp.simplify((sp.sqrt(2))**2 + (2 - R(5, 2))**2 - R(9, 4)) == 0,
     "variación: el punto más bajo de la circunferencia está en y = 5/2 - 3/2 = 1 y (±√2, 2) está en la circunferencia y en la parábola")
V.ok(sp.sqrt(2)**2 - R(1, 2) >= 0 and sp.sqrt(sp.sqrt(2)**2 + R(1, 4)) > 0,
     "variación: se cumple la condición t² - 1/2 ≥ 0 de la raíz positiva en t² = 2 y los contactos son distintos")
# «Si se obtuvo» de la variación: t = 0 es solución de la ecuación elevada pero no de la original
V.ok(sp.Eq(0**4 - 2 * 0**2, 0) == True and (0 - R(1, 2)) != sp.sqrt(R(1, 4)),
     "variación, «Si se obtuvo»: t = 0 anula t⁴ - 2t² pero (0 - 1/2) = -1/2 ≠ 1/2 = r, y sería un solo contacto")
# Transferencia
f_t = x**4 - 4 * x**3 + 2 * x**2
Ft = f_t - (m * x + n)
cubre(sp.expand(Ft - (x**4 - 4 * x**3 + 2 * x**2 - m * x - n)) == 0,
      "transferencia: F(x) = f(x) - (mx + n) = x⁴ - 4x³ + 2x² - mx - n",
      "(1) \\M{F(x) = f(x) - (mx + n)", archivo="respuestas")
cuad = sp.expand((x**2 + p * x + q)**2)
cc = sp.Poly(cuad, x)
cubre(sp.expand(cuad - (x**4 + 2 * p * x**3 + (p**2 + 2 * q) * x**2 + 2 * p * q * x + q**2)) == 0
      and sp.expand((x - t)**2 * (x - u)**2 - ((x**2 - (t + u) * x + t * u))**2) == 0,
      "transferencia: ((x - t)(x - u))² = (x² + px + q)² con p = -(t + u), q = tu, desarrollado",
      "Con dos contactos distintos, de abscisas $t$ y $u$",
      "\\Ini{F(x)}{= (x^2 + px + q)^2}", archivo="respuestas")
Ft_p = sp.Poly(Ft, x)
cubre(Ft_p.coeff_monomial(x**3) == -4 and Ft_p.coeff_monomial(x**2) == 2 and Ft_p.LC() == 1
      and cc.coeff_monomial(x**3) == 2 * p and cc.coeff_monomial(x**2) == p**2 + 2 * q,
      "transferencia: F tiene coeficientes -4 (x³) y 2 (x²); (x² + px + q)² tiene 2p y p² + 2q: 2p = -4, p² + 2q = 2",
      "\\M{2p = -4}", archivo="respuestas")
sol_t = sp.solve([sp.Eq(2 * p, -4), sp.Eq(p**2 + 2 * q, 2)], [p, q], dict=True)
cubre(sol_t == [{p: -2, q: -1}] and (2 - 4) / 2 == -1,
      "transferencia: p = -2, q = (2 - 4)/2 = -1", "\\M{p = -2},\\qquad \\M{q =", archivo="respuestas")
cubre(2 * (-2) * (-1) == 4 and (-1)**2 == 1,
      "transferencia: 2pq = 4 y q² = 1 con p = -2, q = -1",
      "\\M{-m = 2pq = 4}", archivo="respuestas")
sol_mn = sp.solve([sp.Poly(sp.expand(f_t - (m * x + n) - (x**2 - 2 * x - 1)**2), x).coeff_monomial(x**k) for k in (3, 2, 1, 0)], [m, n], dict=True)
cubre(sol_mn == [{m: -4, n: -1}] and sp.expand(f_t - (-4 * x - 1) - (x**2 - 2 * x - 1)**2) == 0,
      "transferencia: m = -4, n = -1 (única) y f(x) + 4x + 1 = (x² - 2x - 1)²",
      "\\M{m = -4},\\qquad \\M{n = -1}", archivo="respuestas")
raices_t = sp.solve(x**2 - 2 * x - 1, x)
cubre(set(raices_t) == {1 + sp.sqrt(2), 1 - sp.sqrt(2)} and 4 + 4 > 0
      and sum(raices_t) == 2 and sp.expand(raices_t[0] * raices_t[1]) == -1
      and all(sp.simplify(sp.diff(f_t - (-4 * x - 1), x).subs(x, z)) == 0 and sp.simplify((f_t - (-4 * x - 1)).subs(x, z)) == 0 for z in raices_t),
      "transferencia: los contactos son x = 1 ± √2 (t + u = 2, tu = -1); allí f - ℓ y su derivada se anulan",
      "Los contactos son las raíces de", archivo="respuestas")
cubre(all((f_t - (-4 * x - 1)).subs(x, z) >= 0 for z in (-3, -1, 0, R(1, 2), 1, 2, 3, 5))
      and sp.expand(f_t - (-4 * x - 1) - (x**2 - 2 * x - 1)**2) == 0,
      "transferencia: f(x) + 4x + 1 = (x² - 2x - 1)² ≥ 0: la curva queda sobre la recta",
      "(2) $F(x) = (x^2 - 2x - 1)^2 \\ge 0$", archivo="respuestas")
uu = sp.Symbol("uu", real=True)
cubre(sp.expand((x**2 - 2 * x - 1).subs(x, uu + 1) - (uu**2 - 2)) == 0
      and sp.expand((uu**2 - 2)**2 - (uu**4 - 4 * uu**2 + 4)) == 0
      and sp.simplify((1 + sp.sqrt(2)) - 1 - sp.sqrt(2)) == 0,
      "transferencia: con w = x - 1, x² - 2x - 1 = w² - 2 y (w² - 2)² = w⁴ - 4w² + 4; límites ±√2",
      "Con $w = x - 1$:", archivo="respuestas")
St = sp.integrate((uu**2 - 2)**2, (uu, -sp.sqrt(2), sp.sqrt(2)))
St_x = sp.integrate((x**2 - 2 * x - 1)**2, (x, 1 - sp.sqrt(2), 1 + sp.sqrt(2)))
cubre(sp.simplify(St - 64 * sp.sqrt(2) / 15) == 0 and sp.simplify(St_x - 64 * sp.sqrt(2) / 15) == 0
      and abs(integral_num((x**2 - 2 * x - 1)**2, 1 - sp.sqrt(2), 1 + sp.sqrt(2)) - sp.N(64 * sp.sqrt(2) / 15, 30)) < 1e-20,
      "transferencia: S = ∫ (x² - 2x - 1)² dx entre 1 ± √2 = 64√2/15 ≈ 6.034 (exacta y numérica)",
      "\\Ini{S}{= 2\\left[\\dfrac{w^5}{5}", archivo="respuestas")
V.ok(sp.simplify(2 * (4 * sp.sqrt(2) / 5 - 8 * sp.sqrt(2) / 3 + 4 * sp.sqrt(2)) - 64 * sp.sqrt(2) / 15) == 0
     and sp.sqrt(2)**5 == 4 * sp.sqrt(2) and sp.sqrt(2)**3 == 2 * sp.sqrt(2) and (12 - 40 + 60) == 32
     and sp.simplify(sp.integrate(uu**4 - 4 * uu**2 + 4, (uu, 0, sp.sqrt(2))) * 2 - 64 * sp.sqrt(2) / 15) == 0,
     "transferencia: S = 2(4√2/5 - 8√2/3 + 4√2) = 2√2 (12 - 40 + 60)/15 = 64√2/15")
V.ok(sp.simplify(St / 2 - 32 * sp.sqrt(2) / 15) == 0,
     "transferencia, «Si se obtuvo»: la mitad de S, ∫₀^√2, vale 32√2/15")
# Ninguna respuesta de las prácticas coincide con la clave de un oficial (claves de un solo valor, comparación numérica)
claves_un_valor = []
for id_, fila_ in PROBS.items():
    if id_ == "B2018-2":
        continue
    partes = [p_.strip() for p_ in fila_["clave"].split(" | ")]
    if len(partes) == 1:
        claves_un_valor.append((id_, partes[0]))
valores_practicas = {"gemela": [Sg_exact], "variacion": [], "transferencia": [64 * sp.sqrt(2) / 15]}
choques = []
for nombre, vals in valores_practicas.items():
    for v_ in vals:
        for id_, c_ in claves_un_valor:
            try:
                otro = L.a_sympy(c_, {})
            except Exception:
                otro = None
            if otro is not None and abs(complex(sp.N(otro - v_, 20))) < 1e-12:
                choques.append((nombre, id_))
V.ok(not choques, "prácticas: ninguna respuesta compuesta (3√3/16 - π/12, 64√2/15) coincide con la clave de un solo valor de otro oficial")
V.ok(sp.simplify(Sg_exact - S_exact) != 0 and sp.simplify(bg - R(3, 4)) != 0 and sp.simplify(sp.sqrt(rg2) - sp.sqrt(2) / 2) != 0,
     "prácticas: la gemela (b = 5/8, r = 1/2, S = 3√3/16 - π/12) no repite los valores del oficial en t = 1/2 (b = 3/4, r = √2/2, S = 5/12 - π/8)")

# =============================================================================================
# 6. Práctica combinada (CAL.TANGEN + CAL.AREA): tangentes por A(1, -3) a y = x² y área de la región
# =============================================================================================
fc = x**2
tc = sp.expand(sp.diff(fc, x).subs(x, t) * (x - t) + fc.subs(x, t))
V.confirmar("respuestas:combinada", "y", tc)
cubre(sp.diff(fc, x) == 2 * x and sp.simplify(sp.expand(2 * t * (x - t) + t**2) - (2 * t * x - t**2)) == 0,
      "combinada (1): la tangente a y = x² en x = t es y = 2t(x - t) + t² = 2tx - t²",
      "\\Ini[Tangente en el punto de abscisa $t$:]{y}", archivo="respuestas:combinada")
ec_t = sp.expand(tc.subs(x, 1) + 3)   # valor de la tangente en x = 1 menos (-3): se anula cuando pasa por A
cubre(sp.expand(ec_t + (t**2 - 2 * t - 3)) == 0 and sp.expand(t**2 - 2 * t - 3 - (t + 1) * (t - 3)) == 0
      and set(sp.solve(sp.Eq(tc.subs(x, 1), -3), t)) == {-1, 3}
      and (4 + 12) == 16 and 16 > 0 and -3 < 1**2,
      "combinada (1): pasar por A(1, -3) da -3 = 2t - t², es decir, t² - 2t - 3 = (t + 1)(t - 3) = 0 con t = -1 o 3; discriminante 4 + 12 = 16 > 0 y A queda bajo la parábola",
      "Pasa por $\\mathrm{A}(1, -3)$ si", "\\M{t^2 - 2t - 3 = (t + 1)(t - 3) = 0}",
      "Hay exactamente dos tangentes", archivo="respuestas:combinada")
V.ok(sp.discriminant(t**2 - 2 * t - 3, t) == 16 and sp.simplify(x**2 - (-2 * x - 1) - (x + 1)**2) == 0
     and sp.expand(x**2 - (2 * t * x - t**2) - (x - t)**2) == 0,
     "combinada (1): ninguna recta vertical es tangente (corta la parábola una sola vez), luego las tangentes por A son exactamente las dos con t = -1 y t = 3")
l1c, l2c = tc.subs(t, -1), tc.subs(t, 3)
cubre(sp.expand(l1c - (-2 * x - 1)) == 0 and sp.expand(l2c - (6 * x - 9)) == 0
      and fc.subs(x, -1) == 1 and l1c.subs(x, -1) == 1 and fc.subs(x, 3) == 9 and l2c.subs(x, 3) == 9
      and sp.diff(fc, x).subs(x, -1) == -2 and sp.diff(fc, x).subs(x, 3) == 6,
      "combinada (1): t = -1 da y = -2x - 1 con contacto (-1, 1); t = 3 da y = 6x - 9 con contacto (3, 9)",
      "Con $t = -1$:", "Con $t = 3$:", archivo="respuestas:combinada")
cubre(l1c.subs(x, 1) == -3 and l2c.subs(x, 1) == -3 and -2 * 1 - 1 == -3 and 6 * 1 - 9 == -3,
      "combinada (1), comprobación: ambas tangentes pasan por A(1, -3)",
      "Comprobación en $x = 1$:", archivo="respuestas:combinada")
# (2) región
xc = sp.solve(sp.Eq(l1c, l2c), x)
cubre(xc == [1] and l1c.subs(x, 1) == -3 and sp.solve(sp.Eq(-2 * x - 1, 6 * x - 9), x) == [1],
      "combinada (2): las tangentes se cortan en x = 1 (punto A)",
      "(2) Las tangentes se cortan donde", archivo="respuestas:combinada")
cubre(sp.expand(fc - tc - (x - t)**2) == 0 and all((x - t)**2 >= 0 for x in (-3, 0, 2, 5) for t in (-1, 3)),
      "combinada (2): x² - (2tx - t²) = (x - t)² ≥ 0, la parábola queda sobre sus tangentes",
      "Para la tangente en $t$:", archivo="respuestas:combinada")
cubre(l1c.subs(x, 0) > l2c.subs(x, 0) and l2c.subs(x, 2) > l1c.subs(x, 2) and l1c.subs(x, 0) == -1 and l2c.subs(x, 0) == -9
      and l2c.subs(x, 2) == 3 and l1c.subs(x, 2) == -5
      and all(l1c.subs(x, z) >= l2c.subs(x, z) for z in (-1, R(-1, 2), 0, R(1, 2), 1))
      and all(l2c.subs(x, z) >= l1c.subs(x, z) for z in (1, R(3, 2), 2, R(5, 2), 3)),
      "combinada (2): la tangente más alta es y = -2x - 1 en [-1, 1] y y = 6x - 9 en [1, 3]",
      "La región tiene la parábola arriba y, abajo,", archivo="respuestas:combinada")
S_c = sp.integrate(fc - l1c, (x, -1, 1)) + sp.integrate(fc - l2c, (x, 1, 3))
cubre(sp.expand(fc - l1c - (x**2 + 2 * x + 1)) == 0 and sp.expand(fc - l2c - (x**2 - 6 * x + 9)) == 0 and S_c == R(16, 3),
      "combinada (2): S = ∫_{-1}^{1} (x² + 2x + 1) dx + ∫_{1}^{3} (x² - 6x + 9) dx = 16/3",
      "\\M{S = \\int_{-1}^{1}\\bigl(x^2 + 2x + 1\\bigr)", archivo="respuestas:combinada")
cubre(sp.expand((x + 1)**2 - (x**2 + 2 * x + 1)) == 0 and sp.expand((x - 3)**2 - (x**2 - 6 * x + 9)) == 0
      and sp.integrate((x + 1)**2, (x, -1, 1)) + sp.integrate((x - 3)**2, (x, 1, 3)) == R(16, 3),
      "combinada (2): x² + 2x + 1 = (x + 1)² y x² - 6x + 9 = (x - 3)²",
      "\\Ini{S}{= \\int_{-1}^{1}(x + 1)^2", archivo="respuestas:combinada")
cubre(sp.diff((x + 1)**3 / 3, x) == (x + 1)**2 and sp.diff((x - 3)**3 / 3, x) == (x - 3)**2
      and ((1 + 1)**3 - 0) / R(3) == R(8, 3) and (0 - (1 - 3)**3) / R(3) == R(8, 3),
      "combinada (2): primitivas (x + 1)³/3 y (x - 3)³/3 y valores 8/3 en cada tramo",
      "\\Sig{= \\left[\\dfrac{(x + 1)^3}{3}\\right]", "\\Sig{= \\dfrac{2^3}{3} + \\dfrac{2^3}{3} = \\dfrac{16}{3}}", archivo="respuestas:combinada")
pp_, qq_ = sp.symbols("pp_ qq_", real=True)
cubre(sp.simplify(2 * R(1, 3) * ((qq_ - pp_) / 2)**3 - (qq_ - pp_)**3 / 12) == 0
      and sp.simplify(sp.integrate(x**2 - (2 * pp_ * x - pp_**2), (x, pp_, (pp_ + qq_) / 2))
                      + sp.integrate(x**2 - (2 * qq_ * x - qq_**2), (x, (pp_ + qq_) / 2, qq_)) - (qq_ - pp_)**3 / 12) == 0
      and sp.solve(sp.Eq(2 * pp_ * x - pp_**2, 2 * qq_ * x - qq_**2), x) == [(pp_ + qq_) / 2]
      and R(4)**3 / 12 == R(16, 3),
      "combinada (2), comprobación: para tangentes en p < q, S = (q - p)³/12 (tramos de ancho (q - p)/2, corte en (p + q)/2); con q - p = 4, 16/3",
      "Comprobación: si las tangentes tocan en", archivo="respuestas:combinada")
# integración numérica independiente y descarte de la trampa
pw = sp.lambdify(x, fc - sp.Max(l1c, l2c), "mpmath")
import mpmath as mp_
mp_.mp.dps = 30
V.ok(abs(mp_.quad(pw, [-1, 1, 3]) - mp_.mpf(16) / 3) < mp_.mpf(10)**-20,
     "combinada (2): ∫_{-1}^{3} (x² - máx(l₁, l₂)) dx = 16/3 (integral numérica independiente, con la tangente más alta en cada x)")
S_una = sp.integrate(fc - l1c, (x, -1, 3))
V.ok(S_una == R(64, 3) and S_una > S_c and l2c.subs(x, 2) > l1c.subs(x, 2),
     "combinada, «Si se obtuvo 64/3»: ∫_{-1}^{3} (x + 1)² dx = 64/3 es el área con una sola tangente; la otra queda por encima para x > 1",
     en=("respuestas:combinada", "S = \\frac{64}{3}"))
# Propiedad conservada por la gemela (ángulo central notable): y = k x², contacto en t: tan(medio ángulo central) = 2kt
kk, tt = sp.symbols("kk tt", positive=True)
Fk = (x - a)**2 + (kk * x**2 - b)**2 - r**2
solk = sp.solve([sp.Poly(sp.expand(Fk - kk**2 * (x**2 - tt**2)**2), x).coeff_monomial(x**j) for j in (1, 2, 0)], [a, b, r**2], dict=True)[0]
tan_medio = sp.simplify(tt / (solk[b] - kk * tt**2))      # cateto horizontal t sobre cateto vertical b - k t² = 1/(2k)
V.ok(solk[a] == 0 and sp.simplify(solk[b] - (kk * tt**2 + 1 / (2 * kk))) == 0 and sp.simplify(solk[r**2] - (tt**2 + 1 / (4 * kk**2))) == 0
     and sp.simplify(tan_medio - 2 * kk * tt) == 0
     and sp.simplify(tan_medio.subs({kk: 1, tt: R(1, 2)}) - 1) == 0 and sp.simplify(tan_medio.subs({kk: 2, tt: sp.sqrt(3) / 4}) - sp.sqrt(3)) == 0
     and sp.atan(1) == PI / 4 and sp.atan(sp.sqrt(3)) == PI / 3,
     "gemela conserva la propiedad: para y = kx² con contactos en (±t, kt²), tan(medio ángulo central) = 2kt; oficial (k = 1, t = 1/2): 1 → 45°; gemela (k = 2, t = √3/4): √3 → 60°, ángulos notables y sectores π/8 y π/12 con radios 1/2 y √2/2 limpios")
# la respuesta de la combinada no es la clave de ningún oficial (16/3 como valor suelto y como casilla)
def _otros_con(valor):
    res_ = []
    for id_, fila_ in PROBS.items():
        for c_ in [p_.strip() for p_ in fila_["clave"].split(" | ") if p_.strip()]:
            try:
                otro = L.a_sympy(c_, {})
                if abs(complex(sp.N(otro - valor, 20))) < 1e-12:
                    res_.append(id_)
            except Exception:
                continue
    return res_
V.ok(_otros_con(R(16, 3)) == [] and _otros_con(sp.Float(0.5)) != [],
     "combinada: el área 16/3 no es ninguna casilla de la clave de los 125 oficiales (y el control detecta valores que sí lo son)")

V.fin()
