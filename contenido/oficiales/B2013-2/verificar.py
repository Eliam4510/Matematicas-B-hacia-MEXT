"""Verificación de MEXT 2013 · Sección 2 (B2013-2).

Qué comprueba (ver ESTANDAR.md §7):
  1. los datos del enunciado y la clave oficial (a = 2, F > 0 si x > 2, área 4/27);
  2. la confirmación independiente de cada resultado declarado (a, f, G, S);
  3. las comprobaciones explícitas de los renglones con integrales y desigualdades, que la
     máquina no resuelve sola;
  4. la Discusión: la condición G(a) = a, el caso a = 0, la forma de F, el área como diferencia de
     valores de F, el método directo (fórmula de 1/6) y la cota con el triángulo y el rectángulo;
  5. la Trampa y su comprobación;
  6. las tres prácticas (gemela, variación y transferencia) y sus soluciones, y que ninguna
     respuesta coincide con la clave de un oficial;
  7. las coordenadas de la figura y las citas a otros problemas.

Uso:  python contenido/oficiales/B2013-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, a, t, k, r, s = V.simbolos("x a t k r s")
I = sp.Interval
R3 = sp.Rational


def conj(desigualdad, var=x):
    """Conjunto solución real de una desigualdad en una variable."""
    return sp.solve_univariate_inequality(desigualdad, var, relational=False)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# Datos: F(x) = G(x) - a, con G primitiva de f; f = F'.
G = x**3 - 2 * x**2 + x
Fa = G - a                                   # F(x) con el parámetro a
f = sp.diff(Fa, x)
V.ok(sp.expand(f - (3 * x**2 - 4 * x + 1)) == 0, "f = F′ = 3x² − 4x + 1 (la constante −a no influye)")
V.confirmar("solucion", "f", sp.Lambda(x, f))
f_alterada = sp.Piecewise((f.subs(x, 0) + 1, sp.Eq(x, 0)), (f, True))
primitiva_alterada = sp.integrate(f_alterada.subs(x, t), (t, a, x))
V.ok(sp.simplify(primitiva_alterada - (G - G.subs(x, a))) == 0
     and sp.diff(primitiva_alterada, x).subs(x, 0) != f_alterada.subs(x, 0),
     "sin continuidad: cambiar f en x = 0 conserva la integral y rompe F′(0) = f(0)",
     en=("solucion", r"se supone $f$ continua"))

# (1) F(a) = 0 por la integral y por la expresión dada
V.ok(sp.integrate(f.subs(x, t), (t, a, a)) == 0,
     "(1): ∫ₐᵃ f(t) dt = 0 (intervalo de longitud cero)",
     en=("solucion", "integral sobre un intervalo de longitud cero"))
V.ok(sp.expand(Fa.subs(x, a)) == a**3 - 2 * a**2,
     "(1): F(a) = a³ − 2a² + a − a = a³ − 2a²",
     en=("solucion", "a^3 - 2a^2 + a - a = a^3 - 2a^2"))
V.ok(sp.factor(a**3 - 2 * a**2) == a**2 * (a - 2),
     "(1): a³ − 2a² = a²(a − 2)", en=("solucion", "a^3 - 2a^2 = 0 \\iff a^2(a - 2) = 0"))
raices_a = sp.solve(sp.Eq(a**3 - 2 * a**2, 0), a)
V.ok(sorted(raices_a) == [0, 2] and [z for z in raices_a if z != 0] == [2],
     "(1): las raíces de a²(a − 2) = 0 son 0 y 2; con a ≠ 0 queda a = 2")
V.confirmar("solucion", "a", [z for z in raices_a if z != 0][0])
# Comprobación: con a = 2 la integral coincide con la expresión dada para todo x
a0 = 2
V.ok(sp.expand(sp.integrate(3 * t**2 - 4 * t + 1, (t, a0, x)) - Fa.subs(a, a0)) == 0
     and sp.expand(sp.integrate(3 * t**2 - 4 * t + 1, (t, a0, x))) == x**3 - 2 * x**2 + x - 2
     and sp.expand((t**3 - 2 * t**2 + t).subs(t, x) - (t**3 - 2 * t**2 + t).subs(t, a0)) == x**3 - 2 * x**2 + x - 2,
     "(1): ∫₂ˣ (3t² − 4t + 1) dt = [t³ − 2t² + t]₂ˣ = x³ − 2x² + x − 2 = F(x) para todo x",
     en=("solucion", "coincide con $F(x)$ para todo $x$, no solo en $x = 2$"))
V.ok(sp.expand(Fa.subs(a, 2).subs(x, a0)) == 0, "(1): con a = 2, F(2) = 0")

# (2) signo de F con a = 2
F2 = sp.expand(Fa.subs(a, 2))
V.ok(F2 == x**3 - 2 * x**2 + x - 2, "(2): F(x) = x³ − 2x² + x − 2",
     en=("solucion", "valor de (1)"))
V.ok(F2.subs(x, a0) == 0 and sp.rem(F2, x - a0, x) == 0,
     "(2): F(a) = 0 con a = 2, luego x − 2 divide a F",
     en=("solucion", "por (1), $F(a)=0$ y $a=2$"))
V.ok(sp.expand(x**2 * (x - 2) + (x - 2) - F2) == 0 and sp.expand((x - 2) * (x**2 + 1) - F2) == 0,
     "(2): F(x) = x²(x − 2) + (x − 2) = (x − 2)(x² + 1)")
V.ok(sp.minimum(x**2 + 1, x, sp.S.Reals) == 1 and all(F2.subs(x, z) * (z - 2) > 0 for z in (-3, 0, 1, 3, 5)),
     "(2): x² + 1 ≥ 1 > 0 para todo real x; F tiene el signo de x − 2 (muestras a ambos lados)",
     en=("solucion", "un factor siempre positivo no cambia el signo"))
V.ok(conj(F2 > 0) == I.open(2, sp.oo) and conj(F2 < 0) == I.open(-sp.oo, 2),
     "(2): F(x) > 0 ⇔ x > 2 y F(x) < 0 ⇔ x < 2", en=("solucion", "se divide entre $x^2 + 1 > 0$"))
V.ok(F2.subs(x, 0) == -2 and F2.subs(x, 3) == 10 and Fa.subs(x, 0) == -a,
     "(2): F(0) = −2 y F(3) = 10; en general F(0) = −a (valor del enunciado)",
     en=("solucion", "un punto a cada lado de $x = 2$"))

# (3) área entre la gráfica de f y el eje x
f2 = sp.expand(f)
V.ok(sp.factor(f2) == (x - 1) * (3 * x - 1) and sp.discriminant(f2, x) == 4
     and sorted(sp.solve(f2, x)) == [R3(1, 3), 1], "(3): f(x) = (3x − 1)(x − 1), D = 4, ceros 1/3 y 1")
V.ok(conj(f2 < 0) == I.open(R3(1, 3), 1) and f2.subs(x, R3(2, 3)) == -R3(1, 3)
     and conj(f2 > 0) == sp.Union(I.open(-sp.oo, R3(1, 3)), I.open(1, sp.oo)),
     "(3): f < 0 exactamente en (1/3, 1) y f(2/3) = −1/3",
     en=("solucion", "la parábola queda bajo el eje entre los ceros"))
V.ok(sp.integrate(-f2, (x, R3(1, 3), 1)) == R3(4, 27), "(3): S = −∫_{1/3}^{1} f = 4/27")
V.ok(sp.diff(F2, x) == f2, "(3): la F del enunciado es primitiva de f",
     en=("solucion", "se reutiliza la $F$ del enunciado, pues $F' = f$"))
F_izq, F_der = F2.subs(x, R3(1, 3)), F2.subs(x, 1)
S = F_izq - F_der
V.confirmar("solucion", "S", S)
V.ok((F_izq, F_der, S) == (-R3(50, 27), -2, R3(4, 27)),
     "(3): F(1/3) = −50/27, F(1) = −2 y S = 4/27",
     en=("solucion", "denominador común $27$"))

# Figura de la Solución (figuras/solucion.tex): ventana x ∈ [−0.25, 1.45], y ∈ [−0.55, 1.6]
V.ok(f2.subs(x, R3(1, 3)) == 0 and f2.subs(x, 1) == 0 and f2.subs(x, R3(2, 3)) == -R3(1, 3)
     and sp.solve(sp.diff(f2, x), x) == [R3(2, 3)],
     "figura: los ceros 1/3 y 1 y el mínimo (2/3, −1/3) son los dibujados")
xs_fig = [-0.1 + 1.5 * i / 100 for i in range(101)]
V.ok(-0.25 < xs_fig[0] and xs_fig[-1] < 1.45 and all(-0.55 < f2.subs(x, z) < 1.6 for z in xs_fig),
     "figura: la parábola dibujada de x = −0.1 a x = 1.4 cabe en la ventana x ∈ [−0.25, 1.45], y ∈ [−0.55, 1.6] (f va de −1/3 a 1.43)")
V.ok(abs(f2.subs(x, 1.38) - 1.25) < 0.1 and f2.subs(x, 1.4) > 1,
     "figura: el rótulo f en (1.38, 1.25) queda junto a la curva (f(1.38) ≈ 1.19)")
V.ok(1.7 * 22 <= 41.9 and f2.subs(x, 0) == 1 and f2.subs(x, 1) == 0,
     "figura: la ventana mide 1.7 × 22 mm = 37.4 mm ≤ 41.9 mm (4 columnas) y la curva corta el eje y en (0, 1) fuera de la región")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: de qué depende a
V.ok(sp.integrate(f.subs(x, t), (t, a, x)).equals(G - G.subs(x, a)) and sp.expand(Fa - (G - a)) == 0
     and sp.expand((G - G.subs(x, a)) - (G - a) - (a - G.subs(x, a))) == 0
     and sp.diff(sp.expand((G - G.subs(x, a)) - (G - a)), x) == 0,
     "gen.: ∫ₐˣ f = G(x) − G(a) (Barrow), F(x) = G(x) − a y su diferencia a − G(a) no depende de x: coinciden para todo x ⇔ G(a) = a",
     en=("solucion", "diferencia de las dos expresiones: no depende de $x$"))
V.ok(sp.factor(G.subs(x, a) - a) == a**2 * (a - 2),
     "gen.: G(a) = a ⇔ a³ − 2a² + a = a ⇔ a²(a − 2) = 0", en=("solucion", "misma ecuación de (1)"))
V.ok(sp.expand(sp.integrate(f.subs(x, t), (t, 0, x)) - G) == 0 and sp.expand(Fa.subs(a, 0) - G) == 0,
     "gen.: con a = 0, ∫₀ˣ f = G(x) = x³ − 2x² + x = F(x)",
     en=("solucion", "también cumple: sin $a \\neq 0$ habría dos soluciones"))
F0 = sp.expand(Fa.subs(a, 0))
V.ok(sp.factor(F0) == x * (x - 1)**2 and conj(F0 > 0) == sp.Union(I.open(0, 1), I.open(1, sp.oo)),
     "gen.: con a = 0, F(x) = x(x − 1)² es positiva si y solo si x > 0 y x ≠ 1")

# 2.2 La matemática detrás: signo de F y de f
V.ok(sp.expand(3 * (x - R3(1, 3)) * (x - 1) - f2) == 0
     and conj(f2 > 0) == sp.Union(I.open(-sp.oo, R3(1, 3)), I.open(1, sp.oo)) and conj(f2 < 0) == I.open(R3(1, 3), 1),
     "F crece en (−∞, 1/3], decrece en [1/3, 1] y crece en [1, ∞) (signo de f = F′)")
Fm = F2.subs(x, R3(1, 3))
Fn = F2.subs(x, 1)
V.ok(Fm == R3(1, 27) - R3(2, 9) + R3(1, 3) - 2 == R3(4, 27) - 2 == -R3(50, 27),
     "F(1/3) = 1/27 − 2/9 + 1/3 − 2 = 4/27 − 2 = −50/27")
V.ok(Fn == 1 - 2 + 1 - 2 == -2, "F(1) = −2")
V.ok(Fm < 0 and Fn < 0 and Fm > Fn and all(F2.subs(x, z) <= Fm for z in (-5, -1, 0, R3(1, 3), R3(1, 2), R3(2, 3), 1))
     and conj(F2 <= Fm) .contains(1) and sp.maximum(F2, x, I(-10, 1)) == Fm,
     "F ≤ F(1/3) = −50/27 < 0 en (−∞, 1] (el máximo de F en [−10, 1] es F(1/3))",
     en=("solucion", "$F$ sube hasta $\\frac{1}{3}$ y baja hasta $1$"))
V.ok(I.open(1, sp.oo).is_subset(conj(f2 > 0)) and F2.subs(x, 2) == 0 and F2.subs(x, 1) < 0
     and conj(F2 > 0) == I.open(2, sp.oo),
     "F estrictamente creciente en [1, ∞) con F(2) = 0: F > 0 ⇔ x > 2", en=("solucion", "una sola raíz"))
# CAL.CUBICA: F(x) = k tiene una sola solución si k > F(α) (máximo local) con k = 0
V.ok(sp.real_roots(sp.Poly(F2, x)) == [2] and 0 > Fm, "cúbica: con 0 > F(1/3), F(x) = 0 tiene una sola raíz real (x = 2)")

# 2.3 Método directo y método general
V.ok(sp.expand(3 * (x - R3(1, 3)) * (x - 1) - f2) == 0, "directo: f(x) = 3(x − 1/3)(x − 1)",
     en=("solucion", "coeficiente principal $3$ y ceros $\\frac{1}{3}$ y $1$"))
V.ok(R3(3, 6) * (1 - R3(1, 3))**3 == R3(1, 2) * R3(8, 27) == R3(4, 27) == S,
     "directo: |3|/6 · (1 − 1/3)³ = 1/2 · 8/27 = 4/27", en=("solucion", "fórmula de $\\frac{1}{6}$"))
V.ok(sp.integrate(k * (x - r) * (s - x), (x, r, s)).equals(k * (s - r)**3 / 6)
     and sp.simplify(sp.integrate(sp.Abs(3 * (x - R3(1, 3)) * (x - 1)), (x, R3(1, 3), 1)) - R3(4, 27)) == 0,
     "directo: ∫ₐ^b |k(x − r)(x − s)| dx = |k|(s − r)³/6 (con k = 3, r = 1/3, s = 1)")
V.ok(Fm - Fn == R3(4, 27) and sp.simplify(Fa.subs(x, R3(1, 3)) - Fa.subs(x, 1) - R3(4, 27)) == 0
     and sp.integrate(f2, (x, R3(1, 3), 1)) == Fn - Fm,
     "(3): F(1/3) − F(1) = −50/27 + 2 = 4/27, y no depende de a; ∫_{1/3}^{1} f = F(1) − F(1/3)",
     en=("solucion", "el término constante $-a$ se cancela en la resta"))
area_mal = R3(1, 6) * R3(8, 27)
tri = R3(1, 2) * R3(2, 3) * R3(1, 3)
rect = R3(2, 3) * R3(1, 3)
V.ok(area_mal == R3(4, 81) and tri == R3(1, 9) == R3(3, 27) and rect == R3(2, 9) == R3(6, 27)
     and not (tri <= area_mal <= rect) and tri <= R3(4, 27) <= rect,
     "método general: con el coeficiente 1 de F sale 4/81, fuera de [3/27, 6/27]; el área 4/27 sí está dentro")
Tpts = [(R3(1, 3), 0), (1, 0), (R3(2, 3), -R3(1, 3))]
V.ok(abs(sp.Matrix([[Tpts[1][0] - Tpts[0][0], Tpts[1][1] - Tpts[0][1]],
                    [Tpts[2][0] - Tpts[0][0], Tpts[2][1] - Tpts[0][1]]]).det()) / 2 == tri
     and f2.subs(x, R3(2, 3)) == -R3(1, 3) and min(f2.subs(x, z) for z in (R3(1, 3), R3(1, 2), R3(2, 3), R3(5, 6), 1)) >= -R3(1, 3),
     "método general: el triángulo (1/3, 0), (1, 0), (2/3, −1/3) mide 1/9 y la profundidad máxima de la región es 1/3")

# 2.4 Problemas con el mismo esquema (citas contra las claves oficiales)
filas = {fila["id"]: fila for fila in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
f18 = filas["B2018-3"]["enunciado"]
V.ok("\\int_{0}^{x}" in f18 and "Compute the derivatives" in f18,
     "cita B2018-3: define f con una integral de límite superior x y pide sus derivadas (enunciado oficial)")
f08 = filas["B2008-3"]["enunciado"]
V.ok("x^2t" in f08.replace(" ", "") and "\\int_1^x" in f08.replace(" ", ""),
     "cita B2008-3: la variable x aparece también dentro del integrando (x²t) (enunciado oficial)")
x17 = filas["B2017-2"]
bb, aa = V.simbolos("bb aa")
V.ok("parabola" in x17["enunciado"].lower() and "line" in x17["enunciado"].lower() and "area" in x17["enunciado"].lower()
     and "\\dfrac{1}{6}(b-a)^{3}" in x17["respuesta_oficial"]
     and sp.simplify(sp.integrate(((aa + bb) * x - aa * bb) - x**2, (x, aa, bb)) - (bb - aa)**3 / 6) == 0,
     "cita B2017-2: área entre la parábola y=x² y una recta que la corta en a y b: es la fórmula de 1/6 (clave oficial)")
V.ok("x^{3}" in filas["B2015-3"]["enunciado"] and "tangent to the \\(x\\)-axis" in filas["B2015-3"]["enunciado"]
     and "area" in filas["B2015-3"]["enunciado"],
     "cita B2015-3: cúbica tangente al eje x y área de la región limitada por ella y el eje (enunciado oficial)")
cub = x**3 - 4 * x**2 - 3 * x + 18
V.ok(sp.factor(cub) == (x - 3)**2 * (x + 2) and sp.integrate(cub, (x, -2, 3)) == R3(625, 12)
     and "\\dfrac{625}{12}" in filas["B2015-3"]["respuesta_oficial"],
     "cita B2015-3: la cúbica con cero doble en 3 (a = −3, b = 18) tiene área 625/12 (clave oficial)")

# Clave oficial y reparto de puntos
V.clave([2, "x > 2", R3(4, 27)])
V.ok(float(V.fila["puntos"]) == 30 and int(float(V.fila["casillas"])) == 3,
     "nota de la respuesta: las tres casillas suman los 30 puntos del problema")

# Enunciado fiel (el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
# el CSV escribe «dt)» y «(a \neq 0)»: se compara sin espacios y con \quad tal cual
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 3 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 3,
     "enunciado y traducción: 3 casillas ①, ② y ③ en el orden de la clave")

# =============================================================================================
# 3. Trampa (la afirmación errónea va en \Error; aquí se comprueba por qué falla)
# =============================================================================================
V.ok(conj(f2 > 0) == sp.Union(I.open(-sp.oo, R3(1, 3)), I.open(1, sp.oo)) and conj(f2 > 0).contains(0)
     and F2.subs(x, 0) == -2 and Fa.subs(x, 0) == -a and conj(F2 > 0).contains(0) is sp.false,
     "Trampa: f > 0 en (−∞, 1/3) ∪ (1, ∞), pero 0 pertenece a ese conjunto y F(0) = −a = −2 < 0")
V.ok(F2.subs(x, R3(1, 3)) == -R3(50, 27) and F2.subs(x, 2) == 0 and F2.subs(x, 1) < 0
     and all(conj(F2 > 0).contains(z) is sp.false for z in (R3(1, 3), 1)),
     "Trampa: F(1/3) = −50/27 y F(2) = 0; el signo de F cambia en x = 2 y no en los ceros de f (F(1/3) y F(1) son negativos)")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# ---- Gemela: F(x) = x³ − 4x² + 4x − 4a
Gg = x**3 - 4 * x**2 + 4 * x
Fg = Gg - 4 * a
fg = sp.diff(Fg, x)
V.ok(sp.expand(fg - (3 * x**2 - 8 * x + 4)) == 0, "gemela: f = F′ = 3x² − 8x + 4")
V.confirmar("respuestas", "f", sp.Lambda(x, fg))
V.ok(sp.factor(Fg.subs(x, a)) == a**2 * (a - 4) and sp.expand(Fg.subs(x, a) - (a**3 - 4 * a**2)) == 0,
     "gemela: F(a) = a³ − 4a² + 4a − 4a = a²(a − 4)",
     en=("respuestas", "F(a) = a^3 - 4a^2 + 4a - 4a = a^2(a - 4) = 0"))
ag = [z for z in sp.solve(sp.Eq(Fg.subs(x, a), 0), a) if z != 0]
V.ok(sp.solve(sp.Eq(Fg.subs(x, a), 0), a).count(0) == 1 and ag == [4], "gemela: las raíces son 0 y 4; con a ≠ 0, a = 4")
V.confirmar("respuestas", "a", ag[0], msg="respuestas.tex: gemela a = 4")
Fg4 = sp.expand(Fg.subs(a, 4))
V.ok(sp.expand(x**2 * (x - 4) + 4 * (x - 4) - Fg4) == 0 and sp.expand((x - 4) * (x**2 + 4) - Fg4) == 0
     and Fg4 == x**3 - 4 * x**2 + 4 * x - 16,
     "gemela: F(x) = x³ − 4x² + 4x − 16 = x²(x − 4) + 4(x − 4) = (x − 4)(x² + 4)")
V.ok(sp.minimum(x**2 + 4, x, sp.S.Reals) == 4 and conj(Fg4 > 0) == I.open(4, sp.oo),
     "gemela: x² + 4 ≥ 4 > 0 y F(x) > 0 ⇔ x > 4", en=("respuestas", "el factor restante es siempre positivo"))
fg2 = sp.expand(fg)
V.ok(sp.factor(fg2) == (x - 2) * (3 * x - 2) and sp.discriminant(fg2, x) == 16
     and sorted(sp.solve(fg2, x)) == [R3(2, 3), 2],
     "gemela: f(x) = (3x − 2)(x − 2), D = 64 − 48 = 16, ceros 2/3 y 2")
V.ok(conj(fg2 < 0) == I.open(R3(2, 3), 2), "gemela: f < 0 exactamente en (2/3, 2)",
     en=("respuestas", "la parábola queda bajo el eje entre sus ceros"))
Sg = sp.integrate(-fg2, (x, R3(2, 3), 2))
V.ok(Sg == -(Gg.subs(x, 2) - Gg.subs(x, R3(2, 3))) and conj(fg2 < 0) == I.open(R3(2, 3), 2),
     "gemela: S = ∫ (0 − f) = −∫_{2/3}^{2} f (el eje queda arriba, f < 0 entre los ceros)",
     en=("respuestas", "curva de arriba menos curva de abajo"))
V.ok(Sg == R3(32, 27) and sp.diff(Gg, x) == fg2
     and -(Gg.subs(x, 2) - Gg.subs(x, R3(2, 3))) == R3(8, 27) - R3(16, 9) + R3(8, 3) - (8 - 16 + 8) == R3(8 - 48 + 72, 27) == R3(32, 27),
     "gemela: S = −[x³ − 4x² + 4x]_{2/3}² = 32/27 (primitiva y regla de Barrow)",
     en=("respuestas", "valores de la primitiva en $\\frac{2}{3}$ y en $2$"))
V.ok(R3(3, 6) * (2 - R3(2, 3))**3 == R3(1, 2) * R3(64, 27) == R3(32, 27) == Sg,
     "gemela: fórmula de 1/6 con k = 3: (3/6)(2 − 2/3)³ = 32/27", en=("respuestas", "comprobación con el coeficiente $3$ de $f$"))
V.ok(Fg4.subs(x, R3(2, 3)) - Fg4.subs(x, 2) == Sg and sp.simplify(Fg.subs(x, R3(2, 3)) - Fg.subs(x, 2) - Sg) == 0,
     "gemela: S = F(2/3) − F(2) = 32/27, sea cual sea a (el límite inferior se cancela)")
V.ok([ag[0], conj(Fg4 > 0), Sg] == [4, I.open(4, sp.oo), R3(32, 27)], "gemela: respuesta ① 4 ② x > 4 ③ 32/27")
# «Si se obtuvo»
V.ok(conj(fg2 > 0) == sp.Union(I.open(-sp.oo, R3(2, 3)), I.open(2, sp.oo)) and Fg4.subs(x, 0) == -16 == -4 * 4
     and Fg.subs(x, 0) == -4 * a,
     "gemela, «Si se obtuvo x < 2/3 o x > 2»: es el conjunto donde f > 0, y F(0) = −4a = −16 < 0")
V.ok(R3(1, 6) * (2 - R3(2, 3))**3 == R3(32, 81) != Sg,
     "gemela, «Si se obtuvo 32/81»: es (1/6)(4/3)³, con el coeficiente 1 de F en vez del 3 de f")

# ---- Variación: F(x) = x³ − 8x² + 20x − 4a
Gv = x**3 - 8 * x**2 + 20 * x
Fv = Gv - 4 * a
fv = sp.expand(sp.diff(Fv, x))
V.ok(fv == 3 * x**2 - 16 * x + 20, "variación: f = F′ = 3x² − 16x + 20")
V.confirmar("respuestas", "f", sp.Lambda(x, fv))
V.ok(sp.factor(Fv.subs(x, a)) == a * (a - 4)**2 and sp.expand(Fv.subs(x, a) - (a**3 - 8 * a**2 + 16 * a)) == 0,
     "variación: F(a) = a³ − 8a² + 20a − 4a = a(a − 4)²",
     en=("respuestas", "F(a) = a^3 - 8a^2 + 20a - 4a = a(a - 4)^2 = 0"))
V.ok(sorted(sp.roots(sp.Poly(Fv.subs(x, a), a)).items()) == [(0, 1), (4, 2)],
     "variación: las raíces son 0 (simple) y 4 (doble); con a ≠ 0, a = 4",
     en=("respuestas", "condición del enunciado; $4$ es raíz doble"))
V.confirmar("respuestas", "a", 4, msg="respuestas.tex: variación a = 4")
Fv4 = sp.expand(Fv.subs(a, 4))
V.ok(Fv4 == x**3 - 8 * x**2 + 20 * x - 16 and Fv4.subs(x, 4) == 64 - 128 + 80 - 16 == 0,
     "variación: con a = 4, F(x) = x³ − 8x² + 20x − 16 y F(4) = 0", en=("respuestas", "sustituir $a = 4$"))
V.ok(sp.expand((x - 4) * (x**2 - 4 * x + 4) - Fv4) == 0 and sp.div(sp.Poly(Fv4, x), sp.Poly(x - 4, x))[0] == sp.Poly(x**2 - 4 * x + 4, x),
     "variación: división entre x − 4: cociente x² − 4x + 4 (coeficientes 1, −4, 4)",
     en=("respuestas", "división entre $x - 4$"))
V.ok(sp.expand((x - 4) * (x - 2)**2 - Fv4) == 0, "variación: F(x) = (x − 4)(x − 2)²",
     en=("respuestas", "$x^2 - 4x + 4$ es un cuadrado"))
conj_v = conj(Fv4 >= 0)
V.ok(conj_v == sp.Union(sp.FiniteSet(2), I(4, sp.oo)) and Fv4.subs(x, 2) == 0 and conj(Fv4 > 0) == I.open(4, sp.oo),
     "variación: F(x) ≥ 0 ⇔ x = 2 o x ≥ 4 (y F > 0 ⇔ x > 4)",
     en=("respuestas", "si $x \\neq 2$, $F$ tiene el signo de $x - 4$; en $x = 2$, $F = 0$"))
V.ok(sp.factor(fv) == (x - 2) * (3 * x - 10) and sp.discriminant(fv, x) == 16 and sorted(sp.solve(fv, x)) == [2, R3(10, 3)],
     "variación: f(x) = (3x − 10)(x − 2), D = 256 − 240 = 16, ceros 2 y 10/3")
V.ok(conj(fv > 0) == sp.Union(I.open(-sp.oo, 2), I.open(R3(10, 3), sp.oo)) and conj(fv < 0) == I.open(2, R3(10, 3)),
     "variación: f > 0 si x < 2, f < 0 en (2, 10/3), f > 0 si x > 10/3",
     en=("respuestas", "$F$ crece, decrece y vuelve a crecer"))
V.ok(Fv4.subs(x, 2) == (2 - 4) * (2 - 2)**2 == 0, "variación: máximo local F(2) = 0",
     en=("respuestas", "$F$ toca el eje sin cruzarlo"))
V.ok(Fv4.subs(x, R3(10, 3)) == (R3(10, 3) - 4) * (R3(10, 3) - 2)**2 == -R3(2, 3) * R3(16, 9) == -R3(32, 27),
     "variación: mínimo local F(10/3) = −32/27", en=("respuestas", "valor de la forma factorizada"))
V.ok(sp.maximum(Fv4, x, I(0, R3(10, 3))) == 0 and sp.minimum(Fv4, x, I(2, 4)) == -R3(32, 27),
     "variación: máximo 0 de F en [0, 10/3] (en x = 2) y mínimo −32/27 de F en [2, 4] (en x = 10/3)")
V.ok(Fv4.subs(x, 2) == 0 and Fv4.subs(x, 1) < 0 and Fv4.subs(x, 3) < 0 and conj(Fv4 > 0) == I.open(4, sp.oo)
     and conj(Fv4 >= 0) != I(4, sp.oo),
     "variación, «Si se obtuvo x ≥ 4»: F(2) = 0 cumple F ≥ 0 aunque F < 0 en 1 y en 3; falta el punto x = 2")

# ---- Transferencia: F(x) = x ln x − x − a, x > 0, a > 0
xp, ap = sp.symbols("xp ap", positive=True)
Ft = xp * sp.log(xp) - xp - ap
ft = sp.simplify(sp.diff(Ft, xp))
V.ok(ft == sp.log(xp), "transferencia: f = F′ = ln x (regla del producto)")
V.confirmar("respuestas", "f", sp.Lambda(x, sp.log(x)))
V.ok(sp.simplify(Ft.subs(xp, ap) - ap * (sp.log(ap) - 2)) == 0, "transferencia: F(a) = a ln a − 2a = a(ln a − 2)",
     en=("respuestas", "F(a) = a\\ln a - a - a = a(\\ln a - 2) = 0"))
at = sp.solve(sp.Eq(sp.log(ap) - 2, 0), ap)
V.ok(at == [sp.exp(2)] and at[0] > 0, "transferencia: ln a = 2 ⇒ a = e² (> 0)")
V.confirmar("respuestas", "a", sp.exp(2), msg="respuestas.tex: transferencia a = e²")
ae = sp.exp(2)
Ft2 = Ft.subs(ap, ae)
V.ok(sp.simplify(Ft2.subs(xp, ae)) == 0 and sp.simplify(Ft2.subs(xp, 1) + 1 + ae) == 0,
     "transferencia: F(e²) = 2e² − e² − e² = 0 y F(1) = −1 − e²",
     en=("respuestas", "por (1)"))
# x ln x ≤ 0 en (0, 1] y F < 0 allí; muestras y límite
V.ok(sp.solve_univariate_inequality(xp * sp.log(xp) <= 0, xp, relational=False).contains(1)
     and I.Lopen(0, 1).is_subset(sp.solve_univariate_inequality(xp * sp.log(xp) <= 0, xp, relational=False))
     and all(sp.N(Ft2.subs(xp, z)) < 0 for z in (sp.Rational(1, 1000), sp.Rational(1, 10), sp.Rational(1, 2), 1))
     and sp.limit(xp * sp.log(xp), xp, 0, "+") == 0,
     "transferencia: en (0, 1], x ln x ≤ 0, −x < 0 y −e² < 0, luego F < 0",
     en=("respuestas", "$\\ln x \\le 0$, $-x < 0$ y $-e^2 < 0$"))
V.ok(sp.simplify(sp.diff(Ft2, xp) - sp.log(xp)) == 0 and all(sp.log(z) > 0 for z in (sp.Rational(11, 10), 2, 5)),
     "transferencia: F′ = ln x > 0 si x > 1: F estrictamente creciente en [1, ∞)", en=("respuestas", "signo de $f$"))
V.ok(sp.solve(sp.diff(Ft2, xp), xp) == [1] and sp.simplify(Ft2.subs(xp, 1)) < 0
     and sp.limit(Ft2, xp, 0, "+") == -ae and sp.limit(Ft2, xp, sp.oo) == sp.oo and sp.simplify(Ft2.subs(xp, ae)) == 0
     and sp.N(Ft2.subs(xp, ae + sp.Rational(1, 10))) > 0 and sp.N(Ft2.subs(xp, ae - sp.Rational(1, 10))) < 0,
     "transferencia: F′ = 0 solo en x = 1; F(1) < 0, F(0⁺) = −e², F(∞) = ∞ y F(e²) = 0: F > 0 ⇔ x > e²",
     en=("respuestas", "una sola raíz en $[1, \\infty)$ y $F < 0$ en $(0, 1]$"))
V.ok(sp.integrate(sp.log(xp), (xp, 1, ae)) == ae + 1 and sp.simplify(Ft2.subs(xp, ae) - Ft2.subs(xp, 1) - (ae + 1)) == 0
     and I(1, sp.oo).is_subset(sp.solve_univariate_inequality(sp.log(xp) >= 0, xp, relational=False)),
     "transferencia: ∫₁^{e²} ln x dx = F(e²) − F(1) = e² + 1 (ln x ≥ 0 en [1, e²])",
     en=("respuestas", "$F$ es primitiva de $f$: regla de Barrow"))
V.ok(sp.simplify(Ft2.subs(xp, 1) - (-1 - ae)) == 0, "transferencia: F(1) = 1·0 − 1 − e²",
     en=("respuestas", "valor de $F$ en $x = 1$"))
V.ok(sp.simplify(0 - (-1 - ae) - (ae + 1)) == 0, "transferencia: S = 0 − (−1 − e²) = e² + 1", en=("respuestas", "el límite inferior $a$ se cancela"))
V.ok(sp.simplify(((xp * sp.log(xp) - xp).subs(xp, ae) - (xp * sp.log(xp) - xp).subs(xp, 1)) - (ae + 1)) == 0
     and sp.simplify((xp * sp.log(xp)).subs(xp, ae) - ae - (2 * ae - ae)) == 0
     and sp.simplify((xp * sp.log(xp) - xp).subs(xp, 1) - (0 - 1)) == 0,
     "transferencia: [x ln x − x]₁^{e²} = (2e² − e²) − (0 − 1) = e² + 1",
     en=("respuestas", "Con la primitiva $x\\ln x - x$"))
Gt = xp * sp.log(xp) - xp
V.ok(Gt.subs(xp, 1) == -1 and sp.simplify(Gt.subs(xp, ae) - Gt.subs(xp, 1) - (ae + 1)) == 0
     and sp.simplify(Gt.subs(xp, ae) + Gt.subs(xp, 1) - (ae - 1)) == 0,
     "transferencia, «Si se obtuvo e² − 1»: G(1) = −1; G(e²) + G(1) = e² − 1 (suma en vez de resta) y G(e²) − G(1) = e² + 1")

# ---- Ninguna respuesta de práctica coincide con la clave de un oficial
norm = lambda s: re.sub(r"\s+", "", comun.normalizar_tex(s))
claves_otros = {pid: [norm(c) for c in fila["clave"].split(" | ")] for pid, fila in filas.items() if pid != V.id}
respuestas_practicas = {
    "gemela ③": norm("\\dfrac{32}{27}"), "variación ③ (mínimo)": norm("-\\dfrac{32}{27}"),
    "transferencia ①": norm("e^{2}"), "transferencia ③": norm("e^{2}+1"),
    "gemela ②": norm("x>4"), "variación ②": norm("x\\ge4"),
}
choques = [(pid, n) for n, v in respuestas_practicas.items() for pid, cs in claves_otros.items() if v in cs]
V.ok(not choques, "ninguna respuesta no trivial de las prácticas coincide con una casilla de la clave de otro oficial"
     + (f" (coincide: {choques})" if choques else ""))
V.ok(ag[0] != 2 and conj(Fg4 > 0) != I.open(2, sp.oo) and conj(Fv4 > 0) != I.open(2, sp.oo)
     and Sg != R3(4, 27) and -R3(32, 27) != R3(4, 27) and ae != 2 and ae + 1 != R3(4, 27),
     "las respuestas de las prácticas no coinciden con las de este oficial (a = 2, x > 2, 4/27)")



# ---------------------------------------------------------------------------------------------
# Comparación con la clave de los 125 oficiales (§4.5: ninguna práctica da la respuesta de un oficial)
# ---------------------------------------------------------------------------------------------
CSV_CLAVES = {f_["id"]: f_ for f_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def _casillas_clave(id_):
    return [c_.strip() for c_ in CSV_CLAVES[id_]["clave"].split(" | ") if c_.strip()]


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide con los valores dados (misma cantidad de casillas, cualquier orden)."""
    res = []
    for id_ in CSV_CLAVES:
        partes = _casillas_clave(id_)
        if len(partes) != len(valores):
            continue
        restantes = list(partes)
        for v_ in valores:
            for o_ in restantes:
                if V._coincide(v_, o_):
                    restantes.remove(o_)
                    break
        if not restantes:
            res.append(id_)
    return res


