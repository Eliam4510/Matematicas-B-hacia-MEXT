"""Verificación de MEXT 2006 · Sección 1 · Pregunta 2 (B2006-1-2).

2006 no tiene clave oficial: la clave del CSV es «verificación propia» y la resolución ciega
independiente (resolucion_ciega.json) es obligatoria (ESTANDAR.md §7.5 y §15). La ecuación de
intersección y los casos con letras se cubren con SymPy (discriminante, raíces, factorización).

Uso:  python contenido/oficiales/B2006-1-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, k, p, q = V.simbolos("x a k p q")
R = sp.S.Reals


def doble(expr, raiz):
    """raiz es raíz doble de expr (polinomio en x)."""
    return sp.simplify(expr.subs(x, raiz)) == 0 and sp.simplify(sp.diff(expr, x).subs(x, raiz)) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**2 + a * x + 1
V.ok(sp.expand(f - x**2 - a * x - 1) == 0 and f.subs(a, 0) == x**2 + 1,
     "intersección con el eje x (y = 0): x² + ax + 1 = 0", en=("solucion", r"\M{x^2 + ax + 1 = 0}"))
D = sp.discriminant(f, x)
V.confirmar("solucion", "D", sp.expand(D))
V.ok(sp.expand(D - (a**2 - 4 * 1 * 1)) == 0, "coeficientes 1, a y 1: D = a² − 4·1·1 = a² − 4",
     en=("solucion", r"D = a^2 - 4 \cdot 1 \cdot 1 = a^2 - 4"))
sol = sp.solve(sp.Eq(D, 0), a)
V.ok(sorted(sol) == [-2, 2] and sp.expand((a - 2) * (a + 2) - (a**2 - 4)) == 0,
     "a² − 4 = 0 ⇔ (a − 2)(a + 2) = 0, con soluciones a = ±2",
     en=("solucion", r"\M{a^2 - 4 = 0 \iff (a - 2)(a + 2) = 0}"))
V.ok(all(doble(f.subs(a, av), r) for av, r in ((2, -1), (-2, 1))) and sp.expand(f.subs(a, 2) - (x + 1)**2) == 0
     and sp.expand(f.subs(a, -2) - (x - 1)**2) == 0,
     "con a = ±2, f = (x ± 1)²: raíz doble en x = ∓1; tangente al eje en (−1, 0) y (1, 0)",
     en=[("solucion", "Con $a = 2$"), ("solucion", "Con $a = -2$")])
V.ok(all((len(sp.solve(f.subs(a, av), x)) == 1) == (abs(av) == 2) == (sp.discriminant(f.subs(a, av), x) == 0)
         == any(doble(f.subs(a, av), r_) for r_ in sp.solve(f.subs(a, av), x))
         for av in (-3, -2, -1, 0, 1, 2, 3)),
     "tangente al eje (f(x₀) = f′(x₀) = 0) ⇔ raíz doble ⇔ D = 0 ⇔ a = ±2 (probado con a = −3, …, 3)",
     en=("solucion", "La tangencia al eje equivale a raíz doble"))
V.clave([2, -2], orden_libre=True)

# Figura (figuras/solucion.tex): ventana x ∈ [−2.5, 2.5], y ∈ [−0.5, 4.3]
V.ok(f.subs(a, 2).subs(x, -1) == 0 and f.subs(a, -2).subs(x, 1) == 0, "figura: puntos de tangencia (−1, 0) y (1, 0)")
V.ok(f.subs(a, 0) == x**2 + 1 and sp.discriminant(f.subs(a, 0), x) == -4,
     "figura: la discontinua es a = 0, y = x² + 1, D = −4 < 0")
V.ok(all(-0.5 <= float(v) <= 4.3 for v in [(-2.5 + 1)**2, (1.05 + 1)**2, (2.5 - 1)**2, (-1.05 - 1)**2, 1.75**2 + 1, 4.0]),
     "figura: las ramas dibujadas (hasta x = ±2.5, ±1.05, ±1.75) y el rótulo a = 0 (y = 4) caben en la ventana")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: y = x² + px + q
g = x**2 + p * x + q
V.ok(sp.expand(g - ((x + p / 2)**2 + q - p**2 / 4)) == 0, "completar el cuadrado: x² + px + q = (x + p/2)² + q − p²/4",
     en=("solucion", r"\M{x^2 + px + q = \left(x + \dfrac{p}{2}\right)^2 + q - \dfrac{p^2}{4}}"))
V.confirmar("solucion", "y_v", q - p**2 / 4)
V.ok(sp.solve(sp.diff(g, x), x) == [-p / 2] and sp.simplify(g.subs(x, -p / 2) - (q - p**2 / 4)) == 0,
     "vértice: (−p/2, q − p²/4)", en=("solucion", "El vértice es"))
V.ok(sp.solve(sp.Eq(q - p**2 / 4, 0), q) == [p**2 / 4] and sp.expand(sp.discriminant(g, x) - (p**2 - 4 * q)) == 0
     and sp.solve(sp.Eq(1 - p**2 / 4, 0), p) == [-2, 2],
     "vértice sobre el eje ⇔ q = p²/4 ⇔ p² = 4q (D = p² − 4q = 0); con q = 1, p = ±2",
     en=[("solucion", "Tangente al eje $x$ si y solo si el vértice")])
V.ok(sp.solveset(a**2 - 4 > 0, a, R) == sp.Union(sp.Interval.open(-sp.oo, -2), sp.Interval.open(2, sp.oo))
     and sp.solveset(a**2 - 4 < 0, a, R) == sp.Interval.open(-2, 2),
     "D > 0 ⇔ a < −2 o a > 2 (dos puntos); D < 0 ⇔ −2 < a < 2 (ninguno)",
     en=("solucion", "Dos puntos comunes si $p^2 > 4q$"))
# 2.2 Método directo y general
# El método directo es «raíz doble ⇔ cuadrado perfecto», más rápido y con el alcance dicho en el rótulo
V.ok(sp.expand((x + 1)**2) == x**2 + 2 * x + 1 and sp.expand((x - 1)**2) == x**2 - 2 * x + 1
     and sorted([2, -2]) == sorted(sp.solve(sp.Eq(a**2, 4), a)) and 1 == (+1)**2 == (-1)**2,
     "método directo: 1 = (±1)² ⇒ x² + ax + 1 = (x ± 1)² = x² ± 2x + 1 ⇒ a = ±2",
     en=("solucion", "Raíz doble equivale a cuadrado perfecto"))
V.ok(sorted(sp.solve(sp.discriminant(4 * x**2 + a * x + 1, x), a)) == [-4, 4]
     and sp.expand((2 * x + 1)**2) == 4 * x**2 + 4 * x + 1 and sp.expand((2 * x - 1)**2) == 4 * x**2 - 4 * x + 1
     and sp.discriminant(x**2 + a * x + 2, x) == a**2 - 8,
     "rótulo del método directo: con coeficientes extremos cuadrados perfectos, 4x² + ax + 1 = (2x ± 1)², a = ±4 (D = 0); con x² + ax + 2 (2 no es cuadrado) no sirve y queda D = a² − 8")
V.ok(sp.diff(f, x) == 2 * x + a and sp.solve(sp.diff(f, x), x) == [-a / 2], "método general: f′(x) = 2x + a ⇒ x₀ = −a/2",
     en=("solucion", "$f'(x) = 2x + a$, de donde $f'(x_0) = 0$"))
V.ok(sp.simplify(f.subs(x, -a / 2) - (1 - a**2 / 4)) == 0 and sp.simplify(f.subs(x, -a / 2) - (a**2 / 4 - a**2 / 2 + 1)) == 0
     and sp.solve(sp.Eq(1 - a**2 / 4, 0), a) == [-2, 2],
     "método general: f(x₀) = a²/4 − a²/2 + 1 = 1 − a²/4 = 0 ⇒ a² = 4",
     en=("solucion", r"\M{f(x_0) = \dfrac{a^2}{4} - \dfrac{a^2}{2} + 1 = 1 - \dfrac{a^2}{4} = 0}"))
V.ok(f.subs({a: 2, x: -1}) == 0 and sp.diff(f, x).subs({a: 2, x: -1}) == 0,
     "método general: con a = 2, f(−1) = 0 y f′(−1) = 0",
     en=("solucion", "Tangente al eje $x$ en $x_0$: $f(x_0) = 0$ y $f'(x_0) = 0$"))

# 2.3 Remisiones: método general sin discriminante y D = 0 entre recta y parábola
import comun  # noqa: E402
_csv = {rr["id"]: rr for rr in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
a15, b15, a18, b18, mm = V.simbolos("a15 b15 a18 b18 mm")
P15 = x**3 - 4 * x**2 + a15 * x + b15
s15 = sp.solve([P15.subs(x, 3), sp.diff(P15, x).subs(x, 3)], [a15, b15], dict=True)[0]
P18 = x**4 + a18 * x**3 + a18 * x**2 + b18 * x - 6
s18 = sp.solve([P18.subs(x, 1), sp.diff(P18, x).subs(x, 1)], [a18, b18], dict=True)[0]
V.ok(s15 == {a15: -3, b15: 18} and s18 == {a18: -3, b18: 11}
     and _csv["B2015-3"]["clave"].startswith("-3 | 18") and _csv["B2018-1-3"]["clave"].startswith("-3 | 11"),
     "B2018-1-3 (divisible por (x − 1)²) y B2015-3 (cúbica tangente al eje x en x = 3): f(x₀) = f′(x₀) = 0 da las claves oficiales (−3, 11) y (−3, 18)")
cubica = sp.expand(P15.subs(s15))
V.ok(sp.expand(cubica - (x - 3)**2 * (x + 2)) == 0 and doble(cubica, 3) and sorted(sp.solve(cubica, x)) == [-2, 3]
     and cubica.subs(x, -2) == 0 and sp.diff(cubica, x).subs(x, -2) != 0,
     "B2015-3: el eje es tangente a la cúbica en x = 3 y la corta además en otro punto (raíz simple): tangente ≠ un único punto común")
# B2013-3: y = mx tangente a la rama reflejada y = −x² + 3x − 2 ⇒ D = 0 de x² − (3 − m)x + 2 en m = 3 − 2√2 (extremo de la clave)
V.ok(sp.solve(sp.discriminant(x**2 - (3 - mm) * x + 2, x), mm) == [3 - 2 * sp.sqrt(2), 3 + 2 * sp.sqrt(2)]
     and r"0 < m < 3 - 2\sqrt{2}" in _csv["B2013-3"]["respuesta_oficial"],
     "B2013-3: D = 0 entre y = mx y la parábola reflejada da m = 3 − 2√2, el extremo de la clave oficial")
# B2025-2 (2): la tangente común y = (2/√e)x + 2 a C₂ (parábola) tiene D = 0 y a C₁ (logaritmo) f = f′ en x = √e/2
e_ = sp.E
a25 = 2 - 1 / (2 * e_)
rc = 2 / sp.sqrt(e_) * x + 2
V.ok(sp.simplify(sp.discriminant(sp.expand(-2 * x**2 + a25 - rc), x)) == 0
     and sp.simplify(sp.log(2 * (sp.sqrt(e_) / 2)) + sp.Rational(5, 2) - rc.subs(x, sp.sqrt(e_) / 2)) == 0
     and sp.simplify(1 / (sp.sqrt(e_) / 2) - 2 / sp.sqrt(e_)) == 0
     and r"\sqrt{e}" in _csv["B2025-2"]["respuesta_oficial"],
     "B2025-2: la tangente común y = (2/√e)x + 2 a C₂ = −2x² + a (a = 2 − 1/2e) tiene D = 0 con la parábola y es tangente a C₁ en x = √e/2 (clave oficial √e, 2)")

# =============================================================================================
# 3. Trampa (la letra a de la fórmula y la del enunciado)
# =============================================================================================
Dt = a**2 - 4 * a * 1
V.ok(sorted(sp.solve(Dt, a)) == [0, 4], "Trampa: D = a² − 4a·1 da a = 0 o a = 4 (falso)")
V.ok(sp.discriminant(f.subs(a, 4), x) == 12 and sp.discriminant(f.subs(a, 0), x) == -4 and 16 - 4 == 12,
     "Trampa: con a = 4, D = 16 − 4 = 12 > 0 (corta el eje); con a = 0, D = −4 < 0 (no lo alcanza)")
V.ok(sp.expand((x + 1)**2) == f.subs(a, 2) and sp.discriminant(f.subs(a, 4), x) != 0 and sp.discriminant(f.subs(a, 0), x) != 0
     and f.subs(a, 0) == x**2 + 1 and sp.solveset(x**2 + 1 < 1, x, R) == sp.S.EmptySet
     and sp.solveset(sp.Eq(x**2 + 1, 0), x, R) == sp.S.EmptySet,
     "Trampa, comprobación: con a = 2 es (x + 1)²; con a = 4 y con a = 0 no es un cuadrado perfecto (y = x² + 1 ≥ 1 no alcanza el eje)")

# Lo que te llevas: Ax² + Bx + C tangente al eje x ⇔ B² = 4AC ⇔ vértice sobre el eje; con A = 1, B = p, C = q: p² = 4q
A_, B_, C_ = V.simbolos("A B C")
V.ok(sp.expand(sp.discriminant(A_ * x**2 + B_ * x + C_, x) - (B_**2 - 4 * A_ * C_)) == 0
     and sp.simplify((A_ * x**2 + B_ * x + C_).subs(x, -B_ / (2 * A_)) - (C_ - B_**2 / (4 * A_))) == 0
     and sp.simplify(sp.discriminant(A_ * x**2 + B_ * x + C_, x).subs({A_: 1, B_: p, C_: q}) - (p**2 - 4 * q)) == 0,
     "regla 2: Ax² + Bx + C tangente al eje x ⇔ B² = 4AC (vértice sobre el eje); el caso mónico A = 1, B = p, C = q es p² = 4q (Generalización)")
# La hipótesis A ≠ 0 de la regla 2 es necesaria. Con A ≠ 0 (símbolo no nulo),
# Ax² + Bx + C = A(x + B/2A)² − (B² − 4AC)/4A: el vértice está sobre el eje ⇔ B² = 4AC. Con A = B = 0
# y C = 1 se cumple B² = 4AC, pero y = 1 es una recta horizontal que no toca el eje x.
An = sp.Symbol("An", nonzero=True)
V.ok(sp.simplify(An * x**2 + B_ * x + C_ - (An * (x + B_ / (2 * An))**2 - (B_**2 - 4 * An * C_) / (4 * An))) == 0
     and (B_**2 - 4 * A_ * C_).subs({A_: 0, B_: 0, C_: 1}) == 0
     and sp.solveset(sp.Eq(sp.Integer(1), 0), x, R) == sp.S.EmptySet,
     "regla 2, hipótesis A ≠ 0: con A ≠ 0, Ax² + Bx + C = A(x + B/2A)² − (B² − 4AC)/4A; sin ella, A = B = 0, C = 1 cumple B² = 4AC y y = 1 no toca el eje")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: y = 4x² + ax + 9
fg = 4 * x**2 + a * x + 9
Dg = sp.discriminant(fg, x)
V.confirmar("respuestas", "D", sp.expand(Dg))
V.ok(sp.expand(Dg - (a**2 - 4 * 4 * 9)) == 0 and sp.expand(Dg - (a**2 - 144)) == 0, "gemela: D = a² − 4·4·9 = a² − 144",
     en=("respuestas", r"\M{D = a^2 - 4 \cdot 4 \cdot 9 = a^2 - 144}"))
V.ok(sp.expand(fg.subs(a, 0) - (4 * x**2 + 9)) == 0, "gemela: ecuación de intersección con el eje x",
     en=("respuestas", r"\M{4x^2 + ax + 9 = 0}"))
V.ok(sorted(sp.solve(Dg, a)) == [-12, 12] and sp.expand((a - 12) * (a + 12) - (a**2 - 144)) == 0,
     "gemela: D = 0 ⇔ (a − 12)(a + 12) = 0 ⇒ a = ±12", en=("respuestas", r"\M{D = 0 \iff (a - 12)(a + 12) = 0}"))
V.ok(sp.expand(fg.subs(a, 12) - (2 * x + 3)**2) == 0 and sp.expand(fg.subs(a, -12) - (2 * x - 3)**2) == 0
     and sp.solve(fg.subs(a, 12), x) == [sp.Rational(-3, 2)] and sp.solve(fg.subs(a, -12), x) == [sp.Rational(3, 2)],
     "gemela: con a = ±12, 4x² ± 12x + 9 = (2x ± 3)²; raíces dobles x = ∓3/2",
     en=[("respuestas", "Con $a = 12$"), ("respuestas", "Con $a = -12$")])
V.ok([-12, 12] != [-2, 2], "gemela: la respuesta (±12) no coincide con la del oficial (±2)")
V.ok(sp.discriminant(fg.subs(a, 6), x) == 36 - 144 < 0 and sorted(sp.solve(a**2 - 4 * 9, a)) == [-6, 6],
     "gemela, «Si se obtuvo»: a² = 36 da a = ±6, y con a = 6, D = −108 < 0")

# Variación: la recta y = kx − 1 y la parábola y = x² + x + 3
v = x**2 + x + 3
rv = k * x - 1
inter = sp.expand(v - rv)
V.ok(sp.expand(inter - (x**2 + (1 - k) * x + 4)) == 0, "variación: x² + x + 3 = kx − 1 ⇔ x² + (1 − k)x + 4 = 0",
     en=("respuestas", r"\M{x^2 + x + 3 = kx - 1 \iff x^2 + (1 - k)x + 4 = 0}"))
Dv = sp.discriminant(inter, x)
V.confirmar("respuestas", "D", sp.expand(Dv))
V.ok(sp.expand(Dv - ((1 - k)**2 - 4 * 1 * 4)) == 0 and sp.expand(Dv - ((1 - k)**2 - 16)) == 0, "variación: D = (1 − k)² − 16",
     en=("respuestas", r"\M{D = (1 - k)^2 - 4 \cdot 1 \cdot 4 = (1 - k)^2 - 16}"))
V.ok(sp.expand(((1 - k) - 4) * ((1 - k) + 4) - Dv) == 0 and sp.expand((k + 3) * (k - 5) - Dv) == 0
     and sorted(sp.solve(Dv, k)) == [-3, 5],
     "variación: D = {(1 − k) − 4}{(1 − k) + 4} = (k + 3)(k − 5); k = 5 o k = −3",
     en=[("respuestas", r"\Ini{D}{= \{(1 - k) - 4\}\{(1 - k) + 4\}}"), ("respuestas", r"\Sig{= (k + 3)(k - 5)}"),
         ("respuestas", "$D = 0$ si y solo si $k = 5$ o $k = -3$")])
pts = {}
for kv in (5, -3):
    xr = sp.solve(sp.expand(inter.subs(k, kv)), x)
    pts[kv] = (xr[0], kv * xr[0] - 1)
V.ok(pts == {5: (2, 9), -3: (-2, 5)} and sp.expand(inter.subs(k, 5) - (x - 2)**2) == 0
     and sp.expand(inter.subs(k, -3) - (x + 2)**2) == 0
     and all(len(sp.solve(inter.subs(k, kv), x)) == 1 for kv in (5, -3)),
     "variación: k = 5 → (x − 2)², (2, 9); k = −3 → (x + 2)², (−2, 5); raíz doble en ambos",
     en=[("respuestas", "Con $k = 5$"), ("respuestas", "Con $k = -3$")])
V.ok(v.subs(x, 2) == 9 and v.subs(x, -2) == 5 and sp.diff(v, x).subs(x, 2) == 5 and sp.diff(v, x).subs(x, -2) == -3,
     "variación: los puntos están en la parábola y las pendientes f′(2) = 5, f′(−2) = −3 coinciden con k",
     en=("respuestas", r"\M{2^2 + 2 + 3 = 9,\quad (-2)^2 + (-2) + 3 = 5}"))
V.ok(sorted(sp.solve(sp.discriminant(sp.expand(v - (-k * x - 1)), x), k)) == [-5, 3],
     "variación, «Si se obtuvo»: con el signo de k cambiado, k = 3 y k = −5")

# Transferencia: recta x + y = k y circunferencia x² + y² = 8
ci = sp.expand(x**2 + (k - x)**2 - 8)
V.ok(sp.expand(ci - (2 * x**2 - 2 * k * x + k**2 - 8)) == 0, "transferencia: x² + (k − x)² = 8 ⇔ 2x² − 2kx + k² − 8 = 0",
     en=("respuestas", r"\M{x^2 + (k - x)^2 = 8 \iff 2x^2 - 2kx + k^2 - 8 = 0}"))
Dt4 = sp.expand(sp.discriminant(ci, x) / 4)
V.confirmar("respuestas", "D4", Dt4)
V.ok(sp.expand((-k)**2 - 2 * (k**2 - 8) - Dt4) == 0 and Dt4 == 16 - k**2,
     "transferencia: D/4 = (−k)² − 2(k² − 8) = 16 − k²",
     en=("respuestas", r"\M{\dfrac{D}{4} = (-k)^2 - 2(k^2 - 8) = 16 - k^2}"))
V.ok(sorted(sp.solve(16 - k**2, k)) == [-4, 4], "transferencia: 16 − k² = 0 ⇔ k = ±4",
     en=("respuestas", r"\M{16 - k^2 = 0 \iff k = 4 \ \text{o}\ k = -4}"))
V.ok(sp.expand(ci.subs(k, 4) - 2 * (x - 2)**2) == 0 and sp.expand(ci.subs(k, -4) - 2 * (x + 2)**2) == 0
     and (4 - 2) == 2 and (-4 + 2) == -2,
     "transferencia: k = 4 → 2(x − 2)², (2, 2); k = −4 → 2(x + 2)², (−2, −2)",
     en=[("respuestas", "Con $k = 4$"), ("respuestas", "Con $k = -4$")])
V.ok(2**2 + 2**2 == 8 and (-2)**2 + (-2)**2 == 8, "transferencia: (2, 2) y (−2, −2) están en la circunferencia",
     en=("respuestas", r"\M{2^2 + 2^2 = 8,\quad (-2)^2 + (-2)^2 = 8}"))
V.ok(sp.Abs(4) / sp.sqrt(2) == 2 * sp.sqrt(2) == sp.sqrt(8),
     "transferencia: distancia del centro a la recta x + y = 4 es 4/√2 = 2√2 = √8, el radio",
     en=("respuestas", r"\M{\dfrac{\lvert 4 \rvert}{\sqrt{2}} = 2\sqrt{2} = \sqrt{8}}"))
V.ok(sp.solve(ci.subs(k, -4), x) == [-2], "transferencia, «Si se obtuvo»: x + y = −4 es tangente en (−2, −2)")

# =============================================================================================
# 5. Forma
# =============================================================================================
import re  # noqa: E402
_sol = (Path(__file__).resolve().parent / "solucion.tex").read_text(encoding="utf-8")
_sol = "\n".join(l for l in _sol.splitlines() if not l.lstrip().startswith("%"))
# 5.1 ESTANDAR §4.4: las casillas de \Respuesta van en el orden de la clave, aunque sean
# intercambiables (V.clave usa orden_libre=True y no lo detecta).
_impresas = re.findall(r"\\Valor\{(\d+)\}\{\$?([^{}$]*)\$?\}", _sol)
_orden_clave = [o.strip() for o in V.fila["clave"].split(" | ")]
V.ok([n for n, _ in _impresas] == ["1", "2"] and [v.strip() for _, v in _impresas] == _orden_clave,
     f"respuesta impresa en el orden de la clave: {[v for _, v in _impresas]} = {_orden_clave}")
# 5.2 ESTANDAR §8, fila del nivel 1: Solución 4–8 renglones, Discusión 1–2 apartados, 1–2 reglas.
# (La extensión en páginas, 1–1.5, y las líneas de Estrategia y Trampa se miden en la vista previa.)
_cuerpo = re.search(r"\\begin\{Solucion\}(.*?)\\end\{Solucion\}", _sol, re.S).group(1)
_n_f = len(re.findall(r"^\s*\\F\{", _cuerpo, re.M))
_n_ap = len(re.findall(r"\\Apartado\{", _sol))
_n_reg = len(re.findall(r"\\Regla\b", _sol))
V.ok(V.fila["dificultad"] == "1" and 4 <= _n_f <= 8 and 1 <= _n_ap <= 2 and 1 <= _n_reg <= 2,
     f"extensión del nivel 1: {_n_f} renglones en la Solución (4–8), {_n_ap} apartados (1–2), {_n_reg} reglas (1–2)")

# =============================================================================================
# Extensión medida en la vista previa (ESTANDAR §8 y §14).
# Lee el PDF que deja `python scripts/build.py --item <id>` (salida/build/previa_<id>/, clase
# definitiva). Si falta o es anterior a solucion.tex, enunciado.tex o las figuras, la medida queda
# [PENDIENTE] y solo valen las cuentas del código fuente.
# =============================================================================================
def medir_previa(V):
    """Páginas de la Solución (de la Estrategia al final de «Lo que te llevas») y líneas de la
    Estrategia y de la Trampa, medidas con PyMuPDF. None si no hay vista previa al día."""
    carpeta = Path(__file__).resolve().parent
    pdf = carpeta.parents[2] / "salida" / "build" / f"previa_{V.id}" / f"previa_{V.id}.pdf"
    fuentes = [carpeta / "solucion.tex", carpeta / "enunciado.tex", *(carpeta / "figuras").glob("*.tex")]
    if not pdf.exists() or pdf.stat().st_mtime < max(f.stat().st_mtime for f in fuentes if f.exists()):
        print(f"[PENDIENTE] extensión en páginas: falta la vista previa al día (python scripts/build.py --item {V.id})")
        return None
    try:
        import pymupdf as fz
    except ImportError:
        import fitz as fz
    MM = 72 / 25.4
    ARRIBA, ABAJO = 24 * MM, 720 - 18 * MM          # caja de texto de mextestilo.sty (top 24 mm, bottom 18 mm)
    CAJA = ABAJO - ARRIBA
    lineas = []                                      # (página, y0, y1, x0, texto, cuerpo de letra)
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    if ARRIBA - 10 <= y0 and y1 <= ABAJO + 2 and 50 <= x0 <= 460:
                        lineas.append((np_, y0, y1, x0, "".join(s["text"] for s in ln["spans"]).strip(),
                                       max((s["size"] for s in ln["spans"]), default=0)))

    def primera(texto, desde=(-1, 0)):
        return next((l for l in lineas if l[4] == texto and (l[0], l[1]) > desde), None)

    est = primera("Estrategia")
    sol = primera("Solución", (est[0], est[1]))
    tra = next(l for l in lineas if l[4].endswith("Trampa") and (l[0], l[1]) > (sol[0], sol[1]))
    lqt = primera("Lo que te llevas", (tra[0], tra[1]))
    pra = primera("Práctica", (lqt[0], lqt[1]))
    fin = max(l[2] for l in lineas if l[0] == lqt[0] and l[1] > lqt[1] and (pra is None or pra[0] != lqt[0] or l[1] < pra[1]))
    inicio = est[1] - 4                                # el filete superior de la banda
    paginas = (fin - inicio) / CAJA if est[0] == lqt[0] else \
        (ABAJO - inicio) / CAJA + (lqt[0] - est[0] - 1) + (fin - ARRIBA) / CAJA

    def renglones(desde, hasta, xmax, cuerpo_min=0):
        # cuerpo_min excluye el pie de la figura lateral (8.5 pt, bajo la banda), que no es texto del bloque
        ys = sorted(l[2] for l in lineas if (desde[0], desde[1] - 2) <= (l[0], l[1]) < (hasta[0], hasta[1] - 2) and l[3] < xmax
                    and l[5] >= cuerpo_min)
        return sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)

    return {"paginas": round(paginas, 2),
            "estrategia": renglones(est, sol, 320, 9.5), # la figura lateral empieza en x > 320; su pie va en 8.5 pt
            "trampa": renglones((tra[0], tra[2]), lqt, 460)}


_m = medir_previa(V)
if _m:
    # Fila del nivel 1: Estrategia 3–5 líneas, Trampa 4–6 líneas, Solución 1–1.5 pp (se admite
    # 0.05 de redondeo en la medida, que incluye el filete y el respiro de los bloques).
    V.ok(3 <= _m["estrategia"] <= 5, f"extensión del nivel 1 (vista previa): Estrategia de {_m['estrategia']} líneas (3–5)")
    V.ok(4 <= _m["trampa"] <= 6, f"extensión del nivel 1 (vista previa): Trampa de {_m['trampa']} líneas (4–6)")
    V.ok(1 <= _m["paginas"] <= 1.55, f"extensión del nivel 1 (vista previa): Solución de {_m['paginas']} páginas (1–1.5)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
import re  # noqa: E402


def _num(tok):
    """Casilla de una clave del CSV como número cuando es entero, decimal o \\dfrac{p}{q}; si no, la cadena."""
    tok = tok.replace(" ", "")
    m_ = re.fullmatch(r"(-?)\\dfrac\{(\d+)\}\{(\d+)\}", tok)
    if m_:
        return sp.Rational(int(m_[2]), int(m_[3])) * (-1 if m_[1] else 1)
    return sp.Rational(tok) if re.fullmatch(r"-?\d+(\.\d+)?", tok) else tok


claves_num = {i_: [_num(c_.strip()) for c_ in r_["clave"].split("|")] for i_, r_ in _csv.items() if i_ != "B2006-1-2"}


def repite_clave(valores):
    """Oficiales (anteriores o posteriores) cuya clave tiene exactamente estas casillas (mismo conjunto)."""
    mios = {sp.nsimplify(v_) for v_ in valores}
    return [i_ for i_, cl_ in claves_num.items() if set(cl_) == mios]


bb = sp.Symbol("bb", real=True)

# --- Combinada: CUA.DISC (tangencia) + CUA.VERT (valor mínimo y su máximo respecto de a)
fc = x**2 - 2 * a * x + 3 * a + 4
Dc = sp.discriminant(fc, x)
mc = -a**2 + 3 * a + 4
V.ok(sp.expand(Dc / 4 - ((-a)**2 - 1 * (3 * a + 4))) == 0 and sp.expand(Dc / 4 - (a**2 - 3 * a - 4)) == 0,
     "combinada (1): D/4 = (−a)² − 1·(3a + 4) = a² − 3a − 4, con b′ = −a",
     en=("respuestas:combinada", r"\M{\dfrac{D}{4} = (-a)^2 - 1 \cdot (3a + 4) = a^2 - 3a - 4}"))
a_tan = sp.solve(sp.Eq(Dc, 0), a)
V.ok(sp.expand((a - 4) * (a + 1) - (a**2 - 3 * a - 4)) == 0 and sorted(a_tan) == [-1, 4],
     "combinada (1): a² − 3a − 4 = (a − 4)(a + 1) = 0 ⇔ a = 4 o a = −1",
     en=("respuestas:combinada", r"\M{a^2 - 3a - 4 = (a - 4)(a + 1) = 0}"))
V.ok(sp.expand(fc.subs(a, 4) - (x - 4)**2) == 0 and sp.expand(fc.subs(a, -1) - (x + 1)**2) == 0
     and doble(fc.subs(a, 4), 4) and doble(fc.subs(a, -1), -1)
     and all(sp.discriminant(fc.subs(a, av), x) != 0 for av in (0, 1, 2, 3, 5, -2)),
     "combinada (1): con a = 4, f = (x − 4)²; con a = −1, f = (x + 1)²; con otros a (0, 1, 2, 3, 5, −2) no es tangente",
     en=("respuestas:combinada", r"Con $a = 4$: $x^2 - 8x + 16 = (x - 4)^2$"))
V.ok(sp.simplify(sp.minimum(fc, x, R) - mc) == 0 and sp.solve(sp.diff(fc, x), x) == [a]
     and sp.simplify(fc.subs(x, a) - mc) == 0 and sp.diff(fc, x, 2) == 2 > 0,
     "combinada (2): el mínimo de f está en x = a y vale m(a) = −a² + 3a + 4",
     en=("respuestas:combinada", r"El mínimo está en el vértice, $x = a$"))
V.ok(sp.expand(-(a - sp.Rational(3, 2))**2 + sp.Rational(25, 4) - mc) == 0 and sp.Rational(9, 4) + 4 == sp.Rational(25, 4),
     "combinada (2): m(a) = −(a − 3/2)² + 25/4",
     en=("respuestas:combinada", r"\M{m(a) = -\left(a - \dfrac{3}{2}\right)^2"))
V.ok(sp.solve(sp.diff(mc, a), a) == [sp.Rational(3, 2)] and sp.diff(mc, a, 2) == -2 < 0
     and mc.subs(a, sp.Rational(3, 2)) == sp.Rational(25, 4)
     and all(mc.subs(a, av) <= sp.Rational(25, 4) for av in [sp.Rational(n_, 8) for n_ in range(-40, 80)])
     and sum(mc.subs(a, sp.Rational(n_, 8)) == sp.Rational(25, 4) for n_ in range(-40, 80)) == 1,
     "combinada (2): m es cóncava, con máximo único en a = 3/2, donde vale 25/4 (en la malla de 1/8 ningún a lo supera)",
     en=("respuestas:combinada", r"Coeficiente principal $-1 < 0$"))
V.ok(mc.subs(a, 4) == -16 + 12 + 4 == 0 and mc.subs(a, -1) == -1 - 3 + 4 == 0
     and sorted(sp.solve(sp.Eq(mc, 0), a)) == sorted(a_tan) and sp.expand(Dc / 4 + mc) == 0,
     "combinada: m(4) = m(−1) = 0 y, en general, D/4 = −m(a): tangente al eje x ⇔ m(a) = 0",
     en=("respuestas:combinada", r"Comprobación: $m(4) = -16 + 12 + 4 = 0$"))
fmax = sp.expand(fc.subs(a, sp.Rational(3, 2)))
V.ok(fmax == x**2 - 3 * x + sp.Rational(17, 2) and fmax.subs(x, sp.Rational(3, 2)) == sp.Rational(25, 4)
     and sp.Rational(9, 4) - sp.Rational(9, 2) + sp.Rational(17, 2) == sp.Rational(25, 4)
     and sp.minimum(fmax, x, R) == sp.Rational(25, 4) and 3 * sp.Rational(3, 2) + 4 == sp.Rational(17, 2),
     "combinada (2): con a = 3/2, f = x² − 3x + 17/2 y su mínimo es 25/4 en x = 3/2",
     en=("respuestas:combinada", r"Con $a = \frac{3}{2}$: $f(x) = x^2 - 3x"))
V.ok(sp.Rational(3, 2) != mc.subs(a, sp.Rational(3, 2)) == sp.Rational(25, 4),
     "combinada, «Si se obtuvo 3/2 como valor máximo»: 3/2 es el valor de a; el máximo es m(3/2) = 25/4")
V.ok(repite_clave([4, -1]) == [] and repite_clave([sp.Rational(3, 2), sp.Rational(25, 4)]) == []
     and repite_clave([sp.Rational(25, 4)]) == [] and repite_clave([sp.Rational(3, 2)]) == [],
     "combinada: las respuestas (a = 4 o −1; a = 3/2 y máximo 25/4) no son la clave de ningún oficial")

# --- Inversa: tangente al eje x en x = 3 (mónica), y tangente al eje x pasando por (1, 9)
fi = x**2 + a * x + bb
s1 = sp.solve([fi.subs(x, 3), sp.diff(fi, x).subs(x, 3)], [a, bb], dict=True)
V.ok(s1 == [{a: -6, bb: 9}] and sp.expand((x - 3)**2 - (x**2 - 6 * x + 9)) == 0
     and sp.expand(fi.subs(s1[0]) - (x - 3)**2) == 0 and doble(fi.subs(s1[0]), 3),
     "inversa (1): una mónica con raíz doble en x = 3 es (x − 3)² = x² − 6x + 9",
     en=("respuestas:inversa", r"(x - 3)^2 = x^2 - 6x + 9"))
V.ok(len(s1) == 1 and s1[0][a] == -6 and s1[0][bb] == 9,
     "inversa (1): f(3) = 0 y f′(3) = 0 dan una sola solución, a = −6 y b = 9",
     en=("respuestas:inversa", "Igualar los coeficientes"))
V.ok(sp.discriminant(x**2 - 6 * x + 9, x) == (-6)**2 - 4 * 9 == 0 and -sp.Rational(-6, 2) == 3
     and doble(x**2 - 6 * x + 9, 3),
     "inversa (1): D = 36 − 36 = 0 y la raíz doble es −a/2 = 3",
     en=("respuestas:inversa", r"Comprobación: $D = (-6)^2 - 4 \cdot 9 = 0$"))
V.ok(sp.solve(sp.Eq(fi.subs(x, 1), 9), bb) == [8 - a],
     "inversa (2): pasar por (1, 9) es 1 + a + b = 9, de donde b = 8 − a",
     en=("respuestas:inversa", r"\M{1 + a + b = 9}"))
V.ok(sp.expand(sp.discriminant(fi, x) - (a**2 - 4 * bb)) == 0 and a**2 - 4 * bb == sp.discriminant(x**2 + a * x + bb, x),
     "inversa (2): D = a² − 4b con coeficientes 1, a y b",
     en=("respuestas:inversa", r"\M{D = a^2 - 4b = 0}"))
V.ok(sp.expand(a**2 - 4 * (8 - a) - (a**2 + 4 * a - 32)) == 0 and sp.expand((a + 8) * (a - 4) - (a**2 + 4 * a - 32)) == 0
     and sorted(sp.solve(a**2 + 4 * a - 32, a)) == [-8, 4],
     "inversa (2): a² − 4(8 − a) = a² + 4a − 32 = (a + 8)(a − 4) = 0",
     en=("respuestas:inversa", r"\M{a^2 - 4(8 - a)"))
s2 = sp.solve([sp.Eq(fi.subs(x, 1), 9), sp.Eq(sp.discriminant(fi, x), 0)], [a, bb], dict=True)
V.ok(len(s2) == 2 and {(d_[a], d_[bb]) for d_ in s2} == {(-8, 16), (4, 4)}
     and all(sp.expand(fi.subs(d_) - (x - r_)**2) == 0 for d_, r_ in zip(sorted(s2, key=lambda e_: e_[a]), (4, -2))),
     "inversa (2): el sistema «pasa por (1, 9) y D = 0» tiene exactamente dos soluciones: (a, b) = (−8, 16) y (4, 4)",
     en=("respuestas:inversa", "$a = -8$, con $b = 16$"))
V.ok(sp.expand((x - 4)**2).subs(x, 1) == 9 and sp.expand((x + 2)**2).subs(x, 1) == 9
     and sp.expand((x - 4)**2 - (x**2 - 8 * x + 16)) == 0 and sp.expand((x + 2)**2 - (x**2 + 4 * x + 4)) == 0,
     "inversa (2): x² − 8x + 16 = (x − 4)² y x² + 4x + 4 = (x + 2)² valen 9 en x = 1",
     en=("respuestas:inversa", r"Comprobación: $x^2 - 8x + 16 = (x - 4)^2$"))
V.ok(sp.discriminant(a**2 + 4 * a - 32, a) == 16 + 128 == 144 > 0 and doble(x**2 - 8 * x + 16, 4)
     and doble(x**2 + 4 * x + 4, -2) and 4 != -2,
     "inversa (2): a² + 4a − 32 tiene D = 144 > 0 (dos raíces distintas): dos parábolas, tangentes en x = 4 y en x = −2",
     en=("respuestas:inversa", "Hay dos parábolas"))
V.ok(len(s2) == 2 and all(d_[a] in (-8, 4) for d_ in s2),
     "inversa, «Si se obtuvo una sola parábola»: las dos raíces de a² + 4a − 32 = 0 dan parábolas válidas")
V.ok(repite_clave([-6, 9]) == [] and repite_clave([-8, 16, 4]) == [] and repite_clave([-8, 16]) == [],
     "inversa: las respuestas (a = −6, b = 9; (−8, 16) y (4, 4)) no son la clave de ningún oficial")


V.fin()
