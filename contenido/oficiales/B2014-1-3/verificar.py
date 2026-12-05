"""Verificación de MEXT 2014 · Sección 1 · Pregunta 3 (B2014-1-3).

La Solución declara p = −1 («% verif»): sus renglones se comprueban solos con ese valor y aquí se
confirma p = −1 con un cálculo independiente (coeficientes del numerador de f(g(x)) − x). La
inversa, la generalización homográfica, los dominios, los métodos, las tres prácticas y el
«Para profundizar» (producto de matrices) se cubren con comprobaciones explícitas.

Uso:  python contenido/oficiales/B2014-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, y, t, p, q, r, s, a, b, c, d, lam = V.simbolos("x y t p q r s a b c d lam")
x1, x2 = V.simbolos("x1 x2")
filas = {r_["id"]: r_ for r_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
R = sp.S.Reals


def cero(expr):
    """expr = 0 exactamente (simplificación)."""
    return sp.simplify(expr) == 0


def coefs_cero(expr):
    """Coeficientes (en x) del numerador de expr, que debe anularse para todo x."""
    num = sp.expand(sp.numer(sp.together(expr)))
    return sp.Poly(num, x).coeffs()


def homografica(a_, b_, c_, d_, var=x):
    return (a_ * var + b_) / (c_ * var + d_)


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
f = homografica(3, 1, 2, 1)
g = homografica(p, 1, 2, -3)
V.ok(sp.expand(y * (2 * x + 1) - (3 * x + 1)) == 2 * x * y + y - 3 * x - 1
     and sp.expand((2 * x * y + y - 3 * x - 1) - (x * (2 * y - 3) - (1 - y))) == 0,
     "despeje: y(2x + 1) = 3x + 1 ⇔ 2xy + y = 3x + 1 ⇔ x(2y − 3) = 1 − y (las diferencias son idénticamente nulas)",
     en=("solucion", r"\M{y\,(2x + 1) = 3x + 1 \iff x\,(2y - 3) = 1 - y}"))
sol_x = sp.solve(sp.Eq(y, f), x)
V.ok(len(sol_x) == 1 and cero(sol_x[0] - (1 - y) / (2 * y - 3))
     and sp.solve(sp.Eq(f, sp.Rational(3, 2)), x) == [],
     "despejando x se obtiene x = (1 − y)/(2y − 3), y f no toma el valor 3/2 (2(3x + 1) = 3(2x + 1) es imposible)",
     en=("solucion", r"\M{x = \dfrac{1 - y}{2y - 3}}"))
finv = (1 - x) / (2 * x - 3)
V.ok(cero(f.subs(x, finv) - x) and cero(finv.subs(x, f) - x),
     "f⁻¹(x) = (1 − x)/(2x − 3): f(f⁻¹(x)) = x y f⁻¹(f(x)) = x",
     en=("solucion", r"Renombrando, $f^{-1}(x) = \dfrac{1 - x}{2x - 3}$"))
V.ok(sp.expand((3 * x1 + 1) * (2 * x2 + 1) - (3 * x2 + 1) * (2 * x1 + 1)) == x1 - x2 and 3 * 1 - 1 * 2 == 1,
     "f inyectiva: f(x₁) = f(x₂) ⇔ (ad − bc)(x₁ − x₂) = 0, con ad − bc = 3·1 − 1·2 = 1 ≠ 0",
     en=("solucion", r"$f(g(x)) = x$ para todo $x$ equivale a $g = f^{-1}$"))
V.ok(cero(g.subs(p, -1) - finv) and not cero(g.subs(p, 0) - finv),
     "g(x) = f⁻¹(x) con p = −1 (y no con otros valores de p, p. ej. p = 0)",
     en=("solucion", r"\M{\dfrac{px + 1}{2x - 3} = \dfrac{1 - x}{2x - 3}}"))
# p independiente: coeficientes del numerador de f(g(x)) − x
coef = coefs_cero(f.subs(x, g) - x)
sol_p = sp.solve(coef, p, dict=True)
V.ok(sol_p == [{p: -1}], "f(g(x)) = x para todo x ⇔ p = −1 (coeficientes del numerador de f(g(x)) − x)",
     en=("solucion", r"\M{px + 1 = 1 - x}, de donde $p = -1$"))
V.confirmar("solucion", "p", sol_p[0][p])
V.ok(cero(f.subs(x, g.subs(p, -1)) - x) and sp.expand(3 * (-x + 1) + (2 * x - 3)) == -x
     and sp.expand(2 * (-x + 1) + (2 * x - 3)) == -1,
     "comprobación: con p = −1, 3(−x + 1) + (2x − 3) = −x y 2(−x + 1) + (2x − 3) = −1, así f(g(x)) = x",
     en=("solucion", r"Comprobación con $p = -1$:"))
V.clave([sol_p[0][p]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización homográfica
fg_ = homografica(a, b, c, d)
fi_ = (d * x - b) / (-c * x + a)
V.ok(cero(fg_.subs(x, fi_) - x) and cero(fi_.subs(x, fg_) - x)
     and cero(fi_.subs({a: 3, b: 1, c: 2, d: 1}) - finv) and sp.simplify((x - 1) / (-2 * x + 3) - finv) == 0,
     "f⁻¹(x) = (dx − b)/(−cx + a); con a = 3, b = 1, c = 2, d = 1 queda (x − 1)/(−2x + 3) = (1 − x)/(2x − 3)",
     en=("solucion", r"\M{f^{-1}(x) = \dfrac{dx - b}{-cx + a} = \dfrac{x - 1}{-2x + 3}}"))
# proporcionalidad: dos homográficas con ad − bc ≠ 0 son iguales ⇔ coeficientes proporcionales
a2, b2, c2, d2 = sp.symbols("a2 b2 c2 d2")
iden = sp.Poly(sp.expand((a * x + b) * (c2 * x + d2) - (a2 * x + b2) * (c * x + d)), x).coeffs()
Mm = sp.Matrix([[sp.diff(e, v_) for v_ in (a2, b2, c2, d2)] for e in iden])
prop_ok = all(
    len(Mm.subs({a: av, b: bv, c: cv, d: dv}).nullspace()) == 1
    and sp.Matrix([av, bv, cv, dv]).T.shape == (1, 4)
    and (Mm.subs({a: av, b: bv, c: cv, d: dv}) * sp.Matrix([av, bv, cv, dv])) == sp.zeros(len(iden), 1)
    for av, bv, cv, dv in [(3, 1, 2, 1), (1, 0, 1, -1), (2, 5, 1, 4), (1, 2, 3, 5)] if av * dv - bv * cv != 0)
degenerado = Mm.subs({a: 2, b: 4, c: 1, d: 2})          # ad − bc = 0: f constante, más de una dimensión
V.ok(prop_ok and len(degenerado.nullspace()) > 1,
     "dos homográficas con ad − bc ≠ 0 son la misma función solo si sus coeficientes son proporcionales "
     "(el sistema tiene espacio de soluciones de dimensión 1, generado por (a, b, c, d)); con ad − bc = 0 no")
lamv = -1
V.ok((lamv * 1, lamv * -1, lamv * -2, lamv * 3) == (-1, 1, 2, -3)
     and sp.solve(sp.Eq(lamv * 1, p), p) == [-1],
     "proporcionalidad: (p, 1, 2, −3) = λ(1, −1, −2, 3) con λ = −1 (−1·(−1) = 1, −1·(−2) = 2, −1·3 = −3), y p = λ·1 = −1",
     en=("solucion", r"con $\lambda = -1$, de donde $p = \lambda \cdot 1 = -1$"))
# dominios
f3 = (3 * x + 1) / (2 * x + 1)
gp = g.subs(p, -1)
V.ok(sp.solve(sp.Eq(f3, sp.Rational(3, 2)), x) == [] and sp.expand(2 * (3 * x + 1) - 3 * (2 * x + 1)) == -1
     and sp.expand((6 * x + 2) - (6 * x + 3)) == -1 and 3 / 2 == 1.5,
     "f no toma el valor 3/2: 2(3x + 1) = 3(2x + 1) equivale a 6x + 2 = 6x + 3, sin solución (texto de la Discusión)")
V.ok(sp.solve(sp.Eq(gp, -sp.Rational(1, 2)), x) == [] and sp.expand(2 * (-x + 1) + (2 * x - 3)) == -1,
     "con p = −1, g no toma el valor −1/2: 2(−x + 1) = −(2x − 3) equivale a −2x + 2 = −2x + 3, sin solución (texto de la Discusión)")
V.ok(sp.denom(sp.together(f3)).subs(x, -sp.Rational(1, 2)) == 0 and sp.denom(sp.together(gp)).subs(x, sp.Rational(3, 2)) == 0
     and sp.Rational(3, 1) / 2 == sp.Rational(3, 2)                      # a/c = 3/2
     and cero(gp.subs(x, f3) - x) and cero(f3.subs(x, gp) - x),
     "f(g(x)) = x (x ≠ 3/2) y g(f(x)) = x (x ≠ −1/2); a/c = 3/2 y f no está definida en −1/2, g no lo está en 3/2")

# 2.2 Método directo
V.ok(sp.solve(sp.Eq(f3.subs(x, t), 1), t) == [0] and cero(f3.subs(x, gp.subs(x, 1)) - 1)
     and cero(sp.simplify(g.subs(x, 1) + (p + 1))) and sp.solve(sp.Eq(-(p + 1), 0), p) == [-1],
     "método directo: f(t) = 1 ⇔ t = 0; g(1) = (p + 1)/(2 − 3) = −(p + 1) = 0 ⇒ p = −1; con p = −1, f(g(1)) = 1",
     en=[("solucion", r"En $x = 1$: $f(g(1)) = 1$"), ("solucion", r"\M{f(t) = 1 \iff 3t + 1 = 2t + 1 \iff t = 0}"),
         ("solucion", r"\M{g(1) = \dfrac{p + 1}{2 - 3} = -(p + 1) = 0}")])
# Por qué no x = 0: g(0) = −1/3 no contiene a p y f(−1/3) = 0 para todo p
V.ok(cero(g.subs(x, 0) + sp.Rational(1, 3)) and not g.subs(x, 0).has(p) and cero(f.subs(x, g.subs(x, 0)))
     and all(cero(f.subs(x, g.subs(x, 0)).subs(p, pv)) for pv in (-1, 0, 1, 5))
     and g.subs(x, 1) == -(p + 1),
     "método directo: en x = 0, g(0) = −1/3 no depende de p y f(−1/3) = 0 se cumple para todo p (0 = 0, sin información); "
     "en x = 1, g(1) = −(p + 1) sí contiene a p")
# 2.3 Método general
fgp = sp.simplify(f.subs(x, g))
V.ok(cero(fgp - (3 * p + 2) * x / ((2 * p + 2) * x - 1))
     and cero(f.subs(x, g) - (3 * (p * x + 1) + (2 * x - 3)) / (2 * (p * x + 1) + (2 * x - 3)))
     and sp.expand(3 * (p * x + 1) + (2 * x - 3)) == sp.expand((3 * p + 2) * x)
     and sp.expand(2 * (p * x + 1) + (2 * x - 3)) == sp.expand((2 * p + 2) * x - 1),
     "método general: f(g(x)) = [3(px + 1) + (2x − 3)]/[2(px + 1) + (2x − 3)] = (3p + 2)x/((2p + 2)x − 1)",
     en=("solucion", r"\Ini{f(g(x))}{= \dfrac{3(px + 1) + (2x - 3)}{2(px + 1) + (2x - 3)} = \dfrac{(3p + 2)\,x}{(2p + 2)\,x - 1}}"))
V.ok(sp.expand((3 * p + 2) * x - x * ((2 * p + 2) * x - 1) + (2 * p + 2) * x**2 - (3 * p + 3) * x) == 0
     and sp.solve([2 * p + 2, 3 * p + 3], p, dict=True) == [{p: -1}],
     "método general: (3p + 2)x = x((2p + 2)x − 1) ⇔ (2p + 2)x² − (3p + 3)x = 0; los dos coeficientes dan p = −1",
     en=[("solucion", r"\M{\dfrac{(3p + 2)\,x}{(2p + 2)\,x - 1} = x}, es decir, $(2p + 2)\,x^2 - (3p + 3)\,x = 0$"),
         ("solucion", r"$2p + 2 = 0$ y $3p + 3 = 0$: las dos dan $p = -1$")])
# Rótulo del método general: f(g(x)) = x obliga a g = f⁻¹ (f inyectiva),
# así que el método no «sirve aunque g no sea la inversa»: sirve aunque no se reconozca como tal.
# Todo p con f(g(x)) = x da g = f⁻¹, y el rótulo no afirma lo contrario.
sol_tex = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
V.ok(all(cero(g.subs(p, s_[p]) - finv) for s_ in sp.solve(coefs_cero(f.subs(x, g) - x), p, dict=True))
     and "no sea la inversa" not in sol_tex and "aunque no se reconozca la inversa" in sol_tex,
     "método general: toda solución de f(g(x)) = x da g = f⁻¹; el rótulo dice «aunque no se reconozca la inversa»")

# =============================================================================================
# 3. Trampa
# =============================================================================================
# Remisiones del método general
V.ok("for every" in filas["B2013-1-2"]["enunciado"] and filas["B2013-1-2"]["clave"] == "-1 | 1"
     and filas["B2012-1-3"]["clave"] == "-9" and "f(g(x)) = g(f(x))" in filas["B2012-1-3"]["enunciado"].replace(r"\(", "").replace(r"\)", ""),
     "remisiones del método general: MEXT 2012 · 1-(3) (igualdad de funciones, clave −9) y MEXT 2013 · 1-(2) (identidad en k, clave −1 | 1)")
# Trampa: comparar f⁻¹ sin normalizar el signo del denominador da p = 1
finv_mal = (x - 1) / (-2 * x + 3)
V.ok(cero(finv_mal - finv) and cero(sp.denom(sp.together(finv_mal)) + (2 * x - 3))
     and cero(finv_mal - (-x + 1) / (2 * x - 3)) and cero(sp.denom(sp.together(g)) - (2 * x - 3)),
     "Trampa: f⁻¹ = (x − 1)/(−2x + 3) = (−x + 1)/(2x − 3) (denominadores opuestos), y el denominador de g es 2x − 3")
# Comparar los numeradores tal como están: px + 1 frente a x − 1. El coeficiente de x da p = 1; el término independiente
# (1 frente a −1) no coincide para ningún p: el aviso que da la Trampa.
dif_num = sp.Poly(sp.expand((p * x + 1) - sp.numer(sp.together(finv_mal))), x)
coef_x, coef_0 = dif_num.all_coeffs()
V.ok(sp.solve(coef_x, p) == [1] and coef_0 == 2 and (g.subs(p, 1) - finv).simplify() != 0,
     "Trampa: numeradores sin normalizar, px + 1 − (x − 1): el coeficiente de x da p = 1, pero el término independiente 1 − (−1) = 2 ≠ 0 "
     "avisa del error, y con p = 1, g no es f⁻¹")
g1p = g.subs(p, 1)
V.ok(g1p.subs(x, 1) == -2 and f3.subs(x, -2) == sp.Rational(5, 3) and sp.Rational(5, 3) != 1
     and g.subs(p, -1).subs(x, 1) == 0 and f3.subs(x, 0) == 1 and not cero(f3.subs(x, g1p) - x),
     "Trampa, comprobación en x = 1: con p = 1, g(1) = −2 y f(−2) = 5/3 ≠ 1; con p = −1, g(1) = 0 y f(0) = 1; p = 1 no cumple f(g(x)) = x")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela
f1 = homografica(2, 1, 1, 3)
g1 = homografica(p, 1, 1, -2)
sol1 = sp.solve(coefs_cero(f1.subs(x, g1) - x), p, dict=True)
V.ok(sol1 == [{p: -3}], "gemela: f(g(x)) = x ⇔ p = −3 (coeficientes del numerador de f(g(x)) − x)")
V.confirmar("respuestas", "p", sol1[0][p])
f1i = (1 - 3 * x) / (x - 2)
V.ok(sp.expand(y * (x + 3) - (2 * x + 1)) == x * y + 3 * y - 2 * x - 1
     and sp.expand((x * y + 3 * y - 2 * x - 1) - (x * (y - 2) - (1 - 3 * y))) == 0
     and cero(sp.solve(sp.Eq(y, f1), x)[0] - (1 - 3 * y) / (y - 2)),
     "gemela: y(x + 3) = 2x + 1 ⇔ x(y − 2) = 1 − 3y, y x = (1 − 3y)/(y − 2)",
     en=[("respuestas", r"\M{y = \dfrac{2x + 1}{x + 3} \iff y\,(x + 3) = 2x + 1}"),
         ("respuestas", r"\M{y\,(x + 3) = 2x + 1 \iff x\,(y - 2) = 1 - 3y}"),
         ("respuestas", r"\M{x = \dfrac{1 - 3y}{y - 2}}, de donde $f^{-1}(x) = \dfrac{1 - 3x}{x - 2}$")])
V.ok(cero(f1.subs(x, f1i) - x) and cero(f1i.subs(x, f1) - x) and cero(g1.subs(p, -3) - f1i),
     "gemela: f⁻¹(x) = (1 − 3x)/(x − 2) y con p = −3, g = f⁻¹",
     en=[("respuestas", r"\M{\dfrac{px + 1}{x - 2} = \dfrac{1 - 3x}{x - 2}}"),
         ("respuestas", r"\M{px + 1 = 1 - 3x}, de donde $p = -3$")])
V.ok(g1.subs({p: -3, x: 1}) == 2 and f1.subs(x, 2) == 1,
     "gemela: g(1) = (−3 + 1)/(1 − 2) = 2 y f(2) = 5/5 = 1",
     en=("respuestas", r"Comprobación en $x = 1$"))
V.ok(sp.solve(sp.Eq(f1.subs(x, t), 1), t) == [2] and sp.solve(sp.Eq(-(p + 1), 2), p) == [-3],
     "gemela, pista 3: f(t) = 1 ⇔ t = 2; g(1) = −(p + 1) = 2 ⇔ p = −3")
V.ok(sp.solve(sp.Eq(g1.subs(p, -3), -3), x) == [] and sp.solve(sp.Eq(f1, 2), x) == [],
     "gemela: con p = −3, g no toma el valor −3 (dominio de f) y f no toma el valor 2 (dominio de g): el enunciado excluye −3 y 2")
V.ok(g1.subs({p: 3, x: 1}) == -4 and f1.subs(x, -4) == 7 and 7 != 1,
     "gemela, «Si se obtuvo p = 3»: g(1) = −4 y f(−4) = 7 ≠ 1")
V.ok(sol1[0][p] != sol_p[0][p], "gemela: respuesta −3 ≠ −1 (la del oficial)")

# Variación
f2 = homografica(p, 1, 2, -3)
num2 = coefs_cero(f2.subs(x, f2) - x)
sol2 = sp.solve(num2, p, dict=True)
V.ok(sol2 == [{p: 3}], "variación: f(f(x)) = x para todo x ⇔ p = 3 (coeficientes del numerador de f(f(x)) − x)")
V.confirmar("respuestas", "p", sol2[0][p])
f2inv = (3 * x + 1) / (2 * x - p)
V.ok(sp.expand(y * (2 * x - 3) - (p * x + 1)) == 2 * x * y - 3 * y - p * x - 1
     and sp.expand((2 * x * y - 3 * y - p * x - 1) - (x * (2 * y - p) - (3 * y + 1))) == 0
     and cero(sp.solve(sp.Eq(y, f2), x)[0] - (3 * y + 1) / (2 * y - p)),
     "variación: y(2x − 3) = px + 1 ⇔ x(2y − p) = 3y + 1, y f⁻¹(x) = (3x + 1)/(2x − p)",
     en=[("respuestas", r"\M{y = \dfrac{px + 1}{2x - 3} \iff y\,(2x - 3) = px + 1}"),
         ("respuestas", r"\M{y\,(2x - 3) = px + 1 \iff x\,(2y - p) = 3y + 1}"),
         ("respuestas", r"\M{x = \dfrac{3y + 1}{2y - p}}, de donde $f^{-1}(x) = \dfrac{3x + 1}{2x - p}$")])
V.ok(sp.expand(p * (-3) - 1 * 2) == -3 * p - 2 and sp.solve(sp.Eq(-3 * p - 2, 0), p) == [-sp.Rational(2, 3)]
     and cero(f2.subs(p, -sp.Rational(2, 3)) + sp.Rational(1, 3)),
     "variación: ad − bc = −3p − 2; con p = −2/3, f es constante, igual a −1/3",
     en=[("respuestas", r"$f$ es inyectiva si $-3p - 2 \neq 0$")])
V.ok(sp.Poly(sp.expand(p * x + 1 - 3 * x - 1), x).coeffs() == [p - 3] and sp.expand((2 * x - 3) - (2 * x - p)) == p - 3,
     "variación: con numeradores de término independiente 1 (factor 1), px + 1 = 3x + 1 y 2x − 3 = 2x − p dan las dos p = 3",
     en=[("respuestas", r"$f(f(x)) = x \iff f = f^{-1}$"),
         ("respuestas", r"Mismo término independiente en los numeradores"), ("respuestas", r"\M{p = 3}")])
f2s = f2.subs(p, 3)
V.ok(cero(f2s.subs(x, f2s) - x) and sp.expand(3 * (3 * x + 1) + (2 * x - 3)) == 11 * x
     and sp.expand(2 * (3 * x + 1) - 3 * (2 * x - 3)) == 11,
     "variación: con p = 3, f(f(x)) = [3(3x + 1) + (2x − 3)]/[2(3x + 1) − 3(2x − 3)] = 11x/11 = x",
     en=("respuestas", r"Comprobación: $f(x) = \dfrac{3x + 1}{2x - 3}$ y"))
V.ok(f2.subs({p: -3, x: 0}) == -sp.Rational(1, 3) and cero(f2.subs({p: -3}).subs(x, -sp.Rational(1, 3)) + sp.Rational(6, 11))
     and f2.subs({p: -3}).subs(x, -sp.Rational(1, 3)) != 0,
     "variación, «Si se obtuvo p = −3»: f(0) = −1/3 y f(−1/3) = −6/11 ≠ 0")
V.ok(cero(f2.subs(p, -sp.Rational(2, 3)) + sp.Rational(1, 3)),
     "variación: con p = −2/3, f es la constante −1/3 (texto de la solución)")
V.ok(sol2[0][p] != sol_p[0][p] and sol2[0][p] != sol1[0][p], "variación: respuesta 3 distinta de la del oficial y de la gemela")

# Transferencia
f4 = sp.sqrt(2 * x + 1)
f4i = (x**2 - 1) / 2
xp = sp.Symbol("xp", nonnegative=True)
pos = sp.Symbol("pos", nonnegative=True)
V.ok(sp.simplify(sp.sqrt(2 * ((pos**2 - 1) / 2) + 1) - pos) == 0
     and sp.simplify(((sp.sqrt(2 * pos + 1))**2 - 1) / 2 - pos) == 0
     and sp.solve(sp.Eq(y**2, 2 * x + 1), x) == [(y**2 - 1) / 2],
     "transferencia (1): f⁻¹(x) = (x² − 1)/2 con x ≥ 0: f(f⁻¹(x)) = x para x ≥ 0 y f⁻¹(f(x)) = x para x ≥ −1/2",
     en=[("respuestas", r"\Ini[(1)]{y}{= \sqrt{2x + 1} \iff y^2 = 2x + 1 \quad (y \ge 0)}"),
         ("respuestas", r"\M{y^2 = 2x + 1 \iff x = \dfrac{y^2 - 1}{2}}"),
         ("respuestas", r"$f^{-1}(x) = \dfrac{x^2 - 1}{2}$, con $x \ge 0$")])
V.ok(sp.limit(f4, x, sp.oo) == sp.oo and f4.subs(x, -sp.Rational(1, 2)) == 0 and sp.diff(f4, x).subs(x, 1) > 0,
     "transferencia: el recorrido de f es [0, ∞) (f(−1/2) = 0, creciente y no acotada): dominio de f⁻¹ es x ≥ 0")
# Monotonía: f'(x) = 1/sqrt(2x+1) > 0 en (-1/2, ∞), y para x ≥ 0 se tiene f(f⁻¹(x)) = x, luego f(x) = f⁻¹(x) ⇔ f(x) = x
sol4_inv = [r_ for r_ in sp.solve(sp.Eq(f4, f4i), x) if r_ >= 0]
sol4_id = [r_ for r_ in sp.solve(sp.Eq(f4, x), x) if r_ >= 0]
V.ok(sp.simplify(sp.diff(f4, x) - 1 / sp.sqrt(2 * x + 1)) == 0
     and all(sp.diff(f4, x).subs(x, xv) > 0 for xv in (0, sp.Rational(1, 2), 2, 10))
     and sp.simplify(f4.subs(x, f4i.subs(x, pos)) - pos) == 0
     and sol4_inv == sol4_id == [1 + sp.sqrt(2)],
     "transferencia (2): f estrictamente creciente en [−1/2, ∞) y f(f⁻¹(x)) = x en x ≥ 0 ⇒ f(x) = f⁻¹(x) ⇔ f(x) = x (ambas dan solo 1 + √2)",
     en=[("respuestas", r"(2) Para que exista $f^{-1}(x)$ hace falta $x \ge 0$"),
         ("respuestas", r"Análogamente, $f(x) < x$ da $x = f\bigl(f^{-1}(x)\bigr) < f(x)$")])
V.ok(sp.expand((x**2 - (2 * x + 1)) - (x**2 - 2 * x - 1)) == 0
     and sp.solve(sp.Eq(f4, x), x) == [1 + sp.sqrt(2)]
     and sorted(sp.solve(x**2 - 2 * x - 1, x)) == [1 - sp.sqrt(2), 1 + sp.sqrt(2)]
     and 1 + 1 == 2 and sp.discriminant(x**2 - 2 * x - 1, x) / 4 == 2,
     "transferencia (2): √(2x + 1) = x con x ≥ 0 ⇔ x² = 2x + 1 (x ≥ 0) ⇔ x² − 2x − 1 = 0 ⇔ x = 1 ± √2 (D/4 = 1 + 1 = 2)",
     en=[("respuestas", r"\M{\sqrt{2x + 1} = x \iff x^2 = 2x + 1 \quad (x \ge 0)}"),
         ("respuestas", r"\M{x^2 - 2x - 1 = 0 \iff x = 1 \pm \sqrt{2}}")])
V.ok(1 - sp.sqrt(2) < 0 and 1 + sp.sqrt(2) > 0 and sol4_id == [1 + sp.sqrt(2)],
     "transferencia (2): con x ≥ 0 se descarta 1 − √2 < 0 y queda la única solución x = 1 + √2",
     en=[("respuestas", r"Con $x \ge 0$: $x = 1 + \sqrt{2}$")])
V.ok(sp.expand((1 + sp.sqrt(2))**2) == 3 + 2 * sp.sqrt(2)
     and cero(f4.subs(x, 1 + sp.sqrt(2)) - sp.sqrt(3 + 2 * sp.sqrt(2)))
     and cero(sp.sqrt(3 + 2 * sp.sqrt(2)) - (1 + sp.sqrt(2)))
     and cero(f4i.subs(x, 1 + sp.sqrt(2)) - (1 + sp.sqrt(2))),
     "transferencia (2), comprobación: (1 + √2)² = 3 + 2√2, f(1 + √2) = √(3 + 2√2) = 1 + √2 y f⁻¹(1 + √2) = 1 + √2",
     en=[("respuestas", r"Comprobación: $f(1 + \sqrt{2}) = \sqrt{3 + 2\sqrt{2}} = 1 + \sqrt{2}$")])
V.ok(cero(f4.subs(x, 1 - sp.sqrt(2)) - (sp.sqrt(2) - 1)) and sp.sqrt(2) - 1 != 1 - sp.sqrt(2),
     "transferencia, «Si se obtuvo x = 1 − √2»: f(1 − √2) = √(3 − 2√2) = √2 − 1 ≠ 1 − √2")
V.ok(sp.N(1 + sp.sqrt(2)) != -1, "transferencia: respuesta distinta de la del oficial")
# Aviso: con f decreciente, f = f⁻¹ no equivale a f(x) = x (la f de la variación con p = 3)
fd = homografica(3, 1, 2, -3)
V.ok(cero(fd.subs(x, fd) - x) and sp.simplify(sp.diff(fd, x) + 11 / (2 * x - 3)**2) == 0
     and len(sp.solve(sp.Eq(fd, x), x)) == 2 and sp.expand(sp.numer(sp.together(fd - x)) + 2 * x**2 - 6 * x - 1) == 0
     and fd.subs(x, 0) < fd.subs(x, 2) and "decreciente en cada intervalo de su dominio" in (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8"),
     "transferencia, aviso: f(x) = (3x + 1)/(2x − 3) tiene f′ = −11/(2x − 3)² < 0 (decreciente en cada intervalo de su dominio, no en todo él: "
     "f(0) = −1/3 < f(2) = 7) y cumple f = f⁻¹ en todo su dominio, pero f(x) = x solo en dos puntos (2x² − 6x − 1 = 0)",
)

# =============================================================================================
# 5. Para profundizar (profundizar.tex)
# =============================================================================================
fa = homografica(a, b, c, d)
ga = homografica(p, q, r, s)
Mf = sp.Matrix([[a, b], [c, d]])
Mg = sp.Matrix([[p, q], [r, s]])
prod = Mf * Mg
V.ok(prod == sp.Matrix([[a * p + b * r, a * q + b * s], [c * p + d * r, c * q + d * s]]),
     "producto de matrices (Fórmula): M_f M_g = ((ap + br, aq + bs), (cp + dr, cq + ds))")
comp = sp.simplify(fa.subs(x, ga))
V.ok(cero(comp - homografica(a * p + b * r, a * q + b * s, c * p + d * r, c * q + d * s))
     and cero(fa.subs(x, ga) - (a * (p * x + q) + b * (r * x + s)) / (c * (p * x + q) + d * (r * x + s))),
     "f(g(x)) es la homográfica de matriz M_f M_g (sustituyendo y multiplicando arriba y abajo por rx + s)",
     en=[("profundizar", r"\Ini{f(g(x))}{= \dfrac{a\,\dfrac{px + q}{rx + s} + b}{c\,\dfrac{px + q}{rx + s} + d}}"),
         ("profundizar", r"\Sig{= \dfrac{a(px + q) + b(rx + s)}{c(px + q) + d(rx + s)}}"),
         ("profundizar", r"\Sig{= \dfrac{(ap + br)\,x + (aq + bs)}{(cp + dr)\,x + (cq + ds)}}")])
# Sentido de ida: f(g(x)) = x (igualdad de funciones) ⇒ M_f M_g = λI. Quitando el denominador queda
# una identidad de polinomios en x (vale en infinitos puntos); sus tres coeficientes son las tres
# condiciones, y estas equivalen a que M_f M_g sea múltiplo de la identidad.
A_, B_, C_, D_ = a * p + b * r, a * q + b * s, c * p + d * r, c * q + d * s
ident = sp.expand(A_ * x + B_ - x * (C_ * x + D_))
cx = sp.Poly(ident, x).all_coeffs()                 # [x², x¹, x⁰]
V.ok(cero(fa.subs(x, ga) - (A_ * x + B_) / (C_ * x + D_))
     and [sp.expand(e) for e in cx] == [sp.expand(-C_), sp.expand(A_ - D_), sp.expand(B_)],
     "f(g(x)) = x ⇔ (ap + br)x + (aq + bs) = x[(cp + dr)x + (cq + ds)] como identidad de polinomios "
     "(fuera de los ceros del denominador, infinitos x): coeficientes de x², x y 1: −(cp + dr), (ap + br) − (cq + ds), aq + bs",
     en=[("profundizar", r"Si $f(g(x)) = x$, quitando el denominador")])
cond = sp.solve([C_, B_, A_ - D_], [r, s, q], dict=True)
V.ok(len(cond) >= 1
     and all(sp.simplify((Mf * Mg).subs(sol) - A_.subs(sol) * sp.eye(2)) == sp.zeros(2, 2) for sol in cond)
     and all(cero(fa.subs(x, ga).subs(sol) - x) for sol in cond)
     and sp.expand((Mf * Mg).det() - (a * d - b * c) * (p * s - q * r)) == 0,
     "cp + dr = 0, aq + bs = 0 y ap + br = cq + ds equivalen a M_f M_g = λI con λ ≠ 0 (det(M_f M_g) = λ² = (ad − bc)(ps − qr) ≠ 0); "
     "y con esas condiciones f(g(x)) = x",
     en=[("profundizar", r"$cp + dr = 0$, $aq + bs = 0$ y $ap + br = cq + ds$")])
# Ejemplos numéricos del sentido de ida: g = f⁻¹ da M_f M_g = λI; un g que no es la inversa no
for (av, bv, cv, dv), (pv, qv, rv, sv), es_inv in [((3, 1, 2, 1), (-1, 1, 2, -3), True),
                                                   ((2, 5, 1, 4), (4, -5, -1, 2), True),
                                                   ((3, 1, 2, 1), (0, 1, 2, -3), False)]:
    sub = {a: av, b: bv, c: cv, d: dv, p: pv, q: qv, r: rv, s: sv}
    MM = (Mf * Mg).subs(sub)
    es_id = cero(fa.subs(x, ga).subs(sub) - x)
    V.ok(es_id == es_inv and (MM[0, 1] == 0 and MM[1, 0] == 0 and MM[0, 0] == MM[1, 1]) == es_inv,
         f"ejemplo ({av}, {bv}, {cv}, {dv})·({pv}, {qv}, {rv}, {sv}): f(g(x)) = x es {es_id} y M_f M_g ∝ I es {es_inv}")
V.ok(cero((lam * x + 0) / (0 * x + lam) - x),
     "recíproco: la matriz λI (λ ≠ 0) da (λx + 0)/(0·x + λ) = x",
     en=[("profundizar", r"Recíprocamente, la matriz $\lambda I$")])
mu = sp.Symbol("mu")
V.ok(sp.simplify(Mf * (mu * sp.Matrix([[d, -b], [-c, a]])) - mu * (a * d - b * c) * sp.eye(2)) == sp.zeros(2, 2)
     and cero(fa.subs(x, homografica(mu * d, -mu * b, -mu * c, mu * a)) - x),
     "recíproco: M_g = μ·adj(M_f) da M_f M_g = μ(ad − bc) I, múltiplo no nulo de I, y f(g(x)) = x",
     en=[("profundizar", r"Recíprocamente, si $M_g = \mu")])
adj = sp.Matrix([[d, -b], [-c, a]])
V.ok(sp.simplify(Mf * adj - (a * d - b * c) * sp.eye(2)) == sp.zeros(2, 2) and sp.simplify(adj * Mf - (a * d - b * c) * sp.eye(2)) == sp.zeros(2, 2),
     "M_f · adj(M_f) = adj(M_f) · M_f = (ad − bc) I",
     en=[("profundizar", r"\M{\begin{pmatrix} a & b \\ c & d \end{pmatrix}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} = (ad - bc)\begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}}")])
V.ok(sp.simplify(adj * (Mf * Mg - lam * sp.eye(2)) - ((a * d - b * c) * Mg - lam * adj)) == sp.zeros(2, 2),
     "adj(M_f)(M_f M_g − λI) = (ad − bc) M_g − λ adj(M_f): de M_f M_g = λI sale (ad − bc) M_g = λ adj(M_f)",
     en=[("profundizar", r"\M{(ad - bc)\,M_g = \lambda \begin{pmatrix} d & -b \\ -c & a \end{pmatrix}}")])
# reciprocidad: con M_g = adj(M_f) la composición f(g(x)) es la identidad; con M_g proporcional, también
Mg_inv = sp.Matrix([[d, -b], [-c, a]])
V.ok(cero(fa.subs(x, homografica(d, -b, -c, a)) - x) and cero(fa.subs(x, homografica(3 * d, -3 * b, -3 * c, 3 * a)) - x),
     "f(g(x)) = x cuando M_g es proporcional a la matriz (d, −b; −c, a): es la inversa f⁻¹ de la Herramienta")
V.ok(sp.simplify(Mf * Mf - sp.Matrix([[a**2 + b * c, b * (a + d)], [c * (a + d), d**2 + b * c]])) == sp.zeros(2, 2),
     "M_f² = ((a² + bc, b(a + d)), (c(a + d), d² + bc))",
     en=[("profundizar", r"\M{M_f^2 = \begin{pmatrix} a^2 + bc & b(a + d) \\ c(a + d) & d^2 + bc \end{pmatrix}}")])
M2 = (Mf * Mf).subs(d, -a)
V.ok(sp.simplify(M2 - (a**2 + b * c) * sp.eye(2)) == sp.zeros(2, 2) and sp.expand((a**2 + b * c) + (a * (-a) - b * c)) == 0,
     "con d = −a: M_f² = (a² + bc) I y a² + bc = −(ad − bc) = −(−a² − bc); por tanto f(f(x)) = x",
     en=[("profundizar", r"Si $a + d = 0$: $M_f^2 = (a^2 + bc)\,I$, con $a^2 + bc = -(ad - bc) \neq 0$")])
off = [sp.expand((Mf * Mf)[0, 1]), sp.expand((Mf * Mf)[1, 0])]
V.ok(off == [sp.expand(b * (a + d)), sp.expand(c * (a + d))] and sp.solve(sp.Eq(c * (a + d), 0), d) == [-a],
     "si f(f(x)) = x, M_f² = λI (caso g = f del sentido de ida); fuera de la diagonal b(a + d) = c(a + d) = 0, y c ≠ 0 da a + d = 0",
     en=[("profundizar", r"Si $f(f(x)) = x$, $M_f^2 = \lambda I$")])
# Sentido de ida para f(f(x)) = x, con la identidad de polinomios en el caso g = f
idf = sp.Poly(sp.expand((a**2 + b * c) * x + (a * b + b * d) - x * ((a * c + c * d) * x + (b * c + d**2))), x).all_coeffs()
V.ok([sp.factor(e) for e in idf] == [sp.factor(-c * (a + d)), sp.factor(a**2 - d**2), sp.factor(b * (a + d))]
     and all(not cero(homografica(av, bv, cv, dv).subs(x, homografica(av, bv, cv, dv)) - x)
             for av, bv, cv, dv in [(1, 2, 3, 1), (2, 1, 1, 3), (3, 1, 2, 1)]),
     "f(f(x)) = x: coeficientes −c(a + d), a² − d², b(a + d); con c ≠ 0 exige a + d = 0 "
     "(y f con c ≠ 0 y a + d ≠ 0 no es involutiva: tres ejemplos)")
V.ok(all(cero(homografica(av, bv, cv, -av).subs(x, homografica(av, bv, cv, -av)) - x)
         for av, bv, cv in [(1, 0, 1), (2, 3, 1), (1, 1, 2), (3, -2, 5)]),
     "involuciones: f(x) = (ax + b)/(cx − a) cumple f(f(x)) = x (comprobado con cuatro ternas (a, b, c))")
# Aplicación al problema
Mfp = sp.Matrix([[3, 1], [2, 1]])
Mgp = sp.Matrix([[p, 1], [2, -3]])
V.ok(Mfp * Mgp == sp.Matrix([[3 * p + 2, 0], [2 * p + 2, -1]]),
     "M_f M_g = ((3p + 2, 0), (2p + 2, −1)) con M_f = ((3, 1), (2, 1)) y M_g = ((p, 1), (2, −3))",
     en=[("profundizar", r"\M{\begin{pmatrix} 3 & 1 \\ 2 & 1 \end{pmatrix}\begin{pmatrix} p & 1 \\ 2 & -3 \end{pmatrix}")])
V.ok(sp.solve([2 * p + 2, 3 * p + 2 + 1], p, dict=True) == [{p: -1}] and (Mfp * Mgp).subs(p, -1) == -sp.eye(2),
     "con p = −1, M_f M_g = −I (λ = −1): 2p + 2 = 0 y 3p + 2 = −1 dan p = −1",
     en=[("profundizar", r"\lambda \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}, \quad \lambda = -1"),
         ("profundizar", r"\M{2p + 2 = 0 \quad\text{y}\quad 3p + 2 = -1}")])
# Dónde ahorra tiempo (sin adelantar el despeje de B2020-1-2) y regla 2 de LoQueTeLlevas con ad - bc ≠ 0
prof_tex = (Path(__file__).parent / "profundizar.tex").read_text(encoding="utf-8")
f20 = 1 + 1 / (x - 1)
M20 = sp.Matrix([[1, 0], [1, -1]])                # f20 = x/(x − 1): a = 1, b = 0, c = 1, d = −1
enun20 = filas["B2020-1-2"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
V.ok("f(g(x)) = x" in filas["B2014-1-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and cero(f20 - homografica(1, 0, 1, -1)) and M20.trace() == 0 and M20 * M20 == sp.eye(2)
     and cero(f20.subs(x, f20) - x)
     and "f(f(x))" in enun20 and filas["B2020-1-2"]["clave"] == "0 | 2"
     and r"cuadrado de $M_f$" in prof_tex
     and r"1 + \dfrac{1}{x - 1}" not in prof_tex and "intentarla antes" not in prof_tex and "a + d" not in prof_tex.split("Dónde ahorra")[1],
     "uso: MEXT 2014 · 1-(3) es f(g(x)) = x con homográficas; MEXT 2020 · 1-(2) tiene f(f(x)) con f homográfica (M_f² = I en ese caso, clave 0 | 2); "
     "la viñeta solo nombra el cuadrado de M_f, sin adelantar su despeje ni su resultado, y no pide «intentarla antes»")
V.ok("práctica" not in prof_tex.split("Dónde ahorra")[1] and "p - 3" not in prof_tex,
     "Dónde ahorra tiempo cita solo oficiales (no la práctica con variación) y no da la respuesta de ninguna práctica")
# Viñeta de B2016-3: potencia de matriz
aa_, bb_ = V.simbolos("aa_ bb_")
Mi = sp.Matrix([[aa_, bb_], [0, 1]])
V.ok(all(sp.simplify((Mi**k)[0, 0] * x + (Mi**k)[0, 1] - (aa_**k * x + (aa_**k - 1) * bb_ / (aa_ - 1))) == 0 for k in range(1, 6))
     and all(sp.simplify(homografica(aa_, bb_, 0, 1) - (aa_ * x + bb_)) == 0 for _ in (0,))
     and r"\dfrac{(a^{n} - 1)b}{a - 1}" in filas["B2016-3"]["clave"]
     and "f^{n}(x) = f(f^{n-1}(x))" in filas["B2016-3"]["enunciado"].replace(r"\(", "").replace(r"\)", ""),
     "B2016-3: f(x) = ax + b es la homográfica de matriz ((a, b), (0, 1)) (c = 0, d = 1) y Mⁿ da fⁿ(x) = aⁿx + (aⁿ − 1)b/(a − 1), "
     "la primera casilla de su clave")
V.ok(r"f(x) = \frac{ax + b}{cx + d}$ con $ad - bc \neq 0$" in sol_tex.split(r"\begin{LoQueTeLlevas}")[1],
     "LoQueTeLlevas regla 2 incluye la hipótesis ad − bc ≠ 0")

# =============================================================================================
# 6. Prácticas adicionales (ESTANDAR §4.5): combinada (d) e inversa (e)
# =============================================================================================
Q = sp.Rational
fh = homografica(3, 1, 2, 1)                       # f(x) = (3x + 1)/(2x + 1), la del oficial
s_, t_ = V.simbolos("s_ t_")
# Combinada (ALG.COMP con ALG.MONO y CUA.VERT): f creciente en x > −1/2, g(x) = 4x − x² en [0, 3]
V.ok(sp.simplify(fh - (Q(3, 2) - 1 / (2 * (2 * x + 1)))) == 0,
     "combinada (1): (3x + 1)/(2x + 1) = 3/2 − 1/(2(2x + 1))",
     en=("respuestas:combinada", r"\M{f(x) = \dfrac{3x + 1}{2x + 1} = \dfrac{3}{2} - \dfrac{1}{2\,(2x + 1)}}"))
dif_f = sp.together(fh.subs(x, t_) - fh.subs(x, s_))
num_dif = sp.expand((3 * t_ + 1) * (2 * s_ + 1) - (3 * s_ + 1) * (2 * t_ + 1))
V.ok(num_dif == t_ - s_ and sp.simplify(dif_f - (t_ - s_) / ((2 * t_ + 1) * (2 * s_ + 1))) == 0
     and sp.simplify(sp.diff(fh, x) - 1 / (2 * x + 1)**2) == 0
     and all(fh.subs(x, tv) > fh.subs(x, sv) for sv, tv in [(Q(-1, 3), 0), (0, 4), (Q(-1, 4), Q(-1, 5)), (3, 40)]),
     "combinada (1): f(t) − f(s) = (t − s)/((2t + 1)(2s + 1)) > 0 si −1/2 < s < t (numerador t − s); f′ = 1/(2x + 1)² > 0",
     en=("respuestas:combinada", r"Si $-\frac{1}{2} < s < t$"))
V.ok(all(2 * tv + 1 > 0 and 2 * sv + 1 > 0 and tv - sv > 0 and fh.subs(x, tv) - fh.subs(x, sv) > 0
         for sv, tv in [(Q(-1, 3), 0), (0, 4), (Q(-1, 4), Q(-1, 5)), (3, 40)])
     and sp.solve_univariate_inequality(sp.diff(fh, x) > 0, x, relational=False, domain=sp.Interval.open(Q(-1, 2), sp.oo)) == sp.Interval.open(Q(-1, 2), sp.oo),
     "combinada (1): con −1/2 < s < t, t − s, 2t + 1 y 2s + 1 son positivos; f′ > 0 en todo x > −1/2: f crece",
     en=("respuestas:combinada", r"$t - s > 0$, $2t + 1 > 0$"))
gcm = 4 * x - x**2
I03 = sp.Interval(0, 3)
V.ok(sp.expand(gcm - (4 - (x - 2)**2)) == 0 and sp.solve(sp.diff(gcm, x), x) == [2] and gcm.subs(x, 2) == 4,
     "combinada (2): g(x) = 4x − x² = 4 − (x − 2)², vértice (2, 4)",
     en=("respuestas:combinada", r"\M{g(x) = 4x - x^2 = 4 - (x - 2)^2}"))
V.ok(sp.calculus.util.minimum(gcm, x, I03) == 0 and sp.calculus.util.maximum(gcm, x, I03) == 4
     and gcm.subs(x, 0) == 0 and gcm.subs(x, 2) == 4 and sp.expand(gcm - x * (4 - x)) == 0
     and sp.calculus.util.function_range(gcm, x, I03) == sp.Interval(0, 4)
     and sp.solve_univariate_inequality(x * (4 - x) >= 0, x, relational=False, domain=I03) == I03,
     "combinada (2): en [0, 3], g(x) = x(4 − x) ≥ 0 y g(x) ≤ 4; g(0) = 0, g(2) = 4 y el recorrido es [0, 4]",
     en=("respuestas:combinada", r"En $[0, 3]$: $0 \le g(x) \le 4$"))
V.ok(sp.calculus.util.minimum(gcm, x, I03) > Q(-1, 2) and sp.denom(sp.together(fh.subs(x, gcm))) != 0
     and sp.solveset(sp.Eq(2 * gcm + 1, 0), x, I03) == sp.S.EmptySet,
     "combinada (2): g(x) ≥ 0 > −1/2, así que 2g(x) + 1 no se anula en [0, 3] y f(g(x)) está definida",
     en=("respuestas:combinada", r"$g(x) \ge 0 > -\dfrac{1}{2}$"))
fg_cm = sp.simplify(fh.subs(x, gcm))
V.ok(sp.calculus.util.function_range(fg_cm, x, I03) == sp.Interval(1, Q(13, 9))
     and all(1 <= fg_cm.subs(x, Q(k_, 10)) <= Q(13, 9) for k_ in range(0, 31)),
     "combinada (2): f(0) ≤ f(g(x)) ≤ f(4) en [0, 3]; el recorrido de f(g(x)) es [1, 13/9]",
     en=("respuestas:combinada", r"Como $f$ crece y $0 \le g(x) \le 4$"))
V.ok(fh.subs(x, 0) == 1 and fh.subs(x, 4) == Q(13, 9) and fg_cm.subs(x, 0) == 1 and fg_cm.subs(x, 2) == Q(13, 9)
     and sp.solveset(sp.Eq(fg_cm, Q(13, 9)), x, I03) == sp.FiniteSet(2) and sp.solveset(sp.Eq(fg_cm, 1), x, I03) == sp.FiniteSet(0),
     "combinada (2): f(0) = 1 solo en x = 0 y f(4) = 13/9 solo en x = 2 (dentro de [0, 3])",
     en=("respuestas:combinada", r"\M{f(0) = 1}, en $x = 0$"))
V.ok(gcm.subs(x, 1) == 3 and fh.subs(x, 3) == Q(10, 7) == fg_cm.subs(x, 1) and 1 < Q(10, 7) < Q(13, 9)
     and Q(10, 7) == Q(90, 63) and Q(13, 9) == Q(91, 63),
     "combinada (2): comprobación en x = 1: g(1) = 3, f(3) = 10/7 y 1 < 10/7 < 13/9 (90/63 < 91/63)",
     en=("respuestas:combinada", r"Comprobación en otro punto"))
V.ok(fg_cm.subs(x, 3) == Q(10, 7) and Q(10, 7) < Q(13, 9) and fg_cm.subs(x, 0) == 1
     and sp.calculus.util.maximum(fg_cm, x, I03) == Q(13, 9)
     and gcm.subs(x, 2) > gcm.subs(x, 3) > gcm.subs(x, 0),
     "combinada, «Si se obtuvo máximo 10/7 en x = 3»: son los valores en los extremos del intervalo de x (1 y 10/7), pero g sube hasta x = 2 y baja; el máximo real es 13/9")
V.ok({Q(13, 9), sp.Integer(1)} != {sp.Integer(-1)}, "combinada: la respuesta (13/9 en x = 2, 1 en x = 0) no es la del oficial (p = −1)")

# Inversa: f(g(x)) = x sin la fórmula de g; (1) g(x) = 2 ⇒ x = f(2); (2) g(3) = t con f(t) = 3
gp = homografica(-1, 1, 2, -3)                     # g del oficial (solo para comprobar la coherencia de los datos del enunciado)
V.ok(cero(fh.subs(x, gp) - x) and gp.subs(x, Q(7, 5)) == 2 and sp.solveset(sp.Eq(gp, 2), x, R) == sp.FiniteSet(Q(7, 5)),
     "inversa: los datos son coherentes con la g del oficial, para la que f(g(x)) = x, g(7/5) = 2 y g(x) = 2 solo en x = 7/5")
V.ok(fh.subs(x, 2) == Q(7, 5) and Q(7, 5) not in (Q(-1, 2), Q(3, 2)),
     "inversa (1): x = f(g(x)) = f(2) = 7/5, que no es -1/2 ni 3/2 (está en el dominio de g)",
     en=[("respuestas:inversa", r"(1) Si $g(x) = 2$, entonces $x = f(g(x)) = f(2)$"),
         ("respuestas:inversa", r"\M{f(2) = \dfrac{3 \cdot 2 + 1}{2 \cdot 2 + 1} = \dfrac{7}{5}}")])
V.ok(sp.expand(sp.numer(dif_f) - (t_ - s_)) == 0 and sp.solve(sp.Eq(fh.subs(x, s_), fh.subs(x, t_)), s_) == [t_],
     "inversa (1): f es inyectiva (f(s) = f(t) ⇒ s = t), porque f(t) − f(s) = (t − s)/((2t + 1)(2s + 1))",
     en=("respuestas:inversa", r"Recíprocamente, $f\bigl(g(\frac{7}{5})\bigr)"))
V.ok(sp.solve(sp.Eq(fh, 3), x) == [Q(-2, 3)] and sp.expand(3 * x + 1 - 3 * (2 * x + 1)) == -3 * x - 2
     and Q(3, 2) != 3 and Q(-1, 2) != 3,
     "inversa (2): f(t) = 3 ⇔ (3t + 1)/(2t + 1) = 3, con una sola raíz t = −2/3; la relación en x = 3 vale porque 3 ≠ −1/2, 3/2",
     en=("respuestas:inversa", r"(2) Sea $t = g(3)$"))
V.ok(sp.solve(sp.Eq(3 * x + 1, 6 * x + 3), x) == [Q(-2, 3)] and 2 * Q(-2, 3) + 1 != 0,
     "inversa (2): 3t + 1 = 6t + 3 ⇔ t = −2/3, con 2t + 1 ≠ 0",
     en=("respuestas:inversa", r"\M{3t + 1 = 6t + 3}"))
V.ok(fh.subs(x, Q(-2, 3)) == 3 == (-2 + 1) / (-Q(4, 3) + 1) and gp.subs(x, 3) == Q(-2, 3),
     "inversa (2): f(−2/3) = (−2 + 1)/(−4/3 + 1) = −1/(−1/3) = 3 (y coincide con g(3) de la g del oficial)",
     en=("respuestas:inversa", r"Comprobación: \M{f\left(-\dfrac{2}{3}\right)"))
V.ok(sp.solve(sp.Eq(fh, 2), x) == [-1] and sp.solve(sp.Eq(3 * x + 1, 4 * x + 2), x) == [-1]
     and sp.solve(sp.Eq(fh, -1), x) == [Q(-2, 5)] and gp.subs(x, -1) == Q(-2, 5) and Q(-2, 5) != 2,
     "inversa, «Si se obtuvo x = −1»: f(x) = 2 da x = −1, pero g(−1) = −2/5 (el valor t con f(t) = −1), no 2")
V.ok(sp.solve(sp.Eq(fh, 3), x)[0] != -1 and Q(7, 5) != -1 and Q(-2, 3) != -1,
     "inversa: las respuestas 7/5 y −2/3 no son la del oficial (p = −1)")

# Ninguna respuesta de las prácticas adicionales coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {r"\frac{13}{9}", "1"},
    "inversa": {r"\frac{7}{5}", r"-\frac{2}{3}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
