"""Verificación de MEXT 2019 · Sección 1 · Pregunta 4 (B2019-1-4).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de las figuras y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.

Método independiente de la Solución: «la recta corta a la circunferencia» se decide aquí con el discriminante de la
ecuación de intersección (sustituyendo y = m(x − x1) + y1 en la ecuación de la circunferencia), y la distancia del
centro a la recta se contrasta con sympy.geometry; ninguna de las dos cosas usa la cuadrática g(m) del texto.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from sympy.geometry import Line, Point  # noqa: E402

V = Item(__file__)
x, y, m, k = V.simbolos("x y m k")
r, = V.simbolos("r", positive=True)
R = sp.Rational
rc = {fila["id"]: fila for fila in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def cortes(u, w, r0, cx=0, cy=0):
    """Discriminante (÷ 4) de la intersección de y = m(x − x1) + y1, con (x1, y1) = (cx + u, cy + w), y la circunferencia
    de centro (cx, cy) y radio r0, como función de m. La recta corta si y solo si es ≥ 0."""
    x1, y1 = cx + u, cy + w
    cuad = sp.expand((x - cx)**2 + (m * (x - x1) + y1 - cy)**2 - r0**2)
    a_, b_, c_ = sp.Poly(cuad, x).all_coeffs()
    return sp.expand(sp.simplify((b_**2 - 4 * a_ * c_) / 4))


def conjunto_corte(u, w, r0, cx=0, cy=0):
    """Conjunto de m (en ℝ) para los que la recta corta a la circunferencia (por el discriminante)."""
    return sp.solveset(cortes(u, w, r0, cx, cy) >= 0, m, domain=sp.S.Reals)


def dist_ok(x1, y1, expr, centro=(0, 0), pendientes=(R(1), R(-1), R(2), R(1, 2), R(3, 4), R(4, 3))):
    """La distancia del centro a la recta por (x1, y1) y pendiente m es expr(m): contraste con sympy.geometry."""
    return all(sp.simplify(Line(Point(x1, y1), Point(x1 + 1, y1 + mv)).distance(Point(*centro)) - expr.subs(m, mv)) == 0
               for mv in pendientes)


CLAVES_COMPLETAS = {fila["clave"].replace(" ", "") for fila in rc.values()}

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
V.ok(sp.expand(m * (x - 5) + 3 - y - (m * x - y + 3 - 5 * m)) == 0,
     "y = m(x − 5) + 3 equivale a m x − y + 3 − 5m = 0 (identidad)",
     en=("solucion", r"\M{mx - y + 3 - 5m = 0}"))
V.ok(dist_ok(5, 3, sp.Abs(3 - 5 * m) / sp.sqrt(m**2 + 1)),
     "distancia del origen a la recta por (5, 3) de pendiente m: |3 − 5m|/√(m² + 1), contrastada con sympy.geometry en seis pendientes",
     en=("solucion", r"d(m) = \dfrac{\lvert 3 - 5m \rvert}{\sqrt{m^2 + 1}}"))
g = (25 - r**2) * m**2 - 30 * m + 9 - r**2
V.ok(sp.expand((3 - 5 * m)**2 - r**2 * (m**2 + 1) - g) == 0,
     "(3 − 5m)² − r²(m² + 1) = (25 − r²)m² − 30m + 9 − r², identidad",
     en=[("solucion", r"d(m) \le r \iff (3 - 5m)^2 \le r^2\,(m^2 + 1)"),
         ("solucion", r"g(m) = (25 - r^2)\,m^2 - 30m + 9 - r^2 \le 0")])
V.ok(sp.expand(cortes(5, 3, r) + g) == 0,
     "el discriminante (÷ 4) de la ecuación de intersección de la recta con x² + y² = r² es −g(m): la recta corta ⇔ g(m) ≤ 0 (independiente de la distancia)")

# Extremos: g(0) = 0 ⇒ r = 3; con r = 3, g = 16m² − 30m
V.ok(sp.expand(g.subs(m, 0) - (9 - r**2)) == 0 and sp.solve(sp.Eq(9 - r**2, 0), r) == [3],
     "g(0) = 9 − r² = 0 con r > 0 da r = 3 (única solución positiva)",
     en=("solucion", r"g(0) = 9 - r^2 = 0 \iff r = 3"))
V.confirmar("solucion", "r", sp.Integer(3), "r = 3")
g3 = sp.expand(g.subs(r, 3))
V.ok(sp.expand(g3 - (16 * m**2 - 30 * m)) == 0 and 25 - 9 == 16 and 9 - 9 == 0,
     "con r = 3, g(m) = 16m² − 30m",
     en=("solucion", r"g(m) = 16\,m^2 - 30m \le 0"))
V.ok(sp.expand(2 * m * (8 * m - 15) - g3) == 0 and sp.solveset(2 * m * (8 * m - 15) <= 0, m, domain=sp.S.Reals) == sp.Interval(0, R(15, 8)),
     "16m² − 30m = 2m(8m − 15) ≤ 0 ⇔ 0 ≤ m ≤ 15/8",
     en=("solucion", r"2m\,(8m - 15) \le 0 \iff 0 \le m \le \dfrac{15}{8}"))
V.confirmar("solucion", "m2", sp.Interval(0, R(15, 8)).end, "m₂ = 15/8 (extremo derecho)")
# independiente: con r = 3 el discriminante de la intersección da exactamente [0, 15/8]
V.ok(conjunto_corte(5, 3, 3) == sp.Interval(0, R(15, 8)),
     "con x² + y² = 9 y P(5, 3), el discriminante de la intersección es ≥ 0 exactamente para m ∈ [0, 15/8]")
# unicidad de r: para cada otro radio el conjunto de corte no es [0, algo]
otros = {rv: conjunto_corte(5, 3, rv) for rv in (R(2), R(5, 2), R(7, 2), 4, 5, 6)}
V.ok(all(not (isinstance(c, sp.Interval) and c.start == 0) for c in otros.values()),
     "ningún otro radio (2, 5/2, 7/2, 4, 5, 6) da un conjunto de corte con extremo izquierdo 0: r = 3 es el único")
d = lambda mv: sp.Abs(3 - 5 * mv) / sp.sqrt(mv**2 + 1)
V.ok(d(1) == sp.sqrt(2) and sp.sqrt(2) < 3 and d(-1) == 4 * sp.sqrt(2) and 4 * sp.sqrt(2) > 3
     and d(2) == 7 / sp.sqrt(5) and 7 / sp.sqrt(5) > 3 and 49 > 9 * 5,
     "m = 1: d = √2 < 3; m = −1: d = 4√2 > 3; m = 2: d = 7/√5 > 3 (pues 49 > 45)",
     en=("solucion", r"Comprobación: con $m = 1$"))
V.ok([cortes(5, 3, 3).subs(m, mv) >= 0 for mv in (1, -1, 2)] == [True, False, False],
     "las mismas tres pendientes con el discriminante: m = 1 corta; m = −1 y m = 2 no")
V.clave([R(15, 8), sp.Integer(3)])
V.ok(float(V.fila["puntos"]) == 10 and V.fila["casillas"] == "2" and float(V.fila["pts_por_casilla"]) == 5,
     "dos casillas de 5 puntos: 10 puntos en total (nota de la Respuesta)")

# Figura (figuras/solucion.tex)
O = sp.Matrix([0, 0])
P = sp.Matrix([5, 3])
A = sp.Matrix([0, 3])
T = sp.Matrix([R(765, 289), R(-408, 289)])
V.ok(sp.simplify(T.dot(T)) == 9 and sp.simplify((T - O).dot(T - P)) == 0 and sp.simplify(R(15, 8) * (T[0] - 5) + 3 - T[1]) == 0
     and A.dot(A) == 9 and (A - O).dot(A - P) == 0 and (P - A).norm() == 5 and sp.simplify((P - T).norm()) == 5,
     "figura: T = (765/289, −408/289) está en la circunferencia, OT ⊥ TP y T está en la recta de pendiente 15/8 por P; A = (0, 3), OA ⊥ AP; PA = PT = 5")
V.ok(abs(float(T[0]) - 2.6471) < 5e-5 and abs(float(T[1]) + 1.4118) < 5e-5,
     "figura: T = (2.6471, −1.4118), coordenadas del .tex")
V.ok(-3.5 < -3 and 3 < 5.7 and 5 < 5.7 and -3.5 < float(T[1]) and 3 < 3.9,
     "figura: la circunferencia, P(5, 3) y T caben en la ventana x ∈ [−3.5, 5.7], y ∈ [−3.5, 3.9]")
for Tc, marca in ((A, [(0, 2.7), (0.3, 2.7), (0.3, 3)]),
                  (T, [(2.3824, -1.2706), (2.5235, -1.0059), (2.7882, -1.1471)])):
    vertice = sp.Matrix(marca[1])
    v1, v2 = sp.Matrix(marca[0]) - vertice, sp.Matrix(marca[2]) - vertice
    w1, w3 = sp.Matrix(marca[0]) - Tc, sp.Matrix(marca[2]) - Tc
    V.ok(abs(float(v1.dot(v2))) < 2e-3 and abs(float(w1.norm()) - 0.3) < 2e-3 and abs(float(w3.norm()) - 0.3) < 2e-3
         and abs(float(w1.dot(w3))) < 2e-3,
         f"figura: marca de ángulo recto en ({float(Tc[0]):.2f}, {float(Tc[1]):.2f}), lados de 0.3 y perpendiculares")

# =============================================================================================
# 2. Discusión
# =============================================================================================
u, w = sp.symbols("u w", real=True)
gen = sp.expand((u**2 - r**2) * m**2 - 2 * u * w * m + w**2 - r**2)
V.ok(sp.expand(g - gen.subs({u: 5, w: 3})) == 0 and sp.expand(cortes(u, w, r).subs({u: 5, w: 3}) + g) == 0,
     "con u = 5 y w = 3, la cuadrática general (u² − r²)m² − 2uw·m + w² − r² es la g(m) de la Solución",
     en=("solucion", r"(u^2 - r^2)\,m^2 - 2uw\,m + w^2 - r^2 \le 0"))
V.ok(sp.expand(cortes(u, w, r) + gen) == 0,
     "el discriminante de la intersección para un punto (u, w) cualquiera es −(u² − r²)m² + 2uw·m − w² + r²: la forma general se obtiene sin la distancia")
a2, a1, a0 = sp.Poly(g3, m).all_coeffs()[0], sp.Poly(g3, m).all_coeffs()[1], sp.Poly(g3, m).all_coeffs()[2]
V.ok(R(2 * 5 * 3, 5**2 - 3**2) == R(30, 16) == R(15, 8) and -a1 / a2 == R(15, 8),
     "suma de raíces 2uw/(u² − r²) = 30/16 = 15/8, igual que −b/a de 16m² − 30m",
     en=("solucion", r"m_1 + m_2 = \dfrac{2uw}{u^2 - r^2} = \dfrac{30}{16} = \dfrac{15}{8}"))
V.ok(R(3**2 - 3**2, 5**2 - 3**2) == 0 and a0 / a2 == 0,
     "producto de raíces (w² − r²)/(u² − r²) = 0/16 = 0, igual que c/a de 16m² − 30m",
     en=("solucion", r"m_1 m_2 = \dfrac{w^2 - r^2}{u^2 - r^2} = \dfrac{0}{16} = 0"))
V.ok(sorted(sp.solve(g3, m)) == [0, R(15, 8)],
     "las raíces de g con r = 3 son 0 y 15/8: una es 0 y la otra es la suma 15/8",
     en=("solucion", r"Una raíz es $0$; la otra es"))
V.confirmar("solucion", "s", R(15, 8), "s = 15/8")
V.confirmar("solucion", "prod", sp.Integer(0), "prod = 0")
# Hipótesis |u| > r: con r ≥ 5 el conjunto de pendientes con corte no es un intervalo acotado
c5, c6, c4 = conjunto_corte(5, 3, 5), conjunto_corte(5, 3, 6), conjunto_corte(5, 3, 4)
V.ok(c5 == sp.Interval(R(-8, 15), sp.oo) and c6 == sp.S.Reals and isinstance(c4, sp.Interval) and c4.sup < sp.oo and c4.inf > -sp.oo
     and sp.Poly(g.subs(r, 5), m).degree() == 1 and 25 - 6**2 < 0 and 25 - 4**2 > 0,
     "r = 5: pendientes con corte m ≥ −8/15 (no acotado, g lineal); r = 6: todas (coeficiente 25 − 36 < 0); r = 4: intervalo acotado",
     )
V.ok(conjunto_corte(5, 3, 3) == sp.Interval(0, R(15, 8)) and cortes(5, 3, 3).subs(m, 0) == 0 and (3 < 5),
     "con r = 3 < 5, la vertical x = 5 no corta a la circunferencia y las pendientes con corte son [0, 15/8]",
     )
V.ok(sp.factor(sp.discriminant(g, m)) == -4 * r**2 * (r**2 - 34)
     and conjunto_corte(5, 3, sp.sqrt(34)) == sp.S.Reals
     and conjunto_corte(5, 3, 6) == sp.S.Reals,
     "para r ≥ √34 no hay dos raíces distintas y la cuadrática con coeficiente principal negativo nunca es positiva")
# Remisiones (enunciados de datos/problemas.csv)
V.ok("tangent line" in rc["B2008-1-4"]["enunciado"] and "length" in rc["B2008-1-4"]["enunciado"] and "passes through" in rc["B2008-1-4"]["enunciado"],
     "cita B2008-1-4: se pide la longitud de la tangente por un punto exterior a una circunferencia")
V.ok("(-1, 0)" in rc["B2017-1-4"]["enunciado"] and "unit circle" in rc["B2017-1-4"]["enunciado"] and "away from" in rc["B2017-1-4"]["enunciado"]
     and (-1)**2 + 0**2 == 1,
     "cita B2017-1-4: recta por (−1, 0), que está sobre la circunferencia unidad, y segundo punto de corte (a, b) en función de t")

# Método directo: tan θ = 3/5 y tan 2θ = 15/8
th = sp.atan(R(3, 5))
V.ok(sp.simplify(sp.expand_trig(sp.tan(2 * th))) == R(15, 8) and (2 * R(3, 5)) / (1 - R(3, 5)**2) == R(15, 8) and 1 - R(9, 25) == R(16, 25) and R(6, 5) / R(16, 25) == R(15, 8),
     "tan 2θ = 2·(3/5)/(1 − 9/25) = (6/5)/(16/25) = 15/8 con tan θ = 3/5",
     en=[("solucion", r"\Ini{m}{= \tan 2\theta"), ("solucion", r"\Sig{= \dfrac{6/5}{16/25} = \dfrac{15}{8}}")])
V.ok(float(2 * th) < float(sp.pi) / 2 and abs(float(sp.tan(2 * th)) - float(R(15, 8))) < 1e-12,
     "2θ ≈ 61.9° < 90°: la otra tangente, de pendiente tan 2θ = 15/8, no es vertical")
V.ok(sp.simplify(sp.tan(th) - R(3 - 0, 5 - 0)) == 0,
     "pendiente de OP: (3 − 0)/(5 − 0) = 3/5 = tan θ",
     en=("solucion", r"\M{\tan\theta = \dfrac{3}{5}}"))
V.ok(Line(Point(0, 3), Point(1, 3)).distance(Point(0, 0)) == 3 and Line(Point(5, 3), Point(6, 3)).distance(Point(0, 0)) == 3,
     "la recta y = 3 (m = 0) está a distancia 3 del origen: es tangente con r = 3",
     en=("solucion", r"La recta $y = 3$ es el extremo $m = 0$"))
dirOP = sp.Matrix([5, 3])
refl = 2 * (sp.Matrix([1, 0]).dot(dirOP) / dirOP.dot(dirOP)) * dirOP - sp.Matrix([1, 0])
V.ok(sp.simplify(refl[1] / refl[0]) == R(15, 8) and Line(Point(5, 3), Point(5 + refl[0], 3 + refl[1])).distance(Point(0, 0)) == 3,
     "el reflejo de la dirección (1, 0) respecto de OP tiene pendiente 15/8 y la recta por P con esa pendiente es tangente (distancia 3)",
     en=("solucion", r"La otra tangente es la simétrica de $y = 3$ respecto de $\mathrm{OP}$"))
V.exento("solucion", r"forma con el eje $x$ el ángulo $\theta$", "definición del ángulo θ; su tangente se confirma en el renglón siguiente")

# Trampa: con +5m, el intervalo sale reflejado
V.ok(sp.expand((3 + 5 * m)**2 - 9 * (m**2 + 1) - (16 * m**2 + 30 * m)) == 0
     and sp.solveset((3 + 5 * m)**2 - 9 * (m**2 + 1) <= 0, m, domain=sp.S.Reals) == sp.Interval(-R(15, 8), 0),
     "Trampa: (3 + 5m)² ≤ 9(m² + 1) ⇔ 16m² + 30m ≤ 0 ⇔ −15/8 ≤ m ≤ 0",
     )
V.ok(sp.simplify((m * 0 - 0 + 3 - 5 * m) - (3 - 5 * m)) == 0 and (m * x - y + 3 + 5 * m).subs({x: -5, y: 3}) == 0
     and dist_ok(-5, 3, sp.Abs(3 + 5 * m) / sp.sqrt(m**2 + 1)),
     "Trampa: m·0 − 0 + 3 − 5m = 3 − 5m es el valor en el centro; con +5m, |3 + 5m|/√(m² + 1) es la distancia a y = m(x + 5) + 3, que pasa por (−5, 3)",
     )
V.ok(conjunto_corte(-5, 3, 3) == sp.Interval(-R(15, 8), 0),
     "Trampa: desde (−5, 3), simétrico de P respecto del eje y, las pendientes con corte son −15/8 ≤ m ≤ 0 (las opuestas)")
V.ok(R(3, 5) in sp.Interval(0, R(15, 8)) and R(3, 5) not in sp.Interval(-R(15, 8), 0) and R(3 - 0, 5 - 0) == R(3, 5)
     and dist_ok(5, 3, sp.Abs(3 - 5 * m) / sp.sqrt(m**2 + 1), pendientes=(R(3, 5),)) is True and d(R(3, 5)) == 0,
     "Trampa, comprobación: la recta de pendiente 3/5 pasa por el origen (d = 0), 3/5 ∈ [0, 15/8] y 3/5 ∉ [−15/8, 0]",
     )

# =============================================================================================
# 3. Prácticas y respuestas
# =============================================================================================
# --- Gemela: y = m(x − 7) + 1, x² + y² = r², 0 ≤ m ≤ 7/24, r = 1
V.ok(sp.expand(m * (x - 7) + 1 - y - (m * x - y + 1 - 7 * m)) == 0,
     "gemela: y = m(x − 7) + 1 equivale a m x − y + 1 − 7m = 0", en=("respuestas", r"\M{mx - y + 1 - 7m = 0}"))
V.ok(dist_ok(7, 1, sp.Abs(1 - 7 * m) / sp.sqrt(m**2 + 1)),
     "gemela: distancia del origen a la recta por (7, 1): |1 − 7m|/√(m² + 1), contrastada con sympy.geometry",
     en=("respuestas", r"d(m) = \dfrac{\lvert 1 - 7m \rvert}{\sqrt{m^2 + 1}}"))
gg = (49 - r**2) * m**2 - 14 * m + 1 - r**2
V.ok(sp.expand((1 - 7 * m)**2 - r**2 * (m**2 + 1) - gg) == 0 and sp.expand(cortes(7, 1, r) + gg) == 0,
     "gemela: (1 − 7m)² − r²(m² + 1) = (49 − r²)m² − 14m + 1 − r² = −(discriminante ÷ 4 de la intersección)",
     en=[("respuestas", r"d(m) \le r \iff (1 - 7m)^2 \le r^2\,(m^2 + 1)"),
         ("respuestas", r"g(m) = (49 - r^2)\,m^2 - 14m + 1 - r^2 \le 0")])
V.ok(sp.expand(gg.subs(m, 0) - (1 - r**2)) == 0 and sp.solve(sp.Eq(1 - r**2, 0), r) == [1],
     "gemela: g(0) = 1 − r² = 0 con r > 0 da r = 1",
     en=("respuestas", r"g(0) = 1 - r^2 = 0 \iff r = 1"))
V.confirmar("respuestas", "r", sp.Integer(1), "gemela: r = 1")
gg1 = sp.expand(gg.subs(r, 1))
V.ok(sp.expand(gg1 - (48 * m**2 - 14 * m)) == 0 and sp.expand(2 * m * (24 * m - 7) - gg1) == 0 and 49 - 1 == 48 and 1 - 1 == 0,
     "gemela: con r = 1, g = 48m² − 14m = 2m(24m − 7)",
     en=("respuestas", r"g(m) = 48\,m^2 - 14m = 2m\,(24m - 7) \le 0"))
V.ok(sp.solveset(2 * m * (24 * m - 7) <= 0, m, domain=sp.S.Reals) == sp.Interval(0, R(7, 24)) and conjunto_corte(7, 1, 1) == sp.Interval(0, R(7, 24)),
     "gemela: 2m(24m − 7) ≤ 0 ⇔ 0 ≤ m ≤ 7/24, y el discriminante de la intersección da el mismo conjunto",
     en=("respuestas", r"2m\,(24m - 7) \le 0 \iff 0 \le m \le \dfrac{7}{24}"))
V.confirmar("respuestas", "m2", R(7, 24), "gemela: m₂ = 7/24")
V.ok(R(2 * 7 * 1, 7**2 - 1**2) == R(14, 48) == R(7, 24),
     "gemela: suma de raíces 2uw/(u² − r²) = 14/48 = 7/24",
     en=("respuestas", r"Comprobación con la suma de raíces"))
V.ok(R(1, 7) < R(1, 4) < R(7, 24) and sp.Abs(1 - 7 * R(1, 4)) / sp.sqrt(R(1, 4)**2 + 1) == 3 / sp.sqrt(17) and 3 / sp.sqrt(17) < 1 and 9 < 17
     and R(1, 7) == R(1 - 0, 7 - 0) and dist_ok(7, 1, sp.Abs(1 - 7 * m) / sp.sqrt(m**2 + 1), pendientes=(R(1, 7),)) and cortes(7, 1, 1).subs(m, R(1, 7)) > 0,
     "gemela, SiSeObtuvo: 1/7 es la pendiente de OP (corta, con discriminante > 0); con m = 1/4 > 1/7 la distancia es 3/√17 < 1: el extremo derecho no es 1/7",
     )
V.ok(r"\dfrac{7}{24}|1" not in CLAVES_COMPLETAS and r"\dfrac{7}{24}" not in CLAVES_COMPLETAS,
     "gemela: la respuesta (7/24, 1) no coincide con la clave de ningún oficial")
V.ok(7 > 1 and Line(Point(7, 1), Point(8, 1)).distance(Point(0, 0)) == 1 and R(7 * 1, 1) == 7,
     "gemela: |u| = 7 > r = 1 y la recta y = 1 (m = 0) es tangente, como y = 3 en el oficial: la gemela conserva la tangente horizontal (w = r)")

# --- Variación: y = m(x − 8) + 1, −4/3 ≤ m ≤ 12/5, r = ?
V.ok(dist_ok(8, 1, sp.Abs(1 - 8 * m) / sp.sqrt(m**2 + 1)),
     "variación: distancia del origen a la recta por (8, 1): |1 − 8m|/√(m² + 1), contrastada con sympy.geometry",
     en=("respuestas", r"d(m) = \dfrac{\lvert 1 - 8m \rvert}{\sqrt{m^2 + 1}} \le r \iff (1 - 8m)^2 \le r^2\,(m^2 + 1)"))
gv = (64 - r**2) * m**2 - 16 * m + 1 - r**2
V.ok(sp.expand((1 - 8 * m)**2 - r**2 * (m**2 + 1) - gv) == 0 and sp.expand(cortes(8, 1, r) + gv) == 0,
     "variación: (1 − 8m)² − r²(m² + 1) = (64 − r²)m² − 16m + 1 − r²",
     en=("respuestas", r"g(m) = (64 - r^2)\,m^2 - 16m + 1 - r^2 \le 0"))
V.ok(sp.Poly(gv.subs(r, 7), m).all_coeffs()[0] > 0 and sorted(sp.solve(gv.subs(r, 7), m)) == [-R(4, 3), R(12, 5)]
     and sp.solveset(gv.subs(r, 7) <= 0, m, domain=sp.S.Reals) == sp.Interval(-R(4, 3), R(12, 5)),
     "variación: con coeficiente director positivo, g ≤ 0 es el intervalo entre las raíces, y sus extremos son las raíces de g (aquí con r = 7: −4/3 y 12/5)",
     en=("respuestas", r"Las soluciones forman el intervalo"))
V.ok(-R(4, 3) + R(12, 5) == R(16, 15) and R(-20 + 36, 15) == R(16, 15),
     "variación: −4/3 + 12/5 = (−20 + 36)/15 = 16/15",
     en=("respuestas", r"-\dfrac{4}{3} + \dfrac{12}{5} = \dfrac{-20 + 36}{15} = \dfrac{16}{15}"))
rr2 = sp.Symbol("rr2", positive=True)
V.ok(sp.solve(sp.Eq(16 / (64 - rr2), R(16, 15)), rr2) == [49] and 64 - 49 == 15,
     "variación: 16/(64 − r²) = 16/15 ⇔ 64 − r² = 15 ⇔ r² = 49",
     en=("respuestas", r"\dfrac{16}{64 - r^2} = \dfrac{16}{15} \iff 64 - r^2 = 15 \iff r^2 = 49"))
V.confirmar("respuestas", "r2", sp.Integer(49), "variación: r² = 49")
V.ok(conjunto_corte(8, 1, 7) == sp.Interval(-R(4, 3), R(12, 5)) and 64 - 49 == 15 > 0 and sp.sqrt(49) == 7,
     "variación: con r = 7, el discriminante de la intersección da exactamente [−4/3, 12/5]",
     en=("respuestas", r"Como $r > 0$, $r = 7$"))
V.ok(sorted(sp.solve(sp.Eq(cortes(8, 1, sp.Symbol("rho", positive=True)).subs(m, R(12, 5)), 0), sp.Symbol("rho", positive=True))) == [7]
     and sorted(sp.solve(sp.Eq(cortes(8, 1, sp.Symbol("rho", positive=True)).subs(m, -R(4, 3)), 0), sp.Symbol("rho", positive=True))) == [7],
     "variación: r = 7 es el único radio positivo para el que 12/5 y también −4/3 son extremos (discriminante nulo): respuesta única")
V.ok(R(1 - 49, 64 - 49) == -R(16, 5) == R(-48, 15) and (-R(4, 3)) * R(12, 5) == -R(16, 5),
     "variación: producto de raíces (1 − 49)/(64 − 49) = −48/15 = −16/5 = (−4/3)(12/5)",
     en=("respuestas", r"Comprobación con el producto"))
V.ok(sp.sqrt(49) == 7 and 49 != 7,
     "variación, SiSeObtuvo: 49 es r², y el radio es √49 = 7",
     )
V.ok("7" not in CLAVES_COMPLETAS, "variación: la respuesta r = 7 no coincide con la clave de ningún oficial")

# --- Transferencia: máximo y mínimo de y/x en (x − 9)² + (y − 7)² = 9
cT = (x - 9)**2 + (y - 7)**2 - 9
V.ok(all(sp.im(s) != 0 for s in sp.solve(cT.subs(x, 0), y)) and sp.solveset((x - 9)**2 <= 9, x, domain=sp.S.Reals) == sp.Interval(6, 12),
     "transferencia: x = 0 no corta a la circunferencia y sus puntos tienen 6 ≤ x ≤ 12: x ≠ 0 y y/x está definido",
     en=("respuestas", r"en la circunferencia, $6 \le x \le 12$"))
V.ok(sp.Eq(9**2 + 7**2, 130) == True and 130 > 9, "transferencia: el origen es exterior (130 > 9)",
     en=("respuestas", r"el origen es exterior: $9^2 + 7^2 = 130 > 9$"))
V.ok(dist_ok(0, 0, sp.Abs(9 * m - 7) / sp.sqrt(m**2 + 1), centro=(9, 7)),
     "transferencia: distancia de (9, 7) a la recta por el origen de pendiente k: |9k − 7|/√(k² + 1), contrastada con sympy.geometry",
     en=("respuestas", r"d(k) = \dfrac{\lvert 9k - 7 \rvert}{\sqrt{k^2 + 1}} \le 3"))
V.ok(sp.expand((9 * k - 7)**2 - 9 * (k**2 + 1) - (72 * k**2 - 126 * k + 40)) == 0,
     "transferencia: (9k − 7)² − 9(k² + 1) = 72k² − 126k + 40",
     en=[("respuestas", r"(9k - 7)^2 \le 9\,(k^2 + 1)"),
         ("respuestas", r"81k^2 - 126k + 49 \le 9k^2 + 9"),
         ("respuestas", r"72k^2 - 126k + 40 \le 0")])
V.ok(sp.expand(2 * (36 * k**2 - 63 * k + 20) - (72 * k**2 - 126 * k + 40)) == 0 and sp.expand((3 * k - 4) * (12 * k - 5) - (36 * k**2 - 63 * k + 20)) == 0,
     "transferencia: 72k² − 126k + 40 = 2(36k² − 63k + 20) y 36k² − 63k + 20 = (3k − 4)(12k − 5)",
     en=("respuestas", r"36k^2 - 63k + 20 \le 0 \iff (3k - 4)(12k - 5) \le 0"))
V.ok(sp.solveset((3 * k - 4) * (12 * k - 5) <= 0, k, domain=sp.S.Reals) == sp.Interval(R(5, 12), R(4, 3)),
     "transferencia: (3k − 4)(12k − 5) ≤ 0 ⇔ 5/12 ≤ k ≤ 4/3",
     en=("respuestas", r"(3k - 4)(12k - 5) \le 0 \iff \dfrac{5}{12} \le k \le \dfrac{4}{3}"))
# independiente: valores extremos de y/x sobre la circunferencia, con parametrización trigonométrica
tt = sp.Symbol("tt", real=True)
razon = (7 + 3 * sp.sin(tt)) / (9 + 3 * sp.cos(tt))
crit = sp.solve(sp.diff(razon, tt), tt)
vals = sorted({sp.nsimplify(sp.simplify(razon.subs(tt, c))) for c in crit})
V.ok(vals == [R(5, 12), R(4, 3)],
     "transferencia: los puntos críticos de (7 + 3 sin t)/(9 + 3 cos t) dan los valores 5/12 (mínimo) y 4/3 (máximo), con cálculo independiente")
V.confirmar("respuestas", "kmax", R(4, 3), "transferencia: máximo 4/3")
V.confirmar("respuestas", "kmin", R(5, 12), "transferencia: mínimo 5/12")
tangentes = [sp.simplify(sp.Poly(sp.expand(cT.subs(y, kv * x)), x).discriminant()) for kv in (R(5, 12), R(4, 3))]
V.ok(tangentes == [0, 0] and all(sp.Poly(sp.expand(cT.subs(y, kv * x)), x).degree() == 2 for kv in (R(5, 12), R(4, 3))),
     "transferencia: con k = 5/12 y k = 4/3 la recta y = kx corta a la circunferencia en un solo punto (discriminante 0): ambos valores se alcanzan",
     en=("respuestas", r"se alcanzan: las rectas correspondientes son tangentes"))
V.ok(R(5, 12) < R(7, 9) < R(4, 3) and R(7, 9) == R(7, 9) and cT.subs({x: 9, y: 7}) == -9,
     "transferencia, SiSeObtuvo: 7/9 es y/x en el centro (9, 7), que queda dentro de la circunferencia, entre 5/12 y 4/3",
     )
V.ok(r"\dfrac{4}{3}|\dfrac{5}{12}" not in CLAVES_COMPLETAS and r"\dfrac{5}{12}" not in CLAVES_COMPLETAS,
     "transferencia: la respuesta (4/3, 5/12) no coincide con la clave de ningún oficial")

# =============================================================================================
# N. Prácticas adicionales: comparación de sus respuestas con la clave de los 125 oficiales
# =============================================================================================
import latexsym as _L  # noqa: E402


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OF = {f_["id"]: [_num_clave(c_) for c_ in f_["clave"].split(" | ")]
             for f_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores y en el mismo orden) es `respuesta`."""
    out = []
    for ident, clave in CLAVES_OF.items():
        if len(clave) != len(respuesta) or any(c_ is None for c_ in clave):
            continue
        dif = [sp.simplify(c_ - sp.sympify(r_)) for c_, r_ in zip(clave, respuesta)]
        if all(not d_.free_symbols and abs(sp.N(d_, 40)) < sp.Float("1e-30") for d_ in dif):
            out.append(ident)
    return out


