"""Verificación de la Herramienta «Circunferencias secantes» (GEO.SECANT).

Se coloca O1 = (0, 0) y O2 = (d, 0) y se mide cada afirmación sobre una malla de ternas (R1, R2, d)
con |R1 - R2| < d < R1 + R2 (incluye lentes con un centro dentro del otro disco, con beta obtuso, y
radios iguales). Las identidades se comprueban además con SymPy; el área de la lente y de la unión se
comparan con integrales numéricas independientes (mpmath); y se repasan las cifras de «Cuándo sirve»,
«Cuándo no sirve», la figura y la remisión a MEXT 2014 · Sección 2 contra su clave oficial.

Uso:  python contenido/herramientas/GEO.SECANT/verificar.py
"""
import math
import random
import re
import sys
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
H = "herramienta"
PI = math.pi
EPS = 1e-9
mp.mp.dps = 25
RAIZ = Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------------------------------------
# Geometría numérica: O1 = (0, 0), O2 = (d, 0); P arriba, Q = reflejo de P respecto de la recta O1O2
# ---------------------------------------------------------------------------------------------
def figura(R1, R2, d):
    xP = (d * d + R1 * R1 - R2 * R2) / (2 * d)
    yP = math.sqrt(R1 * R1 - xP * xP)
    return {"R1": R1, "R2": R2, "d": d, "O1": (0.0, 0.0), "O2": (d, 0.0), "P": (xP, yP), "Q": (xP, -yP), "M": (xP, 0.0)}


def ang(p, o, q):
    """Ángulo convexo p-o-q en [0, pi]."""
    ux, uy, vx, vy = p[0] - o[0], p[1] - o[1], q[0] - o[0], q[1] - o[1]
    return math.atan2(abs(ux * vy - uy * vx), ux * vx + uy * vy)


def unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def phi_de(g):
    return ang(g["O1"], g["P"], g["O2"])


def betas(g):
    return ang(g["O2"], g["O1"], g["P"]), ang(g["O1"], g["O2"], g["P"])


def S_formula(g):
    b1, b2 = betas(g)
    return g["R1"]**2 * b1 + g["R2"]**2 * b2 - g["R1"] * g["R2"] * math.sin(phi_de(g))


def alturas(R1, R2, d, x):
    h1 = mp.sqrt(max(R1**2 - x**2, 0))
    h2 = mp.sqrt(max(R2**2 - (x - d)**2, 0))
    return h1, h2


def lente_numerica(R1, R2, d):
    """Área de D1 ∩ D2 por integración de la altura 2·min(h1, h2) (cualquier posición relativa)."""
    lo, hi = max(-R1, d - R2), min(R1, d + R2)
    if lo >= hi:
        return mp.mpf(0)
    xP = (d * d + R1 * R1 - R2 * R2) / (2 * d)
    cortes = [lo] + ([xP] if lo < xP < hi else []) + [hi]
    return mp.quad(lambda x: 2 * min(*alturas(R1, R2, d, x)), cortes)


def union_numerica(R1, R2, d):
    """Área de D1 ∪ D2: en cada abscisa los dos intervalos están centrados en y = 0, así que la altura es 2·max(h1, h2)."""
    xs = sorted({-R1, d - R2, R1, d + R2, (d * d + R1 * R1 - R2 * R2) / (2 * d)})
    xs = [x for x in xs if min(-R1, d - R2) <= x <= max(R1, d + R2)]
    return mp.quad(lambda x: 2 * max(*alturas(R1, R2, d, x)), xs)


radios = (0.5, 1.0, 1.5, 2.0, 3.0, 5.0, math.sqrt(3), math.sqrt(10))
MALLA = []
for R1 in radios:
    for R2 in radios:
        lo, hi = abs(R1 - R2), R1 + R2
        for t in (0.03, 0.2, 0.4, 0.5, 0.6, 0.8, 0.97):
            MALLA.append(figura(R1, R2, lo + t * (hi - lo)))
for R1, R2, d in ((5, 3, 3), (math.sqrt(3), 1, 1), (2, 2, 2), (5, math.sqrt(10), 3 * math.sqrt(5)), (1, 0.8, 1.1)):
    MALLA.append(figura(R1, R2, d))
HAY_OBTUSO = any(max(betas(g)) > PI / 2 + 0.1 for g in MALLA)
HAY_DENTRO = any(g["d"] < max(g["R1"], g["R2"]) for g in MALLA)

# Símbolos
R1s, R2s, ds, ph = sp.symbols("R1 R2 d phi", positive=True)
xP_s = (ds**2 + R1s**2 - R2s**2) / (2 * ds)
yP2_s = sp.simplify(R1s**2 - xP_s**2)

# ---------------------------------------------------------------------------------------------
# Renglón 1: mediatriz de PQ
# ---------------------------------------------------------------------------------------------
V.ok(len(MALLA) > 400 and HAY_OBTUSO and HAY_DENTRO and all(
        abs(math.dist(g["P"], g["O1"]) - g["R1"]) < EPS and abs(math.dist(g["Q"], g["O1"]) - g["R1"]) < EPS
        and abs(math.dist(g["P"], g["O2"]) - g["R2"]) < EPS and abs(math.dist(g["Q"], g["O2"]) - g["R2"]) < EPS
        and abs(math.dist(g["M"], g["P"]) - math.dist(g["M"], g["Q"])) < EPS
        and abs(dot((g["P"][0] - g["Q"][0], g["P"][1] - g["Q"][1]), (g["O2"][0] - g["O1"][0], g["O2"][1] - g["O1"][1]))) < EPS
        and g["M"][1] == g["O1"][1] == g["O2"][1] and g["d"] > 0 for g in MALLA),
     "O1 y O2 equidistan de P y de Q; PQ ⟂ O1O2 y su punto medio M está sobre O1O2 (malla con β obtuso y con un centro dentro del otro disco)",
     en=(H, "ambos centros equidistan de"))
