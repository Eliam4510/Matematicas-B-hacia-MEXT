"""Verificación de MEXT 2019 · Sección 3 (B2019-3).

Comprueba el orden de derivadas y funciones en x < 0 (con inversión por TVM),
las integrales I_1 e I_2 y su suma exacta 1/6, la clave oficial de 8 casillas,
las coordenadas de figuras/solucion.tex y figuras/profundizar.tex, el desarrollo
de Taylor y cotas de e^{-1} en profundizar.tex, las citas a oficiales y las tres prácticas.

Uso:  python contenido/oficiales/B2019-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, n, k = V.simbolos("x t n k")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = sp.exp(x)
g = 1 + x
h = 1 + x + x**2 / 2
df, dg, dh = sp.diff(f, x), sp.diff(g, x), sp.diff(h, x)

V.ok(df == sp.exp(x) and dg == 1 and dh == 1 + x
     and df.subs(x, 0) == dg.subs(x, 0) == dh.subs(x, 0) == 1,
     "(1): f'(x) = e^x, g'(x) = 1, h'(x) = 1 + x; coinciden en x = 0 con valor 1",
     en=("solucion", "Derivamos las tres funciones"))
V.ok(sp.diff(f, x) == sp.exp(x) and all(float(f.subs(x, z)) < 1 for z in (-2, -1, -R(1, 2), -R(1, 10))),
     "(1): e^x es estrictamente creciente y f'(x) = e^x < 1 = g'(x) para x < 0",
     en=("solucion", "Como $(e^x)' = e^x > 0$"))
D1 = df - dh
dD1 = sp.diff(D1, x)
V.ok(D1 == sp.exp(x) - 1 - x and D1.subs(x, 0) == 0 and dD1 == sp.exp(x) - 1
     and all(float(dD1.subs(x, z)) < 0 for z in (-2, -1, -R(1, 2)))
     and all(float(D1.subs(x, z)) > 0 for z in (-2, -1, -R(1, 2))),
     "(1): D_1(x) = e^x - 1 - x cumple D_1(0) = 0, D_1'(t) < 0 en t < 0 => por TVM en [x, 0], D_1(x) > 0 => h' < f'",
     en=[("solucion", "Definimos $D_1(x) = f'(x) - h'(x)"),
         ("solucion", "D_1(0) - D_1(x) = D_1'(c)"),
         ("solucion", "Como $D_1(0) = 0$, queda $-D_1(x) < 0$"),
         ("solucion", "Reuniendo ambas desigualdades para $x < 0$")])

# (2) Orden de f, g, h para x < 0 (inversión por TVM)
V.ok(f.subs(x, 0) == 1 and g.subs(x, 0) == 1 and h.subs(x, 0) == 1,
     "(2): f(0) = g(0) = h(0) = 1",
     en=("solucion", "En $x = 0$ las tres funciones coinciden"))
E = f - h
# Cadena de derivadas: h' = g, g' = 1, f' = f (Estrategia y (2)); (1) h' < f' es literalmente g < f
V.ok(sp.simplify(dh - g) == 0 and dg == 1 and sp.simplify(df - f) == 0
     and all(float(dh.subs(x, z)) < float(df.subs(x, z)) < float(dg.subs(x, z))
             and float(g.subs(x, z)) < float(f.subs(x, z)) for z in (-3, -1, -R(1, 2), -R(1, 10))),
     "(2): h' = g y f' = f, de modo que h'(x) < f'(x) de (1) es g(x) < f(x) en x < 0 (cadena de derivadas)",
     en=("solucion", "Como $h'(x) = 1 + x = g(x)$ y $f'(x) = e^x = f(x)$"))
V.ok(E.subs(x, 0) == 0 and sp.simplify(sp.diff(E, x) - (f - g)) == 0
     and all(float(sp.diff(E, x).subs(x, z)) > 0 and float(E.subs(x, z)) < 0 for z in (-2, -1, -R(1, 2)))
     and sp.integrate(sp.diff(E, x), (x, -1, 0)) == E.subs(x, 0) - E.subs(x, -1),
     "(2): E = f - h tiene E(0) = 0 y E' = f - g > 0 en t < 0 => TVM en [x, 0] da E(x) < 0 => f(x) < h(x)",
     en=[("solucion", "Sea $E(x) = f(x) - h(x)$"),
         ("solucion", "E(0) - E(x) = E'(c)"),
         ("solucion", "Como $E(0) = 0$, resulta"),
         ("solucion", "Por tanto, para todo $x < 0$ el orden se invierte")])
# Método directo (Discusión): evaluar en x = -1 y justificar con e > 2; e^x > 1 + x en x != 0 y e^x < 1 en x < 0
V.ok(dh.subs(x, -1) == 0 and df.subs(x, -1) == sp.exp(-1) and dg.subs(x, -1) == 1
     and 0 < float(sp.exp(-1)) < 1
     and g.subs(x, -1) == 0 and f.subs(x, -1) == sp.exp(-1) and h.subs(x, -1) == R(1, 2)
     and float(sp.exp(-1)) < 0.5 and 2 < float(sp.E),
     "método directo: en x = -1, h' = 0 < f' = 1/e < g' = 1 y g = 0 < f = 1/e < h = 1/2 (1/e < 1/2 porque e > 2)",
     en=[("solucion", "El orden es único para todo"),
         ("solucion", r"h^{\prime}(-1) = 0 < f^{\prime}(-1)"),
         ("solucion", "g(-1) = 0 < f(-1) = e^{-1} < h(-1)")])
_zs = [-6, -3, -1, -R(1, 2), -R(1, 100), R(1, 100), R(1, 2), 1, 3]
V.ok(all(float(sp.exp(z) - (1 + z)) > 0 for z in _zs) and all(float(sp.exp(z)) < 1 for z in _zs if z < 0)
     and sp.diff(sp.exp(x) - 1 - x, x).subs(x, 0) == 0 and sp.diff(sp.exp(x) - 1 - x, x, 2) == sp.exp(x),
     "método general: e^x > 1 + x para x != 0 (tangente en 0 bajo la curva convexa) y e^x < 1 para x < 0")

# (3) Integrales I_1, I_2 y comprobación I_1 + I_2 = 1/6
I1 = sp.integrate(f - g, (x, -1, 0))
I2 = sp.integrate(h - f, (x, -1, 0))
V.confirmar("solucion", "I_1", I1)
V.confirmar("solucion", "I_2", I2)
V.ok(sp.simplify(I1 - (R(1, 2) - 1 / sp.E)) == 0
     and sp.simplify(I2 - (1 / sp.E - R(1, 3))) == 0
     and sp.simplify(I1 + I2 - R(1, 6)) == 0
     and sp.integrate(h - g, (x, -1, 0)) == R(1, 6),
     "(3): I_1 = 1/2 - 1/e, I_2 = 1/e - 1/3 y I_1 + I_2 = ∫_{-1}^0 (x²/2) dx = 1/6",
     en=[("solucion", "En $[-1, 0)$ se cumple $g(x) < f(x) < h(x)$"),
         ("solucion", "\\Ini{I_1}{= \\int_{-1}^{0}"),
         ("solucion", "\\Sig{= (1 - 0 - 0)"),
         ("solucion", "\\Ini{I_2}{= \\int_{-1}^{0}"),
         ("solucion", "\\Sig{= \\left[x + \\dfrac{x^2}{2}"),
         ("solucion", "\\Sig{= (0 - 1)"),
         ("solucion", "Comprobación por suma exacta")])

# Clave oficial (8 casillas; cadenas LaTeX para las 6 funciones)
V.clave(["h'(x)", "f'(x)", "g'(x)", "g(x)", "f(x)", "h(x)", I1, I2])

# Enunciado fiel (CSV conserva etiquetas (1)-(3) que van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 8 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 8,
     "enunciado y traducción: 8 casillas ① a ⑧ en el orden de la clave")

# Figuras (solucion.tex y profundizar.tex)
V.ok(g.subs(x, -1) == 0 and h.subs(x, -1) == R(1, 2)
     and abs(float(f.subs(x, -1)) - 0.36788) < 1e-4
     and all(float(g.subs(x, z)) < float(f.subs(x, z)) < float(h.subs(x, z)) for z in (-1, -R(1, 2), -R(1, 4)))
     and float(g.subs(x, R(45, 100))) < float(h.subs(x, R(45, 100))) < float(f.subs(x, R(45, 100))) < 1.72,
     "figura solucion: puntos exactos en x = -1 y x = 0, g < f < h en x < 0, g < h < f en x > 0, ventana [-1.26, 0.52] × [-0.22, 1.72]")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(float(I1) > 0 and float(I2) > 0 and 2 < float(sp.E) < 3,
     "Discusión: I_1 > 0 ⇔ e > 2 y I_2 > 0 ⇔ e < 3 (cotas 2 < e < 3)",
     en=[("solucion", "$I_1 = \\dfrac{1}{2} - \\dfrac{1}{e} > 0"),
         ("solucion", "$I_2 = \\dfrac{1}{e} - \\dfrac{1}{3} > 0")])
V.ok(float(1 / sp.E - R(1, 2)) < 0 and abs(float(1 / sp.E - R(1, 2)) - (-0.1321)) < 1e-3,
     "Trampa: 1/e - 1/2 ≈ -0.13 < 0, imposible para la integral de un valor absoluto")

# =============================================================================================
# 3. Para profundizar (profundizar.tex): Taylor de e^x, alternancia en x < 0, cotas de e^{-1}, citas
# =============================================================================================
def T_pol(m, var=x):
    return sum(var**j / sp.factorial(j) for j in range(m + 1))

V.ok(T_pol(0) == 1 and float(sp.exp(1) - 1) > 0 and float(sp.exp(-1) - 1) < 0,
     "profundizar: caso base n = 0: R_0(x) = e^x - 1 > 0 en x > 0 y < 0 en x < 0",
     en=("profundizar", "Base $n = 0$"))
V.ok(all(sp.expand(sp.diff(T_pol(m), x) - T_pol(m - 1)) == 0 for m in range(1, 8)),
     "profundizar: T_n'(x) = T_{n-1}(x) y R_n'(x) = R_{n-1}(x) con R_n(0) = 0 (comprobado n = 1..7)",
     en=("profundizar", "Enlace ($n \\ge 1$)"))
_xs_neg = [-4, -3, R(-5, 2), -2, R(-19, 10), -1, R(-1, 2), R(-1, 10)]
_xs_pos = [R(1, 10), 1, 3]
_eN = lambda z: sp.N(sp.exp(z), 40)
_TN = lambda m, z: sp.N(T_pol(m).subs(x, z), 40)
V.ok(all(_eN(z) - _TN(m, z) > 0 for z in _xs_pos for m in range(10))
     and all((-1)**(m + 1) * (_eN(z) - _TN(m, z)) > 0 for z in _xs_neg for m in range(10))
     and all(abs(_eN(z) - _TN(m, z)) < abs(sp.N(R(z) ** (m + 1) / sp.factorial(m + 1), 40))
             for z in _xs_neg for m in range(10)),
     "profundizar: R_n > 0 en x > 0; signo (-1)^{n+1} de R_n y cota |R_n| < |x|^{n+1}/(n+1)! para x = -4, -3, -5/2, -2, -19/10, -1, -1/2, -1/10 y n = 0..9",
     en=[("profundizar", "Paso en $x > 0$"),
         ("profundizar", "Paso en $x < 0$"),
         ("profundizar", "Cota del error en $x < 0$")])
# Impares abajo y pares arriba para todo x < 0 (incluso x <= -2): T_{2k+1} < e^x < T_{2m}
V.ok(all(max(_TN(2 * k + 1, z) for k in range(5)) < _eN(z) < min(_TN(2 * m, z) for m in range(5))
         for z in _xs_neg),
     "profundizar: T_{2k+1}(x) < e^x < T_{2m}(x) para todo x < 0 de la muestra (-4 ... -1/10)")
# Identidad T_{n+2} - T_n = x^{n+1}/(n+2)! * (n+2+x): simbólica (n genérico) y para n = 0..9
_nn = sp.Symbol("nn", integer=True, nonnegative=True)
_dif_sim = sp.gammasimp((x**(_nn + 1) / sp.factorial(_nn + 1) + x**(_nn + 2) / sp.factorial(_nn + 2)
                         - x**(_nn + 1) / sp.factorial(_nn + 2) * (_nn + 2 + x)).rewrite(sp.gamma))
V.ok(_dif_sim == 0
     and all(sp.expand(T_pol(m + 2) - T_pol(m) - x**(m + 1) / sp.factorial(m + 2) * (m + 2 + x)) == 0 for m in range(10)),
     "profundizar: T_{n+2} - T_n = x^{n+1}/(n+1)! + x^{n+2}/(n+2)! = x^{n+1}/(n+2)! (n+2+x), simbólico y n = 0..9",
     en=[("profundizar", "\\Ini[Encajamiento:]{T_{n+2}(x) - T_n(x)}"),
         ("profundizar", "\\Sig{= \\dfrac{x^{n+1}}{(n + 2)!}(n + 2 + x)}")])
# Encajamiento monótono completo exactamente en -2 < x < 0; falla en x <= -2 (n = 0)
def _cadena(z):
    imp = [_TN(2 * k + 1, z) for k in range(5)]
    par = [_TN(2 * m, z) for m in range(5)][::-1]
    seq = imp + [_eN(z)] + par
    return all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))
V.ok(all(_cadena(z) for z in (R(-19, 10), R(-3, 2), -1, R(-1, 2), R(-1, 10)))
     and not any(_cadena(z) for z in (-2, R(-5, 2), -3, -4))
     and T_pol(2).subs(x, -3) == R(5, 2) and T_pol(0).subs(x, -3) == 1
     and T_pol(2).subs(x, -2) == T_pol(0).subs(x, -2)
     and all(sp.solve(x + m + 2 > 0, x) == sp.Lt(-(m + 2), x) for m in range(10)),
     "profundizar: la cadena T_1 < T_3 < ... < e^x < ... < T_2 < T_0 vale en -2 < x < 0 y falla en x <= -2 (T_2(-3) = 5/2 > 1 = T_0(-3))")
vals_T = [T_pol(m).subs(x, -1) for m in range(7)]
vals_T = [T_pol(m).subs(x, -1) for m in range(7)]
V.ok(vals_T[:5] == [1, 0, R(1, 2), R(1, 3), R(3, 8)]
     and vals_T[3] < sp.exp(-1) < vals_T[4] and R(8, 3) < sp.E < 3 and R(1, 3) < sp.exp(-1) < R(3, 8)
     and float(R(3, 8)) - float(sp.exp(-1)) < float(R(1, 120)) < 0.01,
     "profundizar: T_0..T_4(-1) = 1, 0, 1/2, 1/3, 3/8; 1/3 < e^{-1} < 3/8, 8/3 < e < 3 y error de T_4(-1) < 1/5! < 0.01",
     en=[("profundizar", "$T_1(-1) = 0$"),
         ("profundizar", r"$T_4(-1) = \dfrac{1}{3} + \dfrac{1}{24} = \dfrac{3}{8}$")])
# Cierre «Dónde ahorra tiempo»: 1 + x < e^x < 1 + x + x²/2 en x < 0 y 2 < e < 3 (más fino 8/3 < e < 3)
V.ok(all(float(1 + z) < float(sp.exp(z)) < float(1 + z + z**2 / 2) for z in (-6, -3, -1, -R(1, 2), -R(1, 100)))
     and 2 < sp.E < 3 and R(8, 3) < sp.E < 3,
     "profundizar: 1 + x < e^x < 1 + x + x²/2 en x < 0 y 2 < e < 3 (8/3 < e < 3)")
V.ok(float(I1) < float(R(1, 6)) and abs(float(I1) - 0.132) < 0.001
     and float(I2) < float(R(1, 24)) and abs(float(I2) - 0.035) < 0.001
     and all(sp.integrate((-x)**(m + 1) / sp.factorial(m + 1), (x, -1, 0)) == R(1, sp.factorial(m + 2)) for m in range(1, 6)),
     "profundizar: I_1 < 1/6, I_2 < 1/24 y cota general 1/(n+2)! (la suma exacta 1/6 se comprueba en la Solución)",
     en=("profundizar", "$I_1 = \\int_{-1}^{0} R_1(x)\\,dx"))
# Figura profundizar: T_1(-1)=0 < T_3(-1)=1/3 < e^{-1} < T_2(-1)=1/2
V.ok(T_pol(1).subs(x, -1) < T_pol(3).subs(x, -1) < sp.exp(-1) < T_pol(2).subs(x, -1),
     "figura profundizar: T_1 < T_3 < e^x < T_2 en x = -1")
# Ventana de la figura profundizar: x en [-2.25, 0.65], y en [-0.35, 1.85]; dominios dibujados y rótulos
_vx, _vy = (R(-225, 100), R(65, 100)), (R(-35, 100), R(185, 100))
_dom = {"T1": (R(-132, 100), R(55, 100), T_pol(1)), "T2": (R(-215, 100), R(55, 100), T_pol(2)),
        "ex": (R(-215, 100), R(55, 100), sp.exp(x))}
_ok_ventana = all(_vx[0] <= a and b <= _vx[1] for a, b, _ in _dom.values())
for _a, _b, _fun in _dom.values():
    _ys = [float(_fun.subs(x, _a + (_b - _a) * i / 40)) for i in range(41)]
    _ok_ventana = _ok_ventana and min(_ys) >= float(_vy[0]) and max(_ys) <= float(_vy[1])
_rot = [(R(-185, 100), R(102, 100)), (R(-192, 100), R(22, 100)), (R(-192, 100), R(-16, 100)),
        (R(-120, 100), R(-22, 100)), (0, 1), (0, 0), (-1, 0), (-1, R(1, 2))]
_ok_ventana = _ok_ventana and all(_vx[0] <= px <= _vx[1] and _vy[0] <= py <= _vy[1] for px, py in _rot)
V.ok(_ok_ventana and abs(float(T_pol(2).subs(x, R(-215, 100))) - 1.1612) < 1e-3,
     "figura profundizar: T_1, T_2, e^x y los rótulos caen en la ventana [-2.25, 0.65] × [-0.35, 1.85]")

# Citas en «Dónde ahorra tiempo en el examen» verificadas contra datos/problemas.csv (sin spoilers en el .tex)
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("e^{-x}" in probs["B2012-2"]["enunciado"] and r"\dfrac{2}{e}" in probs["B2012-2"]["clave"],
     "cita B2012-2: problema de tangente a y = e^{-x} con área máxima en función de e^{-1} (clave oficial)")
V.ok("2 \\log x" in probs["B2010-7"]["enunciado"] and r"\dfrac{\boxed{\text{G}}}{e}" in probs["B2010-7"]["enunciado"]
     and "Napier" in probs["B2025-2"]["enunciado"] and r"\dfrac{1}{2e}" in probs["B2025-2"]["enunciado"],
     "citas B2010-7 y B2025-2: problemas de logaritmo natural en cuyos datos o claves aparecen e y e^{-1} (sin citar ningún resultado de la clave)")
# Regla 1: la continuidad de D en [x, 0] es imprescindible. Contraejemplo: D(t) = -1/t en t < 0 y D(0) = 0
# tiene D' = 1/t² > 0 en (x, 0) y D(0) = 0, pero D(x) > 0 (la conclusión D(x) < 0 falla); D no es continua en 0
_tt = sp.Symbol("tt", negative=True)
_Dce = -1 / _tt
V.ok(sp.diff(_Dce, _tt) == 1 / _tt**2 and all(sp.diff(_Dce, _tt).subs(_tt, z) > 0 for z in (-3, -1, -R(1, 10)))
     and all(_Dce.subs(_tt, z) > 0 for z in (-3, -1, -R(1, 10)))
     and sp.limit(_Dce, _tt, 0, "-") == sp.oo,
     "regla 1: sin continuidad de D en [x, 0] falla (D = -1/t con D(0) = 0 tiene D' > 0 en (x, 0) pero D(x) > 0; el límite en 0⁻ es +∞)")
# Remisiones de «Lo que te llevas» (reglas 1 y 2): comparten de verdad la idea que se dice
_abs_x = sp.integrate(-x * (x - 1), (x, 0, 1)) + sp.integrate(x * (x - 1), (x, 1, 2))
V.ok(r"|x(x - 1)|" in probs["B2009-1-4"]["enunciado"]
     and _abs_x != sp.integrate(x * (x - 1), (x, 0, 2)),
     "regla 2 · cita B2009-1-4: integral con valor absoluto cuyo signo hay que decidir antes de integrar (sin él sale otra cantidad)")
_f18 = sp.atan(x) + sp.atan(1 / x)
V.ok("is a constant" in probs["B2018-3"]["enunciado"] and sp.simplify(sp.diff(_f18, x)) == 0,
     "regla 1 · cita B2018-3: f + g, con f = arctan y g(x) = f(1/x), tiene derivada nula, luego es constante")
V.ok("area of the region bounded by" in probs["B2025-2"]["enunciado"] and "C_2" in probs["B2025-2"]["enunciado"],
     "regla 2 · cita B2025-2: área de la región limitada por una parábola y una recta, donde hay que decidir cuál queda arriba")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela: f = e^{2x}, g = 1 + 2x + 2x², h = 1 + 2x en x < 0, [-1, 0]
fg, gg, hg = sp.exp(2 * x), 1 + 2 * x + 2 * x**2, 1 + 2 * x
dfg, dgg, dhg = sp.diff(fg, x), sp.diff(gg, x), sp.diff(hg, x)
V.ok(dfg == 2 * sp.exp(2 * x) and dgg == 2 + 4 * x and dhg == 2
     and all(float(dgg.subs(x, z)) < float(dfg.subs(x, z)) < float(dhg.subs(x, z)) for z in (-2, -1, -R(1, 2))),
     "gemela (1): g'(x) < f'(x) < h'(x) para x < 0",
     en=[("respuestas", "(1) $f'(x) = 2e^{2x}$"),
         ("respuestas", "Sea $D_1(x) = f'(x) - g'(x)"),
         ("respuestas", "Luego $g'(x) < f'(x) < h'(x)$")])
V.ok(fg.subs(x, 0) == gg.subs(x, 0) == hg.subs(x, 0) == 1
     and all(float(hg.subs(x, z)) < float(fg.subs(x, z)) < float(gg.subs(x, z)) for z in (-2, -1, -R(1, 2)))
     and sp.simplify(dgg - 2 * hg) == 0 and sp.simplify(dfg - 2 * fg) == 0
     and all(float(dgg.subs(x, z)) < float(dfg.subs(x, z)) and float(hg.subs(x, z)) < float(fg.subs(x, z)) for z in (-2, -1, -R(1, 2)))
     and (fg - gg).subs(x, 0) == 0 and sp.simplify(sp.diff(fg - gg, x) - (dfg - dgg)) == 0
     and all(float(sp.diff(fg - gg, x).subs(x, z)) > 0 and float((fg - gg).subs(x, z)) < 0 for z in (-2, -1, -R(1, 2))),
     "gemela (2): g' = 2h y f' = 2f (g' < f' equivale a h < f); E = f - g crece hasta E(0) = 0, luego h(x) < f(x) < g(x) para x < 0",
     en=[("respuestas", "(2) En $x = 0$ vale $f(0) = g(0) = h(0) = 1$"),
         ("respuestas", "Sea $E(x) = f(x) - g(x)$"),
         ("respuestas", "Por tanto, en $x < 0$ se cumple $h(x) < f(x) < g(x)$")])
I1g = sp.integrate(fg - hg, (x, -1, 0))
I2g = sp.integrate(gg - fg, (x, -1, 0))
V.confirmar("respuestas", "I_1", I1g)
V.confirmar("respuestas", "I_2", I2g)
V.ok(sp.simplify(I1g - (R(1, 2) - 1 / (2 * sp.E**2))) == 0
     and sp.simplify(I2g - (R(1, 6) + 1 / (2 * sp.E**2))) == 0
     and sp.simplify(I1g + I2g - R(2, 3)) == 0
     and sp.simplify(I1g - I1) != 0 and sp.simplify(I2g - I2) != 0
     and float(-I1g) < 0 and abs(float(-I1g) - (-0.4323)) < 0.005,
     "gemela (3): I_1 = 1/2 - 1/(2e²), I_2 = 1/6 + 1/(2e²), suma = 2/3, distintas del oficial; error de signo da ≈ -0.43",
     en=[("respuestas", "\\Ini[(3)]{I_1}{= \\int_{-1}^{0}"),
         ("respuestas", "\\Sig{= \\dfrac{1}{2} - \\left(\\dfrac{1}{2e^2}"),
         ("respuestas", "\\Ini{I_2}{= \\int_{-1}^{0}"),
         ("respuestas", "\\Sig{= \\left[x + x^2 + \\dfrac{2}{3}x^3"),
         ("respuestas", "\\Sig{= -\\dfrac{1}{2} - \\left(-1 + 1")])

# Variación: ln(1 + x), x, x - x²/2 en x > 0 y J = ∫_0^1 |ln(1+x) - x| dx
fv, gv, hv = sp.log(1 + x), x, x - x**2 / 2
dfv, dgv, dhv = sp.diff(fv, x), sp.diff(gv, x), sp.diff(hv, x)
V.ok(dfv == 1 / (1 + x) and dgv == 1 and dhv == 1 - x
     and sp.simplify(dfv - dhv - x**2 / (1 + x)) == 0
     and all(float(dhv.subs(x, z)) < float(dfv.subs(x, z)) < float(dgv.subs(x, z)) for z in (R(1, 4), 1, 3))
     and fv.subs(x, 0) == gv.subs(x, 0) == hv.subs(x, 0) == 0
     and all(float(hv.subs(x, z)) < float(fv.subs(x, z)) < float(gv.subs(x, z)) for z in (R(1, 4), 1, 3)),
     "variación (1): en x > 0, h' < f' < g' y h < f < g (sin inversión)",
     en=[("respuestas", "(1) Derivadas en $x > 0$"),
         ("respuestas", "Como $x > 0$: $1 + x > 1 \\implies"),
         ("respuestas", "Además $\\dfrac{1}{1 + x} - (1 - x)"),
         ("respuestas", "Así $h'(x) < f'(x) < g'(x)$ en $x > 0$")])
J_var = sp.integrate(gv - fv, (x, 0, 1))
V.confirmar("respuestas", "J", J_var)
V.ok(sp.simplify(J_var - (R(3, 2) - 2 * sp.log(2))) == 0
     and sp.simplify(sp.diff((1 + x) * sp.log(1 + x) - x, x) - sp.log(1 + x)) == 0
     and float(J_var) > 0 and abs(float(J_var) - 0.1137) < 1e-3
     and sp.simplify(J_var - I1) != 0 and sp.simplify(J_var - I2) != 0,
     "variación (2): J = 3/2 - 2 ln 2 ≈ 0.114 > 0, distinta del oficial; signo invertido da ≈ -0.114",
     en=[("respuestas", "(2) En $[0, 1]$ se tiene $x \\ge \\ln(1 + x)$"),
         ("respuestas", "\\Ini{J}{= \\int_{0}^{1}"),
         ("respuestas", "\\Sig{= \\left[\\dfrac{x^2}{2} - (1 + x)"),
         ("respuestas", "\\Sig{= \\left(\\dfrac{1}{2} - 2\\ln 2 + 1\\right)")])

# Transferencia: F(x) = ln(x)/x en (0, ∞), e^π vs π^e y e^x ≥ x^e
F_tr = sp.log(x) / x
dF_tr = sp.simplify(sp.diff(F_tr, x))
crit_tr = sp.solve(dF_tr, x)
V.ok(dF_tr == (1 - sp.log(x)) / x**2 and crit_tr == [sp.E]
     and float(dF_tr.subs(x, 2)) > 0 and float(dF_tr.subs(x, 3)) < 0
     and F_tr.subs(x, sp.E) == 1 / sp.E
     and float(sp.E**sp.pi) > float(sp.pi**sp.E)
     and all(float(sp.exp(z) - z**sp.E) > 0 for z in (R(1, 2), 1, 2, 3, 4)),
     "transferencia: F'(x) = (1 - ln x)/x², máximo único en x = e, e^π > π^e y e^x ≥ x^e en x > 0",
     en=[("respuestas", "En $(0, \\infty)$, derivamos $F(x) = \\dfrac{\\ln x}{x}$"),
         ("respuestas", "$F'(x) = 0 \\iff \\ln x = 1 \\iff x = e$"),
         ("respuestas", "En $(0, e)$ es $\\ln x < 1 \\implies"),
         ("respuestas", "Por tanto, para todo $x > 0$ se cumple $F(x) \\le F(e) = \\dfrac{1}{e}$"),
         ("respuestas", "Como $e < 3 < \\pi$, se tiene $\\pi > e$"),
         ("respuestas", "Multiplicando por $e\\pi > 0$"),
         ("respuestas", "Para todo $x > 0$: $\\dfrac{\\ln x}{x} \\le \\dfrac{1}{e} \\iff")])

# Combinada (d): CAL.COMPF con CAL.TANGEN. f = √x, g = tangente en x = 1, h = parábola de coeficiente -1/8
# con el mismo valor y la misma tangente en x = 1; orden en 0 < x < 1 (se invierte) e integrales en [0, 1]
EC = "respuestas:combinada"
fc = sp.sqrt(x)
dfc, d2fc = sp.diff(fc, x), sp.diff(fc, x, 2)
V.ok(sp.simplify(dfc - 1 / (2 * sp.sqrt(x))) == 0 and fc.subs(x, 1) == 1 and dfc.subs(x, 1) == R(1, 2),
     "combinada (1): f' = 1/(2√x), f(1) = 1, f'(1) = 1/2",
     en=(EC, "de donde $f(1) = 1$ y $f'(1)"))
gc = fc.subs(x, 1) + dfc.subs(x, 1) * (x - 1)
V.ok(sp.expand(gc - (x + 1) / 2) == 0 and gc.subs(x, 1) == 1 and sp.diff(gc, x) == R(1, 2),
     "combinada (1): la tangente a y = √x en x = 1 es g(x) = (x + 1)/2",
     en=(EC, "Tangente en $x = 1$"))
ac, bc, cc = V.simbolos("ac bc cc")
hc_gen = ac * x**2 + bc * x + cc
V.ok(sp.diff(hc_gen, x) == 2 * ac * x + bc and (2 * ac * x + bc).subs(ac, -R(1, 8)) == -x / 4 + bc,
     "combinada (1): la parábola y = ax² + bx + c tiene pendiente 2ax + b = -x/4 + b con a = -1/8",
     en=(EC, "tiene $a = -\\dfrac{1}{8}$ y pendiente"))
V.ok(sp.solve(-R(1, 4) + bc - R(1, 2), bc) == [R(3, 4)] and -R(1, 4) + R(3, 4) == R(1, 2),
     "combinada (1): la pendiente en x = 1 es -1/4 + b = f'(1) = 1/2, de donde b = 3/4",
     en=(EC, "$b = \\dfrac{3}{4}$"))
V.ok(sp.solve(-R(1, 8) + R(3, 4) + cc - 1, cc) == [R(3, 8)] and -R(1, 8) + R(3, 4) + R(3, 8) == 1,
     "combinada (1): el valor en x = 1 es -1/8 + 3/4 + c = f(1) = 1, de donde c = 3/8",
     en=(EC, "$c = \\dfrac{3}{8}$"))
hc = hc_gen.subs({ac: -R(1, 8), bc: R(3, 4), cc: R(3, 8)})
V.confirmar(EC, "g", sp.Lambda(x, gc))
V.confirmar(EC, "h", sp.Lambda(x, hc))
V.ok(sp.expand(hc - (-x**2 / 8 + 3 * x / 4 + R(3, 8))) == 0 and sp.factor(gc - hc) == (x - 1)**2 / 8
     and sp.diff(hc, x).subs(x, 1) == dfc.subs(x, 1) and hc.subs(x, 1) == fc.subs(x, 1)
     and sp.discriminant(gc - hc, x) == 0,
     "combinada (1): h(x) = -x²/8 + 3x/4 + 3/8 y g - h = (x - 1)²/8, de raíz doble en x = 1 (g es la tangente de la parábola)",
     en=(EC, "con \\M{g(x) - h(x)"))
V.ok(sp.diff(gc, x) == R(1, 2) and sp.expand(sp.diff(hc, x) - (3 - x) / 4) == 0
     and all(float(sp.diff(hc, x).subs(x, z)) > float(R(1, 2)) for z in (R(1, 100), R(1, 4), R(1, 2), R(99, 100)))
     and sp.solve_univariate_inequality(3 - x > 2, x, relational=False) == sp.Interval.open(-sp.oo, 1),
     "combinada (2): g' = 1/2, h' = (3 - x)/4 > 1/2 = g' en x < 1 (3 - x > 2)",
     en=(EC, "(2) $g'(x) = \\dfrac{1}{2}$ y $h'(x)"))
Fc = dfc - sp.diff(hc, x)
tt = sp.Symbol("tt", positive=True)
V.ok(Fc.subs(x, 1) == 0 and sp.simplify(sp.diff(Fc, x) - (-1 / (4 * x**R(3, 2)) + R(1, 4))) == 0
     and sp.simplify(d2fc + x**R(-3, 2) / 4) == 0 and sp.diff(sp.diff(hc, x), x) == -R(1, 4)
     and all(float(sp.diff(Fc, x).subs(x, z)) < 0 for z in (R(1, 1000), R(1, 10), R(1, 2), R(9, 10), R(999, 1000))),
     "combinada (2): F = f' - h' cumple F(1) = 0 y F'(t) = f'' - h'' = -1/(4 t^{3/2}) + 1/4 < 0 en 0 < t < 1",
     en=(EC, "Sea $F(x) = f'(x) - h'(x)$"))
sc = sp.Symbol("sc", positive=True)
V.ok(sp.simplify(-1 / (4 * sc**3) + R(1, 4) - (sc**3 - 1) / (4 * sc**3)) == 0
     and all(sc_val**3 < 1 for sc_val in (R(1, 100), R(1, 2), R(99, 100))),
     "combinada (2): con s = √t, -1/(4s³) + 1/4 = (s³ - 1)/(4s³) < 0 en 0 < s < 1 (t^{3/2} < 1)",
     en=(EC, "$f''(t) = -\\frac{1}{4}t^{-3/2}$"))
V.ok(sp.simplify(Fc.subs(x, sc**2) - (sc - 1)**2 * (sc + 2) / (4 * sc)) == 0
     and all(float(Fc.subs(x, z)) > 0 for z in (R(1, 1000), R(1, 10), R(1, 2), R(9, 10), R(999, 1000)))
     and Fc.subs(x, 1) == 0,
     "combinada (2): f' - h' = (√x - 1)²(√x + 2)/(4√x) > 0 en 0 < x < 1 (conclusión del paso por el teorema del valor medio)",
     en=(EC, "da $c \\in (x, 1)$ con"))
V.ok(Fc.subs(x, 1) == 0 and all(float(Fc.subs(x, z)) > 0 for z in (R(1, 100), R(1, 2), R(99, 100))),
     "combinada (2): F(1) = 0 y F(x) > 0 en x < 1, es decir, h' < f'",
     en=(EC, "Como $F(1) = 0$, queda"))
V.ok(all(float(sp.diff(gc, x)) < float(sp.diff(hc, x).subs(x, z)) < float(dfc.subs(x, z))
         for z in (R(1, 1000), R(1, 10), R(1, 2), R(9, 10), R(999, 1000))),
     "combinada (2): g' < h' < f' en 0 < x < 1",
     en=(EC, "Orden de las derivadas en $0 < x < 1$"))
Ec = fc - hc
V.ok(Ec.subs(x, 1) == 0 and sp.simplify(sp.diff(Ec, x) - Fc) == 0 and fc.subs(x, 1) == gc.subs(x, 1) == hc.subs(x, 1) == 1
     and all(float(sp.diff(Ec, x).subs(x, z)) > 0 for z in (R(1, 100), R(1, 2), R(99, 100))),
     "combinada (2): f(1) = g(1) = h(1) = 1; E = f - h cumple E(1) = 0 y E' = f' - h' > 0 en 0 < t < 1",
     en=(EC, "Sea $E(x) = f(x) - h(x)$"))
V.ok(Ec.subs(x, 1) == 0
     and sp.simplify(Ec.subs(x, sc**2) - (sc - 1)**3 * (sc + 3) / 8) == 0
     and all(float(Ec.subs(x, z)) < 0 for z in (R(1, 1000), R(1, 10), R(1, 2), R(9, 10), R(999, 1000))),
     "combinada (2): E(x) = f - h = (√x - 1)³(√x + 3)/8 < 0 en 0 < x < 1, es decir, f < h",
     en=(EC, "con $E(1) = 0$ resulta"))
V.ok(sp.expand(gc - hc - (x - 1)**2 / 8) == 0 and all(float((gc - hc).subs(x, z)) > 0 for z in (R(1, 100), R(1, 2), R(99, 100))),
     "combinada (2): g - h = (x - 1)²/8 > 0 para x ≠ 1, luego h < g",
     en=(EC, "Además $g(x) - h(x)"))
V.ok(all(float(fc.subs(x, z)) < float(hc.subs(x, z)) < float(gc.subs(x, z))
         for z in (R(1, 1000), R(1, 10), R(1, 4), R(1, 2), R(9, 10), R(999, 1000))),
     "combinada (2): f < h < g en 0 < x < 1 (el orden de las derivadas se invierte)",
     en=(EC, "Por tanto, en $0 < x < 1$ se cumple"))
V.ok(fc.subs(x, 0) == 0 and hc.subs(x, 0) == R(3, 8) and gc.subs(x, 0) == R(1, 2) and 0 < R(3, 8) < R(1, 2)
     and fc.subs(x, 1) == hc.subs(x, 1) == gc.subs(x, 1),
     "combinada (3): en x = 0, f = 0 < h = 3/8 < g = 1/2 y en x = 1 coinciden: f ≤ h ≤ g en [0, 1]",
     en=(EC, "(3) En $[0, 1]$ es"))
I1c = sp.integrate(gc - fc, (x, 0, 1))
I2c = sp.integrate(hc - fc, (x, 0, 1))
V.confirmar(EC, "I_1", I1c)
V.confirmar(EC, "I_2", I2c)
prim_I1 = x**2 / 4 + x / 2 - R(2, 3) * x**R(3, 2)
prim_I2 = -x**3 / 24 + 3 * x**2 / 8 + 3 * x / 8 - R(2, 3) * x**R(3, 2)
V.ok(sp.simplify(sp.diff(prim_I1, x) - (gc - fc)) == 0 and prim_I1.subs(x, 1) - prim_I1.subs(x, 0) == R(1, 12) == I1c
     and sp.integrate(fc, x) == R(2, 3) * x**R(3, 2),
     "combinada (3): primitiva de g - f, evaluada en [0, 1], da I_1 = 1/12",
     en=(EC, "\\Ini{I_1}{= \\int_{0}^{1}"))
V.ok(R(1, 4) + R(1, 2) - R(2, 3) == R(1, 12) == R(3, 4) - R(2, 3) == R(9 - 8, 12),
     "combinada (3): 1/4 + 1/2 - 2/3 = 1/12",
     en=(EC, "\\Sig{= \\dfrac{1}{4} + \\dfrac{1}{2}"))
V.ok(sp.expand(hc - (-x**2 / 8 + 3 * x / 4 + R(3, 8))) == 0 and I2c == R(1, 24) and (hc - fc).subs(x, R(1, 2)) > 0,
     "combinada (3): h ≥ f en [0, 1] y I_2 = ∫ (h - f) dx",
     en=(EC, "\\Ini{I_2}{= \\int_{0}^{1}"))
V.ok(sp.simplify(sp.diff(prim_I2, x) - (hc - fc)) == 0 and prim_I2.subs(x, 0) == 0,
     "combinada (3): la primitiva de h - f es -x³/24 + 3x²/8 + 3x/8 - (2/3)x^{3/2}",
     en=(EC, "\\Sig{= \\left[-\\dfrac{x^3}{24}"))
V.ok(-R(1, 24) + R(3, 8) + R(3, 8) - R(2, 3) == R(-1 + 9 + 9 - 16, 24) == R(1, 24) == prim_I2.subs(x, 1),
     "combinada (3): -1/24 + 3/8 + 3/8 - 2/3 = (-1 + 9 + 9 - 16)/24 = 1/24",
     en=(EC, "\\Sig{= -\\dfrac{1}{24}"))
V.ok(sp.simplify(I1c - I2c - sp.integrate(gc - hc, (x, 0, 1))) == 0
     and sp.integrate((x - 1)**2 / 8, (x, 0, 1)) == R(1, 24) and R(1, 12) - R(1, 24) == R(1, 24)
     and sp.simplify(sp.integrate(gc - fc, (x, 0, 1)) - sp.integrate(hc - fc, (x, 0, 1))
                     - sp.integrate(gc - hc, (x, 0, 1))) == 0,
     "combinada (3): I_1 - I_2 = ∫ (g - h) dx = ∫ (x - 1)²/8 dx; la parte con √x se cancela",
     en=(EC, "\\Ini{I_1 - I_2}{= \\int_{0}^{1}"))
V.ok(sp.diff((x - 1)**3 / 24, x) == (x - 1)**2 / 8 and ((x - 1)**3 / 24).subs(x, 1) - ((x - 1)**3 / 24).subs(x, 0) == R(1, 24)
     and R(1, 24) == R(1, 12) - R(1, 24) == I1c - I2c,
     "combinada (3): [(x - 1)³/24] de 0 a 1 es 1/24, igual a I_1 - I_2 = 1/12 - 1/24",
     en=(EC, "\\Sig{= \\left[\\dfrac{(x - 1)^3}{24}\\right]"))
V.ok(sp.integrate(fc - gc, (x, 0, 1)) == -R(1, 12) and sp.integrate(fc - hc, (x, 0, 1)) == -R(1, 24)
     and all(float(gc.subs(x, z)) > float(hc.subs(x, z)) > float(fc.subs(x, z)) for z in (R(1, 4), R(1, 2))),
     "combinada, «Si se obtuvo»: con el orden g < h < f (falso en x < 1) saldría -1/12 y -1/24; el orden verdadero es f < h < g",
     en=(EC, "I_1 = -\\frac{1}{12}"))
# Distinta de la gemela, la variación y el oficial; ni su respuesta coincide con la clave de un oficial
V.ok(I1c not in (I1, I2, I1g, I2g, J_var) and I2c not in (I1, I2, I1g, I2g, J_var),
     "combinada: sus respuestas (1/12 y 1/24) no coinciden con las del oficial, la gemela ni la variación")


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk) for tk in r_["clave"].split("|")) for i_, r_ in probs.items()}
_resp_comb = {r"\frac{1}{12}", r"\frac{1}{24}", "1/12", "1/24"}
_iguales = [i_ for i_, cl in _claves.items() if set(cl) == _resp_comb or any(c_ in _resp_comb for c_ in cl if len(cl) == 1)]
_contenidas = [i_ for i_, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp_comb]
V.ok(not _iguales and not _contenidas,
     f"combinada: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas (1/12, 1/24) ni está contenida en ellas")

V.fin()
