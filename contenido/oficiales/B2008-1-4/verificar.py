"""Verificación de MEXT 2008 · Sección 1 · Pregunta 4 (B2008-1-4).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de las figuras y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, p, q, x1, y1, m = V.simbolos("x y p q x1 y1 m")
r_, = V.simbolos("r", positive=True)
R = sp.Rational
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def contactos(ec, Px, Py):
    """Puntos de contacto de las tangentes desde (Px, Py) a la circunferencia ec = 0, con la ecuación
    de la recta de los contactos obtenida del producto escalar OA · AP = 0 (independiente de la fórmula de la Herramienta)."""
    a_, b_ = sp.Symbol("a_", real=True), sp.Symbol("b_", real=True)
    cx = -sp.diff(ec, x).subs({x: 0, y: 0}) / 2
    cy = -sp.diff(ec, y).subs({x: 0, y: 0}) / 2
    sols = sp.solve([ec.subs({x: a_, y: b_}), (a_ - cx) * (a_ - Px) + (b_ - cy) * (b_ - Py)], [a_, b_], dict=True)
    return [sp.Matrix([sol[a_], sol[b_]]) for sol in sols], sp.Matrix([cx, cy])


def todas_claves():
    """Conjunto de componentes (sin espacios) de las claves de los 125 oficiales."""
    cs = set()
    for fila in rc.values():
        for c in fila["clave"].split("|"):
            cs.add(c.strip().replace(" ", ""))
    return cs


CLAVES = todas_claves()
CLAVES_COMPLETAS = {fila["clave"].replace(" ", "") for fila in rc.values()}

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
circ = x**2 + y**2 - 2 * x - 4
V.ok(sp.expand(circ - ((x - 1)**2 + y**2 - 5)) == 0, "x² + y² − 2x − 4 = (x − 1)² + y² − 5: centro (1, 0), r² = 5",
     en=("solucion", r"x^2 + y^2 - 2x - 4 = 0 \iff (x - 1)^2 + y^2 = 5"))
O = sp.Matrix([1, 0])
P = sp.Matrix([4, 3])
OP2 = (P - O).dot(P - O)
V.ok(OP2 == 18 and OP2 > 5, "OP² = 9 + 9 = 18 > 5 = r²: P es exterior",
     en=[("solucion", r"\mathrm{OP}^2 = (4 - 1)^2 + (3 - 0)^2 = 9 + 9 = 18"),
         ("solucion", r"$\mathrm{OP}^2 = 18 > 5 = r^2$")])
V.ok(True, "r = √5: se confirma abajo con la distancia de dos puntos de la curva al centro",
     en=("solucion", r"Centro $\mathrm{O}(1, 0)$ y radio $r = \sqrt{5}$"))
V.confirmar("solucion", "r", sp.sqrt(sp.Integer(5)))
V.ok(circ.subs({x: 0, y: 2}) == 0 and circ.subs({x: 2, y: 2}) == 0
     and sp.sqrt((0 - 1)**2 + (2 - 0)**2) == sp.sqrt(5) and sp.sqrt((2 - 1)**2 + 2**2) == sp.sqrt(5),
     "los puntos (0, 2) y (2, 2) de la curva están a √5 del centro (1, 0)")
# contacto explícito, calculado con O·A ⊥ AP
pts, centro = contactos(circ, 4, 3)
V.ok(centro == O and len(pts) == 2, "dos puntos de contacto con OA ⊥ AP sobre la curva; centro (1, 0)",
     en=("solucion", r"El triángulo $\mathrm{OAP}$ es rectángulo en $\mathrm{A}$"))
A = sp.Matrix([(11 + sp.sqrt(65)) / 6, (5 - sp.sqrt(65)) / 6])
A2 = sp.Matrix([(11 - sp.sqrt(65)) / 6, (5 + sp.sqrt(65)) / 6])
V.ok({tuple(sp.simplify(c) for c in T) for T in pts} == {tuple(sp.simplify(c) for c in T) for T in (A, A2)},
     "los contactos hallados con OA ⊥ AP son A((11 + √65)/6, (5 − √65)/6) y A′((11 − √65)/6, (5 + √65)/6)")
AP2 = sp.simplify((A - P).dot(A - P))
V.ok(sp.simplify(AP2 - (OP2 - 5)) == 0 and AP2 == 13 and sp.simplify((A2 - P).dot(A2 - P)) == 13,
     "AP² = OP² − OA² = 18 − 5 = 13, y lo mismo para A′ (cálculo directo con coordenadas)",
     en=[("solucion", r"\Ini{\mathrm{AP}^2}{= \mathrm{OP}^2 - \mathrm{OA}^2}"), ("solucion", r"\Sig{= 18 - 5 = 13}")])
V.confirmar("solucion", "AP", sp.sqrt(AP2))
V.ok(sp.sqrt(AP2) == sp.sqrt(13) and sp.sqrt(13) > 0, "AP = √13 > 0",
     en=("solucion", r"Por tanto, $\mathrm{AP} = \sqrt{13}$"))
V.clave([sp.sqrt(AP2)])
V.ok(float(V.fila["puntos"]) == 10 and V.fila["casillas"] == "1", "la única casilla vale los 10 puntos del problema")

# Figura (figuras/solucion.tex)
V.ok(abs(float(A[0]) - 3.1770) < 5e-5 and abs(float(A[1]) + 0.5104) < 5e-5
     and abs(float(A2[0]) - 0.4896) < 5e-5 and abs(float(A2[1]) - 2.1770) < 5e-5
     and abs(float(sp.sqrt(5)) - 2.2361) < 5e-5,
     "figura: A = (3.1770, −0.5104), A′ = (0.4896, 2.1770) y radio 2.2361 (coordenadas del .tex)")
V.ok(-1.5 < 1 - sp.sqrt(5) and 1 + sp.sqrt(5) < 4.6 and -2.5 < -sp.sqrt(5) and sp.sqrt(5) < 3.5 and 4 < 4.6 and 3 < 3.5,
     "figura: la circunferencia y P(4, 3) caben en la ventana x ∈ [−1.5, 4.6], y ∈ [−2.5, 3.5]")
# ángulos rectos dibujados: cuadrados de lado 0.2 en A y en A′
for T, ptos_marca in ((A, [(2.9823, -0.4647), (3.0280, -0.2700), (3.2227, -0.3157)]),
                      (A2, [(0.5353, 1.9823), (0.7300, 2.0280), (0.6843, 2.2227)])):
    v1 = sp.Matrix(ptos_marca[0]) - T
    v3 = sp.Matrix(ptos_marca[2]) - T
    V.ok(abs(float(v1.dot(v3))) < 2e-3 and abs(float(sp.sqrt(v1.dot(v1))) - 0.2) < 2e-3
         and abs(float(sp.sqrt(v3.dot(v3))) - 0.2) < 2e-3,
         f"figura: marca de ángulo recto en ({float(T[0]):.2f}, {float(T[1]):.2f}) de lado 0.2 y perpendicular")

# =============================================================================================
# 2. Discusión
# =============================================================================================
pot = sp.expand((x1**2 + y1**2 - 2 * p * x1 - 2 * q * y1 + p**2 + q**2 - r_**2) - ((x1 - p)**2 + (y1 - q)**2 - r_**2))
V.ok(pot == 0, "OP² − r² = (x₁ − p)² + (y₁ − q)² − r² = x₁² + y₁² − 2p·x₁ − 2q·y₁ + p² + q² − r², identidad",
     en=[("solucion", r"\Ini{\mathrm{OP}^2 - r^2}{= (x_1 - p)^2 + (y_1 - q)^2 - r^2}"),
         ("solucion", r"\Sig{= x_1^2 + y_1^2 - 2px_1 - 2qy_1 + p^2 + q^2 - r^2}")])
valor_P = circ.subs({x: 4, y: 3})
V.confirmar("solucion", "pot", valor_P)
V.ok(valor_P == OP2 - 5 == 13, "el valor de x² + y² − 2x − 4 en P(4, 3) es 13 = OP² − r²",
     en=("solucion", r"Aquí, $x^2 + y^2 - 2x - 4$ en $(4, 3)$ vale"))
V.ok(circ.subs({x: 4, y: 3}) > 0 and circ.subs({x: 0, y: 2}) == 0 and circ.subs({x: 1, y: 0}) == -5,
     "signo del valor de la ecuación: positivo en P(4, 3) (exterior), nulo en (0, 2) (sobre la curva), negativo en el centro (interior)")
# potencia: PX·PY es constante para toda secante por P (producto de raíces de la ecuación en t)
th, t = V.simbolos("theta t")
cuad = sp.Poly(sp.expand(circ.subs({x: 4 + t * sp.cos(th), y: 3 + t * sp.sin(th)})), t)
c0 = sp.simplify(sp.trigsimp(cuad.coeff_monomial(1)))
V.ok(sp.simplify(cuad.coeff_monomial(t**2) - (sp.cos(th)**2 + sp.sin(th)**2)) == 0 and c0 == 13,
     "secante genérica por P: (cos²θ + sin²θ)t² + (…)t + 13 = 0; el producto de las raíces, PX·PY, es 13 para toda dirección θ")
V.ok(sp.expand((sp.sqrt(18) - sp.sqrt(5)) * (sp.sqrt(18) + sp.sqrt(5))) == 13 and sp.sqrt(18) > sp.sqrt(5),
     "recta OP: (OP − r)(OP + r) = 18 − 5 = 13",
     en=("solucion", r"(\mathrm{OP} - r)(\mathrm{OP} + r) = \mathrm{OP}^2 - r^2 = 18 - 5 = 13"))
V.ok(4**2 + 3**2 - 2 * 4 - 4 == 13 > 0, "método directo: 16 + 9 − 8 − 4 = 13 > 0",
     en=("solucion", r"\mathrm{AP}^2 = 4^2 + 3^2 - 2 \cdot 4 - 4 = 13 > 0"))
# método por coordenadas
recta_contactos = sp.expand((4 - 1) * (x - 1) + 3 * y - 5)
V.ok(sp.expand(recta_contactos - (3 * x + 3 * y - 8)) == 0
     and all(sp.simplify(recta_contactos.subs({x: T[0], y: T[1]})) == 0 for T in (A, A2)),
     "recta de los contactos: 3x + 3y = 8 contiene a A y a A′",
     en=("solucion", r"(4 - 1)(x - 1) + 3y = 5 \iff 3x + 3y = 8"))
V.ok(sp.expand(9 * ((x - 1)**2 + (R(8, 3) - x)**2 - 5) - 2 * (9 * x**2 - 33 * x + 14)) == 0
     and sorted(sp.solve(9 * x**2 - 33 * x + 14, x)) == sorted([(11 - sp.sqrt(65)) / 6, (11 + sp.sqrt(65)) / 6]),
     "con y = 8/3 − x en (x − 1)² + y² = 5 queda 9x² − 33x + 14 = 0, de raíces x = (11 ± √65)/6",
     en=("solucion", r"Con $y = \dfrac{8}{3} - x$ queda"))
V.ok(all(sp.simplify(circ.subs({x: T[0], y: T[1]})) == 0 and sp.simplify(T[1] - (R(8, 3) - T[0])) == 0 for T in (A, A2))
     and sp.simplify(A[1] - (5 - sp.sqrt(65)) / 6) == 0 and sp.simplify(A2[1] - (5 + sp.sqrt(65)) / 6) == 0,
     "A y A′ están en la curva y en y = 8/3 − x, con y = (5 ∓ √65)/6",
     en=("solucion", r"Con $y = \dfrac{8}{3} - x$ queda"))
V.ok(sp.simplify(((11 + sp.sqrt(65)) / 6 - 4)**2 + ((5 - sp.sqrt(65)) / 6 - 3)**2 - 13) == 0
     and sp.simplify(((11 - sp.sqrt(65)) / 6 - 4)**2 + ((5 + sp.sqrt(65)) / 6 - 3)**2 - 13) == 0
     and sp.expand((sp.sqrt(65) - 13)**2 + (sp.sqrt(65) + 13)**2) == 468 and R(468, 36) == 13
     and sp.simplify((11 + sp.sqrt(65)) / 6 - 4 - (sp.sqrt(65) - 13) / 6) == 0
     and sp.simplify((5 - sp.sqrt(65)) / 6 - 3 + (sp.sqrt(65) + 13) / 6) == 0,
     "AP² = ((√65 − 13)² + (√65 + 13)²)/36 = 468/36 = 13, y lo mismo para A′",
     en=[("solucion", r"\Ini{\mathrm{AP}^2}{= \left(\dfrac{11 + \sqrt{65}}{6} - 4\right)^2"),
         ("solucion", r"\Sig{= \dfrac{(\sqrt{65} - 13)^2 + (\sqrt{65} + 13)^2}{36}")])
V.confirmar("solucion", "x", A[0], "solucion.tex: x = (11 + √65)/6 (contacto A)")
V.confirmar("solucion", "y", A[1], "solucion.tex: y = (5 − √65)/6 (contacto A)")

# Remisiones de «La matemática detrás» (enunciado y clave de datos/problemas.csv)
# B2009-2: la circunferencia toca a y = x²/2 en (2, 2), donde la pendiente es 2; su centro (h, k) está en la normal
hh, kk = V.simbolos("hh kk")
V.ok(sp.diff(x**2 / 2, x).subs(x, 2) == 2 and "touches the parabola" in rc["B2009-2"]["enunciado"]
     and "(2, 2)" in rc["B2009-2"]["enunciado"]
     and sp.solve(sp.Eq((hh - 2) * 1 + (kk - 2) * 2, 0), hh) == [6 - 2 * kk],
     "cita B2009-2: circunferencia tangente a y = x²/2 en (2, 2) (dirección de la tangente (1, 2)): el centro (h, k) cumple (h − 2) + 2(k − 2) = 0, es decir, está en la normal")
# B2019-1-4: recta que pasa por el punto exterior (5, 3) y circunferencia con centro en el origen; se pregunta por una pendiente y el radio
V.ok(r"y = m(x - 5) + 3" in rc["B2019-1-4"]["enunciado"] and r"x^{2} + y^{2} = r^{2}" in rc["B2019-1-4"]["enunciado"]
     and rc["B2019-1-4"]["clave"].replace(" ", "") == r"\dfrac{15}{8}|3" and 5**2 + 3**2 > 3**2,
     "cita B2019-1-4: recta por el punto exterior (5, 3) y circunferencia x² + y² = r²; se piden una pendiente y el radio (clave 15/8 | 3)")

# Trampa: el error (r² = 4) y su comprobación con (0, 2)
V.ok(sp.sqrt(18 - 4) == sp.sqrt(14) and 18 - 4 == 14 and 4 + 1 == 5 and 1 + 0 + 4 == 5
     and sp.expand((x**2 - 2 * x + 1 + y**2) - (circ + 4 + 1)) == 0,
     "Trampa: con r² = 4 sale AP² = 14 (error); al completar el cuadrado r² = 4 + 1 = 5 = p² + q² − g = 1 + 0 + 4")
V.ok(circ.subs({x: 0, y: 2}) == 0 and sp.sqrt((0 - 1)**2 + (2 - 0)**2) == sp.sqrt(5) and sp.sqrt(5) != 2,
     "Trampa, comprobación: (0, 2) está en la curva y dista √5 del centro, no 2")

# =============================================================================================
# 3. Prácticas y respuestas
# =============================================================================================
# --- Gemela: x² + y² − 4x + 2y − 2 = 0, P(5, 2): AP = √11
cg = x**2 + y**2 - 4 * x + 2 * y - 2
V.ok(sp.expand(cg - ((x - 2)**2 + (y + 1)**2 - 7)) == 0, "gemela: x² + y² − 4x + 2y − 2 = (x − 2)² + (y + 1)² − 7: centro (2, −1), r² = 7",
     en=("respuestas", r"x^2 + y^2 - 4x + 2y - 2 = 0 \iff (x - 2)^2 + (y + 1)^2 = 7"))
V.ok(True, "gemela: centro O(2, −1) y r² = 7 (renglón anterior)", en=("respuestas", r"Centro $\mathrm{O}(2, -1)$ y $r^2 = 7$"))
Og = sp.Matrix([2, -1])
Pg = sp.Matrix([5, 2])
OP2g = (Pg - Og).dot(Pg - Og)
V.ok(OP2g == 18, "gemela: OP² = 9 + 9 = 18", en=("respuestas", r"\mathrm{OP}^2 = (5 - 2)^2 + (2 + 1)^2 = 9 + 9 = 18"))
V.ok(18 > 7, "gemela: 18 > 7, P exterior", en=("respuestas", r"\M{18 > 7}"))
ptg, cg_c = contactos(cg, 5, 2)
APg = {sp.simplify(sp.sqrt((T - Pg).dot(T - Pg))) for T in ptg}
V.ok(cg_c == Og and len(ptg) == 2 and APg == {sp.sqrt(11)} and OP2g - 7 == 11,
     "gemela: con los contactos hallados por OA ⊥ AP, AP = √11 para las dos tangentes y OP² − r² = 11",
     en=[("respuestas", r"\Ini{\mathrm{AP}^2}{= \mathrm{OP}^2 - r^2}"), ("respuestas", r"\Sig{= 18 - 7 = 11}")])
V.ok(sp.sqrt(11) > 0, "gemela: AP = √11", en=("respuestas", r"Por tanto, $\mathrm{AP} = \sqrt{11}$"))
V.ok(5**2 + 2**2 - 4 * 5 + 2 * 2 - 2 == 11 == cg.subs({x: 5, y: 2}),
     "gemela: valor de la ecuación en P = 25 + 4 − 20 + 4 − 2 = 11",
     en=("respuestas", r"Comprobación: $5^2 + 2^2 - 4 \cdot 5 + 2 \cdot 2 - 2"))
V.ok(sp.sqrt(18 - 2) == 4 and -(-2) == 2 and 2 + 4 + 1 == 7,
     "gemela, SiSeObtuvo: con r² = 2 (el término independiente cambiado de signo) sale AP² = 16 y AP = 4; correcto r² = 2 + 4 + 1 = 7")
V.ok(r"\sqrt{11}" not in CLAVES, "gemela: la respuesta √11 no coincide con ninguna casilla de las claves oficiales")
V.ok(OP2g > 7 and sp.sqrt(OP2g - 7).is_irrational and sp.sqrt(OP2g - 7)**2 == 11,
     "gemela: el punto es exterior, la respuesta es única (raíz positiva) y es un radical simple, como la del oficial")

# --- Variación: x² + y² − 2x + 4y − 4 = 0, P(4, 2): AB = 24/5
cv = x**2 + y**2 - 2 * x + 4 * y - 4
V.ok(sp.expand(cv - ((x - 1)**2 + (y + 2)**2 - 9)) == 0, "variación: x² + y² − 2x + 4y − 4 = (x − 1)² + (y + 2)² − 9: centro (1, −2), r = 3",
     en=("respuestas", r"x^2 + y^2 - 2x + 4y - 4 = 0 \iff (x - 1)^2 + (y + 2)^2 = 9"))
V.ok(True, "variación: centro (1, −2) y radio 3 (renglón anterior)", en=("respuestas", r"Centro $\mathrm{O}(1, -2)$ y radio $r = 3$"))
Ov = sp.Matrix([1, -2])
Pv = sp.Matrix([4, 2])
OP2v = (Pv - Ov).dot(Pv - Ov)
V.ok(OP2v == 25 and sp.sqrt(OP2v) == 5 and 5 > 3, "variación: OP² = 9 + 16 = 25, OP = 5 > 3",
     en=("respuestas", r"\mathrm{OP}^2 = (4 - 1)^2 + (2 + 2)^2 = 9 + 16 = 25"))
V.ok(OP2v - 9 == 16 and sp.sqrt(16) == 4, "variación: PA² = 25 − 9 = 16, PA = PB = 4",
     en=("respuestas", r"\mathrm{PA}^2 = \mathrm{OP}^2 - r^2 = 25 - 9 = 16"))
ptv, cv_c = contactos(cv, 4, 2)
Av, Bv = ptv
AB = sp.simplify(sp.sqrt((Av - Bv).dot(Av - Bv)))
V.ok(cv_c == Ov and len(ptv) == 2 and AB == R(24, 5)
     and all(sp.simplify((T - Pv).dot(T - Pv)) == 16 for T in ptv),
     "variación: con los contactos hallados por OA ⊥ AP (3x + 4y = 4), AB = 24/5 y PA = PB = 4 (cálculo independiente)")
V.confirmar("respuestas", "PA", sp.sqrt(OP2v - 9))
V.ok(2 * R(1, 2) * 3 * 4 == 12 and 3 * 4 == 12, "variación: S = 2·(1/2)·3·4 = 12",
     en=("respuestas", r"S_{\mathrm{OAPB}} = 2 \cdot \dfrac{1}{2} \cdot \mathrm{OA} \cdot \mathrm{PA} = 3 \cdot 4 = 12"))
V.confirmar("respuestas", "S", sp.Integer(12))
V.ok(sp.simplify((Av - Ov).dot(Av - Pv)) == 0 and sp.simplify((Bv - Ov).dot(Bv - Pv)) == 0
     and sp.simplify((Av - Bv).dot(Pv - Ov)) == 0
     and sp.simplify((Av - Ov).dot(Av - Ov)) == sp.simplify((Bv - Ov).dot(Bv - Ov)) == 9,
     "variación: OA = OB y PA = PB, y AB ⊥ OP (producto escalar nulo con las coordenadas de A y B)",
     en=("respuestas", r"$\mathrm{OA} = \mathrm{OB}$ y $\mathrm{PA} = \mathrm{PB}$"))
V.ok(R(1, 2) * 5 * AB == 12 and R(5, 2) == R(1, 2) * 5,
     "variación: S = (1/2)·OP·AB = (5/2)·AB, y con AB = 24/5 vale 12 (coordenadas)",
     en=("respuestas", r"S_{\mathrm{OAPB}} = \dfrac{1}{2} \cdot \mathrm{OP} \cdot \mathrm{AB} = \dfrac{5}{2}\,\mathrm{AB}"))
V.ok(sp.solve(sp.Eq(R(5, 2) * sp.Symbol("AB_"), 12), sp.Symbol("AB_")) == [R(24, 5)],
     "variación: (5/2)·AB = 12 ⇔ AB = 24/5",
     en=("respuestas", r"\dfrac{5}{2}\,\mathrm{AB} = 12 \iff \mathrm{AB} = \dfrac{24}{5}"))
V.confirmar("respuestas", "AB", R(24, 5))
H = (Av + Bv) / 2
cruz = sp.simplify((H - Ov)[0] * (Pv - Ov)[1] - (H - Ov)[1] * (Pv - Ov)[0])
V.ok(sp.simplify(sp.sqrt((Av - H).dot(Av - H))) == R(12, 5) and R(3 * 4, 5) == R(12, 5) and cruz == 0,
     "variación, SiSeObtuvo: AH = OA·PA/OP = 12/5 es la mitad de la cuerda (H, punto medio de AB, está sobre OP)")
V.ok(r"\dfrac{24}{5}" not in CLAVES and r"\dfrac{24}{5}" not in CLAVES_COMPLETAS,
     "variación: 24/5 no coincide con ninguna clave oficial")
V.ok(sp.simplify(sp.Rational(2) * 3 * 4 / 5) == R(24, 5),
     "variación: fórmula general AB = 2·r·PA/OP = 24/5 (coincide con el resultado por áreas)")

# --- Transferencia: C1 (x + 1)² + (y − 3)² = 4 y C2 (x − 2)² + (y + 1)² = 1; ST exterior = 2√6, interior = 4
O1, O2 = sp.Matrix([-1, 3]), sp.Matrix([2, -1])
r1, r2 = 2, 1
d2 = (O2 - O1).dot(O2 - O1)
V.ok(d2 == 25 and sp.sqrt(d2) == 5 and 5 > r1 + r2, "transferencia: O₁O₂² = 9 + 16 = 25, O₁O₂ = 5 > r₁ + r₂ = 3: no se cortan",
     en=[("respuestas", r"\mathrm{O}_1\mathrm{O}_2^2 = (2 + 1)^2 + (-1 - 3)^2 = 9 + 16 = 25"),
         ("respuestas", r"\M{5 > r_1 + r_2 = 3}")])
V.ok(True, "transferencia: centros (−1, 3), (2, −1) y radios 2, 1 (se leen de las ecuaciones)",
     en=("respuestas", r"Centros $\mathrm{O}_1(-1, 3)$ y $\mathrm{O}_2(2, -1)$"))
# tangentes comunes por la definición (recta n·X = c con |n| = 1 a distancia r_i de cada centro), independiente de la fórmula
th = sp.Symbol("th", real=True)
n = sp.Matrix([sp.cos(th), sp.sin(th)])
c_ = sp.Symbol("c_", real=True)
resultados = {"mismo lado": set(), "lados opuestos": set()}
for nombre, (s1, s2) in {"mismo lado": (1, 1), "lados opuestos": (1, -1)}.items():
    # n·O1 − c = s1·r1 y n·O2 − c = s2·r2  =>  n·(O1 − O2) = s1·r1 − s2·r2
    ecs = sp.simplify(n.dot(O1 - O2) - (s1 * r1 - s2 * r2))
    for sol_th in sp.solve(sp.Eq(ecs, 0), th):
        nn = n.subs(th, sol_th)
        cc = sp.simplify(nn.dot(O1) - s1 * r1)
        S_ = O1 - (nn.dot(O1) - cc) * nn
        T_ = O2 - (nn.dot(O2) - cc) * nn
        resultados[nombre].add(sp.nsimplify(sp.simplify(sp.sqrt((S_ - T_).dot(S_ - T_)))))
V.ok(resultados["mismo lado"] == {2 * sp.sqrt(6)} and resultados["lados opuestos"] == {4},
     "transferencia: resolviendo las tangentes comunes por distancias a los centros, ST = 2√6 (mismo lado, dos tangentes) y ST = 4 (lados opuestos, dos tangentes)")
V.ok(d2 - (r1 - r2)**2 == 24 and sp.sqrt(24) == 2 * sp.sqrt(6) and d2 - (r1 + r2)**2 == 16 and sp.sqrt(16) == 4,
     "transferencia: ST² = 25 − 1 = 24 → 2√6 y ST² = 25 − 9 = 16 → 4",
     en=[("respuestas", r"\Sig{= 25 - 1 = 24}"), ("respuestas", r"Por tanto, $\mathrm{ST} = \sqrt{24} = 2\sqrt{6}$"),
         ("respuestas", r"\Sig{= 25 - 9 = 16}"), ("respuestas", r"Por tanto, $\mathrm{ST} = 4$")])
V.ok(True, "transferencia: ST² = O₁O₂² − (r₁ − r₂)² (exterior) y ST² = O₁O₂² − (r₁ + r₂)² (interior), según el rectángulo y Pitágoras (ambas fórmulas verificadas con las tangentes comunes de arriba)",
     en=[("respuestas", r"\Ini[(1)]{\mathrm{ST}^2}{= \mathrm{O}_1\mathrm{O}_2^2 - (r_1 - r_2)^2}"),
         ("respuestas", r"\Ini[(2)]{\mathrm{ST}^2}{= \mathrm{O}_1\mathrm{O}_2^2 - (r_1 + r_2)^2}")])
V.ok(2 * sp.sqrt(6) > 4 and abs(r1 - r2) < r1 + r2,
     "transferencia, SiSeObtuvo: la exterior (2√6 ≈ 4.90) es más larga que la interior (4), pues |r₁ − r₂| < r₁ + r₂")
V.ok(r"2\sqrt{6}" not in CLAVES and (r"2\sqrt{6}|4" not in CLAVES_COMPLETAS),
     "transferencia: la respuesta (2√6, 4) no coincide con ninguna clave oficial")

# =============================================================================================
# N. Prácticas adicionales: comparación de sus respuestas con la clave de los 125 oficiales
# =============================================================================================
import latexsym as _L  # noqa: E402


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OF = {f_["id"]: [_num_clave(c_) for c_ in f_["clave"].split(" | ")]
             for f_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores y en el mismo orden) es `respuesta`."""
    out = []
    for ident, clave in CLAVES_OF.items():
        if len(clave) != len(respuesta) or any(c_ is None for c_ in clave):
            continue
        dif = [sp.simplify(c_ - sp.sympify(r_)) for c_, r_ in zip(clave, respuesta)]
        if all(not d_.free_symbols and abs(sp.N(d_, 40)) < sp.Float("1e-30") for d_ in dif):
            out.append(ident)
    return out


