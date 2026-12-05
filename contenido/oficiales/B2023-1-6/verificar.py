"""Verificación de MEXT 2023 · Sección 1 · Pregunta 6 (B2023-1-6).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex (cuentas numéricas); los renglones con vectores
(\\vec) los cubren las comprobaciones explícitas de aquí:
  1. la solución del oficial y su clave (V.clave);
  2. la Discusión (giro de 90°, identidad det² + (u·v)² = |u|²|v|², proporción de componentes) y la Trampa;
  3. las prácticas (propiedad del cuadrado perfecto en la gemela, respuesta única, ninguna igual a la clave de un oficial);
  4. la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import casilla_de_algun_oficial, clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
R = sp.Rational
M = sp.Matrix
x, y, k = V.simbolos("x y k")
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
claves_completas = {r["clave"].replace(" ", "") for r in probs.values()}


def det2(u, v):
    return sp.expand(u[0] * v[1] - u[1] * v[0])


def dot(u, v):
    return sp.expand(u[0] * v[0] + u[1] * v[1])


def paralelos(u, v):
    return det2(u, v) == 0 and u != M([0, 0]) and v != M([0, 0])


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
a, b, c = M([x, -4]), M([6, x - 7]), M([3, -5])
s = b + c
V.ok(list(s) == [9, x - 12],
     "b + c = (6 + 3, (x − 7) + (−5)) = (9, x − 12)",
     en=("solucion", "(6 + 3,\\ (x - 7) + (-5))"))
ec = det2(a, s)
V.ok(sp.expand(ec - (x * (x - 12) - (-4) * 9)) == 0 and sp.expand(ec - (x**2 - 12 * x + 36)) == 0
     and a != M([0, 0]) and s != M([0, 0]),
     "a ∥ b + c ⇔ x(x − 12) − (−4)·9 = 0, es decir x² − 12x + 36 = 0; ni a (−4 ≠ 0) ni b + c (9 ≠ 0) son el vector nulo para ningún x",
     en=("solucion", "son paralelos si y solo si $x\\,(x - 12)"))
sol_x = sp.solve(ec, x)
V.confirmar("solucion", "x", sol_x[0])
V.ok(sol_x == [6] and sp.factor(ec) == (x - 6)**2 and sp.discriminant(ec, x) == 0,
     "x² − 12x + 36 = (x − 6)²: raíz doble x = 6 (discriminante 0)")
a6, s6 = a.subs(x, 6), s.subs(x, 6)
V.ok(list(a6) == [6, -4] and list(s6) == [9, -6] and s6 == R(3, 2) * a6 and R(9, 6) == R(-6, -4) == R(3, 2) and paralelos(a6, s6),
     "con x = 6: a = (6, −4), b + c = (9, −6) = (3/2) a; 9/6 = −6/−4 = 3/2",
     en=("solucion", "Con $x = 6$: $\\vec{a} = (6, -4)$"))
d = M([3, y])
ecd = dot(d, a6)
sol_y = sp.solve(ecd, y)
V.ok(sp.expand(ecd - (3 * 6 + y * (-4))) == 0 and sp.expand(ecd - (18 - 4 * y)) == 0 and sol_y == [R(9, 2)],
     "d = (3, y) ⊥ a = (6, −4) ⇔ 3·6 + y·(−4) = 0, es decir 18 − 4y = 0, y = 9/2",
     en=("solucion", "es ortogonal a $\\vec{a} = (6, -4)$ si y solo si"))
V.confirmar("solucion", "y", sol_y[0])
d_sol = d.subs(y, R(9, 2))
V.ok(dot(d_sol, a6) == 0 and 3 * 6 + R(9, 2) * (-4) == 18 - 18 == 0,
     "comprobación: d · a = 3·6 + (9/2)(−4) = 18 − 18 = 0",
     en=("solucion", "Comprobación: $\\vec{d} \\cdot \\vec{a}"))
V.clave([sol_x[0], sol_y[0]])
V.ok(probs["B2023-1-6"]["pts_por_casilla"] in ("4.0", "4") and probs["B2023-1-6"]["casillas"] in ("2", "2.0")
     and "4.5" in probs["B2023-1-6"]["respuesta_oficial"],
     "nota de \\Respuesta: la clave oficial asigna 4 puntos a cada casilla (2 casillas) y acepta 4.5 en la segunda")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: ortogonal a a = (a1, a2) ⇔ paralelo a (−a2, a1)
a1, a2, u1, u2 = V.simbolos("a1 a2 u1 u2")
V.ok(sp.expand(det2(M([u1, u2]), M([-a2, a1])) - dot(M([u1, u2]), M([a1, a2]))) == 0,
     "u ⊥ (a₁, a₂) ⇔ det(u, (−a₂, a₁)) = u · (a₁, a₂) = 0: ortogonal es paralelo al vector girado",
     en=("solucion", "Los vectores ortogonales a $\\vec{a} = (6, -4)$ son los múltiplos"))
g = M([-a6[1], a6[0]])
V.ok(list(g) == [4, 6] and dot(g, a6) == 0,
     "el vector girado de a = (6, −4) es (−a₂, a₁) = (4, 6) y es perpendicular a a")


# Parametrización del conjunto w · u = 0. Para hablar de direcciones perpendiculares se excluye w = 0.
def es_multiplo(w, g_):
    if g_ == (0, 0):
        return w == (0, 0)                    # t · (0, 0) = (0, 0) para todo t
    i_ = 0 if g_[0] != 0 else 1
    t_ = R(w[i_], g_[i_])
    return w == (t_ * g_[0], t_ * g_[1])


grilla = [(i_, j_) for i_ in range(-3, 4) for j_ in range(-3, 4)]
cumple = all((dot(w_, u_) == 0) == es_multiplo(w_, (-u_[1], u_[0])) for u_ in grilla if u_ != (0, 0) for w_ in grilla)
V.ok(cumple and dot((1, 0), (0, 0)) == 0 and not es_multiplo((1, 0), (-0, 0))  # (−u₂, u₁) = (−0, 0) con u = (0, 0)
     and [w_ for w_ in grilla if dot(w_, (0, 0)) == 0] == grilla and [w_ for w_ in grilla if es_multiplo(w_, (0, 0))] == [(0, 0)],
     "Regla: en la cuadrícula [−3, 3]², para u ≠ (0, 0), w · u = 0 caracteriza los múltiplos de (−u₂, u₁); el libro excluye w = 0 al hablar de perpendicularidad. "
     "Con u = (0, 0), todo w satisface w · u = 0, pero solo w = (0, 0) es múltiplo del vector nulo")
V.ok(det2(M([3, y]), M([4, 6])) == 18 - 4 * y and sp.solve(det2(M([3, y]), M([4, 6])), y) == [R(9, 2)],
     "d = (3, y) ∥ (4, 6) ⇔ 3·6 − y·4 = 0 ⇔ y = 9/2",
     en=("solucion", "es paralelo a $(4, 6)$ si y solo si"))
V.ok(det2(M([3, y]), M([4, 6])) == ecd and sp.solve(18 - 4 * y, y) == [R(9, 2)],
     "18 − 4y = 0 es la misma ecuación del producto escalar y del determinante con (4, 6): y = 9/2",
     en=("solucion", "la misma ecuación de la Solución"))
# cita a B2006-1-4: en el espacio el paralelismo se impone con un parámetro (su clave: 4 | 11)
V.ok(probs["B2006-1-4"]["clave"] == "4 | 11",
     "cita B2006-1-4: vectores del espacio, paralelismo con parámetro t (clave del CSV 4 | 11)")

# 2.2 La matemática detrás: |det| = |u||v| |sin θ|, u·v = |u||v| cos θ, det² + (u·v)² = |u|²|v|²
ru, rv, al, be = V.simbolos("ru rv al be", positive=True)
Uc = M([ru * sp.cos(al), ru * sp.sin(al)])
Vc = M([rv * sp.cos(be), rv * sp.sin(be)])
V.ok(sp.simplify(det2(Uc, Vc) - ru * rv * sp.sin(be - al)) == 0 and sp.simplify(dot(Uc, Vc) - ru * rv * sp.cos(be - al)) == 0
     and sp.simplify(det2(Uc, Vc)**2 + dot(Uc, Vc)**2 - ru**2 * rv**2) == 0,
     "det(u, v) = |u||v| sin(θ) (con signo), u · v = |u||v| cos θ y det² + (u · v)² = |u|²|v|² (identidad de Lagrange)")
V.ok(sp.sin(0) == 0 and sp.sin(sp.pi) == 0 and sp.cos(sp.pi / 2) == 0,
     "det se anula con θ = 0 o θ = π (paralelos) y u · v con θ = π/2 (ortogonales)")
V.ok(det2(a6, s6) == 0 and dot(a6, s6) == 78 and (6 * (-6) - (-4) * 9, 6 * 9 + (-4) * (-6)) == (0, 78),
     "a = (6, −4) y b + c = (9, −6): det = 6(−6) − (−4)·9 = 0 y a · (b + c) = 6·9 + (−4)(−6) = 78",
     en=("solucion", "$\\vec{a} = (6, -4)$ y $\\vec{b} + \\vec{c} = (9, -6)$: $\\det"))
V.ok(0**2 + 78**2 == 6084 == 52 * 117 and dot(a6, a6) == 36 + 16 == 52 and dot(s6, s6) == 81 + 36 == 117,
     "0² + 78² = 6084 = 52 · 117, con |a|² = 36 + 16 = 52 y |b + c|² = 81 + 36 = 117",
     en=("solucion", "$0^2 + 78^2 = 6084"))
V.ok(sp.discriminant(x**2 - 12 * x + 36, x) == 0,
     "el discriminante de x² − 12x + 36 es 0 (raíz doble): un único valor de x")

# 2.3 Método directo (giro) y método general (proporción)
V.ok(list(M([R(3, 4) * 4, R(3, 4) * 6])) == [3, R(9, 2)] and list(g) == [4, 6],
     "método directo: a = (6, −4) → (4, 6) y (3/4)(4, 6) = (3, 9/2)",
     en=("solucion", "\\vec{a} = (6, -4) \\to (4, 6)"))
prop = sp.Eq(x / 9, -4 / (x - 12))
sol_prop = sp.solve(prop, x)
a12, s12 = a.subs(x, 12), s.subs(x, 12)
V.ok(sol_prop == [6] and list(s12) == [9, 0] and list(a12) == [12, -4] and det2(a12, s12) == 36 and det2(a12, s12) != 0,
     "proporción x/9 = −4/(x − 12): da x = 6 y exige x ≠ 12; con x = 12, b + c = (9, 0) y a = (12, −4) no son paralelos (det = 36)")

# =============================================================================================
# Trampa: producto escalar en lugar de determinante
# =============================================================================================
ecp = dot(a, s)
xm = sp.solve(ecp, x)
am, sm = a.subs(x, xm[0]), s.subs(x, xm[0])
V.ok(sp.expand(ecp - (9 * x - 4 * (x - 12))) == 0 and sp.expand(ecp - (5 * x + 48)) == 0 and xm == [R(-48, 5)]
     and list(am) == [R(-48, 5), -4] and [float(t) for t in am] == [-9.6, -4.0] and [float(t) for t in sm] == [9.0, -21.6]
     and dot(am, sm) == 0 and det2(am, sm) != 0 and not paralelos(am, sm),
     "trampa: a · (b + c) = 9x − 4(x − 12) = 5x + 48 = 0 da x = −48/5; con él a = (−9.6, −4) y b + c = (9, −21.6) son perpendiculares y no paralelos")
V.ok(am[0] * sm[0] < 0 and am[1] * sm[1] > 0 and R(9, 6) == R(-6, -4),
     "trampa, comprobación: las primeras componentes (−9.6 y 9) tienen signo distinto y las segundas (−4 y −21.6) el mismo, luego no son proporcionales; con x = 6, 9/6 = −6/−4")

# =============================================================================================
# 3. Prácticas y respuestas
# =============================================================================================
# 3.1 Gemela: a = (x, −1), b = (5, x − 2), c = (4, −4), d = (2, y); respuesta 3 | 6
ag, bg, cg = M([x, -1]), M([5, x - 2]), M([4, -4])
sg = bg + cg
ecg = det2(ag, sg)
sol_xg = sp.solve(ecg, x)
ag3, sg3 = ag.subs(x, 3), sg.subs(x, 3)
V.ok(list(sg) == [9, x - 6] and sp.expand(ecg - (x**2 - 6 * x + 9)) == 0 and sp.factor(ecg) == (x - 3)**2 and sol_xg == [3]
     and sp.discriminant(ecg, x) == 0 and list(ag3) == [3, -1] and list(sg3) == [9, -3] and sg3 == 3 * ag3,
     "gemela: b + c = (9, x − 6), det = x² − 6x + 9 = (x − 3)² (raíz doble, como en el oficial), x = 3; a = (3, −1), b + c = (9, −3) = 3a",
     en=("respuestas:gemela", "(5 + 4,\\ (x - 2) + (-4))"))
V.ok(paralelos(ag3, sg3), "gemela: a y b + c son paralelos y no nulos para x = 3",
     en=("respuestas:gemela", "Con $x = 3$: $\\vec{a} = (3, -1)$"))
V.ok(sp.expand(ecg.subs(x, 3)) == 0 and 3 * (3 - 6) - (-1) * 9 == 0 and 9 != 0 and -1 != 0,
     "gemela: x(x − 6) − (−1)·9 = 0 con x = 3, y ni a ni b + c son nulos (−1 ≠ 0, 9 ≠ 0)",
     en=("respuestas:gemela", "Paralelos: $x\\,(x - 6)"))
dg = M([2, y])
sol_yg = sp.solve(dot(dg, ag3), y)
V.ok(sp.expand(dot(dg, ag3) - (2 * 3 + y * (-1))) == 0 and sp.expand(dot(dg, ag3) - (6 - y)) == 0 and sol_yg == [6]
     and dot(M([2, 6]), ag3) == 0,
     "gemela: d = (2, y) ⊥ a = (3, −1) ⇔ 2·3 + y·(−1) = 0 ⇔ y = 6",
     en=("respuestas:gemela", "ortogonal a $\\vec{a} = (3, -1)$"))
V.confirmar("respuestas:gemela", "x", 3)
V.confirmar("respuestas:gemela", "y", 6)
xe = sp.solve(dot(ag, sg), x)
V.ok(sp.expand(dot(ag, sg) - (9 * x - (x - 6))) == 0 and sp.expand(dot(ag, sg) - (8 * x + 6)) == 0 and xe == [R(-3, 4)]
     and dot(ag.subs(x, xe[0]), sg.subs(x, xe[0])) == 0 and det2(ag.subs(x, xe[0]), sg.subs(x, xe[0])) != 0,
     "gemela, «si se obtuvo −3/4»: a · (b + c) = 9x − (x − 6) = 8x + 6 = 0 da x = −3/4, con a ⊥ (b + c) y no paralelos")
V.ok("3|6" not in claves_completas and "3|\\dfrac{9}{2}" not in claves_completas and "6|\\dfrac{9}{2}" in claves_completas,
     "gemela: la respuesta (3, 6) no repite la clave de ningún oficial (la del oficial es 6 | 9/2)")

# 3.2 Variación: a = (x, 3), b = (x − 7, 4)
av, bv = M([x, 3]), M([x - 7, 4])
ecp1 = det2(av, bv)
sol1 = sp.solve(ecp1, x)
av21, bv21 = av.subs(x, -21), bv.subs(x, -21)
V.ok(sp.expand(ecp1 - (x * 4 - 3 * (x - 7))) == 0 and sp.expand(ecp1 - (x + 21)) == 0 and sol1 == [-21] and sp.degree(ecp1, x) == 1
     and list(av21) == [-21, 3] and list(bv21) == [-28, 4] and bv21 == R(4, 3) * av21 and paralelos(av21, bv21),
     "variación (1): det = 4x − 3(x − 7) = x + 21 = 0 da x = −21 (ecuación lineal); a = (−21, 3), b = (−28, 4) = (4/3) a",
     en=("respuestas:variacion", "$\\vec{a} \\parallel \\vec{b}$: $x \\cdot 4 - 3\\,(x - 7) = 0$"))
V.ok(sp.expand(4 * x - 3 * (x - 7) - (x + 21)) == 0 and (3 != 0 and 4 != 0),
     "variación (1): 4x − 3x + 21 = x + 21 = 0, x = −21; a y b no son nulos (3 ≠ 0, 4 ≠ 0)")
ecp2 = dot(av, bv)
sol2 = sp.solve(ecp2, x)
V.ok(sp.expand(ecp2 - (x * (x - 7) + 3 * 4)) == 0 and sp.expand(ecp2 - (x**2 - 7 * x + 12)) == 0 and sp.factor(ecp2) == (x - 3) * (x - 4)
     and sorted(sol2) == [3, 4] and sp.degree(ecp2, x) == 2 and sp.discriminant(ecp2, x) == 1
     and dot(M([3, 3]), M([-4, 4])) == 0 and dot(M([4, 3]), M([-3, 4])) == 0,
     "variación (2): a · b = x(x − 7) + 12 = x² − 7x + 12 = (x − 3)(x − 4), x = 3 o 4 (discriminante 1 > 0); (3, 3) · (−4, 4) = 0 y (4, 3) · (−3, 4) = 0",
     en=("respuestas:variacion", "$\\vec{a} \\perp \\vec{b}$: $x\\,(x - 7) + 3 \\cdot 4 = 0$"))
V.ok(sp.expand(ecp2 - (x**2 - 7 * x + 12)) == 0 and sp.factor(ecp2) == (x - 3) * (x - 4) and 3 + 4 == 7 and 3 * 4 == 12,
     "variación (2): x² − 7x + 12 = (x − 3)(x − 4); raíces enteras de suma 7 y producto 12",
     en=("respuestas:variacion", "raíces enteras, de suma $7$ y producto $12$"))
V.ok(sorted(sol2) == [3, 4] and dot(M([3, 3]), M([-4, 4])) == 0 and dot(M([4, 3]), M([-3, 4])) == 0,
     "variación (2): comprobación con x = 3 y x = 4",
     en=("respuestas:variacion", "Comprobación: con $x = 3$"))
V.ok(sp.degree(ecp1, x) == 1 and sp.degree(ecp2, x) == 2 and sp.expand(ecp1 - (4 * x - 3 * (x - 7))) == 0
     and sp.expand(ecp2 - (x * (x - 7) + 12)) == 0,
     "variación (3): el determinante 4x − 3(x − 7) es lineal en x y el producto escalar x(x − 7) + 12 es de segundo grado")
V.ok(list(av21) == [-21, 3] and list(bv21) == [-28, 4] and bv21 == R(4, 3) * av21 and -28 == R(4, 3) * (-21),
     "variación (1), comprobación: a = (−21, 3) y b = (−28, 4) = (4/3) a",
     en=("respuestas:variacion", "Comprobación: $\\vec{a} = (-21, 3)$"))
V.ok(sorted(sol2) == [3, 4] and 3 in sol2 and 4 in sol2,
     "variación (2): x = 3 o x = 4",
     en=("respuestas:variacion", "De donde $x = 3$ o $x = 4$"))
V.confirmar("respuestas:variacion", "x", -21)
V.ok(clave_de_algun_oficial(-21) == [] and casilla_de_algun_oficial(-21) == [],
     "variación: las respuestas x = −21 y x = 3, 4 (de dos soluciones) no repiten la clave de un oficial de una casilla")

# 3.3 Transferencia: ℓ: (k + 1)x + 6y = 5, m: 3x + (k − 2)y = 8
n1, n2 = M([k + 1, 6]), M([3, k - 2])
ecpar = det2(n1, n2)
solpar = sp.solve(ecpar, k)
V.ok(sp.expand(ecpar - ((k + 1) * (k - 2) - 6 * 3)) == 0 and sp.expand(ecpar - (k**2 - k - 20)) == 0
     and sp.factor(ecpar) == (k - 5) * (k + 4) and sorted(solpar) == [-4, 5] and -4 + 5 == 1 and -4 * 5 == -20
     and n1[1] != 0 and n2[0] != 0,
     "transferencia: normales (k + 1, 6) y (3, k − 2); paralelas ⇔ (k + 1)(k − 2) − 18 = k² − k − 20 = (k − 5)(k + 4) = 0, k = 5 o −4",
     en=("respuestas:transferencia", "Paralelas: $(k + 1)(k - 2) - 6 \\cdot 3 = 0$"))
V.ok(sp.expand(ecpar - (k**2 - k - 20)) == 0 and sp.factor(ecpar) == (k - 5) * (k + 4),
     "transferencia: k² − k − 20 = (k − 5)(k + 4)",
     en=("respuestas:transferencia", "es decir, $(k - 5)(k + 4) = 0$"))
X, Y = V.simbolos("X Y")
recta_l = (k + 1) * X + 6 * Y - 5    # ℓ: (k + 1)x + 6y = 5, como en practica.tex
recta_m = 3 * X + (k - 2) * Y - 8    # m: 3x + (k − 2)y = 8
# ℓ y m del script = las ecuaciones impresas en practica.tex (en= no admite «practica»: se lee el archivo y se interpreta cada ecuación)
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application  # noqa: E402
import re  # noqa: E402

tex_practica = (Path(__file__).resolve().parent / "practica.tex").read_text(encoding="utf-8")
imp_l = re.findall(r"\$\\ell\\colon\s*([^$]+?)\$", tex_practica)
imp_m = re.findall(r"\$m\\colon\s*([^$]+?)\$", tex_practica)


def desde_tex(ecuacion):
    """«lado izquierdo = lado derecho» (en x, y, k) → lado izquierdo − lado derecho."""
    izq, der = ecuacion.split("=")
    loc = {"x": X, "y": Y, "k": k}
    tr = standard_transformations + (implicit_multiplication_application,)
    return parse_expr(izq, local_dict=loc, transformations=tr) - parse_expr(der, local_dict=loc, transformations=tr)


V.ok(imp_l == ["(k + 1)x + 6y = 5"] and imp_m == ["3x + (k - 2)y = 8"]
     and sp.expand(desde_tex(imp_l[0]) - recta_l) == 0 and sp.expand(desde_tex(imp_m[0]) - recta_m) == 0
     and sp.expand(desde_tex(imp_m[0]) - recta_l) != 0,
     "transferencia: ℓ: (k + 1)x + 6y = 5 y m: 3x + (k − 2)y = 8, leídas de practica.tex, son las rectas del script (y m no es ℓ)")
V.ok(list(M([sp.Poly(recta_l, X, Y).coeff_monomial(X), sp.Poly(recta_l, X, Y).coeff_monomial(Y)])) == list(n1)
     and list(M([sp.Poly(recta_m, X, Y).coeff_monomial(X), sp.Poly(recta_m, X, Y).coeff_monomial(Y)])) == list(n2)
     and list(n1.subs(k, 1)) == [2, 6] and list(n2.subs(k, 1)) == [3, -1],
     "transferencia: vectores normales de ℓ y m = coeficientes de x y de y de cada ecuación, n₁ = (k + 1, 6) y n₂ = (3, k − 2)",
     en=("respuestas:transferencia", "Vectores normales:"))
# Rectas distintas: k = 5 → 6x + 6y = 5 y 3x + 3y = 8; k = −4 → −3x + 6y = 5 y 3x − 6y = 8
l5, m5 = M([6, 6, 5]), M([3, 3, 8])
l4, m4 = M([-3, 6, 5]), M([3, -6, 8])
V.ok(list(M([k + 1, 6, 5]).subs(k, 5)) == [6, 6, 5] and list(M([3, k - 2, 8]).subs(k, 5)) == [3, 3, 8]
     and 2 * 8 == 16 and 16 != 5 and l5[0] == 2 * m5[0] and l5[1] == 2 * m5[1] and l5[2] != 2 * m5[2],
     "transferencia, k = 5: ℓ: 6x + 6y = 5 y m: 3x + 3y = 8 son paralelas y no coinciden (2·8 = 16 ≠ 5)",
     en=("respuestas:transferencia", "Con $k = 5$: $\\ell"))
V.ok(list(M([k + 1, 6, 5]).subs(k, -4)) == [-3, 6, 5] and list(M([3, k - 2, 8]).subs(k, -4)) == [3, -6, 8]
     and l4[0] == -m4[0] and l4[1] == -m4[1] and l4[2] != -m4[2] and -8 != 5 and -1 * 8 == -8,
     "transferencia, k = −4: ℓ: −3x + 6y = 5 y m: 3x − 6y = 8 (es decir −3x + 6y = −8) son paralelas y no coinciden (5 ≠ −8)",
     en=("respuestas:transferencia", "Con $k = -4$: $\\ell"))
ecperp = dot(n1, n2)
solperp = sp.solve(ecperp, k)
V.ok(sp.expand(ecperp - (3 * (k + 1) + 6 * (k - 2))) == 0 and sp.expand(ecperp - (9 * k - 9)) == 0 and solperp == [1],
     "transferencia: perpendiculares ⇔ n₁ · n₂ = 3(k + 1) + 6(k − 2) = 9k − 9 = 0, k = 1",
     en=("respuestas:transferencia", "Perpendiculares: $\\vec{n}_1"))
V.ok(sp.solve(9 * k - 9, k) == [1] and sp.expand(ecperp - (9 * k - 9)) == 0,
     "transferencia: 9k − 9 = 0 da k = 1",
     en=("respuestas:transferencia", "$9k - 9 = 0$, de donde $k = 1$"))
V.ok(dot(M([2, 6]), M([3, -1])) == 0 and 2 * 3 + 6 * (-1) == 0,
     "transferencia, comprobación: con k = 1, n₁ = (2, 6), n₂ = (3, −1) y 2·3 + 6·(−1) = 0",
     en=("respuestas:transferencia", "Comprobación: con $k = 1$"))
V.ok(sorted(solpar) == [-4, 5] and solperp == [1] and {-4, 5} == set(solpar) and sorted(solpar)[0] < sorted(solpar)[1]
     and set(solpar).isdisjoint(set(solperp)) and sp.expand(ecpar.subs(k, 1)) != 0 and dot(n1.subs(k, 5), n2.subs(k, 5)) != 0,
     "transferencia, «si se obtuvo k = 5 o −4 en la parte perpendicular»: esos valores hacen paralelas las rectas (det = 0) y no perpendiculares (n₁ · n₂ ≠ 0)")
V.ok("-4|5|1" not in claves_completas and all(clave_de_algun_oficial(v) == [] for v in (-4,)),
     "transferencia: la respuesta (−4, 5, 1) no es la clave de ningún oficial")

# =============================================================================================
# 4. Figura (figuras/solucion.tex)
# =============================================================================================
# a = (6, −4) tinta; b + c = (9, −6) referencia; d = (3, 9/2) azul; marca de ángulo recto de lado 0.6 u
unit_a = a6 / sp.sqrt(dot(a6, a6))
unit_d = d_sol / sp.sqrt(dot(d_sol, d_sol))
esq = [R(3, 5) * unit_a, R(3, 5) * (unit_a + unit_d), R(3, 5) * unit_d]
V.ok(dot(a6, d_sol) == 0 and s6 == R(3, 2) * a6
     and [tuple(round(float(t), 3) for t in p) for p in esq] == [(0.499, -0.333), (0.832, 0.166), (0.333, 0.499)],
     "figura: a = (6, −4), b + c = (9, −6) = 3/2 a y d = (3, 9/2) ⊥ a; la marca de ángulo recto tiene vértices (0.499, −0.333), (0.832, 0.166), (0.333, 0.499)")
puntos = [(6, -4), (9, -6), (3, R(9, 2)), (0.499, -0.333), (0.832, 0.166), (0.333, 0.499)]
V.ok(all(-0.8 <= px <= 9.8 and -7.4 <= py <= 5.4 for px, py in puntos),
     "figura: los extremos de los vectores y la marca de ángulo recto caen en la ventana x ∈ [−0.8, 9.8], y ∈ [−7.4, 5.4]")

# =============================================================================================
# 5. Prácticas adicionales: d (combinada), e (inversa) y f (números con intención)
# =============================================================================================
import math  # noqa: E402
from claves_oficiales import _simple as _casilla_numerica  # noqa: E402


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismas casillas numéricas, en el mismo orden) es `respuesta`."""
    ids = []
    for fila in probs.values():
        lineas = [l_ for l_ in fila["respuesta_oficial"].split("<br>") if l_.strip() and not l_.strip().startswith("Puntuaci")]
        vals = [_casilla_numerica(l_) for l_ in lineas]
        if len(vals) == len(respuesta) and all(v_ is not None and sp.simplify(v_ - sp.sympify(r_)) == 0
                                               for v_, r_ in zip(vals, respuesta)):
            ids.append(fila["id"])
    return ids


