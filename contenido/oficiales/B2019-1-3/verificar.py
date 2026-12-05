"""Verificación de MEXT 2019 · Sección 1 · Pregunta 3 (B2019-1-3) · EJEMPLO DE ORO.

Qué hace (ver ESTANDAR.md §7):
  · V.fin() comprueba solo cada renglón \\F{…}{…} con los valores declarados en «% verif» de los .tex;
  · aquí van las comprobaciones que la máquina no puede hacer sola (ecuaciones que se resuelven,
    raíces dobles, cadenas con símbolos geométricos, datos de las prácticas, figuras y citas a
    otros problemas) y la confirmación independiente de cada resultado declarado;
  · cada comprobación lleva en=(archivo, fragmento) con el renglón que cubre.

Uso:  python contenido/oficiales/B2019-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k, p, q, a, b, c, m, n = V.simbolos("x k p q a b c m n")
u, h, s, t = V.simbolos("u h s t")


def doble(expr, raiz):
    """raiz es raíz doble de expr (polinomio en x)."""
    return sp.simplify(expr.subs(x, raiz)) == 0 and sp.simplify(sp.diff(expr, x).subs(x, raiz)) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**2
A, B = (-1, 1), (3, 9)
V.ok(f.subs(x, A[0]) == A[1] and f.subs(x, B[0]) == B[1], "los puntos del enunciado (−1, 1) y (3, 9) están en y = x²")
m_cuerda = sp.Rational(B[1] - A[1], B[0] - A[0])
V.confirmar("solucion", "m", m_cuerda)
a_sol = sp.solve(sp.Eq(sp.diff(f, x).subs(x, a), m_cuerda), a)
V.ok(a_sol == [1], "f′(a) = m ⇔ 2a = 2 tiene solución única a = 1")
V.confirmar("solucion", "a", a_sol[0])
tang = sp.expand(sp.diff(f, x).subs(x, 1) * (x - 1) + f.subs(x, 1))
V.confirmar("solucion", "y", tang)
V.ok(doble(f - tang, 1), "x² − (2x − 1) tiene raíz doble en x = 1: la recta toca sin cortar",
     en=("solucion", "raíz doble en $x = 1$: la recta toca sin cortar"))
V.clave([tang.coeff(x, 1), tang.coeff(x, 0), 1, f.subs(x, 1)])
V.ok(float(V.fila["puntos"]) == 5 + 5, "nota de la respuesta: 5 + 5 puntos por pares = los 10 del problema")

# Figura de la solución (figuras/solucion.tex): ventana x ∈ [−2, 4], y ∈ [−3, 10]
secante = 2 * x + 3
V.ok(secante.subs(x, -1) == 1 and secante.subs(x, 3) == 9, "figura: la secante dibujada es y = 2x + 3")
V.ok(sp.diff(secante, x) == sp.diff(tang, x) == 2, "figura: secante y tangente paralelas, pendiente 2 (pie de la figura)")
V.ok(sp.solve(sp.Eq(f, 10), x)[-1] == sp.sqrt(10) and tang.subs(x, -1) == -3 and tang.subs(x, 4) == 7,
     "figura: la parábola sale por x = √10, la tangente va de (−1, −3) a (4, 7): todo cabe en la ventana")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
a_gen = sp.solve(sp.Eq(2 * a, p + q), a)[0]
V.confirmar("solucion", "a", a_gen)
gen = sp.expand(sp.diff(f, x).subs(x, a_gen) * (x - a_gen) + f.subs(x, a_gen))
V.confirmar("solucion", "y", gen)
V.ok(sp.expand(gen.subs({p: -1, q: 3})) == 2 * x - 1, "generalización: con p = −1 y q = 3 se obtiene y = 2x − 1",
     en=("solucion", "Con $p = -1$ y $q = 3$: $y = 2x - 1$"))
sec_gen = sp.expand(((q**2 - p**2) / (q - p)).cancel() * (x - p) + p**2)
V.ok(sec_gen.subs(x, p) == p**2 and sp.expand(sec_gen.subs(x, q) - q**2) == 0,
     "generalización: la secante pasa por (p, p²) y (q, q²)")
V.confirmar("solucion", "y", sec_gen)
V.ok(sp.expand(sec_gen - gen - (q - p)**2 / 4) == 0,
     "generalización: secante − tangente = (q − p)²/4, constante (rectas paralelas)")
V.ok(sp.expand(f.subs(x, (p + q) / 2) - gen.subs(x, (p + q) / 2)) == 0
     and sp.expand(sec_gen.subs(x, (p + q) / 2) - f.subs(x, (p + q) / 2) - (q - p)**2 / 4) == 0,
     "generalización: en x = (p + q)/2 la cuerda queda (q − p)²/4 por encima de la parábola (altura del segmento)")
F = a * x**2 + b * x + c
V.ok(sp.solve(sp.Eq(sp.diff(F, x).subs(x, t), sp.cancel((F.subs(x, q) - F.subs(x, p)) / (q - p))), t) == [(p + q) / 2],
     "generalización: en y = ax² + bx + c la abscisa sigue siendo (p + q)/2")

# 2.2 Teorema del valor medio con y = x³ en [0, 3]
f3 = x**3
m3 = (f3.subs(x, 3) - f3.subs(x, 0)) / (3 - 0)
V.confirmar("solucion", "m", m3)
V.ok(f3.is_polynomial(x) and [r for r in sp.solve(sp.Eq(sp.diff(f3, x), m3), x) if 0 < r < 3] != [],
     "TVM: x³ es un polinomio, continuo y derivable en todo ℝ; el teorema asegura c ∈ (0, 3) con f′(c) = 9",
     en=("solucion", "Las hipótesis se cumplen"))
cands =sp.solve(sp.Eq(sp.diff(f3, x).subs(x, c), m3), c)
V.ok(sp.diff(f3, x) == 3 * x**2 and sorted(cands) == [-sp.sqrt(3), sp.sqrt(3)],
     "TVM: f′(x) = 3x²; f′(c) = 9 ⇔ 3c² = 9 ⇔ c² = 3: dos candidatos ±√3",
     en=[("solucion", "la condición $f'(c) = m$ es $3c^2 = 9$"), ("solucion", "$c^2 = 3$, de donde")])
V.ok([r for r in cands if 0 < r < 3] == [sp.sqrt(3)], "TVM: solo √3 está en (0, 3); −√3 se descarta")
V.ok(sp.diff(f3, x).subs(x, -sp.sqrt(3)) == 9 and sp.diff(f3, x).subs(x, -x) == sp.diff(f3, x),
     "TVM: la tangente en −√3 también tiene pendiente 9 (f′ toma el mismo valor en x y en −x)")
V.ok(f3.subs(x, 3) == 27, "TVM: el arco va de (0, 0) a (3, 27)")
# Recíproco: f(u + h) − f(u − h) = 2h f′(u) para toda cuerda ⇒ grado ≤ 2
g = sp.Function("g")
G = g(u + h) - g(u - h) - 2 * h * sp.diff(g(u), u)
d1 = sp.diff(G, h)
V.ok(sp.simplify(d1.subs(h, u + h - u) - (sp.Subs(sp.diff(g(t), t), t, u + h) + sp.Subs(sp.diff(g(t), t), t, u - h)
                                        - 2 * sp.diff(g(u), u)).doit()) == 0,
     "recíproco: d/dh [g(u + h) − g(u − h) − 2h g′(u)] = g′(u + h) + g′(u − h) − 2g′(u)",
     en=[("solucion", "$g(u + h) - g(u - h) = 2h\\,g'(u)$"), ("solucion", "$g'(u + h) + g'(u - h) = 2g'(u)$")])
d2 = sp.diff(G, h, 2)
V.ok(sp.simplify(d2 - (sp.Subs(sp.diff(g(t), t, 2), t, u + h) - sp.Subs(sp.diff(g(t), t, 2), t, u - h)).doit()) == 0,
     "recíproco: derivando otra vez, g″(u + h) − g″(u − h) = 0", en=("solucion", "$g''(u + h) - g''(u - h) = 0$"))
V.ok(sp.simplify((s + t) / 2 + (s - t) / 2 - s) == 0 and sp.simplify((s + t) / 2 - (s - t) / 2 - t) == 0,
     "recíproco: con u = (s + t)/2 y h = (s − t)/2, u + h = s y u − h = t",
     en=("solucion", "Dados dos puntos $s$ y $t$"))
cs = sp.symbols("c0:7")
P6 = sum(cs[i] * x**i for i in range(7))
G6 = sp.expand(P6.subs(x, u + h) - P6.subs(x, u - h) - 2 * h * sp.diff(P6, x).subs(x, u))
V.ok(sp.solve(sp.Poly(G6, u, h).coeffs(), cs[3:], dict=True) == [{cs[i]: 0 for i in range(3, 7)}],
     "recíproco: entre los polinomios de grado ≤ 6, la propiedad obliga a grado ≤ 2 (g″ constante)",
     en=("solucion", "$g''$ es constante"))
r25 = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
f25 = x**3 - x / 2 + 2
c25 = [r for r in sp.solve(sp.Eq(sp.diff(f25, x).subs(x, c), (f25.subs(x, 1) - f25.subs(x, -1)) / 2), c) if r > 0]
V.ok("mean value theorem" in r25["B2025-1-2"]["enunciado"] and c25 == [1 / sp.sqrt(3)] and c25[0] != 0
     and "sqrt{3}" in r25["B2025-1-2"]["respuesta_oficial"],
     "cita: MEXT 2025 · 1-(2) pide el TVM para una cúbica y c = 1/√3 no es el punto medio 0 (clave oficial)")

# 2.3 Método directo y método general
V.confirmar("solucion", "x_0", sp.Rational(-1 + 3, 2))
V.confirmar("solucion", "m", 2)
V.confirmar("solucion", "y", 2 * x - 1)
inter = sp.expand(f - (2 * x + k))
V.ok(inter == x**2 - 2 * x - k, "método general: x² = 2x + k ⇔ x² − 2x − k = 0",
     en=("solucion", "x^2 = 2x + k \\iff x^2 - 2x - k = 0"))
D = sp.discriminant(inter, x)
V.ok(sp.expand(D / 4) == 1 + k and sp.solve(D / 4, k) == [-1], "método general: D/4 = 1 + k = 0 ⇒ k = −1",
     en=("solucion", "\\dfrac{D}{4} = 1 + k = 0"))
V.confirmar("solucion", "k", sp.solve(D / 4, k)[0])
V.ok(sp.degree(sp.expand(x**3 - (m * x + n)), x) == 3, "con una cúbica la ecuación de intersección es de tercer grado")
# La derivada es el método general (f′(a) = m, cualquier curva); la raíz doble, variante de 2.º grado
V.ok(sp.solve(sp.Eq(sp.diff(f, x).subs(x, a), 2), a) == [1] and sp.solve(D / 4, k) == [-1],
     "métodos: la derivada (f′(a) = 2 ⇒ a = 1) y la raíz doble (k = −1) dan la misma tangente y = 2x − 1")
aa06 = sp.Symbol("aa06")
V.ok(sorted(sp.solve(sp.discriminant(x**2 + aa06 * x + 1, x), aa06)) == [-2, 2]
     and r25["B2006-1-2"]["clave"].replace(" ", "") == "2|-2",
     "cita B2006-1-2: el eje x es tangente a y = x² + ax + 1 ⇔ discriminante a² − 4 = 0 ⇔ a = ±2 (clave oficial)")

# =============================================================================================
# 3. Trampa (fuera de la columna: la comprueba la máquina como fórmula suelta; aquí el sentido)
# =============================================================================================
pm = (sp.Rational(A[0] + B[0], 2), sp.Rational(A[1] + B[1], 2))
V.ok(pm == (1, 5) and f.subs(x, 1) != 5, "Trampa: el punto medio del segmento es (1, 5) y no está en la parábola")
V.ok(sp.expand(2 * (x - 1) + 5) == secante, "Trampa: y = 2(x − 1) + 5 = 2x + 3 es la propia secante")
V.ok(tang.subs(x, -1) != 1 and tang.subs(x, 3) != 9, "Trampa, comprobación: la tangente no pasa por los extremos")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela
V.ok(f.subs(x, -2) == 4 and f.subs(x, 6) == 36, "gemela: (−2, 4) y (6, 36) están en y = x²")
mg = sp.Rational(36 - 4, 6 - (-2))
V.confirmar("respuestas", "m", mg)
ag = sp.solve(sp.Eq(2 * a, mg), a)
V.confirmar("respuestas", "a", ag[0])
tg = sp.expand(mg * (x - ag[0]) + f.subs(x, ag[0]))
V.confirmar("respuestas", "y", tg)
V.ok(doble(f - tg, 2), "gemela: raíz doble en x = 2", en=("respuestas", "\\M{x^2 - (4x - 4) = (x - 2)^2}"))
V.ok([tg.coeff(x, 1), tg.coeff(x, 0), ag[0], f.subs(x, ag[0])] == [4, -4, 2, 4] and tg != tang,
     "gemela: respuesta ① 4 ② −4 ③ 2 ④ 4, distinta de la del oficial")
V.ok(sp.expand(mg * (x + 2) + 4) == 4 * x + 12 and f.subs(x, 2) != 20,
     "gemela, «Si se obtuvo»: y = 4x + 12 es la secante; (2, 20) no está en la parábola")

# Variación
v = x**2 - x - 2
rv = 3 * x + 1
ecv = sp.expand(v - rv)
V.ok(ecv == x**2 - 4 * x - 3, "variación: x² − x − 2 = 3x + 1 ⇔ x² − 4x − 3 = 0",
     en=("respuestas", "x^2 - x - 2 = 3x + 1 \\iff x^2 - 4x - 3 = 0"))
V.ok(sp.expand(sp.discriminant(ecv, x) / 4) == 7, "variación: D/4 = 7 > 0, dos puntos de corte",
     en=("respuestas", "\\dfrac{D}{4} = (-2)^2 - 1 \\cdot (-3) = 7 > 0"))
raices = sp.solve(ecv, x)
V.ok(set(raices) == {2 - sp.sqrt(7), 2 + sp.sqrt(7)} and sp.simplify(sum(raices)) == 4,
     "variación: las raíces son 2 ± √7 (irracionales) y p + q = 4", en=("respuestas", "\\M{p + q = 4}"))
V.ok(sp.simplify(sum(raices) / 2) == 2, "variación: x₀ = (p + q)/2 = 2", en=("respuestas", "\\M{x_0 = \\dfrac{p + q}{2} = 2}"))
V.confirmar("respuestas", "x_0", sp.simplify(sum(raices) / 2))
tv = sp.expand(sp.diff(v, x).subs(x, 2) * (x - 2) + v.subs(x, 2))
V.confirmar("respuestas", "y", tv)
V.ok(doble(v - tv, 2), "variación: raíz doble en x = 2",
     en=("respuestas", "(x^2 - x - 2) - (3x - 6) = x^2 - 4x + 4 = (x - 2)^2"))
V.ok(sp.diff(v, x).subs(x, -2) == -5, "variación, «Si se obtuvo x₀ = −2»: f′(−2) = −5 ≠ 3")

# Transferencia
w = x**2 - 6 * x + 8
ell = 4 * x - 8
V.ok(sorted(sp.solve(sp.Eq(w, ell), x)) == [2, 8] and w.subs(x, 2) == 0 and w.subs(x, 8) == 24,
     "transferencia: la parábola y ℓ se cortan solo en A(2, 0) y B(8, 24)")
PQ = sp.expand(ell - w)
V.confirmar("respuestas", "PQ", PQ)
V.ok(all(PQ.subs(x, z) > 0 for z in [3, 5, 7]), "transferencia: entre 2 y 8, ℓ queda encima de la parábola")
V.ok(sp.solve(sp.diff(PQ, x), x) == [5] and PQ.subs(x, 5) == 9, "transferencia: máximo de PQ = 9 en x = 5",
     en=("respuestas", "el máximo es 9, en $x = 5$"))
area = sp.Rational(1, 2) * PQ * (x - 2) + sp.Rational(1, 2) * PQ * (8 - x)
cruz = (8 - 2) * (w - 0) - (x - 2) * (24 - 0)
V.ok(sp.simplify(-cruz / 2 - area) == 0, "transferencia: △ABP = △APQ + △BPQ (comprobado con ½|AB × AP|)",
     en=("respuestas", "\\triangle\\mathrm{ABP}}{= \\triangle\\mathrm{APQ} + \\triangle\\mathrm{BPQ}"))
V.ok(sp.simplify(area - 3 * PQ) == 0, "transferencia: ½·PQ·(x − 2) + ½·PQ·(8 − x) = 3·PQ",
     en=("respuestas", "\\Sig{= \\dfrac{1}{2}\\,\\mathrm{PQ}\\,(x - 2)"))
V.ok(3 * PQ.subs(x, 5) == 27 and sp.integrate(PQ, (x, 2, 8)) == 36,
     "transferencia: área máxima 27 = ¾ · 36 (segmento parabólico)")
V.ok(ell.subs(x, 5) == 12, "transferencia, «Si se obtuvo P(5, 12)»: ese punto es Q, sobre ℓ")

# =============================================================================================
# 5. Para profundizar (profundizar.tex)
# =============================================================================================
V.ok(sp.integrate(a * (x - p) * (x - q), (x, p, q)).equals(-a * (q - p)**3 / 6), "1/6: ∫ₚ^q a(x − p)(x − q) dx = −a(q − p)³/6")
V.ok((((x - p)**3 / 3 - (q - p) * (x - p)**2 / 2).subs(x, p)) == 0,
     "1/6: en x = p ambos términos de la primitiva se anulan", en=("profundizar", "en $x = p$ ambos términos se anulan"))
recta_pq = (a * (p + q) + b) * x + (c - a * p * q)
V.ok(sp.expand(F - recta_pq - a * (x - p) * (x - q)) == 0,
     "1/6: si se cortan en p y q, ax² + bx + c − (mx + n) = a(x − p)(x − q)",
     en=("profundizar", "\\M{ax^2 + bx + c - (mx + n) = a(x - p)(x - q)}"))
pp, qq = sp.Rational(1), sp.Rational(4)
V.ok(((x - p) * (x - q)).subs(x, (p + q) / 2).equals(-(q - p)**2 / 4)
     and sp.integrate(sp.Abs((x - pp) * (x - qq)), (x, pp, qq)) == sp.integrate((x - pp) * (qq - x), (x, pp, qq)) == (qq - pp)**3 / 6
     and sp.integrate((x - p) * (q - x), (x, p, q)).equals((q - p)**3 / 6),
     "1/6: en (p, q) el producto es negativo; S = |a|∫(x − p)(q − x) dx = |a|(q − p)³/6",
     en=[("profundizar", "\\Ini{S}{= \\int_p^q \\lvert a(x - p)(x - q) \\rvert\\,dx}"),
         ("profundizar", "\\Sig{= \\lvert a \\rvert \\int_p^q (x - p)(q - x)\\,dx")])
V.ok(secante.subs(x, -1) == 1 and sp.diff(secante, x) == 2, "aplicación: la secante es y = 2x + 3",
     en=("profundizar", "Recta secante por $(-1, 1)$ y $(3, 9)$: $y = 2x + 3$"))
S = sp.integrate(secante - f, (x, -1, 3))
V.ok(S == sp.Rational(32, 3) == sp.Rational(abs(-1) * (3 - (-1))**3, 6), "aplicación: S = 32/3 por la fórmula y por la integral",
     en=[("profundizar", "\\M{S = \\dfrac{1 \\cdot \\{3 - (-1)\\}^3}{6}"), ("profundizar", "\\Ini{S}{= \\int_{-1}^{3}")])
V.ok(all((secante - f).subs(x, z) >= 0 for z in [-1, 0, 1, 2, 3]), "comprobación: entre −1 y 3 la secante queda por encima")
AB, AT = (B[0] - A[0], B[1] - A[1]), (1 - A[0], 1 - A[1])
tri = sp.Rational(abs(AB[0] * AT[1] - AB[1] * AT[0]), 2)
V.ok(AB == (4, 8) and AT == (2, 0) and tri == 8 and tri / S == sp.Rational(3, 4),
     "Arquímedes: AB = (4, 8), AT = (2, 0), △ABT = ½|4·0 − 8·2| = 8 = ¾ · 32/3",
     en=[("profundizar", "\\overrightarrow{\\mathrm{AB}} = (4, 8)"), ("profundizar", "\\triangle\\mathrm{ABT} = ")])
xm = (p + q) / 2
V.ok(sp.simplify(sp.Abs(a * (xm - p) * (xm - q)) - sp.Abs(a) * (q - p)**2 / 4) == 0 or
     (sp.simplify((xm - p) * (xm - q) + (q - p)**2 / 4) == 0),
     "Arquímedes: en x₀ = (p + q)/2 la distancia vertical es |a|(q − p)²/4",
     en=("profundizar", "En general, en $x_0 = \\dfrac{p + q}{2}$"))
V.ok(sp.simplify(sp.Rational(1, 2) * a * (q - p)**2 / 4 * (q - p) - a * (q - p)**3 / 8) == 0,
     "Arquímedes: △ = ½ · |a|(q − p)²/4 · (q − p) = |a|(q − p)³/8",
     en=("profundizar", "\\M{\\triangle = \\dfrac{1}{2}"))
def tri_arq(p0, q0):
    """Área del triángulo de Arquímedes de la cuerda [p0, q0] de y = x²."""
    P, Q, T = (p0, p0**2), (q0, q0**2), ((p0 + q0) / 2, ((p0 + q0) / 2)**2)
    return sp.Abs((Q[0] - P[0]) * (T[1] - P[1]) - (Q[1] - P[1]) * (T[0] - P[0])) / 2


V.ok(tri_arq(sp.Integer(-1), sp.Integer(1)) == 1 and tri_arq(sp.Integer(1), sp.Integer(3)) == 1
     and 1 + 1 == sp.Rational(8, 4) and sp.summation(sp.Rational(1, 4)**sp.Symbol("j", integer=True), (sp.Symbol("j", integer=True), 0, sp.oo)) == sp.Rational(4, 3)
     and sp.Rational(4, 3) * tri == S,
     "Arquímedes, método histórico: los dos triángulos nuevos (cuerdas [−1, 1] y [1, 3]) miden 1 + 1 = 8/4; "
     "1 + 1/4 + 1/16 + ⋯ = 4/3 y (4/3) · 8 = 32/3")
V.ok(sp.simplify(((x - p) * (x - q)**2) - ((x - q)**3 + (q - p) * (x - q)**2)) == 0
     and sp.integrate((x - p) * (x - q)**2, (x, p, q)).equals((q - p)**4 / 12),
     "1/12 (citada en «Dónde ahorra tiempo»): ∫ₚ^q (x − p)(x − q)² dx = (q − p)⁴/12")
# Usos en el examen, contrastados con las claves oficiales
aa, bb = V.simbolos("aa bb")
recta17 = (aa + bb) * x - aa * bb
V.ok(sp.simplify(sp.integrate(recta17 - f, (x, aa, bb)) - (bb - aa)**3 / 6) == 0
     and r"\dfrac{1}{6}(b-a)^{3}" in r25["B2017-2"]["respuesta_oficial"],
     "uso: MEXT 2017 · Sección 2 es la fórmula de 1/6 (clave oficial ① (b − a)³/6)")
C1 = sp.log(2 * x) + sp.Rational(5, 2)
l25 = sp.expand(sp.diff(C1, x).subs(x, sp.Rational(1, 2)) * (x - sp.Rational(1, 2)) + C1.subs(x, sp.Rational(1, 2)))
V.ok(sp.integrate((-2 * x**2 + 3) - l25, (x, sp.Rational(-3, 2), sp.Rational(1, 2))) == sp.Rational(abs(-2) * 2**3, 6) == sp.Rational(8, 3)
     and r"\dfrac{8}{3}" in r25["B2025-2"]["respuesta_oficial"],
     "uso: MEXT 2025 · Sección 2 (1) es la fórmula de 1/6 con a = −2 (clave oficial 8/3)")
t18 = sp.Rational(1, 2)
r18 = sp.sqrt(t18**2 + sp.Rational(1, 4))
area18 = sp.integrate((t18**2 + sp.Rational(1, 2) - sp.sqrt(r18**2 - x**2)) - x**2, (x, -t18, t18))
V.ok(sp.simplify(area18 - (sp.Rational(5, 12) - sp.pi / 8)) == 0
     and sp.simplify(sp.Rational(1, 6) - r18**2 / 2 * (sp.pi / 2 - 1) - area18) == 0
     and r"\dfrac{5}{12} - \dfrac{1}{8}\pi" in r25["B2018-2"]["respuesta_oficial"],
     "uso: MEXT 2018 · Sección 2 = segmento parabólico (1/6) − segmento circular (clave oficial 5/12 − π/8)")
a15, b15 = sp.symbols("a15 b15")
cub = x**3 - 4 * x**2 + a15 * x + b15
s15 = sp.solve([cub.subs(x, 3), sp.diff(cub, x).subs(x, 3)], [a15, b15], dict=True)
V.ok(s15 == [{a15: -3, b15: 18}] and sp.factor(cub.subs(s15[0])) == (x - 3)**2 * (x + 2)
     and sp.integrate(cub.subs(s15[0]), (x, -2, 3)) == sp.Rational(5**4, 12)
     and r"\dfrac{625}{12}" in r25["B2015-3"]["respuesta_oficial"],
     "uso: MEXT 2015 · Sección 3 es la fórmula de 1/12 entre −2 y 3 (clave oficial 625/12)")

# =============================================================================================
# 6. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
R = sp.Rational
filas = r25


def _casillas(id_):
    return [c.strip() for c in filas[id_]["clave"].split(" | ") if c.strip()]


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide con los valores dados (misma cantidad de casillas, cualquier orden)."""
    res = []
    for id_ in filas:
        partes = _casillas(id_)
        if len(partes) != len(valores):
            continue
        restantes = list(partes)
        for v_ in valores:
            for o_ in restantes:
                if V._coincide(v_, o_):
                    restantes.remove(o_)
                    break
        if not restantes:
            res.append(id_)
    return res


