"""Verificación de R12 · MEXT 2022 · Sección 1 · Pregunta 6 (R2022-1-6), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (coeficientes de la expresión, las tres condiciones y la cota de la suma) y la
     clave consensuada de contenido/reconstrucciones/reconstrucciones.csv (V.clave), con el mínimo obtenido de
     dos formas independientes: la identidad con multiplicadores no negativos más un caso de igualdad, y una
     búsqueda exhaustiva sobre una caja de enteros;
  2. la confirmación de los multiplicadores (sistema lineal de los coeficientes) y del caso de igualdad;
  3. la Discusión (caracterización de las expresiones c1·a1 + … + c5·a5 con mínimo, vectores que conservan las
     condiciones, método general con condiciones independientes y su contraejemplo con condiciones dependientes,
     que, si son compatibles, tienen infinitas soluciones y, si no, ninguna,
     necesidad de cada condición, enteros frente a reales), la Trampa y «Lo que te llevas», con un
     contraejemplo por hipótesis;
  4. la práctica gemela, con los coeficientes y la cota leídos del enunciado impreso en practica.tex (y su forma
     comprobada): misma propiedad (c1 + c5 = c2 + c4 = 2c3 y c1 > c2 > c3 > 0), respuesta única y limpia,
     su solución y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2022-1-6/verificar.py      (código de salida 0 = verde)
"""
import itertools
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a1, a2, a3, a4, a5 = V.simbolos("a_1 a_2 a_3 a_4 a_5")
c1, c2, c3, c4, c5 = V.simbolos("c_1 c_2 c_3 c_4 c_5")
lam, mu, nu, k = V.simbolos("lambda mu nu k")
pp, qq, rr = V.simbolos("p q r")                # multiplicadores de H en la Generalización
A = (a1, a2, a3, a4, a5)

# ---------------------------------------------------------------------------------------------
# Datos del enunciado
# ---------------------------------------------------------------------------------------------
COEF = (5, 4, 3, 2, 1)                       # 5a1 + 4a2 + 3a3 + 2a4 + a5
COTA_SUMA = 10                               # a1 + a2 + a3 + a4 + a5 ≥ 10
S = sum(A)
F = sum(c * v for c, v in zip(COEF, A))
g = a1 - a5                                  # a1 ≥ a5
h = a1 + a2 - a4 - a5                        # a1 + a2 ≥ a4 + a5


def lineal(coef):
    return sum(c * v for c, v in zip(coef, A))


def multiplicadores(expr):
    """Resuelve expr = λS + μg + νh igualando los coeficientes de a1, …, a5 (lista vacía si no hay solución)."""
    resto = sp.expand(expr - (lam * S + mu * g + nu * h))
    ecs = [resto.coeff(v) for v in A]
    return sp.solve(ecs, [lam, mu, nu], dict=True)


def valor(coef, p):
    return sum(c * x for c, x in zip(coef, p))


def admisible(p, cota=COTA_SUMA):
    return p[0] >= p[4] and p[0] + p[1] >= p[3] + p[4] and sum(p) >= cota


# Caja de enteros para las búsquedas exhaustivas (vectorizada): cada variable en [−6, 14]
R = np.arange(-6, 15)
M = np.array(list(itertools.product(R, repeat=5)), dtype=np.int64)
SUMA = M.sum(axis=1)
COND1 = M[:, 0] >= M[:, 4]
COND2 = M[:, 0] + M[:, 1] >= M[:, 3] + M[:, 4]


def valores_caja(coef):
    return M @ np.array(coef, dtype=np.int64)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
V.exento("solucion", "Condiciones: $S \\ge 10$", "datos del enunciado, reescritos con todo en el primer miembro")
sol = multiplicadores(F)
V.ok(len(sol) == 1 and all(sol[0][z] >= 0 for z in (lam, mu, nu)),
     "el sistema de los cinco coeficientes tiene solución única (λ, μ, ν), con los tres no negativos",
     en=("solucion", "Se buscan constantes"))
L0, M0, N0 = sol[0][lam], sol[0][mu], sol[0][nu]
V.confirmar("solucion", "lambda", L0)
V.confirmar("solucion", "mu", M0)
V.confirmar("solucion", "nu", N0)
V.ok(sp.expand(F - (L0 * S + M0 * g + N0 * h)) == 0 and S.coeff(a3) == 1 and g.coeff(a3) == 0 and h.coeff(a3) == 0,
     "identidad F = λS + μ(a1 − a5) + ν(a1 + a2 − a4 − a5) con los valores hallados; a3 solo aparece en S",
     en=("solucion", "Coeficiente de $a_3$"))