V.ok(len(CLAVES_OF) == 125, "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")


aa, bb = sp.symbols("aa bb", positive=True)


def ec_pend(a_, b_, r_):
    """Ecuación en m de las tangentes por (a_, b_) a x² + y² = r_², por la distancia del origen a y = m(x − a_) + b_:
    (b_ − m·a_)² = r_²(m² + 1). Es independiente de la fórmula (u² − r²)m² − 2uw·m + w² − r² del texto."""
    return sp.expand((b_ - m * a_)**2 - r_**2 * (m**2 + 1))


def dist_pend(a_, b_, m0):
    """Distancia del origen a la recta y = m0(x − a_) + b_."""
    return sp.simplify(sp.Abs(b_ - m0 * a_) / sp.sqrt(m0**2 + 1))


# ---- d (combinada): tangentes perpendiculares desde P(−21, 3) a x² + y² = r² (GEO.TANG + CUA.VIETA)
Ec = ec_pend(-21, 3, r)
V.ok(sp.expand(Ec - ((441 - r**2) * m**2 + 126 * m + 9 - r**2)) == 0
     and sp.expand(cortes(-21, 3, r) + Ec) == 0,
     "combinada: (21m + 3)² = r²(m² + 1) ⇔ (441 − r²)m² + 126m + 9 − r² = 0, y coincide (con signo opuesto) con el discriminante de la intersección recta-circunferencia",
     en=[("respuestas:combinada", r"La recta $y = m(x + 21) + 3$ es tangente"),
         ("respuestas:combinada", r"\M{(441 - r^2)\,m^2 + 126m + 9 - r^2 = 0}")])