# Los dos puntos comunes son únicos: se resuelve el sistema con SymPy en tres casos exactos
XX, YY = sp.symbols("XX YY", real=True)
ok_sis = True
for (a, b, c) in ((5, 3, 4), (2, 2, 2), (3, 1, 3)):
    sol = sp.solve([XX**2 + YY**2 - a**2, (XX - c)**2 + YY**2 - b**2], [XX, YY], dict=True)
    g = figura(a, b, c)
    ok_sis &= (len(sol) == 2 and all(abs(float(s_[XX]) - g["P"][0]) < 1e-9 for s_ in sol)
               and abs(float(sol[0][YY]) + float(sol[1][YY])) < 1e-9 and abs(abs(float(sol[0][YY])) - g["P"][1]) < 1e-9)
V.ok(ok_sis, "el sistema de las dos circunferencias da exactamente dos soluciones (xP, ±yP) en los casos exactos 5-3-4, 2-2-2 y 3-1-3")

# ---------------------------------------------------------------------------------------------
# Renglón 2: P no está sobre la recta de los centros; φ en (0, π); simetría
# ---------------------------------------------------------------------------------------------
V.ok(sp.simplify(yP2_s - ((R1s + R2s)**2 - ds**2) * (ds**2 - (R1s - R2s)**2) / (4 * ds**2)) == 0
     and all(g["P"][1] > 1e-6 for g in MALLA)
     and sorted(sp.solve(sp.Eq(yP2_s.subs({R1s: 3, R2s: 5}), 0), ds)) == [2, 8]        # R1 = 3, R2 = 5, d > 0: d = |R1 − R2| y d = R1 + R2
     and sorted(sp.solve(sp.Eq(yP2_s.subs({R1s: 7, R2s: 2}), 0), ds)) == [5, 9],
     "yP² = ((R1 + R2)² − d²)(d² − (R1 − R2)²)/(4d²): con d > 0 se anula solo para d = R1 + R2 y d = |R1 − R2| (casos 3-5 y 7-2); en la malla yP > 0",
     en=(H, "si lo estuviera"))
V.ok(all(0 < phi_de(g) < PI and abs(ang(g["O1"], g["Q"], g["O2"]) - phi_de(g)) < EPS for g in MALLA),
     "φ = ∠O1PO2 está en (0, π) y ∠O1QO2 = φ (simetría respecto de O1O2)")

# ---------------------------------------------------------------------------------------------
# Renglón 3: ley de cosenos (con cos φ calculado de los vectores P→O1 y P→O2, no de la propia ley)
# ---------------------------------------------------------------------------------------------
xP, yP = sp.symbols("xP yP", real=True)
v1, v2 = sp.Matrix([-xP, -yP]), sp.Matrix([ds - xP, -yP])
cosphi_vec = v1.dot(v2) / (R1s * R2s)
ley = sp.expand(R1s**2 + R2s**2 - 2 * R1s * R2s * cosphi_vec - ds**2)
ley = sp.simplify(sp.expand(ley.subs(yP**2, R1s**2 - xP**2)).subs(xP, xP_s))      # |P|² = R1²; xP de la resta de circunferencias
V.ok(ley == 0 and all(abs(g["d"]**2 - (g["R1"]**2 + g["R2"]**2 - 2 * g["R1"] * g["R2"] * math.cos(phi_de(g)))) < 1e-9 for g in MALLA),
     "d² = R1² + R2² − 2R1R2 cos φ, con cos φ = (P→O1)·(P→O2)/(R1R2): identidad simbólica y en toda la malla",
     en=(H, "\\M{d^2 = R_1^2 + R_2^2 - 2R_1R_2\\cos\\varphi}"))

# ---------------------------------------------------------------------------------------------
# Renglones 4: recíproco
# ---------------------------------------------------------------------------------------------
c_ = sp.cos(ph)
id1 = sp.simplify(sp.expand((R1s + R2s)**2 - (R1s**2 + R2s**2 - 2 * R1s * R2s * c_) - 2 * R1s * R2s * (1 + c_)))
id2 = sp.simplify(sp.expand((R1s**2 + R2s**2 - 2 * R1s * R2s * c_) - (R1s - R2s)**2 - 2 * R1s * R2s * (1 - c_)))
random.seed(14)
ok_rec = True
for _ in range(500):
    a, b, f = random.uniform(0.2, 6), random.uniform(0.2, 6), random.uniform(0.01, PI - 0.01)
    dd = math.sqrt(a * a + b * b - 2 * a * b * math.cos(f))
    g = figura(a, b, dd)
    ok_rec &= abs(a - b) < dd < a + b and abs(phi_de(g) - f) < 1e-7          # y las circunferencias resultantes dan de nuevo φ
V.ok(id1 == 0 and ok_rec,
     "(R1 + R2)² − d² = 2R1R2(1 + cos φ) (identidad); 500 ternas (R1, R2, φ) al azar dan |R1 − R2| < d < R1 + R2 y circunferencias cuyo ángulo es de nuevo φ",
     en=(H, "Recíprocamente, dados $R_1, R_2$"))
V.ok(id2 == 0, "d² − (R1 − R2)² = 2R1R2(1 − cos φ) (identidad) y es positivo porque cos φ < 1 en (0, π)",
     en=(H, "d^2 - (R_1 - R_2)^2 = 2R_1R_2(1 - \\cos\\varphi) > 0"))

# ---------------------------------------------------------------------------------------------
# Renglones 5: longitud de la cuerda
# ---------------------------------------------------------------------------------------------
cos_ley = (R1s**2 + R2s**2 - ds**2) / (2 * R1s * R2s)
V.ok(all(abs(0.5 * g["R1"] * g["R2"] * math.sin(phi_de(g)) - 0.5 * g["d"] * g["P"][1]) < 1e-9 for g in MALLA)
     and sp.simplify(yP2_s * ds**2 - (R1s * R2s)**2 * (1 - cos_ley**2)) == 0,
     "(1/2)R1R2 sin φ = (1/2) d·PM (área de O1PO2 de dos modos, PM = yP); simbólicamente yP² d² = R1²R2² sin² φ",
     en=(H, "se escribe de dos modos"))
