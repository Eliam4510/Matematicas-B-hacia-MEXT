"""Verificación de la Herramienta «Rectas concurrentes y haces de rectas» (GEO.CONC).

V.fin() comprueba solo lo que la máquina entiende; aquí se cubren con SymPy los renglones de la
demostración (Cramer, determinante, haz, parámetro), los ejemplos de «Cuándo no sirve», la figura
y las citas a otros oficiales (contra su enunciado y su clave).
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, k, lam, mu = V.simbolos("x y k lam mu")
a1, b1, c1, a2, b2, c2, a3, b3, c3 = V.simbolos("a1 b1 c1 a2 b2 c2 a3 b3 c3")
L = lambda a, b, c: a * x + b * y + c  # noqa: E731
L1, L2, L3 = L(a1, b1, c1), L(a2, b2, c2), L(a3, b3, c3)
delta = a1 * b2 - a2 * b1
M = sp.Matrix([[a1, b1, c1], [a2, b2, c2], [a3, b3, c3]])
det = M.det()

# ---------------------------------------------------------------------------------------------
# Demostración
# ---------------------------------------------------------------------------------------------
xP = (b1 * c2 - b2 * c1) / delta
yP = (a2 * c1 - a1 * c2) / delta
V.ok(sp.simplify(L1.subs({x: xP, y: yP})) == 0 and sp.simplify(L2.subs({x: xP, y: yP})) == 0,
     "Cramer: (xP, yP) anula L1 y L2 cuando δ ≠ 0",
     en=("herramienta", r"x_{\mathrm{P}} = \dfrac{b_1 c_2 - b_2 c_1}{\delta}"))
V.ok(sp.simplify(delta * L3.subs({x: xP, y: yP})
               - (a3 * (b1 * c2 - b2 * c1) + b3 * (a2 * c1 - a1 * c2) + c3 * (a1 * b2 - a2 * b1))) == 0,
     "δ·L3(P) = a3(b1c2 − b2c1) + b3(a2c1 − a1c2) + c3(a1b2 − a2b1)",
     en=("herramienta", r"a_3 (b_1 c_2 - b_2 c_1) + b_3 (a_2 c_1 - a_1 c_2)"))
V.ok(sp.expand(det - (a3 * (b1 * c2 - b2 * c1) + b3 * (a2 * c1 - a1 * c2) + c3 * (a1 * b2 - a2 * b1))) == 0,
     "el determinante, desarrollado por la tercera fila, es ese mismo polinomio; con δ ≠ 0, L3(P) = 0 ⇔ det = 0",
     en=("herramienta", r"desarrollo por la tercera fila"))
# haz: λL1 + μL2 se anula en P y sus coeficientes no se anulan a la vez (determinante del sistema homogéneo = δ)
coef = sp.Matrix([[a1, a2], [b1, b2]])
V.ok(sp.simplify((lam * L1 + mu * L2).subs({x: xP, y: yP})) == 0 and sp.expand(coef.det() - delta) == 0
     and sp.solve([lam * a1 + mu * a2, lam * b1 + mu * b2], [lam, mu], dict=True) == [{lam: 0, mu: 0}],
     "haz: λL1 + μL2 se anula en P; el sistema λa1 + μa2 = 0, λb1 + μb2 = 0 de determinante δ ≠ 0 solo tiene la solución nula",
     en=("herramienta", r"se anula en $\mathrm{P}$, y sus coeficientes"))
# recíproco: λ, μ de las dos primeras columnas; la tercera da λc1 + μc2 − c3 = −det/δ
lam_s = (a3 * b2 - a2 * b3) / delta
mu_s = (a1 * b3 - a3 * b1) / delta
V.ok(sp.simplify(lam_s * a1 + mu_s * a2 - a3) == 0 and sp.simplify(lam_s * b1 + mu_s * b2 - b3) == 0,
     "recíproco del haz: λ = (a3b2 − a2b3)/δ y μ = (a1b3 − a3b1)/δ resuelven las dos primeras columnas",
     en=("herramienta", r"\lambda = \dfrac{a_3 b_2 - a_2 b_3}{\delta}"))
V.ok(sp.simplify(lam_s * c1 + mu_s * c2 - c3 + det / delta) == 0,
     "recíproco del haz: la tercera columna da λc1 + μc2 − c3 = −det/δ, nulo si det = 0",
     en=("herramienta", r"\lambda c_1 + \mu c_2 - c_3 = -\dfrac{\det}{\delta} = 0"))
# parámetro: k = 0 da L2 = 0, k = 1 da L1 + L2 = 0; recíproco
F = k * L1 + L2
V.ok(sp.expand(F.subs(k, 0) - L2) == 0 and sp.expand(F.subs(k, 1) - (L1 + L2)) == 0
     and sp.expand(F.subs(k, 1) - F.subs(k, 0) - L1) == 0
     and sp.Poly(F, k).degree() == 1,
     "parámetro: k = 0 da L2, k = 1 da L1 + L2 (de donde L1 = 0); F es de primer grado en k",
     en=("herramienta", r"Con $k = 0$ queda $L_2 = 0$"))

# Resultado: la familia kL1 + L2 contiene toda recta por P excepto L1 = 0 (δ ≠ 0)
# una recta por P es λL1 + μL2; con μ ≠ 0 se reescribe como (λ/μ)L1 + L2, y con μ = 0 es L1
V.ok(sp.simplify(lam * L1 + mu * L2 - mu * ((lam / mu) * L1 + L2)) == 0
     and sp.expand((k * L1 + L2) - (k * a1 + a2) * x - (k * b1 + b2) * y - (k * c1 + c2)) == 0
     and sp.simplify((k * a1 + a2) * b1 - (k * b1 + b2) * a1 + delta) == 0,
     "resultado: kL1 + L2 no es proporcional a L1 (su 'determinante' con L1 es −δ ≠ 0): L1 = 0 no está en la familia")

# ---------------------------------------------------------------------------------------------
# Cuándo no sirve: ejemplos VERDADEROS
# ---------------------------------------------------------------------------------------------
par = sp.Matrix([[1, 1, -1], [1, 1, -2], [1, 1, -3]])
V.ok(par.det() == 0 and sp.solve([x + y - 1, x + y - 2], [x, y], dict=True) == []
     and sp.solve([x + y - 1, x + y - 3], [x, y], dict=True) == [],
     "no sirve: x + y = 1, 2, 3 tienen determinante nulo y ningún punto común (paralelas distintas)")
Fpar = k * (x + 2 * y - 1) + (2 * x + 4 * y - 3)
cond = sp.Poly(sp.expand(Fpar), k).all_coeffs()      # [x + 2y − 1, 2x + 4y − 3]
V.ok(len(cond) == 2 and sp.solve(cond, [x, y], dict=True) == []
     and sp.Matrix([[1, 2], [2, 4]]).det() == 0,
     "no sirve: k(x + 2y − 1) + (2x + 4y − 3) = 0 exige x + 2y = 1 y x + 2y = 3/2: incompatible (δ = 0)")
# potencias mayores: más condiciones que incógnitas
G = (x - 1) * k**2 + (y - 2) * k + (x + y - 4)
cg = sp.Poly(sp.expand(G), k).all_coeffs()
V.ok(len(cg) == 3 and sp.solve(cg, [x, y], dict=True) == [],
     "no sirve: con k² hay tres condiciones sobre (x, y); (x − 1)k² + (y − 2)k + (x + y − 4) = 0 no tiene punto fijo")

# ---------------------------------------------------------------------------------------------
# Cuándo sirve
# ---------------------------------------------------------------------------------------------
# 3.º: recta por la intersección de L1 = 0 y L2 = 0 y por Q, sin hallar P (ejemplo numérico y caso general)
N1, N2 = x + 2 * y - 4, 2 * x - y - 3          # P = (2, 1)
Pn = sp.solve([N1, N2], [x, y])
Q = {x: 0, y: 5}
rec = sp.expand(N1 - N1.subs(Q) / N2.subs(Q) * N2)
V.ok(Pn == {x: 2, y: 1} and rec.subs(Pn) == 0 and rec.subs(Q) == 0 and rec != 0
     and sp.Poly(rec, x, y).degree() == 1,
     "cuándo sirve (3.º): L1 + λL2, con λ = −L1(Q)/L2(Q), es una recta que pasa por P(2, 1) y por Q(0, 5) (ejemplo x + 2y − 4, 2x − y − 3)")
Qx, Qy = V.simbolos("Qx Qy")
lamQ = -L1.subs({x: Qx, y: Qy}) / L2.subs({x: Qx, y: Qy})
V.ok(sp.simplify((L1 + lamQ * L2).subs({x: Qx, y: Qy})) == 0 and sp.simplify((L1 + lamQ * L2).subs({x: xP, y: yP})) == 0,
     "cuándo sirve (3.º): λ = −L1(Q)/L2(Q) anula L1 + λL2 en Q, y en P por ser L1(P) = L2(P) = 0")

# citas contra su enunciado
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("(2k+1)x - (k-2)y + 3k - 1 = 0" in filas["B2013-1-2"]["enunciado"] and "for every" in filas["B2013-1-2"]["enunciado"],
     "cita B2013-1-2: ecuación con parámetro k «para todo k»")
V.ok("meet at one point" in filas["B2013-1-3"]["enunciado"] and "ax - y + 3 = 0" in filas["B2013-1-3"]["enunciado"],
     "cita B2013-1-3: tres rectas «se cortan en un punto», la tercera con coeficiente desconocido a")
V.ok("y = m(x - 5) + 3" in filas["B2019-1-4"]["enunciado"],
     "cita B2019-1-4: la recta y = m(x − 5) + 3 es un haz de centro (5, 3) con la pendiente como parámetro")
tt, = V.simbolos("tt")
V.ok(sp.simplify((tt * (x + 1) - y).subs({x: -1, y: 0})) == 0 and sp.simplify((tt * (x + 1) - y).subs({x: 0, y: tt})) == 0
     and "(-1, 0)" in filas["B2017-1-4"]["enunciado"] and "(0, t)" in filas["B2017-1-4"]["enunciado"],
     "cita B2017-1-4: y = t(x + 1) pasa por (−1, 0) y (0, t): haz de centro (−1, 0) con la pendiente t como parámetro")

# forma punto-pendiente: y = m(x − x0) + y0 es una función de x, nunca la vertical x = x0
m_, x0_, y0_ = V.simbolos("m_ x0_ y0_")
V.ok(sp.simplify(sp.solve(sp.Eq(m_ * (x - x0_) + y0_ - y, 0), y)[0] - (m_ * (x - x0_) + y0_)) == 0
     and sp.simplify(sp.diff(m_ * (x - x0_) + y0_, x) - m_) == 0,
     "punto-pendiente: y = m(x − x0) + y0 despeja y para todo m (función de x): la vertical x = x0 no es de la forma")

# ---------------------------------------------------------------------------------------------
# Figura genérica: P(1, 2); L1: 2x − y = 0; L2: x + 2y − 5 = 0; L3: x − 4y + 7 = 0; haz: 2x + y − 4 = 0
# ---------------------------------------------------------------------------------------------
f1, f2, f3, fh = 2 * x - y, x + 2 * y - 5, x - 4 * y + 7, 2 * x + y - 4
Pf = sp.solve([f1, f2], [x, y])
V.ok(Pf == {x: 1, y: 2} and f3.subs(Pf) == 0 and fh.subs(Pf) == 0 and 2 * 2 - (-1) * 1 == 5
     and sp.Matrix([[2, -1, 0], [1, 2, -5], [1, -4, 7]]).det() == 0
     and sp.Matrix([[2, -1, 0], [1, 2, -5], [2, 1, -4]]).det() == 0,
     "figura: L1 y L2 se cortan en P(1, 2) (δ = 5); L3 y la recta discontinua pasan por P (determinantes nulos)")
# la recta discontinua es del haz: 5(2x + y − 4) = 3(2x − y) + 4(x + 2y − 5)
V.ok(sp.expand(5 * fh - (3 * f1 + 4 * f2)) == 0,
     "figura: la recta discontinua 2x + y − 4 = 0 es del haz: 5(2x + y − 4) = 3L1 + 4L2")
# curvas dibujadas (y = …, dominio) de figuras/herramienta.tex
dib = [(2 * x, -0.65, 2.3), ((5 - x) / 2, -0.9, 3.3), ((x + 7) / 4, -0.9, 3.3), (4 - 2 * x, -0.35, 2.6)]
V.ok([sp.simplify(sp.solve(f, y)[0] - e) for f, (e, _, _) in zip((f1, f2, f3, fh), dib)] == [0, 0, 0, 0],
     "figura: las cuatro rectas dibujadas son y = 2x, (5 − x)/2, (x + 7)/4 y 4 − 2x, es decir L1, L2, L3 y la del haz")
xmin, xmax, ymin, ymax = -1.1, 3.6, -1.5, 4.9
V.ok(all(xmin <= a_ <= xmax and ymin <= float(e.subs(x, a_)) <= ymax for e, a, b in dib for a_ in (a, b))
     and all(sp.simplify(e.subs(x, 1) - 2) == 0 for e, _, _ in dib),
     "figura: las cuatro rectas pasan por P(1, 2) y sus extremos caen dentro de la ventana [-1.1, 3.6] × [-1.5, 4.9]")
# rótulos: L1 en el extremo superior, L2 y L3 en los extremos derechos
V.ok(all(abs(float(dib[i_][0].subs(x, px)) - py) < 1e-9 for i_, px, py in ((0, 2.3, 4.6), (1, 3.3, 0.85), (2, 3.3, 2.575))),
     "figura: los rótulos L1, L2 y L3 están en los extremos de sus rectas (2.3, 4.6), (3.3, 0.85) y (3.3, 2.575)")

# El miembro degenerado del haz de rectas paralelas es una constante no nula.
xx_haz, yy_haz = sp.symbols("xx_haz yy_haz")
V.ok(sp.expand(-2 * (xx_haz + 2*yy_haz - 1) + (2*xx_haz + 4*yy_haz - 3)) == -1,
     "en k=-2 se anulan los coeficientes de x e y y la constante vale −1")

V.fin()