def oficiales_con_casilla(valor):
    """Oficiales con una clave de una sola casilla igual a este valor."""
    return [id_ for id_ in filas if len(_casillas(id_)) == 1 and V._coincide(valor, _casillas(id_)[0])]


# ---------------------------------------------------------------------------------------------
# Combinada (CAL.TANGEN + CUA.DISC): tangentes a y = x² desde A(−2, 0)
# ---------------------------------------------------------------------------------------------
A_ext = (-2, 0)
V.ok(f.subs(x, A_ext[0]) == 4 != A_ext[1] and sp.diff(f, x).subs(x, -2).is_finite
     and sp.solve(sp.Eq(f, 4), x) == [-2, 2],
     "combinada (1): A(−2, 0) es exterior a la parábola (−2)² = 4 > 0; la vertical x = −2 corta en un solo punto (−2, 4), pero ninguna tangente es vertical (f′ es finita)",
     en=("respuestas:combinada", r"La recta por $\mathrm{A}(-2, 0)$ de pendiente $m$ es $y = m(x + 2)$"))
interseccion = sp.expand(f - m * (x + 2))
V.ok(sp.expand(interseccion - (x**2 - m * x - 2 * m)) == 0 and sp.expand(m * (x + 2) - f + interseccion) == 0,
     "combinada (1): x² = m(x + 2) ⇔ x² − mx − 2m = 0",
     en=("respuestas:combinada", r"\M{x^2 = m(x + 2) \iff x^2 - mx - 2m = 0}"))
