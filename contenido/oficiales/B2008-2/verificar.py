"""Verificación de MEXT 2008 · Sección 2 (B2008-2).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de las figuras y las citas a otros problemas.
Modelo: contenido/oficiales/B2007-2/verificar.py.
"""
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
RAIZ = Path(__file__).resolve().parents[3]
filas = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}

s3, s7, s21 = sp.sqrt(3), sp.sqrt(7), sp.sqrt(21)
half = sp.Rational(1, 2)
x, y = V.simbolos("x y", positive=True)


# ---------------------------------------------------------------- utilidades de geometría
def dist(P, Q):
    return sp.sqrt(sp.simplify((P[0] - Q[0])**2 + (P[1] - Q[1])**2))


def angulo(P, V_, Q):
    """Ángulo PVQ en (0, pi)."""
    u = (P[0] - V_[0], P[1] - V_[1])
    w = (Q[0] - V_[0], Q[1] - V_[1])
    c = sp.simplify((u[0] * w[0] + u[1] * w[1]) / (dist(P, V_) * dist(V_, Q)))
    return sp.acos(c)


def shoelace(pts):
    n = len(pts)
    return sp.simplify(half * abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))))


def circuncentro(P, Q, Rr):
    x0, y0 = sp.symbols("x0 y0", real=True)
    sol = sp.solve([(x0 - P[0])**2 + (y0 - P[1])**2 - (x0 - Q[0])**2 - (y0 - Q[1])**2,
                    (x0 - P[0])**2 + (y0 - P[1])**2 - (x0 - Rr[0])**2 - (y0 - Rr[1])**2], [x0, y0], dict=True)[0]
    return (sp.simplify(sol[x0]), sp.simplify(sol[y0]))


def tipo_triangulo(l1, l2, l3):
    a, b, c = sorted([l1**2, l2**2, l3**2])
    d = sp.simplify(a + b - c)
    return "recto" if d == 0 else ("agudo" if d > 0 else "obtuso")


def es_identidad(expr, simbolos, n=12, positivos=True):
    """Identidad trigonométrica/algebraica: simplificación y, si no basta, muestreo numérico exacto en 12 puntos."""
    if sp.simplify(expr) == 0:
        return True
    rnd = random.Random(2008)
    for _ in range(n):
        sub = {s: sp.Rational(rnd.randint(1, 40), rnd.randint(1, 12)) for s in simbolos}
        if abs(sp.N(expr.subs(sub), 30)) > 1e-20:
            return False
    return True


def area_cuadrilatero_D(P_A, P_B, P_C, O_, R_, tt):
    D = (O_[0] + R_ * sp.cos(tt), O_[1] + R_ * sp.sin(tt))
    return sp.Abs(half * sum(P[0] * Q[1] - Q[0] * P[1] for P, Q in [(P_A, P_B), (P_B, P_C), (P_C, D), (D, P_A)]))


