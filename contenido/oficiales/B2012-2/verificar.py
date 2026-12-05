"""Verificación de MEXT 2012 · Sección 2 (B2012-2).

Comprueba la recta tangente a y = e^{-x}, la positividad de los cortes para a > -1,
la función S(a), el signo de S'(a) en todo (-1, oo), el máximo global 2/e en a = 1,
la figura lateral, la discusión, la trampa y las tres prácticas.

Uso:  python contenido/oficiales/B2012-2/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, u, t = V.simbolos("x a u t")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = sp.exp(-x)
fp = sp.diff(f, x)
V.ok(fp == -sp.exp(-x) and fp.subs(x, a) == -sp.exp(-a),
     "f(x) = e^{-x}, f'(x) = −e^{-x}, f'(a) = −e^{-a}",
     en=("solucion", "pendiente de la tangente en $x = a$"))
tang = sp.factor(fp.subs(x, a) * (x - a) + f.subs(x, a))
V.ok(sp.simplify(tang - sp.exp(-a) * (a + 1 - x)) == 0,
     "tangente en P(a, e^{-a}): y = e^{-a}(a + 1 − x)",
     en=[("solucion", "\\Ini[Tangente en $\\mathrm{P}$:]{y}"),
         ("solucion", "\\Sig{= e^{-a}(a + 1 - x)}")])
V.confirmar("solucion", "y", sp.exp(-a) * (a + 1 - x))

x0 = sp.solve(sp.Eq(tang, 0), x)[0]
y0 = tang.subs(x, 0)
V.ok(sp.simplify(x0 - (a + 1)) == 0 and sp.simplify(y0 - (a + 1) * sp.exp(-a)) == 0,
     "cortes con los ejes: x₀ = a + 1 y y₀ = (a + 1)e^{-a}",
     en=[("solucion", "Corte con el eje $x$ ($y = 0$)"),
         ("solucion", "Corte con el eje $y$ ($x = 0$)")])
V.confirmar("solucion", "x_0", x0)
V.confirmar("solucion", "y_0", y0)

# Positividad de ambos cortes para a > -1
a_pos = sp.Symbol("a_pos", real=True, positive=True)  # representa a + 1 > 0
V.ok(all((a + 1).subs(a, av) > 0 and ((a + 1) * sp.exp(-a)).subs(a, av) > 0 for av in [R(-9, 10), 0, 1, 5])
     and sp.simplify(a_pos * sp.exp(-(a_pos - 1))).is_positive is True,
     "para a > −1, a + 1 > 0 y (a + 1)e^{-a} > 0: ambos cortes son positivos",
     en=("solucion", "Como $a > -1$ y $e^{-a} > 0$"))

S = sp.simplify(R(1, 2) * x0 * y0)
V.igual(S, R(1, 2) * (a + 1)**2 * sp.exp(-a), "S(a) = (1/2)(a + 1)² e^{-a}",
        en=("solucion", "\\Ini[Área del triángulo:]{S(a)}"))
V.confirmar("solucion", "S", sp.Lambda(a, S))

Sp = sp.factor(sp.diff(S, a))
V.ok(sp.simplify(Sp - R(1, 2) * (a + 1) * (1 - a) * sp.exp(-a)) == 0 and sp.diff(sp.exp(-a), a) == -sp.exp(-a),
     "S'(a) = (1/2)(a + 1)(1 − a)e^{-a} usando d/da(e^{-a}) = −e^{-a}",
     en=("solucion", "regla del producto y $(e^{-a})' = -e^{-a}$"))
crits = [r for r in sp.solve(Sp, a) if r > -1]
V.ok(crits == [1], "único punto crítico en (−1, ∞): a = 1")
# Signo de S'(a) en todo (-1, oo)
V.ok(all(Sp.subs(a, av) > 0 for av in [R(-9, 10), R(-1, 2), 0, R(9, 10)])
     and Sp.subs(a, 1) == 0
     and all(Sp.subs(a, av) < 0 for av in [R(11, 10), 2, 5, 20]),
     "en (−1, ∞): S'(a) > 0 en (−1, 1), S'(1) = 0, S'(a) < 0 en (1, ∞) ⇒ máximo global en a = 1",
     en=[("solucion", "En $(-1, \\infty)$ se cumple"),
         ("solucion", "Si $-1 < a < 1$: $S'(a) > 0$"),
         ("solucion", "único máximo global en $(-1, \\infty)$ en $a = 1$")])

Smax = sp.simplify(S.subs(a, 1))
V.igual(Smax, 2 / sp.E, "máximo global: S(1) = 2/e")
V.clave([S, Smax])

# Enunciado fiel (el CSV lleva etiquetas (1) y (2) que aquí van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_txt = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_txt, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV carácter a carácter (con etiquetas (1)-(2) y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d+)\}", _en))) == 2 and len(re.findall(r"\\cnum\{(\d+)\}", _en_txt)) == 2,
     "enunciado y traducción: 2 casillas ① y ② en el orden de la clave")

# Figura lateral (figuras/solucion.tex): ventana x ∈ [-0.55, 2.75], y ∈ [-0.30, 1.55]
tang1 = tang.subs(a, 1)
V.ok(sp.simplify(tang1 - (2 - x) / sp.E) == 0
     and tang1.subs(x, 0) == 2 / sp.E and tang1.subs(x, 2) == 0
     and abs(float(2 / sp.E) - 0.735759) < 1e-5
     and abs(float(1 / sp.E) - 0.367879) < 1e-5
     and abs(float(-sp.log(R(155, 100))) - (-0.438255)) < 1e-3,
     "figura: curva e^{-x}, tangente (2 − x)/e en P(1, 1/e) con cortes (2, 0) y (0, 2/e), todo en la ventana")
V.ok(sp.integrate(tang1, (x, 0, 2)) == 2 / sp.E,
     "figura: el área del triángulo rosa bajo la tangente en [0, 2] es 2/e")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(S.subs(a, -1) == 0 and sp.limit(S, a, -sp.oo) == sp.oo and all(Sp.subs(a, av) < 0 for av in [-5, -2]),
     "discusión: en a = −1 da S(−1) = 0 y para a → −∞, S(a) → +∞ (sin máximo global en ℝ)")
V.ok((R(2 + 0, 2), (0 + 2 / sp.E) / 2) == (1, 1 / sp.E),
     "discusión: P(1, 1/e) es el punto medio de A(2, 0) y B(0, 2/e)")
# Método directo (derivada logarítmica)
lnS = 2 * sp.log(a + 1) - a - sp.log(2)
a_ = sp.Symbol("a_", positive=True)  # a + 1 > 0
V.ok(sp.simplify(sp.expand_log(sp.log(S.subs(a, a_ - 1)), force=True) - lnS.subs(a, a_ - 1)) == 0
     and all(S.subs(a, av) > 0 for av in [R(-9, 10), 0, 1, 5]),
     "método directo: S > 0 en (−1, ∞) y ln S = 2 ln(a + 1) − a − ln 2",
     en=("solucion", "\\ln S = 2\\ln(a + 1) - a - \\ln 2"))
dlnS = sp.diff(lnS, a)
V.ok(sp.simplify(dlnS - (2 / (a + 1) - 1)) == 0 and sp.simplify(dlnS - (1 - a) / (a + 1)) == 0
     and sp.simplify(Sp / S - dlnS) == 0,
     "método directo: (ln S)′ = S′/S = 2/(a + 1) − 1 = (1 − a)/(a + 1)",
     en=("solucion", "\\dfrac{S'}{S} = \\dfrac{2}{a + 1} - 1"))
V.ok(all(dlnS.subs(a, av) > 0 for av in [R(-9, 10), 0, R(9, 10)]) and dlnS.subs(a, 1) == 0
     and all(dlnS.subs(a, av) < 0 for av in [R(11, 10), 2, 5]),
     "método directo: S′ tiene el signo de 1 − a en (−1, ∞) (S > 0, a + 1 > 0)",
     en=("solucion", "$S'$ tiene el signo de $1 - a$"))
V.ok(sp.simplify(S.subs(a, 1) - 2 / sp.E) == 0,
     "método directo: máximo global en a = 1, S(1) = 2/e",
     en=("solucion", "máximo global en $a = 1$, $S(1) = 2/e$"))

# Discusión, «Propiedad geométrica del óptimo»: caso general (f′ < 0, f″ ≠ 0, y₀ ≠ 0)
ff = sp.Function("ff")
fa_, fp_, fpp_ = ff(a), sp.diff(ff(x), x).subs(x, a), sp.diff(ff(x), x, 2).subs(x, a)
x0g_ = a - fa_ / fp_
y0g_ = fa_ - a * fp_
Sg_ = x0g_ * y0g_ / 2
V.ok(sp.simplify(Sg_ + y0g_**2 / (2 * fp_)) == 0
     and sp.simplify(sp.diff(y0g_, a) + a * fpp_) == 0
     and sp.simplify(sp.diff(-y0g_**2 / (2 * fp_), a) - y0g_ * fpp_ * (fa_ + a * fp_) / (2 * fp_**2)) == 0
     and sp.simplify((x0g_ - 2 * a) + (fa_ + a * fp_) / fp_) == 0,
     "discusión: con S = ½x₀y₀ = −y₀²/(2f′), y₀′ = −a f″ y S′ = y₀ f″ [f + a f′]/(2f′²); y x₀ = 2a ⇔ f + a f′ = 0 (f′ ≠ 0)")
V.ok(sp.simplify(sp.diff(S.subs(a, a), a) - (y0 * sp.diff(sp.exp(-x), x, 2).subs(x, a) * (sp.exp(-a) + a * sp.diff(sp.exp(-x), x).subs(x, a)) / (2 * sp.diff(sp.exp(-x), x).subs(x, a)**2))) == 0
     and sp.simplify(sp.exp(-a) + a * fp.subs(x, a) - sp.exp(-a) * (1 - a)) == 0
     and sp.solve(sp.Eq(x0, 2 * a), a) == [1],
     "discusión: para f = e^{-x}, f + a f′ = e^{-a}(1 − a) y x₀ = 2a ⇔ a = 1")

# Trampa y comprobación
S_err = R(1, 2) * 2 * (a + 1) * sp.exp(-a) + R(1, 2) * (a + 1)**2 * sp.exp(-a)
V.ok(sp.simplify(S_err - R(1, 2) * (a + 1) * (a + 3) * sp.exp(-a)) == 0
     and all(S_err.subs(a, av) > 0 for av in [R(-1, 2), 0, 1, 5]),
     "Trampa: sin el signo menos de (e^{-a})', S'_err = (1/2)(a + 1)(a + 3)e^{-a} > 0 en (−1, ∞)")
V.ok(sp.limit(S, a, sp.oo) == 0 and all(S.subs(a, av) > 0 for av in [R(-1, 2), 0, 1, 5, 20])
     and all(S_err.subs(a, av) > 0 for av in [R(-1, 2), 0, 1, 5, 20]),
     "Trampa, comprobación: con S′_err > 0 en (−1, ∞), S sería creciente y positiva, pero S(a) → 0 cuando a → ∞")
V.ok(sp.simplify(2 * S.subs(a, 1) - 4 / sp.E) == 0 and sp.simplify(2 * S - (a + 1)**2 * sp.exp(-a)) == 0,
     "Trampa, «Dónde está el error»: sin el factor 1/2 se obtiene (a + 1)²e^{-a} y, en a = 1, 4/e en lugar de 2/e")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
# §4.5: ninguna práctica da la respuesta de un oficial. Se compara con la clave de los 125 oficiales (no solo con las del
# sub-tema): respuesta completa (todas las casillas, en cualquier orden) y, aparte, cada valor final no trivial.
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def _casillas(id_):
    return [c.strip() for c in r_csv[id_]["clave"].split(" | ") if c.strip()]


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide con los valores dados (misma cantidad de casillas, cualquier orden)."""
    res = []
    for id_ in r_csv:
        partes = _casillas(id_)
        if len(partes) != len(valores):
            continue
        restantes = list(partes)
        for v in valores:
            for o in restantes:
                if V._coincide(v, o):
                    restantes.remove(o)
                    break
        if not restantes:
            res.append(id_)
    return res


