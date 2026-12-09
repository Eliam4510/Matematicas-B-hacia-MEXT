"""Verificación de MEXT 2024 · Sección 1 · Pregunta 1 (B2024-1-1).

Comprueba la solución por factorización y por recíproco de una derivada 1/g'(5), la clave
oficial (denominador 8), la trampa y las tres prácticas (gemela, variación, transferencia).

Uso:  python contenido/oficiales/B2024-1-1/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
t, x, a, b = V.simbolos("t x a b")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
g = t**2 - 2 * t - 15
V.ok(g.subs(t, 5) == 0 and (t - 5).subs(t, 5) == 0 and sp.factor(g) == (t - 5) * (t + 3),
     "denominador: en t = 5, 5 − 5 = 0, g(5) = 0 y t² − 2t − 15 = (t − 5)(t + 3)",
     en=("solucion", "Al sustituir $t = 5$"))
V.igual(sp.cancel((t - 5) / g), 1 / (t + 3), "para t ≠ 5 y t ≠ −3, (t − 5)/(t² − 2t − 15) = 1/(t + 3)",
        en=("solucion", "Para todo $t \\neq 5$ (y $t \\neq -3$)"))
lim_of = sp.limit((t - 5) / g, t, 5)
V.ok(lim_of == sp.Rational(1, 8) and sp.limit(1 / (t + 3), t, 5) == sp.Rational(1, 8),
     "límite = 1/8, igual a lim 1/(t + 3) = 1/(5 + 3)",
     en=[("solucion", "\\Ini{\\lim_{t \\to 5}"), ("solucion", "\\Sig{= \\dfrac{1}{5 + 3} = \\dfrac{1}{8}}"),
         ("solucion", "el denominador pedido es $8$")])

denom = sp.denom(lim_of)
V.clave([denom])
V.ok(float(V.fila["puntos"]) == 5, "nota de la respuesta: 5 puntos asignados a la casilla ①")

# =============================================================================================
# 2. Discusión (recíproco de una derivada y métodos)
# =============================================================================================
gp = sp.diff(g, t)
V.ok(sp.simplify((t - 5) / g - ((g - g.subs(t, 5)) / (t - 5))**(-1)) == 0 and g.subs(t, 5) == 0,
     "reescritura como recíproco del cociente incremental de g en t = 5 (para t ≠ 5 y t ≠ −3)",
     en=("solucion", "\\left(\\dfrac{g(t) - g(5)}{t - 5}\\right)^{-1}"))
V.ok(gp == 2 * t - 2 and gp.subs(t, 5) == 8 and 1 / gp.subs(t, 5) == lim_of,
     "recíproco de una derivada: g'(t) = 2t − 2, g'(5) = 8 y 1/g'(5) = 1/8",
     en=[("solucion", "pendiente de $g$ en $t = 5$"),
         ("solucion", "\\lim_{t \\to 5} \\dfrac{t - 5}{g(t) - g(5)} = \\dfrac{1}{g'(5)} = \\dfrac{1}{8}")])
V.ok(sp.limit((t - 5) / (t - 5)**2, t, 5, "+") == sp.oo,
     "si g'(a) = 0 (raíz múltiple), (t − a)/g(t) diverge")

# Método directo: remite a la Solución, sin cuentas propias. Método general (derivada)
V.ok(sp.limit((t - 5) / (sp.exp(t - 5) - 1), t, 5) == 1 and sp.diff(sp.exp(t - 5) - 1, t).subs(t, 5) == 1,
     "método general: lim (t − 5)/(e^(t−5) − 1) = 1/g'(5) = 1 con g(t) = e^(t−5) − 1")
V.ok(sp.limit((t - 5) / g, t, 5) == 1 / gp.subs(t, 5),
     "método general: 1/g'(5) con g'(5) = 8 coincide con el límite (L'Hôpital: 1/(2t − 2) en t = 5)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.expand((t - 5) * (t - 3)) == t**2 - 8 * t + 15 and sp.expand((t - 5) * (t - 3)) != g,
     "Trampa: (t − 5)(t − 3) = t² − 8t + 15 ≠ t² − 2t − 15")
V.ok(sp.expand((t - 5) * (t + 3)) == g and (-5) * 3 == -15 and -5 + 3 == -2,
     "Trampa, comprobación: (t − 5)(t + 3) recupera −15 y −2")
V.ok((-5) * (-3) == 15 and sp.limit(1 / (t - 3), t, 5) == sp.Rational(1, 2)
     and sp.solve(sp.Eq(-5 * sp.Symbol("c"), -15))[0] == 3,
     "Trampa, primer error: (−5)(−3) = 15 ≠ −15 y 1/(t − 3) → 1/2 (casilla 2, no 8); (−5)c = −15 ⇒ c = 3")
V.ok(sp.Rational(1, 8) == lim_of and 1 / sp.Rational(1, 8) == 8,
     "Trampa, segundo error y comprobación: la plantilla 1/casilla con 8 da 1/8 (el límite); con 1/8 daría 1/(1/8) = 8")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela
gg = t**2 + 2 * t - 24
lim_gem = sp.limit((t - 4) / gg, t, 4)
V.ok(gg.subs(t, 4) == 0 and (t - 4).subs(t, 4) == 0 and sp.factor(gg) == (t - 4) * (t + 6) and lim_gem == sp.Rational(1, 10),
     "gemela: en t = 4 da 0/0, t² + 2t − 24 = (t − 4)(t + 6), límite 1/10, casilla 10 (≠ 8)",
     en=[("respuestas", "En $t = 4$: numerador"), ("respuestas", "\\lim_{t \\to 4} \\dfrac{t - 4}{t^2 + 2t - 24}")])
V.igual(sp.cancel((t - 4) / gg), 1 / (t + 6), "gemela: para t ≠ 4 y t ≠ −6, (t − 4)/((t − 4)(t + 6)) = 1/(t + 6)",
        en=("respuestas", "Para $t \\neq 4$ (y $t \\neq -6$)"))
V.ok(sp.denom(lim_gem) == 10 and sp.denom(lim_gem) != denom, "gemela: respuesta 10 distinta del oficial 8")
V.ok(sp.diff(gg, t).subs(t, 4) == 10, "gemela: comprobación g'(4) = 10")
V.ok(sp.limit(1 / (t - 6), t, 4) == sp.Rational(-1, 2) and sp.expand((t - 4) * (t - 6)) == t**2 - 10 * t + 24,
     "gemela, «Si se obtuvo −2»: viene de factorizar erróneamente como (t − 4)(t − 6)")

# Variación: lim_{x->3} (x^2 + a x + b)/(x - 3) = 7
b_en_a = sp.solve(sp.Eq(3**2 + 3 * a + b, 0), b)[0]
V.igual(b_en_a, -3 * a - 9, "variación: numerador en x = 3 nulo ⇒ b = −3a − 9",
        en=("respuestas", "Luego $3^2 + 3a + b = 0$, es decir"))
num_v = sp.expand(x**2 + a * x + b_en_a)
V.ok(sp.factor(num_v) == (x - 3) * (x + 3 + a), "variación: x² + ax − 3a − 9 = (x − 3)(x + 3 + a)",
     en=[("respuestas", "\\Ini{x^2 + ax + b}{= x^2 + ax - 3a - 9}"),
         ("respuestas", "\\Sig{= (x^2 - 9) + a(x - 3)}"),
         ("respuestas", "\\Sig{= (x - 3)(x + 3 + a)}"),
         ("respuestas", "Para $x \\neq 3$, $\\dfrac{x^2 + ax + b}{x - 3} = x + 3 + a$")])
# Por qué hace falta N(3) = 0: si N(3) = k ≠ 0, N = k + (x − 3)(x + 3 + a) y el cociente diverge (contraejemplo
# concreto N = x² + x, N(3) = 12); con N(3) = 0 y N = x² + x − 12 el límite es finito, 7
k_ = sp.Symbol("k_", positive=True)
V.ok(sp.limit((k_ + (x - 3) * (x + 3 + a)) / (x - 3), x, 3, "+") == sp.oo
     and sp.limit((-k_ + (x - 3) * (x + 3 + a)) / (x - 3), x, 3, "+") == -sp.oo
     and sp.limit((x**2 + x) / (x - 3), x, 3, "+") == sp.oo
     and sp.limit((x**2 + x) / (x - 3), x, 3, "-") == -sp.oo
     and sp.limit((x**2 + x - 12) / (x - 3), x, 3) == 7,
     "variación: un límite finito exige N(3) = 0 (con N(3) = k ≠ 0 el cociente diverge; contraejemplo N = x² + x: diverge; N = x² + x − 12: 7)",
     en=("respuestas", "el cociente tiende a $7$ y $x - 3 \\to 0$"))
a_sol = sp.solve(sp.Eq(sp.limit(x + 3 + a, x, 3), 7), a)
V.ok(a_sol == [1], "variación: 6 + a = 7 ⇒ a = 1 (único)",
     en=("respuestas", "\\lim_{x \\to 3} (x + 3 + a) = 6 + a = 7"))
b_sol = b_en_a.subs(a, a_sol[0])
V.ok(b_sol == -12 and sp.limit((x**2 + a_sol[0] * x + b_sol) / (x - 3), x, 3) == 7,
     "variación: b = −12 y lim (x² + x − 12)/(x − 3) = 7",
     en=("respuestas", "Comprobación: $\\dfrac{x^2 + x - 12}{x - 3}"))
Nx = x**2 + a_sol[0] * x + b_sol
V.ok(Nx == x**2 + x - 12 and Nx.subs(x, 3) == 0 and sp.diff(Nx, x).subs(x, 3) == 2 * 3 + 1 == 7,
     "variación, comprobación con la herramienta: N(3) = 0 y N'(3)/1 = 2·3 + 1 = 7 (derivada del denominador x − 3 igual a 1)",
     en=("respuestas", "Con $N(x) = x^2 + x - 12$"))
V.confirmar("respuestas", "a", a_sol[0])
V.confirmar("respuestas", "b", b_sol)
V.ok(3 + 4 == 7 and b_en_a.subs(a, 4) == -21, "variación, «Si se obtuvo a = 4, b = −21»: resulta de 3 + a = 7")

# Transferencia: lim_{x->2} (sqrt(x+7) - 3)/(x^2 - 4)
expr_tr = (sp.sqrt(x + 7) - 3) / (x**2 - 4)
lim_tr = sp.limit(expr_tr, x, 2)
V.ok((sp.sqrt(x + 7) - 3).subs(x, 2) == 0 and (x**2 - 4).subs(x, 2) == 0,
     "transferencia: en x = 2 tanto el numerador √(2 + 7) − 3 como el denominador 2² − 4 valen 0",
     en=("respuestas", "En $x = 2$: $\\sqrt{2 + 7} - 3"))
V.ok(sp.simplify(expr_tr - 1 / ((x + 2) * (sp.sqrt(x + 7) + 3))) == 0,
     "transferencia: para x ≠ 2 (y x > −7, x ≠ −2), cancelando (x − 2) queda 1/((x + 2)(√(x + 7) + 3))",
     en=("respuestas", "$x \\neq 2$: se cancela $(x - 2)$"))
V.ok(lim_tr == sp.Rational(1, 24) and lim_tr != lim_of,
     "transferencia: lim_{x→2} (√(x + 7) − 3)/(x² − 4) = 1/24 (≠ 1/8)",
     en=[("respuestas", "\\Ini{\\lim_{x \\to 2} \\dfrac{1}{(x + 2)(\\sqrt{x + 7} + 3)}}"),
         ("respuestas", "\\Sig{= \\dfrac{1}{4 \\cdot 6} = \\dfrac{1}{24}}")])
V.ok(sp.Rational(1, 4 * 3) == sp.Rational(1, 12), "transferencia, «Si se obtuvo 1/12»: evaluar √9 + 3 como 3 en lugar de 6")

# =============================================================================================
# 5. Citas a otros problemas: contra su enunciado y su clave oficial
# =============================================================================================
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2025-1-2: teorema del valor medio; la pendiente de la secante es el cociente incremental
f25 = x**3 - x / 2 + 2
c_ = sp.Symbol("c_", positive=True)
c25 = sp.solve(sp.Eq(sp.diff(f25, x).subs(x, c_), (f25.subs(x, 1) - f25.subs(x, -1)) / 2), c_)
V.ok("mean value theorem" in filas["B2025-1-2"]["enunciado"] and c25 == [1 / sp.sqrt(3)]
     and "sqrt{3}" in filas["B2025-1-2"]["respuesta_oficial"],
     "cita B2025-1-2: teorema del valor medio con el cociente incremental (f(1) − f(−1))/2 = f'(c), c = 1/√3 (clave oficial)")
# B2018-1-3: (x − 1)² divide ⇒ P(1) = 0 y P'(1) = 0, que fijan los parámetros (clave a = −3, b = 11)
A_, B_ = V.simbolos("A_ B_")
P18 = x**4 + A_ * x**3 + A_ * x**2 + B_ * x - 6
sol18 = sp.solve([P18.subs(x, 1), sp.diff(P18, x).subs(x, 1)], [A_, B_], dict=True)
V.ok("divisible by" in filas["B2018-1-3"]["enunciado"] and sol18 == [{A_: -3, B_: 11}]
     and [v.strip() for v in filas["B2018-1-3"]["clave"].split("|")] == ["-3", "11"],
     "cita B2018-1-3: (x − 1)² divide al polinomio ⇒ P(1) = 0 y P'(1) = 0, que fijan a = −3, b = 11 (clave oficial)")
V.ok("(x - 1)^{2}" in filas["B2018-1-3"]["enunciado"]
     and sp.rem(sp.expand(P18.subs(sol18[0])), (x - 1)**2, x) == 0
     and sp.solve(P18.subs(x, 1), A_)[0].has(B_),
     "cita B2018-1-3: con a = −3, b = 11, (x − 1)² divide al polinomio; P(1) = 0 sola no fija los dos parámetros")

# =============================================================================================
# 6. Prácticas adicionales: combinada (d), inversa (e) e intención (f)
# =============================================================================================
R = sp.Rational


def _casillas(id_):
    return [c.strip() for c in filas[id_]["clave"].split(" | ") if c.strip()]


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide con los valores dados (misma cantidad de casillas, cualquier orden)."""
    res = []
    for id_ in filas:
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
    return [id_ for id_ in filas if len(_casillas(id_)) == 1 and V._coincide(valor, _casillas(id_)[0])]


