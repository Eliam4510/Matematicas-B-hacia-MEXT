"""Verificación de MEXT 2013 · Sección 1 · Pregunta 1 (B2013-1-1)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun as C  # noqa: E402

V = Item(__file__)
x, t, theta = V.simbolos("x t theta")

# 1. Solución del oficial
f = (2 + sp.sin(x)) * (5 - sp.sin(x))
g = sp.expand((2 + t) * (5 - t))
V.ok(g == -t**2 + 3 * t + 10 and sp.expand(-(t - sp.Rational(3, 2))**2 + sp.Rational(49, 4)) == g,
     "g(t) = -t^2 + 3t + 10 = -(t - 3/2)^2 + 49/4")
V.ok(sp.Rational(3, 2) > 1 and all(sp.diff(g, t).subs(t, z) > 0 for z in [-1, 0, 1]),
     "vértice 3/2 > 1; g'(t) = -2t + 3 > 0 en [-1, 1], luego g es creciente en [-1, 1]",
     en=[("solucion", "El vértice está en $t = \\dfrac{3}{2} > 1$"),
         ("solucion", "$g(t)$ es estrictamente creciente en $[-1, 1]$"),
         ("solucion", "el parámetro $t$ recorre todo el intervalo $[-1, 1]$")])
mn = g.subs(t, -1)
V.confirmar("solucion", "mn", mn)
V.ok(mn == 6, "mínimo g(-1) = 6",
     en=("solucion", "El mínimo se alcanza en el extremo izquierdo"))
V.clave([mn])

# 2. Figura (figuras/solucion.tex)
V.ok(g.subs(t, -1) == 6 and g.subs(t, 0) == 10 and g.subs(t, 1) == 12
     and g.subs(t, sp.Rational(3, 2)) == sp.Rational(49, 4),
     "figura: (-1, 6), (0, 10), (1, 12), vértice (3/2, 49/4)")
V.ok(g.subs(t, sp.Rational(-14, 10)) > -0.5 and g.subs(t, sp.Rational(22, 10)) < 13.8,
     "figura: extremos de curva en t = -1.4 y 2.2 dentro de [-0.5, 13.8]")

# 3. Discusión y Trampa
V.ok(sp.expand(sp.diff(f, x) - sp.cos(x) * (3 - 2 * sp.sin(x))) == 0
     and sp.expand(f.subs(sp.sin(x), 1)) == 12 and sp.expand(f.subs(sp.sin(x), -1)) == 6,
     "método general: f'(x) = cos x (3 - 2 sin x); en cos x = 0 da 12 y 6",
     en=[("solucion", "\\M{f'(x) = \\cos x\\,(3 - 2\\sin x)}"),
         ("solucion", "$3 - 2\\sin x \\ge 1 > 0$"),
         ("solucion", "Con $\\cos x = 0$, $\\sin x = 1$ da $f(x) = 12$")])

# Método directo: coeficiente principal -1 < 0 (cóncava) y comparación de los dos extremos g(-1) = 6, g(1) = 12
V.ok(sp.Poly(g, t).coeff_monomial(t**2) == -1 and g.subs(t, -1) == 1 * 6 and g.subs(t, 1) == 3 * 4
     and min(g.subs(t, -1), g.subs(t, 1)) == 6
     and all(g.subs(t, sp.Rational(i, 10)) >= 6 for i in range(-10, 11)),
     "método directo: g cóncava (coeficiente -1); g(-1) = 1·6 = 6 y g(1) = 3·4 = 12; el muestreo de [-1, 1] no baja de 6",
     en=[("solucion", "El coeficiente de $t^2$ en $(2 + t)(5 - t)$ es $-1 < 0$"),
         ("solucion", "$g(-1) = 1 \\cdot 6 = 6$ y $g(1) = 3 \\cdot 4 = 12$")])

# Discusión: el vértice como punto medio de las raíces -2 y 5; el máximo en el extremo más próximo, g(1) = 12
V.ok(sp.solve(g, t) in ([-2, 5], [5, -2]) and sp.Rational(-2 + 5, 2) == sp.Rational(3, 2) > 1
     and g.subs(t, 1) == 12 and max(g.subs(t, -1), g.subs(t, 1)) == 12,
     "discusión: raíces -2 y 5 con punto medio 3/2 (vértice fuera de [-1, 1]); el máximo es g(1) = 12")

# 4. Prácticas y respuestas
# Gemela: (4 + cos x)(5 - cos x)
gg = sp.expand((4 + t) * (5 - t))
V.ok(gg == -t**2 + t + 20 and sp.expand(-(t - sp.Rational(1, 2))**2 + sp.Rational(81, 4)) == gg,
     "gemela: g(t) = -t^2 + t + 20 = -(t - 1/2)^2 + 81/4")
V.ok(abs(-1 - sp.Rational(1, 2)) > abs(1 - sp.Rational(1, 2)),
     "gemela: t = -1 está más lejos del vértice 1/2 que t = 1",
     en=[("respuestas", "Con $t = \\cos x$"),
         ("respuestas", "La parábola abre hacia abajo"),
         ("respuestas", "El mínimo en $[-1, 1]$ cae en el extremo")])
V.confirmar("respuestas", "mn", gg.subs(t, -1))
V.ok(gg.subs(t, -1) == 18 and gg.subs(t, 1) == 20 and gg.subs(t, sp.Rational(1, 2)) == sp.Rational(81, 4)
     and min(float(gg.subs(t, sp.Rational(i, 100))) for i in range(-100, 101)) == 18,
     "gemela: mínimo 18 en t = -1 (g(1) = 20; máximo 81/4 en el vértice, el «Si se obtuvo»)")

# Variación: cos 2x + 4 sin x + 1 en [0, pi]
fv = sp.cos(2 * x) + 4 * sp.sin(x) + 1
gv = -2 * t**2 + 4 * t + 2
V.ok(sp.simplify(fv - gv.subs(t, sp.sin(x))) == 0, "variación: f(x) = -2t^2 + 4t + 2")
V.ok(all(sp.diff(gv, t).subs(t, z) > 0 for z in [0, sp.Rational(1, 2)])
     and gv.subs(t, 0) == 2 and gv.subs(t, 1) == 4,
     "variación: en [0, 1], g es creciente, min 2 en t=0, max 4 en t=1",
     en=[("respuestas", "para $0 \\le x \\le \\pi$, $t$ recorre $[0, 1]$"),
         ("respuestas", "$g$ es estrictamente creciente"),
         ("respuestas", "Mínimo en $t = 0$")])
V.confirmar("respuestas", "mx", gv.subs(t, 1))
V.confirmar("respuestas", "mn", gv.subs(t, 0))

# Transferencia: f(x) = 2 sin x cos x + sin x + cos x en R, con t = sin x + cos x (recorrido por síntesis armónica)
fx = 2 * sp.sin(x) * sp.cos(x) + sp.sin(x) + sp.cos(x)
gt = t**2 + t - 1
s_ = sp.sin(x) + sp.cos(x)
V.ok(sp.simplify(s_**2 - 1 - 2 * sp.sin(x) * sp.cos(x)) == 0
     and sp.simplify(fx - gt.subs(t, s_)) == 0
     and sp.expand(gt - ((t + sp.Rational(1, 2))**2 - sp.Rational(5, 4))) == 0,
     "transferencia: t^2 = 1 + 2 sin x cos x; f = t^2 + t - 1 = (t + 1/2)^2 - 5/4",
     en=[("respuestas", "\\Ini{t^2}{= (\\sin x + \\cos x)^2"),
         ("respuestas", "\\Ini{f(x)}{= (t^2 - 1) + t = t^2 + t - 1}"),
         ("respuestas", "\\Sig{= \\left(t + \\dfrac{1}{2}\\right)^2 - \\dfrac{5}{4}}")])
V.ok(sp.simplify(s_ - sp.sqrt(2) * sp.sin(x + sp.pi / 4)) == 0
     and all(abs(float(s_.subs(x, sp.Rational(i, 50) * sp.pi))) <= float(sp.sqrt(2)) + 1e-12 for i in range(-100, 101))
     and abs(float(s_.subs(x, sp.pi / 4)) - float(sp.sqrt(2))) < 1e-12
     and abs(float(s_.subs(x, -3 * sp.pi / 4)) + float(sp.sqrt(2))) < 1e-12,
     "transferencia: t = sqrt(2) sin(x + pi/4) recorre [-sqrt(2), sqrt(2)] (alcanza ambos extremos)",
     en=("respuestas", "recorre $\\left[-\\sqrt{2}, \\sqrt{2}\\right]$ cuando $x$ es real"))
V.ok(-sp.sqrt(2) < -sp.Rational(1, 2) < sp.sqrt(2) and gt.subs(t, -sp.Rational(1, 2)) == -sp.Rational(5, 4)
     and abs(-sp.sqrt(2) + sp.Rational(1, 2)) < abs(sp.sqrt(2) + sp.Rational(1, 2)),
     "transferencia: vértice -1/2 dentro de [-sqrt(2), sqrt(2)], mínimo -5/4; el extremo más alejado es sqrt(2)",
     en=[("respuestas", "El vértice $t = -\\dfrac{1}{2}$ pertenece a"),
         ("respuestas", "El máximo cae en el extremo más alejado del vértice")])
V.confirmar("respuestas", "mx", gt.subs(t, sp.sqrt(2)))
V.confirmar("respuestas", "mn", gt.subs(t, -sp.Rational(1, 2)))
# Comprobación independiente: muestreo denso de f en un periodo (máximo 1 + sqrt(2) en x = pi/4, mínimo -5/4)
mues = [float(fx.subs(x, 2 * sp.pi * sp.Rational(i, 720))) for i in range(721)]
V.ok(abs(max(mues) - float(1 + sp.sqrt(2))) < 1e-4 and abs(min(mues) + 1.25) < 1e-4
     and abs(float(fx.subs(x, sp.pi / 4)) - float(1 + sp.sqrt(2))) < 1e-12,
     "transferencia: el muestreo de f en [0, 2pi] da máximo 1 + sqrt(2) (en pi/4) y mínimo -5/4",
     en=("respuestas", "$g\\left(\\sqrt{2}\\right) = 2 + \\sqrt{2} - 1 = 1 + \\sqrt{2}$"))
# Error típico: tomar t en [-1, 1] da máximo g(1) = 1; la respuesta no coincide con la del oficial (6)
V.ok(gt.subs(t, 1) == 1 and (1 + sp.sqrt(2), -sp.Rational(5, 4)) != (6,),
     "transferencia: «Si se obtuvo 1»: con t en [-1, 1] el máximo sería g(1) = 1; la respuesta no es la del oficial")

# Citas de la Discusión contra sus claves oficiales
r_csv = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide, casilla a casilla, con los valores dados."""
    coinciden = []
    for id_, fila in r_csv.items():
        partes = [c.strip() for c in fila.get("clave", "").split(" | ") if c.strip()]
        if len(partes) == len(valores) and all(V._coincide(v, c) for v, c in zip(valores, partes)):
            coinciden.append(id_)
    return coinciden


