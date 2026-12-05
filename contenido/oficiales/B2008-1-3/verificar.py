"""Verificación de MEXT 2008 · Sección 1 · Pregunta 3 (B2008-1-3).

Uso:  python contenido/oficiales/B2008-1-3/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")

from comun import leer_csv  # noqa: E402
r_csv = {r_["id"]: r_ for r_ in leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# valores de la clave de los tres oficiales del sub-tema (LOG.INEC): ninguna práctica puede dar uno de ellos
oficiales_subtema = {sp.nsimplify(v_.strip()) for i_ in ("B2015-1-4", "B2014-1-4", "B2008-1-3")
                     for v_ in r_csv[i_]["clave"].split("|")}

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
dom_of = sp.Interval.open(-1, sp.oo)
ineq_of = sp.solve_univariate_inequality(x + 1 <= 8, x, relational=False)
sol_of = dom_of.intersect(ineq_of)
V.ok(sol_of == sp.Interval.Lopen(-1, 7) and sp.log(8, 2) == 3,
     "solución: x > -1 intersecado con x <= 7 da -1 < x <= 7",
     en=[("solucion", "Dominio: $x + 1 > 0$"),
         ("solucion", "En $x > -1$: \\M{\\log_2(x + 1) \\le 3 = \\log_2 8}"),
         ("solucion", "\\iff x + 1 \\le 8 \\iff x \\le 7"),
         ("solucion", "Intersección con el dominio $x > -1$: \\M{-1 < x \\le 7}")])
V.ok(sp.log(7 + 1, 2) == 3 and sp.log(0 + 1, 2) == 0,
     "comprobación: en x = 7 da 3 <= 3; en x = 0 da 0 <= 3",
     en=("solucion", "Comprobación: en $x = 7$"))

V.clave([sp.Integer(-1), sp.Integer(7)])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
# Los cuatro casos: cuándo el dominio u > 0 añade una cota, con varias bases y valores de c
def conj(base, c_, signo):
    ineq = sp.log(x, base) <= c_ if signo == "<=" else sp.log(x, base) >= c_
    return sp.solve_univariate_inequality(ineq, x, relational=False)


casos_ok = True
for base in (sp.Integer(2), sp.Integer(3), sp.Rational(5, 2)):  # b > 1
    for c_ in (sp.Integer(-2), sp.Integer(0), sp.Integer(3)):
        casos_ok &= conj(base, c_, "<=") == sp.Interval.Lopen(0, base**c_)      # 0 < u <= b^c (dominio activo)
        casos_ok &= conj(base, c_, ">=") == sp.Interval(base**c_, sp.oo)        # u >= b^c (dominio ya cumplido)
for base in (sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 5)):  # 0 < b < 1
    for c_ in (sp.Integer(-2), sp.Integer(0), sp.Integer(3)):
        casos_ok &= conj(base, c_, "<=") == sp.Interval(base**c_, sp.oo)        # u >= b^c (dominio ya cumplido)
        casos_ok &= conj(base, c_, ">=") == sp.Interval.Lopen(0, base**c_)      # 0 < u <= b^c (dominio activo)
V.ok(casos_ok,
     "cuatro casos: b > 1 con ≤ y 0 < b < 1 con ≥ dan 0 < u ≤ b^c; los otros dos dan u ≥ b^c (bases 2, 3, 5/2, 1/2, 1/3, 2/5; c = -2, 0, 3)",
     en=[("solucion", r"$b > 1$ y $\log_b u \le c$"),
         ("solucion", r"$b > 1$ y $\log_b u \ge c$"),
         ("solucion", r"$0 < b < 1$ y $\log_b u \le c$"),
         ("solucion", r"$0 < b < 1$ y $\log_b u \ge c$")])

# Generalización: argumento decreciente 1 - 2x (a < 0): log_2(1 - 2x) <= 3 <=> -7/2 <= x < 1/2
V.ok(sp.solve_univariate_inequality(sp.log(1 - 2 * x, 2) <= 3, x, relational=False) == sp.Interval.Ropen(-sp.Rational(7, 2), sp.Rational(1, 2))
     and sp.solve_univariate_inequality(1 - 2 * x <= 8, x, relational=False) == sp.Interval(-sp.Rational(7, 2), sp.oo)
     and sp.solve_univariate_inequality(1 - 2 * x > 0, x, relational=False) == sp.Interval.open(-sp.oo, sp.Rational(1, 2)),
     "generalización: log_2(1 - 2x) <= 3 ⇔ 0 < 1 - 2x <= 8 ⇔ -7/2 <= x < 1/2 (el extremo abierto pasa a la derecha)",
     en=[("solucion", r"\log_2(1 - 2x) \le 3 \iff 0 < 1 - 2x \le 8"),
         ("solucion", r"\iff -\dfrac{7}{2} \le x < \dfrac{1}{2}")])

# Método directo: 0 < x + 1 <= 2^3 => -1 < x <= 7
V.ok(sp.Interval.open(-1, sp.oo).intersect(sp.solve_univariate_inequality(x + 1 <= 2**3, x, relational=False)) == sp.Interval.Lopen(-1, 7)
     and sp.solve(x + 1, x) == [-1] and sp.solve(x + 1 - 2**3, x) == [7],
     "método directo: 0 < x + 1 ≤ 2^3 resta 1 en los tres miembros y da -1 < x ≤ 7")

# Trampa: 0 en la primera casilla pierde soluciones; sin dominio entra x = -3
V.ok(sp.log(sp.Rational(1, 2), 2) == -1 and -1 <= 3
     and -sp.Rational(1, 2) > -1 and not (-sp.Rational(1, 2) > 0)      # x = -1/2 es solución pero no cumple x > 0
     and (-3 + 1) < 0 and -3 <= 7,                                     # x = -3 cumple x <= 7 pero su argumento es negativo
     "Trampa: x = -1/2 cumple la inecuación (log_2(1/2) = -1 ≤ 3) y queda fuera de 0 < x ≤ 7; x = -3 cumple x ≤ 7 pero x + 1 < 0")
# Trampa, variante «8 en la segunda casilla por no restar 1»: x = 8 no cumple la inecuación (log_2 9 > 3), y 8 es el valor de x + 1
V.ok(float(sp.N(sp.log(8 + 1, 2))) > 3 and sp.Interval.Lopen(-1, 7).contains(8) == sp.false and sp.solve(x + 1 - 2**3, x) == [7],
     "Trampa: x = 8 da log_2 9 > 3 (no cumple); la cota 8 es el valor de x + 1, no el de x")

# Remisiones: la frontera del dominio y el dominio ya incluido en los otros dos oficiales del sub-tema
V.ok(r_csv["B2014-1-4"]["clave"].split("|")[0].strip() == "2"                      # B2014-1-4: casilla izquierda = 2 = frontera de x > 2
     and r"\log_2 x + \log_2 (x - 2)" in r_csv["B2014-1-4"]["enunciado"]          # dominio x > 0 y x - 2 > 0
     and r_csv["B2015-1-4"]["clave"].strip() == "512"                              # B2015-1-4: 512 sale de log_2 x > 9, sin cota extra del dominio
     and sp.Interval.open(512, sp.oo).is_subset(sp.Interval.open(0, sp.oo))        # la solución x > 512 ya está dentro del dominio x > 0
     and sp.solve_univariate_inequality(sp.log(x, 2) > 9, x, relational=False) == sp.Interval.open(512, sp.oo)
     and r_csv["B2015-1-4"]["enunciado"].count(r"\log") == 5,
     "citas: B2014-1-4 (extremo izquierdo 2 = frontera del dominio x > 2) y B2015-1-4 (la respuesta 512 sale de la desigualdad despejada y ya está dentro del dominio)")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
assert oficiales_subtema == {512, 2, 4, -1, 7}, oficiales_subtema

# Gemela: log_3(x + 4) <= 2 => -4 < x <= 5
dom_gem = sp.Interval.open(-4, sp.oo)
ineq_gem = sp.solve_univariate_inequality(x + 4 <= 9, x, relational=False)
sol_gem = dom_gem.intersect(ineq_gem)
V.ok(sol_gem == sp.Interval.Lopen(-4, 5)
     and {sp.Integer(-4), sp.Integer(5)}.isdisjoint(oficiales_subtema),
     "gemela: -4 < x <= 5 (extremos distintos de oficiales)",
     en=[("respuestas", "Dominio: $x + 4 > 0$"),
         ("respuestas", "En $x > -4$: \\M{\\log_3(x + 4) \\le 2 = \\log_3 9 \\iff x + 4 \\le 9}"),
         ("respuestas", "\\iff x \\le 5"),
         ("respuestas", "Intersección con el dominio: \\M{-4 < x \\le 5}"),
         ("respuestas", "Comprobación: en $x = 5$")])

# Variación: log_{1/3}(6 - x) >= -2 => -3 <= x < 6
dom_var = sp.Interval.open(-sp.oo, 6)
ineq_var = sp.solve_univariate_inequality(6 - x <= 9, x, relational=False)
sol_var = dom_var.intersect(ineq_var)
V.ok(sol_var == sp.Interval.Ropen(-3, 6)
     and sp.simplify(sp.log(9, sp.Rational(1, 3))) == -2
     and {sp.Integer(-3), sp.Integer(6)}.isdisjoint(oficiales_subtema),
     "variación: -3 <= x < 6 (extremos distintos de oficiales)",
     en=[("respuestas", "Dominio: $6 - x > 0 \\iff x < 6$"),
         ("respuestas", "En $x < 6$: \\M{\\log_{1/3}(6 - x) \\ge -2 = \\log_{1/3} 9}"),
         ("respuestas", "\\iff 6 - x \\le 9"),
         ("respuestas", "\\iff -x \\le 3 \\iff x \\ge -3"),
         ("respuestas", "Intersección con $x < 6$: \\M{-3 \\le x < 6}")])
V.ok(sp.simplify(sp.log(9, sp.Rational(1, 3))) == -2
     and sp.simplify(sp.log(27, sp.Rational(1, 3))) == -3 < -2,
     "variación: en x = -3 da -2 >= -2; «Si se obtuvo x <= -3» en x = -21 da -3 < -2",
     en=("respuestas", "Comprobación: en $x = -3$"))

# Transferencia: f(x) = sqrt(2 - log_5(2x - 3)) => 3/2 < x <= 14
dom_tr = sp.Interval.open(sp.Rational(3, 2), sp.oo)
ineq_tr = sp.solve_univariate_inequality(2 * x - 3 <= 25, x, relational=False)
sol_tr = dom_tr.intersect(ineq_tr)
V.ok(sol_tr == sp.Interval.Lopen(sp.Rational(3, 2), 14)
     and {sp.Rational(3, 2), sp.Integer(14)}.isdisjoint(oficiales_subtema),
     "transferencia: 3/2 < x <= 14 (extremos distintos de oficiales)",
     en=[("respuestas", "Dominio del logaritmo: $2x - 3 > 0 \\iff x > \\dfrac{3}{2}$"),
         ("respuestas", "En $x > \\frac{3}{2}$:"),
         ("respuestas", "\\iff 2x - 3 \\le 5^2 = 25 \\iff 2x \\le 28 \\iff x \\le 14"),
         ("respuestas", "Intersección con el dominio: \\M{\\dfrac{3}{2} < x \\le 14}"),
         ("respuestas", "Comprobación: en $x = 14$")])

# «Si se obtuvo»: gemela, 0 en la primera casilla; variación, olvidar el dominio
V.ok(sp.log(2, 3) < 2 and -2 > -4 and not (-2 > 0),                    # x = -2 es solución de log_3(x + 4) <= 2 pero no cumple x > 0
     "gemela, «Si se obtuvo 0»: x = -2 cumple log_3(x + 4) ≤ 2 (log_3 2 < 2) y queda fuera de 0 < x ≤ 5")
V.ok(sp.solve_univariate_inequality(6 - x <= 9, x, relational=False) == sp.Interval(-3, sp.oo)
     and 7 >= -3 and (6 - 7) < 0,                                         # x = 7 cumple x >= -3, pero 6 - x = -1 < 0
     "variación, «Si se obtuvo x ≥ -3»: se invirtió bien (6 - x ≤ 9), pero x = 7 da log_{1/3}(-1), que no existe")

# =============================================================================================
# 4. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
import math  # noqa: E402
from sympy.calculus.util import continuous_domain, function_range  # noqa: E402

R = sp.S.Reals
oficiales_todos = {i_: tuple(v_.strip() for v_ in r_["clave"].split("|")) for i_, r_ in r_csv.items()}

# La gemela conserva la propiedad del oficial: base mayor que 1 y extremo derecho entero, potencia exacta de la base menos el desplazamiento
V.ok(3 > 1 and 3**2 == 9 and sol_gem == sp.Interval.Lopen(-4, 5) and sp.Integer(5) == 3**2 - 4 and sp.Integer(7) == 2**3 - 1,
     "gemela conserva la propiedad: base 3 > 1 y extremo derecho entero, 5 = 3² − 4 (como 7 = 2³ − 1 en el oficial)")

# --- Combinada (d): f(x) = 1 / (8 − log_3(x + 2)) en [1, 25]
fd = 1 / (8 - sp.log(x + 2, 3))
intervalo = sp.Interval(1, 25)
V.ok(sp.Interval(1 + 2, 25 + 2) == sp.Interval(3, 27),
     "combinada: 1 ≤ x ≤ 25 ⇔ 3 ≤ x + 2 ≤ 27",
     en=("respuestas:combinada", r"De $1 \le x \le 25$ se obtiene $3 \le x + 2 \le 27$"))
V.ok(sp.simplify(sp.log(3, 3) - 1) == 0 and sp.simplify(sp.log(27, 3) - 3) == 0
     and sp.solve_univariate_inequality(sp.log(x + 2, 3) >= 1, x, relational=False) == sp.Interval(1, sp.oo)
     and sp.solve_univariate_inequality(sp.log(x + 2, 3) <= 3, x, relational=False).intersect(sp.Interval.open(-2, sp.oo)) == sp.Interval.Lopen(-2, 25),
     "combinada: log_3 3 = 1 y log_3 27 = 3; 1 ≤ log_3(x + 2) ≤ 3 ⇔ 1 ≤ x ≤ 25",
     en=[("respuestas:combinada", r"\log_3 3 \le \log_3(x + 2) \le \log_3 27"),
         ("respuestas:combinada", r"\iff 1 \le \log_3(x + 2) \le 3")])
V.ok(all((1 <= v_ <= 3) == (-3 <= -v_ <= -1) == (5 <= 8 - v_ <= 7) for v_ in (sp.Rational(1, 2), 1, sp.Rational(3, 2), 2, 3, sp.Rational(7, 2)))
     and 8 - 1 == 7 and 8 - 3 == 5,
     "combinada: 1 ≤ L ≤ 3 ⇔ −3 ≤ −L ≤ −1 ⇔ 5 ≤ 8 − L ≤ 7",
     en=[("respuestas:combinada", r"-3 \le -\log_3(x + 2) \le -1"),
         ("respuestas:combinada", r"\iff 5 \le 8 - \log_3(x + 2) \le 7")])
V.ok(all(sp.N(8 - sp.log(xv + 2, 3)) > 0 for xv in (1, 7, 25, 6558))
     and sp.N(8 - sp.log(6559 + 2, 3)) == 0 and sp.N(8 - sp.log(6560 + 2, 3)) < 0 and intervalo.is_subset(sp.Interval.open(-2, 6559)),
     "combinada: el denominador es positivo en [1, 25] (de hecho, en −2 < x < 3⁸ − 2 = 6559), así que f está definida",
     en=("respuestas:combinada", "El denominador es positivo en todo el intervalo"))


def _fnum(v_):
    return float(sp.N(fd.subs(x, v_), 25))


_malla_d = [sp.Rational(k_, 2) for k_ in range(2, 51)]
V.ok(all(1 / 7 - 1e-12 <= _fnum(v_) <= 1 / 5 + 1e-12 for v_ in _malla_d) and all(_fnum(_malla_d[i_]) < _fnum(_malla_d[i_ + 1]) for i_ in range(len(_malla_d) - 1))
     and all(1 / d_ > 1 / (d_ + 1) for d_ in (5, 6)),
     "combinada: 1/7 ≤ 1/(8 − log_3(x + 2)) ≤ 1/5 en la malla 1, 1.5, …, 25 (evaluación de la función original), f estrictamente creciente en la malla; 1/t decrece en t > 0",
     en=("respuestas:combinada", r"\dfrac{1}{7} \le \dfrac{1}{8 - \log_3(x + 2)} \le \dfrac{1}{5}"))
V.ok(all(sp.N(sp.diff(fd, x).subs(x, v_)) > 0 for v_ in _malla_d)
     and sp.simplify(function_range(fd, x, intervalo).start - sp.Rational(1, 7)) == 0 and sp.simplify(function_range(fd, x, intervalo).end - sp.Rational(1, 5)) == 0,
     "combinada: f′(x) > 0 en [1, 25] (estrictamente creciente) y el rango de f es [1/7, 1/5] (SymPy)",
     en=None)
V.ok(sp.solve(sp.Eq(sp.log(x + 2, 3), 1), x) == [1] and sp.solve(sp.Eq(sp.log(x + 2, 3), 3), x) == [25]
     and sp.simplify(fd.subs(x, 1) - sp.Rational(1, 7)) == 0 and sp.simplify(fd.subs(x, 25) - sp.Rational(1, 5)) == 0,
     "combinada: el denominador 7 se alcanza en x = 1 (mínimo 1/7) y el 5 en x = 25 (máximo 1/5)",
     en=[("respuestas:combinada", r"Mínimo $\frac{1}{7}$: denominador $7$"),
         ("respuestas:combinada", r"Máximo $\frac{1}{5}$: denominador $5$")])
V.ok(sp.simplify(fd.subs(x, 1) - sp.Rational(1, 7)) == 0 and sp.simplify(fd.subs(x, 25) - sp.Rational(1, 5)) == 0 and sp.simplify(fd.subs(x, 7) - sp.Rational(1, 6)) == 0
     and sp.Rational(1, 7) < sp.Rational(1, 6) < sp.Rational(1, 5)
     and sp.simplify(sp.log(9, 3) - 2) == 0,
     "combinada: comprobación f(1) = 1/7, f(25) = 1/5 y f(7) = 1/6",
     en=("respuestas:combinada", "Comprobación: $f(1) = \\dfrac{1}{8 - 1}"))
V.ok(sp.simplify(fd.subs(x, 25) - sp.Rational(1, 7)) != 0 and sp.simplify(fd.subs(x, 1) - sp.Rational(1, 5)) != 0
     and sp.simplify(fd.subs(x, 25) - sp.Rational(1, 5)) == 0 and sp.simplify(fd.subs(x, 1) - sp.Rational(1, 7)) == 0
     and all(sp.N(sp.diff(sp.log(x + 2, 3), x).subs(x, v_)) > 0 and sp.N(sp.diff(8 - sp.log(x + 2, 3), x).subs(x, v_)) < 0 and sp.N(sp.diff(fd, x).subs(x, v_)) > 0 for v_ in _malla_d),
     "combinada, «Si se obtuvo mínimo 1/7 en x = 25 y máximo 1/5 en x = 1»: el denominador decrece (la resta invierte), pero f = 1/denominador crece; f(25) = 1/5 y f(1) = 1/7, valores correctos en puntos cambiados")

# --- Inversa (e): log_a(x + 1) ≤ 3 con a > 1 tiene solución −1 < x ≤ 63 ⇒ a = 4
aa = sp.Symbol("aa", positive=True)
V.ok(continuous_domain(sp.log(x + 1, 4), x, R) == sp.Interval.open(-1, sp.oo),
     "inversa (1): el dominio de log_a(x + 1) es x > −1",
     en=("respuestas:inversa", "(1) Dominio: $x + 1 > 0 \\iff x > -1$"))
V.ok(all(sp.solve_univariate_inequality(sp.log(x + 1, av) <= 3, x, relational=False).intersect(sp.Interval.open(-1, sp.oo)) == sp.Interval.Lopen(-1, av**3 - 1)
         for av in (sp.Integer(2), sp.Integer(4), sp.Rational(5, 2)))
     and sp.simplify(sp.log(sp.Integer(4)**3, 4) - 3) == 0,
     "inversa (1): con a > 1, log_a(x + 1) ≤ 3 ⇔ x + 1 ≤ a³; el conjunto solución es −1 < x ≤ a³ − 1 (a = 2, 4, 5/2)",
     en=[("respuestas:inversa", r"\log_a(x + 1) \le 3 = \log_a a^3 \iff x + 1 \le a^3"),
         ("respuestas:inversa", r"El conjunto solución es \M{-1 < x \le a^3 - 1}")])
V.ok(sp.solve(sp.Eq(aa**3 - 1, 63), aa) == [4] and sp.solve(sp.Eq(aa**3, 64), aa) == [4] and 4 > 1
     and sp.simplify(sp.diff(aa**3 - 1, aa)).is_positive is True,
     "inversa (1): a³ − 1 = 63 ⇔ a³ = 64 ⇔ a = 4 (única, porque a³ − 1 es estrictamente creciente)",
     en=("respuestas:inversa", r"a^3 - 1 = 63 \iff a^3 = 64 \iff a = 4"))
V.ok(sp.simplify(sp.log(64, 4) - 3) == 0 and sp.simplify(sp.log(1, 4)) == 0 and sp.log(65, 4) > 3
     and sp.solve_univariate_inequality(sp.log(x + 1, 4) <= 3, x, relational=False).intersect(sp.Interval.open(-1, sp.oo)) == sp.Interval.Lopen(-1, 63),
     "inversa (1): comprobación con a = 4: x = 63 da 3, x = 0 da 0 y x = 64 da log_4 65 > 3; el conjunto es −1 < x ≤ 63",
     en=("respuestas:inversa", "Comprobación: en $x = 63$, $\\log_4 64 = 3$"))
V.ok(all(sp.solve_univariate_inequality(sp.log(x + 1, av) <= 3, x, relational=False).intersect(sp.Interval.open(-1, sp.oo)) == sp.Interval(av**3 - 1, sp.oo)
         for av in (sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 3)))
     and all(av**3 - 1 > -1 for av in (sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 3))),
     "inversa (2): con 0 < a < 1, log_a(x + 1) ≤ 3 ⇔ x + 1 ≥ a³; el conjunto solución es x ≥ a³ − 1, dentro del dominio (a = 1/2, 1/3, 2/3)",
     en=[("respuestas:inversa", r"(2) Con $0 < a < 1$, $\log_a$ es decreciente: \M{\log_a(x + 1) \le 3 = \log_a a^3 \iff x + 1 \ge a^3}"),
         ("respuestas:inversa", r"El conjunto solución es \M{x \ge a^3 - 1}")])
V.ok(all(sp.Interval(av**3 - 1, sp.oo).contains(sp.Integer(10)**k_) and sp.Interval(av**3 - 1, sp.oo).contains(63 + 10**k_) for av in (sp.Rational(1, 2), sp.Rational(9, 10)) for k_ in range(1, 6))
     and sp.Interval.Lopen(-1, 63) != sp.Interval(sp.Rational(1, 8) - 1, sp.oo) and sp.Interval(sp.Rational(1, 8) - 1, sp.oo).sup == sp.oo
     and sp.Interval.Lopen(-1, 63).sup == 63,
     "inversa (2): el conjunto x ≥ a³ − 1 contiene valores arbitrariamente grandes y no puede ser −1 < x ≤ 63 (que tiene cota superior 63)",
     en=("respuestas:inversa", "Contiene a todo $x \\ge a^3 - 1$"))
V.ok(sp.Rational(1, 2)**3 - 1 == -sp.Rational(7, 8)
     and sp.solve_univariate_inequality(sp.log(x + 1, sp.Rational(1, 2)) <= 3, x, relational=False).intersect(sp.Interval.open(-1, sp.oo)) == sp.Interval(-sp.Rational(7, 8), sp.oo),
     "inversa (2): con a = 1/2, el conjunto solución es x ≥ 1/8 − 1 = −7/8",
     en=("respuestas:inversa", r"x \ge \dfrac{1}{8} - 1 = -\dfrac{7}{8}"))
V.ok(sp.simplify(sp.log(sp.Rational(1, 8), sp.Rational(1, 2)) - 3) == 0 and sp.simplify(sp.log(1, sp.Rational(1, 2))) == 0
     and sp.N(sp.log(sp.Rational(1, 20), sp.Rational(1, 2))) > 3 and -sp.Rational(19, 20) + 1 == sp.Rational(1, 20) and -sp.Rational(19, 20) < -sp.Rational(7, 8) and -sp.Rational(7, 8) + 1 == sp.Rational(1, 8),
     "inversa (2): comprobación con a = 1/2: x = −7/8 da 3, x = 0 da 0 y x = −19/20 da log_{1/2}(1/20) > 3 (fuera de la solución)",
     en=("respuestas:inversa", "Comprobación: en $x = -\\frac{7}{8}$"))
V.ok(sp.solve(sp.Eq(aa**3, 63), aa) == [sp.cbrt(63)] and sp.cbrt(63) != 4 and sp.simplify(sp.cbrt(63)**3 - 1 - 62) == 0
     and sp.solve_univariate_inequality(sp.log(x + 1, sp.cbrt(63)) <= 3, x, relational=False).intersect(sp.Interval.open(-1, sp.oo)) == sp.Interval.Lopen(-1, 62),
     "inversa, «Si se obtuvo a = ∛63»: a³ = 63 (sin restar 1) da a = ∛63, y con esa base el conjunto solución es −1 < x ≤ 62, no −1 < x ≤ 63")


# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas, ni es una de ellas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk_) for tk_ in cl_) for i_, cl_ in oficiales_todos.items()}
_nuevas = {
    "combinada": {r"\frac{1}{7}", r"\frac{1}{5}"},
    "inversa": {"4", r"x\ge-\frac{7}{8}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i_ for i_, cl_ in _claves.items() if set(cl_) == _resp]
    _contenidas = [i_ for i_, cl_ in _claves.items() if len(cl_) > 1 and set(cl_) <= _resp]
    _sueltas = [i_ for i_, cl_ in _claves.items() if len(_resp) == 1 and len(cl_) == 1 and cl_[0] in _resp]
    V.ok(not _iguales and not _contenidas and not _sueltas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