Dm = sp.discriminant(interseccion, x)
V.ok(sp.expand(Dm - (m**2 + 8 * m)) == 0 and sp.expand((-m)**2 - 4 * 1 * (-2 * m) - Dm) == 0
     and sp.factor(Dm) == m * (m + 8),
     "combinada (1): D = (−m)² − 4·1·(−2m) = m² + 8m = m(m + 8)",
     en=("respuestas:combinada", r"\M{D = (-m)^2 - 4 \cdot 1 \cdot (-2m) = m^2 + 8m = m(m + 8)}"))
m_tan = sorted(sp.solve(sp.Eq(Dm, 0), m))
V.ok(m_tan == [-8, 0] and all(sp.discriminant(interseccion.subs(m, mv), x) != 0 for mv in (-9, -4, 1, 3)),
     "combinada (1): D = 0 ⇔ m = 0 o m = −8 (con otras pendientes, D ≠ 0)",
     en=("respuestas:combinada", r"Tangente: raíz doble, $D = 0$, de donde $m = 0$ o $m = -8$"))
V.ok(-sp.Poly(interseccion, x).coeff_monomial(x) / (2 * sp.Poly(interseccion, x).coeff_monomial(x**2)) == m / 2
     and sp.solve(interseccion.subs(m, 0), x) == [0]
     and sp.solve(interseccion.subs(m, -8), x) == [-4] and f.subs(x, 0) == 0 and f.subs(x, -4) == 16,
     "combinada (1): la raíz doble es x = m/2; con m = 0, (0, 0); con m = −8, (−4, 16)",
     en=("respuestas:combinada", r"La raíz doble es $x = \dfrac{m}{2}$"))
