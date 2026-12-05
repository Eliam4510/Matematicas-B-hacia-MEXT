"""Verificación de la Herramienta «Discriminante y número de raíces reales» (CUA.DISC).

V.fin() comprueba solo los renglones de herramienta.tex con f(x) = ax² + bx + c y D = b² − 4ac
(declarados como datos); aquí se cubren los pasos que no son identidades (casos según D, raíz
doble, recta tangente y su recíproco), los datos de la figura y los ejemplos y remisiones de
«Cuándo sirve» y «Cuándo no sirve» (contrastados con las claves oficiales de datos/problemas.csv).

Uso:  python contenido/herramientas/CUA.DISC/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, b, c, m, n, x0, r = V.simbolos("x a b c m n x_0 r")
Q = sp.Rational
F = a * x**2 + b * x + c
D = b**2 - 4 * a * c

# Resultado y demostración
V.ok(sp.simplify(F - (a * (x + b / (2 * a))**2 - D / (4 * a))) == 0,
     "completar el cuadrado: f(x) = a(x + b/2a)² − D/4a")
V.ok(sp.simplify((F / a) - ((x + b / (2 * a))**2 - D / (4 * a**2))) == 0,
     "f(x) = 0 ⇔ (x + b/2a)² = D/4a²  (dividir f entre a)",
     en=("herramienta", r"f(x) = 0 \iff \left(x + \dfrac{b}{2a}\right)^2 = \dfrac{D}{4a^2}"))
# Casos según el signo de D (comprobados con valores concretos de a, b, c)
casos = {1: [(1, -3, 2), (2, 1, -1), (-1, 0, 4)], 0: [(1, -2, 1), (4, 12, 9), (-2, 4, -2)], -1: [(1, 0, 1), (1, 1, 1), (-3, 2, -1)]}
ok_casos = True
for signo, ternas in casos.items():
    for ta, tb, tc in ternas:
        d = tb**2 - 4 * ta * tc
        raices = sp.solve(ta * x**2 + tb * x + tc, x)
        ok_casos &= (sp.sign(d) == signo) and len(raices) == {1: 2, 0: 1, -1: 0}[signo]
V.ok(ok_casos, "D > 0: 2 raíces reales; D = 0: 1; D < 0: ninguna (nueve ternas de prueba)",
     en=[("herramienta", "Si $D < 0$, el lado derecho es negativo"),
         ("herramienta", "Si $D = 0$, hay una sola raíz"),
         ("herramienta", "Si $D > 0$, hay dos raíces distintas")])
# Con D < 0 (a, b, c reales) las dos soluciones son x = (−b ± i√(−D))/2a: complejas, conjugadas y distintas
_neg = sp.Symbol("neg", positive=True)   # neg = −D > 0
_z1, _z2 = (-b + sp.I * sp.sqrt(_neg)) / (2 * a), (-b - sp.I * sp.sqrt(_neg)) / (2 * a)
_ec_ok = sp.expand(sp.expand(a * (x - _z1) * (x - _z2)) - (a * x**2 + b * x + (b**2 + _neg) / (4 * a))) == 0
_cj = sp.simplify(sp.conjugate(_z1) - _z2) == 0 and sp.simplify(_z1 - _z2) != 0
_ejem = all(len(set(sp.roots(ta * x**2 + tb * x + tc, x))) == 2 and all(not rr.is_real for rr in sp.roots(ta * x**2 + tb * x + tc, x))
             and set(sp.roots(ta * x**2 + tb * x + tc, x)) == {sp.conjugate(rr) for rr in sp.roots(ta * x**2 + tb * x + tc, x)}
             for ta, tb, tc in casos[-1])
V.ok(_ec_ok and _cj and _ejem,
     "D < 0: las soluciones x = (−b ± i√(−D))/2a son complejas conjugadas y distintas (a(x − z₁)(x − z₂) = f con c = (b² + (−D))/4a; tres ternas con D < 0)",
     en=("herramienta", "Si $D < 0$, el lado derecho es negativo"))
V.ok(sorted(sp.solve(sp.Eq(F, 0), x), key=str) == sorted([(-b + sp.sqrt(D)) / (2 * a), (-b - sp.sqrt(D)) / (2 * a)], key=str),
     "fórmula general: x = (−b ± √D)/2a")
V.ok(sp.simplify(F.subs(x, -b / (2 * a)) + D / (4 * a)) == 0 and sp.simplify((-D / (4 * a)).subs(b, 2 * sp.sqrt(a * c))) == 0,
     "f(−b/2a) = −D/4a: con D = 0 la raíz doble es la abscisa del vértice y el vértice está sobre el eje x",
     en=("herramienta", "la abscisa del vértice, y allí se anula"))

# Recta tangente: g(x) = f(x) − (mx + n) = ax² + (b − m)x + (c − n); si D_g = 0, g = a(x − x₀)²
G = sp.expand(F - (m * x + n))
Dp = sp.discriminant(G, x)
V.ok(sp.expand(G - (a * x**2 + (b - m) * x + (c - n))) == 0 and sp.expand(Dp - ((b - m)**2 - 4 * a * (c - n))) == 0,
     "g(x) = f(x) − (mx + n) = ax² + (b − m)x + (c − n), con D_g = (b − m)² − 4a(c − n)",
     en=("herramienta", "Sea $g(x) = f(x) - (mx + n)$"))
x_d = sp.solve(sp.Eq(sp.diff(G, x), 0), x)[0]
V.ok(sp.simplify(G - a * (x - x_d)**2 - Dp / (-4 * a)) == 0
     and sp.simplify(G.subs(x, x_d) + Dp / (4 * a)) == 0 and sp.simplify(sp.diff(G, x).subs(x, x_d)) == 0
     and sp.simplify(sp.diff(F, x).subs(x, x_d) - m - sp.diff(G, x).subs(x, x_d)) == 0,
     "si D_g = 0, g(x) = a(x − x₀)² con x₀ = −(b − m)/2a: g(x₀) = 0, g′(x₀) = 0 y f′(x₀) − m = g′(x₀) = 0",
     en=("herramienta", "Si $D_g = 0$, con $x_0$ la raíz doble"))
# Recíproco: tangente en x₀ ⇒ g(x₀) = g′(x₀) = 0 ⇒ g = a(x − x₀)² ⇒ D_g = 0, con x₀ simbólico
Gx0, Gp0 = G.subs(x, x0), sp.diff(G, x).subs(x, x0)
desarrollo = a * (x - x0)**2 + Gp0 * (x - x0) + Gx0
V.ok(sp.expand(sp.diff(G, x, 2) / 2 - a) == 0 and sp.expand(G - desarrollo) == 0
     and sp.expand(desarrollo.subs({Gx0: 0, Gp0: 0}) - a * (x - x0)**2) == 0
     and sp.discriminant(sp.expand(a * (x - x0)**2), x) == 0,
     "recíproco: g(x) = a(x − x₀)² + g′(x₀)(x − x₀) + g(x₀) (g″/2 = a); con g(x₀) = g′(x₀) = 0 queda a(x − x₀)² y D_g = 0",
     en=("herramienta", "Recíprocamente, si la recta es tangente"))
# Ejemplo del recíproco: y = 2x − 1 es tangente a y = x² en x₀ = 1 (D_g = 0); y = 2x + 1 no lo es (D_g > 0)
V.ok(sp.discriminant(sp.expand(x**2 - (2 * x - 1)), x) == 0 and sp.diff(x**2, x).subs(x, 1) == 2
     and sp.discriminant(sp.expand(x**2 - (2 * x + 1)), x) > 0,
     "ejemplo del recíproco: y = 2x − 1 es tangente a y = x² en x₀ = 1 y D_g = 0; y = 2x + 1 (no tangente) tiene D_g > 0")

# Extensión (ESTANDAR §8): el Resultado no pasa de 8 líneas y la Demostración tiene de 3 a 8 renglones.
_tex = (Path(__file__).resolve().parent / "herramienta.tex").read_text(encoding="utf-8")
_dem = re.search(r"\\begin\{Demostracion\}(.*?)\\end\{Demostracion\}", _tex, re.S).group(1)
_n_dem = len(re.findall(r"^\s*\\F\{", _dem, re.M))
V.ok(3 <= _n_dem <= 8, f"extensión: la Demostración tiene {_n_dem} renglones (de 3 a 8)")
_res = re.search(r"\\begin\{Resultado\}(.*?)\\end\{Resultado\}", _tex, re.S).group(1)
_plano = re.sub(r"\s+", " ", re.sub(r"[{}$^_]", "", re.sub(r"\\[A-Za-z]+", "x", re.sub(r"\\(?:idea|textbf|textit)\{", "", _res)))).strip()
# En la vista previa, el Resultado (8 columnas, junto a la figura) lleva unos 54 caracteres por línea:
# 8 líneas son unos 430 caracteres.
V.ok(len(_plano) <= 430, f"extensión: el Resultado tiene {len(_plano)} caracteres de texto (≤ 430, unas 8 líneas)")
# Los «Cuándo sirve» son de 2 a 4 puntos y «Cuándo no sirve» de 1 a 3 frases (§4.2)
_cs = re.search(r"\\begin\{CuandoSirve\}(.*?)\\end\{CuandoSirve\}", _tex, re.S).group(1)
V.ok(2 <= len(re.findall(r"\\item\b", _cs)) <= 4, f"extensión: «Cuándo sirve» tiene {len(re.findall(r'\\item\b', _cs))} puntos (2–4)")
_cn = re.search(r"\\begin\{CuandoNoSirve\}(.*?)\\end\{CuandoNoSirve\}", _tex, re.S).group(1)
_frases = len(re.findall(r"\.(?:\s|$)", re.sub(r"\$[^$]*\$", "", _cn)))
V.ok(1 <= _frases <= 3, f"extensión: «Cuándo no sirve» tiene {_frases} frases (1–3)")

# Figura (figuras/herramienta.tex): y = x² − 1, x², x² + 1; ventana x ∈ [−1.55, 1.55], y ∈ [−1.3, 3.3]
fig = [(1, 0, -1), (1, 0, 0), (1, 0, 1)]
Ds = [tb**2 - 4 * ta * tc for ta, tb, tc in fig]
V.ok(Ds == [4, 0, -4], "figura: D = 4, 0, −4 para x² − 1, x², x² + 1")
V.ok(sp.solve(x**2 - 1, x) == [-1, 1] and sp.solve(x**2, x) == [0] and sp.solve(x**2 + 1, x) == [],
     "figura: puntos en el eje x: (±1, 0), (0, 0) y ninguno")
V.ok(all(-1.3 <= (1.45**2 + dc) <= 3.3 for dc in (-1, 0, 1)) and -1.3 <= -1 and 1.45**2 + 1 + 0.15 <= 3.4,
     "figura: las ramas y los rótulos caben en la ventana (hasta y = 3.1 en x = 1.45)")

# «Cuándo sirve»
r19 = {rr["id"]: rr for rr in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
mm = sp.Symbol("mm", real=True)
inter = sp.expand(x**2 + (mm * (x - 5) + 3)**2 - 9)   # r = 3
Dd = sp.discriminant(inter, x)
V.ok(sp.solveset(Dd >= 0, mm, sp.S.Reals) == sp.Interval(0, Q(15, 8))
     and r"\dfrac{15}{8}" in r19["B2019-1-4"]["respuesta_oficial"] and "intersects" in r19["B2019-1-4"]["enunciado"],
     "uso: en MEXT 2019 · 1-(4), con r = 3, D ≥ 0 ⇔ 0 ≤ m ≤ 15/8 (clave oficial 15/8)")
# Con una circunferencia, la distancia del centro a la recta da la misma condición sin desarrollar
dist = sp.Abs(3 - 5 * mm) / sp.sqrt(mm**2 + 1)
V.ok(sp.solveset(sp.Abs(3 - 5 * mm) <= 3 * sp.sqrt(mm**2 + 1), mm, sp.S.Reals) == sp.Interval(0, Q(15, 8))
     and sp.simplify(dist.subs(mm, 0) - 3) == 0 and sp.simplify(dist.subs(mm, Q(15, 8)) - 3) == 0
     and sp.simplify(dist.subs(mm, 1) - 3) < 0 and sp.simplify(dist.subs(mm, -1) - 3) > 0,
     "uso: la distancia del centro (0, 0) a la recta y = m(x − 5) + 3 es |3 − 5m|/√(m² + 1); d ≤ 3 ⇔ 0 ≤ m ≤ 15/8, la misma condición que D ≥ 0")
# B2018-2: con s = x², la circunferencia de centro (0, b) tangente a y = x² en x = ±t₀ da una raíz doble positiva en s
s_ = sp.Symbol("s")
t0p = sp.Symbol("t0p", positive=True)
cs = sp.expand(s_ + (s_ - (t0p**2 + Q(1, 2)))**2 - (t0p**2 + Q(1, 4)))
V.ok(sp.expand(cs - (s_ - t0p**2)**2) == 0 and sp.discriminant(cs, s_) == 0 and t0p**2 > 0
     and r"t^{2} + \dfrac{1}{2}" in r19["B2018-2"]["respuesta_oficial"] and "tangent to the parabola" in r19["B2018-2"]["enunciado"],
     "cita B2018-2: con s = x², la circunferencia de centro (0, t₀² + 1/2) y r² = t₀² + 1/4 da (s − t₀²)² = 0: raíz doble positiva en s (clave oficial)")
# Contar soluciones: t = x² (B2020-1-3), valor absoluto (B2013-3), factor cuadrático (B2024-2)
V.ok(all(sp.Poly(x**4 + av * x**2 + bv, x).count_roots() == nr
         for av, bv, nr in ((-3, 2, 4), (-2, 0, 3), (3, 2, 0), (-2, 1, 2), (-1, -2, 2)))
     and sp.solve(x**2, x) == [0],
     "t = x²: cada raíz t > 0 da dos valores de x, t = 0 da uno y t < 0 ninguno (x⁴ − 3x² + 2: 4; x⁴ − 2x²: 3; x⁴ + 3x² + 2: 0; (x² − 1)²: 2; x⁴ − x² − 2: 2)")
V.ok(sp.solve(sp.discriminant(x**2 - (3 - mm) * x + 2, x), mm) == [3 - 2 * sp.sqrt(2), 3 + 2 * sp.sqrt(2)]
     and r"0 < m < 3 - 2\sqrt{2}" in r19["B2013-3"]["respuesta_oficial"],
     "cita B2013-3: el discriminante de la rama reflejada, x² − (3 − m)x + 2, se anula en m = 3 − 2√2, extremo de la clave oficial")
a24 = sp.Symbol("a24", real=True)
f24 = x**3 + 2 * a24 * x**2 + 2 * a24 * x + 1
fac24 = sp.expand(sp.cancel(f24 / (x + 1)))
V.ok(sp.expand((x + 1) * fac24 - f24) == 0 and sp.expand(fac24 - (x**2 + (2 * a24 - 1) * x + 1)) == 0
     and sorted(sp.solve(sp.discriminant(fac24, x), a24)) == [Q(-1, 2), Q(3, 2)]
     and r"\dfrac{3}{2}" in r19["B2024-2"]["respuesta_oficial"] and r"-\dfrac{1}{2}" in r19["B2024-2"]["respuesta_oficial"],
     "cita B2024-2: f_a = (x + 1)(x² + (2a − 1)x + 1); el discriminante del factor, (2a − 1)² − 4, se anula en a = 3/2 y a = −1/2 (claves oficiales)")
# B2024-2 cuenta soluciones complejas incluidas. D ≠ 0 ⇒ el factor aporta dos distintas
# (reales o no); D = 0 ⇒ una doble, que en a = 3/2 coincide con la raíz −1 del otro factor (g_a(−1) = 3 − 2a)
_dist = {av: len(set(sp.roots(sp.expand(f24.subs(a24, av)), x))) for av in (0, 1, 2, -1, Q(3, 2), Q(-1, 2))}
V.ok(_dist == {0: 3, 1: 3, 2: 3, -1: 3, Q(3, 2): 1, Q(-1, 2): 2}
     and sp.discriminant(fac24.subs(a24, 0), x) < 0 and sp.discriminant(fac24.subs(a24, 1), x) < 0
     and sp.expand(fac24.subs(x, -1) - (3 - 2 * a24)) == 0
     and "complex" in r19["B2024-2"]["enunciado"],
     "cita B2024-2 (complejas incluidas): con D < 0 (a = 0, 1) el factor aporta dos soluciones distintas y hay 3; con D = 0, a = −1/2 da 2 y a = 3/2 da 1, porque la raíz doble coincide con −1 (g_a(−1) = 3 − 2a)")
# Con D ≠ 0 una raíz simple también puede coincidir con la de otro factor
_g = x**2 + 3 * x + 2
_tex_cs = (Path(__file__).resolve().parent / "herramienta.tex").read_text(encoding="utf-8")
V.ok(sp.discriminant(_g, x) == 1 and len(set(sp.roots(sp.expand((x + 1) * _g), x))) == 2
     and "en $(x + 1)(x^2 + 3x + 2)$, $D = 1$ y solo hay dos soluciones distintas" in _tex_cs,
     "(x + 1)(x² + 3x + 2): el factor tiene D = 1 ≠ 0 y aun así solo hay 2 soluciones distintas (−1 doble, −2)",
     en=("herramienta", "$D = 1$"))
# «Tiene solución» ⇔ D ≥ 0 tras u = log₁₀ x, que recorre todos los reales (B2015-1-1): (u + p)(u + q) + 1 = 0
u_, p_, q_, w_ = V.simbolos("u p q w")
cu = sp.expand((u_ + p_) * (u_ + q_) + 1)
V.ok(sp.expand(sp.discriminant(cu, u_) - ((q_ - p_)**2 - 4)) == 0
     and sp.solveset(w_**2 - 4 >= 0, w_, sp.S.Reals) == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval(2, sp.oo))
     and "100" in r19["B2015-1-1"]["respuesta_oficial"] and r"\dfrac{1}{100}" in r19["B2015-1-1"]["respuesta_oficial"],
     "cita B2015-1-1: con u = log₁₀ x, D = (log b − log a)² − 4 ≥ 0 ⇔ |log(b/a)| ≥ 2, es decir, b/a ≥ 100 o b/a ≤ 1/100 (clave oficial)")

# «Cuándo no sirve»: sin ecuación de segundo grado no hay discriminante; valor y derivada en x₀, o P(x₀) = P′(x₀) = 0
a15, b15, a18, b18 = V.simbolos("a15 b15 a18 b18")
P15 = x**3 - 4 * x**2 + a15 * x + b15
s15 = sp.solve([P15.subs(x, 3), sp.diff(P15, x).subs(x, 3)], [a15, b15], dict=True)[0]
P18 = x**4 + a18 * x**3 + a18 * x**2 + b18 * x - 6
s18 = sp.solve([P18.subs(x, 1), sp.diff(P18, x).subs(x, 1)], [a18, b18], dict=True)[0]
V.ok(s15 == {a15: -3, b15: 18} and s18 == {a18: -3, b18: 11}
     and r19["B2015-3"]["clave"].startswith("-3 | 18") and r19["B2018-1-3"]["clave"].startswith("-3 | 11"),
     "citas B2015-3 y B2018-1-3: una cúbica y una cuártica, sin discriminante; f(x₀) = f′(x₀) = 0 da (a, b) = (−3, 18) y (−3, 11), las claves oficiales")
Dn = sp.discriminant(a * x**2 + 2 * x + 1, x)
V.ok(sp.expand(Dn - (4 - 4 * a)) == 0 and Dn.subs(a, 1) == 0,
     "ax² + 2x + 1: D = 4 − 4a, nulo para a = 1")
V.ok(sp.solve(2 * x + 1, x) == [sp.Rational(-1, 2)] and Dn.subs(a, 0) == 4,
     "con a = 0 queda 2x + 1 = 0: una sola solución x = −1/2, y D = 4 no la detecta como raíz doble")

V.fin()
