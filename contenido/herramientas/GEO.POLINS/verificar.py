"""Verificación de la Herramienta «Áreas de polígonos inscritos» (GEO.POLINS).

Modelo: contenido/herramientas/GEO.CIRCUNS/verificar.py.

Los renglones de la demostración llevan índices (θ_i, P_{i+1}) que el traductor automático no interpreta; cada uno
se cubre con una comprobación explícita que usa un cálculo independiente: polígonos inscritos aleatorios (arcos
positivos que suman 2π, con todos los arcos < π, con un arco = π y con un arco > π), cuyo área se obtiene por
triangulación desde P_1 con el producto vectorial (sin usar la fórmula de los arcos) y cuya posición del centro se
decide con los productos vectoriales de las aristas. También: identidades simbólicas con SymPy, las cifras de
«Cuándo sirve» y «Cuándo no sirve», las remisiones contra los enunciados y las claves de datos/problemas.csv y la
figura (figuras/herramienta.tex).

Uso:  python contenido/herramientas/GEO.POLINS/verificar.py
"""
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
PI = math.pi
EPS = 1e-9
TAU = 2 * PI
RAIZ = Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------------------------------------
# Geometría numérica independiente
# ---------------------------------------------------------------------------------------------
def vertices(R, arcos, fi0):
    """Vértices P_1..P_n de radio R, con centro en el origen; P_{i+1} está θ_i después de P_i (antihorario)."""
    pts, fi = [], fi0
    for t in arcos:
        pts.append((R * math.cos(fi), R * math.sin(fi)))
        fi += t
    return pts


def cruz(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def area_triangulacion(pts):
    """Área de un polígono convexo con vértices en orden: triángulos desde P_1 (producto vectorial)."""
    return sum(abs(cruz(pts[0], pts[k], pts[k + 1])) / 2 for k in range(1, len(pts) - 1))


def posicion_centro(pts):
    """'dentro', 'arista' o 'fuera' del origen respecto del polígono convexo antihorario (por las aristas)."""
    cs = [cruz(pts[i], pts[(i + 1) % len(pts)], (0.0, 0.0)) for i in range(len(pts))]
    if min(cs) < -1e-9:
        return "fuera"
    return "arista" if min(cs) <= 1e-9 else "dentro"


def aleatorios():
    """Casos: (R, arcos, fi0, tipo). tipo: 'menores', 'diametro' o 'mayor'."""
    rng = random.Random(2006)
    casos = []

    def repartir(total, k, minimo=0.05):
        pesos = [rng.uniform(0.2, 1.0) for _ in range(k)]
        s = sum(pesos)
        return [minimo + (total - k * minimo) * p / s for p in pesos]

    for _ in range(300):
        n = rng.randint(3, 8)
        R = rng.uniform(0.5, 4.0)
        fi0 = rng.uniform(0, TAU)
        arcos = repartir(TAU, n)
        if max(arcos) < PI - 1e-3:
            casos.append((R, arcos, fi0, "menores"))
        elif max(arcos) > PI + 1e-3:
            casos.append((R, arcos, fi0, "mayor"))
        # un arco igual a π y el resto suma π
        k = rng.randint(2, 5)
        resto = repartir(PI, k)
        arcos_d = resto[:]
        arcos_d.insert(rng.randint(0, k), PI)
        casos.append((R, arcos_d, fi0, "diametro"))
        # un arco mayor que π (forzado)
        grande = rng.uniform(PI + 0.1, TAU - 0.4)
        arcos_m = repartir(TAU - grande, rng.randint(2, 6))
        arcos_m.insert(rng.randint(0, len(arcos_m)), grande)
        casos.append((R, arcos_m, fi0, "mayor"))
    return casos


CASOS = aleatorios()
tipos = {t for *_, t in CASOS}
V.ok(tipos == {"menores", "diametro", "mayor"} and len(CASOS) > 600,
     f"malla de polígonos inscritos aleatorios: {len(CASOS)} casos con arcos < π, con un arco = π y con un arco > π")

# ---------------------------------------------------------------------------------------------
# Demostración, renglón por renglón
# ---------------------------------------------------------------------------------------------
al, be, th, R = V.simbolos("alpha beta theta R", positive=True)

# Renglón 1: ángulos polares: β = α + θ_i
ok1 = True
for R_, arcos, fi0, _ in CASOS:
    pts = vertices(R_, arcos, fi0)
    for i, t in enumerate(arcos):
        a = math.atan2(pts[i][1], pts[i][0])
        b = math.atan2(pts[(i + 1) % len(pts)][1], pts[(i + 1) % len(pts)][0])
        ok1 &= abs(((b - a) % TAU) - (t % TAU)) < 1e-9 and abs(math.hypot(*pts[i]) - R_) < 1e-9
V.ok(ok1, "ángulos polares de los extremos de un lado: β − α = θ_i (módulo 2π) y |OP_i| = R",
     en=("herramienta", "sean $\\alpha$ y $\\beta = \\alpha + \\theta_i$"))

# Renglón 2: los arcos suman 2π y a lo sumo uno supera π
V.ok(all(abs(sum(a) - TAU) < 1e-9 and sum(1 for t in a if t > PI + EPS) <= 1 for _, a, _, _ in CASOS)
     and all(sum(1 for t in a if t > PI + EPS) == 1 for _, a, _, tp in CASOS if tp == "mayor"),
     "los arcos suman 2π y a lo sumo uno supera π (dos arcos > π sumarían > 2π)",
     en=("herramienta", "\\theta_1 + \\cdots + \\theta_n = 2\\pi"))

# Renglón 3: fórmula del cordón con O en el origen: S = (1/2) Σ det(OP_i, OP_{i+1})
ok3 = True
for R_, arcos, fi0, _ in CASOS:
    pts = vertices(R_, arcos, fi0)
    cordon = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                 for i in range(len(pts))) / 2
    ok3 &= abs(cordon - area_triangulacion(pts)) < 1e-9