def maximo_en_arco(P_A, P_B, P_C, O_, R_, lado_opuesto_a_B=True, n=200001):
    """Máximo numérico del área de ABCD con D recorriendo el arco AC que no contiene a B."""
    tt = sp.Symbol("tt", real=True)
    f = sp.lambdify(tt, area_cuadrilatero_D(P_A, P_B, P_C, O_, R_, tt), "numpy")
    tA = float(sp.atan2(P_A[1] - O_[1], P_A[0] - O_[0]))
    tC = float(sp.atan2(P_C[1] - O_[1], P_C[0] - O_[0]))
    tB = float(sp.atan2(P_B[1] - O_[1], P_B[0] - O_[0]))
    lo, hi = sorted([tA, tC])
    # el arco AC que no contiene a B: el que no contiene el ángulo tB
    if lo < tB < hi:
        grid = np.concatenate([np.linspace(hi + 1e-6, np.pi, n // 2), np.linspace(-np.pi, lo - 1e-6, n // 2)])
    else:
        grid = np.linspace(lo + 1e-6, hi - 1e-6, n)
    val = f(grid)
    return float(val.max()), float(grid[val.argmax()])


# ================================================================ 1. Solución del oficial
AB, BC, B_ang = sp.Integer(5), sp.Integer(4), sp.pi / 3
AC2 = AB**2 + BC**2 - 2 * AB * BC * sp.cos(B_ang)
AC = sp.sqrt(AC2)
V.ok(BC == 4 and AB == 5, "(1) datos de la solución: a = BC = 4 y c = AB = 5, con B = 60°",
     en=("solucion", r"Sean $a = \mathrm{BC} = 4$ y $c = \mathrm{AB} = 5$"))
V.igual(AC2, 21, "(1) ley de cosenos: AC² = 16 + 25 − 20 = 21")
V.confirmar("solucion", "AC", AC)
R_ = AC / (2 * sp.sin(B_ang))
V.igual(R_, s7, "(2) ley de senos: R = AC/(2 sin 60°) = √7")
V.confirmar("solucion", "R", R_)
V.ok(sp.simplify(s21 / s3 - s7) == 0 and sp.sin(B_ang) == s3 / 2,
     "(2) sin 60° = √3/2 y √21/√3 = √7", en=("solucion", r"\sqrt{3}/2} = \dfrac{2\sqrt{21}}{\sqrt{3}}"))

# Coordenadas exactas: A(0, 0), C(√21, 0), B(5√21/7, 10√7/7); centro O(√21/2, √7/2); D(√21/2, −√7/2)
A_ = (sp.Integer(0), sp.Integer(0))
C_ = (s21, sp.Integer(0))
B_ = (5 * s21 / 7, 10 * s7 / 7)
O_ = circuncentro(A_, B_, C_)
D_ = (s21 / 2, -s7 / 2)
V.ok(dist(A_, B_) == 5 and dist(B_, C_) == 4 and sp.simplify(angulo(A_, B_, C_) - sp.pi / 3) == 0 and dist(A_, C_) == s21,
     "coordenadas: AB = 5, BC = 4, ∠B = 60°, AC = √21")
V.ok(sp.simplify(O_[0] - s21 / 2) == 0 and sp.simplify(O_[1] - s7 / 2) == 0
     and all(sp.simplify(dist(O_, P) - s7) == 0 for P in (A_, B_, C_)),
     "coordenadas: el circuncentro es O(√21/2, √7/2) y el circunradio vale √7")
V.ok(tipo_triangulo(AB, BC, AC) == "agudo" and B_ang < sp.pi / 2 and 2 * B_ang < sp.pi
     and O_[1] > 0 and B_[1] > 0 and D_[1] < 0 and sp.simplify(dist(O_, D_) - s7) == 0,
     "(3) B = 60° < 90°: el arco AC que no contiene a B mide 2B = 120° < 180° (menor); O y B del mismo lado de AC, D del opuesto",
     en=("solucion", r"mide $2B = 120^\circ < 180^\circ$"))
V.ok(sp.simplify(angulo(A_, D_, C_) - 2 * sp.pi / 3) == 0 and sp.simplify(angulo(A_, B_, C_) + angulo(A_, D_, C_) - sp.pi) == 0
     and sp.simplify(sp.pi - B_ang - 2 * sp.pi / 3) == 0,
     "∠ADC = 180° − 60° = 120° (D = punto medio del arco menor; coordenadas)", en=("solucion", r"{= 180^\circ - B = 120^\circ}"))
S_ABC = half * AB * BC * sp.sin(B_ang)
V.igual(S_ABC, 5 * s3, "S(ABC) = (1/2)·4·5·sin 60° = 5√3", en=("solucion", r"fija: no depende de $\mathrm{D}$"))
V.ok(shoelace([A_, B_, C_, D_]) == shoelace([A_, B_, C_]) + shoelace([A_, C_, D_]) and shoelace([A_, B_, C_]) == 5 * s3,
     "S(ABCD) = S(ABC) + S(ACD) (A, B, C, D en orden convexo) y S(ABC) = 5√3",
     en=("solucion", r"S = S_{\mathrm{ABC}} + S_{\mathrm{ACD}}"))
V.ok(sp.simplify(half * x * y * sp.sin(2 * sp.pi / 3) - s3 / 4 * x * y) == 0,
     "S(ACD) = (1/2) x y sin 120° = (√3/4) x y", en=("solucion", r"S_{\mathrm{ACD}} = \dfrac{1}{2}xy\sin 120^\circ"))
V.ok(sp.simplify(x**2 + y**2 - 2 * x * y * sp.cos(2 * sp.pi / 3) - (x**2 + y**2 + x * y)) == 0 and AC2 == 21,
     "ley de cosenos en ACD con 120°: AC² = x² + y² + xy = 21",
     en=[("solucion", r"{= x^2 + y^2 - 2xy\cos 120^\circ}"), ("solucion", r"{= x^2 + y^2 + xy = 21}")])
V.ok(sp.simplify((x**2 + y**2 + x * y) - 3 * x * y - (x - y)**2) == 0,
     "x² + y² + xy − 3xy = (x − y)² ≥ 0: 21 ≥ 3xy, es decir, xy ≤ 7, con igualdad si y solo si x = y",
     en=("solucion", r"21 = x^2 + y^2 + xy \ge 2xy + xy = 3xy"))
V.ok(sp.solve(sp.Eq(3 * x**2, 21), x) == [s7] and sp.simplify(2 * R_ * sp.sin(sp.pi / 6) - s7) == 0
     and sp.simplify(dist(A_, D_) - s7) == 0 and sp.simplify(dist(C_, D_) - s7) == 0
     and sp.simplify(angulo(A_, B_, D_) - sp.pi / 6) == 0 and sp.simplify(angulo(D_, B_, C_) - sp.pi / 6) == 0,
     "x = y = √7; el punto medio del arco cumple AD = DC = 2R sin 30° = √7 con ∠ABD = ∠DBC = 30°",
     en=("solucion", r"$x = y = \sqrt{7}$. El punto medio del arco"))
S_ACD_max = s3 / 4 * 7
V.igual(S_ACD_max, 7 * s3 / 4, "S(ACD) ≤ (√3/4)·7 = 7√3/4", en=("solucion", r"\le \dfrac{\sqrt{3}}{4} \cdot 7 = \dfrac{7\sqrt{3}}{4}"))
S_max = S_ABC + S_ACD_max
V.igual(S_max, 27 * s3 / 4, "S_max = 5√3 + 7√3/4 = 27√3/4", en=("solucion", r"S_{\max}}{= 5\sqrt{3} + \dfrac{7\sqrt{3}}{4}"))
# Confirmación independiente del máximo: D recorre el arco menor AC y se maximiza el área del cuadrilátero por el lazo
mx, t_mx = maximo_en_arco(A_, B_, C_, O_, s7)
V.ok(abs(mx - float(27 * s3 / 4)) < 1e-6 and abs(t_mx + np.pi / 2) < 1e-3,
     "barrido numérico: el área de ABCD sobre el arco menor tiene su máximo 27√3/4 ≈ 11.691 en el punto medio del arco (t = −π/2)")
V.clave([AC, R_, S_max])

# ================================================================ 2. Discusión, Trampa
# Generalización: S_max = (a + c)² tan(β/2) / 4, con b² = a² + c² − 2ac cos β
a, c, bsq = V.simbolos("a c bsq", positive=True)
beta = sp.Symbol("beta", positive=True)
b2 = a**2 + c**2 - 2 * a * c * sp.cos(beta)
tan2 = sp.tan(beta / 2)
V.ok(sp.simplify(x**2 + y**2 + 2 * x * y * sp.cos(beta) - 2 * x * y * (1 + sp.cos(beta)) - (x - y)**2) == 0,
     "generalización: x² + y² + 2xy cos β − 2xy(1 + cos β) = (x − y)² ≥ 0",
     en=("solucion", r"{= x^2 + y^2 + 2xy\cos\beta \ge 2xy\,(1 + \cos\beta)}"))
V.ok(es_identidad(half * sp.sin(beta) * bsq / (2 * (1 + sp.cos(beta))) - bsq / 4 * tan2, [beta, bsq])
     and es_identidad(sp.sin(beta) / (1 + sp.cos(beta)) - tan2, [beta]),
     "generalización: (1/2) sin β · b²/(2(1 + cos β)) = (b²/4) tan(β/2), pues sin β/(1 + cos β) = tan(β/2)",
     en=("solucion", r"S_{\mathrm{ACD}} = \dfrac{1}{2}xy\sin\beta \le"))
V.ok(es_identidad(half * a * c * sp.sin(beta) + b2 / 4 * tan2 - (a + c)**2 / 4 * tan2, [a, c, beta])
     and es_identidad(b2 - ((a + c)**2 - 4 * a * c * sp.cos(beta / 2)**2), [a, c, beta])
     and es_identidad(sp.sin(beta) - 2 * sp.sin(beta / 2) * sp.cos(beta / 2), [beta]),
     "generalización: (1/2)ac sin β + (b²/4) tan(β/2) = (a + c)² tan(β/2)/4, con b² = (a + c)² − 4ac cos²(β/2)",
     en=("solucion", r"S_{\max} = \dfrac{1}{2}ac\sin\beta"))
V.ok(sp.simplify((a + c)**2 / 4 * sp.tan(sp.pi / 6) - s3 / 12 * (a + c)**2) == 0
     and sp.simplify((s3 / 12) * 9**2 - 27 * s3 / 4) == 0 and 5 + 4 == 9,
     "con β = 60°: S_max = (√3/12)(a + c)² = (√3/12)·81 = 27√3/4",
     en=("solucion", r"\beta = 60^\circ"))
smax = lambda aa, cc, bb: sp.simplify((aa + cc)**2 / 4 * sp.tan(bb / 2))
V.ok(sp.simplify(smax(4, 5, sp.pi / 3) - 27 * s3 / 4) == 0 and sp.simplify(smax(8, 7, sp.pi / 3) - 75 * s3 / 4) == 0
     and sp.simplify(smax(5, 3, 2 * sp.pi / 3) - 16 * s3) == 0,
     "la fórmula (a + c)² tan(β/2)/4 da 27√3/4 (oficial), 75√3/4 (gemela) y 16√3 (variación)")
V.ok(all(sp.simplify(sp.sin(b_) / (1 + sp.cos(b_)) - sp.tan(b_ / 2)) == 0 and 1 + sp.cos(b_) > 0
         for b_ in (sp.pi / 3, sp.pi / 2, 2 * sp.pi / 3, 5 * sp.pi / 6)),
     "1 + cos β > 0 y sin β/(1 + cos β) = tan(β/2) para β = 60°, 90°, 120°, 150°",
     en=("solucion", r"Con $\beta = 60^\circ$:"))
# La fórmula coincide con una maximización numérica independiente en otro triángulo (a = 3, c = 5, β = 100°)
beta_t = sp.rad(100)
a_t, c_t = sp.Integer(3), sp.Integer(5)
b2_t = float(a_t**2 + c_t**2 - 2 * a_t * c_t * sp.cos(beta_t))
cb = float(sp.cos(beta_t))
mejor = 0.0
for xv in np.linspace(0.05, 12, 40001):
    disc = (xv * cb)**2 - (xv**2 - b2_t)
    if disc < 0:
        continue
    yv = -xv * cb + np.sqrt(disc)
    if yv > 0:
        mejor = max(mejor, 0.5 * xv * yv * float(sp.sin(beta_t)))
V.ok(abs(mejor - b2_t / 4 * float(sp.tan(beta_t / 2))) < 1e-4,
     "S(ACD) máximo numérico = (b²/4) tan(β/2) en un triángulo de otra forma (a = 3, c = 5, β = 100°)")

# Conjetura descartada: BD diámetro
E_ = (2 * O_[0] - B_[0], 2 * O_[1] - B_[1])
V.ok(sp.simplify(dist(B_, E_) - 2 * s7) == 0 and sp.simplify(dist(A_, E_) - s3) == 0 and sp.simplify(dist(C_, E_) - 2 * s3) == 0
     and sp.simplify(dist(A_, E_) * dist(C_, E_) - 6) == 0 and 28 - 25 == 3 and 28 - 16 == 12
     and sp.simplify(angulo(B_, A_, E_) - sp.pi / 2) == 0 and sp.simplify(angulo(B_, C_, E_) - sp.pi / 2) == 0
     and E_[1] < 0 and sp.simplify(x**2 + y**2 + x * y - 21).subs({x: s3, y: 2 * s3}) == 0
     and shoelace([A_, B_, C_, E_]) == 13 * s3 / 2 and 13 * s3 / 2 < 27 * s3 / 4 and 6 < 7
     and sp.simplify(half * (5 * 4 + 6) * sp.sin(sp.pi / 3) - 13 * s3 / 2) == 0
     and sp.simplify(half * (5 * 4 + 7) * sp.sin(sp.pi / 3) - 27 * s3 / 4) == 0
     and sp.simplify(half * (5 * 4 + dist(C_, E_) * dist(A_, E_)) * sp.sin(sp.pi / 3) - shoelace([A_, B_, C_, E_])) == 0,
     "conjetura descartada: si BD es diámetro, AD = √3, DC = 2√3 (en el arco, 3 + 12 + 6 = 21), xy = 6 < 7 y S(ABCD) = (1/2)(20 + 6) sin 60° = 13√3/2 < 27√3/4 (también por coordenadas)")
# Citas a otros oficiales (enunciado y clave de datos/problemas.csv)
V.ok("circumscribed" in filas["B2023-1-2"]["enunciado"] and "11" in filas["B2023-1-2"]["enunciado"]
     and sp.simplify(sp.pi - sp.Rational(11, 12) * sp.pi - sp.pi / 12) == 0,
     "cita B2023-1-2: circunferencia circunscrita y ∠BAC = 11π/12 obtuso (A en el arco menor BC, que ve BC bajo el suplemento)")
V.ok("Four points" in filas["B2006-2"]["enunciado"] and "quadrilateral" in filas["B2006-2"]["enunciado"]
     and "radius of this circle is 1" in filas["B2006-2"]["enunciado"] and "triangles" in filas["B2006-2"]["enunciado"],
     "cita B2006-2: cuadrilátero ABCD inscrito en una circunferencia de radio 1, con áreas de triángulos con vértice en el centro")
rr_ = sp.Symbol("rr_", positive=True)
V.ok("120" in filas["B2014-2"]["enunciado"] and "minimum" in filas["B2014-2"]["enunciado"]
     and sp.simplify(1 + rr_**2 - 2 * rr_ * sp.cos(sp.pi / 3) - (rr_**2 - rr_ + 1)) == 0
     and r"\sqrt{r^2 - r + 1}" in filas["B2014-2"]["clave"],
     "cita B2014-2: ley de cosenos con un ángulo fijo (d² = 1 + r² − r) y después optimización de la expresión")

# Método directo: OM y altura máxima
OM = sp.sqrt(s7**2 - (s21 / 2)**2)
V.ok(sp.simplify(OM - s7 / 2) == 0 and sp.simplify(dist(O_, (s21 / 2, 0)) - OM) == 0,
     "OM = √(R² − (AC/2)²) = √(7 − 21/4) = √7/2 (coordenadas: O a distancia √7/2 de AC)",
     en=("solucion", r"\mathrm{OM} = \sqrt{R^2 - \left(\dfrac{\mathrm{AC}}{2}\right)^2}"))
hmax = s7 - OM
V.ok(sp.simplify(hmax - s7 / 2) == 0 and sp.simplify(abs(D_[1]) - hmax) == 0,
     "h_max = R − OM = √7/2 = distancia de D a AC", en=("solucion", r"h_{\max} = R - \mathrm{OM}"))
V.ok(sp.simplify(half * s21 * hmax - 7 * s3 / 4) == 0 and sp.simplify(s21 * s7 - 7 * s3) == 0,
     "S(ACD) ≤ (1/2)·√21·√7/2 = 7√3/4 con √21·√7 = 7√3", en=("solucion", r"\dfrac{1}{2}\,\mathrm{AC}\cdot h_{\max}"))
V.ok(sp.simplify(s7 + OM - 3 * s7 / 2) == 0 and sp.simplify(half * s21 * (s7 + OM) - 21 * s3 / 4) == 0
     and sp.simplify(s21 * s3 / 2 - 3 * s7 / 2) == 0,
     "arco mayor: h = R + OM = 3√7/2 = altura del equilátero de lado √21; área 21√3/4")

# Trampa: ∠D = 60°
S_mal = 5 * s3 + s3 / 4 * 21
F_ = (s21 / 2, s3 / 2 * s21)
V.ok(sp.simplify(S_mal - 41 * s3 / 4) == 0 and sp.simplify(x**2 + y**2 - x * y - (x**2 + y**2 - 2 * x * y * sp.cos(sp.pi / 3))) == 0
     and sp.simplify((x**2 + y**2 - x * y) - x * y - (x - y)**2) == 0,
     "Trampa: con ∠D = 60° queda 21 = x² + y² − xy ≥ xy, xy ≤ 21, S ≤ 21√3/4 y 5√3 + 21√3/4 = 41√3/4")
V.ok(sp.simplify(dist(A_, F_) - s21) == 0 and sp.simplify(dist(C_, F_) - s21) == 0 and F_[1] > 0 and B_[1] > 0
     and sp.simplify(shoelace([A_, F_, C_]) - 21 * s3 / 4) == 0 and shoelace([A_, F_, C_]) > shoelace([A_, B_, C_]),
     "Trampa: el equilátero de lado √21 sobre AC con vértice del lado de B tiene área 21√3/4 y solapa con ABC")
V.ok(60 + 60 != 180 and 60 + 120 == 180,
     "Trampa: 60° + 60° ≠ 180° y 60° + 120° = 180°")
V.ok(1.3 < float(s7) / 2 + 0.0 < 1.33 or abs(float(s7 / 2) - 1.3229) < 1e-3,
     "Trampa, Comprobación: R − OM = √7/2 ≈ 1.32 ≈ 1.3")
V.ok(abs(0.5 * float(s21) * 1.3 - 3.0) < 0.05 and abs(float(21 * s3 / 4) - 9.1) < 0.05 and 21 * float(s3) / 4 > 0.5 * float(s21) * float(s7 / 2),
     "Trampa, Comprobación: (1/2)√21·1.3 ≈ 3.0 < 21√3/4 ≈ 9.1 (imposible)")

# Lo que te llevas, regla 2: φ fijo, AC² ≥ 2xy(1 − cos φ); área máxima (AC²/4) cot(φ/2)
ph = sp.Symbol("ph", positive=True)
V.ok(sp.simplify(x**2 + y**2 - 2 * x * y * sp.cos(ph) - 2 * x * y * (1 - sp.cos(ph)) - (x - y)**2) == 0
     and es_identidad(half * sp.sin(ph) * bsq / (2 * (1 - sp.cos(ph))) - bsq / 4 * sp.cot(ph / 2), [ph, bsq])
     and sp.simplify(sp.Rational(21, 4) * sp.cot(sp.pi / 3) - 7 * s3 / 4) == 0,
     "regla 2: (1/2) sin φ · AC²/(2(1 − cos φ)) = (AC²/4) cot(φ/2); con φ = 120° y AC² = 21 da 7√3/4")

# ================================================================ 3. Prácticas y respuestas
def items_clave(fila):
    return {it.strip().replace(" ", "").replace(r"\dfrac", r"\frac") for it in fila["clave"].split("|")}


claves_todas = set().union(*(items_clave(f) for f in filas.values()))


def no_es_clave(tex, nombre):
    t = tex.replace(" ", "").replace(r"\dfrac", r"\frac")
    V.ok(t not in claves_todas, f"{nombre}: la respuesta {tex} no coincide con la clave de ningún oficial")


# ---- Gemela: AB = 8, BC = 7, B = 60° -> AC = √57, R = √19, S = 75√3/4
ABg, BCg = sp.Integer(8), sp.Integer(7)
ACg2 = ABg**2 + BCg**2 - 2 * ABg * BCg * half
ACg = sp.sqrt(ACg2)
Rg = ACg / (2 * s3 / 2)
S_ABCg = half * ABg * BCg * s3 / 2
bound_g = ACg2 / 3
Smax_g = S_ABCg + s3 / 4 * bound_g
V.confirmar("respuestas", "AC", ACg)
V.confirmar("respuestas", "R", Rg)
V.ok(ACg2 == 57 and (ABg + BCg) % 3 == 0 and tipo_triangulo(ABg, BCg, ACg) == "agudo" and Rg == sp.sqrt(19)
     and sp.simplify(ACg / s3 - sp.sqrt(19)) == 0,
     "gemela: AC² = 49 + 64 − 56 = 57, divisible por 3 (como 21, pues a + c = 15 es múltiplo de 3), triángulo acutángulo y R = √19",
     en=[("respuestas", r"{= 49 + 64 - 56 = 57}"), ("respuestas", r"\sqrt{3}/2} = 2\sqrt{19}"),
         ("respuestas", r"{= 7^2 + 8^2 - 2 \cdot 7 \cdot 8 \cdot \dfrac{1}{2}}")])
V.ok(ABg == 8 and BCg == 7, "gemela: a = BC = 7 y c = AB = 8", en=("respuestas", r"$a = \mathrm{BC} = 7$, $c = \mathrm{AB} = 8$"))
V.ok(sp.simplify(ACg - sp.sqrt(57)) == 0, "gemela: AC = √57", en=("respuestas", r"De donde $\mathrm{AC} = \sqrt{57}$"))
V.igual(S_ABCg, 14 * s3, "gemela: S(ABC) = (1/2)·7·8·sin 60° = 14√3", en=("respuestas", r"\dfrac{1}{2} \cdot 7 \cdot 8 \cdot \dfrac{\sqrt{3}}{2}"))
V.ok(sp.simplify(180 - 60) == 120 and sp.simplify(sp.pi - sp.pi / 3 - 2 * sp.pi / 3) == 0 and sp.pi / 3 < sp.pi / 2,
     "gemela: ∠ADC = 180° − 60° = 120°", en=("respuestas", r"{= 180^\circ - B = 120^\circ}"))
V.ok(sp.simplify(x**2 + y**2 - 2 * x * y * sp.cos(2 * sp.pi / 3) - (x**2 + y**2 + x * y)) == 0 and ACg2 == 57,
     "gemela: 57 = x² + y² + xy", en=("respuestas", r"{= x^2 + y^2 - 2xy\cos 120^\circ = x^2 + y^2 + xy = 57}"))
V.ok(sp.simplify(x**2 + y**2 + x * y - 3 * x * y - (x - y)**2) == 0 and bound_g == 19 and sp.solve(sp.Eq(3 * x**2, 57), x) == [sp.sqrt(19)],
     "gemela: 57 ≥ 3xy, xy ≤ 19, igualdad en x = y = √19", en=("respuestas", r"57 = x^2 + y^2 + xy \ge 3xy"))
V.igual(s3 / 4 * 19, 19 * s3 / 4, "gemela: S(ACD) ≤ (√3/4)·19", en=("respuestas", r"\dfrac{\sqrt{3}}{4} \cdot 19 = \dfrac{19\sqrt{3}}{4}"))
V.ok(sp.simplify(Smax_g - 75 * s3 / 4) == 0 and sp.simplify(smax(8, 7, sp.pi / 3) - 75 * s3 / 4) == 0
     and sp.simplify(14 * s3 + 19 * s3 / 4 - 75 * s3 / 4) == 0 and sp.simplify(smax(8, 7, sp.pi / 3) - s3 / 12 * 15**2) == 0,
     "gemela: S_max = 14√3 + 19√3/4 = 75√3/4 (y (√3/12)(a + c)² = (√3/12)·225)",
     en=("respuestas", r"S_{\max}}{= 14\sqrt{3} + \dfrac{19\sqrt{3}}{4}"))
# Gemela por coordenadas independientes
cosAg = (ABg**2 + ACg2 - BCg**2) / (2 * ABg * ACg)
Ag, Cg = (sp.Integer(0), sp.Integer(0)), (ACg, sp.Integer(0))
Bg = (ABg * cosAg, ABg * sp.sqrt(1 - cosAg**2))
Og = circuncentro(Ag, Bg, Cg)
Dg = (ACg / 2, Og[1] - Rg)
V.ok(sp.simplify(dist(Ag, Bg) - 8) == 0 and sp.simplify(dist(Bg, Cg) - 7) == 0 and sp.simplify(angulo(Ag, Bg, Cg) - sp.pi / 3) == 0
     and sp.simplify(dist(Og, Ag) - Rg) == 0 and Og[1] > 0 and Dg[1] < 0
     and sp.simplify(shoelace([Ag, Bg, Cg, Dg]) - 75 * s3 / 4) == 0 and sp.simplify(dist(Ag, Dg) - sp.sqrt(19)) == 0,
     "gemela por coordenadas: AB = 8, BC = 7, ∠B = 60°, R = √19, D = punto medio del arco (AD = DC = √19) y S(ABCD) = 75√3/4")
mg, tg_ = maximo_en_arco(Ag, Bg, Cg, Og, Rg)
V.ok(abs(mg - float(75 * s3 / 4)) < 1e-6, "gemela: barrido numérico sobre el arco menor: el área máxima de ABCD es 75√3/4")
V.ok(sp.simplify(14 * s3 + s3 / 4 * 57 - 113 * s3 / 4) == 0,
     "gemela SiSeObtuvo: con ∠D = 60°, xy ≤ 57 y 14√3 + 57√3/4 = 113√3/4",
     en=("respuestas", r"14\sqrt{3} + \frac{57\sqrt{3}}{4}"))
no_es_clave(r"\sqrt{57}", "gemela")
no_es_clave(r"\sqrt{19}", "gemela")
no_es_clave(r"\dfrac{75\sqrt{3}}{4}", "gemela")

# ---- Variación: AB = 3, BC = 5, B = 120° (el arco opuesto a B es el mayor)
ABv, BCv, Bv = sp.Integer(3), sp.Integer(5), 2 * sp.pi / 3
ACv2 = ABv**2 + BCv**2 - 2 * ABv * BCv * sp.cos(Bv)
ACv = sp.sqrt(ACv2)
Rv = ACv / (2 * sp.sin(Bv))
S_ABCv = half * ABv * BCv * sp.sin(Bv)
Smax_v = S_ABCv + s3 / 4 * ACv2
V.confirmar("respuestas", "AC", ACv)
V.confirmar("respuestas", "R", Rv)
V.ok(ACv2 == 49 and ACv == 7 and Rv == 7 * s3 / 3 and tipo_triangulo(ABv, BCv, ACv) == "obtuso" and Bv > sp.pi / 2,
     "variación: AC² = 25 + 9 + 15 = 49, AC = 7, R = 14/√3 → 7√3/3 y el triángulo es obtusángulo",
     en=[("respuestas:variacion", r"{= 25 + 9 + 15 = 49}"), ("respuestas:variacion", r"\dfrac{14}{\sqrt{3}}"),
         ("respuestas:variacion", r"\dfrac{14\sqrt{3}}{3}"),
         ("respuestas:variacion", r"{= 5^2 + 3^2 - 2 \cdot 5 \cdot 3 \cdot \left(-\dfrac{1}{2}\right)}")])
V.ok(ABv == 3 and BCv == 5, "variación: a = BC = 5 y c = AB = 3", en=("respuestas", r"$a = \mathrm{BC} = 5$, $c = \mathrm{AB} = 3$"))
V.ok(sp.simplify(sp.pi - Bv - sp.pi / 3) == 0, "variación: ∠ADC = 180° − 120° = 60°",
     en=("respuestas", r"{= 180^\circ - B = 60^\circ}"))
V.igual(S_ABCv, 15 * s3 / 4, "variación: S(ABC) = (1/2)·5·3·sin 120° = 15√3/4", en=("respuestas", r"\dfrac{1}{2} \cdot 5 \cdot 3 \cdot \dfrac{\sqrt{3}}{2}"))
V.ok(sp.simplify(x**2 + y**2 - 2 * x * y * sp.cos(sp.pi / 3) - (x**2 + y**2 - x * y)) == 0 and ACv2 == 49,
     "variación: 49 = x² + y² − xy", en=("respuestas", r"{= x^2 + y^2 - 2xy\cos 60^\circ = x^2 + y^2 - xy = 49}"))
V.ok(sp.simplify(x**2 + y**2 - x * y - x * y - (x - y)**2) == 0 and sp.solve(sp.Eq(x**2, 49), x) == [7],
     "variación: 49 = x² + y² − xy ≥ xy, xy ≤ 49, igualdad en x = y = 7",
     en=("respuestas", r"49 = x^2 + y^2 - xy \ge 2xy - xy = xy"))
V.igual(s3 / 4 * 49, 49 * s3 / 4, "variación: S(ACD) ≤ (√3/4)·49", en=("respuestas", r"\dfrac{\sqrt{3}}{4} \cdot 49 = \dfrac{49\sqrt{3}}{4}"))
V.ok(sp.simplify(Smax_v - 16 * s3) == 0 and sp.simplify(smax(3, 5, Bv) - 16 * s3) == 0,
     "variación: S_max = 15√3/4 + 49√3/4 = 64√3/4 = 16√3 (y (a + c)² tan(60°)/4 = 16√3)",
     en=("respuestas", r"S_{\max}}{= \dfrac{15\sqrt{3}}{4} + \dfrac{49\sqrt{3}}{4}"))
cosAv = (ABv**2 + ACv2 - BCv**2) / (2 * ABv * ACv)
Avv, Cvv = (sp.Integer(0), sp.Integer(0)), (ACv, sp.Integer(0))
Bvv = (ABv * cosAv, ABv * sp.sqrt(1 - cosAv**2))
Ovv = circuncentro(Avv, Bvv, Cvv)
Dvv = (ACv / 2, Ovv[1] - Rv)
V.ok(sp.simplify(angulo(Avv, Bvv, Cvv) - Bv) == 0 and sp.simplify(dist(Avv, Bvv) - 3) == 0 and sp.simplify(dist(Bvv, Cvv) - 5) == 0
     and Ovv[1] < 0 and Bvv[1] > 0 and Dvv[1] < 0 and sp.simplify(dist(Ovv, Avv) - Rv) == 0
     and sp.simplify(dist(Avv, Dvv) - 7) == 0 and sp.simplify(dist(Cvv, Dvv) - 7) == 0
     and sp.simplify(shoelace([Avv, Bvv, Cvv, Dvv]) - 16 * s3) == 0,
     "variación por coordenadas: ∠B = 120°, centro del lado opuesto a B (arco mayor), D con AD = DC = AC = 7 y S(ABCD) = 16√3")
mv, tv_ = maximo_en_arco(Avv, Bvv, Cvv, Ovv, Rv)
V.ok(abs(mv - float(16 * s3)) < 1e-5, "variación: barrido numérico sobre el arco que no contiene a B (el mayor): área máxima 16√3")
V.ok(sp.simplify(S_ABCv + s3 / 4 * (ACv2 / 3) - 47 * s3 / 6) == 0 and sp.simplify(15 * s3 / 4 + 49 * s3 / 12 - 47 * s3 / 6) == 0,
     "variación SiSeObtuvo: con ∠D = 120°, xy ≤ 49/3 y 15√3/4 + 49√3/12 = 47√3/6",
     en=("respuestas", r"\frac{15\sqrt{3}}{4} + \frac{49\sqrt{3}}{12}"))
no_es_clave(r"\dfrac{7\sqrt{3}}{3}", "variación")
no_es_clave(r"16\sqrt{3}", "variación")

# ---- Transferencia: A(−3, 0), B(3, 0), ∠APB = 120°
At, Bt = (sp.Integer(-3), sp.Integer(0)), (sp.Integer(3), sp.Integer(0))
Rt = 6 / (2 * sp.sin(2 * sp.pi / 3))
kk = sp.sqrt(Rt**2 - 9)
V.confirmar("respuestas", "R", Rt)
V.confirmar("respuestas", "k", kk)
V.ok(sp.simplify(Rt - 2 * s3) == 0 and sp.simplify(kk - s3) == 0 and sp.simplify(12 - Rt**2) == 0 and 9 + 3 == 12
     and sp.simplify(12 / s3 - 4 * s3) == 0,
     "transferencia: 2R = 6/sin 120° = 4√3, R = 2√3 y 9 + k² = 12 da k = √3",
     en=[("respuestas", r"\dfrac{6}{\sqrt{3}/2} = \dfrac{12}{\sqrt{3}} = 4\sqrt{3}"),
         ("respuestas", r"\mathrm{OA}^2 = 3^2 + k^2 = R^2 = 12")])
Ot = (sp.Integer(0), -s3)
Pt = (sp.Integer(0), s3)
V.ok(sp.simplify(dist(Ot, At) - 2 * s3) == 0 and sp.simplify(dist(Ot, Bt) - 2 * s3) == 0 and sp.simplify(dist(Ot, Pt) - 2 * s3) == 0
     and sp.simplify(angulo(At, Pt, Bt) - 2 * sp.pi / 3) == 0 and Pt[1] > 0,
     "transferencia: la circunferencia x² + (y + √3)² = 12 pasa por A, B y P(0, √3), y ∠APB = 120°",
     en=[("respuestas", r"La circunferencia es $x^2 + (y + \sqrt{3})^2 = 12$"),
         ("respuestas", r"El punto más alto del arco es")])
V.ok(sp.simplify(half * 6 * s3 - 3 * s3) == 0 and sp.simplify(shoelace([At, Bt, Pt]) - 3 * s3) == 0,
     "transferencia: S_max = (1/2)·6·√3 = 3√3", en=("respuestas", r"\dfrac{1}{2} \cdot 6 \cdot \sqrt{3} = 3\sqrt{3}"))
V.ok(sp.simplify(x**2 + y**2 - 2 * x * y * sp.cos(2 * sp.pi / 3) - 3 * x * y - (x - y)**2) == 0 and 36 == 6**2,
     "transferencia: 36 = x² + y² + xy ≥ 3xy",
     en=("respuestas", r"36}{= x^2 + y^2 - 2xy\cos 120^\circ = x^2 + y^2 + xy \ge 3xy"))
V.ok(sp.simplify(s3 / 4 * 12 - 3 * s3) == 0 and sp.simplify(dist(At, Pt) - 2 * s3) == 0 and sp.simplify(dist(Bt, Pt) - 2 * s3) == 0,
     "transferencia: xy ≤ 12, S ≤ (√3/4)·12 = 3√3 con igualdad en x = y = 2√3 (P(0, √3))",
     en=("respuestas", r"De donde $xy \le 12$"))
V.ok(36 + 12 == 48 and sp.simplify(sp.sqrt(48) - 4 * s3) == 0
     and sp.simplify((x + y)**2 - (x**2 + y**2 + x * y) - x * y) == 0,
     "transferencia: (x + y)² = (x² + y² + xy) + xy = 36 + xy ≤ 48, x + y ≤ 4√3 (uso de la ligadura x² + y² + xy = 36)",
     en=("respuestas", r"{= x^2 + y^2 + 2xy = 36 + xy \le 36 + 12 = 48}"))
V.excepcion("respuestas", r"x^2 + y^2 + 2xy = 36 + xy", "usa la ligadura x² + y² + xy = 36 de la ley de cosenos: no es una identidad")
V.ok(sp.simplify(dist(At, Pt) + dist(Bt, Pt) + 6 - (6 + 4 * s3)) == 0 and sp.simplify(6 + 4 * s3 - (6 + sp.sqrt(48))) == 0,
     "transferencia: perímetro máximo = 6 + 4√3 en P(0, √3)", en=("respuestas", r"De donde $x + y \le 4\sqrt{3}$"))
ang = np.linspace(1e-6, np.pi - 1e-6, 200001)
Px = 2 * float(s3) * np.cos(ang)
Py = -float(s3) + 2 * float(s3) * np.sin(ang)
mask = Py > 0
Px, Py = Px[mask], Py[mask]
PA = np.hypot(Px + 3, Py)
PB = np.hypot(Px - 3, Py)
cosAPB = (PA**2 + PB**2 - 36) / (2 * PA * PB)
area_n = 0.5 * 6 * Py
per_n = 6 + PA + PB
V.ok(np.allclose(cosAPB, -0.5, atol=1e-9) and abs(area_n.max() - 3 * float(s3)) < 1e-6 and abs(per_n.max() - (6 + 4 * float(s3))) < 1e-6
     and abs(Px[area_n.argmax()]) < 1e-3 and abs(Px[per_n.argmax()]) < 1e-3,
     "transferencia: barrido numérico: ∠APB = 120° en todo el arco, área máxima 3√3 y perímetro máximo 6 + 4√3, ambos en P(0, √3)")
Pm = (sp.Integer(0), 3 * s3)
V.ok(sp.simplify(half * 6 * 3 * s3 - 9 * s3) == 0 and sp.simplify(s3 + 2 * s3 - 3 * s3) == 0
     and sp.simplify(dist(Pm, (sp.Integer(0), s3)) - 2 * s3) == 0 and sp.simplify(angulo(At, Pm, Bt) - sp.pi / 3) == 0,
     "transferencia SiSeObtuvo: con el centro (0, √3) la altura máxima sería 3√3, el área 9√3 y ese arco ve AB bajo 60°, no 120°",
     en=("respuestas", r"\frac{1}{2} \cdot 6 \cdot 3\sqrt{3}"))
no_es_clave(r"2\sqrt{3}", "transferencia")
no_es_clave(r"3\sqrt{3}", "transferencia")
no_es_clave(r"6 + 4\sqrt{3}", "transferencia")
no_es_clave(r"(0, -\sqrt{3})", "transferencia")

# ================================================================ 3 bis. Prácticas adicionales: d (combinada)
import latexsym as _L  # noqa: E402


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OFICIALES = {f_["id"]: [_num_clave(c_) for c_ in f_["clave"].split(" | ")] for f_ in filas.values()}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores, en el mismo orden) es `respuesta`."""
    return [ident for ident, clave in CLAVES_OFICIALES.items()
            if len(clave) == len(respuesta)
            and all(c_ is not None and not (c_ - sp.sympify(r_)).free_symbols and sp.simplify(c_ - sp.sympify(r_)) == 0
                    for c_, r_ in zip(clave, respuesta))]


V.ok(len(CLAVES_OFICIALES) == 125 and all(all(c_ is not None for c_ in CLAVES_OFICIALES[i_]) for i_ in ("B2008-2", "B2018-1-6", "B2013-1-4")),
     "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")

# ---- La gemela conserva la propiedad del oficial (ángulo notable con AB ≠ BC; AC y R limpios; AD = DC = R en el punto medio del arco)
V.ok(AB != BC and ABg != BCg and sp.simplify(angulo(A_, B_, C_) - sp.pi / 3) == 0 and sp.simplify(angulo(Ag, Bg, Cg) - sp.pi / 3) == 0
     and sp.simplify(dist(A_, D_) - R_) == 0 and sp.simplify(dist(C_, D_) - R_) == 0
     and sp.simplify(dist(Ag, Dg) - Rg) == 0 and sp.simplify(dist(Cg, Dg) - Rg) == 0 and Rg == sp.sqrt(19),
     "gemela: conserva la propiedad del oficial: B = 60° con AB ≠ BC, AC y R limpios (√57 y √19) y AD = DC = R en el punto medio del arco")

# ---- d (combinada): AB = 5, BC = 8, B = 60°; D en el arco opuesto a B; x = DA, y = CD (GEO.CICLICO + CUA.VIETA + CUA.DISC)
ABd, BCd = sp.Integer(5), sp.Integer(8)
ACd2 = ABd**2 + BCd**2 - 2 * ABd * BCd * sp.cos(sp.pi / 3)
ACd = sp.sqrt(ACd2)
Rd = ACd / (2 * sp.sin(sp.pi / 3))
V.ok(ABd == 5 and BCd == 8, "combinada: AB = 5 y BC = 8", en=("respuestas:combinada", r"$\mathrm{AB} = 5$, $\mathrm{BC} = 8$"))
V.ok(ACd2 == 49 and ACd == 7 and Rd == 7 * s3 / 3 and tipo_triangulo(ABd, BCd, ACd) == "agudo",
     "combinada (1): AC² = 25 + 64 − 40 = 49, AC = 7 y R = 7√3/3; ABC es acutángulo",
     en=[("respuestas:combinada", r"{= 5^2 + 8^2 - 2 \cdot 5 \cdot 8\cos 60^\circ}"),
         ("respuestas:combinada", r"{= 25 + 64 - 40 = 49}"), ("respuestas:combinada", r"De donde $\mathrm{AC} = 7$")])
V.confirmar("respuestas:combinada", "AC", ACd)

Ad, Cd = (sp.Integer(0), sp.Integer(0)), (ACd, sp.Integer(0))
cosAd = (ABd**2 + ACd2 - BCd**2) / (2 * ABd * ACd)
Bd = (ABd * cosAd, ABd * sp.sqrt(1 - cosAd**2))
Od = circuncentro(Ad, Bd, Cd)


def punto_D(xd, yd, arriba=False):
    """Punto con DA = xd y CD = yd, del lado de AC opuesto a B (y < 0), o del mismo lado que B (arriba=True)."""
    px = (xd**2 - yd**2 + ACd2) / (2 * ACd)
    py = sp.sqrt(sp.simplify(xd**2 - px**2))
    return (sp.simplify(px), sp.simplify(py if arriba else -py))


V.ok(sp.simplify(dist(Ad, Bd) - 5) == 0 and sp.simplify(dist(Bd, Cd) - 8) == 0 and sp.simplify(angulo(Ad, Bd, Cd) - sp.pi / 3) == 0
     and sp.simplify(dist(Od, Ad) - Rd) == 0 and Od[1] > 0 and Bd[1] > 0,
     "combinada, coordenadas: A(0, 0), C(7, 0), B(5/7, 20√3/7), AB = 5, BC = 8, ∠B = 60°, R = 7√3/3 y el centro del lado de B")
# Ángulo opuesto y ley de cosenos en ACD
D1, D2 = punto_D(sp.Integer(3), sp.Integer(5)), punto_D(sp.Integer(5), sp.Integer(3))
V.ok(sp.simplify(angulo(Ad, D1, Cd) - 2 * sp.pi / 3) == 0 and sp.simplify(angulo(Ad, D2, Cd) - 2 * sp.pi / 3) == 0
     and D1[1] < 0 and D2[1] < 0 and sp.simplify(angulo(Ad, Bd, Cd) + angulo(Ad, D1, Cd) - sp.pi) == 0
     and sp.simplify(dist(Od, D1) - Rd) == 0 and sp.simplify(dist(Od, D2) - Rd) == 0,
     "combinada: los puntos D con (DA, CD) = (3, 5) y (5, 3), del lado opuesto a B, están en la circunferencia y ∠ADC = 180° − 60° = 120°",
     en=("respuestas:combinada", r"\angle\mathrm{ADC} = 180^\circ - \angle\mathrm{B} = 120^\circ"))
V.ok(sp.simplify(x**2 + y**2 - 2 * x * y * sp.cos(2 * sp.pi / 3) - (x**2 + y**2 + x * y)) == 0 and ACd2 == 49
     and sp.simplify(dist(Ad, D1)**2 + dist(Cd, D1)**2 + dist(Ad, D1) * dist(Cd, D1) - 49) == 0,
     "combinada (1): AC² = x² + y² − 2xy cos 120° = x² + y² + xy = 49 (también con las coordenadas de D)",
     en=[("respuestas:combinada", r"{= x^2 + y^2 - 2xy\cos 120^\circ}"), ("respuestas:combinada", r"{= x^2 + y^2 + xy = 49}")])
# (2) x + y = 8
pp_ = sp.Symbol("pp_", real=True)
tt = sp.Symbol("tt", real=True)
V.ok(sp.simplify(x**2 + y**2 + x * y - ((x + y)**2 - x * y)) == 0,
     "combinada (2): x² + y² + xy = (x + y)² − xy", en=("respuestas:combinada", r"\M{x^2 + y^2 + xy = (x + y)^2 - xy}"))
V.ok(sp.solve(sp.Eq(49, 8**2 - pp_), pp_) == [15] and sp.solve(tt**2 - 8 * tt + 15, tt) == [3, 5],
     "combinada (2): 49 = 8² − xy da xy = 15; las raíces de t² − 8t + 15 = 0 son 3 y 5",
     en=[("respuestas:combinada", r"49 = 8^2 - xy \iff xy = 15"), ("respuestas:combinada", r"raíces de $t^2 - 8t + 15 = 0$")])
V.ok(sp.expand((tt - 3) * (tt - 5)) == tt**2 - 8 * tt + 15 and sp.solve(sp.Eq((tt - 3) * (tt - 5), 0), tt) == [3, 5],
     "combinada (2): t² − 8t + 15 = (t − 3)(t − 5) = 0 si y solo si t = 3 o t = 5",
     en=("respuestas:combinada", r"t^2 - 8t + 15 = (t - 3)(t - 5) = 0"))
V.ok(3**2 + 5**2 + 3 * 5 == 49 and sp.simplify(dist(Ad, D1) - 3) == 0 and sp.simplify(dist(Cd, D1) - 5) == 0
     and sp.simplify(dist(Ad, D2) - 5) == 0 and sp.simplify(dist(Cd, D2) - 3) == 0
     and sp.simplify(D2[0] - (ACd - D1[0])) == 0 and D2[1] == D1[1],
     "combinada (2): 3² + 5² + 3·5 = 49; las dos posiciones D1(33/14, −15√3/14) y D2(65/14, −15√3/14) son simétricas respecto de la mediatriz de AC",
     en=("respuestas:combinada", r"Comprobación: $3^2 + 5^2 + 3 \cdot 5 = 9 + 25 + 15 = 49$"))
V.ok(D1 == (sp.Rational(33, 14), -15 * s3 / 14) and D2 == (sp.Rational(65, 14), -15 * s3 / 14),
     "combinada (2): coordenadas exactas de las dos posiciones de D")
# (3) x + y = k: producto, discriminante, positividad, existencia
kk = sp.Symbol("kk", positive=True)
k_max = 14 * s3 / 3
V.ok(sp.simplify(sp.solve(sp.Eq(49, kk**2 - pp_), pp_)[0] - (kk**2 - 49)) == 0,
     "combinada (3): con x + y = k, 49 = k² − xy da xy = k² − 49",
     en=[("respuestas:combinada", r"\M{xy = k^2 - 49}"), ("respuestas:combinada", r"suma $k$ y producto $k^2 - 49$")])
Delta = sp.expand(kk**2 - 4 * (kk**2 - 49))
V.ok(Delta == 196 - 3 * kk**2 and sp.expand((x - y)**2 - ((x + y)**2 - 4 * x * y)) == 0,
     "combinada (3): Δ = k² − 4(k² − 49) = 196 − 3k²",
     en=[("respuestas:combinada", r"{= k^2 - 4\,(k^2 - 49) = 196 - 3k^2}"), ("respuestas:combinada", r"\M{t^2 - kt + (k^2 - 49) = 0}")])
V.ok(sp.solveset(Delta >= 0, kk, sp.Interval.open(0, sp.oo)) == sp.Interval.Lopen(0, k_max) and sp.simplify(14 / s3 - k_max) == 0,
     "combinada (3): Δ ≥ 0 con k > 0 equivale a k ≤ 14/√3 = 14√3/3",
     en=("respuestas:combinada", r"\Delta \ge 0 \iff k \le \dfrac{14}{\sqrt{3}} = \dfrac{14\sqrt{3}}{3}"))
V.ok(sp.solveset(kk**2 - 49 > 0, kk, sp.Interval.open(0, sp.oo)) == sp.Interval.open(7, sp.oo)
     and sp.solveset(kk**2 - Delta > 0, kk, sp.Interval.open(0, sp.oo)) == sp.Interval.open(7, sp.oo),
     "combinada (3): xy = k² − 49 > 0 si y solo si k > 7; y la raíz menor (k − √Δ)/2 es positiva si y solo si k² > Δ, es decir, k > 7",
     en=[("respuestas:combinada", r"xy = k^2 - 49 > 0 \iff k > 7"),
         ("respuestas:combinada", r"dos raíces reales de suma y producto positivos son positivas")])
V.ok(sp.expand((x + y)**2 - (x**2 + y**2 + x * y) - x * y) == 0
     and sp.expand(kk**2 - (49 + (kk**2 - 49))) == 0 and sp.expand(49 - 3 * (kk**2 - 49) - Delta) == 0
     and sp.solveset(Delta < 49, kk, sp.Interval.open(0, sp.oo)) == sp.Interval.open(7, sp.oo),
     "combinada (3): (x + y)² = 49 + xy > 49 y (x − y)² = 49 − 3xy < 49 equivalen a k > 7 (desigualdad triangular para lados x, y, 7)",
     en=("respuestas:combinada", r"el triángulo de lados $x$, $y$ y $7$ existe"))
# Existencia, unicidad y posición de D para varios k de (7, k_max]
for k_ in (sp.Rational(15, 2), sp.Integer(8), sp.Rational(161, 20), k_max):
    disc_ = 196 - 3 * k_**2
    raices = sorted([(k_ - sp.sqrt(disc_)) / 2, (k_ + sp.sqrt(disc_)) / 2], key=lambda r_: float(r_))
    ok_k = all(r_ > 0 for r_ in raices)
    puntos = {punto_D(raices[0], raices[1]), punto_D(raices[1], raices[0])}
    ok_p = all(sp.simplify(dist(Od, P) - Rd) == 0 and sp.simplify(angulo(Ad, P, Cd) - 2 * sp.pi / 3) == 0 and P[1] < 0
               and sp.simplify(dist(Ad, P) + dist(Cd, P) - k_) == 0 for P in puntos)
    V.ok(ok_k and ok_p and (len(puntos) == (1 if disc_ == 0 else 2)),
         f"combinada (3): para k = {k_} hay {len(puntos)} punto(s) D en el arco, con DA + CD = k, ∠ADC = 120° y raíces positivas",
         en=("respuestas:combinada", r"Entonces existe un único $\mathrm{D}$ con"))
Dm = (ACd / 2, Od[1] - Rd)
V.ok(sp.simplify(dist(Ad, Dm) - Rd) == 0 and sp.simplify(dist(Cd, Dm) - Rd) == 0 and sp.simplify(dist(Ad, Dm) + dist(Cd, Dm) - k_max) == 0
     and sp.simplify(k_max / 2 - 7 * s3 / 3) == 0 and sp.simplify(dist(Od, Dm) - Rd) == 0,
     "combinada (3): con Δ = 0 es k = 14√3/3 y x = y = k/2 = 7√3/3 = R: el punto medio del arco (7/2, O_y − R)",
     en=[("respuestas:combinada", r"x = y = \dfrac{k}{2} = \dfrac{7\sqrt{3}}{3}"), ("respuestas:combinada", r"es el circunradio $R = \frac{7}{\sqrt{3}}$")])
V.ok(7 < 8 < float(k_max) and abs(float(k_max) - 8.0829) < 1e-3,
     "combinada (3): 7 < 8 < 14√3/3 ≈ 8.08, de modo que k = 8 admite dos puntos D",
     en=("respuestas:combinada", r"Para $k = 8$: $7 < 8 < \dfrac{14\sqrt{3}}{3} \approx 8.08$, dos puntos $\mathrm{D}$"))
V.ok(sp.solve(sp.Eq(kk**2 - 49, 15), kk) == [8] and sp.solve(tt**2 - 8 * tt + (8**2 - 49), tt) == [3, 5],
     "combinada (3): con k = 8 se recupera el inciso (2): xy = 15 y las raíces 3 y 5",
     en=("respuestas:combinada", r"son los del inciso (2): $(x, y) = (3, 5)$ y $(5, 3)$"))
refl = lambda P: (ACd - P[0], P[1])  # noqa: E731  (simetría respecto de la mediatriz de AC)
V.ok(all(sp.simplify(dist(Ad, refl(P)) - dist(Cd, P)) == 0 and sp.simplify(dist(Cd, refl(P)) - dist(Ad, P)) == 0
         and sp.simplify(dist(Od, refl(P)) - Rd) == 0 for P in (D1, D2)) and refl(D1) == D2 and D1 != D2,
     "combinada (3): la simetría respecto de la mediatriz de AC intercambia DA y CD y lleva el arco en sí mismo (D1 ↔ D2); con x ≠ y son dos puntos distintos",
     en=("respuestas:combinada", r"Si $\Delta > 0$, las raíces $t_1 \ne t_2$ dan los pares"))
V.ok(es_identidad(2 * Rd * (sp.sin(sp.Symbol("u_")) + sp.sin(sp.pi / 3 - sp.Symbol("u_"))) - 2 * Rd * sp.cos(sp.Symbol("u_") - sp.pi / 6), [sp.Symbol("u_")])
     and sp.simplify(2 * Rd * sp.cos(sp.pi / 6) - 7) == 0 and sp.simplify(2 * Rd - k_max) == 0,
     "combinada, otra vía: con u = ∠CAD en (0°, 60°), DA + CD = 2R[sin u + sin(60° − u)] = 2R cos(u − 30°), que recorre (R√3, 2R] = (7, 14√3/3]")
# Barrido numérico del arco: valores de DA + CD y número de posiciones de D para cada k
OdN = (float(Od[0]), float(Od[1]))
RdN = float(Rd)
tA_ = float(np.arctan2(0 - OdN[1], 0 - OdN[0]))
tC_ = float(np.arctan2(0 - OdN[1], 7 - OdN[0]))
tA_, tC_ = (tA_, tC_) if tA_ < tC_ else (tC_, tA_)
tt_ = np.linspace(tA_, tC_, 400001)[1:-1]
Dx_, Dy_ = OdN[0] + RdN * np.cos(tt_), OdN[1] + RdN * np.sin(tt_)
s_ = np.hypot(Dx_, Dy_) + np.hypot(Dx_ - 7, Dy_)


def posiciones(k):
    return int(np.sum(np.diff(np.sign(s_ - k)) != 0))


V.ok((Dy_ < 0).all() and abs(abs(tC_ - tA_) - 2 * np.pi / 3) < 1e-9 and abs(s_.max() - float(k_max)) < 1e-9
     and abs(tt_[s_.argmax()] + np.pi / 2) < 1e-4 and s_.min() > 7 and s_.min() < 7 + 1e-4,
     "combinada, barrido: el arco opuesto a B (120°) está bajo AC; DA + CD vale como máximo 14√3/3, en el punto medio, y su ínfimo es 7 (extremos, sin alcanzarse)")
V.ok([posiciones(k) for k in (6.5, 7.0, 7.1, 7.5, 8.0, 8.05, 8.08, 8.1)] == [0, 0, 2, 2, 2, 2, 2, 0],
     "combinada (3), barrido: nº de posiciones de D para k = 6.5, 7, 7.1, 7.5, 8, 8.05, 8.08 y 8.1 es 0, 0, 2, 2, 2, 2, 2 y 0")
# «Si se obtuvo»
x0_ = sp.Symbol("x0_", real=True)
sol60 = sp.solve(sp.Eq(x0_**2 + (8 - x0_)**2 - x0_ * (8 - x0_), 49), x0_)
V.ok(sorted(sol60, key=float) == [4 - sp.sqrt(11), 4 + sp.sqrt(11)] and sp.expand((4 + sp.sqrt(11)) * (4 - sp.sqrt(11))) == 5
     and 64 - 3 * 5 == 49 and sp.simplify((4 + sp.sqrt(11))**2 + (4 - sp.sqrt(11))**2 + 5 - 49) != 0,
     "combinada, «Si se obtuvo x, y = 4 ± √11»: con ∠D = 60° queda 64 − 3xy = 49, xy = 5; esas raíces no cumplen x² + y² + xy = 49")
P60 = punto_D(4 + sp.sqrt(11), 4 - sp.sqrt(11), arriba=True)
V.ok(P60[1] > 0 and abs(float(dist(Od, P60)) - RdN) < 1e-9 and abs(float(angulo(Ad, P60, Cd)) - np.pi / 3) < 1e-9,
     "combinada, «Si se obtuvo»: el punto con DA = 4 + √11 y CD = 4 − √11 del lado de B está en la circunferencia y ve AC bajo 60°")
V.ok(sp.solve(tt**2 - 5 * tt - 24, tt) == [-3, 8] and 5**2 - 49 == -24,
     "combinada, «Si se obtuvo 0 < k ≤ …»: con k = 5, xy = 25 − 49 = −24 y las raíces son 8 y −3")
V.ok(claves_que_coinciden([3, 5]) == [] and claves_que_coinciden([5, 3]) == [] and claves_que_coinciden([k_max]) == []
     and claves_que_coinciden([7, 3, 5]) == [],
     "combinada: las respuestas (AC = 7; x, y = 3, 5; k hasta 14√3/3) no coinciden con la clave completa de ningún oficial")
no_es_clave(r"\dfrac{14\sqrt{3}}{3}", "combinada")

# ================================================================ 4. Enunciado, figura y citas
# El CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \Inciso: se compara sin \mathrm
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = re.sub(r"\\mathrm\{([^}]*)\}", r"\1", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV (con etiquetas de inciso, sin casillas y con \\mathrm en los puntos)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 3 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 3,
     "enunciado y traducción: 3 casillas ①, ② y ③ en el orden de la clave")
V.ok(float(V.fila["puntos"]) == 25 and int(V.fila["casillas"]) == 3, "ficha: 25 puntos y 3 casillas (la clave no da reparto por casilla)")

fig = (Path(__file__).parent / "figuras" / "solucion.tex").read_text(encoding="utf-8")
V.ok(all(abs(float(v) - n) < 1e-6 for v, n in [(A_[0], 0.0), (C_[0], 4.582576), (B_[0], 3.273268), (B_[1], 3.779645),
                                                (O_[0], 2.291288), (O_[1], 1.322876), (D_[0], 2.291288), (D_[1], -1.322876),
                                                (s7, 2.645751), (BC * 0 + (B_[0] + C_[0]) / 2, 3.927922), ((A_[0] + B_[0]) / 2, 1.636634),
                                                (B_[1] / 2, 1.889823)])
     and all(tok in fig for tok in ("4.582576", "3.273268", "3.779645", "2.291288", "1.322876", "2.645751", "3.927922", "1.636634", "1.889823")),
     "figura: coordenadas A(0, 0), B(3.273268, 3.779645), C(4.582576, 0), O(2.291288, 1.322876), D(2.291288, −1.322876), R = 2.645751 y puntos medios de AB y BC")
ext = (float(O_[0] - s7), float(O_[0] + s7), float(O_[1] - s7), float(O_[1] + s7))
V.ok(ext[0] > -0.4 and ext[1] < 5.0 and ext[2] > -1.4 and ext[3] < 4.0 and (ext[1] - ext[0]) * 6.2 < 41.9,
     "figura: la circunferencia cabe en la ventana (ancho 32.8 mm ≤ 41.9 mm con escala 6.2 mm)")
dBA = float(np.degrees(np.arctan2(float(A_[1] - B_[1]), float(A_[0] - B_[0])))) % 360
dBC = float(np.degrees(np.arctan2(float(C_[1] - B_[1]), float(C_[0] - B_[0])))) % 360
dDA = float(np.degrees(np.arctan2(float(A_[1] - D_[1]), float(A_[0] - D_[0])))) % 360
dDC = float(np.degrees(np.arctan2(float(C_[1] - D_[1]), float(C_[0] - D_[0])))) % 360
V.ok(abs(dBA - 229.1) < 0.05 and abs(dBC - 289.1) < 0.05 and abs(dDC - 30) < 1e-9 and abs(dDA - 150) < 1e-9
     and "229.1" in fig and "289.1" in fig and "start angle=30, end angle=150" in fig,
     "figura: los arcos de 60° (de 229.1° a 289.1° en B) y de 120° (de 30° a 150° en D) coinciden con las direcciones de los lados")

V.fin()