V.ok(all(abs(math.dist(g["P"], g["Q"]) - 2 * g["P"][1]) < EPS
         and abs(math.dist(g["P"], g["Q"]) - 2 * g["R1"] * g["R2"] * math.sin(phi_de(g)) / g["d"]) < 1e-9 for g in MALLA),
     "PQ = 2PM = 2R1R2 sin φ/d en toda la malla",
     en=(H, "\\M{\\mathrm{PQ} = 2\\,\\mathrm{PM}"))

# ---------------------------------------------------------------------------------------------
# Renglón 6: el disco y el semiplano de la tangente
# ---------------------------------------------------------------------------------------------
x1, x2, a_, R_ = sp.symbols("x1 x2 a R", real=True)
u = sp.Matrix([sp.cos(a_), sp.sin(a_)])
X = sp.Matrix([x1, x2])
dif = sp.simplify(((X - R_ * u).dot(X - R_ * u)) - R_**2 - (X.dot(X) - 2 * R_ * X.dot(u)))
okR = True
for g in MALLA:
    P = g["P"]
    for O, R in ((g["O1"], g["R1"]), (g["O2"], g["R2"])):
        uu = unit((O[0] - P[0], O[1] - P[1]))
        okR &= abs(O[0] - P[0] - R * uu[0]) < EPS and abs(O[1] - P[1] - R * uu[1]) < EPS      # O_i = R_i u_i (con origen en P)
V.ok(dif == 0 and okR,
     "|x − R u|² − R² = |x|² − 2R x·u para |u| = 1 (identidad), y O_i − P = R_i u_i en toda la malla",
     en=(H, "sean $\\vec{u}_1$ y $\\vec{u}_2$ los vectores unitarios"))

# ---------------------------------------------------------------------------------------------
# Renglón 7: cada disco en su semiplano; la cuña W fuera de ambos discos
# ---------------------------------------------------------------------------------------------
random.seed(7)
ok7 = True
cuenta_w = 0
for g in MALLA[:150]:
    P = g["P"]
    u1 = unit((g["O1"][0] - P[0], g["O1"][1] - P[1]))
    u2 = unit((g["O2"][0] - P[0], g["O2"][1] - P[1]))
    for _ in range(200):
        for O, uu, R in ((g["O1"], u1, g["R1"]), (g["O2"], u2, g["R2"])):
            r_, t_ = R * math.sqrt(random.random()), random.uniform(0, 2 * PI)
            Xp = (O[0] + r_ * math.cos(t_) - P[0], O[1] + r_ * math.sin(t_) - P[1])
            ok7 &= dot(Xp, uu) >= dot(Xp, Xp) / (2 * R) - 1e-9 >= -1e-9
        Xw = (random.uniform(-6, 6), random.uniform(-6, 6))
        if dot(Xw, u1) < 0 and dot(Xw, u2) < 0:
            cuenta_w += 1
            ok7 &= math.dist((P[0] + Xw[0], P[1] + Xw[1]), g["O1"]) > g["R1"] and math.dist((P[0] + Xw[0], P[1] + Xw[1]), g["O2"]) > g["R2"]
V.ok(ok7 and cuenta_w > 500,
     f"cada disco cumple x·u_i ≥ |x|²/(2R_i) ≥ 0 (semiplano del centro) y {cuenta_w} puntos de la cuña W quedan fuera de los dos discos",
     en=(H, "Cada disco queda, pues"))

# ---------------------------------------------------------------------------------------------
# Renglones 8-9: ángulo de W
# ---------------------------------------------------------------------------------------------
phs = sp.Symbol("phi", positive=True)
w1, w2 = sp.Matrix([0, -1]), sp.Matrix([-sp.sin(phs), sp.cos(phs)])
uu1, uu2 = sp.Matrix([1, 0]), sp.Matrix([sp.cos(phs), sp.sin(phs)])
V.ok(w1.dot(uu1) == 0 and sp.simplify(w1.dot(uu2) + sp.sin(phs)) == 0
     and sp.simplify(w2.dot(uu2)) == 0 and sp.simplify(w2.dot(uu1) + sp.sin(phs)) == 0
     and w1.dot(w1) == 1 and sp.simplify(w2.dot(w2)) == 1
     and all(0 < f < PI and math.sin(f) > 0 for f in (0.2, 1.0, PI / 2, 2.0, 3.0)),
     "los rayos (0, −1) y (−sin φ, cos φ) son unitarios, están sobre las tangentes (x·u1 = 0 y x·u2 = 0) y cumplen el otro producto = −sin φ < 0: son los lados de W",
     en=(H, "Con $\\vec{u}_1 = (1, 0)$"))
V.ok(sp.simplify(w1.dot(w2) + sp.cos(phs)) == 0
     and all(abs(math.acos(-math.cos(f)) - (PI - f)) < 1e-12 and abs(math.acos(math.cos(PI - f)) - (PI - f)) < 1e-12 for f in (0.2, 1.0, PI / 2, 2.0, 3.0)),
     "cos ψ = (0, −1)·(−sin φ, cos φ) = −cos φ = cos(π − φ) y, con ψ, π − φ en (0, π), ψ = π − φ",
     en=(H, "\\cos\\psi = \\cos(\\pi - \\varphi)"))

# ---------------------------------------------------------------------------------------------
# Renglón 10: las cuatro cuñas de las tangentes; la lente es la cuña (+, +)
# ---------------------------------------------------------------------------------------------
ok10 = True
muestras = 7200
for g in MALLA:
    P = g["P"]
    u1 = unit((g["O1"][0] - P[0], g["O1"][1] - P[1]))
    u2 = unit((g["O2"][0] - P[0], g["O2"][1] - P[1]))
    phi = phi_de(g)
    medida = {}
    for k in range(muestras):
        t = 2 * PI * (k + 0.5) / muestras
        w = (math.cos(t), math.sin(t))
        signo = (dot(w, u1) > 0, dot(w, u2) > 0)
        medida[signo] = medida.get(signo, 0) + 2 * PI / muestras
    ok10 &= (abs(medida[(True, True)] - (PI - phi)) < 2e-3 and abs(medida[(False, False)] - (PI - phi)) < 2e-3
             and abs(medida[(True, False)] - phi) < 2e-3 and abs(medida[(False, True)] - phi) < 2e-3)
    # cerca de P, un punto está en la lente si y solo si su dirección cae en la cuña (+, +)
    r_ = 1e-6
    for k in range(360):
        t = 2 * PI * (k + 0.37) / 360
        w = (math.cos(t), math.sin(t))
        if min(abs(dot(w, u1)), abs(dot(w, u2))) < 1e-3:
            continue
        pt = (P[0] + r_ * w[0], P[1] + r_ * w[1])
        en_lente = math.dist(pt, g["O1"]) <= g["R1"] and math.dist(pt, g["O2"]) <= g["R2"]
        ok10 &= en_lente == (dot(w, u1) > 0 and dot(w, u2) > 0)