V.ok(len(probs) == 125 and claves_que_coinciden([6, R(9, 2)]) == ["B2023-1-6"] and claves_que_coinciden([4, 11]) == ["B2006-1-4"],
     "claves de los 125 oficiales cargadas: el comparador reconoce la del propio oficial (6 | 9/2) y la de B2006-1-4 (4 | 11)")


def det_i(u, v):
    return u[0] * v[1] - u[1] * v[0]


def dot_i(u, v):
    return u[0] * v[0] + u[1] * v[1]


def angulo_i(u, v):
    """Ángulo entre dos vectores no nulos, en [0, π], por el arco coseno (independiente del determinante)."""
    return math.acos(dot_i(u, v) / math.sqrt(dot_i(u, u) * dot_i(v, v)))


vectores_i = [(i_, j_) for i_ in range(-4, 5) for j_ in range(-4, 5) if (i_, j_) != (0, 0)]

# ---- d (combinada): ángulo de 45° entre a = (x, 1) y b + c = (3, x − 3) (VEC.PARAL + TRI.ANGREC)
ac, bc, cc = M([x, 1]), M([5, x - 1]), M([-2, -2])
sc = bc + cc
Dc, Pc = det2(ac, sc), dot(ac, sc)
V.ok(list(sc) == [3, x - 3],
     "combinada: b + c = (5 − 2, (x − 1) − 2) = (3, x − 3)",
     en=("respuestas:combinada", r"\vec{b} + \vec{c} = (5 - 2,\ (x - 1) - 2)"))