def oficiales_con_casilla(valor):
    """Oficiales cuya clave es de una sola casilla y vale este valor."""
    return [id_ for id_ in CSV_CLAVES if len(_casillas_clave(id_)) == 1 and V._coincide(valor, _casillas_clave(id_)[0])]


# =============================================================================================
# 7. Práctica combinada (CAL.TFC + CAL.TVM): F(x) = ∫₀ˣ f con f = 3t² − 6t + 2, y el teorema del valor medio aplicado a F
# =============================================================================================
R = sp.Rational
fq = 3 * t**2 - 6 * t + 2
Fq = sp.integrate(fq, (t, 0, x))
V.ok(sp.expand(Fq - (x**3 - 3 * x**2 + 2 * x)) == 0 and sp.expand(Fq - x * (x - 1) * (x - 2)) == 0
     and sp.integrate(fq, t) == t**3 - 3 * t**2 + 2 * t,
     "combinada (1): F(x) = ∫₀ˣ (3t² − 6t + 2) dt = [t³ − 3t² + 2t]₀ˣ = x³ − 3x² + 2x (integral de SymPy)",
     en=("respuestas:combinada", r"(1) \M{F(x) = \int_0^x"))
V.ok(sp.expand(x**3 - 3 * x**2 + 2 * x - x * (x**2 - 3 * x + 2)) == 0 and sp.factor(x**2 - 3 * x + 2) == (x - 1) * (x - 2)
     and sp.solve(x**2 - 3 * x + 2, x) == [1, 2],
     "combinada (1): x³ − 3x² + 2x = x(x² − 3x + 2) = x(x − 1)(x − 2), de raíces 0, 1 y 2",
     en=("respuestas:combinada", r"\Ini{F(x)}{= x^3 - 3x^2 + 2x = x\left(x^2 - 3x + 2\right)}"))