def oficiales_con_casilla(valor):
    """Oficiales con una clave de una sola casilla igual a este valor."""
    return [id_ for id_ in r_csv if len(_casillas(id_)) == 1 and V._coincide(valor, _casillas(id_)[0])]

# Gemela: y = e^{-2x}, a > -1/2
fg = sp.exp(-2 * x)
tg = sp.factor(sp.diff(fg, x).subs(x, a) * (x - a) + fg.subs(x, a))
V.confirmar("respuestas", "y", sp.exp(-2 * a) * (2 * a + 1 - 2 * x))
x0g = sp.solve(sp.Eq(tg, 0), x)[0]
y0g = tg.subs(x, 0)
V.confirmar("respuestas", "x_0", x0g)
V.confirmar("respuestas", "y_0", y0g)
V.ok(sp.simplify(x0g - (2 * a + 1) / 2) == 0 and sp.simplify(y0g - (2 * a + 1) * sp.exp(-2 * a)) == 0
     and all(x0g.subs(a, av) > 0 and y0g.subs(a, av) > 0 for av in [R(-1, 4), 0, R(1, 2), 2]),
     "gemela: cortes x₀ = (2a + 1)/2 > 0 y y₀ = (2a + 1)e^{-2a} > 0 para a > −1/2",
     en=("respuestas", "Cortes: $x_0 = \\dfrac{2a + 1}{2} > 0$"))
