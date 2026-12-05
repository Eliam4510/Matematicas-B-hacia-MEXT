"""Verificación de MEXT 2007 · Sección 1 · Pregunta 2 (B2007-1-2).

El dato a − 1/a = 2 tiene dos raíces reales, 1 ± √2. La Solución declara a = 1 + √2 («% verif»)
para que cada renglón numérico se compruebe solo; aquí se comprueba además que el resultado
vale para las dos raíces, que las igualdades con letras son identidades en a (o en d), y se cubren
con comprobaciones explícitas las demás: Generalización, Vieta, método directo y general, Trampa,
prácticas y la cita a otro oficial.

Uso:  python contenido/oficiales/B2007-1-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
a, b, d, t, x, al, be = V.simbolos("a b d t x alpha beta")
R = sp.S.Reals
r2 = sp.sqrt(2)


def cero(expr):
    """expr = 0 exactamente (simplificación)."""
    return sp.simplify(expr) == 0


def E(av):
    """a³ − 2a² − 2/a² − 1/a³."""
    return av**3 - 2 * av**2 - 2 / av**2 - 1 / av**3


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
raices = sp.solveset(sp.Eq(a - 1 / a, 2), a, R)
V.ok(raices == sp.FiniteSet(1 - r2, 1 + r2), "a − 1/a = 2 tiene exactamente dos raíces reales, 1 ± √2")
# Identidades en a (a simbólico): agrupación, cuadrado y cubo de d
T = a - 1 / a
V.ok(cero(E(a) - ((a**3 - a**-3) - 2 * (a**2 + a**-2))),
     "agrupación: a³ − 2a² − 2/a² − 1/a³ = (a³ − 1/a³) − 2(a² + 1/a²) (identidad en a)",
     en=("solucion", "Agrupar:"))
V.ok(cero(T**2 - (a**2 - 2 + a**-2)) and cero((a**2 + a**-2) - (T**2 + 2)),
     "d² = a² − 2 + 1/a² y a² + 1/a² = d² + 2 (identidades en a)",
     en=[("solucion", "d^2 = \\left(a - \\dfrac{1}{a}\\right)^2"), ("solucion", "a^2 + \\dfrac{1}{a^2} = d^2 + 2 = 2^2 + 2 = 6")])
V.ok(cero(T**3 - (a**3 - 3 * a + 3 / a - a**-3)) and cero(T**3 - ((a**3 - a**-3) - 3 * T))
     and cero((a**3 - a**-3) - (T**3 + 3 * T)),
     "d³ = a³ − 3a + 3/a − 1/a³ = (a³ − 1/a³) − 3d y a³ − 1/a³ = d³ + 3d (identidades en a)",
     en=[("solucion", "d^3 = a^3 - 3a"), ("solucion", "a^3 - \\dfrac{1}{a^3} = d^3 + 3d = 2^3 + 3 \\cdot 2 = 14")])
V.ok(6 == 2**2 + 2 and 14 == 2**3 + 3 * 2 and 14 - 2 * 6 == 2, "con d = 2: pares 6 y 14, y 14 − 2·6 = 2",
     en=("solucion", "14 - 2 \\cdot 6 = 14 - 12 = 2"))
V.ok(E(1 + r2) == 2 or cero(E(1 + r2) - 2), "el valor de la expresión con a = 1 + √2 es 2")
V.ok(cero(E(1 - r2) - 2), "el valor de la expresión con a = 1 − √2 (la otra raíz) también es 2")
V.confirmar("solucion", "d", 2)
# Comprobación con a = 1 + √2
ar = 1 + r2
V.ok(cero(a * (a - 1 / a) - 2 * a - (a**2 - 2 * a - 1)) and cero(ar**2 - 2 * ar - 1) and cero(1 / ar - (r2 - 1)),
     "a·(a − 1/a) = a² − 1, de modo que a − 1/a = 2 da a² − 2a − 1 = 0; a = 1 + √2 la cumple y 1/a = √2 − 1",
     en=("solucion", "a^3 - \\frac{1}{a^3} = (7"))
V.ok(sp.expand(ar**3) == 7 + 5 * r2 and sp.expand(ar**2) == 3 + 2 * r2 and cero(1 / ar**3 - (5 * r2 - 7))
     and cero(1 / ar**2 - (3 - 2 * r2)) and sp.expand((1 + r2) * (3 + 2 * r2)) == 7 + 5 * r2,
     "a = 1 + √2: a² = 3 + 2√2, a³ = (1 + √2)(3 + 2√2) = 7 + 5√2, 1/a² = 3 − 2√2, 1/a³ = 5√2 − 7")
V.clave([2])
V.ok(float(V.fila["puntos"]) == 10 and V.fila["casillas"] == "1",
     "nota de la respuesta: 10 puntos en la única casilla", en=None)

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
Eg = sp.expand((d**3 + 3 * d) - 2 * (d**2 + 2))
V.ok(Eg == d**3 - 2 * d**2 + 3 * d - 4 and Eg.subs(d, 2) == 2 and 2**3 - 2 * 2**2 + 3 * 2 - 4 == 2,
     "generalización: (d³ + 3d) − 2(d² + 2) = d³ − 2d² + 3d − 4, y con d = 2 vale 2",
     en=("solucion", "Valor:"))
V.ok(all(cero(E(av) - Eg.subs(d, av - 1 / av)) for av in (a, 1 + r2, 1 - r2, sp.Integer(3), sp.Rational(1, 2))),
     "generalización: la expresión es d³ − 2d² + 3d − 4 con d = a − 1/a, para a simbólico y varios valores")
V.ok(cero((Eg - d) - (d - 2) * (d**2 + 2)) and sp.solve(Eg - d, d) == [2],
     "d³ − 2d² + 3d − 4 = d solo para d = 2 (el atajo directo depende del coeficiente): diferencia (d − 2)(d² + 2)")
# La señal del atajo: coeficiente c = dato d. a³ − c·a² − c/a² − 1/a³ = d + (d² + 2)(d − c)
cc = sp.Symbol("cc", real=True)
Ec = a**3 - cc * a**2 - cc / a**2 - a**-3
V.ok(cero(Ec - ((a - 1 / a)**3 + 3 * (a - 1 / a) - cc * ((a - 1 / a)**2 + 2)))
     and cero((d**3 + 3 * d - cc * (d**2 + 2) - d) - (d**2 + 2) * (d - cc))
     and sp.solve((d**2 + 2) * (d - cc), cc) == [d],
     "señal del atajo: a³ − c·a² − c/a² − 1/a³ = d + (d² + 2)(d − c); vale d solo si c = d (d real)")
V.ok(all(cero(Ec.subs(cc, av - 1 / av).subs(a, av) - (av - 1 / av))
         for av in (1 + r2, 1 - r2, sp.Integer(3), sp.Rational(1, 2), sp.Integer(5))),
     "señal del atajo (con valores): con c = d = a − 1/a, la expresión a³ − d·a² − d/a² − 1/a³ vale d")

# 2.2 La matemática detrás: Vieta con b = −1/a
V.ok(cero(a * (a - 1 / a - d) - (a**2 - d * a - 1)),
     "multiplicar a − 1/a = d por a da a² − da − 1 = 0")
V.ok(cero((b**2 - 2 * b - 1).subs(b, -1 / a) + (a**2 - 2 * a - 1) / a**2) and cero((b**2 - 2 * b - 1).subs({b: -1 / ar}))
     and cero(1 / ar**2 + 2 / ar - 1),
     "b = −1/a: b² − 2b − 1 = 1/a² + 2/a − 1 = −(a² − 2a − 1)/a² = 0")
V.ok(sp.Poly(x**2 - 2 * x - 1, x).nroots() is not None and cero(ar * (-1 / ar) + 1) and cero(ar + (-1 / ar) - 2)
     and cero(-1 / ar - (1 - r2)),
     "las raíces de x² − 2x − 1 son a y b = −1/a (suma 2, producto −1); −1/(1 + √2) = 1 − √2",
     en=("solucion", "$a + b = a - \\dfrac{1}{a} = 2$ y $ab = -1$"))
V.ok(cero((a + b)**2 - 2 * a * b - (a**2 + b**2)) and cero((a + b)**3 - 3 * a * b * (a + b) - (a**3 + b**3))
     and 2**2 - 2 * (-1) == 6 and 2**3 - 3 * (-1) * 2 == 14
     and cero((a**2 + b**2).subs(b, -1 / a) - (a**2 + a**-2)) and cero((a**3 + b**3).subs(b, -1 / a) - (a**3 - a**-3)),
     "a² + b² = (a + b)² − 2ab = 6 y a³ + b³ = (a + b)³ − 3ab(a + b) = 14, con b = −1/a",
     en=[("solucion", "$a^2 + b^2 = (a + b)^2 - 2ab"), ("solucion", "$a^3 + b^3 = (a + b)^3 - 3ab")])
# cualquiera de las dos raíces como a: se obtiene lo mismo
V.ok(all(cero(E(r) - 2) and cero(-1 / r - (2 - r)) for r in (1 + r2, 1 - r2)),
     "elegir 1 + √2 o 1 − √2 como a da lo mismo: cada una es el b de la otra")
# cita a otro oficial: Vieta (B2007-1-5)
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
p15 = probs["B2007-1-5"]
s15, q15 = sp.Rational(-6, 3), sp.Rational(7, 3)
V.ok("(2\\alpha - \\beta)(2\\beta - \\alpha)" in p15["enunciado"] and p15["respuesta_oficial"] == "13"
     and cero((2 * al - be) * (2 * be - al) - (9 * al * be - 2 * (al + be)**2))
     and 9 * q15 - 2 * s15**2 == 13,
     "cita: MEXT 2007 · Sección 1 · Pregunta 5 es una expresión simétrica en dos raíces: 9αβ − 2(α + β)² = 21 − 8 = 13 (clave 13)")

# 2.3 Método directo
V.ok(cero(ar - 2 - 1 / ar) and cero(2 + 1 / ar - ar) and cero((1 - r2) - 2 - 1 / (1 - r2)),
     "método directo: a − 2 = 1/a y 2 + 1/a = a (con las dos raíces)",
     en=("solucion", "Del dato, $a - 2 = \\dfrac{1}{a}$"))
V.ok(cero(a**3 - 2 * a**2 - a**2 * (a - 2)) and cero((a**2 * (a - 2)).subs(a, ar) - ar),
     "método directo: a³ − 2a² = a²(a − 2) = a²·(1/a) = a",
     en=("solucion", "a^3 - 2a^2 = a^2(a - 2)"))
V.ok(cero(-2 / a**2 - 1 / a**3 + (1 / a**2) * (2 + 1 / a)) and cero((-(1 / a**2) * (2 + 1 / a)).subs(a, ar) + 1 / ar),
     "método directo: −2/a² − 1/a³ = −(1/a²)(2 + 1/a) = −(1/a²)·a = −1/a",
     en=("solucion", "-\\dfrac{2}{a^2} - \\dfrac{1}{a^3} = -\\dfrac{1}{a^2}\\left(2 + \\dfrac{1}{a}\\right)"))
V.ok(cero(ar - 1 / ar - 2), "método directo: a − 1/a = 2",
     en=("solucion", "La expresión vale $a - \\dfrac{1}{a} = 2$"))
V.ok(cero(E(a) - (a**3 - 2 * a**2) - (-2 / a**2 - a**-3)), "método directo: la expresión es (a³ − 2a²) + (−2/a² − 1/a³)")
# con coeficiente 3 el atajo no funciona (el valor ya no es d)
E3 = lambda av: av**3 - 3 * av**2 - 3 / av**2 - 1 / av**3  # noqa: E731
V.ok(sp.simplify(E3(ar)) == 14 - 3 * 6 == -4 and sp.simplify(E3(ar)) != 2,
     "con 3 en lugar de 2: a³ − 3a² − 3/a² − 1/a³ = 14 − 18 = −4, y el atajo (que daría 2) ya no vale")

# 2.4 Método general: reducir con a² = 2a + 1
V.ok(cero(ar**2 - 2 * ar - 1) and cero(ar**3 - (5 * ar + 2)) and cero(sp.expand(2 * a**2 + a).subs(a, ar) - (5 * ar + 2))
     and sp.expand(2 * (2 * a + 1) + a) == 5 * a + 2,
     "método general: a² = 2a + 1 y a³ = 2a² + a = 2(2a + 1) + a = 5a + 2")
V.ok(cero(1 / ar - (ar - 2)) and cero(1 / ar**2 - (5 - 2 * ar)) and sp.expand((a - 2)**2) == a**2 - 4 * a + 4
     and sp.expand(a**2 - 4 * a + 4).subs(a**2, 2 * a + 1) == 5 - 2 * a,
     "método general: 1/a = a − 2 y 1/a² = (a − 2)² = a² − 4a + 4 = 5 − 2a")
V.ok(sp.expand((a - 2) * (5 - 2 * a)) == -2 * a**2 + 9 * a - 10 and sp.expand(-2 * (2 * a + 1) + 9 * a - 10) == 5 * a - 12
     and cero(1 / ar**3 - (5 * ar - 12)),
     "método general: 1/a³ = (a − 2)(5 − 2a) = −2a² + 9a − 10 = 5a − 12")
V.ok(sp.expand((5 * a + 2) - 2 * (2 * a + 1) - 2 * (5 - 2 * a) - (5 * a - 12)) == 2 and cero(E(ar) - 2)
     and cero((5 * ar + 2) - 2 * (2 * ar + 1) - 2 * (5 - 2 * ar) - (5 * ar - 12) - 2),
     "método general: (5a + 2) − 2(2a + 1) − 2(5 − 2a) − (5a − 12) = 2 y las a se cancelan")

# =============================================================================================
# 3. Trampa y Lo que te llevas (regla 2)
# =============================================================================================
S_sum = a + 1 / a
V.ok(2**3 - 3 * 2 == 2 and 2**2 - 2 == 2 and 2 - 2 * 2 == -2 and sp.simplify(E(ar)) != -2
     and not cero((T**3 - 3 * T) - (a**3 - a**-3)) and not cero((T**2 - 2) - (a**2 + a**-2)),
     "Trampa: confundir signos da d³ − 3d = 2, d² − 2 = 2 y 2 − 2·2 = −2 ≠ 2 (y las identidades con − no valen para d)")
V.ok(cero((S_sum**2 - 2) - (a**2 + a**-2)) and cero((S_sum**3 - 3 * S_sum) - (a**3 + a**-3))
     and cero((T**2 + 2) - (a**2 + a**-2)) and cero((T**3 + 3 * T) - (a**3 - a**-3))
     and 4 + 2 == 6 and 8 + 6 == 14,
     "Trampa: s² − 2 y s³ − 3s valen para s = a + 1/a; para d = a − 1/a pasan sumando: d² + 2 = 6 y d³ + 3d = 14")
f_a, f_a2p, f_a3m = (float(sp.N(v, 20)) for v in (ar, ar**2 + ar**-2, ar**3 - ar**-3))
V.ok(round(f_a, 1) == 2.4 and ar > 2 and f_a2p == 6.0 and f_a2p > 4
     and f_a3m == 14.0 and f_a3m > 2**3 == 8 and f_a2p != 2 and f_a3m != 2,
     "Trampa, comprobación: a = 1 + √2 ≈ 2.4 > 2 ⇒ a² + a⁻² = 6 > 4 y a³ − a⁻³ = 14 > 2³ = 8, descartando 2")
# Regla 2 de Lo que te llevas: a³ ± a⁻³ = (a ± 1/a)³ ∓ 3(a ± 1/a)
V.ok(cero((a**3 + a**-3) - (S_sum**3 - 3 * S_sum))
     and cero((a**3 - a**-3) - (T**3 + 3 * T))
     and not cero((a**3 + a**-3) - (S_sum**3 + 3 * T))
     and not cero((a**3 - a**-3) - (T**3 - 3 * S_sum)),
     "regla 2: a³ ± a⁻³ = (a ± 1/a)³ ∓ 3(a ± 1/a) (−3s con suma, +3t con resta; los signos erróneos ±3(a ∓ 1/a) fallan)")
_sol_txt = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok(r"\mp 3\bigl(a \pm \frac{1}{a}\bigr)" in _sol_txt and r"\pm 3\left(a \mp \frac{1}{a}\right)" not in _sol_txt,
     "regla 2, texto: la Solución escribe ∓3(a ± 1/a) y no el erróneo ±3(a ∓ 1/a)")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: a − 1/a = 3, a³ − 4a² − 4/a² − 1/a³ = −8
ag = (3 + sp.sqrt(13)) / 2
Eg4 = lambda av: av**3 - 4 * av**2 - 4 / av**2 - 1 / av**3  # noqa: E731
V.ok(cero(ag - 1 / ag - 3) and cero((3 - sp.sqrt(13)) / 2 - 1 / ((3 - sp.sqrt(13)) / 2) - 3),
     "gemela: a = (3 ± √13)/2 son las raíces de a − 1/a = 3")
V.ok(cero(Eg4(ag) + 8) and cero(Eg4((3 - sp.sqrt(13)) / 2) + 8) and cero(Eg4(a) - ((a**3 - a**-3) - 4 * (a**2 + a**-2))),
     "gemela: a³ − 4a² − 4/a² − 1/a³ = −8 para las dos raíces; agrupación (identidad en a)",
     en=("respuestas", "\\Ini{a^3 - 4a^2"))
V.ok(3**2 + 2 == 11 and 3**3 + 3 * 3 == 36 and 36 - 4 * 11 == -8
     and cero((ag**2 + ag**-2) - 11) and cero((ag**3 - ag**-3) - 36),
     "gemela: t² + 2 = 11, t³ + 3t = 36 y 36 − 44 = −8",
     en=[("respuestas", "a^2 + \\dfrac{1}{a^2} = d^2 + 2 = 3^2 + 2 = 11"),
         ("respuestas", "a^3 - \\dfrac{1}{a^3} = d^3 + 3d = 3^3 + 3 \\cdot 3 = 36"),
         ("respuestas", "36 - 4 \\cdot 11 = 36 - 44 = -8")])
V.ok(cero(T.subs(a, ag) - 3) and 3**3 == 27 and 3**2 == 9 and 27 - 4 * 9 == -9 and -9 != -8 and 36 == 27 + 3 * 3 and 11 == 9 + 2,
     "gemela, «Si se obtuvo −9»: 27 − 4·9 = −9; faltan 3t = 9 en el cubo (36 = 27 + 9) y 2 en el cuadrado (11 = 9 + 2)")
V.ok(-8 != 2, "gemela: la respuesta −8 es distinta de la del oficial (2)")

# Variación: a > 1, a² + 1/a² = 7
av = (3 + sp.sqrt(5)) / 2
sols_v = [r for r in sp.solveset(sp.Eq(x**2 + x**-2, 7), x, R) if r > 1]
V.ok(sols_v == [av] and cero(av**2 + av**-2 - 7) and av > 1,
     "variación: con a > 1, a² + 1/a² = 7 tiene una única solución a = (3 + √5)/2")
V.ok(cero((a + 1 / a)**2 - (a**2 + a**-2 + 2)) and 7 + 2 == 9 and cero(av + 1 / av - 3) and av + 1 / av > 0,
     "variación (1): (a + 1/a)² = 7 + 2 = 9, a + 1/a > 0 ⇒ 3",
     en=[("respuestas", "(1) \\M{\\left(a + \\dfrac{1}{a}\\right)^2"), ("respuestas:variacion", "Como $a > 0$")])
V.ok(cero((a - 1 / a)**2 - (a**2 + a**-2 - 2)) and 7 - 2 == 5 and cero(av - 1 / av - sp.sqrt(5)) and av > 1 / av,
     "variación (2): (a − 1/a)² = 7 − 2 = 5, a > 1/a ⇒ √5",
     en=[("respuestas", "(2) \\M{\\left(a - \\dfrac{1}{a}\\right)^2"), ("respuestas", "Como $a > 1$, $a > \\dfrac{1}{a}$")])
V.ok(cero(av**3 - av**-3 - 8 * sp.sqrt(5)) and (sp.sqrt(5))**3 == 5 * sp.sqrt(5) and 5 * sp.sqrt(5) + 3 * sp.sqrt(5) == 8 * sp.sqrt(5),
     "variación (3): a³ − 1/a³ = d³ + 3d = 5√5 + 3√5 = 8√5",
     en=("respuestas", "(3) \\M{a^3 - \\dfrac{1}{a^3} = d^3 + 3d"))
V.ok(cero((av - 1 / av)**3 - 5 * sp.sqrt(5)) and 3 * sp.sqrt(5) + 5 * sp.sqrt(5) == 8 * sp.sqrt(5),
     "variación, «Si se obtuvo 5√5»: (a − 1/a)³ = 5√5 y falta 3d = 3√5")
V.ok(sp.Rational(3) != 2 and 8 * sp.sqrt(5) != 2, "variación: ninguna respuesta coincide con la del oficial (2)")

# Transferencia: 2x⁴ − 9x³ + 14x² − 9x + 2 = 0
P = 2 * x**4 - 9 * x**3 + 14 * x**2 - 9 * x + 2
Q = 2 * (x**2 + x**-2) - 9 * (x + 1 / x) + 14
V.ok(P.subs(x, 0) == 2 and cero(sp.expand(P / x**2) - (2 * x**2 - 9 * x + 14 - 9 / x + 2 / x**2))
     and cero(sp.expand(P / x**2) - Q) and cero(Q - (2 * ((x + 1 / x)**2 - 2) - 9 * (x + 1 / x) + 14)),
     "transferencia: P(0) = 2 ≠ 0; P/x² = 2x² − 9x + 14 − 9/x + 2/x² = 2(x² + 1/x²) − 9(x + 1/x) + 14",
     en=[("respuestas", "P(0) = 2 \\neq 0"), ("respuestas", "2x^2 - 9x + 14 - \\dfrac{9}{x} + \\dfrac{2}{x^2} = 0"),
         ("respuestas", "2\\left(x^2 + \\dfrac{1}{x^2}\\right) - 9\\left(x + \\dfrac{1}{x}\\right) + 14 = 0")])
V.ok(cero(2 * (t**2 - 2) - 9 * t + 14 - (2 * t**2 - 9 * t + 10)) and sp.expand((2 * t - 5) * (t - 2)) == 2 * t**2 - 9 * t + 10
     and sorted(sp.solve(2 * t**2 - 9 * t + 10, t)) == [2, sp.Rational(5, 2)],
     "transferencia: 2(t² − 2) − 9t + 14 = 2t² − 9t + 10 = (2t − 5)(t − 2), t = 5/2 o t = 2",
     en=[("respuestas", "2(t^2 - 2) - 9t + 14"), ("respuestas", "(2t - 5)(t - 2) = 0"), ("respuestas", "Raíces: $t = \\frac{5}{2}$ y $t = 2$")])
V.ok(sp.expand((2 * x - 1) * (x - 2)) == 2 * x**2 - 5 * x + 2 and sorted(sp.solve(x + 1 / x - sp.Rational(5, 2), x)) == [sp.Rational(1, 2), 2]
     and cero(2 * (x**2 - sp.Rational(5, 2) * x + 1) - (2 * x**2 - 5 * x + 2)),
     "transferencia: t = 5/2 ⇒ 2x² − 5x + 2 = (2x − 1)(x − 2) = 0 ⇒ x = 1/2 o 2",
     en=("respuestas", "Con $t = \\frac{5}{2}$: $2x^2 - 5x + 2"))
V.ok(sp.expand((x - 1)**2) == x**2 - 2 * x + 1 and sp.solve(x + 1 / x - 2, x) == [1],
     "transferencia: t = 2 ⇒ x² − 2x + 1 = (x − 1)² = 0 ⇒ x = 1",
     en=("respuestas", "Con $t = 2$: $x^2 - 2x + 1"))
V.ok(sp.expand((x - 1)**2 * (x - 2) * (2 * x - 1)) == P and sp.solveset(P, x, R) == sp.FiniteSet(sp.Rational(1, 2), 1, 2)
     and sp.roots(P, x) == {1: 2, 2: 1, sp.Rational(1, 2): 1},
     "transferencia: P = (x − 1)²(x − 2)(2x − 1); raíces 1/2, 1 (doble) y 2, y no hay otras reales",
     en=("respuestas", "(x - 1)^2(x - 2)(2x - 1)"))
V.ok(sp.solveset(P, x, R) != sp.FiniteSet(2), "transferencia: la respuesta es un conjunto de tres raíces, que no es la del oficial")

# =============================================================================================
# 4b. Señales, transferencia y ampliaciones
# =============================================================================================
# Estrategia: la expresión es invariante bajo a → −1/a (potencias impares restadas, pares sumadas) y no bajo
# a → 1/a; con a³ + 1/a³ el dato d = 2 no basta (da ±10√2 según la raíz)
V.ok(cero(E(a).subs(a, -1 / a) - E(a)) and not cero(E(a).subs(a, 1 / a) - E(a)),
     "Estrategia: a³ − 2a² − 2/a² − 1/a³ no cambia con a → −1/a (impares restadas, pares sumadas) y sí cambia con a → 1/a")
V.ok(cero((a**3 + a**-3).subs(a, 1 + r2) - 10 * r2) and cero((a**3 + a**-3).subs(a, 1 - r2) + 10 * r2),
     "Estrategia: con el dato d = 2, a³ + 1/a³ vale 10√2 con a = 1 + √2 y −10√2 con a = 1 − √2: hace falta el signo de a")
# Sumas de potencias: señal del coeficiente −d (Regla 3)
V.ok(all(cero(sp.expand((E_c := (av**3 - (av - 1 / av) * av**2 - (av - 1 / av) / av**2 - av**-3)) - (av - 1 / av)))
         for av in (a, sp.Integer(7), sp.Rational(2, 5))),
     "regla 3: con coeficiente −d (términos −d·a² y −d/a²), a³ − d·a² − d/a² − 1/a³ = d (a simbólico y varios valores)")
# La señal es el coeficiente −d (el dato cambiado de signo), no +d: con +d el valor es 2d³ + 5d y no d,
# y con el dato d = 2 vale 26 con las dos raíces (a³ + 2a² + 2/a² − 1/a³ = 14 + 12)
Emas = lambda av: av**3 + 2 * av**2 + 2 / av**2 - av**-3  # noqa: E731
V.ok(cero((a**3 + d * a**2 + d / a**2 - a**-3).subs(d, a - 1 / a) - (2 * T**3 + 5 * T))
     and cero(Emas(1 + r2) - 26) and cero(Emas(1 - r2) - 26) and 26 != 2 and sp.solve(2 * d**3 + 5 * d - d, d) == [0],
     "regla 3 / señal del atajo: con el coeficiente +d (a³ + d·a² + d/a² − 1/a³ = 2d³ + 5d) el valor no es d; con d = 2 vale 26 con ambas raíces")
V.ok(cero(Ec.subs(cc, 3).subs(a, 1 + r2) + 4) and cero(Ec.subs(cc, 3).subs(a, 1 - r2) + 4),
     "señal del atajo: con el coeficiente 3 (a³ − 3a² − 3/a² − 1/a³) el valor es −4 con ambas raíces, no el dato 2")
# Regla 2 y Herramienta: el dato d basta con el mismo coeficiente en las dos potencias de cada par; restar no basta
# (a³ − 2/a³ tiene las impares «restadas» y vale 21 − 5√2 con a = 1 + √2 y 21 + 5√2 con a = 1 − √2: d = 2 no lo determina)
Eimp = lambda av: av**3 - 2 * av**-3  # noqa: E731
V.ok(cero(Eimp(1 + r2) - (21 - 5 * r2)) and cero(Eimp(1 - r2) - (21 + 5 * r2)) and Eimp(1 + r2) != Eimp(1 - r2)
     and not cero(Eimp(a).subs(a, -1 / a) - Eimp(a))
     and cero((a**3 - a**-3).subs(a, -1 / a) - (a**3 - a**-3))
     and cero((a**3 - a**-3).subs(a, 1 + r2) - 14) and cero((a**3 - a**-3).subs(a, 1 - r2) - 14),
     "regla 2: a³ − 2/a³ (impar «restada» con coeficientes distintos) no es invariante bajo a → −1/a y no queda fijada por d = 2 "
     "(21 ∓ 5√2); con el mismo coeficiente, a³ − 1/a³ sí es invariante y vale 14 con ambas raíces")
# Trampa: controles exactos sin hallar a
V.ok(cero((a**2 + a**-2) - (T**2 + 2)) and cero(T**2 - (a**2 + a**-2 - 2)) and 2**2 + 2 == 6 and 2**2 + 2 > 2**2
     and cero((a**3 - a**-3) - (a - 1 / a) * (a**2 + 1 + a**-2)) and cero((a**2 + 1 + a**-2) - (T**2 + 3))
     and 2 * (6 + 1) == 14 and 14 != 2,
     "Trampa, comprobación: d² = a² + a⁻² − 2 (término cruzado con signo menos), luego a² + a⁻² = d² + 2 > d² = 4 (debe ser 6, no 2) y a³ − a⁻³ = (a − 1/a)(a² + 1 + a⁻²) = 2·7 = 14")
# Remisiones al corpus: de verdad comparten la idea y sus claves salen de ella
PROBS = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# Las remisiones al par número-inverso disfrazado (B2013-1-4, B2024-1-2, B2015-1-3) están en la Herramienta y se comprueban en su verificar.py
th = sp.Symbol("th", real=True)
kk = sp.Symbol("kk")
V.ok("\\sin\\theta" in PROBS["B2014-1-1"]["enunciado"] and PROBS["B2014-1-1"]["respuesta_oficial"] == "\\(\\dfrac{\\sqrt{2}}{4}\\)"
     and cero((sp.sin(th) + sp.cos(th))**2 - (1 + 2 * sp.sin(th) * sp.cos(th)))
     and sp.solve(sp.Eq((sp.sqrt(3) / sp.sqrt(2))**2, 1 + 2 * kk / sp.sqrt(2)), kk) == [sp.sqrt(2) / 4],
     "cita B2014-1-1: (sen θ + cos θ)² = 1 + 2 sen θ cos θ pasa de la suma al producto: (√3/√2)² = 1 + 2k/√2 ⇒ k = √2/4 (clave)")
aa = sp.Symbol("aa")
V.ok(sp.expand(sp.rem(x**3 + x**2 + aa * x + 1, x**2 + 2 * x - 2, x)) == sp.expand((4 + aa) * x - 1)
     and "A = -4" in PROBS["B2010-2"]["respuesta_oficial"] and "B = -1" in PROBS["B2010-2"]["respuesta_oficial"],
     "cita B2010-2: reducir con x² = −2x + 2 da P = (4 + a)x − 1, con a = −4 y P = −1 (clave −4 y −1)")
# Gemela: «Si se obtuvo 25» (olvidar el coeficiente 4 del par de cuadrados)
V.ok(36 - 11 == 25 and 36 - 4 * 11 == -8 and 25 != -8,
     "gemela, «Si se obtuvo 25»: 36 − 11 = 25 en lugar de 36 − 4·11 = −8 (se olvidó el coeficiente del par de cuadrados)")
# Variación: inciso (4), a⁵ − 1/a⁵ = 55√5 por la recurrencia q₅ = d·q₄ + q₃ (q₄ = a⁴ + a⁻⁴ = 47, q₃ = 8√5)
d5 = sp.sqrt(5)
V.ok(cero(av**4 + av**-4 - 47) and cero(av**5 - av**-5 - 55 * d5) and 47 == d5 * 8 * d5 + 7 and 55 * d5 == 47 * d5 + 8 * d5
     and cero((a**4 + a**-4) - ((a - 1 / a) * (a**3 - a**-3) + (a**2 + a**-2)))
     and cero((a**5 - a**-5) - ((a - 1 / a) * (a**4 + a**-4) + (a**3 - a**-3))),
     "variación (4): a⁴ + 1/a⁴ = d(a³ − 1/a³) + (a² + 1/a²) = 47 y a⁵ − 1/a⁵ = d·47 + 8√5 = 55√5 (recurrencia de la Herramienta)",
     en=[("respuestas", "(4) \\Ini{a^4 + \\dfrac{1}{a^4}}"), ("respuestas", "\\Sig{= \\sqrt{5} \\cdot 8\\sqrt{5} + 7 = 47}"),
         ("respuestas", "a^5 - \\dfrac{1}{a^5}}{= d\\left(a^4"), ("respuestas", "\\Sig{= 47\\sqrt{5} + 8\\sqrt{5} = 55\\sqrt{5}}")])
V.ok(cero(av**3 - av**-3 - (av - 1 / av) * (av**2 + 1 + av**-2)) and (d5) * (7 + 1) == 8 * d5 and 5 * d5 != 55 * d5
     and 55 * d5 != 2,
     "variación (3), vía por diferencia de cubos: (a − 1/a)(a² + 1 + 1/a²) = √5·(7 + 1) = 8√5; (4) no coincide con la del oficial",
     en=[("respuestas", r"\Ini[También:]{a^3 - \dfrac{1}{a^3}}"), ("respuestas", r"\Sig{= \sqrt{5}\,(7 + 1) = 8\sqrt{5}}")])
# Transferencia: x real exige |t| ≥ 2 (t² − 4 = (x − 1/x)² ≥ 0); t = 5/2 y t = 2 lo cumplen y t = 2 es el borde
V.ok(sp.expand((x + 1 / x)**2 - 4 - (x - 1 / x)**2) == 0 and abs(sp.Rational(5, 2)) >= 2 and abs(2) >= 2
     and sp.Rational(5, 2)**2 - 4 > 0 and 2**2 - 4 == 0,
     "transferencia: x real exige t² − 4 = (x − 1/x)² ≥ 0, es decir, |t| ≥ 2; t = 5/2 y t = 2 lo cumplen (t = 2 es el borde: raíz doble)",
     en=("respuestas", "Para $x$ real hace falta"))

# =============================================================================================
# 5. Forma: notación (§11) y vocabulario (§4.3)
# =============================================================================================
import re  # noqa: E402


def _sin_comentarios(ruta):
    return "\n".join("" if l.lstrip().startswith("%") else l for l in ruta.read_text(encoding="utf-8").splitlines())


def dfrac_en_prosa(ruta):
    """Renglones con \\dfrac fuera de Cuenta, de display \\[…\\] y de la voz del examen (copia del CSV)."""
    tx = _sin_comentarios(ruta)
    for ent in ("Cuenta", "EnunciadoOriginal", "Traduccion", "VozExamen"):
        tx = re.sub(r"\\begin\{%s\}.*?\\end\{%s\}" % (ent, ent), "", tx, flags=re.S)
    tx = re.sub(r"\\\[.*?\\\]", "", tx, flags=re.S)
    return [l.strip()[:60] for l in tx.splitlines() if "\\dfrac" in l]


for _f in ("enunciado", "solucion", "practica", "respuestas"):
    _prosa = dfrac_en_prosa(V.carpeta / f"{_f}.tex")
    V.ok(not _prosa, f"notación: ningún \\dfrac en la prosa de {_f}.tex (§11)" + (f" · {_prosa}" if _prosa else ""))

# Vocabulario: cada término inglés sale del texto del examen (EnunciadoOriginal, que ya se compara con el CSV)
_enu = _sin_comentarios(V.carpeta / "enunciado.tex")
_orig = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _enu, flags=re.S).group(1).lower()
_terminos = re.findall(r"\\Vocab\{([^}]*)\}", _enu)
_ausentes = [tm for tm in _terminos
             if not all(trozo in _orig for trozo in (tr.strip(" ,") for tr in tm.lower().split("…")) if trozo)]
V.ok(2 <= len(_terminos) <= 4 and not _ausentes,
     f"vocabulario: {len(_terminos)} términos, todos tomados del enunciado en inglés"
     + (f" · ausentes: {_ausentes}" if _ausentes else ""))

# =============================================================================================
# 6. Prácticas adicionales: d (combinada con ALG.RACI) y e (inversa)
# =============================================================================================
import latexsym as _L  # noqa: E402


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OFICIALES = {f_["id"]: [_num_clave(c_) for c_ in f_["clave"].split(" | ")]
                    for f_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores, en el mismo orden) es `respuesta`."""
    return [ident for ident, clave in CLAVES_OFICIALES.items()
            if len(clave) == len(respuesta)
            and all(c_ is not None and not (c_ - sp.sympify(r_)).free_symbols and cero(c_ - sp.sympify(r_))
                    for c_, r_ in zip(clave, respuesta))]