# §4.5: ninguna práctica da la respuesta (completa) de un oficial; se compara con todas las claves del CSV
for nombre_p, vals_p in [("gemela", [18]), ("variación", [4, 2]),
                         ("transferencia", [1 + sp.sqrt(2), -sp.Rational(5, 4)])]:
    V.ok(not oficiales_con_clave(vals_p),
         f"{nombre_p}: su respuesta {vals_p} no coincide con la clave de ningún oficial de datos/problemas.csv "
         f"(coinciden: {oficiales_con_clave(vals_p) or 'ninguno'})")
V.ok(oficiales_con_clave([10]) == ["B2020-1-1"] and "B2013-1-1" in oficiales_con_clave([6]),
     "control de la comprobación anterior: 10 se detecta como clave de B2020-1-1 y 6 como la de este oficial (y la de B2013-1-5)")
# B2006-1-3: t = log2 x recorre R; f = t^2 + t/2 + 1 con vértice t = -1/4 y mínimo 15/16 (clave oficial)
tl = sp.Symbol("tl", real=True)
V.ok(sp.simplify(tl**2 + tl / 2 + 1 - (tl + sp.Rational(1, 4))**2 - sp.Rational(15, 16)) == 0
     and r"\dfrac{15}{16}" in r_csv["B2006-1-3"]["clave"],
     "cita B2006-1-3: t = log_2 x recorre todo R y el mínimo de t^2 + t/2 + 1 está en el vértice t = -1/4 (clave oficial 15/16)")
