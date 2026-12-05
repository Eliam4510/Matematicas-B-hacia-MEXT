"""Verificación de MEXT 2018 · Sección 1 · Pregunta 1 (B2018-1-1).

La desigualdad entre las medias se comprueba con la identidad exacta que la demuestra,
(a + b)/2 − √(ab) = (√a − √b)²/2, para símbolos positivos; las condiciones de igualdad, resolviendo
la ecuación con SymPy; los renglones con letras sueltas (c, k, a, b, t), con comprobaciones
explícitas. También: figura, prácticas con sus soluciones y las citas a otros problemas.

Uso:  python contenido/oficiales/B2018-1-1/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, y = sp.symbols("x y", positive=True)
a, b, c, t = sp.symbols("a b c t", positive=True)
kk = sp.Symbol("kk", positive=True)
Y = sp.Symbol("Y", positive=True)
k, X = V.simbolos("k X")           # k y X reales (X: abscisa genérica)
R = sp.S.Reals
r2 = sp.sqrt(2)
mitad = sp.Rational(1, 2)
tercio = sp.Rational(1, 3)


def medias(p, q):
    """(p + q)/2 − √(pq) − (√p − √q)²/2 = 0 para p, q > 0: la identidad que demuestra AM-GM."""
    return sp.simplify((p + q) / 2 - sp.sqrt(p * q) - (sp.sqrt(p) - sp.sqrt(q))**2 / 2) == 0


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(medias(x, 3 * y) and sp.solve(sp.sqrt(x) - sp.sqrt(3 * y), x) == [3 * y],
     "medias con a = x y b = 3y (x, y > 0): (x + 3y)/2 − √(3xy) = (√x − √(3y))²/2 ≥ 0, y vale 0 solo si x = 3y",
     en=[("solucion", "Los términos $x$ y $3y$ de la suma"), ("solucion", "la igualdad entre las medias exige")])
V.ok(sp.sqrt(1) == 1 and all(sp.sqrt(v**2) == v for v in (1, 2))
     and all((1 >= 3 * p * q) == (p * q <= tercio) for p in (tercio, mitad, 1, 2) for q in (tercio, mitad, 1, 2)),
     "1 ≥ √(3xy) ⇔ 1 ≥ 3xy ⇔ 0 < xy ≤ 1/3 ⇒ 1/(xy) ≥ 3 (cuadrado de lados no negativos; inverso de positivos)",
     en=("solucion", "1 \\ge 3xy \\iff 0 < xy \\le \\dfrac{1}{3} \\implies \\dfrac{1}{xy} \\ge 3"))
# Igualdad: con x = 2 − 3y (0 < y < 2/3), las tres condiciones tienen la misma única solución y = 1/3
xx = 2 - 3 * Y
V.ok(sp.solve(1 / (xx * Y) - 3, Y) == [tercio] and sp.solve(3 * xx * Y - 1, Y) == [tercio]
     and sp.solve(sp.sqrt(3 * xx * Y) - 1, Y) == [tercio],
     "igualdad: 1/(xy) = 3 ⇔ 3xy = 1 ⇔ √(3xy) = 1: las tres tienen la única solución y = 1/3 sobre la ligadura",
     en=("solucion", "\\dfrac{1}{xy} = 3 \\iff 3xy = 1 \\iff \\sqrt{3xy} = 1"))
sol = sp.solve([x - 3 * y, x + 3 * y - 2], [x, y], dict=True)
V.ok(sol == [{x: 1, y: tercio}], "x = 3y y x + 3y = 2 ⇒ x = 1, y = 1/3 (solución única)")
V.confirmar("solucion", "x", sol[0][x])
V.confirmar("solucion", "y", sol[0][y])
V.ok(1 > 0 and tercio > 0 and 1 + 3 * tercio == 2 and 1 / (1 * tercio) == 3,
     "comprobación: (1, 1/3) es positivo, cumple la ligadura y 1/(xy) = 3",
     en=("solucion", "x + 3y = 1 + 3 \\cdot \\dfrac{1}{3} = 2"))
V.ok(sol[0][x] == 1 and 2 * sol[0][x] == 2, "x + x = 2 ⇒ x = 1 e y = x/3 = 1/3",
     en=("solucion", "x = 3y,\\quad x + x = 2"))
V.clave([3, sol[0][x], sol[0][y]])

# Mínimo de 1/(xy) sobre la ligadura, independiente de AM-GM: derivada en la variable y
g = 1 / ((2 - 3 * Y) * Y)
V.ok(sp.solve(sp.diff(g, Y), Y) == [tercio] and g.subs(Y, tercio) == 3
     and all(g.subs(Y, v) > 3 for v in (sp.Rational(1, 10), mitad, sp.Rational(3, 5))),
     "independiente: el mínimo de 1/((2 − 3y)y) en 0 < y < 2/3 es 3, en y = 1/3 (derivada y tres puntos)")

# Figura (figuras/solucion.tex): ventana x ∈ [0, 2.4], y ∈ [0, 1.05]
seg = (2 - X) / 3
hip3, hip6 = 1 / (3 * X), 1 / (6 * X)
V.ok(seg.subs(X, 0) == sp.Rational(2, 3) and seg.subs(X, 2) == 0, "figura: el segmento x + 3y = 2 va de (0, 2/3) a (2, 0)")
V.ok(hip3.subs(X, 1) == seg.subs(X, 1) == tercio and sp.diff(hip3, X).subs(X, 1) == sp.diff(seg, X) == -tercio,
     "figura: xy = 1/3 pasa por (1, 1/3) con la pendiente del segmento (−1/3): son tangentes")
V.ok(sp.solve(sp.Eq(hip3, seg), X) == [1] and sorted(sp.solve(sp.Eq(hip6, seg), X)) == [1 - 1 / r2, 1 + 1 / r2]
     and 0 < 1 - 1 / r2 < 2 and 0 < 1 + 1 / r2 < 2 and not sp.solve(sp.Eq(1 / (2 * X), seg), X),
     "figura: xy = 1/3 corta el segmento solo en x = 1; xy = 1/6, en x = 1 ± 1/√2 (dos puntos); xy = 1/2 no lo corta")
V.ok(hip3.subs(X, 0.32) <= 1.05 and hip6.subs(X, 0.17) <= 1.05 and hip3.subs(X, 2.4) > 0 and 2 <= 2.4,
     "figura: las curvas dibujadas (x ≥ 0.32 y x ≥ 0.17) y el segmento caben en la ventana [0, 2.4] × [0, 1.05]")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Generalización: x + 3y = c
V.ok(medias(x, 3 * y)
     and sp.expand((x + 3 * y)**2 / 4 - 3 * x * y - ((x - 3 * y) / 2)**2) == 0
     and sp.expand(c**2 / 4 - 3 * x * y - 3 * (c**2 / 12 - x * y)) == 0,
     "generalización: c/2 = (x + 3y)/2 ≥ √(3xy) ⇔ c²/4 ≥ 3xy ⇔ xy ≤ c²/12 (con c = x + 3y, c²/4 − 3xy = ((x − 3y)/2)² ≥ 0)",
     en=("solucion", "\\dfrac{c}{2} = \\dfrac{x + 3y}{2} \\ge \\sqrt{3xy} \\iff xy \\le \\dfrac{c^2}{12}"))
sg = sp.solve([x - 3 * y, x + 3 * y - c], [x, y], dict=True)
V.ok(sp.simplify(1 / (x * y) - 12 / (x + 3 * y)**2 - (x - 3 * y)**2 / ((x + 3 * y)**2 * x * y)) == 0
     and sg == [{x: c / 2, y: c / 6}],
     "generalización: 1/(xy) − 12/c² = (x − 3y)²/(c² xy) ≥ 0 con c = x + 3y; la igualdad x = 3y, x + 3y = c da x = c/2, y = c/6",
     en=("solucion", "\\dfrac{1}{xy} \\ge \\dfrac{12}{c^2},\\quad x = \\dfrac{c}{2}"))
V.ok((12 / c**2).subs(c, 2) == 3 and (c / 2).subs(c, 2) == 1 and (c / 6).subs(c, 2) == tercio,
     "generalización: con c = 2, 12/c² = 3, x = 1, y = 1/3 (se recupera el resultado del problema)")
# Coeficiente m > 0 en lugar de 3 (la letra k queda para el nivel xy = k): mínimo 4m/c² en x = c/2, y = c/(2m)
sk = sp.solve([x - kk * y, x + kk * y - c], [x, y], dict=True)[0]
V.ok(sk == {x: c / 2, y: c / (2 * kk)} and sp.simplify(1 / (sk[x] * sk[y]) - 4 * kk / c**2) == 0
     and sp.simplify((4 * kk / c**2).subs(kk, 3) - 12 / c**2) == 0,
     "generalización: con x + my = c (m > 0), el mínimo de 1/(xy) es 4m/c² en x = c/2, y = c/(2m); con m = 3, 12/c²")

# Matemática detrás: hipérbolas xy = k y el segmento
inter = sp.expand(X * (2 - X) / 3 - k)
V.ok(sp.expand(-3 * inter - (X**2 - 2 * X + 3 * k)) == 0, "geometría: x(2 − x)/3 = k ⇔ x² − 2x + 3k = 0",
     en=("solucion", "ligadura despejada"))
V.ok(sp.expand(sp.discriminant(X**2 - 2 * X + 3 * k, X) / 4) == 1 - 3 * k,
     "geometría: D/4 = (−1)² − 3k = 1 − 3k (texto de la Discusión)")


def nraices(kv):
    return len(sp.solveset(X**2 - 2 * X + 3 * kv, X, R))


en_seg = lambda kv: [rr for rr in sp.solveset(X**2 - 2 * X + 3 * kv, X, R) if 0 < rr < 2]
V.ok(all(len(en_seg(kv)) == 2 and all(0 < 1 + sg * sp.sqrt(1 - 3 * kv) < 2 for sg in (1, -1))
         for kv in (sp.Rational(1, 100), sp.Rational(1, 6), sp.Rational(3, 10)))
     and len(en_seg(tercio)) == 1 and en_seg(tercio) == [1] and len(en_seg(mitad)) == 0
     and all(len(en_seg(kv)) == 0 for kv in (0, -sp.Rational(1, 6), -1))
     and sorted(sp.solveset(X**2 - 2 * X, X, R)) == [0, 2],
     "geometría: las raíces 1 ± √(1 − 3k) están en (0, 2) si y solo si 0 < k < 1/3; k = 1/3, x = 1; k > 1/3 y k ≤ 0 (k = 0: x = 0, 2, extremos excluidos) no cortan el segmento abierto")
V.ok(nraices(sp.Rational(1, 6)) == 2 and nraices(tercio) == 1 and nraices(mitad) == 0
     and sp.factor(X**2 - 2 * X + 1) == (X - 1)**2
     and all(0 < r < 2 for r in sp.solveset(X**2 - 2 * X + 3 * sp.Rational(1, 6), X, R)),
     "geometría: k < 1/3 dos puntos (dentro del segmento), k = 1/3 raíz doble x = 1, k > 1/3 ninguno (texto de la Discusión)")
# Método general: completar el cuadrado (con x = 1, y = 1/3 declarados en el bloque)
V.ok(sp.expand(-3 * (Y - tercio)**2 + tercio - (2 - 3 * Y) * Y) == 0
     and sp.expand((2 - 3 * Y) * Y - (-3 * Y**2 + 2 * Y)) == 0,
     "método general: (2 − 3y)y = −3y² + 2y = −3(y − 1/3)² + 1/3 ≤ 1/3",
     en=("solucion", "\\Ini{xy}{= (2 - 3y)\\,y = -3\\left(y - \\dfrac{1}{3}\\right)^2"))
V.ok(sp.solve_univariate_inequality(2 - 3 * Y > 0, Y, relational=False, domain=sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.Rational(2, 3))
     and 2 - 3 * tercio == 1,
     "método general: x = 2 − 3y > 0 ⇔ 0 < y < 2/3; con y = 1/3, x = 1",
     en=("solucion", "$x = 2 - 3y$, con $0 < y < \\frac{2}{3}$"))
V.ok(0 < tercio < sp.Rational(2, 3) and 2 - 3 * tercio == 1,
     "método general: el vértice y = 1/3 está en (0, 2/3) y da x = 1",
     en=("solucion", "y = \\dfrac{1}{3} \\in \\left(0, \\dfrac{2}{3}\\right)"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(mitad + 3 * mitad == 2 and 1 / (mitad * mitad) == 4 and 4 != 1,
     "Trampa: x = y = 1/2 cumple x + 3y = 2, pero 1/(xy) = 4 ≠ 1: la cota 1 no se alcanza")
V.ok(all(1 / (v * (2 - 3 * v)) >= 3 > 1 for v in (sp.Rational(1, 10), tercio, mitad, sp.Rational(3, 5))),
     "Trampa: la cota 1 es cierta (1/(xy) ≥ 3 > 1) pero no es el mínimo")
V.ok(1 / (1 * tercio) == 3, "Trampa, comprobación: con x = 1, y = 1/3, 1/(xy) = 3")
# El error descrito: x + 3y ≥ 2√(xy) no es la desigualdad para x y y (esa es x + y ≥ 2√(xy));
# vale porque x + 3y > x + y, es estricta y no tiene caso de igualdad: (x + 3y)² − 4xy = x² + 2xy + 9y² > 0
V.ok(medias(x, y) and sp.simplify((x + 3 * y) - (x + y) - 2 * y) == 0 and (2 * y).is_positive
     and sp.expand((x + 3 * y)**2 - 4 * x * y) == x**2 + 2 * x * y + 9 * y**2 and (x**2 + 2 * x * y + 9 * y**2).is_positive
     and not sp.solve([x + 3 * y - 2 * sp.sqrt(x * y)], [x, y], dict=True),
     "Trampa: con a = x, b = y la desigualdad es x + y ≥ 2√(xy); x + 3y > x + y ≥ 2√(xy) es estricta (sin igualdad posible)")
_sol_tex = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
_trampa = _sol_tex.split("\\begin{Trampa}")[1].split("\\end{Trampa}")[0]
_donde = _trampa.split("\\DondeError{")[1]
V.ok("x + y \\ge 2\\sqrt{xy}" in _donde and "x + 3y > x + y" in _donde and "x = 3y" in _donde
     and "la igualdad exigiría $x = y$" not in _trampa,
     "Trampa: «Dónde está el error» identifica la desigualdad correcta para x y y, la cadena estricta y la igualdad x = 3y")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# --- Gemela: x + 2y = 4 -----------------------------------------------------------------
G = 1 / ((4 - 2 * Y) * Y)
V.ok(sp.solve(sp.diff(G, Y), Y) == [1] and G.subs(Y, 1) == mitad and 4 - 2 * 1 == 2
     and all(G.subs(Y, v) > mitad for v in (mitad, sp.Rational(3, 2), sp.Rational(7, 4))),
     "gemela: el mínimo de 1/(xy) con x + 2y = 4 es 1/2, en y = 1, x = 2 (derivada y tres puntos)")
V.ok(medias(x, 2 * y), "gemela: (x + 2y)/2 ≥ √(2xy) (medias con a = x, b = 2y)",
     en=("respuestas", "\\M{2 = \\dfrac{4}{2} = \\dfrac{x + 2y}{2}"))
V.ok(sp.expand((x + 2 * y)**2 / 4 - 2 * x * y - ((x - 2 * y) / 2)**2) == 0 and 2**2 == 4,
     "gemela: 2 ≥ √(2xy) ⇒ 4 ≥ 2xy ⇒ xy ≤ 2",
     en=("respuestas", "\\M{4 \\ge 2xy,\\quad 0 < xy \\le 2}"))
V.ok(sp.simplify(1 / (x * y) - 8 / (x + 2 * y)**2 - (x - 2 * y)**2 / ((x + 2 * y)**2 * x * y)) == 0
     and sp.Rational(8, 4**2) == mitad,
     "gemela: 1/(xy) − 8/c² = (x − 2y)²/(c² xy) ≥ 0, y con c = 4, 8/16 = 1/2",
     en=("respuestas", "\\M{\\dfrac{1}{xy} \\ge \\dfrac{1}{2}}"))
V.ok(sp.solve([x - 2 * y, x + 2 * y - 4], [x, y], dict=True) == [{x: 2, y: 1}] and 2 * 1 + 2 * 1 == 4,
     "gemela: x = 2y y x + 2y = 4 ⇒ y = 1, x = 2", en=("respuestas", "\\M{x = 2y,\\quad 2y + 2y = 4"))
V.ok([mitad, 2, 1] != [3, 1, tercio] and 2 + 2 * 1 == 4 and sp.Rational(1, 2 * 1) == mitad,
     "gemela: respuesta ① 1/2 ② 2 ③ 1, distinta de la del oficial; comprobación 2 + 2·1 = 4 y 1/(2·1) = 1/2",
     en=("respuestas", "2 + 2 \\cdot 1 = 4,\\quad"))
V.ok(sp.Rational(4, 3) + 2 * sp.Rational(4, 3) == 4 and 1 / (sp.Rational(4, 3)**2) == sp.Rational(9, 16) > mitad,
     "gemela, «Si se obtuvo»: x = y = 4/3 cumple x + 2y = 4 y da 1/(xy) = 9/16 > 1/2")

# --- Variación: f(x) = x + 4/x --------------------------------------------------------------
fv = X + 4 / X
xp = sp.Symbol("xp", positive=True)
fvp = xp + 4 / xp
V.ok(sp.simplify(fvp - 4 - (xp - 2)**2 / xp) == 0 and sp.simplify(2 * sp.sqrt(xp * 4 / xp) - 4) == 0,
     "variación (1): x + 4/x − 4 = (x − 2)²/x ≥ 0 para x > 0, con medias a = x, b = 4/x",
     en=("respuestas", "\\Ini[(1)]{x + \\dfrac{4}{x}}"))
V.ok(sp.solve(xp - 4 / xp, xp) == [2] and sp.solve(xp**2 - 4, xp) == [2],
     "variación (1): x = 4/x ⇔ x² = 4, y x > 0 da x = 2", en=("respuestas", "Igualdad: $x = \\frac{4}{x}$"))
V.ok(2 > 0 and fv.subs(X, 2) == 4, "variación (1): x = 2 > 0 y f(2) = 4", en=("respuestas", "mínimo $f(2) = 2 + 2 = 4$"))
V.ok(2 < 4 and fv.subs(X, 2) == 4 and fv.subs(X, 4) == 5, "variación (2): 2 < 4, el punto de igualdad no está en x ≥ 4",
     en=("respuestas", "el punto de igualdad no pertenece al dominio"))
V.ok(sp.simplify(fv - 5 - (X - 1) * (X - 4) / X) == 0 and sp.expand((X - 1) * (X - 4)) == X**2 - 5 * X + 4,
     "variación (2): f(x) − 5 = (x² − 5x + 4)/x = (x − 1)(x − 4)/x", en=("respuestas", "denominador común"))
V.ok(sp.solveset((X - 1) * (X - 4) / X >= 0, X, sp.Interval(4, sp.oo)) == sp.Interval(4, sp.oo)
     and all((v - 1) > 0 and (v - 4) >= 0 for v in (4, 5, 10)),
     "variación (2): para x ≥ 4, (x − 1)(x − 4)/x ≥ 0, es decir, f(x) ≥ 5",
     en=("respuestas", "cociente de factores no negativos"))
V.ok(fv.subs(X, 4) == 5 and min(fv.subs(X, v) for v in (4, 5, 6, 8, 20)) == 5,
     "variación (2): f(4) = 5 es el mínimo en x ≥ 4",
     en=("respuestas", "la cota 5 se alcanza"))
V.ok(sp.solveset(sp.diff(fv, X) > 0, X, sp.Interval(4, sp.oo)) == sp.Interval(4, sp.oo),
     "variación (2): f′(x) = 1 − 4/x² > 0 en x ≥ 4 (independiente del factorizado)")
V.ok(fv.subs(X, 2) == 4 and fv.subs(X, 4) == 5 > 4, "variación, «Si se obtuvo»: 4 solo en x = 2 ∉ [4, ∞); f(4) = 5 > 4")

# --- Transferencia: hipotenusa 10 -----------------------------------------------------------
al = sp.Symbol("al", positive=True)
bb_ = sp.sqrt(100 - al**2)
area = al * bb_ / 2
per = 10 + al + bb_
ca = sp.solve(sp.diff(area, al), al)
cp = sp.solve(sp.diff(per, al), al)
V.ok(ca == [5 * r2] and sp.simplify(area.subs(al, 5 * r2)) == 25 and bb_.subs(al, 5 * r2) == 5 * r2
     and all(area.subs(al, v) < 25 for v in (3, 6, 8, 9))
     and cp == [5 * r2] and sp.simplify(per.subs(al, 5 * r2)) == 10 + 10 * r2
     and all(per.subs(al, v) < 10 + 10 * r2 for v in (3, 6, 8, 9)),
     "transferencia: área máxima 25 y perímetro máximo 10 + 10√2, ambos con a = b = 5√2 (derivadas y cuatro puntos)")
V.ok(10**2 == 100, "transferencia: a² + b² = 10² = 100 (Pitágoras)", en=("respuestas", "teorema de Pitágoras"))
V.ok(sp.simplify((a**2 + b**2) / 2 - a * b - (a - b)**2 / 2) == 0 and sp.sqrt(a**2 * b**2) == a * b
     and sp.Rational(100, 2) == 50,
     "transferencia: (a² + b²)/2 − ab = (a − b)²/2 ≥ 0, √(a²b²) = ab para a, b > 0; 100/2 = 50",
     en=("respuestas", "\\Ini[(1)]{50}"))
V.ok(sp.Rational(50, 2) == 25, "transferencia: ab ≤ 50 ⇒ área ab/2 ≤ 25", en=("respuestas", "área del triángulo rectángulo"))
V.ok(sp.solve(a**2 - b**2, a) == [b] and sp.sqrt(50) == 5 * r2 and 2 * 50 == 100,
     "transferencia: a² = b² ⇔ a = b (positivos); 2a² = 100, a² = 50, a = 5√2", en=("respuestas", "Igualdad: $a^2 = b^2$"))
V.ok(sp.expand((a + b)**2 - a**2 - b**2 - 2 * a * b) == 0 and 100 + 2 * 50 == 200,
     "transferencia: (a + b)² = a² + b² + 2ab ≤ 100 + 100 = 200", en=("respuestas", "desarrollo; $ab \\le 50$"))
V.ok(sp.sqrt(200) == 10 * r2, "transferencia: a + b ≤ √200 = 10√2", en=("respuestas", "se puede extraer la raíz"))
V.ok(abs(float(10 + 10 * r2) - 24.14) < 0.005, "transferencia: 10 + 10√2 ≈ 24.14",
     en=("respuestas", "Perímetro máximo: $10 + 10\\sqrt{2}"))
V.ok(sp.Rational(50, 2) == 25 and 50 != 25, "transferencia, «Si se obtuvo 50»: es el máximo de ab; el área es 25")

# =============================================================================================
# 5. Para profundizar (profundizar.tex)
# =============================================================================================
V.ok(sp.simplify((a * t + b / t) / 2 - sp.sqrt(a * b) - (sp.sqrt(a * t) - sp.sqrt(b / t))**2 / 2) == 0
     and sp.simplify(a * t * b / t) == a * b,
     "1: (at + b/t)/2 − √(ab) = (√(at) − √(b/t))²/2 ≥ 0, y at · b/t = ab",
     en=("profundizar", "\\Ini{\\dfrac{1}{2}\\left(at + \\dfrac{b}{t}\\right)}"))
V.ok(sp.solve(a * t - b / t, t) == [sp.sqrt(b / a)], "1: at = b/t ⇔ t² = b/a, y t > 0 da t = √(b/a)",
     en=("profundizar", "Igualdad: $at = \\dfrac{b}{t}"))
_prof = (V.carpeta / "profundizar.tex").read_text(encoding="utf-8")
_fila_ig = [l for l in _prof.splitlines() if "Igualdad: $at = \\dfrac{b}{t}" in l]
V.ok(len(_fila_ig) == 1 and "$a = b$" not in _fila_ig[0] and "los dos términos iguales" in _fila_ig[0],
     "1: la justificación de la igualdad habla de los términos at y b/t, no de «a = b» (a y b son las constantes)")
# Integridad del texto: una macro escrita a través de una cadena con escapes («\t» de \theta, «\f» de \frac…)
# deja un carácter de control y la palabra suelta en el PDF.
_ctrl = {p.name: sorted({hex(ord(c)) for c in p.read_text(encoding="utf-8") if ord(c) < 32 and c not in "\n"})
         for p in sorted(V.carpeta.glob("*.tex"))}
V.ok(all(not v for v in _ctrl.values()),
     "integridad: ningún .tex de la pieza contiene tabuladores ni otros caracteres de control (" +
     ", ".join(f"{k}: {v}" for k, v in _ctrl.items() if v) + ")")
V.ok("heta" not in _prof.replace("\\theta", ""),
     "integridad: en profundizar.tex no queda «heta» suelto (toda θ se escribe \\theta)")
V.ok(sp.simplify(t / (a * t**2 + b) - 1 / (a * t + b / t)) == 0
     and sp.simplify(1 / (2 * sp.sqrt(a * b)) - 1 / (a * t + b / t)
                     - (sp.sqrt(a * t) - sp.sqrt(b / t))**2 / (2 * sp.sqrt(a * b) * (a * t + b / t))) == 0,
     "1: t/(at² + b) = 1/(at + b/t), y 1/(2√(ab)) − 1/(at + b/t) = (√(at) − √(b/t))²/(2√(ab)(at + b/t)) ≥ 0",
     en=("profundizar", "\\dfrac{1}{at + b/t} \\le \\dfrac{1}{2\\sqrt{ab}}"))
V.ok(sp.simplify(3 * t + 12 / t - 12 - 3 * (t - 2)**2 / t) == 0 and sp.sqrt(3 * 12) == 6 and 2 * 6 == 12,
     "ejemplo 1: 3t + 12/t − 12 = 3(t − 2)²/t ≥ 0; 2√(3·12) = 12",
     en=("profundizar", "\\ge 2\\sqrt{3 \\cdot 12} = 2 \\cdot 6 = 12"))
V.ok(sp.sqrt(sp.Rational(12, 3)) == 2 and 3 * 2 + sp.Rational(12, 2) == 12,
     "ejemplo 1: t = √(12/3) = 2 y 3·2 + 12/2 = 12", en=("profundizar", "t = \\sqrt{\\dfrac{12}{3}} = 2,\\quad 3 \\cdot 2"))
V.ok(sp.simplify(sp.Rational(1, 4) - t / (t**2 + 4) - (t - 2)**2 / (4 * (t**2 + 4))) == 0
     and 1 / (2 * sp.sqrt(1 * 4)) == sp.Rational(1, 4),
     "ejemplo 2: 1/4 − t/(t² + 4) = (t − 2)²/(4(t² + 4)) ≥ 0; 1/(2√(1·4)) = 1/4",
     en=("profundizar", "\\le \\dfrac{1}{2\\sqrt{1 \\cdot 4}}"))
V.ok(sp.sqrt(sp.Rational(4, 1)) == 2 and sp.Rational(2, 2**2 + 4) == sp.Rational(1, 4),
     "ejemplo 2: t = √(4/1) = 2 y 2/(2² + 4) = 1/4", en=("profundizar", "t = \\sqrt{\\dfrac{4}{1}} = 2,\\quad"))
# Usos en el examen, contrastados con la clave oficial (sin dar su resultado en el texto)
r = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
bq = sp.Symbol("bq", positive=True)
L17 = 2 * bq + 1 / (2 * bq)
V.ok(sp.simplify(L17 - 2 - (2 * bq - 1)**2 / (2 * bq)) == 0
     and sp.solve(2 * bq - 1 / (2 * bq), bq) == [mitad] and L17.subs(bq, mitad) == 2
     and r"\dfrac{1}{2}" in r["B2017-2"]["respuesta_oficial"] and sp.Rational(2**3, 6) == sp.Rational(4, 3)
     and r"\dfrac{4}{3}" in r["B2017-2"]["respuesta_oficial"] and "minimum" in r["B2017-2"]["enunciado"],
     "uso: MEXT 2017 · Sección 2 (3): b − a = 2b + 1/(2b) ≥ 2 en b = 1/2, S = 2³/6 (clave oficial 4/3 y 1/2)")
p6 = sp.Symbol("p6", positive=True)
tan6 = 9 * p6**2 / (2 * (9 * p6**4 + 1))
tt6 = sp.Symbol("tt6", positive=True)
V.ok(sp.simplify(tan6.subs(p6, sp.sqrt(tt6)) - sp.Rational(9, 2) * tt6 / (9 * tt6**2 + 1)) == 0
     and sp.Rational(9, 2) / (2 * sp.sqrt(9 * 1)) == sp.Rational(3, 4)
     and sp.solve(9 * tt6 - 1 / tt6, tt6) == [tercio]
     and sp.simplify(tan6.subs(p6, 1 / sp.sqrt(3))) == sp.Rational(3, 4)
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in r["B2006-3"]["respuesta_oficial"]
     and r"\dfrac{3}{4}" in r["B2006-3"]["respuesta_oficial"],
     "uso: MEXT 2006 · Sección 3 (3): tan θ = (9/2)·t/(9t² + 1) con t = p², forma t/(at² + b) con a = 9, b = 1 (clave oficial 3/4)")
hh, uu = sp.symbols("hh uu", positive=True)
Vc = sp.pi * hh**2 / (3 * (hh - 2))
V.ok(sp.simplify(Vc.subs(hh, uu + 2) - sp.pi / 3 * (uu + 4 + 4 / uu)) == 0 and sp.solve(uu - 4 / uu, uu) == [2]
     and sp.simplify(Vc.subs(hh, 4)) == 8 * sp.pi / 3 and sp.simplify(hh / (hh - 2) - hh**2 / (hh**2 - 2 * hh)) == 0
     and r"\dfrac{h}{\sqrt{h^2 - 2h}}" in r["B2007-2"]["respuesta_oficial"] and r"\dfrac{8\pi}{3}" in r["B2007-2"]["respuesta_oficial"]
     and "minimum" in r["B2007-2"]["enunciado"],
     "uso: MEXT 2007 · Sección 2 (2): con u = h − 2, V = (π/3)(u + 4 + 4/u): la Fórmula (a = 1, b = 4) da el mínimo 8π/3 en u = 2 (clave 8π/3)")
tt = sp.Symbol("tt", real=True)
tan10 = (tt + 3) / (tt**2 + 1)
ta, tb = 2 / (1 - tt), 1 / (1 + tt)
_clave10 = r["B2010-5"]["respuesta_oficial"]
V.ok(sp.simplify(tan10.subs(tt, uu - 3) - 1 / (uu + 10 / uu - 6)) == 0 and sp.solve(uu - 10 / uu, uu) == [sp.sqrt(10)]
     and 2 < sp.sqrt(10) < 4 and -1 < sp.sqrt(10) - 3 < 1
     and r"\sqrt{10} - 3" in _clave10 and r"\dfrac{t+3}{t^2+1}" in _clave10,
     "uso: MEXT 2010 · Sección 5: con u = t + 3, tan θ = 1/(u + 10/u − 6): la Fórmula da la posición de P (última casilla, t = √10 − 3 ∈ (−1, 1)) sin derivar (clave)")
# Las casillas A–F piden tangentes (geometría: tan θ = −tan(α + β), con θ = π − α − β); solo G y H piden la derivada
V.ok(sp.simplify(-(ta + tb) / (1 - ta * tb) - tan10) == 0
     and sp.simplify(sp.diff(tan10, tt) + (tt**2 + 6 * tt - 1) / (tt**2 + 1)**2) == 0
     and all(k_ in _clave10 for k_ in ("A = 2, B = 1", "C = 1, D = 1", "E = 3, F = 1", "G = 6, H = 1"))
     and r"\tan\alpha" in _clave10 and r"\tan\beta" in _clave10
     and "casillas G y H" in _prof and "Las primeras casillas piden tangentes" in _prof,
     "uso: en 2010 · Sección 5, las casillas A–F son tangentes (tan α = 2/(1 − t), tan β = 1/(1 + t), tan θ = −tan(α + β) = (t + 3)/(t² + 1)) y solo G y H son de la derivada (G = 6, H = 1)")
# Remisión de la Discusión: invertir una cota (2023 · 1 (5))
aq = sp.Symbol("aq", real=True)
V.ok(all(4 - v**3 > 0 for v in (-sp.Rational(3, 2), 0, sp.Rational(3, 2)))
     and sp.solve(sp.diff(4 - aq**3, aq), aq) == [0] and (4 - aq**3).subs(aq, -sp.Rational(3, 2)) == sp.Rational(59, 8)
     and 1 / sp.Rational(59, 8) == sp.Rational(8, 59) and r"\dfrac{8}{59}" in r["B2023-1-5"]["respuesta_oficial"]
     and "minimum" in r["B2023-1-5"]["enunciado"],
     "remisión de la Discusión: 2023 · Sección 1 (5) minimiza 1/(4 − a³) invirtiendo el máximo del denominador positivo (clave 8/59)")
# §4.6: de los oficiales citados se dice qué herramienta usan, nunca su resultado ni pasos intermedios
_spoilers = ("2b + \\frac{1}{2b}", "2b + \\dfrac{1}{2b}", "\\frac{1}{2b}", "t = p^2", "p^2", "9p^", "b - a", "\\frac{3}{4}",
             "\\frac{4}{3}", "b = \\frac{1}{2}")
V.ok(not [s_ for s_ in _spoilers if s_ in _prof],
     "Para profundizar: el Puente y «Dónde ahorra tiempo» no adelantan expresiones ni resultados de 2017 · 2 y 2006 · 3")

# =============================================================================================
# 6. Prácticas adicionales: d (combinada con ALG.SIM) y e (inversa con dominio restringido)
# =============================================================================================
import latexsym as _L  # noqa: E402


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OFICIALES = {f_["id"]: [_num_clave(c_) for c_ in f_["clave"].split(" | ")]
                    for f_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores, en el mismo orden) es `respuesta`."""
    return [ident for ident, clave in CLAVES_OFICIALES.items()
            if len(clave) == len(respuesta)
            and all(c_ is not None and not (c_ - sp.sympify(r_)).free_symbols and sp.simplify(c_ - sp.sympify(r_)) == 0
                    for c_, r_ in zip(clave, respuesta))]


