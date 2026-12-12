"""Verificación de R1 · MEXT 2021 · Sección 1 · Pregunta 1 (R2021-1-1), reconstrucción.

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave; las dos casillas son de orden libre), con los valores de m hallados de forma independiente
     (sistema P = P' = 0 y discriminante de la cúbica), no supuestos;
  2. la confirmación de cada resultado declarado y las comprobaciones de los renglones que la máquina no
     resuelve sola (divisibilidad, multiplicidades, casos);
  3. la Discusión (generalización con su hipótesis y su contraejemplo, método general, discriminante), la
     Trampa y las citas a otros problemas, contra su clave oficial;
  4. la práctica gemela: misma estructura (m en primer grado, raíz fija, dos valores distintos, sin raíz
     triple), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2021-1-1/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, m, p, c, r = V.simbolos("x m p c r")
mc = sp.Symbol("mc")                   # parámetro complejo: las cuentas no usan que m sea real
# El enunciado de la gemela se lee del texto impreso (practica.tex), no se copia a mano.
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
OFICIALES = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def raices(poli, var=x):
    """Raíces complejas de un polinomio en var, con su multiplicidad: {raíz: multiplicidad}."""
    return sp.roots(sp.Poly(sp.expand(poli), var))


def raices_dobles(poli):
    """Pares (x, m) con raíz de multiplicidad al menos 2 en x de poli(x, m): resuelve P = P' = 0."""
    return sp.solve([poli, sp.diff(poli, x)], [x, m], dict=True)


def estructura(poli):
    """Descompone poli = A + mB (A, B sin m), toma c como la única raíz de B y divide entre x − c.
    Devuelve (A, B, c, cociente, resto, coeficiente de x del cociente)."""
    B = sp.expand(sp.Poly(poli, m).coeff_monomial(m))
    A = sp.expand(poli - m * B)
    raiz_B = sp.solve(B, x)
    c0 = raiz_B[0] if len(raiz_B) == 1 else None
    if c0 is None:                                # sin raíz única de B no hay división: el V.ok que la use falla
        return A, B, None, None, None, None
    coc, resto = sp.div(sp.expand(poli), x - c0, x)
    return A, B, c0, sp.expand(coc), sp.expand(resto), sp.Poly(coc, x).coeff_monomial(x)


def casos_completos(poli, quad, c0):
    """Cada raíz doble (x0, m0) de poli = (x − c0)·quad cae en uno de los dos casos (x0 ≠ c0 raíz doble de quad;
    x0 = c0 con quad(c0) = 0), y los m de los dos casos son exactamente los m con raíz doble."""
    pares = raices_dobles(poli)
    bien = len(pares) > 0
    for s in pares:
        qm = sp.expand(quad.subs(m, s[m]))
        if s[x] != c0:
            bien &= raices(qm).get(s[x], 0) == 2
        else:
            bien &= sp.expand(qm.subs(x, c0)) == 0
    casos = set(sp.solve(sp.discriminant(quad, x), m)) | set(sp.solve(quad.subs(x, c0), m))
    return bien and casos == {s[m] for s in pares}


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
P = x**3 - x**2 + (m - 6) * x - 3 * m
Q = x**2 + 2 * x + m
V.ok(sp.expand(P - ((x**3 - x**2 - 6 * x) + m * (x - 3))) == 0
     and sp.expand(x**3 - x**2 - 6 * x - x * (x - 3) * (x + 2)) == 0,
     "P(x) = (x³ − x² − 6x) + m(x − 3) y x³ − x² − 6x = x(x − 3)(x + 2); m aparece solo en primer grado",
     en=[("solucion", "Ordenado según $m$:"), ("solucion", "x\\,(x - 3)(x + 2) + m\\,(x - 3)")])
V.ok(sp.degree(P, m) == 1 and sp.expand(P - (x - 3) * Q) == 0,
     "P(x) = (x − 3)(x² + 2x + m) idénticamente en x y m",
     en=("solucion", "(x - 3)\\,(x^2 + 2x + m)"))
# Raíz fija y cuadrático, sacados del enunciado: P = A + mB, c es la raíz de B, Q = P/(x − c) y p su coeficiente de x
A_, B_, c0, Qd, resto, p0 = estructura(P)
V.ok(c0 is not None and sp.expand(A_.subs(x, c0)) == 0 and sp.expand(B_.subs(x, c0)) == 0 and resto == 0
     and sp.expand(Qd - Q) == 0 and (c0, p0) == (3, 2),
     "la raíz fija sale de P: B = x − 3 tiene la única raíz c = 3, A(3) = 0, y P/(x − 3) = Q = x² + 2x + m, con p = 2")
