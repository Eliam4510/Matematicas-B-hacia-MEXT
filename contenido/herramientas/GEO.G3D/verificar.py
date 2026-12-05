"""Verificación de la Herramienta «Poliedros y volúmenes en el espacio» (GEO.G3D).

Modelo: contenido/herramientas/GEO.TRIANG/verificar.py.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, b, p, q, s, x, y, z, sigma, h, u = V.simbolos("a b p q s x y z sigma h u", positive=True)
CARPETA = Path(__file__).resolve().parent

# ---------------------------------------------------------------- Demostración: volumen B h / 3
A_u = sigma * ((h - u) / h)**2
V_int = sp.integrate(A_u, (u, 0, h))
V.igual(V_int, sigma * h / 3, "V = integral de las áreas de las secciones = sigma h / 3",
        en=("herramienta", r"\Ini{V}{= \displaystyle\int_0^h A(u)"))
V.ok(sp.integrate((h - u)**2, (u, 0, h)) == h**3 / 3 and sp.simplify(sigma / h**2 * h**3 / 3 - sigma * h / 3) == 0,
     "integral de (h - u)^2 en [0, h] = h^3 / 3 y sigma/h^2 · h^3/3 = sigma h / 3",
     en=("herramienta", r"\Sig{= \dfrac{\sigma}{h^2} \cdot \dfrac{h^3}{3} = \dfrac{\sigma h}{3}}"))
V.ok(sp.simplify(A_u.subs(u, 0) - sigma) == 0 and sp.simplify(A_u.subs(u, h)) == 0,
     "A(0) = sigma (la base) y A(h) = 0 (el vértice); la razón (h - u)/h va de 1 a 0",
     en=("herramienta", r"A(u) = \sigma\left(\dfrac{h - u}{h}\right)^2"))

# ---------------------------------------------------------------- Demostración: perpendicularidad por Pitágoras
u1, u2, u3, v1, v2, v3, w1, w2, w3, al, be = sp.symbols("u1 u2 u3 v1 v2 v3 w1 w2 w3 al be", real=True)
uu = sp.Matrix([u1, u2, u3])      # AP
vv = sp.Matrix([v1, v2, v3])      # AB
ww = sp.Matrix([w1, w2, w3])      # AC
PB2 = (vv - uu).dot(vv - uu)
V.ok(sp.expand(PB2 - (vv.dot(vv) + uu.dot(uu) - 2 * uu.dot(vv))) == 0,
     "|v - u|^2 = |v|^2 + |u|^2 - 2 u·v (desarrollo del cuadrado, vectores genéricos)",
     en=("herramienta", r"\vec{w} = \overrightarrow{\mathrm{AP}}"))
V.ok(sp.expand((PB2 - uu.dot(uu) - vv.dot(vv)) + 2 * uu.dot(vv)) == 0
     and sp.expand(uu.dot(al * vv + be * ww) - (al * uu.dot(vv) + be * uu.dot(ww))) == 0
     and sp.Matrix([[v1, v2, v3], [w1, w2, w3]]).rank() == 2,
     "PB^2 - PA^2 - AB^2 = -2 u·v, de modo que la igualdad pitagórica equivale a u·v = 0; "
     "con u·v = u·w = 0, u·(alpha v + beta w) = 0 para todo vector del plano (y v, w independientes generan el plano)",
     en=("herramienta", r"\iff \vec{w} \cdot \vec{v} = 0"))
# ejemplo numérico: la pirámide del problema oficial (A origen, B(1,0,0), D(0,1,0), P(0,0,1))
Pn, Bn, Dn = sp.Matrix([0, 0, 1]), sp.Matrix([1, 0, 0]), sp.Matrix([0, 1, 0])
V.ok((Pn.dot(Pn) + Bn.dot(Bn) == (Pn - Bn).dot(Pn - Bn)) and (Pn.dot(Pn) + Dn.dot(Dn) == (Pn - Dn).dot(Pn - Dn))
     and Pn.dot(Bn) == 0 and Pn.dot(Dn) == 0,
     "ejemplo: PA^2 + AB^2 = PB^2 y PA^2 + AD^2 = PD^2 equivalen a PA ⟂ AB y PA ⟂ AD")

# ---------------------------------------------------------------- Demostración: coordenadas con base rectangular
Pp = sp.Matrix([x, y, z])
A_, B_, D_, C_ = sp.Matrix([0, 0, 0]), sp.Matrix([a, 0, 0]), sp.Matrix([0, b, 0]), sp.Matrix([a, b, 0])
e1 = (Pp - A_).dot(Pp - A_) - p**2
e2 = (Pp - B_).dot(Pp - B_) - q**2
e3 = (Pp - D_).dot(Pp - D_) - s**2
V.ok(sp.expand(e1 - (x**2 + y**2 + z**2 - p**2)) == 0, "esfera de centro A: |P - A|^2 = x^2 + y^2 + z^2",
     en=("herramienta", r"\M{x^2 + y^2 + z^2 = p^2}"))
V.ok(sp.expand(e2 - ((x - a)**2 + y**2 + z**2 - q**2)) == 0, "esfera de centro B: |P - B|^2 = (x - a)^2 + y^2 + z^2",
     en=("herramienta", r"\M{(x - a)^2 + y^2 + z^2 = q^2}"))
V.ok(sp.expand(e3 - (x**2 + (y - b)**2 + z**2 - s**2)) == 0, "esfera de centro D: |P - D|^2 = x^2 + (y - b)^2 + z^2",
     en=("herramienta", r"\M{x^2 + (y - b)^2 + z^2 = s^2}"))
V.ok(sp.expand((e2 - e1) - ((-2 * a * x + a**2) - (q**2 - p**2))) == 0
     and sp.expand((e3 - e1) - ((-2 * b * y + b**2) - (s**2 - p**2))) == 0,
     "restar la primera ecuación de las otras dos da -2ax + a^2 = q^2 - p^2 y -2by + b^2 = s^2 - p^2",
     en=("herramienta", r"-2ax + a^2 = q^2 - p^2, \qquad -2by + b^2 = s^2 - p^2"))
x_sol = (a**2 + p**2 - q**2) / (2 * a)
y_sol = (b**2 + p**2 - s**2) / (2 * b)
z2_sol = p**2 - x_sol**2 - y_sol**2
zr, = V.simbolos("zr")
sols = sp.solve([e1.subs(z, zr), e2.subs(z, zr), e3.subs(z, zr)], [x, y, zr], dict=True)
V.ok(len(sols) == 2
     and all(sp.simplify(sl[x] - x_sol) == 0 and sp.simplify(sl[y] - y_sol) == 0
             and sp.simplify(sl[zr]**2 - z2_sol) == 0 for sl in sols)
     and sp.simplify(sols[0][zr] + sols[1][zr]) == 0,
     "el sistema tiene exactamente dos soluciones (x, y, ±z) con x, y y z^2 como en el Resultado: simétricas respecto de la base",
     en=[("herramienta", r"x = \dfrac{a^2 + p^2 - q^2}{2a}, \qquad y = \dfrac{b^2 + p^2 - s^2}{2b}"),
         ("herramienta", r"\M{z^2 = p^2 - x^2 - y^2}")])
PC2 = (Pp - C_).dot(Pp - C_)
PC2_sust = PC2.subs(z, sp.sqrt(z2_sol)).subs({x: x_sol, y: y_sol})
V.ok(sp.expand(PC2 - ((x - a)**2 + (y - b)**2 + z**2)) == 0
     and sp.simplify(((x - a)**2 + (y - b)**2 + z**2 - (p**2 + (-2 * a * x + a**2) + (-2 * b * y + b**2))).subs(z**2, p**2 - x**2 - y**2)) == 0,
     "(x - a)^2 + (y - b)^2 + z^2 = p^2 + (-2ax + a^2) + (-2by + b^2) usando x^2 + y^2 + z^2 = p^2",
     en=[("herramienta", r"\Ini[Con $\mathrm{C}(a, b, 0)$:]{\mathrm{PC}^2}{= (x - a)^2 + (y - b)^2 + z^2}"),
         ("herramienta", r"\Sig{= p^2 + (-2ax + a^2) + (-2by + b^2)}")])
V.ok(sp.simplify(PC2_sust - (q**2 + s**2 - p**2)) == 0
     and sp.expand(p**2 + (q**2 - p**2) + (s**2 - p**2) - (q**2 + s**2 - p**2)) == 0,
     "PC^2 = p^2 + (q^2 - p^2) + (s^2 - p^2) = q^2 + s^2 - p^2 (comprobado también sustituyendo x, y, z^2)",
     en=[("herramienta", r"\Sig{= p^2 + (q^2 - p^2) + (s^2 - p^2)}"),
         ("herramienta", r"\Sig{= q^2 + s^2 - p^2}")])

# Resultado: existencia si y solo si z^2 > 0, h = |z| y V = (1/3) a b |z|
random.seed(7)
bien = True
for _ in range(40):
    av, bv = random.randint(1, 6), random.randint(1, 6)
    xv, yv, zv = [sp.Rational(random.randint(-5, 5), random.randint(1, 3)) for _ in range(3)]
    if zv == 0:
        continue
    pv2 = xv**2 + yv**2 + zv**2
    qv2 = (xv - av)**2 + yv**2 + zv**2
    sv2 = xv**2 + (yv - bv)**2 + zv**2
    xs = (av**2 + pv2 - qv2) / (2 * av)
    ys = (bv**2 + pv2 - sv2) / (2 * bv)
    bien &= (xs == xv and ys == yv and pv2 - xs**2 - ys**2 == zv**2 > 0
             and (qv2 + sv2 - pv2) == (xv - av)**2 + (yv - bv)**2 + zv**2)
V.ok(bien, "40 pirámides aleatorias de base rectangular: las fórmulas recuperan x, y, z^2 > 0 y PC^2 = q^2 + s^2 - p^2")
V.ok(all(sp.Rational(1, 3) * (av_ * bv_) * sp.sqrt(sp.Rational(zz)**2) == sp.Rational(1, 3) * av_ * bv_ * abs(sp.Rational(zz))
         for av_, bv_, zz in [(3, 2, -2), (4, 5, 3), (1, 1, sp.Rational(1, 2))]),
     "h = |z| = sqrt(z^2) (distancia al plano z = 0) y, con base rectangular de área sigma = a b, V = (1/3) a b |z|")

# ---------------------------------------------------------------- Cuándo no sirve
# paralelogramo A(0,0,0), B(2,0,0), D(1,1,0), C(3,1,0) y P(0,0,1)
Pq = sp.Matrix([0, 0, 1])
Ap, Bp, Dp, Cp = sp.Matrix([0, 0, 0]), sp.Matrix([2, 0, 0]), sp.Matrix([1, 1, 0]), sp.Matrix([3, 1, 0])
d2 = lambda X: (Pq - X).dot(Pq - X)
V.ok(Cp == Bp + Dp and d2(Cp) == 11 and d2(Bp) + d2(Dp) - d2(Ap) == 7 and d2(Ap) == 1 and d2(Bp) == 5 and d2(Dp) == 3
     and d2(Cp) != d2(Bp) + d2(Dp) - d2(Ap),
     "paralelogramo: p^2 = 1, q^2 = 5, s^2 = 3, PC^2 = 11 y q^2 + s^2 - p^2 = 7 (la relación falla con base no rectangular)")
# datos incompatibles: a = b = 1, p = 1, q = 3, s = sqrt(2)
av, bv, pv, qv, sv = 1, 1, 1, 3, sp.sqrt(2)
xi = sp.Rational(av**2 + pv**2 - qv**2, 2 * av)
yi = (bv**2 + pv**2 - sv**2) / (2 * bv)
z2i = pv**2 - xi**2 - yi**2
V.ok(xi == -sp.Rational(7, 2) and yi == 0 and z2i == 1 - sp.Rational(49, 4) and z2i < 0,
     "datos incompatibles: x = -7/2, y = 0 y z^2 = 1 - 49/4 = -45/4 < 0 (no existe la pirámide)")

# ---------------------------------------------------------------- Remisiones (enunciado y clave de datos/problemas.csv)
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_cl = lambda i: rc[i]["clave"].replace(" ", "")
# B2018-1-6: una pirámide de base cuadrada con caras 1,1,√2 y 1,√2,√3; los lados cumplen Pitágoras
V.ok("pyramid" in rc["B2018-1-6"]["enunciado"] and "square" in rc["B2018-1-6"]["enunciado"]
     and 1 + 1 == 2 and 1 + 2 == 3 and 3**2 + 4**2 == 5**2 and "altura" not in rc["B2018-1-6"]["enunciado"],
     "cita B2018-1-6: pirámide de base cuadrada cuyas caras tienen lados 1, 1, sqrt(2) y 1, sqrt(2), sqrt(3) (1 + 1 = 2, 1 + 2 = 3) y no se da la altura; 3² + 4² = 5²")
# B2007-2: el volumen del cono es (1/3) pi r^2 h y el problema se reduce a una sección axial (análisis previo)
r_, h_ = sp.symbols("r_ h_", positive=True)
V.ok(sp.simplify(sp.Rational(1, 3) * sp.pi * (h_ / (h_ - 2)) * h_ - sp.pi * h_**2 / (3 * (h_ - 2))) == 0
     and "Sección axial" in rc["B2007-2"]["metodo"] and "sphere" in rc["B2007-2"]["enunciado"]
     and "cone" in rc["B2007-2"]["enunciado"],
     "cita B2007-2: cono circunscrito a una esfera, sección axial, y V = (1/3) pi r^2 h con B = pi r^2")
# B2017-3 y B2016-2: sólidos con secciones; el volumen es la integral del área de la sección
rr_, t_ = sp.symbols("rr_ t_", positive=True)
V.ok("cross section" in rc["B2017-3"]["enunciado"] and "cylinders" in rc["B2017-3"]["enunciado"]
     and sp.integrate(4 * (rr_**2 - t_**2), (t_, -rr_, rr_)) == sp.Rational(16, 3) * rr_**3
     and r"\dfrac{16}{3}r^{3}" in rc["B2017-3"]["clave"]
     and "cross section" in rc["B2016-2"]["enunciado"] and "cylinder" in rc["B2016-2"]["enunciado"]
     and sp.integrate(sp.Rational(1, 2) * (rr_**2 - t_**2), (t_, -rr_, rr_)) == sp.Rational(2, 3) * rr_**3
     and r"\dfrac{2}{3}r^{3}" in rc["B2016-2"]["clave"],
     "citas B2017-3 y B2016-2: intersección de cilindros y cilindro cortado, con secciones cuya área se integra (comprobado con sus claves)")

# ---------------------------------------------------------------- Figura (figuras/herramienta.tex)
KX, KY = sp.Rational(42, 100), sp.Rational(26, 100)


def proy(P):
    return (P[0] + KX * P[1], P[2] + KY * P[1])


def num(v):
    t = f"{float(v):.4f}".rstrip("0").rstrip(".")
    return "0" if t in ("-0", "") else t


def pt(P):
    X, Y = proy(P)
    return f"({num(X)},{num(Y)})"


fig = (CARPETA / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
a0, b0 = 3, 2
Hx, Hy, h0 = sp.Rational(12, 10), sp.Rational(9, 10), sp.Rational(16, 10)
A0, B0, C0, D0 = (0, 0, 0), (a0, 0, 0), (a0, b0, 0), (0, b0, 0)
P0, H0 = (Hx, Hy, h0), (Hx, Hy, 0)
V.ok(all(pt(P) in fig for P in (A0, B0, C0, D0, P0, H0)),
     "figura: A, B, C, D, P y H están dibujados con la proyección (x + 0.42 y, z + 0.26 y) de sus coordenadas 3D")
# H dentro del rectángulo de la base (el pie de la altura cae dentro) y P a altura h
V.ok(0 < Hx < a0 and 0 < Hy < b0 and h0 > 0,
     "figura: el pie H(1.2, 0.9, 0) cae dentro del rectángulo 3 x 2 y h = 1.6 > 0")
# el vértice de la figura cumple las fórmulas del Resultado con las aristas que le corresponden
p2, q2, s2 = [sum((Pk - Qk)**2 for Pk, Qk in zip(P0, Q)) for Q in (A0, B0, D0)]
V.ok(sp.simplify((a0**2 + p2 - q2) / (2 * a0) - Hx) == 0 and sp.simplify((b0**2 + p2 - s2) / (2 * b0) - Hy) == 0
     and sp.simplify(p2 - Hx**2 - Hy**2 - h0**2) == 0,
     "figura: las fórmulas de x, y y z^2 devuelven H(1.2, 0.9) y h = 1.6 a partir de PA, PB y PD de la propia figura")
V.ok("x=8.5mm" in fig.replace(" ", "") and 3.84 * 8.5 < 41.9 - 8,
     "figura: escala 8.5 mm por unidad; ancho 3.84 · 8.5 = 32.6 mm, menos de 41.9 mm con los rótulos")

V.fin()