V.ok(len(CLAVES_OFICIALES) == 125, "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")

xs = sp.Symbol("xs", positive=True)
ts = sp.Symbol("ts", positive=True)

# ---- d (combinada): máximo de E(x) = (x + 2/x)/(x² + 4/x² + 13) = t/(t² + 9), con t = x + 2/x ≥ 2√2
xs = sp.Symbol("xs", positive=True)
ts = sp.Symbol("ts", positive=True)
tt = xs + 2 / xs
Ecomb = tt / (xs**2 + 4 / xs**2 + 13)
V.ok(sp.expand(tt**2 - (xs**2 + 4 / xs**2 + 4)) == 0 and sp.expand(xs**2 + 4 / xs**2 + 13 - (tt**2 + 9)) == 0,
     "combinada: t² = x² + 4 + 4/x² (el producto de x y 2/x es 2) y el denominador es t² − 4 + 13 = t² + 9 (ALG.SIM)",
     en=[("respuestas:combinada", r"\M{t^2 = x^2 + 2 \cdot x \cdot \dfrac{2}{x} + \dfrac{4}{x^2}"),
         ("respuestas:combinada", r"\M{x^2 + \dfrac{4}{x^2} + 13 = t^2 - 4 + 13 = t^2 + 9}")])
V.ok(sp.simplify(Ecomb - tt / (tt**2 + 9)) == 0 and sp.simplify(ts / (ts**2 + 9) - 1 / (ts + 9 / ts)) == 0,
     "combinada: E(x) = t/(t² + 9) = 1/(t + 9/t) (identidad para x > 0 y t > 0)",
     en=("respuestas:combinada", r"\M{E(x) = \dfrac{t}{t^2 + 9} = \dfrac{1}{t + \dfrac{9}{t}}}"))
