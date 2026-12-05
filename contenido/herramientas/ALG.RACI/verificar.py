"""Verificación de la Herramienta «Racionalización y conjugados» (ALG.RACI).

Los renglones de la demostración usan letras (A, B, p, q, d, a, b): se cubren con símbolos de signo
conocido, con una malla exhaustiva de racionales y con identidades simbólicas. También se comprueban
los ejemplos de «Cuándo sirve» y de «Cuándo no sirve» (raíz cúbica y el doble producto de una ecuación con radicales).

Uso:  python contenido/herramientas/ALG.RACI/verificar.py
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import comun  # noqa: E402
from verif import Item, sp  # noqa: E402

V = Item(__file__)
n, = V.simbolos("n")
Ap, Bp = sp.symbols("Ap Bp", nonnegative=True)
p, q = sp.symbols("p q", real=True)
dp = sp.Symbol("dp", positive=True)

# =============================================================================================
# Resultado y demostración
# =============================================================================================
V.ok(sp.expand((sp.sqrt(Ap) + sp.sqrt(Bp)) * (sp.sqrt(Ap) - sp.sqrt(Bp))) == Ap - Bp
     and sp.sqrt(Ap)**2 == Ap and sp.sqrt(Bp)**2 == Bp,
     "(√A + √B)(√A − √B) = (√A)² − (√B)² = A − B para A, B ≥ 0",
     en=("herramienta", r"\Ini{\bigl(\sqrt{A} + \sqrt{B}\bigr)\bigl(\sqrt{A} - \sqrt{B}\bigr)}"))

# √A = √B ⇒ A = B (elevar al cuadrado): contrarrecíproco comprobado en una malla de 0 a 6 en pasos de 1/4
malla = [Fr(k, 4) for k in range(0, 25)]
V.ok(all((A == B) == (sp.sqrt(sp.Rational(A.numerator, A.denominator)) == sp.sqrt(sp.Rational(B.numerator, B.denominator)))
         for A in malla for B in malla),
     "√A = √B ⇔ A = B (malla de 625 pares): con A ≠ B, √A − √B ≠ 0",
     en=("herramienta", r"$\sqrt{A} - \sqrt{B} \neq 0$, porque"))

V.ok(all(sp.simplify(1 / (sp.sqrt(sp.Rational(A.numerator, A.denominator)) - sp.sqrt(sp.Rational(B.numerator, B.denominator)))
                     - (sp.sqrt(sp.Rational(A.numerator, A.denominator)) + sp.sqrt(sp.Rational(B.numerator, B.denominator)))
                     / (sp.Rational(A.numerator, A.denominator) - sp.Rational(B.numerator, B.denominator))) == 0
         for A in malla[::3] for B in malla[::3] if A != B)
     and sp.simplify(1 / (sp.sqrt(Ap) - sp.sqrt(Bp)) - (sp.sqrt(Ap) + sp.sqrt(Bp)) / (Ap - Bp)) == 0
     and sp.simplify((sp.sqrt(Ap) + sp.sqrt(Bp)) / ((sp.sqrt(Ap) - sp.sqrt(Bp)) * (sp.sqrt(Ap) + sp.sqrt(Bp)))
                     - (sp.sqrt(Ap) + sp.sqrt(Bp)) / (Ap - Bp)) == 0,
     "1/(√A − √B) = (√A + √B)/((√A − √B)(√A + √B)) = (√A + √B)/(A − B)",
     en=("herramienta", r"\Ini{\dfrac{1}{\sqrt{A} - \sqrt{B}}}"))
V.ok(sp.expand((p + q * sp.sqrt(dp)) * (p - q * sp.sqrt(dp))) == p**2 - q**2 * dp and sp.sqrt(dp)**2 == dp
     and sp.simplify(1 / (p + q * sp.sqrt(dp)) - (p - q * sp.sqrt(dp)) / (p**2 - q**2 * dp)) == 0,
     "(p + q√d)(p − q√d) = p² − q²d y 1/(p + q√d) = (p − q√d)/(p² − q²d)",
     en=("herramienta", r"$\bigl(p + q\sqrt{d}\bigr)\bigl(p - q\sqrt{d}\bigr) = p^2 - q^2 d$"))

# p² − q²d ≠ 0 con √d irracional: se comprueba el recíproco (p² = q²d con q ≠ 0 ⇒ √d = |p/q|)
V.ok(sp.solve(sp.Eq(p**2, q**2 * dp), p) == [-q * sp.sqrt(dp), q * sp.sqrt(dp)] or
     set(sp.solve(sp.Eq(p**2, q**2 * dp), p)) == {-q * sp.sqrt(dp), q * sp.sqrt(dp)},
     "p² = q²d ⇔ p = ±q√d: con q ≠ 0, √d = |p/q| sería racional; con q = 0 queda p² > 0",
     en=("herramienta", r"$p^2 - q^2 d \neq 0$: si $q \neq 0$"))
V.ok(sp.sqrt(2).is_irrational and sp.sqrt(6).is_irrational and sp.sqrt(4).is_rational,
     "hipótesis: √2 y √6 irracionales (2 y 6 no son cuadrados); √4 = 2 es racional, de modo que d = 4 queda excluido")

# Unicidad: a + b√d = a′ + b′√d ⇒ (b − b′)√d = a′ − a, y si b ≠ b′, √d = (a′ − a)/(b − b′)
a1, b1, a2, b2 = sp.symbols("a1 b1 a2 b2", real=True)
V.ok(sp.expand((a1 + b1 * sp.sqrt(dp)) - (a2 + b2 * sp.sqrt(dp)) + (a2 - a1) - (b1 - b2) * sp.sqrt(dp)) == 0,
     "a + b√d = a′ + b′√d ⇔ (b − b′)√d = a′ − a",
     en=("herramienta", r"Si $a + b\sqrt{d} = a' + b'\sqrt{d}$, entonces"))
V.ok(sp.solve(sp.Eq((b1 - b2) * sp.sqrt(dp), a2 - a1), dp**sp.Rational(1, 2)) == [(a2 - a1) / (b1 - b2)],
     "(b − b′)√d = a′ − a ⇔ √d = (a′ − a)/(b − b′) si b ≠ b′, y entonces √d sería racional: absurdo",
     en=("herramienta", r"Si $b \neq b'$, $\sqrt{d}"))

# =============================================================================================
# Cuándo sirve
# =============================================================================================
V.ok(sp.simplify((sp.sqrt(3) - sp.sqrt(2)) * (sp.sqrt(3) + sp.sqrt(2))) == 1
     and sp.simplify((sp.sqrt(3) + sp.sqrt(2))**3 / (sp.sqrt(3) - sp.sqrt(2)) - (sp.sqrt(3) + sp.sqrt(2))**4) == 0
     and sp.simplify((sp.sqrt(n + 1) - sp.sqrt(n)) * (sp.sqrt(n + 1) + sp.sqrt(n)) - 1) == 0,
     "cuándo sirve: 3 − 2 = 1 y (n + 1) − n = 1: el conjugado es el inverso")
npos = sp.Symbol("npos", positive=True)
V.ok(sp.simplify(sp.sqrt(npos + 1) - sp.sqrt(npos) - 1 / (sp.sqrt(npos + 1) + sp.sqrt(npos))) == 0
     and all(1 / (sp.sqrt(k + 1) + sp.sqrt(k)) > 1 / (sp.sqrt(k + 2) + sp.sqrt(k + 1)) for k in range(1, 40)),
     "cuándo sirve: √(n + 1) − √n = 1/(√(n + 1) + √n), y el denominador crece con n: la diferencia decrece")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
c2 = sp.cbrt(2)
V.ok(sp.expand((c2 - 1) * (c2**2 + c2 + 1)) == 1 and sp.simplify(1 / (c2 - 1) - (sp.cbrt(4) + c2 + 1)) == 0
     and sp.cbrt(4) == c2**2,
     "cuándo no sirve: x³ − y³ = (x − y)(x² + xy + y²) con x = ∛2, y = 1: 1/(∛2 − 1) = ∛4 + ∛2 + 1")
xx, yy = V.simbolos("xx yy")
V.ok(sp.expand((xx - yy) * (xx**2 + xx * yy + yy**2) - (xx**3 - yy**3)) == 0, "cuándo no sirve: x³ − y³ = (x − y)(x² + xy + y²)")
# doble producto de una ecuación con radicales: √(6 + √a)·√(6 − √a) = √(36 − a) en 0 ≤ a ≤ 36
aa = sp.Symbol("aa", nonnegative=True)
V.ok(sp.expand((6 + sp.sqrt(aa)) * (6 - sp.sqrt(aa))) == 36 - aa
     and all(abs(sp.N(sp.sqrt(6 + sp.sqrt(v)) * sp.sqrt(6 - sp.sqrt(v)) - sp.sqrt(36 - v), 40)) < sp.Float("1e-30")
             for v in (0, 1, 4, 10, 35, 36)),
     "cuándo no sirve: √(6 + √a)·√(6 − √a) = √(36 − a) (0 ≤ a ≤ 36): el conjugado entra en el doble producto",
     en=("herramienta", r"\sqrt{6 + \sqrt{a}}\,\sqrt{6 - \sqrt{a}} = \sqrt{36 - a}"))
# =============================================================================================
# La señal «conjugado = inverso» en sus otras formas, los límites y las remisiones
# =============================================================================================
# 5 ± 2√6 = (√3 ± √2)²: norma 1
V.ok(sp.expand((sp.sqrt(3) + sp.sqrt(2))**2) == 5 + 2 * sp.sqrt(6) and sp.expand((sp.sqrt(3) - sp.sqrt(2))**2) == 5 - 2 * sp.sqrt(6)
     and 5**2 - 2**2 * 6 == 1,
     "5 ± 2√6 = (√3 ± √2)², con p² − q²d = 25 − 24 = 1",
     en=("herramienta", r"$5 \pm 2\sqrt{6} = \bigl(\sqrt{3} \pm \sqrt{2}\bigr)^2$"))
# p² − q²d = 1: el conjugado es el inverso (misma fórmula del Resultado), con ejemplos del corpus
V.ok(sp.simplify(1 / (p + q * sp.sqrt(dp)) - (p - q * sp.sqrt(dp)) / (p**2 - q**2 * dp)) == 0
     and all(sp.expand((pp + qq * sp.sqrt(dd)) * (pp - qq * sp.sqrt(dd))) == 1
             and sp.simplify(1 / (pp + qq * sp.sqrt(dd)) - (pp - qq * sp.sqrt(dd))) == 0
             for pp, qq, dd in ((5, 2, 6), (2, 1, 3), (3, 2, 2), (7, 4, 3)))
     and all(pp**2 - qq**2 * dd == 1 for pp, qq, dd in ((5, 2, 6), (2, 1, 3), (3, 2, 2), (7, 4, 3))),
     "p² − q²d = 1 ⇒ el conjugado p − q√d es el inverso de p + q√d (5 ± 2√6, 2 ± √3, 3 ± 2√2, 7 ± 4√3)")
# con variable: (√(x²+1) + x)(√(x²+1) − x) = 1 para todo x real (también negativo)
xr = sp.Symbol("xr", real=True)
V.ok(sp.simplify(sp.sqrt(xr**2 + 1)**2 - xr**2) == 1
     and sp.expand((sp.sqrt(xr**2 + 1) + xr) * (sp.sqrt(xr**2 + 1) - xr)) == 1
     and all(sp.simplify((sp.sqrt(v**2 + 1) + v) * (sp.sqrt(v**2 + 1) - v)) == 1 for v in (-3, -1, 0, sp.Rational(1, 2), 2, 5)),
     "(√(x² + 1) + x)(√(x² + 1) − x) = (x² + 1) − x² = 1 para todo x real",
     en=("herramienta", r"\bigl(\sqrt{x^2 + 1} + x\bigr)\bigl(\sqrt{x^2 + 1} - x\bigr) = 1"))
# telescópica: Σ_{k=1}^n 1/(√(k+1) + √k) = √(n+1) − 1
kk = sp.Symbol("kk", positive=True)
V.ok(sp.simplify(1 / (sp.sqrt(kk + 1) + sp.sqrt(kk)) - (sp.sqrt(kk + 1) - sp.sqrt(kk))) == 0
     and all(abs(sp.N(sum(1 / (sp.sqrt(j + 1) + sp.sqrt(j)) for j in range(1, nn + 1)) - (sp.sqrt(nn + 1) - 1), 40)) < sp.Float("1e-30")
             for nn in range(1, 31)),
     "Σ_{k=1}^n 1/(√(k+1) + √k) = Σ (√(k+1) − √k) = √(n+1) − 1 (n = 1…30; telescópica)")
# √d irracional si d es un entero positivo que no es cuadrado perfecto (d = 2…400); d = 6
V.ok(all(sp.sqrt(dd).is_irrational for dd in range(2, 101) if sp.integer_nthroot(dd, 2)[1] is False)
     and all(sp.sqrt(dd).is_rational for dd in range(1, 101) if sp.integer_nthroot(dd, 2)[1])
     and sp.sqrt(6).is_irrational,
     "√d irracional ⇔ d entero positivo no cuadrado perfecto (d ≤ 100): √6 lo es")
# límites: A − B = −1 da el opuesto; con √4 la escritura no es única
V.ok(sp.simplify(1 / (sp.sqrt(2) - sp.sqrt(3)) + (sp.sqrt(2) + sp.sqrt(3))) == 0
     and sp.simplify((sp.sqrt(2) - sp.sqrt(3)) * (sp.sqrt(2) + sp.sqrt(3))) == -1,
     "A − B = −1: 1/(√2 − √3) = −(√2 + √3)",
     en=("herramienta", r"$1/(\sqrt{2} - \sqrt{3}) = -(\sqrt{2} + \sqrt{3})$"))
V.ok(3 + sp.sqrt(4) == 5 + 0 * sp.sqrt(4) == 5 and sp.sqrt(4).is_rational,
     "con √4 = 2 racional, 3 + √4 = 5 + 0·√4: la escritura a + b√d no es única",
     en=("herramienta", r"$3 + \sqrt{4} = 5 + 0\cdot\sqrt{4}$"))

# Remisiones: cada problema citado contiene de verdad lo que se dice de él (datos/problemas.csv)
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
norm = lambda s: s.replace(" ", "")  # noqa: E731
V.ok(r"x+\sqrt{x^{2}+1}" in norm(filas["B2015-1-3"]["enunciado"]) and r"2^{y}" in norm(filas["B2015-1-3"]["enunciado"]),
     "remisión: MEXT 2015 · S1 · P3 contiene x + √(x² + 1) (conjugado = inverso con variable)")
V.ok("x^2+2x-2=0" in norm(filas["B2010-2"]["enunciado"]).replace("x^{2}", "x^2") and "rational" in filas["B2010-2"]["enunciado"],
     "remisión: MEXT 2010 · P2 pide que un valor sea racional con x raíz irracional de x² + 2x − 2 = 0 (se anula el coeficiente, racional, de la parte irracional)")
V.ok(r"\sqrt{6+\sqrt{a}}" in norm(filas["B2008-1-1"]["enunciado"]) and filas["B2008-1-1"]["respuesta_oficial"].strip() == "35"
     and abs(sp.N(sp.sqrt(6 + sp.sqrt(35)) + sp.sqrt(6 - sp.sqrt(35)) - sp.sqrt(14), 40)) < sp.Float("1e-30"),
     "remisión: MEXT 2008 · S1 · P1 es una ecuación con radicales (a = 35)")
sol2008 = norm((V.carpeta.parents[1] / "oficiales" / "B2008-1-1" / "solucion.tex").read_text(encoding="utf-8"))
V.ok(r"(6+\sqrt{a})(6-\sqrt{a})=36-a" in sol2008 and r"\VerHerramienta{ALG.RAD}" in sol2008
     and (V.carpeta.parent / "ALG.RAD" / "herramienta.tex").is_file(),
     "remisión: la solución de MEXT 2008 · S1 · P1 eleva la suma al cuadrado y usa (6 + √a)(6 − √a) = 36 − a en el doble producto; ALG.RAD existe")
V.ok(all(f in (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
                               for f in (r"\sqrt[3]{4} + \sqrt[3]{2} + 1", r"\sqrt{36 - a}", r"\sqrt{x^2 + 1}")),
     "el texto trae las fórmulas comprobadas arriba")

V.fin()