t1 = 0 * (x + 2)
t2 = sp.expand(-8 * (x + 2))
V.ok(t2 == -8 * x - 16 and t1 == 0
     and t1.subs(x, -2) == 0 and t2.subs(x, -2) == 0
     and doble(f - t1, 0) and doble(f - t2, -4) and t1.subs(x, 0) == f.subs(x, 0) and t2.subs(x, -4) == f.subs(x, -4)
     and sp.diff(f, x).subs(x, 0) == 0 and sp.diff(f, x).subs(x, -4) == -8,
     "combinada (1): las tangentes y = 0 (en B(0, 0)) e y = −8x − 16 (en C(−4, 16)) pasan por A y tocan la parábola con raíz doble",
     en=("respuestas:combinada", r"Tangentes: \M{y = 0} en"))
V.ok(sp.expand(interseccion.subs(m, -8) - (x + 4)**2) == 0 and sp.expand(interseccion.subs(m, 0) - x**2) == 0,
     "combinada (1), comprobación: con m = −8, x² + 8x + 16 = (x + 4)²; con m = 0, x² = 0",
     en=("respuestas:combinada", r"Comprobación: con $m = -8$"))
B_, C_ = (0, 0), (-4, 16)
m_BC = R(C_[1] - B_[1], C_[0] - B_[0])
V.ok(m_BC == -4 and R(16 - 0, -4 - 0) == -4,
     "combinada (2): pendiente de BC = 16/(−4) = −4",
     en=("respuestas:combinada", r"\M{\dfrac{16 - 0}{-4 - 0} = -4}"))