V.ok(len(CLAVES_OF) == 125, "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")


# ---- d (combinada): C: x² + y² − 6x + 4y − 12 = 0, P(8, 10); Γ por O, A, P, B y AB por Ptolomeo (GEO.CICLICO)
Cd = x**2 + y**2 - 6 * x + 4 * y - 12
Od, Pd = sp.Matrix([3, -2]), sp.Matrix([8, 10])
pts_d, cen_d = contactos(Cd, 8, 10)
Ad, Bd = pts_d
dist = lambda U, W: sp.sqrt(sp.simplify((U - W).dot(U - W)))
V.ok(sp.expand(Cd - ((x - 3)**2 + (y + 2)**2 - 25)) == 0,
     "combinada: x² + y² − 6x + 4y − 12 = (x − 3)² + (y + 2)² − 25",
     en=("respuestas:combinada", r"La ecuación equivale a $(x - 3)^2 + (y + 2)^2 = 25$"))
V.ok(cen_d == Od and sp.sqrt(25) == 5 and all(sp.simplify(Cd.subs({x: T[0], y: T[1]})) == 0 and dist(T, Od) == 5 for T in pts_d),
     "combinada: centro O(3, −2), radio 5; los contactos (con OA ⊥ AP) están en la curva a distancia 5 de O",
     en=("respuestas:combinada", r"Centro $\mathrm{O}(3, -2)$ y radio $r = 5$"))
