"""Verificación de la Herramienta «Tangente de la suma de dos ángulos» (TRI.TANSUM)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
alpha, beta = V.simbolos("alpha beta")

# Resultado y demostración: identidades de suma y diferencia
tan_sum = (sp.tan(alpha) + sp.tan(beta)) / (1 - sp.tan(alpha) * sp.tan(beta))
tan_dif = (sp.tan(alpha) - sp.tan(beta)) / (1 + sp.tan(alpha) * sp.tan(beta))
V.ok(sp.trigsimp(sp.tan(alpha + beta) - tan_sum) == 0,
     "tan(α + β) = (tan α + tan β)/(1 − tan α tan β)",
     en=("herramienta", "dividir numerador y denominador entre $\\cos\\alpha\\cos\\beta \\neq 0$"))
V.ok(sp.trigsimp(sp.tan(alpha - beta) - tan_dif) == 0
     and sp.simplify(sp.cos(-beta) - sp.cos(beta)) == 0,
     "tan(α − β) = (tan α − tan β)/(1 + tan α tan β), con cos(−β) = cos β ≠ 0",
     en=("herramienta", "sustituir $\\beta$ por $-\\beta$; $\\cos(-\\beta) = \\cos\\beta \\neq 0$"))

# Equivalencia de hipótesis: cos(α ± β) = cos α cos β (1 ∓ tan α tan β)
V.ok(sp.trigsimp(sp.cos(alpha + beta) - sp.cos(alpha) * sp.cos(beta) * (1 - sp.tan(alpha) * sp.tan(beta))) == 0
     and sp.trigsimp(sp.cos(alpha - beta) - sp.cos(alpha) * sp.cos(beta) * (1 + sp.tan(alpha) * sp.tan(beta))) == 0,
     "con cos α, cos β ≠ 0, cos(α ± β) ≠ 0 equivale a 1 ∓ tan α tan β ≠ 0",
     en=("herramienta", "Al factorizar $\\cos\\alpha\\cos\\beta$ en el denominador"))

# Forma general de la suma: tan α + tan β = tan(α + β)(1 − tan α tan β), válida porque 1 − tan α tan β ≠ 0
t1, t2 = sp.symbols("t1 t2")
gen_sim = sp.simplify((t1 + t2) / (1 - t1 * t2) * (1 - t1 * t2) - (t1 + t2))
gen_trig = sp.simplify(sp.expand_trig(sp.tan(alpha + beta)) * (1 - sp.tan(alpha) * sp.tan(beta))
                       - (sp.tan(alpha) + sp.tan(beta)))
# Caso particular conocido (α + β = π/4) como comprobación numérica de la forma general
beta_4 = sp.pi / 4 - alpha
expr_pi4 = sp.simplify(sp.expand_trig((1 + sp.tan(alpha)) * (1 + sp.tan(beta_4))))
V.ok(gen_sim == 0 and gen_trig == 0 and expr_pi4 == 2,
     "1 − tan α tan β ≠ 0 y tan α + tan β = tan(α + β)(1 − tan α tan β) (caso α + β = π/4: (1 + tan α)(1 + tan β) = 2)",
     en=[("herramienta", "Como $1 - \\tan\\alpha\\tan\\beta \\neq 0$, multiplicar la fórmula de la suma"),
         ("herramienta", "\\tan\\alpha + \\tan\\beta = \\tan(\\alpha + \\beta)\\,(1 - \\tan\\alpha\\tan\\beta)")])

# Suplementario: tan(π − β) = −tan β
V.ok(sp.trigsimp(sp.tan(sp.pi - beta) + sp.tan(beta)) == 0
     and sp.cos(sp.pi) == -1 and sp.tan(sp.pi) == 0,
     "con α = π: cos π = −1 ≠ 0, tan π = 0 y tan(π − β) = −tan β",
     en=("herramienta", "Con $\\alpha = \\pi$:"))

# Caso β = α (corolario del Resultado y fila de la Demostración): tan 2α = 2 tan α/(1 − tan²α),
# con cos 2α = cos²α (1 − tan²α), de modo que cos 2α ≠ 0 equivale a 1 − tan²α ≠ 0 (si cos α ≠ 0)
V.ok(sp.trigsimp(sp.expand_trig(sp.tan(2 * alpha)) - 2 * sp.tan(alpha) / (1 - sp.tan(alpha)**2)) == 0
     and sp.simplify(tan_sum.subs(beta, alpha) - 2 * sp.tan(alpha) / (1 - sp.tan(alpha)**2)) == 0
     and sp.trigsimp(sp.cos(2 * alpha) - sp.cos(alpha)**2 * (1 - sp.tan(alpha)**2)) == 0,
     "caso β = α: tan 2α = (tan α + tan α)/(1 − tan α tan α) = 2 tan α/(1 − tan² α) y cos 2α = cos² α (1 − tan² α)",
     en=("herramienta", "\\Ini{\\tan 2\\alpha}"))

# Ángulos de un triángulo: α + β + γ = π ⇒ tan(α + β) = tan(π − γ) = −tan γ (cos γ ≠ 0)
gamma = sp.pi - alpha - beta
V.ok(sp.trigsimp(sp.tan(alpha + beta) + sp.tan(gamma)) == 0
     and sp.simplify(sp.cos(alpha + beta) + sp.cos(gamma)) == 0,
     "α + β + γ = π: tan(α + β) = tan(π − γ) = −tan γ, y cos(α + β) = −cos γ ≠ 0 equivale a cos γ ≠ 0",
     en=("herramienta", "Si $\\alpha + \\beta + \\gamma = \\pi$ y $\\cos\\gamma \\neq 0$"))

# «Cuándo no sirve»: con α + β = π/2 (ambos admisibles) tan α tan β = 1 y cos(α + β) = 0: la fórmula de la suma no vale
a_c, b_c = sp.pi / 3, sp.pi / 6
V.ok(sp.simplify(sp.tan(a_c) * sp.tan(b_c)) == 1 and sp.cos(a_c + b_c) == 0
     and sp.cos(a_c) != 0 and sp.cos(b_c) != 0,
     "contraejemplo de la hipótesis: α = π/3, β = π/6 admisibles, tan α tan β = 1 y cos(α + β) = 0")

# Ejemplo en «Cuándo sirve»: tan(π/12) = tan(π/3 − π/4) = 2 − √3
V.ok(sp.simplify(sp.tan(sp.pi / 3 - sp.pi / 4) - (2 - sp.sqrt(3))) == 0
     and sp.simplify(sp.tan(sp.pi / 4 + sp.pi / 6) - (2 + sp.sqrt(3))) == 0,
     "ejemplo de cuándo sirve: tan(π/12) = 2 − √3 y tan(5π/12) = 2 + √3")

# =============================================================================================
# Remisiones de «Cuándo sirve» y «Cuándo no sirve»: cada oficial citado usa de verdad la idea
# que se le atribuye (comprobado contra su enunciado y su clave en datos/problemas.csv)
# =============================================================================================
csv_p = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
t_, p_ = sp.symbols("t p", real=True)

# B2016-1-2: suma constante α + β = π/4 y expresión simétrica (tan α + 1)(tan β + 1); clave 2
V.ok("\\alpha + \\beta = \\dfrac{\\pi}{4}" in csv_p["B2016-1-2"]["enunciado"] and csv_p["B2016-1-2"]["clave"] == "2"
     and sp.simplify(sp.expand_trig((sp.tan(alpha) + 1) * (sp.tan(sp.pi / 4 - alpha) + 1))) == 2,
     "B2016-1-2: suma constante α + β = π/4, expresión simétrica en tan α y tan β, clave 2")

# B2025-1-4: triángulo, tan(α + β) dato, α + β = π − γ (aquí γ = ∠C); clave 40/9
V.ok("triangle" in csv_p["B2025-1-4"]["enunciado"] and "\\tan(\\alpha + \\beta)" in csv_p["B2025-1-4"]["enunciado"]
     and csv_p["B2025-1-4"]["clave"] == "\\dfrac{40}{9}",
     "B2025-1-4: ángulos de un triángulo y dato tan(α + β), que se lee como −tan γ")

# B2010-5: tan α = 2/(1 − t), tan β = 1/(1 + t), θ = π − (α + β) ⇒ tan θ = −tan(α + β) = (t + 3)/(t² + 1),
# con las casillas E = 3 y F = 1 de la clave; tan θ > 0 en (−1, 1), luego θ es agudo
e10 = csv_p["B2010-5"]
clave10 = [c.strip() for c in e10["clave"].split("|")]
ta_10, tb_10 = 2 / (1 - t_), 1 / (1 + t_)
tan_theta_10 = sp.simplify(-(ta_10 + tb_10) / (1 - ta_10 * tb_10))
V.ok("\\theta = \\angle APB" in e10["enunciado"] and "\\alpha = \\angle APC" in e10["enunciado"]
     and sp.simplify(tan_theta_10 - (t_ + 3) / (t_**2 + 1)) == 0
     and clave10[4] == "3" and clave10[5] == "1"
     and sp.Poly(t_ + 3, t_).eval(-1) == 2 and sp.Poly(t_**2 + 1, t_).eval(0) == 1,
     "B2010-5: θ = π − (α + β) ⇒ tan θ = −tan(α + β) = (t + 3)/(t² + 1) (E = 3, F = 1); "
     "para t > −1 el numerador supera 2 y el denominador es ≥ 1, luego tan θ > 0: θ agudo")

# B2006-3: ángulo entre las rectas de pendientes m1 = 6p² y m2 = 3p²/2; tan θ = |m1 − m2|/(1 + m1 m2)
a_ = sp.Symbol("a", real=True)
m1_06 = sp.diff(2 * t_**3, t_).subs(t_, p_)
sol_a = [s for s in sp.solve(sp.expand(2 * p_**3 - 2 * a_**3 - 6 * a_**2 * (p_ - a_)), a_) if sp.simplify(s - p_) != 0]
m2_06 = sp.simplify(6 * sol_a[0]**2)
tan_th_06 = sp.simplify((m1_06 - m2_06) / (1 + m1_06 * m2_06))
V.ok("angle formed by" in csv_p["B2006-3"]["enunciado"]
     and sp.simplify(m2_06 - sp.Rational(3, 2) * p_**2) == 0
     and sp.simplify(tan_th_06 - 9 * p_**2 / (2 * (9 * p_**4 + 1))) == 0
     and "\\dfrac{9p^2}{2(9p^4 + 1)}" in csv_p["B2006-3"]["clave"],
     "B2006-3: ángulo entre dos tangentes a partir de sus pendientes (tangente de la diferencia)")

# B2020-1-5: pendientes ±(2 − √3); tan θ = √3/3 ⇒ θ = π/6 (clave)
m_20 = 2 - sp.sqrt(3)
tan_th_20 = sp.simplify((m_20 - (-m_20)) / (1 + m_20 * (-m_20)))
V.ok("between the two lines" in csv_p["B2020-1-5"]["enunciado"]
     and sp.simplify(tan_th_20 - sp.sqrt(3) / 3) == 0
     and sp.simplify(sp.tan(sp.pi / 6) - tan_th_20) == 0
     and csv_p["B2020-1-5"]["clave"] == "\\dfrac{\\pi}{6}",
     "B2020-1-5: ángulo entre dos rectas por sus pendientes (tangente de la diferencia)")

# B2015-1-2: cos θ > 0 y sin θ < 0 con θ ∈ [0, 2π): θ = 15π/8; el otro ángulo con la misma tangente,
# 7π/8, tiene cos < 0: solo los signos de sin θ y cos θ fijan el cuadrante
th_15 = 15 * sp.pi / 8
cos_15 = sp.sqrt(sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2)))
sin_15 = -sp.sqrt(sp.Rational(1, 2) - 1 / (2 * sp.sqrt(2)))
V.ok("-\\sqrt{\\dfrac{1}{2} - \\dfrac{1}{2\\sqrt{2}}}" in csv_p["B2015-1-2"]["enunciado"]
     and abs(float(sp.N(sp.cos(th_15) - cos_15, 30))) < 1e-20 and abs(float(sp.N(sp.sin(th_15) - sin_15, 30))) < 1e-20
     and sp.simplify(sp.tan(th_15) - sp.tan(7 * sp.pi / 8)) == 0 and sp.cos(7 * sp.pi / 8) < 0
     and sp.cos(th_15) > 0 and sp.sin(th_15) < 0,
     "B2015-1-2: la tangente repite en θ y θ − π; solo los signos de sin θ y cos θ distinguen los cuadrantes")

# La tangente es creciente en (0, π/2): (tan x)' = 1 + tan² x > 0 (maximizar θ ⇔ maximizar tan θ solo allí)
x_ = sp.Symbol("x", real=True)
V.ok(sp.simplify(sp.diff(sp.tan(x_), x_) - (1 + sp.tan(x_)**2)) == 0,
     "(tan x)' = 1 + tan² x > 0: la tangente es creciente en cada intervalo donde está definida")

V.fin()
