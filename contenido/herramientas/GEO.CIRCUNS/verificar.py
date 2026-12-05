"""Verificación de la Herramienta «Circunferencia circunscrita y ángulo central» (GEO.CIRCUNS).

La demostración se comprueba con coordenadas: se toman ternas A, B, C sobre la circunferencia unidad
(mallas de ángulos, incluidos los casos en que AB o AC es diámetro y aquel en que BC lo es) y se mide
cada afirmación de cada renglón. También: la figura, las cifras de «Cuándo no sirve» (incentro,
ortocentro, baricentro) y las remisiones de «Cuándo sirve» contra la clave oficial.

Uso:  python contenido/herramientas/GEO.CIRCUNS/verificar.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
A, R = V.simbolos("A R", positive=True)
PI = math.pi
EPS = 1e-9


# ---------------------------------------------------------------------------------------------
# Geometría numérica: circunferencia unidad con centro O = (0, 0)
# ---------------------------------------------------------------------------------------------
def pt(t):
    return (math.cos(t), math.sin(t))


def ang(p, o, q):
    """Ángulo convexo p-o-q en [0, pi]."""
    ux, uy, vx, vy = p[0] - o[0], p[1] - o[1], q[0] - o[0], q[1] - o[1]
    return math.atan2(abs(ux * vy - uy * vx), ux * vx + uy * vy)


def cruz(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def dentro(p, a, b, c):
    s1, s2, s3 = cruz(a, b, p), cruz(b, c, p), cruz(c, a, p)
    return (s1 >= 0 and s2 >= 0 and s3 >= 0) or (s1 <= 0 and s2 <= 0 and s3 <= 0)


O = (0.0, 0.0)
paso = 2 * PI / 36
tA = 0.37
ternas = []   # (A, B, C) distintos sobre la circunferencia
for i in range(36):
    for j in range(36):
        if i != j:
            ternas.append((pt(tA), pt(tA + (i + 0.5) * paso), pt(tA + (j + 0.5) * paso)))
for t in (PI / 5, 1.3, 2.0, 2.9):                         # AB o AC diámetro (alpha = 0 o beta = 0)
    ternas.append((pt(tA), pt(tA + PI), pt(tA + t)))
    ternas.append((pt(tA), pt(tA + t), pt(tA + PI)))
    ternas.append((pt(tA), pt(tA + 2 * PI - t), pt(tA + PI)))
for t in (0.9, 2.2, 4.0, 5.5):                            # BC diámetro (A = pi/2)
    ternas.append((pt(tA + t), pt(tA), pt(tA + PI)))


def medidas(a, b, c):
    """alpha, beta, A, signo (<0: B y C en lados opuestos de AD), ∠BOC, ∠BOD, ∠COD."""
    d = (-a[0], -a[1])
    return (ang(O, a, b), ang(O, a, c), ang(b, a, c), cruz(a, O, b) * cruz(a, O, c),
            ang(b, O, c), ang(b, O, d), ang(c, O, d))


M = [(t, medidas(*t)) for t in ternas]

# Renglón 1: ángulos de la base de un isósceles
V.ok(all(0 <= m[0] < PI / 2 - EPS and 0 <= m[1] < PI / 2 - EPS for _, m in M),
     "alpha = ∠OAB y beta = ∠OAC están en [0, pi/2) (base de isósceles; 0 si AB o AC es diámetro)",
     en=("herramienta", "Sea $\\mathrm{D}$ el punto opuesto a $\\mathrm{A}$"))
# Renglón 2: ángulo exterior
V.ok(all(abs(m[5] - 2 * m[0]) < EPS and abs(m[6] - 2 * m[1]) < EPS for _, m in M),
     "∠BOD = 2 alpha y ∠COD = 2 beta (ángulo exterior del isósceles)",
     en=("herramienta", "\\angle\\mathrm{BOD} = 2\\alpha,\\qquad"))
# Renglón 3: B y C del mismo lado de AD
mismo = [m for _, m in M if m[3] >= -EPS]
V.ok(len(mismo) > 200 and all(abs(m[2] - abs(m[0] - m[1])) < EPS and m[2] < PI / 2 + EPS
                              and abs(m[4] - abs(m[5] - m[6])) < EPS and abs(m[4] - 2 * m[2]) < EPS
                              for m in mismo),
     "mismo lado de AD: A = |alpha - beta| < pi/2 y ∠BOC = |2 alpha - 2 beta| = 2A",
     en=("herramienta", "\\lvert 2\\alpha - 2\\beta\\rvert = 2A"))
# B o C sobre AD (alpha = 0 o beta = 0): no es ni «mismo lado» ni «lados opuestos» en sentido estricto,
# pero las dos fórmulas dan A = alpha + beta = |alpha - beta|; por eso el renglón 3 lo incluye.
sobre = [m for _, m in M if abs(m[3]) < EPS]
V.ok(len(sobre) >= 12 and all(min(m[0], m[1]) < EPS and abs(m[2] - (m[0] + m[1])) < EPS
                              and abs(m[2] - abs(m[0] - m[1])) < EPS and abs(m[4] - 2 * m[2]) < EPS
                              for m in sobre),
     "B o C sobre AD (alpha = 0 o beta = 0): A = alpha + beta = |alpha - beta| y ∠BOC = 2A, luego caben en el renglón 3",
     en=("herramienta", "(o uno de ellos sobre $\\mathrm{AD}$)"))
# Renglón 4: B y C en lados opuestos de AD
opuesto = [m for _, m in M if m[3] < -EPS]
V.ok(len(opuesto) > 200 and all(abs(m[2] - (m[0] + m[1])) < EPS and abs(m[5] + m[6] - 2 * m[2]) < EPS
                                for m in opuesto),
     "lados opuestos de AD: A = alpha + beta y ∠BOD + ∠COD = 2 alpha + 2 beta = 2A",
     en=("herramienta", "\\angle\\mathrm{BOD} + \\angle\\mathrm{COD} = 2\\alpha + 2\\beta = 2A"))
# Renglón 5: ángulo convexo
V.ok(all(abs(m[4] - (2 * m[2] if 2 * m[2] <= PI + EPS else 2 * PI - 2 * m[2])) < EPS for m in opuesto)
     and any(2 * m[2] > PI for m in opuesto) and any(abs(2 * m[2] - PI) < EPS for m in opuesto)
     and all(0 < 2 * PI - 2 * a_ < PI for a_ in (PI / 2 + 0.1, 2.0, 3.0, PI - 0.01)),
     "lados opuestos: ∠BOC = 2A si 2A <= pi (con A = pi/2, BC diámetro) y 2pi - 2A = 2(pi - A) en (0, pi) si 2A > pi",
     en=("herramienta", "2\\pi - 2A = 2(\\pi - A) \\in (0, \\pi)"))
# Renglón 6: 2A < pi => OA fuera del convexo BOC, A en el arco mayor y del mismo lado de BC que O
agudos = [t for t, m in M if m[2] < PI / 2 - EPS]
V.ok(len(agudos) > 100 and all(
        abs(ang(t[1], O, t[0]) + ang(t[0], O, t[2]) - medidas(*t)[4]) > 1e-6               # OA no es interior a ∠BOC
        and cruz(t[1], t[2], t[0]) * cruz(t[1], t[2], O) > 0 for t in agudos)           # A y O, mismo lado de BC
     and any(medidas(*t)[3] >= -EPS for t in agudos) and any(medidas(*t)[3] < -EPS for t in agudos),
     "2A < pi (mismo lado, o lados opuestos con 2A < pi): OA fuera del convexo BOC y A del mismo lado de BC que O",
     en=("herramienta", "Si $2A < \\pi$} (mismo lado"))
# Renglón 7: A obtuso => lados opuestos, 2A > pi, OA interior a ∠BOC (porque 2 alpha, 2 beta < pi), A y O a lados opuestos de BC, O fuera de ABC
obtusos = [t for t, m in M if m[2] > PI / 2 + EPS]
V.ok(len(obtusos) > 100 and all(
        medidas(*t)[3] < -EPS and 2 * medidas(*t)[2] > PI
        and abs(ang(t[1], O, t[0]) + ang(t[0], O, t[2]) - medidas(*t)[4]) < EPS        # OA interior a ∠BOC
        and cruz(t[1], t[2], t[0]) * cruz(t[1], t[2], O) < 0                           # A y O, lados opuestos de BC
        and not dentro(O, *t) for t in obtusos),
     "A obtuso: B y C en lados opuestos de AD, 2A > pi, OA interior a ∠BOC, A y O a lados opuestos de BC, O fuera de ABC",
     en=("herramienta", "Si $A > \\frac{\\pi}{2}$} solo cabe el caso"))
# Renglón 8: cuerda
V.ok(all(abs(math.dist(t[1], t[2]) - 2 * math.sin(m[2])) < EPS
         and abs(math.dist(t[1], t[2]) - 2 * math.sin(m[4] / 2)) < EPS for t, m in M)
     and sp.simplify(2 * R * sp.sin(sp.pi - A) - 2 * R * sp.sin(A)) == 0,
     "BC = 2R sin(theta/2) = 2R sin A, con theta/2 = A o pi - A",
     en=("herramienta", "\\mathrm{BC} = 2R\\sin\\dfrac{\\theta}{2}"))
# Renglón 9: área
V.ok(all(abs(abs(cruz(O, t[1], t[2])) / 2 - 0.5 * abs(math.sin(2 * m[2]))) < EPS for t, m in M)
     and sp.simplify(sp.sin(2 * (sp.pi - A)) + sp.sin(2 * A)) == 0
     and sp.simplify(sp.sin(2 * sp.pi - 2 * A) + sp.sin(2 * A)) == 0
     and all(math.sin(2 * a_) > 0 for a_ in (0.2, 0.9, 1.5))
     and all(-math.sin(2 * a_) > 0 for a_ in (PI / 2 + 0.2, 2.2, 3.0)),
     "área: (1/2) R² sin θ = (1/2) R² |sin 2A| (R = 1, producto cruzado) y sin(2(pi - A)) = sin(2pi - 2A) = -sin 2A > 0",
     en=("herramienta", "Por último, $S_{\\triangle\\mathrm{BOC}}"))
# Figura (figuras/herramienta.tex):
# Caso 1: B1 = 230°, C1 = 310°, A1 = 105° -> central = 80°, inscrito = 40°
V.ok(sp.cos(sp.rad(230)).evalf() < 0 and sp.sin(sp.rad(230)).evalf() < 0
     and 310 - 230 == 80 and 80 == 2 * 40,
     "figura caso agudo: ángulo central 80° = 2 * 40°")
# Caso 2: B2 = 125°, C2 = 235°, A2 = 184° (arco menor BC) -> central interior = 110°, inscrito A = 125° = 180° - 55°
V.ok(125 < 184 < 235 and 235 - 125 == 110 and 2 * (180 - 125) == 110,
     "figura caso obtuso: A2 en arco menor (125° < 184° < 235°), ángulo inscrito 125°, central interior 2(180°-125°) = 110°")


# ---------------------------------------------------------------------------------------------
# Cuándo no sirve: incentro, ortocentro, baricentro
# ---------------------------------------------------------------------------------------------
def centros(a, b, c):
    la, lb, lc = math.dist(b, c), math.dist(a, c), math.dist(a, b)
    s = la + lb + lc
    inc = ((la * a[0] + lb * b[0] + lc * c[0]) / s, (la * a[1] + lb * b[1] + lc * c[1]) / s)
    ort = (a[0] + b[0] + c[0], a[1] + b[1] + c[1])        # con el circuncentro en el origen: H = A + B + C
    bar = (ort[0] / 3, ort[1] / 3)
    return inc, ort, bar


def agudo(a, b, c):
    return max(ang(b, a, c), ang(a, b, c), ang(a, c, b)) < PI / 2 - 1e-6


tri = [(t, m) for t, m in M if abs(cruz(*t)) > 1e-3]
V.ok(len(tri) > 1000 and all(abs(ang(t[1], centros(*t)[0], t[2]) - (PI / 2 + m[2] / 2)) < 1e-8 for t, m in tri),
     "incentro: ∠BIC = pi/2 + A/2 en toda la malla de triángulos")
ag = [(t, m) for t, m in tri if agudo(*t)]
V.ok(len(ag) > 100 and all(abs(ang(t[1], centros(*t)[1], t[2]) - (PI - m[2])) < 1e-8 for t, m in ag),
     "ortocentro de un triángulo acutángulo: ∠BHC = pi - A")
# «ambos valores coinciden con 2A solo cuando A = pi/3»: se resuelve y se contrasta con la malla
Av_ = sp.symbols("Av_", positive=True)
V.ok(sp.solve(sp.Eq(sp.pi / 2 + Av_ / 2, 2 * Av_), Av_) == [sp.pi / 3]
     and sp.solve(sp.Eq(sp.pi - Av_, 2 * Av_), Av_) == [sp.pi / 3]
     and sum(1 for t, m in tri if abs(m[2] - PI / 3) < 1e-6) > 20           # la malla sí contiene A = pi/3
     and all((abs(ang(t[1], centros(*t)[0], t[2]) - 2 * m[2]) < 1e-6) == (abs(m[2] - PI / 3) < 1e-6)
             for t, m in tri)                                              # ∠BIC = 2A  <=>  A = pi/3
     and sum(1 for t, m in ag if abs(m[2] - PI / 3) < 1e-6) > 5
     and all((abs(ang(t[1], centros(*t)[1], t[2]) - 2 * m[2]) < 1e-6) == (abs(m[2] - PI / 3) < 1e-6)
             for t, m in ag)                                               # ∠BHC = 2A  <=>  A = pi/3
     and any(abs(m[2] - PI / 3) > 0.1 for t, m in tri),
     "incentro y ortocentro: ∠BIC = 2A y ∠BHC = 2A solo si A = pi/3 (ecuación y malla)")
B_, C_ = pt(0.0), pt(1.2)                                  # BC fija; A se mueve por el arco mayor: mismo A
Aa, Ab = pt(3.0), pt(5.0)
V.ok(abs(ang(B_, Aa, C_) - ang(B_, Ab, C_)) < 1e-9
     and abs(ang(B_, centros(Aa, B_, C_)[2], C_) - ang(B_, centros(Ab, B_, C_)[2], C_)) > 1e-2,
     "baricentro: con el mismo A = ∠BAC, ∠BGC cambia al mover A sobre el arco (sin relación angular simple)")

# ---------------------------------------------------------------------------------------------
# Cuándo sirve: remisiones a MEXT 2006 · Sección 2 y MEXT 2008 · Sección 2 (clave oficial)
# ---------------------------------------------------------------------------------------------
r = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2008-2: AB = 5, BC = 4, B = 60°; R = AC / (2 sin B); D en el arco menor AC ve AC bajo pi - B = 120°
Bp, Ap, Cp = (0.0, 0.0), (5.0, 0.0), (4 * math.cos(PI / 3), 4 * math.sin(PI / 3))
ox = 2.5
oy = (Cp[0] ** 2 + Cp[1] ** 2 - 2 * Cp[0] * ox) / (2 * Cp[1])
Rc = math.hypot(ox, oy)
mx, my = (Ap[0] + Cp[0]) / 2, (Ap[1] + Cp[1]) / 2
nrm = math.hypot(mx - ox, my - oy)
Dp = (ox + Rc * (mx - ox) / nrm, oy + Rc * (my - oy) / nrm)    # punto medio del arco menor AC (lado opuesto a B)
ac = math.dist(Ap, Cp)
V.ok(abs(ac - math.sqrt(21)) < 1e-9 and abs(Rc - math.sqrt(7)) < 1e-9
     and abs(ac / (2 * math.sin(PI / 3)) - Rc) < 1e-9
     and cruz(Ap, Cp, Dp) * cruz(Ap, Cp, Bp) < 0 and abs(ang(Ap, Dp, Cp) - (PI - PI / 3)) < 1e-9
     and r"\sqrt{21}" in r["B2008-2"]["respuesta_oficial"] and r"\sqrt{7}" in r["B2008-2"]["respuesta_oficial"],
     "cita: MEXT 2008 · Sección 2: R = AC/(2 sin 60°) = √7 (clave) y un punto del arco menor AC ve AC bajo pi - 60° = 120°")
# B2006-2: R = 1; áreas (1/2) sin(ángulo central); sin α : sin β = 1 : 2 y área ABCD = 5√15/16
cb = sp.Rational(1, 4)
sb = sp.sqrt(1 - cb ** 2)
sa = sp.sin(2 * sp.acos(cb))                                   # alpha = pi - 2 beta
sg = sp.sin(sp.pi - (sp.pi - 2 * sp.acos(cb)) - sp.acos(cb))   # gamma = pi - alpha - beta
V.ok(sp.simplify(sa / sb - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.Rational(1, 2) * (sa + sb + sg) - 5 * sp.sqrt(15) / 16) == 0
     and r"\dfrac{5\sqrt{15}}{16}" in r["B2006-2"]["respuesta_oficial"] and "1 : 2" in r["B2006-2"]["respuesta_oficial"],
     "cita: MEXT 2006 · Sección 2: áreas (1/2) sin del ángulo central; sin α : sin β = 1 : 2 y área ABCD = (1/2)(sin α + sin β + sin γ) = 5√15/16 (clave)")

V.fin()
