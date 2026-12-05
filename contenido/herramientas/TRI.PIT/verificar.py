"""Verificación de la Herramienta «Identidad pitagórica y suma de seno y coseno» (TRI.PIT).

Comprueba la identidad pitagórica, sus cocientes por cos²θ y sin²θ (con las hipótesis
sin θ ≠ 0 y cos θ ≠ 0), las fórmulas de (sin θ ± cos θ)², la suma de cuadrados igual a 2 y
sus cotas, la comprobación de existencia por el discriminante, los límites de «Cuándo no
sirve» (signo de sin θ ± cos θ, extremos de sin x + cos x), las citas a otros oficiales
contra datos/problemas.csv y las coordenadas y signos por cuadrante de figuras/herramienta.tex.

Uso:  python contenido/herramientas/TRI.PIT/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
th, = V.simbolos("theta")
R = sp.Rational

# =============================================================================================
# 1. Identidades de la demostración
# =============================================================================================
s, c, t = sp.sin(th), sp.cos(th), sp.tan(th)
V.igual(sp.trigsimp(s**2 + c**2), 1,
        "identidad pitagórica: sin²θ + cos²θ = 1",
        en=("herramienta", "El punto $\\mathrm{P}(\\cos\\theta, \\sin\\theta)$"))
V.igual(sp.trigsimp(s**2 / c**2 + 1 - 1 / c**2), 0,
        "división entre cos²θ (cos θ ≠ 0): tan²θ + 1 = 1/cos²θ",
        en=("herramienta", "\\dfrac{\\sin^2\\theta}{\\cos^2\\theta} + 1 = \\dfrac{1}{\\cos^2\\theta}"))
V.ok(sp.trigsimp(1 + c**2 / s**2 - 1 / s**2) == 0
     and sp.trigsimp(c**2 / s**2 - 1 / t**2) == 0,
     "división entre sin²θ (sin θ ≠ 0): 1 + cos²θ/sin²θ = 1/sin²θ; con cos θ ≠ 0, cos²θ/sin²θ = 1/tan²θ",
     en=("herramienta", "Si $\\sin\\theta \\neq 0$, dividimos entre $\\sin^2\\theta$"))
V.igual(sp.trigsimp((s + c)**2 - (1 + 2 * s * c)), 0,
        "(sin θ + cos θ)² = 1 + 2 sin θ cos θ",
        en=[("herramienta", "\\Ini{(\\sin\\theta + \\cos\\theta)^2}"),
            ("herramienta", "\\Sig{= 1 + 2\\sin\\theta\\cos\\theta}")])
V.igual(sp.trigsimp((s - c)**2 - (1 - 2 * s * c)), 0,
        "(sin θ − cos θ)² = 1 − 2 sin θ cos θ",
        en=[("herramienta", "\\Ini{(\\sin\\theta - \\cos\\theta)^2}"),
            ("herramienta", "\\Sig{= 1 - 2\\sin\\theta\\cos\\theta}")])
V.ok(sp.trigsimp(((s + c)**2 - 1) / 2 - s * c) == 0
     and sp.trigsimp((1 - (s - c)**2) / 2 - s * c) == 0,
     "«Cuándo sirve» (2): sin θ cos θ = ((sin θ + cos θ)² − 1)/2 = (1 − (sin θ − cos θ)²)/2")

# Cotas: los dos cuadrados son no negativos y su suma es 2
muestras = [R(k, 12) * sp.pi for k in range(24)]
V.ok(sp.trigsimp((s + c)**2 + (s - c)**2 - 2) == 0
     and all(abs(float((s * c).subs(th, a))) <= 0.5 + 1e-12
             and abs(float((s + c).subs(th, a))) <= float(sp.sqrt(2)) + 1e-12
             and abs(float((s - c).subs(th, a))) <= float(sp.sqrt(2)) + 1e-12
             for a in muestras)
     and sp.simplify(sp.sin(sp.pi / 4) + sp.cos(sp.pi / 4) - sp.sqrt(2)) == 0
     and sp.simplify(sp.sin(sp.pi / 4) * sp.cos(sp.pi / 4) - R(1, 2)) == 0,
     "(sin θ + cos θ)² + (sin θ − cos θ)² = 2; |sin θ ± cos θ| ≤ √2 y |sin θ cos θ| ≤ 1/2 (se alcanzan en π/4)",
     en=("herramienta", "Sumando las dos igualdades, $(\\sin\\theta + \\cos\\theta)^2 + (\\sin\\theta - \\cos\\theta)^2 = 2$"))

# =============================================================================================
# 2. «Cuándo sirve», punto 2: existencia con Vieta, x² − s x + p = 0 con s² = 1 + 2p
# =============================================================================================
S_, P_ = V.simbolos("S P")
disc = sp.expand((S_**2 - 4 * P_).subs(P_, (S_**2 - 1) / 2))
V.ok(sp.simplify(disc - (2 - S_**2)) == 0
     # con raíces reales x1, x2 la suma de cuadrados es s² − 2p = 1 (punto de la circunferencia unitaria)
     and sp.simplify((S_**2 - 2 * P_).subs(P_, (S_**2 - 1) / 2) - 1) == 0
     # s = 3/√2 > √2: D < 0 (raíces complejas); s = √3/√2 ≤ √2: D > 0
     and sp.simplify(disc.subs(S_, 3 / sp.sqrt(2)) + R(5, 2)) == 0
     and sp.simplify(disc.subs(S_, sp.sqrt(3) / sp.sqrt(2)) - R(1, 2)) == 0
     and sp.solve(sp.Eq(disc, 0), S_) == [-sp.sqrt(2), sp.sqrt(2)],
     "con s² = 1 + 2p: D = s² − 4p = 2 − s²; D ≥ 0 ⇔ |s| ≤ √2, y entonces x₁² + x₂² = s² − 2p = 1")

# Hipótesis exacta para que el ángulo esté en [0, π/2]: además de D ≥ 0 hacen falta s > 0 y p ≥ 0.
# Contraejemplos con s² = 1 + 2p y raíces reales: s < 0 (raíces negativas, tercer cuadrante) y p < 0 (raíces de signos opuestos).
def raices_de(sv, pv):
    return sorted(sp.solve(sp.Symbol("z")**2 - sv * sp.Symbol("z") + pv, sp.Symbol("z")))


s_neg, p_pos = -sp.sqrt(3) / sp.sqrt(2), R(1, 4)            # s² = 3/2 = 1 + 2·1/4, s < 0
s_pos, p_neg = 1 / sp.sqrt(2), -R(1, 4)                      # s² = 1/2 = 1 + 2·(−1/4), p < 0
s_ok, p_ok = sp.sqrt(3) / sp.sqrt(2), R(1, 4)                # s > 0, p ≥ 0: primer cuadrante
r_neg, r_mix, r_ok = raices_de(s_neg, p_pos), raices_de(s_pos, p_neg), raices_de(s_ok, p_ok)
V.ok(all(sp.simplify(sv**2 - 1 - 2 * pv) == 0 and sp.simplify(sv**2 - 4 * pv) > 0
         for sv, pv in [(s_neg, p_pos), (s_pos, p_neg), (s_ok, p_ok)])
     and all(sp.simplify(r[0]**2 + r[1]**2 - 1) == 0 for r in (r_neg, r_mix, r_ok))
     and all(r < 0 for r in r_neg)                           # existe θ, pero en el tercer cuadrante
     and r_mix[0] < 0 < r_mix[1]                              # existe θ, pero en II o IV
     and all(0 < r < 1 for r in r_ok),
     "con s² = 1 + 2p y D > 0 siempre existe θ, pero solo está en [0, π/2] si además s > 0 y p ≥ 0 (contraejemplos s < 0 y p < 0)")

# =============================================================================================
# 3. «Cuándo no sirve»
# =============================================================================================
# (a) sin θ cos θ = 1/4 en (0, π/2): θ = π/12 o 5π/12, y (sin θ − cos θ)² = 1/2 con los dos signos
a1, a2 = sp.pi / 12, 5 * sp.pi / 12
raices_2t = sorted([sp.asin(R(1, 2)), sp.pi - sp.asin(R(1, 2))])  # 2θ con sin 2θ = 1/2 en (0, π)
V.ok([r / 2 for r in raices_2t] == [a1, a2]
     and all(sp.simplify(sp.sin(a) * sp.cos(a) - R(1, 4)) == 0 for a in (a1, a2))
     and all(sp.simplify((sp.sin(a) - sp.cos(a))**2 - R(1, 2)) == 0 for a in (a1, a2))
     and float(sp.sin(a1) - sp.cos(a1)) < 0 < float(sp.sin(a2) - sp.cos(a2)),
     "sin θ cos θ = 1/4 en (0, π/2) da θ = π/12 o 5π/12; (sin θ − cos θ)² = 1/2, diferencia negativa en π/12 y positiva en 5π/12")
# El cuadrante no fija el signo de sin θ − cos θ (I y III) ni el de sin θ + cos θ (II y IV)
def signo(expr, ang):
    return sp.sign(sp.N(expr.subs(th, ang)))

V.ok(signo(s - c, sp.pi / 6) == -1 and signo(s - c, sp.pi / 3) == 1          # cuadrante I: la diferencia cambia de signo
     and signo(s - c, 7 * sp.pi / 6) == 1 and signo(s - c, 4 * sp.pi / 3) == -1  # cuadrante III (en 5π/4 valdría 0: no es testigo)
     and signo(s + c, 2 * sp.pi / 3) == 1 and signo(s + c, 5 * sp.pi / 6) == -1  # cuadrante II: la suma cambia de signo
     and signo(s + c, 11 * sp.pi / 6) == 1 and signo(s + c, 5 * sp.pi / 3) == -1  # cuadrante IV (en 7π/4 la suma valdría 0)
     # y lo que el cuadrante sí fija: en I la suma es positiva, en III negativa, en II la diferencia positiva, en IV negativa
     and all(signo(s + c, a) == 1 for a in (sp.pi / 6, sp.pi / 3))
     and all(signo(s + c, a) == -1 for a in (7 * sp.pi / 6, 4 * sp.pi / 3))
     and all(signo(s - c, a) == 1 for a in (2 * sp.pi / 3, 5 * sp.pi / 6))
     and all(signo(s - c, a) == -1 for a in (11 * sp.pi / 6, 5 * sp.pi / 3)),
     "el cuadrante fija el signo de cada razón pero deja libre el de sin θ − cos θ (I y III) y el de sin θ + cos θ (II y IV); en los otros casos queda fijo")

# (b) extremos de sin x + cos x en |x| ≤ π/2 (MEXT 2019 · 1-(5)): elevar al cuadrado pierde el signo
x_, = V.simbolos("x")
f_ = sp.sin(x_) + sp.cos(x_)
malla = [sp.pi * k / 400 - sp.pi / 2 for k in range(401)]
V.ok(sp.trigsimp(f_**2 - (1 + sp.sin(2 * x_))) == 0
     and sp.simplify(f_ - sp.sqrt(2) * sp.sin(x_ + sp.pi / 4)) == 0
     # el mínimo de la suma es negativo (se alcanza en el extremo del intervalo), el del cuadrado es 0
     and min(float(f_.subs(x_, a)) for a in malla) < -0.99
     and min(float((f_**2).subs(x_, a)) for a in malla) < 1e-3,
     "(sin x + cos x)² = 1 + sin 2x pierde el signo: en |x| ≤ π/2 la suma tiene mínimo negativo y su cuadrado, 0")
V.ok(sp.trigsimp((s + c)**2 - (1 + sp.sin(2 * th))) == 0
     and sp.trigsimp((s - c)**2 - (1 - sp.sin(2 * th))) == 0
     and sp.trigsimp(s * c - sp.sin(2 * th) / 2) == 0,
     "(sin θ ± cos θ)² = 1 ± sin 2θ y sin θ cos θ = ½ sin 2θ")

# =============================================================================================
# 4. Citas de «Cuándo sirve» y «Cuándo no sirve» contra datos/problemas.csv
# =============================================================================================
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
e09 = r_csv["B2009-1-5"]
V.ok(r"\dfrac{1}{1 - \sin \theta} + \dfrac{1}{1 + \sin \theta}" in e09["enunciado"]
     and r"\tan \theta" in e09["enunciado"] and r"\sqrt{2}" in e09["clave"]
     and e09["subtema_cod"] == "TRI.PIT",
     "cita B2009-1-5: fracciones conjugadas 1 ± sin θ y se pide tan θ (TRI.PIT)")
e14 = r_csv["B2014-1-1"]
V.ok(r"\sin\theta" in e14["enunciado"] and r"\cos\theta" in e14["enunciado"]
     and "two solutions" in e14["enunciado"] and e14["subtema_cod"] == "TRI.PIT",
     "cita B2014-1-1: las dos raíces son sin θ y cos θ (Vieta, TRI.PIT)")
# B2006-2: razones de senos 1 : 2 : 2, α = π − 2β ⇒ cos β = 1/4 ⇒ sin β = √15/4 por la identidad pitagórica
e06 = r_csv["B2006-2"]
sb_, cb_ = sp.symbols("sb cb", positive=True)
# sin α = sin(π − 2β) = 2 sin β cos β y sin α : sin β = 1 : 2
cos_b = sp.solve(sp.Eq(2 * sb_ * cb_, sb_ / 2), cb_)
sin_b = sp.sqrt(1 - R(1, 4)**2)
V.ok(r"\sin \alpha : \sin \beta" in e06["enunciado"] and r"1 : 2 : 2" in e06["enunciado"]
     and r"\dfrac{5\sqrt{15}}{16}" in e06["clave"] and cos_b == [R(1, 4)]
     and sin_b == sp.sqrt(15) / 4
     and sp.simplify(R(1, 2) * (sin_b / 2 + sin_b + sin_b) - 5 * sp.sqrt(15) / 16) == 0,
     "cita B2006-2: con α = π − 2β, cos β = 1/4 y la identidad pitagórica da sin β = √15/4 (β agudo)")
e15 = r_csv["B2015-1-2"]
V.ok(r"\cos \theta = \sqrt" in e15["enunciado"] and r"\sin \theta = -\sqrt" in e15["enunciado"]
     and r"\dfrac{15}{4}" in e15["clave"],
     "cita B2015-1-2: cos θ > 0 y sin θ < 0 localizan el cuadrante de θ")
e19 = r_csv["B2019-1-5"]
V.ok(r"\sin x + \cos x" in e19["enunciado"] and "maximum" in e19["enunciado"]
     and "minimum" in e19["enunciado"] and e19["subtema_cod"] == "TRI.MAXMIN",
     "cita B2019-1-5: máximo y mínimo de sin x + cos x en un intervalo (TRI.MAXMIN)")
e24 = r_csv["B2024-1-3"]
V.ok(r"\sin x \cos x" in e24["enunciado"],
     "cita B2024-1-3: aparece el producto sin x cos x")

# =============================================================================================
# 5. Figura (figuras/herramienta.tex): θ = 36° y signos en los 4 cuadrantes
# =============================================================================================
ang = sp.pi / 5  # 36°
V.ok(abs(float(sp.cos(ang)) - 0.80902) < 1e-4 and abs(float(sp.sin(ang)) - 0.58779) < 1e-4
     and sp.simplify(sp.cos(ang)**2 + sp.sin(ang)**2 - 1) == 0,
     "figura: P(cos 36°, sin 36°) ≈ (0.80902, 0.58779) yace en x² + y² = 1")
# Signos en los 4 cuadrantes: I (+,+,+), II (+,-,-), III (-,-,+), IV (-,+,-)
cuad = [
    (sp.pi / 4, (1, 1, 1)),
    (3 * sp.pi / 4, (1, -1, -1)),
    (5 * sp.pi / 4, (-1, -1, 1)),
    (7 * sp.pi / 4, (-1, 1, -1)),
]
V.ok(all((sp.sign(sp.sin(a)), sp.sign(sp.cos(a)), sp.sign(sp.tan(a))) == sg for a, sg in cuad),
     "figura: signos de (sin, cos, tan) verificados en los 4 cuadrantes: I(+,+,+), II(+,-,-), III(-,-,+), IV(-,+,-)")

V.fin()