cota = L0 * COTA_SUMA
# La cota vale para reales: se evalúa F en quintuplas racionales no enteras construidas para cumplir las tres
# condiciones (a5 = t, a1 = t + x, a4 = a1 + a2 − a5 − y, a3 fijado por S = 10 + s, con x, y, s ≥ 0).
rng_real = np.random.default_rng(1)
n_real, ok_real = 0, True
for _ in range(300):
    t, u, x, y, s = (sp.Rational(int(w), 7) for w in rng_real.integers(-40, 90, size=5))
    x, y, s = abs(x), abs(y), abs(s)
    q1, q5, q2 = t + x, t, u
    q4 = q1 + q2 - q5 - y
    q3 = COTA_SUMA + s - (q1 + q2 + q4 + q5)
    q = (q1, q2, q3, q4, q5)
    assert admisible(q), q
    n_real += not all(w.is_Integer for w in q)
    ok_real = ok_real and valor(COEF, q) >= cota
V.ok(ok_real and n_real > 250,
     f"F ≥ {cota} en 300 quintuplas racionales que cumplen las condiciones ({n_real} con alguna casilla no "
     "entera): la cota no depende de que las variables sean enteras",
     en=("solucion", "Los tres sumandos son $\\ge 0$: $F \\ge 30$"))
# Comprobación independiente de la cota: búsqueda exhaustiva en la caja
VF = valores_caja(COEF)
ADM = COND1 & COND2 & (SUMA >= COTA_SUMA)
min_caja = int(VF[ADM].min())
V.ok(min_caja == cota, f"búsqueda exhaustiva en [−6, 14]^5: el menor valor de F entre las quintuplas admisibles es "
     f"{min_caja}, igual a la cota",
     en=("solucion", "El valor mínimo es $30$"))
# Caso de igualdad: F = cota exactamente cuando las tres condiciones se cumplen con igualdad
IGUAL = (SUMA == COTA_SUMA) & (M[:, 0] == M[:, 4]) & (M[:, 0] + M[:, 1] == M[:, 3] + M[:, 4])
V.ok(np.array_equal(ADM & (VF == cota), IGUAL) and min(L0, M0, N0) > 0,
     "en la caja, las quintuplas admisibles con F = 30 son exactamente las de S = 10, a1 = a5 y a1 + a2 = a4 + a5 "
     "(los tres multiplicadores son positivos)",
     en=("solucion", "$F = 30$ exactamente cuando"))
V.ok(sp.solve([a1 - a5, a1 + a2 - a4 - a5], [a5, a4], dict=True) == [{a5: a1, a4: a2}],
     "con a1 = a5, la igualdad a1 + a2 = a4 + a5 da a2 = a4",
     en=("solucion", "la tercera igualdad da $a_2 = a_4$"))
P1, P2 = (2, 2, 2, 2, 2), (0, 0, 10, 0, 0)
V.ok(all(admisible(p) and sum(p) == COTA_SUMA and p[0] == p[4] and p[1] == p[3] and valor(COEF, p) == cota
         for p in (P1, P2)),
     "(2, 2, 2, 2, 2) y (0, 0, 10, 0, 0) son enteras, cumplen las tres igualdades y dan F = 30",
     en=[("solucion", "$(2, 2, 2, 2, 2)$: suma"), ("solucion", "$(0, 0, 10, 0, 0)$ también"),
         ("solucion", "El valor mínimo es $30$")])
minimo = cota
V.clave([minimo])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: H = c1a1 + … + c5a5 con las mismas condiciones
H = lineal((c1, c2, c3, c4, c5))
resto = sp.expand(H - (pp * S + qq * g + rr * h))
ecs = {v: resto.coeff(v) for v in A}
tres = sp.solve([ecs[a3], ecs[a2], ecs[a1]], [pp, rr, qq], dict=True)
V.ok(len(tres) == 1, "generalización: los coeficientes de a3, a2 y a1 determinan p, r y q (multiplicadores de H)")
Lg, Ng, Mg = tres[0][pp], tres[0][rr], tres[0][qq]
V.confirmar("solucion", "p", Lg)
V.confirmar("solucion", "r", Ng)
V.confirmar("solucion", "q", Mg)
r4 = sp.solve(ecs[a4].subs(tres[0]), c4)
r5 = sp.solve(ecs[a5].subs(tres[0]), c5)
V.ok(r4 == [2 * c3 - c2] and r5 == [2 * c3 - c1]
     and sp.expand((Lg - Ng) - (2 * c3 - c2)) == 0 and sp.expand((Lg - Mg - Ng) - (2 * c3 - c1)) == 0,
     "generalización: las ecuaciones de a4 y a5 piden c4 = p − r = 2c3 − c2 y c5 = p − q − r = 2c3 − c1",
     en=("solucion", "Las ecuaciones de $a_4$ y $a_5$ piden"))
# Equivalencia: las ecuaciones de a4 y a5 (con p, q y r ya sustituidos) y las igualdades c1 + c5 = 2c3 y
# c2 + c4 = 2c3 tienen, como sistemas en (c4, c5), la misma solución única, luego tienen las mismas soluciones.
sis_a45 = sp.solve([ecs[a4].subs(tres[0]), ecs[a5].subs(tres[0])], [c4, c5], dict=True)
sis_igu = sp.solve([c1 + c5 - 2 * c3, c2 + c4 - 2 * c3], [c4, c5], dict=True)
V.ok(len(sis_a45) == 1 and sis_a45 == sis_igu and sis_a45[0] == {c4: r4[0], c5: r5[0]},
     "generalización: las ecuaciones de a4 y a5 y las igualdades c1 + c5 = 2c3, c2 + c4 = 2c3 tienen la misma "
     "solución única en (c4, c5): equivalen a c1 + c5 = c2 + c4 = 2c3")
