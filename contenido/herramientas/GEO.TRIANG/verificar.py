"""Verificación de la Herramienta «Triángulos: lados, ángulos y áreas» (GEO.TRIANG)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, b, c, A, B, C, R, S = V.simbolos("a b c A B C R S", positive=True)

# Resultado: con la ley de senos (a = 2R sin A, etc.) las tres formas del área coinciden (no interviene A + B + C = pi)
Rr = sp.Symbol("Rr", positive=True)
a_ls, b_ls, c_ls = (2 * Rr * sp.sin(t) for t in (A, B, C))
S_A = sp.Rational(1, 2) * b_ls * c_ls * sp.sin(A)
S_B = sp.Rational(1, 2) * c_ls * a_ls * sp.sin(B)
S_C = sp.Rational(1, 2) * a_ls * b_ls * sp.sin(C)
V.ok(sp.simplify(S_A - 2 * Rr**2 * sp.sin(A) * sp.sin(B) * sp.sin(C)) == 0
     and sp.simplify(S_B - S_A) == 0 and sp.simplify(S_C - S_A) == 0,
     "área: S = (1/2) bc sin A = (1/2) ca sin B = (1/2) ab sin C = 2R² sin A sin B sin C con a = 2R sin A, b = 2R sin B, c = 2R sin C")

# Demostración
h = b * sp.sin(A)
V.ok(sp.simplify(sp.sin(sp.pi - A) - sp.sin(A)) == 0,
     "altura h = b sin A válida para A en (0, pi) porque sin(pi - A) = sin A",
     en=("herramienta", "Altura desde $\\mathrm{C}$ sobre la recta $\\mathrm{AB}$"))

V.ok(sp.simplify(sp.Rational(1, 2) * c * h - sp.Rational(1, 2) * b * c * sp.sin(A)) == 0,
     "área S = (1/2) c h = (1/2) b c sin A",
     en=("herramienta", "\\Ini[Área:]{S}{= \\dfrac{1}{2}ch"))

# Proyección dirigida: A(0, 0), B(c, 0), C(b cos A, b sin A), H(b cos A, 0); BH = |c - b cos A| con A agudo, recto y obtuso
proy_ok = True
for Ag_, cg_, bg_ in [(sp.pi / 6, 5, 3), (sp.pi / 3, 2, 3), (sp.pi / 2, 4, 3), (2 * sp.pi / 3, 4, 3), (5 * sp.pi / 6, 2, 5), (sp.pi / 3, 3, 6)]:
    Cx_, Cy_ = bg_ * sp.cos(Ag_), bg_ * sp.sin(Ag_)
    BH_ = sp.Abs(cg_ - Cx_)                                   # H = (Cx_, 0), B = (cg_, 0)
    a2_ = (Cx_ - cg_)**2 + Cy_**2                             # BC² por coordenadas
    proy_ok &= sp.simplify(a2_ - (Cy_**2 + BH_**2)) == 0 and sp.simplify(a2_ - (bg_**2 + cg_**2 - 2 * bg_ * cg_ * sp.cos(Ag_))) == 0
V.ok(proy_ok, "proyección dirigida: BH = |c - b cos A| y a² = h² + BH² = b² + c² - 2bc cos A con A agudo, recto y obtuso (por coordenadas)",
     en=("herramienta", "Proyección dirigida sobre $\\mathrm{AB}$"))

cosenos_rhs = sp.trigsimp(h**2 + (c - b * sp.cos(A))**2)
V.igual(cosenos_rhs, b**2 + c**2 - 2 * b * c * sp.cos(A),
        "ley de cosenos: h² + (c - b cos A)² = b² + c² - 2 b c cos A",
        en=("herramienta", "Por Pitágoras en $\\triangle\\mathrm{CHB}$"))

# Ley de senos a partir de igualdad de áreas: dividir por (1/2) a b c
S1 = sp.Rational(1, 2) * b * c * sp.sin(A)
S2 = sp.Rational(1, 2) * c * a * sp.sin(B)
S3 = sp.Rational(1, 2) * a * b * sp.sin(C)
denom = sp.Rational(1, 2) * a * b * c
V.ok(sp.simplify(S1 / denom - sp.sin(A) / a) == 0
     and sp.simplify(S2 / denom - sp.sin(B) / b) == 0
     and sp.simplify(S3 / denom - sp.sin(C) / c) == 0,
     "ley de senos: al dividir las tres expresiones del área por (1/2) a b c se obtiene sin A / a = sin B / b = sin C / c",
     en=("herramienta", "Igualando áreas y dividiendo por"))

# Caso B = pi/2 de la justificación de Pitágoras: el pie de la altura H coincide con B y queda a = h
cB = sp.Symbol("cB", positive=True)
aB = sp.Symbol("aB", positive=True)
bB = sp.sqrt(cB**2 + aB**2)                      # A(0, 0), B(c, 0), C(c, a): ángulo recto en B
cosA_B = cB / bB
V.ok(sp.simplify(cB - bB * cosA_B) == 0 and sp.simplify(sp.sqrt(bB**2 - cB**2) - aB) == 0,
     "B = pi/2: AH = b cos A = c, es decir H = B, y a² = h² + 0 se reduce a a = h",
     en=("herramienta", "Por Pitágoras en $\\triangle\\mathrm{CHB}$"))


# Circunradio: casos A = pi/2 y A ≠ pi/2 con el diámetro BD (coordenadas con radio R = 1)
def _punto(t):
    return sp.Matrix([sp.cos(t), sp.sin(t)])


def _angulo(P, Q, Rr):
    """Ángulo en Q del triángulo P-Q-R (flotante)."""
    u, v = P - Q, Rr - Q
    return math.acos(max(-1.0, min(1.0, float(sp.N(u.dot(v) / (u.norm() * v.norm()), 30)))))


def _lado(P, Q, X):
    """Signo del lado de la recta PQ en que cae X (producto vectorial)."""
    return float((Q - P)[0] * (X - P)[1] - (Q - P)[1] * (X - P)[0])


pi_f = float(sp.pi)
todos = True
casos_vistos = set()
for Bg, Cg in [(sp.pi / 3, sp.pi / 4), (sp.pi / 5, sp.pi / 6), (sp.pi / 8, sp.pi / 2), (sp.pi / 2, sp.pi / 6),
               (sp.pi / 6, sp.pi / 12), (sp.pi / 4, sp.pi / 3), (sp.pi / 12, sp.pi / 12), (sp.pi / 3, sp.pi / 2), (sp.pi / 6, sp.pi / 3)]:
    Ag = sp.pi - Bg - Cg
    PA, PB, PC = _punto(0), _punto(2 * Cg), _punto(-2 * Bg)   # inscritos con ángulos A, B, C
    PD = -PB                                                  # extremo del diámetro por B
    lado_a = float((PB - PC).norm())
    todos &= abs(lado_a - 2 * float(sp.sin(Ag))) < 1e-12      # a = 2R sin A con R = 1
    if abs(float(Ag) - pi_f / 2) < 1e-12:
        todos &= float((PD - PC).norm()) < 1e-12              # A = pi/2: D = C, BC es diámetro
        casos_vistos.add("recto")
    else:
        todos &= abs(_angulo(PB, PC, PD) - pi_f / 2) < 1e-9   # ángulo BCD = pi/2
        angD = _angulo(PB, PD, PC)
        mismo_lado = _lado(PB, PC, PA) * _lado(PB, PC, PD) > 0
        esperado = float(Ag) if mismo_lado else pi_f - float(Ag)
        todos &= abs(angD - esperado) < 1e-9                  # ángulo BDC = A o pi - A según el lado
        todos &= abs(2 * math.sin(angD) - lado_a) < 1e-9      # a = BD sin(BDC) = 2R sin A
        casos_vistos.add("mismo" if mismo_lado else "opuesto")
        # los dos inscritos en la cuerda BC (A y BDC) miden la mitad del ángulo central BOC o su suplementario
        central = _angulo(PB, sp.Matrix([0, 0]), PC)
        for ins in (float(Ag), angD):
            todos &= abs(ins - central / 2) < 1e-9 or abs(ins - (pi_f - central / 2)) < 1e-9
V.ok(todos and casos_vistos == {"recto", "mismo", "opuesto"},
     "circunradio: a = 2R sin A con A = pi/2 (D = C), BDC = A (mismo lado) y BDC = pi - A (lados opuestos); los inscritos en BC miden BOC/2 o pi - BOC/2",
     en=[("herramienta", "Si $A = \\dfrac{\\pi}{2}$, $\\mathrm{BC}$ es un diámetro"),
         ("herramienta", "Si $A \\neq \\dfrac{\\pi}{2}$, sea")])

# Resultado: forma despejada, suma de ángulos y ángulo exterior
cosA_desp = (b**2 + c**2 - a**2) / (2 * b * c)
V.ok(sp.simplify(sp.solve(sp.Eq(a**2, b**2 + c**2 - 2 * b * c * sp.cos(A)), sp.cos(A))[0] - cosA_desp) == 0,
     "forma despejada de la ley de cosenos: cos A = (b² + c² − a²)/(2bc)")
V.ok(sp.simplify((sp.pi - C) - (A + B).subs(A, sp.pi - B - C)) == 0,
     "ángulo exterior en C = π − C = A + B, con A + B + C = π")
tt = sp.Symbol("tt", real=True)
V.ok(sp.simplify(sp.cos(sp.pi - tt) + sp.cos(tt)) == 0 and sp.simplify(sp.sin(sp.pi - tt) - sp.sin(tt)) == 0
     and sp.simplify(sp.diff(sp.cos(tt), tt) + sp.sin(tt)) == 0
     and all(sp.sin(sp.pi * k_ / 24) > 0 for k_ in range(1, 24))
     and all(sp.cos(sp.pi * k_ / 24) > sp.cos(sp.pi * (k_ + 1) / 24) for k_ in range(1, 23)),
     "el seno no distingue A de π − A; el coseno cambia de signo con π − A y es inyectivo en (0, π) (derivada −sin t < 0 allí, comprobado en una malla)")

# Cuándo sirve: cadena lados -> cos A -> sin A -> S y R (identidad con la fórmula de Herón)
s_h = (a + b + c) / 2
sinA_cad = sp.sqrt(1 - cosA_desp**2)
S_cad = sp.Rational(1, 2) * b * c * sinA_cad
V.ok(sp.simplify(S_cad**2 - s_h * (s_h - a) * (s_h - b) * (s_h - c)) == 0
     and sp.simplify((a / (2 * sinA_cad)) * (4 * S_cad) - a * b * c) == 0,
     "cadena: S = (1/2) bc sin A y R = a/(2 sin A) = abc/(4S) con sin A = sqrt(1 − cos² A)")
V.ok(sp.simplify(sp.sin(sp.pi / 3) / sp.sin(sp.pi / 6) - sp.sqrt(3)) == 0
     and sp.simplify(sp.sin(sp.pi / 2) / sp.sin(sp.pi / 6) - 2) == 0
     and sp.simplify(sp.sin(sp.pi / 2) / sp.sin(sp.pi / 4) - sp.sqrt(2)) == 0,
     "proporciones 1 : sqrt(3) : 2 (30-60-90) y 1 : 1 : sqrt(2) (45-45-90) a partir de la ley de senos")
V.ok(sp.simplify(sp.sin(A) / sp.sin(B) - (2 * R * sp.sin(A)) / (2 * R * sp.sin(B))) == 0,
     "tres ángulos sin longitud: a : b : c = sin A : sin B : sin C (a = 2R sin A, etc.)")

# Cuándo no sirve: caso ambiguo. La ley de cosenos como cuadrática en el lado desconocido x
xc = sp.Symbol("xc", real=True)
V.ok(sp.expand((xc**2 - 2 * b * sp.cos(A) * xc + (b**2 - a**2)) - (xc**2 + b**2 - 2 * b * xc * sp.cos(A) - a**2)) == 0,
     "caso ambiguo: a² = b² + x² − 2bx cos A equivale a x² − 2b cos A·x + (b² − a²) = 0")
# dos soluciones cuando a < b (ejemplo a = 5, b = 8, A = pi/6): raíces 4√3 ± 3, ambas positivas
raices_amb = sp.solve(xc**2 - 2 * 8 * sp.cos(sp.pi / 6) * xc + (8**2 - 5**2), xc)
# una sola cuando a > b: el producto de raíces b² − a² es negativo (a = 9, b = 8, A = pi/6)
raices_mayor = sp.solve(xc**2 - 2 * 8 * sp.cos(sp.pi / 6) * xc + (8**2 - 9**2), xc)
V.ok(sorted(raices_amb, key=float) == [4 * sp.sqrt(3) - 3, 4 * sp.sqrt(3) + 3] and all(r_ > 0 for r_ in raices_amb)
     and len([r_ for r_ in raices_mayor if r_ > 0]) == 1 and (8**2 - 9**2) < 0,
     "caso ambiguo: con a < b hay dos raíces positivas (5, 8, pi/6: 4√3 ± 3); con a > b solo una (producto b² − a² < 0)")
V.ok(sp.simplify(sp.Rational(8, 9) * sp.sin(sp.pi / 6) - sp.Rational(4, 9)) == 0
     and sp.asin(sp.Rational(4, 9)) < sp.pi / 6,
     "ángulo dado opuesto al lado mayor (a = 9 > b = 8): sin B = (8/9) sin(pi/6) = 4/9 y B < A, luego B es agudo y único")

# Remisiones a oficiales (contra su enunciado y su clave de datos/problemas.csv)
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_cl = lambda i: rc[i]["clave"].replace(" ", "")
V.ok(sp.simplify(sp.sqrt(5**2 + 4**2 - 2 * 5 * 4 * sp.cos(sp.pi / 3)) - sp.sqrt(21)) == 0
     and r"\sqrt{21}" in _cl("B2008-2") and sp.simplify(sp.sqrt(21) / (2 * sp.sin(sp.pi / 3)) - sp.sqrt(7)) == 0
     and r"\sqrt{7}" in _cl("B2008-2") and "60" in rc["B2008-2"]["enunciado"]
     and "circumcircle" in rc["B2008-2"]["enunciado"],
     "cita B2008-2: con dos lados y 60° la ley de cosenos da AC = √21 y la ley de senos el circunradio √7 (clave oficial)")
rr_ = sp.Symbol("rr_", positive=True)
V.ok(sp.expand(1 + rr_**2 - 2 * rr_ * sp.cos(sp.pi / 3) - (rr_**2 - rr_ + 1)) == 0
     and r"\sqrt{r^2-r+1}" in _cl("B2014-2") and "distance" in rc["B2014-2"]["enunciado"],
     "cita B2014-2: la ley de cosenos con 60° da d² = 1 + r² − r (clave oficial √(r² − r + 1))")
V.ok("sin" in rc["B2006-2"]["metodo"] and "areas of the triangles" in rc["B2006-2"]["enunciado"]
     and "radius of this circle is 1" in rc["B2006-2"]["enunciado"] and "angle" in rc["B2006-2"]["enunciado"].lower(),
     "cita B2006-2: las áreas de los triángulos con dos radios son (1/2) sin del ángulo central (método del análisis)")
V.ok(sp.simplify(1 / sp.tan(sp.pi / 6) - sp.sqrt(3)) == 0 and r"\sqrt{3}" in _cl("B2023-1-3")
     and "rectángulo" in rc["B2023-1-3"]["metodo"],
     "cita B2023-1-3: el triángulo rectángulo 30-60-90 da AD = √3 sin leyes generales (clave oficial)")

# Figura (figuras/herramienta.tex): A(0, 0), B(3.4, 0), C(1.1, 2.2), H(1.1, 0)
Ax, Ay = sp.Rational(0), sp.Rational(0)
Bx, By = sp.Rational(17, 5), sp.Rational(0)
Cx, Cy = sp.Rational(11, 10), sp.Rational(11, 5)
Hx, Hy = sp.Rational(11, 10), sp.Rational(0)
V.ok(Ax < Hx < Bx and Cy > 0, "figura: H(1.1, 0) cae estrictamente entre A(0, 0) y B(3.4, 0)")
V.ok(sp.atan2(Cy - Ay, Cx - Ax) == sp.atan(2) and sp.simplify(Cy - sp.sqrt(Cx**2 + Cy**2) * sp.sin(sp.atan(2))) == 0,
     "figura: ángulo en A = atan(2.2/1.1) = atan(2) ≈ 63.435° y la altura CH = 2.2 es b sin A con b = AC")

V.fin()
