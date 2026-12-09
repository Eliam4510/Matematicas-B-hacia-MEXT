"""Verificación de MEXT 2010 · Problema 1 (B2010-1).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la solución independiente (sympy) y la clave oficial;
  2. la Discusión (fórmula general con eje y dos valores, método general) y la Trampa;
  3. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  4. los datos de la figura;
  5. comprobación sobre los datos, remisiones (B2006-1-3, B2013-1-1, B2010-6), Regla 1 con
     intervalo (vértice dentro o fuera) y el inciso (3) de la transferencia (vértice fuera de un intervalo).
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, t, a, b, c, q, p, x1, x2, y1, y2 = V.simbolos("x t a b c q p x_1 x_2 y_1 y_2")
R = sp.S.Reals
OFICIAL = [3, 12, 5, -7]


def cuad_por_dos(pv, v1, v2):
    """Cuadrática a(x − pv)² + q con f(x1) = y1 y f(x2) = y2: devuelve (a, q) resolviendo el sistema."""
    (x1v, y1v), (x2v, y2v) = v1, v2
    s = sp.solve([sp.Eq(a * (x1v - pv)**2 + q, y1v), sp.Eq(a * (x2v - pv)**2 + q, y2v)], [a, q], dict=True)
    assert len(s) == 1
    return s[0][a], s[0][q]


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
a0, k0 = cuad_por_dos(2, (-2, 41), (5, 20))
V.ok((a0, k0) == (3, -7) and a0 > 0, "sistema 16a + q = 41, 9a + q = 20: a = 3, q = −7 (a > 0: hay mínimo)")
V.confirmar("solucion", "a", a0)
V.confirmar("solucion", "q", k0)
y0 = sp.expand(a0 * (x - 2)**2 + k0)
V.confirmar("solucion", "y", y0)
A0, B0, C0 = y0.coeff(x, 2), -y0.coeff(x, 1), y0.coeff(x, 0)       # y = A x² − B x + C
V.confirmar("solucion", "A", A0)
V.confirmar("solucion", "B", B0)
V.confirmar("solucion", "C", C0)
xv = sp.solve(sp.diff(y0, x), x)[0]
D0 = y0.subs(x, xv)
V.ok(xv == 2 and D0 == -7 and sp.diff(y0, x, 2) == 6 > 0, "mínimo de 3x² − 12x + 5: en x = 2 vale −7 (f″ = 6 > 0)")
V.confirmar("solucion", "D", D0)
V.ok(y0.subs(x, -2) == 41 and y0.subs(x, 5) == 20 and 12 + 24 + 5 == 41 and 75 - 60 + 5 == 20,
     "datos del enunciado: f(−2) = 41 y f(5) = 20")
V.clave([A0, B0, C0, D0])
V.ok(V.fila["pts_por_casilla"] == "2.5" and float(V.fila["pts_por_casilla"]) * 4 == float(V.fila["puntos"]) == 10.0,
     "nota de la respuesta: 2.5 puntos por casilla, 4 casillas = 10 puntos")
V.ok([A0, B0, C0, D0] == OFICIAL, "la solución coincide con la clave oficial 3 | 12 | 5 | −7")


# Renglones de la Solución que nombran el punto de evaluación o el vértice
canon = lambda av, kv, xx: av * (xx - 2)**2 + kv  # noqa: E731
V.ok(sp.solve(sp.diff(a * (x - 2)**2 + q, x), x) == [2] and sp.diff(a * (x - 2)**2 + q, x, 2) == 2 * a
     and sp.Gt(canon(3, k0, 4), canon(3, k0, 2)),
     "mínimo en x = 2 ⇔ vértice de abscisa 2 con a > 0: y = a(x − 2)² + q tiene f′(2) = 0 y f″ = 2a > 0",
     en=("solucion", r"Mínimo en $x = 2$: $y = a(x - 2)^2 + q$"))
V.ok(canon(a, q, -2) == 16 * a + q and (-2 - 2)**2 == 16,
     "x = −2: a(−2 − 2)² + q = 16a + q = 41",
     en=("solucion", r"$x = -2$: \M{a(-2 - 2)^2 + q = 16a + q = 41}"))
V.ok(canon(a, q, 5) == 9 * a + q and (5 - 2)**2 == 9,
     "x = 5: a(5 − 2)² + q = 9a + q = 20",
     en=("solucion", r"$x = 5$: \M{a(5 - 2)^2 + q = 9a + q = 20}"))
V.ok(canon(3, -7, 2) == -7 == k0 and (2 - 2)**2 == 0 and (A0, B0, C0) == (3, 12, 5),
     "A = 3, B = 12, C = 5 (B con el signo menos fuera) y valor mínimo f(2) = q = −7, porque (x − 2)² = 0 en el vértice",
     en=("solucion", r"valor mínimo $D = f(2) = q = -7$"))
V.ok(sp.solve(-b / (2 * a) - 2, b) == [-4 * a], "eje x = 2: −b/(2a) = 2 ⇔ b = −4a",
     en=("solucion", r"Eje $x = 2$: $-\dfrac{b}{2a} = 2$"))

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: eje x = p y dos valores
fk = lambda xx: a * (xx - p)**2 + q  # noqa: E731
dd = (x1 - p)**2 - (x2 - p)**2
V.ok(sp.expand((fk(x1) - fk(x2)) - a * dd) == 0, "f(x₁) − f(x₂) = a[(x₁ − p)² − (x₂ − p)²]: q desaparece",
     en=("solucion", r"restar $f(x_1)$ y $f(x_2)$ en forma canónica"))
sol_gen = sp.solve([sp.Eq(fk(x1), y1), sp.Eq(fk(x2), y2)], [a, q], dict=True)[0]
V.ok(sp.simplify(sol_gen[a] - (y1 - y2) / dd) == 0 and sp.simplify(sol_gen[q] - (y2 - sol_gen[a] * (x2 - p)**2)) == 0,
     "a = (y₁ − y₂)/[(x₁ − p)² − (x₂ − p)²] y q = y₂ − a(x₂ − p)²",
     en=("solucion", r"despejar; valen si $|x_1 - p| \neq |x_2 - p|$"))
V.ok(sp.simplify((y1 - y2) / dd - sp.Rational(41 - 20, 4**2 - 3**2)).subs({p: 2, x1: -2, y1: 41, x2: 5, y2: 20}) == 0
     and sp.Rational(41 - 20, 4**2 - 3**2) == 3,
     "la fórmula general con p = 2, (−2, 41) y (5, 20) da a = 21/7 = 3, el recuadro del método directo")
V.ok(sp.simplify(dd.subs(x2, 2 * p - x1)) == 0 and sp.simplify(fk(x1) - fk(2 * p - x1)) == 0,
     "si x₂ = 2p − x₁ (simétricos respecto del eje), f(x₁) = f(x₂) y el denominador vale 0")
V.ok(4 > 3 and 41 > 20 and sp.Rational(20 - 41, 7) == -3 < 0,
     "con 20 en x = −2 y 41 en x = 5 saldría a = (20 − 41)/7 = −3 < 0: sin mínimo")
V.ok(sp.expand(a * (x - p)**2 + q - (a * x**2 - 2 * a * p * x + (a * p**2 + q))) == 0
     and 2 * 3 * 2 == 12 and 3 * 2**2 - 7 == 5 and 12 - 7 == 5,
     "y = ax² − 2ap x + (ap² + q): B = 2ap = 12, C = ap² + q = 12 − 7 = 5")
V.ok(5 - sp.Rational(12**2, 4 * 3) == -7 and sp.Rational(12**2, 4 * 3) == 12 and sp.Rational(12, 2 * 3) == 2,
     "q = c − b²/(4a) = 5 − 144/12 = −7; −b/(2a) = 12/6 = 2")

# 2.2 Método directo y método general
V.ok(sp.Rational(41 - 20, 4**2 - 3**2) == 3 and 20 - 3 * 3**2 == -7 and abs(-2 - 2) == 4 and abs(5 - 2) == 3,
     "método directo: a = 21/7 = 3, q = 20 − 27 = −7; distancias al eje 4 y 3",
     en=("solucion", r"distancias al eje: $|-2 - 2| = 4$, $|5 - 2| = 3$"))
V.ok(sp.expand(3 * (x - 2)**2 - 7 - (3 * x**2 - 12 * x + 5)) == 0, "método directo: 3(x − 2)² − 7 = 3x² − 12x + 5")
Fg = a * x**2 + b * x + c
gen = sp.solve([sp.Eq(Fg.subs(x, -2), 41), sp.Eq(Fg.subs(x, 5), 20), sp.Eq(-b / (2 * a), 2)], [a, b, c], dict=True)
V.ok(len(gen) == 1 and gen[0] == {a: 3, b: -12, c: 5},
     "método general: 4a − 2b + c = 41, 25a + 5b + c = 20, b = −4a ⇒ a = 3, b = −12, c = 5")
V.confirmar("solucion", "a", gen[0][a])
V.confirmar("solucion", "b", gen[0][b])
V.confirmar("solucion", "c", gen[0][c])
V.ok(sp.expand(4 * a - 2 * (-4 * a)) == 12 * a and sp.expand(25 * a + 5 * (-4 * a)) == 5 * a
     and sp.solve(-b / (2 * a) - 2, b) == [-4 * a],
     "con b = −4a: 4a − 2b + c = 12a + c y 25a + 5b + c = 5a + c; −b/(2a) = 2 ⇔ b = −4a",
     en=("solucion", r"$b = -4a$: $4a + 8a$, $25a - 20a$"))
# Cada incógnita con su paso (§6.3): a al restar; b y c al sustituir a = 3
s12 = sp.solve([sp.Eq(12 * a + c, 41), sp.Eq(5 * a + c, 20)], [a, c], dict=True)
V.ok(s12 == [{a: 3, c: 5}] and sp.expand((12 * a + c) - (5 * a + c)) == 7 * a and 41 - 20 == 21,
     "método general: (12a + c) − (5a + c) = 7a = 41 − 20 = 21 ⇒ a = 3",
     en=("solucion", r"$7a = 21$, de donde $a = 3$"))
V.ok(-4 * 3 == -12 == gen[0][b] and 20 - 5 * 3 == 5 == gen[0][c],
     "método general: b = −4a = −12 y c = 20 − 5a = 20 − 15 = 5, cada uno con su sustitución",
     en=("solucion", r"$b = -4a = -12$ y $c = 20 - 5a = 20 - 15 = 5$"))

# =============================================================================================
# 3. Trampa: error de signo en la forma canónica, vértice en x = −2
# =============================================================================================
tr = sp.solve([sp.Eq(a * (-2 + 2)**2 + q, 41), sp.Eq(a * (5 + 2)**2 + q, 20)], [a, q], dict=True)[0]
V.ok(tr == {a: sp.Rational(-3, 7), q: 41} and 7**2 == 49 and tr[a] < 0 and tr[q] > 20
     and sp.solve(sp.diff(a * (x + 2)**2 + q, x), x) == [-2],
     "Trampa: con a(x + 2)² + q el vértice queda en x = −2; f(−2) = q = 41 y f(5) = 49a + 41 = 20 ⇒ a = −3/7 < 0, q = 41 > 20")
V.ok(-7 < 20 < 41, "comprobación de la Trampa: −7 < 20 < 41")
# Eje del resultado: 3x² − 12x + 5 da −b/(2a) = 12/6 = 2; la forma errónea, desarrollada, da eje −2
eje = lambda pol: -sp.Poly(pol, x).coeff_monomial(x) / (2 * sp.Poly(pol, x).coeff_monomial(x**2))  # noqa: E731
y_mal = sp.expand(tr[a] * (x + 2)**2 + tr[q])
TEX_TRA = Path(__file__).with_name("solucion.tex").read_text(encoding="utf-8")
V.ok(sp.Poly(y0, x).all_coeffs() == [3, -12, 5] and eje(y0) == sp.Rational(12, 6) == 2
     and r"el eje del resultado, siempre: $-b/(2a) = 12/6 = 2$" in TEX_TRA,
     "comprobación de la Trampa: con y = 3x² − 12x + 5, −b/(2a) = 12/6 = 2, el eje dado (texto de la Trampa)")
V.ok(sp.expand(a * (x + 2)**2 + q).coeff(x, 1) == 4 * a and eje(y_mal) == -2 != 2
     and sp.Poly(y_mal, x).coeff_monomial(x) == sp.Rational(-12, 7),
     "comprobación de la Trampa: la forma errónea a(x + 2)² + q tiene b = 4a y eje −b/(2a) = −2 ≠ 2 "
     "(con a = −3/7, q = 41: b = −12/7)")
V.ok(y0.subs(x, -2) == 41 and eje(y0) == 2 and y_mal.subs(x, -2) == 41 and eje(y_mal) != 2
     and r"un dato, $f(-2) = 41$, y el eje, $-b/(2a) = 2$, que delata la Trampa" in TEX_TRA,
     "Discusión: en la forma desarrollada, el dato f(−2) = 41 lo cumplen la forma correcta y la errónea; "
     "solo el eje, −b/(2a) = 2, separa la Trampa (texto de la Discusión)")

# =============================================================================================
# 3 bis. Lo que te llevas (regla 1) y forma de la pieza: notación (§11) y extensión (§8, nivel 1)
# =============================================================================================
pp_, kk_ = -b / (2 * a), c - b**2 / (4 * a)
V.ok(sp.simplify(a * (x - pp_)**2 + kk_ - (a * x**2 + b * x + c)) == 0,
     "regla 1: ax² + bx + c = a(x − p)² + q con p = −b/(2a), q = c − b²/(4a)")
V.ok(sp.Rational(12, 2 * 3) == 2 and 5 - sp.Rational(144, 12) == -7,
     "regla 1 con a = 3, b = −12, c = 5: p = 2 y q = −7, el vértice de la Solución")
TEX = Path(__file__).with_name("solucion.tex").read_text(encoding="utf-8")
TEXT = "\n".join(lin for lin in TEX.splitlines() if not lin.lstrip().startswith("%"))


def bloque(ini, fin):
    """Texto de solucion.tex entre ini y fin (sin comentarios)."""
    return TEXT.split(ini, 1)[1].split(fin, 1)[0]


# §11: la ordenada del vértice es q, como en la Herramienta, en toda la pieza (sin k ni «allí, q»)
k_usos = re.findall(r"(?<![\\A-Za-z])k(?![A-Za-z])", TEXT)
V.ok(not k_usos and "allí" not in TEXT and "(p, q)" in TEXT and "+ q" in TEXT,
     "notación (§11): la ordenada del vértice es q en Estrategia, Solución, Discusión, Trampa y Lo que te llevas, como en la Herramienta")
# §8, nivel 1: Solución 4–8 renglones; Discusión 1–2 apartados; 1–2 reglas;
# Estrategia ≤ ~5 líneas y Trampa ≤ ~6 líneas (a ~70 caracteres de fuente por línea de la vista previa)
n_F = bloque(r"\begin{Solucion}", r"\end{Solucion}").count(r"\F{")
n_ap = TEXT.count(r"\Apartado{")
n_reg = TEXT.count(r"\Regla ")
largo_est = len(bloque(r"\begin{Estrategia}", r"\end{Estrategia}").strip())
largo_tra = len(bloque(r"\begin{Trampa}", r"\end{Trampa}").strip())
V.ok(4 <= n_F <= 8 and 1 <= n_ap <= 2 and 1 <= n_reg <= 2,
     f"extensión (§8, nivel 1): {n_F} renglones en la Solución, {n_ap} apartados, {n_reg} reglas")
V.ok(largo_est <= 400 and largo_tra <= 520,
     f"extensión (§8, nivel 1): Estrategia {largo_est} y Trampa {largo_tra} caracteres de fuente (≈ 5 y ≈ 6 líneas)")

# =============================================================================================
# 4. Figura (figuras/solucion.tex): ventana x ∈ [−3, 7], y ∈ [−14, 46]
# =============================================================================================
V.ok(y0.subs(x, -2) == 41 and y0.subs(x, 5) == 20 and y0.subs(x, 6) == 41 and y0.subs(x, -1) == 20
     and y0.subs(x, 2) == -7 and abs(-2 - 2) == abs(6 - 2) == 4 and abs(5 - 2) == abs(-1 - 2) == 3,
     "figura: (−2, 41), (5, 20), sus simétricos (6, 41), (−1, 20) y el vértice (2, −7) están en la parábola")
V.ok(y0.subs(x, sp.Rational(-215, 100)) < 46 and y0.subs(x, sp.Rational(615, 100)) < 46
     and sp.solve(sp.Eq(y0, 46), x)[0] < -2.1 and -3 < -2.15 and 6.15 < 7 and -14 < -7 < 46,
     "figura: el trazo x ∈ [−2.15, 6.15] y todos los puntos caen dentro de la ventana; la parábola sale por y = 46 hacia x ≈ −2.2 y 6.2")

# =============================================================================================
# 5. Prácticas
# =============================================================================================
# Gemela: eje 4, f(1) = 13, f(6) = 3
ag, kg = cuad_por_dos(4, (1, 13), (6, 3))
yg = sp.expand(ag * (x - 4)**2 + kg)
V.ok((ag, kg) == (2, -5) and yg == 2 * x**2 - 16 * x + 27 and ag > 0, "gemela: a = 2, q = −5, y = 2x² − 16x + 27")
V.confirmar("respuestas", "a", ag)
V.confirmar("respuestas", "q", kg)
V.confirmar("respuestas", "y", yg)
xg = sp.solve(sp.diff(yg, x), x)[0]
V.ok(xg == 4 and yg.subs(x, xg) == -5 and yg.subs(x, 1) == 13 and yg.subs(x, 6) == 3 and 2 - 16 + 27 == 13
     and 72 - 96 + 27 == 3,
     "gemela: el mínimo de 2x² − 16x + 27 es −5 en x = 4; f(1) = 13, f(6) = 3",
     en=("respuestas", "Comprobación: $f(1) = 2 - 16 + 27 = 13$"))
V.ok(sp.solve(sp.diff(a * (x - 4)**2 + q, x), x) == [4] and sp.diff(a * (x - 4)**2 + q, x, 2) == 2 * a and (4 - 4)**2 == 0,
     "gemela: vértice de abscisa 4, f(4) = q = −5",
     en=[("respuestas", r"Valor mínimo: $f(4) = q = -5$")])
V.ok(abs(1 - 4) == 3 and abs(6 - 4) == 2 and 2 * 16 - 5 == 27 and sp.expand(2 * (x - 4)**2 - 5) == yg,
     "gemela: distancias 3 y 2 al eje; 2 · 16 − 5 = 27")
V.ok([ag, -yg.coeff(x, 1), yg.coeff(x, 0), -5] == [2, 16, 27, -5] != OFICIAL,
     "gemela: la respuesta (2, 16, 27, −5) no es la del oficial")

# Variación: máximo 7, f(0) = f(4) = −1
av = sp.solve(sp.Eq(a * (0 - 2)**2 + 7, -1), a)
V.ok(av == [-2] and av[0] < 0, "variación: eje x = 2 (punto medio de 0 y 4); 4a + 7 = −1 ⇒ a = −2 < 0 (hay máximo)")
V.confirmar("respuestas", "a", av[0])
yv = sp.expand(av[0] * (x - 2)**2 + 7)
V.confirmar("respuestas", "y", yv)
V.ok(yv == -2 * x**2 + 8 * x - 1 and yv.subs(x, 0) == yv.subs(x, 4) == -1 and sp.solve(sp.diff(yv, x), x) == [2]
     and yv.subs(x, 2) == 7 and -32 + 32 - 1 == -1,
     "variación: −2x² + 8x − 1 cumple f(0) = f(4) = −1 y su máximo es 7 en x = 2",
     en=("respuestas", "Comprobación: $f(4) = -32 + 32 - 1 = -1$"))
V.ok(sp.Rational(0 + 4, 2) == 2,
     "variación: eje x = (0 + 4)/2 = 2",
     en=("respuestas", r"Valores iguales en $x = 0$ y $x = 4$"))
V.ok(sp.solveset(sp.Gt(yv, 5), x, R) == sp.Interval.open(1, 3)
     and sp.solveset(sp.Lt(yv, 5), x, R) == sp.Union(sp.Interval.open(-sp.oo, 1), sp.Interval.open(3, sp.oo))
     and sp.solveset(sp.Eq(yv, 5), x, R) == sp.FiniteSet(1, 3),
     "variación: f(x) > 5 ⇔ 1 < x < 3; f(x) < 5 ⇔ x < 1 o x > 3; raíces de f(x) = 5: 1 y 3")
V.ok(sp.solveset(sp.Gt(-2 * (x - 2)**2 + 7, 5), x, R) == sp.solveset(sp.Lt((x - 2)**2, 1), x, R) == sp.Interval.open(1, 3)
     and sp.solveset(sp.Lt(sp.Abs(x - 2), 1), x, R) == sp.Interval.open(1, 3) and 7 - 5 == 2,
     "variación: f(x) > 5 ⇔ (x − 2)² < 1 ⇔ |x − 2| < 1 ⇔ 1 < x < 3",
     en=[("respuestas", r"\M{f(x) > 5 \iff -2(x - 2)^2 + 7 > 5 \iff (x - 2)^2 < 1}"),
         ("respuestas", r"\M{(x - 2)^2 < 1 \iff |x - 2| < 1 \iff 1 < x < 3}")])
V.ok(sp.solve(sp.diff(a * (x - 2)**2 + 7, x), x) == [2] and (a * (2 - 2)**2 + 7) == 7,
     "variación: máximo 7 en x = 2 ⇒ vértice (2, 7)",
     en=("respuestas", r"Máximo 7 en $x = 2$"))
V.ok(sp.expand(-2 * (x - 2)**2 + 7 - (-2 * x**2 + 8 * x - 1)) == 0 and -8 + 7 == -1,
     "variación: −2(x² − 4x + 4) + 7 = −2x² + 8x − 1")

# Transferencia: h(t) = a(t − 2)² + q, h(0) = 1, h(3) = 16
sol_t = sp.solve([sp.Eq(a * (0 - 2)**2 + q, 1), sp.Eq(a * (3 - 2)**2 + q, 16)], [a, q], dict=True)[0]
V.ok(sol_t == {a: -5, q: 21} and sol_t[a] < 0, "transferencia: 4a + q = 1, a + q = 16 ⇒ a = −5, q = 21 (a < 0: máximo)")
V.confirmar("respuestas", "a", sol_t[a])
V.confirmar("respuestas", "q", sol_t[q])
ht = sp.expand(sol_t[a] * (t - 2)**2 + sol_t[q])
V.ok(sp.diff(a * (t - 2)**2 + q, t).subs(t, 2) == 0 and (a * (2 - 2)**2 + q) == q and ht.subs(t, 2) == 21,
     "transferencia: altura máxima h(2) = q = 21",
     en=("respuestas", r"Altura máxima: $h(2) = q = 21$"))
V.ok(ht == -5 * t**2 + 20 * t + 1 and ht.subs(t, 0) == 1 and ht.subs(t, 3) == 16 and sp.solve(sp.diff(ht, t), t) == [2]
     and ht.subs(t, 2) == 21,
     "transferencia: h = −5t² + 20t + 1, h(0) = 1, h(3) = 16 y máximo 21 en t = 2")
ts = sp.solve(sp.Eq(ht, 1), t)
V.ok(sorted(ts) == [0, 4] and ht.subs(t, 4) == 1 and -80 + 80 + 1 == 1 and 3 != 4,
     "transferencia: h(t) = 1 ⇔ t = 0 o t = 4; h(4) = −80 + 80 + 1 = 1",
     en=("respuestas", "Comprobación: $h(4) = -80 + 80 + 1 = 1$"))
V.ok(2 - 0 == 2 and 2 + 2 == 4, "transferencia: t = 0 dista 2 del eje t = 2; el simétrico es t = 2 + 2 = 4",
     en=("respuestas", "el simétrico es $t = 2 + 2 = 4$"))
V.ok(ht.subs(t, 3) == 16 != 1, "transferencia, «Si se obtuvo t = 3»: h(3) = 16, el dato, no 1")
V.ok(all(v not in OFICIAL for v in (2, 16, 27, -5)) or [2, 16, 27, -5] != OFICIAL,
     "prácticas: ninguna respuesta repite la del oficial (3, 12, 5, −7)")

# =============================================================================================
# 6. Comprobación sobre datos, remisiones, Regla 1 con dominio, transferencia (3)
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
clave_de = lambda i: [c_.strip() for c_ in probs[i]["clave"].split("|")]  # noqa: E731
# Comprobación sobre los datos, en la forma desarrollada. En el método general, −b/(2a) = 2 no prueba nada
# (b = −4a la impone); en el directo sí comprueba la forma canónica elegida (la errónea da eje −2, sección 3)
V.ok(y0.subs(x, -2) == 12 + 24 + 5 == 41 and y0.subs(x, 5) == 75 - 60 + 5 == 20,
     "comprobación sobre los datos: f(−2) = 12 + 24 + 5 = 41 y f(5) = 75 − 60 + 5 = 20 con y = 3x² − 12x + 5",
     en=("solucion", r"Comprobación: $f(-2) = 12 + 24 + 5 = 41$"))
V.ok(sp.simplify(-(-4 * a) / (2 * a) - 2) == 0 and (-(-20) / (2 * 5) == 2 and 5 * (-2)**2 - 20 * (-2) + 0 != 41),
     "con b = −4a, −b/(2a) = 2 se cumple para cualquier a y c: con a = 5, b = −20, c = 0 el eje es 2 y f(−2) = 60 ≠ 41")
# Remisiones de la Discusión, contra su clave
tt_, xp_ = sp.Symbol("t_t", real=True), sp.Symbol("x_p", positive=True)
V.ok(sp.simplify(sp.log(xp_, 4) - sp.log(xp_, 2) / 2) == 0
     and sp.expand(tt_**2 + tt_ / 2 + 1 - ((tt_ + sp.Rational(1, 4))**2 + sp.Rational(15, 16))) == 0
     and clave_de("B2006-1-3") == [r"\dfrac{15}{16}"],
     "B2006-1-3: t = log₂ x, f = (t + 1/4)² + 15/16, mínimo 15/16 (clave)")
s_ = sp.Symbol("s_s", real=True)
V.ok(sp.solve(sp.diff((2 + s_) * (5 - s_), s_), s_) == [sp.Rational(3, 2)] and sp.Rational(3, 2) > 1
     and ((2 + s_) * (5 - s_)).subs(s_, -1) == 6 and clave_de("B2013-1-1") == ["6"],
     "B2013-1-1: t = sin x ∈ [−1, 1]; el vértice t = 3/2 queda fuera y el mínimo está en el borde t = −1: 6 (clave)")
V.ok(r"replace \(x\) with \(x + \alpha\) and \(y\) with \(y + f(\alpha)\)" in probs["B2010-6"]["enunciado"]
     and clave_de("B2010-6")[-2:] == ["4", "-4"],
     "B2010-6: traslación de la cúbica que lleva (α, f(α)) al origen (clave: (4, −4))")
# Regla 1: q es máximo si a < 0; en un intervalo cerrado se sitúa p (dentro: q y el borde más alejado; fuera: los bordes)
V.ok(sp.diff(a * (x - p)**2 + q, x, 2) == 2 * a and sp.diff(a * (x - p)**2 + q, x).subs(x, p) == 0,
     "regla 1: f″ = 2a; q = f(p) es mínimo si a > 0 y máximo si a < 0 (extremo del dominio ℝ)")
ok_int = True
for av_ in (3, sp.Rational(1, 2), -2):
    for pv_, qv_ in ((2, -7), (-1, 4)):
        f_ = av_ * (x - pv_)**2 + qv_
        for m_, M_ in ((0, 3), (-4, 1), (3, 6), (-3, -2), (1, 2)):
            I_ = sp.Interval(m_, M_)
            mx_, mn_ = sp.maximum(f_, x, I_), sp.minimum(f_, x, I_)
            bordes = {f_.subs(x, m_), f_.subs(x, M_)}
            lejos = m_ if abs(m_ - pv_) >= abs(M_ - pv_) else M_
            if I_.contains(pv_):
                vert, otro = (mn_, mx_) if av_ > 0 else (mx_, mn_)
                ok_int &= vert == qv_ and otro == f_.subs(x, lejos)
            else:
                ok_int &= {mx_, mn_} == bordes
V.ok(ok_int,
     "regla 1 en [m, M]: si p ∈ [m, M], el extremo del vértice es q y el contrario está en el borde más alejado de p; "
     "si p ∉ [m, M], ambos extremos están en los bordes (muestras con a > 0 y a < 0, p dentro y fuera)")
V.ok("En un intervalo cerrado se sitúa $p$: si está dentro, $q$ sigue siendo ese extremo y el contrario está en el borde "
     "más alejado de $p$; si está fuera, ambos están en los bordes." in TEXT and "se comparan los bordes" not in TEXT,
     "regla 1: el texto de «Lo que te llevas» es el que se acaba de comprobar (sin «se comparan los bordes»)")
f_ej = 3 * (x - 2)**2 - 7
V.ok(sp.minimum(f_ej, x, sp.Interval(0, 3)) == -7 != min(f_ej.subs(x, 0), f_ej.subs(x, 3)) == -4
     and sp.maximum(f_ej, x, sp.Interval(0, 3)) == f_ej.subs(x, 0) == 5 and abs(0 - 2) > abs(3 - 2),
     "regla 1: con 3(x − 2)² − 7 en [0, 3], comparar solo los bordes daría −4; el mínimo es q = −7 (p = 2 dentro) "
     "y el máximo, f(0) = 5, en el borde más alejado de p")
# Transferencia (3): vértice t = 2 fuera de [3, 4]; h decrece; extremos en los bordes
ht3 = -5 * t**2 + 20 * t + 1
I34 = sp.Interval(3, 4)
V.ok(sp.maximum(ht3, t, I34) == 16 == ht3.subs(t, 3) and sp.minimum(ht3, t, I34) == 1 == ht3.subs(t, 4)
     and not I34.contains(2) and sp.diff(ht3, t).subs(t, 3) < 0 and sp.diff(ht3, t).subs(t, 4) < 0,
     "transferencia (3): en [3, 4] el vértice t = 2 queda fuera, h′ < 0 y los extremos son h(3) = 16 (máxima) y h(4) = 1 (mínima)",
     en=[("respuestas", r"(3) El vértice, $t = 2$, no está en $[3, 4]$"),
         ("respuestas", r"Máxima: $h(3) = 16$; mínima: $h(4) = 1$")])
V.ok(ht3.subs(t, 2) == 21 > 16 and not I34.contains(2),
     "transferencia (3), «Si se obtuvo 21 m»: es h(2), el vértice, que no pertenece a [3, 4]; el máximo en el intervalo es 16")
V.ok([16, 1] != OFICIAL[:2], "transferencia (3): la respuesta (16 m y 1 m) no repite la del oficial")

# =============================================================================================
# 7. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
def _num(tok):
    """Casilla de una clave del CSV como número cuando es entero, decimal o \\dfrac{p}{q}; si no, la cadena."""
    tok = tok.replace(" ", "")
    m_ = re.fullmatch(r"(-?)\\dfrac\{(\d+)\}\{(\d+)\}", tok)
    if m_:
        return sp.Rational(int(m_[2]), int(m_[3])) * (-1 if m_[1] else 1)
    return sp.Rational(tok) if re.fullmatch(r"-?\d+(\.\d+)?", tok) else tok


claves_num = {i_: [_num(c_) for c_ in clave_de(i_)] for i_ in probs if i_ != "B2010-1"}


def repite_clave(valores):
    """Oficiales (anteriores o posteriores) cuya clave tiene exactamente estas casillas (mismo conjunto)."""
    mios = {sp.nsimplify(v_) for v_ in valores}
    return [i_ for i_, cl_ in claves_num.items() if set(cl_) == mios]


ap = sp.Symbol("ap", positive=True)           # a > 0
tt = sp.Symbol("tt", real=True)               # t = a + 1/a
E_a = ap**2 + 1 / ap**2 - 6 * (ap + 1 / ap)
F_a = ap**2 + 1 / ap**2 - 3 * (ap + 1 / ap)
E_t = tt**2 - 6 * tt - 2
F_t = tt**2 - 3 * tt - 2
grid = [sp.Rational(n_, 20) for n_ in range(1, 400)]            # a de 1/20 a 19.95

# --- Combinada: ALG.SIM (a² + 1/a² = t² − 2) + CUA.VERT con dominio t ≥ 2 (ALG.AMGM)
V.ok(sp.minimum(ap + 1 / ap, ap, sp.Interval.open(0, sp.oo)) == 2 and sp.solve(sp.Eq(ap + 1 / ap, 2), ap) == [1]
     and sp.simplify(ap + 1 / ap - 2 - (ap - 1)**2 / ap) == 0 and all(g_ + 1 / g_ >= 2 for g_ in grid),
     "combinada: con a > 0, t = a + 1/a ≥ 2 y la igualdad solo se da con a = 1 (a + 1/a − 2 = (a − 1)²/a)",
     en=("respuestas:combinada", r"\ge 2\sqrt{a \cdot"))
V.ok(sp.expand((ap + 1 / ap)**2 - (ap**2 + 2 + 1 / ap**2)) == 0
     and sp.simplify(ap**2 + 1 / ap**2 - ((ap + 1 / ap)**2 - 2)) == 0,
     "combinada: t² = a² + 2 + 1/a², de donde a² + 1/a² = t² − 2",
     en=("respuestas:combinada", r"t^2 = a^2 + 2 + \dfrac{1}{a^2}"))
V.ok(sp.simplify(E_a - E_t.subs(tt, ap + 1 / ap)) == 0 and sp.expand((tt - 3)**2 - 11 - E_t) == 0,
     "combinada: E = (t² − 2) − 6t = t² − 6t − 2 = (t − 3)² − 11",
     en=("respuestas:combinada", r"E = t^2 - 2 - 6t"))
a_E = sp.solve(sp.Eq(ap + 1 / ap, 3), ap)
V.ok(sp.solve(sp.diff(E_t, tt), tt) == [3] and 3 >= 2 and E_t.subs(tt, 3) == -11
     and all(sp.simplify(E_a.subs(ap, r_)) == -11 for r_ in a_E)
     and all(E_a.subs(ap, g_) >= -11 for g_ in grid) and sum(E_a.subs(ap, g_) == -11 for g_ in grid) == 0,
     "combinada (1): el vértice t = 3 está en t ≥ 2; el mínimo de E es −11 y se alcanza en a = (3 ± √5)/2 "
     "(ningún a de la malla de 1/20 a 19.95 lo baja de −11)",
     en=("respuestas:combinada", r"El vértice, $t = 3$"))
V.ok(sp.simplify(ap + 1 / ap - 3 - (ap**2 - 3 * ap + 1) / ap) == 0 and sp.discriminant(ap**2 - 3 * ap + 1, ap) == 5
     and sorted(a_E) == [(3 - sp.sqrt(5)) / 2, (3 + sp.sqrt(5)) / 2],
     "combinada (1): a + 1/a = 3 ⇔ a² − 3a + 1 = 0 (D = 5) ⇔ a = (3 ± √5)/2",
     en=("respuestas:combinada", r"a + \dfrac{1}{a} = 3 \iff"))
V.ok(all(r_ > 0 for r_ in a_E) and sp.simplify(a_E[0] * a_E[1]) == 1 and sp.simplify(a_E[0] + a_E[1]) == 3
     and sp.simplify(a_E[0] - 1 / a_E[1]) == 0,
     "combinada (1): las dos raíces son positivas, de producto 1 y suma 3 (una es la inversa de la otra)",
     en=("respuestas:combinada", "Las dos raíces son positivas"))
V.ok(sp.simplify(F_a - F_t.subs(tt, ap + 1 / ap)) == 0
     and sp.expand((tt - sp.Rational(3, 2))**2 - sp.Rational(17, 4) - F_t) == 0,
     "combinada (2): F = t² − 2 − 3t = (t − 3/2)² − 17/4",
     en=("respuestas:combinada", r"F = t^2 - 2 - 3t"))
V.ok(sp.solve(sp.diff(F_t, tt), tt) == [sp.Rational(3, 2)] and sp.Rational(3, 2) < 2
     and sp.solveset(sp.Gt(sp.diff(F_t, tt), 0), tt, sp.Interval(2, sp.oo)) == sp.Interval(2, sp.oo)
     and sp.solveset(sp.Ge(tt - sp.Rational(3, 2), sp.Rational(1, 2)), tt, sp.Interval(2, sp.oo)) == sp.Interval(2, sp.oo),
     "combinada (2): el vértice t = 3/2 queda fuera de t ≥ 2; en [2, ∞), F′(t) = 2t − 3 ≥ 1 > 0 y t − 3/2 ≥ 1/2",
     en=("respuestas:combinada", r"no cumple $t \ge 2$"))
V.ok(F_t.subs(tt, 2) == 2**2 - 3 * 2 - 2 == -4 and sp.solve(sp.Eq(ap + 1 / ap, 2), ap) == [1]
     and all(F_a.subs(ap, g_) >= -4 for g_ in grid) and [g_ for g_ in grid if F_a.subs(ap, g_) == -4] == [1],
     "combinada (2): el mínimo de F es F(t = 2) = −4, y solo en a = 1 (en la malla, solo a = 1 da −4)",
     en=("respuestas:combinada", r"Mínimo en $t = 2$"))
V.ok(F_a.subs(ap, 1) == 1 + 1 - 3 * 2 == -4, "combinada (2): F(1) = 1 + 1 − 3·2 = −4",
     en=("respuestas:combinada", r"Comprobación: $F(1)"))
V.ok(F_t.subs(tt, sp.Rational(3, 2)) == -sp.Rational(17, 4)
     and sp.discriminant(ap**2 - sp.Rational(3, 2) * ap + 1, ap) < 0
     and all(F_a.subs(ap, g_) > -sp.Rational(17, 4) for g_ in grid),
     "combinada, «Si se obtuvo −17/4»: es F en t = 3/2, pero a + 1/a = 3/2 no tiene solución real (D < 0) y F > −17/4 para a > 0")
V.ok(repite_clave([-11, -4]) == [] and repite_clave([-11]) == [] and repite_clave([-4]) == [],
     "combinada: las respuestas (−11 y −4) no son la clave de ningún oficial")

# --- Inversa: y = x² + bx + c con mínimo 5 y f(0) = 14
fi = x**2 + b * x + c
V.ok(sp.expand(fi.subs(x, 0)) == c and sp.solve(sp.Eq(c, 14), c) == [14],
     "inversa (1): f(0) = c, y el punto (0, 14) da c = 14",
     en=("respuestas:inversa", r"f(0) = 0^2 + b \cdot 0 + c"))
V.ok(sp.simplify(sp.minimum(fi, x, R) - (c - b**2 / 4)) == 0 and sp.diff(fi, x, 2) == 2 > 0,
     "inversa (1): con coeficiente principal 1 > 0, el valor mínimo de x² + bx + c es c − b²/4",
     en=("respuestas:inversa", "el valor mínimo es"))
bs = sp.solve(sp.Eq(14 - b**2 / 4, 5), b)
V.ok(sorted(bs) == [-6, 6] and sp.solve(sp.Eq(b**2, 36), b) == bs and 4 * 9 == 36,
     "inversa (1): 14 − b²/4 = 5 ⇔ b² = 36 ⇔ b = 6 o b = −6",
     en=("respuestas:inversa", r"14 - \dfrac{b^2}{4} = 5"))
sist = sp.solve([sp.Eq(c - b**2 / 4, 5), sp.Eq(fi.subs(x, 0), 14)], [b, c], dict=True)
parab = sorted([sp.expand(fi.subs(s_)) for s_ in sist], key=lambda e_: e_.coeff(x, 1))
V.ok(len(sist) == 2 and parab == [x**2 - 6 * x + 14, x**2 + 6 * x + 14]
     and sp.expand(parab[0].subs(x, -x) - parab[1]) == 0
     and all(sp.minimum(p_, x, R) == 5 and p_.subs(x, 0) == 14 for p_ in parab),
     "inversa (1): el sistema «mínimo 5 y f(0) = 14» tiene exactamente dos soluciones, x² ± 6x + 14; una es la otra con x → −x",
     en=("respuestas:inversa", "Hay dos parábolas"))
V.ok([sp.solve(sp.diff(p_, x), x)[0] for p_ in parab] == [3, -3] and [-bv_ / 2 for bv_ in (6, -6)] == [-3, 3],
     "inversa (2): el eje es x = −b/2: x = −3 si b = 6 y x = 3 si b = −6",
     en=("respuestas:inversa", "(2) Eje:"))
V.ok(sp.expand((x**2 + 6 * x + 14).subs(x, -3)) == 9 - 18 + 14 == 5
     and sp.expand((x**2 - 6 * x + 14).subs(x, 3)) == 9 - 18 + 14 == 5,
     "inversa: f(−3) = 9 − 18 + 14 = 5 con b = 6, y f(3) = 9 − 18 + 14 = 5 con b = −6",
     en=("respuestas:inversa", r"Comprobación: $f(-3) = 9 - 18 + 14 = 5$"))
V.ok(sp.sqrt(36) == 6 and sp.minimum(x**2 - 6 * x + 14, x, R) == 5 and (x**2 - 6 * x + 14).subs(x, 0) == 14
     and sp.solve(sp.diff(x**2 - 6 * x + 14, x), x) == [3],
     "inversa, «Si se obtuvo b = 6 solamente»: y = x² − 6x + 14 también tiene mínimo 5, pasa por (0, 14) y su eje es x = 3")
V.ok(repite_clave([6, 14]) == [] and repite_clave([-6, 14]) == [] and repite_clave([6, -6, 14]) == []
     and repite_clave([-3, 3]) == [] and repite_clave([14]) == [],
     "inversa: las respuestas (b = ±6, c = 14; ejes ∓3) no son la clave de ningún oficial")
# Gemela con coeficiente principal entero (propiedad que conserva del oficial: el coeficiente a sale entero)
V.ok(ag == 2 and ag.is_integer and ag != a0, "gemela: el coeficiente a sale entero (a = 2), como en el oficial (a = 3)")


V.fin()