Hc = H.subs(sis_igu[0])
V.ok(sp.expand(Hc - COTA_SUMA * c3 - (Lg * (S - COTA_SUMA) + Mg * g + Ng * h)) == 0
     and Hc.subs(dict(zip(A, P2))) == COTA_SUMA * c3
     and all(e.subs(dict(zip(A, P2))) == 0 for e in (S - COTA_SUMA, g, h)),
     "generalización: con la identidad, H − 10c3 = p(S − 10) + q(a1 − a5) + r(a1 + a2 − a4 − a5), y en (0, 0, 10, 0, 0) "
     "las tres condiciones se dan con igualdad y H = 10c3",
     en=("solucion", "Si se cumplen y $p, q, r \\ge 0$"))


def cambios(vec):
    """Cambios de S, a1 − a5 y a1 + a2 − a4 − a5, y de H, al sumar vec."""
    sub = dict(zip(A, vec))
    return [e.subs(sub) for e in (S, g, h)], sp.expand(H.subs(sub))


d1, d2 = (1, 0, -2, 0, 1), (0, 1, -2, 1, 0)
(cs1, H1), (cs2, H2) = cambios(d1), cambios(d2)
V.ok(cs1 == [0, 0, 0] and cs2 == [0, 0, 0]
     and sp.expand(H1 - (c1 + c5 - 2 * c3)) == 0 and sp.expand(H2 - (c2 + c4 - 2 * c3)) == 0,
     "generalización: (1, 0, −2, 0, 1) y (0, 1, −2, 1, 0) no cambian S, a1 − a5 ni a1 + a2 − a4 − a5; H cambia en "
     "c1 + c5 − 2c3 y c2 + c4 − 2c3 por unidad de k (k de cualquier signo)",
     en=("solucion", "$k(1, 0, -2, 0, 1)$ y $k(0, 1, -2, 1, 0)$"))
d3, d4, d5 = (1, -1, 0, 0, 0), (0, 1, -1, 0, 0), (0, 0, 1, 0, 0)
(cs3, H3), (cs4, H4), (cs5, H5) = cambios(d3), cambios(d4), cambios(d5)
V.ok(cs3 == [0, 1, 0] and cs4 == [0, 0, 1] and cs5 == [1, 0, 0]
     and sp.expand(H3 - Mg) == 0 and sp.expand(H4 - Ng) == 0 and sp.expand(H5 - Lg) == 0,
     "generalización: (1, −1, 0, 0, 0), (0, 1, −1, 0, 0) y (0, 0, 1, 0, 0) aumentan en 1 una sola de las tres "
     "condiciones (k ≥ 0 las conserva) y H cambia en q, r y p por unidad de k",
     en=("solucion", "$k(1, -1, 0, 0, 0)$, $k(0, 1, -1, 0, 0)$"))
# «Si y solo si»: contraejemplos de cada condición, con descenso efectivo desde (0, 0, 10, 0, 0)
casos = {
    "c1 + c5 ≠ 2c3": ((5, 4, 3, 2, 2), d1, -1),
    "c2 + c4 ≠ 2c3": ((5, 4, 3, 3, 1), d2, -1),
    "q = c1 − c2 < 0": ((4, 5, 3, 1, 2), d3, 1),
    "r = c2 − c3 < 0": ((5, 2, 3, 4, 1), d4, 1),
    "p = c3 < 0": ((-1, -2, -3, -4, -5), d5, 1),
}
for nombre, (cf, vec, signo) in casos.items():
    sub = dict(zip((c1, c2, c3, c4, c5), cf))
    fallan = [n for n, falla in (("c1 + c5 ≠ 2c3", cf[0] + cf[4] != 2 * cf[2]), ("c2 + c4 ≠ 2c3", cf[1] + cf[3] != 2 * cf[2]),
                                 ("q = c1 − c2 < 0", Mg.subs(sub) < 0), ("r = c2 − c3 < 0", Ng.subs(sub) < 0),
                                 ("p = c3 < 0", Lg.subs(sub) < 0)) if falla]
    pts = [tuple(p0 + signo * kk * v for p0, v in zip(P2, vec)) for kk in range(0, 60)]
    vals = [valor(cf, p) for p in pts]
    V.ok(fallan == [nombre] and all(admisible(p) for p in pts) and all(vals[i + 1] < vals[i] for i in range(len(vals) - 1)),
         f"generalización, hipótesis «{nombre}»: con coeficientes {cf} se baja sin límite desde (0, 0, 10, 0, 0) "
         "por un vector que conserva las condiciones")
