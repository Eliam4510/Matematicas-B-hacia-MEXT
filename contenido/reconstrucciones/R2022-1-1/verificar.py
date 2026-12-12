"""Verificación de R7 · MEXT 2022 · Sección 1 · Pregunta 1 (R2022-1-1), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (leídos de la columna «enunciado» de reconstrucciones.csv) y la clave consensuada
     (V.clave), con el punto óptimo obtenido como corte del segmento P1P2' con el eje y contrastado con el único
     cero de la derivada de la suma de distancias L(x), que es convexa: no se supone;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (reflexión, desigualdad triangular,
     equivalencias, unicidad del mínimo);
  3. la Discusión (generalización con sus hipótesis y contraejemplos, ley de la reflexión, método general con la
     derivada), la Trampa, las reglas de «Lo que te llevas» y la cita a otro problema, contra su enunciado y su clave;
  4. la práctica gemela (datos leídos de practica.tex): misma estructura (dos puntos del mismo lado del eje, corte
     racional, longitud mínima entera), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor
     de respuestas.tex;
  5. las coordenadas de la figura.

Uso:  python contenido/reconstrucciones/R2022-1-1/verificar.py      (código de salida 0 = verde)
"""
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, s = V.simbolos("x s")
a, b = V.simbolos("a b")
h1, h2 = V.simbolos("h1 h2", positive=True)
AQUI = Path(__file__).resolve().parent
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
R = sp.Rational


def puntos(texto):
    """{1: (x, y), 2: (x, y)} con las coordenadas de «P_1 = (…, …)» y «P_2 = (…, …)» de un enunciado."""
    return {int(i): (sp.Integer(p), sp.Integer(q))
            for i, p, q in re.findall(r"P_(\d) = \((-?\d+), (-?\d+)\)", texto)}


def dist(U, W):
    return sp.sqrt((U[0] - W[0])**2 + (U[1] - W[1])**2)


def refl(U):
    """Simétrico respecto del eje x."""
    return (U[0], -U[1])


def corte_eje(U, W):
    """Abscisa del corte de la recta UW con el eje x y parámetro t del corte en U + t(W − U)."""
    t = U[1] / (U[1] - W[1])
    return sp.simplify(U[0] + t * (W[0] - U[0])), t


def suma(U, W):
    """L(x) = UQ + QW para Q = (x, 0)."""
    return dist((x, 0), U) + dist((x, 0), W)


def malla(lo, hi, n):
    return [lo + (hi - lo) * k / n for k in range(n + 1)]


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
pt = puntos(V.fila["enunciado"])
P1, P2 = pt[1], pt[2]
V.ok(P1 == (0, 2) and P2 == (4, 1) and P1[1] != 0 and P2[1] != 0,
     "enunciado: P1 = (0, 2) y P2 = (4, 1); sus ordenadas 2 y 1 no son nulas: ninguno está en el eje x, y el punto "
     "del eje es Q, como dice el enunciado")
V.ok(P1[1] > 0 and P2[1] > 0, "P1 y P2 están del mismo lado del eje (por encima): la recta P1P2 no sirve y se refleja")
P2r = refl(P2)
medio_P2 = ((P2[0] + P2r[0]) / 2, (P2[1] + P2r[1]) / 2)
vec_P2 = (P2r[0] - P2[0], P2r[1] - P2[1])
V.ok(P2r == (4, -1) and medio_P2[1] == 0 and vec_P2[0] * 1 + vec_P2[1] * 0 == 0 and vec_P2 != (0, 0),
     "P2' = (4, −1): mismo x, ordenada cambiada de signo; el eje x es la mediatriz de P2P2' (el punto medio "
     "(4, 0) está en el eje y el vector P2P2' = (0, −2) es perpendicular a la dirección (1, 0) del eje)",
     en=("solucion", "el simétrico de $P_2 = (4, 1)$ respecto del eje $x$"))
Q = (x, 0)
V.ok(sp.expand(dist(Q, P2)**2 - dist(Q, P2r)**2) == 0 and sp.expand(dist(Q, P2)**2 - ((4 - x)**2 + 1**2)) == 0,
     "QP2 = √((4 − x)² + 1²) = QP2' para todo Q = (x, 0) del eje",
     en=("solucion", "QP_2 = \\sqrt{(4 - x)^2 + 1^2} = QP_2'"))
L = suma(P1, P2)
Lr = dist(Q, P1) + dist(Q, P2r)
d_min = dist(P1, P2r)
XS = [float(v) for v in malla(-30, 30, 24000)]
Lf = sp.lambdify(x, L, "math")
V.ok(sp.simplify(L - Lr) == 0 and all(Lf(v) >= float(d_min) - 1e-12 for v in XS),
     "P1Q + QP2 = P1Q + QP2' ≥ P1P2' = 5 (desigualdad triangular; ilustrada en 24001 puntos de [−30, 30])",
     en=("solucion", "P_1Q + QP_2 = P_1Q + QP_2' \\ge P_1P_2'"))