raices = sp.solve(Ec, m)
V.ok(len(raices) == 2 and sp.simplify(raices[0] * raices[1] - (9 - r**2) / (441 - r**2)) == 0
     and sp.simplify(raices[0] + raices[1] + 126 / (441 - r**2)) == 0,
     "combinada: Vieta con las raíces explícitas: m₁m₂ = (9 − r²)/(441 − r²) y m₁ + m₂ = −126/(441 − r²)",
     en=("respuestas:combinada", r"Por Vieta:"))
sol_r = sp.solve(sp.Eq((9 - r**2) / (441 - r**2), -1), r)
V.ok(sol_r == [15] and sp.expand((9 - r**2) + (441 - r**2)) == 450 - 2 * r**2,
     "combinada: m₁m₂ = −1 ⇔ 9 − r² = r² − 441 ⇔ r² = 225, y con r > 0 solo r = 15",
     en=[("respuestas:combinada", r"Tangentes perpendiculares:"), ("respuestas:combinada", r"\M{r^2 = 225}")])
V.ok(sp.Abs(-21) == 21 and sp.Abs(3) == 3 and 21 != 3,
     "combinada: x = −21 es tangente solo con r = 21 e y = 3 solo con r = 3: una tangente vertical y otra horizontal no ocurren a la vez",
     en=("respuestas:combinada", r"Una tangente vertical sería"))
