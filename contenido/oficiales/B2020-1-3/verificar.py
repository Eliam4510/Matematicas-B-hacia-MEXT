"""Verificación de MEXT 2020 · Sección 1 · Pregunta 3 (B2020-1-3).

El número de soluciones reales de x⁴ + ax² + b = 0 se cuenta con una secuencia de Sturm
(Poly.count_roots, raíces distintas), y la caracterización «exactamente dos ⇔ b = a²/4, a < 0»
se contrasta con una malla de pares (a, b). Las desigualdades con letras se cubren con SymPy
(solveset, límites, factorizaciones). El Para profundizar se comprueba por fuerza bruta con
parámetros racionales y raíces exactas.

Uso:  python contenido/oficiales/B2020-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, b, t, k, m, u, h = V.simbolos("x a b t k m u h")
R = sp.S.Reals
Q = sp.Rational
techo = sp.ceiling
datos = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def nsol(av, bv):
    """Número de soluciones reales distintas de x⁴ + a x² + b = 0 (a, b racionales)."""
    return sp.Poly(x**4 + av * x**2 + bv, x).count_roots()


def signo(expr):
    """Signo exacto de un número algebraico real (con tolerancia numérica si SymPy no decide)."""
    v = sp.N(expr, 60)
    return 0 if abs(v) < sp.Float("1e-40") else (1 if v > 0 else -1)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**4 + a * x**2 + b
V.ok(sp.expand(f - (t**2 + a * t + b).subs(t, x**2)) == 0 and sp.simplify(sp.Poly(f, x).degree()) == 4,
     "t = x²: x⁴ + ax² + b = t² + at + b", en=("solucion", r"\M{x^4 + ax^2 + b = 0 \iff t^2 + at + b = 0}"))
V.ok(nsol(-2, 1) == 2 and nsol(-1, 0) == 3 and nsol(1, 0) == 1 and nsol(0, 0) == 1 and nsol(1, 1) == 0
     and sorted(sp.solve(x**2 - 3, x)) == [-sp.sqrt(3), sp.sqrt(3)] and sp.solve(x**2, x) == [0],
     "t > 0 da dos x = ±√t; t = 0 da x = 0; t < 0 ninguna (ejemplos: (−2, 1) → 2; (−1, 0) → 3; (1, 0) → 1; (1, 1) → 0)",
     en=("solucion", "Cada raíz $t > 0$ da dos soluciones"))
V.confirmar("solucion", "D", sp.expand(sp.discriminant(t**2 + a * t + b, t)))
V.ok(all(nsol(av, bv) == 0 for av, bv in product(range(-4, 5), range(0, 8)) if av**2 - 4 * bv < 0 and bv >= 0),
     "D < 0 ⇒ ninguna solución (malla a ∈ [−4, 4], b ∈ [0, 7])", en=("solucion", "Si $D < 0$, no hay raíces"))
V.ok(all(nsol(av, 0) == 3 for av in (-1, -2, -4, -9)) and all(nsol(av, 0) == 1 for av in (0, 1, 2, 5))
     and sorted(sp.solve(x**4 - 4 * x**2, x)) == [-2, 0, 2],
     "b = 0: raíces t = 0 y t = −a; a < 0 → tres soluciones (0 y ±√−a); a ≥ 0 → solo x = 0",
     en=("solucion", "Si $b = 0$, las raíces son"))
V.ok(sp.expand((t - sp.Symbol("t1")) * (t - sp.Symbol("t2")) - (t**2 - (sp.Symbol("t1") + sp.Symbol("t2")) * t + sp.Symbol("t1") * sp.Symbol("t2"))) == 0
     and all(nsol(av, bv) == (4 if av < 0 else 0) for av, bv in product(range(-9, 10), range(1, 20))
             if av != 0 and bv > 0 and av**2 - 4 * bv > 0),
     "b > 0 y D > 0: raíces de igual signo (t₁t₂ = b > 0, t₁ + t₂ = −a): cuatro si a < 0, ninguna si a > 0",
     en=("solucion", "Si $b > 0$ y $D > 0$"))
V.ok(all(nsol(av, Q(av**2, 4)) == (2 if av < 0 else 0 if av > 0 else 1) for av in range(-8, 9)) and sp.solve(t**2 - 2 * t + 1, t) == [1],
     "b > 0 y D = 0: raíz doble t = −a/2; dos soluciones si y solo si −a/2 > 0 (a ≠ 0)",
     en=("solucion", "Si $b > 0$ y $D = 0$"))
# Caracterización exacta con una malla: b ≥ 0, exactamente dos soluciones ⇔ b = a²/4 y a < 0
malla = [(Q(i, 4), Q(j, 8)) for i in range(-32, 33) for j in range(0, 129)]
dos = {(av, bv) for av, bv in malla if nsol(av, bv) == 2}
V.ok(dos == {(av, bv) for av, bv in malla if bv == av**2 / 4 and av < 0} and len(dos) > 0,
     f"exactamente dos ⇔ b = a²/4 y a < 0 (malla de {len(malla)} pares con b ≥ 0; {len(dos)} cumplen)",
     en=("solucion", "Exactamente dos soluciones si y solo si"))
V.ok(sp.expand(f.subs({a: -2, b: 1}) - (x**2 - 1)**2) == 0 and sorted(sp.solve(f.subs({a: -2, b: 1}), x)) == [-1, 1],
     "a = −2, b = 1: x⁴ − 2x² + 1 = (x² − 1)², soluciones ±1 (ejemplo de la caracterización)")

# Primera casilla
suma = a + 2 * a**2 / 4
V.ok(sp.expand(suma - (a + a**2 / 2)) == 0 and sp.expand(suma - (Q(1, 2) * (a + 1)**2 - Q(1, 2))) == 0,
     "a + 2b = a + a²/2 = ½(a + 1)² − ½", en=("solucion", r"$a + 2b = a + \frac{a^2}{2} = \frac{1}{2}(a + 1)^2 - \frac{1}{2}$"))
a_min = sp.solve(sp.diff(suma, a), a)[0]
V.ok(a_min < 0 and sp.diff(suma, a, 2) > 0 and suma.subs(a, a_min) == Q(-1, 2),
     "vértice a = −1 < 0 (dentro del dominio): mínimo −1/2",
     en=("solucion", r"El mínimo es $-\frac{1}{2}$, en $a = -1 < 0$"))
V.confirmar("solucion", "a_min", a_min)
V.confirmar("solucion", "b_min", Q(a_min**2, 4))
V.ok(sp.expand(x**4 - x**2 + Q(1, 4) - (x**2 - Q(1, 2))**2) == 0 and sorted(sp.solve(x**4 - x**2 + Q(1, 4), x)) == [-1 / sp.sqrt(2), 1 / sp.sqrt(2)]
     and nsol(-1, Q(1, 4)) == 2,
     "a = −1, b = 1/4: x⁴ − x² + 1/4 = (x² − 1/2)², soluciones ±1/√2 (exactamente dos)",
     en=("solucion", r"Comprobación: $x^4 - x^2 + \frac{1}{4}"))
# Segunda casilla
dif = a - a**2 / 4
V.ok(sp.expand(dif - (1 - Q(1, 4) * (a - 2)**2)) == 0, "a − b = a − a²/4 = 1 − ¼(a − 2)²",
     en=("solucion", r"$a - b = a - \frac{a^2}{4} = 1 - \frac{1}{4}(a - 2)^2$"))
V.ok(sp.Interval.open(-sp.oo, 0).is_subset(sp.solveset((a - 2)**2 > 4, a, R))
     and sp.solveset(dif < 0, a, R) == sp.Union(sp.Interval.open(-sp.oo, 0), sp.Interval.open(4, sp.oo)),
     "con a < 0: (a − 2)² > 4, de donde a − b < 0 (a − 2 < −2)", en=("solucion", "Con $a < 0$: $(a - 2)^2 > 4$"))
V.ok(sp.limit(dif, a, 0, "-") == 0 and all(dif.subs(a, -Q(1, 10**n)) < 0 for n in range(1, 8)),
     "a → 0⁻: a − b → 0 sin llegar (toma valores negativos tan próximos a 0 como se quiera)",
     en=("solucion", r"Si $a \to 0^-$, $a - b \to 0$ sin llegar"))
V.ok(all(techo(dif.subs(a, av)) <= 0 for av in [-Q(n, 7) for n in range(1, 400)]),
     "a − b < 0 ⇒ ⌈a − b⌉ ≤ 0 (malla de a < 0)", en=("solucion", r"de donde $a - b < 0$ y $\lceil a - b \rceil \le 0$"))
raiz1 = 2 - 2 * sp.sqrt(2)
# (basta a − b < 0 y un valor con techo 0: la Solución no necesita la fila «a − b > −1 ⇔ …» ni la de 2 − 2√2 < a < 0)
V.ok(dif.subs(a, Q(-1, 2)) == Q(-9, 16) and Q(-1, 2)**2 / 4 == Q(1, 16) and techo(Q(-9, 16)) == 0 and nsol(Q(-1, 2), Q(1, 16)) == 2,
     "a = −1/2, b = 1/16: a − b = −9/16, ⌈−9/16⌉ = 0 y la ecuación tiene exactamente dos soluciones",
     en=("solucion", r"Por ejemplo, $a = -\frac{1}{2}$ y $b = \frac{1}{16}$"))
# Máximo del techo sobre una malla fina de a < 0 (independiente del razonamiento)
V.ok(max(techo(dif.subs(a, -Q(n, 100))) for n in range(1, 2000)) == 0
     and min(a_ + 2 * (a_**2 / 4) for a_ in [-Q(n, 100) for n in range(1, 2000)]) >= Q(-1, 2),
     "malla de a < 0 (hasta −20): máx ⌈a − b⌉ = 0 y a + 2b ≥ −1/2")
V.clave([suma.subs(a, a_min), max(techo(dif.subs(a, -Q(n, 100))) for n in range(1, 2000))])
V.ok(float(V.fila["puntos"]) / int(V.fila["casillas"]) == 5.0, "nota de la respuesta: 5 puntos por casilla, 10 en total")

# Figura (figuras/solucion.tex): ventana a ∈ [−3.3, 0.9], b ∈ [−0.55, 2.9]
recta = -a / 2 - Q(1, 4)
V.ok(sp.expand(2 * (-a / 2 - Q(1, 4)) + a) == Q(-1, 2) and recta.subs(a, -1) == Q(1, 4) and (a**2 / 4).subs(a, -1) == Q(1, 4)
     and sp.diff(a**2 / 4, a).subs(a, -1) == sp.diff(recta, a),
     "figura: la recta a + 2b = −1/2 es b = −a/2 − 1/4 y toca el arco en (−1, 1/4) con la misma pendiente −1/2 (pie de la figura)")
V.ok(all(-0.55 <= float(v) <= 2.9 for v in [(-3.3)**2 / 4, recta.subs(a, -3.3), recta.subs(a, 0.3), 0.25, 2.35])
     and (-1.75)**2 / 4 < 2.35 - 0.3,
     "figura: el arco (hasta b = 2.72), la recta (de b = 1.4 a −0.4) y el rótulo b = a²/4 en (−1.75, 2.35) caben en la ventana")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Sin b ≥ 0
g = t**2 + a * t + b
V.ok(all(nsol(av, bv) == 2 for av, bv in product(range(-6, 7), range(-8, 0))) and g.subs(t, 0) == b
     and sp.limit(g.subs({a: 1, b: -1}), t, sp.oo) == sp.oo and sp.limit(g.subs({a: 1, b: -1}), t, -sp.oo) == sp.oo,
     "b < 0: g(0) = b < 0 y g → +∞ en ±∞: una raíz positiva y otra negativa; dos soluciones (malla a ∈ [−6, 6], b ∈ [−8, −1])",
)
V.ok(all(nsol(0, -n) == 2 and (0 + 2 * (-n)) == -2 * n for n in (1, 5, 100)) and sorted(sp.solve(x**4 - 5, x)) == [-5**Q(1, 4), 5**Q(1, 4)],
     "a = 0, b = −N: x⁴ = N tiene dos soluciones y a + 2b = −2N no tiene cota inferior")
# 2.2 Supremo no alcanzado
hh = a - a**2 / 4
V.ok(sp.diff(hh, a) == 1 - a / 2 and all(sp.diff(hh, a).subs(a, av) > 0 for av in (-5, -1, 0, 1)),
     "h′(a) = 1 − a/2 > 0 para a < 2: a − b crece en todo a < 0 (Discusión, apartado 2: «crece hacia su supremo»)")
V.ok(sp.limit(hh, a, 0, "-") == 0 and not any(hh.subs(a, -Q(1, 10**n)) == 0 for n in range(1, 9)),
     "supremo de a − b en a < 0 es lím_{a→0⁻} = 0, sin ser un valor (Discusión, apartado 2)")
V.ok(all(-1 < hh.subs(a, av) < 0 and techo(hh.subs(a, av)) == 0 for av in [raiz1 + (-raiz1) * Q(n, 50) for n in range(1, 50)]),
     "en 2 − 2√2 < a < 0, a − b ∈ (−1, 0) y ⌈a − b⌉ = 0: el techo alcanza su máximo 0")
V.ok(all(techo(M - Q(1, 10**9)) == techo(M) for M in (Q(0), Q(1, 2), Q(3), Q(-3, 2), Q(7, 3), Q(-2))),
     "en general: si f se acerca a su supremo M, el máximo de ⌈f⌉ es ⌈M⌉ (M = 0, 1/2, 3, −3/2, 7/3, −2)")
# 2.3 Métodos
V.ok(sp.expand(a + 2 * a**2 / 4 - (Q(1, 2) * (a + 1)**2 - Q(1, 2))) == 0 and sp.solve(sp.diff(suma, a), a) == [-1],
     "método directo: a + 2b = ½(a + 1)² − ½, mínimo −1/2 en a = −1",
     en=("solucion", r"Con $b = a^2/4$ y $a < 0$: $a + 2b = \frac{1}{2}(a + 1)^2 - \frac{1}{2}$ y"))
V.ok(sp.expand(a - a**2 / 4 - (1 - Q(1, 4) * (a - 2)**2)) == 0 and all(hh.subs(a, av) < 0 for av in (-3, -1, -Q(1, 100))),
     "método directo: a − b = 1 − ¼(a − 2)² < 0 para a < 0, supremo 0",
     en=("solucion", r"y $a - b = 1 - \frac{1}{4}(a - 2)^2 < 0$"))
eq = sp.expand(a + a**2 / 2 - k)
V.ok(sp.expand(eq - (a**2 + 2 * a - 2 * k) / 2) == 0 and sp.solve(sp.Eq(a + a**2 / 2, k), a) == sp.solve(sp.Eq(a**2 + 2 * a - 2 * k, 0), a),
     "método general: a + a²/2 = k ⇔ a² + 2a − 2k = 0 (sustituir b = a²/4 en a + 2b = k)",
     en=("solucion", r"$a + 2b = k$ corta el arco si"))
V.ok(sp.expand(sp.discriminant(a**2 + 2 * a - 2 * k, a) / 4 - (1 + 2 * k)) == 0 and sp.solveset(1 + 2 * k >= 0, k, R) == sp.Interval(Q(-1, 2), sp.oo),
     "método general: D/4 = 1 + 2k ≥ 0 ⇔ k ≥ −1/2", en=("solucion", r"$\frac{D}{4} = 1 + 2k \ge 0 \iff k \ge -\frac{1}{2}$"))
V.confirmar("solucion", "k", sp.solve(1 + 2 * k, k)[0])
V.ok(sp.solve(a**2 + 2 * a + 1, a) == [-1] and -1 < 0, "método general: con k = −1/2 la raíz doble es a = −1 < 0 (el punto está en el arco)",
     en=("solucion", r"con $k = -\frac{1}{2}$ la raíz doble es $a = -1 < 0$"))

# El método de las rectas de nivel es alternativo (no más general que la tabla de casos de la Solución)
# y debe mostrar que la tangencia de a − b = k cae fuera del arco
V.ok(sp.expand(a - a**2 / 4 - k - (-(a**2 - 4 * a + 4 * k) / 4)) == 0
     and sorted(sp.solve(a**2 - 4 * a + 4 * k, a), key=str) == sorted([2 - 2 * sp.sqrt(1 - k), 2 + 2 * sp.sqrt(1 - k)], key=str),
     "a − b = k ⇔ a − a²/4 = k ⇔ a² − 4a + 4k = 0 (sustituir b = a²/4 y multiplicar por −4)",
     en=("solucion", r"$a - b = k$ corta el arco si $a^2 - 4a + 4k = 0$ tiene raíz $a < 0$"))
ok_negativa = True
for kk in [Q(n, 8) for n in range(-40, 17)]:
    raices = sp.solve(a**2 - 4 * a + 4 * kk, a)
    hay_negativa = any(signo(rr) < 0 for rr in raices if sp.im(rr) == 0)
    ok_negativa &= (hay_negativa == (kk < 0))
V.ok(ok_negativa and sp.expand((a**2 - 4 * a + 4 * k).subs(a, 0)) == 4 * k and sp.expand(4 - 4) == 0,
     "a² − 4a + 4k = 0: suma de raíces 4 > 0 y producto 4k; hay raíz negativa si y solo si 4k < 0 (k ∈ [−5, 2], paso 1/8)")
V.ok(sp.discriminant(a**2 - 4 * a + 4 * k, a) == 16 - 16 * k and sp.solve(sp.Eq(16 - 16 * k, 0), k) == [1]
     and sp.solve(a**2 - 4 * a + 4, a) == [2] and 2 > 0 and sp.solve(sp.diff(dif, a), a) == [2] and dif.subs(a, 2) == 1,
     "tangencia de a − b = k: D = 16 − 16k = 0 ⇔ k = 1, con a = 2 > 0, fuera del arco (a < 0); es el máximo 1 de la Trampa",
     en=("solucion", "tangencia ($k = 1$, $a = 2$) fuera del arco"))
V.ok(all(dif.subs(a, av) < 0 for av in [-Q(n, 3) for n in range(1, 600)])
     and all(any(abs(dif.subs(a, av) - kk) == 0 for av in sp.solve(a**2 - 4 * a + 4 * kk, a) if sp.im(av) == 0 and signo(av) < 0)
             for kk in (-5, -1, -Q(1, 3), -Q(1, 100))),
     "a − b recorre (−∞, 0) sobre el arco: es negativa para a < 0 y cada k < 0 se alcanza con una raíz negativa")

# Remisiones (Generalización y matemática detrás)
import comun  # noqa: E402
_csv = {rr["id"]: rr for rr in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
uu = V.simbolos("uu")[0]
sol18 = sp.solve(sp.Eq(4 * uu - 1 / uu + 3, 0), uu)
V.ok(sorted(sol18) == [-1, Q(1, 4)] and sp.expand(2**(x + 2) - 2**(-x) + 3).subs(x, -2) == 0
     and [r_ for r_ in sol18 if r_ > 0] == [Q(1, 4)] and sp.log(Q(1, 4), 2) == -2 and _csv["B2018-1-2"]["clave"].strip() == "-2",
     "B2018-1-2: con u = 2^x > 0, 4u − 1/u + 3 = 0 da u = 1/4 o u = −1; se descarta u = −1 y x = −2 (clave oficial)")
V.ok(2**0 == 1 and sp.simplify(2**sp.log(7, 2) - 7) == 0
     and "log_2 7" in _csv["B2014-3"]["enunciado"] and "X^3 - 9X^2 + 15X" in _csv["B2014-3"]["clave"],
     "B2014-3: x ∈ [0, log₂ 7] fija X = 2^x ∈ [1, 7] (el dominio de la variable sustituida)")
ua, ub, up = V.simbolos("ua ub up")
cu = sp.expand((uu + sp.log(ua, 10)) * (uu + sp.log(ub, 10)) + 1)
V.ok(sp.simplify(sp.discriminant(cu, uu) - ((sp.log(ub, 10) - sp.log(ua, 10))**2 - 4)) == 0
     and "100" in _csv["B2015-1-1"]["clave"] and "1}{100}" in _csv["B2015-1-1"]["clave"],
     "B2015-1-1: con u = log₁₀ x (recorre todos los reales), la condición es D = (log b − log a)² − 4 ≥ 0 (clave oficial 100, 1/100)")
tt_ = sp.Symbol("tt_")
f1311 = (2 + tt_) * (5 - tt_)
V.ok(sp.expand(f1311 - (-tt_**2 + 3 * tt_ + 10)) == 0 and sp.solve(sp.diff(f1311, tt_), tt_) == [Q(3, 2)] and Q(3, 2) > 1
     and min(f1311.subs(tt_, -1), f1311.subs(tt_, 1)) == 6 and _csv["B2013-1-1"]["clave"].strip() == "6",
     "B2013-1-1: t = sin x ∈ [−1, 1]; el vértice t = 3/2 queda fuera del dominio y el extremo está en el borde (6, clave oficial)")

# Regla 2 de «Lo que te llevas» (la hipótesis b ≥ 0 es necesaria). Malla de a y b
# racionales, con los puntos del arco b = a²/4 añadidos: con b ≥ 0, dos soluciones ⇔ b = a²/4 y a < 0;
# con b < 0, siempre dos (sin b ≥ 0, «dos ⇔ b = a²/4, a < 0» sería falso: a = 0, b = −1 da dos).
_malla = [Q(i, 2) for i in range(-12, 13)]
_pares = {(av, bv) for av in _malla for bv in _malla} | {(av, av**2 / 4) for av in _malla}
V.ok(all((nsol(av, bv) == 2) == (bv == av**2 / 4 and av < 0) for av, bv in _pares if bv >= 0)
     and all(nsol(av, bv) == 2 for av, bv in _pares if bv < 0) and nsol(0, -1) == 2,
     "regla 2: con b ≥ 0, exactamente dos ⇔ b = a²/4 y a < 0; con b < 0, siempre dos (malla de paso 1/2 en [−6, 6]² y el arco)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.expand(a - a**2 / 4 - (1 - Q(1, 4) * (a - 2)**2)) == 0 and sp.solve(sp.diff(a - a**2 / 4, a), a) == [2]
     and techo(1) == 1,
     "Trampa: sin exigir a < 0, a − b = 1 − ¼(a − 2)² ≤ 1 con máximo en a = 2 y ⌈1⌉ = 1")
V.ok(sp.expand(x**4 + 2 * x**2 + 1 - (x**2 + 1)**2) == 0 and nsol(2, 1) == 0 and Q(-2, 2) < 0 and dif.subs(a, -1) < 0,
     "Trampa: con a = 2, b = 1, la ecuación es (x² + 1)² = 0, sin soluciones reales; con a < 0, a − b < 0")
V.ok(all((xv**2 + 1)**2 >= 1 for xv in (-3, -1, 0, Q(1, 2), 2)), "Trampa, comprobación: (x² + 1)² ≥ 1 > 0")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: mín a + 4b y máx ⌈a − 2b + 3⌉ (se elige a + 4b porque con a + 3b la respuesta (−1/3, 3) coincide con la clave de B2006-1-1)
sg = a + 4 * a**2 / 4
a_g = sp.solve(sp.diff(sg, a), a)[0]
V.ok(sp.expand(sg - ((a + Q(1, 2))**2 - Q(1, 4))) == 0 and a_g == Q(-1, 2) < 0 and sg.subs(a, a_g) == Q(-1, 4),
     "gemela: a + 4b = a + a² = (a + 1/2)² − 1/4, mínimo −1/4 en a = −1/2",
     en=[("respuestas", r"\Ini[Mínimo:]{a + 4b}{= a + a^2}"), ("respuestas", r"\Sig{= \left(a + \dfrac{1}{2}\right)^2 - \dfrac{1}{4}}")])
V.confirmar("respuestas", "a_min", a_g)
V.ok(sp.expand(x**4 - Q(1, 2) * x**2 + Q(1, 16) - (x**2 - Q(1, 4))**2) == 0 and nsol(Q(-1, 2), Q(1, 16)) == 2
     and sorted(sp.solve(x**2 - Q(1, 4), x)) == [Q(-1, 2), Q(1, 2)] and Q(-1, 2)**2 / 4 == Q(1, 16),
     "gemela: b = 1/16; x⁴ − (1/2)x² + 1/16 = (x² − 1/4)², dos soluciones ±1/2",
     en=("respuestas", r"\M{x^4 - \dfrac{1}{2}x^2 + \dfrac{1}{16} = \left(x^2 - \dfrac{1}{4}\right)^2}"))
V.ok(sg.subs(a, a_g) == Q(-1, 4) and a_g < 0 and Q(a_g**2, 4) == Q(1, 16),
     "gemela: el mínimo −1/4 se alcanza en a = −1/2 < 0, con b = a²/4 = 1/16",
     en=("respuestas", r"El mínimo es $-\frac{1}{4}$, en $a = -\frac{1}{2} < 0$"))
V.ok(sp.expand(sp.discriminant(t**2 + a * t + b, t) - (a**2 - 4 * b)) == 0 and sp.solve(sp.Eq(a**2 - 4 * b, 0), b) == [a**2 / 4],
     "gemela: raíz doble ⇔ b = a²/4; positiva ⇔ a < 0", en=("respuestas", r"\M{b = \dfrac{a^2}{4},\quad a < 0}"))
cg = a - a**2 / 2
V.ok(sp.expand(cg - (Q(1, 2) - Q(1, 2) * (a - 1)**2)) == 0, "gemela: a − 2b = a − a²/2 = ½ − ½(a − 1)²",
     en=[("respuestas", r"\Ini[Techo:]{a - 2b}{= a - \dfrac{a^2}{2}}"), ("respuestas", r"\Sig{= \dfrac{1}{2} - \dfrac{1}{2}(a - 1)^2}")])
V.ok(all((av - 1)**2 > 1 and cg.subs(a, av) < 0 for av in (-5, -1, -Q(1, 100))) and sp.solveset(cg + 3 < 3, a, R) == sp.Union(sp.Interval.open(-sp.oo, 0), sp.Interval.open(2, sp.oo)),
     "gemela: con a < 0, (a − 1)² > 1, de donde a − 2b < 0 y a − 2b + 3 < 3",
     en=("respuestas", "Con $a < 0$: $(a - 1)^2 > 1$"))
V.ok(sp.solveset(cg + 3 > 2, a, R) == sp.Interval.open(1 - sp.sqrt(3), 1 + sp.sqrt(3)) and sp.expand(-2 * (cg + 1) - (a**2 - 2 * a - 2)) == 0,
     "gemela: a − 2b + 3 > 2 ⇔ a² − 2a − 2 < 0 ⇔ 1 − √3 < a < 1 + √3",
     en=[("respuestas", r"\M{a - 2b + 3 > 2 \iff a^2 - 2a - 2 < 0}"), ("respuestas", r"Las raíces de $a^2 - 2a - 2$ son")])
V.ok(all(2 < cg.subs(a, av) + 3 < 3 and techo(cg.subs(a, av) + 3) == 3 for av in [(1 - sp.sqrt(3)) * Q(n, 20) for n in range(1, 20)])
     and max(techo(cg.subs(a, -Q(n, 100)) + 3) for n in range(1, 2000)) == 3,
     "gemela: en 1 − √3 < a < 0, 2 < a − 2b + 3 < 3 y el techo vale 3; en la malla de a < 0 el máximo es 3",
     en=("respuestas", "Con $1 - \\sqrt{3} < a < 0$"))
V.ok(sg.subs(a, a_g) == Q(-1, 4) and 3 != 0 and Q(-1, 4) != Q(-1, 2), "gemela: respuesta (−1/4, 3), distinta de la del oficial (−1/2, 0)")
V.ok(cg.subs(a, 1) + 3 == Q(7, 2) and techo(Q(7, 2)) == 4 and sp.expand(x**4 + x**2 + Q(1, 4) - (x**2 + Q(1, 2))**2) == 0 and nsol(1, Q(1, 4)) == 0,
     "gemela, «Si se obtuvo»: a = 1, b = 1/4 da 7/2, de techo 4, y la ecuación (x² + 1/2)² = 0 no tiene soluciones reales")

# Variación: x⁴ + ax² + 4 = 0
def cuenta4(av):
    return nsol(av, 4)


rango = [Q(n, 2) for n in range(-24, 25)]
V.ok(all(cuenta4(av) == (4 if av < -4 else 2 if av == -4 else 0) for av in rango),
     "variación: x⁴ + ax² + 4 = 0 tiene 4 soluciones si a < −4, 2 si a = −4 y ninguna si a > −4 (a ∈ [−12, 12], paso 1/2)")
Dv = sp.discriminant(t**2 + a * t + 4, t)
V.confirmar("respuestas", "D", sp.expand(Dv))
V.ok(sp.expand(Dv - (a**2 - 4 * 1 * 4)) == 0 and sp.expand(Dv - (a**2 - 16)) == 0, "variación: D = a² − 4·1·4 = a² − 16",
     en=("respuestas", r"\M{D = a^2 - 4 \cdot 1 \cdot 4 = a^2 - 16}"))
t1, t2 = sp.symbols("t1 t2", real=True)
V.ok(sp.Poly((t - t1) * (t - t2), t).all_coeffs() == [1, -(t1 + t2), t1 * t2]
     and sp.solve([sp.Eq(-(t1 + t2), a), sp.Eq(t1 * t2, 4)], [t1, t2], dict=True) != [],
     "variación: t² + at + 4 = 0: t₁t₂ = 4 > 0 y t₁ + t₂ = −a (Vieta)",
     en=[("respuestas", r"\M{t = x^2:\quad t^2 + at + 4 = 0}"), ("respuestas", r"\M{t_1 t_2 = 4 > 0,\quad t_1 + t_2 = -a}")])
V.ok(all(cuenta4(av) == 4 for av in (-5, -6, -Q(9, 2) - Q(1, 3))) and (sp.solveset(Dv > 0, a, R) & sp.solveset(-a > 0, a, R)) == sp.Interval.open(-sp.oo, -4),
     "variación (1): D > 0 y −a > 0 ⇔ a < −4", en=("respuestas", "(1) Cuatro soluciones"))
V.ok(sp.solve(sp.Eq(Dv, 0), a) == [-4, 4] and cuenta4(-4) == 2 and cuenta4(4) == 0 and -(-4) / 2 == 2,
     "variación (2): D = 0 ⇒ a = ±4; con a = −4 la raíz doble t = 2 > 0 (dos soluciones); con a = 4 es t = −2 (ninguna)",
     en=("respuestas", "(2) Exactamente dos"))
V.ok(sp.expand(x**4 - 4 * x**2 + 4 - (x**2 - 2)**2) == 0 and sorted(sp.solve(x**4 - 4 * x**2 + 4, x)) == [-sp.sqrt(2), sp.sqrt(2)],
     "variación: a = −4: x⁴ − 4x² + 4 = (x² − 2)², soluciones ±√2", en=("respuestas", "Con $a = -4$: $x^4 - 4x^2 + 4"))
V.ok(sp.solveset(Dv < 0, a, R) == sp.Interval.open(-4, 4) and (sp.solveset(Dv >= 0, a, R) & sp.solveset(-a < 0, a, R)) == sp.Interval(4, sp.oo)
     and all(cuenta4(av) == 0 for av in (-3, 0, 3, 4, 5, 10)),
     "variación (3): D < 0 ⇔ −4 < a < 4; D ≥ 0 con −a < 0 ⇔ a ≥ 4", en=("respuestas", "(3) Ninguna"))
V.ok(sp.Union(sp.Interval.open(-4, 4), sp.Interval(4, sp.oo)) == sp.Interval.open(-4, sp.oo), "variación: la unión es a > −4",
     en=("respuestas", "Unión: $a > -4$"))
V.ok(sorted(sp.solve(t**2 - 5 * t + 4, t)) == [1, 4] and sorted(sp.solve(x**4 - 5 * x**2 + 4, x)) == [-2, -1, 1, 2] and (5 + 3) / 2 == 4 and (5 - 3) / 2 == 1,
     "variación: con a = −5, t = (5 ± 3)/2 = 4 o 1 y x = ±2 o ±1 (cuatro soluciones)", en=("respuestas", "Con $a = -5$"))
V.ok(sorted(sp.solve(t**2 + 5 * t + 4, t)) == [-4, -1] and nsol(5, 4) == 0,
     "variación, «Si se obtuvo»: con a = 5, t = −1 o −4 (las dos negativas) y ninguna solución real")

# Transferencia: (x² − 2x)² − 3(x² − 2x) + a = 0
def cuenta_t(av):
    return sp.Poly((x**2 - 2 * x)**2 - 3 * (x**2 - 2 * x) + av, x).count_roots()


def esperado(av):
    return 2 if av < -4 else 3 if av == -4 else 4 if av < Q(9, 4) else 2 if av == Q(9, 4) else 0


V.ok(all(cuenta_t(av) == esperado(av) for av in [Q(n, 4) for n in range(-40, 21)]),
     "transferencia: 2 soluciones si a < −4; 3 si a = −4; 4 si −4 < a < 9/4; 2 si a = 9/4; 0 si a > 9/4 (a ∈ [−10, 5], paso 1/4)")
V.ok(sp.expand((x**2 - 2 * x) - ((x - 1)**2 - 1)) == 0 and min(x**2 - 2 * x for x in [Q(n, 10) for n in range(-30, 40)]) == -1,
     "transferencia: u = x² − 2x = (x − 1)² − 1 ≥ −1", en=("respuestas", r"\M{u = x^2 - 2x = (x - 1)^2 - 1 \ge -1}"))
V.ok(sp.solve(sp.Eq((x - 1)**2, 3), x) == [1 - sp.sqrt(3), 1 + sp.sqrt(3)] and sp.solve(sp.Eq(x**2 - 2 * x, -1), x) == [1]
     and sp.solve(sp.Eq(x**2 - 2 * x, -3), x) == [],
     "transferencia: u > −1 da dos x, u = −1 da x = 1, u < −1 ninguno (ejemplos u = 2, −1, −3)",
     en=("respuestas", "Si $u > -1$, $(x - 1)^2 = u + 1 > 0$"))
gu = u**2 - 3 * u + a
V.ok(sp.expand(gu - (u**2 - 3 * u + a)) == 0 and nsol(0, 0) == 1 and cuenta_t(0) == 4,
     "transferencia: la ecuación en u es g(u) = u² − 3u + a = 0 (con a = 0: u = 0 o 3, cuatro soluciones x)",
     en=("respuestas", r"\M{g(u) = u^2 - 3u + a = 0}"))
V.ok(cuenta_t(-4) == 3 and cuenta_t(Q(-9, 2)) == 2 and sorted(sp.solve(gu.subs(a, -4), u)) == [-1, 4],
     "transferencia: tres soluciones ⇔ una raíz u = −1 y otra u > −1 (1 + 2); a = −4 lo cumple",
     en=("respuestas", "(1) Tres soluciones"))
V.ok(cuenta_t(Q(9, 4)) == 2 and cuenta_t(-5) == 2 and cuenta_t(-4) == 3,
     "transferencia: dos soluciones ⇔ raíz doble u > −1 (a = 9/4) o una raíz a cada lado de −1 (a < −4)",
     en=("respuestas", "(2) Dos soluciones"))
V.ok(sp.expand(gu.subs(u, -1) - (1 + 3 + a)) == 0 and sp.solve(gu.subs(u, -1), a) == [-4],
     "transferencia (1): g(−1) = 1 + 3 + a = 0 ⇔ a = −4", en=("respuestas", r"\M{g(-1) = 1 + 3 + a = 0 \iff a = -4}"))
V.ok(sp.expand(gu.subs(a, -4) - (u + 1) * (u - 4)) == 0 and sorted(sp.solve(gu.subs(a, -4), u)) == [-1, 4],
     "transferencia (1): con a = −4, u² − 3u − 4 = (u + 1)(u − 4), raíces −1 y 4", en=("respuestas", "Con $a = -4$: $u^2 - 3u - 4"))
V.ok(sorted(sp.solve((x**2 - 2 * x)**2 - 3 * (x**2 - 2 * x) - 4, x), key=str) == sorted([1, 1 - sp.sqrt(5), 1 + sp.sqrt(5)], key=str)
     and sorted(sp.solve(x**2 - 2 * x - 4, x), key=str) == sorted([1 - sp.sqrt(5), 1 + sp.sqrt(5)], key=str),
     "transferencia (1): u = −1 ⇒ x = 1; u = 4 ⇒ x² − 2x − 4 = 0 ⇒ x = 1 ± √5 (tres soluciones)",
     en=("respuestas", "$u = -1$ da $x = 1$; $u = 4$ da"))
V.confirmar("respuestas", "D", sp.expand(sp.discriminant(gu, u)))
V.ok(sp.solve(sp.discriminant(gu, u), a) == [Q(9, 4)] and sp.solve(gu.subs(a, Q(9, 4)), u) == [Q(3, 2)] and Q(3, 2) > -1,
     "transferencia (2): D = 9 − 4a = 0 ⇔ a = 9/4, con u = 3/2 > −1",
     en=("respuestas", "Raíz doble: $D = 9 - 4a = 0$"))
V.ok(gu.subs(u, -1) == 4 + a and sp.solveset(4 + a < 0, a, R) == sp.Interval.open(-sp.oo, -4)
     and all(cuenta_t(av) == 2 for av in (-5, -6, -10)),
     "transferencia (2): g(−1) = 4 + a < 0 ⇔ a < −4 (−1 entre las raíces): dos soluciones",
     en=("respuestas", "Una raíz a cada lado de $-1$"))
V.ok(all(cuenta_t(av) == 4 for av in (-3, 0, 1, 2)) and all(cuenta_t(av) == 0 for av in (Q(5, 2), 3, 10))
     and Q(3, 2) > -1,
     "transferencia (2): −4 < a < 9/4 → cuatro soluciones; a > 9/4 → ninguna",
     en=("respuestas", r"Si $-4 < a < \frac{9}{4}$"))
raices_u = sorted(float(sp.N(r_)) for r_ in sp.solve(gu.subs(a, -5), u))
V.ok(raices_u[0] < -1 < raices_u[1]
     and sp.solve(gu.subs(a, -5), u) == [(3 - sp.sqrt(29)) / 2, (3 + sp.sqrt(29)) / 2] and cuenta_t(-5) == 2,
     "transferencia, «Si se obtuvo»: con a = −5, u = (3 ± √29)/2, una raíz > −1 y otra < −1, y exactamente dos soluciones x")

# =============================================================================================
# 5. Para profundizar (profundizar.tex): cuadro de D, S y P por fuerza bruta con raíces exactas
# =============================================================================================
p_, q_, r_, k1, k2, tt, ta, tb = V.simbolos("p q r k_1 k_2 tt ta tb")
gen = p_ * t**2 + q_ * t + r_
D_gen = q_**2 - 4 * p_ * r_
# forma canónica y mínimo en el vértice: g(k) - (-D/(4p)) = p(k + q/(2p))² ≥ 0 (p > 0), luego g(k) < 0 ⇒ -D/(4p) < 0 ⇒ D > 0
V.ok(sp.simplify(p_ * (t + q_ / (2 * p_))**2 - D_gen / (4 * p_) - gen) == 0
     and sp.simplify(gen.subs(t, k) - (-D_gen / (4 * p_)) - p_ * (k + q_ / (2 * p_))**2) == 0
     and sp.simplify(gen.subs(t, -q_ / (2 * p_)) - (-D_gen / (4 * p_))) == 0
     and all(pv * kv**2 + qv * kv + rv >= -Q(qv**2 - 4 * pv * rv, 4 * pv)
             and (not (pv * kv**2 + qv * kv + rv < 0) or (qv**2 - 4 * pv * rv > 0))
             for pv, qv, rv, kv in product((1, 2, Q(1, 2)), range(-6, 7), range(-6, 7), range(-2, 3))),
     "vértice: g(t) = p(t + q/(2p))² − D/(4p) con mínimo −D/(4p); si p > 0 y g(k) < 0, entonces −D/(4p) ≤ g(k) < 0 y D > 0",
     en=("profundizar", r"-\dfrac{D}{4p} \le g(k) < 0"))
# factorización g(t) = p (t − t₁)(t − t₂) con t₁ + t₂ = −q/p y t₁t₂ = r/p
V.ok(sp.expand(p_ * (t - ta) * (t - tb) - (p_ * t**2 - p_ * (ta + tb) * t + p_ * ta * tb)) == 0
     and sp.solve([sp.Eq(-p_ * (ta + tb), q_), sp.Eq(p_ * ta * tb, r_)], [ta, tb], dict=True) != [],
     "g(t) = p(t − t₁)(t − t₂), con S = −q/p y P = r/p",
     en=("profundizar", r"Con $D \ge 0$ y raíces reales $t_1 \le t_2$: $g(t) = p(t - t_1)(t - t_2)$"))
caso_ok = {"i": True, "ii": True, "iii": True, "cero": True}
n_casos = 0
for pv, qv, rv, kv in product((1, 2, Q(1, 2)), range(-6, 7), range(-6, 7), range(-2, 3)):
    Dv_ = qv**2 - 4 * pv * rv
    gk = pv * kv**2 + qv * kv + rv
    eje = Q(-qv, 2 * pv)
    if Dv_ >= 0:
        sq = sp.sqrt(Dv_)
        ra, rb = (-qv - sq) / (2 * pv), (-qv + sq) / (2 * pv)
        # (i) ambas mayores que k
        real_i = signo(ra - kv) > 0
        cond_i = eje > kv and gk > 0
        # (ii) k entre las raíces
        real_ii = signo(ra - kv) < 0 < signo(rb - kv)
        cond_ii = gk < 0
        caso_ok["i"] &= (real_i == cond_i)
        caso_ok["ii"] &= (real_ii == cond_ii)
    else:
        # sin raíces reales (D < 0) con p > 0: g(k) > 0 siempre (nunca g(k) < 0)
        caso_ok["ii"] &= (gk > 0)
    n_casos += 1
V.ok(caso_ok["i"] and caso_ok["ii"],
     f"cuadro: (i) D ≥ 0, −q/2p > k, g(k) > 0 ⇔ ambas raíces > k; (ii) g(k) < 0 ⇔ D > 0 y k entre las raíces ({n_casos} casos exactos)")
# (iii) dos raíces en (k1, k2)
ok_iii = True
for pv, qv, rv in product((1, 2, Q(1, 2)), range(-8, 9), range(-8, 9)):
    for kk1, kk2 in ((-1, 3), (0, 2), (1, 4), (-2, 0)):
        Dv_ = qv**2 - 4 * pv * rv
        if Dv_ < 0:
            continue
        sq = sp.sqrt(Dv_)
        ra, rb = (-qv - sq) / (2 * pv), (-qv + sq) / (2 * pv)
        real = signo(ra - kk1) > 0 and signo(rb - kk2) < 0
        cond = kk1 < Q(-qv, 2 * pv) < kk2 and pv * kk1**2 + qv * kk1 + rv > 0 and pv * kk2**2 + qv * kk2 + rv > 0
        ok_iii &= (real == cond)
V.ok(ok_iii, "cuadro: (iii) D ≥ 0, k₁ < −q/2p < k₂, g(k₁) > 0 y g(k₂) > 0 ⇔ ambas raíces en (k₁, k₂) (casos exactos)",
     en=("profundizar", "Para el intervalo, se aplica lo anterior"))
ok_cero = True
for pv, qv, rv in product((1, 2, Q(1, 2)), range(-8, 9), range(-8, 9)):
    Dv_ = qv**2 - 4 * pv * rv
    S_, P_ = Q(-qv, pv), Q(rv, pv)
    if Dv_ >= 0:
        sq = sp.sqrt(Dv_)
        ra, rb = (-qv - sq) / (2 * pv), (-qv + sq) / (2 * pv)
        ok_cero &= ((signo(ra) > 0) == (S_ > 0 and P_ > 0)) and ((signo(ra) * signo(rb) < 0) == (P_ < 0))
V.ok(ok_cero and sp.simplify(gen.subs(t, 0) - r_) == 0 and sp.simplify(-q_ / (2 * p_) - (-q_ / p_) / 2) == 0,
     "k = 0: g(0) = r, −q/2p = S/2; raíces positivas ⇔ D ≥ 0, S > 0, P > 0; signos opuestos ⇔ P < 0",
     en=("profundizar", "Con $k = 0$: $g(0) = r$"))
V.ok(sp.expand(p_ * (-ta) * (-tb) - p_ * ta * tb) == 0
     and all(((kk - 1) * (kk - 3) < 0) == (1 < kk < 3) for kk in (0, 1, 2, 3, 4)),
     "g(k) < 0 ⇔ D > 0 y (k − t₁)(k − t₂) < 0 ⇔ t₁ < k < t₂ (p > 0)",
     en=("profundizar", r"$g(k) < 0 \iff D > 0$ y $(k - t_1)(k - t_2) < 0"))
V.ok(all(pv_ * (kk - 1) * (kk - 3) > 0 and kk < Q(1 + 3, 2) for kk in (-1, 0, Q(1, 2)) for pv_ in (1, 2)),
     "k < t₁ ≤ t₂ ⇒ g(k) > 0 y k < punto medio (ejemplo t₁ = 1, t₂ = 3)", en=("profundizar", "Si $k < t_1 \\le t_2$"))
V.ok(all(not (pv_ * (kk**2 - 4 * kk + 3) > 0 and kk < 2) or kk < 1 for kk in [Q(n, 4) for n in range(-12, 13)] for pv_ in (1, 2, Q(1, 2))),
     "recíprocamente: g(k) > 0 y k < −q/2p ⇒ k < t₁ (ejemplo t₁ = 1, t₂ = 3, eje 2)",
     en=("profundizar", "Recíprocamente, $g(k) > 0$"))
# Aplicación a x⁴ + ax² + b = 0
ok_tabla = True
for av, bv in product([Q(n, 2) for n in range(-12, 13)], [Q(n, 4) for n in range(-16, 25)]):
    ns = nsol(av, bv)
    cuatro = av < 0 and 0 < bv < av**2 / 4
    tres = bv == 0 and av < 0
    dos = bv < 0 or (bv == av**2 / 4 and av < 0 and bv != 0)
    una = bv == 0 and av >= 0
    ninguna = bv > 0 and (av >= 0 or bv > av**2 / 4)
    ok_tabla &= (ns == 4) == cuatro and (ns == 3) == tres and (ns == 2) == dos and (ns == 1) == una and (ns == 0) == ninguna
V.ok(ok_tabla, "cuadro de x⁴ + ax² + b: cuatro, tres, dos, una o ninguna solución, según a y b (malla a ∈ [−6, 6], b ∈ [−4, 6])")
V.ok(sp.expand(g.subs(t, 0) - b) == 0 and sp.expand(-a + a) == 0, "x⁴ + ax² + b: S = −a, P = b")
# Ejemplo: t² − 4t + m, dos raíces mayores que 1
gm = t**2 - 4 * t + m
V.ok(sp.solveset(sp.discriminant(gm, t) >= 0, m, R) == sp.Interval(-sp.oo, 4) and sp.expand(sp.discriminant(gm, t) - (16 - 4 * m)) == 0,
     "ejemplo: D = 16 − 4m ≥ 0 ⇔ m ≤ 4", en=("profundizar", r"\M{D = 16 - 4m \ge 0 \iff m \le 4}"))
V.ok(Q(4, 2) == 2 > 1, "ejemplo: el eje −q/2p = 4/2 = 2 > 1", en=("profundizar", "El eje es"))
V.ok(sp.solveset(gm.subs(t, 1) > 0, m, R) == sp.Interval.open(3, sp.oo) and gm.subs(t, 1) == m - 3,
     "ejemplo: g(1) = 1 − 4 + m = m − 3 > 0 ⇔ m > 3", en=("profundizar", r"\M{g(1) = 1 - 4 + m = m - 3 > 0 \iff m > 3}"))
V.ok(sp.Interval.open(3, sp.oo).intersect(sp.Interval(-sp.oo, 4)) == sp.Interval.Lopen(3, 4)
     and all(all(sp.N(rr) > 1 for rr in sp.solve(gm.subs(m, mv), t)) and len(sp.solve(gm.subs(m, mv), t)) >= 1 for mv in (Q(7, 2), Q(39, 10), 4))
     and sorted(sp.solve(gm.subs(m, 4), t)) == [2],
     "ejemplo: 3 < m ≤ 4 (con m = 4 raíz doble t = 2; con m = 7/2 y 39/10 ambas raíces > 1)",
     en=("profundizar", "Las tres condiciones: $3 < m \\le 4$"))
V.ok(sp.expand(gm.subs(m, 3) - (t - 1) * (t - 3)) == 0 and sorted(sp.solve(gm.subs(m, 3), t)) == [1, 3],
     "ejemplo: con m = 3, g = (t − 1)(t − 3), raíces 1 y 3; 1 no es mayor que 1", en=("profundizar", "Con $m = 3$"))
# Usos en el examen contrastados con su clave
g13 = t**2 - (3 - m) * t + 2
conds13 = [sp.discriminant(g13, t) > 0, (3 - m) / 2 > 1, (3 - m) / 2 < 2, g13.subs(t, 1) > 0, g13.subs(t, 2) > 0]
sol13 = R
for c_ in conds13:
    sol13 = sol13 & sp.solveset(c_, m, R)
V.ok(sol13 == sp.Interval.open(0, 3 - 2 * sp.sqrt(2)) and g13.subs(t, 1) == m and g13.subs(t, 2) == 2 * m
     and r"0 < m < 3 - 2\sqrt{2}" in datos["B2013-3"]["respuesta_oficial"],
     "uso: en MEXT 2013 · 3, dos raíces DISTINTAS de t² − (3 − m)t + 2 en (1, 2) (tercera condición con D > 0, k₁ = 1, k₂ = 2) dan 0 < m < 3 − 2√2 (clave oficial)")
# Con D ≥ 0 (raíz doble) se incluiría el extremo m = 3 − 2√2, que la clave excluye: allí hay una solución menos
sol13_ge = R
for c_ in [sp.discriminant(g13, t) >= 0, (3 - m) / 2 > 1, (3 - m) / 2 < 2, g13.subs(t, 1) > 0, g13.subs(t, 2) > 0]:
    sol13_ge = sol13_ge & sp.solveset(c_, m, R)
V.ok(sol13_ge == sp.Interval.Lopen(0, 3 - 2 * sp.sqrt(2)) and sp.discriminant(g13, t).subs(m, 3 - 2 * sp.sqrt(2)).simplify() == 0
     and sol13 == sp.Interval.open(0, 3 - 2 * sp.sqrt(2)),
     "con D ≥ 0 la tercera condición admitiría m = 3 − 2√2 (raíz doble en (1, 2)); con D > 0 queda 0 < m < 3 − 2√2, como la clave")
def cuatro_13(mv):
    pol = sp.Poly(sp.expand((x**2 - 3 * x + 2)**2 - mv**2 * x**2), x)   # |x²−3x+2| = mx con mx ≥ 0 ⇒ elevar al cuadrado
    return len([rr for rr in set(sp.real_roots(pol)) if sp.N(mv * rr) >= -1e-12 and abs(sp.N(abs(rr**2 - 3 * rr + 2) - mv * rr)) < 1e-9])


def cuenta_13(mv):
    """Soluciones distintas de |x² − 3x + 2| = mx (m > 0), con las raíces exactas de cada tramo."""
    ramas = [(x**2 - (3 + mv) * x + 2, lambda r_: sp.N(r_) <= 1 or sp.N(r_) >= 2),   # x ≤ 1 o x ≥ 2: x² − 3x + 2 ≥ 0
             (x**2 - (3 - mv) * x + 2, lambda r_: 1 < sp.N(r_) < 2)]                   # 1 < x < 2: tramo reflejado
    return len({sp.nsimplify(sp.simplify(r_)) for pol_, ok_ in ramas for r_ in sp.solve(pol_, x) if sp.im(r_) == 0 and ok_(r_)})


V.ok(cuenta_13(3 - 2 * sp.sqrt(2)) == 3 and cuenta_13(Q(1, 10)) == 4 and cuenta_13(Q(1, 6)) == 4 and cuenta_13(Q(1, 5)) < 4,
     "en m = 3 − 2√2 la raíz doble del tramo reflejado da una solución menos: |x² − 3x + 2| = mx tiene 3 soluciones, no 4 (por eso D > 0 en el uso de B2013-3)")
V.ok(all(cuatro_13(mv) == 4 for mv in (Q(1, 10), Q(1, 6))) and all(cuatro_13(mv) < 4 for mv in (Q(1, 5), Q(1, 2), 1, 3)) and 3 - 2 * sp.sqrt(2) > Q(1, 6) and 3 - 2 * sp.sqrt(2) < Q(1, 5),
     "uso: |x² − 3x + 2| = mx tiene 4 soluciones distintas para m = 1/10 y 1/6, y menos de 4 para m = 1/5, 1/2, 1, 3 (3 − 2√2 ≈ 0.17)")
# B2018-2: circunferencia de centro (0, b) tangente a y = x² en x = ±t₀
t0, r2 = V.simbolos("t0 r2")
circ = sp.expand(t + (t - b)**2 - r2)      # t = x² = y
sol18 = sp.solve([sp.Eq(-(1 - 2 * b), 2 * t0**2), sp.Eq(b**2 - r2, t0**4)], [b, r2], dict=True)
V.ok(len(sol18) == 1 and sp.simplify(sol18[0][b] - (t0**2 + Q(1, 2))) == 0 and sp.simplify(sol18[0][r2] - (t0**2 + Q(1, 4))) == 0
     and r"t^{2} + \dfrac{1}{2}" in datos["B2018-2"]["respuesta_oficial"] and r"\sqrt{t^{2} + \dfrac{1}{4}}" in datos["B2018-2"]["respuesta_oficial"],
     "uso: en MEXT 2018 · 2, la raíz doble t = t₀² > 0 de t² + (1 − 2b)t + b² − r² da b = t₀² + 1/2 y r² = t₀² + 1/4 (clave oficial)")

# =============================================================================================
# Extensión medida en la vista previa (ESTANDAR §8 y §14).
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
    lineas = []                                      # (página, y0, y1, x0, texto)
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    if ARRIBA - 10 <= y0 and y1 <= ABAJO + 2 and 50 <= x0 <= 460:
                        lineas.append((np_, y0, y1, x0, "".join(s["text"] for s in ln["spans"]).strip()))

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

    def renglones(desde, hasta, xmax):
        ys = sorted(l[2] for l in lineas if (desde[0], desde[1] - 2) <= (l[0], l[1]) < (hasta[0], hasta[1] - 2) and l[3] < xmax)
        return sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)

    return {"paginas": round(paginas, 2),
            "estrategia": renglones(est, sol, 320),      # la figura lateral empieza en x > 320
            "trampa": renglones((tra[0], tra[2]), lqt, 460)}


# Cuentas del código fuente (nivel 5, §8): Solución 14–24 renglones, Discusión 2–3 apartados, 3 reglas.
import re  # noqa: E402
_sol = "\n".join(l for l in (Path(__file__).resolve().parent / "solucion.tex").read_text(encoding="utf-8").splitlines()
                 if not l.lstrip().startswith("%"))
_cuerpo = re.search(r"\\begin\{Solucion\}(.*?)\\end\{Solucion\}", _sol, re.S).group(1)
_n_f = len(re.findall(r"^\s*\\F\{", _cuerpo, re.M))
_n_ap = len(re.findall(r"\\Apartado\{", _sol))
_n_reg = len(re.findall(r"\\Regla\b", _sol))
V.ok(V.fila["dificultad"] == "5" and 14 <= _n_f <= 24 and 2 <= _n_ap <= 3 and _n_reg == 3,
     f"extensión del nivel 5: {_n_f} renglones en la Solución (14–24), {_n_ap} apartados (2–3), {_n_reg} reglas (3)")
V.ok("El caso $b = 0$ da tres" not in _sol and "($b = 0$ da tres)" not in _sol
     and "($b = 0$ con $a < 0$ da tres)" in _sol
     and "Con $b > 0$ y $D \\ge 0$" in _sol,
     "precisión del caso b = 0 en Estrategia y LoQueTeLlevas (el texto no contiene la afirmación incompleta «El caso b = 0 da tres»)")

_m = medir_previa(V)
if _m:
    # Tope de un corto: Solución ≤ 2 páginas; nivel 5: Estrategia 6–10 líneas,
    # Trampa 5–8 líneas.
    V.ok(_m["paginas"] <= 2.0, f"extensión (vista previa): Solución de {_m['paginas']} páginas (tope de un corto: 2)")
    V.ok(6 <= _m["estrategia"] <= 10, f"extensión del nivel 5 (vista previa): Estrategia de {_m['estrategia']} líneas (6–10)")
    V.ok(5 <= _m["trampa"] <= 8, f"extensión del nivel 5 (vista previa): Trampa de {_m['trampa']} líneas (5–8)")

# =============================================================================================
# 6. Prácticas adicionales (ESTANDAR §4.5): combinada (d) e inversa (e)
# =============================================================================================
pp = sp.Symbol("pp", positive=True)
ra, rb = sp.symbols("ra rb", positive=True)
PP = sp.Symbol("PP", positive=True)           # PP = p²


def raices_reales(av, bv):
    """Soluciones reales exactas de x⁴ + a x² + b = 0, ordenadas."""
    return sorted(sp.real_roots(sp.Poly(x**4 + av * x**2 + bv, x)), key=lambda r_: float(r_))


def en_progresion(raices):
    """Las soluciones, de menor a mayor, forman una progresión aritmética."""
    return len(raices) == 4 and sp.simplify(raices[1] - raices[0]) == sp.simplify(raices[2] - raices[1]) == sp.simplify(raices[3] - raices[2])


# ---- Combinada: cuatro soluciones reales en progresión aritmética (CUA.DISC con CUA.VIETA) -------
V.ok(sp.expand(x**4 + a * x**2 + b - (t**2 + a * t + b).subs(t, x**2)) == 0,
     "combinada (1): con t = x², x⁴ + ax² + b = t² + at + b",
     en=("respuestas:combinada", r"(1) Con $t = x^2$"))
V.ok(all((nsol(av, bv) == 4) == (av < 0 and bv > 0 and av**2 - 4 * bv > 0) for av in range(-12, 4) for bv in range(0, 41)),
     "combinada (1): cuatro soluciones reales distintas ⇔ a < 0, b > 0 y a² − 4b > 0, es decir, dos raíces t positivas y distintas (malla a ∈ [−12, 3], b ∈ [0, 40])",
     en=("respuestas:combinada", "Cuatro soluciones reales distintas exigen"))
pares_r = [(Q(1), Q(3)), (Q(2), Q(5)), (Q(1, 2), Q(7, 2)), (2, 6), (3, 4)]
V.ok(all(raices_reales(-(r1_**2 + r2_**2), r1_**2 * r2_**2) == [-r2_, -r1_, r1_, r2_] and -r2_ < -r1_ < r1_ < r2_ for r1_, r2_ in pares_r),
     "combinada (1): si t₁ = r₁² y t₂ = r₂² (0 < r₁ < r₂), las soluciones, de menor a mayor, son −r₂, −r₁, r₁, r₂ (cinco pares)",
     en=("respuestas:combinada", "Las soluciones son $-r_2 < -r_1"))
V.ok(sp.solve(sp.Eq(ra - (-ra), rb - ra), rb) == [3 * ra]
     and sp.expand((rb - ra) - 2 * ra).subs(rb, 3 * ra) == 0 and [(-ra) - (-rb), ra - (-ra), rb - ra] == [rb - ra, 2 * ra, rb - ra]
     and all(en_progresion([-r2_, -r1_, r1_, r2_]) == (r2_ == 3 * r1_) for r1_, r2_ in pares_r),
     "combinada (1): r₁ − (−r₁) = r₂ − r₁ ⇔ r₂ = 3r₁; los tres saltos de la progresión son r₂ − r₁, 2r₁ y r₂ − r₁, y solo con r₂ = 3r₁ coinciden",
     en=("respuestas:combinada", r"Progresión aritmética: \M{r_1 - (-r_1) = r_2 - r_1}"))
V.ok(sp.expand((3 * pp)**2 - 9 * pp**2) == 0 and pp**2 > 0,
     "combinada (1): con p = r₁, t₁ = p² y t₂ = (3p)² = 9p²",
     en=("respuestas:combinada", r"Con $p = r_1$: $t_1 = p^2$"))
pol_t = sp.Poly(sp.expand((t - pp**2) * (t - 9 * pp**2)), t)
V.ok(pol_t.coeff_monomial(t) == -10 * pp**2 and pol_t.coeff_monomial(1) == 9 * pp**4 and (-10 * pp**2) * 1 == -(pp**2 + 9 * pp**2) and pp**2 * 9 * pp**2 == 9 * pp**4,
     "combinada (1): (t − p²)(t − 9p²) = t² − 10p²t + 9p⁴: a = −10p² y b = 9p⁴ (Vieta)",
     en=("respuestas:combinada", r"\M{t_1 + t_2 = 10p^2 = -a}"))
res_ab = sp.resultant(a + 10 * PP, b - 9 * PP**2, PP)
V.ok(sp.expand(100 * (9 * pp**4) - 9 * (-10 * pp**2)**2) == 0 and sp.expand(res_ab - (100 * b - 9 * a**2)) == 0
     and sp.expand((-10 * pp**2)**2 - 100 * pp**4) == 0,
     "combinada (1): eliminando p² de a = −10p² y b = 9p⁴ queda 100b − 9a² = 0 (resultante de las dos ecuaciones)",
     en=("respuestas:combinada", r"\M{100\,b = 900p^4 = 9\,(100p^4) = 9a^2}"))
V.ok((-10 * pp**2).is_negative is True and (9 * pp**4).is_positive is True,
     "combinada (1): a = −10p² < 0 y b = 9p⁴ > 0 para p > 0",
     en=("respuestas:combinada", r"\M{a = -10p^2 < 0}"))
V.ok(sp.solve(3 * pp - 6, pp) == [2],
     "combinada (2): la mayor solución es r₂ = 3p = 6, de donde p = 2",
     en=("respuestas:combinada", r"(2) La mayor solución es $r_2 = 3p = 6$"))
V.ok(-10 * 2**2 == -40 and 9 * 2**4 == 144 and (-10 * pp**2).subs(pp, 2) == -40 and (9 * pp**4).subs(pp, 2) == 144 and 2**2 == 4 and 2**4 == 16,
     "combinada (2): con p = 2, a = −10·4 = −40 y b = 9·16 = 144",
     en=("respuestas:combinada", r"\M{a = -10 \cdot 4 = -40}"))
V.ok(sp.expand((x**2 - 4) * (x**2 - 36) - (x**4 - 40 * x**2 + 144)) == 0 and raices_reales(-40, 144) == [-6, -2, 2, 6]
     and en_progresion(raices_reales(-40, 144)) and 100 * 144 == 14400 == 9 * 1600 == 9 * (-40)**2 and nsol(-40, 144) == 4,
     "combinada (2): x⁴ − 40x² + 144 = (x² − 4)(x² − 36), de soluciones −6, −2, 2, 6 (progresión de diferencia 4); 100·144 = 14400 = 9·1600",
     en=("respuestas:combinada", r"Comprobación: \M{x^4 - 40x^2 + 144"))
# unicidad de (2) y condición de (1): en una malla entera, los pares (a, b) con cuatro soluciones en progresión aritmética.
# Primer filtro numérico (raíces de numpy, independiente de la derivación) y confirmación exacta solo de los candidatos.
import numpy as np  # noqa: E402

ap_p = []
for av in range(-60, 0):
    for bv in range(1, 201):
        if av**2 - 4 * bv <= 0:
            continue                                  # sin cuatro soluciones distintas (discriminante en t no positivo)
        rn = np.sort(np.roots([1, 0, av, 0, bv]).real)
        if nsol(av, bv) == 4 and np.allclose(np.diff(rn), np.diff(rn)[0], rtol=0, atol=1e-7):
            assert en_progresion(raices_reales(av, bv))
            ap_p.append((av, bv))
sol_malla = [(av, bv) for av, bv in ap_p if raices_reales(av, bv)[3] == 6]
V.ok(sol_malla == [(-40, 144)],
     "combinada (2): en la malla a ∈ [−60, −1], b ∈ [1, 200], el único par con cuatro soluciones en progresión y mayor solución 6 es (−40, 144)")
V.ok(all(100 * bv == 9 * av**2 and av < 0 for av, bv in ap_p) and (-10, 9) in ap_p and (-40, 144) in ap_p,
     "combinada (1): todos los pares enteros de la malla con cuatro soluciones en progresión aritmética cumplen 100b = 9a² (y a < 0)")
V.ok(sp.Rational(-20, 3) == -10 * Q(2, 3) and 9 * Q(2, 3)**2 == 4 and nsol(Q(-20, 3), 4) == 4
     and raices_reales(Q(-20, 3), 4)[3] == sp.sqrt(6) and sp.solve(sp.Eq(9 * PP, 6), PP) == [Q(2, 3)] and sp.sqrt(6) != 6,
     "combinada, «Si se obtuvo a = −20/3, b = 4»: de 9p² = 6 sale p² = 2/3; esos valores dan cuatro soluciones en progresión cuya mayor es √6, no 6")

# ---- Inversa: el mínimo de a + kb es −1/6 (CUA.DISC, CUA.VERT) -----------------------------------
cuartos = [Q(n_, 4) for n_ in range(0, 33)]
V.ok(all((nsol(av, bv) == 2) == (bv == av**2 / 4 and av < 0) for av in [Q(n_, 2) for n_ in range(-16, 9)] for bv in cuartos),
     "inversa: con b ≥ 0, exactamente dos soluciones ⇔ b = a²/4 y a < 0 (malla a ∈ [−8, 4], b ∈ [0, 8])",
     en=("respuestas:inversa", r"Con $b \ge 0$: exactamente dos soluciones"))
hk = a + k * a**2 / 4
V.ok(sp.expand(a + k * (a**2 / 4) - hk) == 0 and sp.expand((a + k * b).subs(b, a**2 / 4) - hk) == 0,
     "inversa: a + kb con b = a²/4 es a + (k/4)a²",
     en=("respuestas:inversa", r"\M{a + kb = a + \dfrac{k}{4}\,a^2}"))
Ineg = sp.Interval.open(-sp.oo, 0)
V.ok(all(sp.calculus.util.minimum(hk.subs(k, kv), a, Ineg) == -sp.oo for kv in (0, -1, -4, Q(-1, 2))),
     "inversa: con k = 0, −1, −4, −1/2 la función a + (k/4)a² no tiene mínimo en a < 0 (tiende a −∞)",
     en=("respuestas:inversa", r"Si $k = 0$, $a + kb = a$"))
V.ok(sp.expand(hk - (k / 4 * (a + 2 / k)**2 - 1 / k)) == 0,
     "inversa: a + (k/4)a² = (k/4)(a + 2/k)² − 1/k (con k ≠ 0)",
     en=("respuestas:inversa", r"Si $k > 0$: \M{a + \dfrac{k}{4}\,a^2"))
V.ok(all(sp.calculus.util.minimum(hk.subs(k, kv), a, Ineg) == -1 / kv and -2 / kv < 0 for kv in (Q(1, 2), Q(1), Q(2), Q(6), Q(10)))
     and sp.solve(sp.diff(hk, a), a) == [-2 / k] and sp.simplify(hk.subs(a, -2 / k) + 1 / k) == 0,
     "inversa: con k > 0 el vértice a = −2/k es negativo y el mínimo es −1/k (k = 1/2, 1, 2, 6, 10)",
     en=("respuestas:inversa", r"El vértice $a = -\dfrac{2}{k}$"))
V.ok(sp.solve(sp.Eq(-1 / k, Q(-1, 6)), k) == [6] and sp.diff(-1 / k, k).subs(k, 3) > 0
     and [kv for kv in (Q(1, 2), 1, 2, 3, 4, 5, 6, 7, 12) if sp.calculus.util.minimum(hk.subs(k, kv), a, Ineg) == Q(-1, 6)] == [6],
     "inversa: −1/k = −1/6 ⇔ k = 6; −1/k es creciente en k > 0 y, en la malla, solo k = 6 da mínimo −1/6",
     en=("respuestas:inversa", r"\M{-\dfrac{1}{k} = -\dfrac{1}{6}}"))
V.ok(-Q(2, 6) == Q(-1, 3) and Q(-1, 3)**2 / 4 == Q(1, 36) and Q(-1, 3) < 0,
     "inversa: con k = 6, a = −2/6 = −1/3 y b = a²/4 = 1/36",
     en=("respuestas:inversa", r"Con $k = 6$: $a = -\dfrac{2}{6}"))
V.ok(sp.expand(x**4 - Q(1, 3) * x**2 + Q(1, 36) - (x**2 - Q(1, 6))**2) == 0 and nsol(Q(-1, 3), Q(1, 36)) == 2
     and sorted(sp.solve(x**2 - Q(1, 6), x)) == [-1 / sp.sqrt(6), 1 / sp.sqrt(6)] and Q(-1, 3) + 6 * Q(1, 36) == Q(-1, 6)
     and Q(6, 36) == Q(1, 6),
     "inversa: x⁴ − (1/3)x² + 1/36 = (x² − 1/6)², dos soluciones ±1/√6; a + 6b = −1/3 + 6/36 = −1/6",
     en=("respuestas:inversa", r"Comprobación: \M{x^4 - \dfrac{1}{3}x^2"))
V.ok(sp.calculus.util.minimum(hk.subs(k, 2), a, Ineg) == Q(-1, 2) and sp.solve(sp.diff(hk.subs(k, 2), a), a) == [-1]
     and Q(-1)**2 / 4 == Q(1, 4),
     "inversa: con k = 2 (el problema) el mínimo es −1/2 en a = −1, con b = 1/4: la fórmula −1/k recupera el oficial")
V.ok(sp.calculus.util.minimum((a + Q(3, 2) * a**2), a, Ineg) == Q(-1, 6) and sp.calculus.util.minimum(hk.subs(k, Q(3, 2)), a, Ineg) == Q(-2, 3)
     and -1 / (4 * Q(3, 2)) == Q(-1, 6) and Q(-1) / Q(3, 2) == Q(-2, 3),
     "inversa, «Si se obtuvo k = 3/2»: con b = a² el mínimo de a + ka² es −1/(4k) = −1/6 para k = 3/2; con b = a²/4 y k = 3/2 el mínimo es −2/3")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"-40", "144"},                      # a y b (las soluciones −6, −2, 2, 6 son consecuencia)
    "inversa": {"6", r"-\frac{1}{3}", r"\frac{1}{36}"},
    "gemela": {r"-\frac{1}{4}", "3"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
