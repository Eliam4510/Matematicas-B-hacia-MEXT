"""Verificación de la Herramienta «Máximos y mínimos por monotonía» (ALG.MONO).

Los renglones de la demostración hablan de funciones genéricas (u, v, g) y de desigualdades entre
letras: la máquina no los comprueba sola. Aquí se cubren con identidades simbólicas, con una malla
exhaustiva de racionales (que incluye valores positivos, negativos, nulos y casos frontera) y con
ejemplos concretos de cada pieza. Además:
  · cada regla de monotonía por piezas que enuncia el Resultado tiene su renglón en la Demostración;
  · el Resultado cabe en el tope de §8 (≤ 8 líneas, estimadas por la longitud del texto impreso);
  · los ejemplos de «Cuándo sirve» y «Cuándo no sirve» se comprueban con SymPy, y la Herramienta no
    cita ningún oficial posterior junto a un valor de su clave (se lee antes de intentarlo en frío).

Uso:  python contenido/herramientas/ALG.MONO/verificar.py
"""
import re
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a, s, t = V.simbolos("x a s t")
RAIZ = Path(__file__).resolve().parents[3]
probs = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
plan = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "plan.csv")}
tex = (Path(__file__).resolve().parent / "herramienta.tex").read_text(encoding="utf-8")


def bloque(nombre):
    """Texto de un entorno de herramienta.tex, sin comentarios."""
    m = re.search(r"\\begin\{%s\}(.*?)\\end\{%s\}" % (nombre, nombre), tex, re.S)
    return re.sub(r"(?m)(?<!\\)%.*$", "", m.group(1)) if m else ""


def impreso(t_):
    """Estimación del texto impreso: fórmulas a su longitud aproximada, macros fuera."""
    t_ = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", t_)
    t_ = re.sub(r"\\(idea|textbf|textit)\{([^{}]*)\}", r"\2", t_)
    t_ = re.sub(r"\\[A-Za-z]+", "x", t_)
    t_ = re.sub(r"[{}$]", "", t_)
    return re.sub(r"\s+", " ", t_).strip()


# Malla de racionales para las equivalencias con letras
malla = [Fr(k, 4) for k in range(-12, 13)]
pares = [(p, q) for p in malla for q in malla if p < q]            # s < t

# =============================================================================================
# Resultado y demostración
# =============================================================================================
# Ejemplo concreto de función creciente y continua en [−2, 3] (la de la figura)
fig = 1 + sp.Rational(3, 5) * (x + 2) + sp.Rational(1, 10) * (x + 2)**2
V.ok(fig.subs(x, -2) == 1 and fig.subs(x, 3) == sp.Rational(13, 2)
     and all(sp.diff(fig, x).subs(x, sp.Rational(k, 4)) > 0 for k in range(-8, 13)),
     "figura: f(x) = 1 + 0.6(x + 2) + 0.1(x + 2)² es creciente en [−2, 3], con f(−2) = 1 (mínimo) y f(3) = 6.5 (máximo)")
V.ok(all(fig.subs(x, sp.Rational(k, 4)) >= fig.subs(x, -2) and fig.subs(x, sp.Rational(k, 4)) <= fig.subs(x, 3)
         for k in range(-8, 13)),
     "extremos: f(α) ≤ f(x) ≤ f(β) para α ≤ x ≤ β (muestra de la figura)",
     en=("herramienta", "entonces $f(\\alpha) \\le f(x) \\le f(\\beta)$"))
xs = [r for r in sp.solve(sp.Eq(fig, sp.Rational(7, 2)), x) if -2 <= r <= 3]
V.ok(len(xs) == 1 and sp.simplify(fig.subs(x, xs[0]) - sp.Rational(7, 2)) == 0 and 1 < sp.Rational(7, 2) < sp.Rational(13, 2),
     "valor intermedio: cada y de [f(α), f(β)] se alcanza en [α, β] (ejemplo y = 3.5 en la curva de la figura)",
     en=("herramienta", "teorema del valor intermedio"))
