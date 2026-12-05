"""Verificación de MEXT 2017 · Sección 2 (B2017-2).

Comprueba, con SymPy y de forma independiente del texto:
  1. la solución por incisos: la recta por (a, a²) y (b, b²), el área (b − a)³/6, la condición
     de perpendicularidad, el signo de b, la desigualdad entre las medias y el mínimo 4/3 en b = 1/2;
  2. la clave oficial de 4 casillas y la fidelidad del enunciado (con las etiquetas de inciso);
  3. la Discusión (normal, cizalla y escala, derivada), la Trampa, las reglas y las citas;
  4. las coordenadas de figuras/solucion.tex;
  5. las tres prácticas y sus soluciones (ninguna da una respuesta del oficial).

Uso:  python contenido/oficiales/B2017-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, mu, s, h, lam = V.simbolos("x t mu s h lam")
a, b = V.simbolos("a b")
bp = sp.Symbol("bp", positive=True)        # b > 0
up = sp.Symbol("up", positive=True)        # u > 0
tp = sp.Symbol("tp", positive=True)        # t > 0
mup = sp.Symbol("mup", positive=True)      # μ > 0
tn = sp.Symbol("tn", real=True, nonzero=True)
R = sp.Rational
CSV = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
POSITIVOS = sp.Interval.open(0, sp.oo)


def conjunto(desigualdad, var):
    """Conjunto de soluciones reales de una desigualdad en una variable."""
    return sp.solve_univariate_inequality(desigualdad, var, relational=False)


# =============================================================================================
# 0. Enunciado fiel
# =============================================================================================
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
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 4 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 4,
     "enunciado y traducción: 4 casillas ① a ④ en el orden de la clave")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**2
m_l = sp.cancel((f.subs(x, b) - f.subs(x, a)) / (b - a))          # pendiente de la cuerda
recta = f.subs(x, a) + m_l * (x - a)                                # l por (a, a²) y (b, b²)
S_ab = sp.integrate(recta - f, (x, a, b))                          # integral simbólica de SymPy
u_b = 2 * b + 1 / (2 * b)
m_t = sp.diff(f, x).subs(x, b)                                      # pendiente de la tangente en (b, b²)
d_l, d_t = sp.Matrix([1, m_l]), sp.Matrix([1, m_t])                # vectores directores
a_sol = sp.solve(sp.Eq(d_l.dot(d_t), 0), a)[0]                     # l ⟂ tangente (producto escalar nulo)
S_b = sp.simplify(S_ab.subs(a, a_sol))
m_sol = R(4, 3)

# ---- (1)
V.ok(sp.simplify(m_l - (a + b)) == 0 and sp.expand(recta - ((a + b) * x - a * b)) == 0
     and recta.subs(x, a) == a**2 and sp.simplify(recta.subs(x, b) - b**2) == 0,
     "(1): la pendiente de la cuerda es (b² − a²)/(b − a) = a + b y la recta es y = (a + b)x − ab, que pasa por (a, a²) y (b, b²)",
     en=[("solucion", r"\dfrac{b^2 - a^2}{b - a} = \dfrac{(b - a)(b + a)}{b - a} = a + b")])
V.confirmar("solucion", "y", recta)
V.ok(sp.expand(recta - f + (x - a) * (x - b)) == 0,
     "(1): recta − parábola = −(x − a)(x − b) (raíces a y b, coeficiente principal −1)",
     en=[("solucion", r"\M{(a + b)\,x - ab - x^2 = -(x - a)(x - b)}")])
V.ok(sp.simplify((-(x - a) * (x - b)).subs(x, a + s * (b - a)) - (b - a)**2 * s * (1 - s)) == 0
     and conjunto(s * (1 - s) > 0, s) == sp.Interval.open(0, 1)
     and all((-(x - a) * (x - b)).subs({a: -1, b: 3, x: z}) < 0 for z in (-3, 4)),
     "(1): con x = a + s(b − a), −(x − a)(x − b) = (b − a)² s(1 − s) es positivo exactamente para 0 < s < 1 (entre a y b) y negativo fuera",
     en=[("solucion", r"-(x - a)(x - b) = (x - a)(b - x) > 0")])
V.ok(sp.expand(recta - f - (x - a) * (b - x)) == 0,
     "(1): la integral de la recta menos la parábola es la de (x − a)(b − x)",
     en=[("solucion", r"\bigl[(a + b)\,x - ab - x^2\bigr]\,dx}"), ("solucion", r"\Sig{= \int_a^b (x - a)(b - x)\,dx}")])
prim = (b - a) * (x - a)**2 / 2 - (x - a)**3 / 3
V.ok(sp.expand(sp.diff(prim, x) - (x - a) * (b - x)) == 0 and sp.expand((b - a) * (x - a) - (x - a)**2 - (x - a) * (b - x)) == 0,
     "(1): (b − a)(x − a)²/2 − (x − a)³/3 es primitiva de (x − a)(b − x) = (b − a)(x − a) − (x − a)²",
     en=[("solucion", r"\left[\dfrac{(b - a)(x - a)^2}{2} - \dfrac{(x - a)^3}{3}\right]_a^b")])
V.ok(sp.simplify(prim.subs(x, b) - ((b - a)**3 / 2 - (b - a)**3 / 3)) == 0 and prim.subs(x, a) == 0
     and sp.simplify(prim.subs(x, b) - prim.subs(x, a) - S_ab) == 0,
     "(1): la primitiva vale (b − a)³/2 − (b − a)³/3 en b y 0 en a; la diferencia coincide con la integral de SymPy",
     en=[("solucion", r"\dfrac{(b - a)^3}{2} - \dfrac{(b - a)^3}{3} - 0")])
V.ok(sp.simplify(S_ab - (b - a)**3 / 6) == 0, "(1): S = (b − a)³/6 (integral simbólica de SymPy)",
     en=[("solucion", r"\Sig{= \dfrac{(b - a)^3}{6}}")])
V.ok(recta.subs({a: 0, b: 1}) == x and sp.integrate(x - x**2, (x, 0, 1)) == S_ab.subs({a: 0, b: 1}) == R(1, 6),
     "(1): con a = 0 y b = 1, l es y = x y ∫₀¹ (x − x²) dx = 1/6 = 1³/6",
     en=[("solucion", r"\int_0^1 (x - x^2)\,dx = \dfrac{1}{2} - \dfrac{1}{3} = \dfrac{1}{6} = \dfrac{(1 - 0)^3}{6}")])

# ---- (2)
V.ok(sp.simplify(m_l - (a + b)) == 0 and sp.diff(f, x) == 2 * x and m_t == 2 * b,
     "(2): la pendiente de l es a + b y la de la tangente en (b, b²) es f′(b) = 2b",
     en=[("solucion", r"La pendiente de $l$ es $a + b$, por (1)")])
V.ok(sp.expand(d_l.dot(d_t) - (1 + (a + b) * (2 * b))) == 0,
     "(2): el producto escalar de los vectores directores (1, a + b) y (1, 2b) es 1 + (a + b)(2b); nulo ⇔ producto de pendientes −1",
     en=[("solucion", r"\M{(a + b)(2b) = -1}")])
V.ok(((a + b) * (2 * b)).subs(b, 0) == 0 and sp.solve(sp.Eq((a + b) * 2 * b, -1), a) == [-b - 1 / (2 * b)],
     "(2): b = 0 anula el producto (no puede valer −1), de modo que b ≠ 0, y entonces a + b = −1/(2b)",
     en=[("solucion", r"luego $b \neq 0$ y $a + b = -\dfrac{1}{2b}$")])
V.ok(sp.simplify(a_sol - (-b - 1 / (2 * b))) == 0, "(2): a = −b − 1/(2b)", en=[("solucion", r"\M{a = -b - \dfrac{1}{2b}}")])
V.ok(sp.simplify(b - a_sol - u_b) == 0 and sp.simplify(u_b - (4 * b**2 + 1) / (2 * b)) == 0,
     "(2): b − a = 2b + 1/(2b) = (4b² + 1)/(2b)",
     en=[("solucion", r"b - a = 2b + \dfrac{1}{2b} = \dfrac{4b^2 + 1}{2b} > 0")])
V.ok(conjunto(b - a_sol > 0, b) == POSITIVOS and conjunto(b - a_sol < 0, b) == sp.Interval.open(-sp.oo, 0)
     and (4 * bp**2 + 1).is_positive and a_sol.subs(b, bp).is_negative,
     "(2): a < b ⇔ b − a > 0 ⇔ b > 0 (el numerador 4b² + 1 es positivo); con b > 0, a < 0",
     en=[("solucion", r"El numerador $4b^2 + 1$ es positivo")])

# ---- (3)
V.confirmar("solucion", "u", u_b)
V.ok(sp.simplify(S_b - u_b**3 / 6) == 0, "(3): S(b) = u³/6 = (1/6)(2b + 1/(2b))³ al sustituir a = −b − 1/(2b) en (1)",
     en=[("solucion", r"S = \dfrac{u^3}{6} = \dfrac{1}{6}\left(2b + \dfrac{1}{2b}\right)^3")])
V.ok((2 * bp).is_positive and (1 / (2 * bp)).is_positive and sp.simplify(2 * bp * (1 / (2 * bp))) == 1,
     "(3): con b > 0, 2b y 1/(2b) son positivos y su producto es 1, constante",
     en=[("solucion", r"Los números $2b$ y $\dfrac{1}{2b}$ son positivos")])
V.ok(sp.simplify(u_b.subs(b, bp) - 2 - (2 * bp - 1)**2 / (2 * bp)) == 0 and ((2 * bp - 1)**2 / (2 * bp)).is_nonnegative
     and sp.simplify(2 * sp.sqrt(2 * bp * (1 / (2 * bp))) - 2) == 0,
     "(3): u − 2 = (2b − 1)²/(2b) ≥ 0 en b > 0, y 2√(2b · 1/(2b)) = 2: u ≥ 2 (desigualdad entre las medias)",
     en=[("solucion", r"\ge 2\sqrt{2b \cdot \dfrac{1}{2b}} = 2")])
V.ok(sorted(sp.solve(sp.Eq(2 * b, 1 / (2 * b)), b)) == [-R(1, 2), R(1, 2)] and sp.solve(sp.Eq(4 * b**2, 1), b) == [-R(1, 2), R(1, 2)]
     and conjunto(b > 0, b).intersect(sp.FiniteSet(-R(1, 2), R(1, 2))) == sp.FiniteSet(R(1, 2)),
     "(3): 2b = 1/(2b) ⇔ 4b² = 1 ⇔ b = ±1/2; con b > 0, b = 1/2",
     en=[("solucion", r"Hay igualdad si y solo si $2b = \dfrac{1}{2b}$")])
V.ok(sp.factor(up**3 - 8) == (up - 2) * (up**2 + 2 * up + 4) and conjunto(up**3 >= 8, up) == sp.Interval(2, sp.oo)
     and R(2**3, 6) == m_sol,
     "(3): u³ − 8 = (u − 2)(u² + 2u + 4) y u³ ≥ 8 ⇔ u ≥ 2 (en u > 0); luego u³/6 ≥ 8/6 = 4/3",
     en=[("solucion", r"Como $t \mapsto t^3$ es estrictamente creciente")])
V.ok(u_b.subs(b, R(1, 2)) == 2 and S_b.subs(b, R(1, 2)) == m_sol,
     "(3): b = 1/2 es admisible (b > 0), da u = 2 y S = 4/3: la cota se alcanza",
     en=[("solucion", r"La cota se alcanza")])
a_min = a_sol.subs(b, R(1, 2))
V.ok(a_min == -R(3, 2) and R(1, 2) - a_min == 2 and R(2**3, 6) == m_sol
     and m_l.subs({a: a_min, b: R(1, 2)}) == -1 and m_t.subs(b, R(1, 2)) == 1,
     "(3): con b = 1/2: a = −3/2, b − a = 2, S = 8/6 = 4/3; las pendientes valen −1 y 1, de producto −1",
     en=[("solucion", r"Comprobación: con $b = \dfrac{1}{2}$")])
V.clave([S_ab, a_sol, m_sol, R(1, 2)])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 La recta l es la normal
normal = -(x - tn) / (2 * tn) + tn**2
V.ok(normal.subs(x, tn) == tn**2 and sp.simplify(sp.diff(normal, x) * sp.diff(f, x).subs(x, tn)) == -1,
     "normal: pasa por (t, t²) y su pendiente −1/(2t) es opuesta e inversa de f′(t) = 2t",
     en=[("solucion", r"Normal en $(t, t^2)$")])
V.ok(sp.simplify(x**2 - tn**2 + (x - tn) / (2 * tn) - (x - tn) * (x + tn + 1 / (2 * tn))) == 0
     and sp.simplify((f - normal) - (x**2 - tn**2 + (x - tn) / (2 * tn))) == 0,
     "normal: parábola − normal = x² − t² + (x − t)/(2t) = (x − t)(x + t + 1/(2t))",
     en=[("solucion", r"x^2 - t^2 + \dfrac{x - t}{2t} = 0 \iff")])
V.ok(set(sp.solve(sp.Eq(f, normal), x)) == {tn, -tn - 1 / (2 * tn)},
     "normal: corta la parábola en x = t y x = −t − 1/(2t) (el a de (2) cuando t = b)",
     en=[("solucion", r"Raíces: $x = t$ y $x = -t - \dfrac{1}{2t}$")])
V.ok((-tp - 1 / (2 * tp)).is_negative and conjunto(-t - 1 / (2 * t) > 0, t) == sp.Interval.open(-sp.oo, 0)
     and sp.simplify((-t - 1 / (2 * t)).subs(t, -tp) - (tp + 1 / (2 * tp))) == 0 and (tp + 1 / (2 * tp)).is_positive,
     "normal: si t > 0, el segundo corte −t − 1/(2t) es negativo, a la izquierda de t; si t < 0 es positivo, a la derecha")
area_normal = lambda tt: R(1, 6) * abs(2 * tt + 1 / (2 * tt))**3
V.ok(all(area_normal(z) == area_normal(-z) for z in (R(1, 3), R(1, 2), 1, 2, 7))
     and area_normal(-R(1, 2)) == m_sol and a_sol.subs(b, -R(1, 2)) == R(3, 2)
     and (-1 / (2 * t)).subs(t, -R(1, 2)) == 1,
     "normal: el área (1/6)|2t + 1/(2t)|³ es par en t; la normal en t = −1/2 (pendiente 1) corta de nuevo en x = 3/2 y encierra también 4/3")

# 2.2 Por qué solo importa b − a
V.ok(sp.expand((x**2 + 2 * h * x + h**2) - (x + h)**2) == 0 and sp.Matrix([[1, 0], [2 * h, 1]]).det() == 1
     and sp.simplify(S_ab.subs({a: a + h, b: b + h}) - S_ab) == 0,
     "cizalla (x, y) ↦ (x + h, y + 2hx + h²): lleva (x, x²) a (x + h, (x + h)²), tiene determinante 1 y S(a + h, b + h) = S(a, b)")
V.ok(sp.simplify((lam * x)**2 - lam**2 * x**2) == 0 and sp.Matrix([[lam, 0], [0, lam**2]]).det() == lam**3
     and sp.simplify(S_ab.subs({a: lam * a, b: lam * b}) - lam**3 * S_ab) == 0,
     "escala (x, y) ↦ (λx, λ²y): deja fija la parábola, tiene determinante λ³ y S(λa, λb) = λ³ S(a, b)")
c0, c1 = sp.symbols("c0 c1", real=True)
kp = sp.Symbol("kp", positive=True)
yk = kp * x**2 + c1 * x + c0
rk = sp.expand(yk.subs(x, a) + sp.cancel((yk.subs(x, b) - yk.subs(x, a)) / (b - a)) * (x - a))
V.ok(sp.expand(yk - rk - kp * (x - a) * (x - b)) == 0
     and sp.simplify(sp.integrate(sp.expand(rk - yk), (x, a, b)) - kp * (b - a)**3 / 6) == 0,
     "y = kx² + c₁x + c₀ (k > 0) y la recta por los cortes a < b: parábola − recta = k(x − a)(x − b) y el área es k(b − a)³/6 = |k|(b − a)³/6 (con k < 0 se cambia el signo de la diferencia, no el área)")
yk2 = -kp * x**2 + c1 * x + c0
rk2 = sp.expand(yk2.subs(x, a) + sp.cancel((yk2.subs(x, b) - yk2.subs(x, a)) / (b - a)) * (x - a))
V.ok(sp.simplify(sp.integrate(sp.expand(yk2 - rk2), (x, a, b)) - kp * (b - a)**3 / 6) == 0,
     "y = −kx² + c₁x + c₀ (k > 0): la parábola queda sobre la recta y el área es también k(b − a)³/6")
# citas: B2025-2 (coeficiente principal −2) y B2015-3 (cúbica)
dif_2025 = (-2 * x**2 + 3) - (2 * x + R(3, 2))                    # C₂ con a = 3 menos la tangente l (enunciado del problema)
V.ok("-2x^{2}" in CSV["B2025-2"]["enunciado"] and sp.expand(dif_2025 + 2 * (x - R(1, 2)) * (x + R(3, 2))) == 0
     and 2 * (R(1, 2) + R(3, 2))**3 / 6 == R(8, 3) and "\\dfrac{8}{3}" in CSV["B2025-2"]["clave"],
     "cita MEXT 2025 · Sección 2: la parábola C₂ tiene coeficiente principal −2 y, con a = 3, su diferencia con la tangente es −2(x − 1/2)(x + 3/2): área |k|(b − a)³/6 = 8/3, como dice la clave oficial")
f2015 = x**3 - 4 * x**2 - 3 * x + 18
V.ok("cubic" in CSV["B2015-3"]["enunciado"] and sp.degree(f2015, x) == 3 and sp.factor(f2015) == (x - 3)**2 * (x + 2)
     and "-3" in CSV["B2015-3"]["clave"] and "18" in CSV["B2015-3"]["clave"],
     "cita MEXT 2015 · Sección 3: la curva es la cúbica x³ − 4x² − 3x + 18 = (x − 3)²(x + 2) (a = −3, b = 18 según la clave): la diferencia con el eje x no es cuadrática")
# lectura geométrica con μ = 2b
V.ok(sp.simplify((mu + 1 / mu).subs(mu, 2 * b) - u_b) == 0 and sp.simplify((-1 / mu).subs(mu, 2 * b) - (-1 / (2 * b))) == 0
     and sp.simplify(m_t - 2 * b) == 0,
     "μ = 2b es la pendiente de la tangente, −1/μ la de la normal (−1/(2b)) y b − a = μ + 1/μ")
V.ok(sp.simplify(mu + 1 / mu - 2 - (mu - 1)**2 / mu) == 0, "μ + 1/μ − 2 = (μ − 1)²/μ")
V.ok(((mup - 1)**2 / mup).is_nonnegative and sp.solve((mup - 1)**2, mup) == [1] and sp.solve(sp.Eq(2 * b, 1), b) == [R(1, 2)],
     "(μ − 1)²/μ ≥ 0 en μ > 0 y solo se anula en μ = 1, es decir, b = μ/2 = 1/2")
V.ok(sp.simplify(m_l.subs({a: a_sol, b: R(1, 2)})) == -1 and m_t.subs(b, R(1, 2)) == 1,
     "en b = 1/2 la normal tiene pendiente −1 y la tangente 1: simétricas respecto de la vertical")

# 2.3 Método directo y método general
V.ok(sp.simplify(S_ab - (b - a)**3 / 6) == 0, "método directo: S = (b − a)³/6",
     en=[("solucion", r"\M{S = \dfrac{(b - a)^3}{6}}")])
V.ok(sp.solve(sp.Eq((a + b) * 2 * b, -1), a) == [-b - 1 / (2 * b)],
     "método directo: (a + b)(2b) = −1 ⇔ a = −b − 1/(2b)",
     en=[("solucion", r"(a + b)(2b) = -1 \iff a = -b - \dfrac{1}{2b}")])
V.ok(sp.simplify(u_b.subs(b, bp) - 2 - (2 * bp - 1)**2 / (2 * bp)) == 0 and sp.solve(sp.Eq(u_b, 2), b) == [R(1, 2)],
     "método directo: b − a = 2b + 1/(2b) ≥ 2 con igualdad solo en b = 1/2",
     en=[("solucion", r"b - a = 2b + \dfrac{1}{2b} \ge 2}, con igualdad en $b = \dfrac{1}{2}$")])
V.ok(R(2**3, 6) == m_sol, "método directo: m = 2³/6 = 4/3", en=[("solucion", r"m = \dfrac{2^3}{6} = \dfrac{4}{3}")])
du = sp.diff(u_b, b)
V.ok(sp.simplify(du - (2 - 1 / (2 * b**2))) == 0 and sp.simplify(du - (4 * b**2 - 1) / (2 * b**2)) == 0,
     "método general: u′(b) = 2 − 1/(2b²) = (4b² − 1)/(2b²)",
     en=[("solucion", r"u(b) = 2b + \dfrac{1}{2b}, \qquad u'(b) = 2 - \dfrac{1}{2b^2} = \dfrac{4b^2 - 1}{2b^2}")])
V.ok(conjunto(du < 0, b).intersect(POSITIVOS) == sp.Interval.open(0, R(1, 2))
     and conjunto(du > 0, b).intersect(POSITIVOS) == sp.Interval.open(R(1, 2), sp.oo),
     "método general: u′ < 0 en (0, 1/2) y u′ > 0 en (1/2, ∞)",
     en=[("solucion", r"En $b > 0$: $u'(b) < 0$ si $0 < b < \dfrac{1}{2}$")])
V.ok(sp.solve(du, b) == [-R(1, 2), R(1, 2)] and u_b.subs(b, R(1, 2)) == 2 and ((2 * bp - 1)**2 / (2 * bp)).is_nonnegative,
     "método general: el único crítico de u en b > 0 es 1/2 y u(1/2) = 2 es el mínimo global, pues u − 2 = (2b − 1)²/(2b) ≥ 0",
     en=[("solucion", r"$u$ decrece hasta $b = \dfrac{1}{2}$ y crece después")])
V.ok(sp.simplify(S_b.subs(b, R(1, 2)) - R(8, 6)) == 0 and R(8, 6) == m_sol,
     "método general: S = u³/6 es mínima donde lo es u: m = 8/6 = 4/3",
     en=[("solucion", r"$S = \dfrac{u^3}{6}$ y $t \mapsto t^3$ es creciente")])

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.solve(sp.Eq(4 * b**2, 1), b) == [-R(1, 2), R(1, 2)] and a_sol.subs(b, -R(1, 2)) == R(3, 2) > -R(1, 2)
     and R(1, 6) * (-R(1, 2) - R(3, 2))**3 == -m_sol,
     "Trampa: b = −1/2 da a = 3/2 > b, b − a = −2 y la «área» (1/6)(−2)³ = −4/3: viola a < b y es negativa")
V.ok(a_sol.subs(b, R(1, 2)) == -R(3, 2) < R(1, 2) and S_b.subs(b, R(1, 2)) == m_sol > 0,
     "Trampa, comprobación: con b = 1/2 y a = −3/2 se cumple a < b y S = 4/3 > 0")
V.ok(sp.simplify(sp.diff(S_b, b).subs(b, -R(1, 2))) == 0 and sp.diff(S_b, b, 2).subs(b, -R(1, 2)) < 0
     and sp.limit(S_b, b, 0, "-") == -sp.oo,
     "Trampa: para b < 0 la fórmula S(b) = u³/6 tiene en b = −1/2 un máximo local de valor −4/3 y tiende a −∞ en 0⁻: nunca es un mínimo ni un área")

# =============================================================================================
# 4. Lo que te llevas
# =============================================================================================
V.ok(sp.integrate(2 * x + 3 - x**2, (x, -1, 3)) == S_ab.subs({a: -1, b: 3}) == R(32, 3),
     "regla 1: para a = −1, b = 3 (recta 2x + 3) la fórmula (b − a)³/6 coincide con la integral directa, 32/3")
al, be = sp.symbols("al be", positive=True)
V.ok(sp.simplify((al * tp + be / tp - 2 * sp.sqrt(al * be)) - (sp.sqrt(al * tp) - sp.sqrt(be / tp))**2) == 0
     and ((sp.sqrt(al * tp) - sp.sqrt(be / tp))**2).is_nonnegative and sp.solve(sp.Eq(al * tp, be / tp), tp) == [sp.sqrt(be / al)],
     "regla 3: αt + β/t − 2√(αβ) = (√(αt) − √(β/t))² ≥ 0, con igualdad solo en t = √(β/α)")
V.ok(all(z + 1 / z <= -2 for z in (-R(1, 10), -R(1, 2), -1, -3)) and (-tp + 1 / (-tp) + 2 + (tp - 1)**2 / tp).simplify() == 0,
     "regla 3 (contraejemplo): para t < 0, t + 1/t = −(|t| + 1/|t|) ≤ −2: la cota t + 1/t ≥ 2 es falsa")
V.ok(conjunto(up**3 > 0, up).intersect(POSITIVOS) == POSITIVOS and sp.diff(up**3, up).is_positive,
     "regla 3: u ↦ u³ tiene derivada 3u² > 0 en u > 0: es creciente")
pp = sp.Symbol("pp", positive=True)
tan_th = 9 * pp**2 / (2 * (9 * pp**4 + 1))
V.ok("maximum value of \\(\\tan" in CSV["B2006-3"]["enunciado"]
     and sp.simplify(tan_th - 9 / (2 * (9 * pp**2 + 1 / pp**2))) == 0
     and sp.simplify(9 * pp**2 + 1 / pp**2 - 6 - (3 * pp - 1 / pp)**2) == 0
     and tan_th.subs(pp, 1 / sp.sqrt(3)) == R(3, 4) and "\\dfrac{3}{4}" in CSV["B2006-3"]["clave"],
     "cita MEXT 2006 · Problema 3: pide un máximo de tan θ = 9p²/(2(9p⁴ + 1)) y 9p² + 1/p² ≥ 6 (medias) lo acota, con igualdad en 9p⁴ = 1 (clave oficial)")

# =============================================================================================
# 5. Figura de la solución (figuras/solucion.tex): ventana x ∈ [−2, 1.5], y ∈ [−0.85, 3.75]
# =============================================================================================
tang = m_t.subs(b, R(1, 2)) * (x - R(1, 2)) + f.subs(x, R(1, 2))
l_fig = recta.subs({a: -R(3, 2), b: R(1, 2)})
V.ok(sp.expand(l_fig - (-x + R(3, 4))) == 0 and f.subs(x, -R(3, 2)) == R(9, 4) == l_fig.subs(x, -R(3, 2))
     and f.subs(x, R(1, 2)) == R(1, 4) == l_fig.subs(x, R(1, 2)) and sp.expand(tang - (x - R(1, 4))) == 0
     and sp.diff(l_fig, x) * sp.diff(tang, x) == -1 and sp.expand(f - tang - (x - R(1, 2))**2) == 0,
     "figura: l es y = −x + 3/4 por (−3/2, 9/4) y (1/2, 1/4); la tangente en b es y = x − 1/4, perpendicular a l, y la parábola queda sobre ella")
V.ok(f.subs(x, R(19, 10)) < R(375, 100) and f.subs(x, R(145, 100)) < R(375, 100)
     and l_fig.subs(x, -R(18, 10)) < R(375, 100) and l_fig.subs(x, R(115, 100)) > -R(85, 100)
     and tang.subs(x, -R(1, 2)) > -R(85, 100) and tang.subs(x, R(145, 100)) < R(375, 100),
     "figura: la parábola en [−1.9, 1.45], l en [−1.8, 1.15] y la tangente en [−0.5, 1.45] caben en la ventana [−2, 1.5] × [−0.85, 3.75]")
V.ok(S_ab.subs({a: -R(3, 2), b: R(1, 2)}) == m_sol and f.subs(x, -R(7, 10)) < R(98, 100) < l_fig.subs(x, -R(7, 10)),
     "figura: la región rosa es la de S = 4/3 y el rótulo S en (−0.7, 0.98) cae dentro de ella")
bb = sp.Matrix([R(1, 2), R(1, 4)])
d_izq, d_der = sp.Matrix([1, -1]) / sp.sqrt(2), sp.Matrix([1, 1]) / sp.sqrt(2)
p1, p2 = bb + R(1, 5) * d_izq, bb + R(1, 5) * d_der
esq = p1 + p2 - bb
V.ok(all(abs(float(c) - v) < 1e-4 for c, v in ((p1[0], 0.6414), (p1[1], 0.1086), (p2[0], 0.6414), (p2[1], 0.3914), (esq[0], 0.7828), (esq[1], 0.25)))
     and sp.simplify(l_fig.subs(x, p1[0]) - p1[1]) == 0 and sp.simplify(tang.subs(x, p2[0]) - p2[1]) == 0
     and sp.simplify((p1 - bb).dot(p2 - bb)) == 0,
     "figura: el marcador de ángulo recto en (b, b²) tiene lados de longitud 0.2 sobre l y sobre la tangente, perpendiculares, con las coordenadas del dibujo")

# =============================================================================================
# 6. Prácticas y sus soluciones
# =============================================================================================
clave_of = [S_ab, a_sol, m_sol, R(1, 2)]


def distintas(clave_practica):
    """Ninguna casilla de la práctica coincide con la casilla correspondiente del oficial."""
    return all(sp.simplify(sp.sympify(p_) - sp.sympify(o_)) != 0 for p_, o_ in zip(clave_practica, clave_of))


def recta_por(curva):
    """Recta por (a, curva(a)) y (b, curva(b))."""
    return sp.expand(curva.subs(x, a) + sp.cancel((curva.subs(x, b) - curva.subs(x, a)) / (b - a)) * (x - a))


# ---------------------------------------------------------------- gemela: y = 2x²
g = 2 * x**2
rg = recta_por(g)
pend_g = sp.cancel((g.subs(x, b) - g.subs(x, a)) / (b - a))
V.ok(sp.simplify(pend_g - 2 * (a + b)) == 0 and sp.expand(rg - (2 * (a + b) * x - 2 * a * b)) == 0,
     "gemela: la cuerda de y = 2x² tiene pendiente 2(a + b) y la recta es y = 2(a + b)x − 2ab",
     en=[("respuestas", r"2b^2 - 2a^2}{b - a} = 2(a + b)")])
V.confirmar("respuestas", "y", rg)
V.ok(sp.expand(2 * (a + b) * (x - a) + 2 * a**2 - rg) == 0,
     "gemela: y = 2(a + b)(x − a) + 2a² = 2(a + b)x − 2ab",
     en=[("respuestas", r"\M{y = 2(a + b)(x - a) + 2a^2 = 2(a + b)\,x - 2ab}")])
V.ok(sp.expand(rg - g + 2 * (x - a) * (x - b)) == 0,
     "gemela: 2(a + b)x − 2ab − 2x² = −2(x − a)(x − b)",
     en=[("respuestas", r"2(a + b)\,x - 2ab - 2x^2 = -2(x - a)(x - b)")])
S_g = sp.integrate(rg - g, (x, a, b))
V.ok(sp.expand(2 * (x - a) * (b - x) - (rg - g)) == 0 and sp.simplify(S_g - 2 * S_ab) == 0 and sp.simplify(S_g - (b - a)**3 / 3) == 0,
     "gemela: S = ∫ 2(x − a)(b − x) dx = 2 · (b − a)³/6 = (b − a)³/3, comprobado con la integral de SymPy",
     en=[("respuestas", r"\Ini{S}{= \int_a^b 2(x - a)(b - x)\,dx}"), ("respuestas", r"\Sig{= 2 \cdot \dfrac{(b - a)^3}{6} = \dfrac{(b - a)^3}{3}}")])
V.ok(sp.diff(g, x) == 4 * x and sp.diff(g, x).subs(x, b) == 4 * b,
     "gemela: la tangente a y = 2x² en x = b tiene pendiente 4b",
     en=[("respuestas", r"\text{pendiente de la tangente en }b")])
d_lg, d_tg = sp.Matrix([1, pend_g]), sp.Matrix([1, 4 * b])
a_g = sp.solve(sp.Eq(d_lg.dot(d_tg), 0), a)[0]
V.ok(sp.expand(d_lg.dot(d_tg) - (1 + 2 * (a + b) * 4 * b)) == 0 and sp.solve(sp.Eq(2 * (a + b) * (4 * b), -1), a) == [-b - 1 / (8 * b)],
     "gemela: perpendiculares ⇔ 2(a + b)(4b) = −1 ⇔ a + b = −1/(8b)",
     en=[("respuestas", r"2(a + b)(4b) = -1 \iff a + b = -\dfrac{1}{8b}")])
V.ok(sp.simplify(a_g - (-b - 1 / (8 * b))) == 0, "gemela: a = −b − 1/(8b)", en=[("respuestas", r"\M{a = -b - \dfrac{1}{8b}}")])
ug = 2 * b + 1 / (8 * b)
V.ok(sp.simplify(b - a_g - ug) == 0 and sp.simplify(ug - (16 * b**2 + 1) / (8 * b)) == 0 and conjunto(b - a_g > 0, b) == POSITIVOS,
     "gemela: a < b ⇔ b − a = 2b + 1/(8b) = (16b² + 1)/(8b) > 0 ⇔ b > 0",
     en=[("respuestas", r"b - a = 2b + \dfrac{1}{8b} = \dfrac{16b^2 + 1}{8b} > 0")])
V.ok(sp.simplify(2 * bp * (1 / (8 * bp))) == R(1, 4), "gemela: 2b · 1/(8b) = 1/4, constante",
     en=[("respuestas", r"\Ini[(3)]{2b \cdot \dfrac{1}{8b}}{= \dfrac{1}{4}}")])
V.ok(sp.simplify(ug.subs(b, bp) - 1 - (4 * bp - 1)**2 / (8 * bp)) == 0 and ((4 * bp - 1)**2 / (8 * bp)).is_nonnegative
     and 2 * sp.sqrt(R(1, 4)) == 1,
     "gemela: b − a − 1 = (4b − 1)²/(8b) ≥ 0 en b > 0 y 2√(1/4) = 1: b − a ≥ 1",
     en=[("respuestas", r"b - a = 2b + \dfrac{1}{8b} \ge 2\sqrt{\dfrac{1}{4}} = 1")])
V.ok(sorted(sp.solve(sp.Eq(2 * b, 1 / (8 * b)), b)) == [-R(1, 4), R(1, 4)] and sp.solve(sp.Eq(16 * b**2, 1), b) == [-R(1, 4), R(1, 4)]
     and conjunto(b > 0, b).intersect(sp.FiniteSet(-R(1, 4), R(1, 4))) == sp.FiniteSet(R(1, 4)),
     "gemela: 2b = 1/(8b) ⇔ 16b² = 1 ⇔ b = ±1/4; con b > 0, b = 1/4",
     en=[("respuestas", r"Igualdad si $2b = \dfrac{1}{8b}$")])
V.ok(sp.factor(up**3 - 1) == (up - 1) * (up**2 + up + 1) and conjunto(up**3 >= 1, up) == sp.Interval(1, sp.oo)
     and sp.simplify(S_g.subs(a, a_g).subs(b, R(1, 4)) - R(1, 3)) == 0,
     "gemela: b − a ≥ 1 ⇒ (b − a)³/3 ≥ 1/3, y en b = 1/4 vale exactamente 1/3 (cota alcanzada)",
     en=[("respuestas", r"S = \dfrac{(b - a)^3}{3} \ge \dfrac{1^3}{3} = \dfrac{1}{3}")])
ag_v = a_g.subs(b, R(1, 4))
V.ok(ag_v == -R(3, 4) < R(1, 4) and pend_g.subs({a: ag_v, b: R(1, 4)}) == -1 and sp.diff(g, x).subs(x, R(1, 4)) == 1,
     "gemela: con b = 1/4, a = −3/4 < b; las pendientes valen −1 y 1, de producto −1",
     en=[("respuestas", r"Con $b = \dfrac{1}{4}$: $a = -\dfrac{1}{4} - \dfrac{1}{2} = -\dfrac{3}{4}$")])
V.ok(g.subs(x, a) == 2 * a**2 and rg.subs(x, a) == 2 * a**2 and sp.simplify(rg.subs(x, b) - 2 * b**2) == 0
     and sp.simplify(S_g.subs(a, a_g) - ug**3 / 3) == 0,
     "gemela: los puntos (a, 2a²) y (b, 2b²) están en y = 2x² y en la recta; S(b) = (1/3)(2b + 1/(8b))³")
V.ok(distintas([S_g, a_g, R(1, 3), R(1, 4)]) and sp.simplify(S_g - S_ab) != 0,
     "gemela: ninguna casilla coincide con la clave del oficial")
V.ok(sp.simplify(R(1, 6) * (b - a)**3 - S_g / 2) == 0 and R(1, 6) * 1 == R(1, 3) / 2,
     "gemela, «Si se obtuvo»: con (b − a)³/6 (sin |k| = 2) se obtiene la mitad de S y m = 1/6, la mitad de 1/3")

# ---------------------------------------------------------------- variación: b ≥ 1
dv = sp.diff(u_b, b)
V.ok(sp.simplify(S_b - u_b**3 / 6) == 0 and sp.simplify(b - a_sol - u_b) == 0,
     "variación: con b ≥ 1 siguen a = −b − 1/(2b), u = b − a = 2b + 1/(2b) y S = u³/6",
     en=[("respuestas", r"Con $b \ge 1$ siguen valiendo $a = -b - \dfrac{1}{2b}$")])
V.confirmar("respuestas", "u", u_b)
V.ok(sp.solve(sp.Eq(u_b, 2), b) == [R(1, 2)] and ((2 * bp - 1)**2 / (2 * bp)).is_nonnegative,
     "variación: u ≥ 2 con igualdad solo en b = 1/2",
     en=[("respuestas", r"\M{u \ge 2}, con igualdad solo en $b = \dfrac{1}{2}$")])
V.ok(R(1, 2) not in sp.Interval(1, sp.oo) and conjunto(u_b - 2 > 0, b).intersect(sp.Interval(1, sp.oo)) == sp.Interval(1, sp.oo),
     "variación: b = 1/2 no pertenece a b ≥ 1 y en todo ese dominio u > 2: la cota 2 no se alcanza",
     en=[("respuestas", r"el valor de igualdad no pertenece al dominio")])
V.ok(sp.simplify(dv - (2 - 1 / (2 * b**2))) == 0, "variación: u′(b) = 2 − 1/(2b²)",
     en=[("respuestas", r"\M{u'(b) = 2 - \dfrac{1}{2b^2}}")])
V.ok(conjunto(dv >= R(3, 2), b).intersect(sp.Interval(1, sp.oo)) == sp.Interval(1, sp.oo) and dv.subs(b, 1) == R(3, 2),
     "variación: u′(b) = 2 − 1/(2b²) ≥ 3/2 > 0 para todo b ≥ 1 (con igualdad en b = 1)",
     en=[("respuestas", r"Si $b \ge 1$: $b^2 \ge 1$")])
V.ok(u_b.subs(b, 1) == R(5, 2) and conjunto(u_b - R(5, 2) >= 0, b).intersect(sp.Interval(1, sp.oo)) == sp.Interval(1, sp.oo),
     "variación: u(b) ≥ u(1) = 5/2 para todo b ≥ 1: el mínimo está en la frontera b = 1",
     en=[("respuestas", r"Entonces $u$ es estrictamente creciente en $b \ge 1$")])
V.ok(R(1, 6) * R(5, 2)**3 == R(125, 48) and sp.simplify(S_b.subs(b, 1) - R(125, 48)) == 0,
     "variación: m = (1/6)(5/2)³ = 125/48", en=[("respuestas", r"\dfrac{1}{6}\left(\dfrac{5}{2}\right)^3 = \dfrac{125}{48}")])
a1 = a_sol.subs(b, 1)
V.ok(a1 == -R(3, 2) < 1 and m_l.subs({a: a1, b: 1}) == -R(1, 2) and m_t.subs(b, 1) == 2 and m_l.subs({a: a1, b: 1}) * m_t.subs(b, 1) == -1,
     "variación: b = 1 da a = −3/2 < b; las pendientes valen −1/2 y 2, de producto −1",
     en=[("respuestas", r"Comprobación: $b = 1$ da $a = -1 - \dfrac{1}{2} = -\dfrac{3}{2}$")])
V.ok(S_b.subs(b, 1) == R(125, 48) != m_sol and R(125, 48) != R(4, 3),
     "variación: la respuesta (125/48, b = 1) no coincide con la del oficial (4/3, b = 1/2)")
V.ok(S_b.subs(b, 1) > S_b.subs(b, R(1, 2)) and float(R(125, 48)) > float(m_sol),
     "variación, «Si se obtuvo m = 4/3»: en b = 1 el área ya es 125/48 ≈ 2.60, mayor que 4/3")

# ---------------------------------------------------------------- transferencia: y = x²/2, tangentes perpendiculares
w = x**2 / 2
V.ok(sp.diff(w, x) == x, "transferencia: la pendiente de la tangente a y = x²/2 en x = t es t",
     en=[("respuestas", r"\Ini[(1)]{f'(x)}{= x}")])
V.ok(sp.solve(sp.Eq(sp.diff(w, x).subs(x, a) * sp.diff(w, x).subs(x, b), -1), a) == [-1 / b],
     "transferencia: tangentes perpendiculares ⇔ ab = −1 ⇔ a = −1/b",
     en=[("respuestas", r"perpendiculares: \M{ab = -1 \iff a = -\dfrac{1}{b}}")])
V.ok(sp.simplify(b - (-1 / b) - (b**2 + 1) / b) == 0 and conjunto(b - (-1 / b) > 0, b) == POSITIVOS,
     "transferencia: a < b ⇔ b − a = b + 1/b = (b² + 1)/b > 0 ⇔ b > 0",
     en=[("respuestas", r"b - a = b + \dfrac{1}{b} = \dfrac{b^2 + 1}{b} > 0")])
rw = recta_por(w)
pend_w = sp.cancel((w.subs(x, b) - w.subs(x, a)) / (b - a))
V.ok(sp.simplify(pend_w - (a + b) / 2) == 0, "transferencia: la pendiente de PQ es (a + b)/2",
     en=[("respuestas", r"\text{pendiente de PQ}")])
V.ok(sp.expand(rw - ((a + b) * x / 2 - a * b / 2)) == 0 and sp.expand((a + b) / 2 * (x - a) + a**2 / 2 - rw) == 0,
     "transferencia: PQ es y = (a + b)/2 (x − a) + a²/2 = (a + b)x/2 − ab/2",
     en=[("respuestas", r"\M{y = \dfrac{a + b}{2}\,(x - a) + \dfrac{a^2}{2} = \dfrac{a + b}{2}\,x - \dfrac{ab}{2}}")])
V.confirmar("respuestas", "y", rw)
V.ok(sp.expand(rw - w + (x - a) * (x - b) / 2) == 0,
     "transferencia: recta − parábola = −(1/2)(x − a)(x − b)",
     en=[("respuestas", r"= -\dfrac{1}{2}(x - a)(x - b)}")])
S_w = sp.integrate(rw - w, (x, a, b))
V.ok(sp.expand((x - a) * (b - x) / 2 - (rw - w)) == 0 and sp.simplify(S_w - S_ab / 2) == 0 and sp.simplify(S_w - (b - a)**3 / 12) == 0,
     "transferencia: S = ∫ (1/2)(x − a)(b − x) dx = (1/2)(b − a)³/6 = (b − a)³/12, comprobado con la integral de SymPy",
     en=[("respuestas", r"\Ini{S}{= \int_a^b \dfrac{1}{2}(x - a)(b - x)\,dx}"), ("respuestas", r"\Sig{= \dfrac{1}{2} \cdot \dfrac{(b - a)^3}{6} = \dfrac{(b - a)^3}{12}}")])
V.ok(sp.simplify(S_w.subs(a, -1 / b) - (b + 1 / b)**3 / 12) == 0,
     "transferencia: S(b) = (1/12)(b + 1/b)³ al sustituir a = −1/b", en=[("respuestas", r"\Sig{= \dfrac{1}{12}\left(b + \dfrac{1}{b}\right)^3}")])
V.ok(sp.simplify(bp * (1 / bp)) == 1 and (1 / bp).is_positive,
     "transferencia: con b > 0, b y 1/b son positivos y su producto es 1", en=[("respuestas", r"\Ini[(3)]{b \cdot \dfrac{1}{b}}{= 1}")])
V.ok(sp.simplify(bp + 1 / bp - 2 - (bp - 1)**2 / bp) == 0 and ((bp - 1)**2 / bp).is_nonnegative and sp.solve(sp.Eq(b, 1 / b), b) == [-1, 1],
     "transferencia: b + 1/b − 2 = (b − 1)²/b ≥ 0 en b > 0; la igualdad b = 1/b da b = ±1, y con b > 0, b = 1",
     en=[("respuestas", r"\M{b + \dfrac{1}{b} \ge 2}, con igualdad")])
V.ok(R(2**3, 12) == R(2, 3) and sp.simplify(S_w.subs(a, -1 / b).subs(b, 1) - R(2, 3)) == 0,
     "transferencia: S ≥ 2³/12 = 2/3, y se alcanza en b = 1, con a = −1/b = −1",
     en=[("respuestas", r"S \ge \dfrac{2^3}{12} = \dfrac{2}{3}")])
pf = sp.Symbol("pf", positive=True)
V.ok(sp.simplify(rw.subs(a, -1 / b).subs(x, 0) - R(1, 2)) == 0 and sp.solve(sp.Eq(4 * pf, 2), pf) == [R(1, 2)],
     "transferencia: con ab = −1, PQ corta el eje y en 1/2; el foco de x² = 4py = 2y tiene p = 1/2, es decir, es (0, 1/2)",
     en=[("respuestas", r"el foco de $x^2 = 2y$")])
V.ok(w.subs(x, -1) == R(1, 2) and w.subs(x, 1) == R(1, 2) and sp.expand(rw.subs({a: -1, b: 1})) == R(1, 2),
     "transferencia: en b = 1, P(−1, 1/2) y Q(1, 1/2) están sobre la parábola y PQ es y = 1/2")
V.ok(distintas([-1 / b, (b + 1 / b)**3 / 12, R(2, 3), 1]) and sp.simplify(S_w - S_ab) != 0,
     "transferencia: ninguna casilla coincide con la clave del oficial")
V.ok(R(1, 6) * 2**3 == m_sol and sp.simplify(S_w - S_ab / 2) == 0 and R(1, 2) * m_sol == R(2, 3),
     "transferencia, «Si se obtuvo»: con (b − a)³/6 (sin el coeficiente 1/2) el mínimo sería (1/6)·2³ = 4/3, el doble de 2/3")



# ---------------------------------------------------------------------------------------------
# Comparación con la clave de los 125 oficiales (§4.5: ninguna práctica da la respuesta de un oficial)
# ---------------------------------------------------------------------------------------------
def _casillas_clave(id_):
    return [c.strip() for c in CSV[id_]["clave"].split(" | ") if c.strip()]


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide con los valores dados (misma cantidad de casillas, cualquier orden)."""
    res = []
    for id_ in CSV:
        partes = _casillas_clave(id_)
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
    """Oficiales cuya clave es de una sola casilla y vale este valor."""
    return [id_ for id_ in CSV if len(_casillas_clave(id_)) == 1 and V._coincide(valor, _casillas_clave(id_)[0])]