# Igualdad: Q, P1 y P2' alineados con Q entre ellos (P1 − Q = −λ(P2' − Q), λ > 0)
cruz = sp.expand((P1[0] - x) * (P2r[1] - 0) - (P1[1] - 0) * (P2r[0] - x))
x_alin = sp.solve(cruz, x)
lam = sp.simplify(-(P1[1] - 0) / (P2r[1] - 0))
V.ok(len(x_alin) == 1 and lam > 0 and sp.simplify(Lr.subs(x, x_alin[0]) - d_min) == 0,
     "igualdad en la desigualdad triangular: solo para Q alineado con P1 y P2' y entre ellos (λ = 2 > 0), donde la "
     "suma vale P1P2'", en=("solucion", "La igualdad se da si y solo si $Q$ está en el segmento"))
x_Q, t_Q = corte_eje(P1, P2r)
V.ok(P1[1] > 0 > P2r[1] and 0 < t_Q < 1,
     "P1 por encima (2 > 0) y P2' por debajo (−1 < 0): el segmento corta al eje en un único punto, t = 2/3 ∈ (0, 1)",
     en=("solucion", "$P_1$ está por encima del eje ($2 > 0$) y $P_2'$ por debajo"))
m = (P2r[1] - P1[1]) / (P2r[0] - P1[0])
V.confirmar("solucion", "m", m)
# Recta y = k + n·x por P1 y P2', obtenida resolviendo el sistema (no a partir de m)
k_, n_ = V.simbolos("k_ n_")
sis = sp.solve([k_ + n_ * P1[0] - P1[1], k_ + n_ * P2r[0] - P2r[1]], [k_, n_], dict=True)
V.ok(len(sis) == 1 and sis[0][k_] == P1[1] == 2 and sis[0][n_] == m == R(-3, 4),
     "recta P1P2': el sistema k + n·0 = 2, k + 4n = −1 tiene solución única k = 2 (ordenada de P1) y n = −3/4 = m: "
     "y = 2 − (3/4)x",
     en=("solucion", "Recta $P_1P_2'$: \\M{y = 2 - \\dfrac{3}{4}\\,x}"))
V.ok(sp.solve(P1[1] + m * x, x) == [x_Q] and x_Q == R(8, 3),
     "2 − (3/4)x = 0 ⇔ x = 8/3, el corte de la recta P1P2' con el eje",
     en=("solucion", "2 - \\dfrac{3}{4}\\,x = 0 \\iff x = \\dfrac{8}{3}"))
V.ok(P1[0] < x_Q < P2r[0], "0 < 8/3 < 4: el corte está dentro del segmento P1P2'")
V.ok(d_min == 5 and dist(P1, P2r) == sp.sqrt((4 - 0)**2 + (-1 - 2)**2) == sp.sqrt(25),
     "P1P2' = √(4² + (−3)²) = √25 = 5 (terna 3, 4, 5)",
     en=("solucion", "P_1P_2' = \\sqrt{(4 - 0)^2 + (-1 - 2)^2} = \\sqrt{25} = 5"))
# Unicidad: L es estrictamente convexa (L'' > 0) y L'(8/3) = 0; luego L(x) > 5 para x ≠ 8/3
L1 = sp.diff(L, x)
L2 = sp.diff(L, x, 2)
L2_forma = 4 / ((x**2 + 4) * sp.sqrt(x**2 + 4)) + 1 / (((x - 4)**2 + 1) * sp.sqrt((x - 4)**2 + 1))
V.ok(sp.simplify(L2 - L2_forma) == 0 and L2_forma.is_positive and L1.subs(x, x_Q) == 0
     and L.subs(x, x_Q) == d_min,
     "unicidad: L''(x) = 4/(x² + 4)^(3/2) + 1/((x − 4)² + 1)^(3/2) > 0 y L'(8/3) = 0, de modo que L(x) > L(8/3) = 5 "
     "para todo x ≠ 8/3", en=("solucion", "Cualquier otro $Q$ del eje queda fuera del segmento"))
V.clave([x_Q])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: A = (a, h1), B = (b, h2), h1, h2 > 0; B' = (b, −h2)
A, B = (a, h1), (b, h2)
Br = refl(B)
V.ok(sp.expand(dist(Q, B)**2 - dist(Q, Br)**2) == 0,
     "generalización: QB = QB' para todo Q del eje, luego AQ + QB = AQ + QB' ≥ AB'",
     en=("solucion", "\\mathrm{A}Q + Q\\mathrm{B} = \\mathrm{A}Q + Q\\mathrm{B}' \\ge \\mathrm{A}\\mathrm{B}'"))
