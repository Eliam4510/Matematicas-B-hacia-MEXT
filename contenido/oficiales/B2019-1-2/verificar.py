"""Verificación de MEXT 2019 · Sección 1 · Pregunta 2 (B2019-1-2).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (vectores, ecuaciones
     con valor absoluto, puntos), con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de las figuras.
Modelo: contenido/oficiales/B2007-1-4/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
x, y, p, q = V.simbolos("x y p q")
R = sp.Rational
M = sp.Matrix


def norma(v):
    return sp.sqrt(sum(c**2 for c in v))


def unit(v):
    n = norma(v)
    return M([c / n for c in v])


def pend(v):
    return sp.simplify(v[1] / v[0])


def casi(a, b):
    """a = b comprobado con precisión de 30 cifras (para expresiones con arctan y tangentes de ángulo mitad)."""
    return abs(sp.N(sp.sympify(a) - sp.sympify(b), 30)) < 1e-25


def dist_recta(P, a, b, c):
    """Distancia del punto P = (X, Y) a la recta aX + bY + c = 0."""
    return sp.simplify(sp.Abs(a * P[0] + b * P[1] + c) / sp.sqrt(a**2 + b**2))


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
O, A, B = M([0, 0]), M([3, 0]), M([3, 4])
OA, OB = norma(A - O), norma(B - O)
V.ok(OA == 3 and OB == 5 and 3**2 + 4**2 == 5**2,
     "OA = 3, OB = √(3² + 4²) = 5 (terna pitagórica); OA→ = (3, 0) y OB→ = (3, 4)",
     en=("solucion", r"\overrightarrow{\mathrm{OA}} = (3, 0)"))
V.confirmar("solucion", "OB", OB)
u, v = unit(A - O), unit(B - O)
V.ok(u == M([1, 0]) and v == M([R(3, 5), R(4, 5)]) and norma(u) == 1 and norma(v) == 1,
     "vectores unitarios u = (1, 0) y v = (3/5, 4/5), de norma 1",
     en=("solucion", r"\vec{u} = \dfrac{1}{3}"))
w = u + v
V.ok(w == M([R(8, 5), R(4, 5)]), "w = u + v = (8/5, 4/5)", en=("solucion", r"\vec{w} = \vec{u} + \vec{v} = \left(1 + \dfrac{3}{5}"))
m_sol = pend(w)
V.confirmar("solucion", "m", m_sol)
V.confirmar("solucion", "y", m_sol * x)
theta = sp.atan2(4, 3)
V.confirmar("solucion", "theta", theta)
V.ok(casi(sp.cos(theta), u.dot(v)) and casi(sp.tan(theta / 2), m_sol) and u.dot(v) == R(3, 5),
     "θ = ∠AOB: cos θ = u·v = 3/5 y tan(θ/2) = 1/2 = pendiente de la bisectriz")
V.clave([m_sol])
V.ok(float(V.fila["puntos"]) == 10 and V.fila["casillas"].split(".")[0] == "1",
     "nota de la respuesta: la clave asigna los 10 puntos a la única casilla")

# comprobación con la equidistancia: (2, 1) está en la recta y dista 1 de OA y de OB
P = (2, 1)
V.ok(P[1] == m_sol * P[0] and dist_recta(P, 0, 1, 0) == 1 and dist_recta(P, 4, -3, 0) == 1
     and (4 * 2 - 3 * 1) == 5 and sp.sqrt(4**2 + 3**2) == 5,
     "Trampa y Discusión: (2, 1) ∈ y = x/2 equidista 1 de OA (y = 0) y 1 de OB (4x − 3y = 0)")
V.ok(4 * B[0] - 3 * B[1] == 0 and 4 * O[0] - 3 * O[1] == 0, "OB: 4x − 3y = 0 pasa por O y por B(3, 4)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: A(p, 0), B(p, q)
r_ = sp.sqrt(p**2 + q**2)
w_gen = M([1 + p / r_, q / r_])
V.ok(sp.simplify(unit(M([p, q])) - M([p / r_, q / r_])).is_zero_matrix and sp.simplify(w_gen[0] - 1 - p / r_) == 0,
     "generalización: u = (1, 0), v = (p, q)/r, w = (1 + p/r, q/r)", en=("solucion", "Suma de unitarios"))
# pendiente por un camino independiente: teorema de la bisectriz, D = (p, AD) con AD = q·p/(p + r)
AD_gen = q * p / (p + r_)
m_gen = sp.simplify(AD_gen / p)
V.confirmar("solucion", "m", m_gen, "generalización: m = q/(p + √(p² + q²)) por el teorema de la bisectriz (AD = pq/(p + r), m = AD/p)")
V.ok(sp.simplify(m_gen - w_gen[1] / w_gen[0]) == 0 and sp.simplify(m_gen.subs({p: 3, q: 4}) - R(1, 2)) == 0
     and R(4, 3 + 5) == R(1, 2),
     "generalización: q/(p + r) = (q/r)/(1 + p/r) y con p = 3, q = 4 vale 4/8 = 1/2")
V.ok(casi(m_gen.subs({p: 3, q: 4}), sp.tan(sp.atan(R(4, 3)) / 2)) and casi(m_gen.subs({p: 12, q: 5}), sp.tan(sp.atan(R(5, 12)) / 2))
     and m_gen.subs({p: 12, q: 5}) == R(1, 5),
     "generalización: m = tan(θ/2) con tan θ = q/p (comprobado con p = 3, q = 4 y con p = 12, q = 5)")
V.ok(all(a * a + b * b != c * c for c in range(1, 5) for a in range(1, c) for b in range(a, c)),
     "no hay terna pitagórica con hipotenusa menor que 5: (3, 4, 5) es la más pequeña")
med = sp.simplify((q / 2) / p)
V.ok(sp.simplify(med - m_gen) != 0 and sp.simplify(sp.solve(sp.Eq(q / (2 * p), q / (p + r_)), q) in ([0], [])) ,
     "generalización: la mediana (pendiente q/(2p)) solo coincide con m si q = 0")

# 2.2 La matemática detrás: incentro del triángulo rectángulo OAB
OAl, ABl = norma(A - O), norma(B - A)
r_ins = sp.Rational(1, 2) * (OAl + ABl - OB)
area = sp.Rational(1, 2) * OAl * ABl
V.confirmar("solucion", "rho", r_ins)
c1, c2 = V.simbolos("c1 c2")
h_ = sp.sqrt(c1**2 + c2**2)
V.ok(sp.simplify(((c1 + c2 - h_) / 2) - (c1 * c2 / 2) / ((c1 + c2 + h_) / 2)) == 0 and r_ins == area / ((OAl + ABl + OB) / 2) == 1,
     "radio inscrito: (c₁ + c₂ − h)/2 = área/semiperímetro (identidad) y vale 1 en el triángulo 3-4-5",
     en=("solucion", "Radio inscrito"))
I = M([3 - r_ins, r_ins])
peso = (ABl * O + OB * A + OAl * B) / (ABl + OB + OAl)
V.ok(I == M([2, 1]) and peso == I and I[1] == m_sol * I[0]
     and dist_recta(I, 0, 1, 0) == 1 and dist_recta(I, 1, 0, -3) == 1 and dist_recta(I, 4, -3, 0) == 1,
     "incentro I = (3 − r, r) = (2, 1) = (4·O + 5·A + 3·B)/12, equidista 1 de los tres lados y está en y = x/2",
     en=("solucion", r"\mathrm{I} = (3 - \rho"))

# 2.3 Método directo
AB_len = norma(B - A)
AD = AB_len * OA / (OA + OB)
D = M([3, AD])
V.confirmar("solucion", "AD", AD)
V.ok(AD == R(3, 2) and AB_len - AD == R(5, 2) and AD / (AB_len - AD) == R(OA, OB)
     and D == M([3, R(3, 2)]) and pend(D) == m_sol and pend(D) == m_sol,
     "método directo: AD = 4·3/8 = 3/2, DB = 5/2, razón 3 : 5, D = (3, 3/2) y pendiente de OD = 1/2",
     en=("solucion", r"\mathrm{D} = \left(3, \dfrac{3}{2}\right)"))
V.confirmar("solucion", "m", pend(D))
V.confirmar("solucion", "DB", AB_len - AD)
# el punto D de la figura es el mismo y está en la bisectriz y en AB (x = 3)
V.ok(D[0] == 3 and 0 <= D[1] <= 4 and D[1] == m_sol * D[0], "D está en AB (x = 3, 0 ≤ y ≤ 4) y en y = x/2")
# ángulos iguales de la figura
V.ok(casi(sp.atan(R(1, 2)), sp.atan(R(4, 3)) - sp.atan(R(1, 2))) and abs(float(sp.deg(sp.atan(R(1, 2)))) - 26.565) < 5e-4
     and abs(float(sp.deg(sp.atan(R(4, 3)))) - 53.130) < 5e-4,
     "figura: la bisectriz forma ángulos iguales con OA y con OB (atan 1/2 = atan 4/3 − atan 1/2)")
# comprobación de que con D el ángulo a cada lado coincide (por producto escalar)
OD = M([3, R(3, 2)])
V.ok(sp.simplify(OD.dot(M([1, 0])) / norma(OD) - OD.dot(v) / norma(OD)) == 0,
     "D: cos∠(OD, OA) = cos∠(OD, OB) = u·w/|w|")

# 2.4 Método general: equidistancia con valor absoluto
lhs = sp.Abs(y) / 1
rhs = sp.Abs(4 * x - 3 * y) / sp.sqrt(4**2 + 3**2)
V.ok(sp.simplify(sp.sqrt(4**2 + 3**2)) == 5 and sp.simplify(lhs - rhs / 1).subs({x: 2, y: 1}) == 0
     and sp.simplify(5 * lhs - 5 * rhs) == sp.simplify(5 * sp.Abs(y) - sp.Abs(4 * x - 3 * y)),
     "método general: |y|/1 = |4x − 3y|/√(4² + 3²) ⇔ 5|y| = |4x − 3y|",
     en=("solucion", r"\dfrac{\lvert y\rvert}{1}"))
sols = sp.solve(sp.Eq(25 * y**2, (4 * x - 3 * y)**2), y)
V.ok(sorted(sols, key=lambda s: sp.N(s.subs(x, 1))) == [-2 * x, x / 2]
     and sp.solve(sp.Eq(5 * y, 4 * x - 3 * y), y) == [x / 2] and sp.solve(sp.Eq(5 * y, -(4 * x - 3 * y)), y) == [-2 * x]
     and sp.factor(25 * y**2 - (4 * x - 3 * y)**2) == sp.factor((8 * y - 4 * x) * (2 * y + 4 * x)),
     "método general: los dos signos dan y = x/2 y y = −2x",
     en=[("solucion", r"5y = 4x - 3y \iff y = \dfrac{1}{2}"), ("solucion", r"5y = -(4x - 3y) \iff y = -2x")])
V.ok(R(1, 2) * (-2) == -1 and 0 < R(1, 2) < R(4, 3) and -2 < 0,
     "y = x/2 pasa entre las semirrectas (pendientes 0 y 4/3) y y = −2x es perpendicular a ella (producto −1)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
m_err = R(1, 2) * R(4, 3)
suma = A - O + (B - O)
Mpt = M([R(3 + 3, 2), R(0 + 4, 2)])
V.ok(m_err == R(2, 3) and suma == M([6, 4]) and pend(suma) == R(2, 3) and Mpt == M([3, 2])
     and pend(Mpt) == R(2, 3) and m_err != m_sol,
     "Trampa: ½·4/3 = 2/3 y OA→ + OB→ = (6, 4), pendiente 2/3 = la de la mediana OM, M(3, 2); distinta de 1/2")
V.ok(not casi(sp.tan(theta / 2), R(1, 2) * sp.tan(theta)) and casi(R(1, 2) * sp.tan(theta), R(2, 3))
     and casi(sp.tan(theta), R(4, 3)) and casi(sp.tan(theta / 2), R(1, 2)),
     "Trampa: tan(θ/2) = 1/2 ≠ ½ tan θ = 2/3")
V.ok(Mpt[1] == R(2, 3) * Mpt[0] and dist_recta((3, 2), 0, 1, 0) == 2 and dist_recta((3, 2), 4, -3, 0) == R(6, 5)
     and dist_recta((3, 2), 0, 1, 0) != dist_recta((3, 2), 4, -3, 0)
     and dist_recta((2, 1), 0, 1, 0) == 1 and dist_recta((2, 1), 4, -3, 0) == 1 and R(1, 2) < R(2, 3)
     and AD < Mpt[1] and AD / (AB_len - AD) == R(3, 5) and OA < OB,
     "Trampa, comprobación: (3, 2) dista 2 de OA y 6/5 de OB; (2, 1) dista 1 de ambas; D (AD = 3/2) queda más cerca de A que M (AM = 2)")
# la mediana divide AB en partes iguales; la bisectriz no
V.ok(Mpt[1] == AB_len / 2 and AD != AB_len / 2, "Trampa: la mediana corta a AB en su punto medio y la bisectriz no")

# =============================================================================================
# 4. Prácticas y respuestas
# =============================================================================================
clave_oficial = R(1, 2)
# ---- gemela: A(5, 0), B(5, 12)
Ag, Bg = M([5, 0]), M([5, 12])
OBg = norma(Bg)
ug, vg = unit(Ag), unit(Bg)
wg = ug + vg
mg = pend(wg)
V.ok(OBg == 13 and Ag[1] == 0 and Bg[0] == Ag[0] and 5**2 + 12**2 == 13**2
     and ug == M([1, 0]) and vg == M([R(5, 13), R(12, 13)]) and wg == M([R(18, 13), R(12, 13)]),
     "gemela: OB = 13; u = (1, 0), v = (5/13, 12/13), w = (18/13, 12/13); mismo esqueleto que el oficial (A en el eje x, B sobre A)",
     en=("respuestas", r"\overrightarrow{\mathrm{OA}} = (5, 0)"))
V.ok(ug == M([1, 0]) and vg == M([R(5, 13), R(12, 13)]) and norma(ug) == 1 and norma(vg) == 1,
     "gemela: u = (1, 0) y v = (5/13, 12/13) son unitarios", en=("respuestas", r"\vec{u} = (1, 0), \qquad \vec{v} = \dfrac{1}{13}"))
V.ok(wg == M([R(18, 13), R(12, 13)]), "gemela: w = u + v = (18/13, 12/13)",
     en=("respuestas", r"\vec{w} = \vec{u} + \vec{v} = \left(\dfrac{18}{13}"))
V.confirmar("respuestas", "OB", OBg)
V.confirmar("respuestas", "m", mg)
V.confirmar("respuestas", "theta", sp.atan2(12, 5))
V.ok(mg == R(2, 3) and mg != clave_oficial,
     "gemela: pendiente 12/18 = 2/3, distinta de la clave del oficial (1/2)")
# independiente: equidistancia |y| = |12x − 5y|/13 y el signo que pasa entre las semirrectas
sols_g = sp.solve(sp.Eq(13 * y, 12 * x - 5 * y), y) + sp.solve(sp.Eq(13 * y, -(12 * x - 5 * y)), y)
V.ok(sorted(sols_g, key=lambda s: s.subs(x, 1)) == [-3 * x / 2, 2 * x / 3] and 0 < R(2, 3) < R(12, 5),
     "gemela: por equidistancia salen y = 2x/3 (entre las semirrectas, pendientes 0 y 12/5) e y = −3x/2")
V.ok(casi(sp.tan(sp.atan2(12, 5) / 2), R(2, 3)) and casi(sp.cos(sp.atan2(12, 5)), R(5, 13))
     and casi(sp.sin(sp.atan2(12, 5)), R(12, 13)),
     "gemela: cos θ = 5/13, sen θ = 12/13 y tan(θ/2) = 2/3",
     en=("respuestas", "Comprobación: $\\cos\\theta = \\dfrac{5}{13}$"))
Mg = (Ag + Bg) / 2
V.ok(Mg == M([5, 6]) and pend(Mg) == R(6, 5) == R(1, 2) * R(12, 5) and R(6, 5) != mg,
     "gemela, Si se obtuvo: ½·12/5 = 6/5 es la pendiente de la mediana a M(5, 6)")

# ---- variación: A(12, 5), B(3, 4)
Av, Bv = M([12, 5]), M([3, 4])
OAv, OBv = norma(Av), norma(Bv)
uv_, vv_ = unit(Av), unit(Bv)
wv = uv_ + vv_
mv = pend(wv)
V.ok(OAv == 13 and OBv == 5 and 12**2 + 5**2 == 13**2 and 3**2 + 4**2 == 5**2
     and wv == M([R(99, 65), R(77, 65)]) and mv == R(7, 9)
     and Av[1] != 0 and Bv[1] != 0,
     "variación: OA = 13, OB = 5, w = (99/65, 77/65), pendiente 77/99 = 7/9; ningún lado sobre un eje",
     en=("respuestas", r"\mathrm{OA} = \sqrt{12^2 + 5^2} = 13"))
V.ok(uv_ == M([R(12, 13), R(5, 13)]) and vv_ == M([R(3, 5), R(4, 5)]),
     "variación: u = (12/13, 5/13) y v = (3/5, 4/5)", en=("respuestas", r"\vec{u} = \dfrac{1}{13}"))
V.ok(wv == M([R(12, 13) + R(3, 5), R(5, 13) + R(4, 5)]) and R(12, 13) + R(3, 5) == R(99, 65) and R(5, 13) + R(4, 5) == R(77, 65),
     "variación: w = u + v = (12/13 + 3/5, 5/13 + 4/5) = (99/65, 77/65)",
     en=("respuestas", r"\vec{w} = \vec{u} + \vec{v} = \left(\dfrac{12}{13}"))
V.confirmar("respuestas", "OA", OAv)
V.confirmar("respuestas", "OB", OBv)
V.confirmar("respuestas", "m", mv)
Dv = (OBv * Av + OAv * Bv) / (OAv + OBv)
V.ok(Dv == M([R(11, 2), R(77, 18)]) and pend(Dv) == mv and (5 * 12 + 13 * 3, 5 * 5 + 13 * 4) == (99, 77),
     "variación: D = (5A + 13B)/18 = (99/18, 77/18) = (11/2, 77/18), en y = 7x/9",
     en=("respuestas", r"\Ini[Punto $\mathrm{D}$:]"))
# D está en el segmento AB y AD : DB = 13 : 5
AB_v = Bv - Av
t_ = sp.simplify((Dv[0] - Av[0]) / AB_v[0])
V.ok(sp.simplify(Dv - (Av + t_ * AB_v)).is_zero_matrix and 0 < t_ < 1 and t_ == R(13, 18)
     and sp.simplify(norma(Dv - Av) / norma(Bv - Dv) - R(13, 5)) == 0,
     "variación: D ∈ segmento AB y AD : DB = 13 : 5")
# independiente: equidistancia de las rectas OA: 5x − 12y = 0 y OB: 4x − 3y = 0
sv1 = sp.solve(sp.Eq(5 * (5 * x - 12 * y), 13 * (4 * x - 3 * y)), y)
sv2 = sp.solve(sp.Eq(5 * (5 * x - 12 * y), -13 * (4 * x - 3 * y)), y)
V.ok(sv2 == [7 * x / 9] and sv1 == [-9 * x / 7] and R(5, 12) < R(7, 9) < R(4, 3)
     and dist_recta((9, 7), 5, -12, 0) == dist_recta((9, 7), 4, -3, 0),
     "variación: por equidistancia salen y = 7x/9 (entre las semirrectas, 5/12 < 7/9 < 4/3) e y = −9x/7; (9, 7) equidista de las dos rectas")
V.ok(sp.simplify(Dv[1] / Dv[0] - R(7, 9)) == 0 and sp.simplify((R(77, 18)) / R(11, 2) - R(77, 99)) == 0 and R(77, 99) == R(7, 9),
     "variación, comprobación: (77/18)/(11/2) = 77/99 = 7/9", en=("respuestas", "Comprobación:\\newline"))
Mv = (Av + Bv) / 2
sumv = Av + Bv
V.ok(sumv == M([15, 9]) and pend(sumv) == R(3, 5) and Mv == M([R(15, 2), R(9, 2)]) and pend(Mv) == R(3, 5) and R(3, 5) != mv,
     "variación, Si se obtuvo: OA→ + OB→ = (15, 9), pendiente 3/5 = la de la mediana al punto medio (15/2, 9/2)")
V.ok(R(7, 9) != clave_oficial and Dv[0] != 3, "variación: respuesta distinta de la clave del oficial")

# ---- transferencia: AB = 18, BC = 21, AC = 9
ABt, BCt, ACt = 18, 21, 9
V.ok(ABt + ACt > BCt and ABt + BCt > ACt and ACt + BCt > ABt and ABt != ACt,
     "transferencia: el triángulo 18, 21, 9 existe (desigualdad triangular) y AB ≠ AC")
BDt = R(BCt * ABt, ABt + ACt)
DCt = R(BCt * ACt, ABt + ACt)
V.ok(BDt == 14 and DCt == 7 and BDt + DCt == BCt and BDt / DCt == R(ABt, ACt) == 2 and R(2, 3) * BCt == 14 and R(1, 3) * BCt == 7,
     "transferencia: BD/DC = AB/AC = 2, BD + DC = 21 ⇒ BD = 14, DC = 7",
     en=("respuestas", r"\mathrm{BD} = \dfrac{2}{3}\,\mathrm{BC} = 14"))
V.confirmar("respuestas", "BD", BDt)
V.confirmar("respuestas", "DC", DCt)
cosC_t = R(BCt**2 + ACt**2 - ABt**2, 2 * BCt * ACt)
V.ok(cosC_t == R(11, 21) and 441 + 81 - 324 == 198 and 2 * 21 * 9 == 378,
     "transferencia: cos C = (441 + 81 − 324)/378 = 198/378 = 11/21")
V.confirmar("respuestas", "C", sp.acos(cosC_t))
AD2 = ACt**2 + DCt**2 - 2 * ACt * DCt * cosC_t
V.ok(AD2 == 64 and 81 + 49 - 66 == 64 and 2 * 9 * 7 * R(11, 21) == 66,
     "transferencia: AD² = 81 + 49 − 66 = 64", en=("respuestas", r"\Ini[En $\triangle\mathrm{ACD}$:]"))
V.confirmar("respuestas", "AD", sp.sqrt(AD2))
# independiente: coordenadas, B(0, 0), C(21, 0), A con AB = 18 y AC = 9; D = (14, 0)
xa = R(ABt**2 - ACt**2 + BCt**2, 2 * BCt)
ya = sp.sqrt(ABt**2 - xa**2)
At, Bt, Ct, Dt = M([xa, ya]), M([0, 0]), M([BCt, 0]), M([BDt, 0])
V.ok(sp.simplify(norma(At - Ct) - ACt) == 0 and sp.simplify(norma(At - Dt) - 8) == 0,
     "transferencia, por coordenadas: AC = 9 y AD = 8 con A = (114/7, ·) y D = (14, 0)")
ang_BAD = sp.acos(((Bt - At).dot(Dt - At)) / (norma(Bt - At) * norma(Dt - At)))
ang_DAC = sp.acos(((Ct - At).dot(Dt - At)) / (norma(Ct - At) * norma(Dt - At)))
V.ok(sp.simplify(ang_BAD - ang_DAC) == 0, "transferencia: ∠BAD = ∠DAC (AD es la bisectriz de A)")
V.ok(sp.simplify(AD2 - (ABt * ACt - BDt * DCt)) == 0 and ABt * ACt - BDt * DCt == 64,
     "transferencia, control: AD² = AB·AC − BD·DC = 162 − 98 = 64")
V.ok(R(BCt * ACt, ABt + ACt) == 7 and R(BCt * ACt, ABt + ACt) != BDt and BDt > DCt and ACt < ABt,
     "transferencia, Si se obtuvo: razón invertida BD = 21·9/27 = 7; con AC < AB, D debe quedar más cerca de C (BD > DC)")
V.ok(sp.sqrt(AD2) != ACt and BDt != ABt and sp.sqrt(AD2) != clave_oficial and BDt != clave_oficial,
     "transferencia: respuestas distintas de la clave del oficial y AD ≠ AC (sin coincidencias que confundan)")

# Combinada: tangentes de ángulos entre rectas y bisectrices perpendiculares.
m_am = sp.symbols("m_am", real=True)
m1_am, m2_am = sp.Rational(1, 5), sp.Rational(7, 4)
izq_am = (m_am - m1_am) / (1 + m_am * m1_am)
der_am = (m2_am - m_am) / (1 + m_am * m2_am)
num_am = sp.together(izq_am - der_am).as_numer_denom()[0].expand()
m_ext_am, m_int_am = sorted(sp.solve(num_am, m_am))
izquierda_cruzada = sp.expand((5 * m_am - 1) * (4 + 7 * m_am))
derecha_cruzada = sp.expand((7 - 4 * m_am) * (5 + m_am))
V.ok(izquierda_cruzada == 35 * m_am**2 + 13 * m_am - 4
     and derecha_cruzada == -4 * m_am**2 - 13 * m_am + 35
     and izquierda_cruzada - derecha_cruzada == num_am == 39 * m_am**2 + 26 * m_am - 39
     and (m_ext_am, m_int_am) == ((-1 - sp.sqrt(10)) / 3, (-1 + sp.sqrt(10)) / 3)
     and m1_am < m_int_am < m2_am and sp.simplify(m_int_am * m_ext_am) == -1,
     "igualar las tangentes da el cuadrático, una sola raíz interior y una perpendicular",
     en=[("respuestas:combinada", "Para una pendiente interior"), ("respuestas:combinada", "Productos cruzados:"),
         ("respuestas:combinada", r"\M{35m^2+13m-4=-4m^2-13m+35}"),
         ("respuestas:combinada", "Las raíces son"), ("respuestas:combinada", "La raíz positiva"),
         ("respuestas:combinada", "La otra bisectriz")])

# Intención: la norma entera equivale a la pendiente racional con coordenadas enteras positivas.
a_am, b_am, r_am = sp.symbols("a_am b_am r_am", positive=True)
gen_am = b_am / (r_am + a_am)
B_am, C_am, gem_am = [(20, 21), (4, 9), (5, 12)]
def pendiente_normalizada(punto):
    a, b = punto
    norma = sp.sqrt(a**2 + b**2)
    return norma, sp.radsimp(sp.Integer(b) / (norma + a))

rb_am, sb_am = pendiente_normalizada(B_am)
rc_am, sc_am = pendiente_normalizada(C_am)
rg_am, sg_am = pendiente_normalizada(gem_am)
V.ok(sp.cancel((b_am / r_am) / (1 + a_am / r_am) - gen_am) == 0
     and sp.cancel(b_am / gen_am - a_am) == r_am,
     "el cociente de las componentes unitarias es b/(r+a) y r se recupera de la pendiente",
     en=[("respuestas:intencion", "la dirección interior"), ("respuestas:intencion", "Si $a^2+b^2$")])
V.ok(rb_am == 29 and rc_am == sp.sqrt(97) and sb_am == sp.Rational(3, 7)
     and sp.simplify(sc_am - (sp.sqrt(97) - 4) / 9) == 0 and sc_am.is_rational is False
     and sb_am.is_rational and rg_am == 13 and sg_am.is_rational
     and sp.factorint(rb_am**2) == {29: 2} and sp.factorint(rc_am**2) == {97: 1},
     "B y la gemela dan longitud entera; C da longitud y pendiente irracionales",
     en=[("respuestas:intencion", r"Para $\mathrm{B}$"), ("respuestas:intencion", r"Para $\mathrm{C}$"),
         ("respuestas:intencion", "La raíz cuadrada racional")])
V.ok(not any(clave_de_algun_oficial(v) for v in (m_int_am, m_ext_am, sb_am, sc_am)),
     "ninguna pendiente nueva es la clave de un oficial de una sola casilla")

V.fin()