x0c = R(B_[0] + C_[0], 2)
V.ok(x0c == -2 and sp.solve(sp.Eq(sp.diff(f, x).subs(x, a), m_BC), a) == [-2],
     "combinada (2): la tangente paralela a BC toca en x₀ = (0 + (−4))/2 = −2 (único: f′(a) = −4 ⇔ a = −2)",
     en=("respuestas:combinada", r"\M{x_0 = \dfrac{0 + (-4)}{2} = -2}"))
tc = sp.expand(m_BC * (x - x0c) + f.subs(x, x0c))
V.ok(f.subs(x, -2) == 4 and tc == -4 * x - 4 and sp.expand(-4 * (x + 2) + 4 - tc) == 0 and doble(f - tc, -2),
     "combinada (2): punto de tangencia (−2, 4) y tangente y = −4(x + 2) + 4 = −4x − 4 (raíz doble en x = −2)",
     en=("respuestas:combinada", r"$f(-2) = 4$: punto de tangencia $(-2, 4)$"))
V.ok(A_ext[0] == x0c and (4 - A_ext[1]) == 4 and f.subs(x, A_ext[0]) - A_ext[1] == 4,
     "combinada (2): la abscisa de A, −2, es la del punto de tangencia, y A queda 4 unidades por debajo de (−2, 4)",
     en=("respuestas:combinada", r"La abscisa de $\mathrm{A}$ es $-2 = x_0$"))