V.ok(sp.simplify(ts + 9 / ts - 6 - (ts - 3)**2 / ts) == 0 and sp.solve(sp.Eq(ts, 9 / ts), ts) == [3]
     and sp.sqrt(ts * 9 / ts) == 3,
     "combinada: t + 9/t − 6 = (t − 3)²/t ≥ 0 (medias con producto 9), con igualdad solo en t = 3; luego E ≤ 1/6",
     en=[("respuestas:combinada", r"\M{t + \dfrac{9}{t} \ge 2\sqrt{t \cdot \dfrac{9}{t}} = 2\sqrt{9} = 6}"),
         ("respuestas:combinada", r"\M{E(x) \le \dfrac{1}{6}}, con igualdad si y solo si")])
V.ok(sp.simplify(tt - 2 * r2 - (xs - r2)**2 / xs) == 0 and sp.simplify(sp.sqrt(xs * (2 / xs)) - r2) == 0
     and sp.solveset(sp.Eq(xs + 2 / xs, sp.Symbol("tau")), xs, sp.S.Reals) is not None,
     "combinada: t = x + 2/x ≥ 2√2, pues x + 2/x − 2√2 = (x − √2)²/x ≥ 0",
     en=("respuestas:combinada", r"\M{t = x + \dfrac{2}{x} \ge 2\sqrt{x \cdot \dfrac{2}{x}} = 2\sqrt{2}}"))
