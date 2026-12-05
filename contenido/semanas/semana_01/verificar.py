"""Verificación del día 7 de la semana 1 (dia7.tex y respuestas_dia7.tex).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos de cada problema del mixto (bien puestos, respuesta única y limpia);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. que ningún problema del mixto dé la respuesta de un oficial (V.fila es la fila del día 7 en datos/dias.csv).
Modelo de estilo: contenido/oficiales/B2019-1-3/verificar.py.

Los cuatro problemas del mixto:
  1. f(x) = (3x − 1)/(x + 2), g(x) = (px + 1)/(3 − x), f(g(x)) = x: p = 2; u = g(√2), u³ + 1/u³ = 10√2
                                                               (ALG.COMP; ALG.RACI; ALG.SIM)
  2. |x² − 5x + 3| < x − 1: 2 + √2 < x < 3 + √5                (ALG.VABS; CUA.DESIG)
  3. √(x − 1) + √(5 − x) en [1, 5]: máx 2√2, mín 2             (ALG.RAD; CUA.VERT; ALG.AMGM; ALG.MONO)
  4. x² − 2kx − 2k + 7 = 0, raíces positivas con α² + β² = 34: k = 3
                                                               (CUA.VIETA; CUA.DISC)
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)
x, y_, p, k, a, s, d, w, u_ = V.simbolos("x y_ p k a s d w u_")
al, be = V.simbolos("alpha beta")
R = sp.S.Reals
r2, r5 = sp.sqrt(2), sp.sqrt(5)


def cero(expr):
    """expr = 0 exactamente (simplificación o 40 cifras)."""
    e = sp.simplify(expr)
    return e == 0 or (e.is_number and abs(sp.N(e, 40)) < sp.Float("1e-30"))


# =============================================================================================
# 0. Datos del día 7: los dos oficiales en frío, semana.json y el texto de los cuatro enunciados
# =============================================================================================
V.ok(V.fila["semana"] == "1" and V.fila["dia"] == "7" and V.fila["en_frio"].split() == ["B2016-1-4", "B2006-1-2"],
     "el día 7 de la semana 1 tiene los dos oficiales en frío B2016-1-4 y B2006-1-2")
sem_json = json.loads((Path(__file__).parent / "semana.json").read_text(encoding="utf-8"))
V.ok("problema largo" in sem_json["presentacion"] and "cada sub-tema abre con su herramienta" in sem_json["presentacion"]
     and sem_json.get("estado") == "terminado",
     "semana.json: presentación precisa y estado «terminado»")
dia7 = (Path(__file__).parent / "dia7.tex").read_text(encoding="utf-8")
mixto = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", dia7, re.S).group(1)
V.ok(len(re.findall(r"\\Intercalado\{", mixto)) == 4, "el mixto lleva cuatro problemas intercalados")
esencial = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
V.ok(8 <= len(re.findall(r"\\Esencial\{", esencial)) <= 12, "«Lo esencial» lleva entre 8 y 12 reglas")
V.ok("$A, B \\ge 0$" in esencial and "dominio de todos los radicandos originales" in esencial
     and ("con $a, b$ racionales" in esencial or "($a, b \\in \\mathbb{Q}$)" in esencial)
     and ("$d > 0$ racional" in esencial or "$d > 0$ es racional" in esencial)
     and "es continua y no se anula" in esencial and "u(\\alpha)\\,u(\\beta) > 0" in esencial
     and "Para $a \\neq 0$, con $s = a + \\frac{1}{a}$" in esencial
     and "recta no vertical" in esencial and "el discriminante de" in esencial
     and "signo de la suma y el producto" in esencial and "si $f$ es inyectiva" in esencial
     and "obliga a $g = f^{-1}$ en $D$" in esencial and "en el dominio de $f$" in esencial,
     "«Lo esencial»: hipótesis precisas en reglas 1 (donde A y B están definidas), 2 (A, B ≥ 0 y dominio de radicandos), 3 (d > 0 racional, a y b racionales), 4 (a ≠ 0), 6 (u continua que no se anula), 9 (recta no vertical y D de la diferencia) y 12 (f inyectiva, g = f⁻¹ en D)")
# Reglas 8, 10 y 11: coinciden con la Herramienta y con el «Lo que te llevas» de B2010-1
# (q como ordenada del vértice y cláusula del intervalo; a ≠ 0 y raíces complejas; D > 0 y radical acotado entre enteros)
V.ok("$q = c - \\frac{b^2}{4a}$" in esencial and "vértice $(p, q)$" in esencial
     and "$q$ es el mínimo si $a > 0$ y el máximo si $a < 0$" in esencial
     and "En un intervalo cerrado se sitúa $p$" in esencial and "$k = c" not in esencial,
     "«Lo esencial», regla 8: vértice $(p, q)$, q mínimo o máximo según el signo de a y la cláusula del intervalo cerrado (como CUA.VERT y B2010-1)")
V.ok("($a \\neq 0$; reales o complejas, y una doble cuenta dos veces)" in esencial and "$D = b^2 - 4ac \\ge 0$" in esencial
     and "Con $a > 0$ y $D > 0$ (raíces $\\alpha < \\beta$)" in esencial
     and "acotando el radical entre enteros y, si no basta, elevando al cuadrado miembros no negativos" in esencial
     and "se ordenan con cuadrados" not in esencial,
     "«Lo esencial», reglas 10 y 11: Vieta con a ≠ 0 y raíces complejas; D > 0 y raíces irracionales situadas acotando el radical entre enteros (como CUA.VIETA y CUA.DESIG)")
resp7 = (Path(__file__).parent / "respuestas_dia7.tex").read_text(encoding="utf-8")
V.ok("su conjugado $\\sqrt{A} - \\sqrt{B}$ es su inverso" in resp7 and "tiene inverso igual a su conjugado" not in resp7
     and "acotar cada radical entre enteros no basta" in resp7 and "ordenarlas con cuadrados" not in resp7
     and "obliga a $g = f^{-1}$" in resp7,
     "pistas del día 7: el conjugado √A − √B (con A − B = 1) es el inverso, las raíces del problema 2 no se separan acotando entre enteros y f(g(x)) = x obliga a g = f⁻¹")
for dato in (r"f(x) = \frac{3x - 1}{x + 2}", r"g(x) = \frac{px + 1}{3 - x}", r"u^3 + \frac{1}{u^3}",
             r"|x^2 - 5x + 3| < x - 1", r"y = \sqrt{x - 1} + \sqrt{5 - x}",
             r"x^2 - 2kx - 2k + 7 = 0", r"\alpha^2 + \beta^2 = 34"):
    V.ok(dato in mixto, f"el enunciado del mixto contiene «{dato}»")

# =============================================================================================
# 1. Mixto 1: f(x) = (3x − 1)/(x + 2), g(x) = (px + 1)/(3 − x), f(g(x)) = x ⇒ p = 2;
#             u = g(√2) = 1 + √2 ⇒ u³ + 1/u³ = 10√2
# =============================================================================================
f1 = (3 * x - 1) / (x + 2)
g1 = (p * x + 1) / (3 - x)
num1 = sp.expand(sp.numer(sp.together(f1.subs(x, g1) - x)))
sol_p1 = sp.solve(sp.Poly(num1, x).coeffs(), p, dict=True)
V.ok(sol_p1 == [{p: 2}] and 3 * 2 - (-1) * 1 == 7,
     "f inyectiva (ad − bc = 3·2 − (−1)·1 = 7 ≠ 0) y f(g(x)) = x para todo x ≠ 3 ⇔ p = 2",
     en=("respuestas_dia7", r"$f$ es inyectiva ($3 \cdot 2 - (-1) \cdot 1 = 7 \neq 0$)"))
sol_x1 = sp.solve(sp.Eq(y_, f1), x)
V.ok(len(sol_x1) == 1 and cero(sol_x1[0] - (2 * y_ + 1) / (3 - y_))
     and sp.expand(y_ * (x + 2) - (3 * x - 1) - (x * (y_ - 3) + 2 * y_ + 1)) == 0
     and sp.solve(sp.Eq(f1, 3), x) == [],
     "despeje: y = (3x − 1)/(x + 2) ⇔ x(y − 3) = −2y − 1 ⇔ x = (2y + 1)/(3 − y) (y ≠ 3)",
     en=[("respuestas_dia7", r"\M{y = \dfrac{3x - 1}{x + 2} \iff x\,(y - 3) = -2y - 1}"),
         ("respuestas_dia7", r"\M{x = \dfrac{2y + 1}{3 - y}}")])
f1inv = (2 * x + 1) / (3 - x)
g1s = g1.subs(p, 2)
V.ok(cero(f1.subs(x, f1inv) - x) and cero(f1inv.subs(x, f1) - x) and cero(g1s - f1inv)
     and sp.solve(sp.Eq(g1s, -2), x) == [],
     "f⁻¹(x) = (2x + 1)/(3 − x), coincide con g(x) para p = 2, y g nunca toma −2 (f(g(x)) = x vale para todo x ≠ 3)",
     en=("respuestas_dia7", r"$f^{-1}(x) = \dfrac{2x + 1}{3 - x}$; comparando con $g(x) = \dfrac{px + 1}{3 - x}$"))
u0 = sp.simplify(g1s.subs(x, r2))
V.ok(cero(u0 - (1 + r2))
     and sp.expand((2 * r2 + 1) * (3 + r2)) == 7 + 7 * r2 and sp.expand((3 - r2) * (3 + r2)) == 7
     and sp.expand(6 * r2 + 4 + 3 + r2 - (7 + 7 * r2)) == 0,
     "u = g(√2) = (2√2 + 1)/(3 − √2) = (7 + 7√2)/7 = 1 + √2",
     en=[("respuestas_dia7", r"\Ini{u = g(\sqrt{2})}{= \dfrac{2\sqrt{2} + 1}{3 - \sqrt{2}}"),
         ("respuestas_dia7", r"\Sig{= \dfrac{6\sqrt{2} + 4 + 3 + \sqrt{2}}{7}}"),
         ("respuestas_dia7", r"\Sig{= \dfrac{7 + 7\sqrt{2}}{7} = 1 + \sqrt{2}}")])
V.ok(cero(1 / u0 - (r2 - 1)) and sp.expand((r2 + 1) * (r2 - 1)) == 1,
     "1/u = 1/(√2 + 1) = √2 − 1 (conjugado = inverso)",
     en=("respuestas_dia7", r"\dfrac{1}{u} = \dfrac{1}{\sqrt{2} + 1} = \sqrt{2} - 1"))
s0 = sp.simplify(u0 + 1 / u0)
V.ok(cero(s0 - 2 * r2), "s = u + 1/u = (1 + √2) + (√2 − 1) = 2√2",
     en=("respuestas_dia7", r"s = u + \dfrac{1}{u} = (1 + \sqrt{2}) + (\sqrt{2} - 1) = 2\sqrt{2}"))
cubos = sp.simplify(u0**3 + 1 / u0**3)
V.ok(cero((u_ + 1 / u_)**3 - ((u_**3 + u_**-3) + 3 * (u_ + 1 / u_)))
     and cero((2 * r2)**3 - 16 * r2) and cero(s0**3 - 3 * s0 - 10 * r2) and cero(cubos - 10 * r2),
     "u³ + 1/u³ = s³ − 3s = (2√2)³ − 3·2√2 = 16√2 − 6√2 = 10√2",
     en=[("respuestas_dia7", r"\Ini{u^3 + \dfrac{1}{u^3}}{= s^3 - 3s = (2\sqrt{2})^3 - 3 \cdot 2\sqrt{2}}"),
         ("respuestas_dia7", r"\Sig{= 16\sqrt{2} - 6\sqrt{2} = 10\sqrt{2}}")])
V.ok(g1s.subs(x, 1) == sp.Rational(3, 2) and f1.subs(x, sp.Rational(3, 2)) == 1
     and cero(u0**3 - (7 + 5 * r2)) and cero(1 / u0**3 - (5 * r2 - 7))
     and cero((7 + 5 * r2) + (5 * r2 - 7) - 10 * r2),
     "comprobación: g(1) = 3/2, f(3/2) = 1; u³ = 7 + 5√2, 1/u³ = 5√2 − 7, suma 10√2",
     en=("respuestas_dia7", r"Comprobación: $g(1) = \frac{3}{2}$"))
V.ok(g1.subs({p: -2, x: 1}) == -sp.Rational(1, 2) and f1.subs(x, -sp.Rational(1, 2)) == -sp.Rational(5, 3)
     and f1.subs(x, -sp.Rational(1, 2)) != 1,
     "mixto 1, «Si se obtuvo p = −2»: g(1) = −1/2 y f(−1/2) = −5/3 ≠ 1")
V.confirmar("respuestas_dia7", "p", sol_p1[0][p])
V.confirmar("respuestas_dia7", "u", u0)
V.confirmar("respuestas_dia7", "s", s0)

# =============================================================================================
# 2. Mixto 2: |x² − 5x + 3| < x − 1  ⇒  2 + √2 < x < 3 + √5
# =============================================================================================
sol2 = sp.solve_univariate_inequality(sp.Abs(x**2 - 5 * x + 3) < x - 1, x, relational=False)
objetivo = sp.Interval.open(2 + r2, 3 + r5)
V.ok(sol2 == objetivo, "conjunto solución independiente (SymPy): (2 + √2, 3 + √5)")
doble = sp.Intersection(sp.solve_univariate_inequality(-(x - 1) < x**2 - 5 * x + 3, x, relational=False),
                        sp.solve_univariate_inequality(x**2 - 5 * x + 3 < x - 1, x, relational=False))
V.ok(doble == sol2 == objetivo,
     "|A| < B ⇔ −B < A < B con A = x² − 5x + 3 y B = x − 1: ambos lados tienen el mismo conjunto solución",
     en=("respuestas_dia7", r"La desigualdad equivale a la doble desigualdad"))
izq = sp.solve_univariate_inequality(x**2 - 4 * x + 2 > 0, x, relational=False)
der = sp.solve_univariate_inequality(x**2 - 6 * x + 4 < 0, x, relational=False)
V.ok(izq == sp.Union(sp.Interval.open(-sp.oo, 2 - r2), sp.Interval.open(2 + r2, sp.oo))
     and der == sp.Interval.open(3 - r5, 3 + r5) and sp.Intersection(izq, der) == objetivo,
     "las dos cuadráticas dan (−∞, 2 − √2) ∪ (2 + √2, ∞) y (3 − √5, 3 + √5), y su intersección es el objetivo")
V.ok(cero(sp.expand((x**2 - 5 * x + 3) + (x - 1) - (x**2 - 4 * x + 2))) and cero(sp.expand((x**2 - 5 * x + 3) - (x - 1) - (x**2 - 6 * x + 4))),
     "−(x − 1) < x² − 5x + 3 ⇔ x² − 4x + 2 > 0 y x² − 5x + 3 < x − 1 ⇔ x² − 6x + 4 < 0 (identidades)",
     en=[("respuestas_dia7", r"-(x - 1) < x^2 - 5x + 3 \iff x^2 - 4x + 2 > 0"),
         ("respuestas_dia7", r"x^2 - 5x + 3 < x - 1 \iff x^2 - 6x + 4 < 0")])
V.ok(sp.solveset(x**2 - 4 * x + 2, x, R) == sp.FiniteSet(2 - r2, 2 + r2) and (4 - 2) == 2,
     "x² − 4x + 2 = 0 ⇔ x = 2 ± √2, con D/4 = 4 − 2 = 2",
     en=("respuestas_dia7", r"x^2 - 4x + 2 = 0 \iff x = 2 \pm \sqrt{2}"))
V.ok(sp.solveset(x**2 - 6 * x + 4, x, R) == sp.FiniteSet(3 - r5, 3 + r5) and (9 - 4) == 5,
     "x² − 6x + 4 = 0 ⇔ x = 3 ± √5, con D/4 = 9 − 4 = 5",
     en=("respuestas_dia7", r"x^2 - 6x + 4 = 0 \iff x = 3 \pm \sqrt{5}"))
V.ok(izq == sp.Union(sp.Interval.open(-sp.oo, 2 - r2), sp.Interval.open(2 + r2, sp.oo)),
     "x² − 4x + 2 > 0 ⇔ x < 2 − √2 o x > 2 + √2",
     en=("respuestas_dia7", r"$x^2 - 4x + 2 > 0 \iff x < 2 - \sqrt{2}$ o $x > 2 + \sqrt{2}$"))
V.ok(der == sp.Interval.open(3 - r5, 3 + r5), "x² − 6x + 4 < 0 ⇔ 3 − √5 < x < 3 + √5",
     en=("respuestas_dia7", r"$x^2 - 6x + 4 < 0 \iff 3 - \sqrt{5} < x < 3 + \sqrt{5}$"))
V.ok((2 - r2 < 3 - r5) and (r5 < 1 + r2) and (5 < 3 + 2 * r2) and (1 < r2) and (2 < 2 * r2)
     and sp.expand((1 + r2)**2) == 3 + 2 * r2 and (r5 > 0 and 1 + r2 > 0),
     "2 − √2 < 3 − √5 ⇔ √5 < 1 + √2 ⇔ 5 < 3 + 2√2 ⇔ 1 < √2 (cuadrados de positivos)",
     en=[("respuestas_dia7", r"2 - \sqrt{2} < 3 - \sqrt{5} \iff \sqrt{5} < 1 + \sqrt{2}"),
         ("respuestas_dia7", r"\sqrt{5} < 1 + \sqrt{2} \iff 5 < 3 + 2\sqrt{2} \iff 1 < \sqrt{2}")])
V.ok(abs(float(2 - r2) - 0.586) < 5e-4 and abs(float(3 - r5) - 0.764) < 5e-4 and (2 - r2 < 3 - r5),
     "2 − √2 ≈ 0.59 < 3 − √5 ≈ 0.76: la primera rama no corta el intervalo",
     en=("respuestas_dia7", r"La primera rama, $x < 2 - \sqrt{2}$, no corta el intervalo"))
V.ok((3 - r5 < 2 + r2) and (2 + r2 < 3 + r5) and sp.Intersection(sp.Interval.open(2 + r2, sp.oo), sp.Interval.open(3 - r5, 3 + r5)) == objetivo,
     "3 − √5 < 2 + √2 < 3 + √5: la segunda rama corta el intervalo en (2 + √2, 3 + √5)",
     en=("respuestas_dia7", r"La segunda rama, $x > 2 + \sqrt{2}$, corta el intervalo"))
V.ok(abs(16 - 20 + 3) == 1 and 1 < 4 - 1 and abs(9 - 15 + 3) == 3 and not (3 < 3 - 1)
     and (4 in objetivo) and (3 not in objetivo),
     "x = 4 cumple (1 < 3) y x = 3 no (3 no es < 2)",
     en=("respuestas_dia7", r"Comprobación: $x = 4$ da"))
# los extremos del intervalo no pertenecen: en ellos |A| = B
for e in (2 + r2, 3 + r5):
    V.ok(cero(sp.Abs(e**2 - 5 * e + 3) - (e - 1)), f"en el extremo {e} se cumple |x² − 5x + 3| = x − 1 (desigualdad estricta: no entra)")

# =============================================================================================
# 3. Mixto 3: y = √(x − 1) + √(5 − x) en [1, 5]: máximo 2√2 en x = 3; mínimo 2 en x = 1 y x = 5
# =============================================================================================
y = sp.sqrt(x - 1) + sp.sqrt(5 - x)
u, v = sp.symbols("u v", positive=True)
dy = sp.simplify(sp.diff(y, x))
crit = sp.solve(sp.Eq(dy, 0), x)
vals = {1: y.subs(x, 1), 5: y.subs(x, 5)}
for c in crit:
    vals[c] = sp.simplify(y.subs(x, c))
V.ok(crit == [3] and cero(vals[3] - 2 * r2) and vals[1] == 2 and vals[5] == 2
     and max(vals.values(), key=lambda v: sp.N(v)) == 2 * r2 and min(vals.values(), key=lambda v: sp.N(v)) == 2,
     "independiente (derivada y extremos): único punto crítico x = 3, con y = 2√2; en x = 1 y x = 5, y = 2")
V.ok(sp.simplify(dy.subs(x, 2)) > 0 and sp.simplify(dy.subs(x, 4)) < 0,
     "y crece en (1, 3) y decrece en (3, 5): el mínimo está en los dos extremos y el máximo en x = 3")
V.ok(cero(y.subs(x, 3) - (sp.sqrt(2) + sp.sqrt(2))) and y.subs(x, 1) == 0 + 2 and y.subs(x, 5) == 2 + 0,
     "x = 3: √2 + √2; x = 1: 0 + 2; x = 5: 2 + 0",
     en=[("respuestas_dia7", r"Máximo: $x = 3$ da"), ("respuestas_dia7", r"Mínimo: $x = 1$ da")])
V.ok(sp.expand((x - 1) * (5 - x) - (-x**2 + 6 * x - 5)) == 0 and sp.expand(-x**2 + 6 * x - 5 - (4 - (x - 3)**2)) == 0,
     "w = (x − 1)(5 − x) = −x² + 6x − 5 = 4 − (x − 3)² (identidades en x)",
     en=("respuestas_dia7", r"w = -x^2 + 6x - 5 = 4 - (x - 3)^2"))
V.ok(sp.expand((sp.sqrt(u) + sp.sqrt(v))**2 - (u + v + 2 * sp.sqrt(u * v))) == 0 and (x - 1) + (5 - x) == 4
     and all(cero(y.subs(x, t0)**2 - (4 + 2 * sp.sqrt((t0 - 1) * (5 - t0)))) for t0 in (1, 2, sp.Rational(7, 2), 5)),
     "y² = (x − 1) + (5 − x) + 2√((x − 1)(5 − x)) = 4 + 2√w (para 1 ≤ x ≤ 5)",
     en=[("respuestas_dia7", r"\Ini[Cuadrado:]{y^2}{= (x - 1) + (5 - x) + 2\sqrt{(x - 1)(5 - x)}}"),
         ("respuestas_dia7", r"\Sig{= 4 + 2\sqrt{w}}")])
V.ok(sp.solveset(sp.Eq((x - 3)**2, 0), x, R) == sp.FiniteSet(3) and sp.solveset(sp.Eq((x - 3)**2, 4), x, R) == sp.FiniteSet(1, 5)
     and all(4 - (t - 3)**2 == w0 for t, w0 in ((3, 4), (1, 0), (5, 0))),
     "w = 4 solo en x = 3 y w = 0 solo en x = 1 y x = 5",
     en=("respuestas_dia7", r"$w = 4$ solo si $x = 3$"))
V.ok(sp.solve_univariate_inequality((x - 3)**2 <= 4, x, relational=False) == sp.Interval(1, 5)
     and sp.solve_univariate_inequality(sp.Abs(x - 3) <= 2, x, relational=False) == sp.Interval(1, 5),
     "en [1, 5], |x − 3| ≤ 2, es decir, 0 ≤ (x − 3)² ≤ 4 y 0 ≤ w ≤ 4",
     en=("respuestas_dia7", r"En $[1, 5]$, $|x - 3| \le 2$"))
V.ok(all(sp.simplify(4 + 2 * sp.sqrt(q) - lim) == 0 for q, lim in ((0, 4), (4, 8))) and sp.sqrt(8) == 2 * r2,
     "con √w ∈ [0, 2]: 4 ≤ 4 + 2√w ≤ 8 y √8 = 2√2",
     en=[("respuestas_dia7", r"0 \le \sqrt{w} \le 2 \implies 4 \le y^2"), ("respuestas_dia7", r"y \ge 0 \implies 2 \le y \le \sqrt{8} = 2\sqrt{2}")])
V.ok(all(sp.sqrt(t - 1) >= 0 and sp.sqrt(5 - t) >= 0 for t in (1, 2, 3, 4, 5)),
     "en [1, 5] los dos radicandos son no negativos y y ≥ 0",
     en=("respuestas_dia7", r"En $[1, 5]$ los dos radicandos son no negativos"))
# vía AMGM: (x − 1)(5 − x) ≤ ((x − 1 + 5 − x)/2)² = 4, con igualdad en x − 1 = 5 − x, es decir x = 3, que está en [1, 5]
V.ok(sp.simplify(((u + v) / 2)**2 - u * v - ((u - v) / 2)**2) == 0 and sp.solve(sp.Eq(x - 1, 5 - x), x) == [3],
     "AMGM sobre x − 1 y 5 − x: w ≤ ((x − 1 + 5 − x)/2)² = 4, con igualdad en x = 3 (da el máximo, no el mínimo)")
V.ok(min(y.subs(x, t) for t in (1, 5)) == 2 and y.subs(x, 3) > y.subs(x, 1),
     "AMGM no da el mínimo: la cota inferior 0 de w se alcanza en los extremos del intervalo")

# =============================================================================================
# 4. Mixto 4: x² − 2kx − 2k + 7 = 0, raíces positivas con α² + β² = 34 ⇒ k = 3 (k = −4: negativas)
# =============================================================================================
z = sp.Symbol("z")  # complejo: x real descartaría las raíces no reales
ecuacion = lambda kv: z**2 - 2 * kv * z - 2 * kv + 7  # noqa: E731
sk = sp.solve(sp.Eq(4 * k**2 + 4 * k - 14, 34), k)
V.ok(sorted(sk, key=sp.N) == [-4, 3], "4k² + 4k − 14 = 34 tiene exactamente k = −4 y k = 3",
     en=("respuestas_dia7", r"$k = -4$ o $k = 3$"))
Dk = k**2 - (7 - 2 * k)
reales = sp.solve_univariate_inequality(Dk >= 0, k, relational=False)
V.ok(sp.expand(Dk - (k**2 + 2 * k - 7)) == 0 and reales.contains(3) and reales.contains(-4),
     "D/4 = k² − (7 − 2k) = k² + 2k − 7 ≥ 0 se cumple tanto para k = 3 como para k = −4",
     en=("respuestas_dia7", r"\dfrac{D}{4} = k^2 - (7 - 2k) = k^2 + 2k - 7"))
V.ok(sp.expand((k + 4) * (k - 3) - (k**2 + k - 12)) == 0 and sp.expand((4 * k**2 + 4 * k - 14 - 34) - 4 * (k**2 + k - 12)) == 0,
     "4k² + 4k − 14 = 34 ⇔ k² + k − 12 = 0 ⇔ (k + 4)(k − 3) = 0 (identidades en k)",
     en=("respuestas_dia7", r"4k^2 + 4k - 14 = 34 \iff k^2 + k - 12 = 0"))
V.ok(sp.expand((al + be)**2 - 2 * al * be - (al**2 + be**2)) == 0
     and sp.expand((2 * k)**2 - 2 * (7 - 2 * k) - (4 * k**2 + 4 * k - 14)) == 0,
     "α² + β² = (α + β)² − 2αβ = 4k² − 2(7 − 2k) = 4k² + 4k − 14 (identidades)",
     en=[("respuestas_dia7", r"\Ini{\alpha^2 + \beta^2}{= (\alpha + \beta)^2 - 2\alpha\beta}"),
         ("respuestas_dia7", r"\Sig{= 4k^2 - 2(7 - 2k) = 4k^2 + 4k - 14}")])
ec = sp.Poly(x**2 - 2 * k * x - 2 * k + 7, x)
V.ok(ec.all_coeffs() == [1, -2 * k, 7 - 2 * k],
     "α + β = −b/a = 2k y αβ = c/a = 7 − 2k con a = 1, b = −2k, c = 7 − 2k",
     en=("respuestas_dia7", r"\alpha + \beta = 2k \qquad \alpha\beta = 7 - 2k"))
V.ok(Dk.subs(k, -4) == 16 - 8 - 7 == 1 and (7 - 2 * (-4)) == 15 and 2 * (-4) == -8
     and Dk.subs(k, 3) == 9 + 6 - 7 == 8 and (7 - 2 * 3) == 1 and 2 * 3 == 6,
     "k = −4: D/4 = 1 > 0, P = 15 > 0, S = −8 < 0 (negativas); k = 3: D/4 = 8 > 0, S = 6 > 0, P = 1 > 0 (positivas)",
     en=[("respuestas_dia7", r"\frac{D}{4} = 16 - 8 - 7"), ("respuestas_dia7", r"\frac{D}{4} = 9 + 6 - 7")])
raices3 = sp.roots(sp.Poly(ecuacion(3), z), multiple=True)
V.ok(sp.expand(ecuacion(3) - (z**2 - 6 * z + 1)) == 0
     and sorted(raices3, key=sp.N) == [3 - 2 * r2, 3 + 2 * r2]
     and all(sp.im(sp.N(q)) == 0 and sp.re(sp.N(q)) > 0 for q in raices3)
     and sp.sqrt(9) == 3 and sp.sqrt(8) == 2 * r2 and 3 > 2 * r2
     and sp.expand(sum(q**2 for q in raices3) - 34) == 0
     and sp.expand((3 + 2 * r2)**2 - (17 + 12 * r2)) == 0
     and sp.expand((3 - 2 * r2)**2 - (17 - 12 * r2)) == 0
     and (17 + 12 * r2) + (17 - 12 * r2) == 34,
     "con k = 3: x² − 6x + 1 = 0, raíces 3 ± 2√2 > 0 (3 = √9 > √8 = 2√2) y (3 + 2√2)² + (3 − 2√2)² = 34",
     en=[("respuestas_dia7", r"Comprobación ($k = 3$): $x^2 - 6x + 1 = 0$"),
         ("respuestas_dia7", r"\Ini{\alpha^2 + \beta^2}{= (3 + 2\sqrt{2})^2 + (3 - 2\sqrt{2})^2}"),
         ("respuestas_dia7", r"\Sig{= (17 + 12\sqrt{2}) + (17 - 12\sqrt{2}) = 34}")])
raices4 = sp.roots(sp.Poly(ecuacion(-4), z), multiple=True)
V.ok(sp.expand(ecuacion(-4) - (z + 3) * (z + 5)) == 0 and sorted(raices4, key=sp.N) == [-5, -3]
     and all(sp.im(sp.N(q)) == 0 and sp.re(sp.N(q)) < 0 for q in raices4)
     and (-3)**2 + (-5)**2 == 34,
     "mixto 4, «Si se obtuvo k = −4 y k = 3»: con k = −4, x² + 8x + 15 = (x + 3)(x + 5) = 0 da raíces reales negativas −3 y −5 con (−3)² + (−5)² = 34")
validos = [kv for kv in sk
           if all(sp.im(sp.N(q)) == 0 and sp.re(sp.N(q)) > 0 for q in sp.roots(sp.Poly(ecuacion(kv), z), multiple=True))
           and sp.expand(sum(q**2 for q in sp.roots(sp.Poly(ecuacion(kv), z), multiple=True)) - 34) == 0]
V.ok(validos == [3], "independiente (raíces explícitas): solo k = 3 da raíces reales positivas con α² + β² = 34")

# =============================================================================================
# 5. Ningún problema del mixto da la respuesta de un oficial (sin bypass)
# =============================================================================================
def _norm_clave(s):
    return re.sub(r"\s+", "", str(s)).replace(r"\dfrac", r"\frac")


claves = [(r["id"], [c.strip() for c in r["clave"].split(" | ")]) for r in C.leer_csv(C.DATOS / "problemas.csv")]
V.ok(len(claves) == 125, f"se comparan las 125 claves oficiales ({len(claves)})")

comprobaciones_resp = {
    1: [([2, 10 * r2], "par (p, u³ + 1/u³)")],
    2: [(["2 + \\sqrt{2} < x < 3 + \\sqrt{5}"], "intervalo normalizado (1 casilla)"),
        ([2 + r2, 3 + r5], "par de extremos (2 casillas)")],
    3: [([2 * r2, 3, 2], "terna (máx, x_máx, mín)"),
        ([2 * r2, 2], "par de extremos (máx, mín)")],
    4: [([3], "valor único k")],
}
for n, variantes in comprobaciones_resp.items():
    for resp, desc in variantes:
        choques = []
        comparadas = 0
        for oid, cl in claves:
            if len(cl) != len(resp):
                continue
            comparadas += 1
            if len(resp) == 2:
                ordenes = [resp, [resp[1], resp[0]]]
            else:
                ordenes = [resp]
            coincide = any(
                all((_norm_clave(v) == _norm_clave(o)) if isinstance(v, str) else V._coincide(v, o)
                    for v, o in zip(cand, cl))
                for cand in ordenes
            )
            if coincide:
                choques.append(oid)
        V.ok(comparadas > 0 and not choques,
             f"el problema {n} del mixto ({desc}) no da la respuesta de ningún oficial ({comparadas} claves de {len(resp)} casilla(s) comparadas)")

V.fin()