pA, qA = V.simbolos("pA qA")
Dgen = sp.discriminant(sp.expand(f - (m * (x - pA) + qA)), x)
ms_gen = sp.solve(sp.Eq(Dgen, 0), m)
V.ok(sp.expand(Dgen - (m**2 - 4 * pA * m + 4 * qA)) == 0
     and sp.simplify(sum(ms_gen) - 4 * pA) == 0
     and sp.simplify(sum(mv / 2 for mv in ms_gen) / 2 - pA) == 0
     and sum(mv / 2 for mv in m_tan) == -4 and sum(m_tan) == -8 and sum(m_tan) / 4 == -2,
     "combinada (2), razón: con A(p, q), D = m² − 4pm + 4q y m₁ + m₂ = 4p, de modo que las abscisas m/2 tienen punto medio p; con A(−2, 0), m₁ + m₂ = −8, abscisas con suma −4, punto medio −2",
     en=("respuestas:combinada", r"Razón: de $m^2 + 8m = 0$"))
V.ok(all(rec_ not in (tg, tang) for rec_ in (t1, t2, tc)) and tg == 4 * x - 4 and tang == 2 * x - 1
     and {(0, 0), (-4, 16), (-2, 4)}.isdisjoint({(2, 4), (1, 1)}),
     "combinada: sus tangentes (y = 0, −8x − 16, −4x − 4) y sus puntos de tangencia no repiten los de la gemela (y = 4x − 4 en (2, 4)) ni los del oficial (y = 2x − 1 en (1, 1))")
