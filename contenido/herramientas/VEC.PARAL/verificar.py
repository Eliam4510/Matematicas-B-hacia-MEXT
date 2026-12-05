"""Verificación de la Herramienta «Vectores paralelos y perpendiculares» (VEC.PARAL).

V.fin() no entiende los vectores (\\vec, \\overrightarrow): cada renglón de la demostración se cubre aquí con una
comprobación explícita (en=(archivo, fragmento)), igual que las afirmaciones de «Cuándo sirve» y «Cuándo no sirve»
(ejemplos, remisiones contra su clave oficial) y los datos de la figura.

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
Uso:  python contenido/herramientas/VEC.PARAL/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
R = sp.Rational
u1, u2, u3, v1, v2, v3, t, a, b, k, m1, m2 = V.simbolos("u1 u2 u3 v1 v2 v3 t a b k m1 m2")
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

U = sp.Matrix([u1, u2])
W = sp.Matrix([v1, v2])


def det2(p, q):
    return p[0] * q[1] - p[1] * q[0]


# --- Demostración, renglón 1: si u = t v, el determinante se anula (en el plano y las tres componentes cruzadas del espacio)
V.ok(sp.expand(det2(t * W, W)) == 0
     and sp.expand(t * v1 * v2 - t * v2 * v1) == 0
     and all(sp.expand(p) == 0 for p in sp.Matrix([t * v1, t * v2, t * v3]).cross(sp.Matrix([v1, v2, v3]))),
     "si u = t v: u₁v₂ − u₂v₁ = t v₁v₂ − t v₂v₁ = 0 (y en el espacio u × v = 0)",
     en=("herramienta", "u_1 v_2 - u_2 v_1 = t v_1 v_2 - t v_2 v_1 = 0"))

# --- Renglón 2: recíproco, con v₁ ≠ 0 (t = u₁/v₁) y con v₁ = 0, v₂ ≠ 0 (t = u₂/v₂)
v1n, v2n = sp.symbols("v1n v2n", nonzero=True, real=True)
u2_despejado = sp.solve(sp.Eq(u1 * v2 - u2 * v1n, 0), u2)[0]
t_a = u1 / v1n
ok_a = sp.simplify(u2_despejado - t_a * v2) == 0 and sp.simplify(u1 - t_a * v1n) == 0
# v₁ = 0: la condición u₁ v₂ = 0 con v₂ ≠ 0 da u₁ = 0 = t·0 y u₂ = t v₂ con t = u₂/v₂
u1_cero = sp.solve(sp.Eq(u1 * v2n - u2 * 0, 0), u1)
t_b = u2 / v2n
ok_b = u1_cero == [0] and sp.simplify(u2 - t_b * v2n) == 0 and sp.simplify(0 - t_b * 0) == 0
V.ok(ok_a and ok_b,
     "recíproco: con v₁ ≠ 0 y t = u₁/v₁ se tiene u₁ = t v₁ y u₂ = u₁v₂/v₁ = t v₂; con v₁ = 0 (v₂ ≠ 0) la condición da u₁ = 0 y t = u₂/v₂",
     en=("herramienta", "u_1 = t v_1, \\qquad u_2 = \\dfrac{u_1 v_2}{v_1} = t v_2"))
V.ok(ok_a and ok_b, "recíproco: la hipótesis «sea u₁v₂ = u₂v₁ y v₁ ≠ 0» y su justificación (v₁ = 0 ⇒ v₂ ≠ 0, t = u₂/v₂)",
     en=("herramienta", "Recíproco: sea $u_1 v_2 = u_2 v_1$"))

# --- Renglón 3: u·v = |u||v| cos θ; con módulos no nulos, se anula si y solo si cos θ = 0
ru, rv, al, be = V.simbolos("ru rv al be", positive=True)
th = sp.Symbol("th", real=True)
Uc = sp.Matrix([ru * sp.cos(al), ru * sp.sin(al)])
Vc = sp.Matrix([rv * sp.cos(be), rv * sp.sin(be)])
V.ok(sp.simplify(Uc.dot(Vc) - ru * rv * sp.cos(al - be)) == 0
     and sp.solve(sp.Eq(ru * rv * sp.cos(th), 0), sp.cos(th)) == [0]
     and sp.cos(sp.pi / 2) == 0 and sp.cos(sp.pi / 3) != 0,
     "u · v = |u||v| cos θ (con u, v de módulos ru, rv y ángulo θ = α − β) y, con módulos positivos, es 0 solo si cos θ = 0 (θ = 90°)",
     en=("herramienta", "\\lvert\\vec{u}\\rvert\\,\\lvert\\vec{v}\\rvert \\cos\\theta = 0 \\iff \\cos\\theta = 0"))

# --- Renglón 4: el determinante de u y (−b, a) es el producto escalar de u y (a, b)
Wg = sp.Matrix([-b, a])
V.ok(sp.expand(det2(U, Wg) - U.dot(sp.Matrix([a, b]))) == 0 and sp.expand(u1 * a - u2 * (-b)) == sp.expand(u1 * a + u2 * b),
     "u₁a − u₂(−b) = u₁a + u₂b = u · (a, b): det(u, (−b, a)) = u · (a, b)",
     en=("herramienta", "u_1 a - u_2 (-b) = u_1 a + u_2 b"))

# --- Renglón 5: u ⊥ (a, b) ⇔ u ∥ (−b, a), para (a, b) ≠ (0, 0)
an = sp.Symbol("an", nonzero=True, real=True)
# a ≠ 0: u₁a + u₂b = 0 ⇒ u₁ = −b u₂/a = k(−b), u₂ = k a con k = u₂/a; recíprocamente k(−b, a) es perpendicular
sol_u1 = sp.solve(sp.Eq(u1 * an + u2 * b, 0), u1)[0]
kk = u2 / an
ok_perp_a = sp.simplify(sol_u1 - kk * (-b)) == 0 and sp.simplify(u2 - kk * an) == 0
# a = 0 (b ≠ 0): u₂ b = 0 ⇒ u₂ = 0 y u = (u₁, 0) = k(−b, 0) con k = −u₁/b
bn = sp.Symbol("bn", nonzero=True, real=True)
ok_perp_b = sp.solve(sp.Eq(u1 * 0 + u2 * bn, 0), u2) == [0] and sp.simplify(u1 - (-u1 / bn) * (-bn)) == 0
ok_perp_c = sp.expand(sp.Matrix([-k * b, k * a]).dot(sp.Matrix([a, b]))) == 0
V.ok(ok_perp_a and ok_perp_b and ok_perp_c,
     "u ⊥ (a, b) ⇔ u = k(−b, a): se despeja con a ≠ 0 (k = u₂/a) o con a = 0, b ≠ 0 (k = −u₁/b); y k(−b, a) · (a, b) = 0",
     en=("herramienta", "Por tanto, $\\vec{u} \\perp (a, b)"))

# --- Renglón 6: A + t (B − A) pasa por A (t = 0) y por B (t = 1)
A3 = sp.Matrix(sp.symbols("A1 A2 A3", real=True))
B3 = sp.Matrix(sp.symbols("B1 B2 B3", real=True))
recta_AB = A3 + t * (B3 - A3)
V.ok(recta_AB.subs(t, 0) == A3 and recta_AB.subs(t, 1) == B3,
     "la recta por A de dirección B − A, A + t (B − A): t = 0 da A y t = 1 da B (componente a componente, en el espacio)",
     en=("herramienta", r"La recta por $\mathrm{A}$ de dirección no nula"))

# --- Resultado: el sentido. u = t v con t > 0 mantiene el sentido (u·v > 0) y con t < 0 lo invierte
V.ok(sp.expand((t * W).dot(W) - t * W.dot(W)) == 0 and (3 * sp.Matrix([1, 2])).dot(sp.Matrix([1, 2])) > 0
     and (-3 * sp.Matrix([1, 2])).dot(sp.Matrix([1, 2])) < 0,
     "resultado: u = t v tiene el sentido de v si t > 0 (u · v = t |v|² > 0) y el opuesto si t < 0")

# --- Resultado, perpendiculares: en el espacio el producto escalar añade u₃v₃ (caso del texto, u = (1, 2, 3) y (3, 0, −1))
V.ok(sp.Matrix([1, 2, 3]).dot(sp.Matrix([3, 0, -1])) == 0 and 1 * 3 + 2 * 0 != 0
     and sp.Matrix([1, 2, 3]).dot(sp.Matrix([2, -1, 0])) == 0 and 1 * 2 + 2 * (-1) == 0,
     "resultado: en el espacio, u · v = u₁v₁ + u₂v₂ + u₃v₃; con u = (1, 2, 3) y v = (3, 0, −1), 3 + 0 − 3 = 0 y sin el término u₃v₃ saldría 3 ≠ 0 "
     "(también (2, −1, 0): 2 − 2 + 0 = 0)")

# --- Cuándo sirve, 1.º: B2023-1-6 lleva a una ecuación de segundo grado en x (clave oficial 6)
x, = V.simbolos("x")
ec = sp.expand(det2(sp.Matrix([x, -4]), sp.Matrix([6 + 3, (x - 7) + (-5)])))
V.ok(sp.degree(ec, x) == 2 and sp.solve(ec, x) == [6] and probs["B2023-1-6"]["clave"].startswith("6 |"),
     "cita B2023-1-6: a ∥ b + c da una ecuación de segundo grado en x (x² − 12x + 36 = 0, x = 6, clave oficial)")

# --- Cuándo sirve, 2.º: B2006-1-4, parámetro t desde la coordenada conocida (clave 4 | 11)
A = sp.Matrix([1, 2, 4])
B = sp.Matrix([2, 5, 6])
tt, = V.simbolos("tt")
Pt = A + tt * (B - A)
t_sol = sp.solve(sp.Eq(Pt[2], 10), tt)
Cp = Pt.subs(tt, t_sol[0])
V.ok(t_sol == [3] and list(Cp) == [4, 11, 10] and probs["B2006-1-4"]["clave"] == "4 | 11",
     "cita B2006-1-4: C = A + t(B − A); la coordenada z = 10 fija t = 3 y da x = 4, y = 11 (clave del CSV)")

# --- Cuándo sirve, 4.º: pendientes. det((1, m₁), (1, m₂)) = m₂ − m₁ y (1, m₁)·(1, m₂) = 1 + m₁m₂
d1, d2 = sp.Matrix([1, m1]), sp.Matrix([1, m2])
V.ok(sp.expand(det2(d1, d2) - (m2 - m1)) == 0 and sp.expand(d1.dot(d2) - (1 + m1 * m2)) == 0,
     "direcciones (1, m₁) y (1, m₂): determinante m₂ − m₁ y producto escalar 1 + m₁m₂")
# B2019-1-3: tangente paralela a la cuerda (misma pendiente 2); B2017-2: cuerda perpendicular a la tangente (producto −1)
V.ok(probs["B2019-1-3"]["clave"].split(" | ")[0] == "2"
     and r"-b - \dfrac{1}{2b}" in probs["B2017-2"]["clave"],
     "citas B2019-1-3 (tangente paralela a una cuerda: igual pendiente) y B2017-2 (cuerda perpendicular a una tangente), contra su clave")
aa_, bb_ = V.simbolos("aa bb")
sol17 = sp.solve(sp.Eq((aa_ + bb_) * 2 * bb_, -1), aa_)
V.ok(sol17 == [-bb_ - 1 / (2 * bb_)],
     "B2017-2: pendiente de la cuerda de y = x² (a + b) por la de la tangente en b (2b) igual a −1 da a = −b − 1/(2b)")

# --- Cuándo no sirve: vector nulo, planos de perpendiculares, cocientes, rectas alabeadas
z = sp.Matrix([0, 0])
V.ok(z.dot(W) == 0 and det2(z, W) == 0 and det2(W, z) == 0,
     "cuándo no sirve: con un vector nulo, el producto escalar y el determinante valen 0 para cualquier otro vector")
u0 = sp.Matrix([1, 2, 3])
p1, p2 = sp.Matrix([2, -1, 0]), sp.Matrix([3, 0, -1])
V.ok(u0.dot(p1) == 0 and u0.dot(p2) == 0 and p1.cross(p2) != sp.zeros(3, 1),
     "cuándo no sirve: para u = (1, 2, 3), (2, −1, 0) y (3, 0, −1) son perpendiculares y no paralelos entre sí (todo un plano)")
dr = sp.Matrix([3, 0, 4])
V.ok(dr[1] == 0 and sp.Matrix([6, 0, 8]).cross(dr) == sp.zeros(3, 1) and dr.dot(dr) == 25,
     "cuándo no sirve: la dirección (3, 0, 4) tiene una componente nula (el cociente y/0 no existe), pero (6, 0, 8) = 2(3, 0, 4) es paralelo")
s_, r_ = V.simbolos("s_ r_")
L1 = sp.Matrix([s_, 0, 0])
L2 = sp.Matrix([0, r_, 1])
V.ok(sp.Matrix([1, 0, 0]).dot(sp.Matrix([0, 1, 0])) == 0 and sp.solve(list(L1 - L2), [s_, r_], dict=True) == [],
     "cuándo no sirve: el eje x (dirección (1, 0, 0)) y la recta por (0, 0, 1) de dirección (0, 1, 0) tienen direcciones perpendiculares y ningún punto común")

# --- Figura (figuras/herramienta.tex): u = (3, 2), w = (−2, 3) = (−b, a), recta y = 2x/3, marca de ángulo recto
uf, wf = sp.Matrix([3, 2]), sp.Matrix([-2, 3])
V.ok(uf.dot(wf) == 0 and list(wf) == [-uf[1], uf[0]] and R(2, 3) * uf[0] == uf[1],
     "figura: u = (3, 2), w = (−2, 3) = (−b, a) es perpendicular a u, y la recta discontinua y = 2x/3 pasa por u")
unit_u = uf / sp.sqrt(uf.dot(uf))
unit_w = wf / sp.sqrt(wf.dot(wf))
esq = [R(1, 2) * unit_u, R(1, 2) * (unit_u + unit_w), R(1, 2) * unit_w]
V.ok([tuple(round(float(c), 3) for c in p) for p in esq] == [(0.416, 0.277), (0.139, 0.693), (-0.277, 0.416)],
     "figura: la marca de ángulo recto tiene vértices (0.416, 0.277), (0.139, 0.693) y (−0.277, 0.416)")
ventana = (R(-26, 10), R(42, 10), R(-12, 10), R(36, 10))
extremos = [(3, 2), (-2, 3), (R(-18, 10), R(2, 3) * R(-18, 10)), (R(42, 10), R(2, 3) * R(42, 10))]
V.ok(all(ventana[0] <= p[0] <= ventana[1] and ventana[2] <= p[1] <= ventana[3] for p in extremos),
     "figura: u, w y los extremos de la recta caen en la ventana x ∈ [−2.6, 4.2], y ∈ [−1.2, 3.6]")

V.fin()