E15 = ec_pend(-21, 3, 15)
V.ok(sp.expand(E15) == sp.expand(216 * m**2 + 126 * m - 216) and 441 - 225 == 216 and 9 - 225 == -216
     and sp.expand(E15 - 18 * (12 * m**2 + 7 * m - 12)) == 0,
     "combinada: con r = 15, 216m² + 126m − 216 = 18(12m² + 7m − 12)",
     en=("respuestas:combinada", r"Con $r = 15$:"))
V.ok(49 + 576 == 625 == 25**2 and sorted(sp.solve(12 * m**2 + 7 * m - 12, m)) == [R(-4, 3), R(3, 4)]
     and R(-7 + 25, 24) == R(3, 4) and R(-7 - 25, 24) == R(-4, 3),
     "combinada: m = (−7 ± √625)/24 = (−7 ± 25)/24, de raíces 3/4 y −4/3",
     en=("respuestas:combinada", r"m = \dfrac{-7 \pm \sqrt{49 + 576}}{24} = \dfrac{-7 \pm 25}{24}"))
m1c, m2c = R(3, 4), R(-4, 3)
V.ok(m1c * m2c == -1 and dist_pend(-21, 3, m1c) == 15 and dist_pend(-21, 3, m2c) == 15
     and R(18, 24) == m1c and R(-32, 24) == m2c and sorted(sp.solve(E15, m)) == [m2c, m1c],
     "combinada: las rectas y = m(x + 21) + 3 con m = 3/4 y m = −4/3 distan 15 del origen (son tangentes) y m₁m₂ = −1",
     en=("respuestas:combinada", r"m_1 = \dfrac{3}{4}, \qquad m_2 = -\dfrac{4}{3}"))
