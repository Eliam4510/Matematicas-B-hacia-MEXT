"""Verificación de la Herramienta «Desigualdades con valor absoluto» (ALG.VABS).

Los renglones de la demostración son equivalencias lógicas con letras (A, B), que la máquina no
comprueba sola: aquí se cubren con una comprobación exhaustiva en una malla de racionales que
incluye valores positivos, negativos y nulos de A y de B (los casos frontera A = ±B, B = 0), y con
la identidad simbólica |t| = max(t, −t). Además se comprueban las citas de «Cuándo sirve» y
«Cuándo no sirve» contra sus enunciados y claves oficiales.

Uso:  python contenido/herramientas/ALG.VABS/verificar.py
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, t, m = V.simbolos("x t m")

# Malla: de −3 a 3 en pasos de 1/4 (625 pares (A, B), con A = ±B y B = 0 incluidos)
malla = [Fr(k, 4) for k in range(-12, 13)]
pares = [(A, B) for A in malla for B in malla]

# =============================================================================================
# Demostración
# =============================================================================================
tp, tn = sp.Symbol("tp", positive=True), sp.Symbol("tn", negative=True)
V.ok(sp.Abs(tp) == tp == sp.Max(tp, -tp) and sp.Abs(tn) == -tn == sp.Max(tn, -tn)
     and all(abs(A) == max(A, -A) for A in malla),
     "|A| = A si A ≥ 0, −A si A < 0; en ambos casos |A| = max(A, −A) (símbolos positivo y negativo, y la malla con A = 0)",
     en=("herramienta", "en los dos casos, $|A| = \\max(A, -A)$"))
V.ok(all((abs(A) < B) == (A < B and -A < B) for A, B in pares),
     "|A| < B ⇔ A < B y −A < B (malla de 625 pares, con A = ±B y B = 0)",
     en=("herramienta", "$|A| < B \\iff A < B$ y $-A < B$"))
V.ok(all(((-A < B) == (A > -B)) and ((A < B and -A < B) == (-B < A < B)) for A, B in pares),
     "−A < B ⇔ A > −B, y juntando: −B < A < B",
     en=("herramienta", "juntando las dos, $-B < A < B$"))
V.ok(all((abs(A) > B) == (A > B or -A > B) == (A > B or A < -B) for A, B in pares),
     "|A| > B ⇔ A > B o −A > B ⇔ A > B o A < −B",
     en=("herramienta", "$|A| > B \\iff A > B$ o $-A > B$"))
V.ok(all(((abs(A) < B) == (-B < A < B)) and ((abs(A) > B) == (A < -B or A > B)) for A, B in pares)
     and any(B < 0 for _, B in pares) and any(B == 0 for _, B in pares) and any(B > 0 for _, B in pares),
     "ningún paso usó el signo de B: las equivalencias valen con B negativo, nulo y positivo (malla de 625 pares)",
     en=("herramienta", "Ningún paso usó el signo de $B$"))
# Consecuencias que enuncia el Resultado (no son renglones de la demostración)
V.ok(all(not (-B < A < B) and not (abs(A) < B) and (-B >= B) and abs(A) >= 0 >= B for A, B in pares if B <= 0),
     "resultado: si B ≤ 0, −B ≥ B, la cadena −B < A < B no tiene solución y tampoco |A| < B (|A| ≥ 0 ≥ B)")
Bn = sp.Symbol("Bn", negative=True)
V.ok(bool((-Bn - Bn).is_positive)
     and all(abs(A) > B and (A < -B or A > B) and abs(A) >= 0 > B for A, B in pares if B < 0)
     and all(any(B < A < -B for A in malla) for B in malla if B < 0)
     and all((sp.Interval.open(-sp.oo, -B) | sp.Interval.open(B, sp.oo)) == sp.S.Reals for B in map(sp.Rational, (-2, -0.5, -0.25))),
     "resultado: si B < 0, |A| > B se cumple siempre (|A| ≥ 0 > B), y las ramas A < −B o A > B cubren ℝ")
# Resultado: las versiones con ≤ y ≥, que la doble desigualdad obliga a B > 0 (estricta) o a B ≥ 0 (con ≤)
# en |A| < B, y que para |A| > B con B < 0 las dos ramas se solapan y cubren todo ℝ.
V.ok(all((abs(A) <= B) == (-B <= A <= B) and (abs(A) >= B) == (A <= -B or A >= B) for A, B in pares),
     "resultado: |A| ≤ B ⇔ −B ≤ A ≤ B y |A| ≥ B ⇔ A ≤ −B o A ≥ B")
V.ok(all(B > 0 for A, B in pares if -B < A < B), "resultado: si −B < A < B, entonces B > 0 (no hay que imponerlo antes)")
# Con ≤ solo se obtiene B ≥ 0: el caso A = B = 0 cumple −B ≤ A ≤ B (y |A| ≤ B) con B = 0
V.ok(all(B >= 0 for A, B in pares if -B <= A <= B)
     and any(B == 0 for A, B in pares if -B <= A <= B)
     and all(abs(A) <= B for A, B in pares if -B <= A <= B and B == 0),
     "resultado (con ≤): si −B ≤ A ≤ B, entonces B ≥ 0, y no B > 0 (A = B = 0 la cumple, también como |A| ≤ B)")
texto_herr = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(r"obliga a $B > 0$}, pues $-B < B$ (o a $B \ge 0$, si es con $\le$)" in texto_herr
     and r"en $|A| > B$, si $B < 0$, la desigualdad se cumple siempre, pues $|A| \ge 0 > B$" in texto_herr
     and "Para cada valor de la incógnita en que ambas están definidas" in texto_herr,
     "resultado: el texto precisa B > 0 (o B ≥ 0 con ≤) en |A| < B, la validez solo donde A y B están definidas y que |A| > B es cierta con B < 0")
r_, c_ = Fr(3, 2), Fr(1, 2)
V.ok(all((abs(X - c_) < r_) == (c_ - r_ < X < c_ + r_) for X in malla),
     "resultado: |x − c| < r ⇔ c − r < x < c + r (ejemplo c = 1/2, r = 3/2)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# Cuándo sirve, 1.er punto: con B dependiente de x, la cadena se parte en A < B y A > −B y se intersecan
# (en |A| > B: A > B o A < −B, y se unen)
V.ok(all(sp.solve_univariate_inequality(sp.Abs(Af) < Bf, x, relational=False)
         == sp.solve_univariate_inequality(Af < Bf, x, relational=False) & sp.solve_univariate_inequality(Af > -Bf, x, relational=False)
         and sp.solve_univariate_inequality(sp.Abs(Af) > Bf, x, relational=False)
         == sp.solve_univariate_inequality(Af > Bf, x, relational=False) | sp.solve_univariate_inequality(Af < -Bf, x, relational=False)
         for Af, Bf in [(2 * x - 1, x + 2), (3 * x + 1, x + 5), (x**2 - 4, 3 * x), (x**2 - 4, x - 1)]),
     "cuándo sirve: con B dependiente de x, |A| < B = (A < B) ∩ (A > −B) y |A| > B = (A > B) ∪ (A < −B) (cuatro ejemplos)")
# 2.º punto: la rama |A| ≥ B de MEXT 2015 · Sección 1 · Pregunta 1 (log10(ax) log10(bx) + 1 = 0) y el cierre de MEXT 2009 · Sección 1 · Pregunta 3
p15 = probs["B2015-1-1"]
al, be, tt = sp.symbols("alpha beta tau", real=True)      # α = log10 a, β = log10 b, τ = log10 x
disc = sp.expand(sp.Poly((tt + al) * (tt + be) + 1, tt).discriminant())
V.ok(r"\log_{10}(ax)\log_{10}(bx) + 1 = 0" in p15["enunciado"] and sp.simplify(disc - ((al - be)**2 - 4)) == 0
     and sp.solve_univariate_inequality(sp.Abs(be - al) >= 2, be, relational=False)
     == sp.Union(sp.Interval(-sp.oo, al - 2), sp.Interval(al + 2, sp.oo))
     and "100" in p15["clave"] and r"\dfrac{1}{100}" in p15["clave"],
     "cita: MEXT 2015 · Sección 1 · Pregunta 1, discriminante (α − β)² − 4 ≥ 0 ⇔ |log10(b/a)| ≥ 2 ⇔ log10(b/a) ≥ 2 o ≤ −2 "
     "(clave oficial 100 y 1/100)")
V.ok(all((sp.Abs(sp.log(uu, 10)) >= 2) == (uu >= 100 or uu <= sp.Rational(1, 100))
         for uu in map(sp.Rational, ("1/1000", "1/200", "1/100", "1/50", "1", "50", "100", "200", "1000")))
     and sp.log(sp.Rational(1, 100), 10) == -2 and sp.log(100, 10) == 2,
     "cita: |log10(b/a)| ≥ 2 se abre en log10(b/a) ≥ 2 o log10(b/a) ≤ −2, es decir, b/a ≥ 100 o 0 < b/a ≤ 1/100 (nueve valores de b/a)")
p09 = probs["B2009-1-3"]
c1 = sp.solve_univariate_inequality(-x < x**2, x, relational=False)
c2 = sp.solve_univariate_inequality(x**2 < 2 * x + 1, x, relational=False)
V.ok("-x < x^2 < 2x + 1" in p09["enunciado"] and c1 & c2 == sp.Interval.open(0, 1 + sp.sqrt(2))
     and r"1+\sqrt{2}" in p09["clave"],
     "cita: MEXT 2009 · Sección 1 · Pregunta 3, −x < x² < 2x + 1 se parte en −x < x² y x² < 2x + 1 y se intersecan: 0 < x < 1 + √2 (clave oficial)")
# 3.er punto: intervalo centrado (MEXT 2010 · Sección 3 y MEXT 2019 · Sección 1 · Pregunta 5)
p10 = probs["B2010-3"]
sol10 = sp.solve_univariate_inequality(x**2 - 3 * x - 10 < 0, x, relational=False)
V.ok("|x - 2| < a" in p10["enunciado"] and "x^2 - 3x - 10 < 0" in p10["enunciado"]
     and sol10 == sp.Interval.open(-2, 5) and "(−2)" in p10["respuesta_oficial"] and "(5)" in p10["respuesta_oficial"],
     "cita: MEXT 2010 · Sección 3 compara |x − 2| < a con x² − 3x − 10 < 0 ⇔ −2 < x < 5 (clave oficial ② −2, ① 5)")
p19 = probs["B2019-1-5"]
V.ok(r"|x| \leq \dfrac{\pi}{2}" in p19["enunciado"] and r"\sin x + \cos x" in p19["enunciado"]
     and sp.solve_univariate_inequality(sp.Abs(x) <= sp.pi / 2, x, relational=False) == sp.Interval(-sp.pi / 2, sp.pi / 2)
     and sp.simplify(sp.sin(x) + sp.cos(x) - sp.sqrt(2) * sp.sin(x + sp.pi / 4)) == 0
     and p19["clave"].replace(" ", "") == r"\sqrt{2}|-1",
     "cita: MEXT 2019 · Sección 1 · Pregunta 5, |x| ≤ π/2 es el intervalo [−π/2, π/2] en que se buscan el máximo √2 y el mínimo −1 (clave oficial)")
# 4.º punto: la comprobación en los extremos, con sus hipótesis
def extremos_cumplen(Af, Bf):
    """Para A y B polinomios: la solución de |A| < B es unión de intervalos, cuyos extremos finitos cumplen |A| = B."""
    s = sp.solve_univariate_inequality(sp.Abs(Af) < Bf, x, relational=False)
    partes = s.args if isinstance(s, sp.Union) else (s,)
    ext = [e for q in partes for e in (q.start, q.end) if e.is_finite]
    return s, partes, ext, all(sp.simplify(sp.Abs(Af.subs(x, e)) - Bf.subs(x, e)) == 0 for e in ext)
ok_ext = True
for Af, Bf in [(2 * x - 1, x + 2), (3 * x + 1, x + 5), (x**2 - 4, 3 * x), (x**2 - 5, sp.Integer(4)), (x**2 - 4, 3 * sp.Abs(x))]:
    s_, partes_, ext_, ok_ = extremos_cumplen(Af, Bf)
    medios = [q.inf + (q.sup - q.inf) / 2 for q in partes_]     # un punto de cada intervalo
    ok_ext &= ok_ and all(Bf.subs(x, e) > 0 for e in ext_) and all(Bf.subs(x, z) > 0 for z in medios)
V.ok(ok_ext,
     "cuándo sirve (comprobación): con A, B continuas, los extremos finitos de la solución de |A| < B cumplen |A| = B y B > 0 en la solución "
     "(cinco ejemplos, entre ellos |2x − 1| < x + 2)")
dos_int = sp.solve_univariate_inequality(sp.Abs(x**2 - 5) < 4, x, relational=False)
V.ok(dos_int == sp.Union(sp.Interval.open(-3, -1), sp.Interval.open(1, 3))
     and all(sp.Abs(e**2 - 5) == 4 for e in (-3, -1, 1, 3)),
     "cuándo sirve (comprobación): |x² − 5| < 4 da dos intervalos, (−3, −1) y (1, 3), y en los cuatro extremos |x² − 5| = 4")
borde = sp.solve_univariate_inequality(sp.Abs(x - 1) < 2 + sp.sqrt(x), x, relational=False)
V.ok(borde.start == 0 and sp.Abs(0 - 1) == 1 != 2 and not borde.left_open and borde.end == (7 + sp.sqrt(13)) / 2
     and abs(sp.N(sp.Abs(borde.end - 1) - (2 + sp.sqrt(borde.end)), 30)) < 1e-20,
     "cuándo sirve (comprobación): |x − 1| < 2 + √x tiene solución [0, (7 + √13)/2); en el borde x = 0, |0 − 1| = 1 ≠ 2, y el otro extremo sí cumple la igualdad")
V.ok(all(sp.Abs(Af.subs(x, z)) < Bf.subs(x, z) for Af, Bf, z in
         [(2 * x - 1, x + 2, 0), (x**2 - 5, sp.Integer(4), 2), (x**2 - 5, sp.Integer(4), -2), (x**2 - 4, 3 * x, 2)]),
     "cuándo sirve (comprobación): punto interior de cada intervalo, con la desigualdad estricta (x = 0; x = ±2 en |x² − 5| < 4; x = 2 en |x² − 4| < 3x)")
# La comprobación es necesaria, no suficiente: un extremo falso cumple la igualdad (la variación del oficial, a = −2)
a_ = sp.Symbol("a_", real=True)
V.ok(sp.Abs((3 * x - a_).subs({x: 1, a_: -2})) == (x + 4).subs(x, 1)
     and sp.solve_univariate_inequality(sp.Abs((3 * x - a_).subs(a_, -2)) < x + 4, x, relational=False)
     == sp.Interval.open(sp.Rational(-3, 2), 1),
     "cuándo sirve (comprobación): necesaria, no suficiente: |3x − a| < x + 4 con a = −2 cumple la igualdad en x = 1, pero 1 no es el extremo izquierdo")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
dos = sp.solve_univariate_inequality(sp.Abs(x - 1) + sp.Abs(x + 2) < 5, x, relational=False)
V.ok(sorted(sp.solve(x - 1, x) + sp.solve(x + 2, x)) == [-2, 1] and dos == sp.Interval.open(-3, 2),
     "cuándo no sirve: |x − 1| + |x + 2| < 5 se parte por los ceros −2 y 1 (solución −3 < x < 2)")
V.ok(all((abs(A) < abs(B)) == ((A - B) * (A + B) < 0) for A, B in pares),
     "cuándo no sirve: |A| < |B| ⇔ A² < B² ⇔ (A − B)(A + B) < 0")
p13 = probs["B2013-3"]


def n_soluciones(mv):
    """Número de soluciones reales distintas de |x² − 3x + 2| = mx."""
    sols = set()
    for signo in (1, -1):
        for r in sp.solve(sp.Eq(signo * (x**2 - 3 * x + 2), mv * x), x):
            if r.is_real and signo * (r**2 - 3 * r + 2) >= 0:
                sols.add(sp.nsimplify(r))
    return len(sols)


V.ok("|x^2 - 3x + 2| = mx" in p13["enunciado"] and "3 - 2\\sqrt{2}" in p13["respuesta_oficial"]
     and n_soluciones(sp.Rational(1, 10)) == 4 and n_soluciones(sp.Rational(1, 5)) == 2
     and 0 < sp.Rational(1, 10) < 3 - 2 * sp.sqrt(2) < sp.Rational(1, 5),
     "cita: MEXT 2013 · Sección 3, |x² − 3x + 2| = mx; 4 soluciones con m = 1/10 y 2 con m = 1/5 "
     "(clave oficial 0 < m < 3 − 2√2)")

# Elevar al cuadrado cuando B ≥ 0 es evidente y contiene una raíz: |A| ≤ B ⇔ A² ≤ B² (y con < igual), solo si B ≥ 0
V.ok(all(((abs(A) <= B) == (A**2 <= B**2)) and ((abs(A) < B) == (A**2 < B**2)) for A, B in pares if B >= 0)
     and any(((abs(A) < B) != (A**2 < B**2)) for A, B in pares if B < 0),
     "cuándo no sirve: con B ≥ 0, |A| ≤ B ⇔ A² ≤ B² (y con <); con B < 0 deja de valer")
p194 = probs["B2019-1-4"]
mm, rr = V.simbolos("m r")
# distancia del origen a la recta y = m(x − 5) + 3, es decir, m x − y − 5m + 3 = 0
dist = sp.Abs(-5 * mm + 3) / sp.sqrt(mm**2 + 1)
r_dato = sp.Integer(3)
cond = sp.solve_univariate_inequality(sp.Abs(3 - 5 * mm) <= r_dato * sp.sqrt(mm**2 + 1), mm, relational=False)
cuad = sp.solve_univariate_inequality((3 - 5 * mm)**2 <= r_dato**2 * (mm**2 + 1), mm, relational=False)
V.ok("y = m(x - 5) + 3" in p194["enunciado"] and "x^{2} + y^{2} = r^{2}" in p194["enunciado"]
     and sp.simplify(dist - sp.Abs(3 - 5 * mm) / sp.sqrt(mm**2 + 1)) == 0
     and cond == cuad == sp.Interval(0, sp.Rational(15, 8))
     and "15" in p194["clave"] and p194["clave"].strip().endswith("3"),
     "cita: MEXT 2019 · Sección 1 · Pregunta 4, la distancia |3 − 5m|/√(m² + 1) ≤ r se trata elevando al cuadrado: (3 − 5m)² ≤ r²(m² + 1) "
     "(clave oficial 15/8 y 3)")
p094 = probs["B2009-1-4"]
V.ok(r"\int_0^2 |x(x - 1)|dx" in p094["enunciado"]
     and sp.integrate(-x * (x - 1), (x, 0, 1)) + sp.integrate(x * (x - 1), (x, 1, 2)) == 1
     and p094["clave"].strip() == "1",
     "cita: MEXT 2009 · Sección 1 · Pregunta 4, ∫₀² |x(x − 1)| dx se parte en los ceros 0, 1: 1/6 + 5/6 = 1 (clave oficial)")
p193 = probs["B2019-3"]
f_, g_, h_ = sp.exp(x), 1 + x, 1 + x + x**2 / 2
V.ok(r"\int_{-1}^{0} |f(x) - g(x)|" in p193["enunciado"] and r"\int_{-1}^{0} |f(x) - h(x)|" in p193["enunciado"]
     and all(((f_ - g_).subs(x, z) > 0 and (h_ - f_).subs(x, z) > 0) for z in map(sp.Rational, ("-1", "-3/4", "-1/2", "-1/4", "-1/10")))
     and sp.integrate(f_ - g_, (x, -1, 0)) == sp.Rational(1, 2) - sp.exp(-1)
     and sp.integrate(h_ - f_, (x, -1, 0)) == sp.exp(-1) - sp.Rational(1, 3),
     "cita: MEXT 2019 · Sección 3, el signo de f − g y de h − f en [−1, 0) ya está establecido (g < f < h): I₁ = 1/2 − 1/e, I₂ = 1/e − 1/3 (clave oficial)")

V.fin()
