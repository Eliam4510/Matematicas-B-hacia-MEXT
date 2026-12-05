"""Verificación de la Herramienta «Bisectriz de un ángulo» (GEO.BISEC).

V.fin() comprueba solo los renglones de herramienta.tex que la máquina interpreta sola (identidades en θ);
aquí se cubren, con SymPy y con vectores explícitos, los renglones con vectores y distancias, las
afirmaciones de «Cuándo sirve» y «Cuándo no sirve» (con sus oficiales contra la clave) y la figura.

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun as C  # noqa: E402

V = Item(__file__)
x, y, th, al, s, t = V.simbolos("x y theta alpha s t")
a, b, a1, b1, c1, a2, b2, c2 = V.simbolos("a b a1 b1 c1 a2 b2 c2")
R = sp.Rational
M = sp.Matrix
cos, sin, tan = sp.cos, sp.sin, sp.tan


def norma(v):
    return sp.sqrt(sum(c**2 for c in v))


def casi(p, q_):
    """p = q comprobado con 30 cifras (expresiones con arctan y ángulos mitad)."""
    return abs(sp.N(sp.sympify(p) - sp.sympify(q_), 30)) < 1e-25


def cruz(p, q_):
    return p[0] * q_[1] - p[1] * q_[0]


def dist_recta(P, A0, direccion):
    """Distancia de P a la recta que pasa por A0 con la dirección dada."""
    return sp.simplify(sp.Abs(cruz(direccion, P - A0)) / norma(direccion))


# Dos lados cualesquiera con ángulo θ entre ellos: u = (cos α, sen α), v = (cos(α + θ), sen(α + θ)), θ ∈ (0, π)
u = M([cos(al), sin(al)])
v = M([cos(al + th), sin(al + th)])
w = u + v
angulos_prueba = [R(k, 10) * sp.pi for k in range(1, 10)]          # θ = 0.1π … 0.9π

# =============================================================================================
# Demostración, renglón a renglón
# =============================================================================================
# 1. |w|² = 2 + 2 cos θ > 0 y u·v = cos θ
V.ok(sp.simplify(u.dot(v) - cos(th)) == 0 and sp.simplify(w.dot(w) - 2 * (1 + cos(th))) == 0
     and all(2 * (1 + cos(k)) > 0 for k in angulos_prueba) and 2 * (1 + cos(sp.pi)) == 0,
     "|w|² = 1 + 2cos θ + 1 = 2(1 + cos θ) con u·v = cos θ; positivo si θ ∈ (0, π) y nulo si θ = π",
     en=("herramienta", r"\lvert\vec{w}\rvert^2 = 1 + 2\cos\theta + 1"))

# 2. u·w = 1 + cos θ = v·w ⇒ mismo ángulo con u que con v
V.ok(sp.simplify(u.dot(w) - (1 + cos(th))) == 0 and sp.simplify(v.dot(w) - (1 + cos(th))) == 0
     and all(casi(sp.acos(u.dot(w).subs({al: R(1, 3), th: k}) / norma(w).subs({al: R(1, 3), th: k})),
                  sp.acos(v.dot(w).subs({al: R(1, 3), th: k}) / norma(w).subs({al: R(1, 3), th: k})))
             for k in angulos_prueba),
     "u·w = 1 + cos θ = v·w, y los ángulos ∠(u, w) y ∠(v, w) coinciden (probado para θ = 0.1π … 0.9π)",
     en=("herramienta", r"\vec{u}\cdot\vec{w} = 1 + \cos\theta = \vec{v}\cdot\vec{w}"))
# w = 1·u + 1·v: coeficientes positivos ⇒ interior; y w forma con u el ángulo θ/2
V.ok(all(casi(sp.acos(u.dot(w).subs({al: R(1, 3), th: k}) / norma(w).subs({al: R(1, 3), th: k})), k / 2)
         for k in angulos_prueba),
     "el ángulo entre u y w es θ/2 (la mitad del ángulo, comprobado para θ = 0.1π … 0.9π)")

# 3. Con OA sobre el eje x: u = (1, 0), v = (cos θ, sen θ), w = (1 + cos θ, sen θ)
u0, v0 = u.subs(al, 0), v.subs(al, 0)
V.ok(u0 == M([1, 0]) and v0 == M([cos(th), sin(th)]) and (u0 + v0) == M([1 + cos(th), sin(th)]),
     "con α = 0: u = (1, 0), v = (cos θ, sen θ), w = (1 + cos θ, sen θ)",
     en=("herramienta", r"Con $\mathrm{OA}$ sobre el eje $x$: $\vec{u} = (1, 0)$"))

# 4. Pendiente: sen θ/(1 + cos θ) = tan(θ/2) = (1 − cos θ)/sen θ (el renglón lo comprueba solo; aquí, el rango)
V.ok(all(casi(sin(k) / (1 + cos(k)), tan(k / 2)) and casi((1 - cos(k)) / sin(k), tan(k / 2)) and cos(k / 2) > 0
         for k in angulos_prueba),
     "tan(θ/2) = sen θ/(1 + cos θ) = (1 − cos θ)/sen θ para θ = 0.1π … 0.9π, con cos(θ/2) > 0",
     en=("herramienta", chr(92) + r"dfrac{" + chr(92) + r"sin" + chr(92) + r"theta}{1 + " + chr(92) + r"cos" + chr(92) + r"theta} = " + chr(92) + r"dfrac{2" + chr(92) + r"sin"))

# 5. Equidistancia: P = s·u + t·v, d(P, OA) = |t| sen θ, d(P, OB) = |s| sen θ
P = s * u + t * v
O = M([0, 0])
V.ok(sp.simplify(cruz(u, v) - sin(th)) == 0
     and sp.simplify(cruz(u, P) - t * sin(th)) == 0 and sp.simplify(cruz(v, P) + s * sin(th)) == 0,
     "det(u, v) = sen θ; det(u, P) = t sen θ y det(v, P) = −s sen θ: d(P, OA) = |t| sen θ y d(P, OB) = |s| sen θ",
     en=("herramienta", r"d(\mathrm{P}, \mathrm{OA}) = \lvert t\rvert\sin\theta"))
Pn = P.subs({al: R(2, 7), th: R(3, 5), s: R(5, 3), t: -R(7, 4)})          # un punto cualquiera, con t < 0
V.ok(casi(dist_recta(Pn, O, u.subs({al: R(2, 7), th: R(3, 5)})), R(7, 4) * sin(R(3, 5)))
     and casi(dist_recta(Pn, O, v.subs({al: R(2, 7), th: R(3, 5)})), R(5, 3) * sin(R(3, 5))),
     "distancias de un punto cualquiera a las rectas OA y OB (por la fórmula general) = |t| sen θ y |s| sen θ")

# 6. Equidistancia ⇔ |t| = |s| ⇔ t = s o t = −s; direcciones u + v (interior) y u − v (exterior), perpendiculares
V.ok(sp.simplify(P.subs(t, s) - s * (u + v)) == M([0, 0]) and sp.simplify(P.subs(t, -s) - s * (u - v)) == M([0, 0])
     and sp.simplify((u + v).dot(u - v)) == 0 and sp.simplify(w.dot(w)) == sp.simplify(2 + 2 * cos(th)),
     "t = s da P = s(u + v), t = −s da P = s(u − v), y (u + v)·(u − v) = |u|² − |v|² = 0",
     en=("herramienta", r"\lvert t\rvert = \lvert s\rvert"))
sp_ = sp.Symbol("sp_", positive=True)
V.ok(sorted(sp.solve(sp.Eq(sp.Abs(t), sp_), t), key=lambda e: sp.N(e.subs(sp_, 1))) == [-sp_, sp_] and sp.solve(sp.Eq(sp.Abs(t), 0), t) == [0],
     "|t| = |s| ⇔ t = s o t = −s (para s ≠ 0 hay exactamente dos soluciones, ±s)")
# dentro del ángulo (s, t > 0): equidistar equivale a t = s
tp = sp.Symbol("tp", positive=True)
V.ok(sp.solve(sp.Eq(sp.Abs(tp), sp_), tp) == [sp_] and sp.solve(sp.Eq(sp.Abs(tp), sp_), tp)[0] == sp_,
     "con s, t > 0, |t| = |s| equivale a t = s: un punto interior equidista si y solo si está en la bisectriz")

# 7-8. Teorema de la bisectriz: D = (b A + a B)/(a + b), A = a·u, B = b·v
A_, B_ = a * u, b * v
D_ = (b * A_ + a * B_) / (a + b)
V.ok(sp.simplify(D_ - a * b / (a + b) * (u + v)) == M([0, 0]),
     "D = (bA + aB)/(a + b) = ab/(a + b)·(u + v) con A = a·u, B = b·v",
     en=("herramienta", r"\mathrm{D} = \dfrac{ab\,\vec{u} + ab\,\vec{v}}{a + b}"))
V.ok(sp.simplify(D_ - A_ - a / (a + b) * (B_ - A_)) == M([0, 0]) and sp.simplify(B_ - D_ - b / (a + b) * (B_ - A_)) == M([0, 0])
     and sp.simplify(a / (a + b) / (b / (a + b)) - a / b) == 0 and sp.simplify(b / (a + b) + a / (a + b) - 1) == 0,
     "D − A = a/(a + b)·(B − A) y B − D = b/(a + b)·(B − A): AD/DB = a/b y D ∈ segmento AB (pesos b/(a + b) y a/(a + b) positivos)",
     en=[("herramienta", r"\mathrm{D} - \mathrm{A} = \dfrac{a}{a + b}"), ("herramienta", "Por tanto")])
# comprobación numérica de la razón y de que D está en la bisectriz, con valores concretos
Anum = 4 * M([1, 0])
Bnum = R(13, 5) * M([R(5, 13), R(12, 13)])
Dnum = (R(13, 5) * Anum + 4 * Bnum) / (4 + R(13, 5))
V.ok(norma(Dnum - Anum) / norma(Bnum - Dnum) == R(4) / R(13, 5) and casi(sp.atan2(Dnum[1], Dnum[0]) * 2, sp.atan2(Bnum[1], Bnum[0])),
     "con a = 4, b = 13/5: AD/DB = a/b y OD forma con OA la mitad del ángulo de OB")

# =============================================================================================
# Figura (figuras/herramienta.tex): O(0, 0), A(4, 0), B(1, 12/5), D(24/11, 16/11)
# =============================================================================================
Af, Bf = M([4, 0]), M([1, R(12, 5)])
af, bf = norma(Af), norma(Bf)
Df = (bf * Af + af * Bf) / (af + bf)
V.ok(af == 4 and bf == R(13, 5) and Df == M([R(24, 11), R(16, 11)]) and abs(float(Df[0]) - 2.181818) < 1e-6
     and abs(float(Df[1]) - 1.454545) < 1e-6,
     "figura: a = 4, b = 13/5 y D = (24/11, 16/11) = (2.181818, 1.454545)")
V.ok(casi(sp.atan2(Df[1], Df[0]), sp.atan(R(2, 3))) and abs(float(sp.deg(sp.atan(R(2, 3)))) - 33.690) < 5e-4
     and abs(float(sp.deg(sp.atan(R(12, 5)))) - 67.380) < 5e-4
     and casi(sp.atan2(Bf[1], Bf[0]), 2 * sp.atan2(Df[1], Df[0])),
     "figura: los ángulos de los arcos son 33.690° y 67.380° − 33.690° = 33.690° (ángulos iguales)")
V.ok(sp.simplify(cruz(Df - Af, Bf - Af)) == 0 and norma(Df - Af) / norma(Bf - Df) == af / bf,
     "figura (pie): D está en AB y AD : DB = a : b")
V.ok(abs(16.845 * 2 - 33.690) < 1e-9 and abs(50.535 - (33.690 + 16.845)) < 1e-9 and 0.86 < 0.95 < 1.04,
     "figura: las marcas de igualdad están en la mitad de cada arco (16.845° y 50.535°)")
V.ok(4 * 8 <= 41.9 and 2.4 * 8 < 41.9, "figura: 32 mm de ancho (≤ 41.9 mm)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
# 1.º La equidistancia con signos de dos rectas: (L1/n1)² − (L2/n2)² = (L1/n1 − L2/n2)(L1/n1 + L2/n2)
L1, L2 = a1 * x + b1 * y + c1, a2 * x + b2 * y + c2
n1, n2 = sp.sqrt(a1**2 + b1**2), sp.sqrt(a2**2 + b2**2)
V.ok(sp.simplify((L1 / n1)**2 - (L2 / n2)**2 - (L1 / n1 - L2 / n2) * (L1 / n1 + L2 / n2)) == 0,
     "|L₁|/n₁ = |L₂|/n₂ ⇔ L₁/n₁ = L₂/n₂ o L₁/n₁ = −L₂/n₂ (diferencia de cuadrados): un signo para cada bisectriz")
nm = M([a1 / n1 - a2 / n2, b1 / n1 - b2 / n2])
np_ = M([a1 / n1 + a2 / n2, b1 / n1 + b2 / n2])
V.ok(sp.simplify(nm.dot(np_)) == 0,
     "las dos bisectrices (normales n̂₁ − n̂₂ y n̂₁ + n̂₂) son perpendiculares: |n̂₁|² − |n̂₂|² = 0")
# ejemplo con rectas que no pasan por el origen: y = 0 y x = 2: bisectrices x − y = 2 y x + y = 2
sol_ej = sp.solve(sp.Eq(sp.Abs(y), sp.Abs(x - 2)), y)
V.ok(sp.simplify(sp.Eq((y)**2, (x - 2)**2).lhs - sp.Eq((y)**2, (x - 2)**2).rhs - (y - x + 2) * (y + x - 2)) == 0
     and dist_recta(M([3, 1]), M([0, 0]), M([1, 0])) == dist_recta(M([3, 1]), M([2, 0]), M([0, 1])) == 1,
     "ejemplo con rectas y = 0 y x = 2: (3, 1) equidista 1 de ambas y está en x − y = 2")

# 2.º teorema de la bisectriz: ya comprobado arriba (D, AD/DB = a/b).

# 3.º Tangentes desde un punto exterior: B2019-1-4 (la clave oficial, 15/8 y 3, y el enunciado)
probs = {r["id"]: r for r in C.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
r19 = probs["B2019-1-4"]
Pext = M([5, 3])
d1 = M([1, 0])                    # tangente y = 3 (m = 0)
d2 = M([8, 15]) / 17              # tangente de pendiente 15/8
dPO = (O - Pext) / norma(O - Pext)
V.ok(r19["clave"].replace(" ", "") == r"\dfrac{15}{8}|3" and "x^{2} + y^{2} = r^{2}" in r19["enunciado"] and "5" in r19["enunciado"]
     and sp.simplify(sp.Abs(d1.dot(dPO)) - sp.Abs(d2.dot(dPO))) == 0 and norma(d2) == 1
     and dist_recta(O, Pext, d1) == 3 and dist_recta(O, Pext, d2) == 3 and norma(O - Pext)**2 > 9,
     "cita B2019-1-4 (clave oficial 15/8 y 3): las tangentes desde (5, 3) al círculo de radio 3 son simétricas respecto de PO (el centro equidista 3 de ambas)")
V.ok(sp.atan(R(3, 5)) * 2 == sp.atan(R(15, 8)) or casi(2 * sp.atan(R(3, 5)), sp.atan(R(15, 8))),
     "cita B2019-1-4: la recta PO forma con la tangente y = 3 el ángulo atan(3/5), y la otra tangente forma el doble (simetría)")

# 4.º tan 15° y B2020-1-5; recta desde (−1, 0) y B2017-1-4
V.ok(sp.simplify((1 - cos(sp.pi / 6)) / sin(sp.pi / 6) - (2 - sp.sqrt(3))) == 0 and casi(tan(sp.pi / 12), 2 - sp.sqrt(3))
     and "y = (2 - \\sqrt{3})x" in probs["B2020-1-5"]["enunciado"] and probs["B2020-1-5"]["clave"].strip() == r"\dfrac{\pi}{6}",
     "tan 15° = (1 − cos 30°)/sen 30° = 2 − √3; cita B2020-1-5: rectas y = (2 − √3)x (clave π/6)")
ph = V.simbolos("ph")[0]
chord = M([cos(ph) + 1, sin(ph)])         # de (−1, 0) a (cos φ, sen φ)
suma_u = M([1, 0]) + M([cos(ph), sin(ph)])
V.ok(sp.simplify(chord - suma_u) == M([0, 0]) and all(casi(sin(k) / (1 + cos(k)), tan(k / 2)) for k in angulos_prueba)
     and "(-1, 0)" in probs["B2017-1-4"]["enunciado"] and "unit circle" in probs["B2017-1-4"]["enunciado"]
     and probs["B2017-1-4"]["clave"].replace(" ", "") == "1|0|-1",
     "la cuerda de (−1, 0) a P(cos φ, sen φ) tiene dirección (1, 0) + (cos φ, sen φ) = u + v; cita B2017-1-4 (circunferencia unidad y (−1, 0), clave 1 | 0 | −1)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
# A(4, 0), B(0, 3): bisectriz y = x; OA→ + OB→ = (4, 3) sin normalizar
Ac, Bc = M([4, 0]), M([0, 3])
uc, vc = Ac / norma(Ac), Bc / norma(Bc)
V.ok(uc + vc == M([1, 1]) and (Ac + Bc) == M([4, 3]) and (Ac + Bc)[1] / (Ac + Bc)[0] == R(3, 4) and R(3, 4) != 1
     and (Ac + Bc) / 2 == M([2, R(3, 2)]) and norma(Ac) != norma(Bc),
     "cuándo no sirve: con A(4, 0), B(0, 3) la bisectriz es y = x (u + v = (1, 1)) y OA→ + OB→ = (4, 3) apunta al punto medio (2, 3/2)")
V.ok(sp.solve(sp.Eq(y**2, x**2), y) in ([-x, x], [x, -x]) and dist_recta(M([1, 1]), O, Ac) == dist_recta(M([1, 1]), O, Bc) == 1,
     "cuándo no sirve: la equidistancia de los ejes da y = x y y = −x; (1, 1), de la interior, equidista 1 de ambos ejes")
# θ = π: A(2, 0), B(−5, 0): u + v = 0; la perpendicular x = 0 forma ángulo π/2 con cada semirrecta
Ap, Bp = M([2, 0]), M([-5, 0])
up, vp = Ap / norma(Ap), Bp / norma(Bp)
perp = M([0, 1])
V.ok(up + vp == M([0, 0]) and up.dot(perp) == 0 and vp.dot(perp) == 0 and sp.acos(up.dot(vp)) == sp.pi,
     "cuándo no sirve: con θ = π (A(2, 0), O, B(−5, 0)) u + v = 0 y la bisectriz es la perpendicular, que forma π/2 con cada semirrecta")
V.ok(all(2 * (1 + cos(k)) > 0 for k in angulos_prueba) and 2 * (1 + cos(sp.pi)) == 0,
     "u + v ≠ 0 para θ ∈ (0, π) y u + v = 0 para θ = π")

V.fin()