Sg = sp.simplify(R(1, 2) * x0g * y0g)
V.confirmar("respuestas", "S", sp.Lambda(a, Sg))
Sgp = sp.factor(sp.diff(Sg, a))
V.ok(sp.simplify(Sgp - R(1, 2) * (2 * a + 1) * (1 - 2 * a) * sp.exp(-2 * a)) == 0
     and all(Sgp.subs(a, av) > 0 for av in [R(-1, 4), 0, R(1, 4)])
     and Sgp.subs(a, R(1, 2)) == 0
     and all(Sgp.subs(a, av) < 0 for av in [1, 3]),
     "gemela: S'(a) = (1/2)(2a + 1)(1 − 2a)e^{-2a}, máximo global único en a = 1/2",
     en=[("respuestas", "factor común $\\frac{1}{2}(2a + 1)e^{-2a} > 0$"),
         ("respuestas", "En $(-1/2, \\infty)$, $S'(a) > 0$"),
         ("respuestas", "Máximo global único en $a = \\dfrac{1}{2}$")])
Sgmax = sp.simplify(Sg.subs(a, R(1, 2)))
V.ok(Sgmax == 1 / sp.E and Sg != S,
     "gemela: S_max = 1/e y S(a) = (2a + 1)²e^{-2a}/4 (la del oficial es (a + 1)²e^{-a}/2)")
