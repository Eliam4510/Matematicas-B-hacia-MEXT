"""Verificación de MEXT 2009 · Sección 1 · Pregunta 3 (B2009-1-3).

V.fin() comprueba solo los renglones con cifras que la máquina entiende sola. Las desigualdades
con la incógnita (x² + x > 0, x² − 2x − 1 < 0, …) no las resuelve sola: aquí cada renglón se cubre
con el conjunto solución exacto que da SymPy (solveset en ℝ) o con la identidad que justifica el
paso, citando el renglón con en=(archivo, fragmento).

Uso:  python contenido/oficiales/B2009-1-3/verificar.py      (código de salida 0 = verde)
Modelo: contenido/oficiales/B2019-1-3/verificar.py y B2006-1-1/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k = V.simbolos("x k")
R = sp.S.Reals
abierto = sp.Interval.open
r2 = sp.sqrt(2)


def conj(rel):
    """Conjunto solución real de una desigualdad en x (o de una conjunción de ellas)."""
    if isinstance(rel, sp.And):
        res = R
        for r in rel.args:
            res = res & conj(r)
        return res
    return sp.solveset(rel, x, R)


def fuera(a, b):
    """x < a o x > b."""
    return sp.Union(abierto(-sp.oo, a), abierto(b, sp.oo))


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
S1 = conj(-x < x**2)
S2 = conj(x**2 < 2 * x + 1)
sol = S1 & S2
V.ok(S1 == fuera(-1, 0) and S2 == abierto(1 - r2, 1 + r2) and sol == abierto(0, 1 + r2)
     and conj((-x < x**2) & (x**2 < 2 * x + 1)) == sol
     and all(((-X < X**2 < 2 * X + 1) == ((-X < X**2) and (X**2 < 2 * X + 1)))
             for X in [sp.Rational(n, 4) for n in range(-16, 17)]),
     "−x < x² < 2x + 1 ⇔ (−x < x²) y (x² < 2x + 1); la solución es (0, 1 + √2)",
     en=("solucion", "Las dos a la vez: (i) $-x < x^2$ y (ii) $x^2 < 2x + 1$"))
V.ok(sp.expand(x**2 + x) == sp.expand(x * (x + 1)) and sp.expand((x**2 - (-x)) - (x**2 + x)) == 0
     and conj(x * (x + 1) > 0) == S1,
     "(i): −x < x² ⇔ x² + x > 0 ⇔ x(x + 1) > 0",
     en=("solucion", "x^2 + x > 0 \\iff x(x + 1) > 0"))
V.ok(sorted(sp.solve(x**2 + x, x)) == [-1, 0] and S1 == fuera(-1, 0),
     "(i): raíces −1 y 0, a = 1 > 0: x < −1 o x > 0", en=("solucion", "Raíces $-1$ y $0$, con $a = 1 > 0$"))
V.ok(sp.expand((2 * x + 1) - x**2 + (x**2 - 2 * x - 1)) == 0 and conj(x**2 - 2 * x - 1 < 0) == S2,
     "(ii): x² < 2x + 1 ⇔ x² − 2x − 1 < 0",
     en=("solucion", "< 2x + 1 \\iff x^2 - 2x - 1 < 0"))
b_, a_, c_ = -2, 1, -1
V.ok((sp.Rational(b_, 2))**2 - a_ * c_ == 2 and sp.Eq((b_**2 - 4 * a_ * c_) / 4, 2)
     and sorted(sp.solve(x**2 - 2 * x - 1, x)) == [1 - r2, 1 + r2]
     and sp.simplify(-sp.Rational(b_, 2 * a_) + sp.sqrt(2) / a_ - (1 + r2)) == 0,
     "D/4 = (−1)² − 1·(−1) = 2; raíces 1 ± √2 = −b/2a ± √(D/4)/a con −b/2a = 1",
     en=("solucion", "\\frac{D}{4} = (-1)^2 - 1 \\cdot (-1) = 2"))
V.ok(S2 == abierto(1 - r2, 1 + r2),
     "(ii): con a = 1 > 0, entre las raíces: 1 − √2 < x < 1 + √2", en=("solucion", "Con $a = 1 > 0$: $1 - \\sqrt{2} < x < 1 + \\sqrt{2}$"))
V.ok(1 - r2 > -1 and r2 < 2 and 2 < 4 and S2 & abierto(-sp.oo, -1) == sp.EmptySet,
     "x < −1: 1 − √2 > −1 (√2 < 2 porque 2 < 4), así que ningún x < −1 cumple (ii)",
     en=("solucion", "Para $x < -1$: $1 - \\sqrt{2} > -1$"))
V.ok(1 - r2 < 0 and r2 > 1 and 1 < 2 and S2 & abierto(0, sp.oo) == abierto(0, 1 + r2) and sol == abierto(0, 1 + r2),
     "x > 0: 1 − √2 < 0 (√2 > 1 porque 1 < 2); queda 0 < x < 1 + √2",
     en=("solucion", "Para $x > 0$: $1 - \\sqrt{2} < 0$"))
xt = sp.Rational(-1, 4)
V.ok(1 in sol and (-1, 1, 3) == (-1, 1**2, 2 * 1 + 1) and -1 < 1 < 3
     and 1 - r2 < xt < 0 and xt in S2 and xt not in sol and -xt == sp.Rational(1, 4) and xt**2 == sp.Rational(1, 16)
     and not (-xt < xt**2),
     "comprobación a ambos lados del extremo izquierdo: x = 1 está en la solución (−1 < 1 < 3); x = −1/4 cumple (ii) "
     "(1 − √2 < −1/4) pero no (i) (−x = 1/4 no es menor que x² = 1/16) y no está en la solución",
     en=("solucion", "Comprobación: $x = 1$ cumple"))
V.clave([sol.start, sol.end])

# Figura de la solución (figuras/solucion.tex): y = x², y = −x, y = 2x + 1; ventana x ∈ [−1.4, 2.8], y ∈ [−1, 6.6]
cortes = [(-1, 1), (0, 0), (1 - r2, (1 - r2)**2), (1 + r2, (1 + r2)**2)]
V.ok(sp.solveset(x**2 + x, x, R) == {-1, 0} and sp.solveset(x**2 - 2 * x - 1, x, R) == {1 - r2, 1 + r2}
     and all(sp.simplify(p[1] - p[0]**2) == 0 for p in cortes)
     and abs(float(1 - r2) + 0.41421) < 1e-4 and abs(float((1 - r2)**2) - 0.17157) < 1e-4
     and abs(float(1 + r2) - 2.41421) < 1e-4 and abs(float((1 + r2)**2) - 5.82843) < 1e-4
     and sp.simplify((1 + r2)**2 - (2 * (1 + r2) + 1)) == 0 and sp.simplify((1 - r2)**2 - (2 * (1 - r2) + 1)) == 0,
     "figura: cortes (−1, 1), (0, 0), (1 − √2, 3 − 2√2 ≈ 0.17) y (1 + √2, 3 + 2√2 ≈ 5.83), coordenadas del .tex")
V.ok(all(-1.0 <= float(p[1]) <= 6.6 and -1.4 <= float(p[0]) <= 2.8 for p in cortes)
     and 2.55**2 <= 6.6 and 2 * 2.75 + 1 <= 6.6 and -0.7 >= -1.0 and 1.4**2 <= 6.6,
     "figura: los cuatro cortes y los trazos dibujados (parábola de −1.4 a 2.55, y = 2x + 1 hasta 2.75, "
     "y = −x de −1.4 a 0.7) caben en la ventana (x de −1.4 a 2.8, y de −1 a 6.6); marcas en −1 y 1 + √2")
V.ok(all(((-X < X**2) == (X < -1 or X > 0)) and ((X**2 < 2 * X + 1) == (1 - r2 < X < 1 + r2))
         for X in [sp.Rational(n, 8) for n in range(-12, 24)]),
     "figura (pie): sobre y = −x fuera de [−1, 0] y bajo y = 2x + 1 entre 1 − √2 y 1 + √2")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: −x < x² < 2x + k
def solucion_k(kv):
    """Conjunto solución de −x < x² < 2x + k, por SymPy."""
    return S1 & sp.solveset(x**2 < 2 * x + kv, x, R)


def formula_k(kv):
    """Fórmula de la Generalización."""
    if kv <= -1:
        return sp.EmptySet
    s = sp.sqrt(1 + kv)
    if kv <= 3:
        return abierto(1 - s if kv <= 0 else 0, 1 + s)
    return sp.Union(abierto(1 - s, -1), abierto(0, 1 + s))


ks = [sp.Integer(n) for n in (-3, -1, 0, 1, 2, 3, 4, 8, 15)] + [sp.Rational(-1, 2), sp.Rational(1, 2), sp.Rational(5, 2)]
V.ok(all(solucion_k(kv) == formula_k(kv) for kv in ks),
     "generalización: la solución de −x < x² < 2x + k coincide con la fórmula por casos para k = −3, −1, −1/2, 0, 1/2, 1, 2, 5/2, 3, 4, 8, 15")
V.ok(conj(x**2 + x > 0) == fuera(-1, 0),
     "generalización (prosa): (i) no depende de k, y sigue siendo x < −1 o x > 0")
V.ok(sp.expand(sp.discriminant(x**2 - 2 * x - k, x) / 4) == 1 + k
     and all(conj(x**2 - 2 * x - kv < 0) == sp.EmptySet for kv in (-3, -2, -1))
     and all(conj(x**2 - 2 * x - kv < 0) != sp.EmptySet for kv in (-sp.Rational(1, 2), 0, 1, 5)),
     "generalización: D/4 = 1 + k; (ii) tiene solución si y solo si k > −1",
     en=("solucion", "tiene solución si y solo si $k > -1$"))
V.ok(set(sp.solve(x**2 - 2 * x - k, x)) == {1 - sp.sqrt(1 + k), 1 + sp.sqrt(1 + k)}
     and all(conj(x**2 - 2 * x - kv < 0) == abierto(1 - sp.sqrt(1 + kv), 1 + sp.sqrt(1 + kv))
             for kv in (-sp.Rational(1, 2), 0, 1, 3, 8)),
     "generalización: para k > −1, (ii) ⇔ 1 − √(1 + k) < x < 1 + √(1 + k)",
     en=("solucion", "Para $k > -1$: $1 - \\sqrt{1 + k} < x <"))
V.ok(all((1 - sp.sqrt(1 + kv) >= -1) == (kv <= 3) for kv in (-sp.Rational(1, 2), 0, 1, 2, 3, sp.Rational(7, 2), 4, 8))
     and sp.solveset(sp.sqrt(1 + k) <= 2, k, R) == sp.Interval(-1, 3)
     and all(S1.intersect(abierto(-sp.oo, -1)).intersect(abierto(1 - sp.sqrt(1 + kv), 1 + sp.sqrt(1 + kv))) == sp.EmptySet
             for kv in (-sp.Rational(1, 2), 0, 1, 2, 3)),
     "generalización: k ≤ 3 ⇔ √(1 + k) ≤ 2 ⇔ 1 − √(1 + k) ≥ −1; la rama x < −1 de (i) no aporta",
     en=("solucion", "Si $k \\le 3$: $1 - \\sqrt{1 + k} \\ge -1$"))
V.ok(all((1 - sp.sqrt(1 + kv) < -1) == (kv > 3) for kv in (4, 8, 15))
     and all(S1.intersect(abierto(-sp.oo, -1)).intersect(abierto(1 - sp.sqrt(1 + kv), 1 + sp.sqrt(1 + kv)))
             == abierto(1 - sp.sqrt(1 + kv), -1) for kv in (4, 8, 15)),
     "generalización: k > 3 ⇒ 1 − √(1 + k) < −1 y aparece el intervalo (1 − √(1 + k), −1)",
     en=("solucion", "Si $k > 3$: $1 - \\sqrt{1 + k} < -1$"))
V.ok(all(1 - sp.sqrt(1 + kv) >= 0 and solucion_k(kv) == abierto(1 - sp.sqrt(1 + kv), 1 + sp.sqrt(1 + kv))
         for kv in (sp.Rational(-3, 4), sp.Rational(-1, 2), sp.Rational(-1, 4), sp.Integer(0)))
     and all(1 - sp.sqrt(1 + kv) < 0 and solucion_k(kv) == abierto(0, 1 + sp.sqrt(1 + kv))
             for kv in (sp.Rational(1, 2), 1, 2, 3))
     and solucion_k(1) == sol,
     "generalización (prosa): si −1 < k ≤ 0, 1 − √(1 + k) ≥ 0 y la solución es (1 − √(1 + k), 1 + √(1 + k)); "
     "si 0 < k ≤ 3, 1 − √(1 + k) < 0 y la solución es (0, 1 + √(1 + k)); k = 1 es el problema")

# 2.2 La matemática detrás: ordenar las abscisas sin calculadora
V.ok(-1 < 1 - r2 < 0 < 1 + r2 and (-1 < 1 - r2) == (r2 < 2) == (2 < 4) and (1 - r2 < 0) == (1 < r2) == (1 < 2),
     "abscisas ordenadas: −1 < 1 − √2 < 0 < 1 + √2, con √2 < 2 ⇔ 2 < 4 y 1 < √2 ⇔ 1 < 2")
V.ok(1 < r2 < 2 and 1 < 2 < 4 and sp.Integer(1) < r2**2 < sp.Integer(4) and -1 < 1 - r2 < 0
     and 1 - 2 < 1 - r2 < 1 - 1,
     "acotar el radical entre enteros: 1 < √2 < 2 (1 < 2 < 4) da 1 − 2 < 1 − √2 < 1 − 1, es decir, −1 < 1 − √2 < 0",
     en=("solucion", "$1 < \\sqrt{2} < 2$"))
V.ok(-1 < 1 - r2 < 0 and (r2 < 2) and (2 < 4),
     "«Lo que te llevas»: 1 < √2 < 2 da −1 < 1 − √2 < 0")
V.ok(abs(float(1 - r2) + 0.41) < 0.01, "prosa: 1 − √2 ≈ −0.41")

# 2.3 Método directo y método general
V.ok(S2 == abierto(1 - r2, 1 + r2) and 1 - r2 > -1, "método directo: (ii) da (1 − √2, 1 + √2), con 1 − √2 > −1",
     en=("solucion", "(ii) da $1 - \\sqrt{2} < x < 1 + \\sqrt{2}$, con $1 - \\sqrt{2} > -1$"))
V.ok(all(X + 1 > 0 for X in [1 - r2, 0, 1, 1 + r2]) and 1 - r2 + 1 > 0
     and conj((x * (x + 1) > 0)) & abierto(1 - r2, 1 + r2) == conj(x > 0) & abierto(1 - r2, 1 + r2) == abierto(0, 1 + r2),
     "método directo: en (1 − √2, 1 + √2), x + 1 > 0 y x(x + 1) > 0 ⇔ x > 0",
     en=("solucion", "Ahí $x + 1 > 0$"))
V.ok(conj(x > 0) & abierto(1 - r2, 1 + r2) == abierto(0, 1 + r2), "método directo: resultado 0 < x < 1 + √2",
     en=("solucion", "y queda $0 < x < 1 + \\sqrt{2}$"))
V.ok(sp.expand((x + sp.Rational(1, 2))**2 - sp.Rational(1, 4) - (x**2 + x)) == 0
     and conj(x**2 + x > 0) == conj((x + sp.Rational(1, 2))**2 > sp.Rational(1, 4))
     and conj((x + sp.Rational(1, 2))**2 > sp.Rational(1, 4)) == conj(sp.Abs(x + sp.Rational(1, 2)) > sp.Rational(1, 2)),
     "método general: x² + x > 0 ⇔ (x + 1/2)² > 1/4 (sumar 1/4) ⇔ |x + 1/2| > 1/2 (√(u²) = |u|)",
     en=("solucion", r"x^2 + x > 0 \iff \left\lvert x + \frac{1}{2} \right\rvert"))
V.ok(conj(sp.Abs(x + sp.Rational(1, 2)) > sp.Rational(1, 2)) == fuera(-1, 0)
     and sp.Union(conj(x + sp.Rational(1, 2) < -sp.Rational(1, 2)), conj(x + sp.Rational(1, 2) > sp.Rational(1, 2))) == fuera(-1, 0),
     "método general: |x + 1/2| > 1/2 ⇔ x < −1 o x > 0 (|A| > B ⇔ A < −B o A > B)",
     en=("solucion", r"\frac{1}{2} \iff x < -1 \text{ o } x > 0"))
V.ok(sp.expand((x - 1)**2 - 2 - (x**2 - 2 * x - 1)) == 0
     and conj(x**2 - 2 * x - 1 < 0) == conj((x - 1)**2 < 2) == conj(sp.Abs(x - 1) < r2),
     "método general: x² − 2x − 1 < 0 ⇔ (x − 1)² < 2 (sumar 2) ⇔ |x − 1| < √2",
     en=("solucion", r"x^2 - 2x - 1 < 0 \iff \lvert x - 1 \rvert"))
V.ok(conj(sp.Abs(x - 1) < r2) == abierto(1 - r2, 1 + r2) and sp.Intersection(conj(-r2 < x - 1), conj(x - 1 < r2)) == abierto(1 - r2, 1 + r2),
     "método general: |x − 1| < √2 ⇔ 1 − √2 < x < 1 + √2 (|A| < B ⇔ −B < A < B)",
     en=("solucion", r"$\iff 1 - \sqrt{2} < x < 1 + \sqrt{2}$"))
V.ok(fuera(-1, 0) & abierto(1 - r2, 1 + r2) == sol == abierto(0, 1 + r2) and -1 < 1 - r2 < 0,
     "método general: intersección de (i) y (ii) = (0, 1 + √2), porque −1 < 1 − √2 < 0",
     en=("solucion", "Intersección: $0 < x < 1 + \\sqrt{2}$"))
# El directo solo ahorra resolver (i) por ramas: en el intervalo de (ii) basta x + 1 > 0; el general siempre vale
V.ok(all(X + 1 > 0 for X in (1 - r2, 0, 1, 1 + r2)) and (S2 & abierto(-sp.oo, -1)) == sp.EmptySet
     and conj(x**2 + x > 0) & S2 == conj(x > 0) & S2 == sol,
     "directo frente a general: en (1 − √2, 1 + √2) se tiene x + 1 > 0; (i) ∩ (ii) = (x > 0) ∩ (ii) = (0, 1 + √2)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
err = conj(x > -1) & S2
V.ok(err == abierto(1 - r2, 1 + r2) and err != sol and conj(x**2 > -x) == fuera(-1, 0),
     "Trampa: dividir entre x da x > −1 y la intersección con (ii) es (1 − √2, 1 + √2), distinta de la respuesta; "
     "x² > −x ⇔ x < −1 o x > 0")
xt = sp.Rational(-1, 4)
V.ok(1 - r2 < xt < 0 and -xt == sp.Rational(1, 4) and xt**2 == sp.Rational(1, 16) and not (-xt < xt**2)
     and -xt > xt**2 and xt in err and xt not in sol,
     "Trampa: x = −1/4 está en (1 − √2, 0), −x = 1/4 > x² = 1/16, así que no cumple −x < x² y no está en la solución")
V.ok(abs(float(1 - r2) + 0.41) < 0.01 and all(X not in sol and X in err for X in (sp.Rational(-1, 4), sp.Rational(-1, 10), sp.Rational(-2, 5)))
     and sol.start != 1 - r2,
     "Trampa (comprobación): todo punto de (1 − √2, 0) cumple la respuesta errónea y falla la original, así que el extremo izquierdo no es 1 − √2")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela: −2x < x² < x + 1 → { 0 < x < (1 + √5)/2 }
r5 = sp.sqrt(5)
G1 = conj(-2 * x < x**2)
G2 = conj(x**2 < x + 1)
solg = G1 & G2
V.ok(G1 == fuera(-2, 0) and sp.expand(x**2 + 2 * x) == sp.expand(x * (x + 2)) and conj(x * (x + 2) > 0) == G1
     and sp.expand((x**2 - (-2 * x)) - (x**2 + 2 * x)) == 0,
     "gemela: (i) −2x < x² ⇔ x² + 2x > 0 ⇔ x(x + 2) > 0 ⇔ x < −2 o x > 0",
     en=("respuestas", "x^2 + 2x > 0 \\iff x(x + 2) > 0"))
V.ok(sorted(sp.solve(x**2 + 2 * x, x)) == [-2, 0] and G1 == fuera(-2, 0),
     "gemela: raíces −2 y 0 con a = 1 > 0: x < −2 o x > 0", en=("respuestas", "Raíces $-2$ y $0$, con $a = 1 > 0$"))
V.ok(sp.expand((x + 1) - x**2 + (x**2 - x - 1)) == 0 and conj(x**2 - x - 1 < 0) == G2,
     "gemela: (ii) x² < x + 1 ⇔ x² − x − 1 < 0", en=("respuestas", "< x + 1 \\iff x^2 - x - 1 < 0"))
V.ok((-1)**2 - 4 * 1 * (-1) == 5 and sorted(sp.solve(x**2 - x - 1, x)) == [(1 - r5) / 2, (1 + r5) / 2],
     "gemela: D = 5 y raíces (1 ± √5)/2", en=("respuestas", "D = (-1)^2 - 4 \\cdot 1 \\cdot (-1) = 5"))
V.ok(G2 == abierto((1 - r5) / 2, (1 + r5) / 2), "gemela: (ii) entre las raíces (a = 1 > 0)",
     en=("respuestas", "Con $a = 1 > 0$: $(1 - \\sqrt{5})/2 < x"))
V.ok((1 - r5) / 2 > -2 and r5 < 3 and 5 < 9 and (1 - 3) / 2 > -2 and G2 & abierto(-sp.oo, -2) == sp.EmptySet,
     "gemela: x < −2: √5 < 3 (5 < 9) da (1 − √5)/2 > (1 − 3)/2 = −1 > −2; ningún x < −2 cumple (ii)",
     en=("respuestas", "Para $x < -2$: $(1 - \\sqrt{5})/2 > -2$, porque $\\sqrt{5} < 3$"))
V.ok((1 - r5) / 2 < 0 and r5 > 2 and 4 < 5 and sp.Rational(1 - 2, 2) < 0
     and solg == abierto(0, (1 + r5) / 2) and G2 & abierto(0, sp.oo) == solg,
     "gemela: x > 0: √5 > 2 (4 < 5) da (1 − √5)/2 < (1 − 2)/2 = −1/2 < 0; queda 0 < x < (1 + √5)/2",
     en=("respuestas", "Para $x > 0$: $(1 - \\sqrt{5})/2 < 0$, porque $\\sqrt{5} > 2$"))
V.ok(2 < r5 < 3 and 4 < 5 < 9, "gemela (pista 3): acotar el radical entre enteros, 2 < √5 < 3 (4 < 5 < 9)")
xg = sp.Rational(-1, 2)
V.ok(1 in solg and (-2 * 1, 1**2, 1 + 1) == (-2, 1, 2) and -2 < 1 < 2
     and (1 - r5) / 2 < xg < 0 and xg in G2 and xg not in solg and -2 * xg == 1 and xg**2 == sp.Rational(1, 4)
     and not (-2 * xg < xg**2),
     "gemela: comprobación a ambos lados del extremo izquierdo: x = 1 cumple (−2 < 1 < 2); x = −1/2 cumple (ii) "
     "pero no (i) (−2x = 1 no es menor que x² = 1/4) y no está en la solución",
     en=("respuestas", "Comprobación: $x = 1$ cumple"))
V.ok(solg.inf == 0 and solg.sup == (1 + r5) / 2 and solg != sol and (solg.sup != 1 + r2),
     "gemela: respuesta ① 0 ② (1 + √5)/2, distinta de la del oficial (① 0 ② 1 + √2)")
xs = sp.Rational(-1, 2)
V.ok(xs in G2 and xs not in solg and -2 * xs == 1 and xs**2 == sp.Rational(1, 4) and not (-2 * xs < xs**2),
     "gemela, «Si se obtuvo»: la segunda desigualdad sola da (1 − √5)/2 < x < (1 + √5)/2; x = −1/2 está ahí y no cumple −2x < x²")
V.ok(G2 == abierto((1 - r5) / 2, (1 + r5) / 2),
     "gemela, «Si se obtuvo»: (1 − √5)/2 < x < (1 + √5)/2 es la solución de la segunda desigualdad sola")

# Variación: la solución de −x < x² < 4x + k es exactamente 0 < x < 5 ⇒ k = 5
def solucion_var(kv):
    """Conjunto solución de −x < x² < 4x + k, por SymPy."""
    return S1 & sp.solveset(x**2 < 4 * x + kv, x, R)


sol_k5 = solucion_var(5)
V.ok(sp.solve(sp.Eq(2 + sp.sqrt(4 + k), 5), k) == [5] and sol_k5 == abierto(0, 5)
     and all(solucion_var(kv) != abierto(0, 5) for kv in (-5, -4, -3, -1, 0, 1, 3, 4, 6, 12)),
     "variación: k = 5 es el único valor para el que la solución de −x < x² < 4x + k es (0, 5) (comprobado con otros k)")
V.ok(S1 == fuera(-1, 0), "variación: (i) −x < x² ⇔ x < −1 o x > 0",
     en=("respuestas", "< x^2 \\iff x < -1 \\text{ o } x > 0"))
V.ok(sp.expand((4 * x + k) - x**2 + (x**2 - 4 * x - k)) == 0 and sp.expand(sp.discriminant(x**2 - 4 * x - k, x) / 4) == 4 + k,
     "variación: x² < 4x + k ⇔ x² − 4x − k < 0, con D/4 = 4 + k",
     en=("respuestas", "< 4x + k \\iff x^2 - 4x - k < 0"))
V.ok(set(sp.solve(x**2 - 4 * x - k, x)) == {2 - sp.sqrt(4 + k), 2 + sp.sqrt(4 + k)}
     and all(conj(x**2 - 4 * x - kv < 0) == abierto(2 - sp.sqrt(4 + kv), 2 + sp.sqrt(4 + kv)) for kv in (-3, 0, 5, 12))
     and conj(x**2 - 4 * x - (-4) < 0) == sp.EmptySet,
     "variación: raíces 2 ± √(4 + k); (ii) se cumple entre ellas (a = 1 > 0, k > −4)",
     en=("respuestas", "Raíces de (ii): $x = 2 \\pm \\sqrt{4 + k}$"))
V.ok(all(solucion_var(kv).sup == 2 + sp.sqrt(4 + kv) for kv in (-3, 0, 1, 5, 12)) and S1.sup == sp.oo,
     "variación: el extremo derecho de la solución es la raíz mayor de (ii), pues (i) no acota por arriba",
     en=("respuestas", "La solución termina en $5$"))
V.ok(sp.solve(sp.Eq(2 + sp.sqrt(4 + k), 5), k) == [5] and sp.solve(sp.Eq(sp.sqrt(4 + k), 3), k) == [5]
     and (3 > 0) and 3**2 == 9,
     "variación: √(4 + k) = 3 ⇔ 4 + k = 9 ⇔ k = 5", en=("respuestas", "\\sqrt{4 + k} = 3 \\iff 4 + k = 9 \\iff k = 5"))
V.ok(sp.factor(x**2 - 4 * x - 5) == (x + 1) * (x - 5) and conj((x + 1) * (x - 5) < 0) == abierto(-1, 5),
     "variación: con k = 5, x² − 4x − 5 = (x + 1)(x − 5) < 0 ⇔ −1 < x < 5", en=("respuestas", "(x + 1)(x - 5) < 0"))
V.ok(S1 & abierto(-1, 5) == abierto(0, 5) and abierto(-sp.oo, -1) & abierto(-1, 5) == sp.EmptySet,
     "variación: (i) ∩ (−1, 5) = (0, 5); la rama x < −1 queda fuera porque −1 está excluido",
     en=("respuestas", "Intersección con (i)"))
V.ok(2 - sp.sqrt(4 + 5) == -1
     and all(1 < -4 + kv and (solucion_var(kv) & abierto(-sp.oo, -1)) != sp.EmptySet for kv in (6, 12))
     and all(2 + sp.sqrt(4 + a1) < 2 + sp.sqrt(4 + a2) for a1, a2 in [(-4, 0), (0, 5), (5, 12)]),
     "variación (prosa): en k = 5 la raíz izquierda es −1; para k > 5 (1 < −4 + k) aparece solución en x < −1; 2 + √(4 + k) crece con k")

# Transferencia: |x² − 4| < 3
T = conj(sp.Abs(x**2 - 4) < 3)
r7 = sp.sqrt(7)
V.ok(T == sp.Union(abierto(-r7, -1), abierto(1, r7)),
     "transferencia: |x² − 4| < 3 ⇔ −√7 < x < −1 o 1 < x < √7")
V.ok(conj(sp.Abs(x**2 - 4) < 3) == conj((-3 < x**2 - 4) & (x**2 - 4 < 3)),
     "transferencia: |x² − 4| < 3 ⇔ −3 < x² − 4 < 3", en=("respuestas", "{< 3 \\iff -3 < x^2 - 4 < 3"))
V.ok(conj((-3 < x**2 - 4) & (x**2 - 4 < 3)) == conj((1 < x**2) & (x**2 < 7)),
     "transferencia: −3 < x² − 4 < 3 ⇔ 1 < x² < 7 (sumar 4)", en=("respuestas", "-3 < x^2 - 4 < 3 \\iff 1 < x^2 < 7"))
V.ok(conj(x**2 > 1) == fuera(-1, 1) and conj((x - 1) * (x + 1) > 0) == fuera(-1, 1),
     "transferencia: x² > 1 ⇔ (x − 1)(x + 1) > 0 ⇔ x < −1 o x > 1", en=("respuestas", "x^2 > 1 \\iff (x - 1)(x + 1) > 0"))
V.ok(conj(x**2 < 7) == abierto(-r7, r7) and conj(x**2 - 7 < 0) == abierto(-r7, r7),
     "transferencia: x² < 7 ⇔ x² − 7 < 0 ⇔ −√7 < x < √7", en=("respuestas", "x^2 < 7 \\iff x^2 - 7 < 0"))
V.ok(-r7 < -1 and 1 < r7 and 1 < 7 and fuera(-1, 1) & abierto(-r7, r7) == T,
     "transferencia: −√7 < −1 y 1 < √7 (1 < 7); la intersección es (−√7, −1) ∪ (1, √7)",
     en=("respuestas", "Como $-\\sqrt{7} < -1$ y $1 < \\sqrt{7}$"))
V.ok(2 < r7 < 3 and 4 < 7 < 9 and [n for n in range(-5, 6) if n in T] == [-2, 2]
     and [n for n in range(-5, 6) if n in abierto(1, r7)] == [2],
     "transferencia (2): 2 < √7 < 3 (4 < 7 < 9); el único entero de (1, √7) es 2",
     en=("respuestas", "$2 < \\sqrt{7} < 3$"))
V.ok([n for n in range(-5, 6) if n in abierto(-r7, -1)] == [-2] and abs(2**2 - 4) == 0 < 3,
     "transferencia (2): el único entero de (−√7, −1) es −2; |2² − 4| = 0 < 3",
     en=("respuestas", "El único entero de $(-\\sqrt{7}, -1)$ es $x = -2$"))
V.ok(sp.Abs(0 - 4) == 4 and not (4 < 3) and 0 not in T and 0 in abierto(-r7, r7),
     "transferencia, «Si se obtuvo»: −√7 < x < √7 contiene x = 0, con |0 − 4| = 4, que no es menor que 3")
V.ok(abs(float(r7) - 2.65) < 0.01, "transferencia (pista): √7 ≈ 2.65")
V.ok(T != sol and solg != sol and sol_k5 != sol and sp.Integer(5) not in (sol.start, sol.end),
     "las tres prácticas no repiten la respuesta del oficial (0, 1 + √2)")

# =============================================================================================
# Remisiones: cada oficial citado comparte de verdad el esquema, contra su clave
# =============================================================================================
import comun  # noqa: E402

probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2006-1-1: |2x − 1| < x + 2 se abre en la doble desigualdad −(x + 2) < 2x − 1 < x + 2, que se separa e interseca
d_abs = conj(sp.Abs(2 * x - 1) < x + 2)
V.ok(d_abs == abierto(-sp.Rational(1, 3), 3)
     and d_abs == conj(-(x + 2) < 2 * x - 1) & conj(2 * x - 1 < x + 2)
     and "dfrac{1}{3}" in probs["B2006-1-1"]["clave"] and probs["B2006-1-1"]["clave"].endswith("3"),
     "cita B2006-1-1: |2x − 1| < x + 2 ⇔ −(x + 2) < 2x − 1 < x + 2 ⇔ (x > −1/3) y (x < 3), intersección −1/3 < x < 3 (clave)")
# B2014-1-4: al quitar los logaritmos queda una cuadrática, que se interseca con el dominio x > 2
V.ok(conj(x * (x - 2) < 8) == abierto(-2, 4) and conj(x * (x - 2) < 8) & abierto(2, sp.oo) == abierto(2, 4)
     and probs["B2014-1-4"]["clave"].replace(" ", "") == "2|4",
     "cita B2014-1-4: x(x − 2) < 8 ⇔ −2 < x < 4, y con el dominio x > 2 queda 2 < x < 4 (clave)")
# B2013-3: la condición del parámetro es una cuadrática en m, (3 − m)² − 8 > 0, de raíces irracionales 3 ± 2√2
mm = sp.Symbol("m", real=True)
V.ok(sp.solveset((3 - mm)**2 - 8 > 0, mm, R) == sp.Union(abierto(-sp.oo, 3 - 2 * sp.sqrt(2)), abierto(3 + 2 * sp.sqrt(2), sp.oo))
     and sp.Intersection(sp.solveset((3 - mm)**2 - 8 > 0, mm, R), abierto(0, 1)) == abierto(0, 3 - 2 * sp.sqrt(2))
     and "3 - 2" in probs["B2013-3"]["clave"],
     "cita B2013-3: (3 − m)² − 8 > 0 es una cuadrática en m con raíces 3 ± 2√2; con 0 < m < 1 queda 0 < m < 3 − 2√2 (clave)")

# B2015-1-1: con t = log x, (log a + t)(log b + t) + 1 = 0 tiene discriminante (log b − log a)² − 4, y exigir D ≥ 0
# es la cuadrática u² ≥ 4 en u = log(b/a)
t_, la_, lb_, u_ = sp.symbols("t la lb u", real=True)
disc_15 = sp.expand(sp.discriminant(sp.expand((la_ + t_) * (lb_ + t_) + 1), t_))
V.ok(sp.simplify(disc_15 - ((lb_ - la_)**2 - 4)) == 0
     and sp.solveset(u_**2 - 4 >= 0, u_, R) == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval(2, sp.oo))
     and "100" in probs["B2015-1-1"]["clave"] and "dfrac{1}{100}" in probs["B2015-1-1"]["clave"],
     "cita B2015-1-1: el discriminante de (log a + t)(log b + t) + 1 = 0 es (log b − log a)² − 4 ≥ 0, cuadrática u² ≥ 4 en u = log(b/a): "
     "u ≤ −2 o u ≥ 2, es decir, b/a ≥ 100 o b/a ≤ 1/100 (clave)")

# =============================================================================================
# Extensión (§8, nivel 2): Estrategia de 4–6 líneas
# =============================================================================================
import re  # noqa: E402

_sol = (Path(__file__).resolve().parent / "solucion.tex").read_text(encoding="utf-8")
_est = re.search(r"\\begin\{Estrategia\}(.*?)\\end\{Estrategia\}", _sol, flags=re.S).group(1)
_est = re.sub(r"\s+", " ", re.sub(r"[{}$]", "", re.sub(r"\\[a-zA-Z]+", "", _est))).strip()
# Medida orientativa: junto a la figura lateral caben unas 54 letras
# visibles por renglón (6 renglones ≈ 324 letras)
_lineas = -(-len(_est) // 54)
V.ok(4 <= _lineas <= 6, f"§8 (nivel 2): Estrategia de 4–6 líneas (≈ {_lineas}: {len(_est)} letras visibles)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e intención (f)
# =============================================================================================
aa, mm = V.simbolos("aa mm")
r3 = sp.sqrt(3)
claves_tex = {i_: [c_.strip().replace(" ", "") for c_ in r_["clave"].split("|")] for i_, r_ in probs.items() if i_ != "B2009-1-3"}


def tokens_en_claves(*tokens):
    """Oficiales cuya clave contiene alguno de estos fragmentos (sin espacios) en alguna casilla."""
    return sorted({i_ for i_, cl_ in claves_tex.items() for t_ in tokens for c_ in cl_ if t_ in c_})


# Gemela (propiedad que conserva del oficial): la raíz izquierda de x² − x − 1 = 0, (1 − √5)/2 ≈ −0.618, cae entre −2 y 0,
# el tramo en que la rama x < −2 de −2x < x² no actúa (como 1 − √2 ≈ −0.414 entre −1 y 0 en el oficial)
V.ok(-2 < (1 - r5) / 2 < 0 and -1 < 1 - r2 < 0 and (conj(x**2 < x + 1) & abierto(-sp.oo, -2)) == sp.S.EmptySet
     and solg == abierto(0, (1 + r5) / 2),
     "gemela: conserva la propiedad del oficial: la raíz izquierda (1 − √5)/2 está entre −2 y 0, y la rama x < −2 no aporta")

# --- Combinada: CUA.DISC (f > 0 para todo x ⇔ D < 0) + CUA.DESIG (resolver a² − 4a < 0 en a)
fcm = x**2 + 2 * (aa - 1) * x + 2 * aa + 1
Dcm = sp.discriminant(fcm, x)
malla_a = [sp.Rational(n_, 2) for n_ in range(-6, 15)]                      # a de −3 a 7 con paso 1/2
V.ok(all((conj(fcm.subs(aa, av) > 0) == R) == (Dcm.subs(aa, av) < 0) for av in malla_a)
     and sp.diff(fcm, x, 2) == 2 > 0,
     "combinada (1): con coeficiente principal 1 > 0, f(x) > 0 para todo x real ⇔ D < 0 (comprobado con a = −3, −2.5, …, 7)",
     en=("respuestas:combinada", "Con coeficiente principal $1 > 0$: $f(x) > 0$"))
V.ok(sp.expand(Dcm / 4 - ((aa - 1)**2 - 1 * (2 * aa + 1))) == 0 and sp.expand(Dcm / 4 - (aa**2 - 4 * aa)) == 0,
     "combinada (1): D/4 = (a − 1)² − 1·(2a + 1) = a² − 4a, con b′ = a − 1",
     en=("respuestas:combinada", r"\dfrac{D}{4} = (a - 1)^2"))
solA = sp.solveset(aa**2 - 4 * aa < 0, aa, R)
V.ok(solA == abierto(0, 4) and sp.expand(aa * (aa - 4) - (aa**2 - 4 * aa)) == 0
     and all((av in solA) == (conj(fcm.subs(aa, av) > 0) == R) for av in malla_a),
     "combinada (1): a² − 4a < 0 ⇔ a(a − 4) < 0 ⇔ 0 < a < 4; coincide con los a de la malla para los que f > 0 en todo ℝ",
     en=("respuestas:combinada", r"a^2 - 4a < 0 \iff a(a - 4) < 0"))
f2, f5 = fcm.subs(aa, 2), fcm.subs(aa, 5)
V.ok(sp.expand(f2 - (x**2 + 2 * x + 5)) == 0 and sp.expand(f2 - ((x + 1)**2 + 4)) == 0 and conj(f2 > 0) == R
     and sp.expand(f5 - (x**2 + 8 * x + 11)) == 0 and f5.subs(x, -4) == -5 < 0 and 16 - 32 + 11 == -5,
     "combinada (1): con a = 2, f = x² + 2x + 5 = (x + 1)² + 4 > 0 siempre; con a = 5, f = x² + 8x + 11 y f(−4) = −5 < 0",
     en=("respuestas:combinada", "Comprobación: con $a = 2$"))
V.ok(all((conj(fcm.subs(aa, av) >= 0) == R) == (Dcm.subs(aa, av) <= 0) for av in malla_a),
     "combinada (2): f(x) ≥ 0 para todo x ⇔ D ≤ 0 (se admite la raíz doble); comprobado con a = −3, …, 7",
     en=("respuestas:combinada", r"(2) Con $f(x) \ge 0$"))
solB = sp.solveset(aa**2 - 4 * aa <= 0, aa, R)
V.ok(solB == sp.Interval(0, 4) and sp.expand(aa * (aa - 4) - (aa**2 - 4 * aa)) == 0
     and all((av in solB) == (conj(fcm.subs(aa, av) >= 0) == R) for av in malla_a),
     "combinada (2): a² − 4a ≤ 0 ⇔ a(a − 4) ≤ 0 ⇔ 0 ≤ a ≤ 4",
     en=("respuestas:combinada", r"a^2 - 4a \le 0 \iff a(a - 4) \le 0"))
f0_, f4_ = fcm.subs(aa, 0), fcm.subs(aa, 4)
V.ok(sp.expand(f0_ - (x - 1)**2) == 0 and sp.expand(f4_ - (x + 3)**2) == 0 and f0_.subs(x, 1) == 0 and f4_.subs(x, -3) == 0
     and conj(f0_ > 0) != R and conj(f4_ > 0) != R and conj(f0_ >= 0) == R and conj(f4_ >= 0) == R,
     "combinada (2): con a = 0, f = (x − 1)² y con a = 4, f = (x + 3)²: f ≥ 0 siempre, pero f(1) = 0 y f(−3) = 0 (no cumplen >)",
     en=("respuestas:combinada", r"Con $a = 0$: $f(x) = x^2 - 2x + 1"))
V.ok(sp.solveset(Dcm > 0, aa, R) == sp.Union(abierto(-sp.oo, 0), abierto(4, sp.oo)) and f5.subs(x, -4) == -5 < 0,
     "combinada, «Si se obtuvo a < 0 o a > 4»: es el conjunto donde D > 0; con a = 5, f(−4) = −5 < 0")
V.ok(solA != sol and solA != solB and tokens_en_claves(r"0<a<4") == [] and ["0", "4"] not in claves_tex.values()
     and not any(set(cl_) == {"0", "4"} for cl_ in claves_tex.values()),
     "combinada: las respuestas (0 < a < 4; 0 ≤ a ≤ 4) no son la clave de ningún oficial ni la del oficial (0 | 1 + √2)")

# --- Intención: −x < x² < 2x + m; propiedad: la raíz izquierda 1 − √(1 + m) está entre −1 y 0
raiz_izq = lambda mv: 1 - sp.sqrt(1 + mv)                                    # noqa: E731
propiedad = lambda mv: -1 < raiz_izq(mv) < 0                                 # noqa: E731
rama_neg = lambda mv: conj(x**2 < 2 * x + mv) & abierto(-sp.oo, -1)          # tramo de (ii) con x < −1  # noqa: E731
V.ok(conj(-x < x**2) == fuera(-1, 0) == conj(x * (x + 1) > 0) and sp.expand(x * (x + 1) - (x**2 + x)) == 0,
     "intención (i): −x < x² ⇔ x(x + 1) > 0 ⇔ x < −1 o x > 0, sin depender de m",
     en=("respuestas:intencion", r"(i) $-x < x^2 \iff x(x + 1) > 0"))
V.ok(sp.expand(sp.discriminant(x**2 - 2 * x - mm, x) / 4 - (1 + mm)) == 0
     and all(sorted(sp.solve(x**2 - 2 * x - mv, x)) == sorted([1 - sp.sqrt(1 + mv), 1 + sp.sqrt(1 + mv)]) for mv in (2, 4, 5, 8))
     and all(conj(x**2 < 2 * x + mv) == abierto(1 - sp.sqrt(1 + mv), 1 + sp.sqrt(1 + mv)) for mv in (2, 4, 5, 8)),
     "intención (ii): x² < 2x + m ⇔ x² − 2x − m < 0, con D/4 = 1 + m y raíces 1 ± √(1 + m); entre ellas (m = 2, 4, 5, 8)",
     en=("respuestas:intencion", r"(ii) $x^2 < 2x + m \iff"))
V.ok(sp.solve(x**2 - 2 * x - 2, x) == [1 - r3, 1 + r3] and 1 < r3 < 2 and 1 < 3 < 4,
     "intención (1): con m = 2, las raíces son 1 ± √3 y 1 < √3 < 2 (1 < 3 < 4)",
     en=("respuestas:intencion", r"(1) $m = 2$: raíces $1 \pm \sqrt{3}$"))
V.ok(propiedad(2) and rama_neg(2) == sp.S.EmptySet and -1 < 1 - r3 < 0
     and not propiedad(4) and rama_neg(4) == abierto(1 - r5, -1) and -2 < 1 - r5 < -1 and 2 < r5 < 3 and 4 < 5 < 9
     and sp.solve(x**2 - 2 * x - 4, x) == [1 - r5, 1 + r5],
     "intención (1): con m = 2 la propiedad se cumple (−1 < 1 − √3 < 0) y la rama x < −1 queda vacía; con m = 4 no "
     "(−2 < 1 − √5 < −1) y la rama aporta (1 − √5, −1)",
     en=[("respuestas:intencion", r"Entonces $-1 < 1 - \sqrt{3} < 0$"), ("respuestas:intencion", r"$m = 4$: raíces $1 \pm \sqrt{5}$")])
# la propiedad es lo que decide si la rama x < −1 aporta (malla de m en (−1, 12], con la frontera m = 3 aparte)
mallas_m = [sp.Rational(n_, 4) for n_ in range(-3, 48)]
V.ok(all((rama_neg(mv) == sp.S.EmptySet) == (raiz_izq(mv) >= -1) for mv in mallas_m)
     and all(propiedad(mv) == (0 < mv < 3) for mv in mallas_m),
     "intención: la rama x < −1 queda vacía exactamente cuando la raíz izquierda es ≥ −1, y «entre −1 y 0» equivale a 0 < m < 3 (malla de m)")
sol_m2 = conj(-x < x**2) & conj(x**2 < 2 * x + 2)
sol_m4 = conj(-x < x**2) & conj(x**2 < 2 * x + 4)
V.ok(sol_m2 == abierto(0, 1 + r3) and conj(x**2 < 2 * x + 2) == abierto(1 - r3, 1 + r3) and -1 < 1 - r3,
     "intención (2): con m = 2, (ii) da 1 − √3 < x < 1 + √3 y la solución es 0 < x < 1 + √3",
     en=("respuestas:intencion", r"(2) $m = 2$: (ii) da"))
V.ok(sol_m4 == sp.Union(abierto(1 - r5, -1), abierto(0, 1 + r5)) and conj(x**2 < 2 * x + 4) == abierto(1 - r5, 1 + r5)
     and (conj(x**2 < 2 * x + 4) & abierto(-sp.oo, -1)) == abierto(1 - r5, -1)
     and (conj(x**2 < 2 * x + 4) & abierto(0, sp.oo)) == abierto(0, 1 + r5),
     "intención (2): con m = 4, (ii) da 1 − √5 < x < 1 + √5; con x < −1 queda 1 − √5 < x < −1 y con x > 0, 0 < x < 1 + √5",
     en=("respuestas:intencion", r"$m = 4$: (ii) da"))
xp = sp.Rational(-11, 10)
V.ok(xp in sol_m4 and sp.Rational(11, 10) < sp.Rational(121, 100) < sp.Rational(9, 5)
     and -xp == sp.Rational(11, 10) and xp**2 == sp.Rational(121, 100) and 2 * xp + 4 == sp.Rational(9, 5),
     "intención: x = −11/10 cumple −x < x² < 2x + 4 (11/10 < 121/100 < 9/5), es decir, está en la solución con m = 4",
     en=("respuestas:intencion", r"Comprobación con $x = -\frac{11}{10}$"))
V.ok(xp not in conj(x**2 < 2 * x + 2) and xp not in sol_m2 and xp**2 > 2 * xp + 2 and 2 * xp + 2 == sp.Rational(-1, 5)
     and sp.Rational(121, 100) > sp.Rational(-1, 5),
     "intención: con m = 2, x = −11/10 no cumple (ii) (121/100 > 2x + 2 = −1/5) y no está en la solución",
     en=("respuestas:intencion", "Con $m = 2$ el mismo valor no cumple (ii)"))
atajo = abierto(0, 1 + r5)
V.ok(atajo != sol_m4 and xp in sol_m4 and xp not in atajo and sol_m4 - atajo == abierto(1 - r5, -1),
     "intención, «Si se obtuvo 0 < x < 1 + √5 con m = 4»: el atajo omite exactamente el tramo (1 − √5, −1), que contiene a x = −11/10")
V.ok(sol_m2 != sol and sol_m4 != sol and sol_m2 != solg and sol_m4 != solg and sol_m2.end == 1 + r3 != 1 + r2
     and tokens_en_claves(r"1+\sqrt{3}", r"1-\sqrt{5}", r"1+\sqrt{5}") == [],
     "intención: las respuestas (0 < x < 1 + √3; 1 − √5 < x < −1 o 0 < x < 1 + √5) no son las del oficial ni las de las otras prácticas, "
     "y ninguna clave oficial contiene 1 + √3, 1 − √5 ni 1 + √5")


V.fin()