V.ok(sp.solve(sp.Eq(sp.cancel(Dm / m), 0), m) == [-8] and sp.discriminant(interseccion.subs(m, 0), x) == 0
     and doble(f - 0 * (x + 2), 0),
     "combinada, «Si se obtuvo solo y = −8x − 16»: al dividir m² + 8m entre m queda solo m = −8, pero m = 0 también da D = 0 (el eje x es tangente en el vértice)")
V.ok(f.subs(x, -2) == 4 != 0 and f.subs(x, -2) != A_ext[1] and doble(f - tc, -2),
     "combinada, «Si se obtuvo (−2, 0)»: (−2, 0) no está en la parábola, pues f(−2) = 4; el punto de tangencia es (−2, 4)")
V.ok(oficiales_con_clave([0, -8, -16]) == [] and oficiales_con_clave([-8, -16]) == []
     and oficiales_con_clave([-4, -4]) == [] and oficiales_con_clave([-2, 4]) == []
     and oficiales_con_clave([-4, 16]) == [] and oficiales_con_clave([0, 0, -4, 16]) == []
     and oficiales_con_casilla(-16) == [] and oficiales_con_casilla(-8) == [],
     "combinada: las respuestas (tangentes y = 0 e y = −8x − 16; B(0, 0), C(−4, 16); y = −4x − 4 en (−2, 4)) no son la clave de ningún oficial")

# ---------------------------------------------------------------------------------------------
# Inversa (CAL.TANGEN): tangente en x = 3 paralela a una cuerda con extremo en A(−1, 1)
# ---------------------------------------------------------------------------------------------
V.ok(sp.diff(f, x) == 2 * x and sp.diff(f, x).subs(x, 3) == 6 and f.subs(x, -1) == 1,
     "inversa (1): f′(x) = 2x, f′(3) = 6 y A(−1, 1) está en la parábola",
     en=("respuestas:inversa", r"(1) $f'(x) = 2x$, de donde $f'(3) = 6$"))
