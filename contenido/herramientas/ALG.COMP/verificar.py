"""Verificación de la Herramienta «Composición e inversa de funciones» (ALG.COMP).

Los renglones de la demostración son equivalencias con letras: se cubren con identidades
simbólicas (inversa de una homográfica), con la comprobación de la equivalencia de despeje y con
una malla numérica. También se comprueban los tres usos de «Cuándo sirve» contra los enunciados
de los oficiales citados, los ejemplos de «Cuándo no sirve» y las coordenadas de la figura.

Uso:  python contenido/herramientas/ALG.COMP/verificar.py
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, y, a, b, c, d, u, v = V.simbolos("x y a b c d u v")
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

f = (a * x + b) / (c * x + d)
finv = (d * x - b) / (-c * x + a)

def _iter(fexpr, n):
    """n-ésima iterada de fexpr(x)."""
    r_ = x
    for _ in range(n):
        r_ = fexpr.subs(x, r_)
    return sp.expand(r_)

f20 = 1 + 1 / (x - 1)

# =============================================================================================
# Resultado y demostración
# =============================================================================================
# Reflexión en y = x: v = f(u) ⇔ u = f⁻¹(v), con f(x) = x²/4 en x ≥ 0 como ejemplo de comprobación numérica
fx = x**2 / 4
fi = 2 * sp.sqrt(x)
V.ok(all(sp.simplify(fx.subs(x, fi.subs(x, t)) - t) == 0 and sp.simplify(fi.subs(x, fx.subs(x, t)) - t) == 0
         for t in [sp.Rational(k, 3) for k in range(0, 13)]),
     "reflexión: f(x) = x²/4 y f⁻¹(x) = 2√x se deshacen una a la otra en x ≥ 0 (malla de 13 valores)",
     en=("herramienta", "$(u, v)$ está en la gráfica de $f$"))
V.exento("herramienta", "Si $f(g(x)) = x$, entonces", "paso lógico sin cifras: f(f⁻¹(x)) = x es la definición de inversa")
V.exento("herramienta", "Como $f$ es inyectiva", "paso lógico sin cifras: inyectividad de f")
# Despeje de la homográfica
eq1 = sp.expand(y * (c * x + d) - (a * x + b))
eq2 = sp.expand(x * (c * y - a) - (b - d * y))
V.ok(sp.expand(eq1 - eq2) == 0,
     "y(cx + d) − (ax + b) = x(cy − a) − (b − dy): las dos ecuaciones son la misma (agrupar los términos en x)",
     en=[("herramienta", r"\M{y = \dfrac{ax + b}{cx + d} \iff y\,(cx + d) = ax + b}"),
         ("herramienta", r"\M{y\,(cx + d) = ax + b \iff x\,(cy - a) = b - dy}")])
sol = sp.solve(sp.Eq(y, f), x)
V.ok(len(sol) == 1 and sp.simplify(sol[0] - (b - d * y) / (c * y - a)) == 0,
     "despejando x de y = (ax + b)/(cx + d) se obtiene x = (b − dy)/(cy − a)",
     en=("herramienta", r"\M{x = \dfrac{b - dy}{cy - a}}"))
V.ok(sp.simplify((b - d * a / c) * c - (b * c - a * d)) == 0,
     "con cy = a, b − dy = b − da/c = (bc − ad)/c: se anula solo si ad − bc = 0",
     en=("herramienta", r"$cy \neq a$: si $cy = a$"))
xh = (b - d * y) / (c * y - a)
V.ok(sp.simplify((c * xh + d) - (b * c - a * d) / (c * y - a)) == 0 and sp.simplify(b * c - a * d) != 0,
     "el x hallado cumple cx + d = (bc − ad)/(cy − a) ≠ 0 (está en el dominio de f; la cuarta equivalencia de la demostración es válida)",
     en=("herramienta", r"Para ese $x$, $cx + d = \dfrac{bc - ad}{cy - a} \neq 0$"))
V.ok(sp.simplify(finv - (b - d * x) / (c * x - a)) == 0, "f⁻¹(x) = (b − dx)/(cx − a) = (dx − b)/(−cx + a) (multiplicar por −1)",
     en=("herramienta", r"$f^{-1}(x) = \dfrac{dx - b}{-cx + a}$"))
V.ok(sp.simplify(f.subs(x, finv) - x) == 0 and sp.simplify(finv.subs(x, f) - x) == 0,
     "f(f⁻¹(x)) = x y f⁻¹(f(x)) = x para a, b, c, d genéricos (la fórmula del Resultado es la inversa)")
V.ok(sp.simplify(sp.denom(sp.together(f)).subs(x, 0) - d) == 0 and sp.simplify((a * d - b * c) - sp.Matrix([[a, b], [c, d]]).det()) == 0,
     "la hipótesis ad − bc ≠ 0 es el determinante de la matriz de coeficientes: si es 0, f es constante")
V.ok(sp.simplify(sp.cancel(f.subs({a: 2 * c, b: 2 * d})) - 2) == 0,
     "ad − bc = 0 (con a = 2c, b = 2d) ⇒ f(x) = 2 constante: sin inversa")

# =============================================================================================
# Cuándo sirve (contra los enunciados y claves de los oficiales citados)
# =============================================================================================
V.ok("f(g(x)) = g(f(x))" in filas["B2012-1-3"]["enunciado"].replace(r"\(", "").replace(r"\)", ""),
     "cuándo sirve: MEXT 2012 · 1-(3) pide f(g(x)) = g(f(x)) con un parámetro")
V.ok("f(g(x)) = x" in filas["B2014-1-3"]["enunciado"].replace(r"\(", "").replace(r"\)", ""),
     "cuándo sirve: MEXT 2014 · 1-(3) pide f(g(x)) = x con un parámetro en g")
f20 = 1 + 1 / (x - 1)
sol_f = sp.solve(sp.Eq(f20.subs(x, f20), f20), x)
sol_y = sp.solve(sp.Eq(f20.subs(x, y), y), y)
V.ok("f(f(x)) = f(x)" in filas["B2020-1-2"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and sorted(sol_f) == sorted(sol_y) == [0, 2]
     and all(sp.solve(sp.Eq(f20, yy), x) == [yy] for yy in sol_y)
     and filas["B2020-1-2"]["clave"] == "0 | 2",
     "cuándo sirve: en MEXT 2020 · 1-(2), f(f(x)) = f(x) se reduce a f(y) = y con y = f(x) (clave oficial 0 | 2)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
V.ok(all(sp.sqrt(t_)**2 == t_ and (-sp.sqrt(t_))**2 == t_ for t_ in (1, 4, 9)) and sp.sqrt(4) != -sp.sqrt(4),
     "cuándo no sirve: f(x) = x² cumple f(g(x)) = x tanto con g = √x como con g = −√x (comprobado en x = 1, 4, 9): dos inversas posibles")
tx = V.simbolos("tx")[0]
f_q, g_q = tx + 1, 2 * tx
V.ok(sp.expand(f_q.subs(tx, g_q) - (2 * tx + 1)) == 0 and sp.expand(g_q.subs(tx, f_q) - (2 * tx + 2)) == 0
     and sp.expand(f_q.subs(tx, g_q) - g_q.subs(tx, f_q)) == -1,
     "cuándo no sirve: f(x) = x + 1, g(x) = 2x: f(g(x)) = 2x + 1 y g(f(x)) = 2x + 2, distintas (difieren en 1)")
V.ok(sp.simplify(fx.subs(x, 4) - 4) == 0 and sp.simplify(1 / fx.subs(x, 4) - fi.subs(x, 4)) != 0,
     "cuándo no sirve: la inversa no es el recíproco (ejemplo con f(x) = x²/4: f⁻¹(4) = 4 y 1/f(4) = 1/4)")
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(fr in texto for fr in ("$f(g(x)) = 2x + 1$", "$g(f(x)) = 2x + 2$", "$f(x) = x + 1$ y $g(x) = 2x$",
                                r"$g(x) = \sqrt{x}$", r"$g(x) = -\sqrt{x}$", "$f(x) = x^2$")),
     "cuándo no sirve: el texto trae los ejemplos comprobados arriba")

# =============================================================================================
# Hipótesis explícitas, atajos y remisiones
# =============================================================================================
uu, vv = V.simbolos("uu vv")
# homográfica inyectiva: f(u) − f(v) = (ad − bc)(u − v)/((cu + d)(cv + d)); con ad − bc ≠ 0, f(u) = f(v) ⇒ u = v
V.ok(sp.simplify((f.subs(x, uu) - f.subs(x, vv)) - (a * d - b * c) * (uu - vv) / ((c * uu + d) * (c * vv + d))) == 0,
     "cuándo sirve (3): f(u) − f(v) = (ad − bc)(u − v)/((cu + d)(cv + d)); con ad − bc ≠ 0, toda homográfica es inyectiva")
# Valores no tomados: f no toma a/c y f⁻¹ no está definida en a/c (dominio de la fórmula del Resultado)
V.ok(sp.simplify(f - a / c - (b * c - a * d) / (c * (c * x + d))) == 0
     and sp.simplify(sp.denom(sp.together(finv)).subs(x, a / c)) == 0,
     "Resultado: f nunca toma el valor a/c (f − a/c = (bc − ad)/(c(cx + d)) ≠ 0) y f⁻¹ no está definida en x = a/c")
# Cuándo sirve (1): dos funciones de primer grado — mismas pendientes y basta igualar en x = 0
al, be, ga, de = V.simbolos("alpha beta gamma delta")
F1 = al * x + be
G1 = ga * x + de
dif = sp.expand(F1.subs(x, G1) - G1.subs(x, F1))
V.ok(sp.expand(sp.diff(F1.subs(x, G1), x) - sp.diff(G1.subs(x, F1), x)) == 0 and not dif.has(x)
     and sp.expand(dif - (F1.subs(x, G1.subs(x, 0)) - G1.subs(x, F1.subs(x, 0)))) == 0,
     "cuándo sirve (1): f∘g y g∘f de primer grado tienen la misma pendiente αγ; su diferencia es constante e igual a f(g(0)) − g(f(0))",
     en=("herramienta", r"$f(g(0)) = g(f(0))$"))
# B2012-1-3: f(g(0)) = g(f(0)) da p = −9, que es la clave
pp = V.simbolos("pp")[0]
V.ok(sp.solve(sp.Eq((-pp * x + 2).subs(x, (5 * x + 1).subs(x, 0)), (5 * x + 1).subs(x, (-pp * x + 2).subs(x, 0))), pp) == [-9]
     and filas["B2012-1-3"]["clave"] == "-9",
     "cuándo sirve (1): en MEXT 2012 · 1-(3), f(g(0)) = g(f(0)) da −p + 2 = 11, p = −9 (clave oficial −9)")
# Cuándo sirve (2): normalizar antes de comparar (B2014-1-3)
f14 = (3 * x + 1) / (2 * x + 1)
finv14 = finv.subs({a: 3, b: 1, c: 2, d: 1})     # fórmula del Resultado con a = 3, b = 1, c = 2, d = 1
g14 = lambda pv: (pv * x + 1) / (2 * x - 3)
k_norm = sp.simplify(sp.denom(sp.together(g14(1))) / sp.denom(sp.together(finv14)))   # factor que iguala los denominadores
V.ok(sp.simplify(f.subs({a: 3, b: 1, c: 2, d: 1}) - f14) == 0
     and sp.simplify(finv14 - (x - 1) / (-2 * x + 3)) == 0
     and k_norm == -1 and sp.simplify(finv14 - (-x + 1) / (2 * x - 3)) == 0
     and sp.simplify(g14(-1) - finv14) == 0 and sp.simplify(g14(1) - finv14) != 0
     and sp.simplify(f14.subs(x, finv14.subs(x, 5)) - 5) == 0
     and filas["B2014-1-3"]["clave"] == "-1",
     "cuándo sirve (2): el factor que iguala los denominadores de f⁻¹ y g es −1; sin normalizar, comparar numeradores daría p = 1, que no cumple g = f⁻¹ (clave −1); f(f⁻¹(5)) = 5")
# Cuándo sirve (3): f inyectiva ⇒ f(f(x)) = f(x) ⇔ f(x) = x (B2020-1-2); f = x/(x − 1) es la homográfica a = 1, b = 0, c = 1, d = −1
V.ok(sorted(sp.solve(sp.Eq(f20.subs(x, f20), f20), x)) == sorted(sp.solve(sp.Eq(f20, x), x)) == [0, 2]
     and sp.simplify(f20 - f.subs({a: 1, b: 0, c: 1, d: -1})) == 0
     and sp.simplify((a * d - b * c).subs({a: 1, b: 0, c: 1, d: -1})) != 0
     and filas["B2020-1-2"]["clave"] == "0 | 2",
     "cuándo sirve (3): con f inyectiva (ad − bc = −1 ≠ 0 en f = x/(x − 1)), f(f(x)) = f(x) ⇔ f(x) = x, con las mismas soluciones 0 y 2 (clave 0 | 2)")
# Cuándo sirve (4): B2016-3 itera f(x) = ax + b con a ≠ 0, |a| < 1; el punto fijo de f (solución de f(y) = y) queda fijo en todas las iteradas
aa, bb = V.simbolos("aa bb")
fa_ = aa * x + bb
y0 = sp.solve(sp.Eq(fa_, x), x)[0]
enun16 = filas["B2016-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
V.ok(sp.simplify(fa_.subs(x, y0) - y0) == 0
     and all(sp.simplify(_iter(fa_, k).subs(x, y0) - y0) == 0 for k in range(1, 6))
     and "f(x) = ax + b" in enun16 and "f^{n}(x) = f(f^{n-1}(x))" in enun16,
     "cuándo sirve (4): B2016-3 define f^n por composición con f(x) = ax + b; el punto fijo y0 de f (f(y0) = y0) cumple fⁿ(y0) = y0 para n = 1, …, 5")

# =============================================================================================
# Figura (figuras/herramienta.tex): f(x) = x²/4 en x ≥ 0, f⁻¹(x) = 2√x, P(2, 1), Q(1, 2); ventana [−0.2, 4.2]
# =============================================================================================
V.ok(fx.subs(x, 2) == 1 and fi.subs(x, 1) == 2 and fx.subs(x, fi.subs(x, 1)) == 1,
     "figura: P(2, 1) está en f, y su reflejado Q(1, 2) en f⁻¹ (los puntos de la figura)")
V.ok(fx.subs(x, sp.Rational(38, 10)) == sp.Rational(361, 100) < sp.Rational(42, 10)
     and sp.N(fi.subs(x, sp.Rational(32, 10))) < 4.2 and fx.subs(x, 0) == 0 and fi.subs(x, 0) == 0,
     "figura: f hasta x = 3.8 (y = 3.61) y f⁻¹ hasta x = 3.2 (y ≈ 3.58) caben en la ventana 4.2; ambas parten del origen")
V.ok(sorted(sp.solve(sp.Eq(fx, x), x)) == [0, 4] and sorted(sp.solve(sp.Eq(fi, x), x)) == [0, 4],
     "figura: f y f⁻¹ se cortan sobre y = x en 0 y 4; las curvas dibujadas terminan antes de x = 4, donde chocarían los rótulos")
V.ok(fx.subs(x, 3.8) < 3.8 and sp.N(fi.subs(x, 3.2)) > 3.2,
     "figura: f queda por debajo de y = x y f⁻¹ por encima (los rótulos van en el lado correcto)")

V.fin()