# --- La gemela conserva la propiedad del oficial:
# el punto del límite es raíz del denominador, que factoriza en enteros, y comparte la raíz con el numerador
raices_of = sp.solve(g, t)
raices_gem = sp.solve(gg, t)
V.ok(sorted(raices_of) == [-3, 5] and sorted(raices_gem) == [-6, 4]
     and all(r_.is_integer for r_ in raices_of + raices_gem)
     and g.subs(t, 5) == 0 and gg.subs(t, 4) == 0
     and sp.factor(g) == (t - 5) * (t + 3) and sp.factor(gg) == (t - 4) * (t + 6),
     "gemela: conserva la propiedad del oficial (raíz común t = a del numerador t − a y del denominador, que factoriza en enteros: (t − 4)(t + 6), como (t − 5)(t + 3))")

# ---------------------------------------------------------------------------------------------
# Combinada (CAL.LIM + ALG.RESTO): R(x) = (x³ − 3x² + 4)/(x³ − 4x² + 4x), x → 2 (raíz doble) y x → 0
# ---------------------------------------------------------------------------------------------
Pc = x**3 - 3 * x**2 + 4
Dc = x**3 - 4 * x**2 + 4 * x
Rc = Pc / Dc
V.ok(Pc.subs(x, 2) == 0 and Dc.subs(x, 2) == 0 and sp.diff(Pc, x).subs(x, 2) == 0 and sp.diff(Dc, x).subs(x, 2) == 0
     and sp.diff(Pc, x, 2).subs(x, 2) != 0 and sp.diff(Dc, x, 2).subs(x, 2) != 0
     and sp.div(Pc, x - 2, x) == (x**2 - x - 2, 0) and sp.div(x**2 - x - 2, x - 2, x) == (x + 1, 0)
     and sp.factor(Pc) == (x - 2)**2 * (x + 1) and sp.factor(Dc) == x * (x - 2)**2,
     "combinada (1): P y D tienen raíz doble en x = 2 (valor y derivada nulos, segunda derivada no nula); dos Ruffini dan P = (x − 2)²(x + 1) y D = x(x − 2)²")