V.ok(sp.diff(Fq, x) == 3 * x**2 - 6 * x + 2 and sp.diff(Fq, x).subs(x, t) == fq and Fq.subs(x, 0) == 0,
     "combinada (1), comprobación: F′(x) = 3x² − 6x + 2 = f(x) y F(0) = 0",
     en=("respuestas:combinada", r"Comprobación: $F'(x) = 3x^2 - 6x + 2 = f(x)$"))
F_ = sp.Lambda(x, Fq)
V.ok(F_(3) == 6 and F_(-3) == -60 and 3 * 2 * 1 == 6 and (-3) * (-4) * (-5) == -60
     and sp.integrate(fq, (t, -3, 3)) == F_(3) - F_(-3) == 66,
     "combinada (2): F(3) = 6, F(−3) = −60 y ∫₋₃³ f = F(3) − F(−3) = 66 (integral de SymPy)",
     en=("respuestas:combinada", r"$F(3) = 3 \cdot 2 \cdot 1 = 6$ y $F(-3) = (-3)(-4)(-5) = -60$"))
V.ok(R(F_(3) - F_(-3), 3 - (-3)) == 11 == sp.integrate(fq, (t, -3, 3)) / 6,
     "combinada (2): el valor medio de f en [−3, 3] es (F(3) − F(−3))/6 = 66/6 = 11 = (1/6)∫₋₃³ f",
     en=("respuestas:combinada", r"Valor medio de $f$"))
