"""Verificación de MEXT 2025 · Sección 2 (B2025-2).

Comprueba la tangente l a C1: y = ln(2x) + 5/2 en x = 1/2, el área con C2 (a = 3) por la fórmula de 1/6 y
por la primitiva, la tangente común (sistema de pendientes y ordenadas, raíz t0 = √e/2, unicidad por
φ' > 0), la generalización (unicidad para todo a, área en función de a), las funciones u(m) de las
tangentes, el método directo, la Trampa, las dos figuras, las citas a otros problemas y las cuatro prácticas (a, b, c y la combinada).

Uso:  python contenido/oficiales/B2025-2/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, s, a, m, k, p, q = V.simbolos("x s a m k p q")
t, = V.simbolos("t", positive=True)
xp, = V.simbolos("xp", positive=True)
R = sp.Rational
E = sp.E
SOL, RES = "solucion", "respuestas"


def cub(cond, msg, *frags, archivo=SOL):
    """Comprobación explícita que cubre los renglones de `archivo` que contienen cada fragmento."""
    V.ok(cond, msg, en=[(archivo, fr) for fr in frags])


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = sp.log(2 * x) + R(5, 2)          # C1
fp = 1 / x
# Inciso (1): la tangente l
cub(sp.simplify(sp.diff(f, x) - fp) == 0 and sp.simplify(sp.diff(sp.log(2 * xp), xp) - sp.diff(sp.log(2) + sp.log(xp), xp)) == 0,
    "C1: ln(2x) = ln 2 + ln x y f'(x) = 1/x (x > 0)", r"\ln(2x) = \ln 2 + \ln x")
cub(fp.subs(x, R(1, 2)) == 2 and f.subs(x, R(1, 2)) == R(5, 2),
    "f'(1/2) = 2 y f(1/2) = ln 1 + 5/2 = 5/2", "pendiente y punto de contacto")
l_x = sp.expand(2 * (x - R(1, 2)) + R(5, 2))
cub(l_x == 2 * x + R(3, 2), "tangente l: y = 2(x − 1/2) + 5/2 = 2x + 3/2", r"l\colon\ y = 2\left(x")

# Inciso (1): área con a = 3
g3 = -2 * x**2 + 3
l = 2 * x + R(3, 2)
d3 = sp.expand(g3 - l)
cub(sp.expand(-2 * d3) == 4 * x**2 + 4 * x - 3 and sp.solve(d3, x) == sp.solve(4 * x**2 + 4 * x - 3, x),
    "cortes: −2x² − 2x + 3/2 = 0 ⇔ 4x² + 4x − 3 = 0 (se multiplica por −2, mismas raíces)",
    r"4x^2 + 4x - 3 = 0")
cub(sp.expand((2 * x - 1) * (2 * x + 3)) == 4 * x**2 + 4 * x - 3 and sorted(sp.solve(d3, x)) == [-R(3, 2), R(1, 2)],
    "(2x − 1)(2x + 3) = 4x² + 4x − 3: cortes x = −3/2 y x = 1/2", r"$(2x - 1)(2x + 3) = 0$")
cub(g3.subs(x, R(1, 2)) == R(5, 2) == f.subs(x, R(1, 2)) and sp.solve(d3, x).count(R(1, 2)) == 1,
    "con a = 3, C2 pasa por (1/2, 5/2), el punto de contacto de l: q = 1/2 es corte",
    r"con $a = 3$, $C_2$ pasa por el punto de contacto")
p0, q0 = -R(3, 2), R(1, 2)
cub(sp.expand(-2 * (x - p0) * (x - q0)) == d3 and q0 - p0 == 2 and d3.subs(x, 0) == R(3, 2) > 0
    and all(d3.subs(x, v) > 0 for v in [-1, -R(1, 2), 0, R(1, 4)]),
    "g − l = −2(x − p)(x − q), k = −2, q − p = 2; positiva entre los cortes",
    r"g(x) - l(x) = -2(x - p)(x - q)")
A_f = sp.Abs(-2) / 6 * (q0 - p0)**3
A_int = sp.integrate(d3, (x, p0, q0))
cub(A_f == R(8, 3) == A_int,
    "área = |k|/6 (q − p)³ = (2/6)·8 = 8/3 = ∫(g − l) dx", r"\dfrac{\lvert k \rvert}{6}(q - p)^3 = \dfrac{2}{6}\cdot 2^3")
F_ = -2 * x**3 / 3 - x**2 + 3 * x / 2
cub(sp.diff(F_, x) == d3 and F_.subs(x, R(1, 2)) == R(5, 12) and F_.subs(x, p0) == -R(9, 4)
    and F_.subs(x, R(1, 2)) - F_.subs(x, p0) == R(8, 3) == A_int,
    "primitiva: F' = g − l, F(1/2) = 5/12, F(−3/2) = −9/4 y F(1/2) − F(−3/2) = 8/3",
    r"F(x) = -\dfrac{2x^3}{3} - x^2 + \dfrac{3x}{2}", r"F\bigl(\tfrac{1}{2}\bigr) - F\bigl(-\tfrac{3}{2}\bigr)")

# Inciso (2): la tangente común
ga = -2 * x**2 + a
t1 = sp.expand(sp.diff(f, x).subs(x, t) * (x - t) + f.subs(x, t))
cub(sp.simplify(t1 - (x / t + sp.log(2 * t) + R(3, 2))) == 0 and sp.diff(f, x).subs(x, t) == 1 / t,
    "tangente a C1 en t: y = x/t + ln(2t) + 3/2 (t·(1/t) = 1)", "Tangente a $C_1$ en $t$")
t2 = sp.expand(sp.diff(ga, x).subs(x, s) * (x - s) + ga.subs(x, s))
cub(sp.diff(ga, x).subs(x, s) == -4 * s and sp.expand(t2 - (-4 * s * x + 2 * s**2 + a)) == 0,
    "tangente a C2 en s: g'(s) = −4s y y = −4s x + 2s² + a", "Tangente a $C_2$ en $s$")
dif = sp.expand(t1 - t2)
coef = sp.Poly(dif, x).all_coeffs()
cub(sp.simplify(coef[0] - (1 / t + 4 * s)) == 0 and sp.simplify(coef[1] - (sp.log(2 * t) + R(3, 2) - 2 * s**2 - a)) == 0,
    "mismas rectas ⇔ pendientes iguales (1/t = −4s) y ordenadas iguales (ln(2t) + 3/2 = 2s² + a)",
    "Es la misma recta si coinciden")
s_t = sp.solve(sp.Eq(1 / t, -4 * s), s)[0]
cub(s_t == -1 / (4 * t) and sp.simplify(2 * s_t**2 - 1 / (8 * t**2)) == 0 and (1 / t).is_positive,
    "de 1/t = −4s: s = −1/(4t), 2s² = 1/(8t²), y s < 0 porque 1/t > 0", "De la primera ecuación")
cub(sp.simplify((sp.log(2 * t) + R(3, 2) - 2 * s_t**2) - a - (sp.log(2 * t) + R(3, 2) - 1 / (8 * t**2) - a)) == 0,
    "ecuación en t: ln(2t) + 3/2 − 1/(8t²) = a", "Queda una ecuación en $t > 0$")

a1 = 2 - 1 / (2 * E)
phi = sp.log(2 * t) + R(3, 2) - 1 / (8 * t**2) - a
cub(sp.simplify((a1 - R(3, 2)) - (R(1, 2) - 1 / (2 * E))) == 0
    and sp.simplify(phi.subs(a, a1) - (sp.log(2 * t) - 1 / (8 * t**2) - R(1, 2) + 1 / (2 * E))) == 0,
    "con a = 2 − 1/(2e): ln(2t) − 1/(8t²) = 1/2 − 1/(2e)", r"Con $a = 2 - \dfrac{1}{2e}$: \M")
t0 = sp.sqrt(E) / 2
cub(sp.solve(sp.Eq(1 / (8 * t**2), 1 / (2 * E)), t) == [t0] and sp.simplify(t0**2 - E / 4) == 0,
    "1/(8t²) = 1/(2e) con t > 0 ⇔ t = √e/2", r"Probar $\dfrac{1}{8t^2}")
cub(sp.simplify(sp.log(2 * t0) - R(1, 2)) == 0 and sp.simplify(phi.subs({t: t0, a: a1})) == 0,
    "ln(2t0) = ln √e = 1/2 y φ(t0) = 0 con a = 2 − 1/(2e)", r"Con $t_0$: $\ln(2t_0)")
dphi = sp.diff(phi, t)
cub(sp.simplify(dphi - (1 / t + 1 / (4 * t**3))) == 0 and (1 / t + 1 / (4 * t**3)).is_positive,
    "φ'(t) = 1/t + 1/(4t³) > 0 para t > 0", r"Sea $\varphi(t)")
cub(sp.simplify(phi.subs(a, a1).subs(t, t0)) == 0 and (1 / t + 1 / (4 * t**3)).is_positive
    and all(float(phi.subs(a, a1).subs(t, v)) < 0 for v in [0.05, 0.3, 0.8])
    and all(float(phi.subs(a, a1).subs(t, v)) > 0 for v in [0.83, 1.5, 10]),
    "t0 = √e/2 es raíz de φ, φ' > 0 en (0, ∞) (única raíz); φ < 0 antes de t0 y φ > 0 después",
    r"es la única raíz de $\varphi$")
cub(sp.simplify(1 / t0 - 2 / sp.sqrt(E)) == 0 and sp.simplify(sp.log(2 * t0) + R(3, 2) - 2) == 0,
    "pendiente 1/t0 = 2/√e; ordenada ln(2t0) + 3/2 = 1/2 + 3/2 = 2", r"Pendiente $\dfrac{1}{t_0} = \dfrac{2}{\sqrt{e}}$")
s0 = s_t.subs(t, t0)
cub(sp.simplify(s0 + 1 / (2 * sp.sqrt(E))) == 0 and sp.simplify(-4 * s0 - 2 / sp.sqrt(E)) == 0
    and sp.simplify(2 * s0**2 + a1 - 2) == 0,
    "contacto en C2: s = −1/(2√e), pendiente 2/√e, ordenada 2s² + a = 1/(2e) + 2 − 1/(2e) = 2", "Comprobación en $C_2$")

x_ans = [2, R(3, 2), R(8, 3), sp.sqrt(E), 2]
V.clave(x_ans)
V.ok(float(V.fila["puntos"]) == 25 and float(V.fila["pts_por_casilla"]) == 5 and V.fila["casillas"] == "5",
     "nota de la respuesta: 5 puntos por casilla, 5 casillas = 25 puntos")
V.ok(float(R(3, 2)) == 1.5 and int(float(R(8, 3)) * 1000) / 1000 == 2.666,
     "formas que acepta la clave: 1.5 = 3/2 y 2.666… = 8/3 (truncado)")

# Enunciado fiel (el CSV conserva las etiquetas (1)–(2) de los incisos, que en enunciado.tex van en \Inciso; se compara abajo)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_txt = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_txt, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV carácter a carácter (con etiquetas (1)-(2) y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d+)\}", _en))) == 5 and len(re.findall(r"\\cnum\{(\d+)\}", _en_txt)) == 5,
     "enunciado y traducción: 5 casillas ① a ⑤ en el orden de la clave")

# Figura lateral (figuras/solucion.tex): ventana x ∈ [−1.75, 1.25], y ∈ [−1.9, 3.5]
V.ok(d3.subs(x, p0) == 0 and l.subs(x, p0) == -R(3, 2) and g3.subs(x, p0) == -R(3, 2)
     and l.subs(x, q0) == R(5, 2) == g3.subs(x, q0) == f.subs(x, q0)
     and sp.simplify(sp.diff(f, x).subs(x, q0) - sp.diff(l, x)) == 0
     and l.subs(x, R(-17, 10)) == R(-19, 10) and l.subs(x, R(19, 20)) == R(34, 10) <= R(35, 10)
     and g3.subs(x, R(-156, 100)) >= R(-19, 10) and float(f.subs(x, 0.06)) > -1.9 and float(f.subs(x, 1.17)) < 3.5
     and sp.integrate(g3 - l, (x, -R(3, 2), R(1, 2))) == R(8, 3),
     "figura lateral: l y C2 se cortan en (−3/2, −3/2) y (1/2, 5/2) (puntos azules); l tangente a C1 en (1/2, 5/2); "
     "región rosa de área 8/3; todo dentro de la ventana")

# Figura centrada (figuras/comun.tex): a = 2 − 1/(2e) ≈ 1.816060, pendiente 2/√e ≈ 1.213061, P y Q
P = (t0, f.subs(x, t0))
Q = (s0, ga.subs(a, a1).subs(x, s0))
tang = 2 / sp.sqrt(E) * x + 2
V.ok(sp.simplify(P[1] - 3) == 0 and sp.simplify(tang.subs(x, P[0]) - P[1]) == 0
     and sp.simplify(Q[1] - (2 - 1 / E)) == 0 and sp.simplify(tang.subs(x, Q[0]) - Q[1]) == 0
     and sp.simplify(sp.diff(f, x).subs(x, P[0]) - 2 / sp.sqrt(E)) == 0
     and sp.simplify(sp.diff(ga.subs(a, a1), x).subs(x, Q[0]) - 2 / sp.sqrt(E)) == 0
     and abs(float(a1) - 1.816060) < 1e-6 and abs(float(2 / sp.sqrt(E)) - 1.213061) < 1e-6
     and abs(float(P[0]) - 0.824361) < 1e-6 and abs(float(Q[0]) + 0.303265) < 1e-6
     and abs(float(Q[1]) - 1.632121) < 1e-6,
     "figura centrada: la tangente común y = (2/√e)x + 2 pasa por P(√e/2, 3) ∈ C1 y Q(−1/(2√e), 2 − 1/e) ∈ C2, con sus pendientes")
V.ok(sp.simplify(tang - ga.subs(a, a1) - 2 * (x - s0)**2) == 0
     and all(float(tang.subs(x, v) - f.subs(x, v)) >= -1e-12 for v in [0.04, 0.2, 0.5, 0.8244, 1.0, 1.4, 1.72])
     and sp.simplify(sp.diff(f, x, 2) + 1 / x**2) == 0 and sp.diff(ga, x, 2) == -4,
     "figura centrada: la recta queda sobre C2 (la diferencia es 2(x − s)² ≥ 0) y sobre C1 (cóncava): pie de la figura")
V.ok(float(tang.subs(x, -1.1)) > -0.35 and float(tang.subs(x, 1.48)) < 3.85
     and float(ga.subs(a, a1).subs(x, 1.03)) > -0.35 and float(f.subs(x, 0.04)) > -0.35 and float(f.subs(x, 1.72)) < 3.85
     and float(f.subs(x, 0.04)) < 0.1,
     "figura centrada: los trazos caben en la ventana x ∈ [−1.2, 1.9], y ∈ [−0.35, 3.85]")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: φ_a estrictamente creciente, límites, existencia de la raíz
phia = sp.log(2 * t) + R(3, 2) - 1 / (8 * t**2) - a
cub(sp.simplify(sp.diff(phia, t) - (1 / t + 1 / (4 * t**3))) == 0 and (1 / t + 1 / (4 * t**3)).is_positive,
    "φ_a'(t) = 1/t + 1/(4t³) > 0 en t > 0, para todo a", r"\varphi_a'(t) = \dfrac{1}{t} + \dfrac{1}{4t^3}")
cub(sp.limit(phia, t, 0, "+") == -sp.oo, "lim_{t→0+} φ_a(t) = −∞", r"\lim_{t \to 0^+}")
cub(sp.limit(phia, t, sp.oo) == sp.oo, "lim_{t→∞} φ_a(t) = +∞", r"\lim_{t \to +\infty}")
def biseccion(fn, lo, hi):
    """Raíz de fn en [lo, hi] con fn(lo) < 0 < fn(hi), por bisección."""
    for _ in range(200):
        mid = (lo + hi) / 2
        if fn(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


import math
valores_a = [-5, -1, 0, 1, 3.5, 10]
raices = []
for av in valores_a:
    fn = lambda tv, av=av: math.log(2 * tv) + 1.5 - 1 / (8 * tv**2) - av
    raices.append(biseccion(fn, 1e-6, 1e6))
cub(all(abs(math.log(2 * r) + 1.5 - 1 / (8 * r**2) - av) < 1e-9 for av, r in zip(valores_a, raices))
    and all(r > 0 for r in raices) and raices == sorted(raices),
    "existe un t_a > 0 con φ_a(t_a) = 0 (comprobado en a = −5, −1, 0, 1, 7/2, 10) y t_a crece con a",
    r"Existe exactamente un $t_a > 0$")
V.ok(sp.simplify((sp.log(2 * t) + R(3, 2) - 1 / (8 * t**2)).subs(t, t0) - a1) == 0,
     "generalización: con t_a = √e/2, a = ln(2t_a) + 3/2 − 1/(8t_a²) = 2 − 1/(2e)")

# Área en función de a
dga = sp.expand(ga - l)
Delta = sp.expand(4 - 4 * (-2) * (a - R(3, 2)))
ap, = V.simbolos("ap", positive=True)
cub(sp.expand(dga - (-2 * x**2 - 2 * x + a - R(3, 2))) == 0,
    "g − l = −2x² − 2x + a − 3/2", r"g(x) - l(x) = -2x^2 - 2x + a - \dfrac{3}{2}")
cub(sp.expand(Delta - 8 * (a - 1)) == 0 and sp.discriminant(dga, x) == Delta
    and sp.expand(4 + 8 * (a - R(3, 2)) - 8 * (a - 1)) == 0,
    "Δ = B² − 4AC = 4 + 8(a − 3/2) = 8(a − 1)", r"\Delta = 4 + 8\left(a - \dfrac{3}{2}\right)")
a1p = 1 + ap   # a > 1
raiz = sp.solve(dga.subs(a, a1p), x)
dist = sp.simplify(max(raiz, key=lambda r: float(r.subs(ap, 1))) - min(raiz, key=lambda r: float(r.subs(ap, 1))))
cub(sp.simplify(dist - sp.sqrt(2 * ap)) == 0 and sp.simplify(sp.sqrt(8 * ap) / 2 - sp.sqrt(2 * ap)) == 0,
    "para a > 1: q − p = √Δ/2 = √(2(a − 1))", r"Si $a > 1$, los cortes distan")
Aa = R(2, 6) * (2 * ap)**R(3, 2)
r_lo, r_hi = sorted(raiz, key=lambda r: float(r.subs(ap, 1)))
cub(sp.simplify(sp.integrate(dga.subs(a, a1p), (x, r_lo, r_hi)) - Aa) == 0
    and all(sp.simplify(sp.integrate(dga.subs(a, 1 + R(v)), (x, *sorted(sp.solve(dga.subs(a, 1 + R(v)), x), key=float)))
                        - R(2, 6) * (2 * R(v))**R(3, 2)) == 0 for v in [2, 8]),
    "A(a) = (2/6)(2(a − 1))^{3/2} = ∫(g − l) dx entre los cortes (en general y en a = 3 y a = 9)", r"\Ini{A(a)}")
cub(sp.simplify(Aa - R(2, 3) * sp.sqrt(2) * ap**R(3, 2)) == 0 and sp.simplify(2**R(3, 2) - 2 * sp.sqrt(2)) == 0,
    "A(a) = (2√2/3)(a − 1)^{3/2} (2^{3/2} = 2√2)", r"\Sig{= \dfrac{2\sqrt{2}}{3}")
cub((R(2, 3) * sp.sqrt(2) * (3 - 1)**R(3, 2)).equals(R(8, 3)) and sp.simplify(Aa.subs(ap, 2) - R(8, 3)) == 0,
    "A(3) = (2√2/3)·2√2 = 8/3", r"Con $a = 3$: $A(3)")
V.ok(sp.expand(dga.subs(a, 1) + 2 * (x + R(1, 2))**2) == 0
     and sp.simplify(sp.maximum(dga, x, sp.S.Reals) - (a - 1)) == 0
     and all(sp.discriminant(dga.subs(a, av), x) < 0 for av in [R(1, 2), 0, -3]),
     "a = 1: g − l = −2(x + 1/2)² (l tangente a C2); en general el máximo de g − l es a − 1: para a < 1, g − l < 0 y l queda sobre C2")

# 2.2 La matemática detrás: u1(m), u2(m)
mp_, = V.simbolos("mp", positive=True)
xx, = V.simbolos("xx", positive=True)
cobj1 = sp.log(2 * xx) + R(5, 2) - mp_ * xx
x1 = sp.solve(sp.diff(cobj1, xx), xx)[0]
u1 = sp.simplify(cobj1.subs(xx, x1))
cub(x1 == 1 / mp_ and sp.simplify(u1 - (sp.log(2 / mp_) + R(3, 2))) == 0 and sp.diff(cobj1, xx, 2).subs(xx, x1) < 0,
    "C1: máx de ln(2x) + 5/2 − mx en x = 1/m: u1(m) = ln(2/m) + 3/2", r"$C_1$, con $m > 0$: el máximo")
cobj2 = -2 * x**2 + a - m * x
x2 = sp.solve(sp.diff(cobj2, x), x)[0]
u2 = sp.simplify(cobj2.subs(x, x2))
disc = sp.discriminant(2 * x**2 + m * x + (sp.Symbol("u") - a), x)
uu = sp.Symbol("u")
cub(x2 == -m / 4 and sp.simplify(u2 - (a + m**2 / 8)) == 0 and sp.solve(sp.Eq(disc, 0), uu) == [a + m**2 / 8],
    "C2: máx de −2x² + a − mx en x = −m/4: u2(m) = a + m²/8; discriminante nulo da el mismo u",
    r"$C_2$: el máximo de")
cub(sp.simplify(u1.subs(mp_, 1 / t) - (sp.log(2 * t) + R(3, 2))) == 0
    and sp.simplify(u2.subs(m, 1 / t) - (a + 1 / (8 * t**2))) == 0,
    "u1(m) = u2(m) con m = 1/t es la ecuación ln(2t) + 3/2 = a + 1/(8t²) de la Solución",
    r"Tangente común de pendiente $m$")
V.ok(sp.simplify(sp.diff(f, x, 2) + 1 / x**2) == 0 and sp.diff(ga, x, 2) == -4,
     "las dos curvas son cóncavas: f'' = −1/x² < 0 y g'' = −4 < 0")

# Método directo
u2a = (a + m**2 / 8).subs(a, a1)
m0 = 2 / sp.sqrt(E)
cub(sp.simplify((sp.log(2 / mp_) + R(3, 2)) - (u2a.subs(m, mp_))) == sp.simplify(sp.log(2 / mp_) + R(3, 2) - 2 + 1 / (2 * E) - mp_**2 / 8),
    "u1(m) = u2(m) con a = 2 − 1/(2e): ln(2/m) + 3/2 = 2 − 1/(2e) + m²/8", r"\ln\dfrac{2}{m} + \dfrac{3}{2} = 2 - \dfrac{1}{2e}")
cub(sp.solve(sp.Eq(mp_**2 / 8, 1 / (2 * E)), mp_) == [m0],
    "m²/8 = 1/(2e) con m > 0 ⇔ m = 2/√e", r"Probar $\dfrac{m^2}{8}")
cub(sp.simplify(sp.log(2 / m0) + R(3, 2) - 2) == 0 and sp.simplify(u2a.subs(m, m0) - 2) == 0,
    "con m = 2/√e: u1 = 1/2 + 3/2 = 2 y u2 = 2 − 1/(2e) + 1/(2e) = 2", "Con ese $m$:")
cub(sp.simplify(sp.diff(u1, mp_) + 1 / mp_) == 0 and sp.diff(u2, m) == m / 4
    and sp.simplify(sp.diff(sp.log(2 / mp_) + R(3, 2) - (a + mp_**2 / 8), mp_) + 1 / mp_ + mp_ / 4) == 0
    and (-1 / mp_ - mp_ / 4).is_negative,
    "u1'(m) = −1/m < 0, u2'(m) = m/4 > 0 y h = u1 − u2: h'(m) = −1/m − m/4 < 0 en m > 0", r"$h(m) = u_1(m) - u_2(m)$")
cub(sp.simplify(m0 * x + 2 - tang) == 0 and sp.simplify(sp.log(2 / m0) + R(3, 2) - 2) == 0,
    "recta: y = (2/√e)x + 2, pendiente m y ordenada u1(m) = 2", r"Recta: $y = \dfrac{2}{\sqrt{e}}")

# Trampa
V.ok(R(3, 6) * 2**3 == 4 and R(2, 6) * 8 == R(8, 3) and sp.simplify(d3 + 2 * (x + R(1, 2))**2 - 2) == 0,
     "Trampa: (3/6)·2³ = 4 con |a| = 3, y (2/6)·8 = 8/3 con |k| = 2; g − l = −2(x + 1/2)² + 2")
V.ok(sp.maximum(d3, x, sp.Interval(p0, q0)) == 2 and q0 - p0 == 2 and A_int == R(8, 3) < 2 * 2
     and all(d3.subs(x, v) <= 2 for v in [p0, -1, -R(1, 2), 0, q0]),
     "Trampa, comprobación: g − l ≤ 2 en [−3/2, 1/2], base 2, rectángulo 2·2 = 4: el área 4 es imposible (el área real, 8/3, es 2/3 del rectángulo)")
t_err = x / t + sp.log(2 * t) + R(5, 2)
V.ok(sp.simplify(t_err.subs(x, t) - f.subs(x, t) - 1) == 0 and sp.simplify(t1.subs(x, t) - f.subs(x, t)) == 0
     and sp.simplify(t_err.subs(x, t) - (sp.log(2 * t) + R(7, 2))) == 0
     and sp.simplify(sp.diff(f, x).subs(x, t) * t) == 1,
     "Trampa, otro descuido: con ordenada ln(2t) + 5/2 la recta da ln(2t) + 7/2 ≠ f(t) en x = t; la correcta pasa por (t, f(t))")

# Lo que te llevas
kk, pp, qq = V.simbolos("kk pp qq")
V.ok(sp.simplify(sp.integrate(kk * (x - pp) * (x - qq), (x, pp, qq)) + kk * (qq - pp)**3 / 6) == 0,
     "regla 2: ∫_p^q k(x − p)(x − q) dx = −k(q − p)³/6, de valor absoluto |k|(q − p)³/6")
V.ok(sp.simplify(t1.subs(x, 0) - (f.subs(x, t) - t * sp.diff(f, x).subs(x, t))) == 0
     and sp.simplify(t2.subs(x, 0) - (ga.subs(x, s) - s * sp.diff(ga, x).subs(x, s))) == 0,
     "regla 1: la ordenada en el origen de la tangente en t es f(t) − t f'(t)")

# Contraejemplos de las hipótesis de las reglas
# Regla 2: si f − g tiene un cero doble (no son dos cortes simples), la fórmula de 1/6 no vale: y = x² e y = x³ entre 0 y 1 dan 1/12
V.ok(sp.integrate(x**2 - x**3, (x, 0, 1)) == R(1, 12) != R(1, 6) and sp.factor(x**2 - x**3) == -x**2 * (x - 1),
     "regla 2, contraejemplo: x² − x³ = x²(1 − x) (cero doble en 0) da 1/12, no |k|/6·(q − p)³ = 1/6")
# Regla 3: sin derivada de signo fijo, la unicidad falla: φ(t) = t³ − t tiene tres raíces y φ' cambia de signo
V.ok(sorted(sp.solve(x**3 - x, x)) == [-1, 0, 1]
     and sp.diff(x**3 - x, x).subs(x, 0) < 0 < sp.diff(x**3 - x, x).subs(x, 1),
     "regla 3, contraejemplo: φ(x) = x³ − x tiene tres raíces y φ' cambia de signo; con φ' de signo fijo hay a lo sumo una")
# Igualdad de supremos sin contacto: la pendiente horizontal no pertenece al recorrido de las derivadas.
sin_contacto = [-sp.exp(-x), -sp.exp(-2*x)]
V.ok(all(sp.limit(h, x, sp.oo) == 0
         and sp.ask(sp.Q.negative(h))
         and sp.ask(sp.Q.positive(sp.diff(h, x)))
         and sp.ask(sp.Q.negative(sp.diff(h, x, 2)))
         for h in sin_contacto),
     "−exp(−x) y −exp(−2x) son cóncavas, tienen supremo 0 sin máximo y ninguna tangente horizontal")
# La unicidad de una raíz no requiere monotonía.
no_monotona = x * (x**2 - 4*x + 5)
V.ok(sp.solveset(no_monotona, x, domain=sp.S.Reals) == sp.FiniteSet(0)
     and sp.diff(no_monotona, x).subs(x, 0) > 0 > sp.diff(no_monotona, x).subs(x, sp.Rational(3, 2)),
     "x(x² − 4x + 5) tiene una sola raíz real y su derivada cambia de signo")
# Regla 1: tangente a una parábola ⇔ discriminante nulo; en una curva que no es parábola (y = x³) no basta una ecuación de segundo grado
V.ok(sp.discriminant(x**2 - (2 * x - 1), x) == 0 and sp.expand(x**3 - (3 * x - 2) - (x - 1)**2 * (x + 2)) == 0,
     "regla 1: la tangente y = 2x − 1 a y = x² da x² − 2x + 1 con discriminante 0; en y = x³ la tangente en 1 (y = 3x − 2) da una cúbica (x − 1)²(x + 2): el discriminante cuadrático ya no sirve")

# Citas (Discusión): B2012-2, B2006-3, B2010-7, B2017-2
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("e^{-x}" in r_csv["B2012-2"]["enunciado"] and "tangent line" in r_csv["B2012-2"]["enunciado"]
     and "P(a, e^{-a})" in r_csv["B2012-2"]["enunciado"],
     "cita B2012-2: tangente a y = e^{-x} en un punto de abscisa variable a")
V.ok("2x^3" in r_csv["B2006-3"]["enunciado"] and "another tangent line" in r_csv["B2006-3"]["enunciado"]
     and "passing through" in r_csv["B2006-3"]["enunciado"],
     "cita B2006-3: otra tangente a una cúbica que pasa por un punto de la propia curva")
V.ok("2 \\log x" in r_csv["B2010-7"]["enunciado"] and "passes through the origin" in r_csv["B2010-7"]["enunciado"],
     "cita B2010-7: tangente a un logaritmo que pasa por el origen (punto dado)")
V.ok("area of the region bounded by the parabola" in r_csv["B2017-2"]["enunciado"]
     and "two intersection points" in r_csv["B2017-2"]["enunciado"],
     "cita B2017-2: área entre una parábola y una recta secante en dos puntos")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
def oficiales_con_clave(valores):
    res = []
    for id_ in r_csv:
        partes = [c.strip() for c in r_csv[id_]["clave"].split(" | ") if c.strip()]
        if len(partes) != len(valores):
            continue
        restantes = list(partes)
        for v in valores:
            for o in restantes:
                if V._coincide(v, o):
                    restantes.remove(o)
                    break
        if not restantes:
            res.append(id_)
    return res


def oficiales_con_casilla(valor):
    return [id_ for id_ in r_csv
            if len([c for c in r_csv[id_]["clave"].split(" | ") if c.strip()]) == 1
            and V._coincide(valor, r_csv[id_]["clave"].split(" | ")[0].strip())]


# --- Gemela: C1: y = ln(6x) + 3, C2: y = −18x² + a; (1) x = 1/6, a = 7/2; (2) a = 5/2 − 1/(2e)
fg = sp.log(6 * x) + 3
lg = sp.expand(sp.diff(fg, x).subs(x, R(1, 6)) * (x - R(1, 6)) + fg.subs(x, R(1, 6)))
cub(sp.diff(fg, x) == 1 / x and sp.diff(fg, x).subs(x, R(1, 6)) == 6 and fg.subs(x, R(1, 6)) == 3
    and sp.diff(sp.log(6 * xp), xp) == sp.diff(sp.log(6) + sp.log(xp), xp),
    "gemela: f'(x) = 1/x, f'(1/6) = 6 y f(1/6) = ln 1 + 3 = 3", r"$\ln(6x) = \ln 6 + \ln x$", archivo=RES)
cub(lg == 6 * x + 2, "gemela: tangente y = 6(x − 1/6) + 3 = 6x + 2", r"l\colon\ y = 6\left(x", archivo=RES)
gg = -18 * x**2 + R(7, 2)
dgg = sp.expand(gg - lg)
cub(dgg == -18 * x**2 - 6 * x + R(3, 2), "gemela: g − l = −18x² − 6x + 3/2", r"g(x) - l(x) = -18x^2 + \dfrac{7}{2} - 6x - 2", archivo=RES)
cub(gg.subs(x, R(1, 6)) == 3 == fg.subs(x, R(1, 6)) and dgg.subs(x, R(1, 6)) == 0,
    "gemela: g(1/6) = 3 = f(1/6): q = 1/6 es corte", r"$g\bigl(\frac{1}{6}\bigr) = -\dfrac{1}{2}", archivo=RES)
pg, qg = sorted(sp.solve(dgg, x))
cub(pg == -R(1, 2) and qg == R(1, 6) and -R(-6, -18) == -R(1, 3) and -R(1, 3) - R(1, 6) == pg,
    "gemela: p + q = −B/A = −1/3 y p = −1/2", r"$p + q = -\dfrac{-6}{-18}", archivo=RES)
Ag = sp.Abs(-18) / 6 * (qg - pg)**3
cub(Ag == R(8, 9) == sp.integrate(dgg, (x, pg, qg)) and R(18, 6) * R(8, 27) == R(8, 9),
    "gemela: área = (18/6)(2/3)³ = 8/9 = ∫(g − l) dx", r"\dfrac{18}{6}\left(\dfrac{2}{3}\right)^3", archivo=RES)
cub(sp.expand(dgg + 18 * (x + R(1, 6))**2 - 2) == 0 and R(2, 3) * R(2, 3) * 2 == R(8, 9)
    and sp.maximum(dgg, x, sp.Interval(pg, qg)) == 2,
    "gemela, comprobación: g − l = −18(x + 1/6)² + 2, altura máxima 2, base 2/3 y (2/3)(2/3)(2) = 8/9",
    r"Comprobación: $g(x) - l(x) = -18", archivo=RES)
tg1 = sp.expand(sp.diff(fg, x).subs(x, t) * (x - t) + fg.subs(x, t))
cub(sp.simplify(tg1 - (x / t + sp.log(6 * t) + 2)) == 0, "gemela: tangente a C1 en t: y = x/t + ln(6t) + 2",
    r"\dfrac{x}{t} + \ln(6t) + 2", archivo=RES)
gga = -18 * x**2 + a
tg2 = sp.expand(sp.diff(gga, x).subs(x, s) * (x - s) + gga.subs(x, s))
cub(sp.diff(gga, x).subs(x, s) == -36 * s and sp.expand(tg2 - (-36 * s * x + 18 * s**2 + a)) == 0,
    "gemela: tangente a C2 en s: g'(s) = −36s, y = −36s x + 18s² + a", r"-36s\,x + 18s^2 + a", archivo=RES)
sg = sp.solve(sp.Eq(1 / t, -36 * s), s)[0]
cub(sg == -1 / (36 * t) and sp.simplify(18 * sg**2 - 1 / (72 * t**2)) == 0,
    "gemela: 1/t = −36s ⇒ s = −1/(36t), 18s² = 1/(72t²)", r"$\dfrac{1}{t} = -36s$, de donde", archivo=RES)
ag = R(5, 2) - 1 / (2 * E)
phig = sp.log(6 * t) + 2 - 1 / (72 * t**2) - a
cub(sp.simplify(tg1.subs(x, 0) - tg2.subs(x, 0).subs(s, sg) - phig) == 0,
    "gemela: ordenadas iguales: ln(6t) + 2 − 1/(72t²) = a", r"\M{\ln(6t) + 2 - \dfrac{1}{72t^2} = a}", archivo=RES)
cub(sp.simplify(ag - 2 - (R(1, 2) - 1 / (2 * E))) == 0
    and sp.simplify(phig.subs(a, ag) - (sp.log(6 * t) - 1 / (72 * t**2) - R(1, 2) + 1 / (2 * E))) == 0,
    "gemela: con a = 5/2 − 1/(2e): ln(6t) − 1/(72t²) = 1/2 − 1/(2e)", r"Con $a = \dfrac{5}{2} - \dfrac{1}{2e}$: \M", archivo=RES)
t0g = sp.sqrt(E) / 6
cub(sp.solve(sp.Eq(1 / (72 * t**2), 1 / (2 * E)), t) == [t0g] and sp.simplify(sp.log(6 * t0g) - R(1, 2)) == 0
    and sp.simplify(phig.subs({a: ag, t: t0g})) == 0,
    "gemela: 1/(72t²) = 1/(2e) ⇒ t0 = √e/6 y ln(6t0) = 1/2: φ(t0) = 0", r"Probar $\dfrac{1}{72t^2}", archivo=RES)
cub(sp.simplify(sp.diff(phig, t) - (1 / t + 1 / (36 * t**3))) == 0 and (1 / t + 1 / (36 * t**3)).is_positive,
    "gemela: φ'(t) = 1/t + 1/(36t³) > 0 en t > 0: t0 es la única raíz", r"$\varphi(t) = \ln(6t) + 2", archivo=RES)
cub(sp.simplify(1 / t0g - 6 / sp.sqrt(E)) == 0 and sp.simplify(sp.log(6 * t0g) + 2 - R(5, 2)) == 0,
    "gemela: pendiente 1/t0 = 6/√e y ordenada ln(6t0) + 2 = 5/2", r"Pendiente $\dfrac{1}{t_0} = \dfrac{6}{\sqrt{e}}$", archivo=RES)
tang_g = 6 / sp.sqrt(E) * x + R(5, 2)
s0g = sg.subs(t, t0g)
V.ok(sp.simplify(s0g + 1 / (6 * sp.sqrt(E))) == 0 and sp.simplify(-36 * s0g - 6 / sp.sqrt(E)) == 0
     and sp.simplify(18 * s0g**2 + ag - R(5, 2)) == 0
     and sp.simplify(tang_g.subs(x, t0g) - fg.subs(x, t0g)) == 0,
     "gemela: contactos t0 = √e/6 en C1 y s0 = −1/(6√e) en C2, misma recta y = (6/√e)x + 5/2")
gem = [6, 2, R(8, 9), sp.sqrt(E), R(5, 2)]
V.ok(sp.simplify(R(7, 2) / 6 * R(8, 27) - R(14, 81)) == 0 and R(14, 81) != R(8, 9) and R(7, 2) != 18,
     "gemela, «Si se obtuvo 14/81»: (7/2)/6·(2/3)³ = 14/81 (a = 7/2 usado como coeficiente)",
     en=(RES, r"14}{81}"))

# --- Variación: C1: y = ln x + 1, C2: y = −x² + a; pendiente común 1/2
fv = sp.log(x) + 1
gv = -x**2 + a
tv1 = sp.expand(sp.diff(fv, x).subs(x, t) * (x - t) + fv.subs(x, t))
cub(sp.simplify(tv1 - (x / t + sp.log(t))) == 0 and sp.simplify(fv.subs(x, t) - t * sp.diff(fv, x).subs(x, t) - sp.log(t)) == 0,
    "variación: tangente a C1 en t: y = x/t + ln t (ordenada f(t) − t f'(t) = ln t + 1 − 1)",
    r"Tangente a $C_1$ en $t$: $f'(t) = \dfrac{1}{t}$ y", archivo=RES)
tv2 = sp.expand(sp.diff(gv, x).subs(x, s) * (x - s) + gv.subs(x, s))
cub(sp.expand(tv2 - (-2 * s * x + s**2 + a)) == 0 and sp.expand(gv.subs(x, s) - s * sp.diff(gv, x).subs(x, s) - (s**2 + a)) == 0,
    "variación: tangente a C2 en s: y = −2s x + s² + a", r"Tangente a $C_2$ en $s$: $g'(s) = -2s$", archivo=RES)
cub(sp.solve(sp.Eq(1 / t, R(1, 2)), t) == [2] and sp.solve(sp.Eq(-2 * s, R(1, 2)), s) == [-R(1, 4)],
    "variación: 1/t = 1/2 ⇒ t = 2 y −2s = 1/2 ⇒ s = −1/4", r"$\dfrac{1}{t} = \dfrac{1}{2}$ da $t = 2$", archivo=RES)
av = sp.solve(sp.Eq(sp.log(2), R(1, 16) + a), a)[0]
cub(av == sp.log(2) - R(1, 16), "variación: ln 2 = 1/16 + a ⇒ a = ln 2 − 1/16", r"$\ln 2 = s^2 + a", archivo=RES)
cub(sp.simplify(tv1.subs(t, 2) - (x / 2 + sp.log(2))) == 0 and sp.simplify(tv2.subs({s: -R(1, 4), a: av}) - (x / 2 + sp.log(2))) == 0,
    "variación: la recta y = x/2 + ln 2 es tangente a C1 en t = 2 y a C2 en s = −1/4 con a = ln 2 − 1/16",
    r"Recta: \M{y = \dfrac{x}{2} + \ln 2}", archivo=RES)
phiv = sp.log(t) - 1 / (4 * t**2) - a
sv = sp.solve(sp.Eq(1 / t, -2 * s), s)[0]
cub(sv == -1 / (2 * t) and sp.simplify(tv1.subs(x, 0) - tv2.subs(x, 0).subs(s, sv) - phiv) == 0,
    "variación: para una pendiente cualquiera, s = −1/(2t) y la ecuación es ln t − 1/(4t²) = a",
    r"Para una pendiente cualquiera, $\dfrac{1}{t} = -2s$", archivo=RES)
cub(sp.simplify(sp.diff(phiv, t) - (1 / t + 1 / (2 * t**3))) == 0 and (1 / t + 1 / (2 * t**3)).is_positive
    and sp.simplify(phiv.subs({t: 2, a: av})) == 0,
    "variación: φ'(t) = 1/t + 1/(2t³) > 0 y φ(2) = ln 2 − 1/16 − a = 0: t = 2 es la única raíz",
    r"$\varphi'(t) = \dfrac{1}{t} + \dfrac{1}{2t^3} > 0$", archivo=RES)
a_err = sp.solve(sp.Eq(fv.subs(x, 2), R(1, 16) + a), a)[0]
V.ok(sp.simplify(fv.subs(x, 2) - (sp.log(2) + 1)) == 0 and sp.simplify(a_err - (sp.log(2) + R(15, 16))) == 0
     and sp.simplify(a_err - av) != 0,
     "variación, «Si se obtuvo a = ln 2 + 15/16»: igualar la ordenada del contacto f(2) = ln 2 + 1 (no la ordenada en el origen) "
     "con 1/16 + a da ese valor, distinto de a = ln 2 − 1/16",
     en=(RES, r"15}{16}"))

# --- Transferencia: C1: y = √x, C2: y = −x² − 7/8
ft = sp.sqrt(x)
gt = -x**2 - R(7, 8)
w = sp.Symbol("w", positive=True)
tt1 = sp.expand(sp.diff(ft, x).subs(x, w**2) * (x - w**2) + ft.subs(x, w**2))
cub(sp.simplify(tt1 - (x / (2 * w) + w / 2)) == 0 and sp.simplify(sp.diff(ft, x).subs(x, w**2) - 1 / (2 * w)) == 0,
    "transferencia: con w = √t, f'(t) = 1/(2w) y la tangente a C1 es y = x/(2w) + w/2",
    r"Con $w = \sqrt{t} > 0$: $f'(t)", archivo=RES)
tt2 = sp.expand(sp.diff(gt, x).subs(x, s) * (x - s) + gt.subs(x, s))
cub(sp.expand(tt2 - (-2 * s * x + s**2 - R(7, 8))) == 0, "transferencia: tangente a C2 en s: y = −2s x + s² − 7/8",
    r"Tangente a $C_2$ en $s$, con $g'(s) = -2s$", archivo=RES)
st = sp.solve(sp.Eq(1 / (2 * w), -2 * s), s)[0]
cub(st == -1 / (4 * w) and sp.simplify(st**2 - 1 / (16 * w**2)) == 0,
    "transferencia: 1/(2w) = −2s ⇒ s = −1/(4w), s² = 1/(16w²)", r"$\dfrac{1}{2w} = -2s$, de donde", archivo=RES)
cub(sp.simplify((w / 2 - (1 / (16 * w**2) - R(7, 8))) * 16 * w**2 - (8 * w**3 + 14 * w**2 - 1)) == 0,
    "transferencia: w/2 = 1/(16w²) − 7/8 ⇔ 8w³ + 14w² − 1 = 0 (se multiplica por 16w²)",
    r"\dfrac{w}{2} = \dfrac{1}{16w^2} - \dfrac{7}{8}", archivo=RES)
cub(sp.expand((4 * w - 1) * (2 * w**2 + 4 * w + 1)) == 8 * w**3 + 14 * w**2 - 1,
    "transferencia: 8w³ + 14w² − 1 = (4w − 1)(2w² + 4w + 1), con raíz racional w = 1/4",
    r"$8w^3 + 14w^2 - 1 = (4w - 1)", archivo=RES)
rq = sp.solve(2 * s**2 + 4 * s + 1, s)
cub(sorted(rq, key=float) == [-1 - sp.sqrt(2) / 2, -1 + sp.sqrt(2) / 2] and all(float(r) < 0 for r in rq),
    "transferencia: 2w² + 4w + 1 = 0 da w = −1 ± √2/2, ambos negativos",
    r"$2w^2 + 4w + 1 = 0$ da", archivo=RES)
t0t = R(1, 16)
cub(sp.sqrt(t0t) == R(1, 4) and t0t == R(1, 4)**2 and sp.sqrt(t0t) == ft.subs(x, t0t),
    "transferencia: w = 1/4, t = w² = 1/16 y el contacto con C1 es (1/16, 1/4)", r"Luego $w = \dfrac{1}{4}$, $t = w^2", archivo=RES)
cub(1 / (2 * R(1, 4)) == 2 and R(1, 4) / 2 == R(1, 8),
    "transferencia: pendiente 1/(2w) = 2 y ordenada w/2 = 1/8", r"Pendiente $\dfrac{1}{2w} = 2$", archivo=RES)
s_t0 = st.subs(w, R(1, 4))
cub(s_t0 == -1 and -2 * s_t0 == 2 and s_t0**2 - R(7, 8) == R(1, 8),
    "transferencia: s = −1, pendiente 2 y ordenada s² − 7/8 = 1/8 en C2", r"Comprobación en $C_2$: $s = -\dfrac{1}{4w}", archivo=RES)
tr_line = 2 * x + R(1, 8)
V.ok(tr_line.subs(x, t0t) == R(1, 4) == ft.subs(x, t0t) and tr_line.subs(x, -1) == gt.subs(x, -1) == -R(15, 8)
     and sp.diff(ft, x).subs(x, t0t) == 2 and sp.diff(gt, x).subs(x, -1) == 2,
     "transferencia: y = 2x + 1/8 es tangente a √x en x = 1/16 y a −x² − 7/8 en x = −1")
# unicidad: cúbica en m (pendiente) con una sola raíz positiva; u1(m) = 1/(4m) decrece y u2(m) = a + m²/4 crece
mpos, = V.simbolos("mpos", positive=True)
V.ok(sp.simplify(sp.diff(sp.sqrt(x), x).subs(x, (1 / (2 * mpos))**2) - mpos) == 0
     and [r for r in sp.solve(2 * m**3 - 7 * m - 2, m) if r.is_real and float(r) > 0] == [2],
     "transferencia: unicidad por la pendiente: 2m³ − 7m − 2 = 0 tiene una sola raíz positiva, m = 2")
V.ok(sp.sqrt(t0t) == R(1, 4) and tr_line.subs(x, R(1, 4)) != ft.subs(x, R(1, 4)),
     "transferencia, «Si se obtuvo 1/4»: 1/4 = √t con t = 1/16; la recta no toca a √x en x = 1/4")

# --- Combinada (CAL.TANGEN + GEO.TANG): parábola y = x², circunferencia x² + (y − 4)² = 5, tangentes comunes y = mx − m²/4
CBN = "respuestas:combinada"
wc, nn, yc = V.simbolos("wc nn yc")
Cen = sp.Point(0, 4)
r5 = sp.sqrt(5)


def recta_m(mv):
    """Recta y = mv·x − mv²/4 como objeto de SymPy."""
    return sp.Line(sp.Point(0, -mv**2 / 4), sp.Point(1, mv - mv**2 / 4))


parab = sp.Parabola(sp.Point(0, R(1, 4)), sp.Line(sp.Point(0, -R(1, 4)), sp.Point(1, -R(1, 4))))      # y = x²
V.ok(sp.expand(x**2 - (m * x + nn) - (x**2 - m * x - nn)) == 0 and sp.expand(parab.equation(x, yc) - (yc - x**2)) == 0
     and all(parab.intersection(sp.Line(sp.Point(kv, 0), sp.Point(kv, 1))) == [sp.Point(kv, kv**2)] for kv in (-3, 0, 2)),
     "combinada (1): x² = mx + n ⇔ x² − mx − n = 0; las rectas verticales x = −3, 0, 2 cortan la parábola y = x² (SymPy) en un solo punto, sin ser tangentes",
     en=(CBN, r"(1) Una recta vertical corta a $\mathrm{P}$"))
V.ok(sp.discriminant(x**2 - m * x - nn, x) == m**2 + 4 * nn and sp.solve(sp.Eq(m**2 + 4 * nn, 0), nn) == [-m**2 / 4]
     and all(len(sp.solve(x**2 - mv * x - nv, x)) == cnt for mv, nv, cnt in ((2, -1, 1), (2, -2, 0), (2, 0, 2), (0, 0, 1))),
     "combinada (1): Δ = m² + 4n y Δ = 0 ⇔ n = −m²/4; con m = 2, n = −1 da un punto común, n = −2 ninguno y n = 0 dos",
     en=(CBN, r"Es tangente si y solo si hay una raíz doble"))
V.ok(sp.expand((x - m / 2)**2 - (x**2 - m * x + m**2 / 4)) == 0 and sp.diff(x**2, x).subs(x, m / 2) == m,
     "combinada (1): x² − mx + m²/4 = (x − m/2)² y la pendiente de la parábola en x = m/2 es m",
     en=(CBN, r"Entonces \M{x^2 - mx + \dfrac{m^2}{4}"))
V.ok(sp.expand(sp.diff(x**2, x).subs(x, m / 2) * (x - m / 2) + (m / 2)**2 - (m * x - m**2 / 4)) == 0,
     "combinada (2): la tangente a y = x² en x = m/2 es y = mx − m²/4, es decir, mx − y − m²/4 = 0",
     en=(CBN, r"(2) Las tangentes a $\mathrm{P}$ son"))
V.ok(sp.simplify(recta_m(m).distance(Cen)**2 - (4 + m**2 / 4)**2 / (m**2 + 1)) == 0
     and sp.simplify(recta_m(2).distance(Cen) - r5) == 0 and sp.simplify(recta_m(2 * sp.sqrt(11)).distance(Cen) - r5) == 0
     and sp.simplify(recta_m(0).distance(Cen) - r5) != 0,
     "combinada (2): distancia de (0, 4) a la recta de pendiente m: (4 + m²/4)/√(m² + 1) (SymPy); vale √5 para m = 2 y m = 2√11, y no para m = 0",
     en=(CBN, r"Es tangente a $\Gamma$ si esa distancia es el radio"))
V.ok(all(sp.simplify((4 + wv / 4) / sp.sqrt(wv + 1) - r5) == 0 for wv in (4, 44)) and sorted(sp.solve(sp.Eq((4 + wc / 4) / sp.sqrt(wc + 1), r5), wc)) == [4, 44]
     and sorted(sp.solve(sp.Eq((4 + wc / 4)**2, 5 * (wc + 1)), wc)) == [4, 44] and (4 + wc / 4).subs(wc, 0) > 0,
     "combinada (2): con w = m² ≥ 0 los dos miembros son positivos, y (4 + w/4)² = 5(w + 1) tiene las mismas soluciones, 4 y 44, que la ecuación sin elevar al cuadrado",
     en=(CBN, r"Con $w = m^2 \ge 0$"))
V.ok(sp.expand(16 * ((4 + wc / 4)**2 - 5 * (wc + 1)) - (wc**2 - 48 * wc + 176)) == 0,
     "combinada (2): 16[(4 + w/4)² − 5(w + 1)] = w² − 48w + 176", en=(CBN, r"$16 + 2w + \frac{w^2}{16} = 5w + 5$, por $16$"))
V.ok(sp.expand((wc - 4) * (wc - 44) - (wc**2 - 48 * wc + 176)) == 0 and 4 + 44 == 48 and 4 * 44 == 176 and sorted(sp.solve(wc**2 - 48 * wc + 176, wc)) == [4, 44],
     "combinada (2): w² − 48w + 176 = (w − 4)(w − 44), con suma 48 y producto 176",
     en=(CBN, r"(w - 4)(w - 44) = 0"))
soluc_m = sorted(sp.solve(sp.Eq((4 + m**2 / 4)**2, 5 * (m**2 + 1)), m))
V.ok(soluc_m == sorted([-2 * sp.sqrt(11), -2, 2, 2 * sp.sqrt(11)]) and [-mv**2 / 4 for mv in soluc_m] == [-11, -1, -1, -11],
     "combinada (2): m² = 4 ⇒ m = ±2, n = −1; m² = 44 ⇒ m = ±2√11, n = −11 (soluciones de la ecuación completa en m con SymPy)",
     en=(CBN, r"$m^2 = 4$ da $m = \pm 2$"))
lineas = [(2, -1), (-2, -1), (2 * sp.sqrt(11), -11), (-2 * sp.sqrt(11), -11)]
Gam_c = sp.Circle(Cen, r5)
V.ok(all(sp.simplify(sp.discriminant(x**2 - mv * x - nv, x)) == 0 and len(Gam_c.intersection(sp.Line(sp.Point(0, nv), sp.Point(1, mv + nv)))) == 1 for mv, nv in lineas)
     and len({(mv, nv) for mv, nv in lineas}) == 4 and all(abs(float(sp.Line(sp.Point(0, nv), sp.Point(1, mv + nv)).distance(Cen)) - float(r5)) < 1e-12 for mv, nv in lineas)
     and all(Gam_c.intersection(sp.Line(sp.Point(sg * r5, 0), sp.Point(sg * r5, 1)))[0].y == 4 and len(sp.solve(sp.Eq(x**2, 5), x)) == 2 for sg in (1, -1)),
     "combinada (2): las cuatro rectas son tangentes a la parábola (Δ = 0) y a la circunferencia (un solo punto común, distancia √5); las tangentes verticales de Γ, x = ±√5, cortan la parábola en un solo punto y no son tangentes",
     en=(CBN, r"Las cuatro rectas son"))
pie_c = recta_m(2).projection(Cen)
V.ok(sp.expand(2 * x - 1 - x**2 + (x - 1)**2) == 0 and pie_c == sp.Point(2, 3) and Gam_c.encloses_point(pie_c) is False and 2**2 + (3 - 4)**2 == 5
     and sp.simplify(recta_m(2).distance(Cen) - 5 / r5) == 0 and 5 / r5 == r5,
     "combinada (2), comprobación: y = 2x − 1 toca la parábola en (1, 1) (x² − 2x + 1 = (x − 1)²) y la circunferencia en el pie (2, 3) de la perpendicular desde (0, 4)",
     en=(CBN, r"Comprobación con $y = 2x - 1$"))
V.ok(sp.expand(16 * ((4 + wc / 4)**2 - (wc + 1)) - (wc**2 + 16 * wc + 240)) == 0,
     "combinada (3): 16[(4 + w/4)² − (w + 1)] = w² + 16w + 240", en=(CBN, r"(3) Con radio $1$"))
min_d = min(float(recta_m(sp.Rational(k_, 2)).distance(Cen)) for k_ in range(-20, 21))
V.ok(sp.solve(wc**2 + 16 * wc + 240, wc) == [] and all((wv**2 + 16 * wv + 240) >= 240 for wv in (0, 1, 7, 100)) and min_d > 1.9
     and sp.discriminant(wc**2 + 16 * wc + 240, wc) == 256 - 960,
     "combinada (3): w² + 16w + 240 no se anula (≥ 240 si w ≥ 0, discriminante −704) y la distancia de (0, 4) a las tangentes de la parábola con pendiente entre −10 y 10 (41 valores) es al menos ≈ 1.94 > 1",
     en=(CBN, r"Para $w \ge 0$ es"))
V.ok(sp.discriminant(yc**2 - 7 * yc + 15, yc) == 49 - 60 and sp.expand(yc - (1 - (yc - 4)**2) - (yc**2 - 7 * yc + 15)) == 0
     and all(4 + sp.sin(th) > sp.cos(th)**2 for th in (0, 1, 2, 3, 4, 5, 6)) and sp.expand(x**2 - (m * x - m**2 / 4) - (x - m / 2)**2) == 0,
     "combinada (3), comprobación: en x² + (y − 4)² = 1 es x² = 1 − (y − 4)², y y > x² ⇔ y² − 7y + 15 > 0 (discriminante 49 − 60 < 0); toda tangente cumple y ≤ x², pues x² − (mx − m²/4) = (x − m/2)²",
     en=(CBN, r"Comprobación: los puntos de la circunferencia cumplen $y > x^2$"))
V.ok(all(sp.simplify((4 + wv / 4) / sp.sqrt(wv + 1) - r5) == 0 for wv in (4, 44)) and sp.sqrt(44) == 2 * sp.sqrt(11) and sp.simplify((4 + 11) / sp.sqrt(45) - r5) == 0,
     "combinada, «Si se obtuvo m = ±2 únicamente»: m² = 44 también cumple la condición, pues (4 + 11)/√45 = √5")
cuerpo_c = (Path(__file__).resolve().parent / "respuestas.tex").read_text(encoding="utf-8")
cuerpo_c = cuerpo_c[cuerpo_c.index(r"\begin{SolucionPractica}{combinada}"):]
V.ok(len(re.findall(r"\\Pista\{", cuerpo_c)) == 3 and r"$y = 2x - 1$, $y = -2x - 1$, $y = 2\sqrt{11}\,x - 11$ e $y = -2\sqrt{11}\,x - 11$" in cuerpo_c
     and r"(3) Ninguna." in cuerpo_c,
     "respuestas.tex, combinada: tres pistas y la respuesta impresa (cuatro rectas en (2); ninguna en (3)) son las calculadas")
V.ok(oficiales_con_clave([2, -1, 2 * sp.sqrt(11), -11]) == [] and oficiales_con_clave([2, -1]) == [],
     "combinada: sus respuestas (pendientes ±2 y ±2√11, ordenadas −1 y −11) no coinciden con la clave de ningún oficial")

# §4.5: ninguna práctica da la respuesta de un oficial
V.ok(oficiales_con_clave(x_ans) == ["B2025-2"], "control: la comprobación contra las claves detecta la de este oficial")
for nom_p, vals_p in {"gemela": gem, "variación": [av], "transferencia": [2, R(1, 8), R(1, 16), R(1, 4)]}.items():
    V.ok(oficiales_con_clave(vals_p) == [],
         f"{nom_p}: su respuesta completa no coincide con la clave de ninguno de los 125 oficiales ({oficiales_con_clave(vals_p) or 'ninguno'})")
for nom_v, val_v in [("gemela, 8/9", R(8, 9)), ("gemela, 5/2", R(5, 2)), ("variación, ln 2 − 1/16", av),
                     ("transferencia, 1/8", R(1, 8)), ("transferencia, 1/16", R(1, 16))]:
    V.ok(oficiales_con_casilla(val_v) == [], f"{nom_v}: no es la clave de una sola casilla de ningún oficial ({oficiales_con_casilla(val_v) or 'ninguno'})")

V.fin()