V.ok(sp.cancel(Rc) == (x + 1) / x and sp.simplify(Rc - (x + 1) / x) == 0
     and sp.simplify(Pc.subs(x, 3) / Dc.subs(x, 3) - R(4, 3)) == 0
     and sp.simplify(Pc.subs(x, R(1, 2)) / Dc.subs(x, R(1, 2)) - 3) == 0,
     "combinada (1): para x ≠ 0 y x ≠ 2, P/D = (x + 1)/x (comprobado también en x = 3 y x = 1/2)",
     en=("respuestas:combinada", r"(x - 2)^2(x + 1)}{x(x - 2)^2}"))
lim2 = sp.limit(Rc, x, 2)
V.ok(lim2 == R(3, 2) and sp.limit((x + 1) / x, x, 2) == R(3, 2) and R(2 + 1, 2) == R(3, 2)
     and sp.limit(Rc, x, 2, "+") == sp.limit(Rc, x, 2, "-") == R(3, 2),
     "combinada (1): lim_{x→2} R(x) = lim (x + 1)/x = 3/2 (los dos límites laterales coinciden)",
     en=("respuestas:combinada", r"\lim_{x \to 2} \dfrac{x + 1}{x}"))
V.ok(sp.expand(sp.diff(Pc, x, 2) - (6 * x - 6)) == 0 and sp.expand(sp.diff(Dc, x, 2) - (6 * x - 8)) == 0
     and sp.diff(Pc, x, 2).subs(x, 2) / sp.diff(Dc, x, 2).subs(x, 2) == R(3, 2) == lim2,
     "combinada (1), comprobación: P″(2)/D″(2) = 6/4 = 3/2 (regla de L'Hôpital dos veces, por la raíz doble)")