# (2) en general
Pg = (bb**2 - r**2) / (aa**2 - r**2)
V.ok(sp.simplify(Pg + 1 - (aa**2 + bb**2 - 2 * r**2) / (aa**2 - r**2)) == 0
     and sp.expand(ec_pend(aa, bb, r) - ((aa**2 - r**2) * m**2 - 2 * aa * bb * m + bb**2 - r**2)) == 0,
     "combinada (2): m₁m₂ = (b² − r²)/(a² − r²) y m₁m₂ + 1 = (a² + b² − 2r²)/(a² − r²): m₁m₂ = −1 ⇔ a² + b² = 2r² (con a² ≠ r²)",
     en=[("respuestas:combinada", r"(2) Desde $\mathrm{P}(a, b)$, con $a^2 \neq r^2$, las pendientes cumplen"),
         ("respuestas:combinada", r"m_1 m_2 = \dfrac{b^2 - r^2}{a^2 - r^2} = -1 \iff a^2 + b^2 = 2r^2")])
V.ok(sp.expand(aa**2 * bb**2 - (aa**2 - r**2) * (bb**2 - r**2) - r**2 * (aa**2 + bb**2 - r**2)) == 0
     and sp.simplify((r**2 * (aa**2 + bb**2 - r**2)).subs(bb, sp.sqrt(2 * r**2 - aa**2)) - r**4) == 0,
     "combinada (2): el discriminante reducido a²b² − (a² − r²)(b² − r²) = r²(a² + b² − r²), que vale r⁴ > 0 si a² + b² = 2r²",
     en=("respuestas:combinada", r"Si $a^2 + b^2 = 2r^2$, el discriminante reducido"))
