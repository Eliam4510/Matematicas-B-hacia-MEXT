"""Verificación de MEXT 2020 · Sección 1 · Pregunta 2 (B2020-1-2).

La Solución sustituye y = f(x) y resuelve f(y) = y; los renglones con letras y con la sustitución
se cubren con comprobaciones explícitas (conjuntos solución exactos de SymPy). También: la
generalización (f(x) = (ax + b)/(cx − a) es su propia inversa), el producto directo M·M de la matriz de traza nula
(sin Cayley–Hamilton), el método directo (f(f(x)) = x a la vista, inyectividad) y el general (g(x) = x² − 2), la Trampa, la figura
y las tres prácticas con sus soluciones.

Uso:  python contenido/oficiales/B2020-1-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, y, u, v, t, a, b, c, d = V.simbolos("x y u v t a b c d")
filas = {r_["id"]: r_ for r_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
R = sp.S.Reals


def f(z):
    """f(x) = 1 + 1/(x − 1) del enunciado."""
    return 1 + 1 / (z - 1)


def sol(expr, var):
    """Soluciones reales de expr = 0 (conjunto exacto)."""
    return sp.solveset(expr, var, R)


def cero(expr):
    return sp.simplify(expr) == 0


def _it(fexpr, n):
    """n-ésima iterada de fexpr(x)."""
    r_ = x
    for _ in range(n):
        r_ = fexpr.subs(x, r_)
    return sp.expand(r_)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
V.ok(cero(f(x) - x / (x - 1)), "f(x) = 1 + 1/(x − 1) = x/(x − 1)",
     en=("solucion", "$f(x) = 1 + \\dfrac{1}{x - 1} = \\dfrac{x}{x - 1}$, con $x \\neq 1$"))
V.ok(sol(x / (x - 1) - 1, x) == sp.S.EmptySet and sp.simplify(x - (x - 1)) == 1 and sol(f(x) - 1, x) == sp.S.EmptySet,
     "f(x) = 1 no tiene solución: x/(x − 1) = 1 ⇔ x = x − 1, imposible (x − (x − 1) = 1 ≠ 0)",
     en=("solucion", "$f(x) = 1$ no tiene solución"))
V.ok(cero(f(f(x)) - f(y).subs(y, f(x))) and cero(f(y) - (1 + 1 / (y - 1))),
     "con y = f(x): f(f(x)) = f(y), y la ecuación es 1 + 1/(y − 1) = y",
     en=("solucion", "Sea $y = f(x)$. Entonces $f(f(x)) = f(y)$"))
V.ok(sol(1 / (y - 1) - (y - 1), y) == sol((y - 1)**2 - 1, y)
     and cero((f(y) - y) - (1 / (y - 1) - (y - 1)))
     and cero((1 / (y - 1) - (y - 1)) * (y - 1) - (1 - (y - 1)**2)),
     "1/(y − 1) = y − 1 ⇔ (y − 1)² = 1 (mismas soluciones; f(y) − y = 1/(y − 1) − (y − 1))",
     en=("solucion", "\\M{\\dfrac{1}{y - 1} = y - 1 \\iff (y - 1)^2 = 1}"))
V.ok(sol(f(y) - y, y) == sp.FiniteSet(0, 2) and sol((y - 1)**2 - 1, y) == sp.FiniteSet(0, 2)
     and sp.expand((y - 1)**2 - 1) == sp.expand(y * (y - 2)),
     "f(y) = y ⇔ (y − 1)² = 1 ⇔ y = 0 o y = 2",
     en=("solucion", "$y - 1 = 1$ o $y - 1 = -1$, de donde $y = 2$ o $y = 0$"))
V.ok(sp.solve(sp.Eq(x / (x - 1), y), x) == [y / (y - 1)]
     and cero(y * (x - 1) - x - (y * x - y - x)),
     "x/(x − 1) = y ⇔ x = y(x − 1) ⇔ x = y/(y − 1) (para y ≠ 1)",
     en=("solucion", "\\dfrac{x}{x - 1} = y \\iff x = y\\,(x - 1) \\iff x = \\dfrac{y}{y - 1}"))
V.ok(sp.Rational(0, 0 - 1) == 0 and sp.Rational(2, 2 - 1) == 2
     and (y / (y - 1)).subs(y, 0) == 0 and (y / (y - 1)).subs(y, 2) == 2 and cero(y / (y - 1) - f(y)),
     "y = 0 ⇒ x = 0/(0 − 1) = 0; y = 2 ⇒ x = 2/(2 − 1) = 2; y/(y − 1) = f(y)",
     en=("solucion", "$y = 0$: $x = \\dfrac{0}{0 - 1} = 0$"))
V.ok(0 != 1 and 2 != 1, "ambas soluciones son distintas de 1 (dominio de f)",
     en=("solucion", "$y = 2$: $x = \\dfrac{2}{2 - 1} = 2$"))
V.ok(f(0) == 0 and f(2) == 2 and f(f(0)) == f(0) and f(f(2)) == f(2),
     "comprobación: f(0) = 0, f(2) = 2, y f(f(x)) = f(x) en los dos casos",
     en=("solucion", "Comprobación: $f(0) = \\dfrac{0}{0 - 1} = 0$"))
V.clave([0, 2])
V.ok(float(V.fila["puntos"]) == 2 * float(V.fila["pts_por_casilla"]) == 10,
     "nota de la respuesta: 5 + 5 puntos = los 10 del problema")

# Figura de la solución (figuras/solucion.tex): ventana x, y ∈ [−1.6, 4.2]
V.ok(cero(sp.solve(sp.Eq((x - 1) * (y - 1), 1), y)[0] - f(x))
     and cero(((x - 1) * (y - 1)).subs({x: y, y: x}, simultaneous=True) - (x - 1) * (y - 1)),
     "pie de la figura: la gráfica de f es (x − 1)(y − 1) = 1, simétrica respecto de y = x")
V.ok(sol(f(x) - x, x) == sp.FiniteSet(0, 2) and f(0) == 0 and f(2) == 2,
     "pie de la figura: la gráfica corta a y = x en (0, 0) y (2, 2)")
q = sp.Rational
V.ok(f(q(42, 10)) == q(42, 32) and f(q(42, 32)) == q(42, 10) and abs(float(q(42, 32)) - 1.3125) < 1e-9
     and f(-q(16, 10)) == q(16, 26) and f(q(16, 26)) == -q(16, 10) and abs(float(q(16, 26)) - 0.6154) < 1e-4,
     "figura: las ramas llegan al borde: la derecha de x = 1.3125 (y = 4.2) a x = 4.2 (y = 1.3125); "
     "la izquierda de x = −1.6 (y = 0.6154) a x = 0.6154 (y = −1.6)")
V.ok(all(-1.6 <= p <= 4.2 for p in (0, 2, 1)) and f(q(34, 10)) < q(15, 10) < 3.4 and f(2) == 2,
     "figura: puntos y guías caben en la ventana; el rótulo f, en (3.4, 1.5), queda sobre la rama (f(3.4) = 1.4167 < 1.5) y bajo y = x")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
V.ok(cero(f(f(x)) - x) and cero(f(x) / (f(x) - 1) - x) and cero(f(x) - 1 - 1 / (x - 1)),
     "f es su propia inversa: f(f(x)) = f(x)/(f(x) − 1) = x")
V.ok(sp.solve(sp.Eq(f(x), y), x) == [y / (y - 1)] and cero(y / (y - 1) - f(y)),
     "texto: al despejar x en f(x) = y resulta x = y/(y − 1) = f(y)")
V.ok(sol(x / (x - 1) - x, x) == sp.FiniteSet(0, 2) and sp.expand(x * (x - 1) - x) == x**2 - 2 * x,
     "f(x) = x ⇔ x² − 2x = 0 (texto de la Generalización)")


def fg(z):
    return (a * z + b) / (c * z - a)


V.ok(cero(fg(fg(x)) - (a * (a * x + b) + b * (c * x - a)) / (c * (a * x + b) - a * (c * x - a)))
     and sp.expand(a * (a * x + b) + b * (c * x - a)) == sp.expand((a**2 + b * c) * x)
     and sp.expand(c * (a * x + b) - a * (c * x - a)) == a**2 + b * c
     and cero(fg(fg(x)) - x),
     "texto: f(f(x)) = [a(ax + b) + b(cx − a)]/[c(ax + b) − a(cx − a)] = (a² + bc)x/(a² + bc) = x")
V.ok(sp.expand((a * x + b) - x * (c * x - a)) == -(c * x**2 - 2 * a * x - b),
     "texto: f(x) = x ⇔ ax + b = x(cx − a) ⇔ cx² − 2ax − b = 0")
V.ok(fg(x).subs({a: 1, b: 0, c: 1}) == x / (x - 1)
     and sp.expand((c * x**2 - 2 * a * x - b).subs({a: 1, b: 0, c: 1})) == x**2 - 2 * x,
     "texto: el problema es el caso a = 1, b = 0, c = 1 (f(x) = x/(x − 1); cx² − 2ax − b = x² − 2x)")
# 2.2 La matemática detrás
M = sp.Matrix([[a, b], [c, d]])
I2 = sp.eye(2)
M0 = M.subs(d, -a)
V.ok(sp.expand(M0**2 - (a**2 + b * c) * I2) == sp.zeros(2, 2) and sp.expand(-(a * (-a) - b * c) - (a**2 + b * c)) == 0,
     "traza nula (d = −a): M² = −(ad − bc)I = (a² + bc)I")
M1 = sp.Matrix([[1, 0], [1, -1]])
V.ok(M1**2 == I2 and M1 == M.subs({a: 1, b: 0, c: 1, d: -1}),
     "problema: a = 1, b = 0, c = 1, d = −1 y M² = I")
p_, q_, r_, s_ = V.simbolos("p_ q_ r_ s_")
B_ = sp.Matrix([[p_, q_], [r_, s_]])
comp = sp.simplify(((a * ((p_ * x + q_) / (r_ * x + s_)) + b) / (c * ((p_ * x + q_) / (r_ * x + s_)) + d))
                   - ((M * B_)[0, 0] * x + (M * B_)[0, 1]) / ((M * B_)[1, 0] * x + (M * B_)[1, 1]))
V.ok(comp == 0, "componer las funciones equivale a multiplicar las matrices: f_M(f_B(x)) = f_{MB}(x)")
# Paso a paso de la traza nula: un renglón por paso lógico y la hipótesis a² + bc ≠ 0 explícita
V.ok(sp.expand((a * d - b * c).subs(d, -a) + (a**2 + b * c)) == 0
     and sp.expand(M0**2 - (a**2 + b * c) * I2) == sp.zeros(2, 2)
     and M0 * M0 == sp.Matrix([[a**2 + b * c, 0], [0, a**2 + b * c]]) * 1
     and sp.expand((M0 * M0)[0, 1]) == 0 and sp.expand((M0 * M0)[1, 0]) == 0,
     "traza nula: el producto directo M·M con d = −a es (a² + bc)I (sin invocar Cayley–Hamilton); det M = −(a² + bc)",
     en=[("solucion", "\\Ini{M^2}{= \\begin{pmatrix} a & b \\\\ c & -a \\end{pmatrix}\\begin{pmatrix} a & b \\\\ c & -a \\end{pmatrix}}"),
         ("solucion", "\\Sig{= \\begin{pmatrix} a^2 + bc & 0 \\\\ 0 & a^2 + bc \\end{pmatrix} = (a^2 + bc)\\,I}")])
M0c = M0**2
V.ok(sp.expand(M0c[0, 0] - (a**2 + b * c)) == 0 and sp.expand(M0c[0, 1]) == 0
     and sp.expand(M0c[1, 0]) == 0 and sp.expand(M0c[1, 1] - (a**2 + b * c)) == 0
     and sp.simplify(fg(fg(x)) - (M0c[0, 0] * x + M0c[0, 1]) / (M0c[1, 0] * x + M0c[1, 1])) == 0,
     "f(f(x)) es la función de M²: ((a² + bc)x + 0)/(0·x + a² + bc)",
     en=("solucion", "$f(f(x)) = \\bigl((a^2 + bc)\\,x + 0\\bigr)/\\bigl(0 \\cdot x + a^2 + bc\\bigr)$"))
V.ok(cero(fg(fg(x)) - x) and (a**2 + b * c).subs({a: 1, b: 0, c: 1}) == 1
     and cero(fg(fg(x)).subs({a: 1, b: 0, c: 1}) - x),
     "si a² + bc ≠ 0, f(f(x)) = x (simplificación válida); en el problema a² + bc = 1² + 0·1 = 1",
     en=("solucion", "Si $a^2 + bc \\neq 0$, $f(f(x)) = x$; en el problema, $a^2 + bc = 1$"))
fdeg = fg(x).subs({a: 1, b: -1, c: 1})
V.ok((a**2 + b * c).subs({a: 1, b: -1, c: 1}) == 0
     and sp.expand((a * x + b).subs({a: 1, b: -1}) - (x - 1)) == 0 and sp.expand((c * x - a).subs({a: 1, c: 1}) - (x - 1)) == 0
     and sp.simplify(fdeg) == 1 and M0.subs({a: 1, b: -1, c: 1}).det() == 0
     and sp.simplify(fdeg.subs(x, fdeg)) == 1 and sp.simplify(fdeg.subs(x, fdeg)) != x,
     "si a² + bc = 0, det M = 0 y f es constante: con a = 1, b = −1, c = 1, f(x) = (x − 1)/(x − 1) = 1 y f(f(x)) = 1 ≠ x",
     en=("solucion", "Si $a^2 + bc = 0$, con $a = 1$, $b = -1$, $c = 1$"))
V.ok(sp.expand(M0.det() + (a**2 + b * c)) == 0
     and sp.Matrix([[a, b], [c, -a]]).subs({a: 1, b: -1, c: 1}).rank() == 1,
     "det M = −(a² + bc): a² + bc = 0 ⇔ det M = 0 (filas proporcionales, f constante donde está definida)")
V.ok(cero(fg(fg(x)) * (a**2 + b * c) - (a**2 + b * c) * x),
     "regla 3 de «Lo que te llevas»: f(f(x))·(a² + bc) = (a² + bc)x, así que f(f(x)) = x exige a² + bc ≠ 0; "
     "con a² + bc = 0, f es constante (caso a = 1, b = −1, c = 1)")
V.ok(cero(sp.solve(sp.Eq((x - 1) * (y - 1), 1), y)[0] - f(x))
     and cero(((x - 1) * (y - 1)).subs({x: y, y: x}, simultaneous=True) - (x - 1) * (y - 1)),
     "texto: (x − 1)(y − 1) = 1 no cambia al intercambiar x e y")
# 2.3 Método directo y método general
V.ok(sp.expand(u * (v - 1) - v * (u - 1)) == v - u
     and cero(u / (u - 1) - v / (v - 1) - (v - u) / ((u - 1) * (v - 1))),
     "inyectividad: f(u) = f(v) ⇔ u(v − 1) = v(u − 1) ⇔ u = v",
     en=("solucion", "$f(u) = f(v) \\iff u\\,(v - 1) = v\\,(u - 1) \\iff u = v$"))
V.ok(sol(f(x) - x, x) == sol(f(f(x)) - f(x), x) == sp.FiniteSet(0, 2),
     "con f inyectiva, f(f(x)) = f(x) ⇔ f(x) = x (mismo conjunto {0, 2})",
     en=("solucion", "y $f(f(x)) = f(x)$ da $f(x) = x$"))
V.ok(sol(x / (x - 1) - x, x) == sp.FiniteSet(0, 2) and sp.expand(x * (x - 1) - x) == sp.expand(x * (x - 2)),
     "x/(x − 1) = x ⇔ x(x − 2) = 0",
     en=("solucion", "\\M{\\dfrac{x}{x - 1} = x \\iff x\\,(x - 2) = 0}"))
V.ok(sp.FiniteSet(0, 2) == sol(x * (x - 2), x), "método directo: x(x − 2) = 0 ⇔ x = 0 o x = 2")


def g(z):
    return z**2 - 2


V.ok(sol(g(y) - y, y) == sp.FiniteSet(2, -1) and sp.expand((y - 2) * (y + 1)) == y**2 - y - 2
     and sol(g(x) - 2, x) == sp.FiniteSet(2, -2) and sol(g(x) + 1, x) == sp.FiniteSet(1, -1)
     and sol(g(g(x)) - g(x), x) == sp.FiniteSet(-2, -1, 1, 2) and sol(g(x) - x, x) == sp.FiniteSet(2, -1),
     "texto: con g(x) = x² − 2, g(y) = y da y = 2 o −1; g(x) = 2 da ±2; g(x) = −1 da ±1; cuatro soluciones, y g(x) = x solo 2 y −1")
V.ok(g(2) == g(-2) == 2, "g no es inyectiva: g(−2) = g(2)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
# Trampa: dividir entre x en x = f(x) pierde x = 0; o tomar solo y − 1 = 1 en (y − 1)² = 1
V.ok(sp.expand(x - x * (x - 1)) == sp.expand(-x * (x - 2))                  # x = x(x − 1) ⇔ x(x − 2) = 0
     and sol(x - x * (x - 1), x) == sp.FiniteSet(0, 2)
     and sol(1 - (x - 1), x) == sp.FiniteSet(2)                              # tras dividir entre x: 1 = x − 1
     and f(0) == 0 and f(f(0)) == f(0)
     and sol((y - 1)**2 - 1, y) == sp.FiniteSet(0, 2) and sol(y - 1 - 1, y) == sp.FiniteSet(2)
     and f(y).subs(y, 2) == 2 and sol(f(x) - 2, x) == sp.FiniteSet(2),
     "Trampa: x = x(x − 1) tiene las raíces 0 y 2; dividir entre x (supone x ≠ 0) deja 1 = x − 1 y solo x = 2, y se pierde x = 0 "
     "(f(0) = 0 y f(f(0)) = f(0)); igual, tomar solo y − 1 = 1 en (y − 1)² = 1 deja y = 2 (x = 2) y pierde y = 0")

# Método directo (f(f(x)) = x a la vista) y remisiones
V.ok(cero(f(x) - 1 - 1 / (x - 1)) and cero(1 + 1 / (f(x) - 1) - x) and cero(f(f(x)) - x)
     and sol(f(f(x)) - f(x), x) == sol(x - f(x), x) == sp.FiniteSet(0, 2),
     "método directo: f(x) − 1 = 1/(x − 1), f(f(x)) = 1 + 1/(f(x) − 1) = 1 + (x − 1) = x; la ecuación es x = f(x), con soluciones 0 y 2",
     en=("solucion", "$f(x) - 1 = \\dfrac{1}{x - 1}$, de donde $f(f(x)) = 1 + \\dfrac{1}{f(x) - 1} = 1 + (x - 1) = x$"))
# Generalización: f(x) = y = f(y) con f inyectiva obliga a x = y; remisiones
V.ok(sol(f(x) - f(y), x) == sp.FiniteSet(y) and cero(y / (y - 1) - f(y))
     and sp.simplify(f(u) - f(v) + (u - v) / ((u - 1) * (v - 1))) == 0,
     "texto: f(x) = f(y) con f inyectiva obliga a x = y (f(u) − f(v) = −(u − v)/((u − 1)(v − 1))), y x = y/(y − 1) = f(y)")
ff = V.simbolos("m k")
m_, k_ = ff
f_lin = m_ * x + k_
x_fix = sp.solve(sp.Eq(f_lin, x), x)[0]
tex_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
V.ok(cero(f_lin.subs(x, x_fix) - x_fix) and all(cero(_it(f_lin, n).subs(x, x_fix) - x_fix) for n in range(1, 6))
     and "f^{n}(x) = f(f^{n-1}(x))" in filas["B2016-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and "f(x) = ax + b" in filas["B2016-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and r"reaparece al iterar $f(x) = mx + k$ en \VerProblema{B2016-3}" in tex_sol
     and "k/(1 - m)" not in tex_sol and "límite de $f^n" not in tex_sol,
     "texto: B2016-3 itera f(x) = ax + b y el punto fijo de f queda fijo en cada iterada; la remisión da solo la idea, sin el límite ni su fórmula")
V.ok("for every" not in filas["B2014-1-3"]["enunciado"] and "f(g(x)) = x" in filas["B2014-1-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and filas["B2014-1-3"]["clave"] == "-1",
     "texto: MEXT 2014 · 1-(3) es f(g(x)) = x (g = f⁻¹, clave −1); aquí g = f")
# Regla 3: forma reconocible f(x) = h + k/(x − h) con k ≠ 0
hh, kk = V.simbolos("hh kk")
fhk = hh + kk / (x - hh)
V.ok(cero(fhk - hh - kk / (x - hh)) and cero(fhk.subs(x, fhk) - x)
     and sp.expand((hh**2 + (kk - hh**2) * 1) - kk) == 0                     # a = h, b = k − h², c = 1: a² + bc = k
     and cero(fg(x).subs({a: hh, b: kk - hh**2, c: 1}) - fhk)
     and cero(fhk.subs({hh: 1, kk: 1}) - f(x)) and cero(fhk.subs({hh: 3, kk: 4}) - (3 + 4 / (x - 3))),
     "regla 3: f(x) = h + k/(x − h) (k ≠ 0) cumple f(f(x)) = x porque f(x) − h = k/(x − h); es el caso a = h, b = k − h², c = 1 "
     "(a² + bc = k ≠ 0); el problema es h = k = 1 y la gemela, h = 3, k = 4")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================


# Gemela: f(x) = 3 + 4/(x − 3)
def fa(z):
    return 3 + 4 / (z - 3)


V.ok(cero(fa(x) - (3 * x - 5) / (x - 3)),
     "gemela: f(x) = 3 + 4/(x − 3) = (3x − 5)/(x − 3)",
     en=("respuestas", "$f(x) = 3 + \\dfrac{4}{x - 3} = \\dfrac{3x - 5}{x - 3}$, con $x \\neq 3$"))
V.ok(sol(fa(x) - 3, x) == sp.S.EmptySet and sol(4 / (x - 3), x) == sp.S.EmptySet,
     "gemela: f(x) = 3 no tiene solución (4/(x − 3) = 0 es imposible)",
     en=("respuestas", "$f(x) = 3$ no tiene solución"))
V.ok(sol(fa(y) - y, y) == sol((y - 3)**2 - 4, y) == sp.FiniteSet(1, 5)
     and cero((fa(y) - y) * (y - 3) + (y - 3)**2 - 4),
     "gemela: 3 + 4/(y − 3) = y ⇔ (y − 3)² = 4",
     en=("respuestas", "\\M{3 + \\dfrac{4}{y - 3} = y \\iff (y - 3)^2 = 4}"))
V.ok(sol((y - 3)**2 - 4, y) == sp.FiniteSet(5, 1) and 5 - 3 == 2 and 1 - 3 == -2,
     "gemela: y − 3 = ±2 ⇒ y = 5 o y = 1",
     en=("respuestas", "$y - 3 = 2$ o $y - 3 = -2$, de donde $y = 5$ o $y = 1$"))
V.ok(sp.solve(sp.Eq((3 * x - 5) / (x - 3), y), x) == [(3 * y - 5) / (y - 3)],
     "gemela: (3x − 5)/(x − 3) = y ⇔ x = (3y − 5)/(y − 3)",
     en=("respuestas", "\\M{\\dfrac{3x - 5}{x - 3} = y \\iff x = \\dfrac{3y - 5}{y - 3}}"))
V.ok(q(15 - 5, 5 - 3) == 5 and q(3 - 5, 1 - 3) == 1,
     "gemela: y = 5 ⇒ x = 5; y = 1 ⇒ x = 1",
     en=[("respuestas", "$y = 5$: $x = \\dfrac{15 - 5}{5 - 3} = 5$"), ("respuestas", "$y = 1$: $x = \\dfrac{3 - 5}{1 - 3} = 1$")])
V.ok(fa(5) == 5 and fa(1) == 1 and fa(fa(5)) == fa(5) and fa(fa(1)) == fa(1) and sol(fa(fa(x)) - fa(x), x) == sp.FiniteSet(1, 5),
     "gemela: f(5) = 5 y f(1) = 1; f(f(x)) = f(x) tiene exactamente las soluciones 1 y 5",
     en=("respuestas", "Comprobación: $f(5) = \\dfrac{15 - 5}{5 - 3} = 5$"))
V.ok(cero(fa(fa(x)) - x) and 3 + (-3) == 0,
     "gemela: f tiene traza 3 + (−3) = 0 y f(f(x)) = x (la misma estructura que el oficial)")
V.ok(sp.FiniteSet(1, 5) != sp.FiniteSet(0, 2), "gemela: la respuesta (1, 5) es distinta de la del oficial (0, 2)")
V.ok(sol(fa(fa(x)) - fa(x), x) == sp.FiniteSet(1, 5) and 3 not in sp.FiniteSet(1, 5),
     "gemela: las soluciones 1 y 5 son distintas del valor excluido x = 3")


# Variación: f(x) = x² − x − 3
def fv(z):
    return z**2 - z - 3


V.ok(sp.expand(fv(y) - y - (y**2 - 2 * y - 3)) == 0,
     "variación: f(y) = y ⇔ y² − y − 3 = y ⇔ y² − 2y − 3 = 0",
     en=("respuestas", "\\M{y^2 - y - 3 = y \\iff y^2 - 2y - 3 = 0}"))
V.ok(sp.expand((y - 3) * (y + 1)) == y**2 - 2 * y - 3 and sol(y**2 - 2 * y - 3, y) == sp.FiniteSet(3, -1),
     "variación: y² − 2y − 3 = (y − 3)(y + 1); y = 3 o y = −1",
     en=("respuestas", "\\M{y^2 - 2y - 3 = (y - 3)(y + 1) = 0}"))
V.ok(sp.expand(fv(x) - 3 - (x - 3) * (x + 2)) == 0 and sol(fv(x) - 3, x) == sp.FiniteSet(3, -2),
     "variación: f(x) = 3 ⇔ x² − x − 6 = (x − 3)(x + 2) = 0; x = 3 o x = −2",
     en=("respuestas", "\\M{x^2 - x - 6 = (x - 3)(x + 2) = 0}"))
V.ok(sp.expand(fv(x) + 1 - (x - 2) * (x + 1)) == 0 and sol(fv(x) + 1, x) == sp.FiniteSet(2, -1),
     "variación: f(x) = −1 ⇔ x² − x − 2 = (x − 2)(x + 1) = 0; x = 2 o x = −1",
     en=("respuestas", "\\M{x^2 - x - 2 = (x - 2)(x + 1) = 0}"))
V.ok(sol(fv(fv(x)) - fv(x), x) == sp.FiniteSet(-2, -1, 2, 3)
     and sp.Poly(sp.expand(fv(fv(x)) - fv(x)), x).degree() == 4
     and sp.expand(fv(fv(x)) - fv(x) - (x - 3) * (x + 2) * (x - 2) * (x + 1)) == 0,
     "variación: f(f(x)) = f(x) tiene exactamente las soluciones −2, −1, 2, 3 (grado 4)",
     en=("respuestas", "Soluciones: $x \\in \\{-2, -1, 2, 3\\}$"))
V.ok(fv(3) == 3 and fv(-1) == -1 and fv(-2) == 3 and fv(2) == -1
     and sol(fv(x) - x, x) == sp.FiniteSet(-1, 3),
     "variación: f(3) = 3, f(−1) = −1; f(−2) = 3 y f(2) = −1; solo −1 y 3 cumplen f(x) = x",
     en=("respuestas", "$f(3) = 3$ y $f(-1) = -1$; en cambio"))
V.ok(fv(fv(-2)) == fv(3) == 3 == fv(-2) and fv(fv(2)) == fv(-1) == -1 == fv(2),
     "variación: f(f(−2)) = f(3) = 3 = f(−2) y f(f(2)) = f(−1) = −1 = f(2)",
     en=("respuestas", "Comprobación: $f(f(-2)) = f(3) = 3 = f(-2)$"))
V.ok(fv(-2) == fv(3) == 3 and fv(-2) != -2 and fv(2) != 2 and sol(fv(x) - x, x) == sp.FiniteSet(-1, 3),
     "variación, «Si se obtuvo −1 y 3»: f no es inyectiva (f(−2) = f(3)); se pierden x = −2 y x = 2")
V.ok(sp.FiniteSet(-2, -1, 2, 3) != sp.FiniteSet(0, 2), "variación: la respuesta no es la del oficial")


# Transferencia: f(x) = √(x + 6)
def ft(z):
    return sp.sqrt(z + 6)


V.ok(sp.solve_univariate_inequality(x + 6 >= 0, x, relational=False) == sp.Interval(-6, sp.oo),
     "transferencia: dominio x + 6 ≥ 0 ⇔ x ≥ −6",
     en=("respuestas", "Dominio: $x + 6 \\ge 0$, es decir, $x \\ge -6$"))
V.ok(sol(ft(y) - y, y) == sp.FiniteSet(3)
     and sol(y + 6 - y**2, y) == sp.FiniteSet(3, -2) and [r for r in sol(y + 6 - y**2, y) if r >= 0] == [3],
     "transferencia: √(y + 6) = y ⇔ y + 6 = y² y y ≥ 0 (solo y = 3)",
     en=("respuestas", "\\M{\\sqrt{y + 6} = y \\iff y + 6 = y^2 \\ \\text{y}\\ y \\ge 0}"))
V.ok(sp.expand((y - 3) * (y + 2)) == y**2 - y - 6 and sol(y**2 - y - 6, y) == sp.FiniteSet(3, -2),
     "transferencia: y² − y − 6 = (y − 3)(y + 2); y = 3 o y = −2",
     en=("respuestas", "\\M{y^2 - y - 6 = (y - 3)(y + 2) = 0}"))
V.ok(-2 < 0 and sp.sqrt(-2 + 6) == 2 and sp.sqrt(-2 + 6) != -2, "transferencia: y = −2 < 0 se descarta (√4 = 2 ≠ −2)",
     en=("respuestas", "$y = -2 < 0$: se descarta"))
V.ok(sol(ft(x) - 3, x) == sp.FiniteSet(3) and sol(x + 6 - 9, x) == sp.FiniteSet(3) and 3 > 0,
     "transferencia: √(x + 6) = 3 ⇔ x + 6 = 9 ⇔ x = 3",
     en=("respuestas", "\\M{\\sqrt{x + 6} = 3 \\iff x + 6 = 9 \\iff x = 3}"))
V.ok(ft(3) == 3 and ft(ft(3)) == ft(3) and sol(ft(ft(x)) - ft(x), x) == sp.FiniteSet(3),
     "transferencia: f(3) = 3 y f(f(x)) = f(x) tiene como única solución x = 3",
     en=("respuestas", "Comprobación: $f(3) = \\sqrt{9} = 3$"))
V.ok(ft(-2) == 2 and ft(ft(-2)) == sp.sqrt(8) and sp.sqrt(8) != 2,
     "transferencia, «Si se obtuvo −2»: f(−2) = 2 y f(f(−2)) = √8 ≠ 2")
V.ok(sp.FiniteSet(3) != sp.FiniteSet(0, 2), "transferencia: la respuesta x = 3 no es la del oficial")
V.ok(sp.diff(ft(x), x).subs(x, 0) > 0 and sp.simplify(sp.diff(ft(x), x) - 1 / (2 * sp.sqrt(x + 6))) == 0
     and sp.expand(x**2 - (x + 6)) == x**2 - x - 6 and sp.factor(x**2 - x - 6) == (x - 3) * (x + 2)
     and [r for r in sol(x**2 - x - 6, x) if r >= 0] == [3] and sol(ft(ft(x)) - ft(x), x) == sol(ft(x) - x, x) == sp.FiniteSet(3),
     "transferencia: f(x) = √(x + 6) es creciente (f′ = 1/(2√(x + 6)) > 0), luego inyectiva; cancelar da √(x + 6) = x, x ≥ 0 ⇔ x² − x − 6 = 0 y x = 3",
     en=("respuestas", "Con $f$ creciente, y por tanto inyectiva, vale también cancelar"))

# =============================================================================================
# 6. Prácticas adicionales (ESTANDAR §4.5): combinada (d) e inversa (e)
# =============================================================================================
Qr = sp.Rational
k, = V.simbolos("k")
I_ = sp.Interval


def f9(z):
    """f(x) = 1 + 9/(x − 1) de la combinada."""
    return 1 + sp.Integer(9) / (z - 1)


def fk(z, kv=k):
    """f(x) = 1 + k/(x − 1) de la inversa."""
    return 1 + sp.sympify(kv) / (z - 1)


def desig(expr, dom=R):
    """Conjunto de x reales con expr > 0."""
    return sp.solve_univariate_inequality(sp.simplify(expr) > 0, x, relational=False, domain=dom)


# ---- Combinada: f(f(x)) > f(x) con f = 1 + 9/(x − 1) (ALG.COMP con CUA.DESIG) -------------------
sol_comb = sp.Union(I_.open(-2, 1), I_.open(4, sp.oo))
V.ok(sol(f9(x) - 1, x) == sp.S.EmptySet and cero(f9(x) - 1 - 9 / (x - 1)),
     "combinada: f(x) = 1 + 9/(x − 1) nunca vale 1 (9/(x − 1) = 0 es imposible), así que f(y) está definida",
     en=("respuestas:combinada", r"nunca vale $1$"))
dif_y = cero(f9(y) - (1 + 9 / (y - 1))) and cero(f9(f9(x)) - f9(y).subs(y, f9(x)))
V.ok(dif_y and sp.solve_univariate_inequality(f9(y) - y > 0, y, relational=False, domain=R) == sp.Union(I_.open(-sp.oo, -2), I_.open(1, 4)),
     "combinada: f(f(x)) = f(y) con y = f(x); f(y) > y ⇔ y < −2 o 1 < y < 4 (y ≠ 1)",
     en=("respuestas:combinada", r"Con $y = f(x)$: \M{f(f(x)) > f(x)"))
V.ok(cero(9 / u - u - (9 - u**2) / u) and cero(f9(y).subs(y, u + 1) - y.subs(y, u + 1) - (9 / u - u))
     and sp.solve_univariate_inequality((9 - u**2) / u > 0, u, relational=False, domain=R) == sp.Union(I_.open(-sp.oo, -3), I_.open(0, 3)),
     "combinada: con u = y − 1, f(y) − y = 9/u − u = (9 − u²)/u, y su signo positivo es u < −3 o 0 < u < 3",
     en=("respuestas:combinada", r"Con $u = y - 1 \neq 0$"))
V.ok(sp.solve_univariate_inequality(9 - u**2 > 0, u, relational=False, domain=I_.open(0, sp.oo)) == I_.open(0, 3)
     and sp.solve_univariate_inequality(9 - u**2 > 0, u, relational=False, domain=R) == I_.open(-3, 3),
     "combinada: con u > 0, (9 − u²)/u > 0 ⇔ 9 − u² > 0 ⇔ −3 < u < 3, es decir, 0 < u < 3",
     en=("respuestas:combinada", r"Si $u > 0$, el cociente"))
V.ok(sp.solve_univariate_inequality(9 - u**2 < 0, u, relational=False, domain=I_.open(-sp.oo, 0)) == I_.open(-sp.oo, -3)
     and sp.solve_univariate_inequality(9 - u**2 < 0, u, relational=False, domain=R) == sp.Union(I_.open(-sp.oo, -3), I_.open(3, sp.oo)),
     "combinada: con u < 0, (9 − u²)/u > 0 ⇔ 9 − u² < 0 ⇔ u < −3 o u > 3, es decir, u < −3",
     en=("respuestas:combinada", r"Si $u < 0$, el cociente"))
V.ok(sp.Union(I_.open(0, 3), I_.open(-sp.oo, -3)) == sp.solve_univariate_inequality((9 - u**2) / u > 0, u, relational=False, domain=R),
     "combinada: la solución en u es 0 < u < 3 o u < −3",
     en=("respuestas:combinada", r"En $u$: $0 < u < 3$"))
V.ok(cero(f9(x) - 1 - 9 / (x - 1)),
     "combinada: u = y − 1 = f(x) − 1 = 9/(x − 1)",
     en=("respuestas:combinada", r"\M{u = y - 1 = f(x) - 1 = \dfrac{9}{x - 1}}"))
V.ok(sp.solve_univariate_inequality(sp.simplify(3 - 9 / (x - 1)) > 0, x, relational=False, domain=I_.open(1, sp.oo)) == I_.open(4, sp.oo)
     and desig(9 / (x - 1)) == I_.open(1, sp.oo)
     and sp.solve_univariate_inequality(9 - 3 * (x - 1) < 0, x, relational=False, domain=R) == I_.open(4, sp.oo)
     and all(0 < 9 / (sp.Integer(xv) - 1) < 3 for xv in (5, 6, 10)) and not any(0 < 9 / (sp.Integer(xv) - 1) < 3 for xv in (2, 3, 4, 0, -2)),
     "combinada: 0 < 9/(x − 1) < 3 ⇔ x − 1 > 0 y 9 < 3(x − 1) ⇔ x > 4",
     en=("respuestas:combinada", r"Si $0 < \frac{9}{x - 1} < 3$"))
V.ok(sp.solve_univariate_inequality(sp.simplify(-3 - 9 / (x - 1)) > 0, x, relational=False, domain=I_.open(-sp.oo, 1)) == I_.open(-2, 1)
     and sp.solve_univariate_inequality(9 + 3 * (x - 1) > 0, x, relational=False, domain=R) == I_.open(-2, sp.oo)
     and all(9 / (xv - 1) < -3 for xv in (Qr(-3, 2), 0, Qr(1, 2))) and not any(9 / (sp.Integer(xv) - 1) < -3 for xv in (-2, -3, -5)),
     "combinada: 9/(x − 1) < −3 ⇔ x − 1 < 0 y 9 > −3(x − 1) ⇔ −2 < x < 1",
     en=("respuestas:combinada", r"Si $\frac{9}{x - 1} < -3$"))
rac = sp.simplify(f9(f9(x)) - f9(x))
V.ok(desig(rac) == sol_comb and 1 not in sol_comb
     and sp.solve_univariate_inequality(f9(f9(x)) - f9(x) > 0, x, relational=False, domain=R) == sol_comb,
     "combinada: f(f(x)) > f(x) ⇔ −2 < x < 1 o x > 4 (comprobado directamente sobre el cociente f(f(x)) − f(x))",
     en=("respuestas:combinada", r"Solución: $-2 < x < 1$ o $x > 4$"))
V.ok(f9(0) == -8 and f9(-8) == 0 > -8 and f9(5) == Qr(13, 4) and f9(Qr(13, 4)) == 5 > Qr(13, 4) and 0 in sol_comb and 5 in sol_comb,
     "combinada: x = 0 y x = 5 cumplen f(f(x)) > f(x): f(f(0)) = 0 > −8 = f(0) y f(f(5)) = 5 > 13/4 = f(5)",
     en=("respuestas:combinada", r"Comprobación: $f(0) = -8$"))
V.ok(f9(2) == 10 and f9(10) == 2 and f9(f9(2)) == 2 < 10 and 2 not in sol_comb and f9(f9(2)) < f9(2),
     "combinada: x = 2 no cumple: f(f(2)) = 2 < 10 = f(2)",
     en=("respuestas:combinada", r"En cambio, $f(2) = 10$"))
# Las dos mitades hacen falta: la desigualdad en y no es la respuesta en x, y los extremos son las soluciones de f(f(x)) = f(x)
sol_y = sp.Union(I_.open(-sp.oo, -2), I_.open(1, 4))
V.ok(sol_y != sol_comb and sol(f9(f9(x)) - f9(x), x) == sp.FiniteSet(-2, 4)
     and sol(sp.denom(sp.together(rac)), x) == sp.FiniteSet(1)
     and sol_comb.boundary == sp.FiniteSet(-2, 1, 4),
     "combinada: la solución en y no es la solución en x; los extremos −2 y 4 son las soluciones de f(f(x)) = f(x) (el problema con 9 en lugar de 1) y el otro punto de corte, 1, es el valor excluido")
V.ok(sp.solve_univariate_inequality(9 + 3 * (x - 1) < 0, x, relational=False, domain=R) == I_.open(-sp.oo, -2)
     and f9(-3) == Qr(-5, 4) and f9(Qr(-5, 4)) == -3 < Qr(-5, 4) and -3 not in sol_comb
     and sp.Union(I_.open(-sp.oo, -2), I_.open(4, sp.oo)) != sol_comb,
     "combinada, «Si se obtuvo x < −2 o x > 4»: 9 < −3(x − 1) ⇔ x < −2 (sin invertir); x = −3 no cumple: f(f(−3)) = −3 < −5/4 = f(−3)")
V.ok(sol_comb != sp.FiniteSet(0, 2) and sol_comb != sp.FiniteSet(1, 5), "combinada: la respuesta no es la del oficial (0, 2) ni la de la gemela (1, 5)")

# ---- Inversa: f(x) = 1 + k/(x − 1), f(f(x)) = f(x) (ALG.COMP) ------------------------------------
V.ok(all(sol(fk(x, kv) - 1, x) == sp.S.EmptySet for kv in (Qr(1, 2), 1, 4, 25, -1, -9)),
     "inversa: con k ≠ 0, f(x) ≠ 1 para todo x ≠ 1 (k/(x − 1) = 0 es imposible)",
     en=("respuestas:inversa", r"Si $k \neq 0$, $f(x) \neq 1$"))
V.ok(cero(fk(u) - fk(v) - k * (v - u) / ((u - 1) * (v - 1)))
     and all(sol(fk(x, kv) - fk(Qr(7, 3), kv), x) == sp.FiniteSet(Qr(7, 3)) for kv in (Qr(1, 2), 1, 4, 25, -1, -9)),
     "inversa: f es inyectiva si k ≠ 0: f(u) − f(v) = k(v − u)/((u − 1)(v − 1)) y f(x) = f(7/3) solo en x = 7/3 (malla de valores de k)",
     en=("respuestas:inversa", r"$f$ es inyectiva"))
mallak = (Qr(1, 4), Qr(1, 2), 1, 2, 4, 9, 16, 25, -1, -4, -9)
V.ok(all(sol(fk(fk(x, kv), kv) - fk(x, kv), x) == sol(fk(x, kv) - x, x) for kv in mallak),
     "inversa: con k ≠ 0, f(f(x)) = f(x) y f(x) = x tienen las mismas soluciones reales (malla de 11 valores de k)",
     en=("respuestas:inversa", r"Por tanto, $f(f(x)) = f(x) \iff f(x) = x$"))
V.ok(sp.simplify((fk(x) - x) * (x - 1) - (k - (x - 1)**2)) == 0
     and all(sol(fk(x, kv) - x, x) == sol((x - 1)**2 - kv, x) for kv in mallak),
     "inversa: (f(x) − x)(x − 1) = k − (x − 1)², de modo que f(x) = x ⇔ (x − 1)² = k",
     en=("respuestas:inversa", r"\M{f(x) = x \iff 1 + \dfrac{k}{x - 1} = x \iff (x - 1)^2 = k}"))
V.ok(sp.solve(sp.Eq((6 - 1)**2, k), k) == [25]
     and [kv for kv in mallak + (Qr(3, 7),) if 6 in sol(fk(fk(x, kv), kv) - fk(x, kv), x)] == [25],
     "inversa (1): con x = 6, (6 − 1)² = k da k = 25 (en la malla de valores de k, solo k = 25 tiene a 6 como solución)",
     en=("respuestas:inversa", r"(1) Con $x = 6$: $(6 - 1)^2 = k$"))
V.ok(sp.solve((x - 1)**2 - 25, x) == [-4, 6] and sol(fk(fk(x, 25), 25) - fk(x, 25), x) == sp.FiniteSet(-4, 6),
     "inversa (1): (x − 1)² = 25 ⇔ x = 6 o x = −4; con k = 25, f(f(x)) = f(x) tiene exactamente esas dos soluciones",
     en=("respuestas:inversa", r"\M{(x - 1)^2 = 25}, de donde"))
V.ok(sol(fk(fk(x, 25), 25) - fk(x, 25), x) - sp.FiniteSet(6) == sp.FiniteSet(-4) and -4 != 1 and 6 != 1,
     "inversa (1): la otra solución es −4 (distinta de 1: está en el dominio)",
     en=("respuestas:inversa", r"La otra solución es $x = -4$"))
V.ok(fk(6, 25) == 6 == 1 + Qr(25, 5) and fk(-4, 25) == -4 == 1 + Qr(25, -5)
     and fk(fk(6, 25), 25) == fk(6, 25) and fk(fk(-4, 25), 25) == fk(-4, 25),
     "inversa (1): comprobación, f(6) = 1 + 25/5 = 6 y f(−4) = 1 + 25/(−5) = −4",
     en=("respuestas:inversa", r"Comprobación: \M{f(6) = 1 + \dfrac{25}{5} = 6}"))
V.ok(all(sol(fk(fk(x, kv), kv) - fk(x, kv), x) == sp.FiniteSet(1 - sp.sqrt(kv), 1 + sp.sqrt(kv)) and 1 - sp.sqrt(kv) != 1 + sp.sqrt(kv)
         and 1 not in sp.FiniteSet(1 - sp.sqrt(kv), 1 + sp.sqrt(kv)) for kv in (Qr(1, 4), Qr(1, 2), 1, 2, 4, 9, 16, 25)),
     "inversa (2): con k > 0 las soluciones son 1 − √k y 1 + √k, distintas entre sí y de 1 (8 valores de k)",
     en=("respuestas:inversa", r"(2) Si $k > 0$"))
V.ok(all(sol(fk(fk(x, kv), kv) - fk(x, kv), x) == sp.S.EmptySet and sol((x - 1)**2 - kv, x) == sp.S.EmptySet for kv in (Qr(-1, 4), -1, -4, -9)),
     "inversa (2): con k < 0, (x − 1)² = k no tiene solución real y f(f(x)) = f(x) no tiene ninguna (4 valores de k)",
     en=("respuestas:inversa", r"Si $k < 0$"))
V.ok(sp.simplify(fk(x, 0)) == 1 and sp.solve((x - 1)**2, x) == [1],
     "inversa (2): con k = 0, f(x) = 1 para todo x ≠ 1, así que f(f(x)) = f(1), fuera del dominio; (x − 1)² = 0 daría x = 1, excluido",
     en=("respuestas:inversa", r"Si $k = 0$"))
cuenta_soluciones = {kv: len(sol(fk(fk(x, kv), kv) - fk(x, kv), x)) for kv in (Qr(1, 4), 1, 4, 25, -Qr(1, 4), -1, -9)}
V.ok(cuenta_soluciones == {Qr(1, 4): 2, 1: 2, 4: 2, 25: 2, -Qr(1, 4): 0, -1: 0, -9: 0},
     "inversa (2): el número de soluciones es 2 con k > 0 y 0 con k < 0 (y con k = 0 la ecuación no está definida): nunca una sola")
V.ok(sol((x - 1)**2, x) == sp.FiniteSet(1),
     "inversa, «Si se obtuvo una sola solución con k = 0»: (x − 1)² = 0 da x = 1, que no pertenece al dominio de f")

# Ninguna respuesta de las prácticas adicionales coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"-2", "4"},                 # extremos de la solución (el valor excluido 1 no es respuesta aparte)
    "inversa (1)": {"25", "-4"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
