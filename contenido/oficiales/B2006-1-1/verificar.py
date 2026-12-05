"""Verificación de MEXT 2006 · Sección 1 · Pregunta 1 (B2006-1-1).

2006 no tiene clave oficial: la clave del CSV es «verificación propia» y la resolución ciega
independiente (resolucion_ciega.json) es obligatoria (ESTANDAR.md §7.5 y §15).

Las desigualdades con letras no las comprueba la máquina sola: aquí cada renglón se cubre con el
conjunto solución exacto que da SymPy (solveset en ℝ) o con la identidad que justifica el paso
(A < B ⇔ A − B < 0 y A − B es un múltiplo positivo de la forma despejada).

Uso:  python contenido/oficiales/B2006-1-1/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k, a, b, m = V.simbolos("x k a b m")
R = sp.S.Reals
abierto = sp.Interval.open


def conj(rel):
    """Conjunto solución real de una desigualdad (o de una conjunción) en x."""
    return sp.solveset(rel, x, R)


def mismo_sentido(izq, der, despejada):
    """izq < der ⇔ despejada < 0, porque der − izq es un múltiplo positivo constante de −despejada."""
    r = sp.simplify((der - izq) / (-despejada))
    return r.is_number and r > 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
A_, B_ = 2 * x - 1, x + 2
sol = conj(sp.Abs(A_) < B_)
doble = conj(-B_ < A_) & conj(A_ < B_)
V.ok(sol == abierto(sp.Rational(-1, 3), 3) and doble == sol,
     "|2x − 1| < x + 2 ⇔ −(x + 2) < 2x − 1 < x + 2: los dos conjuntos son (−1/3, 3)",
     en=("solucion", "\\M{|2x - 1| < x + 2 \\iff -(x + 2) < 2x - 1 < x + 2}"))
V.ok(conj(A_ < B_) == sp.Interval.open(-sp.oo, 3) and sp.expand((A_ - x + 1) - (B_ - x + 1)) == x - 3,
     "derecha: 2x − 1 < x + 2 ⇔ x < 3 (restar x y sumar 1)",
     en=("solucion", "Desigualdad derecha: $2x - 1 < x + 2$"))
V.ok(conj(-B_ < A_) == conj(-1 < 3 * x) == sp.Interval.open(sp.Rational(-1, 3), sp.oo)
     and sp.expand((-B_ + x + 1) - (-1)) == 0 and sp.expand((A_ + x + 1) - 3 * x) == 0,
     "izquierda: −x − 2 < 2x − 1 ⇔ −1 < 3x ⇔ x > −1/3 (sumar x + 1; dividir entre 3)",
     en=("solucion", "Desigualdad izquierda: $-x - 2 < 2x - 1$"))
V.ok(conj(A_ < B_) & conj(-B_ < A_) == abierto(sp.Rational(-1, 3), 3),
     "intersección de x < 3 y x > −1/3: −1/3 < x < 3", en=("solucion", "Las dos a la vez"))
V.ok(sp.Abs(A_.subs(x, 3)) == B_.subs(x, 3) == 5, "extremo x = 3: |5| = 5 = 3 + 2",
     en=("solucion", "En $x = 3$"))
V.ok(sp.Abs(A_.subs(x, sp.Rational(-1, 3))) == B_.subs(x, sp.Rational(-1, 3)) == sp.Rational(5, 3),
     "extremo x = −1/3: |−5/3| = 5/3 = −1/3 + 2", en=("solucion", "En $x = -\\dfrac{1}{3}$"))
V.ok(0 in sol and sp.Abs(A_.subs(x, 0)) == 1 < B_.subs(x, 0) == 2, "punto interior x = 0: 1 < 2",
     en=("solucion", "En $x = 0$, punto interior"))
V.clave([sol.start, sol.end])

# Figura (figuras/solucion.tex): ventana x ∈ [−1.3, 3.9], y ∈ [−0.6, 7.2]
uve = sp.Abs(2 * x - 1)
V.ok(sp.solve(2 * x - 1, x) == [sp.Rational(1, 2)] and uve.subs(x, sp.Rational(1, 2)) == 0,
     "figura: vértice de la V en (1/2, 0) (punto hueco)")
cortes = sorted(sp.solve(sp.Eq(2 * x - 1, x + 2), x) + sp.solve(sp.Eq(-(2 * x - 1), x + 2), x))
V.ok(cortes == [sp.Rational(-1, 3), 3] and [B_.subs(x, c) for c in cortes] == [sp.Rational(5, 3), 5],
     "figura: puntos de corte (−1/3, 5/3) y (3, 5); sus abscisas son los extremos (pie de la figura)")
ventana = lambda px, py: -1.3 <= px <= 3.9 and -0.6 <= py <= 7.2  # noqa: E731
V.ok(all(ventana(float(px), float(py)) for px, py in
         [(-1.3, uve.subs(x, -1.3)), (3.9, uve.subs(x, 3.9)), (-1.3, B_.subs(x, -1.3)), (3.9, B_.subs(x, 3.9)),
          (sp.Rational(-1, 3), sp.Rational(5, 3)), (3, 5), (sp.Rational(1, 2), 0), (3.35, 6.6)]),
     "figura: la V (de 3.6 a 6.8), la recta (de 0.7 a 5.9), los puntos y el rótulo caben en la ventana")
V.ok(all((x + 2 - uve).subs(x, z) > 0 for z in [-0.3, 0, 1, 2, 2.9]) and (x + 2 - uve).subs(x, 3.5) < 0
     and (x + 2 - uve).subs(x, -0.5) < 0,
     "figura: la región rosa (−1/3 < x < 3) es donde la recta queda por encima de la V")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización con y = x + k
V.ok(mismo_sentido(2 * x - 1, x + k, x - (k + 1)), "generalización: 2x − 1 < x + k ⇔ x < k + 1",
     en=("solucion", "Derecha: $2x - 1 < x + k$"))
V.ok(mismo_sentido(-x - k, 2 * x - 1, (1 - k) / 3 - x), "generalización: −x − k < 2x − 1 ⇔ x > (1 − k)/3",
     en=("solucion", "Izquierda: $-x - k < 2x - 1$"))
V.ok(mismo_sentido((1 - k) / 3, k + 1, -sp.Rational(1, 2) - k) and mismo_sentido(1 - k, 3 * k + 3, -sp.Rational(1, 2) - k),
     "generalización: (1 − k)/3 < k + 1 ⇔ 1 − k < 3k + 3 ⇔ k > −1/2",
     en=("solucion", "Hay solución si y solo si"))
for kk in map(sp.sympify, ("-1/2", "-1", "1/4", "2", "5")):
    s_k = conj(sp.Abs(2 * x - 1) < x + kk)
    esperado = abierto((1 - kk) / 3, kk + 1) if kk > sp.Rational(-1, 2) else sp.S.EmptySet
    V.ok(s_k == esperado, f"generalización: con k = {kk}, la solución es {esperado}")
V.ok(((1 - k) / 3).subs(k, 2) == sp.Rational(-1, 3) and (k + 1).subs(k, 2) == 3
     and conj(sp.Abs(2 * x - 1) < x + 2) == abierto(sp.Rational(-1, 3), 3),
     "generalización: con k = 2, los extremos (1 − k)/3 y k + 1 dan −1/3 < x < 3")
V.ok(sp.solve(sp.Rational(1, 2) + k, k) == [sp.Rational(-1, 2)] and (x + k).subs(x, sp.Rational(1, 2)) == sp.Rational(1, 2) + k,
     "lectura gráfica: la recta pasa por encima del vértice (1/2, 0) ⇔ 1/2 + k > 0 ⇔ k > −1/2")
V.ok(sp.diff(2 * x - 1, x) == 2 and sp.diff(-(2 * x - 1), x) == -2, "lectura gráfica: ramas de pendientes 2 y −2")
acotadas = True
for mm in (sp.Rational(1), sp.Rational(-1), sp.Rational(3, 2), sp.Rational(-3, 2)):
    for kk in (1, 2, 5):
        s_ = conj(sp.Abs(2 * x - 1) < mm * x + kk)
        acotadas &= s_.is_empty or (s_.start.is_finite and s_.end.is_finite)
no_acotadas = True
for mm in (2, -2, 3, -3, 5):
    for kk in (-5, 0, 2, 5):
        s_ = conj(sp.Abs(2 * x - 1) < mm * x + kk)
        no_acotadas &= s_.is_empty or (s_.start == -sp.oo or s_.end == sp.oo)
resolver = lambda mm, kk: sp.solve_univariate_inequality(sp.Abs(2 * x - 1) < mm * x + kk, x, relational=False)  # noqa: E731
mayores = [resolver(mm, kk) for mm in (3, -3, 5) for kk in (-5, 0, 2, 5)]
iguales = [resolver(mm, kk) for mm in (2, -2) for kk in (-5, 0, 2, 5)]
V.ok(acotadas and no_acotadas
     and all((not s_.is_empty) and (s_.start == -sp.oo or s_.end == sp.oo) for s_ in mayores)
     and any(s_.is_empty for s_ in iguales) and any((not s_.is_empty) and (s_.start == -sp.oo or s_.end == sp.oo) for s_ in iguales),
     "lectura gráfica: con |m| < 2 la solución es acotada (o vacía); con |m| > 2, siempre una semirrecta; con |m| = 2, una semirrecta o vacía")

# 2.2 Método directo y método general
V.ok(doble == sol, "método directo: −(x + 2) < 2x − 1 < x + 2", en=("solucion", "\\M{-(x + 2) < 2x - 1 < x + 2}"))
V.ok(conj(x < 3) & conj(x > sp.Rational(-1, 3)) == sol, "método directo: x < 3 y x > −1/3",
     en=("solucion", "x < 3 \\ \\text{y}\\ x > -\\dfrac{1}{3}"))
caso1 = sp.Interval(sp.Rational(1, 2), sp.oo) & conj(2 * x - 1 < x + 2)
caso2 = sp.Interval.open(-sp.oo, sp.Rational(1, 2)) & conj(-2 * x + 1 < x + 2)
V.ok(caso1 == sp.Interval.Ropen(sp.Rational(1, 2), 3) and conj(2 * x - 1 < x + 2) == sp.Interval.open(-sp.oo, 3),
     "método general, caso x ≥ 1/2: |2x − 1| = 2x − 1, x < 3, queda 1/2 ≤ x < 3",
     en=("solucion", "Si $x \\ge \\frac{1}{2}$"))
V.ok(caso2 == abierto(sp.Rational(-1, 3), sp.Rational(1, 2)) and conj(-2 * x + 1 < x + 2) == sp.Interval.open(sp.Rational(-1, 3), sp.oo),
     "método general, caso x < 1/2: |2x − 1| = −(2x − 1), x > −1/3, queda −1/3 < x < 1/2",
     en=("solucion", "Si $x < \\frac{1}{2}$"))
V.ok(caso1 | caso2 == sol and sp.Rational(1, 2) in caso1, "método general: la unión es −1/3 < x < 3; 1/2 está en el primer caso",
     en=("solucion", "Unión de los dos casos"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
tr = conj(x + 2 > 0) & conj(2 * x - 1 < x + 2)
V.ok(tr == abierto(-2, 3) and -1 in tr and -1 not in sol, "Trampa: x + 2 > 0 y 2x − 1 < x + 2 dan (−2, 3), que contiene x = −1")
V.ok(sp.Abs(A_.subs(x, -1)) == 3 and B_.subs(x, -1) == 1 and -1 not in sol and -1 in tr,
     "Trampa: en x = −1, |−3| = 3 y no es menor que 1: x = −1 está en la solución errónea y no en la correcta")
V.ok(sp.Abs(A_.subs(x, -2)) == 5 and B_.subs(x, -2) == 0, "Trampa, comprobación: en x = −2, |−5| = 5 frente a 0")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela
G = conj(sp.Abs(3 * x + 1) < x + 5)
V.ok(G == conj(-(x + 5) < 3 * x + 1) & conj(3 * x + 1 < x + 5) == abierto(sp.Rational(-3, 2), 2),
     "gemela: |3x + 1| < x + 5 ⇔ −(x + 5) < 3x + 1 < x + 5, solución (−3/2, 2)",
     en=("respuestas", "\\M{|3x + 1| < x + 5 \\iff"))
V.ok(conj(3 * x + 1 < x + 5) == conj(2 * x < 4) == sp.Interval.open(-sp.oo, 2), "gemela: 3x + 1 < x + 5 ⇔ 2x < 4 ⇔ x < 2",
     en=("respuestas", "3x + 1 < x + 5 \\iff 2x < 4"))
V.ok(conj(-x - 5 < 3 * x + 1) == conj(-6 < 4 * x) == sp.Interval.open(sp.Rational(-3, 2), sp.oo),
     "gemela: −x − 5 < 3x + 1 ⇔ −6 < 4x ⇔ x > −3/2", en=("respuestas", "-x - 5 < 3x + 1 \\iff -6 < 4x"))
V.ok(G == abierto(sp.Rational(-3, 2), 2), "gemela: intersección −3/2 < x < 2",
     en=("respuestas", "\\M{-\\dfrac{3}{2} < x < 2}"))
V.ok([G.start, G.end] != [sol.start, sol.end] and G.start != sol.start and G.end != sol.end,
     "gemela: respuesta ① −3/2 ② 2, distinta de la del oficial (−1/3, 3)")
V.ok(conj(x + 5 > 0) & conj(3 * x + 1 < x + 5) == abierto(-5, 2), "gemela, «Si se obtuvo −5 < x < 2»: x + 5 > 0 y 3x + 1 < x + 5")

# Variación
V.ok(all(conj(sp.Abs(3 * x - av) < x + 4) == conj(-(x + 4) < 3 * x - av) & conj(3 * x - av < x + 4) for av in (8, -2, 0, 5)),
     "variación: |3x − a| < x + 4 ⇔ −(x + 4) < 3x − a < x + 4 (con varios a)",
     en=("respuestas", "\\M{|3x - a| < x + 4 \\iff"))
V.ok(mismo_sentido(3 * x - a, x + 4, x - (a + 4) / 2) and mismo_sentido(2 * x, a + 4, x - (a + 4) / 2),
     "variación: 3x − a < x + 4 ⇔ 2x < a + 4 ⇔ x < (a + 4)/2", en=("respuestas", "Derecha: $3x - a < x + 4"))
V.ok(mismo_sentido(-x - 4, 3 * x - a, (a - 4) / 4 - x) and mismo_sentido(a - 4, 4 * x, (a - 4) / 4 - x),
     "variación: −x − 4 < 3x − a ⇔ a − 4 < 4x ⇔ x > (a − 4)/4", en=("respuestas", "Izquierda: $-x - 4 < 3x - a"))
a_v = sp.solve(sp.Eq((a - 4) / 4, 1), a)
V.ok(a_v == [8], "variación: (a − 4)/4 = 1 ⇒ a = 8 (único)")
V.confirmar("respuestas", "a", a_v[0])
b_v = (a_v[0] + 4) / 2
V.confirmar("respuestas", "b", b_v)
V.ok(conj(sp.Abs(3 * x - 8) < x + 4) == abierto(1, 6) and b_v == 6, "variación: con a = 8 la solución es 1 < x < 6, b = 6")
V.ok(sorted(sp.solve(sp.Eq(sp.Abs(3 - a), 5), a)) == [-2, 8] and conj(sp.Abs(3 * x + 2) < x + 4) == abierto(sp.Rational(-3, 2), 1),
     "variación, «Si se obtuvo a = −2»: |3 − a| = 5 da a = −2 u 8; con a = −2 la solución es −3/2 < x < 1")

# Transferencia
T1 = conj(sp.Abs(x**2 - 4) < 3 * x)
V.ok(T1 == conj(-3 * x < x**2 - 4) & conj(x**2 - 4 < 3 * x) == abierto(1, 4),
     "transferencia (1): |x² − 4| < 3x ⇔ −3x < x² − 4 < 3x, solución (1, 4)",
     en=("respuestas", "(1) \\M{|x^2 - 4| < 3x \\iff"))
V.ok(sp.expand((x - 4) * (x + 1)) == x**2 - 3 * x - 4 and conj(x**2 - 3 * x - 4 < 0) == abierto(-1, 4)
     and conj(x**2 - 4 < 3 * x) == abierto(-1, 4),
     "transferencia (1): x² − 3x − 4 = (x − 4)(x + 1) < 0 ⇔ −1 < x < 4",
     en=("respuestas", "Derecha: $x^2 - 3x - 4 = (x - 4)(x + 1) < 0$"))
V.ok(sp.expand((x + 4) * (x - 1)) == x**2 + 3 * x - 4
     and conj(x**2 + 3 * x - 4 > 0) == conj(-3 * x < x**2 - 4) == sp.Union(sp.Interval.open(-sp.oo, -4), sp.Interval.open(1, sp.oo)),
     "transferencia (1): x² + 3x − 4 = (x + 4)(x − 1) > 0 ⇔ x < −4 o x > 1",
     en=("respuestas", "Izquierda: $x^2 + 3x - 4 = (x + 4)(x - 1) > 0$"))
V.ok(T1 == abierto(1, 4) and all(3 * z > 0 for z in (1, 2, 4)), "transferencia (1): intersección 1 < x < 4; ahí 3x > 0",
     en=("respuestas", "\\M{1 < x < 4}"))
T2 = conj(sp.Abs(x**2 - 4) < 3 * sp.Abs(x))
V.ok(sp.simplify((sp.Abs(x**2 - 4) - 3 * sp.Abs(x)).subs(x, -x) - (sp.Abs(x**2 - 4) - 3 * sp.Abs(x))) == 0,
     "transferencia (2): |x² − 4| y 3|x| no cambian al sustituir x por −x",
     en=("respuestas", "(2) $|x^2 - 4|$ y $3|x|$ no cambian"))
V.ok(T2 & sp.Interval.open(0, sp.oo) == T1 and 0 not in T2 and (sp.Abs(x**2 - 4) - 3 * sp.Abs(x)).subs(x, 0) > 0
     and all(sp.Abs(z) == z for z in (1, 4)),
     "transferencia (2): para x > 0 es (1) (3|x| = 3x); x = 0 no la cumple (|0 − 4| = 4 > 0)",
     en=("respuestas", "Para $x > 0$ la solución es la de (1)"))
V.ok(T2 == sp.Union(abierto(-4, -1), abierto(1, 4)), "transferencia (2): −4 < x < −1 o 1 < x < 4",
     en=("respuestas", "Solución: $-4 < x < -1$ o $1 < x < 4$"))
V.ok(conj(x**2 - 4 < 3 * x) == abierto(-1, 4) and 0 not in T1 and sp.Abs((x**2 - 4).subs(x, 0)) >= (3 * x).subs(x, 0),
     "transferencia, «Si se obtuvo −1 < x < 4»: es solo la desigualdad derecha; x = 0 no cumple la original")

# Transferencia: inciso (3), |A| ≥ B (las dos ramas se unen)
T3 = conj(sp.Abs(x**2 - 4) >= 3 * x)
rama1, rama2 = conj(x**2 - 4 >= 3 * x), conj(x**2 - 4 <= -3 * x)
V.ok(T3 == rama1 | rama2 == sp.Union(sp.Interval(-sp.oo, 1), sp.Interval(4, sp.oo)),
     "transferencia (3): |x² − 4| ≥ 3x ⇔ x² − 4 ≥ 3x o x² − 4 ≤ −3x, y la unión de las dos ramas es x ≤ 1 o x ≥ 4",
     en=("respuestas", r"(3) \M{|x^2 - 4| \ge 3x \iff"))
V.ok(sp.expand((x - 4) * (x + 1) - (x**2 - 3 * x - 4)) == 0 and sp.expand((x + 4) * (x - 1) - (x**2 + 3 * x - 4)) == 0
     and conj((x - 4) * (x + 1) >= 0) == rama1 == sp.Union(sp.Interval(-sp.oo, -1), sp.Interval(4, sp.oo))
     and conj((x + 4) * (x - 1) <= 0) == rama2 == sp.Interval(-4, 1)
     and sp.expand((x**2 - 4 - 3 * x) - (x - 4) * (x + 1)) == 0 and sp.expand((x**2 - 4 + 3 * x) - (x + 4) * (x - 1)) == 0,
     "transferencia (3): x² − 4 ≥ 3x ⇔ (x − 4)(x + 1) ≥ 0 ⇔ x ≤ −1 o x ≥ 4; x² − 4 ≤ −3x ⇔ (x + 4)(x − 1) ≤ 0 ⇔ −4 ≤ x ≤ 1",
     en=("respuestas", r"$(x - 4)(x + 1) \ge 0$: $x \le -1$ o $x \ge 4$"))
V.ok(T3 == sp.Union(sp.Interval(-sp.oo, 1), sp.Interval(4, sp.oo)) and T3 == R - T1 and T3 | T1 == R
     and sp.Interval.open(-sp.oo, 0).is_subset(T3) and all(sp.Abs(z**2 - 4) >= 0 > 3 * z for z in (-3, -1, -sp.Rational(1, 7))),
     "transferencia (3): la solución x ≤ 1 o x ≥ 4 es el complemento de (1); con x < 0, B = 3x < 0 ≤ |A| y se cumple siempre",
     en=("respuestas", r"Solución: $x \le 1$ o $x \ge 4$"))
V.ok(T3 != sol and all(sp.Abs(z**2 - 4) >= 3 * z for z in (1, 4)) and sp.Abs(1**2 - 4) == 3 * 1 and sp.Abs(4**2 - 4) == 12,
     "transferencia (3): los extremos 1 y 4 cumplen la igualdad (|1 − 4| = 3, |16 − 4| = 12 = 3·4) y la solución no es la del oficial")
inter = rama1 & rama2
V.ok(inter == sp.Interval(-4, -1) and 5 in T3 and 5 not in inter and sp.Abs(sp.Integer(5)**2 - 4) >= 3 * 5,
     "transferencia, «Si se obtuvo −4 ≤ x ≤ −1»: es la intersección de las dos ramas; x = 5 cumple |25 − 4| = 21 ≥ 15 y queda fuera")

# Combinada (d): la desigualdad del problema junto con una condición lineal; intersecar y contar enteros
C1 = conj(sp.Abs(3 * x - 2) < x + 6)
C2 = conj(2 * x - 1 > 0)
CC = C1 & C2
V.ok(C1 == conj(-(x + 6) < 3 * x - 2) & conj(3 * x - 2 < x + 6) == abierto(-1, 4),
     "combinada: |3x − 2| < x + 6 ⇔ −(x + 6) < 3x − 2 < x + 6, solución (−1, 4)",
     en=("respuestas:combinada", r"\M{|3x - 2| < x + 6 \iff"))
V.ok(conj(3 * x - 2 < x + 6) == conj(2 * x < 8) == sp.Interval.open(-sp.oo, 4),
     "combinada: 3x − 2 < x + 6 ⇔ 2x < 8 ⇔ x < 4", en=("respuestas:combinada", r"3x - 2 < x + 6 \iff 2x < 8"))
V.ok(conj(-x - 6 < 3 * x - 2) == conj(-4 < 4 * x) == sp.Interval.open(-1, sp.oo),
     "combinada: −x − 6 < 3x − 2 ⇔ −4 < 4x ⇔ x > −1", en=("respuestas:combinada", r"-x - 6 < 3x - 2 \iff -4 < 4x"))
V.ok(C1 == abierto(-1, 4), "combinada: primera condición −1 < x < 4",
     en=("respuestas:combinada", "Primera condición"))
V.ok(C2 == conj(x > sp.Rational(1, 2)) == sp.Interval.open(sp.Rational(1, 2), sp.oo),
     "combinada: 2x − 1 > 0 ⇔ x > 1/2", en=("respuestas:combinada", "Segunda condición"))
V.ok(CC == abierto(sp.Rational(1, 2), 4) and max(C1.start, C2.start) == sp.Rational(1, 2) and min(C1.end, sp.oo) == 4,
     "combinada: las dos a la vez, 1/2 < x < 4 (el mayor de los extremos izquierdos, 1/2)",
     en=("respuestas:combinada", "Las dos a la vez"))
enteros_CC = [n for n in range(-10, 11) if n in CC]
V.ok(enteros_CC == [1, 2, 3] and 4 not in CC and sp.Rational(1, 2) not in CC and len(enteros_CC) == 3,
     "combinada: los enteros de (1/2, 4) son 1, 2 y 3 (tres); el 4 y el 1/2 no están",
     en=("respuestas:combinada", "Enteros entre"))
# La combinada usa de verdad las dos condiciones: cada una, sola, da un conjunto distinto del conjunto final
V.ok(CC != C1 and CC != C2 and [n for n in range(-10, 11) if n in C1] == [0, 1, 2, 3] and [n for n in range(-10, 11) if n in C2] != enteros_CC,
     "combinada: ninguna condición sola da la respuesta (la primera da 0, 1, 2, 3; la segunda, todos los enteros desde 1)")
V.ok(CC != sol and CC.start != sol.start and CC.end != sol.end and CC != G and CC != T1 and CC != abierto(1, 6),
     "combinada: la respuesta (1/2, 4) no comparte extremo con la del oficial (−1/3, 3) ni coincide con otra práctica")
V.ok([n for n in range(-10, 11) if n in C1] == [0, 1, 2, 3] and sp.Abs(0 - 2) == 2 < 6 and 2 * 0 - 1 == -1 and 0 not in C2,
     "combinada, «Si se obtuvo 0, 1, 2 y 3»: son los enteros de la primera condición sola; el 0 cumple |0 − 2| = 2 < 6 pero 2·0 − 1 = −1")

# Inversa (e): dato → incógnita. (1) una solución dada fija k y la otra solución; (2) la distancia entre las dos fija k
def soluciones_inversa(kk):
    return sp.solveset(sp.Eq(sp.Abs(2 * x - 1), x + kk), x, R)


k_inv = sp.solve(sp.Eq(sp.Abs(2 * (-1) - 1), -1 + k), k)
V.ok(k_inv == [4], "inversa (1): |2·(−1) − 1| = −1 + k ⇔ 3 = −1 + k ⇔ k = 4",
     en=("respuestas:inversa", r"$|2 \cdot (-1) - 1| = -1 + k$"))
V.confirmar("respuestas:inversa", "k", k_inv[0])
V.ok(sp.solve(sp.Eq(2 * x - 1, x + 4), x) == [5] and 5 >= sp.Rational(1, 2),
     "inversa (1): con k = 4 y x ≥ 1/2, 2x − 1 = x + 4 ⇔ x = 5",
     en=("respuestas:inversa", r"Con $k = 4$ y $x \ge \frac{1}{2}$"))
V.ok(sp.solve(sp.Eq(-(2 * x - 1), x + 4), x) == [-1] and -1 < sp.Rational(1, 2),
     "inversa (1): con k = 4 y x < 1/2, −(2x − 1) = x + 4 ⇔ x = −1 (la solución dada)",
     en=("respuestas:inversa", r"Con $k = 4$ y $x < \frac{1}{2}$"))
V.ok(sp.Abs(2 * 5 - 1) == 9 == 5 + 4 and soluciones_inversa(4) == sp.FiniteSet(-1, 5),
     "inversa (1): con k = 4 las soluciones son exactamente −1 y 5; |2·5 − 1| = 9 = 5 + 4",
     en=("respuestas:inversa", r"$|2 \cdot 5 - 1| = 9 = 5 + 4$"))
V.ok(all(soluciones_inversa(kk) != sp.FiniteSet(-1, 5) for kk in (3, 5, sp.Rational(7, 2))) and soluciones_inversa(4) == sp.FiniteSet(-1, 5),
     "inversa (1): k = 4 es el único que da −1 como solución (con k = 3, 7/2 y 5 las soluciones son otras)")
V.ok(sp.solve(sp.Eq(2 * x - 1, x + k), x) == [k + 1],
     "inversa (2): con x ≥ 1/2, 2x − 1 = x + k ⇔ x = k + 1",
     en=("respuestas:inversa", r"Si $x \ge \frac{1}{2}$: $2x - 1 = x + k$"))
V.ok(sp.solve(sp.Eq(-(2 * x - 1), x + k), x) == [(1 - k) / 3],
     "inversa (2): con x < 1/2, −(2x − 1) = x + k ⇔ x = (1 − k)/3",
     en=("respuestas:inversa", r"Si $x < \frac{1}{2}$: $-(2x - 1) = x + k$"))
V.ok(sp.solveset(k + 1 >= sp.Rational(1, 2), k, R) == sp.Interval(sp.Rational(-1, 2), sp.oo)
     and sp.solveset((1 - k) / 3 < sp.Rational(1, 2), k, R) == sp.Interval.open(sp.Rational(-1, 2), sp.oo)
     and sp.solveset(2 - 2 * k < 3, k, R) == sp.Interval.open(sp.Rational(-1, 2), sp.oo),
     "inversa (2): k + 1 ≥ 1/2 ⇔ k ≥ −1/2 y (1 − k)/3 < 1/2 ⇔ 2 − 2k < 3 ⇔ k > −1/2",
     en=("respuestas:inversa", r"Valen si $k + 1 \ge"))
k_mayores = list(map(sp.sympify, ("-2/5", "0", "1", "7/2", "10")))
V.ok(all(soluciones_inversa(kk) == sp.FiniteSet(kk + 1, (1 - kk) / 3) and kk + 1 > (1 - kk) / 3 for kk in k_mayores)
     and sp.simplify((k + 1) - (1 - k) / 3 - (4 * k + 2) / 3) == 0
     and soluciones_inversa(sp.Rational(-1, 2)) == sp.FiniteSet(sp.Rational(1, 2))
     and soluciones_inversa(-1) == sp.S.EmptySet,
     "inversa (2): con k > −1/2 hay dos soluciones distintas (k + 1 > (1 − k)/3); con k = −1/2 las dos coinciden en 1/2; con k < −1/2 no hay",
     en=("respuestas:inversa", "Dos soluciones distintas"))
V.ok(sp.simplify((k + 1) - (1 - k) / 3 - (4 * k + 2) / 3) == 0,
     "inversa (2): distancia (k + 1) − (1 − k)/3 = (4k + 2)/3",
     en=("respuestas:inversa", "Distancia"))
k_dist = sp.solve(sp.Eq((4 * k + 2) / 3, 8), k)
V.ok(k_dist == [sp.Rational(11, 2)] and sp.expand(4 * k + 2 - 24) == 4 * k - 22 and sp.Rational(11, 2) > sp.Rational(-1, 2),
     "inversa (2): (4k + 2)/3 = 8 ⇔ 4k + 2 = 24 ⇔ k = 11/2, admisible porque 11/2 > −1/2",
     en=("respuestas:inversa", r"$\dfrac{4k + 2}{3} = 8$"))
sol_k = soluciones_inversa(k_dist[0])
V.ok(sol_k == sp.FiniteSet(sp.Rational(-3, 2), sp.Rational(13, 2)) and (k + 1).subs(k, k_dist[0]) == sp.Rational(13, 2)
     and ((1 - k) / 3).subs(k, k_dist[0]) == sp.Rational(-3, 2),
     "inversa (2): con k = 11/2 las soluciones son 13/2 y −3/2",
     en=("respuestas:inversa", "Soluciones: "))
V.ok(sp.Abs(2 * sp.Rational(13, 2) - 1) == 12 == sp.Rational(13, 2) + sp.Rational(11, 2)
     and sp.Rational(13, 2) - sp.Rational(-3, 2) == 8,
     "inversa (2): comprobación de la mayor en la ecuación (12 = 12) y distancia 13/2 − (−3/2) = 8",
     en=("respuestas:inversa", r"\left|2 \cdot \dfrac{13}{2} - 1\right|"))
V.ok(sp.Abs(2 * sp.Rational(-3, 2) - 1) == 4 == sp.Rational(-3, 2) + sp.Rational(11, 2),
     "inversa (2): comprobación de la menor en la ecuación (4 = 4)",
     en=("respuestas:inversa", r"\left|2 \cdot \left(-\dfrac{3}{2}\right) - 1\right|"))
# Unicidad: la distancia crece con k (k > −1/2) y vale 8 una sola vez; con k ≤ −1/2 no hay dos soluciones
dist = lambda kk: max(soluciones_inversa(kk)) - min(soluciones_inversa(kk))  # noqa: E731
mallak = [sp.Rational(n_, 2) for n_ in range(0, 25)]
V.ok(all(dist(u) < dist(w) for u, w in zip(mallak, mallak[1:])) and [u for u in mallak if dist(u) == 8] == [sp.Rational(11, 2)]
     and all(len(soluciones_inversa(u)) < 2 for u in (sp.Rational(-1, 2), -1, -3)),
     "inversa (2): la distancia es estrictamente creciente en k > −1/2 y vale 8 solo con k = 11/2; con k ≤ −1/2 no hay dos soluciones")
k_suma = sp.solve(sp.Eq((k + 1) + (1 - k) / 3, 8), k)
V.ok(k_suma == [10] and (k + 1).subs(k, 10) == 11 and ((1 - k) / 3).subs(k, 10) == -3 and 11 - (-3) == 14 != 8,
     "inversa, «Si se obtuvo k = 10»: sumar las soluciones (k + 1) + (1 − k)/3 = 8 da k = 10; con ese k distan 11 − (−3) = 14")
V.ok(sp.Rational(11, 2) != 1 and (k_inv[0], sp.Integer(5)) != (sol.start, sol.end)
     and {k_inv[0], 5, sp.Rational(11, 2), sp.Rational(-3, 2), sp.Rational(13, 2)} != {sol.start, sol.end},
     "inversa: ninguna respuesta (4, 5; 11/2, −3/2, 13/2) coincide con la clave del oficial (−1/3, 3)")

# Discusión: el atajo de elevar al cuadrado solo vale donde B ≥ 0 (solucion.tex)
cuadrados = [(sp.Integer(a_), sp.Integer(b_)) for a_ in range(-6, 7) for b_ in range(-6, 7)]
V.ok(all((abs(a_) < b_) == (a_**2 < b_**2) for a_, b_ in cuadrados if b_ >= 0)
     and any((abs(a_) < b_) != (a_**2 < b_**2) for a_, b_ in cuadrados if b_ < 0)
     and all((abs(a_) < abs(b_)) == ((a_ - b_) * (a_ + b_) < 0) for a_, b_ in cuadrados),
     "discusión y reglas: |A| < |B| ⇔ (A − B)(A + B) < 0 siempre; |A| < B ⇔ A² < B² solo con B ≥ 0 (169 pares)")
V.ok(conj(sp.Abs(x) < x - 1) == sp.S.EmptySet and conj(x**2 < (x - 1)**2) == sp.Interval.open(-sp.oo, sp.Rational(1, 2))
     and sp.expand((x - 1)**2 - x**2) == 1 - 2 * x,
     "discusión: |x| < x − 1 no tiene solución, pero x² < (x − 1)² da x < 1/2")
# Remisión: |x − 2| < a, con a > 0, es el intervalo (2 − a, 2 + a) (MEXT 2010 · Sección 3);
# contraejemplo de la hipótesis: con a ≤ 0 no hay solución, y (2 − a, 2 + a) ya no describe una vecindad de 2
V.ok(all(conj(sp.Abs(x - 2) < av) == abierto(2 - av, 2 + av) and 2 in conj(sp.Abs(x - 2) < av)
         for av in map(sp.Rational, ("1/2", "3", "7")))
     and all(conj(sp.Abs(x - 2) < av) == sp.S.EmptySet and 2 not in conj(sp.Abs(x - 2) < av) and 2 - av >= 2 + av
             for av in map(sp.Rational, ("0", "-1/2", "-3"))),
     "discusión: |x − 2| < a es el intervalo (2 − a, 2 + a) solo con a > 0; con a ≤ 0 es vacío (a = 0, −1/2, −3), como en MEXT 2010 · Sección 3")
# Reglas: con B dependiente de x, las dos desigualdades se intersecan (|A| < B) o se unen (|A| > B)
V.ok(all(conj(sp.Abs(Af) < Bf) == conj(Af < Bf) & conj(Af > -Bf) and conj(sp.Abs(Af) > Bf) == conj(Af > Bf) | conj(Af < -Bf)
         for Af, Bf in [(2 * x - 1, x + 2), (3 * x + 1, x + 5), (x**2 - 4, 3 * x), (x**2 - 4, x - 1)]),
     "reglas: con B dependiente de x, |A| < B es (A < B) ∩ (A > −B) y |A| > B es (A > B) ∪ (A < −B) (cuatro ejemplos)")

# Ninguna respuesta de las prácticas adicionales coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    # extremos del intervalo (1/2, 4) y cuántos enteros contiene (3); los enteros 1, 2 y 3 son consecuencia, no respuestas independientes
    "combinada": {r"\frac{1}{2}", "4", "3"},
    "inversa (1)": {"4", "5"},
    "inversa (2)": {r"\frac{11}{2}", r"-\frac{3}{2}", r"\frac{13}{2}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