V.ok(ok10,
     "en toda la malla: de las cuatro cuñas de las tangentes en P, la (−, −) y la (+, +) miden π − φ y las otras dos miden φ; cerca de P la lente es la cuña (+, +)",
     en=(H, "La lente está en"))

# ---------------------------------------------------------------------------------------------
# Renglones 11-12: coordenadas con O1 = (0, 0), O2 = (d, 0); β1, β2; cos β
# ---------------------------------------------------------------------------------------------
ok11 = True
for g in MALLA:
    b1, b2 = betas(g)
    xPn, yPn = g["P"]
    ok11 &= (abs(xPn - g["R1"] * math.cos(b1)) < 1e-9 and abs(g["d"] - xPn - g["R2"] * math.cos(b2)) < 1e-9
             and abs(yPn - g["R1"] * math.sin(b1)) < 1e-9 and abs(yPn - g["R2"] * math.sin(b2)) < 1e-9
             and abs(b1 + b2 + phi_de(g) - PI) < 1e-9 and 0 < b1 < PI and 0 < b2 < PI)
V.ok(ok11,
     "x_P = R1 cos β1, d − x_P = R2 cos β2, y_P = R1 sin β1 = R2 sin β2 y β1 + β2 + φ = π en toda la malla (β obtuso incluido)",
     en=(H, "la definición de $\\beta_1$ y $\\beta_2$ da"))
V.ok(ok11, "y_P = R1 sin β1 = R2 sin β2 (misma malla)", en=(H, "\\M{y_P = R_1\\sin\\beta_1 = R_2\\sin\\beta_2}"))
Xs, Ys = sp.symbols("X Y", real=True)
resta = sp.expand((Xs**2 + Ys**2 - R1s**2) - ((Xs - ds)**2 + Ys**2 - R2s**2))
V.ok(sp.simplify(resta - (2 * ds * Xs - ds**2 - R1s**2 + R2s**2)) == 0
     and sp.simplify(2 * ds * xP_s - ds**2 - (R1s**2 - R2s**2)) == 0
     and sp.simplify(xP_s / R1s - (R1s**2 + ds**2 - R2s**2) / (2 * R1s * ds)) == 0
     and sp.simplify((ds - xP_s) / R2s - (R2s**2 + ds**2 - R1s**2) / (2 * R2s * ds)) == 0
     and all(abs(math.cos(betas(g)[0]) - (g["R1"]**2 + g["d"]**2 - g["R2"]**2) / (2 * g["R1"] * g["d"])) < 1e-9
             and abs(math.cos(betas(g)[1]) - (g["R2"]**2 + g["d"]**2 - g["R1"]**2) / (2 * g["R2"] * g["d"])) < 1e-9 for g in MALLA),
     "restando las ecuaciones: 2d x_P − d² = R1² − R2²; cos β1 = x_P/R1 = (R1² + d² − R2²)/(2R1 d) y cos β2 = (d − x_P)/R2 = (R2² + d² − R1²)/(2R2 d)",
     en=(H, "Restando $\\lvert\\mathrm{P} - \\mathrm{O}_2\\rvert^2"))
V.ok(all(abs(math.cos(betas(g)[0]) - (g["R1"]**2 + g["d"]**2 - g["R2"]**2) / (2 * g["R1"] * g["d"])) < 1e-9
         and abs(math.cos(betas(g)[1]) - (g["R2"]**2 + g["d"]**2 - g["R1"]**2) / (2 * g["R2"] * g["d"])) < 1e-9 for g in MALLA),
     "cos β1 = (R1² + d² − R2²)/(2R1 d) y cos β2 = (R2² + d² − R1²)/(2R2 d) del Resultado, con β_i medidos en la figura (malla)",
     en=(H, "\\cos\\beta_1=\\dfrac{R_1^2+d^2-R_2^2}{2R_1d}"))

# ---------------------------------------------------------------------------------------------
# Renglones 13-14: diferencia de potencias y descomposición de la lente
# ---------------------------------------------------------------------------------------------
V.ok(sp.simplify(((Xs**2 + Ys**2 - R1s**2) - ((Xs - ds)**2 + Ys**2 - R2s**2)) - 2 * ds * (Xs - xP_s)) == 0,
     "p1 − p2 = 2d(x − x_P) (identidad en x, y, R1, R2, d)",
     en=(H, "Para $\\mathrm{X} = (x, y)$ sean"))
random.seed(21)
ok14 = True
n_d1 = n_d2 = n_union = 0
for g in MALLA:
    R1, R2, d, xPn = g["R1"], g["R2"], g["d"], g["P"][0]
    for _ in range(150):
        xx, yy = random.uniform(-R1 - 0.2, max(R1, d + R2) + 0.2), random.uniform(-max(R1, R2) - 0.2, max(R1, R2) + 0.2)
        en1 = math.hypot(xx, yy) <= R1
        en2 = math.hypot(xx - d, yy) <= R2
        if en1 and xx >= xPn:
            n_d1 += 1
            ok14 &= en2                                           # D1 ∩ {x ≥ xP} ⊂ D2
        if en2 and xx <= xPn:
            n_d2 += 1
            ok14 &= en1                                           # D2 ∩ {x ≤ xP} ⊂ D1
        ok14 &= (en1 and en2) == ((en1 and xx >= xPn) or (en2 and xx <= xPn))      # lente = unión de los dos segmentos
        n_union += en1 and en2
