"""Verificación de MEXT 2007 · Sección 1 · Pregunta 4 (B2007-1-4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

# 1. Solución del oficial
a, b, c = sp.Integer(4), sp.Integer(5), sp.Integer(6)
V.ok(a + b > c and a + c > b and b + c > a,
     "desigualdad triangular: 4 + 5 > 6, el triángulo existe")
cosA = (b**2 + c**2 - a**2) / (2 * b * c)
V.igual(cosA, sp.Rational(3, 4), "ley de cosenos: cos A = (25 + 36 - 16)/60 = 3/4")
A_sol = sp.acos(cosA)
V.confirmar("solucion", "A", A_sol)
V.clave([cosA])
V.exento("solucion", "lados opuestos a $A$, $B$ y $C$", "asignación de notación")

# Figura: A(0, 0), B(6, 0), C(15/4, 5*sqrt(7)/4)
Ax, Ay = sp.Integer(0), sp.Integer(0)
Bx, By = sp.Integer(6), sp.Integer(0)
Cx, Cy = sp.Rational(15, 4), sp.Rational(5, 4) * sp.sqrt(7)
V.ok(sp.simplify((Bx - Ax)**2 + (By - Ay)**2) == 36, "figura: AB = 6")
V.ok(sp.simplify((Cx - Ax)**2 + (Cy - Ay)**2) == 25, "figura: CA = 5")
V.ok(sp.simplify((Cx - Bx)**2 + (Cy - By)**2) == 16, "figura: BC = 4")
V.ok(sp.simplify(Cx / 5) == sp.Rational(3, 4) and Cy > 0, "figura: cos A = 3/4 y ángulo A = arccos(3/4)")

# 2. Discusión y Trampa
sinA = sp.sqrt(1 - cosA**2)
S_of = sp.Rational(1, 2) * b * c * sinA
R_of = a / (2 * sinA)
V.igual(sinA, sp.sqrt(7) / 4, "discusión: sin A = sqrt(7)/4", en=("solucion", "\\sin A = \\sqrt{1 - \\cos^2 A}"))
V.igual(S_of, sp.Rational(15, 4) * sp.sqrt(7), "discusión: área S = 15 sqrt(7)/4", en=("solucion", "S = \\dfrac{1}{2}bc\\sin A"))
V.igual(R_of, 8 * sp.sqrt(7) / 7, "discusión: circunradio R = 8 sqrt(7)/7", en=("solucion", "R = \\dfrac{a}{2\\sin A}"))

p_var = sp.Symbol("p", real=True)
sol_p = sp.solve(sp.Eq(5**2 - p_var**2, 4**2 - (6 - p_var)**2), p_var)
V.ok(sol_p == [sp.Rational(15, 4)], "método alternativo: 25 - p² = 16 - (6 - p)² ⇔ p = 15/4",
     en=("solucion", "5^2 - p^2 = 4^2 - (6 - p)^2"))
V.confirmar("solucion", "p", sol_p[0])
V.ok(sol_p[0] / 5 == sp.Rational(3, 4), "método alternativo: cos A = p/5 = 3/4",
     en=("solucion", "12p = 45"))

# Trampa y comprobación (cos B y cos C)
cosB = (a**2 + c**2 - b**2) / (2 * a * c)
cosC = (a**2 + b**2 - c**2) / (2 * a * b)
V.ok(cosC == sp.Rational(1, 8) and cosB == sp.Rational(9, 16) and cosA > cosB > cosC > 0,
     "Trampa: cos A = 3/4 > cos B = 9/16 > cos C = 1/8 > 0")
# Error de la Trampa: aislar AB = 6 (da cos C) o aislar CA = 5 (da cos B) en lugar de BC = 4
err_ab = sp.Rational(4**2 + 5**2 - 6**2, 2 * 4 * 5)
err_ca = sp.Rational(4**2 + 6**2 - 5**2, 2 * 4 * 6)
V.ok(err_ab == sp.Rational(1, 8) == cosC and err_ca == sp.Rational(9, 16) == cosB
     and 6**2 == 4**2 + 5**2 - 2 * 4 * 5 * err_ab and 5**2 == 4**2 + 6**2 - 2 * 4 * 6 * err_ca,
     "Trampa: aislar AB = 6 da 1/8 = cos C y aislar CA = 5 da 9/16 = cos B")
# Comprobación: BC es el lado menor, luego A es el ángulo menor, A < pi/3 y cos A > 1/2 (descarta 1/8 pero no 9/16)
ang = {"A": sp.acos(cosA), "B": sp.acos(cosB), "C": sp.acos(cosC)}
V.ok(a < b and a < c and ang["A"] < ang["B"] and ang["A"] < ang["C"] and ang["A"] < sp.pi / 3
     and cosA > sp.Rational(1, 2) and cosC < sp.Rational(1, 2) and cosB > sp.Rational(1, 2),
     "Comprobación: BC = 4 es el lado menor, A es el menor ángulo (A < pi/3, cos A > 1/2): descarta 1/8 y no 9/16")

# Discusión: el signo del numerador clasifica el ángulo y la desigualdad triangular equivale a |cos A| < 1
aa, bb_, cc_ = V.simbolos("aa bb_ cc_", positive=True)
V.ok(sp.expand((2 * bb_ * cc_)**2 - (bb_**2 + cc_**2 - aa**2)**2
               - (aa + bb_ + cc_) * (bb_ + cc_ - aa) * (aa + cc_ - bb_) * (aa + bb_ - cc_)) == 0
     and 4 + 5 > 6 and 4 + 6 > 5 and 5 + 6 > 4 and abs(cosA) < 1,
     "|cos A| < 1 equivale a la desigualdad triangular: (2bc)² − (b² + c² − a²)² = (a+b+c)(b+c−a)(a+c−b)(a+b−c)",
     en=("solucion", r"\sin A = \sqrt{1 - \cos^2 A}"))
V.ok(b**2 + c**2 - a**2 == 45 > 0 and cosA > 0 and 3**2 + 4**2 - 5**2 == 0
     and (sp.Rational(2**2 + 2**2 - 3**2, 2 * 2 * 2) < 0),
     "signo de b² + c² − a²: 45 > 0 (A agudo), 0 en el triángulo 3-4-5 (recto), negativo en 2-2-3 (obtuso)")

# Remisiones (clave oficial de datos/problemas.csv)
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_cl = lambda i: rc[i]["clave"].replace(" ", "")
V.ok(sp.simplify(sp.sqrt(5**2 + 4**2 - 2 * 5 * 4 * sp.cos(sp.pi / 3)) - sp.sqrt(21)) == 0
     and r"\sqrt{21}" in _cl("B2008-2") and "60" in rc["B2008-2"]["enunciado"] and "circumcircle" in rc["B2008-2"]["enunciado"],
     "cita B2008-2: dos lados y el ángulo de 60° dan el tercer lado por la ley de cosenos (AC = √21, clave oficial) y luego el circunradio")
rr_ = sp.Symbol("rr_", positive=True)
V.ok(sp.expand(1 + rr_**2 - 2 * rr_ * sp.cos(sp.pi / 3) - (rr_**2 - rr_ + 1)) == 0
     and r"\sqrt{r^2-r+1}" in _cl("B2014-2") and "distance" in rc["B2014-2"]["enunciado"],
     "cita B2014-2: la ley de cosenos con 60° da la distancia entre centros d² = 1 + r² − r (clave oficial)")
qq, rq = V.simbolos("qq rq", positive=True)
V.ok(sp.expand((sp.sqrt(qq) * sp.sqrt(rq))**2 - qq * rq) == 0
     and sp.expand(qq + rq - 2 * sp.sqrt(qq) * sp.sqrt(rq) * sp.cos(sp.pi / 3) - (qq + rq - sp.sqrt(qq) * sp.sqrt(rq))) == 0
     and "60 degrees" in rc["B2020-2"]["enunciado"] and "right triangle" in rc["B2020-2"]["enunciado"]
     and "ley de cosenos con 60" in rc["B2020-2"]["metodo"],
     "cita B2020-2: lados √a, √b, √c con un ángulo de 60° (inciso 3) y triángulo rectángulo con signo nulo de b² + c² − a² (inciso 2)")

# 3. Prácticas y respuestas
# Gemela: a=5, b=8, c=7
ag, bg, cg = sp.Integer(5), sp.Integer(8), sp.Integer(7)
V.ok(ag + cg > bg, "gemela: desigualdad triangular 5 + 7 > 8", en=("respuestas", "desigualdad triangular: $5 + 7 = 12 > 8$"))
cosAg = (bg**2 + cg**2 - ag**2) / (2 * bg * cg)
V.igual(cosAg, sp.Rational(11, 14), "gemela: cos A = 11/14")
V.confirmar("respuestas", "A", sp.acos(cosAg))
V.ok((ag**2 + bg**2 - cg**2) / (2 * ag * bg) == sp.Rational(1, 2),
     "gemela SiSeObtuvo: cos C = (25 + 64 − 49)/80 = 1/2",
     en=("respuestas", "\\cos C = \\frac{5^2 + 8^2 - 7^2}{2 \\cdot 5 \\cdot 8} = \\frac{1}{2}"))

# Variación: b=4, c=6, cos A = -1/4 -> a = 8, S = 3*sqrt(15)
bv, cv, cosAv = sp.Integer(4), sp.Integer(6), -sp.Rational(1, 4)
av_sq = bv**2 + cv**2 - 2 * bv * cv * cosAv
av = sp.sqrt(av_sq)
sinAv = sp.sqrt(1 - cosAv**2)
Sv = sp.Rational(1, 2) * bv * cv * sinAv
V.ok(av == 8 and bv + cv > av, "variación: a = BC = 8 y 4 + 6 > 8",
     en=[("respuestas", r"$b = \mathrm{CA} = 4$, $c = \mathrm{AB} = 6$"), ("respuestas", "16 + 36 + 12 = 64")])
V.confirmar("respuestas", "a", av)
V.igual(sinAv, sp.sqrt(15) / 4, "variación: sin A = sqrt(15)/4", en=("respuestas", "\\sin A = \\sqrt{1 - \\left(-\\dfrac{1}{4}\\right)^2}"))
V.igual(Sv, 3 * sp.sqrt(15), "variación: área 3 sqrt(15)", en=("respuestas", "S = \\dfrac{1}{2} \\cdot 4 \\cdot 6"))
V.confirmar("respuestas", "S", Sv)
V.ok(sp.sqrt(bv**2 + cv**2 + 2 * bv * cv * cosAv) == 2 * sp.sqrt(10),
     "variación SiSeObtuvo: error de signo da sqrt(40) = 2 sqrt(10)")

# Transferencia: AB = 9, BC = 7, CA = 4, D en AB con AD = 3 -> cos A = 2/3, CD = 3
at, bt, ct, dt = sp.Integer(7), sp.Integer(4), sp.Integer(9), sp.Integer(3)
V.ok(bt + at > ct and dt < ct, "transferencia: desigualdad triangular 4 + 7 > 9 y D en el lado AB (AD = 3 < 9)",
     en=("respuestas", "desigualdad triangular: $4 + 7 = 11 > 9$"))
cost = (bt**2 + ct**2 - at**2) / (2 * bt * ct)
V.igual(cost, sp.Rational(2, 3), "transferencia: cos A = (16 + 81 − 49)/72 = 2/3", en=("respuestas", "ley de cosenos: $a$ opuesto a $A$"))
V.confirmar("respuestas", "A", sp.acos(cost))
CD2 = bt**2 + dt**2 - 2 * bt * dt * cost
V.igual(CD2, 9, "transferencia: CD² = 16 + 9 − 16 = 9", en=("respuestas", r"\mathrm{CD}^2"))
V.confirmar("respuestas", "CD", sp.sqrt(CD2))
V.ok(sp.sqrt(CD2) == 3 and sp.sqrt(CD2) > 0, "transferencia: CD = 3", en=("respuestas", r"Por tanto, $\mathrm{CD} = 3$"))
# comprobación independiente por coordenadas: A(0, 0), B(9, 0), C(4 cos A, 4 sin A), D(3, 0)
Cx_t, Cy_t = bt * cost, bt * sp.sqrt(1 - cost**2)
V.ok(sp.simplify((Cx_t - ct)**2 + Cy_t**2 - at**2) == 0 and sp.simplify((Cx_t - dt)**2 + Cy_t**2 - 9) == 0,
     "transferencia: por coordenadas BC = 7 y CD = 3 con C = (8/3, 4√5/3)")
V.ok(len({tuple(sorted((at, bt, ct))), (4, 5, 6), (5, 7, 8)}) == 3 and cost not in (sp.Rational(3, 4), sp.Rational(11, 14)),
     "transferencia: triángulo 4-7-9 distinto de los de la gemela (5-7-8) y del oficial (4-5-6); ningún cos coincide con el del oficial")
cosB_t = (at**2 + ct**2 - bt**2) / (2 * at * ct)
V.ok(cosB_t == sp.Rational(19, 21),
     "transferencia SiSeObtuvo: cos B = (81 + 49 − 16)/126 = 19/21 (ley de cosenos en el vértice B)",
     en=("respuestas", r"\cos B = \frac{9^2 + 7^2 - 4^2}{2 \cdot 9 \cdot 7}"))

# 4. Prácticas adicionales (d combinada, e inversa)
Rr = sp.Rational
xs, = V.simbolos("xs")


def triangulo(l1, l2, l3):
    """¿Existe el triángulo de lados exactos l1, l2, l3?"""
    return l1 + l2 > l3 and l1 + l3 > l2 and l2 + l3 > l1


def obtusangulo(l1, l2, l3):
    m_, p_, q_ = sorted((l1, l2, l3))
    return triangulo(l1, l2, l3) and m_**2 + p_**2 < q_**2


# Combinada: lados x, x + 1, x + 2 (ley de cosenos + desigualdad cuadrática)
malla = [Rr(n_, 8) for n_ in range(1, 64)]          # x = 1/8, 2/8, ..., 63/8
V.ok(all(((x_ + 2)**2 + x_**2 - (x_ + 1)**2) > 0 and ((x_ + 2)**2 + (x_ + 1)**2 - x_**2) > 0 for x_ in malla)
     and all(sorted((x_, x_ + 1, x_ + 2))[-1] == x_ + 2 for x_ in malla),
     "combinada: los ángulos opuestos a x y a x + 1 son siempre agudos (b² + c² − a² > 0 con a ≤ c): solo el opuesto a x + 2 puede ser obtuso",
     en=("respuestas:combinada", "El ángulo mayor es el opuesto"))
V.ok(sp.solveset(xs + (xs + 1) > xs + 2, xs, sp.S.Reals) == sp.Interval.open(1, sp.oo)
     and sp.solveset(xs + (xs + 2) > xs + 1, xs, sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.oo)
     and sp.solveset((xs + 1) + (xs + 2) > xs, xs, sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.oo)
     and all(triangulo(x_, x_ + 1, x_ + 2) == (x_ > 1) for x_ in malla),
     "combinada: de las tres desigualdades triangulares, con x > 0 solo x + (x + 1) > x + 2 ⇔ x > 1 restringe",
     en=("respuestas:combinada", r"x + (x + 1) > x + 2 \iff x > 1"))
num_C = xs**2 + (xs + 1)**2 - (xs + 2)**2
cosC = num_C / (2 * xs * (xs + 1))
V.ok(sp.simplify(cosC - (xs - 3) / (2 * xs)) == 0 and all((2 * x_ * (x_ + 1)) > 0 for x_ in malla),
     "combinada: cos C = (x² + (x + 1)² − (x + 2)²) / (2x(x + 1)) = (x − 3)/(2x), con denominador positivo",
     en=("respuestas:combinada", r"\cos C = \dfrac{x^2 + (x + 1)^2 - (x + 2)^2}{2x(x + 1)}"))
V.ok(all((cosC.subs(xs, x_) < 0) == (num_C.subs(xs, x_) < 0) for x_ in malla)
     and sp.solveset(cosC < 0, xs, sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, 3),
     "combinada: cos C < 0 ⇔ numerador < 0 (el denominador es positivo)",
     en=("respuestas:combinada", r"x^2 + (x + 1)^2 - (x + 2)^2 < 0"))
V.ok(sp.expand(xs**2 + xs**2 + 2 * xs + 1 - xs**2 - 4 * xs - 4 - (xs**2 - 2 * xs - 3)) == 0
     and sp.expand(num_C - (xs**2 - 2 * xs - 3)) == 0
     and sp.solveset(xs**2 - 2 * xs - 3 < 0, xs, sp.S.Reals) == sp.Interval.open(-1, 3),
     "combinada: x² + x² + 2x + 1 − x² − 4x − 4 = x² − 2x − 3 (y x² − 2x − 3 < 0 ⇔ −1 < x < 3)",
     en=("respuestas:combinada", r"x^2 + x^2 + 2x + 1 - x^2 - 4x - 4 = x^2 - 2x - 3"))
V.ok(sp.expand((xs - 3) * (xs + 1) - (xs**2 - 2 * xs - 3)) == 0 and sp.solve(xs**2 - 2 * xs - 3, xs) == [-1, 3]
     and sp.solveset((xs - 3) * (xs + 1) < 0, xs, sp.S.Reals) == sp.Interval.open(-1, 3),
     "combinada: (x − 3)(x + 1) < 0 ⇔ −1 < x < 3 (parábola hacia arriba, negativa entre sus raíces −1 y 3)",
     en=("respuestas:combinada", r"(x - 3)(x + 1) < 0"))
sol_comb = sp.Interval.open(1, sp.oo) & sp.Interval.open(-1, 3) & sp.Interval.open(0, sp.oo)
V.ok(sol_comb == sp.Interval.open(1, 3)
     and all(obtusangulo(x_, x_ + 1, x_ + 2) == (1 < x_ < 3) for x_ in malla)
     and obtusangulo(Rr(2), 3, 4) and obtusangulo(Rr(3, 2), Rr(5, 2), Rr(7, 2)),
     "combinada: obtusángulo ⇔ 1 < x < 3 (comprobado con los 63 valores de x entre 1/8 y 63/8)",
     en=("respuestas:combinada", r"Junto con la existencia, $x > 1$"))
V.ok(Rr(3**2 + 4**2 - 5**2, 2 * 3 * 4) == 0 == cosC.subs(xs, 3) and not obtusangulo(Rr(3), 4, 5),
     "combinada: con x = 3 (lados 3, 4, 5), cos C = 0: rectángulo, no obtusángulo",
     en=("respuestas:combinada", r"\cos C = \dfrac{9 + 16 - 25}{24} = 0"))
V.ok(Rr(16 + 25 - 36, 40) == Rr(1, 8) == cosC.subs(xs, 4) and Rr(25 + 36 - 16, 60) > 0 and Rr(16 + 36 - 25, 48) > 0
     and not obtusangulo(Rr(4), 5, 6) and 4 > 3,
     "combinada: el triángulo 4, 5, 6 del oficial es el de x = 4 > 3: cos C = 1/8 > 0 y los otros dos cosenos (3/4 y 9/16) también positivos",
     en=("respuestas:combinada", r"\cos C = \dfrac{16 + 25 - 36}{40}"))
V.ok(sp.solveset((xs - 3) * (xs + 1) < 0, xs, sp.S.Reals).contains(Rr(1, 2)) and not triangulo(Rr(1, 2), Rr(3, 2), Rr(5, 2))
     and Rr(1, 2) + Rr(3, 2) == 2 < Rr(5, 2),
     "combinada, «Si se obtuvo −1 < x < 3»: x = 1/2 cumple la cuadrática, pero (1/2, 3/2, 5/2) no es triángulo (1/2 + 3/2 = 2 < 5/2)")
V.ok(sol_comb != sp.Interval.open(-1, 3) and sol_comb != sp.Interval.open(1, sp.oo) and sol_comb != sp.Interval.open(0, 3),
     "combinada: usa de verdad los dos sub-temas: la cuadrática sola da (−1, 3), la existencia sola x > 1 y ninguna da (1, 3)")

# Inversa: AB = 9, BC = 6, cos A = 7/9 → CA = 5 o CA = 9
a_i, c_i, cosA_i = sp.Integer(6), sp.Integer(9), Rr(7, 9)
b_s = sp.Symbol("b_s", positive=True)
V.exento("respuestas:inversa", "Sean $a = \\mathrm{BC} = 6$", "asignación de notación con los datos del enunciado")
V.ok(2 * c_i * cosA_i == 14
     and sp.expand(a_i**2 - (b_s**2 + c_i**2 - 2 * b_s * c_i * cosA_i) - (-(b_s**2 - 14 * b_s + 45))) == 0,
     "inversa: 6² = b² + 9² − 2·b·9·7/9 ⇔ 36 = b² + 81 − 14b ⇔ b² − 14b + 45 = 0",
     en=("respuestas:inversa", r"a^2 = b^2 + c^2 - 2bc\cos A \iff 36 = b^2 + 81 - 14b"))
V.ok(sp.expand((b_s - 5) * (b_s - 9) - (b_s**2 - 14 * b_s + 45)) == 0 and sp.solve(b_s**2 - 14 * b_s + 45, b_s) == [5, 9]
     and 5 + 9 == 14 and 5 * 9 == 45,
     "inversa: b² − 14b + 45 = (b − 5)(b − 9), de raíces 5 y 9",
     en=("respuestas:inversa", r"b^2 - 14b + 45 = 0 \iff (b - 5)(b - 9) = 0"))
V.ok(sp.solve(sp.Eq(b_s**2 - 14 * b_s + 45, 0), b_s) == [5, 9],
     "inversa: la ecuación tiene exactamente dos raíces positivas, 5 y 9",
     en=("respuestas:inversa", r"Raíces: $b = 5$ y $b = 9$"))
V.ok(triangulo(sp.Integer(5), a_i, c_i) and triangulo(sp.Integer(9), a_i, c_i) and 5 + 6 > 9 and 9 + 6 > 9,
     "inversa: los dos valores de CA dan triángulo (5 + 6 > 9 y 9 + 6 > 9)",
     en=("respuestas:inversa", r"Con $b = 5$: $5 + 6 = 11 > 9$"))
for b_c, num_c, den_c, nn_c, dd_c in ((5, 25 + 81 - 36, 2 * 5 * 9, 70, 90), (9, 81 + 81 - 36, 2 * 9 * 9, 126, 162)):
    V.ok((b_c**2 + c_i**2 - a_i**2) == num_c and Rr(num_c, den_c) == Rr(nn_c, dd_c) == cosA_i and den_c == dd_c and num_c == nn_c,
         f"inversa: con CA = {b_c}, cos A = ({b_c}² + 81 − 36)/(2·{b_c}·9) = {nn_c}/{dd_c} = 7/9 (el dato del enunciado)",
         en=("respuestas:inversa", f"Comprobación con $b = {b_c}$"))
sinA_i = sp.sqrt(1 - cosA_i**2)
V.ok(sinA_i ==4 * sp.sqrt(2) / 9 and 9 * sinA_i == 4 * sp.sqrt(2) and 1 - Rr(49, 81) == Rr(32, 81),
     "inversa: sin A = √(1 − 49/81) = 4√2/9 y la distancia de B a la recta CA es 9 sin A = 4√2",
     en=("respuestas:inversa", r"\sin A = \sqrt{1 - \dfrac{49}{81}}"))


def n_triangulos(lado_a):
    """Triángulos con AB = 9, cos A = 7/9 y BC = lado_a (exacto): raíces positivas de b² − 14b + 81 − a² = 0."""
    raices = sp.solve(b_s**2 - 14 * b_s + 81 - lado_a**2, b_s)
    return len({r_ for r_ in raices if r_.is_real and r_ > 0 and triangulo(r_, lado_a, c_i)})


V.ok(n_triangulos(a_i) == 2 and n_triangulos(Rr(15, 2)) == 2 and n_triangulos(4 * sp.sqrt(2)) == 1
     and n_triangulos(sp.Integer(9)) == 1 and n_triangulos(sp.Integer(10)) == 1
     and n_triangulos(sp.Integer(5)) == 0 and n_triangulos(sp.Integer(1)) == 0,
     "inversa: con AB = 9 y cos A = 7/9 hay 2 triángulos si 4√2 < BC < 9 (BC = 6 y 15/2), 1 si BC = 4√2 o BC ≥ 9 y 0 si BC < 4√2")
# Los dos triángulos por coordenadas: A(0, 0), B(9, 0), C = b(cos A, sin A)
for b_i in (5, 9):
    Cx_i, Cy_i = b_i * cosA_i, b_i * sinA_i
    V.ok(sp.simplify((Cx_i - 9)**2 + Cy_i**2 - 36) == 0 and Cy_i > 0 and sp.simplify(Cx_i**2 + Cy_i**2 - b_i**2) == 0
         and Rr(Cx_i) / b_i == cosA_i,
         f"inversa: con CA = {b_i}, C = {b_i}(cos A, sin A) cumple BC = 6 y cos A = 7/9 (coordenadas)")
V.ok(sorted((9, 6, 5)) != sorted((9, 6, 9)) and (9 == 9),
     "inversa, «Si se obtuvo CA = 5»: con CA = 9 el triángulo (9, 6, 9) es isósceles con AB = CA y existe; es distinto de (9, 6, 5)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm_clave(tk) for tk in r["clave"].split("|")) for i, r in rc.items()}
_nuevas = {
    "combinada": {"1<x<3"},
    "combinada (intervalo)": {"(1,3)"},
    "inversa": {"5", "9"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