V.ok(Pc.subs(x, 0) == 4 and Dc.subs(x, 0) == 0 and Pc.subs(x, 0) != 0,
     "combinada (2): en x = 0, P(0) = 4 ≠ 0 y D(0) = 0 (no es 0/0)")
V.ok(sp.simplify(Rc - (1 + 1 / x)) == 0 and sp.simplify(sp.cancel(Rc) - (1 + 1 / x)) == 0,
     "combinada (2): para x ≠ 0 y x ≠ 2, P/D = (x + 1)/x = 1 + 1/x",
     en=("respuestas:combinada", r"= 1 + \dfrac{1}{x}"))
V.ok(sp.limit(Rc, x, 0, "+") == sp.oo and sp.limit(Rc, x, 0, "-") == -sp.oo
     and sp.limit(1 / x, x, 0, "+") == sp.oo and sp.limit(1 / x, x, 0, "-") == -sp.oo,
     "combinada (2): lim_{x→0+} R = +∞ y lim_{x→0−} R = −∞",
     en=("respuestas:combinada", r"si $x \to 0^{-}$, tiende a $-\infty$"))
V.ok(sp.limit(Rc, x, 0, "+") != sp.limit(Rc, x, 0, "-") and sp.limit(Rc, x, 0, "+") == sp.oo
     and not sp.limit(Rc, x, 0, "-").is_finite,
     "combinada (2): los límites laterales no coinciden y ninguno es finito: no existe lim_{x→0} R",
     en=("respuestas:combinada", r"$ no existe"))
