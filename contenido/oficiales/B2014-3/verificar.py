"""Verificación de MEXT 2014 · Sección 3 (B2014-3).

Comprueba la solución completa (regla de la cadena con X = 2^x > 0, extremos locales y globales
con empate en x = 0 y x = log_2 7), la clave oficial, las figuras de solución y profundizar,
la demostración de la regla 2:1 en profundizar.tex, las citas a otros oficiales y las tres prácticas.

Uso:  python contenido/oficiales/B2014-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, X, t, a, b, c, d, X1, X2, X3 = V.simbolos("x X t a b c d X_1 X_2 X_3")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
y_x = 8**x - 9 * 4**x + 15 * 2**x
g = X**3 - 9 * X**2 + 15 * X
V.ok(sp.simplify(y_x - g.subs(X, 2**x)) == 0,
     "(1): 8^x - 9·4^x + 15·2^x = (2^x)^3 - 9(2^x)^2 + 15(2^x) = g(2^x)",
     en=[("solucion", "Con $X = 2^x$ se tiene $X > 0$"),
         ("solucion", "\\Ini{y}{= 8^x - 9 \\cdot 4^x + 15 \\cdot 2^x}"),
         ("solucion", "\\Sig{= X^3 - 9X^2 + 15X}")])

# (2) Regla de la cadena y extremos locales
dg = sp.diff(g, X)
dy_dx = sp.diff(y_x, x)
V.ok(sp.simplify(dy_dx - dg.subs(X, 2**x) * 2**x * sp.log(2)) == 0 and float(sp.log(2)) > 0,
     "(2): dy/dx = g'(2^x)·2^x·ln 2, mismo signo que g'(X) pues 2^x·ln 2 > 0",
     en=("solucion", "Como $X = 2^x$ cumple $\\dfrac{dX}{dx} = 2^x \\ln 2 > 0$"))
crits = sorted(sp.solve(dg, X))
V.ok(crits == [1, 5] and all(r > 0 for r in crits),
     "(2): g'(X) = 3(X-1)(X-5) = 0 ⇔ X = 1 o X = 5, ambos > 0",
     en=("solucion", "$g'(X) = 0 \\iff X = 1$ o $X = 5$"))
V.confirmar("solucion", "X_1", crits[0])
V.confirmar("solucion", "X_2", crits[1])
V.ok(dg.subs(X, R(1, 2)) > 0 and dg.subs(X, 3) < 0 and dg.subs(X, 6) > 0,
     "(2): signo de g'(X) en (0,1) es +, en (1,5) es -, en (5,∞) es +",
     en=("solucion", "En $(0, 1)$ es $g'(X) > 0$"))
M_loc = g.subs(X, 1)
m_loc = g.subs(X, 5)
V.confirmar("solucion", "M_loc", M_loc)
V.confirmar("solucion", "m_loc", m_loc)
V.ok(M_loc == 7 and sp.solve(sp.Eq(2**x, 1), x) == [0],
     "(2): máximo local g(1) = 7 en X = 1 (x = 0)",
     en=("solucion", "En $X = 1$, $g'$ cambia de $+$ a $-$"))
V.ok(m_loc == -25 and sp.solve(sp.Eq(2**x, 5), x) == [sp.log(5, 2)],
     "(2): mínimo local g(5) = -25 en X = 5 (x = log_2 5)",
     en=("solucion", "En $X = 5$, $g'$ cambia de $-$ a $+$"))

# (3) Extremos globales en [0, log_2 7] -> X en [1, 7]
V.ok(2**0 == 1 and sp.simplify(2**sp.log(7, 2)) == 7,
     "(3): 0 ≤ x ≤ log_2 7 ⇔ 1 ≤ X ≤ 7",
     en=("solucion", "Como $X = 2^x$ es estrictamente creciente"))
V.ok(dg.subs(X, 3) < 0 and dg.subs(X, 6) > 0 and [r for r in crits if 1 < r < 7] == [5],
     "(3): en [1, 7], g decrece en [1, 5] y crece en [5, 7]; candidatos X = 1, 5, 7",
     en=("solucion", "En $[1, 7]$, $g$ decrece en $[1, 5]$"))
g7 = g.subs(X, 7)
V.confirmar("solucion", "x_1", 0)
V.confirmar("solucion", "x_2", sp.log(5, 2))
V.confirmar("solucion", "x_3", sp.log(7, 2))
V.confirmar("solucion", "g_7", g7)
V.ok(g.subs(X, 1) == 7 and g.subs(X, 5) == -25 and g7 == 7,
     "(3): g(1) = 7, g(5) = -25, g(7) = 7: empate en máximo global 7 y mínimo global -25",
     en=[("solucion", "$g(1) = 7$ (en $2^x = 1 \\iff x = 0$)"),
         ("solucion", "g(7) = 7^3 - 9 \\cdot 7^2 + 15 \\cdot 7"),
         ("solucion", "Comparando $g(1) = 7$, $g(5) = -25$ y $g(7) = 7$")])

# Clave oficial
V.clave([g, M_loc, 1, m_loc, 5, 7, {0, sp.log(7, 2)}, -25, sp.log(5, 2)])

# Enunciado fiel (CSV conserva etiquetas (1)-(3) que van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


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
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 9 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 9,
     "enunciado y traducción: 9 casillas ① a ⑨ en el orden de la clave")

# Figura de la solución (figuras/solucion.tex): ventana X ∈ [-0.7, 7.8], y ∈ [-31, 17]
V.ok(g.subs(X, 0) == 0 and g.subs(X, 1) == 7 and g.subs(X, 5) == -25 and g.subs(X, 7) == 7,
     "figura solucion: puntos exactos (0, 0), (1, 7), (5, -25), (7, 7)")
V.ok(all(-0.5 < px < 7.7 for px in (0, 1, 5, 7, 7.26))
     and all(-31 < float(g.subs(X, px)) < 17 for px in (0, 1, 5, 7, 7.25)),
     "figura solucion: la curva en (0, 7.25] y todos los puntos marcados caben en la ventana")

# =============================================================================================
# 2. Discusión y Trampa (solucion.tex)
# =============================================================================================
V.ok(sp.expand(g - 7 - (X - 1)**2 * (X - 7)) == 0 and 5 + R(5 - 1, 2) == 7 and g.subs(X, 7) == 7,
     "discusión: g(X) - 7 = (X - 1)²(X - 7) y segundo corte con y = 7 en X = 5 + (5-1)/2 = 7",
     en=[("solucion", "g(X) - 7 = X^3 - 9X^2 + 15X - 7 = (X - 1)^2(X - 7)"),
         ("solucion", "El segundo corte con $y = 7$ cae en $X = 7 = 5 +")])
h_disc = X**3 + 6 * X**2 - 15 * X  # k(X) en solucion.tex
dh_disc = sp.diff(h_disc, X)
V.ok(sorted(sp.solve(dh_disc, X)) == [-5, 1] and h_disc.subs(X, 1) == -8
     and dh_disc.subs(X, R(1, 2)) < 0 and dh_disc.subs(X, 2) > 0,
     "discusión: k(X) = X³ + 6X² - 15X tiene raíces -5 y 1; en X > 0 solo queda el mínimo -8 en X = 1",
     en=[("solucion", "$k'(X) = 3X^2 + 12X - 15 = 3(X + 5)(X - 1)$"),
         ("solucion", "$X = -5 \\le 0$ queda fuera de la imagen de $2^x$")])
V.ok(all(h_disc.subs(X, z) > -8 for z in (R(1, 2), 2, 3, 10)) and dh_disc.subs(X, R(1, 10)) < 0,
     "discusión: k decrece en (0, 1) y crece en (1, ∞): k(1) = -8 es el mínimo global de y(x) = k(2^x) en ℝ")
# Remisiones de la Discusión, contrastadas con las claves oficiales
probs0 = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
u_ = sp.Symbol("u_")
V.ok(sorted(sp.solve(4 * u_ - 1 / u_ + 3, u_)) == [-1, R(1, 4)] and sp.log(R(1, 4), 2) == -2
     and probs0["B2018-1-2"]["clave"].strip() == "-2",
     "cita B2018-1-2: con u = 2^x, 4u - 1/u + 3 = 0 da u = 1/4 o u = -1; la raíz negativa se descarta y x = -2 (clave oficial)")
t_ = sp.Symbol("t_")
f06 = t_**2 + t_ / 2 + 1
V.ok(sp.simplify(sp.log(x, 4) - sp.log(x, 2) / 2) == 0 and sp.solve(sp.diff(f06, t_), t_) == [R(-1, 4)]
     and f06.subs(t_, R(-1, 4)) == R(15, 16) and probs0["B2006-1-3"]["clave"].replace(" ", "") == r"\dfrac{15}{16}",
     "cita B2006-1-3: t = log_2 x recorre ℝ y t² + t/2 + 1 tiene mínimo 15/16 (clave oficial)")
f13 = (2 + t_) * (5 - t_)
V.ok(sp.diff(f13, t_).subs(t_, -1) > 0 and sp.diff(f13, t_).subs(t_, 1) > 0 and f13.subs(t_, -1) == 6
     and probs0["B2013-1-1"]["clave"].strip() == "6",
     "cita B2013-1-1: t = sin x tiene imagen [-1, 1]; (2 + t)(5 - t) crece en [-1, 1] y su mínimo 6 está en t = -1 (clave oficial)")
V.ok(sp.simplify(sp.diff(R(1, 2)**x, x) + R(1, 2)**x * sp.log(2)) == 0 and float(-sp.log(2)) < 0,
     "discusión: para X = (1/2)^x, dX/dx = -(1/2)^x ln 2 < 0 invierte signo e izquierda-derecha (máx sigue siendo máx)")

# =============================================================================================
# 3. Para profundizar: regla 2:1 de la cúbica (profundizar.tex)
# =============================================================================================
G_gen = a * (X - X1)**2 * (X - X3)
dG_gen = sp.diff(G_gen, X)
V.ok(sp.expand(G_gen.subs(X, X1)) == 0 and sp.expand(dG_gen.subs(X, X1)) == 0 and sp.expand(G_gen.subs(X, X3)) == 0,
     "profundizar: G(X) = a(X - X_1)²(X - X_3) cumple G(X_1) = G'(X_1) = 0 y G(X_3) = 0",
     en=("profundizar", "La función $G(X) = g(X) - g(X_1)$"))
V.ok(sp.expand(sp.diff(a * (X - X1)**3, X) - 3 * a * (X - X1)**2) == 0
     and sp.solve(3 * a * (X - X1)**2, X) == [X1],
     "profundizar: si r = X_1, G = a(X - X_1)³ y g'(X) = 3a(X - X_1)² solo se anula en X_1, contra X_2 ≠ X_1",
     en=("profundizar", "pues si no"))
m_, n_ = sp.symbols("m_ n_")
V.ok(sp.expand(sp.expand(a * (X - X1)**2 * (X - X3)).coeff(X, 2) + a * (2 * X1 + X3)) == 0
     and sp.expand(a * X**3 + b * X**2 + c * X + d - (m_ * X + n_)).coeff(X, 2) == b,
     "profundizar: el coeficiente de X² de a(X - X_1)²(X - X_3) es -a(2X_1 + X_3) = b, luego 2X_1 + X_3 = -b/a",
     en=("profundizar", "Coeficiente de $X^2$: $-a(2X_1 + X_3) = b$"))
gen3 = a * X**3 + b * X**2 + c * X + d
resto3 = sp.expand(gen3 - (sp.diff(gen3, X).subs(X, X1) * (X - X1) + gen3.subs(X, X1)))
V.ok(sp.simplify(resto3.subs(X, -b / a - 2 * X1)) == 0,
     "forma por Vieta: para cualquier tangente en X_1, la cúbica menos la tangente se anula en X_3 = -b/a - 2X_1")
X2v = -2 * b / (3 * a) - X1
V.ok(sp.simplify((-b / a - 2 * X1) - (3 * X2v - X1) / 2) == 0,
     "forma por Vieta: con X_1 + X_2 = -2b/(3a) se recupera X_3 = (3X_2 - X_1)/2")
V.ok(2 * 1 + 7 == 9 and sp.Poly(g, X).coeffs()[1] == -9, "aplicación: b = -9, a = 1; 2·1 + X_3 = 9 ⇒ X_3 = 7",
     en=("profundizar", "2 \\cdot 1 + X_3 = 9 \\implies X_3 = 7"))
V.ok(sp.expand(dG_gen - a * (X - X1) * (3 * X - (X1 + 2 * X3))) == 0,
     "profundizar: G'(X) = a(X - X_1)[3X - (X_1 + 2X_3)]",
     en=[("profundizar", "\\Ini{g'(X)}{= a\\bigl[2(X - X_1)(X - X_3) + (X - X_1)^2\\bigr]}"),
         ("profundizar", "\\Sig{= a(X - X_1)\\bigl[2(X - X_3) + (X - X_1)\\bigr]}"),
         ("profundizar", "\\Sig{= a(X - X_1)\\bigl[3X - (X_1 + 2X_3)\\bigr]}")])
X2_expr = sp.solve(sp.Eq(3 * X2 - (X1 + 2 * X3), 0), X2)[0]
X3_expr = sp.solve(sp.Eq(3 * X2 - (X1 + 2 * X3), 0), X3)[0]
V.ok(X2_expr == (X1 + 2 * X3) / 3 and sp.simplify(X3_expr - (X2 + (X2 - X1) / 2)) == 0
     and sp.simplify((X2 - X1) - 2 * (X3_expr - X2)) == 0,
     "profundizar: 3X_2 = X_1 + 2X_3 ⇔ X_3 = (3X_2 - X_1)/2 = X_2 + (X_2 - X_1)/2 y X_2 - X_1 = 2(X_3 - X_2)",
     en=[("profundizar", "3X_2 - (X_1 + 2X_3) = 0 \\iff X_2 = \\dfrac{X_1 + 2X_3}{3}"),
         ("profundizar", "X_3 = \\dfrac{3X_2 - X_1}{2} = X_2 + \\dfrac{X_2 - X_1}{2}")])
X0_expr = (X1 + X2) / 2
gp_ext = 3 * a * (X - X1) * (X - X2)
V.ok(sp.expand(sp.diff(gp_ext, X) - 3 * a * (2 * X - X1 - X2)) == 0
     and sp.solve(sp.Eq(2 * X - X1 - X2, 0), X) == [X0_expr]
     and sp.simplify(X0_expr - X1 - (X2 - X1) / 2) == 0 and sp.simplify(X2 - X0_expr - (X2 - X1) / 2) == 0
     and sp.simplify(X3_expr - X2 - (X2 - X1) / 2) == 0,
     "profundizar: g''(X) = 3a(2X - X_1 - X_2) = 0 da X_0 = (X_1 + X_2)/2 y tres tramos iguales",
     en=("profundizar", "X_0 - X_1 = X_2 - X_0 = X_3 - X_2 = \\dfrac{X_2 - X_1}{2}"))
dif_alt = sp.simplify(G_gen.subs({X: X2, X3: X3_expr}))
V.ok(sp.simplify(dif_alt + a * (X2 - X1)**3 / 2) == 0,
     "profundizar: g(X_2) - g(X_1) = -(a/2)(X_2 - X_1)³",
     en=("profundizar", "g(X_2) - g(X_1) = -\\dfrac{a}{2}(X_2 - X_1)^3"))
V.ok(g.subs(X, 1) == 7 and g.subs(X, 5) == -25 and g.subs(X, -1) == -25
     and 5 + R(5 - 1, 2) == 7 and g.subs(X, 7) == 7
     and sp.expand(g - 7 - (X - 1)**2 * (X - 7)) == 0,
     "profundizar: aplicación a g(X) (X_3 = 7, g(5)-g(1) = -32, X_4 = -1)",
     en=[("profundizar", "En $g(X) = X^3 - 9X^2 + 15X$ ($a = 1$)"),
         ("profundizar", "X_3 = 5 + \\dfrac{5 - 1}{2} = 5 + 2 = 7"),
         ("profundizar", "g(X) - 7 = X^3 - 9X^2 + 15X - 7 = (X - 1)^2(X - 7)")])

# Figura profundizar (figuras/profundizar.tex): f(x) = 1/2 (x-2)^3 - 3/2 (x-2) + 2
Fp = R(1, 2) * (x - 2)**3 - R(3, 2) * (x - 2) + 2
V.ok(sorted(sp.solve(sp.diff(Fp, x), x)) == [1, 3] and sp.solve(sp.diff(Fp, x, 2), x) == [2]
     and Fp.subs(x, 1) == 3 and Fp.subs(x, 2) == 2 and Fp.subs(x, 3) == 1 and Fp.subs(x, 4) == 3
     and 3 + R(3 - 1, 2) == 4,
     "figura profundizar: extremos (1, 3) y (3, 1), inflexión (2, 2), corte de tangente horizontal en (4, 3)")

# Citas de «Dónde ahorra tiempo en el examen», verificadas contra datos/problemas.csv
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
f23 = R(1, 3) * x**3 - 2 * x**2 + 3 * x - R(4, 3)
V.ok(sp.expand(f23 - R(1, 3) * (x - 1)**2 * (x - 4)) == 0 and sorted(sp.solve(sp.diff(f23, x), x)) == [1, 3]
     and 3 + R(3 - 1, 2) == 4 and probs["B2023-2"]["clave"].startswith("1 | 4 |"),
     "cita B2023-2: extremos en 1 y 3, raíz simple 3 + (3-1)/2 = 4 (clave oficial)")
a15, b15 = V.simbolos("a15 b15")
f15 = x**3 - 4 * x**2 + a15 * x + b15
s15 = sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [a15, b15], dict=True)[0]
f15_sub = f15.subs(s15)
cr15 = sorted(sp.solve(sp.diff(f15_sub, x), x))
V.ok(cr15 == [R(-1, 3), 3] and cr15[0] + (cr15[0] - cr15[1]) / 2 == -2
     and sp.factor(f15_sub) == (x - 3)**2 * (x + 2) and "-2 or 3" in probs["B2015-3"]["clave"],
     "cita B2015-3: tangente al eje x en x = 3, segundo extremo -1/3, tercer corte -2 por regla 2:1 (clave oficial)")
p_ = sp.Symbol("p_", positive=True)
cub06 = sp.factor(2 * x**3 - (6 * t**2 * (x - t) + 2 * t**3))
V.ok(sp.expand(cub06 - 2 * (x - t)**2 * (x + 2 * t)) == 0
     and sp.solve(sp.Eq(2 * t + p_, 0), t) == [-p_ / 2]
     and sp.simplify(6 * (-p_ / 2)**2 - R(3, 2) * p_**2) == 0 and r"\dfrac{3}{2}p^2" in probs["B2006-3"]["clave"],
     "cita B2006-3: 2x³ menos la tangente en t es 2(x - t)²(x + 2t): suma de raíces 2t + p = 0 (b = 0) y pendiente 3p²/2 (clave oficial)")
f234 = x**3 - 3 * x**2 + 1
l234 = sp.expand(f234.subs(x, -1) + (f234.subs(x, 3) - f234.subs(x, -1)) / 4 * (x + 1))
x3_234 = 3 - 3 - (-1)
V.ok(x3_234 == 1 and sp.expand(f234 - l234).subs(x, 1) == 0 and f234.subs(x, 1) == -1
     and probs["B2023-1-4"]["clave"].replace(" ", "") == "(1,-1)",
     "cita B2023-1-4: suma de raíces 3 + (-1) + x_3 = 3 da el tercer corte (1, -1) (clave oficial)")
al = sp.Symbol("al")
A_, B_, C_ = sp.symbols("A_ B_ C_")
fcub = x**3 + A_ * x**2 + B_ * x + C_
tras = sp.expand(fcub.subs(x, x + al) - fcub.subs(x, al))
al0 = sp.solve(sp.diff(fcub, x, 2).subs(x, al), al)[0]
V.ok(sp.expand(tras.subs(al, al0) - (x**3 + sp.diff(fcub, x).subs(x, al0) * x)) == 0,
     "nota B2010-6: trasladada al punto de inflexión, la cúbica queda y = x³ + f'(α)x, impar")
f10 = x**3 - 12 * x**2 + 48 * x - 68
V.ok(sp.solve(sp.diff(f10, x, 2), x) == [4] and probs["B2010-6"]["clave"] == "3 | 2 | 6 | 2 | 2 | 4 | 4 | 4 | -4",
     "cita B2010-6: traslación al punto de inflexión sustenta la simetría central en X_0 (clave oficial)")

# =============================================================================================
# 4. Prácticas (practica.tex) y soluciones (respuestas.tex)
# =============================================================================================
# 4.1 Gemela: y = 8^x - 12·4^x + 36·2^x en 0 <= x <= 3
gg = X**3 - 12 * X**2 + 36 * X
dgg = sp.diff(gg, X)
cg = sorted(sp.solve(dgg, X))
V.ok(sp.simplify((8**x - 12 * 4**x + 36 * 2**x) - gg.subs(X, 2**x)) == 0,
     "gemela (1): 8^x - 12·4^x + 36·2^x = X³ - 12X² + 36X",
     en=("respuestas", "(1) Con $X = 2^x > 0$: $y = g(X) = X^3 - 12X^2 + 36X$"))
V.ok(sp.simplify(sp.diff(2**x, x) - 2**x * sp.log(2)) == 0 and float(sp.log(2)) > 0,
     "gemela (2): dX/dx = 2^x ln 2 > 0 conserva signo",
     en=("respuestas", "(2) Como $\\dfrac{dX}{dx} = 2^x \\ln 2 > 0$"))
V.ok(cg == [2, 6] and dgg.subs(X, 1) > 0 and dgg.subs(X, 4) < 0 and dgg.subs(X, 7) > 0,
     "gemela (2): críticos X = 2 (máx) y X = 6 (mín), ambos > 0",
     en=[("respuestas", "\\Ini{g'(X)}{= 3X^2 - 24X + 36"),
         ("respuestas", "\\Sig{= 3(X - 2)(X - 6)}"),
         ("respuestas", "Signo de $g'$: $+$ en $(0, 2)$")])
V.confirmar("respuestas", "X_1", 2)
V.confirmar("respuestas", "X_2", 6)
V.confirmar("respuestas", "M_loc", gg.subs(X, 2))
V.confirmar("respuestas", "m_loc", gg.subs(X, 6))
V.ok(gg.subs(X, 1) == 25 and gg.subs(X, 2) == 32 and gg.subs(X, 6) == 0 and gg.subs(X, 8) == 32
     and 6 + R(6 - 2, 2) == 8 and 2**0 == 1 and 2**3 == 8,
     "gemela (3): en [1, 8], máx global 32 en x = 1 y x = 3 (empate 2:1); mín global 0 en x = log_2 6",
     en=[("respuestas", "(3) $0 \\le x \\le 3 \\iff 2^0 \\le 2^x \\le 2^3 \\iff 1 \\le X \\le 8$"),
         ("respuestas", "Máximo global $32$ en $X = 2$ ($x = 1$)")])
V.ok((gg, 32, 2, 0, 6, 32, {1, 3}, 0, sp.log(6, 2)) != (g, 7, 1, -25, 5, 7, {0, sp.log(7, 2)}, -25, sp.log(5, 2)),
     "gemela: respuesta completamente distinta del oficial")

# 4.2 Variación: y = 8^x + 3·4^x - 9·2^x en -1 <= x <= 2
gv = X**3 + 3 * X**2 - 9 * X
dgv = sp.diff(gv, X)
cv = sorted(sp.solve(dgv, X))
V.ok(sp.simplify((8**x + 3 * 4**x - 9 * 2**x) - gv.subs(X, 2**x)) == 0,
     "variación (1): 8^x + 3·4^x - 9·2^x = X³ + 3X² - 9X",
     en=("respuestas", "(1) Con $X = 2^x > 0$: $y = g(X) = X^3 + 3X^2 - 9X$"))
V.ok(cv == [-3, 1] and [r for r in cv if r > 0] == [1] and gv.subs(X, -3) == 27,
     "variación (1): raíces -3 (descartada por X > 0; g(-3) = 27) y 1",
     en=[("respuestas", "g'(X) = 3X^2 + 6X - 9 = 3(X + 3)(X - 1)"),
         ("respuestas", "Como $X = 2^x > 0$, la raíz $X = -3$ se descarta")])
V.ok(dgv.subs(X, R(1, 2)) < 0 and dgv.subs(X, 2) > 0 and gv.subs(X, 1) == -5,
     "variación (1): sin máximo local; mínimo local -5 en X = 1 (x = 0)",
     en=("respuestas", "En $(0, 1)$ es $g'(X) < 0$ y en $(1, \\infty)$ es $g'(X) > 0$"))
V.confirmar("respuestas", "X_min", 1)
V.confirmar("respuestas", "m_val", gv.subs(X, 1))
V.confirmar("respuestas", "g_izq", gv.subs(X, 2))
V.confirmar("respuestas", "g_der", gv.subs(X, 4))
V.ok(sp.Integer(2)**1 == 2 and sp.Integer(2)**2 == 4 and [r for r in cv if 2 <= r <= 4] == []
     and all(dgv.subs(X, z) > 0 for z in (2, 3, 4)),
     "variación (2): 1 ≤ x ≤ 2 ⇔ 2 ≤ X ≤ 4; el crítico X = 1 queda fuera y g' > 0 en [2, 4]",
     en=[("respuestas", "(2) $1 \\le x \\le 2 \\iff 2^1 \\le X \\le 2^2 \\iff 2 \\le X \\le 4$"),
         ("respuestas", "El único crítico, $X = 1$, no pertenece a $[2, 4]$")])
V.ok(gv.subs(X, 2) == 2 and gv.subs(X, 4) == 76 and sp.solve(sp.Eq(2**x, 2), x) == [1],
     "variación (2): mínimo global g(2) = 2 en x = 1 y máximo global g(4) = 76 en x = 2, ambos en la frontera",
     en=("respuestas", "Mínimo global $2$ en $X = 2$ ($x = 1$)"))
V.ok(76 not in (7, -25) and 2 not in (7, -25),
     "variación: extremos globales (76 y 2) distintos de los oficiales")

# 4.3 Transferencia: f(x) = (ln x)^3 - 3(ln x)^2 + 4 en e^{-1} <= x <= e^4
ht = t**3 - 3 * t**2 + 4
dht = sp.diff(ht, t)
ct = sorted(sp.solve(dht, t))
V.ok(sp.log(sp.exp(-1)) == -1 and sp.log(sp.exp(4)) == 4 and sp.diff(sp.log(x), x) == 1 / x,
     "transferencia: t = ln x tiene dt/dx = 1/x > 0 en x > 0 y envía [e^{-1}, e^4] en [-1, 4]",
     en=("respuestas", "Sea $t = \\ln x$; como $\\dfrac{dt}{dx} = \\dfrac{1}{x} > 0$"))
V.ok(ct == [0, 2] and all(-1 < r < 4 for r in ct)
     and dht.subs(t, R(-1, 2)) > 0 and dht.subs(t, 1) < 0 and dht.subs(t, 3) > 0,
     "transferencia: h'(t) = 3t(t - 2) tiene raíces 0 (máx local) y 2 (mín local) en (-1, 4)",
     en=[("respuestas", "$h'(t) = 0 \\iff t = 0$ o $t = 2$"),
         ("respuestas", "En $(-1, 0)$ es $h' > 0$")])
V.confirmar("respuestas", "t_1", 0)
V.confirmar("respuestas", "t_2", 2)
V.confirmar("respuestas", "h_izq", ht.subs(t, -1))
V.confirmar("respuestas", "h_der", ht.subs(t, 4))
V.ok(ht.subs(t, -1) == 0 and ht.subs(t, 0) == 4 and ht.subs(t, 2) == 0 and ht.subs(t, 4) == 20
     and 0 - R(2 - 0, 2) == -1,
     "transferencia: máx global 20 en x = e^4 (supera h(0)=4); mín global 0 empatado en x = e^{-1} y x = e^2",
     en=("respuestas", "Máximo global $20$ en $t = 4$ ($x = e^4$)"))
V.ok(20 not in (7, -25) and 0 not in (7, -25), "transferencia: extremos globales (20 y 0) distintos de los oficiales")

# 4.4 Combinada (CAL.EXTR + EXP.ECEXP): y = 8^x - 6·4^x + 9·2^x = X(X - 3)² con X = 2^x > 0
gc = X**3 - 6 * X**2 + 9 * X
dgc = sp.diff(gc, X)
V.ok(sp.simplify((8**x - 6 * 4**x + 9 * 2**x) - gc.subs(X, 2**x)) == 0
     and sp.expand(gc - X * (X - 3)**2) == 0,
     "combinada (1): 8^x - 6·4^x + 9·2^x = X³ - 6X² + 9X = X(X - 3)² con X = 2^x",
     en=("respuestas:combinada", "(1) Con $X = 2^x > 0$ se tiene $8^x = X^3$"))
V.ok(sorted(sp.solve(gc, X)) == [0, 3] and [r for r in sp.solve(gc, X) if r > 0] == [3],
     "combinada (1): g(X) = 0 tiene las raíces X = 0 y X = 3; solo X = 3 es positiva",
     en=("respuestas:combinada", "$g(X) = 0$ tiene las raíces $X = 0$ y $X = 3$"))
V.ok(sp.solveset(sp.Eq(2**x, 3), x, domain=sp.S.Reals) == sp.FiniteSet(sp.log(3, 2))
     and sp.solveset(sp.Eq(2**x, 0), x, domain=sp.S.Reals) == sp.S.EmptySet
     and sp.log(3, 2) != 0 and gc.subs(X, 2**sp.log(3, 2)) == 0,
     "combinada (1): 2^x = 3 ⇔ x = log_2 3 (y 2^x = 0 no tiene solución); y(log_2 3) = 0",
     en=("respuestas:combinada", "\\M{2^x = 3 \\iff x = \\log_2 3}"))
V.ok(all(sp.solveset(sp.Eq(2**x, cc), x, domain=sp.S.Reals) == sp.FiniteSet(sp.log(cc, 2)) for cc in (R(1, 2), 1, 5, 40))
     and all(sp.solveset(sp.Eq(2**x, cc), x, domain=sp.S.Reals) == sp.S.EmptySet for cc in (0, -1, -5)),
     "combinada (2): 2^x = c tiene exactamente una solución si c > 0 y ninguna si c ≤ 0 (c = 1/2, 1, 5, 40; 0, -1, -5)",
     en=("respuestas:combinada", "$2^x = c$ tiene una sola solución real si $c > 0$"))
V.ok(sp.expand(dgc - 3 * (X - 1) * (X - 3)) == 0 and sorted(sp.solve(dgc, X)) == [1, 3],
     "combinada (2): g'(X) = 3X² - 12X + 9 = 3(X - 1)(X - 3), puntos críticos 1 y 3 (positivos)",
     en=("respuestas:combinada", "g'(X) = 3X^2 - 12X + 9"))
V.ok(dgc.subs(X, R(1, 2)) > 0 and dgc.subs(X, 2) < 0 and dgc.subs(X, 4) > 0,
     "combinada (2): g' > 0 en (0, 1), g' < 0 en (1, 3), g' > 0 en (3, ∞)",
     en=("respuestas:combinada", "$g' > 0$ en $(0, 1)$"))
V.ok(gc.subs(X, 1) == 4 and gc.subs(X, 3) == 0,
     "combinada (2): máximo local g(1) = 4 y mínimo local g(3) = 0",
     en=("respuestas:combinada", "g(1) = 1 - 6 + 9 = 4"))
V.ok(sp.limit(gc, X, 0, "+") == 0 and gc.subs(X, 0) == 0 and all(gc.subs(X, u_) > 0 for u_ in (R(1, 100), R(1, 10), R(1, 2), 2)),
     "combinada (2): g(X) → 0 cuando X → 0⁺ sin alcanzarlo en (0, ∞) (g > 0 en (0, 3) y g(0) = 0 es el límite)",
     en=("respuestas:combinada", "Cerca de $X = 0$"))
# Imágenes por tramos y conteo exacto: raíces positivas de g(X) = k para una malla de k
def _pos(kk):
    return sorted({r_ for r_ in sp.Poly(gc - kk, X).real_roots() if r_ > 0})
V.ok(sp.limit(gc, X, sp.oo) == sp.oo and gc.subs(X, 1) == 4 and gc.subs(X, 3) == 0
     and all(len([r_ for r_ in _pos(kk) if 0 < r_ < 1]) == 1 and len([r_ for r_ in _pos(kk) if 1 < r_ < 3]) == 1
             and len([r_ for r_ in _pos(kk) if r_ > 3]) == 1 for kk in (R(1, 100), R(1, 2), 2, R(7, 2), R(399, 100)))
     and all(not [r_ for r_ in _pos(kk) if r_ <= 3] and len([r_ for r_ in _pos(kk) if r_ > 3]) == 1 for kk in (R(401, 100), 5, 40)),
     "combinada (2): para 0 < k < 4 hay una raíz en cada tramo (0,1), (1,3), (3,∞); para k > 4 solo una, en (3,∞)",
     en=[("respuestas:combinada", "Por continuidad y monotonía"),
         ("respuestas:combinada", "Si $0 < k < 4$: una solución en cada uno de los tres tramos"),
         ("respuestas:combinada", "Si $k > 4$: en $(0, 3]$")])
V.ok(all(not _pos(kk) for kk in (-100, -5, -1, R(-1, 100))) and all(gc.subs(X, u_) >= 0 for u_ in (R(1, 100), R(1, 2), 1, 2, 3, 10))
     and sp.expand(gc - X * (X - 3)**2) == 0,
     "combinada (2): k < 0 no tiene soluciones: g(X) = X(X - 3)² ≥ 0 para X > 0",
     en=("respuestas:combinada", "Si $k < 0$"))
V.ok(_pos(0) == [3] and sp.log(3, 2) > 0,
     "combinada (2): k = 0 tiene una sola solución, X = 3 (x = log_2 3, la de (1))",
     en=("respuestas:combinada", "Si $k = 0$"))
V.ok(sp.expand(gc - 4 - (X - 1)**2 * (X - 4)) == 0 and 1 + 1 + 4 == 6 == -sp.Poly(gc, X).coeff_monomial(X**2)
     and _pos(4) == [1, 4],
     "combinada (2): g(X) - 4 = (X - 1)²(X - 4); la raíz doble 1 y la suma de raíces 6 dan la tercera, 4",
     en=("respuestas:combinada", "Si $k = 4$"))
V.ok(sp.solveset(sp.Eq(2**x, 1), x, domain=sp.S.Reals) == sp.FiniteSet(0)
     and sp.solveset(sp.Eq(2**x, 4), x, domain=sp.S.Reals) == sp.FiniteSet(2)
     and (8**0 - 6 * 4**0 + 9 * 2**0, 8**2 - 6 * 4**2 + 9 * 2**2) == (4, 4),
     "combinada (2): para k = 4, x = 0 y x = 2 (y(0) = y(2) = 4)",
     en=("respuestas:combinada", "Las soluciones son $X = 1$ y $X = 4$"))
def _cuenta_x(kk):
    return len({sp.log(r_, 2) for r_ in sp.Poly(gc - kk, X).real_roots() if r_ > 0})
V.ok([_cuenta_x(kk) for kk in (-3, -R(1, 10), 0, R(1, 10), 2, R(39, 10), 4, R(41, 10), 9)] == [0, 0, 1, 3, 3, 3, 2, 1, 1]
     and sp.factor(sp.discriminant(gc - sp.Symbol("k_"), X)) == -27 * sp.Symbol("k_") * (sp.Symbol("k_") - 4),
     "combinada (2): conteo de soluciones x: 0 (k < 0), 1 (k = 0), 3 (0 < k < 4), 2 (k = 4), 1 (k > 4); el discriminante de g(X) - k es -27k(k - 4)")
cuenta_sin_restr = lambda kk: len(set(sp.Poly(gc - kk, X).real_roots()))  # noqa: E731
V.ok(cuenta_sin_restr(0) == 2 and cuenta_sin_restr(-1) == 1 and [r_ for r_ in sp.Poly(gc + 1, X).real_roots() if r_ < 0]
     and _cuenta_x(0) == 1 and _cuenta_x(-1) == 0,
     "combinada, «Si se obtuvo»: sin exigir X > 0, g(X) = 0 tiene 2 raíces (0 y 3) y g(X) = -1 tiene 1 (negativa); solo valen las positivas")
# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in __import__("csv").DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {"combinada (1)": (r"\log_23",), "combinada (2), conteo": ("0", "1", "3", "2", "1")}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if cl == _resp or set(cl) == set(_resp)]
    V.ok(not _iguales,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ({', '.join(_resp)})")
# La gemela conserva la propiedad del oficial: g' factorizable en enteros y extremo derecho X = N con g(N) = máximo local
V.ok(sp.expand(dgg - 3 * (X - 2) * (X - 6)) == 0 and gg.subs(X, 8) == gg.subs(X, 2) == 32 and 2**3 == 8
     and 6 + R(6 - 2, 2) == 8 and sp.expand(sp.diff(g, X) - 3 * (X - 1) * (X - 5)) == 0 and g.subs(X, 7) == g.subs(X, 1),
     "gemela: igual que el oficial, g' se factoriza en enteros (3(X - 2)(X - 6)) y g(8) = g(2) = 32 (empate de máximos en el extremo derecho)")

V.fin()
