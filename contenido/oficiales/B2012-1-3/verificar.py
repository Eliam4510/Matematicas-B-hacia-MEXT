"""Verificación de MEXT 2012 · Sección 1 · Pregunta 3 (B2012-1-3).

La Solución declara p = −9 («% verif»): sus renglones se comprueban solos con ese valor y aquí se
confirma p = −9 con un cálculo independiente (coeficientes del polinomio f(g(x)) − g(f(x))). La
generalización (funciones afines, punto fijo), el método directo y las tres prácticas se cubren
con comprobaciones explícitas.

Uso:  python contenido/oficiales/B2012-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, p, q, a, b = V.simbolos("x p q a b")
filas = {r_["id"]: r_ for r_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
al, be, ga, de = V.simbolos("alpha beta gamma delta")

def _iter(fexpr, n):
    """n-ésima iterada de fexpr(x)."""
    r_ = x
    for _ in range(n):
        r_ = fexpr.subs(x, r_)
    return sp.expand(r_)

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
f = -p * x + 2
g = 5 * x + 1
fg = sp.expand(f.subs(x, g))
gf = sp.expand(g.subs(x, f))
V.ok(fg == -5 * p * x - p + 2 and gf == -5 * p * x + 11,
     "f(g(x)) = −5px − p + 2 y g(f(x)) = −5px + 11",
     en=[("solucion", r"\Sig{= -5p\,x - p + 2}"), ("solucion", r"\Sig{= -5p\,x + 11}")])
dif = sp.expand(fg - gf)
V.ok(dif.coeff(x, 1) == 0 and dif.coeff(x, 0) == -p - 9,
     "f(g(x)) − g(f(x)) = −p − 9: los coeficientes de x coinciden siempre, el independiente da p = −9",
     en=[("solucion", r"los coeficientes de $x$ coinciden, $-5p = -5p$"), ("solucion", r"$p = -9$ ‖ términos independientes")])
sol = sp.solve(dif, p)
V.ok(sol == [-9], "f(g(x)) = g(f(x)) para todo x ⇔ p = −9 (solución única)")
V.confirmar("solucion", "p", sol[0])
fp = f.subs(p, -9)
V.ok(sp.expand(fp) == 9 * x + 2 and sp.expand(fp.subs(x, g)) == 45 * x + 11 == sp.expand(g.subs(x, fp))
     and sp.expand(9 * (5 * x + 1) + 2) == 45 * x + 11 == sp.expand(5 * (9 * x + 2) + 1),
     "comprobación: con p = −9, f(x) = 9x + 2 y las dos composiciones valen 45x + 11",
     en=[("solucion", r"Comprobación con $p = -9$"), ("solucion", r"\M{g(f(x)) = 5(9x + 2) + 1 = 45x + 11}")])
V.clave([sol[0]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Funciones afines
F = al * x + be
G = ga * x + de
V.ok(sp.expand(F.subs(x, G) - (al * ga * x + al * de + be)) == 0
     and sp.expand(G.subs(x, F) - (al * ga * x + ga * be + de)) == 0,
     "afines: f(g(x)) = αγx + αδ + β y g(f(x)) = αγx + γβ + δ",
     en=[("solucion", r"\alpha(\gamma x + \delta) + \beta = \alpha\gamma\,x + \alpha\delta + \beta"),
         ("solucion", r"\gamma(\alpha x + \beta) + \delta = \alpha\gamma\,x + \gamma\beta + \delta")])
V.ok(sp.expand(sp.expand(F.subs(x, G) - G.subs(x, F)) - ((al - 1) * de - (ga - 1) * be)) == 0,
     "afines: f(g(x)) − g(f(x)) = (α − 1)δ − (γ − 1)β, constante en x: conmutan ⇔ (α − 1)δ = (γ − 1)β",
     en=[("solucion", r"\M{f(g(x)) = g(f(x)) \iff \alpha\delta + \beta = \gamma\beta + \delta}"),
         ("solucion", r"\M{\alpha\delta + \beta = \gamma\beta + \delta \iff (\alpha - 1)\,\delta = (\gamma - 1)\,\beta}")])
cond_p = sp.solve(sp.Eq((al - 1) * de, (ga - 1) * be).subs({al: -p, be: 2, ga: 5, de: 1}), p)
V.ok(cond_p == [-9] and (-(-9) - 1) * 1 == (5 - 1) * 2,
     "afines: con α = −p, β = 2, γ = 5, δ = 1: (−p − 1)·1 = 4·2 ⇒ p = −9 (la misma respuesta)",
     en=("solucion", r"Con $\alpha = -p$, $\beta = 2$, $\gamma = 5$, $\delta = 1$"))
# punto fijo de g y condición f(x0) = x0
x0 = de / (1 - ga)
V.confirmar("solucion", "x_0", x0)
V.ok(sp.simplify(G.subs(x, x0) - x0) == 0 and sp.simplify(sp.solve(sp.Eq(G, x), x)[0] - x0) == 0,
     "punto fijo de g: γx + δ = x ⇔ x = δ/(1 − γ), único si γ ≠ 1",
     en=("solucion", r"\gamma x_0 + \delta = x_0 \iff x_0 = \dfrac{\delta}{1 - \gamma}"))
V.ok(sp.simplify(sp.expand((F.subs(x, x0) - x0) * (1 - ga) - (be * (1 - ga) - (1 - al) * de))) == 0,
     "f(x₀) = x₀ ⇔ β(1 − γ) = (1 − α)δ (multiplicando por 1 − γ)",
     en=("solucion", r"\M{f(x_0) = x_0 \iff \beta\,(1 - \gamma) = (1 - \alpha)\,\delta}"))
V.ok(sp.expand(be * (1 - ga) - (1 - al) * de - ((al - 1) * de - (ga - 1) * be)) == 0,
     "β(1 − γ) − (1 − α)δ = (α − 1)δ − (γ − 1)β: con signo cambiado, la condición del punto fijo es la de los términos independientes")
# homotecias con el mismo centro: ambas composiciones valen x0 + αγ(x − x0)
Fh = x0 + al * (x - x0)
Gh = x0 + ga * (x - x0)
V.ok(sp.simplify(Gh - G) == 0
     and sp.simplify(sp.expand(Fh.subs(x, Gh) - x0 - al * ga * (x - x0))) == 0
     and sp.simplify(sp.expand(Gh.subs(x, Fh) - x0 - al * ga * (x - x0))) == 0,
     "homotecias: g(x) − x₀ = γ(x − x₀) y, con el mismo centro, f∘g y g∘f valen x₀ + αγ(x − x₀)")
# con centros distintos: f(g(x)) − g(f(x)) es una constante (c₁ − c₂)(α − 1)(γ − 1), no nula
c1, c2 = sp.symbols("c1 c2", real=True)
Fc = c1 + al * (x - c1)
Gc = c2 + ga * (x - c2)
desp = sp.expand(Fc.subs(x, Gc) - Gc.subs(x, Fc))
V.ok(not desp.has(x) and sp.expand(desp - (c1 - c2) * (al - 1) * (ga - 1)) == 0,
     "centros distintos: f(g(x)) − g(f(x)) = (c₁ − c₂)(α − 1)(γ − 1), constante en x y no nula si c₁ ≠ c₂, α ≠ 1, γ ≠ 1")

# 2.2 Método directo y valor particular
# comprobación independiente por el punto fijo de g (la cuenta se imprime en una línea en el método general)
V.ok(sp.solve(sp.Eq(5 * x + 1, x), x) == [sp.Rational(-1, 4)] and f.subs(x, sp.Rational(-1, 4)) == p / 4 + 2
     and sp.solve(sp.Eq(p / 4 + 2, sp.Rational(-1, 4)), p) == [-9]
     and r"$g$ fija $x_0 = -\frac{1}{4}$ y $f\bigl(-\frac{1}{4}\bigr) = \frac{p}{4} + 2 = -\frac{1}{4}$ da $p = -9$" in (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8"),
     "comprobación por el punto fijo de g: x₀ = −1/4 y f(x₀) = x₀ ⇔ p/4 + 2 = −1/4 ⇔ p = −9 (el mismo valor); la prosa de la Discusión lo imprime")
V.ok(f.subs(x, g.subs(x, 0)) == -p + 2 and g.subs(x, f.subs(x, 0)) == 11 and sp.solve(sp.Eq(-p + 2, 11), p) == [-9]
     and dif.coeff(x, 1) == 0,
     "valor particular: f(g(0)) = f(1) = −p + 2, g(f(0)) = g(2) = 11 ⇒ p = −9; los coeficientes de x coinciden para todo p, así que basta",
     en=("solucion", r"En $x = 0$:"))

# =============================================================================================
# 3. Trampa (error silencioso de signo, p = 9, en lugar de «2 = 11»)
# =============================================================================================
mal = sp.expand(-p * (5 * x + 1) + 2)       # lo correcto: −5px − p + 2
err = -5 * p * x + p + 2                    # error de signo: +p en lugar de −p
sol_err = sp.solve(sp.Eq(err - (-5 * p * x + 11), 0), p)
V.ok(mal == fg and sp.expand(err - fg) == 2 * p and sol_err == [9] and sp.solve(sp.Eq(-p + 2, 11), p) == [-9],
     "Trampa: con +p en lugar de −p, f(g(x)) = −5px + p + 2 y p + 2 = 11 da p = 9 (plausible, y no es −9); lo correcto es −p + 2 = 11")
fe = f.subs(p, 9)
V.ok(sp.expand(fe) == -9 * x + 2 and fe.subs(x, g.subs(x, 0)) == -7 and g.subs(x, fe.subs(x, 0)) == 11 and -7 != 11,
     "Trampa, comprobación: con p = 9, f(x) = −9x + 2, f(g(0)) = f(1) = −7 y g(f(0)) = g(2) = 11: no coinciden")
V.excepcion("solucion", "$2 = 11$", "contradicción a propósito: el término −p perdido por completo")
V.ok(sp.expand(-5 * p * x + 2 - (-5 * p * x + 11)) == -9 and (-p * 5 * x + 2).subs(x, 0) == 2,
     "Trampa (término perdido por completo): −5px + 2 contra −5px + 11 da 2 = 11, una contradicción sin p que delata el descuido")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela
f1, g1 = -p * x + 6, 4 * x + 3
d1 = sp.expand(f1.subs(x, g1) - g1.subs(x, f1))
V.ok(sp.expand(f1.subs(x, g1)) == -4 * p * x - 3 * p + 6 and sp.expand(g1.subs(x, f1)) == -4 * p * x + 27,
     "gemela: f(g(x)) = −4px − 3p + 6 y g(f(x)) = −4px + 27",
     en=[("respuestas", r"= -p\,(4x + 3) + 6 = -4p\,x - 3p + 6"), ("respuestas", r"= 4\,(-px + 6) + 3 = -4p\,x + 27")])
s1 = sp.solve(d1, p)
V.ok(d1.coeff(x, 1) == 0 and s1 == [-7],
     "gemela: coeficientes de x iguales; −3p + 6 = 27 ⇒ p = −7 (solución única)",
     en=("respuestas", r"Términos independientes: $-3p + 6 = 27$"))
V.confirmar("respuestas", "p", s1[0])
V.ok(f1.subs(p, -7) == 7 * x + 6 and sp.expand(f1.subs(p, -7).subs(x, g1)) == 28 * x + 27 == sp.expand(g1.subs(x, f1.subs(p, -7)))
     and sp.expand(7 * (4 * x + 3) + 6) == 28 * x + 27 == sp.expand(4 * (7 * x + 6) + 3),
     "gemela: con p = −7, f(x) = 7x + 6 y las dos composiciones valen 28x + 27",
     en=[("respuestas", r"Comprobación: $f(x) = 7x + 6$"), ("respuestas", r"$g(f(x)) = 4(7x + 6) + 3 = 28x + 27$")])
V.ok(f1.subs(x, g1.subs(x, 0)) == -3 * p + 6 and g1.subs(x, f1.subs(x, 0)) == 27
     and sp.solve(sp.Eq(-3 * p + 6, 27), p) == [-7]
     and sp.expand(sp.diff(f1.subs(x, g1), x) - sp.diff(g1.subs(x, f1), x)) == 0,
     "gemela: valor particular f(g(0)) = f(3) = −3p + 6 y g(f(0)) = g(6) = 27 ⇒ p = −7 (misma pendiente −4p)",
     en=("respuestas", r"Por el valor particular: $f(g(0)) = f(3) = -3p + 6$"))
V.ok(f1.subs(p, -7) != g1 and f1.subs(p, 7).subs(x, g1.subs(x, 0)) == -15 and g1.subs(x, f1.subs(p, 7).subs(x, 0)) == 27
     and sp.solve(sp.Eq(-3 * p + 6, 27), p) == [-7] and sp.solve(sp.Eq(-3 * p, 21), p) == [-7],
     "gemela: f ≠ g (no es el caso trivial); «Si se obtuvo p = 7»: −3p = 21 da −7 y con p = 7, f(g(0)) = f(3) = −15 ≠ 27 = g(f(0))")
V.ok(-7 != -9, "gemela: respuesta −7 ≠ −9 (la del oficial)")

# Variación
fa, ga_ = a * x + b, 3 * x + 1
dv = sp.expand(fa.subs(x, ga_) - ga_.subs(x, fa))
V.ok(sp.expand(fa.subs(x, ga_)) == 3 * a * x + a + b and sp.expand(ga_.subs(x, fa)) == 3 * a * x + 3 * b + 1
     and dv.coeff(x, 1) == 0,
     "variación: f(g(x)) = 3ax + a + b y g(f(x)) = 3ax + 3b + 1; los coeficientes de x coinciden",
     en=[("respuestas", r"a\,(3x + 1) + b = 3a\,x + a + b"), ("respuestas", r"3\,(ax + b) + 1 = 3a\,x + 3b + 1"),
         ("respuestas", r"Términos independientes: $a + b = 3b + 1$")])
sb = sp.solve(dv, b)
V.ok(sb == [(a - 1) / 2], "variación: a + b = 3b + 1 ⇔ b = (a − 1)/2",
     en=("respuestas", r"\M{b = \dfrac{a - 1}{2}}"))
V.confirmar("respuestas", "b", sb[0])
sa = sp.solve(sp.Eq(sb[0], 2), a)
V.ok(sa == [5] and sb[0].subs(a, 5) == 2,
     "variación (2): b = 2 ⇒ (a − 1)/2 = 2 ⇒ a = 5", en=("respuestas", r"Inciso (2): $f(0) = b = 2$"))
V.confirmar("respuestas", "a", sa[0])
V.confirmar("respuestas", "b", 2)
V.ok(sp.expand((5 * x + 2).subs(x, 3 * x + 1)) == 15 * x + 7 == sp.expand((3 * x + 1).subs(x, 5 * x + 2))
     and sp.expand(5 * (3 * x + 1) + 2) == 15 * x + 7 == sp.expand(3 * (5 * x + 2) + 1),
     "variación: con f(x) = 5x + 2 las dos composiciones valen 15x + 7", en=[("respuestas", r"Comprobación: $f(x) = 5x + 2$"), ("respuestas", r"$g(f(x)) = 3(5x + 2) + 1 = 15x + 7$")])
V.ok(sp.expand((3 * x + 2).subs(x, 3 * x + 1)) == 9 * x + 5 and sp.expand((3 * x + 1).subs(x, 3 * x + 2)) == 9 * x + 7
     and sp.solve(sp.Eq(b, a - 1), a) == [b + 1] and sp.solve(sp.Eq(2, a - 1), a) == [3],
     "variación, «Si se obtuvo a = 3»: con b = a − 1 y b = 2, f(g) = 9x + 5 ≠ 9x + 7 = g(f)")
V.ok(sa[0] != -9 and sb[0] != -9, "variación: ninguna respuesta coincide con la del oficial")

# Transferencia
ft, gt = x**2 - 3, p * x + q
dt = sp.expand(ft.subs(x, gt) - (4 * x**2 + 20 * x + 22))
V.ok(sp.expand(ft.subs(x, gt)) == p**2 * x**2 + 2 * p * q * x + q**2 - 3,
     "transferencia: f(g(x)) = p²x² + 2pqx + q² − 3",
     en=("respuestas", r"= (px + q)^2 - 3 = p^2x^2 + 2pq\,x + q^2 - 3"))
st = sp.solve([dt.coeff(x, 2), dt.coeff(x, 1), dt.coeff(x, 0)], [p, q], dict=True)
V.ok(sorted((s_[p], s_[q]) for s_ in st) == [(-2, -5), (2, 5)] and [s_ for s_ in st if s_[p] > 0] == [{p: 2, q: 5}],
     "transferencia: p² = 4, 2pq = 20, q² − 3 = 22 tiene dos soluciones, (−2, −5) y (2, 5); con p > 0, (2, 5)",
     en=[("respuestas", r"$p^2 = 4$, $2pq = 20$ y $q^2 - 3 = 22$"), ("respuestas", r"$p^2 = 4$ y $p > 0$: $p = 2$")])
V.confirmar("respuestas", "p", 2)
V.confirmar("respuestas", "q", 5)
V.ok(sp.solve(sp.Eq(2 * 2 * q, 20), q) == [5] and 5**2 - 3 == 22,
     "transferencia: 2pq = 20 con p = 2 da q = 5, y q² − 3 = 22",
     en=[("respuestas", r"$2pq = 20$: $4q = 20$"), ("respuestas", r"Comprobación: $q^2 - 3 = 25 - 3 = 22$")])
V.ok(sp.expand(ft.subs(x, -2 * x - 5)) == 4 * x**2 + 20 * x + 22,
     "transferencia, «Si se obtuvo p = −2, q = −5»: también cumple la composición, pero no p > 0")

# =============================================================================================
# 5. Lo que te llevas y extensión
# =============================================================================================
import re  # noqa: E402

tex = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
# Regla 2: identidad en x (con B2013-1-2), misma pendiente ⇒ basta x = 0, y con γ ≠ 1 ⇔ f
# deja fijo el punto fijo de g. Se comprueba que lo que afirma es cierto.
reglas = re.findall(r"\\Regla (.*)", tex)
r2 = reglas[1] if len(reglas) > 1 else ""
fA, gA = al * x + be, ga * x + de
conm = sp.expand(fA.subs(x, gA) - gA.subs(x, fA))
x0 = de / (1 - ga)
V.ok(r"\VerProblema{B2013-1-2}" in r2 and r"$g(x) = \gamma x + \delta$" in r2 and "$x = 0$" in r2
     and not conm.has(x) and sp.expand(conm - (fA.subs(x, gA.subs(x, 0)) - gA.subs(x, fA.subs(x, 0)))) == 0
     and sp.simplify((fA.subs(x, x0) - x0) * (1 - ga) - ((al - 1) * de - (ga - 1) * be)) == 0
     and "for every" in filas["B2013-1-2"]["enunciado"] and filas["B2013-1-2"]["clave"] == "-1 | 1",
     "regla 2: f∘g − g∘f de primer grado es constante, igual a f(g(0)) − g(f(0)); con γ ≠ 1, (f(x₀) − x₀)(1 − γ) es esa misma "
     "expresión (x₀ = δ/(1 − γ)); y MEXT 2013 · 1-(2) pide la identidad «para todo k» (clave −1 | 1)")
# Discusión: f no afín; remisión a B2016-3 solo por la idea (sin su forma cerrada ni su límite)
V.ok(sp.expand((x**2).subs(x, 2 * x) - 4 * x**2) == 0 and sp.expand((2 * x).subs(x, x**2) - 2 * x**2) == 0
     and (x**2).subs(x, 0) == 0 and (2 * x).subs(x, 0) == 0 and sp.expand(4 * x**2 - 2 * x**2) != 0,
     "Discusión: f(x) = x², g(x) = 2x comparten el punto fijo 0 y no conmutan: f(g(x)) = 4x² y g(f(x)) = 2x²")
V.ok("f^{n}(x) = f(f^{n-1}(x))" in filas["B2016-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and "f(x) = ax + b" in filas["B2016-3"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and r"reaparece al iterar una función de primer grado en \VerProblema{B2016-3}" in tex
     and r"\alpha^n" not in tex and r"\beta/(1 - \alpha)" not in tex,
     "Discusión: la remisión a B2016-3 (itera f(x) = ax + b) solo da la idea; no adelanta f^n ni el límite")
# Rótulo del método general: componer e igualar coeficientes vale para polinomios, no para cualquier f y g
V.ok(r"vale para polinomios, y para fracciones una vez quitados los denominadores}" in tex
     and r"vale para cualquier $f$ y $g$" not in tex,
     "método general: el rótulo limita la igualdad de coeficientes a polinomios y a fracciones tras quitar denominadores")
# Extensión de la Estrategia (nivel 1: 3–5 líneas, ESTANDAR §8). Con el ancho completo caben
# unos 80 caracteres por línea; el rótulo y la remisión impresa ocupan unos 30.
est = re.search(r"\\begin\{Estrategia\}(.*?)\\end\{Estrategia\}", tex, re.S).group(1)
plano = re.sub(r"\\VerHerramienta\{[^}]*\}", "Herramienta, p. 30", est)
plano = re.sub(r"\\[A-Za-z]+|[{}$]", "", plano)
plano = re.sub(r"\s+", " ", plano).strip()
V.ok(len(plano) + len("Estrategia ") <= 5 * 80,
     f"Estrategia de nivel 1 en 5 líneas como mucho: {len(plano) + len('Estrategia ')} caracteres ≤ 400")

# =============================================================================================
# 6. Prácticas adicionales (ESTANDAR §4.5): combinada (d) e inversa (e)
# =============================================================================================
tt, = V.simbolos("tt")
R_ = sp.S.Reals
# Combinada: g(x) = x² − 4x + 1 (CUA.VERT), f(t) = t² + 8t + 10; el vértice de f queda fuera del recorrido de g
gc = x**2 - 4 * x + 1
fc = tt**2 + 8 * tt + 10
rec_g = sp.calculus.util.function_range(gc, x, R_)
V.ok(sp.expand(gc - ((x - 2)**2 - 3)) == 0 and rec_g == sp.Interval(-3, sp.oo) and sp.solve(sp.diff(gc, x), x) == [2] and gc.subs(x, 2) == -3,
     "combinada: g(x) = (x − 2)² − 3, de recorrido [−3, ∞) y mínimo −3 en x = 2",
     en=[("respuestas:combinada", r"\M{g(x) = x^2 - 4x + 1 = (x - 2)^2 - 3}"),
         ("respuestas:combinada", r"Como $(x - 2)^2 \ge 0$")])
V.ok(sp.expand(fc - ((tt + 4)**2 - 6)) == 0 and sp.solve(sp.diff(fc, tt), tt) == [-4] and fc.subs(tt, -4) == -6,
     "combinada: f(t) = (t + 4)² − 6, de vértice t = −4 y valor −6",
     en=("respuestas:combinada", r"\M{f(t) = t^2 + 8t + 10 = (t + 4)^2 - 6}"))
V.ok(-4 < -3 and -4 not in rec_g and sp.solveset(sp.Eq(gc, -4), x, R_) == sp.S.EmptySet and sp.expand((x - 2)**2 + 1 - (gc + 4)) == 0,
     "combinada: el vértice t = −4 de f no es valor de g: g(x) = −4 ⇔ (x − 2)² = −1, sin solución real",
     en=("respuestas:combinada", r"$-4 < -3$"))
V.ok(sp.solve_univariate_inequality(sp.diff(fc, tt) > 0, tt, relational=False, domain=sp.Interval(-3, sp.oo)) == sp.Interval(-3, sp.oo)
     and all(t0 + 4 >= 1 for t0 in (-3, 0, 7)),
     "combinada: f′(t) = 2(t + 4) > 0 en t ≥ −3 (t + 4 ≥ 1): f crece en el recorrido de g",
     en=("respuestas:combinada", r"En $t \ge -3$ la función $f$ crece"))
fg_c = sp.expand(fc.subs(tt, gc))
V.ok(sp.calculus.util.minimum(fc, tt, sp.Interval(-3, sp.oo)) == fc.subs(tt, -3) == -5
     and sp.calculus.util.minimum(fg_c, x, R_) == -5 and fc.subs(tt, -3) == (-3 + 4)**2 - 6,
     "combinada: el mínimo de f en t ≥ −3 y el de f(g(x)) en ℝ valen −5 (f(−3) = (−3 + 4)² − 6)",
     en=("respuestas:combinada", r"\M{f(g(x)) \ge f(-3) = (-3 + 4)^2 - 6 = -5}"))
V.ok(sp.expand(fg_c + 5 - (x - 2)**2 * ((x - 2)**2 + 2)) == 0 and sp.solve((x - 2)**2 * ((x - 2)**2 + 2), x) == [2],
     "combinada: f(g(x)) + 5 = (x − 2)²((x − 2)² + 2) solo se anula en x = 2 (el factor (x − 2)² + 2 no se anula)",
     en=("respuestas:combinada", r"$t = -3$ solo para $x = 2$"))
V.ok(fc.subs(tt, gc.subs(x, 2)) == -5 and 9 - 24 + 10 == -5 and fc.subs(tt, gc.subs(x, 0)) == 19 == 1 + 8 + 10 and gc.subs(x, 0) == 1 and 19 > -5,
     "combinada: f(g(2)) = f(−3) = −5 y f(g(0)) = f(1) = 19 > −5",
     en=("respuestas:combinada", r"Comprobación: \M{f(g(2)) = f(-3)"))
V.ok(sp.calculus.util.minimum(fg_c, x, R_) == -5 and fc.subs(tt, -4) == -6 and -6 < -5 and not any(fg_c.subs(x, z) == -6 for z in range(-8, 9)),
     "combinada, «Si se obtuvo −6»: es f(−4), el vértice de f, que g no alcanza; el mínimo real es −5")
V.ok(sp.Integer(-5) != -9, "combinada: la respuesta (−5, x = 2) no es la del oficial (p = −9)")

# Inversa: f(x) = ax + b con f(f(x)) = 9x − 8; las dos soluciones; sin solución con −4x + 6
fi = a * x + b
ff = sp.expand(fi.subs(x, fi))
V.ok(sp.expand(ff - (a**2 * x + (a + 1) * b)) == 0,
     "inversa: f(f(x)) = a²x + (a + 1)b",
     en=("respuestas:inversa", r"\M{f(f(x)) = a\,(ax + b) + b = a^2x + ab + b}"))
sist = sp.solve([sp.Poly(ff - (9 * x - 8), x).coeff_monomial(x), sp.Poly(ff - (9 * x - 8), x).coeff_monomial(1)], [a, b], dict=True)
V.ok(sorted((s_[a], s_[b]) for s_ in sist) == [(-3, 4), (3, -2)],
     "inversa (1): a² = 9 y (a + 1)b = −8 tienen exactamente dos soluciones, (3, −2) y (−3, 4)",
     en=("respuestas:inversa", r"(1) $a^2x + (a + 1)\,b = 9x - 8$"))
V.ok(sp.solve(a**2 - 9, a) == [-3, 3], "inversa (1): a² = 9 ⇔ a = 3 o a = −3",
     en=("respuestas:inversa", r"$a^2 = 9$, de donde $a = 3$ o $a = -3$"))
V.ok(((a + 1) * b).subs(a, 3) == 4 * b and sp.solve(4 * b + 8, b) == [-2] and sp.expand(ff.subs({a: 3, b: -2}) - (9 * x - 8)) == 0,
     "inversa (1): con a = 3, 4b = −8 y b = −2; f(x) = 3x − 2",
     en=("respuestas:inversa", r"Si $a = 3$: $4b = -8$"))
V.ok(((a + 1) * b).subs(a, -3) == -2 * b and sp.solve(-2 * b + 8, b) == [4] and sp.expand(ff.subs({a: -3, b: 4}) - (9 * x - 8)) == 0,
     "inversa (1): con a = −3, −2b = −8 y b = 4; f(x) = −3x + 4",
     en=("respuestas:inversa", r"Si $a = -3$: $-2b = -8$"))
V.ok(sp.expand(3 * (3 * x - 2) - 2) == 9 * x - 8 == sp.expand(-3 * (-3 * x + 4) + 4)
     and sp.expand((3 * x - 2).subs(x, 3 * x - 2)) == 9 * x - 8 and sp.expand((-3 * x + 4).subs(x, -3 * x + 4)) == 9 * x - 8,
     "inversa (1): comprobación, f(f(x)) = 9x − 8 con las dos funciones",
     en=("respuestas:inversa", r"Comprobación: \M{3\,(3x - 2) - 2 = 9x - 8}"))
ff4 = sp.Poly(ff - (-4 * x + 6), x)
V.ok(ff4.coeff_monomial(x) == a**2 + 4 and sp.solveset(sp.Eq(a**2, -4), a, R_) == sp.S.EmptySet
     and all(sp.expand(ff.subs({a: av, b: bv})).coeff(x, 1) >= 0 for av in range(-6, 7) for bv in range(-3, 4)),
     "inversa (2): el coeficiente de x de f(f(x)) es a² ≥ 0, y a² = −4 no tiene solución real",
     en=("respuestas:inversa", r"(2) $a^2x + (a + 1)\,b = -4x + 6$"))
# unicidad: sobre una malla de racionales, solo estas dos funciones cumplen la identidad; con a = −1, f(f(x)) = x para todo b
malla = [sp.Rational(n_, 2) for n_ in range(-12, 13)]
sols_malla = [(av, bv) for av in malla for bv in malla if sp.expand(ff.subs({a: av, b: bv}) - (9 * x - 8)) == 0]
V.ok(sorted(sols_malla) == [(-3, 4), (3, -2)] and all(sp.expand(ff.subs({a: -1, b: bv}) - x) == 0 for bv in (-5, 0, 7)),
     "inversa: en la malla solo hay dos funciones (a + 1 ≠ 0 en las dos); con a = −1, f(f(x)) = x para todo b, así que b quedaría libre o sin solución")
V.ok(sp.expand((-3 * x + 4).subs(x, -3 * x + 4)) == 9 * x - 8 and sp.expand((3 * x - 2).subs(x, 3 * x - 2)) == 9 * x - 8,
     "inversa, «Si se obtuvo solo 3x − 2»: la otra función, −3x + 4, también cumple f(f(x)) = 9x − 8")

# Ninguna respuesta de las prácticas adicionales coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"-5", "2"},
    "inversa (1)": {"3", "-2", "-3", "4"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
