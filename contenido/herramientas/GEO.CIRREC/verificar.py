"""Verificación de la Herramienta «Intersección de una circunferencia y una recta» (GEO.CIRREC).

Qué comprueba (cada afirmación de herramienta.tex, con sympy y con mallas numéricas):
  · la ecuación de intersección y su discriminante D/4 = (1 + m²)(r² − d²);
  · el criterio de número de puntos (d < r, d = r, d > r) con ejemplos numéricos de cada caso;
  · suma y producto de raíces, y la otra abscisa conocida una (por suma y por producto);
  · la longitud de la cuerda 2·sqrt(r² − d²) contra la distancia entre los puntos de corte;
  · la figura (coordenadas dibujadas sobre la circunferencia y las rectas);
  · «Cuándo sirve» (B2019-1-4 contra su clave) y «Cuándo no sirve» (recta vertical, parábola, dos circunferencias,
    tangente por d = r) con ejemplos verdaderos.

Uso:  python contenido/herramientas/GEO.CIRREC/verificar.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
RAIZ = Path(__file__).resolve().parents[3]
x, y, p, q, m, k, r, u, s, c, b = V.simbolos("x y p q m k r u s c b")
x1, x2 = V.simbolos("x1 x2")
d = sp.Symbol("d", positive=True)

# ---------------------------------------------------------------------------------------------
# 1. Resultado y demostración (todo con u = k − q, como en el texto)
# ---------------------------------------------------------------------------------------------
Rat = sp.Rational
sub_u = sp.expand((x - p)**2 + (m * x + u)**2 - r**2)                 # sustitución y = mx + k, u = k − q
A = 1 + m**2
D4 = sp.expand((m * u - p)**2 - A * (p**2 + u**2 - r**2))             # D/4 = B'² − AC
d2 = (m * p + u)**2 / A                                                # d² (distancia de (p, q) a mx − y + k = 0)

# Resultado y renglón 1: la ecuación de intersección
V.ok(sp.expand(sub_u - (A * x**2 + 2 * (m * u - p) * x + p**2 + u**2 - r**2)) == 0
     and sp.expand(((x - p)**2 + (m * x + k - (q))**2 - r**2).subs(k, u + q) - sub_u) == 0,
     "(x−p)² + (y−q)² = r² con y = mx + k y u = k − q da (1+m²)x² + 2(mu−p)x + p² + u² − r² = 0, de grado 2 con 1+m² > 0",
     en=("herramienta", r"La sustitución $y = mx + k$ da"))
# Renglón 2: discriminante
V.ok(sp.expand(D4 - (A * r**2 - (m * p + u)**2)) == 0,
     "renglón 2: D/4 = (mu−p)² − (1+m²)(p²+u²−r²) = (1+m²)r² − (mp+u)²",
     en=[("herramienta", r"\Ini{D/4}{= (mu - p)^2 - (1 + m^2)(p^2 + u^2 - r^2)}"),
         ("herramienta", r"\Sig{= (1 + m^2)\,r^2 - (mp + u)^2}")])
# Renglones 3 y 3b: d y D/4 = (1+m²)(r²−d²); la distancia de (p, q) a mx − y + k = 0 es |mp − q + k|/√(1+m²) = |mp + u|/√(1+m²)
t_ = sp.Symbol("t_", real=True)
dist2 = sp.expand((t_ - p)**2 + (m * t_ + k - q)**2)                  # cuadrado de la distancia de (p, q) al punto (t, mt + k) de la recta
t_min = sp.solve(sp.diff(dist2, t_), t_)[0]
V.ok(sp.simplify(dist2.subs(t_, t_min) - d2.subs(u, k - q)) == 0 and sp.simplify((m * p + u).subs(u, k - q) - (m * p - q + k)) == 0
     and sp.simplify((m * p + u)**2 - A * d2) == 0,
     "renglón 3: (mp+u)² = (1+m²)d², con d la distancia mínima de (p, q) a los puntos de la recta (derivando la distancia al cuadrado)",
     en=("herramienta", r"\M{(mp + u)^2 = (1 + m^2)\,d^2}"))
V.ok(sp.simplify(D4 - A * (r**2 - d2)) == 0,
     "renglón 3b: D/4 = (1+m²)r² − (1+m²)d² = (1+m²)(r²−d²)",
     en=("herramienta", r"\M{D/4 = (1 + m^2)\,r^2 - (1 + m^2)\,d^2 = (1 + m^2)(r^2 - d^2)}"))


# Renglón 4: signo del discriminante: ejemplos de los tres casos (x² + y² = 1, y = x/2 + k con d = 1/2, 1, 3/2) y una malla
def n_puntos(mm, kk, pp=0, qq=0, rr=1):
    dd = sp.discriminant(sp.expand((x - pp)**2 + (mm * x + kk - qq)**2 - rr**2), x)
    return 2 if dd > 0 else 1 if dd == 0 else 0


caso = {dist: n_puntos(Rat(1, 2), dist * sp.sqrt(1 + Rat(1, 4))) for dist in (Rat(1, 2), sp.Integer(1), Rat(3, 2))}
malla = [(mm, kk, pp, qq, rr) for mm in (Rat(1, 3), 2, -1) for kk in (-3, 0, 1, 4) for pp, qq, rr in ((1, 2, 2), (-1, 0, 3), (0, 0, 1))]
V.ok(caso == {Rat(1, 2): 2, 1: 1, Rat(3, 2): 0}
     and all(n_puntos(*c) == (2 if (c[0] * c[2] - c[3] + c[1])**2 / (1 + c[0]**2) < c[4]**2 else
                               1 if (c[0] * c[2] - c[3] + c[1])**2 / (1 + c[0]**2) == c[4]**2 else 0) for c in malla)
     and any(n_puntos(*c) == 2 for c in malla) and any(n_puntos(*c) == 0 for c in malla),
     "renglón 4: el número de puntos comunes (2, 1 o 0) sigue d < r, d = r, d > r en los tres ejemplos de la figura y en una malla de 36 casos",
     en=("herramienta", r"Como $1 + m^2 > 0$"))
# Renglón 5: suma y producto (raíces con la fórmula cuadrática); Resultado: x₁ + x₂ = 2(p − mu)/(1+m²)
ra, rb = sp.solve(sub_u, x)
V.ok(sp.simplify(ra + rb - 2 * (p - m * u) / A) == 0 and sp.simplify(ra * rb - (p**2 + u**2 - r**2) / A) == 0,
     "x₁ + x₂ = 2(p − mu)/(1+m²) = −2(mu−p)/(1+m²) y x₁x₂ = (p²+u²−r²)/(1+m²), con las raíces de la fórmula cuadrática",
     en=("herramienta", r"x_1 + x_2 = -\dfrac{2(mu - p)}{1 + m^2}"))
# Otra abscisa conocido un punto común, por suma (y por producto si x₁ ≠ 0), con la fórmula del Resultado, en tres ejemplos
for pp, qq, rr, mm, kk, xx1 in ((0, 0, 5, Rat(3, 4), 5, 0), (1, -2, 5, 2, 1, 1), (0, 0, 1, 1, 1, -1)):
    uu = kk - qq
    ecu = sp.expand((x - pp)**2 + (mm * x + kk - qq)**2 - rr**2)
    S_ = Rat(2) * (pp - mm * uu) / (1 + Rat(mm)**2)
    P_ = Rat(pp**2 + uu**2 - rr**2) / (1 + Rat(mm)**2)
    x2s = S_ - xx1
    V.ok(ecu.subs(x, xx1) == 0 and sorted(sp.solve(ecu, x)) == sorted({xx1, x2s}) and (xx1 == 0 or P_ / xx1 == x2s),
         f"otra abscisa por suma (y por producto si x₁ ≠ 0): centro ({pp}, {qq}), r = {rr}, y = ({mm})x + {kk}, x₁ = {xx1} → x₂ = {x2s}")
# Renglones 6 y 7: cuerda
dx = 2 * sp.sqrt(D4) / A
V.ok(sp.simplify((ra - rb)**2 - dx**2) == 0 and sp.simplify(dx**2 - 4 * (r**2 - d2) / A) == 0,
     "renglón 6: |x₁−x₂| = 2√(D/4)/(1+m²) = 2√(r²−d²)/√(1+m²), con las raíces de la fórmula cuadrática",
     en=("herramienta", r"\lvert x_1 - x_2 \rvert = \dfrac{2\sqrt{D/4}}{1 + m^2}"))
V.ok(sp.simplify(((ra - rb)**2 + ((m * ra + k) - (m * rb + k))**2) - 4 * (r**2 - d2)) == 0 and sp.simplify(A * dx**2 - 4 * (r**2 - d2)) == 0,
     "renglón 7: cuerda² = (Δx)² + (Δy)² = (1+m²)(Δx)² = 4(r² − d²), con Δy = mΔx",
     en=("herramienta", r"\text{cuerda} = \sqrt{1 + m^2}\,\lvert x_1 - x_2 \rvert = 2\sqrt{r^2 - d^2}"))
# Cuerda en números: x² + y² = 25, y = 3x/4 + 5 → (0, 5) y (−24/5, 7/5), longitud 6 = 2√(25 − 4²), d = 5/√(1 + 9/16) = 4
pa, pb = (sp.Integer(0), sp.Integer(5)), (Rat(-24, 5), Rat(7, 5))
V.ok(sp.sqrt((pa[0] - pb[0])**2 + (pa[1] - pb[1])**2) == 6 == 2 * sp.sqrt(25 - 4**2)
     and sp.simplify(5 / sp.sqrt(1 + Rat(9, 16)) - 4) == 0
     and pa[0]**2 + pa[1]**2 == 25 and pb[0]**2 + pb[1]**2 == 25 and pb[1] == Rat(3, 4) * pb[0] + 5,
     "ejemplo numérico de cuerda: x² + y² = 25 y y = 3x/4 + 5 (d = 4) cortan en (0, 5) y (−24/5, 7/5), a distancia 6 = 2√(25 − 16)")

# ---------------------------------------------------------------------------------------------
# 2. Figura (figuras/herramienta.tex): circunferencia unidad, rectas y = x/2 + k con d = 1/2, 1, 3/2
# ---------------------------------------------------------------------------------------------
fig = (Path(__file__).parent / "figuras" / "herramienta.tex").read_text(encoding="utf-8").replace(" ", "")
ks = {dist: float(dist * sp.sqrt(1 + Rat(1, 4))) for dist in (Rat(1, 2), sp.Integer(1), Rat(3, 2))}      # k = d·√(1 + m²), m = 1/2
pts_azul = [(-0.9982, 0.0599), (0.5510, 0.8345), (-0.4472, 0.8944)]                     # intersecciones de la secante y tangencia
V.ok(all(abs(a_**2 + b_**2 - 1) < 2e-3 for a_, b_ in pts_azul)
     and all(abs(b_ - (0.5 * a_ + ks[Rat(1, 2)])) < 2e-3 for a_, b_ in pts_azul[:2])
     and abs(pts_azul[2][1] - (0.5 * pts_azul[2][0] + ks[sp.Integer(1)])) < 2e-3
     and all(f"({a_:.4f},{b_:.4f})" in fig for a_, b_ in pts_azul),
     "figura: las dos intersecciones con la secante (d = 1/2) y el punto de tangencia (d = 1) están sobre la circunferencia unidad y sobre su recta")
for dist, extremos in ((Rat(1, 2), ((-1.45, -0.1660), (1.1, 1.1090))),
                       (sp.Integer(1), ((-1.35, 0.4430), (0.7, 1.4680))),
                       (Rat(3, 2), ((-1.2, 1.0771), (0.5, 1.9271)))):
    V.ok(all(abs(yy - (0.5 * xx + ks[dist])) < 2e-4 for xx, yy in extremos)
         and all(f"({xx:g},{yy:.4f})" in fig for xx, yy in extremos),
         f"figura: la recta y = x/2 + {ks[dist]:.4f} (d = {dist}) pasa por los extremos dibujados {extremos}")
pie = (-0.2236, 0.4472)
V.ok(abs(math.hypot(*pie) - 0.5) < 1e-3 and abs(pie[1] - (0.5 * pie[0] + ks[Rat(1, 2)])) < 1e-3
     and abs(pie[0] * 2 + pie[1] * 1) < 1e-3 and "(-0.2236,0.4472)" in fig,
     "figura: el pie de la perpendicular desde el centro a la secante está sobre ella, a distancia 1/2 y a 90° (dirección de la recta (2, 1))")
V.ok(all(-1.45 <= xx and xx <= 1.1 for xx in (-1.45, 1.1, -1.35, 0.7, -1.2, 0.5)) and all(-0.17 <= yy <= 1.93 for yy in (-0.166, 1.109, 0.443, 1.468, 1.0771, 1.9271)),
     "figura: las rectas y la circunferencia caben en la ventana x ∈ [−1.45, 1.1], y ∈ [−1, 1.93]; los rótulos van junto a los extremos derechos")

# ---------------------------------------------------------------------------------------------
# 3. Cuándo sirve: MEXT 2019 · Sección 1 · Pregunta 4 (clave oficial)
# ---------------------------------------------------------------------------------------------
fil = {f["id"]: f for f in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
mm_ = sp.Symbol("mm_", real=True)
rr_ = sp.Symbol("rr_", positive=True)
ecu = sp.expand(x**2 + (mm_ * (x - 5) + 3)**2 - rr_**2)               # y = m(x − 5) + 3 en x² + y² = r²
D4_19 = sp.expand(sp.discriminant(ecu, x) / 4)
V.ok(sp.simplify(D4_19 - ((1 + mm_**2) * rr_**2 - (3 - 5 * mm_)**2)) == 0,
     "cita B2019-1-4: la recta y = m(x−5)+3 corta x²+y²=r² ⇔ D/4 = (1+m²)r² − (3−5m)² ≥ 0")
r_ = sp.Integer(3)
m_ext = sp.solve(sp.Eq(D4_19.subs(rr_, r_), 0), mm_)
V.ok(sorted(m_ext) == [0, sp.Rational(15, 8)]
     and r"\dfrac{15}{8}" in fil["B2019-1-4"]["respuesta_oficial"] and fil["B2019-1-4"]["clave"].split(" | ")[1].strip() == "3"
     and "intersects" in fil["B2019-1-4"]["enunciado"],
     "cita B2019-1-4: con D/4 = 0 los extremos del intervalo de m son las tangencias y la clave oficial lo confirma")
V.ok(sorted(sp.solve(sp.Eq((3 - 5 * mm_)**2 / (1 + mm_**2), 9), mm_)) == [0, sp.Rational(15, 8)],
     "cita B2019-1-4: la condición d = r (distancia del centro a la recta) da los mismos extremos")
V.ok(all(D4_19.subs({rr_: 3, mm_: val}) >= 0 for val in (0, sp.Rational(1, 2), 1, sp.Rational(15, 8)))
     and all(D4_19.subs({rr_: 3, mm_: val}) < 0 for val in (-1, sp.Rational(-1, 10), sp.Rational(19, 10), 3)),
     "cita B2019-1-4: dentro de [0, 15/8] la recta corta (D ≥ 0) y fuera no")

# ---------------------------------------------------------------------------------------------
# 4. Cuándo no sirve: ejemplos verdaderos
# ---------------------------------------------------------------------------------------------
# 4.1 Recta vertical x = c: ecuación de segundo grado en y; dos soluciones si |c − p| < r; d = |c − p|
yy_ = sp.Symbol("yy_", real=True)
ec_v = sp.expand((c - p)**2 + (yy_ - q)**2 - r**2)
V.ok(sp.degree(ec_v, yy_) == 2
     and sp.simplify(sp.discriminant(ec_v, yy_) / 4 - (r**2 - (c - p)**2)) == 0
     and sp.discriminant(ec_v.subs({c: 3, p: 1, q: 0, r: 5}), yy_) > 0
     and sp.discriminant(ec_v.subs({c: 7, p: 1, q: 0, r: 5}), yy_) < 0
     and sp.discriminant(ec_v.subs({c: 6, p: 1, q: 0, r: 5}), yy_) == 0,
     "recta vertical x = c: ecuación de 2.º grado en y con D/4 = r² − (c−p)² (dos, ninguna o una solución según |c−p| frente a r)",
)
# 4.2 Parábola y circunferencia: cuártica en x; cuadrática en s = x² si el centro está en el eje y (B2018-2)
bb = sp.Symbol("bb", real=True)
cuartica = sp.expand(x**2 + (x**2 - bb)**2 - r**2)
V.ok(sp.degree(cuartica, x) == 4
     and sp.expand(cuartica.subs(x, sp.sqrt(s)) - (s + (s - bb)**2 - r**2)) == 0
     and sp.degree(sp.expand(s + (s - bb)**2 - r**2), s) == 2,
     "parábola y = x² y circunferencia x² + (y − b)² = r²: ecuación de 4.º grado en x y de 2.º grado en s = x²")
t_s = sp.Symbol("t_s", positive=True)
cuad_s = sp.expand(s + (s - (t_s**2 + sp.Rational(1, 2)))**2 - (t_s**2 + sp.Rational(1, 4)))
V.ok(sp.simplify(cuad_s - (s - t_s**2)**2) == 0
     and r"t^{2} + \dfrac{1}{2}" in fil["B2018-2"]["respuesta_oficial"],
     "cita B2018-2: la circunferencia tangente en (±t, t²) hace de la ecuación en s una raíz doble s = t² (clave oficial de b y r)",
     en=None)
cuart_t = sp.expand(cuartica.subs({bb: t_s**2 + sp.Rational(1, 2), r: sp.sqrt(t_s**2 + sp.Rational(1, 4))}))
V.ok(sp.simplify(cuart_t - (x**2 - t_s**2)**2) == 0 and sp.factor(cuart_t) == (x - t_s)**2 * (x + t_s)**2,
     "tangencia en (±t, t²): la ecuación de 4.º grado en x tiene dos raíces dobles, x = ±t")
# 4.3 Dos circunferencias: restar elimina x² + y²
c1 = x**2 + y**2 - 1
c2 = (x - 1)**2 + y**2 - 1
eje = sp.expand(c1 - c2)
pts = sp.solve([c1, c2], [x, y], dict=True)
V.ok(eje == 2 * x - 1 and len(pts) == 2 and all(sp.simplify(eje.subs(pp)) == 0 for pp in pts)
     and all(sp.simplify(c1.subs(pp)) == 0 and sp.simplify(c2.subs(pp)) == 0 for pp in pts),
     "dos circunferencias x²+y²=1 y (x−1)²+y²=1: al restar queda la recta 2x − 1 = 0, que contiene los dos puntos comunes",
)
# 4.4 Tangente: d = r equivale a raíz doble (misma condición)
V.ok(sp.simplify(D4.subs(u, k - q).subs({p: 0, q: 0, r: 5}).subs({m: sp.Rational(3, 4)}) - (sp.Rational(25, 16) * 25 - k**2)) == 0
     and sp.solve(sp.Eq(sp.Rational(25, 16) * 25 - k**2, 0), k) == [-sp.Rational(25, 4), sp.Rational(25, 4)]
     and sp.Rational(25, 4) / sp.sqrt(1 + sp.Rational(9, 16)) == 5,
     "tangencia: D = 0 y d = r dan los mismos k (circunferencia x²+y²=25, pendiente 3/4: k = ±25/4)",
)

V.fin()