V.ok(ok14 and n_d1 > 1000 and n_d2 > 1000 and n_union > 1000,
     f"D1 ∩ {{x ≥ x_P}} ⊂ D2 ({n_d1} puntos) y D2 ∩ {{x ≤ x_P}} ⊂ D1 ({n_d2} puntos); la lente es la unión de ambos segmentos ({n_union} puntos de la lente)",
     en=(H, "Sean $D_1$ y $D_2$ los discos"))

# ---------------------------------------------------------------------------------------------
# Renglón 15: ángulo central de cada segmento; área del segmento
# ---------------------------------------------------------------------------------------------
ok15 = True
for g in MALLA:
    b1, b2 = betas(g)
    xPn = g["P"][0]
    for k in range(0, 721):
        th = PI * k / 720
        if abs(th - b1) > 1e-6:
            ok15 &= (g["R1"] * math.cos(th) >= xPn) == (th <= b1)
        if abs(th - b2) > 1e-6:
            ok15 &= (g["d"] - g["R2"] * math.cos(th) <= xPn) == (th <= b2)
def segmento(R, th):
    """Área de {x ≥ R cos(th/2)} dentro del disco de radio R (centrado en el origen), por integración."""
    return mp.quad(lambda x: 2 * mp.sqrt(R**2 - x**2), [R * mp.cos(th / 2), R])
ok15b = all(abs(segmento(R, th) - R**2 * (th - mp.sin(th)) / 2) < 1e-12 for R in (1, 2.5) for th in (0.3, 1.5, PI / 2, PI, 4.0, 5.5, 6.2))
V.ok(ok15 and ok15b,
     "los puntos de C1 (a un ángulo θ de +x) con x ≥ x_P son los de θ ≤ β1, y los de C2 con x ≤ x_P los de θ ≤ β2 (malla); el segmento de ángulo central θ mide R²(θ − sin θ)/2, también para θ > π (integral)",
     en=(H, "Un punto de $C_1$ a un ángulo"))

# ---------------------------------------------------------------------------------------------
# Renglones 16-20: S como suma de los dos segmentos y su simplificación
# ---------------------------------------------------------------------------------------------
b_ = sp.Symbol("b", real=True)
V.ok(all(abs(S_formula(g) - lente_numerica(g["R1"], g["R2"], g["d"])) < 1e-8 for g in MALLA)
     and all(abs(g["R1"]**2 * (betas(g)[0] - math.sin(betas(g)[0]) * math.cos(betas(g)[0]))
                 + g["R2"]**2 * (betas(g)[1] - math.sin(betas(g)[1]) * math.cos(betas(g)[1])) - S_formula(g)) < 1e-9 for g in MALLA),
     "S = ½R1²(2β1 − sin 2β1) + ½R2²(2β2 − sin 2β2) = R1²β1 + R2²β2 − R1R2 sin φ, contra la integral numérica del área de D1 ∩ D2, en toda la malla",
     en=[(H, "\\Ini[Lente:]{S}"), (H, "S=R_1^2\\beta_1+R_2^2\\beta_2-R_1R_2\\sin\\varphi")])
V.ok(sp.simplify(sp.Rational(1, 2) * R1s**2 * (2 * b_ - sp.sin(2 * b_)) - R1s**2 * (b_ - sp.sin(b_) * sp.cos(b_))) == 0,
     "½R²(2β − sin 2β) = R²(β − sin β cos β) (identidad), de modo que S = R1²β1 + R2²β2 − T",
     en=(H, "\\Sig{= R_1^2\\beta_1 + R_2^2\\beta_2 - T}"))
okT = True
for g in MALLA:
    b1, b2 = betas(g)
    T = g["R1"]**2 * math.sin(b1) * math.cos(b1) + g["R2"]**2 * math.sin(b2) * math.cos(b2)
    xPn, yPn = g["P"]
    okT &= (abs(T - (yPn * xPn + yPn * (g["d"] - xPn))) < 1e-9 and abs(T - g["d"] * yPn) < 1e-9
            and abs(g["d"] * yPn - g["R1"] * g["R2"] * math.sin(phi_de(g))) < 1e-9 and abs(S_formula(g) - (g["R1"]**2 * b1 + g["R2"]**2 * b2 - T)) < 1e-9)
V.ok(okT, "T = R1² sin β1 cos β1 + R2² sin β2 cos β2 = y_P x_P + y_P (d − x_P) = d y_P = PM·d = R1R2 sin φ (malla)",
     en=[(H, "\\Ini{T}{= R_1^2\\sin"), (H, "\\Sig{= y_P\\,x_P"), (H, "\\Sig{= d\\,y_P")])

# ---------------------------------------------------------------------------------------------
# Renglón 21: eje radical
# ---------------------------------------------------------------------------------------------
e1, f1, g1, e2, f2, g2 = sp.symbols("e1 f1 g1 e2 f2 g2", real=True)
C1e = Xs**2 + Ys**2 + e1 * Xs + f1 * Ys + g1
C2e = Xs**2 + Ys**2 + e2 * Xs + f2 * Ys + g2
O1c, O2c = sp.Matrix([-e1 / 2, -f1 / 2]), sp.Matrix([-e2 / 2, -f2 / 2])
random.seed(3)
ok21 = True
for _ in range(60):
    c1 = (random.randint(-4, 4), random.randint(-4, 4)); c2 = (random.randint(-4, 4), random.randint(-4, 4))
    r1, r2 = random.randint(2, 6), random.randint(2, 6)
    dd = math.dist(c1, c2)
    if not abs(r1 - r2) + 0.3 < dd < r1 + r2 - 0.3:
        continue
    E1, F1, G1 = -2 * c1[0], -2 * c1[1], c1[0]**2 + c1[1]**2 - r1**2
    E2, F2, G2 = -2 * c2[0], -2 * c2[1], c2[0]**2 + c2[1]**2 - r2**2
    sol = sp.solve([C1e.subs({e1: E1, f1: F1, g1: G1}), C2e.subs({e2: E2, f2: F2, g2: G2})], [Xs, Ys], dict=True)
    ok21 &= len(sol) == 2 and all(abs(float(((E1 - E2) * s[Xs] + (F1 - F2) * s[Ys] + G1 - G2))) < 1e-9 for s in sol)
