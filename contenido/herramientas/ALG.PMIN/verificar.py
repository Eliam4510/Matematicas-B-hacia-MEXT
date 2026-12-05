"""Verificación de la Herramienta «Reducción de potencias con el polinomio mínimo» (ALG.PMIN).

Los renglones de la demostración hablan de polinomios genéricos (P, m, q, r, d): se cubren con
comprobaciones explícitas sobre ejemplos exactos (división con resto, independencia lineal de
1, α, …, αⁿ⁻¹ sobre ℚ y el caso n = 2 con el coeficiente de √2). También se comprueban todos los
ejemplos de «Cuándo sirve» y de «Cuándo no sirve», incluido que en cada contraejemplo la
conclusión falla de verdad.

Uso:  python contenido/herramientas/ALG.PMIN/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, a, u, v = V.simbolos("x a u v")
r2, r3, r6 = sp.sqrt(2), sp.sqrt(3), sp.sqrt(6)

# =============================================================================================
# Resultado y demostración
# =============================================================================================
# Ejemplo exacto: α = √2 + √3, m = x⁴ − 10x² + 1 (n = 4) y un P de grado 9 con coeficientes racionales
al = r2 + r3
m = x**4 - 10 * x**2 + 1
P = x**9 - 3 * x**7 + sp.Rational(1, 2) * x**5 + 4 * x**3 - x + 7
q_, r_ = sp.div(P, m, x)
V.ok(sp.minimal_polynomial(al, x) == m and sp.degree(r_, x) < 4
     and sp.expand(q_ * m + r_ - P) == 0
     and all(c.is_rational for c in sp.Poly(q_, x).all_coeffs() + sp.Poly(r_, x).all_coeffs()),
     "división: P = q·m + r con q y r racionales y grado de r menor que 4 (ejemplo α = √2 + √3, P de grado 9)",
     en=("herramienta", "División de polinomios: $P = q\\,m + r$"))
V.ok(sp.simplify(m.subs(x, al)) == 0 and sp.simplify(P.subs(x, al) - r_.subs(x, al)) == 0
     and sp.simplify(q_.subs(x, al) * m.subs(x, al)) == 0,
     "evaluar en α: P(α) = q(α)·m(α) + r(α) = r(α) porque m(α) = 0 (mismo ejemplo)",
     en=("herramienta", "Evaluando en $\\alpha$: $P(\\alpha) = q(\\alpha)\\,m(\\alpha) + r(\\alpha) = r(\\alpha)$"))


s2, s3 = sp.symbols("s2 s3")


def coords(k):
    """Coordenadas de (√2 + √3)^k en la base 1, √2, √3, √6, tratando √2 y √3 como letras con s2² = 2, s3² = 3."""
    e = sp.rem(sp.rem(sp.expand((s2 + s3)**k), s2**2 - 2, s2), s3**2 - 3, s3)
    pol = sp.Poly(e, s2, s3)
    return [pol.coeff_monomial(1), pol.coeff_monomial(s2), pol.coeff_monomial(s3), pol.coeff_monomial(s2 * s3)]


# Unicidad: 1, α, α², α³ linealmente independientes sobre ℚ (determinante de coordenadas ≠ 0)
M = sp.Matrix([coords(k) for k in range(4)])
V.ok(M.det() != 0, "unicidad: 1, α, α², α³ son linealmente independientes sobre ℚ (α = √2 + √3, det ≠ 0): "
     "ningún racional no nulo de grado < 4 se anula en α",
     en=[("herramienta", "Si $r_1(\\alpha) = r_2(\\alpha)$"), ("herramienta", "Si $d \\neq 0$")])

# Caso n = 2: α = 1 + √2; u α + v racional ⇔ u = 0 (coeficiente de √2)
expr = sp.expand(u * (1 + r2) + v)
V.ok(expr.coeff(r2, 1) == u and expr.coeff(r2, 0) == u + v and sp.expand(expr.subs(u, 0)) == v,
     "n = 2: u(1 + √2) + v = (u + v) + u√2, racional ⇔ u = 0, y entonces vale v",
     en=[("herramienta", "Caso $n = 2$"), ("herramienta", "Luego $u = 0$")])

# =============================================================================================
# Cuándo sirve
# =============================================================================================
mm1 = x**2 - x - 1
V.ok([sp.rem(x**k, mm1, x) for k in (3, 4, 5)] == [2 * x + 1, 3 * x + 2, 5 * x + 3],
     "sirve: con α² = α + 1, α³ = 2α + 1, α⁴ = 3α + 2, α⁵ = 5α + 3")
mm2 = x**2 - 2 * x - 1
V.ok(sp.rem(x**3 - a * x, mm2, x) == (5 - a) * x + 2 and mm2.subs(x, 1 + r2).expand() == 0
     and sp.solveset(mm2, x, sp.S.Reals) == sp.FiniteSet(1 + r2, 1 - r2) and (1 + r2).is_irrational and (1 - r2).is_irrational
     and sp.expand((5 - a) * (1 + r2) + 2).coeff(r2, 1) == 5 - a
     and sp.expand(((5 - a) * (1 + r2) + 2).subs(a, 5)) == 2,
     "sirve: con α² = 2α + 1, α³ − aα = (5 − a)α + 2, racional ⇔ a = 5 (coeficiente de √2 en α = 1 + √2)")
b_ = 2 + r3
V.ok(sp.expand((b_ - 2)**2) == 3 and sp.expand(b_**2 - 4 * b_ + 1) == 0 and sp.minimal_polynomial(b_, x) == x**2 - 4 * x + 1
     and sp.degree(sp.minimal_polynomial(r2 + r3, x), x) == 2**2
     and sp.degree(sp.minimal_polynomial(r2 + r3 + sp.sqrt(5), x), x) <= 2**3,
     "sirve: β = 2 + √3 ⇒ (β − 2)² = 3 ⇒ β² − 4β + 1 = 0; con k raíces cuadradas el grado es ≤ 2^k (k = 2, 3)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
rr = sp.rem(x**3 + a * x + 1, x**2 - 4, x)
V.ok(sp.expand(rr - ((4 + a) * x + 1)) == 0
     and all(((4 + a) * z + 1).subs(a, av).is_rational for z in (2, -2) for av in (sp.Rational(-3), sp.Rational(1, 7), 5))
     and sp.factor(x**2 - 4) == (x - 2) * (x + 2),
     "no sirve: con x² = 4 (reducible), el resto de x³ + ax + 1 es (4 + a)x + 1, racional para todo a racional (raíces ±2)")
V.ok(sp.expand((1 + r2)**3 - (6 - r2) * (1 + r2)) == 3 and sp.expand((5 - (6 - r2)) * (1 + r2) + 2) == 3 and 6 - r2 != 5
     and sp.minimal_polynomial(1 + r2, x) == mm2
     and sp.expand(sp.rem(x**3 - (6 - r2) * x, mm2, x) - ((5 - (6 - r2)) * x + 2)) == 0,
     "no sirve: α = 1 + √2 (mínimo x² − 2x − 1) y a = 6 − √2: α³ − aα = (5 − a)α + 2 = 3, racional, y a ≠ 5")
# Qué usar entonces: «Cuándo no sirve» da la alternativa de cada caso
# (1) m reducible: se factoriza y se reduce con el factor que se anula en α; aquí es lineal (sustituir ±2)
V.ok(sp.factor_list(x**2 - 4)[1] == [(x - 2, 1), (x + 2, 1)]
     and sp.rem(x**3 + a * x + 1, x - 2, x) == ((4 + a) * x + 1).subs(x, 2) == 2 * a + 9
     and sp.rem(x**3 + a * x + 1, x + 2, x) == ((4 + a) * x + 1).subs(x, -2) == -2 * a - 7,
     "no sirve → alternativa: x² − 4 = (x − 2)(x + 2); reducir con x − 2 o x + 2 es sustituir x = 2 o x = −2 (9 + 2a, −7 − 2a)")
# (2) parámetro irracional: a = p + q√2 y separar la parte racional y la de √2
p_, q_r = sp.symbols("p q", rational=True)
num = sp.expand((5 - (p_ + q_r * r2)) * (1 + r2) + 2)
V.ok(sp.expand(num - ((7 - p_ - 2 * q_r) + (5 - p_ - q_r) * r2)) == 0
     and num.coeff(r2, 1) == 5 - p_ - q_r and sp.solve(num.coeff(r2, 1), p_) == [5 - q_r]
     and (6 + (-1)) == 5 and sp.expand(num.subs({p_: 6, q_r: -1})) == 3
     and sp.expand(num.subs({p_: 5, q_r: 0})) == 2,
     "no sirve → alternativa: con a = p + q√2, (5 − a)α + 2 = (7 − p − 2q) + (5 − p − q)√2, racional ⇔ p + q = 5 "
     "(a = 6 − √2: p + q = 5, valor 3; a = 5: valor 2)")
# (3) π y e no son raíz de ningún polinomio racional: la frase del texto es solo un límite del alcance (no se calcula nada)
V.ok(sp.pi.is_transcendental is not False and sp.E.is_transcendental is not False,
     "no sirve: π y e no son algebraicos (no tienen polinomio mínimo); el texto solo lo menciona")

# =============================================================================================
# «Cuándo sirve» y «Cuándo no sirve»
# =============================================================================================
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def reducir_sustituyendo(P, despeje):
    """Sustituye x² → despeje mientras quede grado ≥ 2 (la reducción «a mano» con m cuadrático)."""
    P = sp.expand(P)
    while sp.degree(P, x) >= 2:
        pol = sp.Poly(P, x)
        k = pol.degree()
        c = pol.coeff_monomial(x**k)
        P = sp.expand(P - c * x**k + c * x**(k - 2) * despeje)
    return P


# (a) el resto sale igual dividiendo que sustituyendo el despeje de α² (m cuadrático)
V.ok(sp.expand(reducir_sustituyendo(x**5, x + 1) - sp.rem(x**5, mm1, x)) == 0
     and sp.expand(reducir_sustituyendo(x**3 - a * x, 2 * x + 1) - sp.rem(x**3 - a * x, mm2, x)) == 0
     and sp.expand(reducir_sustituyendo(x**3 + x**2 + a * x + 1, 2 - 2 * x) - sp.rem(x**3 + x**2 + a * x + 1, x**2 + 2 * x - 2, x)) == 0,
     "sirve: despejar α² de m(α) = 0 y sustituirlo da el mismo resto que la división (x² = x + 1, x² = 2x + 1 y x² = 2 − 2x)")

# (b) exponente grande: período de una potencia constante (α² = −1 ⇒ α⁴ = 1 y α²⁰²³ = α³ = −α)
V.ok(sp.rem(x**4, x**2 + 1, x) == 1 and 2023 == 4 * 505 + 3 and sp.rem(x**2023, x**2 + 1, x) == -x and sp.rem(x**3, x**2 + 1, x) == -x,
     "sirve: con α² = −1, α⁴ = 1 y α²⁰²³ = α³ = −α (2023 = 4·505 + 3)")
V.excepcion("herramienta", "\\alpha^{2023} = \\alpha^3 = -\\alpha",
            "se comprueba arriba con el resto de x²⁰²³ entre x² + 1 (la cadena usa α² = −1, no es identidad entre símbolos)")
# hipótesis de existencia: la potencia ±1 solo existe si α es raíz de la unidad.
# Con α = 1 + √2 (|α| ≠ 1) ninguna potencia α^k, k ≤ 60, se reduce a la constante 1 o −1 módulo x² − 2x − 1;
# con x² + 1, x² − x + 1 y x² + x + 1 (raíces de la unidad) sí existe, de períodos 4, 6 y 3.
V.ok(abs(1 + r2) != 1
     and all(sp.Poly(sp.rem(x**k, mm2, x), x).degree() == 1 for k in range(1, 61))
     and all(sp.rem(x**k, x**2 + 1, x) in (1, -1) for k in (4,)) and sp.rem(x**3, x**2 - x + 1, x) == -1
     and sp.rem(x**3, x**2 + x + 1, x) == 1,
     "sirve (exponente grande): con α = 1 + √2 ninguna α^k (k ≤ 60) se reduce a ±1 módulo x² − 2x − 1 (|α| ≠ 1); "
     "con x² + 1, x² − x + 1 y x² + x + 1 sí (α⁴ = 1, α³ = −1, α³ = 1)")
# sin potencia ±1: elevar al cuadrado y reducir en cada paso da x², x⁴, x⁸, … y coincide con el resto de la división
cuad = sp.rem(x**2, mm2, x)                      # x² ≡ 2x + 1
cuadrados = [cuad]
for _ in range(5):                               # x⁴, x⁸, x¹⁶, x³², x⁶⁴
    cuadrados.append(sp.rem(sp.expand(cuadrados[-1]**2), mm2, x))
V.ok(cuad == 2 * x + 1 and all(sp.expand(cuadrados[i] - sp.rem(x**(2**(i + 1)), mm2, x)) == 0 for i in range(6))
     and all(sp.degree(c, x) == 1 for c in cuadrados),
     "sirve (exponente grande): elevar al cuadrado y reducir en cada paso (x², x⁴, …, x⁶⁴) coincide con el resto de la división entre x² − 2x − 1")
# potencia constante distinta de ±1: α = 1 + i, raíz de x² − 2x + 2, cumple α⁴ = −4,
# y α²⁰²³ = (−4)⁵⁰⁵α³; α^(qk + r) = c^q α^r. Sin potencia constante cuando las raíces (de m mínimo) no tienen todas el mismo valor absoluto:
# si α^k = c racional, el conjugado también cumple α'^k = c, luego |α| = |α'| (1 ± √2 no lo cumplen; ya se vio arriba que
# ningún resto de x^k, k ≤ 60, módulo x² − 2x − 1 es constante).
mi = x**2 - 2 * x + 2
V.ok(sp.expand((1 + sp.I)**2 - 2 * (1 + sp.I) + 2) == 0 and sp.expand((1 + sp.I)**4) == -4 and sp.rem(x**4, mi, x) == -4
     and sp.expand(sp.rem(x**2023, mi, x) - (-4)**505 * sp.rem(x**3, mi, x)) == 0
     and abs(1 + r2) != abs(1 - r2),
     "sirve (exponente grande): α = 1 + i (raíz de x² − 2x + 2) cumple α⁴ = −4 y α²⁰²³ = (−4)⁵⁰⁵α³; 1 ± √2 no tienen el mismo valor absoluto")
# la condición «raíces con valores absolutos no todos iguales» exige m MÍNIMO (irreducible): si α^k = c, cada conjugado β de α
# cumple β^k = c (m irreducible), luego |β|^k = |c| = |α|^k y todos los |β| coinciden. Con m reducible la condición falla:
# m = (x² + 1)(x − 2) tiene raíces ±i y 2 de valores absolutos 1, 1 y 2, y α = i cumple α⁴ = 1; m = x² − 3x + 2 tiene raíces 1 y 2
# de valores absolutos distintos, y α = 2 cumple α¹ = 2 (potencia constante).
m_red1 = sp.expand((x**2 + 1) * (x - 2))
m_red2 = x**2 - 3 * x + 2
V.ok(sp.Poly(mm2, x).is_irreducible and abs(1 + r2) != abs(1 - r2)
     and not sp.Poly(m_red1, x).is_irreducible and len({abs(rt) for rt in sp.roots(m_red1, x)}) == 2
     and sp.rem(x**4 - 1, x**2 + 1, x) == 0 and sp.expand(m_red1.subs(x, sp.I)) == 0
     and not sp.Poly(m_red2, x).is_irreducible and abs(1) != abs(2) and m_red2.subs(x, 2) == 0,
     "no sirve (hipótesis «m mínimo»): x² − 2x − 1 es irreducible y 1 ± √2 no tienen el mismo valor absoluto; con m reducible falla: "
     "(x² + 1)(x − 2) tiene raíces de valores absolutos 1, 1 y 2 y α = i cumple α⁴ = 1; x² − 3x + 2 tiene raíces 1 y 2 y α = 2 cumple α¹ = 2")
V.excepcion("herramienta", "\\alpha^{2023} = (-4)^{505}\\alpha^3", "se comprueba arriba con el resto de x²⁰²³ entre x² − 2x + 2 (usa α⁴ = −4)")
V.excepcion("herramienta", "\\alpha^{qk + r} = c^q\\alpha^r", "usa la hipótesis α^k = c; regla general, no identidad entre símbolos")
# exponente que no es potencia de 2: se multiplican, reduciendo, los cuadrados que lo forman (100 = 64 + 32 + 4)
red100 = sp.rem(sp.expand(sp.rem(sp.expand(cuadrados[5] * cuadrados[4]), mm2, x) * cuadrados[1]), mm2, x)
V.ok(100 == 64 + 32 + 4 and sp.expand(red100 - sp.rem(x**100, mm2, x)) == 0,
     "sirve (exponente grande): x¹⁰⁰ = x⁶⁴·x³²·x⁴ multiplicando y reduciendo los cuadrados da el resto de la división entre x² − 2x − 1")
# citas contra su clave oficial: MEXT 2008 · 1-(2) (x²⁰⁰⁷ entre x² − x + 1) y MEXT 2009 · 1-(1) (ω¹⁰ + ω⁵ + 3, x² + x + 1)
W = sp.Symbol("W")
f082, f091 = filas["B2008-1-2"], filas["B2009-1-1"]
V.ok("x^2 - x + 1" in f082["enunciado"] and sp.rem(x**2007, x**2 - x + 1, x) == -1 and sp.rem(x**3, x**2 - x + 1, x) == -1
     and "-1" in f082["clave"] and "x^2 + x + 1" in f091["enunciado"]
     and sp.rem(W**10 + W**5 + 3, W**2 + W + 1, W) == 2 and f091["respuesta_oficial"].strip() == "2",
     "cita: MEXT 2008 · 1-(2) reduce x²⁰⁰⁷ y x³ entre x² − x + 1 (x³ ≡ −1) y MEXT 2009 · 1-(1) reduce ω¹⁰ + ω⁵ + 3 con x² + x + 1 "
     "(período 3): la misma idea de buscar una potencia constante, contra su clave")

# (c) criterio de irracionalidad: el discriminante no es el cuadrado de un racional
disc2 = sp.discriminant(mm2, x)
V.ok(disc2 == 8 and sp.sqrt(disc2).is_rational is False and sp.discriminant(x**2 - 4, x) == 16 and sp.sqrt(16).is_rational,
     "sirve: x² − 2x − 1 tiene discriminante 8 (no es cuadrado: raíces irracionales); x² − 4 tiene 16 (cuadrado: raíces racionales)")

# (d) cita: MEXT 2024 · Sección 2, inciso (3): con dos parámetros y dos raíces, la reducción da dos condiciones (clave 1/3 y 8/3)
bb_, cc_ = sp.symbols("bb cc")
f242 = filas["B2024-2"]
red242 = sp.rem(bb_ * x**3 - cc_ * x + 1, x**2 - 3 * x + 1, x)
sol242 = sp.solve([sp.Poly(red242, x).coeff_monomial(x), sp.Poly(red242, x).coeff_monomial(1)], [bb_, cc_], dict=True)
V.ok("bx^{3} - cx + 1" in f242["enunciado"] and sp.expand((x + 1) * (x**2 - 3 * x + 1) - (x**3 - 2 * x**2 - 2 * x + 1)) == 0
     and sol242 == [{bb_: sp.Rational(1, 3), cc_: sp.Rational(8, 3)}]
     and "\\dfrac{1}{3}" in f242["clave"] and "\\dfrac{8}{3}" in f242["clave"],
     "cita: MEXT 2024 · Sección 2 (3): f₋₁ = (x + 1)(x² − 3x + 1); reducir bx³ − cx + 1 entre x² − 3x + 1 y anular los dos coeficientes "
     "(dos raíces distintas) da b = 1/3, c = 8/3, como su clave")

# (e) suma de dos raíces: elevar primero al cuadrado (γ = √2 + √5); la ecuación que da el procedimiento puede no ser la mínima
gam = r2 + sp.sqrt(5)
V.ok(sp.expand(gam**2) == 7 + 2 * sp.sqrt(10) and sp.expand((gam**2 - 7)**2) == 40
     and sp.expand(gam**4 - 14 * gam**2 + 9) == 0 and sp.minimal_polynomial(gam, x) == x**4 - 14 * x**2 + 9,
     "sirve: γ = √2 + √5 ⇒ γ² = 7 + 2√10 ⇒ (γ² − 7)² = 40 ⇒ γ⁴ − 14γ² + 9 = 0 (y es el mínimo)")
dd8 = r2 + sp.sqrt(8)       # = 3√2: aislar √8 y elevar da una ecuación de grado 4, pero el mínimo tiene grado 2
V.ok(sp.expand((dd8 - r2)**2 - 8) == 0 and sp.expand(dd8**4 - 20 * dd8**2 + 36) == 0
     and sp.factor(x**4 - 20 * x**2 + 36) == (x**2 - 18) * (x**2 - 2)
     and sp.minimal_polynomial(dd8, x) == x**2 - 18 and sp.degree(sp.minimal_polynomial(dd8, x), x) < 2**2,
     "sirve: la ecuación del procedimiento anula al número pero puede no ser la mínima (√2 + √8 = 3√2: x⁴ − 20x² + 36 = (x² − 18)(x² − 2), mínimo x² − 18)")

texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f in texto for f in ("$(4 + a)x + 1$", "$a = 6 - \\sqrt{2}$", "vale $3$, racional, aunque $a \\neq 5$", "$\\pi$ o $e$", "de raíces irracionales",
                              "basta sustituir $x = 2$ o $x = -2$", "$(7 - p - 2q) + (5 - p - q)\\sqrt{2}$", "$p + q = 5$",
                              "el mónico de coeficientes racionales y menor grado que lo anula",
                              "sin denominadores nuevos", "el criterio del coeficiente nulo ya no",
                              "el resto es el mismo que da la división", "el discriminante de $x^2 - 2x - 1$ es $8$",
                              "discriminante $16$, un cuadrado", "$\\gamma^4 - 14\\gamma^2 + 9 = 0$",
                              "pero no tiene por qué ser la de grado mínimo", "$\\alpha^{2023} = \\alpha^3 = -\\alpha$",
                              "\\VerProblema{B2008-1-2}", "\\VerProblema{B2009-1-1}", "\\VerProblema{B2024-2}",
                              "$\\alpha^k = c$ con $c$ racional", "$\\alpha^4 = -4$", "la constante es $\\pm 1$",
                              "no tengan todas el mismo valor absoluto", "$\\alpha^{100} = \\alpha^{64}\\alpha^{32}\\alpha^4$")),
     "texto: trae los ejemplos, las alternativas y las remisiones comprobados arriba")
V.ok("e^{\\pi}" not in texto and "(\\ln x)/x" not in texto,
     "la Herramienta no compara e^π y π^e (no corresponde a ningún oficial del sub-tema)")

V.fin()