V.ok(sp.simplify(R(1, 2) * (2 * a + 1) * (2 * a + 1) * sp.exp(-2 * a)).subs(a, R(1, 2)) == 2 / sp.E,
     "gemela, «Si se obtuvo 2/e»: proviene de omitir el 1/2 en x₀ = (2a + 1)/2")

V.ok(sp.solve(sp.Eq(x0g, 2 * a), a) == [R(1, 2)]
     and sp.simplify(Sgp.subs(a, R(1, 2))) == 0
     and sp.diff(fg, x, 2).subs(x, a) != 0 and sp.diff(fg, x).subs(x, a) < 0,
     "gemela, comprobación: f′ < 0, f″ ≠ 0 y x₀ = 2a ⇔ (2a + 1)/2 = 2a ⇔ a = 1/2 (punto medio entre los cortes)",
     en=("respuestas", "Comprobación: $x_0 = 2a \\iff \\dfrac{2a + 1}{2} = 2a"))

# Variación: y = 3 - x^2, a > 0
fv = 3 - x**2
tv = sp.expand(sp.diff(fv, x).subs(x, a) * (x - a) + fv.subs(x, a))
V.confirmar("respuestas", "y", tv)
x0v = sp.solve(sp.Eq(tv, 0), x)[0]
y0v = tv.subs(x, 0)
V.confirmar("respuestas", "x_0", x0v)
V.confirmar("respuestas", "y_0", y0v)
V.ok(sp.simplify(x0v - (3 + a**2) / (2 * a)) == 0 and sp.simplify(y0v - (3 + a**2)) == 0
     and all(x0v.subs(a, av) > 0 and y0v.subs(a, av) > 0 for av in [R(1, 2), 1, 2]),
     "variación: cortes x₀ = (3 + a²)/(2a) > 0 y y₀ = 3 + a² > 0 para a > 0",
     en=("respuestas", "Cortes: $x_0 = \\dfrac{3 + a^2}{2a} > 0$"))
Sv = sp.simplify(R(1, 2) * x0v * y0v)
V.confirmar("respuestas", "S", sp.Lambda(a, Sv))
Svp = sp.factor(sp.diff(Sv, a))
V.ok(sp.simplify(Svp - 3 * (a**2 + 3) * (a + 1) * (a - 1) / (4 * a**2)) == 0
     and all(Svp.subs(a, av) < 0 for av in [R(1, 4), R(1, 2), R(9, 10)])
     and Svp.subs(a, 1) == 0
     and all(Svp.subs(a, av) > 0 for av in [R(11, 10), 2, 5]),
     "variación: S'(a) = 3(a² + 3)(a + 1)(a − 1)/(4a²), mínimo global único en a = 1",
     en=[("respuestas", "denominador común $4a^2 > 0$"),
         ("respuestas", "Para $a > 0$, $\\dfrac{3(a^2 + 3)(a + 1)}{4a^2} > 0$"),
         ("respuestas", "Mínimo global único en $a = 1$")])
Svmin = sp.simplify(Sv.subs(a, 1))
V.ok(Svmin == 4,
     "variación: mínimo global 4 en a = 1")
V.ok(fv.subs(x, sp.sqrt(3)) == 0 and sp.simplify(Sv.subs(a, sp.sqrt(3)) - 3 * sp.sqrt(3)) == 0
     and abs(float(3 * sp.sqrt(3)) - 5.20) < 0.01 and 3 * sp.sqrt(3) > 4,
     "variación, «Si se obtuvo a = √3»: S(√3) = 3√3 ≈ 5.20 > 4")

V.ok([r for r in sp.solve(sp.Eq(x0v, 2 * a), a) if r > 0] == [1] and sp.diff(fv, x, 2) == -2
     and sp.simplify(sp.diff(fv, x).subs(x, a) + 2 * a) == 0 and y0v != 0,
     "variación, comprobación: f′ = −2a < 0, f″ = −2 ≠ 0, y₀ ≠ 0 y x₀ = 2a ⇔ (3 + a²)/(2a) = 2a ⇔ a = 1 (a > 0)",
     en=("respuestas", "Comprobación: $x_0 = 2a \\iff \\dfrac{3 + a^2}{2a} = 2a"))

# Transferencia: segmento de la tangente a y = 1/x² entre los ejes, a > 0
f_t = x**-2
tg_t = sp.expand(sp.diff(f_t, x).subs(x, a) * (x - a) + f_t.subs(x, a))
V.confirmar("respuestas", "y", tg_t)
x0t = sp.solve(sp.Eq(tg_t, 0), x)[0]
y0t = tg_t.subs(x, 0)
V.confirmar("respuestas", "x_0", x0t)
V.confirmar("respuestas", "y_0", y0t)
V.ok(sp.simplify(tg_t - (-2 * x / a**3 + 3 / a**2)) == 0
     and sp.simplify(x0t - 3 * a / 2) == 0 and sp.simplify(y0t - 3 / a**2) == 0
     and all(x0t.subs(a, av) > 0 and y0t.subs(a, av) > 0 for av in [R(1, 10), 1, 7]),
     "transferencia: tangente y = −2x/a³ + 3/a², cortes x₀ = 3a/2 > 0 e y₀ = 3/a² > 0 para a > 0",
     en=("respuestas", "Cortes: $x_0 = \\dfrac{3a}{2} > 0$"))