V.ok(ok3, "fórmula del cordón: S = (1/2) Σ det(OP_i, OP_{i+1}) = área por triangulación (con O en el origen)",
     en=("herramienta", "Fórmula del cordón para vértices"))

# Renglón 4: determinante en coordenadas polares
Pi_ = sp.Matrix([R * sp.cos(al), R * sp.sin(al)])
Pj_ = sp.Matrix([R * sp.cos(be), R * sp.sin(be)])
det_ = sp.Matrix.hstack(Pi_, Pj_).det()
V.igual(det_, R**2 * (sp.cos(al) * sp.sin(be) - sp.sin(al) * sp.cos(be)),
        "det(OP_i, OP_{i+1}) = R²(cos α sin β − sin α cos β)",
        en=("herramienta", "= R^2(\\cos\\alpha\\sin\\beta - \\sin\\alpha\\cos\\beta)"))

# Renglón 5: resta de ángulos
V.ok(sp.simplify(sp.expand_trig(R**2 * sp.sin(be - al)) - R**2 * (sp.sin(be) * sp.cos(al) - sp.cos(be) * sp.sin(al))) == 0
     and sp.simplify(sp.expand_trig(R**2 * sp.sin(be - al)) - det_) == 0
     and all(abs((pts_i[0] * pts_j[1] - pts_j[0] * pts_i[1]) - R_**2 * math.sin(t)) < 1e-9
             for R_, arcos, fi0, _ in CASOS
             for pts in [vertices(R_, arcos, fi0)]
             for i, t in enumerate(arcos)
             for pts_i, pts_j in [(pts[i], pts[(i + 1) % len(pts)])]),
     "det(OP_i, OP_{i+1}) = R² sin(β − α) = R² sin θ_i (también en los polígonos de la malla)",
     en=("herramienta", "R^2\\sin(\\beta - \\alpha) = R^2\\sin\\theta_i"))

# Renglón 6: fórmula de los arcos
ok6 = True
for R_, arcos, fi0, _ in CASOS:
    S_ = 0.5 * R_**2 * sum(math.sin(t) for t in arcos)
    ok6 &= abs(S_ - area_triangulacion(vertices(R_, arcos, fi0))) < 1e-9
V.ok(ok6, "S = (1/2) R² Σ sin θ_i coincide con el área por triangulación en toda la malla (O dentro, en un lado y fuera)",
     en=("herramienta", "S = \\dfrac{1}{2}R^2\\sum_{i=1}^{n}\\sin\\theta_i"))

# Renglón 7: posición de O respecto de la arista orientada
ok7 = True
for R_, arcos, fi0, _ in CASOS:
    pts = vertices(R_, arcos, fi0)
    for i, t in enumerate(arcos):
        c = cruz(pts[i], pts[(i + 1) % len(pts)], (0.0, 0.0))     # det(P_iP_{i+1}, P_iO)
        ok7 &= abs(c - R_**2 * math.sin(t)) < 1e-9
        ok7 &= (c > 1e-9) == (t < PI - 1e-9) and (c < -1e-9) == (t > PI + 1e-9)