# B2014-3: X = 2^x, y = X^3 - 9X^2 + 15X con 0 <= x <= log2 7, es decir, X en [1, 7]
Xs = sp.Symbol("X", real=True)
yX = Xs**3 - 9 * Xs**2 + 15 * Xs
V.ok(sp.simplify(sp.diff(yX, Xs) - 3 * (Xs - 1) * (Xs - 5)) == 0
     and 2**0 == 1 and sp.simplify(2**sp.log(7, 2) - 7) == 0
     and r"\log_2 7" in r_csv["B2014-3"]["enunciado"] and "-25" in r_csv["B2014-3"]["clave"]
     and r_csv["B2014-3"]["clave"].split(" | ")[0].strip() == "X^3 - 9X^2 + 15X",
     "cita B2014-3: X = 2^x con 0 <= x <= log_2 7 recorre [1, 7]; la función resultante es la cúbica X^3 - 9X^2 + 15X "
     "(primera casilla de la clave) con y' = 3(X - 1)(X - 5) (clave oficial con -25)")
# B2012-1-4: cos 2x + 3 cos x - 1 = 0 da (2c - 1)(c + 2) = 0, y |cos x| <= 1 descarta c = -2 (clave pi/3)
cc = sp.Symbol("cc", real=True)
V.ok(sp.expand(2 * cc**2 + 3 * cc - 2 - (2 * cc - 1) * (cc + 2)) == 0
     and sp.simplify(sp.cos(2 * x) + 3 * sp.cos(x) - 1 - (2 * sp.cos(x)**2 + 3 * sp.cos(x) - 2)) == 0
     and r"\dfrac{\pi}{3}" in r_csv["B2012-1-4"]["clave"],
     "cita B2012-1-4: la cota |cos x| <= 1 descarta la raíz cos x = -2 (clave oficial pi/3)")
