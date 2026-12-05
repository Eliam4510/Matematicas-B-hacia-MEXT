"""Verificación de la Herramienta «Inecuaciones logarítmicas y dominio» (LOG.INEC).

Comprueba la monotonía de y = log_b x para b > 1 y 0 < b < 1, las equivalencias de
inecuaciones, las coordenadas de la figura lateral (figuras/herramienta.tex) y los
ejemplos de «Cuándo no sirve».

Uso:  python contenido/herramientas/LOG.INEC/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x = sp.Symbol("x", positive=True)

# 1. Derivada y monotonía de log_b x = ln x / ln b
b = sp.Symbol("b", positive=True)
V.ok(sp.simplify(sp.log(x, b) - sp.log(x) / sp.log(b)) == 0
     and sp.simplify(sp.diff(sp.log(x, b), x) - 1 / (x * sp.log(b))) == 0,
     "log_b x = ln x / ln b y su derivada es 1/(x ln b)",
     en=("herramienta", "\\log_b x = \\dfrac{\\ln x}{\\ln b}"))

# b > 1: ln b > 0, estrictamente creciente (verificado con b = 2 y simbólicamente con b = 1 + t, t > 0)
t = sp.Symbol("t", positive=True)
V.ok(sp.log(2) > 0 and sp.diff(sp.log(x, 2), x).subs(x, 3) > 0
     and sp.log(1 + t).is_positive is True and sp.N(sp.log(sp.Rational(3, 2))) > 0,
     "si b > 1 entonces ln b > 0 y (log_b x)' > 0 en (0, +∞): estrictamente creciente",
     en=("herramienta", "Si $b > 1$, entonces $\\ln b > 0$"))

# Equivalencias para b > 1 (comprobadas con b = 2 y b = 3 sobre puntos de prueba y despeje exacto)
V.ok(sp.solve_univariate_inequality(sp.log(x, 2) < sp.log(5, 2), x, relational=False) == sp.Interval.open(0, 5)
     and sp.solve_univariate_inequality(sp.log(x, 3) < 2, x, relational=False) == sp.Interval.open(0, 9),
     "para b > 1: log_b u < log_b v ⇔ 0 < u < v y log_b u < c ⇔ 0 < u < b^c",
     en=[("herramienta", "Para $u, v > 0$: \\M{\\log_b u < \\log_b v \\iff u < v}"),
         ("herramienta", "Con $v = b^c > 0$ y $\\log_b b^c = c$")])


# Las formas con «<» y «>» para b > 1 y 0 < b < 1, con varias bases y valores de c
def conjunto(base, c, signo):
    ineq = sp.log(x, base) < c if signo == "<" else sp.log(x, base) > c
    return sp.solve_univariate_inequality(ineq, x, relational=False)


formas_ok = True
for base in (sp.Integer(2), sp.Integer(3), sp.Rational(5, 2)):  # b > 1 (conserva)
    for c in (sp.Integer(-1), sp.Integer(0), sp.Integer(2)):
        formas_ok &= conjunto(base, c, "<") == sp.Interval.open(0, base**c)        # 0 < u < b^c
        formas_ok &= conjunto(base, c, ">") == sp.Interval.open(base**c, sp.oo)    # u > b^c (dominio incluido)
for base in (sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 5)):   # 0 < b < 1 (invierte)
    for c in (sp.Integer(-1), sp.Integer(0), sp.Integer(2)):
        formas_ok &= conjunto(base, c, "<") == sp.Interval.open(base**c, sp.oo)    # u > b^c (dominio incluido)
        formas_ok &= conjunto(base, c, ">") == sp.Interval.open(0, base**c)        # 0 < u < b^c
V.ok(formas_ok,
     "formas con c: b > 1: «<» ⇔ 0 < u < b^c y «>» ⇔ u > b^c; 0 < b < 1: «<» ⇔ u > b^c y «>» ⇔ 0 < u < b^c "
     "(bases 2, 3, 5/2, 1/2, 1/3, 2/5; c = -1, 0, 2)",
     en=[("herramienta", "y también \\M{\\log_b u > c \\iff u > b^c}"),
         ("herramienta", "\\newline y \\M{\\log_b u > c \\iff 0 < u < b^c}")])

# b^c > 0 para toda base positiva: «u > b^c» queda dentro del dominio u > 0
V.ok(all(b_**c_ > 0 for b_ in (sp.Integer(2), sp.Integer(3), sp.Rational(1, 2), sp.Rational(2, 5)) for c_ in (-3, -1, 0, 2)),
     "b^c > 0: la cota inferior u > b^c cumple el dominio u > 0",
     en=[("herramienta", "Con $v = b^c > 0$: \\M{\\log_b u < c \\iff u > b^c}")])

# Logaritmos anidados con bases > 1 (composición pura): cada paso es log_b X > c, es decir, X > b^c > 0 para todo c real,
# de modo que la cota ya queda dentro del dominio X > 0 (incluso con c negativo)
V.ok(all(sp.Interval.open(b_**c_, sp.oo).is_subset(sp.Interval.open(0, sp.oo)) and b_**c_ > 0
         and sp.solve_univariate_inequality(sp.log(x, b_) > c_, x, relational=False) == sp.Interval.open(b_**c_, sp.oo)
         for b_ in (sp.Integer(2), sp.Integer(3), sp.Rational(5, 2)) for c_ in (-3, -1, 0, 1, 2, 9)),
     "composición pura con bases > 1: log_b X > c equivale a X > b^c > 0 para todo c real (también c < 0), que ya cumple X > 0")

# Contraejemplo de la hipótesis «composición pura»: en log_2(1 - log_3 x) la condición exterior, despejada sin dominio,
# solo da la cota x < 3 y no implica x > 0; el dominio interior se escribe aparte
yv = sp.Symbol("y", real=True)                                    # y = log_3 x como variable libre
cota_y = sp.solve_univariate_inequality(1 - yv > 0, yv, relational=False)                  # 1 - y > 0  <=>  y < 1
cota_x = sp.solve_univariate_inequality(3 ** yv < 3, yv, relational=False)                 # al exponenciar: 3^y < 3 <=> y < 1
cota = sp.Interval.open(-sp.oo, 3)                                                         # cota despejada: x < 3
dominio = sp.Interval.open(0, sp.oo)                                                       # dominio interior: x > 0
V.ok(cota_y == sp.Interval.open(-sp.oo, 1) and cota_x == cota_y
     and sp.Integer(-1) in cota and sp.Integer(-1) not in dominio and sp.im(sp.N(sp.log(-1, 3))) != 0
     and not cota.is_subset(dominio) and cota.intersect(dominio) == sp.Interval.open(0, 3)
     and sp.solve_univariate_inequality(1 - sp.log(x, 3) > 0, x, relational=False) == sp.Interval.open(0, 3),
     "contraejemplo: en log_2(1 - log_3 x), 1 - y > 0 con y = log_3 x da y < 1 y la cota x < 3, que admite x = -1 "
     "(donde log_3 x no es real); con el dominio x > 0 la solución es 0 < x < 3")

# 0 < b < 1: ln b < 0, estrictamente decreciente
V.ok(sp.log(sp.Rational(1, 2)) < 0 and sp.diff(sp.log(x, sp.Rational(1, 2)), x).subs(x, 3) < 0,
     "si 0 < b < 1 entonces ln b < 0 y (log_b x)' < 0 en (0, +∞): estrictamente decreciente",
     en=("herramienta", "Si $0 < b < 1$, entonces $\\ln b < 0$"))

V.ok(sp.solve_univariate_inequality(sp.log(x, sp.Rational(1, 2)) < sp.log(5, sp.Rational(1, 2)), x, relational=False)
     == sp.Interval.open(5, sp.oo)
     and sp.solve_univariate_inequality(sp.log(x, sp.Rational(1, 2)) < -2, x, relational=False)
     == sp.Interval.open(4, sp.oo),
     "para 0 < b < 1: log_b u < log_b v ⇔ u > v > 0 y log_b u < c ⇔ u > b^c",
     en=("herramienta", "Para $u, v > 0$: \\M{\\log_b u < \\log_b v \\iff u > v}"))
V.ok(sp.solve_univariate_inequality(sp.log(x, sp.Rational(1, 3)) > -1, x, relational=False) == sp.Interval.open(0, 3),
     "para 0 < b < 1: log_b u > c ⇔ 0 < u < b^c (b = 1/3, c = -1: 0 < u < 3)")

# 2. Figura lateral (figuras/herramienta.tex): ventana x ∈ [-0.5, 4.5], y ∈ [-2.4, 2.4]
f_inc = sp.log(x, 2)
f_dec = sp.log(x, sp.Rational(1, 2))
V.ok(sp.simplify(f_dec + f_inc) == 0, "figura: log_{1/2} x = -log_2 x")
V.ok(f_inc.subs(x, 1) == 0 and f_dec.subs(x, 1) == 0, "figura: ambas curvas pasan por (1, 0)")
V.ok(f_inc.subs(x, 2) == 1 and f_dec.subs(x, 2) == -1, "figura: puntos de guía (2, 1) y (2, -1)")
y_min_plot = float(sp.N(f_inc.subs(x, sp.Rational(1, 5))))
y_max_plot = float(sp.N(f_inc.subs(x, sp.Rational(43, 10))))
V.ok(-2.4 < y_min_plot < 0 and 0 < y_max_plot < 2.4,
     f"figura: en domain=0.2:4.3, y recorre [{y_min_plot:.2f}, {y_max_plot:.2f}] ⊂ [-2.4, 2.4]")

# 3. «Cuándo no sirve»:
#    a) log_x(2x - 1) > 1 exige separar x > 1 (2x - 1 > x ⇒ x > 1) y 0 < x < 1 (0 < 2x - 1 < x ⇒ 1/2 < x < 1)
V.ok(sp.log(2 * 2 - 1, 2) > 1 and sp.log(2 * sp.Rational(3, 4) - 1, sp.Rational(3, 4)) > 1
     and not (sp.log(2 * sp.Rational(3, 4) - 1, sp.Rational(3, 4)) < 1),
     "cuándo no sirve: log_x(2x - 1) > 1 tiene soluciones tanto en x > 1 (p. ej. x = 2) como en 1/2 < x < 1 (p. ej. x = 3/4)")
#    b) g(x) = log_2 x + x - 3 es estrictamente creciente en x > 0 y se anula en x = 2
g = sp.log(x, 2) + x - 3
V.ok(g.subs(x, 2) == 0 and sp.simplify(sp.diff(g, x) - (1 + 1 / (x * sp.log(2)))) == 0,
     "cuándo no sirve: g(x) = log_2 x + x - 3 se anula en x = 2 y g'(x) > 0 en x > 0 (solución de log_2 x < 3 - x es 0 < x < 2)")
V.ok(all(g.subs(x, p_) < 0 for p_ in (sp.Rational(1, 10), 1, sp.Rational(19, 10)))
     and all(g.subs(x, p_) > 0 for p_ in (sp.Rational(21, 10), 3, 10)),
     "cuándo no sirve: g < 0 en 0 < x < 2 y g > 0 en x > 2 (puntos de prueba), de acuerdo con la monotonía")

# Remisiones de «Cuándo sirve»: cada oficial citado tiene la estructura que se le atribuye
r_csv = {r_["id"]: r_ for r_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
n_log = lambda i: r_csv[i]["enunciado"].count("\\log")
V.ok(n_log("B2008-1-3") == 1                                              # un solo logaritmo, base fija
     and "\\log_2 x + \\log_2 (x - 2)" in r_csv["B2014-1-4"]["enunciado"]   # log A + log B
     and n_log("B2015-1-4") == 5,                                         # cinco logaritmos anidados
     "citas: B2008-1-3 (un logaritmo), B2014-1-4 (suma de logaritmos) y B2015-1-4 (cinco anidados) tienen la estructura citada")

V.fin()