# Término a término: los sumandos de P en x = 3 son 27, −9, 3(m − 6) y −3m, y su suma es 0 sin condición sobre m
terminos_P3 = sorted((sp.expand(t.subs(x, c0)) for t in sp.Add.make_args(P)), key=sp.default_sort_key)
esperados_P3 = sorted((sp.expand(t) for t in (27, -9, 3 * (m - 6), -3 * m)), key=sp.default_sort_key)
V.ok(terminos_P3 == esperados_P3 and sp.expand(sum(terminos_P3)) == 0,
     "P(3) = 0 para todo m: 27 − 9 + 3(m − 6) − 3m = 0",
     en=("solucion", "$P(3) = 0$ para todo $m$"))
# Los casos: una raíz doble r ≠ 3 es raíz doble de Q; una raíz doble r = 3 exige Q(3) = 0.
V.ok(casos_completos(P, Q, c0) and sp.degree(Q, x) == 2,
     "dos casos y solo dos: cada raíz doble de P es raíz doble de Q (si r ≠ 3) o cumple Q(3) = 0 (si r = 3), y los m "
     "de los dos casos son todos los m con raíz doble")
# Comprobación independiente: el sistema P = P' = 0 da exactamente los dos pares, y el discriminante de la cúbica
# (con m complejo) solo se anula en m = 1 y m = −15.
pares = raices_dobles(P)
V.ok({(s[x], s[m]) for s in pares} == {(-1, 1), (3, -15)},
     "las raíces dobles de P son x = −1 con m = 1 y x = 3 con m = −15, y no hay otras (sistema P = P' = 0)")
disc = sp.factor(sp.discriminant(P.subs(m, mc), x))
V.ok(sp.expand(disc + 4 * (mc - 1) * (mc + 15)**2) == 0 and set(sp.roots(sp.Poly(disc, mc))) == {1, -15},
     "el discriminante de la cúbica es −4(m − 1)(m + 15)² y, con m complejo, solo se anula en m = 1 y m = −15")
D = sp.discriminant(Q, x)
V.confirmar("solucion", "D", D)
m_caso1 = sp.solve(D, m)
V.ok(D == 4 - 4 * m and m_caso1 == [1],
     "caso 1: el discriminante de Q es 2² − 4·1·m = 4 − 4m y se anula solo en m = 1",
     en=("solucion", "$D = 2^2 - 4 \\cdot 1 \\cdot m = 4 - 4m = 0$"))
m_caso1 = m_caso1[0]
V.confirmar("solucion", "m", m_caso1, "caso 1: m = 1 (declarado en solucion.tex)")
V.ok(sp.expand(Q.subs(m, 1) - (x + 1)**2) == 0 and sp.expand(P.subs(m, 1) - (x - 3) * (x + 1)**2) == 0
     and raices(P.subs(m, 1)) == {3: 1, -1: 2},
     "m = 1: Q = (x + 1)², P = (x − 3)(x + 1)², raíz doble −1 (≠ 3) y 3 simple",
     en=("solucion", "Con $m = 1$:"))
m_caso2 = sp.solve(Q.subs(x, c0), m)
V.ok(m_caso2 == [-15] and Q.subs(x, c0) == 15 + m,
     "caso 2: Q(3) = 9 + 6 + m = 15 + m, nulo solo si m = −15",
     en=("solucion", "$Q(3) = 3^2 + 2 \\cdot 3 + m = 15 + m = 0$"))
m_caso2 = m_caso2[0]
V.confirmar("solucion", "m", m_caso2, "caso 2: m = −15 (declarado en solucion.tex)")
V.ok(sp.expand(Q.subs(m, -15) - (x - 3) * (x + 5)) == 0 and sp.expand(P.subs(m, -15) - (x - 3)**2 * (x + 5)) == 0
     and raices(P.subs(m, -15)) == {3: 2, -5: 1},
     "m = −15: Q = (x − 3)(x + 5), P = (x − 3)²(x + 5), raíz doble 3 y −5 simple",
     en=("solucion", "Con $m = -15$:"))
# Ningún m da raíz triple: P = P' = P'' = 0 sin solución; una raíz triple r ≠ 3 pediría (x − r)³ | Q, de grado 2;
# y Q = (x − 3)² es incompatible con el coeficiente p de Q.
V.ok(sp.solve([P, sp.diff(P, x), sp.diff(P, x, 2)], [x, m], dict=True) == []
     and sp.degree(Q, x) == 2 < 3
     and sp.Poly((x - c0)**2, x).all_coeffs() == [1, -6, 9] and p0 == 2 != -2 * c0,
     "ningún valor de m da raíz triple: r ≠ 3 exigiría (x − r)³ | Q, de grado 2; y Q = (x − 3)² = x² − 6x + 9 "
     "no tiene el coeficiente 2 de Q")
# Clave: los valores de los dos casos, derivados de Q (orden de las casillas del CSV: caso 2, caso 1)
V.clave([m_caso2, m_caso1])
# Las dos lecturas de «raíz doble» (multiplicidad ≥ 2 o exactamente 2) dan los mismos m
V.ok({s[m] for s in raices_dobles(P)} == {-15, 1}
     and all(max(raices(P.subs(m, v)).values()) == 2 for v in (-15, 1)),
     "la respuesta no depende de leer «raíz doble» como multiplicidad ≥ 2 o exactamente 2: ambos valores dan 2")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: (x − c)(x² + px + m)
