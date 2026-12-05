"""Verificación de la Herramienta «Desigualdades cuadráticas» (CUA.DESIG).

Los renglones de la demostración son equivalencias con letras (a, b, c, α, β), que la máquina no
resuelve sola: aquí se cubren con identidades simbólicas (factorización, completar el cuadrado) y
con una comprobación exhaustiva en una malla de racionales para cada caso del Resultado
(D > 0, D = 0, D < 0, a > 0 y a < 0). También se comprueban las citas, los ejemplos de «Cuándo
sirve» y «Cuándo no sirve» y los datos de la figura.

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a, b, c, al, be = V.simbolos("x a b c alpha beta")
R = sp.S.Reals
F = a * x**2 + b * x + c

# Malla: tres coeficientes principales positivos, raíces racionales α < β de −3 a 3 en pasos de 1/2
# y 49 valores de x (de −6 a 6 en pasos de 1/4)
malla = [Fr(k, 4) for k in range(-24, 25)]
raices = [(Fr(p, 2), Fr(q, 2)) for p in range(-6, 7) for q in range(p + 1, 7)]
coefs = [Fr(1, 2), Fr(1), Fr(3)]

# =============================================================================================
# Resultado y demostración
# =============================================================================================
# Con α + β = −b/a y αβ = c/a, ax² + bx + c = a(x − α)(x − β)
V.ok(sp.expand(a * (x - al) * (x - be) - (a * x**2 - a * (al + be) * x + a * al * be)) == 0
     and sp.expand(F.subs({b: -a * (al + be), c: a * al * be}) - a * (x - al) * (x - be)) == 0,
     "f(x) = a(x − α)(x − β) cuando α + β = −b/a y αβ = c/a (las raíces de f)",
     en=("herramienta", "sean $\\alpha \\le \\beta$ las raíces: $f(x) = a(x - \\alpha)(x - \\beta)$"))
V.ok(all((a_ * (X - A) * (X - B) > 0) == (X < A or X > B)
         and (a_ * (X - A) * (X - B) < 0) == (A < X < B)
         and (a_ * (X - A) * (X - B) <= 0) == (A <= X <= B)
         and (a_ * (X - A) * (X - B) >= 0) == (X <= A or X >= B)
         for a_ in coefs for (A, B) in raices for X in malla),
     "D > 0, a > 0: f < 0 ⇔ α < x < β; f > 0 ⇔ x < α o x > β; con ≤ y ≥ entran los extremos (malla exhaustiva)")
V.ok(all((X - A) < 0 and (X - B) < 0 and a_ * (X - A) * (X - B) > 0
         for a_ in coefs for (A, B) in raices for X in malla if X < A),
     "x < α < β ⇒ x − α < 0, x − β < 0 y f(x) = a·(neg)·(neg) > 0",
     en=("herramienta", "Si $x < \\alpha$"))
V.ok(all((X - A) > 0 and (X - B) < 0 and a_ * (X - A) * (X - B) < 0
         for a_ in coefs for (A, B) in raices for X in malla if A < X < B),
     "α < x < β ⇒ x − α > 0, x − β < 0 y f(x) = a·(pos)·(neg) < 0",
     en=("herramienta", "Si $\\alpha < x < \\beta$"))
V.ok(all((X - A) > 0 and (X - B) > 0 and a_ * (X - A) * (X - B) > 0
         for a_ in coefs for (A, B) in raices for X in malla if X > B),
     "x > β > α ⇒ ambos factores positivos y f(x) > 0",
     en=("herramienta", "Si $x > \\beta$"))
# D = 0: f = a(x − α)² ≥ 0, y cero solo en α
V.ok(sp.expand(F.subs({b: -2 * a * al, c: a * al**2}) - a * (x - al)**2) == 0
     and all(a_ * (X - A)**2 >= 0 and ((a_ * (X - A)**2 == 0) == (X == A)) and ((a_ * (X - A)**2 > 0) == (X != A))
             for a_ in coefs for A in [Fr(p, 2) for p in range(-6, 7)] for X in malla),
     "D = 0: f = a(x − α)² ≥ 0, vale 0 solo en x = α y f > 0 salvo en x = α (Resultado)",
     en=("herramienta", "Si $D = 0$, $\\alpha = \\beta$"))
# D < 0: completar el cuadrado
V.ok(sp.expand(a * ((x + b / (2 * a))**2 + (4 * a * c - b**2) / (4 * a**2)) - F) == 0
     and sp.expand((4 * a * c - b**2) + (b**2 - 4 * a * c)) == 0,
     "completar el cuadrado: ax² + bx + c = a[(x + b/2a)² + (4ac − b²)/(4a²)], con 4ac − b² = −D",
     en=("herramienta", "Si $D < 0$:"))
V.ok(all(a_ * ((X + b_ / (2 * a_))**2 + (4 * a_ * c_ - b_**2) / (4 * a_**2)) > 0
         and a_ * X**2 + b_ * X + c_ > 0
         for a_ in coefs for b_ in (Fr(-2), Fr(0), Fr(1), Fr(3)) for c_ in (Fr(1), Fr(2), Fr(5))
         if b_**2 - 4 * a_ * c_ < 0 for X in malla),
     "D < 0, a > 0: f(x) > 0 para todo x de la malla (un cuadrado más una constante positiva)")
# En x = α y x = β, f vale 0: con ≤ y ≥ entran los extremos
V.ok(all(a_ * (A - A) * (A - B) == 0 and a_ * (B - A) * (B - B) == 0
         and (a_ * (A - A) * (A - B) >= 0) and (a_ * (A - A) * (A - B) <= 0)
         and (a_ * (B - A) * (B - B) >= 0) and (a_ * (B - A) * (B - B) <= 0)
         and not (a_ * (A - A) * (A - B) > 0) and not (a_ * (B - A) * (B - B) < 0)
         for a_ in coefs for (A, B) in raices),
     "f(α) = f(β) = 0: los extremos cumplen f ≤ 0 y f ≥ 0 pero no f < 0 ni f > 0; por eso con ≤ y ≥ entran",
     en=("herramienta", r"En $x = \alpha$ y en $x = \beta$, $f(x) = 0$"))
# a < 0: se aplica lo anterior a −f
V.ok(all(((-a_) * (X - A) * (X - B) > 0) == ((a_ * (X - A) * (X - B)) < 0) for a_ in coefs for (A, B) in raices for X in malla),
     "a < 0: f < 0 ⇔ −f > 0, y −f tiene coeficiente principal −a > 0: se aplica el Resultado a −f")
# a < 0
V.ok(all(((-a_) * (X - A) * (X - B) > 0) == (A < X < B) and ((-a_) * (X - A) * (X - B) < 0) == (X < A or X > B)
         for a_ in coefs for (A, B) in raices for X in malla)
     and all((f_ < 0) == (-f_ > 0) for f_ in malla),
     "a < 0: f < 0 ⇔ −f > 0; con f = (−a)(x − α)(x − β) (opuesto) la figura se invierte",
     en=("herramienta", "Si $a < 0$: $f(x) < 0 \\iff -f(x) > 0$"))
# la doble desigualdad
V.ok(all(((g < h < k) == (g < h and h < k)) for g in malla[::6] for h in malla[::6] for k in malla[::6]),
     "g < h < k ⇔ (g < h y h < k): se resuelve cada una y se interseca")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
p10 = probs["B2010-3"]
V.ok("x^2 - 3x - 10 < 0" in p10["enunciado"] and sorted(sp.solve(x**2 - 3 * x - 10, x)) == [-2, 5]
     and sp.solveset(x**2 - 3 * x - 10 < 0, x, R) == sp.Interval.open(-2, 5)
     and "(−2)" in p10["respuesta_oficial"] and "(5)" in p10["respuesta_oficial"],
     "cita: MEXT 2010 · Sección 3 usa x² − 3x − 10 < 0 ⇔ −2 < x < 5, con raíces −2 y 5 (clave oficial ② −2, ① 5)")
V.ok(sp.solveset(-x < x**2, x, R) == sp.Union(sp.Interval.open(-sp.oo, -1), sp.Interval.open(0, sp.oo))
     and sp.solveset(x**2 < 2 * x + 1, x, R) == sp.Interval.open(1 - sp.sqrt(2), 1 + sp.sqrt(2)),
     "−x < x² < 2x + 1 se separa en x² + x > 0 (x < −1 o x > 0) y x² − 2x − 1 < 0 (1 − √2 < x < 1 + √2)")
V.ok(sorted(sp.solve(x**2 - 2 * x - 3, x)) == [-1, 3]
     and sp.solveset(x**2 - 2 * x - 3 >= 0, x, R) == sp.Union(sp.Interval(-sp.oo, -1), sp.Interval(3, sp.oo)),
     "x² − 2x − 3 ≥ 0 ⇔ x ≤ −1 o x ≥ 3 (para que √(x² − 2x − 3) sea real)")
V.ok(sp.discriminant(x**2 - 2 * x + 3, x) == -8 and sp.solveset(x**2 - 2 * x + 3 > 0, x, R) == R,
     "x² − 2x + 3 > 0 para todo x, porque D = −8 < 0")

# Remisiones hacia adelante: cada una usa de verdad una desigualdad cuadrática (clave oficial y SymPy)
def fuera_de(a, b):
    return sp.Union(sp.Interval.open(-sp.oo, a), sp.Interval.open(b, sp.oo))


f23 = x**3 / 3 - 2 * x**2 + 3 * x - sp.Rational(4, 3)
V.ok(sp.expand(sp.Rational(1, 3) * (x - 1)**2 * (x - 4) - f23) == 0
     and sp.factor(sp.diff(f23, x)) == (x - 1) * (x - 3)
     and sp.solveset(sp.diff(f23, x) > 0, x, R) == fuera_de(1, 3)
     and sp.solveset(sp.diff(f23, x) < 0, x, R) == sp.Interval.open(1, 3)
     and "increasing" in probs["B2023-2"]["clave"] and "decreasing" in probs["B2023-2"]["clave"],
     "cita B2023-2: f'(x) = x² − 4x + 3 = (x − 1)(x − 3); f' > 0 ⇔ x < 1 o x > 3 (crece), f' < 0 entre 1 y 3 (decrece), como la clave")
m = sp.Symbol("m", real=True)
def n_raices(mv):
    """Número de soluciones reales distintas de |x² − 3x + 2| = m·x (por SymPy, tramo a tramo)."""
    sols = set()
    for sg in (1, -1):
        for r_ in sp.solve(sp.Eq(sg * (x**2 - 3 * x + 2), mv * x), x):
            if r_.is_real and sg * (r_**2 - 3 * r_ + 2) >= 0:
                sols.add(sp.nsimplify(r_))
    return len(sols)


V.ok(sp.solveset((3 - m)**2 - 8 > 0, m, R) == fuera_de(3 - 2 * sp.sqrt(2), 3 + 2 * sp.sqrt(2))
     and sp.Intersection(sp.solveset((3 - m)**2 - 8 > 0, m, R), sp.Interval.open(0, 1)) == sp.Interval.open(0, 3 - 2 * sp.sqrt(2))
     and [n_raices(sp.Rational(k, 100)) for k in (5, 10, 17)] == [4, 4, 4]
     and [n_raices(sp.Rational(k, 100)) for k in (18, 25, 50)] == [2, 2, 2]
     and r"3 - 2\sqrt{2}" in probs["B2013-3"]["clave"],
     "cita B2013-3: (3 − m)² − 8 > 0 es una cuadrática en m con raíces 3 ± 2√2 y, con 0 < m < 1, deja 0 < m < 3 − 2√2: "
     "cuatro soluciones para m = 0.05, 0.10, 0.17 y dos para m = 0.18, 0.25, 0.5 (clave)")
V.ok(sp.expand((3 - 5 * m)**2 - 3**2 * (m**2 + 1)) == 16 * m**2 - 30 * m
     and sp.solveset(16 * m**2 - 30 * m <= 0, m, R) == sp.Interval(0, sp.Rational(15, 8))
     and r"\dfrac{15}{8}" in probs["B2019-1-4"]["clave"],
     "cita B2019-1-4: la distancia del origen a la recta, |3 − 5m| ≤ r√(m² + 1), da una cuadrática en m (con r = 3, 16m² − 30m ≤ 0 ⇔ 0 ≤ m ≤ 15/8, clave)")
V.ok(sp.solveset(x * (x - 2) < 8, x, R) == sp.Interval.open(-2, 4)
     and sp.Intersection(sp.solveset(x * (x - 2) < 8, x, R), sp.Interval.open(2, sp.oo)) == sp.Interval.open(2, 4)
     and probs["B2014-1-4"]["clave"].replace(" ", "") == "2|4",
     "cita B2014-1-4: al quitar los logaritmos queda x(x − 2) < 8, es decir, −2 < x < 4, que se interseca con el dominio x > 2 (clave 2 y 4)")
u = sp.Symbol("u", real=True)
V.ok(sp.solveset(u**2 >= 4, u, R) == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval(2, sp.oo))
     and "100" in probs["B2015-1-1"]["clave"] and r"\dfrac{1}{100}" in probs["B2015-1-1"]["clave"],
     "cita B2015-1-1: el discriminante da una cuadrática en u = log(b/a): u² ≥ 4 ⇔ u ≤ −2 o u ≥ 2 (clave: 100 y 1/100)")
V.ok(sp.factor(x**3 - 2 * x**2 + x - 2) == (x - 2) * (x**2 + 1) and sp.discriminant(x**2 + 1, x) == -4
     and sp.solveset(x**2 + 1 > 0, x, R) == R
     and sp.solveset((x - 2) * (x**2 + 1) > 0, x, R) == sp.Interval.open(2, sp.oo)
     and "x > 2" in probs["B2013-2"]["clave"],
     "cita B2013-2: F = x³ − 2x² + x − 2 = (x − 2)(x² + 1); x² + 1 tiene D = −4 < 0, siempre positivo, y F > 0 ⇔ x > 2 (clave)")
V.ok(all(a_ * X**2 + b_ * X + c_ >= 0
         for a_ in coefs for b_ in (Fr(-2), Fr(0), Fr(2)) for c_ in (Fr(1), Fr(2), Fr(3))
         if b_**2 - 4 * a_ * c_ <= 0 for X in malla)
     and sp.solveset(x**2 - 2 * x + 1 >= 0, x, R) == R,
     "para f(x) ≥ 0 siempre (a > 0) basta D ≤ 0 (incluye D = 0)")
# Casos degenerados: D = 0 ⇒ f ≤ 0 solo en la raíz doble; D < 0 ⇒ f ≤ 0 sin solución
V.ok(all(((a_ * (X - A)**2 <= 0) == (X == A)) and not (a_ * (X - A)**2 < 0)
         for a_ in coefs for A in [Fr(p, 2) for p in range(-6, 7)] for X in malla)
     and sp.solveset(x**2 - 2 * x + 1 <= 0, x, R) == sp.FiniteSet(1)
     and sp.solveset(x**2 - 2 * x + 3 <= 0, x, R) == sp.EmptySet
     and all(a_ * X**2 + b_ * X + c_ > 0
             for a_ in coefs for b_ in (Fr(-2), Fr(0), Fr(1), Fr(3)) for c_ in (Fr(1), Fr(2), Fr(5))
             if b_**2 - 4 * a_ * c_ < 0 for X in malla),
     "D = 0: f ≤ 0 solo en la raíz doble (x² − 2x + 1 ≤ 0 ⇔ x = 1); D < 0: f ≤ 0 no tiene solución (x² − 2x + 3 ≤ 0)")
# Raíz irracional: acotar el radical entre enteros; elevar al cuadrado solo con miembros no negativos
V.ok(2 < sp.sqrt(5) < 3 and 4 < 5 < 9 and -1 < 2 - sp.sqrt(5) < 0,
     "irracionales: 2 < √5 < 3 (4 < 5 < 9) da −1 < 2 − √5 < 0 (ejemplo de «Cuándo sirve»)")
V.ok(-1 < 1 - sp.sqrt(2) and (1 - sp.sqrt(2))**2 < (-1)**2 and not ((1 - sp.sqrt(2))**2 > (-1)**2),
     "elevar al cuadrado con negativos invierte el orden (−1 < 1 − √2 pero (1 − √2)² < (−1)²): solo se eleva con miembros no negativos")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
V.ok(sp.solveset(x**2 > 3 * x, x, R) == sp.Union(sp.Interval.open(-sp.oo, 0), sp.Interval.open(3, sp.oo))
     and sp.solveset(x**2 > 4, x, R) == sp.Union(sp.Interval.open(-sp.oo, -2), sp.Interval.open(2, sp.oo))
     and sp.solveset(x > 3, x, R) != sp.solveset(x**2 > 3 * x, x, R) and sp.solveset(x > 2, x, R) != sp.solveset(x**2 > 4, x, R)
     and -1 in sp.solveset(x**2 > 3 * x, x, R) and -1 not in sp.solveset(x > 3, x, R)
     and -3 in sp.solveset(x**2 > 4, x, R) and -3 not in sp.solveset(x > 2, x, R),
     "dividir entre x o sacar raíz pierde ramas: x² > 3x no es x > 3 (falta x < 0) y x² > 4 no es x > 2 (falta x < −2)")
frac = sp.solveset((x - 1) / (x + 2) > 0, x, R)
V.ok(frac == sp.Union(sp.Interval.open(-sp.oo, -2), sp.Interval.open(1, sp.oo))
     and sp.solveset((x - 1) * (x + 2) > 0, x, R) == frac
     and all((((X - 1) / (X + 2) > 0) == ((X - 1) * (X + 2) > 0)) for X in malla if X != -2),
     "(x − 1)/(x + 2) > 0 ⇔ (x − 1)(x + 2) > 0 ⇔ x < −2 o x > 1 (cociente y producto, mismo signo)")
# El límite real: multiplicar por x + 2 sin conocer su signo da x > 1 y pierde la rama x < −2
V.ok(sp.solveset(x - 1 > 0, x, R) == sp.Interval.open(1, sp.oo)
     and frac - sp.solveset(x - 1 > 0, x, R) == sp.Interval.open(-sp.oo, -2),
     "multiplicar (x − 1)/(x + 2) > 0 por x + 2 da x − 1 > 0 (x > 1): se pierde exactamente la rama x < −2")
V.ok(sp.cancel((x - 1) / (x + 2) * (x + 2)**2 - (x - 1) * (x + 2)) == 0
     and all((X + 2)**2 > 0 for X in malla if X != -2)
     and sp.solveset((x - 1) * (x + 2) > 0, x, R) - sp.FiniteSet(-2) == frac,
     "por (x + 2)² > 0 (x ≠ −2) se conserva el sentido: (x − 1)(x + 2) > 0 con x ≠ −2 ⇔ x < −2 o x > 1")

# =============================================================================================
# Forma (§11 y §8): \dfrac solo en una Cuenta o en display; Resultado ≤ 8 líneas
# =============================================================================================
import re  # noqa: E402

tex = (Path(__file__).resolve().parent / "herramienta.tex").read_text(encoding="utf-8")
tex_sc = "\n".join(l.split("%", 1)[0] if not l.lstrip().startswith("%") else "" for l in tex.splitlines())
prosa = re.sub(r"\\begin\{Cuenta\}.*?\\end\{Cuenta\}", "", tex_sc, flags=re.S)
prosa = re.sub(r"\\\[.*?\\\]", "", prosa, flags=re.S)
V.ok("\\dfrac" not in prosa,
     "§11: ningún \\dfrac en la prosa (solo dentro de una Cuenta o de una fórmula en display)")
resultado = re.search(r"\\begin\{Resultado\}(.*?)\\end\{Resultado\}", tex_sc, flags=re.S).group(1)
n_display = len(re.findall(r"\\\\", re.search(r"\\\[(.*?)\\\]", resultado, flags=re.S).group(1))) + 1
visible = re.sub(r"\\\[.*?\\\]", "", resultado, flags=re.S)     # sin el display
visible = re.sub(r"\\[a-zA-Z]+", "", visible)                    # sin las macros
visible = re.sub(r"\s+", " ", re.sub(r"[{}$]", "", visible)).strip()
# Medida orientativa, calibrada con la vista previa: el recuadro del Resultado, junto a la figura
# lateral, admite unas 45 letras visibles por renglón (266 letras = 6 renglones en la previa); se mantiene la
# medida prudente de 45, sin ajustarla al texto, para que el Resultado quede holgado dentro de las 8 líneas
lineas_res = -(-len(visible) // 45) + n_display
V.ok(lineas_res <= 8,
     f"§8: Resultado ≤ 8 líneas (≈ {lineas_res}: {len(visible)} letras de prosa + {n_display} de display)")
V.ok(sp.factor(x**3 - x) == x * (x - 1) * (x + 1) and sorted(sp.solve(x**3 - x, x)) == [-1, 0, 1]
     and sp.solveset(x**3 - x > 0, x, R) == sp.Union(sp.Interval.open(-1, 0), sp.Interval.open(1, sp.oo)),
     "x³ − x = x(x − 1)(x + 1) > 0 ⇔ −1 < x < 0 o x > 1 (cuatro tramos, raíces −1, 0 y 1)")

# =============================================================================================
# Figura (figuras/herramienta.tex): f = 0.35 (x + 1.6)(x − 2.4); ventana x ∈ [−2.8, 3.6], y ∈ [−1.9, 2.8]
# =============================================================================================
fg = sp.Rational(7, 20) * (x + sp.Rational(8, 5)) * (x - sp.Rational(12, 5))
V.ok(sorted(sp.solve(fg, x)) == [sp.Rational(-8, 5), sp.Rational(12, 5)] and sp.expand(fg).coeff(x, 2) > 0
     and fg.subs(x, sp.Rational(2, 5)) == sp.Rational(-7, 5),
     "figura: a = 7/20 > 0, raíces −1.6 y 2.4, vértice (0.4, −1.4)")
V.ok(all(fg.subs(x, sp.Rational(X, 100)) < sp.Rational(28, 10) for X in (-275, 355))
     and fg.subs(x, sp.Rational(2, 5)) > sp.Rational(-19, 10),
     "figura: la parábola dibujada (x de −2.75 a 3.55) cabe en la ventana (−1.9 ≤ y ≤ 2.8)")
V.ok(fg.subs(x, sp.Rational(-23, 10)) > sp.Rational(1, 2) and fg.subs(x, sp.Rational(2, 5)) < 0
     and fg.subs(x, sp.Rational(31, 10)) > sp.Rational(1, 2)
     and sp.Rational(-23, 10) < -sp.Rational(8, 5) and sp.Rational(31, 10) > sp.Rational(12, 5),
     "figura: signos + en x = −2.3 < α y en x = 3.1 > β (y = 0.5, bajo la rama) y − en x = 0.4, como los rótulos")

V.fin()
