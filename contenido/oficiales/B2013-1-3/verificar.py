"""Verificación de MEXT 2013 · Sección 1 · Pregunta 3 (B2013-1-3)."""
import re
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
x, y, a, m, t = V.simbolos("x y a m t")
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def delta(r1, r2):
    """a1 b2 − a2 b1 de dos rectas (a, b, c)."""
    return r1[0] * r2[1] - r2[0] * r1[1]


def corte(r1, r2):
    s = sp.solve([r1[0] * x + r1[1] * y + r1[2], r2[0] * x + r2[1] * y + r2[2]], [x, y], dict=True)
    return s[0] if s else None


def det3(rs):
    return sp.Matrix(rs).det()


# ---------------------------------------------------------------------------------------------
# 1. Solución del oficial: (1, 2, −1), (1, −1, 2), (a, −1, 3)
# ---------------------------------------------------------------------------------------------
R1, R2, R3 = (1, 2, -1), (1, -1, 2), (a, -1, 3)
d12 = delta(R1, R2)
V.confirmar("solucion", "delta", d12)
P = corte(R1, R2)
V.ok(d12 == -3 and P == {x: -1, y: 1}, "solución: δ = −3 ≠ 0 y las dos primeras se cortan en P(−1, 1)",
     en=[("solucion", r"\delta = 1 \cdot (-1) - 1 \cdot 2"), ("solucion", r"Restando las ecuaciones")])
V.confirmar("solucion", "x", P[x])
V.confirmar("solucion", "y", P[y])
cond_a = R3[0] * P[x] + R3[1] * P[y] + R3[2]
a_sol = sp.solve(cond_a, a)
V.ok(a_sol == [2] and sp.expand(cond_a + a - 2) == 0, "solución: la tercera pasa por P ⇔ −a + 2 = 0 ⇔ a = 2",
     en=("solucion", r"a \cdot (-1) - 1 + 3 = 0"))
V.confirmar("solucion", "a", a_sol[0])
V.clave([a_sol[0]])

# comprobación independiente: el determinante 3 × 3 vale 3a − 6 y se anula solo en a = 2
D = det3([R1, R2, R3])
V.ok(sp.expand(D - (3 * a - 6)) == 0 and sp.solve(D, a) == [2],
     "discusión: |1 2 −1; 1 −1 2; a −1 3| = 1·(−1) − 2(3 − 2a) − (a − 1) = 3a − 6, nulo solo en a = 2",
     en=("solucion", r"\begin{vmatrix} 1 & 2 & -1 \\ 1 & -1 & 2 \\ a & -1 & 3 \end{vmatrix}"))
V.ok(sp.expand(1 * (-1) - 2 * (3 - 2 * a) - (a - 1) - (3 * a - 6)) == 0,
     "discusión: el desarrollo por la primera fila coincide con 3a − 6",
     en=("solucion", r"3a - 6 = 0 \iff a = 2"))
# 3 ecuaciones, 2 incógnitas: con δ ≠ 0 (rango 2) el sistema es compatible exactamente cuando det = 0
V.ok(sp.Matrix([R1[:2], R2[:2], (a, -1)]).rank() == 2 and D.subs(a, 2) == 0 and D.subs(a, 3) != 0
     and sp.solve([R1[0] * x + R1[1] * y + R1[2], R2[0] * x + R2[1] * y + R2[2], 3 * x - y + 3], [x, y], dict=True) == [],
     "discusión (Rouché–Frobenius): rango de los coeficientes 2; con a = 3 el sistema es incompatible (det ≠ 0)")

# Generalización: una recta px + qy + r = 0 pasa por P(−1, 1) ⇔ −p + q + r = 0; el coeficiente de a es la abscisa de P
p_, q_, r_ = V.simbolos("p_ q_ r_")
V.ok(sp.expand((p_ * P[x] + q_ * P[y] + r_) - (-p_ + q_ + r_)) == 0
     and sp.expand(R3[0] * P[x] + R3[1] * P[y] + R3[2] - (-a + 2)) == 0
     and sp.diff(R3[0] * P[x] + R3[1] * P[y] + R3[2], a) == P[x] and P[x] != 0,
     "generalización: px + qy + r pasa por P(−1, 1) ⇔ −p + q + r = 0; aquí −a + 2, con coeficiente de a igual a la abscisa de P (−1 ≠ 0)")