V.ok(sp.expand(Dc - (x * (x - 3) - 1 * 3)) == 0 and sp.expand(Dc - (x**2 - 3 * x - 3)) == 0,
     "combinada: det(a, b + c) = x(x − 3) − 1·3 = x² − 3x − 3",
     en=("respuestas:combinada", r"Con $\vec{s} = \vec{b} + \vec{c}$"))
V.ok(sp.expand(Pc - (x * 3 + 1 * (x - 3))) == 0 and sp.expand(Pc - (4 * x - 3)) == 0,
     "combinada: a · (b + c) = 3x + 1·(x − 3) = 4x − 3",
     en=("respuestas:combinada", r"\vec{a} \cdot \vec{s} = x \cdot 3"))
V.ok(ac[1] == 1 and sc[0] == 3 and ac[1] != 0 and sc[0] != 0,
     "combinada: a y b + c no son nulos para ningún x (la segunda componente de a es 1 y la primera de b + c es 3)",
     en=("respuestas:combinada", r"$\vec{a} \neq \vec{0}$ y $\vec{s} \neq \vec{0}$ para todo $x$"))
# TRI.ANGREC con vectores directores: tan θ = |(m₁ − m₂)/(1 + m₁m₂)| = |det|/|u · v| (identidad y comparación con el arco coseno)
u1, u2, v1, v2 = sp.symbols("u1 u2 v1 v2", real=True, nonzero=True)
m1, m2 = u2 / u1, v2 / v1
Uc, Vc = M([u1, u2]), M([v1, v2])
V.ok(sp.simplify((m1 - m2) / (1 + m1 * m2) + det2(Uc, Vc) / dot(Uc, Vc)) == 0
     and all(R(abs(det_i((0, j_), (i_, k_))), abs(dot_i((0, j_), (i_, k_)))) == 1 / abs(R(k_, i_))
             for j_ in (-3, -1, 2, 5) for i_ in (-4, -1, 3, 6) for k_ in (-5, -2, 1, 4))
     and all(abs(math.tan(min(angulo_i(u_, v_), math.pi - angulo_i(u_, v_))) - abs(det_i(u_, v_)) / abs(dot_i(u_, v_))) < 1e-9
             for u_ in vectores_i for v_ in vectores_i if dot_i(u_, v_) != 0),
     "combinada, TRI.ANGREC: (m₁ − m₂)/(1 + m₁m₂) = −det/(u · v) con m₁ = u₂/u₁, m₂ = v₂/v₁; con u vertical, |det|/|u · v| = 1/|m|; y tan θ = |det|/|u · v| "
     "para el ángulo agudo θ de los 6400 pares de vectores con componentes en [−4, 4] (arco coseno)",
     en=("respuestas:combinada", r"Rectas de direcciones $\vec{u}$ y $\vec{v}$"))