x0, t0 = corte_eje(A, Br)
x0_forma = (a * h2 + b * h1) / (h1 + h2)
V.ok(sp.simplify(x0 - (a + (b - a) * h1 / (h1 + h2))) == 0 and sp.simplify(x0 - x0_forma) == 0
     and sp.simplify(t0 - h1 / (h1 + h2)) == 0 and t0.is_positive and sp.simplify(1 - t0).is_positive,
     "generalización: con h1 > 0 > −h2, la recta AB' corta al eje en t = h1/(h1 + h2) ∈ (0, 1), en "
     "x = a + (b − a)h1/(h1 + h2) = (a h2 + b h1)/(h1 + h2)",
     en=("solucion", "La recta $\\mathrm{A}\\mathrm{B}'$ corta al eje en un solo punto"))
V.ok(sp.expand(dist(A, Br)**2 - ((b - a)**2 + (h1 + h2)**2)) == 0,
     "generalización: AB' = √((b − a)² + (h1 + h2)²)",
     en=("solucion", "\\mathrm{A}\\mathrm{B}' = \\sqrt{(b - a)^2 + (h_1 + h_2)^2}"))
# Prueba general de que x0 es el mínimo de LG(x) = AQ + QB: LG convexa (h1, h2 > 0) y LG'(x0) = 0, LG(x0) = AB'
LG = suma(A, B)
LG1 = sp.diff(LG, x)
LG2_forma = h1**2 / (((x - a)**2 + h1**2) * sp.sqrt((x - a)**2 + h1**2)) \
    + h2**2 / (((x - b)**2 + h2**2) * sp.sqrt((x - b)**2 + h2**2))
dA, dB = x0_forma - a, b - x0_forma
V.ok(sp.simplify(dA - (b - a) * h1 / (h1 + h2)) == 0 and sp.simplify(dB - (b - a) * h2 / (h1 + h2)) == 0,
     "generalización: x0 − a = (b − a)h1/(h1 + h2) y b − x0 = (b − a)h2/(h1 + h2): Q divide el tramo de a a b en la "
     "razón h1 : h2, más cerca del punto más bajo")
raizG = sp.sqrt((b - a)**2 + (h1 + h2)**2)
V.ok(sp.simplify(sp.factor(LG1.subs(x, x0_forma))) == 0 and sp.simplify(LG.subs(x, x0_forma) - raizG) == 0
     and sp.simplify(sp.diff(LG, x, 2) - LG2_forma) == 0 and LG2_forma.is_positive,
     "generalización, en general: LG'' > 0 (h1, h2 > 0), LG'(x0) = 0 y LG(x0) = √((b − a)² + (h1 + h2)²) = AB': "
     "x0 es el único mínimo")
# Distancias de Q a A y a B en la razón h1 : h2 (más cerca del punto más bajo) y equidistancia si h1 = h2
dAQ0, dQB0 = dist(A, (x0_forma, 0)), dist((x0_forma, 0), B)
V.ok(sp.simplify(dAQ0 * h2 - dQB0 * h1) == 0
     and sp.simplify(dAQ0 - h1 * raizG / (h1 + h2)) == 0 and sp.simplify(dQB0 - h2 * raizG / (h1 + h2)) == 0
     and sp.simplify((dAQ0 - dQB0).subs(h2, h1)) == 0
     and sp.simplify((x0_forma - a).subs(h2, h1) - (b - x0_forma).subs(h2, h1)) == 0
     and (dAQ0 - dQB0).subs({a: 0, b: 4, h1: 1, h2: 3}).is_negative,
     "generalización: AQ : QB = h1 : h2 (AQ = h1·AB'/(h1 + h2), QB = h2·AB'/(h1 + h2)); si h1 < h2, AQ < QB, y si "
     "h1 = h2, Q equidista de A y de B")
V.ok(sp.simplify(LG1.subs(x, x0_forma).subs({a: 0, b: 4, h1: 2, h2: 1})) == 0 and x0_forma.subs({a: 0, b: 4, h1: 2, h2: 1}) == x_Q,
     "generalización: con a = 0, h1 = 2, b = 4, h2 = 1 se recupera x = 8/3")