# si P estuviera en el eje y, la condición no dependería de a
xP0 = sp.Symbol("xP0")
V.ok(sp.diff(a * 0 - 1 * y + 3, a) == 0 and sp.diff(a * xP0 - y + 3, a) == xP0,
     "generalización: con abscisa 0 de P, la condición ax − y + 3 = 0 no depende de a")
# haz de centro (0, 3): la tercera recta es y = ax + 3, pasa por (0, 3) para todo a y por P solo si a = 2
V.ok(sp.simplify((a * 0 - 3 + 3)) == 0 and sp.solve(sp.Eq(P[y], a * P[x] + 3), a) == [2]
     and sp.Rational(1 - 3, -1 - 0) == 2,
     "generalización/directo: y = ax + 3 pasa por (0, 3) y por P(−1, 1) solo con a = (1 − 3)/(−1 − 0) = 2",
     en=("solucion", r"a = \dfrac{1 - 3}{-1 - 0} = 2"))

# ---------------------------------------------------------------------------------------------
# 2. Trampa: tener tres pendientes distintas solo garantiza cruces por pares.
# ---------------------------------------------------------------------------------------------
pend = {"L1": -sp.Rational(1, 2), "L2": sp.Integer(1)}
V.ok(pend["L1"] == -sp.Rational(1, 2) and pend["L2"] == 1 and (-R1[0] / sp.Integer(R1[1])) == pend["L1"]
     and (-R2[0] / sp.Integer(R2[1])) == pend["L2"],
     "Trampa: pendientes de las dos primeras rectas, −1/2 y 1 (y = (1 − x)/2, y = x + 2)")
for nombre, aval, otra in (("a = 1", 1, R2), ("a = −1/2", -sp.Rational(1, 2), R1)):
    r3 = (aval, -1, 3)
    # paralela a la otra y distinta: δ = 0 y no proporcionales en el término independiente
    par = delta(r3, otra) == 0 and sp.Matrix([[r3[0], r3[2]], [otra[0], otra[2]]]).det() != 0
    V.ok(par and corte(r3, otra) is None,
         f"Trampa: con {nombre} la tercera es paralela y distinta de otra recta: sin punto común (no hay concurrencia)")
V.ok(sp.expand((2 * (-sp.Rational(1, 2) * x - y + 3)) - (-x - 2 * y + 6)) == 0,
     "Trampa: con a = −1/2 la tercera es −x/2 − y + 3 = 0, es decir, x + 2y − 6 = 0, paralela a x + 2y − 1 = 0")
# las pendientes de las rectas (a = 1, −1/2) son los únicos valores de a que dan paralelismo con alguna de las dos
par_vals = set(sp.solve(delta((a, -1, 3), R1), a)) | set(sp.solve(delta((a, -1, 3), R2), a))
V.ok(par_vals == {1, -sp.Rational(1, 2)} and 2 not in par_vals,
     "Comprobación: la tercera es paralela a otra recta solo si a = 1 o a = −1/2; la respuesta a = 2 no lo es")
V.ok(R3[0] * P[x] + R3[1] * P[y] + R3[2] == -a + 2 and (-a + 2).subs(a, 1) != 0 and (-a + 2).subs(a, -sp.Rational(1, 2)) != 0,
     "Comprobación: evaluar la tercera en P da −a + 2, que no se anula con a = 1 ni con a = −1/2")

# Remisión a otro oficial: familia con parámetro (sin adelantar su respuesta)
V.ok("(2k+1)x - (k-2)y + 3k - 1 = 0" in filas["B2013-1-2"]["enunciado"] and "for every" in filas["B2013-1-2"]["enunciado"],
     "cita B2013-1-2: ecuación con parámetro k «para todo k» (punto común a todas las rectas de la familia)")