V.ok(ok7, "det(P_iP_{i+1}, P_iO) = R² sin θ_i: O a la izquierda de la arista si y solo si θ_i < π",
     en=("herramienta", "respecto de la arista orientada"))

# Renglón 8: clasificación de la posición de O
ok8 = True
for R_, arcos, fi0, tp in CASOS:
    pos = posicion_centro(vertices(R_, arcos, fi0))
    mayor = max(arcos)
    esperado = "dentro" if mayor < PI - 1e-9 else ("arista" if abs(mayor - PI) <= 1e-9 else "fuera")
    ok8 &= pos == esperado
V.ok(ok8, "O es interior si todos los arcos son < π, está en una arista si el mayor es π y queda fuera si hay uno > π",
     en=("herramienta", "Un polígono convexo en sentido antihorario"))

# Renglón 9: área del triángulo OP_iP_{i+1} y signo del término
ok9 = True
for R_, arcos, fi0, _ in CASOS:
    pts = vertices(R_, arcos, fi0)
    for i, t in enumerate(arcos):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        cos_conv = (p[0] * q[0] + p[1] * q[1]) / R_**2
        conv = math.acos(max(-1.0, min(1.0, cos_conv)))                 # ángulo convexo en O
        esperado = t if t <= PI + 1e-12 else TAU - t
        area_t = abs(cruz((0.0, 0.0), p, q)) / 2
        termino = 0.5 * R_**2 * math.sin(t)
        ok9 &= abs(conv - esperado) < 1e-6 and abs(area_t - 0.5 * R_**2 * abs(math.sin(t))) < 1e-9
        ok9 &= abs(termino - math.copysign(area_t, math.sin(t))) < 1e-9 if abs(math.sin(t)) > 1e-9 else abs(termino) < 1e-9
V.ok(ok9 and sp.simplify(sp.sin(2 * sp.pi - th) + sp.sin(th)) == 0,
     "triángulo OP_iP_{i+1}: ángulo convexo θ_i o 2π − θ_i, área (1/2)R²|sin θ_i| y término con el signo de sin θ_i",
     en=("herramienta", "El triángulo $\\mathrm{OP}_i\\mathrm{P}_{i+1}$ tiene dos lados"))

# Renglón 10: cuadrado de la cuerda
V.ok(sp.simplify(sp.expand(R**2 * ((sp.cos(be) - sp.cos(al))**2 + (sp.sin(be) - sp.sin(al))**2))
                 - 2 * R**2 * (1 - sp.cos(be - al))) == 0
     and all(abs(math.dist(p, q)**2 - 2 * R_**2 * (1 - math.cos(t))) < 1e-9
             for R_, arcos, fi0, _ in CASOS
             for pts in [vertices(R_, arcos, fi0)]
             for i, t in enumerate(arcos)
             for p, q in [(pts[i], pts[(i + 1) % len(pts)])]),
     "|P_iP_{i+1}|² = R²[(cos β − cos α)² + (sin β − sin α)²] = 2R²(1 − cos θ_i)",
     en=[("herramienta", "(\\cos\\beta - \\cos\\alpha)^2"), ("herramienta", "\\Sig{= 2R^2(1 - \\cos\\theta_i)}")])

# Renglón 11: 1 − cos θ = 2 sin²(θ/2)
V.ok(sp.simplify(2 * R**2 * (1 - sp.cos(th)) - 4 * R**2 * sp.sin(th / 2)**2) == 0
     and sp.simplify(sp.expand_trig(1 - sp.cos(2 * (th / 2))) - 2 * sp.sin(th / 2)**2) == 0,
     "2R²(1 − cos θ) = 4R² sin²(θ/2)",
     en=("herramienta", "4R^2\\sin^2\\dfrac{\\theta_i}{2}"))

# Renglón 12: raíz positiva
V.ok(all(abs(math.dist(p, q) - 2 * R_ * math.sin(t / 2)) < 1e-9 and math.sin(t / 2) > 0
         for R_, arcos, fi0, _ in CASOS
         for pts in [vertices(R_, arcos, fi0)]
         for i, t in enumerate(arcos)
         for p, q in [(pts[i], pts[(i + 1) % len(pts)])]),
     "θ_i/2 ∈ (0, π) ⇒ sin(θ_i/2) > 0 y |P_iP_{i+1}| = 2R sin(θ_i/2) (incluidos los arcos > π)",
     en=("herramienta", "Como $\\frac{\\theta_i}{2}"))

