"""Verificación de la Herramienta «Integrales con valor absoluto» (CAL.INTABS).

El Resultado y la Demostración hablan de una f genérica: V.fin() no puede comprobar esos renglones solo,
de modo que aquí se contrasta el enunciado (partición en los ceros, signo constante entre ceros,
desigualdad ∫|f| ≥ |∫f| y caso de igualdad) con familias de funciones de prueba, se comprueban los ejemplos de
«Cuándo sirve» y «Cuándo no sirve» y se leen las citas contra su clave oficial.
Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, t = V.simbolos("x t")
R = sp.Rational
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def ceros_en(expr, lo, hi):
    """Ceros reales de expr estrictamente dentro de (lo, hi), ordenados."""
    return sorted({r for r in sp.solve(expr, x) if r.is_real and lo < r < hi}, key=float)


def particion(expr, lo, hi):
    """(puntos, signos): partición en los ceros y signo de expr en el punto medio de cada tramo."""
    pts = [lo] + ceros_en(expr, lo, hi) + [hi]
    return pts, [sp.sign(sp.nsimplify(expr.subs(x, (p + q) / 2))) for p, q in zip(pts, pts[1:])]


def integral_con_particion(expr, lo, hi):
    """∑ εᵢ ∫ f sobre los tramos: lo que afirma el Resultado."""
    pts, sg = particion(expr, lo, hi)
    return sp.simplify(sum(e * sp.integrate(expr, (x, p, q)) for e, p, q in zip(sg, pts, pts[1:])))


def integral_abs_numerica(expr, lo, hi):
    """∫|f| calculada sin la partición del Resultado: SymPy sobre |f| y, si no evalúa, cuadratura numérica densa."""
    r = sp.integrate(sp.Abs(expr), (x, lo, hi))
    if not r.has(sp.Integral):
        return sp.N(r, 20)
    import mpmath
    fl = sp.lambdify(x, expr, "mpmath")
    puntos = [mpmath.mpf(float(lo)) + (float(hi) - float(lo)) * k / 4000 for k in range(4001)]
    return mpmath.quad(lambda u: abs(fl(u)), puntos)


# =============================================================================================
# 1. Resultado: partición en los ceros (familia de funciones de prueba)
# =============================================================================================
pruebas = [
    ("x(x − 1) en [0, 2]", x * (x - 1), 0, 2),
    ("(x − 1)²(x + 2) en [−2, 3] (raíz doble, sin cambio de signo)", (x - 1)**2 * (x + 2), -2, 3),
    ("x³ − x en [−1, 2] (tres ceros, dos interiores y uno en el borde)", x**3 - x, -1, 2),
    ("x − 1 en [0, 3]", x - 1, 0, 3),
    ("x² + 1 en [−1, 1] (sin ceros)", x**2 + 1, -1, 1),
    ("(x − 1)(x − 3) en [0, 4] (la de la figura)", (x - 1) * (x - 3), 0, 4),
    ("x(x − 2)(x − 3) en [−1, 4] (cuatro tramos)", x * (x - 2) * (x - 3), -1, 4),
]
todo_ok, desig_ok, igual_ok, estricta_ok, signo_ok = True, True, True, True, True
for nombre, g, lo, hi in pruebas:
    pts, sg = particion(g, lo, hi)
    num = integral_abs_numerica(g, lo, hi)
    particion_ok = abs(float(integral_con_particion(g, lo, hi)) - float(num)) < 1e-6
    todo_ok &= particion_ok
    # signo constante dentro de cada tramo (60 puntos de prueba) y |f| = ε f ahí
    for e, p, q in zip(sg, pts, pts[1:]):
        for k in range(1, 61):
            u = p + (q - p) * R(k, 61)
            signo_ok &= sp.sign(g.subs(x, u)) == e and sp.Abs(g.subs(x, u)) == e * g.subs(x, u)
    sin_cambio = len(set(sg)) == 1
    Ig, Iabs = sp.integrate(g, (x, lo, hi)), integral_con_particion(g, lo, hi)
    desig_ok &= Iabs >= abs(Ig)
    if sin_cambio:
        igual_ok &= Iabs == abs(Ig)
    else:
        estricta_ok &= Iabs > abs(Ig)
    print(f"     prueba: {nombre}: tramos {len(sg)}, signos {[int(s) for s in sg]}, ∫|f| = {Iabs}, ∫f = {Ig}")
V.ok(todo_ok, f"resultado: ∫|f| = ∑ εᵢ ∫ f sobre los tramos entre ceros coincide con la cuadratura numérica de |f| en las {len(pruebas)} funciones de prueba",
     en=("herramienta", "aditividad de la integral respecto del intervalo"))
V.ok(signo_ok, "demostración: entre ceros consecutivos f tiene signo constante εᵢ (60 puntos por tramo) y |f| = εᵢ f ahí",
     en=[("herramienta", "no se anula: tiene signo constante"), ("herramienta", "Por continuidad, $\\varepsilon_i f \\ge 0$")])
V.ok(desig_ok, "resultado: ∫|f| ≥ |∫f| en todas las funciones de prueba",
     en=("herramienta", "Como $-\\lvert f \\rvert \\le f \\le \\lvert f \\rvert$"))
V.ok(igual_ok and any(len(set(particion(g, lo, hi)[1])) == 1 and len(particion(g, lo, hi)[1]) > 1 for _, g, lo, hi in pruebas),
     "resultado: sin cambio de signo hay igualdad (también con una raíz doble interior, que parte en dos tramos del mismo signo)",
     en=("herramienta", "Si todos los $\\varepsilon_i$ son iguales"))
Umbral = [sp.Abs(u) - u - 2 * sp.Max(-u, 0) for u in (-3, -R(1, 2), 0, R(1, 2), 5)]
Umbral2 = [sp.Abs(u) + u - 2 * sp.Max(u, 0) for u in (-3, -R(1, 2), 0, R(1, 2), 5)]
V.ok(estricta_ok and all(e == 0 for e in Umbral + Umbral2),
     "resultado: con cambio de signo la desigualdad es estricta; |u| − u = 2 max(−u, 0) y |u| + u = 2 max(u, 0)",
     en=("herramienta", "Si $f$ cambia de signo, $\\lvert f \\rvert - f$"))
# Raíz doble: no hace falta partir (el signo no cambia)
gd = (x - 1)**2 * (x + 2)
V.ok(ceros_en(gd, -2, 3) == [1] and sp.integrate(gd, (x, -2, 3)) == integral_con_particion(gd, -2, 3)
     and sp.Abs(sp.integrate(gd, (x, -2, 3))) == sp.integrate(gd, (x, -2, 3)) and sp.integrate(gd, (x, 1, 3)) > 0
     and sp.integrate(gd, (x, -2, 1)) > 0,
     "resultado: (x − 1)²(x + 2) en [−2, 3] tiene el cero doble x = 1 en el interior y no cambia de signo: ∫|f| = ∫ f sin partir")

# =============================================================================================
# 2. Figura genérica (figuras/herramienta.tex): f = 0.9 (x − 1)(x − 3) en [0.2, 3.8], ventana x ∈ [−0.2, 4.2], y ∈ [−1.15, 2.5]
# =============================================================================================
fg = R(9, 10) * (x - 1) * (x - 3)
V.ok(sorted(sp.solve(fg, x)) == [1, 3] and fg.subs(x, R(1, 5)) == R(252, 125) and fg.subs(x, R(19, 5)) == R(252, 125)
     and fg.subs(x, 2) == R(-9, 10) and R(252, 125) < R(5, 2) and R(-9, 10) > R(-23, 20),
     "figura: ceros 1 y 3 dentro de [0.2, 3.8]; f(0.2) = f(3.8) = 2.016 < 2.5 y el mínimo −0.9 > −1.15: todo cabe en la ventana")
V.ok(particion(fg, R(1, 5), R(19, 5))[1] == [1, -1, 1] and sp.simplify(-fg.subs(x, 2)) == R(9, 10),
     "figura: signos + − + en los tres tramos; la reflexión −f (discontinua) sobre [1, 3] alcanza 0.9 en x = 2, donde se coloca el rótulo −f")

# =============================================================================================
# 3. Cuándo sirve
# =============================================================================================
# 3.1 |x − c|: dos triángulos
p_, q_, c_ = sp.symbols("p q c", positive=True)
tri = sp.integrate(c_ - x, (x, c_ - p_, c_)) + sp.integrate(x - c_, (x, c_, c_ + q_))
V.ok(sp.simplify(tri - ((c_ - (c_ - p_))**2 + ((c_ + q_) - c_)**2) / 2) == 0
     and sp.integrate(sp.Abs(x - 1), (x, 0, 3)) == R(5, 2) == R((1 - 0)**2 + (3 - 1)**2, 2),
     "cuándo sirve: ∫ₐᵇ |x − c| dx = ((c − a)² + (b − c)²)/2 para a ≤ c ≤ b (con c = 1 en [0, 3] da 5/2)",
     )

for nombre_prueba, expresion, limite_inferior, limite_superior in pruebas:
    extremos, _ = particion(expresion, limite_inferior, limite_superior)
    primitiva = sp.integrate(expresion, x)
    diferencias = sum(sp.Abs(primitiva.subs(x, derecha) - primitiva.subs(x, izquierda))
                      for izquierda, derecha in zip(extremos, extremos[1:]))
    V.ok(sp.simplify(diferencias - integral_con_particion(expresion, limite_inferior, limite_superior)) == 0,
         f"primitiva en los extremos de cada tramo: {nombre_prueba}")

# 3.2 Áreas entre curvas: citas contra su clave oficial
cita_orden = probs["B2019-3"]["clave"].split(" | ")
f_citada = sp.exp(x)
g_citada = 1 + x
h_citada = 1 + x + x**2 / 2
V.ok(cita_orden[3:6] == ["g(x)", "f(x)", "h(x)"]
     and sp.integrate(f_citada - g_citada, (x, -1, 0)) == R(1, 2) - 1 / sp.E
     and sp.integrate(h_citada - f_citada, (x, -1, 0)) == 1 / sp.E - R(1, 3)
     and cita_orden[-2:] == [r"\dfrac{1}{2} - \dfrac{1}{e}", r"\dfrac{1}{e} - \dfrac{1}{3}"],
     "cita B2019-3: el orden de las funciones de la clave permite quitar los valores absolutos")
aa, bb = sp.symbols("aa bb", real=True)
recta = (aa + bb) * x - aa * bb              # recta por (a, a²) y (b, b²)
dif = sp.expand(x**2 - recta)
V.ok(sp.expand(dif - (x - aa) * (x - bb)) == 0
     and sp.simplify(sp.integrate(recta - x**2, (x, aa, bb)) - (bb - aa)**3 / 6) == 0
     and r"\dfrac{1}{6}(b-a)^{3}" in probs["B2017-2"]["clave"]
     and sp.simplify((recta - x**2).subs(x, (aa + bb) / 2) - (bb - aa)**2 / 4) == 0,
     "cita B2017-2 (1): entre las abscisas de corte, x² − recta = (x − a)(x − b) ≤ 0: la recta va encima y el área es ∫(recta − x²) = (b − a)³/6 (clave oficial)")
# B2013-2: F(x) = x³ − 2x² + x − a con F(a) = 0 y a ≠ 0, de donde a = 2; f = F′ = 3x² − 4x + 1
a13 = sp.Symbol("a13", real=True)
Fx = x**3 - 2 * x**2 + x - a13
a_sol = [r for r in sp.solve(Fx.subs(x, a13), a13) if r != 0]
f13 = sp.diff(Fx.subs(a13, a_sol[0]), x)
r13 = sorted(sp.solve(f13, x))
area13 = -sp.integrate(f13, (x, r13[0], r13[1]))
V.ok(a_sol == [2] and r13 == [R(1, 3), 1] and particion(f13, r13[0], r13[1])[1] == [-1]
     and area13 > 0 and area13 == sp.integrate(sp.Abs(f13), (x, r13[0], r13[1])) and probs["B2013-2"]["clave"].strip().endswith(r"\dfrac{4}{27}")
     and area13 == R(4, 27),
     "cita B2013-2 (3): f = F′ = 3x² − 4x + 1 queda bajo el eje entre sus ceros 1/3 y 1; el área es −∫f > 0 (coincide con la clave oficial)")
# B2015-3: cúbica con raíz doble en 3 (a = −3, b = 18): región acotada con el eje x entre −2 y 3
a15, b15, c3 = sp.symbols("a15 b15 c3", real=True)
f15g = x**3 - 4 * x**2 + a15 * x + b15
s15 = sp.solve([f15g.subs(x, 3), sp.diff(f15g, x).subs(x, 3)], [a15, b15], dict=True)[0]
f15 = f15g.subs(s15)
V.ok(s15 == {a15: -3, b15: 18} and sp.expand(f15 - (x - 3)**2 * (x + 2)) == 0 and sorted(sp.solve(f15, x)) == [-2, 3]
     and particion(f15, -2, 3)[1] == [1] and sp.integrate(f15, (x, -2, 3)) == integral_con_particion(f15, -2, 3) == R(625, 12)
     and probs["B2015-3"]["clave"].strip().endswith(r"\dfrac{625}{12}"),
     "cita B2015-3 (3): la cúbica con raíz doble en 3 tiene ceros −2 y 3, es ≥ 0 entre ellos y la región acotada con el eje x es ∫f sin partir (coincide con la clave oficial)")
# 3.3 Desplazamiento frente a distancia: v(t) = t − 1 en [0, 3]
vv = x - 1
V.ok(sp.integrate(vv, (x, 0, 3)) == R(3, 2) and integral_con_particion(vv, 0, 3) == R(5, 2)
     and sp.integrate(vv, (x, 0, 1)) == R(-1, 2) and sp.integrate(sp.Abs(vv), (x, 0, 1)) == R(1, 2),
     "cuándo sirve: con v = t − 1 en [0, 3], el tramo que retrocede resta 1/2 al desplazamiento (3/2) y suma 1/2 a la distancia (5/2)")
# 3.4 Comprobación: ∫|f| ≥ 0 y ≥ |∫f|
V.ok(all(integral_con_particion(g, lo, hi) >= 0 for _, g, lo, hi in pruebas) and desig_ok,
     "cuándo sirve: ∫|f| ≥ 0 y ∫|f| ≥ |∫f| en las funciones de prueba")

# =============================================================================================
# 4. Cuándo no sirve
# =============================================================================================
V.ok(sp.integrate(sp.Abs(x), (x, -1, 1)) == 1 and sp.integrate(x, (x, -1, 1)) == 0,
     "cuándo no sirve: ∫₋₁¹ |x| dx = 1 y |∫₋₁¹ x dx| = 0")
prim = x * sp.Abs(x) / 2
V.ok(sp.simplify(sp.diff(prim, x) - sp.Abs(x)) == 0 and sp.diff(x**2 / 2, x).subs(x, -1) == -1 != sp.Abs(-1),
     "cuándo no sirve: x|x|/2 es primitiva de |x|; |x²/2| = x²/2 tiene derivada x, que en x = −1 vale −1 ≠ |−1| = 1")
I_t = lambda tv: integral_con_particion(x - 1, 0, tv)  # noqa: E731
V.ok(all(I_t(tv) == (tv - tv**2 / 2 if tv <= 1 else R(1, 2) + (tv - 1)**2 / 2) for tv in [R(1, 3), R(1, 2), R(1), R(3, 2), R(2), R(5)]),
     "cuándo no sirve: ∫₀ᵗ |x − 1| dx = t − t²/2 si 0 ≤ t ≤ 1 y 1/2 + (t − 1)²/2 si t ≥ 1 (contrastado en t = 1/3, 1/2, 1, 3/2, 2, 5)")
V.ok(sp.integrate(sp.Abs(x * (x - 1)), (x, 2, 0)) == -1 and sp.integrate(sp.Abs(x * (x - 1)), (x, 0, 2)) == 1,
     "cuándo no sirve: con los límites invertidos, ∫₂⁰ |f| = −∫₀² |f| (negativa): hay que invertirlos antes de partir")

V.fin()
