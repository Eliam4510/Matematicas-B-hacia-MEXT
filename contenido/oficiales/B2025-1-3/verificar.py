"""Verificación de MEXT 2025 · Sección 1 · Pregunta 3 (B2025-1-3).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola
     (cada una prueba lo que afirma su mensaje y cita su renglón con en=(archivo, fragmento));
  4. las prácticas (datos, respuesta única, ninguna igual a la clave de un oficial) y sus soluciones;
  5. la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
x, y, p, h, k, f, t = V.simbolos("x y p h k f t")
al, be, ga = V.simbolos("alpha beta gamma")
R = sp.Rational

DATOS = Path(__file__).resolve().parents[3] / "datos"
probs = {r["id"]: r for r in comun.leer_csv(DATOS / "problemas.csv")}


def dist(P, Q):
    return sp.sqrt(sum((a - b) ** 2 for a, b in zip(P, Q)))


def traslada(P, v):
    """Traslación por el vector v = (h, k)."""
    return (P[0] + v[0], P[1] + v[1])


def cero(expr):
    return sp.simplify(expr) == 0


def coef_y(eq_izq_menos_der):
    """Coeficiente de y en un polinomio de la forma (algo en x) + c·y."""
    return sp.Poly(sp.expand(eq_izq_menos_der), y).coeff_monomial(y)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# 4y = x²  y  x² = 4py son la misma ecuación cuando 4p = 4
p_sol = sp.solve(sp.Eq(coef_y(x**2 - 4 * p * y), coef_y(x**2 - 4 * y)), p)
V.ok(p_sol == [1], "x² = 4py coincide con 4y = x² (igual coeficiente de y) solo si p = 1",
     en=("solucion", "$4y = x^2 \\iff x^2 = 4 \\cdot 1 \\cdot y$"))
V.confirmar("solucion", "p", p_sol[0])

# Foco (0, 1) y directriz y = −1: para todo punto (t, t²/4) de la parábola, PF = distancia a la directriz
F0 = (0, 1)
V.ok(cero(dist((t, t**2 / 4), F0) ** 2 - (t**2 / 4 + 1) ** 2),
     "para todo punto (t, t²/4) de 4y = x²: PF² = t² + (t²/4 − 1)² = (t²/4 + 1)² = (distancia a y = −1)²: foco (0, 1), directriz y = −1",
     en=("solucion", "Vértice $(0, 0)$; foco $(0, p) = (0, 1)$; directriz $y = -p = -1$"))
V.ok(4 * 1 == 2**2 and dist((2, 1), F0) == 2 and 1 - (-1) == 2,
     "(2, 1) está en 4y = x² (4·1 = 2²), dista 2 del foco (0, 1) y 1 − (−1) = 2 de la directriz",
     en=("solucion", "El punto $(2, 1)$ está en la parábola"))
# La traslación: vector (h, k) = (−1, 1)
v_tr = (-1, 1)
V.ok(traslada((x, y), v_tr) == (x - 1, y + 1) and traslada((0, 0), v_tr) == (-1, 1),
     "la traslación de −1 en x y de 1 en y lleva (x, y) a (x − 1, y + 1), y el origen a (−1, 1)",
     en=("solucion", "La traslación de $-1$ en $x$ y de $1$ en $y$ lleva"))
F1 = traslada(F0, v_tr)
V.ok(F1 == (-1, 2) and F1 == (0 - 1, 1 + 1), "foco trasladado: (0 − 1, 1 + 1) = (−1, 2)",
     en=("solucion", "el foco se traslada como cualquier otro punto"))

# Imagen de la parábola: la imagen de (t, t²/4) es (t − 1, t²/4 + 1) y cumple (x + 1)² = 4(y − 1); la traslación es biyectiva
Xi, Yi = traslada((t, t**2 / 4), v_tr)
V.ok(cero((Xi + 1) ** 2 - 4 * (Yi - 1))
     and traslada(traslada((x, y), v_tr), (1, -1)) == (x, y)
     and sp.expand((4 * y - x**2).subs({x: x + 1, y: y - 1}, simultaneous=True) - (4 * (y - 1) - (x + 1) ** 2)) == 0,
     "la imagen de cada punto (t, t²/4) cumple (x + 1)² = 4(y − 1), y (x', y') está en la imagen si (x' + 1, y' − 1) está en 4y = x²",
     en=("solucion", "Ecuación de la parábola trasladada: $(x + 1)^2 = 4(y - 1)$"))
# Foco y directriz de la trasladada, por la definición: PF' = distancia a y = 0 para todo punto de la imagen
V.ok(cero(dist((Xi, Yi), F1) ** 2 - Yi**2) and sp.expand((x + 1) ** 2 - 4 * (y - 1) - ((x - (-1)) ** 2 - 4 * 1 * (y - 1))) == 0,
     "la trasladada es (x − h)² = 4p(y − k) con (h, k) = (−1, 1), p = 1; todo punto de la imagen equidista de (−1, 2) y de y = 0",
     en=("solucion", "Vértice $(-1, 1)$ y $p = 1$: foco"))
P2 = traslada((2, 1), v_tr)
V.ok(P2 == (1, 2) and 4 * (P2[1] - 1) == (P2[0] + 1) ** 2 and dist(P2, F1) == 2 and P2[1] - 0 == 2,
     "la imagen de (2, 1) es (1, 2): está en (x + 1)² = 4(y − 1) y dista 2 de (−1, 2) y 2 − 0 = 2 de y = 0",
     en=("solucion", "La imagen de $(2, 1)$, que es $(1, 2)$"))
V.clave(["(-1, 2)"])
V.ok(float(V.fila["puntos"]) == 5.0 and V.fila["casillas"] == "1", "nota de la respuesta: 5 puntos y una casilla")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: (x − h)² = 4p(y − k), foco (h, k + p), directriz y = k − p
V.ok(cero((traslada((t, t**2 / (4 * p)), (h, k))[0] - h) ** 2 - 4 * p * (traslada((t, t**2 / (4 * p)), (h, k))[1] - k)),
     "la imagen (t + h, t²/(4p) + k) de cada punto (t, t²/(4p)) de x² = 4py cumple (x − h)² = 4p(y − k)",
     en=("solucion", "imagen de $x^2 = 4py$ por la traslación $(h, k)$"))
V.ok(sp.expand(dist((x, y), (h, k + p)) ** 2 - (y - (k - p)) ** 2 - ((x - h) ** 2 - 4 * p * (y - k))) == 0
     and sp.simplify(dist((h, k), (h, k + p)) - sp.Abs(p)) == 0 and sp.Abs((k) - (k - p)) == sp.Abs(p),
     "PF² − d² = (x − h)² − 4p(y − k): foco (h, k + p) y directriz y = k − p; el vértice dista |p| de ambos",
     en=("solucion", "Foco $(h, k + p)$ y directriz $y = k - p$"))
V.ok(tuple(c.subs({h: -1, k: 1, p: 1}) for c in (h, k + p)) == (-1, 2) and (k - p).subs({k: 1, p: 1}) == 0,
     "con p = 1, h = −1, k = 1 (el problema): foco (h, k + p) = (−1, 2) y directriz y = k − p = 0")

# Forma desarrollada y = αx² + βx + γ
Y = al * x**2 + be * x + ga
V.ok(cero(al * (x + be / (2 * al)) ** 2 + ga - be**2 / (4 * al) - Y),
     "completar el cuadrado: αx² + βx + γ = α(x + β/(2α))² + γ − β²/(4α)",
     en=("solucion", "\\Ini{y}{= \\alpha"))
V.ok(cero((x + be / (2 * al)) ** 2 - (1 / al) * (Y - ga + be**2 / (4 * al))),
     "con y = αx² + βx + γ: (x + β/(2α))² = (1/α)(y − γ + β²/(4α))",
     en=("solucion", "\\left(x + \\dfrac{\\beta}{2\\alpha}\\right)^2 = \\dfrac{1}{\\alpha}"))
hv, kv = -be / (2 * al), ga - be**2 / (4 * al)
pv = sp.solve(sp.Eq(4 * p, 1 / al), p)[0]
V.ok(pv == 1 / (4 * al), "4p = 1/α ⇒ p = 1/(4α)", en=("solucion", "$4p = \\dfrac{1}{\\alpha}$"))
V.ok(cero(kv + pv - (ga - (be**2 - 1) / (4 * al))),
     "ordenada del foco: k + p = γ − β²/(4α) + 1/(4α) = γ − (β² − 1)/(4α)",
     en=("solucion", "Foco $\\left(-\\dfrac{\\beta}{2\\alpha},\\ \\gamma - \\dfrac{\\beta^2 - 1}{4\\alpha}\\right)$"))
foco_gen = lambda a_, b_, g_: (hv.subs({al: a_, be: b_}), (ga - (be**2 - 1) / (4 * al)).subs({al: a_, be: b_, ga: g_}))
V.ok(foco_gen(R(1, 4), 0, 0) == (0, 1),
     "prosa: con α = 1/4 y β = γ = 0 la fórmula del foco da (0, 1)")

# 2.2 La matemática detrás
V.ok(sp.expand((y + p) ** 2 - (y - p) ** 2) == 4 * p * y
     and sp.expand((x**2 + (y - p) ** 2 - (y + p) ** 2) - (x**2 - 4 * p * y)) == 0,
     "x² + (y − p)² = (y + p)² ⇔ x² = 4py, pues (y + p)² − (y − p)² = 4py",
     en=("solucion", "x^2 + (y - p)^2 = (y + p)^2 \\iff x^2 = 4py"))
V.ok(dist((x, y), (0, p)) == sp.sqrt(x**2 + (y - p) ** 2), "PF = √(x² + (y − p)²) para P(x, y) y foco (0, p)",
     en=("solucion", "\\mathrm{PF} = \\sqrt{x^2 + (y - p)^2}"))
V.ok(sp.Abs(y - (-p)) == sp.Abs(y + p), "d(P, directriz) = |y − (−p)| = |y + p| para la recta horizontal y = −p",
     en=("solucion", "d(\\mathrm{P}, \\text{directriz}) = \\lvert y + p \\rvert"))
# Cita: B2024-3 comparte el sub-tema y trata de elipses con foco común
V.ok("sharing one focus" in probs["B2024-3"]["enunciado"] and "ellipses" in probs["B2024-3"]["enunciado"]
     and probs["B2024-3"]["subtema_cod"] == "GEO.CONICA",
     "cita B2024-3: enunciado de dos elipses con un foco común, del mismo sub-tema (la suma de distancias a los focos se prueba en la Herramienta)")

# 2.3 Método directo y general
V.ok(p_sol == [1] and F0 == (0, 1), "método directo: 4y = x² tiene p = 1 y foco (0, 1)",
     en=("solucion", "4y = x^2:\\quad p = 1,\\ \\text{foco } (0, 1)"))
V.ok(traslada(F0, v_tr) == (0 - 1, 1 + 1) == (-1, 2), "método directo: (0 − 1, 1 + 1) = (−1, 2)",
     en=("solucion", "se traslada el foco"))
V.ok(sp.expand(x**2 / 4 + x / 2 + R(5, 4) - ((x + 1) ** 2 / 4 + 1)) == 0 and foco_gen(R(1, 4), R(1, 2), R(5, 4)) == (-1, 2),
     "método general: y = x²/4 + x/2 + 5/4 es la parábola (x + 1)² = 4(y − 1) y su foco, por la fórmula de la generalización, es (−1, 2)")
V.ok(sp.expand((x**2 + (y - f) ** 2 - (y + f) ** 2) - (x**2 - 4 * f * y)) == 0,
     "variante: x² + (y − f)² = (y + f)² ⇔ x² = 4fy")
V.ok(sp.solve(sp.Eq(coef_y(x**2 - 4 * f * y), coef_y(x**2 - 4 * y)), f) == [1],
     "variante: x² = 4fy y x² = 4y tienen el mismo coeficiente de y solo si f = 1")

# =============================================================================================
# 3. Trampa y Lo que te llevas
# =============================================================================================
# Ecuación errónea (x − 1)² = 4(y + 1): es la imagen de 4y = x² por (+1, −1), con vértice (1, −1) y foco (1, 0)
V.ok(sp.expand((4 * y - x**2).subs({x: x - 1, y: y + 1}, simultaneous=True) - (4 * (y + 1) - (x - 1) ** 2)) == 0
     and traslada((0, 0), (1, -1)) == (1, -1) and traslada(F0, (1, -1)) == (1, 0),
     "Trampa: (x − 1)² = 4(y + 1) es la imagen de 4y = x² por (+1, −1): vértice (1, −1) y foco (1, 0), el opuesto del pedido")
V.ok(((x - 1) ** 2).subs(x, -1) == 4 and (4 * (y + 1)).subs(y, 1) == 8 and ((x + 1) ** 2).subs(x, -1) == 0
     and (4 * (y - 1)).subs(y, 1) == 0 and traslada((0, 0), v_tr) == (-1, 1),
     "Trampa, comprobación: el vértice trasladado (−1, 1) da 4 ≠ 8 en (x − 1)² = 4(y + 1) y 0 = 0 en (x + 1)² = 4(y − 1)")
V.ok(F1 != (1, 0), "Trampa: el foco erróneo (1, 0) difiere del verdadero (−1, 2)")
V.ok(sp.solve(sp.Eq(coef_y(x**2 - 4 * p * y), coef_y(x**2 - y)), p) == [R(1, 4)] and p_sol == [1],
     "Lo que te llevas: y = x² tiene p = 1/4 y 4y = x² tiene p = 1")
pn = sp.Symbol("pn", negative=True)
V.ok(sp.ask(sp.Q.nonpositive(sp.solve(sp.Eq(x**2, 4 * pn * y), y)[0]), sp.Q.negative(pn)) is True,
     "Lo que te llevas: con p < 0 la parábola x² = 4py queda en y ≤ 0 (abre hacia abajo)")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
claves = {r["id"]: r["clave"].replace(" ", "") for r in probs.values()}


def es_clave(*cadenas):
    return any(c in claves.values() for c in cadenas)


# --- Gemela: 8y = x², traslación (3, −4)
p_g = sp.solve(sp.Eq(coef_y(x**2 - 4 * p * y), coef_y(x**2 - 8 * y)), p)[0]
V.confirmar("respuestas", "p", p_g)
V.ok(p_g == 2, "gemela: 8y = x² es x² = 4·2·y, p = 2", en=("respuestas", "$8y = x^2 \\iff x^2 = 4 \\cdot 2 \\cdot y$"))
V.ok(cero(dist((t, t**2 / 8), (0, p_g)) ** 2 - (t**2 / 8 + p_g) ** 2),
     "gemela: todo punto (t, t²/8) de 8y = x² equidista del foco (0, 2) y de la directriz y = −2",
     en=("respuestas", "Foco sin trasladar: $(0, p) = (0, 2)$"))
v_g = (3, -4)
F_g = traslada((0, p_g), v_g)
V.ok(F_g == (3, -2) == (0 + 3, 2 + (-4)), "gemela: (0 + 3, 2 + (−4)) = (3, −2)", en=("respuestas", "(0 + 3,\\ 2 + (-4)) = (3, -2)"))
Xg, Yg = traslada((t, t**2 / 8), v_g)
V.ok(cero((Xg - 3) ** 2 - 8 * (Yg + 4)) and traslada((0, 0), v_g) == (3, -4),
     "gemela: la imagen de (t, t²/8) cumple (x − 3)² = 8(y + 4); su vértice es (3, −4) y p = 2",
     en=("respuestas", "Comprobación: $(x - 3)^2 = 8(y + 4)$ tiene vértice $(3, -4)$ y $p = 2$"))
V.ok(cero(dist((Xg, Yg), F_g) ** 2 - (Yg - (-4 - 2)) ** 2) and (3, -4 + 2) == F_g,
     "gemela: foco (h, k + p) = (3, −2) y directriz y = k − p = −6: todo punto de la imagen equidista de ambos",
     en=("respuestas", "Foco $(3, -4 + 2) = (3, -2)$"))
V.ok(not es_clave("(3,-2)"), "gemela: la respuesta (3, −2) no es la clave de ningún oficial")
# «Si se obtuvo (3, 4)»: p = 8 en lugar de 4p = 8
Pg = (4, 2)
V.ok(8 * Pg[1] == Pg[0] ** 2 and traslada((0, 8), v_g) == (3, 4) and dist(Pg, (0, 8)) == sp.sqrt(52)
     and Pg[1] - (-8) == 10 and sp.sqrt(52) != 10,
     "gemela, «Si se obtuvo»: p = 8 daría foco (0, 8) → (3, 4); (4, 2) está en 8y = x² pero dista √52 de (0, 8) y 10 de y = −8")

# --- Variación: foco (2, 1) y directriz y = 5
Fv, Dv = (2, 1), 5
locus = sp.expand(dist((x, y), Fv) ** 2 - (y - Dv) ** 2)               # = (x − 2)² + 8(y − 3)
V.ok(cero(locus - ((x - 2) ** 2 + 8 * (y - 3))) and cero(locus.subs(x, 4 - x) - locus),
     "variación: PF² = d² ⇔ (x − 2)² + 8(y − 3) = 0, simétrica respecto de x = 2 (el eje es la vertical por el foco)",
     en=("respuestas", "El eje es la vertical por el foco: $x = 2$"))
k_v = R(Fv[1] + Dv, 2)
V.confirmar("respuestas", "k", k_v)
V.confirmar("respuestas", "h", Fv[0])
V.ok(k_v == 3 and sp.solve(locus.subs(x, 2), y) == [3],
     "variación: el vértice de (x − 2)² = −8(y − 3) tiene k = (1 + 5)/2 = 3 y h = 2",
     en=("respuestas", "k = \\dfrac{1 + 5}{2} = 3,\\quad h = 2"))
p_v = Fv[1] - k_v
V.confirmar("respuestas", "p", p_v)
V.ok(p_v == -2 and p_v < 0 and Fv[1] < Dv, "variación: p = 1 − 3 = −2; foco bajo la directriz, abre hacia abajo",
     en=("respuestas", "p = 1 - 3 = -2"))
V.ok(k_v - p_v == Dv == 5, "variación: directriz y = k − p = 3 + 2 = 5, como en el dato",
     en=("respuestas", "Directriz: $y = k - p = 3 + 2 = 5$"))
V.ok(4 * p_v == -8 and len(sp.solve(locus, y)) == 1 and cero(sp.solve(locus, y)[0] - (3 - (x - 2) ** 2 / 8)),
     "variación: (x − 2)² = 4(−2)(y − 3) = −8(y − 3) equivale a la ecuación del lugar geométrico",
     en=("respuestas", "$(x - 2)^2 = 4 \\cdot (-2)\\,(y - 3) = -8\\,(y - 3)$"))
Yv = sp.solve(locus, y)[0]
V.ok(cero(Yv - (3 - (x - 2) ** 2 / 8)), "variación: y = 3 − (x − 2)²/8 (despejando y)",
     en=("respuestas", "\\Ini{y}{= 3 - \\dfrac{(x - 2)^2}{8}}"))
V.ok(sp.expand(Yv) == -x**2 / 8 + x / 2 + R(5, 2) and sp.expand((x - 2) ** 2 / 8) == x**2 / 8 - x / 2 + R(1, 2),
     "variación: y = −x²/8 + x/2 + 5/2, pues (x − 2)²/8 = x²/8 − x/2 + 1/2",
     en=("respuestas", "\\Sig{= -\\dfrac{1}{8}x^2 + \\dfrac{1}{2}x + \\dfrac{5}{2}}"))
V.ok(Yv.subs(x, 6) == 1 and dist((6, 1), Fv) == 4 and Dv - 1 == 4,
     "variación, comprobación: (6, 1) está en la parábola y dista 4 del foco (2, 1) y 4 de la directriz",
     en=("respuestas", "Comprobación: $(6, 1)$ cumple"))
V.ok(not es_clave("(2,3)", "y=-\\dfrac{1}{8}x^2+\\dfrac{1}{2}x+\\dfrac{5}{2}"),
     "variación: ninguna respuesta es la clave de un oficial")
# «Si se obtuvo»: p = +2 con vértice (2, 3) abre hacia arriba, foco (2, 5) y directriz y = 1
V.ok(sp.expand(3 + (x - 2) ** 2 / 8 - (x**2 / 8 - x / 2 + R(7, 2))) == 0 and traslada((2, 3), (0, 2)) == (2, 5) and 3 - 2 == 1,
     "variación, «Si se obtuvo»: y = (x − 2)²/8 + 3 tiene p = 2, foco (2, 5) y directriz y = 1, al revés de los datos")

# --- Transferencia: 9x² + 25y² − 18x + 100y − 116 = 0
E = 9 * x**2 + 25 * y**2 - 18 * x + 100 * y - 116
V.ok(cero(9 * x**2 - 18 * x + 25 * y**2 + 100 * y - 116 - E),
     "transferencia: 9x² − 18x + 25y² + 100y = 116 es la ecuación dada",
     en=("respuestas", "\\Ini[(1)]{9x^2 - 18x + 25y^2 + 100y}{= 116}"))
V.ok(cero((x - 1) ** 2 - 1 - (x**2 - 2 * x)) and cero((y + 2) ** 2 - 4 - (y**2 + 4 * y)),
     "transferencia: x² − 2x = (x − 1)² − 1 y y² + 4y = (y + 2)² − 4",
     en=("respuestas", "$x^2 - 2x = (x - 1)^2 - 1$ y $y^2 + 4y = (y + 2)^2 - 4$"))
V.ok(116 + 9 + 100 == 225 and 9 * 1 == 9 and 25 * 4 == 100
     and cero(9 * (x - 1) ** 2 + 25 * (y + 2) ** 2 - 225 - E) and cero(9 * ((x - 1) ** 2 - 1) + 25 * ((y + 2) ** 2 - 4) - 116 - E),
     "transferencia: 9(x − 1)² + 25(y + 2)² = 116 + 9 + 100 = 225 (al completar se suman 9·1 y 25·4 a ambos miembros)",
     en=("respuestas", "9(x - 1)^2 + 25(y + 2)^2 = 116 + 9 + 100 = 225"))
V.ok(cero((9 * (x - 1) ** 2 + 25 * (y + 2) ** 2 - 225) / 225 - ((x - 1) ** 2 / 25 + (y + 2) ** 2 / 9 - 1)),
     "transferencia: dividir entre 225 da (x − 1)²/25 + (y + 2)²/9 = 1",
     en=("respuestas", "\\dfrac{(x - 1)^2}{25} + \\dfrac{(y + 2)^2}{9} = 1"))
a_t, b_t = 5, 3
c_t = sp.sqrt(a_t**2 - b_t**2)
V.confirmar("respuestas", "a", a_t)
V.confirmar("respuestas", "b", b_t)
V.confirmar("respuestas", "c", c_t)
V.ok(25 > 9 and sp.sqrt(25) == a_t and sp.sqrt(9) == b_t,
     "transferencia: a² = 25 > b² = 9, de modo que a = 5, b = 3 y el eje mayor es horizontal (denominador de x)",
     en=("respuestas", "Centro $(1, -2)$; $a^2 = 25 > b^2 = 9$"))
V.ok(c_t == 4, "transferencia: c = √(25 − 9) = 4", en=("respuestas", "c = \\sqrt{a^2 - b^2} = \\sqrt{25 - 9} = 4"))
focos = [(1 - c_t, -2), (1 + c_t, -2)]
# los focos son los de la elipse: PF1 + PF2 = 2a en un punto cualquiera (1 + 5cos s, −2 + 3 sin s)
s = sp.symbols("s", real=True)
Ps = (1 + a_t * sp.cos(s), -2 + b_t * sp.sin(s))
V.ok(cero(E.subs({x: Ps[0], y: Ps[1]}))
     and cero(dist(Ps, focos[0]) ** 2 - (a_t + c_t * sp.cos(s)) ** 2) and cero(dist(Ps, focos[1]) ** 2 - (a_t - c_t * sp.cos(s)) ** 2)
     and a_t - c_t > 0 and focos == [(-3, -2), (5, -2)],
     "transferencia: focos (1 − 4, −2) = (−3, −2) y (1 + 4, −2) = (5, −2); en la elipse, PF₁² = (5 + 4cos s)² y PF₂² = (5 − 4cos s)², ambos positivos porque a > c",
     en=("respuestas", "Focos: $(1 - 4, -2) = (-3, -2)$ y $(1 + 4, -2) = (5, -2)$"))
V.ok(sp.simplify((a_t + c_t * sp.cos(s)) + (a_t - c_t * sp.cos(s))) == 10 == 2 * a_t,
     "transferencia: PF₁ + PF₂ = 2a = 10", en=("respuestas", "\\Ini[(2)]{\\mathrm{PF}_1 + \\mathrm{PF}_2}{= 2a = 10}"))
# punto P a distancia 3 del foco (−3, −2): 5 + 4cos s = 3 ⇒ cos s = −1/2
s0 = 2 * sp.pi / 3
P0 = (1 + a_t * sp.cos(s0), -2 + b_t * sp.sin(s0))
V.ok(cero(E.subs({x: P0[0], y: P0[1]})) and cero(dist(P0, focos[0]) - 3) and cero(dist(P0, focos[1]) - 7),
     "transferencia (2): el punto P(−3/2, −2 + 3√3/2) está en la elipse, a 3 de (−3, −2) y a 10 − 3 = 7 de (5, −2)",
     en=("respuestas", "\\Sig{\\mathrm{PF}_2 = 10 - 3 = 7}"))
V.ok(a_t - c_t == 1 and a_t + c_t == 9 and 1 <= 3 <= 9
     and sp.solve(sp.Eq(a_t + c_t * sp.cos(s), 3), sp.cos(s)) == [R(-1, 2)],
     "transferencia, comprobación: la distancia a un foco recorre [a − c, a + c] = [1, 9] y vale 3 en cos s = −1/2",
     en=("respuestas", "Comprobación: $a - c = 1 \\le 3 \\le a + c = 9$"))
V.ok(not es_clave("(-3,-2)|(5,-2)", "7", "(-3,-2)", "(5,-2)"), "transferencia: ninguna respuesta es la clave de un oficial")
V.ok(25 + 9 == 34 and 5 < sp.sqrt(34) < R(59, 10) and sp.sqrt(34) > a_t,
     "transferencia, «Si se obtuvo»: c² = a² + b² = 34 da c ≈ 5.8 > a = 5, foco fuera de la elipse")

# =============================================================================================
# 5. Figura (figuras/solucion.tex): ventana x ∈ [−3.8, 2.6], y ∈ [−0.5, 3]
# =============================================================================================
orig = lambda u: sp.Integer(1) * u**2 / 4
trasl = lambda u: (sp.Integer(1) * u + 1) ** 2 / 4 + 1
V.ok(R(-38, 10) < R(-27, 10) and R(5, 2) < R(26, 10) and max(orig(R(-27, 10)), orig(R(5, 2))) < 3 and orig(R(-27, 10)) == R(729, 400),
     "figura: la parábola 4y = x² dibujada sobre [−2.7, 2.5] tiene y ≤ 1.82 < 3 y x dentro de [−3.8, 2.6]")
V.ok(R(-38, 10) < R(-36, 10) and R(16, 10) < R(26, 10) and max(trasl(R(-36, 10)), trasl(R(16, 10))) == R(269, 100) < 3,
     "figura: la trasladada (x + 1)²/4 + 1 sobre [−3.6, 1.6] tiene y ≤ 2.69 < 3 y x dentro de [−3.8, 2.6]")
V.ok(trasl(-1) == 1 and trasl(-1) == traslada((0, 0), v_tr)[1] and orig(0) == 0 and F0 == (0, 1) and F1 == (-1, 2)
     and all(R(-38, 10) < px < R(26, 10) and R(-1, 2) < py < 3 for px, py in [(0, 0), (-1, 1), F0, F1]),
     "figura: vértices (0, 0) y (−1, 1) y focos (0, 1) y (−1, 2) caben en la ventana")
V.ok(F1[1] - F0[1] == 1 and F1[0] - F0[0] == -1, "figura: la flecha va de (0, 1) a (−1, 2), el vector (−1, 1) de la traslación")

# Prácticas adicionales: completar el cuadrado y reconstruir el parámetro con un foco dado.
xd = sp.Symbol("xd", real=True)
gd = (xd**2 + 6 * xd - 31) / 10
hd, = sp.solve(sp.diff(gd, xd), xd)
kd = gd.subs(xd, hd)
pd = sp.Rational(5, 2)
V.ok(sp.expand(10 * gd + 31) == xd**2 + 6 * xd,
     "combinada: identidad al multiplicar la ecuación por diez",
     en=("respuestas:combinada", r"10y + 31"))
V.ok(sp.expand(10 * (gd - kd) - (xd - hd)**2) == 0 and (hd, kd) == (-3, -4),
     "combinada: equivalencia entre la ecuación dada y la forma canónica",
     en=("respuestas:combinada", r"(x + 3)^2 = 10(y + 4)"))
V.ok(sp.diff(gd, xd, 2) == 1 / (2 * pd) and (hd, kd, pd) == (-3, -4, sp.Rational(5, 2)),
     "combinada: el punto crítico es el vértice y el coeficiente de x² determina p",
     en=("respuestas:combinada", r"4p = 10"))
foco_d = (hd, kd + pd)
dir_d = kd - pd
V.ok(foco_d == (-3, -sp.Rational(3, 2)) and dir_d == -sp.Rational(13, 2)
     and sp.expand((xd-hd)**2 + (gd-foco_d[1])**2 - (gd-dir_d)**2) == 0
     and not clave_de_algun_oficial(dir_d),
     "combinada: identidad de distancias al foco y a la directriz, con directriz distinta de las claves",
     en=("respuestas:combinada", r"y = -4 -"))
pe = sp.Symbol("pe", real=True)
he, ke = (-3, 5)
V.ok(sp.Matrix([0, 0]) + sp.Matrix([he, ke]) == sp.Matrix([-3, 5])
     and sp.Matrix([0, pe]) + sp.Matrix([he, ke]) == sp.Matrix([-3, 5 + pe]),
     "inversa: traslaciones del origen y del foco",
     en=("respuestas:inversa", r"El origen se traslada"))
pe_unico, = sp.solve(ke + pe - sp.Rational(5, 2), pe)
V.ok(pe_unico == -sp.Rational(5, 2) and not clave_de_algun_oficial(pe_unico),
     "inversa: solución única de la condición focal, distinta de las claves",
     en=("respuestas:inversa", r"5 + p ="))
ge = ke + (xd - he)**2 / (4 * pe_unico)
V.ok(sp.expand((xd + 3)**2 + 10 * (ge - 5)) == 0 and ge.subs(xd, he) == ke,
     "inversa: ecuación equivalente a trasladar la gráfica original",
     en=("respuestas:inversa", r"(x + 3)^2 = -10(y - 5)"))
V.ok(sp.diff(ge, xd, 2) < 0 and (he, ke + pe_unico) == (-3, sp.Rational(5, 2))
     and sp.expand((xd-he)**2 + (ge-ke-pe_unico)**2 - (ge-ke+pe_unico)**2) == 0,
     "inversa: concavidad hacia abajo e identidad de distancias con el foco pedido",
     en=("respuestas:inversa", r"La parábola abre hacia abajo"))

V.fin()
