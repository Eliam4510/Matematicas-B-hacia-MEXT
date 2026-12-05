"""Verificación de la Herramienta «Focos de la parábola y de la elipse» (GEO.CONICA).

V.fin() comprueba solo los renglones de herramienta.tex; aquí se prueban de verdad el Resultado,
los renglones que no son identidades (equivalencias, cuadrados perfectos, signos), los ejemplos de
«Cuándo no sirve», las remisiones y los datos de la figura.

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, y, h, k, s, u = V.simbolos("x y h k s u")
p, = V.simbolos("p", nonzero=True)
a, b = V.simbolos("a b", positive=True)
R = sp.Rational

probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def dist(P, Q):
    return sp.sqrt(sum((m - n) ** 2 for m, n in zip(P, Q)))


def cero(e):
    return sp.simplify(e) == 0


# =============================================================================================
# Parábola de eje vertical
# =============================================================================================
V.ok(sp.expand((y + p) ** 2 - (y - p) ** 2) == 4 * p * y
     and sp.expand((x**2 + (y - p) ** 2 - (y + p) ** 2) - (x**2 - 4 * p * y)) == 0
     and sp.sqrt(x**2 + (y - p) ** 2) == dist((x, y), (0, p)) and sp.Abs(y - (-p)) == sp.Abs(y + p),
     "parábola: PF² − d² = x² − 4py (PF = √(x² + (y − p)²), d = |y + p|, (y + p)² − (y − p)² = 4py); las distancias son ≥ 0, así que PF = d ⇔ PF² = d²",
     en=("herramienta", "x^2 + (y - p)^2 = (y + p)^2 \\iff x^2 = 4py"))
# traslación: la imagen (t + h, t²/(4p) + k) de cada punto (t, t²/(4p)) cumple (x − h)² = 4p(y − k) y
# equidista de (h, k + p) y de y = k − p
Xi, Yi = u + h, u**2 / (4 * p) + k
V.ok(cero((Xi - h) ** 2 - 4 * p * (Yi - k)) and cero(dist((Xi, Yi), (h, k + p)) ** 2 - (Yi - (k - p)) ** 2),
     "traslación: la imagen de cada punto de x² = 4py cumple (x − h)² = 4p(y − k) y equidista de (h, k + p) y de y = k − p",
     en=("herramienta", "Una traslación conserva distancias y rectas"))
# vértice (h, k) y foco (h, k + p): distancia |p|, hacia arriba si p > 0 y hacia abajo si p < 0
pp_, pn_ = sp.Symbol("pp_", positive=True), sp.Symbol("pn_", negative=True)
V.ok(sp.simplify(dist((h, k), (h, k + p)) - sp.Abs(p)) == 0 and ((k + pp_) - k).is_positive and ((k + pn_) - k).is_negative,
     "resultado: el foco (h, k + p) dista |p| del vértice (h, k): por encima si p > 0 y por debajo si p < 0")
V.ok(sp.solve(sp.Eq(sp.Poly(sp.expand(x**2 - 4 * p * y), y).coeff_monomial(y),
                    sp.Poly(sp.expand(x**2 - y), y).coeff_monomial(y)), p) == [R(1, 4)],
     "resultado: y = x² es x² = 4py con 4p = 1, es decir, p = 1/4")
Yh, Xh = u + k, u**2 / (4 * p) + h
V.ok(cero((Yh - k) ** 2 - 4 * p * (Xh - h)) and cero(dist((Xh, Yh), (h + p, k)) ** 2 - (Xh - (h - p)) ** 2),
     "resultado: con eje horizontal, (y − k)² = 4p(x − h) equidista de (h + p, k) y de x = h − p")

# =============================================================================================
# Elipse (a > b > 0, c = √(a² − b²))
# =============================================================================================
c = sp.sqrt(a**2 - b**2)
yy2 = b**2 - b**2 * x**2 / a**2                                  # y² despejado de x²/a² + y²/b² = 1
x2_sol = sp.solve(sp.Eq(x**2 / a**2 + y**2 / b**2, 1), x**2)
V.ok(cero(x**2 / a**2 + yy2 / b**2 - 1) and len(x2_sol) == 1 and cero(x2_sol[0] - (a**2 - a**2 * y**2 / b**2))
     and (a**2 * y**2 / b**2).is_nonnegative,
     "elipse: y² = b² − (b²/a²)x² y x² = a² − a²y²/b² ≤ a² (porque a²y²/b² ≥ 0), es decir, |x| ≤ a",
     en=("herramienta", "despejar $y^2$"))
PF2sq = sp.expand((x - c) ** 2 + yy2)
V.ok(cero(PF2sq - (c**2 / a**2 * x**2 - 2 * c * x + a**2)) and cero(1 - b**2 / a**2 - c**2 / a**2) and cero(b**2 + c**2 - a**2),
     "elipse: PF₂² = (x − c)² + y² = (c²/a²)x² − 2cx + a², con 1 − b²/a² = c²/a² y b² + c² = a²",
     en=("herramienta", "\\mathrm{PF}_2^2 = (x - c)^2 + y^2 = \\dfrac{c^2}{a^2}\\,x^2 - 2cx + a^2"))
V.ok(cero(c**2 / a**2 * x**2 - 2 * c * x + a**2 - (a - c * x / a) ** 2),
     "elipse: (c²/a²)x² − 2cx + a² = (a − (c/a)x)²",
     en=("herramienta", "\\mathrm{PF}_2^2 = \\left(a - \\dfrac{c}{a}\\,x\\right)^2"))
# a − (c/a)x ≥ a − c > 0 si x ≤ a y 0 < c < a: con a = c + d, c y d positivos, a − (c/a)x = (a − c) + (c/a)(a − x)
cc_, dd_ = sp.symbols("cc_ dd_", positive=True)
aa_ = cc_ + dd_
V.ok(cero((aa_ - cc_ * x / aa_) - (aa_ - cc_) - (cc_ / aa_) * (aa_ - x)) and (cc_ / aa_).is_positive and dd_.is_positive
     and cero(a**2 - c**2 - b**2) and (b**2).is_positive,
     "elipse: a − (c/a)x = (a − c) + (c/a)(a − x) ≥ a − c > 0 si x ≤ a, porque c/a > 0 y c² = a² − b² < a²",
     en=("herramienta", "luego $\\mathrm{PF}_2 = a - \\dfrac{c}{a}\\,x$"))
PF1sq = sp.expand((x + c) ** 2 + yy2)
V.ok(cero(PF1sq - (a + c * x / a) ** 2) and cero((aa_ + cc_ * x / aa_) - (aa_ - cc_) - (cc_ / aa_) * (aa_ + x)),
     "elipse: PF₁² = (x + c)² + y² = (a + (c/a)x)² (es PF₂² con −c en lugar de c) y a + (c/a)x = (a − c) + (c/a)(a + x) > 0 para x ≥ −a",
     en=("herramienta", "Cambiando $c$ por $-c$"))
V.ok(sp.simplify((a + c * x / a) + (a - c * x / a)) == 2 * a,
     "elipse: PF₁ + PF₂ = (a + (c/a)x) + (a − (c/a)x) = 2a", en=("herramienta", "los términos en $x$ se cancelan"))
# ejemplo numérico: a = 5, b = 3, c = 4, P(5 cos s, 3 sen s)
Ps = (5 * sp.cos(s), 3 * sp.sin(s))
F1, F2 = (-4, 0), (4, 0)
V.ok(cero(dist(Ps, F2) ** 2 - (5 - 4 * sp.cos(s)) ** 2) and cero(dist(Ps, F1) ** 2 - (5 + 4 * sp.cos(s)) ** 2)
     and (5 - 4) > 0 and 25 - 9 == 4**2,
     "elipse con a = 5, b = 3, c = 4: PF₂² = (5 − 4cos s)² y PF₁² = (5 + 4cos s)² en cada punto y ambas bases son ≥ 1: PF₁ + PF₂ = 10")
V.ok(cero(dist((0, b), (-c, 0)) ** 2 - a**2) and cero(dist((0, b), (c, 0)) ** 2 - a**2),
     "resultado: el extremo (h, k + b) del eje menor dista a de cada foco, porque b² + c² = a²")
# eje mayor vertical (b > a): x²/a² + y²/b² = 1 con focos (0, ±c), c = √(b² − a²)
a2, b2 = V.simbolos("a2 b2", positive=True)
c_v = sp.sqrt(b2**2 - a2**2)
x2v = a2**2 * (1 - y**2 / b2**2)
V.ok(cero(b2**2 - a2**2 - c_v**2) and cero(x2v + (y - c_v) ** 2 - (b2 - c_v * y / b2) ** 2)
     and cero(x2v + (y + c_v) ** 2 - (b2 + c_v * y / b2) ** 2) and cero((b2 - c_v * y / b2) + (b2 + c_v * y / b2) - 2 * b2),
     "resultado: con b > a y c = √(b² − a²), PF² = (b ∓ (c/b)y)² para los focos (0, ±c) y la suma de las distancias vale 2b")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
V.ok(probs["B2025-1-3"]["subtema_cod"] == "GEO.CONICA" and "focus of the parabola" in probs["B2025-1-3"]["enunciado"]
     and "translation" in probs["B2025-1-3"]["enunciado"],
     "cita B2025-1-3: pide el foco de una parábola trasladada")
b1, c1 = 4, 3          # E₁: eje menor 8 ⇒ b = 4; F₁F = 6 ⇒ c = 3
b2_, c2 = 12, 5        # E₂: eje menor 24 ⇒ b = 12; F₂F = 10 ⇒ c = 5
a1, a2_ = sp.sqrt(b1**2 + c1**2), sp.sqrt(b2_**2 + c2**2)
claves = [q.strip() for q in probs["B2024-3"]["clave"].split("|")]
V.ok("sharing one focus" in probs["B2024-3"]["enunciado"] and "minor axes" in probs["B2024-3"]["enunciado"]
     and [str(a1), str(a2_), str(2 * a1), str(2 * a2_), str(2 * a2_ - 2 * a1)] == claves,
     "cita B2024-3: dos elipses con un foco común; b² + c² = a² y la suma 2a de distancias a los focos reproducen las cinco casillas de su clave oficial")
V.ok(dist((2, 1), (0, 1)) == 2 and 1 - (-1) == 2 and 4 * 1 == 2**2,
     "cuándo sirve (comprobación): en x² = 4y (p = 1), el punto (2, 1) equidista de (0, 1) y de y = −1")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
# parábola de eje oblicuo: foco (1, 0), directriz x + y = 0
d2_dir = (x + y) ** 2 / 2
eq = sp.expand(2 * (dist((x, y), (1, 0)) ** 2 - d2_dir))
V.ok(cero(eq - (x**2 - 2 * x * y + y**2 - 4 * x + 2)) and sp.Poly(eq, x, y).coeff_monomial(x * y) == -2
     and sp.Abs(1 + 0) / sp.sqrt(2) > 0,
     "no sirve: con F(1, 0) (fuera de la directriz x + y = 0), PF² = d² da x² − 2xy + y² − 4x + 2 = 0, con término −2xy")
# hipérbola x²/9 − y²/16 = 1: c² = 25, PF₁ = 5 cosh u + 3, PF₂ = 5 cosh u − 3, |PF₁ − PF₂| = 6 = 2a
Ph = (3 * sp.cosh(u), 4 * sp.sinh(u))
V.ok(cero((Ph[0] ** 2 / 9 - Ph[1] ** 2 / 16) - 1)
     and cero((dist(Ph, (-5, 0)) ** 2 - (5 * sp.cosh(u) + 3) ** 2).rewrite(sp.exp))
     and cero((dist(Ph, (5, 0)) ** 2 - (5 * sp.cosh(u) - 3) ** 2).rewrite(sp.exp))
     and 3**2 + 4**2 == 5**2 and 5 * 1 - 3 > 0,
     "no sirve: en x²/9 − y²/16 = 1, c² = a² + b² = 25, PF₁ = 5cosh u + 3, PF₂ = 5cosh u − 3 (≥ 2 > 0) y |PF₁ − PF₂| = 6 = 2a")
# caso general x²/a² − y²/b² = 1: P(a cosh u, b sinh u), c = √(a² + b²): PF₁ = c cosh u + a, PF₂ = c cosh u − a (positivos: c cosh u ≥ c > a)
ch = sp.sqrt(a**2 + b**2)
Pg_ = (a * sp.cosh(u), b * sp.sinh(u))
V.ok(cero((Pg_[0] ** 2 / a**2 - Pg_[1] ** 2 / b**2) - 1)
     and cero((dist(Pg_, (-ch, 0)) ** 2 - (ch * sp.cosh(u) + a) ** 2).rewrite(sp.exp))
     and cero((dist(Pg_, (ch, 0)) ** 2 - (ch * sp.cosh(u) - a) ** 2).rewrite(sp.exp))
     and cero((ch * sp.cosh(u) + a) - (ch * sp.cosh(u) - a) - 2 * a) and cero(ch**2 - a**2 - b**2),
     "no sirve: en x²/a² − y²/b² = 1, c² = a² + b², PF₁ = c cosh u + a y PF₂ = c cosh u − a, de diferencia 2a")
# dentro la suma es menor que 2a y fuera mayor (a = 5, b = 3, c = 4)
sumF = lambda P: dist(P, F1) + dist(P, F2)
dentro = [(0, 0), (2, 1), (-3, -1), (4, 0), (0, 2)]
fuera = [(6, 0), (0, 4), (3, 3), (-5, 2), (0, -R(7, 2))]
en_elipse = lambda P: R(P[0]) ** 2 / 25 + R(P[1]) ** 2 / 9
V.ok(all(en_elipse(P) < 1 and sumF(P) < 10 for P in dentro) and all(en_elipse(P) > 1 and sumF(P) > 10 for P in fuera)
     and sumF((0, 0)) == 8 and sumF((6, 0)) == 12 and sumF((5, 0)) == 10 and en_elipse((5, 0)) == 1,
     "no sirve: en la elipse a = 5, b = 3 la suma vale 10 en la curva, es menor en puntos interiores (8 en el centro) y mayor en exteriores (12 en (6, 0))")

# =============================================================================================
# Figura (figuras/herramienta.tex)
# =============================================================================================
# Parábola superior: y = x²/4 (p = 1), P(2, 1), D(2, −1), F(0, 1), directriz y = −1, vértice V(0, 0)
V.ok(R(2) ** 2 / 4 == 1 and dist((2, 1), (0, 1)) == 2 == 1 - (-1) and cero(dist((u, u**2 / 4), (0, 1)) ** 2 - (u**2 / 4 + 1) ** 2),
     "figura (parábola): P(2, 1) está en y = x²/4, PF = PD = 2 con F(0, 1) y directriz y = −1; todo punto de la curva equidista de F y de la directriz")
V.ok(R(3) ** 2 / 4 == R(9, 4) <= R(5, 2) and -R(23, 20) < -1 < 0 < 1 < R(5, 2),
     "figura (parábola): sobre [−3, 3] la curva llega a y = 9/4 ≤ 2.5; el eje y va de −1.15 a 2.5 y contiene la directriz y = −1, V(0, 0) y F(0, 1)")
# Elipse inferior: a = 5, b = 4, c = 3; P a 30°; focos (±3, 0)
Ff1, Ff2 = (-3, 0), (3, 0)
Pf = (5 * sp.cos(sp.rad(30)), 4 * sp.sin(sp.rad(30)))
V.ok(abs(sp.N(Pf[0] ** 2 / 25 + Pf[1] ** 2 / 16 - 1)) < 1e-12 and abs(sp.N(dist(Pf, Ff1) + dist(Pf, Ff2) - 10)) < 1e-9
     and dist((0, 4), Ff1) == 5 == dist((0, 4), Ff2) and sp.sqrt(25 - 16) == 3,
     "figura (elipse): P(5 cos 30°, 4 sen 30°) está en la curva y PF₁ + PF₂ = 10 = 2a; Q(0, 4) dista 5 = a de F₁(−3, 0) y F₂(3, 0), con c = 3")

V.fin()