V.ok(sp.expand(C1e - C2e - ((e1 - e2) * Xs + (f1 - f2) * Ys + g1 - g2)) == 0
     and sp.simplify(sp.Matrix([e1 - e2, f1 - f2]) + 2 * (O1c - O2c)) == sp.zeros(2, 1) and ok21,
     "C1 − C2 = (e1 − e2)x + (f1 − f2)y + g1 − g2; (e1 − e2, f1 − f2) = −2(O1 − O2); P y Q (resueltos con SymPy en circunferencias secantes con coeficientes enteros) cumplen la recta",
     en=(H, "Restando las ecuaciones de $C_1$ y $C_2$"))
cx, cy, rr_ = sp.symbols("cx cy rr", real=True)
V.ok(sp.expand((Xs - cx)**2 + (Ys - cy)**2 - rr_**2 - (Xs**2 + Ys**2 + (-2 * cx) * Xs + (-2 * cy) * Ys + (cx**2 + cy**2 - rr_**2))) == 0,
     "(x − cx)² + (y − cy)² = r² es x² + y² + ex + fy + g = 0 con e = −2cx, f = −2cy, g = cx² + cy² − r²: toda circunferencia tiene esa forma y su centro es (−e/2, −f/2)")

# ---------------------------------------------------------------------------------------------
# Resultado: ortogonalidad
# ---------------------------------------------------------------------------------------------
V.ok(all(abs(phi_de(figura(a, b, math.sqrt(a * a + b * b))) - PI / 2) < 1e-9 for a in radios for b in radios)
     and sp.simplify(sp.solve(sp.Eq(R1s**2 + R2s**2 - 2 * R1s * R2s * sp.cos(sp.pi / 2), ds**2), ds)[0] ** 2 - (R1s**2 + R2s**2)) == 0,
     "φ = π/2 ⇔ d² = R1² + R2²: cos φ = 0 en la ley de cosenos, y las circunferencias con d² = R1² + R2² (malla) tienen φ = π/2",
     en=[(H, "\\varphi=\\frac{\\pi}{2}"), (H, "d^2=R_1^2+R_2^2$")])
# Resultado: ángulos β del área en el enunciado (rango)
V.ok(all(0 < b < PI for g in MALLA for b in betas(g)), "β1 y β2 están en (0, π) en toda la malla",
     en=(H, "\\beta_1=\\angle\\mathrm{O}_2\\mathrm{O}_1\\mathrm{P}$"))

# ---------------------------------------------------------------------------------------------
# Cuándo sirve (1): límites, monotonía del trinomio; remisión a B2014-2 (planteamiento) contra su clave
# ---------------------------------------------------------------------------------------------
dsq = R1s**2 + R2s**2 - 2 * R1s * R2s * sp.cos(ph)
V.ok(sp.simplify(sp.limit(dsq, ph, sp.pi) - (R1s + R2s)**2) == 0 and sp.simplify(sp.limit(dsq, ph, 0) - (R1s - R2s)**2) == 0
     and sp.simplify(sp.diff(dsq, ph) - 2 * R1s * R2s * sp.sin(ph)) == 0
     and sp.Poly(dsq, R2s).degree() == 2 and sp.Poly(dsq, R2s).LC() == 1
     and sp.Poly(dsq, R1s).degree() == 2 and sp.Poly(dsq, R1s).LC() == 1,
     "φ → π (ψ → 0): d² → (R1 + R2)²; φ → 0 (ψ → π): d² → (R1 − R2)²; d² crece con φ (derivada 2R1R2 sin φ > 0) y es un trinomio cuadrático mónico en cada radio",
     )
probs = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
p14 = probs["B2014-2"]
cl = p14["clave"].split(" | ")
r_ = sp.Symbol("r", positive=True)
d2_ = dsq.subs({R1s: 1, R2s: r_, ph: sp.pi / 3})
rmin = sp.solve(sp.diff(d2_, r_), r_)[0]
gcita = figura(1.0, 0.5, math.sqrt(0.75))
V.ok("120" in p14["enunciado"] and "outside" in p14["enunciado"] and "tangent" in p14["enunciado"]
     and sp.simplify(d2_ - (r_**2 - r_ + 1)) == 0 and cl[0].replace(" ", "") == r"\sqrt{r^2-r+1}"
     and str(rmin) == "1/2" and cl[1].replace(" ", "") == r"\dfrac{1}{2}" and abs(phi_de(gcita) - PI / 3) < 1e-9
     and abs(S_formula(gcita) - (7 * PI / 24 - math.sqrt(3) / 4)) < 1e-12
     and abs(lente_numerica(1.0, 0.5, math.sqrt(0.75)) - (7 * PI / 24 - math.sqrt(3) / 4)) < 1e-9
     and cl[2].replace(" ", "") == r"\dfrac{7}{24}\pi-\dfrac{\sqrt{3}}{4}",
     "cita MEXT 2014 · Sección 2: ψ = 120° exterior ⇒ φ = 60°; la ley de cosenos y la fórmula de la lente reproducen las tres casillas de la clave oficial (el texto solo describe el planteamiento, sin imprimir resultados)")
# comprobación de «un ψ pequeño ... casi tangentes por fuera»
V.ok(all(abs(math.sqrt(a * a + b * b - 2 * a * b * math.cos(PI - 1e-4)) - (a + b)) < 2e-4 * (a + b)
         and abs(math.sqrt(a * a + b * b - 2 * a * b * math.cos(1e-4)) - abs(a - b)) < 2e-4 * (a + b) for a in radios for b in radios),
     "ψ = 10⁻⁴ (φ = π − 10⁻⁴) da d ≈ R1 + R2 y ψ = π − 10⁻⁴ (φ = 10⁻⁴) da d ≈ |R1 − R2| (error relativo < 2·10⁻⁴) para todos los pares de radios de la malla")

