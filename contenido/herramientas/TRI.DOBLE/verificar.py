"""Verificación de la Herramienta «Fórmulas del ángulo doble» (TRI.DOBLE)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
theta = V.simbolos("theta")[0]

# Identidades del seno y coseno del ángulo doble
V.ok(sp.trigsimp(sp.sin(2 * theta) - 2 * sp.sin(theta) * sp.cos(theta)) == 0,
     "sin(2θ) = 2 sin θ cos θ")
c1 = sp.cos(theta)**2 - sp.sin(theta)**2
c2 = 2 * sp.cos(theta)**2 - 1
c3 = 1 - 2 * sp.sin(theta)**2
V.ok(sp.trigsimp(sp.cos(2 * theta) - c1) == 0
     and sp.trigsimp(sp.cos(2 * theta) - c2) == 0
     and sp.trigsimp(sp.cos(2 * theta) - c3) == 0,
     "cos(2θ) = cos²θ − sin²θ = 2cos²θ − 1 = 1 − 2sin²θ")

# Tangente del ángulo doble e hipótesis cos θ ≠ 0, cos 2θ ≠ 0
V.ok(sp.trigsimp(sp.tan(2 * theta) - 2 * sp.tan(theta) / (1 - sp.tan(theta)**2)) == 0
     and sp.trigsimp(sp.cos(2 * theta) - sp.cos(theta)**2 * (1 - sp.tan(theta)**2)) == 0,
     "tan(2θ) = 2 tan θ / (1 − tan²θ) bajo cos θ ≠ 0, cos 2θ ≠ 0",
     en=("herramienta", "Con $\\cos\\theta \\neq 0$ y $\\cos 2\\theta \\neq 0$:"))

# Reducción de grado
V.ok(sp.trigsimp(sp.cos(theta)**2 - (1 + sp.cos(2 * theta)) / 2) == 0
     and sp.trigsimp(sp.sin(theta)**2 - (1 - sp.cos(2 * theta)) / 2) == 0,
     "reducción de grado: cos²θ = (1 + cos 2θ)/2 y sin²θ = (1 − cos 2θ)/2",
     en=("herramienta", "De $\\cos 2\\theta = 2\\cos^2\\theta - 1$ y $\\cos 2\\theta = 1 - 2\\sin^2\\theta$:"))

# Citas de «Cuándo sirve» contra datos/problemas.csv
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
e12 = r_csv["B2012-1-4"]["enunciado"]
V.ok(r"\cos 2x" in e12 and r"\cos x" in e12 and r"\sin" not in e12
     and r"\dfrac{\pi}{3}" in r_csv["B2012-1-4"]["clave"],
     "cita B2012-1-4: ecuación en cos 2x y cos x (clave π/3)")
e24 = r_csv["B2024-1-3"]["enunciado"]
V.ok(r"\sin x \cos x" in e24 and r"-\dfrac{\pi}{12}" in r_csv["B2024-1-3"]["clave"],
     "cita B2024-1-3: aparece el producto sin x cos x (clave −π/12, −5π/12)")
e15 = r_csv["B2015-1-2"]["enunciado"]
V.ok(r"\cos \theta = \sqrt{" in e15 and r"\sin \theta = -\sqrt{" in e15 and "2\\theta" in e15,
     "cita B2015-1-2: se dan cos θ y sin θ como raíces cuadradas y se pide 2θ")
# Elevar al cuadrado y pasar a cos 2θ en B2015-1-2: cos²θ − sin²θ = 1/√2
c2 = sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2))
s2 = sp.Rational(1, 2) - 1 / (2 * sp.sqrt(2))
V.ok(sp.simplify(c2 - s2 - sp.sqrt(2) / 2) == 0 and sp.simplify(c2 + s2 - 1) == 0,
     "B2015-1-2: al elevar al cuadrado, cos 2θ = cos²θ − sin²θ = √2/2")

# ---------------------------------------------------------------------------------------------
# Hipótesis de tan 2θ y «Cuándo no sirve»
# ---------------------------------------------------------------------------------------------
n = sp.Symbol("n", integer=True)
V.ok(sp.simplify(sp.cos(2 * (sp.pi / 4 + n * sp.pi / 2))) == 0
     and sp.simplify(sp.cos(2 * (-sp.pi / 4 + n * sp.pi))) == 0
     and sp.simplify(sp.cos(2 * (sp.pi / 4 + n * sp.pi))) == 0,
     "cos 2θ = 0 para θ = π/4 + nπ/2 (que contiene a θ = ±π/4 + nπ)")
V.ok(sp.simplify(sp.cos(2 * theta) - sp.cos(theta)**2 * (1 - sp.tan(theta)**2)) == 0,
     "con cos θ ≠ 0: cos 2θ = cos²θ (1 − tan²θ), de modo que cos 2θ ≠ 0 ⇔ tan²θ ≠ 1")
V.ok(sp.sin(2 * (sp.pi / 2)) == 0 and sp.tan(2 * (sp.pi / 2)) == 0 and sp.cos(sp.pi / 2) == 0
     and sp.cos(2 * (sp.pi / 4)) == 0,
     "cos θ = 0 (θ = π/2): tan 2θ = 0 existe aunque tan θ no; cos 2θ = 0 (θ = π/4): tan 2θ no existe")
V.ok(-sp.pi <= 2 * (-sp.pi / 2) and 2 * (sp.pi / 2) <= sp.pi,
     "al duplicar el ángulo se duplica el intervalo: −π/2 ≤ x ≤ π/2 da −π ≤ 2x ≤ π")
# cos θ y sin θ como √(1/2 ± c/2): al elevar al cuadrado, cos 2θ = ±c
c = V.simbolos("c")[0]
V.ok(sp.simplify(2 * (sp.Rational(1, 2) + c / 2) - 1 - c) == 0
     and sp.simplify(1 - 2 * (sp.Rational(1, 2) - c / 2) - c) == 0
     and sp.simplify(2 * (sp.Rational(1, 2) - c / 2) - 1 + c) == 0,
     "radicandos 1/2 ± c/2: 2cos²θ − 1 = c (con 1/2 + c/2), 1 − 2sin²θ = c (con 1/2 − c/2); con los radicandos cambiados, −c")

# sin 2x = sin x: se factoriza (sin x)(2 cos x − 1) = 0; dividir entre sin x pierde las soluciones de sin x = 0
xx = V.simbolos("xx")[0]
V.ok(sp.simplify(sp.sin(2 * xx) - sp.sin(xx) - sp.sin(xx) * (2 * sp.cos(xx) - 1)) == 0
     and sp.sin(0) == 0 and sp.sin(2 * 0) == sp.sin(0)
     and sp.solveset(sp.sin(2 * xx) - sp.sin(xx), xx, sp.Interval.Ropen(0, 2 * sp.pi))
         == sp.FiniteSet(0, sp.pi / 3, sp.pi, 5 * sp.pi / 3),
     "sin 2x = sin x ⇔ sin x (2 cos x − 1) = 0; dividir entre sin x pierde x = 0 y x = π en [0, 2π)")

# ---------------------------------------------------------------------------------------------
# Citas nuevas de «Cuándo sirve» contra datos/problemas.csv
# ---------------------------------------------------------------------------------------------
# B2014-1-1: sin θ y cos θ raíces de √2 x² − √3 x + k; (sin θ + cos θ)² = 1 + 2 sin θ cos θ da k = √2/4
e14 = r_csv["B2014-1-1"]
k = V.simbolos("k")[0]
s_, p_ = sp.sqrt(3) / sp.sqrt(2), k / sp.sqrt(2)      # suma y producto de las raíces (Vieta)
sol_k = sp.solve(sp.Eq(s_**2, 1 + 2 * p_), k)
V.ok(r"\sin\theta" in e14["enunciado"] and r"\cos\theta" in e14["enunciado"]
     and sol_k == [sp.sqrt(2) / 4] and r"\dfrac{\sqrt{2}}{4}" in e14["clave"]
     and sp.simplify((sp.sin(theta) + sp.cos(theta))**2 - 1 - 2 * sp.sin(theta) * sp.cos(theta)) == 0,
     "cita B2014-1-1: (sin θ + cos θ)² = 1 + 2 sin θ cos θ con la suma y el producto de Vieta da k = √2/4")

# B2025-1-4: α + 2β = π, tan(α + β) = −5/4 ⇒ tan β = 5/4 y tan α = −tan 2β = 40/9
e25 = r_csv["B2025-1-4"]
tb = sp.Rational(5, 4)
tan2b = 2 * tb / (1 - tb**2)
V.ok(r"\tan(\alpha + \beta)" in e25["enunciado"] and r"\dfrac{40}{9}" in e25["clave"]
     and -tan2b == sp.Rational(40, 9) and sp.simplify(sp.tan(sp.pi - sp.atan(tb)) + tb) == 0,
     "cita B2025-1-4: tan α = tan(π − 2β) = −tan 2β = 40/9 con tan β = 5/4")

# B2020-1-5: rectas y = ±mx con m = 2 − √3 = tan(π/12); ángulo entre ellas 2φ, tan 2φ = 2m/(1 − m²) = 1/√3
e20 = r_csv["B2020-1-5"]
m = 2 - sp.sqrt(3)
V.ok(r"y = (2 - \sqrt{3})x" in e20["enunciado"] and r"y = (\sqrt{3} - 2)x" in e20["enunciado"]
     and r"\dfrac{\pi}{6}" in e20["clave"]
     and sp.simplify(2 * m / (1 - m**2) - 1 / sp.sqrt(3)) == 0
     and sp.simplify(sp.tan(sp.pi / 12) - m) == 0 and 0 < sp.pi / 12 < sp.pi / 4,
     "cita B2020-1-5: y = ±mx con m = tan(π/12) ⇒ tan 2φ = 2m/(1 − m²) = 1/√3 ⇒ 2φ = π/6")

# B2006-2: α = π − 2β ⇒ sin α = sin 2β = 2 sin β cos β; sin α : sin β = 1 : 2 ⇔ cos β = 1/4
e06 = r_csv["B2006-2"]
cb = sp.Rational(1, 4)
sb = sp.sqrt(1 - cb**2)
sa = 2 * sb * cb
V.ok(r"\sin \alpha : \sin \beta" in e06["enunciado"] and r"1 : 2" in e06["clave"]
     and sp.simplify(sa / sb - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.Rational(1, 2) * (sa + 2 * sb) - 5 * sp.sqrt(15) / 16) == 0
     and r"\dfrac{5\sqrt{15}}{16}" in e06["clave"],
     "cita B2006-2: sin α = sin 2β = 2 sin β cos β da sin α : sin β = 2 cos β = 1 : 2 (cos β = 1/4) y el área 5√15/16")

# B2020-3: S = ∫(1 − cos θ)² dθ exige cos²θ = (1 + cos 2θ)/2; vale 3π
e203 = r_csv["B2020-3"]
th = V.simbolos("th")[0]
S = sp.integrate((1 - sp.cos(th))**2, (th, 0, 2 * sp.pi))
V.ok(r"\theta - \sin\theta" in e203["enunciado"] and r"3\pi" in e203["clave"] and S == 3 * sp.pi
     and sp.integrate(1 - 2 * sp.cos(th) + (1 + sp.cos(2 * th)) / 2, (th, 0, 2 * sp.pi)) == 3 * sp.pi,
     "cita B2020-3: ∫(1 − cos θ)² dθ = 3π, con cos²θ = (1 + cos 2θ)/2")

V.fin()
