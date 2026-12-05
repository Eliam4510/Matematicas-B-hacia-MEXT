"""Verificación de la Herramienta «Estudio de una cúbica: signo y crecimiento» (CAL.CUBICA).

Comprueba el análisis de signo de f'(x) = 3a(x - alpha)(x - beta), el conteo de soluciones de
f(x) = k, la caracterización de raíz doble mediante f(r) = f'(r) = 0 (con q(x) = a(x - s)), el otro
punto crítico (r + 2s)/3, la relación de Vieta 2r + s = -b/a, la comprobación d = -a r² s, las
citas a otros oficiales (contra su clave) y la figura lateral.

Uso:  python contenido/herramientas/CAL.CUBICA/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import comun  # noqa: E402
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, b, c, d, r, s, u, v, al, be = V.simbolos("x a b c d r s u v alpha beta")
R = sp.Rational

# 1. Signo de f'(x) = 3a(x - al)(x - be) con a > 0, al < be (prueba con a=1, al=-1, be=2)
fp_ej = 3 * (x + 1) * (x - 2)
V.ok(all(fp_ej.subs(x, xv) > 0 for xv in [-3, -2, 3, 5])
     and all(fp_ej.subs(x, xv) < 0 for xv in [0, 1]),
     "f'(x) = 3a(x − α)(x − β) (a > 0, α < β): positiva en (−∞, α) ∪ (β, ∞), negativa en (α, β)",
     en=("herramienta", "En $f'(x) = 3a(x - \\alpha)(x - \\beta)$"))
V.exento("herramienta", "Por el teorema del valor medio", "consecuencia directa del TVM (CAL.TVM)")

# 2. Raíz doble: directo y recíproco
g = a * (x - r)**2 * (x - s)
gp = sp.factor(sp.diff(g, x))
V.ok(g.subs(x, r) == 0 and sp.simplify(gp - a * (x - r) * (3 * x - r - 2 * s)) == 0 and gp.subs(x, r) == 0,
     "g(x) = a(x − r)²(x − s) cumple g(r) = 0, g'(x) = a(x − r)(3x − r − 2s) y g'(r) = 0",
     en=("herramienta", "Si $g(x) = a(x - r)^2(x - s)$"))
q = sp.Function("q")
f_div = (x - r)**2 * q(x) + u * (x - r) + v
df_div = sp.diff(f_div, x)
V.ok(sp.simplify(f_div.subs(x, r) - v) == 0 and sp.simplify(df_div.subs(x, r) - u) == 0,
     "recíproco: en f(x) = (x − r)²q(x) + u(x − r) + v, f(r) = v y f'(r) = u ⇒ f(r) = f'(r) = 0 fuerza u = v = 0",
     en=("herramienta", "Recíprocamente, dividiendo $f$ por $(x - r)^2$"))
V.ok(all(((x - r)**2).subs({x: xv, r: 1}) > 0 for xv in [-2, 0, 2, 5])
     and sp.simplify(sp.Poly(sp.expand(g), x).all_coeffs()[1] + a * (2 * r + s)) == 0,
     "para a > 0 y x ≠ r, a(x − r)² > 0 (signo = signo de x − s); además −b/a = 2r + s (Vieta)",
     en=("herramienta", "En $g(x) = a(x - r)^2(x - s)$ con $a > 0$"))

# 1b. Conteo de soluciones de f(x) = k (a > 0): tres si f(be) < k < f(al); dos si k es un extremo; una si no
def n_reales(poly):
    return len(set(sp.real_roots(sp.Poly(poly, x))))


cuenta_ok = True
for (A_, al_, be_, d_) in [(1, -1, 2, 0), (R(1, 3), 1, 3, R(-4, 3)), (2, 0, 3, 5), (1, -2, -1, 1)]:
    h_ = A_ * x**3 + sp.Rational(-3, 2) * A_ * (al_ + be_) * x**2 + 3 * A_ * al_ * be_ * x + d_   # f' = 3A(x-al)(x-be)
    cuenta_ok &= sp.expand(sp.diff(h_, x) - 3 * A_ * (x - al_) * (x - be_)) == 0
    fa_, fb_ = h_.subs(x, al_), h_.subs(x, be_)
    cuenta_ok &= fa_ > fb_
    for k_ in [fb_ - 1, fb_, (fa_ + fb_) / 2, fa_, fa_ + 1]:
        esperado = 3 if fb_ < k_ < fa_ else (2 if k_ in (fa_, fb_) else 1)
        cuenta_ok &= n_reales(h_ - k_) == esperado
V.ok(cuenta_ok,
     "conteo: f(x) = k tiene 3 soluciones si f(β) < k < f(α), 2 si k = f(α) o f(β) y 1 en los demás casos (4 cúbicas, 5 valores de k)",
     en=[("herramienta", "En cada uno de los tres tramos $f$ es continua"),
         ("herramienta", "Si $f(\\beta) < k < f(\\alpha)$, $k$ está en las tres imágenes")])
# imágenes de los tres tramos de la cúbica de la figura (f = (1/2)(x-1)^2(x+2) con a > 0)
fq = R(1, 2) * (x - 1)**2 * (x + 2)
V.ok(fq.subs(x, -1) == 2 and fq.subs(x, 1) == 0 and sp.limit(fq, x, -sp.oo) == -sp.oo and sp.limit(fq, x, sp.oo) == sp.oo,
     "tramos: imágenes (−∞, f(α)], [f(β), f(α)], [f(β), ∞) con f(α) = 2 y f(β) = 0 en la cúbica de la figura")

# 2b. Cierre del recíproco: f = (x - r)^2 q con q de grado 1 y coeficiente principal a  ⇒ q = a(x - s)
qq = sp.Poly((x - r)**2 * (a * x - a * s), x)
V.ok(qq.degree() == 3 and qq.LC() == a and sp.expand(qq.as_expr() - g) == 0,
     "f = (x − r)²q con q lineal de coeficiente principal a: q(x) = a(x − s) y f = a(x − r)²(x − s)",
     en=("herramienta", "Entonces $f(x) = (x - r)^2 q(x)$"))

# 2c. Otro punto crítico (r + 2s)/3 y máximo/mínimo local según r < s o r > s (a > 0)
crit = sp.solve(sp.Eq(gp, 0), x)
V.ok(set(crit) == {r, (r + 2 * s) / 3}
     and sp.simplify((r + 2 * s) / 3 - r - 2 * (s - r) / 3) == 0
     and all(((rv + 2 * sv) / 3 > rv) == (rv < sv) and ((rv + 2 * sv) / 3 < rv) == (rv > sv)
             for rv, sv in [(1, 4), (3, -1), (R(1, 2), 2), (-2, -5)])
     and (g.subs({a: 1, r: 1, s: 4}).diff(x, 2).subs(x, 1) < 0)    # r < s: máximo local en r
     and (g.subs({a: 1, r: 4, s: 1}).diff(x, 2).subs(x, 4) > 0),   # r > s: mínimo local en r
     "g'(x) = 0 en r y en (r + 2s)/3, mayor que r si r < s y menor si r > s; r es máximo local si r < s y mínimo si r > s",
     en=("herramienta", "Por último, $g'(x) = 0$ en $r$"))

# 2d. Comprobación con el término independiente y resto de la división por (x - r)^2
V.ok(sp.expand(g.subs(x, 0) + a * r**2 * s) == 0 and R(1, 3) * 1 * 4 == R(4, 3),
     "término independiente: d = g(0) = −a r² s (en B2023-2: −(1/3)·1²·4 = −4/3)")
fgen = a * x**3 + b * x**2 + c * x + d
resto = sp.rem(fgen, (x - r)**2, x)
V.ok(sp.simplify(resto - (sp.diff(fgen, x).subs(x, r) * (x - r) + fgen.subs(x, r))) == 0,
     "resto de dividir f entre (x − r)²: f'(r)(x − r) + f(r)")

# 2e. Citas a otros oficiales, contra su clave oficial
datos = {fila["id"]: fila for fila in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
P = sp.Symbol("P")
# B2018-1-3: x^4 + a x^3 + a x^2 + b x - 6 divisible por (x-1)^2 ⇔ P(1) = P'(1) = 0
pa, pb = sp.symbols("pa pb")
P4 = x**4 + pa * x**3 + pa * x**2 + pb * x - 6
sol_p = sp.solve([P4.subs(x, 1), sp.diff(P4, x).subs(x, 1)], [pa, pb])
V.ok(sol_p == {pa: -3, pb: 11} and datos["B2018-1-3"]["clave"].replace(" ", "") == "-3|11",
     "cita B2018-1-3: P(1) = P'(1) = 0 da a = −3, b = 11 (clave oficial)")
# B2015-3: tangente al eje en x = 3 ⇔ f(3) = f'(3) = 0 ⇒ a = −3, b = 18; tercera raíz −2 por Vieta
f15 = x**3 - 4 * x**2 + pa * x + pb
sol15 = sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [pa, pb])
V.ok(sol15 == {pa: -3, pb: 18} and sp.factor(f15.subs(sol15)) == (x - 3)**2 * (x + 2)
     and datos["B2015-3"]["clave"].replace(" ", "").startswith("-3|18|-2or3"),
     "cita B2015-3: f(3) = f'(3) = 0 da a = −3, b = 18 y f = (x − 3)²(x + 2) (clave oficial)")
# B2020-1-4: restos x+1 (mod (x-1)^2) y 2x+3 (mod x^2) = valores y derivadas f(1)=2, f(0)=3, f'(0)=2
p20, q20, t20 = sp.symbols("p20 q20 t20")
R20 = p20 * x**2 + q20 * x + t20                      # resto de dividir f entre x²(x − 1)
sol20 = sp.solve([R20.subs(x, 0) - 3, sp.diff(R20, x).subs(x, 0) - 2, R20.subs(x, 1) - 2], [p20, q20, t20])
V.ok(sol20 == {p20: -3, q20: 2, t20: 3}
     and sp.expand(sp.rem(x**3 + 5 * x - 7, (x - 1)**2, x) - (sp.diff(x**3 + 5 * x - 7, x).subs(x, 1) * (x - 1) + (x**3 + 5 * x - 7).subs(x, 1))) == 0
     and datos["B2020-1-4"]["clave"].replace(" ", "") == "-3|2|3",
     "cita B2020-1-4: restos x + 1 (mod (x − 1)²: f(1) = 2) y 2x + 3 (mod x²: f(0) = 3, f'(0) = 2) dan −3x² + 2x + 3 (clave oficial)")
# B2014-3: y = X³ − 9X² + 15X; máximo local 7 en X = 1 que se repite en X = 7; mínimo local −25 en X = 5
y14 = x**3 - 9 * x**2 + 15 * x
V.ok(sp.expand(sp.diff(y14, x) - 3 * (x - 1) * (x - 5)) == 0 and y14.subs(x, 1) == 7 and y14.subs(x, 7) == 7
     and y14.subs(x, 5) == -25 and sp.factor(y14 - 7) == (x - 1)**2 * (x - 7)
     and datos["B2014-3"]["clave"].replace(" ", "").startswith("X^3-9X^2+15X|7|1|-25|5|7|0or"),
     "cita B2014-3: y = X³ − 9X² + 15X, y − 7 = (X − 1)²(X − 7): el valor 7 del máximo local se repite en X = 7 (clave oficial)")
# B2024-2: f_a = (x + 1)(x² + (2a − 1)x + 1): raíz entera −1 y discriminante (2a − 1)² − 4 del factor cuadrático
aa = sp.Symbol("aa")
fa24 = x**3 + 2 * aa * x**2 + 2 * aa * x + 1
V.ok(sp.expand(fa24 - (x + 1) * (x**2 + (2 * aa - 1) * x + 1)) == 0
     and sorted(sp.solve(sp.discriminant(x**2 + (2 * aa - 1) * x + 1, x), aa)) == [R(-1, 2), R(3, 2)]
     and sp.factor(fa24.subs(aa, R(3, 2))) == (x + 1)**3
     and sp.factor(fa24.subs(aa, R(-1, 2))) == (x - 1)**2 * (x + 1)
     and len(set(sp.real_roots(sp.Poly(fa24.subs(aa, 2), x)))) == 3
     and datos["B2024-2"]["clave"].replace(" ", "").startswith("-1|\\dfrac{3}{2}|-\\dfrac{1}{2}"),
     "cita B2024-2: f_a = (x + 1)(x² + (2a − 1)x + 1), raíz evidente −1; raíz múltiple solo para a = 3/2 (triple en −1) y a = −1/2 (doble en 1) (clave oficial)")

# 3. Figura lateral (figuras/herramienta.tex): g_fig(x) = (1/2)x^3 - (3/2)x + 1
g_fig = R(1, 2) * x**3 - R(3, 2) * x + 1
dg_fig = sp.factor(sp.diff(g_fig, x))
V.ok(sp.expand(g_fig - R(1, 2) * (x - 1)**2 * (x + 2)) == 0
     and sp.simplify(dg_fig - R(3, 2) * (x - 1) * (x + 1)) == 0
     and g_fig.subs(x, -1) == 2 and g_fig.subs(x, 1) == 0 and g_fig.subs(x, -2) == 0,
     "figura: g(x) = (1/2)(x − 1)²(x + 2), máximo local (−1, 2), mínimo local y raíz doble (1, 0), raíz (−2, 0)")
V.ok(all(dg_fig.subs(x, xv) > 0 for xv in [-2, 2]) and dg_fig.subs(x, 0) < 0,
     "figura: f' > 0 en (−∞, −1) y (1, ∞); f' < 0 en (−1, 1)")

V.fin()