G = (x - c) * (x**2 + p * x + m)
QG = x**2 + p * x + m
m1, m2 = p**2 / 4, -c * (c + p)
V.ok(sp.solve(sp.discriminant(QG, x), m) == [m1]
     and sp.expand(G.subs(m, m1) - (x - c) * (x + p / 2)**2) == 0,
     "generalización, caso 1: D = p² − 4m = 0 da m = p²/4 y G = (x − c)(x + p/2)²",
     en=("solucion", "Caso 1: $D = p^2 - 4m = 0$"))
V.ok(len(sp.solve(QG.subs(x, c), m)) == 1 and sp.expand(sp.solve(QG.subs(x, c), m)[0] - m2) == 0
     and sp.expand(G.subs(m, m2) - (x - c)**2 * (x + c + p)) == 0,
     "generalización, caso 2: Q(c) = 0 da m = −c(c + p) y G = (x − c)²(x + c + p); la otra raíz, −p − c, suma −p",
     en=("solucion", "c^2 + pc + m = 0"))
V.ok(sp.expand(m1 - m2 - (c + p / 2)**2) == 0 and sp.solve(m1 - m2, c) == [-p / 2],
     "generalización: m₁ = m₂ si y solo si (c + p/2)² = 0, es decir, c = −p/2",
     en=("solucion", "Los dos valores coinciden si y solo si"))
V.ok(c0 != -p0 / 2 and -p0 / 2 == -1 and (m1.subs({p: p0}), m2.subs({c: c0, p: p0})) == (1, -15),
     "aquí c = 3 y p = 2: c ≠ −p/2 = −1 y los valores son m = 1 y m = −15",
     en=("solucion", "Aquí $c = 3$ y $p = 2$"))
# Caso frontera en general: si c = −p/2, los dos casos dan m = p²/4 y G = (x + p/2)³ (raíz triple)
V.ok(sp.expand(G.subs({c: -p / 2, m: p**2 / 4}) - (x + p / 2)**3) == 0
     and sp.expand(m2.subs(c, -p / 2) - m1) == 0,
     "si c = −p/2, los dos casos dan m = p²/4 y G = (x + p/2)³: raíz triple")
# Hipótesis c ≠ −p/2 (contraejemplo): con c = −1 y p = 2 hay un solo valor y la raíz es triple.
Gc = G.subs({c: -1, p: 2})
V.ok(m1.subs(p, 2) == 1 == m2.subs({c: -1, p: 2})
     and sp.expand(Gc.subs(m, 1) - (x + 1)**3) == 0
     and {s[m] for s in raices_dobles(Gc)} == {1} and raices(Gc.subs(m, 1)) == {-1: 3},
     "contraejemplo de «dos valores»: (x + 1)(x² + 2x + m) solo tiene raíz doble con m = 1, y es (x + 1)³")
# La regla vale en general: para c ≠ −p/2, dos valores distintos con raíz exactamente doble (valores concretos)
ok_gen = True
for cv, pv in [(3, 2), (2, 4), (1, 6), (-2, 2), (5, -4)]:
    Gv = G.subs({c: cv, p: pv})
    sols = {s[m] for s in raices_dobles(Gv)}
    ok_gen &= (sols == {m1.subs(p, pv), m2.subs({c: cv, p: pv})} and len(sols) == 2
               and all(max(raices(Gv.subs(m, v)).values()) == 2 for v in sols))
V.ok(ok_gen, "generalización, ejemplos con c ≠ −p/2: (c, p) = (3, 2), (2, 4), (1, 6), (−2, 2), (5, −4) dan dos valores de m "
     "y raíz exactamente doble")

# 2.2 Método general: P = P' = 0
mr = sp.solve(sp.diff(P, x).subs(x, r), m)
V.ok(sp.expand(sp.diff(P, x) - (3 * x**2 - 2 * x + m - 6)) == 0 and mr == [6 + 2 * r - 3 * r**2],
     "P'(x) = 3x² − 2x + m − 6 y P'(r) = 0 da m = 6 + 2r − 3r²",
     en=("solucion", "$P'(x) = 3x^2 - 2x + m - 6$"))
mr = mr[0]
Pr = sp.expand(P.subs(x, r).subs(m, mr))
V.ok(sp.expand(Pr - (r**3 - r**2 + (2 * r - 3 * r**2) * r - 3 * (6 + 2 * r - 3 * r**2))) == 0
     and Pr == sp.expand(-2 * r**3 + 10 * r**2 - 6 * r - 18) and sp.expand(Pr + 2 * (r - 3)**2 * (r + 1)) == 0,
     "P(r) con m = 6 + 2r − 3r² es −2r³ + 10r² − 6r − 18 = −2(r − 3)²(r + 1)",
     en=[("solucion", "r^3 - r^2 + (2r - 3r^2)"), ("solucion", "-2r^3 + 10r^2 - 6r - 18")])
