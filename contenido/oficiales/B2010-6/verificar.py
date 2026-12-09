"""Verificación de MEXT 2010 · Problema 6 (B2010-6).

Comprueba la solución completa (derivadas f'(alpha), f''(alpha), traslación x -> x+alpha e
y -> y+f(alpha), ejemplo ④ = (x-4)^3 - 4), la clave oficial A-I, la figura solucion.tex,
la discusión (Taylor cúbico y sus remisiones, simetría central, método directo), la trampa y las tres prácticas.

Uso:  python contenido/oficiales/B2010-6/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, u, v, X, Y, t, a, b, c, alpha = V.simbolos("x y u v X Y t a b c alpha")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f1 = x**3 + a * x**2 + b * x + c
df1 = sp.diff(f1, x)
d2f1 = sp.diff(f1, x, 2)
V.ok(sp.expand(df1 - (3 * x**2 + 2 * a * x + b)) == 0
     and sp.expand(df1.subs(x, alpha) - (3 * alpha**2 + 2 * a * alpha + b)) == 0,
     "derivada primera: f'(α) = 3α² + 2aα + b (A = 3, B = 2)")
V.ok(sp.expand(d2f1 - (6 * x + 2 * a)) == 0
     and sp.expand(d2f1.subs(x, alpha) - (6 * alpha + 2 * a)) == 0,
     "derivada segunda: f''(α) = 6α + 2a (C = 6, D = 2)")

# Traslación de (alpha, f(alpha)) al origen
V.ok(sp.solve([x - (u - alpha), y - (v - f1.subs(x, alpha))], [u, v])
     == {u: x + alpha, v: y + f1.subs(x, alpha)},
     "traslación: x = u - α, y = v - f(α) ⇔ u = x + α, v = y + f(α)",
     en=[("solucion", "Un punto $(u, v)$ de \\cnum{1} se desplaza"),
         ("solucion", "Despejando las coordenadas antiguas")])
tras = sp.expand(f1.subs(x, x + alpha) - f1.subs(x, alpha))
esperada = sp.expand(x**3 + (d2f1.subs(x, alpha) / 2) * x**2 + df1.subs(x, alpha) * x)
V.ok(tras == esperada and sp.expand(3 * alpha + a - d2f1.subs(x, alpha) / 2) == 0,
     "ecuación trasladada: y = x³ + (f''(α)/2)x² + f'(α)x (E = 2)",
     en=[("solucion", "\\Ini{y}{= f(x + \\alpha) - f(\\alpha)}"),
         ("solucion", "y = x^3 + \\dfrac{f''(\\alpha)}{2}\\,x^2 + f'(\\alpha)\\,x")])

# Ejemplo ④: f(x) = x^3 - 12x^2 + 48x - 68
f4 = x**3 - 12 * x**2 + 48 * x - 68
df4 = sp.diff(f4, x)
d2f4 = sp.diff(f4, x, 2)
r_f4 = sp.solve(df4, x)
r_d2f4 = sp.solve(d2f4, x)
V.ok(r_f4 == [4] and r_d2f4 == [4] and sp.expand(df4 - 3 * (x - 4)**2) == 0 and sp.expand(d2f4 - 6 * (x - 4)) == 0,
     "ejemplo ④: f'(x) = 3(x-4)² y f''(x) = 6(x-4), ambas nulas solo en x = 4 (F = 4, G = 4)",
     en=[("solucion", "\\Sig{= 3(x - 4)^2}"),
         ("solucion", "\\M{f''(x) = 6x - 24 = 6(x - 4)}")])
V.confirmar("solucion", "alpha", r_f4[0])
val_f4 = f4.subs(x, 4)
V.confirmar("solucion", "beta", val_f4)
V.ok(val_f4 == -4 and sp.expand(f4.subs(x, x + 4) - val_f4 - x**3) == 0
     and sp.expand((x - 4)**3 - 4 - f4) == 0,
     "ejemplo ④: f(4) = -4, trasladada y = x³ y forma centrada (x-4)³ - 4 (H = 4, I = -4)",
     en=("solucion", "Trasladando $(4, -4)$ al origen"))

# Clave oficial A-I
clave_oficial = [3, 2, 6, 2, 2, 4, 4, 4, -4]
V.clave(clave_oficial)

# Figura de la solución (figuras/solucion.tex)
V.ok(sp.expand(f4 - ((x - 4)**3 - 4)) == 0 and f4.subs(x, 4) == -4
     and sp.discriminant(sp.expand(x**3 - f4), x) < 0,
     "figura solucion: f(x) = (x-4)³ - 4 con inflexión (4, -4); y = x³ nunca corta a ④ (discriminante < 0)")
V.ok(all(-13.5 < float(f4.subs(x, z)) < 10.5 for z in (1.9, 4, 6.4))
     and all(-13.5 < float(z**3) < 10.5 for z in (-2.35, 0, 2.15)),
     "figura solucion: ambas curvas y los puntos (4, -4) y (0, 0) caben en [-2.6, 6.5] × [-13.5, 10.5]")

# =============================================================================================
# 2. Discusión y Trampa (solucion.tex)
# =============================================================================================
d3f1 = sp.diff(f1, x, 3)
taylor = f1.subs(x, alpha) + df1.subs(x, alpha) * (x - alpha) + d2f1.subs(x, alpha) / 2 * (x - alpha)**2 + d3f1 / 6 * (x - alpha)**3
V.ok(d3f1 == 6 and sp.expand(taylor - f1) == 0,
     "discusión: desarrollo de Taylor de grado 3 exacto para f(x)")
V.ok(sp.solve(d2f1.subs(x, alpha), alpha) == [-a / 3]
     and sp.simplify(df1.subs(x, -a / 3) - (b - a**2 / 3)) == 0
     and 48 - (-12)**2 / 3 == 0,
     "discusión: inflexión α = -a/3, pendiente p = b - a²/3; en ④ p = 48 - 144/3 = 0")
# Trampa: E = 1 por no dividir f''(α) entre 2!; la comprobación con f(x) = x³
f_cub = x**3
V.ok(sp.expand(f_cub.subs(x, x + alpha) - f_cub.subs(x, alpha) - (x**3 + 3 * alpha * x**2 + 3 * alpha**2 * x)) == 0
     and sp.diff(f_cub, x, 2).subs(x, alpha) == 6 * alpha
     and sp.simplify(3 * alpha - sp.diff(f_cub, x, 2).subs(x, alpha) / sp.factorial(2)) == 0
     and sp.factorial(2) == 2 and sp.factorial(1) == 1 and sp.factorial(3) == 6
     and sp.expand(tras.coeff(x, 2) - d2f1.subs(x, alpha) / sp.factorial(2)) == 0
     and sp.expand(tras.coeff(x, 2) - d2f1.subs(x, alpha)) != 0
     and sp.expand(tras.coeff(x, 1) - df1.subs(x, alpha) / sp.factorial(1)) == 0,
     "trampa: el coeficiente de x² es f''(α)/2! (no f''(α) ni f''(α)/3!); con f(x) = x³, 3α = 6α/2, luego E = 2")
V.ok(val_f4 == 64 - 192 + 192 - 68 == -4,
     "trampa (comprobación): f(4) = 64 - 192 + 192 - 68 = -4 (H = 4, I = -4)")
V.ok(sp.expand((x - 4)**3 - 4 - f4) == 0 and df4.subs(x, 4) == 0 and d2f4.subs(x, 4) == 0,
     "método directo: x³ - 12x² + 48x - 68 = (x - 4)³ - 4",
     en=("solucion", "De $f(x) = (x - 4)^3 - 4$ se lee al instante"))

# Remisiones de la Discusión: cada una se comprueba contra su clave oficial
import comun  # noqa: E402
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
ck = lambda i: [q.strip() for q in probs[i]["clave"].split("|")]
cc = lambda i: probs[i]["clave"].replace(" ", "")
ea, eb, r_ = V.simbolos("ea eb r_")
# «tangente al eje x en x = r» ⇔ f(r) = f'(r) = 0 (coeficientes de orden 0 y 1 del desarrollo en r)
cola = sp.expand(f1 - f1.subs(x, r_) - df1.subs(x, r_) * (x - r_))
V.ok(sp.rem(cola, (x - r_)**2, x) == 0
     and sp.expand(sp.rem(f1, (x - r_)**2, x) - (f1.subs(x, r_) + df1.subs(x, r_) * (x - r_))) == 0,
     "discusión: f(x) = f(r) + f'(r)(x - r) + (x - r)²·Q(x), luego (x - r)² | f ⇔ f(r) = f'(r) = 0")
f15 = x**3 - 4 * x**2 + ea * x + eb
s15 = sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [ea, eb], dict=True)
f15s = f15.subs(s15[0]) if len(s15) == 1 else None
V.ok(s15 == [{ea: -3, eb: 18}] and sp.factor(f15s) == (x - 3)**2 * (x + 2)
     and ck("B2015-3")[:3] == ["-3", "18", "-2 or 3"],
     "cita B2015-3: tangente al eje x en x = 3 ⇔ f(3) = f'(3) = 0 da a = -3, b = 18 y f = (x - 3)²(x + 2) (clave oficial)")
# forma vértice como desarrollo de grado 2 en h con f'(h) = 0: f(x) = f(h) + f''(h)/2 (x - h)²
q10 = 3 * x**2 - 12 * x + 5
h10 = sp.solve(sp.diff(q10, x), x)
V.ok(q10.subs(x, -2) == 41 and q10.subs(x, 5) == 20 and h10 == [2]
     and sp.expand(q10 - (q10.subs(x, 2) + sp.diff(q10, x, 2).subs(x, 2) / 2 * (x - 2)**2)) == 0
     and q10.subs(x, 2) == -7 and ck("B2010-1") == ["3", "12", "5", "-7"],
     "cita B2010-1: 3x² - 12x + 5 = f(2) + f''(2)/2 (x - 2)² = -7 + 3(x - 2)² (clave oficial)")
# parábola: la ecuación se sustituye con signo contrario y el foco se mueve con el vector (-1, 1)
fx, fy, dd = V.simbolos("fx fy dd")
def foco(curva):
    """Foco (fx, fy) y directriz y = dd por definición: d(P, F)² = d(P, directriz)² para todo P de la curva."""
    resto = sp.Poly(sp.expand((x - fx)**2 + (curva - fy)**2 - (curva - dd)**2), x)
    sol = sp.solve(resto.coeffs(), [fx, fy, dd], dict=True)
    return [(s_[fx], s_[fy]) for s_ in sol]
par = x**2 / 4                                   # 4y = x²
par_t = sp.solve(sp.Eq(4 * (y - 1), (x + 1)**2), y)[0]   # x → x + 1, y → y - 1 (signo contrario al vector (-1, 1))
F0, F1 = foco(par), foco(par_t)
V.ok(F0 == [(0, 1)] and F1 == [(-1, 2)] and (F0[0][0] - 1, F0[0][1] + 1) == F1[0]
     and cc("B2025-1-3") == "(-1,2)",
     "cita B2025-1-3: foco de 4y = x² en (0, 1); la trasladada 4(y - 1) = (x + 1)² tiene foco (-1, 2) = (0, 1) + (-1, 1) (clave oficial)")

# =============================================================================================
# 3. Prácticas (practica.tex) y soluciones (respuestas.tex)
# =============================================================================================
# 3.1 Gemela: f(x) = 2x^3 + ax^2 + bx + c y concreto 2x^3 + 18x^2 + 54x + 59
fg_gen = 2 * x**3 + a * x**2 + b * x + c
dfg_gen = sp.diff(fg_gen, x)
d2fg_gen = sp.diff(fg_gen, x, 2)
V.ok(sp.expand(dfg_gen.subs(x, alpha) - (6 * alpha**2 + 2 * a * alpha + b)) == 0
     and sp.expand(d2fg_gen.subs(x, alpha) - (12 * alpha + 2 * a)) == 0
     and sp.expand(fg_gen.subs(x, x + alpha) - fg_gen.subs(x, alpha)
                   - (2 * x**3 + d2fg_gen.subs(x, alpha) / 2 * x**2 + dfg_gen.subs(x, alpha) * x)) == 0,
     "gemela general: A = 6, B = 12, C = 2 (divisor 2! independiente del coeficiente principal)",
     en=[("respuestas", "$f'(x) = 6x^2 + 2ax + b \\implies f'(\\alpha) = 6\\alpha^2 + 2a\\alpha + b$"),
         ("respuestas", "$f''(x) = 12x + 2a \\implies f''(\\alpha) = 12\\alpha + 2a$"),
         ("respuestas", "\\Ini{y}{= f(x + \\alpha) - f(\\alpha)}")])
fg_num = 2 * x**3 + 18 * x**2 + 54 * x + 59
V.ok(sp.solve(sp.diff(fg_num, x), x) == [-3] and sp.solve(sp.diff(fg_num, x, 2), x) == [-3]
     and fg_num.subs(x, -3) == 5 and sp.expand(2 * (x + 3)**3 + 5 - fg_num) == 0,
     "gemela concreto: f'(-3) = f''(-3) = 0, f(-3) = 5, 2(x+3)³ + 5 (D = -3, E = -3, F = 5)",
     en=[("respuestas", "En $f(x) = 2x^3 + 18x^2 + 54x + 59$"),
         ("respuestas", "$f''(x) = 12x + 36 = 12(x + 3)$"),
         ("respuestas", "Comprobación: $2(x + 3)^3 + 5")])
V.ok([6, 12, 2, -3, -3, 5] != clave_oficial[:6], "gemela: respuestas distintas del oficial")

# 3.2 Variación: f(x) = x^3 - 6x^2 + 9x + 5
fv = x**3 - 6 * x**2 + 9 * x + 5
dfv = sp.diff(fv, x)
d2fv = sp.diff(fv, x, 2)
V.ok(sp.solve(d2fv, x) == [2] and fv.subs(x, 2) == 7 and dfv.subs(x, 2) == -3,
     "variación (1): inflexión (2, 7) y f'(2) = -3",
     en=("respuestas", "(1) $f'(x) = 3x^2 - 12x + 9$, $f''(x) = 6x - 12 = 0 \\iff \\alpha = 2$"))
V.confirmar("respuestas", "alpha", 2)
V.confirmar("respuestas", "beta", 7)
V.confirmar("respuestas", "p", -3)
Yv = sp.expand(fv.subs(x, X + 2) - 7)
dYv = sp.diff(Yv, X)
V.ok(Yv == X**3 - 3 * X and sp.expand(dYv - 3 * (X + 1) * (X - 1)) == 0
     and dYv.subs(X, -2) > 0 and dYv.subs(X, 0) < 0 and dYv.subs(X, 2) > 0,
     "variación (1)-(2): Y = X³ - 3X, extremos en X = -1 (máx) y X = 1 (mín)",
     en=[("respuestas", "Al trasladar $(2, 7)$ al origen"),
         ("respuestas", "(2) En $Y(X) = X^3 - 3X$"),
         ("respuestas", "Signo de $Y'$: $+$ en $(-\\infty, -1)$")])
V.ok(Yv.subs(X, -1) == 2 and fv.subs(x, 1) == 9 and Yv.subs(X, 1) == -2 and fv.subs(x, 3) == 5
     and R(9 + 5, 2) == 7 and R(1 + 3, 2) == 2,
     "variación (2): máx local 9 en x = 1, mín local 5 en x = 3, media 7 = f(2)",
     en=[("respuestas", "Máximo en $X = -1$: $Y(-1) = 2$"),
         ("respuestas", "Mínimo en $X = 1$: $Y(1) = -2$")])

# 3.3 Transferencia: f(x) = x^3 - 9x^2 + 24x - 10, S = f(1)+f(2)+f(3)+f(4)+f(5)
ft = x**3 - 9 * x**2 + 24 * x - 10
dft = sp.diff(ft, x)
d2ft = sp.diff(ft, x, 2)
V.ok(sp.solve(d2ft, x) == [3] and ft.subs(x, 3) == 8 and dft.subs(x, 3) == -3,
     "transferencia (1): centro de simetría (3, 8) y f'(3) = -3",
     en=("respuestas", "(1) $f'(x) = 3x^2 - 18x + 24$, $f''(x) = 6x - 18 = 0 \\iff \\alpha = 3$"))
V.confirmar("respuestas", "alpha", 3)
V.confirmar("respuestas", "beta", 8)
V.ok(sp.expand(ft.subs(x, 3 + t) - 8 - (t**3 - 3 * t)) == 0
     and sp.expand(ft.subs(x, 3 + t) + ft.subs(x, 3 - t)) == 16,
     "transferencia (1): f(3+t) - 8 = t³ - 3t y f(3+t) + f(3-t) = 16 = 2β",
     en=[("respuestas", "\\M{f(3 + t) - 8 = t^3 - 3t}"),
         ("respuestas", "\\Ini{f(3 + t) + f(3 - t)}"),
         ("respuestas", "\\Sig{= 16 = 2\\beta}")])
S_val = sum(ft.subs(x, k) for k in range(-1, 8))
V.confirmar("respuestas", "S", S_val)
V.ok([ft.subs(x, k) for k in range(-1, 8)] == [-44, -10, 6, 10, 8, 6, 10, 26, 60] and S_val == 72
     and 4 * 16 + 8 == 72 and 4 * 16 == 64 and 72 not in clave_oficial,
     "transferencia (2): S = 4·16 + 8 = 72 con nueve términos, simétricos respecto de 3 (distinto de la clave del oficial)",
     en=[("respuestas", "\\Ini{S}{= \\sum_{s=1}^{4}\\bigl(f(3 - s) + f(3 + s)\\bigr) + f(3)}"),
         ("respuestas", "\\Sig{= 4 \\cdot 16 + 8 = 72}"),
         ("respuestas", "Comprobación: $-44 - 10 + 6 + 10 + 8 + 6 + 10 + 26 + 60 = 72$"),
         ("respuestas", "(2) Agrupamos alrededor de $3$")])
V.ok(all(sp.expand(ft.subs(x, 3 - s_) + ft.subs(x, 3 + s_)) == 16 for s_ in (1, 2, 3, 4)),
     "transferencia (2): los cuatro pares f(3 - s) + f(3 + s), s = 1, ..., 4, valen 2β = 16")

# 3.4 Combinada (CAL.INFLEX + ALG.VIETA3): x³ - 12x² + 36x + k con tres raíces reales en progresión aritmética
f10_ = x**3 - 12 * x**2 + 48 * x - 68  # cúbica ④ del oficial
k, m, r, d, Xc = V.simbolos("k m r d Xc")
fc = x**3 - 12 * x**2 + 36 * x + k
# Vieta: la suma de las raíces es 12 y la raíz media es 4
prod_c = sp.expand((x - (r - d)) * (x - r) * (x - (r + d)))
V.ok(sp.expand((r - d) + r + (r + d) - 3 * r) == 0 and sp.expand(prod_c.coeff(x, 2) + 3 * r) == 0
     and sp.solve(sp.Eq(3 * r, 12), r) == [4] and -sp.Poly(fc, x).coeff_monomial(x**2) == 12,
     "combinada (1): con raíces r - d, r, r + d, el coeficiente de x² es -3r = -12 (suma 12) y r = 4",
     en=[("respuestas:combinada", "(1) Sean $r - d$, $r$ y $r + d$ las raíces"),
         ("respuestas:combinada", "De $3r = 12$ resulta $r = 4$"),
         ("respuestas:combinada", "\\Sig{= 12}")])
V.ok(sp.solve(fc.subs(x, 4), k) == [-16] and sp.expand(fc.subs(x, 4)) == 16 + k,
     "combinada (1): f(4) = 16 + k = 0 da k = -16 (la raíz media anula f)",
     en=[("respuestas:combinada", "Como $4$ es raíz, $f(4) ="),
         ("respuestas:combinada", "\\M{k = -16}")])
V.ok(sp.solve(sp.diff(fc, x, 2), x) == [4] and sp.diff(fc, x).subs(x, 4) == -12 and sp.diff(fc, x).subs(x, 4) == 3 * 16 - 24 * 4 + 36,
     "combinada (1): f'' = 6x - 24 se anula en x = 4 (la raíz media) y f'(4) = 48 - 96 + 36 = -12",
     en=[("respuestas:combinada", "$f''(x) = 6x - 24 = 0 \\iff x = 4$"),
         ("respuestas:combinada", "$f'(x) = 3x^2 - 24x + 36$, luego $f'(4) = 48 - 96 + 36 = -12$")])
fk = fc.subs(k, -16)
V.ok(sp.expand(fk.subs(x, 4 + Xc) - (Xc**3 - 12 * Xc)) == 0 and sp.expand(Xc**3 - 12 * Xc - Xc * (Xc**2 - 12)) == 0
     and sp.expand(fk.subs(x, 4 + Xc) - (Xc**3 + sp.diff(fk, x).subs(x, 4) * Xc + fk.subs(x, 4))) == 0,
     "combinada (1): f(4 + X) = X³ + f'(4)X + f(4) = X³ - 12X = X(X² - 12) con k = -16",
     en=("respuestas:combinada", "Al trasladar $(4, 0)$ al origen"))
V.ok(sorted(sp.solve(Xc * (Xc**2 - 12), Xc)) == [-2 * sp.sqrt(3), 0, 2 * sp.sqrt(3)] and sp.sqrt(12) == 2 * sp.sqrt(3),
     "combinada (1): X(X² - 12) = 0 ⇔ X = 0 o X = ±2√3",
     en=("respuestas:combinada", "$X(X^2 - 12) = 0 \\iff X = 0$ o $X = \\pm 2\\sqrt{3}$"))
raices_c = sorted(sp.solve(fk, x))
V.ok(raices_c == [4 - 2 * sp.sqrt(3), 4, 4 + 2 * sp.sqrt(3)] and all(sp.im(rr) == 0 for rr in raices_c)
     and sp.simplify(raices_c[2] - raices_c[1] - (raices_c[1] - raices_c[0])) == 0
     and abs(float(raices_c[0]) - 0.54) < 0.005 and abs(float(raices_c[2]) - 7.46) < 0.005
     and sp.simplify(raices_c[1] - raices_c[0] - 2 * sp.sqrt(3)) == 0,
     "combinada (1): raíces 4 - 2√3 ≈ 0.54, 4 y 4 + 2√3 ≈ 7.46, reales distintas y en progresión aritmética de diferencia 2√3",
     en=("respuestas:combinada", "Raíces: $4 - 2\\sqrt{3} \\approx 0.54$"))
V.ok(sp.expand((x - 4) * (x**2 - 8 * x + 4) - fk) == 0 and sorted(sp.solve(x**2 - 8 * x + 4, x)) == [4 - 2 * sp.sqrt(3), 4 + 2 * sp.sqrt(3)],
     "combinada (1): f = (x - 4)(x² - 8x + 4) con k = -16, y las raíces de x² - 8x + 4 son 4 ± 2√3",
     en=("respuestas:combinada", "Comprobación: \\M{(x - 4)(x^2 - 8x + 4)"))


# Unicidad de (1): entre k enteros de -150 a 150, solo k = -16 da tres raíces reales distintas en progresión aritmética
def _prog_aritmetica(kk):
    rr = sorted(set(sp.Poly(fc.subs(k, kk), x).real_roots()))
    return len(rr) == 3 and sp.simplify(rr[0] + rr[2] - 2 * rr[1]) == 0


V.ok([kk for kk in range(-150, 151) if _prog_aritmetica(kk)] == [-16] and not _prog_aritmetica(sp.Rational(-33, 2)),
     "combinada (1): entre los k enteros de -150 a 150 (y k = -33/2), solo k = -16 da tres raíces reales distintas en progresión aritmética")
# (2): con m en lugar de 36
fm = x**3 - 12 * x**2 + m * x + k
V.ok(sp.solve(sp.diff(fm, x, 2), x) == [4] and sp.expand(sp.diff(fm, x).subs(x, 4) - (m - 48)) == 0
     and sp.expand(fm.subs(x, 4) - (4 * m - 128 + k)) == 0 and 64 - 192 == -128,
     "combinada (2): f'(4) = 48 - 96 + m = m - 48 y f(4) = 64 - 192 + 4m + k = 4m - 128 + k",
     en=[("respuestas:combinada", "(2) Con $m$ en lugar de $36$"),
         ("respuestas:combinada", "$f'(4) = 48 - 96 + m = m - 48$")])
V.ok(sp.expand(fm.subs(x, 4 + Xc) - (Xc**3 + (m - 48) * Xc + (4 * m - 128 + k))) == 0,
     "combinada (2): f(4 + X) = X³ + (m - 48)X + (4m - 128 + k)",
     en=("respuestas:combinada", "\\M{f(4 + X) = X^3 + (m - 48)"))
V.ok(sp.solve(fm.subs(x, 4), k) == [128 - 4 * m],
     "combinada (2): f(4) = 0 ⇔ k = 128 - 4m",
     en=("respuestas:combinada", "\\M{k = 128 - 4m}"))
fmk = fm.subs(k, 128 - 4 * m)
V.ok(sp.expand(fmk.subs(x, 4 + Xc) - Xc * (Xc**2 - (48 - m))) == 0,
     "combinada (2): con k = 128 - 4m, f(4 + X) = X³ - (48 - m)X = X(X² - (48 - m))",
     en=("respuestas:combinada", "Entonces $f(4 + X) = X^3 - (48 - m)"))


def _raices_distintas(mv):
    return sorted(set(sp.Poly(fmk.subs(m, mv), x).real_roots()))


V.ok(all(len(_raices_distintas(mv)) == 3 for mv in (47, R(479, 10), 40, 36, 0, -20, -1000))
     and all(len(_raices_distintas(mv)) < 3 for mv in (48, R(481, 10), 49, 60, 1000)),
     "combinada (2): con k = 128 - 4m hay tres raíces reales distintas si y solo si m < 48 (m = 47, 47.9, 40, 36, 0, -20, -1000 sí; 48, 48.1, 49, 60, 1000 no)",
     en=[("respuestas:combinada", "Las otras dos raíces, $X = \\pm\\sqrt{48 - m}$"),
         ("respuestas:combinada", "Recíprocamente, con $m < 48$")])
V.ok(all(_raices_distintas(mv)[1] == 4
         and _raices_distintas(mv)[2] - _raices_distintas(mv)[1] == _raices_distintas(mv)[1] - _raices_distintas(mv)[0] == sp.sqrt(48 - mv)
         for mv in (47, 40, 36, 0, -20)),
     "combinada (2): para m < 48 las raíces son 4 y 4 ± √(48 - m), de diferencia √(48 - m) (m = 47, 40, 36, 0, -20)")
V.ok(128 - 4 * 36 == -16 and sp.sqrt(48 - 36) == 2 * sp.sqrt(3) and sp.expand(fmk.subs(m, 36) - fk) == 0,
     "combinada (2): m = 36 da k = 128 - 4·36 = -16 y diferencia √12 = 2√3, como en (1)",
     en=("respuestas:combinada", "Con $m = 36$"))
# Unicidad de (2): con m ≥ 48 ningún k da tres raíces distintas (f' sin raíces reales si m > 48; con m = 48, f = (x - 4)³ si k = -64)
V.ok(sp.discriminant(3 * x**2 - 24 * x + m, x) == 576 - 12 * m and sp.expand(sp.diff(fm, x).subs(m, 48) - 3 * (x - 4)**2) == 0
     and sp.expand(fm.subs({m: 48, k: -64}) - (x - 4)**3) == 0
     and all(len(set(sp.Poly(fm.subs({m: mv, k: kk}), x).real_roots())) == 1 for mv in (49, 60) for kk in (-300, -64, 0, 128 - 4 * mv, 300)),
     "combinada (2), explicación posterior y «Si se obtuvo»: con m = 48 y k = -64, f = (x - 4)³ (raíz triple); con m > 48, f' no tiene raíces reales y f corta el eje una sola vez")
# Ninguna respuesta nueva coincide con la clave de un oficial
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {"combinada (1)": ("-16", r"4-2\sqrt{3}", "4", r"4+2\sqrt{3}", r"2\sqrt{3}"), "combinada (1), k": ("-16",),
           "combinada (2)": ("m<48",), "combinada (2), cota": ("48",)}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if cl == _resp or set(cl) == set(_resp)]
    V.ok(not _iguales,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ({', '.join(_resp)})")
# La gemela conserva la propiedad del oficial: f'(α) = f''(α) = 0 en el mismo α (cúbica pura trasladada)
V.ok(sp.solve(sp.diff(fg_num, x), x) == sp.solve(sp.diff(fg_num, x, 2), x) == [-3]
     and sp.solve(sp.diff(f10_, x), x) == sp.solve(sp.diff(f10_, x, 2), x) == [4]
     and sp.expand(fg_num - (2 * (x + 3)**3 + 5)) == 0 and sp.expand(f10_ - ((x - 4)**3 - 4)) == 0,
     "gemela: igual que el oficial, f'(α) = f''(α) = 0 en el mismo α (α = -3 en la gemela y α = 4 en el oficial): cúbica pura trasladada")

V.fin()
