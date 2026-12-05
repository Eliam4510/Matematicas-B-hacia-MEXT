"""Verificación de MEXT 2014 · Sección 1 · Pregunta 1 (B2014-1-1)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k, a, b, c, u, v, s, p, theta = V.simbolos("x k a b c u v s p theta")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
ec = sp.sqrt(2) * x**2 - sp.sqrt(3) * x + k
s_of = sp.sqrt(3) / sp.sqrt(2)
p_of = k / sp.sqrt(2)
k_sol = sp.solve(sp.Eq(s_of**2, 1 + 2 * p_of), k)[0]
k_sim = sp.simplify(k_sol)
p_val = sp.simplify(p_of.subs(k, k_sim))
D_val = sp.simplify(sp.discriminant(ec.subs(k, k_sim), x))

V.confirmar("solucion", "s", s_of)
V.confirmar("solucion", "k", k_sim)
V.confirmar("solucion", "p", p_val)
V.confirmar("solucion", "D", D_val)

V.ok(sp.simplify(sp.expand((sp.sin(theta) + sp.cos(theta))**2) - (1 + 2 * sp.sin(theta) * sp.cos(theta))) == 0
     and sp.solve(sp.sqrt(2) * x**2 - sp.sqrt(3) * x + k, x) != []
     and sp.simplify(sum(sp.solve(ec, x)) - s_of) == 0
     and sp.simplify(sp.prod(sp.solve(ec, x)) - p_of) == 0
     and s_of**2 == sp.Rational(3, 2)
     and sp.solve(sp.Eq(sp.Rational(3, 2), 1 + 2 * p_of), k) == [k_sim]
     and sp.simplify(k_sim - sp.sqrt(2) / 4) == 0,
     "Vieta: s = √3/√2, p = k/√2; (sin θ + cos θ)² = 1 + 2p; 3/2 = 1 + √2 k ⇒ k = √2/4",
     en=[("solucion", "Sean $s = \\sin\\theta + \\cos\\theta$"),
         ("solucion", "(\\sin\\theta + \\cos\\theta)^2"),
         ("solucion", "\\Sig{= 1 + 2p}"),
         ("solucion", "$s^2 = \\dfrac{3}{2} = 1 + 2p$"),
         ("solucion", "$\\dfrac{k}{\\sqrt{2}} = \\dfrac{1}{4}$"),
         ("solucion", "Producto de las raíces")])

# Justificaciones de existencia: con s² = 1 + 2p, D = a²(2 − s²) y p = (s² − 1)/2, luego D > 0 ⇔ s² < 2 y p > 0 ⇔ s² > 1
a_, = V.simbolos("a_")
D_gen = sp.expand((-s * a_)**2 - 4 * a_ * (p * a_))      # b = −s·a, c = p·a
p_de_s = sp.simplify((s**2 - 1) / 2)                    # despeje de s² = 1 + 2p
# Las equivalencias se comprueban sobre la forma simbólica y en un barrido de s (no solo en el valor numérico del ítem)
barrido = [sp.Rational(n, 8) for n in range(-24, 25) if n != 0]  # s en [−3, 3]
V.ok(sp.simplify(D_gen.subs(p, p_de_s) - a_**2 * (2 - s**2)) == 0
     and sp.solve(sp.Eq(s**2, 1 + 2 * p), p) == [p_de_s]
     and all(((D_gen.subs({p: p_de_s, a_: 1, s: sv}) > 0) == (sv**2 < 2))
             and ((p_de_s.subs(s, sv) > 0) == (sv**2 > 1)) for sv in barrido)
     and sp.simplify(D_val - sp.sqrt(2)**2 * (2 - s_of**2)) == 0
     and (D_val > 0) == (s_of**2 < 2) and (p_val > 0) == (s_of**2 > 1),
     "con s² = 1 + 2p: D = a²(2 − s²) (D > 0 ⇔ s² < 2) y p = (s² − 1)/2 (p > 0 ⇔ s² > 1); aquí D = 2·(2 − 3/2) = 1",
     en=[("solucion", "raíces reales: $D > 0 \\iff s^2 < 2$"),
         ("solucion", "suma y producto positivos: $p > 0 \\iff s^2 > 1$")])
# Contraejemplos de la hipótesis: con s² = 1 + 2p y D > 0 siempre hay algún θ, pero en [0, π/2] hacen falta s > 0 y p ≥ 0
z_, = V.simbolos("z_")


def analiza(sv, pv):
    """Condiciones por separado: s² = 1 + 2p, D > 0, x₁² + x₂² = 1 y raíces en [0, 1]."""
    rs = sorted(sp.solve(z_**2 - sv * z_ + pv, z_))
    rel = sp.simplify(sv**2 - 1 - 2 * pv) == 0
    disc_pos = sp.simplify(sv**2 - 4 * pv) > 0
    suma_cuad = sp.simplify(rs[0]**2 + rs[1]**2 - 1) == 0
    en_rango = all(0 <= r <= 1 for r in rs)
    return rel, disc_pos, suma_cuad, en_rango


# Las tres hipótesis (s² = 1 + 2p, D > 0, x₁² + x₂² = 1) se cumplen en los tres casos; solo falla estar en [0, 1]
V.ok(analiza(s_of, p_val) == (True, True, True, True)                          # s > 0, p ≥ 0: sí está en [0, π/2]
     and analiza(-s_of, p_val) == (True, True, True, False)                    # s < 0: raíces negativas
     and analiza(1 / sp.sqrt(2), -sp.Rational(1, 4)) == (True, True, True, False),  # p < 0: raíces de signo opuesto
     "contraejemplos: con D > 0 y s² = 1 + 2p, s = −√3/√2 (raíces negativas) y p = −1/4 (signos opuestos) dan θ fuera de [0, π/2]; hacen falta s > 0 y p ≥ 0")

raices = sorted(sp.solve(ec.subs(k, k_sim), x))
V.ok(D_val == 1 and D_val > 0 and s_of > 0 and p_val > 0
     and sp.simplify(s_of**2 - 2 * p_val - 1) == 0
     and s_of**2 - 2 * p_val == sp.Rational(3, 2) - sp.Rational(1, 2)
     and 1 < s_of**2 < 2,
     "existencia: D = 1 > 0, s² − 2p = 3/2 − 1/2 = 1 (suma de cuadrados de las raíces), s > 0 y p = 1/4 > 0 (equivale a 1 < s² = 3/2 < 2)",
     en=[("solucion", "Existencia de $\\theta$: $D = (-\\sqrt{3})^2"),
         ("solucion", "Como $s > 0$ y $p = \\frac{1}{4} > 0$")])
V.ok(raices == [sp.simplify((sp.sqrt(3) - 1) / (2 * sp.sqrt(2))), sp.simplify((sp.sqrt(3) + 1) / (2 * sp.sqrt(2)))]
     and 0 < raices[0] < raices[1] < 1
     and sp.simplify(raices[0]**2 + raices[1]**2) == 1
     and all(sp.simplify(sp.sin(2 * a_) - 2 * p_val) == 0 for a_ in (sp.pi / 12, 5 * sp.pi / 12))
     and sorted(sp.solveset(sp.sin(2 * theta) - 2 * p_val, theta, sp.Interval(0, sp.pi / 2))) == [sp.pi / 12, 5 * sp.pi / 12],
     "raíces (√3 ± 1)/(2√2) con suma de cuadrados 1; sin 2θ = 2p = 1/2 ⇒ θ = π/12 o 5π/12 en [0, π/2]")
V.ok(sp.simplify(sp.sin(sp.pi / 12) - raices[0]) == 0 and sp.simplify(sp.cos(sp.pi / 12) - raices[1]) == 0
     and sp.simplify(sp.sin(5 * sp.pi / 12) - raices[1]) == 0 and sp.simplify(sp.cos(5 * sp.pi / 12) - raices[0]) == 0,
     "las raíces corresponden exactamente a θ = π/12 o 5π/12")

V.clave([k_sim])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
# Fórmula general c = (b² − a²)/(2a)
V.ok(sp.solve(sp.Eq((-b / a)**2, 1 + 2 * c / a), c)[0] == (b**2 - a**2) / (2 * a),
     "fórmula formal c = (b² − a²)/(2a)")
# Ejemplo sin solución real: √2 x² − 3x + k = 0
k_mal = sp.solve(sp.Eq((3 / sp.sqrt(2))**2, 1 + sp.sqrt(2) * k), k)[0]
D_mal = sp.simplify(sp.discriminant(sp.sqrt(2) * x**2 - 3 * x + k_mal, x))
V.confirmar("solucion", "k", sp.simplify(k_mal))
V.confirmar("solucion", "D", D_mal)
V.ok(3 / sp.sqrt(2) > sp.sqrt(2) and D_mal == -5 < 0,
     "contraejemplo: s = 3/√2 > √2 ⇒ k = 7√2/4 da D = −5 < 0 (sin θ real)",
     en=("solucion", "\\left(\\dfrac{3}{\\sqrt{2}}\\right)^2 = 1 + \\sqrt{2}\\,k"))

# Método directo / general en Discusión
V.confirmar("solucion", "s", s_of)
V.confirmar("solucion", "p", p_val)
V.confirmar("solucion", "k", k_sim)
V.ok(sp.solve(sp.Eq(1 + 2 * p, s_of**2), p) == [sp.Rational(1, 4)]
     and sp.simplify(sp.sqrt(2) * sp.Rational(1, 4) - k_sim) == 0,
     "método directo: 1 + 2p = s² = 3/2 ⇒ p = 1/4 ⇒ k = √2·p = √2/4",
     en=("solucion", "1 + 2p = s^2 = \\dfrac{3}{2}"))

# Método general: hallar θ con √2 sin(θ + π/4)
sol_ang = sorted(sp.solveset(sp.Eq(sp.sqrt(2) * sp.sin(theta + sp.pi / 4), s_of), theta, sp.Interval(0, sp.pi / 2)))
V.ok(sp.simplify(sp.sin(theta) + sp.cos(theta) - sp.sqrt(2) * sp.sin(theta + sp.pi / 4)) == 0
     and sp.simplify(s_of / sp.sqrt(2) - sp.sqrt(3) / 2) == 0
     and sorted(sp.solveset(sp.Eq(sp.sin(theta), sp.sqrt(3) / 2), theta, sp.Interval(sp.pi / 4, 3 * sp.pi / 4)))
     == [sp.pi / 3, 2 * sp.pi / 3]
     and sol_ang == [sp.pi / 12, 5 * sp.pi / 12]
     and all(sp.simplify(sp.sin(a_) * sp.cos(a_) - sp.Rational(1, 4)) == 0 for a_ in sol_ang),
     "método general: sin(θ + π/4) = √3/2 con θ + π/4 ∈ [π/4, 3π/4] ⇒ θ = π/12 o 5π/12",
     en=[("solucion", "$\\sin\\theta + \\cos\\theta = \\sqrt{2}\\sin(\\theta + \\frac{\\pi}{4})"),
         ("solucion", "Con $\\theta + \\frac{\\pi}{4} \\in")])
V.ok(sp.simplify(sp.sin(2 * sp.pi / 12) - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.sin(2 * 5 * sp.pi / 12) - sp.Rational(1, 2)) == 0
     and sp.Rational(1, 2) * sp.Rational(1, 2) == sp.Rational(1, 4)
     and sp.simplify(sp.sqrt(2) * sp.Rational(1, 4) - k_sim) == 0,
     "método general: sin θ cos θ = ½ sin 2θ = ½ · ½ = 1/4 y k = √2/4",
     en=("solucion", "$\\sin\\theta\\cos\\theta = \\frac{1}{2}\\sin 2\\theta"))

# Trampa: con producto = k se obtiene k = 1/4; la comprobación independiente usa D = a²(sin θ − cos θ)² = 1
k_trampa = sp.solve(sp.Eq(s_of**2, 1 + 2 * k), k)[0]     # Vieta mal leído: producto = k


def D_de(kk):
    return sp.simplify(sp.discriminant(sp.sqrt(2) * x**2 - sp.sqrt(3) * x + kk, x))


dif2 = 2 - s_of**2                                          # (sin θ − cos θ)² = 2 − (sin θ + cos θ)²
V.ok(k_trampa == sp.Rational(1, 4) and dif2 == sp.Rational(1, 2)
     and sp.sqrt(2)**2 * dif2 == 1
     and sp.simplify(D_de(sp.Rational(1, 4)) - (3 - sp.sqrt(2))) == 0 and D_de(sp.Rational(1, 4)) != 1
     and D_de(k_sim) == 1
     and sp.expand((x**2 - s_of * x + k / sp.sqrt(2)) * sp.sqrt(2) - ec) == 0,
     "Trampa: k = 1/4 sale de tomar el producto = k; (sin θ − cos θ)² = 2 − 3/2 = 1/2 obliga a D = 2·1/2 = 1, pero con k = 1/4 sale D = 3 − √2 ≠ 1")

# Citas de la Discusión contra datos/problemas.csv
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("sin" in r_csv["B2009-1-5"]["enunciado"] and r"\sqrt{2}" in r_csv["B2009-1-5"]["clave"]
     and r_csv["B2009-1-5"]["subtema_cod"] == "TRI.PIT"
     and int(r_csv["B2009-1-5"]["numero"]) < int(r_csv["B2014-1-1"]["numero"]),
     "cita B2009-1-5: mismo subtema TRI.PIT y anterior en el orden de estudio (ya se usó)")
e19 = r_csv["B2019-1-5"]
V.ok(r"\sin x + \cos x" in e19["enunciado"] and "maximum" in e19["enunciado"]
     and r"\sqrt{2}" in e19["clave"]
     and sp.simplify(sp.sin(theta) + sp.cos(theta) - sp.sqrt(2) * sp.sin(theta + sp.pi / 4)) == 0,
     "cita B2019-1-5: extremos de sin x + cos x (composición √2 sin(x + π/4))")
e24 = r_csv["B2024-1-3"]
V.ok(r"\sin x \cos x" in e24["enunciado"] and r"-\dfrac{\pi}{12}" in e24["clave"]
     and sp.simplify(sp.sin(theta) * sp.cos(theta) - sp.sin(2 * theta) / 2) == 0,
     "cita B2024-1-3: aparece el producto sin x cos x = ½ sin 2x")
e07 = r_csv["B2007-1-5"]
al, be = V.simbolos("al be")
suma_, prod_ = sp.Integer(-2), sp.Rational(7, 3)            # 3x² + 6x + 7 = 0
sim_ = sp.expand((2 * al - be) * (2 * be - al))             # = 5αβ − 2(α² + β²) = 9αβ − 2(α + β)²
V.ok("3x^2 + 6x + 7 = 0" in e07["enunciado"] and "two solutions" in e07["enunciado"]
     and e07["clave"].strip() == "13"
     and sp.expand(sim_ - (9 * al * be - 2 * (al + be)**2)) == 0
     and 9 * prod_ - 2 * suma_**2 == 13,
     "cita B2007-1-5: expresión simétrica de las raíces evaluada solo con Vieta (suma −2, producto 7/3)")

# =============================================================================================
# 3. Prácticas y respuestas (ninguna repite claves oficiales de TRI.PIT: √2, √2/4)
# =============================================================================================
oficiales_subtema = {sp.sqrt(2), sp.sqrt(2) / 4}

# Claves de todos los oficiales (para comprobar que ninguna respuesta nueva repite una clave)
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


# Gemela: 2√2x² − (√2 + √6)x + k = 0 ⇒ k = √6/2 (raíces 1/2 = sin π/6 y √3/2 = cos π/6: ángulo notable, como el oficial)
a_g = 2 * sp.sqrt(2)
b_g = sp.sqrt(2) + sp.sqrt(6)
s_g = sp.radsimp(b_g / a_g)
p_g = k / a_g
k_g = sp.simplify(sp.solve(sp.Eq(s_g**2, 1 + 2 * p_g), k)[0])
ec_g = a_g * x**2 - b_g * x + k_g
D_g = sp.expand(sp.discriminant(ec_g, x))
raices_g = sorted(sp.solve(ec_g, x), key=float)
V.confirmar("respuestas:gemela", "s", s_g)
V.confirmar("respuestas:gemela", "k", k_g)
V.confirmar("respuestas:gemela", "p", sp.simplify(p_g.subs(k, k_g)))
V.confirmar("respuestas:gemela", "D", D_g)
# Claves de una sola casilla que coinciden con la respuesta de la gemela (ninguna)
una_casilla = [i_ for i_, cl_ in claves_num.items() if any(isinstance(c_, sp.Expr) and sp.simplify(c_ - k_g) == 0 for c_ in cl_)]
V.ok(sp.simplify(k_g - sp.sqrt(6) / 2) == 0 and sp.simplify(s_g - (1 + sp.sqrt(3)) / 2) == 0
     and sp.simplify(k_g / sp.sqrt(2) - sp.sqrt(3) / 2) == 0
     and sp.expand(D_g - (8 - 4 * sp.sqrt(3))) == 0 and sp.expand(D_g - 2 * (sp.sqrt(3) - 1)**2) == 0 and D_g > 0
     and sp.expand(b_g**2 - (8 + 4 * sp.sqrt(3))) == 0 and sp.expand(4 * a_g * k_g - 8 * sp.sqrt(3)) == 0
     and [sp.nsimplify(r_) for r_ in raices_g] == [sp.Rational(1, 2), sp.sqrt(3) / 2]
     and sp.simplify(raices_g[0] - sp.sin(sp.pi / 6)) == 0 and sp.simplify(raices_g[1] - sp.cos(sp.pi / 6)) == 0
     and s_g > 0 and sp.simplify(p_g.subs(k, k_g) - sp.sqrt(3) / 4) == 0
     and sp.simplify(raices_g[0]**2 + raices_g[1]**2 - 1) == 0
     and sp.simplify(s_g**2 - 2 * p_g.subs(k, k_g) - 1) == 0
     and repite_clave([k_g]) == [] and una_casilla == [],
     "gemela: s = (√2 + √6)/(2√2) = (1 + √3)/2, p = k/(2√2), k = √6/2, D = 8 + 4√3 − 8√3 = 8 − 4√3 = 2(√3 − 1)² > 0, raíces 1/2 = sin π/6 y "
     "√3/2 = cos π/6 (ángulo notable), s, p > 0, x₁² + x₂² = s² − 2p = 1; √6/2 no es ninguna casilla de las claves oficiales",
     en=[("respuestas:gemela", r"Por Vieta: $s = \sin\theta + \cos\theta = \dfrac{\sqrt{2} + \sqrt{6}}{2\sqrt{2}}"),
         ("respuestas:gemela", r"$p = \sin\theta\cos\theta = \dfrac{k}{2\sqrt{2}}$"),
         ("respuestas:gemela", r"s^2 = \dfrac{4 + 2\sqrt{3}}{4}"),
         ("respuestas:gemela", r"$\dfrac{k}{\sqrt{2}} = \dfrac{\sqrt{3}}{2}$"),
         ("respuestas:gemela", r"Discriminante: $D = (\sqrt{2} + \sqrt{6})^2"),
         ("respuestas:gemela", r"$D = 8 - 4\sqrt{3} = 2(4 - 2\sqrt{3})"),
         ("respuestas:gemela", r"Raíces $\dfrac{1}{2}$ y $\dfrac{\sqrt{3}}{2}$")])
V.ok(sp.solve(sp.Eq(s_g**2, 1 + 2 * k), k) == [sp.sqrt(3) / 4] and sp.sqrt(3) / 4 != k_g,
     "gemela «Si se obtuvo k = √3/4»: tomar el producto = k (sin dividir entre a = 2√2) da k = √3/4, que no es la respuesta")

# Variación: 25x² − 5kx − 12 = 0 con π/2 < θ < 3π/4 ⇒ k = 1, sin θ − cos θ = 7/5
ec_v = 25 * x**2 - 5 * k * x - 12
s_v = sp.Rational(5, 25) * k
p_v = sp.Rational(-12, 25)
k_v = [sol for sol in sp.solve(sp.Eq(s_v**2, 1 + 2 * p_v), k) if sol > 0][0]
d_v = sp.sqrt(1 - 2 * p_v)
raices_v = sorted(sp.solve(ec_v.subs(k, k_v), x))
V.confirmar("respuestas", "s", s_v.subs(k, k_v))
V.confirmar("respuestas", "p", p_v)
V.confirmar("respuestas", "k", k_v)
V.confirmar("respuestas", "d", d_v)
V.ok(k_v == 1 and d_v == sp.Rational(7, 5)
     and sp.discriminant(ec_v.subs(k, k_v), x) == 1225
     and raices_v == [sp.Rational(-3, 5), sp.Rational(4, 5)]
     and abs(raices_v[1]) > abs(raices_v[0])
     and k_v not in oficiales_subtema and d_v not in oficiales_subtema,
     "variación: k = 1, sin θ − cos θ = 7/5, D = 1225 > 0, raíces 4/5 y −3/5 (θ ∈ (π/2, 3π/4))",
     en=[("respuestas", "Por Vieta: $s = \\sin\\theta + \\cos\\theta = \\dfrac{5k}{25}"),
         ("respuestas", "s^2 = 1 + 2p = 1 - \\dfrac{24}{25}"),
         ("respuestas", "Para $\\dfrac{\\pi}{2} < \\theta < \\dfrac{3\\pi}{4}$"),
         ("respuestas", "D = (-5)^2 - 4\\cdot 25\\cdot(-12)"),
         ("respuestas", "(\\sin\\theta - \\cos\\theta)^2 = 1 - 2p"),
         ("respuestas", "Como $\\sin\\theta > 0 > \\cos\\theta$")])

# Transferencia: x + y = 4/3, área = 7/36, sin³θ + cos³θ = 22/27
s_t = sp.Rational(4, 3)
p_t = (s_t**2 - 1) / 2
area_t = sp.Rational(1, 2) * p_t
suma3_t = s_t * (1 - p_t)
V.confirmar("respuestas", "s", s_t)
V.confirmar("respuestas", "p", p_t)
V.confirmar("respuestas", "area", area_t)
V.confirmar("respuestas", "suma3", suma3_t)
V.ok(1 < s_t < sp.sqrt(2) and p_t == sp.Rational(7, 18) and area_t == sp.Rational(7, 36)
     and suma3_t == sp.Rational(22, 27)
     and area_t not in oficiales_subtema and suma3_t not in oficiales_subtema,
     "transferencia: sin θ cos θ = 7/18, área = 7/36, sin³θ + cos³θ = 22/27",
     en=[("respuestas", "De la recta: $s = \\sin\\theta + \\cos\\theta = \\dfrac{4}{3}$"),
         ("respuestas", "\\sin\\theta\\cos\\theta = \\dfrac{\\frac{16}{9} - 1}{2}"),
         ("respuestas", "Área del triángulo rectángulo:"),
         ("respuestas", "\\Sig{= \\dfrac{4}{3}\\left(1 - \\dfrac{7}{18}\\right)")])

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e intención (f)
# =============================================================================================
m_, = V.simbolos("m_")

# --- Combinada: x² − m x + m = 0 con raíces sin θ y cos θ  (TRI.PIT + CUA.DISC)
ec_m = x**2 - m_ * x + m_
Dm = sp.expand(sp.discriminant(ec_m, x))
cand_m = sorted(sp.solve(sp.Eq(m_**2, 1 + 2 * m_), m_))         # s = p = m, s² = 1 + 2p
m_ok = [mv for mv in cand_m if Dm.subs(m_, mv) > 0]
th_, = V.simbolos("th_")
V.ok(sp.simplify(sum(sp.solve(ec_m, x)) - m_) == 0 and sp.simplify(sp.prod(sp.solve(ec_m, x)) - m_) == 0,
     "combinada: por Vieta, la suma y el producto de las raíces de x² − mx + m son ambos m",
     en=("respuestas:combinada", r"Por Vieta: $s = \sin\theta + \cos\theta = m$"))
V.ok(sp.simplify((sp.sin(th_) + sp.cos(th_))**2 - 1 - 2 * sp.sin(th_) * sp.cos(th_)) == 0
     and sp.expand(m_**2 - (1 + 2 * m_) - (m_**2 - 2 * m_ - 1)) == 0,
     "combinada: s² = 1 + 2p con s = p = m da m² = 1 + 2m",
     en=("respuestas:combinada", r"s^2 = 1 + 2p \iff m^2 = 1 + 2m"))
V.ok(cand_m == [1 - sp.sqrt(2), 1 + sp.sqrt(2)] and sp.discriminant(m_**2 - 2 * m_ - 1, m_) == 8
     and sp.solve(sp.Eq(m_**2 - 2 * m_ - 1, 0), m_) == cand_m,
     "combinada: m² − 2m − 1 = 0 ⇔ m = 1 ± √2 (D = 8)",
     en=("respuestas:combinada", r"m^2 - 2m - 1 = 0 \iff"))
V.ok(sp.factor(Dm) == m_ * (m_ - 4) and sp.expand(Dm - (m_**2 - 4 * m_)) == 0,
     "combinada: D(m) = m² − 4m = m(m − 4)",
     en=("respuestas:combinada", r"D(m) = m^2 - 4m = m(m - 4)"))
V.ok(sp.expand(Dm.subs(m_, 1 + sp.sqrt(2)) - (-1 - 2 * sp.sqrt(2))) == 0
     and sp.expand((1 + sp.sqrt(2)) * (sp.sqrt(2) - 3) - (-1 - 2 * sp.sqrt(2))) == 0
     and Dm.subs(m_, 1 + sp.sqrt(2)) < 0
     and all(not r_.is_real for r_ in sp.solve(ec_m.subs(m_, 1 + sp.sqrt(2)), x)),
     "combinada: con m = 1 + √2, D = (1 + √2)(√2 − 3) = −1 − 2√2 < 0 (sin raíces reales)",
     en=("respuestas:combinada", r"Con $m = 1 + \sqrt{2}$: $D ="))
V.ok(sp.expand(Dm.subs(m_, 1 - sp.sqrt(2)) - (2 * sp.sqrt(2) - 1)) == 0
     and sp.expand((1 - sp.sqrt(2)) * (-3 - sp.sqrt(2)) - (2 * sp.sqrt(2) - 1)) == 0
     and Dm.subs(m_, 1 - sp.sqrt(2)) > 0,
     "combinada: con m = 1 − √2, D = (1 − √2)(−3 − √2) = 2√2 − 1 > 0",
     en=("respuestas:combinada", r"Con $m = 1 - \sqrt{2}$: $D ="))
rm = sp.solve(ec_m.subs(m_, 1 - sp.sqrt(2)), x)
r1m, r2m = sorted(rm)
th_m = sp.atan2(r1m, r2m)                                       # sin θ = r1, cos θ = r2
V.ok(len(m_ok) == 1 and m_ok == [1 - sp.sqrt(2)] and all(r_.is_real for r_ in rm)
     and sp.simplify(r1m**2 + r2m**2 - 1) == 0
     and sp.expand((3 - 2 * sp.sqrt(2)) - 2 * (1 - sp.sqrt(2)) - 1) == 0
     and abs(sp.N(sp.sin(th_m) - r1m, 30)) < 1e-25 and abs(sp.N(sp.cos(th_m) - r2m, 30)) < 1e-25,
     "combinada (1): con m = 1 − √2 las raíces son reales, x₁² + x₂² = (3 − 2√2) − 2(1 − √2) = 1 y son sin θ y cos θ de un θ; "
     "es el único valor de m (el otro, 1 + √2, tiene D < 0)",
     en=("respuestas:combinada", r"Para $m = 1 - \sqrt{2}$ las raíces son reales"))
primer_cuad = sp.Intersection(sp.solveset(Dm >= 0, m_, sp.S.Reals), sp.Interval(0, sp.oo))   # s = m ≥ 0, p = m ≥ 0, D ≥ 0
V.ok(sp.sqrt(2) > 1 and 1 - sp.sqrt(2) < 0 and sp.simplify(r1m * r2m - (1 - sp.sqrt(2))) == 0 and r1m < 0 < r2m
     and primer_cuad == sp.Union(sp.FiniteSet(0), sp.Interval(4, sp.oo))
     and all(mv not in primer_cuad for mv in cand_m) and Dm.subs(m_, 1 + sp.sqrt(2)) < 0 and 1 + sp.sqrt(2) < 4,
     "combinada (2): para 0 ≤ θ ≤ π/2 hacen falta s = m ≥ 0, p = m ≥ 0 y D ≥ 0, es decir, m = 0 o m ≥ 4; ni 1 − √2 ni 1 + √2 lo cumplen",
     en=[("respuestas:combinada", r"(2) Si $0 \le \theta \le \dfrac{\pi}{2}$"),
         ("respuestas:combinada", r"Pero $1 - \sqrt{2} < 0$"),
         ("respuestas:combinada", r"El otro candidato")])
V.ok(sp.simplify(Dm.subs(m_, 1 + sp.sqrt(2))) < 0 and [mv for mv in cand_m if Dm.subs(m_, mv) > 0] == [1 - sp.sqrt(2)],
     "combinada, «Si se obtuvo m = 1 + √2»: con ese valor D < 0 y la ecuación no tiene raíces reales; tampoco sirven los dos valores a la vez")
V.ok(repite_clave([1 - sp.sqrt(2)]) == [] and repite_clave([1 + sp.sqrt(2)]) == [],
     "combinada: la respuesta m = 1 − √2 no es la clave de ningún oficial")

# --- Intención: ¿qué ecuaciones tienen por soluciones sin θ y cos θ con θ en [0, π/2]?
def evalua(av, bv, cv):
    """Suma, producto, discriminante, raíces y las tres condiciones: s² − 2p = 1, raíces reales, raíces en [0, 1]."""
    sv, pv = sp.nsimplify(-bv / av), sp.nsimplify(cv / av)
    Dv = sp.expand(bv**2 - 4 * av * cv)
    rel = sp.simplify(sv**2 - 2 * pv - 1) == 0
    reales = Dv > 0
    rs = sorted(sp.solve(av * x**2 + bv * x + cv, x)) if reales else []
    return sv, pv, Dv, rel, reales, rs


s6 = sp.sqrt(6)
eqA = evalua(4, -2 * s6, 1)
eqB = evalua(10, -5 * s6, 2)
eqC = evalua(1, -sp.sqrt(3), 1)
eqD = evalua(4, 2 * s6, 1)
V.confirmar("respuestas:intencion", "s", eqA[0])
V.confirmar("respuestas:intencion", "s", eqC[0])
V.confirmar("respuestas:intencion", "s", eqD[0])
V.confirmar("respuestas:intencion", "p", eqA[1])
V.confirmar("respuestas:intencion", "p", eqB[1])
V.confirmar("respuestas:intencion", "p", eqC[1])
V.confirmar("respuestas:intencion", "D", eqA[2])
V.confirmar("respuestas:intencion", "D", eqB[2])
V.confirmar("respuestas:intencion", "D", eqC[2])
z_s, z_p = V.simbolos("z_s z_p")
rz = sp.solve(z_**2 - z_s * z_ + z_p, z_)
V.ok(sp.simplify(sum(r_**2 for r_ in rz) - (z_s**2 - 2 * z_p)) == 0,
     "intención (propiedad): las soluciones de z² − sz + p suman en cuadrados s² − 2p; con sin²θ + cos²θ = 1 hace falta s² − 2p = 1")
V.ok(eqA[3] and eqA[4] and eqA[0] > 0 and eqA[1] > 0 and eqA[2] == 8
     and eqA[5] == [(s6 - sp.sqrt(2)) / 4, (s6 + sp.sqrt(2)) / 4] and all(0 < r_ < 1 for r_ in eqA[5])
     and sp.simplify(sum(r_**2 for r_ in eqA[5]) - 1) == 0,
     "intención (A): s = √6/2, p = 1/4, s² − 2p = 1, D = 8 > 0, raíces (√6 ± √2)/4 en (0, 1) con suma de cuadrados 1",
     en=[("respuestas:intencion", r"(1) (A): $s = \dfrac{2\sqrt{6}}{4}"),
         ("respuestas:intencion", r"$D = (2\sqrt{6})^2 - 4 \cdot 4 \cdot 1 = 24 - 16 = 8 > 0$")])
bB = (5 * s6 + sp.sqrt(70)) / 20
V.ok(not eqB[3] and eqB[4] and eqB[2] == 70 and eqB[0] == s6 / 2 and eqB[1] == sp.Rational(1, 5)
     and sp.simplify(eqB[0]**2 - 2 * eqB[1] - sp.Rational(11, 10)) == 0
     and eqB[5] == [(5 * s6 - sp.sqrt(70)) / 20, bB] and bB > 1 and sp.N(bB) > 1 and eqB[5][0] > 0
     and sp.expand(150 - 80 - 70) == 0 and 5 * s6 + sp.sqrt(70) > 20,
     "intención (B): s² − 2p = 3/2 − 2/5 = 11/10 ≠ 1; D = 70 > 0, pero (5√6 + √70)/20 > 1 (no puede ser un seno ni un coseno)",
     en=[("respuestas:intencion", r"(B): $s = \dfrac{5\sqrt{6}}{10}"),
         ("respuestas:intencion", r"Sus soluciones, $\dfrac{5\sqrt{6} \pm \sqrt{70}}{20}$")])
V.ok(eqC[3] and not eqC[4] and eqC[0] == sp.sqrt(3) and eqC[1] == 1 and eqC[2] == -1
     and all(not r_.is_real for r_ in sp.solve(x**2 - sp.sqrt(3) * x + 1, x)),
     "intención (C): s² − 2p = 3 − 2 = 1 pero D = 3 − 4 = −1 < 0: sin soluciones reales",
     en=[("respuestas:intencion", r"(C): $s = \sqrt{3}$ y $p = 1$"),
         ("respuestas:intencion", r"Pero $D = 3 - 4 = -1 < 0$")])
rD = sorted(sp.solve(4 * x**2 + 2 * s6 * x + 1, x))
V.ok(eqD[3] and eqD[4] and eqD[0] == -s6 / 2 and eqD[1] == sp.Rational(1, 4) and eqD[2] == 8
     and all(r_ < 0 for r_ in rD) and sp.simplify(rD[0]**2 + rD[1]**2 - 1) == 0
     and [sp.simplify(r_ + rA) for r_, rA in zip(rD, reversed(eqA[5]))] == [0, 0],
     "intención (D): s² − 2p = 1 y D = 8 > 0, pero s < 0 y p > 0: las dos soluciones son negativas (las opuestas de las de (A))",
     en=[("respuestas:intencion", r"(D): $s = -\dfrac{\sqrt{6}}{2}$"),
         ("respuestas:intencion", r"$D = 24 - 16 = 8 > 0$, pero $s < 0$")])
rA0, rA1 = eqA[5]
ec_of = sp.sqrt(2) * x**2 - sp.sqrt(3) * x + sp.sqrt(2) / 4
V.ok(sp.expand(2 * sp.sqrt(2) * ec_of - (4 * x**2 - 2 * s6 * x + 1)) == 0 and 2 * sp.sqrt(2) * sp.sqrt(3) == 2 * s6,
     "intención (2): (A) = 2√2 · (√2x² − √3x + √2/4), la ecuación del oficial con k = √2/4",
     en=("respuestas:intencion", r"(2) (A) es la ecuación del problema oficial"))
qA = sp.radsimp(eqA[0] / sp.sqrt(2))
V.confirmar("respuestas:intencion", "q", qA)
V.ok(sp.simplify(sp.expand_trig(sp.sqrt(2) * sp.sin(theta + sp.pi / 4)) - sp.sin(theta) - sp.cos(theta)) == 0
     and qA == sp.sqrt(3) / 2 and sp.simplify(s6 / (2 * sp.sqrt(2)) - sp.sqrt(3) / 2) == 0 and s6 == sp.sqrt(2) * sp.sqrt(3)
     and sp.solveset(sp.Eq(sp.sin(theta), qA), theta, sp.Interval(sp.pi / 4, 3 * sp.pi / 4)) == {sp.pi / 3, 2 * sp.pi / 3}
     and [sp.pi / 3 - sp.pi / 4, 2 * sp.pi / 3 - sp.pi / 4] == [sp.pi / 12, 5 * sp.pi / 12]
     and sp.simplify(sp.sin(sp.pi / 12) - rA0) == 0 and sp.simplify(sp.cos(sp.pi / 12) - rA1) == 0
     and sp.simplify(sp.sin(5 * sp.pi / 12) - rA1) == 0
     and all(sp.simplify(sp.sin(th_) + sp.cos(th_) - eqA[0]) == 0 for th_ in (sp.pi / 12, 5 * sp.pi / 12)),
     "intención (2): en (A), s = √2 sin(θ + π/4) = √6/2 da sin(θ + π/4) = √3/2; con θ + π/4 ∈ [π/4, 3π/4], "
     "θ + π/4 = π/3 o 2π/3, θ = π/12 o 5π/12; las soluciones (√6 ∓ √2)/4 son sin 15° y cos 15° = sin 75° (sin ángulo doble)",
     en=[("respuestas:intencion", r"En (A), \M{s = \sqrt{2}\sin\left(\theta + \dfrac{\pi}{4}\right)"),
         ("respuestas:intencion", r"Con $\theta + \frac{\pi}{4} \in \left[\frac{\pi}{4}, \frac{3\pi}{4}\right]$: $\theta + \frac{\pi}{4} = \frac{\pi}{3}$"),
         ("respuestas:intencion", r"\M{\theta = \dfrac{\pi}{3} - \dfrac{\pi}{4} = \dfrac{\pi}{12}}")])
c_ = sp.Symbol("c_")
s5, p5 = sp.Rational(5, 4), c_ / 4
c5 = sp.solve(sp.Eq(s5**2, 1 + 2 * p5), c_)
eq5 = evalua(4, -5, sp.Rational(9, 8))
V.confirmar("respuestas:intencion", "s", s5)
V.confirmar("respuestas:intencion", "c", c5[0])
V.confirmar("respuestas:intencion", "p", eq5[1])
V.confirmar("respuestas:intencion", "D", eq5[2])
V.ok(c5 == [sp.Rational(9, 8)] and eq5[0] == s5 and eq5[3] and eq5[4] and eq5[2] == 7 == 25 - 18
     and eq5[1] == sp.Rational(9, 32) and all(0 < r_ < 1 for r_ in eq5[5])
     and [sp.simplify(r_ - v_) for r_, v_ in zip(eq5[5], [(5 - sp.sqrt(7)) / 8, (5 + sp.sqrt(7)) / 8])] == [0, 0]
     and sp.simplify(sum(r_**2 for r_ in eq5[5]) - 1) == 0,
     "intención (2): con −5, s = 5/4, 25/16 = 1 + c/2 da c = 9/8; D = 25 − 18 = 7 > 0, p = 9/32, "
     "raíces (5 ± √7)/8 en (0, 1) con suma de cuadrados 1",
     en=[("respuestas:intencion", r"Con $-5$: $s = \dfrac{5}{4}$"),
         ("respuestas:intencion", r"$D = 5^2 - 4 \cdot 4")])
q5 = sp.radsimp(s5 / sp.sqrt(2))
V.confirmar("respuestas:intencion", "q", q5)
ang = sp.asin(q5) * 180 / sp.pi
notables_sin = {sp.sin(sp.Rational(kv_, nv_) * sp.pi) for nv_ in (1, 2, 3, 4, 5, 6, 8, 10, 12) for kv_ in range(0, nv_ + 1)}
sen_basicos = {sp.sin(sp.Rational(kv_, nv_) * sp.pi) for nv_ in (2, 3, 4, 6, 12)
               for kv_ in range(0, nv_ + 1) if sp.pi / 4 <= sp.Rational(kv_, nv_) * sp.pi <= 3 * sp.pi / 4}
th5 = sp.solveset(sp.Eq(sp.sin(theta + sp.pi / 4), q5), theta, sp.Interval(0, sp.pi / 2))
V.ok(q5 == 5 * sp.sqrt(2) / 8 and sp.simplify(sp.Rational(5, 4) / sp.sqrt(2) - q5) == 0 and q5**2 == sp.Rational(25, 32)
     and q5**2 not in (sp.Rational(1, 2), sp.Rational(3, 4), 1) and sp.sqrt(3) / 2 < q5 < 1
     and abs(float(q5) - 0.884) < 5e-4 and abs(float(sp.sqrt(3) / 2) - 0.866) < 5e-4
     and abs(float(ang) - 62.1144) < 1e-3 and abs(float(180 - ang) - 117.8856) < 1e-3
     and abs(float(ang - 45) - 17.1144) < 1e-3 and abs(float(135 - ang) - 72.8856) < 1e-3
     and len(th5) == 2 and sorted(round(float(t_ * 180 / sp.pi), 1) for t_ in th5) == [17.1, 72.9]
     and all(sp.simplify(sp.sin(t_) + sp.cos(t_) - s5) == 0 for t_ in th5)
     and all(abs(sp.N(q5 - nv_, 30)) > sp.Float("1e-6", 30) for nv_ in notables_sin)
     and {sp.sqrt(2) / 2, sp.sqrt(3) / 2, 1} <= sen_basicos and max(sen_basicos) == 1,
     "intención (2): con −5, sin(θ + π/4) = s/√2 = 5/(4√2) = 5√2/8 ≈ 0.884, de cuadrado 25/32 (no 1/2, 3/4 ni 1); "
     "θ + π/4 ≈ 62.11° o 117.89°, θ ≈ 17.11° o 72.89°; 5√2/8 no es el seno de ningún múltiplo de π/n "
     "(n = 1, 2, 3, 4, 5, 6, 8, 10, 12); en [π/4, 3π/4] los senos notables son √2/2, √3/2 y 1",
     en=[("respuestas:intencion", r"\M{\sin\left(\theta + \dfrac{\pi}{4}\right) = \dfrac{s}{\sqrt{2}}"),
         ("respuestas:intencion", r"$\left(\frac{5\sqrt{2}}{8}\right)^2 = \frac{25}{32}$"),
         ("respuestas:intencion", r"$\theta + \frac{\pi}{4} \approx 62.1^\circ$")])
V.ok(sp.simplify(eqA[0] - sp.sqrt(2) * sp.sqrt(3) / 2) == 0 and qA in sen_basicos and q5 not in sen_basicos,
     "intención (propiedad del oficial): s = √6/2 = √2 · √3/2, así que sin(θ + π/4) = √3/2 es un seno notable; "
     "con −5, sin(θ + π/4) = 5√2/8 no lo es")
V.ok(eqC[3] and not eqC[4],
     "intención, «Si se obtuvo que (C) también cumple»: cumple s² − 2p = 1 pero D < 0")
V.ok(sp.solve(sp.Eq(s5**2, 1 + 2 * c_), c_) == [sp.Rational(9, 32)] and sp.Rational(9, 32) != c5[0],
     "intención, «Si se obtuvo c = 9/32»: con p = c (sin dividir entre a = 4), 25/16 = 1 + 2c da c = 9/32")
V.ok(repite_clave([sp.pi / 12, 5 * sp.pi / 12]) == [] and repite_clave([sp.Rational(9, 8)]) == []
     and repite_clave([sp.Rational(9, 8), q5]) == [] and repite_clave([q5]) == [] and repite_clave([qA]) == [],
     "intención: las respuestas (π/12 y 5π/12; c = 9/8, sin(θ + π/4) = 5√2/8) no son la clave de ningún oficial")
txt_int = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
txt_int = txt_int[txt_int.index(r"\begin{SolucionPractica}{intencion}"):]
txt_pr = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
txt_pr = txt_pr[txt_pr.index(r"\Intencion"):]
V.ok(all("TRI.DOBLE" not in t_ and r"\sin 2" not in t_ for t_ in (txt_int, txt_pr)),
     "intención: no usa el ángulo doble ni cita TRI.DOBLE (orden 101), ni reproduce el método de B2024-1-3 "
     "(sin x cos x = −1/4 ⇒ sin 2x = −1/2, orden 109): θ sale de la suma s por la composición del método general del oficial")


V.fin()