# (1) φ = 45° ⇔ |det| = u · v > 0 (para el ángulo φ en [0°, 180°] entre vectores)
V.ok(all((abs(angulo_i(u_, v_) - math.pi / 4) < 1e-9) == (abs(det_i(u_, v_)) == dot_i(u_, v_) and dot_i(u_, v_) > 0)
         for u_ in vectores_i for v_ in vectores_i),
     "combinada (1): para los 6400 pares de vectores no nulos con componentes en [−4, 4], el ángulo entre ellos es 45° si y solo si |det| = u · v > 0 (arco coseno)",
     en=("respuestas:combinada", r"(1) Para el ángulo $\varphi$ entre los vectores"))
ec_mas, ec_menos = sp.expand(Dc - Pc), sp.expand(Dc + Pc)
V.ok(ec_mas == x**2 - 7 * x and sp.factor(ec_mas) == x * (x - 7) and sp.solve(ec_mas, x) == [0, 7]
     and sp.solve(sp.Eq(x**2 - 3 * x - 3, 4 * x - 3), x) == [0, 7],
     "combinada: det = a · s ⇔ x² − 3x − 3 = 4x − 3 ⇔ x(x − 7) = 0, raíces 0 y 7",
     en=("respuestas:combinada", r"Si $\det = \vec{a} \cdot \vec{s}$"))