V.ok(set(sp.roots(Pr, r)) == {3, -1}, "P(r) = 0 si y solo si r = 3 o r = −1",
     en=("solucion", "$P(r) = 0$ si y solo si $r = 3$ o $r = -1$"))
V.ok({rv: mr.subs(r, rv) for rv in sp.roots(Pr, r)} == {3: -15, -1: 1}
     and sorted(t.subs(r, 3) for t in sp.Add.make_args(mr)) == [-27, 6, 6]
     and sorted(t.subs(r, -1) for t in sp.Add.make_args(mr)) == [-3, -2, 6],
     "r = 3 da m = 6 + 6 − 27 = −15; r = −1 da m = 6 − 2 − 3 = 1",
     en=("solucion", "$r = 3$: $m = 6 + 6 - 27 = -15$"))
P2 = sp.diff(P, x, 2)
V.ok(sp.expand(P2 - (6 * x - 2)) == 0 and (P2.subs(x, 3), P2.subs(x, -1)) == (16, -8),
     "P''(x) = 6x − 2 vale 16 en x = 3 y −8 en x = −1: ninguna raíz es triple",
     en=("solucion", "$P''(r) = 6r - 2$"))
# Hipótesis del despeje: P = A + mB con A y B sacados de P; aquí B' = 1, que no se anula para ningún r
V.ok(sp.expand(A_ - (x**3 - x**2 - 6 * x)) == 0 and sp.expand(B_ - (x - 3)) == 0 and sp.diff(B_, x) == 1
     and sp.expand(sp.diff(P, x).subs(x, r) - (sp.diff(A_, x) + m * sp.diff(B_, x)).subs(x, r)) == 0,
     "método general: P = A + mB con A = x³ − x² − 6x y B = x − 3; P'(r) = A'(r) + mB'(r) y B' = 1 no se anula",
     en=("solucion", "$B(x) = x - 3$ y $B' = 1 \\neq 0$"))
# Contraejemplo de la hipótesis B'(r) ≠ 0: H = x³ − 3x + m((x − 1)² + 1) tiene m en primer grado y, con m = 2,
# raíz doble x = 1, donde B_H' = 2(x − 1) se anula; el despeje la pierde y el estudio aparte la recupera.
H = x**3 - 3 * x + m * ((x - 1)**2 + 1)
AH, BH = sp.expand(H.subs(m, 0)), sp.expand(sp.Poly(H, m).coeff_monomial(m))
r_aparte = sp.solve(sp.diff(BH, x), x)
mH = sp.solve(sp.diff(H, x).subs(x, r), m)
HrH = sp.factor(sp.expand(H.subs(x, r).subs(m, mH[0])))
r_m2 = sp.solve(mH[0] - 2, r)                     # el único r al que el despeje asigna m = 2
m_aparte = sp.solve(H.subs(x, r_aparte[0]), m)
V.ok(sp.degree(H, m) == 1 and r_aparte == [1] and raices(H.subs(m, 2)) == {1: 2, -4: 1}
     and len(mH) == 1 and sp.expand(mH[0] + sp.Rational(3, 2) * (r + 1)) == 0
     and sp.expand(HrH + (r**3 - 3 * r**2 + 6 * r + 6) / 2) == 0 and HrH.subs(r, 1) != 0
     and r_m2 == [sp.Rational(-7, 3)] and HrH.subs(r, r_m2[0]) != 0
     and sp.diff(H, x).subs(x, 1) == 0 and sp.diff(AH, x).subs(x, 1) == 0 and m_aparte == [2],
     "contraejemplo del despeje sin B'(r) ≠ 0: H = x³ − 3x + m((x − 1)² + 1) tiene raíz doble 1 con m = 2 y "
     "B_H'(1) = 0; el despeje m = −3(r + 1)/2 da H(r) = −(r³ − 3r² + 6r + 6)/2, sin la raíz r = 1 ni m = 2; "
     "estudiado aparte, r = 1 anula H' para todo m y H(1) = 0 da m = 2")
# Método directo
V.ok((m1.subs(p, p0), m2.subs({c: c0, p: p0})) == (1, -15) and (-c0, c0 + p0) == (-3, 5),
     "método directo: m = p²/4 = 1 y m = −c(c + p) = −3·5 = −15 con c = 3 y p = 2",
     en=[("solucion", "m = \\dfrac{p^2}{4} = 1"), ("solucion", "-3 \\cdot 5 = -15")])

