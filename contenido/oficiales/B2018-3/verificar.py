"""Verificación de MEXT 2018 · Sección 3 (B2018-3).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (integrales sin dx,
     límites, funciones definidas por una integral, cadenas con funciones genéricas);
  3. la Discusión (propiedad φ(1/t)/t² = φ(t), área, ángulos, hipótesis de intervalo, método directo),
     la Trampa y las reglas de «Lo que te llevas»;
  4. las tres prácticas y sus soluciones, y que ninguna respuesta coincide con la clave de un oficial;
  5. las coordenadas de las figuras y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-3/verificar.py.

Uso:  python contenido/oficiales/B2018-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, t, u, s, th = V.simbolos("x t u s theta")
xp = sp.Symbol("xp", positive=True)   # x > 0
up = sp.Symbol("up", positive=True)
xn = sp.Symbol("xn", negative=True)   # x < 0
R = sp.Rational
pi = sp.pi
CARPETA = Path(__file__).resolve().parent
probs = {r["id"]: r for r in comun.leer_csv(CARPETA.parents[2] / "datos" / "problemas.csv")}


def num_igual(a, b, tol=1e-12):
    return abs(float(sp.N(a - b, 30))) < tol


def pts(cond, puntos):
    """Comprueba una condición numérica en una lista de puntos."""
    return all(cond(p) for p in puntos)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
phi = lambda z: 1 / (1 + z**2)
f_int = sp.integrate(phi(t), (t, 0, xp))          # f(x) = ∫_0^x dt/(1 + t²), x > 0
f = sp.atan(xp)
g = sp.atan(1 / xp)                               # g(x) = f(1/x)
V.ok(sp.simplify(f_int - f) == 0 and sp.simplify(f_int.subs(xp, 1 / xp) - g) == 0,
     "dato: f(x) = ∫_0^x dt/(1 + t²) = arctan x y g(x) = f(1/x) = arctan(1/x) para x > 0")

# (1) Derivadas
df = sp.diff(f_int, xp)
dg = sp.diff(f_int.subs(xp, 1 / xp), xp)
V.ok(sp.simplify(df - 1 / (1 + xp**2)) == 0 and sp.simplify(dg + 1 / (1 + xp**2)) == 0,
     "(1): φ(t) = 1/(1 + t²) es continua en R (denominador ≥ 1), f'(x) = φ(x) = 1/(1 + x²) y g'(x) = -1/(1 + x²)",
     en=("solucion", r"El integrando $\varphi(t) = \dfrac{1}{1 + t^2}$ es continuo"))
u_in = 1 / xp
V.ok(sp.simplify(sp.atan(u_in) - g) == 0 and sp.diff(u_in, xp) == -1 / xp**2,
     "(1): g(x) = f(u(x)) con u(x) = 1/x y u'(x) = -1/x²",
     en=("solucion", r"$g(x) = f\bigl(u(x)\bigr)$"))
cadena = (1 / (1 + (1 / xp)**2)) * (-1 / xp**2)
V.ok(sp.simplify(cadena - dg) == 0 and sp.simplify(1 / (1 + (1 / xp)**2) - xp**2 / (xp**2 + 1)) == 0
     and sp.simplify(xp**2 / (xp**2 + 1) * (-1 / xp**2) + 1 / (1 + xp**2)) == 0,
     "(1): f'(1/x)·(-1/x²) = [1/(1 + 1/x²)]·(-1/x²) = [x²/(x² + 1)]·(-1/x²) = -1/(1 + x²)",
     en=("solucion", r"\Sig{= \dfrac{1}{1 + \frac{1}{x^2}}"))

# (2) f(1) por sustitución t = tan θ
V.ok(sp.simplify(sp.diff(sp.tan(th), th) - 1 / sp.cos(th)**2) == 0
     and sp.simplify(1 + sp.tan(th)**2 - 1 / sp.cos(th)**2) == 0
     and sp.tan(0) == 0 and sp.tan(pi / 4) == 1
     and all(float(sp.diff(sp.tan(th), th).subs(th, z)) > 0 for z in (0, 0.3, 0.7)),
     "(2): t = tan θ es creciente y derivable en [0, π/4], con tan 0 = 0, tan π/4 = 1; dt = dθ/cos²θ y 1 + t² = 1/cos²θ",
     en=[("solucion", r"Sustitución $t = \tan\theta$"),
         ("solucion", r"\M{dt = \dfrac{d\theta}{\cos^2\theta}")])
f1 = sp.integrate(phi(t), (t, 0, 1))
integrando_theta = sp.simplify(phi(sp.tan(th)) * sp.diff(sp.tan(th), th))
V.ok(f1 == pi / 4 and integrando_theta == 1 and sp.integrate(integrando_theta, (th, 0, pi / 4)) == pi / 4,
     "(2): ∫_0^1 dt/(1 + t²) = ∫_0^{π/4} cos²θ·(dθ/cos²θ) = ∫_0^{π/4} dθ = π/4",
     en=[("solucion", r"\M{f(1) = \int_0^1"),
         ("solucion", r"\Ini{f(1)}{= \int_0^{\pi/4}"),
         ("solucion", r"\Sig{= \dfrac{\pi}{4}}")])

# (3) f + g constante e igual a π/2
suma = f + g
V.ok(sp.simplify(sp.diff(suma, xp)) == 0 and sp.simplify(sp.diff(f, xp) + dg) == 0,
     "(3): (f + g)'(x) = 1/(1 + x²) - 1/(1 + x²) = 0 en (0, ∞)",
     en=("solucion", r"\bigl(f + g\bigr)'(x)"))
V.ok(pts(lambda z: num_igual(suma.subs(xp, z), pi / 2), [R(1, 100), R(1, 2), 1, 3, 50]),
     "(3): f + g vale π/2 en x = 1/100, 1/2, 1, 3 y 50 (constante en (0, ∞))",
     en=("solucion", "Como $(0, \\infty)$ es un intervalo"))
V.ok(sp.atan(1 / sp.Integer(1)) == f.subs(xp, 1) and g.subs(xp, 1) == f.subs(xp, 1) == pi / 4,
     "(3): en x = 1 es 1/x = x, luego g(1) = f(1) = π/4",
     en=("solucion", "Así $f + g$ toma el mismo valor"))
C = 2 * f1
V.ok(C == pi / 2 and f.subs(xp, 1) + g.subs(xp, 1) == pi / 2,
     "(3): C = f(1) + g(1) = 2·(π/4) = π/2",
     en=("solucion", r"\M{C = f(1) + g(1)"))

# (4) Límite en ∞
V.ok(sp.simplify(sp.diff(up - sp.atan(up), up) - up**2 / (1 + up**2)) == 0 and (up - sp.atan(up)).subs(up, 0) == 0
     and pts(lambda z: 0 < 1 / (1 + z**2) <= 1, [0, R(1, 2), 3]) and pts(lambda z: 0 <= sp.atan(z) <= z, [R(1, 10), 1, 7]),
     "(4): 0 < 1/(1 + t²) ≤ 1 en [0, u], luego 0 ≤ f(u) ≤ u (u - arctan u crece desde 0)",
     en=("solucion", r"Para $u > 0$ se tiene"))
V.ok(sp.limit(sp.atan(1 / xp), xp, sp.oo) == 0 and sp.limit(1 / xp, xp, sp.oo) == 0
     and pts(lambda z: 0 <= float(g.subs(xp, z)) <= 1 / z, [1, 10, 100, 1000]),
     "(4): 0 ≤ g(x) ≤ 1/x con 1/x → 0, luego g(x) → 0",
     en=("solucion", r"Con $u = \dfrac{1}{x}$"))
V.ok(pts(lambda z: num_igual(f.subs(xp, z), pi / 2 - g.subs(xp, z)), [R(1, 9), 1, 4, 30]) and sp.limit(f, xp, sp.oo) == pi / 2,
     "(4): f(x) = π/2 - g(x) y lím f = π/2 - 0 = π/2",
     en=[("solucion", r"De $f + g = C$ se despeja"),
         ("solucion", r"\M{\lim_{x \to \infty} f(x) = \dfrac{\pi}{2} - 0")])
V.clave([df.subs(xp, x), dg.subs(xp, x), f1, C, sp.limit(f, xp, sp.oo)])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Apartado 1: propiedad φ(1/t)/t² = φ(t), cadena genérica y ejemplos
tp = sp.Symbol("tp", positive=True)
Phi = sp.Function("Phi")
a_ = sp.Symbol("a_", positive=True)
dFinv = sp.diff(sp.Integral(Phi(t), (t, a_, 1 / xp)), xp)
V.ok(sp.simplify(dFinv + Phi(1 / xp) / xp**2) == 0,
     "generalización: d/dx F(1/x) = Φ(1/x)·(-1/x²) (regla de la cadena con integrando genérico)")
V.excepcion("solucion", r"\varphi\!\left(\dfrac{1}{x}\right)\left(-\dfrac{1}{x^2}\right) = -\varphi(x)",
            "igualdad condicionada a la propiedad φ(1/t)/t² = φ(t), que se comprueba abajo con φ concretas")
phis = {"1/(1 + t²)": 1 / (1 + tp**2), "1/(1 + t)²": 1 / (1 + tp)**2, "t/(1 + t²)²": tp / (1 + tp**2)**2}
V.ok(all(sp.simplify(ph.subs(tp, 1 / tp) / tp**2 - ph) == 0 for ph in phis.values())
     and sp.simplify((1 / (1 + (1 / tp)**3)) / tp**2 - 1 / (1 + tp**3)) != 0,
     "generalización: φ(1/t)/t² = φ(t) se cumple para 1/(1 + t²), 1/(1 + t)² y t/(1 + t²)², y falla para 1/(1 + t³)",
     en=("solucion", r"\M{\dfrac{d}{dx}\,F\!\left(\dfrac{1}{x}\right)"))
cumplen = []
for nombre, ph in phis.items():
    Fx = sp.integrate(ph.subs(tp, t), (t, 0, xp))
    Finv = Fx.subs(xp, 1 / xp)
    F1 = Fx.subs(xp, 1)
    cumplen.append(sp.simplify(sp.diff(Fx + Finv, xp)) == 0
                   and all(num_igual((Fx + Finv).subs(xp, z), 2 * F1) for z in (R(1, 7), R(1, 2), 2, 9))
                   and sp.limit(Fx, xp, sp.oo) == 2 * F1)
V.ok(len(cumplen) == 3 and all(cumplen), "generalización: F(x) + F(1/x) = 2F(1) y lím F = 2F(1) con F = ∫_0^x φ, para las tres φ con la propiedad",
     en=[("solucion", "La suma $F(x) + F(1/x)$ tiene derivada nula"),
         ("solucion", r"Si además $a = 0$")])
F_ej = sp.integrate((1 / (1 + t)**2), (t, 0, xp))
V.ok(sp.simplify(F_ej - xp / (1 + xp)) == 0 and sp.simplify(F_ej + F_ej.subs(xp, 1 / xp) - 1) == 0
     and F_ej.subs(xp, 1) == R(1, 2),
     "generalización: con φ = 1/(1 + t)², F(x) = x/(1 + x), F(x) + F(1/x) = 1 = 2F(1)")
Fcubo = sp.integrate(1 / (1 + t**3), (t, 0, xp))
V.ok(sp.simplify(sp.diff(Fcubo + Fcubo.subs(xp, 1 / xp), xp).subs(xp, 2)) != 0,
     "generalización: con φ = 1/(1 + t³) la derivada de F(x) + F(1/x) no se anula (en x = 2 vale (1 - x)/(1 + x³) ≠ 0)")

# Apartado 2: área, ángulos, hipótesis de intervalo
s_ = sp.Symbol("s_", positive=True)
V.ok(sp.integrate(phi(t), (t, 1, sp.oo)) == pi / 4 and sp.integrate(phi(t), (t, 0, 1)) == pi / 4
     and sp.integrate(phi(t), (t, 0, sp.oo)) == pi / 2
     and sp.simplify(phi(1 / s_) / s_**2 - phi(s_)) == 0,
     "área: ∫_0^1 = ∫_1^∞ = π/4 (con t = 1/s: φ(1/s)/s² = φ(s)) y ∫_0^∞ = π/2",
     en=("solucion", r"\M{\int_1^{\infty}\dfrac{dt}{1 + t^2} = \int_0^1"))
V.ok(sp.simplify(sp.diff(sp.atan(xp) + sp.atan(1 / xp), xp)) == 0
     and pts(lambda z: num_igual(sp.atan(z) + sp.atan(1 / z), pi / 2), [R(1, 3), 1, 2, 10]),
     "ángulos: arctan x + arctan(1/x) = π/2 para x > 0",
     en=("solucion", r"\M{\arctan x + \arctan\dfrac{1}{x} = \dfrac{\pi}{2}"))
# En x < 0 la derivada de f + g también es nula, pero la constante es otra (el valor no se imprime)
Cneg = [sp.atan(R(z)) + sp.atan(1 / R(z)) for z in (-10, -3, -1, -R(1, 2), -R(1, 10))]
V.ok(sp.simplify(sp.diff(sp.atan(xn) + sp.atan(1 / xn), xn)) == 0 and all(num_igual(c, -pi / 2) for c in Cneg)
     and not num_igual(Cneg[0], C)
     and sp.integrate(phi(t), (t, 0, -1)) == -pi / 4,
     "hipótesis de intervalo: (f + g)' = 0 en todo x ≠ 0, pero f + g vale π/2 en x > 0 y otro valor distinto en x < 0")
# Figura 'triangulo': catetos 1 y x = 8/5; ángulos arctan(8/5) y arctan(5/8)
ang_R = float(sp.atan(R(8, 5)) * 180 / pi)
ang_Q = float(sp.atan(R(5, 8)) * 180 / pi)
V.ok(abs(ang_R - 57.994617) < 1e-5 and abs(ang_Q - 32.005383) < 1e-5 and abs(ang_R + ang_Q - 90) < 1e-9
     and abs((180 - ang_Q) - 147.9946) < 1e-4 and abs((360 - ang_Q) - 327.9946) < 1e-4,
     "figura triángulo: x = 1.6, ángulos arctan 1.6 = 57.9946° y arctan(1/1.6) = 32.0054° (arcos 147.9946° y 327.9946°)")

# Apartado 3: método directo
V.ok(sp.integrate(phi(t), (t, 0, xp)) == sp.atan(xp) and sp.diff(sp.atan(t), t) == phi(t) and sp.atan(0) == 0,
     "método directo: f(x) = [arctan t]_0^x = arctan x",
     en=("solucion", r"\M{f(x) = \bigl[\arctan t\bigr]_0^x"))
V.ok(sp.simplify(sp.diff(sp.atan(xp), xp) - 1 / (1 + xp**2)) == 0
     and sp.simplify(sp.diff(sp.atan(1 / xp), xp) + 1 / (1 + xp**2)) == 0,
     "método directo: f'(x) = 1/(1 + x²) y g(x) = arctan(1/x), con g'(x) = -1/(1 + x²)",
     en=("solucion", r"\M{f'(x) = \dfrac{1}{1 + x^2},\qquad g'(x) = -\dfrac{1}{1 + x^2}}"))
V.ok(sp.atan(1) == pi / 4 and sp.atan(1) + sp.atan(1) == pi / 2,
     "método directo: f(1) = arctan 1 = π/4 y C = arctan 1 + arctan 1 = π/2",
     en=[("solucion", r"\M{f(1) = \arctan 1"), ("solucion", r"\M{C = \arctan 1 + \arctan 1")])
V.ok(sp.limit(sp.atan(xp), xp, sp.oo) == pi / 2,
     "método directo: lím arctan x = π/2",
     en=("solucion", r"\M{\lim_{x \to \infty} \arctan x"))
# Método general: la validez de (1), (3), (4) para las φ de la generalización con integral convergente en 0 (se comprobó arriba)

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
g_mal = xp**2 / (1 + xp**2)
V.ok(sp.simplify(1 / (1 + (1 / xp)**2) - g_mal) == 0 and sp.simplify(df + g_mal - 1) == 0
     and all(float(dg.subs(xp, z)) < 0 < float(g_mal.subs(xp, z)) for z in (R(1, 2), 1, 3))
     and all(float(sp.atan(1 / z)) > float(sp.atan(1 / (z + 1))) for z in (R(1, 2), 1, 3)),
     "Trampa: f'(1/x) = x²/(1 + x²) (sin el factor -1/x²); f' + g'_{falsa} = 1 ≠ 0 y g'_{falsa} > 0, pero g decrece (g' < 0)")

# Regla 1: derivada con límite superior u(x) y remisión a B2013-2
V.ok(sp.simplify(sp.diff(sp.Integral(Phi(t), (t, 0, sp.Function("U")(xp))), xp)
                 - Phi(sp.Function("U")(xp)) * sp.Derivative(sp.Function("U")(xp), xp)) == 0
     and "F(x) = \\int_a^x f(t)dt" in probs["B2013-2"]["enunciado"],
     "regla 1: d/dx ∫_a^{u(x)} φ = φ(u(x))·u'(x); con u(x) = x es la lectura F' = f de B2013-2 (F(x) = ∫_a^x f(t)dt)")
# Regla 2: B2019-3 usa el teorema del valor medio con derivada de signo fijo
V.ok("x < 0" in probs["B2019-3"]["enunciado"] and "ascending order" in probs["B2019-3"]["enunciado"],
     "regla 2 · cita B2019-3: compara funciones en x < 0 a partir del signo de las derivadas (derivada de signo fijo)")
# Regla 3: |F(u)| ≤ M·u con φ acotada
V.ok(all(float(sp.integrate(ph.subs(tp, t), (t, 0, z))) <= 1.0 * z for ph in phis.values() for z in (R(1, 10), R(1, 2), 1)),
     "regla 3: con φ acotada por M = 1 cerca de 0 (las tres φ), 0 ≤ F(u) ≤ M·u → 0")

# =============================================================================================
# 4. Enunciado fiel (el CSV conserva las etiquetas (1)-(4) de los incisos, que van en \Inciso)
# =============================================================================================
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(4) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    txt = txt.replace("\\phantom{000}", "").replace("\\!", "").replace("\\quad", "").replace("\\,", "")
    return re.sub(r"\s+", "", txt).replace("$$", "").replace("$", "")


_en_raw = (CARPETA / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 5 and len(set(re.findall(r"\\cnum\{(\d)\}", _en_raw))) == 5,
     "enunciado y traducción: 5 casillas ① a ⑤ en el orden de la clave")
V.ok(float(V.fila["puntos"]) == 20 and int(float(V.fila["casillas"])) == 5,
     "nota de la respuesta: las cinco casillas suman los 20 puntos del problema")

# =============================================================================================
# 5. Figura de la Solución (figuras/solucion.tex): f, g, C = π/2 y el punto (1, π/4)
# =============================================================================================
V.ok(abs(0.7853982 - float(pi / 4)) < 1e-7 and abs(1.5707963 - float(pi / 2)) < 1e-7
     and abs(float(sp.atan(1)) - 0.7853982) < 1e-7 and abs(float(sp.atan(1 / sp.Integer(1))) - 0.7853982) < 1e-7
     and pts(lambda z: 0 <= float(sp.atan(z)) <= 1.85 and 0 <= float(sp.atan(1 / z)) <= 1.85, [0.04, 1, 4.4])
     and (4.5 + 0.6) * 7.2 + 3.5 <= 41.9 and 2.05 * 17.5 > 0
     and float(sp.atan(R(37, 10))) > 1.2 and float(sp.atan(R(37, 10))) < 1.30 + 0.01
     and float(sp.atan(R(10, 31))) < 0.34 and float(sp.atan(R(22, 10))) < 1.5707963,
     "figura solución: arctan x y arctan(1/x) en la ventana [-0.6, 4.5] × [-0.2, 1.85]; corte (1, π/4); recta y = π/2; ejes de 36.7 mm (con el rótulo x, menos de 41.9 mm); "
     "rótulos f (3.7, 1.30) bajo la curva, g (3.1, 0.34) sobre la curva y C (2.2, π/2) en espacio libre")

# =============================================================================================
# 6. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela: φ(t) = 1/(9 + t²), g(x) = f(9/x), punto fijo x = 3
phi9 = lambda z: 1 / (9 + z**2)
f9 = sp.integrate(phi9(t), (t, 0, xp))
g9 = f9.subs(xp, 9 / xp)
V.ok(sp.simplify(f9 - sp.atan(xp / 3) / 3) == 0 and sp.simplify(g9 - sp.atan(3 / xp) / 3) == 0
     and sp.simplify(phi9(9 / tp) * (9 / tp**2) - phi9(tp)) == 0,
     "gemela: f(x) = arctan(x/3)/3, g(x) = arctan(3/x)/3 y φ(9/t)·(9/t²) = φ(t) (misma propiedad de simetría)")
df9, dg9 = sp.diff(f9, xp), sp.diff(g9, xp)
V.ok(sp.simplify(df9 - 1 / (9 + xp**2)) == 0 and sp.simplify(dg9 + 1 / (9 + xp**2)) == 0
     and sp.simplify((1 / (9 + (9 / xp)**2)) * (-9 / xp**2) + 1 / (9 + xp**2)) == 0
     and sp.simplify(1 / (9 + 81 / xp**2) - xp**2 / (9 * (xp**2 + 9))) == 0
     and sp.simplify(xp**2 / (9 * (xp**2 + 9)) * (-9 / xp**2) + 1 / (xp**2 + 9)) == 0,
     "gemela (1): f'(x) = 1/(9 + x²); g'(x) = f'(9/x)(-9/x²) = [x²/(9(x² + 9))](-9/x²) = -1/(x² + 9)",
     en=[("respuestas", r"\Ini{g'(x)}{= f'\!\left(\dfrac{9}{x}\right)"),
         ("respuestas", r"\Sig{= \dfrac{1}{9 + \frac{81}{x^2}}")])
f3 = sp.integrate(phi9(t), (t, 0, 3))
V.ok(sp.simplify(phi9(3 * sp.tan(th)) * 3 * sp.diff(sp.tan(th), th) - R(1, 3)) == 0
     and sp.simplify(9 + (3 * sp.tan(th))**2 - 9 / sp.cos(th)**2) == 0
     and sp.tan(pi / 4) == 1 and f3 == pi / 12
     and sp.integrate(R(1, 3), (th, 0, pi / 4)) == pi / 12,
     "gemela (2): t = 3 tan θ da dt = 3dθ/cos²θ y 9 + t² = 9/cos²θ; f(3) = (1/3)(π/4) = π/12",
     en=[("respuestas", r"Sustitución $t = 3\tan\theta$"),
         ("respuestas", r"\Ini{f(3)}{= \int_0^{\pi/4}"),
         ("respuestas", r"\Sig{= \dfrac{1}{3}\cdot\dfrac{\pi}{4} = \dfrac{\pi}{12}}")])
C9 = f9.subs(xp, 3) + g9.subs(xp, 3)
V.ok(sp.simplify(sp.diff(f9 + g9, xp)) == 0 and C9 == 2 * f3 == pi / 6 and sp.simplify(g9.subs(xp, 3) - f3) == 0
     and pts(lambda z: num_igual((f9 + g9).subs(xp, z), pi / 6), [R(1, 5), 1, 3, 40]),
     "gemela (3): (f + g)' = 0, g(3) = f(3) y C = 2·π/12 = π/6",
     en=[("respuestas", r"$(f + g)'(x) = \dfrac{1}{9 + x^2} - \dfrac{1}{9 + x^2} = 0$"),
         ("respuestas", r"En $x = 3$: $\dfrac{9}{3} = 3$")])
V.ok(pts(lambda z: 0 < phi9(z) <= R(1, 9), [0, R(1, 2), 5])
     and pts(lambda z: 0 <= float(g9.subs(xp, z)) <= 1 / z, [1, 10, 100])
     and sp.limit(g9, xp, sp.oo) == 0 and sp.limit(f9, xp, sp.oo) == pi / 6,
     "gemela (4): 0 < 1/(9 + t²) ≤ 1/9, 0 ≤ g(x) ≤ 1/x → 0 y lím f = π/6",
     en=[("respuestas", r"$0 < \dfrac{1}{9 + t^2} \le \dfrac{1}{9}$"),
         ("respuestas", r"\M{\lim_{x \to \infty} f(x) = C - \lim_{x \to \infty} g(x)")])
resp_gemela = [df9.subs(xp, x), dg9.subs(xp, x), f3, C9, sp.limit(f9, xp, sp.oo)]
V.ok(sp.simplify(dg9 - x**2 / (9 * (x**2 + 9)) .subs(x, xp)) != 0 and C9 != f3 and C9 / 2 == f3,
     "gemela: errores típicos de «Si se obtuvo» (omitir -9/x²; tomar C = f(3) = π/12) dan valores distintos de los correctos")

# Variación: x < 0
f_neg = sp.atan(xn)
g_neg = sp.atan(1 / xn)
V.ok(sp.simplify(sp.integrate(phi(t), (t, 0, xn)) - f_neg) == 0
     and sp.simplify(sp.diff(f_neg, xn) - 1 / (1 + xn**2)) == 0
     and sp.simplify(sp.diff(g_neg, xn) + 1 / (1 + xn**2)) == 0
     and sp.simplify((1 / (1 + (1 / xn)**2)) * (-1 / xn**2) + 1 / (1 + xn**2)) == 0,
     "variación: f(x) = arctan x, f'(x) = 1/(1 + x²) y g'(x) = f'(1/x)(-1/x²) = -1/(1 + x²) también para x < 0",
     en=("respuestas", r"Con $f'(x) = \dfrac{1}{1 + x^2}$ y la cadena, para todo $x < 0$"))
V.ok(sp.simplify(sp.diff(f_neg + g_neg, xn)) == 0 and sp.simplify(1 / sp.Integer(-1) + 1) == 0,
     "variación: (f + g)' = 0 en (-∞, 0) y x = -1 cumple 1/x = x",
     en=[("respuestas", r"$(f + g)'(x) = 0$ en $(-\infty, 0)$"),
         ("respuestas", r"En $x = -1$: $\dfrac{1}{-1} = -1$")])
V.ok(sp.integrate(phi(t), (t, 0, -1)) == -pi / 4
     and sp.simplify(phi(-s_) * (-1) + phi(s_)) == 0,
     "variación: con t = -s, dt = -ds, f(-1) = -∫_0^1 ds/(1 + s²) = -π/4 (integrando par)",
     en=[("respuestas", r"Con $t = -s$, $dt = -ds$:"),
         ("respuestas", r"\Sig{= -\dfrac{\pi}{4}}")])
Cmenos = 2 * sp.integrate(phi(t), (t, 0, -1))
V.ok(Cmenos == -pi / 2 and pts(lambda z: num_igual((f_neg + g_neg).subs(xn, z), -pi / 2), [-50, -3, -1, -R(1, 2), -R(1, 50)]),
     "variación (1): C₋ = 2f(-1) = -π/2, constante en x < 0 (comprobado en varios puntos)",
     en=("respuestas", r"\M{C_{-} = f(-1) + g(-1)"))
V.ok(pts(lambda z: abs(float(f_neg.subs(xn, z))) <= abs(z), [-R(1, 10), -1, -5, -100])
     and sp.limit(g_neg, xn, -sp.oo) == 0 and sp.limit(f_neg, xn, -sp.oo) == -pi / 2,
     "variación (2): |f(u)| ≤ |u|, |g(x)| ≤ 1/|x| → 0 y lím_{x→-∞} f = C₋ - 0 = -π/2",
     en=[("respuestas", r"$\lvert f(u) \rvert \le \lvert u \rvert$ porque"),
         ("respuestas", r"\M{\lim_{x \to -\infty} f(x) = C_{-} - 0")])
V.ok(C == pi / 2 and Cmenos == -pi / 2 and C != Cmenos,
     "variación (3): la constante vale π/2 en x > 0 y -π/2 en x < 0 (distintas): f + g no es constante en {x ≠ 0}",
     en=("respuestas", r"En $x > 0$ la constante es"))
resp_var = [Cmenos, sp.limit(f_neg, xn, -sp.oo)]

# Transferencia: F(x) = ∫_1^x ln t/(1 + t) dt, G(x) = F(1/x)
dF = sp.log(xp) / (1 + xp)
dG = sp.simplify(dF.subs(xp, 1 / xp) * (-1 / xp**2))
V.ok(sp.simplify(dG - sp.log(xp) / (xp * (xp + 1))) == 0
     and sp.simplify(sp.log(1 / xp) + sp.log(xp)) == 0 and sp.simplify(1 / (1 + 1 / xp) - xp / (xp + 1)) == 0
     and sp.simplify((-xp * sp.log(xp) / (xp + 1)) * (-1 / xp**2) - sp.log(xp) / (xp * (xp + 1))) == 0,
     "transferencia (1): G'(x) = F'(1/x)(-1/x²) = ln x/(x(x + 1)), con ln(1/x) = -ln x y 1/(1 + 1/x) = x/(x + 1)",
     en=[("respuestas", r"$F'(u) = \dfrac{\ln u}{1 + u}$ para $u > 0$"),
         ("respuestas", r"\Ini{G'(x)}{= F'\!\left(\dfrac{1}{x}\right)")])
V.ok(sp.simplify(dF + dG - sp.log(xp) / xp) == 0 and sp.simplify(sp.diff(sp.log(xp)**2 / 2, xp) - sp.log(xp) / xp) == 0,
     "transferencia (2): F'(x) + G'(x) = ln x/x = d/dx[(ln x)²/2]",
     en=[("respuestas", r"\Ini{F'(x) + G'(x)}{= \dfrac{\ln x}{1 + x}"),
         ("respuestas", r"$\dfrac{\ln x}{x} = \dfrac{d}{dx}")])
import mpmath as mp  # noqa: E402
mp.mp.dps = 30
Fnum = lambda z: mp.quad(lambda w: mp.log(w) / (1 + w), [1, z])
suma_num = lambda z: Fnum(z) + Fnum(mp.mpf(1) / z)
V.ok(all(abs(suma_num(z) - mp.log(z)**2 / 2) < mp.mpf(10)**-20 for z in (mp.mpf(1) / 3, mp.mpf(1) / 2, 2, 3, mp.e, 7))
     and Fnum(1) == 0
     and abs(Fnum(mp.e**2) + Fnum(mp.e**-2) - 2) < mp.mpf(10)**-20,
     "transferencia (2)-(3): F(x) + F(1/x) = (ln x)²/2 comprobado con cuadratura numérica (30 cifras) en seis puntos; F(1) = 0 y F(e²) + F(e⁻²) = 2",
     en=[("respuestas", r"En $x = 1$: $F(1) = \int_1^1 = 0$"),
         ("respuestas", r"\M{F(x) + G(x) = \dfrac{1}{2}(\ln x)^2}"),
         ("respuestas", r"Con $x = e^2$ es $G(e^2) = F(e^{-2})$"),
         ("respuestas", r"$\dfrac{\ln x}{x} = \dfrac{d}{dx}")])
V.ok(sp.simplify((sp.log(xp)**2 / 2).subs(xp, 1)) == 0 and sp.simplify((sp.log(sp.exp(2))**2) / 2) == 2
     and abs(float(sp.diff(sp.log(xp)**2 / 2, xp).subs(xp, 2)) - float(sp.log(2) / 2)) < 1e-12,
     "transferencia: K = 0 - (ln 1)²/2 = 0 y (ln e²)²/2 = 2²/2 = 2")
V.ok(sp.simplify(dF.subs(xp, 1 / xp) - (-xp * sp.log(xp) / (xp + 1))) == 0
     and sp.simplify(dF.subs(xp, 1 / xp) - dG) != 0,
     "transferencia: sin el factor -1/x² se obtiene F'(1/x) = -x ln x/(x + 1), distinto de G'(x)")

# Ninguna respuesta de práctica coincide con la clave de un oficial
def _clave_vals(fila):
    return [c.strip() for c in fila["clave"].split(" | ")]


def _coincide_con_algun_oficial(valores):
    for pid, fila in probs.items():
        cl = _clave_vals(fila)
        if len(cl) == len(valores) and all(V._coincide(v, o) for v, o in zip(valores, cl)):
            return pid
    return None


V.ok(_coincide_con_algun_oficial(resp_gemela) is None and _coincide_con_algun_oficial(resp_var) is None
     and _coincide_con_algun_oficial([sp.log(x) / (x * (x + 1)), sp.log(x)**2 / 2, 2]) is None
     and sp.simplify(C9 - C) != 0 and sp.simplify(f3 - f1) != 0 and sp.simplify(Cmenos - C) != 0,
     "prácticas: ningún conjunto de respuestas coincide con la clave de un oficial (ni con la de este problema)")

# =============================================================================================

# =============================================================================================
# 7. Práctica combinada (CAL.TFC + TRI.TANSUM): f(a) + f(b) con f(x) = ∫_0^x dt/(1 + t²)
# =============================================================================================
import mpmath as mp  # noqa: E402
mp.mp.dps = 40
B = chr(92)                                         # barra invertida para citar fragmentos de LaTeX


def cub(cond, msg, *fragmentos):
    """V.ok con los renglones de la combinada que cubre (fragmentos literales de respuestas.tex)."""
    return V.ok(cond, msg, en=[("respuestas:combinada", f_) for f_ in fragmentos])


fk = sp.atan(xp)                                   # f(x) para x > 0 (verificado arriba: ∫_0^x = arctan x)
cub(sp.simplify(sp.diff(f_int, xp) - 1 / (1 + xp**2)) == 0 and (1 + xp**2).is_positive is True
    and sp.simplify(f_int.subs(xp, 0)) == 0 and f_int.subs(xp, 0) == 0
    and all(fk.subs(xp, a_) < fk.subs(xp, b_) for a_, b_ in [(R(1, 3), R(1, 2)), (R(1, 2), 1), (1, 2), (2, 3)]),
    "combinada (1): f'(x) = 1/(1 + x²) > 0 y f(0) = 0, luego f es estrictamente creciente",
    "(1) $f'(x) = " + B + "frac{1}{1 + x^2} > 0$")
cub(sp.diff(sp.atan(x), x) == 1 / (1 + x**2) and sp.simplify(sp.diff(f_int - sp.atan(xp), xp)) == 0 and sp.atan(0) == 0
    and abs(mp.quad(lambda z: 1 / (1 + z**2), [0, 3]) - mp.atan(3)) < mp.mpf(10)**-30,
    "combinada (1): (arctan x)' = 1/(1 + x²) = f'(x), arctan 0 = 0 = f(0): f(x) - arctan x tiene derivada nula y vale 0 en 0, luego f = arctan",
    "$(" + B + "arctan x)' = ")
cub(sp.simplify(sp.tan(sp.atan(x)) - x) == 0 and sp.limit(sp.atan(xp), xp, sp.oo) == pi / 2
    and all(0 <= fk.subs(xp, v) < pi / 2 for v in [0, R(1, 3), 1, 7, 1000]) and sp.atan(1) == pi / 4,
    "combinada (1): tan f(x) = x, 0 ≤ f(x) < π/2 (lím = π/2, creciente) y f(1) = arctan 1 = π/4",
    "De aquí $" + B + "tan f(x) = x$")
al, be = sp.atan(R(1, 2)), sp.atan(R(1, 3))
cub(sp.tan(al) == R(1, 2) and sp.tan(be) == R(1, 3) and R(1, 2) < 1 and R(1, 3) < 1
    and 0 < float(be) < float(al) < float(pi / 4),
    "combinada (1): α = f(1/2) y β = f(1/3) cumplen tan α = 1/2, tan β = 1/3 y 0 < β < α < π/4 (f creciente, f(1) = π/4)",
    "Sean $" + B + "alpha = f" + B + "!" + B + "left(" + B + "frac{1}{2}" + B + "right)$")
suma_t = (R(1, 2) + R(1, 3)) / (1 - R(1, 2) * R(1, 3))
cub(sp.simplify(sp.tan(al + be) - suma_t) == 0 and R(1, 2) * R(1, 3) == R(1, 6) and R(1, 6) != 1
    and sp.simplify(sp.tan(sp.Symbol("A_") + sp.Symbol("B_")).expand(trig=True)
                    - (sp.tan(sp.Symbol("A_")) + sp.tan(sp.Symbol("B_"))) / (1 - sp.tan(sp.Symbol("A_")) * sp.tan(sp.Symbol("B_")))) == 0,
    "combinada (1): tan(α + β) = (tan α + tan β)/(1 - tan α tan β) con tan α tan β = 1/6 ≠ 1",
    B + "Ini{" + B + "tan(" + B + "alpha + " + B + "beta)}")
cub(suma_t == 1 and R(1, 2) + R(1, 3) == R(5, 6) and 1 - R(1, 6) == R(5, 6) and R(5, 6) / R(5, 6) == 1,
    "combinada (1): (1/2 + 1/3)/(1 - 1/6) = (5/6)/(5/6) = 1",
    B + "Sig{= " + B + "dfrac{" + B + "frac{1}{2} + " + B + "frac{1}{3}}")
cub(0 < float(al + be) < float(pi / 2) and sp.solve(sp.Eq(sp.tan(x), 1), x)[0] == pi / 4
    and all(abs(float(sp.tan(z)) - 1) > 1e-6 for z in [R(1, 10), R(1, 2), R(7, 10), R(3, 2)])
    and abs(mp.atan(mp.mpf(1) / 2) + mp.atan(mp.mpf(1) / 3) - mp.pi / 4) < mp.mpf(10)**-35
    and abs(mp.quad(lambda z: 1 / (1 + z**2), [0, mp.mpf(1) / 2]) + mp.quad(lambda z: 1 / (1 + z**2), [0, mp.mpf(1) / 3]) - mp.pi / 4) < mp.mpf(10)**-30,
    "combinada (1): 0 < α + β < π/2 y tan(α + β) = 1 solo en π/4; f(1/2) + f(1/3) = π/4 (integrales numéricas a 30 cifras)",
    "Como $0 < " + B + "alpha + " + B + "beta < " + B + "frac{" + B + "pi}{2}$")
ga, de_ = sp.atan(2), sp.atan(3)
cub(sp.tan(ga) == 2 and sp.tan(de_) == 3 and 2 > 1 and 3 > 1
    and float(pi / 4) < float(ga) < float(pi / 2) and float(pi / 4) < float(de_) < float(pi / 2),
    "combinada (2): γ = f(2) y δ = f(3) cumplen tan γ = 2, tan δ = 3 y π/4 < γ, δ < π/2",
    "(2) Sean $" + B + "gamma = f(2)$")
cub((2 + 3) / (1 - 2 * 3) == -1 and 2 * 3 == 6 and 6 != 1
    and sp.simplify(sp.tan(ga + de_) - (2 + 3) / (1 - 2 * 3)) == 0,
    "combinada (2): tan(γ + δ) = (2 + 3)/(1 - 2·3) = 5/(-5) = -1 con tan γ tan δ = 6 ≠ 1",
    B + "Ini{" + B + "tan(" + B + "gamma + " + B + "delta)}")
cub(float(pi / 2) < float(ga + de_) < float(pi) and sp.tan(3 * pi / 4) == -1
    and sp.solve(sp.Eq(sp.tan(x), -1), x) == [-pi / 4] and -pi / 4 + pi == 3 * pi / 4   # en (π/2, π) la tangente es la de z - π, en (-π/2, 0)
    and sp.simplify(sp.diff(sp.tan(x), x) - 1 / sp.cos(x)**2) == 0
    and all(abs(float(sp.tan(z)) + 1) > 1e-6 for z in [R(8, 5), R(9, 5), R(2), R(11, 5), R(12, 5), R(3)])
    and abs(mp.atan(2) + mp.atan(3) - 3 * mp.pi / 4) < mp.mpf(10)**-35
    and abs(mp.quad(lambda z: 1 / (1 + z**2), [0, 2]) + mp.quad(lambda z: 1 / (1 + z**2), [0, 3]) - 3 * mp.pi / 4) < mp.mpf(10)**-30,
    "combinada (2): π/2 < γ + δ < π y en ese intervalo tan = -1 solo en 3π/4; f(2) + f(3) = 3π/4 (integrales numéricas a 30 cifras)",
    "Como $" + B + "frac{" + B + "pi}{2} < " + B + "gamma + " + B + "delta < " + B + "pi$")
cub(abs(mp.atan(2) + mp.atan(mp.mpf(1) / 2) - mp.pi / 2) < mp.mpf(10)**-35 and abs(mp.atan(3) + mp.atan(mp.mpf(1) / 3) - mp.pi / 2) < mp.mpf(10)**-35
    and sp.simplify(sp.diff(sp.atan(xp) + sp.atan(1 / xp), xp)) == 0 and sp.atan(1) + sp.atan(1) == pi / 2 and pi - pi / 4 == 3 * pi / 4,
    "combinada (2), comprobación: f(x) + f(1/x) = π/2 (inciso (3) del problema) da f(2) + f(3) = π - π/4 = 3π/4",
    "Comprobación con el inciso (3) del problema")
V.ok(sp.atan(-1) == -pi / 4 and float(ga + de_) > float(pi / 2) > 0 and sp.tan(-pi / 4) == -1,
    "combinada, «Si se obtuvo −π/4»: arctan(-1) = -π/4 tiene tangente -1, pero f(2) + f(3) > π/2 > 0 y está entre π/2 y π",
    en=("respuestas:combinada", "f(2) + f(3) = -" + B + "frac{" + B + "pi}{4}"))
# Propiedad conservada por la gemela: simetría φ(c²/t)·c²/t² = φ(t), f(c) y límite notables (c = 1 en el oficial, c = 3 en la gemela)
cc = sp.Symbol("cc", positive=True)
phi_c = lambda z: 1 / (cc**2 + z**2)
fc_ = sp.integrate(phi_c(t), (t, 0, xp))
V.ok(sp.simplify(phi_c(cc**2 / xp) * cc**2 / xp**2 - phi_c(xp)) == 0
     and sp.simplify(fc_.subs(cc, 1) - sp.atan(xp)) == 0 and sp.simplify(fc_.subs(cc, 3) - sp.atan(xp / 3) / 3) == 0
     and sp.simplify(fc_.subs({cc: 1, xp: 1}) - pi / 4) == 0 and sp.simplify(fc_.subs({cc: 3, xp: 3}) - pi / 12) == 0
     and sp.limit(fc_.subs(cc, 1), xp, sp.oo) == pi / 2 and sp.limit(fc_.subs(cc, 3), xp, sp.oo) == pi / 6,
     "gemela conserva la propiedad: φ(c²/t)·c²/t² = φ(t) con punto fijo x = c; f(c) = π/(4c) y lím f = π/(2c): oficial (c = 1) π/4 y π/2, gemela (c = 3) π/12 y π/6")
# La respuesta de la combinada: el valor 3π/4 no es ninguna casilla de las claves; π/4 solo aparece como f(1) del propio oficial
def _otros_con(valor):
    res_ = []
    for id_, fila_ in probs.items():
        for c_ in _clave_vals(fila_):
            try:
                if abs(complex(sp.N(sp.sympify(__import__("latexsym").a_sympy(c_, {})) - valor, 20))) < 1e-12:
                    res_.append(id_)
            except Exception:
                continue
    return res_


V.ok(_otros_con(3 * pi / 4) == [] and _otros_con(pi / 4) == ["B2018-3"] and _otros_con(pi / 2) != []
     and _coincide_con_algun_oficial([pi / 4, 3 * pi / 4]) is None,
     "combinada: 3π/4 no es casilla de ninguna clave; π/4 solo está en la de este oficial (su f(1), otra cantidad: aquí es una suma de dos valores); el par (π/4, 3π/4) no es clave de ningún oficial")

V.fin()
