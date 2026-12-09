"""Verificación de MEXT 2017 · Sección 1 · Pregunta 3 (B2017-1-3).

Las ecuaciones con letras (√(2 − 2a) = a, la cuadrática, las condiciones de signo) se cubren con
los conjuntos solución exactos de SymPy; los renglones numéricos (comprobaciones con √3, la raíz
extraña) los comprueba la máquina sola. También: figura, prácticas y sus soluciones.

Uso:  python contenido/oficiales/B2017-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, x, k, t = V.simbolos("a x k t")
R = sp.S.Reals
r3 = sp.sqrt(3)


def sols(expr, var):
    """Soluciones reales de expr = 0."""
    return sp.solveset(expr, var, R)


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
S = sols(sp.sqrt(2 - 2 * a) - a, a)
cuad = sols(2 - 2 * a - a**2, a)
V.ok(S == sp.FiniteSet(r3 - 1) and S == sp.FiniteSet(*[r for r in cuad if r >= 0]),
     "√(2 − 2a) = a ⇔ 2 − 2a = a² y a ≥ 0: los dos conjuntos son {√3 − 1}",
     en=("solucion", "\\M{\\sqrt{2 - 2a} = a \\iff 2 - 2a = a^2"))
V.ok(sp.expand(a**2 - (2 - 2 * a) - (a**2 + 2 * a - 2)) == 0, "2 − 2a = a² ⇔ a² + 2a − 2 = 0 (pasar todo a la derecha)",
     en=("solucion", "\\M{a^2 + 2a - 2 = 0}"))
# La cuenta usa la misma forma que su justificación: t² + 2b′t + c (coeficiente principal 1) tiene
# raíces −b′ ± √(b′² − c); con a² + 2a − 2, b′ = 1 y c = −2, el radicando impreso es 1² − (−2).
bp_, c_ = sp.symbols("bp c")
formula = lambda s: -bp_ + s * sp.sqrt(bp_**2 - c_)  # noqa: E731
coef = sp.Poly(a**2 + 2 * a - 2, a).all_coeffs()
V.ok(cuad == sp.FiniteSet(-1 + r3, -1 - r3) and coef[0] == 1 and coef[1] == 2 * 1 and coef[2] == -2
     and all(sp.expand(formula(s)**2 + 2 * bp_ * formula(s) + c_) == 0 for s in (1, -1))
     and (bp_**2 - c_).subs({bp_: 1, c_: -2}) == 1**2 - (-2) == 3
     and {formula(s).subs({bp_: 1, c_: -2}) for s in (1, -1)} == {-1 + r3, -1 - r3},
     "a = −1 ± √(1² − (−2)) = −1 ± √3: la fórmula −b′ ± √(b′² − c) de t² + 2b′t + c con b′ = 1, c = −2",
     en=("solucion", "\\M{a = -1 \\pm \\sqrt{1^2 - (-2)} = -1 \\pm \\sqrt{3}}"))
ext = -1 - r3
V.ok(ext < 0 and sp.simplify(sp.sqrt(2 - 2 * ext) - (-ext)) == 0 and sp.simplify(sp.sqrt(2 - 2 * ext) - ext) != 0,
     "−1 − √3 < 0 no cumple a ≥ 0; resuelve √(2 − 2a) = −a (raíz extraña)",
     en=("solucion", "\\M{-1 - \\sqrt{3} < 0}: no cumple"))
V.clave([r3 - 1])

# Figura (figuras/solucion.tex): ventana x ∈ [−3.1, 1.5], y ∈ [−3.1, 2.4]
sol_pt, ext_pt = r3 - 1, -1 - r3
V.ok(sp.simplify(sp.sqrt(2 - 2 * sol_pt) - sol_pt) == 0 and sp.simplify(-sp.sqrt(2 - 2 * ext_pt) - ext_pt) == 0,
     "figura: (√3 − 1, √3 − 1) está en la mitad superior y (−1 − √3, −1 − √3) en la inferior, ambos en y = x")
V.ok(abs(float(sol_pt) - 0.7321) < 1e-4 and abs(float(ext_pt) + 2.7321) < 1e-4,
     "figura: coordenadas de los puntos 0.7321 y −2.7321")
tt = V.simbolos("tt")[0]
V.ok(sp.simplify((1 - tt**2 / 2) - (1 - (sp.sqrt(2 - 2 * (1 - tt**2 / 2)))**2 / 2)) == 0
     and all(-3.1 <= 1 - tv**2 / 2 <= 1.5 for tv in (0, 2.25, -2.85))
     and -3.1 <= -2.85 and 2.25 <= 2.4 and -3.1 <= float(ext_pt) and float(sol_pt) <= 1.5,
     "figura: la parábola x = 1 − t²/2 (t de −2.85 a 2.25), los puntos y la recta caben en la ventana")
V.ok(1 - 1.45**2 / 2 > -0.3 and 1 - 1.0**2 / 2 > -0.3 and 1.35 < 1.5,
     "figura: el rótulo y = √(2 − 2x) queda a la izquierda de la rama y el de y = x sobre la recta")

# =============================================================================================
# 2. Discusión
# =============================================================================================
V.confirmar("solucion", "a", [r for r in cuad if r < 0][0])
g = sp.sqrt(2 - 2 * a) - a
V.ok(sp.solve_univariate_inequality(2 - 2 * a >= 0, a, relational=False) == sp.Interval(-sp.oo, 1),
     "unicidad: g(a) = √(2 − 2a) − a está definida para a ≤ 1", en=("solucion", "definida para $a \\le 1$"))
gp = sp.diff(g, a)
V.ok(sp.simplify(gp - (-1 / sp.sqrt(2 - 2 * a) - 1)) == 0
     and sp.solve_univariate_inequality(gp < 0, a, relational=False, domain=sp.Interval.open(-sp.oo, 1)) == sp.Interval.open(-sp.oo, 1),
     "unicidad: g′(a) = −1/√(2 − 2a) − 1 < 0 para a < 1 (confirma el argumento sin derivar)")
# El renglón impreso no deriva: √(2 − 2a) decrece, −a decrece estrictamente, luego g es estrictamente decreciente en a ≤ 1
mallaa = [sp.Rational(k, 4) for k in range(-12, 5)]  # −3, …, 1 (incluye el extremo a = 1)
V.ok(all(sp.sqrt(2 - 2 * u) >= sp.sqrt(2 - 2 * w) and -u > -w and g.subs(a, u) > g.subs(a, w)
         for i, u in enumerate(mallaa) for w in mallaa[i + 1:]),
     "unicidad: para a₁ < a₂ ≤ 1, √(2 − 2a) decrece, −a decrece estrictamente y g(a₁) > g(a₂) (malla con el extremo a = 1)",
     en=("solucion", "decrece y $-a$ decrece estrictamente"))
V.ok(g.subs(a, 0) == sp.sqrt(2) and g.subs(a, 1) == -1 and 0 < r3 - 1 < 1 and abs(float(r3 - 1) - 0.73) < 0.005,
     "unicidad: g(0) = √2 > 0, g(1) = −1 < 0; la raíz √3 − 1 ≈ 0.73 está entre 0 y 1")
# Método directo frente a general (Discusión)
V.ok(cuad == sp.FiniteSet(-1 + r3, -1 - r3) and sp.expand((a**2 + 2 * a - 2) + (2 - 2 * a - a**2)) == 0
     and S == sp.FiniteSet(*[r for r in cuad if r >= 0]),
     "método directo (en prosa: el de la Solución): a² + 2a − 2 = 0 y a ≥ 0 equivale a √(2 − 2a) = a (conjunto {√3 − 1})")
V.ok(S == sp.FiniteSet(r3 - 1) and [r for r in cuad if r >= 0] == [r3 - 1], "método directo: la única raíz con a ≥ 0 es −1 + √3")
texto_s = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok("MetodoDirecto" not in texto_s and "\\TituloMetodo" not in texto_s
     and "Un lado estrictamente creciente y otro decreciente garantizan la unicidad sin despejar" in texto_s
     and "si la diferencia es continua en $[p, q]$ y cambia de signo entre $p$ y $q$" in texto_s
     and "Como $g$ es continua en $[0, 1]$" in texto_s,
     "texto: sin recuadro que repita la Solución; la monotonía lleva «estrictamente» y la localización, continuidad en [p, q]")
V.ok(sp.simplify(sp.sqrt(4 + 2 * r3) - (1 + r3)) == 0 and sp.simplify(sp.sqrt(4 - 2 * r3) - (r3 - 1)) == 0 and 1 + r3 > 0,
     "método general: √(4 + 2√3) = 1 + √3 > 0 y el radical doble √(4 − 2√3) = √3 − 1")

# Remisiones a otros oficiales (contra su clave oficial; ESTANDAR 7.1.7)
import csv  # noqa: E402

filas = {r["id"]: r for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
u_ = sp.Symbol("u_", positive=True)
V.ok(filas["B2018-1-2"]["clave"] == "-2" and 2**(-2 + 2) - 2**2 + 3 == 0
     and sp.factor(4 * u_**2 + 3 * u_ - 1) == (4 * u_ - 1) * (u_ + 1) and sp.solve(4 * u_**2 + 3 * u_ - 1, u_) == [sp.Rational(1, 4)]
     and sp.solve(4 * sp.Symbol("w")**2 + 3 * sp.Symbol("w") - 1, sp.Symbol("w")) == [-1, sp.Rational(1, 4)],
     "remisión: en MEXT 2018 · Sección 1 · Pregunta 2, u = 2^x da 4u² + 3u − 1 = 0 con raíces 1/4 y −1, y u > 0 descarta −1 (clave x = −2)")
xx = sp.Symbol("xx", real=True)
V.ok(filas["B2018-1-2"]["subtema_cod"] == "EXP.ECEXP"
     and sp.diff(2**(xx + 2) - 2**(-xx) + 3, xx).simplify().is_positive is True,
     "remisión: el lado izquierdo 2^(x+2) − 2^(−x) + 3 de MEXT 2018 · Sección 1 · Pregunta 2 es estrictamente creciente")
cc = sp.Symbol("cc")
V.ok(filas["B2012-1-4"]["clave"] == "\\dfrac{\\pi}{3}" and sp.expand(2 * cc**2 + 3 * cc - 2) == sp.expand((2 * cc - 1) * (cc + 2))
     and sorted(sp.solve(2 * cc**2 + 3 * cc - 2, cc)) == [-2, sp.Rational(1, 2)] and -2 < -1
     and sp.cos(2 * sp.pi / 3) + 3 * sp.cos(sp.pi / 3) - 1 == 0,
     "remisión: en MEXT 2012 · Sección 1 · Pregunta 4, cos 2x + 3cos x − 1 = 0 da 2c² + 3c − 2 = 0, c = 1/2 o −2, y −2 queda fuera de [−1, 1]")
V.ok(filas["B2008-1-1"]["clave"] == "35" and "\\sqrt{a}" in filas["B2008-1-1"]["enunciado"]
     and sp.solveset(sp.sqrt(6 + sp.sqrt(a)) + sp.sqrt(6 - sp.sqrt(a)) - sp.sqrt(14), a, R) == sp.FiniteSet(35),
     "remisión: MEXT 2008 · Sección 1 · Pregunta 1 tiene dos radicales y su clave es 35")
V.ok(filas["B2006-1-1"]["clave"] == "-\\dfrac{1}{3} | 3"
     and sp.solveset(sp.Abs(2 * x - 1) < x + 2, x, R) == sp.Interval.open(sp.Rational(-1, 3), 3)
     and sp.Interval.open(sp.Rational(-1, 3), 3).is_subset(sp.Interval.open(-2, sp.oo))
     and all(not (abs(2 * xv - 1) < xv + 2) for xv in (-3, -2, sp.Rational(-5, 2))),
     "remisión: |2x − 1| < x + 2 (MEXT 2006 · Sección 1 · Pregunta 1, clave −1/3 < x < 3) solo tiene solución donde x + 2 > 0")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.simplify(sp.sqrt(2 - 2 * ext) - (1 + r3)) == 0 and 1 + r3 > 0 > ext, "Trampa: con a = −1 − √3 el lado izquierdo vale 1 + √3 > 0 y el derecho es negativo")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela
G = sols(sp.sqrt(6 - 2 * a) - a, a)
cg = sols(6 - 2 * a - a**2, a)
V.ok(G == sp.FiniteSet(sp.sqrt(7) - 1) and G == sp.FiniteSet(*[r for r in cg if r >= 0]),
     "gemela: √(6 − 2a) = a ⇔ 6 − 2a = a² y a ≥ 0, solución √7 − 1",
     en=("respuestas", "\\M{\\sqrt{6 - 2a} = a \\iff"))
V.ok(sp.expand(a**2 - (6 - 2 * a) - (a**2 + 2 * a - 6)) == 0, "gemela: a² + 2a − 6 = 0", en=("respuestas", "\\M{a^2 + 2a - 6 = 0}"))
V.ok(cg == sp.FiniteSet(-1 + sp.sqrt(7), -1 - sp.sqrt(7)) and sp.sqrt(1 + 6) == sp.sqrt(7),
     "gemela: a = −1 ± √7", en=("respuestas", "\\M{a = -1 \\pm \\sqrt{1 + 6} = -1 \\pm \\sqrt{7}}"))
V.ok(-1 - sp.sqrt(7) < 0 and sp.sqrt(7) > 1 and sp.simplify(sp.sqrt(6 - 2 * (-1 - sp.sqrt(7))) - (1 + sp.sqrt(7))) == 0,
     "gemela: −1 − √7 < 0 se descarta (resuelve √(6 − 2a) = −a); √7 − 1 > 0 se acepta",
     en=("respuestas", "\\M{-1 - \\sqrt{7} < 0}: se descarta"))
V.ok(sp.sqrt(7) - 1 != r3 - 1, "gemela: la respuesta √7 − 1 es distinta de la del oficial")

# Variación
h = sp.sqrt(2 - 2 * x) - x - k
V.ok(sp.solve_univariate_inequality(sp.diff(h, x) < 0, x, relational=False, domain=sp.Interval.open(-sp.oo, 1)) == sp.Interval.open(-sp.oo, 1),
     "variación: h′(x) = −1/√(2 − 2x) − 1 < 0: h es estrictamente decreciente en x ≤ 1",
     en=("respuestas", "es estrictamente decreciente en $x \\le 1$"))
V.ok(sp.limit(h, x, -sp.oo) == sp.oo, "variación: h(x) → +∞ cuando x → −∞",
     en=("respuestas", "$h(x) \\to +\\infty$"))
existe = all((len(sols(sp.sqrt(2 - 2 * x) - x - kv, x)) == (1 if kv >= -1 else 0))
             for kv in map(sp.Rational, ("-3", "-2", "-1", "-1/2", "0", "1", "4")))
V.ok(sp.expand(h.subs(x, 1) - (-1 - k)) == 0 and existe,
     "variación: h(1) = −1 − k; hay solución ⇔ k ≥ −1 y entonces es única (comprobado con k = −3, …, 4)",
     en=("respuestas", "Hay solución $\\iff h(1) \\le 0 \\iff k \\ge -1$"))
c1 = sols(2 - 2 * x - (x + 1)**2, x)
V.ok(sols(sp.sqrt(2 - 2 * x) - x - 1, x) == sp.FiniteSet(*[r for r in c1 if r + 1 >= 0]),
     "variación: con k = 1, √(2 − 2x) = x + 1 ⇔ 2 − 2x = (x + 1)² y x + 1 ≥ 0",
     en=("respuestas", "Con $k = 1$: $2 - 2x = (x + 1)^2$"))
V.ok(sp.expand(-(2 - 2 * x - (x + 1)**2) - (x**2 + 4 * x - 1)) == 0 and c1 == sp.FiniteSet(-2 + sp.sqrt(5), -2 - sp.sqrt(5)),
     "variación: x² + 4x − 1 = 0, x = −2 ± √5", en=("respuestas", "\\M{x^2 + 4x - 1 = 0}"))
V.ok(-2 - sp.sqrt(5) + 1 < 0, "variación: −2 − √5 no cumple x + 1 ≥ 0",
     en=("respuestas", "\\M{(-2 - \\sqrt{5}) + 1 = -1 - \\sqrt{5} < 0}"))
xv = [r for r in c1 if r + 1 >= 0]
V.confirmar("respuestas", "x", xv[0])
V.ok(sols(sp.sqrt(2 - 2 * x) - x - 1, x) == sp.FiniteSet(sp.sqrt(5) - 2), "variación: para k = 1, x = √5 − 2")

# Transferencia
T = sp.solveset(sp.sqrt(x + 3) > x + 1, x, R)
V.ok(T == sp.Interval.Ropen(-3, 1), "transferencia: √(x + 3) > x + 1 ⇔ −3 ≤ x < 1")
V.ok(sp.solve_univariate_inequality(x + 3 >= 0, x, relational=False) == sp.Interval(-3, sp.oo),
     "transferencia: dominio x ≥ −3", en=("respuestas", "Dominio: $x + 3 \\ge 0$"))
V.ok(sp.Interval.Ropen(-3, -1).is_subset(T) and all(sp.sqrt(z + 3) >= 0 > z + 1 for z in (-3, -2, sp.Rational(-11, 10))),
     "transferencia: si −3 ≤ x < −1 se cumple siempre (√(x + 3) ≥ 0 > x + 1)",
     en=("respuestas", "Caso $x + 1 < 0$"))
V.ok(T & sp.Interval(-1, sp.oo) == sp.solveset(x + 3 > (x + 1)**2, x, R) & sp.Interval(-1, sp.oo),
     "transferencia: para x ≥ −1, √(x + 3) > x + 1 ⇔ x + 3 > (x + 1)²",
     en=("respuestas", "Caso $x \\ge -1$"))
V.ok(sp.expand((x + 2) * (x - 1)) == x**2 + x - 2 and sp.expand((x + 1)**2 - (x + 3) - (x**2 + x - 2)) == 0
     and sp.solveset(x**2 + x - 2 < 0, x, R) == sp.Interval.open(-2, 1),
     "transferencia: x² + x − 2 = (x + 2)(x − 1) < 0 ⇔ −2 < x < 1",
     en=("respuestas", "$x^2 + x - 2 = (x + 2)(x - 1) < 0$"))
V.ok(sp.Interval.open(-2, 1) & sp.Interval(-1, sp.oo) == sp.Interval.Ropen(-1, 1), "transferencia: con x ≥ −1, −1 ≤ x < 1",
     en=("respuestas", "Con $x \\ge -1$ queda"))
V.ok(sp.Interval.Ropen(-3, -1) | sp.Interval.Ropen(-1, 1) == T, "transferencia: unión −3 ≤ x < 1",
     en=("respuestas", "Unión de los dos casos"))
V.ok(-2.5 in T and -2.5 not in sp.Interval.open(-2, 1) and sp.sqrt(0.5) > -1.5,
     "transferencia, «Si se obtuvo −2 < x < 1»: x = −2.5 cumple la original y queda fuera")

# Combinada (d): √((x − 3)²) = |x − 3| (valor absoluto, MEXT 2006 · 1-(1)) con la condición de signo de la raíz (ALG.RAD)
c, = V.simbolos("c")
D = sp.sqrt(x**2 - 6 * x + 9) - (10 - 4 * x)
SD = sols(D, x)
V.ok(sp.expand(x**2 - 6 * x + 9 - (x - 3)**2) == 0 and sp.simplify(sp.sqrt((x - 3)**2) - sp.Abs(x - 3)) == 0,
     "combinada: x² − 6x + 9 = (x − 3)² y √((x − 3)²) = |x − 3|",
     en=("respuestas:combinada", r"\M{x^2 - 6x + 9 = (x - 3)^2}"))
V.ok(sp.simplify(sp.sqrt((x - 3)**2) - (x - 3)) != 0 and sp.sqrt((-1 - 3)**2) == 4 != -1 - 3,
     "combinada: √((x − 3)²) no es x − 3 en general (x = −1: √16 = 4, no −4)",
     en=("respuestas:combinada", r"\M{\sqrt{(x - 3)^2} = |x - 3|}"))
SAbs = sols(sp.Abs(x - 3) - (10 - 4 * x), x)
ramas = sols((x - 3 - (10 - 4 * x)) * (x - 3 + (10 - 4 * x)), x)
V.ok(SAbs == SD and SAbs.is_subset(ramas) and not ramas.is_subset(SAbs)
     and SD == sp.FiniteSet(*[r for r in ramas if 10 - 4 * r >= 0]),
     "combinada: |x − 3| = 10 − 4x ⇒ x − 3 = ±(10 − 4x) (implicación, no equivalencia: 13/5 cumple una rama y no la original); "
     "con la condición 10 − 4x ≥ 0 sí hay equivalencia y el conjunto solución coincide",
     en=("respuestas:combinada", r"|x - 3| = 10 - 4x \Rightarrow"))
V.ok(sols(x - 3 - (10 - 4 * x), x) == sp.FiniteSet(sp.Rational(13, 5)) and sp.expand(x - 3 - (10 - 4 * x) - (5 * x - 13)) == 0,
     "combinada: x − 3 = 10 − 4x ⇔ 5x = 13 ⇔ x = 13/5", en=("respuestas:combinada", "Primera rama"))
V.ok(sols(x - 3 + (10 - 4 * x), x) == sp.FiniteSet(sp.Rational(7, 3)) and sp.expand(x - 3 - (-10 + 4 * x) - (7 - 3 * x)) == 0,
     "combinada: x − 3 = −10 + 4x ⇔ 7 = 3x ⇔ x = 7/3", en=("respuestas:combinada", "Segunda rama"))
V.ok(sp.solve_univariate_inequality(10 - 4 * x >= 0, x, relational=False) == sp.Interval(-sp.oo, sp.Rational(5, 2)),
     "combinada: 10 − 4x ≥ 0 ⇔ x ≤ 5/2", en=("respuestas:combinada", "Condición"))
V.ok(sp.Rational(13, 5) > sp.Rational(5, 2) and float(sp.Rational(13, 5)) == 2.6 and (10 - 4 * sp.Rational(13, 5)) == sp.Rational(-2, 5) < 0
     and sp.Abs(sp.Rational(13, 5) - 3) == sp.Rational(2, 5),
     "combinada: x = 13/5 = 2.6 > 5/2: 10 − 4x = −2/5 < 0, pero |x − 3| = 2/5: raíz extraña",
     en=("respuestas:combinada", "no cumple y se descarta"))
V.ok(sp.Rational(7, 3) < sp.Rational(5, 2) and abs(float(sp.Rational(7, 3)) - 2.33) < 0.005,
     "combinada: 7/3 ≈ 2.33 ≤ 5/2", en=("respuestas:combinada", "se acepta"))
V.ok(SD == sp.FiniteSet(sp.Rational(7, 3)) and sp.sqrt(sp.Rational(7, 3)**2 - 6 * sp.Rational(7, 3) + 9) == sp.Rational(2, 3) == 10 - 4 * sp.Rational(7, 3),
     "combinada: la única solución es 7/3 y √(49/9 − 14 + 9) = √(4/9) = 2/3 = 10 − 28/3",
     en=("respuestas:combinada", "comprobación"))
# Las dos ideas hacen falta: sin el valor absoluto (x − 3 = 10 − 4x) sale una raíz extraña y se pierde la solución;
# sin la condición de signo (las dos ramas) quedarían dos candidatos
sin_abs = sols(x - 3 - (10 - 4 * x), x)
dos_ramas = sols((x - 3 - (10 - 4 * x)) * (x - 3 + (10 - 4 * x)), x)
V.ok(sin_abs == sp.FiniteSet(sp.Rational(13, 5)) and sin_abs.is_disjoint(SD) and len(dos_ramas) == 2 and len(SD) == 1
     and SD.is_subset(dos_ramas),
     "combinada: sin el valor absoluto sale 13/5 (no es solución); con las dos ramas y sin la condición hay dos candidatos; solo 7/3 vale")
V.ok(sin_abs == sp.FiniteSet(sp.Rational(13, 5)) and 10 - 4 * sp.Rational(13, 5) < 0,
     "combinada, «Si se obtuvo 13/5»: con la rama sin valor absoluto, 13/5 no cumple 10 − 4x ≥ 0")
V.ok(sols(sp.sqrt(x**2 - 6 * x + 9) - (10 - 4 * x), x) == sp.FiniteSet(sp.Rational(7, 3)),
     "combinada: la ecuación original tiene como única solución 7/3 (SymPy, ℝ)")

# Inversa (e): a = 6 es solución de √(c − 2a) = a: se halla c y se comprueba que la otra raíz es extraña
c_inv = sp.solve(sp.Eq(sp.sqrt(c - 2 * 6), 6), c)
V.ok(c_inv == [48] and sp.solve(sp.Eq(c - 12, 36), c) == [48],
     "inversa (1): √(c − 12) = 6 ⇔ c − 12 = 36 ⇔ c = 48",
     en=("respuestas:inversa", r"$\sqrt{c - 2 \cdot 6} = 6 \iff"))
Si = sols(sp.sqrt(48 - 2 * a) - a, a)
cuad_i = sols(48 - 2 * a - a**2, a)
V.ok(Si == sp.FiniteSet(6) and Si == sp.FiniteSet(*[r for r in cuad_i if r >= 0]),
     "inversa (2): √(48 − 2a) = a ⇔ 48 − 2a = a² y a ≥ 0, solución {6}",
     en=("respuestas:inversa", r"$\sqrt{48 - 2a} = a \iff"))
V.ok(sp.expand((a - 6) * (a + 8) - (a**2 + 2 * a - 48)) == 0 and cuad_i == sp.FiniteSet(6, -8),
     "inversa (2): a² + 2a − 48 = (a − 6)(a + 8), raíces 6 y −8",
     en=("respuestas:inversa", r"\M{a^2 + 2a - 48 = 0 \iff"))
V.ok(cuad_i == sp.FiniteSet(6, -8), "inversa (2): a = 6 o a = −8", en=("respuestas:inversa", r"Raíces: $a = 6$ y $a = -8$"))
V.ok(-8 < 0 and not (-8 >= 0), "inversa (2): −8 < 0 no cumple a ≥ 0", en=("respuestas:inversa", r"no cumple $a \ge 0$ y se descarta"))
V.ok(sp.sqrt(48 - 2 * (-8)) == 8 == -(-8) and sols(sp.sqrt(48 - 2 * a) + a, a) == sp.FiniteSet(-8)
     and sp.sqrt(48 - 2 * (-8)) != -8,
     "inversa (2): con a = −8, √64 = 8 = −a: resuelve √(48 − 2a) = −a, no √(48 − 2a) = a",
     en=("respuestas:inversa", r"\sqrt{48 - 2 \cdot (-8)}"))
V.ok(sp.sqrt(48 - 2 * 6) == 6, "inversa (2): comprobación √(48 − 12) = √36 = 6",
     en=("respuestas:inversa", r"\sqrt{48 - 2 \cdot 6}"))
# Unicidad de c: √(c − 12) = 6 solo con c = 48; y con c = 48 la única solución es 6
V.ok(all(sols(sp.sqrt(cv - 2 * a) - a, a).contains(6) == (cv == 48) for cv in (36, 40, 47, 48, 49, 60)),
     "inversa (1): a = 6 es solución de √(c − 2a) = a solo con c = 48 (comprobado con c = 36, 40, 47, 48, 49, 60)")
V.ok(Si == sp.FiniteSet(6) and len(cuad_i) == 2 and -8 not in Si,
     "inversa (2): con c = 48 la única solución es 6; la cuadrática tiene exactamente dos raíces y −8 no vale")
V.ok(sp.sqrt(48 - 2 * (-8)) > 0 > -8, "inversa, «Si se obtuvo a = 6 y a = −8»: −8 es negativa y √64 = 8 > 0")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm_clave(tk) for tk in r["clave"].split("|")) for i, r in filas.items()}
_nuevas = {
    "combinada": {r"\frac{7}{3}"},
    "inversa": {"48", "6", "-8"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