# Hipótesis «mismo lado»: con (0, 2) y (4, −1) a lados opuestos, reflejar el segundo lleva a (4, 1) y a x = 8,
# que no es el óptimo; el óptimo es el corte del segmento original
C_op = (sp.Integer(4), sp.Integer(-1))
x_mal, _ = corte_eje(P1, refl(C_op))
x_bien, t_bien = corte_eje(P1, C_op)
L_op = suma(P1, C_op)
V.ok(x_mal == 8 and x_bien == R(8, 3) and 0 < t_bien < 1 and sp.diff(L_op, x).subs(x, x_bien) == 0
     and sp.diff(L_op, x).subs(x, x_mal) != 0 and L_op.subs(x, x_mal) > L_op.subs(x, x_bien),
     "contraejemplo de la hipótesis «mismo lado»: con (0, 2) y (4, −1), reflejar da x = 8, que no es mínimo; el "
     "óptimo es el corte del segmento original, x = 8/3")
# Lados opuestos, en general: A = (a, h1) y C = (b, −h2); el segmento AC corta al eje en x0 y LG no cambia
C_gen = (b, -h2)
xc, tc = corte_eje(A, C_gen)
V.ok(sp.simplify(xc - x0_forma) == 0 and sp.simplify(suma(A, C_gen) - LG) == 0 and tc.is_positive
     and sp.simplify(1 - tc).is_positive,
     "regla 1, lados opuestos: con A = (a, h1) y C = (b, −h2), el segmento AC corta al eje en x0 y la suma es la "
     "misma función LG: no se refleja")

# 2.2 La matemática detrás: ángulos iguales (ley de la reflexión)
pend_P1Q = (0 - P1[1]) / (x_Q - P1[0])
pend_QP2 = (P2[1] - 0) / (P2[0] - x_Q)
V.ok((P1[1] - 0) / (x_Q - P1[0]) == R(3, 4) == (P2[1] - 0) / (P2[0] - x_Q)
     and pend_P1Q == R(-3, 4) and pend_QP2 == R(3, 4) and pend_P1Q == -pend_QP2,
     "ángulos iguales: tangentes 2/(8/3) = 3/4 = 1/(4 − 8/3); las pendientes de P1Q y QP2 son −3/4 y 3/4, opuestas",
     en=("solucion", "\\dfrac{2}{8/3} = \\dfrac{3}{4} = \\dfrac{1}{4 - 8/3}"))
V.ok(sp.simplify(h1 / (x0_forma - a) - (h1 + h2) / (b - a)) == 0
     and sp.simplify(h2 / (b - x0_forma) - (h1 + h2) / (b - a)) == 0,
     "ley de la reflexión, en general (a ≠ b): h1/(x0 − a) = (h1 + h2)/(b − a) = h2/(b − x0)")
vQP1 = (P1[0] - x_Q, P1[1])
vQP2r = (P2r[0] - x_Q, P2r[1])
V.ok(vQP1[0] * vQP2r[1] - vQP1[1] * vQP2r[0] == 0 and vQP1[0] * vQP2r[0] + vQP1[1] * vQP2r[1] < 0,
     "QP2' prolonga a P1Q en línea recta: vectores QP1 y QP2' paralelos y opuestos")
e10 = OFICIALES["B2010-5"]
en10 = e10["enunciado"]
V.ok(all(f in en10 for f in ("A(1, 2)", "B(-1, 1)", "C(1, 0)", "D(-1, 0)", "on the segment \\(CD\\)",
                             "maximized", "differentiate", "\\tan \\theta"))
     and e10["clave"].split(" | ")[-1].strip() == "\\sqrt{10} - 3",
     "cita B2010-5: P en el segmento CD del eje x, A(1, 2) y B(−1, 1) por encima; se maximiza el ángulo APB derivando "
     "tan θ (clave oficial de P: √10 − 3)")

# 2.3 Método directo y método general
V.ok(sp.Rational(0 * 1 + 4 * 2, 2 + 1) == x_Q == x0_forma.subs({a: P1[0], h1: P1[1], b: P2[0], h2: P2[1]})
     and sp.sqrt((4 - 0)**2 + (2 + 1)**2) == d_min,
     "método directo: x = (0·1 + 4·2)/(2 + 1) = 8/3 y √(4² + 3²) = 5, con a = 0, h1 = 2, b = 4, h2 = 1 (datos)",
     en=("solucion", "x = \\dfrac{0 \\cdot 1 + 4 \\cdot 2}{2 + 1} = \\dfrac{8}{3}"))
V.ok(sp.simplify(L - (sp.sqrt(x**2 + 4) + sp.sqrt((x - 4)**2 + 1))) == 0,
     "método general: L(x) = P1Q + QP2 = √(x² + 4) + √((x − 4)² + 1)",
     en=("solucion", "L(x) = P_1Q + QP_2 = \\sqrt{x^2 + 4}"))