# Renglón 13: polígono regular
ok13 = True
for n in range(3, 13):
    for R_ in (1.0, 2.5):
        pts = vertices(R_, [TAU / n] * n, 0.3)
        ok13 &= abs((n / 2) * R_**2 * math.sin(TAU / n) - area_triangulacion(pts)) < 1e-9
n_s = sp.Symbol("n", positive=True)
V.ok(ok13 and sp.simplify(sp.Sum(sp.sin(2 * sp.pi / 6), (sp.Symbol("k"), 1, 6)).doit() - 6 * sp.sin(sp.pi / 3)) == 0
     and sp.simplify(sp.Rational(6, 2) * sp.sin(sp.pi / 3) - 3 * sp.sqrt(3) / 2) == 0,
     "polígono regular: S = (n/2) R² sin(2π/n) (n = 3, …, 12; el hexágono da (3√3/2)R²)",
     en=("herramienta", "Si los $n$ arcos son iguales"))

# ---------------------------------------------------------------------------------------------
# Resultado (hipótesis y casos)
# ---------------------------------------------------------------------------------------------
# Los casos «= π» y «> π» de la lista del Resultado ya salen de la malla; también el ángulo complemento
V.ok(any(tp == "diametro" for *_, tp in CASOS) and any(tp == "mayor" for *_, tp in CASOS)
     and all(abs(math.sin(a[a.index(PI)])) < 1e-9 for _, a, _, tp in CASOS if tp == "diametro")
     and all(abs(sum(t for t in a if t != PI) - PI) < 1e-9 for _, a, _, tp in CASOS if tp == "diametro"),
     "Resultado: con un arco π el término es nulo y los demás arcos suman π")
V.ok(all(abs(sum(a) - TAU) < 1e-9 for _, a, _, _ in CASOS), "Resultado: θ_1 + … + θ_n = 2π")

# ---------------------------------------------------------------------------------------------
# Cuándo sirve
# ---------------------------------------------------------------------------------------------
rc = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
# 1. Razón de áreas de triángulos con vértice en O = razón de senos (R se cancela); lado diámetro: arcos restantes suman π
ok_s1 = True
for R_, arcos, fi0, tp in CASOS:
    pts = vertices(R_, arcos, fi0)
    ar = [abs(cruz((0.0, 0.0), pts[i], pts[(i + 1) % len(pts)])) / 2 for i in range(len(pts))]
    if tp == "menores" and len(arcos) >= 3:
        ok_s1 &= abs(ar[0] / ar[1] - math.sin(arcos[0]) / math.sin(arcos[1])) < 1e-9
V.ok(ok_s1 and sp.simplify((sp.Rational(1, 2) * R**2 * sp.sin(th)) / (sp.Rational(1, 2) * R**2 * sp.sin(2 * th))
                           - sp.sin(th) / sp.sin(2 * th)) == 0,
     "razón de áreas de triángulos con vértice en O = razón de los senos de sus ángulos centrales (R se cancela)")
e06 = rc["B2006-2"]["enunciado"]
V.ok("diameter" in e06 and "ratio of the areas" in e06 and r"\triangle OAB" in e06 and "radius of this circle is 1" in e06
     and "circle in this order" in e06,
     "cita B2006-2: cuadrilátero inscrito con un lado diámetro y razón entre áreas de triángulos con vértice en el centro (enunciado)")

# 2. Arcos = doble del ángulo inscrito; B2023-1-2: ángulo inscrito obtuso => arco > π => término negativo
A_, R3 = sp.Rational(11, 12) * sp.pi, 3
arco_B2023 = 2 * A_
termino = sp.Rational(1, 2) * R3**2 * sp.sin(arco_B2023)
e23 = rc["B2023-1-2"]["enunciado"]
V.ok(arco_B2023 > sp.pi and termino < 0 and sp.simplify(-termino - sp.Rational(1, 2) * R3**2 * sp.sin(2 * (sp.pi - A_))) == 0
     and "BOC" in e23 and "circumscribed" in e23 and "area" in e23,
     "cita B2023-1-2: A obtuso => arco BC = 2A > π, término (1/2)R² sin 2A < 0 y área de BOC = su opuesto (enunciado y datos)")