# «Si se obtuvo 0»: tras cancelar un solo (x − 2) queda (x² − x − 2)/(x² − 2x), que sigue siendo 0/0 en x = 2
Pc1 = sp.cancel(Pc / (x - 2))
Dc1 = sp.cancel(Dc / (x - 2))
V.ok(sp.expand(Pc1 - (x**2 - x - 2)) == 0 and sp.expand(Dc1 - (x**2 - 2 * x)) == 0
     and Pc1.subs(x, 2) == 0 and Dc1.subs(x, 2) == 0 and lim2 != 0,
     "combinada, «Si se obtuvo 0»: con un solo (x − 2) cancelado, (x² − x − 2)/(x² − 2x) sigue siendo 0/0 en x = 2, y el límite es 3/2, no 0")
V.ok(sp.limit(Rc, x, 0, "-") == -sp.oo and sp.limit(Rc, x, 0, "+") == sp.oo,
     "combinada, «Si se obtuvo +∞ en (2)»: por la izquierda R → −∞ y no hay límite")
V.ok(oficiales_con_clave([lim2]) == [] and oficiales_con_casilla(lim2) == [],
     "combinada: la respuesta 3/2 no es la clave de ningún oficial")

# ---------------------------------------------------------------------------------------------
# Inversa (CAL.LIM): L(a) = lim_{t→a} (t − a)/(t² − t − 12)
# ---------------------------------------------------------------------------------------------
gi = t**2 - t - 12
a_ = sp.Symbol("a_", real=True)