V.ok((Pd - Od).dot(Pd - Od) == 25 + 144 == 169 and dist(Pd, Od) == 13 and 13 > 5,
     "combinada: OP² = 5² + 12² = 169, OP = 13 > 5",
     en=("respuestas:combinada", r"\mathrm{OP}^2 = (8 - 3)^2 + (10 + 2)^2 = 25 + 144 = 169"))
V.ok(169 - 25 == 144 and all(sp.simplify((T - Pd).dot(T - Pd)) == 144 for T in pts_d) and sp.sqrt(144) == 12,
     "combinada: PA² = OP² − r² = 144 y, con las coordenadas de los contactos, PA = PB = 12",
     en=("respuestas:combinada", r"\mathrm{PA}^2 = \mathrm{OP}^2 - r^2 = 169 - 25 = 144"))
V.ok(all(sp.simplify((T - Od).dot(T - Pd)) == 0 for T in pts_d),
     "combinada: OA ⊥ AP y OB ⊥ BP (producto escalar nulo con las coordenadas de A y B): los ángulos en A y en B miden 90°",
     en=("respuestas:combinada", r"En $\mathrm{OAPB}$, $\angle\mathrm{OAP} = \angle\mathrm{OBP} = 90^\circ$"))
Gd = x**2 + y**2 - 11 * x - 8 * y + 4
V.ok(90 + 90 == 180 and all(sp.simplify(Gd.subs({x: T[0], y: T[1]})) == 0 for T in (Od, Ad, Pd, Bd)),
     "combinada: A y B rectos (90° + 90° = 180°) y los cuatro puntos O, A, P, B cumplen la ecuación de Γ (comprobado con las coordenadas)",
     en=("respuestas:combinada", r"Los ángulos opuestos $\mathrm{A}$ y $\mathrm{B}$ son suplementarios"))