# Signo de L' fuera de (0, 4): con x = −s (s ≥ 0), L' < 0; con x = 4 + s, L' > 0
s0, = V.simbolos("s0", nonnegative=True)
Lm = L1.subs(x, -s0)
Lp = L1.subs(x, 4 + s0)
term_m = (-s0 / sp.sqrt(s0**2 + 4), -(4 + s0) / sp.sqrt((s0 + 4)**2 + 1))
term_p = ((4 + s0) / sp.sqrt((4 + s0)**2 + 4), s0 / sp.sqrt(s0**2 + 1))
V.ok(sp.simplify(Lm - sum(term_m)) == 0 and term_m[0].is_nonpositive and term_m[1].is_negative
     and sp.simplify(Lp - sum(term_p)) == 0 and term_p[0].is_positive and term_p[1].is_nonnegative,
     "L'(x) = 0 exige 0 < x < 4: para x ≤ 0, L' < 0; para x ≥ 4, L' > 0 (raíces cuadradas positivas)",
     en=("solucion", "exige que $x$ y $4 - x$ tengan el mismo signo"))
ra, rb = sp.sqrt(x**2 + 4), sp.sqrt((x - 4)**2 + 1)
V.ok(sp.simplify(L1 - (x / ra - (4 - x) / rb)) == 0
     and sp.expand((x * rb)**2 - ((4 - x) * ra)**2 - (x**2 * ((x - 4)**2 + 1) - (4 - x)**2 * (x**2 + 4))) == 0,
     "L'(x) = 0 ⇔ x·√((x − 4)² + 1) = (4 − x)·√(x² + 4); al elevar al cuadrado sale x²[(x − 4)² + 1] = (4 − x)²(x² + 4)")
V.ok(sp.expand(x**2 * ((x - 4)**2 + 1) - (4 - x)**2 * (x**2 + 4) - (x**2 - 4 * (4 - x)**2)) == 0,
     "x²[(x − 4)² + 1] − (4 − x)²(x² + 4) = x² − 4(4 − x)² (se cancela x²(x − 4)²)",
     en=[("solucion", "x^2\\left[(x - 4)^2 + 1\\right] = (4 - x)^2 (x^2 + 4)"), ("solucion", "\\M{x^2 = 4(4 - x)^2}")])
sol_cuad = set(sp.solve(x**2 - 4 * (4 - x)**2, x))
x_otra = (sol_cuad - {x_Q}).pop()
x_recta_P1P2 = corte_eje(P1, P2)[0]
V.ok(len(sol_cuad) == 2 and x_Q in sol_cuad and sp.solve(x - 2 * (4 - x), x) == [x_Q]
     and x_otra == x_recta_P1P2 and not (P1[0] < x_otra < P2[0])
     and L1.subs(x, x_otra) != 0 and L1.subs(x, x_Q) == 0,
     "x² = 4(4 − x)² da x = 8/3 (de x = 2(4 − x)) y otra raíz, x = 8, que es el corte de la recta P1P2 con el eje; "
     "esa raíz no cumple 0 < x < 4 y L' no se anula en ella",
     en=("solucion", "x = 2(4 - x) \\iff x = \\dfrac{8}{3}"))
V.ok(L1.subs(x, 0) == -4 / sp.sqrt(17) and L1.subs(x, 4) == 4 / sp.sqrt(20),
     "L'(0) = −4/√17 < 0 y L'(4) = 4/√20 > 0")