# =============================================================================================
# 7. Práctica combinada (CAL.AREA + CUA.DISC): recta y = mx + n y parábola y = x²; el discriminante da el área
# =============================================================================================
mc, nc = V.simbolos("mc nc")
Dp = sp.Symbol("Dp", positive=True)                       # discriminante m² + 4n, positivo
tq = sp.Symbol("tq", positive=True)
disc_c = sp.discriminant(x**2 - mc * x - nc, x)
V.ok(sp.expand(disc_c - (mc**2 + 4 * nc)) == 0
     and all(len(set(sp.Poly(x**2 - mv * x - nv, x).real_roots())) == (2 if mv**2 + 4 * nv > 0 else 1 if mv**2 + 4 * nv == 0 else 0)
             for mv in range(-4, 5) for nv in range(-6, 7)),
     "combinada (1): x² = mx + n ⇔ x² − mx − n = 0, de discriminante m² + 4n; en una malla de 117 pares (m, n) hay dos raíces distintas si y solo si m² + 4n > 0",
     en=[("respuestas:combinada", r"\M{x^2 - mx - n = 0}"),
         ("respuestas:combinada", r"\Delta = (-m)^2 - 4 \cdot 1 \cdot (-n) = m^2 + 4n > 0")])
a_c = (mc - sp.sqrt(Dp)) / 2                              # raíz menor
b_c = (mc + sp.sqrt(Dp)) / 2                              # raíz mayor
n_c = (Dp - mc**2) / 4                                    # n en función del discriminante
V.ok(sp.simplify(a_c + b_c - mc) == 0 and sp.simplify(a_c * b_c + n_c) == 0
     and sp.simplify((b_c - a_c)**2 - Dp) == 0 and sp.simplify(((a_c + b_c)**2 - 4 * a_c * b_c).subs(nc, n_c) - Dp) == 0
     and sp.simplify((b_c - a_c) - sp.sqrt(Dp)) == 0 and sp.simplify(Dp - (mc**2 + 4 * n_c)) == 0,
     "combinada (1): a + b = m, ab = −n, (b − a)² = (a + b)² − 4ab = m² + 4n y b − a = √(m² + 4n) para a < b",
     en=[("respuestas:combinada", r"Con $a + b = m$ y $ab = -n$"),
         ("respuestas:combinada", r"b - a = \sqrt{m^2 + 4n}")])
