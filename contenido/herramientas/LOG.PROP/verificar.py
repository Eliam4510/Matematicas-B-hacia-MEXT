"""Verificación de la Herramienta «Propiedades de los logaritmos» (LOG.PROP).

Los renglones de la demostración son equivalencias con letras (b, u, v, x, y, r): se cubren con
símbolos positivos (b > 0, x > 0, y > 0) y con una malla exhaustiva de valores. Se comprueban
también las hipótesis del Resultado (con contraejemplos), la cita de «Cuándo sirve» y los tres
ejemplos de «Cuándo no sirve» (que son ejemplos de verdad: la propiedad no los resuelve).

Uso:  python contenido/herramientas/LOG.PROP/verificar.py
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")
bp, xp, yp, up, vp = sp.symbols("bp xp yp up vp", positive=True)
r, t = sp.symbols("r t", real=True)
R = sp.S.Reals


def cero(expr):
    """expr = 0 exactamente (simplificación) o con 40 cifras."""
    return abs(sp.N(expr, 50)) < sp.Float("1e-35")


# =============================================================================================
# Resultado y demostración
# =============================================================================================
# Malla: bases b ≠ 1, x e y positivos y exponentes r reales
bases = [sp.S(2), sp.S(3), sp.S(10), sp.Rational(1, 2), sp.Rational(3, 2), sp.S(7)]
vals = [sp.Rational(1, 3), sp.Rational(1, 2), sp.S(1), sp.S(2), sp.S(5), sp.S(9), sp.Rational(25, 4)]
rs = [sp.S(-3), -sp.Rational(1, 2), sp.S(0), sp.Rational(1, 2), sp.S(2), sp.S(3)]
V.ok(all(cero(sp.log(xv * yv, bv) - (sp.log(xv, bv) + sp.log(yv, bv))) for bv in bases for xv in vals for yv in vals),
     "producto: log_b(xy) = log_b x + log_b y (6 bases, 49 pares x, y > 0)")
V.ok(all(cero(sp.log(xv / yv, bv) - (sp.log(xv, bv) - sp.log(yv, bv))) for bv in bases for xv in vals for yv in vals),
     "cociente: log_b(x/y) = log_b x − log_b y (6 bases, 49 pares x, y > 0)")
V.ok(all(cero(sp.log(xv**rv, bv) - rv * sp.log(xv, bv)) for bv in bases for xv in vals for rv in rs),
     "potencia: log_b x^r = r log_b x (6 bases, 7 valores de x > 0, 6 exponentes r)")
V.ok(all(cero(sp.log(bv, bv) - 1) and cero(sp.log(1, bv)) and cero(bv**sp.log(xv, bv) - xv)
         for bv in bases for xv in vals),
     "log_b b = 1, log_b 1 = 0 y b^(log_b x) = x (6 bases, 7 valores de x > 0)")
V.ok(sp.simplify(sp.expand_log(sp.log(xp * yp, bp), force=True) - (sp.log(xp, bp) + sp.log(yp, bp))) == 0
     and sp.simplify(sp.expand_log(sp.log(xp / yp, bp), force=True) - (sp.log(xp, bp) - sp.log(yp, bp))) == 0
     and sp.simplify(sp.expand_log(sp.log(xp**r, bp), force=True) - r * sp.log(xp, bp)) == 0
     and sp.simplify(bp**sp.log(xp, bp) - xp) == 0,
     "las cuatro identidades como identidades simbólicas con b, x, y > 0 y r real")
# Demostración, renglón a renglón
V.ok(sp.simplify(bp**up * bp**vp - bp**(up + vp)) == 0 and sp.simplify(sp.log(bp**(up + vp), bp) - (up + vp)) == 0
     and all(cero(sp.log(bv**tv, bv) - tv) for bv in bases for tv in rs),
     "demostración: b^u b^v = b^(u+v) y log_b b^t = t (t ↦ b^t es inyectiva si b ≠ 1)",
     en=[("herramienta", "$xy = b^u b^v = b^{u + v}$"),
         ("herramienta", "Sean $u = \\log_b x$ y $v = \\log_b y$")])
V.ok(sp.simplify(bp**up / bp**vp - bp**(up - vp)) == 0 and sp.simplify(sp.log(bp**(up - vp), bp) - (up - vp)) == 0,
     "demostración: b^u / b^v = b^(u−v)", en=("herramienta", "$\\dfrac{x}{y} = \\dfrac{b^u}{b^v} = b^{u - v}$"))
V.ok(sp.simplify((bp**up)**r - bp**(up * r)) == 0 and sp.simplify(sp.log(bp**(up * r), bp) - up * r) == 0,
     "demostración: (b^u)^r = b^(ur) y log_b b^(ur) = ru", en=("herramienta", "$x^r = (b^u)^r = b^{ur}$"))
V.ok(all(bv**1 == bv and bv**0 == 1 for bv in bases) and sp.log(2, 2) == 1 and sp.log(1, 2) == 0,
     "demostración: b¹ = b y b⁰ = 1, de donde log_b b = 1 y log_b 1 = 0", en=("herramienta", "$\\log_b b = 1$ y $\\log_b 1 = 0$"))
V.ok(sp.simplify(bp**sp.log(xp, bp) - xp) == 0, "demostración: b^(log_b x) = b^u = x",
     en=("herramienta", "$b^{\\log_b x} = b^u = x$"))
# La inyectividad de t ↦ b^t exige b ≠ 1: con b = 1 todos los exponentes dan 1
V.ok(1**2 == 1**5 and 2**2 != 2**5, "b ≠ 1 es necesario: 1² = 1⁵ (no inyectiva), pero 2² ≠ 2⁵")

# Hipótesis: x, y > 0 es esencial (contraejemplos)
V.ok(sp.log((-2) * (-8), 2) == 4 and sp.log(-2, 2).has(sp.I) and sp.log(-8, 2).has(sp.I),
     "hipótesis: con x = −2 e y = −8, log₂(xy) = log₂ 16 = 4 existe, pero log₂(−2) y log₂(−8) no son reales")
V.ok(sp.log((-4)**2, 2) == 4 and 2 * sp.log(sp.Abs(-4), 2) == 4 and sp.log(-4, 2).has(sp.I),
     "hipótesis: log₂(−4)² = 4 = 2 log₂|−4|, mientras que 2 log₂(−4) no es real")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
V.ok(cero(sp.log(10, 10) - (sp.log(2, 10) + sp.log(5, 10))) and sp.log(10, 10) == 1,
     "cuándo sirve: log₁₀ 2 + log₁₀ 5 = log₁₀ 10 = 1")
V.ok(all(cero(bv**(-sp.log(uv, bv)) - 1 / uv) and cero(bv**sp.log(uv, bv) - uv) for bv in bases for uv in vals),
     "cuándo sirve: b^(log_b u) = u y b^(−log_b u) = 1/u (6 bases, 7 valores de u > 0)")
probs = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
p15 = probs["B2015-1-3"]
V.ok("2^{y}" in p15["enunciado"] and "\\log_{2}" in p15["enunciado"] and p15["respuesta_oficial"].strip() == "2",
     "cita: en MEXT 2015 · Sección 1 · Pregunta 3 el exponente es un logaritmo de la misma base, 2^y con y = log₂(…) (clave 2)")
V.ok(sp.expand((x + sp.sqrt(x**2 + 1)) * (sp.sqrt(x**2 + 1) - x)) == 1,
     "cita: en ese problema 2^(−y) = 1/2^y es el recíproco de x + √(x² + 1)")

# =============================================================================================
# Cuándo no sirve  (el texto de herramienta.tex trae estos tres ejemplos)
# =============================================================================================
V.ok(sp.log(1 + 3, 2) == 2 and sp.log(1, 2) + sp.log(3, 2) == sp.log(3, 2) and sp.log(3, 2) != 2
     and abs(sp.N(sp.log(3, 2), 6) - sp.Float("1.58496", 6)) < 1e-4 and sp.N(sp.log(3, 2)) < 1.585,
     "no sirve (1): log₂(1 + 3) = 2 pero log₂ 1 + log₂ 3 = log₂ 3 ≈ 1.58 ≠ 2: no hay propiedad para la suma en el argumento")
# Operaciones entre logaritmos: no hay propiedad (contraejemplos), y el cociente es log_y x
V.ok(sp.log(8, 2)**2 == 9 and sp.log(8**2, 2) == 6 and sp.log(8, 2)**2 != sp.log(8**2, 2),
     "no sirve (1b): (log₂ 8)² = 9 pero log₂ 8² = 6: el cuadrado de un logaritmo no es log₂ x²")
V.ok(sp.log(4, 2) * sp.log(8, 2) == 6 and sp.log(32, 2) == 5
     and sp.log(8, 2) / sp.log(4, 2) == sp.Rational(3, 2) and sp.log(2, 2) == 1
     and cero(sp.log(8, 2) / sp.log(4, 2) - sp.log(8, 4)),
     "no sirve (1b): log₂4 · log₂8 = 6 ≠ log₂32 = 5 y log₂8 / log₂4 = 3/2 = log₄ 8 ≠ log₂ 2 = 1 (el cociente es log_y x)")
V.ok(all(cero(sp.log(xv, bv) / sp.log(yv, bv) - sp.log(xv, yv)) for bv in bases for xv in vals for yv in vals if yv != 1),
     "no sirve (1b): log_b x / log_b y = log_y x (6 bases, pares con y ≠ 1)")
V.ok(sp.simplify(sp.log(xp, 2) + sp.log(xp, 3) - sp.log(xp, 2) * (1 + sp.log(2) / sp.log(3))) == 0
     and not cero(sp.log(5, 2) + sp.log(5, 3) - sp.log(25, 2)) and not cero(sp.log(5, 2) + sp.log(5, 3) - sp.log(25, 3)),
     "no sirve (2): log₂ x + log₃ x no se reúne en un logaritmo de base 2 ni 3 sin cambiar de base (x = 5)")
sol_prod = sp.solveset(sp.Eq(sp.log(x * (x - 3), 2), 2), x, R)
V.ok(sol_prod == sp.FiniteSet(-1, 4) and all(cero(sp.log(sv * (sv - 3), 2) - 2) for sv in (4, -1)),
     "no sirve (3): la forma reunida log₂(x(x − 3)) = 2 admite x = 4 y x = −1")
cand = sp.solveset(x * (x - 3) - 4, x, R)          # x(x − 3) = 4, es decir, x² − 3x − 4 = 0
V.ok(cand == sp.FiniteSet(-1, 4) and [c for c in cand if c > 0 and c - 3 > 0] == [4]
     and all(cero(sp.log(c * (c - 3), 2) - 2) for c in cand) and not (-1 > 0 and -1 - 3 > 0),
     "no sirve (3): log₂ x + log₂(x − 3) = 2 exige x > 3: solo x = 4; x = −1 deja logaritmos de números negativos")
sol_abs = [c for c in (-1, 4) if cero(sp.log(sp.Abs(c), 2) + sp.log(sp.Abs(c - 3), 2) - 2)]
V.ok(sol_abs == [-1, 4] and not sp.solveset(x * (x - 3) + 4, x, R)
     and sp.discriminant(x**2 - 3 * x + 4, x) == -7,
     "no sirve (3): con valores absolutos, |x(x − 3)| = 4 da x(x − 3) = 4 (x = −1, 4) o x(x − 3) = −4 (sin soluciones reales, D = −7)")
# Separar con valores absolutos no es una equivalencia: |x(x − 3)| = 2 añade x = 1 y x = 2
abs1 = sp.solveset(x * (x - 3) - 2, x, R) | sp.solveset(x * (x - 3) + 2, x, R)
sol1 = sp.solveset(sp.Eq(sp.log(x * (x - 3), 2), 1), x, R)
V.ok(abs1 == sp.FiniteSet(1, 2, sp.Rational(3, 2) - sp.sqrt(17) / 2, sp.Rational(3, 2) + sp.sqrt(17) / 2)
     and sol1 == sp.FiniteSet(sp.Rational(3, 2) - sp.sqrt(17) / 2, sp.Rational(3, 2) + sp.sqrt(17) / 2)
     and all(cero(sp.log(sp.Abs(c), 2) + sp.log(sp.Abs(c - 3), 2) - 1) for c in (1, 2))
     and all(c * (c - 3) < 0 for c in (1, 2)) and abs1 - sol1 == sp.FiniteSet(1, 2),
     "no sirve (4): log₂|x| + log₂|x − 3| = 1 admite x = 1 y x = 2, donde x(x − 3) = −2 < 0 y log₂(x(x − 3)) no existe")
V.ok(all(cero(sp.log(sp.Abs(xv), 2) + sp.log(sp.Abs(yv), 2) - sp.log(sp.Abs(xv * yv), 2))
         for xv in (-3, -1, 2, 5) for yv in (-4, -sp.Rational(1, 2), 3))
     and sp.log((-1) * 2, 2).has(sp.I),
     "no sirve (4): log_b|x| + log_b|y| = log_b|xy|, que solo es log_b(xy) si xy > 0")
# Remisiones de «Cuándo sirve» y «Cuándo no sirve», contra enunciado y clave
p14 = probs["B2014-1-4"]
dom = sp.solve_univariate_inequality(x * (x - 2) < 8, x, relational=False)
V.ok("\\log_2 (x - 2)" in p14["enunciado"] and "\\log_2 x" in p14["enunciado"]
     and dom == sp.Interval.open(-2, 4) and dom.intersect(sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 4)
     and "① 2" in p14["respuesta_oficial"] and "② 4" in p14["respuesta_oficial"],
     "cita: MEXT 2014 · Sección 1 · Pregunta 4 reúne log₂ x + log₂(x − 2); sin el dominio x > 2 saldría −2 < x < 4 (clave 2, 4)")
p06, p16, p07 = probs["B2006-1-3"], probs["B2016-1-1"], probs["B2007-1-3"]
V.ok("(\\log_2 x)^2" in p06["enunciado"] and "\\log_4 x" in p06["enunciado"] and "15}{16" in p06["respuesta_oficial"]
     and cero(sp.log(7, 4) - sp.log(7, 2) / 2),
     "cita: MEXT 2006 · Sección 1 · Pregunta 3 tiene (log₂ x)² y log₄ x = ½ log₂ x: polinomio en t = log₂ x (clave 15/16)")
V.ok("\\log_{9} x" in p16["enunciado"] and "\\log_{3} 6" in p16["enunciado"] and p16["respuesta_oficial"].strip() == "12"
     and sp.solve(sp.Eq(sp.log(6, 3) - sp.Symbol("t") / 2, sp.Rational(1, 2)), sp.Symbol("t"))[0].equals(sp.log(12, 3)),
     "cita: MEXT 2016 · Sección 1 · Pregunta 1 tiene log₉ x = ½ log₃ x: ecuación lineal en t = log₃ x (clave 12)")
V.ok("\\log_2 3" in p07["enunciado"] and p07["respuesta_oficial"].strip() == "1",
     "cita: en MEXT 2007 · Sección 1 · Pregunta 3 aparece el primo 3 en base 2 y se cancela (clave 1)")
# «Cuándo sirve» (2): la reducción a log₁₀ 2 y log₁₀ 5 vale solo si todos los primos son los de la base;
# un primo ajeno (el 3 en base 10, o en base 2) no se reduce y se trata aparte
V.ok(set(sp.factorint(10)) == {2, 5} and set(sp.factorint(2**3 * 5**2)) <= {2, 5} and set(sp.factorint(6)) == {2, 3}
     and not set(sp.factorint(3)) <= {2, 5} and cero(sp.log(6, 10) - (sp.log(2, 10) + sp.log(3, 10))),
     "cuándo sirve (2): 10 y 200 = 2³·5² solo tienen los primos de la base; el 3 es un primo ajeno a la base (su factorización no usa solo 2 y 5) y log₁₀ 6 = log₁₀ 2 + log₁₀ 3")
# Corolario log_{b^k} x = (1/k) log_b x, con k ≠ 0
ks = [sp.S(-2), -sp.Rational(1, 2), sp.Rational(1, 3), sp.S(2), sp.S(3)]
V.ok(all(cero(sp.log(xv, bv**kv) - sp.log(xv, bv) / kv) for bv in bases for xv in vals for kv in ks)
     and all(bv**kv > 0 and bv**kv != 1 for bv in bases for kv in ks),
     "corolario: log_{b^k} x = (1/k) log_b x (6 bases, 7 valores de x, 5 valores de k ≠ 0; b^k > 0 y b^k ≠ 1)")
wp = sp.Symbol("wp", real=True)
kp = sp.Symbol("kp", nonzero=True, real=True)
V.ok(sp.simplify((bp**kp)**wp - bp**(kp * wp)) == 0 and sp.simplify(sp.log(bp**(kp * wp), bp) - kp * wp) == 0,
     "demostración: x = (b^k)^w = b^(kw), de donde log_b x = kw (u = kw)",
     en=("herramienta", "Si $w = \\log_{b^k} x$"))
# El texto trae estas cifras (cuándo no sirve no es un renglón F y no admite en=)
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f in texto for f in ("$\\log_2(1 + 3) = 2$", "$\\log_2 1 + \\log_2 3 = \\log_2 3 \\approx 1.58$",
                              "$(\\log_2 8)^2 = 9$", "$\\log_2 8^2 = 6$", "$x = 4$", "$x = -1$",
                              "$x = 1$ y $x = 2$", "\\log_{b^k} x = \\frac{1}{k}\\log_b x",
                              "no es $\\log_b(xy)$", "no es $\\log_b(x/y)$", "(es $\\log_y x$",
                              "no es $\\log_b x^2$", "Escribir $\\log_b\\lvert x \\rvert + \\log_b\\lvert y \\rvert$")),
     "no sirve y corolario: el texto de herramienta.tex trae los ejemplos comprobados arriba")

V.fin()
