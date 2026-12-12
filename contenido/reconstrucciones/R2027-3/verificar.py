"""Verificación de R29 · MEXT 2027 · Sección 3 (R2027-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con V_x calculado por discos y por Pappus, V_y por secciones (coronas) y por capas, y el
     intervalo de (2) obtenido como el conjunto de alturas de la región cerrada, no supuesto;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no resuelve sola (equivalencias, pertenencia a intervalos, «si y solo si»);
  3. la Discusión (generalización con k, p, q simbólicos y el contraejemplo de cada hipótesis, Pappus, capas),
     la Trampa, las reglas y las citas a otros problemas, contra su enunciado y su clave oficial;
  4. la práctica gemela: misma estructura, respuesta única y limpia, su solución y V.clave_ajena con los
     \\Valor impresos en respuestas.tex;
  5. las coordenadas de la figura, leídas de figuras/solucion.tex.

Uso:  python contenido/reconstrucciones/R2027-3/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, t, y, s = V.simbolos("x t y s")
k, h = sp.symbols("k h", positive=True)
p, q = V.simbolos("p q")
R = sp.Rational
Iv = sp.Interval
CARPETA = Path(__file__).resolve().parent
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def cubre(archivo, cond, msg, *fragmentos):
    """Comprobación explícita que cubre los renglones que contienen cada fragmento."""
    return V.ok(cond, msg, en=[(archivo, frag) for frag in fragmentos])


def alturas(fun, a, b):
    """Conjunto de alturas y de la región cerrada {a ≤ x ≤ b, 0 ≤ y ≤ fun(x)} (fun ≥ 0 continua): [0, máx fun]."""
    return sp.Interval(0, sp.calculus.util.function_range(fun, x, sp.Interval(a, b)).sup)


def intervalo_tex(iv, var="t"):
    """«lo \\le t \\le hi» a partir de un intervalo cerrado calculado (la casilla ② se escribe así)."""
    return rf"{sp.latex(iv.inf)} \le {var} \le {sp.latex(iv.sup)}"


def raices_corte(fun):
    """Raíces x1 ≤ x2 de fun(x) = t, para t en el rango de alturas (fun parábola que abre hacia abajo)."""
    return sorted(sp.solve(sp.Eq(fun, t), x), key=lambda e: e.subs(t, 0))


def vol_coronas(fun, a, b):
    """Volumen al girar alrededor del eje y por secciones: ∫ π(x2² − x1²) dt entre 0 y el máximo."""
    x1, x2 = raices_corte(fun)
    tope = alturas(fun, a, b).sup
    return sp.simplify(sp.integrate(sp.pi * sp.expand(x2**2 - x1**2), (t, 0, tope))), x1, x2


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
f = x * (1 - x)
raices_f = sp.solve(f, x)
pos_f = sp.solve_univariate_inequality(f >= 0, x, relational=False)
cubre("solucion", sorted(raices_f) == [0, 1] and pos_f == Iv(0, 1) and sp.Poly(f, x).LC() < 0,
      "(1): f(x) = x(1 − x) = 0 ⇔ x = 0 o x = 1; f ≥ 0 exactamente en [0, 1] (coeficiente principal −1)",
      "$f(x) = 0 \\iff x = 0$ o $x = 1$")
V.exento("solucion", "A = \\{(x, y) : 0 \\le x \\le 1,\\ 0 \\le y \\le f(x)\\}",
         "definición de la región cerrada A (convención de la nota de reconstrucción)")
Vx = sp.pi * sp.integrate(f**2, (x, 0, 1))
cubre("solucion", Vx == sp.pi / 30,
      "(1): la sección por x fijo es un disco de radio f(x) y V_x = π∫₀¹ f² dx = π/30 (Pappus lo confirma en la Discusión)",
      "V_x = \\pi\\int_0^1 f(x)^2\\,dx")
V.confirmar("solucion", "V_x", Vx)

# (2) alturas de A
alt = alturas(f, 0, 1)
crit = sp.solve(sp.diff(f, x), x)
cubre("solucion", sp.expand(f - (-(x - R(1, 2))**2 + R(1, 4))) == 0,
      "(2): f(x) = −(x − 1/2)² + 1/4", "f(x) = -\\left(x - \\dfrac{1}{2}\\right)^2 + \\dfrac{1}{4}")
cubre("solucion", alt == Iv(0, R(1, 4)) and crit == [R(1, 2)] and sp.solve(sp.Eq(f, R(1, 4)), x) == [R(1, 2)]
      and f.subs(x, 0) == f.subs(x, 1) == 0,
      "(2): en [0, 1], 0 ≤ f ≤ 1/4; el máximo 1/4 se alcanza solo en x = 1/2 (raíz doble de f = 1/4)",
      "$0 \\le f(x) \\le \\frac{1}{4}$, y $f(x) = \\frac{1}{4}$ solo en")
# Para t en [0, 1/4], (1/2, t) ∈ A; para t fuera, ningún punto de A tiene altura t
en_A = lambda xv, yv: bool(0 <= xv <= 1 and 0 <= yv <= f.subs(x, xv))
malla_x = [R(i, 40) for i in range(41)]
cubre("solucion", alt.sup == f.subs(x, R(1, 2)) and alt.inf == 0
      and all(en_A(R(1, 2), tt) for tt in [R(i, 64) for i in range(17)])
      and not any(en_A(xv, tt) for xv in malla_x for tt in (R(-1, 100), R(1, 4) + R(1, 100))),
      "(2): si (x, y) ∈ A, 0 ≤ y ≤ f(x) ≤ 1/4, y si 0 ≤ t ≤ 1/4 el punto (1/2, t) cumple 0 ≤ t ≤ f(1/2): "
      "las alturas de A llenan [0, 1/4]",
      "el punto $(\\frac{1}{2}, t)$ está en $A$")
clave2 = intervalo_tex(alt)
cubre("solucion", alt == Iv(0, R(1, 4)) and en_A(0, 0) and en_A(R(1, 2), R(1, 4)),
      "(2): la recta y = t corta A (cerrada) si y solo si 0 ≤ t ≤ 1/4, intervalo cerrado",
      "La recta $y = t$ corta $A$ si y solo si")
base = all(f.subs(x, xv) >= 0 for xv in (0, R(1, 4), R(1, 2), 1))
cubre("solucion", base and pos_f == Iv(0, 1),
      "(2): con t = 0, la recta es el eje x y contiene la base de A: (x, 0) ∈ A para todo x en [0, 1]",
      "En $t = 0$, la recta es el eje $x$")
tang = sp.solve(sp.Eq(f, R(1, 4)), x)
cubre("solucion", tang == [R(1, 2)] and sp.diff(f, x).subs(x, R(1, 2)) == 0,
      "(2): con t = 1/4, la recta toca A solo en el vértice (1/2, 1/4), donde la tangente es horizontal",
      "En $t = \\frac{1}{4}$, la recta toca $A$ solo en el vértice")
# Convenciones: interior abierto y parábola completa
def interior_t(tt, fun=f, a=0, b=1):
    """Abscisas x de (a, b) con 0 < tt < fun(x): (x, tt) en el interior {a < x < b, 0 < y < fun(x)}."""
    arriba = sp.solve_univariate_inequality(fun > tt, x, relational=False).intersect(Iv.open(a, b))
    return arriba.intersect(sp.S.Reals if Iv.open(0, sp.oo).contains(tt) == sp.true else sp.EmptySet)


# Ilustración en la instancia; la prueba con k, p y h simbólicos está en la generalización.
V.ok(interior_t(R(1, 4)) == sp.EmptySet and interior_t(0) == sp.EmptySet and interior_t(R(1, 8)) != sp.EmptySet
     and interior_t(R(1, 1000)) != sp.EmptySet
     and sp.solve_univariate_inequality(f > 0, x, relational=False) == Iv.open(0, 1),
     "(2), prosa: sin el borde, t = 0 queda fuera solo por la condición 0 < y (f > 0 en todo (0, 1)), t = 1/4 porque "
     "f(x) > 1/4 no tiene solución, y t = 1/8 o t = 1/1000 sí tocan el interior: el intervalo sería 0 < t < 1/4")
disc = sp.discriminant(x**2 - x + t, x)
V.ok(sp.expand(disc - (1 - 4 * t)) == 0 and len(sp.solve(sp.Eq(f, -1), x)) == 2
     and sp.solve(sp.Eq(f, R(1, 3)), x) == [] and disc.subs(t, -1) > 0 > disc.subs(t, R(1, 3)),
     "(2), prosa: con la parábola completa, f(x) = t tiene solución real ⇔ 1 − 4t ≥ 0 ⇔ t ≤ 1/4 (t = −1 la corta; "
     "t = 1/3 no)")
dos_puntos = sp.solve_univariate_inequality(disc > 0, t, relational=False).intersect(alt)
V.ok(dos_puntos == Iv.Ropen(0, R(1, 4)) and sorted(sp.solve((x**2 - x + t).subs(t, 0), x)) == [0, 1]
     and len(sp.solve((x**2 - x + t).subs(t, R(1, 4)), x)) == 1,
     "(2), prosa: si la recta, además de cortar A, debe cortar a la parábola en dos puntos distintos (discriminante "
     "1 − 4t > 0), el intervalo es 0 ≤ t < 1/4: t = 1/4 da una sola raíz (tangente) y t = 0 da x = 0 y x = 1")

# (3) coronas
x1, x2 = raices_corte(f)
cubre("solucion", sp.expand(-(f - t) - (x**2 - x + t)) == 0,
      "(3): f(x) = t ⇔ x² − x + t = 0 (se multiplica por −1)", "\\M{f(x) = t \\iff x^2 - x + t = 0}")
V.confirmar("solucion", "x_1", x1)
V.confirmar("solucion", "x_2", x2)
cubre("solucion", sp.solve_univariate_inequality(1 - 4 * t >= 0, t, relational=False).is_superset(alt)
      and sp.solve_univariate_inequality(1 - 4 * t >= 0, t, relational=False) == Iv(-sp.oo, R(1, 4)),
      "(3): 1 − 4t ≥ 0 para todo t de (2): las raíces x1, x2 son reales",
      "x_1 = \\dfrac{1 - \\sqrt{1 - 4t}}{2}, \\qquad x_2")
# para todo t de (2): w = √(1 − 4t) recorre [0, 1]; x1 = (1 − w)/2 y x2 = (1 + w)/2 recorren [0, 1/2] y [1/2, 1]
w = sp.Symbol("w", real=True)
rango_w = sp.calculus.util.function_range(sp.sqrt(1 - 4 * t), t, alt)
rango_x1 = sp.calculus.util.function_range(x1, t, alt)
rango_x2 = sp.calculus.util.function_range(x2, t, alt)
orden_ok = (rango_w == Iv(0, 1) and rango_x1 == Iv(0, R(1, 2)) and rango_x2 == Iv(R(1, 2), 1)
            and all(sp.solve_univariate_inequality(c, w, relational=False).is_superset(rango_w)
                    for c in ((1 - w) / 2 >= 0, (1 - w) / 2 <= (1 + w) / 2, (1 + w) / 2 <= 1)))
cubre("solucion", orden_ok and sp.expand(-(x - x1) * (x - x2) - (f - t)) == 0,
      "(3): f(x) − t = −(x − x1)(x − x2) ≥ 0 exactamente entre las raíces; para todo t de (2), w = √(1 − 4t) recorre "
      "[0, 1], x1 = (1 − w)/2 recorre [0, 1/2] y x2 = (1 + w)/2 recorre [1/2, 1]: 0 ≤ x1 ≤ x2 ≤ 1",
      "A la altura $t$, la recta $y = t$ corta $A$ en el segmento")
cubre("solucion", sp.expand(x2**2 - x1**2 - (x2 + x1) * (x2 - x1)) == 0,
      "(3): x2² − x1² = (x2 + x1)(x2 − x1): corona de radios x1 y x2", "\\pi\\,(x_2^2 - x_1^2) = \\pi\\,(x_2 + x_1)(x_2 - x_1)")
cubre("solucion", sp.simplify(x1 + x2 - 1) == 0 and sp.simplify(x2 - x1 - sp.sqrt(1 - 4 * t)) == 0,
      "(3): x1 + x2 = 1 y x2 − x1 = √(1 − 4t)", "x_1 + x_2 = 1, \\qquad x_2 - x_1 = \\sqrt{1 - 4t}")
seccion = sp.pi * (x2 + x1) * (x2 - x1)
cubre("solucion", sp.simplify(seccion - sp.pi * sp.sqrt(1 - 4 * t)) == 0,
      "(3): el área de la sección por y = t es π√(1 − 4t)", "Área de la sección por $y = t$")
Vy, _, _ = vol_coronas(f, 0, 1)
Vy_capas = 2 * sp.pi * sp.integrate(x * f, (x, 0, 1))
cubre("solucion", Vy == Vy_capas == sp.pi / 6 and (alt.inf, alt.sup) == (0, R(1, 4))
      and sp.integrate(sp.pi * sp.sqrt(1 - 4 * t), (t, alt.inf, alt.sup)) == Vy,
      "(3): V_y = ∫ π√(1 − 4t) dt entre los extremos de (2), t = 0 y t = 1/4; por coronas y por capas, π/6",
      "\\Ini{V_y}{= \\int_0^{1/4} \\pi\\sqrt{1 - 4t}\\,dt}")
V.confirmar("solucion", "V_y", Vy)
cubre("solucion", sp.diff((1 - 4 * t)**R(3, 2), t) == -6 * (1 - 4 * t)**R(1, 2),
      "(3): la derivada de (1 − 4t)^{3/2} es −6(1 − 4t)^{1/2}", "\\Sig{= \\pi\\left[-\\dfrac{(1 - 4t)^{3/2}}{6}\\right]_0^{1/4}}")

V.clave([Vx, clave2, Vy])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: g(x) = k(x − p)(q − x), k > 0, p < q, h = q − p
P_, Q_ = sp.symbols("P_ Q_", real=True)
qq = p + h                                         # q = p + h, con h > 0
g = k * (x - p) * (qq - x)
Ix2 = sp.integrate(sp.expand(g**2), (x, p, qq))
cubre("solucion", sp.factor(Ix2 - k**2 * h**5 / 30) == 0
      and sp.integrate(s**2 * (1 - s)**2, (s, 0, 1)) == R(1, 30)
      and sp.factor(sp.integrate(sp.expand((x - p)**2 * (qq - x)**2), (x, p, qq))
                    - h**5 * sp.integrate(s**2 * (1 - s)**2, (s, 0, 1))) == 0,
      "generalización (1): π∫_p^q g² dx = πk²h⁵/30; con x = p + hs, ∫₀¹ s²(1 − s)² ds = 1/30",
      "\\dfrac{\\pi k^2 h^5}{30}")
m = p + h / 2
# Caso general (k > 0, h > 0, p real): x = p + hs recorre [p, q] cuando s recorre [0, 1], y g(p + hs) = kh²·s(1 − s).
# Como s(1 − s) toma en [0, 1] exactamente los valores de [0, 1/4] y kh² > 0, g toma en [p, q] exactamente [0, kh²/4].
g_s = sp.expand(g.subs(x, p + h * s))
rango_s = sp.calculus.util.function_range(s * (1 - s), s, Iv(0, 1))
alt_gen = Iv(k * h**2 * rango_s.inf, k * h**2 * rango_s.sup)
cota = sp.expand(k * h**2 / 4 - g - k * (x - m)**2) == 0 and (k * (x - m)**2).is_nonnegative
cubre("solucion", sp.expand(g - (-k * (x - m)**2 + k * h**2 / 4)) == 0 and sp.simplify(g.subs(x, m) - k * h**2 / 4) == 0
      and cota and sp.simplify(m - (p + (p + h)) / 2) == 0,
      "generalización (2): g = −k(x − (p + q)/2)² + kh²/4, de modo que kh²/4 − g = k(x − m)² ≥ 0 (k > 0): "
      "el máximo kh²/4 se alcanza en el punto medio m de las raíces",
      "\\M{g\\left(\\dfrac{p + q}{2}\\right) = \\dfrac{k h^2}{4}}")
cubre("solucion", sp.expand(g_s - k * h**2 * s * (1 - s)) == 0 and rango_s == Iv(0, R(1, 4))
      and (k * h**2).is_positive and alt_gen == Iv(0, k * h**2 / 4)
      and cota and Iv(0, 1).contains(R(1, 2)) == sp.true and sp.expand(g.subs(x, p + h * R(1, 2)) - k * h**2 / 4) == 0,
      "generalización (2), con k, p y h simbólicos: g(p + hs) = kh²·s(1 − s) ≥ 0 en [p, q] y g ≤ kh²/4; si (x, y) está "
      "en la región, 0 ≤ y ≤ g(x) ≤ kh²/4, y si 0 ≤ t ≤ kh²/4, el punto (m, t) está en ella porque g(m) = kh²/4: "
      "la recta y = t corta la región cerrada si y solo si 0 ≤ t ≤ kh²/4",
      "La recta $y = t$ corta la región si y solo si $0 \\le t \\le \\frac{k h^2}{4}$")
# Sin el borde, el interior es {p < x < q, 0 < y < g(x)}:
#   t = kh²/4 exigiría g(x) > kh²/4, es decir, −k(x − m)² > 0, imposible con k > 0;
#   t = 0 exigiría 0 < y = 0, falso; y todo 0 < t < kh²/4 sí lo toca, en (m, t).
w = sp.Symbol("w", positive=True)
t_med = k * h**2 / 4 * w / (1 + w)                 # recorre (0, kh²/4) cuando w recorre (0, ∞)
sin_borde_ok = ((-k * (x - m)**2).is_nonpositive and sp.expand(g - k * h**2 / 4 + k * (x - m)**2) == 0
                and Iv.open(0, sp.oo).contains(0) == sp.false
                and (m - p).is_positive and (p + h - m).is_positive
                and t_med.is_positive and sp.simplify(g.subs(x, m) - t_med).is_positive)
V.ok(sin_borde_ok,
     "generalización y regla 3, sin el borde (caso general): t = kh²/4 exigiría g(x) − kh²/4 = −k(x − m)² > 0, imposible "
     "con k > 0; t = 0 exigiría 0 < y = 0; y cada 0 < t < kh²/4 toca el interior en (m, t), con p < m < q y t < g(m)")
Ig = sp.integrate(sp.expand(g), (x, p, qq))
cubre("solucion", sp.factor(Ig - k * h**3 / 6) == 0, "generalización: área de la región kh³/6",
      "\\int_p^q g(x)\\,dx = \\dfrac{k h^3}{6}")
Ixg = sp.integrate(sp.expand(x * g), (x, p, qq))
cubre("solucion", sp.factor(Ixg - (2 * p + h) / 2 * k * h**3 / 6) == 0
      and sp.expand(g.subs(x, 2 * m - x) - g) == 0,
      "generalización (3): ∫ x g dx = ((p + q)/2)·kh³/6 (g simétrica respecto de (p + q)/2); por capas, "
      "2π∫ x g dx = πk(p + q)h³/6",
      "\\dfrac{\\pi k (p + q) h^3}{6}")
V.ok(sp.simplify(sp.pi * Ix2.subs({k: 1, p: 0, h: 1}) - Vx) == 0
     and alturas(g.subs({k: 1, p: 0, h: 1}), 0, 1) == alt
     and sp.simplify(2 * sp.pi * Ixg.subs({k: 1, p: 0, h: 1}) - Vy) == 0,
     "generalización: con k = 1, p = 0, q = 1 se recuperan π/30, [0, 1/4] y π/6")
V.ok(sp.simplify(sp.diff(Ix2, p)) == 0 and sp.factor(Ix2).free_symbols == {k, h}
     and sp.simplify(sp.diff(Ix2, k)) != 0 and sp.simplify(sp.diff(Ix2, h)) != 0,
     "generalización: el volumen alrededor del eje x, πk²h⁵/30, no depende de p y sí de k y de h")
# Hipótesis p ≥ 0: contraejemplo y = 1 − x² (p = −1, q = 1)
caso0 = {k: 1, p: -1, h: 2}                                   # y = 1 − x²: k = 1, p = −1, q = 1
g0 = sp.expand(g.subs(caso0))
formula_0 = 2 * sp.pi * Ixg.subs(caso0)                         # 2π∫ x g dx = πk(p + q)h³/6
radio_0 = [r for r in sp.solve(sp.Eq(g0, y), x) if r.subs(y, 0) >= 0][0]   # x en función de y, rama x ≥ 0
vol_secc_0 = sp.integrate(sp.pi * radio_0**2, (y, 0, g0.subs(x, 0)))       # sección por y: disco de radio √(1 − y)
vol_mitad = 2 * sp.pi * sp.integrate(x * g0, (x, 0, 1))
V.ok(g0 == 1 - x**2 and formula_0 == 0 and vol_secc_0 == vol_mitad == sp.pi / 2
     and sp.expand(g0.subs(x, -x) - g0) == 0
     and sp.solve_univariate_inequality(x**2 <= 1 - R(1, 2), x, relational=False) == Iv(-sp.sqrt(2) / 2, sp.sqrt(2) / 2),
     "generalización, hipótesis p ≥ 0: con y = 1 − x² la fórmula da 0; las dos mitades son simétricas y barren el "
     "mismo sólido, de sección por y el disco de radio √(1 − y) y volumen π/2 = 2π∫₀¹ x(1 − x²) dx")

# 2.2 Pappus
S_A = sp.integrate(f, (x, 0, 1))
xg = sp.integrate(x * f, (x, 0, 1)) / S_A
yg = sp.integrate(f**2 / 2, (x, 0, 1)) / S_A
cubre("solucion", S_A == R(1, 6), "Pappus: área de A = 1/2 − 1/3 = 1/6", "S = \\int_0^1 x(1 - x)\\,dx")
V.ok(xg == R(1, 2) and sp.expand(f.subs(x, 1 - x) - f) == 0,
     "Pappus: por la simetría f(1 − x) = f(x), el centroide de A está en x = 1/2")
cubre("solucion", 2 * sp.pi * xg * S_A == Vy, "Pappus: 2π·(1/2)·(1/6) = π/6, el volumen de (3) por coronas",
      "\\M{2\\pi \\cdot \\dfrac{1}{2} \\cdot \\dfrac{1}{6} = \\dfrac{\\pi}{6}}")
cubre("solucion", yg == R(1, 10) and sp.integrate(f**2 / 2, (x, 0, 1)) == R(1, 60),
      "Pappus: altura del centroide (1/S)∫ f²/2 dx = 6·(1/60) = 1/10",
      "\\dfrac{1}{S}\\int_0^1 \\dfrac{f(x)^2}{2}\\,dx = 6 \\cdot \\dfrac{1}{60} = \\dfrac{1}{10}")
cubre("solucion", 2 * sp.pi * yg * S_A == Vx, "Pappus: 2π·(1/10)·(1/6) = π/30, el volumen de (1) por discos",
      "2\\pi \\cdot \\dfrac{1}{10} \\cdot \\dfrac{1}{6} = \\dfrac{\\pi}{30}")
xg0 = sp.integrate(x * g0, (x, -1, 1)) / sp.integrate(g0, (x, -1, 1))
V.ok(xg0 == 0 and 2 * sp.pi * xg0 * sp.integrate(g0, (x, -1, 1)) == 0 != vol_secc_0,
     "Pappus, hipótesis «a un solo lado»: la región bajo 1 − x² tiene el centroide sobre el eje y; Pappus daría 0 y "
     "el sólido mide π/2")
e20 = OFICIALES["B2020-3"]
th = sp.Symbol("th", real=True)
v_cicloide = sp.pi * sp.integrate(sp.expand((1 - sp.cos(th))**3), (th, 0, 2 * sp.pi))
V.ok("rotation of A in (2) about the \\(x\\)-axis" in e20["enunciado"] and "parametric equations" in e20["enunciado"]
     and "x = \\theta - \\sin\\theta" in e20["enunciado"] and "y = 1 - \\cos\\theta" in e20["enunciado"]
     and e20["clave"].split(" | ")[2] == "5\\pi^{2}" and sp.simplify(v_cicloide - 5 * sp.pi**2) == 0,
     "cita B2020-3: pide el volumen al girar alrededor del eje x la región bajo un arco de cicloide; por discos, "
     "π∫ y² x'(θ) dθ = 5π², su clave oficial")
e17 = OFICIALES["B2017-3"]
rr = sp.Symbol("rr", positive=True)
V.ok("area of the cross section" in e17["enunciado"] and "Express the volume" in e17["enunciado"]
     and sp.simplify(sp.integrate(4 * (rr**2 - t**2), (t, -rr, rr)) - R(16, 3) * rr**3) == 0
     and e17["clave"] == "4(r^{2} - t^{2}) | \\dfrac{16}{3}r^{3}",
     f"cita B2017-3: pide el área de la sección y después el volumen (integral de las áreas); clave {e17['clave']}")

# 2.3 Método directo (capas) y método general
cubre("solucion", Vy_capas == sp.pi / 6 and sp.expand(x * f) == x**2 - x**3,
      "método directo: V_y = 2π∫₀¹ x f(x) dx = 2π∫₀¹ (x² − x³) dx = 2π(1/3 − 1/4) = π/6",
      "\\Ini{V_y}{= 2\\pi\\int_0^1 x\\,f(x)\\,dx = 2\\pi\\int_0^1 (x^2 - x^3)\\,dx}")
V.confirmar("solucion", "V_y", Vy_capas)
# Reglas 2 y método general: contraejemplos de cada hipótesis de las capas y de la corona única
# (a) a < 0: ya visto con 1 − x²: la integral 2π∫_{-1}^{1} x(1 − x²) dx vale 0 ≠ π/2
V.ok(2 * sp.pi * sp.integrate(x * g0, (x, -1, 1)) == 0 != vol_secc_0,
     "regla 2 y método general, hipótesis a ≥ 0: con y = 1 − x², 2π∫ x(1 − x²) dx en [−1, 1] vale 0 y el volumen es π/2")
# (b) f no negativa: f = x − 1 en [0, 2]; por secciones, parte inferior (disco 1 + y) y superior (corona)
fneg = x - 1
inf_ = sp.integrate(sp.pi * (1 + y)**2, (y, -1, 0))
sup_ = sp.integrate(sp.pi * (4 - (1 + y)**2), (y, 0, 1))
V.ok(inf_ + sup_ == 2 * sp.pi and 2 * sp.pi * sp.integrate(x * fneg, (x, 0, 2)) == R(4, 3) * sp.pi,
     "regla 2, hipótesis f ≥ 0: con f = x − 1 en [0, 2], por secciones el volumen es π/3 + 5π/3 = 2π y "
     "2π∫ x f dx = 4π/3")
# (c) un solo segmento: dos jorobas x(1 − x) en [0, 1] y (x − 1)(2 − x) en [1, 2]
f2 = (x - 1) * (2 - x)
x1b, x2b = raices_corte(f2)
capas_2 = 2 * sp.pi * (sp.integrate(x * f, (x, 0, 1)) + sp.integrate(x * f2, (x, 1, 2)))
dos_coronas = sp.integrate(sp.pi * sp.expand((x2**2 - x1**2) + (x2b**2 - x1b**2)), (t, 0, R(1, 4)))
extremos = sp.integrate(sp.pi * sp.expand(x2b**2 - x1**2), (t, 0, R(1, 4)))
V.ok(sp.simplify(x1b - 1 - x1) == 0 and sp.simplify(x2b - 1 - x2) == 0
     and sp.simplify(capas_2 - dos_coronas) == 0 and sp.simplify(capas_2 - 2 * sp.pi / 3) == 0
     and sp.simplify(extremos - 5 * sp.pi / 6) == 0,
     "regla 2 y método general, hipótesis «un solo segmento»: con dos jorobas, la sección son dos coronas "
     "(2π/3, igual que por capas) y una sola corona con los radios extremos daría 5π/6")
# (d) método general, hipótesis «a un lado del eje»: si la región cruza el eje, dos segmentos simétricos barren
#     una sola corona. Región entre y = (x² − 1)(4 − x²) ≥ 0 y el eje x (dos jorobas simétricas, |x| entre 1 y 2).
jorobas = (x**2 - 1) * (4 - x**2)
corte = sp.solve_univariate_inequality(jorobas >= 2, x, relational=False)
derecha = corte.intersect(Iv(0, sp.oo))
izquierda = corte.intersect(Iv(-sp.oo, 0))
reflejo = Iv(-izquierda.sup, -izquierda.inf)
radios = sp.Union(derecha, reflejo)                # radios |x| de los puntos del corte
area_barrida = sp.pi * (radios.sup**2 - radios.inf**2)
dos_coronas_sim = sp.pi * ((derecha.sup**2 - derecha.inf**2) + (reflejo.sup**2 - reflejo.inf**2))
V.ok(corte == sp.Union(Iv(-sp.sqrt(3), -sp.sqrt(2)), Iv(sp.sqrt(2), sp.sqrt(3)))
     and sp.expand(jorobas.subs(x, -x) - jorobas) == 0
     and radios == Iv(sp.sqrt(2), sp.sqrt(3)) and area_barrida == sp.pi and dos_coronas_sim == 2 * sp.pi,
     "método general, hipótesis «a un lado del eje»: con y = (x² − 1)(4 − x²), la recta y = 2 corta la región en "
     "[−√3, −√2] y [√2, √3], simétricos respecto del eje y; barren una sola corona de área π, no dos (2π)")
# Estrategia: el segmento de corte solo existe para los t de (2); con t = −1 las raíces son reales,
# (1 ± √5)/2, pero caen fuera de [0, 1] y la recta y = −1 no toca A
r_neg = sorted(sp.solve(sp.Eq(f, -1), x), key=lambda e: float(e))
V.ok(r_neg == [(1 - sp.sqrt(5)) / 2, (1 + sp.sqrt(5)) / 2] and r_neg[0] < 0 and r_neg[1] > 1
     and alt.contains(-1) == sp.false,
     "Estrategia: x(1 − x) = t tiene raíces reales también con t = −1, (1 ± √5)/2, fuera de [0, 1]; el segmento "
     "de corte con A solo existe para 0 ≤ t ≤ 1/4")

# =============================================================================================
# 3. Trampa
# =============================================================================================
disco_x2 = sp.integrate(sp.pi * sp.expand(x2**2), (t, 0, R(1, 4)))
disco_x1 = sp.integrate(sp.pi * sp.expand(x1**2), (t, 0, R(1, 4)))
V.ok(sp.simplify(disco_x2 - R(17, 96) * sp.pi) == 0 and sp.simplify(disco_x1 - sp.pi / 96) == 0
     and sp.simplify(disco_x2 - disco_x1 - Vy) == 0,
     "Trampa: π∫ x2² dt = 17π/96, π∫ x1² dt = π/96 y la diferencia es π/6")
# Caso general: para todo t de (2), x2 − x1 = √(1 − 4t) = w ≥ 0 (w recorre [0, 1]); si x = x1 − u con u > 0, los dos
# factores x − x1 = −u y x − x2 = −(u + w) son negativos, su producto u(u + w) es positivo y f(x) − t = −u(u + w) < 0.
u_ = sp.Symbol("u_", positive=True)
w_ = sp.Symbol("w_", nonnegative=True)
prod_ = sp.expand(((x - x1) * (x - x2)).subs(x, x1 - u_))
V.ok(sp.simplify(x2 - x1 - sp.sqrt(1 - 4 * t)) == 0 and rango_w == Iv(0, 1)
     and sp.simplify(prod_ - u_ * (u_ + sp.sqrt(1 - 4 * t))) == 0
     and sp.expand(u_ * (u_ + w_) - u_**2 - u_ * w_) == 0 and (u_ * (u_ + w_)).is_positive
     and sp.expand(-(x - x1) * (x - x2) - (f - t)) == 0,
     "Trampa: para todo t de (2) y todo x < x1, f(x) − t = −(x − x1)(x − x2) = −u(u + w) < 0 con u = x1 − x > 0 y "
     "w = x2 − x1 = √(1 − 4t) ≥ 0: los puntos con x < x1 tienen f(x) < t y están fuera de A")
V.ok(all(f.subs(x, xx) < tt for tt in (R(1, 16), R(3, 16)) for xx in (x1.subs(t, tt) / 2, x1.subs(t, tt) * R(9, 10))),
     "Trampa, ilustración en t = 1/16 y t = 3/16: los puntos con 0 ≤ x < x1 tienen f(x) < t")
V.ok(2 * sp.pi * xg * S_A == Vy != disco_x2, "Trampa, comprobación: Pappus da π/6 ≠ 17π/96")

# =============================================================================================
# 4. Reglas (Lo que te llevas)
# =============================================================================================
kk = sp.Symbol("kk", nonzero=True, real=True)
V.ok(sp.factor(sp.integrate(sp.expand((kk * (x - p) * (qq - x))**2), (x, p, qq)) - kk**2 * h**5 / 30) == 0,
     "regla 1: para k ≠ 0 cualquiera (también negativo), π∫ g² = πk²(q − p)⁵/30")
# regla 1, hipótesis p < q: con p = 1 y q = 0 (k = 1) la región es la de y = x(1 − x), de volumen π/30, pero la fórmula
# πk²(q − p)⁵/30 da −π/30 (la potencia impar de q − p cambia de signo)
P1, Q1 = 1, 0
formula_inv = (sp.pi * kk**2 * (q - p)**5 / 30).subs({kk: 1, p: P1, q: Q1})
vol_real = sp.pi * sp.integrate(sp.expand((1 * (x - P1) * (Q1 - x))**2), (x, min(P1, Q1), max(P1, Q1)))
V.ok(formula_inv == -sp.pi / 30 and vol_real == sp.pi / 30 and formula_inv != vol_real
     and sp.simplify(formula_inv + vol_real) == 0,
     "regla 1, hipótesis p < q: con p = 1 y q = 0 (k = 1), πk²(q − p)⁵/30 = −π/30, mientras que el volumen "
     "π∫₀¹ x²(1 − x)² dx es π/30: la fórmula exige p < q")
# regla 3, hipótesis k > 0: con k = −1 la región queda bajo el eje y sus alturas son [−1/4, 0]
gneg = -x * (1 - x)
V.ok(sp.calculus.util.function_range(gneg, x, Iv(0, 1)) == Iv(-R(1, 4), 0),
     "regla 3, hipótesis k > 0: con k = −1 la región está bajo el eje x (alturas [−1/4, 0]) y y = 1/8 no la corta")
V.ok(interior_t(R(1, 4)) == sp.EmptySet and interior_t(0) == sp.EmptySet
     and all(interior_t(tt) != sp.EmptySet for tt in (R(1, 100), R(1, 8), R(6, 25))),
     "regla 3, ilustración con k = 1, p = 0, q = 1 (el caso general está probado en la generalización): sin el borde, "
     "t = 0 y t = 1/4 no tocan el interior y los t intermedios sí")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
PRA = (CARPETA / "practica.tex").read_text(encoding="utf-8")
V.ok("$y = x(2 - x)$" in PRA and "boundary included" in PRA,
     "gemela: la función es y = x(2 − x) y el enunciado declara la región cerrada (boundary included)")
fg = x * (2 - x)
pos_g = sp.solve_univariate_inequality(fg >= 0, x, relational=False)
V.ok(sorted(sp.solve(fg, x)) == [0, 2] and pos_g == Iv(0, 2),
     "gemela: raíces 0 y 2, región en [0, 2], toda en x ≥ 0 (se conserva la propiedad que aprovechan las capas)")
Vxg = sp.pi * sp.integrate(fg**2, (x, 0, 2))
cubre("respuestas", Vxg == R(16, 15) * sp.pi and sp.expand(fg**2) == 4 * x**2 - 4 * x**3 + x**4,
      "gemela (1): π∫₀² x²(2 − x)² dx = 16π/15",
      "\\Ini{V_x}{= \\pi\\int_0^2 x^2(2 - x)^2\\,dx")
V.confirmar("respuestas", "V_x", Vxg)
altg = alturas(fg, 0, 2)
cubre("respuestas", sp.expand(fg - (-(x - 1)**2 + 1)) == 0 and altg == Iv(0, 1) and sp.solve(sp.diff(fg, x), x) == [1],
      "gemela (2): f = −(x − 1)² + 1, en [0, 2] 0 ≤ f ≤ 1 con máximo 1 en x = 1",
      "\\M{f(x) = -(x - 1)^2 + 1}: en $[0, 2]$")
cubre("respuestas", altg.contains(0) == sp.true and altg.contains(1) == sp.true
      and interior_t(1, fg, 0, 2) == sp.EmptySet and interior_t(R(1, 2), fg, 0, 2) != sp.EmptySet,
      "gemela (2): la recta y = t corta A cerrada si y solo si 0 ≤ t ≤ 1",
      "La recta $y = t$ corta $A$ si y solo si")
Vyg, x1g, x2g = vol_coronas(fg, 0, 2)
cubre("respuestas", sp.expand(-(fg - t) - (x**2 - 2 * x + t)) == 0,
      "gemela (3): x(2 − x) = t ⇔ x² − 2x + t = 0", "x(2 - x) = t \\iff x^2 - 2x + t = 0")
V.confirmar("respuestas", "x_1", x1g)
V.confirmar("respuestas", "x_2", x2g)
cubre("respuestas", sp.solve_univariate_inequality(1 - t >= 0, t, relational=False).is_superset(altg)
      and sp.simplify(x2g - x1g - 2 * sp.sqrt(1 - t)) == 0,
      "gemela (3): 1 − t ≥ 0 para todo t de (2): las raíces x1 ≤ x2 son reales",
      "x_1 = 1 - \\sqrt{1 - t}, \\qquad x_2")
cubre("respuestas", sp.simplify(x1g + x2g - 2) == 0 and sp.simplify(x2g - x1g - 2 * sp.sqrt(1 - t)) == 0,
      "gemela (3): x1 + x2 = 2 y x2 − x1 = 2√(1 − t)", "x_1 + x_2 = 2, \\qquad x_2 - x_1 = 2\\sqrt{1 - t}")
cubre("respuestas", sp.simplify(sp.pi * (x2g + x1g) * (x2g - x1g) - 4 * sp.pi * sp.sqrt(1 - t)) == 0,
      "gemela (3): corona de área 4π√(1 − t)", "Corona de radios $x_1$ y $x_2$")
Vyg_capas = 2 * sp.pi * sp.integrate(x * fg, (x, 0, 2))
V.ok(Vyg == Vyg_capas == R(8, 3) * sp.pi, "gemela (3): por coronas y por capas, 8π/3")
V.confirmar("respuestas", "V_y", Vyg)
cubre("respuestas", Vyg_capas == R(8, 3) * sp.pi and sp.expand(x * fg) == 2 * x**2 - x**3,
      "gemela: comprobación por capas, 2π∫₀² (2x² − x³) dx = 8π/3", "por capas:")
d2g = sp.integrate(sp.pi * sp.expand(x2g**2), (t, 0, 1))
d1g = sp.integrate(sp.pi * sp.expand(x1g**2), (t, 0, 1))
V.ok(sp.simplify(d2g - R(17, 6) * sp.pi) == 0 and sp.simplify(d1g - sp.pi / 6) == 0
     and sp.simplify(d2g - d1g - Vyg) == 0
     and all(fg.subs(x, xx) < tt for tt in (R(1, 4), R(3, 4)) for xx in (x1g.subs(t, tt) / 2, x1g.subs(t, tt) * R(9, 10))),
     "gemela, «Si se obtuvo 17π/6»: π∫ x2² dt = 17π/6 es el disco de radio x2; los puntos con x < x1 quedan fuera "
     "de A y falta restar π∫ x1² dt = π/6")
V.clave_ajena([Vxg, intervalo_tex(altg), Vyg])

# =============================================================================================
# 6. Figura (figuras/solucion.tex)
# =============================================================================================
FIG = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
num = r"(-?[\d.]+)"
opc = {kk_: float(re.search(rf"\b{kk_}={num}", FIG).group(1)) for kk_ in ("xmin", "xmax", "ymin", "ymax")}
esc_x = float(re.search(rf"\bx={num}mm", FIG).group(1))
puntos = [(sp.nsimplify(m.group(1)), sp.nsimplify(m.group(2)))
          for m in re.finditer(rf"\\fill\[color=azul\] \(axis cs:{num},{num}\) circle", FIG)]
nivel = sp.nsimplify(re.search(r"samples=2\] \{(" + r"[\d.]+" + r")\};\n% guías", FIG).group(1))
elipses = [(sp.nsimplify(a), sp.nsimplify(c), sp.nsimplify(b)) for a, c, b in
           re.findall(r"\(\{([\d.]+)\*cos\(\\s\)\}, \{([\d.]+)\+([\d.]+)\*sin\(\\s\)\}\)", FIG)]
seg = re.search(r"color=azul, domain=([\d.]+):([\d.]+), samples=2\] \{([\d.]+)\}", FIG)
x1f, x2f, tf = (sp.nsimplify(v) for v in seg.groups())
V.ok(nivel == tf == R(3, 16) and x1f == x1.subs(t, tf) == R(1, 4) and x2f == x2.subs(t, tf) == R(3, 4),
     "figura y pie: la recta y = t con t = 3/16 corta A en el segmento de x1 = 1/4 a x2 = 3/4 (raíces de f = 3/16)")
V.ok(sorted(puntos) == sorted([(R(1, 2), f.subs(x, R(1, 2))), (x1f, tf), (x2f, tf)]),
     "figura: los puntos marcados son el vértice (1/2, 1/4) y los extremos del segmento, todos en la parábola")
V.ok(len(elipses) == 3 and {(a, c) for a, c, _ in elipses[:2]} == {(x2f, tf), (x1f, tf)}
     and all(abs(b / a - R(45, 1000)) < R(1, 10**6) for a, _, b in elipses[:2]),
     "figura: las dos elipses de la corona tienen centro (0, 3/16) y semiejes x2 y x1 (perspectiva 0.045)")
V.ok("{-x*(1+x)}" in FIG and sp.expand(-x * (1 + x) - f.subs(x, -x)) == 0 and "domain=-1:0" in FIG,
     "figura y pie: la curva discontinua es y = −x(1 + x) en [−1, 0], la reflexión de la parábola respecto del eje y")
V.ok(FIG.count("{x*(1-x)}") == 2 and "domain=0:1, samples=100" in FIG,
     "figura: la parábola y la región trazadas son y = x(1 − x) en [0, 1]")
marcas = puntos + [(R(1), 0), (0, R(1, 4)), (R(23, 20), tf)]
V.ok(all(opc["xmin"] <= float(a) <= opc["xmax"] and opc["ymin"] <= float(b) <= opc["ymax"] for a, b in marcas),
     "figura: puntos, marcas y rótulos dentro de la ventana")
ancho = (opc["xmax"] - opc["xmin"]) * esc_x + 6.9
V.ok(ancho <= 41.9, f"figura: ejes de {(opc['xmax'] - opc['xmin']) * esc_x:.1f} mm más 6.9 mm de rótulos = "
     f"{ancho:.1f} mm ≤ 41.9 mm de la columna lateral")

V.fin()
