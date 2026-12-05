"""Verificación de la Herramienta «Cuadriláteros inscritos en una circunferencia» (GEO.CICLICO).

Cada afirmación de cada renglón (demostración, Resultado, «Cuándo sirve», «Cuándo no sirve») se mide
con coordenadas sobre una malla de cuadriláteros inscritos (radio R = 1.7, giro arbitrario), con las
cuatro medidas de arco 2α, 2β, 2γ, 2δ (α + β + γ + δ = π) como parámetros. Además: las identidades
trigonométricas con SymPy, el recíproco (sobre una malla de puntos D de ambos lados de AC), los
contraejemplos de «Cuándo no sirve», las coordenadas de la figura y las remisiones a MEXT 2008 ·
Sección 2, MEXT 2023 · Sección 1 · Pregunta 2 y MEXT 2006 · Sección 2 contra su clave oficial.

Uso:  python contenido/herramientas/GEO.CICLICO/verificar.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
PI = math.pi
EPS = 1e-9
R = 1.7
H = "herramienta"
CARPETA = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------------------------
# Geometría numérica
# ---------------------------------------------------------------------------------------------
def pt(t, r=R):
    return (r * math.cos(t), r * math.sin(t))


def dist(p, q):
    return math.dist(p, q)


def ang(p, o, q):
    """Ángulo convexo p-o-q en [0, pi]."""
    ux, uy, vx, vy = p[0] - o[0], p[1] - o[1], q[0] - o[0], q[1] - o[1]
    return math.atan2(abs(ux * vy - uy * vx), ux * vx + uy * vy)


def cruz(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def area(*vs):
    """Área por la fórmula del cordón (shoelace)."""
    s = 0.0
    for i in range(len(vs)):
        x1, y1 = vs[i]
        x2, y2 = vs[(i + 1) % len(vs)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def circuncentro(a, b, c):
    d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    ux = ((a[0] ** 2 + a[1] ** 2) * (b[1] - c[1]) + (b[0] ** 2 + b[1] ** 2) * (c[1] - a[1])
          + (c[0] ** 2 + c[1] ** 2) * (a[1] - b[1])) / d
    uy = ((a[0] ** 2 + a[1] ** 2) * (c[0] - b[0]) + (b[0] ** 2 + b[1] ** 2) * (a[0] - c[0])
          + (c[0] ** 2 + c[1] ** 2) * (b[0] - a[0])) / d
    return (ux, uy)


class Cuad:
    """Cuadrilátero inscrito de arcos 2α, 2β, 2γ, 2δ (AB, BC, CD, DA) con A en el ángulo phi."""

    def __init__(self, al, be, ga, de, phi):
        self.al, self.be, self.ga, self.de, self.phi = al, be, ga, de, phi
        self.tA = phi
        self.tB = phi + 2 * al
        self.tC = self.tB + 2 * be
        self.tD = self.tC + 2 * ga
        self.A, self.B, self.C, self.D = pt(self.tA), pt(self.tB), pt(self.tC), pt(self.tD)
        # ángulos interiores medidos con coordenadas
        self.a_ = ang(self.D, self.A, self.B)
        self.b_ = ang(self.A, self.B, self.C)
        self.c_ = ang(self.B, self.C, self.D)
        self.d_ = ang(self.C, self.D, self.A)


MALLA = []
N = 20
for i in range(N):
    for j in range(N):
        for k in range(N):
            if i + j + k < N - 1:
                al, be, ga = (i + 0.5) * PI / N, (j + 0.5) * PI / N, (k + 0.5) * PI / N
                de = PI - al - be - ga
                if de > 1e-6:
                    MALLA.append(Cuad(al, be, ga, de, 0.37 + 0.011 * (i + 3 * j + 7 * k)))
assert len(MALLA) > 1000
# casos de borde: arcos muy desiguales y diámetros
for al, be, ga in ((0.05, 0.05, 0.05), (PI / 2 - 0.01, 0.005, 0.005), (0.01, PI / 2, 0.01), (PI / 4, PI / 4, PI / 4)):
    MALLA.append(Cuad(al, be, ga, PI - al - be - ga, 1.1))


def todas(f):
    return all(f(q) for q in MALLA)


# ---------------------------------------------------------------------------------------------
# Demostración, renglón por renglón
# ---------------------------------------------------------------------------------------------
# 1. Los cuatro arcos forman la circunferencia
V.ok(todas(lambda q: abs((q.tB - q.tA) + (q.tC - q.tB) + (q.tD - q.tC) + (q.tA + 2 * PI - q.tD) - 2 * PI) < EPS
           and abs(q.al + q.be + q.ga + q.de - PI) < EPS),
     "arcos: 2α + 2β + 2γ + 2δ = 2π, es decir, α + β + γ + δ = π (malla de más de 1000 cuadriláteros)",
     en=(H, "2\\alpha + 2\\beta + 2\\gamma + 2\\delta = 2\\pi"))
# 2. Cada ángulo interior abarca los dos arcos que no lo tocan
V.ok(todas(lambda q: abs(q.a_ - (q.be + q.ga)) < EPS and abs(q.b_ - (q.ga + q.de)) < EPS
           and abs(q.c_ - (q.de + q.al)) < EPS and abs(q.d_ - (q.al + q.be)) < EPS),
     "ángulos medidos con coordenadas: A = β + γ, B = γ + δ, C = δ + α, D = α + β",
     en=(H, "A = \\beta + \\gamma,\\quad B = \\gamma + \\delta"))
# 3. Ángulos opuestos suplementarios
V.ok(todas(lambda q: abs(q.b_ + q.d_ - PI) < EPS and abs(q.a_ + q.c_ - PI) < EPS)
     and sp.simplify((sp.Symbol("g") + sp.Symbol("d")) + (sp.Symbol("a") + sp.Symbol("b"))
                     - (sp.Symbol("a") + sp.Symbol("b") + sp.Symbol("g") + sp.Symbol("d"))) == 0,
     "B + D = π y A + C = π (medidos con coordenadas; suma de paréntesis = α + β + γ + δ)",
     en=(H, "B + D = (\\gamma + \\delta) + (\\alpha + \\beta) = \\pi"))


# 4. Un punto P de cada arco ve AC bajo π − B (arco opuesto a B) o bajo B (el arco con B)
def ver_ac(q):
    ok = True
    for u in (0.07, 0.25, 0.5, 0.75, 0.93):
        p_op = pt(q.tC + u * (q.tA + 2 * PI - q.tC))     # arco ADC, opuesto a B (incluye al punto D en su recorrido)
        p_mismo = pt(q.tA + u * (q.tC - q.tA))            # arco ABC, del lado de B
        ok &= abs(ang(q.A, p_op, q.C) - (q.al + q.be)) < EPS and abs(ang(q.A, p_op, q.C) - (PI - q.b_)) < EPS
        ok &= cruz(q.A, q.C, p_op) * cruz(q.A, q.C, q.B) < 0
        ok &= abs(ang(q.A, p_mismo, q.C) - (q.ga + q.de)) < EPS and abs(ang(q.A, p_mismo, q.C) - q.b_) < EPS
        ok &= cruz(q.A, q.C, p_mismo) * cruz(q.A, q.C, q.B) > 0 or p_mismo == q.B
    return ok


V.ok(todas(ver_ac),
     "P en el arco opuesto a B (lado opuesto de AC): ∠APC = α + β = π − B; P en el arco de B (mismo lado): ∠APC = γ + δ = B",
     en=(H, "\\angle\\mathrm{APC} = \\alpha + \\beta = \\pi - B"))
# 5. AC = 2R sin B = 2R sin D
V.ok(todas(lambda q: abs(dist(q.A, q.C) - 2 * R * math.sin(q.b_)) < 1e-8 and abs(dist(q.A, q.C) - 2 * R * math.sin(q.d_)) < 1e-8)
     and sp.simplify(sp.sin(sp.pi - sp.Symbol("B")) - sp.sin(sp.Symbol("B"))) == 0,
     "AC = 2R sin B = 2R sin D (coordenadas) y sin(π − B) = sin B",
     en=(H, "\\mathrm{AC} = 2R\\sin B = 2R\\sin D"))
# 6. Ley de cosenos en los dos triángulos de la diagonal AC; cos D = −cos B
def lc(q, lado1, lado2, ang_):
    return lado1 ** 2 + lado2 ** 2 - 2 * lado1 * lado2 * math.cos(ang_)


V.ok(todas(lambda q: abs(dist(q.A, q.C) ** 2 - lc(q, dist(q.A, q.B), dist(q.B, q.C), q.b_)) < 1e-8),
     "ley de cosenos en △ABC: AC² = AB² + BC² − 2·AB·BC cos B (coordenadas)",
     en=(H, "= \\mathrm{AB}^2 + \\mathrm{BC}^2 - 2\\,\\mathrm{AB}\\cdot\\mathrm{BC}\\cos B"))
V.ok(todas(lambda q: abs(dist(q.A, q.C) ** 2 - lc(q, dist(q.C, q.D), dist(q.D, q.A), q.d_)) < 1e-8),
     "ley de cosenos en △ACD: AC² = CD² + DA² − 2·CD·DA cos D (coordenadas)",
     en=(H, "= \\mathrm{CD}^2 + \\mathrm{DA}^2 - 2\\,\\mathrm{CD}\\cdot\\mathrm{DA}\\cos D"))
V.ok(todas(lambda q: abs(math.cos(q.d_) + math.cos(q.b_)) < EPS
           and abs(dist(q.A, q.C) ** 2 - (dist(q.C, q.D) ** 2 + dist(q.D, q.A) ** 2 + 2 * dist(q.C, q.D) * dist(q.D, q.A) * math.cos(q.b_))) < 1e-8)
     and sp.simplify(sp.cos(sp.pi - sp.Symbol("B")) + sp.cos(sp.Symbol("B"))) == 0,
     "cos D = cos(π − B) = −cos B y AC² = CD² + DA² + 2·CD·DA cos B (coordenadas)",
     en=(H, "= \\mathrm{CD}^2 + \\mathrm{DA}^2 + 2\\,\\mathrm{CD}\\cdot\\mathrm{DA}\\cos B"))
# 7. y 8. Área
V.ok(todas(lambda q: abs(area(q.A, q.B, q.C, q.D) - (area(q.A, q.B, q.C) + area(q.A, q.C, q.D))) < 1e-8
           and abs(area(q.A, q.B, q.C) - 0.5 * dist(q.A, q.B) * dist(q.B, q.C) * math.sin(q.b_)) < 1e-8
           and abs(area(q.A, q.C, q.D) - 0.5 * dist(q.C, q.D) * dist(q.D, q.A) * math.sin(q.d_)) < 1e-8),
     "área: S = [ABC] + [ACD] = ½ AB·BC sin B + ½ CD·DA sin D (fórmula del cordón)",
     en=(H, "\\dfrac{1}{2}\\,\\mathrm{AB}\\cdot\\mathrm{BC}\\sin B + \\dfrac{1}{2}\\,\\mathrm{CD}\\cdot\\mathrm{DA}\\sin D"))
V.ok(todas(lambda q: abs(area(q.A, q.B, q.C, q.D)
                         - 0.5 * (dist(q.A, q.B) * dist(q.B, q.C) + dist(q.C, q.D) * dist(q.D, q.A)) * math.sin(q.b_)) < 1e-8
           and abs(math.sin(q.d_) - math.sin(q.b_)) < EPS),
     "área: S = ½ (AB·BC + CD·DA) sin B, con sin D = sin B",
     en=(H, "\\dfrac{1}{2}\\,(\\mathrm{AB}\\cdot\\mathrm{BC} + \\mathrm{CD}\\cdot\\mathrm{DA})\\sin B"))
# 9. Cuerdas: cada lado y diagonal es 2R por el seno del ángulo inscrito
V.ok(todas(lambda q: abs(dist(q.A, q.B) - 2 * R * math.sin(q.al)) < 1e-8 and abs(dist(q.B, q.C) - 2 * R * math.sin(q.be)) < 1e-8
           and abs(dist(q.C, q.D) - 2 * R * math.sin(q.ga)) < 1e-8 and abs(dist(q.D, q.A) - 2 * R * math.sin(q.de)) < 1e-8
           and abs(dist(q.A, q.C) - 2 * R * math.sin(q.al + q.be)) < 1e-8 and abs(dist(q.B, q.D) - 2 * R * math.sin(q.be + q.ga)) < 1e-8
           and abs(q.d_ - (q.al + q.be)) < EPS and abs(q.a_ - (q.be + q.ga)) < EPS),
     "cuerdas: AB = 2R sin α, BC = 2R sin β, CD = 2R sin γ, DA = 2R sin δ, AC = 2R sin(α + β) (desde D), BD = 2R sin(β + γ) (desde A)",
     en=(H, "\\mathrm{AB} = 2R\\sin\\alpha,\\quad \\mathrm{BC}"))
# 10. Ptolomeo reducido: dividir entre 4R²
a, b, g, d = V.simbolos("a b g d")
V.ok(todas(lambda q: abs(dist(q.A, q.C) * dist(q.B, q.D) - (dist(q.A, q.B) * dist(q.C, q.D) + dist(q.B, q.C) * dist(q.D, q.A))) < 1e-8
           and abs(math.sin(q.al + q.be) * math.sin(q.be + q.ga) - (math.sin(q.al) * math.sin(q.ga) + math.sin(q.be) * math.sin(q.de))) < EPS
           and abs(4 * R ** 2 * math.sin(q.al + q.be) * math.sin(q.be + q.ga) - dist(q.A, q.C) * dist(q.B, q.D)) < 1e-8),
     "Ptolomeo (coordenadas) ⇔, al dividir entre 4R²: sin(α+β) sin(β+γ) = sin α sin γ + sin β sin δ",
     en=(H, "\\sin(\\alpha + \\beta)\\sin(\\beta + \\gamma) = \\sin\\alpha\\sin\\gamma + \\sin\\beta\\sin\\delta"))
# 11–14. Cadena trigonométrica (SymPy), con u = α + γ y δ = π − (α + β + γ)
u_ = a + g
p1 = sp.sin(a + b) * sp.sin(b + g)
p2 = sp.sin(a) * sp.sin(g)
paso1 = sp.Rational(1, 2) * (sp.cos(a - g) - sp.cos(u_ + 2 * b))
paso2 = p2 + sp.Rational(1, 2) * (sp.cos(u_) - sp.cos(u_ + 2 * b))
paso3 = p2 + sp.sin(b) * sp.sin(u_ + b)
paso4 = p2 + sp.sin(b) * sp.sin(sp.pi - (a + b + g))
V.ok(sp.simplify(sp.expand_trig(p1 - paso1)) == 0
     and sp.simplify(sp.expand_trig(sp.sin(a) * sp.sin(b) - sp.Rational(1, 2) * (sp.cos(a - b) - sp.cos(a + b)))) == 0,
     "producto a suma: sin(α+β) sin(β+γ) = ½[cos(α−γ) − cos(u+2β)] con u = α+γ (y sin x sin y = ½[cos(x−y) − cos(x+y)])",
     en=(H, "= \\dfrac{1}{2}\\bigl[\\cos(\\alpha - \\gamma) - \\cos(u {+} 2\\beta)\\bigr]"))
V.ok(sp.simplify(sp.expand_trig(paso1 - paso2)) == 0,
     "producto a suma de sin α sin γ: ½cos(α−γ) = sin α sin γ + ½cos u",
     en=(H, "\\SigA{= \\sin\\alpha\\sin\\gamma + \\dfrac{1}{2}\\bigl[\\cos u - \\cos(u {+} 2\\beta)\\bigr]}"))
x_, y_ = u_, u_ + 2 * b
V.ok(sp.simplify(sp.expand_trig(paso2 - paso3)) == 0
     and sp.simplify(sp.expand_trig(sp.cos(x_) - sp.cos(y_) - 2 * sp.sin((x_ + y_) / 2) * sp.sin((y_ - x_) / 2))) == 0
     and sp.simplify((x_ + y_) / 2 - (u_ + b)) == 0 and sp.simplify((y_ - x_) / 2 - b) == 0,
     "cos x − cos y = 2 sin((x+y)/2) sin((y−x)/2) con x = u, y = u + 2β: ½[cos u − cos(u+2β)] = sin β sin(u+β)",
     en=(H, "\\SigA{= \\sin\\alpha\\sin\\gamma + \\sin\\beta\\sin(u + \\beta)}"))
V.ok(sp.simplify(paso3 - paso4) == 0 and todas(lambda q: abs(math.sin(q.de) - math.sin(q.al + q.ga + q.be)) < EPS)
     and sp.simplify(sp.sin(sp.pi - (u_ + b)) - sp.sin(u_ + b)) == 0,
     "u + β = π − δ: sin(u+β) = sin δ",
     en=(H, "\\SigA{= \\sin\\alpha\\sin\\gamma + \\sin\\beta\\sin\\delta}"))


# 15 y 16. Recíproco: ángulo en D frente a la posición de D respecto de Γ; E = MD ∩ Γ
PRUEBAS = {"recip": 0, "mismo": 0}


def recip(q):
    a_, b_, c_ = q.A, q.B, q.C
    o = circuncentro(a_, b_, c_)
    ok = abs(dist(o, a_) - R) < 1e-8 and abs(dist(o, (0, 0))) < 1e-8
    m = ((a_[0] + c_[0]) / 2, (a_[1] + c_[1]) / 2)
    ok &= dist(m, o) < R - 1e-9                                        # M interior a Γ
    for r_ in (0.15, 0.4, 0.8, 0.97, 1.0, 1.03, 1.2, 2.0, 3.5):        # D del lado de AC opuesto a B, a distintas distancias de M
        for dirn in (0.2, 0.7, 1.3, 1.9, 2.6):
            # dirección de la semirrecta desde M hacia el semiplano opuesto a B
            ux, uy = math.cos(dirn), math.sin(dirn)
            ac = (c_[0] - a_[0], c_[1] - a_[1])
            nrm = (-ac[1], ac[0])
            lado_b = (b_[0] - m[0]) * nrm[0] + (b_[1] - m[1]) * nrm[1]
            comp = ux * nrm[0] + uy * nrm[1]
            if comp * lado_b > 0:
                ux, uy = -ux, -uy                                     # voltear la dirección al lado opuesto a B
            if abs(ux * nrm[0] + uy * nrm[1]) < 0.05 * math.hypot(*nrm):
                continue
            # E: intersección de la semirrecta con Γ (raíz positiva de |m + s u − o|² = R²)
            wx, wy = m[0] - o[0], m[1] - o[1]
            bq = wx * ux + wy * uy
            cq = wx * wx + wy * wy - R * R
            s_e = -bq + math.sqrt(bq * bq - cq)
            e = (m[0] + s_e * ux, m[1] + s_e * uy)
            dpt = (m[0] + r_ * s_e * ux, m[1] + r_ * s_e * uy)         # D = M + r (E − M)
            PRUEBAS["recip"] += 1
            ang_e = ang(a_, e, c_)
            ok &= abs(ang_e - (PI - q.b_)) < 1e-8                      # ∠AEC = π − B
            ang_d = ang(a_, dpt, c_)
            if r_ < 1 - 1e-9:
                ok &= ang_d > ang_e + 1e-9 and dist(dpt, o) < R        # D entre M y E: interior de AEC y de Γ
            elif r_ > 1 + 1e-9:
                ok &= ang_d < ang_e - 1e-9 and dist(dpt, o) > R        # E entre M y D: exterior
            else:
                ok &= abs(ang_d - ang_e) < 1e-8 and abs(dist(dpt, o) - R) < 1e-8
    return ok


V.ok(todas(recip) and PRUEBAS["recip"] > 20000,
     "recíproco: M interior a Γ; la semirrecta MD corta a Γ en E con ∠AEC = π − B; ∠ADC > ∠AEC si D está entre M y E (dentro de Γ), < si E está entre M y D (fuera) y = solo en Γ",
     en=(H, "\\angle\\mathrm{AEC} = \\pi - B"))
V.ok(todas(recip),
     "recíproco: D interior a △AEC ⇒ ∠ADC > ∠AEC; E interior a △ADC ⇒ ∠ADC < ∠AEC; con ∠ADC = π − B = ∠AEC resulta D = E ∈ Γ",
     en=(H, "\\angle\\mathrm{ADC} > \\angle\\mathrm{AEC}"))
# El recíproco también del mismo lado de B (dos ángulos iguales sobre una cuerda y del mismo lado)
def mismo_lado(q):
    ok = True
    for s_, w_ in ((0.15, 0.7), (0.5, 0.5), (0.6, 0.9), (0.2, 1.4), (0.9, 0.3), (1.2, 0.8), (0.3, 0.05), (1.5, 1.5)):
        dpt = (q.B[0] + s_ * (q.C[0] - q.B[0]) + w_ * (q.A[0] - q.B[0]), q.B[1] + s_ * (q.C[1] - q.B[1]) + w_ * (q.A[1] - q.B[1]))
        if cruz(q.A, q.C, dpt) * cruz(q.A, q.C, q.B) <= 1e-6:
            continue                                                   # solo puntos del mismo lado de AC que B
        PRUEBAS["mismo"] += 1
        r_ = dist(dpt, (0, 0))
        a_d = ang(q.A, dpt, q.C)
        if r_ < R - 1e-9:
            ok &= a_d > q.b_ + 1e-9                                    # dentro de Γ: ángulo mayor
        elif r_ > R + 1e-9:
            ok &= a_d < q.b_ - 1e-9                                    # fuera de Γ: ángulo menor
    return ok


V.ok(todas(mismo_lado) and PRUEBAS["mismo"] > 2000,
     "mismo lado de AC que B: dentro de la circunferencia el ángulo en D es mayor que B y fuera es menor; solo en la circunferencia es igual a B")

# ---------------------------------------------------------------------------------------------
# Resultado (cada ítem de la lista)
# ---------------------------------------------------------------------------------------------
V.ok(todas(lambda q: abs(q.b_ + q.d_ - PI) < EPS and abs(q.a_ + q.c_ - PI) < EPS and cruz(q.A, q.C, q.B) * cruz(q.A, q.C, q.D) < 0),
     "Resultado: B + D = π y A + C = π (y B y D están en lados opuestos de AC)")
V.ok(todas(ver_ac) and todas(recip),
     "Resultado: un punto de la circunferencia ve AC bajo B (mismo lado que B) o π − B (lado opuesto); recíproco con B + D = π")
V.ok(todas(lambda q: abs(dist(q.A, q.C) - 2 * R * math.sin(q.b_)) < 1e-8 and abs(dist(q.A, q.C) - 2 * R * math.sin(q.d_)) < 1e-8
           and abs(math.cos(q.d_) + math.cos(q.b_)) < EPS
           and abs((dist(q.A, q.B) ** 2 + dist(q.B, q.C) ** 2 - 2 * dist(q.A, q.B) * dist(q.B, q.C) * math.cos(q.b_))
                   - (dist(q.C, q.D) ** 2 + dist(q.D, q.A) ** 2 + 2 * dist(q.C, q.D) * dist(q.D, q.A) * math.cos(q.b_))) < 1e-8),
     "Resultado: AC = 2R sin B = 2R sin D y la igualdad de las dos expresiones de AC² con +2·CD·DA cos B")
V.ok(todas(lambda q: abs(area(q.A, q.B, q.C, q.D) - 0.5 * (dist(q.A, q.B) * dist(q.B, q.C) + dist(q.C, q.D) * dist(q.D, q.A)) * math.sin(q.b_)) < 1e-8),
     "Resultado: S = ½ (AB·BC + CD·DA) sin B")
V.ok(todas(lambda q: abs(dist(q.A, q.C) * dist(q.B, q.D) - dist(q.A, q.B) * dist(q.C, q.D) - dist(q.B, q.C) * dist(q.D, q.A)) < 1e-8),
     "Resultado: AC·BD = AB·CD + BC·DA")

# ---------------------------------------------------------------------------------------------
# Figura (figuras/herramienta.tex): A 100°, B 200°, C 320°, D 20°; R = 1.4
# ---------------------------------------------------------------------------------------------
Rf = 1.4
fig = (CARPETA / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
P = {k: (Rf * math.cos(math.radians(g)), Rf * math.sin(math.radians(g))) for k, g in (("A", 100), ("B", 200), ("C", 320), ("D", 20))}
coords_ok = all(f"({x:.4f},{y:.4f})" in fig for x, y in P.values())
bf, df = ang(P["A"], P["B"], P["C"]), ang(P["C"], P["D"], P["A"])
arcos = (200 - 100, 320 - 200, 380 - 320, 460 - 380)
V.ok(coords_ok and abs(math.degrees(bf) - 70) < 1e-9 and abs(math.degrees(df) - 110) < 1e-9 and abs(bf + df - PI) < 1e-12
     and sum(arcos) == 360 and 2 * 70 == 60 + 80 and 2 * 110 == 100 + 120
     and cruz(P["A"], P["C"], P["B"]) * cruz(P["A"], P["C"], P["D"]) < 0
     and all(abs(math.hypot(*p) - Rf) < 1e-12 for p in P.values()),
     "figura: coordenadas del .tex sobre la circunferencia de radio 1.4; B = 70° (abarca 60° + 80°), D = 110° (abarca 100° + 120°), B + D = 180°; B y D en lados opuestos de AC")
# ángulos y rótulos de la figura: los arcos azules de B y D parten de las direcciones de sus lados
dirs_b = (math.degrees(math.atan2(P["C"][1] - P["B"][1], P["C"][0] - P["B"][0])), math.degrees(math.atan2(P["A"][1] - P["B"][1], P["A"][0] - P["B"][0])))
dirs_d = (math.degrees(math.atan2(P["A"][1] - P["D"][1], P["A"][0] - P["D"][0])), math.degrees(math.atan2(P["C"][1] - P["D"][1], P["C"][0] - P["D"][0])) + 360)
V.ok(abs(dirs_b[0] - (-10)) < 1e-6 and abs(dirs_b[1] - 60) < 1e-6 and abs(dirs_d[0] - 150) < 1e-6 and abs(dirs_d[1] - 260) < 1e-6
     and "start angle=-10, end angle=60" in fig and "start angle=150, end angle=260" in fig,
     "figura: los arcos azules cubren los ángulos de -10° a 60° en B (70°) y de 150° a 260° en D (110°)")

# ---------------------------------------------------------------------------------------------
# «Cuándo sirve»
# ---------------------------------------------------------------------------------------------
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

# (1) arco opuesto a B mide 2B; menor si B < π/2; ángulo central 2(π − A) por un cuarto punto del arco mayor
V.ok(todas(lambda q: abs((q.tA + 2 * PI - q.tC) - 2 * q.b_) < EPS and (((q.tA + 2 * PI - q.tC) < PI) == (q.b_ < PI / 2))
           if abs(q.b_ - PI / 2) > 1e-6 else True),
     "el arco AC opuesto a B mide 2B y es el menor cuando B < π/2")
# B2008-2: AB = 5, BC = 4, B = 60°: D en el arco menor AC ve AC bajo 120° = π − B y el arco opuesto a B es menor
Bp, Ap = (0.0, 0.0), (5.0, 0.0)
Cp = (4 * math.cos(PI / 3), 4 * math.sin(PI / 3))
oc = circuncentro(Ap, Bp, Cp)
Rc = dist(oc, Ap)
ac = dist(Ap, Cp)
mid = ((Ap[0] + Cp[0]) / 2, (Ap[1] + Cp[1]) / 2)
nr = dist(mid, oc)
Dm = (oc[0] + Rc * (mid[0] - oc[0]) / nr, oc[1] + Rc * (mid[1] - oc[1]) / nr)     # punto medio del arco menor AC
mejor = (0.0, None)
for i in range(1, 2000):                                                          # D recorre el arco menor AC (lado opuesto a B)
    tA_ = math.atan2(Ap[1] - oc[1], Ap[0] - oc[0])
    tC_ = math.atan2(Cp[1] - oc[1], Cp[0] - oc[0])
    # el arco menor AC: ángulo central 2B = 120°
    dth = (tC_ - tA_ + PI) % (2 * PI) - PI
    th = tA_ + dth * i / 2000
    Dp = (oc[0] + Rc * math.cos(th), oc[1] + Rc * math.sin(th))
    s = area(Ap, Cp, Dp)
    if s > mejor[0]:
        mejor = (s, Dp)
V.ok(abs(ac - math.sqrt(21)) < 1e-9 and abs(Rc - math.sqrt(7)) < 1e-9 and abs(abs(dth) - 2 * PI / 3) < 1e-9
     and cruz(Ap, Cp, Dm) * cruz(Ap, Cp, Bp) < 0 and abs(ang(Ap, Dm, Cp) - 2 * PI / 3) < 1e-9
     and abs(ang(Ap, Dm, Cp) - (PI - PI / 3)) < 1e-9,
     "cita MEXT 2008 · Sección 2: B = 60° < π/2, el arco AC opuesto a B mide 2B = 120° (menor) y un punto de él ve AC bajo π − B = 120°")
# (3) máximo del área de ACD: la ley de cosenos y la desigualdad de las medias dan CD·DA ≤ AC²/(2(1 − cos D)), con igualdad en CD = DA
cd_da_max = ac ** 2 / (2 * (1 - math.cos(2 * PI / 3)))
V.ok(abs(cd_da_max - 7) < 1e-9
     and abs(mejor[0] - 0.5 * cd_da_max * math.sin(2 * PI / 3)) < 1e-5
     and abs(dist(mejor[1], Ap) - dist(mejor[1], Cp)) < 1e-2
     and abs(area(Ap, Bp, Cp) + mejor[0] - 27 * math.sqrt(3) / 4) < 1e-5
     and r"\dfrac{27\sqrt{3}}{4}" in probs["B2008-2"]["respuesta_oficial"]
     and sp.simplify(sp.Symbol("x", positive=True) ** 2 + sp.Symbol("y", positive=True) ** 2
                     - 2 * sp.Symbol("x", positive=True) * sp.Symbol("y", positive=True)
                     - (sp.Symbol("x", positive=True) - sp.Symbol("y", positive=True)) ** 2) == 0,
     "cita MEXT 2008 · Sección 2: con AC y ∠D fijos, CD·DA ≤ AC²/(2(1 − cos D)) (AM-GM), el área de ACD es máxima en CD = DA, punto medio del arco, y el área total coincide con la clave oficial")
# B2023-1-2: A = 11π/12 obtuso, AO = 3: un punto del arco mayor BC ve BC bajo π − A y el central es 2(π − A)
Aa, Ro = 11 * PI / 12, 3.0
Bq, Cq = pt(0.0, Ro), pt(2 * (PI - Aa), Ro)                                # BC con central 2(π − A) = π/6
A_arco_menor = pt(PI - Aa, Ro)                                             # punto A: en el arco menor BC (lado opuesto del centro)
D_mayor = pt(PI + (PI - Aa), Ro)                                           # punto del arco mayor BC
V.ok(abs(ang(Bq, A_arco_menor, Cq) - Aa) < 1e-9 and abs(ang(Bq, D_mayor, Cq) - (PI - Aa)) < 1e-9
     and abs(ang(Bq, (0, 0), Cq) - 2 * (PI - Aa)) < 1e-9 and abs(2 * (PI - Aa) - PI / 6) < 1e-12
     and abs(0.5 * Ro ** 2 * math.sin(2 * (PI - Aa)) - 9 / 4) < 1e-9
     and r"\dfrac{9}{4}" in probs["B2023-1-2"]["respuesta_oficial"],
     "cita MEXT 2023 · Sección 1 · Pregunta 2: A = 11π/12 obtuso (en el arco menor), un punto del arco mayor BC ve BC bajo π − A y ∠BOC = 2(π − A) (clave oficial: área 9/4)")
# (2) circunradio a partir de una diagonal y su ángulo opuesto, y área del cuadrilátero
V.ok(todas(lambda q: abs(dist(q.A, q.C) / (2 * math.sin(q.d_)) - R) < 1e-8 and abs(dist(q.B, q.D) / (2 * math.sin(q.c_)) - R) < 1e-8),
     "R = AC/(2 sin D) = AC/(2 sin B) y R = BD/(2 sin A)")
# (4) Ptolomeo: otra diagonal a partir de los cuatro lados y una diagonal
V.ok(todas(lambda q: abs(dist(q.B, q.D) - (dist(q.A, q.B) * dist(q.C, q.D) + dist(q.B, q.C) * dist(q.D, q.A)) / dist(q.A, q.C)) < 1e-8)
     and todas(lambda q: all(abs(ang(q.A, p, q.C) - q.b_) < EPS for p in (pt(q.tA + 0.3 * (q.tC - q.tA)), pt(q.tA + 0.8 * (q.tC - q.tA))))),
     "con los cuatro lados y AC se despeja BD = (AB·CD + BC·DA)/AC; dos puntos del mismo lado de AC con ∠ = B están en la circunferencia")

# ---------------------------------------------------------------------------------------------
# «Cuándo no sirve»
# ---------------------------------------------------------------------------------------------
# paralelogramo: B = D; B + D = 2B = π solo si B = π/2. Rombo con B = 60°: B + D = 2π/3 y no es inscriptible
romb = [(0.5, math.sqrt(3) / 2), (0.0, 0.0), (1.0, 0.0), (1.5, math.sqrt(3) / 2)]          # A, B, C, D con B = 60°
rect = [(0.0, 0.0), (3.0, 0.0), (3.0, 2.0), (0.0, 2.0)]
# trapecio isósceles (inscriptible) y no isósceles (no inscriptible), AB ∥ CD
tr_iso = [(0.0, 0.0), (4.0, 0.0), (3.0, 2.0), (1.0, 2.0)]
tr_no = [(0.0, 0.0), (4.0, 0.0), (3.0, 2.0), (0.5, 2.0)]


def concíclico(p):
    o = circuncentro(p[0], p[1], p[2])
    return abs(dist(o, p[3]) - dist(o, p[0])) < 1e-9


def bd(p):
    """(B, D) de un cuadrilátero ABCD dado por sus vértices."""
    return ang(p[0], p[1], p[2]), ang(p[2], p[3], p[0])


Br, Dr = bd(romb)
Bq_, Dq_ = bd(rect)
Bi, Di = bd(tr_iso)
Bn, Dn = bd(tr_no)
V.ok(abs(Br - PI / 3) < 1e-9 and abs(Dr - PI / 3) < 1e-9 and abs(Br + Dr - 2 * PI / 3) < 1e-9 and not concíclico(romb),
     "rombo con B = 60°: B = D = 60°, B + D = 2π/3 ≠ π y sus cuatro vértices no están en una circunferencia")
V.ok(abs(Bq_ - PI / 2) < 1e-9 and abs(Bq_ + Dq_ - PI) < 1e-9 and concíclico(rect)
     and sp.solve(sp.Eq(2 * sp.Symbol("B"), sp.pi), sp.Symbol("B")) == [sp.pi / 2],
     "paralelogramo: B = D, de modo que B + D = 2B = π solo si B = π/2; el rectángulo sí es inscriptible")
V.ok(abs(dist(tr_iso[0], tr_iso[3]) - dist(tr_iso[1], tr_iso[2])) < 1e-9 and abs(Bi + Di - PI) < 1e-9 and concíclico(tr_iso)
     and abs(dist(tr_no[0], tr_no[3]) - dist(tr_no[1], tr_no[2])) > 0.05 and abs(Bn + Dn - PI) > 0.05 and not concíclico(tr_no)
     and abs(tr_iso[2][1] - tr_iso[3][1]) < 1e-12 and abs(tr_no[2][1] - tr_no[3][1]) < 1e-12 and tr_iso[0][1] == tr_iso[1][1] == tr_no[0][1] == tr_no[1][1] == 0,
     "trapecio (AB ∥ CD): el isósceles cumple B + D = π y es inscriptible; uno con lados no paralelos de distinta longitud no")
# Ptolomeo: desigualdad estricta en cuadriláteros convexos no inscriptibles
no_insc = [((0.0, 0.0), (4.0, 0.0), (3.5, 2.5), (0.5, 3.0)), ((0.0, 0.0), (5.0, 0.0), (4.0, 1.0), (0.5, 2.0)),
           tuple(tr_no), tuple(romb), ((0.0, 0.0), (3.0, -0.5), (4.0, 2.0), (-0.5, 3.0))]
V.ok(all(dist(p[0], p[2]) * dist(p[1], p[3]) < dist(p[0], p[1]) * dist(p[2], p[3]) + dist(p[1], p[2]) * dist(p[3], p[0]) - 1e-9
         and abs(circuncentro(p[0], p[1], p[2])[0] - circuncentro(p[0], p[1], p[3])[0]) + abs(circuncentro(p[0], p[1], p[2])[1] - circuncentro(p[0], p[1], p[3])[1]) > 1e-6
         for p in no_insc),
     "Ptolomeo con desigualdad estricta AC·BD < AB·CD + BC·DA en cinco cuadriláteros convexos no inscriptibles")
# orden cruzado: B y D en el mismo arco AC: ∠ABC = ∠ADC
def ordenes_cruzados():
    out = []
    for t0 in (0.3, 1.9):
        for u in (0.2, 0.5):
            for w in (0.3, 0.6):
                for z in (0.4, 0.7):
                    A_ = pt(t0)
                    B_ = pt(t0 + u)
                    D_ = pt(t0 + u + w)
                    C_ = pt(t0 + u + w + z)                              # circular order: A, B, D, C
                    out.append((A_, B_, C_, D_))
    return out


cr = ordenes_cruzados()
V.ok(len(cr) == 16 and all(abs(ang(a_, b_, c_) - ang(a_, d_, c_)) < EPS and abs(ang(a_, b_, c_) + ang(a_, d_, c_) - PI) > 1e-3
                          and cruz(a_, c_, b_) * cruz(a_, c_, d_) > 0
                          for a_, b_, c_, d_ in cr),
     "orden cruzado (B y D en el mismo arco AC): ∠ABC = ∠ADC, no suplementarios")
# hexágono y pentágono inscritos: ningún par fijo de ángulos suplementarios (dos hexágonos con distinto A + D)
def hexa(arcs):
    ts = [0.2]
    for g_ in arcs[:-1]:
        ts.append(ts[-1] + g_)
    ps = [pt(t) for t in ts]
    n = len(ps)
    return [ang(ps[i - 1], ps[i], ps[(i + 1) % n]) for i in range(n)]


h2 = hexa([0.5, 1.2, 0.9, 1.1, 1.3, 2 * PI - 5.0])
p1 = hexa([0.9, 1.4, 1.2, 1.5, 2 * PI - 5.0])
p2 = hexa([1.1, 1.0, 1.3, 1.2, 2 * PI - 4.6])
V.ok(abs(h2[0] + h2[3] - PI) > 0.05 and abs(h2[1] + h2[4] - PI) > 0.05 and abs(p1[0] + p1[2] - PI) > 0.05 and abs(p2[0] + p2[2] - PI) > 0.05
     and abs((p1[0] + p1[2]) - (p2[0] + p2[2])) > 0.05,
     "hexágono y pentágono inscritos sin pares suplementarios: los pares de vértices no suman π ni repiten la suma de una figura a otra")
# B2006-2: razón de áreas de triángulos con vértice en el centro: sin α : sin β = 1 : 2 y área = 5√15/16 (central, sin ángulos del cuadrilátero)
cb = sp.Rational(1, 4)
sb = sp.sqrt(1 - cb ** 2)
sa = sp.sin(2 * sp.acos(cb))
V.ok(sp.simplify(sa / sb - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.Rational(1, 2) * (sa + sb + sb) - 5 * sp.sqrt(15) / 16) == 0
     and r"\dfrac{5\sqrt{15}}{16}" in probs["B2006-2"]["respuesta_oficial"] and "1 : 2" in probs["B2006-2"]["respuesta_oficial"],
     "cita MEXT 2006 · Sección 2: la razón de áreas ½R² sin(central) da sin α : sin β = 1 : 2 y el área 5√15/16 (clave oficial) sin usar los ángulos del cuadrilátero")

# Un vértice interior del triángulo muestra por qué el recíproco pide convexidad.
A, B, C = (1, 0), (-0.5, math.sqrt(3)/2), (-0.5, -math.sqrt(3)/2)
D = (0, 0)
V.ok(abs(ang(A, B, C) + ang(A, D, C) - PI) < EPS and math.dist(D, (0, 0)) != math.dist(A, (0, 0)),
     "sin convexidad dos ángulos ordinarios suman pi aunque D sea el centro y no pertenezca a la circunferencia")
V.fin()