V.ok(3**2 == 9 > 8 == (2 * r2)**2 and 3 > 2 * r2,
     "combinada: 3 > 2√2 (9 > 8): t = 3 está entre los valores posibles de t",
     en=("respuestas:combinada", r"\M{3^2 = 9 > 8 = (2\sqrt{2})^2}"))
V.ok(sp.solve(sp.Eq(tt, 3), xs) == [1, 2] and sp.expand((xs - 1) * (xs - 2)) == xs**2 - 3 * xs + 2
     and sp.expand(xs * (tt - 3)) == xs**2 - 3 * xs + 2,
     "combinada: x + 2/x = 3 ⇔ x² − 3x + 2 = (x − 1)(x − 2) = 0: x = 1 o x = 2, los dos positivos",
     en=[("respuestas:combinada", r"\M{x + \dfrac{2}{x} = 3 \iff x^2 - 3x + 2 = 0"),
         ("respuestas:combinada", r"\M{x^2 - 3x + 2 = (x - 1)(x - 2)}"),
         ("respuestas:combinada", r"$x = 1$ o $x = 2$, los dos positivos")])
# El máximo con independencia de la idea: 1/6 − E = (x² − 3x + 2)²/(6(x⁴ + 13x² + 4)) ≥ 0, nulo solo en x = 1 y x = 2
V.ok(sp.simplify(sp.Rational(1, 6) - Ecomb - (xs**2 - 3 * xs + 2)**2 / (6 * (xs**4 + 13 * xs**2 + 4))) == 0
     and sorted(r_ for r_ in sp.solveset(sp.diff(Ecomb, xs), xs, sp.S.Reals) if r_ > 0) == [1, r2, 2]
     and Ecomb.subs(xs, 1) == Ecomb.subs(xs, 2) == sp.Rational(1, 6) and Ecomb.subs(xs, r2) < sp.Rational(1, 6),
     "combinada: máximo independiente: 1/6 − E(x) = (x² − 3x + 2)²/(6(x⁴ + 13x² + 4)) ≥ 0; E′ se anula en 1, √2 y 2, y √2 es un mínimo local (E(√2) < 1/6)")