V.ok(len(CLAVES_OFICIALES) == 125, "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")

r3, r5, r7, r21 = sp.sqrt(3), sp.sqrt(5), sp.sqrt(7), sp.sqrt(21)

# ---- d (combinada): x = (√7 + √3)/(√7 − √3); racionalizar (ALG.RACI) y sumas de potencias (ALG.SIM)
xc = (r7 + r3) / (r7 - r3)
V.ok(cero(sp.radsimp(xc) - (5 + r21) / 2) and cero(xc - (5 + r21) / 2) and cero(1 / xc - (5 - r21) / 2)
     and cero(xc * (5 - r21) / 2 - 1) and xc > 1,
     "combinada (1): racionalización directa independiente, x = (√7 + √3)/(√7 − √3) = (5 + √21)/2 y 1/x = (5 − √21)/2 (producto 1, x > 1)")
V.ok(cero((r7 + r3)**2 - (10 + 2 * r21)) and cero((r7 - r3)**2 - (10 - 2 * r21)) and 7 - 3 == 4 and cero((10 + 2 * r21) / 4 - (5 + r21) / 2),
     "combinada (1): (√7 ± √3)² = 10 ± 2√21 y el denominador 7 − 3 = 4")
sc = xc + 1 / xc
V.ok(cero(sc - 5) and cero(xc**2 + xc**-2 - 23) and cero(xc**3 + xc**-3 - 110)
     and cero(sp.expand(xc**3) - (55 + 12 * r21)) and cero(sp.expand(xc**-3) - (55 - 12 * r21)),
     "combinada: cálculo directo desde x = (5 + √21)/2: x + 1/x = 5, x² + 1/x² = 23, x³ = 55 + 12√21 y x³ + 1/x³ = 110")
