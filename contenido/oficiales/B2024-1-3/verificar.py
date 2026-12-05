"""Verificación de MEXT 2024 · Sección 1 · Pregunta 3 (B2024-1-3).

Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, u, k = V.simbolos("x u k")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
dom = sp.Interval(-sp.pi / 2, sp.pi / 2)
V.ok(sp.simplify(sp.sin(x) * sp.cos(x) - sp.sin(2 * x) / 2) == 0,
     "identidad sin x cos x = (1/2) sin 2x",
     en=("solucion", "Por el ángulo doble"))

sol_u = sp.solveset(sp.sin(u) + sp.Rational(1, 2), u, sp.Interval(-sp.pi, sp.pi))
V.ok(sol_u == sp.FiniteSet(-5 * sp.pi / 6, -sp.pi / 6),
     "en [−π, π], sin u = −1/2 ⇔ u ∈ {−5π/6, −π/6}",
     en=[("solucion", "Transformamos primero el intervalo"),
         ("solucion", "\\dfrac{1}{2}\\sin 2x = -\\dfrac{1}{4}"),
         ("solucion", "Con $u = 2x \\in [-\\pi, \\pi]$"),
         ("solucion", "En $-\\pi \\le 2x \\le \\pi$")])

sols = [-5 * sp.pi / 12, -sp.pi / 12]
V.ok(all(s in dom and sp.simplify(sp.sin(s) * sp.cos(s) + sp.Rational(1, 4)) == 0 for s in sols),
     "x = −5π/12 y x = −π/12 están en [−π/2, π/2] y cumplen sin x cos x = −1/4",
     en=("solucion", "Dividiendo entre $2$:"))

V.clave(sols, orden_libre=True)
V.ok(float(V.fila["puntos"]) == 5 + 5, "5 + 5 puntos = 10 del problema")

# Figura (figuras/solucion.tex)
V.ok(sp.sin(-5 * sp.pi / 6) == -sp.Rational(1, 2) and sp.sin(-sp.pi / 6) == -sp.Rational(1, 2)
     and sp.cos(-5 * sp.pi / 6) == -sp.sqrt(3) / 2 and sp.cos(-sp.pi / 6) == sp.sqrt(3) / 2,
     "figura: cortes de Y = −1/2 con X² + Y² = 1 en (−√3/2, −1/2) y (√3/2, −1/2)")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
# Camino de elevar al cuadrado (solo en prosa): bicuadrada en sin x y cuatro candidatos
s2 = sp.Symbol("s2", real=True)
ec_bic = 16 * s2**2 - 16 * s2 + 1
V.ok(sp.simplify((sp.sin(x) * sp.cos(x))**2 - sp.sin(x)**2 * (1 - sp.sin(x)**2)) == 0
     and sp.expand(16 * sp.sin(x)**2 * (1 - sp.sin(x)**2) - 1 + (16 * sp.sin(x)**4 - 16 * sp.sin(x)**2 + 1)) == 0,
     "elevar al cuadrado: sin²x(1 − sin²x) = 1/16 ⇔ 16 sin⁴x − 16 sin²x + 1 = 0 (bicuadrada en sin x)")
raices_s2 = sp.solve(ec_bic, s2)
V.ok(set(raices_s2) == {(2 - sp.sqrt(3)) / 4, (2 + sp.sqrt(3)) / 4}
     and sp.simplify(sp.sin(-sp.pi / 12)**2 - (2 - sp.sqrt(3)) / 4) == 0
     and sp.simplify(sp.sin(-5 * sp.pi / 12)**2 - (2 + sp.sqrt(3)) / 4) == 0,
     "elevar al cuadrado: sin²x = (2 ± √3)/4 da candidatos ±π/12, ±5π/12; sin x < 0 elige −5π/12 y −π/12")

# Método general: cuadrática en tan x, sin raíces extrañas
T = V.simbolos("T")[0]
V.ok(sp.sin(sp.pi / 2) * sp.cos(sp.pi / 2) == 0 and sp.sin(-sp.pi / 2) * sp.cos(-sp.pi / 2) == 0
     and sp.Rational(0) != -sp.Rational(1, 4)
     and sp.simplify(sp.sin(x) * sp.cos(x) - sp.tan(x) / (1 + sp.tan(x)**2)) == 0,
     "método general: en x = ±π/2 el producto vale 0 ≠ −1/4, y sin x cos x = tan x/(1 + tan²x)",
     en=("solucion", r"$\sin x\cos x = \frac{\sin x\cos x}{\sin^2 x + \cos^2 x}"))
V.ok(sp.simplify(T / (1 + T**2) + sp.Rational(1, 4) - (T**2 + 4 * T + 1) / (4 * (1 + T**2))) == 0
     and sp.expand(4 * T + (1 + T**2)) == T**2 + 4 * T + 1,
     "método general: tan x/(1 + tan²x) = −1/4 ⇔ tan²x + 4 tan x + 1 = 0 (1 + tan²x ≠ 0)",
     en=("solucion", r"$\frac{\tan x}{1 + \tan^2 x} = -\frac{1}{4} \iff"))
raices_T = sp.solve(T**2 + 4 * T + 1, T)
V.ok(set(raices_T) == {-2 + sp.sqrt(3), -2 - sp.sqrt(3)}
     and set((-4 + s_ * sp.sqrt(16 - 4)) / 2 for s_ in (1, -1)) == set(raices_T),
     "método general: tan x = (−4 ± √(16 − 4))/2 = −2 ± √3",
     en=("solucion", r"\tan x = \frac{-4 \pm \sqrt{16 - 4}}{2}"))
V.ok(sp.simplify(sp.tan(-sp.pi / 12) - (-2 + sp.sqrt(3))) == 0
     and sp.simplify(sp.tan(-5 * sp.pi / 12) - (-2 - sp.sqrt(3))) == 0
     and sp.simplify(sp.tan(sp.pi / 12) - (2 - sp.sqrt(3))) == 0
     and sp.simplify(sp.tan(5 * sp.pi / 12) - (2 + sp.sqrt(3))) == 0
     and all(-sp.pi / 2 < s_ < sp.pi / 2 for s_ in (-sp.pi / 12, -5 * sp.pi / 12))
     and sp.solveset(sp.tan(x) - (-2 + sp.sqrt(3)), x, sp.Interval.open(-sp.pi / 2, sp.pi / 2)) == sp.FiniteSet(-sp.pi / 12)
     and sp.solveset(sp.tan(x) - (-2 - sp.sqrt(3)), x, sp.Interval.open(-sp.pi / 2, sp.pi / 2)) == sp.FiniteSet(-5 * sp.pi / 12),
     "método general: tan x = −2 + √3 ⇒ x = −π/12 y tan x = −2 − √3 ⇒ x = −5π/12 en (−π/2, π/2)",
     en=("solucion", r"la tangente es inyectiva e impar"))

V.ok(all(sp.simplify(1 - 2 * (2 + s_ * sp.sqrt(3)) / 4 + s_ * sp.sqrt(3) / 2) == 0 for s_ in (1, -1)),
     "elevar al cuadrado: cos 2x = 1 − 2 sin²x = 1 − (2 ± √3)/2 = ∓√3/2 (vuelve al ángulo doble)")
cand = [-5 * sp.pi / 12, 5 * sp.pi / 12, -sp.pi / 12, sp.pi / 12]
V.ok(all(-sp.pi <= 2 * c_ <= sp.pi for c_ in cand)
     and sp.solveset(sp.cos(u) + sp.sqrt(3) / 2, u, sp.Interval(-sp.pi, sp.pi)) == sp.FiniteSet(-5 * sp.pi / 6, 5 * sp.pi / 6)
     and sp.solveset(sp.cos(u) - sp.sqrt(3) / 2, u, sp.Interval(-sp.pi, sp.pi)) == sp.FiniteSet(-sp.pi / 6, sp.pi / 6)
     and [c_ for c_ in cand if sp.simplify(sp.sin(c_) * sp.cos(c_) + sp.Rational(1, 4)) == 0] == [-5 * sp.pi / 12, -sp.pi / 12]
     and all(sp.sin(c_) > 0 for c_ in (5 * sp.pi / 12, sp.pi / 12)),
     "elevar al cuadrado: cuatro candidatos ±5π/12, ±π/12; el signo de sin x descarta los dos positivos")

# Alcance del método de la tangente: los x con cos x = 0 se comprueban aparte
a_, b_, c_h, d_ = V.simbolos("a_ b_ c_h d_")
hom = a_ * sp.sin(x)**2 + b_ * sp.sin(x) * sp.cos(x) + c_h * sp.cos(x)**2 - d_
V.ok(all(sp.simplify(hom.subs(x, x0) - (a_ - d_)) == 0 for x0 in (sp.pi / 2, -sp.pi / 2))
     and sp.simplify(hom.subs(x, sp.atan(T)) * (1 + T**2)
                     - ((a_ - d_) * T**2 + b_ * T + (c_h - d_))) == 0,
     "alcance: en cos x = 0 la ecuación se reduce a a = d; con cos x ≠ 0 equivale a (a − d)t² + bt + (c − d) = 0, t = tan x")
V.ok(sp.solveset(sp.sin(x) * sp.cos(x), x, dom) == sp.FiniteSet(-sp.pi / 2, 0, sp.pi / 2)
     and sp.solveset(sp.tan(x), x, sp.Interval.open(-sp.pi / 2, sp.pi / 2)) == sp.FiniteSet(0),
     "alcance: sin x cos x = 0 en [−π/2, π/2] tiene −π/2, 0, π/2; la tangente solo da x = 0")

# Trampa: detección previa por el signo y extremos abiertos
V.ok(all(sp.cos(t_) >= 0 for t_ in (-sp.pi / 2, -sp.pi / 3, 0, sp.pi / 3, sp.pi / 2))
     and sp.cos(-sp.pi / 2) == 0 and sp.sin(-sp.pi / 2) * sp.cos(-sp.pi / 2) != -sp.Rational(1, 4)
     and all(sp.sin(s_) < 0 and sp.cos(s_) > 0 and -sp.pi / 2 < s_ < 0 for s_ in sols)
     and -sp.Rational(6, 12) * sp.pi < -sp.Rational(5, 12) * sp.pi < -sp.Rational(1, 12) * sp.pi < 0,
     "trampa: cos x ≥ 0 en el intervalo y producto < 0 ⇒ sin x < 0 y x ∈ (−π/2, 0); −6π/12 < −5π/12 < −π/12 < 0")
V.ok(all(sp.sin(c_) > 0 and sp.cos(c_) < 0 for c_ in (7 * sp.pi / 12, 11 * sp.pi / 12))
     and all(sp.simplify(sp.sin(c_) * sp.cos(c_) + sp.Rational(1, 4)) == 0 for c_ in (7 * sp.pi / 12, 11 * sp.pi / 12)),
     "trampa: 7π/12 y 11π/12 cumplen sin x cos x = −1/4 pero fuera del intervalo, con sin x > 0")

# Citas de la Discusión y de «Lo que te llevas» contra datos/problemas.csv
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(r"\sin 3x" in r_csv["B2018-1-4"]["enunciado"] and sp.Rational(5, 18) * sp.pi * 3 == 5 * sp.pi / 6
     and r"\dfrac{1}{2}" in r_csv["B2018-1-4"]["clave"],
     "cita B2018-1-4: u = 3x recorre [5π/6, 2π] (máx 1/2, mín −1)")
V.ok(r"\sin x + \cos x" in r_csv["B2019-1-5"]["enunciado"] and r"\sqrt{2}" in r_csv["B2019-1-5"]["clave"]
     and -sp.pi / 2 + sp.pi / 4 == -sp.pi / 4 and sp.pi / 2 + sp.pi / 4 == 3 * sp.pi / 4
     and sp.simplify(sp.sin(x) + sp.cos(x) - sp.sqrt(2) * sp.sin(x + sp.pi / 4)) == 0,
     "cita B2019-1-5: u = x + π/4 recorre [−π/4, 3π/4] (máx √2, mín −1)")
V.ok(r"2\cos x - \sqrt{3} < 0" in r_csv["B2017-1-2"]["enunciado"] and r"\dfrac{11}{6}" in r_csv["B2017-1-2"]["clave"],
     "cita B2017-1-2: lectura de cos x = √3/2 en la circunferencia unitaria, en [0, 2π)")
V.ok(r"\sin\theta" in r_csv["B2014-1-1"]["enunciado"] and r"\cos\theta" in r_csv["B2014-1-1"]["enunciado"]
     and r"\dfrac{\sqrt{2}}{4}" in r_csv["B2014-1-1"]["clave"]
     and sp.simplify((sp.sin(x) + sp.cos(x))**2 - 1 - 2 * sp.sin(x) * sp.cos(x)) == 0,
     "cita B2014-1-1: (sin θ + cos θ)² = 1 + 2 sin θ cos θ con la suma y el producto de las raíces (clave √2/4)")
V.ok(r"(2 - \sqrt{3})x" in r_csv["B2020-1-5"]["enunciado"] and sp.simplify(sp.tan(sp.pi / 12) - (2 - sp.sqrt(3))) == 0,
     "cita B2020-1-5: tan(π/12) = 2 − √3")

# Transferencia: rectángulo en la semicircunferencia de radio 2 (vértices (±2cos x, 2sin x))
V.ok(2 * (2 * sp.cos(x)) == 4 * sp.cos(x) and 2 * sp.sin(x) == 2 * sp.sin(x)
     and sp.simplify((2 * sp.cos(x))**2 + (2 * sp.sin(x))**2 - 4) == 0,
     "transferencia: vértices (±2cos x, 2sin x) sobre la circunferencia de radio 2; base 4cos x, altura 2sin x")

# Trampa
V.ok(7 * sp.pi / 12 > sp.pi / 2 and 11 * sp.pi / 12 > sp.pi / 2,
     "trampa: 7π/12 y 11π/12 caen fuera de [−π/2, π/2]")

# =============================================================================================
# 3. Prácticas (practica.tex) y respuestas (respuestas.tex)
# =============================================================================================
# Gemela: sin x cos x = √2/4 en [-π/2, π/2] -> π/8, 3π/8
sol_g = sp.solveset(sp.sin(u) - sp.sqrt(2) / 2, u, sp.Interval(-sp.pi, sp.pi))
V.ok(sol_g == sp.FiniteSet(sp.pi / 4, 3 * sp.pi / 4),
     "gemela: en [−π, π], sin 2x = 1/√2 ⇔ 2x ∈ {π/4, 3π/4}",
     en=[("respuestas", "-\\dfrac{\\pi}{2} \\le x \\le \\dfrac{\\pi}{2} \\iff -\\pi \\le 2x \\le \\pi"),
         ("respuestas", "\\dfrac{1}{2}\\sin 2x = \\dfrac{\\sqrt{2}}{4}"),
         ("respuestas", "En $[-\\pi, \\pi]$, los ángulos")])
V.ok(all(s in dom and sp.simplify(sp.sin(s) * sp.cos(s) - sp.sqrt(2) / 4) == 0
         for s in (sp.pi / 8, 3 * sp.pi / 8)),
     "gemela: x = π/8 y x = 3π/8 cumplen sin x cos x = √2/4 en [−π/2, π/2]",
     en=("respuestas", "Dividiendo entre $2$: $x = \\dfrac{\\pi}{8}$"))

# Variación: cos^2 x - sin^2 x = 1/2 en [π/2, 3π/2] -> 5π/6, 7π/6
sol_v = sp.solveset(sp.cos(u) - sp.Rational(1, 2), u, sp.Interval(sp.pi, 3 * sp.pi))
V.ok(sol_v == sp.FiniteSet(5 * sp.pi / 3, 7 * sp.pi / 3),
     "variación: en [π, 3π], cos 2x = 1/2 ⇔ 2x ∈ {5π/3, 7π/3}",
     en=[("respuestas", "\\dfrac{\\pi}{2} \\le x \\le \\dfrac{3\\pi}{2} \\iff \\pi \\le 2x \\le 3\\pi"),
         ("respuestas", "\\cos^2 x - \\sin^2 x = \\cos 2x = \\dfrac{1}{2}"),
         ("respuestas", "En $[\\pi, 3\\pi]$")])
dom_v = sp.Interval(sp.pi / 2, 3 * sp.pi / 2)
V.ok(all(s in dom_v and sp.simplify(sp.cos(s)**2 - sp.sin(s)**2 - sp.Rational(1, 2)) == 0
         for s in (5 * sp.pi / 6, 7 * sp.pi / 6)),
     "variación: x = 5π/6 y x = 7π/6 cumplen cos²x − sin²x = 1/2 en [π/2, 3π/2]",
     en=("respuestas", "Dividiendo entre $2$: $x = \\dfrac{5\\pi}{6}$"))

# Transferencia: área 4 sin 2x = 2 en (0, π/2) -> π/12, 5π/12
sol_t = sp.solveset(sp.sin(u) - sp.Rational(1, 2), u, sp.Interval.open(0, sp.pi))
V.ok(sol_t == sp.FiniteSet(sp.pi / 6, 5 * sp.pi / 6),
     "transferencia: en (0, π), sin 2x = 1/2 ⇔ 2x ∈ {π/6, 5π/6}",
     en=[("respuestas", "0 < x < \\dfrac{\\pi}{2} \\iff 0 < 2x < \\pi"),
         ("respuestas", "4\\sin 2x = 2 \\iff \\sin 2x = \\dfrac{1}{2}"),
         ("respuestas", "En $(0, \\pi)$")])
V.ok(sp.simplify(4 * sp.cos(x) * 2 * sp.sin(x) - 4 * sp.sin(2 * x)) == 0,
     "transferencia: A(x) = (4cos x)(2sin x) = 4 sin 2x",
     en=("respuestas", "A(x) = (4\\cos x)(2\\sin x)"))
dom_t = sp.Interval.open(0, sp.pi / 2)
V.ok(all(s in dom_t and sp.simplify(8 * sp.sin(s) * sp.cos(s) - 2) == 0
         for s in (sp.pi / 12, 5 * sp.pi / 12)),
     "transferencia: x = π/12 y x = 5π/12 dan área 2 en (0, π/2)",
     en=("respuestas", "Dividiendo entre $2$: $x = \\dfrac{\\pi}{12}$"))

# Sin repetir respuestas oficiales de TRI.*
oficiales_tri = {
    sp.sqrt(2), sp.sqrt(2) / 4, sp.Integer(2), sp.pi / 3, sp.Rational(40, 9),
    sp.Rational(15, 4), sp.pi / 6, sp.Rational(1, 6), sp.Rational(11, 6),
    -sp.pi / 12, -5 * sp.pi / 12, sp.Integer(-1), sp.Rational(1, 2), sp.Integer(6),
    sp.sqrt(3), sp.sqrt(3) / 2,
}
V.ok({sp.pi / 8, 3 * sp.pi / 8, 5 * sp.pi / 6, 7 * sp.pi / 6, sp.pi / 12, 5 * sp.pi / 12}.isdisjoint(oficiales_tri),
     "ninguna práctica repite la respuesta de un oficial de trigonometría")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial, casilla_de_algun_oficial  # noqa: E402
from sympy.calculus.util import function_range  # noqa: E402

r2, r3 = sp.sqrt(2), sp.sqrt(3)
cz = lambda e: abs(sp.N(e, 40)) < sp.Float(10)**-30  # noqa: E731  (cero numérico con 40 cifras)


def menor(a_, b_):
    """a_ < b_ de forma exacta salvo empates: la diferencia se calcula con 50 cifras y un empate cuenta como «no menor»."""
    d_ = sp.N(a_ - b_, 50)
    return d_ < 0 and abs(d_) > sp.Float(10)**-40


# La gemela conserva la propiedad de los números del oficial (ESTANDAR §4.5): |k| < 1/2 y 2x recorre un periodo completo [−π, π]
# (dos soluciones)
dom_g = sp.Interval(-sp.pi / 2, sp.pi / 2)
sol_gem = sp.solveset(sp.sin(2 * x) - r2 / 2, x, dom_g)
V.ok(r2 / 4 < sp.Rational(1, 2) and sol_gem == sp.FiniteSet(sp.pi / 8, 3 * sp.pi / 8)
     and 2 * dom_g.start == -sp.pi and 2 * dom_g.end == sp.pi,
     "gemela: conserva la propiedad del oficial, |k| = √2/4 < 1/2 con 2x recorriendo [−π, π] y dos soluciones, π/8 y 3π/8")

# ---------------------------------------------------------------------------------------------
# Combinada: sin x cos x < −√2/4 en [0, 2π] (TRI.DOBLE con TRI.ECTRI)
# ---------------------------------------------------------------------------------------------
dom_c = sp.Interval(0, 2 * sp.pi)
lap1 = sp.solveset(sp.sin(u) < -r2 / 2, u, sp.Interval(0, 2 * sp.pi))                      # primera vuelta; la segunda es la misma desplazada 2π
arco_u = sp.Union(sp.Interval.open(5 * sp.pi / 4, 7 * sp.pi / 4), sp.Interval.open(13 * sp.pi / 4, 15 * sp.pi / 4))
arco_x = sp.Union(sp.Interval.open(5 * sp.pi / 8, 7 * sp.pi / 8), sp.Interval.open(13 * sp.pi / 8, 15 * sp.pi / 8))
V.ok(sp.solveset(0 <= 2 * x, x, sp.S.Reals) == sp.Interval(0, sp.oo)
     and sp.solveset(2 * x <= 4 * sp.pi, x, sp.S.Reals) == sp.Interval(-sp.oo, 2 * sp.pi)
     and all((0 <= p_ <= 2 * sp.pi) == (0 <= 2 * p_ <= 4 * sp.pi) for p_ in (-sp.pi, 0, sp.pi, 2 * sp.pi, 3 * sp.pi)),
     "combinada: 0 ≤ x ≤ 2π ⇔ 0 ≤ 2x ≤ 4π (dos vueltas de u = 2x)",
     en=("respuestas:combinada", r"\M{0 \le x \le 2\pi \iff 0 \le 2x \le 4\pi}"))
V.ok(sp.solveset(sp.Rational(1, 2) * sp.sin(2 * x) + r2 / 4 < 0, x, sp.Interval(0, 2 * sp.pi)) == sp.solveset(sp.sin(2 * x) + r2 / 2 < 0, x, sp.Interval(0, 2 * sp.pi))
     and sp.expand(2 * (sp.Rational(1, 2) * u + r2 / 4) - (u + r2 / 2)) == 0,
     "combinada: (1/2) sin 2x < −√2/4 ⇔ sin 2x < −√2/2 (multiplicar por 2)",
     en=("respuestas:combinada", r"\M{\dfrac{1}{2}\sin 2x < -\dfrac{\sqrt{2}}{4} \iff \sin 2x < -\dfrac{\sqrt{2}}{2}}"))
V.ok(sp.sin(5 * sp.pi / 4) == -r2 / 2 and sp.sin(7 * sp.pi / 4) == -r2 / 2
     and sp.solveset(sp.Eq(sp.sin(u), -r2 / 2), u, sp.Interval(0, 2 * sp.pi)) == sp.FiniteSet(5 * sp.pi / 4, 7 * sp.pi / 4),
     "combinada: sin u = −√2/2 en la primera vuelta ⇔ u ∈ {5π/4, 7π/4} (III y IV cuadrantes)",
     en=("respuestas:combinada", r"Con $u = 2x \in [0, 4\pi]$, la recta"))
V.ok(lap1 == sp.Interval.open(5 * sp.pi / 4, 7 * sp.pi / 4) and sp.simplify(sp.sin(u + 2 * sp.pi) - sp.sin(u)) == 0
     and all(menor(sp.sin(sp.Rational(j, 8) * sp.pi), -r2 / 2) == arco_u.contains(sp.Rational(j, 8) * sp.pi) for j in range(33)),
     "combinada: sin u < −√2/2 en [0, 4π] ⇔ u ∈ (5π/4, 7π/4) ∪ (13π/4, 15π/4)",
     en=("respuestas:combinada", r"El arco abierto con $Y < -\frac{\sqrt{2}}{2}$ es"))
V.ok(5 * sp.pi / 4 + 2 * sp.pi == 13 * sp.pi / 4 and 7 * sp.pi / 4 + 2 * sp.pi == 15 * sp.pi / 4 and 15 * sp.pi / 4 < 4 * sp.pi
     and sp.Interval.open(13 * sp.pi / 4, 15 * sp.pi / 4).is_subset(sp.Interval(0, 4 * sp.pi)),
     "combinada: la segunda vuelta suma 2π a los extremos: (13π/4, 15π/4), dentro de [0, 4π]",
     en=("respuestas:combinada", r"En la segunda vuelta, sumando $2\pi$:"))
puntos = [sp.Rational(j, 24) * sp.pi for j in range(49)]               # múltiplos de π/24 en [0, 2π], con los extremos de los arcos
V.ok(all(menor(sp.sin(p_) * sp.cos(p_), -r2 / 4) == arco_x.contains(p_) for p_ in puntos)
     and sp.Rational(1, 2) * 5 * sp.pi / 4 == 5 * sp.pi / 8 and sp.Rational(1, 2) * 7 * sp.pi / 4 == 7 * sp.pi / 8
     and sp.Rational(1, 2) * 13 * sp.pi / 4 == 13 * sp.pi / 8 and sp.Rational(1, 2) * 15 * sp.pi / 4 == 15 * sp.pi / 8,
     "combinada: x = u/2 da (5π/8, 7π/8) ∪ (13π/8, 15π/8), comprobado sobre la desigualdad original en los 49 múltiplos de π/24 de [0, 2π]",
     en=("respuestas:combinada", r"Dividiendo entre $2$: \M{\dfrac{5\pi}{8} < x < \dfrac{7\pi}{8}}"))
V.ok(sp.sin(3 * sp.pi / 4) * sp.cos(3 * sp.pi / 4) == -sp.Rational(1, 2) and -sp.Rational(1, 2) < -r2 / 4
     and sp.sin(sp.pi) * sp.cos(sp.pi) == 0 and not 0 < -r2 / 4 and arco_x.contains(3 * sp.pi / 4) and not arco_x.contains(sp.pi),
     "combinada, comprobación: en x = 3π/4, sin x cos x = −1/2 < −√2/4 (dentro del arco); en x = π vale 0 (fuera)",
     en=("respuestas:combinada", r"Comprobación: $x = \frac{3\pi}{4}$ da"))
V.ok(5 * sp.pi / 8 + sp.pi == 13 * sp.pi / 8 and 7 * sp.pi / 8 + sp.pi == 15 * sp.pi / 8
     and sp.simplify(sp.sin(x + sp.pi) * sp.cos(x + sp.pi) - sp.sin(x) * sp.cos(x)) == 0,
     "combinada: sin x cos x tiene periodo π, y el segundo arco es el primero desplazado π (5π/8 + π = 13π/8, 7π/8 + π = 15π/8)")
V.ok(sp.sin(3 * sp.pi / 2) * sp.cos(3 * sp.pi / 2) == 0 and not menor(sp.Integer(0), -r2 / 4)
     and not all(menor(sp.sin(p_) * sp.cos(p_), -r2 / 4) for p_ in (5 * sp.pi / 4 + sp.Rational(j, 24) * sp.pi for j in range(0, 13)))
     and all(menor(sp.sin(p_) * sp.cos(p_), -r2 / 4) for p_ in (7 * sp.pi / 4 - sp.pi / 16, 13 * sp.pi / 8 + sp.pi / 16, 3 * sp.pi / 4)),
     "combinada, «Si se obtuvo»: (5π/4, 7π/4) como arco en x falla (en x = 3π/2, sin x cos x = 0), y el segundo arco (13π/8, 15π/8) sí cumple la desigualdad dentro de [0, 2π]")
V.ok(all(not clave_de_algun_oficial(v) for v in (5 * sp.pi / 8, 7 * sp.pi / 8, 13 * sp.pi / 8, 15 * sp.pi / 8)),
     "combinada: sus extremos 5π/8, 7π/8, 13π/8 y 15π/8 no son la clave de ningún oficial de una sola casilla")

# ---------------------------------------------------------------------------------------------
# Inversa: sin x cos x = k en [−π/2, π/2]
# ---------------------------------------------------------------------------------------------
dom_i = sp.Interval(-sp.pi / 2, sp.pi / 2)
k1 = sp.sin(-sp.pi / 6) * sp.cos(-sp.pi / 6)
V.ok(k1 == -r3 / 4 and sp.sin(-sp.pi / 6) == -sp.Rational(1, 2) and sp.cos(-sp.pi / 6) == r3 / 2
     and -sp.Rational(1, 2) * (r3 / 2) == -r3 / 4 and -sp.pi / 6 in dom_i,
     "inversa (1): x = −π/6 da k = sin(−π/6) cos(−π/6) = (−1/2)(√3/2) = −√3/4 (seno impar, coseno par)",
     en=("respuestas:inversa", r"(1) \M{k = \sin\left(-\dfrac{\pi}{6}\right)\cos\left(-\dfrac{\pi}{6}\right)"))
V.ok(sp.simplify(2 * sp.sin(x) * sp.cos(x) - sp.sin(2 * x)) == 0 and sp.Rational(2, 1) * (-r3 / 4) == -r3 / 2
     and sp.solveset(sp.sin(2 * x) + r3 / 2, x, dom_i) == sp.solveset(sp.sin(x) * sp.cos(x) + r3 / 4, x, dom_i)
     and 2 * dom_i.start == -sp.pi and 2 * dom_i.end == sp.pi,
     "inversa (1): sin x cos x = −√3/4 ⇔ sin 2x = −√3/2, con −π ≤ 2x ≤ π",
     en=("respuestas:inversa", r"\M{\sin x\cos x = -\dfrac{\sqrt{3}}{4} \iff \sin 2x = -\dfrac{\sqrt{3}}{2}}"))
V.ok(sp.solveset(sp.sin(u) + r3 / 2, u, sp.Interval(-sp.pi, sp.pi)) == sp.FiniteSet(-sp.pi / 3, -2 * sp.pi / 3)
     and -sp.pi + sp.pi / 3 == -2 * sp.pi / 3 and all(menor(0, sp.sin(sp.Rational(j, 24) * sp.pi)) for j in range(1, 24))
     and sp.sin(sp.pi) == 0 and sp.sin(0) == 0,
     "inversa (1): en [−π, π], sin u = −√3/2 ⇔ u ∈ {−π/3, −2π/3} (IV y III cuadrantes; en (0, π) el seno es positivo)",
     en=("respuestas:inversa", r"En $[-\pi, \pi]$, $\sin 2x = -\frac{\sqrt{3}}{2}$ se cumple en"))
sols_i = sp.solveset(sp.sin(2 * x) + r3 / 2, x, dom_i)
V.ok(sols_i == sp.FiniteSet(-sp.pi / 6, -sp.pi / 3) and sp.Rational(1, 2) * (-sp.pi / 3) == -sp.pi / 6
     and sp.Rational(1, 2) * (-2 * sp.pi / 3) == -sp.pi / 3
     and all(sp.simplify(sp.sin(s_) * sp.cos(s_) + r3 / 4) == 0 for s_ in sols_i)
     and all((sp.simplify(sp.sin(p_) * sp.cos(p_) + r3 / 4) == 0) == (p_ in (-sp.pi / 6, -sp.pi / 3))
             for p_ in [sp.Rational(j, 24) * sp.pi for j in range(-12, 13)]),
     "inversa (1): las soluciones son x = −π/6 y x = −π/3 (comprobado sobre la ecuación original en los 25 múltiplos de π/24 de [−π/2, π/2])",
     en=("respuestas:inversa", r"Dividiendo entre $2$: $x = -\frac{\pi}{6}$ y $x = -\frac{\pi}{3}$"))
V.ok(sp.simplify(sp.sin(-sp.pi / 6) * sp.cos(-sp.pi / 6) + r3 / 4) == 0 and sp.simplify(sp.sin(-sp.pi / 3) * sp.cos(-sp.pi / 3) + r3 / 4) == 0
     and sp.sin(-sp.pi / 3) == -r3 / 2 and sp.cos(-sp.pi / 3) == sp.Rational(1, 2)
     and -sp.pi / 6 - sp.pi / 3 == -sp.pi / 2 and sp.simplify(sp.sin(-sp.pi / 2 - x) * sp.cos(-sp.pi / 2 - x) - sp.sin(x) * sp.cos(x)) == 0,
     "inversa (1), comprobación: sin(−π/3) cos(−π/3) = −√3/4; las soluciones suman −π/2 (la función es simétrica respecto de −π/4: "
     "sin(−π/2 − x) cos(−π/2 − x) = sin x cos x)",
     en=("respuestas:inversa", r"Comprobación: $\sin\left(-\frac{\pi}{3}\right)\cos\left(-\frac{\pi}{3}\right)"))
V.ok(all(not clave_de_algun_oficial(v) and not casilla_de_algun_oficial(v) for v in (-r3 / 4, -sp.pi / 6, -sp.pi / 3)),
     "inversa (1): k = −√3/4 y las soluciones −π/6 y −π/3 no son clave ni casilla de ningún oficial (ESTANDAR §4.5; "
     "π/6 y π/3 lo serían: claves de B2020-1-5 y B2012-1-4)")
V.ok(clave_de_algun_oficial(sp.pi / 6) and clave_de_algun_oficial(sp.pi / 3),
     "control: π/6 y π/3 sí son claves de oficiales, por eso (1) parte de x = −π/6")
f_k = sp.sin(x) * sp.cos(x)
rango = function_range(f_k, x, sp.Interval(sp.pi / 6, sp.pi / 3))
V.ok(rango == sp.Interval(r3 / 4, sp.Rational(1, 2)) and sp.simplify(f_k.subs(x, sp.pi / 6) - r3 / 4) == 0 and sp.simplify(f_k.subs(x, sp.pi / 3) - r3 / 4) == 0
     and sp.simplify(f_k.subs(x, sp.pi / 4) - sp.Rational(1, 2)) == 0 and sp.pi / 4 in sp.Interval(sp.pi / 6, sp.pi / 3)
     and sp.simplify(sp.sin(2 * x) / 2 - f_k) == 0 and sp.Interval(sp.pi / 6, sp.pi / 3).start * 2 == sp.pi / 3 and sp.Interval(sp.pi / 6, sp.pi / 3).end * 2 == 2 * sp.pi / 3,
     "inversa (2): en [π/6, π/3], k = sin x cos x = (1/2) sin 2x con 2x ∈ [π/3, 2π/3] toma los valores de [√3/4, 1/2] (extremos √3/4 y máximo 1/2 en x = π/4)",
     en=("respuestas:inversa", r"(2) Para $x \in \left[\frac{\pi}{6}, \frac{\pi}{3}\right]$"))
r_sin = function_range(sp.sin(u), u, sp.Interval(sp.pi / 3, 2 * sp.pi / 3))
V.ok(r_sin == sp.Interval(r3 / 2, 1) and sp.sin(sp.pi / 3) == sp.sin(2 * sp.pi / 3) == r3 / 2 and sp.sin(sp.pi / 2) == 1
     and sp.cos(sp.Rational(2, 5) * sp.pi) > 0 and sp.cos(sp.Rational(3, 5) * sp.pi) < 0,
     "inversa (2): en [π/3, 2π/3], sin u sube de √3/2 a 1 en u = π/2 (cos > 0 antes, cos < 0 después) y vuelve a bajar a √3/2",
     en=("respuestas:inversa", r"En $\left[\frac{\pi}{3}, \frac{2\pi}{3}\right]$, $\sin u$ sube"))
V.ok(r_sin == sp.Interval(r3 / 2, 1) and sp.Interval(r3 / 2, 1).contains(sp.Rational(9, 10)) and not sp.Interval(r3 / 2, 1).contains(sp.Rational(1, 2))
     and sp.sin(sp.pi - sp.asin(sp.Rational(9, 10))) == sp.Rational(9, 10) and sp.pi / 3 < sp.asin(sp.Rational(9, 10)) < sp.pi / 2,
     "inversa (2): por continuidad sin u toma todos los valores de [√3/2, 1] en [π/3, 2π/3] y ninguno más (por ejemplo 9/10 sí y 1/2 no)",
     en=("respuestas:inversa", r"Por continuidad, $\sin 2x$ toma todos los valores"))
V.ok(sp.Rational(1, 2) * r3 / 2 == r3 / 4 and sp.Rational(1, 2) * 1 == sp.Rational(1, 2) and rango == sp.Interval(r3 / 4, sp.Rational(1, 2)),
     "inversa (2): (1/2)·[√3/2, 1] = [√3/4, 1/2], de modo que √3/4 ≤ k ≤ 1/2",
     en=("respuestas:inversa", r"\M{\dfrac{\sqrt{3}}{4} \le k = \dfrac{1}{2}\sin 2x \le \dfrac{1}{2}}"))
# k admite solución en [π/6, π/3] si y solo si √3/4 ≤ k ≤ 1/2: se contrasta con las soluciones x₁ = arcsin(2k)/2 y x₂ = (π − arcsin(2k))/2 de sin 2x = 2k
muestras = [sp.Rational(-1, 4), 0, sp.Rational(1, 10), sp.Rational(2, 5), sp.Rational(433, 1000), sp.Rational(434, 1000), sp.Rational(9, 20),
            sp.Rational(49, 100), sp.Rational(1, 2), sp.Rational(501, 1000), sp.Rational(3, 5)]
coincide = True
for kk in muestras:
    hay = False
    if abs(2 * kk) <= 1:
        a1 = sp.asin(2 * kk) / 2
        hay = any(sp.pi / 6 <= c_ <= sp.pi / 3 for c_ in (a1, (sp.pi - sp.asin(2 * kk)) / 2) if c_ <= sp.pi / 2)
    coincide &= (hay == (r3 / 4 <= kk <= sp.Rational(1, 2)))
V.ok(coincide,
     "inversa (2): con 11 valores de k (−1/4, 0, …, 0.433 y 0.434 a ambos lados de √3/4 ≈ 0.43301, 1/2, 0.501, 3/5) hay solución en [π/6, π/3] exactamente cuando √3/4 ≤ k ≤ 1/2")
V.ok(sp.solveset(sp.sin(2 * x) - 1, x, dom_i) == sp.FiniteSet(sp.pi / 4)
     and sp.solveset(sp.sin(2 * x) - r3 / 2, x, dom_i) == sp.FiniteSet(sp.pi / 6, sp.pi / 3),
     "inversa (2), comprobación: con k = 1/2 la única solución es x = π/4, y con k = √3/4 son π/6 y π/3",
     en=("respuestas:inversa", r"Comprobación: con $k = \frac{1}{2}$ la solución es"))
V.ok(sp.solveset(sp.sin(2 * x) + r3 / 2, x, dom_i) != sp.FiniteSet(-sp.pi / 6) and -2 * sp.pi / 3 < -sp.pi / 2 and -sp.pi < -2 * sp.pi / 3
     and sp.pi / 4 in sp.Interval(sp.pi / 6, sp.pi / 3) and f_k.subs(x, sp.pi / 4) == sp.Rational(1, 2) and sp.Rational(1, 2) > r3 / 4,
     "inversa, «Si se obtuvo»: (1) sin 2x = −√3/2 tiene también 2x = −2π/3, en el III cuadrante (x = −π/3); "
     "(2) en x = π/4 la función vale 1/2 > √3/4, mayor que sus valores en los extremos")
V.ok(not clave_de_algun_oficial(r3 / 4) and not clave_de_algun_oficial(-r3 / 4),
     "inversa: (2) √3/4 ≤ k ≤ 1/2 es un intervalo; sus extremos y el k = −√3/4 de (1) no son la clave de ningún oficial de una sola casilla")

V.fin()