# ---------------------------------------------------------------------------------------------
# 3. Prácticas
# ---------------------------------------------------------------------------------------------
# Gemela: (3, 1, −5), (1, −2, −4), (a, −1, 7) -> P(2, −1), a = −4
G1, G2, G3 = (3, 1, -5), (1, -2, -4), (a, -1, 7)
dG = delta(G1, G2)
V.confirmar("respuestas", "delta", dG)
PG = corte(G1, G2)
aG = sp.solve(G3[0] * PG[x] + G3[1] * PG[y] + G3[2], a)
V.confirmar("respuestas", "a", aG[0])
V.confirmar("respuestas", "y", PG[y])
V.ok(dG == -7 and PG == {x: 2, y: -1} and aG == [-4] and sp.Matrix([G1, G2, (aG[0], -1, 7)]).det() == 0,
     "gemela: δ = −7, P(2, −1), a = −4; el determinante de los coeficientes con a = −4 es nulo",
     en=[("respuestas", r"\delta = 3 \cdot (-2) - 1 \cdot 1"), ("respuestas", r"Restando $x - 2y - 4 = 0$, multiplicada por $3$")])
V.ok(sp.expand((G1[0] * x + G1[1] * y + G1[2]) - (3 * (x - 2 * y - 4)) - (7 * y + 7)) == 0,
     "gemela: (3x + y − 5) − (3x − 6y − 12) = 7y + 7",
     en=("respuestas", r"$(3x + y - 5) - (3x - 6y - 12) = 7y + 7 = 0$"))
V.ok(sp.expand(sp.expand(G3[0] * PG[x] + G3[1] * PG[y] + G3[2]) - (2 * a + 8)) == 0,
     "gemela: la tercera en P(2, −1): 2a + 8 = 0",
     en=("respuestas", r"a \cdot 2 - (-1) + 7 = 0"))
V.ok(sp.solve(a * PG[x] + PG[y] + G3[2], a) == [-3] and aG == [-4],
     "gemela, SiSeObtuvo: sumar la ordenada en vez de restarla da a = −3")
V.ok(delta((-3, -1, 7), G1) == 0 and sp.Matrix([[-3, 7], [3, -5]]).det() != 0 and corte((-3, -1, 7), G1) is None
     and sp.expand(-(-3 * x - y + 7) - (3 * x + y - 7)) == 0 and -sp.Integer(G1[0]) == -3,
     "gemela SiSeObtuvo: con a = −3 la tercera, 3x + y − 7 = 0, es paralela y distinta de la primera (pendiente −3)")
V.ok(aG[0] not in [2, -1, 1] and PG != P and aG[0] != 2,
     "gemela: ninguna respuesta coincide con la del oficial (a = 2, P(−1, 1))")

# Variación: (1, −1, −2), (m, 1, −3), (3, m, 1): m = −2 o 4
W1, W2, W3 = (1, -1, -2), (m, 1, -3), (3, m, 1)
DW = det3([W1, W2, W3])
V.ok(sp.expand(DW - (-2 * m**2 + 4 * m + 16)) == 0 and sp.expand((1 + 3 * m) + (m + 9) - 2 * (m**2 - 3) - DW) == 0,
     "variación: det = (1 + 3m) + (m + 9) − 2(m² − 3) = −2m² + 4m + 16",
     en=("respuestas", r"(1 + 3m) + (m + 9) - 2(m^2 - 3)"))
sol_m = sp.solve(DW, m)
V.ok(sorted(sol_m) == [-2, 4] and sp.expand(DW + 2 * (m + 2) * (m - 4)) == 0,
     "variación: −2m² + 4m + 16 = −2(m + 2)(m − 4), raíces m = −2 y m = 4",
     en=("respuestas", r"-2(m + 2)(m - 4) = 0"))
dW = delta(W1, W2)
V.confirmar("respuestas", "delta", dW)
V.ok(sp.expand(dW - (m + 1)) == 0 and sp.solve(dW, m) == [-1],
     "variación: δ = 1·1 − m·(−1) = m + 1, nulo solo con m = −1",
     en=("respuestas", r"\delta = 1 \cdot 1 - m \cdot (-1) = m + 1"))
V.ok(dW.subs(m, -2) == -1 and dW.subs(m, 4) == 5,
     "variación: δ(−2) = −1 y δ(4) = 5, no nulos",
     en=("respuestas", "Para $m = -2$, $\\delta = -1$"))
