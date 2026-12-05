"""Verificación de MEXT 2010 · Problema 2 (B2010-2).

La Solución reduce con x² = 2 − 2x (la máquina comprueba cada renglón sola, con la raíz x = −1 + √3 como contexto);
la división de polinomios va como método general en la Discusión. Aquí van la clave (con el resto y la racionalidad
calculados por otra vía), los renglones con «±», con «racional ⇔ coeficiente nulo» y con «a + 4 ≠ 0», las citas
a otros oficiales (contra su clave) y las prácticas con sus soluciones: gemela (resto entre x² + 3x + 1), variación
(potencias de ∛2) y transferencia (ω = (1 + √3 i)/2, raíz de x² − x + 1, con ω³ = −1).

Uso:  python contenido/oficiales/B2010-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, a, b = V.simbolos("x a b")
r3, r5 = sp.sqrt(3), sp.sqrt(5)
P = x**3 + x**2 + a * x + 1
m = x**2 + 2 * x - 2
x1, x2 = -1 + r3, -1 - r3
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def racional(e):
    """¿e es un racional exacto?  (False si contiene irracionales)"""
    e = sp.nsimplify(sp.simplify(e))
    return e.is_rational is True


# =============================================================================================
# 1. Solución del oficial (reducción con x² = 2 − 2x)
# =============================================================================================
q_, r_ = sp.div(P, m, x)
u_, v_ = sp.Poly(r_, x).coeff_monomial(x), sp.Poly(r_, x).coeff_monomial(1)
# a que vuelve racional P en las dos raíces: el coeficiente de x del resto debe anularse (separación en √3)
a_sol = sp.solve(sp.expand(P.subs(x, x1)).coeff(r3, 1), a)[0]
b_sol = sp.expand(P.subs({x: x1, a: a_sol}))
V.clave([a_sol, b_sol])
# raíces: discriminante 4 + 8 = 12, no cuadrado de un racional
V.ok(sp.solveset(m, x, sp.S.Reals) == sp.FiniteSet(x1, x2) and sp.nsimplify(x1).is_irrational and sp.nsimplify(x2).is_irrational
     and 2**2 + 8 == 12 and sp.discriminant(m, x) == 12 and sp.sqrt(12).is_rational is False and sp.simplify(sp.sqrt(12) / 2 - r3) == 0,
     "raíces de x² + 2x − 2: (−2 ± √(4 + 8))/2 = −1 ± √3, ambas irracionales (discriminante 12, no es cuadrado)",
     en=("solucion", "\\M{x = \\dfrac{-2 \\pm \\sqrt{4 + 8}}{2} = -1 \\pm \\sqrt{3}}"))
# reducción con x² = 2 − 2x, probada en las dos raíces y en general (resto de la división)
V.ok(all(sp.simplify(rt**2 - (2 - 2 * rt)) == 0 and sp.simplify(rt**3 - (6 * rt - 4)) == 0
         and sp.simplify(P.subs(x, rt) - ((a + 4) * rt - 1)) == 0 for rt in (x1, x2))
     and sp.expand(sp.rem(x**3, m, x) - (6 * x - 4)) == 0 and sp.expand(r_ - ((a + 4) * x - 1)) == 0
     and sp.expand(2 * x - 2 * (2 - 2 * x) - (6 * x - 4)) == 0,
     "reducción: x² = 2 − 2x, x³ = 6x − 4 y P = (a + 4)x − 1 en las dos raíces; coincide con el resto de dividir entre x² + 2x − 2")
V.ok(sp.expand(q_ * m + r_ - P) == 0 and q_ == x - 1 and sp.expand(r_ - ((a + 4) * x - 1)) == 0,
     "P = (x² + 2x − 2)(x − 1) + (a + 4)x − 1",
     en=("solucion", "\\M{P = (x^2 + 2x - 2)(x - 1) + (a + 4)x - 1}"))
V.ok(all(sp.simplify(P.subs(x, rt) - ((a + 4) * rt - 1)) == 0 for rt in (x1, x2))
     and all(sp.expand((a + 4) * rt - 1 + 1 - (a + 4) * rt) == 0 for rt in (x1, x2)),
     "en cada raíz, P = (a + 4)x − 1, y si a + 4 ≠ 0 entonces x = (P + 1)/(a + 4)",
     en=("solucion", "En cada raíz, $P = (a + 4)x - 1$. Si $a + 4 \\neq 0$"))
V.ok(a_sol == -4 and b_sol == -1 and not racional(P.subs(x, x1).subs(a, -3))
     and all(not racional((av + 4) * x1 - 1) for av in (-5, -3, 0, sp.Rational(1, 2))),
     "a = −4 y P = −1; con cualquier otro a racional (−5, −3, 0, 1/2) P es irracional en x = −1 + √3",
     en=("solucion", "\\M{a = -4, \\qquad P = -1}"))
# Comprobación exacta por la otra vía (la división): x³ + x² − 4x + 1 = (x² + 2x − 2)(x − 1) − 1
V.ok(sp.expand((x**2 + 2 * x - 2) * (x - 1) - 1 - (x**3 + x**2 - 4 * x + 1)) == 0
     and sp.expand(P.subs(a, -4) - ((x**2 + 2 * x - 2) * (x - 1) - 1)) == 0
     and sp.simplify((x**3 + x**2 - 4 * x + 1).subs(x, x1)) == -1 and sp.simplify((x**3 + x**2 - 4 * x + 1).subs(x, x2)) == -1,
     "comprobación por división: x³ + x² − 4x + 1 = (x² + 2x − 2)(x − 1) − 1, de cociente x − 1 y resto −1 (también −1 en las dos raíces)",
     en=("solucion", "\\Ini[Comprobación por división:]{x^3 + x^2 - 4x + 1}"))

# Método general: división paso a paso y sustitución de la raíz (la sustitución va solo en la prosa)
V.ok(sp.expand((x**3 + x**2 + a * x + 1) - x * (x**2 + 2 * x - 2) - (-x**2 + (a + 2) * x + 1)) == 0
     and sp.expand((-x**2 + (a + 2) * x + 1) + (x**2 + 2 * x - 2) - ((a + 4) * x - 1)) == 0,
     "método general: la división larga (dos pasos) deja cociente x − 1 y resto (a + 4)x − 1")
V.ok(sp.expand(x1**2) == 4 - 2 * r3 and sp.expand(x1**3) == -10 + 6 * r3
     and sp.expand(P.subs(x, x1) - ((-5 - a) + (4 + a) * r3)) == 0
     and sp.expand(P.subs(x, x1)).coeff(r3, 1) == 4 + a and sp.solve(4 + a, a) == [-4] and -5 + 4 == -1,
     "sustituir x = −1 + √3: P = (−5 − a) + (4 + a)√3, racional ⇔ a = −4, y entonces P = −1 (solo comprobación)")

# =============================================================================================
# 2. Discusión: generalización a x² + bx + c = 0
# =============================================================================================
bb, cc = sp.symbols("b c", rational=True)
mgen = x**2 + bb * x + cc
qgen, rgen = sp.div(P, mgen, x)
ugen, vgen = sp.Poly(rgen, x).coeff_monomial(x), sp.Poly(rgen, x).coeff_monomial(1)
V.ok(sp.expand(ugen - (a + bb**2 - bb - cc)) == 0 and sp.expand(vgen - (bb * cc - cc + 1)) == 0
     and sp.solve(ugen, a) == [bb + cc - bb**2] and sp.expand(vgen - (cc * (bb - 1) + 1)) == 0,
     "generalización: resto de P entre x² + bx + c = (a + b² − b − c)x + bc − c + 1; u = 0 ⇔ a = b + c − b², y P = c(b − 1) + 1",
     en=("solucion", "\\M{a = b + c - b^2, \\qquad P = c(b - 1) + 1}"))
# las dos raíces (no solo la del dato) dan el mismo valor con ese a, en ejemplos de raíces irracionales
ok_raices = True
for bv, cv in ((2, -2), (3, 1), (1, -1), (0, -3), (sp.Rational(1, 2), -1)):
    disc = bv**2 - 4 * cv
    if sp.sqrt(disc).is_rational:
        ok_raices = False
    av_g, Pv_g = bv + cv - bv**2, cv * (bv - 1) + 1
    for rt in sp.solve(x**2 + bv * x + cv, x):
        ok_raices &= sp.simplify(P.subs({x: rt, a: av_g}) - Pv_g) == 0
V.ok(ok_raices, "generalización: en cinco cuadráticas de raíces irracionales, a = b + c − b² da P = c(b − 1) + 1 en las dos raíces")
V.ok(2 + (-2) - 2**2 == -4 and -2 * (2 - 1) + 1 == -1,
     "generalización: con b = 2 y c = −2 se recuperan a = −4 y P = −1 (la clave)")
# «estas fórmulas son propias de este P»: aplicadas a la gemela (otro P) dan un a que no es el suyo
Pg_ = x**3 - x**2 + a * x + 3
V.ok(-3 + 1 - 9 == -11 and 3 + 1 - 3**2 == -5 and -5 != -11,
     "las fórmulas a = b + c − b² valen solo para este P: con b = 3, c = 1 darían a = −5, y la gemela (otro P) pide a = −11")
# raíces racionales: x² + x − 2 = (x − 1)(x + 2); P racional para todo a racional
V.ok(sp.solveset(x**2 + x - 2, x) == sp.FiniteSet(1, -2) and sp.sqrt(1 - 4 * (-2)) == 3
     and all(P.subs({x: rt, a: av}).is_rational for rt in (1, -2) for av in (-4, -3, 0, sp.Rational(5, 7))),
     "generalización: con x² + x − 2 = 0 (b² − 4c = 9 = 3², raíces 1 y −2) P es racional para todo a racional")
texto_sol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok(all(f in texto_sol for f in ("\\Apartado{Generalización}", "Con $b = 2$ y $c = -2$ se recuperan $a = -4$ y $P = -1$",
                                  "$x^2 + x - 2 = 0$ (raíces $1$ y $-2$)",
                                  "se generaliza el procedimiento, no el resultado")),
     "generalización: el texto trae el apartado y los ejemplos comprobados arriba")

# =============================================================================================
# 3. Discusión: método directo, método general y «a racional» sobra
# =============================================================================================
# exponentes grandes: una potencia que valga ±1 (x² = x − 1 ⇒ x³ = −1, y x⁵⁰ se reduce módulo 6)
V.ok(sp.rem(x**3, x**2 - x + 1, x) == -1 and sp.rem(x**6, x**2 - x + 1, x) == 1 and sp.rem(x**2007, x**2 - x + 1, x) == -1
     and sp.expand((x + 1) * (x**2 - x + 1) - (x**3 + 1)) == 0,
     "exponentes grandes: con x² − x + 1 se llega a x³ = −1 multiplicando por x + 1; así x²⁰⁰⁷ se reduce sin recorrer las potencias")
Pd = (a + 4) * x - 1
V.ok(sp.expand(Pd.subs(x, x1) + Pd.subs(x, x2) - (-2 * (a + 4) - 2)) == 0 and x1 + x2 == -2,
     "P(x₁) + P(x₂) = (a + 4)(x₁ + x₂) − 2 = −2(a + 4) − 2 = −2a − 10, con x₁ + x₂ = −2")
# Si P(x₁) y P(x₂) son racionales (a real cualquiera), a es racional; y con a racional, a + 4 = 0.
r1, r2_ = sp.symbols("r1 r2_", rational=True)
sol_a = sp.solve(sp.Eq(Pd.subs(x, x1) + Pd.subs(x, x2), r1 + r2_), a)
V.ok(len(sol_a) == 1 and sol_a[0].is_rational is not False and sp.simplify(sol_a[0] - (-(r1 + r2_ + 10) / 2)) == 0,
     "si P(x₁) y P(x₂) son racionales, a = −(P(x₁) + P(x₂) + 10)/2 es racional",
     en=("solucion", "Si $P(x_1)$ y $P(x_2)$ son racionales"))
V.ok(sp.simplify(sp.solve(sp.Eq(Pd.subs(x, x1), r1), a)[0] - (r1 + 1) / (-1 + r3) + 4) == 0
     and not sp.nsimplify(x1).is_rational,
     "con a racional, a + 4 ≠ 0 daría x₁ = (P(x₁) + 1)/(a + 4) racional, pero x₁ = −1 + √3 es irracional",
     en=("solucion", "Si $a + 4 \\neq 0$, $x_1 = (P(x_1) + 1)/(a + 4)$ sería racional"))
# «a racional» es necesaria si solo se pide en una raíz (ejemplo con a irracional, raíz x₁)
av = -4 + (1 + r3) / 2                 # (a + 4)·x₁ = (1 + √3)(−1 + √3)/2 = 1
V.ok(sp.simplify(Pd.subs({a: av, x: x1}) - 0) == 0 and not racional(av) and racional(Pd.subs({a: av, x: x1}))
     and not racional(Pd.subs({a: av, x: x2})),
     "con una sola raíz, a = −4 + (1 + √3)/2 (irracional) también da P(x₁) = 0, racional; en x₂ no")
# el divisor se anula en las raíces (y con él el producto divisor · cociente); el cociente x − 1 NO se anula
V.ok(all(sp.simplify(m.subs(x, rt)) == 0 for rt in (x1, x2)) and all(sp.simplify(((x - 1)).subs(x, rt)) != 0 for rt in (x1, x2))
     and all(sp.simplify((m * (x - 1)).subs(x, rt)) == 0 for rt in (x1, x2)),
     "el divisor x² + 2x − 2 se anula en las raíces, y con él el producto divisor · cociente; el cociente x − 1 vale −2 ± √3, no 0")
# Hipótesis de existencia de la potencia ±1: solo hay tal potencia si las raíces son raíces de la unidad.
# x² + 2x − 2 tiene raíces de módulo ≠ 1 y ningún x^k (k ≤ 60) se reduce a ±1; x² − x + 1 sí (x³ = −1).
V.ok(abs(sp.N(x1)) < 1 < abs(sp.N(x2))
     and all(sp.Poly(sp.rem(x**k, m, x), x).degree() == 1 for k in range(1, 61))
     and sp.rem(x**3, x**2 - x + 1, x) == -1,
     "exponentes grandes: |−1 + √3| < 1 < |−1 − √3| y ningún x^k (k ≤ 60) se reduce a ±1 módulo x² + 2x − 2; con x² − x + 1 sí, x³ = −1")
cuad_ = [sp.rem(x**2, m, x)]
for _ in range(4):
    cuad_.append(sp.rem(sp.expand(cuad_[-1]**2), m, x))
V.ok(cuad_[0] == 2 - 2 * x and all(sp.expand(cuad_[i] - sp.rem(x**(2**(i + 1)), m, x)) == 0 for i in range(5)),
     "exponentes grandes: elevar al cuadrado y reducir en cada paso (x², x⁴, …, x³²) coincide con el resto de la división entre x² + 2x − 2")
# Exponente que no es potencia de 2: se multiplican, reduciendo, los cuadrados que lo forman
# (100 = 64 + 32 + 4); la división de x¹⁰⁰ da el mismo resto, pero con 99 términos de cociente (uno por grado)
x64_ = sp.rem(sp.expand(cuad_[4]**2), m, x)
r100_ = sp.rem(sp.expand(sp.rem(sp.expand(x64_ * cuad_[4]), m, x) * cuad_[1]), m, x)
V.ok(100 == 64 + 32 + 4 and sp.expand(r100_ - sp.rem(x**100, m, x)) == 0
     and len(sp.Poly(sp.quo(x**100, m, x), x).all_coeffs()) == 99,
     "exponentes grandes: x¹⁰⁰ = x⁶⁴·x³²·x⁴ multiplicando y reduciendo da el resto de la división; dividir x¹⁰⁰ deja 99 términos de cociente")
# Remisión a MEXT 2024 · 1-(2) (anterior del sub-tema; no se adelanta su respuesta): con un mínimo de cuarto grado,
# u₁α + u₂α² + u₃α³ racional exige anular los tres coeficientes; con n = 2 (este problema), solo uno.
f242 = filas["B2024-1-2"]
al4 = sp.sqrt(2) + r3
u1, u2, u3 = sp.symbols("u1 u2 u3", rational=True)
val = sp.expand(u1 * al4 + u2 * al4**2 + u3 * al4**3)
cond = [val.coeff(sp.sqrt(2), 1), val.coeff(r3, 1), val.coeff(sp.sqrt(6), 1)]   # partes irracionales (base 1, √2, √3, √6)
V.ok("\\alpha = \\sqrt{2} + \\sqrt{3}" in f242["enunciado"] and sp.degree(sp.minimal_polynomial(al4, x), x) == 4
     and sp.solve(cond, [u1, u2, u3], dict=True) == [{u1: 0, u2: 0, u3: 0}],
     "cita: MEXT 2024 · 1-(2), anterior del sub-tema: con α = √2 + √3 (mínimo de cuarto grado), u₁α + u₂α² + u₃α³ es racional solo si "
     "u₁ = u₂ = u₃ = 0 (tres coeficientes); con el cuadrático de este problema, uno")
# citas contra su clave oficial: MEXT 2013 · 1-(4) (a + b√6), 2008 · 1-(2) (x² = x − 1) y 2009 · 1-(1) (la reduce con x² + x + 1)
f134, f082, f091 = filas["B2013-1-4"], filas["B2008-1-2"], filas["B2009-1-1"]
V.ok("a + b\\sqrt{6}" in f134["enunciado"] and sp.simplify((r3 + sp.sqrt(2))**3 / (r3 - sp.sqrt(2)) - (49 + 20 * sp.sqrt(6))) == 0
     and "49" in f134["clave"] and "20" in f134["clave"]
     and "x^2 - x + 1" in f082["enunciado"] and sp.expand(x**2 - (x - 1) - (x**2 - x + 1)) == 0
     and sp.rem(x**3, x**2 - x + 1, x) == -1 and "-1" in f082["clave"]
     and "x^2 + x + 1" in f091["enunciado"] and f091["respuesta_oficial"].strip() == "2",
     "citas: MEXT 2013 · 1-(4) iguala coeficientes en a + b√6 (clave 49 y 20); MEXT 2008 · 1-(2) reduce con x² = x − 1; "
     "MEXT 2009 · 1-(1) reduce con x² + x + 1 (se nombra sin adelantar su resultado)")
V.ok(all(f in texto_sol for f in ("\\VerProblema{B2013-1-4}", "\\VerProblema{B2008-1-2}", "\\VerProblema{B2009-1-1}",
                                  "con $x^2 = x - 1$", "porque el divisor $x^2 + 2x - 2$ se anula en ellas",
                                  "\\TituloMetodo{Sustitución de la raíz}{≈ 3 min · solo como comprobación}", "\\M{P = (-5 - a) + (4 + a)\\sqrt{3}}",
                                  "Antes se mira si las raíces son raíces de la unidad", "aquí no, porque $\\lvert -1 + \\sqrt{3} \\rvert \\neq 1$",
                                  "\\VerProblema{B2024-1-2}, el anterior del sub-tema",
                                  "Con un mínimo de grado $n$ se anulan los $n - 1$ coeficientes",
                                  "si $x$ es raíz de la unidad ($x^k = \\pm 1$ para algún $k$)",
                                  "y multiplicar, reduciendo, los que forman el exponente", "la división da el mismo resto, pero paso a paso",
                                  "se divide entre $x^2 + bx + c$.",
                                  "En la práctica se sustituye $x^2 = 2 - 2x$ en lugar de dividir")),
     "texto: las remisiones, la reducción como camino directo y la justificación «el divisor x² + 2x − 2 se anula en ellas» están en la Solución y la Discusión")
V.ok("la ecuación anula el cociente" not in texto_sol and "-b' \\pm" not in texto_sol and "\\approx 0.392" not in texto_sol,
     "el texto no contiene «la ecuación anula el cociente», ni la notación b' sin definir, ni la comprobación decimal")

# =============================================================================================
# 4. Trampa: signo al despejar x² (A sale bien y B mal)
# =============================================================================================
xm = sp.Symbol("xm")
mal_x3 = sp.expand(2 * (2 * xm - 2) - 2 * xm)           # x³ = 2x² − 2x con x² = 2x − 2
mal_P = sp.expand(mal_x3 + (2 * xm - 2) + a * xm + 1)
V.ok(mal_x3 == 2 * xm - 4 and sp.expand(mal_P - ((a + 4) * xm - 5)) == 0 and sp.solve(a + 4, a) == [-4] and -5 != -1
     and sp.expand((2 * xm - 2) + 2 * xm - 2) == 4 * xm - 4 and sp.expand((2 - 2 * xm) + 2 * xm - 2) == 0
     and sp.solve(sp.Eq(x**2, -2 * x + 2), x**2) == [2 - 2 * x],
     "Trampa: con x² = 2x − 2 sale x³ = 2x − 4 y P = (a + 4)x − 5 (a = −4 bien, P = −5 mal); devolver el despeje: 4x − 4 ≠ 0, mientras que x² = 2 − 2x da 0")
Pm = x**3 + x**2 - 4 * x + 1
V.ok(sp.expand((x**2 + 2 * x - 2) * (x - 1) - 1 - Pm) == 0 and sp.simplify(Pm.subs(x, x1)) == -1 != -5,
     "Trampa: la comprobación por división deja el resto −1, no −5")
V.ok(sp.solve(sp.Eq(Pd, 0), x) == [1 / (a + 4)] and sp.expand(Pd.subs(a, -4)) == -1 and -1 != 0
     and all(not racional((av + 4) * x1 - 1) for av in (-5, -3, -2, 0, 1)),
     "Trampa (otro descuido): igualar a cero el resto da x = 1/(a + 4); con a = −4 el resto vale −1, racional y no nulo; cualquier otro a racional da irracional")

# =============================================================================================
# 5. Prácticas
# =============================================================================================
# --- Gemela: P = x³ − x² + ax + 3 módulo x² + 3x + 1 (reducción con x² = −3x − 1)
Pg = x**3 - x**2 + a * x + 3
mg = x**2 + 3 * x + 1
qg, rg = sp.div(Pg, mg, x)
y1, y2 = (-3 + r5) / 2, (-3 - r5) / 2
ag = sp.solve(sp.expand(Pg.subs(x, y1)).coeff(r5, 1), a)[0]
bg = sp.expand(Pg.subs({x: y1, a: ag}))
V.ok(ag == -11 and bg == 7 and sp.expand(Pg.subs({x: y2, a: ag})) == 7,
     "gemela: a = −11 y P = 7 en las dos raíces de x² + 3x + 1")
V.ok(all(sp.simplify(rt**2 - (-3 * rt - 1)) == 0 and sp.simplify(rt**3 - (8 * rt + 3)) == 0
         and sp.simplify(Pg.subs(x, rt) - ((a + 11) * rt + 7)) == 0 for rt in (y1, y2))
     and sp.expand(-3 * (-3 * x - 1) - x - (8 * x + 3)) == 0 and sp.expand(sp.rem(x**3, mg, x) - (8 * x + 3)) == 0,
     "gemela: x² = −3x − 1, x³ = 8x + 3 y P = (a + 11)x + 7 en las dos raíces")
V.ok(qg == x - 4 and sp.expand(rg - ((a + 11) * x + 7)) == 0 and sp.expand(qg * mg + rg - Pg) == 0
     and sp.expand((x**2 + 3 * x + 1) * (x - 4) + 7 - (x**3 - x**2 - 11 * x + 3)) == 0,
     "gemela: comprobación por división, cociente x − 4 y resto (a + 11)x + 7; con a = −11, x³ − x² − 11x + 3 = (x² + 3x + 1)(x − 4) + 7",
     en=("respuestas", "\\Ini[Comprobación por división:]{x^3 - x^2 - 11x + 3}"))
V.ok(sp.solveset(mg, x, sp.S.Reals) == sp.FiniteSet(y1, y2) and sp.nsimplify(y1).is_irrational and sp.nsimplify(y2).is_irrational
     and 9 - 4 == 5 and sp.sqrt(5).is_irrational,
     "gemela: raíces (−3 ± √5)/2, irracionales",
     en=("respuestas", "\\M{x = \\dfrac{-3 \\pm \\sqrt{9 - 4}}{2}"))
V.ok(all(sp.simplify(Pg.subs(x, rt) - ((a + 11) * rt + 7)) == 0 for rt in (y1, y2)) and sp.solve(a + 11, a) == [-11],
     "gemela: en cada raíz P = (a + 11)x + 7; racional con x irracional ⇔ a + 11 = 0",
     en=("respuestas", "En cada raíz, $P = (a + 11)x + 7$"))
V.ok(ag == -11 and bg == 7,
     "gemela: a = −11, P = 7", en=("respuestas", "\\M{a = -11, \\qquad P = 7}"))
V.ok(bg != 0 and bg != -1 and ag != -4,
     "gemela, «Si se obtuvo B = 0»: con a = −11 el resto vale 7, no 0; y las respuestas difieren de las del oficial")

# --- Variación: α = ∛2
al = sp.cbrt(2)
alg = sp.Symbol("alg", positive=True)
Pv = al**5 + a * al**4 + 3 * al**3 + b * al**2 + 5 * al
red = sp.expand(sp.rem(sp.expand(x**5 + a * x**4 + 3 * x**3 + b * x**2 + 5 * x), x**3 - 2, x))
V.ok(sp.expand(al**3) == 2 and sp.expand(al**4) == 2 * al and sp.expand(al**5) == 2 * al**2
     and sp.expand(red - ((b + 2) * x**2 + (2 * a + 5) * x + 6)) == 0,
     "variación: α³ = 2, α⁴ = 2α, α⁵ = 2α²; la reducción da (b + 2)α² + (2a + 5)α + 6",
     en=[("respuestas", "\\M{\\alpha^3 = 2, \\qquad \\alpha^4 = 2\\alpha, \\qquad \\alpha^5 = 2\\alpha^2}"),
         ("respuestas", "\\SigA{= (b + 2)\\alpha^2 + (2a + 5)\\alpha + 6}")])
V.ok(all(sp.Integer(rr)**3 - 2 != 0 for rr in (1, -1, 2, -2)) and sp.Poly(x**3 - 2, x).is_irreducible
     and sp.degree(sp.minimal_polynomial(al, x), x) == 3,
     "variación: x³ − 2 no tiene raíces racionales (±1, ±2), es irreducible: 1, α, α² independientes",
     en=("respuestas", "$x^3 - 2$ no tiene raíces racionales"))
av_, bv_ = sp.Rational(-5, 2), -2
V.ok(sp.solve([b + 2, 2 * a + 5], [a, b]) == {a: av_, b: bv_}
     and sp.simplify(Pv.subs({a: av_, b: bv_}) - 6) == 0
     and sp.expand(((b + 2) * al**2 + (2 * a + 5) * al + 6).subs({a: av_, b: bv_})) == 6,
     "variación: b + 2 = 0, 2a + 5 = 0 ⇒ a = −5/2, b = −2 y el valor es 6",
     en=[("respuestas", "\\M{b + 2 = 0, \\qquad 2a + 5 = 0}"), ("respuestas", "\\M{b = -2, \\qquad a = -\\dfrac{5}{2}")])
V.exento("respuestas", r"\M{\alpha^5 + a\alpha^4 + 3\alpha^3 + b\alpha^2 + 5\alpha}",
         "es la expresión del enunciado de la práctica, sin ninguna afirmación que comprobar; sus reducciones van en los renglones siguientes")
# unicidad: cualquier otro par (a, b) racional da irracional (comprobado en una malla)
V.ok(all(not racional(Pv.subs({a: sp.Rational(p, 2), b: q})) for p in range(-8, 4) for q in range(-5, 3) if (p, q) != (-5, -2)),
     "variación: en una malla de a = p/2 y b enteros, solo (−5/2, −2) da un valor racional")
V.ok(sp.expand(Pv.subs({a: av_, b: 0}) - (2 * al**2 + 6)) == 0 and not racional(Pv.subs({a: av_, b: 0})),
     "variación, «Si se obtuvo a = −5/2 y b = 0»: queda 2α² + 6, irracional")

# --- Transferencia: ω = (1 + √3 i)/2, raíz de x² − x + 1, con ω³ = −1 (distinta de la de MEXT 2009 · 1-(1))
w = (1 + r3 * sp.I) / 2
V.ok(sp.expand(w**2) == (-1 + r3 * sp.I) / 2 and sp.expand(w**2 - w + 1) == 0 and sp.expand(w**3) == -1,
     "transferencia: ω² = (−1 + √3 i)/2, ω² − ω + 1 = 0 y ω³ = −1")
V.ok(100 == 3 * 33 + 1 and 50 == 3 * 16 + 2 and (-1)**33 == -1 and sp.expand(w**100 + w) == 0 and sp.expand(w**50 - w**2) == 0,
     "transferencia: ω¹⁰⁰ = −ω y ω⁵⁰ = ω²",
     en=("respuestas", "$\\omega^{100} = (\\omega^3)^{33}\\,\\omega = -\\omega$"))
resp = sp.expand(w**100 + 2 * w**50)
V.ok(resp == -sp.Rational(3, 2) + sp.Rational(1, 2) * r3 * sp.I and sp.expand(-w + 2 * w**2) == resp
     and sp.expand(w - 2) == resp,
     "transferencia: ω¹⁰⁰ + 2ω⁵⁰ = −ω + 2ω² = ω − 2 = −3/2 + (1/2)√3 i (p = −3/2, q = 1/2)")
V.ok((-sp.Rational(3, 2), sp.Rational(1, 2)) != (-4, -1) and sp.Rational(1, 2) != 2,
     "transferencia: respuestas distintas de las del oficial y de MEXT 2009 · 1-(1) (clave 2)")
V.ok(sp.expand(w**3 + 1) == 0 and sp.expand((w + 1) * (w**2 - w + 1)) == sp.expand(w**3 + 1),
     "transferencia: ω³ + 1 = (ω + 1)(ω² − ω + 1) = 0",
     en=("respuestas", "\\M{\\omega^3 + 1 = (\\omega + 1)(\\omega^2 - \\omega + 1) = 0}"))
# «Si se obtuvo p = −1/2 y q = 3/2»: se usó ω³ = 1 (ω¹⁰⁰ = ω y ω⁵⁰ = ω²) en lugar de ω³ = −1
mal = sp.expand(w + 2 * w**2)
V.ok(mal == -sp.Rational(1, 2) + sp.Rational(3, 2) * r3 * sp.I and sp.expand(w**3) != 1,
     "transferencia, «Si se obtuvo p = −1/2 y q = 3/2»: con ω³ = 1 (falso aquí) saldría ω + 2ω² = −1/2 + (3/2)√3 i")

# =============================================================================================
# 5. Prácticas adicionales (ESTANDAR §4.5): combinada (d) e inversa (e)
# =============================================================================================
import re as _re  # noqa: E402
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application  # noqa: E402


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
    for fila in filas.values():
        ks = [_num_clave(c) for c in fila["clave"].split(" | ")]
        if not ks or any(k is None for k in ks):
            continue
        ks = [sp.nsimplify(k) for k in ks]
        if ks == vals or (len(set(ks)) >= 2 and set(ks) == set(vals)):
            hallados.append(fila["id"])
    return hallados


R = sp.Rational
r2 = sp.sqrt(2)
p_, t_ = V.simbolos("p t")

# ---------- Combinada (d): α y β raíces de x² − 2x − 1 = 0  (ALG.PMIN + CUA.VIETA)
mq = x**2 - 2 * x - 1
al2, be2 = 1 + r2, 1 - r2
V.ok(sorted(sp.solve(mq, x), key=float) == sorted([al2, be2], key=float) and sp.expand(al2 + be2) == 2 and sp.expand(al2 * be2) == -1
     and sp.Poly(mq, x).all_coeffs() == [1, -2, -1],
     "combinada (1): las raíces de x² − 2x − 1 son 1 ± √2, con suma 2 y producto −1 (Vieta)",
     en=("respuestas:combinada", "(1) Vieta en $x^2 - 2x - 1 = 0$"))
V.ok(all(sp.expand(rt**2 - (2 * rt + 1)) == 0 for rt in (al2, be2)),
     "combinada (1): α² = 2α + 1 (y lo mismo para β)",
     en=("respuestas:combinada", r"\M{\alpha^2 = 2\alpha + 1}"))
V.ok(all(sp.expand(sp.rem(x**n, mq, x) - (uu_ * x + vv_)) == 0 for n, (uu_, vv_) in {3: (5, 2), 4: (12, 5), 5: (29, 12)}.items())
     and all(sp.expand(rt**3 - (5 * rt + 2)) == 0 and sp.expand(rt**4 - (12 * rt + 5)) == 0 and sp.expand(rt**5 - (29 * rt + 12)) == 0
             for rt in (al2, be2)),
     "combinada (1): α³ = 5α + 2, α⁴ = 12α + 5 y α⁵ = 29α + 12 (resto de x^n entre x² − 2x − 1; también para β)",
     en=[("respuestas:combinada", r"\M{\alpha^3 = \alpha \cdot \alpha^2"), ("respuestas:combinada", r"\M{\alpha^4 = \alpha \cdot \alpha^3"),
         ("respuestas:combinada", r"\Ini{\alpha^5}{= \alpha \cdot \alpha^4"), ("respuestas:combinada", r"\Sig{= 12(2\alpha + 1) + 5\alpha = 29\alpha + 12}"), ("respuestas:combinada", "Con $\\beta$ ocurre lo mismo")])
V.ok(sp.expand(al2**4 + be2**4) == 34 and sp.expand(al2**5 + be2**5) == 82 and 12 * 2 + 10 == 34 and 29 * 2 + 24 == 82 and 5 + 5 == 10 and 12 + 12 == 24,
     "combinada (1): α⁴ + β⁴ = 12(α + β) + 10 = 34 y α⁵ + β⁵ = 29(α + β) + 24 = 82 (también con las raíces explícitas 1 ± √2)",
     en=[("respuestas:combinada", r"\Ini{\alpha^4 + \beta^4}{= 12(\alpha + \beta) + 10}"), ("respuestas:combinada", r"\Sig{= 12 \cdot 2 + 10 = 34}"),
         ("respuestas:combinada", r"\Ini{\alpha^5 + \beta^5}{= 29(\alpha + \beta) + 24}"), ("respuestas:combinada", r"\Sig{= 29 \cdot 2 + 24 = 82}")])
# Segunda vía, independiente: sumas de Newton p_n = 2 p_{n−1} + p_{n−2} (solo Vieta, sin reducir potencias)
pn = [2, 2]
for _ in range(4):
    pn.append(2 * pn[-1] + pn[-2])
V.ok(pn == [2, 2, 6, 14, 34, 82] and (2**2 - 2 * (-1)) == 6 and 6**2 - 2 * (-1)**2 == 34
     and sp.expand(al2**2 + be2**2) == 6 and sp.expand((al2**2 + be2**2)**2 - 2 * (al2 * be2)**2) == 34,
     "combinada (1), otra vía: α² + β² = 2² − 2(−1) = 6 y α⁴ + β⁴ = 6² − 2(−1)² = 34; las sumas de Newton 2, 2, 6, 14, 34, 82 dan los mismos valores",
     en=("respuestas:combinada", r"Comprobación: $\alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta = 6$ y"))
V.ok(sp.expand(al2**3 + be2**3) == 14 and 5 * 2 + 4 == 14 and pn[3] == 14,
     "combinada (2): α³ + β³ = 5(α + β) + 4 = 14",
     en=("respuestas:combinada", r"(2) \M{\alpha^3 + \beta^3 = 5(\alpha + \beta) + 4 = 14}"))
V.ok(sp.expand(al2**3 * be2**3) == -1 and (-1)**3 == -1 and sp.expand((al2 * be2)**3 - al2**3 * be2**3) == 0,
     "combinada (2): α³β³ = (αβ)³ = (−1)³ = −1",
     en=("respuestas:combinada", r"\M{\alpha^3\beta^3 = (\alpha\beta)^3 = (-1)^3 = -1}"))
V.ok(set(sp.solve(x**2 - 14 * x - 1, x)) == {sp.expand(al2**3), sp.expand(be2**3)} and sp.expand((x - al2**3) * (x - be2**3)) == x**2 - 14 * x - 1
     and sp.expand(al2**3) == 7 + 5 * r2 and sp.expand(be2**3) == 7 - 5 * r2,
     "combinada (2): (t − α³)(t − β³) = t² − 14t − 1; α³ = 7 + 5√2 y β³ = 7 − 5√2 son sus raíces; la ecuación es única (mónica de coeficientes dados por S y P)",
     en=("respuestas:combinada", r"La ecuación con soluciones $\alpha^3$ y $\beta^3$ es"))
V.ok(sp.expand((7 + 5 * r2)**2 - 14 * (7 + 5 * r2) - 1) == 0 and sp.expand((7 + 5 * r2)**2) == 99 + 70 * r2 and 14 * 7 == 98 and sp.expand(5 * al2 + 2) == 7 + 5 * r2,
     "combinada (2): α³ = 5α + 2 = 7 + 5√2 anula t² − 14t − 1: (99 + 70√2) − (98 + 70√2) − 1 = 0",
     en=[("respuestas:combinada", r"Comprobación: $\alpha^3 = 5\alpha + 2 = 7 + 5\sqrt{2}$, con"),
         ("respuestas:combinada", r"\M{(99 + 70\sqrt{2}) - (98 + 70\sqrt{2}) - 1 = 0}")])
V.ok(sp.expand((al2**2 + be2**2)**2) == 36 and sp.expand(2 * (al2 * be2)**2) == 2 and 36 != 34 and 36 - 2 == 34,
     "combinada, «Si se obtuvo 36»: (α² + β²)² = 36, y falta restar 2(αβ)² = 2")
V.ok(oficiales_con_clave([34, 82]) == [] and oficiales_con_clave([-14, -1]) == [] and oficiales_con_clave([14, -1]) == []
     and oficiales_con_clave([-4, -1]) == ["B2010-2"],
     "combinada: ninguna clave de oficial coincide con (34, 82) ni con los coeficientes (−14, −1) de la ecuación; el detector sí halla la clave de este oficial (−4, −1)")
V.ok(sp.minimal_polynomial(al2, x) == mq and sp.expand(sp.rem(x**4, x**2 - 2 * x - 1, x) - (12 * x + 5)) == 0
     and sp.expand(sp.rem(x**4, x**2 + 2 * x - 2, x) - (-16 * x + 12)) == 0 and (12, 5) != (-16, 12),
     "combinada: la ecuación x² − 2x − 1 no es la del oficial (x² + 2x − 2); la reducción de x⁴ es distinta")

# ---------- Inversa (e): P(x) = x³ + x² − 4x + 5 y la ecuación x² + px − 2 = 0
Pi = x**3 + x**2 - 4 * x + 5
mi = x**2 + p_ * x - 2
V.ok(sp.rem(x**3, mi, x) == (p_**2 + 2) * x - 2 * p_ and sp.expand(-p_ * (-p_ * x + 2) + 2 * x - ((p_**2 + 2) * x - 2 * p_)) == 0
     and sp.expand(x**2 - (-p_ * x + 2)) == sp.expand(mi),
     "inversa: x² = −px + 2 y x³ = x·x² = −px² + 2x = (p² + 2)x − 2p",
     en=[("respuestas:inversa", r"\M{x^2 = -px + 2}"), ("respuestas:inversa", r"\Ini{x^3}{= x \cdot x^2 = -px^2 + 2x}"),
         ("respuestas:inversa", r"\Sig{= -p(-px + 2) + 2x = (p^2 + 2)x - 2p}")])
resto_i = sp.rem(Pi, mi, x)
V.ok(sp.expand(resto_i - ((p_**2 - p_ - 2) * x + 7 - 2 * p_)) == 0 and sp.expand((p_**2 + 2) * x - 2 * p_ + (-p_ * x + 2) - 4 * x + 5 - resto_i) == 0
     and sp.expand(sp.quo(Pi, mi, x) * mi + resto_i - Pi) == 0,
     "inversa: P = (p² + 2)x − 2p + (−px + 2) − 4x + 5 = (p² − p − 2)x + 7 − 2p (resto de dividir P entre x² + px − 2)",
     en=[("respuestas:inversa", r"\Ini{P}{= (p^2 + 2)x - 2p + (-px + 2) - 4x + 5}"),
         ("respuestas:inversa", r"\Sig{= (p^2 - p - 2)x + 7 - 2p}")])
Pv = sp.symbols("Pv")
V.ok(sp.simplify(sp.solve(sp.Eq(Pv, (p_**2 - p_ - 2) * x + 7 - 2 * p_), x)[0] - (Pv + 2 * p_ - 7) / (p_**2 - p_ - 2)) == 0
     and all(all(not racional(Pi.subs(x, rt)) for rt in sp.solve(mi.subs(p_, pv), x)) and pv**2 - pv - 2 != 0
             for pv in (0, R(1, 2), 3, -3, 5, R(-5, 2))),
     "inversa (1): si p² − p − 2 ≠ 0, x = (P + 2p − 7)/(p² − p − 2) sería racional; y en efecto, con p = 0, 1/2, 3, −3, 5, −5/2 (soluciones irracionales) P es irracional",
     en=("respuestas:inversa", r"(1) $P$ racional con $x$ irracional exige"))
V.ok(sp.factor(p_**2 - p_ - 2) == (p_ - 2) * (p_ + 1) and sorted(sp.solve(p_**2 - p_ - 2, p_)) == [-1, 2],
     "inversa (1): p² − p − 2 = (p − 2)(p + 1), con raíces p = −1 y p = 2",
     en=("respuestas:inversa", r"\M{p^2 - p - 2 = (p - 2)(p + 1) = 0"))
V.ok(sp.discriminant(mi.subs(p_, -1), x) == 9 and sp.factor(mi.subs(p_, -1)) == (x - 2) * (x + 1) and sorted(sp.solve(mi.subs(p_, -1), x)) == [-1, 2]
     and sp.expand(sp.discriminant(mi, x) - (p_**2 + 8)) == 0 and (-1)**2 + 8 == 9 == 3**2,
     "inversa (1): con p = −1, x² − x − 2 = (x − 2)(x + 1) tiene discriminante 9 = 3² y soluciones racionales 2 y −1",
     en=("respuestas:inversa", "Con $p = -1$: la ecuación es"))
V.ok(sp.discriminant(mi.subs(p_, 2), x) == 12 and sorted(sp.solve(mi.subs(p_, 2), x), key=float) == [-1 - r3, -1 + r3] and sp.sqrt(12).is_rational is False
     and all(rt.is_irrational for rt in sp.solve(mi.subs(p_, 2), x)) and 2**2 + 8 == 12,
     "inversa (1): con p = 2, x² + 2x − 2 tiene discriminante 12 (no cuadrado) y soluciones −1 ± √3, irracionales",
     en=("respuestas:inversa", "Con $p = 2$: la ecuación es"))
V.ok(7 - 2 * 2 == 3 and sp.expand(resto_i.subs(p_, 2)) == 3 and sp.expand(resto_i.subs(p_, 2) - 3) == 0,
     "inversa (2): P = 7 − 2p = 3 con p = 2 (el coeficiente de x se anula)",
     en=("respuestas:inversa", r"(2) \M{P = 7 - 2p = 7 - 4 = 3}"))
V.ok(sp.expand((x**2 + 2 * x - 2) * (x - 1) + 3 - Pi) == 0,
     "inversa: x³ + x² − 4x + 5 = (x² + 2x − 2)(x − 1) + 3",
     en=("respuestas:inversa", r"\M{x^3 + x^2 - 4x + 5 = (x^2 + 2x - 2)(x - 1) + 3}"))
x_i = -1 + r3
V.ok(sp.expand(x_i**2 - (2 - 2 * x_i)) == 0 and sp.expand(x_i**3 - (6 * x_i - 4)) == 0 and sp.expand((6 * x_i - 4) + (2 - 2 * x_i) - 4 * x_i + 5) == 3
     and sp.expand(Pi.subs(x, x_i)) == 3 and sp.expand(Pi.subs(x, -1 - r3)) == 3,
     "inversa: con x = −1 + √3, x² = 2 − 2x, x³ = 6x − 4 y P = 3 (también en −1 − √3)",
     en=("respuestas:inversa", "Con $x = -1 + \\sqrt{3}$: $P = (6x - 4)"))


def p_irracional_y_P_racional(pv):
    """(¿raíces irracionales?, ¿P racional en ambas?) para x² + pv·x − 2 = 0, con valores exactos."""
    rs = sp.solve(mi.subs(p_, pv), x)
    return (all(rt.is_irrational for rt in rs), all(racional(Pi.subs(x, rt)) for rt in rs))


barrido = {R(k, 4): p_irracional_y_P_racional(R(k, 4)) for k in range(-40, 41)}
buenos = [pv for pv, (irr, rac) in barrido.items() if irr and rac]
V.ok(buenos == [2] and barrido[R(-1)] == (False, True) and barrido[R(2)] == (True, True) and barrido[R(1)] == (False, True)
     and all(rac == (pv == 2) for pv, (irr, rac) in barrido.items() if irr),
     "inversa, barrido de p ∈ [−10, 10] (paso 1/4): con soluciones irracionales, P es racional en ambas solo si p = 2; p = −1 y p = 1 tienen soluciones racionales (P racional sin la hipótesis)")
V.ok(sp.expand(Pi.subs(x, 2)) == 9 and sp.expand(Pi.subs(x, -1)) == 9 and 7 - 2 * (-1) == 9 and sp.expand(resto_i.subs(p_, -1)) == 9,
     "inversa, «Si se obtuvo p ∈ {2, −1}»: con p = −1 las soluciones son 2 y −1 (racionales) y P vale 9 en ambas")
V.ok(oficiales_con_clave([2, 3]) == [] and oficiales_con_clave([3]) == [] and (2, 3) != (-4, -1),
     "inversa: la respuesta (p, P) = (2, 3) no coincide con la clave de ningún oficial (la del oficial es (−4, −1))")
V.ok(sp.rem(Pi, x**2 + 2 * x - 2, x) == 3 and sp.rem(P.subs(a, -4), x**2 + 2 * x - 2, x) == -1 and 3 != -1,
     "inversa: la ecuación que resulta, x² + 2x − 2 = 0, es la del oficial, pero este P da 3 y el del oficial (a = −4) da −1")

V.fin()
