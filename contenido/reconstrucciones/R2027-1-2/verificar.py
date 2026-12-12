"""Verificación de R22 · MEXT 2027 · Sección 1 · Pregunta 2 (R2027-1-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con la ecuación en t deducida de la identidad P(x) = x²(t² + at + b), no supuesta;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no resuelve sola (ecuaciones que se despejan, raíces dobles, «±», «⇔»);
  3. la Discusión (generalización con sus hipótesis y contraejemplos, raíces cúbicas de la unidad), la Trampa
     y las citas a otros problemas, contra su clave oficial;
  4. la práctica gemela: misma estructura (coeficientes simétricos, raíz doble en t, |t| < 2), respuesta única
     y limpia, su solución y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2027-1-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
x, t, p, q, a, b, c = V.simbolos("x t p q a b c")
z = sp.Symbol("z")                     # variable compleja para las raíces
I = sp.I
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def raices(poli):
    """Raíces complejas de un polinomio en x, con su multiplicidad: {raíz: multiplicidad}."""
    return sp.roots(sp.Poly(sp.expand(poli).subs(x, z), z))


def valores_pm(tex):
    """Los dos números que denota una casilla «u ± v» escrita en LaTeX (se lee cada signo por separado)."""
    return {sp.nsimplify(sp.simplify(L.a_sympy(tex.replace(r"\pm", s), {}))) for s in ("+", "-")}


def forma_t(poli, lider):
    """Coeficientes (a, b) con poli = lider·x²·(t² + a t + b) idénticamente, t = x + 1/x; lista de soluciones."""
    resto = sp.expand(poli - lider * x**2 * ((x + 1 / x)**2 + a * (x + 1 / x) + b))
    return sp.solve(sp.Poly(resto, x).coeffs(), [a, b], dict=True)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
P = x**4 + 2 * x**3 + 3 * x**2 + 2 * x + 1
coef = sp.Poly(P, x).all_coeffs()
V.ok(coef == coef[::-1] == [1, 2, 3, 2, 1], "los coeficientes 1, 2, 3, 2, 1 son simétricos: ecuación recíproca")
V.ok(P.subs(x, 0) == 1, "x = 0 no es raíz: P(0) = 1 ≠ 0, y la división entre x² es lícita",
     en=("solucion", "el primer miembro. $P(0) = 1 \\neq 0$"))
V.ok(sp.expand(P / x**2 - (x**2 + 2 * x + 3 + 2 / x + 1 / x**2)) == 0
     and sp.expand(P / x**2 - ((x**2 + 1 / x**2) + 2 * (x + 1 / x) + 3)) == 0,
     "P(x)/x² = x² + 2x + 3 + 2/x + 1/x² = (x² + 1/x²) + 2(x + 1/x) + 3",
     en=[("solucion", "x^2 + 2x + 3 + \\dfrac{2}{x} + \\dfrac{1}{x^2} = 0"),
         ("solucion", "\\left(x^2 + \\dfrac{1}{x^2}\\right) + 2\\left(x + \\dfrac{1}{x}\\right) + 3 = 0")])
sol_ab = forma_t(P, 1)
if not V.ok(sol_ab == [{a: 2, b: 1}],
            "con segundo miembro 0 y coeficiente 1 en t², P(x) = x²(t² + at + b) idénticamente solo para a = 2, b = 1",
            en=("solucion", "La ecuación en $t$ es")):
    V.fin()                                # sin a y b no tiene sentido seguir: el informe termina aquí
V.confirmar("solucion", "a", sol_ab[0][a])
V.confirmar("solucion", "b", sol_ab[0][b])
# La forma sola no fija los tres números: con segundo miembro c, t² + at + b = c tiene a = 2 y b − c = 1
fam = sp.solve(sp.Poly(sp.expand(P - x**2 * ((x + 1 / x)**2 + a * (x + 1 / x) + b - c)), x).coeffs(), [a, b], dict=True)
V.ok(fam == [{a: 2, b: c + 1}],
     "la forma t² + at + b = ① no fija los tres números: vale con a = 2 y b = ① + 1")
V.ok(sp.expand(P - x**2 * ((x + 1 / x)**2 + 2 * (x + 1 / x) + 0 - (-1))) == 0,
     "p. ej., t² + 2t = −1 (b = 0, ① = −1) da el mismo polinomio: P(x) = x²(t² + 2t + 1)")
V.ok(len(fam) == 1 and {k: v.subs(c, 0) for k, v in fam[0].items()} == sol_ab[0],
     "con segundo miembro 0 (lectura de la nota): ① = 0, a = 2, b = 1",
     en=("solucion", "Casilla \\cnum{1}: $0$; además"))
V.ok(sp.roots(t**2 + 2 * t + 1, t) == {-1: 2}, "t² + 2t + 1 = (t + 1)² = 0: t = −1, raíz doble",
     en=("solucion", "de donde $t = -1$, raíz doble"))
V.ok(sp.expand(x * (x + 1 / x + 1)) == x**2 + x + 1 and (x**2 + x + 1).subs(x, 0) != 0,
     "x + 1/x = −1 ⇔ x² + x + 1 = 0 al multiplicar por x ≠ 0 (x = 0 no es solución de ninguna)",
     en=("solucion", "$x + \\dfrac{1}{x} = -1 \\iff x^2 + x + 1 = 0$"))
D = sp.discriminant(x**2 + x + 1, x)
V.confirmar("solucion", "D", D)
V.ok(D == -3 and D < 0 and sp.Poly(P, x).count_roots() == 0,
     "D = 1 − 4 = −3 < 0: x² + x + 1 no tiene raíces reales, ni tampoco P",
     en=("solucion", "D = 1^2 - 4 \\cdot 1 \\cdot 1 = -3 < 0"))
r_sol = raices(x**2 + x + 1)
R1, R2 = (-1 + sp.sqrt(3) * I) / 2, (-1 - sp.sqrt(3) * I) / 2
V.ok(set(r_sol) == {R1, R2} and sp.sqrt(-3) == sp.sqrt(3) * I,
     "x = (−1 ± √−3)/2 = (−1 ± √3 i)/2, con √−3 = √3 i",
     en=("solucion", "x = \\dfrac{-1 \\pm \\sqrt{-3}}{2} = \\dfrac{-1 \\pm \\sqrt{3}\\,i}{2}"))
V.ok(sp.expand(P - (x**2 + x + 1)**2) == 0 and sp.expand(x * ((x + 1 / x) + 1) - (x**2 + 1 + x)) == 0,
     "P(x) = x²(t + 1)² = (x² + x + 1)², pues x(t + 1) = x² + 1 + x")
mult = raices(P)
V.ok(mult == {R1: 2, R2: 2} and sum(mult.values()) == sp.degree(P, x) == 4,
     "las dos raíces complejas son raíces dobles de P y no hay otras: 2 + 2 = 4 = grado de P",
     en=("solucion", "Cada raíz de $x^2 + x + 1$ anula dos veces"))
V.ok(valores_pm(r"\dfrac{-1 \pm \sqrt{3}\,i}{2}") == set(mult),
     "la casilla ④ «(−1 ± √3 i)/2» denota exactamente las soluciones de la ecuación")
V.clave([0, sol_ab[0][a], sol_ab[0][b], r"\dfrac{-1 \pm \sqrt{3}\,i}{2}"])
V.ok(set(mult) == {R1, sp.conjugate(R1)} and sp.im(R1) != 0,
     "nota de la respuesta: la casilla ④ recoge las dos soluciones, conjugadas entre sí")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: x⁴ + px³ + qx² + px + 1
G = x**4 + p * x**3 + q * x**2 + p * x + 1
V.ok(forma_t(G, 1) == [{a: p, b: q - 2}],
     "generalización: x⁴ + px³ + qx² + px + 1 = x²(t² + pt + q − 2), con a = p y b = q − 2 únicos",
     en=("solucion", "Con segundo miembro $0$: $a = p$ y $b = q - 2$"))
t0 = sp.Symbol("t0", real=True)
V.ok(sp.expand(x * (x + 1 / x - t0)) == x**2 - t0 * x + 1 and sp.discriminant(x**2 - t0 * x + 1, x) == t0**2 - 4,
     "generalización: x + 1/x = t₀ ⇔ x² − t₀x + 1 = 0, de discriminante t₀² − 4",
     en=("solucion", "Cada raíz $t_0$ da $x^2 - t_0\\,x + 1 = 0$"))
# Prueba general: con t₀ real, t₀² − 4 = (|t₀| − 2)(|t₀| + 2) tiene el signo de |t₀| − 2; si |t₀| < 2, las raíces
# son (t₀ ± u i)/2 con u = √(4 − t₀²) > 0, conjugadas, de producto 1, y |x|² = x·x̄ = 1.
disc0 = sp.discriminant(x**2 - t0 * x + 1, x)
u = sp.Symbol("u", positive=True)
x1, x2 = (t0 + I * u) / 2, (t0 - I * u) / 2
V.ok(sp.expand(disc0 - (sp.Abs(t0) - 2) * (sp.Abs(t0) + 2)) == 0 and (sp.Abs(t0) + 2).is_positive
     and sp.expand(sp.expand((x**2 - t0 * x + 1).subs(x, x1)).subs(u**2, 4 - t0**2)) == 0
     and sp.expand(sp.expand((x**2 - t0 * x + 1).subs(x, x2)).subs(u**2, 4 - t0**2)) == 0
     and sp.simplify(sp.conjugate(x1) - x2) == 0 and sp.im(x1).is_positive
     and sp.expand(sp.expand(x1 * sp.conjugate(x1)).subs(u**2, 4 - t0**2)) == 1,
     "generalización, en general: el discriminante t₀² − 4 tiene el signo de |t₀| − 2 (reales distintas si |t₀| > 2); "
     "si |t₀| < 2, las raíces (t₀ ± √(4 − t₀²) i)/2 son conjugadas, no reales y |x|² = x·x̄ = 1")
# Ilustración con valores concretos
casos = {3: "reales", sp.Rational(5, 2): "reales", -3: "reales", 1: "complejas", 0: "complejas", -1: "complejas"}
ok_casos = True
for tv, tipo in casos.items():
    rr = raices(x**2 - tv * x + 1)
    reales = all(r.is_real for r in rr)
    if tipo == "reales":
        ok_casos &= reales and len(rr) == 2
    else:
        ok_casos &= (not reales) and len(rr) == 2 and all(sp.simplify(sp.Abs(r) - 1) == 0 for r in rr) \
            and sp.simplify(list(rr)[0] - sp.conjugate(list(rr)[1])) == 0
V.ok(ok_casos, "generalización, ejemplos: t₀ = 3, 5/2, −3 dan dos raíces reales; t₀ = 1, 0, −1, dos complejas "
     "conjugadas de módulo 1", en=("solucion", "dos complejas conjugadas de módulo $1$"))
G2 = G.subs(q, p**2 / 4 + 2)
V.ok(sp.expand(G2 - (x**2 + p / 2 * x + 1)**2) == 0
     and sp.expand((t**2 + p * t + q - 2).subs(q, p**2 / 4 + 2) - (t + p / 2)**2) == 0,
     "generalización: si p² = 4(q − 2), la ecuación en t es (t + p/2)² = 0 y el polinomio es (x² + (p/2)x + 1)²",
     en=("solucion", "Si $p^2 = 4(q - 2)$"))
pp, qq = coef[1], coef[2]
t0v = sp.roots(t**2 + pp * t + qq - 2, t)
V.ok(pp == 2 and qq == 3 and pp**2 == 4 * (qq - 2) and list(t0v) == [-1] and sp.Abs(list(t0v)[0]) < 2,
     "aquí p = 2, q = 3 (coeficientes de P): p² = 4(q − 2) y la única raíz de t² + pt + q − 2 es t₀ = −1, con |t₀| < 2")
V.ok(sp.expand((x - 1)**4 - G2.subs(p, -4)) == 0 and sp.expand((x + 1)**4 - G2.subs(p, 4)) == 0
     and raices((x - 1)**4) == {1: 4},
     "contraejemplo de la regla «raíces dobles»: con t₀ = ±2 el polinomio es (x ∓ 1)⁴ y x = ±1 es raíz cuádruple")
simple = x**4 - 3 * x**3 + 4 * x**2 - 3 * x + 1
V.ok(forma_t(simple, 1) == [{a: -3, b: 2}] and sp.roots(t**2 - 3 * t + 2, t) == {1: 1, 2: 1}
     and sp.expand(simple - (x - 1)**2 * (x**2 - x + 1)) == 0 and raices(simple).get(1) == 2,
     "hipótesis «raíz doble» en el caso t₀ = 2: si t₀ = 2 es raíz simple (t² − 3t + 2 = 0), el polinomio es "
     "(x − 1)²(x² − x + 1) y x = 1 es solo doble, no cuádruple")
# Hipótesis «raíz doble» con |t₀| < 2: x⁴ + x² + 1 = x²(t² − 1), con t₀ = 1 raíz simple de t² − 1; sus raíces en x
# (las de x² − x + 1) son simples.
simple2 = x**4 + x**2 + 1
r_simple2 = raices(simple2)
r_t1 = raices(x**2 - x + 1)
V.ok(forma_t(simple2, 1) == [{a: 0, b: -1}] and sp.roots(t**2 - 1, t) == {1: 1, -1: 1}
     and len(r_t1) == 2 and all(r_simple2.get(r) == 1 for r in r_t1) and all(not r.is_real for r in r_t1)
     and sum(r_simple2.values()) == 4 and len(r_simple2) == 4,
     "regla 2, hipótesis «raíz doble»: si t₀ = 1 (|t₀| < 2) es raíz simple de t² − 1 = 0, como en x⁴ + x² + 1, "
     "las raíces complejas de x² − x + 1 son raíces simples del polinomio, no dobles")
# Regla 2 sin suponer t₀ real: si x es real y no nulo, t₀ = x + 1/x es real y t₀² − 4 = (x − 1/x)² ≥ 0, es decir,
# |t₀| ≥ 2; luego si |t₀| < 2 (o t₀ no es real) no hay raíces reales. La condición es solo necesaria: t₀ = 2i
# cumple |t₀| ≥ 2 y x² − 2ix + 1 = 0 no tiene raíces reales.
xr = sp.Symbol("xr", real=True, nonzero=True)
t_xr = xr + 1 / xr
r_2i = raices(x**2 - 2 * I * x + 1)
V.ok(t_xr.is_real and sp.expand(t_xr**2 - 4 - (xr - 1 / xr)**2) == 0 and (xr - 1 / xr)**2 >= 0
     and sp.expand((x**2 - t_xr * x + 1).subs(x, xr)) == 0
     and sp.Abs(2 * I) == 2 and len(r_2i) == 2 and all(sp.im(r) != 0 for r in r_2i),
     "regla 2, en general: si x real no nulo es raíz de x² − t₀x + 1, t₀ = x + 1/x es real y t₀² − 4 = (x − 1/x)² ≥ 0, "
     "o sea |t₀| ≥ 2 (solo necesaria: t₀ = 2i tiene |t₀| = 2 y no da raíces reales)")
noreci = x**4 + 2 * x**3 + 3 * x**2 + x + 1
V.ok(forma_t(noreci, 1) == [], "hipótesis de la regla: sin coeficientes simétricos (x⁴ + 2x³ + 3x² + x + 1) no existe "
     "ninguna forma x²(t² + at + b)")
V.ok(forma_t(x**4 + 2 * x**3 + 3 * x**2 + 2 * x, 1) == [] and (x**4 + 2 * x**3 + 3 * x**2 + 2 * x).subs(x, 0) == 0,
     "hipótesis de la regla: con término independiente 0, x = 0 es raíz y no se puede dividir entre x²")

# 2.2 La matemática detrás: raíces inversas, raíces cúbicas de la unidad
V.ok(sp.expand(x**4 * P.subs(x, 1 / x) - P) == 0 and all(sp.simplify(P.subs(x, 1 / r)) == 0 for r in mult),
     "x⁴·P(1/x) = P(x): si α es raíz, 1/α también lo es")
w = R1
V.ok(sp.expand((w - 1) * (w**2 + w + 1)) == 0 and sp.expand(w**3) == 1,
     "(ω − 1)(ω² + ω + 1) = ω³ − 1 = 0: ω³ = 1",
     en=("solucion", "(\\omega - 1)(\\omega^2 + \\omega + 1) = \\omega^3 - 1 = 0"))
V.ok(sp.simplify(1 / w - w**2) == 0 and sp.simplify(w**2 - R2) == 0 and sp.simplify(sp.conjugate(w) - R2) == 0,
     "1/ω = ω² = (−1 − √3 i)/2, la otra raíz y conjugada de ω",
     en=("solucion", "$\\dfrac{1}{\\omega} = \\omega^2 = \\dfrac{-1 - \\sqrt{3}\\,i}{2}$"))
e07 = OFICIALES["B2007-1-2"]
V.ok("a - \\dfrac{1}{a} = 2" in e07["enunciado"] and e07["clave"].strip() == "2",
     "cita B2007-1-2: el dato es a − 1/a = 2 (expresión simétrica en un número y su inverso); clave oficial 2")
aa = sp.Symbol("aa", positive=True)
V.ok(sp.expand((aa - 1 / aa)**2 + 2 - (aa**2 + 1 / aa**2)) == 0 and sp.expand((aa + 1 / aa)**2 - 2 - (aa**2 + 1 / aa**2)) == 0,
     "cita B2007-1-2 (Trampa): a² + 1/a² = (a − 1/a)² + 2 = (a + 1/a)² − 2")
e09 = OFICIALES["B2009-1-1"]
V.ok("x^2 + x + 1 = 0" in e09["enunciado"].replace("x^{2}", "x^2") and e09["clave"].strip() == "2",
     "cita B2009-1-1: parte de la ecuación x² + x + 1 = 0 (clave oficial 2)")
V.ok(raices(x**3 - 1) == {1: 1, R1: 1, R2: 1}, "las soluciones son las raíces cúbicas de la unidad distintas de 1")

# 2.3 Método directo
V.ok(coef[1] == sol_ab[0][a] == 2 and coef[2] - 2 == sol_ab[0][b] == 1
     and sp.expand(t**2 + coef[1] * t + coef[2] - 2 - (t + 1)**2) == 0,
     "método directo: a = p = 2 y b = q − 2 = 3 − 2 = 1 coinciden con la Solución, y t² + 2t + 1 = (t + 1)²",
     en=("solucion", "a = 2,\\quad b = 3 - 2 = 1"))
V.ok(set(raices(x**2 + x + 1)) == valores_pm(r"\dfrac{-1 \pm \sqrt{3}\,i}{2}"),
     "método directo: t = −1 da x² + x + 1 = 0 y x = (−1 ± √3 i)/2",
     en=("solucion", "t = -1\\colon\\quad x^2 + x + 1 = 0"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.expand((t**2 + 2) + 2 * t + 3) == t**2 + 2 * t + 5 and sol_ab[0][b] != 5
     and sp.expand(x**2 + 1 / x**2 - ((x + 1 / x)**2 + 2)) != 0,
     "Trampa: con x² + 1/x² = t² + 2 sale t² + 2t + 5, b = 5, que no es la forma correcta")
V.ok(sp.expand((x + 1 / x)**2 - (x**2 + 2 + 1 / x**2)) == 0, "Trampa: t² = x² + 2 + 1/x², doble producto sumado")
tt = (x + 1 / x).subs(x, 1)
V.ok(tt == 2 and P.subs(x, 1) == 9 == (t**2 + 2 * t + 1).subs(t, tt) and (t**2 + 2 * t + 5).subs(t, tt) == 13,
     "Trampa, comprobación: con x = 1, t = 2 y P(1) = 9 = 4 + 2a + b con a = 2, b = 1; con b = 5 saldría 13")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
# Valores esperados de la gemela. Cada condición los compara con lo que sale de Q y cada mensaje se construye con
# ellos, de modo que ningún mensaje afirma un número que su comprobación no haya probado.
COEF_G = [4, -12, 17, -12, 4]                          # coeficientes de Q, de x⁴ a x⁰
A_G, B_G, T_G = -3, sp.Rational(9, 4), sp.Rational(3, 2)  # t² + at + b = 0 y su raíz doble t = T_G
FAC_G = (2, -3, 2)                                     # Q = (2x² − 3x + 2)²
RAIZ_G = (3, 7, 4)                                     # x = (3 ± √7 i)/4
MULT_G = 2                                             # multiplicidad de cada raíz de Q
N_CAS = 4                                              # casillas del enunciado
GRADO_G = len(COEF_G) - 1


def tx(v):
    """Un número como se imprime en el texto: signo menos tipográfico."""
    return str(v).replace("-", "−")


def cuad(c2, c1, c0, v):
    """«c2 v² ± c1 v ± c0» con signos tipográficos."""
    s = f"{'' if c2 == 1 else c2}{v}²"
    for cf, pot in ((c1, v), (c0, "")):
        s += f" {'+' if cf >= 0 else '−'} {abs(cf)}{pot}"
    return s


FAC_P = FAC_G[0] * x**2 + FAC_G[1] * x + FAC_G[2]
FAC_TXT = cuad(*FAC_G, "x")
CAS4_TXT = f"({RAIZ_G[0]} ± √{RAIZ_G[1]} i)/{RAIZ_G[2]}"
CAS4_TEX = rf"\dfrac{{{RAIZ_G[0]} \pm \sqrt{{{RAIZ_G[1]}}}\,i}}{{{RAIZ_G[2]}}}"
S1, S2 = [(RAIZ_G[0] + s * sp.sqrt(RAIZ_G[1]) * I) / RAIZ_G[2] for s in (1, -1)]

# El polinomio de la gemela se lee del enunciado impreso (practica.tex), no se escribe a mano: si cambia el texto,
# cambia Q y fallan las comprobaciones siguientes (que cortan el informe en la primera falla de forma o de datos).
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
m_g = re.search(r"\\begin\{VozExamen\}(.*?)\\end\{VozExamen\}", PRACTICA, re.S)
enun_g = m_g.group(1) if m_g else ""
# Un único display «… = 0»; la captura no cruza un cierre «\]».
m_q = re.findall(r"\\\[\s*((?:(?!\\\]).)+?)\s*=\s*0\s*\\\]", enun_g, re.S)
try:
    Q = L.a_sympy(m_q[0], {}) if len(m_q) == 1 else sp.Integer(0)
except Exception:
    Q = sp.Integer(0)
casillas_g = re.findall(r"\\casilla\{(\d+)\}", enun_g)
if not V.ok(len(m_q) == 1 and re.search(r"\$t = x \+ \\dfrac\{1\}\{x\}\$", enun_g) is not None
            and casillas_g == [str(k) for k in range(1, N_CAS + 1)]
            and Q.free_symbols == {x} and sp.degree(Q, x) == GRADO_G,
            f"gemela: el enunciado impreso tiene la forma esperada: t = x + 1/x, un polinomio de grado {GRADO_G} en x "
            f"igualado a 0 y las casillas 1 a {N_CAS}, en ese orden"):
    V.fin()
cq = sp.Poly(Q, x).all_coeffs()
q0 = Q.subs(x, 0)
if not V.ok(cq == cq[::-1] == COEF_G and q0 != 0,
            f"gemela: coeficientes simétricos {', '.join(map(tx, COEF_G))} y x = 0 no es raíz (Q(0) = {q0} ≠ 0)",
            en=("respuestas", "$P(0) = 4 \\neq 0$")):
    V.fin()
c0_, c1_, c2_ = COEF_G[:3]
V.ok(sp.expand(Q / x**2 - (c0_ * (x**2 + 1 / x**2) + c1_ * (x + 1 / x) + c2_)) == 0,
     f"gemela: Q(x)/x² = {c0_}(x² + 1/x²) {'+' if c1_ >= 0 else '−'} {abs(c1_)}(x + 1/x) "
     f"{'+' if c2_ >= 0 else '−'} {abs(c2_)}",
     en=("respuestas", "4\\left(x^2 + \\dfrac{1}{x^2}\\right) - 12\\left(x + \\dfrac{1}{x}\\right) + 17 = 0"))
ab_g = forma_t(Q, c0_)
if not V.ok(ab_g == [{a: A_G, b: B_G}],
            f"gemela: Q(x) = {c0_}x²(t² + at + b) idénticamente solo para a = {tx(A_G)}, b = {B_G} (segundo miembro 0)",
            en=("respuestas", "t^2 - 3t + \\dfrac{9}{4} = 0")):
    V.fin()
V.confirmar("respuestas", "a", ab_g[0][a])
V.confirmar("respuestas", "b", ab_g[0][b])
# «Si se obtuvo…»: los coeficientes de Q(x)/x² en t, sin dividir entre el principal, se deducen de Q
A_, B_, C_ = sp.symbols("A_ B_ C_")
sin_div = sp.solve(sp.Poly(sp.expand(Q - x**2 * (A_ * (x + 1 / x)**2 + B_ * (x + 1 / x) + C_)), x).coeffs(),
                   [A_, B_, C_], dict=True)
SD_G = (c0_, c1_, c2_ - 2 * c0_)                       # x² + 1/x² = t² − 2
if not V.ok(len(sin_div) == 1 and (sin_div[0][A_], sin_div[0][B_], sin_div[0][C_]) == SD_G
            and (ab_g[0][a], ab_g[0][b]) == (sin_div[0][B_] / sin_div[0][A_], sin_div[0][C_] / sin_div[0][A_])
            and (ab_g[0][a], ab_g[0][b]) != (SD_G[1], SD_G[2]),
            f"gemela, «Si se obtuvo a = {tx(SD_G[1])} y b = {SD_G[2]}»: Q(x) = x²({cuad(*SD_G, 't')}), y {tx(SD_G[1])} "
            f"y {SD_G[2]} son los coeficientes antes de dividir entre {SD_G[0]}; divididos dan a = {tx(A_G)}, b = {B_G}"):
    V.fin()
PT_G = SD_G[0] * t**2 + SD_G[1] * t + SD_G[2]
V.ok(sp.roots(PT_G, t) == {T_G: 2} and sp.expand(PT_G - (2 * t - 3)**2) == 0 and sp.Abs(T_G) < 2,
     f"gemela: {cuad(*SD_G, 't')} = (2t − 3)², t = {T_G} raíz doble, con |t| < 2 (se conserva la propiedad del problema)",
     en=("respuestas", "de donde $t = \\dfrac{3}{2}$, raíz doble"))
V.ok(sp.expand(FAC_G[0] * x * (x + 1 / x - T_G)) == FAC_P and FAC_P.subs(x, 0) != 0,
     f"gemela: x + 1/x = {T_G} ⇔ {FAC_TXT} = 0 (por {FAC_G[0]}x ≠ 0; x = 0 no es solución de ninguna)",
     en=("respuestas", "\\iff 2x^2 - 3x + 2 = 0"))
Dg = sp.discriminant(FAC_P, x)
V.confirmar("respuestas", "D", Dg)
mq = raices(Q)
if not V.ok(mq == {S1: MULT_G, S2: MULT_G} and sum(mq.values()) == sp.degree(Q, x)
            and sp.Poly(Q, x).count_roots() == 0 and sp.expand(Q - FAC_P**2) == 0,
            f"gemela: Q = ({FAC_TXT})² tiene solo las raíces {CAS4_TXT}, cada una doble "
            f"({MULT_G} + {MULT_G} = {2 * MULT_G} = grado), y ninguna real",
            en=[("respuestas", "x = \\dfrac{3 \\pm \\sqrt{-7}}{4} = \\dfrac{3 \\pm \\sqrt{7}\\,i}{4}"),
                ("respuestas", "(2x^2 - 3x + 2)^2"), ("respuestas", "$2 + 2 = 4$: no hay otras")]):
    V.fin()
V.ok(valores_pm(CAS4_TEX) == set(mq),
     f"gemela: la casilla ④ «{CAS4_TXT}» denota exactamente las soluciones; respuesta única y limpia")
s1, s2 = list(mq)
V.ok(all(sp.simplify(sp.Abs(r) - 1) == 0 for r in mq) and sp.simplify(s1 * s2 - 1) == 0
     and sp.simplify(sp.conjugate(s1) - s2) == 0 and not s1.is_real and set(mq).isdisjoint(set(mult)),
     "gemela: raíces de módulo 1, inversas entre sí (producto 1) y conjugadas, distintas de las del problema")
V.clave_ajena([0, ab_g[0][a], ab_g[0][b], CAS4_TEX])

V.fin()