V.ok(all(sp.Abs(av) == r_ and sp.Abs(bv) == r_ and av**2 + bv**2 == 2 * r_**2
         for av, bv, r_ in ((15, 15, 15), (-15, 15, 15), (15, -15, 15))),
     "combinada (2): con a² = r² (vertical x = a), la otra tangente perpendicular es y = b con b² = r²: a² + b² = 2r² (por ejemplo, (15, 15) con r = 15)",
     en=("respuestas:combinada", r"Si $a^2 = r^2$, una tangente es"))
puntos_locus = [(-21, 3), (21, 3), (3, 21), (-3, -21), (15, 15)]
def producto_pend(a_, b_, r_):
    sol_ = sp.solve(ec_pend(a_, b_, r_), m)
    return sol_, (sol_[0] * sol_[1] if len(sol_) == 2 else None)
ok_loc = True
for av, bv in puntos_locus:
    if abs(av) == 15:                      # tangente vertical x = a y horizontal y = b: perpendiculares
        ok_loc &= sp.Abs(av) == 15 and sp.Abs(bv) == 15
    else:
        sol_, prod_ = producto_pend(av, bv, 15)
        ok_loc &= (prod_ == -1 and len(sol_) == 2)
sol_fuera, prod_fuera = producto_pend(-21, 4, 15)
V.ok(ok_loc and prod_fuera != -1 and 441 + 9 == 450 == 2 * 15**2 and 21**2 + 3**2 == 450,
     "combinada (2): los puntos de x² + y² = 450 comprobados (±21, ±3), (±3, ±21), (15, 15) dan tangentes perpendiculares; (−21, 4), que no está en ella, no",
     en=("respuestas:combinada", r"El lugar es la circunferencia"))