# intervalo abierto: f estrictamente monótona y continua ⇒ sin extremos, recorrido abierto entre los límites
fa = x**3 + x                                          # creciente, intervalo abierto (−1, 2)
fb = -x**3 - x                                         # decreciente, mismo intervalo
puntos_abiertos = [sp.Rational(k, 8) for k in range(-7, 16)]          # puntos interiores de (−1, 2)
V.ok(all(any(fa.subs(x, c) < fa.subs(x, p) < fa.subs(x, d) for c in puntos_abiertos if c < p for d in puntos_abiertos if d > p)
         for p in puntos_abiertos[1:-1])
     and all(fb.subs(x, c) > fb.subs(x, p) > fb.subs(x, d) for p in puntos_abiertos[1:-1]
             for c in puntos_abiertos if c < p for d in puntos_abiertos if d > p)
     and sp.limit(fa, x, -1, "+") == -2 and sp.limit(fa, x, 2, "-") == 10
     and sp.limit(fb, x, -1, "+") == 2 and sp.limit(fb, x, 2, "-") == -10
     and all(-2 < fa.subs(x, p) < 10 for p in puntos_abiertos)
     and sp.maximum(fa, x, sp.Interval.open(-1, 2)) == 10 and sp.minimum(fa, x, sp.Interval.open(-1, 2)) == -2
     and all(fa.subs(x, p) not in (-2, 10) for p in puntos_abiertos),
     "intervalo abierto: x³ + x (creciente) y −x³ − x (decreciente) sobre (−1, 2): cada punto tiene otros a ambos lados con "
     "valores menor y mayor (ni máximo ni mínimo); el recorrido es el intervalo abierto entre los límites en los bordes "
     "((−2, 10) y (−10, 2)); el supremo y el ínfimo de SymPy (10 y −2) no se alcanzan",
     en=("herramienta", "monotonía estricta y valor intermedio"))
# suma: u y v crecientes ⇒ u + v creciente
uu = lambda z: z**3 + z                      # creciente  # noqa: E731
vv = lambda z: 2 * z - 5                     # creciente  # noqa: E731
U, W = sp.Function("u"), sp.Function("v")
V.ok(sp.expand((U(t) + W(t)) - (U(s) + W(s)) - ((U(t) - U(s)) + (W(t) - W(s)))) == 0
     and all((uu(q) + vv(q)) - (uu(p) + vv(p)) > 0 and uu(q) - uu(p) > 0 and vv(q) - vv(p) > 0 for p, q in pares),
     "suma: (u + v)(t) − (u + v)(s) = (u(t) − u(s)) + (v(t) − v(s)), suma de dos positivos si s < t "
     "(identidad con funciones genéricas y ejemplo u = z³ + z, v = 2z − 5 sobre la malla)",
     en=("herramienta", "suma de dos diferencias positivas"))
# composición: los cuatro casos de sentidos; g solo ha de ser monótona sobre el recorrido de u
gc = lambda z: 2 * z + 1                     # creciente  # noqa: E731
gd = lambda z: -3 * z + 2                    # decreciente  # noqa: E731
ud = lambda z: -(z**3 + z)                   # decreciente  # noqa: E731
combos = {("cr", "cr"): (uu, gc, 1), ("cr", "dec"): (uu, gd, -1), ("dec", "cr"): (ud, gc, -1), ("dec", "dec"): (ud, gd, 1)}
V.ok(all(all(uf(q) > uf(p) for p, q in pares) if (sent_u == "cr") else all(uf(q) < uf(p) for p, q in pares)
         for (sent_u, _), (uf, _, _) in combos.items())
     and all(all((gf(uf(q)) - gf(uf(p))) * sg > 0 for p, q in pares) for (uf, gf, sg) in combos.values()),
     "composición: u y g del mismo sentido ⇒ g∘u creciente; de sentidos opuestos ⇒ decreciente "
     "(los cuatro casos con u = ±(z³ + z) y g = 2z + 1, −3z + 2, sobre la malla)",
     en=("herramienta", "composición de monótonas"))