def L_de(av):
    return sp.limit((t - av) / gi, t, av)


V.ok(sp.factor(gi) == (t - 4) * (t + 3) and 4 + (-3) == 1 and 4 * (-3) == -12 and sorted(sp.solve(gi, t)) == [-3, 4],
     "inversa: t² − t − 12 = (t − 4)(t + 3), raíces −3 y 4")
muestra = [R(n_, 2) for n_ in range(-24, 25)]  # malla de 1/2 entre −12 y 12: contiene 4 y −3
sin_raiz = [av for av in muestra if gi.subs(t, av) != 0]
V.ok(sp.simplify(((t - a_) / gi).subs(t, a_) - 0) == 0 and all(L_de(av) == 0 for av in sin_raiz)
     and len(sin_raiz) == len(muestra) - 2,
     "inversa (1): si g(a) ≠ 0, el cociente es continuo en t = a y L(a) = (a − a)/g(a) = 0 (comprobado con 47 valores de a)",
     en=("respuestas:inversa", r"\M{L(a) = \dfrac{a - a}{g(a)} = 0}"))
V.ok(R(-1, 7) != 0 and sorted(sp.solve(gi.subs(t, a_), a_)) == [-3, 4] and L_de(4) != 0 and L_de(-3) != 0
     and all(L_de(av) == 0 for av in sin_raiz),
     "inversa (1): L(a) ≠ 0 exige g(a) = 0, es decir, a = 4 o a = −3",
     en=("respuestas:inversa", r"hace falta $g(a) = 0$, es decir, $a = 4$ o $a = -3$"))
V.ok(sp.cancel((t - 4) / gi) == 1 / (t + 3) and L_de(4) == R(1, 7) and R(1, 4 + 3) == R(1, 7),
     "inversa (1): con a = 4, (t − 4)/g = 1/(t + 3) y L(4) = 1/7",
     en=("respuestas:inversa", r"y $L(4) = \frac{1}{4 + 3} = \frac{1}{7}$"))
V.ok(sp.cancel((t + 3) / gi) == 1 / (t - 4) and L_de(-3) == R(-1, 7) and R(1, -3 - 4) == R(-1, 7),
     "inversa (1): con a = −3, (t + 3)/g = 1/(t − 4) y L(−3) = −1/7",
     en=("respuestas:inversa", r"y $L(-3) = \frac{1}{-3 - 4} = -\frac{1}{7}$"))
a_sol_inv = [av for av in muestra if L_de(av) == R(-1, 7)]
V.ok(a_sol_inv == [-3],
     "inversa (1): entre los valores de a de la malla de 1/2 (−12 a 12), solo a = −3 da L(a) = −1/7; la única solución",
     en=("respuestas:inversa", r"es la única solución"))
gip = sp.diff(gi, t)
V.ok(gip == 2 * t - 1 and gip.subs(t, -3) == -7 and gip.subs(t, 4) == 7
     and 1 / gip.subs(t, -3) == L_de(-3) == R(-1, 7) and 1 / gip.subs(t, 4) == L_de(4)
     and gip.subs(t, -3) != 0 and gip.subs(t, 4) != 0,
     "inversa (1), comprobación: g′(t) = 2t − 1, g′(−3) = −7 y 1/g′(a) coincide con L(a) en las dos raíces (g′ ≠ 0 en ambas)",
     en=("respuestas:inversa", r"Comprobación: $g'(t) = 2t - 1$"))
V.ok(all(L_de(av) == 0 for av in sin_raiz) and L_de(4) == R(1, 7) and L_de(-3) == R(-1, 7),
     "inversa (2): L(a) = 0 si a ≠ 4, −3; L(4) = 1/7 y L(−3) = −1/7",
     en=("respuestas:inversa", r"(2) $L(a) = 0$ si $a \neq 4$ y $a \neq -3$"))