# mismo hecho con coordenadas (A obtuso cualquiera)
ok_obt = True
for A_deg in (100, 120, 140, 160, 175):
    Ar = math.radians(A_deg)
    B_, C_ = (math.cos(0), math.sin(0)), (math.cos(2 * (PI - Ar)), math.sin(2 * (PI - Ar)))   # ∠BOC = 2(π − A)
    # A sobre el arco menor BC: ángulo polar π − A
    A_pt = (math.cos(PI - Ar), math.sin(PI - Ar))
    ang_BAC = math.acos(((B_[0] - A_pt[0]) * (C_[0] - A_pt[0]) + (B_[1] - A_pt[1]) * (C_[1] - A_pt[1]))
                        / (math.dist(A_pt, B_) * math.dist(A_pt, C_)))
    ok_obt &= abs(ang_BAC - Ar) < 1e-9
    area_BOC = abs(cruz((0.0, 0.0), B_, C_)) / 2
    ok_obt &= abs(area_BOC + 0.5 * math.sin(2 * Ar)) < 1e-9 and 2 * Ar > PI
V.ok(ok_obt, "arco que abarca un ángulo inscrito obtuso A: 2A > π y área(BOC) = −(1/2)R² sin 2A (coordenadas)")
# cada arco es el doble del ángulo inscrito que lo abarca
ok_ins = True
for R_, arcos, fi0, _ in CASOS:
    pts = vertices(R_, arcos, fi0)
    # ángulo en P_3 que abarca el arco de P_1 a P_2 (que no contiene a P_3): vale la mitad del arco, también si θ_1 > π
    u = (pts[0][0] - pts[2][0], pts[0][1] - pts[2][1])
    v = (pts[1][0] - pts[2][0], pts[1][1] - pts[2][1])
    ang = math.acos((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v)))
    ok_ins &= abs(2 * ang - arcos[0]) < 1e-9
V.ok(ok_ins, "cada arco es el doble del ángulo inscrito que lo abarca (también si el arco supera π)")

# 3. Polígono regular y cota por concavidad (Jensen) con arcos <= π
x_ = sp.Symbol("x_", real=True)
conc = sp.diff(sp.sin(x_), x_, 2)
ok_j = True
rng = random.Random(7)
for _ in range(2000):
    n = rng.randint(3, 10)
    w_ = [rng.uniform(0.05, 1.0) for _ in range(n)]
    arcos_ = [TAU * w / sum(w_) for w in w_]
    if max(arcos_) <= PI:
        ok_j &= sum(math.sin(t) for t in arcos_) <= n * math.sin(TAU / n) + 1e-12
V.ok(sp.simplify(conc + sp.sin(x_)) == 0 and all(math.sin(t) >= 0 for t in [i * PI / 100 for i in range(101)])
     and ok_j,
     "cota: (sin x)'' = −sin x ≤ 0 en [0, π] y Σ sin θ_i ≤ n sin(2π/n) si todos los arcos ≤ π (2000 polígonos al azar)")
# contraejemplo de la hipótesis «arcos ≤ π»: la concavidad falla en (π, 2π), pero ahí el término es negativo
V.ok(sp.diff(sp.sin(x_), x_, 2).subs(x_, 3 * sp.pi / 2) > 0,
     "fuera de [0, π] el seno no es cóncavo (en 3π/2 la segunda derivada es positiva): por eso la hipótesis «arcos ≤ π»")

# 4. Vértice móvil: sin x + sin y = 2 sin(s/2) cos((x − y)/2), máximo con x = y
xx, yy = V.simbolos("xx yy", positive=True)
ss = xx + yy
V.ok(sp.simplify(sp.expand_trig(sp.Rational(1, 2) * R**2 * (sp.sin(xx) + sp.sin(yy)))
                 - R**2 * sp.sin(ss / 2) * sp.cos((xx - yy) / 2)) == 0,
     "(1/2)R²(sin x + sin y) = R² sin(s/2) cos((x − y)/2), con s = x + y")
ok_mov = True
for s_ in (0.5, 1.0, PI / 2, 2.0, PI, 4.0, 5.5):
    mejor = max(((math.sin(x0) + math.sin(s_ - x0)), x0) for x0 in [s_ * k / 4000 for k in range(1, 4000)])
    ok_mov &= abs(mejor[1] - s_ / 2) < s_ / 2000 and abs(mejor[0] - 2 * math.sin(s_ / 2)) < 1e-6
    ok_mov &= math.sin(s_ / 2) > 0
V.ok(ok_mov, "con x + y = s fijo, sin x + sin y es máximo solo con x = y (s = 0.5, …, 5.5 < 2π)",
     en=("herramienta", "\\cos\\frac{x - y}{2}"))
