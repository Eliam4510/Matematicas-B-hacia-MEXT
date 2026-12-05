"""Verificación de MEXT 2013 · Sección 1 · Pregunta 2 (B2013-1-2)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
x, y, k, m = V.simbolos("x y k m")
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def coefs(expr, var):
    """Coeficientes de expr como polinomio en var, de mayor a menor grado."""
    return sp.Poly(sp.expand(expr), var).all_coeffs()


def punto_fijo(expr):
    """Puntos (x, y) en los que expr (polinomio en k) se anula para todo k."""
    return sp.solve(coefs(expr, k), [x, y], dict=True)


# ---------------------------------------------------------------------------------------------
# 1. Solución del oficial: (2k + 1)x − (k − 2)y + 3k − 1 = 0 para todo k
# ---------------------------------------------------------------------------------------------
E = (2 * k + 1) * x - (k - 2) * y + 3 * k - 1
L1, L2 = 2 * x - y + 3, x + 2 * y - 1
V.ok(sp.expand(E - (k * L1 + L2)) == 0 and coefs(E, k) == [L1, L2],
     "solución: (2k + 1)x − (k − 2)y + 3k − 1 = k(2x − y + 3) + (x + 2y − 1); coeficientes en k: 2x − y + 3 y x + 2y − 1")
# particularizaciones k = 0 y k = 1: L2 = 0 y L1 + L2 = 0, de donde L1 = 0
V.ok(sp.expand(E.subs(k, 0) - L2) == 0 and sp.expand(E.subs(k, 1) - (L1 + L2)) == 0
     and sp.expand(E.subs(k, 1) - E.subs(k, 0) - L1) == 0,
     "solución: con k = 0 queda x + 2y − 1 = 0; con k = 1, (2x − y + 3) + (x + 2y − 1) = 0; restando, 2x − y + 3 = 0",
     en=[("solucion", r"Debe cumplirse con $k = 0$ y con $k = 1$"), ("solucion", r"Restando la primera de la segunda")])
V.ok(sp.Poly(E, k).degree() == 1 and sp.expand(E.subs({x: -1, y: 1})) == 0,
     "solución: E es de primer grado en k; con k·0 + 0 = 0 en (−1, 1) vale para todo k",
     en=("solucion", r"Los dos paréntesis son nulos y, recíprocamente"))
d12 = 2 * 2 - 1 * (-1)
sol = sp.solve([L1, L2], [x, y], dict=True)[0]
V.ok(d12 == 5 and sol == {x: -1, y: 1} and sp.expand(2 * L1 + L2) == 5 * x + 5 and sp.expand(2 * L1 + L2 - ((4 * x - 2 * y + 6) + (x + 2 * y - 1))) == 0,
     "solución: δ = 2·2 − 1·(−1) = 5 ≠ 0; duplicando la primera y sumando, 5x + 5 = 0 y x = −1",
     en=("solucion", r"Duplicando la primera y sumando"))
V.ok(sp.solve(sp.Eq(y, 2 * x + 3), y) == [2 * x + 3] and (2 * x + 3).subs(x, -1) == 1,
     "solución: y = 2x + 3 = 1 con x = −1",
     en=("solucion", r"De $2x - y + 3 = 0$: $y = 2x + 3"))
V.ok(sp.expand(E.subs({x: -1, y: 1})) == 0 and L1.subs({x: -1, y: 1}) == 0 and L2.subs({x: -1, y: 1}) == 0
     and punto_fijo(E) == [{x: -1, y: 1}],
     "solución: en (−1, 1) ambos paréntesis se anulan y E = 0 para todo k; es el único punto fijo",
     en=("solucion", r"Comprobación: $k\,(2 \cdot (-1) - 1 + 3)"))
V.confirmar("solucion", "x", sol[x])
V.confirmar("solucion", "y", sol[y])
V.clave([sol[x], sol[y]])

# ---------------------------------------------------------------------------------------------
# 2. Discusión
# ---------------------------------------------------------------------------------------------
# k = 2 da la vertical x = −1 y k = −1/2 la horizontal y = 1
V.ok(sp.expand(E.subs(k, 2)) == 5 * x + 5 and sp.solve(E.subs(k, 2), x) == [-1]
     and sp.expand(E.subs(k, -sp.Rational(1, 2))) == sp.Rational(5, 2) * y - sp.Rational(5, 2)
     and sp.solve(E.subs(k, -sp.Rational(1, 2)), y) == [1],
     "generalización: k = 2 da 5x + 5 = 0 (vertical x = −1) y k = −1/2 da 5y/2 − 5/2 = 0 (horizontal y = 1)")
# pendiente y despeje de k
pend = sp.solve(E, y)[0].diff(x)
mk = (2 * k + 1) / (k - 2)
V.ok(sp.simplify(pend - mk) == 0, "generalización: la pendiente de la recta de parámetro k es (2k + 1)/(k − 2)")
V.ok(sp.expand(m * (k - 2) - (2 * k + 1) - (k * (m - 2) - (2 * m + 1))) == 0
     and sp.solve(sp.Eq(k * (m - 2), 2 * m + 1), k) == [(2 * m + 1) / (m - 2)]
     and sp.simplify(mk.subs(k, (2 * m + 1) / (m - 2)) - m) == 0
     and sp.solve(sp.Eq(k * (2 - 2), 2 * 2 + 1), k) == [],
     "generalización: m(k − 2) = 2k + 1 ⇔ k(m − 2) = 2m + 1; k = (2m + 1)/(m − 2) para m ≠ 2 y, con m = 2, 0 = 5: ningún k",
     en=[("solucion", r"m\,(k - 2) = 2k + 1 \iff k\,(m - 2) = 2m + 1"), ("solucion", r"k = \dfrac{2m + 1}{m - 2}")])
# la familia contiene toda recta por P salvo L1 = 0 (pendiente 2): comprobamos que (2k+1)/(k−2) ≠ 2 para todo k ≠ 2
V.ok(sp.simplify(mk - 2) == sp.Rational(5, 1) / (k - 2) and sp.solve(sp.Eq(mk, 2), k) == [],
     "generalización: (2k + 1)/(k − 2) − 2 = 5/(k − 2) ≠ 0, así que la pendiente 2 (la de L1 = 0) no se alcanza")
# L1 = 0 pasa por P y no es miembro de la familia: no es proporcional a E(k) para ningún k
r1, r2 = (2 * k + 1, -(k - 2), 3 * k - 1), (2, -1, 3)
prop = [sp.expand(r1[i_] * r2[j_] - r1[j_] * r2[i_]) for i_, j_ in ((0, 1), (0, 2), (1, 2))]
V.ok(L1.subs({x: -1, y: 1}) == 0 and sp.solve(prop, k) == [],
     "generalización: L1 = 0 pasa por P(−1, 1) y ningún k hace proporcional E(k) a 2x − y + 3")
# Este problema y el 82: la tercera recta a x − y + 3 = a·x + (3 − y)
V.ok(sp.expand((x * k - y + 3) - (k * x + (3 - y))) == 0 and sp.solve([x, 3 - y], [x, y], dict=True) == [{x: 0, y: 3}],
     "generalización: a x − y + 3 = a·x + (3 − y) es la familia de centro (0, 3) (corte de x = 0 y y = 3)")
cita_concurrencia = filas["B2013-1-3"]
recta_primera = x + 2 * y - 1
recta_segunda = x - y + 2
coef_cita = sp.Integer(cita_concurrencia["clave"])
V.ok(all(recta in cita_concurrencia["enunciado"]
         for recta in ("x + 2y - 1 = 0", "x - y + 2 = 0", "ax - y + 3 = 0"))
     and sp.expand(E.subs(k, 0) - recta_primera) == 0
     and sp.expand(E.subs(k, -3) + 5 * recta_segunda) == 0
     and coef_cita * x - y + 3 == L1
     and sp.solve([recta_primera, recta_segunda], (x, y), dict=True) == punto_fijo(E),
     "cita B2013-1-3: los miembros k = 0 y k = −3 y la recta excepcional L1 = 0 pasan por el mismo punto")

# Método directo: k = 2 y k = 0
V.ok(sp.expand(E.subs(k, 2) - (5 * x + 5)) == 0 and sp.solve(E.subs(k, 2), x) == [-1],
     "directo: con k = 2, 5x + 5 = 0 y x = −1 (el coeficiente de y se anula, (2k + 1)x = 5x y 3k − 1 = 5)",
     en=("solucion", r"Con $k = 2$ se anula el coeficiente de $y$"))
V.ok(sp.solve(E.subs(k, 0).subs(x, -1), y) == [1] and (-1 + 2 * 1 - 1) == 0,
     "directo: con k = 0, x + 2y − 1 = 0 y, con x = −1, y = 1",
     en=("solucion", r"Con $k = 0$: $x + 2y - 1 = 0$, y con $x = -1$"))
# condiciones necesarias: dos valores de k determinan el único punto candidato cuando las dos rectas se cortan
cand = sp.solve([E.subs(k, 2), E.subs(k, 0)], [x, y], dict=True)
V.ok(cand == [{x: -1, y: 1}] and sp.expand(E.subs(cand[0])) == 0,
     "directo: los valores k = 2 y k = 0 dan el único candidato (−1, 1), y la forma agrupada lo confirma")

# Trampa: −(k − 2)y mal distribuido → x − 2y − 1; punto (−7/3, −5/3)
E_mal = (2 * k + 1) * x + (-k * y - 2 * y) + 3 * k - 1
c_mal = coefs(E_mal, k)
V.ok(sp.expand(E_mal - (k * (2 * x - y + 3) + (x - 2 * y - 1))) == 0 and c_mal == [2 * x - y + 3, x - 2 * y - 1],
     "Trampa: con −(k − 2)y = −ky − 2y la agrupación queda k(2x − y + 3) + (x − 2y − 1)")
p_mal = sp.solve(c_mal, [x, y], dict=True)[0]
V.ok(p_mal == {x: -sp.Rational(7, 3), y: -sp.Rational(5, 3)},
     "Trampa: 2x − y + 3 = 0 y x − 2y − 1 = 0 dan (−7/3, −5/3)")
V.ok(sp.expand(-(k - 2) * y - (-k * y + 2 * y)) == 0 and sp.expand(-(k - 2) * y - (-k * y - 2 * y)) != 0,
     "Trampa: el signo correcto es −(k − 2)y = −ky + 2y")
V.ok(E.subs(k, 2) == 5 * x + 5 and (5 * p_mal[x] + 5) != 0 and (5 * p_mal[x] + 5) == -sp.Rational(20, 3),
     "Comprobación: con k = 2 la ecuación original da 5x + 5 = 0; en x = −7/3 vale −20/3 ≠ 0")

# ---------------------------------------------------------------------------------------------
# 3. Prácticas
# ---------------------------------------------------------------------------------------------
# Gemela: (k + 1)x − (k − 3)y − 5k + 3 = 0
G = (k + 1) * x - (k - 3) * y - 5 * k + 3
GL1, GL2 = x - y - 5, x + 3 * y + 3
V.ok(sp.expand(G - (k * GL1 + GL2)) == 0 and coefs(G, k) == [GL1, GL2],
     "gemela: (k + 1)x − (k − 3)y − 5k + 3 = k(x − y − 5) + (x + 3y + 3)")
dG = 1 * 3 - 1 * (-1)
solG = sp.solve([GL1, GL2], [x, y], dict=True)[0]
V.confirmar("respuestas", "delta", dG)
V.confirmar("respuestas", "x", solG[x])
V.confirmar("respuestas", "y", solG[y])
V.ok(solG == {x: 3, y: -2} and sp.expand(G.subs(solG)) == 0 and punto_fijo(G) == [solG],
     "gemela: el único punto fijo es (3, −2) y G = 0 en él para todo k")
V.ok(sp.expand(G.subs(k, 0) - GL2) == 0 and sp.expand(G.subs(k, 1) - (GL1 + GL2)) == 0
     and sp.expand(G.subs(k, 1) - G.subs(k, 0) - GL1) == 0,
     "gemela: k = 0 da x + 3y + 3 = 0; k = 1, (x − y − 5) + (x + 3y + 3) = 0; la resta da x − y − 5 = 0",
     en=[("respuestas", r"Debe cumplirse con $k = 0$ y con $k = 1$: $x + 3y + 3 = 0$"), ("respuestas", r"Restando la primera de la segunda: $x - y - 5 = 0$")])
V.ok(sp.expand((GL1 - GL2) - (-4 * y - 8)) == 0 and sp.solve(-4 * y - 8, y) == [-2] and (-2 + 5) == 3,
     "gemela: (x − y − 5) − (x + 3y + 3) = −4y − 8 = 0, y = −2; x = y + 5 = 3",
     en=[("respuestas", r"Restando: $(x - y - 5) - (x + 3y + 3)"), ("respuestas", r"De $x - y - 5 = 0$: $x = y + 5")])
V.ok(sp.expand(G.subs(solG)) == 0 and (GL1.subs(solG), GL2.subs(solG)) == (0, 0),
     "gemela: comprobación en (3, −2): ambos paréntesis nulos",
     en=("respuestas", r"Comprobación: $k\,(3 + 2 - 5)"))
G_mal = (k + 1) * x + (-k * y - 3 * y) - 5 * k + 3
p_mal_g = sp.solve(coefs(G_mal, k), [x, y], dict=True)[0]
V.ok(p_mal_g == {x: 9, y: 4} and coefs(G_mal, k)[1] == x - 3 * y + 3 and sp.expand(G.subs(k, 3)) == 4 * x - 12
     and 4 * 9 - 12 != 0 and sp.solve(G.subs(k, 3), x) == [3],
     "gemela SiSeObtuvo: con −ky − 3y sale la segunda recta x − 3y + 3 = 0 y el punto (9, 4); con k = 3 la ecuación original da 4x − 12 = 0, x = 3")
V.ok(solG[x] != -1 and solG[y] != 1 and solG != sol and (3, -2) != (-1, 1),
     "gemela: la respuesta (3, −2) no coincide con la del oficial (−1, 1)")

# Variación: (k² + 2k + 3)x + (2k² + k − 1)y + 2k² − 5k − 15 = 0
W = (k**2 + 2 * k + 3) * x + (2 * k**2 + k - 1) * y + 2 * k**2 - 5 * k - 15
cw = coefs(W, k)
V.ok(cw == [x + 2 * y + 2, 2 * x + y - 5, 3 * x - y - 15]
     and sp.expand(W - (k**2 * (x + 2 * y + 2) + k * (2 * x + y - 5) + (3 * x - y - 15))) == 0,
     "variación: agrupando por potencias de k, los coeficientes son x + 2y + 2, 2x + y − 5 y 3x − y − 15")
solW = sp.solve(cw[:2], [x, y], dict=True)[0]
V.confirmar("respuestas", "x", solW[x])
V.confirmar("respuestas", "y", solW[y])
V.ok(solW == {x: 4, y: -3} and cw[2].subs(solW) == 0 and punto_fijo(W) == [solW] and sp.expand(W.subs(solW)) == 0,
     "variación: las dos primeras ecuaciones dan (4, −3), la tercera se cumple y es el único punto",
     en=[("respuestas", r"Los tres paréntesis deben ser nulos"), ("respuestas", r"Tercera ecuación")])
V.ok(sp.expand((2 * (-2 - 2 * y) + y - 5) - (-3 * y - 9)) == 0 and sp.solve(-3 * y - 9, y) == [-3]
     and (-2 - 2 * (-3)) == 4,
     "variación: x = −2 − 2y; 2(−2 − 2y) + y − 5 = −3y − 9 = 0, y = −3, x = 4",
     en=[("respuestas", r"De la primera, $x = -2 - 2y$"), ("respuestas", r"$x = -2 - 2 \cdot (-3) = 4$")])
V.ok([solW[x], solW[y]] != [-1, 1] and sp.Poly(W, k).degree() == 2,
     "variación: k aparece al cuadrado (tres condiciones sobre dos incógnitas) y la respuesta (4, −3) no coincide con la del oficial")

# Transferencia: circunferencias x² + y² + (k − 4)x + (k − 2)y − 6k − 4 = 0
T = x**2 + y**2 + (k - 4) * x + (k - 2) * y - 6 * k - 4
TL, TC = x + y - 6, x**2 + y**2 - 4 * x - 2 * y - 4
V.ok(sp.expand(T - (k * TL + TC)) == 0 and coefs(T, k) == [TL, TC],
     "transferencia: la ecuación es k(x + y − 6) + (x² + y² − 4x − 2y − 4)",
     en=("respuestas", r"Para todo $k$: $x + y - 6 = 0$"))
cent = sp.solve([TL, TC], [x, y], dict=True)
V.ok(sorted((c[x], c[y]) for c in cent) == [(2, 4), (5, 1)] and sp.expand(sp.expand(TC.subs(y, 6 - x)) - (2 * x**2 - 14 * x + 20)) == 0
     and sp.expand(2 * x**2 - 14 * x + 20 - 2 * (x - 2) * (x - 5)) == 0,
     "transferencia: y = 6 − x en la circunferencia da 2x² − 14x + 20 = 2(x − 2)(x − 5) = 0; puntos (2, 4) y (5, 1)",
     en=[("respuestas", r"De la primera, $y = 6 - x$"), ("respuestas", r"x^2 - 7x + 10 = (x - 2)(x - 5) = 0"),
         ("respuestas", r"$y = 6 - x$ da los puntos")])
V.ok(all(sp.expand(T.subs({x: px, y: py})) == 0 for px, py in [(2, 4), (5, 1)])
     and sp.expand(T.subs({x: 2, y: 4}) - (20 + 2 * (k - 4) + 4 * (k - 2) - 6 * k - 4)) == 0
     and sp.expand(T.subs({x: 5, y: 1}) - (26 + 5 * (k - 4) + (k - 2) - 6 * k - 4)) == 0,
     "transferencia: ambos puntos anulan la ecuación para todo k",
     en=[("respuestas", r"Comprobación en $(2, 4)$"), ("respuestas", r"Comprobación en $(5, 1)$")])
V.ok(punto_fijo(T) == [{x: 2, y: 4}, {x: 5, y: 1}] or sorted((s[x], s[y]) for s in punto_fijo(T)) == [(2, 4), (5, 1)],
     "transferencia: exactamente dos puntos fijos, (2, 4) y (5, 1)")
V.ok(sp.simplify(((k - 4) ** 2 + (k - 2) ** 2) / 4 + 6 * k + 4 - ((k + 3) ** 2 + 9) / 2) == 0
     and all(((k_ + 3) ** 2 + 9) / 2 > 0 for k_ in (-3, 0, 1)),
     "transferencia: para todo k real es una circunferencia genuina, r² = ((k + 3)² + 9)/2 > 0")
V.ok(sp.expand(sp.expand(TC.subs({x: 2, y: 4})) ) == 0 and TC.subs({x: 5, y: 1}) == 0 and TL.subs({x: 5, y: 1}) == 0,
     "transferencia SiSeObtuvo: la recta corta a la circunferencia en dos puntos y los dos pertenecen a la familia")

# Combinada: punto fijo del haz y desigualdad de distancia al origen.
k_am, p_am, q_am = sp.symbols("k_am p_am q_am", real=True)
hx_am = (k_am + 1) * x + (1 - k_am) * y + k_am - 3
norm_am = sp.expand((k_am + 1)**2 + (1 - k_am)**2)
V.ok(sp.expand(hx_am - (k_am * (x - y + 1) + (x + y - 3))) == 0
     and sp.solve(sp.Poly(hx_am, k_am).all_coeffs(), [x, y]) == {x: 1, y: 2}
     and hx_am.subs({x: 1, y: 2}).expand() == 0 and sp.Matrix([[1, -1], [1, 1]]).det() == 2,
     "combinada (1): la familia es k(x − y + 1) + (x + y − 3) y su único punto fijo es (1, 2)",
     en=[("respuestas:combinada", "La ecuación equivale"), ("respuestas:combinada", "El punto fijo anula")])
def dist_am(kk):
    a, b, c = kk + 1, 1 - kk, kk - 3
    return sp.Abs(c) / sp.sqrt(a**2 + b**2)
muestra_am = [sp.Rational(n, 2) for n in range(-30, 31)]
V.ok(norm_am == 2 * k_am**2 + 2 and all(dist_am(kk) == sp.Abs(kk - 3) / sp.sqrt(2 * kk**2 + 2) for kk in muestra_am)
     and norm_am.subs(k_am, 0) > 0,
     "combinada (2): d(k) = |k − 3|/√(2k² + 2); el radicando es positivo para todo k real",
     en=("respuestas:combinada", "Distancia del origen"))
V.ok(all((dist_am(kk) <= 1) == ((kk - 3)**2 <= 2 * kk**2 + 2) for kk in muestra_am)
     and sp.expand(2 * k_am**2 + 2 - (k_am - 3)**2 - (k_am**2 + 6 * k_am - 7)) == 0,
     "combinada (2): d(k) ≤ 1 equivale a (k − 3)² ≤ 2k² + 2, y esto a k² + 6k − 7 ≥ 0",
     en=[("respuestas:combinada", r"d(k) \le 1 \iff (k - 3)^2"), ("respuestas:combinada", r"(k - 3)^2 \le 2k^2 + 2 \iff")])
region_am = sp.solve_univariate_inequality(k_am**2 + 6 * k_am - 7 >= 0, k_am, relational=False)
V.ok(sp.expand((k_am + 7) * (k_am - 1) - (k_am**2 + 6 * k_am - 7)) == 0
     and region_am == sp.Union(sp.Interval(-sp.oo, -7), sp.Interval(1, sp.oo))
     and all((dist_am(kk) <= 1) == (kk in region_am) for kk in muestra_am),
     "combinada (2): k² + 6k − 7 = (k + 7)(k − 1) ≥ 0 si y solo si k ≤ −7 o k ≥ 1 (comprobado con 61 valores de k)",
     en=("respuestas:combinada", r"(k + 7)(k - 1) \ge 0"))
l1_am, l7_am = [sp.expand(hx_am.subs(k_am, kk)) for kk in (1, -7)]
V.ok(dist_am(1) == 1 and dist_am(-7) == 1 and sp.sqrt(2 * 1 + 2) == 2 and sp.sqrt(2 * 49 + 2) == 10,
     "combinada (2): d(1) = 2/2 = 1 y d(−7) = 10/10 = 1",
     en=("respuestas:combinada", "Comprobación en las raíces"))
V.ok(l1_am == 2 * x - 2 and sp.expand(l7_am - (-2) * (3 * x - 4 * y + 5)) == 0
     and all(sp.Abs(sp.Integer(c_)) / sp.sqrt(a_**2 + b_**2) == 1 and a_ + 2 * b_ + c_ == 0 for (a_, b_, c_) in [(1, 0, -1), (3, -4, 5)])
     and (3 * x - 4 * y + 5).subs({x: -sp.Rational(3, 5), y: sp.Rational(4, 5)}) == 0
     and sp.Rational(3, 5)**2 + sp.Rational(4, 5)**2 == 1,
     "combinada (2): ℓ₁ es x = 1 y ℓ₋₇ es 3x − 4y + 5 = 0: tangentes a x² + y² = 1 por (1, 2) (contactos (1, 0) y (−3/5, 4/5))",
     en=("respuestas:combinada", r"$\ell_1$ es la recta"))
V.ok(dist_am(0) == 3 / sp.sqrt(2) and abs(float(dist_am(0)) - 2.12) < 0.005 and dist_am(0) > 1 and 0 in sp.Interval(-7, 1) and hx_am.subs(k_am, 0) == x + y - 3,
     "combinada, «Si se obtuvo −7 ≤ k ≤ 1»: con k = 0 la recta x + y − 3 = 0 dista 3/√2 ≈ 2.12 > 1")

# Inversa: evaluar la recta k = 0 y separar la identidad del punto fijo.
fam_am = k_am * (x + y - 5) + p_am * x + 2 * y - q_am
seg_am = fam_am.subs({x: 0, y: sp.Rational(7, 2), k_am: 0})
fij_am = sp.expand(fam_am.subs({x: 11, y: -6}))
coef_am = sp.solve([seg_am, fij_am], [p_am, q_am])
V.ok(seg_am == 7 - q_am and fij_am == 11 * p_am - q_am - 12
     and coef_am == {p_am: sp.Rational(19, 11), q_am: 7}
     and seg_am.subs(coef_am) == fij_am.subs(coef_am) == 0,
     "las condiciones son necesarias y suficientes y dan p = 19/11, q = 7 de forma única",
     en=[("respuestas:inversa", "Con $k=0$ y el punto"), ("respuestas:inversa", "anulan en $(11,-6)$"),
         ("respuestas:inversa", "el coeficiente de $k$ es")])
V.ok(not any(clave_de_algun_oficial(v) for v in (4, 7, -7, *coef_am.values())),
     "ninguna respuesta numérica nueva es la clave de un oficial de una sola casilla")


# Contrastar las rectas que pgfplots dibuja con sus ecuaciones y la ventana.
figura = (Path(__file__).parent / "figuras/solucion.tex").read_text(encoding="utf-8")
ecuaciones = [2*x - y + 3, x + 2*y - 1, 3*x + y + 2, y - 1]
ventana = (-2.9, 1.6, -2.2, 3.9)
xmin, xmax, ymin, ymax = ventana
trazos = re.findall(r"\\addplot\[[^\]]*domain=([^:]+):([^,]+),[^]]*\]\s*\{([^}]+)\}", figura)
correctos = len(trazos) == len(ecuaciones) and "(axis cs:-1,1) circle" in figura
for (inicio, fin, formula), ecuacion in zip(trazos, ecuaciones):
    curva = sp.sympify(formula, locals={"x": x})
    correctos &= sp.simplify(ecuacion.subs(y, curva)) == 0 and curva.subs(x, -1) == 1
    for extremo in (sp.Rational(inicio), sp.Rational(fin)):
        correctos &= xmin <= float(extremo) <= xmax and ymin <= float(curva.subs(x, extremo)) <= ymax
V.ok(correctos, "figura: todas las rectas dibujadas satisfacen sus ecuaciones, pasan por P y caben en la ventana")

vertical = re.search(r"\\draw\[[^\]]+\] \(axis cs:([^,]+),([^)]+)\) -- \(axis cs:([^,]+),([^)]+)\)", figura)
V.ok(vertical is not None and all(float(vertical[i]) == -1 for i in (1, 3))
     and all(ymin <= float(vertical[i]) <= ymax for i in (2, 4)),
     "figura: para k=2 se dibuja x=-1 dentro de la ventana")

V.fin()