punto_combinada = sp.Matrix([-21, 3])
contactos_combinada = [
    sp.Matrix([abscisa, ordenada]) for abscisa, ordenada in sp.solve([u**2 + w**2 - 15**2, -21*u + 3*w - 15**2], (u, w))
]
contacto_a, contacto_b = contactos_combinada
V.ok(contacto_a.norm() == contacto_b.norm() == 15
     and contacto_a.dot(punto_combinada - contacto_a) == contacto_b.dot(punto_combinada - contacto_b) == 0
     and (punto_combinada - contacto_a).dot(punto_combinada - contacto_b) == 0
     and punto_combinada.norm() == 15 * sp.sqrt(2),
     "combinada: los contactos y P forman con O un cuadrado de lado 15 y diagonal 15√2",
     en=("respuestas:combinada", r"\mathrm{OAPB}$ es un cuadrado"))
V.ok(sp.sqrt(450) == 15 * sp.sqrt(2) and sp.sqrt(450) != 15,
     "combinada, «Si se obtuvo r = 15√2»: es OP = √450, no el radio r = 15")
V.ok(claves_que_coinciden([15, R(3, 4), R(-4, 3)]) == [] and claves_que_coinciden([15]) == [],
     "combinada: la respuesta (15, 3/4, −4/3) no coincide con la clave de ningún oficial (ni 15 solo)")

