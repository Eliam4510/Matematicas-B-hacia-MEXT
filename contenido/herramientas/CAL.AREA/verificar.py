"""Verificación de la Herramienta «Área entre curvas» (CAL.AREA).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py. Cubre:
  · la demostración (traslación, linealidad, max/min) con funciones genéricas y con ejemplos,
    y el resultado contra un cálculo independiente del área (franjas horizontales);
  · cada ejemplo de «Cuándo sirve» y «Cuándo no sirve» (fórmula de 1/6, cero doble, arco de circunferencia,
    franjas horizontales, área neta, forma paramétrica);
  · las remisiones a oficiales, contra su clave oficial de datos/problemas.csv;
  · la figura (recta y parábola, cortes en x = −1 y x = 2).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, y, s, u, k = V.simbolos("x y s u k")
a, b = V.simbolos("a b")
_csv = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
f, g = sp.Function("f"), sp.Function("g")

# =============================================================================================
# 1. Resultado y demostración
# =============================================================================================
# 1.1 Teorema de Weierstrass + traslación: con s = |mín g|, g + s ≥ 0 (ejemplo con g = x² − 3x en [0, 2], mínimo −9/4)
g_ej = x**2 - 3 * x
m_ej = min(g_ej.subs(x, sp.Rational(3, 2)), g_ej.subs(x, 0), g_ej.subs(x, 2))
s_ej = abs(m_ej)
V.ok(m_ej == sp.Rational(-9, 4) and sp.expand(g_ej + s_ej - (x - sp.Rational(3, 2))**2) == 0,
     "g = x² − 3x tiene mínimo −9/4 en [0, 2]; con s = |m| = 9/4, g + s = (x − 3/2)² ≥ 0",
     en=("herramienta", r"con $s = \lvert m \rvert$, $g + s \ge 0$"))

# 1.2 Para varios pares f ≥ g en [lo, hi]: con s = |mín g|, g + s ≥ 0 y f + s ≥ g + s; el área de la región trasladada,
# contada en una malla (independiente de la integral), coincide con ∫(f + s) − ∫(g + s) = ∫(f − g)
import numpy as np  # noqa: E402
pares = [(x + 2, x**2, -1, 2), (sp.sin(x) + 3, sp.cos(x), 0, sp.pi), (sp.exp(x), 1 + x, -1, 1), (x**3, x**3 - 4, 0, 1),
         (sp.Integer(-1), sp.Integer(-3), 0, 2)]
for ff_, gg_, lo, hi in pares:
    xs = np.linspace(float(lo), float(hi), 4001)
    fv = np.array([float(sp.N(ff_.subs(x, v))) for v in xs[::40]])
    gv = np.array([float(sp.N(gg_.subs(x, v))) for v in xs[::40]])
    s_num = abs(min(gv.min(), 0.0))
    ok_orden = bool(np.all(fv >= gv - 1e-12) and np.all(gv + s_num >= -1e-12) and np.all(fv + s_num >= gv + s_num - 1e-12))
    # malla: celdas (x, y) con g + s ≤ y ≤ f + s
    fx = np.array([float(sp.N(ff_.subs(x, v))) for v in xs]) + s_num
    gx = np.array([float(sp.N(gg_.subs(x, v))) for v in xs]) + s_num
    ymax = float(fx.max()) + 0.5
    ny = 4000
    ys = (np.arange(ny) + 0.5) * ymax / ny
    dx = (float(hi) - float(lo)) / (len(xs) - 1)
    cuenta = 0.0
    for fi, gi in zip(fx, gx):
        cuenta += (np.count_nonzero((ys >= gi) & (ys <= fi))) * (ymax / ny) * dx
    A_exacta = sp.integrate(ff_ + s, (x, lo, hi)) - sp.integrate(gg_ + s, (x, lo, hi))
    V.ok(ok_orden and abs(cuenta - float(A_exacta.subs(s, 0))) < 2e-2
         and sp.simplify(A_exacta - sp.integrate(ff_ - gg_, (x, lo, hi))) == 0
         and sp.simplify(sp.integrate(ff_ + s, (x, lo, hi)) - (sp.integrate(ff_, (x, lo, hi)) + s * (hi - lo))) == 0,
         f"f = {ff_}, g = {gg_} en [{lo}, {hi}]: con s = {sp.nsimplify(s_num, rational=True)}, g + s ≥ 0, f + s ≥ g + s, "
         f"el área contada en malla ≈ {cuenta:.3f} = ∫(f + s) − ∫(g + s) = ∫(f − g) = {A_exacta.subs(s, 0)} y ∫(f + s) = ∫f + s(b − a)",
         en=[("herramienta", r"$f + s \ge g + s \ge 0$"),
             ("herramienta", r"\Ini{A}{= \int_a^b (f + s)\,dx - \int_a^b (g + s)\,dx}"),
             ("herramienta", r"\int_a^b f\,dx + s(b - a) - \int_a^b g\,dx - s(b - a)"),
             ("herramienta", r"\Sig{= \int_a^b (f - g)\,dx}")])

# 1.3 max − min = |f − g| (reales): max = (p + q + |p − q|)/2 y min = (p + q − |p − q|)/2
p_, q_ = V.simbolos("p_ q_")
V.ok(sp.simplify(sp.Max(p_, q_).rewrite(sp.Abs) - sp.Min(p_, q_).rewrite(sp.Abs) - sp.Abs(p_ - q_)) == 0
     and sp.simplify((sp.Max(x + 2, x**2) - sp.Min(x + 2, x**2) - sp.Abs(x + 2 - x**2)).subs(x, sp.Rational(7, 3))) == 0
     and sp.simplify((sp.Max(x + 2, x**2) - sp.Min(x + 2, x**2) - sp.Abs(x + 2 - x**2)).subs(x, sp.Rational(1, 2))) == 0
     and sp.Max(x + 2, x**2).subs(x, 3) == 9 and sp.Max(x + 2, x**2).subs(x, 0) == 2,
     "max(f, g) − min(f, g) = |f − g| (genérico, y con f = x + 2, g = x² a ambos lados del corte x = 2)",
     en=("herramienta", r"\max(f, g) \ge \min(f, g)"))

# 1.4 Resultado: área calculada por dos caminos independientes (figura: f = x + 2, g = x², cortes −1 y 2)
ff, gg = x + 2, x**2
cortes = sorted(sp.solve(sp.Eq(ff, gg), x))
V.ok(cortes == [-1, 2] and ff.subs(x, sp.Rational(1, 2)) > gg.subs(x, sp.Rational(1, 2)),
     "figura: f = x + 2 y g = x² se cortan en x = −1 y x = 2, y f > g entre ambos (se evalúa en 1/2)")
A_vert = sp.integrate(ff - gg, (x, -1, 2))
# franjas horizontales: y ∈ [0, 1], x entre −√y y √y; y ∈ [1, 4], x entre y − 2 y √y
yy = sp.Symbol("yy", positive=True)
A_hor = sp.integrate(2 * sp.sqrt(yy), (yy, 0, 1)) + sp.integrate(sp.sqrt(yy) - (yy - 2), (yy, 1, 4))
V.ok(A_vert == sp.Rational(9, 2) and sp.simplify(A_hor - A_vert) == 0,
     "área entre y = x + 2 e y = x²: 9/2 por franjas verticales y por franjas horizontales (independiente)")
# Resultado: no hace falta positividad: f = −1, g = −3 en [0, 2] da el rectángulo 2 × 2
V.ok(sp.integrate(sp.Integer(-1) - sp.Integer(-3), (x, 0, 2)) == 4 and 2 * (3 - 1) == 4,
     "aunque f = −1 y g = −3 son negativas, ∫(f − g) = 4 es el área del rectángulo de 2 × 2 entre ambas")
# Resultado: entre dos cortes consecutivos f − g no cambia de signo: ejemplo f − g = x + 2 − x² = −(x + 1)(x − 2)
dif = sp.factor(ff - gg)
V.ok(sp.expand(dif + (x + 1) * (x - 2)) == 0 and all((ff - gg).subs(x, sp.Rational(j, 10)) > 0 for j in range(-9, 20)),
     "f − g = −(x + 1)(x − 2) > 0 en (−1, 2): no cambia de signo entre dos cortes consecutivos")

# =============================================================================================
# 2. Cuándo sirve
# =============================================================================================
# 2.1 Fórmula de 1/6: si f − g = k(x − a)(x − b), a < b, ∫|f − g| = |k|(b − a)³/6 (con k de cualquier signo)
ap, bp = sp.symbols("ap bp", real=True)
kp = sp.Symbol("kp", real=True, nonzero=True)
I6 = sp.integrate(kp * (x - ap) * (x - bp), (x, ap, bp))
V.ok(sp.simplify(I6 + kp * (bp - ap)**3 / 6) == 0
     and all(sp.simplify(sp.integrate(sp.Abs(kv * (x - 1) * (x - 4)), (x, 1, 4)) - abs(kv) * 27 / 6) == 0
             for kv in (sp.Rational(1, 2), -2, 3, sp.Rational(-5, 3))),
     "∫ₐᵇ k(x − a)(x − b) dx = −k(b − a)³/6, de modo que el área es |k|(b − a)³/6 (simbólico y con k de ambos signos)")
# 2.2 B2017-2 (1): parábola y recta que se cortan en (a, a²) y (b, b²): área (b − a)³/6, clave oficial
V.ok(sp.simplify(sp.integrate((x * (a + b) - a * b) - x**2, (x, a, b)) - (b - a)**3 / 6) == 0
     and r"\dfrac{1}{6}(b-a)^{3}" in _csv["B2017-2"]["clave"],
     "cita B2017-2: la recta por (a, a²) y (b, b²) y la parábola y = x² encierran (b − a)³/6 (clave oficial)")
# 2.3 B2025-2 (1): C₂: y = −2x² + 3 y la tangente l: y = 2x + 3/2 (a = 3): área 8/3 (clave)
C1 = sp.log(2 * x) + sp.Rational(5, 2)
l25 = sp.expand(sp.diff(C1, x).subs(x, sp.Rational(1, 2)) * (x - sp.Rational(1, 2)) + C1.subs(x, sp.Rational(1, 2)))
C2_ = -2 * x**2 + 3
r25 = sorted(sp.solve(sp.Eq(l25, C2_), x))
V.ok(l25 == 2 * x + sp.Rational(3, 2) and r25 == [-sp.Rational(3, 2), sp.Rational(1, 2)]
     and sp.integrate(C2_ - l25, (x, r25[0], r25[1])) == sp.Rational(8, 3)
     and sp.simplify(sp.Abs(-2) * (r25[1] - r25[0])**3 / 6 - sp.Rational(8, 3)) == 0
     and r"\dfrac{8}{3}" in _csv["B2025-2"]["clave"],
     "cita B2025-2 (1): la tangente a C₁ en x = 1/2 es y = 2x + 3/2; con C₂: y = −2x² + 3 encierra 8/3 = 2·2³/6 (clave oficial)")
# 2.4 B2019-3 (3): ∫₋₁⁰ |e^x − (1 + x)| dx es el área entre las dos gráficas (e^x ≥ 1 + x), clave oficial 1/2 − 1/e
fq = sp.exp(x) - (1 + x)
V.ok(sp.integrate(fq, (x, -1, 0)) == sp.Rational(1, 2) - sp.exp(-1)
     and all(float(fq.subs(x, sp.Rational(j, 10))) >= 0 for j in range(-10, 1))
     and r"\dfrac{1}{2} - \dfrac{1}{e}" in _csv["B2019-3"]["clave"]
     and "|f(x) - g(x)|" in _csv["B2019-3"]["enunciado"],
     "cita B2019-3 (3): el enunciado integra |f − g| entre e^x y 1 + x; e^x ≥ 1 + x y el área es 1/2 − 1/e (clave oficial)")
# 2.5 Eje x y curva: B2013-2 (F = x³ − 2x² + x − a, a ≠ 0 ⇒ a = 2; f = F′ = (3x − 1)(x − 1) < 0 entre 1/3 y 1; área = −∫f = 4/27)
a13 = sp.Symbol("a13")
sol_a = [r for r in sp.solve(sp.Eq((x**3 - 2 * x**2 + x - a13).subs(x, a13), 0), a13) if r != 0]
F13 = x**3 - 2 * x**2 + x - sol_a[0]
f13 = sp.diff(F13, x)
V.ok(sol_a == [2] and sp.factor(f13) == (3 * x - 1) * (x - 1) and f13.subs(x, sp.Rational(2, 3)) < 0
     and sp.integrate(-f13, (x, sp.Rational(1, 3), 1)) == sp.Rational(4, 27) and r"\dfrac{4}{27}" in _csv["B2013-2"]["clave"],
     "cita B2013-2: f = F′ = (3x − 1)(x − 1) es una parábola bajo el eje entre 1/3 y 1 y el área es −∫f = 4/27 (clave oficial)")
# 2.6 Cero doble: f = k(x − p)²(x − q): tiene el signo de k(x − q) fuera de p, así que no cambia de signo en p
pp, qq, kk = sp.symbols("pp qq kk", real=True)
cub = kk * (x - pp)**2 * (x - qq)
cub_ej = cub.subs({kk: 2, pp: 1, qq: 3})
sg = lambda v: sp.sign(cub_ej.subs(x, v))
V.ok(sp.simplify(cub / (x - pp)**2 - kk * (x - qq)) == 0
     and sg(sp.Rational(9, 10)) == sg(sp.Rational(11, 10)) == -1          # alrededor del cero doble p = 1: mismo signo
     and sg(sp.Rational(29, 10)) == -1 and sg(sp.Rational(31, 10)) == 1,   # alrededor del cero simple q = 3: cambia
     "k(x − p)²(x − q)/(x − p)² = k(x − q): el cero doble p no cambia el signo (2(x − 1)²(x − 3) < 0 a ambos lados de 1) y el simple q sí lo cambia")
# B2015-3: f = x³ − 4x² + ax + b con a = −3, b = 18 es (x − 3)²(x + 2): cero doble en 3, simple en −2; área acotada entre ambos
f15 = x**3 - 4 * x**2 - 3 * x + 18
V.ok(sp.expand(f15 - (x - 3)**2 * (x + 2)) == 0 and sp.integrate(f15, (x, -2, 3)) == sp.Rational(625, 12)
     and f15.subs(x, 0) > 0 and f15.subs(x, 4) > 0 and f15.subs(x, -3) < 0
     and r"\dfrac{625}{12}" in _csv["B2015-3"]["clave"],
     "cita B2015-3: la cúbica es (x − 3)²(x + 2), con cero doble en 3 y simple en −2, y sobre (−2, 3) es positiva: la región acotada está entre ambos (clave oficial)")
# 2.7 B2010-7: eje, curva y recta; el trozo derecho es un triángulo
t10 = sp.E
m10 = -(sp.E / 2) * (x - t10) + 2
x_m = sp.solve(sp.Eq(m10, 0), x)[0]
V.ok(m10.subs(x, t10) == 2 * sp.log(t10) and sp.simplify(x_m - (sp.E + 4 / sp.E)) == 0
     and sp.simplify(sp.integrate(2 * sp.log(x), (x, 1, sp.E)) + sp.Rational(1, 2) * (x_m - t10) * 2 - (2 + 4 / sp.E)) == 0
     and "2 | 4" in _csv["B2010-7"]["clave"],
     "cita B2010-7: la recta m pasa por P(e, 2) de la curva, corta el eje en e + 4/e y el trozo de la derecha es un triángulo de base 4/e y altura 2 (clave oficial: F = 2, G = 4)")
# 2.8 Arco de circunferencia: ∫₋ᵤᵘ √(r² − x²) dx = r² arcsin(u/r) + u√(r² − u²)
rr = sp.Symbol("rr", positive=True)
uu = sp.Symbol("uu", positive=True)
Fsec = rr**2 * sp.asin(uu / rr) + uu * sp.sqrt(rr**2 - uu**2)
V.ok(sp.simplify(sp.diff(Fsec, uu) - 2 * sp.sqrt(rr**2 - uu**2)) == 0 and Fsec.subs(uu, 0) == 0
     and sp.simplify(Fsec.subs({rr: 1, uu: 1}) - sp.pi / 2) == 0,
     "d/du [r² arcsin(u/r) + u√(r² − u²)] = 2√(r² − u²), se anula en u = 0 y vale πr²/2 en u = r: es ∫₋ᵤᵘ √(r² − x²) dx")
# B2018-2: círculo de centro (0, 3/4) y radio √2/2: con la fórmula, ∫(3/4 − √(1/2 − x²) − x²) de −1/2 a 1/2 = 5/12 − π/8 (clave oficial)
r18, u18 = sp.sqrt(sp.Rational(1, 2)), sp.Rational(1, 2)
sec18 = Fsec.subs({rr: r18, uu: u18})
A18 = sp.Rational(3, 4) * 1 - sec18 - sp.integrate(x**2, (x, -u18, u18))
V.ok(sp.simplify(A18 - (sp.Rational(5, 12) - sp.pi / 8)) == 0 and r"\dfrac{5}{12} - \dfrac{1}{8}\pi" in _csv["B2018-2"]["clave"]
     and "circle" in _csv["B2018-2"]["enunciado"] and "parabola" in _csv["B2018-2"]["enunciado"],
     "cita B2018-2: la frontera es un arco de circunferencia y la fórmula del sector más triángulos reproduce la clave oficial 5/12 − π/8")
# 2.9 Franjas horizontales: x = y² y x = 2 − y
yv = sp.Symbol("yv", real=True)
cy = sorted(sp.solve(sp.Eq(yv**2, 2 - yv), yv))
A_h = sp.integrate((2 - yv) - yv**2, (yv, cy[0], cy[1]))
A_v = sp.integrate(2 * sp.sqrt(x), (x, 0, 1)) + sp.integrate((2 - x) + sp.sqrt(x), (x, 1, 4))
V.ok(cy == [-2, 1] and A_h == sp.Rational(9, 2) and sp.simplify(A_v - A_h) == 0,
     "x = y² y x = 2 − y se cortan en y = −2 y y = 1: ∫(2 − y − y²) dy = 9/2 en una integral; por franjas verticales, dos integrales (partidas en x = 1), mismo valor",
     en=("herramienta", r"\int_{-2}^{1} (2 - y - y^2)\,dy = \frac{9}{2}"))
# Con franjas verticales el techo cambia en x = 1: la parábola x = y² (y = √x) llega hasta su punto (1, 1) de corte con la recta
V.ok(sp.solve(sp.Eq(sp.sqrt(x), 2 - x), x) == [1] and all(sp.sqrt(sp.Rational(j, 10)) > 2 - sp.Rational(j, 10) for j in range(11, 40))
     and all(sp.sqrt(sp.Rational(j, 10)) < 2 - sp.Rational(j, 10) for j in range(1, 10)),
     "con franjas verticales el techo es y = √x hasta x = 1 y la recta y = 2 − x desde x = 1: se parte en x = 1")
# 2.10 Comprobación: área no negativa; con f y g intercambiadas sale −9/2
V.ok(sp.integrate(gg - ff, (x, -1, 2)) == -sp.Rational(9, 2) < 0,
     "comprobación: restando al revés (g − f) el área sale −9/2 < 0")

# =============================================================================================
# 3. Cuándo no sirve
# =============================================================================================
# 3.1 Área neta frente a área
neto = sp.integrate(x - x**3, (x, -1, 1))
area_real = sp.integrate(x - x**3, (x, 0, 1)) + sp.integrate(x**3 - x, (x, -1, 0))
V.ok(neto == 0 and area_real == sp.Rational(1, 2) and sp.integrate(sp.Abs(x - x**3), (x, -1, 1)) == sp.Rational(1, 2)
     and sorted(sp.solve(sp.Eq(x, x**3), x)) == [-1, 0, 1],
     "y = x e y = x³ se cortan en −1, 0 y 1: ∫₋₁¹ (x − x³) dx = 0 (área neta) y las dos regiones suman 1/2",
     en=("herramienta", r"\int_{-1}^1 (x - x^3)\,dx = 0"))
# 3.2 Fórmula de 1/6 no vale con un cero doble
V.ok(sp.integrate(x**2 - x**3, (x, 0, 1)) == sp.Rational(1, 12) and sp.Rational(1, 6) * (1 - 0)**3 == sp.Rational(1, 6)
     and sp.factor(x**2 - x**3) == -x**2 * (x - 1) and sp.Rational(1, 12) != sp.Rational(1, 6)
     and sp.Rational(1, 2)**2 > sp.Rational(1, 2)**3,
     "entre y = x² e y = x³, de 0 a 1, x² − x³ = x²(1 − x) tiene cero doble y el área es 1/12 ≠ 1/6 (x² ≥ x³ en [0, 1])")
# 3.3 Cambio de variable y necesidad del valor absoluto si y cambia de signo
th = sp.Symbol("th", nonnegative=True)
xt, yt = th**2, th - 1
parametrica = sp.integrate(-yt * sp.diff(xt, th), (th, 0, 1)) + sp.integrate(yt * sp.diff(xt, th), (th, 1, 2))
y_cartesiana = sp.sqrt(x) - 1
cartesiana = sp.integrate(-y_cartesiana, (x, 0, 1)) + sp.integrate(y_cartesiana, (x, 1, 4))
con_signo = sp.integrate(yt * sp.diff(xt, th), (th, 0, 2))
V.ok(parametrica == cartesiana == 2 and con_signo == sp.Rational(4, 3),
     "para x(θ) = θ², y(θ) = θ − 1, de 0 a 2, el área en ambos sistemas es 2 y la integral con signo es 4/3")

# =============================================================================================
# 4. Figura (figuras/herramienta.tex): f = x + 2, g = x², a = −1, b = 2; ventana x ∈ [−1.6, 2.7], y ∈ [−0.3, 5]
# =============================================================================================
V.ok(ff.subs(x, -1) == gg.subs(x, -1) == 1 and ff.subs(x, 2) == gg.subs(x, 2) == 4,
     "figura: los puntos huecos (−1, 1) y (2, 4) son los cortes de f y g")
V.ok(all(-1.6 <= xx <= 2.7 for xx in (-1.4, 2.55, 2.2)) and ff.subs(x, sp.Rational(51, 20)) <= 5
     and gg.subs(x, sp.Rational(11, 5)) <= 5,
     "figura: la recta (hasta x = 2.55, y = 4.55) y la parábola (hasta x = 2.2, y = 4.84) caben en la ventana")
V.ok((ff.subs(x, sp.Rational(1, 2)), gg.subs(x, sp.Rational(1, 2))) == (sp.Rational(5, 2), sp.Rational(1, 4)),
     "figura: el segmento azul en x = 1/2 va de g = 0.25 a f = 2.5 y mide f(x) − g(x)")

V.fin()
