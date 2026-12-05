"""Verificación de MEXT 2017 · Sección 1 · Pregunta 4 (B2017-1-4).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la clave y la confirmación independiente de cada resultado declarado;
  2. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (ecuaciones con parámetro,
     ángulos, equivalencias), cada una con en=(archivo, fragmento);
  3. la Discusión (parametrización racional, ángulo inscrito, método directo y factorización) y la Trampa;
  4. las tres prácticas, sus soluciones y que ninguna dé la clave de un oficial;
  5. las coordenadas de la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
RAIZ = Path(__file__).resolve().parents[3]
x, y, t, k, n, th = V.simbolos("x y t k n th")
fil = {f["id"]: f for f in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
Rat = sp.Rational


def coefs(num, var):
    """Coeficientes (término independiente, de var, de var²) de un polinomio de grado ≤ 2."""
    P = sp.Poly(sp.expand(num), var)
    return [P.coeff_monomial(var**i) for i in range(3)]


def otra_raiz(ec, conocida):
    """La raíz de ec (en x) distinta de la conocida."""
    otras = [r for r in sp.solve(ec, x) if sp.simplify(r - conocida) != 0]
    assert len(otras) == 1, (ec, otras)
    return sp.simplify(otras[0])


def coincide_con_oficial(valores):
    """Ids de los oficiales (distintos de este) cuya clave coincide con la lista de valores, en cualquier orden."""
    hits = []
    for f in fil.values():
        if f["id"] == "B2017-1-4":
            continue
        oficial = [s.strip() for s in f["clave"].split(" | ")]
        if len(oficial) != len(valores) or len(valores) > 6:
            continue
        if any(all(V._coincide(v, o) for v, o in zip(perm, oficial)) for perm in itertools.permutations(valores)):
            hits.append(f["id"])
    return hits


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
P0, T0 = (-1, 0), (0, t)
recta = t * (x + 1)
V.ok(recta.subs(x, P0[0]) == P0[1] and recta.subs(x, 0) == T0[1] and sp.diff(recta, x) == (T0[1] - P0[1]) / (T0[0] - P0[0]),
     "la recta y = t(x + 1) pasa por (−1, 0) y (0, t) y su pendiente es (t − 0)/(0 − (−1)) = t",
     en=("solucion", r"\M{y = t(x + 1)}"))
ec = sp.expand(x**2 + recta**2 - 1)
V.ok(sp.expand(x**2 + t**2 * (x + 1)**2 - 1 - ec) == 0 and sp.expand(sp.expand((x + 1)**2 * t**2) - recta**2) == 0,
     "sustituir y = t(x + 1) en x² + y² = 1 da x² + t²(x + 1)² = 1",
     en=("solucion", r"\M{x^2 + t^2(x + 1)^2 = 1}"))
V.ok(sp.expand(ec - ((1 + t**2) * x**2 + 2 * t**2 * x + t**2 - 1)) == 0 and sp.simplify(1 + t**2).is_positive,
     "x² + t²(x + 1)² − 1 = (1 + t²)x² + 2t²x + t² − 1, de segundo grado con coeficiente principal 1 + t² > 0",
     en=("solucion", r"Desarrollando y agrupando"))
V.ok(ec.subs(x, -1) == 0 and sp.expand((1 + t**2) - 2 * t**2 + t**2 - 1) == 0,
     "x = −1 es raíz de la ecuación de intersección",
     en=("solucion", r"$x = -1$ es raíz: $(1 + t^2) - 2t^2 + t^2 - 1 = 0$"))
a_sol = otra_raiz(ec, -1)
b_sol = sp.simplify(t * (a_sol + 1))
V.confirmar("solucion", "a", a_sol)
V.confirmar("solucion", "b", b_sol)
V.ok(sp.simplify(a_sol - (1 - t**2) / (1 + t**2)) == 0
     and sp.simplify(sp.Mul(-1, a_sol) - (t**2 - 1) / (1 + t**2)) == 0
     and sp.simplify((-1 + a_sol) - (-2 * t**2 / (1 + t**2))) == 0,
     "la otra raíz es (1 − t²)/(1 + t²): por el producto, (−1)a = (t² − 1)/(1 + t²); por la suma, −1 + a = −2t²/(1 + t²)",
     en=[("solucion", r"\M{(-1)\,a = \dfrac{t^2 - 1}{1 + t^2}, \qquad a = \dfrac{1 - t^2}{1 + t^2}}"),
         ("solucion", r"Con la suma de raíces: $(-1) + a")])
V.ok(sp.simplify(a_sol + 1 - 2 / (1 + t**2)) == 0 and sp.simplify(2 / (1 + t**2)).is_positive
     and sp.simplify(sp.Abs(t) / sp.sqrt(1 + t**2) - sp.sqrt(t**2 / (1 + t**2))) == 0
     and sp.simplify(t**2 / (1 + t**2) - (1 - 1 / (1 + t**2))) == 0 and sp.simplify(1 / (1 + t**2)).is_positive,
     "a + 1 = 2/(1 + t²) > 0 (así a ≠ −1) y d² = t²/(1 + t²) = 1 − 1/(1 + t²) < 1 = r²: dos puntos distintos para todo t",
     en=("solucion", r"La otra raíz nunca es $-1$"))
num = sp.expand(a_sol * (1 + t**2))
V.ok(coefs(num, t) == [1, 0, -1], "numerador 1 − t² = 1 + 0·t + (−1)t²: coeficientes 1, 0, −1",
     en=("solucion", r"Numerador: $1 - t^2 = 1 + 0\cdot t + (-1)\,t^2$"))
V.clave(coefs(num, t))
V.ok(sp.simplify(b_sol - 2 * t / (1 + t**2)) == 0 and sp.simplify(a_sol**2 + b_sol**2 - 1) == 0
     and sp.simplify(sp.expand((1 - t**2)**2 + 4 * t**2) - (1 + t**2)**2) == 0,
     "b = t(a + 1) = 2t/(1 + t²) y a² + b² = ((1 − t²)² + 4t²)/(1 + t²)² = 1",
     en=("solucion", r"Ordenada: $b = t(a + 1) = \dfrac{2t}{1 + t^2}$"))

# Figura de la solución (figuras/solucion.tex): t = 1/3 → Q(4/5, 3/5); ventana x ∈ [−1.3, 1.35], y ∈ [−1.25, 1.3]
fig = (Path(__file__).parent / "figuras" / "solucion.tex").read_text(encoding="utf-8").replace(" ", "")
tf = Rat(1, 3)
Qf = (a_sol.subs(t, tf), b_sol.subs(t, tf))
V.ok(Qf == (Rat(4, 5), Rat(3, 5)) and "(0.8,0.6)" in fig and "(0.8,0)" in fig,
     "figura y pie: con t = 1/3, Q = (4/5, 3/5) = (0.8, 0.6), con abscisa a = 0.8")
V.ok(Qf[0]**2 + Qf[1]**2 == 1 and recta.subs({t: tf, x: -1}) == 0 and recta.subs({t: tf, x: 0}) == Rat(1, 3)
     and "(0,0.3333)" in fig and "(-1,0)" in fig,
     "figura: P(−1, 0), T(0, 1/3) y Q están sobre la recta y = (x + 1)/3, con Q sobre la circunferencia unidad")
V.ok(all(abs(yv - (xv + 1) / 3) < 1e-4 for xv, yv in ((-1.2, -0.0667), (1.2, 0.7333), (0, 0.3333), (0.8, 0.6)))
     and "(-1.2,-0.0667)--(1.2,0.7333)" in fig,
     "figura: la recta dibujada es y = (x + 1)/3, de x = −1.2 a x = 1.2")
V.ok(all(-1.3 <= xv <= 1.35 and -1.25 <= yv <= 1.3 for xv, yv in ((-1.2, -0.0667), (1.2, 0.7333), (-1, 0), (0, 0.3333), (0.8, 0.6), (-1, 0), (1, 0), (0, 1), (0, -1))),
     "figura: la recta, los puntos y la circunferencia caben en la ventana")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
aa_, bb_ = sp.symbols("aa_ bb_", real=True)
t_inv = bb_ / (aa_ + 1)
ok_inv = all(sp.simplify(((1 - t_inv**2) / (1 + t_inv**2)).subs(bb_, sg * sp.sqrt(1 - aa_**2)) - aa_) == 0
             and sp.simplify((2 * t_inv / (1 + t_inv**2)).subs(bb_, sg * sp.sqrt(1 - aa_**2)) - sg * sp.sqrt(1 - aa_**2)) == 0
             for sg in (1, -1))
V.ok(ok_inv, "cada punto (a, b) de la circunferencia con a ≠ −1 se obtiene con t = b/(a + 1): la fórmula devuelve (a, b)")
V.ok(sp.solve(sp.Eq((-1)**2 + y**2, 1), y) == [0] and sp.discriminant(sp.expand((-1)**2 + y**2 - 1), y) == 0,
     "la recta x = −1 corta la circunferencia unidad solo en (−1, 0) (raíz doble y = 0): es tangente y no tiene pendiente")
a_gen = (k**2 - n**2) / (k**2 + n**2)
b_gen = 2 * n * k / (k**2 + n**2)
V.confirmar("solucion", "a", a_gen)
V.confirmar("solucion", "b", b_gen)
V.ok(sp.simplify(a_sol.subs(t, n / k) - a_gen) == 0 and sp.simplify(b_sol.subs(t, n / k) - b_gen) == 0
     and sp.simplify(((1 - n**2 / k**2) / (1 + n**2 / k**2)) - a_gen) == 0,
     "con t = n/k: a = (k² − n²)/(k² + n²) y b = 2nk/(k² + n²)",
     en=("solucion", r"\M{a = \dfrac{k^2 - n^2}{k^2 + n^2}, \qquad b = \dfrac{2nk}{k^2 + n^2}}"))
V.ok(sp.expand((k**2 - n**2)**2 + (2 * n * k)**2 - (k**2 + n**2)**2) == 0,
     "(k² − n²)² + (2nk)² = (k² + n²)²",
     en=("solucion", r"$(k^2 - n^2)^2 + (2nk)^2 = (k^2 + n^2)^2$"))
V.ok((a_sol.subs(t, Rat(1, 3)), b_sol.subs(t, Rat(1, 3))) == (Rat(4, 5), Rat(3, 5))
     and (a_sol.subs(t, Rat(2, 3)), b_sol.subs(t, Rat(2, 3))) == (Rat(5, 13), Rat(12, 13))
     and 4**2 + 3**2 == 5**2 and 5**2 + 12**2 == 13**2,
     "t = 1/3 → (4/5, 3/5) y t = 2/3 → (5/13, 12/13): ternas (4, 3, 5) y (5, 12, 13)",
     en=("solucion", r"$t = \dfrac{1}{3}$: $\mathrm{Q}\left(\dfrac{4}{5}, \dfrac{3}{5}\right)$"))
R = sp.Symbol("R", positive=True)
ecR = sp.expand(x**2 + (t * (x + R))**2 - R**2)
V.ok(ecR.subs(x, -R) == 0 and sp.simplify(otra_raiz(ecR, -R) - R * (1 - t**2) / (1 + t**2)) == 0,
     "circunferencia de radio R y recta de pendiente t por (−R, 0): la otra abscisa es a = R(1 − t²)/(1 + t²)")


# 2.2 La matemática detrás: ángulo inscrito y t = tan(θ/2)
def ang(p1, o, p2):
    ux, uy, vx, vy = p1[0] - o[0], p1[1] - o[1], p2[0] - o[0], p2[1] - o[1]
    return math.atan2(abs(ux * vy - uy * vx), ux * vx + uy * vy)


thetas = [-math.pi + 0.05 + i * (2 * math.pi - 0.1) / 40 for i in range(41)]
thetas = [h for h in thetas if abs(h) > 1e-9]
Pp, Pq, O_ = (-1.0, 0.0), (1.0, 0.0), (0.0, 0.0)
ok_central = all(abs(ang(Pq, O_, (math.cos(h), math.sin(h))) - abs(h)) < 1e-9 for h in thetas)
ok_inscrito = all(abs(ang(Pq, Pp, (math.cos(h), math.sin(h))) - abs(h) / 2) < 1e-9 for h in thetas)
ok_pend = all(abs(math.sin(h) / (math.cos(h) + 1) - math.tan(h / 2)) < 1e-9 for h in thetas)
V.ok(ok_central and ok_inscrito and ok_pend,
     "para Q = (cos θ, sin θ), −π < θ < π: ∠P'OQ = |θ|, ∠P'PQ = |θ|/2 y pendiente de PQ = tan(θ/2)",
     en=[("solucion", r"$\angle\mathrm{P}'\mathrm{O}\mathrm{Q} = \lvert\theta\rvert$"),
         ("solucion", r"$\angle\mathrm{P}'\mathrm{P}\mathrm{Q} = \lvert\theta\rvert/2$"),
         ("solucion", r"la recta $\mathrm{PQ}$ tiene inclinación")])
V.ok(sp.simplify(sp.cos(th) - (1 - sp.tan(th / 2)**2) / (1 + sp.tan(th / 2)**2)) == 0
     and sp.simplify(sp.sin(th) - 2 * sp.tan(th / 2) / (1 + sp.tan(th / 2)**2)) == 0
     and sp.tan(sp.pi / 4) == 1 and (sp.cos(sp.pi / 2), sp.sin(sp.pi / 2)) == (0, 1)
     and (sp.simplify(a_sol.subs(t, 1)), sp.simplify(b_sol.subs(t, 1))) == (0, 1),
     "cos θ = (1 − tan²(θ/2))/(1 + tan²(θ/2)) y sin θ = 2tan(θ/2)/(1 + tan²(θ/2)); con θ = π/2, t = 1 y Q = (0, 1) también por la Solución",
     en=[("solucion", r"\M{a = \cos\theta"), ("solucion", r"\M{b = \sin\theta")])
# Cita B2019-1-2: la bisectriz de ∠AOB, con A(3, 0) y B(3, 4), tiene pendiente tan(θ/2) = sen θ/(1 + cos θ) = 1/2 (clave)
th19 = sp.atan2(4, 3)
V.ok(abs(float(sp.tan(th19 / 2)) - 0.5) < 1e-12 and Rat(4, 5) / (1 + Rat(3, 5)) == Rat(1, 2)
     and fil["B2019-1-2"]["clave"].replace(" ", "") == r"\dfrac{1}{2}" and "angle bisector" in fil["B2019-1-2"]["enunciado"],
     "cita B2019-1-2: la pendiente de la bisectriz de ∠AOB es tan(∠AOB/2) (coincide con su clave oficial; el texto no escribe el valor)")


# 2.3 Método directo
def segundo_punto(tv):
    ecu = sp.expand(x**2 + (tv * (x + 1))**2 - 1)
    xs = otra_raiz(ecu, -1)
    return (xs, sp.simplify(tv * (xs + 1)))


p0, p1, pm1 = segundo_punto(sp.Integer(0)), segundo_punto(sp.Integer(1)), segundo_punto(sp.Integer(-1))
V.ok(p0 == (1, 0) and p1 == (0, 1) and pm1 == (0, -1),
     "t = 0 → segundo punto (1, 0); t = 1 → (0, 1); t = −1 → (0, −1)",
     en=[("solucion", r"$t = 0$: la recta es $y = 0$"), ("solucion", r"$t = 1$: $y = x + 1$"),
         ("solucion", r"$t = -1$: $y = -x - 1$")])
c1, c2, c3 = sp.symbols("c1 c2 c3")
forma = (c1 + c2 * t + c3 * t**2) / (1 + t**2)
sist = sp.solve([forma.subs(t, 0) - p0[0], forma.subs(t, 1) - p1[0], forma.subs(t, -1) - pm1[0]], [c1, c2, c3], dict=True)
V.ok(sist == [{c1: 1, c2: 0, c3: -1}]
     and sp.solve([c2 + c3 + 1, -c2 + c3 + 1], [c2, c3], dict=True) == [{c2: 0, c3: -1}],
     "tres casos: ① = 1; ② + ③ = −1 y −② + ③ = −1 ⇒ ② = 0, ③ = −1 (solución única)",
     en=("solucion", r"$\cnum{3} = -1$ y $\cnum{2} = 0$"))
V.ok(sp.expand(x**2 - 1 + t**2 * (x + 1)**2 - ec) == 0
     and sp.expand((x + 1) * (x - 1) + t**2 * (x + 1)**2 - ec) == 0
     and sp.expand((x + 1) * ((1 + t**2) * x + t**2 - 1) - ec) == 0,
     "la diferencia de cuadrados revela el factor x + 1 sin expandir antes",
     en=[("solucion", r"\M{x^2 - 1 + t^2(x + 1)^2}"), ("solucion", r"\SigA{= (x + 1)(x - 1)"),
         ("solucion", r"\SigA{= (x + 1)\bigl[")])
V.ok(sp.solve((1 + t**2) * x + t**2 - 1, x) == [(1 - t**2) / (1 + t**2)],
     "(1 + t²)x + t² − 1 = 0 ⇔ x = (1 − t²)/(1 + t²)",
     en=("solucion", r"\M{(1 + t^2)\,x + t^2 - 1 = 0 \iff"))

# 2.4 Trampa
prod = (t**2 - 1) / (1 + t**2)
V.ok(sp.simplify(prod + a_sol) == 0 and coefs(sp.expand(prod * (1 + t**2)), t) == [-1, 0, 1]
     and sp.simplify(prod.subs(t, 0)) == -1 and a_sol.subs(t, 0) == 1 and p0[0] == 1,
     "Trampa: (t² − 1)/(1 + t²) = −a y daría ① −1, ② 0, ③ 1; con t = 0 da −1 (abscisa de P), mientras que la recta y = 0 corta en (1, 0)")

# =============================================================================================
# 3. Prácticas y sus soluciones
# =============================================================================================
# --- Gemela: x² + y² = 4, P(−2, 0), T(0, t)
rec_g = t / 2 * (x + 2)
ecg = sp.expand(x**2 + rec_g**2 - 4)
V.ok(rec_g.subs(x, -2) == 0 and rec_g.subs(x, 0) == t and sp.diff(rec_g, x) == t / 2
     and sp.expand(4 * ecg - ((4 + t**2) * x**2 + 4 * t**2 * x + 4 * t**2 - 16)) == 0,
     "gemela: la recta por (−2, 0) y (0, t) es y = (t/2)(x + 2); sustituida y multiplicada por 4: (4 + t²)x² + 4t²x + 4t² − 16 = 0",
     en=[("respuestas", r"\M{y = \dfrac{t}{2}\,(x + 2)}"), ("respuestas", r"\M{x^2 + \dfrac{t^2}{4}\,(x + 2)^2 = 4}"),
         ("respuestas", r"\M{(4 + t^2)\,x^2 + 4t^2\,x + 4t^2 - 16 = 0}")])
V.ok(sp.expand(4 * (4 + t**2) - 8 * t**2 + 4 * t**2 - 16) == 0 and (4 * ecg).subs(x, -2) == 0,
     "gemela: x = −2 es raíz",
     en=("respuestas", r"$x = -2$ es raíz: $4(4 + t^2) - 8t^2 + 4t^2 - 16 = 0$"))
a_g = otra_raiz(ecg, -2)
V.confirmar("respuestas", "a", a_g)
V.ok(sp.simplify(a_g - (8 - 2 * t**2) / (4 + t**2)) == 0 and sp.simplify((-2) * a_g - (4 * t**2 - 16) / (4 + t**2)) == 0
     and coefs(sp.expand(a_g * (4 + t**2)), t) == [8, 0, -2],
     "gemela: (−2)a = (4t² − 16)/(4 + t²), a = (8 − 2t²)/(4 + t²) y numerador 8 + 0·t − 2t²",
     en=[("respuestas", r"\M{(-2)\,a = \dfrac{4t^2 - 16}{4 + t^2}"),
         ("respuestas", r"Numerador: $8 - 2t^2 = 8 + 0\cdot t + (-2)\,t^2$")])
V.ok(a_g.subs(t, 0) == 2 and ecg.subs({t: 0, x: 2}) == 0,
     "gemela: con t = 0 la recta y = 0 corta de nuevo en (2, 0) y a = 8/4 = 2",
     en=("respuestas", r"Comprobación con $t = 0$: $a = \dfrac{8}{4} = 2$"))
V.ok(coincide_con_oficial([8, 0, -2]) == [], "gemela: la respuesta ① 8, ② 0, ③ −2 no coincide con la clave de ningún oficial")
prod_g = (4 * t**2 - 16) / (4 + t**2)
V.ok(coefs(sp.expand(prod_g * (4 + t**2)), t) == [-16, 0, 4] and prod_g.subs(t, 0) == -4 and abs(prod_g.subs(t, 0)) > 2
     and sp.simplify(prod_g + 2 * a_g) == 0,
     "gemela, «Si se obtuvo»: el producto (4t² − 16)/(4 + t²) = (−2)a daría −16, 0, 4; con t = 0 sale a = −4, fuera de la circunferencia de radio 2")

# --- Variación: x² + y² = 25, ℓ_k: y = 3x/4 + k
ecv = sp.expand((x**2 + (Rat(3, 4) * x + k)**2 - 25) * 16)
V.ok(sp.expand(ecv / 16 - (x**2 + (Rat(3, 4) * x + k)**2 - 25)) == 0 and sp.expand(ecv - (25 * x**2 + 24 * k * x + 16 * k**2 - 400)) == 0,
     "variación: x² + (3x/4 + k)² = 25 ⇔ 25x² + 24kx + 16k² − 400 = 0 (multiplicando por 16)",
     en=[("respuestas", r"{x^2 + \left(\dfrac{3}{4}x + k\right)^2}{= 25}"), ("respuestas", r"\M{25x^2 + 24k\,x + 16k^2 - 400 = 0}")])
D4v = sp.expand((12 * k)**2 - 25 * (16 * k**2 - 400))
V.ok(sp.expand(D4v - (10000 - 256 * k**2)) == 0 and sp.expand(sp.discriminant(ecv, x) / 4 - D4v) == 0,
     "variación: D/4 = (12k)² − 25(16k² − 400) = 10000 − 256k²",
     en=("respuestas", r"\M{\dfrac{D}{4} = (12k)^2 - 25\,(16k^2 - 400) = 10000 - 256k^2}"))
V.ok(sorted(sp.solve(10000 - 256 * k**2, k)) == [-Rat(25, 4), Rat(25, 4)] and sp.expand(10000 - 256 * k**2 - 256 * (Rat(625, 16) - k**2)) == 0,
     "variación: 10000 − 256k² = 0 ⇔ k² = 625/16 ⇔ k = ±25/4",
     en=("respuestas", r"\M{10000 - 256k^2 = 0 \iff k^2 = \dfrac{625}{16} \iff"))
V.ok(sp.simplify(sp.sqrt(1 + Rat(9, 16)) - Rat(5, 4)) == 0 and sp.simplify(Rat(25, 4) / Rat(5, 4) - 5) == 0
     and sp.simplify(4 * Rat(25, 4) / 5 - 5) == 0,
     "variación: d = |k|/√(1 + 9/16) = 4|k|/5, que vale 5 = r para |k| = 25/4",
     en=[("respuestas", r"Comprobación con $d$:"), ("respuestas", r"Con $\lvert k \rvert = \dfrac{25}{4}$ resulta $d = 5 = r$")])
pts_t = {}
for kv in (Rat(25, 4), -Rat(25, 4)):
    xd = sp.solve(sp.expand(ecv.subs(k, kv)), x)          # raíz doble: una sola solución
    pts_t[kv] = (xd[0], Rat(3, 4) * xd[0] + kv)
V.ok(pts_t == {Rat(25, 4): (-3, 4), -Rat(25, 4): (3, -4)}
     and sp.simplify(-24 * k / (2 * 25) + 12 * k / 25) == 0
     and (-3)**2 + 4**2 == 25 and 3**2 + (-4)**2 == 25,
     "variación: raíz doble x = −24k/50 = −12k/25 (−3 y 3) y puntos de tangencia (−3, 4) y (3, −4), sobre la circunferencia",
     en=[("respuestas", r"Raíz doble: $x = -\dfrac{24k}{2 \cdot 25}"), ("respuestas", r"$k = \dfrac{25}{4}$: $x = -3$"),
         ("respuestas", r"$k = -\dfrac{25}{4}$: $x = 3$")])
ec5 = sp.expand(ecv.subs(k, 5))
V.ok(sp.expand(ec5 - (25 * x**2 + 120 * x)) == 0 and sp.expand(25 * x**2 + 120 * x - 5 * x * (5 * x + 24)) == 0,
     "variación: con k = 5, 25x² + 120x = 5x(5x + 24)",
     en=[("respuestas", r"\Ini[(2)]{25x^2 + 120x + 16 \cdot 25 - 400}"), ("respuestas", r"\Sig{= 5x\,(5x + 24)}")])
pa5 = (sp.Integer(0), sp.Integer(5))
pb5 = (Rat(-24, 5), Rat(3, 4) * Rat(-24, 5) + 5)
V.ok(sorted(sp.solve(ec5, x)) == [Rat(-24, 5), 0] and pb5[1] == Rat(7, 5)
     and pa5[0]**2 + pa5[1]**2 == 25 and pb5[0]**2 + pb5[1]**2 == 25,
     "variación: puntos (0, 5) y (−24/5, 7/5), ambos sobre la circunferencia",
     en=("respuestas", r"$x = 0$ o $x = -\dfrac{24}{5}$"))
V.ok(0 + Rat(-24, 5) == -24 * 5 / sp.Integer(25) and sp.solve(ec5, x)[0] + sp.solve(ec5, x)[1] == -24 * 5 / sp.Integer(25),
     "variación: x₁ + x₂ = −24k/25 = −24/5 con k = 5, y x₁ = 0",
     en=("respuestas", r"Comprobación con la suma: $0 + x_2 = -\dfrac{24k}{25}"))
cuerda = sp.sqrt((pa5[0] - pb5[0])**2 + (pa5[1] - pb5[1])**2)
V.ok(sp.simplify(cuerda - 6) == 0 and sp.simplify(sp.sqrt(Rat(24, 5)**2 + Rat(18, 5)**2) - Rat(6, 5) * sp.sqrt(25)) == 0
     and 5 - pb5[1] == Rat(18, 5),
     "variación: cuerda = √((24/5)² + (18/5)²) = (6/5)√25 = 6",
     en=("respuestas", r"\M{\text{cuerda} = \sqrt{\left(\dfrac{24}{5}\right)^2"))
d5 = sp.Abs(5) / sp.sqrt(1 + Rat(9, 16))
V.ok(sp.simplify(d5 - 4) == 0 and 2 * sp.sqrt(25 - 16) == 6 and sp.simplify(cuerda - 2 * sp.sqrt(25 - d5**2)) == 0,
     "variación: d = 5/(5/4) = 4 y 2√(25 − 16) = 6 es la longitud de la cuerda",
     en=("respuestas", r"Comprobación: $d = \dfrac{4 \cdot 5}{5} = 4$"))
V.ok(sp.simplify(sp.sqrt(1 + Rat(9, 16))) == Rat(5, 4) and sp.discriminant(ec5, x) > 0 and d5 < 5 and sp.Abs(5) == 5,
     "variación, «Si se obtuvo k = ±5»: con d = |k| = 5 = r se creería tangente, pero con k = 5 la recta es secante (D > 0, d = 4 < 5)")
V.ok(coincide_con_oficial([Rat(25, 4), -Rat(25, 4)]) == [] and coincide_con_oficial([Rat(25, 4), -Rat(25, 4), 6]) == [],
     "variación: sus respuestas (k = ±25/4; cuerda 6) no coinciden con la clave de ningún oficial")

# --- Transferencia: x² − y² = 1, A(−1, 0)
ech = sp.expand(x**2 - (t * (x + 1))**2 - 1)
V.ok(sp.expand(ech - ((1 - t**2) * x**2 - 2 * t**2 * x - t**2 - 1)) == 0,
     "transferencia: x² − t²(x + 1)² = 1 ⇔ (1 − t²)x² − 2t²x − t² − 1 = 0",
     en=[("respuestas", r"{x^2 - t^2(x + 1)^2}{= 1}"), ("respuestas", r"\M{(1 - t^2)\,x^2 - 2t^2\,x - t^2 - 1 = 0}")])
V.ok(ech.subs(x, -1) == 0 and sp.expand((1 - t**2) + 2 * t**2 - t**2 - 1) == 0,
     "transferencia: x = −1 es raíz", en=("respuestas", r"$x = -1$ es raíz: $(1 - t^2) + 2t^2 - t^2 - 1 = 0$"))
a_h = otra_raiz(ech, -1)
b_h = sp.simplify(t * (a_h + 1))
V.confirmar("respuestas", "a", a_h)
V.confirmar("respuestas", "b", b_h)
V.ok(sp.simplify(a_h - (1 + t**2) / (1 - t**2)) == 0 and sp.simplify(b_h - 2 * t / (1 - t**2)) == 0
     and sp.simplify(sp.Mul(-1, a_h) - (-t**2 - 1) / (1 - t**2)) == 0
     and sp.simplify((1 + t**2) + (1 - t**2) - 2) == 0,
     "transferencia: (−1)a = (−t² − 1)/(1 − t²), a = (1 + t²)/(1 − t²) y b = t(a + 1) = 2t/(1 − t²)",
     en=[("respuestas", r"\M{(-1)\,a = \dfrac{-t^2 - 1}{1 - t^2}"),
         ("respuestas", r"$b = t(a + 1) = t\,\dfrac{(1 + t^2) + (1 - t^2)}{1 - t^2}")])
V.ok(sp.simplify(a_h**2 - b_h**2 - 1) == 0 and sp.simplify(sp.expand((1 + t**2)**2 - 4 * t**2) - (1 - t**2)**2) == 0,
     "transferencia: a² − b² = ((1 + t²)² − 4t²)/(1 − t²)² = 1",
     en=("respuestas", r"\M{a^2 - b^2 = \dfrac{(1 + t^2)^2 - 4t^2}{(1 - t^2)^2}"))
sol_t = sp.solve(sp.Eq(a_h, Rat(13, 12)), t)
V.ok(sp.expand(12 * (1 + t**2) - 13 * (1 - t**2) - (25 * t**2 - 1)) == 0 and sorted(sol_t) == [-Rat(1, 5), Rat(1, 5)]
     and sorted(sp.solve(25 * t**2 - 1, t)) == sorted(sol_t),
     "transferencia: a = 13/12 ⇔ 12 + 12t² = 13 − 13t² ⇔ 25t² = 1 ⇔ t = ±1/5; con t > 0, t = 1/5",
     en=[("respuestas", r"{= \dfrac{13}{12} \iff 12 + 12t^2 = 13 - 13t^2}"), ("respuestas", r"\M{25t^2 = 1 \iff t^2 = \dfrac{1}{25}}")])
Qh = (a_h.subs(t, Rat(1, 5)), b_h.subs(t, Rat(1, 5)))
V.ok(Qh == (Rat(13, 12), Rat(5, 12)) and Qh[0]**2 - Qh[1]**2 == 1 and Rat(2, 5) / Rat(24, 25) == Rat(5, 12)
     and Rat(169, 144) - Rat(25, 144) == 1,
     "transferencia: t = 1/5 → Q(13/12, 5/12), sobre la hipérbola (169/144 − 25/144 = 1)",
     en=("respuestas", r"$b = \dfrac{2 \cdot \frac{1}{5}}{1 - \frac{1}{25}} = \dfrac{5}{12}$"))
V.ok(all(sp.degree(sp.expand(ech.subs(t, tv)), x) == 1 and sp.solve(sp.expand(ech.subs(t, tv)), x) == [-1] for tv in (1, -1))
     and all(sp.degree(sp.expand(x**2 + (tv * (x + 1))**2 - 1), x) == 2 for tv in (1, -1, 0, 3)),
     "transferencia: con t = ±1 la ecuación de intersección es de primer grado y su única raíz es −1; con la circunferencia siempre es de segundo grado")
V.ok(a_h.subs(t, 0) == 1 and sp.simplify(sp.Mul(-1, a_h) - (1 + t**2) / (t**2 - 1)) == 0
     and ((1 + t**2) / (t**2 - 1)).subs(t, 0) == -1 and ech.subs({t: 0, x: 1}) == 0,
     "transferencia, «Si se obtuvo»: (1 + t²)/(t² − 1) = (−1)a es el producto de las raíces; con t = 0 daría −1 (el propio A), cuando la recta y = 0 corta en (1, 0)")
V.ok(coincide_con_oficial([Rat(13, 12), Rat(5, 12)]) == [] and coincide_con_oficial([Rat(1, 5), Rat(13, 12), Rat(5, 12)]) == []
     and coincide_con_oficial([Rat(1, 5)]) == [],
     "transferencia: (t, a, b) = (1/5, 13/12, 5/12) y el par (13/12, 5/12) no coinciden con la clave de ningún oficial")

# Combinada: ángulo doble y segunda raíz de la intersección.
phi_am = sp.symbols("phi_am", real=True)
m_am = sp.symbols("m_am", real=True)
theta_am = 3 * sp.pi / 4
t_am = sp.radsimp(sp.sin(theta_am) / (1 + sp.cos(theta_am)))
ecu_am = sp.expand(x**2 + (m_am * (x + 1))**2 - 1)
otra_am = sp.factor(-ecu_am.subs(x, 0) / ecu_am.coeff(x, 2))
V.ok(sp.trigsimp(sp.sin(2 * phi_am) - 2 * sp.sin(phi_am) * sp.cos(phi_am)) == 0
     and sp.trigsimp(1 + sp.cos(2 * phi_am) - 2 * sp.cos(phi_am)**2) == 0
     and t_am == 1 + sp.sqrt(2),
     "ángulo doble da la tangente del semiángulo; para 3π/4 es 1 + √2",
     en=[("respuestas:combinada", r"\M{t=\dfrac{\sin\theta}"), ("respuestas:combinada", "Con $\\theta")])
q_am = (sp.cos(theta_am), sp.sin(theta_am))
V.ok(ecu_am == (1 + m_am**2) * x**2 + 2 * m_am**2 * x + m_am**2 - 1
     or sp.expand(ecu_am - ((1 + m_am**2) * x**2 + 2 * m_am**2 * x + m_am**2 - 1)) == 0,
     "el polinomio de intersección se obtiene al sustituir y = t(x+1)",
     en=("respuestas:combinada", "Al sustituir"))
V.ok(ecu_am.subs(x, -1) == 0 and sp.simplify(otra_am.subs(m_am, t_am) - q_am[0]) == 0
     and sp.expand(t_am * (1 + q_am[0])) == q_am[1],
     "Vieta da x = −√2/2 para la otra raíz y la recta da y = √2/2",
     en=[("respuestas:combinada", "Como una raíz"), ("respuestas:combinada", "La ordenada es")])

# Inversa: dos puntos distintos fijan la pendiente. La gemela conserva la raíz conocida por escala.
qx_am, qy_am = sp.Rational(35, 37), sp.Rational(12, 37)
m_inv_am = qy_am / (qx_am + 1)
poli_am = sp.expand(36 * ecu_am.subs(m_am, m_inv_am))
V.ok(qx_am**2 + qy_am**2 == 1 and qx_am != -1 and m_inv_am == sp.Rational(1, 6)
     and poli_am == 37 * x**2 + 2 * x - 35,
     "Q está en la circunferencia; la recta única tiene pendiente 1/6 y da el polinomio entero primitivo",
     en=[("respuestas:inversa", "Como $35^2+12^2=37^2$"), ("respuestas:inversa", "La única recta")])
V.ok(poli_am.subs(x, -1) == 0 and -poli_am.subs(x, 0) / poli_am.coeff(x, 2) == qx_am
     and m_inv_am * (qx_am + 1) == qy_am,
     "Vieta recupera la segunda abscisa y la recta recupera 12/37",
     en=("respuestas:inversa", "Con una raíz"))
gem_sq_am = x**2 + (m_am * (x + 2))**2 - 4
V.ok(sp.expand(gem_sq_am.subs(x, 2 * x) - 4 * ecu_am) == 0
     and gem_sq_am.subs(x, -2) == 0,
     "dividir las coordenadas de la gemela entre dos recupera la circunferencia unidad y la raíz −1")
V.ok(not any(clave_de_algun_oficial(v) for v in (*q_am, t_am, qx_am, qy_am, m_inv_am)),
     "ninguna respuesta numérica nueva es la clave de un oficial de una sola casilla")

cita_cubica = fil["B2023-1-4"]
recta_citada = x - 2
curva_citada = x**3 - 3 * x**2 + 1
interseccion_citada = sp.Poly(curva_citada - recta_citada, x)
suma_citada = -interseccion_citada.nth(2) / interseccion_citada.LC()
tercera_abscisa = suma_citada - 3 - (-1)
V.ok("(3, 1)" in cita_cubica["enunciado"] and "(-1, -3)" in cita_cubica["enunciado"]
     and all(interseccion_citada.eval(raiz) == 0 for raiz in (3, -1, tercera_abscisa))
     and cita_cubica["clave"] == str((tercera_abscisa, recta_citada.subs(x, tercera_abscisa))),
     "cita B2023-1-4: dos intersecciones conocidas y la suma de raíces dan el tercer punto de la clave")

V.fin()