for mv, punto in ((4, {x: 1, y: -1}), (-2, {x: -5, y: -7})):
    w = [W1, (mv, 1, -3), (3, mv, 1)]
    Pw = corte(w[0], w[1])
    V.ok(Pw == punto and 3 * Pw[x] + mv * Pw[y] + 1 == 0 and sp.Matrix(w).det() == 0
         and all(delta(r, s) != 0 for r, s in combinations(w, 2)),
         f"variación: m = {mv}: las tres rectas se cortan en {tuple(punto.values())} y no hay dos paralelas",
         en=("respuestas", f"Comprobación con $m = {mv}$"))
# m = −1: las dos primeras son paralelas distintas y el determinante vale 10 ≠ 0
wm = [W1, (-1, 1, -3), (3, -1, 1)]
V.ok(delta(wm[0], wm[1]) == 0 and corte(wm[0], wm[1]) is None and sp.Matrix(wm).det() == 10
     and -2 * (-1) ** 2 + 4 * (-1) + 16 == 10,
     "variación SiSeObtuvo: m = −1 anula δ (paralelas distintas) y el determinante vale −2 − 4 + 16 = 10 ≠ 0",
     en=("respuestas", r"$-2 - 4 + 16 = 10 \neq 0$"))
V.ok(sorted(sol_m) != [2] and 2 not in sol_m and -1 not in sol_m and {-2, 4} != {-1, 1},
     "variación: la respuesta {−2, 4} no coincide con la de ningún oficial de este tema (a = 2; x = −1, y = 1)")

# Transferencia: x + y + 3 = 0, x − y − 7 = 0; tangente a y = x² en t, t > 0 -> t = 5
T1, T2 = (1, 1, 3), (1, -1, -7)
dT = delta(T1, T2)
V.confirmar("respuestas", "delta", dT)
PT = corte(T1, T2)
V.confirmar("respuestas", "x", PT[x])
V.confirmar("respuestas", "y", PT[y])
tang = sp.expand(sp.diff(x**2, x).subs(x, t) * (x - t) + t**2)           # y = 2t x − t²
cond_t = sp.expand(tang.subs(x, PT[x]) - PT[y])
V.ok(dT == -2 and PT == {x: 2, y: -5} and tang == 2 * t * x - t**2,
     "transferencia: δ = −2 y P(2, −5); la tangente a y = x² en x = t es y = 2tx − t²",
     en=[("respuestas", r"Sumando $x + y + 3 = 0$ y $x - y - 7 = 0$"), ("respuestas", r"Tangente en $x = t$")])
sol_t = sp.solve(cond_t, t)
V.ok(sp.expand((2 * t * 2 - t**2 + 5) + (t**2 - 4 * t - 5)) == 0 and sp.expand(t**2 - 4 * t - 5 - (t - 5) * (t + 1)) == 0
     and sorted(sol_t) == [-1, 5],
     "transferencia: −5 = 4t − t² ⇔ t² − 4t − 5 = (t − 5)(t + 1) = 0, raíces −1 y 5",
     en=[("respuestas", r"Pasa por $\mathrm{P}$: $-5 = 2t \cdot 2 - t^2$"), ("respuestas", r"(t - 5)(t + 1) = 0")])
t_ok = [r for r in sol_t if r > 0]
V.ok(t_ok == [5], "transferencia: con t > 0 queda t = 5", en=("respuestas", r"Como $t > 0$, $t = 5$"))
V.ok(tang.subs({t: 5}) == 10 * x - 25 and (10 * x - 25).subs(x, 2) == -5 and tang.subs(t, -1) == -2 * x - 1
     and (-2 * x - 1).subs(x, 2) == -5,
     "transferencia: la tangente en t = 5 es y = 10x − 25 y pasa por P; la de t = −1, y = −2x − 1, también (se descarta por t > 0)",
     en=[("respuestas", r"Comprobación: la tangente $y = 10x - 25$")])
V.ok(t_ok[0] not in (2, 1, -1) and filas["B2013-1-3"]["clave"] == "2",
     "transferencia: la respuesta t = 5 no coincide con la clave del oficial (a = 2)")

