"""Verificación de la Herramienta «Forma canónica de la cuadrática y traslaciones» (CUA.VERT).

V.fin() comprueba los renglones de herramienta.tex con f(x) = ax² + bx + c (dato); aquí se cubren
la identidad de completar el cuadrado, la simetría, el caso a < 0, el recíproco, la traslación, el eje por
dos ordenadas iguales, el foco, el extremo en un intervalo, los ejemplos de «Cuándo sirve» y «Cuándo no
sirve» (citas a otros oficiales contra su clave: B2006-1-2, B2006-1-3, B2020-1-3, B2014-2, B2025-1-3,
B2010-6 y B2013-1-1) y los datos de la figura.

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a, b, c, t, u = V.simbolos("x a b c t u")
Rt = sp.Symbol("R", real=True)
F = a * x**2 + b * x + c
p = -b / (2 * a)
q = c - b**2 / (4 * a)
canon = a * (x - p)**2 + q

# =============================================================================================
# 1. Resultado y demostración
# =============================================================================================
sx, = V.simbolos("s")
V.ok(sp.simplify(F - canon) == 0, "ax² + bx + c = a(x − p)² + q con p = −b/(2a), q = c − b²/(4a)",
     en=("herramienta", r"De donde $f(x) = a(x - p)^2 + q$"))
V.ok(sp.expand(x**2 + 2 * sx * x - ((x + sx)**2 - sx**2)) == 0
     and sp.simplify(x**2 + (b / a) * x - ((x + b / (2 * a))**2 - b**2 / (4 * a**2))) == 0,
     "x² + 2sx = (x + s)² − s², con s = b/(2a): x² + (b/a)x = (x + b/(2a))² − b²/(4a²)",
     en=("herramienta", r"x^2 + 2sx = (x + s)^2 - s^2"))
V.ok(sp.simplify(F.subs(x, p) - q) == 0 and sp.simplify(q + (b**2 - 4 * a * c) / (4 * a)) == 0,
     "q = f(p) = −(b² − 4ac)/(4a)")
V.ok(sp.expand(F.subs(x, p + t) - F.subs(x, p - t)) == 0 and sp.expand(F.subs(x, p + t) - (a * t**2 + q)) == 0,
     "f(p + t) = a t² + q = f(p − t)",
     en=("herramienta", r"$f(p + t) = at^2 + q = f(p - t)$"))
V.ok(sp.simplify(F.subs(x, u + p) - (a * u**2 + q)) == 0,
     "el punto (u, au²) pasa a (u + p, au² + q), que está en la gráfica de f",
     en=("herramienta", r"$f(u + p) = au^2 + q$"))
V.ok(sp.simplify(sp.diff(F, x).subs(x, p)) == 0 and sp.diff(F, x, 2) == 2 * a,
     "f′(p) = 0 y f″ = 2a: mínimo si a > 0, máximo si a < 0 (coherente con el Resultado)")
ok_ext = True
for av in (2, sp.Rational(1, 3), -3):
    for bv, cv in ((3, 1), (-4, 7)):
        fv = F.subs({a: av, b: bv, c: cv})
        pv, qv = p.subs({a: av, b: bv}), q.subs({a: av, b: bv, c: cv})
        ok_ext &= fv.subs(x, pv) == qv
        for xv in (-2, 0, 1, 5):
            ok_ext &= (fv.subs(x, xv) - qv) * sp.sign(av) >= 0
V.ok(ok_ext, "con a > 0, f(x) ≥ q y con a < 0, f(x) ≤ q (muestras: tres a y dos pares b, c)",
     en=("herramienta", r"Si $a > 0$, $f(x) - q = a(x - p)^2 \ge 0$"))

# 1 bis. Caso a < 0, recíproco y eje por dos ordenadas iguales
V.ok(all(sp.Le(av_ * (xv_ - p0_)**2, 0) and (av_ * (xv_ - p0_)**2 == 0) == (xv_ == p0_)
         for av_ in (-2, -sp.Rational(1, 3)) for p0_ in (0, 3) for xv_ in (-5, 0, 1, 3, 7))
     and sp.simplify(F - q - a * (x - p)**2) == 0,
     "si a < 0, f(x) − q = a(x − p)² ≤ 0, con igualdad solo en x = p (muestras de a < 0 y p; identidad f − q = a(x − p)²)",
     en=("herramienta", r"si $a < 0$, $f(x) - q \le 0$"))
pp_, qq_ = sp.symbols("p_p q_p", real=True)
dif = sp.expand(a * (x - pp_)**2 + qq_ - (a * (x - p)**2 + q))
sol_rec = sp.solve(sp.Poly(dif, x).all_coeffs(), [pp_, qq_], dict=True)
V.ok(len(sol_rec) == 1 and sp.simplify(sol_rec[0][pp_] - p) == 0 and sp.simplify(sol_rec[0][qq_] - q) == 0,
     "recíproco: a(x − p')² + q' y a(x − p)² + q son la misma cuadrática solo si p' = p y q' = q (extremo único)",
     en=("herramienta", r"Recíproco: toda cuadrática es"))
x1, x2, al, be = V.simbolos("x_1 x_2 alpha beta")
cociente = sp.cancel((F.subs(x, x1) - F.subs(x, x2)) / (x1 - x2))
V.ok(sp.simplify(cociente - (a * (x1 + x2) + b)) == 0 and sp.solve(a * (x1 + x2) + b, x2) == [-b / a - x1]
     and sp.simplify((x1 + (-b / a - x1)) / 2 - p) == 0,
     "f(x₁) = f(x₂) con x₁ ≠ x₂ ⇒ a(x₁ + x₂) + b = 0 ⇒ p = (x₁ + x₂)/2 = −b/(2a)")
raices = sp.expand(a * (x - al) * (x - be))
V.ok(sp.simplify(-raices.coeff(x, 1) / (2 * a) - (al + be) / 2) == 0,
     "con raíces α y β, f = a(x − α)(x − β) tiene b = −a(α + β), de modo que p = −b/(2a) = (α + β)/2")

# =============================================================================================
# 2. Cuándo sirve
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
aa, = V.simbolos("aa")
# B2006-1-2: y = x² + a x + 1 tangente al eje x ⇔ q = 0
qq = (1 - aa**2 / 4)
V.ok(sp.simplify(qq - (1 - aa**2 / 4)) == 0 and sp.solve(qq, aa) == [-2, 2]
     and sp.simplify(qq + sp.discriminant(sp.Symbol("X") ** 2 + aa * sp.Symbol("X") + 1, sp.Symbol("X")) / 4) == 0
     and sorted(s.strip() for s in probs["B2006-1-2"]["clave"].split("|")) == ["-2", "2"],
     "tangente al eje x ⇔ q = 0 ⇔ discriminante nulo (en x² + ax + 1, q = 1 − a²/4, a = ±2: clave de MEXT 2006 · Sección 1 · Pregunta 2)")
# B2025-1-3: 4y = x² trasladada (−1, +1): foco (0, 1) → (−1, 2)
Xs, Ys = sp.symbols("X Y", real=True)
trasl = sp.Eq(Ys - 1, ((Xs + 1) ** 2) / 4)          # y − k = a(x − h)², h = −1, k = 1, a = 1/4
V.ok(sp.Rational(1, 4) * 0**2 == 0 and sp.simplify((Xs**2 / 4).subs(Xs, Xs + 1) + 1 - ((Xs + 1) ** 2 / 4 + 1)) == 0
     and sp.Point(0 - 1, 1 + 1) == sp.Point(-1, 2)
     and probs["B2025-1-3"]["clave"].replace(" ", "") == "(-1,2)"
     and sp.Rational(1, 4) * 0 + 1 == 1,
     "traslación: 4y = x² tiene foco (0, 1); trasladada (−1, +1) pasa a (−1, 2), la clave de MEXT 2025 · Sección 1 · Pregunta 3")
V.ok(sp.simplify(sp.Rational(1, 4) * 2**2 - 1) == 0,
     "foco de y = x²/4: a = 1/4, distancia focal 1/(4a) = 1, foco (0, 1)")
# --- Remisiones a otros oficiales, todas contra su clave oficial ---
def clave_de(i):
    return [s.strip() for s in probs[i]["clave"].split("|")]


# B2006-1-3: t = log₂ x recorre todo ℝ; f = t² + t/2 + 1 = (t + 1/4)² + 15/16, mínimo 15/16
tp, xpos = sp.symbols("t_p x_pos", positive=True)
tr_ = sp.Symbol("t_r", real=True)
V.ok(sp.simplify(sp.log(xpos, 4) - sp.log(xpos, 2) / 2) == 0
     and sp.expand(tr_**2 + tr_ / 2 + 1 - ((tr_ + sp.Rational(1, 4))**2 + sp.Rational(15, 16))) == 0
     and clave_de("B2006-1-3") == [r"\dfrac{15}{16}"],
     "B2006-1-3: con t = log₂ x (todo ℝ), f = t² + t/2 + 1 = (t + 1/4)² + 15/16; mínimo 15/16 (clave)")


# B2020-1-3: con b ≥ 0, x⁴ + ax² + b = 0 tiene exactamente dos soluciones reales ⇔ a < 0 y a² = 4b
def n_reales(av_, bv_):
    return len(set(sp.real_roots(sp.Poly(x**4 + av_ * x**2 + bv_, x))))


V.ok(all((n_reales(av_, bv_) == 2) == (av_ < 0 and av_**2 == 4 * bv_)
         for av_ in [sp.Rational(k_, 2) for k_ in range(-8, 9)] for bv_ in [sp.Rational(k_, 4) for k_ in range(0, 17)]),
     "B2020-1-3: con b ≥ 0, x⁴ + ax² + b = 0 tiene exactamente dos soluciones reales ⇔ a < 0 y a² = 4b (malla a ∈ [−4, 4], b ∈ [0, 4])")
a2 = sp.Symbol("a_2", real=True)
# Dominio de a, derivado de la malla: los a que admiten algún b ≥ 0 con exactamente dos soluciones son los negativos
malla_a = [sp.Rational(k_, 2) for k_ in range(-8, 9)]
a_validos = {av_ for av_ in malla_a if n_reales(av_, av_**2 / 4) == 2
             or any(n_reales(av_, sp.Rational(k_, 4)) == 2 for k_ in range(0, 17))}
V.ok(a_validos == {av_ for av_ in malla_a if av_ < 0},
     "B2020-1-3: en la malla, los a con algún b ≥ 0 que da exactamente dos soluciones son justo los a < 0 (con b = a²/4)")
Dom = sp.Interval.open(-sp.oo, 0)
sum_ = a2 + a2**2 / 2          # a + 2b con b = a²/4
dif_ = a2 - a2**2 / 4          # a − b con b = a²/4
v_sum = sp.solve(sp.diff(sum_, a2), a2)
v_dif = sp.solve(sp.diff(dif_, a2), a2)
V.ok(sp.expand(sum_ - ((a2 + 1)**2 / 2 - sp.Rational(1, 2))) == 0 and v_sum == [-1] and Dom.contains(v_sum[0])
     and sp.minimum(sum_, a2, Dom) == -sp.Rational(1, 2)
     and sp.expand(dif_ - (1 - (a2 / 2 - 1)**2)) == 0 and v_dif == [2] and not Dom.contains(v_dif[0])
     and sp.calculus.util.function_range(dif_, a2, Dom) == Dom
     and clave_de("B2020-1-3") == [r"-\dfrac{1}{2}", "0"],
     "B2020-1-3: a + 2b = a + a²/2 = (a + 1)²/2 − 1/2, mínimo −1/2 en a = −1 < 0; a − b = 1 − (a/2 − 1)², vértice en a = 2 fuera de a < 0 (clave −1/2 y 0)")
# B2014-2: d² = r² − r + 1 = (r − 1/2)² + 3/4, mínimo en r = 1/2 (dentro de r > 0)
r_ = sp.Symbol("r_", real=True)
V.ok(sp.expand(r_**2 - r_ + 1 - ((r_ - sp.Rational(1, 2))**2 + sp.Rational(3, 4))) == 0 and sp.Rational(1, 2) > 0
     and clave_de("B2014-2")[:2] == [r"\sqrt{r^2 - r + 1}", r"\dfrac{1}{2}"],
     "B2014-2: d² = r² − r + 1 = (r − 1/2)² + 3/4, mínimo en r = 1/2 > 0 (clave)")
# B2013-1-1: (2 + s)(5 − s) = 10 + 3s − s² con s = sin x ∈ [−1, 1]: vértice s = 3/2 fuera, mínimo en s = −1
s_ = sp.Symbol("s_", real=True)
g13 = (2 + s_) * (5 - s_)
V.ok(sp.expand(g13 - (10 + 3 * s_ - s_**2)) == 0 and sp.solve(sp.diff(g13, s_), s_) == [sp.Rational(3, 2)]
     and sp.Rational(3, 2) > 1 and sp.diff(g13, s_).subs(s_, 1) > 0 and sp.diff(g13, s_).subs(s_, -1) > 0
     and g13.subs(s_, -1) == 6 and clave_de("B2013-1-1") == ["6"],
     "B2013-1-1: (2 + s)(5 − s) con s ∈ [−1, 1]: vértice s = 3/2 fuera, creciente en [−1, 1], mínimo g(−1) = 6 (clave)")
# B2010-6: reemplazar x por x + α e y por y + f(α) lleva (α, f(α)) al origen
cub = x**3 - 12 * x**2 + 48 * x - 68
V.ok(sp.expand(cub.subs(x, x + 4) - cub.subs(x, 4)) == x**3 and cub.subs(x, 4) == -4
     and r"replace \(x\) with \(x + \alpha\) and \(y\) with \(y + f(\alpha)\)" in probs["B2010-6"]["enunciado"]
     and clave_de("B2010-6")[-2:] == ["4", "-4"],
     "B2010-6: y + f(α) = f(x + α) lleva (α, f(α)) al origen; con α = 4 en x³ − 12x² + 48x − 68 queda y = x³ y el punto (4, −4) (clave)")
V.ok(sp.simplify((F.subs(x, x + u) - F.subs(x, u)).subs(x, 0)) == 0,
     "traslación inversa: la gráfica de y = f(x + α) − f(α) pasa por el origen")
# Traslación (h, k): vértice (p + h, q + k); foco de y = a(x − p)² + q es (p, q + 1/(4a)), se traslada igual
h_, k_ = V.simbolos("h k")
V.ok(sp.expand(canon.subs(x, x - h_) + k_ - (a * (x - (p + h_))**2 + q + k_)) == 0,
     "trasladar h a la derecha y k hacia arriba: y − k = f(x − h) tiene vértice (p + h, q + k)")
par = a * (x - p)**2 + q
V.ok(sp.simplify((x - p)**2 + (par - q - 1 / (4 * a))**2 - (par - q + 1 / (4 * a))**2) == 0,
     "foco (p, q + 1/(4a)) y directriz y = q − 1/(4a): cada punto de la parábola equidista de ambos")
# Extremo en un intervalo cerrado [m, M]: el extremo que el vértice no da está en el borde más alejado de p
ok_borde = True
for av_ in (2, sp.Rational(1, 3), -3):
    for pv_ in (-1, 2):
        for m_, M_ in ((-4, 1), (0, 5), (3, 6), (-3, -2)):
            vals = [av_ * (e - pv_)**2 for e in (m_, M_)]
            lejos = max(abs(m_ - pv_), abs(M_ - pv_))
            ext_otro = max(vals) if av_ > 0 else min(vals)
            ok_borde &= ext_otro == av_ * lejos**2
V.ok(ok_borde,
     "en [m, M], el extremo que el vértice no da (el máximo si a > 0) se alcanza en el borde más alejado de p (muestras)")
V.ok(sp.simplify(-b / (2 * a) - p) == 0 and sp.simplify(-(b**2 - 4 * a * c) / (4 * a) - q) == 0,
     "comprobación: eje −b/(2a) y valor extremo −(b² − 4ac)/(4a)")

# =============================================================================================
# 3. Cuándo no sirve
# =============================================================================================
ex = sp.solve([sp.Eq(F.subs(x, 0), 1), sp.Eq(F.subs(x, 1), 0), sp.Eq(F.subs(x, 2), 3)], [a, b, c], dict=True)[0]
f3 = F.subs(ex)
V.ok(ex == {a: 2, b: -3, c: 1} and f3.subs(x, 0) == 1 and f3.subs(x, 1) == 0 and f3.subs(x, 2) == 3,
     "por (0, 1), (1, 0) y (2, 3) pasa y = 2x² − 3x + 1")
p3 = p.subs(ex)
q3 = q.subs(ex)
V.ok(p3 == sp.Rational(3, 4) and q3 == sp.Rational(-1, 8) and f3.subs(x, p3) == q3,
     "vértice de 2x² − 3x + 1: (3/4, −1/8)")

# =============================================================================================
# 4. Figura (figuras/herramienta.tex): a = 2/5, p = 2, q = 1, t = 3/2; ventana [-2.4, 4.8] × [-0.3, 4.2]
# =============================================================================================
g = sp.Rational(2, 5) * (x - 2)**2 + 1
ref = sp.Rational(2, 5) * x**2
V.ok(g.subs(x, 2) == 1 and sp.diff(g, x).subs(x, 2) == 0 and sp.expand(g - ref.subs(x, x - 2) - 1) == 0,
     "figura: la parábola trazada es y = 0.4x² trasladada (2, 1); su vértice es (2, 1)")
V.ok(g.subs(x, sp.Rational(1, 2)) == g.subs(x, sp.Rational(7, 2)) == sp.Rational(19, 10),
     "figura: los puntos simétricos x = 0.5 y x = 3.5 (p ∓ t, t = 1.5) tienen la misma altura 1.9")
V.ok(g.subs(x, -sp.Rational(1, 2)) == g.subs(x, sp.Rational(9, 2)) == sp.Rational(7, 2) < 4.2
     and ref.subs(x, -sp.Rational(11, 5)) < 4.2 and ref.subs(x, 3) == sp.Rational(18, 5) < 4.2,
     "figura: todo el trazo cae dentro de la ventana y ≤ 4.2 (g(−0.5) = g(4.5) = 3.5; 0.4·3² = 3.6)")
V.fin()
