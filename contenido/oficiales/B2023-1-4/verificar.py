"""Verificación de MEXT 2023 · Sección 1 · Pregunta 4 (B2023-1-4).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de la figura.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.

Cubre también el atajo de comprobación (punto medio en la curva), el método general que factoriza por agrupación, la
raíz triple en el punto de inflexión de la Generalización y las remisiones a otros oficiales (B2006-3, B2015-3, B2024-2,
B2017-1-4, B2010-6), cada una comprobada contra su clave oficial.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, m, n, p, q, r, h = V.simbolos("x m n p q r h")


def poly_de_raices(raices, a=1):
    return sp.expand(a * sp.prod([x - u for u in raices]))


def doble(expr, raiz):
    """raiz es raíz al menos doble del polinomio expr."""
    return sp.simplify(expr.subs(x, raiz)) == 0 and sp.simplify(sp.diff(expr, x).subs(x, raiz)) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**3 - 3 * x**2 + 1
A, B = (3, 1), (-1, -3)
V.ok(f.subs(x, A[0]) == A[1] and f.subs(x, B[0]) == B[1], "los puntos del enunciado (3, 1) y (−1, −3) están en C")
m_cuerda = sp.Rational(A[1] - B[1], A[0] - B[0])
recta = sp.expand(m_cuerda * (x - 3) + 1)
V.confirmar("solucion", "m", m_cuerda)
V.confirmar("solucion", "n", recta.coeff(x, 0))
V.ok(recta == x - 2 and recta.subs(x, -1) == -3, "la recta por A y B es y = x − 2")
inter = sp.expand(f - recta)                    # x³ − 3x² − x + 3
V.ok(sp.expand(inter - (x**3 - 3 * x**2 - m * x + (1 - n)).subs({m: 1, n: -2})) == 0,
     "x³ − 3x² + 1 = mx + n ⇔ x³ − 3x² − mx + (1 − n) = 0 (con m = 1 y n = −2 es la de la Solución)",
     en=("solucion", "Sea $l\\colon y = mx + n$"))
coef = sp.Poly(x**3 - 3 * x**2 - m * x + (1 - n), x)
V.ok(coef.coeff_monomial(x**3) == 1 and coef.coeff_monomial(x**2) == -3,
     "coeficiente principal 1 y coeficiente de x² igual a −3 para cualquier m y n")
raices = sorted(sp.roots(sp.Poly(inter, x)).keys())
V.ok(raices == [-1, 1, 3], "las raíces de la ecuación de intersección son 3, −1 y 1",
     en=("solucion", "Sus raíces son $3$, $-1$ y la abscisa $r$ buscada"))
r_sol = -sp.Rational(-3, 1) - 3 - (-1)
V.confirmar("solucion", "r", r_sol)
V.ok(r_sol == 1 and f.subs(x, r_sol) == -1 and recta.subs(x, r_sol) == -1,
     "el tercer punto es (1, −1), en C y en l", en=("solucion", "Comprobación: $m ="))
V.ok(sp.expand((x - 3) * (x + 1) * (x - 1)) == inter and sp.expand(x**2 * (x - 3) - (x - 3)) == inter
     and sp.expand((x - 3) * (x**2 - 1)) == inter,
     "x³ − 3x² − x + 3 = x²(x − 3) − (x − 3) = (x − 3)(x² − 1) = (x − 3)(x + 1)(x − 1)")
V.ok(f.subs(x, 1) == -1 and sp.Poly(inter, x).degree() == 3,
     "comprobación: la cúbica de intersección es de grado 3, sin más raíces que 3, −1 y 1",
     en=("solucion", "Comprobación: $m ="))
V.clave(["(1, -1)"])
V.ok(float(V.fila["puntos"]) == 4 and V.fila["casillas"].split(".")[0] == "1",
     "nota de la respuesta: 4 puntos a la única casilla")

# Figura de la solución (figuras/solucion.tex): ventana x ∈ [−1.8, 3.8], y ∈ [−6.2, 6.2]
V.ok(f.subs(x, -1.27) > -6.2 and f.subs(x, -1.27) < -5.5 and f.subs(x, 3.42) < 6.2 and f.subs(x, 3.42) > 5.5
     and recta.subs(x, -1.6) > -6.2 and recta.subs(x, 3.7) < 6.2,
     "figura: la curva (x de −1.27 a 3.42) y la recta (x de −1.6 a 3.7) caben en la ventana")
V.ok(f.subs(x, 3) == 1 == recta.subs(x, 3) and f.subs(x, -1) == -3 == recta.subs(x, -1)
     and f.subs(x, 1) == -1 == recta.subs(x, 1),
     "figura y pie: A(3, 1), B(−1, −3) y R(1, −1) están en la curva y en la recta (coordenadas del .tex)")
V.ok(sp.diff(f, x).subs(x, 0) == 0 and sp.diff(f, x).subs(x, 2) == 0 and f.subs(x, 0) == 1 and f.subs(x, 2) == -3,
     "figura: máximo local (0, 1) y mínimo local (2, −3): la curva dibujada es la de y = x³ − 3x² + 1")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: la tercera abscisa solo depende de las otras dos
prodg = sp.expand((x - p) * (x - q) * (x - r))
Pg = sp.Poly(prodg, x)
V.ok(sp.expand(-Pg.coeff_monomial(x**2) - (p + q + r)) == 0 and Pg.coeff_monomial(x**2) == -(p + q + r)
     and sp.solve(sp.Eq(p + q + r, 3), r) == [3 - p - q],
     "p + q + r = 3 ⇔ r = 3 − p − q (coeficiente de x² de la intersección: −3 = −(p + q + r))",
     en=("solucion", "p + q + r = 3,\\quad r = 3 - p - q"))
V.ok((3 - p - q).subs({p: 3, q: -1}) == 1, "generalización: con p = 3 y q = −1, r = 1")
V.ok(sp.simplify((3 - p - q).subs(q, p) - (3 - 2 * p)) == 0,
     "generalización: tangente en x = p (q = p): r = 3 − 2p", en=("solucion", "Si la recta es tangente en $x = p$"))
fp = sp.diff(f, x)
V.ok(fp == 3 * x**2 - 6 * x and fp.subs(x, 2) == 0 and f.subs(x, 2) == -3 and 3 - 2 * 2 == -1,
     "generalización: f′(x) = 3x² − 6x, f′(2) = 0, f(2) = −3 (tangente y = −3) y r = 3 − 4 = −1",
     en=("solucion", "Para $p = 2$"))
V.ok(sp.expand(f + 3) == x**3 - 3 * x**2 + 4 == sp.expand((x - 2)**2 * (x + 1)) and doble(f + 3, 2) and (f + 3).subs(x, -1) == 0,
     "generalización: x³ − 3x² + 4 = (x − 2)²(x + 1): raíz doble en 2 y simple en −1",
     en=("solucion", "Comprobación: $f(x) + 3 = x^3 - 3x^2 + 4"))
tang1 = sp.expand(fp.subs(x, 1) * (x - 1) + f.subs(x, 1))
V.ok(sp.solve(sp.Eq(3 * p, 3), p) == [1] and fp.subs(x, 1) == -3 and f.subs(x, 1) == -1 and tang1 == -3 * x + 2
     and sp.expand(f - tang1) == x**3 - 3 * x**2 + 3 * x - 1 == sp.expand((x - 1)**3),
     "generalización: p = q = r ⇒ 3p = 3; la tangente en x = 1 es y = −3x + 2 y x³ − 3x² + 3x − 1 = (x − 1)³")
V.ok((3 - 2 * 1) == 1 and sp.solve(sp.Eq(3 - 2 * p, p), p) == [1]
     and sp.expand(f - tang1) == sp.expand((x - 1)**3) and -sp.Rational(-3, 1) / (3 * 1) == 1 and sp.Rational(3, 3) == 1,
     "generalización: p = 1 da r = 3 − 2 = 1 (raíz triple, (x − 1)³); 1 = −b/(3a) es un tercio de la suma 3",
     en=("solucion", "Para $p = 1$, $r = 3 - 2 = 1$"))
V.ok(sp.expand(sp.diff(f, x, 2) - (6 * x - 6)) == 0 and sp.solve(sp.diff(f, x, 2), x) == [1] and f.subs(x, 1) == -1
     and sp.diff(f - tang1, x, 2).subs(x, 1) == 0,
     "R(1, −1) es el punto de inflexión de C (f″ = 6x − 6) y allí la tangente corta con raíz triple")
# «No tiene otro punto común»: la única raíz real de f − tangente es 1 (triple) y allí la tangente atraviesa la curva (signo de (x − 1)³)
V.ok(sp.roots(sp.Poly(f - tang1, x)) == {1: 3} and (f - tang1).subs(x, sp.Rational(1, 2)) < 0 < (f - tang1).subs(x, sp.Rational(3, 2)),
     "p = 1: la tangente en (1, −1) no tiene otro punto común con C, pero la atraviesa (f − tangente = (x − 1)³ cambia de signo)",
     en=("solucion", "no tiene otro punto común con la curva"))
# Hipótesis de «Lo que te llevas»: con una recta de un solo punto común real la suma de las ABSCISAS comunes no es −b/a;
# lo que suma −b/a son las tres raíces de la ecuación de intersección (con multiplicidad, complejas incluidas)
cub_c = x**3 - 1                                 # y = x³ con la recta y = 1: a = 1, b = 0
rc = sp.Poly(cub_c, x).nroots(n=30)
reales = [u for u in rc if abs(sp.im(u)) < 1e-12]
_pc = sp.Poly(cub_c, x)
V.ok(len(reales) == 1 and abs(complex(reales[0]) - 1) < 1e-12
     and abs(complex(reales[0]) + _pc.coeff_monomial(x**2) / _pc.coeff_monomial(x**3)) > 0.5
     and abs(sum(complex(u) for u in rc) + _pc.coeff_monomial(x**2) / _pc.coeff_monomial(x**3)) < 1e-12,
     "Lo que te llevas (regla 1): y = x³ con y = 1 solo tiene la abscisa común 1 ≠ 0 = −b/a; las tres raíces de x³ − 1 = 0, dos complejas, suman 0")
# Hipótesis de la regla 2: dos puntos distintos de la curva, simétricos respecto del punto de inflexión (h₀, f(h₀)) ⇒ la recta que los une pasa por él
# (cúbica general: el determinante de colinealidad se anula para todo a ≠ 0, b, c, d y t)
_t = sp.Symbol("t", positive=True)
_ag, _bg, _cg, _dg = sp.symbols("a_g b_g c_g d_g")
_fg = _ag * x**3 + _bg * x**2 + _cg * x + _dg
_h0 = -_bg / (3 * _ag)
V.ok(sp.simplify(sp.Matrix([[1, _h0 - _t, _fg.subs(x, _h0 - _t)], [1, _h0 + _t, _fg.subs(x, _h0 + _t)],
                            [1, _h0, _fg.subs(x, _h0)]]).det()) == 0
     and sp.simplify(sp.Matrix([[1, 1 - _t, f.subs(x, 1 - _t)], [1, 1 + _t, f.subs(x, 1 + _t)], [1, 1, f.subs(x, 1)]]).det()) == 0,
     "regla 2: los puntos (h₀ − t, f(h₀ − t)) y (h₀ + t, f(h₀ + t)), con h₀ = −b/(3a), y el punto de inflexión son colineales (general y para C, con h₀ = 1)")
# Regla 1: el texto trata la coincidencia de la tercera raíz con una de las dos dadas (tangencia); en C, la tangente en p = 2 da r = −1 ≠ 2
V.ok(f.subs(x, 2) == -3 and 3 - 2 * 2 == -1 != 2 and sp.expand(f + 3) == sp.expand((x - 2)**2 * (x + 1))
     and 3 - 2 * 1 == 1,
     "regla 1: si la tercera raíz coincide con una de las dos (p = 1, r = 1) la recta es tangente y no hay otro punto; con p = 2, r = −1 sí es otro",
     en=None)
# Todas las rectas: la suma de raíces es 3 (comprobación con rectas concretas)
for mm, nn in [(1, -2), (0, -3), (-3, 2), (5, 7), (sp.Rational(1, 2), 0)]:
    rr = sp.Poly(f - (mm * x + nn), x).nroots(n=15, maxsteps=500)
    V.ok(abs(sum(complex(u) for u in rr) - 3) < 1e-5, f"suma de raíces de C con la recta y = ({mm})x + ({nn}): 3")

# 2.2 La matemática detrás (Vieta con tres raíces)
al, be, ga, a_, b_, c_, d_ = V.simbolos("alpha beta gamma a b c d")
pv = sp.Poly(sp.expand(a_ * (x - al) * (x - be) * (x - ga)), x)
V.ok(sp.expand(pv.coeff_monomial(x**2) + a_ * (al + be + ga)) == 0
     and sp.expand(pv.coeff_monomial(x) - a_ * (al * be + al * ga + be * ga)) == 0
     and sp.expand(pv.coeff_monomial(1) + a_ * al * be * ga) == 0,
     "Vieta con tres raíces: α + β + γ = −b/a, αβ + αγ + βγ = c/a, αβγ = −d/a",
     en=None)
g1 = inter
V.ok(sp.expand(g1) == x**3 - 3 * x**2 - x + 3 and sp.Poly(g1, x).all_coeffs() == [1, -3, -1, 3],
     "apartado 2: con y = x − 2, la ecuación es x³ − 3x² − x + 3 = 0, de raíces 3, −1 y 1",
     en=None)
V.ok(3 + (-1) + 1 == 3 == -sp.Rational(-3, 1),
     "apartado 2: suma 3 = −(−3)/1")
V.ok(3 * (-1) + 3 * 1 + (-1) * 1 == -1 == sp.Rational(-1, 1) and 0 - 1 == -1 and sp.Poly(f, x).coeff_monomial(x) == 0,
     "apartado 2: suma de productos −1 = c/a, con c = (coeficiente de x de f) − m = 0 − 1",
     en=None)
V.ok(3 * (-1) * 1 == -3 == -sp.Rational(3, 1) and 1 - (-2) == 3 and f.subs(x, 0) == 1,
     "apartado 2: producto −3 = −d/a, con d = (término independiente de f) − n = 1 − (−2) = 3")
g2 = sp.expand(f + 3)
rr2 = sorted(sp.roots(sp.Poly(g2, x), multiple=True))
V.ok(g2 == x**3 - 3 * x**2 + 4 and rr2 == [-1, 2, 2],
     "apartado 2: con y = −3, la ecuación es x³ − 3x² + 4 = 0, de raíces 2, 2 y −1")
V.ok(2 + 2 + (-1) == 3 and 2 * 2 + 2 * (-1) + 2 * (-1) == 0 == sp.Poly(g2, x).coeff_monomial(x)
     and 2 * 2 * (-1) == -4 == -sp.Poly(g2, x).coeff_monomial(1),
     "apartado 2: con y = −3, suma 3, suma de productos 0 (≠ −1) y producto −4 (≠ −3)")

# 2.3 Atajo de comprobación (punto medio en la curva) y método general
f1 = sp.expand(f.subs(x, 1 + h))
f2 = sp.expand(f.subs(x, 1 - h))
V.ok(sp.expand(sp.diff(f, x, 2) - (6 * x - 6)) == 0 and sp.solve(sp.diff(f, x, 2), x) == [1] and f.subs(x, 1) == -1,
     "atajo: f″(x) = 6x − 6 = 0 ⇔ x = 1; f(1) = −1 (el punto de inflexión, citado en la prosa que sigue al recuadro)")
V.ok(sp.Rational(3 + (-1), 2) == 1 and sp.Rational(1 + (-3), 2) == -1 and recta.subs(x, 1) == -1,
     "atajo de comprobación: el punto medio de (3, 1) y (−1, −3) es (1, −1) y está en l: y = x − 2 da −1",
     en=("solucion", "El punto medio de $(3, 1)$"))
V.ok(f.subs(x, 1) == 1 - 3 + 1 == -1 and (1, -1) not in [A, B],
     "atajo de comprobación: f(1) = 1 − 3 + 1 = −1; (1, −1) es distinto de A y B: tres puntos comunes distintos",
     en=("solucion", "Hay a lo sumo tres puntos comunes"))
V.ok(f1 == h**3 - 3 * h - 1 and f2 == -h**3 + 3 * h - 1 and sp.expand(f1 + f2) == -2,
     "simetría: f(1 + h) = h³ − 3h − 1, f(1 − h) = −h³ + 3h − 1 y su suma es −2 = 2f(1) para todo h")
V.ok(f.subs(x, 1 + 2) + f.subs(x, 1 - 2) == -2 and (1 + 2, 1 - 2) == (3, -1),
     "simetría: los dos puntos dados corresponden a h = 2")
f_otro = (3, 1), (2, sp.Integer(-3))
V.ok(f.subs(x, 2) == -3, "contraejemplo: (2, −3) está en C")
rec2 = sp.expand(sp.Rational(1 - (-3), 3 - 2) * (x - 3) + 1)
r2 = 3 - 3 - 2
V.ok(rec2 == 4 * x - 11 and r2 == -2 and f.subs(x, r2) == -19 == rec2.subs(x, r2) and rec2.subs(x, 1) != -1
     and sp.expand(f - rec2) == sp.expand((x - 3) * (x - 2) * (x + 2)),
     "contraejemplo: por (3, 1) y (2, −3) la recta es y = 4x − 11, corta en x = −2 (punto (−2, −19)) y no pasa por (1, −1)")
V.ok(sp.Rational(3 + 2, 2) == sp.Rational(5, 2) and f.subs(x, sp.Rational(5, 2)) == sp.Rational(-17, 8)
     and sp.Rational(1 + (-3), 2) == -1 and f.subs(x, sp.Rational(5, 2)) != -1,
     "contraejemplo: el punto medio de (3, 1) y (2, −3) es (5/2, −1), que no está en C (f(5/2) = −17/8): el atajo no se aplica")
V.ok(sp.expand(x**2 * (x - 3) - (x - 3)) == inter == sp.expand((x - 3) * (x - 1) * (x + 1))
     and inter.subs(x, 3) == 0 and inter.subs(x, -1) == 0,
     "método general: x³ − 3x² − x + 3 = x²(x − 3) − (x − 3) = (x − 3)(x − 1)(x + 1); las raíces conocidas 3 y −1 lo confirman",
     en=[("solucion", "\\Ini{x^3 - 3x^2 - x + 3}{= x^2(x - 3) - (x - 3)}"),
         ("solucion", "\\Sig{= (x - 3)(x - 1)(x + 1)}")])
V.ok(sp.expand(f - (x - 2)) == inter and sp.solve(inter / ((x - 3) * (x + 1)), x) == [1] and 1 - 2 == -1,
     "método general: la raíz restante es x = 1, con y = 1 − 2 = −1", en=("solucion", "La raíz restante es"))
V.confirmar("solucion", "m", sp.Integer(1))
V.confirmar("solucion", "n", sp.Integer(-2))
V.ok(recta == x - 2 and m_cuerda == 1,
     "método general: la recta por los dos puntos es y = x − 2 (pendiente 1, pasa por (3, 1))",
     en=("solucion", "La recta por los dos puntos es $y = x - 2$"))
V.ok(sp.expand(f - (x - 2)) == x**3 - 3 * x**2 - x + 3,
     "método general: x³ − 3x² + 1 = x − 2 ⇔ x³ − 3x² − x + 3 = 0",
     en=("solucion", "x^3 - 3x^2 + 1 = x - 2 \\iff x^3 - 3x^2 - x + 3 = 0"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(-3 - (3 + (-1)) == -5 and f.subs(x, -5) == -199 and recta.subs(x, -5) == -7 and f.subs(x, 1) == recta.subs(x, 1) == -1,
     "Trampa: con la suma −3 sale r = −5, el punto (−5, −199) no está en l (da −7); con x = 1, C y l dan −1")
V.ok(-sp.Rational(-3, 1) == 3 and sp.Rational(-3, 1) != 3, "Trampa: la suma es −b/a = 3 y no b/a = −3")
V.ok(sp.Rational(-3, 1) == -3 and sp.Poly(f, x).coeff_monomial(x**2) == -3 and -sp.Poly(f, x).coeff_monomial(x**2) / 3 == 1,
     "Lo que te llevas: punto de inflexión en −b/(3a) = 1")
# Lo que te llevas (regla 2), con una cúbica general: simétrica respecto de (h0, f(h0)), h0 = −b/(3a); si x₁ + x₂ = 2h0, x₃ = h0
A_, B_, C_, D_, t_ = V.simbolos("a b c d t")
fgen = A_ * x**3 + B_ * x**2 + C_ * x + D_
h0 = -B_ / (3 * A_)
x1_, x2_ = V.simbolos("x_1 x_2")
V.ok(sp.simplify(sp.diff(fgen, x, 2).subs(x, h0)) == 0
     and sp.simplify(fgen.subs(x, h0 + t_) + fgen.subs(x, h0 - t_) - 2 * fgen.subs(x, h0)) == 0
     and sp.simplify((-B_ / A_ - x1_ - x2_).subs(x2_, 2 * h0 - x1_) - h0) == 0,
     "Lo que te llevas: la cúbica es simétrica respecto de su punto de inflexión (−b/(3a)), y si x₁ + x₂ = 2h₀ la tercera abscisa es h₀")

# Remisiones del apartado «Generalización» y del atajo, cada una contra su clave oficial
probs = {r_["id"]: r_ for r_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def clave_de(i):
    return [s.strip() for s in probs[i]["clave"].split("|")]


pm, tm = sp.symbols("p t", real=True)
V.ok(sp.expand((6 * tm**2 * (x - tm) + 2 * tm**3).subs(x, pm) - 2 * pm**3 + 2 * (tm - pm)**2 * (2 * tm + pm)) == 0
     and sp.solve(pm + 2 * tm, tm) == [-pm / 2] and sp.simplify(6 * (-pm / 2)**2 - sp.Rational(3, 2) * pm**2) == 0
     and clave_de("B2006-3")[0] == r"\dfrac{3}{2}p^2",
     "B2006-3: tangente a y = 2x³ desde P(p, 2p³): raíces p, t, t con b = 0, p + 2t = 0, t = −p/2 y pendiente 3p²/2 (clave)")
a3, b3 = sp.symbols("a_3 b_3")
sol15 = sp.solve([(x**3 - 4 * x**2 + a3 * x + b3).subs(x, 3), sp.diff(x**3 - 4 * x**2 + a3 * x + b3, x).subs(x, 3)], [a3, b3])
V.ok(sol15 == {a3: -3, b3: 18} and 4 - 2 * 3 == -2 and clave_de("B2015-3")[:3] == ["-3", "18", "-2 or 3"],
     "B2015-3: tangente al eje x en x = 3 (raíz doble) y suma 4: la tercera raíz es −2 (clave: −2 o 3)")
f24 = x**3 - 2 * x**2 - 2 * x + 1
V.ok(sp.expand(f24 - (x + 1) * (x**2 - 3 * x + 1)) == 0 and sp.Poly(sp.Rational(1, 3) * x**3 - sp.Rational(8, 3) * x + 1, x).coeff_monomial(x**2) == 0
     and clave_de("B2024-2")[-2:] == [r"\dfrac{1}{3}", r"\dfrac{8}{3}"],
     "B2024-2: cúbica sin término en x² (bx³ − cx + 1, clave b = 1/3 y c = 8/3): sus tres raíces suman 0")
s_t = sp.Symbol("s_t", real=True)
circ = sp.Poly(sp.expand(x**2 + (s_t * (x + 1))**2 - 1), x)
V.ok(circ.as_expr().subs(x, -1) == 0
     and sp.simplify(circ.coeff_monomial(1) / circ.coeff_monomial(x**2) + (1 - s_t**2) / (1 + s_t**2)) == 0
     and clave_de("B2017-1-4") == ["1", "0", "-1"],
     "B2017-1-4: recta y = t(x + 1) con x² + y² = 1: ecuación de segundo grado con una raíz conocida, −1; la otra sale por el producto (clave: 1, 0, −1)")
cub10 = x**3 - 12 * x**2 + 48 * x - 68
V.ok(sp.expand(cub10.subs(x, x + 4) - cub10.subs(x, 4)) == x**3 and clave_de("B2010-6")[-2:] == ["4", "-4"],
     "B2010-6: trasladar la cúbica al punto de inflexión da y = x³, simétrica respecto del origen (clave: (4, −4))")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela
g = x**3 + 2 * x**2 - 3 * x - 5
Pg1, Pg2 = (2, 5), (-3, -5)
V.ok(g.subs(x, 2) == 5 and g.subs(x, -3) == -5, "gemela: (2, 5) y (−3, −5) están en C")
V.ok(sp.expand(2 * (x - 2) + 5) == 2 * x + 1, "gemela: y = 2(x − 2) + 5 = 2x + 1", en=("respuestas", "y = 2(x - 2) + 5"))
V.ok(2 * (-1) + 1 == -1, "gemela: en x = −1 la recta da −1", en=("respuestas", "En $x = -1$ la recta da"))
mg = sp.Rational(Pg1[1] - Pg2[1], Pg1[0] - Pg2[0])
rg = sp.expand(mg * (x - 2) + 5)
V.confirmar("respuestas", "m", mg)
V.confirmar("respuestas", "n", rg.coeff(x, 0))
V.ok(rg == 2 * x + 1, "gemela: la recta por los dos puntos es y = 2x + 1")
rg_sol = -sp.Rational(2, 1) - (2 + (-3))
V.confirmar("respuestas", "r", rg_sol)
V.ok(rg_sol == -1 and g.subs(x, rg_sol) == -1 == rg.subs(x, rg_sol), "gemela: tercer punto (−1, −1), en C y en la recta")
V.ok(sp.expand(g - rg) == x**3 + 2 * x**2 - 5 * x - 6 == sp.expand((x - 2) * (x + 3) * (x + 1)),
     "gemela: x³ + 2x² − 5x − 6 = (x − 2)(x + 3)(x + 1)",
     en=("respuestas", "(x - 2)(x + 3)(x + 1)"))
V.ok(sp.expand(g - (m * x + n)) == sp.expand(x**3 + 2 * x**2 - (3 + m) * x - (5 + n)),
     "gemela: x³ + 2x² − 3x − 5 = mx + n ⇔ x³ + 2x² − (3 + m)x − (5 + n) = 0",
     en=("respuestas", "La ecuación $f(x) = mx + n$ equivale a"))
V.ok(rg_sol != 1 and (rg_sol, g.subs(x, rg_sol)) != (1, -1) and sp.Poly(g, x).coeff_monomial(x**2) == 2,
     "gemela: la respuesta (−1, −1) no es la del oficial (1, −1)")
r_mal = 2 - (2 + (-3))
V.ok(r_mal == 3 and g.subs(x, 3) == 31 and rg.subs(x, 3) == 7,
     "gemela, «Si se obtuvo (3, 31)»: con b/a = 2, r = 3; f(3) = 31 y la recta da 7")
# comprobar que 3 puntos distintos y colineales (ninguna tangencia)
V.ok(len(set(sp.roots(sp.Poly(g - rg, x), multiple=True))) == 3, "gemela: tres puntos distintos")

# Variación
w = x**3 - 6 * x**2 + 9 * x
wp = sp.diff(w, x)
V.ok(wp == 3 * x**2 - 12 * x + 9 and wp.subs(x, 4) == 9 and w.subs(x, 4) == 4,
     "variación: f′(x) = 3x² − 12x + 9, f′(4) = 9, f(4) = 4",
     en=[("respuestas", "\\M{f'(x) = 3x^2 - 12x + 9}"), ("respuestas", "f(4) = 64 - 96 + 36 = 4")])
tv = sp.expand(wp.subs(x, 4) * (x - 4) + w.subs(x, 4))
V.confirmar("respuestas", "m", sp.Integer(9))
V.confirmar("respuestas", "n", tv.coeff(x, 0))
V.ok(tv == 9 * x - 32, "variación: la tangente es y = 9x − 32", en=("respuestas", "y = 9(x - 4) + 4 = 9x - 32"))
V.ok(sp.expand(w - tv) == x**3 - 6 * x**2 + 32 and doble(w - tv, 4),
     "variación: x³ − 6x² + 9x = 9x − 32 ⇔ x³ − 6x² + 32 = 0, con 4 raíz doble",
     en=("respuestas", "x^3 - 6x^2 + 9x = 9x - 32"))
rv_sol = 6 - 4 - 4
V.confirmar("respuestas", "r", sp.Integer(rv_sol))
V.ok(4 + 4 + rv_sol == 6 == -sp.Rational(-6, 1) and rv_sol == -2,
     "variación: 4 + 4 + r = 6 ⇒ r = −2", en=[("respuestas", "4 + 4 + r"), ("respuestas", "r = 6 - 8 = -2")])
V.ok(w.subs(x, -2) == -50 == tv.subs(x, -2), "variación: f(−2) = −50 y la recta da −50",
     en=[("respuestas", "f(-2) = -8 - 24 - 18 = -50"), ("respuestas", "En $x = -2$ la recta da")])
V.ok(sp.expand(w - tv) == sp.expand((x - 4)**2 * (x + 2)),
     "variación: x³ − 6x² + 32 = (x − 4)²(x + 2)", en=("respuestas", "(x - 4)^2(x + 2)"))
V.ok(sp.diff(w, x, 2).subs(x, 2) == 0 and w.subs(x, 2) == 2 and tv.subs(x, 2) == -14 and 4 + 2 == 6,
     "variación, «Si se obtuvo (2, 2)»: 4 + r = 6 da r = 2, w(2) = 2 y la recta da −14")
V.ok(sp.Poly(w, x).coeff_monomial(x**2) == -6 and (-2, -50) != (-1, -3) and (-2, -50) != (1, -1),
     "variación: la respuesta (−2, −50) no es la del oficial")

# Transferencia
u = x**3 - 6 * x**2 + 8 * x
V.ok(sp.expand(u - m * x) == sp.expand(x * (x**2 - 6 * x + 8 - m)),
     "transferencia: x³ − 6x² + 8x = mx ⇔ x(x² − 6x + 8 − m) = 0",
     en=("respuestas", "x^3 - 6x^2 + 8x = mx"))
disc = sp.discriminant(x**2 - 6 * x + 8 - m, x)
V.ok(sp.expand(disc) == 4 + 4 * m
     and all(sp.discriminant(x**2 - 6 * x + 8 - t, x) > 0 for t in (sp.Rational(-9, 10), 0, 3, 7, sp.Rational(79, 10))),
     "transferencia: para −1 < m < 8 la cuadrática tiene dos raíces reales distintas (D = 4 + 4m > 0)")
V.ok(all(sp.Poly(x**2 - 6 * x + 8 - t, x).all_roots()[0] > 0 for t in (sp.Rational(-9, 10), 0, 3, 7, sp.Rational(79, 10)))
     and (8 - 8) == 0 and sp.expand((x**2 - 6 * x + 8 - 8).subs(x, 0)) == 0,
     "transferencia: la raíz 0 de la cuadrática solo aparece en m = 8, fuera del rango; para −1 < m < 8, P y Q son positivas "
     "(suma 6 > 0 y producto 8 − m > 0)")
V.ok(0 + 1 + 5 == 6 == -sp.Rational(-6, 1) and sp.Rational(1 + 5, 2) == 3,
     "transferencia (1): suma de raíces 0 + p + q = 6 y abscisa media (p + q)/2 = 3",
     en=[("respuestas", "0 + p + q"), ("respuestas", "\\dfrac{p + q}{2} = 3")])
V.confirmar("respuestas", "p", sp.Integer(1))
V.confirmar("respuestas", "q", sp.Integer(5))
V.ok(sp.expand(36 - 4 * (8 - m)) == 4 + 4 * m and (5 - 1)**2 == 16 == (1 + 5)**2 - 4 * 5 and 5 == 8 - 3,
     "transferencia (2): (q − p)² = (p + q)² − 4pq = 36 − 4(8 − m) = 4 + 4m, con pq = 8 − m",
     en=[("respuestas", "pq = 8 - m"), ("respuestas", "(q - p)^2 = (p + q)^2 - 4pq")])
V.ok(sp.Poly(x**2 - 6 * x + 8 - m, x).all_coeffs() == [1, -6, 8 - m]
     and sp.expand(x * (x**2 - 6 * x + 8 - m) - (u - m * x)) == 0,
     "transferencia: las abscisas de P y Q son las raíces de x² − 6x + (8 − m) = 0 (la raíz 0 es la de O)",
     en=("respuestas", r"Las abscisas de $\mathrm{P}$ y $\mathrm{Q}$ son las raíces"))
msol = sp.solve(sp.Eq(4 + 4 * m, 16), m)
V.confirmar("respuestas", "m", msol[0])
V.ok(msol == [3] and sp.expand((x - 1) * (x - 5)) == x**2 - 6 * x + 5 == sp.expand(x**2 - 6 * x + 8 - 3),
     "transferencia (2): 4 + 4m = 16 ⇔ m = 3 y x² − 6x + 5 = (x − 1)(x − 5)",
     en=[("respuestas", "(q - p)^2 = 16"), ("respuestas:transferencia", "(x - 1)(x - 5)")])
V.ok(u.subs(x, 1) == 3 == 3 * 1 and u.subs(x, 5) == 15 == 3 * 5 and u.subs(x, 0) == 0
     and sp.expand(u - 3 * x) == sp.expand(x * (x - 1) * (x - 5)),
     "transferencia: P(1, 3) y Q(5, 15) están en C y en y = 3x; O(0, 0) también",
     en=[("respuestas", "y = 3x"), ("respuestas", "f(1) = 1 - 6 + 8 = 3")])
V.ok(msol[0] in sp.Interval.open(-1, 8) and (5 - 1) == 4 and u.subs(x, 0) == 0,
     "transferencia: m = 3 está en (−1, 8) y las abscisas difieren en 4")
V.ok(sp.sqrt(4 + 4 * 0) == 2 and sp.Poly(x**2 - 6 * x + 8, x).all_roots() == [2, 4] and 4 - 2 == 2,
     "transferencia, «Si se obtuvo m = 0»: con m = 0 las abscisas son 2 y 4 y difieren en 2")
V.ok(3 != 1 and msol[0] != 1,
     "transferencia: ninguna respuesta (3, m = 3, P(1, 3), Q(5, 15)) es la del oficial, (1, −1)")

# Ítems del enunciado: la gemela copia el esqueleto (mismo texto salvo números)
tex_g = (V.carpeta / "practica.tex").read_text(encoding="utf-8")
tex_e = (V.carpeta / "enunciado.tex").read_text(encoding="utf-8")
V.ok("$(2, 5)$ and $(-3, -5)$" in tex_g and "$y = x^3 + 2x^2 - 3x - 5$" in tex_g
     and "$-b/a$" not in tex_g,
     "gemela: los datos del texto de la práctica son los comprobados arriba")
V.ok("$y = x^3 - 6x^2 + 9x$" in tex_g and "abscisa $4$" in tex_g and "y = x^3 - 6x^2 + 8x$" in tex_g
     and "$-1 < m < 8$" in tex_g, "variación y transferencia: los datos del texto son los comprobados arriba")

# =============================================================================================
# 4 bis. Prácticas adicionales (practica.tex, tras la transferencia): combinada (d) e inversa (e).
# Las respuestas no coinciden con la clave de ningún oficial; cada cifra se contrasta con SymPy.
# =============================================================================================
import csv  # noqa: E402

R_ = sp.Rational
t_ = sp.Symbol("t", real=True)


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}


def sin_coincidencia(nombre, resp):
    """Ninguna clave oficial es igual al conjunto de respuestas, ni está contenida en él (si tiene varias
    casillas), ni, si la práctica tiene una sola respuesta, es esa respuesta."""
    resp = {_norm_clave(t) for t in resp}
    iguales = [i for i, cl in _claves.items() if set(cl) == resp]
    contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= resp]
    unica = [i for i, cl in _claves.items() if len(resp) == 1 and cl == tuple(resp)]
    V.ok(not iguales and not contenidas and not unica,
         f"práctica {nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")


# ---- Combinada (d): C: y = x³ − 3x, A(1, −2), rectas l_m por A (Vieta de la cúbica + discriminante)
fc = x**3 - 3 * x
V.ok(fc.subs(x, 1) == -2, "combinada: A(1, −2) está en C")
ic = sp.expand(fc - (m * (x - 1) - 2))
V.ok(ic == sp.expand(x**3 - (3 + m) * x + (m + 2)),
     "combinada: x³ − 3x = m(x − 1) − 2 ⇔ x³ − (3 + m)x + (m + 2) = 0",
     en=[("respuestas:combinada", r"\M{x^3 - 3x = m(x - 1) - 2}"), ("respuestas:combinada", r"\M{x^3 - (3 + m)\,x + (m + 2) = 0}")])
V.ok(sp.expand(ic.subs(x, 1)) == 0 and sp.Poly(ic, x).coeff_monomial(x**2) == 0,
     "combinada: x = 1 es raíz de la ecuación de intersección (A es común) y el coeficiente de x² es 0",
     en=("respuestas:combinada", "1 - (3 + m) + (m + 2) = 0"))
# Vieta: ic = (x − 1)(x² + x − (m + 2)); las otras dos raíces suman −1 y su producto es −(m + 2)
cuad = x**2 + x - (m + 2)
V.ok(sp.expand((x - 1) * cuad) == ic and sp.Poly(cuad, x).all_coeffs() == [1, 1, -(m + 2)],
     "combinada: x³ − (3 + m)x + (m + 2) = (x − 1)(x² + x − (m + 2)): las otras dos raíces suman −1 y su producto es −(m + 2)",
     en=("respuestas:combinada", r"1 + p + q = -\dfrac{0}{1} = 0"))
V.ok(sp.expand(1 * (-1) + (-(m + 2)) - (-(3 + m))) == 0,
     "combinada: segunda relación de Vieta: 1·p + 1·q + pq = c/a = −(3 + m), con p + q = −1 y pq = −(m + 2)",
     en=("respuestas:combinada", r"1 \cdot p + 1 \cdot q + pq"))
disc_c = sp.discriminant(cuad, x)
V.ok(sp.expand(disc_c) == 4 * m + 9 and sp.expand(1 + 4 * (m + 2)) == 4 * m + 9,
     "combinada: discriminante de t² + t − (m + 2): D = 1 + 4(m + 2) = 4m + 9",
     en=("respuestas:combinada", r"t^2 + t - (m + 2) = 0"))
# Confirmación independiente con el discriminante de la cúbica: Δ = 4(3 + m)³ − 27(m + 2)² = m²(4m + 9)
disc_cub = sp.discriminant(ic, x)
V.ok(sp.factor(disc_cub) == m**2 * (4 * m + 9)
     and sp.solveset(disc_cub > 0, m, sp.S.Reals) == sp.Union(sp.Interval.open(R_(-9, 4), 0), sp.Interval.open(0, sp.oo)),
     "combinada (1): Δ = m²(4m + 9) > 0 (tres raíces reales distintas) ⇔ m > −9/4 y m ≠ 0")


def n_puntos(mm):
    return len(set(sp.Poly(sp.expand(fc - (mm * (x - 1) - 2)), x).real_roots()))


V.ok(all(n_puntos(mm) == 3 for mm in (R_(-9, 5), -1, R_(-1, 100), R_(1, 100), 1, 4, 20))
     and all(n_puntos(mm) < 3 for mm in (-10, -5, R_(-23, 10), R_(-9, 4), 0)),
     "combinada (1): tres puntos comunes distintos con m > −9/4 y m ≠ 0; menos con m ≤ −9/4 y con m = 0 (muestras a ambos lados)")
V.ok(sp.solveset(4 * m + 9 > 0, m, sp.S.Reals) == sp.Interval.open(R_(-9, 4), sp.oo)
     and sp.solveset(sp.Eq(4 * m + 9, 0), m, sp.S.Reals) == sp.FiniteSet(R_(-9, 4)),
     "combinada (1): D > 0 ⇔ m > −9/4 (con D = 0 las raíces coinciden)",
     en=("respuestas:combinada", r"D > 0 \iff m > -\dfrac{9}{4}"))
V.ok(sp.solve(cuad.subs(x, 1), m) == [0] and sp.expand(1 + 1 - (m + 2)) == -m,
     "combinada (1): t = 1 es raíz de la cuadrática ⇔ 1 + 1 − (m + 2) = 0 ⇔ m = 0",
     en=("respuestas:combinada", r"1 + 1 - (m + 2) = 0 \iff m = 0"))
V.ok(sp.expand(cuad.subs(m, 0)) == sp.expand((x - 1) * (x + 2)) and sorted(sp.solve(cuad.subs(m, 0), x)) == [-2, 1]
     and sp.expand(fc + 2) == sp.expand((x - 1)**2 * (x + 2)) and n_puntos(0) == 2,
     "combinada (1): con m = 0, t² + t − 2 = (t − 1)(t + 2): raíces 1 y −2, y solo dos puntos comunes (x³ − 3x + 2 = (x − 1)²(x + 2))",
     en=("respuestas:combinada", r"t^2 + t - 2 = (t - 1)(t + 2)"))
V.ok(sp.expand(cuad.subs(m, 4)) == x**2 + x - 6 == sp.expand((x - 2) * (x + 3)) and sorted(sp.solve(cuad.subs(m, 4), x)) == [-3, 2]
     and 2 + (-3) == -1 and 2 * (-3) == -(4 + 2),
     "combinada (2): con m = 4, t² + t − 6 = (t − 2)(t + 3): raíces 2 y −3 (suma −1, producto −6)",
     en=("respuestas:combinada", r"t^2 + t - 6 = (t - 2)(t + 3)"))
V.ok(fc.subs(x, 2) == 2 == 8 - 6 and fc.subs(x, -3) == -18 == -27 + 9,
     "combinada (2): f(2) = 8 − 6 = 2 y f(−3) = −27 + 9 = −18",
     en=("respuestas:combinada", r"f(2) = 8 - 6 = 2"))
V.ok(sp.expand(4 * (x - 1) - 2) == 4 * x - 6 and (4 * 2 - 6, 4 * (-3) - 6, 4 * 1 - 6) == (2, -18, -2)
     and sorted(sp.Poly(sp.expand(fc - (4 * x - 6)), x).real_roots()) == [-3, 1, 2],
     "combinada (2): l_4: y = 4x − 6 pasa por (2, 2), (−3, −18) y A(1, −2); los tres puntos comunes son esos",
     en=("respuestas:combinada", r"Comprobación: $l_4\colon y = 4(x - 1) - 2 = 4x - 6$"))
# La combinada usa de verdad los dos sub-temas: sin Vieta no hay cuadrática y sin discriminante no hay casos
V.ok(sp.Poly(ic, x).coeff_monomial(x**2) == 0 and len(sp.roots(sp.Poly(ic.subs(m, 2), x))) == 3
     and disc_c.subs(m, 2) > 0 and disc_c.subs(m, -3) < 0,
     "combinada: sub-temas ALG.VIETA3 (suma y producto de las otras raíces) y CUA.DISC (signo de D) en uso")
# SiSeObtuvo: imponer solo D > 0 deja pasar m = 0, que da solo dos puntos (la abscisa 1 se repite)
V.ok(0 > R_(-9, 4) and n_puntos(0) == 2 and cuad.subs(m, 0).subs(x, 1) == 0,
     "combinada, «Si se obtuvo m > −9/4»: m = 0 cumple D > 0 pero la cuadrática vale 0 en t = 1 y solo hay dos puntos")
sin_coincidencia("combinada", {r"m>-\frac{9}{4}", r"m\neq0", "(2,2)", "(-3,-18)"})

# ---- Inversa (e): las abscisas 1, 5 y −2 fijan p; después, la recta
pp_, mm_, nn_ = V.simbolos("pp mm nn")
ie = sp.expand(x**3 + pp_ * x**2 - 5 * x + 2 - (mm_ * x + nn_))
V.ok(ie == sp.expand(x**3 + pp_ * x**2 - (5 + mm_) * x + (2 - nn_)),
     "inversa: x³ + px² − 5x + 2 = mx + n ⇔ x³ + px² − (5 + m)x + (2 − n) = 0",
     en=[("respuestas:inversa", r"\M{x^3 + px^2 - 5x + 2 = mx + n}"), ("respuestas:inversa", r"\M{x^3 + px^2 - (5 + m)\,x + (2 - n) = 0}")])
obj = sp.expand((x - 1) * (x - 5) * (x + 2))
sist = sp.solve(sp.Poly(ie - obj, x).all_coeffs(), [pp_, mm_, nn_], dict=True)
V.ok(obj == x**3 - 4 * x**2 - 7 * x + 10 and sist == [{pp_: -4, mm_: 2, nn_: -8}],
     "inversa: (x − 1)(x − 5)(x + 2) = x³ − 4x² − 7x + 10; comparar coeficientes da p = −4, m = 2, n = −8 (única solución)",
     en=("respuestas:inversa", r"(x - 1)(x - 5)(x + 2) = x^3 - 4x^2 - 7x + 10"))
V.ok(1 + 5 + (-2) == 4 == -(-4) and sp.solve(sp.Eq(1 + 5 - 2, -pp_), pp_) == [-4],
     "inversa (1): suma de raíces 1 + 5 + (−2) = −p ⇒ p = −4; no depende de m ni de n",
     en=("respuestas:inversa", r"1 + 5 + (-2) = -\dfrac{p}{1}"))
V.confirmar("respuestas:inversa", "p", sist[0][pp_])
V.ok(5 + 2 == 7 and 2 - 10 == -8 and sp.solve(sp.Eq(5 + mm_, 7), mm_) == [2] and sp.solve(sp.Eq(2 - nn_, 10), nn_) == [-8],
     "inversa (2): 5 + m = 7 ⇒ m = 2 y 2 − n = 10 ⇒ n = −8",
     en=[("respuestas:inversa", r"5 + m = 7,\quad m = 2"), ("respuestas:inversa", r"2 - n = 10,\quad n = -8")])
V.confirmar("respuestas:inversa", "m", sist[0][mm_])
V.confirmar("respuestas:inversa", "n", sist[0][nn_])
fe = x**3 - 4 * x**2 - 5 * x + 2
V.ok(fe.subs(x, 1) == -6 == 2 * 1 - 8 and fe.subs(x, 5) == 2 == 2 * 5 - 8 and 125 - 100 - 25 + 2 == 2,
     "inversa: (1, −6) y (5, 2) están en C y en y = 2x − 8",
     en=("respuestas:inversa", r"f(1) = 1 - 4 - 5 + 2 = -6 = 2 \cdot 1 - 8"))
V.ok(fe.subs(x, -2) == -12 == 2 * (-2) - 8 and -8 - 16 + 10 + 2 == -12,
     "inversa: (−2, −12) está en C y en y = 2x − 8",
     en=("respuestas:inversa", r"f(-2) = -8 - 16 + 10 + 2 = -12"))
V.ok(sp.factor(fe - (2 * x - 8)) == (x - 1) * (x - 5) * (x + 2) and sp.roots(sp.Poly(fe - (2 * x - 8), x)) == {1: 1, 5: 1, -2: 1},
     "inversa: la diferencia entre la curva y la recta tiene exactamente las raíces 1, 5 y −2 (tres puntos distintos)")
V.ok(-sp.Poly(x**3 + 4 * x**2 - 5 * x + 2 - (2 * x - 8), x).all_coeffs()[1] == -4 != 4 == 1 + 5 - 2,
     "inversa, «Si se obtuvo p = 4»: con p = 4 las raíces de la cúbica de intersección sumarían −4, y no 4")
sin_coincidencia("inversa", {"-4", "2", "-8"})

# =============================================================================================
# 5. Extensión (ESTANDAR §8, nivel 2): Estrategia de 4–6 líneas, Solución ≤ 2 páginas.
# Se mide de dos formas:
#   a) en el código fuente: junto a la figura caben unas 52 letras visibles por renglón
#      (calibrado con la vista previa: 306 letras = 6 renglones; 394 = 8);
#   b) en la vista previa de `python scripts/build.py --item B2023-1-4` (PyMuPDF), si está al día.
# =============================================================================================
import re  # noqa: E402

_sol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok(r"salvo que coincida con una de las dos (tangencia)" in _sol
     and "da el tercer punto común" in _sol,
     "texto de «Lo que te llevas», regla 1: la coincidencia con una de las dos raíces dadas (tangencia) se menciona")
_est = re.search(r"\\begin\{Estrategia\}(.*?)\\end\{Estrategia\}", _sol, flags=re.S).group(1)
_est = re.sub(r"\\VerHerramienta\{[^}]*\}", "Herramienta, p. 41", _est)   # lo que imprime la remisión
_est = re.sub(r"\s+", " ", re.sub(r"[{}$]", "", re.sub(r"\\[a-zA-Z]+", "", _est))).strip()
_lin_fuente = -(-len(_est) // 52)
V.ok(V.fila["dificultad"] == "2" and 4 <= _lin_fuente <= 6,
     f"§8 (nivel 2): Estrategia de 4–6 líneas (≈ {_lin_fuente}: {len(_est)} letras visibles, tope 312)")


def medir_previa():
    """Líneas de la Estrategia (texto de cuerpo, a la izquierda de la figura lateral) y páginas de
    la Solución (de la Estrategia a «Lo que te llevas»), medidas en el PDF de build.py.
    None si falta la vista previa o es anterior a solucion.tex o a las figuras."""
    pdf = V.carpeta.parents[2] / "salida" / "build" / f"previa_{V.id}" / f"previa_{V.id}.pdf"
    fuentes = [V.carpeta / "solucion.tex", V.carpeta / "enunciado.tex", *(V.carpeta / "figuras").glob("*.tex")]
    if not pdf.exists() or pdf.stat().st_mtime < max(f.stat().st_mtime for f in fuentes if f.exists()):
        print(f"[PENDIENTE] extensión en la vista previa: falta la vista previa al día (python scripts/build.py --item {V.id})")
        return None
    try:
        import pymupdf as fz
    except ImportError:
        import fitz as fz
    lineas = []                                          # (página, y0, y1, x0, tamaño, texto)
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    if not ln["spans"]:
                        continue
                    x0, y0, x1, y1 = ln["bbox"]
                    lineas.append((np_, y0, y1, x0, max(s["size"] for s in ln["spans"]),
                                   "".join(s["text"] for s in ln["spans"]).strip()))
    est = next(l for l in lineas if l[5].startswith("Estrategia"))
    sol = next(l for l in lineas if l[5] == "Solución" and (l[0], l[1]) > (est[0], est[1]))
    lqt = next(l for l in lineas if l[5] == "Lo que te llevas" and (l[0], l[1]) > (sol[0], sol[1]))
    # Cuerpo de la Estrategia: 9.5 pt o más (el pie de la figura es más pequeño), entre el margen
    # (la pestaña de la semana queda en x < 50) y la figura lateral (x > 320)
    ys = sorted(l[2] for l in lineas if l[0] == est[0] and est[1] - 2 <= l[1] < sol[1] - 2
                and 50 <= l[3] < 320 and l[4] >= 9.5)
    n_est = sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)
    return {"estrategia": n_est, "paginas": lqt[0] - est[0] + 1}


_m = medir_previa()
if _m:
    V.ok(4 <= _m["estrategia"] <= 6, f"§8 (nivel 2, vista previa): Estrategia de {_m['estrategia']} líneas (4–6)")
    V.ok(_m["paginas"] <= 2, f"§8 (tope de un corto, vista previa): la Solución ocupa {_m['paginas']} páginas (≤ 2)")

V.fin()