L2 = sp.expand(x0t**2 + y0t**2)
V.confirmar("respuestas", "L2", L2)
L2p = sp.factor(sp.diff(L2, a))
V.ok(sp.simplify(L2 - (9 * a**2 / 4 + 9 / a**4)) == 0
     and sp.simplify(L2p - (9 * a / 2 - 36 / a**5)) == 0
     and sp.simplify(L2p - 9 * (a**6 - 8) / (2 * a**5)) == 0,
     "transferencia: L² = 9a²/4 + 9/a⁴, (L²)′ = 9a/2 − 36/a⁵ = 9(a⁶ − 8)/(2a⁵)",
     en=[("respuestas", "x_0^2 + y_0^2 = \\dfrac{9a^2}{4} + \\dfrac{9}{a^4}"),
         ("respuestas", "\\dfrac{9a}{2} - \\dfrac{36}{a^5}")])
V.ok([r for r in sp.solve(sp.Eq(a**6, 8), a) if r > 0] == [sp.sqrt(2)]
     and all(L2p.subs(a, av) < 0 for av in [R(1, 10), R(1, 2), 1, R(14, 10)])
     and L2p.subs(a, sp.sqrt(2)) == 0
     and all(L2p.subs(a, av) > 0 for av in [R(15, 10), 2, 5, 50]),
     "transferencia: (L²)′ < 0 en (0, √2), = 0 en √2 y > 0 en (√2, ∞): mínimo global único en a = √2",
     en=[("respuestas", "Para $a > 0$: $(L^2)' < 0$ en $(0, \\sqrt{2})$"),
         ("respuestas", "Mínimo global único en $a = \\sqrt{2}$")])
L2min = sp.simplify(L2.subs(a, sp.sqrt(2)))
Lmin = sp.simplify(sp.sqrt(L2min))
V.ok(L2min == R(27, 4) and sp.simplify(Lmin - 3 * sp.sqrt(3) / 2) == 0,
     "transferencia: L²_min = 27/4 y L_min = 3√3/2 en a = √2")
V.ok(abs(float(Lmin) - 2.60) < 0.005 and sp.simplify(sp.sqrt(R(27, 4)) - Lmin) == 0,
     "transferencia: L = √(27/4) = 3√3/2 ≈ 2.60 (y «Si se obtuvo 27/4» es L², no L)",
     en=("respuestas", "y $L = \\frac{3\\sqrt{3}}{2}$"))

# §4.5 contra los 125 oficiales (respuesta completa de cada práctica y control de que la comprobación detecta coincidencias)
V.ok(oficiales_con_clave([S, Smax]) == ["B2012-2"] and oficiales_con_clave([sp.sqrt(2)]) != [],
     "control: la comprobación contra los 125 claves detecta la clave de este oficial (S(a) | 2/e) y la de un oficial de una sola casilla √2")
resp_practicas = {"gemela": [Sg, Sgmax], "variación": [Sv, Svmin, 1], "transferencia": [Lmin, sp.sqrt(2)]}
for nom_p, vals_p in resp_practicas.items():
    V.ok(oficiales_con_clave(vals_p) == [],
         f"{nom_p}: su respuesta completa no coincide con la clave de ninguno de los 125 oficiales ({oficiales_con_clave(vals_p) or 'ninguno'})")
# Valores finales sueltos no triviales (enteros o 1/2 coinciden con muchas claves sin relación): solo √2 aparece como clave de otros oficiales
for nom_v, val_v in [("gemela, 1/e", Sgmax), ("transferencia, 3√3/2", Lmin), ("transferencia, 27/4", R(27, 4))]:
    V.ok(oficiales_con_casilla(val_v) == [], f"{nom_v}: no es la clave de una sola casilla de ningún oficial")
coinc_raiz2 = oficiales_con_casilla(sp.sqrt(2))
V.ok(coinc_raiz2 == ["B2009-1-5"] and r_csv["B2009-1-5"]["subtema_cod"] != "CAL.TANGEN",
     "transferencia: el valor a = √2 coincide numéricamente solo con la clave de B2009-1-5 (otro sub-tema, sin relación de contenido): "
     "la respuesta pedida (L_mín, a) no es la de ningún oficial")

