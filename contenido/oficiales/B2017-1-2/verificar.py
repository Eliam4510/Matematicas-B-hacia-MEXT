"""Verificación de MEXT 2017 · Sección 1 · Pregunta 2 (B2017-1-2).

Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, a, b = V.simbolos("x t a b")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
dom = sp.Interval.Ropen(0, 2 * sp.pi)
sol_set = sp.solveset(2 * sp.cos(x) - sp.sqrt(3) < 0, x, dom)
esperado = sp.Interval.open(sp.pi / 6, 11 * sp.pi / 6)
V.ok(sol_set == esperado, "2cos x − √3 < 0 en [0, 2π) ⇔ π/6 < x < 11π/6",
     en=[("solucion", "2\\cos x - \\sqrt{3} < 0 \\iff"),
         ("solucion", "La desigualdad estricta")])
V.ok(sp.cos(sp.pi / 6) == sp.sqrt(3) / 2 and sp.cos(11 * sp.pi / 6) == sp.sqrt(3) / 2,
     "cortes con X = √3/2 en [0, 2π): x = π/6 y x = 11π/6",
     en=[("solucion", "En $X^2 + Y^2 = 1$"),
         ("solucion", "En $0 \\le x < 2\\pi$, los cortes")])
V.exento("solucion", "Como $\\pi$ aparece fuera de ambas casillas", "lectura de las casillas del enunciado")

V.clave([sp.Rational(1, 6), sp.Rational(11, 6)])
V.ok(float(V.fila["puntos"]) == 5 + 5, "5 + 5 puntos = 10 del problema")

# Figura (figuras/solucion.tex)
V.ok(abs(float(sp.sqrt(3) / 2) - 0.86603) < 1e-4
     and sp.sin(sp.pi / 6) == sp.Rational(1, 2)
     and sp.sin(11 * sp.pi / 6) == -sp.Rational(1, 2),
     "figura: X = √3/2 ≈ 0.86603, extremos (√3/2, ±1/2) a 30° y 330°")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(2 * sp.cos(sp.pi) - sp.sqrt(3) < 0 and 2 * sp.cos(0) - sp.sqrt(3) > 0,
     "trampa, comprobación: x = π cumple 2cos x − √3 < 0 y x = 0 no la cumple")

# Generalización: casos de cos x < c en [0, 2π) (a > 0, desigualdad estricta), con |c| > 1 y |c| = 1
V.ok(sp.solveset(sp.cos(x) < 1, x, dom) == sp.Interval.open(0, 2 * sp.pi)
     and sp.solveset(sp.cos(x) < 2, x, dom) == dom
     and sp.solveset(sp.cos(x) < -1, x, dom) == sp.EmptySet
     and sp.solveset(sp.cos(x) < -2, x, dom) == sp.EmptySet
     and sp.solveset(sp.cos(x) < sp.Rational(1, 2), x, dom) == sp.Interval.open(sp.pi / 3, 5 * sp.pi / 3),
     "generalización (a > 0): cos x < c en [0, 2π): |c| < 1 un intervalo abierto (θ0, 2π − θ0); c > 1 todo; c = 1 todo salvo x = 0; c ≤ −1 vacío")
# Generalización, |c| < 1: la recta X = c corta la circunferencia en dos puntos, θ0 y 2π − θ0, con θ0 = arccos c en (0, π),
# y la solución de cos x < c es el arco abierto (θ0, 2π − θ0). Se comprueba para c = k/10, k = −9, …, 9 (y para c = √3/2, el caso del examen)
cs = [sp.Rational(k, 10) for k in range(-9, 10)] + [sp.sqrt(3) / 2]
V.ok(all(0 < sp.acos(c) < sp.pi and sp.cos(sp.acos(c)) == c
         and sp.solveset(sp.Eq(sp.cos(x), c), x, dom) == sp.FiniteSet(sp.acos(c), 2 * sp.pi - sp.acos(c))
         and sp.acos(c) != 2 * sp.pi - sp.acos(c)
         and sp.solveset(sp.cos(x) < c, x, dom) == sp.Interval.open(sp.acos(c), 2 * sp.pi - sp.acos(c))
         for c in cs),
     "generalización: para cada |c| < 1 comprobado (c = k/10 con k = −9, …, 9, y c = √3/2) cos x = c tiene dos soluciones θ0 y 2π − θ0 en [0, 2π) y cos x < c es (θ0, 2π − θ0); un muestreo, no una demostración")
# Generalización, |c| = 1: la recta X = c es tangente y toca la circunferencia en un único punto (x = 0 para c = 1, x = π para c = −1)
V.ok(sp.solveset(sp.Eq(sp.cos(x), 1), x, dom) == sp.FiniteSet(0)
     and sp.solveset(sp.Eq(sp.cos(x), -1), x, dom) == sp.FiniteSet(sp.pi),
     "generalización: con |c| = 1 la recta X = c es tangente y toca la circunferencia en un solo punto (x = 0 para c = 1, x = π para c = −1)")
# Generalización con a < 0: cos x > c; los casos tangentes (|c| = 1) excluyen o dejan vacío el punto de tangencia
V.ok(sp.solveset(sp.cos(x) > -1, x, dom) == sp.Union(sp.Interval.Ropen(0, sp.pi), sp.Interval.open(sp.pi, 2 * sp.pi))
     and sp.solveset(sp.cos(x) > 1, x, dom) == sp.EmptySet
     and sp.solveset(sp.cos(x) > 2, x, dom) == sp.EmptySet
     and sp.solveset(sp.cos(x) > -2, x, dom) == dom,
     "generalización (a < 0): cos x > c en [0, 2π): c = −1 todo salvo x = π; c ≥ 1 vacío; c < −1 todo; con |c| = 1 la recta es tangente y el punto de tangencia es la única excepción")

# Generalización: signo de a < 0 (la desigualdad se invierte) y arco que cruza x = 0
sol_neg = sp.solveset(-2 * sp.cos(x) + sp.sqrt(3) < 0, x, dom)
V.ok(sol_neg == sp.Union(sp.Interval.Ropen(0, sp.pi / 6), sp.Interval.open(11 * sp.pi / 6, 2 * sp.pi))
     and sol_neg == sp.solveset(sp.cos(x) > sp.sqrt(3) / 2, x, dom),
     "generalización: con a < 0, −2cos x + √3 < 0 ⇔ cos x > √3/2 ⇔ [0, π/6) ∪ (11π/6, 2π)")

# Argumento compuesto: cos 2x < √3/2 en [0, 2π) con u = 2x ∈ [0, 4π)
w, = V.simbolos("w")
dom_w = sp.Interval.Ropen(0, 4 * sp.pi)
arcos_w = sp.Union(sp.Interval.open(sp.pi / 6, 11 * sp.pi / 6), sp.Interval.open(13 * sp.pi / 6, 23 * sp.pi / 6))
arcos_x = sp.Union(sp.Interval.open(sp.pi / 12, 11 * sp.pi / 12), sp.Interval.open(13 * sp.pi / 12, 23 * sp.pi / 12))
# solveset no recorre varias vueltas: se resuelve la primera, se desplaza 2π y se comprueba por muestreo (en x y en u)
U1 = sp.solveset(sp.cos(w) < sp.sqrt(3) / 2, w, sp.Interval.Ropen(0, 2 * sp.pi))
muestras_w = [sp.Rational(k, 480) * 4 * sp.pi for k in range(480)]
muestras_x = [m / 2 for m in muestras_w]
V.ok(U1 == sp.Interval.open(sp.pi / 6, 11 * sp.pi / 6)
     and all((sp.cos(m) < sp.sqrt(3) / 2) == (m in arcos_w) for m in muestras_w)
     and all((sp.cos(2 * m) < sp.sqrt(3) / 2) == (m in arcos_x) for m in muestras_x)
     and sp.Interval.Ropen(0, 4 * sp.pi) == sp.Interval.Ropen(2 * 0, 2 * (2 * sp.pi))
     and all(sp.cos(e) == sp.sqrt(3) / 2 for e in [sp.pi / 6, 11 * sp.pi / 6, 13 * sp.pi / 6, 23 * sp.pi / 6])
     and all(2 * e1 == e2 for e1, e2 in [(sp.pi / 12, sp.pi / 6), (11 * sp.pi / 12, 11 * sp.pi / 6),
                                         (13 * sp.pi / 12, 13 * sp.pi / 6), (23 * sp.pi / 12, 23 * sp.pi / 6)]),
     "argumento compuesto: cos 2x < √3/2 en [0, 2π) ⇔ x ∈ (π/12, 11π/12) ∪ (13π/12, 23π/12), con u = 2x ∈ [0, 4π)",
     en=[("solucion", r"0 \le x < 2\pi \iff 0 \le u < 4\pi"),
         ("solucion", r"\cos u < \dfrac{\sqrt{3}}{2} \iff"),
         ("solucion", r"\dfrac{\pi}{12} < x < \dfrac{11\pi}{12}")])
# Las remisiones (B2024-1-3, u = 2x en [−π, π]; B2018-1-4, u = 3x en [5π/6, 2π]) no adelantan resultados
V.ok(sp.Interval(-sp.pi / 2, sp.pi / 2).start * 2 == -sp.pi and sp.Interval(sp.Rational(5, 18) * sp.pi, 2 * sp.pi / 3).start * 3 == 5 * sp.pi / 6
     and sp.Interval(sp.Rational(5, 18) * sp.pi, 2 * sp.pi / 3).end * 3 == 2 * sp.pi,
     "remisiones: u = 2x lleva [−π/2, π/2] a [−π, π] (2024 · 1-(3)); u = 3x lleva [5π/18, 2π/3] a [5π/6, 2π], un trozo de vuelta (2018 · 1-(4))")

# Método general: signo por tramos y simetría cos(2π − x) = cos x
g = 2 * sp.cos(x) - sp.sqrt(3)
V.ok(g.subs(x, 0) == 2 - sp.sqrt(3) and g.subs(x, 0) > 0
     and g.subs(x, sp.pi) == -2 - sp.sqrt(3) and g.subs(x, sp.pi) < 0
     and sp.simplify(sp.cos(2 * sp.pi - x) - sp.cos(x)) == 0
     and g.subs(x, 23 * sp.pi / 12) > 0 and g.subs(x, 7 * sp.pi / 4) < 0,
     "método general: g(0) > 0, g(π) < 0 y el tercer tramo tiene el signo del primero (cos(2π − x) = cos x)",
     en=[("solucion", r"\M{2\cos 0 - \sqrt{3} = 2 - \sqrt{3} > 0}"),
         ("solucion", r"\M{2\cos\pi - \sqrt{3} = -2 - \sqrt{3} < 0}")])

# Trampa: confundir cos π/6 con cos π/3 da 1/3 y 5/3 (cortes de X = 1/2); π/3 no es extremo
V.ok(sp.cos(sp.pi / 6) == sp.sqrt(3) / 2 and sp.cos(sp.pi / 3) == sp.Rational(1, 2)
     and sp.cos(5 * sp.pi / 3) == sp.Rational(1, 2)
     and g.subs(x, sp.pi / 3) == 1 - sp.sqrt(3) and g.subs(x, sp.pi / 3) != 0
     and sp.Rational(1, 3) not in (sp.Rational(1, 6), sp.Rational(11, 6)),
     "trampa: π/3 anula 2cos x − 1, no 2cos x − √3 (da 1 − √3 ≠ 0); las casillas 1/3 y 5/3 son erróneas")

# =============================================================================================
# 3. Prácticas (practica.tex) y respuestas (respuestas.tex)
# =============================================================================================
# Gemela: 2cos x + 1 < 0 en [0, 2π) -> 2π/3 < x < 4π/3
sol_g = sp.solveset(2 * sp.cos(x) + 1 < 0, x, dom)
V.ok(sol_g == sp.Interval.open(2 * sp.pi / 3, 4 * sp.pi / 3),
     "gemela: 2cos x + 1 < 0 en [0, 2π) ⇔ 2π/3 < x < 4π/3 (casillas 2/3 y 4/3)",
     en=[("respuestas", "2\\cos x + 1 < 0 \\iff"),
         ("respuestas", "En $0 \\le x < 2\\pi$, $\\cos x = -\\dfrac{1}{2}$"),
         ("respuestas", "La desigualdad $\\cos x < -\\dfrac{1}{2}$")])
V.exento("respuestas", "Con $\\pi$ fuera de ambas casillas", "lectura de las casillas de la gemela")

# Variación: 2sin x + √3 <= 0 en [-π, π) -> [-2π/3, -π/3]
u, = V.simbolos("u")
sol_u = sp.solveset(2 * sp.sin(u - sp.pi) + sp.sqrt(3) <= 0, u, sp.Interval.Ropen(0, 2 * sp.pi))
V.ok(sol_u == sp.Interval(sp.pi / 3, 2 * sp.pi / 3)
     and sp.sin(-2 * sp.pi / 3) == -sp.sqrt(3) / 2
     and sp.sin(-sp.pi / 3) == -sp.sqrt(3) / 2
     and sp.sin(-sp.pi / 2) == -1 < -sp.sqrt(3) / 2,
     "variación: 2sin x + √3 ≤ 0 en [−π, π) ⇔ −2π/3 ≤ x ≤ −π/3",
     en=[("respuestas", "2\\sin x + \\sqrt{3} \\le 0 \\iff"),
         ("respuestas", "En $-\\pi \\le x < \\pi$"),
         ("respuestas", "El arco cerrado")])

# Transferencia: f(t) = t^2 - 2t + √2 cos x > 0 para todo t ∈ ℝ en [0, 2π)
disc4 = sp.expand((-1)**2 - sp.sqrt(2) * sp.cos(x))
sol_t = sp.solveset(disc4 < 0, x, dom)
esp_t = sp.Union(sp.Interval.Ropen(0, sp.pi / 4), sp.Interval.open(7 * sp.pi / 4, 2 * sp.pi))
V.ok(disc4 == 1 - sp.sqrt(2) * sp.cos(x) and sol_t == esp_t,
     "transferencia: D/4 = 1 − √2 cos x < 0 ⇔ cos x > 1/√2 ⇔ [0, π/4) ∪ (7π/4, 2π)",
     en=[("respuestas", "f(t) > 0"),
         ("respuestas", "\\dfrac{D}{4} = (-1)^2 - 1 \\cdot \\sqrt{2}\\cos x"),
         ("respuestas", "1 - \\sqrt{2}\\cos x < 0 \\iff"),
         ("respuestas", "En $0 \\le x < 2\\pi$, $\\cos x = \\dfrac{1}{\\sqrt{2}}$"),
         ("respuestas", "El arco con $X > \\dfrac{1}{\\sqrt{2}}$")])

# Pistas de la transferencia: mínimo f(1) = √2 cos x − 1 > 0 equivale a D/4 < 0, y el arco contiene a x = 0
f = t**2 - 2 * t + sp.sqrt(2) * sp.cos(x)
tmin = sp.solve(sp.diff(f, t), t)[0]
V.ok(tmin == 1 and sp.expand(f.subs(t, 1) - (sp.sqrt(2) * sp.cos(x) - 1)) == 0
     and sp.solveset(sp.sqrt(2) * sp.cos(x) - 1 > 0, x, dom) == esp_t
     and sp.cos(0) > 1 / sp.sqrt(2),
     "pistas de la transferencia: mínimo de f en t = 1 vale √2 cos x − 1 > 0, mismo conjunto que D/4 < 0, y contiene a x = 0")

# Sin repetir respuestas oficiales de TRI.*
oficiales_tri = {
    sp.sqrt(2), sp.sqrt(2) / 4, sp.Integer(2), sp.pi / 3, sp.Rational(40, 9),
    sp.Rational(15, 4), sp.pi / 6, sp.Rational(1, 6), sp.Rational(11, 6),
    -sp.pi / 12, -5 * sp.pi / 12, sp.Integer(-1), sp.Rational(1, 2), sp.Integer(6),
    sp.sqrt(3), sp.sqrt(3) / 2,
}
V.ok({sp.Rational(2, 3), sp.Rational(4, 3), -2 * sp.pi / 3, -sp.pi / 3, sp.pi / 4, 7 * sp.pi / 4}.isdisjoint(oficiales_tri),
     "ninguna práctica repite la respuesta de un oficial de trigonometría")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

# La gemela de este oficial es libre (cos o sin con un valor notable en [0, 2π)): no hay propiedad que conservar.
dom = sp.Interval.Ropen(0, 2 * sp.pi)
malla = [sp.Rational(j, 12) * sp.pi for j in range(24)]                  # múltiplos de π/12 en [0, 2π), con todos los puntos críticos

# ---------------------------------------------------------------------------------------------
# Combinada: |2 sin x − 1| < 1 y ≥ 1 en [0, 2π) (ALG.VABS con TRI.ECTRI)
# ---------------------------------------------------------------------------------------------
s_pos = sp.solveset(sp.sin(x) > 0, x, dom)
s_lt1 = sp.solveset(sp.sin(x) < 1, x, dom)
conj1 = sp.Union(sp.Interval.open(0, sp.pi / 2), sp.Interval.open(sp.pi / 2, sp.pi))
s_le0 = sp.solveset(sp.sin(x) <= 0, x, dom)
s_ge1 = sp.solveset(sp.sin(x) >= 1, x, dom)
conj2 = sp.Union(sp.FiniteSet(0, sp.pi / 2), sp.Interval.Ropen(sp.pi, 2 * sp.pi))
V.ok(sp.expand((2 * sp.sin(x) - 1) + 1 - 2 * sp.sin(x)) == 0 and sp.solveset(-1 < 2 * x - 1, x, sp.S.Reals) == sp.Interval.open(0, sp.oo)
     and sp.solveset(2 * x - 1 < 1, x, sp.S.Reals) == sp.Interval.open(-sp.oo, 1)
     and all((sp.Abs(2 * sp.sin(p_) - 1) < 1) == (-1 < 2 * sp.sin(p_) - 1 < 1) for p_ in malla),
     "combinada (1): |2 sin x − 1| < 1 ⇔ −1 < 2 sin x − 1 < 1 (|A| < B ⇔ −B < A < B), comprobado en los 24 múltiplos de π/12 de [0, 2π)",
     en=("respuestas:combinada", r"(1) \M{\lvert 2\sin x - 1\rvert < 1 \iff -1 < 2\sin x - 1 < 1}"))
V.ok(all((-1 < 2 * sp.sin(p_) - 1 < 1) == (0 < sp.sin(p_) < 1) for p_ in malla)
     and sp.solveset(-1 < 2 * x - 1, x, sp.S.Reals) & sp.solveset(2 * x - 1 < 1, x, sp.S.Reals) == sp.Interval.open(0, 1),
     "combinada (1): −1 < 2 sin x − 1 < 1 ⇔ 0 < 2 sin x < 2 ⇔ 0 < sin x < 1",
     en=[("respuestas:combinada", r"\M{-1 < 2\sin x - 1 < 1 \iff 0 < 2\sin x < 2}"),
         ("respuestas:combinada", r"\M{0 < 2\sin x < 2 \iff 0 < \sin x < 1}")])
V.ok(s_pos == sp.Interval.open(0, sp.pi) and sp.sin(0) == 0 and sp.sin(sp.pi) == 0,
     "combinada (1): en [0, 2π), sin x > 0 ⇔ 0 < x < π (sin 0 = sin π = 0 quedan fuera)",
     en=("respuestas:combinada", r"En $0 \le x < 2\pi$, $\sin x > 0$ equivale"))
V.ok(sp.solveset(sp.Eq(sp.sin(x), 1), x, dom) == sp.FiniteSet(sp.pi / 2) and s_lt1 == dom - sp.FiniteSet(sp.pi / 2),
     "combinada (1): sin x = 1 solo en x = π/2 dentro de [0, 2π), de modo que sin x < 1 lo excluye",
     en=("respuestas:combinada", r"$\sin x < 1$ excluye"))
V.ok(s_pos & s_lt1 == conj1
     and all((sp.Abs(2 * sp.sin(p_) - 1) < 1) == conj1.contains(p_) for p_ in malla)
     and not conj1.contains(sp.pi / 2) and conj1.contains(sp.pi / 3) and conj1.contains(2 * sp.pi / 3),
     "combinada (1): el conjunto es (0, π/2) ∪ (π/2, π), comprobado con SymPy y en los 24 múltiplos de π/12",
     en=("respuestas:combinada", r"Conjunto de soluciones:"))
V.ok(sp.expand((2 * sp.sin(x) - 1) - 1 - (2 * sp.sin(x) - 2)) == 0
     and all((sp.Abs(2 * sp.sin(p_) - 1) >= 1) == ((2 * sp.sin(p_) - 1 <= -1) or (2 * sp.sin(p_) - 1 >= 1)) for p_ in malla),
     "combinada (2): |2 sin x − 1| ≥ 1 ⇔ 2 sin x − 1 ≤ −1 o 2 sin x − 1 ≥ 1 (|A| ≥ B ⇔ A ≤ −B o A ≥ B), en los 24 múltiplos de π/12",
     en=("respuestas:combinada", r"(2) Con $A = 2\sin x - 1$ y $B = 1$"))
V.ok(all(((2 * sp.sin(p_) - 1 <= -1) == (sp.sin(p_) <= 0)) and ((2 * sp.sin(p_) - 1 >= 1) == (sp.sin(p_) >= 1)) for p_ in malla),
     "combinada (2): 2 sin x − 1 ≤ −1 ⇔ sin x ≤ 0 y 2 sin x − 1 ≥ 1 ⇔ sin x ≥ 1",
     en=("respuestas:combinada", r"\M{2\sin x - 1 \le -1 \iff \sin x \le 0} y"))
V.ok(s_le0 == sp.Union(sp.FiniteSet(0), sp.Interval.Ropen(sp.pi, 2 * sp.pi)) and sp.sin(0) == 0 and sp.sin(sp.pi) == 0,
     "combinada (2): en [0, 2π), sin x ≤ 0 ⇔ x = 0 o π ≤ x < 2π (sin 0 = sin π = 0 entran)",
     en=("respuestas:combinada", r"En $[0, 2\pi)$, $\sin x \le 0$ se cumple"))
V.ok(s_ge1 == sp.FiniteSet(sp.pi / 2) and sp.solveset(sp.sin(x) > 1, x, dom) == sp.S.EmptySet,
     "combinada (2): sin x ≥ 1 solo en x = π/2, porque sin x ≤ 1 siempre",
     en=("respuestas:combinada", r"$\sin x \ge 1$ solo se cumple"))
V.ok(s_le0 | s_ge1 == conj2 and all((sp.Abs(2 * sp.sin(p_) - 1) >= 1) == conj2.contains(p_) for p_ in malla),
     "combinada (2): el conjunto es {0, π/2} ∪ [π, 2π), comprobado con SymPy y en los 24 múltiplos de π/12",
     en=("respuestas:combinada", r"Unión:"))
V.ok(sp.Abs(2 * sp.Rational(1, 2) - 1) == 0 < 1 and sp.sin(sp.pi / 6) == sp.Rational(1, 2)
     and sp.Abs(2 * sp.sin(sp.pi / 2) - 1) == 1 and sp.Abs(2 * sp.sin(3 * sp.pi / 2) - 1) == 3
     and conj1.contains(sp.pi / 6) and not conj2.contains(sp.pi / 6) and conj2.contains(sp.pi / 2) and conj2.contains(3 * sp.pi / 2)
     and not conj1.contains(3 * sp.pi / 2),
     "combinada, comprobación: x = π/6 da 0 < 1 (cumple (1)); x = π/2 da 1 y x = 3π/2 da 3 (cumplen (2))",
     en=("respuestas:combinada", r"Comprobación: $x = \frac{\pi}{6}$ da"))
V.ok(conj1 | conj2 == dom and sp.Intersection(conj1, conj2) == sp.S.EmptySet
     and dom - conj1 == conj2 and dom - conj2 == conj1,
     "combinada: los conjuntos de (1) y (2) son complementarios en [0, 2π); x = π/2 pasa de (1) a (2)")
V.ok(sp.Abs(2 * sp.sin(sp.pi / 2) - 1) == 1
     and s_pos == sp.Interval.open(0, sp.pi) and sp.Abs(2 * sp.sin(0) - 1) == 1 and s_le0.contains(0) and s_ge1.contains(sp.pi / 2),
     "combinada, «Si se obtuvo»: 0 < x < π incluye π/2, donde |2 − 1| = 1 no es < 1; π ≤ x < 2π pierde x = 0 y x = π/2, donde el valor absoluto vale 1 ≥ 1")
V.ok(all(not clave_de_algun_oficial(v) for v in (sp.pi / 2, sp.pi)),
     "combinada: los extremos π/2 y π no son la clave de ningún oficial de una sola casilla")

# ---------------------------------------------------------------------------------------------
# Inversa: 2 cos x − k < 0 en [0, 2π)
# ---------------------------------------------------------------------------------------------
k = V.simbolos("k")[0]
ks_prueba = [-3, -2, -sp.sqrt(3), -sp.Rational(3, 2), -1, 0, 1, sp.Rational(3, 2), sp.sqrt(3), 2, 3]
V.ok(all((2 * sp.cos(p_) - kk < 0) == (sp.cos(p_) < sp.Rational(1, 2) * kk) for p_ in malla for kk in ks_prueba),
     "inversa: 2 cos x − k < 0 ⇔ cos x < k/2 (11 valores de k × 24 valores de x)",
     en=("respuestas:inversa", r"(1) \M{2\cos x - k < 0 \iff \cos x < \dfrac{k}{2}}"))
arco_ok = True
for kk in [-sp.Rational(3, 2), sp.Integer(-1), sp.Integer(0), sp.Integer(1), sp.Rational(3, 2), -sp.sqrt(3), sp.sqrt(3)]:
    x0 = sp.acos(kk / 2)
    arco_ok &= (sp.solveset(2 * sp.cos(x) - kk < 0, x, dom) == sp.Interval.open(x0, 2 * sp.pi - x0)
                and sp.simplify(sp.cos(x0) - kk / 2) == 0 and sp.simplify(sp.cos(2 * sp.pi - x0) - kk / 2) == 0 and 0 < x0 < sp.pi)
V.ok(arco_ok,
     "inversa: con |k/2| < 1 y x₀ = arccos(k/2) ∈ (0, π), cos x₀ = cos(2π − x₀) = k/2 y la solución es (x₀, 2π − x₀) (siete valores de k)",
     en=("respuestas:inversa", r"Si $\lvert\frac{k}{2}\rvert < 1$, hay dos cortes"))
V.ok(2 * sp.pi - 5 * sp.pi / 6 == 7 * sp.pi / 6,
     "inversa (1): con x₀ = 5π/6, 2π − x₀ = 7π/6",
     en=("respuestas:inversa", r"Con $x_0 = \frac{5\pi}{6}$ resulta"))
V.ok(sp.cos(5 * sp.pi / 6) == -sp.sqrt(3) / 2 and 2 * sp.cos(5 * sp.pi / 6) == -sp.sqrt(3)
     and sp.solve(sp.Eq(k / 2, -sp.sqrt(3) / 2), k) == [-sp.sqrt(3)],
     "inversa (1): k/2 = cos(5π/6) = −√3/2 ⇒ k = −√3",
     en=("respuestas:inversa", r"\M{\dfrac{k}{2} = \cos\dfrac{5\pi}{6}"))
V.ok(sp.solveset(2 * sp.cos(x) + sp.sqrt(3) < 0, x, dom) == sp.Interval.open(5 * sp.pi / 6, 7 * sp.pi / 6)
     and sp.solveset(sp.cos(x) < -sp.sqrt(3) / 2, x, dom) == sp.Interval.open(5 * sp.pi / 6, 7 * sp.pi / 6),
     "inversa (1), comprobación: con k = −√3, 2 cos x + √3 < 0 ⇔ cos x < −√3/2 ⇔ 5π/6 < x < 7π/6",
     en=[("respuestas:inversa", r"Comprobación: con $k = -\sqrt{3}$"),
         ("respuestas:inversa", r"\M{\cos x < -\dfrac{\sqrt{3}}{2} \iff \dfrac{5\pi}{6} < x < \dfrac{7\pi}{6}}")])
V.ok(sp.cos(0) == 1 and sp.cos(sp.pi) == -1 and sp.solveset(sp.cos(x) > 1, x, dom) == sp.S.EmptySet
     and sp.solveset(sp.cos(x) < -1, x, dom) == sp.S.EmptySet,
     "inversa (2): en [0, 2π), cos x tiene máximo 1 en x = 0 y mínimo −1 en x = π",
     en=("respuestas:inversa", r"(2) En $[0, 2\pi)$, $\cos x$ tiene máximo"))
V.ok(sp.solveset(1 < k / 2, k, sp.S.Reals) == sp.Interval.open(2, sp.oo)
     and all(sp.solveset(2 * sp.cos(x) - kk < 0, x, dom) == dom for kk in (sp.Rational(5, 2), 3, 10))
     and sp.solveset(2 * sp.cos(x) - 2 < 0, x, dom) != dom,
     "inversa (2): el conjunto es todo [0, 2π) si y solo si 1 < k/2, es decir, k > 2",
     en=("respuestas:inversa", r"Todo el intervalo: $\cos x < \frac{k}{2}$ para todo $x$ exige"))
V.ok(sp.solveset(2 * sp.cos(x) - 2 < 0, x, dom) == sp.Interval.open(0, 2 * sp.pi) and sp.cos(0) == 1,
     "inversa (2): con k = 2, cos x < 1 se cumple salvo en x = 0: el conjunto es (0, 2π)",
     en=("respuestas:inversa", r"Con $k = 2$: $\cos x < 1$ se cumple"))
V.ok(sp.solveset(-1 >= k / 2, k, sp.S.Reals) == sp.Interval(-sp.oo, -2)
     and all(sp.solveset(2 * sp.cos(x) - kk < 0, x, dom) == sp.S.EmptySet for kk in (-2, -3, -10))
     and sp.solveset(2 * sp.cos(x) - (-sp.Rational(3, 2)) < 0, x, dom) != sp.S.EmptySet,
     "inversa (2): el conjunto es vacío si y solo si −1 ≥ k/2, es decir, k ≤ −2",
     en=("respuestas:inversa", r"Vacío: $\cos x < \frac{k}{2}$ no se cumple"))
V.ok(sp.solveset(2 * sp.cos(x) + 2 < 0, x, dom) == sp.S.EmptySet and sp.solveset(sp.cos(x) < -1, x, dom) == sp.S.EmptySet,
     "inversa (2): con k = −2, cos x < −1 es imposible y el conjunto es vacío",
     en=("respuestas:inversa", r"Con $k = -2$: $\cos x < -1$ es imposible"))
# Unicidad de (1): k ↦ arccos(k/2) es estrictamente decreciente en (−2, 2); fuera de (−2, 2) no hay arco (vacío, (0, 2π) o todo)
V.ok(all(sp.diff(sp.acos(k / 2), k).subs(k, kk) < 0 for kk in (-sp.Rational(19, 10), -1, 0, 1, sp.Rational(19, 10)))
     and sp.simplify(sp.diff(sp.acos(k / 2), k) + 1 / (2 * sp.sqrt(1 - k**2 / 4))) == 0
     and [sp.solveset(2 * sp.cos(x) - kk < 0, x, dom) for kk in (-3, -2, 2, 3)] == [sp.S.EmptySet, sp.S.EmptySet, sp.Interval.open(0, 2 * sp.pi), dom]
     and all(sp.solveset(2 * sp.cos(x) - kk < 0, x, dom) not in (sp.S.EmptySet, dom) for kk in (-sp.Rational(3, 2), -1, 0, 1, sp.Rational(3, 2), 2)),
     "inversa: k ↦ arccos(k/2) es estrictamente decreciente en (−2, 2) (extremo izquierdo distinto para cada k); k ≤ −2 da vacío, k = 2 da (0, 2π), k > 2 da todo; con −2 < k ≤ 2 no es vacío ni todo")
V.ok(sp.solveset(2 * sp.cos(x) - sp.sqrt(3) < 0, x, dom) == sp.Interval.open(sp.pi / 6, 11 * sp.pi / 6)
     and sp.solveset(2 * sp.cos(x) - 2 < 0, x, dom) != dom,
     "inversa, «Si se obtuvo»: con k = √3 el conjunto es (π/6, 11π/6), no el pedido; con k = 2 falta x = 0")
V.ok(not clave_de_algun_oficial(-sp.sqrt(3)),
     "inversa: k = −√3 no es la clave de ningún oficial de una sola casilla")

V.fin()
