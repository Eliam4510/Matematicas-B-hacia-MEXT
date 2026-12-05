"""Verificación de MEXT 2023 · Sección 1 · Pregunta 1 (B2023-1-1).

Uso:  python contenido/oficiales/B2023-1-1/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
X, x, r = V.simbolos("X x r")
b = sp.Symbol("b", positive=True)
k, q = sp.symbols("k q", integer=True, positive=True)
p = sp.Symbol("p", integer=True)

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
sol = sp.solve(sp.Eq(sp.log(X, 81), sp.Rational(5, 8)), X)
V.ok(sol == [9 * sp.sqrt(3)] and sol[0] > 0, "log_81 X = 5/8 tiene solución única X = 9√3 > 0",
     en=("solucion", "\\log_{81} X = \\dfrac{5}{8} \\iff X = 81^{5/8}"))
V.confirmar("solucion", "X", sol[0])
V.clave([sol[0]])
V.ok(float(V.fila["puntos"]) == 4.0
     and sp.simplify(sp.Integer(3)**sp.Rational(5, 2) - 9 * sp.sqrt(3)) == 0
     and abs(float(sp.N(sp.Integer(3)**sp.Rational(25, 10) - 9 * sp.sqrt(3)))) < 1e-12,
     "nota de respuesta: 4 puntos y formas equivalentes 3^{5/2} = 3^{2.5} = 9√3")
V.ok("3^{5/2}" in V.fila["respuesta_oficial"] and "3^{2.5}" in V.fila["respuesta_oficial"]
     and "4 pts" in V.fila["respuesta_oficial"],
     "la clave oficial (datos/problemas.csv) documenta las formas aceptadas 3^{5/2} y 3^{2.5} y los 4 puntos")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(sp.simplify((b**k)**(p / q) - b**(k * p / q)) == 0,
     "generalización: (b^k)^{p/q} = b^{kp/q} > 0",
     en=("solucion", r"X = \bigl(b^k\bigr)^{p/q} = b^{s/t} = b^m\sqrt[t]{b^r}"))
m_sym, rem_sym, t_sym = sp.symbols("m rem t", integer=True, positive=True)
V.ok(sp.simplify(b**((m_sym * t_sym + rem_sym) / t_sym) - b**m_sym * b**(rem_sym / t_sym)) == 0
     and sp.simplify(b**(rem_sym / t_sym) - sp.root(b**rem_sym, t_sym)) == 0,
     "generalización: si s = mt + r entonces b^{s/t} = b^m · b^{r/t} = b^m · raíz_t(b^r)")
V.ok(sp.simplify(b**((2 * m_sym + 1) / sp.Integer(2)) - b**m_sym * sp.sqrt(b)) == 0
     and sp.simplify(b**(m_sym * 1 / sp.Integer(1)) - b**m_sym) == 0 and sp.root(b**0, 1) == 1,
     "generalización: con t = 2 (s impar, r = 1) queda el factor √b; con t = 1 (r = 0) no queda radical")
V.ok(sp.Rational(4 * 5, 8) == sp.Rational(5, 2) == 2 + sp.Rational(1, 2)
     and 3**2 * sp.sqrt(3) == 9 * sp.sqrt(3),
     "generalización en b = 3, k = 4, p/q = 5/8: kp/q = 5/2 = 2 + 1/2 y X = 9√3",
     en=("solucion", r"Aquí $b = 3$, $k = 4$ y $p/q = 5/8$"))
# Lectura inversa log_{b^k} b^r = r/k y remisiones (se comprueba la identidad, no se dan los valores)
V.ok(sp.simplify(sp.log(b**m_sym, b**k) - m_sym / k) == 0
     and sp.simplify(sp.log(9 * sp.sqrt(3), 81) - sp.Rational(5, 8)) == 0,
     "log_{b^k} b^r = r/k, y log_81(9√3) = (5/2)/4 = 5/8 (Comprobación de la Solución)")
V.ok(sp.simplify(4 * sp.log(8, 16) - 3) == 0
     and sp.simplify(sp.log(sp.Integer(4) * sp.sqrt(2), 8) - sp.Rational(5, 6)) == 0
     and sp.simplify(sp.log(9, 4) - sp.log(3, 2)) == 0,
     "remisiones: B2014-1-4 (log_16 8 = 3/4), B2025-1-1 (log_8(4√2) = (5/2)/3 = 5/6) y B2012-1-1 (log_4 9 = log_2 3) usan la misma regla")
V.ok(sp.solve(sp.Eq(sp.Rational(1, 4) * sp.log(X, 3), sp.Rational(5, 8)), X) == [9 * sp.sqrt(3)],
     "cambio a base 3: (1/4) log_3 X = 5/8 ⇔ log_3 X = 5/2 ⇔ X = 9√3",
     en=("solucion", "\\log_3 X = 4 \\cdot \\dfrac{5}{8} = \\dfrac{5}{2} \\iff X = 3^{5/2} = 9\\sqrt{3}"))

# Trampa: 5/2 = 2 + 1/2 (no 3 + 1/2); 27√3 = 3^{7/2} ≈ 46.77; 81^{8/5} > 81; acotación 9 < 9√3 < 27
V.ok(sp.Rational(5, 2) == 2 + sp.Rational(1, 2) and sp.Rational(5, 2) != 3 + sp.Rational(1, 2)
     and 3**3 * sp.sqrt(3) == 27 * sp.sqrt(3)
     and sp.simplify(27 * sp.sqrt(3) - sp.Integer(3)**sp.Rational(7, 2)) == 0
     and sp.simplify(27 * sp.sqrt(3) - 9 * sp.sqrt(3)) != 0,
     "Trampa: 5/2 = 2 + 1/2, y 27√3 = 3^{7/2} ≠ 3^{5/2} = 9√3")
V.ok(81**sp.Rational(1, 2) == 9 and 81**sp.Rational(3, 4) == 27
     and 9 < float(sp.N(9 * sp.sqrt(3))) < 27
     and float(sp.N(27 * sp.sqrt(3))) > 27 and abs(float(sp.N(27 * sp.sqrt(3))) - 46.77) < 0.01
     and sp.Integer(81)**sp.Rational(8, 5) > 81,
     "Trampa: 9 < 9√3 ≈ 15.59 < 27, mientras 27√3 ≈ 46.77 > 27 y 81^{8/5} > 81")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
oficiales_subtema = {sp.Integer(12), 9 * sp.sqrt(3), sp.Integer(100), sp.Rational(1, 100), sp.Integer(0)}

# Gemela: log_32 X = 7/10 ⇒ X = 8√2
sol_gem = sp.solve(sp.Eq(sp.log(X, 32), sp.Rational(7, 10)), X)
V.ok(sol_gem == [8 * sp.sqrt(2)] and sol_gem[0] not in oficiales_subtema,
     "gemela: log_32 X = 7/10 tiene solución única X = 8√2 (distinta de oficiales)",
     en=("respuestas", "\\log_{32} X = \\dfrac{7}{10} \\iff X = 32^{7/10}"))
V.confirmar("respuestas", "X", sol_gem[0])
V.ok(32**sp.Rational(3, 5) == 8 and 32**sp.Rational(4, 5) == 16
     and 8 < float(sp.N(8 * sp.sqrt(2))) < 16 and float(sp.N(4 * sp.sqrt(2))) < 8,
     "gemela, «Si se obtuvo 4√2»: 8 < 8√2 < 16 pero 4√2 ≈ 5.66 < 8")

# Variación: log_x 27 = -3/2 ⇒ x = 1/9
x_pos = sp.Symbol("xp", positive=True)
sol_var = sp.solve(sp.Eq(x_pos**sp.Rational(-3, 2), 27), x_pos)
V.ok(sol_var == [sp.Rational(1, 9)] and sol_var[0] != 1 and sol_var[0] not in oficiales_subtema,
     "variación: log_x 27 = -3/2 tiene solución única x = 1/9 (x > 0, x != 1)",
     en=[("respuestas", "Dominio de la base: $x > 0$ y $x \\neq 1$"),
         ("respuestas", "\\log_x 27 = -\\dfrac{3}{2} \\iff x^{-3/2} = 27 = 3^3")])
V.confirmar("respuestas", "x", sol_var[0])
V.ok(sp.simplify(sp.log(27, 9)) == sp.Rational(3, 2) and sp.simplify(sp.log(27, 9)) != sp.Rational(-3, 2),
     "variación, «Si se obtuvo x = 9»: log_9 27 = 3/2 ≠ -3/2")

# Transferencia: progresión geométrica con a_1 = 64, log_64 a_4 = 5/2 ⇒ r = 8
a4_val = sp.Integer(64)**sp.Rational(5, 2)
r_pos = sp.Symbol("rp", positive=True)
r_sol = sp.solve(sp.Eq(64 * r_pos**3, a4_val), r_pos)
V.ok(a4_val == 2**15 == 32768 and r_sol == [8] and r_sol[0] not in oficiales_subtema,
     "transferencia: a_4 = 64^{5/2} = 2^{15} = 32768 y 64 r^3 = 2^{15} ⇒ r = 8",
     en=[("respuestas", "la razón cumple $r > 0$ y $a_4 = 64 r^3 > 0$"),
         ("respuestas", "\\log_{64} a_4 = \\dfrac{5}{2} \\iff a_4 = 64^{5/2}"),
         ("respuestas", "64 r^3 = 2^{15} \\iff 2^6 r^3 = 2^{15} \\iff r^3 = 2^9")])
V.confirmar("respuestas", "a_4", a4_val)
V.confirmar("respuestas", "r", r_sol[0])
V.ok(sp.simplify((sp.Integer(2)**9)**sp.Rational(1, 4) - 4 * sp.root(2, 4)) == 0,
     "transferencia, «Si se obtuvo r = 4∜2»: corresponde al error r^4 = 2^9")

# =============================================================================================
# 4. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
import csv  # noqa: E402
from sympy.calculus.util import continuous_domain  # noqa: E402

filas = {r_["id"]: r_ for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
R = sp.S.Reals
rt2 = sp.sqrt(2)

# La gemela conserva la propiedad del oficial: base potencia de un primo (32 = 2^5) y m·r/s no entero, forma a√p
V.ok(sol_gem == [8 * rt2] and sp.Integer(32) == 2**5 and sp.Rational(5 * 7, 10) == sp.Rational(7, 2)
     and sp.Rational(7, 2) != sp.floor(sp.Rational(7, 2)) and sp.simplify(sol_gem[0] - 2**3 * sp.sqrt(2)) == 0,
     "gemela conserva la propiedad: 32 = 2^5, exponente 5·(7/10) = 7/2 no entero y solución de la forma a√p = 8√2")

# --- Combinada (d): log_16 |2x − 1| = 3/8  (logaritmo + valor absoluto): dos soluciones y su distancia
ec_d = sp.Abs(2 * x - 1) - 2 * rt2
sols_d = sp.solve(sp.Eq(sp.Abs(2 * x - 1), 2 * rt2), x)
sp_sols = sorted(sols_d, key=lambda v_: float(v_))
V.ok(sp_sols == [(1 - 2 * rt2) / 2, (1 + 2 * rt2) / 2] and len(sp_sols) == 2,
     "combinada: |2x − 1| = 2√2 tiene exactamente dos soluciones, (1 ± 2√2)/2",
     en=[("respuestas:combinada", r"|2x - 1| = 2\sqrt{2} \iff 2x - 1 = \pm 2\sqrt{2}"),
         ("respuestas:combinada", r"x = \dfrac{1 + 2\sqrt{2}}{2} \ \text{o}\ x = \dfrac{1 - 2\sqrt{2}}{2}")])
V.ok(all(sp.simplify(sp.log(sp.Abs(2 * s_ - 1), 16) - sp.Rational(3, 8)) == 0 for s_ in sp_sols),
     "combinada: las dos soluciones cumplen log_16 |2x − 1| = 3/8 en la ecuación original")
V.ok(sp.simplify(sp.Integer(16)**sp.Rational(3, 8) - 2 * rt2) == 0 and sp.Integer(16) == 2**4
     and sp.simplify((2**4)**sp.Rational(3, 8) - 2**sp.Rational(3, 2)) == 0,
     "combinada: 16^{3/8} = (2⁴)^{3/8} = 2^{3/2} = 2√2",
     en=[("respuestas:combinada", r"{16^{3/8}}{= \bigl(2^4\bigr)^{3/8} = 2^{3/2}}"),
         ("respuestas:combinada", r"= 2 \cdot 2^{1/2} = 2\sqrt{2}")])
u_a = sp.Symbol("u_a", positive=True)
V.ok(sp.solve(sp.Eq(sp.log(u_a, 16), sp.Rational(3, 8)), u_a) == [sp.Integer(16)**sp.Rational(3, 8)]
     and all(sp.simplify(sp.log(sp.Abs(s_), 16) - sp.Rational(3, 8)) == 0 for s_ in (2 * rt2, -2 * rt2)),
     "combinada: log_16 |A| = 3/8 ⇔ |A| = 16^{3/8} (definición de logaritmo con argumento |2x − 1| > 0)",
     en=("respuestas:combinada", r"\log_{16}|2x - 1| = \dfrac{3}{8} \iff |2x - 1| = 16^{3/8}"))
xd = sp.Symbol("xd", real=True)
V.ok(continuous_domain(sp.log(sp.Abs(2 * xd - 1), 16), xd, R) == sp.Union(sp.Interval.open(-sp.oo, sp.Rational(1, 2)), sp.Interval.open(sp.Rational(1, 2), sp.oo)),
     "combinada: el dominio de log_16 |2x − 1| es x ≠ 1/2 (no x > 0)",
     en=("respuestas:combinada", r"Dominio: $|2x - 1| > 0 \iff x \neq \dfrac{1}{2}$"))
V.ok(all(s_ != sp.Rational(1, 2) for s_ in sp_sols) and sp_sols[0] < 0 < sp_sols[1] and abs(float(sp_sols[0]) + 0.9142) < 1e-3,
     "combinada: ninguna solución es x = 1/2; la menor, (1 − 2√2)/2 ≈ −0.91, es negativa y válida",
     en=("respuestas:combinada", r"Las dos cumplen $x \neq \frac{1}{2}$"))
V.ok(sp.simplify(sp_sols[1] - sp_sols[0] - 2 * rt2) == 0
     and sp.simplify((1 + 2 * rt2) / 2 - (1 - 2 * rt2) / 2 - 4 * rt2 / 2) == 0,
     "combinada: la distancia entre las soluciones es 4√2/2 = 2√2",
     en=("respuestas:combinada", r"\dfrac{1 + 2\sqrt{2}}{2} - \dfrac{1 - 2\sqrt{2}}{2} = \dfrac{4\sqrt{2}}{2} = 2\sqrt{2}"))
V.ok(sp.simplify(sp.Abs(2 * sp_sols[0] - 1) - 2 * rt2) == 0 and sp.simplify(sp.log(2**sp.Rational(3, 2), 16) - sp.Rational(3, 8)) == 0
     and sp.simplify(sp.Rational(3, 2) / 4 - sp.Rational(3, 8)) == 0,
     "combinada: comprobación con x = (1 − 2√2)/2: |2x − 1| = 2√2 y log_16 2^{3/2} = (3/2)/4 = 3/8",
     en=("respuestas:combinada", "Comprobación: con $x = \\frac{1 - 2\\sqrt{2}}{2}$"))
V.ok(sp_sols[0] < 0 and sp.Abs(2 * sp_sols[0] - 1) > 0 and float(sp.N(sp_sols[0])) < -0.9,
     "combinada, «Si se obtuvo x = (1 + 2√2)/2 solamente»: la solución descartada es negativa pero |2x − 1| = 2√2 > 0")

# --- Inversa (e): log_b(16√2) = 9/8 ⇒ b = 16; ningún b < 1; con −9/8, b = 1/16
bb = sp.Symbol("bb", positive=True)
arg = 16 * rt2
b1 = sp.solve(sp.Eq(bb**sp.Rational(9, 8), arg), bb)
V.ok(b1 == [16] and sp.simplify(sp.log(arg, 16) - sp.Rational(9, 8)) == 0,
     "inversa (1): b^{9/8} = 16√2 tiene como única solución positiva b = 16 y log_16(16√2) = 9/8",
     en=("respuestas:inversa", r"\log_b\bigl(16\sqrt{2}\bigr) = \dfrac{9}{8} \iff b^{9/8} = 16\sqrt{2}"))
V.ok(sp.simplify(arg - 2**sp.Rational(9, 2)) == 0 and 2**4 * 2**sp.Rational(1, 2) == 2**sp.Rational(9, 2),
     "inversa (1): 16√2 = 2⁴ · 2^{1/2} = 2^{9/2}",
     en=("respuestas:inversa", r"16\sqrt{2} = 2^4 \cdot 2^{1/2} = 2^{9/2}"))
V.ok(sp.simplify((2**sp.Rational(9, 2))**sp.Rational(8, 9) - 16) == 0 and 16 > 0 and 16 != 1,
     "inversa (1): b = (2^{9/2})^{8/9} = 2⁴ = 16 (b > 0, b ≠ 1)",
     en=("respuestas:inversa", r"b = \bigl(2^{9/2}\bigr)^{8/9} = 2^4 = 16"))
V.ok(sp.simplify(sp.log(2**sp.Rational(9, 2), 16) - sp.Rational(9, 8)) == 0 and sp.Rational(9, 2) / 4 == sp.Rational(9, 8),
     "inversa (1): comprobación log_16 2^{9/2} = (9/2)/4 = 9/8",
     en=("respuestas:inversa", r"Comprobación: $\log_{16} 2^{9/2}"))
# (2) Existencia de base 0 < b < 1 según el argumento A
V.ok(all(sp.simplify(sp.log(bv**sp.Rational(9, 8), bv) - sp.Rational(9, 8)) == 0 for bv in (sp.Rational(1, 16), sp.Rational(1, 3), 4, 16)),
     "inversa (2): log_b A = 9/8 ⇔ b^{9/8} = A",
     en=("respuestas:inversa", r"(2) \M{\log_b A = \dfrac{9}{8} \iff b^{9/8} = A}"))
V.ok(all(0 < bv**sp.Rational(9, 8) < 1 for bv in (sp.Rational(1, 100), sp.Rational(1, 16), sp.Rational(1, 2), sp.Rational(99, 100)))
     and sp.diff(bb**sp.Rational(9, 8), bb).is_positive is True and sp.limit(bb**sp.Rational(9, 8), bb, 1, "-") == 1,
     "inversa (2): si 0 < b < 1, entonces 0 < b^{9/8} < 1 (b ↦ b^{9/8} estrictamente creciente)",
     en=("respuestas:inversa", "Si $0 < b < 1$, entonces $0 < b^{9/8} < 1$"))
V.ok(all(0 < Av**sp.Rational(8, 9) < 1 and sp.simplify((Av**sp.Rational(8, 9))**sp.Rational(9, 8) - Av) == 0
         for Av in (sp.Rational(1, 1000), sp.Rational(1, 7), sp.Rational(1, 2), sp.Rational(999, 1000))),
     "inversa (2): para 0 < A < 1, b = A^{8/9} cumple 0 < b < 1 y b^{9/8} = A",
     en=("respuestas:inversa", r"Recíprocamente, si $0 < A < 1$"))
V.ok(sp.Integer(1)**sp.Rational(8, 9) == 1 and all(Av**sp.Rational(8, 9) > 1 for Av in (2, 16 * rt2, 100))
     and all((sp.solveset(sp.Eq(bb**sp.Rational(9, 8), Av), bb, sp.Interval.open(0, 1)) == sp.EmptySet) == (Av >= 1)
             for Av in (sp.Rational(1, 9), sp.Rational(1, 2), 1, 2, 16 * rt2)),
     "inversa (2): hay base en (0, 1) si y solo si 0 < A < 1 (A = 1 da b = 1; A > 1 da b > 1)",
     en=("respuestas:inversa", r"Existe $b$ con $0 < b < 1$ si y solo si \M{0 < A < 1}"))
V.ok(arg > 1 and sp.solveset(sp.Eq(bb**sp.Rational(9, 8), arg), bb, sp.Interval.open(0, 1)) == sp.EmptySet and b1 == [16],
     "inversa (2): con A = 16√2 > 1 no hay base en (0, 1); la única es b = 16",
     en=("respuestas:inversa", r"Con $A = 16\sqrt{2} > 1$"))
A2 = rt2 / 32
V.ok(sp.simplify(A2 - 2**sp.Rational(-9, 2)) == 0 and 0 < A2 < 1 and sp.Integer(32) == 2**5,
     "inversa (2): √2/32 = 2^{1/2} · 2^{−5} = 2^{−9/2}, entre 0 y 1",
     en=("respuestas:inversa", r"A = \dfrac{\sqrt{2}}{32} = 2^{1/2} \cdot 2^{-5} = 2^{-9/2}"))
b2 = sp.solve(sp.Eq(bb**sp.Rational(9, 8), A2), bb)
V.ok(b2 == [sp.Rational(1, 16)] and sp.simplify((2**sp.Rational(-9, 2))**sp.Rational(8, 9) - sp.Rational(1, 16)) == 0 and sp.Integer(2)**-4 == sp.Rational(1, 16),
     "inversa (2): b = (2^{−9/2})^{8/9} = 2^{−4} = 1/16 (única solución positiva de b^{9/8} = √2/32)",
     en=("respuestas:inversa", r"b = \bigl(2^{-9/2}\bigr)^{8/9} = 2^{-4} = \dfrac{1}{16}"))
V.ok(sp.simplify(sp.log(A2, sp.Rational(1, 16)) - sp.Rational(9, 8)) == 0 and sp.Rational(-9, 2) / -4 == sp.Rational(9, 8),
     "inversa (2): comprobación log_{1/16} 2^{−9/2} = (−9/2)/(−4) = 9/8",
     en=("respuestas:inversa", r"Comprobación: $\log_{1/16} 2^{-9/2}"))
b_mal = 2**sp.Rational(81, 16)
V.ok(sp.simplify((2**sp.Rational(9, 2))**sp.Rational(9, 8) - b_mal) == 0
     and sp.simplify(sp.log(arg, b_mal) - sp.Rational(8, 9)) == 0 and sp.Rational(8, 9) != sp.Rational(9, 8),
     "inversa, «Si se obtuvo b = 2^{81/16}»: con ese b el logaritmo vale 8/9, no 9/8")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas, ni es una de ellas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk_) for tk_ in r_["clave"].split("|")) for i_, r_ in filas.items()}
_nuevas = {
    "combinada": {r"\frac{1+2\sqrt{2}}{2}", r"\frac{1-2\sqrt{2}}{2}", r"2\sqrt{2}"},
    "inversa": {"16", r"\frac{1}{16}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i_ for i_, cl_ in _claves.items() if set(cl_) == _resp]
    _contenidas = [i_ for i_, cl_ in _claves.items() if len(cl_) > 1 and set(cl_) <= _resp]
    _sueltas = [i_ for i_, cl_ in _claves.items() if len(cl_) == 1 and cl_[0] in _resp]
    V.ok(not _iguales and not _contenidas and not _sueltas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas, está contenida en ellas ni es una de ellas")

V.fin()
