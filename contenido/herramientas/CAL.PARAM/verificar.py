"""Verificación de la Herramienta «Curvas paramétricas: área y volumen» (CAL.PARAM).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py. Como la demostración usa funciones genéricas
(x(θ), y(θ), g), los renglones no se comprueban solos: cada uno se cubre con una comprobación explícita
que lo cita (en=...). Cubre:
  · la pendiente (símbolos genéricos, dos curvas con inversa explícita y la curva de la figura);
  · el área y el volumen: fórmula paramétrica frente a ∫ g dx, con tres curvas y, para la de la figura,
    con la inversión numérica de x(θ) (cálculo independiente de la integral en θ);
  · cada contraejemplo de «Cuándo no sirve» y cada ejemplo de «Cuándo sirve» (incluido el punto singular
    x' = y' = 0, donde el cociente se sustituye por su límite: x = θ², y = θ³ da tangente horizontal y
    x = θ³, y = θ² da |y'/x'| → ∞, tangente vertical);
  · la remisión a MEXT 2020 · Sección 3, contra su clave oficial;
  · la figura (curva, extremos, franja y ventana).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import numpy as np  # noqa: E402

V = Item(__file__)
th, = V.simbolos("theta")
x, = V.simbolos("x")
_csv = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
pi = sp.pi
TEXTO = " ".join((V.carpeta / "herramienta.tex").read_text(encoding="utf-8").split())   # para anclar las frases sin fórmulas


def I(f, a, b):
    """Integral definida exacta en θ (o en x)."""
    return sp.simplify(sp.integrate(f, (th, a, b)))


# =============================================================================================
# 1. Pendiente
# =============================================================================================
# 1.1 Cadena genérica: x(θ(x)) = x da x'(θ)·θ'(x) = 1; y(θ(x)) tiene derivada y'(θ)·θ'(x) = y'/x'
Xp, Yp, dth = V.simbolos("Xp Yp dth")
sol_dth = sp.solve(sp.Eq(Xp * dth, 1), dth)
V.ok(sol_dth == [1 / Xp] and sp.simplify(Yp * sol_dth[0] - Yp / Xp) == 0,
     "x(θ(x)) = x ⇒ x'(θ)θ'(x) = 1, es decir θ'(x) = 1/x'(θ), y la regla de la cadena da dy/dx = y'(θ)θ'(x) = y'/x'",
     en=[("herramienta", r"\M{\theta'(x) = \dfrac{1}{x'(\theta)}}"),
         ("herramienta", r"\dfrac{d}{dx}\,y\bigl(\theta(x)\bigr)"),
         ("herramienta", r"\Sig{= \dfrac{y'(\theta)}{x'(\theta)}}")])

# 1.2 Dos curvas con inversa explícita: dy/dx por los dos caminos
#   a) x = θ², y = θ³ (θ > 0):  y = x^{3/2}
tp = sp.Symbol("tp", positive=True)
for nombre, xt, yt, gx, th_de_x in [("x = θ², y = θ³", tp**2, tp**3, x**sp.Rational(3, 2), sp.sqrt(x)),
                                    ("x = e^θ, y = θ²", sp.exp(tp), tp**2, sp.log(x)**2, sp.log(x))]:
    p1 = sp.diff(yt, tp) / sp.diff(xt, tp)
    V.ok(sp.simplify(sp.diff(gx, x).subs(x, xt) - p1) == 0
         and sp.simplify(gx.subs(x, xt) - yt) == 0 and sp.simplify(th_de_x.subs(x, xt) - tp) == 0,
         f"{nombre}: dy/dx = y'/x' coincide con la derivada de y = g(x)")

# 1.3 Figura (x = θ + ½ sin θ, y = 11/5 sin θ): derivada numérica de y(x⁻¹(x)) frente a y'/x'
xf = lambda t: t + 0.5 * np.sin(t)          # noqa: E731
yf = lambda t: 2.2 * np.sin(t)              # noqa: E731
def theta_de_x(xv, a=0.0, b=np.pi, it=80):
    for _ in range(it):
        m = (a + b) / 2
        if xf(m) < xv:
            a = m
        else:
            b = m
    return (a + b) / 2
t0 = 0.9
h = 1e-5
num = (yf(theta_de_x(xf(t0) + h)) - yf(theta_de_x(xf(t0) - h))) / (2 * h)
exacta = (2.2 * np.cos(t0)) / (1 + 0.5 * np.cos(t0))
V.ok(abs(num - exacta) < 1e-6, f"curva de la figura: la derivada numérica de y(x⁻¹(x)) en θ = 0.9 ({num:.6f}) coincide con y'/x' ({exacta:.6f})")

# =============================================================================================
# 2. Hipótesis: x' > 0 salvo en un número finito de puntos ⇒ x biyectiva y g = y∘x⁻¹ continua
# =============================================================================================
ts = np.linspace(0.4, 2.8, 2001)
x_fig = xf(ts)
V.ok(bool(np.all(1 + 0.5 * np.cos(ts) > 0)) and bool(np.all(np.diff(x_fig) > 0)),
     "figura: x' = 1 + ½ cos θ > 0 en [0.4, 2.8]; x es estrictamente creciente (comprobado en una malla de 2001 puntos)",
     en=("herramienta", r"$x$ es biyectiva de"))
# con ceros aislados de x': x = θ − sin θ en [0, 2π] (la curva de MEXT 2020 · Sección 3): x' = 1 − cos θ ≥ 0, nula solo en los extremos
ceros = sp.solveset(sp.Eq(1 - sp.cos(th), 0), th, sp.Interval(0, 2 * pi))
tt = np.linspace(0, 2 * np.pi, 20001)
V.ok(set(ceros) == {0, 2 * pi} and bool(np.all(np.diff(tt - np.sin(tt)) > 0)),
     "x = θ − sin θ en [0, 2π]: x' = 1 − cos θ se anula solo en 0 y 2π y x sigue siendo estrictamente creciente")

# =============================================================================================
# 3. Área y volumen: ∫ y x' dθ frente a ∫ g dx
# =============================================================================================
# 3.1 x = θ², y = θ³, θ ∈ [0, 2]: g(x) = x^{3/2}, x ∈ [0, 4]
S1 = I(th**3 * sp.diff(th**2, th), 0, 2)
S1_x = sp.integrate(x**sp.Rational(3, 2), (x, 0, 4))
V1 = pi * I(th**6 * sp.diff(th**2, th), 0, 2)
V1_x = pi * sp.integrate(x**3, (x, 0, 4))
V.ok(S1 == sp.Rational(64, 5) == S1_x and V1 == 64 * pi == V1_x,
     "x = θ², y = θ³, 0 ≤ θ ≤ 2: S = ∫θ³·2θ dθ = 64/5 = ∫₀⁴ x^{3/2} dx y V = π∫θ⁶·2θ dθ = 64π = π∫₀⁴ x³ dx")
V.ok(sp.integrate(x**sp.Rational(3, 2), (x, 0, 4)) == sp.Rational(64, 5),
     "∫₀⁴ x^{3/2} dx = 64/5 (el segundo miembro del texto)")

# 3.2 Curva de la figura: ∫ y x' dθ frente a ∫ g(x) dx con g obtenida por inversión numérica de x(θ)
S_par = float(sp.N(sp.Integral(sp.Rational(11, 5) * sp.sin(th) * (1 + sp.cos(th) / 2), (th, sp.Rational(2, 5), sp.Rational(14, 5)))))
V_par = float(sp.N(pi * sp.Integral((sp.Rational(11, 5) * sp.sin(th))**2 * (1 + sp.cos(th) / 2), (th, sp.Rational(2, 5), sp.Rational(14, 5)))))
a_fig, b_fig = xf(0.4), xf(2.8)
xs = np.linspace(a_fig, b_fig, 400001)
tg = np.linspace(0.4, 2.8, 200001)
g_xs = yf(np.interp(xs, xf(tg), tg))      # g(x) = y(x⁻¹(x)), inversión numérica de x(θ)
trapecio = getattr(np, "trapezoid", None) or np.trapz
S_x = float(trapecio(g_xs, xs))
V_x = float(np.pi * trapecio(g_xs**2, xs))
V.ok(abs(S_par - S_x) < 1e-5 and abs(V_par - V_x) < 1e-4 and S_par > 0 and V_par > 0,
     f"curva de la figura: ∫ y x' dθ = {S_par:.5f} frente a ∫ g dx = {S_x:.5f}; π∫ y² x' dθ = {V_par:.5f} frente a π∫ g² dx = {V_x:.5f}",
     en=[("herramienta", r"\Ini{S}{= \int_a^b g(x)\,dx}"),
         ("herramienta", r"\Sig{= \int_\alpha^\beta g\bigl(x(\theta)\bigr)\,x'(\theta)\,d\theta}"),
         ("herramienta", r"\Sig{= \int_\alpha^\beta y(\theta)\,x'(\theta)\,d\theta}"),
         ("herramienta", r"\Ini{V}{= \int_a^b \pi\,g(x)^2\,dx}"),
         ("herramienta", r"\Sig{= \pi \int_\alpha^\beta y(\theta)^2\,x'(\theta)\,d\theta}")])

# 3.3 Disco: el segmento de longitud g gira alrededor del eje y barre un disco de área π g²
gg, rr, ff = V.simbolos("gg rr ff")
gp = sp.Symbol("gp", positive=True)
V.ok(sp.integrate(sp.integrate(rr, (rr, 0, gp)), (ff, 0, 2 * pi)) == pi * gp**2,
     "el segmento de 0 a g barre, al girar 2π, un disco de área ∫∫ r dr dφ = π g²",
     en=("herramienta", r"barre un disco de área"))

# 3.4 Resultado: la figura es una gráfica con y ≥ 0 en todo [0.4, 2.8] y la ventana contiene los puntos marcados
y_fig = yf(ts)
V.ok(bool(np.all(y_fig > 0)) and abs(xf(0.4) - 0.5947) < 5e-5 and abs(yf(0.4) - 0.8567) < 5e-5
     and abs(xf(2.8) - 2.9675) < 5e-5 and abs(yf(2.8) - 0.7370) < 5e-5
     and abs(xf(0.9) - 1.2917) < 5e-5,
     "figura: a = x(0.4) = 0.5947, b = x(2.8) = 2.9675, y(0.4) = 0.8567, y(2.8) = 0.7370; franja desde x = 1.2917 (θ = 0.9) y y > 0")
V.ok(-0.3 < xf(0.4) and xf(2.8) < 3.7 and float(np.max(y_fig)) < 2.9 and abs(float(np.max(y_fig)) - 2.2) < 1e-3
     and 1.2917 + 0.12 < 3.7 and 2.75 < 3.7 and 1.75 + 0.3 < 2.9 and 1.7845 < 2.9,
     "figura: la curva, la franja y el rótulo C caben en la ventana x ∈ [−0.3, 3.7], y ∈ [−0.3, 2.9]")
# la franja cuelga de la curva: su altura es la de la curva en su centro x = 1.3517
tf = np.linspace(0.4, 2.8, 200001)
y_centro = float(np.interp(1.2917 + 0.06, xf(tf), yf(tf)))
V.ok(abs(y_centro - 1.7845) < 5e-4, f"figura: la curva sobre el centro de la franja (x = 1.3517) vale {y_centro:.4f}: altura 1.7845")

# =============================================================================================
# 4. «Cuándo sirve»
# =============================================================================================
# 4.1 MEXT 2020 · Sección 3: tres incisos (pendiente, área, volumen); fórmulas de esta herramienta contra la clave oficial
b20 = _csv["B2020-3"]
xt, yt = th - sp.sin(th), 1 - sp.cos(th)
pend20 = sp.simplify(sp.diff(yt, th) / sp.diff(xt, th))
S20 = sp.simplify(sp.integrate(sp.expand(yt * sp.diff(xt, th)), (th, 0, 2 * pi)))
V20 = sp.simplify(pi * sp.integrate(sp.expand(yt**2 * sp.diff(xt, th)), (th, 0, 2 * pi)))
V.ok(sp.simplify(pend20 - sp.sin(th) / (1 - sp.cos(th))) == 0 and S20 == 3 * pi and V20 == 5 * pi**2
     and r"\dfrac{\sin\theta}{1 - \cos\theta}" in b20["clave"] and r"3\pi" in b20["clave"] and r"5\pi^{2}" in b20["clave"]
     and all(m in b20["enunciado"] for m in ("(1)", "(2)", "(3)", r"\dfrac{dy}{dx}", "area", "volume")),
     "cita B2020-3: con x = θ − sin θ, y = 1 − cos θ, las tres fórmulas (y'/x', ∫ y x' dθ, π∫ y² x' dθ) reproducen la clave oficial; el enunciado tiene tres incisos (pendiente, área, volumen)")
# la inversión de x = θ − sin θ no tiene forma elemental (ecuación de Kepler con e = 1): SymPy no la resuelve
c_, = V.simbolos("c_")
try:
    resuelta = sp.solve(sp.Eq(th - sp.sin(th), c_), th)
except NotImplementedError:
    resuelta = None
V.ok(not resuelta,
     "θ − sin θ = c no tiene solución elemental (ecuación de Kepler con e = 1): SymPy no la resuelve en forma cerrada")

# 4.2 Tangente horizontal y vertical, y concavidad: criterio con las derivadas (curva de la figura y una circunferencia)
c_t, s_t = sp.cos(th), sp.sin(th)
V.ok(sp.solveset(sp.Eq(sp.diff(s_t, th), 0), th, sp.Interval(0, pi)) == {pi / 2}
     and sp.solveset(sp.Eq(sp.diff(c_t, th), 0), th, sp.Interval(0, pi)) == {0, pi},
     "circunferencia x = cos θ, y = sin θ: y' = 0 con x' ≠ 0 en θ = π/2 (tangente horizontal) y x' = 0 con y' ≠ 0 en 0 y π (verticales)")

# 4.2b Punto singular x' = y' = 0: el cociente no decide y se estudia el límite (x = θ², y = θ³ en θ = 0)
xs0, ys0 = th**2, th**3
dxs0, dys0 = sp.diff(xs0, th), sp.diff(ys0, th)
cociente0 = sp.simplify(dys0 / dxs0)
sec0 = sp.simplify((ys0 - ys0.subs(th, 0)) / (xs0 - xs0.subs(th, 0)))       # pendiente de la secante por el origen
V.ok(dxs0.subs(th, 0) == 0 and dys0.subs(th, 0) == 0
     and all(dxs0.subs(th, v) != 0 for v in (-1, -sp.Rational(1, 10), sp.Rational(1, 10), 1))
     and sp.simplify(dys0 / dxs0 - 3 * th / 2) == 0 and cociente0 == 3 * th / 2
     and sp.limit(cociente0, th, 0, "+") == 0 and sp.limit(cociente0, th, 0, "-") == 0
     and sec0 == th and sp.limit(sec0, th, 0) == 0,
     "x = θ², y = θ³: x'(0) = y'(0) = 0 (0/0 no decide), x' ≠ 0 alrededor, y'/x' = 3θ/2 → 0 por ambos lados, igual que la pendiente θ de la secante por el origen: tangente horizontal")

# 4.2c Punto singular con |y'/x'| → ∞: tangente vertical (x = θ³, y = θ² en θ = 0)
xv, yv = th**3, th**2
dxv, dyv = sp.diff(xv, th), sp.diff(yv, th)
cociente_v = sp.simplify(dyv / dxv)
sec_v = sp.simplify((yv - yv.subs(th, 0)) / (xv - xv.subs(th, 0)))             # pendiente de la secante por el origen
tp_v = sp.Symbol("tp_v", positive=True)
tn_v = sp.Symbol("tn_v", negative=True)
dir_x = dxv / sp.sqrt(dxv**2 + dyv**2)                                          # componente x de la tangente unitaria
V.ok(dxv.subs(th, 0) == 0 and dyv.subs(th, 0) == 0
     and sp.solveset(sp.Eq(dxv, 0), th, sp.S.Reals) == {0}
     and all(dxv.subs(th, v) != 0 for v in (-1, -sp.Rational(1, 10), sp.Rational(1, 10), 1))
     and sp.simplify(cociente_v - 2 / (3 * th)) == 0
     and sp.limit(cociente_v, th, 0, "+") == sp.oo and sp.limit(cociente_v, th, 0, "-") == -sp.oo
     and sp.limit(sp.Abs(cociente_v.subs(th, tp_v)), tp_v, 0, "+") == sp.oo
     and sp.limit(sp.Abs(cociente_v.subs(th, tn_v)), tn_v, 0, "-") == sp.oo
     and sec_v == 1 / th and sp.limit(sp.Abs(sec_v.subs(th, tp_v)), tp_v, 0, "+") == sp.oo
     and sp.limit(sp.Abs(sec_v.subs(th, tn_v)), tn_v, 0, "-") == sp.oo
     and sp.limit(sp.simplify(dir_x.subs(th, tp_v)), tp_v, 0, "+") == 0
     and sp.limit(sp.simplify(dir_x.subs(th, tn_v)), tn_v, 0, "-") == 0,
     "x = θ³, y = θ²: x'(0) = y'(0) = 0, x' ≠ 0 alrededor, y'/x' = 2/(3θ) con |y'/x'| → ∞ por ambos lados (+∞ por la derecha, −∞ por la izquierda), igual que la secante por el origen (1/θ); la tangente unitaria tiene componente x → 0: tangente vertical",
     en=("herramienta", r"\frac{2\theta}{3\theta^2} = \frac{2}{3\theta}"))

# 4.3 Comprobación de signo: con x' ≥ 0 y y ≥ 0 el integrando no es negativo (figura)
V.ok(bool(np.all(y_fig * (1 + 0.5 * np.cos(ts)) >= 0)) and S_par > 0 and V_par > 0,
     "figura: con x' > 0 y y > 0, los integrandos de S y de V son positivos y los resultados también")

# =============================================================================================
# 5. «Cuándo no sirve»
# =============================================================================================
# 5.1 Semicircunferencia x = cos θ, y = sin θ, 0 ≤ θ ≤ π
xs_, ys_ = sp.cos(th), sp.sin(th)
sin_signo = I(ys_ * sp.diff(xs_, th), 0, pi)
con_abs = I(ys_ * sp.Abs(sp.diff(xs_, th)).subs(sp.Abs(sp.sin(th)), sp.sin(th)), 0, pi)   # |x'| = sin θ ≥ 0 en [0, π]
area_dir = sp.integrate(sp.sqrt(1 - x**2), (x, -1, 1))
vol_sin_signo = pi * I(ys_**2 * sp.diff(xs_, th), 0, pi)
vol_abs = pi * I(ys_**3, 0, pi)
vol_dir = pi * sp.integrate(1 - x**2, (x, -1, 1))
V.ok(sin_signo == -pi / 2 and con_abs == pi / 2 == area_dir and vol_sin_signo == -4 * pi / 3 and vol_abs == 4 * pi / 3 == vol_dir,
     "semicircunferencia: ∫ y x' dθ = −π/2, ∫ y|x'| dθ = π/2 = ∫₋₁¹ √(1 − x²) dx; π∫ y² x' dθ = −4π/3 y π∫ y²|x'| dθ = 4π/3 = π∫₋₁¹ (1 − x²) dx")
V.ok(sp.sin(th).subs(th, sp.Rational(1, 2)) > 0 and all(sp.diff(xs_, th).subs(th, v) < 0 for v in (sp.Rational(1, 3), 1, 2, 3)),
     "x = cos θ decrece en [0, π]: x' = −sin θ < 0 en puntos interiores (se evalúa en 1/3, 1, 2 y 3)")

# Cada signo de θ describe la misma región de altura 1 y base [0, 1].
x_repite = th**2
ida = sp.Interval(0, 1)
ancho_sumado = I(sp.Abs(sp.diff(x_repite, th)), -1, 1)
V.ok(sp.calculus.util.function_range(x_repite, th, sp.Interval(-1, 0)) == ida
     and sp.calculus.util.function_range(x_repite, th, ida) == ida
     and ancho_sumado == 2 and sp.integrate(1, (x, 0, 1)) == 1
     and pi * ancho_sumado == 2*pi,
     "x = θ², y = 1: sumar las dos ramas duplica el área y el volumen de su unión")

# Solape de dos regiones bajo y = h₁(x) e y = h₂(x). En cada x, la unión de sus segmentos verticales
# [0, h₁] ∪ [0, h₂] y su parte común [0, h₁] ∩ [0, h₂] se miden como conjuntos, sin usar Max ni Min. Las áreas
# son la suma de esas medidas con la regla del punto medio, que es exacta porque las alturas son lineales y
# el cruce de las rectas cae en el borde de una celda (N par).
N_solape = 40


def solape(h1, h2):
    """Medidas de la unión y de la parte común de los segmentos verticales en los puntos medios de [0, 1]."""
    puntos = [sp.Rational(2 * i + 1, 2 * N_solape) for i in range(N_solape)]
    uniones, comunes = [], []
    for p in puntos:
        s1, s2 = sp.Interval(0, h1.subs(x, p)), sp.Interval(0, h2.subs(x, p))
        uniones.append(sp.Union(s1, s2).measure)
        comunes.append(sp.Intersection(s1, s2).measure)
    return puntos, uniones, comunes


solapes_ok = True
for h1, h2 in [(1 + x, 2 - x), (x, 2 * x), (1 + x, 1 + x)]:     # solape parcial, una región dentro de la otra, misma gráfica
    _, uniones, comunes = solape(h1, h2)
    A_union, A_comun = sum(uniones) / N_solape, sum(comunes) / N_solape
    A1, A2 = sp.integrate(h1, (x, 0, 1)), sp.integrate(h2, (x, 0, 1))
    solapes_ok &= (A_union == sp.integrate(sp.Max(h1, h2), (x, 0, 1))
                   and A_comun == sp.integrate(sp.Min(h1, h2), (x, 0, 1))
                   and A_union == A1 + A2 - A_comun
                   and A_comun > 0 and A1 + A2 > A_union)
puntos, uniones, _ = solape(1 + x, 2 - x)
V.ok(solapes_ok and sp.solve(sp.Eq(1 + x, 2 - x), x) == [sp.Rational(1, 2)]
     and all(u == (2 - p if p < sp.Rational(1, 2) else 1 + p) for p, u in zip(puntos, uniones))
     and "se mide su unión y cada parte común se cuenta una sola vez" in TEXTO,
     "regiones bajo y = h₁(x) e y = h₂(x) que se solapan: la unión mide en cada x la altura mayor (con 1 + x y 2 − x, 2 − x hasta "
     "x = 1/2 y 1 + x después) y la parte común la menor; el área de la unión es ∫ máx = A₁ + A₂ − (parte común), y sumar "
     "A₁ + A₂ cuenta dos veces la parte común (solape parcial, una región dentro de otra, misma gráfica); la frase está en el texto")

# Región entre ramas de x = 4θ − θ², y = 3θ − θ², 0 ≤ θ ≤ 3. Las ramas son las alturas y(θ(x)) con las dos
# inversas θ = 2 ∓ √(4 − x) de x(θ), una en cada lado del máximo de x.
x_vuelta, y_vuelta = 4 * th - th**2, 3 * th - th**2
dx_vuelta = sp.diff(x_vuelta, th)
th_ida, th_regreso = 2 - sp.sqrt(4 - x), 2 + sp.sqrt(4 - x)
rama_ida = sp.simplify(y_vuelta.subs(th, th_ida))
rama_regreso = sp.simplify(y_vuelta.subs(th, th_regreso))
S_ida = I(y_vuelta * dx_vuelta, 0, 2)
S_regreso = -I(y_vuelta * dx_vuelta, 2, 3)
S_entre = sp.integrate(rama_ida, (x, 0, 3)) + sp.integrate(rama_ida - rama_regreso, (x, 3, 4))
V.ok(sp.simplify(x_vuelta.subs(th, th_ida) - x) == 0 and sp.simplify(x_vuelta.subs(th, th_regreso) - x) == 0
     and sp.calculus.util.function_range(th_ida, x, sp.Interval(0, 4)) == sp.Interval(0, 2)
     and sp.calculus.util.function_range(th_regreso, x, sp.Interval(3, 4)) == sp.Interval(2, 3)
     and sp.solveset(dx_vuelta > 0, th, sp.Interval(0, 3)) == sp.Interval.Ropen(0, 2)
     and sp.solveset(dx_vuelta < 0, th, sp.Interval(0, 3)) == sp.Interval.Lopen(2, 3),
     "x = 4θ − θ²: θ = 2 − √(4 − x) y θ = 2 + √(4 − x) cumplen x(θ) = x; la primera recorre θ ∈ [0, 2] (x' > 0, x de 0 a 4) "
     "y la segunda θ ∈ [2, 3] (x' < 0, x de 4 a 3)",
     en=("herramienta", "$x'<0$"))
V.ok(sp.solveset(y_vuelta >= 0, th, sp.Interval(0, 3)) == sp.Interval(0, 3)
     and tuple(x_vuelta.subs(th, v) for v in (0, 2, 3)) == (0, 4, 3)
     and sp.simplify(rama_ida - rama_regreso) == 2 * sp.sqrt(4 - x)
     and S_ida == sp.Rational(16, 3) and S_regreso == sp.Rational(5, 6)
     and I(y_vuelta * dx_vuelta, 0, 3) == S_ida - S_regreso == S_entre == sp.Rational(9, 2),
     "la región entre ramas requiere restar: y ≥ 0 en todo el recorrido, la rama de ida y(θ(x)) queda sobre la de vuelta "
     "en el tramo común [3, 4] y la integral orientada coincide con las alturas en x",
     en=[("herramienta", r"$x=4\theta-\theta^2$"),
         ("herramienta", r"$\frac{16}{3}-\frac{5}{6}=\frac{9}{2}$")])

# Giro de esa región alrededor del eje x. Hasta x = 3 solo hay la rama de ida (secciones circulares); en el tramo
# común [3, 4] la sección es el círculo de la rama de ida menos el de la de vuelta, cuyo radio es positivo.
V_secciones = sp.pi * (sp.integrate(rama_ida**2, (x, 0, 3)) + sp.integrate(rama_ida**2 - rama_regreso**2, (x, 3, 4)))
V_parametrico = sp.pi * I(y_vuelta**2 * dx_vuelta, 0, 3)
V_sin_hueco = sp.pi * sp.integrate(rama_ida**2, (x, 0, 4))
V.ok(sp.calculus.util.function_range(x_vuelta, th, sp.Interval(2, 3)) == sp.Interval(3, 4)
     and sp.solveset(rama_regreso > 0, x, sp.Interval(3, 4)) == sp.Interval.Lopen(3, 4)
     and V_secciones == V_parametrico == sp.Rational(81, 10) * sp.pi
     and V_sin_hueco != V_parametrico
     and "las secciones son coronas en el tramo común" in TEXTO,
     "giro de la región entre ramas alrededor del eje x: la rama de vuelta solo cubre [3, 4], donde su radio es positivo, "
     "y las secciones son coronas; V = π∫₀³ y² x' dθ = 81π/10 coincide con discos hasta x = 3 y coronas en [3, 4], "
     "y tomar discos también en [3, 4] daría otro volumen; la frase está en el texto")

# 5.2 y cambia de signo: x = θ, y = sin θ, 0 ≤ θ ≤ 2π
neto = I(sp.sin(th) * 1, 0, 2 * pi)
areas = I(sp.sin(th), 0, pi) + I(-sp.sin(th), pi, 2 * pi)
V.ok(neto == 0 and areas == 4,
     "x = θ, y = sin θ en [0, 2π]: ∫ y x' dθ = 0, mientras que el área, partiendo en el cero θ = π, es 2 + 2 = 4")

# 5.3 Curva cerrada simple: circunferencia (−π) y elipse (|∫| = área = πab), recorridas una vez en sentido antihorario
circ = I(ys_ * sp.diff(xs_, th), 0, 2 * pi)
a_e, b_e = 2, 3
elip = I(b_e * sp.sin(th) * sp.diff(a_e * sp.cos(th), th), 0, 2 * pi)
V.ok(circ == -pi and abs(circ) == pi and elip == -6 * pi and abs(elip) == pi * a_e * b_e,
     "circunferencia completa: ∫ y x' dθ = −π, |−π| = π (área del disco); elipse x = 2 cos θ, y = 3 sin θ: |∫| = 6π = π·2·3 (área de la elipse)")

# 5.4 Cuarto de elipse: giros alrededor del eje x y del eje y, por la fórmula y por el sólido directo
xe, ye = 2 * sp.cos(th), sp.sin(th)
Vx_par = pi * I(ye**2 * (-sp.diff(xe, th)), 0, pi / 2)          # |x'| = −x' (x decrece)
Vx_dir = pi * sp.integrate(1 - x**2 / 4, (x, 0, 2))
Vy_par = pi * I(xe**2 * sp.diff(ye, th), 0, pi / 2)             # y crece, x ≥ 0
yy = sp.Symbol("yy", real=True)
Vy_dir = pi * sp.integrate(4 * (1 - yy**2), (yy, 0, 1))
V.ok(Vx_par == 4 * pi / 3 == Vx_dir and Vy_par == 8 * pi / 3 == Vy_dir and Vx_par != Vy_par
     and sp.diff(ye, th).subs(th, sp.Rational(1, 2)) > 0 and sp.cos(sp.Rational(1, 2)) > 0,
     "cuarto de elipse x = 2 cos θ, y = sin θ: giro alrededor del eje x = 4π/3 (π∫y²|x'|dθ = π∫₀² (1 − x²/4) dx) y alrededor del eje y = 8π/3 (π∫x²y'dθ = π∫₀¹ 4(1 − y²) dy); y' > 0 y x ≥ 0")

# 5.5 Región entre dos curvas: V = π∫(g1² − g2²)dx = π∫ y1² x1' dθ − π∫ y2² x2' dθ con el parámetro de cada curva
#   g1 = √x, g2 = x en [0, 1]: curva 1: x = θ², y = θ; curva 2: x = θ, y = θ
V1c = pi * I(th**2 * sp.diff(th**2, th), 0, 1)
V2c = pi * I(th**2 * 1, 0, 1)
V_arand = pi * sp.integrate(x - x**2, (x, 0, 1))
V.ok(V1c == pi / 2 and V2c == pi / 3 and V1c - V2c == pi / 6 == V_arand,
     "entre y = √x e y = x, de 0 a 1: π∫y₁²x₁'dθ − π∫y₂²x₂'dθ = π/2 − π/3 = π/6 = π∫₀¹ (x − x²) dx (cada curva con su parámetro)")

V.fin()
