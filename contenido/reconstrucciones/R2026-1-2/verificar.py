"""Verificación de R16 · MEXT 2026 · Sección 1 · Pregunta 2 (R2026-1-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con a y b obtenidos de las dos condiciones g(α) = g(β) = 0 y la tercera raíz del cociente de
     g entre f, no copiados de la solución;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no resuelve sola (teorema del factor, cocientes, «±», congruencias);
  3. la Discusión (generalización con sus hipótesis y contraejemplos, método directo con las relaciones entre
     raíces y coeficientes, método general con el resto módulo f), la Trampa, «Lo que te llevas» en el caso
     general con un contraejemplo por hipótesis y las citas a otros problemas, contra su clave oficial;
  4. la práctica gemela, con f y g leídos del enunciado impreso en practica.tex (expresiones regulares): misma
     estructura (f mónico con dos raíces irracionales distintas, g mónico de grado 3, tercera raíz entera que no
     es raíz de f), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor impresos en
     respuestas.tex.

Uso:  python contenido/reconstrucciones/R2026-1-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, a, b, r, p, q, s, t, u = V.simbolos("x a b r p q s t u")
cs = sp.symbols("c0:8")                 # coeficientes genéricos de un polinomio
OFICIALES = {ro["id"]: ro for ro in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def raices_de(poli):
    """Raíces de un polinomio en x con su multiplicidad: {raíz: multiplicidad}."""
    return sp.roots(sp.Poly(sp.expand(poli), x))


def parametros_por_raices(F, G):
    """Valores de (a, b) con los que las dos raíces de F anulan a G: soluciones del sistema G(α) = G(β) = 0."""
    rs = list(raices_de(F))
    return sp.solve([sp.expand(G.subs(x, rr)) for rr in rs], [a, b], dict=True)


def tercera_raiz(F, G):
    """Cociente y resto de G entre F, y la raíz del cociente (lineal)."""
    cociente, resto = sp.div(sp.Poly(G, x), sp.Poly(F, x))
    return cociente.as_expr(), resto.as_expr(), sp.solve(cociente.as_expr(), x)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
f = x**2 + 2 * x - 5
g = x**3 + a * x**2 + b * x - 10
Df = sp.discriminant(f, x)
V.ok(Df == 24 and not sp.sqrt(Df).is_rational,
     "discriminante de f: 2² − 4·(−5) = 24 > 0, que no es un cuadrado: dos raíces reales, distintas e irracionales",
     en=("solucion", "Discriminante de $f$: $2^2 - 4 \\cdot 1 \\cdot (-5) = 24 > 0$"))
rf = raices_de(f)
alfa, beta = -1 + sp.sqrt(6), -1 - sp.sqrt(6)
V.ok(rf == {alfa: 1, beta: 1} and all(rr.is_irrational for rr in rf),
     "las raíces de f son −1 ± √6, simples e irracionales",
     en=("solucion", "las raíces de $f$, con $\\alpha - \\beta = 2\\sqrt{6} \\neq 0$"))
V.confirmar("solucion", "alpha", sp.Max(*rf))
V.confirmar("solucion", "beta", sp.Min(*rf))
sol_ab = parametros_por_raices(f, g)
V.ok(len(sol_ab) == 1, "las dos condiciones g(α) = 0 y g(β) = 0 fijan un único par (a, b)")
av, bv = sol_ab[0][a], sol_ab[0][b]
gv = g.subs({a: av, b: bv})
# Teorema del factor, dos veces, sobre el g que resulta
h, resto_h = sp.div(sp.Poly(gv, x), sp.Poly(x - alfa, x))
V.ok(resto_h.is_zero and h.degree() == 2 and sp.simplify(gv.subs(x, alfa)) == 0,
     "g(α) = 0 y el resto de g entre x − α es 0: g = (x − α)·h con h de grado 2",
     en=("solucion", "$g(x) = (x - \\alpha)\\,h(x)$, con $h$ de grado $2$"))
hb = sp.simplify(h.as_expr().subs(x, beta))
k, resto_k = sp.div(h, sp.Poly(x - beta, x))
V.ok(sp.simplify((beta - alfa) * hb - gv.subs(x, beta)) == 0 and hb == 0 and beta - alfa != 0 and resto_k.is_zero,
     "g(β) = (β − α)·h(β) = 0 con β − α = −2√6 ≠ 0: h(β) = 0 y h = (x − β)·k",
     en=("solucion", "de donde $h(\\beta) = 0$ y $h(x) = (x - \\beta)\\,k(x)$"))
kx = sp.expand(k.as_expr())
V.ok(sp.expand((x - alfa) * (x - beta) - f) == 0 and sp.expand(gv - f * kx) == 0,
     "(x − α)(x − β) = f, pues f es mónico, y g = f·k",
     en=("solucion", "$g(x) = (x - \\alpha)(x - \\beta)\\,k(x) = f(x)\\,k(x)$"))
cq, rq, raiz_c = tercera_raiz(f, gv)
rv = raiz_c[0]
V.ok(sp.degree(kx, x) == 1 and sp.Poly(kx, x).LC() == 1 and sp.expand(kx - (x - rv)) == 0 and rq == 0
     and sp.expand(cq - kx) == 0,
     "k tiene grado 1 y coeficiente principal 1: k(x) = x − r, g(x) = f(x)(x − r)",
     en=("solucion", "y coeficiente principal $1$: $k(x) = x - r$"))
V.confirmar("solucion", "r", rv)
V.confirmar("solucion", "a", av)
V.confirmar("solucion", "b", bv)
# r por los términos independientes, sin pasar por (a, b)
r_ind = sp.solve(sp.Eq(f.subs(x, 0) * (-r), g.subs(x, 0)), r)
V.ok(r_ind == [rv] and f.subs(x, 0) == -5 and g.subs(x, 0) == -10,
     "términos independientes: (−5)(−r) = 5r = −10 da r = −2, el mismo que la raíz del cociente",
     en=("solucion", "El término independiente de $f(x)(x - r)$ es"))
prod = sp.Poly(sp.expand(f * (x - rv)), x)
V.ok(prod.coeff_monomial(x**2) == av and prod.coeff_monomial(x) == bv and prod.coeff_monomial(1) == -10
     and prod.LC() == 1,
     "f(x)(x + 2) = x³ + 4x² − x − 10: sus coeficientes de x² y de x son a y b",
     en=("solucion", "Coeficientes de $x^2$ y de $x$: $a = 4$ y $b = -1$"))
sumandos_f = [rv**2, 2 * rv, f.subs(x, 0)]
V.ok(sumandos_f == [4, -4, -5] and sum(sumandos_f) == f.subs(x, rv) != 0
     and raices_de(gv) == {alfa: 1, beta: 1, rv: 1},
     "f(−2) = 4 − 4 − 5 = −5 ≠ 0: las tres raíces de g, −1 ± √6 y −2, son distintas",
     en=("solucion", "$f(-2) = 4 - 4 - 5 = -5 \\neq 0$"))
V.clave([av, bv, rv])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
P = x**2 + p * x + q
Q = x**3 + s * x**2 + t * x + u
ident = sp.Poly(sp.expand(Q - P * (x - r)), x).coeffs()
gen = sp.solve(ident, [s, t, u], dict=True)
V.ok(gen == [{s: p - r, t: q - p * r, u: -q * r}] and sp.solve(sp.Eq(u, -q * r), r) == [-u / q],
     "generalización: (x² + px + q)(x − r) = x³ + sx² + tx + u da s = p − r, t = q − pr, u = −qr y, con q ≠ 0, "
     "r = −u/q", en=[("solucion", "$s = p - r$, $t = q - pr$ y $u = -qr$"),
                     ("solucion", "\\M{(x^2 + px + q)(x - r)}")])
cf = sp.Poly(f, x).all_coeffs()
pv, qv, dv = cf[1], cf[2], sp.Poly(g, x).coeff_monomial(1)
sust = {p: pv, q: qv}
rg = (-u / q).subs({u: dv, q: qv})
V.ok((pv, qv, dv) == (2, -5, -10) and rg == rv and gen[0][s].subs(sust).subs(r, rg) == av
     and gen[0][t].subs(sust).subs(r, rg) == bv,
     "generalización, aquí: p = 2, q = −5, u = −10 dan r = −2, a = s = 4 y b = t = −1, la respuesta del problema",
     en=("solucion", "Aquí $P = f$ y $Q = g$: $p = 2$, $q = -5$ y $u = -10$"))
# Hipótesis p² ≠ 4q: con raíz doble, anular Q no basta (B2018-1-3 usa las dos condiciones)
Fdoble = x**2 - 2 * x + 1
Gcon1 = sp.expand((x - 1) * (x - 2) * (x - 3))
V.ok(sp.discriminant(Fdoble, x) == 0 and Fdoble == sp.expand((x - 1)**2) and Gcon1.subs(x, 1) == 0
     and sp.rem(Gcon1, Fdoble, x) != 0 and sp.diff(Gcon1, x).subs(x, 1) != 0,
     "hipótesis p² ≠ 4q: (x − 1)² no divide a (x − 1)(x − 2)(x − 3), que se anula en 1 pero cuya derivada en 1 "
     "vale 2 ≠ 0")
# Hipótesis q ≠ 0: el término independiente no fija r
Fq0 = x**2 + 2 * x
Gq0 = sp.expand(Fq0 * (x - r))
V.ok(sp.rem(sp.Poly(sp.expand(x * (x + 2) * (x - r)), x), sp.Poly(Fq0, x)).is_zero
     and Gq0.subs(x, 0) == 0 and sp.solve(sp.Eq(sp.Poly(Gq0, x).coeff_monomial(x**2), s), r) == [2 - s],
     "hipótesis q ≠ 0: x² + 2x divide a x(x + 2)(x − r) para r simbólico, con u = 0; r sale de s = p − r = 2 − r")

# 2.2 Método directo: relaciones entre raíces y coeficientes
x1, x2, x3 = sp.symbols("x1 x2 x3")
cub = sp.Poly(sp.expand((x - x1) * (x - x2) * (x - x3)), x).all_coeffs()
cuad = sp.Poly(sp.expand((x - x1) * (x - x2)), x).all_coeffs()
V.ok([sp.expand(c_) for c_ in cub] == [1, sp.expand(-(x1 + x2 + x3)), sp.expand(x1 * x2 + x1 * x3 + x2 * x3),
                                       sp.expand(-x1 * x2 * x3)]
     and [sp.expand(c_) for c_ in cuad] == [1, sp.expand(-(x1 + x2)), sp.expand(x1 * x2)],
     "regla 2 y método directo, en general: (x − x₁)(x − x₂)(x − x₃) = x³ − (x₁ + x₂ + x₃)x² + (x₁x₂ + x₁x₃ + x₂x₃)x "
     "− x₁x₂x₃ (suma −s, productos dos a dos t, producto −u); en la cuadrática, el producto x₁x₂ sin cambio de signo")
V.ok(sp.expand(alfa * beta) == qv and sp.expand(alfa + beta) == -pv,
     "método directo: αβ = −5 y α + β = −2, de las raíces calculadas",
     en=("solucion", "\\alpha\\beta = -5,\\quad \\alpha + \\beta = -2"))
V.ok(sp.expand(alfa * beta * rv) == -dv == 10 and sp.Rational(-dv, qv) == rv,
     "método directo: αβr = −(−10) = 10 y r = 10/(−5) = −2",
     en=("solucion", "\\alpha\\beta r = -(-10) = 10"))
V.ok(sp.expand(-(alfa + beta + rv)) == av and sp.expand(alfa * beta + rv * (alfa + beta)) == bv,
     "método directo: a = −(α + β + r) = 4 y b = αβ + r(α + β) = −1, iguales a los de la Solución",
     en=[("solucion", "a = -(\\alpha + \\beta + r) = -(-2 - 2) = 4"),
         ("solucion", "b = \\alpha\\beta + r(\\alpha + \\beta) = -5 + (-2)(-2) = -1")])

# 2.3 Método general: resto de g entre f
V.ok(sp.rem(x**3, f, x) == 9 * x - 10 and sp.rem(x**2, f, x) == -2 * x + 5
     and sp.expand(-2 * (-2 * x + 5) + 5 * x) == 9 * x - 10,
     "método general: x² ≡ −2x + 5 y x³ ≡ −2x² + 5x ≡ 9x − 10 (mód f)",
     en=("solucion", "x^3 = x \\cdot x^2 \\equiv -2x^2 + 5x"))
resto_g = sp.expand(sp.rem(sp.Poly(g, x), sp.Poly(f, x)).as_expr())
V.ok(sp.expand(resto_g - ((b - 2 * a + 9) * x + 5 * a - 20)) == 0
     and sp.expand((9 * x - 10) + a * (-2 * x + 5) + b * x - 10 - resto_g) == 0,
     "método general: el resto de g entre f es (b − 2a + 9)x + 5a − 20",
     en=("solucion", "g(x) \\equiv (9x - 10) + a(-2x + 5) + bx - 10"))
sol_gen = sp.solve(sp.Poly(resto_g, x).coeffs(), [a, b], dict=True)
V.ok(sol_gen == [{a: av, b: bv}],
     "método general: resto nulo ⇔ 5a − 20 = 0 y b − 2a + 9 = 0 ⇔ a = 4, b = −1 (los mismos de g(α) = g(β) = 0)",
     en=("solucion", "$5a - 20 = 0$ y $b - 2a + 9 = 0$"))
coc_g = sp.div(sp.Poly(g, x), sp.Poly(f, x))[0].as_expr()
V.ok(sp.expand(coc_g - (x + a - 2)) == 0 and sp.solve(coc_g.subs(a, av), x) == [rv],
     "método general: el cociente de g entre f es x + a − 2, que con a = 4 es x + 2: r = −2",
     en=("solucion", "El cociente es $x + a - 2 = x + 2$"))
e10 = OFICIALES["B2010-2"]
sol10 = (Path(__file__).resolve().parents[2] / "oficiales" / "B2010-2" / "solucion.tex").read_text(encoding="utf-8")
V.ok("x^2 + 2x - 2 = 0" in e10["enunciado"] and "$x^2 = 2 - 2x$" in sol10 and e10["clave"].replace(" ", "") == "-4|-1"
     and sp.rem(x**2, x**2 + 2 * x - 2, x) == 2 - 2 * x,
     "cita B2010-2: parte de x² + 2x − 2 = 0 y su solución sustituye x² = 2 − 2x (clave oficial −4 | −1)")

# 2.4 Cita de B2018-1-3 (hipótesis p² ≠ 4q de la Generalización)
e18 = OFICIALES["B2018-1-3"]
A18, B18 = (sp.Integer(w_) for w_ in e18["clave"].split("|"))
P18 = x**4 + A18 * x**3 + A18 * x**2 + B18 * x - 6
V.ok("(x - 1)^{2}" in e18["enunciado"] and "x^{4} + ax^{3} + ax^{2} + bx - 6" in e18["enunciado"]
     and (A18, B18) == (-3, 11) and P18.subs(x, 1) == 0 and sp.diff(P18, x).subs(x, 1) == 0
     and sp.rem(P18, (x - 1)**2, x) == 0,
     "cita B2018-1-3: (x − 1)² divide a P = x⁴ + ax³ + ax² + bx − 6; con su clave oficial (−3, 11) se cumplen "
     "P(1) = 0 y P'(1) = 0")

# =============================================================================================
# 3. Trampa
# =============================================================================================
r_mal = sp.solve(sp.Eq(qv * r, dv), r)[0]
a_mal = sp.expand(-(alfa + beta + r_mal))
b_mal = sp.expand(alfa * beta + r_mal * (alfa + beta))
g_mal = g.subs({a: a_mal, b: b_mal})
V.ok(r_mal == 2 and a_mal == 0 and b_mal == -9 and sp.rem(g_mal, f, x) != 0,
     "Trampa: con αβr = −10 sale r = 2, a = 0 y b = −9, y f no divide a x³ − 9x − 10")
prod_g = sp.expand(sp.prod(list(raices_de(gv).keys())))
V.ok(prod_g == -gv.subs(x, 0) and prod_g != gv.subs(x, 0),
     "Trampa: el producto de las tres raíces calculadas de g es 10, el opuesto de su término independiente −10, "
     "y no −10")
indep = sp.expand(f * (x - r)).subs(x, 0)
sumandos = [rv**3, av * rv**2, bv * rv, g.subs(x, 0)]
V.ok(indep == 5 * r and indep.subs(r, r_mal) == 10 != dv and sumandos == [-8, 16, 2, -10] and sum(sumandos) == 0,
     "Trampa, comprobación: el término independiente de f(x)(x − r) es 5r (con r = 2 valdría 10, no −10) y "
     "g(−2) = −8 + 16 + 2 − 10 = 0 con a = 4, b = −1")

# =============================================================================================
# 4. Lo que te llevas, en el caso general
# =============================================================================================
w1, w2 = sp.symbols("w1 w2")
# Regla 1, todos los grados: teorema del factor para cada potencia x^m, con m entero positivo simbólico
m, i_ = sp.Symbol("m", integer=True, positive=True), sp.Symbol("i", integer=True)
geom = sp.summation(x**i_ * w1**(m - 1 - i_), (i_, 0, m - 1))
V.ok(sp.simplify((x - w1) * geom - (x**m - w1**m)) == 0,
     "regla 1, todos los grados: x^m − w^m = (x − w)(x^(m−1) + … + w^(m−1)) para todo m ≥ 1; por linealidad, "
     "todo polinomio cumple G(x) − G(w) = (x − w)·H(x) (teorema del factor), que es lo que la Solución aplica dos veces")
ok_lagrange = True
for n in range(2, 8):
    Gn = sum(cs[i] * x**i for i in range(n + 1))
    R = sp.rem(sp.Poly(Gn, x), sp.Poly(sp.expand((x - w1) * (x - w2)), x)).as_expr()
    lag = (Gn.subs(x, w1) * (x - w2) - Gn.subs(x, w2) * (x - w1)) / (w1 - w2)
    ok_lagrange &= sp.simplify(R - lag) == 0
V.ok(ok_lagrange,
     "regla 1 y equivalencia de «La matemática detrás», comprobadas con un polinomio genérico (no mónico) de grado "
     "2 a 7: el resto entre (x − w₁)(x − w₂), w₁ ≠ w₂, es [G(w₁)(x − w₂) − G(w₂)(x − w₁)]/(w₁ − w₂), nulo si y "
     "solo si G(w₁) = G(w₂) = 0")
c = sp.Symbol("c")
ok_doble = True
for n in range(2, 8):
    Gn = sum(cs[i] * x**i for i in range(n + 1))
    R = sp.rem(sp.Poly(Gn, x), sp.Poly(sp.expand((x - c)**2), x)).as_expr()
    ok_doble &= sp.expand(R - (Gn.subs(x, c) + sp.diff(Gn, x).subs(x, c) * (x - c))) == 0
V.ok(ok_doble,
     "regla 1, raíz doble (polinomio genérico de grado 2 a 7): el resto entre (x − c)² es G(c) + G'(c)(x − c); "
     "es nulo si y solo si G(c) = 0 y G'(c) = 0, de modo que G(c) = 0 no basta")
# Regla 3, primera frase: división simbólica de la cúbica mónica genérica entre P
cocQ, restoQ = sp.div(sp.Poly(Q, x), sp.Poly(P, x))
cond = sp.solve(sp.Poly(restoQ.as_expr(), x).coeffs(), [t, u], dict=True)
raiz_coc = sp.solve(cocQ.as_expr(), x)
V.ok(cocQ.LC() == 1 and cocQ.degree() == 1 and len(cond) == 1 and len(raiz_coc) == 1
     and sp.simplify(raiz_coc[0] - (-u / q).subs(u, cond[0][u])) == 0,
     "regla 3: si P = x² + px + q (q ≠ 0) divide a x³ + sx² + tx + u, el cociente es mónico de grado 1 y su raíz, "
     "la tercera raíz de Q, es −u/q")
# Regla 3, segunda frase, en general: un racional que anula a P obliga a que la otra raíz sea racional
V.ok(sp.expand((x - r) * (x + p + r) + P.subs(x, r) - P) == 0,
     "regla 3, en general: P(x) = (x − r)(x + p + r) + P(r); si P(r) = 0, la otra raíz es −p − r, racional si p y r "
     "lo son: con p, q, u racionales, r = −u/q es racional y no puede ser raíz de un P de raíces irracionales")
# Contraejemplo de la hipótesis «raíces irracionales»
Frac = x**2 - 3 * x + 2
u_frac = sp.Integer(-2)
r_frac = -u_frac / Frac.subs(x, 0)
G_frac = sp.expand(Frac * (x - r_frac))
V.ok(r_frac == 1 and set(raices_de(Frac)) == {1, 2} and sp.expand(G_frac - (x - 1)**2 * (x - 2)) == 0,
     "hipótesis «raíces irracionales»: x² − 3x + 2 (raíces 1 y 2) y u = −2 dan r = 1, raíz de x² − 3x + 2, y la "
     "cúbica (x − 1)²(x − 2)")
# Contraejemplo de la hipótesis «p, q y u racionales»
Firr = sp.expand((x - sp.sqrt(2)) * (x - sp.sqrt(3)))
p_irr, q_irr = sp.Poly(Firr, x).all_coeffs()[1:]
u_irr = sp.expand(-q_irr * sp.sqrt(2))
r_irr = sp.radsimp(-u_irr / q_irr)
V.ok(all(sp.sqrt(n_).is_irrational for n_ in (2, 3)) and p_irr == -(sp.sqrt(2) + sp.sqrt(3))
     and q_irr == sp.sqrt(6) and u_irr == -2 * sp.sqrt(3) and r_irr == sp.sqrt(2)
     and sp.expand(Firr.subs(x, r_irr)) == 0,
     "hipótesis «p, q y u racionales» necesaria: (x − √2)(x − √3) tiene raíces irracionales, pero con q = √6 y "
     "u = −2√3 irracionales sale r = −u/q = √2, que es raíz de P")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")


def coef(signo, cifras):
    """Coeficiente entero con signo de «± cifras» (cifras vacías = 1, como en «− x»)."""
    return sp.Integer(int(cifras or 1)) * (-1 if signo == "-" else 1)


# Forma esperada del enunciado impreso: f(x) = x² ± px ± q, g(x) = x³ + ax² + bx ± d, «share two roots» y tres casillas
m_f2 = re.search(r"\$f\(x\) = x\^\{2\} ([+-]) (\d*)x ([+-]) (\d+)\$", PRACTICA)
m_g2 = re.search(r"\$g\(x\) = x\^\{3\} \+ ax\^\{2\} \+ bx ([+-]) (\d+)\$ share two roots", PRACTICA)
casillas_g = sorted(re.findall(r"\\casilla\{(\d+)\}", PRACTICA))
V.ok(m_f2 is not None and m_g2 is not None and casillas_g == ["1", "2", "3"],
     "gemela: el enunciado impreso tiene la forma f(x) = x² ± px ± q, g(x) = x³ + ax² + bx ± d, «share two roots» y "
     "las casillas 1, 2 y 3")
if m_f2 is None or m_g2 is None:        # sin la forma esperada no hay números que leer: se informa y se termina
    V.fin()
    sys.exit(1)
p2, q2 = coef(m_f2.group(1), m_f2.group(2)), coef(m_f2.group(3), m_f2.group(4))
d2 = coef(m_g2.group(1), m_g2.group(2))
f2 = x**2 + p2 * x + q2                 # datos leídos de practica.tex
g2 = x**3 + a * x**2 + b * x + d2
D2 = sp.discriminant(f2, x)
rf2 = raices_de(f2)
V.ok(D2 == 12 and rf2 == {1 + sp.sqrt(3): 1, 1 - sp.sqrt(3): 1} and all(rr.is_irrational for rr in rf2),
     "gemela: discriminante 12 > 0 y raíces 1 ± √3, distintas e irracionales (como en el problema)",
     en=("respuestas", "raíces $1 \\pm \\sqrt{3}$, distintas"))
sol2 = parametros_por_raices(f2, g2)
V.ok(len(sol2) == 1, "gemela: g(α) = g(β) = 0 fija un único par (a, b)")
a2, b2 = sol2[0][a], sol2[0][b]
g2v = g2.subs({a: a2, b: b2})
c2, rq2, raiz2 = tercera_raiz(f2, g2v)
r2 = raiz2[0]
V.ok(rq2 == 0 and sp.Poly(c2, x).LC() == 1 and sp.expand(g2v - f2 * (x - r2)) == 0,
     "gemela: f divide a g y g(x) = f(x)(x − r)",
     en=("respuestas", "Las dos raíces de $f$ anulan a $g$"))
V.confirmar("respuestas", "r", r2)
V.confirmar("respuestas", "a", a2)
V.confirmar("respuestas", "b", b2)
V.ok(sp.solve(sp.Eq(f2.subs(x, 0) * (-r), g2.subs(x, 0)), r) == [r2],
     "gemela: términos independientes, 2r = 6, r = 3", en=("respuestas", "Términos independientes:"))
V.ok(r2.is_integer and f2.subs(x, r2) == 1 and raices_de(g2v) == {1 + sp.sqrt(3): 1, 1 - sp.sqrt(3): 1, r2: 1}
     and all(isinstance(w_, sp.Integer) for w_ in (a2, b2)),
     "gemela: tercera raíz entera 3 con f(3) = 1 ≠ 0; tres raíces distintas; a y b enteros (respuesta limpia)",
     en=("respuestas", "$f(3) = 9 - 6 - 2 = 1 \\neq 0$"))
V.ok(sp.Poly(sp.expand(f2 * (x - r2)), x).coeff_monomial(x**2) == a2
     and sp.Poly(sp.expand(f2 * (x - r2)), x).coeff_monomial(x) == b2,
     "gemela: coeficientes de x² y de x del producto: a = −5 y b = 4",
     en=("respuestas", "Coeficientes de $x^2$ y de $x$: $a = -5$ y $b = 4$"))
r2_mal = sp.solve(sp.Eq(f2.subs(x, 0) * r, g2.subs(x, 0)), r)[0]
prod2 = sp.prod(list(raices_de(g2v).keys()))
V.ok(r2_mal == -3 and r2_mal != r2 and sp.simplify(prod2) == -g2.subs(x, 0) == -6
     and sp.expand(sp.prod(list(rf2.keys()))) == -2,
     "gemela, «Si se obtuvo r = −3»: producto de raíces tomado como 6; el correcto es −6 y da r = 3")
V.ok(f2.subs(x, 0) != 0 and (f2.subs(x, 0), g2.subs(x, 0)) != (qv, dv) and set(rf2).isdisjoint(set(rf)),
     "gemela: mismo esqueleto con otros números (q ≠ 0, otras raíces)")
V.clave_ajena([a2, b2, r2])

V.fin()