# 2.3 La matemática detrás: discriminante de la cúbica
r1, r2 = sp.symbols("r1 r2")
Qf = sp.expand((x - r1) * (x - r2))
# Suma y producto de las raíces de Q, de sus coeficientes (Vieta), y las raíces mismas, de Q
qa, qb, qc = sp.Poly(Q, x).all_coeffs()
suma_r, prod_r = -qb / qa, qc / qa
raices_Q = sp.solve(Q, x)
V.ok(len(raices_Q) == 2 and (suma_r, prod_r) == (-2, m)
     and sp.simplify(raices_Q[0] + raices_Q[1] - suma_r) == 0 and sp.simplify(raices_Q[0] * raices_Q[1] - prod_r) == 0,
     "las raíces r₁, r₂ de Q cumplen r₁ + r₂ = −2 y r₁r₂ = m (coeficientes de Q)")
V.ok(sp.expand(Qf.subs(x, c0) - (c0 - r1) * (c0 - r2)) == 0
     and sp.simplify(((c0 - r1) * (c0 - r2)).subs({r1: raices_Q[0], r2: raices_Q[1]}) - Q.subs(x, c0)) == 0
     and sp.expand(Q.subs(x, c0) - (15 + m)) == 0,
     "(3 − r₁)(3 − r₂) = Q(3) = 15 + m con r₁ + r₂ = −2 y r₁r₂ = m",
     en=("solucion", "(3 - r_1)(3 - r_2) = Q(3) = 15 + m"))
V.ok(sp.expand((r1 + r2)**2 - 4 * r1 * r2 - (r1 - r2)**2) == 0 and sp.expand(suma_r**2 - 4 * prod_r) == 4 - 4 * m
     and sp.simplify((raices_Q[0] - raices_Q[1])**2 - (4 - 4 * m)) == 0,
     "(r₁ − r₂)² = (r₁ + r₂)² − 4r₁r₂ = 4 − 4m con las relaciones de Vieta",
     en=("solucion", "(r_1 - r_2)^2 = (r_1 + r_2)^2 - 4 r_1 r_2 = 4 - 4m"))
# Δ como producto de los cuadrados de las diferencias exige coeficiente principal 1: en general sale un factor a⁴
# (contraejemplo: a = 2); P tiene coeficiente principal 1.
a_l, s1, s2, s3 = sp.symbols("a_l s1 s2 s3")
prod_dif = ((s1 - s2) * (s1 - s3) * (s2 - s3))**2
V.ok(sp.Poly(P, x).LC() == 1
     and sp.expand(sp.discriminant(a_l * (x - s1) * (x - s2) * (x - s3), x) - a_l**4 * prod_dif) == 0
     and sp.expand(sp.discriminant(2 * (x - s1) * (x - s2) * (x - s3), x) - prod_dif) != 0,
     "el discriminante de a(x − s₁)(x − s₂)(x − s₃) es a⁴ por el producto de los cuadrados de las diferencias "
     "(con a = 2 no coincide con el producto); P tiene coeficiente principal 1")
Delta = sp.expand((15 + m)**2 * (4 - 4 * m))
V.ok(sp.expand(Delta + 4 * (m - 1) * (m + 15)**2) == 0 and sp.expand(sp.discriminant(P, x) - Delta) == 0,
     "Δ = (15 + m)²(4 − 4m) = −4(m − 1)(m + 15)², y es el discriminante de P calculado por SymPy",
     en=[("solucion", "(3 - r_1)^2 (3 - r_2)^2 (r_1 - r_2)^2 = (15 + m)^2 (4 - 4m)"),
         ("solucion", "= -4\\,(m - 1)(m + 15)^2")])
V.ok(sp.expand(sp.discriminant(Q, x) - (4 - 4 * m)) == 0 and sp.expand(Q.subs(x, 3)**2 - (15 + m)**2) == 0
     and sp.expand(Delta - sp.discriminant(Q, x) * Q.subs(x, 3)**2) == 0,
     "los factores de Δ son el discriminante de Q y Q(3)², uno por cada caso")
# Citas a otros problemas, contra su clave oficial
e18 = OFICIALES["B2018-1-3"]
V.ok("(x - 1)^{2}" in e18["enunciado"] and "divisible" in e18["enunciado"] and "x^{4} + ax^{3} + ax^{2} + bx - 6" in e18["enunciado"]
     and e18["clave"].strip() == "-3 | 11",
     "cita B2018-1-3: polinomio divisible entre (x − 1)², es decir, P(1) = P'(1) = 0 con r = 1 dado; clave oficial −3 | 11")
a_, b_ = sp.symbols("a_ b_")
P18 = x**4 + a_ * x**3 + a_ * x**2 + b_ * x - 6
V.ok(sp.solve([P18.subs(x, 1), sp.diff(P18, x).subs(x, 1)], [a_, b_], dict=True) == [{a_: -3, b_: 11}],
     "cita B2018-1-3: P(1) = P'(1) = 0 con r = 1 da a = −3 y b = 11, la clave oficial")
