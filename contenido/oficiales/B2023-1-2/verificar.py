"""Verificación de MEXT 2023 · Sección 1 · Pregunta 2 (B2023-1-2)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

# 1. Solución del oficial
R = sp.Integer(3)
A = sp.Rational(11, 12) * sp.pi
theta = 2 * (sp.pi - A)
S = sp.Rational(1, 2) * R**2 * sp.sin(theta)

V.exento("solucion", "radios de la circunferencia circunscrita", "definición de circuncentro")
V.ok(A > sp.pi / 2 and 0 < theta < sp.pi, "A = 11pi/12 > pi/2 está en el arco menor y 0 < theta < pi",
     en=("solucion", "el vértice $\\mathrm{A}$ cae en el arco menor"))
V.ok(theta == sp.pi / 6, "ángulo central interior theta = 2(pi - 11pi/12) = pi/6",
     en=("solucion", "Ángulo central interior:"))
V.confirmar("solucion", "theta", theta)
V.igual(S, sp.Rational(9, 4), "área S = (1/2)*3^2*sin(pi/6) = 9/4", en=("solucion", "sin calcular $\\mathrm{BC}$"))
V.confirmar("solucion", "S", S)
V.clave([S])
V.ok(float(V.fila["puntos"]) == 4, "nota de la respuesta: 4 pts")

# Figura: O(0, 0), B en 255°, C en 285°, A en 270°, radio 3
Bx, By = 3 * sp.cos(sp.rad(255)), 3 * sp.sin(sp.rad(255))
Cx, Cy = 3 * sp.cos(sp.rad(285)), 3 * sp.sin(sp.rad(285))
Ax, Ay = sp.Integer(0), sp.Integer(-3)
V.ok(sp.simplify(Bx**2 + By**2) == 9 and sp.simplify(Cx**2 + Cy**2) == 9 and Ax**2 + Ay**2 == 9,
     "figura: A, B, C sobre la circunferencia de radio 3")
# Ángulo central BOC = 30° = pi/6 y área = 9/4 por producto cruzado
area_fig = sp.simplify(sp.Rational(1, 2) * abs(Bx * Cy - Cx * By))
V.igual(area_fig, sp.Rational(9, 4), "figura: área de BOC a escala exacta = 9/4")
# Ángulo inscrito BAC = 11pi/12
vAB = (Bx - Ax, By - Ay)
vAC = (Cx - Ax, Cy - Ay)
cos_BAC = sp.simplify((vAB[0] * vAC[0] + vAB[1] * vAC[1])
                      / sp.sqrt((vAB[0]**2 + vAB[1]**2) * (vAC[0]**2 + vAC[1]**2)))
V.ok(sp.simplify(cos_BAC - sp.cos(sp.Rational(11, 12) * sp.pi)) == 0,
     "figura: ángulo BAC = 11pi/12")

# 2. Discusión y Trampa
A_sym, R_sym = V.simbolos("A R", positive=True)
V.exento("solucion", "\\angle\\mathrm{BOC} = \\begin{cases}", "fórmula por casos del ángulo central")
V.ok(sp.simplify(sp.Rational(1, 2) * R_sym**2 * sp.sin(2 * (sp.pi - A_sym))
                 + sp.Rational(1, 2) * R_sym**2 * sp.sin(2 * A_sym)) == 0,
     "discusión: (1/2) R² sin(2(pi - A)) = -(1/2) R² sin(2A) = (1/2) R² |sin(2A)|",
     en=("solucion", "S_{\\triangle\\mathrm{BOC}} = \\dfrac{1}{2}R^2"))
V.igual(sp.Rational(1, 2) * (6 * sp.sin(sp.pi / 12)) * (3 * sp.cos(sp.pi / 12)), sp.Rational(9, 4),
        "método alternativo: (1/2)(6 sin(pi/12))(3 cos(pi/12)) = 9/4",
        en=("solucion", "\\dfrac{1}{2}\\,\\mathrm{BC}\\cdot h"))
V.ok(sp.Rational(1, 2) * 3**2 * sp.sin(2 * A) == -sp.Rational(9, 4),
     "Trampa: tomar 2A = 11pi/6 da (1/2)*9*sin(11pi/6) = -9/4")

# Método alternativo: h = R|cos A| por Pitágoras en OMB (M punto medio de BC), sin casos
V.ok(sp.simplify(R_sym**2 - (2 * R_sym * sp.sin(A_sym) / 2)**2 - R_sym**2 * sp.cos(A_sym)**2) == 0
     and all(sp.simplify(sp.sqrt(R_sym**2 - (2 * R_sym * sp.sin(a_) / 2)**2).subs(R_sym, 3) - 3 * abs(sp.cos(a_))) == 0
             for a_ in (sp.pi / 12, sp.Rational(11, 12) * sp.pi, sp.pi / 3, sp.Rational(5, 6) * sp.pi)),
     "método alternativo: h² = R² - (BC/2)² = R² - R² sin²A = R² cos²A, luego h = R|cos A| (A agudo u obtuso)")
V.ok(abs(3 * sp.cos(sp.Rational(11, 12) * sp.pi)) == 3 * sp.cos(sp.pi / 12),
     "método alternativo: R|cos(11pi/12)| = 3 cos(pi/12)")

# Trampa: theta = pi - A = pi/12 da área positiva y errónea; la comprobación BC = 2R sin(theta/2) la descarta
th_mal = sp.pi - A
V.ok(sp.Rational(1, 2) * 3**2 * sp.sin(th_mal) > 0 and sp.simplify(sp.Rational(1, 2) * 3**2 * sp.sin(th_mal) - S) != 0
     and sp.simplify(2 * 3 * sp.sin(th_mal / 2) - 2 * 3 * sp.sin(A)) != 0
     and sp.simplify(2 * 3 * sp.sin(theta / 2) - 2 * 3 * sp.sin(A)) == 0,
     "Trampa: theta = pi - A = pi/12 da área positiva ≠ 9/4, y 2R sin(theta/2) ≠ 2R sin A; con theta = pi/6 coinciden")

# 3. Prácticas y respuestas
# Gemela: R = 4, A = 5pi/6 -> theta = pi/3, S = 4 sqrt(3)
Rg, Ag = sp.Integer(4), sp.Rational(5, 6) * sp.pi
thetag = 2 * (sp.pi - Ag)
Sg = sp.Rational(1, 2) * Rg**2 * sp.sin(thetag)
V.exento("respuestas", "radios de la circunferencia", "definición de circuncentro")
V.confirmar("respuestas", "theta", thetag)
V.confirmar("respuestas", "S", Sg)
V.ok(thetag == sp.pi / 3 and Sg == 4 * sp.sqrt(3), "gemela: theta = pi/3, S = 4 sqrt(3)",
     en=("respuestas", "2\\left(\\pi - \\dfrac{5}{6}\\pi\\right)"))
V.ok(sp.Rational(1, 2) * Rg**2 * sp.sin(2 * Ag) == -4 * sp.sqrt(3),
     "gemela SiSeObtuvo: usar 2A = 5pi/3 da -4 sqrt(3)")

# Variación: R = 6, S = 18 -> sin(theta) = 1 => theta = pi/2 => A = 3pi/4, BC = 6 sqrt(2)
Rv, Sv = sp.Integer(6), sp.Integer(18)
thetav = sp.pi / 2
Av = sp.pi - thetav / 2
BCv = sp.sqrt(Rv**2 + Rv**2)
V.confirmar("respuestas", "theta", thetav)
V.confirmar("respuestas", "A", Av)
V.confirmar("respuestas", "BC", BCv)
V.ok(sp.Rational(1, 2) * Rv**2 * sp.sin(thetav) == Sv and Av == sp.Rational(3, 4) * sp.pi and BCv == 6 * sp.sqrt(2),
     "variación: theta = pi/2 (único en (0, pi)), A = 3pi/4, BC = 6 sqrt(2)",
     en=[("respuestas", "18\\sin\\theta"),
         ("respuestas", "\\sin\\theta = 1 \\implies \\theta = \\dfrac{\\pi}{2}"),
         ("respuestas:variacion", "2(\\pi - A)"), ("respuestas", "\\sqrt{6^2 + 6^2}")])
V.ok(thetav / 2 == sp.pi / 4 and thetav / 2 < sp.pi / 2 and Av > sp.pi / 2,
     "variación SiSeObtuvo: tomar theta = 2A da A = pi/4 < pi/2, que contradice el enunciado (A obtuso; el correcto es 3pi/4)")

# Transferencia: R = 4, A = 3pi/4 -> BOC = pi/2, BDC = pi/4, BOD = COD = 3pi/4, S_OBDC = 8 sqrt(2)
Rt, At = sp.Integer(4), sp.Rational(3, 4) * sp.pi
thetat = 2 * (sp.pi - At)
Dt = thetat / 2
phit = (2 * sp.pi - thetat) / 2
Squad = 2 * sp.Rational(1, 2) * Rt**2 * sp.sin(phit)
V.confirmar("respuestas", "theta", thetat)
V.confirmar("respuestas", "D_ang", Dt)
V.confirmar("respuestas", "phi", phit)
V.confirmar("respuestas", "S_quad", Squad)
V.ok(thetat == sp.pi / 2 and Dt == sp.pi / 4 and phit == sp.Rational(3, 4) * sp.pi and Squad == 8 * sp.sqrt(2),
     "transferencia: BOC = pi/2, BDC = pi/4, BOD = COD = 3pi/4, S_OBDC = 8 sqrt(2)",
     en=[("respuestas", "2\\left(\\pi - \\dfrac{3}{4}\\pi\\right)"),
         ("respuestas", "\\angle\\mathrm{BDC} = \\dfrac{1}{2}\\angle\\mathrm{BOC}"),
         ("respuestas", "\\angle\\mathrm{BOD}"),
         ("respuestas", "S_{\\mathrm{OBDC}}")])
V.ok(sp.Rational(1, 2) * Rt**2 * sp.sin(thetat) == 8 and Squad != 8,
     "transferencia SiSeObtuvo: el área de BOC vale 8 (≠ 8√2 del cuadrilátero OBDC)",
     en=("respuestas", "\\frac{1}{2}\\cdot 4^2\\sin\\frac{\\pi}{2} = 8"))

# Transferencia: OBDC es no convexo (ángulo reflejo en O) y su área sale por la fórmula del lazo (shoelace)
Bq, Cq = (4 * sp.cos(sp.pi / 4), 4 * sp.sin(sp.pi / 4)), (4 * sp.cos(-sp.pi / 4), 4 * sp.sin(-sp.pi / 4))
Dq, Oq = (sp.Integer(-4), sp.Integer(0)), (sp.Integer(0), sp.Integer(0))   # A en (4, 0), arco menor BC; D en el punto medio del arco mayor
verts = [Oq, Bq, Dq, Cq]
shoelace = sp.Rational(1, 2) * abs(sum(verts[i][0] * verts[(i + 1) % 4][1] - verts[(i + 1) % 4][0] * verts[i][1] for i in range(4)))
ang_O = 2 * sp.Rational(3, 4) * sp.pi   # BOD + DOC = 2 * 3pi/4 = 3pi/2: ángulo interior (reflejo) de OBDC en O
BDC_area = sp.Rational(1, 2) * sp.sqrt(32) * (4 + 2 * sp.sqrt(2))   # base BC = 4 sqrt(2), altura R + 2 sqrt(2)
V.ok(sp.simplify(shoelace - 8 * sp.sqrt(2)) == 0 and sp.simplify(ang_O - sp.Rational(3, 2) * sp.pi) == 0 and ang_O > sp.pi,
     "transferencia: OBDC (O, B, D, C) es simple y no convexo: ángulo interior en O = 3pi/2 > pi, área por el lazo = 8 sqrt(2)")
V.ok(sp.simplify(BDC_area - (8 + 8 * sp.sqrt(2))) == 0
     and sp.simplify(sp.sqrt(32) - 4 * sp.sqrt(2)) == 0
     and sp.simplify(BDC_area - sp.Rational(1, 2) * Rt**2 * sp.sin(thetat) - Squad) == 0,
     "transferencia SiSeObtuvo: BC = 4 sqrt(2), altura 4 + 2 sqrt(2), área BDC = 8 + 8 sqrt(2) = 8 (BOC) + 8 sqrt(2) (OBDC)",
     en=("respuestas", "8 + 8\\sqrt{2}"))

# Citas a otros oficiales (clave oficial): B2008-2, B2006-2, B2014-2
import comun  # noqa: E402
rr = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
ac_ = sp.sqrt(5**2 + 4**2 - 2 * 5 * 4 * sp.cos(sp.pi / 3))
V.ok(sp.simplify(ac_ - sp.sqrt(21)) == 0 and sp.simplify(ac_ / (2 * sp.sin(sp.pi / 3)) - sp.sqrt(7)) == 0
     and sp.pi - sp.pi / 3 == 2 * sp.pi / 3
     and r"\sqrt{7}" in rr["B2008-2"]["respuesta_oficial"],
     "cita B2008-2: R = AC/(2 sin 60°) = sqrt(7) (clave) y el punto del arco menor ve la cuerda bajo pi - 60° = 120°")
V.ok(r"1 : 2" in rr["B2006-2"]["respuesta_oficial"] and r"5\sqrt{15}}{16}" in rr["B2006-2"]["respuesta_oficial"]
     and sp.simplify(sp.Rational(1, 2) * (sp.sin(2 * sp.acos(sp.Rational(1, 4))) + 2 * sp.sqrt(15) / 4) - 5 * sp.sqrt(15) / 16) == 0,
     "cita B2006-2: áreas (1/2) sin(ángulo central) con R = 1; área ABCD = 5 sqrt(15)/16 (clave)")
# B2014-2 (3): lente = segmento de C (ángulo central 60°, R = 1) + semicírculo de C_r (r = 1/2, BC es su diámetro)
seg = sp.Rational(1, 2) * (sp.pi / 3 - sp.sin(sp.pi / 3))
V.ok(sp.simplify(seg + sp.pi * sp.Rational(1, 4) / 2 - (7 * sp.pi / 24 - sp.sqrt(3) / 4)) == 0
     and r"\dfrac{7}{24}\pi - \dfrac{\sqrt{3}}{4}" in rr["B2014-2"]["respuesta_oficial"],
     "cita B2014-2: lente = (1/2)(pi/3 - sin(pi/3)) + pi/8 = 7pi/24 - sqrt(3)/4 (clave): sector y triángulo con vértice en el centro")

# 4. Práctica adicional (d combinada): R = 4 y ∠BAC = 7π/8, con ley de senos y reducción de grado
Rr = sp.Rational
cero = lambda e: abs(float(sp.N(e, 40))) < 1e-15   # noqa: E731  (igualdad exacta de radicales anidados, comprobada con 40 cifras)
# Gemela: conserva la propiedad del oficial (A obtuso y 2(π − A) notable)
V.ok(Ag > sp.pi / 2 and thetag == sp.pi / 3 and sp.sin(thetag) == sp.sqrt(3) / 2 and sp.pi - Ag == sp.pi / 6,
     "gemela conserva la propiedad del oficial: A = 5π/6 es obtuso y 2(π − A) = π/3, con seno notable √3/2")

Rc, Ac = sp.Integer(4), Rr(7, 8) * sp.pi
# Figura por coordenadas: O(0, 0), A en 270°, B en 247.5° y C en 292.5° (A en el arco menor BC)
ang_B, ang_C, ang_A = Rr(11, 8) * sp.pi, Rr(13, 8) * sp.pi, Rr(3, 2) * sp.pi
O_c = (sp.Integer(0), sp.Integer(0))
B_c, C_c, A_c = [(Rc * sp.cos(t_), Rc * sp.sin(t_)) for t_ in (ang_B, ang_C, ang_A)]
M_c = ((B_c[0] + C_c[0]) / 2, (B_c[1] + C_c[1]) / 2)
dist = lambda u, w_: sp.sqrt((u[0] - w_[0])**2 + (u[1] - w_[1])**2)   # noqa: E731


def angulo(P1, Q1, P2):
    """Ángulo en Q1 entre los rayos Q1P1 y Q1P2 (exacto, con acos)."""
    u = (P1[0] - Q1[0], P1[1] - Q1[1])
    v = (P2[0] - Q1[0], P2[1] - Q1[1])
    return sp.acos(sp.simplify((u[0] * v[0] + u[1] * v[1]) / (sp.sqrt(u[0]**2 + u[1]**2) * sp.sqrt(v[0]**2 + v[1]**2))))


V.ok(all(cero(dist(O_c, P_) - 4) for P_ in (A_c, B_c, C_c)) and cero(angulo(B_c, A_c, C_c) - Ac) and Ac > sp.pi / 2,
     "combinada: figura por coordenadas: A, B, C a distancia 4 de O y ∠BAC = 7π/8 (obtuso, A en el arco menor BC)")
BC_c = 4 * sp.sqrt(2 - sp.sqrt(2))
V.ok(cero(2 * Rc * sp.sin(Ac) - dist(B_c, C_c)) and 2 * Rc * sp.sin(Ac) == 8 * sp.sin(Rr(7, 8) * sp.pi),
     "combinada: BC = 2R sin A = 8 sin(7π/8) coincide con la distancia BC de la figura",
     en=("respuestas:combinada", r"\mathrm{BC} = 2R\sin A = 8\sin\dfrac{7}{8}\pi"))
V.ok(cero(sp.sin(Rr(7, 8) * sp.pi) - sp.sin(sp.pi / 8)) and sp.pi - Rr(7, 8) * sp.pi == sp.pi / 8,
     "combinada: sin(7π/8) = sin(π − π/8) = sin(π/8)",
     en=("respuestas:combinada", r"\sin\dfrac{7}{8}\pi = \sin\left(\pi - \dfrac{\pi}{8}\right) = \sin\dfrac{\pi}{8}"))
V.ok(cero(sp.sin(sp.pi / 8)**2 - (1 - sp.cos(sp.pi / 4)) / 2) and (1 - sp.sqrt(2) / 2) / 2 == (2 - sp.sqrt(2)) / 4
     and cero(sp.sin(sp.pi / 8)**2 - (2 - sp.sqrt(2)) / 4),
     "combinada: sin²(π/8) = (1 − cos(π/4))/2 = (1 − √2/2)/2 = (2 − √2)/4",
     en=("respuestas:combinada", r"\sin^2\dfrac{\pi}{8} = \dfrac{1 - \cos\frac{\pi}{4}}{2}"))
V.ok(cero(sp.sin(sp.pi / 8) - sp.sqrt(2 - sp.sqrt(2)) / 2) and sp.sin(sp.pi / 8) > 0 and 0 < sp.pi / 8 < sp.pi / 2,
     "combinada: sin(π/8) = √(2 − √2)/2 (positivo, pues π/8 ∈ (0, π/2))",
     en=("respuestas:combinada", r"\sin\dfrac{\pi}{8} = \dfrac{\sqrt{2 - \sqrt{2}}}{2}"))
V.ok(8 * sp.sqrt(2 - sp.sqrt(2)) / 2 == BC_c and cero(BC_c - dist(B_c, C_c)) and cero(BC_c - 2 * Rc * sp.sin(sp.pi / 8)),
     "combinada (1): BC = 8·√(2 − √2)/2 = 4√(2 − √2) ≈ 3.06, igual a la distancia BC de la figura",
     en=("respuestas:combinada", r"\mathrm{BC} = 8 \cdot \dfrac{\sqrt{2 - \sqrt{2}}}{2} = 4\sqrt{2 - \sqrt{2}}"))
V.ok(cero(angulo(B_c, O_c, C_c) - sp.pi / 4) and 2 * (sp.pi - Ac) == sp.pi / 4 and 2 * Rr(1, 8) * sp.pi == sp.pi / 4,
     "combinada (2): ∠BOC = 2(π − 7π/8) = π/4 (por coordenadas)",
     en=("respuestas:combinada", r"\angle\mathrm{BOC} = 2(\pi - A) = 2 \cdot \dfrac{\pi}{8}"))
V.ok(cero(angulo(B_c, O_c, M_c) - sp.pi / 8) and cero(angulo(M_c, O_c, C_c) - sp.pi / 8) and cero((B_c[0] - C_c[0]) * M_c[0] + (B_c[1] - C_c[1]) * M_c[1]),
     "combinada (2): con M punto medio de BC, OM ⟂ BC y ∠BOM = π/8 (por coordenadas)",
     en=("respuestas:combinada", r"\angle\mathrm{BOM} = \dfrac{1}{2}\angle\mathrm{BOC}"))
d_c = 2 * sp.sqrt(2 + sp.sqrt(2))
V.ok(cero(dist(O_c, M_c) - 4 * sp.cos(sp.pi / 8)) and cero(4 * sp.cos(sp.pi / 8) - Rc * abs(sp.cos(Ac))) and sp.cos(Ac) < 0
     and cero(dist(O_c, M_c) - d_c),
     "combinada (2): d = OM = 4 cos(π/8) = R|cos(7π/8)|, con cos(7π/8) < 0 (O y A en lados opuestos de BC); igual a la distancia de la figura",
     en=("respuestas:combinada", r"d = \mathrm{OM} = \mathrm{OB}\cos"))
V.ok(cero(sp.cos(sp.pi / 8)**2 - (1 + sp.cos(sp.pi / 4)) / 2) and (1 + sp.sqrt(2) / 2) / 2 == (2 + sp.sqrt(2)) / 4,
     "combinada (2): cos²(π/8) = (1 + cos(π/4))/2 = (2 + √2)/4",
     en=("respuestas:combinada", r"\cos^2\dfrac{\pi}{8} = \dfrac{1 + \cos\frac{\pi}{4}}{2}"))
V.ok(4 * sp.sqrt(2 + sp.sqrt(2)) / 2 == d_c and cero(d_c - 4 * sp.cos(sp.pi / 8)) and sp.cos(sp.pi / 8) > 0,
     "combinada (2): d = 4·√(2 + √2)/2 = 2√(2 + √2) ≈ 3.70 (cos(π/8) > 0)",
     en=("respuestas:combinada", r"d = 4 \cdot \dfrac{\sqrt{2 + \sqrt{2}}}{2} = 2\sqrt{2 + \sqrt{2}}"))
area_c = sp.Rational(1, 2) * Rc**2 * sp.sin(sp.pi / 4)
V.ok(cero(sp.Rational(1, 2) * BC_c * d_c - 4 * sp.sqrt((2 - sp.sqrt(2)) * (2 + sp.sqrt(2)))) and sp.expand((2 - sp.sqrt(2)) * (2 + sp.sqrt(2))) == 2
     and cero(sp.Rational(1, 2) * BC_c * d_c - 4 * sp.sqrt(2)),
     "combinada (2): (1/2)·BC·d = 4√((2 − √2)(2 + √2)) = 4√2, con (2 − √2)(2 + √2) = 2",
     en=("respuestas:combinada", r"\dfrac{1}{2}\,\mathrm{BC}\cdot d"))
V.ok(area_c == 4 * sp.sqrt(2) and 8 * sp.sqrt(2) / 2 == 4 * sp.sqrt(2) and cero(area_c - sp.Rational(1, 2) * dist(B_c, O_c) * dist(O_c, C_c) * sp.sin(angulo(B_c, O_c, C_c))),
     "combinada (2): (1/2)R² sin(π/4) = 8·√2/2 = 4√2, igual a la base por altura sobre 2",
     en=("respuestas:combinada", r"\dfrac{1}{2}R^2\sin\dfrac{\pi}{4} = 8"))
err_c = 4 * sp.sqrt(2 + sp.sqrt(2))
V.ok(sp.sin(sp.pi / 8) < Rr(1, 2) and BC_c < 4 < err_c and round(float(err_c), 2) == 7.39 and sp.pi / 4 < sp.pi / 3
     and cero(err_c - 2 * Rc * sp.sin(Rr(3, 8) * sp.pi)) and cero(sp.sin(Rr(3, 8) * sp.pi)**2 - (1 + sp.cos(sp.pi / 4)) / 2),
     "combinada, «Si se obtuvo 4√(2 + √2)»: cambiar el signo da 2R sin(3π/8) ≈ 7.39 > 4 = R, pero con ∠BOC = π/4 < π/3 la cuerda es menor que R (BC ≈ 3.06)")
V.ok(all(not cero(v_ - w0) for v_ in (BC_c, d_c) for w0 in (Rr(9, 4), 4 * sp.sqrt(3))),
     "combinada: ninguna de sus respuestas (BC ≈ 3.06, d ≈ 3.70) coincide con la del oficial (9/4) ni con la de la gemela (4√3)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm_clave(tk) for tk in r["clave"].split("|")) for i, r in rr.items()}
_nuevas = {
    "combinada (1) y (2)": {r"4\sqrt{2-\sqrt{2}}", r"2\sqrt{2+\sqrt{2}}"},
    "combinada (1)": {r"4\sqrt{2-\sqrt{2}}"},
    "combinada (2)": {r"2\sqrt{2+\sqrt{2}}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