valores_L = {L_de(av) for av in muestra}
V.ok(valores_L == {R(-1, 7), 0, R(1, 7)} and sum(1 for av in muestra if L_de(av) == 0) == len(muestra) - 2
     and [av for av in muestra if L_de(av) == R(1, 7)] == [4],
     "inversa (2): el conjunto de valores es {−1/7, 0, 1/7}; el 0 se alcanza en 47 de los 49 valores de la malla (todos salvo 4 y −3) y 1/7 solo en a = 4",
     en=("respuestas:inversa", r"El conjunto de valores es"))
V.ok(L_de(4) == R(1, 7) > 0 and gip.subs(t, 4) == 7 and gip.subs(t, -3) == -7 and L_de(-3) == R(-1, 7)
     and gip.subs(t, 0) == -1,
     "inversa, «Si se obtuvo a = 4»: da +1/7; g′(4) = 7 y g′(−3) = −7 (g′ < 0 no solo en −3: g′(0) = −1)")
V.ok(sorted(sp.solve(gi, t)) == [-3, 4] and L_de(4) != R(-1, 7) and L_de(-3) == R(-1, 7),
     "inversa, «Si se obtuvo a = 4 o a = −3»: las dos anulan g, pero solo a = −3 da −1/7")
V.ok(oficiales_con_clave([-3, R(-1, 7)]) == [] and oficiales_con_clave([R(1, 7), R(-1, 7), 0]) == []
     and oficiales_con_casilla(R(-1, 7)) == [] and oficiales_con_casilla(R(1, 7)) == [],
     "inversa: las respuestas (−1/7, 0 y 1/7, y el par a = −3 con −1/7) no son la clave de ningún oficial "
     f"(el −3 suelto coincide con la clave de {oficiales_con_casilla(-3)}, sin relación de contenido)")

# ---------------------------------------------------------------------------------------------
# Intención (CAL.LIM): R(t) = (t − 5)/(t² − 2t − 15), raíz común t = 5 y denominador (t − 5)(t + 3)
# ---------------------------------------------------------------------------------------------
Ri = (t - 5) / g
hi = t**2 - 3 * t - 5
V.ok(sp.solve(t - 5, t) == [5] and sorted(sp.solve(g, t)) == [-3, 5]
     and set(sp.solve(t - 5, t)) & set(sp.solve(g, t)) == {5},
     "intención (1): el numerador se anula solo en 5 y el denominador en 5 y −3; solo a = 5 los anula a la vez",
     en=[("respuestas:intencion", "El numerador $t - 5$ se anula solo en $t = 5$"),
         ("respuestas:intencion", "se anula en $t = 5$ y en $t = -3$")])
V.ok(sp.limit(Ri, t, 5) == R(1, 8)
     and sp.limit(Ri, t, 5) == sp.limit(1 / (t + 3), t, 5),
     "intención (1): en a = 5 aparece 0/0 y el límite es 1/8 (el del problema)",
     en=("respuestas:intencion", r"allí aparece $\frac{0}{0}$"))
V.ok(g.subs(t, -3) == 0 and (t - 5).subs(t, -3) == -8 and (t - 5).subs(t, -3) != 0,
     "intención (1): en a = −3 el denominador se anula y el numerador vale −8 ≠ 0",
     en=("respuestas:intencion", r"$-3 - 5 = -8 \neq 0$"))
V.ok(sp.cancel(Ri) == 1 / (t + 3) and sp.factor(g) == (t - 5) * (t + 3)
     and all(r_.is_integer for r_ in sp.solve(g, t)),
     "intención: la propiedad de los números: raíz 5 común y denominador (t − 5)(t + 3) con raíces enteras",
     en=("respuestas:intencion", "Propiedad de los números del problema"))
V.ok(Ri.subs(t, 3) == R(1, 6) and sp.limit(Ri, t, 3) == R(1, 6) and g.subs(t, 3) == -12 and g.subs(t, 3) != 0
     and g.subs(t, 1) == -16 and Ri.subs(t, 1) == R(1, 4) and sp.limit(Ri, t, 1) == R(1, 4),
     "intención (2): R(3) = −2/(−12) = 1/6 y R(1) = −4/(−16) = 1/4, ambos por sustitución (denominador ≠ 0)",
     en=[("respuestas:intencion", "Con $a = 3$"), ("respuestas:intencion", "Con $a = 1$")])