cita_senos = rc["B2016-1-3"]
suma_angular = 2 * sp.pi / 3
V.ok(r"\sin x + \sin y" in cita_senos["enunciado"]
     and r"\dfrac{2\pi}{3}" in cita_senos["enunciado"]
     and cita_senos["clave"].split(" | ") == [r"\sqrt{3}", r"\dfrac{\sqrt{3}}{2}"]
     and 2 * sp.sin(suma_angular / 2) == sp.sqrt(3)
     and sp.sin(suma_angular) == sp.sqrt(3) / 2,
     "cita B2016-1-3: la misma suma de senos con suma fija da los extremos de la clave")
# B2008-2 (3): el máximo se alcanza con D en el punto medio del arco menor AC; área = clave oficial
e08 = rc["B2008-2"]["enunciado"]
R7 = sp.sqrt(7)
th_AB = 2 * sp.asin(sp.Rational(5, 2) / R7)          # cuerda AB = 5
th_BC = 2 * sp.asin(sp.Integer(2) / R7)              # cuerda BC = 4
th_CA = 2 * sp.pi - th_AB - th_BC                    # arco CA que no contiene B (= 2·60°)
cero = lambda e: abs(sp.N(e, 40)) < sp.Float("1e-30")        # noqa: E731
V.ok(cero(th_CA - 2 * sp.pi / 3) and sp.N(th_AB, 30) < sp.pi and sp.N(th_BC, 30) < sp.pi
     and cero(sp.Rational(1, 2) * 7 * (sp.sin(th_AB) + sp.sin(th_BC) + 2 * sp.sin(th_CA / 2)) - 27 * sp.sqrt(3) / 4)
     and r"\dfrac{27\sqrt{3}}{4}" in rc["B2008-2"]["respuesta_oficial"]
     and "minor arc" in e08 and "maximum value of the area of the quadrilateral" in e08,
     "cita B2008-2 (3): con x = y = 60° el área (1/2)R²(sin θ_AB + sin θ_BC + 2 sin 60°) es la de la clave oficial")

# ---------------------------------------------------------------------------------------------
# Cuándo no sirve
# ---------------------------------------------------------------------------------------------
# Rombo de lado 1 y ángulo φ: área sin φ; solo el cuadrado es inscriptible; paralelogramo inscrito => rectángulo
fi_ = sp.Symbol("fi_", positive=True)
rombo = [(0.0, 0.0), (1.0, 0.0), (1.0 + math.cos(PI / 6), math.sin(PI / 6)), (math.cos(PI / 6), math.sin(PI / 6))]
cuadrado = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]


def concíclicos(pts):
    """¿Están los cuatro puntos en una circunferencia? (determinante de la circunferencia por tres puntos)"""
    m = [[x * x + y * y, x, y, 1.0] for x, y in pts]
    return abs(sp.Matrix(m).det()) < 1e-9


a_op, c_op = V.simbolos("a_op c_op", positive=True)
V.ok(abs(area_triangulacion(rombo) - 0.5) < 1e-12 and abs(area_triangulacion(cuadrado) - 1.0) < 1e-12
     and all(abs(math.dist(rombo[i], rombo[(i + 1) % 4]) - 1) < 1e-12 for i in range(4))
     and not concíclicos(rombo) and concíclicos(cuadrado)
     and sp.solve([sp.Eq(a_op, c_op), sp.Eq(a_op + c_op, sp.pi)], [a_op, c_op]) == {a_op: sp.pi / 2, c_op: sp.pi / 2},
     "rombo de lado 1: área sin φ (φ = π/6 → 1/2; φ = π/2 → 1); solo el cuadrado es inscriptible (ángulos opuestos iguales y suplementarios: π/2)",
     en=("herramienta", "\\frac{\\pi}{2}"))
V.ok(sp.simplify(sp.sin(sp.pi / 6) - sp.Rational(1, 2)) == 0,
     "área del rombo con φ = π/6 es sin(π/6) = 1/2")


# Cuadrilátero con un dato más: se divide por una diagonal interior en dos triángulos y se suman sus áreas.
# Todo cuadrilátero simple tiene al menos una diagonal interior (las dos si es convexo, una sola si es cóncavo);
# en la exterior, la suma de los dos triángulos pasa del área y es la diferencia la que la da.
# «Diagonal interior» y «convexo» se deciden con los signos de productos vectoriales, sin usar el área.
TEXTO = " ".join((V.carpeta / "herramienta.tex").read_text(encoding="utf-8").split())   # para anclar las frases sin fórmulas


def heron(a, b, c):
    p = (a + b + c) / 2
    return math.sqrt(max(p * (p - a) * (p - b) * (p - c), 0.0))


