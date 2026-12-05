"""Verificación de la Herramienta «Extremos y optimización con la derivada» (CAL.EXTR).

Uso:  python contenido/herramientas/CAL.EXTR/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, c, h, X = V.simbolos("x c h X")
R = sp.Rational

# 1. Renglones teóricos de la demostración (criterio de Fermat, TVM, Weierstrass, regla de la cadena)
f_gen = sp.Function("f")
g_gen = sp.Function("g")
phi_gen = sp.Function("phi")

# Fermat: para un máximo local típico -(x - c)^2, el cociente incremental es <= 0 para h > 0 y >= 0 para h < 0
q_max = sp.simplify((-(c + h - c)**2 - 0) / h)
V.ok(q_max == -h and sp.limit(q_max, h, 0) == 0,
     "Fermat: cociente incremental en máximo local cambia de signo con h y tiende a f'(c) = 0",
     en=("herramienta", "Si $c \\in (a, b)$ es máximo local"))

# Cambio de signo por TVM: f(x) - f(c) = f'(xi)(x - c) < 0 a ambos lados cuando f' pasa de + a -
V.ok(sp.diff(-(x - c)**2, x).subs(x, c - 1) > 0 and sp.diff(-(x - c)**2, x).subs(x, c + 1) < 0,
     "criterio de cambio de signo: f' > 0 a la izquierda y f' < 0 a la derecha implica máximo local",
     en=("herramienta", "Si $f' > 0$ en $(c - \\delta, c)$"))

# Sin cambio de signo no hay extremo: f' > 0 a ambos lados de c da f(x) < f(c) a la izquierda y f(x) > f(c) a la derecha
# (por el TVM, f(x) - f(c) = f'(xi)(x - c)); ejemplo p(x) = x^3 con p'(0) = 0 y p' = 3x^2 >= 0
px = x**3
dpx = sp.diff(px, x)
xi, = V.simbolos("xi", positive=True)
V.ok(dpx == 3 * x**2 and dpx.subs(x, 0) == 0 and dpx.subs(x, -1) > 0 and dpx.subs(x, 1) > 0
     and px.subs(x, -1) < px.subs(x, 0) < px.subs(x, 1)
     and sp.expand(px - px.subs(x, 0) - dpx.subs(x, xi) * (x - 0)).subs(x, 0) == 0
     and all(dpx.subs(x, z) * (z - 0) < 0 for z in (-2, -1)) and all(dpx.subs(x, z) * (z - 0) > 0 for z in (1, 2)),
     "sin cambio de signo: p(x) = x³ cumple p'(0) = 0 y p' = 3x² ≥ 0; p(x) − p(0) = p'(ξ)(x − 0) tiene el signo de x (<0 a la izquierda, >0 a la derecha): sin extremo",
     en=("herramienta", "Si $f' > 0$ a ambos lados de $c$"))

# Weierstrass en [a, b]: todos los candidatos son críticos interiores y extremos a, b
# Comprobación no vacua sobre un polinomio de prueba p(x) = x^3 - 3x en [-2, 3]:
p_test = x**3 - 3 * x
crits_test = [r for r in sp.solve(sp.diff(p_test, x), x) if -2 < r < 3]
cands_test = [-2, 3] + crits_test
vals_test = [p_test.subs(x, z) for z in cands_test]
V.ok(crits_test == [-1, 1] and max(vals_test) == p_test.subs(x, 3) == 18
     and min(vals_test) == p_test.subs(x, -2) == p_test.subs(x, 1) == -2
     and all(sp.diff(p_test, x).subs(x, r) == 0 for r in crits_test),
     "Weierstrass: en [a, b] continuo y derivable en (a, b), extremos globales en f'(c) = 0 o en {a, b} (test x³-3x en [-2,3])",
     en=("herramienta", "Por ser $f$ continua en $[a, b]$"))

# Crítico único en un intervalo cualquiera: ejemplos no vacuos en cuatro tipos de intervalo
xp = sp.Symbol("xp", positive=True)
fu = xp + 1 / xp
dfu = sp.diff(fu, xp)
V.ok(sp.solve(dfu, xp) == [1] and dfu.subs(xp, R(1, 2)) < 0 and dfu.subs(xp, 2) > 0
     and sp.simplify(fu - 2 - (xp - 1)**2 / xp) == 0,
     "crítico único: x + 1/x en (0, ∞) tiene f' = 0 solo en 1, de − a +, y f(x) − f(1) = (x − 1)²/x > 0 para x ≠ 1",
     en=("herramienta", "Por el teorema del valor medio, $f$ decrece estrictamente"))
# Mismo ejemplo en un intervalo cerrado no acotado [1/2, ∞), en uno semicerrado (0, 3] y para el máximo (signos invertidos):
# el valor en el crítico es el global sin tocar la frontera (f(1/2) = 5/2, f(3) = 10/3, ambos > 2)
V.ok(fu.subs(xp, 1) == 2 and fu.subs(xp, R(1, 2)) == R(5, 2) and fu.subs(xp, 3) == R(10, 3)
     and all(fu.subs(xp, z) > 2 for z in (R(1, 2), R(3, 4), R(3, 2), 3, 10))
     and (-fu).subs(xp, 1) == -2 and all((-fu).subs(xp, z) < -2 for z in (R(1, 2), 2, 10))
     and sp.diff(-fu, xp).subs(xp, R(1, 2)) > 0 and sp.diff(-fu, xp).subs(xp, 2) < 0,
     "crítico único en [1/2, ∞) y en (0, 3]: x + 1/x ≥ f(1) = 2; con los signos invertidos, −(x + 1/x) ≤ −2",
     en=("herramienta", "(máximo, con los signos invertidos)"))
# Propiedad de Darboux (el paso «f' no cambia de signo sin anularse»): en el ejemplo, f' = 1 − 1/x² es negativa en todo (0, 1) y positiva en todo (1, ∞)
V.ok(sp.factor(dfu) == (xp - 1) * (xp + 1) / xp**2
     and all(dfu.subs(xp, z) < 0 for z in (R(1, 100), R(1, 2), R(99, 100)))
     and all(dfu.subs(xp, z) > 0 for z in (R(101, 100), 2, 100)),
     "f' = (x − 1)(x + 1)/x² solo se anula en 1: signo constante en (0, 1) (negativo) y en (1, ∞) (positivo)",
     en=("herramienta", "Si $f' \\neq 0$ salvo en $c$, $f'$ no cambia de signo"))

# Regla de la cadena para y = g(phi(x)) con phi'(x) > 0 (y phi'(x) < 0)
d_comp = sp.diff(g_gen(phi_gen(x)), x)
d_esperada = sp.Subs(sp.diff(g_gen(X), X), X, phi_gen(x)) * sp.diff(phi_gen(x), x)
V.ok(sp.simplify(d_comp - d_esperada) == 0,
     "regla de la cadena: d/dx g(phi(x)) = g'(phi(x))·phi'(x); si phi' > 0, mismo signo que g'(X)",
     en=("herramienta", "Con $y = g(\\phi(x))$, $\\dfrac{dy}{dx}"))

# Sustitución decreciente X = 2^(-x) con g(X) = X² − 4X: el mínimo de g en X = 2 es el mínimo de y en x = −1 (mismo tipo)
gd = X**2 - 4 * X
yd = gd.subs(X, 2**(-x))
x_d = sp.solve(sp.diff(yd, x), x)
V.ok(sp.diff(gd, X, 2) > 0 and x_d == [-1] and 2**(-x_d[0]) == 2 and sp.diff(yd, x, 2).subs(x, -1) > 0
     and sp.diff(2**(-x), x).subs(x, 0) < 0
     and sp.simplify(yd.subs(x, -1) - gd.subs(X, 2)) == 0
     and sp.diff(yd, x).subs(x, -2) < 0 < sp.diff(yd, x).subs(x, 0),
     "φ' < 0: con X = 2^(−x) y g(X) = X² − 4X, el mínimo de g (X = 2) es el mínimo de y (x = −1); y' = g'(X)φ'(x) cambia de − a + en x",
     en=("herramienta", "si $\\phi'(x) < 0$, el orden se invierte"))

# Composición exterior monótona: ψ = tan en (0, π/2) es estrictamente creciente; y el caso decreciente (ψ = −u)
th = sp.Symbol("th", positive=True)
V.ok(sp.simplify(sp.diff(sp.tan(th), th) - (1 + sp.tan(th)**2)) == 0 and (1 + sp.tan(R(1, 2))**2) > 0
     and sp.tan(R(1, 2)) < sp.tan(1) < sp.tan(R(3, 2))
     and sp.diff(-fu, xp).subs(xp, 2) == -sp.diff(fu, xp).subs(xp, 2),
     "composición exterior: tan es estrictamente creciente en (0, π/2) (tan' = 1 + tan² > 0); con ψ(u) = −u decreciente máximo y mínimo se intercambian",
     en=("herramienta", "Si $\\psi$ es estrictamente creciente en el recorrido de $f$:"))

# tan crece en cada rama, (−π/2, π/2) y (π/2, π), pero no es monótona en (0, π).
# Rama a rama (simbólico): tan' = 1 + tan² con 1 + T² > 0 para todo T real, y cada rama está contenida en el dominio de continuidad
# de tan; en (0, π) el polo π/2 interrumpe el dominio, y los valores 1 < 2 con tan 1 > 0 > tan 2 lo confirman.
from sympy.calculus.util import continuous_domain  # noqa: E402
x_r = sp.Symbol("x_r", real=True)
T_r = sp.Symbol("T_r", real=True)
rama_a = sp.Interval.open(-sp.pi / 2, sp.pi / 2)
rama_b = sp.Interval.open(sp.pi / 2, sp.pi)
dom_0pi = continuous_domain(sp.tan(x_r), x_r, sp.Interval.open(0, sp.pi))
V.ok(sp.simplify(sp.diff(sp.tan(x_r), x_r) - (1 + sp.tan(x_r)**2)) == 0 and (1 + T_r**2).is_positive
     and rama_a.is_subset(continuous_domain(sp.tan(x_r), x_r, rama_a))
     and rama_b.is_subset(continuous_domain(sp.tan(x_r), x_r, rama_b))
     and not sp.Interval.open(0, sp.pi).is_subset(dom_0pi) and sp.pi / 2 not in dom_0pi
     and sp.tan(1) > 0 > sp.tan(2),
     "tan crece en (−π/2, π/2) y en (π/2, π): tan' = 1 + tan² > 0 (1 + T² > 0 para todo T) y cada rama está en el dominio de tan; en (0, π) falla (polo π/2): 1 < 2 con tan 1 > 0 > tan 2")

# Verificación concreta de cambio de variable monótono X = 2^x > 0
phi_2 = 2**x
V.ok(sp.simplify(sp.diff(phi_2, x) - 2**x * sp.log(2)) == 0 and float(sp.log(2)) > 0,
     "ejemplo de cambio monótono: (2^x)' = 2^x ln 2 > 0 para todo x real")

# 3. Remisiones a otros oficiales, contra su clave oficial: cada una comparte de verdad la idea que se cita
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
quitar = lambda t: t.replace(" ", "")

# B2006-1-3: t = log₂x (creciente y sobre ℝ), cuadrática en t: basta el vértice
t, = V.simbolos("t")
f0613 = t**2 + t / 2 + 1  # (log₂x)² + log₄x + 1 con log₄x = t/2
V.ok(sp.solve(sp.diff(f0613, t), t) == [-R(1, 4)] and f0613.subs(t, -R(1, 4)) == R(15, 16)
     and probs["B2006-1-3"]["clave"].strip() == r"\dfrac{15}{16}",
     "cita B2006-1-3: con t = log₂x (creciente, imagen ℝ) la función es t² + t/2 + 1, mínimo 15/16 en t = −1/4 (clave oficial)")

# B2007-2: V(h) = πh²/(3(h − 2)) en (2, ∞): único crítico h = 4, de − a +; y por MA–MG con u = h − 2: (u + 2)²/u = u + 4 + 4/u ≥ 8
h_, u_ = sp.symbols("h_ u_", positive=True)
V07 = sp.pi * h_**2 / (3 * (h_ - 2))
crit07 = [z for z in sp.solve(sp.diff(V07, h_), h_) if z > 2]
V.ok(crit07 == [4] and sp.diff(V07, h_).subs(h_, 3) < 0 and sp.diff(V07, h_).subs(h_, 5) > 0
     and V07.subs(h_, 4) == 8 * sp.pi / 3
     and sp.simplify((u_ + 2)**2 / u_ - (u_ + 4 + 4 / u_)) == 0
     and quitar(probs["B2007-2"]["clave"]).endswith(r"\dfrac{8\pi}{3}"),
     "cita B2007-2: V = πh²/(3(h − 2)) en (2, ∞) tiene un único crítico, h = 4, de − a +, y V(4) = 8π/3 (clave oficial)")
V.ok(sp.simplify(V07.subs(h_, u_ + 2) - sp.pi / 3 * (u_ + 4 / u_ + 4)) == 0
     and sp.sqrt(R(4, 1) / 1) == 2 and sp.pi / 3 * (2 * sp.sqrt(1 * 4) + 4) == 8 * sp.pi / 3,
     "cita B2007-2 con MA–MG: con u = h − 2, V = (π/3)(u + 4/u + 4), forma m·u + k/u más una constante; u + 4/u ≥ 4 con igualdad en u = 2 (h = 4), y V = 8π/3")

# B2012-2: S(a) = ½(a + 1)²e^{−a} en (−1, ∞): S' = ½(1 − a)(a + 1)e^{−a}, único cero a = 1 (a = −1 excluido), de + a −
a_ = sp.Symbol("a_", real=True)
S12b = (a_ + 1)**2 * sp.exp(-a_) / 2
dS = sp.simplify(sp.diff(S12b, a_) - (1 - a_) * (a_ + 1) * sp.exp(-a_) / 2)
V.ok(dS == 0 and [z for z in sp.solve(sp.diff(S12b, a_), a_) if z > -1] == [1]
     and sp.diff(S12b, a_).subs(a_, 0) > 0 and sp.diff(S12b, a_).subs(a_, 2) < 0
     and sp.simplify(S12b.subs(a_, 1) - 2 / sp.E) == 0 and r"\dfrac{2}{e}" in probs["B2012-2"]["clave"],
     "cita B2012-2: S' = ½(1 − a)(a + 1)e^{−a} solo se anula en a = 1 dentro de (−1, ∞), de + a −: máximo global 2/e (clave oficial)")

# B2008-3: F(x) = ∫₁ˣ (3t³ − x²t) dt = x⁴/4 + x²/2 − 3/4, F' = x³ + x: único crítico x = 0 en ℝ, de − a +
tt, = V.simbolos("tt")
F08 = sp.integrate(3 * tt**3 - x**2 * tt, (tt, 1, x))
V.ok(sp.expand(F08 - (x**4 / 4 + x**2 / 2 - R(3, 4))) == 0 and sp.expand(sp.diff(F08, x) - (x**3 + x)) == 0
     and sp.solve(sp.diff(F08, x), x) == [0] and sp.diff(F08, x).subs(x, -1) < 0 < sp.diff(F08, x).subs(x, 1)
     and F08.subs(x, 0) == -R(3, 4) and quitar(probs["B2008-3"]["clave"]).endswith(r"-\dfrac{3}{4}"),
     "cita B2008-3: F(x) = x⁴/4 + x²/2 − 3/4, F' = x³ + x solo se anula en 0 (de − a +): mínimo global −3/4 en ℝ (clave oficial)")

# B2010-5: tan θ = (t + 3)/(t² + 1) en (−1, 1), positiva ⇒ θ agudo, donde tan crece: θ y tan θ se maximizan en el mismo t = √10 − 3
tq = sp.Symbol("tq", real=True)
tan_a, tan_b = 2 / (1 - tq), 1 / (1 + tq)
tan_th = sp.simplify(-(tan_a + tan_b) / (1 - tan_a * tan_b))
theta = sp.pi - sp.atan(tan_a) - sp.atan(tan_b)
t_star = sp.sqrt(10) - 3
crit10 = [z for z in sp.solve(sp.diff((tq + 3) / (tq**2 + 1), tq), tq) if -1 < z < 1]
dth = sp.diff(theta, tq)
V.ok(sp.simplify(tan_th - (tq + 3) / (tq**2 + 1)) == 0 and crit10 == [t_star]
     and all(((z + 3) / (z**2 + 1)) > 0 for z in (-0.99, 0, 0.5, 0.99))
     and sp.simplify(dth.subs(tq, t_star)) == 0
     and sp.diff((tq + 3) / (tq**2 + 1), tq).subs(tq, 0) > 0 > sp.diff((tq + 3) / (tq**2 + 1), tq).subs(tq, R(1, 2))
     and float(dth.subs(tq, 0)) > 0 > float(dth.subs(tq, R(1, 2)))
     and all(0 < float(theta.subs(tq, z)) < float(sp.pi / 2) for z in (-0.99, 0, 0.5, 0.99))
     and quitar(probs["B2010-5"]["clave"]).endswith(r"\sqrt{10}-3"),
     "cita B2010-5: tan θ = (t + 3)/(t² + 1) > 0 en (−1, 1) ⇒ θ ∈ (0, π/2); θ y tan θ tienen el mismo único crítico t = √10 − 3, de + a − (clave oficial)")

# B2020-1-3: a − b = −2s − s² con s > 0 recorre (−∞, 0): supremo 0 que no se alcanza
s_ = sp.Symbol("s_", positive=True)
V.ok(sp.diff(-2 * s_ - s_**2, s_).subs(s_, 1) < 0 and sp.limit(-2 * s_ - s_**2, s_, 0, "+") == 0
     and all(-2 * z - z**2 < 0 for z in (R(1, 1000), R(1, 2), 1, 5))
     and quitar(probs["B2020-1-3"]["clave"]).endswith("|0"),
     "cita B2020-1-3: a − b = −2s − s² con s > 0 es estrictamente decreciente, con límite 0 en 0⁺ y valores < 0: el supremo 0 no se alcanza (clave oficial)")

# B2013-1-1: t = sin x ∈ [−1, 1] (no monótona); (2 + t)(5 − t) = −t² + 3t + 10 es creciente en [−1, 1]: el mínimo cae en el borde t = −1
f1311 = (2 + t) * (5 - t)
V.ok(sp.expand(f1311 + t**2 - 3 * t - 10) == 0 and sp.solve(sp.diff(f1311, t), t) == [R(3, 2)] and R(3, 2) > 1
     and f1311.subs(t, -1) == 6 and f1311.subs(t, 1) == 12 and probs["B2013-1-1"]["clave"].strip() == "6",
     "cita B2013-1-1: con t = sin x ∈ [−1, 1] la cuadrática −t² + 3t + 10 tiene vértice t = 3/2 fuera; mínimo 6 en el borde t = −1 (clave oficial)")

# MA–MG: m u + k/u ≥ 2√(mk), igualdad en u = √(k/m); aplicada a B2017-2 (3) y B2006-3 (3)
m_, k_, u2 = sp.symbols("m_ k_ u2", positive=True)
V.ok(sp.simplify(m_ * u2 + k_ / u2 - 2 * sp.sqrt(m_ * k_) - (sp.sqrt(m_) * u2 - sp.sqrt(k_))**2 / u2) == 0
     and sp.simplify((m_ * u2 + k_ / u2).subs(u2, sp.sqrt(k_ / m_)) - 2 * sp.sqrt(m_ * k_)) == 0,
     "MA–MG: m·u + k/u − 2√(mk) = (√m·u − √k)²/u ≥ 0, con igualdad en u = √(k/m)")
# Hipótesis de MA–MG: la cota 2√(mk) solo se alcanza si √(k/m) es admisible para u.
# Contraejemplo: m = k = 1 con u ≥ 3 (√(k/m) = 1 queda fuera): u + 1/u es creciente en [3, ∞), el mínimo es 10/3 > 2 y está en u = 3
# Derivada positiva en todo u ≥ 3: con u = 3 + w, w ≥ 0, (u − 1)(u + 1)/u² = (w + 2)(w + 4)/(w + 3)² es positiva
w_ = sp.Symbol("w_", nonnegative=True)
dcont = sp.diff(u2 + 1 / u2, u2)
V.ok(sp.sqrt(R(1, 1) / 1) == 1 < 3
     and sp.simplify(dcont - (u2 - 1) * (u2 + 1) / u2**2) == 0
     and sp.simplify(dcont.subs(u2, 3 + w_) - (w_ + 2) * (w_ + 4) / (w_ + 3)**2) == 0
     and ((w_ + 2) * (w_ + 4) / (w_ + 3)**2).is_positive
     and (u2 + 1 / u2).subs(u2, 3) == R(10, 3) > 2
     and all((u2 + 1 / u2).subs(u2, z) > R(10, 3) for z in (4, 5, 10)),
     "MA–MG necesita √(k/m) admisible: con m = k = 1 y u ≥ 3, la cota 2 no se alcanza (u + 1/u tiene derivada (w+2)(w+4)/(w+3)² > 0 con u = 3 + w, w ≥ 0: creciente en [3, ∞)) y el mínimo es 10/3 en u = 3")
# Con frontera abierta (u > 3) el mismo cociente es creciente y no hay mínimo: solo ínfimo 10/3 (límite en 3⁺ no alcanzado)
V.ok(sp.limit(u2 + 1 / u2, u2, 3, "+") == R(10, 3) and all((u2 + 1 / u2).subs(u2, z) > R(10, 3) for z in (R(301, 100), 4, 10)),
     "con u > 3 (frontera abierta) u + 1/u > 10/3 y su límite en 3⁺ es 10/3: no hay mínimo, solo ínfimo 10/3")
bb = sp.Symbol("bb", positive=True)
S17 = 2 * bb + 1 / (2 * bb)  # b − a con a = −b − 1/(2b)
V.ok(S17.subs(bb, R(1, 2)) == 2 and sp.simplify(S17 - 2 * sp.sqrt(2 * R(1, 2))) .subs(bb, R(1, 2)) == 0
     and sp.solve(sp.Eq(bb, sp.sqrt(R(1, 2) / 2)), bb) == [R(1, 2)] and R(8, 6) == R(4, 3)
     and quitar(probs["B2017-2"]["clave"]).endswith(r"\dfrac{4}{3}|\dfrac{1}{2}"),
     "cita B2017-2 (3): b − a = 2b + 1/(2b) con m = 2, k = 1/2: mínimo 2√(mk) = 2 en b = √(k/m) = 1/2, y S = 2³/6 = 4/3 (clave oficial)")
p6 = sp.Symbol("p6", positive=True)
tan06 = 9 * p6**2 / (2 * (9 * p6**4 + 1))
V.ok(sp.simplify(tan06 - R(9, 2) / (9 * p6**2 + 1 / p6**2)) == 0 and 2 * sp.sqrt(9 * 1) == 6
     and tan06.subs(p6, 1 / sp.sqrt(3)) == R(3, 4) and sp.solve(sp.Eq(p6**2, sp.sqrt(1 / R(9))), p6) == [1 / sp.sqrt(3)]
     and quitar(probs["B2006-3"]["clave"]).endswith(r"\dfrac{3}{4}"),
     "cita B2006-3 (3): tan θ = (9/2)/(9p² + 1/p²) con m = 9, k = 1 en u = p²: 9u + 1/u ≥ 6, máximo 3/4 en p² = 1/3 (clave oficial)")

# 2. Figura genérica (figuras/herramienta.tex)
# f(x) = 1/2 (x - 5/2)^3 - 3/2 (x - 5/2) + 11/5 en [0.7, 4.9]
Fg = R(1, 2) * (x - R(5, 2))**3 - R(3, 2) * (x - R(5, 2)) + R(11, 5)
dFg = sp.diff(Fg, x)
crits = sorted(sp.solve(dFg, x))
a_fig, b_fig = R(7, 10), R(49, 10)
V.ok(crits == [R(3, 2), R(7, 2)], "figura: puntos críticos exactos c₁ = 1.5 y c₂ = 3.5")
V.ok(a_fig < crits[0] < crits[1] < b_fig, "figura: ambos críticos están en el interior (0.7, 4.9)")
V.ok(Fg.subs(x, a_fig) == R(1984, 1000) and Fg.subs(x, crits[0]) == R(16, 5)
     and Fg.subs(x, crits[1]) == R(6, 5) and Fg.subs(x, b_fig) == R(5512, 1000),
     "figura: ordenadas exactas f(0.7)=1.984, f(1.5)=3.2, f(3.5)=1.2, f(4.9)=5.512")
V.ok(sp.diff(Fg, x, 2).subs(x, crits[0]) < 0 and sp.diff(Fg, x, 2).subs(x, crits[1]) > 0,
     "figura: c₁ = 1.5 es máximo local y c₂ = 3.5 es mínimo local")
vals_fig = [Fg.subs(x, z) for z in (a_fig, crits[0], crits[1], b_fig)]
V.ok(max(vals_fig) == Fg.subs(x, b_fig) and Fg.subs(x, b_fig) > Fg.subs(x, crits[0])
     and min(vals_fig) == Fg.subs(x, crits[1]),
     "figura: el mínimo global ocurre en c₂ = 3.5 (1.2) y el máximo global en la frontera b = 4.9 (5.512 > 3.2)")
V.ok(all(-0.3 < float(p) < 5.4 for p in (a_fig, crits[0], crits[1], b_fig))
     and all(-0.3 < float(v) < 6.2 for v in vals_fig),
     "figura: todos los puntos caen dentro de la ventana x ∈ [-0.3, 5.4], y ∈ [-0.3, 6.2]")

V.fin()