# Citas de «Problemas con el mismo esquema» (Discusión), contra su clave oficial
# B2006-3: la tangente en un punto paramétrico de y = 2x³ y el máximo de tan θ
pp06 = sp.Symbol("pp06", positive=True)
m1, m2 = 6 * pp06**2, sp.Rational(3, 2) * pp06**2
tan06 = sp.simplify((m1 - m2) / (1 + m1 * m2))
V.ok(sp.simplify(tan06 - 9 * pp06**2 / (2 * (9 * pp06**4 + 1))) == 0
     and sp.simplify(tan06.subs(pp06, 1 / sp.sqrt(3)) - R(3, 4)) == 0
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in r_csv["B2006-3"]["clave"] and r_csv["B2006-3"]["clave"].strip().endswith(r"\dfrac{3}{4}"),
     "cita B2006-3: tan θ = 9p²/(2(9p⁴ + 1)) con máximo 3/4 en p = 1/√3 (clave oficial)")
# B2017-2: área S = (b − a)³/6 con a = −b − 1/(2b), en función de b, y su mínimo 4/3 en b = 1/2
bp = sp.Symbol("bp", positive=True)
S17 = ((bp - (-bp - 1 / (2 * bp)))**3 / 6)
c17 = sp.solve(sp.diff(S17, bp), bp)
V.ok(c17 == [R(1, 2)] and sp.simplify(S17.subs(bp, R(1, 2)) - R(4, 3)) == 0
     and r_csv["B2017-2"]["clave"].replace(" ", "").endswith(r"\dfrac{4}{3}|\dfrac{1}{2}"),
     "cita B2017-2: S = (b − a)³/6 con a = −b − 1/(2b) tiene mínimo 4/3 en b = 1/2 (clave oficial)")
# B2010-7: tangente a y = 2 log x por el origen (t = e), normal en P y área S = 2 + 4/e
t10 = sp.Symbol("t10", positive=True)
sol10 = sp.solve(sp.Eq(2 * sp.log(t10), t10 * 2 / t10), t10)
l10 = 2 * x / sp.E
m10 = -sp.E / 2 * (x - sp.E) + 2
x_m = sp.solve(sp.Eq(m10, 0), x)[0]
area10 = sp.integrate(2 * sp.log(x), (x, 1, sp.E)) + (x_m - sp.E) * 2 / 2
V.ok(sol10 == [sp.E] and sp.simplify(m10 - (-sp.E / 2 * x + sp.E**2 / 2 + 2)) == 0
     and sp.simplify(area10 - (2 + 4 / sp.E)) == 0
     and r_csv["B2010-7"]["clave"].replace(" ", "") == "1|2|2|2|2|2|4",
     "cita B2010-7: la tangente a y = 2 log x por el origen toca en t = e, la normal es y = −(e/2)x + e²/2 + 2 y S = 2 + 4/e (clave oficial)")
# B2025-2 (1): tangente a C₁ = log(2x) + 5/2 en x = 1/2: y = 2x + 3/2
C1_ = sp.log(2 * x) + R(5, 2)
l25 = sp.expand(sp.diff(C1_, x).subs(x, R(1, 2)) * (x - R(1, 2)) + C1_.subs(x, R(1, 2)))
V.ok(sp.simplify(l25 - (2 * x + R(3, 2))) == 0 and r_csv["B2025-2"]["clave"].replace(" ", "").startswith(r"2|\dfrac{3}{2}|"),
     "cita B2025-2 (1): la tangente a C₁ en x = 1/2 es y = 2x + 3/2 (clave oficial)")

# =============================================================================================
# 4. Práctica combinada: y = 2^{-x}, tangente con los ejes y máximo del área (LOG.BASE + CAL.TANGEN)
# =============================================================================================
ln2 = sp.log(2)
cb = 1 / ln2                                   # c = 1/ln 2 = log_2 e, el extremo izquierdo del dominio es −c
fb = 2**(-x)
V.ok(sp.simplify(sp.exp(-x * ln2) - fb) == 0 and sp.simplify(sp.diff(fb, x) + ln2 * fb) == 0
     and sp.simplify(sp.diff(sp.exp(-x * ln2), x) - sp.diff(fb, x)) == 0,
     "combinada: 2^{-x} = e^{-x ln 2} y f′(x) = −ln 2 · 2^{-x}")
tb = sp.diff(fb, x).subs(x, a) * (x - a) + fb.subs(x, a)
V.ok(sp.simplify(tb - (-ln2 * 2**(-a) * (x - a) + 2**(-a))) == 0
     and sp.simplify(tb - 2**(-a) * (1 + a * ln2 - x * ln2)) == 0
     and sp.simplify(tb - 2**(-a) * ln2 * (a + cb - x)) == 0
     and sp.simplify(tb.subs(x, a) - 2**(-a)) == 0 and sp.simplify(sp.diff(tb, x) - sp.diff(fb, x).subs(x, a)) == 0,
     "combinada (1): la tangente en P(a, 2^{-a}) es y = 2^{-a}(1 + a ln 2 − x ln 2) = 2^{-a} ln 2 (a + 1/ln 2 − x)",
     en=("respuestas:combinada", r"\Ini[Tangente en $\mathrm{P}$:]{y}{= -\ln 2 \cdot 2^{-a}(x - a) + 2^{-a}}"))