dc = xc - 1 / xc
V.ok(cero(dc - r21) and cero(xc**3 - xc**-3 - 24 * r21) and cero(dc**2 - (xc**2 + xc**-2 - 2)) and cero(dc**2 - 21),
     "combinada: cálculo directo: x − 1/x = √21, x³ − 1/x³ = 24√21 y (x − 1/x)² = x² + 1/x² − 2 = 21")
V.ok(cero(sp.expand((x + 1 / x)**3 - ((x**3 + x**-3) + 3 * (x + 1 / x)))) and cero((x + 1 / x)**2 - (x**2 + x**-2 + 2))
     and cero((x**3 - x**-3) - ((x - 1 / x)**3 + 3 * (x - 1 / x))) and cero((x - 1 / x)**2 - (x**2 + x**-2 - 2)),
     "combinada: identidades en x: s² = x² + 2 + 1/x², s³ = (x³ + 1/x³) + 3s, d³ + 3d = x³ − 1/x³ y d² = x² + 1/x² − 2 (para x simbólico)",
     en=[("respuestas:combinada", r"\M{x^3 + \dfrac{1}{x^3} = s^3 - 3s = 5^3 - 3 \cdot 5 = 110}")])
V.ok(5**2 - 2 == 23 and 5**3 - 3 * 5 == 110 and 25 != 23 and 5**3 - 3 == 122 != 110 and 21**1 * 1 == 21
     and cero(r21**3 - 21 * r21) and cero(21 * r21 + 3 * r21 - 24 * r21),
     "combinada, «Si se obtuvo 25» y «Si se obtuvo 122»: 5² = 25 sin restar 2, y 5³ − 3 = 122 en lugar de 5³ − 15 = 110")
