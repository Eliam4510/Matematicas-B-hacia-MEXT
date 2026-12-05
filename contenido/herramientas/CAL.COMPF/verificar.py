"""Verificación de la Herramienta «Comparación de funciones por sus derivadas» (CAL.COMPF).

Comprueba la demostración por teorema del valor medio (casos x > a, x < a y F' < 0),
las curvas y monotonicidades de figuras/herramienta.tex, y el contraejemplo discontinuo
H(x) = -1/x de «Cuándo no sirve».

Uso:  python contenido/herramientas/CAL.COMPF/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, c = V.simbolos("x a c")
R = sp.Rational

# =============================================================================================
# 1. Demostración (casos x > a, x < a, F' < 0 y ejemplo iterado)
# =============================================================================================
# Verificamos el mecanismo del TVM sobre F_test(x) = e^x - 1 - x (anclada en a = 0, F'' > 0)
# y sobre G_test(x) = e^x - 1 (anclada en a = 0, G' > 0 en todo R)
G_test = sp.exp(x) - 1
dG = sp.diff(G_test, x)
# Para x > 0: G(x) - G(0) = G'(c)(x - 0) > 0; para x < 0: G(0) - G(x) = G'(c)(0 - x) > 0 => G(x) < G(0)
V.ok(G_test.subs(x, 0) == 0 and dG == sp.exp(x) and G_test.subs(x, 1) > 0 and G_test.subs(x, -1) < 0,
     "TVM con F' > 0 (ej. e^x - 1 en a = 0): F(x) > F(0) en x > 0 y F(x) < F(0) en x < 0",
     en=[("herramienta", "Caso $x > a$ (con $x \\in I$)"),
         ("herramienta", "Como $F^{\\prime}(c) > 0$ y $x - a > 0$"),
         ("herramienta", "Caso $x < a$ (con $x \\in I$)"),
         ("herramienta", "Como $F^{\\prime}(c) > 0$ y $a - x > 0$")])
# Caso -F e iteración con F'' (ej. F(x) = e^x - 1 - x: F(0) = F'(0) = 0, F''(x) = e^x > 0)
F_it = sp.exp(x) - 1 - x
V.ok(sp.diff(-G_test, x) == -sp.exp(x) and G_test.subs(x, 1) > 0 and (-G_test).subs(x, 1) < 0,
     "caso F' < 0: aplicar lo anterior a -F invierte las desigualdades",
     en=("herramienta", "El caso $F^{\\prime} < 0$ se sigue aplicando"))
dF_it = sp.diff(F_it, x)
V.ok(F_it.subs(x, 0) == 0 and dF_it.subs(x, 0) == 0 and sp.diff(F_it, x, 2) == sp.exp(x)
     and dF_it.subs(x, -1) < 0 and dF_it.subs(x, 1) > 0
     and F_it.subs(x, -1) > 0 and F_it.subs(x, 1) > 0,
     "variante de segundo orden: con F(0) = F'(0) = 0 y F'' > 0, F' < 0 a la izquierda, F' > 0 a la derecha y F > F(0) a ambos lados",
     en=[("herramienta", "Variante de segundo orden: el resultado aplicado a"),
         ("herramienta", "Para $x \\neq a$, el teorema del valor medio da $c$ entre")])
# Sin F'(a) = 0 la iteración no fija el signo: F(x) = e^x - 1 - 2x, F(0) = 0, F'' > 0, F'(0) = -1, F(1/2) < 0
F_ce = sp.exp(x) - 1 - 2 * x
V.ok(F_ce.subs(x, 0) == 0 and sp.diff(F_ce, x).subs(x, 0) == -1 and F_ce.subs(x, R(1, 2)) < 0,
     "contraejemplo: sin F'(a) = 0 (e^x - 1 - 2x) la iteración no da F > F(a); de ahí la hipótesis F'(a) = 0")

# La variante sustituye (no se suma a) la hipótesis F' > 0: con a interior, F'(a) = 0 y F'' > 0 fuerzan F' < 0 a la izquierda.
# Contraejemplo: F(x) = x² en a = 0 cumple las hipótesis de la variante y F > F(0) para x != 0, pero F' no es > 0 en x < 0
F_inc = x**2
V.ok(F_inc.subs(x, 0) == 0 and sp.diff(F_inc, x).subs(x, 0) == 0 and sp.diff(F_inc, x, 2) == 2
     and sp.diff(F_inc, x).subs(x, -1) < 0 and sp.diff(F_inc, x).subs(x, 1) > 0
     and F_inc.subs(x, -1) > 0 and F_inc.subs(x, 1) > 0,
     "variante: x² en a = 0 tiene F'(0) = 0 y F'' > 0, F' < 0 en x < 0 (incompatible con F' > 0) y aun así F > F(0) a ambos lados")

# Caso F' = 0 en el interior: F constante (renglón del caso F' < 0 y ejemplo de «Cuándo sirve»)
F_cte = sp.atan(x) + sp.atan(1 / x)
V.ok(sp.simplify(sp.diff(F_cte, x)) == 0 and sp.simplify(F_cte.subs(x, 1)) == sp.pi / 2
     and abs(float(F_cte.subs(x, 3) - sp.pi / 2)) < 1e-12 and sp.diff(-G_test, x) == -sp.exp(x),
     "caso F' = 0: arctan x + arctan(1/x) tiene derivada nula en x > 0 y vale pi/2 (constante); el caso F' < 0 sale de -F")

# =============================================================================================
# 1b. Ejemplos de «Cuándo sirve» y variante de segundo orden (cosh)
# =============================================================================================
# Ejemplo 1: F = x - arctan x, F(0) = 0, F' = x²/(1 + x²) > 0 en x != 0  =>  arctan x < x (x > 0) y > x (x < 0)
F_at = x - sp.atan(x)
V.ok(F_at.subs(x, 0) == 0 and sp.simplify(sp.diff(F_at, x) - x**2 / (1 + x**2)) == 0
     and all(float(sp.diff(F_at, x).subs(x, z)) > 0 for z in (-5, -1, -R(1, 10), R(1, 10), 1, 5))
     and all(float(sp.atan(z)) < float(z) for z in (R(1, 10), 1, 5))
     and all(float(sp.atan(z)) > float(z) for z in (-5, -1, -R(1, 10))),
     "ejemplo arctan: F = x - arctan x, F(0) = 0, F' = x²/(1+x²) > 0 en x != 0; arctan x < x si x > 0 y > x si x < 0")
# Ejemplo 2 (variante de segundo orden): F = cosh x - 1 - x²/2, F(0) = F'(0) = 0, F'' = cosh x - 1 > 0 en x != 0
F_ch = sp.cosh(x) - 1 - x**2 / 2
dF_ch, d2F_ch = sp.diff(F_ch, x), sp.diff(F_ch, x, 2)
_zs = (-4, -2, -1, -R(1, 10), R(1, 10), 1, 2, 4)
V.ok(F_ch.subs(x, 0) == 0 and dF_ch.subs(x, 0) == 0 and sp.simplify(d2F_ch - (sp.cosh(x) - 1)) == 0
     and all(float(d2F_ch.subs(x, z)) > 0 for z in _zs)
     and all(float(dF_ch.subs(x, z)) < 0 for z in _zs if z < 0)
     and all(float(dF_ch.subs(x, z)) > 0 for z in _zs if z > 0)
     and all(float(F_ch.subs(x, z)) > 0 for z in _zs),
     "ejemplo cosh: F(0) = F'(0) = 0, F'' = cosh x - 1 > 0 en x != 0; F' < 0 (x < 0), F' > 0 (x > 0) y cosh x > 1 + x²/2")

# Remisiones de «Cuándo sirve» contra datos/problemas.csv: orden de los incisos de B2019-3 y constante de B2018-3
_probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_e19 = _probs["B2019-3"]["enunciado"]
_e18 = _probs["B2018-3"]["enunciado"]
V.ok(_e19.index(r"arrange \(f'(x)\)") < _e19.index(r"arrange \(f(x)\)")
     and "x < 0" in _e19 and r"(3) The function \(f(x) + g(x)\) is a constant" in _e18
     and sp.simplify(sp.diff(sp.atan(x) + sp.atan(1 / x), x)) == 0,
     "«Cuándo sirve»: B2019-3 pide ordenar primero las derivadas (1) y luego las funciones (2); B2018-3 (3) es una constante de derivada nula")

# =============================================================================================
# 2. Figura (figuras/herramienta.tex): F(x) y G(x) en [0.25, 2.85], punto común (1.5, 1.6)
# =============================================================================================
a_fig = R(3, 2)
y_fig = R(8, 5)
F_fig = y_fig + R(92, 100) * (x - a_fig) + R(14, 100) * (x - a_fig)**2
G_fig = y_fig - R(65, 100) * (x - a_fig) + R(8, 100) * (x - a_fig)**2
dF_fig = sp.diff(F_fig, x)
dG_fig = sp.diff(G_fig, x)
pts_dom = [R(1, 4), R(3, 4), a_fig, R(9, 4), R(14, 5)]
V.ok(F_fig.subs(x, a_fig) == y_fig and G_fig.subs(x, a_fig) == y_fig,
     "figura: F y G pasan por el mismo punto (a, F(a)) = (1.5, 1.6)")
V.ok(all(dF_fig.subs(x, p) > 0 for p in pts_dom) and all(dG_fig.subs(x, p) < 0 for p in pts_dom),
     "figura: F'(x) > 0 y G'(x) < 0 en todo el dominio [0.25, 2.80]")
V.ok(F_fig.subs(x, R(1, 4)) < y_fig < F_fig.subs(x, R(14, 5))
     and G_fig.subs(x, R(1, 4)) > y_fig > G_fig.subs(x, R(14, 5)),
     "figura: F < F(a) en x < a y F > F(a) en x > a (opuesto para G)")
V.ok(all(-R(2, 10) < F_fig.subs(x, p) < R(345, 100) and -R(2, 10) < G_fig.subs(x, p) < R(345, 100) for p in pts_dom),
     "figura: ambas curvas caben íntegras en la ventana [-0.2, 3.1] × [-0.2, 3.45]")

# =============================================================================================
# 3. «Cuándo no sirve»: contraejemplo discontinuo H(x) = -1/x
# =============================================================================================
H = -1 / x
V.ok(sp.diff(H, x) == 1 / x**2 and H.subs(x, -1) == 1 and H.subs(x, 1) == -1 and H.subs(x, -1) > H.subs(x, 1),
     "cuándo no sirve: H(x) = -1/x tiene H'(x) = 1/x² > 0 en x ≠ 0, pero H(-1) = 1 > -1 = H(1)")

V.fin()