x0b = sp.simplify(sp.solve(sp.Eq(tb, 0), x)[0])
y0b = sp.simplify(tb.subs(x, 0))
V.ok(sp.simplify(x0b - (a + cb)) == 0, "combinada (1): corte con el eje x, x₀ = a + 1/ln 2",
     en=("respuestas:combinada", r"\M{x_0 = a + \dfrac{1}{\ln 2}}"))
V.ok(sp.simplify(y0b - 2**(-a) * (1 + a * ln2)) == 0 and sp.simplify(y0b - 2**(-a) * ln2 * (a + cb)) == 0
     and sp.simplify(y0b - ln2 * 2**(-a) * x0b) == 0,
     "combinada (1): corte con el eje y, y₀ = 2^{-a}(1 + a ln 2) = 2^{-a} ln 2 (a + 1/ln 2)",
     en=("respuestas:combinada", r"\M{y_0 = 2^{-a} \cdot \ln 2 \cdot \left(a + \dfrac{1}{\ln 2}\right)}"))
s_pos = sp.Symbol("s_pos", positive=True)       # a = −c + s con s > 0 equivale a a > −c
V.ok(sp.simplify(x0b.subs(a, -cb + s_pos)) == s_pos
     and sp.simplify(y0b.subs(a, -cb + s_pos) - ln2 * 2**(cb - s_pos) * s_pos) == 0
     and (ln2 * 2**(cb - s_pos) * s_pos).is_positive is True
     and all(x0b.subs(a, av) > 0 and y0b.subs(a, av) > 0 for av in [R(-14, 10), -1, 0, 1, 5])
     and x0b.subs(a, -cb) == 0 and all(x0b.subs(a, av) < 0 for av in [-2, -3]),
     "combinada (1): para a > −1/ln 2, x₀ > 0 e y₀ > 0 (con a = −c + s, x₀ = s); en a = −c, x₀ = 0, y para a < −c, x₀ < 0",
     en=("respuestas:combinada", r"Como $a > -\dfrac{1}{\ln 2}$, se tiene $x_0 > 0$ e $y_0 > 0$"))
Sb = sp.simplify(R(1, 2) * x0b * y0b)
Sform = ln2 / 2 * 2**(-a) * (a + cb)**2
V.ok(sp.simplify(Sb - Sform) == 0 and sp.simplify(R(1, 2) * (a + cb) * 2**(-a) * ln2 * (a + cb) - Sform) == 0,
     "combinada (1): S(a) = ½ x₀ y₀ = (ln 2/2)·2^{-a}(a + 1/ln 2)²",
     en=("respuestas:combinada", r"\Ini[Área:]{S(a)}"))
Sbp = sp.diff(Sform, a)
V.ok(sp.simplify(sp.diff(2**(-a), a) + ln2 * 2**(-a)) == 0
     and sp.simplify(Sbp - ln2 / 2 * 2**(-a) * (2 * (a + cb) - ln2 * (a + cb)**2)) == 0,
     "combinada (2): S′(a) = (ln 2/2)·2^{-a}[2(a + c) − ln 2 (a + c)²], con (2^{-a})′ = −ln 2 · 2^{-a}",
     en=("respuestas:combinada", r"regla del producto; $(2^{-a})' = -\ln 2 \cdot 2^{-a}$"))
V.ok(sp.simplify(Sbp - ln2 / 2 * 2**(-a) * (a + cb) * (1 - a * ln2)) == 0 and sp.simplify(ln2 * cb) == 1
     and sp.simplify(2 - ln2 * (a + cb) - (1 - a * ln2)) == 0,
     "combinada (2): S′(a) = (ln 2/2)·2^{-a}(a + c)(1 − a ln 2), pues ln 2 · c = 1",
     en=("respuestas:combinada", r"$\ln 2 \cdot c = 1$, luego"))
V.ok(all(ln2 / 2 * 2**(-av) * (av + cb) > 0 for av in [R(-14, 10), 0, 1, 5, 30])
     and sp.simplify((ln2 / 2 * 2**(-a) * (a + cb)).subs(a, -cb + s_pos) - ln2 / 2 * 2**(cb - s_pos) * s_pos) == 0
     and (ln2 / 2 * 2**(cb - s_pos) * s_pos).is_positive is True
     and all(sp.sign(Sbp.subs(a, av)) == sp.sign((1 - av * ln2).evalf()) for av in [R(-14, 10), 0, 1, R(14, 10), R(145, 100), 2, 5, 30]),
     "combinada (2): en (−c, ∞), (ln 2/2)·2^{-a}(a + c) > 0, y S′ tiene el signo de 1 − a ln 2",
     en=("respuestas:combinada", r"$S'(a)$ tiene el signo de $1 - a \ln 2$"))