V.ok(claves_que_coinciden([sc, 23, 110, dc, 24 * r21]) == [] and claves_que_coinciden([(5 + r21) / 2, (5 - r21) / 2, 5]) == []
     and not cero(23 - 2) and not cero(110 - 2),
     "combinada: las respuestas no coinciden con la clave de ningún oficial ni con la del oficial (2)")

# ---- e (inversa): a > 0, a³ − 1/a³ = 76 ⇒ a − 1/a = 4, a + 1/a = 2√5, a = 2 + √5
roots_d = sp.real_roots(d**3 + 3 * d - 76)
V.ok(roots_d == [4] and sp.expand((d - 4) * (d**2 + 4 * d + 19) - (d**3 + 3 * d - 76)) == 0
     and sp.discriminant(d**2 + 4 * d + 19, d) == 16 - 76 == -60 < 0 and cero((d**2 + 4 * d + 19) - ((d + 2)**2 + 15)),
     "inversa (1): d³ + 3d − 76 = (d − 4)(d² + 4d + 19) y el segundo factor tiene discriminante 16 − 76 = −60 < 0: 4 es la única raíz real",
     en=[("respuestas:inversa", r"\M{d^3 + 3d - 76 = (d - 4)(d^2 + 4d + 19)}"),
         ("respuestas:inversa", r"\M{d^2 + 4d + 19 = (d + 2)^2 + 15 > 0}"),
         ("respuestas:inversa", r"$d = 4$ es la única raíz real")])
