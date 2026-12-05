"""Verificación de MEXT 2016 · Sección 1 · Pregunta 1 (B2016-1-1).

Uso:  python contenido/oficiales/B2016-1-1/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, c = V.simbolos("x c")
a, b = sp.symbols("a b", positive=True)
k = sp.Symbol("k", real=True, nonzero=True)

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
ec = sp.Eq(sp.log(6, 3) - sp.log(x, 9), sp.Rational(1, 2))
sols = sp.solve(ec, x)
V.ok(sp.simplify(sp.log(6, 3) - sp.log(36, 9)) == 0,
     "unificación de base: log_3 6 = log_{3^2} 6^2 = log_9 36",
     en=("solucion", "\\log_3 6 = \\log_{3^2} 6^2 = \\log_9 36"))
V.ok(sols == [12] and sols[0] > 0, "log_3 6 - log_9 x = 1/2 tiene solución única x = 12 > 0",
     en=("solucion", "\\log_9\\dfrac{36}{x} = \\log_9 3"))
V.confirmar("solucion", "x", sols[0])
V.ok(sp.simplify(sp.log(36 / x, 9).subs(x, 12) - sp.log(3, 9)) == 0
     and sp.solve(sp.Eq(sp.Rational(36, 1) / x, 3), x) == [12],
     "36/x = 3 ⇔ x = 12 (x > 0)", en=("solucion", "\\dfrac{36}{x} = 3 \\iff x = \\dfrac{36}{3} = 12"))
V.clave([sols[0]])

# =============================================================================================
# 2. Discusión: generalización y base común 3
# =============================================================================================
V.ok(sp.simplify(sp.log(a, b) - sp.log(a**k, b**k)) == 0
     and sp.simplify(c - sp.log(b**(k * c), b**k)) == 0,
     "generalización: log_b a = log_{b^k}(a^k) y c = log_{b^k}(b^{kc})")
x_pos = sp.Symbol("xp", positive=True)
sol_gen = sp.solve(sp.Eq(a**k / x_pos, b**(k * c)), x_pos)
V.ok(sol_gen == [a**k / b**(k * c)] and sol_gen[0].is_positive,
     "generalización: log_{b^k}(a^k/x) = log_{b^k}(b^{kc}) ⇔ x = a^k / b^{kc} > 0")
V.ok(sol_gen[0].subs({b: 3, k: 2, a: 6, c: sp.Rational(1, 2)}) == 12,
     "generalización evaluada en b = 3, k = 2, a = 6, c = 1/2 da x = 12 (frase de la Discusión)")

# Base común 3
sol_b3 = sp.solve(sp.Eq(2 * sp.log(6, 3) - sp.log(x, 3), 1), x)
V.ok(sol_b3 == [12], "base común 3: 2 log_3 6 - log_3 x = 1 ⇔ log_3(36/x) = log_3 3 ⇒ x = 12",
     en=("solucion", "2\\log_3 6 - \\log_3 x = 1 \\iff \\log_3\\dfrac{36}{x} = \\log_3 3"))

# Trampa: log_9 9 = 1 = (1/2) log_3 9, mientras 2 log_3 9 = 4 != 1; error da x^2 = 2√3
V.ok(sp.log(9, 9) == 1 and sp.Rational(1, 2) * sp.log(9, 3) == 1 and 2 * sp.log(9, 3) == 4
     and sp.simplify(6 / sp.sqrt(3) - 2 * sp.sqrt(3)) == 0,
     "Trampa: log_9 9 = 1 = (1/2) log_3 9 ≠ 2 log_3 9 = 4; error produce x² = 2√3")
# Trampa, segundo error: log_3 6 = log_9 6 daría 6/x = 3 y x = 2, pero log_3 6 = log_9 36 > 1 > log_9 6
V.ok(sp.solve(sp.Eq(sp.Integer(6) / x, 3), x) == [2]
     and sp.simplify(sp.log(6, 3) - sp.log(36, 9)) == 0 and sp.simplify(sp.log(6, 3) - sp.log(6, 9)) != 0
     and sp.log(6, 3) > 1 and sp.log(6, 9) < 1
     and sp.N(sp.log(6, 3) - sp.log(2, 9) - sp.Rational(1, 2)) != 0,
     "Trampa: log_3 6 = log_9 6 daría x = 2, pero log_3 6 > 1 (6 > 3) y log_9 6 < 1 (6 < 9); x = 2 no cumple la ecuación")

# Remisiones de la Discusión (se comprueba la identidad que de verdad comparten, contra su clave oficial)
V.ok(sp.simplify(sp.log(9, 4) - sp.log(3, 2)) == 0 and sp.simplify(2**(5 * sp.log(3, 2)) - 243) == 0,
     "B2012-1-1: log_4 9 = log_{2^2} 3^2 = log_2 3, y 2^{5 log_2 3} = 243 (clave)")
V.ok(sp.simplify(sp.log(x, 4) - sp.log(x, 2) / 2) == 0,
     "B2006-1-3: log_4 x = (1/2) log_2 x")
V.ok(sp.simplify(4 * sp.log(8, 16) - 3) == 0 and sp.simplify(sp.log(8, 16) - sp.Rational(3, 4)) == 0
     and sp.solve(sp.Eq(x * (x - 2), 8), x) == [-2, 4],
     "B2014-1-4: 4 log_16 8 = 3 con log_{2^4} 2^3 = 3/4 (clave 2 < x < 4: x(x - 2) < 8 con x > 2)")
V.ok(sp.simplify(sp.Integer(81)**sp.Rational(5, 8) - 9 * sp.sqrt(3)) == 0,
     "B2023-1-1: log_81 X = 5/8 con 81 = 3^4 da X = 81^{5/8} = 9√3 (clave)")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
oficiales_subtema = {sp.Integer(12), 9 * sp.sqrt(3), sp.Integer(100), sp.Rational(1, 100), sp.Integer(0)}

# Gemela: log_2 6 - log_4 x = 1/2 ⇒ x = 18
sol_gem = sp.solve(sp.Eq(sp.log(6, 2) - sp.log(x, 4), sp.Rational(1, 2)), x)
V.ok(sol_gem == [18] and sol_gem[0] not in oficiales_subtema,
     "gemela: log_2 6 - log_4 x = 1/2 tiene solución única x = 18 (distinta de oficiales)",
     en=[("respuestas", "\\log_4 36 - \\log_4 x = \\log_4 2 \\iff \\log_4\\dfrac{36}{x} = \\log_4 2"),
         ("respuestas", "\\dfrac{36}{x} = 2 \\iff x = 18")])
V.confirmar("respuestas", "x", sol_gem[0])
V.ok(sp.simplify(sp.log(6, 2) - sp.log(3, 4) - sp.log(12, 4)) == 0 and sp.log(12, 4) != sp.Rational(1, 2),
     "gemela, «Si se obtuvo x = 3»: log_2 6 - log_4 3 = log_4 12 ≠ 1/2")

# Variación: log_2(x + 1) - log_4(x + 5) = 1/2 ⇒ x = 3 (raíz extraña x = -3)
V.ok(sp.solve(sp.Eq((x + 1)**2 / (x + 5), 2), x) == [-3, 3],
     "variación: (x + 1)²/(x + 5) = 2 ⇔ x² = 9, candidatos x = -3 y x = 3",
     en=[("respuestas", "Dominio original: $x + 1 > 0$ y $x + 5 > 0$, es decir, $x > -1$"),
         ("respuestas", "\\log_2(x + 1) = \\log_4(x + 1)^2"),
         ("respuestas", "\\log_4\\dfrac{(x + 1)^2}{x + 5} = \\log_4 2"),
         ("respuestas", "x^2 + 2x + 1 = 2x + 10 \\iff x^2 = 9"),
         ("respuestas", "Candidatos: $x = 3$ o $x = -3$")])
V.ok((-3 + 1 < 0) and (3 + 1 > 0) and (3 + 5 > 0)
     and sp.simplify(sp.log(3 + 1, 2) - sp.log(3 + 5, 4) - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.log((-3 + 1)**2, 4) - sp.log(-3 + 5, 4) - sp.Rational(1, 2)) == 0
     and sp.Integer(3) not in oficiales_subtema,
     "variación: x = 3 es única solución en x > -1; x = -3 es raíz extraña (satisface la forma al cuadrado pero -3 + 1 = -2 < 0)",
     en=("respuestas", "Comprobación con $x = 3$"))

# Transferencia: log_5 x · log_25 x = 2 ⇒ x = 25 o x = 1/25 (ambas válidas: t = log_5 x recorre todo R)
tt = sp.Symbol("tt", real=True)
xp5 = sp.Symbol("xp5", positive=True)
raices_t = sorted(sp.solve(sp.Eq(tt * tt / 2, 2), tt))
sols_tr = sorted(sp.simplify(5**r_) for r_ in raices_t)
V.ok(raices_t == [-2, 2] and sols_tr == [sp.Rational(1, 25), 25]
     and sp.simplify(sp.log(xp5, 25) - sp.log(xp5, 5) / 2) == 0
     and all(sp.simplify(sp.log(s_, 5) * sp.log(s_, 25) - 2) == 0 for s_ in sols_tr)
     and all(s_ not in oficiales_subtema for s_ in sols_tr),
     "transferencia: log_5 x · log_25 x = 2 con t = log_5 x: t²/2 = 2 ⇒ t = ±2 ⇒ x = 25 o x = 1/25 (distintas de oficiales)",
     en=[("respuestas", r"Dominio: $x > 0$; sea $t = \log_5 x$"),
         ("respuestas", r"$\log_{25} x = \log_{5^2} x = \dfrac{1}{2}\log_5 x = \dfrac{t}{2}$"),
         ("respuestas", r"t \cdot \dfrac{t}{2} = 2 \iff t^2 = 4 \iff t = \pm 2"),
         ("respuestas", "$t = 2$ da $x = 5^2 = 25$"),
         ("respuestas", r"Comprobación: $\log_5 25 \cdot \log_{25} 25 = 2 \cdot 1 = 2$")])
V.ok(sp.log(sp.Rational(1, 25), 5) == -2 and sp.log(sp.Rational(1, 25), 25) == -1
     and sp.Rational(1, 25) > 0 and sp.Rational(1, 25) != 25,
     "transferencia, «Si se obtuvo x = 25 solamente»: x = 1/25 > 0 también cumple, pues (-2)(-1) = 2",
     en=None)

# =============================================================================================
# 4. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
import csv  # noqa: E402
import math  # noqa: E402
from sympy.calculus.util import continuous_domain  # noqa: E402

filas = {r_["id"]: r_ for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
R = sp.S.Reals
u_, = V.simbolos("u_")
xq = sp.Symbol("xq", positive=True)

# La gemela conserva la propiedad del oficial: dos bases con b2 = b1^2 y una solución entera
V.ok(4 == 2**2 and 9 == 3**2 and sol_gem == [18] and sol_gem[0].is_integer,
     "gemela conserva la propiedad: bases 2 y 4 = 2² (como 3 y 9 = 3²) y solución entera x = 18")

# --- Combinada (d): √(2 log_9 x + 6) = log_3 x  (unificar bases + radical con restricción de signo)
V.ok(continuous_domain(sp.log(x, 9), x, R) == sp.Interval.open(0, sp.oo) and continuous_domain(sp.log(x, 3), x, R) == sp.Interval.open(0, sp.oo),
     "combinada: el dominio de log_9 x y de log_3 x es x > 0",
     en=("respuestas:combinada", "Dominio: $x > 0$"))
V.ok(sp.simplify(2 * sp.log(xq, 9) - sp.log(xq, 3)) == 0,
     "combinada: 2 log_9 x = log_3 x (log_{3²} x = ½ log_3 x)",
     en=("respuestas:combinada", r"2\log_9 x = 2 \cdot \dfrac{1}{2}\log_3 x = \log_3 x"))
rad = sp.solveset(sp.sqrt(u_ + 6) - u_, u_, R)
cuad_u = sp.solveset(u_**2 - u_ - 6, u_, R)
V.ok(rad == sp.FiniteSet(3) and cuad_u == sp.FiniteSet(3, -2) and rad == sp.FiniteSet(*[r_ for r_ in cuad_u if r_ >= 0]),
     "combinada: √(u + 6) = u ⇔ u + 6 = u² y u ≥ 0 (conjunto solución {3})",
     en=("respuestas:combinada", r"\sqrt{u + 6} = u \iff u + 6 = u^2"))
V.ok(sp.expand((u_ - 3) * (u_ + 2) - (u_**2 - u_ - 6)) == 0,
     "combinada: u² − u − 6 = (u − 3)(u + 2)",
     en=("respuestas:combinada", r"u^2 - u - 6 = 0 \iff (u - 3)(u + 2) = 0"))
V.ok(cuad_u == sp.FiniteSet(3, -2), "combinada: raíces u = 3 y u = −2",
     en=("respuestas:combinada", "Raíces: $u = 3$ y $u = -2$"))
V.ok(-2 < 0 and sp.sqrt(-2 + 6) == 2 == -(-2) and sp.sqrt(-2 + 6) != -2,
     "combinada: u = −2 < 0 no cumple u ≥ 0 (√(−2 + 6) = 2 = −u)",
     en=("respuestas:combinada", "$u = -2 < 0$ no cumple"))
V.ok(sp.simplify(sp.log(27, 3) - 3) == 0 and 3**3 == 27 and sp.Integer(27) > 0,
     "combinada: log_3 x = 3 ⇔ x = 27 > 0",
     en=("respuestas:combinada", r"\log_3 x = 3 \iff x = 3^3 = 27"))
V.ok(sp.simplify(2 * sp.log(27, 9) + 6 - 9) == 0 and sp.simplify(sp.log(27, 9) - sp.Rational(3, 2)) == 0 and sp.sqrt(9) == 3 and sp.simplify(sp.log(27, 3) - 3) == 0,
     "combinada: comprobación en x = 27: 2 log_9 27 + 6 = 9 y √9 = 3 = log_3 27",
     en=("respuestas:combinada", "Comprobación: $2\\log_9 27 + 6"))


# La solución es única: barrido numérico (independiente del cambio de variable) de los ceros de √(2 log_9 x + 6) − log_3 x
def _g(xv):
    return math.sqrt(2 * math.log(xv, 9) + 6) - math.log(xv, 3)


_malla = [9.0**(-3) * (1 + 1e-9) * 1.002**k_ for k_ in range(0, 6000)]
_cambios = [_malla[i_] for i_ in range(len(_malla) - 1) if _g(_malla[i_]) * _g(_malla[i_ + 1]) < 0]
V.ok(len(_cambios) == 1 and abs(_cambios[0] - 27) < 0.1 and sp.simplify(sp.sqrt(2 * sp.log(27, 9) + 6) - sp.log(27, 3)) == 0,
     "combinada: el barrido numérico de √(2 log_9 x + 6) − log_3 x encuentra un único cero, x ≈ 27")
V.ok(sp.sqrt(2 * sp.log(sp.Rational(1, 9), 9) + 6) == 2 and sp.log(sp.Rational(1, 9), 3) == -2 and 2 != -2,
     "combinada, «Si se obtuvo x = 27 y x = 1/9»: en x = 1/9 el lado izquierdo es 2 y el derecho −2")

# --- Inversa (e): log_3 a − log_9 75 = 1/2 ⇒ a = 15; log_b 6 − log_{b²} 12 = 1/2 ⇒ b = 3
a_pos = sp.Symbol("a_pos", positive=True)
w_ = sp.Symbol("w_", real=True)
V.ok(sp.simplify(sp.log(a_pos, 3) - sp.log(a_pos**2, 9)) == 0 and sp.simplify(sp.log(sp.sqrt(9), 9) - sp.Rational(1, 2)) == 0
     and sp.sqrt(9) == 3,
     "inversa: log_3 a = log_{3²} a² = log_9 a² y 1/2 = log_9 3",
     en=("respuestas:inversa", r"$\log_3 a = \log_{3^2} a^2 = \log_9 a^2$"))
V.ok(sp.simplify(sp.log(a_pos**2, 9) - sp.log(75, 9) - sp.log(a_pos**2 / 75, 9)) == 0
     and sp.solve(sp.Eq(sp.log(a_pos, 3) - sp.log(75, 9), sp.Rational(1, 2)), a_pos) == [15],
     "inversa: log_9 a² − log_9 75 = log_9(a²/75) y la ecuación log_3 a − log_9 75 = 1/2 tiene la única solución a = 15",
     en=("respuestas:inversa", r"\log_9 a^2 - \log_9 75 = \log_9 3 \iff \log_9\dfrac{a^2}{75} = \log_9 3"))
V.ok(sorted(sp.solve(sp.Eq(w_**2 / 75, 3), w_)) == [-15, 15],
     "inversa: a²/75 = 3 ⇔ a² = 225 ⇔ a = ±15",
     en=("respuestas:inversa", r"\dfrac{a^2}{75} = 3 \iff a^2 = 225 \iff a = \pm 15"))
V.ok(sp.solve(sp.Eq(sp.log(a_pos, 3) - sp.log(75, 9), sp.Rational(1, 2)), a_pos) == [15]
     and 15 > 0 > -15 and sp.im(sp.log(-15, 3)) != 0,
     "inversa: con a > 0 queda a = 15; a = −15 queda fuera del dominio (log_3(−15) no es real)",
     en=("respuestas:inversa", "Con $a > 0$: $a = 15$"))
V.ok(sp.simplify(sp.log(15, 3) - sp.log(75, 9) - sp.Rational(1, 2)) == 0 and sp.simplify(sp.log(75, 9) - sp.log(sp.sqrt(75), 3)) == 0
     and sp.sqrt(75) == 5 * sp.sqrt(3) and sp.simplify(sp.Integer(15) / (5 * sp.sqrt(3)) - sp.sqrt(3)) == 0
     and sp.simplify(sp.log(sp.sqrt(3), 3) - sp.Rational(1, 2)) == 0,
     "inversa: comprobación log_3 15 − log_9 75 = log_3 √3 = 1/2",
     en=[("respuestas:inversa", r"\log_3 15 - \log_3\sqrt{75}"), ("respuestas:inversa", r"= \log_3\dfrac{15}{5\sqrt{3}} = \log_3\sqrt{3}")])
V.ok(continuous_domain(sp.log(x, 3), x, R) == sp.Interval.open(0, sp.oo),
     "inversa: el dominio de log_3 a es a > 0",
     en=("respuestas:inversa", "(1) Dominio: $a > 0$"))
bq = sp.Symbol("bq", positive=True)
V.ok(all(sp.simplify(sp.log(6, bv) - sp.log(36, bv**2)) == 0 for bv in (sp.Integer(2), sp.Integer(3), sp.Rational(1, 5), sp.Integer(7))),
     "inversa (2): log_b 6 = log_{b²} 36 (comprobado con b = 2, 3, 1/5, 7)",
     en=("respuestas:inversa", r"$\log_b 6 = \log_{b^2} 6^2 = \log_{b^2} 36$"))
V.ok(all(sp.simplify(sp.log(36, bv**2) - sp.log(12, bv**2) - sp.log(3, bv**2)) == 0 for bv in (sp.Integer(2), sp.Integer(3), sp.Integer(7))),
     "inversa (2): log_{b²} 36 − log_{b²} 12 = log_{b²} 3",
     en=("respuestas:inversa", r"\log_{b^2} 36 - \log_{b^2} 12 = \log_{b^2}\dfrac{36}{12} = \log_{b^2} 3"))
V.ok(sp.solve(sp.Eq((bq**2)**sp.Rational(1, 2), 3), bq) == [3]
     and sp.solve(sp.Eq(sp.log(6, bq) - sp.log(12, bq**2), sp.Rational(1, 2)), bq) == [3],
     "inversa (2): (b²)^{1/2} = 3 con b > 0 da b = 3, y es la única base con log_b 6 − log_{b²} 12 = 1/2",
     en=("respuestas:inversa", r"\log_{b^2} 3 = \dfrac{1}{2} \iff \bigl(b^2\bigr)^{1/2} = 3 \iff b = 3"))
V.ok(all(bv**2 > 0 and bv**2 != 1 for bv in (sp.Rational(1, 2), sp.Integer(3), sp.Integer(5))),
     "inversa (2): si b > 0 y b ≠ 1, también b² > 0 y b² ≠ 1",
     en=("respuestas:inversa", r"(2) Condiciones: $b > 0$ y $b \neq 1$"))
V.ok(sp.simplify(sp.log(6, 3) - sp.log(12, 9) - sp.Rational(1, 2)) == 0 and sp.simplify(sp.log(6, 3) - sp.log(36, 9)) == 0
     and sp.Integer(9)**sp.Rational(1, 2) == 3,
     "inversa (2): comprobación log_3 6 − log_9 12 = log_9 3 = 1/2",
     en=("respuestas:inversa", r"Comprobación: $\log_3 6 - \log_9 12"))
# Unicidad: para cada c hay exactamente una a > 0, a = √75 · 3^c (se contrasta con SymPy para varios c)
V.ok(all(sp.solve(sp.Eq(sp.log(a_pos, 3) - sp.log(75, 9), cv), a_pos) == [sp.simplify(sp.sqrt(75) * 3**cv)]
         for cv in (sp.Integer(-2), -sp.Rational(1, 2), sp.Integer(0), sp.Rational(1, 2), sp.Integer(3)))
     and sp.simplify(sp.sqrt(75) * 3**sp.Rational(-1, 2) - 5) == 0 and sp.simplify(sp.sqrt(75) * 3**sp.Rational(1, 2) - 15) == 0,
     "inversa (1): para cada c hay una única a > 0, a = √75 · 3^c (c = 1/2 da 15)")
V.ok(-15 < 0 and sp.im(sp.log(-15, 3)) != 0,
     "inversa, «Si se obtuvo a = ±15»: log_3(−15) no existe en R")
V.ok(sp.simplify(sp.log(6, 9) - sp.log(12, 81) - sp.log(3, 81)) == 0 and sp.simplify(sp.log(3, 81) - sp.Rational(1, 4)) == 0 and sp.Rational(1, 4) != sp.Rational(1, 2),
     "inversa, «Si se obtuvo b = 9»: log_9 6 − log_81 12 = log_81 3 = 1/4 ≠ 1/2")


# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas, ni es una de ellas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk_) for tk_ in r_["clave"].split("|")) for i_, r_ in filas.items()}
_nuevas = {
    "combinada": {"27"},
    "inversa": {"15", "3"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i_ for i_, cl_ in _claves.items() if set(cl_) == _resp]
    _contenidas = [i_ for i_, cl_ in _claves.items() if len(cl_) > 1 and set(cl_) <= _resp]
    _sueltas = [i_ for i_, cl_ in _claves.items() if len(cl_) == 1 and cl_[0] in _resp]
    V.ok(not _iguales and not _contenidas and not _sueltas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas, está contenida en ellas ni es una de ellas")

V.fin()
