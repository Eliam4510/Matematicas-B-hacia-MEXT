"""Verificación de MEXT 2015 · Sección 1 · Pregunta 4 (B2015-1-4).

Uso:  python contenido/oficiales/B2015-1-4/verificar.py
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
assert oficiales_subtema == {512, 2, 4, -1, 7}, oficiales_subtema

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# Desanidar de afuera hacia adentro:
# log_2(log_3(log_2(log_3(log_2 x)))) definida ⇔ log_3(log_2(log_3(log_2 x))) > 0
# ⇔ log_2(log_3(log_2 x)) > 1 ⇔ log_3(log_2 x) > 2 ⇔ log_2 x > 9 ⇔ x > 512
sol_ineq = sp.solve_univariate_inequality(sp.log(x, 2) > 9, x, relational=False)
V.ok(sol_ineq == sp.Interval.open(512, sp.oo),
     "desanidación de 5 capas: x > 2^9 = 512",
     en=[("solucion", "Dominio del $\\log_2$ exterior"),
         ("solucion", "\\log_2\\bigl(\\log_3(\\log_2 x)\\bigr) > 3^0 = 1"),
         ("solucion", "\\log_3(\\log_2 x) > 2^1 = 2"),
         ("solucion", "\\log_2 x > 3^2 = 9"),
         ("solucion", "x > 2^9 = 512")])

# Comprobación en frontera x = 512 y punto interior x = 2^27
f_x = lambda val: sp.log(sp.log(sp.log(sp.log(sp.log(val, 2), 3), 2), 3), 2)
V.ok(sp.simplify(sp.log(sp.log(sp.log(sp.log(512, 2), 3), 2), 3)) == 0
     and sp.simplify(f_x(sp.Integer(2)**27)).is_real,
     "frontera x = 512 anula el argumento exterior (log_2 0 no existe); x = 2^27 > 512 es real",
     en=("solucion", "Comprobación en la frontera $x = 512$"))

# Las otras cuatro condiciones (x > 8, x > 2, x > 1, x > 0) quedan implicadas por x > 512.
# Cada condición k es «L_k(x) > 0» con L_k estrictamente creciente en su dominio (composición de logaritmos de base > 1)
# y L_k(t_k) = 0 en el umbral t_k; se comprueba el cero exacto y el crecimiento (derivada > 0) en puntos de prueba.
L1 = sp.log(x, 2)
L2 = sp.log(L1, 3)
L3 = sp.log(L2, 2)
L4 = sp.log(L3, 3)
cond = [(x, 0), (L1, 1), (L2, 2), (L3, 8), (L4, 512)]
ceros_ok = all(sp.simplify(L_.subs(x, t_)) == 0 for L_, t_ in cond)
creciente_ok = all(sp.diff(L_, x).subs(x, t_ + p_).evalf() > 0 for L_, t_ in cond for p_ in (1, 5, 100))
# L_k es negativa justo por debajo del umbral y positiva justo por encima: el umbral es la frontera de la condición k
signos_ok = all(sp.N(L_.subs(x, sp.Rational(999, 1000) * t_)) < 0 and sp.N(L_.subs(x, sp.Rational(1001, 1000) * t_)) > 0
                for L_, t_ in cond[1:])
# cotas de la cadena de la Solución, calculadas por recurrencia con las bases 3, 2, 3, 2 desde c_0 = 0
cotas = [sp.Integer(0)]
for base_ in (3, 2, 3, 2):
    cotas.append(sp.Integer(base_)**cotas[-1])
V.ok(ceros_ok and creciente_ok and signos_ok
     and all(512 > t_ for _, t_ in cond[:-1])
     and cotas[1:] == [1, 2, 9, 512] and all(c_ > 0 for c_ in cotas[1:]),
     "las cinco condiciones dan x > 0, 1, 2, 8, 512 (cero exacto de L_k, L_k creciente y con cambio de signo en el umbral); x > 512 implica las otras cuatro; la cadena de cotas 0 -> 1 -> 2 -> 9 -> 512 es positiva",
     en=[("solucion", "Las otras cuatro condiciones")])

V.clave([sp.Integer(512)])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
d2, d3, d4, d5 = sp.symbols("d2 d3 d4 d5", positive=True)
b2, b3, b4, b5 = 1 + d2, 1 + d3, 1 + d4, 1 + d5
# Torre de umbral T_n para n = 2, 3, 4, 5 con todas las bases > 1
t2 = sp.Integer(1)
t3 = b3
t4 = b4**b3
t5 = b5**(b4**b3)
f2_inner = sp.simplify(sp.log(t2, b2))
f3_inner = sp.simplify(sp.log(sp.log(t3, b3), b2))
f4_inner = sp.simplify(sp.log(sp.log(sp.log(t4, b4), b3), b2))
f5_inner = sp.simplify(sp.log(sp.log(sp.log(sp.log(t5, b5), b4), b3), b2))
V.ok(f2_inner == 0 and f3_inner == 0 and f4_inner == 0 and f5_inner == 0
     and t5.subs({d3: 1, d4: 2, d5: 1}) == 512 and b2.subs(d2, 2) == 3,
     "generalización simbólica de la torre para n = 2, 3, 4, 5 (bases b_i > 1) y caso n = 5 -> 512",
     en=[("solucion", "Si $n = 2$: $\\log_{b_2} x > 0 \\iff x > b_2^0 = 1$"),
         ("solucion", "Si $n \\ge 3$: la condición $\\log_{b_2}(\\dots) > 0$"),
         ("solucion", "Tras los $n - 2$ pasos restantes queda"),
         ("solucion", "Con $n = 5$ y $(b_1, b_2, b_3, b_4, b_5) = (2, 3, 2, 3, 2)$")])

# Método alternativo (de adentro hacia afuera): umbrales 1, 2, 8, 512
V.ok([sp.simplify(L_.subs(x, t_)) for L_, t_ in cond[1:]] == [0, 0, 0, 0]
     and [t_ for _, t_ in cond[1:]] == sorted(t_ for _, t_ in cond[1:]) and len({t_ for _, t_ in cond}) == 5,
     "método alternativo: las condiciones de las capas 1 a 4 se anulan en 1 < 2 < 8 < 512 (umbrales distintos y crecientes)",
     en=[("solucion", "$x > 0$; $\\log_2 x > 0 \\iff x > 1$"),
         ("solucion", "En $x > 2$: $\\log_2\\bigl(\\log_3(\\log_2 x)\\bigr) > 0"),
         ("solucion", "\\iff \\log_2 x > 3 \\iff x > 8"),
         ("solucion", "Quinta condición: $\\log_3(\\dots) > 0 \\iff x > 512$")])

# Trampa: x = 16 > 8 falla en el logaritmo exterior
val16 = float(sp.N(sp.log(sp.log(sp.log(16, 2), 3), 2)))
V.ok(1 < float(sp.N(sp.log(4, 3))) < 2 and val16 < 1 and float(sp.N(sp.log(val16, 3))) < 0,
     "Trampa: para x = 16 > 8, log_3(log_2(log_3(log_2 16))) < 0")

# Trampa: la frontera 8 también «termina en un log de 0», pero una capa antes
def cadena(val, bases):
    """Lista de valores tras aplicar log_b sucesivamente: val -> log_b1 val -> ..."""
    out = [sp.nsimplify(val)]
    for b_ in bases:
        out.append(sp.simplify(sp.log(out[-1], b_)))
    return out


c512 = cadena(512, (2, 3, 2, 3))   # 512 -> 9 -> 2 -> 1 -> 0 (cuatro logaritmos interiores)
c8 = cadena(8, (2, 3, 2))          # 8 -> 3 -> 1 -> 0 (tres logaritmos: una capa antes)
c27 = cadena(sp.Integer(2)**27, (2, 3))
V.ok(c512 == [512, 9, 2, 1, 0] and c8 == [8, 3, 1, 0]
     and c27 == [2**27, 27, 3] and sp.log(3, 2) > 1,
     "Trampa: frontera 512 -> 9 -> 2 -> 1 -> 0 (4 logs interiores) frente a 8 -> 3 -> 1 -> 0 (3 logs: una capa antes); 2^27 -> 27 -> 3 -> log_2 3 > 1")

# Remisiones: cada oficial citado tiene la estructura que se le atribuye
enun = lambda i_: r_csv[i_]["enunciado"]
V.ok(enun("B2023-1-1").count(r"\log") == 1 and "=" in enun("B2023-1-1") and "<" not in enun("B2023-1-1")
     and r"\le" in enun("B2008-1-3") and "<" in enun("B2014-1-4"),
     "citas: B2023-1-1 es una ecuación log_b X = c; B2008-1-3 (≤) y B2014-1-4 (<) son inecuaciones con forma «<» (dominio aparte)")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================

# Gemela: log_3(log_2(log_3(log_2(log_3 x)))) -> x > 3^8 = 6561
sol_gem = sp.Integer(3)**(sp.Integer(2)**3)
V.ok(sol_gem == 6561 and sol_gem not in oficiales_subtema
     and sp.simplify(sp.log(sp.log(sp.log(sp.log(6561, 3), 2), 3), 2)) == 0,
     "gemela: x > 3^8 = 6561 (distinta de oficiales del sub-tema)",
     en=[("respuestas", "Dominio del $\\log_3$ exterior"),
         ("respuestas", "\\log_3\\bigl(\\log_2(\\log_3 x)\\bigr) > 2^0 = 1"),
         ("respuestas", "\\log_2(\\log_3 x) > 3^1 = 3"),
         ("respuestas", "\\log_3 x > 2^3 = 8"),
         ("respuestas", "x > 3^8 = 6561"),
         ("respuestas", "Comprobación en $x = 6561$")])
V.ok(3**(2 * 3) == 729 and 729 != 6561,
     "gemela, «Si se obtuvo 729»: 3^6 = 729 ≠ 3^8 = 6561")
# «Si se obtuvo 9»: solo el argumento del penúltimo log, log_3(log_2(log_3 x)) > 0  ⇔  x > 3^2 = 9
pen_expr = sp.log(sp.log(sp.log(x, 3), 2), 3)   # creciente, con cero exacto en x = 9
pen_ok = (sp.simplify(pen_expr.subs(x, 9)) == 0
          and all(sp.diff(pen_expr, x).subs(x, 9 + p_).evalf() > 0 for p_ in (1, 10, 100)))
g10 = sp.log(sp.log(sp.log(sp.log(10, 3), 2), 3), 2)   # argumento del log_3 exterior de la gemela en x = 10 > 9
V.ok(pen_ok and sp.Integer(3)**2 == 9 and 9 < 6561 and sp.N(g10) < 0,
     "gemela, «Si se obtuvo 9»: el penúltimo da x > 9, pero en x = 10 el argumento del log_3 exterior es negativo")
# «Si se obtuvo 19683»: 3^9 con la cadena del oficial 1 -> 2 -> 9; la propia: 1 -> 3 -> 8 -> 3^8
V.ok(sp.Integer(3)**9 == 19683 and 19683 != 6561
     and [sp.Integer(2)**0, sp.Integer(3)**1, sp.Integer(2)**3, sp.Integer(3)**8] == [1, 3, 8, 6561],
     "gemela, «Si se obtuvo 19683»: 3^9 = 19683 ≠ 3^8 = 6561; cadena propia 1 -> 3 -> 8 -> 6561")

# Variación: g(x) = log_2(log_{1/2}(log_3 x)) -> 1 < x < 3
u = sp.Symbol("u", positive=True)
sol_u = sp.solve_univariate_inequality(sp.log(u, sp.Rational(1, 2)) > 0, u, relational=False)
sol_var = sp.solve_univariate_inequality(sp.log(x, 3) > 0, x, relational=False).intersect(
    sp.solve_univariate_inequality(sp.log(x, 3) < 1, x, relational=False)
)
V.ok(sol_u == sp.Interval.open(0, 1) and sol_var == sp.Interval.open(1, 3)
     and {sp.Integer(1), sp.Integer(3)}.isdisjoint(oficiales_subtema),
     "variación: 0 < log_3 x < 1 ⇔ 1 < x < 3 (extremos distintos de oficiales)",
     en=[("respuestas", "Dominio del $\\log_2$ exterior"),
         ("respuestas", "Además, el argumento de $\\log_{1/2}$ exige"),
         ("respuestas", "En $\\log_3 x > 0$: \\M{\\log_{1/2}(\\log_3 x) > \\log_{1/2} 1 \\iff \\log_3 x < 1}"),
         ("respuestas", "Reuniendo ambas condiciones"),
         ("respuestas", "3^0 < x < 3^1 \\iff 1 < x < 3"),
         ("respuestas", "Comprobación con $x = \\sqrt{3}")])
V.ok(sp.simplify(sp.log(sp.log(sp.log(sp.sqrt(3), 3), sp.Rational(1, 2)), 2)) == 0,
     "variación: comprobación en x = √3 da 0")

# Transferencia: h(x) = 1 / sqrt(1 - log_2(log_3(x - 2))) -> 3 < x < 11
sol_tr = sp.solve_univariate_inequality(sp.log(x - 2, 3) > 0, x, relational=False).intersect(
    sp.solve_univariate_inequality(sp.log(x - 2, 3) < 2, x, relational=False)
)
V.ok(sol_tr == sp.Interval.open(3, 11) and {sp.Integer(3), sp.Integer(11)}.isdisjoint(oficiales_subtema),
     "transferencia: 0 < log_3(x - 2) < 2 ⇔ 3 < x < 11 (extremos distintos de oficiales)",
     en=[("respuestas", "Radicando en el denominador"),
         ("respuestas", "\\iff \\log_2\\bigl(\\log_3(x - 2)\\bigr) < 1"),
         ("respuestas", "Dominio de $\\log_2$:"),
         ("respuestas", "Como $\\log_2$ es creciente ($2 > 1$)"),
         ("respuestas", "Reuniendo ambas: \\M{0 < \\log_3(x - 2) < 2}"),
         ("respuestas", "3^0 < x - 2 < 3^2 \\iff 1 < x - 2 < 9"),
         ("respuestas", "3 < x < 11"),
         ("respuestas", "Comprobación con $x = 5")])
V.ok(1 / sp.sqrt(1 - sp.log(sp.log(5 - 2, 3), 2)) == 1
     and float(sp.N(sp.log(sp.Rational(5, 2) - 2, 3))) < 0,
     "transferencia: h(5) = 1 y x = 5/2 da log_3(1/2) < 0")

# =============================================================================================
# 4. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
import csv  # noqa: E402
import math  # noqa: E402

filas = {r_["id"]: r_ for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
R = sp.S.Reals
w_, z_ = V.simbolos("w_ z_")


def resolver(ineq, var):
    """Conjunto solución de una desigualdad con un solo logaritmo (un paso de la cadena)."""
    return sp.solve_univariate_inequality(ineq, var, relational=False)


# Evaluador numérico de cadenas de logaritmos: devuelve None si algún argumento no es positivo (la función no existe en R)
def _log(base, v_):
    if v_ <= 0:
        raise ValueError
    return math.log2(v_) if base == 2 else math.log(v_, base)


def _f3(xv):
    try:
        a1 = _log(2, xv - 1)
        a2 = _log(2, a1 - 1)
        return _log(2, a2 - 1)
    except ValueError:
        return None


def _h(xv, cv):
    try:
        return _log(2, _log(3, _log(2, _log(cv, xv))))
    except (ValueError, ZeroDivisionError):
        return None


# --- Combinada (d): f(x) = log_2(x − 1), dominio de f∘f∘f y x con f∘f∘f(x) = 0
f_ = lambda t: sp.log(t - 1, 2)  # noqa: E731
V.ok(resolver(x - 1 > 0, x) == sp.Interval.open(1, sp.oo),
     "combinada: el dominio de f(x) = log_2(x − 1) es x > 1",
     en=("respuestas:combinada", "(1) Dominio de $f$: $x - 1 > 0 \\iff x > 1$"))
_malla_x = [sp.Rational(k_, 4) for k_ in range(-8, 200)]
def _condiciones(xv):
    """x > 1, f(x) > 1 y f(f(x)) > 1, comprobadas en cascada con números decimales."""
    if not xv > 1:
        return False
    a1 = math.log2(xv - 1)
    if not a1 > 1:
        return False
    a2 = math.log2(a1 - 1)
    return a2 > 1


V.ok(all((_f3(float(xv)) is not None) == _condiciones(float(xv)) == (xv > 9) for xv in _malla_x),
     "combinada: f∘f∘f existe en R si y solo si x > 1, f(x) > 1 y f(f(x)) > 1, y esto equivale a x > 9 (malla de 208 valores de x, con evaluación numérica de la composición)",
     en=("respuestas:combinada", r"existe si y solo si $x > 1$, $f(x) > 1$ y $f(f(x)) > 1$"))
V.ok(sp.simplify(f_(f_(x)) - sp.log(f_(x) - 1, 2)) == 0 and resolver(sp.log(w_ - 1, 2) > 1, w_) == sp.Interval.open(3, sp.oo),
     "combinada: f(f(x)) = log_2(f(x) − 1) y log_2(w − 1) > 1 ⇔ w > 3",
     en=[("respuestas:combinada", r"f(f(x)) > 1 \iff \log_2\bigl(f(x) - 1\bigr) > 1"),
         ("respuestas:combinada", r"\iff f(x) - 1 > 2^1 \iff f(x) > 3")])
V.ok(resolver(sp.log(x - 1, 2) > 3, x) == sp.Interval.open(9, sp.oo) and resolver(x - 1 > 2**3, x) == sp.Interval.open(9, sp.oo),
     "combinada: f(x) > 3 ⇔ log_2(x − 1) > 3 ⇔ x − 1 > 2³ ⇔ x > 9",
     en=[("respuestas:combinada", r"f(x) > 3 \iff \log_2(x - 1) > 3"),
         ("respuestas:combinada", r"\iff x - 1 > 2^3 \iff x > 9")])
V.ok(sp.Interval.open(9, sp.oo).is_subset(sp.Interval.open(3, sp.oo)) and sp.Interval.open(9, sp.oo).is_subset(sp.Interval.open(1, sp.oo))
     and resolver(sp.log(x - 1, 2) > 3, x).is_subset(resolver(sp.log(x - 1, 2) > 1, x)) and 1 < 3 < 9,
     "combinada: f(x) > 3 implica f(x) > 1 y x > 9 implica x > 3 y x > 1",
     en=("respuestas:combinada", "las otras dos condiciones quedan implicadas"))
V.ok(sp.simplify(f_(9) - 3) == 0 and sp.simplify(f_(3) - 1) == 0 and sp.simplify(f_(1)) == sp.zoo
     and _f3(9.0) is None and _f3(9.0001) is not None and _f3(8.9999) is None and _f3(10.0) is not None,
     "combinada: frontera x = 9: f(9) = 3, f(3) = 1, f(1) = log_2 0 no existe; justo por encima de 9 la composición sí existe",
     en=("respuestas:combinada", "Comprobación en la frontera $x = 9$"))
y_ = sp.Symbol("y_", real=True)
V.ok(sp.solve(sp.Eq(sp.log(y_ - 1, 2), 0), y_) == [2] and 2 - 1 == 2**0,
     "combinada: f(y) = 0 ⇔ y = 2",
     en=("respuestas:combinada", r"(2) $f(y) = 0 \iff \log_2(y - 1) = 0 \iff y = 2$"))
V.ok(sp.solve(sp.Eq(sp.log(sp.log(sp.log(x - 1, 2) - 1, 2) - 1, 2), 0), x) == [33],
     "combinada: la ecuación f(f(f(x))) = 0 tiene como única solución x = 33 (SymPy, ecuación completa)",
     en=("respuestas:combinada", r"$f(f(f(x))) = 0 \iff f(f(x)) = 2$"))
V.ok(sp.solve(sp.Eq(sp.log(z_ - 1, 2), 2), z_) == [5] and 2**2 + 1 == 5,
     "combinada: f(z) = 2 ⇔ z = 5",
     en=("respuestas:combinada", r"$f(z) = 2 \iff z - 1 = 2^2 \iff z = 5$"))
V.ok(sp.solve(sp.Eq(sp.log(x - 1, 2), 5), x) == [33] and 2**5 + 1 == 33 and 33 > 9,
     "combinada: f(x) = 5 ⇔ x − 1 = 2⁵ ⇔ x = 33, que está en el dominio x > 9",
     en=("respuestas:combinada", r"f(x) = 5 \iff x - 1 = 2^5 \iff x = 33"))
V.ok(sp.simplify(f_(33) - 5) == 0 and sp.simplify(f_(5) - 2) == 0 and sp.simplify(f_(2)) == 0,
     "combinada: comprobación 33 → 5 → 2 → 0",
     en=("respuestas:combinada", "Comprobación: $f(33) = \\log_2 32 = 5$"))
V.ok(f_(5) == 2 and f_(2) == 0 and _f3(5.0) is None and 3 < 5 < 9 and _f3(33.0) is not None and abs(_f3(33.0)) < 1e-12,
     "combinada, «Si se obtuvo x > 3»: con x = 5, f(5) = 2, f(2) = 0 y f(0) no existe")
# Los números del oficial y de las prácticas previas no se reutilizan: 9 y 33 no son claves de ningún oficial (comprobado abajo)

# --- Inversa (e): h(x) = log_2(log_3(log_2(log_c x))) con dominio x > 256 ⇒ c = 16
V.ok(resolver(sp.log(w_, 3) > 0, w_) == sp.Interval.open(1, sp.oo) and resolver(sp.log(w_, 2) > 1, w_) == sp.Interval.open(2, sp.oo)
     and all(_h(float(xv), 16) is not None for xv in (256.5, 300, 1000, 1e6)) and _h(256.0, 16) is None and _h(200.0, 16) is None,
     "inversa: con c = 16, h existe para x > 256 y no existe en x = 256 ni por debajo (evaluación numérica de la composición)",
     en=[("respuestas:inversa", r"(1) $h(x)$ existe si $\log_3\bigl(\log_2(\log_c x)\bigr) > 0$"),
         ("respuestas:inversa", r"\iff \log_2(\log_c x) > 3^0 = 1"),
         ("respuestas:inversa", r"\iff \log_c x > 2^1 = 2")])
cc_ = sp.Symbol("cc_", positive=True)
V.ok(all(resolver(sp.log(x, cv) > 2, x) == sp.Interval.open(cv**2, sp.oo) for cv in (sp.Integer(3), sp.Integer(16), sp.Rational(5, 2)))
     and sp.simplify(sp.log(x, 16) - sp.log(x) / sp.log(16)) == 0,
     "inversa: con c > 1, log_c x > 2 ⇔ x > c² (c = 3, 5/2, 16)",
     en=("respuestas:inversa", r"\iff x > c^2"))
_malla_xc = [float(300 + 17 * k_) for k_ in range(0, 50)] + [256.0 + 1e-6]
V.ok(sp.solve(sp.Eq(cc_**2, 256), cc_) == [16] and 16 > 1 and sp.Integer(-16) < 0
     and all(_h(xv, 16) is not None for xv in _malla_xc) and _h(255.999, 16) is None,
     "inversa (1): c² = 256 con c > 1 da c = 16 (y −16 no es base válida)",
     en=("respuestas:inversa", "igualarlo a $x > 256$ da $c^2 = 256$"))
V.ok(sp.simplify(sp.log(256, 16) - 2) == 0 and sp.simplify(sp.log(2, 2) - 1) == 0 and sp.simplify(sp.log(1, 3)) == 0
     and sp.simplify(sp.log(0, 2)) == sp.zoo,
     "inversa (1): comprobación en x = 256: log_16 256 = 2, log_2 2 = 1, log_3 1 = 0 y log_2 0 no existe",
     en=("respuestas:inversa", "Comprobación en $x = 256$"))
# Unicidad de c: solo c = 16 da el dominio x > 256 (barrido de bases: 2, 4, 8, 15, 16, 17, 32, 256 y 1/16)
def _dom_inicio(cv, tol=1e-3):
    """Devuelve ('>', k) si el dominio numérico es x > k, ('<', k) si es 0 < x < k, o None."""
    malla = [10.0**(e_ / 40) for e_ in range(-200, 400)]
    ex = [xv for xv in malla if _h(xv, cv) is not None]
    if not ex:
        return None
    if ex[-1] == malla[-1] and ex[0] > malla[0]:
        return (">", ex[0])
    if ex[0] == malla[0] and ex[-1] < malla[-1]:
        return ("<", ex[-1])
    return None


_doms = {cv: _dom_inicio(cv) for cv in (2, 4, 8, 15, 16, 17, 32, 0.25, 0.5)}
V.ok(abs(_doms[16][1] - 256) / 256 < 0.07 and _doms[16][0] == ">" and all(abs(_doms[cv][1] - cv**2) / cv**2 < 0.07 for cv in (2, 4, 8, 15, 17, 32) if _doms[cv][0] == ">")
     and all(_doms[cv][0] == ">" for cv in (2, 4, 8, 15, 16, 17, 32))
     and all(_doms[cv][0] == "<" and abs(_doms[cv][1] - cv**2) / cv**2 < 0.07 for cv in (0.25, 0.5)),
     "inversa: barrido numérico: con c > 1 el dominio es x > c² (c = 2, 4, 8, 15, 16, 17, 32), y solo c = 16 da x > 256; con c < 1 es 0 < x < c² (c = 1/4, 1/2)",
     en=("respuestas:inversa", "$c > 1$ descarta $c = -16$"))
V.ok(all(resolver(sp.log(x, cv) > 2, x) == sp.Interval.open(0, cv**2) for cv in (sp.Rational(1, 4), sp.Rational(1, 2), sp.Rational(2, 3)))
     and sp.simplify(sp.log(sp.Rational(1, 4)**2, sp.Rational(1, 4)) - 2) == 0,
     "inversa (2): con 0 < c < 1, log_c x > 2 = log_c c² ⇔ 0 < x < c² (c = 1/4, 1/2, 2/3)",
     en=[("respuestas:inversa", r"(2) Con $0 < c < 1$, $\log_c$ es estrictamente decreciente"),
         ("respuestas:inversa", r"\log_c x > 2 = \log_c c^2 \iff 0 < x < c^2")])
V.ok(all(_h(xv, 0.25) is not None for xv in (0.001, 0.03, 0.06)) and all(_h(xv, 0.25) is None for xv in (0.0625, 0.07, 1.0, 100.0))
     and sp.Rational(1, 4)**2 == sp.Rational(1, 16) and all(cv**2 < 1 for cv in (sp.Rational(1, 4), sp.Rational(9, 10))),
     "inversa (2): con c = 1/4 el dominio es 0 < x < 1/16 (c² < 1) y no contiene valores grandes de x",
     en=("respuestas:inversa", r"Dominio máximo: $0 < x < c^2$"))
V.ok(sp.Integer(256)**2 == 65536 and _h(300.0, 256) is None and _h(65537.0, 256) is not None and _h(65536.0, 256) is None,
     "inversa, «Si se obtuvo c = 256»: con c = 256 el dominio es x > 65536")
V.ok(_doms[2][0] == ">" and _doms[0.5][0] == "<",
     "inversa: los pasos 3⁰ y 2¹ no dependen de c: con c > 1 o c < 1 las dos primeras equivalencias son las mismas",
     en=("respuestas:inversa", "Los dos pasos anteriores no cambian"))


# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas, ni es una de ellas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk_) for tk_ in r_["clave"].split("|")) for i_, r_ in filas.items()}
_nuevas = {
    "combinada": {"9", "33"},
    "inversa": {"16", "c^2"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i_ for i_, cl_ in _claves.items() if set(cl_) == _resp]
    _contenidas = [i_ for i_, cl_ in _claves.items() if len(cl_) > 1 and set(cl_) <= _resp]
    _sueltas = [i_ for i_, cl_ in _claves.items() if len(cl_) == 1 and cl_[0] in _resp]
    V.ok(not _iguales and not _contenidas and not _sueltas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas, está contenida en ellas ni es una de ellas")

V.fin()
