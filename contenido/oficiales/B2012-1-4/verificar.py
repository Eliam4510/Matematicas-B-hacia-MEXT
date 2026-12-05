"""Verificación de MEXT 2012 · Sección 1 · Pregunta 4 (B2012-1-4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, theta = V.simbolos("x t theta")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
ec_of = sp.cos(2 * x) + 3 * sp.cos(x) - 1
pol_of = 2 * t**2 + 3 * t - 2
V.ok(sp.trigsimp(ec_of - pol_of.subs(t, sp.cos(x))) == 0,
     "cos 2x + 3 cos x − 1 = 2 cos²x + 3 cos x − 2",
     en=("solucion", "\\Sig{= 2\\cos^2 x + 3\\cos x - 2 = 0}"))
V.ok(sp.expand((2 * t - 1) * (t + 2) - pol_of) == 0,
     "factorización (2t − 1)(t + 2) = 2t² + 3t − 2",
     en=("solucion", "$(2\\cos x - 1)(\\cos x + 2) = 0$"))
raices_t = sp.solve(pol_of, t)
validas_t = [r for r in raices_t if -1 <= r <= 1]
V.ok(set(raices_t) == {sp.Rational(1, 2), -2} and validas_t == [sp.Rational(1, 2)],
     "se descarta t = −2 por |cos x| ≤ 1 y queda cos x = 1/2",
     en=("solucion", "Como $\\lvert\\cos x\\rvert \\le 1$"))
# Unicidad en [0, π]: derivada de cos x es −sin x < 0 en (0, π)
x_sol = sp.acos(validas_t[0])
V.ok(x_sol == sp.pi / 3 and 0 <= x_sol <= sp.pi
     and sp.simplify(ec_of.subs(x, x_sol)) == 0,
     "x = π/3 es única en [0, π] (cos decreciente en [0, π]) y satisface la ecuación",
     en=[("solucion", "En $[0, \\pi]$, $\\cos x$ es estrictamente decreciente"),
         ("solucion", "Comprobación: $\\cos\\dfrac{2\\pi}{3}")])

V.clave([x_sol])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(sp.cos(5 * sp.pi / 3) == sp.Rational(1, 2) and sp.pi / 3 != 5 * sp.pi / 3,
     "discusión: en [0, 2π) hay dos soluciones, π/3 y 5π/3",
     en=[("solucion", "En $[0, \\pi]$, $\\cos x$ toma cada valor"),
         ("solucion", "En $[0, 2\\pi)$, $\\cos x = \\dfrac{1}{2}$ tendría dos soluciones"),
         ("solucion", "2t^2 + 3t - 2 = (2t - 1)(t + 2) = 0")])

# Trampa: 1 − 2cos²x + 3cos x − 1 = 0 da cos x = 0 ⇒ x = π/2, que no satisface la ecuación
V.ok(sp.expand((1 - 2 * t**2) + 3 * t - 1 - (-2 * t**2 + 3 * t)) == 0
     and ec_of.subs(x, sp.pi / 2) == -2 != 0
     and (1 - 2 * sp.cos(0)**2) == -1 != sp.cos(0),
     "Trampa: error de signo da x = π/2 (evalúa −2 ≠ 0); en x = 0, 1 − 2cos²0 = −1 ≠ 1")

# Citas B2015-1-2 y B2024-1-3 contra CSV
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("B2015-1-2" in r_csv and r"\dfrac{15}{4}" in r_csv["B2015-1-2"]["clave"]
     and "B2024-1-3" in r_csv and r"-\dfrac{\pi}{12}" in r_csv["B2024-1-3"]["clave"],
     "citas B2015-1-2 y B2024-1-3 verificadas contra CSV (subtema TRI.DOBLE)")

# B2018-1-2: u = 2^x > 0, 4u² + 3u − 1 = (4u − 1)(u + 1), se descarta u = −1 y queda x = −2
u = V.simbolos("u")[0]
raices_u = sp.solve(4 * u**2 + 3 * u - 1, u)
V.ok("2^{x+2}" in r_csv["B2018-1-2"]["enunciado"] and r_csv["B2018-1-2"]["clave"].strip() == "-2"
     and set(raices_u) == {sp.Rational(1, 4), -1} and [r for r in raices_u if r > 0] == [sp.Rational(1, 4)]
     and sp.log(sp.Rational(1, 4), 2) == -2,
     "cita B2018-1-2: con u = 2^x > 0 se descarta u = −1 y queda u = 1/4, x = −2 (clave −2)")
# B2013-1-1: t = sin x ∈ [−1, 1], f = (2 + t)(5 − t) = −t² + 3t + 10, mínimo 6 en t = −1
f_t = (2 + t) * (5 - t)
V.ok("(2 + \\sin x)(5 - \\sin x)" in r_csv["B2013-1-1"]["enunciado"] and r_csv["B2013-1-1"]["clave"].strip() == "6"
     and sp.expand(f_t + t**2 - 3 * t - 10) == 0
     and sp.minimum(f_t, t, sp.Interval(-1, 1)) == 6,
     "cita B2013-1-1: con t = sin x ∈ [−1, 1], (2 + t)(5 − t) tiene mínimo 6 en t = −1 (clave 6)")

# Método general de la Discusión: fórmula general y solución general de cos x = 1/2
V.ok(set((-3 + s_ * sp.sqrt(9 + 16)) / 4 for s_ in (1, -1)) == {sp.Rational(1, 2), -2},
     "método general: t = (−3 ± √(9 + 16))/4 = (−3 ± 5)/4 ⇒ t ∈ {1/2, −2}",
     en=("solucion", r"t = \dfrac{-3 \pm \sqrt{9 + 16}}{4}"))
kk = sp.Symbol("kk", integer=True)
V.ok(all(sp.simplify(sp.cos(s_ * sp.pi / 3 + 2 * kk * sp.pi) - sp.Rational(1, 2)) == 0 for s_ in (1, -1))
     and not (-1 <= -2 <= 1),
     "método general: cos x = 1/2 ⇔ x = ±π/3 + 2kπ; t = −2 queda fuera de [−1, 1]",
     en=("solucion", r"Con $-1 \le t \le 1$ solo queda"))
# En [0, π]: −π/3 + 2kπ no pertenece (no hay entero en [1/6, 2/3]) y π/3 + 2kπ solo con k = 0
enteros_menos = [k_ for k_ in range(-50, 51) if 0 <= -sp.pi / 3 + 2 * k_ * sp.pi <= sp.pi]
enteros_mas = [k_ for k_ in range(-50, 51) if 0 <= sp.pi / 3 + 2 * k_ * sp.pi <= sp.pi]
V.ok(enteros_menos == [] and enteros_mas == [0]
     and sp.Rational(1, 6) <= sp.Rational(2, 3) and not any(sp.Rational(1, 6) <= k_ <= sp.Rational(2, 3) for k_ in range(-50, 51)),
     "método general: en [0, π], −π/3 + 2kπ no pertenece para ningún k y π/3 + 2kπ solo con k = 0",
     en=("solucion", r"En $[0, \pi]$ solo cumple $x = \dfrac{\pi}{3}$"))

# =============================================================================================
# 3. Prácticas y respuestas (ninguna repite claves oficiales de TRI.DOBLE: π/3, 15/4, -π/12, -5π/12)
# =============================================================================================
oficiales_subtema = {sp.pi / 3, sp.Rational(15, 4), -sp.pi / 12, -5 * sp.pi / 12}

# Gemela: cos 2x − 5 cos x − 2 = 0 en [0, π] ⇒ x = 2π/3
ec_g = sp.cos(2 * x) - 5 * sp.cos(x) - 2
pol_g = 2 * t**2 - 5 * t - 3
V.ok(sp.trigsimp(ec_g - pol_g.subs(t, sp.cos(x))) == 0
     and sp.expand((2 * t + 1) * (t - 3) - pol_g) == 0,
     "gemela: cos 2x − 5 cos x − 2 = (2 cos x + 1)(cos x − 3)",
     en=[("respuestas", "\\Sig{= 2\\cos^2 x - 5\\cos x - 3 = 0}"),
         ("respuestas", "$(2\\cos x + 1)(\\cos x - 3) = 0$")])
x_g = sp.acos(sp.Rational(-1, 2))
V.ok(x_g == 2 * sp.pi / 3 and 0 <= x_g <= sp.pi
     and sp.simplify(ec_g.subs(x, x_g)) == 0
     and x_g not in oficiales_subtema,
     "gemela: x = 2π/3 único en [0, π] y distinto de oficiales",
     en=[("respuestas", "Como $\\lvert\\cos x\\rvert \\le 1$, $\\cos x - 3"),
         ("respuestas", "En $[0, \\pi]$, $\\cos x$ es decreciente")])

# Variación: cos 2x + sin x = 0 en [0, 2π) ⇒ x = π/2, 7π/6, 11π/6 (una raíz de t en el borde del rango y otra interior)
ec_v = sp.cos(2 * x) + sp.sin(x)
pol_v = 2 * t**2 - t - 1
V.ok(sp.trigsimp(ec_v + pol_v.subs(t, sp.sin(x))) == 0
     and sp.expand((2 * t + 1) * (t - 1) - pol_v) == 0,
     "variación: cos 2x + sin x = −(2 sin x + 1)(sin x − 1)",
     en=[("respuestas", r"\Sig{= -2\sin^2 x + \sin x + 1 = 0}"),
         ("respuestas", r"2\sin^2 x - \sin x - 1 = (2\sin x + 1)(\sin x - 1) = 0")])
raices_v = sp.solve(pol_v, t)
V.ok(set(raices_v) == {1, -sp.Rational(1, 2)} and all(-1 <= r_ <= 1 for r_ in raices_v),
     "variación: las dos raíces t = 1 y t = −1/2 están en [−1, 1]; no se descarta ninguna",
     en=("respuestas", "Ambas raíces están en"))
dom_2pi = sp.Interval.Ropen(0, 2 * sp.pi)
sols_v = sp.solveset(sp.sin(x) - 1, x, dom_2pi) | sp.solveset(sp.sin(x) + sp.Rational(1, 2), x, dom_2pi)
esperadas_v = {sp.pi / 2, 7 * sp.pi / 6, 11 * sp.pi / 6}
V.ok(sols_v == sp.FiniteSet(*esperadas_v)
     and all(sp.simplify(ec_v.subs(x, s_)) == 0 for s_ in esperadas_v)
     and esperadas_v.isdisjoint(oficiales_subtema)
     and len(sp.solveset(sp.sin(x) - 1, x, dom_2pi)) == 1,
     "variación: x = π/2, 7π/6, 11π/6 en [0, 2π), distintas de oficiales; sin x = 1 da una sola solución",
     en=("respuestas", r"En $[0, 2\pi)$, $\sin x = 1$ da solo"))
# «Si se obtuvo»: omitir sin x = 1 deja solo 7π/6 y 11π/6, y π/2 sí cumple la ecuación
V.ok(sp.simplify(ec_v.subs(x, sp.pi / 2)) == 0 and 0 <= sp.pi / 2 < 2 * sp.pi and -1 <= 1 <= 1,
     "variación, «Si se obtuvo»: sin x = 1 está en [−1, 1] y x = π/2 cumple la ecuación")

# Transferencia: canalón (fondo 1, alas 1 a ángulo θ); S = (1 + cos θ) sin θ, S' = cos θ + cos 2θ
S_t = (1 + sp.cos(theta)) * sp.sin(theta)
dS = sp.diff(S_t, theta)
V.ok(sp.simplify((1 + (1 + 2 * sp.cos(theta))) / 2 * sp.sin(theta) - S_t) == 0
     and sp.simplify(sp.cos(theta)**2 + sp.sin(theta)**2 - 1) == 0,
     "transferencia: trapecio de bases 1 y 1 + 2cos θ y altura sin θ; S = (1 + cos θ) sin θ",
     en=[("respuestas", r"Bases: $1$ y $1 + 2\cos\theta$"),
         ("respuestas", r"\Ini{S(\theta)}")])
V.ok(sp.simplify(dS - (-sp.sin(theta)**2 + (1 + sp.cos(theta)) * sp.cos(theta))) == 0
     and sp.simplify(dS - (sp.cos(theta) + sp.cos(2 * theta))) == 0
     and sp.simplify(dS - (2 * sp.cos(theta) - 1) * (sp.cos(theta) + 1)) == 0
     and sp.expand((2 * t - 1) * (t + 1) - (2 * t**2 + t - 1)) == 0,
     "transferencia: S' = −sin²θ + (1 + cos θ)cos θ = cos θ + cos 2θ = (2cos θ − 1)(cos θ + 1)",
     en=[("respuestas", r"\Ini{S'(\theta)}"),
         ("respuestas", r"\Sig{= 2\cos^2\theta + \cos\theta - 1")])
dom_t = sp.Interval.open(0, sp.pi / 2)
V.ok(sp.solveset(dS, theta, dom_t) == sp.FiniteSet(sp.pi / 3)
     and set(sp.solve(2 * t**2 + t - 1, t)) == {sp.Rational(1, 2), -1}
     and not (0 < -1 < 1),
     "transferencia: en (0, π/2), S' = 0 solo en θ = π/3; t = −1 queda fuera de (0, 1)",
     en=("respuestas", r"el factor $\cos\theta + 1$ es positivo"))
V.ok(dS.subs(theta, sp.pi / 6) > 0 and dS.subs(theta, 5 * sp.pi / 12) < 0
     and all((2 * sp.cos(v) - 1) > 0 for v in (sp.pi / 12, sp.pi / 4))
     and all((2 * sp.cos(v) - 1) < 0 for v in (5 * sp.pi / 12, 7 * sp.pi / 16)),
     "transferencia: S' > 0 en (0, π/3) y S' < 0 en (π/3, π/2): máximo en π/3",
     en=("respuestas", "$S' > 0$ en"))
S_max = sp.simplify(S_t.subs(theta, sp.pi / 3))
V.ok(S_max == 3 * sp.sqrt(3) / 4 and sp.maximum(S_t, theta, sp.Interval(0, sp.pi / 2)) == S_max
     and S_max not in oficiales_subtema,
     "transferencia: área máxima S(π/3) = 3√3/4, distinta de las claves oficiales",
     en=("respuestas", r"S\left(\dfrac{\pi}{3}\right)"))
# «Si se obtuvo»: con cos 2θ = 1 − 2cos²θ, cos θ + 1 − 2cos²θ = 0 ⇔ (2t + 1)(t − 1) = 0: t = 1 o −1/2, ninguno en (0, 1)
V.ok(sp.expand(-(t + 1 - 2 * t**2) - (2 * t + 1) * (t - 1)) == 0
     and set(sp.solve(2 * t**2 - t - 1, t)) == {1, -sp.Rational(1, 2)}
     and not any(0 < r_ < 1 for r_ in (1, -sp.Rational(1, 2))),
     "transferencia, «Si se obtuvo»: la forma invertida da cos θ = 1 o −1/2, ninguno en (0, 1)")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d), inversa (e) e intención (f)
# =============================================================================================
import re  # noqa: E402


def _celda(tok):
    """Casilla de una clave del CSV como expresión de sympy (o la cadena si no es una expresión)."""
    tt_ = tok.strip().replace(" ", "").replace(r"\dfrac", r"\frac")
    for _ in range(4):
        tt_ = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", tt_)
        tt_ = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", tt_)
    tt_ = tt_.replace(r"\pi", "pi").replace(r"\cdot", "*").replace("^", "**").replace("{", "(").replace("}", ")")
    tt_ = re.sub(r"(\d)(sqrt|pi)", r"\1*\2", tt_)
    tt_ = re.sub(r"\)(\d|sqrt|pi|\()", r")*\1", tt_)
    try:
        return sp.nsimplify(sp.sympify(tt_))
    except Exception:
        return tok.strip()


claves_num = {i_: [_celda(c_) for c_ in r_["clave"].split("|")] for i_, r_ in r_csv.items()}


def repite_clave(valores):
    """Oficiales cuya clave tiene exactamente estas casillas (mismo conjunto de valores)."""
    mios = {sp.nsimplify(v_) for v_ in valores}
    return [i_ for i_, cl_ in claves_num.items() if set(cl_) == mios]


c_, a_ = V.simbolos("c_ a_")
dom_pi = sp.Interval(0, sp.pi)
f_ = lambda s_: 2 * s_**2 - 1  # noqa: E731

# --- Combinada: TRI.DOBLE (f(cos x) = cos 2x) + ALG.COMP (f∘f)
V.ok(sp.trigsimp(f_(sp.cos(x)) - sp.cos(2 * x)) == 0,
     "combinada (1): f(cos x) = 2cos²x − 1 = cos 2x",
     en=("respuestas:combinada", r"(1) \M{f(\cos x) = 2\cos^2 x - 1 = \cos 2x}"))
V.ok(sp.simplify(sp.expand_trig(f_(sp.cos(2 * x)) - sp.cos(4 * x))) == 0
     and sp.expand(sp.expand_trig(sp.cos(4 * x)) - f_(f_(sp.cos(x)))) == 0
     and sp.trigsimp(f_(sp.cos(2 * x)) - 2 * sp.cos(2 * x)**2 + 1) == 0,
     "combinada (1): f(f(cos x)) = f(cos 2x) = 2cos²2x − 1 = cos 4x",
     en=("respuestas:combinada", r"\M{f(f(\cos x)) = f(\cos 2x)"))
pts_fijos = sorted(sp.solve(sp.Eq(f_(c_), c_), c_))
V.ok(pts_fijos == [-sp.Rational(1, 2), 1] and sp.factor(2 * c_**2 - c_ - 1) == (c_ - 1) * (2 * c_ + 1)
     and sp.expand(f_(c_) - c_ - (2 * c_**2 - c_ - 1)) == 0
     and all(sp.simplify(f_(f_(tv_)) - f_(tv_)) == 0 for tv_ in (-1, -sp.Rational(1, 2), sp.Rational(1, 2), 1))
     and sp.simplify(f_(f_(t)) - f_(t) - (f_(c_) - c_).subs(c_, f_(t))) == 0,
     "combinada (2): con c = f(t), f(f(t)) = f(t) es f(c) = c, es decir, 2c² − c − 1 = (2c + 1)(c − 1) = 0, c = −1/2 o 1",
     en=[("respuestas:combinada", r"(2) Con $c = f(t)$"),
         ("respuestas:combinada", r"\M{2c^2 - c - 1 = (2c + 1)(c - 1) = 0")])
t_sol = sorted(sp.solve(sp.Eq(f_(f_(t)), f_(t)), t))
V.ok(sorted(sp.solve(sp.Eq(f_(t), 1), t)) == [-1, 1] and sp.expand(2 * t**2 - 1 - 1 - (2 * t**2 - 2)) == 0,
     "combinada (2): f(t) = 1 ⇔ 2t² = 2 ⇔ t = ±1",
     en=("respuestas:combinada", r"$f(t) = 1 \iff 2t^2 = 2"))
V.ok(sorted(sp.solve(sp.Eq(f_(t), -sp.Rational(1, 2)), t)) == [-sp.Rational(1, 2), sp.Rational(1, 2)]
     and sp.expand(2 * t**2 - 1 + sp.Rational(1, 2) - (2 * t**2 - sp.Rational(1, 2))) == 0,
     "combinada (2): f(t) = −1/2 ⇔ 2t² = 1/2 ⇔ t = ±1/2",
     en=("respuestas:combinada", r"$f(t) = -\dfrac{1}{2} \iff 2t^2 = \dfrac{1}{2}"))
V.ok(t_sol == [-1, -sp.Rational(1, 2), sp.Rational(1, 2), 1] and all(-1 <= tv_ <= 1 for tv_ in t_sol)
     and len(t_sol) == 4,
     "combinada (2): f(f(t)) = f(t) tiene exactamente cuatro raíces, −1, −1/2, 1/2 y 1, todas en [−1, 1]",
     en=("respuestas:combinada", r"Los cuatro valores, $-1$"))
x_sol4 = sp.solveset(sp.Eq(sp.cos(4 * x), sp.cos(2 * x)), x, dom_pi)
sols4 = [0, sp.pi / 3, 2 * sp.pi / 3, sp.pi]
V.ok(x_sol4 == sp.FiniteSet(*sols4)
     and [sp.cos(s_) for s_ in sols4] == [1, sp.Rational(1, 2), -sp.Rational(1, 2), -1]
     and sorted(t_sol) == sorted(sp.cos(s_) for s_ in sols4)
     and len({sp.cos(s_) for s_ in sols4}) == 4
     and sp.solveset(sp.diff(sp.cos(x), x) < 0, x, sp.Interval.open(0, sp.pi)) == sp.Interval.open(0, sp.pi),
     "combinada (3): cos 4x = cos 2x en [0, π] tiene exactamente las soluciones 0, π/3, 2π/3, π; sus cosenos son los cuatro t de (2)",
     en=[("respuestas:combinada", r"(3) En $[0, \pi]$, $t = \cos x$ toma cada valor"),
         ("respuestas:combinada", r"Por (1), $\cos 4x = \cos 2x \iff"),
         ("respuestas:combinada", r"\M{\cos x = 1,\ \tfrac{1}{2}")])
V.ok(sp.simplify(sp.cos(8 * sp.pi / 3) + sp.Rational(1, 2)) == 0 and sp.simplify(sp.cos(4 * sp.pi / 3) + sp.Rational(1, 2)) == 0
     and sp.Rational(8, 3) == 2 + sp.Rational(2, 3),
     "combinada (3): con x = 2π/3, cos 8π/3 = −1/2 = cos 4π/3",
     en=("respuestas:combinada", r"Comprobación con $x = \dfrac{2\pi}{3}$"))
V.ok(all(sp.cos(4 * s_) == sp.cos(2 * s_) for s_ in (0, sp.pi)) and 0 in x_sol4 and sp.pi in x_sol4
     and f_(f_(1)) == f_(1) == 1 and f_(f_(-1)) == f_(-1) == 1,
     "combinada, «Si se obtuvo»: t = ±1 también cumple f(f(t)) = f(t); x = 0 y x = π son soluciones de cos 4x = cos 2x")
V.ok(repite_clave(t_sol) == [] and repite_clave(sols4) == [],
     "combinada: las respuestas ({−1, −1/2, 1/2, 1} y {0, π/3, 2π/3, π}) no son la clave de ningún oficial")

# --- Inversa: cos 2x + a cos x − 1 = 0 con solución x = 3π/4 ⇒ a = −√2 (única); la otra raíz en cos x es √2
ec_a = sp.cos(2 * x) + a_ * sp.cos(x) - 1
a_sol = sp.solve(ec_a.subs(x, 3 * sp.pi / 4), a_)
V.ok(a_sol == [-sp.sqrt(2)] and sp.cos(3 * sp.pi / 2) == 0 and sp.cos(3 * sp.pi / 4) == -sp.sqrt(2) / 2
     and sp.Poly(ec_a.subs(x, 3 * sp.pi / 4), a_).degree() == 1 and sp.cos(3 * sp.pi / 4) != 0
     and sp.simplify(-2 / sp.sqrt(2) + sp.sqrt(2)) == 0,
     "inversa (1): x = 3π/4 en la ecuación da a·(−√2/2) − 1 = 0, de primer grado en a con coeficiente ≠ 0: único valor a = −2/√2 = −√2",
     en=[("respuestas:inversa", r"(1) \M{\cos\dfrac{3\pi}{2} + a\cos\dfrac{3\pi}{4} - 1 = 0}"),
         ("respuestas:inversa", r"\M{0 + a \cdot \left(-\dfrac{\sqrt{2}}{2}\right) - 1 = 0 \iff"),
         ("respuestas:inversa", r"Es el único valor")])
pol_i = 2 * c_**2 - sp.sqrt(2) * c_ - 2
rs_i = sorted(sp.solve(pol_i, c_))
V.ok(sp.simplify(sp.expand_trig(ec_a.subs(a_, -sp.sqrt(2)) - pol_i.subs(c_, sp.cos(x)))) == 0,
     "inversa (2): con a = −√2 y c = cos x, la ecuación es 2c² − √2 c − 2 = 0",
     en=("respuestas:inversa", r"(2) Con $a = -\sqrt{2}$ y $c = \cos x$"))
V.ok(sp.discriminant(pol_i, c_) == 18 and sp.sqrt(18) == 3 * sp.sqrt(2)
     and set(sp.simplify((sp.sqrt(2) + s_ * 3 * sp.sqrt(2)) / 4) for s_ in (1, -1)) == {sp.sqrt(2), -sp.sqrt(2) / 2}
     and rs_i == [-sp.sqrt(2) / 2, sp.sqrt(2)],
     "inversa (2): D = 2 + 16 = 18, c = (√2 ± 3√2)/4 = √2 o −√2/2",
     en=[("respuestas:inversa", r"$D = (-\sqrt{2})^2 - 4 \cdot 2 \cdot (-2) = 2 + 16 = 18$"),
         ("respuestas:inversa", r"\M{c = \sqrt{2} \quad \text{o} \quad c = -\dfrac{\sqrt{2}}{2}}")])
V.ok(sp.sqrt(2) > 1 and not (-1 <= sp.sqrt(2) <= 1) and -1 <= -sp.sqrt(2) / 2 <= 1
     and sp.solveset(sp.Eq(sp.cos(x), -sp.sqrt(2) / 2), x, dom_pi) == {3 * sp.pi / 4}
     and sp.solveset(ec_a.subs(a_, -sp.sqrt(2)), x, dom_pi) == {3 * sp.pi / 4},
     "inversa (2): √2 queda fuera de [−1, 1] y cos x = −√2/2 solo para x = 3π/4 en [0, π]; es la única solución de la ecuación",
     en=[("respuestas:inversa", r"Como $\lvert\cos x\rvert \le 1$ y $\sqrt{2} > 1$, se descarta $c = \sqrt{2}$"),
         ("respuestas:inversa", r"En $[0, \pi]$, $\cos x = -\dfrac{\sqrt{2}}{2}$ solo para")])
V.ok(sp.simplify(pol_i.subs(c_, sp.sqrt(2) / 2)) == -2 != 0 and sp.simplify(ec_a.subs({a_: -sp.sqrt(2), x: sp.pi / 4})) == -2
     and sp.simplify(rs_i[0] * rs_i[1] + 1) == 0 and sp.simplify(rs_i[0] + rs_i[1] - sp.sqrt(2) / 2) == 0,
     "inversa, «Si se obtuvo π/4 y 3π/4»: c = √2/2 no es raíz (el producto de las raíces es −1, la otra es √2) y x = π/4 no cumple la ecuación",
     en=("respuestas:inversa", r"Comprobación: el producto de las raíces es $\dfrac{-2}{2} = -1$"))
V.ok(repite_clave([-sp.sqrt(2)]) == [] and repite_clave([-sp.sqrt(2), 3 * sp.pi / 4]) == [] and repite_clave([3 * sp.pi / 4]) == [],
     "inversa: las respuestas (a = −√2, x = 3π/4) no son la clave de ningún oficial")

# --- Intención: D = a² + 16 cuadrado perfecto (como 3² + 16 = 25 en el oficial)
Da = sp.discriminant(2 * c_**2 + a_ * c_ - 2, c_)
V.ok(sp.trigsimp(ec_a - (2 * sp.cos(x)**2 + a_ * sp.cos(x) - 2)) == 0 and sp.expand(Da - (a_**2 + 16)) == 0,
     "intención (1): cos 2x + a cos x − 1 = 2c² + ac − 2 y su discriminante es a² + 16",
     en=[("respuestas:intencion", r"(1) \M{\cos 2x + a\cos x - 1 = 2c^2 + ac - 2}"),
         ("respuestas:intencion", r"Discriminante: \M{D = a^2 - 4 \cdot 2 \cdot (-2) = a^2 + 16}")])
V.ok(all((k_**2 - a2_**2 == 16) == ((k_ - abs(a2_)) * (k_ + abs(a2_)) == 16) for k_ in range(0, 60) for a2_ in range(-60, 60)),
     "intención (1): k² − a² = 16 ⇔ (k − |a|)(k + |a|) = 16 (diferencia de cuadrados)",
     en=("respuestas:intencion", r"$D = k^2$ con $k \ge 0$ entero"))
pares16 = [(d1, 16 // d1) for d1 in range(1, 17) if 16 % d1 == 0 and d1 <= 16 // d1]
mismos = [(d1, d2) for d1, d2 in pares16 if (d1 + d2) % 2 == 0]
V.ok(pares16 == [(1, 16), (2, 8), (4, 4)] and mismos == [(2, 8), (4, 4)] and all((d1 + d2) % 2 == 0 for d1, d2 in mismos)
     and (1 + 16) % 2 == 1,
     "intención (1): factores de 16 con d₁ ≤ d₂: (1,16), (2,8), (4,4); solo (2,8) y (4,4) tienen la misma paridad (suma par)",
     en=[("respuestas:intencion", r"Los factores son enteros positivos de producto 16"),
         ("respuestas:intencion", r"Parejas posibles: $2 \cdot 8$ y $4 \cdot 4$")])
V.ok(all(((d1 + d2) // 2, (d2 - d1) // 2) == kv for (d1, d2), kv in zip(mismos, [(5, 3), (4, 0)])),
     "intención (1): (2, 8) da k = 5 y |a| = 3; (4, 4) da k = 4 y a = 0",
     en=[("respuestas:intencion", r"$k - \lvert a\rvert = 2$ y"),
         ("respuestas:intencion", r"$k - \lvert a\rvert = 4$ y")])
cuadrados = [av_ for av_ in range(-500, 501) if sp.integer_nthroot(av_**2 + 16, 2)[1]]
V.ok(cuadrados == [-3, 0, 3] and [av_**2 + 16 for av_ in cuadrados] == [25, 16, 25] and 3**2 + 16 == 5**2,
     "intención (1): entre −500 y 500, a² + 16 es cuadrado perfecto solo para a = −3, 0, 3 (D = 25, 16, 25; el oficial es a = 3)",
     en=("respuestas:intencion", r"Los enteros buscados son $a = -3$"))
rs3 = sorted(sp.solve(2 * c_**2 + 3 * c_ - 2, c_))
V.ok(rs3 == [-2, sp.Rational(1, 2)] and sp.expand((2 * c_ - 1) * (c_ + 2) - (2 * c_**2 + 3 * c_ - 2)) == 0
     and not (-1 <= -2 <= 1),
     "intención (2): a = 3: 2c² + 3c − 2 = (2c − 1)(c + 2), c = 1/2 o −2 (fuera de [−1, 1])",
     en=("respuestas:intencion", r"$a = 3$: \M{2c^2 + 3c - 2"))
rsm3 = sorted(sp.solve(2 * c_**2 - 3 * c_ - 2, c_))
V.ok(rsm3 == [-sp.Rational(1, 2), 2] and sp.expand((2 * c_ + 1) * (c_ - 2) - (2 * c_**2 - 3 * c_ - 2)) == 0
     and not (-1 <= 2 <= 1),
     "intención (2): a = −3: 2c² − 3c − 2 = (2c + 1)(c − 2), c = −1/2 o 2 (fuera de [−1, 1])",
     en=("respuestas:intencion", r"$a = -3$: \M{2c^2 - 3c - 2"))
n_sol = {av_: len(sp.solveset(ec_a.subs(a_, av_), x, dom_pi)) for av_ in (-3, 0, 3)}
V.ok(n_sol == {-3: 1, 0: 2, 3: 1}
     and sp.solveset(ec_a.subs(a_, 3), x, dom_pi) == {sp.pi / 3}
     and sp.solveset(ec_a.subs(a_, -3), x, dom_pi) == {2 * sp.pi / 3}
     and sp.solveset(ec_a.subs(a_, 0), x, dom_pi) == {0, sp.pi},
     "intención (2): en [0, π] las soluciones son x = π/3 (a = 3), x = 2π/3 (a = −3) y x = 0, π (a = 0)",
     en=[("respuestas:intencion", r"$\cos x = \dfrac{1}{2}$ con $0 \le x \le \pi$"),
         ("respuestas:intencion", r"$\cos x = -\dfrac{1}{2}$ con $0 \le x \le \pi$"),
         ("respuestas:intencion", r"$\cos x = 1$ da $x = 0$ y $\cos x = -1$ da $x = \pi$")])
V.ok(sp.cos(sp.pi / 3) == sp.Rational(1, 2) and sp.cos(2 * sp.pi / 3) == -sp.Rational(1, 2)
     and sp.solveset(sp.Eq(sp.cos(x), sp.Rational(1, 2)), x, dom_pi) == {sp.pi / 3}
     and sp.solveset(sp.Eq(sp.cos(x), -sp.Rational(1, 2)), x, dom_pi) == {2 * sp.pi / 3},
     "intención (2): cos x = 1/2 y cos x = −1/2 tienen una sola solución en [0, π]: π/3 y 2π/3 (cos decreciente)")
V.ok(sorted(sp.solve(2 * c_**2 - 2, c_)) == [-1, 1] and all(-1 <= r_ <= 1 for r_ in (-1, 1)),
     "intención (2): a = 0: 2c² − 2 = 0 ⇔ c = ±1, ambas en [−1, 1]",
     en=("respuestas:intencion", r"$a = 0$: \M{2c^2 - 2 = 0"))
# Producto de las raíces −1 para todo a: con a ≠ 0 solo una raíz está en [−1, 1]; con a = 0 las dos
V.ok(sp.simplify(sp.prod(sp.solve(2 * c_**2 + a_ * c_ - 2, c_)) + 1) == 0
     and all(sum(1 for r_ in sp.solve(2 * c_**2 + av_ * c_ - 2, c_) if -1 <= r_ <= 1) == (2 if av_ == 0 else 1)
             for av_ in range(-40, 41)),
     "intención (2): el producto de las raíces es −1 para todo a; para a entero entre −40 y 40, a ≠ 0 deja exactamente una raíz en [−1, 1] y a = 0 deja dos",
     en=("respuestas:intencion", r"El producto de las raíces es $\dfrac{-2}{2} = -1$ para todo $a$"))
notables = {sp.cos(sp.Rational(kv_, nv_) * sp.pi) for nv_ in (1, 2, 3, 4, 5, 6, 8, 10, 12) for kv_ in range(0, nv_ + 1)}
c1 = (sp.sqrt(17) - 1) / 4
V.ok(Da.subs(a_, 1) == 17 and sp.integer_nthroot(17, 2)[1] is False
     and len(sp.solveset(ec_a.subs(a_, 1), x, dom_pi)) == 1 and 0 < float(c1) < 1 and -1 > float((-1 - sp.sqrt(17)) / 4)
     and all(sp.simplify(c1 - nv_) != 0 for nv_ in notables),
     "intención (2), a = 1: D = 1 + 16 = 17 no es cuadrado perfecto; c = (−1 ± √17)/4, solo (√17 − 1)/4 ≈ 0.781 está en [−1, 1] "
     "(la otra ≈ −1.281); una solución en [0, π], cuyo coseno no es el de ningún múltiplo entero de π/n (n = 1, 2, 3, 4, 5, 6, 8, 10, 12)",
     en=[("respuestas:intencion", r"$a = 1$: $D = 1 + 16 = 17$"),
         ("respuestas:intencion", r"Solo $\dfrac{\sqrt{17} - 1}{4} \approx 0.781$")])
x1_ = sp.acos(c1)
V.ok(abs(float(x1_) - 0.675) < 5e-4 and abs(float(x1_ * 180 / sp.pi) - 38.7) < 0.05 and not c1.is_rational
     and sp.solveset(ec_a.subs(a_, 1), x, dom_pi) != sp.EmptySet
     and all(abs(sp.N(xs_ - x1_, 30)) < sp.Float("1e-20", 30) for xs_ in sp.solveset(ec_a.subs(a_, 1), x, dom_pi)),
     "intención (2), a = 1: la solución es x = arccos((√17 − 1)/4) ≈ 0.675 ≈ 38.7°, con coseno irracional",
     en=("respuestas:intencion", r"Una solución, $x = \arccos\dfrac{\sqrt{17} - 1}{4}"))
V.ok(Da.subs(a_, 0) == 16 == 4**2 and n_sol[0] == 2,
     "intención, «Si se obtuvo a = 3 y a = −3 solamente»: a = 0 también da cuadrado perfecto (D = 16) y dos soluciones")
V.ok(repite_clave([-3, 0, 3]) == [] and repite_clave([sp.pi / 3, 2 * sp.pi / 3, 0, sp.pi]) == []
     and repite_clave([2 * sp.pi / 3]) == [] and repite_clave([0, sp.pi]) == [],
     "intención: las respuestas (a = −3, 0, 3; x = π/3, 2π/3, 0 y π) no son la clave de ningún oficial "
     "(x = π/3 con a = 3 es la del propio oficial)")


# --- Gemela: propiedad del oficial (discriminante cuadrado perfecto; una raíz dentro de [−1, 1] y la otra fuera)
D_gem = sp.discriminant(pol_g, t)
V.ok(D_gem == 49 == 7**2 and sorted(sp.solve(pol_g, t)) == [-sp.Rational(1, 2), 3]
     and [r_ for r_ in sp.solve(pol_g, t) if -1 <= r_ <= 1] == [-sp.Rational(1, 2)] and 3 > 1,
     "gemela conserva la propiedad: D = 25 + 24 = 49 = 7² (cuadrado perfecto, como 25 en el oficial), raíces −1/2 (dentro de [−1, 1]) y 3 (fuera)")

V.fin()