V.ok(dist((x_Q, 0), P1) == R(10, 3) and dist((x_Q, 0), P2) == R(5, 3)
     and L.subs(x, x_Q) == R(10, 3) + R(5, 3) == d_min and L2_forma.is_positive,
     "L(8/3) = 10/3 + 5/3 = 5: crítico único con cambio de − a +, mínimo global de L en ℝ (L convexa)",
     en=("solucion", "mínimo global de $L$ en $\\mathbb{R}$"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
x_tr, t_tr = corte_eje(P1, P2)
m_tr = (P2[1] - P1[1]) / (P2[0] - P1[0])
V.ok(m_tr == R(-1, 4) and x_tr == 8 and not (0 <= t_tr <= 1),
     "Trampa: la recta por (0, 2) y (4, 1) es y = 2 − x/4 y corta al eje en x = 8, fuera del segmento P1P2")
V.ok(L.subs(x, 8) == sp.sqrt(68) + sp.sqrt(17) == 3 * sp.sqrt(17) and abs(float(3 * sp.sqrt(17)) - 12.4) < 0.05
     and L.subs(x, 8) > d_min,
     "Trampa: en (8, 0) la suma vale √68 + √17 = 3√17 ≈ 12.4 > 5")
Df = sp.lambdify(x, sp.Abs(dist(Q, P1) - dist(Q, P2)), "math")
V.ok(sp.simplify(dist(Q, P1).subs(x, 8) - dist(Q, P2).subs(x, 8) - dist(P1, P2)) == 0
     and all(Df(v) <= float(dist(P1, P2)) + 1e-12 for v in XS),
     "Trampa: |P1Q − QP2| ≤ P1P2 = √17 (desigualdad triangular, ilustrada en la malla) y en x = 8 vale √17: máximo")
# Fuera de [0, 4] las dos distancias se acortan al acercar Q: derivadas de cada una
d1 = sp.diff(dist(Q, P1), x)
d2 = sp.diff(dist(Q, P2), x)
sp_, = V.simbolos("sp_", positive=True)
V.ok(P1[0] == 0 and P2[0] == 4
     and d1.subs(x, P2[0] + sp_).is_positive and d2.subs(x, P2[0] + sp_).is_positive
     and d1.subs(x, P1[0] - sp_).is_negative and d2.subs(x, P1[0] - sp_).is_negative
     and x_tr > P2[0] and P1[0] < x_Q < P2[0],
     "Trampa, comprobación: para x > 4 las dos distancias crecen con x y para x < 0 decrecen; 8 > 4 se descarta y "
     "0 < 8/3 < 4")

# =============================================================================================
# 4. Lo que te llevas: regla 1 para una recta cualquiera y sus hipótesis
# =============================================================================================
p_, q_, c_, u_, v_, w_ = V.simbolos("p_ q_ c_ u_ v_ w_")
nn = p_**2 + q_**2


def refl_recta(U, p, q, c):
    """Simétrico de U respecto de la recta p·X + q·Y + c = 0."""
    g = p * U[0] + q * U[1] + c
    return (U[0] - 2 * g * p / (p**2 + q**2), U[1] - 2 * g * q / (p**2 + q**2))


Bg = (u_, v_)
Bgr = refl_recta(Bg, p_, q_, c_)
# Q en la recta: Q = Q0 + w·(−q, p), con Q0 = (−c p/(p² + q²), −c q/(p² + q²))
Qg = (-c_ * p_ / nn - w_ * q_, -c_ * q_ / nn + w_ * p_)
V.ok(sp.simplify(p_ * Qg[0] + q_ * Qg[1] + c_) == 0
     and sp.simplify(dist(Qg, Bg)**2 - dist(Qg, Bgr)**2) == 0
     and sp.simplify(p_ * Bgr[0] + q_ * Bgr[1] + c_ + (p_ * u_ + q_ * v_ + c_)) == 0,
     "regla 1, recta cualquiera p·X + q·Y + c = 0: todo Q de la recta equidista de B y de su simétrico B', y B' queda "
     "del lado opuesto (el signo de pX + qY + c cambia)")
gA, kB = V.simbolos("gA kB", positive=True)
gB = -kB  # g(B') < 0
t_lin, = V.simbolos("t_lin")
tt = gA / (gA - gB)
V.ok(sp.simplify((1 - tt) * gA + tt * gB) == 0
     and tt.is_positive and sp.simplify(1 - tt).is_positive
     and [sp.simplify(r - tt) for r in sp.solve(t_lin * (gB - gA) + gA, t_lin)] == [0],
     "regla 1: si g(A) > 0 > g(B'), g = pX + qY + c es lineal en el segmento y se anula en un único t = g(A)/(g(A) − g(B')) ∈ (0, 1)")
random.seed(2022)
casos_ok = 0
for _ in range(12):
    pv, qv = R(random.randint(-5, 5)), R(random.randint(1, 5))
    cv = R(random.randint(-6, 6))
    Av = (R(random.randint(-6, 6)), R(random.randint(-6, 6)))
    Bv = (R(random.randint(-6, 6)), R(random.randint(-6, 6)))
    gAv = pv * Av[0] + qv * Av[1] + cv
    gBv = pv * Bv[0] + qv * Bv[1] + cv
    if gAv == 0 or gBv == 0:
        continue
    mismo = gAv * gBv > 0
    Bv2 = refl_recta(Bv, pv, qv, cv) if mismo else Bv
    g2 = pv * Bv2[0] + qv * Bv2[1] + cv
    tv = gAv / (gAv - g2)
    Qv = (Av[0] + tv * (Bv2[0] - Av[0]), Av[1] + tv * (Bv2[1] - Av[1]))
    # ángulos con la recta: seno² = (n·(P − Q))²/(|n|²|P − Q|²), exacto con racionales
    sen2 = [(pv * (P[0] - Qv[0]) + qv * (P[1] - Qv[1]))**2 / ((pv**2 + qv**2) * dist(P, Qv)**2) for P in (Av, Bv)]
    val = dist(Av, Qv) + dist(Qv, Bv)
    otros = [dist(Av, (Qv[0] - e * qv, Qv[1] + e * pv)) + dist((Qv[0] - e * qv, Qv[1] + e * pv), Bv)
             for e in (R(-1, 3), R(-1, 50), R(1, 50), R(1, 3))]
    if (sp.simplify(val - dist(Av, Bv2)) == 0 and sp.simplify(sen2[0] - sen2[1]) == 0
            and all(float(o) > float(val) for o in otros) and 0 < tv < 1):
        casos_ok += 1
    else:
        casos_ok = -100
V.ok(casos_ok >= 8,
     "reglas 1 y 2 con rectas oblicuas y puntos al azar (racionales, de los dos casos): la suma en Q vale AB' (o AB), es "
     "menor que en puntos vecinos de la recta y AQ, QB forman ángulos iguales con ella")
# Hipótesis «fuera de la recta»: con A y B en la recta, el mínimo no es único
L_eje = suma((0, 0), (4, 0))
V.ok(all(L_eje.subs(x, v) == 4 for v in (0, 1, R(8, 3), 4)) and L_eje.subs(x, 5) > 4,
     "contraejemplo de la hipótesis «fuera de ella»: con A = (0, 0) y B = (4, 0) en el eje, AQ + QB = 4 en todo "
     "0 ≤ x ≤ 4: el mínimo no se alcanza en un solo punto")
V.ok(sp.simplify(h1 / (x0_forma - a) - h2 / (b - x0_forma)) == 0
     and sp.simplify(dist(A, Br) - raizG) == 0,
     "regla 2: con el eje x, A = (a, h1), B = (b, h2), h1, h2 > 0, Q = ((a h2 + b h1)/(h1 + h2), 0), ángulos iguales "
     "(a ≠ b) y mínimo √((b − a)² + (h1 + h2)²)")
V.ok(sp.simplify(x0_forma.subs(b, a) - a) == 0,
     "regla 2, caso a = b: Q = (a, 0) y los dos segmentos son verticales, con ángulos iguales (rectos)")

# =============================================================================================
# 5. Figura de la solución (figuras/solucion.tex)
# =============================================================================================
fig = (AQUI / "figuras" / "solucion.tex").read_text(encoding="utf-8")
num = r"(-?\d+(?:\.\d+)?)"
coords = [(float(p), float(q)) for p, q in re.findall(r"axis cs:" + num + "," + num, fig)]


def esta(P):
    return any(abs(p - float(P[0])) < 5e-7 and abs(q - float(P[1])) < 5e-7 for p, q in coords)


V.ok(all(esta(P) for P in (P1, P2, P2r, (x_Q, 0))),
     "figura: P1 (0, 2), P2 (4, 1), P2' (4, −1) y Q (8/3 ≈ 2.666667, 0) son los puntos calculados")
azul = re.search(r"color=azul, line join=round\]\s*\(axis cs:" + num + "," + num + r"\) -- \(axis cs:" + num + "," + num
                 + r"\) -- \(axis cs:" + num + "," + num + r"\)", fig)
gris = re.search(r"color=gris60, dash pattern=on 2.6pt off 1.8pt\]\s*\(axis cs:" + num + "," + num
                 + r"\) -- \(axis cs:" + num + "," + num + r"\)", fig)
va = [float(g) for g in azul.groups()] if azul else []
vg = [float(g) for g in gris.groups()] if gris else []
V.ok(va[:2] == [0, 2] and abs(va[2] - float(x_Q)) < 5e-7 and va[3] == 0 and va[4:] == [4, 1]
     and vg == [0, 2, 4, -1],
     "figura: el camino azul es P1 → Q → P2 y el segmento discontinuo es P1P2', con los valores calculados")
V.ok(abs(-float(m) * (vg[2] - vg[0]) - (vg[1] - vg[3])) < 1e-12 and abs((vg[1] + float(m) * va[2])) < 1e-6,
     "figura: Q (2.666667, 0) está en el segmento discontinuo P1P2' (pie: mínimo con Q en el segmento)")
ventana = {cl: float(re.search(cl + r"=" + num, fig).group(1)) for cl in ("xmin", "xmax", "ymin", "ymax")}
esc = float(re.search(r"\bx=(\d+(?:\.\d+)?)mm", fig).group(1))
V.ok(all(ventana["xmin"] <= p <= ventana["xmax"] and ventana["ymin"] <= q <= ventana["ymax"] for p, q in coords)
     and (ventana["xmax"] - ventana["xmin"]) * esc <= 41.9,
     "figura: la ventana contiene todos los puntos y rótulos marcados y su ancho (xmax − xmin)·x cabe en 41.9 mm")

# =============================================================================================
# 6. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
gem = puntos((AQUI / "practica.tex").read_text(encoding="utf-8"))
G1, G2 = gem[1], gem[2]
G2r = refl(G2)
V.ok(G1[1] > 0 and G2[1] > 0 and G2r == (12, -4) and (G1, G2) != (P1, P2),
     "gemela: P1 = (0, 1) y P2 = (12, 4) del mismo lado del eje (hay que reflejar); P2' = (12, −4)",
     en=("respuestas", "el simétrico de $P_2 = (12, 4)$ respecto del eje $x$"))
V.ok(sp.expand(dist(Q, G2)**2 - dist(Q, G2r)**2) == 0 and sp.expand(dist(Q, G2)**2 - ((12 - x)**2 + 4**2)) == 0,
     "gemela: QP2 = √((12 − x)² + 4²) = QP2'",
     en=("respuestas", "QP_2 = \\sqrt{(12 - x)^2 + 4^2} = QP_2'"))
LGm = suma(G1, G2)
xg, tg = corte_eje(G1, G2r)
LGm2 = sp.diff(LGm, x, 2)
LGm2_forma = 1 / ((x**2 + 1) * sp.sqrt(x**2 + 1)) + 16 / (((x - 12)**2 + 16) * sp.sqrt((x - 12)**2 + 16))
V.ok(sp.simplify(LGm2 - LGm2_forma) == 0 and LGm2_forma.is_positive and sp.diff(LGm, x).subs(x, xg) == 0
     and LGm.subs(x, xg) == dist(G1, G2r),
     "gemela: P1Q + QP2 = P1Q + QP2' ≥ P1P2', con igualdad solo en el corte (suma convexa con derivada nula allí)",
     en=("respuestas", "P_1Q + QP_2 = P_1Q + QP_2' \\ge P_1P_2'"))
V.ok(G1[1] > 0 > G2r[1] and 0 < tg < 1, "gemela: P1 por encima (1 > 0) y P2' por debajo (−4 < 0): un único corte",
     en=("respuestas", "$P_1$ está por encima del eje ($1 > 0$)"))
mg = (G2r[1] - G1[1]) / (G2r[0] - G1[0])
V.confirmar("respuestas", "m", mg)
V.ok(G1[0] == 0 and mg * G2r[0] + G1[1] == G2r[1] and mg == R(-5, 12),
     "gemela: recta P1P2': y = 1 − (5/12)x pasa por (0, 1) y (12, −4)",
     en=("respuestas", "Recta $P_1P_2'$: \\M{y = 1 - \\dfrac{5}{12}\\,x}"))
V.ok(sp.solve(G1[1] + mg * x, x) == [xg] and xg == R(12, 5) and G1[0] < xg < G2[0],
     "gemela: 1 − (5/12)x = 0 ⇔ x = 12/5, y 0 < 12/5 < 12",
     en=("respuestas", "1 - \\dfrac{5}{12}\\,x = 0 \\iff x = \\dfrac{12}{5}"))
V.ok(dist(G1, G2r) == sp.sqrt(12**2 + 5**2) == sp.sqrt(169) == 13,
     "gemela: P1P2' = √(12² + 5²) = √169 = 13 (terna 5, 12, 13: longitud mínima entera, como el 5 del problema)",
     en=("respuestas", "P_1P_2' = \\sqrt{12^2 + 5^2} = \\sqrt{169} = 13"))
xg_mal, tg_mal = corte_eje(G1, G2)
V.ok(xg_mal == -4 and (G2[1] - G1[1]) / (G2[0] - G1[0]) == R(1, 4) and not (0 <= tg_mal <= 1)
     and LGm.subs(x, -4) == sp.sqrt(17) + 4 * sp.sqrt(17) == 5 * sp.sqrt(17)
     and abs(float(5 * sp.sqrt(17)) - 20.6) < 0.05 and LGm.subs(x, -4) > dist(G1, G2r),
     "gemela, «Si se obtuvo −4»: la recta P1P2, y = 1 + x/4, corta al eje en x = −4, fuera de [0, 12]; allí la suma es "
     "√17 + 4√17 = 5√17 ≈ 20.6 > 13")
V.ok(xg != x_Q and xg.q == 5 and (G1[1] * G2[0]) / (G1[1] + G2[1]) == xg
     and G1[1] / G2[1] != P1[1] / P2[1],
     "gemela: respuesta única y limpia 12/5 = 12·1/(1 + 4), distinta de la del problema y con otra razón de alturas")
V.clave_ajena([xg])

V.fin()