e24 = OFICIALES["B2024-2"]
a24 = sp.Symbol("a24")
V.ok("regardless of the value of" in e24["enunciado"] and "x^{3} + 2ax^{2} + 2ax + 1" in e24["enunciado"]
     and e24["clave"].split(" | ")[0].strip() == "-1"
     and sp.expand((x**3 + 2 * a24 * x**2 + 2 * a24 * x + 1).subs(x, -1)) == 0,
     "cita B2024-2: x = −1 es raíz de f_a para todo a (raíz fija para todo valor del parámetro); clave oficial −1")

# =============================================================================================
# 3. Trampa
# =============================================================================================
m_mal = sp.solve(sp.discriminant(Q, x), m)
terminos = sorted(t.subs({x: c0, m: -15}) for t in sp.Add.make_args(Q))
V.ok(m_mal == [1] and sp.expand(Q.subs(m, -15).subs(x, c0)) == 0
     and terminos == [-15, 6, 9] and sum(terminos) == 0,
     "Trampa: el discriminante de Q da solo m = 1; con m = −15, Q(3) = 9 + 6 − 15 = 0 (3 es raíz de los dos factores)")
casillas_csv = int(V.fila["casillas"])
V.ok(len(m_mal) == 1 < casillas_csv == len({s[m] for s in raices_dobles(P)}),
     "Trampa, comprobación: el CSV declara dos casillas y hay dos valores de m con raíz doble, pero el caso del "
     "discriminante de Q, solo, da un único valor")

# Regla 1 de «Lo que te llevas»: P = A + mB con A(c) = B(c) = 0 da P(c) = 0 para todo m.
# Hipótesis reales: A y B no contienen m, y x − c divide a los dos (y, por tanto, a su máximo común divisor).
V.ok(m not in A_.free_symbols and m not in B_.free_symbols
     and sp.rem(A_, x - c0, x) == 0 and sp.rem(B_, x - c0, x) == 0
     and sp.rem(sp.gcd(A_, B_), x - c0, x) == 0,
     "regla 1: A y B no contienen m y x − 3 divide a los dos y a su máximo común divisor; entonces P(3) = A(3) + mB(3) "
     "= 0 para todo m")
# Contraejemplos: si B(c) ≠ 0, c es raíz solo para m = −A(c)/B(c); si B(c) = 0 y A(c) ≠ 0, para ningún m
a_c, b_c = sp.symbols("a_c b_c")
V.ok(sp.solve(a_c + m * b_c, m) == [-a_c / b_c],
     "regla 1, caso B(c) ≠ 0: A(c) + mB(c) = 0 tiene la única solución m = −A(c)/B(c)")
Pmal = A_ + m * (x - 2)                           # misma A, otro B: B(2) = 0 pero A(2) ≠ 0
A_mal, B_mal = sp.expand(Pmal.subs(m, 0)), sp.expand(sp.Poly(Pmal, m).coeff_monomial(m))
ok_bc = True
for cv in (3, 1):                                 # B(cv) ≠ 0: un solo valor de m, el de la fórmula
    ok_bc &= (B_mal.subs(x, cv) != 0
              and sp.solve(Pmal.subs(x, cv), m) == [-A_mal.subs(x, cv) / B_mal.subs(x, cv)])
V.ok(ok_bc and sp.solve(Pmal.subs(x, 3), m) == [0] and sp.solve(Pmal.subs(x, 1), m) == [-6],
     "contraejemplo de la regla 1 con B(c) ≠ 0: en A + m(x − 2), c = 3 es raíz solo con m = 0 y c = 1 solo con "
     "m = −6, que es −A(c)/B(c)")
c_mal = sp.solve(B_mal, x)
V.ok(c_mal == [2] and A_mal.subs(x, 2) == -8 and sp.expand(Pmal.subs(x, 2)) == -8
     and sp.solve(Pmal.subs(x, 2), m) == [],
     "contraejemplo de la regla 1 con B(c) = 0 y A(c) ≠ 0: en A + m(x − 2), P(2) = A(2) = −8 para todo m, y 2 no es "
     "raíz para ningún m")
# Regla 2: P = (x − c)Q con Q de grado 2; raíz doble solo en los dos casos (contraste con valores concretos)
V.ok({s[m] for s in raices_dobles(G.subs({c: c0, p: p0}))} == {m1.subs(p, p0), m2.subs({c: c0, p: p0})} == {1, -15},
     "regla 2: con c = 3 y p = 2 los dos casos son m = p²/4 = 1 y m = −c(c + p) = −15")
# Prueba general de la regla 2: para Q = ax² + bx + d cualquiera de grado 2, disc((x − c)Q) = disc(Q)·Q(c)²;
# por tanto (x − c)Q tiene raíz múltiple si y solo si disc(Q) = 0 o Q(c) = 0. Con Q = x² + px + m queda el
# factor (p² − 4m)(c² + pc + m)².
ag, bg, dg = sp.symbols("ag bg dg")
Qg = ag * x**2 + bg * x + dg
V.ok(sp.expand(sp.discriminant((x - c) * Qg, x) - sp.discriminant(Qg, x) * Qg.subs(x, c)**2) == 0
     and sp.expand(sp.discriminant(G, x) - (p**2 - 4 * m) * (c**2 + p * c + m)**2) == 0,
     "regla 2, prueba general: disc((x − c)(ax² + bx + d)) = disc(ax² + bx + d)·Q(c)², con a, b, d, c libres; con "
     "Q = x² + px + m es (p² − 4m)(c² + pc + m)², nulo solo si D = 0 o Q(c) = 0")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