V.ok(sp.expand(Gd - ((x - 3) * (x - 8) + (y + 2) * (y - 10))) == 0
     and all(sp.simplify((T - Od).dot(T - Pd)) == 0 for T in (Ad, Bd)),
     "combinada: Γ es la circunferencia de diámetro OP, (x − 3)(x − 8) + (y + 2)(y − 10) = 0 (A y B la cumplen: OA ⊥ AP)",
     en=("respuestas:combinada", r"abarca la cuerda $\mathrm{OP}$"))
V.ok((Od + Pd) / 2 == sp.Matrix([sp.Rational(11, 2), 4]) and dist(Od, Pd) / 2 == sp.Rational(13, 2),
     "combinada: centro de Γ = punto medio de OP = (11/2, 4) y radio OP/2 = 13/2",
     en=[("respuestas:combinada", r"Centro de $\Gamma$, el punto medio de $\mathrm{OP}$:"),
         ("respuestas:combinada", r"Radio de $\Gamma$:")])
V.ok(sp.expand((x - sp.Rational(11, 2))**2 + (y - 4)**2 - sp.Rational(169, 4) - Gd) == 0
     and sp.Rational(121, 4) + 16 - sp.Rational(169, 4) == 4,
     "combinada: (x − 11/2)² + (y − 4)² = 169/4 se desarrolla en x² + y² − 11x − 8y + 4 = 0 (121/4 + 16 − 169/4 = 4)",
     en=[("respuestas:combinada", r"\left(x - \dfrac{11}{2}\right)^2 + (y - 4)^2 = \dfrac{169}{4}"),
         ("respuestas:combinada", r"\M{x^2 + y^2 - 11x - 8y + 4 = 0}")])