# La combinada usa de verdad ALG.SIM: E no es suma de pares término-inverso, de modo que AM-GM término a término no da nada;
# y el punto de igualdad de x + 2/x (x = √2) no es el del máximo.
V.ok(sp.simplify(Ecomb.subs(xs, r2) - 2 * r2 / 17) == 0 and sp.simplify(2 * r2 + 9 / (2 * r2) - 17 * r2 / 4) == 0
     and 17 * r2 / 4 > 6 and 2 * r2 / 17 < sp.Rational(1, 6),
     "combinada, «Si se obtuvo 2√2/17»: en x = √2, t = 2√2, t + 9/t = 17√2/4 > 6 y E(√2) = 2√2/17 < 1/6")
V.ok(claves_que_coinciden([sp.Rational(1, 6), 1, 2]) == [] and claves_que_coinciden([sp.Rational(1, 6)]) == []
     and claves_que_coinciden([sp.Rational(1, 6), 1]) == [],
     "combinada: la respuesta (1/6; x = 1, 2) no coincide con la clave de ningún oficial ni con la del oficial (3, 1, 1/3)")

# ---- e (inversa): x > 0, y ≥ a, x + 3y = 2, mínimo de 1/(xy) = 27/8 ⇒ a = 4/9, punto (2/3, 4/9)
ys_ = sp.Symbol("ys_", real=True)
as_ = sp.Symbol("as_", positive=True)
prod_ = (2 - 3 * ys_) * ys_
V.ok(sp.solveset(2 - 3 * ys_ > 0, ys_, sp.S.Reals) == sp.Interval.open(-sp.oo, sp.Rational(2, 3)),
     "inversa: x = 2 − 3y > 0 ⇔ y < 2/3; con y ≥ a, el dominio es a ≤ y < 2/3",
     en=("respuestas:inversa", r"\M{x = 2 - 3y > 0 \iff y < \dfrac{2}{3}}"))