cc = sp.Symbol("cc", real=True)
sol_c = sp.solve(sp.Eq(fq.subs(t, cc), 11), cc)
V.ok(sp.expand(3 * cc**2 - 6 * cc + 2 - 11 - 3 * (cc - 3) * (cc + 1)) == 0 and sorted(sol_c) == [-1, 3]
     and [c_ for c_ in sol_c if -3 < c_ < 3] == [-1],
     "combinada (2): f(c) = 11 ⇔ 3c² − 6c − 9 = 3(c − 3)(c + 1) = 0, con c = 3 y c = −1; solo c = −1 está en (−3, 3)",
     en=[("respuestas:combinada", r"\M{f(c) = 11 \iff 3c^2 - 6c - 9 = 0}"),
         ("respuestas:combinada", r"\M{3c^2 - 6c - 9 = 3(c - 3)(c + 1)}"),
         ("respuestas:combinada", r"Las soluciones son $c = 3$ y $c = -1$")])
V.ok(fq.subs(t, -1) == 11 and 6 * fq.subs(t, -1) == 66 == F_(3) - F_(-3),
     "combinada (2), comprobación: f(−1) = 11 y 6 f(−1) = 66 = F(3) − F(−3)",
     en=("respuestas:combinada", r"Comprobación: $f(-1) = 3 + 6 + 2 = 11$"))