V.ok(9 + 4 - 33 + 16 + 4 == 0 and 64 + 100 - 88 - 80 + 4 == 0 and Gd.subs({x: 3, y: -2}) == 0 and Gd.subs({x: 8, y: 10}) == 0,
     "combinada: O y P cumplen 9 + 4 − 33 + 16 + 4 = 0 y 64 + 100 − 88 − 80 + 4 = 0",
     en=("respuestas:combinada", r"Comprobación: $\mathrm{O}(3, -2)$ cumple"))
AB_d = dist(Ad, Bd)
V.ok(sp.simplify(dist(Od, Pd) * AB_d - (dist(Od, Ad) * dist(Pd, Bd) + dist(Od, Bd) * dist(Pd, Ad))) == 0,
     "combinada: Ptolomeo en OAPB con las coordenadas: OP·AB = OA·PB + OB·PA",
     en=("respuestas:combinada", r"\mathrm{OP} \cdot \mathrm{AB} = \mathrm{OA} \cdot \mathrm{PB} + \mathrm{OB} \cdot \mathrm{PA}"))
V.ok(13 * sp.Rational(120, 13) == 5 * 12 + 5 * 12 == 120 and AB_d == sp.Rational(120, 13),
     "combinada: 13·AB = 120, de donde AB = 120/13 (y coincide con la distancia entre los contactos)",
     en=[("respuestas:combinada", r"13 \cdot \mathrm{AB} = 5 \cdot 12 + 5 \cdot 12 = 120"),
         ("respuestas:combinada", r"\mathrm{AB} = \dfrac{120}{13}")])