V.ok(sp.solve(sp.Eq(1 - a * ln2, 0), a) == [cb]
     and all(Sbp.subs(a, av) > 0 for av in [R(-14, 10), -1, 0, 1, R(14, 10)])
     and sp.simplify(Sbp.subs(a, cb)) == 0
     and all(Sbp.subs(a, av) < 0 for av in [R(145, 100), 2, 5, 30]) and 1.4 < float(cb) < 1.45,
     "combinada (2): 1 − a ln 2 > 0 ⇔ a < c: S crece en (−c, c], decrece en [c, ∞); máximo global único en a = c",
     en=("respuestas:combinada", r"$1 - a \ln 2 > 0 \iff a < c$"))
amax = sp.solve(sp.Eq(Sbp, 0), a)
V.ok(sp.simplify(sp.log(sp.E) / ln2 - cb) == 0 and sp.simplify(sp.log(sp.E, 2) - cb) == 0 and [r_ for r_ in amax if r_ > -cb] == [cb]
     and abs(float(cb) - 1.4427) < 1e-4,
     "combinada (2): a = c = 1/ln 2 = ln e/ln 2 = log₂ e ≈ 1.443 (único punto crítico en (−c, ∞))",
     en=("respuestas:combinada", r"\M{a = c = \dfrac{1}{\ln 2}"))
V.ok(sp.simplify(2**(-sp.log(sp.E, 2)) - 1 / sp.E) == 0 and sp.simplify(2**(-cb) - 1 / sp.E) == 0,
     "combinada (2): 2^{-a} con a = log₂ e vale 2^{-log₂ e} = 1/e",
     en=("respuestas:combinada", r"\M{2^{-a} = 2^{-\log_2 e} = \dfrac{1}{e}}"))
Smax_b = sp.simplify(Sform.subs(a, cb))
V.ok(sp.simplify(Smax_b - 2 / (sp.E * ln2)) == 0 and sp.simplify(Smax_b - 2 / sp.E * sp.log(sp.E, 2)) == 0
     and abs(float(Smax_b) - 1.0615) < 1e-3 and abs(float(2 / sp.E) - 0.7358) < 1e-3
     and sp.simplify(ln2 / (2 * sp.E) * 4 / ln2**2 - Smax_b) == 0,
     "combinada (2): S(c) = (ln 2/2)(1/e)(2/ln 2)² = 2/(e ln 2) = (2/e) log₂ e ≈ 1.061")
malla = [R(n_, 20) for n_ in range(-28, 241)]          # a de −1.4 a 12
V.ok(all(Sform.subs(a, av).evalf() < Smax_b.evalf() for av in malla)
     and all(Sform.subs(a, av).evalf() > 0 for av in malla) and Sform.subs(a, -cb) == 0 and sp.limit(Sform, a, sp.oo) == 0,
     "combinada (2): en una malla de 269 valores de a entre −1.4 y 12, S(a) < 2/(e ln 2); S(−c) = 0 y S(a) → 0 cuando a → ∞")
V.ok(sp.solve(sp.Eq(x0b, 2 * a), a) == [cb]
     and sp.simplify(Sbp.subs(a, cb)) == 0 and sp.simplify(x0b.subs(a, cb) - 2 * cb) == 0,
     "combinada (2), comprobación: x₀ = 2a (P es el punto medio entre los cortes) ⇔ a + c = 2a ⇔ a = c, el mismo punto crítico",
     en=("respuestas:combinada", r"Comprobación con $x_0 = 2a$"))
# «Si se obtuvo»: derivar 2^{-x} sin el factor ln 2
tb_err = -fb.subs(x, a) * (x - a) + fb.subs(x, a)
x0e = sp.solve(sp.Eq(tb_err, 0), x)[0]
y0e = tb_err.subs(x, 0)
S_err_b = sp.simplify(R(1, 2) * x0e * y0e)
V.ok(sp.simplify(S_err_b - R(1, 2) * (a + 1)**2 * 2**(-a)) == 0 and sp.simplify(S_err_b - Sform) != 0
     and sp.simplify(x0e - (a + 1)) == 0 and sp.simplify(x0b - x0e) != 0,
     "combinada, «Si se obtuvo S(a) = ½(a + 1)² 2^{-a}»: sin el factor ln 2 en la pendiente los cortes serían a + 1 y (a + 1)2^{-a}, y S no es la del problema")
V.ok(abs(float(2 / sp.E) - 0.7358) < 1e-3 and abs(float(Smax_b) - 1.0615) < 1e-3 and Smax_b > 2 / sp.E
     and sp.simplify(Smax_b * ln2 - 2 / sp.E) == 0,
     "combinada, «Si se obtuvo 2/e»: es el máximo con base e; con base 2 el máximo es 2/(e ln 2) ≈ 1.06 > 2/e ≈ 0.74")
V.ok(oficiales_con_clave([Sform, Smax_b]) == [] and oficiales_con_clave([Smax_b]) == [] and oficiales_con_clave([cb]) == []
     and oficiales_con_casilla(Smax_b) == [] and oficiales_con_casilla(cb) == [],
     "combinada: su respuesta (S(a) = (ln 2/2) 2^{-a}(a + 1/ln 2)²; máximo 2/(e ln 2) en a = log₂ e) no es la clave de ningún oficial")


V.fin()
