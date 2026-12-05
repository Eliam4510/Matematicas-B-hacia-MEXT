"""Verificación de MEXT 2025 · Sección 1 · Pregunta 2 (B2025-1-2).

Comprueba las hipótesis del teorema del valor medio para f(x) = x^3 - x/2 + 2 en [-1, 1],
la pendiente secante 1/2, las dos raíces c = ±1/sqrt(3) en (-1, 1), el descarte de la negativa,
la clave sqrt(3), la figura lateral, la discusión, la trampa y las seis prácticas (gemela, variación,
transferencia, combinada con ALG.AMGM, inversa e intención).

Uso:  python contenido/oficiales/B2025-1-2/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, c, al, be, ga, r = V.simbolos("x c alpha beta gamma r")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**3 - x / 2 + 2
V.ok(f.is_polynomial(x), "f(x) = x³ − x/2 + 2 es un polinomio: continua en [−1, 1] y derivable en (−1, 1)",
     en=("solucion", "es un polinomio: es continua en $[-1, 1]$"))
m = (f.subs(x, 1) - f.subs(x, -1)) / (1 - (-1))
V.ok(f.subs(x, -1) == R(3, 2) and f.subs(x, 1) == R(5, 2) and m == R(1, 2),
     "f(−1) = 3/2, f(1) = 5/2 y pendiente de la secante m = 1/2")
V.confirmar("solucion", "m", m)

fp = sp.diff(f, x)
sols = sorted(sp.solve(sp.Eq(fp.subs(x, c), m), c))
V.ok(fp == 3 * x**2 - R(1, 2) and sols == [-1 / sp.sqrt(3), 1 / sp.sqrt(3)],
     "f'(c) = 3c² − 1/2 = 1/2 ⇔ 3c² = 1 ⇔ c = ±1/√3",
     en=[("solucion", "la condición $f'(c) = m$ es $3c^2 - \\dfrac{1}{2} = \\dfrac{1}{2}$"),
         ("solucion", "$3c^2 = 1 \\iff c^2 = \\dfrac{1}{3}$")])
V.ok(all(-1 < s < 1 for s in sols) and [s for s in sols if s > 0] == [1 / sp.sqrt(3)],
     "ambas raíces están en (−1, 1); con c > 0 queda c = 1/√3 (denominador √3)",
     en=[("solucion", "Ambas raíces cumplen $-1 < c < 1$"),
         ("solucion", "el denominador pedido es $\\sqrt{3}$")])

V.clave([sp.sqrt(3)])
V.ok(float(V.fila["puntos"]) == 5, "nota de la respuesta: 5 puntos asignados a la casilla ①")

# Figura lateral (figuras/solucion.tex): ventana x ∈ [-1.35, 1.35], y ∈ [-0.20, 3.25]
sec = sp.expand(m * (x + 1) + f.subs(x, -1))
c_pos = 1 / sp.sqrt(3)
fc = sp.simplify(f.subs(x, c_pos))
tang = sp.expand(m * (x - c_pos) + fc)
V.ok(sec == x / 2 + 2 and sp.simplify(fc - (2 - sp.sqrt(3) / 18)) == 0
     and sp.simplify(tang - (x / 2 + 2 - 2 * sp.sqrt(3) / 9)) == 0
     and abs(float(c_pos) - 0.577350) < 1e-5
     and abs(float(fc) - 1.903775) < 1e-5
     and abs(float(2 - 2 * sp.sqrt(3) / 9) - 1.615100) < 1e-5,
     "figura: secante x/2 + 2, punto (1/√3, 2 − √3/18), tangente x/2 + 2 − 2√3/9 (coordenadas exactas)")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
fgen = al * x**3 + be * x + ga
mgen = sp.simplify((fgen.subs(x, r) - fgen.subs(x, -r)) / (2 * r))
V.ok(sp.simplify(mgen - (al * r**2 + be)) == 0
     and set(sp.solve(sp.Eq(sp.diff(fgen, x).subs(x, c), mgen), c)) == {-r / sp.sqrt(3), r / sp.sqrt(3)}
     and float(sp.sqrt(3)) > 1
     and sp.diff(fgen, x).subs(x, 0) == be and sp.simplify(be - mgen) != 0,
     "generalización: para g(x) = αx³ + βx + γ en [−r, r], m = αr² + β, c = ±r/√3 ∈ (−r, r), g'(0) = β ≠ m",
     en=[("solucion", "$m = \\dfrac{g(r) - g(-r)}{2r}"),
         ("solucion", "$g'(c) = m \\iff 3\\alpha c^2 = \\alpha r^2")])
# Hipótesis α ≠ 0 de la fórmula c = ±r/√3: sin ella (g lineal) la ecuación g'(c) = m es una identidad y no determina c
g_lin = (fgen.subs(al, 0))
m_lin = sp.simplify((g_lin.subs(x, r) - g_lin.subs(x, -r)) / (2 * r))
V.ok(sp.simplify(sp.diff(g_lin, x) - m_lin) == 0,
     "generalización, hipótesis α ≠ 0: con α = 0, g'(x) = β = m para todo x (todo punto sirve) y la fórmula c = ±r/√3 deja de ser válida")
V.ok(fp.subs(x, 0) == R(-1, 2) and fp.subs(x, 0) != m,
     "discusión: el punto medio 0 da f'(0) = −1/2 ≠ 1/2")

# Método directo: solo cuenta la parte impar en un intervalo simétrico
par_impar = sp.expand((f - f.subs(x, -x)) / 2)       # parte impar de f
V.ok(par_impar == x**3 - x / 2 and sp.expand(f.subs(x, 1) - f.subs(x, -1) - 2 * par_impar.subs(x, 1)) == 0
     and 2 * (1 - R(1, 2)) == 1 and (f.subs(x, 1) - f.subs(x, -1)) / 2 == m,
     "método directo: parte impar x³ − x/2; f(1) − f(−1) = 2(1 − 1/2) = 1 y m = 1/2",
     en=("solucion", "En $[-1, 1]$ solo cuenta la parte impar"))
V.ok(sp.solve(sp.Eq(3 * c**2 - R(1, 2), R(1, 2)), c) == [-1 / sp.sqrt(3), 1 / sp.sqrt(3)]
     and sp.solve(sp.Eq(c**2, R(1, 3)), c)[-1] == 1 / sp.sqrt(3) and 1 / (1 / sp.sqrt(3)) == sp.sqrt(3),
     "método directo: 3c² − 1/2 = 1/2 ⇔ c² = 1/3; c > 0 da c = 1/√3 y la casilla √3",
     en=("solucion", r"$3c^2 - \frac{1}{2} = \frac{1}{2}$ y $c > 0$ dan"))

# Parte impar en general: f(r) − f(−r) = 2·(parte impar en r), con cualquier f (p. ej. con una parte par e^{x²})
fgen2 = x**5 - 3 * x**3 + 4 * x + sp.exp(x**2) + 7 * x**4 + 2
V.ok(sp.simplify(fgen2.subs(x, r) - fgen2.subs(x, -r) - 2 * (r**5 - 3 * r**3 + 4 * r)) == 0,
     "regla 2: en [−r, r], f(r) − f(−r) = 2·(parte impar de f en r); la constante y las potencias pares se cancelan (instancia con x⁴, e^{x²} y constantes)")

# Remisiones: contra su clave oficial
probs = {r_["id"]: r_ for r_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
cl19 = [s.strip() for s in probs["B2019-1-3"]["clave"].split("|")]
pq = V.simbolos("pq")[0]
xm = sp.Rational(-1 + 3, 2)                       # punto medio de las abscisas −1 y 3
V.ok(sp.diff(x**2, x).subs(x, xm) == R(9 - 1, 3 - (-1)) and xm == 1 and cl19 == ["2", "-1", "1", "1"],
     "cita B2019-1-3: en y = x² la tangente paralela a la cuerda por (−1, 1) y (3, 9) toca en el punto medio de las abscisas, x = 1 (clave oficial 2 | −1 | 1 | 1)")
cl10 = [s.strip() for s in probs["B2010-6"]["clave"].split("|")]
t_, x0_, al_ = V.simbolos("t x0 al")
ba, bb, bc, bd = V.simbolos("ba bb bc bd")
cub = al * x**3 + ba * x**2 + bb * x + bc                       # cúbica general (α ≠ 0)
x_inf = sp.solve(sp.diff(cub, x, 2), x)[0]                      # abscisa del punto de inflexión
tras = sp.expand(cub.subs(x, x_inf + t_) - cub.subs(x, x_inf))
V.ok(sp.simplify(x_inf + ba / (3 * al)) == 0 and sp.expand(tras.coeff(t_, 2)) == 0
     and sp.simplify(tras.coeff(t_, 1) - sp.diff(cub, x).subs(x, x_inf)) == 0
     and sp.simplify(tras - (al * t_**3 + sp.diff(cub, x).subs(x, x_inf) * t_)) == 0
     and sp.simplify(cub.subs(x, x_inf + t_) - (al * t_**3 + sp.diff(cub, x).subs(x, x_inf) * t_ + cub.subs(x, x_inf))) == 0,
     "cita B2010-6: con t = x − x₀ (x₀ = abscisa de inflexión), toda cúbica queda αt³ + βt + γ (β = f'(x₀), γ = f(x₀)), sin término cuadrático")
cr = sp.Symbol("cr")
cub2 = sp.expand(cub)
m2 = sp.cancel((cub.subs(x, x_inf + r) - cub.subs(x, x_inf - r)) / (2 * r))
sol2 = sp.solve(sp.Eq(sp.diff(cub, x).subs(x, cr), m2), cr)
esperadas = [x_inf - r / sp.sqrt(3), x_inf + r / sp.sqrt(3)]
V.ok(len(sol2) == 2
     and all(any(sp.simplify(s - e_) == 0 for s in sol2) for e_ in esperadas)
     and all(sp.simplify(s - x_inf) != 0 for s in sol2),
     "discusión: en [x₀ − r, x₀ + r] (x₀ = abscisa de inflexión) los puntos del teorema son c = x₀ ± r/√3, ninguno es el punto medio x₀")
f60 = x**3 - 12 * x**2 + 48 * x - 68
V.ok(sp.solve(sp.diff(f60, x, 2), x) == [4] and f60.subs(x, 4) == -4 and sp.diff(f60, x).subs(x, 4) == 0
     and sp.expand(f60.subs(x, x + 4) - f60.subs(x, 4) - x**3) == 0 and cl10[-3:] == ["4", "4", "-4"],
     "cita B2010-6 (clave): f = x³ − 12x² + 48x − 68 tiene su inflexión en (4, −4) y, trasladada, queda y = x³")

# Trampa: los dos errores típicos y su comprobación
f_menos_mal = -1 - R(1, 2) + 2                                  # f(−1) con el signo cambiado
m_sin_dividir = f.subs(x, 1) - f.subs(x, -1)                    # sin dividir entre b − a = 2
m_signo = (f.subs(x, 1) - f_menos_mal) / 2
cr1 = sorted(sp.solve(sp.Eq(fp.subs(x, c), 1), c))
V.ok(m_sin_dividir == 1 and f_menos_mal == R(1, 2) and m_signo == 1 and cr1 == [-1 / sp.sqrt(2), 1 / sp.sqrt(2)]
     and f.subs(x, -1) == R(3, 2) and (-x / 2).subs(x, -1) == R(1, 2)
     and fp.subs(x, 1 / sp.sqrt(2)) == 1
     and sp.sqrt(3) / 3 != sp.sqrt(3) and sp.simplify(1 / sp.sqrt(3) - sp.sqrt(3) / 3) == 0,
     "Trampa: √3/3 es c racionalizado, no el denominador; sin dividir entre b − a, o con f(−1) = 1/2, resulta m = 1 y c = 1/√2 (casilla √2), con f'(1/√2) = 1")
V.ok(fp.subs(x, c_pos) == R(1, 2) and 0 < c_pos < 1 and 3 * R(1, 3) - R(1, 2) == R(1, 2),
     "Trampa, comprobación: f'(1/√3) = 1/2 = (f(1) − f(−1))/2 y 0 < 1/√3 < 1")
# Comprobación (leer la casilla como c = 1/casilla): cada resultado erróneo de la Trampa queda delatado
c_rac = 1 / (sp.sqrt(3) / 3)                                    # casilla √3/3 ⇒ c = 1/(√3/3) = √3
c_s2 = 1 / sp.sqrt(2)                                           # casilla √2 ⇒ c = 1/√2
V.ok(sp.simplify(c_rac - sp.sqrt(3)) == 0 and not (-1 < c_rac < 1) and fp.subs(x, c_rac) == R(17, 2) and fp.subs(x, c_rac) != m
     and fp.subs(x, c_s2) == 1 and fp.subs(x, c_s2) != m and -1 < c_s2 < 1
     and fp.subs(x, 1 / sp.sqrt(3)) == m,
     "Comprobación: casilla √3 ⇒ f'(1/√3) = 1/2 = m; casilla √3/3 ⇒ c = √3 ∉ (−1, 1) (f'(√3) = 17/2 ≠ m); casilla √2 ⇒ f'(1/√2) = 1 ≠ m")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
# Gemela: f(x) = x^3 - 2x + 1 en [-2, 2]
fg = x**3 - 2 * x + 1
mg = (fg.subs(x, 2) - fg.subs(x, -2)) / (2 - (-2))
V.ok(fg.is_polynomial(x), "gemela: polinomio continuo en [−2, 2] y derivable en (−2, 2)",
     en=("respuestas", "$f$ es un polinomio: continua en $[-2, 2]$"))
V.confirmar("respuestas", "m", mg)
solg = sorted(sp.solve(sp.Eq(sp.diff(fg, x).subs(x, c), mg), c))
V.ok(solg == [-2 / sp.sqrt(3), 2 / sp.sqrt(3)] and all(-2 < s < 2 for s in solg)
     and sp.simplify(2 / sp.sqrt(3) - 2 * sp.sqrt(3) / 3) == 0
     and abs(float(2 / sp.sqrt(3)) - 1.15) < 0.01
     and 2 * sp.sqrt(3) / 3 != sp.sqrt(3),
     "gemela: c = 2√3/3 ∈ (−2, 2), distinta de la clave oficial √3",
     en=[("respuestas", "$f'(x) = 3x^2 - 2$; la ecuación $f'(c) = m$"),
         ("respuestas", r"Las soluciones son $c = \pm \dfrac{2}{\sqrt{3}}")])
cg = 2 * sp.sqrt(3) / 3
V.ok(cg > 0 and sp.simplify(cg * 3 - 2 * sp.sqrt(3)) == 0 and 2 * sp.sqrt(3) != sp.sqrt(3)
     and sp.simplify(cg - 2 / sp.sqrt(3)) == 0,
     "gemela: con la casilla en □/3, c = 2√3/3 = (2√3)/3 y la casilla vale 2√3 (distinta de la clave oficial √3)",
     en=[("respuestas", "Como se pide el valor positivo ($c > 0$)"),
         ("respuestas", "Comparando con")])
V.ok(R(2, 3) != cg and abs(float(R(2, 3)) - 0.6667) < 1e-3
     and sp.diff(fg, x).subs(x, R(2, 3)) != mg,
     "gemela, «Si se obtuvo 2»: c = 2/3 ≈ 0.67 no cumple f'(c) = 2; la solución es 2√3/3 ≈ 1.15")
m_sd = fg.subs(x, 2) - fg.subs(x, -2)                           # sin dividir entre b − a = 4
c_sd = [s_ for s_ in sp.solve(sp.Eq(sp.diff(fg, x).subs(x, c), m_sd), c) if s_ > 0]
V.ok(m_sd == 8 and c_sd == [sp.sqrt(30) / 3] and sp.simplify(c_sd[0]**2 - R(10, 3)) == 0
     and sp.simplify(c_sd[0] * 3 - sp.sqrt(30)) == 0 and m_sd / 4 == mg
     and sp.simplify(sp.diff(fg, x).subs(x, c_sd[0]) - 8) == 0 and 8 != mg,
     "gemela, «Si se obtuvo √30»: sin dividir entre b − a = 4, m = 8, c² = 10/3, c = √30/3 (casilla √30), y f'(√30/3) = 8 ≠ 2")

# Variación: f(x) = ln x en [1, e^2]
fv = sp.log(x)
mv = sp.simplify((fv.subs(x, sp.E**2) - fv.subs(x, 1)) / (sp.E**2 - 1))
cv = sp.solve(sp.Eq(sp.diff(fv, x).subs(x, c), mv), c)
V.ok(sp.simplify(mv - 2 / (sp.E**2 - 1)) == 0 and len(cv) == 1 and sp.simplify(cv[0] - (sp.E**2 - 1) / 2) == 0
     and 1 < cv[0] < sp.E**2 and sp.E**2 > 3 and cv[0] != sp.sqrt(3),
     "variación: en [1, e²], c = (e² − 1)/2 ∈ (1, e²), distinta de √3",
     en=[("respuestas", "Como $[1, e^2] \\subset (0, \\infty)$"),
         ("respuestas", "\\dfrac{f(e^2) - f(1)}{e^2 - 1}"),
         ("respuestas", "$f'(x) = \\dfrac{1}{x}$; la condición $f'(c) = \\dfrac{2}{e^2 - 1}$"),
         ("respuestas", "Comprobación: como $e^2 > 3$")])
V.ok(sp.simplify(sp.diff(fv, x).subs(x, (sp.E**2 + 1) / 2) - 2 / (sp.E**2 + 1)) == 0
     and 2 / (sp.E**2 + 1) != mv,
     "variación, «Si se obtuvo (e² + 1)/2»: f'((e² + 1)/2) = 2/(e² + 1) ≠ 2/(e² − 1)")

# Transferencia: 1/8 < sqrt(10) - 3 < 1/6 con sqrt(x) en [9, 10]
ft = sp.sqrt(x)
c_tr = sp.solve(sp.Eq(sp.diff(ft, x).subs(x, c), (ft.subs(x, 10) - ft.subs(x, 9)) / (10 - 9)), c)[0]
V.ok(9 < c_tr < 10 and 3 < sp.sqrt(c_tr) < 4 and 6 < 2 * sp.sqrt(c_tr) < 8
     and R(1, 8) < sp.sqrt(10) - 3 < R(1, 6),
     "transferencia: existe c ∈ (9, 10) con √10 − 3 = 1/(2√c), y 1/8 < √10 − 3 < 1/6",
     en=[("respuestas", "Como $[9, 10] \\subset (0, \\infty)$"),
         ("respuestas", "por el TVM existe $c \\in (9, 10)$"),
         ("respuestas", "Es decir, $\\sqrt{10} - 3 = \\dfrac{1}{2\\sqrt{c}}$"),
         ("respuestas", "Como $9 < c < 10 < 16$"),
         ("respuestas", "Al tomar recíprocos entre positivos")])


# La gemela conserva la propiedad de los números del oficial (ESTANDAR §4.5): intervalo simétrico [−a, a] y cúbica sin término cuadrático
V.ok(fg.coeff(x, 2) == 0 and sp.Poly(fg, x).degree() == 3 and sp.Poly(fg, x).LC() == 1
     and solg == [-2 / sp.sqrt(3), 2 / sp.sqrt(3)] and sp.simplify(cg - 2 / sp.sqrt(3)) == 0,
     "gemela: conserva la propiedad del oficial (cúbica x³ + px + q sin término cuadrático, en [−2, 2]) y c = r/√3 = 2/√3 = 2√3/3 con r = 2")

# =============================================================================================
# 4. Prácticas adicionales: combinada (ALG.AMGM), inversa e intención
# =============================================================================================
kk, hh, c0, aa, bb, rr = V.simbolos("kk hh c0 aa bb rr")
al_, be_, ga_ = V.simbolos("al_ be_ ga_")

# ---- Combinada: f(x) = x + 45/x, f(a) = f(b) = 18, Rolle y desigualdad entre las medias -----------------
fc = x + 45 / x
raices18 = sorted(sp.solve(sp.Eq(fc, 18), x))
V.ok(sp.expand((x - 3) * (x - 15) - (x**2 - 18 * x + 45)) == 0 and sp.simplify(sp.Eq(fc, 18).lhs * x - (x**2 + 45)) == 0
     and sp.expand(x**2 - 18 * x + 45 - (x * fc - 18 * x)) == 0 and raices18 == [3, 15],
     "combinada: f(x) = 18 ⇔ x² − 18x + 45 = 0 ⇔ (x − 3)(x − 15) = 0, raíces 3 y 15",
     en=[("respuestas:combinada", r"x + \dfrac{45}{x} = 18 \iff x^2 - 18x + 45 = 0"),
         ("respuestas:combinada", r"x^2 - 18x + 45 = (x - 3)(x - 15)")])
V.ok(fc.subs(x, 3) == 18 and fc.subs(x, 15) == 18 and R(45, 3) == 15 and R(45, 15) == 3,
     "combinada: f(3) = 3 + 15 = 18 y f(15) = 15 + 3 = 18",
     en=("respuestas:combinada", r"f(3) = 3 + \dfrac{45}{3} = 18"))
V.ok(sp.singularities(fc, x) == sp.FiniteSet(0) and 0 not in sp.Interval(3, 15) and fc.is_rational_function(x),
     "combinada: f es racional con única singularidad en 0 ∉ [3, 15]: continua en [3, 15] y derivable en (3, 15)",
     en=("respuestas:combinada", "es continua en $[3, 15]$"))
m_rolle = (fc.subs(x, 15) - fc.subs(x, 3)) / (15 - 3)
V.ok(m_rolle == 0, "combinada: pendiente de la secante (18 − 18)/12 = 0",
     en=("respuestas:combinada", r"\dfrac{f(15) - f(3)}{15 - 3}"))
fcp = sp.diff(fc, x)
c_rolle = [s for s in sp.solve(sp.Eq(fcp, 0), x) if s > 0]
V.ok(fcp == 1 - 45 / x**2 and sp.solve(sp.Eq(fcp.subs(x, c), 0), c) == [-3 * sp.sqrt(5), 3 * sp.sqrt(5)]
     and sp.solve(sp.Eq(c**2, 45), c)[1] == 3 * sp.sqrt(5) and c_rolle == [3 * sp.sqrt(5)],
     "combinada: f'(x) = 1 − 45/x², f'(c) = 0 ⇔ c² = 45 y, con c > 0, c = 3√5",
     en=("respuestas:combinada", r"f'(x) = 1 - \dfrac{45}{x^2}"))
V.ok(3 < 3 * sp.sqrt(5) < 15 and 3**2 < 45 < 15**2 and 9 < 45 < 225 and abs(float(3 * sp.sqrt(5)) - 6.708) < 1e-3,
     "combinada: c = 3√5 ≈ 6.71 ∈ (3, 15), pues 9 < 45 < 225",
     en=("respuestas:combinada", r"$c = 3\sqrt{5} \in (3, 15)$"))
V.ok(fcp.subs(x, 3 * sp.sqrt(5)) == 0 and sp.diff(fc, x, 2).subs(x, 3 * sp.sqrt(5)) > 0,
     "combinada: f'(3√5) = 0 con f'' > 0 en ese punto (mínimo de f)")
# (2) AM-GM
V.ok(all(sp.simplify(fc.subs(x, v) - 6 * sp.sqrt(5)) >= 0 for v in [R(1, 10), 1, 2, 3, 5, 6, 7, 10, 15, 45, 100])
     and sp.simplify(sp.sqrt(x * 45 / x) - sp.sqrt(45)) == 0 and sp.sqrt(45) == 3 * sp.sqrt(5),
     "combinada: x·(45/x) = 45 y √45 = 3√5; f(x) ≥ 6√5 (instancias de x > 0)",
     en=[("respuestas:combinada", r"son positivos y su producto vale $45$"),
         ("respuestas:combinada", r"\Ini{\dfrac{1}{2}\left(x + \dfrac{45}{x}\right)}"),
         ("respuestas:combinada", r"\Sig{= \sqrt{45} = 3\sqrt{5}}"),
         ("respuestas:combinada", r"Multiplicando por $2$")])
V.ok(sp.solve(sp.Eq(x, 45 / x), x) == [-3 * sp.sqrt(5), 3 * sp.sqrt(5)]
     and sp.solve(sp.Eq(x**2, 45), x)[1] == 3 * sp.sqrt(5)
     and fc.subs(x, 3 * sp.sqrt(5)) == 6 * sp.sqrt(5) and sp.simplify(45 / (3 * sp.sqrt(5)) - 3 * sp.sqrt(5)) == 0
     and sp.simplify(fc.subs(x, 3 * sp.sqrt(5)) - 6 * sp.sqrt(5)) == 0 and 3 * sp.sqrt(5) == c_rolle[0],
     "combinada: igualdad ⇔ x = 45/x ⇔ x = 3√5 = c, y f(3√5) = 6√5",
     en=[("respuestas:combinada", "La igualdad se da si y solo si"),
         ("respuestas:combinada", r"f\bigl(3\sqrt{5}\bigr) = 3\sqrt{5}")])
V.ok(18 > 6 * sp.sqrt(5) and abs(float(6 * sp.sqrt(5)) - 13.416) < 1e-3 and fc.subs(x, 3) == fc.subs(x, 15) == 18,
     "combinada: f(3) = f(15) = 18 > 6√5 ≈ 13.4",
     en=("respuestas:combinada", r"Comprobación: $f(3) = f(15) = 18 > 6\sqrt{5}"))
# (3) producto de las raíces
disc = sp.discriminant(x**2 - hh * x + 45, x)
V.ok(sp.expand(x * (x + 45 / x - hh) - (x**2 - hh * x + 45)) == 0,
     "combinada (3): x + 45/x = h ⇔ x² − hx + 45 = 0 (x > 0)",
     en=("respuestas:combinada", r"(3) \M{x + \dfrac{45}{x} = h"))
V.ok(disc == hh**2 - 180 and sp.solve(sp.Eq(hh**2, 180), hh) == [-6 * sp.sqrt(5), 6 * sp.sqrt(5)] and 180 == (6 * sp.sqrt(5))**2
     and sp.solve_univariate_inequality(hh**2 - 180 > 0, hh, relational=False)
     == sp.Union(sp.Interval.open(-sp.oo, -6 * sp.sqrt(5)), sp.Interval.open(6 * sp.sqrt(5), sp.oo)),
     "combinada (3): discriminante h² − 180 > 0 ⇔ h > 6√5 (con h > 0); suma h > 0 y producto 45 > 0 dan dos raíces positivas",
     en=("respuestas:combinada", "Discriminante"))
def _raices_h(hv):
    return sorted(sp.solve(x**2 - hv * x + 45, x))


V.ok(all(len(_raices_h(hv)) == 2 and _raices_h(hv)[0] > 0
         and sp.simplify(_raices_h(hv)[0] * _raices_h(hv)[1] - 45) == 0
         and all(sp.simplify(fc.subs(x, s_) - hv) == 0 for s_ in _raices_h(hv))
         and sp.simplify(sp.sqrt(_raices_h(hv)[0] * _raices_h(hv)[1]) - 3 * sp.sqrt(5)) == 0
         and _raices_h(hv)[0] < 3 * sp.sqrt(5) < _raices_h(hv)[1]
         for hv in [14, 15, 18, 20, 50, 100])
     and all(sp.im(s_) != 0 for s_ in sp.solve(x**2 - 13 * x + 45, x)) and 13 < 6 * sp.sqrt(5) < 14,
     "combinada (3): con h = 14, 15, 18, 20, 50, 100 (> 6√5 ≈ 13.4) las raíces cumplen ab = 45, f(a) = f(b) = h y a < 3√5 < b; con h = 13 < 6√5 el discriminante es −11 < 0 y no hay raíces reales",
     en=("respuestas:combinada", r"$180 = \bigl(6\sqrt{5}\bigr)^2$"))
V.ok(sp.simplify(sp.Poly(x**2 - hh * x + 45, x).all_coeffs()[2] - 45) == 0,
     "combinada (3): producto de raíces = término independiente = 45",
     en=("respuestas:combinada", r"\M{ab = 45}"))
V.ok(sp.solve(sp.Eq(c**2, 45), c)[1] == 3 * sp.sqrt(5) and sp.sqrt(45) == 3 * sp.sqrt(5) and fcp.subs(x, c) == 1 - 45 / c**2,
     "combinada (3): f'(c) = 0 ⇔ c² = 45 = ab, luego c = √(ab) = 3√5 para todo h",
     en=("respuestas:combinada", r"El teorema da $c \in (a, b)$ con $f'(c) = 0$"))
V.ok(sp.simplify(sp.Rational(1, 2) * 45) != sp.sqrt(45) and 2 * 45 == 90 and fc.subs(x, 3 * sp.sqrt(5)) < 90
     and sp.sqrt(45) < 45,
     "combinada, «Si se obtuvo f(x) ≥ 90»: ½f ≥ √45 (no 45) y f(3√5) = 6√5 ≈ 13.4 < 90")

# ---- Inversa: c = 3/2 punto del TVM para x³ + kx² en [0, 2] ------------------------------------------
f_inv = x**3 + kk * x**2
m_inv = sp.simplify((f_inv.subs(x, 2) - f_inv.subs(x, 0)) / (2 - 0))
fp_inv = sp.diff(f_inv, x)
V.ok(f_inv.subs(x, 0) == 0 and sp.expand(f_inv.subs(x, 2) - (8 + 4 * kk)) == 0,
     "inversa: f(0) = 0 y f(2) = 8 + 4k", en=("respuestas:inversa", r"\M{f(0) = 0}"))
V.ok(sp.expand(m_inv - (4 + 2 * kk)) == 0 and sp.expand((8 + 4 * kk) / 2 - (4 + 2 * kk)) == 0,
     "inversa: m = (8 + 4k)/2 = 4 + 2k", en=("respuestas:inversa", r"\dfrac{f(2) - f(0)}{2 - 0}"))
V.ok(fp_inv == 3 * x**2 + 2 * kk * x and sp.expand(fp_inv.subs(x, R(3, 2)) - (R(27, 4) + 3 * kk)) == 0 and 3 * R(3, 2)**2 == R(27, 4)
     and 2 * R(3, 2) == 3,
     "inversa: f'(x) = 3x² + 2kx y f'(3/2) = 27/4 + 3k", en=("respuestas:inversa", r"f'(x) = 3x^2 + 2kx"))
k_inv = sp.solve(sp.Eq(fp_inv.subs(x, R(3, 2)), m_inv), kk)
V.ok(k_inv == [R(-11, 4)] and 4 - R(27, 4) == R(-11, 4)
     and sp.Poly(R(27, 4) + 3 * kk - (4 + 2 * kk), kk).degree() == 1 and sp.Poly(R(27, 4) + 3 * kk - (4 + 2 * kk), kk).LC() == 1,
     "inversa: 27/4 + 3k = 4 + 2k es de primer grado en k con coeficiente 1 ≠ 0 y da k = −11/4 (única)",
     en=("respuestas:inversa", r"\dfrac{27}{4} + 3k = 4 + 2k"))
V.ok(m_inv.subs(kk, R(-11, 4)) == R(-3, 2) and fp_inv.subs({kk: R(-11, 4), x: R(3, 2)}) == R(-3, 2)
     and R(27, 4) - R(33, 4) == R(-3, 2) and 3 * R(-11, 4) == R(-33, 4) and 4 - R(11, 2) == R(-3, 2),
     "inversa: con k = −11/4, m = −3/2 = f'(3/2)", en=("respuestas:inversa", "Comprobación: con $k = -\\dfrac{11}{4}$"))
g_inv = f_inv.subs(kk, R(-11, 4))
V.ok(sp.expand(sp.diff(g_inv, x) - m_inv.subs(kk, R(-11, 4)) - (3 * x**2 - R(11, 2) * x + R(3, 2))) == 0
     and sp.expand(2 * (3 * x**2 - R(11, 2) * x + R(3, 2)) - (6 * x**2 - 11 * x + 3)) == 0,
     "inversa (2): f'(c) = −3/2 ⇔ 3c² − (11/2)c + 3/2 = 0 ⇔ 6c² − 11c + 3 = 0",
     en=("respuestas:inversa", r"3c^2 - \dfrac{11}{2}c = -\dfrac{3}{2}"))
V.ok(sp.expand((2 * x - 3) * (3 * x - 1) - (6 * x**2 - 11 * x + 3)) == 0 and sorted(sp.solve(6 * x**2 - 11 * x + 3, x)) == [R(1, 3), R(3, 2)]
     and R(3, 2) + R(1, 3) == R(11, 6) and R(3, 2) * R(1, 3) == R(1, 2) and R(11, 6) == -(-11) / R(6) and R(3, 6) == R(1, 2),
     "inversa (2): 6c² − 11c + 3 = (2c − 3)(3c − 1), c = 3/2 o 1/3 (suma 11/6, producto 1/2)",
     en=("respuestas:inversa", r"6c^2 - 11c + 3 = (2c - 3)(3c - 1)"))
puntos_tvm = sorted(sp.solve(sp.Eq(sp.diff(g_inv, x), m_inv.subs(kk, R(-11, 4))), x))
V.ok(puntos_tvm == [R(1, 3), R(3, 2)] and all(0 < p_ < 2 for p_ in puntos_tvm) and 0 < R(1, 3) < R(3, 2) < 2,
     "inversa (2): los dos puntos del teorema están en (0, 2)",
     en=("respuestas:inversa", r"Los dos valores están en $(0, 2)$"))
# Unicidad en general: k·(2c₀ − 2) = 4 − 3c₀²; sin solución si c₀ = 1
cond_gen = sp.expand(fp_inv.subs(x, c0) - m_inv)
V.ok(sp.expand(cond_gen - (3 * c0**2 + 2 * kk * c0 - 4 - 2 * kk)) == 0
     and sp.expand(cond_gen + (4 - 3 * c0**2) - kk * (2 * c0 - 2)) == 0
     and sp.expand(cond_gen.subs(c0, 1) - (-1)) == 0 and sp.solve(sp.Eq(cond_gen.subs(c0, 1), 0), kk) == [],
     "inversa: la condición es k(2c₀ − 2) = 4 − 3c₀²: una solución si c₀ ≠ 1 y ninguna si c₀ = 1 (queda 0 = 1)")
V.excepcion("respuestas:inversa", "$0 = 1$", "con c₀ = 1 la condición se reduce a 0 = 1: contradicción que explica por qué no hay k")
V.ok(len(sp.solve(sp.Eq(cond_gen, 0), kk)) == 1
     and sp.simplify(sp.solve(sp.Eq(cond_gen, 0), kk)[0] - (4 - 3 * c0**2) / (2 * c0 - 2)) == 0
     and sp.simplify(((4 - 3 * c0**2) / (2 * c0 - 2)).subs(c0, R(3, 2)) - R(-11, 4)) == 0 and 3 - 2 == 1,
     "inversa: la fórmula k = (4 − 3c₀²)/(2c₀ − 2) da −11/4 en c₀ = 3/2 y coeficiente 3 − 2 = 1")
V.ok(all(sp.simplify(k_ - (4 - 3 * c1**2) / (2 * c1 - 2)) == 0
         for c1 in [R(1, 2), R(3, 2), R(7, 4)] for k_ in sp.solve(sp.Eq(sp.diff(x**3 + kk * x**2, x).subs(x, c1),
                                                                      m_inv), kk)),
     "inversa: la fórmula k(c₀) = (4 − 3c₀²)/(2c₀ − 2) reproduce el despeje en tres puntos de (0, 2) distintos de 1")
V.ok(fp_inv.subs({kk: R(-5, 4), x: R(3, 2)}) == 3 and m_inv.subs(kk, R(-5, 4)) == R(3, 2) and 3 != R(3, 2)
     and sp.solve(sp.Eq(R(27, 4) + 3 * kk, 8 + 4 * kk), kk) == [R(-5, 4)] and (8 - 5) / R(2) == R(3, 2) and R(27, 4) - R(15, 4) == 3,
     "inversa, «Si se obtuvo k = −5/4»: sin dividir entre b − a = 2, k = −5/4, con m = 3/2 ≠ f'(3/2) = 3")

# ---- Intención: la parte de primer grado nunca interviene; la simetría da c = r/√3 ------------------
fi = x**3 - 1234 * x + 5678
gi = x**3 + 3 * x**2 - 1234 * x + 5678
li = -1234 * x + 5678
aa, bb = V.simbolos("aa bb")
V.ok(sp.expand(fi - x**3 - li) == 0 and sp.degree(li, x) == 1,
     "intención (1): f = x³ + ℓ con ℓ(x) = −1234x + 5678 de primer grado",
     en=("respuestas:intencion", r"\M{f(x) = x^3 + \ell(x)}"))
V.ok(sp.cancel((li.subs(x, bb) - li.subs(x, aa)) / (bb - aa)) == -1234 and sp.diff(li, x) == -1234
     and sp.expand(li.subs(x, bb) - li.subs(x, aa) - (-1234) * (bb - aa)) == 0,
     "intención (1): en cualquier [a, b], (ℓ(b) − ℓ(a))/(b − a) = −1234(b − a)/(b − a) = −1234 = ℓ'",
     en=("respuestas:intencion", r"\dfrac{\ell(b) - \ell(a)}{b - a} = \dfrac{-1234\,(b - a)}{b - a} = -1234"))
m_gen = sp.cancel((fi.subs(x, bb) - fi.subs(x, aa)) / (bb - aa))
V.ok(sp.expand(m_gen - (aa**2 + aa * bb + bb**2 - 1234)) == 0 and sp.cancel((bb**3 - aa**3) / (bb - aa)) == sp.expand(aa**2 + aa * bb + bb**2)
     and sp.diff(fi, x) == 3 * x**2 - 1234,
     "intención (1): m = (b³ − a³)/(b − a) − 1234 = a² + ab + b² − 1234 y f'(c) = 3c² − 1234, sin 5678",
     en=("respuestas:intencion", r"m = \dfrac{b^3 - a^3}{b - a} - 1234 = a^2 + ab + b^2 - 1234"))
V.ok(sp.expand((3 * c**2 - 1234) - m_gen - (3 * c**2 - (aa**2 + aa * bb + bb**2))) == 0
     and not ({sp.Integer(1234), sp.Integer(5678)} & set(sp.expand(3 * c**2 - (aa**2 + aa * bb + bb**2)).atoms(sp.Integer))),
     "intención (1): f'(c) = m ⇔ 3c² = a² + ab + b², ecuación sin 1234 ni 5678 en cualquier intervalo",
     en=("respuestas:intencion", r"$-1234$ se cancela: ni $1234$ ni $5678$ intervienen"))
mi = (fi.subs(x, 9) - fi.subs(x, -9)) / 18
V.ok((-9)**2 + (-9) * 9 + 9**2 == 81 and 81 - 81 + 81 == 81 and mi == 81 - 1234,
     "intención (1): en [−9, 9], a² + ab + b² = 81 − 81 + 81 = 81 y 3c² = 81",
     en=("respuestas:intencion", r"a^2 + ab + b^2 = 81 - 81 + 81 = 81"))
ci = sorted(sp.solve(sp.Eq(sp.diff(fi, x).subs(x, c), mi), c))
V.ok(sp.solve(sp.Eq(c**2, 27), c) == [-3 * sp.sqrt(3), 3 * sp.sqrt(3)] and ci == [-3 * sp.sqrt(3), 3 * sp.sqrt(3)]
     and -9 < 3 * sp.sqrt(3) < 9 and abs(float(3 * sp.sqrt(3)) - 5.196) < 1e-3,
     "intención (1): c² = 27, c = 3√3 ≈ 5.20 ∈ (−9, 9)",
     en=("respuestas:intencion", r"$c^2 = 27$, y con $c > 0$"))
V.ok(sp.expand(rr**2 - rr**2 + rr**2 - ((-rr)**2 + (-rr) * rr + rr**2)) == 0
     and sp.solve(sp.Eq(3 * c**2, rr**2), c) == [-rr / sp.sqrt(3), rr / sp.sqrt(3)] and sp.simplify(9 / sp.sqrt(3) - 3 * sp.sqrt(3)) == 0,
     "intención (1): en [−r, r], a² + ab + b² = r², 3c² = r² y c = r/√3; 9/√3 = 3√3",
     en=("respuestas:intencion", r"En general, en $[-r, r]$"))
V.ok(fi.subs(x, 9) == -4699 and fi.subs(x, -9) == 16055 and R(-4699 - 16055, 18) == -1153 == 81 - 1234
     and sp.diff(fi, x).subs(x, 3 * sp.sqrt(3)) == 3 * 27 - 1234 == -1153,
     "intención (1): comprobación directa f(9) = −4699, f(−9) = 16055, (−4699 − 16055)/18 = −1153 = 81 − 1234 = f'(3√3)",
     en=("respuestas:intencion", r"$f(9) = -4699$, $f(-9) = 16055$"))
V.ok(sp.diff(fi, x).subs(x, 3) == 27 - 1234 == -1207 and -1207 != mi and 9 / 3 == 3
     and sp.solve(sp.Eq(3 * c**2, 81), c)[1] == 3 * sp.sqrt(3) and 3 * sp.sqrt(3) != 3,
     "intención, «Si se obtuvo c = 3»: f'(3) = 27 − 1234 = −1207 ≠ −1153; de 3c² = 81 sale c² = 27")
# (2) g: término par 3x²
V.ok(sp.expand(gi - x**3 - 3 * x**2 - li) == 0 and sp.expand((3 * (-x)**2) - 3 * x**2) == 0,
     "intención (2): g = x³ + 3x² + ℓ con el mismo ℓ, y 3x² es par",
     en=("respuestas:intencion", r"\M{g(x) = x^3 + 3x^2 + \ell(x)}"))
mg = (gi.subs(x, 9) - gi.subs(x, -9)) / 18
V.ok(9**3 - (-9)**3 == 1458 == 18 * 81 and 3 * (9**2 - (-9)**2) == 0 and 81 + 0 - 1234 == -1153 and mg == -1153
     and mg == R(9**3 - (-9)**3 + 3 * (9**2 - (-9)**2), 18) - 1234,
     "intención (2): (g(9) − g(−9))/18 = (9³ − (−9)³ + 3(9² − (−9)²))/18 − 1234 = 81 + 0 − 1234 = −1153, con 9³ − (−9)³ = 1458 = 18·81",
     en=[("respuestas:intencion", r"\Ini{\dfrac{g(9) - g(-9)}{18}}"),
         ("respuestas:intencion", r"\Sig{= 81 + 0 - 1234 = -1153}")])
cg2 = sorted(sp.solve(sp.Eq(sp.diff(gi, x).subs(x, c), mg), c), key=float)
V.ok(sp.diff(gi, x) == 3 * x**2 + 6 * x - 1234
     and sp.expand(3 * c**2 + 6 * c - 1234 + 1153 - 3 * (c**2 + 2 * c - 27)) == 0
     and sp.solve(sp.Eq(3 * c**2 + 6 * c - 1234, -1153), c) == sp.solve(sp.Eq(c**2 + 2 * c - 27, 0), c),
     "intención (2): g'(x) = 3x² + 6x − 1234 y g'(c) = −1153 ⇔ c² + 2c − 27 = 0",
     en=("respuestas:intencion", r"g'(x) = 3x^2 + 6x - 1234"))
V.ok(cg2 == sorted([-1 + 2 * sp.sqrt(7), -1 - 2 * sp.sqrt(7)], key=float) and sp.expand((c + 1)**2 - 28 - (c**2 + 2 * c - 27)) == 0
     and all(-9 < s_ < 9 for s_ in cg2) and abs(float(-1 + 2 * sp.sqrt(7)) - 4.2915) < 1e-3 and abs(float(-1 - 2 * sp.sqrt(7)) + 6.2915) < 1e-3,
     "intención (2): (c + 1)² = 28, c = −1 ± 2√7 ≈ 4.29 y −6.29, ambos en (−9, 9)",
     en=("respuestas:intencion", r"\M{(c + 1)^2 = 28}"))
V.ok(sp.simplify(cg2[0] + cg2[1]) == -2 and cg2[0] != -cg2[1] and all(sp.simplify(s_**2 - 27) != 0 for s_ in cg2),
     "intención (2): la suma de los dos puntos es −2 ≠ 0: ya no son opuestos ni valen ±3√3",
     en=("respuestas:intencion", "La suma de los dos valores es"))
# (3) intervalo asimétrico: ℓ se sigue cancelando; cambia a² + ab + b²
mi3 = (fi.subs(x, 12) - fi.subs(x, -9)) / (12 - (-9))
V.ok(sp.expand(m_gen.subs({aa: -9, bb: 12}) - mi3) == 0 and mi3 == (-9)**2 + (-9) * 12 + 12**2 - 1234,
     "intención (3): en [−9, 12] vale la misma ecuación 3c² = a² + ab + b² (ℓ se cancela también aquí)",
     en=("respuestas:intencion", r"(3) En $[-9, 12]$ la parte de primer grado se sigue cancelando"))
V.ok((-9)**2 + (-9) * 12 + 12**2 == 117 == 81 - 108 + 144,
     "intención (3): a² + ab + b² = 81 − 108 + 144 = 117 y 3c² = 117",
     en=("respuestas:intencion", r"a^2 + ab + b^2 = 81 - 108 + 144 = 117"))
ci3 = sorted(sp.solve(sp.Eq(sp.diff(fi, x).subs(x, c), mi3), c))
V.ok(sp.solve(sp.Eq(3 * c**2, 117), c) == [-sp.sqrt(39), sp.sqrt(39)] and ci3 == [-sp.sqrt(39), sp.sqrt(39)]
     and -9 < sp.sqrt(39) < 12 and abs(float(sp.sqrt(39)) - 6.245) < 1e-3,
     "intención (3): c² = 39, c = √39 ≈ 6.24 ∈ (−9, 12)",
     en=("respuestas:intencion", r"$c^2 = 39$, y con $c > 0$"))
V.ok(fi.subs(x, 12) == -7402 and 12**3 == 1728 and 1234 * 12 == 14808 and 1728 - 14808 + 5678 == -7402 and fi.subs(x, -9) == 16055
     and mi3 == -1117 and R(-7402 - 16055, 21) == -1117 and -7402 - 16055 == -23457 and 12 - (-9) == 21
     and 117 - 1234 == -1117 and sp.diff(fi, x).subs(x, sp.sqrt(39)) == 3 * 39 - 1234 == -1117,
     "intención (3): comprobación directa f(12) = −7402, f(−9) = 16055, −23457/21 = −1117 = 117 − 1234 = f'(√39)",
     en=("respuestas:intencion", "$f(12) = 1728 - 14808 + 5678 = -7402$"))
V.ok(sp.simplify(9 / sp.sqrt(3) - sp.sqrt(27)) == 0 and sp.simplify(12 / sp.sqrt(3) - sp.sqrt(48)) == 0
     and sp.sqrt(39) not in (sp.sqrt(27), sp.sqrt(48)) and 117 not in (9**2, 12**2),
     "intención (3): √39 no es 9/√3 = √27 ni 12/√3 = √48; 117 no es el cuadrado de un extremo",
     en=("respuestas:intencion", r"Sin simetría, $a^2 + ab + b^2$ no se reduce"))
# Párrafo final: p y q no influyen en ningún intervalo (x³ + px + q); la forma r/√3 exige simetría
pp_, qq_ = V.simbolos("pp qq")
fpq = x**3 + pp_ * x + qq_
V.ok(sp.expand(sp.cancel((fpq.subs(x, bb) - fpq.subs(x, aa)) / (bb - aa)) - sp.diff(fpq, x).subs(x, c)
               - (aa**2 + aa * bb + bb**2 - 3 * c**2)) == 0
     and all(sp.sqrt(sp.Rational(a_**2 + a_ * b_ + b_**2, 3)) in sp.solve(sp.Eq(sp.diff(fi, x).subs(x, c),
                                                                              (fi.subs(x, b_) - fi.subs(x, a_)) / (b_ - a_)), c)
             for a_, b_ in [(-9, 9), (-9, 12), (-1, 3), (2, 5)]),
     "intención, párrafo final: en x³ + px + q, m − f'(c) = a² + ab + b² − 3c² sin p ni q, en cualquier [a, b]; "
     "para f, c = √((a² + ab + b²)/3) en cuatro intervalos, simétricos o no")
# La forma c = r/√3 se cumple para αx³ + βx + γ en [−r, r] (cualquier α ≠ 0, β, γ) y los contraejemplos no la tienen
pg = al_ * x**3 + be_ * x + ga_
mg_gen = sp.simplify((pg.subs(x, rr) - pg.subs(x, -rr)) / (2 * rr))
V.ok(sp.expand(mg_gen - (al_ * rr**2 + be_)) == 0
     and sp.expand(sp.diff(pg, x).subs(x, c) - mg_gen - al_ * (3 * c**2 - rr**2)) == 0
     and sp.solve(sp.Eq(3 * c**2, rr**2), c) == [-rr / sp.sqrt(3), rr / sp.sqrt(3)],
     "intención: para αx³ + βx + γ en [−r, r], m = αr² + β y f'(c) = m ⇔ α(3c² − r²) = 0 ⇔ c = ±r/√3, sin β ni γ (caso general de la propiedad)")
V.ok(all(sorted(sp.solve(sp.Eq(sp.diff(a_ * x**3 + b_ * x + g_, x).subs(x, c),
                              R(a_ * r_**3 + b_ * r_ - (a_ * (-r_)**3 + b_ * (-r_)), 2 * r_)), c)) == sorted([-r_ / sp.sqrt(3), r_ / sp.sqrt(3)], key=float)
         for a_, b_, g_, r_ in [(1, -1234, 5678, 9), (1, -2, 1, 2), (7, 3, -99, 4), (2, 0, 1, 5), (-3, 8, 0, 6)]),
     "intención: la propiedad se cumple en cinco cúbicas impares + constante de [−r, r] distintas, con c = ±r/√3")
V.ok(all(sorted(sp.solve(sp.Eq(sp.diff(g_, x).subs(x, c), (g_.subs(x, r_) - g_.subs(x, -r_)) / (2 * r_)), c))
         != sorted([-r_ / sp.sqrt(3), r_ / sp.sqrt(3)], key=float) for g_, r_ in
         [(gi, 9), (x**3 + x**2 + 1, 4), (x**3 - 5 * x**2 + 2 * x, 2)])
     and sp.simplify(ci3[1] - 9 / sp.sqrt(3)) != 0 and sp.simplify(ci3[1] - 12 / sp.sqrt(3)) != 0,
     "intención: contraejemplos (término par en [−r, r] o intervalo asimétrico) no dan c = ±r/√3")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm_clave(tk) for tk in r_["clave"].split("|")) for i, r_ in probs.items()}
_nuevas = {
    "combinada": {"3", "15", r"3\sqrt{5}", r"6\sqrt{5}"},
    "combinada (1)": {"3", "15", r"3\sqrt{5}"},
    "inversa": {r"-\frac{11}{4}", r"\frac{3}{2}", r"\frac{1}{3}"},
    "inversa (1)": {r"-\frac{11}{4}"},
    "intención (1)": {r"3\sqrt{3}"},
    "intención (2)": {r"-1+2\sqrt{7}", r"-1-2\sqrt{7}"},
    "intención (3)": {r"\sqrt{39}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")
_unicas = [r"3", r"15", r"3\sqrt{5}", r"6\sqrt{5}", r"-\frac{11}{4}", r"\frac{3}{2}", r"\frac{1}{3}",
           r"3\sqrt{3}", r"-1+2\sqrt{7}", r"-1-2\sqrt{7}", r"\sqrt{39}"]
_una_casilla = {i: cl[0] for i, cl in _claves.items() if len(cl) == 1}
_coinc = {t_: [i for i, k_ in _una_casilla.items() if k_ == _norm_clave(t_)] for t_ in _unicas}
_con_coinc = {t_: v_ for t_, v_ in _coinc.items() if v_}
V.ok(_con_coinc == {r"\frac{1}{3}": ["B2018-1-6"]} and _claves["B2018-1-6"] == (r"\frac{1}{3}",)
     and probs["B2018-1-6"]["subtema_cod"] == "GEO.G3D"
     and not any(set(cl) == {r"\frac{3}{2}", r"\frac{1}{3}"} for cl in _claves.values()),
     "prácticas: de los valores sueltos de las respuestas nuevas (3, 15, 3√5, 6√5, −11/4, 3/2, 1/3, 3√3, −1 ± 2√7, √39), "
     "solo 1/3, uno de los dos puntos de la inversa (2), es la clave de un oficial de una sola casilla: B2018-1-6, volumen de una "
     "pirámide (GEO.G3D), sin relación con el teorema del valor medio; la respuesta completa {3/2, 1/3} no es la clave de ningún oficial")

V.fin()
