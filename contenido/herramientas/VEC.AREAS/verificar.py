"""Verificación de la Herramienta «Vectores de posición y razones de áreas» (VEC.AREAS).

V.fin() no entiende los vectores (\\overrightarrow, \\vec) ni las razones «:»: cada renglón de la Demostración se cubre
aquí con una comprobación explícita (en=(archivo, fragmento)), igual que las afirmaciones de «Cuándo sirve»
y «Cuándo no sirve» (ejemplos, remisión contra su clave oficial) y los datos de la figura.

La identidad central se prueba de dos maneras: simbólicamente, con áreas con signo y un punto P cualquiera del plano
(la identidad vale para todo P; para P interior las tres áreas son positivas), y con varias configuraciones de
coordenadas racionales exactas, siguiendo cada paso de la Demostración (alturas, razones de bases, fórmula de división).

Modelo: contenido/herramientas/VEC.PARAL/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
R = sp.Rational
RAIZ = Path(__file__).resolve().parents[3]
probs = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}


# ---------------------------------------------------------------------------------------------
# Geometría con coordenadas exactas
# ---------------------------------------------------------------------------------------------
def vec(P, Q):
    return (Q[0] - P[0], Q[1] - P[1])


def cruz(u, v):
    return u[0] * v[1] - u[1] * v[0]


def area_s(X, Y, Z):
    """Área con signo del triángulo XYZ (positiva si XYZ va en sentido antihorario)."""
    return R(1, 2) * cruz(vec(X, Y), vec(X, Z))


def long_(P, Q):
    return sp.sqrt((Q[0] - P[0]) ** 2 + (Q[1] - P[1]) ** 2)


def comb(pesos, puntos):
    """Combinación lineal de puntos con los pesos dados (sin dividir)."""
    return (sum(w * p[0] for w, p in zip(pesos, puntos)), sum(w * p[1] for w, p in zip(pesos, puntos)))


def es0(e):
    """e = 0 comprobado con 40 cifras (las longitudes llevan raíces cuadradas)."""
    return abs(sp.N(e, 40)) < sp.Float("1e-30")


def es_cero(v):
    return all(es0(c) for c in v)


def dist_recta(X, P1, P2):
    """Distancia de X a la recta P1P2."""
    return sp.Abs(cruz(vec(P1, P2), vec(P1, X))) / long_(P1, P2)


def corte_BP_AC(A, B, C, P):
    """Punto Q donde la recta BP corta la recta AC: Q = A + t (C - A)."""
    d = vec(A, C)
    t = -cruz(vec(B, A), vec(B, P)) / cruz(d, vec(B, P))
    return (A[0] + t * d[0], A[1] + t * d[1]), t


# Configuraciones (A, B, C, P) con P interior y coordenadas racionales; la primera es la de la figura
def pts(*puntos):
    """Puntos con coordenadas racionales exactas de SymPy (los enteros de Python darían flotantes al dividir)."""
    return tuple((R(x), R(y)) for x, y in puntos)


CONFIGS = [
    pts((0, 0), (R(24, 5), 0), (R(6, 5), 3), (R(21, 10), R(5, 4))),
    pts((0, 0), (4, 0), (0, 4), (1, 1)),
    pts((-1, -2), (5, -1), (2, 6), (2, 1)),
    pts((1, 1), (7, 2), (3, 8), (R(11, 3), R(11, 3))),
    pts((0, 0), (9, 1), (2, 7), (R(7, 2), 2)),
    pts((-3, 0), (3, 0), (0, 5), (R(1, 2), R(3, 2))),
]
O_ORIGENES = pts((0, 0), (2, -3), (R(-7, 2), 5))      # el origen O es cualquiera


def pesos_areas(A, B, C, P):
    return area_s(P, B, C), area_s(P, C, A), area_s(P, A, B)


def interior(A, B, C, P):
    a_, b_, g_ = pesos_areas(A, B, C, P)
    s_ = area_s(A, B, C)
    return all(w * s_ > 0 for w in (a_, b_, g_))


V.ok(all(interior(*cfg) for cfg in CONFIGS),
     "las seis configuraciones de prueba tienen P interior: las tres áreas con signo tienen el signo de [ABC]")

# =============================================================================================
# Resultado: identidad simbólica con áreas con signo (vale para todo P)
# =============================================================================================
a1, a2, b1, b2, c1, c2, p1, p2 = V.simbolos("a1 a2 b1 b2 c1 c2 p1 p2")
As, Bs, Cs, Ps = (a1, a2), (b1, b2), (c1, c2), (p1, p2)
al_s, be_s, ga_s = pesos_areas(As, Bs, Cs, Ps)
suma_s = al_s + be_s + ga_s
V.ok(sp.expand(suma_s - area_s(As, Bs, Cs)) == 0,
     "identidad simbólica (áreas con signo, P cualquiera): [PBC] + [PCA] + [PAB] = [ABC]",
     en=("herramienta", "\\qquad \\alpha + \\beta + \\gamma = [\\mathrm{ABC}]"))
V.ok(all(sp.expand(suma_s * Ps[k] - (al_s * As[k] + be_s * Bs[k] + ga_s * Cs[k])) == 0 for k in range(2)),
     "identidad simbólica (áreas con signo, P cualquiera): (α + β + γ) P = α A + β B + γ C, componente por componente")

for nombre, (A, B, C, P) in zip("123456", CONFIGS):
    al, be, ga = pesos_areas(A, B, C, P)
    S = area_s(A, B, C)
    ok = al > 0 and be > 0 and ga > 0 and S > 0 and al + be + ga == S
    for O in O_ORIGENES:
        a_, b_, c_, p_ = (vec(O, X) for X in (A, B, C, P))
        lhs = (sp.simplify(p_[0] - (al * a_[0] + be * b_[0] + ga * c_[0]) / (al + be + ga)),
               sp.simplify(p_[1] - (al * a_[1] + be * b_[1] + ga * c_[1]) / (al + be + ga)))
        ok = ok and lhs == (0, 0)
    V.ok(ok, f"configuración {nombre}: α, β, γ > 0, α + β + γ = [ABC] y OP = (α a + β b + γ c)/(α + β + γ) para tres orígenes O distintos")

# Las otras dos rectas: R = CP ∩ AB con AR : RB = β : α, S = AP ∩ BC con BS : SC = γ : β
def corte_rectas(P1, P2, P3, P4):
    """Intersección de las rectas P1P2 y P3P4."""
    d1, d2 = vec(P1, P2), vec(P3, P4)
    t = cruz(vec(P1, P3), d2) / cruz(d1, d2)
    return (P1[0] + t * d1[0], P1[1] + t * d1[1])


def razon(P, X, Q):
    """Razón PX : XQ (con X en la recta PQ), exacta: la raíz de un cociente de cuadrados racionales."""
    return sp.sqrt(((X[0] - P[0]) ** 2 + (X[1] - P[1]) ** 2) / ((Q[0] - X[0]) ** 2 + (Q[1] - X[1]) ** 2))


ok_RS = True
for A, B, C, P in CONFIGS:
    al, be, ga = pesos_areas(A, B, C, P)
    Rr = corte_rectas(C, P, A, B)
    Ss = corte_rectas(A, P, B, C)
    ok_RS = ok_RS and razon(A, Rr, B) == be / al and razon(B, Ss, C) == ga / be
V.ok(ok_RS, "CP corta AB en R con AR : RB = β : α y AP corta BC en S con BS : SC = γ : β (seis configuraciones)")

ok_Q = True
for A, B, C, P in CONFIGS:
    al, be, ga = pesos_areas(A, B, C, P)
    Q, t = corte_BP_AC(A, B, C, P)
    ok_Q = ok_Q and 0 < t < 1 and razon(A, Q, C) == ga / al and razon(B, P, Q) == (al + ga) / be
V.ok(ok_Q, "BP corta AC en Q con AQ : QC = γ : α y BP : PQ = (α + γ) : β (seis configuraciones)")

# =============================================================================================
# Demostración, renglón a renglón (seis configuraciones)
# =============================================================================================
ok1 = ok2 = ok3 = ok4 = ok5 = ok6 = ok7 = True
for A, B, C, P in CONFIGS:
    al, be, ga = pesos_areas(A, B, C, P)
    Q, t = corte_BP_AC(A, B, C, P)
    dA, dC = dist_recta(A, B, P), dist_recta(C, B, P)
    # 1: PAB y PBC con la base común BP: γ : α = d_A : d_C
    ok1 = ok1 and es0(ga / al - dA / dC) and es0(ga - R(1, 2) * long_(B, P) * dA) \
        and es0(al - R(1, 2) * long_(B, P) * dC) and 0 < t < 1
    # 2: d_A = AQ sin φ y d_C = QC sin φ (φ: ángulo entre AC y BP); A y C a lados opuestos de BP
    u, w = vec(A, C), vec(B, P)
    sen_phi = sp.Abs(cruz(u, w)) / (long_(A, C) * long_(B, P))
    ok2 = ok2 and es0(dA - long_(A, Q) * sen_phi) and es0(dC - long_(Q, C) * sen_phi) \
        and cruz(w, vec(B, A)) * cruz(w, vec(B, C)) < 0 and es0(long_(A, Q) / long_(Q, C) - ga / al)
    # 3: OQ = a + (AQ/AC)(c - a) = (α a + γ c)/(α + γ)
    O = (0, 0)
    q1 = (A[0] + long_(A, Q) / long_(A, C) * (C[0] - A[0]), A[1] + long_(A, Q) / long_(A, C) * (C[1] - A[1]))
    q2 = ((al * A[0] + ga * C[0]) / (al + ga), (al * A[1] + ga * C[1]) / (al + ga))
    ok3 = ok3 and es_cero(vec(q1, Q)) and es_cero(vec(q2, Q)) and es0(long_(A, Q) / long_(A, C) - ga / (al + ga))
    # 4: γ : [APQ] = BP : PQ = α : [CPQ]
    aAPQ, aCPQ = abs(area_s(A, P, Q)), abs(area_s(C, P, Q))
    ok4 = ok4 and es0(ga / aAPQ - long_(B, P) / long_(P, Q)) and es0(al / aCPQ - long_(B, P) / long_(P, Q))
    # 5: BP : PQ = (γ + α) : ([APQ] + [CPQ]) = (α + γ) : β
    ok5 = ok5 and aAPQ + aCPQ == be and es0(long_(B, P) / long_(P, Q) - (ga + al) / (aAPQ + aCPQ)) \
        and es0(long_(B, P) / long_(P, Q) - (al + ga) / be)
    # 6: OP = (PQ b + BP OQ)/BQ = (β b + (α + γ) OQ)/(α + β + γ)
    BQ = long_(B, Q)
    p_a = ((long_(P, Q) * B[0] + long_(B, P) * Q[0]) / BQ, (long_(P, Q) * B[1] + long_(B, P) * Q[1]) / BQ)
    p_b = ((be * B[0] + (al + ga) * Q[0]) / (al + be + ga), (be * B[1] + (al + ga) * Q[1]) / (al + be + ga))
    ok6 = ok6 and es_cero(vec(p_a, P)) and es_cero(vec(p_b, P)) and es0(BQ - long_(B, P) - long_(P, Q))
    # 7: (α + γ) OQ = α a + γ c y el resultado final
    ok7 = ok7 and es0((al + ga) * Q[0] - (al * A[0] + ga * C[0])) and es0((al + ga) * Q[1] - (al * A[1] + ga * C[1])) \
        and es_cero(vec(((al * A[0] + be * B[0] + ga * C[0]) / (al + be + ga), (al * A[1] + be * B[1] + ga * C[1]) / (al + be + ga)), P))
V.ok(ok1, "demostración 1: PAB y PBC tienen la base BP; γ = BP·d_A/2, α = BP·d_C/2 y γ : α = d_A : d_C",
     en=("herramienta", "misma base: las áreas son proporcionales a las alturas"))
V.ok(ok2, "demostración 2: d_A = AQ sin φ y d_C = QC sin φ (A y C a lados opuestos de BP) y AQ : QC = γ : α",
     en=("herramienta", "Con $\\varphi$ el ángulo entre"))
V.ok(ok3, "demostración 3: OQ = a + (AQ/AC)(c − a) = (α a + γ c)/(α + γ), con AQ/AC = γ/(α + γ)",
     en=("herramienta", "$\\mathrm{Q}$ divide a $\\mathrm{AC}$ en esa razón"))
V.ok(ok4, "demostración 4: γ : [APQ] = BP : PQ = α : [CPQ] (mismo vértice, bases alineadas)",
     en=("herramienta", "Los triángulos $\\mathrm{APB}$ y $\\mathrm{APQ}$ tienen el vértice"))
V.ok(ok5, "demostración 5: [APQ] + [CPQ] = β y BP : PQ = (γ + α) : β",
     en=("herramienta", "Sumando antecedentes y consecuentes"))
V.ok(ok6, "demostración 6: OP = (PQ b + BP OQ)/BQ = (β b + (α + γ) OQ)/(α + β + γ), con BQ = BP + PQ",
     en=("herramienta", "$\\mathrm{P}$ divide a $\\mathrm{BQ}$ en esa razón"))
V.ok(ok7, "demostración 7: (α + γ) OQ = α a + γ c y OP = (α a + β b + γ c)/(α + β + γ), con α + β + γ = [ABC]",
     en=("herramienta", "Como $(\\alpha + \\gamma)\\,\\overrightarrow{\\mathrm{OQ}}"))

# Recíproco: p, q, r > 0 con suma 1 ⇒ P interior y α : β : γ = p : q : r
ok8 = ok8b = ok9 = True
pqr = [(R(1, 5), R(2, 5), R(2, 5)), (R(1, 2), R(1, 3), R(1, 6)), (R(1, 10), R(3, 10), R(3, 5)), (R(4, 7), R(2, 7), R(1, 7))]
for A, B, C, _ in CONFIGS[:4]:
    S = area_s(A, B, C)
    for (p, q, r) in pqr:
        P = comb((p, q, r), (A, B, C))
        T = ((q * B[0] + r * C[0]) / (q + r), (q * B[1] + r * C[1]) / (q + r))
        P2 = comb((p, q + r), (A, T))                                        # OP = p a + (q + r) OT, con q + r = 1 − p
        P3 = (A[0] + q * (B[0] - A[0]) + r * (C[0] - A[0]), A[1] + q * (B[1] - A[1]) + r * (C[1] - A[1]))   # OP = a + q AB + r AC
        al, be, ga = pesos_areas(A, B, C, P)
        # renglón 1: T es interior a BC (en la recta BC, entre B y C), 0 < p < 1: P queda entre A y T y es interior
        t_T = r / (q + r)
        ok8 = ok8 and p + q + r == 1 and q + r == 1 - p and es_cero(vec(P, P2)) and 0 < p < 1 and 0 < t_T < 1 \
            and es_cero(vec(T, (B[0] + t_T * (C[0] - B[0]), B[1] + t_T * (C[1] - B[1])))) \
            and interior(A, B, C, P)
        # renglón 2: con s = α + β + γ = [ABC], OP = (α a + β b + γ c)/s y OP = a + q AB + r AC (coeficientes de suma 1)
        s_ = al + be + ga
        d2, d3 = q - be / s_, r - ga / s_
        ok8b = ok8b and s_ == S and es_cero(vec(P, comb((al / s_, be / s_, ga / s_), (A, B, C)))) and al / s_ + be / s_ + ga / s_ == 1 \
            and es_cero(vec(P, P3)) \
            and es_cero((d2 * (B[0] - A[0]) + d3 * (C[0] - A[0]), d2 * (B[1] - A[1]) + d3 * (C[1] - A[1])))
        # renglón 3: δ2 AB + δ3 AC = 0 solo tiene la solución nula porque AB y AC no son paralelos
        M = sp.Matrix([[B[0] - A[0], C[0] - A[0]], [B[1] - A[1], C[1] - A[1]]])
        ok9 = ok9 and cruz(vec(A, B), vec(A, C)) != 0 and M.det() != 0 and M.nullspace() == [] \
            and (d2, d3) == (0, 0) and p == al / S and (al / S, be / S, ga / S) == (p, q, r)
V.ok(ok8, "recíproco 1: con p, q, r > 0 y suma 1, OP = p a + (q + r) OT con T interior a BC y 0 < p < 1: P queda entre A y T y es interior",
     en=("herramienta", "Recíproco: si $\\overrightarrow{\\mathrm{OP}} = p"))
V.ok(ok8b, "recíproco 2: con α, β, γ las áreas de P y s = α + β + γ = [ABC], OP = (α a + β b + γ c)/s y OP = a + q AB + r AC; la resta es δ2 AB + δ3 AC con δ2 = q − β/s y δ3 = r − γ/s",
     en=("herramienta", "Sean $\\alpha$, $\\beta$ y $\\gamma$ las áreas de"))
V.ok(ok9 and sp.expand(sp.Matrix([[b1 - a1, c1 - a1], [b2 - a2, c2 - a2]]).det() - cruz(vec(As, Bs), vec(As, Cs))) == 0,
     "recíproco 3: δ2 AB + δ3 AC = 0 con AB, AC no paralelos (det = AB × AC ≠ 0, sin solución no nula) obliga a δ2 = δ3 = 0, q = β/s, r = γ/s, p = α/s y α : β : γ = p : q : r",
     en=("herramienta", "una combinación nula de dos vectores no paralelos"))
# la resta de las dos expresiones: (p a + q b + r c) − (p' a + q' b + r' c), con p = 1 − q − r y p' = 1 − q' − r', es (q − q') AB + (r − r') AC
qq, rr, q2, r2 = V.simbolos("qq rr q2 r2")
dif = [((1 - qq - rr) * As[k] + qq * Bs[k] + rr * Cs[k]) - ((1 - q2 - r2) * As[k] + q2 * Bs[k] + r2 * Cs[k]) for k in range(2)]
V.ok(all(sp.expand(dif[k] - ((qq - q2) * (Bs[k] - As[k]) + (rr - r2) * (Cs[k] - As[k]))) == 0 for k in range(2)),
     "la diferencia de las dos expresiones de OP (coeficientes con suma 1) es (q − q') AB + (r − r') AC, con q' = β/s y r' = γ/s",
     en=("herramienta", "Sean $\\alpha$, $\\beta$ y $\\gamma$ las áreas de"))

# =============================================================================================
# Cuándo sirve
# =============================================================================================
# 1.º punto: remisión a B2009-3 (la clave oficial se reproduce con la fórmula, sin imprimirla)
fila = probs["B2009-3"]
ga3, al3, be3 = R(2), R(3), R(5)        # [PAB] : [PBC] : [PCA] = 2 : 3 : 5 (enunciado del oficial)
enun = fila["enunciado"]
orden = [enun.index(s) for s in ("PAB", "PBC", "PCA")]
V.ok(orden == sorted(orden) and "2 : 3 : 5" in enun and "2:3" in fila["clave"]
     and r"3\vec{a} + 5\vec{b} + 2\vec{c}" in fila["clave"]
     and R(ga3, al3) == R(2, 3)
     and (al3 / (al3 + be3 + ga3), be3 / (al3 + be3 + ga3), ga3 / (al3 + be3 + ga3)) == (R(3, 10), R(1, 2), R(1, 5)),
     "cuándo sirve (1): con [PAB] : [PBC] : [PCA] = 2 : 3 : 5, AQ : QC = γ : α = 2 : 3 y OP = (3a + 5b + 2c)/10, la clave oficial de B2009-3")
# 2.º punto: AP = x AB + y AC ⇒ α : β : γ = (1 − x − y) : x : y y [PAB] = y [ABC]
x_, y_ = V.simbolos("x y")
P_xy = (As[0] + x_ * (Bs[0] - As[0]) + y_ * (Cs[0] - As[0]), As[1] + x_ * (Bs[1] - As[1]) + y_ * (Cs[1] - As[1]))
al_x, be_x, ga_x = pesos_areas(As, Bs, Cs, P_xy)
S_x = area_s(As, Bs, Cs)
V.ok(sp.expand(al_x - (1 - x_ - y_) * S_x) == 0 and sp.expand(be_x - x_ * S_x) == 0 and sp.expand(ga_x - y_ * S_x) == 0
     and all(sp.expand(P_xy[k] - ((1 - x_ - y_) * As[k] + x_ * Bs[k] + y_ * Cs[k])) == 0 for k in range(2)),
     "cuándo sirve (2): con AP = x AB + y AC, OP = (1 − x − y) a + x b + y c; [PBC] = (1 − x − y)[ABC], [PCA] = x [ABC], [PAB] = y [ABC] (áreas con signo, identidad)")
# 3.er punto: baricentro (áreas iguales) con BP : PQ = 2 : 1 y Q punto medio de AC; coeficientes positivos con suma 1
ok_bar = True
for A, B, C, _ in CONFIGS:
    G = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    a_, b_, c_ = pesos_areas(A, B, C, G)
    Qg, tg = corte_BP_AC(A, B, C, G)
    ok_bar = ok_bar and a_ == b_ == c_ and tg == R(1, 2) and razon(B, G, Qg) == 2 and interior(A, B, C, G)
V.ok(ok_bar,
     "cuándo sirve (3): con α = β = γ, P es el baricentro (a + b + c)/3, Q es el punto medio de AC y BP : PQ = 2 : 1 (seis triángulos)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
A0, B0, C0, P0 = pts((0, 0), (4, 0), (0, 4), (3, 3))
al0, be0, ga0 = pesos_areas(A0, B0, C0, P0)
S0 = area_s(A0, B0, C0)
pos = (abs(al0), abs(be0), abs(ga0))
F_pos = ((pos[0] * A0[0] + pos[1] * B0[0] + pos[2] * C0[0]) / sum(pos), (pos[0] * A0[1] + pos[1] * B0[1] + pos[2] * C0[1]) / sum(pos))
F_sig = ((al0 * A0[0] + be0 * B0[0] + ga0 * C0[0]) / (al0 + be0 + ga0), (al0 * A0[1] + be0 * B0[1] + ga0 * C0[1]) / (al0 + be0 + ga0))
V.ok(pos == (4, 6, 6) and sum(pos) == 16 and S0 == 8 and sum(pos) != S0
     and F_pos == (R(3, 2), R(3, 2)) and F_pos != P0
     and (al0, be0, ga0) == (-4, 6, 6) and al0 + be0 + ga0 == S0 and F_sig == P0
     and not interior(A0, B0, C0, P0) and cruz(vec(B0, C0), vec(B0, A0)) * cruz(vec(B0, C0), vec(B0, P0)) < 0,
     "cuándo no sirve: A(0, 0), B(4, 0), C(0, 4), P(3, 3), más allá de BC: áreas positivas 4, 6, 6 suman 16 ≠ 8 y dan (3/2, 3/2); con [PBC] = −4 suman 8 y dan (3, 3)")
# P en la frontera: la posición sigue definida aunque una ceviana pueda degenerar.
A1, B1, C1 = pts((0, 0), (4, 0), (0, 4))
P_AC = (R(0), R(8, 3))                                 # sobre AC (x = 0), con AP : PC = 2 : 1
al1, be1, ga1 = pesos_areas(A1, B1, C1, P_AC)
V.ok(be1 == 0 and al1 > 0 and ga1 > 0
     and ((al1 * A1[0] + be1 * B1[0] + ga1 * C1[0]) / (al1 + be1 + ga1), (al1 * A1[1] + be1 * B1[1] + ga1 * C1[1]) / (al1 + be1 + ga1)) == P_AC
     and razon(A1, P_AC, C1) == ga1 / al1,
     "cuándo no sirve: con P sobre el lado AC, β = 0 y OP = (α a + γ c)/(α + γ), con AP : PC = γ : α (división del lado)")
areas_B = pesos_areas(A1, B1, C1, B1)
Q_AC, _ = corte_BP_AC(A1, B1, C1, P_AC)
V.ok(areas_B == (0, 8, 0) and vec(B1, B1) == (0, 0)
     and Q_AC == P_AC and vec(P_AC, Q_AC) == (0, 0),
     "frontera: en B hay dos áreas nulas y BP no da dirección; en el lado AC, Q = P")

# =============================================================================================
# Figura (figuras/herramienta.tex)
# =============================================================================================
fig = (Path(__file__).parent / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
Af, Bf, Cf = pts((0, 0), (R(24, 5), 0), (R(6, 5), 3))
Pf = comb((R(3, 12), R(4, 12), R(5, 12)), (Af, Bf, Cf))
Qf = comb((R(3, 8), R(5, 8)), (Af, Cf))
alf, bef, gaf = pesos_areas(Af, Bf, Cf, Pf)
Qc, tc = corte_BP_AC(Af, Bf, Cf, Pf)
V.ok(Pf == (R(21, 10), R(5, 4)) and Qf == (R(3, 4), R(15, 8)) and Qc == Qf
     and (alf, bef, gaf) == (R(9, 5), R(12, 5), R(3)) and alf * 4 == bef * 3 and bef * 5 == gaf * 4
     and razon(Af, Qf, Cf) == R(5, 3) and razon(Bf, Pf, Qf) == 2 and interior(Af, Bf, Cf, Pf),
     "figura: A(0, 0), B(4.8, 0), C(1.2, 3); P = (2.1, 1.25) con α : β : γ = 3 : 4 : 5; Q = (0.75, 1.875) en AC y en BP, AQ : QC = 5 : 3 y BP : PQ = 2 : 1")
V.ok(all(c in fig for c in ("(2.1,1.25)", "(0.75,1.875)", "(4.8,0)", "(1.2,3)", "x=7.2mm"))
     and all(float(lo) <= float(v) <= float(hi)
             for (v, lo, hi) in ((Pf[0], 0, 4.8), (Pf[1], 0, 3), (Qf[0], 0, 4.8), (Qf[1], 0, 3)))
     and (R(24, 5) * R(72, 10)) < 40 and float(R(24, 5) * R(72, 10)) + 6 <= 41.9,
     "figura: los puntos del .tex coinciden con los verificados y caben en la ventana; ancho 4.8 × 7.2 = 34.6 mm (+ rótulos ≤ 41.9 mm)")
# el pie de la figura: P interior; las áreas de los rótulos son las de los triángulos opuestos; BP corta AC en Q
V.ok(interior(Af, Bf, Cf, Pf) and alf == area_s(Pf, Bf, Cf) and bef == area_s(Pf, Cf, Af) and gaf == area_s(Pf, Af, Bf),
     "figura (pie): α = [PBC], β = [PCA], γ = [PAB] y P interior")

V.fin()
