"""Verificación de MEXT 2025 · Sección 1 · Pregunta 4 (B2025-1-4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
alpha, beta, t = V.simbolos("alpha beta t")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
tan_b = sp.Rational(5, 4)
V.confirmar("solucion", "tan_b", tan_b)
tan_2b = sp.simplify(2 * tan_b / (1 - tan_b**2))
tan_a = -tan_2b
V.ok(sp.trigsimp(sp.tan(sp.pi - beta) + sp.tan(beta)) == 0
     and tan_2b == sp.Rational(-40, 9)
     and tan_a == sp.Rational(40, 9),
     "tan(π − β) = −tan β ⇒ tan β = 5/4; tan 2β = −40/9 ⇒ tan α = 40/9",
     en=[("solucion", "Como $\\overline{\\mathrm{AB}} = \\overline{\\mathrm{AC}}$, $\\angle\\mathrm{C}"),
         ("solucion", "\\alpha + \\beta = \\pi - \\beta$, luego"),
         ("solucion", "Por el dato, $-\\tan\\beta = -\\dfrac{5}{4}$"),
         ("solucion", "Así $\\dfrac{\\pi}{2} < 2\\beta < \\pi$"),
         ("solucion", "\\Ini{\\tan 2\\beta}"),
         ("solucion", "\\tan\\alpha = \\tan(\\pi - 2\\beta)")])

# Comprobación de que π/4 < β < π/2 y 0 < α < π/2
b_val = sp.atan(tan_b)
a_val = sp.pi - 2 * b_val
V.ok(float(sp.N(sp.pi / 4)) < float(sp.N(b_val)) < float(sp.N(sp.pi / 2))
     and 0 < float(sp.N(a_val)) < float(sp.N(sp.pi / 2))
     and abs(float(sp.N(tan_a - sp.Rational(40, 9), 30))) < 1e-20,
     "β ∈ (π/4, π/2) ⇒ α = π − 2β ∈ (0, π/2) agudo, tan α = 40/9 ≈ 4.444…")

V.clave([tan_a])

# Figura lateral (figuras/solucion.tex): B(-4, 0), C(4, 0), A(0, 5), D(7.0, 0)
A_pt, B_pt, C_pt = (-4 + 4, 5), (-4, 0), (4, 0)
d_AB2 = (A_pt[0] - B_pt[0])**2 + (A_pt[1] - B_pt[1])**2
d_AC2 = (A_pt[0] - C_pt[0])**2 + (A_pt[1] - C_pt[1])**2
ang_B_deg = float(sp.N(sp.deg(sp.atan2(5, 4))))
ang_A_deg = 180.0 - 2 * ang_B_deg
V.ok(d_AB2 == d_AC2 == 41 and abs(ang_B_deg - 51.34) < 0.01 and abs(ang_A_deg - 77.32) < 0.01,
     "figura: triángulo isósceles B(−4,0), C(4,0), A(0,5) tiene AB = AC = √41, β ≈ 51.34°, α ≈ 77.32°")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
f_gen = sp.simplify(2 * t / (t**2 - 1))
V.ok(sp.simplify(-2 * t / (1 - t**2) - f_gen) == 0 and f_gen.subs(t, sp.Rational(5, 4)) == sp.Rational(40, 9),
     "discusión: tan α = 2t/(t² − 1), negativo si 0 < t < 1, positivo si t > 1",
     en=[("solucion", "En general, si $\\tan(\\alpha + \\beta) = -t$"),
         ("solucion", "Si $0 < t < 1$, vale $\\beta < \\dfrac{\\pi}{4}$"),
         ("solucion", "Si $t > 1$, vale $\\beta > \\dfrac{\\pi}{4}$"),
         ("solucion", "\\tan\\beta = -\\tan(\\alpha + \\beta)")])

r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

# Caso t = 1: β = π/4 y α = π − 2β = π/2 (recto): tan α no existe (cos α = 0), como t² − 1 = 0
V.ok(sp.pi - 2 * (sp.pi / 4) == sp.pi / 2 and sp.cos(sp.pi / 2) == 0 and (1**2 - 1) == 0
     and sp.tan(sp.pi - sp.pi / 4) == -1,
     "caso t = 1: β = π/4, α = π/2 (recto), tan α no existe y t² − 1 = 0",
     en=("solucion", "Si $t = 1$, vale $\\beta = \\dfrac{\\pi}{4}$"))

# Método general: α = (α + β) − β con tan(α + β) = −5/4 y tan β = 5/4 ⇒ tan α = 40/9
s_ab, b_g = sp.Rational(-5, 4), sp.Rational(5, 4)
tan_a_dif = sp.simplify((s_ab - b_g) / (1 + s_ab * b_g))
sa_sym, tb_sym = sp.symbols("sa_sym tb_sym")
# identidad: cos α = cos(α + β) cos β (1 + tan(α + β) tan β), de modo que 1 + tan(α + β) tan β ≠ 0 equivale a cos α ≠ 0
V.ok(tan_a_dif == sp.Rational(40, 9) and 1 + s_ab * b_g == sp.Rational(-9, 16)
     and sp.simplify(sp.expand_trig(sp.tan((alpha + beta) - beta)) - sp.tan(alpha)) == 0
     and sp.trigsimp(sp.cos(alpha) - sp.cos(alpha + beta) * sp.cos(beta)
                     * (1 + sp.tan(alpha + beta) * sp.tan(beta))) == 0
     and tan_a_dif == tan_a,
     "método general: tan α = tan((α + β) − β) = (−5/4 − 5/4)/(1 − 25/16) = 40/9, con 1 + tan(α + β) tan β = −9/16 ≠ 0",
     en=[("solucion", "\\Ini{\\tan\\alpha}{= \\tan\\bigl((\\alpha + \\beta) - \\beta\\bigr)"),
         ("solucion", "\\Sig{= \\dfrac{-\\frac{5}{4} - \\frac{5}{4}}")])

# Otra vía con la altura AM: BM = 4, AM = 5 ⇒ tan(α/2) = 4/5 ⇒ tan α = 40/9
tan_half_a = sp.Rational(4, 5)
V.ok(sp.simplify(2 * tan_half_a / (1 - tan_half_a**2)) == sp.Rational(40, 9),
     "otra vía con altura AM: tan(α/2) = 4/5 ⇒ tan α = 40/9")

# Remisiones de la Discusión, contra enunciado y clave de datos/problemas.csv
cl10 = [c.strip() for c in r_csv["B2010-5"]["clave"].split("|")]
tt = sp.Symbol("tt", real=True)
tan_th10 = sp.simplify(-(2 / (1 - tt) + 1 / (1 + tt)) / (1 - 2 / (1 - tt) * 1 / (1 + tt)))
V.ok(r"\theta = \angle APB" in r_csv["B2010-5"]["enunciado"] and sp.simplify(tan_th10 - (tt + 3) / (tt**2 + 1)) == 0
     and cl10[4] == "3" and cl10[5] == "1",
     "cita B2010-5: θ = π − (α + β), tan θ = −tan(α + β) = (t + 3)/(t² + 1), como en su clave (E = 3, F = 1)")
m20 = 2 - sp.sqrt(3)
pp = sp.Symbol("p", positive=True)
m_a06, m_b06 = 6 * pp**2, sp.Rational(3, 2) * pp**2
V.ok(sp.simplify(2 * m20 / (1 - m20**2) - sp.sqrt(3) / 3) == 0 and r_csv["B2020-1-5"]["clave"] == r"\dfrac{\pi}{6}"
     and sp.simplify(sp.tan(sp.pi / 6) - sp.sqrt(3) / 3) == 0
     and "between the two lines" in r_csv["B2020-1-5"]["enunciado"]
     and "angle formed by" in r_csv["B2006-3"]["enunciado"]
     and sp.simplify((m_a06 - m_b06) / (1 + m_a06 * m_b06) - 9 * pp**2 / (2 * (9 * pp**4 + 1))) == 0
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in r_csv["B2006-3"]["clave"],
     "citas: B2020-1-5 (Discusión: ángulo doble de la inclinación φ = π/12 de rectas simétricas, pendiente 2 − √3, da tan π/6) y B2006-3 (tangente de la diferencia de pendientes), como en sus claves")

# Trampa: comprobación (tan α + tan β)/(1 − tan α tan β) = −5/4
V.ok(sp.Rational(40, 9) + sp.Rational(5, 4) == sp.Rational(205, 36)
     and 1 - sp.Rational(40, 9) * sp.Rational(5, 4) == sp.Rational(-164, 36)
     and (sp.Rational(40, 9) + sp.Rational(5, 4)) / (1 - sp.Rational(40, 9) * sp.Rational(5, 4)) == sp.Rational(-5, 4),
     "Trampa, comprobación: (40/9 + 5/4)/(1 − 200/36) = −5/4")

# Hipótesis ∠C ≠ π/2 de la señal y de la regla 1: con ∠C = π/2, α + β = π/2 y tan(α + β) no existe (cos(α + β) = 0)
gam_c = sp.pi / 2
V.ok(sp.cos(sp.pi - gam_c) == 0 and sp.cos(sp.pi / 3) != 0 and sp.simplify(sp.tan(sp.pi - sp.pi / 3) + sp.tan(sp.pi / 3)) == 0,
     "hipótesis ∠C ≠ π/2: con ∠C = π/2 no existe tan(α + β); con ∠C = π/3 vale tan(α + β) = −tan ∠C")

# Cita B2016-1-2 contra CSV
V.ok("B2016-1-2" in r_csv and r_csv["B2016-1-2"]["clave"] == "2",
     "cita B2016-1-2 verificada contra CSV (subtema TRI.TANSUM)")

# =============================================================================================
# 3. Prácticas y respuestas (ninguna repite claves oficiales de TRI.TANSUM: 2, 40/9)
# =============================================================================================
oficiales_subtema = {sp.Integer(2), sp.Rational(40, 9)}

# Gemela: tan(α + β) = −4/3 ⇒ tan β = 4/3 ⇒ tan α = 24/7
tb_g = sp.Rational(4, 3)
ta_g = sp.simplify(-2 * tb_g / (1 - tb_g**2))
V.ok(ta_g == sp.Rational(24, 7) and ta_g not in oficiales_subtema,
     "gemela: tan β = 4/3 ⇒ tan α = 24/7 ≠ 2, 40/9",
     en=[("respuestas:gemela", "Por ser $\\overline{\\mathrm{AB}} = \\overline{\\mathrm{AC}}$"),
         ("respuestas:gemela", "\\tan(\\alpha + \\beta) = \\tan(\\pi - \\beta) = -\\tan\\beta = -\\dfrac{4}{3}"),
         ("respuestas:gemela", "\\Ini{\\tan 2\\beta}"),
         ("respuestas:gemela", "\\tan\\alpha = \\tan(\\pi - 2\\beta) = -\\tan 2\\beta = \\dfrac{24}{7}")])

# Variación: tan α = −24/7 ⇒ tan 2β = 24/7 ⇒ tan β = 3/4, tan(α + β) = −3/4
ec_v = sp.expand(7 * (2 * t) - 24 * (1 - t**2))
sols_v = sp.solve(ec_v, t)
tb_v = [s for s in sols_v if s > 0][0]
V.ok(ec_v == 2 * (12 * t**2 + 7 * t - 12)
     and sp.expand((4 * t - 3) * (3 * t + 4) - (12 * t**2 + 7 * t - 12)) == 0
     and tb_v == sp.Rational(3, 4) and (-tb_v) == sp.Rational(-3, 4)
     and tb_v not in oficiales_subtema and (-tb_v) not in oficiales_subtema,
     "variación: tan β = 3/4 y tan(α + β) = −3/4",
     en=[("respuestas:variacion", "\\alpha + 2\\beta = \\pi$, luego $\\tan 2\\beta"),
         ("respuestas:variacion", "Con $t = \\tan\\beta > 0$:"),
         ("respuestas:variacion", "12t^2 + 7t - 12 = 0"),
         ("respuestas:variacion", "Como $0 < \\beta < \\dfrac{\\pi}{2}$, se tiene $t > 0$"),
         ("respuestas:variacion", "\\tan(\\alpha + \\beta) = \\tan(\\pi - \\beta) = -\\tan\\beta = -\\dfrac{3}{4}")])

# Transferencia: AB = 6, BD = 2, DC = 4 ⇒ tan(∠BAD) = 1/3, tan(∠BAC) = 1 ⇒ tan(∠DAC) = 1/2
t_bad = sp.Rational(2, 6)
t_bac = sp.Rational(6, 6)
t_dac = (t_bac - t_bad) / (1 + t_bac * t_bad)
V.ok(t_bad == sp.Rational(1, 3) and t_bac == 1 and t_dac == sp.Rational(1, 2)
     and t_dac not in oficiales_subtema,
     "transferencia: tan(∠DAC) = (1 − 1/3)/(1 + 1/3) = 1/2 ≠ 2, 40/9",
     en=[("respuestas:transferencia", "En el triángulo rectángulo ABD:"),
         ("respuestas:transferencia", "En el triángulo rectángulo ABC"),
         ("respuestas:transferencia", "D está entre B y C"),
         ("respuestas:transferencia", "\\Ini{\\tan(\\angle\\mathrm{DAC})}"),
         ("respuestas:transferencia", "\\Sig{= \\dfrac{1 - \\frac{1}{3}}")])
V.ok(sp.Rational(4, 6) == sp.Rational(2, 3) and sp.Rational(2, 3) != t_dac,
     "transferencia «Si se obtuvo 2/3»: DC/AB = 2/3 ≠ 1/2 porque ∠ADC ≠ 90°")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e intención (f)
# =============================================================================================
import re  # noqa: E402


def _celda(tok):
    """Casilla de una clave del CSV como expresión de sympy (o la cadena si no es una expresión)."""
    tt_ = tok.strip().replace(" ", "").replace(r"\dfrac", r"\frac")
    for _ in range(4):
        tt_ = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", tt_)
        tt_ = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", tt_)
    tt_ = tt_.replace(r"\pi", "pi").replace(r"\cdot", "*").replace("^", "**").replace("{", "(").replace("}", ")")
    tt_ = re.sub(r"(\d)(sqrt|pi)", r"\1*\2", tt_)
    tt_ = re.sub(r"\)(\d|sqrt|pi|\()", r")*\1", tt_)
    try:
        return sp.nsimplify(sp.sympify(tt_))
    except Exception:
        return tok.strip()


claves_num = {i_: [_celda(c_) for c_ in r_["clave"].split("|")] for i_, r_ in r_csv.items()}


def repite_clave(valores):
    """Oficiales cuya clave tiene exactamente estas casillas (mismo conjunto de valores)."""
    mios = {sp.nsimplify(v_) for v_ in valores}
    return [i_ for i_, cl_ in claves_num.items() if set(cl_) == mios]


ND = 50
EPS = sp.Float("1e-40", ND)
xx, mm, nn, tq = V.simbolos("xx mm nn tq")

# --- Combinada: tan α y tan β son las raíces de 4x² − 3√3x + 1 (CUA.VIETA + TRI.TANSUM, con CUA.DISC para (2))
ec_c = 4 * xx**2 - 3 * sp.sqrt(3) * xx + 1
rs_c = sorted(sp.solve(ec_c, xx), key=float)
s_c, p_c = 3 * sp.sqrt(3) / 4, sp.Rational(1, 4)
V.ok(sp.simplify(sum(rs_c) - s_c) == 0 and sp.simplify(sp.prod(rs_c) - p_c) == 0
     and [sp.simplify(r_ - v_) for r_, v_ in zip(rs_c, [(3 * sp.sqrt(3) - sp.sqrt(11)) / 8, (3 * sp.sqrt(3) + sp.sqrt(11)) / 8])] == [0, 0],
     "combinada (1): por Vieta, tan α + tan β = 3√3/4 y tan α tan β = 1/4 (las soluciones son (3√3 ± √11)/8)",
     en=("respuestas:combinada", r"(1) Por Vieta: $\tan\alpha + \tan\beta = \dfrac{3\sqrt{3}}{4}$"))
V.ok(sp.simplify((rs_c[0] + rs_c[1]) / (1 - rs_c[0] * rs_c[1]) - sp.sqrt(3)) == 0
     and sp.simplify(s_c / (1 - p_c) - sp.sqrt(3)) == 0 and 1 - p_c == sp.Rational(3, 4) and 1 - p_c != 0,
     "combinada (1): tan(α + β) = (3√3/4)/(1 − 1/4) = (3√3/4)/(3/4) = √3 (también con las dos soluciones explícitas)",
     en=("respuestas:combinada", r"\M{\tan(\alpha + \beta) = \dfrac{\tan\alpha + \tan\beta}{1 - \tan\alpha\tan\beta} = \dfrac{\frac{3\sqrt{3}}{4}}"))
A_c, B_c = sp.atan(rs_c[1]), sp.atan(rs_c[0])
C_c = sp.pi - A_c - B_c
V.ok(abs(sp.N(sp.tan(sp.pi - (A_c + B_c)) + sp.sqrt(3), ND)) < EPS and abs(sp.N(C_c - 2 * sp.pi / 3, ND)) < EPS
     and abs(sp.N(A_c + B_c - sp.pi / 3, ND)) < EPS
     and sp.solveset(sp.Eq(sp.tan(xx), -sp.sqrt(3)), xx, sp.Interval.open(0, sp.pi)) == {2 * sp.pi / 3},
     "combinada (1): α + β = π/3 (con las tangentes (3√3 ± √11)/8), tan C = −tan(α + β) = −√3 y C = 2π/3, "
     "único ángulo de (0, π) con tangente −√3 (50 dígitos)",
     en=[("respuestas:combinada", r"$\alpha + \beta = \pi - \angle\mathrm{C}$, luego"),
         ("respuestas:combinada", r"Con $0 < \angle\mathrm{C} < \pi$")])
V.ok(sp.discriminant(ec_c, xx) == 11 == (-3 * sp.sqrt(3))**2 - 4 * 4 * 1 and 27 - 16 == 11,
     "combinada (2): D = 27 − 16 = 11 > 0 (soluciones reales y distintas)",
     en=("respuestas:combinada", r"(2) Discriminante: $D = (-3\sqrt{3})^2"))
muestras = [(sv_, pv_) for sv_ in range(-8, 9) for pv_ in range(-8, 9) if sv_**2 - 4 * pv_ >= 0]
V.ok(all((all(r_ > 0 for r_ in sp.solve(xx**2 - sv_ * xx + pv_, xx)) == (sv_ > 0 and pv_ > 0)) for sv_, pv_ in muestras)
     and all(r_ > 0 for r_ in rs_c) and s_c > 0 and p_c > 0,
     "combinada (2): con raíces reales, suma > 0 y producto > 0 equivalen a raíces positivas (en las parejas enteras de la muestra); "
     "aquí 3√3/4 > 0 y 1/4 > 0",
     en=("respuestas:combinada", r"La suma, $\dfrac{3\sqrt{3}}{4}$, y el producto"))
V.ok(0 < sp.N(A_c, ND) < sp.N(sp.pi / 2, ND) and 0 < sp.N(B_c, ND) < sp.N(sp.pi / 2, ND) and sp.N(C_c, ND) > sp.N(sp.pi / 2, ND)
     and rs_c[0] > 0 and rs_c[1] > 0 and abs(sp.N(A_c + B_c + C_c - sp.pi, ND)) < EPS
     and abs(float(A_c * 180 / sp.pi) - 46.8) < 0.1 and abs(float(B_c * 180 / sp.pi) - 13.2) < 0.1,
     "combinada (2): tan α, tan β > 0 dan α, β en (0, π/2) (α ≈ 46.8°, β ≈ 13.2°), pero C = 2π/3 > π/2: el triángulo es obtusángulo",
     en=[("respuestas:combinada", r"$\tan\alpha > 0$ y $\tan\beta > 0$ con"),
         ("respuestas:combinada", r"Pero $\angle\mathrm{C} = \dfrac{2\pi}{3} > \dfrac{\pi}{2}$")])
V.ok(sp.expand((3 * sp.sqrt(3))**2 - 11) == 16 and sp.Rational(16, 64) == p_c and sp.simplify(6 * sp.sqrt(3) / 8 - s_c) == 0,
     "combinada, comprobación: (3√3 ± √11)/8 suman 6√3/8 = 3√3/4 y su producto es (27 − 11)/64 = 1/4",
     en=("respuestas:combinada", r"Comprobación: las soluciones son $\dfrac{3\sqrt{3} \pm \sqrt{11}}{8}$"))
V.ok(sp.tan(sp.pi / 3) == sp.sqrt(3) and sp.tan(sp.pi - sp.pi / 3) == -sp.sqrt(3) and abs(sp.N(C_c - sp.pi / 3, ND)) > 1
     and sp.N(C_c, ND) > sp.N(sp.pi / 2, ND),
     "combinada, «Si se obtuvo»: π/3 es α + β (tan = √3), no C; y las tangentes positivas no impiden que C = 2π/3 sea obtuso")
V.ok(repite_clave([2 * sp.pi / 3]) == [] and repite_clave([sp.pi / 3]) != []
     and not any(isinstance(c_, sp.Expr) and sp.simplify(c_ - 2 * sp.pi / 3) == 0 for cl_ in claves_num.values() for c_ in cl_),
     "combinada: la respuesta (C = 2π/3, obtusángulo) no es la clave ni casilla de ningún oficial "
     "(C = π/3 o π/6 coincidirían con las claves de B2012-1-4 y B2020-1-5, por eso el triángulo es obtusángulo)")

# --- Intención: tan β racional ⇒ tan α, sin α, cos α racionales y terna pitagórica (m² − n², 2mn, m² + n²)
alfa_de = lambda tb_: sp.pi - 2 * sp.atan(tb_)  # noqa: E731
ta1 = sp.Rational(12, 5)
V.ok(sp.N(sp.atan(sp.Rational(3, 2)), ND) > sp.N(sp.pi / 4, ND) and sp.Rational(3, 2) > 1
     and 0 < sp.N(alfa_de(sp.Rational(3, 2)), ND) < sp.N(sp.pi / 2, ND),
     "intención (1): tan β = 3/2 > 1 ⇒ β > π/4 y α = π − 2β es agudo",
     en=("respuestas:intencion", r"(1) Con $\tan\beta = \dfrac{3}{2} > 1$"))
V.ok(sp.simplify(2 * sp.Rational(3, 2) / (1 - sp.Rational(3, 2)**2) + ta1) == 0 and 1 - sp.Rational(9, 4) == -sp.Rational(5, 4)
     and sp.Rational(3, 1) / (-sp.Rational(5, 4)) == -ta1,
     "intención (1): tan 2β = 2(3/2)/(1 − 9/4) = 3/(−5/4) = −12/5",
     en=("respuestas:intencion", r"\Ini{\tan 2\beta}{= \dfrac{2\tan\beta}{1 - \tan^2\beta} = \dfrac{3}{1 - \frac{9}{4}}}"))
a1 = alfa_de(sp.Rational(3, 2))
V.ok(abs(sp.N(sp.tan(a1) - ta1, ND)) < EPS and sp.simplify(sp.tan(sp.pi - 2 * sp.Symbol("b_")) + sp.tan(2 * sp.Symbol("b_"))) == 0,
     "intención (1): tan α = tan(π − 2β) = −tan 2β = 12/5 (con el ángulo real, 50 dígitos)",
     en=("respuestas:intencion", r"$\tan\alpha = \tan(\pi - 2\beta) = -\tan 2\beta = \dfrac{12}{5}$"))
V.ok(sp.Rational(1) / (1 + ta1**2) == sp.Rational(25, 169) and 1 + sp.Rational(144, 25) == sp.Rational(169, 25)
     and abs(sp.N(sp.cos(a1) ** 2 - sp.Rational(25, 169), ND)) < EPS and sp.simplify(sp.tan(xx)**2 + 1 - 1 / sp.cos(xx)**2) == 0,
     "intención (1): cos²α = 1/(1 + 144/25) = 25/169",
     en=("respuestas:intencion", r"\M{\cos^2\alpha = \dfrac{1}{1 + \tan^2\alpha}"))
V.ok(abs(sp.N(sp.cos(a1) - sp.Rational(5, 13), ND)) < EPS and abs(sp.N(sp.sin(a1) - sp.Rational(12, 13), ND)) < EPS
     and ta1 * sp.Rational(5, 13) == sp.Rational(12, 13) and sp.cos(a1) > 0 and sp.sin(a1) > 0,
     "intención (1): cos α = 5/13 y sin α = tan α cos α = 12/13 (con el ángulo real, 50 dígitos; α agudo)",
     en=("respuestas:intencion", r"$\cos\alpha = \dfrac{5}{13}$ y $\sin\alpha = \tan\alpha\cos\alpha"))
V.ok(5**2 + 12**2 == 13**2 and sp.Rational(5, 13)**2 + sp.Rational(12, 13)**2 == 1,
     "intención (1): 5² + 12² = 25 + 144 = 169 = 13², es decir, sin²α + cos²α = 1 con 12/13 y 5/13",
     en=("respuestas:intencion", r"$5^2 + 12^2 = 25 + 144 = 169 = 13^2$"))
# (2) general: α = π − 2β con tan β = m/n
cos2b = 1 / (1 + tq**2)
V.ok(sp.simplify(cos2b.subs(tq, mm / nn) - nn**2 / (mm**2 + nn**2)) == 0
     and sp.simplify(1 + (mm / nn)**2 - (mm**2 + nn**2) / nn**2) == 0,
     "intención (2): con tan β = m/n, cos²β = 1/(1 + m²/n²) = n²/(m² + n²)",
     en=("respuestas:intencion", r"(2) Con $\tan\beta = \dfrac{m}{n}$:"))
cos_a = sp.simplify((1 - 2 * cos2b).subs(tq, mm / nn))
sin_a = sp.simplify((2 * tq * cos2b).subs(tq, mm / nn))
pares_mn = [(mv_, nv_) for nv_ in range(1, 15) for mv_ in range(nv_ + 1, 25)]
V.ok(sp.simplify(cos_a - (mm**2 - nn**2) / (mm**2 + nn**2)) == 0
     and sp.simplify(sp.cos(sp.pi - 2 * sp.Symbol("b_")) + sp.cos(2 * sp.Symbol("b_"))) == 0
     and sp.simplify(sp.cos(2 * sp.Symbol("b_")) - (2 * sp.cos(sp.Symbol("b_"))**2 - 1)) == 0
     and all(abs(sp.N(sp.cos(alfa_de(sp.Rational(mv_, nv_))) - sp.Rational(mv_**2 - nv_**2, mv_**2 + nv_**2), 40)) < sp.Float("1e-35", 40)
             for mv_, nv_ in pares_mn[::7])
     and all(sp.Rational(mv_**2 - nv_**2, mv_**2 + nv_**2) > 0 for mv_, nv_ in pares_mn),
     "intención (2): cos α = −cos 2β = 1 − 2cos²β = (m² − n²)/(m² + n²) > 0 si m > n (contrastado con el ángulo real en 40 pares (m, n))",
     en=[("respuestas:intencion", r"\Ini{\cos\alpha}{= \cos(\pi - 2\beta)"),
         ("respuestas:intencion", r"\SigA{= 1 - \dfrac{2n^2}{m^2 + n^2}")])
V.ok(sp.simplify(sin_a - 2 * mm * nn / (mm**2 + nn**2)) == 0
     and sp.simplify(sp.sin(sp.pi - 2 * sp.Symbol("b_")) - sp.sin(2 * sp.Symbol("b_"))) == 0
     and all(abs(sp.N(sp.sin(alfa_de(sp.Rational(mv_, nv_))) - sp.Rational(2 * mv_ * nv_, mv_**2 + nv_**2), 40)) < sp.Float("1e-35", 40)
             for mv_, nv_ in pares_mn[::7]),
     "intención (2): sin α = sin 2β = 2 tan β cos²β = 2mn/(m² + n²) (contrastado con el ángulo real)",
     en=[("respuestas:intencion", r"\Ini{\sin\alpha}{= \sin 2\beta"),
         ("respuestas:intencion", r"\SigA{= 2 \cdot \dfrac{m}{n}")])
V.ok(cos_a.subs({mm: 3, nn: 2}) == sp.Rational(5, 13) and sin_a.subs({mm: 3, nn: 2}) == sp.Rational(12, 13)
     and sp.simplify(sin_a / cos_a - (2 * mm * nn) / (mm**2 - nn**2)) == 0
     and sp.expand((mm**2 - nn**2)**2 + (2 * mm * nn)**2 - (mm**2 + nn**2)**2) == 0
     and all(a_.is_rational for a_ in (cos_a.subs({mm: 7, nn: 3}), sin_a.subs({mm: 7, nn: 3}))),
     "intención (2): son cocientes de enteros (racionales); con (m, n) = (3, 2) dan 12/13 y 5/13, y (m² − n²)² + (2mn)² = (m² + n²)²",
     en=[("respuestas:intencion", r"Ambos son cocientes de números enteros"),
         ("respuestas:intencion", r"\M{(m^2 - n^2)^2 + (2mn)^2 = (m^2 + n^2)^2}")])
tan_oficial = sp.simplify(2 * sp.Rational(5) * sp.Rational(4) / (sp.Rational(5)**2 - sp.Rational(4)**2))
V.ok(tan_oficial == sp.Rational(40, 9) and (5**2 - 4**2, 2 * 5 * 4, 5**2 + 4**2) == (9, 40, 41) and 9**2 + 40**2 == 41**2,
     "intención: el oficial es el caso (m, n) = (5, 4): tan α = 2mn/(m² − n²) = 40/9 y la terna (9, 40, 41)")
# (3) tan β = 1 + √2 (irracional): tan α = 1 pero sin α y cos α irracionales
t3 = 1 + sp.sqrt(2)
V.ok(sp.expand(t3**2 - (3 + 2 * sp.sqrt(2))) == 0 and sp.expand(t3**2 - 1 - 2 * t3) == 0 and sp.expand(t3**2 - 1) == 2 + 2 * sp.sqrt(2),
     "intención (3): t = 1 + √2 cumple t² = 3 + 2√2 y t² − 1 = 2 + 2√2 = 2t",
     en=("respuestas:intencion", r"(3) Con $t = \tan\beta = 1 + \sqrt{2}$"))
a3 = alfa_de(t3)
V.ok(sp.simplify(2 * t3 / (t3**2 - 1)) == 1 and abs(sp.N(sp.tan(a3) - 1, ND)) < EPS and abs(sp.N(a3 - sp.pi / 4, ND)) < EPS
     and sp.simplify(sp.expand_trig(sp.tan(2 * sp.Symbol("b_"))) - 2 * sp.tan(sp.Symbol("b_")) / (1 - sp.tan(sp.Symbol("b_"))**2)) == 0,
     "intención (3): tan α = −tan 2β = 2t/(t² − 1) = 1 y α = π/4 (con el ángulo real, 50 dígitos)",
     en=[("respuestas:intencion", r"$\tan\alpha = -\tan 2\beta = \dfrac{2t}{t^2 - 1}"),
         ("respuestas:intencion", r"$\alpha = \dfrac{\pi}{4}$, y $\sin\alpha = \cos\alpha")])
V.ok(sp.sqrt(2).is_rational is False and (sp.sqrt(2) / 2).is_rational is False and sp.tan(sp.pi / 4) == 1
     and 1 + sp.tan(sp.pi / 4)**2 == 2 and sp.sqrt(2).is_rational is False
     and not any(sp.Rational(a_, b_)**2 == 2 for b_ in range(1, 200) for a_ in range(1, 300)),
     "intención (3): √2/2 es irracional aunque tan α = 1 sea racional (1 + tan²α = 2 no es el cuadrado de un racional; ninguno con denominador < 200)",
     en=("respuestas:intencion", r"$\dfrac{\sqrt{2}}{2}$ es irracional"))
V.ok(sp.Rational(12, 5) > 1 and sp.Rational(5, 13) < sp.Rational(12, 13) and sp.Rational(12, 5) == sp.Rational(12, 13) / sp.Rational(5, 13)
     and sp.Rational(12, 13) != sp.Rational(5, 13),
     "intención, «Si se obtuvo sin α = 5/13»: con tan α = 12/5 = sin α/cos α, el numerador 12 es el seno; tan α > 1 ⇒ sin α > cos α")
V.ok(repite_clave([sp.Rational(12, 5), sp.Rational(12, 13), sp.Rational(5, 13)]) == []
     and repite_clave([sp.Integer(1), sp.sqrt(2) / 2]) == [] and repite_clave([sp.Rational(12, 5)]) == []
     and repite_clave([sp.Rational(12, 13), sp.Rational(5, 13)]) == [],
     "intención: las respuestas (12/5, 12/13, 5/13; 1, √2/2) no son la clave de ningún oficial")


# --- Gemela: propiedad del oficial (tan β = m/n con m > n ⇒ tan α racional y terna pitagórica (m² − n², 2mn, m² + n²))
m_g, n_g = 4, 3
V.ok(sp.Rational(m_g, n_g) == tb_g and m_g > n_g and sp.Rational(2 * m_g * n_g, m_g**2 - n_g**2) == ta_g == sp.Rational(24, 7)
     and (m_g**2 - n_g**2, 2 * m_g * n_g, m_g**2 + n_g**2) == (7, 24, 25) and 7**2 + 24**2 == 25**2
     and 0 < sp.N(sp.pi - 2 * sp.atan(tb_g), 40) < sp.N(sp.pi / 2, 40),
     "gemela conserva la propiedad: tan β = 4/3 = m/n con m > n (α agudo), tan α = 24/7 racional y la terna (7, 24, 25), como (9, 40, 41) en el oficial")

V.fin()
