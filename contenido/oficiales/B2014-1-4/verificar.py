"""Verificación de MEXT 2014 · Sección 1 · Pregunta 4 (B2014-1-4).

Uso:  python contenido/oficiales/B2014-1-4/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")

from comun import leer_csv  # noqa: E402
r_csv = {r_["id"]: r_ for r_ in leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
enun = lambda i_: r_csv[i_]["enunciado"]
# valores de la clave de los tres oficiales del sub-tema (LOG.INEC): ninguna práctica puede dar uno de ellos
oficiales_subtema = {sp.nsimplify(v_.strip()) for i_ in ("B2015-1-4", "B2014-1-4", "B2008-1-3")
                     for v_ in r_csv[i_]["clave"].split("|")}

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# Dominio: x > 0 y x - 2 > 0 => x > 2
# 4 log_16 8 = 3 = log_2 8; log_2(x(x - 2)) < log_2 8 <=> x^2 - 2x - 8 < 0 y x > 2 => 2 < x < 4
dom_of = sp.Interval.open(2, sp.oo)
quad_of = sp.solve_univariate_inequality(x * (x - 2) < 8, x, relational=False)
sol_of = dom_of.intersect(quad_of)
V.ok(quad_of == sp.Interval.open(-2, 4) and sol_of == sp.Interval.open(2, 4),
     "solución: x > 2 intersecado con -2 < x < 4 da 2 < x < 4",
     en=[("solucion", "Dominio original: $x > 0$ y $x - 2 > 0$"),
         ("solucion", "\\log_2 x + \\log_2(x - 2) = \\log_2\\bigl(x(x - 2)\\bigr) < \\log_2 8"),
         ("solucion", "\\iff x(x - 2) < 8"),
         ("solucion", "\\iff x^2 - 2x - 8 < 0 \\iff (x - 4)(x + 2) < 0"),
         ("solucion", "\\iff -2 < x < 4"),
         ("solucion", "Intersección con el dominio $x > 2$: \\M{2 < x < 4}")])
V.ok(sp.simplify(4 * sp.log(8, 16) - 3) == 0
     and sp.simplify(sp.log(3, 2) + sp.log(1, 2)) < 3
     and sp.log(4, 2) + sp.log(2, 2) == 3,
     "comprobación con x = 3 ∈ (2, 4): log_2 3 + log_2 1 < 3; en x = 4 hay igualdad (2 + 1 = 3)",
     en=("solucion", "Comprobación con $x = 3 \\in (2, 4)$"))

V.clave([sp.Integer(2), sp.Integer(4)])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
a, b, c = sp.symbols("a b c", positive=True)
V.ok(sp.expand((x**2 - a * x - b**c).subs(x, a)) == -b**c,
     "generalización: P(a) = a^2 - a^2 - b^c = -b^c < 0",
     en=("solucion", "En $x = a$, el polinomio $P(x) = x^2 - ax - b^c$"))
roots_gen = sp.solve(x**2 - a * x - b**c, x)
V.ok(len(roots_gen) == 2 and sp.simplify(roots_gen[0] + roots_gen[1] - a) == 0,
     "generalización: raíces x_± = (a ± sqrt(a^2 + 4 b^c)) / 2 con x_- < 0 < a < x_+",
     en=[("solucion", "Sus raíces son $x_{\\pm}"),
         ("solucion", "La intersección de $(x_-, x_+)$ con $x > a$")])

# Método directo: extremo izquierdo = frontera del dominio; derecho = raíz positiva de x(x - 2) = 8
raices = sp.solve(x * (x - 2) - 8, x)
V.ok(sorted(raices) == [-2, 4] and [r_ for r_ in raices if r_ > 0] == [4],
     "método directo: la raíz positiva de x(x - 2) = 8 es x = 4 y la solución es 2 < x < 4")

# Completar el cuadrado: x^2 - 2x = (x - 1)^2 - 1
V.ok(sp.expand((x - 1)**2 - 1 - (x**2 - 2 * x)) == 0
     and sp.solve_univariate_inequality((x - 1)**2 < 9, x, relational=False) == sp.Interval.open(-2, 4),
     "completar el cuadrado: x^2 - 2x < 8 ⇔ (x - 1)^2 < 9 ⇔ -3 < x - 1 < 3 (es decir, -2 < x < 4)",
     en=[("solucion", r"x^2 - 2x < 8 \iff (x - 1)^2 < 9")])

# Base 0 < b < 1 y desigualdad no estricta (comparación general, muestreo numérico independiente de la inecuación original)
import math  # noqa: E402


def cumple(b_, a_, c_, op, x_):
    v_ = math.log(x_, b_) + math.log(x_ - a_, b_)
    return {"<": v_ < c_, "<=": v_ <= c_, ">=": v_ >= c_}[op]


def contraste(b_, a_, c_, op, esperado):
    """esperado(x, x_+): afirmación del libro; se compara con la inecuación original en una malla fina del dominio"""
    xp_ = (a_ + math.sqrt(a_**2 + 4 * b_**c_)) / 2
    malla = [a_ + 0.0005 + 0.0137 * k_ for k_ in range(1, 900)]
    return all(abs(x_ - xp_) < 1e-6 or cumple(b_, a_, c_, op, x_) == esperado(x_, xp_) for x_ in malla)


mayor1 = all(contraste(b_, a_, c_, "<", lambda x_, xp: x_ < xp)         # b > 1, «<»: a < x < x_+
             and contraste(b_, a_, c_, "<=", lambda x_, xp: x_ <= xp)    # b > 1, «≤»: a < x ≤ x_+
             for b_ in (2, 3, 2.5) for a_ in (1, 2, 5) for c_ in (1, 3, 4))
menor1 = all(contraste(b_, a_, c_, "<", lambda x_, xp: x_ > xp)         # 0 < b < 1, «<»: x > x_+
             and contraste(b_, a_, c_, ">=", lambda x_, xp: x_ <= xp)   # 0 < b < 1, «≥»: a < x ≤ x_+
             for b_ in (0.5, 1 / 3, 0.4) for a_ in (1, 2, 5) for c_ in (-3, -2, 1, 3))
V.ok(mayor1 and menor1 and math.isclose(math.log(4, 2) + math.log(2, 2), 3),
     "comparación general: b > 1 da a < x < x_+ («<») y a < x ≤ x_+ («≤»); 0 < b < 1 da x > x_+ («<») y a < x ≤ x_+ («≥»); el dominio nunca se cierra")

# Remisiones: cada oficial citado tiene la estructura que se le atribuye en el texto
clave_b2008 = [sp.nsimplify(v_.strip()) for v_ in r_csv["B2008-1-3"]["clave"].split("|")]
m_b2008 = re.search(r"\\log_2\((.*?)\) \\le (\d+)", enun("B2008-1-3"))
arg_b2008 = sp.sympify(m_b2008.group(1), locals={"x": x}) if m_b2008 else None            # argumento del único logaritmo
V.ok(m_b2008 is not None and enun("B2008-1-3").count("\\log") == 1                       # un solo logaritmo, de base fija 2
     and sp.Poly(arg_b2008, x).degree() == 1 and "^" not in enun("B2008-1-3")             # argumento lineal: ninguna cuadrática
     and clave_b2008 == [sp.solve(x + 1, x)[0], sp.solve(x + 1 - 2**3, x)[0]]            # -1: frontera del dominio (abierta); 7: de x + 1 = 2^3 (cerrada por ≤)
     and r"\log_{3} 6 - \log_{9} x" in enun("B2016-1-1")                                    # bases 3 y 9 (unificación de bases)
     and r"\sqrt{2 - 2a} = a" in enun("B2017-1-3"),                                         # radical con restricción previa
     "citas: B2008-1-3 (sin cuadrática; -1 frontera del dominio, 7 cerrado por ≤), B2016-1-1 (bases 3 y 9) y B2017-1-3 (restricción previa)")

# Trampa: en x = -1 la forma agrupada parece cumplirse, la original no existe
V.ok(sp.log((-1) * (-1 - 2), 2) == sp.log(3, 2) and sp.log(3, 2) < 3 and (-1 - 2) < 0
     and sp.log(-1, 2).is_real is not True,
     "Trampa: en x = -1 la forma agrupada da log_2 3 < 3, pero log_2(-1) no existe en R; la unión (-2, 0) ∪ (2, 4) no cabe en el formato")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
assert oficiales_subtema == {512, 2, 4, -1, 7}, oficiales_subtema

# Gemela: log_3 x + log_3(x - 8) < 3 log_27 9 => 8 < x < 9
rhs_gem = sp.simplify(3 * sp.log(9, 27))
dom_gem = sp.Interval.open(8, sp.oo)
quad_gem = sp.solve_univariate_inequality(x * (x - 8) < 9, x, relational=False)
sol_gem = dom_gem.intersect(quad_gem)
V.ok(rhs_gem == 2 and quad_gem == sp.Interval.open(-1, 9) and sol_gem == sp.Interval.open(8, 9)
     and {sp.Integer(8), sp.Integer(9)}.isdisjoint(oficiales_subtema),
     "gemela: 8 < x < 9 (extremos distintos de oficiales del sub-tema)",
     en=[("respuestas", "Dominio original: $x > 0$ y $x - 8 > 0$"),
         ("respuestas", "\\log_3\\bigl(x(x - 8)\\bigr) < \\log_3 9 \\iff x(x - 8) < 9"),
         ("respuestas", "x^2 - 8x - 9 < 0 \\iff (x - 9)(x + 1) < 0"),
         ("respuestas", "\\iff -1 < x < 9"),
         ("respuestas", "Intersección con $x > 8$: \\M{8 < x < 9}"),
         ("respuestas", "Comprobación con $x = \\frac{17}{2}")])

# Variación: log_{1/2}(x - 1) + log_{1/2}(x - 5) >= -2 log_4 32 => 5 < x <= 9
rhs_var = sp.simplify(-2 * sp.log(32, 4))
dom_var = sp.Interval.open(5, sp.oo)
quad_var = sp.solve_univariate_inequality((x - 1) * (x - 5) <= 32, x, relational=False)
sol_var = dom_var.intersect(quad_var)
V.ok(rhs_var == -5 and quad_var == sp.Interval(-3, 9) and sol_var == sp.Interval.Lopen(5, 9)
     and {sp.Integer(5), sp.Integer(9)}.isdisjoint(oficiales_subtema),
     "variación: 5 < x <= 9 (extremos distintos de oficiales)",
     en=[("respuestas", "Dominio original: $x - 1 > 0$ y $x - 5 > 0$"),
         ("respuestas", "\\log_{1/2}\\bigl((x - 1)(x - 5)\\bigr) \\ge \\log_{1/2} 32"),
         ("respuestas", "\\iff (x - 1)(x - 5) \\le 32"),
         ("respuestas", "x^2 - 6x + 5 \\le 32 \\iff x^2 - 6x - 27 \\le 0"),
         ("respuestas", "(x - 9)(x + 3) \\le 0 \\iff -3 \\le x \\le 9"),
         ("respuestas", "Intersección con $x > 5$: \\M{5 < x \\le 9}")])
V.ok(sp.simplify(sp.log(8, sp.Rational(1, 2)) + sp.log(4, sp.Rational(1, 2))) == -5
     and (13 - 1) * (13 - 5) == 96 > 32,
     "variación: comprobación x = 9 y «Si se obtuvo x >= 9» (x = 13 falla)",
     en=("respuestas", "Comprobación en $x = 9$"))

# Transferencia: h(x) = 1 / sqrt(3 - log_3(x + 3) - log_3(x - 3)) => 3 < x < 6
dom_tr = sp.Interval.open(3, sp.oo)
quad_tr = sp.solve_univariate_inequality((x + 3) * (x - 3) < 27, x, relational=False)
sol_tr = dom_tr.intersect(quad_tr)
V.ok(quad_tr == sp.Interval.open(-6, 6) and sol_tr == sp.Interval.open(3, 6)
     and {sp.Integer(3), sp.Integer(6)}.isdisjoint(oficiales_subtema),
     "transferencia: 3 < x < 6 (extremos distintos de oficiales)",
     en=[("respuestas", "Dominio de los logaritmos: $x + 3 > 0$ y $x - 3 > 0$"),
         ("respuestas", "Radicando en el denominador"),
         ("respuestas", "\\log_3\\bigl((x + 3)(x - 3)\\bigr) < 3 = \\log_3 27"),
         ("respuestas", "x^2 - 9 < 27 \\iff x^2 < 36 \\iff -6 < x < 6"),
         ("respuestas", "Intersección con $x > 3$: \\M{3 < x < 6}")])
V.ok(sp.simplify(sp.log(7, 3) + sp.log(1, 3)) < 3,
     "transferencia: comprobación en x = 4 ∈ (3, 6)",
     en=("respuestas", "Comprobación con $x = 4 \\in (3, 6)$"))

# =============================================================================================
# 4. Prácticas adicionales (d combinada, e inversa, f números con intención)
# =============================================================================================
import math  # noqa: E402
from sympy.calculus.util import continuous_domain  # noqa: E402

R = sp.S.Reals
oficiales_todos = {i_: tuple(v_.strip() for v_ in r_["clave"].split("|")) for i_, r_ in r_csv.items()}

# La gemela conserva la propiedad del oficial: x(x − c) = N con discriminante cuadrado perfecto (raíces enteras) y una raíz fuera del dominio
for _etq, _c, _n in (("oficial", 2, 8), ("gemela", 8, 9)):
    _disc = _c**2 + 4 * _n
    V.ok(sp.sqrt(_disc).is_integer and sorted(sp.solve(x * (x - _c) - _n, x)) == [(_c - sp.sqrt(_disc)) / 2, (_c + sp.sqrt(_disc)) / 2]
         and all(r_.is_integer for r_ in sp.solve(x * (x - _c) - _n, x)) and min(sp.solve(x * (x - _c) - _n, x)) < _c,
         f"{_etq}: x(x − {_c}) = {_n} tiene discriminante {_c}² + 4·{_n} = {_disc} (cuadrado perfecto), raíces enteras y una de ellas fuera del dominio x > {_c}")

# --- Combinada (d): f(x) = log_3 x + log_3(12 − x): dominio, máximo (vértice) y f(x) ≥ 3
fd = sp.log(x, 3) + sp.log(12 - x, 3)
V.ok(sp.Intersection(continuous_domain(sp.log(x, 3), x, R), continuous_domain(sp.log(12 - x, 3), x, R)) == sp.Interval.open(0, 12),
     "combinada (1): el dominio de f es 0 < x < 12",
     en=("respuestas:combinada", "(1) Dominio: $x > 0$ y $12 - x > 0$"))
xp = sp.Symbol("xp", positive=True)
V.ok(all(sp.simplify(sp.log(v_, 3) + sp.log(12 - v_, 3) - sp.log(v_ * (12 - v_), 3)) == 0 for v_ in (sp.Rational(1, 2), 3, 6, sp.Rational(23, 2)))
     and sp.simplify(sp.expand_log(sp.log(xp * (12 - xp), 3), force=True) - (sp.log(xp, 3) + sp.log(12 - xp, 3))) == 0,
     "combinada (2): f(x) = log_3(x(12 − x)) (suma de logaritmos)",
     en=("respuestas:combinada", r"(2) En $0 < x < 12$"))
V.ok(sp.expand(-(x - 6)**2 + 36 - x * (12 - x)) == 0 and sp.solve(sp.diff(x * (12 - x), x), x) == [6] and sp.diff(x * (12 - x), x, 2) < 0,
     "combinada (2): x(12 − x) = −(x − 6)² + 36, con vértice en x = 6 (derivada nula y segunda derivada negativa)",
     en=("respuestas:combinada", r"x(12 - x) = -(x - 6)^2 + 36"))
V.ok(all(v_ * (12 - v_) <= 36 for v_ in [sp.Rational(k_, 4) for k_ in range(1, 48)]) and 0 < 6 < 12
     and all(sp.N(fd.subs(x, v_)) <= sp.N(fd.subs(x, 6)) + 1e-12 for v_ in [sp.Rational(k_, 4) for k_ in range(1, 48)])
     and sp.N(fd.subs(x, 6)) > sp.N(fd.subs(x, 5)),
     "combinada (2): x(12 − x) ≤ 36 en la malla 1/4, …, 47/4 y f(x) ≤ f(6) (el máximo está en el vértice, que pertenece al dominio)",
     en=[("respuestas:combinada", "El vértice $(6, 36)$ es el máximo de la parábola"),
         ("respuestas:combinada", r"$\log_3$ es estrictamente creciente ($3 > 1$): $f(x) \le \log_3 36$")])
V.ok(sp.simplify(sp.log(36, 3) - 2 * sp.log(6, 3)) == 0 and sp.simplify(sp.log(6, 3) - 1 - sp.log(2, 3)) == 0
     and sp.simplify(sp.log(36, 3) - (2 + 2 * sp.log(2, 3))) == 0 and sp.simplify(fd.subs(x, 6) - sp.log(36, 3)) == 0
     and abs(float(sp.N(sp.log(36, 3))) - 3.2619) < 1e-3,
     "combinada (2): f(6) = log_3 36 = 2 log_3 6 = 2 + 2 log_3 2 ≈ 3.26",
     en=("respuestas:combinada", r"f(6) = \log_3 36 = 2\log_3 6 = 2 + 2\log_3 2"))
V.ok(sp.simplify(sp.log(27, 3) - 3) == 0 and sp.solve_univariate_inequality(x * (12 - x) >= 27, x, relational=False) == sp.Interval(3, 9),
     "combinada (3): f(x) ≥ 3 = log_3 27 ⇔ x(12 − x) ≥ 27",
     en=("respuestas:combinada", r"f(x) \ge 3 = \log_3 27 \iff x(12 - x) \ge 27"))
V.ok(sp.expand((x - 3) * (x - 9) - (x**2 - 12 * x + 27)) == 0 and sp.expand(x * (12 - x) - 27 + (x**2 - 12 * x + 27)) == 0
     and sp.solve_univariate_inequality(x**2 - 12 * x + 27 <= 0, x, relational=False) == sp.Interval(3, 9),
     "combinada (3): x(12 − x) ≥ 27 ⇔ x² − 12x + 27 ≤ 0 ⇔ (x − 3)(x − 9) ≤ 0",
     en=("respuestas:combinada", r"\iff x^2 - 12x + 27 \le 0 \iff (x - 3)(x - 9) \le 0"))
_malla_f = [sp.Rational(k_, 8) for k_ in range(1, 96)]
V.ok(sp.Interval(3, 9).is_subset(sp.Interval.open(0, 12)) and all((sp.N(fd.subs(x, v_), 30) >= 3 - 1e-25) == (3 <= v_ <= 9) for v_ in _malla_f),
     "combinada (3): f(x) ≥ 3 se cumple exactamente en 3 ≤ x ≤ 9 (contraste numérico sobre la malla 1/8, …, 95/8, con la función original)",
     en=("respuestas:combinada", r"\iff 3 \le x \le 9"))
V.ok(sp.simplify(sp.log(3, 3) + sp.log(9, 3) - 3) == 0 and sp.simplify(sp.log(9, 3) + sp.log(3, 3) - 3) == 0 and sp.N(sp.log(36, 3)) > 3,
     "combinada: f(3) = 3, f(9) = 3 y f(6) > 3",
     en=("respuestas:combinada", "Comprobación: $f(3) = \\log_3 3"))
V.ok(sp.N(fd.subs(x, 6)) >= 3 and not (6 <= 3 or 6 >= 9) and sp.N(fd.subs(x, 1)) < 3 and 1 <= 3,
     "combinada, «Si se obtuvo x ≤ 3 o x ≥ 9»: x = 6 cumple f(x) ≥ 3 y está fuera de esas semirrectas; x = 1 está en ellas y no cumple")

# --- Inversa (e): log_2 x + log_2(x − 2) < 4 log_16 b ⇒ 2 < x < 1 + √(b + 1); b = 48 para el extremo 8
bq = sp.Symbol("bq", positive=True)
V.ok(sp.Intersection(continuous_domain(sp.log(x, 2), x, R), continuous_domain(sp.log(x - 2, 2), x, R)) == sp.Interval.open(2, sp.oo),
     "inversa: el dominio de log_2 x + log_2(x − 2) es x > 2",
     en=("respuestas:inversa", "(1) Dominio: $x > 0$ y $x - 2 > 0$"))
V.ok(sp.simplify(4 * sp.log(bq, 16) - sp.log(bq, 2)) == 0 and sp.simplify(4 * sp.log(bq, 16) - 4 * sp.log(bq, 2) / 4) == 0,
     "inversa: 4 log_16 b = log_2 b para b > 0",
     en=("respuestas:inversa", r"4\log_{16} b = 4\log_{2^4} b"))
V.ok(all(sp.solve_univariate_inequality(x * (x - 2) < bv, x, relational=False) == sp.Interval.open(1 - sp.sqrt(bv + 1), 1 + sp.sqrt(bv + 1))
         for bv in (sp.Integer(1), sp.Integer(8), sp.Integer(48), sp.Rational(1, 2)))
     and sp.expand((x - 1)**2 - (bq + 1) - (x * (x - 2) - bq)) == 0,
     "inversa: x(x − 2) < b ⇔ (x − 1)² < b + 1 ⇔ 1 − √(b + 1) < x < 1 + √(b + 1) (b = 1/2, 1, 8, 48)",
     en=[("respuestas:inversa", r"\log_2\bigl(x(x - 2)\bigr) < \log_2 b \iff x(x - 2) < b"),
         ("respuestas:inversa", r"x(x - 2) < b \iff (x - 1)^2 < b + 1"),
         ("respuestas:inversa", r"\iff 1 - \sqrt{b + 1} < x < 1 + \sqrt{b + 1}")])
V.ok(all(sp.sqrt(bv + 1) > 1 and 1 - sp.sqrt(bv + 1) < 0 < 2 for bv in (sp.Rational(1, 100), 1, 8, 48, 1000))
     and sp.Interval.open(1 - sp.sqrt(48 + 1), 1 + sp.sqrt(48 + 1)).intersect(sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 8),
     "inversa: con b > 0, 1 − √(b + 1) < 0 < 2 y el dominio deja 2 < x < 1 + √(b + 1)",
     en=("respuestas:inversa", r"Con $b > 0$: $\sqrt{b + 1} > 1$"))
V.ok(sp.solve(sp.Eq(1 + sp.sqrt(bq + 1), 8), bq) == [48] and sp.solve(sp.Eq(sp.sqrt(bq + 1), 7), bq) == [48],
     "inversa (1): 1 + √(b + 1) = 8 ⇔ b = 48",
     en=("respuestas:inversa", r"1 + \sqrt{b + 1} = 8 \iff \sqrt{b + 1} = 7 \iff b = 48"))
V.ok(sp.solve_univariate_inequality(x * (x - 2) < 48, x, relational=False) == sp.Interval.open(-6, 8) and sp.expand((x - 8) * (x + 6) - (x**2 - 2 * x - 48)) == 0
     and sp.Interval.open(-6, 8).intersect(sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 8)
     and sp.simplify(sp.log(48, 2) - 4 * sp.log(48, 16)) == 0,
     "inversa (1): con b = 48, x(x − 2) < 48 ⇔ (x − 8)(x + 6) < 0 ⇔ −6 < x < 8, y con x > 2 queda 2 < x < 8",
     en=[("respuestas:inversa", "Comprobación con $b = 48$"), ("respuestas:inversa", r"con $x > 2$ queda $2 < x < 8$")])
V.ok(sp.solve_univariate_inequality(1 + sp.sqrt(bq + 1) > 2, bq, relational=False) == sp.Interval.open(0, sp.oo)
     and all(1 + sp.sqrt(bv + 1) > 2 for bv in (sp.Rational(1, 1000), 1, 48, 10**6)),
     "inversa (2): 1 + √(b + 1) > 2 ⇔ b > 0",
     en=("respuestas:inversa", r"1 + \sqrt{b + 1} > 2 \iff \sqrt{b + 1} > 1 \iff b > 0"))
def _cumple_b(xv, bv):
    return math.log2(xv) + math.log2(xv - 2) < 4 * math.log(bv, 16)


_mallab = [2 + 0.0211 * k_ for k_ in range(1, 600)]
V.ok(all(_cumple_b(xv, bv) == (xv < 1 + math.sqrt(bv + 1)) for bv in (0.5, 3, 15, 48, 100) for xv in _mallab if abs(xv - (1 + math.sqrt(bv + 1))) > 1e-9)
     and sp.simplify(sp.diff(1 + sp.sqrt(bq + 1), bq)).is_positive is True,
     "inversa: la inecuación original (con 4 log_16 b) da 2 < x < 1 + √(b + 1) en una malla de 599 puntos para b = 1/2, 3, 15, 48, 100; el extremo es estrictamente creciente en b, luego b = 48 es único")
V.ok(sp.simplify(1 + sp.sqrt(8 + 1)) == 4 and 4 != 8,
     "inversa, «Si se obtuvo b = 8»: con b = 8 el extremo derecho es 1 + √9 = 4, no 8")

# --- Intención (f): N + 1 cuadrado perfecto ⇒ cuadrática con raíces enteras y extremo derecho entero
def _sol_N(Nv):
    return sp.Interval.open(2, 1 + sp.sqrt(Nv + 1))


_sols_f = {Nv: sp.solve_univariate_inequality(x * (x - 2) < Nv, x, relational=False).intersect(sp.Interval.open(2, sp.oo)) for Nv in (3, 10, 15, 24)}
V.ok(_sols_f[3] == sp.Interval.open(2, 3) and _sols_f[15] == sp.Interval.open(2, 5) and _sols_f[24] == sp.Interval.open(2, 6)
     and _sols_f[10] == sp.Interval.open(2, 1 + sp.sqrt(11)) and all(_sols_f[Nv] == _sol_N(Nv) for Nv in _sols_f),
     "intención (1)–(2): las soluciones para N = 3, 15, 24 y 10 son (2, 3), (2, 5), (2, 6) y (2, 1 + √11)",
     en=[("respuestas:intencion", r"\log_2 x + \log_2(x - 2) < \log_2 N \iff x(x - 2) < N"),
         ("respuestas:intencion", r"x(x - 2) < N \iff x^2 - 2x - N < 0"),
         ("respuestas:intencion", "Con $x > 2$: $2 < x < 3$")])
V.ok(sp.Intersection(continuous_domain(sp.log(x, 2), x, R), continuous_domain(sp.log(x - 2, 2), x, R)) == sp.Interval.open(2, sp.oo),
     "intención: el dominio de log_2 x + log_2(x − 2) es x > 2",
     en=("respuestas:intencion", "Dominio: $x > 0$ y $x - 2 > 0$"))
# La inecuación original (con logaritmos) en una malla fina coincide con la solución, para los cuatro N
def _cumple(xv, Nv):
    return math.log2(xv) + math.log2(xv - 2) < math.log2(Nv)


_mallaf = [2 + 0.0173 * k_ for k_ in range(1, 400)]
V.ok(all(_cumple(xv, Nv) == (xv < float(1 + math.sqrt(Nv + 1))) for Nv in (3, 10, 15, 24) for xv in _mallaf if abs(xv - (1 + math.sqrt(Nv + 1))) > 1e-9),
     "intención: la inecuación logarítmica original coincide con 2 < x < 1 + √(N + 1) en una malla de 399 puntos, para N = 3, 10, 15, 24")
fact = {Nv: sp.factor(x**2 - 2 * x - Nv) for Nv in (3, 15, 24, 10)}
V.ok(fact[3] == (x - 3) * (x + 1) and fact[15] == (x - 5) * (x + 3) and fact[24] == (x - 6) * (x + 4)
     and sorted(sp.solve(x**2 - 2 * x - 3, x)) == [-1, 3] and sorted(sp.solve(x**2 - 2 * x - 15, x)) == [-3, 5] and sorted(sp.solve(x**2 - 2 * x - 24, x)) == [-4, 6]
     and all(sp.sqrt(Nv + 1).is_integer for Nv in (3, 15, 24)) and (3 + 1, 15 + 1, 24 + 1) == (2**2, 4**2, 5**2),
     "intención (1): x² − 2x − 3, x² − 2x − 15 y x² − 2x − 24 factorizan con enteros y N + 1 = 2², 4², 5²",
     en=[("respuestas:intencion", r"x^2 - 2x - 3 = (x - 3)(x + 1) < 0 \iff -1 < x < 3"),
         ("respuestas:intencion", r"x^2 - 2x - 15 = (x - 5)(x + 3) < 0 \iff -3 < x < 5"),
         ("respuestas:intencion", r"x^2 - 2x - 24 = (x - 6)(x + 4) < 0 \iff -4 < x < 6")])
V.ok(sp.Interval.open(-1, 3).intersect(sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 3)
     and sp.Interval.open(-3, 5).intersect(sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 5)
     and sp.Interval.open(-4, 6).intersect(sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 6)
     and sp.Interval.Lopen(-1, 2) == sp.Complement(sp.Interval.open(-1, 3), sp.Interval.open(2, sp.oo)),
     "intención (1): las intersecciones con x > 2 son (2, 3), (2, 5) y (2, 6); el dominio recorta (−1, 2]",
     en=[("respuestas:intencion", "el dominio recorta el tramo $(-1, 2]$"),
         ("respuestas:intencion", "con $x > 2$: $2 < x < 5$"),
         ("respuestas:intencion", "con $x > 2$: $2 < x < 6$")])
V.ok(fact[10] == x**2 - 2 * x - 10 and not any(sp.Integer(p_) + sp.Integer(q_) == 2 and p_ * q_ == -10 for p_ in range(-10, 11) for q_ in range(-10, 11))
     and sp.sqrt(11).is_integer is False and sp.Integer(11) != sp.Integer(3)**2
     and sorted(sp.solve(x**2 - 2 * x - 10, x), key=float) == [1 - sp.sqrt(11), 1 + sp.sqrt(11)],
     "intención (2): x² − 2x − 10 no factoriza con enteros (ningún par de suma 2 y producto −10), N + 1 = 11 no es cuadrado y las raíces son 1 ± √11",
     en=[("respuestas:intencion", r"(2) $N = 10$: \M{x^2 - 2x - 10 < 0}"),
         ("respuestas:intencion", "No hay dos enteros de suma $2$ y producto $-10$")])
V.ok(sp.solve_univariate_inequality((x - 1)**2 < 11, x, relational=False) == sp.Interval.open(1 - sp.sqrt(11), 1 + sp.sqrt(11))
     and sp.expand((x - 1)**2 - 11 - (x**2 - 2 * x - 10)) == 0
     and 1 - sp.sqrt(11) < 0 and abs(float(1 + sp.sqrt(11)) - 4.3166) < 1e-3,
     "intención (2): x² − 2x − 10 < 0 ⇔ (x − 1)² < 11 ⇔ 1 − √11 < x < 1 + √11 ≈ 4.32, y con x > 2 queda 2 < x < 1 + √11",
     en=[("respuestas:intencion", r"x^2 - 2x - 10 < 0 \iff (x - 1)^2 < 11"),
         ("respuestas:intencion", r"\iff 1 - \sqrt{11} < x < 1 + \sqrt{11}"),
         ("respuestas:intencion", r"Con $x > 2$: \M{2 < x < 1 + \sqrt{11}}")])
Ns = sp.Symbol("Ns", positive=True)
V.ok(all(sp.solve_univariate_inequality(x * (x - 2) < Nv, x, relational=False) == sp.Interval.open(1 - sp.sqrt(Nv + 1), 1 + sp.sqrt(Nv + 1)) for Nv in (1, 3, 8, 10, 99))
     and sp.expand((x - 1)**2 - (Ns + 1) - (x**2 - 2 * x - Ns)) == 0,
     "intención (3): x² − 2x − N < 0 ⇔ (x − 1)² < N + 1 ⇔ 1 − √(N + 1) < x < 1 + √(N + 1)")
V.ok(all(1 - sp.sqrt(Nv + 1) < 0 < 2 < 1 + sp.sqrt(Nv + 1) for Nv in range(1, 101))
     and all(sp.simplify(4 * sp.log(Nv, 16) - sp.log(Nv, 2)) == 0 for Nv in (3, 8, 48, 99))
     and all(sp.solve_univariate_inequality(x * (x - 2) < sp.simplify(2**(4 * sp.log(Nv, 16))), x, relational=False).intersect(sp.Interval.open(2, sp.oo))
             == sp.Interval.open(2, 1 + sp.sqrt(Nv + 1)) for Nv in (3, 10, 48)),
     "intención (3): 4 log_16 N = log_2 N (es la inversa con b = N) y la solución es 2 < x < 1 + √(N + 1); para N = 1, …, 100, 1 − √(N + 1) < 0 < 2 < 1 + √(N + 1)",
     en=("respuestas:intencion", r"(3) Con $b = N$, el inciso (2) de la práctica inversa da la solución"))
_enteros =[Nv for Nv in range(1, 101) if (1 + sp.sqrt(Nv + 1)).is_integer]
_cuad = [Nv for Nv in range(1, 101) if sp.integer_nthroot(Nv + 1, 2)[1]]
_fact_enteros = [Nv for Nv in range(1, 101) if all(r_.is_integer for r_ in sp.solve(x**2 - 2 * x - Nv, x))]
V.ok(_enteros == _cuad == _fact_enteros == [3, 8, 15, 24, 35, 48, 63, 80, 99] and len(_enteros) == 9
     and [m_**2 - 1 for m_ in range(2, 11)] == _enteros and 10**2 <= 101 < 11**2,
     "intención (3): para 1 ≤ N ≤ 100, el extremo derecho es entero ⇔ N + 1 es cuadrado perfecto ⇔ la cuadrática tiene raíces enteras: 9 valores, N = m² − 1 con m = 2, …, 10",
     en=[("respuestas:intencion", "es entero si y solo si $\\sqrt{N + 1}$ es entero"),
         ("respuestas:intencion", "$N + 1 = m^2$ con $m \\ge 2$"),
         ("respuestas:intencion", "Para $N \\le 100$: $m^2 \\le 101$"),
         ("respuestas:intencion", "Son $9$ valores")])
ms = sp.Symbol("ms", positive=True)
V.ok(sp.expand((x - 1)**2 - ms**2 - (x - 1 - ms) * (x - 1 + ms)) == 0 and sp.expand((x - 1)**2 - ms**2 - (x**2 - 2 * x - (ms**2 - 1))) == 0
     and (3**2 - 1, 1 + 3) == (8, 4),
     "intención (3): x² − 2x − N = (x − 1)² − m² = (x − 1 − m)(x − 1 + m) con N = m² − 1, y (m = 3, N = 8) da el extremo 4 del problema",
     en=("respuestas:intencion", r"El extremo derecho es $1 + m$ y la cuadrática se factoriza"))
V.ok(sp.sqrt(0 + 1) == 1 and 1**2 - 1 == 0 and 0 not in _enteros and len(_enteros) + 1 == 10,
     "intención, «Si se obtuvo 10 valores»: m = 1 daría N = 0, fuera del rango 1 ≤ N ≤ 100")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas, ni es una de ellas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk_) for tk_ in cl_) for i_, cl_ in oficiales_todos.items()}
_nuevas = {
    "combinada": {"0<x<12", r"\log_{3}36", "6", "3<x<9"},
    "inversa": {"48", r"2<x<1+\sqrt{b+1}"},
    "intención": {"2<x<3", "2<x<5", "2<x<6", r"2<x<1+\sqrt{11}", "9"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i_ for i_, cl_ in _claves.items() if set(cl_) == _resp]
    _contenidas = [i_ for i_, cl_ in _claves.items() if len(cl_) > 1 and set(cl_) <= _resp]
    _sueltas = [i_ for i_, cl_ in _claves.items() if len(_resp) == 1 and len(cl_) == 1 and cl_[0] in _resp]
    V.ok(not _iguales and not _contenidas and not _sueltas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas (y la respuesta única, si la hay, no es la clave de ningún oficial)")

V.fin()