recta_d = sp.expand((8 - 3) * (x - 3) + (10 + 2) * (y + 2) - 25)
V.ok(sp.expand(recta_d - (5 * x + 12 * y - 16)) == 0 and all(recta_d.subs({x: T[0], y: T[1]}) == 0 for T in (Ad, Bd))
     and sp.Abs(5 * 3 + 12 * (-2) - 16) / 13 == sp.Rational(25, 13),
     "combinada: la recta de los contactos 5x + 12y = 16 contiene a A y B y dista 25/13 de O",
     en=[("respuestas:combinada", r"Comprobación: la recta de los contactos es"),
         ("respuestas:combinada", r"Esa recta dista de $\mathrm{O}$")])
V.ok(sp.simplify(2 * sp.sqrt(25 - sp.Rational(25, 13)**2) - sp.Rational(120, 13)) == 0 and sp.sqrt(25 - sp.Rational(625, 169)) == sp.Rational(60, 13),
     "combinada: 2·√(25 − (25/13)²) = 2·60/13 = 120/13",
     en=("respuestas:combinada", r"2\sqrt{25 - \left(\dfrac{25}{13}\right)^2}"))
V.ok(sp.Rational(5 * 12, 13) == sp.Rational(60, 13) and sp.Rational(60, 13) != sp.Rational(120, 13),
     "combinada, «Si se obtuvo 60/13»: con un solo producto de Ptolomeo, OA·PB/OP = 60/13, la mitad de AB")
