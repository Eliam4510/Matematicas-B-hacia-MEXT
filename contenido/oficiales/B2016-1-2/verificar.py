"""Verificación de MEXT 2016 · Sección 1 · Pregunta 2 (B2016-1-2)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
alpha, beta, t = V.simbolos("alpha beta t")
n_int = sp.Symbol("n", integer=True)

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
beta_4 = sp.pi / 4 - alpha
prod_of = sp.simplify(sp.expand_trig((sp.tan(alpha) + 1) * (sp.tan(beta_4) + 1)))
ta_s, tb_s = sp.symbols("ta_s tb_s")
# Hipótesis: en (0, π/4) la tangente (creciente, tan 0 = 0, tan π/4 = 1) toma valores en (0, 1),
# y el producto de dos números de (0, 1) es menor que 1: 1 − tan α tan β > 0
V.ok(sp.tan(0) == 0 and sp.tan(sp.pi / 4) == 1
     and sp.simplify(sp.diff(sp.tan(alpha), alpha) - (1 + sp.tan(alpha)**2)) == 0
     and sp.Rational(9, 10) * sp.Rational(9, 10) < 1,
     "en (0, π/4): 0 < tan α, tan β < 1 (tan creciente) y por tanto 1 − tan α tan β > 0",
     en=("solucion", "Como $0 < \\alpha, \\beta < \\dfrac{\\pi}{4}$"))
# Desarrollo de lo pedido, tangente de la suma y sustitución
V.ok(sp.expand((ta_s + 1) * (tb_s + 1)) == sp.expand(ta_s * tb_s + (ta_s + tb_s) + 1),
     "(tan α + 1)(tan β + 1) = tan α tan β + (tan α + tan β) + 1",
     en=("solucion", "(\\tan\\alpha + 1)(\\tan\\beta + 1) = \\tan\\alpha\\tan\\beta + (\\tan\\alpha + \\tan\\beta) + 1"))
V.ok(sp.simplify(sp.expand_trig(sp.tan(alpha + beta_4)) - 1) == 0 and sp.tan(sp.pi / 4) == 1
     and sp.simplify(sp.solve(sp.Eq((ta_s + tb_s) / (1 - ta_s * tb_s), 1), tb_s)[0]
                     - sp.solve(sp.Eq(ta_s + tb_s, 1 - ta_s * tb_s), tb_s)[0]) == 0,
     "tan(α + β) = tan(π/4) = 1 equivale (con 1 − tan α tan β ≠ 0) a tan α + tan β = 1 − tan α tan β",
     en=[("solucion", "\\tan(\\alpha + \\beta) = \\tan\\dfrac{\\pi}{4} = 1"),
         ("solucion", "multiplicar por $1 - \\tan\\alpha\\tan\\beta \\neq 0$")])
V.ok(sp.expand(ta_s * tb_s + (1 - ta_s * tb_s) + 1) == 2 and prod_of == 2,
     "sustituyendo tan α + tan β = 1 − tan α tan β: el producto vale 2 (comprobado también con β = π/4 − α)",
     en=("solucion", "Sustituyendo:"))

V.clave([2])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
# Generalización: α + β = π/4 + nπ ⇒ (tan α + 1)(tan β + 1) = 2
beta_n = sp.pi / 4 + n_int * sp.pi - alpha
V.ok(sp.simplify(sp.expand_trig((sp.tan(alpha) + 1) * (sp.tan(beta_n) + 1))) == 2,
     "generalización a α + β = π/4 + nπ")

# Generalización a tan(α + β) = t ≠ 0
tan_b_t = sp.simplify(sp.expand_trig((t - sp.tan(alpha)) / (1 + t * sp.tan(alpha))))
expr_t = sp.simplify((sp.tan(alpha) + 1 / t) * (tan_b_t + 1 / t))
V.ok(sp.simplify(expr_t - (1 + 1 / t**2)) == 0 and sp.simplify(expr_t.subs(t, 1)) == 2,
     "generalización tan(α+β) = t: (tan α + 1/t)(tan β + 1/t) = 1 + 1/t² (para t = 1 da 2)",
     en=[("solucion", "\\tan\\alpha + \\tan\\beta = t(1 - \\tan\\alpha\\tan\\beta)"),
         ("solucion", "Al desarrollar $\\left(\\tan\\alpha + \\dfrac{1}{t}\\right)")])

# Comprobación límite y α = β = π/8
V.ok(sp.limit((sp.tan(alpha) + 1) * (sp.tan(sp.pi / 4 - alpha) + 1), alpha, 0, "+") == 2,
     "límite α → 0⁺, β → π/4⁻ da 2",
     en=("solucion", "Límite $\\alpha \\to 0^+$"))
V.ok(sp.simplify(sp.tan(sp.pi / 8) - (sp.sqrt(2) - 1)) == 0
     and sp.simplify((sp.tan(sp.pi / 8) + 1)**2) == 2,
     "caso simétrico α = β = π/8: tan(π/8) = √2 − 1 y (√2 − 1 + 1)² = 2",
     en=("solucion", "Caso $\\alpha = \\beta = \\dfrac{\\pi}{8}$"))

# Método general: β = π/4 − α
V.ok(sp.simplify((1 + sp.tan(alpha)) * (1 + (1 - sp.tan(alpha)) / (1 + sp.tan(alpha)))) == 2
     and sp.simplify(sp.expand_trig(sp.tan(sp.pi / 4 - alpha)) - (1 - sp.tan(alpha)) / (1 + sp.tan(alpha))) == 0,
     "método general: tan β = (1 − tan α)/(1 + tan α) y el producto vale 2")

# Trampa: de tan(α + β) = 1 sale ta + tb + ta·tb = 1 (no el producto pedido, que lleva además un 1);
# con el denominador equivocado 1 + ta·tb sale 2 + 2·ta·tb, que depende de α
V.ok(sp.expand((ta_s + 1) * (tb_s + 1)) == sp.expand(ta_s * tb_s + ta_s + tb_s + 1)
     and sp.expand((ta_s * tb_s + 1 + ta_s * tb_s) + 1) == 2 + 2 * ta_s * tb_s
     and sp.simplify((sp.tan(alpha) * sp.tan(beta_4)).diff(alpha)) != 0,
     "Trampa: ta + tb + ta·tb = 1 no es el producto pedido (falta el 1); con 1 + ta·tb en el denominador sale 2 + 2·ta·tb, "
     "que depende de α (ta·tb no es constante)")
# Comprobación de la Trampa: 0 < ta, tb < 1 ⇒ cada factor ta + 1, tb + 1 pertenece a (1, 2) ⇒ el producto pertenece a (1, 4),
# luego 1 queda excluido. Se prueba la cota, no unos puntos: tan 0 = 0, tan π/4 = 1 y (tan x)' = 1 + tan² x > 0 dan
# 0 < tan < 1 en (0, π/4); para x, y en (1, 2): x·y − 1 = (x − 1)·y + (y − 1) > 0 y 4 − x·y = 2·(2 − x) + x·(2 − y) > 0.
fx, fy = sp.symbols("fx fy", positive=True)
V.ok(sp.tan(0) == 0 and sp.tan(sp.pi / 4) == 1
     and sp.simplify(sp.diff(sp.tan(alpha), alpha) - (1 + sp.tan(alpha)**2)) == 0
     and sp.expand(fx * fy - 1 - ((fx - 1) * fy + (fy - 1))) == 0
     and sp.expand(4 - fx * fy - (2 * (2 - fx) + fx * (2 - fy))) == 0
     and 1 < prod_of < 4 and prod_of != 1,
     "Comprobación de la Trampa: tan creciente de 0 a 1 en (0, π/4) ⇒ cada factor tan + 1 ∈ (1, 2); "
     "con x, y ∈ (1, 2): x·y − 1 = (x − 1)·y + (y − 1) > 0 y 4 − x·y = 2(2 − x) + x(2 − y) > 0, luego el producto ∈ (1, 4) y 1 queda excluido "
     "(el valor real, 2, cae dentro)")

# Lo que te llevas, regla 1: con tan(α + β) = t, ta + tb = t(1 − ta·tb); toda expresión polinómica simétrica en
# ta y tb (teorema fundamental de los polinomios simétricos: polinomio en s = ta + tb y p = ta·tb) se escribe solo con p
t_gen = sp.Symbol("t")
from sympy.polys.polyfuncs import symmetrize  # noqa: E402
ejemplo_sim = ta_s**3 + tb_s**3 + 2 * ta_s * tb_s + ta_s + tb_s
sim, resto, defs = symmetrize(ejemplo_sim, [ta_s, tb_s], formal=True)
(s1, _), (s2, _) = defs
solo_p = sp.expand(sim.subs(s1, t_gen * (1 - s2)))
V.ok(resto == 0 and not solo_p.has(s1) and solo_p.free_symbols <= {t_gen, s2}
     and sp.simplify(sp.solve(sp.Eq(ta_s + tb_s, t_gen * (1 - ta_s * tb_s)), tb_s)[0]
                     - (t_gen - ta_s) / (1 + t_gen * ta_s)) == 0,
     "regla 1: con ta + tb = t(1 − ta·tb), un polinomio simétrico (ejemplo ta³ + tb³ + 2·ta·tb + ta + tb) queda solo en función de p = ta·tb")

# Regla 3: el límite α → 0⁺, β → c⁻ exige cos c ≠ 0 y el caso simétrico cos(c/2) ≠ 0.
# Con c = π/2 (cos c = 0) tan β → ∞: el límite no da un valor; con c = π (cos(c/2) = 0) el caso α = β = c/2 no tiene tangente.
# Con c = π/4 ambas hipótesis se cumplen y las dos comprobaciones dan el valor 2.
c_lim, c_sim, c_ok = sp.pi / 2, sp.pi, sp.pi / 4
V.ok(sp.cos(c_lim) == 0 and sp.limit(sp.tan(c_lim - alpha), alpha, 0, "+") == sp.oo
     and sp.cos(c_sim) != 0 and sp.cos(c_sim / 2) == 0 and sp.tan(c_sim / 2) == sp.zoo
     and sp.cos(c_ok) != 0 and sp.cos(c_ok / 2) != 0
     and sp.limit((sp.tan(alpha) + 1) * (sp.tan(c_ok - alpha) + 1), alpha, 0, "+") == 2
     and sp.simplify((sp.tan(c_ok / 2) + 1)**2) == 2,
     "regla 3: con c = π/2 (cos c = 0) el límite diverge y con c = π (cos(c/2) = 0) el caso simétrico no existe; con c = π/4 ambas comprobaciones dan 2")

# Citas a otros problemas, contra su enunciado y su clave en datos/problemas.csv
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(r"tan(\alpha + \beta)" in r_csv["B2025-1-4"]["enunciado"] and "40" in r_csv["B2025-1-4"]["clave"],
     "cita B2025-1-4 verificada contra CSV (subtema TRI.TANSUM)")
# B2010-5: θ = π − (α + β), tan α = 2/(1 − t), tan β = 1/(1 + t) leídas de coordenadas ⇒ tan θ = (t + 3)/(t² + 1) (E = 3, F = 1)
tt = sp.Symbol("tt", real=True)
tan_th10 = sp.simplify(-(2 / (1 - tt) + 1 / (1 + tt)) / (1 - 2 / (1 - tt) * 1 / (1 + tt)))
cl10 = [c.strip() for c in r_csv["B2010-5"]["clave"].split("|")]
V.ok(r"\theta = \angle APB" in r_csv["B2010-5"]["enunciado"] and sp.simplify(tan_th10 - (tt + 3) / (tt**2 + 1)) == 0
     and cl10[4] == "3" and cl10[5] == "1",
     "cita B2010-5: θ = π − (α + β), tan θ = −tan(α + β) = (t + 3)/(t² + 1), como en su clave (E = 3, F = 1)")
# B2006-3 y B2020-1-5: ángulo entre dos rectas por la tangente de la diferencia de las inclinaciones
m_a, m_b = 6 * sp.Symbol("p", positive=True)**2, sp.Rational(3, 2) * sp.Symbol("p", positive=True)**2
pp = sp.Symbol("p", positive=True)
m20 = 2 - sp.sqrt(3)
V.ok("angle formed by" in r_csv["B2006-3"]["enunciado"]
     and sp.simplify((m_a - m_b) / (1 + m_a * m_b) - 9 * pp**2 / (2 * (9 * pp**4 + 1))) == 0
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in r_csv["B2006-3"]["clave"]
     and "between the two lines" in r_csv["B2020-1-5"]["enunciado"]
     and sp.simplify((m20 - (-m20)) / (1 + m20 * (-m20)) - sp.tan(sp.pi / 6)) == 0
     and r_csv["B2020-1-5"]["clave"] == r"\dfrac{\pi}{6}",
     "citas B2006-3 y B2020-1-5: ángulo entre dos rectas con la tangente de la diferencia, como en sus claves")
# B2014-1-1: sin θ y cos θ raíces; se liga su suma y su producto por la identidad (sin θ + cos θ)² = 1 + 2 sin θ cos θ
th_ = sp.Symbol("th", real=True)
V.ok(r"\sin\theta" in r_csv["B2014-1-1"]["enunciado"] and r"\cos\theta" in r_csv["B2014-1-1"]["enunciado"]
     and sp.simplify((sp.sin(th_) + sp.cos(th_))**2 - (1 + 2 * sp.sin(th_) * sp.cos(th_))) == 0,
     "cita B2014-1-1: suma y producto de sin θ y cos θ ligados por (sin θ + cos θ)² = 1 + 2 sin θ cos θ")

# =============================================================================================
# 3. Prácticas y respuestas (ninguna repite claves oficiales de TRI.TANSUM: 2, 40/9)
# =============================================================================================
oficiales_subtema = {sp.Integer(2), sp.Rational(40, 9)}

# Gemela: α + β = π/3 ⇒ (√3 tan α + 1)(√3 tan β + 1) = 4
beta_3 = sp.pi / 3 - alpha
prod_g = sp.simplify(sp.expand_trig((sp.sqrt(3) * sp.tan(alpha) + 1) * (sp.sqrt(3) * sp.tan(beta_3) + 1)))
V.ok(prod_g == 4 and prod_g not in oficiales_subtema,
     "gemela: α + β = π/3 ⇒ (√3 tan α + 1)(√3 tan β + 1) = 4 ≠ 2, 40/9",
     en=[("respuestas", "En $\\left(0, \\dfrac{\\pi}{3}\\right)$ valen"),
         ("respuestas", "\\dfrac{\\tan\\alpha + \\tan\\beta}{1 - \\tan\\alpha\\tan\\beta} = \\tan\\dfrac{\\pi}{3}"),
         ("respuestas", "\\tan\\alpha + \\tan\\beta = \\sqrt{3}(1 - \\tan\\alpha\\tan\\beta)"),
         ("respuestas", "\\sqrt{3}(\\tan\\alpha + \\tan\\beta) = 3 - 3\\tan\\alpha\\tan\\beta"),
         ("respuestas", "Sumando $1$: $3\\tan\\alpha\\tan\\beta"),
         ("respuestas", "(\\sqrt{3}\\tan\\alpha + 1)(\\sqrt{3}\\tan\\beta + 1) = 4")])
V.ok(sp.simplify((sp.sqrt(3) * sp.tan(sp.pi / 6) + 1)**2) == 4,
     "gemela «Si se obtuvo 2»: con α = β = π/6 da 4")

# Variación: tan α = 1/3, (1 + tan α)(1 + tan β) = 2 ⇒ tan β = 1/2, α + β = π/4
tb_v = sp.solve(sp.Eq((1 + sp.Rational(1, 3)) * (1 + t), 2), t)[0]
V.confirmar("respuestas", "tan_a", sp.Rational(1, 3))
V.confirmar("respuestas", "tan_b", tb_v)
ang_v = sp.atan(sp.Rational(1, 3)) + sp.atan(tb_v)
V.ok(tb_v == sp.Rational(1, 2)
     and sp.Rational(1, 3) < 1 and tb_v < 1
     and 0 < float(sp.N(ang_v)) < float(sp.N(sp.pi / 2))
     and sp.expand_trig(sp.tan(ang_v)) == 1
     and abs(float(sp.N(ang_v - sp.pi / 4, 30))) < 1e-20
     and tb_v not in oficiales_subtema and sp.pi / 4 not in oficiales_subtema,
     "variación: tan β = 1/2 y α + β = π/4",
     en=[("respuestas", "\\left(1 + \\dfrac{1}{3}\\right)(1 + \\tan\\beta) = 2"),
         ("respuestas", "1 + \\tan\\beta = \\dfrac{3}{2}"),
         ("respuestas", "\\tan(\\alpha + \\beta) = \\dfrac{\\frac{1}{3} + \\frac{1}{2}}{1 - \\frac{1}{3}\\cdot\\frac{1}{2}}"),
         ("respuestas", "Como $0 < \\tan\\alpha < 1$ y $0 < \\tan\\beta < 1$"),
         ("respuestas", "Por tanto $0 < \\alpha + \\beta < \\dfrac{\\pi}{2}$")])

# Transferencia: P(1, 2), Q(1, 3) ⇒ tan α = 2, tan β = 3, tan(α + β) = −1, α + β = 3π/4
V.confirmar("respuestas", "tan_a", 2)
V.confirmar("respuestas", "tan_b", 3)
tan_sum_t = sp.Rational(2 + 3, 1 - 2 * 3)
ang_sum_t = sp.atan(2) + sp.atan(3)
V.ok(tan_sum_t == -1
     and float(sp.N(sp.pi / 2)) < float(sp.N(ang_sum_t)) < float(sp.N(sp.pi))
     and sp.expand_trig(sp.tan(ang_sum_t)) == -1
     and abs(float(sp.N(ang_sum_t - 3 * sp.pi / 4, 30))) < 1e-20
     and tan_sum_t not in oficiales_subtema and 3 * sp.pi / 4 not in oficiales_subtema,
     "transferencia: tan(α + β) = −1 y α + β = 3π/4 (en (π/2, π))",
     en=[("respuestas", "Por coordenadas de $\\mathrm{P}(1, 2)$"),
         ("respuestas", "\\tan(\\alpha + \\beta) = \\dfrac{2 + 3}{1 - 2\\cdot 3}"),
         ("respuestas", "Como $\\tan\\alpha = 2 > 1$"),
         ("respuestas", "Sumando: $\\dfrac{\\pi}{2} < \\alpha + \\beta < \\pi$"),
         ("respuestas", "En $\\left(\\dfrac{\\pi}{2}, \\pi\\right)$, la única solución")])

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


# --- Combinada: TRI.TANSUM (parejas que suman 45°) + LOG.PROP (suma de logaritmos = logaritmo del producto)
grado = sp.pi / 180
fk = lambda kk: 1 + sp.tan(kk * grado)  # noqa: E731
ND = 50                                                            # dígitos de las comprobaciones numéricas
parejas = [(kk, 45 - kk) for kk in range(1, 23)]
V.ok(sp.simplify(prod_of - 2) == 0
     and all(abs(sp.N(fk(a_) * fk(b_) - 2, ND)) < sp.Float("1e-45", ND) for a_, b_ in parejas)
     and all(a_ + b_ == 45 for a_, b_ in parejas),
     "combinada: (1 + tan k°)(1 + tan(45 − k)°) = 2 para k = 1, …, 22 (la identidad del oficial, con 50 dígitos)",
     en=("respuestas:combinada", r"Si $\alpha + \beta = 45^\circ$, entonces"))
V.ok(len(parejas) == 22 and sorted(sum(([a_, b_] for a_, b_ in parejas), [])) == list(range(1, 45))
     and 45 not in sum(([a_, b_] for a_, b_ in parejas), []) and len({a_ for a_, _ in parejas}) == 22,
     "combinada: los ángulos 1°, …, 44° se reparten en 22 parejas (k, 45 − k) y el de 45° queda solo",
     en=("respuestas:combinada", r"forman 22 parejas"))
prod44 = sp.prod([fk(kk) for kk in range(1, 45)])
prod45 = prod44 * fk(45)
V.ok(abs(sp.N(prod44 / 2**22 - 1, ND)) < sp.Float("1e-40", ND) and fk(45) == 2
     and abs(sp.N(prod45 / 2**23 - 1, ND)) < sp.Float("1e-40", ND),
     "combinada: Π_{k=1}^{44}(1 + tan k°) = 2²² y, con el factor de 45° (= 2), Π_{k=1}^{45} = 2²³ (50 dígitos)",
     en=("respuestas:combinada", r"(1 + \tan 1^\circ)(1 + \tan 2^\circ)\cdots(1 + \tan 44^\circ) = 2^{22}"))
S_suma = sum(sp.log(fk(kk), 2) for kk in range(1, 46))
V.ok(abs(sp.N(S_suma - sp.log(prod45, 2), ND)) < sp.Float("1e-40", ND)
     and abs(sp.N(S_suma - 23, ND)) < sp.Float("1e-40", ND)
     and all(abs(sp.N(sp.log(fk(a_), 2) + sp.log(fk(b_), 2) - 1, ND)) < sp.Float("1e-40", ND) for a_, b_ in parejas),
     "combinada (1): la suma de logaritmos es el logaritmo del producto y vale 23 (cada pareja suma 1 y el de 45° suma 1)",
     en=("respuestas:combinada", r"\M{S = \log_2\bigl[(1 + \tan 1^\circ)"))
V.ok(sp.simplify(sp.log(2**22 * 2, 2) - 23) == 0 and sp.log(2**22, 2) == 22,
     "combinada (1): log₂(2²² · 2) = log₂ 2²³ = 23",
     en=("respuestas:combinada", r"S = \log_2\bigl(2^{22} \cdot 2\bigr)"))
b_ = sp.Symbol("b_", positive=True)
sol_b = sp.solve(sp.Eq(22 * sp.log(2) / sp.log(b_), 2), b_)
B_suma = sum(sp.log(fk(kk), 2048) for kk in range(1, 45))
V.ok(sol_b == [2048] and 2**11 == 2048
     and abs(sp.N(B_suma - sp.log(prod44, 2048), ND)) < sp.Float("1e-40", ND)
     and abs(sp.N(B_suma - 2, ND)) < sp.Float("1e-40", ND),
     "combinada (2): log_b 2²² = 22 log_b 2 = 2 tiene la única solución b = 2¹¹ = 2048 con b > 1; "
     "con b = 2048 la suma de los 44 logaritmos vale 2 (50 dígitos)",
     en=[("respuestas:combinada", r"(2) La suma es \M{\log_b\bigl[(1 + \tan 1^\circ)"),
         ("respuestas:combinada", r"\M{\log_b 2^{22} = 22\log_b 2 = 2}")])
V.ok(sp.Rational(1, 11) * 11 == 1 and sp.simplify(sp.log(2048, 2) - 11) == 0
     and sp.simplify(sp.log(2, 2048) - sp.Rational(1, 11)) == 0
     and sp.simplify(1 / sp.log(2, 2048) - sp.log(2048, 2)) == 0,
     "combinada (2): log_b 2 = 1/11 ⇔ log₂ b = 11 (reciprocidad), luego b = 2¹¹",
     en=("respuestas:combinada", r"\M{\log_2 b = \dfrac{1}{\log_b 2} = 11}"))
V.ok(sp.simplify(sp.log(2**22, 2**11) - 2) == 0 and sp.Rational(22, 11) == 2,
     "combinada (2), comprobación: log_{2¹¹} 2²² = (22/11) log₂ 2 = 2",
     en=("respuestas:combinada", r"Comprobación: \M{\log_{2^{11}} 2^{22}"))
V.ok(sp.log(2**22, 2) == 22 != 23 and sp.log(fk(45), 2) == 1
     and sp.simplify(sp.log(2**22, 2**44) - 2) != 0 and (2**11)**2 == 2**22,
     "combinada, «Si se obtuvo»: sin el factor de 45° la suma sería 22 (no 23); con b = 2⁴⁴ la suma vale 1/2, no 2 (b² = 2²² da 2¹¹)")
V.ok(repite_clave([23]) == [] and repite_clave([2048]) == [] and repite_clave([23, 2048]) == [],
     "combinada: las respuestas (S = 23, b = 2048) no son la clave de ningún oficial")

# --- Intención: (m tan α + 1)(m tan β + 1) con α + β = π/6 es constante solo si m = tan(α + β) = 1/√3
m_, ta_, tb_, tt_ = V.simbolos("m_ ta_ tb_ tt_")
t6 = sp.tan(sp.pi / 6)
P = lambda mm, aa: (mm * sp.tan(aa) + 1) * (mm * sp.tan(sp.pi / 6 - aa) + 1)  # noqa: E731
V.ok(t6 == 1 / sp.sqrt(3)
     and sp.simplify(sp.expand_trig(P(1 / sp.sqrt(3), alpha)) - sp.Rational(4, 3)) == 0
     and all(abs(sp.N(P(1 / sp.sqrt(3), sp.Rational(n_, 100)) - sp.Rational(4, 3), ND)) < sp.Float("1e-45", ND)
             for n_ in (1, 7, 23, 31, 41, 52)),
     "intención (1): (tan α/√3 + 1)(tan β/√3 + 1) = 4/3 para todo α (simbólico y en seis valores con 50 dígitos)",
     en=[("respuestas:intencion", r"(1) Sea $u = \tan\alpha\tan\beta$"),
         ("respuestas:intencion", r"\SigA{= \dfrac{u}{3} + \dfrac{1 - u}{3} + 1}"),
         ("respuestas:intencion", r"\Ini{\left(\dfrac{\tan\alpha}{\sqrt{3}} + 1\right)")])
V.ok(sp.simplify(sp.expand_trig(sp.tan(alpha) + sp.tan(sp.pi / 6 - alpha)
                                - (1 / sp.sqrt(3)) * (1 - sp.tan(alpha) * sp.tan(sp.pi / 6 - alpha)))) == 0
     and sp.expand(ta_ * tb_ / 3 + ((1 - ta_ * tb_) / sp.sqrt(3)) / sp.sqrt(3) + 1
                   - (ta_ * tb_ / 3 + sp.Rational(1, 3) * (1 - ta_ * tb_) + 1)) == 0
     and sp.expand(ta_ * tb_ / 3 + sp.Rational(1, 3) * (1 - ta_ * tb_) + 1 - sp.Rational(4, 3)) == 0,
     "intención (1): tan α + tan β = (1/√3)(1 − tan α tan β) con α + β = π/6; sustituida en el desarrollo, tan α tan β se cancela y queda 1/3 + 1")
ta_p = sp.sqrt(3) / 5                                              # par de comprobación: tan α = √3/5
a_p = sp.atan(ta_p)
tb_p = sp.radsimp((t6 - ta_p) / (1 + t6 * ta_p))                 # tan(π/6 − α)
V.ok(0 < float(ta_p) < float(t6) and 0 < float(a_p) < float(sp.pi / 6)
     and sp.simplify(tb_p - sp.sqrt(3) / 9) == 0
     and sp.simplify((t6 - ta_p) - 2 / (5 * sp.sqrt(3))) == 0 and 1 + t6 * ta_p == sp.Rational(6, 5)
     and abs(sp.N(sp.tan(sp.pi / 6 - a_p) - sp.sqrt(3) / 9, ND)) < sp.Float("1e-45", ND),
     "intención (1): tan α = √3/5 < √3/3 da 0 < α < π/6, y tan β = tan(π/6 − α) = (2/(5√3))/(6/5) = √3/9",
     en=[("respuestas:intencion", r"Comprobación con $\tan\alpha = \dfrac{\sqrt{3}}{5}$"),
         ("respuestas:intencion", r"\M{\tan\beta = \tan\left(\dfrac{\pi}{6} - \alpha\right)")])
V.ok((sp.Rational(1, 5) + 1) * (sp.Rational(1, 9) + 1) == sp.Rational(4, 3)
     and sp.simplify(ta_p / sp.sqrt(3) - sp.Rational(1, 5)) == 0 and sp.simplify(tb_p / sp.sqrt(3) - sp.Rational(1, 9)) == 0
     and abs(sp.N(P(1 / sp.sqrt(3), a_p) - sp.Rational(4, 3), ND)) < sp.Float("1e-45", ND),
     "intención (1): con ese par, (1/5 + 1)(1/9 + 1) = (6/5)(10/9) = 4/3",
     en=("respuestas:intencion", r"\M{\left(\dfrac{1}{5} + 1\right)\left(\dfrac{1}{9} + 1\right)"))
v_par = sp.Rational(16, 15) + 14 * sp.sqrt(3) / 45
V.ok(sp.simplify((1 + ta_p) * (1 + tb_p) - v_par) == 0
     and sp.simplify(1 + ta_p + tb_p + ta_p * tb_p - (1 + 14 * sp.sqrt(3) / 45 + sp.Rational(1, 15))) == 0
     and abs(sp.N(P(1, a_p) - v_par, ND)) < sp.Float("1e-45", ND) and 1.605 < float(v_par) < 1.6065,
     "intención (2): con factor 1 y tan α = √3/5 (tan β = √3/9), el producto vale 1 + 14√3/45 + 1/15 = 16/15 + 14√3/45 ≈ 1.606",
     en=[("respuestas:intencion", r"(2) Con el mismo par"),
         ("respuestas:intencion", r"\SigA{= 1 + \dfrac{14\sqrt{3}}{45} + \dfrac{1}{15}")])
v_lim = sp.limit(P(1, alpha), alpha, 0, "+")
V.ok(sp.simplify(v_lim - (1 + sp.sqrt(3) / 3)) == 0 and 1.57 < float(v_lim) < 1.58
     and sp.simplify(sp.tan(sp.pi / 6) - 1 / sp.sqrt(3)) == 0,
     "intención (2): cuando α → 0⁺ el producto con factor 1 tiende a 1 + √3/3 ≈ 1.577",
     en=[("respuestas:intencion", r"Si $\alpha \to 0^+$"),
         ("respuestas:intencion", r"\Ini{(1 + \tan\alpha)(1 + \tan\beta)}{\to"),
         ("respuestas:intencion", r"\SigA{= 1 + \dfrac{\sqrt{3}}{3} \approx 1.577}")])
V.ok(sp.simplify(v_par - v_lim - (3 - sp.sqrt(3)) / 45) == 0 and 3 - sp.sqrt(3) > 0
     and abs(float(P(1, sp.Rational(1, 10))) - float(P(1, sp.Rational(2, 10)))) > 1e-3,
     "intención (2): el valor en el par menos el límite es (3 − √3)/45 ≠ 0; un producto constante tendría ese mismo límite "
     "(además, con factor 1 el producto cambia con α: α = 0.1 y 0.2)",
     en=("respuestas:intencion", r"Si el producto fuera constante, su límite"))
# Identidad general y condición m = tan(α + β)
tg = sp.tan(alpha + beta)
ab_ = sp.tan(alpha) * sp.tan(beta)
tb_de_ta = (t6 - ta_) / (1 + t6 * ta_)                          # tan(π/6 − α) con tan α = ta_
V.ok(sp.simplify(sp.expand_trig(sp.tan(sp.pi / 6 - alpha)) - (t6 - sp.tan(alpha)) / (1 + t6 * sp.tan(alpha))) == 0
     and sp.simplify((m_ * ta_ + 1) * (m_ * tb_de_ta + 1) - (m_ * (m_ - t6) * ta_ * tb_de_ta + m_ * t6 + 1)) == 0
     and sp.expand(ta_ * tb_ * m_**2 + m_ * (tt_ * (1 - ta_ * tb_)) + 1
                   - (m_ * (m_ - tt_) * ta_ * tb_ + m_ * tt_ + 1)) == 0,
     "intención (general): (m tan α + 1)(m tan β + 1) = m(m − t) tan α tan β + m t + 1 con t = tan(α + β)",
     en=[("respuestas:intencion", r"En general, con $t = \tan(\alpha + \beta)$, $u ="),
         ("respuestas:intencion", r"\SigA{= m(m - t)\,u + mt + 1}")])
P_u = lambda mm, uu: mm * (mm - t6) * uu + mm * t6 + 1  # noqa: E731
u_p = sp.simplify(ta_p * tb_p)
V.ok(u_p == sp.Rational(1, 15)
     and sp.simplify(P_u(1, m_) - ((1 - sp.sqrt(3) / 3) * m_ + 1 + sp.sqrt(3) / 3)) == 0
     and sp.simplify(P_u(1, u_p) - v_par) == 0 and sp.simplify(P_u(1, 0) - v_lim) == 0 and 1 - sp.sqrt(3) / 3 > 0,
     "intención (general): con m = 1 y t = 1/√3, P = (1 − √3/3)u + 1 + √3/3 (coeficiente positivo); "
     "u = 1/15 da el valor del par y u = 0 el límite",
     en=("respuestas:intencion", r"Con $m = 1$ y $t = \dfrac{1}{\sqrt{3}}$"))
V.ok(sp.solve(sp.Eq(P_u(m_, u_p), P_u(m_, 0)), m_) in ([0, 1 / sp.sqrt(3)], [1 / sp.sqrt(3), 0], [0, sp.sqrt(3) / 3], [sp.sqrt(3) / 3, 0])
     and all(sp.simplify(sp.Rational(1) + tv_**2 - val_) == 0
             for tv_, val_ in ((1, 2), (sp.sqrt(3), 4), (1 / sp.sqrt(3), sp.Rational(4, 3)))),
     "intención (general): igualar el valor en el par (u = 1/15) y el límite α → 0⁺ (u → 0) da m(m − 1/√3) = 0, es decir, m = 0 o m = tan(α + β); "
     "con m = t el valor es 1 + t²: 2 (oficial), 4 (gemela) y 4/3 (aquí)",
     en=("respuestas:intencion", r"El término en $u$ desaparece"))
V.ok(sp.simplify(v_par - sp.Rational(4, 3)) != 0 and abs(sp.N(P(1, a_p) - sp.Rational(4, 3), ND)) > sp.Float("0.1", ND),
     "intención, «Si se obtuvo 4/3 también en (2)»: con factor 1 y tan α = √3/5 el producto es 16/15 + 14√3/45 ≠ 4/3")
V.ok(repite_clave([sp.Rational(4, 3)]) == [] and repite_clave([v_par, v_lim]) == [] and repite_clave([v_par]) == [],
     "intención: las respuestas (4/3; 16/15 + 14√3/45 y 1 + √3/3) no son la clave de ningún oficial")


# --- Gemela: propiedad del oficial (el factor de los paréntesis es tan(α + β))
V.ok(sp.tan(sp.pi / 3) == sp.sqrt(3) and sp.tan(sp.pi / 4) == 1
     and sp.simplify(sp.expand_trig((sp.sqrt(3) * sp.tan(alpha) + 1) * (sp.sqrt(3) * sp.tan(sp.pi / 3 - alpha) + 1))) == 4 == 1 + sp.tan(sp.pi / 3)**2,
     "gemela conserva la propiedad: el factor √3 es tan(α + β) = tan π/3 (en el oficial, 1 = tan π/4) y el producto vale 1 + t² = 4")

V.fin()