# ---------------------------------------------------------------------------------------------
# Cuándo sirve (2): área, unión, β obtuso, cota S < π min(R)²
# ---------------------------------------------------------------------------------------------
gc = figura(math.sqrt(3), 1.0, 1.0)
b1c, b2c = betas(gc)
Sc = 7 * PI / 6 - math.sqrt(3) / 2
V.ok(abs(b1c - PI / 6) < 1e-12 and abs(b2c - 2 * PI / 3) < 1e-12 and gc["d"] < gc["R1"]
     and abs(S_formula(gc) - Sc) < 1e-12 and abs(lente_numerica(math.sqrt(3), 1.0, 1.0) - Sc) < 1e-9
     and sp.simplify(sp.Rational(7, 6) * sp.pi - sp.sqrt(3) / 2
                     - (3 * (sp.pi / 6) + 1 * (2 * sp.pi / 3) - sp.sqrt(3) * 1 * sp.sin(sp.pi / 6))) == 0,
     "R1 = √3, R2 = d = 1: O2 queda dentro de C1 (d < R1), β1 = π/6, β2 = 2π/3 (obtuso), φ = π/6 y S = 7π/6 − √3/2 (fórmula e integral numérica)",
     en=[(H, "R_1=\\sqrt{3}"), (H, "R_2=d=1"), (H, "\\beta_1=\\frac{\\pi}{6}"), (H, "\\beta_2=\\frac{2\\pi}{3}"),
         (H, "S=\\frac{7\\pi}{6}-\\frac{\\sqrt{3}}{2}")])
V.ok(all(0 < S_formula(g) < PI * min(g["R1"], g["R2"])**2 for g in MALLA),
     "0 < S < π·min(R1, R2)² en toda la malla",
     en=(H, "0<S<\\pi\\min\\{R_1,R_2\\}^2"))
V.ok(all(abs(PI * g["R1"]**2 + PI * g["R2"]**2 - S_formula(g) - union_numerica(g["R1"], g["R2"], g["d"])) < 1e-8 for g in MALLA[::7]),
     "área de la unión = πR1² + πR2² − S (integral numérica de la unión, en una de cada siete ternas de la malla)")

# ---------------------------------------------------------------------------------------------
# Cuándo sirve (3): cuerda común de x²+y² = 25 y x²+y²−12x−6y+35 = 0
# ---------------------------------------------------------------------------------------------
Ca = Xs**2 + Ys**2 - 25
Cb = Xs**2 + Ys**2 - 12 * Xs - 6 * Ys + 35
resta3 = sp.expand(Ca - Cb)
pts = sp.solve([Ca, Cb], [Xs, Ys], dict=True)
P3, Q3 = (3, 4), (5, 0)
R2b = sp.sqrt(sp.Integer(36 + 9 - 35))
d3 = sp.sqrt(sp.Integer(36 + 9))
cosphi3 = (25 + R2b**2 - d3**2) / (2 * 5 * R2b)
sinphi3 = sp.sqrt(1 - cosphi3**2)
V.ok(sp.simplify(resta3 - (12 * Xs + 6 * Ys - 60)) == 0 and sp.expand(12 * Xs + 6 * Ys - 60) == 6 * sp.expand(2 * Xs + Ys - 10)
     and {(p[Xs], p[Ys]) for p in pts} == {P3, Q3}
     and sp.simplify(sp.sqrt(sp.Integer((P3[0] - Q3[0])**2 + (P3[1] - Q3[1])**2)) - 2 * sp.sqrt(5)) == 0
     and sp.sqrt(25 - 20) * 2 == 2 * sp.sqrt(5) and sp.sqrt(20) == 2 * sp.sqrt(5)
     and sp.simplify(sp.Abs(-10) / sp.sqrt(5) - sp.sqrt(20)) == 0              # distancia de O1 = (0,0) a 2x + y − 10 = 0
     and sp.simplify(2 * 5 * R2b * sinphi3 / d3 - 2 * sp.sqrt(5)) == 0,
     "C1 − C2 = 12x + 6y − 60 = 6(2x + y − 10); P(3, 4) y Q(5, 0); PQ = 2√5 = 2√(25 − 20), con √20 = 10/√5 la distancia de O1 a la recta; coincide con 2R1R2 sin φ/d (R2 = √10, d = 3√5)",
     en=[(H, "x^2+y^2=25"), (H, "x^2+y^2-12x-6y+35=0"), (H, "2x+y=10"), (H, "2\\sqrt{25-20}=2\\sqrt{5}")])

# ---------------------------------------------------------------------------------------------
# Cuándo no sirve: tangentes, discos anidados y disjuntos
# ---------------------------------------------------------------------------------------------
R1n, R2n = 3, 5
def S_lim(dv):
    dd = sp.Rational(dv)
    c1 = (R1n**2 + dd**2 - R2n**2) / sp.Integer(2 * R1n) / dd
    c2 = (R2n**2 + dd**2 - R1n**2) / sp.Integer(2 * R2n) / dd
    b1, b2 = sp.acos(c1), sp.acos(c2)
    return R1n**2 * (b1 - sp.sin(b1) * sp.cos(b1)) + R2n**2 * (b2 - sp.sin(b2) * sp.cos(b2))
V.ok(R1n + R2n == 8 and abs(R1n - R2n) == 2
     and (R1n + R2n)**2 - 8**2 == 0 and 2**2 - (R2n - R1n)**2 == 0
     and sp.simplify(yP2_s.subs({R1s: 3, R2s: 5, ds: 8})) == 0 and sp.simplify(yP2_s.subs({R1s: 3, R2s: 5, ds: 2})) == 0
     and sp.simplify(xP_s.subs({R1s: 3, R2s: 5, ds: 8})) == 3 and sp.simplify(xP_s.subs({R1s: 3, R2s: 5, ds: 2})) == -3
     and math.dist((3, 0), (8, 0)) == 5 and math.dist((-3, 0), (2, 0)) == 5
     and sp.simplify(S_lim(8)) == 0 and sp.simplify(S_lim(2) - 9 * sp.pi) == 0 and 9 * sp.pi == sp.pi * R1n**2
     and abs(lente_numerica(3, 5, 8)) < 1e-12 and abs(lente_numerica(3, 5, 2) - 9 * mp.pi) < 1e-9,
     "R1 = 3, R2 = 5: d = 8 y d = 2 son tangentes (y_P = 0, un solo contacto sobre la recta de los centros, en (3, 0) y en (−3, 0)); las intersecciones de los discos miden 0 y 9π = π·R1² (integral)",
     en=[(H, "R_1=3$"), (H, "R_2=5$"), (H, "d=8$"), (H, "d=2$")])