sub0 = dict(zip((c1, c2, c3, c4, c5), COEF))
V.ok(COEF[0] + COEF[4] == COEF[1] + COEF[3] == 2 * COEF[2] and COEF[0] >= COEF[1] >= COEF[2] >= 0
     and (Lg.subs(sub0), Mg.subs(sub0), Ng.subs(sub0)) == (L0, M0, N0) and COTA_SUMA * COEF[2] == minimo,
     f"generalización, caso del problema: con los coeficientes de F, c1 + c5 = c2 + c4 = 2c3, c1 ≥ c2 ≥ c3 ≥ 0, "
     f"(p, q, r) = (λ, μ, ν) = ({L0}, {M0}, {N0}) y el mínimo 10c3 = {COTA_SUMA * COEF[2]} coincide con el de la Solución")
# Comprobación independiente de la caracterización: con coeficientes que la cumplen, la búsqueda da 10c3
for cf in ((5, 4, 3, 2, 1), (7, 5, 4, 3, 1), (3, 3, 3, 3, 3), (6, 2, 2, 2, -2), (2, 1, 0, -1, -2)):
    V.ok(int(valores_caja(cf)[ADM].min()) == COTA_SUMA * cf[2],
         f"generalización: con coeficientes {cf}, que cumplen la caracterización, el mínimo en la caja es "
         f"10c3 = {COTA_SUMA * cf[2]}")

# 2.2 Método directo: mismos números que el caso del problema (cubierto arriba)
# Método general. (a) Las tres condiciones son independientes: la matriz de sus coeficientes tiene rango 3, de modo
# que los multiplicadores, si existen, son únicos.
GM = sp.Matrix([[e.coeff(v) for v in A] for e in (S, g, h)])
V.ok(GM.rank() == 3 and len(sol) == 1,
     "método general: la matriz de coeficientes de S, a1 − a5 y a1 + a2 − a4 − a5 tiene rango 3 (condiciones "
     "independientes) y los multiplicadores de F son únicos")
# (b) Con condiciones independientes, si el sistema no tiene solución o su única solución tiene un coeficiente
# negativo, existe un vector d que conserva las condiciones (G·d ≥ 0) y hace bajar la expresión (c·d < 0):
#   - sin solución: d = −(componente de c ortogonal a las filas de G), con G·d = 0 y c·d = −|d|² < 0;
#   - con m_j < 0: d con G·d = e_j (existe por el rango completo), y c·d = m·G·d = m_j < 0.
# Se comprueba con aritmética exacta en sistemas al azar de 3 condiciones independientes en 5 variables.
rng_mg = np.random.default_rng(6)
n_sin, n_neg, ok_mg = 0, 0, True
for _ in range(60):
    G = sp.Matrix(rng_mg.integers(-3, 4, size=(3, 5)).tolist())
    if G.rank() < 3:
        continue
    if rng_mg.integers(0, 2):                      # c en el espacio de filas, con algún multiplicador negativo
        m = sp.Matrix(rng_mg.integers(-3, 4, size=3).tolist())
        if min(m) >= 0:
            m[0] = -1 - abs(m[0])
        c = (m.T * G).T
        sols = sp.linsolve((G.T, c), list(sp.symbols("y0:3")))
        y = list(list(sols)[0])
        j = min(range(3), key=lambda i: y[i])
        d = G.T * (G * G.T).inv() * sp.Matrix([1 if i == j else 0 for i in range(3)])
        ok_mg &= len(sols) == 1 and y[j] < 0 and all(x >= 0 for x in G * d) and (c.T * d)[0] < 0
        n_neg += 1
    else:                                          # c al azar: casi siempre fuera del espacio de filas
        c = sp.Matrix(rng_mg.integers(-5, 6, size=5).tolist())
        if sp.linsolve((G.T, c), list(sp.symbols("y0:3"))) != sp.EmptySet:
            continue
        d = -(c - G.T * (G * G.T).inv() * G * c)
        ok_mg &= all(x == 0 for x in G * d) and (c.T * d)[0] < 0
        n_sin += 1
V.ok(ok_mg and n_sin >= 10 and n_neg >= 10,
     f"método general, condiciones independientes: sin solución ({n_sin} sistemas) o con un multiplicador negativo "
     f"({n_neg} sistemas), hay un vector que conserva las condiciones y hace bajar la expresión")