V.ok(sp.expand((mc * x + n_c - x**2) + (x - a_c) * (x - b_c)) == 0,
     "combinada (1): recta − parábola = −(x − a)(x − b)",
     en=("respuestas:combinada", r"La recta menos la parábola es $-(x - a)(x - b)$"))
S_c = sp.simplify(sp.integrate(mc * x + n_c - x**2, (x, a_c, b_c)))
V.ok(sp.simplify(S_c - Dp**R(3, 2) / 6) == 0 and sp.simplify(S_c - (b_c - a_c)**3 / 6) == 0
     and sp.simplify(S_c.subs(Dp, mc**2 + 4 * nc) - (mc**2 + 4 * nc)**R(3, 2) / 6) == 0,
     "combinada (1): S = ∫ (recta − parábola) = (b − a)³/6 = (m² + 4n)^{3/2}/6, comprobado con la integral de SymPy",
     en=("respuestas:combinada", r"S = \dfrac{(b - a)^3}{6} = \dfrac{(m^2 + 4n)^{3/2}}{6}"))
# (2) m = 2, S = 36
V.ok(sp.solve(sp.Eq((4 + 4 * nc)**R(3, 2) / 6, 36), nc) == [8] and R(36)**R(3, 2) == 216 and 6**3 == 216
     and sp.simplify((4 + 4 * nc).subs(nc, 8)) == 36,
     "combinada (2): con m = 2, (4 + 4n)^{3/2} = 216 = 6³ ⇔ 4 + 4n = 36 ⇔ n = 8",
     en=[("respuestas:combinada", r"(2) Con $m = 2$"),
         ("respuestas:combinada", r"4 + 4n = 6^2 = 36")])
