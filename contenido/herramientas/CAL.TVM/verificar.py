"""Verificación de la Herramienta «Teorema del valor medio» (CAL.TVM).

Comprueba la construcción de la función auxiliar h(x) en la demostración del TVM,
las coordenadas racionales exactas de la figura lateral y el contraejemplo |x| en [-1, 1].

Uso:  python contenido/herramientas/CAL.TVM/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, b, c = V.simbolos("x a b c")
R = sp.Rational
f = sp.Function("f")

# Demostración mediante función auxiliar h(x) = f(x) - f(a) - m*(x - a)
m = (f(b) - f(a)) / (b - a)
h = f(x) - f(a) - m * (x - a)
V.ok(sp.simplify(h.subs(x, a)) == 0 and sp.simplify(h.subs(x, b)) == 0,
     "función auxiliar h(x) = f(x) − f(a) − m(x − a) cumple h(a) = 0 y h(b) = 0",
     en=[("herramienta", "Sea $m = \\dfrac{f(b) - f(a)}{b - a}$"),
         ("herramienta", "h(a) = f(a) - f(a) - 0 = 0")])
dh = sp.diff(h, x)
V.ok(sp.simplify(dh - (sp.diff(f(x), x) - m)) == 0,
     "h'(x) = f'(x) − m, de modo que h'(c) = 0 ⇔ f'(c) = (f(b) − f(a))/(b − a)",
     en=[("herramienta", "En ambos casos existe un"),
         ("herramienta", "Como $h'(x) = f'(x) - m$")])
V.exento("herramienta", "La función $h$ es continua en $[a, b]$", "herencia de continuidad y derivabilidad de f")

# Figura lateral (figuras/herramienta.tex): g(x) = 2*sqrt(x) + 1/2 en [1/4, 4]
g = 2 * sp.sqrt(x) + R(1, 2)
ag, bg = R(1, 4), sp.Integer(4)
ya, yb = g.subs(x, ag), g.subs(x, bg)
mg = (yb - ya) / (bg - ag)
V.ok(ya == R(3, 2) and yb == R(9, 2) and mg == R(4, 5),
     "figura: A(1/4, 3/2), B(4, 9/2) y pendiente de la secante m = 4/5")
c_sol = sp.solve(sp.Eq(sp.diff(g, x), mg), x)
V.ok(c_sol == [R(25, 16)] and ag < c_sol[0] < bg and g.subs(x, c_sol[0]) == 3,
     "figura: tangente paralela en c = 25/16 ∈ (1/4, 4), punto (25/16, 3)")
V.ok(c_sol[0] != (ag + bg) / 2,
     "figura: c = 25/16 = 1.5625 ≠ (a + b)/2 = 2.125 (visiblemente distinto del punto medio)")
sec = sp.expand(mg * (x - ag) + ya)
tang = sp.expand(mg * (x - c_sol[0]) + g.subs(x, c_sol[0]))
V.ok(sec == R(4, 5) * x + R(13, 10) and tang == R(4, 5) * x + R(7, 4),
     "figura: secante y = 0.8x + 1.3 y tangente y = 0.8x + 1.75 (coordenadas exactas del .tex)")

# Contraejemplo en «Cuándo no sirve»: |x| en [-1, 1]
V.ok((abs(1) - abs(-1)) / (1 - (-1)) == 0
     and sp.diff(x, x) == 1 and sp.diff(-x, x) == -1,
     "cuándo no sirve: en |x| sobre [−1, 1], pendiente secante 0 pero f'(x) = ±1 ≠ 0 en todo x ≠ 0")

# =============================================================================================
# Comprobaciones adicionales
# =============================================================================================
# Demostración: los dos casos del paso de Rolle (h constante / extremo interior)
fa = 3 * x + 1                      # f afín: h ≡ 0, el caso en que máximo y mínimo están en los extremos
ma = (fa.subs(x, b) - fa.subs(x, a)) / (b - a)
ha = sp.simplify(fa - fa.subs(x, a) - ma * (x - a))
V.ok(ha == 0,
     "Rolle, caso 1: si f es afín, h ≡ 0 (máximo y mínimo en los extremos) y h' = 0 en todo punto",
     en=("herramienta", "Si ambos están en los extremos"))
gt = 2 * sp.sqrt(x) + R(1, 2)       # curva de la figura: h tiene un extremo interior en c = 25/16
at, bt = R(1, 4), sp.Integer(4)
mt = (gt.subs(x, bt) - gt.subs(x, at)) / (bt - at)
ht = gt - gt.subs(x, at) - mt * (x - at)
ct = R(25, 16)
V.ok(ht.subs(x, at) == 0 and ht.subs(x, bt) == 0 and sp.diff(ht, x).subs(x, ct) == 0
     and at < ct < bt and ht.subs(x, ct) > 0 and ht.subs(x, ct) > max(ht.subs(x, at), ht.subs(x, bt)),
     "Rolle, caso 2: en la curva de la figura h(1/4) = h(4) = 0 y h tiene su máximo interior en c = 25/16, con h'(c) = 0",
     en=("herramienta", "En ambos casos existe un"))

# Cuándo sirve (1): pendiente de la secante de un polinomio, término a término
k, = V.simbolos("k")
def pend_pot(n, lo, hi):
    return sp.cancel((hi**n - lo**n) / (hi - lo))
V.ok(pend_pot(1, a, b) == 1 and sp.expand(pend_pot(2, a, b) - (a + b)) == 0
     and sp.expand(pend_pot(3, a, b) - (a**2 + a * b + b**2)) == 0
     and sp.expand(pend_pot(0, a, b)) == 0,
     "cuándo sirve: pendiente de la secante por términos: 1 → 0, x → 1, x² → a + b, x³ → a² + ab + b²")
V.ok(all(sp.simplify(pend_pot(n, -k, k)) == 0 for n in (0, 2, 4, 6))
     and sp.simplify(pend_pot(1, -k, k) - 1) == 0 and sp.simplify(pend_pot(3, -k, k) - k**2) == 0
     and sp.simplify(pend_pot(5, -k, k) - k**4) == 0,
     "cuándo sirve: en [−k, k] solo cuentan las potencias impares (x → 1, x³ → k²); las pares y la constante se cancelan")

# Cuándo sirve (2)-(4): las remisiones se comprueban contra su clave oficial
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
claves = {i: [s.strip() for s in probs[i]["clave"].split("|")] for i in probs}
# B2023-2: signo de f' → crecimiento y decrecimiento (casillas ⑨, ⑩, ⑪)
f23 = x**3 / 3 - 2 * x**2 + 3 * x - R(4, 3)
d23 = sp.factor(sp.diff(f23, x))
V.ok(d23 == (x - 1) * (x - 3) and d23.subs(x, 0) > 0 and d23.subs(x, 2) < 0 and d23.subs(x, 4) > 0
     and [s.split()[0] for s in claves["B2023-2"][-3:]] == ["increasing", "decreasing", "increasing"],
     "cita B2023-2: f' = (x − 1)(x − 3) tiene signo +, −, +; f crece, decrece, crece (clave oficial)")
# B2018-3: f' + g' = 0 ⇒ f + g constante, y su valor se halla evaluando en un punto
f18 = sp.atan(x)
g18 = sp.atan(1 / x)
V.ok(sp.simplify(sp.diff(f18, x) + sp.diff(g18, x)) == 0
     and sp.simplify(f18.subs(x, 1) + g18.subs(x, 1) - sp.pi / 2) == 0
     and claves["B2018-3"][-2] == r"\dfrac{1}{2}\pi",
     "cita B2018-3: (f + g)' = 0 con f = arctan x, g = arctan(1/x); la constante, evaluada en x = 1, es π/2 (clave oficial)")
# Cuándo sirve: ln x < x − 1 si 0 < x < 1 (por el TVM para ln t en [x, 1]); B2019-3: el orden de las funciones sale del de sus derivadas
xs = R(1, 2)
c_tvm = (1 - xs) / (-sp.log(xs))    # el c ∈ (x, 1) del TVM para ln t en [x, 1]: −ln x = (1 − x)/c
xl = sp.Symbol("xl", positive=True)
V.ok(xs < c_tvm < 1 and sp.simplify(sp.log(1) - sp.log(xs) - (1 - xs) / c_tvm) == 0 and 1 / c_tvm > 1
     and -sp.log(xs) > 1 - xs and sp.log(xs) < xs - 1
     and sp.solve_univariate_inequality(sp.diff(xl - 1 - sp.log(xl), xl) < 0, xl, relational=False,
                                        domain=sp.Interval.open(0, 1)) == sp.Interval.open(0, 1)
     and (xl - 1 - sp.log(xl)).subs(xl, 1) == 0,
     "cuándo sirve: para x = 1/2, ln 1 − ln x = (1 − x)/c con c ∈ (x, 1) y 1/c > 1, luego −ln x > 1 − x y ln x < x − 1; "
     "en general, x − 1 − ln x decrece en (0, 1) hasta 0 en x = 1")
xr = sp.Symbol("xr", real=True)
fB, gB, hB = sp.exp(xr), 1 + xr, 1 + xr + xr**2 / 2
neg = sp.Interval.open(-sp.oo, 0)
d_fg = sp.diff(fB - gB, xr)                       # e^x − 1
d_hf = sp.diff(hB - fB, xr)                       # 1 + x − e^x
V.ok(sp.solve_univariate_inequality(d_fg < 0, xr, relational=False) == neg
     and d_hf.subs(xr, 0) == 0
     and sp.solve_univariate_inequality(sp.diff(d_hf, xr) > 0, xr, relational=False) == neg
     and (fB - gB).subs(xr, 0) == 0 and (hB - fB).subs(xr, 0) == 0
     and claves["B2019-3"][0:3] == ["h'(x)", "f'(x)", "g'(x)"] and claves["B2019-3"][3:6] == ["g(x)", "f(x)", "h(x)"],
     "cita B2019-3: en x < 0, (f − g)' = e^x − 1 < 0 y (h − f)' = 1 + x − e^x < 0 (crece hasta 0 en x = 0); con F(0) = G(0), "
     "el orden de las funciones se invierte respecto al de las derivadas: g < f < h (clave oficial)")
# Cota de incrementos: |f'| ≤ M ⇒ |f(b) − f(a)| ≤ M|b − a| (instancia: sen en [0, 1], M = 1)
# |cos x| ≤ 1 en todo R, y la desigualdad para todo a < b: x − sen x y x + sen x son crecientes (derivadas 1 ∓ cos x ≥ 0)
V.ok(sp.maximum(sp.cos(xr), xr, sp.Reals) == 1 and sp.minimum(sp.cos(xr), xr, sp.Reals) == -1
     and sp.minimum(sp.diff(xr - sp.sin(xr), xr), xr, sp.Reals) == 0
     and sp.minimum(sp.diff(xr + sp.sin(xr), xr), xr, sp.Reals) == 0,
     "cuándo sirve: |cos x| ≤ 1 en todo R, luego |sen b − sen a| ≤ |b − a| para todo a < b (x ∓ sen x son crecientes)")
c01 = sp.acos(sp.sin(1))                          # el c ∈ (0, 1) del TVM para sen en [0, 1]
V.ok(0 < c01 < 1 and sp.simplify(sp.cos(c01) * (1 - 0) - (sp.sin(1) - sp.sin(0))) == 0,
     "cuándo sirve: en [0, 1], sen 1 − sen 0 = cos(c)·1 con c = arccos(sen 1) ≈ 0.57 ∈ (0, 1)")

# Hipótesis de la cota de incrementos: sin continuidad en [a, b] la cota falla.
# Escalón con el salto solo en el extremo: f(-1) = 1 y f = 0 en (-1, 1]; es derivable en (-1, 1) con f' = 0 (M = 0),
# de modo que la única hipótesis que falla es la continuidad en [-1, 1] (en x = -1, por la derecha)
f_int = sp.Integer(0)                      # rama de f en (-1, 1]
f_ext = sp.Integer(1)                      # valor en el extremo x = -1
M_esc = sp.simplify(sp.diff(f_int, xr))    # |f'| = |0| en todo (-1, 1)
V.ok(M_esc == 0 and sp.limit(f_int, xr, -1, "+") == 0 and sp.limit(f_int, xr, -1, "+") != f_ext
     and abs(f_int - f_ext) > M_esc * (1 - (-1)),
     "cuándo sirve, hipótesis de la cota: con f(−1) = 1 y f = 0 en (−1, 1] (f' = 0 en (−1, 1), M = 0), el límite por la derecha "
     "en −1 es 0 ≠ f(−1): f no es continua en [−1, 1] y |f(1) − f(−1)| = 1 > M·2 = 0")

# Cuándo no sirve: en parábolas de eje vertical c = (a + b)/2 (B2019-1-3)
pa, qa, ca = V.simbolos("pa qa ca")
fpar = pa * x**2 + qa * x + ca
cpar = sp.solve(sp.Eq(sp.diff(fpar, x).subs(x, c), sp.cancel((fpar.subs(x, b) - fpar.subs(x, a)) / (b - a))), c)
V.ok(cpar == [(a + b) / 2],
     "cuándo no sirve: en y = px² + qx + r, f'(c) = m da c = (a + b)/2 exactamente (B2019-1-3)")

V.fin()
