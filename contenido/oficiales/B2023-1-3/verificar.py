"""Verificación de MEXT 2023 · Sección 1 · Pregunta 3 (B2023-1-3)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

# 1. Solución del oficial
AB = sp.Integer(1)
CD = AB
alpha = sp.pi / 6
theta = sp.Rational(5, 12) * sp.pi
AD = CD / sp.tan(alpha)
BC = AD
beta = theta - alpha
ang_PDC = sp.pi / 2 - beta
PC = CD * sp.tan(ang_PDC)
PD = sp.sqrt(PC**2 + CD**2)

V.exento("solucion", "Por el orden consecutivo antihorario", "propiedades geométricas del rectángulo")
V.igual(AD, sp.sqrt(3), "AD = 1/tan(pi/6) = sqrt(3)", en=("solucion", "\\dfrac{\\mathrm{CD}}{\\tan\\angle\\mathrm{DAC}}"))
V.confirmar("solucion", "AD", AD)
V.ok(sp.simplify(theta - (alpha + beta)) == 0, "teorema del ángulo exterior en AQD: 5pi/12 = pi/6 + QDA",
     en=[("solucion", "\\angle\\mathrm{AQP} = \\angle\\mathrm{QAD} + \\angle\\mathrm{QDA}"),
         ("solucion", "\\angle\\mathrm{AQP} - \\angle\\mathrm{QAD} = \\dfrac{5}{12}\\pi")])
V.confirmar("solucion", "beta", beta)
V.ok(ang_PDC == sp.pi / 4, "PDC = pi/2 - pi/4 = pi/4",
     en=("solucion", "\\angle\\mathrm{ADP} = \\dfrac{\\pi}{4}"))
V.confirmar("solucion", "PC", PC)
V.ok(PC == 1 and PC < BC, "PC = 1 < sqrt(3) = BC confirma que P está entre B y C",
     en=[("solucion", "En $\\triangle\\mathrm{PCD}$"), ("solucion", "se confirma que $\\mathrm{P}$ cae entre")])
V.igual(PD, sp.sqrt(2), "PD = sqrt(1 + 1) = sqrt(2)", en=("solucion", "\\sqrt{\\mathrm{PC}^2 + \\mathrm{CD}^2}"))
V.confirmar("solucion", "PD", PD)
V.clave([AD, PD])
V.ok(float(V.fila["puntos"]) == 4 + 4, "nota de la respuesta: 4 pts × 2 casillas = 8 pts")

# Posición: D y P quedan en lados opuestos de la diagonal AC y Q cae entre D y P
pp_ = sp.Symbol("pp_", positive=True)
fAC = lambda x, y: x / sp.sqrt(3) + y - 1          # recta AC: x/sqrt(3) + y = 1
t_Q = sp.Symbol("t_Q", real=True)
Pp = (pp_, sp.Integer(0))
Dp = (sp.sqrt(3), sp.Integer(1))
t_sol = sp.solve(fAC(Dp[0] + t_Q * (Pp[0] - Dp[0]), Dp[1] + t_Q * (Pp[1] - Dp[1])), t_Q)[0]
V.ok(fAC(*Dp) > 0 and fAC(Pp[0].subs(pp_, sp.Rational(1, 2)), 0) < 0 and fAC(sp.sqrt(3) - 1, 0) < 0
     and fAC(sp.sqrt(3), 0) == 0 and sp.simplify(t_sol.subs(pp_, sp.sqrt(3) - 1) - (3 - sp.sqrt(3)) / 2) == 0
     and 0 < (3 - sp.sqrt(3)) / 2 < 1,
     "D está del lado positivo de AC y P (entre B y C, distinto de C) del negativo; el parámetro de Q en DP está en (0, 1)",
     en=("solucion", "quedan en lados opuestos de la diagonal"))

# Figura: A(0, 1), B(0, 0), C(sqrt(3), 0), D(sqrt(3), 1), P(sqrt(3)-1, 0), Q
Ax, Ay = sp.Integer(0), sp.Integer(1)
Bx, By = sp.Integer(0), sp.Integer(0)
Cx, Cy = sp.sqrt(3), sp.Integer(0)
Dx, Dy = sp.sqrt(3), sp.Integer(1)
Px, Py = sp.sqrt(3) - 1, sp.Integer(0)
Qx = 3 * (sp.sqrt(3) - 1) / 2
Qy = (sp.sqrt(3) - 1) / 2
V.ok(Bx < Px < Cx, "figura: P cae estrictamente entre B y C")
# Q está sobre AC: y = 1 - x/sqrt(3), y sobre DP: y - 0 = 1*(x - (sqrt(3)-1))
V.ok(sp.simplify(Qy - (1 - Qx / sp.sqrt(3))) == 0 and sp.simplify(Qy - (Qx - (sp.sqrt(3) - 1))) == 0,
     "figura: Q es la intersección exacta de AC y DP")
# Ángulo AQP = 5pi/12 via producto escalar QA · QP
vQA = (Ax - Qx, Ay - Qy)
vQP = (Px - Qx, Py - Qy)
cos_AQP = sp.simplify((vQA[0] * vQP[0] + vQA[1] * vQP[1])
                      / sp.sqrt((vQA[0]**2 + vQA[1]**2) * (vQP[0]**2 + vQP[1]**2)))
V.ok(sp.simplify(cos_AQP - sp.cos(sp.Rational(5, 12) * sp.pi)) == 0,
     "figura: el ángulo AQP mide exactamente 5pi/12")

# 2. Discusión y Trampa
h_s, al_s, th_s = V.simbolos("h alpha theta", positive=True)
V.ok(sp.simplify(sp.tan(sp.pi / 2 - th_s + al_s) - sp.cot(th_s - al_s)) == 0,
     "generalización: tan(pi/2 - theta + alpha) = cot(theta - alpha)",
     en=[("solucion", "\\mathrm{AD} = h\\cot\\alpha"),
         ("solucion", "\\mathrm{PC} = h\\cot(\\theta - \\alpha)"),
         ("solucion", "\\mathrm{PD} = \\dfrac{h}{\\sin(\\theta - \\alpha)}")])
V.ok(sp.simplify(AD - 1 / sp.tan(sp.pi / 6)) == 0 and sp.simplify(PD - 1 / sp.cos(sp.pi / 4)) == 0,
     "método directo: AD = 1/tan(pi/6), PD = 1/cos(pi/4)",
     en=[("solucion", "sin pasar por $\\angle\\mathrm{AQD}$"),
         ("solucion", "\\angle\\mathrm{QDA} = \\dfrac{5}{12}\\pi - \\dfrac{\\pi}{6}"),
         ("solucion", "\\triangle\\mathrm{PCD}$ rectángulo isósceles")])
# Método general: coordenadas e inclinaciones, B(0, 0), C(sqrt(3), 0), D(sqrt(3), 1), A(0, 1), P(p, 0)
V.confirmar("solucion", "varphi", theta - alpha)
V.confirmar("solucion", "p", sp.sqrt(3) - 1)
V.ok(sp.simplify(sp.atan(-1 / sp.sqrt(3)) + sp.pi / 6) == 0 and sp.simplify(-1 / sp.sqrt(3) - (0 - 1) / (sp.sqrt(3) - 0)) == 0
     and sp.simplify((Dp[1] - Pp[1]) / (Dp[0] - Pp[0]) - 1 / (sp.sqrt(3) - pp_)) == 0   # D(sqrt(3), 1), P(p, 0): pendiente de DP
     and all(1 / (sp.sqrt(3) - pv) > 0 for pv in (sp.Rational(1, 10), sp.Rational(3, 2), sp.sqrt(3) - sp.Rational(1, 100))),
     "método general: AC por A(0, 1) y C(sqrt(3), 0) tiene pendiente −1/sqrt(3) (inclinación −pi/6); DP, pendiente 1/(sqrt(3) − p) > 0",
     en=("solucion", r"tiene pendiente $-\dfrac{1}{\sqrt{3}}$"))
# el ángulo AQP, entre los rayos QA (dirección de C a A) y QP (dirección de D a P), vale phi + pi/6 con phi = atan(1/(sqrt(3) - p))
def _angulo_AQP(pv):
    uA = (0 - sp.sqrt(3), 1 - 0)                      # QA: de C a A
    uP = (pv - sp.sqrt(3), 0 - 1)                     # QP: de D a P
    c_ = (uA[0] * uP[0] + uA[1] * uP[1]) / (sp.sqrt(uA[0]**2 + uA[1]**2) * sp.sqrt(uP[0]**2 + uP[1]**2))
    return sp.acos(sp.simplify(c_))
V.ok(all(abs(float(_angulo_AQP(pv)) - float(sp.atan(1 / (sp.sqrt(3) - pv)) + sp.pi / 6)) < 1e-12
         for pv in (sp.Rational(3, 10), sp.Rational(9, 10), sp.Rational(12, 10), sp.sqrt(3) - 1))
     and sp.simplify(sp.atan(1) + sp.pi / 6 - theta) == 0,
     "método general: ∠AQP = phi + pi/6 para todo p en (0, sqrt(3)); con phi = pi/4 resulta 5pi/12",
     en=("solucion", r"\varphi + \dfrac{\pi}{6} = \dfrac{5}{12}\pi"))
V.ok(sp.simplify(sp.tan(sp.pi / 4) - 1) == 0 and sp.solve(sp.Eq(1 / (sp.sqrt(3) - pp_), 1), pp_) == [sp.sqrt(3) - 1]
     and 0 < sp.sqrt(3) - 1 < sp.sqrt(3),
     "método general: 1/(sqrt(3) − p) = tan(pi/4) = 1 equivale a p = sqrt(3) − 1, dentro de (0, sqrt(3))",
     en=("solucion", r"\dfrac{1}{\sqrt{3} - p} = \tan\dfrac{\pi}{4} = 1"))
V.ok(sp.simplify(sp.sqrt((sp.sqrt(3) - (sp.sqrt(3) - 1))**2 + 1**2) - sp.sqrt(2)) == 0,
     "método general: PD = sqrt((sqrt(3) − p)² + 1) = sqrt(2)",
     en=("solucion", r"\mathrm{PD} = \sqrt{(\sqrt{3} - p)^2 + 1^2}"))
V.ok(sp.pi / 2 - beta == sp.pi / 4 and PC == CD and sp.simplify(CD / sp.cos(sp.pi / 4) - sp.sqrt(2)) == 0,
     "método directo: con PDC = pi/2 − pi/4 = pi/4 el triángulo PCD es isósceles (PC = CD = 1) y PD = CD/cos(pi/4) = sqrt(2)")
# Trampa: tomar AQP = 5pi/12 como el interior AQD da QDA = pi − pi/6 − 5pi/12 y PDC = pi/2 − QDA
QDA_err = sp.pi - alpha - theta
V.ok(QDA_err == sp.Rational(5, 12) * sp.pi and sp.pi / 2 - QDA_err == sp.pi / 12,
     "Trampa: confundir AQP con AQD da QDA = pi − pi/6 − 5pi/12 = 5pi/12 y PDC = pi/2 − 5pi/12 = pi/12")

# Reglas 2 y 3: ángulo exterior en un vértice (lado y prolongación del otro) = suma de los dos interiores no adyacentes.
# Se comprueba por coordenadas en el triángulo AQD de la figura: A(0, 1), D(sqrt(3), 1), Q(3(sqrt(3) - 1)/2, (sqrt(3) - 1)/2).
def _ang(P, Q_, R_):
    """Ángulo en Q_ entre los rayos Q_P y Q_R, exacto."""
    u, v = (P[0] - Q_[0], P[1] - Q_[1]), (R_[0] - Q_[0], R_[1] - Q_[1])
    return sp.acos(sp.simplify((u[0] * v[0] + u[1] * v[1]) / (sp.sqrt(u[0]**2 + u[1]**2) * sp.sqrt(v[0]**2 + v[1]**2))))
A_, D_, Q_ = (sp.Integer(0), sp.Integer(1)), (sp.sqrt(3), sp.Integer(1)), (3 * (sp.sqrt(3) - 1) / 2, (sp.sqrt(3) - 1) / 2)
P_ = (sp.sqrt(3) - 1, sp.Integer(0))
ext_Q = _ang(A_, Q_, P_)                 # exterior en Q: lado QA y prolongación de DQ más allá de Q (rayo QP)
int_Q = _ang(A_, Q_, D_)                 # interior adyacente en Q
int_A, int_D = _ang(Q_, A_, D_), _ang(A_, D_, Q_)
_c = lambda x, y: abs(float(sp.N(x - y, 30))) < 1e-12      # igualdad de ángulos (acos no se simplifica en forma exacta)
V.ok(_c(ext_Q, sp.Rational(5, 12) * sp.pi) and _c(int_Q + ext_Q, sp.pi) and _c(int_Q, sp.Rational(7, 12) * sp.pi)
     and _c(int_A, sp.pi / 6) and _c(int_D, sp.pi / 4) and _c(ext_Q, int_A + int_D) and _c(int_A + int_Q + int_D, sp.pi),
     "Regla 2: en AQD, el exterior en Q (5pi/12) es la suma de los interiores no adyacentes (pi/6 en A y pi/4 en D) y el interior adyacente (7pi/12) es su suplementario")
# Regla 3: la diferencia vale solo con un interior NO adyacente. Contraejemplo: restar el interior adyacente (7pi/12)
# del exterior (5pi/12) no da un ángulo del triángulo, y restar el exterior de pi da el adyacente, no el tercer ángulo.
V.ok(_c(ext_Q - int_A, int_D) and float(ext_Q - int_Q) < 0 and not _c(sp.pi - ext_Q, int_D),
     "Regla 3: exterior − interior no adyacente (5pi/12 − pi/6) = el otro no adyacente (pi/4); con el interior adyacente la resta (−pi/6) no es un ángulo")

# Trampa: la lectura errónea no se delata con PC < BC; la Comprobación (cifras)
PC_err = sp.tan(sp.pi / 12)
PD_err = 1 / sp.cos(sp.pi / 12)
notables = (sp.pi / 6, sp.pi / 4, sp.pi / 3)                 # ángulos con razones trigonométricas conocidas
V.ok(sp.simplify(PC_err - (2 - sp.sqrt(3))) == 0 and PC_err < sp.sqrt(3) and PC_err > 0
     and sp.simplify(PD_err - (sp.sqrt(6) - sp.sqrt(2))) == 0
     and sp.pi / 12 not in notables and sp.Rational(5, 12) * sp.pi - sp.pi / 6 in notables
     and sp.pi - sp.Rational(5, 12) * sp.pi == sp.Rational(7, 12) * sp.pi,
     "Trampa: la lectura errónea da PC = tan(pi/12) = 2 − sqrt(3) < sqrt(3) (no se detecta con PC < BC), el ángulo no notable pi/12 y PD = sqrt(6) − sqrt(2); la lectura correcta da la diferencia notable pi/4")
# la Comprobación de la Trampa solo trata el error declarado (leer ∠AQP como ∠AQD); la tangente invertida se trata en la gemela

# Remisiones del Método general y de «La matemática detrás» (enunciado y clave de datos/problemas.csv)
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("11}{12}" in rc["B2023-1-2"]["enunciado"] and "circumscribed" in rc["B2023-1-2"]["enunciado"]
     and sp.simplify(2 * (sp.pi - sp.Rational(11, 12) * sp.pi) - sp.pi / 6) == 0,
     "cita B2023-1-2: el ángulo inscrito 11pi/12 (múltiplo de pi/12) se traduce en un ángulo central notable 2(pi − 11pi/12)")
V.ok(sp.simplify(sp.tan(sp.pi / 12) - (2 - sp.sqrt(3))) == 0 and r"(2 - \sqrt{3})x" in rc["B2020-1-5"]["enunciado"]
     and "tan15" in rc["B2020-1-5"]["metodo"].replace(" ", ""),
     "cita B2020-1-5: rectas con pendiente tan(pi/12) = 2 − sqrt(3) y su opuesta, a ±pi/12 del eje; ángulo entre rectas por inclinaciones")
V.ok("alpha" in rc["B2025-1-4"]["metodo"] or "α" in rc["B2025-1-4"]["metodo"],
     "cita B2025-1-4: la suma de ángulos del triángulo isósceles precede a la trigonometría (método del análisis)")

# 3. Prácticas y respuestas
# Gemela: AD = 6, DAC = pi/6, AQP = 5pi/12 -> AB = 2 sqrt(3), PD = 2 sqrt(6)
ADg = sp.Integer(6)
alphag = sp.pi / 6
thetag = sp.Rational(5, 12) * sp.pi
ABg = ADg * sp.tan(alphag)
betag = thetag - alphag
PCg = ABg * sp.tan(sp.pi / 2 - betag)
PDg = sp.sqrt(ABg**2 + PCg**2)
V.confirmar("respuestas", "AB", ABg)
V.confirmar("respuestas", "beta", betag)
V.confirmar("respuestas", "PC", PCg)
V.confirmar("respuestas", "PD", PDg)
V.ok(ABg == 2 * sp.sqrt(3) and PDg == 2 * sp.sqrt(6) and PCg == 2 * sp.sqrt(3) and PCg < ADg,
     "gemela: AB = CD = 6 tan(pi/6) = 2 sqrt(3), PC = 2 sqrt(3) < 6 = BC y PD = 2 sqrt(6)",
     en=[("respuestas:gemela", "En $\\triangle\\mathrm{ACD}$"), ("respuestas", "\\angle\\mathrm{AQP} - \\angle\\mathrm{QAD} = \\dfrac{5}{12}\\pi"),
         ("respuestas", "\\angle\\mathrm{PDC} = \\dfrac{\\pi}{2} - \\dfrac{\\pi}{4}"), ("respuestas", "\\mathrm{PC} = \\mathrm{CD}\\tan\\dfrac{\\pi}{4}"),
         ("respuestas", "\\sqrt{(2\\sqrt{3})^2 + (2\\sqrt{3})^2}")])
# La gemela conserva los ángulos del oficial porque no hay otra elección útil. Con ∠DAC = α notable y θ = ∠AQP múltiplo
# de π/12, P cae estrictamente entre B y C si 2α < θ < π/2 + α, y θ − α debe ser notable para que el problema se resuelva
# sin fórmulas de adición. Se enumeran todas las opciones.
opciones = [(al_, k_ * sp.pi / 12) for al_ in notables for k_ in range(1, 12)
            if 2 * al_ < k_ * sp.pi / 12 < sp.pi / 2 + al_ and k_ * sp.pi / 12 - al_ in notables]
V.ok(opciones == [(sp.pi / 6, sp.Rational(5, 12) * sp.pi), (sp.pi / 6, sp.pi / 2), (sp.pi / 4, sp.Rational(7, 12) * sp.pi)],
     "ángulos notables posibles: solo (pi/6, 5pi/12) —el oficial—, (pi/6, pi/2) y (pi/4, 7pi/12)")
# (pi/6, pi/2): ∠AQP = ∠AQD = pi/2 y la lectura errónea de la Trampa daría el mismo resultado, de modo que no la delata;
# (pi/4, 7pi/12): el rectángulo es un cuadrado (AD = AB) y la tangente invertida tampoco se delata.
V.ok(sp.pi / 2 == sp.pi - sp.pi / 2 and sp.cot(sp.pi / 4) == 1 and sp.cot(sp.pi / 6) != 1,
     "los otros dos esquemas no sirven: con theta = pi/2, AQD = AQP; con alpha = pi/4, AD = AB (cuadrado)")
# Por tanto toda gemela es semejante al oficial. Se distingue por el esquema (el dato es AD y la incógnita AB: la tangente se
# usa al revés) y por sus números: el factor de escala es 2 sqrt(3) y ninguna respuesta repite las del oficial.
V.ok(sp.simplify(ABg / AB) == 2 * sp.sqrt(3) and sp.simplify(PDg / PD) == 2 * sp.sqrt(3) and sp.simplify(ADg / AD) == 2 * sp.sqrt(3)
     and ABg not in (AD, PD) and PDg not in (AD, PD) and ADg != AB,
     "gemela: misma figura a escala 2 sqrt(3) (AD = 6, AB = 2 sqrt(3), PD = 2 sqrt(6)); el dato y la incógnita cambian y ninguna respuesta repite las del oficial (sqrt(3), sqrt(2))")
# SiSeObtuvo: invertir la tangente da CD = AD / tan(pi/6) = 6 sqrt(3) > 6 = BC (P fuera del segmento)
CD_inv = ADg / sp.tan(alphag)
V.ok(sp.simplify(CD_inv - 6 * sp.sqrt(3)) == 0 and CD_inv * sp.tan(sp.pi / 4) == 6 * sp.sqrt(3) > ADg,
     "gemela SiSeObtuvo: con la tangente invertida CD = 6 sqrt(3) y PC = 6 sqrt(3) > 6 = BC (P fuera del segmento)",
     en=("respuestas", "$\\mathrm{AB} = 6\\sqrt{3}$"))

# Variación: AB = 2, BC = 2 sqrt(3), PD = 4 sqrt(3)/3 -> angle AQP = pi/2, AQ:QC = 3:1
ABv, BCv, PDv = sp.Integer(2), 2 * sp.sqrt(3), sp.Rational(4, 3) * sp.sqrt(3)
alphav = sp.atan(ABv / BCv)
gammav = sp.acos(ABv / PDv)
PCv = ABv * sp.tan(gammav)
betav = sp.pi / 2 - gammav
thetav = alphav + betav
V.confirmar("respuestas", "alpha", alphav)
V.confirmar("respuestas", "gamma", gammav)
V.confirmar("respuestas", "PC", PCv)
V.confirmar("respuestas", "beta", betav)
V.confirmar("respuestas", "theta", thetav)
V.ok(alphav == sp.pi / 6 and gammav == sp.pi / 6 and betav == sp.pi / 3 and thetav == sp.pi / 2,
     "variación: DAC = pi/6, PDC = pi/6, QDA = pi/3, AQP = pi/2",
     en=[("respuestas", "\\tan\\angle\\mathrm{DAC}"), ("respuestas", "\\cos\\angle\\mathrm{PDC}"),
         ("respuestas", "\\angle\\mathrm{QDA} = \\dfrac{\\pi}{2} - \\angle\\mathrm{PDC}"),
         ("respuestas", "\\angle\\mathrm{AQP} = \\angle\\mathrm{QAD}")])
V.ok(PCv < BCv and sp.simplify(BCv / PCv) == 3,
     "variación: PC = 2 sqrt(3)/3 < 2 sqrt(3) = BC y AQ : QC = 3 : 1",
     en=[("respuestas", "confirma que $\\mathrm{P}$ cae"), ("respuestas", "\\dfrac{\\mathrm{AQ}}{\\mathrm{QC}}")])
ADv, BPv = BCv, BCv - PCv
V.ok(sp.simplify(ADv / BPv) == sp.Rational(3, 2) and sp.simplify(ADv / PCv) == 3,
     "variación SiSeObtuvo: tomar AD : BP en lugar de AD : PC da 3 : 2 (≠ 3 : 1), el valor impreso",
     en=("respuestas", "$\\mathrm{AQ} : \\mathrm{QC} = 3 : 2$"))

# Transferencia: trapecio rectángulo AB = 2 sqrt(3), angle ADC = 2pi/3, DAC = pi/6, AQP = 2pi/3 -> AD = 4, PD = 2 sqrt(3)
ABt = 2 * sp.sqrt(3)
ang_ADC_t = sp.Rational(2, 3) * sp.pi
alphat = sp.pi / 6
thetat = sp.Rational(2, 3) * sp.pi
betat = thetat - alphat
PDt = ABt
PCt = PDt * sp.tan(ang_ADC_t - betat)
BCt = ABt / sp.tan(alphat)
ADt = BCt - PCt
V.confirmar("respuestas", "beta", betat)
V.confirmar("respuestas", "PD", PDt)
V.confirmar("respuestas", "PC", PCt)
V.confirmar("respuestas", "BC", BCt)
V.confirmar("respuestas", "AD", ADt)
V.ok(betat == sp.pi / 2 and PDt == 2 * sp.sqrt(3) and PCt == 2 and BCt == 6 and ADt == 4 and PCt < BCt,
     "transferencia: QDA = pi/2, PD = 2 sqrt(3), PC = 2 < 6 = BC, AD = 4",
     en=[("respuestas", "En $\\triangle\\mathrm{AQD}$: $\\angle\\mathrm{QDA} = \\angle\\mathrm{AQP} - \\angle\\mathrm{QAD} = \\dfrac{2}{3}\\pi"),
         ("respuestas", "Como $\\mathrm{DP} \\perp \\mathrm{AD}$"),
         ("respuestas", "\\angle\\mathrm{PDC} = \\dfrac{2}{3}\\pi"),
         ("respuestas", "Como $\\mathrm{AD} \\parallel \\mathrm{BC}$"),
         ("respuestas", "\\mathrm{AD} = \\mathrm{BP}")])

# 4. Prácticas adicionales (d combinada, e inversa)
Rr = sp.Rational
# Gemela: conserva la propiedad del oficial (los ángulos pi/6 y 5pi/12 y el triángulo PDC isósceles rectángulo)
V.ok(alphag == alpha and thetag == theta and betag == sp.pi / 4 and PCg == ABg and sp.pi / 2 - betag == sp.pi / 4,
     "gemela conserva la propiedad del oficial: mismos ángulos pi/6 y 5pi/12 y PDC = pi/4, con PC = CD (triángulo PCD isósceles rectángulo)")

# Combinada: rectángulo AB = 2, AD = 3, BP = 1 → tan APD = 3
A_c, B_c, C_c, D_c, P_c = (0, 2), (0, 0), (3, 0), (3, 2), (1, 0)
A_c, B_c, C_c, D_c, P_c = [tuple(sp.Integer(t_) for t_ in q_) for q_ in (A_c, B_c, C_c, D_c, P_c)]
dist = lambda u, w_: sp.sqrt((u[0] - w_[0])**2 + (u[1] - w_[1])**2)   # noqa: E731
V.ok(dist(A_c, B_c) == 2 and dist(A_c, D_c) == 3 and dist(B_c, P_c) == 1 and dist(P_c, C_c) == 2 and dist(C_c, D_c) == 2
     and dist(B_c, C_c) == dist(A_c, D_c) == 3 and dist(P_c, B_c) + dist(P_c, C_c) == dist(B_c, C_c),
     "combinada: rectángulo A(0, 2), B(0, 0), C(3, 0), D(3, 2); CD = AB = 2, BC = AD = 3, BP = 1 y PC = 3 − 1 = 2",
     en=("respuestas:combinada", r"\mathrm{PC} = \mathrm{BC} - \mathrm{BP} = 3 - 1 = 2"))
al_c, be_c, ap_c = _ang(A_c, P_c, B_c), _ang(D_c, P_c, C_c), _ang(A_c, P_c, D_c)
V.ok(_c(al_c + ap_c + be_c, sp.pi) and sp.simplify(sp.tan(al_c) - 2) == 0 and sp.simplify(sp.tan(be_c) - 1) == 0,
     "combinada: α + ∠APD + β = π (ángulo llano en P) con tan α = 2 y tan β = 1 (por coordenadas)",
     en=("respuestas:combinada", r"\angle\mathrm{APD} = \pi - \alpha - \beta"))
V.ok(Rr(2, 1) == Rr(dist(A_c, B_c), dist(B_c, P_c)) and sp.simplify(sp.tan(al_c) - Rr(2, 1)) == 0,
     "combinada: tan α = AB/BP = 2/1 = 2 (triángulo ABP recto en B)",
     en=("respuestas:combinada", r"\tan\alpha = \dfrac{\mathrm{AB}}{\mathrm{BP}} = \dfrac{2}{1} = 2"))
V.ok(Rr(2, 2) == Rr(dist(C_c, D_c), dist(P_c, C_c)) == 1 and sp.simplify(sp.tan(be_c) - 1) == 0,
     "combinada: tan β = CD/PC = 2/2 = 1 (triángulo DCP recto en C)",
     en=("respuestas:combinada", r"\tan\beta = \dfrac{\mathrm{CD}}{\mathrm{PC}} = \dfrac{2}{2} = 1"))
V.ok(Rr(2 + 1, 1 - 2 * 1) == -3 and sp.simplify(sp.tan(al_c + be_c) + 3) == 0 and 1 - 2 * 1 != 0
     and sp.simplify(sp.tan(al_c + be_c) - (sp.tan(al_c) + sp.tan(be_c)) / (1 - sp.tan(al_c) * sp.tan(be_c))) == 0,
     "combinada: tan(α + β) = (2 + 1)/(1 − 2·1) = −3 (la suma es obtusa: α + β > π/2)",
     en=("respuestas:combinada", r"\dfrac{2 + 1}{1 - 2 \cdot 1} = -3"))
V.ok(sp.simplify(sp.tan(ap_c) - 3) == 0 and sp.simplify(sp.tan(sp.pi - (al_c + be_c)) + sp.tan(al_c + be_c)) == 0
     and sp.pi / 2 < al_c + be_c < sp.pi,
     "combinada: tan∠APD = tan(π − (α + β)) = −tan(α + β) = 3",
     en=("respuestas:combinada", r"\tan\bigl(\pi - (\alpha + \beta)\bigr) = -\tan(\alpha + \beta) = 3"))
PA_c, PD_c = dist(P_c, A_c), dist(P_c, D_c)
V.ok(PA_c == sp.sqrt(5) == sp.sqrt(1**2 + 2**2) and PD_c == 2 * sp.sqrt(2) == sp.sqrt(2**2 + 2**2) and PD_c**2 == 8,
     "combinada: PA = √(1² + 2²) = √5 y PD = √(2² + 2²) = 2√2 (Pitágoras)",
     en=("respuestas:combinada", r"\mathrm{PA} = \sqrt{1^2 + 2^2} = \sqrt{5}"))
cos_c = (PA_c**2 + PD_c**2 - 3**2) / (2 * PA_c * PD_c)
V.ok(sp.simplify(cos_c - 1 / sp.sqrt(10)) == 0 and Rr(5 + 8 - 9, 1) == 4 and sp.simplify(2 * sp.sqrt(5) * 2 * sp.sqrt(2) - 4 * sp.sqrt(10)) == 0
     and sp.simplify(sp.cos(ap_c) - cos_c) == 0,
     "combinada: cos∠APD = (5 + 8 − 9)/(2√5·2√2) = 1/√10, igual al de las coordenadas",
     en=("respuestas:combinada", r"\cos\angle\mathrm{APD} = \dfrac{\mathrm{PA}^2 + \mathrm{PD}^2 - \mathrm{AD}^2}"))
V.ok(sp.simplify(sp.sqrt(1 - cos_c**2) / cos_c - 3) == 0 and sp.simplify(sp.sqrt(1 - Rr(1, 10)) - 3 / sp.sqrt(10)) == 0,
     "combinada: tan∠APD = sin/cos = (3/√10)/(1/√10) = 3, por la ley de cosenos (comprobación independiente)",
     en=("respuestas:combinada", r"\tan\angle\mathrm{APD} = \dfrac{\sin\angle\mathrm{APD}}{\cos\angle\mathrm{APD}}"))
V.ok(cos_c > 0 and sp.simplify(sp.tan(al_c + be_c) + 3) == 0 and sp.simplify(sp.tan(ap_c) - 3) == 0,
     "combinada, «Si se obtuvo −3»: tan(α + β) = −3 es la del suplemento; ∠APD es agudo (cos = 1/√10 > 0) y su tangente es 3")
V.ok(sp.simplify(sp.tan(ap_c)) not in (AD, PD) and not _c(ap_c, theta) and not _c(al_c, alpha),
     "combinada: tan∠APD = 3 no coincide con las respuestas del oficial (√3 y √2) y la figura no usa sus ángulos (∠APD ≠ 5π/12, α ≠ π/6)")

# Inversa: ∠AQP = pi/2 ⇒ PC = AB²/AD, y P entre B y C ⇔ AB < AD
def punto_P(h_, w_):
    """Rectángulo B(0, 0), C(w, 0), D(w, h), A(0, h): P en la recta BC con DP perpendicular a AC (exacto)."""
    t_ = -h_ / w_                       # D + t (h, w) llega a y = 0
    return (w_ + t_ * h_, sp.Integer(0))


V.ok(all(sp.simplify(w_ - punto_P(sp.Integer(h_), sp.Integer(w_))[0] - Rr(h_**2, w_)) == 0 for h_, w_ in ((4, 8), (3, 4), (1, 5), (6, 5), (4, 4), (7, 2))),
     "inversa: con DP ⟂ AC, PC = w − x_P = h²/w en 6 rectángulos distintos (por coordenadas)",
     en=("respuestas:inversa", r"\mathrm{PC} = \mathrm{CD}\tan\alpha"))
V.ok(all((punto_P(sp.Integer(h_), sp.Integer(w_))[0] > 0 and punto_P(sp.Integer(h_), sp.Integer(w_))[0] < w_) == (h_ < w_)
         for h_ in range(1, 9) for w_ in range(1, 9))
     and punto_P(sp.Integer(4), sp.Integer(4))[0] == 0,
     "inversa: P cae estrictamente entre B y C ⇔ AB < AD (64 rectángulos con lados enteros de 1 a 8; con AB = AD es P = B)",
     en=("respuestas:inversa", r"\dfrac{\mathrm{AB}^2}{\mathrm{AD}} < \mathrm{AD} \iff"))
angulos_inv = []
for h_, w_ in ((4, 8), (3, 4), (2, 7), (5, 6)):
    Pp_ = punto_P(sp.Integer(h_), sp.Integer(w_))
    A_i, C_i, D_i = (sp.Integer(0), sp.Integer(h_)), (sp.Integer(w_), sp.Integer(0)), (sp.Integer(w_), sp.Integer(h_))
    t_i, u_i = sp.symbols("t_i u_i")
    sol_Q = sp.solve([sp.Eq(A_i[0] + t_i * (C_i[0] - A_i[0]), D_i[0] + u_i * (Pp_[0] - D_i[0])),
                      sp.Eq(A_i[1] + t_i * (C_i[1] - A_i[1]), D_i[1] + u_i * (Pp_[1] - D_i[1]))], [t_i, u_i], dict=True)[0]
    Q_i = (A_i[0] + sol_Q[t_i] * (C_i[0] - A_i[0]), A_i[1] + sol_Q[t_i] * (C_i[1] - A_i[1]))
    angulos_inv.append((_ang(D_i, A_i, C_i), _ang(Q_i, D_i, A_i), _ang(Pp_, D_i, C_i)))
    V.ok(0 < sol_Q[t_i] < 1 and 0 < sol_Q[u_i] < 1 and _c(_ang(A_i, Q_i, Pp_), sp.pi / 2) and Pp_[0] > 0,
         f"inversa: con AB = {h_}, AD = {w_}, el P con PC = {h_}²/{w_} da Q entre A y C y entre D y P, y ∠AQP = π/2 (suficiencia, por coordenadas)",
         en=("respuestas:inversa", "Recíprocamente, si"))
V.ok(all(sp.simplify(sp.tan(a_) - Rr(h_, w_)) == 0 for (h_, w_), (a_, _q, _p) in zip(((4, 8), (3, 4), (2, 7), (5, 6)), angulos_inv))
     and all(_c(a_, sp.atan(Rr(h_, w_))) for (h_, w_), (a_, _q, _p) in zip(((4, 8), (3, 4), (2, 7), (5, 6)), angulos_inv)),
     "inversa: tan∠DAC = CD/AD = AB/AD (comprobado con cuatro rectángulos por coordenadas)",
     en=("respuestas:inversa", r"\tan\alpha = \dfrac{\mathrm{CD}}{\mathrm{AD}} = \dfrac{\mathrm{AB}}{\mathrm{AD}}"))
V.ok(all(_c(q_, sp.pi / 2 - a_) for a_, q_, _p in angulos_inv),
     "inversa: con ∠AQP = π/2, ∠QDA = π/2 − α (ángulo exterior en Q de AQD; cuatro rectángulos por coordenadas)",
     en=("respuestas:inversa", r"\angle\mathrm{QDA} = \angle\mathrm{AQP} - \angle\mathrm{QAD} = \dfrac{\pi}{2} - \alpha"))
V.ok(all(_c(p_, a_) and _c(p_, sp.pi / 2 - q_) for a_, q_, p_ in angulos_inv),
     "inversa: ∠PDC = π/2 − ∠ADP = α (cuatro rectángulos por coordenadas)",
     en=("respuestas:inversa", r"\angle\mathrm{PDC} = \dfrac{\pi}{2} - \angle\mathrm{ADP}"))
V.ok(all(((2 * a_ < sp.pi / 2) and (sp.pi / 2 < sp.pi / 2 + a_)) == (sp.tan(a_) < 1) for a_ in (sp.pi / 12, sp.pi / 6, sp.pi / 4, sp.pi / 3, sp.Rational(5, 12) * sp.pi))
     and sp.tan(sp.pi / 4) == 1,
     "inversa: la condición de la Discusión (2α < θ < π/2 + α) con θ = π/2 equivale a α < π/4, es decir, tan α = AB/AD < 1")
w_s = sp.Symbol("w_s", positive=True)
V.ok(sp.solve(sp.Eq(w_s, 6 + Rr(16, 1) / w_s), w_s) == [8] and sp.expand((w_s - 8) * (w_s + 2) - (w_s**2 - 6 * w_s - 16)) == 0
     and sp.expand(w_s * (w_s - 6 - 16 / w_s) - (w_s**2 - 6 * w_s - 16)) == 0 and 8 * (-2) == -16 and 8 + (-2) == 6,
     "inversa (2): w = 6 + 16/w ⇔ w² − 6w − 16 = 0 = (w − 8)(w + 2); la única raíz positiva es 8",
     en=[("respuestas:inversa", r"w = \mathrm{BC} = \mathrm{BP} + \mathrm{PC} = 6"),
         ("respuestas:inversa", r"(w - 8)(w + 2) = 0"),
         ("respuestas:inversa", r"Como $w > 0$, $\mathrm{AD} = 8$")])
V.ok(Rr(4**2, 1) / w_s == 16 / w_s and Rr(16, 8) == 2 and 6 + 2 == 8 and punto_P(sp.Integer(4), sp.Integer(8)) == (6, 0),
     "inversa (2): con AD = 8, PC = 16/8 = 2, BP = 6 (P(6, 0)) y BP + PC = 8 = AD",
     en=[("respuestas:inversa", r"\mathrm{PC} = \dfrac{16}{8} = 2"), ("respuestas:inversa", r"(2) Con $\mathrm{AB} = 4$ y $w = \mathrm{AD}$")])
V.ok(sp.sqrt(2**2 + 4**2) == 2 * sp.sqrt(5) and sp.sqrt(20) == 2 * sp.sqrt(5)
     and sp.simplify(dist((sp.Integer(8), sp.Integer(4)), (sp.Integer(6), sp.Integer(0))) - 2 * sp.sqrt(5)) == 0,
     "inversa (2): PD = √(2² + 4²) = √20 = 2√5 (también por coordenadas, D(8, 4) y P(6, 0))",
     en=("respuestas:inversa", r"\sqrt{\mathrm{PC}^2 + \mathrm{CD}^2} = \sqrt{2^2 + 4^2}"))
A_q, B_q, C_q, D_q, P_q = (0, 4), (0, 0), (8, 0), (8, 4), (6, 0)
V.ok(Rr(0 - 4, 8 - 0) == -Rr(1, 2) and Rr(0 - 4, 6 - 8) == 2 and -Rr(1, 2) * 2 == -1,
     "inversa (2): pendiente de AC = −4/8 = −1/2, de DP = (0 − 4)/(6 − 8) = 2, producto −1 (perpendiculares)")
V.ok(len([w0 for w0 in sp.solve(w_s**2 - 6 * w_s - 16, w_s) if w0 > 0]) == 1 and 4 < 8 and 6 > 0
     and Rr(8**2, 4) == 16 > 8 and Rr(4**2, 8) == 2 < 8,
     "inversa, «Si se obtuvo AD < AB»: con la tangente invertida PC = AD²/AB = 64/4 = 16 > 8 = BC (P fuera), mientras que el PC correcto es 2")
V.ok(sp.Integer(8) not in (AD, PD) and 2 * sp.sqrt(5) not in (AD, PD) and Rr(4) != AB,
     "inversa: las respuestas de (2) (AD = 8, PD = 2√5) no coinciden con las del oficial (AD = √3, PD = √2)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm_clave(tk) for tk in r["clave"].split("|")) for i, r in rc.items()}
_nuevas = {
    "combinada": {"3"},
    "inversa (2)": {"8", r"2\sqrt{5}"},
    "inversa (1)": {r"\frac{AB^2}{AD}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