# (c) Contraejemplo de la hipótesis «independientes»: x ≥ 0 y 2x ≥ 0 (rango 1); E = x tiene infinitas
# representaciones, una con coeficiente negativo, 3·x − 1·(2x), y otra no negativa, 1·x + 0·(2x); el mínimo es 0
# y ningún vector conserva las condiciones y hace bajar E.
xx, m1, m2, dd = sp.symbols("x m1 m2 d", real=True)
rep = sp.linsolve([sp.Eq(m1 + 2 * m2, 1)], [m1, m2])
adm_x = sp.reduce_inequalities([xx >= 0, 2 * xx >= 0], xx).as_set()
sin_descenso = sp.reduce_inequalities([dd >= 0, 2 * dd >= 0, dd < 0], dd)
V.ok(sp.Matrix([[1], [2]]).rank() == 1 and len(rep.free_symbols) == 1
     and sp.expand(3 * xx - 1 * (2 * xx) - xx) == 0 and sp.expand(1 * xx + 0 * (2 * xx) - xx) == 0
     and sin_descenso == sp.false
     and adm_x == sp.Interval(0, sp.oo) and adm_x.inf == 0 and 0 in adm_x,
     "método general, contraejemplo con condiciones dependientes: con x ≥ 0 y 2x ≥ 0, x = 3·x − 1·(2x) tiene un "
     "coeficiente negativo, pero x = 1·x + 0·(2x) da la cota 0, que se alcanza en x = 0, y no hay vector de descenso")
# (d) Contraejemplo de la hipótesis «si el sistema tiene solución»: con las condiciones dependientes x ≥ 0 y 2x ≥ 0
# (variables x, y), la expresión y no es combinación de x y 2x: el sistema de los coeficientes no tiene solución.
yy = sp.Symbol("y", real=True)
cond_d = [xx, 2 * xx]
G_d = sp.Matrix([[cnd.coeff(v) for v in (xx, yy)] for cnd in cond_d])
c_d = sp.Matrix([yy.coeff(v) for v in (xx, yy)])
V.ok(G_d.rank() < len(cond_d) and sp.linsolve((G_d.T, c_d), [m1, m2]) == sp.EmptySet,
     "método general, condiciones dependientes con sistema incompatible: con x ≥ 0 y 2x ≥ 0, la expresión y no es "
     "combinación de las condiciones (el sistema de los coeficientes no tiene solución)")
# (e) Caso general: si el rango de la matriz de las condiciones es menor que su número, todo sistema compatible tiene
# un conjunto de soluciones de dimensión (número de condiciones − rango) > 0, es decir, infinitas soluciones.
rng_dep = np.random.default_rng(16)
n_dep, ok_dep = 0, True
ys = list(sp.symbols("y0:4"))
while n_dep < 25:
    filas = sp.Matrix(rng_dep.integers(-3, 4, size=(2, 5)).tolist())
    comb = sp.Matrix(rng_dep.integers(-2, 3, size=(2, 2)).tolist())
    G = filas.col_join(comb * filas)               # 4 condiciones en 5 variables, rango ≤ 2 < 4
    if G.rank() == 0:
        continue
    c = (sp.Matrix(rng_dep.integers(-3, 4, size=4).tolist()).T * G).T   # expresión compatible
    sols = sp.linsolve((G.T, c), ys)
    libres = set().union(*[sp.sympify(e).free_symbols for e in list(sols)[0]]) & set(ys)
    ok_dep &= G.rank() < 4 and len(libres) == 4 - G.rank() > 0
    n_dep += 1
V.ok(ok_dep and n_dep == 25,
     f"método general, condiciones dependientes: en {n_dep} sistemas compatibles con rango menor que el número de "
     "condiciones, las soluciones forman un conjunto de dimensión positiva (infinitas)")

# 2.3 La matemática detrás: sin una de las condiciones no hay mínimo
for kk in range(1, 40):
    q1 = (-kk, kk, COTA_SUMA, 0, 0)
    q2 = (0, -kk, COTA_SUMA + kk, 0, 0)
    q3 = (0, 0, COTA_SUMA - kk, 0, 0)
    ok1 = ((not q1[0] >= q1[4]) and q1[0] + q1[1] >= q1[3] + q1[4] and sum(q1) >= COTA_SUMA
           and valor(COEF, q1) == minimo - kk)
    ok2 = (q2[0] >= q2[4] and not (q2[0] + q2[1] >= q2[3] + q2[4]) and sum(q2) >= COTA_SUMA
           and valor(COEF, q2) == minimo - kk)
    ok3 = (q3[0] >= q3[4] and q3[0] + q3[1] >= q3[3] + q3[4] and not sum(q3) >= COTA_SUMA
           and valor(COEF, q3) == minimo - L0 * kk)
    if not (ok1 and ok2 and ok3):
        break
V.ok(ok1 and ok2 and ok3,
     "sin una condición: (−k, k, 10, 0, 0), (0, −k, 10 + k, 0, 0) y (0, 0, 10 − k, 0, 0) cumplen las otras dos, "
     "incumplen la suprimida y dan 30 − k, 30 − k y 30 − 3k (k de 1 a 39)",
     en=[("solucion", "Sin $a_1 \\ge a_5$:"), ("solucion", "Sin $a_1 + a_2 \\ge a_4 + a_5$:"),
         ("solucion", "Sin la condición de la suma:")])
V.ok(sp.expand(valor(COEF, (-k, k, COTA_SUMA, 0, 0)) - (minimo - k)) == 0
     and sp.expand(valor(COEF, (0, -k, COTA_SUMA + k, 0, 0)) - (minimo - k)) == 0
     and sp.expand(valor(COEF, (0, 0, COTA_SUMA - k, 0, 0)) - (minimo - L0 * k)) == 0,
     "sin una condición: los valores 30 − k, 30 − k y 30 − 3k valen para todo k")
