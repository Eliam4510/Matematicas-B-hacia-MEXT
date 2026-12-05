"""Verificación de MEXT 2007 · Sección 2 (B2007-2).

Comprueba la semejanza en la sección axial (h > 2), la equivalencia de las dos formas de r(h),
la minimización global de V(h) en (2, ∞), el método directo por MA–MG, la generalización a radio R,
las coordenadas exactas de figuras/solucion.tex, la Trampa, las tres prácticas y la combinada (d).

Uso:  python contenido/oficiales/B2007-2/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
h = sp.Symbol("h", real=True)
u = sp.Symbol("u", positive=True)
R = sp.Symbol("R", positive=True)
a = sp.Symbol("a", positive=True)
r_s, b_s = V.simbolos("r b")
x_ = sp.Symbol("x", real=True)

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# (1) Sección axial y semejanza
V.exento("solucion", "Cortamos por un plano axial", "definición de la sección axial ABC y la circunferencia de radio 1")
V.ok(sp.factor(h**2 - 2 * h) == h * (h - 2) and all((z**2 - 2 * z) > 0 for z in (sp.Rational(5, 2), 3, 4, 10)),
     "(1): dominio geométrico h > 2 implica h² − 2h = h(h − 2) > 0",
     en=("solucion", "La esfera de diámetro $2$ cabe dentro del cono"))
# AO = AM − OM = h − 1 con A(0, h), O(0, 1), M(0, 0): distancias reales sobre el eje de simetría (h = u + 2, u > 0)
A_pt, O_pt, M_pt = sp.Point(0, h), sp.Point(0, 1), sp.Point(0, 0)
V.ok(sp.simplify(O_pt.distance(M_pt)) == 1
     and sp.simplify(A_pt.distance(O_pt).subs(h, u + 2) - (h - 1).subs(h, u + 2)) == 0
     and sp.simplify(A_pt.distance(M_pt).subs(h, u + 2) - A_pt.distance(O_pt).subs(h, u + 2) - O_pt.distance(M_pt)) == 0,
     "(1): O(0, 1) y A(0, h) están en el eje: OM = 1 y AO = AM − OM = h − 1 (h > 2)",
     en=("solucion", "Por simetría, O está en el eje"))
AT = sp.sqrt((h - 1)**2 - 1)
V.ok(sp.simplify(AT - sp.sqrt(h**2 - 2 * h)) == 0,
     "(1): Pitágoras en △ATO da AT = √((h − 1)² − 1²) = √(h² − 2h)",
     en=("solucion", "\\mathrm{AT} = \\sqrt{\\mathrm{AO}^2 - \\mathrm{OT}^2}"))
r_oficial = h / sp.sqrt(h**2 - 2 * h)
r_alt = sp.sqrt(h / (h - 2))
# OT = 1: la distancia de O(0, 1) a la recta AC (A(0, h), C(r, 0)) es r(h − 1)/√(r² + h²) y vale 1 para r = h/√(h² − 2h)
dist_OAC = r_oficial * (h - 1) / sp.sqrt(r_oficial**2 + h**2)
V.ok(sp.simplify(dist_OAC**2 - 1) == 0 and sp.simplify(dist_OAC.subs(h, 4) - 1) == 0,
     "(1): la distancia de O a la recta AC es 1 para r = h/√(h² − 2h): la circunferencia es tangente a AC (OT = 1)",
     en=("solucion", "Si T es el punto de tangencia en"))
sol_r = sp.solve(sp.Eq(r_s / h, 1 / sp.sqrt(h**2 - 2 * h)), r_s)
V.ok(len(sol_r) == 1 and sp.simplify(sol_r[0] - r_oficial) == 0,
     "(1): semejanza △ATO ~ △AMC da r/h = 1/√(h² − 2h) ⇒ r = h/√(h² − 2h)",
     en=[("solucion", "Los triángulos rectángulos $\\triangle\\mathrm{ATO}$"),
         ("solucion", "Despejando $r$ ($h > 2$)")])
V.ok(sp.simplify((r_oficial**2 - r_alt**2).subs(h, u + 2)) == 0
     and all(r_oficial.subs(h, z) > 0 and r_alt.subs(h, z) > 0 for z in (sp.Rational(5, 2), 3, 4)),
     "(1): para h > 2 (h = u + 2, u > 0), h/√(h² − 2h) = √(h/(h − 2))",
     en=("solucion", "Despejando $r$ ($h > 2$)"))

# (2) Volumen mínimo en (2, ∞)
V_h = sp.pi * h**2 / (3 * (h - 2))
V.ok(sp.simplify(sp.pi * r_oficial**2 * h / 3 - V_h) == 0,
     "(2): V(h) = (π/3)·r²·h = (π/3)·h²/(h − 2)",
     en=("solucion", "Sustituyendo $r^2 = \\frac{h}{h - 2}$"))
dV = sp.factor(sp.diff(V_h, h))
V.igual(dV, sp.pi * h * (h - 4) / (3 * (h - 2)**2),
        "(2): V′(h) = (π/3)·h(h − 4)/(h − 2)²",
        en=("solucion", "\\Ini{V'(h)}{= \\dfrac{\\pi}{3} \\cdot \\dfrac{2h(h - 2) - h^2}{(h - 2)^2}"))
crits = [c for c in sp.solve(dV, h) if c > 2]
V.ok(crits == [4] and dV.subs(h, 3) < 0 and dV.subs(h, 5) > 0,
     "(2): en (2, ∞) el único crítico es h = 4; V′ < 0 en (2, 4) y V′ > 0 en (4, ∞)",
     en=[("solucion", "En $(2, \\infty)$ se tiene"),
         ("solucion", "$V'(h) < 0$ en $(2, 4)$")])
V_min = V_h.subs(h, 4)
V.confirmar("solucion", "h_0", crits[0])
V.confirmar("solucion", "V_min", V_min)
V.ok(V_min == 8 * sp.pi / 3 and sp.simplify(r_alt.subs(h, 4) - sp.sqrt(2)) == 0,
     "(2): V_min = V(4) = 8π/3 y r(4) = √2",
     en=("solucion", "V_{\\min} = V(4) ="))

# Hipótesis de la 2.ª regla de «Lo que te llevas» (crítico único en un intervalo I): cada una hace falta
#  (a) «V′ solo se anula en c»: f(x) = x³ − 3x cambia de − a + en x = 1, pero tiene otro crítico (x = −1) y f(1) = −2 no es mínimo global en (−3, 3):
#      f(−2.5) = −8.125 < −2 con −2.5 dentro del intervalo abierto (f(−3) = −18 es solo un ínfimo, no un valor de f en I)
f_c = x_**3 - 3 * x_
df_c = sp.diff(f_c, x_)
V.ok(sp.solve(df_c, x_) == [-1, 1] and df_c.subs(x_, 0) < 0 and df_c.subs(x_, 2) > 0
     and f_c.subs(x_, 1) == -2 and -3 < sp.Rational(-5, 2) < 3 and f_c.subs(x_, sp.Rational(-5, 2)) == sp.Rational(-65, 8) < f_c.subs(x_, 1),
     "regla 2, contraejemplo sin «V′(h) ≠ 0 para h ≠ c»: x³ − 3x cambia de − a + en 1 y f(1) = −2 no es el mínimo global en (−3, 3), pues f(−2.5) = −8.125 < −2")
#  (b) «derivable en todo I»: g(x) = (x − 1)² salvo g(0) = −5 tiene g′ ≠ 0 para x ≠ 1 donde existe, cambia de − a + en 1, y g(1) = 0 no es mínimo global en (−1, 2)
g_pieza = lambda z: -5 if z == 0 else (z - 1)**2
V.ok(sp.solve(sp.diff((x_ - 1)**2, x_), x_) == [1] and g_pieza(1) == 0 and g_pieza(0) == -5 < g_pieza(1),
     "regla 2, contraejemplo sin «derivable en todo I»: (x − 1)² con valor −5 en x = 0 (no derivable allí) cambia de − a + en 1 y g(1) = 0 no es el mínimo global en (−1, 2)")

# Clave oficial (dominio h = u + 2 con u > 0 para comparar formas equivalentes con radicales)
V.clave([r_oficial, V_min], dominio={h: u + 2})

# Enunciado fiel (CSV conserva etiquetas (1)-(2) que van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 2 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 2,
     "enunciado y traducción: 2 casillas ① y ② en el orden de la clave")

# Figura de la solución (figuras/solucion.tex): h = 3, r = √3, O = (0, 1), T = (√3/2, 3/2)
h_fig = sp.Integer(3)
r_fig = sp.simplify(r_oficial.subs(h, h_fig))
O_fig = (sp.Integer(0), sp.Integer(1))
A_fig = (sp.Integer(0), h_fig)
C_fig = (r_fig, sp.Integer(0))
T_fig = (sp.sqrt(3) / 2, sp.Rational(3, 2))
AC_vec = (C_fig[0] - A_fig[0], C_fig[1] - A_fig[1])
OT_vec = (T_fig[0] - O_fig[0], T_fig[1] - O_fig[1])
V.ok(r_fig == sp.sqrt(3)
     and sp.simplify(OT_vec[0]**2 + OT_vec[1]**2 - 1) == 0
     and sp.simplify(OT_vec[0] * AC_vec[0] + OT_vec[1] * AC_vec[1]) == 0
     and sp.simplify(T_fig[1] - (3 - sp.sqrt(3) * T_fig[0])) == 0,
     "figura solucion: con h = 3, r = √3, O(0, 1) y T(√3/2, 3/2) cumplen OT = 1, OT ⊥ AC y T ∈ AC")
s_sq = sp.Rational(19, 100)
p1 = (sp.N(T_fig[0] - s_sq / 2, 6), sp.N(T_fig[1] + s_sq * sp.sqrt(3) / 2, 6))
p2 = (sp.N(T_fig[0] - s_sq * (1 + sp.sqrt(3)) / 2, 6), sp.N(T_fig[1] + s_sq * (sp.sqrt(3) - 1) / 2, 6))
p3 = (sp.N(T_fig[0] - s_sq * sp.sqrt(3) / 2, 6), sp.N(T_fig[1] - s_sq / 2, 6))
V.ok(abs(float(p1[0]) - 0.77103) < 1e-4 and abs(float(p1[1]) - 1.66454) < 1e-4
     and abs(float(p2[0]) - 0.60648) < 1e-4 and abs(float(p2[1]) - 1.56954) < 1e-4
     and abs(float(p3[0]) - 0.70148) < 1e-4 and abs(float(p3[1]) - 1.40500) < 1e-4,
     "figura solucion: coordenadas exactas de la marca de ángulo recto en T")

# =============================================================================================
# 2. Discusión (Método directo MA–MG y generalización a radio R)
# =============================================================================================
frac_u = sp.expand((u + 2)**2) / u
V.ok(sp.simplify(frac_u - (u + 4 + 4 / u)) == 0,
     "Discusión MA–MG: h²/(h − 2) = (u + 2)²/u = u + 4 + 4/u",
     en=("solucion", "Con $u = h - 2 > 0$"))
V.ok(sp.simplify((u + 4 / u) - 4 - (u - 2)**2 / u) == 0 and sp.solve(sp.Eq(u, 4 / u), u) == [2],
     "Discusión MA–MG: u + 4/u − 4 = (u − 2)²/u ≥ 0 para u > 0; igualdad única u = 2 (h = 4)",
     en=[("solucion", "Como $u > 0$ y $4/u > 0$"),
         ("solucion", "Luego $V = \\dfrac{\\pi}{3}\\left(u + 4 + \\dfrac{4}{u}\\right)")])

# Generalización radio R
r_R = R * (u + 2 * R) / sp.sqrt((u + 2 * R)**2 - 2 * R * (u + 2 * R))
r_R_alt = R * sp.sqrt((u + 2 * R) / u)
V_R = sp.pi * R**2 * (u + 2 * R)**2 / (3 * u)
V.ok(sp.simplify(r_R**2 - r_R_alt**2) == 0
     and r_R.subs({R: 1, u: 2}) > 0 and r_R_alt.subs({R: 1, u: 2}) > 0
     and sp.simplify(V_R - sp.pi * R**2 / 3 * (u + 4 * R + 4 * R**2 / u)) == 0,
     "Discusión generalización: para radio R y h = u + 2R (u > 0), r = Rh/√(h² − 2Rh) = R√(h/(h − 2R)) y V = (πR²/3)(u + 4R + 4R²/u)",
     en=("solucion", "r = \\dfrac{Rh}{\\sqrt{h^2 - 2Rh}}"))
V.ok(sp.simplify((u + 4 * R + 4 * R**2 / u) - 8 * R - (u - 2 * R)**2 / u) == 0
     and sp.solve(sp.Eq(u, 4 * R**2 / u), u) == [2 * R],
     "Discusión generalización: u + 4R + 4R²/u ≥ 8R, igualdad en u = 2R (h = 4R)",
     en=("solucion", "Con $u = h - 2R > 0$"))
V_R_min = sp.simplify(V_R.subs(u, 2 * R))
V_esfera = sp.Rational(4, 3) * sp.pi * R**3
V.ok(V_R_min == 2 * V_esfera and sp.simplify(r_R_alt.subs(u, 2 * R) - sp.sqrt(2) * R) == 0,
     "Discusión generalización: V_min = 8πR³/3 = 2 V_esfera y r = √2 R",
     en=("solucion", "V_{\\min} = \\dfrac{8\\pi R^3}{3}"))

# Remisiones al corpus (Discusión, «Problemas con el mismo esquema»): comparten la idea y sus claves salen de ella
PROBS = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
b_ = sp.Symbol("b", positive=True)
p_ = sp.Symbol("p", positive=True)
t_ = sp.Symbol("t", real=True)
# B2017-2: b − a = 2b + 1/(2b) con a = −b − 1/(2b); (b − a) − 2 = (2b − 1)²/(2b) ≥ 0, S = (b − a)³/6 ≥ 4/3 en b = 1/2
a_17 = -b_ - 1 / (2 * b_)
V.ok(sp.simplify((a_17 + b_) * 2 * b_ + 1) == 0
     and sp.simplify((b_ - a_17) - (2 * b_ + 1 / (2 * b_))) == 0
     and sp.simplify((b_ - a_17) - 2 - (2 * b_ - 1)**2 / (2 * b_)) == 0
     and sp.solve(sp.Eq(2 * b_, 1 / (2 * b_)), b_) == [sp.Rational(1, 2)]
     and ((b_ - a_17)**3 / 6).subs(b_, sp.Rational(1, 2)) == sp.Rational(4, 3)
     and PROBS["B2017-2"]["clave"].replace(" ", "").endswith(r"\dfrac{4}{3}|\dfrac{1}{2}"),
     "cita B2017-2 (3): b − a = 2b + 1/(2b) ≥ 2 por MA–MG, S = (b − a)³/6 ≥ 4/3 con igualdad en b = 1/2 (clave oficial)")
# B2006-3: tan θ = 9p²/(2(9p⁴ + 1)) = 9/(2(9p² + p⁻²)) ≤ 3/4 por MA–MG (9p² + p⁻² ≥ 6), igualdad en p⁴ = 1/9
tan_06 = 9 * p_**2 / (2 * (9 * p_**4 + 1))
V.ok(sp.simplify(tan_06 - 9 / (2 * (9 * p_**2 + p_**-2))) == 0
     and sp.simplify(sp.Rational(3, 4) - tan_06 - 3 * (3 * p_**2 - 1)**2 / (4 * (9 * p_**4 + 1))) == 0
     and sp.simplify(tan_06.subs(p_, 1 / sp.sqrt(3)) - sp.Rational(3, 4)) == 0
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in PROBS["B2006-3"]["clave"]
     and PROBS["B2006-3"]["clave"].strip().endswith(r"\dfrac{3}{4}"),
     "cita B2006-3 (3): tan θ = 9/(2(9p² + p⁻²)) con 9p² + p⁻² ≥ 6 (MA–MG): máximo 3/4 en p = 1/√3 (clave oficial)")
# B2012-2: S(a) = (1/2)(a + 1)² e^(−a) en (−1, ∞) con un único crítico a = 1 (de + a −), máximo 2/e
S_12 = sp.Rational(1, 2) * (x_ + 1)**2 * sp.exp(-x_)
dS_12 = sp.simplify(sp.diff(S_12, x_))
V.ok(sp.simplify(dS_12 + sp.Rational(1, 2) * (x_ + 1) * (x_ - 1) * sp.exp(-x_)) == 0
     and [c for c in sp.solve(dS_12, x_) if c > -1] == [1]
     and dS_12.subs(x_, 0) > 0 and dS_12.subs(x_, 2) < 0
     and sp.simplify(S_12.subs(x_, 1) - 2 / sp.E) == 0
     and "(a > -1)" in PROBS["B2012-2"]["enunciado"].replace(" ", "").replace("(a>-1)", "(a > -1)")
     and PROBS["B2012-2"]["clave"].replace(" ", "").endswith(r"\dfrac{2}{e}"),
     "cita B2012-2: S(a) = (1/2)(a + 1)²e^(−a) en (−1, ∞) tiene un único crítico a = 1, de + a −, y máximo 2/e (clave oficial)")
# B2010-5: tan θ = (t + 3)/(t² + 1), derivada −(t² + 6t − 1)/(t² + 1)²; en (−1, 1) un único crítico t = √10 − 3 (de + a −)
tan_10 = (t_ + 3) / (t_**2 + 1)
d_10 = sp.simplify(sp.diff(tan_10, t_))
V.ok(sp.simplify(sp.tan(sp.pi - sp.atan(2 / (1 - t_)) - sp.atan(1 / (1 + t_))).subs(t_, sp.Rational(1, 3)) - tan_10.subs(t_, sp.Rational(1, 3))) == 0
     and sp.simplify(d_10 + (t_**2 + 6 * t_ - 1) / (t_**2 + 1)**2) == 0
     and [c for c in sp.solve(d_10, t_) if -1 < c < 1] == [sp.sqrt(10) - 3]
     and d_10.subs(t_, 0) > 0 and d_10.subs(t_, sp.Rational(1, 2)) < 0
     and PROBS["B2010-5"]["clave"].replace(" ", "").endswith(r"\sqrt{10}-3"),
     "cita B2010-5: tan θ = (t + 3)/(t² + 1) es un cociente con un único crítico t = √10 − 3 en (−1, 1), de + a − (clave oficial)")

# B2010-5, segunda vía citada en la Discusión: con u = t + 3 (el numerador de tan θ), el inverso cot θ = (t² + 1)/(t + 3) = u − 6 + 10/u
# tiene la forma m·u + k/u más una constante (m = 1, k = 10, constante −6), con √10 admisible (u ∈ (2, 4))
u_pos = sp.Symbol("u", positive=True)
V.ok(sp.simplify(tan_10.subs(t_, u_pos - 3) - 1 / (u_pos - 6 + 10 / u_pos)) == 0
     and sp.simplify(((t_**2 + 1) / (t_ + 3)).subs(t_, u_pos - 3) - (u_pos - 6 + 10 / u_pos)) == 0
     and sp.solve(sp.Eq(u_pos, 10 / u_pos), u_pos) == [sp.sqrt(10)]
     and 2 < sp.sqrt(10) < 4,
     "cita B2010-5, segunda vía: con u = t + 3, el inverso de tan θ es u − 6 + 10/u (forma m·u + k/u más una constante) y se minimiza en u = √10 ∈ (2, 4), es decir, t = √10 − 3")
# B2018-1-1: su «Para profundizar» demuestra la forma a·t + b/t y remite de vuelta a B2007-2
_prof = (Path(__file__).resolve().parents[1] / "B2018-1-1" / "profundizar.tex").read_text(encoding="utf-8")
V.ok(r"a\,t + \frac{b}{t} \ge 2\sqrt{ab}" in _prof and r"\VerProblema{B2007-2}" in _prof
     and r"\VerProfundizar{B2018-1-1}" in (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8"),
     "cita B2018-1-1: su «Para profundizar» demuestra a·t + b/t ≥ 2√(ab) y remite a B2007-2; la Discusión remite de vuelta a él")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.limit(r_oficial, h, 2, dir="+") == sp.oo and (h / (h - 1)).subs(h, 2) == 2,
     "Trampa: cuando h → 2⁺, h/√(h² − 2h) → +∞ mientras que la falsa h/(h − 1) → 2")
r_falsa = h / (h - 1)
dist_falsa = r_falsa * (h - 1) / sp.sqrt(r_falsa**2 + h**2)
V.ok(sp.simplify(dist_falsa.subs(h, 4)**2 - 1) != 0 and sp.simplify(dist_falsa.subs(h, 4) - 1) < 0
     and sp.simplify(r_falsa.subs(h, 4) - r_oficial.subs(h, 4)) != 0,
     "Trampa: con h = 4 la falsa r = 4/3 deja a O a distancia < 1 de AC (la circunferencia cortaría la generatriz) frente a r = √2, tangente")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
claves_subtema = {sp.Rational(7), sp.Integer(1), sp.Integer(-25), sp.Integer(5),
                  8 * sp.pi / 3, sp.sqrt(10) - 3}

# Gemela: esfera de radio 3
V.exento("respuestas", "En la sección axial, la esfera tiene diámetro $6$", "datos geométricos: R = 3, h > 6, AO = h − 3, OT = 3")
V.ok(sp.simplify(sp.sqrt((h - 3)**2 - 9) - sp.sqrt(h**2 - 6 * h)) == 0,
     "gemela: AT = √((h − 3)² − 3²) = √(h² − 6h)",
     en=("respuestas", "\\mathrm{AT} = \\sqrt{(h - 3)^2 - 3^2}"))
r_gem = 3 * h / sp.sqrt(h**2 - 6 * h)
r_gem_alt = 3 * sp.sqrt(h / (h - 6))
V.ok(sp.simplify((r_gem**2 - r_gem_alt**2).subs(h, u + 6)) == 0
     and r_gem.subs(h, 12) == r_gem_alt.subs(h, 12) == 3 * sp.sqrt(2),
     "gemela: r = 3h/√(h² − 6h) = 3√(h/(h − 6)) para h > 6",
     en=("respuestas", "Por semejanza $\\triangle\\mathrm{ATO} \\sim \\triangle\\mathrm{AMC}$"))
V_gem = 3 * sp.pi * h**2 / (h - 6)
dV_gem = sp.factor(sp.diff(V_gem, h))
V.ok(sp.simplify(sp.pi * r_gem**2 * h / 3 - V_gem) == 0
     and sp.simplify(dV_gem - 3 * sp.pi * h * (h - 12) / (h - 6)**2) == 0,
     "gemela: V(h) = 3πh²/(h − 6), V′(h) = 3πh(h − 12)/(h − 6)²",
     en=[("respuestas", "V(h) = \\dfrac{\\pi}{3} r^2 h = \\dfrac{\\pi}{3} \\cdot \\dfrac{9h}{h - 6}"),
         ("respuestas", "V'(h) = 3\\pi \\cdot \\dfrac{2h(h - 6) - h^2}{(h - 6)^2}")])
c_gem = [c for c in sp.solve(dV_gem, h) if c > 6]
V_gem_min = V_gem.subs(h, c_gem[0])
V.confirmar("respuestas", "h_0", c_gem[0])
V.confirmar("respuestas", "V_min", V_gem_min)
V.ok(c_gem == [12] and dV_gem.subs(h, 9) < 0 and dV_gem.subs(h, 15) > 0
     and V_gem_min == 72 * sp.pi and V_gem_min not in claves_subtema
     and 3 * V_gem_min == 216 * sp.pi,
     "gemela: mínimo global en h = 12 con V_min = 72π (distinta de oficiales); sin factor 1/3 da 216π",
     en=[("respuestas", "$V'(h) < 0$ en $(6, 12)$ y $V'(h) > 0$ en $(12, \\infty)$"),
         ("respuestas", "V_{\\min} = V(12) = 3\\pi")])

# Variación: cono inscrito en esfera de radio 3
V.exento("respuestas", "El cono cabe dentro de la esfera de diámetro $6$", "dominio geométrico 0 < h < 6")
r2_var = sp.expand(9 - (h - 3)**2)
V.ok(r2_var == 6 * h - h**2 and sp.expand((h - 3)**2 - (3 - h)**2) == 0,
     "variación: r² = 9 − (h − 3)² = 6h − h² para todo h ∈ (0, 6)",
     en=("respuestas", "r^2 + (h - 3)^2 = 3^2"))
V_var = sp.pi * r2_var * h / 3
dV_var = sp.factor(sp.diff(V_var, h))
c_var = [c for c in sp.solve(dV_var, h) if 0 < c < 6]
V_var_max = V_var.subs(h, c_var[0])
V.confirmar("respuestas", "h_0", c_var[0])
V.confirmar("respuestas", "V_max", V_var_max)
V.ok(sp.simplify(V_var - sp.pi * (6 * h**2 - h**3) / 3) == 0
     and sp.simplify(dV_var - sp.pi * h * (4 - h)) == 0
     and c_var == [4] and dV_var.subs(h, 2) > 0 and dV_var.subs(h, 5) < 0
     and V_var_max == sp.Rational(32, 3) * sp.pi
     and V_var_max not in claves_subtema
     and V_var.subs(h, 3) == 9 * sp.pi < V_var_max,
     "variación: V′(h) = πh(4 − h), máximo global 32π/3 en h = 4 (r = 2√2); en ecuador h = 3 da 9π < 32π/3",
     en=[("respuestas", "V(h) = \\dfrac{\\pi}{3} r^2 h = \\dfrac{\\pi}{3}(6h^2 - h^3)"),
         ("respuestas", "V'(h) = \\dfrac{\\pi}{3}(12h - 3h^2) = \\pi h(4 - h)"),
         ("respuestas", "En $(0, 6)$ se tiene $\\pi h > 0$"),
         ("respuestas", "Máximo global en $h_0 = 4$")])

# Transferencia: recta por P(3, 2) con a > 3, b > 2, área mínima △OAB
b_tr = sp.solve(sp.Eq(3 / a + 2 / b_s, 1), b_s)[0]
V.ok(sp.simplify(b_tr - 2 * a / (a - 3)) == 0 and sp.simplify((b_tr - 2).subs(a, u + 3) - 6 / u) == 0,
     "transferencia: 3/a + 2/b = 1 ⇔ b = 2a/(a − 3) > 2 para a > 3",
     en=[("respuestas", "Forma segmentaria de $\\ell$"),
         ("respuestas", "Despejamos $b$: $b = \\dfrac{2a}{a - 3}$")])
S_tr = sp.simplify(sp.Rational(1, 2) * a * b_tr)
dS_tr = sp.factor(sp.diff(S_tr, a))
c_tr = [c for c in sp.solve(dS_tr, a) if c > 3]
S_tr_min = S_tr.subs(a, c_tr[0])
V.confirmar("respuestas", "a_0", c_tr[0])
V.confirmar("respuestas", "S_min", S_tr_min)
V.ok(S_tr == a**2 / (a - 3)
     and sp.simplify(dS_tr - a * (a - 6) / (a - 3)**2) == 0
     and c_tr == [6] and dS_tr.subs(a, 4) < 0 and dS_tr.subs(a, 8) > 0
     and S_tr_min == 12 and b_tr.subs(a, 6) == 4
     and S_tr_min not in claves_subtema
     and S_tr.subs(a, 5) == sp.Rational(25, 2) > S_tr_min,
     "transferencia: S(a) = a²/(a − 3), mínimo global 12 en a = 6, b = 4; triángulo isósceles a = b = 5 da 25/2 > 12",
     en=[("respuestas", "Área de $\\triangle\\mathrm{OAB}$: $S(a) = \\dfrac{1}{2}ab"),
         ("respuestas", "S'(a) = \\dfrac{2a(a - 3) - a^2}{(a - 3)^2}"),
         ("respuestas", "$S'(a) < 0$ en $(3, 6)$ y $S'(a) > 0$ en $(6, \\infty)$"),
         ("respuestas", "S_{\\min} = S(6) = \\dfrac{36}{3} = 12")])

# =============================================================================================
# 5. Práctica combinada (d): CAL.EXTR + ALG.RAD
#    f(x) = AP + PB con A(0, 6), B(8, 9), P(x, 0): f′(x) = 0 es una igualdad de dos cocientes con raíces;
#    al elevar al cuadrado aparece la raíz extraña x = −16 (los cocientes tienen signos opuestos).
# =============================================================================================
def _num(tok):
    """Casilla de una clave del CSV como número cuando es entero, decimal o \\dfrac{p}{q}; si no, la cadena."""
    tok = tok.replace(" ", "")
    m_ = re.fullmatch(r"(-?)\\dfrac\{(\d+)\}\{(\d+)\}", tok)
    if m_:
        return sp.Rational(int(m_[2]), int(m_[3])) * (-1 if m_[1] else 1)
    return sp.Rational(tok) if re.fullmatch(r"-?\d+(\.\d+)?", tok) else tok


claves_num = {i_: [_num(c_.strip()) for c_ in fila_["clave"].split("|")] for i_, fila_ in PROBS.items() if i_ != "B2007-2"}


def repite_clave(valores):
    """Oficiales (anteriores o posteriores) cuya clave tiene exactamente estas casillas (mismo conjunto)."""
    mios = {sp.nsimplify(v_) for v_ in valores}
    return [i_ for i_, cl_ in claves_num.items() if set(cl_) == mios]


U_c = x_ / sp.sqrt(x_**2 + 36)                         # derivada de AP = √(x² + 36)
W_c = (8 - x_) / sp.sqrt((8 - x_)**2 + 81)             # derivada de −PB, con signo: (8 − x)/√((8 − x)² + 81)
f_c = sp.sqrt(x_**2 + 36) + sp.sqrt((8 - x_)**2 + 81)
df_c = sp.diff(f_c, x_)
P_x = sp.Point(x_, 0)
rejilla = [sp.Rational(n_, 10) for n_ in range(-300, 601)]            # x de −30 a 60, paso 0.1
x0_c = sp.Rational(16, 5)

V.ok(sp.simplify(P_x.distance(sp.Point(0, 6)) - sp.sqrt(x_**2 + 36)) == 0
     and sp.simplify(P_x.distance(sp.Point(8, 9)) - sp.sqrt((8 - x_)**2 + 81)) == 0
     and sp.simplify(f_c - (sp.sqrt((x_ - 0)**2 + (0 - 6)**2) + sp.sqrt((8 - x_)**2 + (9 - 0)**2))) == 0,
     "combinada (1): AP = √(x² + 36) y PB = √((8 − x)² + 81), con A(0, 6), B(8, 9) y P(x, 0); f = AP + PB",
     en=("respuestas:combinada", "distancia entre dos puntos"))
V.ok(all(z_**2 + 36 > 0 and (8 - z_)**2 + 81 > 0 for z_ in rejilla)
     and sp.simplify(df_c - (U_c - W_c)) == 0,
     "combinada (1): ambos radicandos son ≥ 36 y ≥ 81 > 0, y f′(x) = x/√(x² + 36) − (8 − x)/√((8 − x)² + 81)",
     en=("respuestas:combinada", r"f^{\prime}(x) = \dfrac{x}{\sqrt{x^2 + 36}} - \dfrac{8 - x}{\sqrt{(8 - x)^2 + 81}}"))
V.ok(sp.simplify(df_c - (U_c - W_c)) == 0
     and all((df_c.subs(x_, z_) == 0) == (U_c.subs(x_, z_) == W_c.subs(x_, z_)) for z_ in rejilla[::37] + [x0_c]),
     "combinada (1): f′(x) = 0 ⇔ x/√(x² + 36) = (8 − x)/√((8 − x)² + 81)",
     en=("respuestas:combinada", r"f^{\prime}(x) = 0 \iff"))
cuad = sp.simplify(U_c**2 - W_c**2 - (81 * x_**2 - 36 * (8 - x_)**2) / ((x_**2 + 36) * ((8 - x_)**2 + 81)))
V.ok(cuad == 0,
     "combinada (1): U² − V² = [81x² − 36(8 − x)²]/[(x² + 36)((8 − x)² + 81)] (al elevar al cuadrado y pasar a productos cruzados)",
     en=("respuestas:combinada", "Elevando al cuadrado"))
V.ok(sp.expand(x_**2 * ((8 - x_)**2 + 81) - (8 - x_)**2 * (x_**2 + 36) - (81 * x_**2 - 36 * (8 - x_)**2)) == 0,
     "combinada (1): x²[(8 − x)² + 81] − (8 − x)²(x² + 36) = 81x² − 36(8 − x)² (se cancela x²(8 − x)²)",
     en=("respuestas:combinada", r"x^2\bigl[(8 - x)^2 + 81\bigr]"))
V.ok(sp.expand(81 * x_**2 - 36 * (8 - x_)**2 - 9 * (9 * x_**2 - 4 * (8 - x_)**2)) == 0 and 81 == 9 * 9 and 36 == 9 * 4,
     "combinada (1): 81x² = 36(8 − x)² ⇔ 9x² = 4(8 − x)² (dividir entre 9)",
     en=("respuestas:combinada", r"81x^2 = 36\,(8 - x)^2"))
V.ok(sp.expand((3 * x_ - 2 * (8 - x_)) - (5 * x_ - 16)) == 0 and sp.expand((3 * x_ + 2 * (8 - x_)) - (x_ + 16)) == 0
     and sp.expand(9 * x_**2 - 4 * (8 - x_)**2 - (5 * x_ - 16) * (x_ + 16)) == 0,
     "combinada (1): 9x² − 4(8 − x)² = [3x − 2(8 − x)][3x + 2(8 − x)] = (5x − 16)(x + 16)",
     en=("respuestas:combinada", r"9x^2 - 4\,(8 - x)^2"))
sol_cuad = sp.solve(sp.Eq(81 * x_**2, 36 * (8 - x_)**2), x_)
V.ok(sorted(sol_cuad) == [-16, x0_c],
     "combinada (1): la ecuación elevada al cuadrado tiene exactamente dos soluciones reales, 16/5 y −16",
     en=("respuestas:combinada", "Soluciones de la ecuación elevada al cuadrado"))
V.ok(x0_c > 0 and 8 - x0_c == sp.Rational(24, 5) > 0
     and sp.sqrt(x0_c**2 + 36) == sp.Rational(34, 5) and sp.sqrt((8 - x0_c)**2 + 81) == sp.Rational(51, 5)
     and U_c.subs(x_, x0_c) == sp.Rational(8, 17) == W_c.subs(x_, x0_c) and df_c.subs(x_, x0_c) == 0
     and sp.Rational(16, 5) / sp.Rational(34, 5) == sp.Rational(8, 17) == sp.Rational(24, 5) / sp.Rational(51, 5),
     "combinada (1): en x = 16/5 ambos cocientes valen 8/17 y f′(16/5) = 0",
     en=[("respuestas:combinada", r"En $x = \frac{16}{5}$: $x > 0$"),
         ("respuestas:combinada", "El segundo cociente vale")])
V.ok(sp.sqrt(292) == 2 * sp.sqrt(73) and sp.sqrt(657) == 3 * sp.sqrt(73) and 292 == 4 * 73 and 657 == 9 * 73
     and -16 < 0 and 8 - (-16) == 24 > 0
     and sp.simplify(U_c.subs(x_, -16) + 8 / sp.sqrt(73)) == 0 and sp.simplify(W_c.subs(x_, -16) - 8 / sp.sqrt(73)) == 0
     and sp.simplify(U_c.subs(x_, -16)**2 - W_c.subs(x_, -16)**2) == 0 and U_c.subs(x_, -16) != W_c.subs(x_, -16)
     and sp.simplify(df_c.subs(x_, -16) + 16 / sp.sqrt(73)) == 0 and df_c.subs(x_, -16) != 0
     and sp.simplify(-16 / sp.sqrt(292) - 24 / sp.sqrt(657) + 16 / sp.sqrt(73)) == 0
     and sp.simplify(16 / sp.sqrt(292) - 8 / sp.sqrt(73)) == 0 and sp.simplify(24 / sp.sqrt(657) - 8 / sp.sqrt(73)) == 0,
     "combinada (1): x = −16 es raíz extraña: U = −8/√73 < 0 y V = 8/√73 > 0 (U² = V² pero U ≠ V) y f′(−16) = −16/√73 ≠ 0",
     en=("respuestas:combinada", r"En $x = -16$: el primer cociente"))
V.ok(sp.solveset(sp.Eq(df_c, 0), x_, sp.S.Reals) == {x0_c}
     and all(df_c.subs(x_, z_) != 0 for z_ in rejilla if z_ != x0_c),
     "combinada (2): f′(x) = 0 solo en x = 16/5 en todo ℝ (ninguna solución más; malla de −30 a 60 sin ceros)",
     en=("respuestas:combinada", r"(2) $f^{\prime}(x) \neq 0$ para"))
V.ok(sp.simplify(df_c.subs(x_, 0) + 8 / sp.sqrt(145)) == 0 and df_c.subs(x_, 0) < 0 and 0 < x0_c
     and sp.sqrt(8**2 + 81) == sp.sqrt(145)
     and df_c.subs(x_, 8) == sp.Rational(4, 5) == sp.Rational(8, 10) and sp.sqrt(8**2 + 36) == 10
     and df_c.subs(x_, 8) > 0 and 8 > x0_c,
     "combinada (2): f′(0) = −8/√145 < 0 y f′(8) = 8/√100 = 4/5 > 0",
     en=("respuestas:combinada", r"f^{\prime}(0) = -\dfrac{8}{\sqrt{145}}"))
V.ok(all(df_c.subs(x_, z_) < 0 for z_ in rejilla if z_ < x0_c) and all(df_c.subs(x_, z_) > 0 for z_ in rejilla if z_ > x0_c)
     and sp.simplify(sp.diff(f_c, x_, 2) - (36 / (x_**2 + 36)**sp.Rational(3, 2) + 81 / ((8 - x_)**2 + 81)**sp.Rational(3, 2))) == 0
     and all(sp.diff(f_c, x_, 2).subs(x_, z_) > 0 for z_ in rejilla[::50]),
     "combinada (2): f′ < 0 a la izquierda de 16/5 y f′ > 0 a la derecha (comprobado en la malla y, de forma independiente, con f″ > 0): mínimo global",
     en=("respuestas:combinada", r"$f^{\prime} < 0$ en"))
f_min_c = sp.simplify(f_c.subs(x_, x0_c))
V.confirmar("respuestas:combinada", "x_0", x0_c)
V.confirmar("respuestas:combinada", "f_min", f_min_c)
V.ok(f_min_c == 17 and sp.Rational(256, 25) + 36 == sp.Rational(1156, 25) and sp.Rational(576, 25) + 81 == sp.Rational(2601, 25)
     and 34**2 == 1156 and 51**2 == 2601 and sp.Rational(34, 5) + sp.Rational(51, 5) == 17
     and all(f_c.subs(x_, z_) > 17 for z_ in rejilla if z_ != x0_c),
     "combinada (2): f(16/5) = 34/5 + 51/5 = 17 y f(x) > 17 en toda la malla salvo x = 16/5",
     en=("respuestas:combinada", r"f\!\left(\dfrac{16}{5}\right)"))
A_c, B_c = sp.Point(0, 6), sp.Point(8, 9)
A_sim = sp.Point(0, -6)
rect_AB = sp.Line(A_sim, B_c)
corte = rect_AB.intersection(sp.Line(sp.Point(0, 0), sp.Point(1, 0)))
V.ok(A_c.y > 0 and B_c.y > 0 and A_sim.y == -A_c.y and A_sim.distance(B_c) == 17 and 8**2 + 15**2 == 289
     and sp.simplify(P_x.distance(A_c) - P_x.distance(A_sim)) == 0
     and all(f_c.subs(x_, z_) >= 17 for z_ in rejilla),
     "combinada (2), comprobación: A y B quedan del mismo lado del eje x; A′(0, −6), A′B = √(8² + 15²) = 17 y f(x) = A′P + PB ≥ 17",
     en=("respuestas:combinada", r"Comprobación: con $\mathrm{A}^{\prime}(0, -6)$"))
V.ok(rect_AB.slope == sp.Rational(15, 8) and sp.Rational(9 + 6, 8) == sp.Rational(15, 8)
     and len(corte) == 1 and corte[0] == sp.Point(x0_c, 0) and 6 * sp.Rational(8, 15) == x0_c
     and sp.solve(sp.Eq(-6 + sp.Rational(15, 8) * x_, 0), x_) == [x0_c],
     "combinada (2), comprobación: A′B tiene pendiente 15/8 y corta el eje x en 16/5 (mismo punto que el crítico)",
     en=("respuestas:combinada", "La igualdad se da si"))
V.ok(sp.simplify(f_c.subs(x_, -16) - 5 * sp.sqrt(73)) == 0 and 42 < sp.N(5 * sp.sqrt(73)) < 43 and 5 * sp.sqrt(73) > 17
     and sp.simplify(U_c.subs(x_, -16) + W_c.subs(x_, -16)) == 0,
     "combinada, «Si se obtuvo x = −16»: los cocientes son opuestos (−8/√73 y 8/√73) y f(−16) = 5√73 ≈ 42.7 > 17")
V.ok(repite_clave([x0_c, 17]) == [] and repite_clave([x0_c]) == [] and repite_clave([17]) == [] and repite_clave([-16]) == []
     and repite_clave([x0_c, -16, 17]) == [],
     "combinada: las respuestas (x = 16/5, mínimo 17; raíz extraña −16) no son la clave de ningún oficial")
V.ok(not any(x0_c in cl_ or 17 in cl_ for cl_ in claves_num.values()),
     "combinada: ningún oficial tiene 16/5 ni 17 como casilla de su clave")

# =============================================================================================
# Extensión medida en la vista previa (ESTANDAR §8 y §14); la Estrategia se mide en la columna estrecha de la figura lateral.
# Lee el PDF que deja `python scripts/build.py --item <id>` (salida/build/previa_<id>/, clase
# definitiva). Si falta o es anterior a solucion.tex, enunciado.tex o las figuras, la medida queda
# [PENDIENTE] y solo valen las cuentas del código fuente.
# =============================================================================================
def medir_previa(V):
    """Páginas de la Solución (de la Estrategia al final de «Lo que te llevas») y líneas de la
    Estrategia y de la Trampa, medidas con PyMuPDF. None si no hay vista previa al día."""
    carpeta = Path(__file__).resolve().parent
    pdf = carpeta.parents[2] / "salida" / "build" / f"previa_{V.id}" / f"previa_{V.id}.pdf"
    fuentes = [carpeta / "solucion.tex", carpeta / "enunciado.tex", *(carpeta / "figuras").glob("*.tex")]
    if not pdf.exists() or pdf.stat().st_mtime < max(f.stat().st_mtime for f in fuentes if f.exists()):
        print(f"[PENDIENTE] extensión en páginas: falta la vista previa al día (python scripts/build.py --item {V.id})")
        return None
    try:
        import pymupdf as fz
    except ImportError:
        import fitz as fz
    MM = 72 / 25.4
    ARRIBA, ABAJO = 24 * MM, 720 - 18 * MM          # caja de texto de mextestilo.sty (top 24 mm, bottom 18 mm)
    CAJA = ABAJO - ARRIBA
    lineas = []                                      # (página, y0, y1, x0, texto, cuerpo de letra)
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    if ARRIBA - 10 <= y0 and y1 <= ABAJO + 2 and 50 <= x0 <= 460:
                        lineas.append((np_, y0, y1, x0, "".join(s["text"] for s in ln["spans"]).strip(),
                                       max((s["size"] for s in ln["spans"]), default=0)))

    def primera(texto, desde=(-1, 0)):
        return next((l for l in lineas if l[4] == texto and (l[0], l[1]) > desde), None)

    est = primera("Estrategia")
    sol = primera("Solución", (est[0], est[1]))
    tra = next(l for l in lineas if l[4].endswith("Trampa") and (l[0], l[1]) > (sol[0], sol[1]))
    lqt = primera("Lo que te llevas", (tra[0], tra[1]))
    pra = primera("Práctica", (lqt[0], lqt[1]))
    fin = max(l[2] for l in lineas if l[0] == lqt[0] and l[1] > lqt[1] and (pra is None or pra[0] != lqt[0] or l[1] < pra[1]))
    inicio = est[1] - 4                                # el filete superior de la banda
    paginas = (fin - inicio) / CAJA if est[0] == lqt[0] else \
        (ABAJO - inicio) / CAJA + (lqt[0] - est[0] - 1) + (fin - ARRIBA) / CAJA

    def renglones(desde, hasta, xmax, cuerpo_min=0):
        # cuerpo_min excluye el pie de la figura lateral (8.5 pt, bajo la banda), que no es texto del bloque
        ys = sorted(l[2] for l in lineas if (desde[0], desde[1] - 2) <= (l[0], l[1]) < (hasta[0], hasta[1] - 2) and l[3] < xmax
                    and l[5] >= cuerpo_min)
        return sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)

    return {"paginas": round(paginas, 2),
            "estrategia": renglones(est, sol, 320, 9.5), # la figura lateral empieza en x > 320; su pie va en 8.5 pt
            "trampa": renglones((tra[0], tra[2]), lqt, 460)}


_m = medir_previa(V)
if _m:
    # Fila «largo» del §8: Estrategia 6–10 líneas (medida en la columna estrecha de la figura lateral) y Solución ≤ 3 páginas.
    # La Trampa (tres partes completas) no se acota: ver «extensión justificada» en meta.json.
    V.ok(6 <= _m["estrategia"] <= 10, f"extensión del largo (vista previa): Estrategia de {_m['estrategia']} líneas (6–10)")
    V.ok(_m["paginas"] <= 3.05, f"extensión del largo (vista previa): Solución de {_m['paginas']} páginas (≤ 3)")

V.fin()