V.ok(sp.factor(x**2 - 2 * x - 8) == (x - 4) * (x + 2) and sp.solve(x**2 - 2 * x - 8, x) == [-2, 4]
     and sp.integrate(2 * x + 8 - x**2, (x, -2, 4)) == 36 and (4 - (-2))**3 / 6 == 36,
     "combinada (2), comprobación: x² − 2x − 8 = (x − 4)(x + 2), a = −2, b = 4, S = 6³/6 = 36 (integral de SymPy)",
     en=("respuestas:combinada", r"Comprobación: $x^2 - 2x - 8"))
# (3) la recta por A(1, 5): n = 5 − m
mq = V.simbolos("mq")[0]
V.ok(sp.solve(sp.Eq(5, mq * 1 + nc), nc) == [5 - mq],
     "combinada (3): A(1, 5) está en y = mx + n ⇔ n = 5 − m",
     en=("respuestas:combinada", r"(3) $\mathrm{A}(1, 5)$ está en $l$"))
V.ok(sp.expand(mq**2 + 4 * (5 - mq) - (mq**2 - 4 * mq + 20)) == 0,
     "combinada (3): m² + 4(5 − m) = m² − 4m + 20",
     en=("respuestas:combinada", r"\Ini{m^2 + 4n}{= m^2 + 4(5 - m) = m^2 - 4m + 20}"))