# B2023-1-5: 1/(4 - a^3) creciente en [-3/2, 3/2]; clave 8/59 (valor en a = -3/2)
a_ = sp.Symbol("a_", real=True)
V.ok(sp.simplify(sp.diff(1 / (4 - a_**3), a_) - 3 * a_**2 / (4 - a_**3)**2) == 0
     and sp.simplify(1 / (4 - sp.Rational(-3, 2)**3) - sp.Rational(8, 59)) == 0
     and r"\dfrac{8}{59}" in r_csv["B2023-1-5"]["clave"],
     "cita B2023-1-5: extremo en un borde por monotonía (clave oficial 8/59, valor en a = -3/2)")
# B2019-1-5 y B2018-1-4: lectura del arco en el argumento nuevo (claves oficiales)
V.ok(r"\sqrt{2}" in r_csv["B2019-1-5"]["clave"] and "-1" in r_csv["B2019-1-5"]["clave"]
     and r"\sin 3x" in r_csv["B2018-1-4"]["enunciado"] and r"\dfrac{1}{2}" in r_csv["B2018-1-4"]["clave"],
     "citas B2019-1-5 y B2018-1-4: arco del argumento nuevo (x + pi/4 y 3x); claves oficiales")
# B2014-1-1: sin(theta) y cos(theta) raíces de sqrt(2) x^2 - sqrt(3) x + k: (s + c)^2 = 1 + 2 s c => k = sqrt(2)/4
sc_sum, k_ = sp.sqrt(3) / sp.sqrt(2), sp.Symbol("k_", real=True)
sc_prod = sp.solve(sp.Eq(sc_sum**2, 1 + 2 * k_ / sp.sqrt(2)), k_)[0]
V.ok(sp.simplify(sc_prod - sp.sqrt(2) / 4) == 0 and r"\dfrac{\sqrt{2}}{4}" in r_csv["B2014-1-1"]["clave"],
     "cita B2014-1-1: (sin + cos)^2 = 1 + 2 sin cos enlaza la suma con el producto de las raíces (clave oficial sqrt(2)/4)")