# Combinada: determinante del sistema homogéneo y comprobación geométrica de sus candidatos.
k_am, a_am, b_am = sp.symbols("k_am a_am b_am", real=True)
mat_am = sp.Matrix([[1, 1, -3], [1, k_am - 1, 4 * k_am - 11], [k_am, 2, -69]])
reducida_am = mat_am.copy()
reducida_am[1, :] -= reducida_am[0, :]
det_am = sp.factor(mat_am.det())
V.ok(list(reducida_am[1, :]) == [0, k_am - 2, 4 * (k_am - 2)]
     and sp.expand(det_am - (k_am - 2) * (7 * k_am - 77)) == 0
     and sp.solve(det_am, k_am) == [2, 11],
     "un núcleo no trivial exige determinante cero; la reducción da candidatos 2 y 11",
     en=[("respuestas:combinada", "Un punto común"), ("respuestas:combinada", "Al restar la primera fila"),
         ("respuestas:combinada", "Extrayendo")])
r2_am = mat_am.subs(k_am, 2)
r11_am = mat_am.subs(k_am, 11)
V.ok(r2_am[:, :2].rank() == 1 and r2_am.rank() == 2
     and list(r2_am[0, :]) == list(r2_am[1, :]) == [1, 1, -3]
     and list(r2_am[2, :]) == [2, 2, -69] and sp.Rational(-69, 2) != -3
     and r11_am[:2, :2].det() == 9
     and r11_am * sp.Matrix([7, -4, 1]) == sp.zeros(3, 1),
     "k = 2: las dos primeras rectas coinciden (x + y = 3), la tercera es x + y = 69/2 (paralela, distinta) y el sistema es incompatible; k = 11 tiene el único punto (7, −4)",
     en=[("respuestas:combinada", "Si $k=2$"), ("respuestas:combinada", "Si $k=11$"),
         ("respuestas:combinada", "La tercera también se cumple")])

# Inversa: pendiente perpendicular y ordenada determinada por el punto.
pt_am = sp.Matrix([11, -7, 1])
R_am = sp.Matrix([[7, 11, 0], [3, 4, -5]])
coef_am = sp.solve(
    [-sp.Rational(7, 11) * a_am + 1, sp.Matrix([[a_am, -1, b_am]]).dot(pt_am)],
    [a_am, b_am],
)
V.ok(R_am * pt_am == sp.zeros(2, 1) and R_am[:, :2].det() != 0
     and coef_am == {a_am: sp.Rational(11, 7), b_am: -sp.Rational(170, 7)},
     "P es el punto único de las dos primeras rectas; la perpendicularidad y el paso por P determinan a y b",
     en=[("respuestas:inversa", r"$\mathrm{P}$ cumple"), ("respuestas:inversa", "La primera tiene pendiente"),
         ("respuestas:inversa", "En la tercera recta"), ("respuestas:inversa", "La perpendicularidad determina")])
V.ok(not any(clave_de_algun_oficial(v) for v in (11, 7, -4, *coef_am.values())),
     "ninguna respuesta numérica nueva es la clave de un oficial de una sola casilla")


# Contrastar las rectas que pgfplots dibuja con sus ecuaciones y la ventana.
figura = (Path(__file__).parent / "figuras/solucion.tex").read_text(encoding="utf-8")
ecuaciones = [x + 2*y - 1, x - y + 2, 2*x - y + 3]
ventana = (-3.1, 2.4, -1.4, 4.9)
xmin, xmax, ymin, ymax = ventana
trazos = re.findall(r"\\addplot\[[^\]]*domain=([^:]+):([^,]+),[^]]*\]\s*\{([^}]+)\}", figura)
correctos = len(trazos) == len(ecuaciones) and "(axis cs:-1,1) circle" in figura
for (inicio, fin, formula), ecuacion in zip(trazos, ecuaciones):
    curva = sp.sympify(formula, locals={"x": x})
    correctos &= sp.simplify(ecuacion.subs(y, curva)) == 0 and curva.subs(x, -1) == 1
    for extremo in (sp.Rational(inicio), sp.Rational(fin)):
        correctos &= xmin <= float(extremo) <= xmax and ymin <= float(curva.subs(x, extremo)) <= ymax
V.ok(correctos, "figura: todas las rectas dibujadas satisfacen sus ecuaciones, pasan por P y caben en la ventana")


horizontal = (0, -1, 3)
V.ok(corte(R1, horizontal) == {x: -5, y: 3} and corte(R2, horizontal) == {x: 1, y: 3},
     "Trampa: para a=0 la horizontal corta a las dos rectas en puntos diferentes")
V.fin()