# El polinomio de la gemela sale de su enunciado impreso (practica.tex, sin las líneas de comentario): los números a, b, k
# de «x³ + ax² + (m + b)x + km = 0 tiene raíz doble; m = □ o m = □». Si el enunciado cambia de forma, falla aquí.
TEX_GEMELA = "\n".join(ln for ln in PRACTICA.splitlines() if not ln.lstrip().startswith("%"))
forma_g = re.search(r"\$x\^3 \+ (\d+)x\^2 \+ \(m \+ (\d+)\)x \+ (\d+)m = 0\$ has a double root\. "
                    r"Then \$m = \\casilla\{1\}\$ or \$m = \\casilla\{2\}\$", TEX_GEMELA)
ok_forma = V.ok(forma_g is not None and len(re.findall(r"\\casilla\{", TEX_GEMELA)) == 2,
                "gemela: el enunciado impreso (practica.tex) es x³ + ax² + (m + b)x + km = 0 con raíz doble y dos casillas "
                "m = □ o m = □, con a, b, k enteros")
if not ok_forma:
    V.fin()                                       # sin la forma esperada no hay números que leer: falla ya


def nm(v):
    """Número con signo menos tipográfico, para los mensajes."""
    return str(v).replace("-", "−")


def sg(v):
    """«+ n» o «− n» según el signo de v, para los mensajes."""
    return f"+ {v}" if v >= 0 else f"− {-v}"


a_g, b_g, k_g = (int(t) for t in forma_g.groups())
R = x**3 + a_g * x**2 + (m + b_g) * x + k_g * m
# Forma esperada del cociente: x(x² + ax + b) + m(x + k) = (x + k)(x² + (a − k)x + m) exige b = k(a − k)
QR = x**2 + (a_g - k_g) * x + m
ok_datos = V.ok((a_g, b_g, k_g) == (8, 12, 2)
                and sp.expand(x**3 + a_g * x**2 + b_g * x - x * (x + k_g) * (x + a_g - k_g)) == 0,
                f"gemela: R(x) = (x³ + {a_g}x² + {b_g}x) + m(x + {k_g}) y x³ + {a_g}x² + {b_g}x = "
                f"x(x + {k_g})(x + {a_g - k_g}), con (a, b, k) = (8, 12, 2)",
                en=("respuestas", "Ordenado según $m$: $P(x) = (x^3 + 8x^2 + 12x)"))
if not ok_datos:
    V.fin()                                       # con otros datos las comprobaciones que siguen no aplican
AR, BR, cR, QRd, restoR, pR = estructura(R)
ok_estr = V.ok(cR is not None and sp.expand(AR.subs(x, cR)) == 0 and restoR == 0 and sp.expand(QRd - QR) == 0
               and (cR, pR) == (-k_g, a_g - k_g),
               f"gemela: la raíz fija sale de su enunciado: B = x + {k_g} tiene la única raíz c = {nm(-k_g)}, "
               f"A({nm(-k_g)}) = 0, y el cociente es Q = x² + {a_g - k_g}x + m, con p = {a_g - k_g}")
if not ok_estr:
    V.fin()                                       # sin raíz fija ni cociente no hay casos que estudiar
# Valores esperados de los dos casos (fórmulas generales de la discusión) y mitad de p
m_c1 = sp.Rational(pR**2, 4)                      # caso 1: D = p² − 4m = 0
m_c2 = -cR * (cR + pR)                            # caso 2: Q(c) = 0
h = sp.Rational(pR, 2)
V.ok(sp.expand(R - (x - cR) * QR) == 0 and sp.expand(R.subs(x, cR)) == 0
     and (-cR) * pR == b_g
     and sp.roots(sp.Poly(x**2 + a_g * x + b_g, x)) == {-k_g: 1, -(a_g - k_g): 1},
     f"gemela: x² + {a_g}x + {b_g} = (x + {k_g})(x + {a_g - k_g}) (producto {b_g}, suma {a_g}), "
     f"R(x) = (x + {k_g})(x² + {pR}x + m) y R({nm(cR)}) = 0 para todo m (raíz fija, como en el problema)",
     en=("respuestas", "$x^3 + 8x^2 + 12x = x\\,(x^2 + 8x + 12) = x\\,(x + 2)(x + 6)$"))
V.ok(casos_completos(R, QR, cR),
     f"gemela: dos casos y solo dos: cada raíz doble es raíz doble de Q (si r ≠ {nm(cR)}) o cumple Q({nm(cR)}) = 0 "
     f"(si r = {nm(cR)}), y los m de los dos casos son todos los m con raíz doble",
     en=("respuestas", "solo hay dos casos"))