V.ok(sp.simplify(F_(3) - F_(-3) - fq.subs(t, -1) * (3 - (-3))) == 0 and [c_ for c_ in sp.solve(sp.Eq(F_(3) - F_(-3), fq.subs(t, cc) * 6), cc)
                                                                          if -3 < c_ < 3] == [-1],
     "combinada (2): el valor c = −1 cumple F(3) − F(−3) = f(c)(3 − (−3)) (teorema del valor medio aplicado a F, que es un polinomio)",
     en=("respuestas:combinada", r"(2) $F$ es continua en $[-3, 3]$"))
V.ok(F_(0) == F_(1) == F_(2) == 0 and F_(1) - F_(0) == 0 and F_(2) - F_(1) == 0
     and sp.integrate(fq, (t, 0, 1)) == 0 and sp.integrate(fq, (t, 1, 2)) == 0,
     "combinada (3): F(0) = F(1) = F(2) = 0, de modo que F(1) − F(0) = 0 y F(2) − F(1) = 0 (integrales de SymPy)",
     en=("respuestas:combinada", r"(3) $F(0) = F(1) = F(2) = 0$"))
V.ok(sorted(sp.solve(sp.Eq(fq, 0), t)) == [1 - sp.sqrt(3) / 3, 1 + sp.sqrt(3) / 3] and 6**2 - 4 * 3 * 2 == 12
     and sp.simplify((6 + sp.sqrt(12)) / 6 - (1 + sp.sqrt(3) / 3)) == 0 and sp.simplify((6 - sp.sqrt(12)) / 6 - (1 - sp.sqrt(3) / 3)) == 0,
     "combinada (3): f(t) = 0 ⇔ t = (6 ± √12)/6 = 1 ± √3/3, con discriminante 36 − 24 = 12",
     en=("respuestas:combinada", r"\M{f(t) = 0 \iff t = \dfrac{6 \pm \sqrt{12}}{6}"))
