"""Verificación de MEXT 2018 · Sección 1 · Pregunta 3 (B2018-1-3).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones.
Sin figuras (álgebra). Citas a otros problemas, contra enunciado y clave: MEXT 2015 · Sección 3,
2006 · Sección 1 · Pregunta 2 y 2023 · Sección 2.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a, b, c, k, p, q, r, S = V.simbolos("x a b c k p q r S")
probs = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def doble_en(P, c0):
    """c0 es raíz doble de P: (x − c0)² divide a P (resto nulo)."""
    return sp.rem(sp.Poly(P, x), sp.Poly((x - c0)**2, x)).is_zero


def mult(P, c0):
    """Multiplicidad de c0 como raíz de P."""
    return sp.roots(sp.Poly(P, x)).get(c0, 0)


def ruffini(coefs, c0):
    """División sintética entre x − c0: devuelve (coeficientes del cociente, resto)."""
    acum, salida = 0, []
    for cf in coefs:
        acum = cf + acum * c0
        salida.append(acum)
    return salida[:-1], salida[-1]


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
P = x**4 + a * x**3 + a * x**2 + b * x - 6
V.ok(sp.expand(P.subs(x, 1)) == 2 * a + b - 5 and sp.expand(sp.diff(P, x).subs(x, 1)) == 5 * a + b + 4,
     "P(1) = 2a + b − 5 y P'(1) = 5a + b + 4",
     en=[("solucion", "\\Ini{P(1)}{= 1 + a + a + b - 6}"), ("solucion", "\\Ini{P'(1)}{= 4 + 3a + 2a + b}")])
V.ok(sp.diff(P, x) == 4 * x**3 + 3 * a * x**2 + 2 * a * x + b, "P'(x) = 4x³ + 3ax² + 2ax + b",
     en=("solucion", "$P'(x) = 4x^3 + 3ax^2 + 2ax + b$"))
sol = sp.solve([P.subs(x, 1), sp.diff(P, x).subs(x, 1)], [a, b], dict=True)
V.ok(sol == [{a: -3, b: 11}], "el sistema P(1) = 0, P'(1) = 0 tiene solución única a = −3, b = 11",
     en=[("solucion", "Restando la primera ecuación de la segunda"), ("solucion", "$b = 5 - 2a = 5 + 6 = 11$")])
V.confirmar("solucion", "a", sol[0][a])
V.confirmar("solucion", "b", sol[0][b])
Pf = sp.expand(P.subs(sol[0]))
V.ok(Pf == x**4 - 3 * x**3 - 3 * x**2 + 11 * x - 6 and sp.expand((x - 1)**2 * (x**2 - x - 6)) == Pf
     and sp.expand((x - 1)**2 * (x - 3) * (x + 2)) == Pf and mult(Pf, 1) == 2,
     "comprobación: P = x⁴ − 3x³ − 3x² + 11x − 6 = (x − 1)²(x² − x − 6) = (x − 1)²(x − 3)(x + 2)",
     en=[("solucion", "Comprobación con la regla de Ruffini"), ("solucion", "$x^2 - x - 6 = (x - 3)(x + 2)$")])
# El cociente x² − x − 6 sale de dos divisiones de Ruffini entre x − 1, ambas con resto 0
q1, r1 = ruffini([1, -3, -3, 11, -6], 1)
q2, r2 = ruffini(q1, 1)
V.ok(q1 == [1, -2, -5, 6] and r1 == 0 and q2 == [1, -1, -6] and r2 == 0 and sp.Poly(q2, x).as_expr() == x**2 - x - 6
     and sp.expand((x - 1) * (x - 1) * (x**2 - x - 6) - Pf) == 0,
     "comprobación: Ruffini con 1 sobre 1, −3, −3, 11, −6 da 1, −2, −5, 6 (resto 0) y luego 1, −1, −6 (resto 0): P = (x − 1)²(x² − x − 6)",
     en=("solucion", "Comprobación con la regla de Ruffini"))
V.ok(sp.factor(x**2 - x - 6) == (x - 3) * (x + 2) and sorted(sp.roots(sp.Poly(Pf, x))) == [-2, 1, 3],
     "las demás raíces de P son 3 y −2")
# la condición es necesaria y suficiente: con a = −3, b = 11 el resto de dividir entre (x − 1)² es 0, y con otro par no
V.ok(doble_en(Pf, 1) and not doble_en(P.subs({a: -3, b: 10}), 1) and not doble_en(P.subs({a: -2, b: 11}), 1),
     "(x − 1)² divide a P solo con a = −3, b = 11 (contraejemplos: b = 10; a = −2)")
V.clave([sol[0][a], sol[0][b]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: P_k = x⁴ + ax³ + ax² + bx + k
Pk = x**4 + a * x**3 + a * x**2 + b * x + k
sk = sp.solve([Pk.subs(x, 1), sp.diff(Pk, x).subs(x, 1)], [a, b], dict=True)[0]
V.ok(sp.expand(Pk.subs(x, 1)) == 2 * a + b + 1 + k and sp.expand(sp.diff(Pk, x).subs(x, 1)) == 5 * a + b + 4,
     "generalización: P(1) = 2a + b + 1 + k; P'(1) = 5a + b + 4 no depende de k",
     en=[("solucion", "$P(1) = 2a + b + 1 + k = 0$"), ("solucion", "$P'(1) = 5a + b + 4 = 0$, de donde $5a + b = -4$")])
V.ok(sp.simplify(sk[a] - (k - 3) / 3) == 0 and sp.simplify(sk[b] - (1 - 5 * k / 3)) == 0,
     "generalización: a = (k − 3)/3 y b = 1 − 5k/3",
     en=[("solucion", "Restando: $3a = -4 + 1 + k = k - 3$"), ("solucion", "$b = -1 - k - 2a = 1 - 5k/3$")])
V.confirmar("solucion", "a", (k - 3) / 3)
V.confirmar("solucion", "b", 1 - 5 * k / 3)
V.ok(sk[a].subs(k, -6) == -3 and sk[b].subs(k, -6) == 11, "generalización: con k = −6 se obtiene a = −3, b = 11",
     en=("solucion", "Con $k = -6$: $a = -3$ y $b = 11$"))
V.ok(sp.Matrix([[2, 1], [5, 1]]).det() == -3, "generalización: el determinante del sistema es 2·1 − 1·5 = −3 ≠ 0",
     en=None)
V.ok(sp.expand(sp.diff(Pk, x).subs(x, 1) - sp.diff(P, x).subs(x, 1)) == 0,
     "generalización: P'(1) es la misma para todo k (el término independiente solo cambia la primera condición)")

# 2.2 La matemática detrás
Sf = sp.Function("S")
dd = sp.diff((x - 1)**2 * Sf(x), x)
V.ok(sp.simplify(dd - (x - 1) * (2 * Sf(x) + (x - 1) * sp.diff(Sf(x), x))) == 0,
     "si P = (x − 1)²S, entonces P' = (x − 1)(2S + (x − 1)S')")
pp, qq = V.simbolos("pp qq")
V.ok(sp.expand(sp.discriminant(x**3 + pp * x + qq, x) + 4 * pp**3 + 27 * qq**2) == 0
     and sp.discriminant(x**3 - 3 * x + 2, x) == 0 and sp.discriminant(x**3 - 3 * x - 2, x) == 0
     and sp.discriminant(x**3 - 3 * x + 1, x) != 0,
     "discriminante de x³ + px + q = −(4p³ + 27q²): nulo si y solo si hay raíz múltiple (ejemplos k = ±2 sí, k = 1 no)")
# Discriminante nulo ⇔ raíz múltiple, no exactamente doble; p = q = 0 da la raíz triple 0.
# Con discriminante nulo y p ≠ 0 la raíz múltiple es doble: q = 0 obliga a p = 0, y la raíz −3q/(2p) anula P'' = 6x solo si q = 0.
V.ok(sp.discriminant(x**3, x) == 0 and sp.roots(sp.Poly(x**3, x)) == {0: 3}
     and all(max(sp.roots(sp.Poly(x**3 + pv * x + qv, x)).values()) == 2
             for pv, qv in [(-3, 2), (-3, -2), (-12, 16), (-27, 54), (-sp.Rational(3, 4), sp.Rational(1, 4))])
     and all(sp.expand(4 * pv**3 + 27 * qv**2) == 0 for pv, qv in [(-3, 2), (-3, -2), (-12, 16), (-27, 54), (-sp.Rational(3, 4), sp.Rational(1, 4))]),
     "discriminante nulo: raíz múltiple; con p = q = 0 es triple (x³) y con p ≠ 0 es doble (cinco ejemplos con 4p³ + 27q² = 0)")
V.ok(sp.diff(x**4, x, 2).subs(x, 1) == 12 and sp.diff(P, x, 2).subs(x, 1) == 12 + 8 * a
     and sp.diff((x - 1)**3, x, 2).subs(x, 1) == 0,
     "raíz triple: una condición más, P''(1) = 0 (para P, P''(1) = 12 + 8a)")
# «Tres condiciones sobredeterminan, la raíz nunca es triple» es falso en general
# (con k = −3/2 sí hay raíz triple): con k = −6, a = −3 ya fija P''(1) = −12 ≠ 0, y solo k = −3/2 admite raíz triple.
d2P1 = sp.expand(sp.diff(P, x, 2).subs(x, 1))
V.ok(d2P1 == 12 + 8 * a and sp.diff(P, x, 2).subs({x: 1, a: -3, b: 11}) == -12 and mult(Pf, 1) == 2
     and sp.solve([P.subs(x, 1), sp.diff(P, x).subs(x, 1), sp.diff(P, x, 2).subs(x, 1)], [a, b], dict=True) == [],
     "raíz triple: con k = −6, a = −3 fija P''(1) = 12 + 8a = −12 ≠ 0 (raíz exactamente doble) y P(1) = P'(1) = P''(1) = 0 no tiene solución en (a, b)",
     en=None)  # prosa de la Discusión, «La matemática detrás» (no es un renglón \F)
k_triple = sp.solve(sp.Eq(sk[a], sp.Rational(-3, 2)), k)
Pk32 = sp.expand(Pk.subs(k, sp.Rational(-3, 2)).subs({a: sk[a].subs(k, sp.Rational(-3, 2)), b: sk[b].subs(k, sp.Rational(-3, 2))}))
V.ok(k_triple == [sp.Rational(-3, 2)] and sk[a].subs(k, sp.Rational(-3, 2)) == sp.Rational(-3, 2)
     and Pk32 == sp.expand((x - 1)**3 * (x + sp.Rational(3, 2))) and mult(Pk32, 1) == 3,
     "raíz triple: con término independiente k, a = (k − 3)/3 = −3/2 obliga a k = −3/2, y entonces P = (x − 1)³(x + 3/2)",
     en=None)
con_triple = [kk for kk in [sp.Rational(n_, 2) for n_ in range(-24, 25)]
              if sp.solve([Pk.subs(k, kk).subs(x, 1), sp.diff(Pk.subs(k, kk), x).subs(x, 1), sp.diff(Pk.subs(k, kk), x, 2).subs(x, 1)], [a, b], dict=True)]
V.ok(con_triple == [sp.Rational(-3, 2)],
     "raíz triple: entre k = −12, −11.5, …, 12 solo k = −3/2 admite (a, b) con P(1) = P'(1) = P''(1) = 0", en=None)

# Citas de «La matemática detrás»
a15, b15 = V.simbolos("a15 b15")
f15 = x**3 - 4 * x**2 + a15 * x + b15
p15 = probs["B2015-3"]
V.ok(r"tangent to the \(x\)-axis at \(x = 3\)" in p15["enunciado"]
     and sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [a15, b15], dict=True) == [{a15: -3, b15: 18}]
     and "-3" in p15["respuesta_oficial"] and "18" in p15["respuesta_oficial"],
     "cita: MEXT 2015 · Sección 3, tangencia al eje x en x = 3: f(3) = f'(3) = 0 da a = −3, b = 18 (clave oficial)",
     en=None)
a06, = V.simbolos("a06")
p06 = probs["B2006-1-2"]
V.ok("tangent to the graph of the function" in p06["enunciado"] and "x^2 + ax + 1" in p06["enunciado"]
     and sorted(sp.solve(sp.discriminant(x**2 + a06 * x + 1, x), a06)) == [-2, 2]
     and "2" in p06["respuesta_oficial"] and "-2" in p06["respuesta_oficial"],
     "cita: MEXT 2006 · Sección 1 · Pregunta 2, tangencia de x² + ax + 1 al eje x: discriminante a² − 4 = 0, a = ±2 (clave oficial)",
     en=None)
f23 = sp.Rational(1, 3) * x**3 - 2 * x**2 + 3 * x - sp.Rational(4, 3)
p23 = probs["B2023-2"]
V.ok("\\dfrac{1}{3}x^{3} - 2x^{2} + 3x - \\dfrac{4}{3}" in p23["enunciado"]
     and sp.expand(f23 - sp.Rational(1, 3) * (x - 1)**2 * (x - 4)) == 0
     and sp.factor(sp.diff(f23, x)) == (x - 1) * (x - 3) and sp.diff(f23, x).subs(x, 1) == 0 and mult(f23, 1) == 2,
     "cita: MEXT 2023 · Sección 2, f = (1/3)(x − 1)²(x − 4) con la raíz doble 1, y f' = (x − 1)(x − 3) se anula en 1 (clave oficial ① 1, ② 4, ⑦ 1, ⑧ 3)",
     en=None)

# 2.3 Método directo y método general
V.ok(sp.expand(P.subs(x, 1)) == 2 * a + b - 5 and sp.expand(sp.diff(P, x).subs(x, 1)) == 5 * a + b + 4,
     "método directo: P(1) = 2a + b − 5 y P'(1) = 5a + b + 4",
     en=("solucion", "\\M{P(1) = 2a + b - 5 = 0,\\quad P'(1) = 5a + b + 4 = 0}"))
V.ok(sp.solve([2 * a + b - 5, 5 * a + b + 4], [a, b], dict=True) == [{a: -3, b: 11}],
     "método directo: a = −3, b = 11", en=("solucion", "\\M{a = -3,\\quad b = 11}"))
G = sp.expand((x - 1)**2 * (x**2 + p * x + q))
V.ok(sp.expand((x - 1)**2 - (x**2 - 2 * x + 1)) == 0
     and sp.expand(G - (x**4 + (p - 2) * x**3 + (q - 2 * p + 1) * x**2 + (p - 2 * q) * x + q)) == 0,
     "método general: (x − 1)²(x² + px + q) = x⁴ + (p − 2)x³ + (q − 2p + 1)x² + (p − 2q)x + q",
     en=[("solucion", "\\Ini{(x - 1)^2(x^2 + px + q)}"), ("solucion", "Coeficientes del producto: de $x^3$")])
mg = sp.solve([G.coeff(x, 3) - a, G.coeff(x, 2) - a, G.coeff(x, 1) - b, G.coeff(x, 0) + 6], [a, b, p, q], dict=True)
V.ok(mg == [{a: -3, b: 11, p: -1, q: -6}] and sp.solve(sp.Eq(p - 2, -5 - 2 * p), p) == [-1],
     "método general: q = −6, p − 2 = −5 − 2p ⇒ p = −1, a = −3, b = p − 2q = 11",
     en=[("solucion", "Término independiente: $q = -6$"), ("solucion", "Coeficientes de $x^3$ y $x^2$"),
         ("solucion", "$b = p - 2q = -1 + 12 = 11$")])
V.confirmar("solucion", "p", -1)
V.confirmar("solucion", "q", -6)

# =============================================================================================
# 3. Trampa (error real: olvidar el término 2ax al derivar; comprobación independiente con Ruffini)
# =============================================================================================
P_mal = sp.expand(4 * x**3 + 3 * a * x**2 + b)       # derivada sin el término 2ax
mal = sp.solve([2 * a + b - 5, P_mal.subs(x, 1)], [a, b], dict=True)
V.ok(P_mal.subs(x, 1) == 4 + 3 * a + b and sp.diff(P, x) - P_mal == 2 * a * x and mal == [{a: -9, b: 23}],
     "Trampa: P'(x) sin el término 2ax da P'(1) = 4 + 3a + b; con 2a + b = 5 resulta a = −9, b = 23",
     en=None)
V.ok(sp.diff(P, x).subs(x, 1) == 5 * a + b + 4 == 4 + 3 * a + 2 * a + b and sp.diff(P, x).subs({x: 1, a: -9, b: 23}) == -18
     and 4 - 45 + 23 == -18,
     "Trampa, dónde está el error: a multiplica a x³ y a x²; con a = −9, b = 23, P'(1) = 4 − 45 + 23 = −18 ≠ 0",
     en=None)
q1m, r1m = ruffini([1, -9, -9, 23, -6], 1)
q2m, r2m = ruffini(q1m, 1)
V.ok(q1m == [1, -8, -17, 6] and r1m == 0 and q2m == [1, -7, -24] and r2m == -18 == sp.diff(P, x).subs({x: 1, a: -9, b: 23})
     and not doble_en(P.subs({a: -9, b: 23}), 1) and mult(sp.expand(P.subs({a: -9, b: 23})), 1) == 1,
     "Trampa, comprobación: Ruffini sobre 1, −9, −9, 23, −6 da 1, −8, −17, 6 (resto 0) y luego 1, −7, −24 (resto −18 ≠ 0): 1 es raíz simple "
     "(el segundo resto es P'(1))",
     en=None)

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela
Pg = x**4 + a * x**3 + b * x**2 - 4 * x + 4
sg = sp.solve([Pg.subs(x, 2), sp.diff(Pg, x).subs(x, 2)], [a, b], dict=True)
V.ok(sg == [{a: -4, b: 5}], "gemela: P(2) = 0 y P'(2) = 0 dan a = −4, b = 5 (única)")
V.ok(sp.expand(Pg.subs(x, 2)) == 8 * a + 4 * b + 12 and sp.expand(sp.diff(Pg, x).subs(x, 2)) == 12 * a + 4 * b + 28
     and sp.diff(Pg, x) == 4 * x**3 + 3 * a * x**2 + 2 * b * x - 4,
     "gemela: P(2) = 8a + 4b + 12; P'(x) = 4x³ + 3ax² + 2bx − 4; P'(2) = 12a + 4b + 28",
     en=[("respuestas", "\\Ini{P(2)}{= 16 + 8a + 4b - 8 + 4}"), ("respuestas", "$P'(x) = 4x^3 + 3ax^2 + 2bx - 4$"),
         ("respuestas", "\\Ini{P'(2)}{= 32 + 12a + 4b - 4}")])
V.ok(sp.solve([2 * a + b + 3, 3 * a + b + 7], [a, b], dict=True) == [{a: -4, b: 5}],
     "gemela: 2a + b = −3 y 3a + b = −7 dan a = −4, b = 5",
     en=("respuestas", "Restando: $a = -7 - (-3) = -4$"))
V.confirmar("respuestas", "a", -4)
V.confirmar("respuestas", "b", 5)
Pgf = sp.expand(Pg.subs(sg[0]))
V.ok(Pgf == x**4 - 4 * x**3 + 5 * x**2 - 4 * x + 4 and sp.expand((x - 2)**2 * (x**2 + 1)) == Pgf and mult(Pgf, 2) == 2,
     "gemela: P = x⁴ − 4x³ + 5x² − 4x + 4 = (x − 2)²(x² + 1)",
     en=("respuestas", "$P(x) = x^4 - 4x^3 + 5x^2 - 4x + 4 = (x - 2)^2(x^2 + 1)$"))
mal_g = sp.solve([Pg.subs(x, 2), Pg.subs(x, -2)], [a, b], dict=True)
V.ok(mal_g == [{a: 1, b: -5}] and sp.diff(Pg, x).subs({x: 2, a: 1, b: -5}) == 20,
     "gemela, «Si se obtuvo»: P(2) = P(−2) = 0 da a = 1, b = −5, y P'(2) = 12 − 20 + 28 = 20 ≠ 0")
V.ok((sg[0][a], sg[0][b]) != (-3, 11), "gemela: la respuesta no coincide con la del oficial (−3, 11)")

# Variación: x³ − 3x + k
Pv = x**3 - 3 * x + k
V.ok(sp.solve(sp.diff(Pv, x), x) == [-1, 1], "variación: P' = 3x² − 3 = 0 ⇒ c = ±1",
     en=("respuestas", "$P'(x) = 3x^2 - 3 = 0$"))
V.ok(sp.expand(Pv.subs({x: 1})) == k - 2 and sp.expand(Pv.subs({x: -1})) == k + 2,
     "variación: P(1) = k − 2 y P(−1) = k + 2",
     en=[("respuestas", "Si $c = 1$: $P(1) = 1 - 3 + k = k - 2 = 0$"), ("respuestas", "Si $c = -1$: $P(-1) = -1 + 3 + k = k + 2 = 0$")])
V.ok(sorted(sp.solve(sp.discriminant(Pv, x), k)) == [-2, 2] and sp.expand(4 * (-3)**3 + 27 * k**2) == 27 * k**2 - 108
     and sp.discriminant(x**3 + p * x + q, x) == -4 * p**3 - 27 * q**2 and sorted(sp.solve(27 * k**2 - 108, k)) == [-2, 2],
     "variación: el discriminante se anula solo con k = ±2: 4p³ + 27q² con p = −3, q = k es 27k² − 108 = 0",
     en=("respuestas", "Con el discriminante de $x^3 + px + q$"))
V.confirmar("respuestas", "k", 2)
V.confirmar("respuestas", "k", -2)
for kv, cd, ot in [(2, 1, -2), (-2, -1, 2)]:
    Pc = sp.expand(Pv.subs(k, kv))
    V.ok(mult(Pc, cd) == 2 and mult(Pc, ot) == 1 and cd + cd + ot == 0 and sp.expand((x - cd)**2 * (x - ot)) == Pc,
         f"variación: con k = {kv}, P = (x − ({cd}))²(x − ({ot})): raíz doble {cd}, simple {ot}; suma de raíces 0")
V.ok(sp.expand((x - 1)**2 * (x + 2)) == x**3 - 3 * x + 2 and sp.expand((x + 1)**2 * (x - 2)) == x**3 - 3 * x - 2,
     "variación: x³ − 3x + 2 = (x − 1)²(x + 2) y x³ − 3x − 2 = (x + 1)²(x − 2)",
     en=[("respuestas", "$P(x) = x^3 - 3x + 2 = (x - 1)^2(x + 2)$"), ("respuestas", "$P(x) = x^3 - 3x - 2 = (x + 1)^2(x - 2)$")])
V.ok(sp.solve(1 + 1 + r, r) == [-2] and sp.solve(-1 - 1 + r, r) == [2],
     "variación: suma de raíces 0 ⇒ la otra raíz es −2 (c = 1) o 2 (c = −1)",
     en=[("respuestas", "Suma de raíces $1 + 1 + r = 0$"), ("respuestas", "Suma de raíces $-1 - 1 + r = 0$")])
V.ok(sp.solve(x**2 - 1, x) == [-1, 1] and sp.expand(Pv.subs(k, 2).subs(x, 1)) == 0 and sp.expand(Pv.subs(k, 2).subs(x, -1)) != 0,
     "variación, «Si se obtuvo solo k = 2»: x² = 1 tiene dos soluciones y c = −1 da otro valor, k = −2",
     en=("respuestas", "de donde $x^2 = 1$ y $c = 1$ o $c = -1$"))

# Transferencia
f = x**3 + a * x**2 + b * x + c
st = sp.solve([f.subs(x, 0) - 3, f.subs(x, -1), sp.diff(f, x).subs(x, -1)], [a, b, c], dict=True)
V.ok(st == [{a: 5, b: 7, c: 3}], "transferencia: f(0) = 3, f(−1) = 0 y f'(−1) = 0 dan a = 5, b = 7, c = 3 (únicos)")
V.ok(f.subs(x, 0) == c and sp.expand(f.subs({c: 3}).subs(x, -1)) == a - b + 2 and sp.diff(f, x) == 3 * x**2 + 2 * a * x + b
     and sp.expand(sp.diff(f, x).subs(x, -1)) == 3 - 2 * a + b,
     "transferencia: f(0) = c; f(−1) = a − b + 2 (con c = 3); f'(x) = 3x² + 2ax + b; f'(−1) = 3 − 2a + b",
     en=[("respuestas", "$f(0) = c = 3$"), ("respuestas", "\\Sig{= a - b + 2 = 0}"), ("respuestas", "$f'(x) = 3x^2 + 2ax + b$"),
         ("respuestas", "\\Ini{f'(-1)}{= 3 - 2a + b}"), ("respuestas", "\\Sig{= 0}")])
V.ok(sp.solve([a - b + 2, 2 * a - b - 3], [a, b], dict=True) == [{a: 5, b: 7}],
     "transferencia: a − b = −2 y 2a − b = 3 dan a = 5, b = 7",
     en=("respuestas", "Restando: $a = 3 - (-2) = 5$"))
V.confirmar("respuestas", "a", 5)
V.confirmar("respuestas", "b", 7)
V.confirmar("respuestas", "c", 3)
ff = sp.expand(f.subs(st[0]))
V.ok(ff == x**3 + 5 * x**2 + 7 * x + 3 and sp.expand((x + 1)**2 * (x + 3)) == ff and mult(ff, -1) == 2,
     "transferencia: f = x³ + 5x² + 7x + 3 = (x + 1)²(x + 3)",
     en=("respuestas", "$f(x) = x^3 + 5x^2 + 7x + 3 = (x + 1)^2(x + 3)$"))
V.ok(sp.solve(-1 - 1 + r + 5, r) == [-3] and ff.subs(x, -3) == 0 and sorted(sp.roots(sp.Poly(ff, x))) == [-3, -1],
     "transferencia: tercera raíz r = −3 (suma de raíces −a = −5) y f(−3) = 0",
     en=[("respuestas", "Tercera raíz $r$: $-1 - 1 + r = -a = -5$"), ("respuestas", "$f(-3) = 0$")])
# Vía más corta con la forma factorizada f = (x + 1)²(x − r), f(0) = −r = 3
rr3 = sp.solve(sp.expand((x + 1)**2 * (x - r)).subs(x, 0) - 3, r)
V.ok(rr3 == [-3] and sp.expand((x + 1)**2 * (x - r)).subs(x, 0) == -r and sp.expand((x + 1)**2 * (x - rr3[0]) - ff) == 0
     and sp.Poly(ff, x).LC() == 1 and mult(ff, -1) == 2,
     "transferencia, otra vía: f mónico con raíz doble −1 es (x + 1)²(x − r), f(0) = −r = 3 ⇒ r = −3",
     en=("respuestas", "Otra vía, más corta"))
V.ok(sp.expand((x + 1)**2 * (x + 3)) == x**3 + 5 * x**2 + 7 * x + 3 and sp.Poly(sp.expand((x + 1)**2 * (x + 3)), x).all_coeffs() == [1, 5, 7, 3],
     "transferencia, otra vía: (x + 1)²(x + 3) = x³ + 5x² + 7x + 3, de donde a = 5, b = 7, c = 3",
     en=("respuestas", "$(x + 1)^2(x + 3) = x^3 + 5x^2 + 7x + 3$"))
V.ok(ff.subs(x, 1) == 16 and ff.subs(x, -1) == 0 and -5 - 2 * (-1) == -3,
     "transferencia, «Si se obtuvo (−1, 0)»: es el punto de tangencia (dato); la tercera raíz es −a − 2(−1) = −3",
     en=None)
V.ok(all(s_ != (-3, 11, -6) for s_ in [(5, 7, 3)]), "prácticas: ninguna respuesta coincide con la del oficial")



# ---------------------------------------------------------------------------------------------
# Prácticas adicionales (d combinada, e inversa)
# ---------------------------------------------------------------------------------------------
def coincide_con_alguna_clave(valores):
    """Devuelve el id del oficial cuya clave (casilla por casilla) coincide con valores, o None."""
    for fila in probs.values():
        claves = [s.strip() for s in fila["clave"].split(" | ")]
        if len(claves) == len(valores) and all(V._coincide(v, o) for v, o in zip(valores, claves)):
            return fila["id"]
    return None


# --- d · Combinada: divisibilidad por (x − 1)² (ALG.RESTO) y signo del producto (CUA.DESIG)
Pc = x**4 + 2 * x**3 + a * x**2 + b * x + 3
sc = sp.solve([Pc.subs(x, 1), sp.diff(Pc, x).subs(x, 1)], [a, b], dict=True)
V.ok(sc == [{a: -4, b: -2}], "combinada: P(1) = 0 y P'(1) = 0 dan a = −4, b = −2 (únicas)")
V.ok(sp.expand(Pc.subs(x, 1)) == a + b + 6 and sp.diff(Pc, x) == 4 * x**3 + 6 * x**2 + 2 * a * x + b
     and sp.expand(sp.diff(Pc, x).subs(x, 1)) == 2 * a + b + 10,
     "combinada: P(1) = a + b + 6; P'(x) = 4x³ + 6x² + 2ax + b; P'(1) = 2a + b + 10",
     en=[("respuestas:combinada", r"\Ini{P(1)}{= 1 + 2 + a + b + 3}"), ("respuestas:combinada", r"\Sig{= a + b + 6 = 0}"),
         ("respuestas:combinada", r"$P'(x) = 4x^3 + 6x^2 + 2ax + b$"), ("respuestas:combinada", r"\Ini{P'(1)}{= 4 + 6 + 2a + b}"),
         ("respuestas:combinada", r"\Sig{= 2a + b + 10 = 0}")])
V.ok(sp.solve([a + b + 6, 2 * a + b + 10], [a, b], dict=True) == [{a: -4, b: -2}] and sp.expand((2 * a + b + 10) - (a + b + 6)) == a + 4
     and -10 - (-6) == -4 and -6 - (-4) == -2,
     "combinada: (2a + b + 10) − (a + b + 6) = a + 4 = 0 da a = −4 y b = −6 − a = −2",
     en=("respuestas:combinada", "Restando la primera ecuación de la segunda"))
V.confirmar("respuestas:combinada", "a", -4)
V.confirmar("respuestas:combinada", "b", -2)
Pcf = sp.expand(Pc.subs(sc[0]))
q1c, r1c = ruffini([1, 2, -4, -2, 3], 1)
q2c, r2c = ruffini(q1c, 1)
V.ok(Pcf == x**4 + 2 * x**3 - 4 * x**2 - 2 * x + 3 and q1c == [1, 3, -1, -3] and r1c == 0 and q2c == [1, 4, 3] and r2c == 0
     and doble_en(Pcf, 1) and mult(Pcf, 1) == 2,
     "combinada: Ruffini con 1 sobre 1, 2, −4, −2, 3 da 1, 3, −1, −3 y luego 1, 4, 3, con restos 0 y 0",
     en=("respuestas:combinada", "Ruffini con $1$ sobre"))
V.ok(sp.expand((x - 1)**2 * (x**2 + 4 * x + 3)) == Pcf and sp.expand((x - 1)**2 * (x + 1) * (x + 3)) == Pcf
     and sp.factor(x**2 + 4 * x + 3) == (x + 1) * (x + 3) and sorted(sp.roots(sp.Poly(Pcf, x))) == [-3, -1, 1],
     "combinada: P = (x − 1)²(x² + 4x + 3) = (x − 1)²(x + 1)(x + 3)",
     en=("respuestas:combinada", r"$P(x) = (x - 1)^2(x^2 + 4x + 3)"))
R_ = sp.S.Reals
V.ok(sp.solveset((x - 1)**2 < 0, x, R_) == sp.S.EmptySet and sp.solveset((x - 1)**2 <= 0, x, R_) == sp.FiniteSet(1)
     and sp.solveset(Pcf > 0, x, R_) == sp.Intersection(sp.solveset((x - 1)**2 > 0, x, R_), sp.solveset((x + 1) * (x + 3) > 0, x, R_)),
     "combinada: (x − 1)² ≥ 0 y vale 0 solo en x = 1; P > 0 ⇔ x ≠ 1 y (x + 1)(x + 3) > 0",
     en=("respuestas:combinada", r"$(x - 1)^2 \ge 0$ y vale $0$ solo en $x = 1$"))
V.ok(sp.solveset((x + 1) * (x + 3) > 0, x, R_) == sp.Union(sp.Interval.open(-sp.oo, -3), sp.Interval.open(-1, sp.oo))
     and sp.Poly((x + 1) * (x + 3), x).LC() > 0,
     "combinada: (x + 1)(x + 3) > 0 ⇔ x < −3 o x > −1 (parábola abierta hacia arriba)",
     en=("respuestas:combinada", r"$(x + 1)(x + 3) > 0$ si y solo si $x < -3$ o $x > -1$"))
conj_c = sp.Union(sp.Interval.open(-sp.oo, -3), sp.Interval.open(-1, 1), sp.Interval.open(1, sp.oo))
V.ok(sp.solveset(Pcf > 0, x, R_) == conj_c and Pcf.subs(x, 1) == 0 and sp.S(1) in sp.Interval.open(-1, sp.oo),
     "combinada: P(x) > 0 ⇔ x < −3, −1 < x < 1 o x > 1 (el 1 está en x > −1 y P(1) = 0)",
     en=("respuestas:combinada", "Quitando $x = 1$"))
V.ok([Pcf.subs(x, t) for t in (-4, -2, 0, 1, 2)] == [75, -9, 3, 0, 15]
     and [sp.sign(Pcf.subs(x, t)) for t in (-4, -2, 0, 1, 2)] == [1, -1, 1, 0, 1]
     and [t in conj_c for t in (-4, -2, 0, 1, 2)] == [True, False, True, False, True],
     "combinada: P(−4) = 75, P(−2) = −9, P(0) = 3, P(1) = 0, P(2) = 15: los signos coinciden con el conjunto hallado",
     en=("respuestas:combinada", "Comprobación: $P(-4) = 75$"))
# la propiedad: solo con a = 2, b = −2 es divisible por (x − 1)²; otros pares, no
V.ok(doble_en(Pcf, 1) and not doble_en(Pc.subs({a: -4, b: -3}), 1) and not doble_en(Pc.subs({a: -3, b: -2}), 1),
     "combinada: (x − 1)² divide a P solo con a = −4, b = −2 (contraejemplos: b = −3; a = −3)")
# Si se obtuvo: resolver solo la cuadrática deja x = 1 dentro, y P(1) = 0 no cumple P > 0
V.ok(sp.S(1) in sp.solveset((x + 1) * (x + 3) > 0, x, R_) and Pcf.subs(x, 1) == 0,
     "combinada, «Si se obtuvo x < −3 o x > −1»: incluye x = 1, donde P(1) = 0 no cumple P > 0")
# usa de verdad los dos sub-temas: la raíz doble decide si x = 1 está o no en el conjunto
V.ok(sp.solveset((x + 1) * (x + 3) > 0, x, R_) != sp.solveset(Pcf > 0, x, R_)
     and sp.solveset(Pcf >= 0, x, R_) == sp.Union(sp.Interval(-sp.oo, -3), sp.Interval(-1, sp.oo)),
     "combinada: la raíz doble importa (P > 0 excluye x = 1; P ≥ 0 lo incluye)")
V.ok(coincide_con_alguna_clave([sc[0][a], sc[0][b]]) is None and (sc[0][a], sc[0][b]) not in [(-3, 11), (-4, 5)],
     "combinada: la respuesta (a, b) = (−4, −2) no coincide con la clave de ningún oficial ni con la gemela")

# --- e · Inversa: el resto de dividir entre (x − 1)² es 2x − 3
R_dado = 2 * x - 3
V.ok(R_dado.subs(x, 1) == -1 and sp.diff(R_dado, x) == 2,
     "inversa: R(1) = 2·1 − 3 = −1 y R'(x) = 2, de donde P(1) = −1 y P'(1) = 2",
     en=("respuestas:inversa", "$R(1) = 2 \\cdot 1 - 3 = -1$"))
V.ok(all(sp.expand(sp.rem(sp.Poly(Pp, x), sp.Poly((x - 1)**2, x)).as_expr()
                   - (sp.diff(Pp, x).subs(x, 1) * (x - 1) + Pp.subs(x, 1))) == 0
         for Pp in (x**5 - 2 * x**3 + 7, x**4 + 3 * x**2 - x, x**3 + x, P.subs({a: 1, b: 2}))),
     "inversa: el resto entre (x − 1)² es P(1) + P'(1)(x − 1) (comprobado con cuatro polinomios)",
     en=("respuestas:inversa", "es el resto de dividir entre $(x - 1)^2$"))
V.ok(sp.expand(P.subs(x, 1)) == 2 * a + b - 5 and sp.expand(P.subs(x, 1) + 1) == 2 * a + b - 4,
     "inversa: P(1) = 2a + b − 5 = −1 ⇔ 2a + b = 4",
     en=[("respuestas:inversa", r"\Ini{P(1)}{= 1 + a + a + b - 6}"), ("respuestas:inversa", r"\Sig{= 2a + b - 5 = -1}")])
V.ok(sp.diff(P, x) == 4 * x**3 + 3 * a * x**2 + 2 * a * x + b, "inversa: P'(x) = 4x³ + 3ax² + 2ax + b",
     en=("respuestas:inversa", "$P'(x) = 4x^3 + 3ax^2 + 2ax + b$"))
V.ok(sp.expand(sp.diff(P, x).subs(x, 1) - 2) == 5 * a + b + 2 and sp.expand(sp.diff(P, x).subs(x, 1)) == 5 * a + b + 4,
     "inversa: P'(1) = 5a + b + 4 = 2 ⇔ 5a + b = −2",
     en=[("respuestas:inversa", r"\Ini{P'(1)}{= 4 + 3a + 2a + b}"), ("respuestas:inversa", r"\Sig{= 5a + b + 4 = 2}")])
si = sp.solve([2 * a + b - 4, 5 * a + b + 2], [a, b], dict=True)
V.ok(si == [{a: -2, b: 8}], "inversa: 2a + b = 4 y 5a + b = −2 dan a = −2, b = 8 (únicos)",
     en=("respuestas:inversa", "Restando: $3a = -2 - 4 = -6$"))
V.confirmar("respuestas:inversa", "a", -2)
V.confirmar("respuestas:inversa", "b", 8)
Pi = sp.expand(P.subs(si[0]))
V.ok(Pi == x**4 - 2 * x**3 - 2 * x**2 + 8 * x - 6 and sp.expand((x - 1)**2 * (x**2 - 3) + 2 * x - 3) == Pi
     and sp.div(sp.Poly(Pi, x), sp.Poly((x - 1)**2, x)) == (sp.Poly(x**2 - 3, x), sp.Poly(2 * x - 3, x)),
     "inversa: P = x⁴ − 2x³ − 2x² + 8x − 6 = (x − 1)²(x² − 3) + (2x − 3): cociente x² − 3, resto 2x − 3",
     en=[("respuestas:inversa", r"\Ini[Comprobación:]{P(x)}{= x^4 - 2x^3 - 2x^2 + 8x - 6}"),
         ("respuestas:inversa", r"\Sig{= (x - 1)^2(x^2 - 3) + 2x - 3}")])
# unicidad: el sistema es el del problema (determinante −3 ≠ 0), y para todo resto ux + v hay un único par
u_, v_ = V.simbolos("u_ v_")
s_gen = sp.solve([P.subs(x, 1) - (u_ * 1 + v_), sp.diff(P, x).subs(x, 1) - u_], [a, b], dict=True)
V.ok(sp.Matrix([[2, 1], [5, 1]]).det() == -3 and len(s_gen) == 1
     and s_gen[0][a].subs({u_: 2, v_: -3}) == -2 and s_gen[0][b].subs({u_: 2, v_: -3}) == 8
     and s_gen[0][a].subs({u_: 0, v_: 0}) == -3 and s_gen[0][b].subs({u_: 0, v_: 0}) == 11,
     "inversa: determinante 2·1 − 1·5 = −3 ≠ 0; para cada resto ux + v hay un único (a, b); con resto 0 es el del problema (−3, 11)",
     en=None)
V.ok(sp.rem(sp.Poly(Pi, x), sp.Poly((x - 1)**2, x)).as_expr() == R_dado
     and sp.rem(sp.Poly(P.subs({a: -3, b: 11}), x), sp.Poly((x - 1)**2, x)).is_zero,
     "inversa: con (−2, 8) el resto es 2x − 3; con (−3, 11), el del problema, el resto es 0")
# Si se obtuvo: P(1) = −3 y P'(1) = 2 (se tomó el término independiente del resto como P(1))
mal_i = sp.solve([2 * a + b - 5 + 3, 5 * a + b + 4 - 2], [a, b], dict=True)
V.ok(mal_i == [{a: sp.Rational(-4, 3), b: sp.Rational(14, 3)}] and R_dado.subs(x, 1) == -1 and sp.diff(R_dado, x) == 2,
     "inversa, «Si se obtuvo a = −4/3, b = 14/3»: sale de P(1) = −3 (error) y P'(1) = 2; el resto vale −1 en x = 1")
V.ok(coincide_con_alguna_clave([si[0][a], si[0][b]]) is None and (si[0][a], si[0][b]) not in [(-3, 11), (-4, 5), (-4, -2)],
     "inversa: la respuesta (a, b) = (−2, 8) no coincide con la clave de ningún oficial ni con otra práctica")

V.fin()