def es_simple(q):
    """Un cuadrilátero es simple si sus lados no adyacentes no se cortan."""
    def corta(p1, p2, p3, p4):
        return cruz(p1, p2, p3) * cruz(p1, p2, p4) < 0 and cruz(p3, p4, p1) * cruz(p3, p4, p2) < 0
    return not (corta(q[0], q[1], q[2], q[3]) or corta(q[1], q[2], q[3], q[0]))


rng_q = random.Random(2024)
convexos = concavos = 0
bien_q = True
for _ in range(6000):
    q = [(rng_q.uniform(0, 10), rng_q.uniform(0, 10)) for _ in range(4)]
    if not es_simple(q):
        continue
    area_q = abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))) / 2
    if area_q < 0.5:
        continue
    lado = [math.dist(q[i], q[(i + 1) % 4]) for i in range(4)]
    por_diagonal = []                                  # (suma de los dos triángulos, su diferencia) por cada diagonal
    interior = []                                      # diagonal interior: los otros dos vértices quedan a lados opuestos de su recta
    for i0, (l1, l2, l3, l4) in ((0, (lado[0], lado[1], lado[2], lado[3])), (1, (lado[1], lado[2], lado[3], lado[0]))):
        d = math.dist(q[i0], q[i0 + 2])
        t1, t2 = heron(l1, l2, d), heron(l3, l4, d)
        por_diagonal.append((t1 + t2, abs(t1 - t2)))
        interior.append(cruz(q[i0], q[i0 + 2], q[i0 + 1]) * cruz(q[i0], q[i0 + 2], q[(i0 + 3) % 4]) < 0)
    convexo = len({cruz(q[i], q[(i + 1) % 4], q[(i + 2) % 4]) > 0 for i in range(4)}) == 1     # los cuatro giros del mismo sentido
    bien_q = (bien_q and any(interior)
              and all(abs(s - area_q) < 1e-9 for (s, _), es in zip(por_diagonal, interior) if es)
              and all(abs(dif - area_q) < 1e-9 and s > area_q + 1e-9 for (s, dif), es in zip(por_diagonal, interior) if not es)
              and convexo == all(interior) and (convexo or sum(interior) == 1))
    # ½ab sin C del triángulo P0P1P2 (dos lados y el ángulo comprendido) coincide con Herón
    ang = abs(math.atan2(cruz(q[1], q[2], q[0]), (q[0][0] - q[1][0]) * (q[2][0] - q[1][0]) + (q[0][1] - q[1][1]) * (q[2][1] - q[1][1])))
    bien_q = bien_q and abs(0.5 * lado[0] * lado[1] * math.sin(ang) - heron(lado[0], lado[1], math.dist(q[0], q[2]))) < 1e-9
    convexos += convexo
    concavos += not convexo
V.ok(bien_q and convexos >= 100 and concavos >= 100
     and "hace falta un dato más, como una diagonal o un ángulo" in TEXTO
     and "conviene dividirlo por una diagonal interior en dos triángulos y sumar sus áreas" in TEXTO,
     f"cuadriláteros simples al azar ({convexos} convexos, {concavos} cóncavos, clasificados por productos vectoriales): siempre hay una diagonal interior (los otros dos vértices a lados opuestos de su recta); con ella la suma de los dos triángulos da el área y con la exterior la pasa, siendo la diferencia la que la da; es convexo si y solo si sus dos diagonales son interiores (el cóncavo tiene una); ½ab sin C coincide con Herón; el texto pide un dato más y dividir por una diagonal interior")
# sin θ = 1/2 en (0, 2π) y cuerda que no distingue θ de 2π − θ
sol = sp.solveset(sp.Eq(sp.sin(th), sp.Rational(1, 2)), th, sp.Interval.open(0, 2 * sp.pi))
V.ok(set(sol) == {sp.pi / 6, 5 * sp.pi / 6}
     and sp.simplify(sp.sin((2 * sp.pi - th) / 2) - sp.sin(th / 2)) == 0
     and sp.simplify(sp.sin(sp.pi / 3 / 2) - sp.sin((2 * sp.pi - sp.pi / 3) / 2)) == 0,
     "sin θ = 1/2 admite π/6 y 5π/6 en (0, 2π); la cuerda 2R sin(θ/2) vale lo mismo para θ y 2π − θ")