# Enteros: la cota vale para reales; con a1 > a5 (enteros: a1 − a5 ≥ 1) el mínimo pasa a 31
ADM_estricta = (M[:, 0] > M[:, 4]) & COND2 & (SUMA >= COTA_SUMA)
q = (1, 0, 8, 1, 0)
min_estricta = int(VF[ADM_estricta].min())
cota_estricta = L0 * COTA_SUMA + M0 * 1 + N0 * 0
V.ok(min_estricta == cota_estricta == cota + M0 and q[0] > q[4] and admisible(q) and valor(COEF, q) == min_estricta,
     f"con a1 > a5 y enteros (a1 − a5 ≥ 1), la identidad da F ≥ {cota} + {M0} = {cota_estricta}, (1, 0, 8, 1, 0) lo "
     f"alcanza y la búsqueda en la caja da {min_estricta}")
# Con números reales y a1 > a5 no hay mínimo: la identidad da F − 30 − (a1 − a5) = 3(S − 10) + (a1 + a2 − a4 − a5) ≥ 0,
# luego F > 30 en todo punto admisible; y (t, 0, 10 − t, 0, 0), con t > 0, es admisible y da 30 + 2t → 30.
t = sp.symbols("t", positive=True)
pt = (t, 0, 10 - t, 0, 0)
sub_t = dict(zip(A, pt))
V.ok(sp.expand(F - cota - g - (L0 * (S - COTA_SUMA) + N0 * h)) == 0 and M0 == 1 and min(L0, N0) >= 0
     and g.subs(sub_t).is_positive and (h.subs(sub_t) >= 0) == sp.true and S.subs(sub_t) == COTA_SUMA
     and sp.expand(F.subs(sub_t) - (cota + 2 * t)) == 0 and sp.limit(F.subs(sub_t), t, 0, "+") == cota,
     "con números reales y a1 > a5: F − 30 − (a1 − a5) = 3(S − 10) + (a1 + a2 − a4 − a5) ≥ 0, así que F > 30; "
     "(t, 0, 10 − t, 0, 0) con t > 0 es admisible y F = 30 + 2t tiende a 30: no hay mínimo")

# =============================================================================================
# 3. Trampa
# =============================================================================================
pT = (0, 0, 0, 0, COTA_SUMA)
V.ok(valor(COEF, pT) == min(COEF) * COTA_SUMA == COTA_SUMA and sum(pT) == COTA_SUMA and not pT[0] >= pT[4]
     and COTA_SUMA < minimo,
     "Trampa: (0, 0, 0, 0, 10) da 10 pero incumple a1 ≥ a5 (0 < 10); el mínimo admisible es 30")
pneg = (-1, 0, 0, 0, 0)
V.ok(valor(COEF, pneg) < sum(pneg) and sp.expand(F - S - (4 * a1 + 3 * a2 + 2 * a3 + a4)) == 0,
     "Trampa: F − S = 4a1 + 3a2 + 2a3 + a4, y con variables negativas el argumento del menor coeficiente falla "
     "(en (−1, 0, 0, 0, 0), F = −5 < S = −1)")

# =============================================================================================
# 4. Lo que te llevas (una comprobación y un contraejemplo por hipótesis)
# =============================================================================================
# Regla 1: E = Σ m_j g_j con m_j ≥ 0 y g_j ≥ b_j da E ≥ Σ m_j b_j. Comprobación con condiciones y pesos al azar
rng = np.random.default_rng(2022)
ok_r1 = True
for _ in range(300):
    G = rng.integers(-3, 4, size=(3, 5))
    b = rng.integers(-5, 6, size=3)
    m = rng.integers(0, 4, size=3)
    Ecoef = m @ G
    P = rng.integers(-8, 9, size=(400, 5))
    sat = np.all(P @ G.T >= b, axis=1)
    ok_r1 &= bool(np.all(P[sat] @ Ecoef >= m @ b))
V.ok(ok_r1, "regla 1: con multiplicadores m_j ≥ 0, todo punto con g_j ≥ b_j cumple E ≥ Σ m_j b_j (300 sistemas al azar)")
# Hipótesis m_j ≥ 0: los coeficientes invertidos dan multiplicadores negativos y la «cota» falla
INV = (1, 2, 3, 4, 5)
si = multiplicadores(lineal(INV))
pinv = (5, -5, 10, 0, 0)
V.ok(len(si) == 1 and si[0][mu] < 0 and si[0][nu] < 0 and admisible(pinv)
     and valor(INV, pinv) < si[0][lam] * COTA_SUMA + si[0][mu] * 0 + si[0][nu] * 0,
     "regla 1, hipótesis m_j ≥ 0: a1 + 2a2 + 3a3 + 4a4 + 5a5 = 3S − (a1 − a5) − (a1 + a2 − a4 − a5), y (5, −5, 10, 0, 0), "
     "admisible, da 25 < 30")