V.confirmar("respuestas:inversa", "d", roots_d[0])
V.ok(all(d_ ** 3 + 3 * d_ != 76 for d_ in (1, 2, 3, 19, 38, 76, -1, -2, -4)) and 4**3 + 3 * 4 - 76 == 0 and 76 % 4 == 0 and 76 % 2 == 0,
     "inversa (1): entre los divisores de 76 (1, 2, 4, …) solo d = 4 anula d³ + 3d − 76",
     en=("respuestas:inversa", r"Raíz entera:"))
V.ok(sp.factor(d**3 + 3 * d - 76 + 76) == d * (d**2 + 3) and 1**3 + 3 * 1 - 76 == -72 and 2**3 + 3 * 2 - 76 == -62
     and sorted(k_ for k_ in range(1, 77) if 76 % k_ == 0)[:3] == [1, 2, 4]
     and all(d_ ** 3 + 3 * d_ - 76 < 0 for d_ in range(-76, 1)),
     "inversa (1): d(d² + 3) = 76 > 0 obliga a d > 0 (ningún d ≤ 0 sirve); los divisores 1 y 2 dan −72 y −62, y 4 es el siguiente divisor de 76",
     en=[("respuestas:inversa", r"\M{d(d^2 + 3) = 76 > 0}"),
         ("respuestas:inversa", r"\M{1^3 + 3 \cdot 1 - 76 = -72 \neq 0")])