V.ok(abs(lente_numerica(1, 3, 1) - PI) < 1e-9 and abs(lente_numerica(3, 1, 1) - PI) < 1e-9       # d < |R1 − R2|: disco menor
     and lente_numerica(1, 1, 5) == 0 and lente_numerica(2, 1, 4) == 0 and 5 > 1 + 1 and 4 > 2 + 1 and 1 < abs(1 - 3),       # d > R1 + R2: vacía; d < |R1 − R2|
     "d < |R1 − R2| (d = 1, radios 1 y 3): la intersección de los discos es el disco menor (π); d > R1 + R2 (d = 5, radios 1 y 1; d = 4, radios 2 y 1): vacía",
     en=[(H, "d>R_1+R_2$"), (H, "d<\\lvertR_1-R_2\\rvert$")])

# ---------------------------------------------------------------------------------------------
# Figura (figuras/herramienta.tex): R1 = 1, R2 = 0.8, d = 1.1
# ---------------------------------------------------------------------------------------------
fig_tex = (Path(__file__).parent / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
gf = figura(1.0, 0.8, 1.1)
Pf, Qf = gf["P"], gf["Q"]
phif = phi_de(gf)
u1f, u2f = unit((-Pf[0], -Pf[1])), unit((1.1 - Pf[0], -Pf[1]))
th1, th2 = (math.degrees(math.atan2(u[1], u[0])) for u in (u1f, u2f))
# rayos de W (x·u1 < 0, x·u2 < 0) y sus prolongaciones opuestas: tangentes a C1 y C2 en P
t1 = next(t for t in ((-u1f[1], u1f[0]), (u1f[1], -u1f[0])) if dot(t, u2f) < 0)      # lado de W sobre la tangente a C1
t2 = next(t for t in ((-u2f[1], u2f[0]), (u2f[1], -u2f[0])) if dot(t, u1f) < 0)      # lado de W sobre la tangente a C2
a_t1, a_t2 = math.degrees(math.atan2(t1[1], t1[0])), math.degrees(math.atan2(t2[1], t2[0]))
extremos = [(Pf[0] + 0.55 * t1[0], Pf[1] + 0.55 * t1[1]), (Pf[0] - 0.40 * t1[0], Pf[1] - 0.40 * t1[1]),
            (Pf[0] + 0.55 * t2[0], Pf[1] + 0.55 * t2[1]), (Pf[0] - 0.40 * t2[0], Pf[1] - 0.40 * t2[1])]
bis = math.radians((a_t1 + a_t2) / 2)
lab_phi = (Pf[0] + 0.5 * math.cos(math.radians(-113)), Pf[1] + 0.5 * math.sin(math.radians(-113)))
lab_psi = (Pf[0] + 0.42 * math.cos(bis), Pf[1] + 0.42 * math.sin(bis))
def num(v):
    return f"{v:.4f}"
esperado = [num(Pf[0]), num(Pf[1]), num(-Pf[1]), num(gf["M"][0]), f"{th1:.3f}", f"{th2:.3f}", f"{a_t1:.3f}", f"{a_t2:.3f}"] \
    + [num(c) for p in extremos for c in p] + [num(lab_phi[0]), num(lab_phi[1]), num(lab_psi[0]), num(lab_psi[1])]
faltan = [e for e in esperado if e not in fig_tex]
V.ok(not faltan and abs(math.hypot(*Pf) - 1) < 1e-12 and abs(math.hypot(Pf[0] - 1.1, Pf[1]) - 0.8) < 1e-12 and abs(Qf[1] + Pf[1]) < 1e-12
     and "circle[radius=1]" in fig_tex and "(1.1,0) circle[radius=0.8]" in fig_tex,
     f"figura: P(0.7136, 0.7005), Q, M, los extremos de las tangentes, los ángulos de los arcos y la posición de φ y ψ salen de R1 = 1, R2 = 0.8, d = 1.1 (faltan en el .tex: {faltan})")
V.ok(abs(math.degrees(phif) - 74.41) < 0.005 and abs(th2 - th1 - math.degrees(phif)) < 1e-9
     and abs((a_t1 - a_t2) - (180 - math.degrees(phif))) < 1e-9 and abs((a_t1 - a_t2) - 105.59) < 0.005,
     "figura: φ = 74.41° (arco de −135.532° a −61.121°) y los rayos de las tangentes a 28.879° y 134.468° forman ψ = 105.59° = 180° − φ, como dice el pie")
V.ok(abs(dot(t1, u1f)) < 1e-12 and abs(dot(t2, u2f)) < 1e-12,
     "figura: las tangentes dibujadas son perpendiculares a O1P y a O2P")
V.ok((1.1 + 0.8 - (-1.0)) * 11 <= 41.9,
     "figura: de x = −1 a x = 1.9 hay 31.9 mm a 11 mm por unidad, dentro de las 4 columnas (41.9 mm)")

# Con centros y radios iguales, la igualdad de la tangencia interior tiene infinitos puntos comunes.
radio_comun = sp.Integer(3)
puntos_concentricos = [(radio_comun, 0), (0, radio_comun), (-radio_comun, 0)]
V.ok(0 == abs(radio_comun - radio_comun)
     and all(x0**2 + y0**2 == radio_comun**2 for x0, y0 in puntos_concentricos),
     "d=0 y radios iguales: hay más de un punto común pese a la igualdad d=|R1−R2|")

V.fin()
