"""Verificación de MEXT 2020 · Sección 1 · Pregunta 5 (B2020-1-5).

Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
m, alpha = V.simbolos("m alpha")
filas = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
m1 = 2 - sp.sqrt(3)
m2 = sp.sqrt(3) - 2
V.ok(sp.simplify(m1 + m2) == 0, "pendientes opuestas: m₂ = −m₁", en=("solucion", "Pendientes:"))
sq = sp.expand(m1**2)
V.igual(sq, 7 - 4 * sp.sqrt(3), "(2 − √3)² = 7 − 4√3")
denom = sp.simplify(1 + m1 * m2)
V.ok(denom != 0 and sp.simplify(denom - 2 * sp.sqrt(3) * (2 - sp.sqrt(3))) == 0
     and sp.simplify(m1 * m2 + m1**2) == 0,
     "1 + m₁m₂ = 1 − m₁² = 4√3 − 6 = 2√3(2 − √3) ≠ 0, con m₁m₂ = −m₁² = −(2 − √3)²")
tan_t = sp.simplify(sp.Abs((m1 - m2) / denom))
V.igual(tan_t, 1 / sp.sqrt(3), "tan θ = |(m₁ − m₂)/(1 + m₁m₂)| = 1/√3")
theta_sol = sp.atan(tan_t)
V.ok(theta_sol == sp.pi / 6 and 0 < theta_sol < sp.pi / 2,
     "con 0 < θ < π/2 y tan θ = 1/√3, θ = π/6",
     en=("solucion", "Como $0 < \\theta < \\dfrac{\\pi}{2}$"))
V.confirmar("solucion", "theta", theta_sol)

V.clave([sp.pi / 6])
V.ok(float(V.fila["puntos"]) == 10, "la única casilla vale los 10 puntos")

# Figura (figuras/solucion.tex)
V.ok(sp.simplify(sp.tan(sp.pi / 12) - m1) == 0
     and abs(float(m1) - 0.26795) < 1e-4
     and abs(float(2.35 * m1) - 0.62968) < 1e-4,
     "figura: tan(π/12) = 2 − √3 ≈ 0.26795 y en x = 2.35, y = ±0.62968")

# =============================================================================================
# 2. Estrategia, Discusión y Trampa
# =============================================================================================
V.ok(sp.simplify(sp.Abs(2 * sp.tan(alpha) / (1 - sp.tan(alpha)**2)) - sp.Abs(sp.tan(2 * alpha))) == 0,
     "generalización: |2m/(1 − m²)| = |tan 2α| para m = tan α")
V.ok(sp.simplify(sp.tan(sp.pi / 4 - sp.pi / 6) - (2 - sp.sqrt(3))) == 0,
     "método directo: tan(π/12) = tan(π/4 − π/6) = 2 − √3",
     en=("solucion", "Las rectas forman ángulos"))

# Estrategia: pendientes opuestas ⇒ ángulo agudo = doble de la inclinación si esta es menor que π/4 (aquí α = π/12)
al0 = sp.pi / 12
u1, u2 = sp.Matrix([1, m1]), sp.Matrix([1, m2])
ang_vec = sp.acos(sp.Abs(u1.dot(u2)) / (u1.norm() * u2.norm()))
V.ok(sp.simplify(sp.tan(al0) - m1) == 0 and al0 < sp.pi / 4 and sp.simplify(ang_vec - 2 * al0) < 1e-12
     and abs(float(ang_vec - sp.pi / 6)) < 1e-12,
     "estrategia: las rectas de pendientes ±tan(π/12) forman 2·π/12 = π/6 (ángulo calculado con los vectores directores (1, ±m))")

# La matemática detrás: π/12 es la mitad de π/6, 2m/(1 − m²) = tan(π/6); par 2 ∓ √3 con ángulos que suman π/2
V.ok(sp.simplify(2 * m1 / (1 - m1**2) - sp.tan(sp.pi / 6)) == 0
     and sp.pi / 12 * 2 == sp.pi / 6
     and sp.simplify(sp.tan(5 * sp.pi / 12) - (2 + sp.sqrt(3))) == 0
     and sp.pi / 12 + 5 * sp.pi / 12 == sp.pi / 2
     and sp.expand((2 - sp.sqrt(3)) * (2 + sp.sqrt(3))) == 1,
     "la matemática detrás: 2m/(1 − m²) = tan(π/6) con m = tan(π/12); tan(5π/12) = 2 + √3, π/12 + 5π/12 = π/2 y (2 − √3)(2 + √3) = 1")

# Remisiones de la Discusión, contra su clave oficial
# MEXT 2019 · Sección 1 · Pregunta 2: bisectriz de ∠AOB con O(0, 0), A(3, 0), B(3, 4): tan(2α) = 4/3, pendiente tan α = 1/2
al_b = sp.Rational(1, 2)
V.ok(sp.simplify(2 * al_b / (1 - al_b**2) - sp.Rational(4, 3)) == 0
     and r"\dfrac{1}{2}" in filas["B2019-1-2"]["respuesta_oficial"]
     and "bisector" in filas["B2019-1-2"]["enunciado"],
     "cita: MEXT 2019 · Sección 1 · Pregunta 2, bisectriz de ∠AOB con tan 2α = 4/3 y pendiente tan α = 1/2 (clave): la tangente del ángulo mitad")
# MEXT 2015 · Sección 1 · Pregunta 2: cos θ = √(1/2 + 1/(2√2)) = cos(π/8), sin θ = −sin(π/8) ⇒ θ = 15π/8 y 2θ = 15π/4
c_ = sp.sqrt(sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2)))
s_ = -sp.sqrt(sp.Rational(1, 2) - 1 / (2 * sp.sqrt(2)))
th15 = 2 * sp.pi - sp.pi / 8
V.ok(abs(float(c_ - sp.cos(sp.pi / 8))) < 1e-12 and abs(float(s_ + sp.sin(sp.pi / 8))) < 1e-12
     and abs(float(sp.cos(th15) - c_)) < 1e-12 and abs(float(sp.sin(th15) - s_)) < 1e-12
     and 2 * th15 == sp.Rational(15, 4) * sp.pi
     and r"\dfrac{15}{4}" in filas["B2015-1-2"]["respuesta_oficial"],
     "cita: MEXT 2015 · Sección 1 · Pregunta 2, el ángulo π/8 oculto en los radicales (cos θ = cos π/8) y 2θ = (15/4)π (clave)")
# MEXT 2006 · Sección 3 (tan θ entre tangentes, pendientes 6p² y 3p²/2) y MEXT 2010 · Problema 5 (tangente de la suma)
pp_ = sp.symbols("pp_", positive=True)
tan_06 = sp.simplify((6 * pp_**2 - sp.Rational(3, 2) * pp_**2) / (1 + 6 * pp_**2 * sp.Rational(3, 2) * pp_**2))
V.ok(sp.simplify(tan_06 - 9 * pp_**2 / (2 * (9 * pp_**4 + 1))) == 0
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in filas["B2006-3"]["respuesta_oficial"]
     and "maximum value of \\(\\tan \\theta\\)" in filas["B2006-3"]["enunciado"],
     "cita: MEXT 2006 · Sección 3, tan θ entre dos tangentes de pendientes 6p² y 3p²/2 es 9p²/(2(9p⁴ + 1)) (clave) y después se maximiza")
tt = sp.symbols("tt", real=True)
tan_ab = sp.simplify((2 / (1 - tt) + 1 / (1 + tt)) / (1 - 2 / ((1 - tt) * (1 + tt))))
V.ok(sp.simplify(-tan_ab - (tt + 3) / (tt**2 + 1)) == 0
     and r"\dfrac{t+3}{t^2+1}" in filas["B2010-5"]["respuesta_oficial"],
     "cita: MEXT 2010 · Problema 5, tan θ = −tan(α + β) = (t + 3)/(t² + 1) con la tangente de la suma (clave)")

# Trampa: si se toma +m₁² en el denominador, 2(2 − √3)/(1 + 7 − 4√3) = 1/2
V.ok(sp.simplify((2 * m1) / (1 + m1**2) - sp.Rational(1, 2)) == 0
     and sp.simplify(1 + m1**2 - 4 * (2 - sp.sqrt(3))) == 0,
     "trampa: si se toma +m₁² en el denominador, 1 + m₁² = 8 − 4√3 = 4(2 − √3) y 2(2 − √3)/(1 + m₁²) = 1/2")
# Trampa, «π/12»: la inclinación de una sola recta es π/12 y el ángulo pedido es 2·π/12
V.ok(sp.simplify(sp.tan(sp.pi / 12) - m1) == 0 and 2 * (sp.pi / 12) == theta_sol and theta_sol != sp.pi / 12,
     "trampa: π/12 es la inclinación de una sola recta (tan π/12 = 2 − √3); el ángulo entre las dos es 2·π/12 = π/6")
def agudo_ang(ma, mb):
    ua, ub = sp.Matrix([1, ma]), sp.Matrix([1, mb])
    return sp.acos(sp.Abs(ua.dot(ub)) / (ua.norm() * ub.norm()))


# Comprobación de 5 s (1): con pendientes de signo opuesto m₁m₂ < 0, luego 1 + m₁m₂ < 1; el 8 − 4√3 ≈ 1.07 del razonamiento erróneo es > 1
den_err = sp.simplify(1 + m1**2)
V.ok(m1 > 0 > m2 and m1 * m2 < 0 and 1 + m1 * m2 < 1
     and sp.simplify(den_err - (8 - 4 * sp.sqrt(3))) == 0 and abs(float(den_err) - 1.07) < 0.005 and den_err > 1
     and 0 < sp.simplify(1 + m1 * m2) < 1,
     "trampa, comprobación (1): m₁m₂ < 0 ⇒ 1 + m₁m₂ < 1, pero el denominador erróneo 8 − 4√3 ≈ 1.07 es > 1 (el correcto, 4√3 − 6 ≈ 0.93, es < 1)")
# Comprobación de 5 s (1 bis): tan θ = 1/2 no es la tangente de ningún ángulo notable (múltiplos de π/12 en (0, π/2), con π/8 y π/10 de ejemplo);
# arctan(1/2) ≈ 26.565° no es múltiplo de 15°
_notables = [sp.tan(k_ * sp.pi / 12) for k_ in range(1, 6)] + [sp.tan(sp.pi / 8), sp.tan(sp.pi / 10), sp.tan(sp.pi / 5)]
V.ok(all(sp.simplify(t_ - sp.Rational(1, 2)) != 0 and abs(float(t_) - 0.5) > 1e-6 for t_ in _notables)
     and abs(float(sp.deg(sp.atan(sp.Rational(1, 2)))) - 26.565) < 0.001 and float(sp.deg(sp.atan(sp.Rational(1, 2)))) % 15 > 1,
     "trampa, comprobación (alarma): ningún ángulo notable (kπ/12, π/8, π/10, π/5) tiene tangente 1/2; arctan(1/2) ≈ 26.565° no es múltiplo de 15° (señal de alarma, no prueba)")
# Comprobación de 5 s (2): las rectas quedan a ambos lados del eje x y el ángulo entre ellas es la suma de los dos ángulos con el eje
al_1, al_2 = sp.atan(m1), sp.atan(-m2)          # ángulos de cada recta con el eje x (m₁ > 0 arriba, m₂ < 0 abajo)
V.ok(al_1 == sp.pi / 12 and al_2 == sp.pi / 12 and al_1 + al_2 == theta_sol
     and abs(float(agudo_ang(m1, m2) - (al_1 + al_2))) < 1e-12 and theta_sol != sp.pi / 12,
     "trampa, comprobación (2): las rectas están a ambos lados del eje x, forman π/12 con él cada una y el ángulo entre ellas es la suma, π/6; π/12 queda descartado")

# Lo que te llevas, regla 3: y = ±mx, tan α = m; ángulo agudo 2α si m < 1 y π − 2α si m > 1; m = 1: perpendiculares
def agudo(ma, mb):
    ua, ub = sp.Matrix([1, ma]), sp.Matrix([1, mb])
    return sp.acos(sp.Abs(ua.dot(ub)) / (ua.norm() * ub.norm()))


regla3 = True
for mm in (sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(3, 4), 2, 3, 4):
    al_ = sp.atan(mm)
    esperado = 2 * al_ if mm < 1 else sp.pi - 2 * al_
    regla3 = regla3 and abs(float(agudo(mm, -mm) - esperado)) < 1e-12
V.ok(regla3 and agudo(1, -1) == sp.pi / 2 and sp.Matrix([1, 1]).dot(sp.Matrix([1, -1])) == 0,
     "regla 3: para y = ±mx con tan α = m, el ángulo agudo es 2α (m < 1) o π − 2α (m > 1); con m = 1 son perpendiculares (m = 1/2, 1/3, 3/4, 2, 3, 4)")

# =============================================================================================
# 3. Prácticas (practica.tex) y respuestas (respuestas.tex)
# =============================================================================================
# Gemela: y = (√2 − 1)x e y = (1 − √2)x -> θ = π/4 (pendientes opuestas, como el oficial)
mg1 = sp.sqrt(2) - 1
mg2 = 1 - sp.sqrt(2)
V.ok(sp.simplify(mg1 + mg2) == 0 and sp.expand(mg1**2) == 3 - 2 * sp.sqrt(2)
     and sp.simplify(mg1 - mg2 - 2 * (sp.sqrt(2) - 1)) == 0
     and sp.simplify(1 + mg1 * mg2 - 2 * (sp.sqrt(2) - 1)) == 0 and 1 + mg1 * mg2 != 0,
     "gemela: m₂ = −m₁, m₁² = 3 − 2√2, m₁ − m₂ = 2(√2 − 1) y 1 + m₁m₂ = 1 − m₁² = 2(√2 − 1) ≠ 0",
     en=[("respuestas", "$m_1 = \\sqrt{2} - 1$, $m_2 = 1 - \\sqrt{2} = -m_1$"),
         ("respuestas", "$m_1 - m_2 = (\\sqrt{2} - 1)"),
         ("respuestas:gemela", "\\Ini{1 + m_1 m_2}")])
tg = sp.atan(sp.simplify(sp.Abs((mg1 - mg2) / (1 + mg1 * mg2))))
V.ok(tg == sp.pi / 4, "gemela: ángulo agudo π/4 (distinto del oficial π/6)",
     en=("respuestas", "Como $0 < \\theta < \\dfrac{\\pi}{2}$, se obtiene $\\theta = \\dfrac{\\pi}{4}$"))
V.confirmar("respuestas", "theta", tg)
# Comprobación de la gemela: π/8 es la inclinación de y = (√2 − 1)x, y 2·π/8 = π/4
V.ok(sp.simplify(sp.tan(sp.pi / 8) - (sp.sqrt(2) - 1)) == 0 and 2 * (sp.pi / 8) == tg and tg != sp.pi / 8
     and abs(float(agudo(mg1, mg2) - sp.pi / 4)) < 1e-12,
     "gemela, comprobación y «Si se obtuvo π/8»: tan(π/8) = √2 − 1 (inclinación de una sola recta) y el ángulo entre las dos es 2·π/8 = π/4")
# La gemela repite el esqueleto del oficial: pendientes opuestas ±tan(π/8) con ángulo agudo 2α (α < π/4)
V.ok(mg1 < 1 and sp.simplify(mg1 + mg2) == 0 and sp.simplify(sp.Abs(2 * mg1 / (1 - mg1**2)) - sp.tan(2 * sp.atan(mg1))) == 0,
     "gemela: mismo esqueleto que el oficial (pendientes opuestas, m₁ < 1, θ = 2α)")

# Variación: recta y = mx forma π/4 con y = 2x -> m = -3 o m = 1/3
sol_var = sp.solve(sp.Eq(((m - 2) / (1 + 2 * m))**2, 1), m)
V.ok(set(sol_var) == {-3, sp.Rational(1, 3)}, "variación: |(m − 2)/(1 + 2m)| = 1 ⇔ m ∈ {−3, 1/3}",
     en=[("respuestas", "Si $1 + 2m = 0$"),
         ("respuestas", "\\tan\\dfrac{\\pi}{4} = 1"),
         ("respuestas", "Caso 1:"),
         ("respuestas", "Caso 2:")])
V.ok((-3) * sp.Rational(1, 3) == -1, "variación: (−3)(1/3) = −1, rectas perpendiculares")

# Transferencia: tangentes a y = x² en x = 2 y x = −2 -> tan θ = 8/15
x0 = sp.symbols("x0", real=True)
pend = sp.diff(x0**2, x0)
V.ok(pend.subs(x0, 2) == 4 and pend.subs(x0, -2) == -4,
     "transferencia: y' = 2x, pendientes 4 (abscisa 2) y −4 (abscisa −2)",
     en=("respuestas", "$y' = 2x$"))
tth_tr = sp.Abs(sp.Rational(4 - (-4), 1 + 4 * (-4)))
V.confirmar("respuestas", "tth", tth_tr)
V.ok(tth_tr == sp.Rational(8, 15) and 4 - (-4) == 8 and 1 + 4 * (-4) == -15,
     "transferencia: m₁ − m₂ = 8, 1 + m₁m₂ = −15 y tan θ = |8/(−15)| = 8/15",
     en=[("respuestas", "$m_1 - m_2 = 8$"), ("respuestas:transferencia", "\\Ini{\\tan\\theta}")])
# Comprobación por simetría: tan α = 4 > 1 ⇒ θ = π − 2α y tan θ = −tan 2α = −8/(1 − 16) = 8/15 (ángulo calculado con vectores)
al_t = sp.atan(4)
V.ok(abs(float(-sp.tan(2 * al_t) - sp.Rational(8, 15))) < 1e-12 and -sp.Rational(2 * 4, 1 - 16) == sp.Rational(8, 15)
     and abs(float(agudo(4, -4) - (sp.pi - 2 * al_t))) < 1e-12
     and abs(float(sp.tan(agudo(4, -4)) - sp.Rational(8, 15))) < 1e-12,
     "transferencia, comprobación: θ = π − 2 arctan 4 y tan θ = −tan(2α) = −2·4/(1 − 16) = 8/15 (ángulo calculado con los vectores directores)",
     en=("respuestas", "Comprobación con la simetría"))
# «Si se obtuvo −8/15»: sin el valor absoluto sale la tangente del suplemento obtuso π − θ
th_tr = sp.atan(tth_tr)
V.ok(sp.simplify(sp.tan(sp.pi - th_tr) + sp.Rational(8, 15)) == 0 and th_tr < sp.pi / 2 < sp.pi - th_tr,
     "transferencia, «Si se obtuvo −8/15»: tan(π − θ) = −8/15 es la tangente del suplemento obtuso de θ")

# Sin repetir respuestas oficiales (de TRI.* y de todo el corpus donde la respuesta es un valor aislado)
oficiales_tri = {
    sp.sqrt(2), sp.sqrt(2) / 4, sp.Integer(2), sp.pi / 3, sp.Rational(40, 9),
    sp.Rational(15, 4), sp.pi / 6, sp.Rational(1, 6), sp.Rational(11, 6),
    -sp.pi / 12, -5 * sp.pi / 12, sp.Integer(-1), sp.Rational(1, 2), sp.Integer(6),
    sp.sqrt(3), sp.sqrt(3) / 2,
}
V.ok({tg, -3, sp.Rational(1, 3), tth_tr}.isdisjoint(oficiales_tri),
     "ninguna práctica repite la respuesta de un oficial de trigonometría")
claves = " ".join(f["respuesta_oficial"] for f in filas.values())
V.ok(r"\dfrac{8}{15}" not in claves and r"\frac{8}{15}" not in claves and "8/15" not in claves,
     "la respuesta 8/15 de la transferencia no aparece en la clave de ningún oficial del corpus")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e intención (e)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

r3 = sp.sqrt(3)
cz = lambda e: abs(sp.N(e, 40)) < sp.Float(10)**-30  # noqa: E731  (cero numérico con 40 cifras)
tan_ent = lambda ma, mb: sp.tan(agudo(ma, mb))  # noqa: E731  (tangente del ángulo agudo calculado con los vectores directores)

# La gemela conserva la propiedad del oficial (ESTANDAR §4.5): pendiente = tangente de un ángulo notable y rectas simétricas ±m
V.ok(sp.simplify(sp.tan(sp.pi / 8) - (sp.sqrt(2) - 1)) == 0 and sp.simplify(mg1 + mg2) == 0 and mg1 == sp.sqrt(2) - 1
     and sp.simplify(sp.tan(2 * sp.pi / 8) - 1) == 0,
     "gemela: conserva la propiedad del oficial, m = √2 − 1 = tan(π/8) con ángulo notable, y rectas simétricas ±m (θ = 2·π/8 = π/4)")

# ---------------------------------------------------------------------------------------------
# Combinada: pendientes = raíces de m² − 8m + c (CUA.VIETA con TRI.ANGREC)
# ---------------------------------------------------------------------------------------------
def combinada(c):
    r = sorted(sp.solve(m**2 - 8 * m + c, m), key=lambda z: float(z))
    return r, sp.Poly(m**2 - 8 * m + c, m).all_coeffs()


ra, coef_a = combinada(9)
rb, coef_b = combinada(-3)
V.ok(coef_a == [1, -8, 9] and ra == [4 - sp.sqrt(7), 4 + sp.sqrt(7)] and sp.simplify(ra[0] + ra[1] - 8) == 0 and sp.expand(ra[0] * ra[1]) == 9
     and -coef_a[1] / coef_a[0] == 8 and coef_a[2] / coef_a[0] == 9,
     "combinada (1): m² − 8m + 9 = 0 tiene raíces reales 4 ± √7, con suma −b/a = 8 y producto c/a = 9",
     en=("respuestas:combinada", r"(1) Por las relaciones de Vieta"))
a1, b1 = V.simbolos("a1 b1")
V.ok(sp.expand((a1 - b1)**2 - ((a1 + b1)**2 - 4 * a1 * b1)) == 0 and 8**2 - 4 * 9 == 28 and 64 - 36 == 28
     and sp.sqrt(28) == 2 * sp.sqrt(7) and sp.simplify((ra[1] - ra[0])**2 - 28) == 0,
     "combinada (1): (m₁ − m₂)² = (m₁ + m₂)² − 4m₁m₂ = 64 − 36 = 28 y |m₁ − m₂| = √28 = 2√7",
     en=("respuestas:combinada", r"(m_1 - m_2)^2 = (m_1 + m_2)^2 - 4m_1m_2 = 64 - 36"))
V.ok(1 + 9 == 10 and sp.simplify(1 + ra[0] * ra[1] - 10) == 0 and 10 != 0,
     "combinada (1): 1 + m₁m₂ = 1 + 9 = 10 ≠ 0",
     en=("respuestas:combinada", r"1 + m_1m_2 = 1 + 9 = 10"))
tt1 = sp.simplify(sp.Abs((ra[0] - ra[1]) / (1 + ra[0] * ra[1])))
V.ok(sp.simplify(sp.Rational(2, 1) * sp.sqrt(7) / 10 - sp.sqrt(7) / 5) == 0 and tt1 == sp.sqrt(7) / 5 and cz(tan_ent(ra[0], ra[1]) - sp.sqrt(7) / 5),
     "combinada (1): tan θ = |m₁ − m₂|/|1 + m₁m₂| = 2√7/10 = √7/5, también con el ángulo calculado por los vectores directores (1, m₁) y (1, m₂)",
     en=("respuestas:combinada", r"\Ini{\tan\theta}{= \left|\dfrac{m_1 - m_2}{1 + m_1m_2}\right| = \dfrac{2\sqrt{7}}{10}}"))
V.confirmar("respuestas:combinada", "tt1", tt1)
V.ok(ra == [4 - sp.sqrt(7), 4 + sp.sqrt(7)] and sp.expand((4 + sp.sqrt(7)) * (4 - sp.sqrt(7))) == 9 and 16 - 7 == 9
     and sp.simplify((4 + sp.sqrt(7)) - (4 - sp.sqrt(7)) - 2 * sp.sqrt(7)) == 0 and 64 - 36 == 28,
     "combinada (1), comprobación: raíces 4 ± √7 (D = 64 − 36 = 28), producto 16 − 7 = 9 y diferencia 2√7",
     en=("respuestas:combinada", r"Comprobación: las raíces son $m = 4 \pm \sqrt{7}$"))
V.ok(coef_b == [1, -8, -3] and rb == [4 - sp.sqrt(19), 4 + sp.sqrt(19)] and sp.simplify(rb[0] + rb[1] - 8) == 0 and sp.expand(rb[0] * rb[1]) == -3,
     "combinada (2): m² − 8m − 3 = 0 tiene raíces reales 4 ± √19, con suma 8 y producto −3",
     en=("respuestas:combinada", r"(2) Con $m^2 - 8m - 3 = 0$"))
V.ok(64 + 12 == 76 and sp.sqrt(76) == 2 * sp.sqrt(19) and 76 == 4 * 19 and sp.simplify((rb[1] - rb[0])**2 - 76) == 0
     and 8**2 - 4 * (-3) == 76,
     "combinada (2): (m₁ − m₂)² = 64 + 12 = 76 y |m₁ − m₂| = 2√19",
     en=("respuestas:combinada", r"(m_1 - m_2)^2 = 64 + 12 = 76"))
V.ok(1 - 3 == -2 and sp.simplify(1 + rb[0] * rb[1] + 2) == 0 and 1 + rb[0] * rb[1] < 0,
     "combinada (2): 1 + m₁m₂ = 1 − 3 = −2 < 0",
     en=("respuestas:combinada", r"1 + m_1m_2 = 1 - 3 = -2"))
tt2 = sp.simplify(sp.Abs((rb[0] - rb[1]) / (1 + rb[0] * rb[1])))
V.ok(tt2 == sp.sqrt(19) and sp.Abs(2 * sp.sqrt(19) / (-2)) == sp.sqrt(19) and cz(tan_ent(rb[0], rb[1]) - sp.sqrt(19)),
     "combinada (2): tan θ = |2√19/(−2)| = √19, también con el ángulo calculado por los vectores directores",
     en=("respuestas:combinada", r"\Ini{\tan\theta}{= \left|\dfrac{2\sqrt{19}}{-2}\right|"))
V.confirmar("respuestas:combinada", "tt2", tt2)
V.ok(rb == [4 - sp.sqrt(19), 4 + sp.sqrt(19)] and 16 - 19 == -3 and sp.expand((4 + sp.sqrt(19)) * (4 - sp.sqrt(19))) == -3
     and sp.simplify((4 + sp.sqrt(19)) - (4 - sp.sqrt(19)) - 2 * sp.sqrt(19)) == 0 and 64 + 12 == 76,
     "combinada (2), comprobación: raíces 4 ± √19 (D = 64 + 12 = 76), producto 16 − 19 = −3 y diferencia 2√19",
     en=("respuestas:combinada", r"Comprobación: las raíces son $m = 4 \pm \sqrt{19}$"))
V.ok(sp.Rational(2, 1) * sp.sqrt(7) / 8 == sp.sqrt(7) / 4 and sp.sqrt(7) / 4 != sp.sqrt(7) / 5 and 1 + 9 != 8
     and cz(sp.tan(sp.pi - sp.atan(sp.sqrt(19))) + sp.sqrt(19)) and sp.atan(sp.sqrt(19)) < sp.pi / 2 < sp.pi - sp.atan(sp.sqrt(19)),
     "combinada, «Si se obtuvo»: √7/4 = 2√7/8 resulta de dividir entre la suma 8 en lugar de 1 + 9 = 10; −√19 = tan(π − θ), la tangente del ángulo obtuso")
V.ok(all(not clave_de_algun_oficial(v) for v in (sp.sqrt(7) / 5, sp.sqrt(19))),
     "combinada: sus respuestas √7/5 y √19 no son la clave de ningún oficial")

# ---------------------------------------------------------------------------------------------
# Números con intención: pendientes que son tangentes de ángulos notables
# ---------------------------------------------------------------------------------------------
tabla_tan = {sp.nsimplify(sp.tan(k * sp.pi / 12)) for k in range(1, 6)}      # tangentes de kπ/12 con 0 < k < 6
V.ok(sp.simplify(sp.tan(sp.pi / 12) - (2 - r3)) == 0 and sp.simplify(sp.tan(5 * sp.pi / 12) - (2 + r3)) == 0
     and sp.simplify(sp.tan(sp.pi / 3) - r3) == 0 and sp.expand((2 - r3) * (2 + r3)) == 1
     and {2 - r3, r3, 2 + r3} <= tabla_tan
     and sp.Rational(3, 10) not in tabla_tan and all(abs(float(sp.Rational(3, 10)) - float(v)) > 0.02 for v in tabla_tan)
     and all(abs(float(sp.Rational(60, 91)) - float(v)) > 0.02 for v in tabla_tan),
     "intención: propiedad y contraejemplo; 2 − √3, √3 y 2 + √3 son tan(π/12), tan(π/3) y tan(5π/12), y 3/10 y 60/91 no son tangentes de ningún múltiplo de π/12")
V.ok(sp.simplify(sp.tan(sp.pi / 12) - (2 - r3)) == 0 and sp.simplify(sp.tan(sp.pi / 3) - r3) == 0,
     "intención (1): m₁ = 2 − √3 = tan(π/12) y m₂ = √3 = tan(π/3)",
     en=("respuestas:intencion", r"(1) \M{m_1 = 2 - \sqrt{3} = \tan\dfrac{\pi}{12}"))
mi1, mi2 = 2 - r3, r3
V.ok(sp.simplify(mi2 - mi1 - (2 * r3 - 2)) == 0 and sp.simplify(r3 - (2 - r3) - (2 * r3 - 2)) == 0,
     "intención (1): m₂ − m₁ = √3 − (2 − √3) = 2√3 − 2",
     en=("respuestas:intencion", r"\Ini{m_2 - m_1}{= \sqrt{3} - (2 - \sqrt{3})"))
V.ok(sp.simplify(1 + mi1 * mi2 - (2 * r3 - 2)) == 0 and sp.expand(1 + r3 * (2 - r3)) == 2 * r3 - 2 and r3 * r3 == 3 and 2 * r3 - 2 != 0,
     "intención (1): 1 + m₁m₂ = 1 + √3(2 − √3) = 1 + 2√3 − 3 = 2√3 − 2 ≠ 0",
     en=("respuestas:intencion", r"\Ini{1 + m_1m_2}{= 1 + \sqrt{3}(2 - \sqrt{3})"))
V.ok(sp.simplify(sp.Abs((mi2 - mi1) / (1 + mi1 * mi2)) - 1) == 0 and cz(tan_ent(mi1, mi2) - 1),
     "intención (1): tan θ = |(m₂ − m₁)/(1 + m₁m₂)| = (2√3 − 2)/(2√3 − 2) = 1, también con los vectores directores",
     en=("respuestas:intencion", r"\Ini{\tan\theta}{= \left|\dfrac{m_2 - m_1}{1 + m_1m_2}\right| = \dfrac{2\sqrt{3} - 2}{2\sqrt{3} - 2} = 1}"))
V.ok(cz(agudo(mi1, mi2) - sp.pi / 4) and sp.pi / 4 == sp.pi / 3 - sp.pi / 12 and 0 < sp.pi / 4 < sp.pi / 2,
     "intención (1): θ = π/4 = π/3 − π/12 (diferencia de las inclinaciones), notable",
     en=("respuestas:intencion", r"Como $\tan\theta = 1$ y $\theta$ es agudo"))
mj2 = -(2 + r3)
V.ok(sp.expand(mi1 * mj2) == -1 and sp.expand((2 - r3) * (2 + r3)) == 1 and 4 - 3 == 1,
     "intención (2): m₁m₂ = −(2 − √3)(2 + √3) = −(4 − 3) = −1",
     en=("respuestas:intencion", r"(2) \M{m_1 m_2 = -(2 - \sqrt{3})(2 + \sqrt{3})"))
V.ok(sp.simplify(1 + mi1 * mj2) == 0 and cz(agudo(mi1, mj2) - sp.pi / 2),
     "intención (2): 1 + m₁m₂ = 0, las rectas son perpendiculares (ángulo por vectores π/2) y θ = π/2, notable",
     en=("respuestas:intencion", r"Entonces $1 + m_1 m_2 = 0$"))
V.ok(sp.simplify(sp.tan(7 * sp.pi / 12) - mj2) == 0 and sp.pi - 5 * sp.pi / 12 == 7 * sp.pi / 12
     and 7 * sp.pi / 12 - sp.pi / 12 == sp.pi / 2 and sp.simplify(sp.tan(sp.pi / 12) - mi1) == 0 and 7 * sp.pi / 12 < sp.pi,
     "intención (2), comprobación: las inclinaciones son π/12 y π − 5π/12 = 7π/12 (tan 7π/12 = −(2 + √3)) y su diferencia vale π/2",
     en=("respuestas:intencion", r"Comprobación: las inclinaciones son"))
ma3 = sp.Rational(3, 10)
tt3 = sp.Abs((ma3 - (-ma3)) / (1 + ma3 * (-ma3)))
V.ok(tt3 == sp.Rational(60, 91) and sp.Rational(6, 10) / (1 - sp.Rational(9, 100)) == sp.Rational(60, 91)
     and sp.Rational(6, 10) * sp.Rational(100, 91) == sp.Rational(60, 91) and cz(tan_ent(ma3, -ma3) - sp.Rational(60, 91)),
     "intención (3): tan θ = (6/10)/(1 − 9/100) = 60/91, también con los vectores directores",
     en=("respuestas:intencion", r"(3) \M{\tan\theta"))
V.confirmar("respuestas:intencion", "tt3", tt3)
V.ok(abs(float(sp.Rational(60, 91)) - 0.659) < 0.0005
     and [round(float(v), 3) for v in sorted(tabla_tan, key=float)] == [0.268, 0.577, 1.0, 1.732, 3.732]
     and all(abs(float(sp.Rational(60, 91)) - float(v)) > 0.02 for v in tabla_tan) and sp.Rational(60, 91) not in tabla_tan,
     "intención (3): 60/91 ≈ 0.659 no coincide con tan(kπ/12) = 0.268, 0.577, 1, 1.732, 3.732 (k = 1, …, 5)",
     en=("respuestas:intencion", r"$\frac{60}{91} \approx 0.659$ no es la tangente de ningún múltiplo"))
th3 = sp.atan(sp.Rational(60, 91))
V.ok(cz(th3 - agudo(ma3, -ma3)) and cz(th3 - 2 * sp.atan(ma3)) and abs(float(th3) - 0.583) < 0.0005
     and abs(float(sp.deg(th3)) - 33.4) < 0.05 and 0 < th3 < sp.pi / 2,
     "intención (3): θ = arctan(60/91) = 2·arctan(3/10) ≈ 0.583 rad ≈ 33.4° (agudo)",
     en=("respuestas:intencion", r"\M{\theta = \arctan\dfrac{60}{91} \approx 0.583}"))
V.ok(sp.simplify(1 + mi1 * mj2) == 0 and sp.simplify(mi1 - mj2 - 4) == 0 and cz(agudo(mi1, mj2) - sp.pi / 2),
     "intención (2), «Si se obtuvo no existe»: con numerador m₁ − m₂ = 4 ≠ 0 y denominador 0, tan θ no está definida porque θ = π/2")
V.ok(all(not clave_de_algun_oficial(v) for v in (sp.pi / 4, sp.pi / 2, sp.Rational(60, 91))),
     "intención: sus respuestas π/4, π/2 y 60/91 no son la clave de ningún oficial")
# Criterio de «notable» unificado con B2015-1-2 y B2023-1-3: múltiplo de π/6 o de π/4 (π/12 y 5π/12 no lo son)
es_notable = lambda a_: (a_ / (sp.pi / 6)).is_integer or (a_ / (sp.pi / 4)).is_integer  # noqa: E731
V.ok(es_notable(sp.pi / 4) and es_notable(sp.pi / 2) and es_notable(sp.pi / 3)
     and not es_notable(sp.pi / 12) and not es_notable(5 * sp.pi / 12)
     and sp.pi / 12 == sp.pi / 3 - sp.pi / 4 and 5 * sp.pi / 12 == sp.pi / 4 + sp.pi / 6
     and [k_ for k_ in range(6) if es_notable(k_ * sp.pi / 12)] == [0, 2, 3, 4],
     "intención: con «notable» = múltiplo de π/6 o de π/4, π/4 y π/2 son notables; π/12 = π/3 − π/4 y 5π/12 = π/4 + π/6 no lo son "
     "(entre los kπ/12 con 0 ≤ k ≤ 5, los notables son k = 0, 2, 3, 4)")
V.ok(cz(agudo(mi1, mj2) - sp.pi / 2) and 0 < sp.pi / 2 <= sp.pi / 2 and 0 < sp.pi / 4 <= sp.pi / 2 and 0 < th3 <= sp.pi / 2,
     "intención: el enunciado pide 0 < θ ≤ π/2, que admite el ángulo recto de (2); (1) y (3) son agudos")

V.fin()