# =============================================================================================
# 5. Prácticas adicionales (§4.5): combinada (d) e inversa (e)
# =============================================================================================
import math  # noqa: E402

# La gemela conserva la propiedad del oficial: producto cóncavo en t = cos x cuyo mínimo se
# alcanza en un extremo de [-1, 1] (aquí g(-1) = 18 < g(1) = 20; el vértice 1/2 solo da el máximo)
V.ok(sp.Poly(gg, t).coeff_monomial(t**2) == -1 and min(gg.subs(t, -1), gg.subs(t, 1)) == gg.subs(t, -1) == 18
     and gg.subs(t, sp.Rational(1, 2)) > max(gg.subs(t, -1), gg.subs(t, 1))
     and min(float(gg.subs(t, sp.Rational(i, 100))) for i in range(-100, 101)) == float(gg.subs(t, -1)),
     "gemela: (4 + t)(5 - t) es cóncava y su mínimo en [-1, 1] está en el extremo t = -1 (18), como en el oficial (6)")


def claves_chocan(valores):
    """Oficiales cuya clave coincide con los valores dados, o (si la clave tiene varias casillas) está contenida en ellos."""
    chocan = []
    for id_, fila in r_csv.items():
        partes = [c.strip() for c in fila.get("clave", "").split(" | ") if c.strip()]
        if not partes:
            continue
        igual = len(partes) == len(valores) and all(V._coincide(v, c) for v, c in zip(valores, partes))
        libres, contenida = list(valores), len(partes) >= 2
        for c in partes:  # cada casilla de la clave debe casar con un valor distinto
            hallado = next((v for v in libres if V._coincide(v, c)), None)
            if hallado is None:
                contenida = False
                break
            libres.remove(hallado)
        if igual or contenida:
            chocan.append(id_)
    return chocan


# --- Combinada (d): t + 4/t con t = tan x y con s = sin x (TRI.MAXMIN con ALG.AMGM)
s_ = sp.Symbol("s", positive=True)
tp = sp.Symbol("tp", positive=True)
V.ok(sp.limit(sp.tan(x), x, 0, "+") == 0 and sp.limit(sp.tan(x), x, sp.pi / 2, "-") == sp.oo
     and sp.simplify(sp.diff(sp.tan(x), x) - (1 + sp.tan(x)**2)) == 0 and all(sp.tan(z) > 0 for z in (sp.pi / 12, sp.pi / 4, sp.pi / 3, sp.pi * sp.Rational(5, 11))),
     "combinada (1): tan x crece de 0 a +oo en (0, pi/2) (derivada 1 + tan^2 x > 0): recorre todos los reales positivos",
     en=("respuestas:combinada", r"(1) Sea $t = \tan x$"))