V.ok(ec_menos == x**2 + x - 6 and sp.factor(ec_menos) == (x + 3) * (x - 2) and sp.solve(ec_menos, x) == [-3, 2]
     and sp.solve(sp.Eq(x**2 - 3 * x - 3, -4 * x + 3), x) == [-3, 2],
     "combinada: det = −a · s ⇔ x² − 3x − 3 = −4x + 3 ⇔ (x + 3)(x − 2) = 0, raíces −3 y 2",
     en=("respuestas:combinada", r"Si $\det = -\vec{a} \cdot \vec{s}$"))
V.ok(sp.solve_univariate_inequality(Pc > 0, x, relational=False) == sp.Interval.open(R(3, 4), sp.oo)
     and [r_ for r_ in (0, 7, -3, 2) if Pc.subs(x, r_) > 0] == [7, 2] and [r_ for r_ in (0, 7, -3, 2) if Pc.subs(x, r_) < 0] == [0, -3],
     "combinada: 4x − 3 > 0 ⇔ x > 3/4; de las raíces 0, 7, −3 y 2 solo 7 y 2 lo cumplen",
     en=("respuestas:combinada", r"$4x - 3 > 0 \iff x > 3/4$"))
a7, s7, a2, s2 = ac.subs(x, 7), sc.subs(x, 7), ac.subs(x, 2), sc.subs(x, 2)
V.ok(list(a7) == [7, 1] and list(s7) == [3, 4] and det2(a7, s7) == 25 == dot(a7, s7)
     and list(a2) == [2, 1] and list(s2) == [3, -1] and det2(a2, s2) == -5 and dot(a2, s2) == 5
     and sp.acos(sp.simplify(dot(a7, s7) / sp.sqrt(dot(a7, a7) * dot(s7, s7)))) == sp.pi / 4
     and sp.acos(sp.simplify(dot(a2, s2) / sp.sqrt(dot(a2, a2) * dot(s2, s2)))) == sp.pi / 4,
     "combinada: con x = 7 y x = 2, |det| = a · s > 0 y el ángulo entre los vectores es exactamente π/4 (arco coseno)",
     en=("respuestas:combinada", r"Comprobación: con $x = 7$"))
