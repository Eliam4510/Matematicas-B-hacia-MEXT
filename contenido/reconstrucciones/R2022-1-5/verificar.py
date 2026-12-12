"""Verificación de R11 · MEXT 2022 · Sección 1 · Pregunta 5 (R2022-1-5), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la Solución: g_1, g_2 y g_3 derivados de f, la casilla ① como cociente g_1/(3e^x) y la casilla ② con n
     simbólico, sacada de la regla de Leibniz; la inducción (base y paso) con n simbólico y la comprobación directa
     para n = 1, …, 12; V.clave con la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv;
  2. la Discusión: la generalización (ax + b)e^x con a, b y n simbólicos y un contraejemplo por hipótesis
     (todo polinomio de segundo grado con coeficientes simbólicos, x²e^x, xe^{2x}), la regla de Leibniz, (p e^x)' = (p + p')e^x con el grado conservado y el mínimo global de
     cada g_n, y las citas a otros problemas contra su enunciado y su clave oficial;
  3. la Trampa ((1 + x)^n frente a n + x) y las reglas de «Lo que te llevas»;
  4. la práctica gemela desde su enunciado: misma estructura, respuesta única y limpia, su solución, el «Si se
     obtuvo…» y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2022-1-5/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
x, n, a, b, k = V.simbolos("x n a b k")
E = sp.exp(x)
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
# Los datos se leen de la columna «enunciado» de reconstrucciones.csv (el texto que se imprime; V.fin() exige que
# enunciado.tex sea ese texto), con \( \) llevados a $ y las casillas marcadas con @, igual que en practica.tex.
ENUNCIADO = re.sub(r"\\boxed\{\\phantom\{0+\}\}", "@", V.fila["enunciado"]).replace("\\(", "$").replace("\\)", "$")
PRACTICA = re.sub(r"\\casilla\{\d\}", "@", (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8"))


def cero(expr):
    return sp.simplify(sp.expand(expr)) == 0


def derivadas(func, hasta):
    """[g_1, …, g_hasta] con g_1 = func' y g_m = g_{m-1}': la definición del enunciado."""
    lista, g = [], func
    for _ in range(hasta):
        g = sp.diff(g, x)
        lista.append(g)
    return lista


def leibniz(u, v, orden):
    """Regla de Leibniz con orden simbólico, para u polinomio (se anulan sus derivadas de orden > grado)."""
    grado = sp.degree(u, x)
    return sum(sp.expand_func(sp.binomial(orden, j)) * sp.diff(u, x, j) * v for j in range(grado + 1))


def funcion_de(tex):
    """f(x) leída del enunciado («For the function $f(x) = …$»), en SymPy."""
    m = re.search(r"For the function \$f\(x\) = (.+?)\$", tex)
    return L.a_sympy(m.group(1), {}) if m else None


def prefijo_de(tex):
    """El factor impreso fuera de las casillas (marcadas con @): «$g_{1}(x) = 3e^{x}\\bigl(@…» → 3e^x; el mismo
    en las dos."""
    m = re.search(r"\$g_\{1\}\(x\) = (.+?)\\bigl\(@", tex)
    m2 = re.search(r"\$g_\{n\}\(x\) = (.+?)\\bigl\(@", tex)
    if not (m and m2) or m.group(1) != m2.group(1):
        return None
    return L.a_sympy(m.group(1), {})


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
f = funcion_de(ENUNCIADO)
C = prefijo_de(ENUNCIADO)
V.ok(f is not None and cero(f - 3 * x * E) and C is not None and cero(C - 3 * E),
     "enunciado: f(x) = 3xe^x y el factor impreso fuera de las dos casillas es 3e^x")
G = derivadas(f, 12)
g1, g2, g3 = G[0], G[1], G[2]
V.confirmar("solucion", "g_1", sp.Lambda(x, g1))
V.confirmar("solucion", "g_2", sp.Lambda(x, g2))
V.confirmar("solucion", "g_3", sp.Lambda(x, g3))
caja1 = sp.factor(sp.simplify(g1 / C))
V.ok(sp.Poly(caja1, x).degree() == 1 and cero(caja1 * C - g1) and C.is_positive and cero(g1 - (3 * E + 3 * x * E)),
     "casilla ①: g_1(x) = f'(x) = 3e^x + 3xe^x = 3e^x(1 + x); como 3e^x > 0, el factor g_1/(3e^x) = 1 + x es único",
     en=("solucion", "Casilla \\cnum{1}: $1 + x$"))
# Casilla ② con n simbólico, por la regla de Leibniz (u = f/e^x, el polinomio del enunciado, y v = e^x): solo
# sobreviven j = 0 y j = 1
u, v = sp.cancel(f / E), E
V.ok(u.is_polynomial(x) and sp.degree(u, x) == 1 and cero(u * v - f),
     "f = u·v con u = f/e^x polinomio de primer grado y v = e^x (factorización leída del enunciado)")
gn = leibniz(u, v, n)
caja2 = sp.expand(sp.simplify(gn / C))
V.confirmar("solucion", "g_n", sp.Lambda(x, gn))
# Inducción con n simbólico: base (n = 1) y paso (derivar g_{n-1} da g_n)
V.ok(cero(gn.subs(n, 1) - g1) and cero(caja2.subs(n, 1) - caja1),
     "inducción, base: con n = 1 la fórmula da g_1(x) = 3e^x(1 + x), la casilla ①",
     en=("solucion", "Para $n = 1$ es la casilla"))
V.ok(cero(sp.diff(gn.subs(n, n - 1), x) - gn) and cero(gn.subs(n, n - 1) - 3 * E * (n - 1 + x)),
     "inducción, paso: si g_{n-1}(x) = 3e^x(n − 1 + x), su derivada es 3e^x(n − 1 + x) + 3e^x = 3e^x(n + x)",
     en=[("solucion", "Si $g_{n-1}(x) = 3e^x(n - 1 + x)$ para un"),
         ("solucion", "\\Ini{g_n(x)}{= 3e^x(n - 1 + x) + 3e^x \\cdot 1")])
V.ok(all(cero(G[m - 1] - gn.subs(n, m)) for m in range(1, 13)),
     "g_n(x) = 3e^x(n + x) coincide con la derivada n-ésima de f calculada directamente para n = 1, …, 12")
V.ok(cero(caja2 - (n + x)) and sp.Poly(caja2, x, n).total_degree() == 1,
     "casilla ②: g_n(x)/(3e^x) = n + x, válida para todo n ≥ 1 (con n = 1 es la casilla ①)",
     en=("solucion", "Casilla \\cnum{2}: $n + x$"))
V.ok(cero(g2 - (g1 + 3 * E)) and cero(g3 - (g2 + 3 * E)) and cero(sp.diff(caja1, x) - 1),
     "cada derivada conserva 3e^x y suma 1 dentro del paréntesis, porque la derivada de 1 + x es 1")
V.clave([caja1, caja2])
V.ok(cero(caja1 - (x + 1)) and cero(caja2 - (x + n)),
     "nota de la respuesta: x + 1 y x + n son el mismo polinomio que 1 + x y n + x")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: h(x) = (ax + b)e^x
h = (a * x + b) * E
hk = E * (a * x + b + k * a)
V.ok(cero(sp.diff(h, x) - E * (a * x + b + a)) and cero(hk.subs(k, 0) - h) and cero(sp.diff(hk, x) - hk.subs(k, k + 1)),
     "generalización: h' = e^x(ax + b + a); si h^(k) = e^x(ax + b + ka), h^(k+1) = e^x(ax + b + (k + 1)a) "
     "(a, b, k simbólicos; base k = 0)",
     en=[("solucion", "Si $h^{(k)}(x) = e^x(ax + b + ka)$"),
         ("solucion", "\\Ini{h^{(k+1)}(x)}{= e^x(ax + b + ka) + a e^x}")])
hn = leibniz(a * x + b, E, n)
V.ok(cero(hn - E * (a * x + b + n * a)) and all(cero(sp.diff(h, x, m) - hk.subs(k, m)) for m in range(1, 9)),
     "generalización: la derivada n-ésima de (ax + b)e^x es e^x(ax + b + na) (Leibniz con n simbólico; directa n ≤ 8)")
V.ok(cero(hn.subs({a: 3, b: 0}) - gn) and cero(h.subs({a: 3, b: 0}) - f),
     "generalización: con a = 3 y b = 0, h = f y e^x(3x + 3n) = 3e^x(n + x)",
     en=("solucion", "con $a = 3$ y $b = 0$ queda"))
# Contraejemplos de cada hipótesis
# «Segundo grado» en general: p = c x² + d x + e con c ≠ 0 y d, e cualesquiera
cq = sp.Symbol("cq", nonzero=True)
dq, eq = sp.symbols("dq eq")
pq = cq * x**2 + dq * x + eq
pqn = E * (pq + n * sp.diff(pq, x) + n * (n - 1) / 2 * sp.diff(pq, x, 2))
parq = sp.expand(sp.cancel(pqn / E))
V.ok(cero(leibniz(pq, E, n) - pqn) and all(cero(sp.diff(pq * E, x, m) - pqn.subs(n, m)) for m in range(1, 7))
     and sp.degree(parq, n) == 2 and cero(sp.Poly(parq, n).coeff_monomial(n**2) - cq),
     "hipótesis «primer grado»: para p = cx² + dx + e con c ≠ 0 (simbólicos), la derivada n-ésima de p e^x es "
     "e^x(p + np' + n(n − 1)p''/2) (Leibniz con n simbólico; directa n ≤ 6), de grado 2 en n con coeficiente c ≠ 0: "
     "con un polinomio de segundo grado el término en n deja de ser lineal (frase de la Discusión)")
q2 = x**2 * E
q2n = E * (x**2 + 2 * n * x + n * (n - 1))
V.ok(cero(leibniz(x**2, E, n) - q2n) and cero(sp.diff(q2n, x) - q2n.subs(n, n + 1)) and cero(q2n.subs(n, 0) - q2)
     and cero(sp.diff(q2, x, 2) - E * (x**2 + 4 * x + 2)) and sp.degree(sp.expand(q2n / E), n) == 2,
     "hipótesis «primer grado»: la derivada n-ésima de x²e^x es e^x(x² + 2nx + n(n − 1)), con término cuadrático en n; "
     "la segunda, e^x(x² + 4x + 2)",
     en=("solucion", "La derivada $n$-ésima de $x^2e^x$"))
e2 = x * sp.exp(2 * x)
e2n = 2**(n - 1) * sp.exp(2 * x) * (2 * x + n)
V.ok(cero(sp.diff(e2n, x) - e2n.subs(n, n + 1)) and cero(e2n.subs(n, 1) - sp.diff(e2, x))
     and cero(sp.diff(e2, x, 2) - 4 * sp.exp(2 * x) * (x + 1)) and cero(sp.diff(sp.exp(2 * x), x) - 2 * sp.exp(2 * x))
     and not cero(sp.diff(e2, x, 2) - sp.exp(2 * x) * (x + 2)),
     "hipótesis «e^x»: la derivada n-ésima de xe^{2x} es 2^{n−1}e^{2x}(2x + n) (inducción con n simbólico); la segunda, "
     "4e^{2x}(x + 1), no e^{2x}(x + 2)",
     en=("solucion", "La derivada $n$-ésima de $xe^{2x}$"))

# 2.2 Método directo: regla de Leibniz
U, W = sp.Function("U"), sp.Function("W")
V.ok(all(cero(sp.diff(U(x) * W(x), x, m) - sum(sp.binomial(m, j) * sp.diff(U(x), x, j) * sp.diff(W(x), x, m - j)
                                               for j in range(m + 1))) for m in range(1, 7)),
     "regla de Leibniz (uv)^(n) = Σ C(n, j) u^(j) v^(n−j), comprobada con u, v genéricas para n = 1, …, 6")
V.ok(cero(u - 3 * x) and cero(u * v - f) and sp.diff(u, x) == 3 and all(sp.diff(u, x, j) == 0 for j in range(2, 8)) and all(cero(sp.diff(v, x, j) - E) for j in range(8)),
     "método directo: con u = 3x y v = e^x, u' = 3, u^(j) = 0 para j ≥ 2 y v^(j) = e^x",
     en=("solucion", "Con $u = 3x$ y $v = e^x$"))
V.ok(sp.binomial(n, 0) == 1 and sp.expand_func(sp.binomial(n, 1)) == n
     and cero(sp.binomial(n, 0) * 3 * x * E + sp.expand_func(sp.binomial(n, 1)) * 3 * E - gn),
     "método directo: C(n, 0)·3x e^x + C(n, 1)·3 e^x = 3e^x(n + x), igual que la Solución",
     en=("solucion", "\\binom{n}{0}\\,3x\\,e^x + \\binom{n}{1}\\,3\\,e^x"))

# 2.3 La matemática detrás: (p e^x)' = (p + p')e^x y el grado; mínimo global de g_n
P = sp.Function("p")(x)
V.ok(cero(sp.diff(P * E, x) - (P + sp.diff(P, x)) * E),
     "(p e^x)' = (p + p')e^x para una función derivable p genérica (en particular, para todo polinomio)")
# Grado: el término principal c·x^d (d ≥ 1, simbólico) se deriva en c·d·x^(d−1), de grado menor; así p' no toca
# el coeficiente de x^d y p + p' conserva el coeficiente principal y el grado de p (si p es constante no nula, p' = 0)
cP, dP = sp.Symbol("c", nonzero=True), sp.Symbol("d", integer=True, positive=True)
ok_grado = cero(sp.diff(cP * x**dP, x) - cP * dP * x**(dP - 1))
for d in range(0, 7):
    cs = sp.symbols(f"c0:{d + 1}", real=True)
    p = sum(cs[i] * x**i for i in range(d + 1))
    ok_grado &= sp.Poly(p + sp.diff(p, x), x).coeff_monomial(x**d) == cs[d]
    ok_grado &= sp.Poly(sp.diff(p, x), x).degree() < d or d == 0
V.ok(ok_grado, "grado: la derivada de c·x^d es c·d·x^(d−1) (d simbólico), y p + p' tiene el coeficiente principal "
     "de p para todo polinomio de grado d ≤ 6 con coeficientes simbólicos: el grado se conserva si p no es nulo")
# Contraejemplo de la hipótesis «no nulo»: con p = 0, p + p' = 0 no tiene grado
p0 = sp.Integer(0)
V.ok(sp.Poly(p0 + sp.diff(p0, x), x).is_zero and sp.degree(p0 + sp.diff(p0, x), x) == -sp.oo,
     "hipótesis «p no nulo»: con p = 0, p + p' = 0 es el polinomio nulo, sin grado (SymPy le asigna −∞)")
nn = sp.Symbol("nn", integer=True, positive=True)
xr = sp.Symbol("xr", real=True)
gN = gn.subs({n: nn, x: xr})
dgN = sp.diff(gN, xr)
V.ok(cero(dgN - gn.subs(n, n + 1).subs({n: nn, x: xr})) and cero(dgN - 3 * sp.exp(xr) * (xr + nn + 1)),
     "g_n' = g_{n+1} = 3e^x(x + n + 1), con el signo de x + n + 1 porque 3e^x > 0",
     en=("solucion", "g_{n+1}(x) = 3e^x(x + n + 1)$ tiene el signo"))
signo_izq = sp.solve_univariate_inequality(xr + nn + 1 < 0, xr, relational=False)
signo_der = sp.solve_univariate_inequality(xr + nn + 1 > 0, xr, relational=False)
V.ok(signo_izq == sp.Interval.open(-sp.oo, -nn - 1) and signo_der == sp.Interval.open(-nn - 1, sp.oo)
     and sp.solve(dgN, xr) == [-nn - 1],
     "g_n' < 0 en (−∞, −(n + 1)), g_n' > 0 en (−(n + 1), ∞) y se anula solo en x = −(n + 1): crítico único de − a +",
     en=("solucion", "un único crítico, con cambio de signo"))
V.ok(cero(gN.subs(xr, -nn - 1) + 3 * sp.exp(-nn - 1))
     and all(sp.N(gn.subs({n: m, x: -m - 1}) - gn.subs({n: m, x: -m - 1 + dx})) < 0
             for m in range(1, 6) for dx in (-2, -sp.Rational(1, 2), sp.Rational(1, 3), 3)),
     "mínimo global de g_n: g_n(−n − 1) = −3e^{−n−1} (n simbólico), menor que valores a ambos lados (n = 1, …, 5)",
     en=("solucion", "g_n(-n - 1) = 3e^{-n-1}(-1) = -3e^{-n-1}"))
V.ok(sp.solve(g1, x) == [-1] and cero(f.subs(x, -1) + 3 / sp.E) and (g1.subs(x, -2) < 0) and (g1.subs(x, 0) > 0),
     "f, de derivada g_1 = 3e^x(1 + x): g_1 cambia de signo solo en x = −1, de − a +, y f(−1) = −3/e es el mínimo global",
     en=("solucion", "Lo mismo para $f$, cuya derivada es $g_1$"))
# Citas
e19 = OFICIALES["B2019-3"]
# f, g y h se leen de su enunciado («Let \(f(x) = e^{x}\), \(g(x) = 1 + x\), and \(h(x) = …\)»)
fgh19 = {m.group(1): L.a_sympy(m.group(2), {})
         for m in re.finditer(r"\\\(([fgh])\(x\) = (.+?)\\\)", e19["enunciado"].split("<br>")[0])}
V.ok(set(fgh19) == {"f", "g", "h"} and cero(fgh19["f"] - E)
     and cero(sp.diff(fgh19["f"], x) - fgh19["f"]) and cero(sp.diff(fgh19["h"], x) - fgh19["g"])
     and cero(sp.diff(fgh19["g"], x) - 1),
     "cita B2019-3: de su enunciado, f(x) = e^x cumple f' = f por (e^x)' = e^x, y la cadena de derivadas se cierra "
     "con h' = g y g' = 1")
e12 = OFICIALES["B2012-2"]
S_tex = e12["clave"].split("|")[0].strip()
aa = sp.Symbol("a", real=True)
S = L.a_sympy(S_tex, {})
dS = sp.factor(sp.diff(S, aa))
otro = sp.simplify(dS / sp.exp(-aa))
V.ok("e^{-x}" in e12["enunciado"] and "(a > -1)" in e12["enunciado"] and cero(S - (aa + 1)**2 * sp.exp(-aa) / 2)
     and cero(otro - (aa + 1) * (1 - aa) / 2) and sp.exp(-aa).is_positive,
     "cita B2012-2: S(a) = (1/2)(a + 1)²e^{−a} (su clave); S'(a) = e^{−a}·(1/2)(a + 1)(1 − a), con el signo del "
     "factor que acompaña a e^{−a} > 0")

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
trampa = 3 * E * (1 + x)**n
V.ok(cero(trampa.subs(n, 1) - g1) and not cero(trampa.subs(n, 2) - g2)
     and cero(sp.diff(3 * E * (1 + x), x) - (3 * E * (1 + x) + 3 * E))
     and cero(3 * E * (1 + x)**2 - 3 * E * (x**2 + 2 * x + 1)) and sp.degree(sp.expand((1 + x)**2), x) == 2
     and sp.degree(sp.expand(g2 / C), x) == 1,
     "Trampa: 3e^x(1 + x)^n acierta con n = 1 pero no con n = 2: g_2 = 3e^x(2 + x), de primer grado, frente a "
     "3e^x(x² + 2x + 1)")
V.ok(cero(hn.subs({a: 0, b: 1}) - E) and cero(hn.subs(n, 1) - sp.diff(h, x)),
     "regla 2: e^x(ax + b + na) vale para todas las constantes a, b (con a = 0, b = 1 da la derivada n-ésima de e^x)")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
fg = funcion_de(PRACTICA)
Cg = prefijo_de(PRACTICA)
V.ok(fg is not None and cero(fg - 2 * (3 * x - 1) * E) and Cg is not None and cero(Cg - 2 * E),
     "gemela: f(x) = 2(3x − 1)e^x y el factor impreso fuera de las casillas es 2e^x")
pg = sp.expand(sp.simplify(fg / Cg))
V.ok(sp.degree(pg, x) == 1 and sp.diff(pg, x) == 3 and sp.simplify(fg / sp.exp(x)).is_polynomial(x),
     "gemela: misma estructura (polinomio de primer grado por e^x, factor constante fuera); coeficiente de x igual a 3")
Gg = derivadas(fg, 10)
V.confirmar("respuestas", "g_1", sp.Lambda(x, Gg[0]))
V.confirmar("respuestas", "g_2", sp.Lambda(x, Gg[1]))
ug = sp.cancel(fg / E)
V.ok(ug.is_polynomial(x) and sp.degree(ug, x) == 1 and cero(ug * E - fg),
     "gemela: f = u·e^x con u = f/e^x polinomio de primer grado (leído de su enunciado)")
gg_n = leibniz(ug, E, n)
V.confirmar("respuestas", "g_n", sp.Lambda(x, gg_n))
cg1 = sp.expand(sp.simplify(Gg[0] / Cg))
cg2 = sp.expand(sp.simplify(gg_n / Cg))
V.ok(cero(cg1 - (3 * x + 2)) and cero(Gg[0] - (Cg * sp.diff(pg, x) + fg)) and cero(Cg * sp.diff(pg, x) - 6 * E)
     and Cg.is_positive,
     "gemela, casilla ①: g_1 = 6e^x + 2(3x − 1)e^x = 2e^x(3x + 2); el factor g_1/(2e^x) es único",
     en=("respuestas", "Casilla \\cnum{1}: $3x + 2$"))
V.ok(cero(Gg[1] - (Gg[0] + 3 * Cg)) and cero(sp.diff(cg1, x) - 3),
     "gemela: cada derivada suma 3 al paréntesis (la derivada de 3x + 2 es 3)")
V.ok(cero(cg2 - cg2.subs(n, n - 1) - sp.diff(cg1, x)) and cero(cg1 + sp.diff(cg1, x) * (n - 1) - cg2)
     and cero(cg2 - (3 * x + 3 * n - 1)),
     "gemela: se conjetura g_n = 2e^x(3x + 3n − 1): de n − 1 a n el paréntesis aumenta 3 (la derivada de 3x + 2) y, "
     "desde 3x + 2, 2 + 3(n − 1) = 3n − 1",
     en=("respuestas", "Cada derivada suma $3$: se conjetura"))
V.ok(cero(sp.diff(gg_n.subs(n, n - 1), x) - gg_n) and cero(gg_n.subs(n, n - 1) - 2 * E * (3 * x + 3 * n - 4))
     and cero(gg_n.subs(n, 1) - Gg[0]),
     "gemela, inducción: base n = 1 y paso g_{n-1} = 2e^x(3x + 3n − 4) → g_n = 2e^x(3x + 3n − 1)",
     en=[("respuestas", "Si $g_{n-1}(x) = 2e^x(3x + 3n - 4)$"),
         ("respuestas", "\\Ini{g_n(x)}{= 2e^x(3x + 3n - 4) + 2e^x \\cdot 3")])
V.ok(all(cero(Gg[m - 1] - gg_n.subs(n, m)) for m in range(1, 11)) and cero(cg2.subs(n, 1) - cg1),
     "gemela, casilla ②: 3x + 3n − 1 coincide con las derivadas directas para n = 1, …, 10 y con ① en n = 1",
     en=("respuestas", "Casilla \\cnum{2}: $3x + 3n - 1$"))
mal = 3 * x + n + 1
V.ok(cero(mal.subs(n, 1) - cg1) and not cero(mal.subs(n, 2) - sp.expand(Gg[1] / Cg))
     and cero(sp.expand(Gg[1] / Cg) - (3 * x + 5)),
     "gemela, «Si se obtuvo 3x + n + 1»: acierta con n = 1 (suma 1 por derivada) pero g_2 = 2e^x(3x + 5), no 2e^x(3x + 3)")
V.ok(not cero(cg1 - caja1) and not cero(cg2 - caja2),
     "gemela: su respuesta es distinta de la del problema")
V.ok(cero(cg1 - (2 + 3 * x)) and cero(cg2 - (3 * n + 3 * x - 1)) and cero(cg2 - (-1 + 3 * n + 3 * x)),
     "nota de la respuesta de la gemela: ① y ② son sumas de términos, y 2 + 3x y 3n + 3x − 1 son el mismo polinomio "
     "que 3x + 2 y 3x + 3n − 1 en otro orden")
V.clave_ajena([cg1, cg2])

V.fin()
