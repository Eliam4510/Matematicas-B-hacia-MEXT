"""Verificación de MEXT 2009 · Sección 2 (B2009-2).

Resuelve el problema por una vía independiente de la redactada (sistema de ecuaciones en el centro y el
radio, con las dos ramas del valor absoluto) y comprueba: la normal en P(2, 2), el centro (h, r) y
5(r − 2)² = r², las dos raíces y la elección con D (muestreando la circunferencia), que la circunferencia
pedida toca la parábola solo en P, el método directo (tangentes iguales desde T(1, 0)), la generalización a
P(t, t²/2), la relación r = TP·tan(φ/2), las coordenadas de la figura, las remisiones a otros oficiales
(contra su clave), las afirmaciones de la Trampa y de «Lo que te llevas» y las tres prácticas con sus
soluciones.

Uso:  python contenido/oficiales/B2009-2/verificar.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, y, h, k, r = V.simbolos("x y h k r")
t = sp.Symbol("t", positive=True)
S5 = sp.sqrt(5)
AQUI = Path(__file__).parent


def cub(cond, msg, arch, *fragmentos):
    """Comprobación explícita que cubre los renglones citados (un fragmento por renglón)."""
    return V.ok(cond, msg, en=[(arch, f) for f in fragmentos])


def casi(a, b, tol=6e-3):
    return abs(float(a) - float(b)) < tol


def nulo(e):
    """La expresión (con radicales o trigonométricas) vale 0: se evalúa con 40 cifras."""
    return abs(complex(sp.N(e, 40))) < 1e-30


def en_D(hh, kk, rr):
    """La circunferencia de centro (hh, kk) y radio rr (muestreada) está contenida en x ≥ 0, y ≥ 0."""
    pts = [(float(hh) + float(rr) * math.cos(a * math.pi / 180), float(kk) + float(rr) * math.sin(a * math.pi / 180))
           for a in range(0, 360)]
    return min(p[0] for p in pts) >= -1e-9 and min(p[1] for p in pts) >= -1e-9


# =============================================================================================
# 0. Resolución independiente del oficial: incógnitas (h, k, r) sin suponer k = r ni el signo
# =============================================================================================
f = x**2 / 2
gx, gy = x, f                         # parábola paramétrica (x, f(x))
tang = (1, sp.diff(f, x).subs(x, 2))  # dirección de la tangente en P(2, 2)
cand = []
for signo in (1, -1):                 # |k| = r: el centro a distancia r del eje x, por encima o por debajo
    sist = [sp.Eq(k, signo * r),
            sp.Eq((h - 2) * tang[0] + (k - 2) * tang[1], 0),          # radio OP ⟂ tangente en P
            sp.Eq((h - 2)**2 + (k - 2)**2, r**2)]                     # P está en la circunferencia
    for sol in sp.solve(sist, [h, k, r], dict=True):
        if sol[r].is_positive:
            cand.append((sol[h], sol[k], sol[r]))
validas = [c for c in cand if en_D(*c)]
r1, r2 = (5 - S5) / 2, (5 + S5) / 2
V.ok(len(cand) == 2 and len(validas) == 1 and nulo(validas[0][2] - r1)
     and sorted(float(c[2]) for c in cand) == sorted([float(r1), float(r2)]),
     "resolución independiente: dos circunferencias tangentes (r = (5 ± √5)/2) y solo r₁ = (5 − √5)/2 está contenida en D")
V.clave([r1])

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
m_tan = sp.diff(f, x).subs(x, 2)
m_nor = -1 / m_tan
nor = sp.expand(2 * (y - 2 - m_nor * (x - 2)))            # 2(y − 2) + (x − 2) = x + 2y − 6
cub(m_tan == 2 and m_nor == -sp.Rational(1, 2) and sp.expand(nor - (x + 2 * y - 6)) == 0,
    "Paso 1: f′(2) = 2, normal de pendiente −1/2 y ecuación y − 2 = −(x − 2)/2 ⇔ x + 2y = 6",
    "solucion", r"La normal es perpendicular a la tangente")

# Paso 2: el centro a distancia r del eje x y la circunferencia en y ≥ 0 obligan a k = r
cub(en_D(3, 3, 3) and not en_D(3, -3, 3) and en_D(5, 3, 3)
    and all(en_D(5, kk, 3) == (kk >= 3) for kk in (-3, 0, 2.9, 3, 4)),
    "Paso 2: tangente al eje x (|k| = r) y contenida en y ≥ 0: k = r sí cumple, k = −r no, y k ≥ r es la condición",
    "solucion", r"Sean $\mathrm{O}(h, k)$ el centro")
cub(sp.solve(sp.Eq(h + 2 * r, 6), h) == [6 - 2 * r]
    and sp.expand(nor.subs({x: h, y: r}) - (h + 2 * r - 6)) == 0,
    "Paso 2: el centro (h, r) está en la normal x + 2y = 6 ⇒ h = 6 − 2r",
    "solucion", r"En $\mathrm{P}$ el radio $\mathrm{OP}$ es perpendicular")

# Paso 3: OP² = r² ⇒ 5(r − 2)² = r² ⇒ r² − 5r + 5 = 0
OP2 = (h - 2)**2 + (r - 2)**2
cub(OP2.subs(h, 6 - 2 * r) == 5 * (r - 2)**2 or sp.expand(OP2.subs(h, 6 - 2 * r) - 5 * (r - 2)**2) == 0,
    "Paso 3: OP² = (h − 2)² + (r − 2)² con h = 6 − 2r vale 5(r − 2)²",
    "solucion", r"$\mathrm{P}$ pertenece a $C$")
cub(sp.expand(6 - 2 * r - 2 + 2 * (r - 2)) == 0
    and sp.expand(4 * (r - 2)**2 + (r - 2)**2 - 5 * (r - 2)**2) == 0,
    "Paso 3: h − 2 = 4 − 2r = −2(r − 2) y 4(r − 2)² + (r − 2)² = 5(r − 2)²",
    "solucion", r"Como $h - 2 = 4 - 2r")
cub(sp.expand(5 * (r - 2)**2 - r**2 - (4 * r**2 - 20 * r + 20)) == 0
    and sp.expand(4 * r**2 - 20 * r + 20 - 4 * (r**2 - 5 * r + 5)) == 0,
    "Paso 3: 5(r − 2)² − r² = 4r² − 20r + 20 = 4(r² − 5r + 5)",
    "solucion", r"4r^2 - 20r + 20 = 0 \iff r^2 - 5r + 5 = 0")
rs = sorted(sp.solve(sp.Eq(r**2 - 5 * r + 5, 0), r), key=float)
cub(nulo(rs[0] - r1) and nulo(rs[1] - r2) and 25 - 4 * 5 == 5,
    "Paso 3: r² − 5r + 5 = 0 tiene discriminante 25 − 20 = 5 y raíces (5 ± √5)/2",
    "solucion", r"r = \dfrac{5 \pm \sqrt{5}}{2}")

# Paso 4: los dos centros y D
O1 = (6 - 2 * r1, r1)
O2 = (6 - 2 * r2, r2)
cub(nulo(O1[0] - (1 + S5)) and nulo(O2[0] - (1 - S5)),
    "Paso 4: centros (6 − 2r, r): O₁(1 + √5, (5 − √5)/2) y O₂(1 − √5, (5 + √5)/2)",
    "solucion", r"Las circunferencias $C_1$ y $C_2$")
cub(all(en_D(hh, 10, rr) == (hh >= rr) for hh in (0.5, 1, 2, 3, 3.5) for rr in (0.4, 1, 2, 3, 3.5))
    and sp.solve(sp.Ge(6 - 2 * r, r), r) == sp.Le(r, 2),
    "Paso 4: la circunferencia está en x ≥ 0 ⇔ h ≥ r; con h = 6 − 2r equivale a r ≤ 2",
    "solucion", r"La circunferencia está contenida en $x \ge 0$")
cub(r2 > 2 and O2[0] < 0 and O2[0] < r2 and not en_D(O2[0], O2[1], r2),
    "Paso 4: r₂ = (5 + √5)/2 > 2 y la abscisa del centro, 1 − √5, es negativa: C₂ sale de D",
    "solucion", r"$r_2 = \dfrac{5 + \sqrt{5}}{2} > 2$ y su centro")
cub(r1 <= 2 and S5 - 1 > 0 and (5 - S5) <= 4 and O1[0] > r1 and casi(O1[0], 3.24) and casi(r1, 1.38)
    and en_D(O1[0], O1[1], r1),
    "Paso 4: r₁ ≤ 2 ⇔ √5 ≥ 1; h₁ = 1 + √5 ≈ 3.24 > r₁ ≈ 1.38; C₁ está contenida en D",
    "solucion", r"$r_1 = \dfrac{5 - \sqrt{5}}{2} \le 2")
# Comprobación en O₁: O₁P² = r₁² y O₁P ⟂ (1, 2)
OP2_1 = (2 - O1[0])**2 + (2 - O1[1])**2
cub(nulo(OP2_1 - ((S5 - 1)**2 + ((1 - S5) / 2)**2)) and nulo(OP2_1 - (15 - 5 * S5) / 2) and nulo(OP2_1 - r1**2),
    "Paso 4: O₁P² = (√5 − 1)² + ((1 − √5)/2)² = (15 − 5√5)/2 = r₁²",
    "solucion", r"Comprobación en $\mathrm{O}_1$")
dot = (2 - O1[0]) * 1 + (2 - O1[1]) * 2
cub(nulo(dot) and nulo((1 - S5) + 2 * (S5 - 1) / 2),
    "Paso 4: (P − O₁)·(1, 2) = (1 − √5) + 2(√5 − 1)/2 = 0 (radio ⟂ tangente de dirección (1, 2))",
    "solucion", r"\overrightarrow{\mathrm{O}_1\mathrm{P}} \cdot (1, 2)")

# C₁ toca la parábola solo en P: (x − 2)² divide a la ecuación de intersección y el cociente no tiene raíces reales
inter = sp.Poly(sp.expand((x - O1[0])**2 + (f - O1[1])**2 - r1**2), x)
coc, resto = sp.div(inter, sp.Poly((x - 2)**2, x), domain=sp.QQ.algebraic_field(S5))
V.ok(resto.is_zero and coc.degree() == 2 and sp.discriminant(coc.as_expr(), x) < 0,
     "C₁ y la parábola: (x − 2)² divide a la ecuación de intersección y el cociente cuadrático no tiene raíces reales (único punto común P)")
# C₂ también es tangente a la parábola en P (solo se descarta por D)
inter2 = sp.expand((x - O2[0])**2 + (f - O2[1])**2 - r2**2)
V.ok(nulo(inter2.subs(x, 2)) and nulo(sp.diff(inter2, x).subs(x, 2)),
     "C₂ también es tangente a la parábola en P (raíz doble x = 2): solo la condición de D la descarta")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Método directo
tan_P = 2 * (x - 2) + 2
TP = sp.sqrt((2 - 1)**2 + (2 - 0)**2)
cub(sp.expand(tan_P - (2 * x - 2)) == 0 and sp.solve(tan_P, x) == [1] and TP == S5,
    "Directo: la tangente y = 2x − 2 corta al eje x en T(1, 0) y TP = √5",
    "solucion", r"La tangente en $\mathrm{P}$ es $y - 2 = 2(x - 2)$")
X_der, X_izq = 1 + S5, 1 - S5
cub(nulo((X_der - 1)**2 - 5) and nulo((X_izq - 1)**2 - 5) and X_izq < 0 < X_der,
    "Directo: TX = TP = √5 da X(1 ± √5, 0), con una abscisa negativa",
    "solucion", r"Desde $\mathrm{T}$ salen dos tangentes")
cub(X_izq < 0 and X_der > 0 and not en_D(X_izq, 1, 1),
    "Directo: el contacto X(1 − √5, 0) tiene abscisa negativa, fuera de D; se conserva X(1 + √5, 0)",
    "solucion", r"Como $C \subset D$")
r_dir = sp.solve(nor.subs(x, X_der), y)[0]
cub(nulo(r_dir - r1) and nulo((6 - (1 + S5)) / 2 - r1),
    "Directo: con x = 1 + √5 en x + 2y = 6, r = y = (5 − √5)/2",
    "solucion", r"El centro está en la vertical por $\mathrm{X}$")
V.ok(nulo(X_der - O1[0]) and nulo(r_dir - O1[1]),
     "Directo = general: el centro (1 + √5, (5 − √5)/2) es O₁")
cub(S5 > 2 and 1 + S5 > 3 > r1 and X_der > r_dir and en_D(X_der, r_dir, r_dir),
    "Directo: la abscisa del centro supera a r (1 + √5 > 3 > r₁) y la circunferencia está en D",
    "solucion", r"La circunferencia está en $D$: la abscisa del centro supera a $r$")

# Generalización a P(t, t²/2), t > 0
s = sp.sqrt(1 + t**2)
tan_t = t * (x - t) + t**2 / 2
T_t = sp.solve(tan_t, x)[0]
TP2_t = (t - T_t)**2 + (t**2 / 2)**2
cub(sp.expand(tan_t - (t * x - t**2 / 2)) == 0 and sp.simplify(T_t - t / 2) == 0
    and sp.simplify(TP2_t - t**2 * (1 + t**2) / 4) == 0 and sp.simplify(TP2_t - t**2 * s**2 / 4) == 0,
    "Generalización: tangente y = tx − t²/2, T(t/2, 0) y TP² = t²/4 + t⁴/4 = t²s²/4",
    "solucion", r"La tangente $y = tx - \dfrac{t^2}{2}$ corta")
X_t = T_t + t * s / 2
X_t2 = T_t - t * s / 2
cub(sp.simplify(X_t - t * (1 + s) / 2) == 0 and sp.simplify(X_t2 - t * (1 - s) / 2) == 0
    and all(float((t * (1 - s) / 2).subs(t, v)) < 0 for v in (0.01, 0.1, 1, 2, 30)) and sp.simplify(s**2 - 1 - t**2) == 0,
    "Generalización: X = t/2 + ts/2 y el otro candidato t/2 − ts/2 = t(1 − s)/2 es negativo porque s > 1",
    "solucion", r"Contacto con el eje en $\mathrm{X}")
nor_t = -(1 / t) * (x - t) + t**2 / 2
r_t = sp.simplify(nor_t.subs(x, X_t))
cub(sp.simplify(r_t - (t**2 + 1 - s) / 2) == 0 and sp.simplify(r_t - (s**2 - s) / 2) == 0
    and sp.simplify((X_t - t) - t * (s - 1) / 2) == 0
    and sp.simplify(t**2 / 2 - (s - 1) / 2 - r_t) == 0,
    "Generalización: normal en P y r = t²/2 − (s − 1)/2 = (t² + 1 − s)/2 = (s² − s)/2",
    "solucion", r"La normal en $\mathrm{P}$ es $y - \dfrac{t^2}{2}")
cub(s.subs(t, 2) == S5 and nulo(r_t.subs(t, 2) - r1),
    "Generalización: t = 2 da s = √5 y r = (5 − √5)/2",
    "solucion", r"Con $t = 2$ es $s = \sqrt{5}$")
h_t = X_t
dif_real = sp.expand((1 + t**2) * (t + 1)**2 - (t**2 - t + 1)**2)
cub(sp.expand(dif_real - t * (4 * t**2 - t + 4)) == 0 and sp.discriminant(4 * t**2 - t + 4, t) == -63
    and all(float((h_t - r_t).subs(t, v)) > 0 for v in (0.01, 0.3, 1, 2, 5, 40))
    and sp.simplify((h_t - r_t) - (s * (t + 1) - (t**2 - t + 1)) / 2) == 0
    and all(en_D(float(h_t.subs(t, v)), float(r_t.subs(t, v)), float(r_t.subs(t, v))) for v in (0.2, 1, 2, 7)),
    "Generalización: h − r > 0 ⇔ s(t + 1) > t² − t + 1, y (t² + 1)(t + 1)² − (t² − t + 1)² = t(4t² − t + 4) > 0",
    "solucion", r"La circunferencia está en $D$ para todo $t > 0$")
V.ok(sp.limit(r_t, t, 0, "+") == 0 and sp.limit(r_t, t, sp.oo) == sp.oo
     and all(float(r_t.subs(t, v)) < float(r_t.subs(t, w)) for v, w in ((0.1, 0.5), (0.5, 2), (2, 9))),
     "Generalización: r crece con t, r → 0 cuando t → 0⁺ y r → ∞ cuando t → ∞ (frase final del apartado)")

# La matemática detrás: r = TP·tan(φ/2)
theta = sp.atan(2)
tan_h = (sp.sqrt(1 + 2**2) - 1) / 2
cub(sp.tan(theta) == 2 and 0 < theta < sp.pi / 2,
    "Matemática detrás: el ángulo agudo θ entre ℓ y el eje cumple tan θ = 2",
    "solucion", r"El ángulo agudo $\theta$ entre")
cub(nulo(sp.tan(theta / 2) - tan_h) and nulo(tan_h - (S5 - 1) / 2),
    "Matemática detrás: tan(θ/2) = (√(1 + tan²θ) − 1)/tan θ = (√5 − 1)/2",
    "solucion", r"\tan\dfrac{\theta}{2} = \dfrac{\sqrt{1 + \tan^2\theta} - 1}{\tan\theta}")
cub(nulo(S5 * tan_h - r1) and nulo(S5 * sp.tan(theta / 2) - r1),
    "Matemática detrás: r₁ = TP·tan(θ/2) = √5(√5 − 1)/2 = (5 − √5)/2",
    "solucion", r"r_1 = \mathrm{TP}\,\tan\dfrac{\theta}{2}")
cub(nulo(sp.tan((sp.pi - theta) / 2) - 1 / sp.tan(theta / 2)) and nulo(S5 * sp.tan((sp.pi - theta) / 2) - S5 / tan_h),
    "Matemática detrás: r₂ = TP·tan((π − θ)/2) = √5/tan(θ/2), con tan((π − θ)/2) = 1/tan(θ/2)",
    "solucion", r"r_2}{= \mathrm{TP}\,\tan\dfrac{\pi - \theta}{2}")
cub(nulo(S5 / tan_h - S5 * (S5 + 1) / 2) and nulo(S5 * (S5 + 1) / 2 - r2) and nulo(2 / (S5 - 1) - (S5 + 1) / 2)
    and nulo(S5 * sp.tan((sp.pi - theta) / 2) - r2),
    "Matemática detrás: √5/tan(θ/2) = √5(√5 + 1)/2 = (5 + √5)/2 = r₂, con 2/(√5 − 1) = (√5 + 1)/2",
    "solucion", r"\Sig{= \sqrt{5} \cdot \dfrac{\sqrt{5} + 1}{2}")
# El centro de C₁ está en la bisectriz del ángulo agudo en T y el de C₂ en la del suplementario
dir_tan = (1 / S5, 2 / S5)


def coseno(a_, b_):
    return (a_[0] * b_[0] + a_[1] * b_[1]) / (sp.sqrt(a_[0]**2 + a_[1]**2) * sp.sqrt(b_[0]**2 + b_[1]**2))


v1 = (O1[0] - 1, O1[1])
v2 = (O2[0] - 1, O2[1])
V.ok(nulo(coseno(v1, (1, 0)) - coseno(v1, dir_tan)) and nulo(coseno(v2, (-1, 0)) - coseno(v2, dir_tan))
     and coseno(v1, (1, 0)) > 0 and coseno(v2, (-1, 0)) > 0,
     "Matemática detrás: O₁ está en la bisectriz del ángulo agudo en T y O₂ en la del suplementario (equidistan de las dos rectas)")

# Remisiones al corpus (Discusión, «Problemas con el mismo esquema»)
PROBS = {q["id"]: q for q in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
tt = sp.Symbol("tt", positive=True)
cen = (0, tt**2 + sp.Rational(1, 2))
nor_18 = cen[1] - tt**2 + (cen[0] - tt) / (2 * tt)       # y − t² = −(x − t)/(2t) evaluado en el centro
V.ok(sp.simplify(nor_18) == 0
     and sp.simplify((cen[0] - tt)**2 + (cen[1] - tt**2)**2 - (tt**2 + sp.Rational(1, 4))) == 0
     and PROBS["B2018-2"]["clave"].replace(" ", "").startswith(r"0|t^{2}+\dfrac{1}{2}|\sqrt{t^{2}+\dfrac{1}{4}}".replace(" ", ""))
     and "tangent to the parabola" in PROBS["B2018-2"]["enunciado"],
     "cita B2018-2: el centro (a, b) de su clave está en la normal en (t, t²) y r es la distancia al punto de contacto")
V.ok((4 - 1)**2 + 3**2 - 5 == 13 and (4**2 + 3**2 - 2 * 4 - 4) == 13 and PROBS["B2008-1-4"]["clave"].replace(" ", "") == r"\sqrt{13}"
     and "passes through" in PROBS["B2008-1-4"]["enunciado"] and "length" in PROBS["B2008-1-4"]["enunciado"],
     "cita B2008-1-4: pide la longitud de la tangente desde un punto exterior; √(CP² − r²) = valor de la ecuación en P, y coincide con su clave")
rr_ = sp.Symbol("rr", positive=True)
V.ok(sp.simplify(1 + rr_**2 - 2 * rr_ * sp.cos(sp.pi / 3) - (rr_**2 - rr_ + 1)) == 0
     and 180 - 120 == 60
     and PROBS["B2014-2"]["clave"].replace(" ", "").startswith(r"\sqrt{r^2-r+1}")
     and "120" in PROBS["B2014-2"]["enunciado"] and "tangent" in PROBS["B2014-2"]["enunciado"],
     "cita B2014-2: con 120° entre tangentes y 60° entre radios, la ley de cosenos da d² = r² − r + 1 (clave oficial)")

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
V.ok(all(z > 0 for z in rs) and casi(r2, 3.62) and nulo(rs[1] - r2) and nulo(rs[0] - r1),
     "Trampa: r² − 5r + 5 = 0 tiene dos raíces positivas, (5 ± √5)/2, y la mayor es ≈ 3.62")
V.ok(nulo(O2[0] - (1 - S5)) and O2[0] < 0 and (O2[0] - r2) < 0 and not en_D(O2[0], O2[1], r2),
     "Trampa: r₂ tiene centro (1 − √5, r₂), de abscisa negativa; su punto de contacto con el eje x es 1 − √5 < 0 y llega hasta x = h − r₂ < 0")
V.ok(2 < S5 < 3 and r1 < 2 < r2 and O1[0] > 0 > O2[0] and en_D(O1[0], O1[1], r1) and not en_D(O2[0], O2[1], r2),
     "Trampa: como 2 < √5 < 3, r₁ < 2 < r₂, y la abscisa 6 − 2r es positiva para r₁ y negativa para r₂")
V.ok(sp.solve(sp.Ge(6 - 2 * r, r), r) == sp.Le(r, 2)
     and all((hh >= rr) == en_D(hh, rr, rr) for hh in (0.5, 1, 3) for rr in (0.5, 1, 2)),
     "Trampa: h ≥ r equivale a r ≤ 2 con h = 6 − 2r, y h ≥ r es la condición de estar en x ≥ 0")
# Regla 1: la normal a y = f(x) en a tiene pendiente −1/f′(a) si f′(a) ≠ 0 y es vertical si f′(a) = 0
V.ok(all(sp.Matrix([1, mm]).dot(sp.Matrix([mm, -1])) == 0 and sp.Rational(-1) / mm * mm == -1 for mm in (2, -sp.Rational(1, 4), 3))
     and sp.Matrix([1, 0]).dot(sp.Matrix([0, 1])) == 0,
     "Regla 1: la normal de pendiente −1/m es perpendicular a la tangente de pendiente m ≠ 0, y con m = 0 (tangente horizontal) la normal es vertical")
# Regla 3: el primer cuadrante exige h ≥ r y k ≥ r
V.ok(all(en_D(hh, kk, rr) == (hh >= rr and kk >= rr) for hh in (0.5, 1, 2) for kk in (0.5, 1, 2) for rr in (0.5, 1, 2)),
     "Regla 3: una circunferencia de centro (h, k) y radio r está en el primer cuadrante si y solo si h ≥ r y k ≥ r")

# =============================================================================================
# 4. Figura de la solución (figuras/solucion.tex)
# =============================================================================================
fig = (AQUI / "figuras" / "solucion.tex").read_text(encoding="utf-8")
pts = {(float(a), float(b)) for a, b in re.findall(r"axis cs:(-?[\d.]+),(-?[\d.]+)", fig)}


def en_fig(px, py):
    return any(abs(a - float(px)) < 6e-6 and abs(b - float(py)) < 6e-6 for a, b in pts)


ventana = {kk: float(vv) for kk, vv in re.findall(r"(xmin|xmax|ymin|ymax)=(-?[\d.]+)", fig)}
V.ok(all(ventana["xmin"] <= a <= ventana["xmax"] and ventana["ymin"] <= b <= ventana["ymax"] for a, b in pts)
     and ventana["xmax"] > float(O1[0] + r1) and ventana["ymin"] < 0 and ventana["xmin"] < 0
     and ventana["ymax"] > float(f.subs(x, 2.7)) and ventana["xmin"] <= -0.2,
     "figura: todos los puntos están dentro de la ventana y esta contiene la circunferencia y la parábola dibujada")
V.ok(en_fig(2, 2) and en_fig(1, 0) and en_fig(O1[0], 0) and en_fig(O1[0], O1[1]),
     "figura: P(2, 2), T(1, 0), X(1 + √5, 0) y O(1 + √5, (5 − √5)/2) con sus valores exactos (5 decimales)")
m_rad = re.search(r"axis cs:3\.23607,1\.38197\) circle\[radius=([\d.]+)mm\]", fig)
V.ok(m_rad is not None and abs(float(m_rad.group(1)) - float(r1) * 6.8) < 0.01 and "x=6.8mm, y=6.8mm" in fig,
     "figura: la circunferencia tiene radio r₁ × 6.8 mm ≈ 9.4 mm con escala isométrica 6.8 mm")
u_t = (1 / S5, 2 / S5)
n_ = (2 / S5, -1 / S5)
a_ang = sp.Rational(1, 5)
pA1 = (2 - a_ang * u_t[0], 2 - a_ang * u_t[1])
pA2 = (pA1[0] + a_ang * n_[0], pA1[1] + a_ang * n_[1])
pA3 = (2 + a_ang * n_[0], 2 + a_ang * n_[1])
V.ok(all(en_fig(sp.N(c[0], 7), sp.N(c[1], 7)) for c in (pA1, pA2, pA3)),
     "figura: marca de ángulo recto en P con lado 0.2 (tangente de dirección (1, 2), normal de dirección (2, −1))")
V.ok(nulo((O1[0] - 2) * n_[1] - (O1[1] - 2) * n_[0]) and "(axis cs:2,2) -- (axis cs:3.23607,1.38197)" in fig,
     "figura: el segmento PO dibujado tiene la dirección de la normal (2, −1)/√5")
V.ok("{2*x - 2}" in fig and "domain=1:2.75" in fig and "{x^2/2}" in fig and "domain=0:2.7" in fig
     and f.subs(x, 2.7) < ventana["ymax"] and (2 * 2.75 - 2) < ventana["ymax"],
     "figura: tangente y = 2x − 2 (de T a x = 2.75) y parábola y = x²/2 (hasta x = 2.7) dentro de la ventana")
V.ok(en_fig(float(O1[0]) - 0.19, 0) and en_fig(float(O1[0]) - 0.19, 0.19) and en_fig(float(O1[0]), 0.19),
     "figura: marca de ángulo recto en X con lado 0.19")

# =============================================================================================
# 5. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
resp_tex = (AQUI / "respuestas.tex").read_text(encoding="utf-8")
claves_todas = [q["clave"].replace(" ", "").replace(r"\dfrac", r"\frac") for q in PROBS.values()]
prac_resp = [r"2-\sqrt{2}", r"10-4\sqrt{5}", r"\frac{17-4\sqrt{17}}{2}"]
V.ok(all(not any(p in c for c in claves_todas) for p in prac_resp)
     and all(abs(float(v) - float(r1)) > 1e-3 for v in (2 - sp.sqrt(2), 10 - 4 * S5, (17 - 4 * sp.sqrt(17)) / 2)),
     "prácticas: ninguna respuesta aparece en las claves de los 125 oficiales ni coincide con (5 − √5)/2")


def resolver(fx, P_, eje):
    """Circunferencia en D tangente a y = f(x) en P_ y al eje ('x' o 'y'), con incógnitas (h, k, r) y las dos
    ramas |centro − eje| = r. Devuelve (buenas, malas): cada una es (r, (h, k))."""
    px, py = P_
    m = sp.diff(fx, x).subs(x, px)
    sols_todas = []
    for signo in (1, -1):
        eq_eje = sp.Eq(k if eje == "x" else h, signo * r)
        sist = [eq_eje, sp.Eq((h - px) * 1 + (k - py) * m, 0), sp.Eq((h - px)**2 + (k - py)**2, r**2)]
        for sol in sp.solve(sist, [h, k, r], dict=True):
            if sol[r].is_positive:
                sols_todas.append((sp.simplify(sol[r]), (sp.simplify(sol[h]), sp.simplify(sol[k]))))
    buenas = [c for c in sols_todas if en_D(c[1][0], c[1][1], c[0])]
    malas = [c for c in sols_todas if not en_D(c[1][0], c[1][1], c[0])]
    return buenas, malas


def toca_solo_en_P(fx, cen_, rr, px):
    """La curva y la circunferencia solo comparten el punto de abscisa px (raíces reales de la intersección)."""
    p_ = sp.Poly(sp.expand(((x - cen_[0])**2 + (fx - cen_[1])**2 - rr**2) * (x**2 if fx.has(1 / x) else 1)), x)
    raices_ = p_.nroots(n=30, maxsteps=200)
    reales = [z for z in raices_ if abs(sp.im(z)) < 1e-8]
    return len(reales) >= 1 and all(abs(sp.re(z) - px) < 1e-6 for z in reales)


# ---- Gemela: y = x²/4 en (2, 1), eje x
fg = x**2 / 4
bg, mg = resolver(fg, (2, 1), "x")
cub(sp.diff(fg, x) == x / 2 and sp.diff(fg, x).subs(x, 2) == 1 and -1 / sp.diff(fg, x).subs(x, 2) == -1,
    "gemela: f′(x) = x/2, f′(2) = 1: tangente de pendiente 1",
    "respuestas", r"$f(x) = \dfrac{1}{4}x^2$, de donde")
cub(sp.expand((1 - (x - 2)) - (3 - x)) == 0 and sp.expand((y - 1 + (x - 2)).subs(y, 3 - x)) == 0,
    "gemela: la normal de pendiente −1 por (2, 1) es y − 1 = −(x − 2) ⇔ x + y = 3",
    "respuestas", r"La normal tiene pendiente $-1$")
cub(sp.solve(sp.Eq(h + r, 3), h) == [3 - r],
    "gemela: centro (h, r) con h + r = 3",
    "respuestas", r"El centro es $\mathrm{O}(h, r)$ con $h + r = 3$")
cub(sp.expand(((3 - r) - 2)**2 + (r - 1)**2 - r**2 - (2 * (r - 1)**2 - r**2)) == 0 and (3 - r) - 2 == 1 - r,
    "gemela: (h − 2)² + (r − 1)² = r² con h − 2 = 1 − r ⇔ 2(r − 1)² = r²",
    "respuestas", r"Como $h - 2 = 1 - r$")
cub(sp.expand(2 * (r - 1)**2 - r**2 - (r**2 - 4 * r + 2)) == 0
    and sorted(sp.solve(r**2 - 4 * r + 2, r), key=float) == [2 - sp.sqrt(2), 2 + sp.sqrt(2)] and 16 - 8 == 8,
    "gemela: r² − 4r + 2 = 0 con Δ = 8 y raíces 2 ± √2",
    "respuestas", r"r^2 - 4r + 2 = 0 \iff r = 2 \pm \sqrt{2}")
cub(sp.solve(sp.Ge(3 - r, r), r) == sp.Le(r, sp.Rational(3, 2)),
    "gemela: h ≥ r ⇔ 3 − r ≥ r ⇔ r ≤ 3/2",
    "respuestas", r"Contenida en $D$: \M{h \ge r \iff 3 - r \ge r")
cub(2 + sp.sqrt(2) > sp.Rational(3, 2) and 1 - sp.sqrt(2) < 0 and casi(2 + sp.sqrt(2), 3.41)
    and sp.simplify(3 - (2 + sp.sqrt(2)) - (1 - sp.sqrt(2))) == 0 and not en_D(1 - sp.sqrt(2), 2 + sp.sqrt(2), 2 + sp.sqrt(2)),
    "gemela: 2 + √2 ≈ 3.41 > 3/2 y su centro tiene abscisa 3 − r = 1 − √2 < 0",
    "respuestas", r"$2 + \sqrt{2} \approx 3.41 > \dfrac{3}{2}$")
cub(2 - sp.sqrt(2) <= sp.Rational(3, 2) and casi(2 - sp.sqrt(2), 0.59)
    and sp.simplify(3 - (2 - sp.sqrt(2)) - (1 + sp.sqrt(2))) == 0 and en_D(1 + sp.sqrt(2), 2 - sp.sqrt(2), 2 - sp.sqrt(2)),
    "gemela: 2 − √2 ≈ 0.59 ≤ 3/2 y su centro es (1 + √2, 2 − √2)",
    "respuestas", r"$2 - \sqrt{2} \approx 0.59 \le \dfrac{3}{2}$")
tang_g = 1 + (x - 2)
Tg = sp.solve(tang_g, x)[0]
cub(sp.expand(tang_g - (x - 1)) == 0 and Tg == 1 and sp.sqrt((2 - Tg)**2 + 1**2) == sp.sqrt(2)
    and nulo(3 - (Tg + sp.sqrt(2)) - (2 - sp.sqrt(2))),
    "gemela (directo): tangente y = x − 1 corta al eje en T(1, 0), TP = √2, X(1 + √2, 0) y r = 3 − (1 + √2) = 2 − √2",
    "respuestas", r"Comprobación con tangentes iguales: la tangente $y = x - 1$")
V.ok(len(bg) == 1 and len(mg) == 1 and nulo(bg[0][0] - (2 - sp.sqrt(2))) and nulo(mg[0][0] - (2 + sp.sqrt(2)))
     and nulo(bg[0][1][0] - (1 + sp.sqrt(2))) and toca_solo_en_P(fg, bg[0][1], bg[0][0], 2),
     "gemela: resolución independiente: una circunferencia válida (r = 2 − √2) y otra fuera de D; toca la parábola solo en P")
V.ok(r"\Valor{1}{$2 - \sqrt{2}$}" in resp_tex and nulo(mg[0][1][0] - (1 - sp.sqrt(2))) and mg[0][1][0] < 0
     and nulo(mg[0][0] - (2 + sp.sqrt(2))),
     "gemela: respuesta impresa 2 − √2; «Si se obtuvo 2 + √2»: el centro (1 − √2, 2 + √2) tiene abscisa negativa")

# ---- Variación: la misma parábola y P(2, 2), eje y
bv, mv = resolver(f, (2, 2), "y")
cub(sp.expand(nor - (x + 2 * y - 6)) == 0 and m_tan == 2,
    "variación: f′(2) = 2 y la normal en P(2, 2) es x + 2y = 6",
    "respuestas", r"La normal en $\mathrm{P}(2, 2)$ es $x + 2y = 6$")
cub(sp.solve(sp.Eq(r + 2 * k, 6), k) == [(6 - r) / 2],
    "variación: centro (r, k) con r + 2k = 6",
    "respuestas", r"El centro es $\mathrm{O}(r, k)$")
cub(sp.expand((6 - r) / 2 - 2 - (2 - r) / 2) == 0
    and sp.expand(((r - 2)**2 + ((2 - r) / 2)**2 - r**2) * 4 - (5 * (r - 2)**2 - 4 * r**2)) == 0,
    "variación: (r − 2)² + ((2 − r)/2)² = r² ⇔ 5(r − 2)² = 4r²",
    "respuestas", r"Como $k - 2 = \dfrac{2 - r}{2}$")
cub(sp.expand(5 * (r - 2)**2 - 4 * r**2 - (r**2 - 20 * r + 20)) == 0
    and sorted(sp.solve(r**2 - 20 * r + 20, r), key=float) == [10 - 4 * S5, 10 + 4 * S5] and 100 - 20 == 80,
    "variación: r² − 20r + 20 = 0 con Δ/4 = 80 y raíces 10 ± 4√5",
    "respuestas", r"r^2 - 20r + 20 = 0 \iff r = 10 \pm 4\sqrt{5}")
cub(sp.solve(sp.Ge((6 - r) / 2, r), r) == sp.Le(r, 2),
    "variación: k ≥ r ⇔ (6 − r)/2 ≥ r ⇔ r ≤ 2",
    "respuestas", r"Contenida en $D$: \M{k \ge r")
cub(10 + 4 * S5 > 2 and casi(10 + 4 * S5, 18.94) and nulo((6 - (10 + 4 * S5)) / 2 - (-2 - 2 * S5)) and -2 - 2 * S5 < 0
    and not en_D(10 + 4 * S5, -2 - 2 * S5, 10 + 4 * S5),
    "variación: 10 + 4√5 ≈ 18.94 > 2 y su ordenada k = −2 − 2√5 < 0",
    "respuestas", r"$10 + 4\sqrt{5} \approx 18.94 > 2$")
cub(10 - 4 * S5 <= 2 and casi(10 - 4 * S5, 1.06) and nulo((6 - (10 - 4 * S5)) / 2 - (2 * S5 - 2))
    and 2 * S5 - 2 >= 10 - 4 * S5 and en_D(10 - 4 * S5, 2 * S5 - 2, 10 - 4 * S5),
    "variación: 10 − 4√5 ≈ 1.06 ≤ 2 y su centro es (10 − 4√5, 2√5 − 2) con k ≥ r",
    "respuestas", r"$10 - 4\sqrt{5} \approx 1.06 \le 2$")
tan_v = 2 * (x - 2) + 2
Tv = tan_v.subs(x, 0)
TPv = sp.sqrt((2 - 0)**2 + (2 - Tv)**2)
Yv = Tv + TPv
V.ok(Tv == -2 and TPv == 2 * S5 and nulo(Yv - (2 * S5 - 2)) and nulo(6 - 2 * (2 * S5 - 2) - (10 - 4 * S5)),
     "variación (directo): la tangente y = 2x − 2 corta al eje y en T(0, −2), TP = 2√5, Y(0, 2√5 − 2) y r = x = 6 − 2(2√5 − 2) = 10 − 4√5",
     en=("respuestas", r"Comprobación con tangentes iguales: la tangente $y = 2x - 2$"))
V.ok(len(bv) == 1 and len(mv) == 1 and nulo(bv[0][0] - (10 - 4 * S5)) and nulo(bv[0][1][1] - (2 * S5 - 2))
     and toca_solo_en_P(f, bv[0][1], bv[0][0], 2),
     "variación: resolución independiente: única circunferencia válida r = 10 − 4√5 y toca la parábola solo en P")
V.ok(r"\Respuesta{$10 - 4\sqrt{5}$}" in resp_tex and nulo(mv[0][0] - (10 + 4 * S5)) and mv[0][1][1] < 0,
     "variación: respuesta impresa 10 − 4√5; «Si se obtuvo 10 + 4√5»: ordenada del centro negativa, la circunferencia cruza el eje x")

# ---- Transferencia: y = 1/x en (2, 1/2), eje x
ft = 1 / x
bt, mt = resolver(ft, (2, sp.Rational(1, 2)), "x")
rt_ok = (17 - 4 * sp.sqrt(17)) / 2
rt_mal = (17 + 4 * sp.sqrt(17)) / 2
cub(sp.diff(ft, x) == -1 / x**2 and sp.diff(ft, x).subs(x, 2) == -sp.Rational(1, 4),
    "transferencia: f′(x) = −1/x², f′(2) = −1/4",
    "respuestas", r"$f(x) = \dfrac{1}{x}$, de donde")
cub(-1 / sp.diff(ft, x).subs(x, 2) == 4 and sp.expand(sp.Rational(1, 2) + 4 * (x - 2) - (4 * x - sp.Rational(15, 2))) == 0,
    "transferencia: normal de pendiente 4: y − 1/2 = 4(x − 2) ⇔ y = 4x − 15/2",
    "respuestas", r"La normal tiene pendiente $4$")
cub(sp.solve(sp.Eq(r, 4 * h - sp.Rational(15, 2)), h) == [(2 * r + 15) / 8],
    "transferencia: centro (h, r) con r = 4h − 15/2 ⇒ h = (2r + 15)/8",
    "respuestas", r"El centro es $\mathrm{O}(h, r)$, con $r = 4h")
hh_t = (2 * r + 15) / 8
cub(sp.expand(hh_t - 2 - (2 * r - 1) / 8) == 0 and sp.expand(r - sp.Rational(1, 2) - (2 * r - 1) / 2) == 0
    and sp.expand((hh_t - 2)**2 + (r - sp.Rational(1, 2))**2 - sp.Rational(17, 64) * (2 * r - 1)**2) == 0
    and sp.Rational(1, 64) + sp.Rational(1, 4) == sp.Rational(17, 64),
    "transferencia: (h − 2)² + (r − 1/2)² = (2r − 1)²(1/64 + 1/4) = (17/64)(2r − 1)², igualado a r²",
    "respuestas", r"Como $h - 2 = \dfrac{2r - 1}{8}$")
cub(sp.expand(17 * (4 * r**2 - 4 * r + 1) - 64 * r**2 - (4 * r**2 - 68 * r + 17)) == 0
    and sp.expand(17 * (2 * r - 1)**2 - 64 * r**2 - (4 * r**2 - 68 * r + 17)) == 0,
    "transferencia: 17(2r − 1)² = 64r² ⇔ 4r² − 68r + 17 = 0",
    "respuestas", r"17(2r - 1)^2 = 64r^2 \iff 4r^2 - 68r + 17 = 0")
cub(68**2 - 4 * 4 * 17 == 4352 == 16**2 * 17
    and sorted(sp.solve(4 * r**2 - 68 * r + 17, r), key=float) == [rt_ok, rt_mal]
    and nulo((68 - 16 * sp.sqrt(17)) / 8 - rt_ok) and nulo((68 + 16 * sp.sqrt(17)) / 8 - rt_mal),
    "transferencia: r = (68 ± √4352)/8 = (17 ± 4√17)/2",
    "respuestas", r"r = \dfrac{68 \pm \sqrt{4352}}{8}")
cub(sp.solve(sp.Ge(hh_t, r), r) == sp.Le(r, sp.Rational(5, 2)),
    "transferencia: h ≥ r ⇔ (2r + 15)/8 ≥ r ⇔ r ≤ 5/2",
    "respuestas", r"Contenida en $D$: \M{h \ge r \iff \dfrac{2r + 15}{8}")
cub(rt_mal > sp.Rational(5, 2) and casi(rt_mal, 16.75, 6e-3) and casi(hh_t.subs(r, rt_mal), 6.06)
    and nulo(hh_t.subs(r, rt_mal) - (4 + sp.sqrt(17) / 2)) and hh_t.subs(r, rt_mal) < rt_mal
    and not en_D(hh_t.subs(r, rt_mal), rt_mal, rt_mal),
    "transferencia: (17 + 4√17)/2 ≈ 16.75 > 5/2 y su centro tiene abscisa 4 + √17/2 ≈ 6.06 < r",
    "respuestas", r"$\dfrac{17 + 4\sqrt{17}}{2} \approx 16.75 > \dfrac{5}{2}$")
cub(rt_ok <= sp.Rational(5, 2) and casi(rt_ok, 0.25) and nulo(hh_t.subs(r, rt_ok) - (4 - sp.sqrt(17) / 2))
    and casi(hh_t.subs(r, rt_ok), 1.94) and hh_t.subs(r, rt_ok) >= rt_ok and en_D(hh_t.subs(r, rt_ok), rt_ok, rt_ok),
    "transferencia: (17 − 4√17)/2 ≈ 0.25 ≤ 5/2 y su centro tiene abscisa 4 − √17/2 ≈ 1.94 ≥ r",
    "respuestas", r"$\dfrac{17 - 4\sqrt{17}}{2} \approx 0.25 \le \dfrac{5}{2}$")
V.ok(len(bt) == 1 and len(mt) == 1 and nulo(bt[0][0] - rt_ok) and nulo(mt[0][0] - rt_mal)
     and toca_solo_en_P(ft, bt[0][1], bt[0][0], 2),
     "transferencia: resolución independiente: única circunferencia válida r = (17 − 4√17)/2 y toca la hipérbola solo en P")
Tt = sp.solve(sp.Rational(1, 2) - sp.Rational(1, 4) * (x - 2), x)[0]
TPt = sp.sqrt((2 - Tt)**2 + sp.Rational(1, 4))
contacto_menor, contacto_mayor = Tt - TPt, Tt + TPt
V.ok(Tt == 4 and TPt == sp.sqrt(17) / 2 and contacto_mayor > contacto_menor > 0
     and nulo(sp.Rational(1, 2) + 4 * (contacto_menor - 2) - rt_ok)
     and nulo(sp.Rational(1, 2) + 4 * (contacto_mayor - 2) - rt_mal)
     and contacto_menor >= rt_ok and contacto_mayor < rt_mal,
     "transferencia: T(4, 0), TP = √17/2; ambos contactos con el eje son positivos y solo el menor cumple h ≥ r",
     en=[("respuestas:transferencia", "Comprobación con tangentes iguales:"),
         ("respuestas:transferencia", "Los contactos con el eje"),
         ("respuestas:transferencia", "El signo de $h$ no descarta")])
V.ok(r"\Respuesta{$\dfrac{17 - 4\sqrt{17}}{2}$}" in resp_tex and nulo(mt[0][0] - rt_mal) and mt[0][1][0] < mt[0][0],
     "transferencia: respuesta impresa (17 − 4√17)/2; «Si se obtuvo (17 + 4√17)/2»: la circunferencia cruza el eje y (h < r)")

# Combinada: distancias desde dos puntos exteriores y corte de intervalos.
parametro = sp.Symbol("parametro", real=True)
radio = sp.Integer(4)
pto_p = sp.Point(-1, 10)
pto_q = sp.Point(8, 13)
centro = sp.Point(parametro, 4)
distancias2 = [sp.expand(centro.distance(punto)**2) for punto in (pto_p, pto_q)]
longitudes2 = [distancia2 - radio**2 for distancia2 in distancias2]
cotas2 = [(2 * sp.sqrt(14))**2, (3 * sp.sqrt(10))**2]
V.ok(all(abs(punto.y - centro.y) > radio for punto in (pto_p, pto_q)),
     "combinada: las separaciones verticales superan el radio para todo h",
     en=("respuestas:combinada", r"La separación vertical del centro"))
V.ok(all(sp.expand(a - b) == 0 for a, b in zip(longitudes2, [(parametro + 1)**2 + 20, (parametro - 8)**2 + 65])),
     "combinada: la longitud al cuadrado de cada tangente es OP² − r²",
     en=("respuestas:combinada", r"L_P^2 ="))
intervalos = [sp.solve_univariate_inequality(L2 <= tope2, parametro, relational=False)
              for L2, tope2 in zip(longitudes2, cotas2)]
V.ok(intervalos[0] == sp.Interval(-7, 5), "combinada: la primera cota equivale a h en [−7,5]",
     en=("respuestas:combinada", r"(h + 1)^2 \le 36"))
V.ok(intervalos[1] == sp.Interval(3, 13), "combinada: la segunda cota equivale a h en [3,13]",
     en=("respuestas:combinada", r"(h - 8)^2 \le 25"))
solucion = intervalos[0].intersect(intervalos[1])
fronteras = [solucion.intersect(sp.solveset(L2 - tope2, parametro, domain=sp.S.Reals))
             for L2, tope2 in zip(longitudes2, cotas2)]
V.ok(solucion == sp.Interval(3, 5) and fronteras == [sp.FiniteSet(5), sp.FiniteSet(3)]
     and not {"[3,5]", r"3\lex\le5", "3|5", "5|3"}.intersection(claves_todas),
     "combinada: intersección [3,5], con la igualdad en P solo en 5 y en Q solo en 3",
     en=("respuestas:combinada", r"Las dos condiciones se cumplen en $[3,5]$"))
V.ok(all(sp.sqrt(d2.subs(parametro, 2)) - radio <= sp.sqrt(cota2) for d2, cota2 in zip(distancias2, cotas2))
     and longitudes2[1].subs(parametro, 2) == 101 > cotas2[1] and "$h = 2$ como admisible" in resp_tex,
     "combinada: restar el radio de la distancia al centro admite por error h=2")

# Los candidatos no siempre se reducen a uno por la restricción de cuadrante.
V.ok(all(sp.simplify(11 - 3*radio_original) > 0 for radio_original in (r1, r2))
     and all(nulo((7 - (11 - 2*rr))**2 + (2 - rr)**2 - rr**2) for rr in (r1, r2)),
     "tras trasladar la parábola y el punto 5 unidades a la derecha, las dos circunferencias siguen siendo tangentes y ambas están en D")
radio_horizontal = sp.Symbol("radio_horizontal", positive=True)
V.ok(sp.diff(-(x-3)**2, x).subs(x, 3) == 0
     and all(en_D(3, rh, rh) for rh in (sp.Integer(1), sp.Integer(2)))
     and (sp.Point(3, radio_horizontal).distance(sp.Point(3, 0))) == radio_horizontal,
     "en P=(3,0) la tangencia horizontal puede coincidir con la del eje y no determina un único radio")

V.fin()