# Regla 2: la cota es el mínimo si y solo si se alcanza (caso del problema, arriba). Hipótesis «coordenadas enteras»:
# con 2S ≥ 21 la cota real es 3 · 21/2 = 31.5, ninguna quintupla entera tiene S = 10.5 y el mínimo entero es 33
ADM_21 = COND1 & COND2 & (2 * SUMA >= 21)
cota_21 = L0 * sp.Rational(21, 2)                       # cota real con S ≥ 21/2
min_ent_21 = L0 * sp.ceiling(sp.Rational(21, 2))        # con enteros, S ≥ 11
V.ok(not cota_21.is_integer and int(VF[ADM_21].min()) == min_ent_21 > cota_21
     and valor(COEF, (0, 0, sp.Rational(21, 2), 0, 0)) == cota_21,
     "regla 2, hipótesis «coordenadas enteras»: con 2S ≥ 21 la cota 31.5 se alcanza con reales en (0, 0, 10.5, 0, 0), "
     "pero no con enteros, y el mínimo entero en la caja es 33")
# Regla 3: un vector que conserva las condiciones y hace bajar E impide el mínimo (contraejemplo de la regla 1);
# hipótesis «conserva las condiciones»: (0, 0, −1, 0, 0) hace bajar F pero rompe S ≥ 10, y F sí tiene mínimo;
# hipótesis «hace bajar»: (0, 0, 1, 0, 0) conserva las condiciones pero F sube
pts = [tuple(p0 + kk * v for p0, v in zip(P2, d3)) for kk in range(60)]
V.ok(all(admisible(p) for p in pts) and all(valor(INV, pts[i + 1]) < valor(INV, pts[i]) for i in range(59)),
     "regla 3: desde (0, 0, 10, 0, 0), k(1, −1, 0, 0, 0) conserva las condiciones y a1 + 2a2 + … + 5a5 baja en 1 por paso")
baja = tuple(-v for v in d5)
V.ok(valor(COEF, baja) < 0 and not admisible(tuple(p0 + v for p0, v in zip(P2, baja))) and min_caja == minimo,
     "regla 3, hipótesis «conserva»: (0, 0, −1, 0, 0) hace bajar F pero desde (0, 0, 10, 0, 0) rompe S ≥ 10, y F tiene mínimo")
V.ok(all(admisible(tuple(p0 + kk * v for p0, v in zip(P2, d5))) for kk in range(30)) and valor(COEF, d5) > 0,
     "regla 3, hipótesis «hace bajar»: (0, 0, 1, 0, 0) conserva las condiciones pero F sube")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")


def datos_gemela(tex):
    """Lee del enunciado impreso de la gemela (entorno VozExamen) la forma y los números.

    Devuelve (forma_ok, coeficientes, cota). forma_ok exige el texto exacto de las tres condiciones sobre enteros,
    la suma a1 + … + a5 ≥ cota y una combinación lineal con un término por variable, en orden, que se pide minimizar.
    """
    m = re.search(r"\\begin\{VozExamen\}(.*?)\\end\{VozExamen\}", tex, re.S)
    cuerpo = re.sub(r"\s+", " ", m.group(1)) if m else ""
    forma = bool(m) and "When integers $a_1, a_2, a_3, a_4$ and $a_5$, with " in cuerpo
    forma = forma and bool(re.search(
        r"with \$a_1 \\ge a_5\$ and \$a_1 \+ a_2 \\ge a_4 \+ a_5\$ satisfy \\\[ a_1 \+ a_2 \+ a_3 \+ a_4 \+ a_5 "
        r"\\ge (\d+), \\\] find the minimum value of: ", cuerpo))
    ms = re.search(r"\\ge (\d+), \\\]", cuerpo)
    me = re.search(r"find the minimum value of: \\\[ (.+?) = \\casilla\{1\} \\\]", cuerpo)
    cota = int(ms.group(1)) if ms else None
    coef = None
    if me:
        terminos = [re.fullmatch(r"(\d*)a_(\d)", t) for t in me.group(1).split(" + ")]
        if all(terminos) and [int(t.group(2)) for t in terminos] == [1, 2, 3, 4, 5]:
            coef = tuple(int(t.group(1) or 1) for t in terminos)
    return forma and cota is not None and coef is not None, coef, cota


forma_g, COEF_G, COTA_G = datos_gemela(PRACTICA)
V.ok(forma_g,
     "gemela: el enunciado impreso tiene la forma esperada: enteros con a1 ≥ a5 y a1 + a2 ≥ a4 + a5, suma de las "
     "cinco variables ≥ una cota, y el mínimo de una combinación lineal de a1, …, a5 con casilla")
if not forma_g:
    V.fin()                                       # sin datos legibles no tiene sentido seguir: termina en falla
T = lineal(COEF_G)
sg = multiplicadores(T)
sg_unica = len(sg) == 1 and set(sg[0]) == {lam, mu, nu}
V.ok(sg_unica, "gemela: el sistema de los coeficientes tiene solución única, con λ, μ y ν determinados")
if not sg_unica:
    V.fin()                                       # sin multiplicadores únicos no hay con qué seguir: termina en falla