sol_a = [r_ for r_ in sp.solveset(sp.Eq(a**3 - a**-3, 76), a, sp.S.Reals) if r_ > 0]
V.ok(sol_a == [2 + r5] and cero((2 + r5) - 1 / (2 + r5) - 4) and cero(sp.expand((2 + r5)**3) - (38 + 17 * r5))
     and cero(1 / (2 + r5) - (r5 - 2)) and cero(sp.expand((r5 - 2)**3) - (17 * r5 - 38)),
     "inversa: a³ − 1/a³ = 76 con a > 0 tiene una sola solución, a = 2 + √5 (SymPy); 1/a = √5 − 2, a³ = 38 + 17√5 y 1/a³ = 17√5 − 38",
     en=[("respuestas:inversa", r"\Ini[Comprobación:]{a^3}{= (2 + \sqrt{5})^3 = 38 + 17\sqrt{5}}"),
         ("respuestas:inversa", r"\M{\dfrac{1}{a} = \sqrt{5} - 2,\quad \dfrac{1}{a^3} = (\sqrt{5} - 2)^3 = 17\sqrt{5} - 38}")])
V.confirmar("respuestas:inversa", "a", sol_a[0])
V.ok(cero(sp.diff(a**3 - a**-3, a) - (3 * a**2 + 3 * a**-4)) and cero((a**3 - a**-3) - ((a - 1 / a)**3 + 3 * (a - 1 / a))),
     "inversa: a³ − 1/a³ = d³ + 3d con d = a − 1/a (identidad en a) y es estrictamente creciente para a > 0 (derivada 3a² + 3/a⁴ > 0)",
     en=("respuestas:inversa", r"\Ini[(1)]{d^3 + 3d}{= a^3 - \dfrac{1}{a^3} = 76}"))