# g solo monótona sobre el recorrido de u: g(z) = z² no es monótona en R, pero sí en (0, ∞) = recorrido de u = eᶻ
V.ok(not all((p**2 < q**2) for p, q in pares)
     and all(sp.exp(sp.Rational(q)) ** 2 > sp.exp(sp.Rational(p)) ** 2 for p, q in pares)
     and all(sp.Rational(p)**2 < sp.Rational(q)**2 for p, q in pares if 0 < p)
     and any(1 / uu(p) < 1 / uu(q) for p, q in pares if uu(p) * uu(q) < 0),
     "g sobre el recorrido de u: z² no es monótona en R pero sí en (0, ∞), donde (eᶻ)² crece; 1/z no lo es en un recorrido "
     "que cruza el cero (hipótesis «sobre el recorrido de u»)",
     en=("herramienta", "$g$ solo ha de ser monótona donde $u$ toma valores"))
V.ok(sp.expand(-uu(s) - (-uu(t)) - (uu(t) - uu(s))) == 0 and all(uu(q) - uu(p) > 0 for p, q in pares),
     "(−u(s)) − (−u(t)) = u(t) − u(s) > 0 si u es creciente y s < t",
     en=("herramienta", "\\M{(-u(s)) - (-u(t)) = u(t) - u(s) > 0}"))
pp_, qq_ = V.simbolos("p q")
V.ok(sp.cancel(1 / pp_ - 1 / qq_ - (qq_ - pp_) / (pp_ * qq_)) == 0
     and all((1 / p - 1 / q) > 0 for p, q in pares if p * q > 0),
     "1/p − 1/q = (q − p)/(pq) > 0 si p < q tienen el mismo signo (malla de racionales)",
     en=("herramienta", "\\dfrac{1}{p} - \\dfrac{1}{q} = \\dfrac{q - p}{pq} > 0"))
# u monótona y continua con u(α), u(β) del mismo signo: no se anula entre ellos (teorema del valor intermedio)
uc = lambda z: z**3 - 1                      # creciente y continua  # noqa: E731
V.ok(all(1 / p < 0 < 1 / q for p, q in pares if p < 0 < q)
     and sp.real_roots(x**3 - 1) == [1]
     and uc(sp.Rational(11, 10)) * uc(2) > 0 and all(uc(sp.Rational(k, 10)) != 0 for k in range(11, 21))
     and uc(0) * uc(2) < 0,
     "si p < 0 < q: 1/p < 0 < 1/q, el orden no se invierte; u(z) = z³ − 1 sobre [1.1, 2] (mismo signo en los bordes) no se anula, "
     "y sobre [0, 2] (signos opuestos) se anula en z = 1",
     en=[("herramienta", "el orden no se invierte"),
         ("herramienta", "no se anula si $u(\\alpha)\\,u(\\beta) > 0$"),
         ("herramienta", "si se anula, $1/u$ no está definida allí")])

# Hipótesis de la regla del inverso. (1) Sin monotonía, u(α)u(β) > 0 no basta para que u no se anule:
# u = x² − 1 en [−2, 2] tiene u(−2)u(2) = 9 > 0 y se anula en ±1. (2) Sin continuidad, «u no se anula» no basta para
# que 1/u invierta el sentido: u = −1 (x < 0), 1 (x ≥ 0) es creciente, no se anula y 1/u = u también es creciente.
u_par = x**2 - 1
u_salto = lambda z: -1 if z < 0 else 1   # noqa: E731
V.ok(u_par.subs(x, -2) * u_par.subs(x, 2) == 9 > 0 and sorted(sp.real_roots(u_par)) == [-1, 1]
     and not all(u_par.subs(x, p) < u_par.subs(x, q) for p, q in pares)
     and not all(u_par.subs(x, p) > u_par.subs(x, q) for p, q in pares)
     and all(u_salto(p) <= u_salto(q) for p, q in pares) and all(u_salto(z) != 0 for z in malla)
     and all(1 / u_salto(p) <= 1 / u_salto(q) for p, q in pares) and u_salto(-1) < u_salto(1),
     "contraejemplos de las hipótesis del inverso: x² − 1 en [−2, 2] (ni creciente ni decreciente: no monótona) tiene u(−2)u(2) = 9 > 0 y se anula en ±1; "
     "u = −1 si x < 0, 1 si x ≥ 0 (monótona, no continua) no se anula y 1/u = u no invierte el sentido")