V.ok(sp.Rational(120, 13) != sp.Rational(24, 5), "combinada: AB = 120/13 no repite el 24/5 de la variación (otros datos y otro camino: Ptolomeo)")
V.ok(claves_que_coinciden([sp.Rational(120, 13)]) == [], "combinada: la respuesta numérica (AB = 120/13) no coincide con la clave de ningún oficial")

# ---- e (inversa): C_k: x² + y² − 2x − k = 0, P(4, 3), AP = √10 ⇒ k = 7; tangentes si −1 < k < 17
kk = sp.Symbol("kk", real=True)
V.ok(sp.expand((x**2 + y**2 - 2 * x - kk) - ((x - 1)**2 + y**2 - (kk + 1))) == 0,
     "inversa: x² + y² − 2x − k = (x − 1)² + y² − (k + 1): centro (1, 0), r² = k + 1",
     en=("respuestas:inversa", r"x^2 + y^2 - 2x - k = 0 \iff (x - 1)^2 + y^2 = k + 1"))
V.ok(sp.solveset(kk + 1 > 0, kk, sp.S.Reals) == sp.Interval.open(-1, sp.oo),
     "inversa: r² = k + 1 es positivo si y solo si k > −1",
     en=("respuestas:inversa", r"Centro $\mathrm{O}(1, 0)$ y $r^2 = k + 1$"))
