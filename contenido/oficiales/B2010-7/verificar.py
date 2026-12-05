"""Verificación de MEXT 2010 · Problema 7 (B2010-7).

Comprueba: la solución completa (tangente por el origen a y = 2 ln x, perpendicular, región y área),
la clave oficial A-G, la figura solucion.tex, la Discusión (curva y = k ln x, concavidad, franjas
horizontales), la Trampa, las cuatro prácticas (a, b, c y la combinada) con sus soluciones y las citas a otros oficiales.

Uso:  python contenido/oficiales/B2010-7/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from comun import leer_csv  # noqa: E402
import numpy as np  # noqa: E402

V = Item(__file__)
x, t, k, y = V.simbolos("x t k y")
R = sp.Rational
e = sp.E
CARPETA = Path(__file__).resolve().parent


def cubre(cond, msg, *frag, archivo="solucion"):
    """Comprobación explícita que cubre los renglones de `archivo` que contienen cada fragmento."""
    V.ok(cond, msg, en=[(archivo, f) for f in frag])


def tangente(f, tt):
    """Tangente a f en x = tt, como expresión en x."""
    return sp.expand(sp.diff(f, x).subs(x, tt) * (x - tt) + f.subs(x, tt))


def crece(expr, a, b, n=40, var=None):
    """expr evaluada en n puntos de (a, b) (extremos excluidos) es estrictamente positiva."""
    var = var if var is not None else x
    pts = [a + (b - a) * R(i, n + 1) for i in range(1, n + 1)]
    return all(sp.N(expr.subs(var, p)) > 0 for p in pts)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = 2 * sp.log(x)
# (A, B): condición «la tangente en t pasa por el origen»
cond_t = sp.expand(tangente(f, t).subs(x, 0))              # ordenada en el origen de la tangente en t
V.ok(sp.simplify(cond_t - (-2 + 2 * sp.log(t))) == 0, "la tangente en t corta el eje y en −2 + 2 ln t",
     en=("solucion", "0 = \\dfrac{2}{t}\\cdot 0 - 2 + 2\\ln t"))
sol_t = sp.solve(sp.Eq(cond_t, 0), t)
V.ok(sol_t == [e], "−2 + 2 ln t = 0 ⇔ ln t = 1 ⇔ t = e (solución única)",
     en=[("solucion", "Si pasa por el origen"), ("solucion", "$\\ln$ es inyectiva: solución única")])
V.confirmar("solucion", "t", sol_t[0])
V.ok(sp.diff(f, x) == 2 / x and f.subs(x, e) == 2, "f′(x) = 2/x para x > 0 y f(e) = 2",
     en=[("solucion", "La curva existe para $x > 0$"), ("solucion", "$f(e) = 2\\ln e = 2$")])
pend_l = sp.diff(f, x).subs(x, e)
ell = tangente(f, e)
V.ok(pend_l == 2 / e and ell == 2 * x / e, "ℓ: y = (2/e) x, ordenada en el origen −2 + 2 ln e = 0")
V.confirmar("solucion", "y", ell)
V.ok(ell.subs(x, e) == 2, "ℓ pasa por P(e, 2): (2/e) · e = 2")
# (C, D, E): perpendicular
pend_m = -1 / pend_l
V.ok(pend_m == -e / 2 and pend_l * pend_m == -1 and pend_l != 0,
     "pendiente de m: −1/(2/e) = −e/2, con producto −1",
     en=("solucion", "La pendiente de $\\ell$ es $\\dfrac{2}{e} \\neq 0$"))
m_ec = sp.expand(pend_m * (x - e) + 2)
V.ok(m_ec == -e * x / 2 + e**2 / 2 + 2 and m_ec.subs(x, e) == 2,
     "m: y = −(e/2)(x − e) + 2 = −(e/2)x + e²/2 + 2 pasa por P(e, 2)",
     en=("solucion", "$m$ pasa por $\\mathrm{P}(e, 2)$"))
V.confirmar("solucion", "y", m_ec)
# (F, G): región y área
V.ok(sp.solve(sp.Eq(f, 0), x) == [1], "la curva corta el eje x solo en x = 1", en=("solucion", "Curva: $2\\ln x = 0"))
x2 = sp.solve(sp.Eq(m_ec, 0), x)
V.ok(len(x2) == 1 and sp.simplify(x2[0] - (e + 4 / e)) == 0 and sp.simplify(2 / e * (e**2 / 2 + 2) - (e + 4 / e)) == 0,
     "m corta el eje x solo en x = e + 4/e", en=("solucion", "-\\dfrac{e}{2}\\,x + \\dfrac{e^2}{2} + 2 = 0$, de donde"))
V.ok(sp.expand(m_ec - 2 - e / 2 * (e - x)) == 0
     and all(sp.N(f.subs(x, p)) < 2 for p in [R(1, 10), R(1), R(2), R(27, 10)])
     and all(sp.N(m_ec.subs(x, p)) > 2 for p in [R(1, 10), R(1), R(2), R(27, 10)]),
     "para 0 < x < e: f(x) < 2 < h(x) (h(x) − 2 = (e/2)(e − x))", en=("solucion", "Si $0 < x < e$: $f(x) = 2\\ln x < 2$"))
V.ok(all(sp.N(f.subs(x, p)) > 2 and sp.N(m_ec.subs(x, p)) < 2 for p in [R(28, 10), R(3), R(5), R(100)]),
     "para x > e: f(x) > 2 > h(x)", en=("solucion", "Si $x > e$: $f(x) > 2$ y $h(x) < 2$"))
V.ok(sp.integrate(sp.log(x), (x, 1, e)) == 1
     and sp.simplify(sp.integrate(sp.log(x), (x, 1, e)) - ((e * sp.log(e) - 1 * sp.log(1)) - sp.integrate(x * (1 / x), (x, 1, e)))) == 0
     and sp.diff(x * sp.log(x), x) == sp.log(x) + 1,
     "partes: ∫₁^e ln x dx = [x ln x]₁^e − ∫₁^e dx = e − (e − 1) = 1",
     en=("solucion", "\\Ini{\\int_1^e \\ln x\\,dx}"))
V.ok(sp.integrate(f, (x, 1, e)) == 2 and all(f.subs(x, p) >= 0 for p in [1, 2, e]),
     "∫₁^e 2 ln x dx = 2, con f ≥ 0 en [1, e]")
base, altura = (e + 4 / e) - e, 2
V.ok(base == 4 / e and altura == 2 and base * altura / 2 == 4 / e,
     "triángulo de vértices (e, 0), (e + 4/e, 0) y P(e, 2): base 4/e, altura 2, área 4/e",
     en=("solucion", "Triángulo de vértices $(e, 0)$, $\\bigl(e + \\dfrac{4}{e}, 0\\bigr)$ y $\\mathrm{P}(e, 2)$"))
S = sp.integrate(f, (x, 1, e)) + base * altura / 2
V.confirmar("solucion", "S", S)
# Comprobación independiente del área por conteo en malla (sin integrales simbólicas)
xs = np.linspace(0.0, float(e + 4 / e), 2_000_001)
alto = np.where(xs < 1, 0.0, np.where(xs <= float(e), 2 * np.log(np.clip(xs, 1e-300, None)),
                                       -float(e) / 2 * xs + float(e**2 / 2 + 2)))
V.ok(abs(np.trapezoid(np.clip(alto, 0, None), xs) - float(S)) < 1e-6,
     f"área S por malla numérica ≈ {float(S):.5f} (independiente de la integral simbólica)")
V.clave([sp.log(sol_t[0]),                                   # A: ln t
         sp.simplify(pend_l * e),                            # B: y = (B/e) x
         sp.simplify(-e / pend_m),                           # C: pendiente de m = −e/C
         sp.simplify(e**2 / (-pend_m * e)),                  # D: término e²/D = (e/C)·e
         f.subs(x, e),                                       # E: ordenada de P
         sp.integrate(f, (x, 1, e)),                         # F: parte entera del área
         sp.simplify((S - 2) * e)])                          # G: S = F + G/e

# Figura de la solución (figuras/solucion.tex): ventana x ∈ [0, 4.7], y ∈ [−1.4, 3.2]
fig = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
def num_fig(patron):
    m_ = re.search(patron, fig)
    return float(m_.group(1)) if m_ else None
a1 = num_fig(r"\{(-?[0-9.]+)\*x \+ [0-9.]+\}")
b1 = num_fig(r"\{-?[0-9.]+\*x \+ ([0-9.]+)\}")
V.ok(abs(a1 - float(pend_m)) < 1e-8 and abs(b1 - float(e**2 / 2 + 2)) < 1e-8,
     "figura: la recta azul dibujada es m: y = −(e/2)x + e²/2 + 2")
V.ok(abs(2 / 2.718281828 - float(pend_l)) < 1e-8 and "2*x/2.718281828" in fig,
     "figura: la recta discontinua dibujada es ℓ: y = 2x/e (pendiente 2/e)")
V.ok("{2*ln(x)}" in fig and abs(float(e) - 2.718281828) < 1e-8 and abs(float(e + 4 / e) - 4.189799593) < 1e-8,
     "figura: la curva dibujada es y = 2 ln x; las marcas del eje son 1, e y e + 4/e")
ymax_m = float(m_ec.subs(x, 1.98))
V.ok(abs(ymax_m - 3.0) < 0.01 and float(m_ec.subs(x, 4.45)) > -1.4
     and float(f.subs(x, 4.4)) < 3.2 and float(f.subs(x, 0.5)) > -1.4 and float(e + 4 / e) < 4.7
     and float(2 / e * 4.2) < 3.2,
     "figura: curva, ℓ, m y los puntos (1, 0), P y (e + 4/e, 0) caben en la ventana [0, 4.7] × [−1.4, 3.2]")
escala_x, escala_y = map(R, re.search(r"x=([0-9.]+)mm, y=([0-9.]+)mm", (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")).groups())
V.ok(escala_x * R("4.7") < R("41.9"), "figura: 4.7 unidades × 7.0 mm = 32.9 mm, cabe en las 4 columnas laterales (41.9 mm)")
V.ok(sp.simplify(escala_x**2 + escala_y**2 * pend_l * pend_m) == 0,
     "figura: los vectores directores escalados de ℓ y m conservan el ángulo recto")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: y = k ln x
fk = k * sp.log(x)
condk = sp.expand(tangente(fk, t).subs(x, 0))
V.ok(sp.simplify(condk - k * (sp.log(t) - 1)) == 0 and sp.solve(sp.Eq(condk, 0), t) == [e],
     "y = k ln x: la tangente en t pasa por el origen ⇔ k(ln t − 1) = 0 ⇔ t = e, para todo k > 0",
     en=[("solucion", "Tangente en $t$ por el origen: $0 = \\dfrac{k}{t}"),
         ("solucion", "$\\ln t = 1$, luego $t = e$ cualquiera que sea $k$")])
pl_k = sp.diff(fk, x).subs(x, e)
pm_k = -1 / pl_k
m_k = sp.expand(pm_k * (x - e) + k)
V.ok(pl_k * e == k and tangente(fk, e) == k * x / e and pm_k == -e / k and m_k.subs(x, e) == k,
     "y = k ln x: ℓ: y = (k/e)x y m: y = −(e/k)(x − e) + k", en=("solucion", "\\ell\\colon\\ y = \\dfrac{k}{e}\\,x"))
xi_k = sp.solve(sp.Eq(m_k, 0), x)
V.ok(len(xi_k) == 1 and sp.simplify(xi_k[0] - (e + k**2 / e)) == 0, "y = k ln x: m corta el eje x en e + k²/e",
     en=("solucion", "$m$ corta el eje $x$ en $e + \\dfrac{k^2}{e}$"))
Sk = sp.integrate(fk, (x, 1, e)) + R(1, 2) * (k**2 / e) * k
V.ok(sp.simplify(Sk - (k + k**3 / (2 * e))) == 0 and sp.simplify(sp.integrate(fk, (x, 1, e)) - k) == 0,
     "y = k ln x: S = ∫₁^e k ln x dx + ½ · (k²/e) · k = k + k³/(2e)",
     en=[("solucion", "\\Ini{S}{= \\int_1^e k\\ln x\\,dx"), ("solucion", "\\Sig{= k + \\dfrac{k^3}{2e}}")])
V.ok(sp.simplify(Sk.subs(k, 2) - (2 + 4 / e)) == 0 and sp.simplify(k + k**3 / (2 * e) - Sk) == 0,
     "con k = 2: S = 2 + 8/(2e) = 2 + 4/e, la respuesta del problema",
     en=("solucion", "Con $k = 2$: \\M{S = 2 + \\dfrac{8}{2e}"))
# Hipótesis k > 0 de la Generalización: con k < 0 la curva queda bajo el eje x de 1 a e y la región cambia
V.ok(all(sp.N((-2 * sp.log(x)).subs(x, p)) <= 0 for p in [1, 2, e]),
     "hipótesis k > 0: con k < 0 la curva de x = 1 a x = e queda bajo el eje x y la descripción de la región no vale")
# f(t) = t f′(t) y f(x)/x
V.ok(sp.simplify(sp.diff(f / x, x) - 2 * (1 - sp.log(x)) / x**2) == 0 and sp.solve(sp.diff(f / x, x), x) == [e]
     and crece(sp.diff(f / x, x), 0, e) and not crece(sp.diff(f / x, x), e, 10)
     and sp.simplify(sp.diff(f / x, x) * x**2 - (x * sp.diff(f, x) - f)) == 0,
     "f(x)/x = 2 ln x/x: derivada 2(1 − ln x)/x², positiva antes de e y negativa después; f(t) = t f′(t) ⇔ (f/x)′ = 0")
V.ok(sp.simplify((f / x).subs(x, e) - 2 / e) == 0 and 2 / e > sp.N(f.subs(x, 2) / 2) and 2 / e > sp.N(f.subs(x, 4) / 4),
     "la pendiente 2/e es la mayor de las rectas por el origen que alcanzan la curva (f(x)/x ≤ 2/e)")
# 2.2 g(x) = (2/e)x − 2 ln x ≥ 0
g = 2 / e * x - 2 * sp.log(x)
V.ok(sp.simplify(g.subs(x, e)) == 0,
     "g(e) = (2/e) · e − 2 ln e = 0", en=("solucion", "$g(e) = \\dfrac{2}{e}\\cdot e - 2\\ln e = 0$"))
gp = sp.diff(g, x)
V.ok(sp.simplify(gp - 2 * (x - e) / (e * x)) == 0, "g′(x) = 2/e − 2/x = 2(x − e)/(e x)",
     en=("solucion", "$g'(x) = \\dfrac{2}{e} - \\dfrac{2}{x}"))
V.ok(crece(-gp, 0, e) and crece(gp, e, 20) and sp.solve(gp, x) == [e],
     "g′ < 0 en (0, e) y g′ > 0 en (e, ∞); único crítico en x = e",
     en=[("solucion", "$g'(x) < 0$ si $0 < x < e$"), ("solucion", "$g$ decrece hasta $x = e$")])
V.ok(crece(g, 0, e) and crece(g, e, 20) and sp.N(g.subs(x, e)) == 0 and sp.diff(f, x, 2) == -2 / x**2,
     "g(x) > 0 para x ≠ e (ln x < x/e) y f″(x) = −2/x² < 0: la curva es cóncava",
     en=("solucion", "$g(x) > 0$ para todo $x \\neq e$"))
# ℓ es la única tangente por el origen (t = e es la única raíz) y las demás rectas por el origen cortan o no alcanzan
V.ok(sp.solve(sp.Eq(sp.log(t), 1), t) == [e], "ln t = 1 tiene una sola solución: ℓ es la única tangente por el origen")
# 2.3 Franjas horizontales
xc = sp.exp(y / 2)
xm = sp.solve(sp.Eq(m_ec, y), x)[0]
V.ok(sp.simplify(xm - (e + 4 / e - 2 * y / e)) == 0 and sp.simplify(f.subs(x, xc) - y) == 0
     and sp.simplify(xc.subs(y, 0)) == 1 and sp.simplify(xc.subs(y, 2)) == e,
     "x = e^{y/2} (curva) y x = e + 4/e − 2y/e (m), con 0 ≤ y ≤ 2",
     en=("solucion", "Curva: $y = 2\\ln x \\iff x = e^{y/2}$"))
dif = xm - xc
V.ok(sp.simplify(dif.subs(y, 2)) == 0 and sp.N(dif.subs(y, 0)) > 0 and sp.simplify(dif.subs(y, 0) - (e + 4 / e - 1)) == 0
     and crece(dif, 0, 2, var=y) and all(sp.N(sp.diff(dif, y).subs(y, p)) < 0 for p in [0, 1, 2]),
     "x_m − x_curva > 0 en [0, 2) y se anula en y = 2 (la diferencia decrece)",
     en=("solucion", "Para $0 \\le y < 2$, la curva queda a la izquierda de $m$"))
prim = (e + 4 / e) * y - y**2 / e - 2 * sp.exp(y / 2)
Sh = sp.integrate(dif, (y, 0, 2))
V.ok(sp.simplify(sp.diff(prim, y) - dif) == 0 and sp.simplify(prim.subs(y, 2) - prim.subs(y, 0) - Sh) == 0
     and sp.simplify(Sh - S) == 0 and sp.simplify(prim.subs(y, 2) - 4 / e) == 0 and prim.subs(y, 0) == -2,
     "S por franjas horizontales: ∫₀² (e + 4/e − 2y/e − e^{y/2}) dy = 2 + 4/e, igual que por franjas verticales",
     en=[("solucion", "\\Ini{S}{= \\int_0^2 \\left(e + \\dfrac{4}{e}"),
         ("solucion", "\\Sig{= \\left[\\left(e + \\dfrac{4}{e}\\right)y"),
         ("solucion", "\\Sig{= \\left(2e + \\dfrac{8}{e} - \\dfrac{4}{e} - 2e\\right)")])
V.ok(abs(float(S) - 3.47) < 0.005, "S ≈ 3.47", en=None)
# Contraste: y = x + ln x es estrictamente creciente, pero x no se despeja con funciones elementales
V.ok(sp.diff(x + sp.log(x), x) == 1 + 1 / x and crece(sp.diff(x + sp.log(x), x), 0, 10),
     "y = x + ln x es estrictamente creciente (derivada 1 + 1/x > 0); la inversa es la W de Lambert, no elemental")

# =============================================================================================
# 3. Trampa
# =============================================================================================
pm_mal = -pend_l
m_mal = sp.expand(pm_mal * (x - e) + 2)
x_mal = sp.solve(sp.Eq(m_mal, 0), x)[0]
tri_mal = R(1, 2) * (x_mal - e) * 2
V.ok(m_mal == -2 * x / e + 4 and sp.simplify(x_mal - 2 * e) == 0 and sp.simplify(tri_mal - e) == 0
     and sp.simplify(sp.integrate(f, (x, 1, e)) + tri_mal - (2 + e)) == 0,
     "Trampa: con pendiente −2/e se obtiene m: y = −(2/e)x + 4, corte en 2e, triángulo e y S = 2 + e")
V.ok(sp.simplify(pend_l * pm_mal) == -4 / e**2 and abs(float(-4 / e**2) + 0.54) < 0.005 and sp.simplify(pend_l * pend_m) == -1,
     "Trampa, comprobación: (2/e)(−2/e) = −4/e² ≈ −0.54 ≠ −1; con −e/2 el producto es −1")
casilla_erronea = sp.simplify(-e / pm_mal)
V.ok(casilla_erronea == e**2 / 2 and 3 < casilla_erronea < 4,
     "Trampa, comprobación: la pendiente errónea exigiría C = e²/2, entre 3 y 4")
V.ok(float(pend_l) < 1 and abs(float(pend_l) - 0.74) < 0.005 and abs(float(pend_m)) > 1,
     "Trampa, comprobación: 2/e ≈ 0.74 < 1 (menos de 45°), luego la perpendicular debe cumplir |m| > 1; |−e/2| ≈ 1.36 sí")
V.ok(sp.N(sp.atan(pend_l)) < sp.N(sp.pi / 4) and sp.N(sp.atan(abs(pm_mal))) < sp.N(sp.pi / 4),
     "Trampa: con −2/e la «perpendicular» forma, como ℓ, menos de 45° con el eje x: no puede ser perpendicular a ℓ")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# ---- Gemela: y = 2 log x, tangente por (0, 2)
c0 = 2
cond_g = sp.expand(tangente(f, t).subs(x, 0))
V.ok(sp.simplify(cond_g - (-2 + 2 * sp.log(t))) == 0 and sp.solve(sp.Eq(cond_g, c0), t) == [sp.exp(2)],
     "gemela: la tangente en t pasa por (0, 2) ⇔ 2 = −2 + 2 ln t ⇔ ln t = 2 ⇔ t = e² (solución única)",
     en=("respuestas", "Pasa por $(0, 2)$"))
tg = sp.exp(2)
V.confirmar("respuestas", "t", tg)
V.ok(f.subs(x, tg) == 4 and sp.diff(f, x).subs(x, tg) == 2 / tg and sp.simplify(sp.diff(f, x).subs(x, tg) - 2 * sp.exp(-2)) == 0,
     "gemela: P(e², 4) y la pendiente de ℓ es 2/e²", en=("respuestas", "$f(e^2) = 2\\ln e^2 = 4$"))
ell_g = tangente(f, tg)
V.ok(sp.simplify(ell_g - (2 * x / tg + 2)) == 0 and ell_g.subs(x, 0) == 2,
     "gemela: ℓ: y = (2/e²)x + 2 pasa por (0, 2) y por P")
V.confirmar("respuestas", "y", sp.simplify(ell_g))
pm_g = -1 / sp.diff(f, x).subs(x, tg)
m_g = sp.expand(pm_g * (x - tg) + 4)
V.ok(sp.simplify(pm_g + tg / 2) == 0 and sp.simplify(m_g - (-tg * x / 2 + sp.exp(4) / 2 + 4)) == 0
     and sp.simplify(pm_g * sp.diff(f, x).subs(x, tg)) == -1,
     "gemela: pendiente de m = −e²/2; m: y = −(e²/2)x + e⁴/2 + 4",
     en=("respuestas", "Pendiente de $m$: $-\\dfrac{1}{2/e^2} = -\\dfrac{e^2}{2}$"))
V.confirmar("respuestas", "y", m_g)
xm_g = sp.solve(sp.Eq(m_g, 0), x)[0]
V.ok(sp.solve(sp.Eq(f, 0), x) == [1] and sp.simplify(xm_g - (tg + 8 / tg)) == 0
     and sp.simplify(2 / tg * (sp.exp(4) / 2 + 4) - xm_g) == 0,
     "gemela: cortes con el eje x: la curva en 1 y m en e² + 8/e²",
     en=("respuestas", "Cortes con el eje $x$: la curva en $x = 1$"))
int_g = sp.integrate(f, (x, 1, tg))
prim_g = 2 * (x * sp.log(x) - x)
V.ok(sp.simplify(sp.diff(prim_g, x) - f) == 0 and sp.simplify(prim_g.subs(x, tg) - prim_g.subs(x, 1) - int_g) == 0
     and sp.simplify(int_g - (2 * tg + 2)) == 0
     and sp.simplify(2 * ((2 * tg - tg) - (0 - 1)) - (2 * tg + 2)) == 0,
     "gemela: ∫₁^{e²} 2 ln x dx = 2[x ln x − x]₁^{e²} = 2e² + 2",
     en=[("respuestas", "\\Ini{\\int_1^{e^2} 2\\ln x\\,dx}{= 2\\bigl[x\\ln x - x\\bigr]_1^{e^2}}"),
         ("respuestas", "\\Sig{= 2\\bigl[(2e^2 - e^2) - (0 - 1)\\bigr] = 2e^2 + 2}")])
tri_g = R(1, 2) * (8 / tg) * 4
V.ok(sp.simplify(tri_g - 16 * sp.exp(-2)) == 0,
     "gemela: triángulo de base 8/e² y altura 4: área 16/e²",
     en=("respuestas", "Triángulo de base $\\dfrac{8}{e^2}$ y altura $4$"))
S_g = int_g + tri_g
V.ok(sp.simplify(S_g - (2 * tg + 2 + 16 / tg)) == 0 and sp.simplify(S_g - (2 * sp.exp(2) + 2 + 16 * sp.exp(-2))) == 0,
     "gemela: S = 2e² + 2 + 16/e² (≈ 18.94)", en=("respuestas", "\\M{S = 2e^2 + 2 + \\dfrac{16}{e^2}}"))
xs_g = np.linspace(1.0, float(xm_g), 2_000_001)
alto_g = np.where(xs_g <= float(tg), 2 * np.log(xs_g), -float(tg) / 2 * xs_g + float(sp.exp(4) / 2 + 4))
V.ok(abs(np.trapezoid(np.clip(alto_g, 0, None), xs_g) - float(S_g)) < 1e-5 and abs(float(S_g) - 18.94) < 0.01,
     "gemela: S ≈ 18.94 por malla numérica")
# la región está bien definida: m y la curva solo se cortan en P (misma demostración que en el oficial)
V.ok(all(sp.N(f.subs(x, p)) < 4 < sp.N(m_g.subs(x, p)) for p in [R(1, 5), R(1), R(5), R(7)])
     and all(sp.N(f.subs(x, p)) > 4 > sp.N(m_g.subs(x, p)) for p in [R(8), R(20)]),
     "gemela: para x < e², f < 4 < m; para x > e², f > 4 > m (un solo punto común, P)")
# Respuesta de la gemela (A–I): ln t, B/e², C, e²/D, e⁴/E, F, G e² + H + I/e²
A_g = sp.log(tg)
B_g = sp.simplify(sp.diff(f, x).subs(x, tg) * tg)                    # pendiente de ℓ = B/e²
C_g = ell_g.subs(x, 0)                                                  # ordenada en el origen de ℓ
D_g = sp.simplify(-tg / pm_g)                                           # pendiente de m = −e²/D
E_g = sp.simplify(sp.exp(4) / (m_g.subs(x, 0) - 4))                     # término e⁴/E
F_g = f.subs(x, tg)                                                     # ordenada de P
V.ok([A_g, B_g, C_g, D_g, E_g, F_g] == [2, 2, 2, 2, 2, 4]
     and sp.expand(S_g - (2 * sp.exp(2) + 2 + 16 / sp.exp(2))) == 0,
     "gemela: casillas A–F = 2, 2, 2, 2, 2, 4 y S = G e² + H + I/e² con (G, H, I) = (2, 2, 16)")
err_g = sp.integrate(f, (x, 1, tg))
V.ok(sp.diff(x * sp.log(x), x) == sp.log(x) + 1 and sp.simplify(2 * tg * sp.log(tg) - 4 * tg) == 0
     and float(4 * tg) > float(4 * (tg - 1)) and abs(float(4 * (tg - 1)) - 25.56) < 0.01 and abs(float(4 * tg) - 29.56) < 0.01
     and max(float(f.subs(x, p)) for p in np.linspace(1, float(tg), 50)) <= 4 + 1e-12 and float(err_g) < 4 * (float(tg) - 1),
     "gemela, «Si se obtuvo»: tomar x ln x como primitiva da 4e² ≈ 29.56 > 4(e² − 1) ≈ 25.56, cota del rectángulo [1, e²] × [0, 4]; "
     "(x ln x)′ = ln x + 1")
V.excepcion("respuestas", "\\displaystyle\\int_1^{e^2} 2\\ln x\\,dx = 4e^2",
            "es el resultado erróneo de «Si se obtuvo» (se confunde la primitiva); su falsedad está comprobada arriba")
# ---- Variación: y = ln x, tangente por el origen, región curva-ℓ-eje x
fl = sp.log(x)
cond_v = sp.expand(tangente(fl, t).subs(x, 0))
V.ok(sp.simplify(cond_v - (-1 + sp.log(t))) == 0 and sp.solve(sp.Eq(cond_v, 0), t) == [e],
     "variación: la tangente en t a ln x pasa por el origen ⇔ ln t = 1 ⇔ t = e",
     en=("respuestas", "Pasa por el origen: $0 = -1 + \\ln t$"))
V.confirmar("respuestas", "t", e)
ell_v = tangente(fl, e)
V.ok(ell_v == x / e and fl.subs(x, e) == 1 and sp.diff(fl, x).subs(x, e) == 1 / e and cond_v.subs(t, e) == 0,
     "variación: ℓ: y = x/e y P(e, 1)", en=("respuestas", "$f(e) = 1$: $\\mathrm{P}(e, 1)$"))
V.confirmar("respuestas", "y", ell_v)
V.ok(sp.diff(fl, x, 2) == -1 / x**2 and crece(x / e - sp.log(x), 0, e) and crece(x / e - sp.log(x), e, 20),
     "variación: f″ = −1/x² < 0 y ℓ queda sobre la curva: x/e − ln x > 0 para x ≠ e",
     en=("respuestas", "$f''(x) = -\\dfrac{1}{x^2} < 0$"))
V.ok(sp.solve(sp.Eq(fl, 0), x) == [1] and all(sp.N(fl.subs(x, p)) < 0 for p in [R(1, 10), R(1, 2)])
     and all(sp.N(p / e - sp.Max(0, fl.subs(x, p))) >= 0 for p in [R(1, 10), R(1, 2), R(1), R(2)]),
     "variación: para 0 ≤ x ≤ 1 la región va del eje x a ℓ (la curva queda bajo el eje); para 1 ≤ x ≤ e, de la curva a ℓ",
     en=("respuestas", "Para $0 \\le x \\le 1$ la región va del eje $x$ a $\\ell$"))
tri_v = sp.integrate(x / e, (x, 0, e))
parte_v = sp.integrate(fl, (x, 1, e))
S_v = tri_v - parte_v
V.ok(tri_v == e / 2 and parte_v == 1 and sp.diff(x * sp.log(x) - x, x) == sp.log(x),
     "variación: ∫₀^e x/e dx = e/2 (triángulo) y ∫₁^e ln x dx = 1",
     en=[("respuestas", "\\Ini{S}{= \\int_0^e \\dfrac{x}{e}\\,dx - \\int_1^e \\ln x\\,dx}"),
         ("respuestas", "\\Sig{= \\dfrac{e}{2} - \\bigl[x\\ln x - x\\bigr]_1^e}")])
V.ok(sp.simplify(S_v - (e / 2 - 1)) == 0 and abs(float(S_v) - 0.36) < 0.005,
     "variación: S = e/2 − 1 ≈ 0.36", en=("respuestas", "\\Sig{= \\dfrac{e}{2} - \\bigl[0 - (0 - 1)\\bigr]"))
xs_v = np.linspace(1e-9, float(e), 2_000_001)
V.ok(abs(np.trapezoid(xs_v / float(e) - np.maximum(0, np.log(xs_v)), xs_v) - float(S_v)) < 1e-6,
     "variación: S por malla numérica (con la frontera inferior max(0, ln x)) coincide con e/2 − 1")
V.ok(sp.integrate(x / e - sp.log(x), (x, 0, e)) == e / 2 and sp.integrate(-sp.log(x), (x, 0, 1)) == 1 and S_v < e / 2,
     "variación, «Si se obtuvo»: integrar desde 0 da e/2 (añade ∫₀¹ (−ln x) dx = 1, fuera de la región); S < e/2 (triángulo que la contiene)")
# ---- Transferencia: y = e^x, tangente por el origen, perpendicular, región con los dos ejes
fx = sp.exp(x)
cond_x = sp.expand(tangente(fx, t).subs(x, 0))
V.ok(sp.simplify(cond_x - sp.exp(t) * (1 - t)) == 0 and sp.solve(sp.Eq(cond_x, 0), t) == [1] and sp.exp(t).subs(t, 1) > 0,
     "transferencia: la tangente en t a e^x pasa por el origen ⇔ e^t(1 − t) = 0 ⇔ t = 1",
     en=("respuestas", "Pasa por el origen: $0 = e^t(1 - t)$"))
V.confirmar("respuestas", "t", 1)
ell_x = tangente(fx, 1)
V.ok(ell_x == e * x and fx.subs(x, 1) == e and sp.diff(fx, x).subs(x, 1) == e,
     "transferencia: P(1, e) y ℓ: y = e x", en=("respuestas", "$f(1) = e$: $\\mathrm{P}(1, e)$"))
V.confirmar("respuestas", "y", ell_x)
pm_x = -1 / e
m_x = sp.expand(pm_x * (x - 1) + e)
V.ok(m_x == -x / e + e + 1 / e and pm_x * e == -1,
     "transferencia: pendiente de m = −1/e; m: y = −x/e + e + 1/e",
     en=("respuestas", "Pendiente de $m$: $-\\dfrac{1}{e}$"))
V.confirmar("respuestas", "y", m_x)
xi_x = sp.solve(sp.Eq(m_x, 0), x)[0]
V.ok(sp.simplify(xi_x - (e**2 + 1)) == 0 and sp.simplify(e * (e + 1 / e) - (e**2 + 1)) == 0,
     "transferencia: m corta el eje x en e² + 1", en=("respuestas", "Corte de $m$ con el eje $x$"))
dm = sp.diff(m_x - sp.exp(x), x)
V.ok(sp.simplify(dm + 1 / e + sp.exp(x)) == 0 and all(sp.N(dm.subs(x, p)) < 0 for p in [-5, 0, 1, 3])
     and sp.simplify((m_x - sp.exp(x)).subs(x, 1)) == 0,
     "transferencia: la ordenada de m menos e^x es decreciente y se anula en x = 1: la curva y m solo se cortan en P",
     en=("respuestas", "La curva y $m$ solo se cortan en $\\mathrm{P}$"))
V.ok(sp.integrate(fx, (x, 0, 1)) == e - 1,
     "transferencia: ∫₀¹ e^x dx = e − 1", en=("respuestas", "\\int_0^1 e^x\\,dx"))
tri_x = R(1, 2) * (e**2) * e
V.ok(sp.simplify(xi_x - 1 - e**2) == 0 and tri_x == e**3 / 2,
     "transferencia: triángulo de vértices (1, 0), (e² + 1, 0) y P(1, e): base e², altura e, área e³/2",
     en=("respuestas", "Triángulo de vértices $(1, 0)$, $(e^2 + 1, 0)$"))
S_x = sp.integrate(fx, (x, 0, 1)) + tri_x
V.confirmar("respuestas", "S", S_x)
V.ok(sp.simplify(S_x - (e**3 / 2 + e - 1)) == 0 and abs(float(S_x) - 11.76) < 0.005,
     "transferencia: S = e − 1 + e³/2 ≈ 11.76")
xs_x = np.linspace(0.0, float(e**2 + 1), 3_000_001)
alto_x = np.where(xs_x <= 1, np.exp(xs_x), -xs_x / float(e) + float(e + 1 / e))
V.ok(abs(np.trapezoid(np.clip(alto_x, 0, None), xs_x) - float(S_x)) < 1e-5,
     "transferencia: S por malla numérica (región bajo la curva hasta x = 1 y bajo m después) coincide")
V.ok(S_x - sp.integrate(fx, (x, 0, 1)) == tri_x and tri_x > 0 and float(S_x) > float(e - 1),
     "transferencia, «Si se obtuvo»: S = e − 1 omite el triángulo bajo m (área e³/2 > 0)")

# ---- Combinada (CAL.AREA + ALG.COMP): C: y = 2 ln x; R: curva, eje y, y = 0 e y = 2; T: curva, eje x y x = e
CBN = "respuestas:combinada"
xp = sp.Symbol("xp", positive=True)
fC = 2 * sp.log(x)
V.ok(sp.solve(sp.Eq(y, 2 * sp.log(xp)), xp) == [sp.exp(y / 2)] and sp.simplify(2 * sp.log(sp.exp(y / 2)) - y) == 0
     and sp.simplify(sp.exp(sp.log(xp**2) / 2) - xp) == 0 and sp.exp(R(0)) == 1 and sp.exp(R(2) / 2) == e,
     "combinada (1): x = e^{y/2} es la inversa de y = 2 ln x (se despeja con SymPy y f(g(y)) = y); en y = 0 da x = 1 y en y = 2 da x = e",
     en=(CBN, r"(1) De $y = 2\ln x$ se despeja"))
AR = sp.integrate(sp.exp(y / 2), (y, 0, 2))
xs_R = np.linspace(0.0, float(e), 2_000_001)
alto_R = np.where(xs_R < 1, 2.0, 2.0 - 2 * np.log(np.maximum(xs_R, 1e-300)))
V.ok(all(1 <= float(sp.exp(R(yv, 8) / 2)) <= float(e) for yv in range(0, 17)) and sp.exp(y / 2).subs(y, 0) == 1
     and abs(np.trapezoid(alto_R, xs_R) - float(2 * e - 2)) < 1e-5,
     "combinada (1): la franja horizontal de R a la altura y mide e^{y/2} (entre 1 y e) y el área sumando franjas verticales (altura 2 hasta x = 1 y 2 − 2 ln x hasta x = e) también da 2e − 2",
     en=(CBN, r"Para $0 \le y \le 2$, la región $R$ va del eje $y$"))
V.ok(AR == 2 * e - 2 and sp.diff(2 * sp.exp(y / 2), y) == sp.exp(y / 2) and sp.integrate(sp.exp(y / 2) - 0, (y, 0, 2)) == 2 * e - 2
     and abs(float(AR) - 3.4366) < 1e-3,
     "combinada (1): A_R = ∫₀² e^{y/2} dy = [2e^{y/2}]₀² = 2e − 2 ≈ 3.437 (la primitiva deriva en e^{y/2})",
     en=(CBN, r"\Ini{A_R}{= \int_0^2 \bigl(e^{y/2} - 0\bigr)\,dy"))
malla = [(R(i, 40) * e, R(j, 40) * 2) for i in range(0, 41) for j in range(0, 41)]
en_R = lambda p: p[0] <= sp.exp(p[1] / 2)                       # noqa: E731  (x ≤ e^{y/2}, es decir, y ≥ 2 ln x)
en_T = lambda p: p[0] >= 1 and p[1] <= 2 * sp.log(p[0])         # noqa: E731
resto = [p for p in malla if sp.N(p[1] - 2 * sp.log(p[0]) if p[0] > 0 else 1) != 0]
V.ok(all(bool(en_R(p)) != bool(en_T(p)) for p in resto if p[0] > 0) and len(resto) > 1500,
     "combinada (2): en una malla de 1681 puntos del rectángulo [0, e] × [0, 2], cada punto fuera de la curva está en R o en T, y en uno solo (R y T no se solapan y llenan el rectángulo, de área 2e)",
     en=(CBN, r"(2) Un punto $(x, y)$ del rectángulo"))
AT = sp.integrate(fC, (x, 1, e))
xs_T = np.linspace(1.0, float(e), 2_000_001)
V.ok(sp.simplify(2 * e - AR - 2) == 0 and AT == 2 and abs(np.trapezoid(2 * np.log(xs_T), xs_T) - 2) < 1e-6,
     "combinada (2): 2e − (2e − 2) = 2 = A_T, y la integral de 2 ln x de 1 a e (SymPy y trapecios) da 2",
     en=(CBN, r"A_R + A_T = 2e \iff A_T = 2e - (2e - 2) = 2"))
V.ok(sp.diff(x * sp.log(x) - x, x) == sp.log(x) and sp.integrate(sp.log(x), x) == x * sp.log(x) - x,
     "combinada (3): la primitiva de ln x por partes (u = ln x, v′ = 1) es x ln x − x",
     en=(CBN, r"(3) Por partes, con $u = \ln x$ y $v' = 1$"))
V.ok(all(fC.subs(x, p) >= 0 for p in (1, R(3, 2), 2, e)) and all(fC.subs(x, p) < 0 for p in (R(1, 10), R(1, 2), R(9, 10))),
     "combinada (3): 2 ln x ≥ 0 si x ≥ 1 (T queda sobre el eje x) y 2 ln x < 0 si 0 < x < 1",
     en=(CBN, r"\Ini{A_T}{= \int_1^e 2\ln x\,dx = 2\bigl[x\ln x - x\bigr]_1^e}"))
V.ok(2 * ((e * sp.log(e) - e) - (1 * sp.log(1) - 1)) == 2 == AT and (e - e) - (0 - 1) == 1,
     "combinada (3): 2[(e − e) − (0 − 1)] = 2, igual que el resultado de (2)",
     en=(CBN, r"\Sig{= 2\bigl[(e - e) - (0 - 1)\bigr] = 2}"))
f3, a3, b3 = x**3, 1, 2
inv3 = sp.integrate(y ** R(1, 3), (y, f3.subs(x, a3), f3.subs(x, b3)))
V.ok(sp.integrate(fC, (x, 1, e)) + AR == 2 * e == e * fC.subs(x, e) - 1 * fC.subs(x, 1)
     and sp.integrate(f3, (x, a3, b3)) + inv3 == b3 * f3.subs(x, b3) - a3 * f3.subs(x, a3) == 15,
     "combinada (3), comprobación: ∫₁ᵉ f + ∫₀² f⁻¹ = e·2 − 1·0 = 2e con f = 2 ln x, y la misma identidad con f = x³ entre 1 y 2 (15/4 + 45/4 = 15 = 2·8 − 1·1)",
     en=[(CBN, r"Comprobación: \M{\int_1^e 2\ln x\,dx + \int_0^2 e^{y/2}\,dy"), (CBN, r"En general, si $f$ es estrictamente creciente y continua")])
V.ok(sp.exp(1) - 1 != AR
     and sp.diff(sp.exp(y / 2), y) == sp.exp(y / 2) / 2 and (sp.exp(2 / R(2)) - sp.exp(0)) == e - 1,
     "combinada, «Si se obtuvo A_R = e − 1»: con e^{y/2} como su propia primitiva saldría e − 1, pero (e^{y/2})′ = e^{y/2}/2 y el área es 2e − 2")
V.ok(2 * e - 2 != AT and AT + (2 * e - 2) == 2 * e and AT < 2 * e - 2,
     "combinada, «Si se obtuvo A_T = 2e − 2»: ese es el área de R, y R + T = 2e; A_T = 2")

# =============================================================================================
# 5. Citas a otros oficiales (solo la idea, nunca la respuesta)
# =============================================================================================
fila = {r["id"]: r for r in leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2017-2: recta perpendicular a la tangente en un punto de la parábola y región entre ambas
a_, b_ = V.simbolos("a_ b_")
a17 = sp.solve(sp.Eq((a_ + b_) * 2 * b_, -1), a_)[0]
V.ok("perpendicular to the tangent" in fila["B2017-2"]["enunciado"] and "area of the region bounded by" in fila["B2017-2"]["enunciado"]
     and sp.simplify(a17 + b_ + 1 / (2 * b_)) == 0 and r"-b - \dfrac{1}{2b}" in fila["B2017-2"]["respuesta_oficial"],
     "cita B2017-2: la recta es perpendicular a la tangente en (b, b²) y limita una región con la parábola (clave oficial ② a = −b − 1/(2b))")
# B2012-2: tangente en un punto de abscisa variable; triángulo con los ejes
a2, = V.simbolos("a2")
tang12 = tangente(sp.exp(-x), a2)
corte_x = sp.solve(sp.Eq(tang12, 0), x)[0]
corte_y = tang12.subs(x, 0)
S12 = sp.simplify(R(1, 2) * corte_x * corte_y)
V.ok("tangent line to" in fila["B2012-2"]["enunciado"] and "area of the triangle" in fila["B2012-2"]["enunciado"] and "-axis and the" in fila["B2012-2"]["enunciado"]
     and sp.simplify(S12 - (a2 + 1)**2 * sp.exp(-a2) / 2) == 0 and r"\dfrac{1}{2}(a+1)^2 e^{-a}" in fila["B2012-2"]["respuesta_oficial"],
     "cita B2012-2: tangente en P(a, e^{−a}) y triángulo que forma con los ejes (clave oficial ½(a + 1)² e^{−a})")
# B2006-3: otra tangente que pasa por un punto de la curva; la condición se impone sobre el punto de contacto
p6, s6 = V.simbolos("p6 s6")
cond_s = sp.Eq(2 * p6**3, tangente(2 * x**3, s6).subs(x, p6))
sols_s = sp.solve(cond_s, s6)
V.ok("another tangent line" in fila["B2006-3"]["enunciado"] and "passing through" in fila["B2006-3"]["enunciado"]
     and sorted(sols_s, key=str) == sorted([p6, -p6 / 2], key=str)
     and sp.simplify(sp.diff(2 * x**3, x).subs(x, -p6 / 2) - R(3, 2) * p6**2) == 0
     and r"\dfrac{3}{2}p^2" in fila["B2006-3"]["respuesta_oficial"],
     "cita B2006-3: la tangente que pasa por P(p, 2p³) se halla imponiendo esa condición sobre el punto de contacto s (s = p o −p/2; clave oficial 3p²/2)")
# B2025-2 (1): tangente a una curva logarítmica y área limitada por tangente y parábola
f25 = sp.log(2 * x) + R(5, 2)
l25 = tangente(f25, R(1, 2))
V.ok("tangent" in fila["B2025-2"]["enunciado"] and "log(2x)" in fila["B2025-2"]["enunciado"]
     and "area of the region bounded by" in fila["B2025-2"]["enunciado"]
     and sp.expand(l25 - (2 * x + R(3, 2))) == 0 and r"\dfrac{3}{2}" in fila["B2025-2"]["respuesta_oficial"],
     "cita B2025-2: tangente a la curva logarítmica y área que limita con una parábola (clave oficial: tangente y = 2x + 3/2)")
# Las herramientas citadas existen y B2010-7 está en el sub-tema CAL.AREA
V.ok(fila["B2010-7"]["subtema_cod"] == "CAL.AREA" and fila["B2017-2"]["subtema_cod"] == "CAL.AREA",
     "B2010-7 pertenece a CAL.AREA, cuya herramienta (con las franjas y la partición) se cita")

# Los \Valor impresos en respuestas.tex coinciden con lo calculado
resp = (CARPETA / "respuestas.tex").read_text(encoding="utf-8")
bloques = [b.split(r"\end{SolucionPractica}")[0] for b in re.split(r"\\begin\{SolucionPractica\}", resp)[1:]]
valor_re = re.compile(r"\\Valor\{([^}]*)\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}")
valores = [valor_re.findall(b) for b in bloques]
Sg = sp.expand(S_g)
G_g, I_g = Sg.coeff(sp.exp(2)), Sg.coeff(sp.exp(-2))
H_g = sp.simplify(Sg - G_g * sp.exp(2) - I_g * sp.exp(-2))
V.ok([n for n, _ in valores[0]] == list("ABCDEFGHI")
     and [sp.sympify(v.replace("$", "")) for _, v in valores[0]] == [A_g, B_g, C_g, D_g, E_g, F_g, G_g, H_g, I_g],
     r"respuestas.tex, gemela: los \Valor A-I impresos (2, 2, 2, 2, 2, 4, 2, 2, 16) coinciden con lo calculado")


def leer(v):
    """Valor numérico de una casilla en LaTeX sencillo (e, fracciones y potencias)."""
    v = v.replace("$", "").replace(r"\dfrac", r"\frac")
    v = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", v).replace("^", "**")
    return float(sp.N(sp.sympify(v, locals={"e": sp.E})))


V.ok([n for n, _ in valores[2]] == list("12345")
     and all(abs(leer(v) - float(w)) < 1e-12 for (_, v), w in zip(valores[2], [1, e, e, e + 1 / e, S_x])),
     r"respuestas.tex, transferencia: los \Valor 1-5 impresos (1, e, e, e + 1/e, e^3/2 + e - 1) coinciden con lo calculado")
V.ok(len(valores[1]) == 0 and "S = \\dfrac{e}{2} - 1" in bloques[1] and "\\ell\\colon\\ y = \\dfrac{x}{e}" in bloques[1],
     "respuestas.tex, variación: la respuesta impresa es ℓ: y = x/e y S = e/2 − 1")

# Ninguna práctica da la respuesta de un oficial: se compara cada conjunto de respuestas con las 125 claves oficiales
def limpia(c):
    return re.sub(r"\s+", "", c.replace(r"\dfrac", r"\frac"))


respuestas_practicas = {
    "98 a": ["2", "2", "2", "2", "2", "4", "2", "2", "16"],
    "98 b": [r"\frac{x}{e}", r"\frac{e}{2}-1"],
    "98 c": ["1", "e", "e", r"e+\frac{1}{e}", r"\frac{e^3}{2}+e-1"],
    "98 d": [r"2e-2", "2", "2"],
}
claves_oficiales = {i: [limpia(c) for c in r["clave"].split(" | ")] for i, r in fila.items()}
V.ok(not any([limpia(c) for c in rp] == ko for rp in respuestas_practicas.values() for ko in claves_oficiales.values()),
     "ninguna de las cuatro prácticas tiene el mismo conjunto de respuestas que alguna de las 125 claves oficiales "
     "(en particular, no 1, 2, 2, 2, 2, 2, 4 de este problema)")
V.ok(len(valores[3]) == 0 and all(k in bloques[3] for k in (r"$x = e^{y/2}$ y el área de $R$ es $2e - 2$", r"El área de $T$ es $2$", r"\int_1^e 2\ln x\,dx = 2$"))
     and len(re.findall(r"\\Pista\{", bloques[3])) == 3 and AR == 2 * e - 2 and AT == 2,
     "respuestas.tex, combinada: tres pistas y la respuesta impresa (x = e^{y/2} y A_R = 2e − 2; A_T = 2; ∫₁ᵉ 2 ln x dx = 2) coincide con lo calculado")

V.fin()