pend_AB = sp.cancel((q**2 - 1) / (q - (-1)))
V.ok(pend_AB == q - 1 and sp.expand((q - 1) * (q + 1) - (q**2 - 1)) == 0,
     "inversa (1): pendiente de AB = (q² − 1)/(q + 1) = (q − 1)(q + 1)/(q + 1) = q − 1 (q ≠ −1)",
     en=("respuestas:inversa", r"\M{\dfrac{q^2 - 1}{q - (-1)} = \dfrac{(q - 1)(q + 1)}{q + 1} = q - 1}"))
qs = sp.solve(sp.Eq(pend_AB, 6), q)
V.ok(qs == [7] and f.subs(x, 7) == 49 and R(49 - 1, 7 - (-1)) == 6,
     "inversa (1): q − 1 = 6 ⇔ q = 7 y B(7, 49) está en la parábola (pendiente de AB = 48/8 = 6)",
     en=("respuestas:inversa", r"Paralelas: $q - 1 = 6$"))
V.ok(sp.solve(sp.Eq(sp.diff(f, x).subs(x, a), R(49 - 1, 7 + 1)), a) == [3] and R(-1 + 7, 2) == 3,
     "inversa (1), comprobación: el punto medio de las abscisas −1 y 7 es 3, y la tangente en x = 3 tiene pendiente 6 = pendiente de AB",
     en=("respuestas:inversa", r"Comprobación: $\dfrac{-1 + 7}{2} = 3$"))
V.ok(sp.diff(q - 1, q) == 1 > 0 and sp.solve(sp.Eq(q - 1, 6), q) == [7]
     and all(((qq - 1) == 6) == (qq == 7) for qq in [R(n_, 2) for n_ in range(-30, 31) if n_ != -2]),
     "inversa (1): q − 1 es estrictamente creciente, de modo que solo q = 7 da pendiente 6: un único B",
     en=("respuestas:inversa", "cada pendiente se alcanza una sola vez"))
V.ok(sp.cancel((q**2 - p**2) / (q - p)) == p + q,
     "inversa (2): la cuerda de extremos (p, p²) y (q, q²) tiene pendiente p + q",
     en=("respuestas:inversa", r"(2) Cuerda de extremos"))
sis = sp.solve([sp.Eq(p + q, 6), sp.Eq(q - p, 4)], [p, q], dict=True)
V.ok(sis == [{p: 1, q: 5}] and (1 + 5, 5 - 1) == (6, 4),
     "inversa (2): p + q = 6 y q − p = 4 tienen una sola solución, p = 1 y q = 5",
     en=("respuestas:inversa", r"Paralela a la tangente: $p + q = 6$"))
V.ok(2 * 5 == 10 and 5 + 1 == 6 and 5 - 1 == 4 and sp.solve([sp.Eq(p + q, 6), sp.Eq(q - p, 4)], [p, q], dict=True) == [{p: 1, q: 5}],
     "inversa (2): sumando las dos ecuaciones, 2q = 10, q = 5 y p = 1",
     en=("respuestas:inversa", r"Sumando, $2q = 10$"))
V.ok(f.subs(x, 1) == 1 and f.subs(x, 5) == 25 and R(25 - 1, 5 - 1) == 6 and R(1 + 5, 2) == 3
     and sp.diff(f, x).subs(x, 3) == 6,
     "inversa (2): extremos (1, 1) y (5, 25), pendiente 24/4 = 6 y punto medio de abscisa 3",
     en=("respuestas:inversa", r"Extremos $(1, 1)$ y $(5, 25)$"))
sis2 = sp.solve([sp.Eq(p + q, 6), sp.Eq(q - p, -4)], [p, q], dict=True)
V.ok(sis2 == [{p: 5, q: 1}] and all(sol_[p] + sol_[q] == 6 for sol_ in sis + sis2)
     and sorted([sis[0][p], sis[0][q]]) == sorted([sis2[0][p], sis2[0][q]]),
     "inversa (2): q − p = −4 da p = 5, q = 1, los mismos extremos en otro orden: una sola cuerda",
     en=("respuestas:inversa", "Es la única: con $p < q$"))
V.ok(6 * 7 - 9 == 33 != 49 == 7**2 and f.subs(x, 7) == 49 and sp.expand(6 * (x - 3) + 9).subs(x, 7) == 33,
     "inversa, «Si se obtuvo B(7, 33)»: la tangente en x = 3 es y = 6x − 9, que vale 33 en x = 7; la parábola vale 49")
V.ok({(sol_[p], sol_[p]**2) for sol_ in sis} | {(sol_[q], sol_[q]**2) for sol_ in sis}
     == {(sol_[p], sol_[p]**2) for sol_ in sis2} | {(sol_[q], sol_[q]**2) for sol_ in sis2} == {(1, 1), (5, 25)},
     "inversa, «Si se obtuvo dos cuerdas»: los pares de abscisas (1, 5) y (5, 1) dan los mismos extremos (1, 1) y (5, 25): la misma cuerda")
V.ok(oficiales_con_clave([7, 49]) == [] and oficiales_con_clave([1, 1, 5, 25]) == []
     and oficiales_con_clave([1, 5]) == [] and oficiales_con_clave([1, 1, 7, 49]) == [] and oficiales_con_casilla(49) == [],
     "inversa: las respuestas (B(7, 49); cuerda de extremos (1, 1) y (5, 25)) no son la clave de ningún oficial")


V.fin()