V.ok(cero(((a + 1 / a)**2 - (a**2 + 2 + a**-2)) ) and cero((a**2 + a**-2) - ((a - 1 / a)**2 + 2))
     and cero(((2 + r5) + 1 / (2 + r5))**2 - 20) and cero((2 + r5) + 1 / (2 + r5) - 2 * r5) and 4**2 + 4 == 20 and sp.sqrt(20) == 2 * r5,
     "inversa (2): (a + 1/a)² = a² + 2 + 1/a² = d² + 4 = 20, de modo que a + 1/a = √20 = 2√5 (a > 0)",
     en=[("respuestas:inversa", r"\M{\left(a + \dfrac{1}{a}\right)^2 = a^2 + 2 + \dfrac{1}{a^2} = d^2 + 4 = 20}"),
         ("respuestas:inversa", r"\M{a + \dfrac{1}{a} = \sqrt{20} = 2\sqrt{5}}")])
V.ok(cero(a * (a - 1 / a - 4) - (a**2 - 4 * a - 1)) and sorted(sp.solve(a**2 - 4 * a - 1, a), key=float) == [2 - r5, 2 + r5],
     "inversa (2): a − 1/a = 4 ⇔ a² − 4a − 1 = 0 (multiplicar por a ≠ 0), de raíces 2 ± √5",
     en=[("respuestas:inversa", r"\M{a - \dfrac{1}{a} = 4 \iff a^2 - 4a - 1 = 0}"),
         ("respuestas:inversa", r"\M{a = \dfrac{4 \pm \sqrt{16 + 4}}{2} = 2 \pm \sqrt{5}}")])