# Independiente del determinante: cos² φ = 1/2 ⇔ 2 (a · s)² = |a|²|s|² da las cuatro raíces; con a · s > 0 quedan x = 2 y x = 7
ec_coseno = sp.expand(2 * Pc**2 - dot(ac, ac) * dot(sc, sc))
raices_coseno = sp.solve(ec_coseno, x)
V.ok(sorted(raices_coseno) == [-3, 0, 2, 7] and sorted(r_ for r_ in raices_coseno if Pc.subs(x, r_) > 0) == [2, 7],
     "combinada (1): cos² φ = 1/2 (cuártica 2(a · s)² = |a|²|s|²) tiene las raíces −3, 0, 2 y 7; con a · s > 0 (cos φ > 0), x = 2 o x = 7")
V.ok(all(sp.acos(sp.simplify(Pc.subs(x, r_) / sp.sqrt(dot(ac, ac).subs(x, r_) * dot(sc, sc).subs(x, r_)))) in (sp.pi / 4, 3 * sp.pi / 4)
         for r_ in raices_coseno)
     and [sp.acos(sp.simplify(Pc.subs(x, r_) / sp.sqrt(dot(ac, ac).subs(x, r_) * dot(sc, sc).subs(x, r_)))) for r_ in sorted(raices_coseno)]
     == [3 * sp.pi / 4, 3 * sp.pi / 4, sp.pi / 4, sp.pi / 4],
     "combinada (2): en las cuatro raíces el ángulo agudo entre las rectas es π/4: el ángulo entre los vectores es π/4 (x = 2, 7) o 3π/4 (x = −3, 0)",
     en=("respuestas:combinada", r"(2) El ángulo agudo $\theta$ entre las rectas"))
V.ok(all((abs(math.tan(min(angulo_i((x_, 1), (3, x_ - 3)), math.pi - angulo_i((x_, 1), (3, x_ - 3)))) - 1) < 1e-9) == (x_ in (-3, 0, 2, 7))
         for x_ in range(-60, 61))
     and all(abs(angulo_i((xs_ / 20, 1), (3, xs_ / 20 - 3)) - math.pi / 4) > 1e-6 for xs_ in range(-1200, 1201)
             if xs_ not in (40, 140)),
     "combinada: entre x = −60 y x = 60 (paso 1/20), el ángulo entre los vectores a y b + c es 45° solo en x = 2 y x = 7, "
     "y el ángulo agudo entre las rectas es 45° solo en x = −3, 0, 2 y 7 (barrido numérico con arco coseno)")
a0, s0 = ac.subs(x, 0), sc.subs(x, 0)
V.ok(list(a0) == [0, 1] and list(s0) == [3, -3] and a0[0] == 0 and R(s0[1], s0[0]) == -1 and 1 / abs(R(s0[1], s0[0])) == 1
     and abs(det2(a0, s0)) / abs(dot(a0, s0)) == 1,
     "combinada: con x = 0, a = (0, 1) es vertical, b + c = (3, −3) tiene pendiente −1 y tan θ = 1/|−1| = 1 (TRI.ANGREC, recta vertical)",
     en=("respuestas:combinada", r"En $x = 0$, $\vec{a} = (0, 1)$ es vertical"))
am3, sm3 = ac.subs(x, -3), sc.subs(x, -3)
V.ok(dot(a0, s0) == -3 and dot(am3, sm3) == -15 and det2(a0, s0) == -3 and det2(am3, sm3) == 15
     and sp.acos(sp.simplify(dot(a0, s0) / sp.sqrt(dot(a0, a0) * dot(s0, s0)))) == 3 * sp.pi / 4
     and sp.acos(sp.simplify(dot(am3, sm3) / sp.sqrt(dot(am3, am3) * dot(sm3, sm3)))) == 3 * sp.pi / 4,
     "combinada, «Si se obtuvo x = −3, 0, 2 o 7»: con x = 0 y x = −3, a · s = −3 y −15 < 0 y el ángulo entre los vectores es 3π/4 = 135°")
V.ok(claves_que_coinciden([2, 7]) == [] and claves_que_coinciden([-3, 0, 2, 7]) == [],
     "combinada: las respuestas (2, 7) y (−3, 0, 2, 7) no coinciden con la clave de ningún oficial")