V.ok(sp.expand(prod_ - (-3 * (ys_ - tercio)**2 + tercio)) == 0,
     "inversa: xy = (2 − 3y)y = −3(y − 1/3)² + 1/3",
     en=("respuestas:inversa", r"\M{xy = (2 - 3y)\,y = -3\left(y - \dfrac{1}{3}\right)^2 + \dfrac{1}{3}}"))


def min_inv(a_):
    """Mínimo exacto de 1/(xy) = 1/((2 − 3y)y) en a ≤ y < 2/3 (0 < a < 2/3)."""
    ymej = tercio if a_ <= tercio else a_
    return 1 / prod_.subs(ys_, ymej)


V.ok(all(min_inv(a_) == 3 for a_ in (sp.Rational(1, 10), sp.Rational(2, 9), tercio))
     and all(min_inv(a_) > 3 for a_ in (sp.Rational(2, 5), sp.Rational(4, 9), sp.Rational(1, 2)))
     and 3 != sp.Rational(27, 8),
     "inversa: si a ≤ 1/3 el vértice y = 1/3 es admisible y el mínimo es 3 ≠ 27/8; luego a > 1/3",
     en=[("respuestas:inversa", r"Si $a \le \frac{1}{3}$, el vértice"),
         ("respuestas:inversa", r"\M{3 \neq \dfrac{27}{8}}, de donde")])