Lt, Mt, Nt = sg[0][lam], sg[0][mu], sg[0][nu]


def coef_txt(n):
    """Coeficiente para un mensaje: el 1 no se escribe."""
    return "" if n == 1 else str(n)


V.confirmar("respuestas:gemela", "lambda", Lt)
V.confirmar("respuestas:gemela", "mu", Mt)
V.confirmar("respuestas:gemela", "nu", Nt)
V.ok(COEF_G[0] + COEF_G[4] == COEF_G[1] + COEF_G[3] == 2 * COEF_G[2] and COEF_G[0] > COEF_G[1] > COEF_G[2] > 0
     and min(Lt, Mt, Nt) > 0 and (Lt, Mt, Nt) != (L0, M0, N0) and COEF_G != COEF and COTA_G != COTA_SUMA,
     "gemela: misma propiedad que el problema (c1 + c5 = c2 + c4 = 2c3 y c1 > c2 > c3 > 0, tres multiplicadores "
     "positivos), con otros números")
V.ok(sp.expand(T - (Lt * S + Mt * g + Nt * h)) == 0,
     f"gemela: T = {coef_txt(Lt)}S + {coef_txt(Mt)}(a1 − a5) + {coef_txt(Nt)}(a1 + a2 − a4 − a5)",
     en=("respuestas:gemela", "\\M{T = \\lambda S"))
cota_g = Lt * COTA_G
# La cota T ≥ cota_g se comprueba en toda la caja: T − cota_g es exactamente la suma de los tres términos y,
# donde se cumplen las condiciones, cada término es ≥ 0 (los multiplicadores enteros no son negativos).
sumandos_g = None
if all(z.is_Integer for z in (Lt, Mt, Nt)):
    L_i, M_i, N_i = int(Lt), int(Mt), int(Nt)
    t1, t2, t3 = L_i * (SUMA - COTA_G), M_i * (M[:, 0] - M[:, 4]), N_i * (M[:, 0] + M[:, 1] - M[:, 3] - M[:, 4])
    sumandos_g = (t1, t2, t3)
ADM_G = COND1 & COND2 & (SUMA >= COTA_G)
VT = valores_caja(COEF_G)
V.ok(sumandos_g is not None and np.array_equal(VT - int(cota_g), sum(sumandos_g))
     and all(bool(np.all(t[ADM_G] >= 0)) for t in sumandos_g),
     f"gemela: con multiplicadores enteros, T − {cota_g} = {Lt}(S − {COTA_G}) + {Mt}(a1 − a5) + "
     f"{Nt}(a1 + a2 − a4 − a5) en toda la caja y los tres términos son ≥ 0 donde se cumplen las condiciones, "
     f"así que T ≥ {cota_g}",
     en=("respuestas:gemela", f"Los tres sumandos son $\\ge 0$: $T \\ge {cota_g}$"))
IG_G = (SUMA == COTA_G) & (M[:, 0] == M[:, 4]) & (M[:, 1] == M[:, 3])
min_caja_g = int(VT[ADM_G].min())
V.ok(np.array_equal(ADM_G & (VT == cota_g), IG_G) and min_caja_g == cota_g,
     f"gemela: en la caja el mínimo es {min_caja_g} y lo dan exactamente las quintuplas con S = {COTA_G}, "
     "a1 = a5 y a2 = a4",
     en=("respuestas:gemela", f"$T = {cota_g}$ exactamente cuando"))
pg = (0, 0, COTA_G, 0, 0)
sub_pg = dict(zip(A, pg))
V.ok(all(isinstance(x, int) for x in pg) and admisible(pg, COTA_G)
     and (S.subs(sub_pg), g.subs(sub_pg), h.subs(sub_pg)) == (COTA_G, 0, 0) and valor(COEF_G, pg) == cota_g,
     f"gemela: {pg} es entera, cumple las tres igualdades (S = {COTA_G}, a1 = a5, a1 + a2 = a4 + a5) y da {cota_g}",
     en=("respuestas:gemela", f"$({', '.join(map(str, pg))})$: suma"))
min_g = cota_g
V.ok(min_g.is_Integer and min_g != minimo,
     f"gemela: respuesta única y limpia, {min_g}, distinta de la del problema ({minimo})",
     en=("respuestas:gemela", f"El valor mínimo es ${min_g}$"))
pgT = (0, 0, 0, 0, COTA_G)
sub_pgT = dict(zip(A, pgT))
V.ok(valor(COEF_G, pgT) == min(COEF_G) * COTA_G == COTA_G and S.subs(sub_pgT) == COTA_G
     and g.subs(sub_pgT) < 0,
     f"gemela, «Si se obtuvo {COTA_G}»: {pgT} da {valor(COEF_G, pgT)} con el menor coeficiente, {min(COEF_G)}, "
     "e incumple a1 ≥ a5")
V.clave_ajena([min_g])

V.fin()