V.ok("$1/u$ también si $u$ es continua y no se anula" in bloque("Resultado") and "con $u$ monótona, que $u(\\alpha)" in bloque("CuandoSirve"),
     "el Resultado exige u continua y que no se anule, y «Cuándo sirve» pide u monótona para usar u(α)u(β) > 0")

# Cada regla por piezas del Resultado tiene su renglón en la Demostración
res, dem = bloque("Resultado"), bloque("Demostracion")
reglas = [("En un intervalo abierto, si $f$ es estrictamente monótona, no hay extremos", "ningún valor es máximo ni mínimo"),
          ("suma de crecientes", "suma de dos diferencias positivas"),
          ("$-u$ invierte", "cambiar de signo invierte el orden"),
          ("$1/u$ también si $u$ es continua y no se anula;", "el orden no se invierte"),
          ("$g \\circ u$", "composición de monótonas")]
V.ok(all(r in res and d in dem for r, d in reglas),
     "cada regla del Resultado (intervalo abierto, suma, cambio de signo, inverso, composición) se demuestra en un renglón de la Demostración")
# Extensión (§8): Resultado ≤ 8 líneas. Banda de 8 columnas: ≈ 52 caracteres impresos por línea.
# Calibrado con la vista previa: el Resultado de 412 caracteres impresos ocupa 8 líneas justas
# (≈ 52 por línea).
n_res = len(impreso(res))
V.ok(n_res <= 8 * 52, f"extensión: el Resultado tiene ≈ {n_res} caracteres impresos, ≈ {n_res / 52:.1f} líneas (§8: ≤ 8)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
sirve, nosirve = bloque("CuandoSirve"), bloque("CuandoNoSirve")
n_items = len(re.findall(r"\\item", sirve))
n_filas = len(re.findall(r"\\F\{", dem))
V.ok(2 <= n_items <= 4 and 3 <= n_filas <= 8,
     f"extensión (§8): «Cuándo sirve» tiene {n_items} puntos (2–4) y la Demostración {n_filas} renglones (3–8)")
# Procedimiento: sentido eslabón por eslabón; signo de u en los bordes; un solo extremo.
# Con la cadena 1/(4 − a³): en [−3/2, 3/2] los bordes de u tienen el mismo signo; en [−3/2, 2], no.
ub = lambda z: 4 - z**3                      # noqa: E731
V.ok(ub(sp.Rational(-3, 2)) * ub(sp.Rational(3, 2)) > 0 and ub(sp.Rational(-3, 2)) * ub(2) < 0
     and sp.minimum(1 / ub(a), a, sp.Interval(-sp.Rational(3, 2), sp.Rational(3, 2))) == 1 / ub(sp.Rational(-3, 2)),
     "procedimiento: con u = 4 − a³, los bordes de [−3/2, 3/2] tienen el mismo signo y el mínimo de 1/u está en el borde "
     "izquierdo (un solo extremo); en [−3/2, 2] los signos difieren y el procedimiento no aplica")
# Cuadrática con el vértice fuera: t² − 4t + 1, t = cos x ∈ [−1, 1], vértice en t = 2, mínimo −2 en t = 1
q = t**2 - 4 * t + 1
V.ok(sp.solve(sp.diff(q, t), t) == [2]
     and all(sp.diff(q, t).subs(t, tv) < 0 for tv in (-1, 0, 1))
     and q.subs(t, 1) == -2 and q.subs(t, -1) > -2
     and sp.minimum(q, t, sp.Interval(-1, 1)) == -2,
     "t² − 4t + 1 en [−1, 1]: vértice en t = 2 (fuera), decreciente, mínimo −2 en t = 1")
V.ok(sp.minimum(sp.cos(x)**2 - 4 * sp.cos(x) + 1, x, sp.Interval(0, 2 * sp.pi)) == -2,
     "con t = cos x el mínimo de cos²x − 4 cos x + 1 es −2 (en x = 0)")


def enun(pid):
    """Enunciado del corpus sin los delimitadores \\( \\)."""
    return probs[pid]["enunciado"].replace("\\(", "").replace("\\)", "")


# Remisiones: se comprueban contra el enunciado y la clave del corpus; ninguna imprime valores de la clave
V.ok("(2 + \\sin x)(5 - \\sin x)" in enun("B2013-1-1")
     and sp.solve(sp.diff((2 + t) * (5 - t), t), t) == [sp.Rational(3, 2)] and sp.Rational(3, 2) > 1
     and all(sp.diff((2 + t) * (5 - t), t).subs(t, tv) > 0 for tv in (-1, 0, 1))
     and sp.minimum((2 + t) * (5 - t), t, sp.Interval(-1, 1)) == 6 == int(probs["B2013-1-1"]["clave"])
     and "\le x" not in enun("B2013-1-1") and "\leq x" not in enun("B2013-1-1")
     and sp.periodicity(sp.sin(x), x) == 2 * sp.pi and sp.maximum(sp.sin(x), x, sp.Interval(0, 2 * sp.pi)) == 1
     and sp.minimum(sp.sin(x), x, sp.Interval(0, 2 * sp.pi)) == -1
     and "Si el recorrido de una función es un intervalo cerrado y el vértice de una cuadrática queda fuera de él, "
         "la cuadrática en esa función admite la misma lectura (\VerProblema{B2013-1-1})" in bloque("CuandoSirve"),
     "B2013-1-1: (2 + sin x)(5 − sin x) es una cuadrática en t = sin x, cuyo recorrido es el intervalo cerrado [−1, 1] "
     "(sin x se alcanza en ±1 y el enunciado no restringe x), con vértice en t = 3/2 > 1: monótona en [−1, 1] "
     "(la remisión «el recorrido de la función es un intervalo cerrado y el vértice queda fuera de él» es exacta; "
     "no se imprime ningún valor ni la función)")
V.ok("2^x" in enun("B2014-3") and "0 \\le x \\le \\log_2 7" in enun("B2014-3")
     and all(1 <= 2**sp.Rational(k, 4) <= 7 for k in range(0, 12))
     and sp.simplify(2**sp.log(7, 2) - 7) == 0
     and "\\log_2 x" in enun("B2006-1-3") and "\\log_4 x" in enun("B2006-1-3") and "\\le" not in enun("B2006-1-3"),
     "B2014-3 (3): X = 2^x lleva 0 ≤ x ≤ log₂ 7 al intervalo 1 ≤ X ≤ 7; B2006-1-3: t = log₂ x recorre toda la recta "
     "(sustitución monótona, sin pérdida de valores)")
# Intervalo abierto: B2013-3 (3), s(m) = (m² + 5)/2 creciente en 0 < m < 3 − 2√2; B2020-1-3, a − b no alcanza su cota
mm = sp.symbols("m", positive=True)
cl3 = probs["B2013-3"]["clave"]
mtop = 3 - 2 * sp.sqrt(2)
sm = (mm**2 + 5) / 2
V.ok("0 < m < 3 - 2\\sqrt{2}" in cl3 and "\\dfrac{5}{2} < s(m) < 11 - 6\\sqrt{2}" in cl3
     and sp.diff(sm, mm).subs(mm, mtop / 2) > 0 and sp.simplify(sm.subs(mm, mtop) - (11 - 6 * sp.sqrt(2))) == 0
     and sm.subs(mm, 0) == sp.Rational(5, 2)
     and "range of \\(s(m)\\)" in probs["B2013-3"]["enunciado"],
     "B2013-3 (3): s(m) = (m² + 5)/2 es creciente en el intervalo abierto 0 < m < 3 − 2√2 y la clave lleva desigualdades "
     "estrictas, 5/2 < s(m) < 11 − 6√2")


def n_raices(av, bv):
    return len(set(sp.real_roots(x**4 + av * x**2 + bv)))


sb = sp.symbols("sb", positive=True)           # sb = √b, con a = −2√b
ab_expr = -2 * sb - sb**2                      # a − b
V.ok(n_raices(-2, 1) == 2 and n_raices(2, 1) == 0 and n_raices(-1, 0) == 3 and n_raices(1, 0) == 1 and n_raices(0, 0) == 1
     and n_raices(-3, 2) == 4
     and sp.diff(ab_expr, sb).subs(sb, 1) < 0 and sp.limit(ab_expr, sb, 0, "+") == 0
     and all(ab_expr.subs(sb, sp.Rational(k, 10)) < 0 for k in range(1, 30))
     and probs["B2020-1-3"]["clave"].split("|")[1].strip() == "0",
     "B2020-1-3: con b ≥ 0 y exactamente dos raíces, a = −2√b y b > 0 (b = 0 da 1 o 3 raíces); a − b = −2√b − b decrece y "
     "tiende a 0 sin alcanzarlo: cota no alcanzada, y el máximo del techo es 0 (clave)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
s2 = sp.sin(2 * x)
V.ok(s2.subs(x, 0) == 0 and s2.subs(x, sp.pi / 2) == 0 and s2.subs(x, sp.pi / 4) == 1
     and sp.maximum(s2, x, sp.Interval(0, sp.pi / 2)) == 1
     and 0 < sp.pi / 4 < sp.pi / 2,
     "sin 2x en [0, π/2]: los extremos dan 0 y el máximo 1 está en el interior, en x = π/4")
ex = sp.exp(x) - x
V.ok(sp.solve(sp.diff(ex, x), x) == [0] and ex.subs(x, 0) == 1 and ex.subs(x, -1) > 1 and ex.subs(x, 1) > 1
     and sp.minimum(ex, x, sp.Interval(-1, 1)) == 1,
     "eˣ − x en [−1, 1] (creciente más decreciente): mínimo 1 en x = 0, interior; los bordes dan 1 + 1/e y e − 1")
V.ok("ni un producto de crecientes ($x \\cdot x = x^2$ en $[-1, 1]$;" in nosirve
     and sp.minimum(x**2, x, sp.Interval(-1, 1)) == 0 and (x**2).subs(x, -1) == (x**2).subs(x, 1) == 1
     and (x**2).subs(x, 0) < (x**2).subs(x, 1),
     "potencia par con el 0 dentro: x² = x · x en [−1, 1] vale 1, 0 y 1 en −1, 0 y 1 (mínimo interior): producto de "
     "dos crecientes que no es monótono (ejemplo de «Cuándo no sirve»)")
# Producto de crecientes: la positividad de las dos BASTA (identidad general), pero NO HACE FALTA.
Us, Ut, Vs, Vt = sp.symbols("U_s U_t V_s V_t", real=True)
iden = sp.expand(Ut * Vt - Us * Vs - (Ut * (Vt - Vs) + Vs * (Ut - Us))) == 0
# Con u(t) > 0, v(s) > 0 (y entonces v(t) > v(s) > 0) y las dos diferencias positivas, los dos sumandos son positivos:
# se comprueba sobre una malla de valores con esas hipótesis.
vals = [Fr(k, 2) for k in range(-6, 7)]
basta = all(ut * (vt - vs) + vs * (ut - us) > 0
            for us in vals for ut in vals for vs in vals for vt in vals
            if us < ut and vs < vt and us > 0 and vs > 0)
# No hace falta: u = x + 10 y v = x − 10 son crecientes en [0, 1], v < 0 allí, y u·v = x² − 100 crece (derivada 2x ≥ 0)
uvn = sp.expand((x + 10) * (x - 10))
no_hace_falta = (uvn == x**2 - 100 and (x - 10).subs(x, 1) < 0
                 and all(sp.diff(uvn, x).subs(x, sp.Rational(k, 10)) >= 0 for k in range(0, 11)))
V.ok(iden and basta and no_hace_falta and "solo es creciente si" not in nosirve
     and "Tampoco son monótonos en general" in nosirve and "con las dos positivas, el producto sí crece" in nosirve,
     "producto de crecientes: u(t)v(t) − u(s)v(s) = u(t)(v(t) − v(s)) + v(s)(u(t) − u(s)) > 0 si las dos son positivas "
     "(condición suficiente); no es necesaria: (x + 10)(x − 10) = x² − 100 crece en [0, 1] con x − 10 < 0, y el texto "
     "no la enuncia como «solo si»")
# B2019-1-5: sin x + cos x en |x| ≤ π/2 no es monótona; su máximo está en el interior
sc = sp.sin(x) + sp.cos(x)
V.ok("\\sin x + \\cos x" in enun("B2019-1-5") and "\\dfrac{\\pi}{2}" in enun("B2019-1-5")
     and sp.solve(sp.diff(sc, x), x)[0] == sp.pi / 4 and -sp.pi / 2 < sp.pi / 4 < sp.pi / 2
     and sp.maximum(sc, x, sp.Interval(-sp.pi / 2, sp.pi / 2)) > max(sc.subs(x, -sp.pi / 2), sc.subs(x, sp.pi / 2)),
     "B2019-1-5: sin x + cos x en |x| ≤ π/2 tiene su máximo en el interior (x = π/4): hay que comparar puntos críticos "
     "con los extremos")
f4 = 1 / (4 - a**3)
c4 = sp.cbrt(4)
V.ok(sp.solve(4 - a**3, a) == [c4] and 1.58 < float(c4) < 1.59 and c4 < 2
     and sp.limit(f4, a, c4, "-") == sp.oo and sp.limit(f4, a, c4, "+") == -sp.oo,
     "1/(4 − a³) sobre [−3/2, 2]: 4 − a³ se anula en ∛4 ≈ 1.59; f → +∞ por la izquierda y → −∞ por la derecha: "
     "sin máximo ni mínimo")
V.ok("TRI.MAXMIN" in {r["subtema"] for r in plan.values()},
     "la remisión de «Cuándo no sirve» apunta a una herramienta del plan (máximos y mínimos trigonométricos)")
n_frases = len(re.split(r"(?<=[.])\s+(?=[A-ZÁÉÍÓÚ])", nosirve.strip()))
V.ok(n_frases <= 3, f"extensión (§8): «Cuándo no sirve» tiene {n_frases} frases (1–3)")

# =============================================================================================
# Ningún oficial posterior citado con su respuesta
# =============================================================================================
# La Herramienta se lee antes que los oficiales de otros sub-temas, que se intentan en frío: si cita
# uno, la frase de la cita no puede contener ningún valor de su clave oficial.
orden_aqui = min(int(r["orden_global"]) for r in plan.values() if r["subtema"] == "ALG.MONO")
texto = re.sub(r"(?m)(?<!\\)%.*$", "", tex)
frases = re.split(r"(?<=[.:;])\s+", texto)
problemas_con_clave = []
for m in re.finditer(r"\\(?:VerProblema|Cita)\{([^}]+)\}", texto):
    pid = m.group(1)
    if pid in plan and int(plan[pid]["orden_global"]) > orden_aqui:
        frase = next(f for f in frases if m.group(0) in f)
        valores = [v.strip() for v in probs[pid]["clave"].split("|") if v.strip()]
        en_frase = [v for v in valores if re.search(r"\$\s*%s\s*\$" % re.escape(v), frase)]
        if en_frase:
            problemas_con_clave.append(f"{pid}: {en_frase}")
V.ok(not problemas_con_clave,
     "ningún oficial posterior se cita junto a un valor de su clave"
     + (f" (falla: {problemas_con_clave})" if problemas_con_clave else ""))
# Caso concreto: MEXT 2018 · Sección 1 · Pregunta 4 (mínimo −1 en 3x = 3π/2)
V.ok("B2018-1-4" not in texto and "\\sin 3x" not in texto and "\\frac{3}{2}\\pi" not in texto,
     "la Herramienta no adelanta MEXT 2018 · Sección 1 · Pregunta 4 (semana 4): ni la cita ni su configuración")

V.fin()