Dg = sp.discriminant(QR, x)
mR_caso1 = sp.solve(Dg, m)
mR_caso2 = sp.solve(QR.subs(x, cR), m)
V.ok(Dg == pR**2 - 4 * m and mR_caso1 == [m_c1],
     f"gemela, caso 1: D = {pR}² − 4m = {pR**2} − 4m = 0 da m = {m_c1}",
     en=("respuestas", "$D = 6^2 - 4m = 36 - 4m = 0$"))
if mR_caso1:
    V.confirmar("respuestas", "m", mR_caso1[0], f"gemela, caso 1: m = {m_c1} (declarado en respuestas.tex)")
V.ok(sp.expand(QR.subs(m, m_c1) - (x + h)**2) == 0 and sp.expand(R.subs(m, m_c1) - (x - cR) * (x + h)**2) == 0
     and raices(R.subs(m, m_c1)) == {cR: 1, -h: 2},
     f"gemela, m = {m_c1}: Q = (x + {h})², R = (x + {-cR})(x + {h})², raíz doble {nm(-h)} (≠ {nm(cR)})",
     en=("respuestas", "Con $m = 9$:"))
V.ok(mR_caso2 == [m_c2] and sp.expand(QR.subs(x, cR) - (m + (cR**2 + pR * cR))) == 0,
     f"gemela, caso 2: Q({nm(cR)}) = {cR**2} {sg(pR * cR)} + m = m {sg(cR**2 + pR * cR)}, nulo solo si m = {m_c2}",
     en=("respuestas", "$Q(-2) = (-2)^2 + 6 \\cdot (-2) + m = m - 8 = 0$"))
if mR_caso2:
    V.confirmar("respuestas", "m", mR_caso2[0], f"gemela, caso 2: m = {m_c2} (declarado en respuestas.tex)")
V.ok(sp.expand(QR.subs(m, m_c2) - (x - cR) * (x + cR + pR)) == 0
     and sp.expand(R.subs(m, m_c2) - (x - cR)**2 * (x + cR + pR)) == 0
     and raices(R.subs(m, m_c2)) == {cR: 2, -(cR + pR): 1},
     f"gemela, m = {m_c2}: Q = (x + {-cR})(x + {cR + pR}), R = (x + {-cR})²(x + {cR + pR}), raíz doble {nm(cR)} "
     f"y {nm(-(cR + pR))} simple",
     en=("respuestas", "Con $m = 8$:"))
V.ok(sp.solve([R, sp.diff(R, x), sp.diff(R, x, 2)], [x, m], dict=True) == []
     and sp.Poly((x - cR)**2, x).all_coeffs() == [1, -2 * cR, cR**2] and pR != -2 * cR,
     f"gemela: ninguna raíz triple: r ≠ {nm(cR)} exigiría (x − r)³ | Q, de grado 2; y Q = (x + {-cR})² = "
     f"x² + {-2 * cR}x + {cR**2} no tiene el coeficiente {pR} de Q",
     en=("respuestas", "Raíz triple:"))
sol_g = raices_dobles(R)
V.ok({(s[x], s[m]) for s in sol_g} == {(-h, m_c1), (cR, m_c2)} and len(sol_g) == 2
     and set(sp.roots(sp.Poly(sp.discriminant(R.subs(m, mc), x), mc))) == {m_c1, m_c2},
     f"gemela: respuesta única, m = {m_c2} o m = {m_c1} (sistema R = R' = 0 y discriminante de la cúbica); "
     "sin otros valores")
# Misma estructura que el problema: c ≠ −p/2 y valores distintos de los del problema
V.ok(cR != -pR / 2 and {m1.subs(p, pR), m2.subs({c: cR, p: pR})} == {s[m] for s in sol_g}
     and len({s[m] for s in sol_g}) == 2
     and {s[m] for s in sol_g}.isdisjoint({s[m] for s in raices_dobles(P)}),
     f"gemela: c = {nm(cR)} ≠ −p/2 = {nm(-h)} (dos valores distintos, sin raíz triple), p²/4 = {m_c1} y "
     f"−c(c + p) = {m_c2}; ningún valor del problema")
# «Si se obtuvo solo m = 9»: es lo que da el discriminante de Q por sí solo
V.ok(sp.solve(Dg, m) == [m_c1] and sp.solve(QR.subs(x, cR), m) == [m_c2],
     f"gemela, «Si se obtuvo solo m = {m_c1}»: es el resultado del discriminante de Q; el caso Q({nm(cR)}) = 0 "
     f"da m = {m_c2}")
# Los \Valor impresos en respuestas.tex (casilla 1: caso 2; casilla 2: caso 1), derivados del enunciado de la gemela
V.clave_ajena([mR_caso2[0], mR_caso1[0]])

V.fin()
