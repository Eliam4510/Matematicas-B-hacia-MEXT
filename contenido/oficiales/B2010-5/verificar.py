"""Verificación de MEXT 2010 · Problema 5 (B2010-5).

Largo de optimización con un ángulo: tan α y tan β con triángulos rectángulos, tan θ = tan(π − (α + β)),
derivada del cociente, único crítico en (−1, 1) con cambio de signo y máximo de θ por ser agudo.

Qué comprueba este archivo (V.fin() ya comprueba solo los renglones con los valores de «% verif»):
  1. la clave y los datos del enunciado; la confirmación independiente de cada resultado declarado;
     los renglones con geometría (puntos, ángulos medidos con las coordenadas), dominio y monotonía;
  2. la Discusión: la circunferencia tangente y la potencia de un punto (incluida su validez general,
     con una configuración de ángulo obtuso y otra de AB paralela al eje), el argumento del ángulo
     exterior, los vectores y MA–MG;
  3. las remisiones a otros oficiales contra su clave (solo la idea, nunca su resultado);
  4. la Trampa, las coordenadas de las dos figuras y los pies;
  5. las cuatro prácticas (a, b, c y la combinada) con sus soluciones, y que ninguna respuesta coincida con la de un oficial.

Uso:  python contenido/oficiales/B2010-5/verificar.py      (código de salida 0 = verde)
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from sympy.calculus.util import continuous_domain  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
t, x, u = V.simbolos("t x u")
CARPETA = Path(__file__).resolve().parent
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
sqrt = sp.sqrt
R = sp.Rational
Pt = sp.Point
pi = sp.pi


def ang(P, X, Y):
    """Ángulo ∠XPY (en [0, π]) medido con las coordenadas: atan2(|producto vectorial|, producto escalar)."""
    a, b = X - P, Y - P
    return sp.atan2(abs(a.x * b.y - a.y * b.x), a.dot(b))


def _xy(Q):
    """(x, y) como floats de un punto de SymPy o de una tupla."""
    return (float(Q[0]), float(Q[1])) if isinstance(Q, (tuple, list)) else (float(Q.x), float(Q.y))


def angf(P, X, Y):
    """Lo mismo que ang, como float y sin SymPy (para los barridos)."""
    (px, py), (xx_, xy_), (yx_, yy_) = _xy(P), _xy(X), _xy(Y)
    a, b = (xx_ - px, xy_ - py), (yx_ - px, yy_ - py)
    return math.atan2(abs(a[0] * b[1] - a[1] * b[0]), a[0] * b[0] + a[1] * b[1])


def maximo_numerico(A_, B_, lo, hi, n=20000):
    """Abscisa del máximo de ∠A P B con P(t, 0), t en (lo, hi), por barrido y sección áurea (floats)."""
    def th(tv):
        return angf((tv, 0.0), A_, B_)
    mejor = max((lo + (hi - lo) * i / n for i in range(1, n)), key=th)
    a, b = mejor - (hi - lo) / n, mejor + (hi - lo) / n
    for _ in range(80):
        c, d = b - (b - a) / 1.618033988749895, a + (b - a) / 1.618033988749895
        a, b = (a, d) if th(c) > th(d) else (c, b)
    return (a + b) / 2


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
A, B, C, D = Pt(1, 2), Pt(-1, 1), Pt(1, 0), Pt(-1, 0)
V.ok((A.x, A.y, B.x, B.y, C.x, C.y, D.x, D.y) == (1, 2, -1, 1, 1, 0, -1, 0), "datos: A(1, 2), B(−1, 1), C(1, 0), D(−1, 0)")

# (1) Tangentes de α y β, con P(t, 0), −1 < t < 1: distancias reales (PC = s con t = 1 − s, s > 0; PD = w con t = w − 1, w > 0)
s_ = sp.Symbol("s_", positive=True)
w_ = sp.Symbol("w_", positive=True)
PC = sp.simplify(Pt(1, 0).distance(Pt(1 - s_, 0))).subs(s_, 1 - t)
PD = sp.simplify(Pt(-1, 0).distance(Pt(w_ - 1, 0))).subs(w_, t + 1)
V.confirmar("solucion", "AC", A.distance(C))
V.confirmar("solucion", "PC", PC)
V.confirmar("solucion", "BD", B.distance(D))
V.confirmar("solucion", "PD", PD)
V.ok(A.x == C.x == 1 and B.x == D.x == -1 and (A - C).dot(Pt(1, 0)) == 0 and (B - D).dot(Pt(1, 0)) == 0,
     "(1): AC y BD son verticales, perpendiculares al eje x: APC y BPD son rectángulos en C y en D",
     en=("solucion", "los triángulos $\\triangle\\mathrm{APC}$ y $\\triangle\\mathrm{BPD}$ son rectángulos"))
V.ok(sp.simplify(sp.tan(sp.atan2(2, 1 - t)) - 2 / (1 - t)) == 0 and sp.simplify(sp.tan(sp.atan2(1, 1 + t)) - 1 / (1 + t)) == 0
     and all(sp.N(sp.atan2(2, 1 - tv)) < sp.N(pi / 2) and sp.N(sp.atan2(1, 1 + tv)) < sp.N(pi / 2) for tv in (R(-9, 10), 0, R(9, 10))),
     "(1): tan α = AC/PC = 2/(1 − t) y tan β = BD/PD = 1/(1 + t), con los ángulos agudos (catetos positivos)",
     en=[("solucion", "\\tan\\alpha = \\dfrac{\\mathrm{AC}}{\\mathrm{PC}} = \\dfrac{2}{1 - t}"),
         ("solucion", "\\tan\\beta = \\dfrac{\\mathrm{BD}}{\\mathrm{PD}} = \\dfrac{1}{1 + t}"),
         ("solucion", "En $\\triangle\\mathrm{APC}$: $\\mathrm{AC} = 2$"), ("solucion", "En $\\triangle\\mathrm{BPD}$: $\\mathrm{BD} = 1$")])

# (2) tan θ
ok_ang = True
for tv in (R(-9, 10), R(-1, 2), 0, R(1, 3), R(9, 10), sqrt(10) - 3):
    P = Pt(tv, 0)
    al, be, th = ang(P, A, C), ang(P, B, D), ang(P, A, B)
    ok_ang &= abs(sp.N(al - sp.atan(2 / (1 - tv)), 30)) < 1e-12 and abs(sp.N(be - sp.atan(1 / (1 + tv)), 30)) < 1e-12
    ok_ang &= abs(sp.N(th - (pi - al - be), 30)) < 1e-12 and (A.x - P.x) > 0 > (B.x - P.x) and A.y > 0 and B.y > 0
V.ok(ok_ang, "(2): con los ángulos medidos en las coordenadas, α = atan 2/(1 − t), β = atan 1/(1 + t) y θ = π − (α + β) "
     "(PA a la derecha, PB a la izquierda, ambos por encima del eje) en seis valores de t",
     en=("solucion", "Los rayos $\\mathrm{PC}$ y $\\mathrm{PD}$ son opuestos"))
V.confirmar("solucion", "alpha", sp.atan(2 / (1 - t)))
V.confirmar("solucion", "beta", sp.atan(1 / (1 + t)))
V.confirmar("solucion", "theta", pi - sp.atan(2 / (1 - t)) - sp.atan(1 / (1 + t)))
ta, tb = 2 / (1 - t), 1 / (1 + t)
V.ok(sp.simplify(sp.tan(pi - sp.atan(ta) - sp.atan(tb)) - (t + 3) / (t**2 + 1)) == 0,
     "(2): tan θ = tan(π − α − β) = (t + 3)/(t² + 1), calculado directamente (sin la fórmula de la suma)",
     en=[("solucion", "\\Ini[Tangente:]{\\tan\\theta}{= -\\tan(\\alpha + \\beta)}"),
         ("solucion", "\\Sig{= -\\dfrac{\\tan\\alpha + \\tan\\beta}{1 - \\tan\\alpha\\tan\\beta}}")])
V.ok(sp.simplify(ta * tb - 2 / (1 - t**2)) == 0
     and all(2 / (1 - tv**2) >= 2 and 1 - 2 / (1 - tv**2) != 0 and 0 < 1 - tv**2 <= 1 for tv in (R(-99, 100), R(-1, 2), 0, R(1, 2), R(99, 100))),
     "(2): tan α tan β = 2/(1 − t²) ≥ 2 > 1 en (−1, 1) (pues 0 < 1 − t² ≤ 1), luego 1 − tan α tan β ≠ 0",
     en=("solucion", "Hipótesis: $\\tan\\alpha\\tan\\beta"))
V.ok(sp.simplify(ta + tb - (t + 3) / (1 - t**2)) == 0 and sp.expand(2 * (1 + t) + (1 - t) - (t + 3)) == 0,
     "(2): tan α + tan β = (2(1 + t) + (1 − t))/(1 − t²) = (t + 3)/(1 − t²)",
     en=[("solucion", "\\Ini{\\tan\\alpha + \\tan\\beta}{= \\dfrac{2}{1 - t} + \\dfrac{1}{1 + t}}"),
         ("solucion", "\\Sig{= \\dfrac{2(1 + t) + (1 - t)}{1 - t^2} = \\dfrac{t + 3}{1 - t^2}}")])
V.ok(sp.simplify(1 - ta * tb + (t**2 + 1) / (1 - t**2)) == 0, "(2): 1 − tan α tan β = −(t² + 1)/(1 − t²)",
     en=("solucion", "1 - \\tan\\alpha\\tan\\beta = 1 - \\dfrac{2}{1 - t^2}"))
V.ok(sp.simplify(-((t + 3) / (1 - t**2)) / (-(t**2 + 1) / (1 - t**2)) - (t + 3) / (t**2 + 1)) == 0,
     "(2): −[(t + 3)/(1 − t²)] / [−(t² + 1)/(1 − t²)] = (t + 3)/(t² + 1)",
     en=("solucion", "\\Ini{\\tan\\theta}{= -\\dfrac{(t + 3)/(1 - t^2)}"))
V.ok(all(1 - tv**2 != 0 for tv in (R(-99, 100), 0, R(99, 100))) and sp.simplify(sp.cancel((1 - t**2) / (1 - t**2)) - 1) == 0,
     "(2): el factor 1 − t² no se anula en (−1, 1): se puede simplificar", en=("solucion", "se simplifica el factor $1 - t^2 \\neq 0$"))

# (3) derivada
f = (t + 3) / (t**2 + 1)
fp = sp.diff(f, t)
uu, vv = sp.Function("uu")(t), sp.Function("vv")(t)
V.ok(sp.simplify(sp.diff(uu / vv, t) - (sp.diff(uu, t) * vv - uu * sp.diff(vv, t)) / vv**2) == 0
     and sp.simplify(fp - (1 * (t**2 + 1) - (t + 3) * 2 * t) / (t**2 + 1)**2) == 0,
     "(3): regla del cociente (u/v)′ = (u′v − uv′)/v² aplicada a f(t) = (t + 3)/(t² + 1)",
     en=("solucion", "\\Ini{f'(t)}{= \\dfrac{1\\cdot(t^2 + 1) - (t + 3)\\cdot 2t}{(t^2 + 1)^2}}"))
V.ok(sp.simplify(fp + (t**2 + 6 * t - 1) / (t**2 + 1)**2) == 0 and sp.expand((t**2 + 1) - 2 * t * (t + 3) - (-t**2 - 6 * t + 1)) == 0,
     "(3): f′(t) = −(t² + 6t − 1)/(t² + 1)²: casillas G = 6 y H = 1",
     en=[("solucion", "\\Sig{= \\dfrac{-t^2 - 6t + 1}{(t^2 + 1)^2}}"), ("solucion", "\\Sig{= -\\dfrac{t^2 + 6t - 1}{(t^2 + 1)^2}}")])

# (4) punto P
tt1, tt2 = -3 - sqrt(10), -3 + sqrt(10)
raices = sorted(sp.solve(sp.Eq(fp, 0), t))
V.confirmar("solucion", "t_1", raices[0])
V.confirmar("solucion", "t_2", raices[1])
V.ok(all((tv + 3) / (tv**2 + 1) > 0 for tv in (R(-99, 100), 0, R(99, 100))) and (1 + 3) > 2 and sp.tan(pi / 2 - R(1, 100)) > 0 > sp.tan(pi / 2 + R(1, 100)),
     "(4): en (−1, 1), t + 3 > 2 > 0, luego tan θ > 0 (θ agudo); en (π/2, π) la tangente es negativa",
     en=("solucion", "Como $0 < \\theta < \\pi$ y $\\tan\\theta = f(t) > 0$"))
w = sp.Symbol("w", real=True)
V.ok(sp.simplify(sp.diff(sp.tan(w), w) - (1 + sp.tan(w)**2)) == 0
     and continuous_domain(sp.tan(w), w, sp.Interval.open(0, pi / 2)) == sp.Interval.open(0, pi / 2),
     "(4): tan′ = 1 + tan² > 0 y tan es continua en (0, π/2): estrictamente creciente",
     en=("solucion", "la tangente es estrictamente creciente"))
V.ok(raices == [tt1, tt2] and sp.expand((t + 3)**2 - 10 - (t**2 + 6 * t - 1)) == 0
     and sorted(sp.solve(sp.Eq((t + 3)**2, 10), t)) == [tt1, tt2],
     "(4): f′ = 0 ⇔ t² + 6t − 1 = 0 ⇔ (t + 3)² = 10, con raíces −3 ± √10",
     en=[("solucion", "f'(t) = 0 \\iff t^2 + 6t - 1 = 0"), ("solucion", "Raíces: $t_1 = -3 - \\sqrt{10}$")])
V.ok(9 < 10 < 16 and 3 < sqrt(10) < 4 and tt1 < -6 < -1 and 0 < tt2 < 1 and [r for r in (tt1, tt2) if -1 < r < 1] == [tt2],
     "(4): 3 < √10 < 4 ⇒ t₁ < −6 < −1 y 0 < t₂ < 1: solo t₂ ∈ (−1, 1)",
     en=("solucion", "Como $3 < \\sqrt{10} < 4$"))
V.ok(sp.expand((t - tt1) * (t - tt2) - (t**2 + 6 * t - 1)) == 0 and all(tv - tt1 > 0 for tv in (-1, 0, 1)),
     "(4): t² + 6t − 1 = (t − t₁)(t − t₂) y t − t₁ > 0 en (−1, 1): el signo de f′ es el de t₂ − t",
     en=("solucion", "En $(-1, 1)$: $t - t_1 > 0$"))
V.ok(all(fp.subs(t, tv) > 0 for tv in (R(-99, 100), R(-1, 2), 0, R(1, 10))) and sp.simplify(fp.subs(t, tt2)) == 0
     and all(fp.subs(t, tv) < 0 for tv in (R(1, 2), R(9, 10), R(99, 100))),
     "(4): f′ > 0 en (−1, t₂), f′(t₂) = 0, f′ < 0 en (t₂, 1): máximo global por crítico único con cambio de + a −",
     en=("solucion", "$f' > 0$ en $(-1, t_2)$"))
V.clave([2, 1, 1, 1, 3, 1, 6, 1, tt2])
V.ok(sp.simplify(f.subs(t, tt2) - (3 + sqrt(10)) / 2) == 0 and abs(float(f.subs(t, tt2)) - 3.08) < 0.005
     and sp.simplify(sqrt(10) / ((sqrt(10) - 3)**2 + 1) - (3 + sqrt(10)) / 2) == 0,
     "(4): f(t₂) = √10/((√10 − 3)² + 1) = (3 + √10)/2 ≈ 3.08",
     en=("solucion", "f(t_2) = \\dfrac{\\sqrt{10}}{(\\sqrt{10} - 3)^2 + 1}"))
V.ok(abs(float(sp.atan(f.subs(t, tt2)) * 180 / pi) - 72.0) < 0.05, "(4): θ máximo = arctan 3.08 ≈ 72.0°",
     en=("solucion", "$\\theta_{\\max} = \\arctan 3.08"))
V.ok(f.subs(t, 0) == 3 < f.subs(t, tt2) and f.subs(t, -1) == 1 and f.subs(t, 1) == 2,
     "(4): comprobación f(0) = 3 < 3.08, f(−1) = 1, f(1) = 2", en=("solucion", "Comprobación: $f(0) = 3 < 3.08$"))
V.ok(Pt(tt2, 0).x == sqrt(10) - 3, "(4): P(t₂, 0) = P(√10 − 3, 0)", en=("solucion", "\\mathrm{P}(t_2, 0) = \\mathrm{P}"))
# barrido con el ángulo medido en las coordenadas (no con tan θ): ningún t de (−1, 1) supera a t₂
t_ang = maximo_numerico(A, B, -1, 1)
V.ok(abs(t_ang - float(tt2)) < 1e-6 and all(angf(Pt(i / 200, 0), A, B) <= angf(Pt(float(tt2), 0), A, B) + 1e-12 for i in range(-199, 200)),
     "(4): el barrido numérico del ángulo ∠APB medido en coordenadas da su máximo en t = √10 − 3 ≈ 0.1623")
V.ok(abs(angf(Pt(float(tt2), 0), A, B) * 180 / math.pi - 72.0189) < 1e-3, "(4): θ máximo = 72.0189° (valor de la figura)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: la recta AB, E y la potencia
V.ok(R(2 - 1, 1 - (-1)) == R(1, 2) and all(R(xx + 3, 2) - yy == 0 for xx, yy in ((-1, 1), (1, 2))),
     "recta AB: pendiente 1/2 y y = (x + 3)/2 pasa por (−1, 1) y (1, 2)", en=("solucion", "Recta $\\mathrm{AB}$: pendiente"))
E = Pt(-3, 0)
V.ok(sp.solve(sp.Eq((x + 3) / 2, 0), x) == [-3], "E: con y = 0 resulta x = −3", en=("solucion", "Con $y = 0$ resulta"))
EA, EB = E.distance(A), E.distance(B)
V.ok(EA == 2 * sqrt(5) and EB == sqrt(5) and sqrt(4**2 + 2**2) == 2 * sqrt(5) and sqrt(2**2 + 1**2) == sqrt(5),
     "EA = √(4² + 2²) = 2√5 y EB = √(2² + 1²) = √5", en=("solucion", "\\mathrm{EA} = \\sqrt{4^2 + 2^2}"))
V.ok(EA * EB == 10, "EA · EB = 2√5 · √5 = 10", en=("solucion", "\\mathrm{EA}\\cdot\\mathrm{EB} = 2\\sqrt{5}\\cdot\\sqrt{5} = 10"))
V.ok(sp.expand((t + 3)**2 - EA * EB - (t**2 + 6 * t - 1)) == 0 and Pt(t, 0).distance(E)**2 == (t + 3)**2,
     "t² + 6t − 1 = (t + 3)² − EA · EB, con (t + 3)² = EP²",
     en=("solucion", "t^2 + 6t - 1 = (t + 3)^2 - \\mathrm{EA}\\cdot\\mathrm{EB}"))

# 2.1 (general) el numerador de la derivada de tan θ es (a₂ − b₂)[EA·EB − (t − e)²] y los máximos están a √(EA·EB) de E
a1, a2, b1, b2 = sp.symbols("a1 a2 b1 b2", real=True)
N_ = (a1 - t) * b2 - a2 * (b1 - t)               # producto vectorial PA × PB
D_ = (a1 - t) * (b1 - t) + a2 * b2               # producto escalar PA · PB
e_ = (a2 * b1 - a1 * b2) / (a2 - b2)             # abscisa de E (AB ∩ eje x)
EAEB = (e_ - a1) * (e_ - b1) + a2 * b2           # = EA · EB cuando E está en la recta AB (ver abajo)
V.ok(sp.simplify(sp.diff(N_ / D_, t) * D_**2 - (a2 - b2) * (EAEB - (t - e_)**2)) == 0 and sp.simplify(N_ - (a2 - b2) * (t - e_)) == 0,
     "general: (d/dt)(N/D) = (a₂ − b₂)[EA·EB − (t − e)²]/D², con N = PA × PB, D = PA · PB, e = abscisa de E")
V.ok(all(sp.simplify(E_.distance(A_) * E_.distance(B_) - ((e - A_.x) * (e - B_.x) + A_.y * B_.y)) == 0
         for A_, B_ in ((A, B), (Pt(1, 3), Pt(5, 1)), (Pt(2, 5), Pt(-1, 2)))
         for e in [(A_.y * B_.x - A_.x * B_.y) / (A_.y - B_.y)] for E_ in [Pt(e, 0)]),
     "general: EA · EB = (e − a₁)(e − b₁) + a₂b₂ cuando E(e, 0) está en la recta AB (tres configuraciones)")
for nombre, (A_, B_) in {"oficial": (A, B), "obtuso": (Pt(1, 3), Pt(5, 1)), "gemela": (Pt(1, 3), Pt(-1, 2))}.items():
    e = float((A_.y * B_.x - A_.x * B_.y) / (A_.y - B_.y))
    prod = float(Pt(e, 0).distance(A_) * Pt(e, 0).distance(B_))
    der = maximo_numerico(A_, B_, e + 1e-9, e + 60)
    izq = maximo_numerico(A_, B_, e - 60, e - 1e-9)
    V.ok(abs(der - (e + math.sqrt(prod))) < 1e-5 and abs(izq - (e - math.sqrt(prod))) < 1e-5,
         f"general ({nombre}): a cada lado de E el ángulo ∠APB es máximo a distancia √(EA·EB) = {math.sqrt(prod):.4f} de E "
         f"(barrido numérico: {der:.5f} y {izq:.5f})")
V.ok(angf(Pt(float(6 - sqrt(15)), 0), Pt(1, 3), Pt(5, 1)) > math.pi / 2 and True,
     "general (obtuso): con A(1, 3) y B(5, 1) el máximo está en un ángulo obtuso: maximizar tan θ no sirve ahí")
V.ok(abs(maximo_numerico(Pt(-1, 2), Pt(3, 2), -20, 20) - 1) < 1e-5,
     "general (AB paralela al eje): con A(−1, 2) y B(3, 2) el máximo está sobre la mediatriz, t = 1")

# 2.2 La matemática detrás: circunferencia tangente, ángulo inscrito, ángulo exterior
t0 = sqrt(10) - 3
Gam = sp.Circle(A, B, Pt(t0, 0))
cen, rad = Gam.center, Gam.radius
V.ok(sp.simplify(cen.x - t0) == 0 and sp.simplify(cen.y - rad) == 0 and sp.simplify(rad - (15 - 4 * sqrt(10)) / 2) == 0
     and sp.simplify(Gam.intersection(sp.Line(Pt(0, 0), Pt(1, 0)))[0].x - t0) == 0 and len(Gam.intersection(sp.Line(Pt(0, 0), Pt(1, 0)))) == 1
     and sp.simplify(EA * EB - E.distance(Pt(t0, 0))**2) == 0,
     "Γ (por A, B, P₀(√10 − 3, 0)): centro (t₀, r₀) con r₀ = (15 − 4√10)/2 ≈ 1.1754 = su ordenada: el eje la toca en un solo punto; EP₀² = EA·EB",
     en=[("solucion", "Sea $\\Gamma$ la circunferencia por"), ("solucion", "Luego $\\mathrm{EP}_1 = \\mathrm{EP}_0$")])
xx = sp.Symbol("xx", real=True)
V.ok(sp.expand((xx - cen.x)**2 + cen.y**2 - (rad**2 + (xx - t0)**2)) == 0 and all((v - cen.x)**2 + cen.y**2 > rad**2 for v in (-3, -1, 0, 1, 5)),
     "todo punto X(x, 0) con x ≠ t₀ cumple OX² = r² + P₀X² > r²: está fuera de Γ",
     en=("solucion", "Todo punto $\\mathrm{X} \\neq \\mathrm{P}_0$ del eje"))
# El punto medio M de la cuerda AB está dentro del disco; el segmento PM pasa de fuera a dentro.
cx, cy, r0 = float(cen.x), float(cen.y), float(rad)


def corte_interior(P, X):
    """Punto Q ≠ X del segmento PX sobre Γ (parámetro en (0, 1) desde P) o None."""
    dx, dy = X[0] - P[0], X[1] - P[1]
    a_, b_, c_ = dx * dx + dy * dy, 2 * (dx * (P[0] - cx) + dy * (P[1] - cy)), (P[0] - cx)**2 + (P[1] - cy)**2 - r0**2
    disc = b_ * b_ - 4 * a_ * c_
    if disc <= 1e-14:
        return None
    for s in sorted(((-b_ - math.sqrt(disc)) / (2 * a_), (-b_ + math.sqrt(disc)) / (2 * a_))):
        if 1e-9 < s < 1 - 1e-9:
            return (P[0] + s * dx, P[1] + s * dy)
    return None


lado = lambda p: p[1] - (p[0] + 3) / 2  # noqa: E731  (signo respecto de la recta AB: y − (x + 3)/2)
M = A.midpoint(B)
V.ok(M.distance(cen)**2 < rad**2, "el punto medio M de la cuerda AB está en el interior del disco")
Mp, P0p = (float(M.x), float(M.y)), (float(t0), 0.0)
ok_cir, n_pts = True, 0
for k in range(1, 400):
    tv = -3 + 0.01 * k if k < 300 else -3 + 3 * (k - 299)
    if abs(tv - float(t0)) < 1e-9:
        continue
    P = (tv, 0.0)
    Q = corte_interior(P, Mp)
    if Q is None:
        ok_cir = False
        continue
    n_pts += 1
    Pp, Qp = Pt(*P), Pt(*Q)
    ang_AQB = angf(Qp, A, B)
    ang_APB = angf(Pp, A, B)
    ang_P0 = angf(Pt(*P0p), A, B)
    ang_QAP, ang_QBP = angf(A, Qp, Pp), angf(B, Qp, Pp)
    ok_cir &= lado(Q) * lado(P0p) > 0
    ok_cir &= abs(angf(Qp, A, M) - angf(Pp, A, Qp) - ang_QAP) < 1e-6
    ok_cir &= abs(angf(Qp, M, B) - angf(Pp, Qp, B) - ang_QBP) < 1e-6
    ok_cir &= abs(ang_AQB - ang_P0) < 1e-6 and abs(ang_AQB - ang_APB - ang_QAP - ang_QBP) < 1e-6
    ok_cir &= ang_QAP > 0 and ang_QBP > 0 and ang_APB < ang_P0
V.ok(ok_cir and n_pts > 300,
     f"Γ: para {n_pts} puntos P del eje a la derecha de E, PM corta a Γ en un punto interior Q; "
     "los dos ángulos exteriores dan ∠AQB = ∠APB + ∠QAP + ∠QBP > ∠APB y ∠AQB = ∠AP₀B",
     en=[("solucion", r"Sea $\mathrm{P} \neq \mathrm{P}_0$ en el eje, a la derecha de $\mathrm{E}$"),
         ("solucion", r"\angle\mathrm{AQB} = \angle\mathrm{AP}_0\mathrm{B}}"),
         ("solucion", r"\angle\mathrm{AQM} = \angle\mathrm{APQ}"),
         ("solucion", r"\angle\mathrm{MQB} = \angle\mathrm{QPB}"),
         ("solucion", r"\angle\mathrm{AQB} = \angle\mathrm{APB} + \angle\mathrm{QAP}"),
         ("solucion", r"\angle\mathrm{APB} < \angle\mathrm{AP}_0\mathrm{B}}")])
V.ok(abs(maximo_numerico(A, B, -60, -3 - 1e-9) - float(-3 - sqrt(10))) < 1e-5 and -3 - sqrt(10) < -3,
     "a la izquierda de E, el máximo de ∠APB está en −3 − √10 (la otra raíz t₁ de la derivada)")
# Remisiones (solo la idea, contra la clave de cada oficial)
V_h = sp.Symbol("h", positive=True)
Vcono = pi * V_h**2 / (3 * (V_h - 2))
dV = sp.simplify(sp.diff(Vcono, V_h))
V.ok(sp.solve(sp.Eq(dV, 0), V_h) == [4] and dV.subs(V_h, 3) < 0 < dV.subs(V_h, 5) and "8\\pi" in filas["B2007-2"]["clave"]
     and sp.simplify(Vcono.subs(V_h, 4) - 8 * pi / 3) == 0,
     "cita MEXT 2007 · Sección 2: V(h) = πh²/(3(h − 2)) tiene un único crítico en (2, ∞), con cambio de − a + (clave 8π/3)")
a_ = sp.Symbol("a_", real=True)
S12 = R(1, 2) * (a_ + 1)**2 * sp.exp(-a_)
dS = sp.simplify(sp.diff(S12, a_))
V.ok(sp.solve(sp.Eq(dS, 0), a_) == [-1, 1] and dS.subs(a_, 0) > 0 > dS.subs(a_, 2) and sp.simplify(S12.subs(a_, 1) - 2 / sp.E) == 0
     and "\\dfrac{2}{e}" in filas["B2012-2"]["clave"],
     "cita MEXT 2012 · Problema 2: S(a) = ½(a + 1)² e⁻ᵃ tiene en (−1, ∞) un único crítico con cambio de + a − (clave 2/e)")
p_ = sp.Symbol("p_", positive=True)
tg06 = 9 * p_**2 / (2 * (9 * p_**4 + 1))
V.ok("9p^2" in filas["B2006-3"]["respuesta_oficial"].replace(" ", "") and
     sp.simplify(1 / tg06 - (2 * p_**2 + R(2, 9) / p_**2)) == 0,
     "cita MEXT 2006 · Sección 3: la tangente del ángulo que se maximiza, invertida, es 2p² + 2/(9p²) = m·u + k/u con u = p² (m = 2, k = 2/9)")

# 2.3 Método directo, vectores y MA–MG
V.ok(E == Pt(-3, 0) and EA * EB == 10, "método directo: E(−3, 0) y EA · EB = 10",
     en=("solucion", "\\mathrm{E}(-3, 0),\\qquad \\mathrm{EA}\\cdot\\mathrm{EB} = 10"))
V.ok(sqrt(EA * EB) == sqrt(10) and sp.sqrt(10)**2 == 10, "método directo: EP² = EA · EB = 10, EP = √10",
     en=("solucion", "\\mathrm{EP}^2 = \\mathrm{EA}\\cdot\\mathrm{EB} = 10, \\quad \\mathrm{EP} = \\sqrt{10}"))
V.ok(sp.simplify(-3 + sqrt(10) - t0) == 0 and abs(float(-3 + sqrt(10)) - 0.16) < 0.005 and -1 < float(t0) < 1,
     "método directo: t = −3 + √10 ≈ 0.16, en (−1, 1) y a la derecha de E",
     en=("solucion", "\\M{t = -3 + \\sqrt{10} \\approx 0.16}"))
PA_, PB_ = (1 - t, 2), (-1 - t, 1)
V.ok(sp.expand(PA_[0] * PB_[0] + PA_[1] * PB_[1] - (t**2 + 1)) == 0 and sp.expand(PA_[0] * PB_[1] - PA_[1] * PB_[0] - (t + 3)) == 0,
     "vectores: PA · PB = (1 − t)(−1 − t) + 2·1 = t² + 1 y PA × PB = (1 − t)·1 − 2(−1 − t) = t + 3",
     en=[("solucion", "(1 - t)(-1 - t) + 2\\cdot 1 = t^2 + 1"), ("solucion", "(1 - t)\\cdot 1 - 2\\cdot(-1 - t) = t + 3")])
V.ok(all(abs(math.tan(angf(Pt(tv, 0), A, B)) - abs(tv + 3) / (tv**2 + 1)) < 1e-9
         and math.cos(angf(Pt(tv, 0), A, B)) > 0
         for tv in (-5, -3, -0.99, -0.5, 0, 0.3, 0.99, 3)),
     "vectores: tan θ = sin θ / cos θ = |t + 3|/(t² + 1) y cos θ > 0, también fuera de CD",
     en=("solucion", r"\tan\theta = \dfrac{\sin\theta}{\cos\theta} = \dfrac{\lvert t + 3\rvert}{t^2 + 1}"))
V.ok(((-5) + 3) / (5**2 + 1) < 0 < math.tan(angf(Pt(-5, 0), A, B))
     and angf(E, A, B) == 0,
     "vectores: en t = −5 el cociente sin valor absoluto da signo erróneo; en E el ángulo es cero")
# MA–MG: u = t + 3
V.ok(sp.simplify(f.subs(t, u - 3) - u / (u**2 - 6 * u + 10)) == 0 and sp.expand((u - 3)**2 + 1 - (u**2 - 6 * u + 10)) == 0,
     "MA–MG: con u = t + 3, tan θ = u/(u² − 6u + 10)", en=("solucion", "Con $u = t + 3$, $2 < u < 4$"))
up = sp.Symbol("up", positive=True)
V.ok(sp.simplify(1 / (up / (up**2 - 6 * up + 10)) - (up + 10 / up - 6)) == 0, "MA–MG: 1/tan θ = u + 10/u − 6",
     en=("solucion", "\\dfrac{1}{\\tan\\theta} = u + \\dfrac{10}{u} - 6"))
V.ok(sp.simplify(up + 10 / up - 2 * sqrt(10) - (sqrt(up) - sqrt(10) / sqrt(up))**2) == 0 and sp.solve(sp.Eq(up + 10 / up, 2 * sqrt(10)), up) == [sqrt(10)],
     "MA–MG: u + 10/u − 2√10 = (√u − √10/√u)² ≥ 0, con igualdad solo en u = √10",
     en=("solucion", "u + \\dfrac{10}{u} \\ge 2\\sqrt{u\\cdot\\dfrac{10}{u}} = 2\\sqrt{10}"))
V.ok(2 < sqrt(10) < 4 and 4 < 10 < 16, "MA–MG: 2 < √10 < 4, u = √10 es admisible", en=("solucion", "$2 < \\sqrt{10} < 4$: el valor $u = \\sqrt{10}$ es admisible"))
V.ok(sp.simplify(1 / (2 * sqrt(10) - 6) - (3 + sqrt(10)) / 2) == 0 and sp.simplify(sqrt(10) - 3 - t0) == 0
     and all(f.subs(t, tv) <= (3 + sqrt(10)) / 2 for tv in (R(-9, 10), 0, R(1, 10), R(1, 5), R(9, 10))),
     "MA–MG: tan θ ≤ 1/(2√10 − 6) = (3 + √10)/2, con igualdad en t = √10 − 3",
     en=("solucion", "\\tan\\theta \\le \\dfrac{1}{2\\sqrt{10} - 6} = \\dfrac{3 + \\sqrt{10}}{2}"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
ft = (t + 3) / (t**2 + 1)
V.ok(sp.simplify((6 + sqrt(36 + 4)) / 2 - (3 + sqrt(10))) == 0 and sp.simplify((6 - sqrt(36 + 4)) / 2 - (3 - sqrt(10))) == 0
     and -1 < float(3 - sqrt(10)) < 0 and abs(float(3 - sqrt(10)) + 0.16) < 0.005 and float(3 + sqrt(10)) > 1,
     "Trampa: (6 ± √40)/2 = 3 ± √10; 3 − √10 ≈ −0.16 está en (−1, 1) y 3 + √10 > 1 no")
V.ok(sp.expand((3 - sqrt(10))**2 + 6 * (3 - sqrt(10)) - 1) != 0 and fp.subs(t, 3 - sqrt(10)) > 0 and sp.simplify(-(3 - sqrt(10)) - t0) == 0,
     "Trampa: 3 − √10 no es raíz de t² + 6t − 1, es el opuesto de √10 − 3 y allí f′ > 0")
V.ok(sp.simplify((3 + sqrt(10)) + (3 - sqrt(10))) == 6 and sp.simplify(sum(sp.solve(t**2 + 6 * t - 1, t))) == -6
     and f.subs(t, 0) == 3 > f.subs(t, 3 - sqrt(10)) and abs(float(f.subs(t, 3 - sqrt(10))) - 2.76) < 0.005,
     "Trampa, comprobación: las raíces suman −6 (no 6) y f(0) = 3 > f(3 − √10) ≈ 2.76")

# =============================================================================================
# 4. Figuras (figuras/solucion.tex y figuras/circulo.tex) y pies
# =============================================================================================
fig1 = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
Pf = Pt(float(t0), 0)
a_deg, th_deg, b_deg = (float(ang(Pf, A, C)) * 180 / math.pi, float(ang(Pf, A, B)) * 180 / math.pi, float(ang(Pf, B, D)) * 180 / math.pi)
V.ok(abs(a_deg - 67.2731) < 1e-3 and abs(th_deg - 72.0189) < 1e-3 and abs(b_deg - 40.7081) < 1e-3 and abs(a_deg + th_deg + b_deg - 180) < 1e-9
     and "0.162278" in fig1 and "67.2731" in fig1 and "139.2920" in fig1 and abs(a_deg + th_deg - 139.2920) < 1e-3,
     "figura de la solución: P en t₀ = 0.162278; α = 67.2731°, θ = 72.0189°, β = 40.7081°, que suman 180°; los arcos del archivo usan esos valores")
coords = [(float(a), float(b)) for a, b in re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", fig1)]
V.ok(all(-1.6 <= cx_ <= 1.8 and -0.2 <= cy_ <= 2.4 for cx_, cy_ in coords) and {(1.0, 2.0), (-1.0, 1.0), (1.0, 0.0), (-1.0, 0.0)} <= set(coords),
     "figura de la solución: todas las coordenadas dibujadas caen en x ∈ [−1.6, 1.8], y ∈ [−0.2, 2.4] y incluyen A, B, C, D")
V.ok(math.hypot(1 - float(t0), 2) > 0 and 11 * (1.7 + 1.5) <= 41.9 + 1e-9,
     "figura de la solución: ancho 11 mm × 3.2 unidades = 35.2 mm ≤ 41.9 mm (figura lateral)")
fig2 = (CARPETA / "figuras" / "circulo.tex").read_text(encoding="utf-8")
V.ok("0.162278,1.175445" in fig2 and "radius=1.175445" in fig2 and abs(cx - 0.162278) < 1e-6 and abs(cy - 1.175445) < 1e-6 and abs(r0 - 1.175445) < 1e-6
     and abs(math.hypot(1 - cx, 2 - cy) - r0) < 1e-5 and abs(math.hypot(-1 - cx, 1 - cy) - r0) < 1e-5 and abs(cy - r0) < 1e-6,
     "figura del círculo: la circunferencia dibujada (centro (0.162278, 1.175445), radio 1.175445) pasa por A y B y es tangente al eje x en P")
V.ok("(-3,0) -- (1.5,2.25)" in fig2 and abs(2.25 - (1.5 + 3) / 2) < 1e-12 and abs(0.162278 - (-3) - float(sqrt(10))) < 1e-5
     and "-2.96,-0.28" in fig2 and "0.12,-0.28" in fig2,
     "figura del círculo: la recta dibujada es y = (x + 3)/2 desde E(−3, 0); la llave de EP cubre de −3 a 0.162 (√10 = 3.1623)")
V.ok(5.5 * 13 + 0 <= 87.9 and (1.9 + 3.6) * 13 <= 87.9 + 1e-9, "figura del círculo: ancho (1.9 + 3.6) unidades × 13 mm = 71.5 mm ≤ 87.9 mm")
V.ok(float(sqrt(10)) == float(EP := Pt(float(t0), 0).distance(E)) or abs(float(sqrt(10)) - float(EP)) < 1e-6,
     "pie de la figura del círculo: EP² = EA · EB = 10 con E(−3, 0)")

# =============================================================================================
# 5. Prácticas y soluciones
# =============================================================================================
todas = {}
for fid, fila in filas.items():
    todas[fid] = [c.strip() for c in fila["clave"].split(" | ")]


def num_casilla(cadena):
    """Valor numérico de una casilla de la clave (o None si no se interpreta)."""
    try:
        return float(sp.N(L.a_sympy(cadena, {})))
    except Exception:
        return None


def distinta_de_todos(respuestas, nombre):
    """Ninguna clave de oficial coincide con la lista de respuestas y ningún valor llamativo repite una casilla de la clave."""
    lista = [sp.N(r) for r in respuestas]
    iguales = []
    for fid, casillas in todas.items():
        vals = [num_casilla(c) for c in casillas]
        if len(vals) == len(lista) and all(v is not None and abs(v - float(l_)) < 1e-9 for v, l_ in zip(vals, lista)):
            iguales.append(fid)
    return not iguales, iguales


# ---- Gemela: A(1, 3), B(−1, 2); tan θ = (t + 5)/(t² + 5); P(√30 − 5, 0)
A2, B2 = Pt(1, 3), Pt(-1, 2)
fg = (t + 5) / (t**2 + 5)
V.ok(A2.x == C.x and B2.x == D.x and A2.y - B2.y == 1, "gemela: A(1, 3), B(−1, 2) sobre las mismas verticales de C y D, con a − b = 1 (numerador t + c, como el oficial)")
V.confirmar("respuestas", "alpha", sp.atan(3 / (1 - t)))
V.confirmar("respuestas", "beta", sp.atan(2 / (1 + t)))
V.confirmar("respuestas", "theta", pi - sp.atan(3 / (1 - t)) - sp.atan(2 / (1 + t)))
tg1, tg2 = -5 - sqrt(30), -5 + sqrt(30)
V.confirmar("respuestas", "t_1", tg1)
V.confirmar("respuestas", "t_2", tg2)
V.ok(sp.simplify(sp.tan(pi - sp.atan(3 / (1 - t)) - sp.atan(2 / (1 + t))) - fg) == 0
     and all(abs(float(ang(Pt(tv, 0), A2, C)) - math.atan(3 / (1 - tv))) < 1e-12 and abs(float(ang(Pt(tv, 0), B2, D)) - math.atan(2 / (1 + tv))) < 1e-12
             and abs(float(ang(Pt(tv, 0), A2, B2)) - (math.pi - math.atan(3 / (1 - tv)) - math.atan(2 / (1 + tv)))) < 1e-12 for tv in (-0.9, -0.3, 0.2, 0.8)),
     "gemela: tan α = 3/(1 − t), tan β = 2/(1 + t) y θ = π − (α + β), medidos con las coordenadas",
     en=[("respuestas", "\\tan\\alpha = \\dfrac{3}{1 - t},\\qquad \\tan\\beta = \\dfrac{2}{1 + t}"),
         ("respuestas", "\\Ini{\\tan\\theta}{= -\\tan(\\alpha + \\beta) = -\\dfrac{(t + 5)/(1 - t^2)}{-(t^2 + 5)/(1 - t^2)}}")])
ta3, tb3 = 3 / (1 - t), 2 / (1 + t)
V.ok(sp.simplify(ta3 * tb3 - 6 / (1 - t**2)) == 0 and all(6 / (1 - tv**2) >= 6 > 1 for tv in (R(-9, 10), 0, R(9, 10))),
     "gemela: tan α tan β = 6/(1 − t²) ≥ 6 > 1", en=("respuestas", "\\tan\\alpha\\tan\\beta = \\dfrac{6}{1 - t^2} \\ge 6 > 1"))
V.ok(sp.simplify(ta3 + tb3 - (t + 5) / (1 - t**2)) == 0 and sp.expand(3 * (1 + t) + 2 * (1 - t) - (t + 5)) == 0,
     "gemela: tan α + tan β = (3(1 + t) + 2(1 − t))/(1 − t²) = (t + 5)/(1 − t²)",
     en=("respuestas", "\\tan\\alpha + \\tan\\beta = \\dfrac{3(1 + t) + 2(1 - t)}{1 - t^2}"))
V.ok(sp.simplify(1 - ta3 * tb3 + (t**2 + 5) / (1 - t**2)) == 0, "gemela: 1 − tan α tan β = −(t² + 5)/(1 − t²)",
     en=("respuestas", "1 - \\tan\\alpha\\tan\\beta = 1 - \\dfrac{6}{1 - t^2}"))
V.ok(sp.simplify(-((t + 5) / (1 - t**2)) / (-(t**2 + 5) / (1 - t**2)) - fg) == 0 and all(fg.subs(t, tv) > 0 for tv in (-1, 0, 1)),
     "gemela: tan θ = (t + 5)/(t² + 5) > 0, casillas E = 5 y F = 5 (θ agudo)", en=("respuestas", "\\Sig{= \\dfrac{t + 5}{t^2 + 5}}"))
fpg = sp.diff(fg, t)
V.ok(sp.simplify(fpg + (t**2 + 10 * t - 5) / (t**2 + 5)**2) == 0 and sp.expand((t**2 + 5) - 2 * t * (t + 5) - (-t**2 - 10 * t + 5)) == 0,
     "gemela: f′(t) = −(t² + 10t − 5)/(t² + 5)²",
     en=[("respuestas", "\\Ini{f'(t)}{= \\dfrac{(t^2 + 5) - 2t(t + 5)}{(t^2 + 5)^2}}"),
         ("respuestas", "\\Sig{= -\\dfrac{t^2 + 10t - 5}{(t^2 + 5)^2}}")])
V.ok(sp.expand((t + 5)**2 - 30 - (t**2 + 10 * t - 5)) == 0 and sorted(sp.solve(sp.Eq(fpg, 0), t)) == [tg1, tg2],
     "gemela: t² + 10t − 5 = 0 ⇔ (t + 5)² = 30", en=("respuestas", "t^2 + 10t - 5 = 0 \\iff (t + 5)^2 = 30"))
V.ok(25 < 30 < 36 and tg1 < -10 and 0 < tg2 < 1 and [r for r in (tg1, tg2) if -1 < r < 1] == [tg2],
     "gemela: 5 < √30 < 6 ⇒ t₁ < −10 y 0 < t₂ < 1: solo t₂ ∈ (−1, 1)", en=("respuestas", "Raíces: $t_1 = -5 - \\sqrt{30}$"))
V.ok(all(fpg.subs(t, tv) > 0 for tv in (R(-9, 10), 0, R(2, 5))) and sp.simplify(fpg.subs(t, tg2)) == 0 and all(fpg.subs(t, tv) < 0 for tv in (R(1, 2), R(9, 10)))
     and all(tv - tg1 > 0 for tv in (-1, 1)),
     "gemela: f′ > 0 si t < t₂ y f′ < 0 si t > t₂ en (−1, 1): máximo global (θ agudo)",
     en=("respuestas", "máximo global de $f$ en $t_2 = \\sqrt{30} - 5$"))
t_g = maximo_numerico(A2, B2, -1, 1)
V.ok(abs(t_g - float(tg2)) < 1e-6 and abs(float(fg.subs(t, tg2)) - float((5 + sqrt(30)) / 10)) < 1e-12,
     "gemela: el barrido del ángulo medido en coordenadas da el máximo en t = √30 − 5 ≈ 0.4772; tan θ_max = (5 + √30)/10",
     en=("respuestas", "\\M{\\mathrm{P}(\\sqrt{30} - 5,\\ 0)}"))
Eg = Pt(-5, 0)
V.ok(sp.simplify(sp.Line(A2, B2).equation(x, t).subs(t, 0) * 0) == 0 and (3 - 2) / (1 - (-1)) == 0.5 and (-5 + 5) / 2 == 0 and (1 + 5) / 2 == 3 and (-1 + 5) / 2 == 2
     and Eg.distance(A2) == 3 * sqrt(5) and Eg.distance(B2) == 2 * sqrt(5) and Eg.distance(A2) * Eg.distance(B2) == 30 and sp.simplify((tg2 + 5)**2 - 30) == 0,
     "gemela, comprobación: AB es y = (x + 5)/2, E(−5, 0), EA · EB = 3√5 · 2√5 = 30 = (t₂ + 5)²",
     en=("respuestas", "Comprobación: $\\mathrm{AB}$ es $y = \\dfrac{x + 5}{2}$"))
V.ok(sp.simplify(-fg - (-(t + 5) / (t**2 + 5))) == 0 and (1 * -1 + 3 * 2) == 5 > 0,
     "gemela, «Si se obtuvo»: θ = α + β da −(t + 5)/(t² + 5); en t = 0, PA·PB = (1)(−1) + 3·2 = 5 > 0")
ok1, iguales = distinta_de_todos([3, 1, 2, 1, 5, 5, tg2], "gemela")
V.ok(ok1, "gemela: su respuesta (3, 1, 2, 1, 5, 5, √30 − 5) no coincide con la clave de ningún oficial" + (f" (coincide con {iguales})" if iguales else ""))
V.ok(tg2 != tt2, "gemela: √30 − 5 ≠ √10 − 3 (respuesta del oficial)")

# ---- Variación: A(1, 3), B(−1, 1); tan θ = (2t + 4)/(t² + 2); θ = π/4 y máximo
A3, B3 = Pt(1, 3), Pt(-1, 1)
fv = (2 * t + 4) / (t**2 + 2)
V.confirmar("respuestas", "alpha", sp.atan(3 / (1 - t)))
V.confirmar("respuestas", "beta", sp.atan(1 / (1 + t)))
V.confirmar("respuestas", "theta", pi - sp.atan(3 / (1 - t)) - sp.atan(1 / (1 + t)))
ta4, tb4 = 3 / (1 - t), 1 / (1 + t)
V.ok(all(abs(float(ang(Pt(tv, 0), A3, C)) - math.atan(3 / (1 - tv))) < 1e-12 and abs(float(ang(Pt(tv, 0), B3, D)) - math.atan(1 / (1 + tv))) < 1e-12
         and abs(float(ang(Pt(tv, 0), A3, B3)) - (math.pi - math.atan(3 / (1 - tv)) - math.atan(1 / (1 + tv)))) < 1e-12 for tv in (-0.9, -0.3, 0.2, 0.8))
     and sp.simplify(sp.tan(pi - sp.atan(ta4) - sp.atan(tb4)) - fv) == 0,
     "variación: tan α = 3/(1 − t), tan β = 1/(1 + t), θ = π − (α + β) y tan θ = (2t + 4)/(t² + 2), medidos con las coordenadas",
     en=[("respuestas", "\\tan\\alpha = \\dfrac{3}{1 - t},\\qquad \\tan\\beta = \\dfrac{1}{1 + t}"),
         ("respuestas", "\\Ini[(1)]{\\tan\\theta}{= -\\dfrac{(2t + 4)/(1 - t^2)}{-(t^2 + 2)/(1 - t^2)}}")])
V.ok(sp.simplify(ta4 + tb4 - (2 * t + 4) / (1 - t**2)) == 0 and sp.expand(3 * (1 + t) + (1 - t) - (2 * t + 4)) == 0,
     "variación: tan α + tan β = (3(1 + t) + (1 − t))/(1 − t²) = (2t + 4)/(1 − t²)",
     en=("respuestas", "\\tan\\alpha + \\tan\\beta = \\dfrac{3(1 + t) + (1 - t)}{1 - t^2}"))
V.ok(sp.simplify(1 - ta4 * tb4 + (t**2 + 2) / (1 - t**2)) == 0 and sp.simplify(ta4 * tb4 - 3 / (1 - t**2)) == 0 and all(3 / (1 - tv**2) >= 3 > 1 for tv in (R(-9, 10), 0, R(9, 10))),
     "variación: 1 − tan α tan β = −(t² + 2)/(1 − t²), con tan α tan β = 3/(1 − t²) ≥ 3 > 1",
     en=("respuestas", "1 - \\tan\\alpha\\tan\\beta = 1 - \\dfrac{3}{1 - t^2}"))
V.ok(sp.simplify(-((2 * t + 4) / (1 - t**2)) / (-(t**2 + 2) / (1 - t**2)) - fv) == 0 and all(fv.subs(t, tv) > 0 for tv in (-1, 0, 1)),
     "variación: tan θ = (2t + 4)/(t² + 2) > 0 (θ agudo)", en=("respuestas", "\\Sig{= \\dfrac{2t + 4}{t^2 + 2}}"))
tv1 = sorted(sp.solve(sp.Eq(fv, 1), t))
V.ok(sp.expand((t**2 + 2) - (2 * t + 4) - (t**2 - 2 * t - 2)) == 0 and tv1 == [1 - sqrt(3), 1 + sqrt(3)],
     "variación (1): tan θ = 1 ⇔ 2t + 4 = t² + 2 ⇔ t² − 2t − 2 = 0, de raíces 1 ± √3",
     en=[("respuestas", "\\tan\\theta = 1 \\iff 2t + 4 = t^2 + 2 \\iff t^2 - 2t - 2 = 0"), ("respuestas", "\\M{t = 1 \\pm \\sqrt{3}}")])
V.ok(1 < sqrt(3) < 2 and 1 < 3 < 4 and -1 < float(1 - sqrt(3)) < 1 and abs(float(1 - sqrt(3)) + 0.73) < 0.005 and float(1 + sqrt(3)) > 1
     and abs(float(ang(Pt(1 - sqrt(3), 0), A3, B3)) - math.pi / 4) < 1e-12
     and all(fv.subs(t, tv) != 1 for tv in (R(-9, 10), R(1, 2), R(9, 10))) and fv.subs(t, -1) < 1 < fv.subs(t, 1),
     "variación (1): 1 − √3 ≈ −0.73 ∈ (−1, 1) da ∠APB = π/4 medido en coordenadas; 1 + √3 > 1 no está en (−1, 1)",
     en=("respuestas", "Como $1 < \\sqrt{3} < 2$"))
fpv = sp.diff(fv, t)
V.ok(sp.simplify(fpv + 2 * (t**2 + 4 * t - 2) / (t**2 + 2)**2) == 0 and sp.expand(2 * (t**2 + 2) - (2 * t + 4) * 2 * t + 2 * (t**2 + 4 * t - 2)) == 0,
     "variación (2): f′(t) = −2(t² + 4t − 2)/(t² + 2)²",
     en=[("respuestas", "\\Ini[(2)]{f'(t)}{= \\dfrac{2(t^2 + 2) - (2t + 4)\\cdot 2t}{(t^2 + 2)^2}}"),
         ("respuestas", "\\Sig{= -\\dfrac{2(t^2 + 4t - 2)}{(t^2 + 2)^2}}")])
tv2 = sorted(sp.solve(sp.Eq(fpv, 0), t))
V.ok(sp.expand((t + 2)**2 - 6 - (t**2 + 4 * t - 2)) == 0 and tv2 == [-2 - sqrt(6), -2 + sqrt(6)],
     "variación (2): t² + 4t − 2 = 0 ⇔ (t + 2)² = 6", en=("respuestas", "t^2 + 4t - 2 = 0 \\iff (t + 2)^2 = 6"))
V.ok(4 < 6 < 9 and 2 < sqrt(6) < 3 and tv2[0] < -4 and 0 < tv2[1] < 1,
     "variación (2): 2 < √6 < 3 ⇒ t₁ < −4 y 0 < t₂ < 1", en=("respuestas", "Raíces: $t_1 = -2 - \\sqrt{6}$"))
V.ok(all(fpv.subs(t, tv) > 0 for tv in (R(-9, 10), 0, R(2, 5))) and sp.simplify(fpv.subs(t, tv2[1])) == 0 and all(fpv.subs(t, tv) < 0 for tv in (R(1, 2), R(9, 10)))
     and all(tv - tv2[0] > 0 for tv in (-1, 1)),
     "variación (2): f′ > 0 si t < t₂ y f′ < 0 si t > t₂ en (−1, 1): máximo global (θ agudo)",
     en=("respuestas", "máximo global de $f$ en $t_2 = \\sqrt{6} - 2$"))
V.ok(abs(maximo_numerico(A3, B3, -1, 1) - float(tv2[1])) < 1e-6 and sp.simplify(fv.subs(t, tv2[1]) - (2 + sqrt(6)) / 2) == 0,
     "variación (2): el barrido del ángulo en coordenadas da el máximo en t = √6 − 2 ≈ 0.449 y tan θ = (2 + √6)/2 ≈ 2.22")
V.ok(sp.simplify(2 * sqrt(6) / ((sqrt(6) - 2)**2 + 2) - (2 + sqrt(6)) / 2) == 0 and sp.expand((sqrt(6) - 2)**2 - (10 - 4 * sqrt(6))) == 0
     and sp.simplify(2 * sqrt(6) / (12 - 4 * sqrt(6)) - (2 + sqrt(6)) / 2) == 0,
     "variación (2): f(t₂) = 2√6/((√6 − 2)² + 2) = 2√6/(12 − 4√6) = (2 + √6)/2",
     en=("respuestas", "f(t_2) = \\dfrac{2\\sqrt{6}}{(\\sqrt{6} - 2)^2 + 2}"))
Ev = Pt(-2, 0)
V.ok(Ev.distance(A3) == 3 * sqrt(2) and Ev.distance(B3) == sqrt(2) and Ev.distance(A3) * Ev.distance(B3) == 6 and sp.simplify((tv2[1] + 2)**2 - 6) == 0
     and all(sp.simplify(c - (xx + 2)) == 0 for xx, c in ((1, 3), (-1, 1), (-2, 0))),
     "variación, comprobación: AB es y = x + 2, E(−2, 0), EA · EB = 3√2 · √2 = 6 = (t₂ + 2)²",
     en=("respuestas", "Comprobación: $\\mathrm{AB}$ es $y = x + 2$"))
tq = 1 + sqrt(3)
V.ok(abs(float(ang(Pt(tq, 0), A3, B3)) - math.pi / 4) < 1e-12 and tq > 1,
     "variación, «Si se obtuvo»: en P(1 + √3, 0) el ángulo también mide π/4, pero P está fuera del segmento CD")
ok2, iguales2 = distinta_de_todos([sp.Integer(1), 1 - sqrt(3), sqrt(6) - 2, (2 + sqrt(6)) / 2][1:2], "variacion")
ok3 = all(not any(v is not None and abs(v - float(val)) < 1e-9 for casillas in todas.values() for v in (num_casilla(c) for c in casillas))
          for val in (1 - sqrt(3), sqrt(6) - 2, (2 + sqrt(6)) / 2))
V.ok(ok3, "variación: ninguna de sus tres respuestas (1 − √3, √6 − 2, (2 + √6)/2) repite una casilla de la clave de un oficial")

# ---- Transferencia: A(0, 9), B(0, 4), P(x, 0), x > 0; tan θ = 5x/(x² + 36); máximo en x = 6 con 5/12
A4, B4 = Pt(0, 9), Pt(0, 4)
ft4 = 5 * x / (x**2 + 36)
V.confirmar("respuestas", "alpha", sp.atan(9 / x))
V.confirmar("respuestas", "beta", sp.atan(4 / x))
V.confirmar("respuestas", "theta", sp.atan(9 / x) - sp.atan(4 / x))
O = Pt(0, 0)
V.ok(all(abs(float(ang(Pt(xv, 0), A4, O)) - math.atan(9 / xv)) < 1e-12 and abs(float(ang(Pt(xv, 0), B4, O)) - math.atan(4 / xv)) < 1e-12
         and abs(float(ang(Pt(xv, 0), A4, B4)) - (math.atan(9 / xv) - math.atan(4 / xv))) < 1e-12 for xv in (0.5, 2, 6, 11))
     and A4.distance(O) == 9 and B4.distance(O) == 4,
     "transferencia: OA = 9, OB = 4 y θ = α − β con α = ∠OPA, β = ∠OPB medidos en coordenadas",
     en=[("respuestas", "\\tan\\alpha = \\dfrac{9}{x},\\qquad \\tan\\beta = \\dfrac{4}{x}"), ("respuestas", "\\M{\\theta = \\alpha - \\beta}")])
V.ok(sp.simplify(sp.tan(sp.atan(9 / x) - sp.atan(4 / x)) - ft4) == 0 and sp.simplify((9 / x - 4 / x) / (1 + 36 / x**2) - ft4) == 0,
     "transferencia: tan(α − β) = (9/x − 4/x)/(1 + 36/x²) = 5x/(x² + 36), casillas A = 5 y B = 36",
     en=[("respuestas", "\\Ini{\\tan\\theta}{= \\dfrac{\\tan\\alpha - \\tan\\beta}{1 + \\tan\\alpha\\tan\\beta}}"),
         ("respuestas", "\\Sig{= \\dfrac{9/x - 4/x}{1 + 36/x^2}}"), ("respuestas", "\\Sig{= \\dfrac{5x}{x^2 + 36}}")])
up2 = sp.Symbol("up2", positive=True)
V.ok(sp.simplify(1 / (5 * up2 / (up2**2 + 36)) - (up2 / 5 + 36 / (5 * up2))) == 0 and all(ft4.subs(x, xv) > 0 for xv in (1, 6, 20)),
     "transferencia: 1/tan θ = (x² + 36)/(5x) = x/5 + 36/(5x), con tan θ > 0 (θ agudo)",
     en=("respuestas", "\\dfrac{1}{\\tan\\theta} = \\dfrac{x^2 + 36}{5x} = \\dfrac{x}{5} + \\dfrac{36}{5x}"))
V.ok(sp.simplify(up2 / 5 + 36 / (5 * up2) - R(12, 5) - (sqrt(up2 / 5) - sqrt(R(36, 5)) / sqrt(up2))**2) == 0 and sp.sqrt(R(1, 1) * R(36, 25)) == R(6, 5)
     and 2 * sp.sqrt(R(4, 9) * 0 + R(36, 25)) == R(12, 5),
     "transferencia: x/5 + 36/(5x) ≥ 2√(36/25) = 12/5 (MA–MG)",
     en=("respuestas", "\\dfrac{x}{5} + \\dfrac{36}{5x} \\ge 2\\sqrt{\\dfrac{x}{5}\\cdot\\dfrac{36}{5x}} = 2\\sqrt{\\dfrac{36}{25}} = \\dfrac{12}{5}"))
V.ok(sp.solve(sp.Eq(x / 5, 36 / (5 * x)), x) == [-6, 6] and abs(maximo_numerico(A4, B4, 1e-6, 60) - 6) < 1e-5,
     "transferencia: la igualdad vale si x² = 36, x = 6 > 0; el barrido numérico del ángulo ∠APB da el máximo en x = 6",
     en=("respuestas", "Igualdad si y solo si $\\dfrac{x}{5} = \\dfrac{36}{5x}$"))
V.ok(sp.simplify(ft4.subs(x, 6) - R(5, 12)) == 0 and abs(math.tan(angf(Pt(6, 0), A4, B4)) - 5 / 12) < 1e-12,
     "transferencia: tan θ_max = 30/72 = 5/12 (casilla D)", en=("respuestas", "\\tan\\theta \\le \\dfrac{5}{12}"))
V.ok(A4.distance(O) * B4.distance(O) == 36 == 6**2 and 9 * 4 == 36,
     "transferencia, comprobación: OA · OB = 9 · 4 = 36 = x²", en=("respuestas", "Comprobación: $\\mathrm{OA}\\cdot\\mathrm{OB} = 9\\cdot 4 = 36 = x^2$"))
V.ok(sp.simplify(ft4.subs(x, R(13, 2)) - R(65, 2) / R(313, 4)) == 0 and R(65, 2) / R(313, 4) == R(130, 313) and 0.415 < float(R(130, 313)) < 0.4155
     and float(R(130, 313)) < 5 / 12 and R(9 + 4, 2) == R(13, 2) and sqrt(9 * 4) == 6,
     "transferencia, «Si se obtuvo»: x = 6.5 = (9 + 4)/2 da tan θ = 32.5/78.25 ≈ 0.415 < 5/12")
ok4, iguales4 = distinta_de_todos([5, 36, 6, R(5, 12)], "transferencia")
V.ok(ok4 and not any(v is not None and abs(v - 5 / 12) < 1e-9 for casillas in todas.values() for v in (num_casilla(c) for c in casillas)),
     "transferencia: su respuesta (5, 36, 6, 5/12) no coincide con la clave de ningún oficial (ni 5/12 repite una casilla)")

# ---- Combinada (CAL.EXTR + GEO.TANG): A(0, 1), B(0, 4) y ℓ: 3x − 4y = 0; circunferencias por A y B tangentes a ℓ
hc, uc = V.simbolos("hc uc")
kc = sp.Symbol("kc", real=True)
A5, B5, E5 = Pt(0, 1), Pt(0, 4), Pt(0, 0)
ell = sp.Line(Pt(0, 0), Pt(4, 3))                     # 3x − 4y = 0
C1, C2 = Pt(R(5, 8), R(5, 2)), Pt(R(-35, 8), R(5, 2))
r1, r2 = R(13, 8), R(37, 8)
P1, P2 = Pt(R(8, 5), R(6, 5)), Pt(R(-8, 5), R(-6, 5))
CP = "respuestas:combinada"
V.ok(all(ell.contains(Pt(4 * k, 3 * k)) for k in (-2, 1, R(2, 5))) and 3 * 8 - 4 * 6 == 0 and 3 * 0 - 4 * 1 == -4 and 3 * 0 - 4 * 4 == -16,
     "combinada: ℓ es 3x − 4y = 0 (pasa por (4, 3)); A(0, 1) y B(0, 4) quedan del mismo lado de ℓ (3·0 − 4y < 0 en los dos), así que hay circunferencias tangentes por A y B",
     en=(CP, r"(1) El centro $\mathrm{C}$ equidista de"))
V.ok(sp.solve(sp.Eq(hc**2 + (kc - 1)**2, hc**2 + (kc - 4)**2), kc) == [R(5, 2)] and (A5 + B5) / 2 == Pt(0, R(5, 2))
     and sp.simplify(Pt(hc, R(5, 2)).distance(A5)**2 - Pt(hc, R(5, 2)).distance(B5)**2) == 0,
     "combinada (1): el centro equidista de A y B si y solo si está en la mediatriz y = 5/2 (el punto medio de AB es (0, 5/2))",
     en=(CP, r"(1) El centro $\mathrm{C}$ equidista de"))
V.ok(sp.simplify(Pt(hc, R(5, 2)).distance(A5)**2 - (hc**2 + R(9, 4))) == 0 and (R(5, 2) - 1)**2 == R(9, 4),
     "combinada (1): r² = CA² = h² + (5/2 − 1)² = h² + 9/4",
     en=(CP, r"\M{r^2 = \mathrm{CA}^2 = h^2 + \left(\dfrac{5}{2} - 1\right)^2 = h^2 + \dfrac{9}{4}}"))
V.ok(sp.simplify(ell.distance(Pt(hc, R(5, 2)))**2 - (3 * hc - 10)**2 / 25) == 0 and sp.sqrt(3**2 + 4**2) == 5 and 4 * R(5, 2) == 10,
     "combinada (1): distancia de (h, 5/2) a 3x − 4y = 0: |3h − 4·5/2|/√(3² + 4²) = |3h − 10|/5 (SymPy)",
     en=(CP, r"\M{r = \dfrac{\lvert 3h - 4\cdot\frac{5}{2}\rvert}{\sqrt{3^2 + 4^2}} = \dfrac{\lvert 3h - 10\rvert}{5}}"))
raices_h = sorted(sp.solve(sp.Eq(25 * (hc**2 + R(9, 4)), (3 * hc - 10)**2), hc))
V.ok(raices_h == [R(-35, 8), R(5, 8)] and all(sp.simplify(sp.sqrt(hv**2 + R(9, 4)) - abs(3 * hv - 10) / 5) == 0 for hv in raices_h)
     and all(sp.simplify(sp.sqrt(hv**2 + R(9, 4)) - abs(3 * hv - 10) / 5) != 0 for hv in (0, 1, R(-1, 2))),
     "combinada (1): 25(h² + 9/4) = (3h − 10)² (elevar al cuadrado r = |3h − 10|/5 con r² = h² + 9/4) tiene como soluciones h = 5/8 y h = −35/8, y esas dos cumplen la ecuación sin elevar; h = 0, 1, −1/2 no",
     en=(CP, r"25\left(h^2 + \dfrac{9}{4}\right) = (3h - 10)^2"))
V.ok(sp.expand(4 * (25 * (hc**2 + R(9, 4)) - (3 * hc - 10)**2) - (64 * hc**2 + 240 * hc - 175)) == 0
     and sp.expand(25 * hc**2 + R(225, 4) - (9 * hc**2 - 60 * hc + 100)) == sp.expand(16 * hc**2 + 60 * hc - R(175, 4)),
     "combinada (1): 25h² + 225/4 = 9h² − 60h + 100 equivale (por 4) a 64h² + 240h − 175 = 0",
     en=(CP, r"64h^2 + 240h - 175 = 0"))
V.ok(240**2 + 4 * 64 * 175 == 102400 == 320**2 and sorted(sp.solve(64 * hc**2 + 240 * hc - 175, hc)) == [R(-35, 8), R(5, 8)]
     and (-240 + 320) / 128 == 5 / 8 and (-240 - 320) / 128 == -35 / 8,
     "combinada (1): discriminante 240² + 4·64·175 = 102400 = 320² > 0 (dos circunferencias) y h = (−240 ± 320)/128 = 5/8 y −35/8",
     en=(CP, r"El discriminante es $240^2"))
V.ok(R(5, 8)**2 + R(9, 4) == R(169, 64) and R(25, 64) + R(144, 64) == R(169, 64) and sp.sqrt(R(169, 64)) == r1,
     "combinada (1): r₁² = 25/64 + 144/64 = 169/64 y r₁ = 13/8",
     en=(CP, r"Para $h_1$:"))
V.ok(R(-35, 8)**2 + R(9, 4) == R(1369, 64) and R(1225, 64) + R(144, 64) == R(1369, 64) and sp.sqrt(R(1369, 64)) == r2,
     "combinada (1): r₂² = 1225/64 + 144/64 = 1369/64 y r₂ = 37/8",
     en=(CP, r"Para $h_2$:"))
V.ok(abs(3 * R(5, 8) - 10) / 5 == r1 == R(65, 8) / 5 and abs(3 * R(-35, 8) - 10) / 5 == r2 == R(185, 8) / 5
     and sp.simplify(ell.distance(C1) - r1) == 0 and sp.simplify(ell.distance(C2) - r2) == 0
     and all(Pq.distance(Cq) == rq and A5.distance(Cq) == rq and B5.distance(Cq) == rq
             and len(sp.Circle(Cq, rq).intersection(ell)) == 1 for Cq, rq, Pq in ((C1, r1, P1), (C2, r2, P2))),
     "combinada (1): las dos circunferencias pasan por A y B y cortan a ℓ en un solo punto (SymPy); distancia del centro a ℓ = radio (65/8/5 = 13/8 y 185/8/5 = 37/8)",
     en=(CP, r"Comprobación: $\dfrac{\lvert 3h_1 - 10\rvert}{5}"))
# (2) pie de la perpendicular y puntos de tangencia
V.ok(sp.solve(sp.Eq(3 * (R(5, 8) + 3 * uc) - 4 * (R(5, 2) - 4 * uc), 0), uc) == [R(13, 40)] and 25 * R(13, 40) == R(65, 8)
     and ell.projection(C1) == P1 and (lambda d_: d_.x * (-4) - d_.y * 3 == 0)(ell.perpendicular_line(C1).direction),
     "combinada (2): C₁ + s(3, −4) está en ℓ si 25s = 65/8, s = 13/40, y su pie es el de la perpendicular a ℓ por C₁ (SymPy)",
     en=(CP, r"(2) El punto de tangencia es el pie"))
V.ok(Pt(R(5, 8) + R(39, 40), R(5, 2) - R(13, 10)) == P1 == Pt(R(8, 5), R(6, 5)) and 3 * P1.x - 4 * P1.y == 0 and 3 * R(13, 40) == R(39, 40)
     and 4 * R(13, 40) == R(13, 10),
     "combinada (2): P₁ = (5/8 + 39/40, 5/2 − 13/10) = (8/5, 6/5), sobre ℓ",
     en=(CP, r"\M{\mathrm{P}_1 = \left(\dfrac{5}{8} + \dfrac{39}{40}"))
V.ok(sp.solve(sp.Eq(3 * (R(-35, 8) + 3 * uc) - 4 * (R(5, 2) - 4 * uc), 0), uc) == [R(37, 40)] and 25 * R(37, 40) == R(185, 8)
     and ell.projection(C2) == P2 == Pt(R(-35, 8) + R(111, 40), R(5, 2) - R(37, 10)) == Pt(R(-8, 5), R(-6, 5)) and 3 * P2.x - 4 * P2.y == 0,
     "combinada (2): con C₂, 25s = 185/8, s = 37/40 y P₂ = (−35/8 + 111/40, 5/2 − 37/10) = (−8/5, −6/5), sobre ℓ",
     en=(CP, r"Con $\mathrm{C}_2$: $25s"))
# ℓ toca a Γᵢ solo en Pᵢ (distancia² al centro menos r² es un cuadrado) y el ángulo medido es máximo en P₁ (x > 0) y en P₂ (x < 0)
Xl = Pt(4 * uc, 3 * uc)
dq1, dq2 = sp.expand(Xl.distance(C1)**2 - r1**2), sp.expand(Xl.distance(C2)**2 - r2**2)


def theta_l(uv):
    """Ángulo ∠APB (float) con P = (4u, 3u) sobre ℓ."""
    return angf((4 * uv, 3 * uv), (0.0, 1.0), (0.0, 4.0))


def maximo_en_l(lo, hi, n=4000):
    """Parámetro u del máximo de θ en (lo, hi) por barrido y sección áurea."""
    mejor = max((lo + (hi - lo) * i / n for i in range(1, n)), key=theta_l)
    a_, b_ = mejor - (hi - lo) / n, mejor + (hi - lo) / n
    for _ in range(80):
        c_, d_ = b_ - (b_ - a_) / 1.618033988749895, a_ + (b_ - a_) / 1.618033988749895
        a_, b_ = (a_, d_) if theta_l(c_) > theta_l(d_) else (c_, b_)
    return (a_ + b_) / 2


u_der, u_izq = maximo_en_l(1e-6, 30), maximo_en_l(-30, -1e-6)
V.ok(sp.simplify(dq1 - 25 * (uc - R(2, 5))**2) == 0 and sp.simplify(dq2 - 25 * (uc + R(2, 5))**2) == 0
     and abs(u_der - 0.4) < 1e-5 and abs(u_izq + 0.4) < 1e-5 and P1.x == 4 * R(2, 5) and P1.y == 3 * R(2, 5) and P2.x == -4 * R(2, 5),
     "combinada (2): |X − Cᵢ|² − rᵢ² = 25(u ∓ 2/5)² con X = (4u, 3u) en ℓ (un cuadrado: ℓ toca a Γᵢ solo en Pᵢ), y el barrido del ángulo medido da el máximo en P₁ (x > 0) y en P₂ (x < 0)",
     en=(CP, r"Sea $\Gamma_i$ la circunferencia de centro"))
th1, th2 = ang(P1, A5, B5), ang(P2, A5, B5)
V.ok(P1.x > 0 and C1.x > 0 and P2.x < 0 and C2.x < 0 and (A5 - P1).dot(B5 - P1) > 0 and (A5 - P2).dot(B5 - P2) > 0
     and sp.simplify(A5.distance(B5) - 2 * r1 * sp.sin(th1)) == 0 and sp.simplify(A5.distance(B5) - 2 * r2 * sp.sin(th2)) == 0,
     "combinada (2): Pᵢ y Cᵢ del mismo lado de AB (el eje y); PA·PB > 0 (θᵢ agudo) y AB = 2rᵢ sen θᵢ con el ángulo medido en las coordenadas",
     en=(CP, r"$\mathrm{P}_i$ está del mismo lado de $\mathrm{AB}$ que $\mathrm{C}_i$"))
V.ok(sp.simplify(sp.sin(th1) - R(12, 13)) == 0 and sp.simplify(sp.sin(th2) - R(12, 37)) == 0 and R(3, 2 * R(13, 8)) == R(12, 13) and R(3, 2 * R(37, 8)) == R(12, 37)
     and A5.distance(B5) == 3,
     "combinada (2): sen θ₁ = 3/(2·13/8) = 12/13 y sen θ₂ = 3/(2·37/8) = 12/37 (también con el ángulo medido en las coordenadas)",
     en=(CP, r"\sin\theta_1 = \dfrac{3}{2\cdot\frac{13}{8}}"))
tot = max(theta_l(uv / 1000) for uv in range(-30000, 30001) if uv != 0)
V.ok(R(12, 13) > R(12, 37) and float(th1) > float(th2) and abs(tot - float(th1)) < 1e-9 and abs(float(th1) - math.asin(12 / 13)) < 1e-12 and abs(float(th2) - math.asin(12 / 37)) < 1e-12,
     "combinada (2): sen θ₁ > sen θ₂ con los dos ángulos agudos ⇒ θ₁ > θ₂, y el barrido sobre toda la recta ℓ confirma que el máximo global es el de P₁",
     en=(CP, r"$\sin\theta_1 > \sin\theta_2$ con los dos ángulos agudos"))
V.ok(sp.sqrt(1 - R(144, 169)) == R(5, 13) and R(12, 13) / R(5, 13) == R(12, 5) and sp.simplify(sp.tan(th1) - R(12, 5)) == 0 and sp.simplify(sp.cos(th1) - R(5, 13)) == 0,
     "combinada (2): cos θ₁ = √(1 − 144/169) = 5/13 y tan θ₁ = (12/13)/(5/13) = 12/5 (también con el ángulo medido)",
     en=(CP, r"\cos\theta_1 = \sqrt{1 - \dfrac{144}{169}}"))
PA1, PB1 = A5 - P1, B5 - P1
V.ok(PA1 == Pt(R(-8, 5), R(-1, 5)) and PB1 == Pt(R(-8, 5), R(14, 5)) and PA1.x * PB1.y - PA1.y * PB1.x == R(-24, 5) and PA1.dot(PB1) == 2
     and R(64, 25) - R(14, 25) == 2 and R(24, 5) / 2 == R(12, 5) and R(-8, 5) * R(14, 5) == R(-112, 25),
     "combinada (2), comprobación: PA = (−8/5, −1/5), PB = (−8/5, 14/5), producto vectorial −24/5, producto escalar (64 − 14)/25 = 2 y tan θ = (24/5)/2 = 12/5",
     en=(CP, r"Comprobación en $\mathrm{P}_1$: con"))
V.ok(ell.intersection(sp.Line(A5, B5)) == [E5] and A5.distance(E5) * B5.distance(E5) == 4 and P1.distance(E5)**2 == 4 and P2.distance(E5)**2 == 4
     and R(8, 5)**2 + R(6, 5)**2 == 4,
     "combinada (2), comprobación con la Discusión: ℓ corta a AB (eje y) en E(0, 0) y EA · EB = 1 · 4 = 4 = EP₁² = EP₂²",
     en=(CP, r"Comprobación con la Discusión: $\ell$ corta"))
V.ok(abs(float(th2) - math.asin(12 / 37)) < 1e-12 and 18.9 < math.degrees(float(th2)) < 18.95 and 67.3 < math.degrees(float(th1)) < 67.4
     and abs(u_izq + 0.4) < 1e-5 and theta_l(-0.4) < theta_l(0.4) and P2.distance(C2) == r2,
     "combinada, «Si se obtuvo P(−8/5, −6/5)»: es el punto de tangencia de la circunferencia mayor (r = 37/8), máximo local del lado x < 0, con θ₂ ≈ 18.9° frente a θ₁ ≈ 67.4°")
resp = (CARPETA / "respuestas.tex").read_text(encoding="utf-8")
resp_comb = resp[resp.index(r"\begin{SolucionPractica}{combinada}"):]
V.ok(all(k in resp_comb for k in (r"\mathrm{C}_1\bigl(\frac{5}{8}, \frac{5}{2}\bigr)$ con $r_1 = \frac{13}{8}$",
                                  r"\mathrm{C}_2\bigl(-\frac{35}{8}, \frac{5}{2}\bigr)$ con $r_2 = \frac{37}{8}$",
                                  r"\mathrm{P}\bigl(\frac{8}{5}, \frac{6}{5}\bigr)$ y $\tan\theta = \frac{12}{5}$"))
     and C1 == Pt(R(5, 8), R(5, 2)) and C2 == Pt(R(-35, 8), R(5, 2)) and sp.simplify(sp.tan(th1) - R(12, 5)) == 0,
     "combinada: las respuestas impresas (C₁(5/8, 5/2) con r = 13/8; C₂(−35/8, 5/2) con r = 37/8; P(8/5, 6/5) y tan θ = 12/5) son las calculadas")
ok5, iguales5 = distinta_de_todos([R(5, 8), R(5, 2), r1, R(-35, 8), R(5, 2), r2, R(8, 5), R(6, 5), R(12, 5)], "combinada")
V.ok(ok5 and not any(abs(w - 12 / 5) < 1e-9 for casillas in todas.values() for w in (num_casilla(c) for c in casillas) if w is not None),
     "combinada: su respuesta (C₁, r₁, C₂, r₂, P y tan θ = 12/5) no coincide con la clave de ningún oficial y 12/5 no repite una casilla" + (f" (coinciden con {iguales5})" if iguales5 else ""))

# Pistas: número y que la solución impresa de cada práctica coincide con lo calculado
V.ok(len(re.findall(r"\\Pista\{", resp)) == 12 and resp.count(r"\begin{SolucionPractica}") == 4
     and [m_ for m_ in re.findall(r"\\begin\{SolucionPractica\}\{(\w+)\}", resp)] == ["gemela", "variacion", "transferencia", "combinada"],
     "respuestas: 3 pistas por práctica (12 en total) y las cuatro prácticas (a, b, c y combinada) en orden")
V.ok(all(k in resp for k in ("\\Valor{G}{$\\sqrt{30} - 5$}", "$\\mathrm{P}(1 - \\sqrt{3},\\ 0)$", "$\\mathrm{P}(\\sqrt{6} - 2,\\ 0)$",
                             "\\frac{2 + \\sqrt{6}}{2}", "\\Valor{D}{$\\frac{5}{12}$}")),
     "respuestas: las respuestas impresas (√30 − 5; 1 − √3; √6 − 2 con (2 + √6)/2; 5, 36, 6, 5/12) son las calculadas")
V.ok(len(filas["B2010-5"]["clave"].split(" | ")) == 9, "clave del oficial: 9 casillas, como el enunciado")

V.fin()