c1, c2 = 1 - sp.sqrt(3) / 3, 1 + sp.sqrt(3) / 3
V.ok(0 < c1 < 1 < c2 < 2 and 0 < sp.sqrt(3) / 3 < 1 and abs(float(c1) - 0.4226) < 1e-3 and abs(float(c2) - 1.5774) < 1e-3
     and sp.simplify(fq.subs(t, c1)) == 0 and sp.simplify(fq.subs(t, c2)) == 0,
     "combinada (3): c₁ = 1 − √3/3 ≈ 0.42 ∈ (0, 1) y c₂ = 1 + √3/3 ≈ 1.58 ∈ (1, 2), ambos ceros de f",
     en=("respuestas:combinada", r"$1 - \dfrac{\sqrt{3}}{3} \approx 0.42 \in (0, 1)$"))
V.ok(sp.Poly(fq, t).degree() == 2 and len(sp.Poly(fq, t).real_roots()) == 2,
     "combinada (3): f es de segundo grado y tiene exactamente dos ceros reales, uno en (0, 1) y otro en (1, 2)",
     en=("respuestas:combinada", r"Son los únicos ceros de $f$"))
V.ok(sp.integrate(fq, (t, -3, 3)) / 6 == 11 and 3 in sol_c and not (-3 < 3 < 3),
     "combinada, «Si se obtuvo c = −1 y c = 3»: c = 3 es raíz de f(c) = 11 pero es el extremo derecho de (−3, 3)")
V.ok(oficiales_con_clave([R(11), R(-1)]) == [] and oficiales_con_clave([R(11), R(-1), c1, c2]) == []
     and oficiales_con_clave([c1, c2]) == [] and oficiales_con_casilla(c1) == [] and oficiales_con_casilla(c2) == [],
     "combinada: su respuesta (F = x(x − 1)(x − 2); valor medio 11 y c = −1; ceros 1 ± √3/3) no es la clave de ningún oficial")
V.fin()
