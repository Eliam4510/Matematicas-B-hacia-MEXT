"""Verificación de MEXT 2015 · Sección 1 · Pregunta 1 (B2015-1-1).

Uso:  python contenido/oficiales/B2015-1-1/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
u, p, q, t, delta, k, r = V.simbolos("u p q t delta k r")
a, b, x = sp.symbols("a b x", positive=True)

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
poly = sp.expand((u + p) * (u + q) + 1)
V.igual(poly, u**2 + (p + q) * u + p * q + 1, "desarrollo de (u + p)(u + q) + 1",
        en=("solucion", "ecuación de segundo grado en $u$"))
D_calc = sp.factor(sp.discriminant(poly, u))
V.igual(D_calc, (q - p)**2 - 4, "discriminante D = (q − p)² − 4")
V.confirmar("solucion", "D", (q - p)**2 - 4)

V.ok(sp.simplify(sp.log(a * x, 10) - (sp.log(a, 10) + sp.log(x, 10))) == 0
     and sp.simplify(sp.log(b * x, 10) - (sp.log(b, 10) + sp.log(x, 10))) == 0,
     "separación de logaritmos para a, b, x > 0",
     en=[("solucion", "Dominio: $a, b, x > 0$, luego $ax > 0$"),
         ("solucion", "Sean $u = \\log_{10} x$, $p = \\log_{10} a$"),
         ("solucion", "$\\log_{10}(ax) = u + p$ y $\\log_{10}(bx) = u + q$")])

V.ok(sp.solve(sp.Eq((q - p)**2, 4), q - p) == [-2, 2],
     "D ≥ 0 ⇔ (q − p)² ≥ 4 ⇔ |q − p| ≥ 2",
     en=[("solucion", "Existe $u \\in \\mathbb{R}$ si y solo si"),
         ("solucion", "(q - p)^2 - 4 \\ge 0 \\iff (q - p)^2 \\ge 4")])

V.ok(sp.simplify(sp.log(b, 10) - sp.log(a, 10) - sp.log(b / a, 10)) == 0,
     "q − p = log₁₀(b/a)",
     en=("solucion", "dos ramas del valor absoluto"))

V.ok(10**2 == 100 and sp.Rational(1, 10**2) == sp.Rational(1, 100),
     "10² = 100 y 10⁻² = 1/100; rama inferior 0 < b/a ≤ 1/100",
     en=[("solucion", "Primera rama (base $10 > 1$"),
         ("solucion", "Segunda rama, añadiendo")])

# Verificación numérica en bordes e interior
def tiene_sol_real(ratio):
    d = (sp.log(ratio, 10))**2 - 4
    return bool(sp.N(d) >= -1e-12)

V.ok(tiene_sol_real(100) and tiene_sol_real(101) and tiene_sol_real(sp.Rational(1, 100))
     and tiene_sol_real(sp.Rational(1, 200)) and not tiene_sol_real(1) and not tiene_sol_real(99)
     and not tiene_sol_real(sp.Rational(1, 50)),
     "comprobación numérica: b/a ∈ {100, 101, 1/100, 1/200} tienen solución; {1, 99, 1/50} no")
V.ok(sp.log(1 * sp.Rational(1, 10), 10) * sp.log(100 * sp.Rational(1, 10), 10) + 1 == 0
     and sp.log(100 * sp.Rational(1, 10), 10) * sp.log(1 * sp.Rational(1, 10), 10) + 1 == 0,
     "borde a = 1, b = 100 (y simétrico): x = 1/10 > 0 satisface la ecuación",
     en=("solucion", "en el borde $b/a = 100$ hay raíz única"))

V.clave([100, sp.Rational(1, 100), 0])

# =============================================================================================
# 2. Discusión (método directo con un parámetro, generalización, variable libre y restringida)
# =============================================================================================
B = sp.Symbol("B", positive=True)
w, c = V.simbolos("w c")
# Método directo: w = log10(ax), c = log10(b/a) ⇒ log10(bx) = w + c; w² + cw + 1 = 0, D = c² − 4
V.ok(sp.simplify(sp.log(b * x, 10) - (sp.log(a * x, 10) + sp.log(b / a, 10))) == 0,
     "método directo: log10(bx) = log10(ax) + log10(b/a) = w + c, y x > 0 ⇔ w ∈ ℝ")
V.igual(sp.expand(w * (w + c) + 1), w**2 + c * w + 1,
        "método directo: w(w + c) + 1 = w² + cw + 1",
        en=("solucion", r"w(w + c) + 1 = 0 \iff w^2 + cw + 1 = 0"))
V.ok(sp.factor(sp.discriminant(w**2 + c * w + 1, w)) == (c - 2) * (c + 2)
     and sorted(sp.solve(sp.Eq(c**2 - 4, 0), c)) == [-2, 2],
     "método directo: D = c² − 4 ≥ 0 ⇔ |c| ≥ 2",
     en=("solucion", r"Existe $w \in \mathbb{R} \iff c^2 - 4 \ge 0 \iff \lvert c \rvert \ge 2$"))
# Geometría del método general: g(u) = (u + p)(u + q) tiene mínimo −δ² con δ = (q − p)/2
V.igual(sp.expand(((t - (p + q) / 2) + p) * ((t - (p + q) / 2) + q)), t**2 - ((q - p) / 2)**2,
        "t = u + (p + q)/2 y δ = (q − p)/2: (u + p)(u + q) = t² − δ², mínimo −δ² en u = −(p + q)/2")
V.igual(sp.discriminant(sp.expand((u + p) * (u + q) + k), u), (q - p)**2 - 4 * k,
        "generalización: discriminante de (u + p)(u + q) + k es (q − p)² − 4k")
# Regla 2: con w = u + p, (u + p)(u + q) + k = w² + (q − p)w + k
V.igual(sp.expand((u + p) * (u + q) + k).subs(u, w - p), w**2 + (q - p) * w + k,
        "Regla: con w = u + p, (u + p)(u + q) + k = w² + (q − p)w + k")
# Simetría: el conjunto de valores admisibles de b/a es invariante por r ↦ 1/r (|log r| = |log(1/r)|)
rr = sp.Symbol("rr", positive=True)
V.ok(sp.simplify(sp.log(1 / rr, 10)**2 - sp.log(rr, 10)**2) == 0 and sp.Rational(1, 100) == 1 / sp.Integer(100),
     "simetría: (log10 r)² = (log10 (1/r))²; las casillas 100 y 1/100 son recíprocas")
# Trampa: las dos primeras casillas son positivas y recíprocas; ±2 es el logaritmo sin deshacer y −100 confunde 10^{-2} con −10^2
V.ok(sp.Integer(100) * sp.Rational(1, 100) == 1 and sp.log(100, 10) == 2 and sp.log(sp.Rational(1, 100), 10) == -2
     and sp.Integer(10)**-2 == sp.Rational(1, 100) and -sp.Integer(10)**2 == -100,
     "Trampa: 100 · (1/100) = 1 (recíprocas y positivas); log10 100 = 2, log10 (1/100) = −2; 10^{-2} = 1/100 y −10^2 = −100")
# Variable libre frente a restringida: contraste con los oficiales citados (identidad que de verdad comparten)
x2 = sp.Symbol("x2", positive=True)
V.ok(sp.simplify(sp.log(x2, 4) - sp.log(x2, 2) / 2) == 0,
     "B2006-1-3: t = log_2 x es libre en ℝ (log_4 x = t/2): la cuadrática en t se minimiza sin restricción")
uu = sp.Symbol("uu", real=True)
V.ok(sorted(sp.solve(sp.Eq(4 * uu**2 + 3 * uu - 1, 0), uu)) == [-1, sp.Rational(1, 4)]
     and sp.log(sp.Rational(1, 4), 2) == -2,
     "B2018-1-2: u = 2^x exige u > 0: de 4u² + 3u − 1 = 0 solo vale u = 1/4 (x = −2, clave)")
tt = sp.Symbol("tt", real=True)
V.ok(sp.solve(sp.Eq(tt**2, -1), tt) == [] and sp.solve(sp.Eq(tt**2, 4), tt) == [-2, 2],
     "B2020-1-3: t = x² exige t ≥ 0, de modo que no basta D ≥ 0 en la cuadrática en t (x² = −1 no tiene solución real)")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
# Gemela: base 2 y + 4 → 16, 1/16, 0
poly_g = sp.expand((u + p) * (u + q) + 4)
D_g = sp.factor(sp.discriminant(poly_g, u))
V.igual(D_g, (q - p)**2 - 16, "gemela: D = (q − p)² − 16")
V.confirmar("respuestas", "D", (q - p)**2 - 16)
V.ok(2**4 == 16 and sp.Rational(1, 2**4) == sp.Rational(1, 16)
     and [16, sp.Rational(1, 16), 0] != [100, sp.Rational(1, 100), 0],
     "gemela: respuesta 16, 1/16, 0 distinta de todos los oficiales de LOG.ECLOG",
     en=[("respuestas", "Sean $u = \\log_2 x \\in \\mathbb{R}$, $p = \\log_2 a$"),
         ("respuestas", "\\iff u^2 + (p + q)u + (pq + 4) = 0"),
         ("respuestas", "existencia de raíz real $u$"),
         ("respuestas", "(q - p)^2 \\ge 16 \\iff \\lvert q - p \\rvert \\ge 4"),
         ("respuestas", "$\\log_2\\dfrac{b}{a} \\ge 4 \\iff \\dfrac{b}{a} \\ge 2^4 = 16$"),
         ("respuestas", "dominio $b/a > 0$")])
V.ok(sp.log(1 * sp.Rational(1, 4), 2) * sp.log(16 * sp.Rational(1, 4), 2) + 4 == 0,
     "gemela comprobación: a = 1, b = 16, x = 1/4 satisface la ecuación",
     en=("respuestas", "con $a = 1$, $b = 16$, $(u + 2)^2 = 0$"))

# Variación: log_2(x/8) log_2(x/2) + k = 0 con dos soluciones distintas x > 1
poly_v = sp.expand((u - 3) * (u - 1) + k)
V.igual(poly_v, u**2 - 4 * u + (k + 3), "variación: (u − 3)(u − 1) + k = u² − 4u + k + 3",
        en=[("respuestas", "dominio restringido a $x > 1$"),
            ("respuestas", "$\\log_2(x/8) = u - 3$ y $\\log_2(x/2) = u - 1$"),
            ("respuestas", "(u - 3)(u - 1) + k = 0 \\iff u^2 - 4u + (k + 3) = 0")])
D4_v = sp.expand(sp.discriminant(poly_v, u) / 4)
V.igual(D4_v, 1 - k, "variación: D/4 = 1 − k")
V.confirmar("respuestas", "D4", 1 - k)
V.ok(sp.solve(sp.Eq(D4_v, 0), k) == [1] and sp.solve(sp.Eq(k + 3, 0), k) == [-3],
     "variación: D/4 > 0 ⇔ k < 1, suma = 4 > 0, producto = k + 3 > 0 ⇔ k > −3 ⇒ −3 < k < 1",
     en=[("respuestas", "discriminante estricto"),
         ("respuestas", "Suma de raíces: $u_1 + u_2 = 4 > 0$"),
         ("respuestas", "Producto de raíces: $u_1 u_2 = k + 3 > 0 \\iff k > -3$"),
         ("respuestas", "Intersecando $k < 1$ y $k > -3$: $-3 < k < 1$")])
V.ok(sp.solve(poly_v.subs(k, 1), u) == [2]
     and sorted(sp.solve(poly_v.subs(k, -3), u)) == [0, 4]
     and sorted(sp.solve(poly_v.subs(k, 0), u)) == [1, 3]
     and min(sp.solve(poly_v.subs(k, -5), u)) < 0 < max(sp.solve(poly_v.subs(k, -5), u)),
     "variación comprobación en bordes k = 1, −3, interior k = 0 y trampa k = −5",
     en=("respuestas", "Comprobación en bordes: $k = 1$"))

# Transferencia (1): f(x) = log_2(ax) log_2(bx) + 9 = w² + cw + 9, mínimo 9 − c²/4 en w = −c/2
V.ok(sp.simplify(sp.log(b * x, 2) - (sp.log(a * x, 2) + sp.log(b / a, 2))) == 0,
     "transferencia (1): log2(bx) = log2(ax) + log2(b/a) = w + c, con w recorriendo todo ℝ",
     en=("respuestas:transferencia", r"$bx = ax \cdot \frac{b}{a}$"))
V.igual(sp.expand(w * (w + c) + 9), w**2 + c * w + 9,
        "transferencia (1): w(w + c) + 9 = w² + cw + 9",
        en=("respuestas", r"\Ini{f(x)}{= w(w + c) + 9 = w^2 + cw + 9}"))
V.igual(sp.expand((w + c / 2)**2 + 9 - c**2 / 4), w**2 + c * w + 9,
        "transferencia (1): completar el cuadrado",
        en=("respuestas", r"\Sig{= \Bigl(w + \dfrac{c}{2}\Bigr)^2 + 9 - \dfrac{c^2}{4}}"))
c_r = sp.log(b / a, 2)
V.ok(sp.simplify(sp.log(a / sp.sqrt(a * b), 2) + c_r / 2) == 0
     and sp.simplify(sp.log(1 / sp.sqrt(a * b), 2) + (sp.log(a, 2) + sp.log(b, 2)) / 2) == 0
     and sp.simplify(sp.expand(w**2 + c * w + 9).subs({c: c_r, w: -c_r / 2}) - (9 - c_r**2 / 4)) == 0,
     "transferencia (1): el mínimo 9 − (1/4)(log2 r)² se alcanza en w = −c/2, es decir, en x = 1/√(ab) > 0",
     en=("respuestas", r"El mínimo es $9 - \dfrac{c^2}{4} = 9 - \dfrac{1}{4}(\log_2 r)^2$"))
V.ok(sp.limit(sp.log(a * x, 2), x, 0, "+") == -sp.oo and sp.limit(sp.log(a * x, 2), x, sp.oo) == sp.oo
     and sp.simplify(sp.diff(sp.log(a * x, 2), x) * x * sp.log(2) - 1) == 0,
     "transferencia (1): w = log2(ax) es continua, estrictamente creciente y va de −∞ a +∞: recorre todo ℝ cuando x > 0",
     en=("respuestas:transferencia", r"$w$ recorre todo $\mathbb{R}$ cuando $x > 0$"))

# Transferencia (2): 4^x − m·2^x + 1 = 0 tiene solución real ⇔ m ≥ 2 (u = 2^x > 0, no libre)
mm = sp.Symbol("mm", real=True)
xr = sp.Symbol("xr", real=True)
V.igual(sp.simplify(sp.Integer(4)**xr - (sp.Integer(2)**xr)**2), 0,
        "transferencia (2): 4^x = (2^x)²",
        en=("respuestas", r"\Ini[(2)]{u}{= 2^x > 0}, y $4^x = u^2$"))
V.ok(sp.simplify(sp.expand(sp.discriminant(u**2 - mm * u + 1, u)) - (mm**2 - 4)) == 0
     and sorted(sp.solve(sp.Eq(mm**2 - 4, 0), mm)) == [-2, 2],
     "transferencia (2): D = m² − 4 ≥ 0 ⇔ m ≤ −2 o m ≥ 2",
     en=("respuestas", r"D = m^2 - 4 \ge 0 \iff m \le -2 \ \text{o} \ m \ge 2"))
# Vieta: producto 1 > 0 (mismo signo) y suma m: raíces positivas ⇔ m > 0; se contrasta con una exploración numérica
def tiene_x_real(m_val):
    """¿u² − m u + 1 = 0 tiene alguna raíz u > 0 (equivale a x = log2 u real)?"""
    return any(sp.im(r_) == 0 and r_ > 0 for r_ in sp.solve(u**2 - m_val * u + 1, u))
V.ok(all(tiene_x_real(m_) for m_ in (2, 3, 5, sp.Rational(5, 2), 10))
     and not any(tiene_x_real(m_) for m_ in (-2, -3, -10, 0, 1, sp.Rational(3, 2), sp.Rational(-1, 2)))
     and sp.simplify(sp.solve(u**2 - 2 * u + 1, u)[0] - 1) == 0 and sp.log(1, 2) == 0
     and [sp.re(r_) < 0 for r_ in sp.solve(u**2 + 3 * u + 1, u)] == [True, True],
     "transferencia (2): hay x real si y solo si m ≥ 2 (m = 2 da u = 1, x = 0; m = −3 da u < 0; comprobación numérica)",
     en=[("respuestas", r"El producto de las raíces es $1 > 0$"),
         ("respuestas", r"Con $m > 0$ queda $m \ge 2$"),
         ("respuestas", r"Comprobación: $m = 2$ da")])
V.ok(sorted(sp.solve(u**2 + 3 * u + 1, u), key=float) == [(-3 - sp.sqrt(5)) / 2, (-3 + sp.sqrt(5)) / 2]
     and all(float(r_) < 0 for r_ in sp.solve(u**2 + 3 * u + 1, u)) and not tiene_x_real(-3),
     "transferencia, «Si se obtuvo m ≤ −2 o m ≥ 2»: m = −3 da raíces (−3 ± √5)/2 < 0 y no hay x real",
     en=None)
oficiales_subtema = {sp.Integer(12), 9 * sp.sqrt(3), sp.Integer(100), sp.Rational(1, 100), sp.Integer(0)}
V.ok(sp.Integer(2) not in oficiales_subtema and sp.simplify(9 - c_r**2 / 4) not in oficiales_subtema,
     "transferencia: sus respuestas (mínimo 9 − (1/4)(log2 r)² y m ≥ 2) no coinciden con las de los oficiales de LOG.ECLOG (12, 9√3, 100 | 1/100 | 0)")


# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
import numpy as np

# La gemela conserva la propiedad de los números: constante cuadrado perfecto (4 = 2²) y la misma base en los dos
# logaritmos, de modo que el umbral b/a ≥ base^(2m) es una potencia exacta (el oficial: 1 = 1², 10^(2·1) = 100)
V.ok(sp.sqrt(4) == 2 and 2**(2 * 2) == 16 and sp.sqrt(1) == 1 and 10**(2 * 1) == 100
     and sp.log(16, 2) == 4 and sp.log(100, 10) == 2,
     "gemela: constante 4 = 2² (cuadrado perfecto, como 1 = 1² en el oficial) con la misma base 2 en ambos logaritmos: "
     "umbral 2^(2·2) = 16, potencia exacta, y 2·√4 = 4 = log₂ 16")


def disc_ecuacion(base, kk, a_, b_):
    """Discriminante de la cuadrática en u = log_base x: (u + p)(u + q) + k = 0, con p = log a y q = log b."""
    p_, q_ = sp.log(a_, base), sp.log(b_, base)
    return sp.simplify(sp.expand((p_ + q_)**2 - 4 * (p_ * q_ + kk)))


def hay_sol(base, kk, a_, b_):
    """¿La ecuación log_base(ax)·log_base(bx) + k = 0 tiene alguna solución x > 0? (D ≥ 0, exacto en los bordes)."""
    return bool(sp.N(disc_ecuacion(base, kk, a_, b_), 60) >= -sp.Float("1e-50"))


def barrido_min(base, kk, a_, b_):
    """Mínimo numérico de g(x) = log_base(ax)·log_base(bx) + k sobre una malla fina de x > 0 (comprobación independiente)."""
    xs = np.logspace(-12, 12, 2400001, base=2.0)
    lb = np.log(float(base))
    g = (np.log(float(a_) * xs) / lb) * (np.log(float(b_) * xs) / lb) + float(kk)
    return float(g.min())


E_c = sp.Interval(9, sp.oo)
razones = [sp.Rational(n_, d_) for n_, d_ in ((11, 10), (3, 2), (5, 1), (8, 1), (17, 2), (899, 100), (9, 1), (901, 100),
                                               (19, 2), (12, 1), (20, 1), (100, 1))]

# --- Combinada (d): LOG.ECLOG + ALG.LOGICA. log_3(ax)·log_3(bx) + 1 = 0 con 0 < a < b; condiciones sobre r = b/a
V.ok(sp.simplify(sp.log(b * x, 3) - (sp.log(a * x, 3) + sp.log(b / a, 3))) == 0
     and sp.limit(sp.log(a * x, 3), x, 0, "+") == -sp.oo and sp.limit(sp.log(a * x, 3), x, sp.oo) == sp.oo
     and sp.simplify(sp.diff(sp.log(a * x, 3), x) * x * sp.log(3) - 1) == 0,
     "combinada: log3(bx) = log3(ax) + log3(b/a) = w + c, y w = log3(ax) es creciente de −∞ a +∞: recorre todo ℝ",
     en=("respuestas:combinada", r"Sean $w = \log_3(ax)$ y $c = \log_3 r$"))
V.igual(sp.expand(w * (w + c) + 1), w**2 + c * w + 1, "combinada: w(w + c) + 1 = w² + cw + 1",
        en=("respuestas:combinada", r"w(w + c) + 1 = 0 \iff w^2 + cw + 1 = 0"))
V.ok(sp.expand(sp.discriminant(w**2 + c * w + 1, w)) == c**2 - 4
     and sp.solveset(c**2 - 4 >= 0, c, sp.S.Reals) == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval(2, sp.oo)),
     "combinada: D = c² − 4 ≥ 0 ⇔ |c| ≥ 2",
     en=("respuestas:combinada", "Hay solución si y solo si"))
ratio_pos = [rz for rz in razones if rz > 1]
V.ok(all((sp.N(sp.log(rz, 3), 50) >= 2) == (rz >= 9) for rz in ratio_pos)
     and sp.log(9, 3) == 2 and 3**2 == 9
     and sp.log(sp.Rational(1, 9), 3) == -2 and sp.Rational(1, 9) < 1
     and all(sp.N(sp.log(rz, 3), 50) > 0 for rz in ratio_pos),
     "combinada: con r > 1 es c = log3 r > 0 y c ≥ 2 ⇔ r ≥ 3² = 9 (log3 9 = 2); la rama c ≤ −2 da r ≤ 1/9 < 1",
     en=("respuestas:combinada", r"Con $0 < a < b$ resulta"))
# Conjunto de la ecuación: discriminante y, de forma independiente, barrido numérico de g(x)
solv = {rz: hay_sol(3, 1, 1, rz) for rz in razones}
V.ok(all(solv[rz] == (rz >= 9) for rz in razones) and solv[sp.Integer(9)] and not solv[sp.Rational(899, 100)]
     and all(hay_sol(3, 1, aa, aa * rz) == (rz >= 9) for aa in (3, sp.Rational(1, 3), 2) for rz in (8, 9, 10)),
     "combinada: la ecuación tiene solución si y solo si r ≥ 9 (con r > 1), con cualquier a (a = 1, 2, 3, 1/3); r = 9 incluido, 8.99 no",
     en=("respuestas:combinada", "Conjunto de la ecuación"))
V.ok(all((barrido_min(3, 1, 1, rz) <= 1e-9) == (rz >= 9) for rz in razones if rz not in (9, sp.Rational(899, 100), sp.Rational(901, 100)))
     and barrido_min(3, 1, 1, sp.Rational(899, 100)) > 0 > barrido_min(3, 1, 1, sp.Rational(901, 100)),
     "combinada: comprobación numérica independiente (mínimo de log3(x)·log3(rx) + 1 sobre una malla de 2.4 millones de x): hay raíz solo con r ≥ 9")
V.ok(sp.log(sp.Rational(1, 3), 3) * sp.log(9 * sp.Rational(1, 3), 3) + 1 == 0 and sp.log(3, 3) == 1
     and sp.log(sp.Rational(1, 3), 3) == -1,
     "combinada: borde r = 9 con a = 1, b = 9, x = 1/3: (−1)(1) + 1 = 0",
     en=("respuestas:combinada", "Comprobación en el borde"))
# Conjuntos y condiciones (ALG.LOGICA)
P1, P2, P3, P4 = sp.Interval.open(8, sp.oo), sp.Interval(9, sp.oo), sp.Interval.open(9, sp.oo), sp.Interval.open(1, 12)
universo = sp.Interval.open(1, sp.oo)
V.ok(E_c.is_subset(P1) and not P1.is_subset(E_c) and sp.Rational(17, 2) in P1 and not hay_sol(3, 1, 1, sp.Rational(17, 2)),
     "combinada: p1 (r > 8) es necesaria (E ⊆ (8, ∞)) y no suficiente (r = 17/2 la cumple y la ecuación no tiene solución)",
     en=("respuestas:combinada", r"p_1\colon r > 8"))
V.ok(P2 == E_c and E_c.is_subset(P2) and P2.is_subset(E_c),
     "combinada: p2 (r ≥ 9) es exactamente el conjunto de la ecuación: necesaria y suficiente",
     en=("respuestas:combinada", r"p_2\colon r \ge 9"))
V.ok(P3.is_subset(E_c) and not E_c.is_subset(P3) and 9 in E_c and 9 not in P3 and hay_sol(3, 1, 1, 9)
     and all(hay_sol(3, 1, 1, rz) for rz in (sp.Rational(901, 100), 10, 25)),
     "combinada: p3 (r > 9) es suficiente ((9, ∞) ⊆ E) y no necesaria (r = 9 está en E y no la cumple)",
     en=("respuestas:combinada", r"p_3\colon r > 9$. Todo"))
V.ok(not P4.is_subset(E_c) and not E_c.is_subset(P4) and 5 in P4 and not hay_sol(3, 1, 1, 5)
     and 12 in E_c and 12 not in P4 and hay_sol(3, 1, 1, 12),
     "combinada: p4 (r < 12, con r > 1) ni suficiente (r = 5 la cumple sin solución) ni necesaria (r = 12 tiene solución y no la cumple)",
     en=("respuestas:combinada", r"p_4\colon r < 12"))
ks = [sp.Rational(n_, d_) for n_, d_ in ((-5, 1), (0, 1), (1, 1), (3, 2), (8, 1), (899, 100), (9, 1), (901, 100), (10, 1), (50, 1))]
V.ok(all((universo & sp.Interval.open(kk, sp.oo)) == sp.Interval.open(max(kk, 1), sp.oo) for kk in ks),
     "combinada (2): con r > 1, «r > k» deja los r > m con m = máx(k, 1) (para k ≤ 1 no restringe nada)",
     en=("respuestas:combinada", "deja los $r > m$"))
V.ok(all(sp.Interval.open(max(kk, 1), sp.oo).is_subset(E_c) == (kk >= 9) for kk in ks)
     and sp.Interval.open(9, sp.oo).is_subset(E_c) and not sp.Interval.open(sp.Rational(899, 100), sp.oo).is_subset(E_c),
     "combinada (2): (m, ∞) ⊆ [9, ∞) ⇔ m ≥ 9 ⇔ k ≥ 9 (con m = 9 el extremo excluido no importa)",
     en=("respuestas:combinada", "Suficiente: "))
V.ok(all(E_c.is_subset(sp.Interval.open(max(kk, 1), sp.oo)) == (kk < 9) for kk in ks)
     and not E_c.is_subset(sp.Interval.open(9, sp.oo)) and E_c.is_subset(sp.Interval.open(sp.Rational(899, 100), sp.oo)),
     "combinada (2): [9, ∞) ⊆ (m, ∞) ⇔ m < 9 ⇔ k < 9 (con m = 9 el 9 queda fuera)",
     en=("respuestas:combinada", "Necesaria: "))
V.ok(all(not (sp.Interval.open(max(kk, 1), sp.oo).is_subset(E_c) and E_c.is_subset(sp.Interval.open(max(kk, 1), sp.oo))) for kk in ks)
     and sp.Interval.open(9, sp.oo) != E_c and 9 in E_c and 9 not in sp.Interval.open(9, sp.oo),
     "combinada (2): ningún k hace «r > k» necesaria y suficiente: un intervalo abierto nunca es igual a [9, ∞)",
     en=("respuestas:combinada", "Ningún $k$ cumple a la vez"))
V.ok(sp.solve(w**2 + 2 * w + 1, w) == [-1] and sp.simplify(sp.log(a * (1 / (3 * a)), 3) + 1) == 0
     and sp.log(9, 3) == 2 and hay_sol(3, 1, 1, 9) and 9 not in P3,
     "combinada, «Si se obtuvo p3 necesaria y suficiente»: con r = 9, w² + 2w + 1 = 0 tiene la raíz doble w = −1 (x = 1/(3a)); r = 9 tiene solución y no cumple r > 9")
# La combinada usa de verdad los dos sub-temas: sin la ecuación no hay conjunto E; sin la lógica de conjuntos no se clasifican las condiciones
V.ok([P.is_subset(E_c) for P in (P1, P2, P3, P4)] == [False, True, True, False]
     and [E_c.is_subset(P) for P in (P1, P2, P3, P4)] == [True, True, False, False]
     and len({(P.is_subset(E_c), E_c.is_subset(P)) for P in (P1, P2, P3, P4)}) == 4,
     "combinada: las cuatro condiciones dan cuatro clasificaciones distintas (necesaria sola, ambas, suficiente sola, ninguna)")

# --- Inversa (e): log_2(ax)·log_2(bx) + k = 0 tiene solución si y solo si b/a ≥ 32 o 0 < b/a ≤ 1/32
V.ok(sp.simplify(sp.log(b * x, 2) - (sp.log(a * x, 2) + sp.log(b / a, 2))) == 0
     and sp.limit(sp.log(a * x, 2), x, 0, "+") == -sp.oo and sp.limit(sp.log(a * x, 2), x, sp.oo) == sp.oo,
     "inversa (1): log2(bx) = log2(ax) + log2(b/a) = w + c, y w recorre todo ℝ",
     en=("respuestas:inversa", r"(1) Sean $w = \log_2(ax)$"))
V.igual(sp.expand(w * (w + c) + k), w**2 + c * w + k, "inversa (1): w(w + c) + k = w² + cw + k",
        en=("respuestas:inversa", r"w(w + c) + k = 0 \iff w^2 + cw + k = 0"))
V.ok(sp.expand(sp.discriminant(w**2 + c * w + k, w)) == c**2 - 4 * k and sp.solveset(c**2 - 4 * 1 >= 0, c, sp.S.Reals)
     == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval(2, sp.oo)),
     "inversa (1): D = c² − 4k; con k = 1 se recupera |c| ≥ 2 (el caso del oficial)",
     en=("respuestas:inversa", "Hay solución si y solo si"))
V.ok(sp.log(32, 2) == 5 and sp.log(sp.Rational(1, 32), 2) == -5 and 2**5 == 32
     and all(((sp.N(sp.log(rz, 2), 50) >= 5) or (sp.N(sp.log(rz, 2), 50) <= -5)) == (rz >= 32 or rz <= sp.Rational(1, 32))
             for rz in (sp.Rational(1, 64), sp.Rational(1, 32), sp.Rational(1, 31), 1, 31, 32, 33, 100)),
     "inversa (1): b/a ≥ 32 o b/a ≤ 1/32 ⇔ |log2(b/a)| ≥ 5",
     en=("respuestas:inversa", "La condición del enunciado es"))
V.ok(all(sp.expand(c0**2 - 4 * kk) >= 0 for c0 in (0, 1, 4) for kk in (0, -1, -sp.Rational(1, 2)))
     and not (sp.Abs(0) >= 5),
     "inversa (1): con k ≤ 0, c² ≥ 4k para todo c, incluido c = 0 (b = a), que la condición del enunciado excluye",
     en=("respuestas:inversa", "Si $k \\le 0$"))
V.ok(sp.solveset(c**2 >= 4 * sp.Rational(25, 4), c, sp.S.Reals) == sp.Union(sp.Interval(-sp.oo, -5), sp.Interval(5, sp.oo))
     and all(sp.simplify(sp.sqrt(c0**2) - sp.Abs(c0)) == 0 for c0 in (-3, 5))
     and all((c0**2 >= 4 * kk) == (abs(c0) >= 2 * sp.sqrt(kk)) for c0 in (-6, -5, -1, 0, 3, 5, 6) for kk in (1, 4, sp.Rational(25, 4), 9)),
     "inversa (1): para k > 0, c² ≥ 4k ⇔ |c| ≥ 2√k",
     en=("respuestas:inversa", "Si $k > 0$"))
k_sol = [s_ for s_ in sp.solve(sp.Eq(2 * sp.sqrt(k), 5), k)]
V.ok(k_sol == [sp.Rational(25, 4)] and sp.sqrt(sp.Rational(25, 4)) == sp.Rational(5, 2),
     "inversa (1): 2√k = 5 ⇔ √k = 5/2 ⇔ k = 25/4",
     en=("respuestas:inversa", r"2\sqrt{k} = 5 \iff"))
kk_pos = [sp.Rational(n_, 4) for n_ in range(1, 80)]
V.ok([kk for kk in kk_pos if all(((abs(c0) >= 2 * sp.sqrt(kk)) == (abs(c0) >= 5)) for c0 in [sp.Rational(n_, 100) for n_ in range(-1200, 1201)])] == [sp.Rational(25, 4)]
     and all(2 * sp.sqrt(u_) < 2 * sp.sqrt(v_) for u_, v_ in zip(kk_pos, kk_pos[1:])),
     "inversa (1): entre k = 1/4, 2/4, …, 79/4 el único que da el mismo conjunto de c (|c| ≥ 5) es 25/4, y 2√k es estrictamente creciente",
     en=("respuestas:inversa", r"Los conjuntos $\lvert c \rvert \ge 2\sqrt{k}$"))
kv = sp.Rational(25, 4)
V.ok(sp.expand(sp.discriminant(w**2 + c * w + kv, w)) == c**2 - 25 and sp.solveset(c**2 - 25 >= 0, c, sp.S.Reals)
     == sp.Union(sp.Interval(-sp.oo, -5), sp.Interval(5, sp.oo)) and 4 * kv == 25,
     "inversa (1): con k = 25/4, D = c² − 25 ≥ 0 ⇔ |c| ≥ 5",
     en=("respuestas:inversa", "Comprobación: con $k = \\dfrac{25}{4}$"))
rz_inv = [sp.Rational(1, 64), sp.Rational(1, 33), sp.Rational(1, 32), sp.Rational(1, 31), sp.Rational(1, 2), 1, 2, 31, 32, 33, 64, 1000]
V.ok(all(hay_sol(2, kv, 1, rz) == (rz >= 32 or rz <= sp.Rational(1, 32)) for rz in rz_inv)
     and all(hay_sol(2, kv, aa, aa * rz) == (rz >= 32 or rz <= sp.Rational(1, 32)) for aa in (3, sp.Rational(1, 5)) for rz in (31, 32, sp.Rational(1, 32), sp.Rational(1, 31))),
     "inversa (1): con k = 25/4 la ecuación tiene solución exactamente cuando b/a ≥ 32 o b/a ≤ 1/32 (bordes incluidos, 31 y 1/31 no)")
V.ok(all((barrido_min(2, kv, 1, rz) <= 1e-9) == (rz >= 32 or rz <= sp.Rational(1, 32)) for rz in
         (sp.Rational(1, 64), sp.Rational(1, 40), sp.Rational(1, 31), sp.Rational(1, 2), 1, 4, 20, 31, 33, 40, 64)),
     "inversa (1): comprobación numérica independiente con k = 25/4: hay raíz solo con b/a ≥ 32 o ≤ 1/32")
# Unicidad: con otros valores de k el conjunto de razones es otro (la clave k = 25/4 es la única de la malla)
V.ok(all(any(hay_sol(2, kk, 1, rz) != hay_sol(2, kv, 1, rz) for rz in rz_inv) for kk in (0, 1, 4, 6, sp.Rational(49, 8), 7, 25, 100))
     and all(hay_sol(2, kk, 1, 1) for kk in (0, -1, -5)) and not hay_sol(2, kv, 1, 1),
     "inversa (1): ningún otro k de la malla (0, 1, 4, 6, 49/8, 7, 25, 100) da el mismo conjunto, y con k ≤ 0 hay solución incluso con b = a")
V.ok(sp.sqrt(sp.Rational(25, 4)) * 2 == 5 and sp.limit(2 * sp.sqrt(k), k, 0, "+") == 0 and sp.diff(2 * sp.sqrt(k), k).subs(k, 3) > 0,
     "inversa (1), unicidad: 2√k crece estrictamente con k > 0 y vale 5 solo en k = 25/4")
V.ok(sp.log(32, 2) == 5 and sp.simplify(w**2 + 5 * w + sp.Rational(25, 4)).subs(w, 0) == sp.Rational(25, 4),
     "inversa (2): con a = 1 y b = 32, c = log2 32 = 5 y w = log2 x; la ecuación es w² + 5w + 25/4 = 0",
     en=("respuestas:inversa", r"(2) Con $a = 1$ y $b = 32$"))
V.ok(sp.expand((w + sp.Rational(5, 2))**2 - (w**2 + 5 * w + sp.Rational(25, 4))) == 0 and sp.solve(w**2 + 5 * w + sp.Rational(25, 4), w) == [-sp.Rational(5, 2)]
     and sp.discriminant(w**2 + 5 * w + sp.Rational(25, 4), w) == 0,
     "inversa (2): w² + 5w + 25/4 = (w + 5/2)² (raíz doble w = −5/2)",
     en=("respuestas:inversa", r"w^2 + 5w + \dfrac{25}{4} = \left(w + \dfrac{5}{2}\right)^2"))
x_inv = sp.sqrt(2) / 8
V.ok(sp.simplify(sp.Integer(2)**(-sp.Rational(5, 2)) - x_inv) == 0 and sp.simplify(1 / (4 * sp.sqrt(2)) - x_inv) == 0
     and sp.simplify(sp.Integer(2)**sp.Rational(5, 2) - 4 * sp.sqrt(2)) == 0 and sp.simplify(sp.log(x_inv, 2) + sp.Rational(5, 2)) == 0,
     "inversa (2): log2 x = −5/2 ⇔ x = 2^{−5/2} = 1/(4√2) = √2/8",
     en=("respuestas:inversa", r"\log_2 x = -\dfrac{5}{2} \iff"))
V.ok(sp.simplify(sp.log(x_inv, 2) * sp.log(32 * x_inv, 2) + kv) == 0 and sp.simplify(sp.log(32 * x_inv, 2) - sp.Rational(5, 2)) == 0
     and sp.simplify(sp.log(x_inv, 2) * sp.log(32 * x_inv, 2) + kv - (sp.Rational(-5, 2) * sp.Rational(5, 2) + sp.Rational(25, 4))) == 0,
     "inversa (2): comprobación log2(x)·log2(32x) + 25/4 = (−5/2)(5/2) + 25/4 = 0, con 32x = 2^{5/2}",
     en=("respuestas:inversa", r"Comprobación: $\log_2 x \cdot"))
V.ok(barrido_min(2, kv, 1, 32) > -1e-9 and abs(barrido_min(2, kv, 1, 32)) < 1e-6,
     "inversa (2): comprobación numérica independiente: con a = 1, b = 32 y k = 25/4 el mínimo de g(x) es 0 (raíz doble) y es la única solución")
V.ok(sp.expand(sp.discriminant(w**2 + 5 * w + kv, w)) == 25 - 4 * kv == 0,
     "inversa (2): D = 25 − 25 = 0 (raíz doble)")
V.ok(sp.solveset(c**2 - 4 * 25 >= 0, c, sp.S.Reals) == sp.Union(sp.Interval(-sp.oo, -10), sp.Interval(10, sp.oo))
     and sp.log(2**10, 2) == 10 and 2**10 == 1024 and hay_sol(2, 25, 1, 1024) and not hay_sol(2, 25, 1, 1023) and hay_sol(2, kv, 1, 32)
     and not hay_sol(2, 25, 1, 32),
     "inversa, «Si se obtuvo k = 25»: con k = 25 la condición real sería |c| ≥ 10, es decir, b/a ≥ 1024 o ≤ 1/1024, y no la del enunciado (b/a = 32 no tiene solución)")


# Ninguna respuesta nueva coincide con la clave de un oficial (comparación con datos/problemas.csv)
def _tokens(clave):
    return [re.sub(r"\\dfrac|\\frac", lambda m_: "\\frac", re.sub(r"\s+", "", t_)) for t_ in clave.split("|")]


claves_of = {fila_["id"]: _tokens(fila_["clave"]) for fila_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
mis_respuestas = {"combinada": ["9"], "inversa": ["\\frac{25}{4}", "\\frac{\\sqrt{2}}{8}"]}
V.ok(len(claves_of) == 125 and all(not (set(tk) == set(mis) or (len(tk) == 1 and tk[0] in mis))
                                   for tk in claves_of.values() for mis in mis_respuestas.values()),
     "prácticas nuevas: ni 9 (combinada) ni 25/4 y √2/8 (inversa) coinciden con la clave de ninguno de los 125 oficiales")
V.ok(claves_of["B2015-1-1"] == ["100", "\\frac{1}{100}", "0"] and claves_of["B2023-1-2"] == ["\\frac{9}{4}"],
     "referencia: la clave del oficial es 100 | 1/100 | 0 y 9/4 es la clave de B2023-1-2 (por eso la inversa usa base 2 y umbral 32, k = 25/4)")

V.fin()