V.ok(2 - r5 < 0 and 2 + r5 > 0 and sp.expand((2 + r5) * (r5 - 2)) == 1,
     "inversa (2): 2 − √5 < 0 se descarta (a > 0) y (2 + √5)(√5 − 2) = 5 − 4 = 1")
cb = sp.Integer(76) ** sp.Rational(1, 3)
V.ok(cero(cb**3 - 76) and not cero(cb**3 + 3 * cb - 76) and cero(4**3 + 3 * 4 - 76) and 4 != cb,
     "inversa, «Si se obtuvo ∛76»: con d = ∛76 el cubo vale 76 pero d³ + 3d = 76 + 3∛76 ≠ 76; el valor correcto es d = 4")
V.ok(claves_que_coinciden([4, 2 * r5, 2 + r5]) == [] and claves_que_coinciden([4]) == [] and claves_que_coinciden([2 * r5]) == []
     and claves_que_coinciden([2 + r5]) == [],
     "inversa: las respuestas (4, 2√5, 2 + √5) no coinciden con la clave de ningún oficial")

# ---- la gemela conserva la propiedad del oficial (mismo coeficiente en a² y 1/a²)
V.ok(cero(Eg4(a).subs(a, -1 / a) - Eg4(a)) and cero(Eg4(a) - ((T**3 + 3 * T) - 4 * (T**2 + 2))) and 4 == 4,
     "gemela: conserva la propiedad del oficial (mismo coeficiente, 4 y 4, en a² y 1/a²): la expresión no cambia con a → −1/a y se escribe en d = a − 1/a como d³ + 3d − 4(d² + 2)")

V.fin()