V.ok(sp.expand((mq - 2)**2 + 16 - (mq**2 - 4 * mq + 20)) == 0 and 5 > 1**2
     and all((mv - 2)**2 + 16 >= 16 > 0 for mv in range(-30, 31)),
     "combinada (3): m² − 4m + 20 = (m − 2)² + 16 ≥ 16 > 0 para todo m, y A(1, 5) queda sobre la parábola (5 > 1²)",
     en=("respuestas:combinada", r"Como $(m - 2)^2 + 16 \ge 16 > 0$"))
S_m = ((mq - 2)**2 + 16)**R(3, 2) / 6
V.ok(sp.simplify(S_m - (mq**2 + 4 * (5 - mq))**R(3, 2) / 6) == 0 and R(16)**R(3, 2) / 6 == R(32, 3) and 16**R(3, 2) == 64
     and sp.solve(sp.diff(S_m, mq), mq) == [2] and S_m.subs(mq, 2) == R(32, 3)
     and all(S_m.subs(mq, mv) > R(32, 3) for mv in [R(-4), -1, 0, 1, R(19, 10), R(21, 10), 3, 8]),
     "combinada (3): S(m) = [(m − 2)² + 16]^{3/2}/6 ≥ 16^{3/2}/6 = 64/6 = 32/3, con mínimo único en m = 2 (derivada de SymPy y malla)",
     en=("respuestas:combinada", r"\bigl[(m - 2)^2 + 16\bigr]^{3/2}"))