V.ok(sp.diff(prod_, ys_) == 2 - 6 * ys_ and sp.solveset(2 - 6 * ys_ < 0, ys_, sp.S.Reals) == sp.Interval.open(tercio, sp.oo)
     and sp.expand(prod_.subs(ys_, as_) - as_ * (2 - 3 * as_)) == 0,
     "inversa: (xy)′ = 2 − 6y < 0 para y > 1/3: con a > 1/3, xy decrece en el dominio y su máximo es a(2 − 3a), en y = a",
     en=("respuestas:inversa", r"Con $a > \frac{1}{3}$, $xy$ decrece"))
sol_a = sp.solve(sp.Eq(1 / (as_ * (2 - 3 * as_)), sp.Rational(27, 8)), as_)
V.ok(sorted(sol_a) == [sp.Rational(2, 9), sp.Rational(4, 9)]
     and sp.expand(27 * as_ * (2 - 3 * as_) - 8 + (81 * as_**2 - 54 * as_ + 8)) == 0
     and sp.expand((9 * as_ - 2) * (9 * as_ - 4) - (81 * as_**2 - 54 * as_ + 8)) == 0,
     "inversa: 1/(a(2 − 3a)) = 27/8 ⇔ 27a(2 − 3a) = 8 ⇔ 81a² − 54a + 8 = (9a − 2)(9a − 4) = 0: a = 2/9 o a = 4/9",
     en=[("respuestas:inversa", r"\M{\dfrac{1}{a(2 - 3a)} = \dfrac{27}{8} \iff 27a(2 - 3a) = 8}"),
         ("respuestas:inversa", r"\M{27a(2 - 3a) = 8 \iff 81a^2 - 54a + 8 = 0}"),
         ("respuestas:inversa", r"\M{81a^2 - 54a + 8 = (9a - 2)(9a - 4)}")])