# ---- e (inversa): c = (p, q) para que a = (x, −4) ∥ b + c solo en x = 4
pi_, qi_ = V.simbolos("pi_ qi_")
ai, bi, ci = M([x, -4]), M([6, x - 7]), M([pi_, qi_])
si_ = bi + ci
Di = det2(ai, si_)
V.ok(list(si_) == [6 + pi_, x - 7 + qi_],
     "inversa: b + c = (6 + p, (x − 7) + q)",
     en=("respuestas:inversa", r"\vec{b} + \vec{c} = (6 + p,\ (x - 7) + q)"))
V.ok(sp.expand(Di - (x * (x - 7 + qi_) - (-4) * (6 + pi_))) == 0 and ai[1] == -4,
     "inversa: det(a, b + c) = x(x − 7 + q) − (−4)(6 + p); a no es nulo (−4 ≠ 0) y un determinante nulo exige comprobar la suma",
     en=("respuestas:inversa", r"El determinante se anula cuando"))
V.ok(sp.expand(Di - (x**2 + (qi_ - 7) * x + 4 * (6 + pi_))) == 0 and sp.Poly(Di, x).LC() == 1 and sp.degree(Di, x) == 2,
     "inversa: el determinante es x² + (q − 7)x + 4(6 + p): segundo grado con coeficiente director 1",
     en=("respuestas:inversa", r"\M{x^2 + (q - 7)\,x + 4\,(6 + p) = 0}"))
b_, c_ = V.simbolos("b_ c_")
V.ok(sp.factor(x**2 + b_ * x + (-16 - 4 * b_)) == (x - 4) * (x + b_ + 4) and sp.solve(sp.Eq(-b_ - 4, 4), b_) == [-8]
     and sp.discriminant(x**2 + b_ * x + c_, x) == b_**2 - 4 * c_
     and sp.solve(sp.Eq(sp.discriminant(x**2 + b_ * x + c_, x), 0), c_) == [b_**2 / 4],
     "inversa: un polinomio real x² + bx + c con raíz 4 es (x − 4)(x + b + 4); su otra raíz −b − 4 es real y, si 4 es la única raíz real, vale 4 (b = −8): raíz doble",
     en=("respuestas:inversa", r"Si $4$ es la única raíz real, es raíz doble."))
V.ok(sp.expand((x - 4)**2 - (x**2 - 8 * x + 16)) == 0,
     "inversa: (x − 4)² = x² − 8x + 16",
     en=("respuestas:inversa", r"= (x - 4)^2 = x^2 - 8x + 16"))
sol_pq = sp.solve([sp.Eq(sp.expand(Di - (x - 4)**2).coeff(x, 1), 0), sp.Eq(sp.expand(Di - (x - 4)**2).coeff(x, 0), 0)], [pi_, qi_], dict=True)
V.ok(sol_pq == [{pi_: -2, qi_: -1}] and (qi_ - 7 + 8).subs(qi_, -1) == 0 and (4 * (6 + pi_) - 16).subs(pi_, -2) == 0,
     "inversa: q − 7 = −8 y 4(6 + p) = 16 tienen la solución única q = −1, p = −2 (SymPy)",
     en=("respuestas:inversa", r"De los coeficientes: $q - 7 = -8$"))
ci4 = M([-2, -1])
si4 = bi + ci4
V.ok(list(si4) == [4, x - 8] and sp.expand(det2(ai, si4) - (x * (x - 8) + 16)) == 0 and sp.factor(det2(ai, si4)) == (x - 4)**2
     and sp.solveset(det2(ai, si4), x, sp.S.Reals) == sp.FiniteSet(4),
     "inversa, comprobación: con c = (−2, −1), b + c = (4, x − 8) y det = x(x − 8) + 16 = (x − 4)², que solo se anula en x = 4",
     en=("respuestas:inversa", r"Comprobación: con $\vec{c} = (-2, -1)$"))
V.ok(list(ai.subs(x, 4)) == [4, -4] and list(si4.subs(x, 4)) == [4, -4] and ai.subs(x, 4) == si4.subs(x, 4)
     and si4[0] == 4 and all(si4.subs(x, xv)[0] != 0 for xv in range(-20, 21)),
     "inversa: con x = 4, a = b + c = (4, −4); b + c no es nulo para ningún x (su primera componente es 4)",
     en=("respuestas:inversa", r"Con $x = 4$: $\vec{a} = (4, -4)$"))


def conjunto_paralelos(p_, q_, estricto):
    """Valores reales de x para los que a = (x, −4) y b + c = (6 + p, x − 7 + q) son paralelos (determinante nulo).
    Con estricto = True, el vector nulo no cuenta como paralelo (ni a ningún otro)."""
    pol = sp.Poly(x**2 + (q_ - 7) * x + 4 * (6 + p_), x)
    raices = {r_ for r_ in sp.roots(pol, x).keys() if r_.is_real}
    if estricto and p_ == -6:
        raices.discard(7 - q_)
    return raices


V.ok([(p_, q_) for p_ in range(-14, 15) for q_ in range(-14, 21) if conjunto_paralelos(p_, q_, False) == {4}] == [(-2, -1)]
     and [(p_, q_) for p_ in range(-14, 15) for q_ in range(-14, 21) if conjunto_paralelos(p_, q_, True) == {4}] == [(-2, -1)],
     "inversa: entre los 29 × 35 vectores c = (p, q) con p, q enteros en [−14, 14] × [−14, 20], solo c = (−2, −1) hace paralelos a a y b + c únicamente en x = 4 "
     "(con el vector nulo contado como paralelo y sin contarlo: p = −6 no sirve en ningún caso)",
     en=("respuestas:inversa", r"Otro vector $\vec{c} = (p, q)$ con esa propiedad"))
V.ok(sp.factor(det2(ai, bi + M([-2, 15]))) == (x + 4)**2 and sp.solveset(det2(ai, bi + M([-2, 15])), x, sp.S.Reals) == sp.FiniteSet(-4)
     and sp.expand(sp.expand((x + 4)**2).coeff(x, 1)) == 8 and -(4 + 4) == -8,
     "inversa, «Si se obtuvo q = 15»: con c = (−2, 15), det = (x + 4)², de raíz doble x = −4 y no x = 4; el coeficiente de x es −(suma de raíces) = −8")
V.ok(claves_que_coinciden([-2, -1]) == [],
     "inversa: la respuesta (−2, −1) no es la clave completa de ningún oficial (ni la del propio, 6 | 9/2)")

V.ok(sp.factor(Di.subs(pi_, -6)) == x*(x + qi_ - 7)
     and si_.subs({pi_: -6, x: 7 - qi_}) == sp.zeros(2, 1)
     and conjunto_paralelos(-6, 7, True) == set()
     and conjunto_paralelos(-6, 3, True) == {0},
     "inversa: p = −6 excluye la raíz que anula la suma y solo x = 0 puede quedar",
     en=("respuestas:inversa", "Si $p=-6$, el determinante"))