V.ok(all(sp.limit(Ri, t, av) == (1 / (t + 3)).subs(t, av) for av in (3, 1, 0, 2, 4, -1))
     and sp.simplify(Ri - 1 / (t + 3)) == 0 and (1 / (t + 3)).subs(t, 3) == R(1, 6) and (1 / (t + 3)).subs(t, 1) == R(1, 4),
     "intención (2), comprobación: R(t) = 1/(t + 3) para t ≠ 5, −3, y vale 1/6 en 3 y 1/4 en 1 (también en 0, 2, 4, −1 por sustitución)",
     en=("respuestas:intencion", "Comprobación: para $t \\neq 5$ y $t \\neq -3$"))
V.ok(sp.limit(Ri, t, -3, "+") == sp.oo and sp.limit(Ri, t, -3, "-") == -sp.oo and (t - 5).subs(t, -3) != 0,
     "intención (2): en a = −3, R(t) = 1/(t + 3) → +∞ por la derecha y → −∞ por la izquierda: no hay límite finito",
     en=("respuestas:intencion", r"crece sin cota en valor absoluto"))
V.ok(hi.subs(t, 5) == 5 and hi.subs(t, 5) != 0 and (t - 5).subs(t, 5) == 0 and 25 - 15 - 5 == 5,
     "intención (3): h(5) = 25 − 15 − 5 = 5 ≠ 0, mientras que el numerador vale 0",
     en=("respuestas:intencion", r"$h(5) = 25 - 15 - 5 = 5 \neq 0$"))
V.ok(sp.limit((t - 5) / hi, t, 5) == 0 and sp.limit((t - 5) / hi, t, 5) != sp.limit(Ri, t, 5),
     "intención (3): lim_{t→5} (t − 5)/(t² − 3t − 5) = 0/5 = 0 (no 1/8)",
     en=("respuestas:intencion", r"\lim_{t \to 5} \dfrac{t - 5}{h(t)} = \dfrac{0}{5} = 0"))
V.ok(sp.discriminant(hi, t) == 29 == 9 + 20 and not sp.sqrt(29).is_rational
     and sorted(sp.solve(hi, t)) == [R(3, 2) - sp.sqrt(29) / 2, R(3, 2) + sp.sqrt(29) / 2]
     and 5 not in sp.solve(hi, t) and not any(r_.is_rational for r_ in sp.solve(hi, t)),
     "intención (3): el discriminante de h es 9 + 20 = 29, que no es un cuadrado; raíces (3 ± √29)/2, ninguna igual a 5",
     en=("respuestas:intencion", "El discriminante de $h$ es $9 + 20 = 29$"))
V.ok(g.subs(t, 5) == 0 and hi.subs(t, 5) != 0
     and sp.limit((t - 5) / hi, t, 5) == 0 and sp.limit(Ri, t, 5) == R(1, 8),
     "intención: la propiedad (5 raíz común) se cumple con g y no con h: el contraejemplo cambia el límite de 1/8 a 0")
V.ok(sp.limit(Ri, t, 5) == R(1, 8) and sp.limit(Ri, t, -3, "+") == sp.oo and sp.limit(Ri, t, -3, "-") == -sp.oo
     and g.subs(t, -3) == 0 and (t - 5).subs(t, -3) == -8,
     "intención, «Si se obtuvo a = 5 y a = −3»: en −3 es −8/0, no 0/0")
V.ok(hi.subs(t, 5) == 5 and sp.limit((t - 5) / hi, t, 5) == 0,
     "intención, «Si se obtuvo forma 0/0 en (3)»: h(5) = 5 ≠ 0, el cociente vale 0/5 = 0")
V.ok(oficiales_con_clave([R(1, 6), R(1, 4)]) == [] and oficiales_con_casilla(R(1, 6)) == []
     and oficiales_con_casilla(R(1, 4)) == [] and oficiales_con_casilla(0) == [],
     "intención: las respuestas 1/6, 1/4 y el 0 de (3) no son la clave de ningún oficial "
     f"(el 5 de (1) coincide con la clave de {oficiales_con_casilla(5)}, sin relación de contenido)")


V.fin()
