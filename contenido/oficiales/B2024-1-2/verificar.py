"""Verificación de MEXT 2024 · Sección 1 · Pregunta 2 (B2024-1-2).

Los renglones con √2 y √3 los comprueba la máquina sola con α declarado como dato; aquí van la clave
(con el polinomio mínimo de SymPy como cálculo independiente), los renglones que hablan de determinantes,
coordenadas y matrices, y las prácticas con sus soluciones (polinomios mínimos y potencias de matrices
calculados por otra vía).

Uso:  python contenido/oficiales/B2024-1-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, a, b, c, u, v = V.simbolos("x a b c u v")
r2, r3, r5, r6 = sp.sqrt(2), sp.sqrt(3), sp.sqrt(5), sp.sqrt(6)

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
al = r2 + r3
mp = sp.minimal_polynomial(al, x)                       # cálculo independiente (SymPy)
V.clave([sp.expand(al**2), -sp.Poly(mp, x).coeff_monomial(x**2)])
V.ok(mp == x**4 - 10 * x**2 + 1 and sp.Poly(mp, x).degree() == 4
     and all(co.is_integer for co in sp.Poly(mp, x).all_coeffs()),
     "polinomio mínimo de √2 + √3: x⁴ − 10x² + 1, de coeficientes enteros y grado 4")
V.ok(sp.simplify((x**4 - 10 * x**2 + 1).subs(x, al)) == 0,
     "α es raíz de x⁴ − 10x² + 1",
     en=("solucion", "Luego $\\alpha$ es solución de $x^4 - 10x^2 + 1 = 0$"))
V.exento("solucion", "$(u - 5)^2 = u^2 - 10u + 25$, con $u = \\alpha^2$",
         "«u = α²» solo da nombre a α² para recordar el desarrollo del cuadrado; el desarrollo es una identidad comprobada")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Generalización con a y b positivos
ap, bp = sp.symbols("ap bp", positive=True)
alg = sp.sqrt(ap) + sp.sqrt(bp)
V.ok(sp.expand(alg**4 - 2 * (ap + bp) * alg**2 + (ap - bp)**2) == 0,
     "generalización: α⁴ − 2(a + b)α² + (a − b)² = 0 para α = √a + √b (a, b > 0)")
V.ok(sp.expand((x**4 - 2 * (ap + bp) * x**2 + (ap - bp)**2).subs({ap: 2, bp: 3})) == x**4 - 10 * x**2 + 1 and (2 - 3)**2 == 1,
     "generalización: con a = 2, b = 3 sale x⁴ − 10x² + 1, de término constante (2 − 3)² = 1",
     en=("solucion", "Con $a = 2$ y $b = 3$: $x^4 - 10x^2 + 1 = 0$"))
raices = [s1 * sp.sqrt(ap) + s2 * sp.sqrt(bp) for s1 in (1, -1) for s2 in (1, -1)]
V.ok(sp.expand(sp.prod(raices) - (ap - bp)**2) == 0 and all(sp.expand(rt**4 - 2 * (ap + bp) * rt**2 + (ap - bp)**2) == 0 for rt in raices),
     "el término constante (a − b)² es el producto de las cuatro raíces ±√a ± √b, y las cuatro lo anulan")

V.ok(sp.solveset((x**2 - 5)**2 - 24, x**2, sp.S.Reals) == sp.FiniteSet(5 + 2 * r6, 5 - 2 * r6)
     and sp.expand(5 + 2 * r6 - (r3 + r2)**2) == 0 and sp.expand(5 - 2 * r6 - (r3 - r2)**2) == 0
     and all(sp.simplify((x**4 - 10 * x**2 + 1).subs(x, rt)) == 0 for rt in (r2 + r3, -(r2 + r3), r3 - r2, r2 - r3)),
     "x⁴ − 10x² + 1 = 0 ⇔ x² = 5 ± 2√6; las cuatro raíces son ±(√3 + √2) y ±(√3 − √2)",
     en=[("solucion", r"\M{(x^2 - 5)^2 = 24 \iff x^2 = 5 \pm 2\sqrt{6}}"),
         ("solucion", r"\M{5 \pm 2\sqrt{6} = \bigl(\sqrt{3} \pm \sqrt{2}\bigr)^2}")])

# Polinomio mínimo: irreducibilidad sobre ℚ con un argumento autocontenido, sin la independencia de 1, √2, √3, √6 ni el determinante 4×4:
# sin raíces racionales y ninguna de las tres maneras de repartir las raíces en dos cuadráticas es racional
pol = x**4 - 10 * x**2 + 1
f1 = (x**2 - 5 - 2 * r6) * (x**2 - 5 + 2 * r6)
f2 = (x**2 - 2 * r3 * x + 1) * (x**2 + 2 * r3 * x + 1)
f3 = (x**2 - 2 * r2 * x - 1) * (x**2 + 2 * r2 * x - 1)
raices4 = (r3 + r2, -(r3 + r2), r3 - r2, -(r3 - r2))
V.ok(sp.expand(f1 - pol) == 0 and sp.expand(f2 - pol) == 0 and sp.expand(f3 - pol) == 0
     and sp.expand(pol.subs(x, 1)) == -8 and sp.expand(pol.subs(x, -1)) == -8,
     "x⁴ − 10x² + 1 = (x² − 5 − 2√6)(x² − 5 + 2√6) = (x² − 2√3x + 1)(x² + 2√3x + 1) = (x² − 2√2x − 1)(x² + 2√2x − 1); ±1 no son raíces",
     en=[("solucion", r"\M{x^4 - 10x^2 + 1 = \bigl(x^2 - 5 - 2\sqrt{6}\bigr)\bigl(x^2 - 5 + 2\sqrt{6}\bigr)}"),
         ("solucion", r"\M{x^4 - 10x^2 + 1 = \bigl(x^2 - 2\sqrt{3}\,x + 1\bigr)\bigl(x^2 + 2\sqrt{3}\,x + 1\bigr)}"),
         ("solucion", r"\M{x^4 - 10x^2 + 1 = \bigl(x^2 - 2\sqrt{2}\,x - 1\bigr)\bigl(x^2 + 2\sqrt{2}\,x - 1\bigr)}")])
# las tres agrupaciones posibles de las cuatro raíces en pares, con sus sumas y productos (independiente de las factorizaciones escritas)
pares_posibles = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
irracional_todas = True
for g in pares_posibles:
    for par in g:
        s_ = raices4[par[0]] + raices4[par[1]]
        p_ = raices4[par[0]] * raices4[par[1]]
        irracional_todas &= not (sp.expand(s_).is_rational and sp.expand(p_).is_rational)
    # cada agrupación escrita en el texto corresponde a una de las tres, y en cada una al menos un factor tiene suma o producto irracional
V.ok(irracional_todas and len(pares_posibles) == 3 and sp.Poly(pol, x).is_irreducible
     and sp.degree(sp.minimal_polynomial(al, x), x) == 4,
     "irreducibilidad: en las tres agrupaciones de las raíces en dos pares, algún coeficiente es irracional; el polinomio es irreducible y mínimo (grado 4)")
V.ok(sp.expand(al**2) == 5 + 2 * r6 and sp.expand((r3 + r2)**2 - (5 + 2 * r6)) == 0 and sp.expand((r3 - r2)**2 - (5 - 2 * r6)) == 0
     and sp.expand((x**4 - sp.Symbol("cc") * x**2 + 1) - (x**4 - 10 * x**2 + 1)) == sp.expand((10 - sp.Symbol("cc")) * x**2)
     and sp.solve(sp.Eq((10 - sp.Symbol("cc")) * al**2, 0), sp.Symbol("cc")) == [10] and al != 0,
     "unicidad de la casilla ②: restar dos ecuaciones x⁴ − cx² + 1 deja (10 − c)α² = 0 y α ≠ 0 da c = 10 (sin suponer c racional)",
     en=None)
# la minimalidad: todo racional que anula a α es múltiplo del mínimo (ejemplo con un polinomio de grado 7 con α como raíz)
Pm = sp.expand((x**4 - 10 * x**2 + 1) * (x**3 - 2 * x + 5))
qm, rm = sp.div(Pm, pol, x)
V.ok(rm == 0 and sp.simplify(Pm.subs(x, al)) == 0,
     "minimalidad: un polinomio racional que anula a α (ejemplo: (x⁴ − 10x² + 1)(x³ − 2x + 5)) deja resto 0 al dividir entre el mínimo")

# Comprobaciones de la Discusión: Vieta en t = x², fórmula como comprobación
t1, t2 = 5 + 2 * r6, 5 - 2 * r6
V.ok(sp.expand(t1 + t2) == 10 and sp.expand(t1 * t2) == 1 and 25 - 24 == 1
     and sp.expand((x**2 - t1) * (x**2 - t2) - pol) == 0
     and 2 * (2 + 3) == 10 and (2 - 3)**2 == 1,
     "comprobación sin fórmula: los cuadrados de las raíces 5 ± 2√6 suman 10 y su producto es 25 − 24 = 1 (Vieta en t = x²); "
     "con la fórmula, 2(a + b) = 10 y (a − b)² = 1")

# Citas (contra su clave oficial): MEXT 2013 · 1-(4), 2008 · 1-(2), 2024 · Sección 2 (3) y 2010 · Problema 2
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
W = sp.Symbol("W")
V.ok(sp.expand(al**4 - (10 * al**2 - 1)) == 0
     and sp.expand(al**6 - (99 * al**2 - 10)) == 0 and sp.rem(x**6, pol, x) == 99 * x**2 - 10,
     "reducción: α⁴ = 10α² − 1 y α⁶ = 99α² − 10 (potencia par = uα² + v con u y v enteros)",
     en=None)
f134 = filas["B2013-1-4"]
V.ok("\\dfrac{(\\sqrt{3}+\\sqrt{2})^3}{\\sqrt{3}-\\sqrt{2}}" in f134["enunciado"]
     and sp.simplify((r3 + r2)**3 / (r3 - r2) - (49 + 20 * r6)) == 0 and sp.expand((5 + 2 * r6)**2) == 49 + 20 * r6
     and sp.expand((r3 + r2)**2) == 5 + 2 * r6 and f134["respuesta_oficial"].replace(" ", "") != "",
     "cita: MEXT 2013 · 1-(4) usa (√3 + √2)² = 5 + 2√6 y (5 + 2√6)² = 49 + 20√6, los números de la comprobación (clave 49 y 20)")
f082 = filas["B2008-1-2"]
V.ok("x^2 - x + 1" in f082["enunciado"] and sp.rem(x**2007, x**2 - x + 1, x) == -1 and sp.rem(x**3, x**2 - x + 1, x) == -1 and "-1" in f082["clave"],
     "cita: MEXT 2008 · 1-(2) reduce x³ y x²⁰⁰⁷ con la relación x² = x − 1 (misma técnica de reducción de potencias; clave −1 y −1)")
f242 = filas["B2024-2"]
bb_, cc_ = sp.symbols("bb cc")
red242 = sp.rem(bb_ * x**3 - cc_ * x + 1, x**2 - 3 * x + 1, x)
sol242 = sp.solve([sp.Poly(red242, x).coeff_monomial(x), sp.Poly(red242, x).coeff_monomial(1)], [bb_, cc_], dict=True)
V.ok("bx^{3} - cx + 1" in f242["enunciado"] and sol242 == [{bb_: sp.Rational(1, 3), cc_: sp.Rational(8, 3)}]
     and "\\dfrac{1}{3}" in f242["clave"] and "\\dfrac{8}{3}" in f242["clave"],
     "cita: MEXT 2024 · Sección 2 (3) reduce bx³ − cx + 1 entre x² − 3x + 1 y anula los dos coeficientes (b = 1/3, c = 8/3, como su clave)")
f102 = filas["B2010-2"]
Pq = x**3 + x**2 + a * x + 1
V.ok("x^2 + 2x - 2 = 0" in f102["enunciado"] and sp.rem(Pq, x**2 + 2 * x - 2, x) == (a + 4) * x - 1
     and sp.solve(a + 4, a) == [-4] and sp.rem(Pq.subs(a, -4), x**2 + 2 * x - 2, x) == -1 and "-4" in f102["clave"],
     "cita: MEXT 2010 · Problema 2 es el siguiente del sub-tema: reducir con x² = 2 − 2x (clave −4 y −1); no se revela en el texto")
# =============================================================================================
# 3. Trampa
# =============================================================================================
# Error declarado: (α² − 5)² escrito como α⁴ − 25 (se pierde el doble producto −10α²)
V.ok(sp.expand((al**2 - 5)**2 - (al**4 - 10 * al**2 + 25)) == 0 and sp.expand((al**2 - 5)**2 - (al**4 - 25)) != 0
     and sp.Poly(sp.expand((x**2 - 5)**2), x).coeff_monomial(x**2) == -10
     and sp.Poly(x**4 - 10 * x**2 + 1, x).coeff_monomial(x**2) == -10,
     "Trampa: (α² − 5)² = α⁴ − 10α² + 25 y no α⁴ − 25; el coeficiente del doble producto es −10 y la casilla, su opuesto, 10")
# Comprobación de cinco segundos: detecta solo ese error (α⁴ = 49 es imposible con α > 3)
V.ok(sp.Rational(14, 10) + sp.Rational(17, 10) == sp.Rational(31, 10) and sp.Rational(14, 10) < r2 and sp.Rational(17, 10) < r3
     and r2 + r3 > sp.Rational(31, 10) > 3 and sp.Rational(3)**4 == 81 and al**4 > 81 and 81 > 49 and abs(float(al**4) - 98) < 0.5,
     "Trampa, comprobación: √2 + √3 > 1.4 + 1.7 = 3.1 > 3, luego α⁴ > 81 y α⁴ = 49 es imposible (α⁴ ≈ 98)")
# Otro descuido (en «Dónde está el error»): sin el doble producto del primer cuadrado, α² = 2 + 3 = 5, racional
V.ok(sp.expand(al**2) == 5 + 2 * sp.sqrt(6) and sp.expand(al**2) != 5 and abs(float(al**2) - 9.9) < 0.05
     and sp.sqrt(6).is_rational is False,
     "Trampa, otro descuido: α² = 5 + 2√6 ≈ 9.9 (irracional), no 2 + 3 = 5")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# --- Gemela: α = √3 + √5, x⁴ − ②x² + 4
ag = r3 + r5
mg = sp.minimal_polynomial(ag, x)
V.ok(sp.expand(ag**2) == 8 + 2 * sp.sqrt(15) and mg == x**4 - 16 * x**2 + 4 and (5 - 3)**2 == 4,
     "gemela: α² = 8 + 2√15 y α⁴ − 16α² + 4 = 0 (término constante (5 − 3)² = 4)")
V.ok(sp.simplify((x**4 - 16 * x**2 + 4).subs(x, ag)) == 0 and sp.simplify((x**4 - 8 * x**2 + 4).subs(x, ag)) != 0
     and sp.simplify(sp.expand((x**4 - 8 * x**2 + 4).subs(x, ag) - 8 * ag**2)) == 0,
     "gemela, «Si se obtuvo 8»: α⁴ − 8α² + 4 = 8α² ≠ 0")
V.ok((sp.expand(ag**2), 16) != (sp.expand(al**2), 10) and 16 != 10 and sp.expand(ag**2) != sp.expand(al**2),
     "gemela: las respuestas 8 + 2√15 y 16 son distintas de las del oficial")
V.ok(5 - 3 == 2 and (5 - 3)**2 == 4,
     "gemela: (5 − 3)² = 4 es el término constante", en=("respuestas", "Comprobación del término constante"))

# --- Variación: α = √(3 + √5)
av = sp.sqrt(3 + r5)
mv = sp.minimal_polynomial(av, x)
V.ok(mv == x**4 - 6 * x**2 + 4,
     "variación: polinomio mínimo de √(3 + √5) = x⁴ − 6x² + 4, de modo que p = −6 y q = 4",
     en=("respuestas", "de donde $p = -6$ y $q = 4$"))
V.ok(sp.rem(x**6, x**4 - 6 * x**2 + 4, x) == 32 * x**2 - 24 and sp.simplify(av**6 - (32 * av**2 - 24)) == 0
     and sp.expand(6 * (6 * x**2 - 4) - 4 * x**2) == 32 * x**2 - 24,
     "variación: α⁶ = 32α² − 24 (resto de x⁶ entre x⁴ − 6x² + 4)")
V.ok(abs(float(av**2) - 5.236) < 1e-3 and abs(float(av**6) - 143.55) < 0.005 and abs(32 * 5.236 - 24 - 143.55) < 0.01,
     "variación: α² ≈ 5.236, α⁶ ≈ 143.55 ≈ 32·5.236 − 24",
     en=("respuestas", "Comprobación: $\\alpha^2 \\approx 5.236$"))
V.ok(sp.simplify(av**6 - (6 * av**2 - 4)) != 0,
     "variación, «Si se obtuvo α⁶ = 6α² − 4»: es la expresión de α⁴ y no la de α⁶")
V.ok(sp.Poly(x**4 - 6 * x**2 + 4, x).all_coeffs() == [1, 0, -6, 0, 4] and (32, -24) != (10, 1),
     "variación: respuestas distintas de las del oficial")

# --- Transferencia: A = [[2, 1], [1, 1]]
A = sp.Matrix([[2, 1], [1, 1]])
I2 = sp.eye(2)
V.ok(A * A == sp.Matrix([[5, 3], [3, 2]])
     and A * A == 3 * A - I2 and A**3 == 8 * A - 3 * I2 and A**4 == 21 * A - 8 * I2,
     "transferencia: A² = [[5,3],[3,2]] = 3A − I, A³ = 8A − 3I y A⁴ = 21A − 8I",
     en=[("respuestas", "A^2 = \\begin{pmatrix} 2 & 1 \\\\ 1 & 1 \\end{pmatrix}\\begin{pmatrix}"),
         ("respuestas", "\\M{A^2 = 3A - I}")])
cc, dd = sp.symbols("cc dd")
V.ok(sp.Matrix([[2 * cc + dd, cc], [cc, cc + dd]]) == cc * A + dd * I2
     and sp.solve([2 * cc + dd - 5, cc - 3, cc + dd - 2], [cc, dd]) == {cc: 3, dd: -1},
     "transferencia: cA + dI = [[2c + d, c], [c, c + d]] y el sistema 2c + d = 5, c = 3, c + d = 2 da c = 3, d = −1",
     en=[("respuestas", "\\M{cA + dI = "), ("respuestas", "Igualando entradas")])
V.ok(A * A**2 == A**3 and 3 * A**2 - A == A**3 and 3 * (3 * A - I2) - A == 8 * A - 3 * I2,
     "transferencia: A·A² = 3A² − A (con A² = 3A − I) y 3(3A − I) − A = 8A − 3I",
     en=("respuestas", "\\M{A^3 = A \\cdot A^2 ="))
V.ok(A * A**3 == A**4 and 8 * A**2 - 3 * A == A**4 and 8 * (3 * A - I2) - 3 * A == 21 * A - 8 * I2,
     "transferencia: A·A³ = 8A² − 3A y 8(3A − I) − 3A = 21A − 8I",
     en=("respuestas", "\\M{A^4 = A \\cdot A^3 ="))
V.ok(21 * A - 8 * I2 == sp.Matrix([[34, 21], [21, 13]]) == sp.Matrix([[5, 3], [3, 2]])**2,
     "transferencia: 21A − 8I = [[34,21],[21,13]] = (A²)²",
     en=("respuestas", "Comprobación: $21A - 8I ="))
# Atajo y observación: A⁴ = (A²)² = (3A − I)² y Cayley–Hamilton en orden 2
V.ok(sp.expand((3 * A - I2)**2) == 9 * A**2 - 6 * A + I2 and 9 * (3 * A - I2) - 6 * A + I2 == 21 * A - 8 * I2
     and (3 * A - I2)**2 == A**4 and (3 * A - I2)**2 == 21 * A - 8 * I2,
     "transferencia, atajo: A⁴ = (A²)² = (3A − I)² = 9A² − 6A + I = 9(3A − I) − 6A + I = 21A − 8I",
     en=[("respuestas", "\\Ini[Atajo:]{A^4}"), ("respuestas", "\\Sig{= 9(3A - I) - 6A + I = 21A - 8I}")])
V.excepcion("respuestas", "\\Ini[Atajo:]{A^4}", "relación entre matrices (A² = 3A − I), no identidad entre símbolos")
V.excepcion("respuestas", "\\Sig{= 9(3A - I) - 6A + I = 21A - 8I}", "ídem: se sustituye A² = 3A − I")
V.ok(A.trace() == 3 and A.det() == 1 and -A.det() == -1 and A**2 == A.trace() * A - A.det() * I2
     and all(M_**2 == M_.trace() * M_ - M_.det() * I2 for M_ in (sp.Matrix([[1, 2], [3, 4]]), sp.Matrix([[0, -1], [1, 5]]))),
     "transferencia, observación: c = tr A = 3, d = −det A = −1 y A² = (tr A)A − (det A)I (también en dos matrices más)",
     en=("respuestas", "Observación: $c = 3$ es la traza de $A$"))
V.excepcion("respuestas", "\\M{A^3 = A \\cdot A^2 =", "A conmuta con A², pero la cadena usa A² = 3A − I: relación entre matrices, no identidad entre símbolos")
V.excepcion("respuestas", "\\M{A^4 = A \\cdot A^3 =", "ídem, con A³ = 8A − 3I")

# =============================================================================================
# 5. Hipótesis, citas y comprobaciones adicionales
# =============================================================================================
tsol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok(all(f in tsol for f in ("la cuenta directa de la Solución toma alrededor de un minuto", "Vieta en $t = x^2$",
                             "es irreducible sobre los racionales", "$(10 - c)\\alpha^2 = 0$, y $\\alpha \\neq 0$ da $c = 10$",
                             "no hay otra ecuación mónica racional de grado 4",
                             "\\VerProblema{B2013-1-4}", "\\VerProblema{B2008-1-2}", "\\VerProblema{B2024-2}", "\\VerProblema{B2010-2}",
                             "su coeficiente es $-10$, y la casilla \\cnum{2} es su opuesto porque el signo menos ya está impreso", "$\\alpha > 3$ y $\\alpha^4 > 81$",
                             "Otro descuido, perder el primer doble producto, da $\\alpha^2 = 2 + 3 = 5$, racional.",
                             "Si $a, b > 0$ y $\\alpha = \\sqrt{a} + \\sqrt{b}$", "sirve para bajar potencias")),
     "texto: la Discusión, la Trampa y «Lo que te llevas» traen sus hipótesis, las remisiones (B2013-1-4, B2008-1-2, B2024-2, B2010-2) y las observaciones sobre la casilla 2 y el doble producto")
V.ok("determinante" not in tsol and "vmatrix" not in tsol and "linealmente independiente" not in tsol,
     "texto: la Solución no usa el determinante 4×4 ni la independencia lineal admitida sin demostrar")

# =============================================================================================
# 6. Prácticas adicionales (ESTANDAR §4.5): combinada (d) e inversa (e)
# =============================================================================================
import re as _re  # noqa: E402
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application  # noqa: E402
import mpmath as _mp  # noqa: E402


def _num_clave(s):
    """Valor numérico de una casilla de clave en LaTeX sencillo; None si no es un número."""
    s = _re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s.strip())
    s = _re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", s)
    s = s.replace("\\cdot", "*").replace("\\left", "").replace("\\right", "").replace("{", "(").replace("}", ")").replace("^", "**")
    try:
        e = parse_expr(s, transformations=standard_transformations + (implicit_multiplication_application,))
        return e if getattr(e, "is_number", False) else None
    except Exception:
        return None


def oficiales_con_clave(valores):
    """Ids de los oficiales cuya clave numérica coincide con `valores`, en el mismo orden o como conjunto de ≥ 2 casillas distintas."""
    vals = [sp.nsimplify(v) for v in valores]
    hallados = []
    for fila in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv"):
        ks = [_num_clave(c) for c in fila["clave"].split(" | ")]
        if not ks or any(k is None for k in ks):
            continue
        ks = [sp.nsimplify(k) for k in ks]
        if ks == vals or (len(set(ks)) >= 2 and set(ks) == set(vals)):
            hallados.append(fila["id"])
    return hallados


r7, r21 = sp.sqrt(7), sp.sqrt(21)
R = sp.Rational

# ---------- Combinada (d): α = 2/(√7 − √3)  (ALG.PMIN + ALG.RACI)
ac_bruto = 2 / (r7 - r3)
ac = sp.radsimp(ac_bruto)
V.ok(sp.simplify(ac_bruto - (r7 + r3) / 2) == 0 and sp.simplify(ac - (r7 + r3) / 2) == 0 and sp.expand((r7 - r3) * (r7 + r3)) == 4
     and sp.simplify(sp.Integer(2) / (r7 - r3) * (r7 + r3) / (r7 + r3) - 2 * (r7 + r3) / (7 - 3)) == 0,
     "combinada (1): 2/(√7 − √3) = 2(√7 + √3)/(7 − 3) = (√7 + √3)/2",
     en=[("respuestas:combinada", r"\Ini{\alpha}{= \frac{2}{\sqrt{7} - \sqrt{3}} \cdot"), ("respuestas:combinada", r"\Sig{= \frac{\sqrt{7} + \sqrt{3}}{2}}")])
V.ok(sp.expand(((r7 + r3) / 2)**2) == (5 + r21) / 2 and sp.expand((r7 + r3)**2) == 10 + 2 * r21 and r7 * r3 == r21
     and sp.simplify(ac**2 - (5 + r21) / 2) == 0 and sp.expand((10 + 2 * r21) / 4) == (5 + r21) / 2,
     "combinada (1): α² = (√7 + √3)²/4 = (7 + 2√21 + 3)/4 = (5 + √21)/2",
     en=[("respuestas:combinada", r"\Ini{\alpha^2}{= \frac{\bigl(\sqrt{7} + \sqrt{3}\bigr)^2}{4}"), ("respuestas:combinada", r"\Sig{= \frac{5 + \sqrt{21}}{2}}")])
V.ok(sp.expand(ac**2 - R(5, 2)) == r21 / 2 and sp.simplify(ac**2 - R(5, 2) - r21 / 2) == 0,
     "combinada (2): α² − 5/2 = √21/2", en=("respuestas:combinada", r"\M{\alpha^2 - \frac{5}{2} = \frac{\sqrt{21}}{2}}"))
V.ok(sp.expand((ac**2 - R(5, 2))**2) == R(21, 4),
     "combinada (2): (α² − 5/2)² = 21/4", en=("respuestas:combinada", r"\left(\alpha^2 - \frac{5}{2}\right)^2 = \frac{21}{4}"))
V.ok(sp.expand((x**2 - R(5, 2))**2 - (x**4 - 5 * x**2 + R(25, 4))) == 0 and sp.expand(ac**4 - 5 * ac**2 + R(25, 4)) == R(21, 4),
     "combinada (2): (u − m)² = u² − 2mu + m² con u = α², m = 5/2: α⁴ − 5α² + 25/4 = 21/4",
     en=("respuestas:combinada", r"\M{\alpha^4 - 5\alpha^2 + \frac{25}{4} = \frac{21}{4}}"))
mc = sp.minimal_polynomial(ac, x)
pp, qq = sp.symbols("pp qq")
Ecs = sp.expand(ac**4 + pp * ac**2 + qq)
V.ok(mc == x**4 - 5 * x**2 + 1 and sp.Poly(mc, x).degree() == 4 and sp.expand(ac**4 - 5 * ac**2 + 1) == 0 and R(25, 4) - R(21, 4) == 1
     and sp.solve([Ecs.coeff(r21, 0), Ecs.coeff(r21, 1)], [pp, qq], dict=True) == [{pp: -5, qq: 1}],
     "combinada (2): p = −5 y q = 1 (polinomio mínimo de α, x⁴ − 5x² + 1; el sistema por partes racional e irracional tiene solución única)",
     en=("respuestas:combinada", r"\M{\alpha^4 - 5\alpha^2 + 1 = 0}"))
V.ok(sp.expand(((5 + r21) / 2)**2 - 5 * (5 + r21) / 2 + 1) == 0 and sp.expand(((5 + r21) / 2)**2) == (23 + 5 * r21) / 2
     and sp.expand((5 + r21)**2) == 46 + 10 * r21,
     "combinada: con u = (5 + √21)/2, u² − 5u + 1 = (23 + 5√21)/2 − (25 + 5√21)/2 + 1 = 0",
     en=("respuestas:combinada", r"Comprobación: $u = \alpha^2$ y"))
V.ok(sp.expand(sp.expand(ac**2) - (5 + r21) / 2) == 0 and sp.nsimplify((5 + r21) / 2).is_rational is False and r21.is_rational is False
     and sp.expand((pp - 7) * ac**2 + (qq - 3)).coeff(r21, 1) == (pp - 7) / 2,
     "combinada, unicidad: (p − p′)α² + (q − q′) = 0 con α² = (5 + √21)/2 irracional obliga a p = p′ y q = q′",
     en=("respuestas:combinada", "Unicidad: si $\\alpha^4 + p'\\alpha^2 + q' = 0$"))
# El error de olvidar el 2 del denominador (SiSeObtuvo) y la ecuación de √7 + √3 sin dividir
V.ok(sp.minimal_polynomial(r7 + r3, x) == x**4 - 20 * x**2 + 16 and sp.minimal_polynomial(sp.sqrt(5 + r21), x) == x**4 - 10 * x**2 + 4
     and sp.expand((r7 + r3)**2 / 2) == 5 + r21 and sp.simplify((ac**4 - 10 * ac**2 + 4)) != 0 and sp.simplify(sp.sqrt(5 + r21)**4 - 10 * (5 + r21) + 4) == 0
     and abs(float(ac**2) - 4.79) < 0.01 and abs(float(ac**4 - 10 * ac**2 + 4) + 21) < 0.1,
     "combinada, «Si se obtuvo p = −10, q = 4»: (√7 + √3)²/2 = 5 + √21 es α² multiplicado por 2; α⁴ − 10α² + 4 ≈ −21 ≠ 0 (esa ecuación la cumple √(5 + √21), no α)")
V.ok(oficiales_con_clave([(r7 + r3) / 2, (5 + r21) / 2]) == [] and oficiales_con_clave([-5, 1]) == []
     and oficiales_con_clave([5 + 2 * r6, 10]) == ["B2024-1-2"],
     "combinada: ninguna clave de oficial coincide con sus respuestas (α, α²) ni con (p, q) = (−5, 1); el detector sí halla la clave de este oficial (5 + 2√6, 10)")
V.ok(-5 != -10 and (-5, 1) != (-10, 1) and sp.minimal_polynomial(ac, x) != sp.minimal_polynomial(al, x),
     "combinada: p y q no son los del oficial (−10 y 1)")

# ---------- Inversa (e): √a + √b es solución de x⁴ − 12x² + 16 = 0 (y de x⁴ − 12x² + 9 = 0)
_mp.mp.dps = 60


def parejas(c, tope=60):
    """Parejas de enteros positivos a < b ≤ tope con √a + √b raíz de x⁴ − 12x² + c (valor a 60 cifras ≈ 0)."""
    out = []
    for i in range(1, tope + 1):
        for j in range(i + 1, tope + 1):
            t = _mp.sqrt(i) + _mp.sqrt(j)
            if abs(t**4 - 12 * t**2 + c) < _mp.mpf(10) ** -40:
                out.append((i, j))
    return out


V.ok(sp.expand(x**4 - 12 * x**2 + 16 - ((x**2 - 6)**2 - 20)) == 0 and sp.expand((x**2 - 6)**2 - (x**4 - 12 * x**2 + 36)) == 0,
     "inversa (1): x⁴ − 12x² + 16 = (x² − 6)² − 20, con (x² − 6)² = x⁴ − 12x² + 36",
     en=("respuestas:inversa", r"(1) \M{x^4 - 12x^2 + 16 = (x^2 - 6)^2 - 20}"))
V.ok(sorted(sp.solve((x**2 - 6)**2 - 20, x**2)) == sorted([6 - 2 * r5, 6 + 2 * r5]) and sp.expand((2 * r5)**2) == 20,
     "inversa (1): (x² − 6)² = 20 ⇔ x² = 6 ± 2√5",
     en=("respuestas:inversa", r"\M{(x^2 - 6)^2 = 20 \iff x^2 = 6 \pm 2\sqrt{5}}"))
V.ok(sp.expand((r5 + 1)**2) == 6 + 2 * r5 and sp.expand((r5 - 1)**2) == 6 - 2 * r5,
     "inversa (1): 6 ± 2√5 = (√5 ± 1)²",
     en=("respuestas:inversa", r"\M{6 \pm 2\sqrt{5} = \bigl(\sqrt{5} \pm 1\bigr)^2}"))
ra1 = sp.solve(x**4 - 12 * x**2 + 16, x)
V.ok(set(ra1) == {r5 + 1, -(r5 + 1), r5 - 1, 1 - r5} and abs(float(r5 + 1) - 3.236) < 1e-3 and abs(float(r5 - 1) - 1.236) < 1e-3
     and all(sp.simplify((x**4 - 12 * x**2 + 16).subs(x, rt)) == 0 for rt in ra1)
     and sp.expand((x**2 + 2 * x - 4) * (x**2 - 2 * x - 4) - (x**4 - 12 * x**2 + 16)) == 0,
     "inversa (1): las soluciones de x⁴ − 12x² + 16 = 0 son ±(√5 + 1) y ±(√5 − 1); las positivas ≈ 3.24 y ≈ 1.24",
     en=("respuestas:inversa", r"Las soluciones son $\pm\bigl(\sqrt{5} + 1\bigr)$"))
V.ok(abs(float(sp.sqrt(1) + r2) - 2.414) < 1e-3 and all(float(sp.sqrt(i) + sp.sqrt(j)) >= float(1 + r2) for i in range(1, 12) for j in range(i + 1, 13))
     and float(r5 - 1) < float(1 + r2),
     "inversa (1): con a < b enteros positivos, √a + √b ≥ 1 + √2 ≈ 2.41 > √5 − 1 ≈ 1.24 (solo puede ser √5 + 1)",
     en=("respuestas:inversa", r"Con $a < b$ enteros positivos, $\sqrt{a} + \sqrt{b} \ge"))
rr_ = sp.symbols("rr", rational=True)
sab = sp.symbols("sab", positive=True)
V.ok(sp.expand((1 + r5)**2) == 6 + 2 * r5 and sp.expand((sp.sqrt(ap) + sp.sqrt(bp))**2 - (ap + bp + 2 * sp.sqrt(ap * bp))) == 0
     and sp.solve(ap + bp + 2 * sab - 6 - 2 * r5, sab) == [(6 - ap - bp) / 2 + r5],
     "inversa (1): (√a + √b)² = a + b + 2√(ab) = 6 + 2√5; √(ab) = r + √5 con r = (6 − a − b)/2",
     en=[("respuestas:inversa", r"\M{\sqrt{a} + \sqrt{b} = 1 + \sqrt{5} \implies a + b + 2\sqrt{ab} = 6 + 2\sqrt{5}}"),
         ("respuestas:inversa", r"\M{\sqrt{ab} = r + \sqrt{5}}, con $r = \frac{6 - a - b}{2}$ racional")])
V.ok(sp.expand((rr_ + r5)**2 - (rr_**2 + 2 * rr_ * r5 + 5)) == 0,
     "inversa (1): ab = (r + √5)² = r² + 2r√5 + 5", en=("respuestas:inversa", r"\M{ab = r^2 + 2r\sqrt{5} + 5}"))
V.ok(sp.expand(rr_**2 + 2 * rr_ * r5 + 5 - (rr_**2 + 5)) == 2 * rr_ * r5 and sp.solve(2 * rr_ * r5, rr_) == [0] and r5.is_rational is False,
     "inversa (1): ab − r² − 5 = 2r√5, racional a la izquierda; con √5 irracional, r = 0",
     en=("respuestas:inversa", "Como $ab - r^2 - 5 = 2r\\sqrt{5}$"))
V.ok(sp.solve([a + b - 6, a * b - 5], [a, b], dict=True) == [{a: 1, b: 5}, {a: 5, b: 1}] and sp.factor(x**2 - 6 * x + 5) == (x - 1) * (x - 5),
     "inversa (1): a + b = 6 y ab = 5: a y b son las raíces de t² − 6t + 5 = (t − 1)(t − 5)",
     en=("respuestas:inversa", "$r = 0$ da $a + b = 6$ y $ab = 5$"))
V.ok(parejas(16) == [(1, 5)] and sp.minimal_polynomial(sp.sqrt(1) + r5, x) == x**2 - 2 * x - 4,
     "inversa (1): búsqueda exhaustiva de a < b ≤ 60: la única pareja es (1, 5)",
     en=("respuestas:inversa", "Con $a < b$: $a = 1$ y $b = 5$"))
V.ok(sp.expand((1 + r5)**2) == 6 + 2 * r5 and sp.expand((6 + 2 * r5)**2) == 56 + 24 * r5 and sp.expand((56 + 24 * r5) - (72 + 24 * r5) + 16) == 0,
     "inversa (1): con α = 1 + √5, α² = 6 + 2√5, α⁴ = 56 + 24√5 y α⁴ − 12α² + 16 = 0",
     en=[("respuestas:inversa", r"Comprobación: \Ini{\alpha^4 - 12\alpha^2 + 16}"), ("respuestas:inversa", r"\Sig{= 0}")])
ap, bp = sp.symbols("ap bp", positive=True)
V.ok(sp.expand((sp.sqrt(ap) + sp.sqrt(bp))**4 - 2 * (ap + bp) * (sp.sqrt(ap) + sp.sqrt(bp))**2 + (ap - bp)**2) == 0
     and 2 * (1 + 5) == 12 and (1 - 5)**2 == 16,
     "inversa (1): fórmula x⁴ − 2(a + b)x² + (a − b)² con a = 1, b = 5: 2(1 + 5) = 12 y (1 − 5)² = 16",
     en=("respuestas:inversa", r"Con la fórmula $x^4 - 2(a + b)x^2 + (a - b)^2$"))
V.ok(sp.expand(x**4 - 12 * x**2 + 9 - ((x**2 - 6)**2 - 27)) == 0 and 36 - 27 == 9,
     "inversa (2): x⁴ − 12x² + 9 = (x² − 6)² − 27",
     en=("respuestas:inversa", r"(2) \M{x^4 - 12x^2 + 9 = (x^2 - 6)^2 - 27}"))
V.ok(sorted(sp.solve((x**2 - 6)**2 - 27, x**2), key=float) == sorted([6 - 3 * r3, 6 + 3 * r3], key=float) and sp.expand((3 * r3)**2) == 27,
     "inversa (2): (x² − 6)² = 27 ⇔ x² = 6 ± 3√3",
     en=("respuestas:inversa", r"\M{(x^2 - 6)^2 = 27 \iff x^2 = 6 \pm 3\sqrt{3}}"))
V.ok(sp.expand(((rr_ + 3 * r3 / 2) ** 2) - (rr_**2 + 3 * rr_ * r3 + R(27, 4))) == 0 and sp.expand(((rr_ - 3 * r3 / 2) ** 2) - (rr_**2 - 3 * rr_ * r3 + R(27, 4))) == 0
     and sp.expand((3 * r3 / 2)**2) == R(27, 4),
     "inversa (2): √(ab) = r ± (3/2)√3 y ab = r² ± 3r√3 + 27/4",
     en=[("respuestas:inversa", r"\M{a + b + 2\sqrt{ab} = 6 \pm 3\sqrt{3}}"), ("respuestas:inversa", r"\M{\sqrt{ab} = r \pm \frac{3}{2}\sqrt{3}}"),
         ("respuestas:inversa", r"\M{ab = r^2 \pm 3r\sqrt{3} + \frac{27}{4}}")])
V.ok(sp.solve(3 * rr_ * r3, rr_) == [0] and R(27, 4).is_integer is False and r3.is_rational is False and (rr_**2 + R(27, 4)).subs(rr_, 0) == R(27, 4),
     "inversa (2): con √3 irracional, r = 0, a + b = 6 y ab = 27/4, que no es entero",
     en=[("respuestas:inversa", "Como $\\sqrt{3}$ es irracional, $3r = 0$"), ("respuestas:inversa", "$ab = \\frac{27}{4}$ no es entero")])
V.ok(parejas(9) == [] and not any(abs((sp.sqrt(i) + sp.sqrt(j)).evalf(40)**2 - (6 + 3 * r3).evalf(40)) < 1e-30 or abs((sp.sqrt(i) + sp.sqrt(j)).evalf(40)**2 - (6 - 3 * r3).evalf(40)) < 1e-30
                                    for i in range(1, 15) for j in range(i + 1, 16)),
     "inversa (2): búsqueda exhaustiva de a < b ≤ 60 sin ninguna pareja para x⁴ − 12x² + 9 = 0 (y ninguna con (√a + √b)² = 6 ± 3√3 hasta 15)",
     en=("respuestas:inversa", "ninguna pareja de enteros positivos cumple la condición"))
V.ok(R(6 - 3, 2) == R(3, 2) and R(6 + 3, 2) == R(9, 2) and R(3, 2) * R(9, 2) == R(27, 4) and R(3, 2) + R(9, 2) == 6 and R(9, 2) - R(3, 2) == 3,
     "inversa (2): a + b = 6 y b − a = 3 darían a = 3/2 y b = 9/2, con ab = 27/4",
     en=("respuestas:inversa", "Comprobación: $a + b = 6$ y $b - a = 3$"))
t48 = sp.sqrt(4) + sp.sqrt(8)
V.ok(sp.expand(t48**4 - 24 * t48**2 + 16) == 0 and sp.expand(t48**4 - 12 * t48**2 + 16) == 96 * sp.sqrt(2) + 144 != 0
     and t48 == 2 + 2 * sp.sqrt(2) and 2 * (4 + 8) == 24 and (4 - 8)**2 == 16 and (4, 8) not in parejas(16),
     "inversa, «Si se obtuvo a = 4, b = 8»: √4 + √8 anula x⁴ − 24x² + 16 (2(a + b) = 24), no x⁴ − 12x² + 16 (da 144 + 96√2)")
V.ok(oficiales_con_clave([1, 5]) == [] and oficiales_con_clave([R(27, 4)]) == [] and oficiales_con_clave([1, 5, 1]) == []
     and (1, 5) != (5 + 2 * r6, 10),
     "inversa: la respuesta (a, b) = (1, 5) no coincide con la clave de ningún oficial")

V.fin()