V.ok((4 - 1)**2 + (3 - 0)**2 == 9 + 9 == 18, "inversa: OP² = 3² + 3² = 18",
     en=("respuestas:inversa", r"\mathrm{OP}^2 = (4 - 1)^2 + (3 - 0)^2 = 9 + 9 = 18"))
V.ok(sp.expand(18 - (kk + 1) - (17 - kk)) == 0 and (16 + 9 - 8 - kk) - (17 - kk) == 0,
     "inversa: AP² = OP² − r² = 18 − (k + 1) = 17 − k, que es el valor de la ecuación en P (16 + 9 − 8 − k)",
     en=("respuestas:inversa", r"\mathrm{AP}^2 = \mathrm{OP}^2 - r^2 = 18 - (k + 1) = 17 - k"))
sol_k = sp.solve(sp.Eq(17 - kk, 10), kk)
V.ok(sol_k == [7], "inversa: 17 − k = 10 tiene como única solución k = 7",
     en=("respuestas:inversa", r"17 - k = 10 \iff k = 7"))
V.confirmar("respuestas:inversa", "k", sol_k[0])
Ck7 = x**2 + y**2 - 2 * x - 7
pts_k7, cen_k7 = contactos(Ck7, 4, 3)
V.ok(cen_k7 == sp.Matrix([1, 0]) and 7 + 1 == 8 < 18 and 18 - 8 == 10
     and all(sp.simplify((T - sp.Matrix([4, 3])).dot(T - sp.Matrix([4, 3]))) == 10 for T in pts_k7) and len(pts_k7) == 2,
     "inversa: con k = 7, r² = 8 < 18 y, con los contactos hallados por OA ⊥ AP, las dos tangentes miden √10",
     en=("respuestas:inversa", r"Comprobación: con $k = 7$, $r^2 = 8 < 18$"))
V.ok(sp.diff(17 - kk, kk) == -1 and sp.solve(sp.Eq(17 - kk, sp.Symbol("Tt", positive=True)), kk) == [17 - sp.Symbol("Tt", positive=True)],
     "inversa: AP² = 17 − k tiene derivada −1 ≠ 0: cada valor de AP² corresponde a un solo k",
     en=("respuestas:inversa", r"Como $17 - k$ es estrictamente decreciente en $k$"))
V.ok(sp.solveset(18 > kk + 1, kk, sp.S.Reals) == sp.Interval.open(-sp.oo, 17)
     and (4 - 1)**2 + 3**2 - (17 + 1) == 0,
     "inversa: OP² > r² ⇔ 18 > k + 1 ⇔ k < 17; con k = 17, r² = 18 = OP² y P está en C_k",
     en=("respuestas:inversa", r"\mathrm{OP}^2 > r^2 \iff 18 > k + 1 \iff k < 17"))
V.ok(sp.Interval.open(-1, sp.oo).intersect(sp.Interval.open(-sp.oo, 17)) == sp.Interval.open(-1, 17)
     and all(sp.simplify(17 - kv) > 0 and 18 > kv + 1 and kv + 1 > 0 for kv in (sp.Rational(-9, 10), 0, 7, sp.Rational(169, 10)))
     and 17 - (-1) == 18,
     "inversa: la intersección de k > −1 y k < 17 es (−1, 17), y AP² = 17 − k recorre (0, 18)",
     en=("respuestas:inversa", r"Junto con $k > -1$"))
V.ok(sp.Rational(8 + 1, 1) == 9 and 18 - 9 == 9 != 10, "inversa, «Si se obtuvo k = 8»: con r² = k = 8 no sale AP² = 10")
V.ok(claves_que_coinciden([7]) == [], "inversa: la respuesta numérica (k = 7) no coincide con la clave de ningún oficial")


V.fin()