# ---- f (números con intención): ordenada de P igual a r (tangente horizontal) con a > r
E1 = ec_pend(10, 4, 4)
V.ok(10 > 4 and sp.expand(E1 - (84 * m**2 - 80 * m)) == 0 and sp.expand(ec_pend(10, 4, 4).subs(m, 0)) == 0,
     "intención (1): con a = 10, b = r = 4: 84m² − 80m + 0 = 0 (el término independiente b² − r² se anula)",
     en=("respuestas:intencion", r"(1) Con $a = 10$, $b = 4$, $r = 4$"))
V.ok(dist_pend(10, 4, 0) == 4 and sp.Abs(4) == 4 and 10 > 4,
     "intención: la propiedad (ordenada de P igual a r, con a > r) se cumple en (1): la recta horizontal y = 4 dista 4 del origen, es tangente",
     en=("respuestas:intencion", r"La propiedad que se aprovecha es la del problema"))
sol1 = sorted(sp.solve(E1, m))
V.ok(sol1 == [0, R(20, 21)] and R(80, 84) == R(20, 21),
     "intención (1): las raíces de 84m² − 80m = 0 son 0 y 20/21, y su suma es 80/84 = 20/21",
     en=("respuestas:intencion", r"m_1 = 0\ \text{y}\ m_1 + m_2"))
V.ok(dist_pend(10, 4, R(20, 21)) == 4 and sp.Abs(4 - R(200, 21)) == R(116, 21)
     and sp.sqrt(1 + R(400, 441)) == R(29, 21) and 441 + 400 == 841 == 29**2,
     "intención (1), comprobación: la recta y = (20/21)(x − 10) + 4 dista (116/21)/(29/21) = 4 del origen",
     en=("respuestas:intencion", r"Comprobación: la recta $y = \dfrac{20}{21}(x - 10) + 4$"))
E2 = ec_pend(10, 3, 4)
V.ok(sp.expand(E2 - (84 * m**2 - 60 * m - 7)) == 0 and 10**2 - 4**2 == 84 and 2 * 10 * 3 == 60 and 3**2 - 4**2 == -7,
     "intención (2): con Q(10, 3) y r = 4: 84m² − 60m − 7 = 0",
     en=("respuestas:intencion", r"(2) Con $\mathrm{Q}(10, 3)$"))
V.ok(60**2 + 4 * 84 * 7 == 5952 == 3600 + 2352 and 4 * 84 * 7 == 2352,
     "intención (2): 60² + 4·84·7 = 3600 + 2352 = 5952",
     en=("respuestas:intencion", r"m = \dfrac{60 \pm \sqrt{3600 + 4 \cdot 84 \cdot 7}}{168}"))
sol2 = sp.solve(E2, m)
mq1, mq2 = (15 + 2 * sp.sqrt(93)) / 42, (15 - 2 * sp.sqrt(93)) / 42
V.ok(5952 == 64 * 93 and sp.sqrt(5952) == 8 * sp.sqrt(93) and sp.sqrt(93).is_irrational
     and {sp.simplify(s_) for s_ in sol2} == {sp.simplify(mq1), sp.simplify(mq2)}
     and sp.simplify(E2.subs(m, mq1)) == 0 and sp.simplify(E2.subs(m, mq2)) == 0
     and abs(sp.N(dist_pend(10, 3, mq1) - 4, 30)) < 1e-25 and abs(sp.N(dist_pend(10, 3, mq2) - 4, 30)) < 1e-25,
     "intención (2): √5952 = 8√93 y m = (15 ± 2√93)/42; ambas rectas distan 4 del origen (son tangentes)",
     en=("respuestas:intencion", r"m = \dfrac{60 \pm 8\sqrt{93}}{168} = \dfrac{15 \pm 2\sqrt{93}}{42}"))
V.ok(3 != 4 and E2.subs(m, 0) == -7 != 0 and dist_pend(10, 3, 0) == 3 != 4 and sp.sqrt(93).is_irrational
     and not any(sp.simplify(s_) == 0 for s_ in sol2) and all(s_.is_irrational for s_ in sol2),
     "intención: el contraejemplo Q(10, 3) no cumple la propiedad (b = 3 ≠ r = 4): término independiente −7 ≠ 0, ninguna pendiente es 0 (y = 3 dista 3 ≠ 4) y las raíces son irracionales",
     en=("respuestas:intencion", r"Como $b \neq r$, el término independiente"))
V.ok(sp.expand(ec_pend(aa, bb, r).subs(m, 0) - (bb**2 - r**2)) == 0 and sp.solve(bb**2 - r**2, bb) == [r],
     "intención (3): la ecuación en m vale b² − r² en m = 0, de modo que m = 0 es raíz ⇔ b² = r² ⇔ |b| = r (b > 0 aquí)",
     en=("respuestas:intencion", r"(3) \M{m = 0\ \text{es raíz}"))
V.ok(dist_pend(aa, bb, 0) == bb and dist_pend(aa, -bb, 0) == bb,
     "intención (3): la recta horizontal y = b dista |b| del origen: es tangente ⇔ |b| = r",
     en=("respuestas:intencion", r"Geométricamente, la recta horizontal"))
V.ok(sp.factor(84 * m**2 - 80 * m) == 4 * m * (21 * m - 20) and sorted(sp.solve(sp.cancel((84 * m**2 - 80 * m) / m), m)) == [R(20, 21)],
     "intención, «Si se obtuvo solo 20/21»: al dividir 84m² − 80m = 0 entre m queda solo m = 20/21 y se pierde m = 0")
V.ok(claves_que_coinciden([0, R(20, 21)]) == [] and claves_que_coinciden([mq1, mq2]) == [] and claves_que_coinciden([mq2, mq1]) == [],
     "intención: las respuestas (0, 20/21) y ((15 ± 2√93)/42) no coinciden con la clave de ningún oficial")


# Una tangente vertical se refleja con inclinación 2θ−90°, no 2θ.
pendiente = sp.Rational(7, 24)
V.ok((4 - 3*pendiente)**2 == 9*(1 + pendiente**2)
     and (4 - 3*(-1/pendiente))**2 != 9*(1 + 1/pendiente**2),
     "desde (3,4) al círculo de radio 3, la otra tangente a x=3 tiene pendiente 7/24; tan(2θ) falla")
V.fin()