V.ok(sp.simplify(tp + 4 / tp - 4 - (tp - 2)**2 / tp) == 0 and sp.simplify(2 * sp.sqrt(tp * 4 / tp) - 4) == 0
     and all(float(tp_ + 4 / tp_) >= 4 for tp_ in (sp.Rational(1, 10), sp.Rational(1, 2), 1, 2, 3, 10, 100)),
     "combinada (1): t + 4/t >= 2 sqrt(t · 4/t) = 4, pues t + 4/t - 4 = (t - 2)^2/t >= 0",
     en=("respuestas:combinada", r"\M{t + \dfrac{4}{t} \ge 2\sqrt"))
V.ok(sp.solve(sp.Eq(tp, 4 / tp), tp) == [2] and sp.expand(2**2 - 4) == 0,
     "combinada (1): t = 4/t con t > 0 equivale a t^2 = 4, t = 2",
     en=("respuestas:combinada", r"La igualdad vale si y solo si $t = \dfrac{4}{t}$"))
V.ok(sp.simplify(sp.tan(sp.atan(2)) + 4 / sp.tan(sp.atan(2)) - 4) == 0 and 0 < sp.atan(2) < sp.pi / 2
     and round(float(sp.atan(2)), 2) == 1.11 and round(float(sp.pi / 2), 2) == 1.57,
     "combinada (1): en x = arctan 2 ≈ 1.11 (de (0, pi/2 ≈ 1.57)) vale tan x + 4/tan x = 4",
     en=("respuestas:combinada", r"Como $2 \in (0, +\infty)$"))
_x1 = [sp.Rational(i, 2000) * sp.pi for i in range(1, 1000)]
_x2 = [sp.Rational(i, 2000) * sp.pi for i in range(1, 2000)]
_f1 = [math.tan(float(m)) + 4 / math.tan(float(m)) for m in _x1]
_f2 = [math.sin(float(m)) + 4 / math.sin(float(m)) for m in _x2]
V.ok(min(_f1) >= 4 and min(_f1) < 4 + 1e-3 and min(_f2) >= 5 - 1e-12 and min(_f2) < 5 + 1e-6
     and max(math.sin(float(m)) for m in _x2) <= 1 and min(math.sin(float(m)) for m in _x2) > 0,
     "combinada: el muestreo de (0, pi/2) da mínimo 4 para tan x + 4/tan x y el de (0, pi), mínimo 5 para sin x + 4/sin x; sin x está en (0, 1]",
     en=("respuestas:combinada", r"(2) Sea $s = \sin x$"))
V.ok(sp.solve(sp.Eq(s_, 4 / s_), s_) == [2] and sp.simplify(s_ + 4 / s_ - 4 - (s_ - 2)**2 / s_) == 0,
     "combinada (2): s + 4/s >= 4 con igualdad solo si s = 2",
     en=("respuestas:combinada", r"La misma cota da"))
V.ok(2 > 1 and sp.solveset(sp.Eq(sp.sin(x), 2), x, sp.S.Reals) == sp.S.EmptySet and 4 < 5,
     "combinada (2): s = 2 no pertenece a (0, 1] (sin x = 2 no tiene solución real), así que la cota 4 no se alcanza",
     en=("respuestas:combinada", r"Pero $2 \notin (0, 1]$"))
V.ok(sp.simplify(s_ + 4 / s_ - 5 - (s_ - 1) * (s_ - 4) / s_) == 0 and sp.expand((s_ - 1) * (s_ - 4)) == s_**2 - 5 * s_ + 4
     and all((sv - 1) * (sv - 4) / sv >= 0 for sv in (sp.Rational(1, 100), sp.Rational(1, 2), sp.Rational(9, 10), 1))
     and (sp.Rational(1, 2) - 1) < 0 and (sp.Rational(1, 2) - 4) < 0 and (3 - 1) * (3 - 4) < 0,
     "combinada (2): s + 4/s - 5 = (s - 1)(s - 4)/s >= 0 en (0, 1] (s - 1 <= 0, s - 4 < 0, s > 0); en s = 3 sería negativo",
     en=("respuestas:combinada", r"s + \dfrac{4}{s} - 5 = \dfrac{s^2 - 5s + 4}{s}"))
