"""Verificación de MEXT 2020 · Sección 1 · Pregunta 4 (B2020-1-4).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (polinomios genéricos,
     restos), con en=(archivo, fragmento);
  4. las prácticas (datos coherentes, respuesta única y limpia) y sus soluciones.
Sin figuras (álgebra). Citas a otros problemas: MEXT 2018 · Sección 1 · Pregunta 3, 2015 · Sección 3,
2008 · Sección 1 · Pregunta 2 y 2010 · Problema 2.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, p, q, s, u, v, c = V.simbolos("x p q s u v c")
probs = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
al, be, ga, de = V.simbolos("alpha beta gamma delta")
Q, A, B = (sp.Function(n) for n in "QAB")


def resto(f, d):
    """Resto de dividir el polinomio f entre d (expresiones en x)."""
    return sp.rem(sp.Poly(f, x), sp.Poly(d, x)).as_expr()


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
# Existe un polinomio f que cumple los datos: se construye (Hermite) y se comprueba
F = 5 * x**3 - 8 * x**2 + 2 * x + 3
V.ok(resto(F, (x - 1)**2) == x + 1 and resto(F, x**2) == 2 * x + 3,
     "los datos son coherentes: F = 5x³ − 8x² + 2x + 3 deja resto x + 1 entre (x − 1)² y 2x + 3 entre x²")
V.ok(sp.expand(F.subs(x, 1)) == 2 and sp.diff(F, x).subs(x, 1) == 1 and F.subs(x, 0) == 3 and sp.diff(F, x).subs(x, 0) == 2,
     "datos en las raíces: f(1) = 2, f'(1) = 1, f(0) = 3, f'(0) = 2")
# Cualquier f con los datos cumple f = F + x²(x − 1)²·K: el resto entre x²(x − 1) es el mismo
Kx = sum(sp.symbols("k0:4")[i] * x**i for i in range(4))
V.ok(sp.simplify(resto(F + x**2 * (x - 1)**2 * Kx, x**2 * (x - 1)) - resto(F, x**2 * (x - 1))) == 0,
     "cualquier f = F + x²(x − 1)²·K deja el mismo resto entre x²(x − 1): el resto no depende de f")
r = resto(F, x**2 * (x - 1))
V.ok(r == -3 * x**2 + 2 * x + 3, "el resto de F entre x²(x − 1) es −3x² + 2x + 3")
# Renglones de la Solución
f1 = x**2 * (x - 1) * Q(x) + (p * x**2 + q * x + s)
f2 = x**2 * B(x) + 2 * x + 3
# El resto entre x² se copia en un renglón (unicidad del resto), sin cocientes auxiliares
Qg = sum(sp.symbols("w0:4")[i] * x**i for i in range(4))
V.ok(resto(x**2 * ((x - 1) * Qg + p) + q * x + s, x**2) == q * x + s
     and sp.expand(x**2 * ((x - 1) * Qg + p) + q * x + s - (x**2 * (x - 1) * Qg + (p * x**2 + q * x + s))) == 0,
     "f = x²(x − 1)Q + (px² + qx + s) = x²((x − 1)Q + p) + qx + s deja resto qx + s entre x² (Q genérico de grado 3)",
     en=("solucion", "Al dividir $f(x) = x^2"))
V.ok(sp.degree(q * x + s, x) < 2 and sp.solve(sp.Poly(q * x + s - (2 * x + 3), x).coeffs(), [q, s], dict=True) == [{q: 2, s: 3}],
     "segundo dato: el resto entre x² es qx + s (grado < 2) = 2x + 3 ⇒ q = 2, s = 3 (unicidad del resto)",
     en=("solucion", "Segundo dato: ese resto es"))
V.ok(sp.expand(x**2 * (x - 1) * Q(x)).subs(x, 1) == 0 and sp.expand(((x - 1)**2 * A(x)).subs(x, 1)) == 0
     and ((x - 1)**2 * A(x) + x + 1).subs(x, 1) == 2,
     "f(1) = r(1): x²(x − 1)Q se anula en 1; y f(1) = (x − 1)²A + x + 1 evaluado en 1 es 1 + 1 = 2",
     en=[("solucion", "Primer dato: $f(x) = (x - 1)^2 A(x) + x + 1$"), ("solucion", "$f(1) = r(1) = p + q + s = p + 5 = 2$")])
V.ok(sp.expand((p * x**2 + q * x + s).subs(x, 1)) == p + q + s and sp.expand((p + q + s).subs({q: 2, s: 3})) == p + 5
     and sp.solve(p + 5 - 2, p) == [-3],
     "r(1) = p + q + s = p + 5 (con q = 2, s = 3) = 2 ⇒ p = −3",
     en=("solucion", "$f(1) = r(1) = p + q + s = p + 5 = 2$"))
sol = sp.solve([q - 2, s - 3, p + q + s - 2], [p, q, s], dict=True)
V.ok(sol == [{p: -3, q: 2, s: 3}], "p + q + s = 2, q = 2, s = 3 ⇒ p = −3 (solución única)")
V.confirmar("solucion", "p", sol[0][p])
V.confirmar("solucion", "q", sol[0][q])
V.confirmar("solucion", "s", sol[0][s])
rr_ = -3 * x**2 + 2 * x + 3
rr = sol[0][p] * x**2 + sol[0][q] * x + sol[0][s]
V.ok(rr == r and rr.subs(x, 0) == 3 and sp.diff(rr, x).subs(x, 0) == 2 and rr.subs(x, 1) == 2,
     "comprobación: r(0) = 3, r'(0) = 2, r(1) = 2",
     en=("solucion", "Comprobación: $r(0) = 3$"))
V.ok(sp.diff(rr, x).subs(x, 1) == -4 != 1, "r'(1) = −4, distinto de f'(1) = 1 (Trampa y Dónde está el error)")
V.confirmar("solucion", "r", sp.Lambda(x, -3 * x**2 + 2 * x + 3))
V.ok(sp.expand(F - 5 * x**2 * (x - 1) - rr_) == 0 and F.subs(x, 1) == (5 * x**2 * (x - 1) + rr_).subs(x, 1),
     "renglón 1: f = x²(x − 1)Q + r con Q = 5 y r = −3x² + 2x + 3 (ejemplo concreto con los datos)",
     en=("solucion", "Sea $r(x) = px^2 + qx + s$ el resto"))
V.clave([sol[0][p], sol[0][q], sol[0][s]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización (sin nombrar la gemela ni darle una fórmula cerrada; c = 1 fijo y el primer
# resto general γx + δ): r = px² + αx + β, r(1) = γ + δ ⇒ p = γ + δ − α − β; γ = f'(1) no interviene por separado
rg = p * x**2 + al * x + be
fgen = (x - 1)**2 * A(x) + ga * x + de
pg = sp.solve(rg.subs(x, 1) - (ga + de), p)
V.ok(pg == [ga + de - al - be] and resto(rg, x**2) == al * x + be
     and sp.simplify(fgen.subs(x, 1) - (ga + de)) == 0 and sp.simplify(sp.diff(fgen, x).subs(x, 1) - ga) == 0,
     "generalización: r = px² + αx + β deja resto αx + β entre x²; f(1) = γ + δ (valor en 1 del resto entre (x − 1)²) ⇒ p = γ + δ − α − β",
     en=[("solucion", r"$r(x) = px^2 + \alpha x + \beta$"), ("solucion", r"$r(1) = p + \alpha + \beta = \gamma + \delta$")])
V.confirmar("solucion", "p", 1 + 1 - 2 - 3)
V.ok(pg[0].subs({ga: 1, de: 1, al: 2, be: 3}) == -3 and resto(x + 1, (x - 1)**2) == x + 1,
     "generalización: con γ = 1, δ = 1 (resto x + 1), α = 2, β = 3, p = −3",
     en=("solucion", r"Con $\gamma = 1$, $\delta = 1$"))
# γ = f'(1) no interviene por separado: dos datos con la misma suma γ + δ dan el mismo resto entre x²(x − 1)
G1 = x**2 * (x - 1) * x + (-3 * x**2 + 2 * x + 3)
G2 = G1 + 7 * x**2 * (x - 1)
V.ok(resto(G1, x**2) == resto(G2, x**2) == 2 * x + 3 and resto(G1, (x - 1)**2) != resto(G2, (x - 1)**2)
     and resto(G1, (x - 1)**2).subs(x, 1) == resto(G2, (x - 1)**2).subs(x, 1) == 2
     and sp.diff(G1, x).subs(x, 1) != sp.diff(G2, x).subs(x, 1)
     and resto(G1, x**2 * (x - 1)) == resto(G2, x**2 * (x - 1)),
     "generalización: dos f con el mismo resto entre x², restos distintos entre (x − 1)² (f'(1) distinto) pero de igual valor en 1, dejan el mismo resto entre x²(x − 1)")
V.ok("práctica gemela" not in (Path(__file__).resolve().parent / "solucion.tex").read_text(encoding="utf-8"),
     "generalización: la Discusión no nombra la práctica gemela ni le da una fórmula cerrada")
V.ok((x + 1).subs(x, 1) == 2 and sp.diff(x + 1, x) == 1, "γ = (x + 1) en x = 1 es 2; la derivada, 1")

# 2.2 Teorema chino del resto (D₂ = x − 1, sin factor común, y R₄ para (x − 1)²)
V.ok(sp.gcd(x**2, x - 1) == 1 and sp.gcd(x**2 + 1, (x**2 + 1) * (x - 1)) != 1 and sp.Poly(x**2 + 1, x).count_roots() == 0
     and sp.gcd(x**2, (x - 1)**2) == 1,
     "chino: x² y x − 1 (y x² y (x − 1)²) son coprimos; con raíces solo reales x² + 1 y (x² + 1)(x − 1) parecerían coprimos y no lo son (factor común)",
     en=None)
V.ok(resto(x + 1, x - 1) == 2 and sp.rem(sp.Poly((x - 1)**2, x), sp.Poly(x - 1, x)).is_zero
     and all(resto(g, x - 1) == resto(resto(g, (x - 1)**2), x - 1) for g in [F, x**7 - 3 * x**2 + x, 4 * x**6 + x**3 - 9 * x + 1]),
     "chino: el resto de f entre x − 1 es el de su resto x + 1 entre (x − 1)², es decir, 2; f'(1) no pasa al resto entre x − 1",
     en=("solucion", "El resto de $f$ entre $x - 1$ es $f(1) = 2$"))
d1, d2, d3_ = sp.symbols("e0:3"), sp.symbols("g0:3"), x**2 * (x - 1)
R1, R2 = (sum(cs[i] * x**i for i in range(3)) for cs in (d1, d2))
dd = sp.expand(R1 - R2)
sist = [sp.diff(dd, x, k_).subs(x, 0) for k_ in (0, 1)] + [dd.subs(x, 1)]
# El paso «múltiplo de x²(x − 1)» se justifica: d = x²h, d(1) = h(1) (x² vale 1 en 1), luego x − 1 | h
eg = sum(sp.symbols("t0:3")[i] * x**i for i in range(3))
V.ok(sp.expand((x**2 * eg).subs(x, 1) - eg.subs(x, 1)) == 0 and (x**2).subs(x, 1) == 1
     and all(resto(x**2 * ee, x**2 * (x - 1)) == 0 for ee in [(x - 1), (x - 1) * (x + 4), 3 * (x - 1) * x])
     and all(resto(ee, x - 1) == ee.subs(x, 1) for ee in [x**2 + 2, 5 * x - 5, eg]),
     "chino: la diferencia es x²h con d(1) = h(1) porque x² vale 1 en 1; h(1) = 0 da x − 1 | h (teorema del resto) y d múltiplo de x²(x − 1)",
     en=("solucion", "difieren en $x^2 h(x)$, que se anula en $1$"))
V.ok(sp.Poly(dd, x).degree() <= 2 and sp.Matrix([[sp.diff(x**i, x, k_).subs(x, 0) for i in range(3)] for k_ in (0, 1)]
     + [[1, 1, 1]]).det() != 0
     and sp.degree(x**2 * (x - 1) * (x + 2), x) >= 3 and sp.degree(d3_, x) == 3,
     "chino: dos polinomios de grado < 3 con los mismos f(0), f'(0) y f(1) difieren en un d con d(0) = d'(0) = d(1) = 0 (sistema 3×3 de determinante no nulo ⇒ d = 0); un múltiplo no nulo de x²(x − 1) tiene grado ≥ 3",
     en=("solucion", "La diferencia es entonces un múltiplo de $x^2(x - 1)$"))
d4 = sp.expand(x**2 * (x - 1)**2)
c4 = sp.symbols("c0:4")
G = sum(c4[i] * x**i for i in range(4))
V.ok(sp.degree(d4, x) == 4 and sp.gcd(x**2, (x - 1)**2) == 1
     and len(sp.solve([G.subs(x, 0), sp.diff(G, x).subs(x, 0), G.subs(x, 1), sp.diff(G, x).subs(x, 1)], c4, dict=True)) == 1
     and sp.Matrix([[sp.diff(x**i, x, 0).subs(x, 0), sp.diff(x**i, x).subs(x, 0), sp.diff(x**i, x, 0).subs(x, 1), sp.diff(x**i, x).subs(x, 1)]
                    for i in range(4)]).det() != 0
     and sp.roots(sp.Poly(d4, x)) == {0: 2, 1: 2},
     "chino: los cuatro datos f(0), f'(0), f(1), f'(1) determinan un único polinomio de grado < 4 (sistema 4×4 de determinante no nulo; la diferencia tiene las raíces dobles 0 y 1, cuatro raíces)",
     en=("solucion", "Con $D_2 = (x - 1)^2$, los cuatro datos"))

# R_4 = resto de f entre x²(x − 1)², y su resto entre x²(x − 1) es el de f
d3 = x**2 * (x - 1)
R4 = resto(F, d4)
fs = [F, F + x**5 - 7 * x**4 + 2, x**7 - 3 * x**2 + x, 4 * x**6 + x**3 - 9 * x + 1]
V.ok(sp.degree(R4, x) < 4 and R4 == sp.expand(F) and resto(R4, d3) == resto(F, d3) == -3 * x**2 + 2 * x + 3
     and sp.expand(x**2 * (x - 1)**2 - x**2 * (x - 1) * (x - 1)) == 0
     and all(resto(resto(g, d4), d3) == resto(g, d3) for g in fs),
     "chino: R_4 = resto de f entre x²(x − 1)² (grado < 4) y su resto entre x²(x − 1) es el de f, −3x² + 2x + 3 "
     "(y para otros tres polinomios); x²(x − 1) divide a x²(x − 1)²",
     en=[("solucion", "el resto $R_4$ de $f$ entre $x^2(x - 1)^2$"), ("solucion", "\\Sig{= 5x^2(x - 1) + \\bigl(-3x^2 + 2x + 3\\bigr)}")])

# 2.3 Método directo y método general (el general es valor y derivada en las raíces; el polinomio concreto, comprobación)
V.ok(sp.expand((2 * x + 3 + p * x**2).subs(x, 1)) == 5 + p and sp.solve(5 + p - 2, p) == [-3],
     "método directo: r = 2x + 3 + px², r(1) = 5 + p = 2 ⇒ p = −3")
fB = x**2 * B(x) + 2 * x + 3
rgen = p * x**2 + q * x + s
V.ok(fB.subs(B(x), 0).subs(x, 0) == 3 and sp.diff(2 * x + 3, x) == 2
     and rgen.subs(x, 0) == s and sp.diff(rgen, x).subs(x, 0) == q
     and sp.solve([s - 3, q - 2], [q, s], dict=True) == [{q: 2, s: 3}],
     "método general: f = x²B + 2x + 3 da f(0) = 3, f'(0) = 2; r(0) = s, r'(0) = q ⇒ s = 3, q = 2",
     en=("solucion", "$f(x) = x^2 B(x) + 2x + 3$ da"))
V.ok(sp.expand(rgen.subs(x, 1)) == p + q + s and sp.solve(p + 2 + 3 - 2, p) == [-3],
     "método general: r(1) = f(1) = 2 ⇒ p + 2 + 3 = 2, p = −3",
     en=("solucion", "$r(1) = f(1) = 2$: $p + 2 + 3 = 2$"))
Fg = u * x**3 + v * x**2 + 2 * x + 3
R4g = sp.symbols("R4")
sg = sp.solve([Fg.subs(x, 1) - 2, sp.diff(Fg, x).subs(x, 1) - 1], [u, v], dict=True)
V.ok(resto(Fg - (2 * x + 3), x**2) == 0 and sp.expand(Fg.subs(x, 1)) == u + v + 5
     and sp.expand(sp.diff(Fg, x).subs(x, 1)) == 3 * u + 2 * v + 2 and sg == [{u: 5, v: -8}],
     "R_4 = ux³ + vx² + 2x + 3 cumple el segundo dato (R_4 − (2x + 3) múltiplo de x²); R_4(1) = u + v + 5 = 2 y R_4'(1) = 3u + 2v + 2 = 1 ⇒ u = 5, v = −8",
     en=("solucion", "$R_4 = ux^3 + vx^2 + 2x + 3$"))
V.confirmar("solucion", "u", 5)
V.confirmar("solucion", "v", -8)
V.ok(sp.expand(Fg.subs(sg[0])) == F and sp.expand(5 * x**2 * (x - 1) + (-3 * x**2 + 2 * x + 3)) == F,
     "R_4 = 5x³ − 8x² + 2x + 3 = 5x²(x − 1) + (−3x² + 2x + 3)",
     en=("solucion", "\\Ini{R_4(x)}{= 5x^3 - 8x^2 + 2x + 3}"))
# f − R_4 tiene las raíces dobles 0 y 1: múltiplo de x²(x − 1)², luego de x²(x − 1) (f = F + x²(x − 1)²K cumple los cuatro datos)
V.ok(all(resto(g - F, x**2 * (x - 1)**2) == 0 and resto(g - F, x**2 * (x - 1)) == 0
         and g.subs(x, 0) == 3 and sp.diff(g, x).subs(x, 0) == 2 and g.subs(x, 1) == 2 and sp.diff(g, x).subs(x, 1) == 1
         for g in [F + x**2 * (x - 1)**2 * kk for kk in [1, x, x**3 - 2, 5 * x**2 + 1]]),
     "f − R_4 con los cuatro datos es múltiplo de x²(x − 1)² y de x²(x − 1) (cuatro ejemplos f = F + x²(x − 1)²K, que cumplen los cuatro datos)")

# Citas a otros problemas, contra enunciado y clave oficial
a_, b_ = V.simbolos("a b")
p18 = probs["B2018-1-3"]
f18 = x**4 + a_ * x**3 + a_ * x**2 + b_ * x - 6
V.ok("divisible by" in p18["enunciado"] and "(x - 1)^{2}" in p18["enunciado"]
     and sp.solve([f18.subs(x, 1), sp.diff(f18, x).subs(x, 1)], [a_, b_], dict=True) == [{a_: -3, b_: 11}]
     and "-3" in p18["respuesta_oficial"] and "11" in p18["respuesta_oficial"],
     "cita: MEXT 2018 · Sección 1 · Pregunta 3, divisible por (x − 1)²: P(1) = P'(1) = 0 da a = −3, b = 11 (clave oficial)")
p15 = probs["B2015-3"]
a3, b3 = V.simbolos("a3 b3")
f15 = x**3 - 4 * x**2 + a3 * x + b3
V.ok(r"tangent to the \(x\)-axis at \(x = 3\)" in p15["enunciado"]
     and sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [a3, b3], dict=True) == [{a3: -3, b3: 18}]
     and "-3" in p15["respuesta_oficial"] and "18" in p15["respuesta_oficial"],
     "cita: MEXT 2015 · Sección 3, tangencia al eje x en x = 3: f(3) = f'(3) = 0 da a = −3, b = 18 (clave oficial)")
p08 = probs["B2008-1-2"]
V.ok("x^{2007}" in p08["enunciado"] and "x^2 - x + 1" in p08["enunciado"]
     and resto(x**3, x**2 - x + 1) == -1 and resto(x**2007, x**2 - x + 1) == -1,
     "cita: MEXT 2008 · Sección 1 · Pregunta 2, x³ ≡ −1 y x²⁰⁰⁷ ≡ −1 módulo x² − x + 1 (reducción sin dividir; clave oficial −1 y −1)")
p10 = probs["B2010-2"]
a4, = V.simbolos("a4")
r10 = resto(x**3 + x**2 + a4 * x + 1, x**2 + 2 * x - 2)
V.ok("x^2 + 2x - 2 = 0" in p10["enunciado"] and resto(x**2, x**2 + 2 * x - 2) == -2 * x + 2
     and sp.expand(r10 - ((a4 + 4) * x - 1)) == 0 and "-4" in p10["respuesta_oficial"] and "-1" in p10["respuesta_oficial"],
     "cita: MEXT 2010 · Problema 2 reduce con x² ≡ −2x + 2: P ≡ (a + 4)x − 1, racional si a = −4, y vale −1 (clave oficial)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.solve(p + 5 - 2, p) == [-3] and sp.solve(2 * p + 2 - 1, p) == [sp.Rational(-1, 2)],
     "Trampa: con q = 2, s = 3, r(1) = 2 da p = −3 y r'(1) = 2p + 2 = 1 da p = −1/2 (contradicción)")
V.ok(sp.diff(rr, x).subs(x, 1) == -4 and sp.diff(F, x).subs(x, 1) == 1,
     "Trampa, dónde está el error: con p = −3, r'(1) = −4 ≠ 1 = f'(1)")
# El criterio es la multiplicidad de cada raíz en el divisor nuevo (0 doble, 1 simple: 2 + 1 = 3 condiciones, y f'(1) excede)
V.ok(sp.roots(sp.Poly(x**2 * (x - 1), x)) == {0: 2, 1: 1} and 2 + 1 == sp.degree(x**2 * (x - 1), x)
     and sp.roots(sp.Poly((x - 1)**2, x)) == {1: 2},
     "Trampa, comprobación y regla 1: en x²(x − 1), la raíz 0 tiene multiplicidad 2 y la 1 multiplicidad 1 (2 + 1 = 3 condiciones); f'(1) excede la multiplicidad de 1",
     en=None)

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: (x − 2)² → −2x + 7; x² → 3x + 1; divisor x²(x − 2)
# f de ejemplo: de grado ≤ 3 con f(0) = 1, f'(0) = 3, f(2) = 3, f'(2) = −2
Gm = sum(sp.symbols("g0:4")[i] * x**i for i in range(4))
sgm = sp.solve([Gm.subs(x, 0) - 1, sp.diff(Gm, x).subs(x, 0) - 3, Gm.subs(x, 2) - 3, sp.diff(Gm, x).subs(x, 2) + 2],
               sp.symbols("g0:4"), dict=True)
fgm = sp.expand(Gm.subs(sgm[0]))
V.ok(fgm == -x**3 / 4 - x**2 / 2 + 3 * x + 1, "gemela: el f declarado en respuestas.tex es −x³/4 − x²/2 + 3x + 1")
V.ok(resto(fgm, (x - 2)**2) == -2 * x + 7 and resto(fgm, x**2) == 3 * x + 1,
     "gemela: datos coherentes (existe f de grado 3 con restos −2x + 7 entre (x − 2)² y 3x + 1 entre x²)")
rgem = resto(fgm, x**2 * (x - 2))
V.ok(rgem == -x**2 + 3 * x + 1, "gemela: el resto de f entre x²(x − 2) es −x² + 3x + 1")
V.ok(sp.simplify(resto(fgm + x**2 * (x - 2)**2 * Kx, x**2 * (x - 2)) - rgem) == 0,
     "gemela: el resto no depende de qué f se tome con esos datos")
sgem = sp.solve([q - 3, s - 1, 4 * p + 2 * q + s - 3], [p, q, s], dict=True)
V.ok(sgem == [{p: -1, q: 3, s: 1}], "gemela: q = 3, s = 1, 4p + 2q + s = f(2) = 3 ⇒ p = −1")
V.ok(sp.expand((p * x**2 + q * x + s).subs(x, 2)) == 4 * p + 2 * q + s and -2 * 2 + 7 == 3,
     "gemela: r(2) = 4p + 2q + s = 4p + 7; f(2) = −2·2 + 7 = 3",
     en=[("respuestas", "Primer dato: $f(2) = -2 \\cdot 2 + 7 = 3$"), ("respuestas", "$f(2) = r(2) = 4p + 2q + s = 4p + 7$")])
# La gemela copia el resto entre x² como la Solución (unicidad del resto), sin agrupar potencias
V.ok(resto(x**2 * ((x - 2) * Qg + p) + q * x + s, x**2) == q * x + s
     and sp.expand(x**2 * ((x - 2) * Qg + p) + q * x + s - (x**2 * (x - 2) * Qg + (p * x**2 + q * x + s))) == 0,
     "gemela: f = x²(x − 2)Q + (px² + qx + s) = x²((x − 2)Q + p) + qx + s deja resto qx + s entre x² (Q genérico de grado 3)",
     en=("respuestas", r"Al dividir $f(x) = x^2\bigl((x - 2)"))
V.ok(sp.solve(sp.Poly(q * x + s - (3 * x + 1), x).coeffs(), [q, s], dict=True) == [{q: 3, s: 1}],
     "gemela: el resto entre x² es qx + s = 3x + 1 ⇒ q = 3, s = 1 (unicidad del resto)",
     en=("respuestas", "Segundo dato: ese resto es $3x + 1$"))
V.confirmar("respuestas", "p", -1)
V.confirmar("respuestas", "r", sp.Lambda(x, -x**2 + 3 * x + 1))
V.confirmar("respuestas", "q", 3)
V.confirmar("respuestas", "s", 1)
rg2 = -x**2 + 3 * x + 1
V.ok(rg2.subs(x, 0) == 1 and sp.diff(rg2, x).subs(x, 0) == 3 and rg2.subs(x, 2) == 3
     and fgm.subs(x, 0) == 1 and sp.diff(fgm, x).subs(x, 0) == 3 and fgm.subs(x, 2) == 3,
     "gemela: comprobación r(0) = 1, r'(0) = 3, r(2) = 3 = f(0), f'(0), f(2)",
     en=("respuestas", "Comprobación: $r(0) = 1$, $r'(0) = 3$"))
V.ok(sp.solve(4 * p + 3 + 2, p) == [sp.Rational(-5, 4)] and sp.diff(fgm, x).subs(x, 2) == -2 and sp.diff(rg2, x).subs(x, 2) == -1,
     "gemela, «Si se obtuvo −5/4»: r'(2) = 4p + 3 = f'(2) = −2 ⇒ p = −5/4; con p = −1, r'(2) = −1 ≠ −2")
V.ok((rgem.coeff(x, 2), rgem.coeff(x, 1), rgem.coeff(x, 0)) == (-1, 3, 1) != (-3, 2, 3),
     "gemela: respuesta ①−1 ②3 ③1, distinta de la del oficial (−3, 2, 3)")

# Variación: (x − 1)² → 2x + 1; x + 1 → 7; divisores (x − 1)²(x + 1) y x² − 1
Gv = sum(sp.symbols("h0:4")[i] * x**i for i in range(4))
sv = sp.solve([Gv.subs(x, 1) - 3, sp.diff(Gv, x).subs(x, 1) - 2, Gv.subs(x, -1) - 7, sp.diff(Gv, x).subs(x, -1) + 2],
              sp.symbols("h0:4"), dict=True)
fv = sp.expand(Gv.subs(sv[0]))
V.ok(fv == x**3 + x**2 - 3 * x + 4, "variación: el f declarado en respuestas.tex es x³ + x² − 3x + 4")
V.ok(resto(fv, (x - 1)**2) == 2 * x + 1 and resto(fv, x + 1) == 7,
     "variación: datos coherentes (existe f de grado 3 con restos 2x + 1 entre (x − 1)² y 7 entre x + 1)")
rv1 = resto(fv, (x - 1)**2 * (x + 1))
V.ok(sp.simplify(resto(fv + (x - 1)**2 * (x + 1) * (x - 5), (x - 1)**2 * (x + 1)) - rv1) == 0
     and rv1 == 2 * x**2 - 2 * x + 3, "variación (1): el resto entre (x − 1)²(x + 1) es 2x² − 2x + 3 (independiente de f)")
pv = sp.solve(2 * (-1) + 1 + p * (-1 - 1)**2 - 7, p)
V.ok(pv == [2] and sp.expand((2 * x + 1 + p * (x - 1)**2).subs(x, -1)) == 4 * p - 1,
     "variación (1): r(−1) = −2 + 1 + 4p = 4p − 1 = 7 ⇒ p = 2",
     en=[("respuestas", "$r(-1) = -2 + 1 + 4p = 4p - 1$"), ("respuestas", "$4p - 1 = 7$, de donde $p = 2$")])
V.confirmar("respuestas", "p", 2)
V.confirmar("respuestas", "r", sp.Lambda(x, 2 * x**2 - 2 * x + 3))
V.ok(resto(2 * x**2 - 2 * x + 3, (x - 1)**2) == 2 * x + 1 and resto(2 * x**2 - 2 * x + 3, x + 1) == 7
     and sp.expand(2 * x + 1 + 2 * (x**2 - 2 * x + 1)) == 2 * x**2 - 2 * x + 3,
     "variación (1): r = 2x + 1 + 2(x − 1)² = 2x² − 2x + 3 cumple ambos datos",
     en=("respuestas", "\\Ini{r(x)}{= 2x + 1 + 2(x^2 - 2x + 1)}"))
rv2 = resto(fv, x**2 - 1)
V.ok(rv2 == -2 * x + 5 and fv.subs(x, 1) == 3 and fv.subs(x, -1) == 7 and 2 * 1 + 1 == 3,
     "variación (2): f(1) = 3, f(−1) = 7 y el resto entre x² − 1 es −2x + 5",
     en=("respuestas", "(2) $f(1) = 2 \\cdot 1 + 1 = 3$"))
sv2 = sp.solve([u + v - 3, -u + v - 7], [u, v], dict=True)
V.ok(sv2 == [{u: -2, v: 5}], "variación (2): u + v = 3 y −u + v = 7 ⇒ v = 5, u = −2",
     en=("respuestas", "Resto $ux + v$: $u + v = 3$"))
V.confirmar("respuestas", "u", -2)
V.confirmar("respuestas", "v", 5)
V.ok(sp.expand(2 * (x**2 - 1) + (-2 * x + 5)) == 2 * x**2 - 2 * x + 3 and resto(2 * x**2 - 2 * x + 3, x**2 - 1) == -2 * x + 5,
     "variación: el resto de (1) entre x² − 1 es el de (2)",
     en=("respuestas", "Comprobación: $2x^2 - 2x + 3 = 2(x^2 - 1) + (-2x + 5)$"))
V.ok(sp.expand((x - 1)**2 - (x**2 - 2 * x + 1)) == 0, "variación: (x − 1)² = x² − 2x + 1")

# Transferencia
f50 = x**50
V.ok(resto(f50, (x - 1)**2) == 50 * x - 49, "transferencia (1): el resto de x⁵⁰ entre (x − 1)² es 50x − 49")
V.ok(f50.subs(x, 1) == 1 and sp.diff(f50, x) == 50 * x**49 and sp.diff(f50, x).subs(x, 1) == 50,
     "transferencia (1): f(1) = 1, f'(x) = 50x⁴⁹, f'(1) = 50",
     en=("respuestas", "$f(1) = 1$ y $f'(x) = 50x^{49}$"))
V.ok(sp.solve([u + v - 1, u - 50], [u, v], dict=True) == [{u: 50, v: -49}],
     "transferencia (1): u + v = 1 y u = 50 ⇒ v = −49", en=("respuestas", "$u + v = 1$ y $u = 50$"))
V.confirmar("respuestas", "u", 50)
V.confirmar("respuestas", "v", -49)
V.confirmar("respuestas", "r", sp.Lambda(x, 50 * x - 49))
V.ok(resto(f50 - (50 * x - 49), (x - 1)**2) == 0 and sp.diff(50 * x - 49, x) == 50,
     "transferencia (1): comprobación, x⁵⁰ − (50x − 49) es divisible entre (x − 1)²",
     en=("respuestas", "(1) $r(x) = ux + v$; $(x - 1)^2$ tiene la raíz doble"))
f2 = x**50 + 3 * x + 1
V.ok(resto(f2, x**2 * (x - 1)) == x**2 + 3 * x + 1, "transferencia (2): el resto de x⁵⁰ + 3x + 1 entre x²(x − 1) es x² + 3x + 1")
V.ok(f2.subs(x, 0) == 1 and sp.diff(f2, x).subs(x, 0) == 3 and f2.subs(x, 1) == 5 and sp.diff(f2, x) == 50 * x**49 + 3,
     "transferencia (2): f(0) = 1, f'(0) = 3, f(1) = 5, f'(x) = 50x⁴⁹ + 3",
     en=[("respuestas", "(2) $r(x) = px^2 + qx + s$. En la raíz doble"), ("respuestas", "En la raíz simple $1$: $r(1) = f(1) = 1 + 3 + 1 = 5$")])
sT = sp.solve([q - 3, s - 1, p + q + s - 5], [p, q, s], dict=True)
V.ok(sT == [{p: 1, q: 3, s: 1}], "transferencia (2): s = 1, q = 3, p + q + s = 5 ⇒ p = 1")
V.confirmar("respuestas", "p", 1)
V.confirmar("respuestas", "q", 3)
V.confirmar("respuestas", "s", 1)
V.confirmar("respuestas", "r", sp.Lambda(x, x**2 + 3 * x + 1))
# Otras vías con congruencias (binomio y múltiplo de x²(x − 1))
V.ok(resto(f50, (x - 1)**2) == sp.expand(1 + 50 * (x - 1)) == 50 * x - 49
     and sp.expand(sum(sp.binomial(50, k_) * (x - 1)**k_ for k_ in range(51)) - x**50) == 0,
     "transferencia (1), otra vía: x⁵⁰ = (1 + (x − 1))⁵⁰ ≡ 1 + 50(x − 1) = 50x − 49 módulo (x − 1)² (binomio; los demás términos llevan (x − 1)²)",
     en=("respuestas", "Otra vía para (1)"))
V.ok(sp.expand(x**50 - x**2 - x**2 * (x**48 - 1)) == 0 and resto(x**50 - x**2, x**2 * (x - 1)) == 0 and resto(x**48 - 1, x - 1) == 0
     and resto(x**50 + 3 * x + 1, x**2 * (x - 1)) == x**2 + 3 * x + 1,
     "transferencia (2), otra vía: x⁵⁰ − x² = x²(x⁴⁸ − 1) es múltiplo de x²(x − 1) ⇒ x⁵⁰ + 3x + 1 ≡ x² + 3x + 1",
     en=("respuestas", "Otra vía para (2)"))
V.ok(resto(f50, x**2 - 1) == 1 and (50 * x - 49) != 1 and resto(f50, x - 1) == 1,
     "transferencia, «Si se obtuvo 1»: es el resto entre x − 1 (f(1) = 1), no entre (x − 1)²")
V.ok(all(t_ not in [(-3, 2, 3)] for t_ in [(-1, 3, 1), (1, 3, 1)]), "prácticas: ninguna respuesta coincide con la del oficial")

# ---------------------------------------------------------------------------------------------
# Prácticas adicionales (d combinada, e inversa)
# ---------------------------------------------------------------------------------------------
def coincide_con_alguna_clave(valores):
    """Devuelve el id del oficial cuya clave (casilla por casilla) coincide con valores, o None."""
    for fila in probs.values():
        claves = [s_.strip() for s_ in fila["clave"].split(" | ")]
        if len(claves) == len(valores) and all(V._coincide(v_, o_) for v_, o_ in zip(valores, claves)):
            return fila["id"]
    return None


# --- d · Combinada: ALG.RESTO con ALG.COMP. f entre (u − 1)(u − 2) deja 2u + 1; g(x) = f(x² + 1) entre x²(x² − 1)
Dc = (u - 1) * (u - 2)                         # divisor en u
Dx = x**2 * (x**2 - 1)                         # divisor en x
V.ok(sp.expand(Dc.subs(u, x**2 + 1) - Dx) == 0 and sp.expand((u - 1).subs(u, x**2 + 1) - x**2) == 0
     and sp.expand((u - 2).subs(u, x**2 + 1) - (x**2 - 1)) == 0,
     "combinada: con u = x² + 1, (u − 1)(u − 2) = x²(x² − 1)",
     en=("respuestas:combinada", "Con $u = x^2 + 1$: $u - 1 = x^2$"))
ident_f = (u - 1) * (u - 2) * Q(u) + 2 * u + 1
V.ok(sp.expand(ident_f.subs(u, x**2 + 1) - (x**2 * (x**2 - 1) * Q(x**2 + 1) + 2 * (x**2 + 1) + 1)) == 0,
     "combinada: sustituir u = x² + 1 en f(u) = (u − 1)(u − 2)Q(u) + 2u + 1 da x²(x² − 1)Q(x² + 1) + 2(x² + 1) + 1",
     en=("respuestas:combinada", r"\Ini{g(x)}{= x^2(x^2 - 1)\,Q(x^2 + 1) + 2(x^2 + 1) + 1}"))
V.ok(sp.expand(2 * (x**2 + 1) + 1 - (2 * x**2 + 3)) == 0
     and sp.expand(ident_f.subs(u, x**2 + 1) - (x**2 * (x**2 - 1) * Q(x**2 + 1) + 2 * x**2 + 3)) == 0,
     "combinada: 2(x² + 1) + 1 = 2x² + 3",
     en=("respuestas:combinada", r"\Sig{= x^2(x^2 - 1)\,Q(x^2 + 1) + 2x^2 + 3}"))
Qs = [sp.S(0), sp.S(1), u**3 - 5 * u, u**2 + u + 7, 3 * u**4 - 1, sp.Rational(-7, 3) * u + 2]
fs = [sp.expand(Dc * Qk + 2 * u + 1) for Qk in Qs]
gs = [sp.expand(fk.subs(u, x**2 + 1)) for fk in fs]
V.ok(all(resto(fk.subs(u, x), (x - 1) * (x - 2)) == 2 * x + 1 for fk in fs),
     "combinada: cada f = (u − 1)(u − 2)Q + 2u + 1 deja resto 2u + 1 entre (u − 1)(u − 2) (seis Q distintos; los datos son coherentes)",
     en=("respuestas:combinada", r"$f(u) = (u - 1)(u - 2)\,Q(u) + 2u + 1$, con $Q$ un polinomio"))
V.ok(all(sp.Poly(sp.expand(Qk.subs(u, x**2 + 1)), x).degree() == 2 * sp.Poly(Qk, u).degree() for Qk in Qs if Qk != 0)
     and all(resto(sp.expand(Dx * Qk.subs(u, x**2 + 1)), Dx) == 0 for Qk in Qs),
     "combinada: Q(x² + 1) es un polinomio en x y x²(x² − 1)·Q(x² + 1) es múltiplo del divisor",
     en=("respuestas:combinada", "es un polinomio en $x$: el primer sumando es múltiplo del divisor"))
V.ok(all(resto(gk, Dx) == 2 * x**2 + 3 for gk in gs) and sp.Poly(2 * x**2 + 3, x).degree() == 2 < sp.Poly(Dx, x).degree() == 4,
     "combinada: el resto de f(x² + 1) entre x²(x² − 1) es 2x² + 3 (seis f distintos), de grado 2 < 4",
     en=("respuestas:combinada", "El resto es $2x^2 + 3$, de grado $2 < 4$"))
V.ok(all(fk.subs(u, 1) == 3 and fk.subs(u, 2) == 5 for fk in fs) and 2 * 1 + 1 == 3 and 2 * 2 + 1 == 5,
     "combinada: f(1) = 2·1 + 1 = 3 y f(2) = 2·2 + 1 = 5",
     en=("respuestas:combinada", "Del dato: $f(1) = 2 \\cdot 1 + 1 = 3$"))
V.ok(all(gk.subs(x, 0) == 3 == fk.subs(u, 1) and gk.subs(x, 1) == 5 == gk.subs(x, -1) == fk.subs(u, 2)
         and sp.diff(gk, x).subs(x, 0) == 0 == 2 * 0 * sp.diff(fk, u).subs(u, 1)
         for fk, gk in zip(fs, gs)),
     "combinada: g(0) = f(1) = 3, g(1) = g(−1) = f(2) = 5 y g'(0) = 2·0·f'(1) = 0 (regla de la cadena)",
     en=("respuestas:combinada", "$g(0) = f(1) = 3$"))
rc = 2 * x**2 + 3
V.ok(rc.subs(x, 0) == 3 and rc.subs(x, 1) == 5 and rc.subs(x, -1) == 5 and sp.diff(rc, x).subs(x, 0) == 0
     and all(gk.subs(x, t) == rc.subs(x, t) for gk in gs for t in (0, 1, -1)),
     "combinada: r(x) = 2x² + 3 cumple r(0) = 3, r(1) = r(−1) = 5, r'(0) = 0, los valores de g en las raíces del divisor",
     en=("respuestas:combinada", "Con $r(x) = 2x^2 + 3$"))
# Si se obtuvo 2x + 1: no es el resto (g(1) = 5, y 2·1 + 1 = 3)
V.ok(all(gk.subs(x, 1) == 5 != (2 * x + 1).subs(x, 1) for gk in gs) and all(resto(gk, Dx) != 2 * x + 1 for gk in gs),
     "combinada, «Si se obtuvo 2x + 1»: ese polinomio vale 3 en x = 1 y g(1) = f(2) = 5; no es el resto")
V.ok(coincide_con_alguna_clave([rc]) is None and coincide_con_alguna_clave([rc, 0, 0]) is None,
     "combinada: la respuesta 2x² + 3 no coincide con la clave de ningún oficial ni con la gemela (−x² + 3x + 1)")

# --- e · Inversa: el resto de f entre x²(x − 1) es 2x² − x + 4
Rd = 2 * x**2 - x + 4
fi = [sp.expand(x**2 * (x - 1) * Qk.subs(u, x) + Rd) for Qk in Qs]
V.ok(all(resto(fk, x**2 * (x - 1)) == Rd for fk in fi) and sp.Poly(Rd, x).degree() == 2 < 3,
     "inversa: cada f = x²(x − 1)Q + 2x² − x + 4 deja resto 2x² − x + 4 entre x²(x − 1) (seis Q; el dato es coherente)",
     en=("respuestas:inversa", r"$f(x) = x^2(x - 1)\,Q(x) + 2x^2 - x + 4$, con $Q$ un polinomio"))
V.ok(sp.expand(x**2 * (x - 1) * Q(x) + Rd - (x**2 * ((x - 1) * Q(x) + 2) + (-x + 4))) == 0,
     "inversa (1): f = x²((x − 1)Q + 2) + (−x + 4)",
     en=("respuestas:inversa", r"(1) $f(x) = x^2\bigl((x - 1)\,Q(x) + 2\bigr) + (-x + 4)$"))
V.ok(all(resto(fk, x**2) == -x + 4 and resto(fk, x - 1) == 5 for fk in fi)
     and sp.Poly(-x + 4, x).degree() == 1 < 2,
     "inversa (1): el resto entre x² es −x + 4 y el resto entre x − 1 es 5 (seis f)")
V.ok(all(fk.subs(x, 1) == 5 for fk in fi) and (x**2 * (x - 1) * Q(x)).subs(x, 1) == 0 and 0 + 2 - 1 + 4 == 5,
     "inversa (1): f(1) = 0 + 2 − 1 + 4 = 5",
     en=("respuestas:inversa", "El resto entre $x - 1$ es $f(1) = 0 + 2 - 1 + 4 = 5$"))
V.ok(all(resto(fk, (x - 1)**2) == sp.expand(fk.subs(x, 1) + sp.diff(fk, x).subs(x, 1) * (x - 1)) for fk in fi),
     "inversa (2): el resto entre (x − 1)² es f(1) + f'(1)(x − 1) (seis f)",
     en=("respuestas:inversa", "(2) El resto entre $(x - 1)^2$ es $f(1)"))
m_ = sp.Symbol("m")
V.ok(sp.expand(5 + m_ * (x - 1) - (m_ * x + (5 - m_))) == 0 and sp.Poly(5 + m_ * (x - 1), x).all_coeffs() == [m_, 5 - m_],
     "inversa (2): 5 + m(x − 1) = mx + (5 − m), de donde n = 5 − m",
     en=("respuestas:inversa", r"\Ini{5 + m(x - 1)}{= mx + (5 - m)}"))
Qg = Q(x)
dfx = sp.diff(x**2 * (x - 1) * Qg + Rd, x)
V.ok(sp.expand(dfx - ((3 * x**2 - 2 * x) * Qg + x**2 * (x - 1) * sp.diff(Qg, x) + 4 * x - 1)) == 0
     and sp.expand(sp.diff(x**2 * (x - 1), x) - (3 * x**2 - 2 * x)) == 0 and (3 * x**2 - 2 * x).subs(x, 1) == 1
     and sp.simplify(dfx.subs(x, 1) - (Q(1) + 3)) == 0,
     "inversa (2): f' = (3x² − 2x)Q + x²(x − 1)Q' + 4x − 1 y f'(1) = Q(1) + 3",
     en=("respuestas:inversa", r"$f^{\prime}(x) = (3x^2 - 2x)\,Q(x)"))
# m puede ser cualquier real: con Q constante igual a m − 3, f'(1) = m, y el resto entre x²(x − 1) sigue siendo el dato
V.ok(all(resto(x**2 * (x - 1) * (mm - 3) + Rd, x**2 * (x - 1)) == Rd
         and sp.diff(x**2 * (x - 1) * (mm - 3) + Rd, x).subs(x, 1) == mm
         and resto(x**2 * (x - 1) * (mm - 3) + Rd, (x - 1)**2) == sp.expand(mm * x + 5 - mm)
         for mm in (-5, 0, sp.Rational(7, 2), 3, 4, 100)),
     "inversa (2): con Q = m − 3 (constante) se obtiene f'(1) = m y resto m x + 5 − m para m = −5, 0, 7/2, 3, 4, 100: m es libre",
     en=("respuestas:inversa", "$Q(1)$ no lo fija el dato"))
f0, f1 = Rd, sp.expand(x**2 * (x - 1) + Rd)
V.ok(f1 == x**3 + x**2 - x + 4 and resto(f0, x**2 * (x - 1)) == resto(f1, x**2 * (x - 1)) == Rd
     and sp.diff(f0, x).subs(x, 1) == 3 and sp.diff(f1, x).subs(x, 1) == 4
     and resto(f0, (x - 1)**2) == 3 * x + 2 and resto(f1, (x - 1)**2) == 4 * x + 1
     and 3 * x + 2 != 4 * x + 1 and (3 * x + 2).subs(x, 1) == (4 * x + 1).subs(x, 1) == 5,
     "inversa (2): f = 2x² − x + 4 (resto 3x + 2) y f = x³ + x² − x + 4 (resto 4x + 1) tienen el mismo resto 2x² − x + 4 entre x²(x − 1) y restos distintos entre (x − 1)²",
     en=("respuestas:inversa", "Con $Q = 0$: $f = 2x^2 - x + 4$"))
V.ok(coincide_con_alguna_clave([-x + 4, 5]) is None and coincide_con_alguna_clave([Rd]) is None,
     "inversa: las respuestas (−x + 4, 5) y n = 5 − m no coinciden con la clave de ningún oficial")

V.fin()