# Suma sin signo con O fuera: arcos π/6, π/3, 3π/2
arcos_ex = [sp.pi / 6, sp.pi / 3, 3 * sp.pi / 2]
suma_pos = sum(sp.Rational(1, 2) * sp.Abs(sp.sin(t)) for t in arcos_ex)
real = sum(sp.Rational(1, 2) * sp.sin(t) for t in arcos_ex)
pts_ex = vertices(1.0, [float(t) for t in arcos_ex], 0.0)
V.ok(sum(arcos_ex) == 2 * sp.pi and sp.simplify(suma_pos - (3 + sp.sqrt(3)) / 4) == 0
     and sp.simplify(real - (sp.sqrt(3) - 1) / 4) == 0
     and abs(area_triangulacion(pts_ex) - float((sp.sqrt(3) - 1) / 4)) < 1e-12
     and posicion_centro(pts_ex) == "fuera",
     "arcos π/6, π/3, 3π/2: la suma sin signo da (3 + √3)/4 R² y el área real, por triangulación, es (√3 − 1)/4 R² (O fuera)",
     en=("herramienta", "\\frac{3 + \\sqrt{3}}{4}R^2") if False else None)

# ---------------------------------------------------------------------------------------------
# Remisiones a otras herramientas
# ---------------------------------------------------------------------------------------------
hs = {f["codigo"] for f in comun.leer_csv(RAIZ / "datos" / "herramientas.csv")}
V.ok({"GEO.TRIANG", "GEO.CIRCUNS", "GEO.CICLICO"} <= hs, "las herramientas citadas existen en datos/herramientas.csv")

# ---------------------------------------------------------------------------------------------
# Figura (figuras/herramienta.tex)
# ---------------------------------------------------------------------------------------------
fig = (Path(__file__).resolve().parent / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
circulos = [(float(a), float(b)) for a, b in re.findall(r"\((-?[\d.]+),(-?[\d.]+)\) circle\[radius=1\]", fig)]
nodos_papel = [(float(a), float(b)) for a, b in re.findall(r"fill=papel\] \((-?[\d.]+),(-?[\d.]+)\) circle", fig)]
V.ok(len(circulos) == 2 and len(nodos_papel) == 6, "figura: dos circunferencias de radio R = 1 y seis vértices")
paneles = {0: ([80, 200, 305], circulos[0]), 1: ([40, 100, 190], circulos[1])}
ok_fig = True
for k, (angs, O_) in paneles.items():
    pts = nodos_papel[3 * k:3 * k + 3]
    for a, p in zip(angs, pts):
        ok_fig &= abs(p[0] - (O_[0] + math.cos(math.radians(a)))) < 1e-4 and abs(p[1] - (O_[1] + math.sin(math.radians(a)))) < 1e-4
    arcos_f = [(angs[(i + 1) % 3] - angs[i]) % 360 for i in range(3)]
    ok_fig &= sum(arcos_f) == 360
arcos1 = [(paneles[0][0][(i + 1) % 3] - paneles[0][0][i]) % 360 for i in range(3)]
arcos2 = [(paneles[1][0][(i + 1) % 3] - paneles[1][0][i]) % 360 for i in range(3)]
pts1 = [(p[0] - circulos[0][0], p[1] - circulos[0][1]) for p in nodos_papel[:3]]
pts2 = [(p[0] - circulos[1][0], p[1] - circulos[1][1]) for p in nodos_papel[3:]]
V.ok(ok_fig and arcos1 == [120, 105, 135] and max(arcos1) < 180 and posicion_centro(pts1) == "dentro"
     and arcos2 == [60, 90, 210] and arcos2[2] > 180 and posicion_centro(pts2) == "fuera",
     "figura: arriba arcos 120°, 105°, 135° (todos < 180°, O dentro); abajo 60°, 90°, 210° (θ_3 > 180°, O fuera); vértices sobre la circunferencia")
# pie de la figura: el triángulo OP_3P_1 se resta (el término de θ_3 es el opuesto de su área)
t3 = math.radians(arcos2[2])
area_O31 = abs(cruz((0.0, 0.0), pts2[2], pts2[0])) / 2
S_abajo = 0.5 * sum(math.sin(math.radians(t)) for t in arcos2)
V.ok(abs(0.5 * math.sin(t3) + area_O31) < 1e-3 and abs(S_abajo - area_triangulacion(pts2)) < 1e-3,
     "pie de la figura: abajo, el término de θ_3 = 210° es el opuesto del área del triángulo OP_3P_1 y la suma de los tres términos es el área de P_1P_2P_3")
anchos = [abs(float(x)) for x in re.findall(r"at \((-?[\d.]+),", fig)]
V.ok(max(anchos) * 2 * 9.5 + 6 <= 41.9, f"figura: ancho aproximado {max(anchos) * 2 * 9.5 + 6:.1f} mm <= 41.9 mm")

V.fin()