V.ok(sp.solve(sp.Eq((mq - 2)**2, 0), mq) == [2] and (5 - mq).subs(mq, 2) == 3 and S_m.subs(mq, 2) == R(32, 3),
     "combinada (3): la igualdad exige (m − 2)² = 0, es decir, m = 2 con n = 3; el mínimo es 32/3",
     en=("respuestas:combinada", r"Hay igualdad si y solo si $(m - 2)^2 = 0$"))
V.ok(sp.factor(x**2 - 2 * x - 3) == (x - 3) * (x + 1) and sp.solve(x**2 - 2 * x - 3, x) == [-1, 3]
     and sp.integrate(2 * x + 3 - x**2, (x, -1, 3)) == R(32, 3) and R(4**3, 6) == R(32, 3)
     and R(-1 + 3, 2) == 1 and (2 * x + 3).subs(x, 1) == 5,
     "combinada (3), comprobación: x² − 2x − 3 = (x − 3)(x + 1), S = 4³/6 = 32/3 (integral de SymPy), (a + b)/2 = 1 y A(1, 5) ∈ l",
     en=("respuestas:combinada", r"Comprobación: $x^2 - 2x - 3"))
# «Si se obtuvo m = 0»: la horizontal y = 5 no es la de menor área
V.ok(S_m.subs(mq, 0) == 20 * sp.sqrt(5) / 3 and sp.simplify(S_m.subs(mq, 0)**2 - R(2000, 9)) == 0
     and 14.9 < float(S_m.subs(mq, 0)) < 14.92 and S_m.subs(mq, 0) > R(32, 3) and 10.6 < float(R(32, 3)) < 10.7,
     "combinada, «Si se obtuvo m = 0»: con la recta y = 5 el área es 20^{3/2}/6 = 20√5/3 ≈ 14.9 > 32/3 ≈ 10.7")
# Respuesta única y distinta de la clave de todo oficial
V.ok(oficiales_con_clave([R(8), R(2), R(32, 3)]) == [] and oficiales_con_casilla(R(32, 3)) == []
     and oficiales_con_clave([R(8), R(2)]) == [],
     "combinada: su respuesta (m² + 4n > 0 y S = (m² + 4n)^{3/2}/6; n = 8; m = 2 con mínimo 32/3) no es la clave de ningún oficial")
V.fin()
