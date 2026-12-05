"""Verificación de MEXT 2012 · Sección 1 · Pregunta 2 (B2012-1-2).

La cuenta con la sustitución t = 2^x, la Generalización (u = 4^x), la monotonía de
g(x) = (4^x − 1)/(4^x + 1), las tres prácticas y las remisiones (2018 · 1-(2), 2015 · 1-(3), 2014 · 3)
se comprueban aquí con SymPy; los renglones numéricos los comprueba la máquina sola.

Uso:  python contenido/oficiales/B2012-1-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, u, r, k = V.simbolos("x t u r k")
R = sp.S.Reals
r2 = sp.sqrt(2)


def cociente(base, z):
    return (base**z - base**(-z)) / (base**z + base**(-z))


def ig(a, b, puntos=(0.3, 0.7, 1.3, -0.8)):
    """a = b como identidad: por simplify o, si no basta, numéricamente en varios puntos."""
    d = sp.sympify(a) - sp.sympify(b)
    if sp.simplify(d) == 0:
        return True
    libres = list(d.free_symbols)
    return all(abs(complex(d.subs({s_: v for s_ in libres}).evalf())) < 1e-9 for v in puntos)


def unico(conjunto, valor):
    """El conjunto solución tiene un solo elemento y vale valor."""
    ls = list(conjunto)
    return len(ls) == 1 and ig(ls[0], valor)


def sols(expr, var):
    """Soluciones reales de expr = 0."""
    return sp.solveset(expr, var, R)


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(sp.simplify(cociente(2, sp.Rational(1, 2)) - sp.Rational(1, 3)) == 0,
     "x = 1/2 cumple la ecuación original (comprobación directa con SymPy)")
V.ok(sp.simplify(((t - 1 / t) / (t + 1 / t)) - (t**2 - 1) / (t**2 + 1)) == 0
     and sp.simplify(cociente(2, x).subs(2**x, t).subs(2**(-x), 1 / t) - ((t - 1 / t) / (t + 1 / t))) == 0,
     "t = 2^x, 2^(−x) = 1/t y (t − 1/t)/(t + 1/t) = (t² − 1)/(t² + 1)",
     en=[("solucion", "\\Ini{\\dfrac{2^x - 2^{-x}}{2^x + 2^{-x}}}{= \\dfrac{t - 1/t}{t + 1/t}}"),
         ("solucion", "multiplicar numerador y denominador por $t \\neq 0$")])
V.ok(sols((t**2 - 1) / (t**2 + 1) - sp.Rational(1, 3), t) == sp.FiniteSet(-r2, r2)
     and sp.expand(3 * (t**2 - 1) - (t**2 + 1)) == 2 * t**2 - 4,
     "(t² − 1)/(t² + 1) = 1/3 ⇔ 3(t² − 1) = t² + 1 ⇔ 2t² = 4: t = ±√2",
     en=[("solucion", "\\M{\\dfrac{t^2 - 1}{t^2 + 1} = \\dfrac{1}{3}}"), ("solucion", "\\M{3\\,(t^2 - 1) = t^2 + 1}"),
         ("solucion", "\\M{2t^2 = 4, \\quad t^2 = 2}")])
V.ok([s for s in sols(t**2 - 2, t) if s > 0] == [r2], "solo t = √2 es positivo",
     en=("solucion", "$t = \\sqrt{2}$, porque $t > 0$"))
sol_x = sols(2**x - r2, x)
V.ok(unico(sol_x, sp.Rational(1, 2)), "2^x = √2 = 2^(1/2) ⇒ x = 1/2 (única)",
     en=("solucion", "$2^x = \\sqrt{2} = 2^{1/2}$, de donde $x = \\dfrac{1}{2}$"))
V.confirmar("solucion", "x", list(sols(sp.Integer(2)**x - r2, x))[0])
V.confirmar("solucion", "t", [s for s in sols(t**2 - 2, t) if s > 0][0])
V.ok(sp.simplify(2**sp.Rational(-1, 2) - r2 / 2) == 0
     and sp.simplify((r2 - r2 / 2) / (r2 + r2 / 2) - (r2 / 2) / (3 * r2 / 2)) == 0
     and sp.simplify((r2 / 2) / (3 * r2 / 2)) == sp.Rational(1, 3),
     "comprobación con radicales: (√2 − √2/2)/(√2 + √2/2) = (√2/2)/(3√2/2) = 1/3",
     en=[("solucion", "\\Ini[Comprobación:]"), ("solucion", "$2^{1/2} = \\sqrt{2}$ y $2^{-1/2} = \\sqrt{2}/2$")])
V.clave([sp.Rational(1, 2)])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: u = 4^x
V.ok(sp.simplify(cociente(2, x) - (4**x - 1) / (4**x + 1)) == 0,
     "multiplicar por 2^x: el cociente es (4^x − 1)/(4^x + 1)",
     en=("solucion", "numerador y denominador por $2^x$; $u = 4^x$"))
V.ok(sp.expand(u - 1 - r * (u + 1) - (u * (1 - r) - (1 + r))) == 0
     and len(sp.solve(sp.Eq((u - 1) / (u + 1), r), u)) == 1
     and ig(sp.solve(sp.Eq((u - 1) / (u + 1), r), u)[0], (1 + r) / (1 - r)),
     "(u − 1)/(u + 1) = r ⇔ u − 1 = r(u + 1) ⇔ u(1 − r) = 1 + r ⇔ u = (1 + r)/(1 − r)",
     en=[("solucion", "\\M{\\dfrac{u - 1}{u + 1} = r}"),
         ("solucion", "\\M{u\\,(1 - r) = 1 + r, \\quad u = \\dfrac{1 + r}{1 - r}}")])
V.confirmar("solucion", "u", sp.simplify(((1 + r) / (1 - r)).subs(r, sp.Rational(1, 3))))
V.ok(sp.Rational(4, 3) / sp.Rational(2, 3) == 2 and sp.simplify(((1 + r) / (1 - r)).subs(r, sp.Rational(1, 3))) == 2,
     "con r = 1/3: u = (4/3)/(2/3) = 2", en=("solucion", "Con $r = 1/3$: $u = (4/3)/(2/3) = 2$"))
V.ok(sp.solveset((1 + r) / (1 - r) > 0, r, R) == sp.Interval.open(-1, 1),
     "u > 0 ⇔ (1 + r)/(1 − r) > 0 ⇔ −1 < r < 1",
     en=("solucion", "Hay solución si y solo si $-1 < r < 1$"))
V.ok(sp.simplify(sp.log((1 + r) / (1 - r), 2) / 2 - sp.log((1 + r) / (1 - r)) / (2 * sp.log(2))) == 0
     and sp.simplify(sp.Rational(1, 2) * sp.log(sp.Integer(2), 2) - sp.Rational(1, 2)) == 0
     and all(sp.simplify(4**(sp.log((1 + rv) / (1 - rv), 2) / 2) - (1 + rv) / (1 - rv)) == 0
             for rv in (sp.Rational(1, 3), sp.Rational(-3, 5), sp.Rational(7, 9))),
     "x = ½·log₂((1 + r)/(1 − r)) deshace 4^x = u (comprobado con r = 1/3, −3/5, 7/9)")
# el cociente tiene valor absoluto menor que 1 y r = 3/2 no da solución
V.ok(sols(cociente(2, x) - sp.Rational(3, 2), x) == sp.EmptySet
     and sp.simplify(((1 + r) / (1 - r)).subs(r, sp.Rational(3, 2))) == -5
     and all(abs(cociente(2, sp.Rational(z, 4))) < 1 for z in range(-40, 41)),
     "|cociente| < 1: con r = 3/2 la ecuación no tiene solución real y la cuenta formal da u = −5")

# 2.2 La matemática detrás
g = (4**x - 1) / (4**x + 1)
V.ok(sp.simplify(g - (1 - 2 / (4**x + 1))) == 0, "g(x) = 1 − 2/(4^x + 1)",
     en=("solucion", "\\M{g(x) = \\dfrac{4^x - 1}{4^x + 1} = 1 - \\dfrac{2}{4^x + 1}}"))
gp = sp.diff(g, x)
V.ok(sp.simplify(gp - 2 * 4**x * sp.log(4) / (4**x + 1)**2) == 0
     and sp.simplify(sp.diff(-2 * (4**x + 1)**-1, x) - gp) == 0
     and sp.simplify(sp.log(4) / 1 - 2 * sp.log(2)) == 0
     and all(gp.subs(x, sp.Rational(z, 2)) > 0 for z in range(-10, 11)),
     "g′(x) = 2·4^x·ln 4/(4^x + 1)² > 0",
     en=("solucion", "\\M{g'(x) = \\dfrac{2 \\cdot 4^x \\ln 4}{(4^x + 1)^2} > 0}"))
V.ok(sp.limit(g, x, -sp.oo) == -1 and sp.limit(g, x, sp.oo) == 1,
     "g(x) → −1 si x → −∞ y g(x) → 1 si x → +∞",
     en=("solucion", "$g(x) \\to -1$ si $x \\to -\\infty$ y $g(x) \\to 1$ si $x \\to +\\infty$"))
# El teorema de los valores intermedios no hace falta: la fórmula explícita
# x = ½·log₂((1 + r)/(1 − r)), obtenida por equivalencias, da existencia y unicidad. La
# monotonía y el recorrido de g sirven como lectura y como control rápido.
muestra_r = [sp.Rational(z, 100) for z in range(-99, 100, 7)] + [sp.Rational(-999, 1000), sp.Rational(999, 1000)]
V.ok(sp.solveset(gp <= 0, x, R) == sp.EmptySet
     and all(unico(sols(g - rv, x), sp.log((1 + rv) / (1 - rv), 2) / 2) for rv in muestra_r),
     "para cada r de (−1, 1) (muestra de 30 valores), g = r tiene una sola raíz, x = ½·log₂((1 + r)/(1 − r)); g′ > 0 en ℝ")
V.ok(g.subs(x, 0) == 0 and g.subs(x, 1) == sp.Rational(3, 5) and 0 < sp.Rational(1, 3) < sp.Rational(3, 5)
     and 0 < sp.Rational(1, 2) < 1 and g.subs(x, sp.Rational(1, 2)) == sp.Rational(1, 3),
     "control rápido: g(0) = 0 < 1/3 < 3/5 = g(1) y g creciente ⇒ 0 < x < 1 (en efecto, x = 1/2)",
     en=("solucion", "Control: $g(0) = 0 < 1/3 < 3/5 = g(1)$"))
V.ok(sp.solveset(sp.Abs(g) >= 1, x, R) == sp.EmptySet
     and sp.simplify((1 - 2 / (4**x + 1)) - g) == 0,
     "|g| < 1 (0 < 2/(4^x + 1) < 2): el recorrido de g es (−1, 1), como afirma la Generalización")
_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
_ap = _sol[_sol.index("\\Apartado{La matemática detrás}"):_sol.index("\\Apartado{Método directo")]
V.ok("valores intermedios" not in _ap and "obtenida por equivalencias" in _ap and "recorrido es $(-1, 1)$" in _ap,
     "la matemática detrás: existencia y unicidad salen de la fórmula explícita (sin el teorema de los valores intermedios)")
y_ = sp.symbols("y_", real=True)
V.ok(ig(((sp.exp(y_) - sp.exp(-y_)) / (sp.exp(y_) + sp.exp(-y_))).subs(y_, x * sp.log(2)), cociente(2, x))
     and ig(((sp.exp(y_) - sp.exp(-y_)) / (sp.exp(y_) + sp.exp(-y_))), sp.tanh(y_)),
     "con y = x ln 2, el cociente es tanh y")
V.ok(ig(sp.atanh(sp.Rational(1, 3)), sp.log(2) / 2) and ig(sp.tanh(sp.log(2) / 2), sp.Rational(1, 3)),
     "artanh(1/3) = ½ ln 2")

# 2.3 Método directo y método general
V.ok(sp.simplify((1 + sp.Rational(1, 3)) / (1 - sp.Rational(1, 3))) == 2 and 2**(2 * sp.Rational(1, 2)) == 2**1,
     "método directo: 4^x = (1 + 1/3)/(1 − 1/3) = 2 = 2^1, x = 1/2",
     en=[("solucion", "\\M{\\dfrac{4^x - 1}{4^x + 1} = \\dfrac{1}{3}}"),
         ("solucion", "\\M{4^x = \\dfrac{1 + 1/3}{1 - 1/3} = 2, \\quad 2x = 1, \\quad x = \\dfrac{1}{2}}")])
# Remisión a MEXT 2018 · Sección 1 · Pregunta 2: 2^(x+2) − 2^(−x) + 3 = 0 con la sustitución t = 2^x
r18 = {f["id"]: f for f in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}["B2018-1-2"]
e18 = 4 * t - 1 / t + 3
V.ok(sp.simplify(2**(x + 2) - 2**(-x) + 3 - e18.subs(t, 2**x)) == 0
     and sp.expand(4 * t**2 + 3 * t - 1 - (4 * t - 1) * (t + 1)) == 0
     and sorted(sols(4 * t**2 + 3 * t - 1, t)) == [-1, sp.Rational(1, 4)]
     and sols(2**(x + 2) - 2**(-x) + 3, x) == sp.FiniteSet(-2)
     and "2^{x+2} - 2^{-x} + 3 = 0" in r18["enunciado"] and r18["clave"].strip() == "-2",
     "cita: MEXT 2018 · 1-(2), con t = 2^x queda 4t − 1/t + 3 = 0 ⇔ (4t − 1)(t + 1) = 0, y t = −1 se descarta (clave −2)")

filas = {f_["id"]: f_ for f_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("2^{y} - 2^{-y}" in filas["B2015-1-3"]["enunciado"] and filas["B2015-1-3"]["clave"].strip() == "2",
     "cita: MEXT 2015 · 1-(3) trabaja con la pareja 2^y, 2^(−y)")
Xp = sp.Symbol("Xp", positive=True)
V.ok(r"8^x - 9 \cdot 4^x + 15 \cdot 2^x" in filas["B2014-3"]["enunciado"] and r"Let \(X\) denote \(2^x\)" in filas["B2014-3"]["enunciado"]
     and sp.expand(sp.simplify((8**x - 9 * 4**x + 15 * 2**x).subs(x, sp.log(Xp, 2)))) == Xp**3 - 9 * Xp**2 + 15 * Xp,
     "cita: MEXT 2014 · 3 sustituye X = 2^x en una función con 8^x y 4^x")

# =============================================================================================
# 3. Trampa
# =============================================================================================
c_mal = cociente(2, r2)
V.ok(abs(float(c_mal) - 0.7532) < 5e-4 and abs(float(c_mal) - 0.75) < 0.005 and c_mal != sp.Rational(1, 3),
     "Trampa: con x = √2 el cociente vale ≈ 0.75, no 1/3")
V.ok(float(2**r2) > 2 > float(r2) and sp.Integer(2)**1 == 2,
     "Trampa, comprobación: 2^√2 > 2^1 = 2 > √2")
V.ok(4**2 == 16 and 16 != 2 and unico(sols(4**x - 2, x), sp.Rational(1, 2)),
     "Trampa, vía directa: de 4^x = 2 no sale x = 2 (4² = 16 ≠ 2); la solución es x = 1/2")

# =============================================================================================
# 4. Prácticas y sus soluciones
# =============================================================================================
# Gemela: (2^x − 2^−x)/(2^x + 2^−x) = 7/9
rg = sp.Rational(7, 9)
ug = sp.solve(sp.Eq((u - 1) / (u + 1), rg), u)
V.ok(ug == [8] and sp.expand(9 * (u - 1) - 7 * (u + 1)) == 2 * u - 16,
     "gemela: (u − 1)/(u + 1) = 7/9 ⇔ 9(u − 1) = 7(u + 1) ⇔ 2u = 16, u = 8",
     en=[("respuestas", "\\M{9\\,(u - 1) = 7\\,(u + 1)}"), ("respuestas", "\\M{2u = 16, \\quad u = 8}"),
         ("respuestas", "\\M{\\dfrac{u - 1}{u + 1} = \\dfrac{7}{9}}")])
V.ok(sp.simplify(cociente(2, x) - (4**x - 1) / (4**x + 1)) == 0, "gemela: el cociente es (4^x − 1)/(4^x + 1)",
     en=("respuestas", "\\M{\\dfrac{2^x - 2^{-x}}{2^x + 2^{-x}} = \\dfrac{4^x - 1}{4^x + 1}}"))
xg = sols(cociente(2, x) - rg, x)
V.ok(xg == sp.FiniteSet(sp.Rational(3, 2)) and 4**sp.Rational(3, 2) == 8 and 2**3 == 8,
     "gemela: 4^x = 8 ⇔ 2^(2x) = 2^3 ⇔ x = 3/2 (única)", en=[("respuestas", "\\M{4^x = 8 \\iff 2^{2x} = 2^3}"),
                                                         ("respuestas", "$2x = 3$, de donde $x = \\dfrac{3}{2}$")])
V.confirmar("respuestas", "x", list(xg)[0])
V.confirmar("respuestas", "u", ug[0])
V.ok(2**sp.Rational(3, 2) == 2 * r2 and sp.simplify(2**sp.Rational(-3, 2) - r2 / 4) == 0
     and sp.simplify((2 * r2 - r2 / 4) / (2 * r2 + r2 / 4) - (7 * r2 / 4) / (9 * r2 / 4)) == 0
     and sp.simplify((7 * r2 / 4) / (9 * r2 / 4)) == rg,
     "gemela: comprobación con radicales: 2^(3/2) = 2√2, 2^(−3/2) = √2/4, cociente 7/9",
     en=[("respuestas", "\\Ini[Comprobación:]{\\dfrac{2^{3/2}"), ("respuestas", "\\Sig{= \\dfrac{7\\sqrt{2}/4}{9\\sqrt{2}/4} = \\dfrac{7}{9}}")])
V.ok(xg != sp.FiniteSet(sp.Rational(1, 2)), "gemela: la respuesta 3/2 no es la del oficial (1/2)")
V.ok(4**8 == 65536 and 4**8 != 8, "gemela, «Si se obtuvo x = 8»: 4^8 = 65536 ≠ 8")

# Variación: (3·2^x − 2^−x)/(2^x + 2^−x) = k
def cociente_v(z):
    return (3 * sp.Integer(2)**z - sp.Integer(2)**(-z)) / (sp.Integer(2)**z + sp.Integer(2)**(-z))


kv = sp.Integer(2)
V.ok(sp.simplify(cociente_v(x) - (3 * u - 1) / (u + 1)).subs(u, 4**x) == 0,
     "variación: el cociente es (3u − 1)/(u + 1) con u = 4^x",
     en=("respuestas", "\\M{\\dfrac{3 \\cdot 2^x - 2^{-x}}{2^x + 2^{-x}} = \\dfrac{3u - 1}{u + 1} = k}"))
V.ok(sp.expand((3 * u - 1) - k * (u + 1) - (u * (3 - k) - (k + 1))) == 0,
     "variación: 3u − 1 = k(u + 1) ⇔ u(3 − k) = k + 1", en=("respuestas", "\\M{u\\,(3 - k) = k + 1}"))
V.ok(sp.expand(u * (3 - 3) - 4) == -4 and sp.solve(sp.Eq(u * (3 - 3), 3 + 1), u) == [],
     "variación: con k = 3 queda u·0 = 4, sin solución",
     en=("respuestas", "Si $k = 3$ no hay solución"))
V.ok(len(sp.solve(sp.Eq(u * (3 - k), k + 1), u)) == 1 and ig(sp.solve(sp.Eq(u * (3 - k), k + 1), u)[0], (k + 1) / (3 - k)),
     "variación: si k ≠ 3, u = (k + 1)/(3 − k)", en=("respuestas", "Si $k \\neq 3$: "))
V.ok(sp.solveset((k + 1) / (3 - k) > 0, k, R) == sp.Interval.open(-1, 3)
     and all(sols(cociente_v(x) - kk, x) != sp.EmptySet for kk in map(sp.Rational, ("-9/10", "0", "1", "2", "29/10")))
     and all(sols(cociente_v(x) - kk, x) == sp.EmptySet for kk in map(sp.Rational, ("-3", "-1", "3", "7/2")))
     and all(sp.simplify(4**(sp.log((kk + 1) / (3 - kk), 2) / 2) - (kk + 1) / (3 - kk)) == 0
             for kk in map(sp.Rational, ("-9/10", "0", "1", "2", "29/10"))),
     "variación: hay solución ⇔ −1 < k < 3 (comprobado dentro y fuera del intervalo), x = ½·log₂((k + 1)/(3 − k))",
     en=[("respuestas", "$u > 0$ si y solo si $-1 < k < 3$"),
         ("respuestas", "\\M{x = \\dfrac{1}{2}\\log_2 \\dfrac{k + 1}{3 - k}}")])
uv = ((k + 1) / (3 - k)).subs(k, kv)
V.ok(uv == 3 and sp.Rational(2 + 1, 3 - 2) == 3,
     "variación: con k = 2, u = (2 + 1)/(3 − 2) = 3", en=("respuestas", "Con $k = 2$: "))
xv = sols(cociente_v(x) - kv, x)
V.ok(unico(xv, sp.log(3, 2) / 2) and sp.simplify(4**(sp.log(3, 2) / 2) - 3) == 0,
     "variación: 4^x = 3 ⇔ x = ½·log₂ 3 (única)",
     en=("respuestas", "\\M{4^x = 3 \\iff 2^{2x} = 3, \\quad x = \\dfrac{1}{2}\\log_2 3}"))
V.confirmar("respuestas", "x", list(xv)[0])
V.confirmar("respuestas", "u", uv)
r3 = sp.sqrt(3)
V.ok(sp.simplify(cociente_v(sp.log(3, 2) / 2) - kv) == 0
     and sp.simplify((3 * r3 - 1 / r3) / (r3 + 1 / r3) - (8 / r3) / (4 / r3)) == 0
     and sp.simplify((8 / r3) / (4 / r3)) == 2,
     "variación: comprobación con x = ½·log₂ 3: 2^x = √3 y (3√3 − 1/√3)/(√3 + 1/√3) = 2",
     en=("respuestas", "\\Ini[Comprobación:]{\\dfrac{3 \\cdot 2^{x} - 2^{-x}}{2^{x} + 2^{-x}}}"))
V.ok(sols(cociente_v(x) - 2, x) != sp.EmptySet and sp.Rational(1, 2) * sp.log(3, 2) not in (sp.Rational(1, 2), 1, -2),
     "variación, «Si se obtuvo −1 < k < 1»: con k = 2 > 1 sí hay solución; el recorrido es (−1, 3) y ½·log₂ 3 no es clave oficial")

# Transferencia: f(x) = (e^x − e^−x)/(e^x + e^−x)
f = (sp.exp(x) - sp.exp(-x)) / (sp.exp(x) + sp.exp(-x))
V.ok(sp.simplify(f - (sp.exp(2 * x) - 1) / (sp.exp(2 * x) + 1)) == 0,
     "transferencia: f(x) = (u − 1)/(u + 1) con u = e^(2x)",
     en=("respuestas", "\\Ini[(1)]{f(x)}{= \\dfrac{e^x - e^{-x}}{e^x + e^{-x}} = \\dfrac{u - 1}{u + 1}}"))
V.ok(sp.solve(sp.Eq((u - 1) / (u + 1), sp.Rational(3, 5)), u) == [4]
     and sp.expand(5 * (u - 1) - 3 * (u + 1)) == 2 * u - 8,
     "transferencia: (u − 1)/(u + 1) = 3/5 ⇔ 5(u − 1) = 3(u + 1) ⇔ 2u = 8, u = 4",
     en=[("respuestas", "\\M{\\dfrac{u - 1}{u + 1} = \\dfrac{3}{5}}"), ("respuestas", "\\M{5\\,(u - 1) = 3\\,(u + 1)}"),
         ("respuestas", "\\M{2u = 8, \\quad u = 4}")])
xt = sols(f - sp.Rational(3, 5), x)
V.ok(unico(xt, sp.log(2)) and ig(sp.log(4), 2 * sp.log(2)),
     "transferencia: e^(2x) = 4 ⇔ 2x = ln 4 = 2 ln 2, x = ln 2 (única)",
     en=[("respuestas", "\\M{e^{2x} = 4 \\iff 2x = \\ln 4 = 2\\ln 2}"), ("respuestas", "\\M{x = \\ln 2}")])
V.confirmar("respuestas", "x", list(xt)[0])
V.confirmar("respuestas", "u", sp.exp(2 * sp.log(2)))
V.ok(sp.simplify(f.subs(x, sp.log(2)) - sp.Rational(3, 5)) == 0
     and sp.simplify((2 - sp.Rational(1, 2)) / (2 + sp.Rational(1, 2))) == sp.Rational(3, 5),
     "transferencia: f(ln 2) = (2 − 1/2)/(2 + 1/2) = 3/5",
     en=("respuestas", "\\Ini[Comprobación:]{f(\\ln 2)}"))
f2 = sp.simplify(f.subs(x, 2 * x))
V.ok(ig(f2, (sp.exp(4 * x) - 1) / (sp.exp(4 * x) + 1))
     and ig(f2, ((u**2 - 1) / (u**2 + 1)).subs(u, sp.exp(2 * x)))
     and sp.simplify(f2.subs(x, sp.log(2)) - sp.Rational(15, 17)) == 0,
     "transferencia: f(2x) = (u² − 1)/(u² + 1) con u = e^(2x); para x = ln 2 vale 15/17",
     en=[("respuestas", "\\Ini[(2)]{f(2x)}"), ("respuestas", "\\Sig{= \\dfrac{16 - 1}{16 + 1} = \\dfrac{15}{17}}")])
V.ok(sp.simplify(2 * ((u - 1) / (u + 1)) / (1 + ((u - 1) / (u + 1))**2) - 2 * (u - 1) * (u + 1) / ((u + 1)**2 + (u - 1)**2)) == 0
     and sp.expand((u + 1)**2 + (u - 1)**2 - 2 * (u**2 + 1)) == 0
     and sp.simplify(2 * (u - 1) * (u + 1) / ((u + 1)**2 + (u - 1)**2) - (u**2 - 1) / (u**2 + 1)) == 0,
     "transferencia: con f = (u − 1)/(u + 1), 2f/(1 + f²) = 2(u − 1)(u + 1)/((u + 1)² + (u − 1)²) = (u² − 1)/(u² + 1)",
     en=("respuestas", r"Con $f(x) = \dfrac{u - 1}{u + 1}$:"))
V.ok(ig(f2, 2 * f / (1 + f**2)) and sp.Rational(6, 5) / sp.Rational(34, 25) == sp.Rational(15, 17)
     and 1 + sp.Rational(3, 5)**2 == sp.Rational(34, 25),
     "transferencia: f(2x) = 2f(x)/(1 + f(x)²) = (6/5)/(34/25) = 15/17",
     en=("respuestas", "\\Ini[Comprobación:]{f(2x)}"))
V.ok(sp.Rational(6, 5) > 1 and all(abs(f.subs(x, sp.Rational(z, 3))) < 1 for z in range(-30, 31)),
     "transferencia, «Si se obtuvo 6/5»: |f| < 1, el valor 6/5 es imposible")
V.ok(sp.log(2) != sp.Rational(1, 2) and sp.Rational(15, 17) not in (sp.Rational(1, 2), 1, -2)
     and sp.Rational(1, 2) * sp.log(3, 2) not in (sp.Rational(1, 2), 1, -2),
     "las respuestas de las prácticas (3/2, ½ log₂ 3, ln 2, 15/17) no son la del oficial (1/2)")

# =============================================================================================
# 5. Notación (§11): nada de \dfrac en la prosa
# =============================================================================================
# \dfrac solo vale dentro de una Cuenta, de una fórmula en display \[ … \] o en la voz en inglés del
# examen (EnunciadoOriginal, VozExamen); en la prosa (incluida Traduccion) separa los renglones.
def _sin_zonas_permitidas(tex):
    tex = re.sub(r"(?m)(?<!\\)%.*$", "", tex)
    for env in ("Cuenta", "EnunciadoOriginal", "VozExamen"):
        tex = re.sub(r"\\begin\{%s\}.*?\\end\{%s\}" % (env, env), "", tex, flags=re.S)
    return re.sub(r"\\\[.*?\\\]", "", tex, flags=re.S)


_dfrac_prosa = []
for _arch in sorted(Path(__file__).parent.glob("*.tex")):
    for _n, _lin in enumerate(_sin_zonas_permitidas(_arch.read_text(encoding="utf-8")).splitlines(), 1):
        if "\\dfrac" in _lin:
            _dfrac_prosa.append(f"{_arch.name}: {_lin.strip()[:70]}")
V.ok(not _dfrac_prosa,
     "§11: ningún \\dfrac en la prosa (fuera de Cuenta, display y voz del examen)"
     + ("" if not _dfrac_prosa else " — " + " | ".join(_dfrac_prosa)))

# =============================================================================================
# 6. Una sola fórmula para el cambio
# =============================================================================================
# «Multiplicar por 2^x» es ambiguo (¿todo el cociente?): en todos los archivos se dice «multiplicar
# numerador y denominador por …», con la misma expresión que en la Solución (a^x, 2^x, e^x o e^{2x}).
_amb = []
for _arch in sorted(Path(__file__).parent.glob("*.tex")):
    _txt = re.sub(r"(?m)(?<!\\)%.*$", "", _arch.read_text(encoding="utf-8"))
    for _m in re.finditer(r"(?i)multiplic\w*\s+(?!numerador)[^.;}]{0,40}?\bpor\s+\$(?:2\^x|e\^x|e\^\{2x\}|a\^x)\$", _txt):
        _amb.append(f"{_arch.name}: {_m.group(0)}")
_resp = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
V.ok(not _amb and _resp.count("numerador y denominador por $2^x$") >= 3 and _resp.count("numerador y denominador por $e^x$") >= 2
     and "numerador y denominador por $e^{2x}$" in _resp,
     "multiplicar por una potencia, siempre «numerador y denominador»: gemela, variación y transferencia, como la Solución"
     + ("" if not _amb else " — ambiguas: " + " | ".join(_amb)))

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
# --- Combinada: h(x) = 4^x + 4^(−x) − m(2^x + 2^(−x)), m = 3 y m = 5 (ALG.SIM + ALG.AMGM + EXP.ECEXP) ---
S = sp.Rational
mm, ss, rr = V.simbolos("mm ss rr")
pts_x = [S(n_, 7) for n_ in range(-30, 31)]


def cero(expr, var=None, pts=None):
    """expr = 0 como identidad: por simplify o numéricamente (30 cifras) en 61 puntos."""
    var = x if var is None else var
    return sp.simplify(expr) == 0 or all(abs(sp.N(expr.subs(var, p_), 30)) < 1e-20 for p_ in (pts or pts_x))


tt = sp.Symbol("tt", real=True)
ap = sp.Symbol("ap", positive=True)
h_m = lambda mv, xv: 4**xv + 4**(-xv) - mv * (2**xv + 2**(-xv))  # noqa: E731
g_m = lambda mv, tv: tv**2 - 2 - mv * tv  # noqa: E731
malla = [sp.Rational(n_, 8) for n_ in range(-80, 81)]
V.ok(cero((2**x + 2**(-x))**2 - (4**x + 2 + 4**(-x))) and cero(4**x + 4**(-x) - ((2**x + 2**(-x))**2 - 2)),
     "combinada: (2^x + 2^(−x))² = 4^x + 2 + 4^(−x), de donde 4^x + 4^(−x) = t² − 2",
     en=("respuestas:combinada", "Sea $t = 2^x + 2^{-x}$"))
V.ok(all(cero(h_m(mv, x) - g_m(mv, 2**x + 2**(-x))) for mv in (3, 5, -2, S(1, 3))),
     "combinada: h(x) = t² − 2 − m t con t = 2^x + 2^(−x) (identidad en x y m)",
     en=("respuestas:combinada", r"\M{h = t^2 - 2 - mt}"))
V.ok(cero((2**x + 2**(-x) - 2) - (2**(x / 2) - 2**(-x / 2))**2) and all(2**xv + 2**(-xv) >= 2 for xv in malla)
     and [xv for xv in malla if 2**xv + 2**(-xv) == 2] == [0],
     "combinada: t − 2 = (2^(x/2) − 2^(−x/2))² ≥ 0, es decir, t ≥ 2 con igualdad solo en x = 0 (malla de 161 valores)",
     en=("respuestas:combinada", r"t = 2^x + 2^{-x} \ge 2\sqrt"))
V.ok(sp.solveset(sp.Eq(2**(x / 2), 2**(-x / 2)), x, R) == sp.FiniteSet(0) and (2**0 + 2**0) == 2,
     "combinada: 2^x = 2^(−x) solo si x = 0 (y entonces t = 2)",
     en=("respuestas:combinada", "La igualdad $t = 2$"))
V.ok(sp.expand((tt**2 - 3 * tt - 2) - ((tt - S(3, 2))**2 - S(17, 4))) == 0,
     "combinada (1): t² − 3t − 2 = (t − 3/2)² − 17/4",
     en=("respuestas:combinada", r"t^2 - 3t - 2 = \left(t - \dfrac{3}{2}\right)^2"))
V.ok(S(3, 2) < 2 and all(sp.diff(g_m(3, tt), tt).subs(tt, tv) > 0 for tv in (2, S(5, 2), 4, 10)) and sp.diff(g_m(3, tt), tt).subs(tt, 2) == 1,
     "combinada (1): el vértice t = 3/2 es menor que 2 y g'(t) = 2t − 3 > 0 para t ≥ 2: g crece",
     en=("respuestas:combinada", "no cumple $t \\ge 2$"))
mins3 = min(h_m(3, xv) for xv in malla)
V.ok(g_m(3, 2) == -4 and mins3 == -4 and [xv for xv in malla if h_m(3, xv) == -4] == [0]
     and all(g_m(3, tv) >= -4 for tv in [2 + S(n_, 8) for n_ in range(0, 200)]),
     "combinada (1): el mínimo de g en t ≥ 2 es g(2) = 4 − 6 − 2 = −4 y h(x) ≥ −4 en la malla, con h = −4 solo en x = 0",
     en=("respuestas:combinada", "Mínimo en $t = 2$"))
V.ok(h_m(3, 0) == 1 + 1 - 3 * (1 + 1) == -4,
     "combinada (1): comprobación h(0) = 1 + 1 − 3(1 + 1) = −4",
     en=("respuestas:combinada", "Comprobación: $h(0)"))
V.ok(sp.expand((tt**2 - 5 * tt - 2) - ((tt - S(5, 2))**2 - S(33, 4))) == 0,
     "combinada (2): t² − 5t − 2 = (t − 5/2)² − 33/4",
     en=("respuestas:combinada", r"t^2 - 5t - 2 = \left(t - \dfrac{5}{2}\right)^2"))
V.ok(S(5, 2) >= 2 and g_m(5, S(5, 2)) == -S(33, 4) and all(g_m(5, tv) >= -S(33, 4) for tv in [2 + S(n_, 8) for n_ in range(0, 200)]),
     "combinada (2): el vértice t = 5/2 ≥ 2 y g(5/2) = −33/4 es el menor valor de g en t ≥ 2",
     en=("respuestas:combinada", "El vértice $t = 5/2$"))
V.ok(sp.expand(2 * u * (u + 1 / u - S(5, 2)) - (2 * u**2 - 5 * u + 2)) == 0 and sorted(sp.solve(2 * u**2 - 5 * u + 2, u)) == [S(1, 2), 2]
     and 25 - 16 == 9 and (5 + 3) / 4 == 2 and (5 - 3) / 4 == 0.5,
     "combinada (2): u + 1/u = 5/2 ⇔ 2u² − 5u + 2 = 0 (D = 9), u = 2 o 1/2",
     en=("respuestas:combinada", "$2^x + 2^{-x} = \\dfrac{5}{2}$"))
xs_min5 = [xv for xv in malla if h_m(5, xv) == -S(33, 4)]
V.ok(xs_min5 == [-1, 1] and min(h_m(5, xv) for xv in malla) == -S(33, 4) and sp.Integer(2)**1 == 2 and sp.Integer(2)**(-1) == S(1, 2)
     and len(xs_min5) == 2,
     "combinada (2): h(x) ≥ −33/4 en la malla, con igualdad solo en x = −1 y x = 1 (dos valores)",
     en=("respuestas:combinada", "$x = 1$ o $x = -1$"))
V.ok(h_m(5, sp.Integer(1)) == S(17, 4) - 5 * S(5, 2) == -S(33, 4) and cero(h_m(5, x) - h_m(5, -x))
     and h_m(5, sp.Integer(-1)) == h_m(5, sp.Integer(1)),
     "combinada (2): h(1) = 4 + 1/4 − 5(2 + 1/2) = −33/4 y h(−x) = h(x)",
     en=("respuestas:combinada", "Comprobación: $h(1)"))
V.ok(g_m(3, S(3, 2)) == -S(17, 4) and all(2**xv + 2**(-xv) != S(3, 2) for xv in malla) and min(h_m(3, xv) for xv in malla) > -S(17, 4),
     "combinada, «Si se obtuvo −17/4»: es g(3/2), pero t = 3/2 no se alcanza (t ≥ 2) y h(x) ≥ −4 > −17/4")

# --- Inversa: base a de f(x) = (a^x − a^(−x))/(a^x + a^(−x)) a partir de f(1) ---
V.ok(sp.simplify(cociente(ap, 1) - (ap**2 - 1) / (ap**2 + 1)) == 0,
     "inversa: f(1) = (a − 1/a)/(a + 1/a) = (a² − 1)/(a² + 1) (a > 0)",
     en=("respuestas:inversa", r"\M{f(1) = \dfrac{a - a^{-1}}{a + a^{-1}}"))
V.ok(sp.simplify(((ap**2 - 1) / (ap**2 + 1) - S(4, 5)) - (ap**2 - 9) / (5 * (ap**2 + 1))) == 0 and sp.expand(5 * (ap**2 - 1) - 4 * (ap**2 + 1) - (ap**2 - 9)) == 0,
     "inversa (1): (a² − 1)/(a² + 1) − 4/5 = (a² − 9)/(5(a² + 1)), es decir, equivale a 5(a² − 1) = 4(a² + 1) (a² + 1 > 0)",
     en=("respuestas:inversa", r"(1) \M{\dfrac{a^2 - 1}{a^2 + 1} = \dfrac{4}{5}"))
V.ok(sp.solve(sp.Eq(ap**2, 9), ap) == [3] and sorted(sp.solve(sp.Symbol("w", real=True)**2 - 9)) == [-3, 3],
     "inversa (1): a² = 9 ⇔ a = ±3; con a > 0, a = 3",
     en=("respuestas:inversa", "$a^2 = 9$, de donde $a = 3$"))
V.ok((3 - S(1, 3)) / (3 + S(1, 3)) == S(8, 3) / S(10, 3) == S(4, 5) and cociente(sp.Integer(3), 1) == S(4, 5),
     "inversa (1): comprobación f(1) = (3 − 1/3)/(3 + 1/3) = (8/3)/(10/3) = 4/5",
     en=("respuestas:inversa", "Comprobación: $f(1) = \\dfrac{3 - 1/3}"))
V.ok(sp.simplify(cociente(ap, 1) - (ap**2 - 1) / (ap**2 + 1)) == 0 and ap**2 > 0,
     "inversa (2): con s = a² > 0, r = f(1) = (s − 1)/(s + 1); s ≠ 1 porque a ≠ 1",
     en=("respuestas:inversa", "(2) Con $r = f(1)$"))
sol_s = sp.solve(sp.Eq(rr * (ss + 1), ss - 1), ss)
V.ok(len(sol_s) == 1 and sp.simplify(sol_s[0] - (1 + rr) / (1 - rr)) == 0 and sp.simplify((ss - 1) / (ss + 1) - 1 + 2 / (ss + 1)) == 0,
     "inversa (2): r(s + 1) = s − 1 ⇔ s = (1 + r)/(1 − r); r ≠ 1 porque (s − 1)/(s + 1) − 1 = −2/(s + 1) < 0",
     en=("respuestas:inversa", r"r(s + 1) = s - 1 \iff"))
V.ok(sp.solveset((1 + rr) / (1 - rr) > 0, rr, R) == sp.Interval.open(-1, 1),
     "inversa (2): (1 + r)/(1 − r) > 0 ⇔ −1 < r < 1",
     en=("respuestas:inversa", r"$s > 0 \iff -1 < r < 1$"))
V.ok(sp.solve(sp.Eq((1 + rr) / (1 - rr), 1), rr) == [0],
     "inversa (2): (1 + r)/(1 − r) = 1 ⇔ r = 0",
     en=("respuestas:inversa", r"$s \neq 1 \iff r \neq 0$"))
g_a = (ap**2 - 1) / (ap**2 + 1)
r_vals = [S(-9, 10), S(-4, 5), S(-1, 3), S(1, 100), S(1, 2), S(4, 5), S(24, 25)]
V.ok(all(sp.sqrt((1 + rv) / (1 - rv)) > 0 and g_a.subs(ap, sp.sqrt((1 + rv) / (1 - rv))) == rv for rv in r_vals)
     and sp.diff(g_a, ap).simplify() == 4 * ap / (ap**2 + 1)**2 and all(sp.diff(g_a, ap).subs(ap, av) > 0 for av in (S(1, 10), S(1, 2), 2, 30)),
     "inversa (2): para cada r de siete muestras en (−1, 0) ∪ (0, 1), a = √((1 + r)/(1 − r)) da f(1) = r; f(1) es estrictamente creciente en a (derivada 4a/(a² + 1)² > 0): una sola base",
     en=("respuestas:inversa", "Cada $r \\in"))
V.ok(sp.Rational(1, 9) == (1 - S(4, 5)) / (1 + S(4, 5)) == S(1, 5) / S(9, 5) and sp.sqrt(S(1, 9)) == S(1, 3) and g_a.subs(ap, S(1, 3)) == -S(4, 5)
     and sp.simplify(g_a.subs(ap, 1 / ap) + g_a) == 0 and all(g_a.subs(ap, av) > 0 for av in (2, 3, 10)) and all(g_a.subs(ap, av) < 0 for av in (S(1, 2), S(1, 3), S(1, 10))),
     "inversa (2): a > 1 da f(1) > 0 y a < 1 da f(1) < 0; f(1) con 1/a es −f(1); r = −4/5 da s = 1/9 y a = 1/3",
     en=("respuestas:inversa", "Si $r > 0$"))
V.ok(sorted(sp.solve(sp.Symbol("w", real=True)**2 - 9)) == [-3, 3] and cociente(sp.Integer(-3), 1) == S(4, 5) and sp.Integer(-3) < 0,
     "inversa, «Si se obtuvo a = ±3»: a² = 9 también admite a = −3, que no es una base válida (a > 0)")
V.ok(3 != 1 and S(4, 5) != 1, "inversa: a = 3 no coincide con la clave del oficial (x = 1/2)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene pocas respuestas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada (1)": {"-4", "1"},
    "combinada (2)": {"-33/4", "2"},
    "inversa (1)": {"3"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    # la contención solo tiene sentido con pocas respuestas (un conjunto largo contiene por azar cualquier clave corta)
    _contenidas = [i for i, cl in _claves.items() if len(_resp) <= 4 and len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