a_inv = [r_ for r_ in sol_a if r_ > tercio]
V.ok(a_inv == [sp.Rational(4, 9)] and sp.Rational(2, 9) < tercio < sp.Rational(4, 9) < sp.Rational(2, 3),
     "inversa: solo a = 4/9 cumple a > 1/3 (2/9 < 1/3 < 4/9 < 2/3)",
     en=("respuestas:inversa", r"\M{\dfrac{2}{9} < \dfrac{1}{3} < \dfrac{4}{9}}"))
V.confirmar("respuestas:inversa", "a", a_inv[0])
V.confirmar("respuestas:inversa", "y", a_inv[0])
V.confirmar("respuestas:inversa", "x", 2 - 3 * a_inv[0])
V.ok(min_inv(a_inv[0]) == sp.Rational(27, 8)
     and all(1 / prod_.subs(ys_, y_) > sp.Rational(27, 8) for y_ in (sp.Rational(1, 2), sp.Rational(5, 9), sp.Rational(3, 5), sp.Rational(13, 20))),
     "inversa: con a = 4/9 el mínimo de 1/(xy) en 4/9 ≤ y < 2/3 es 27/8, en y = 4/9; otros puntos del dominio dan más",
     en=("respuestas:inversa", r"Comprobación:"))
V.ok(sp.diff(1 / (as_ * (2 - 3 * as_)), as_).subs(as_, sp.Rational(1, 2)) > 0
     and sp.simplify(sp.diff(1 / (as_ * (2 - 3 * as_)), as_) - (6 * as_ - 2) / (as_**2 * (2 - 3 * as_)**2)) == 0,
     "inversa: d/da [1/(a(2 − 3a))] = (6a − 2)/(a(2 − 3a))² > 0 para 1/3 < a < 2/3: un solo a da 27/8",
     en=("respuestas:inversa", r"Ningún otro $a$ sirve"))
V.ok(min_inv(sp.Rational(2, 9)) == 3 != sp.Rational(27, 8),
     "inversa, «Si se obtuvo a = 2/9»: con a = 2/9 el vértice y = 1/3 es admisible y el mínimo es 3, no 27/8")
V.ok(claves_que_coinciden([a_inv[0], sp.Rational(2, 3), sp.Rational(4, 9)]) == [] and claves_que_coinciden([a_inv[0]]) == []
     and [3, 1, tercio] != [a_inv[0], sp.Rational(2, 3), sp.Rational(4, 9)],
     "inversa: la respuesta (a = 4/9; 2/3, 4/9) no coincide con la clave de ningún oficial ni con la del oficial (3, 1, 1/3)")
# La práctica no repite la Generalización de la Discusión (x + 3y = c, mínimo 12/c²): la ligadura es la del problema y lo
# que se invierte es el dominio (el extremo y = a), que la Discusión no trata.
V.ok("y \\ge a" in (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
     and "12/c^2" not in (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8"),
     "inversa: la incógnita es la cota a del dominio, no la constante c de la Generalización")

V.fin()