V.ok(sp.solveset(sp.Eq((s_ - 1) * (s_ - 4), 0), s_, sp.Interval(0, 1)) == sp.FiniteSet(1)
     and 1 + sp.Integer(4) / 1 == 5 and sp.sin(sp.pi / 2) + 4 / sp.sin(sp.pi / 2) == 5,
     "combinada (2): la diferencia se anula solo con s = 1 (x = pi/2) y entonces g = 1 + 4 = 5",
     en=("respuestas:combinada", r"La diferencia se anula solo si $s = 1$"))
V.ok(not claves_chocan([4, sp.atan(2), 5, sp.pi / 2]) and not claves_chocan([4, 5]),
     "combinada: sus respuestas (4, arctan 2; 5, pi/2) no coinciden con la clave de ningún oficial de datos/problemas.csv")
V.ok(min(_f2) > 4 and all(sv != 2 for sv in (math.sin(float(m)) for m in _x2)),
     "combinada, «Si se obtuvo 4» en (2): sin x + 4/sin x > 4 para todo x de (0, pi) (muestreo), pues la igualdad exigiría sin x = 2")

# --- Inversa (e): (a + sin x)(5 - sin x) con mínimo 12; luego el máximo
av = sp.Symbol("a", real=True)
gt_a = (av + t) * (5 - t)
V.ok(sp.Poly(sp.expand(gt_a), t).coeff_monomial(t**2) == -1 and sp.expand(gt_a.subs(t, -1) - 6 * (av - 1)) == 0
     and sp.expand(gt_a.subs(t, 1) - 4 * (av + 1)) == 0,
     "inversa (1): g(t) = (a + t)(5 - t) tiene coeficiente principal -1; g(-1) = 6(a - 1) y g(1) = 4(a + 1)",
     en=[("respuestas:inversa", r"(1) Con $t = \sin x \in [-1, 1]$"),
         ("respuestas:inversa", r"El mínimo de $g$ en $[-1, 1]$ es el menor")])
V.ok(sp.solveset(6 * (av - 1) <= 4 * (av + 1), av, sp.S.Reals) == sp.Interval(-sp.oo, 5)
     and sp.expand(4 * (av + 1) - 6 * (av - 1) - (10 - 2 * av)) == 0,
     "inversa (1): 6(a - 1) <= 4(a + 1) equivale a 2a <= 10, es decir, a <= 5",
     en=("respuestas:inversa", r"\M{6(a - 1) \le 4(a + 1) \iff 2a \le 10"))
_a1 = sp.solve(sp.Eq(6 * (av - 1), 12), av)
_a2 = sp.solve(sp.Eq(4 * (av + 1), 12), av)
V.ok(_a1 == [3] and 3 <= 5 and sp.expand(6 * (3 - 1) - 12) == 0,
     "inversa (1): con a <= 5, 6(a - 1) = 12 da a - 1 = 2 y a = 3, que cumple a <= 5",
     en=("respuestas:inversa", r"Si $a \le 5$, el mínimo es"))
V.ok(_a2 == [2] and not (2 > 5),
     "inversa (1): con a > 5, 4(a + 1) = 12 da a = 2, que no cumple a > 5",
     en=("respuestas:inversa", r"Si $a > 5$, el mínimo es"))
V.confirmar("respuestas:inversa", "a", _a1[0])
V.ok(gt_a.subs({av: 3, t: -1}) == 2 * 6 == 12 and gt_a.subs({av: 3, t: 1}) == 4 * 4 == 16 and 12 < 16,
     "inversa (1): con a = 3, g(-1) = 12 y g(1) = 16; el mínimo es 12",
     en=("respuestas:inversa", r"En efecto, $g(-1) = 2 \cdot 6 = 12$"))