# ---- f (números con intención): a = (x, −2), u = (2, x − k); propiedad: det = x² − kx + 4 cuadrado perfecto (discriminante nulo)
an, un = M([x, -2]), M([2, x - k])
Dn = det2(an, un)
disc_n = sp.discriminant(Dn, x)
V.ok(sp.expand(Dn - (x * (x - k) - (-2) * 2)) == 0 and sp.expand(Dn - (x**2 - k * x + 4)) == 0 and an[1] == -2 and un[0] == 2,
     "intención: det(a, u) = x(x − k) − (−2)·2 = x² − kx + 4; a y u no son nulos (−2 ≠ 0 y 2 ≠ 0)",
     en=("respuestas:intencion", r"\det(\vec{a}, \vec{u}) = x\,(x - k)"))
V.ok(disc_n == k**2 - 16 and sorted(sp.solve(disc_n, k)) == [-4, 4]
     and all(len(sp.solve(Dn.subs(k, kv), x)) == (1 if kv in (-4, 4) else 2 if abs(kv) > 4 else 0)
             for kv in [R(j_, 2) for j_ in range(-30, 31)]),
     "intención (1): el discriminante k² − 16 de x² − kx + 4 se anula solo con k = ±4; con |k| > 4 hay dos soluciones reales, con |k| < 4 ninguna y con k = ±4 una (61 valores de k)",
     en=("respuestas:intencion", r"(1) $\vec{a} \parallel \vec{u}$ si y solo si"))
V.ok(sp.factor(Dn.subs(k, 4)) == (x - 2)**2 and sp.solve(Dn.subs(k, 4), x) == [2],
     "intención: con k = 4, x² − 4x + 4 = (x − 2)², de donde x = 2",
     en=("respuestas:intencion", r"Con $k = 4$: $x^2 - 4x + 4"))
V.ok(sp.factor(Dn.subs(k, -4)) == (x + 2)**2 and sp.solve(Dn.subs(k, -4), x) == [-2],
     "intención: con k = −4, x² + 4x + 4 = (x + 2)², de donde x = −2",
     en=("respuestas:intencion", r"Con $k = -4$: $x^2 + 4x + 4"))
a_k4, u_k4, a_km4, u_km4 = an.subs(x, 2), un.subs({x: 2, k: 4}), an.subs(x, -2), un.subs({x: -2, k: -4})
V.ok(list(a_k4) == [2, -2] and a_k4 == u_k4 and list(a_km4) == [-2, -2] and list(u_km4) == [2, 2] and u_km4 == -a_km4
     and det2(a_k4, u_k4) == 0 and det2(a_km4, u_km4) == 0,
     "intención, comprobación: con k = 4 y x = 2, a = u = (2, −2); con k = −4 y x = −2, a = (−2, −2) y u = (2, 2) = −a",
     en=("respuestas:intencion", r"Comprobación: con $k = 4$ y $x = 2$"))
# La propiedad: x² − kx + 4 = (x − k/2)² ⇔ k² = 16 (como en el problema, x(x − 12) + 36 = (x − 6)², 12² = 4·36)
V.ok(sp.expand((x - k / 2)**2 - (x**2 - k * x + k**2 / 4)) == 0 and sp.solve(sp.Eq(k**2 / 4, 4), k) == [-4, 4]
     and sp.solve(k**2 - 4 * 4, k) == [-4, 4] and sp.expand(x * (x - 12) + 36 - (x - 6)**2) == 0 and 12**2 == 4 * 36
     and sp.discriminant(x * (x - 12) + 36, x) == 0,
     "intención: la propiedad (determinante cuadrado perfecto, discriminante 0) se cumple para k = ±4 (k² = 4·4) como en el problema (x(x − 12) + 36 = (x − 6)², 12² = 4·36), "
     "y solo entonces",
     en=("respuestas:intencion", r"La propiedad que se aprovecha es la del problema"))
V.ok(sp.factor(Dn.subs(k, 5)) == (x - 1) * (x - 4) and sorted(sp.solve(Dn.subs(k, 5), x)) == [1, 4],
     "intención (2): con k = 5, x² − 5x + 4 = (x − 1)(x − 4), de donde x = 1 o x = 4",
     en=("respuestas:intencion", r"(2) Con $k = 5$"))
a_1, u_1, a_4, u_4 = an.subs(x, 1), un.subs({x: 1, k: 5}), an.subs(x, 4), un.subs({x: 4, k: 5})
V.ok(list(a_1) == [1, -2] and list(u_1) == [2, -4] and u_1 == 2 * a_1 and list(a_4) == [4, -2] and list(u_4) == [2, -1]
     and u_4 == R(1, 2) * a_4 and det2(a_1, u_1) == 0 and det2(a_4, u_4) == 0,
     "intención (2), comprobación: con x = 1, a = (1, −2) y u = (2, −4) = 2a; con x = 4, a = (4, −2) y u = (2, −1) = a/2",
     en=("respuestas:intencion", r"Comprobación: con $x = 1$"))
V.ok(disc_n.subs(k, 5) == 9 and disc_n.subs(k, 4) == disc_n.subs(k, -4) == 0 and len(sp.solve(Dn.subs(k, 5), x)) == 2
     and sp.sqrt(sp.discriminant(Dn.subs(k, 5), x)) == 3 and sp.factor(Dn.subs(k, 5)) != (x - R(5, 2))**2,
     "intención (2), el contraejemplo no cumple la propiedad: con k = 5 el discriminante es 5² − 16 = 9 > 0 (no es un cuadrado perfecto de un binomio; dos raíces distintas), mientras que con k = ±4 vale 0",
     en=("respuestas:intencion", r"El discriminante es $5^2 - 4 \cdot 4 = 9 > 0$"))
V.ok(sp.factor(Dn.subs(k, -4)) == (x + 2)**2 and disc_n.subs(k, -4) == 0 and sorted(sp.solve(disc_n, k)) == [-4, 4],
     "intención, «Si se obtuvo solo k = 4»: k² = 16 tiene dos soluciones, y k = −4 también da un cuadrado perfecto, (x + 2)², con x = −2")
V.ok(claves_que_coinciden([4, 2, -4, -2]) == [] and claves_que_coinciden([1, 4]) == [] and claves_que_coinciden([4, 2]) == [],
     "intención: las respuestas (k = 4, x = 2; k = −4, x = −2) y (x = 1, 4) no coinciden con la clave de ningún oficial")

# ---- la gemela conserva la propiedad del oficial (determinante cuadrado perfecto, discriminante 0)
V.ok(sp.discriminant(ecg, x) == 0 and sp.discriminant(ec, x) == 0 and sp.factor(ecg) == (x - 3)**2 and sp.factor(ec) == (x - 6)**2,
     "gemela: conserva la propiedad del oficial: x² − 6x + 9 = (x − 3)² es un cuadrado perfecto (discriminante 0), como x² − 12x + 36 = (x − 6)² en el oficial")

V.fin()