V.ok(gt_a.subs({av: 2, t: -1}) == 1 * 6 == 6 and gt_a.subs({av: 2, t: 1}) == 3 * 4 == 12 and min(6, 12) == 6 != 12,
     "inversa (1): con a = 2, g(-1) = 6 y g(1) = 12; el mínimo es 6 y no 12",
     en=("respuestas:inversa", r"con $a = 2$, $g(1) = 3 \cdot 4 = 12$"))
# Unicidad: el mínimo de f(x) sobre un periodo vale 12 solo para a = 3 (malla de a = k/4 en [-8, 12] y muestreo de f)


def minimo_f(aval, n=800):
    return min(float(((aval + sp.sin(sp.pi * i / n * 2)) * (5 - sp.sin(sp.pi * i / n * 2))).evalf()) for i in range(n + 1))


_mallaA = [sp.Rational(k, 4) for k in range(-32, 49)]
_min_exacto = {aval: min(gt_a.subs({av: aval, t: -1}), gt_a.subs({av: aval, t: 1})) for aval in _mallaA}
V.ok([aval for aval in _mallaA if _min_exacto[aval] == 12] == [3]
     and all(abs(minimo_f(aval) - float(_min_exacto[aval])) < 1e-3 for aval in (sp.Integer(-2), 1, 2, 3, 5, 7))
     and abs(minimo_f(sp.Integer(3)) - 12) < 1e-9,
     "inversa (1): el mínimo de f es min{6(a - 1), 4(a + 1)} (comprobado con un muestreo de f en 6 valores de a) y vale 12 solo con a = 3",
     )
_f3 = [float(gt_a.subs({av: 3, t: sp.sin(sp.pi * i / 400 * 2)})) for i in range(401)]
V.ok(sp.expand(gt_a.subs(av, 3) - (-t**2 + 2 * t + 15)) == 0 and sp.expand(-(t - 1)**2 + 16 - (-t**2 + 2 * t + 15)) == 0,
     "inversa (2): con a = 3, g(t) = -t^2 + 2t + 15 = -(t - 1)^2 + 16",
     en=("respuestas:inversa", r"(2) Con $a = 3$:"))
V.ok(gt_a.subs({av: 3, t: 1}) == 16 and abs(max(_f3) - 16) < 1e-9 and abs(min(_f3) - 12) < 1e-9
     and all(gt_a.subs({av: 3, t: sp.Rational(i, 10)}) <= 16 for i in range(-10, 11)),
     "inversa (2): con a = 3, el vértice t = 1 es el extremo derecho de [-1, 1] y el máximo de f es g(1) = 16 (muestreo de f: 12 y 16)",
     en=("respuestas:inversa", r"El vértice $t = 1$ es el extremo derecho"))
V.ok(sp.simplify((3 + t) + (5 - t)) == 8 and (3 + 1) == 4 == (5 - 1) and all((3 + sp.Rational(i, 10)) > 0 and (5 - sp.Rational(i, 10)) > 0 for i in range(-10, 11))
     and 4**2 == 16 and all(gt_a.subs({av: 3, t: sp.Rational(i, 10)}) <= 16 for i in range(-10, 11)),
     "inversa (2): los factores 3 + t y 5 - t son positivos en [-1, 1], suman 8 y valen 4 y 4 en t = 1: g <= 4^2 = 16, con igualdad",
     en=("respuestas:inversa", r"Comprobación con las medias"))
V.ok(min(_min_exacto[sp.Integer(2)], 100) == 6 and _min_exacto[sp.Integer(3)] == 12 and gt_a.subs({av: 2, t: 1}) == 12 and 6 != 12,
     "inversa, «Si se obtuvo a = 2»: con a = 2, g(1) = 12 pero g(-1) = 6 es menor; el mínimo es 6")
V.ok(not claves_chocan([3, 16]) and not claves_chocan([3]),
     "inversa: sus respuestas (3 y 16) no coinciden con la clave de ningún oficial de datos/problemas.csv")
V.ok("B2013-1-1" in claves_chocan([6]),
     "control de la comprobación de claves: 6 se detecta como la clave de este oficial")

V.fin()
