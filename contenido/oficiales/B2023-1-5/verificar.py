"""Verificación de MEXT 2023 · Sección 1 · Pregunta 5 (B2023-1-5).

Qué hace (ver ESTANDAR.md §7):
  · V.fin() comprueba solo cada renglón \\F{…}{…}; los renglones que dicen «creciente», «decreciente»
    o «positivo en todo el intervalo» y las desigualdades con la variable libre se cubren aquí con
    comprobaciones explícitas (malla exacta de racionales, derivadas y SymPy), cada una con
    en=(archivo, fragmento) del renglón que cubre;
  · se confirma de forma independiente el mínimo del oficial (con SymPy y con la derivada), y la
    clave oficial, la respuesta impresa, el enunciado y la resolución ciega las comprueba V.fin();
  · se comprueban los datos de las tres prácticas y sus soluciones, y los datos de la figura.

Uso:  python contenido/oficiales/B2023-1-5/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, b, k, r = V.simbolos("a b k r")
x, = V.simbolos("x")
R = sp.Rational
I = sp.Interval(R(-3, 2), R(3, 2))


def malla(lo, hi, paso):
    """Racionales exactos de lo a hi en pasos de `paso` (ambos extremos incluidos)."""
    n = int((hi - lo) / paso)
    return [lo + paso * i for i in range(n + 1)]


def creciente(f, lo, hi, paso=R(1, 8)):
    """f estrictamente creciente en la malla de [lo, hi] (exacto)."""
    ys = [f(t) for t in malla(lo, hi, paso)]
    return all(y1 < y2 for y1, y2 in zip(ys, ys[1:]))


def decreciente(f, lo, hi, paso=R(1, 8)):
    ys = [f(t) for t in malla(lo, hi, paso)]
    return all(y1 > y2 for y1, y2 in zip(ys, ys[1:]))


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = lambda t: R(1) / (4 - t**3)          # noqa: E731
u = lambda t: 4 - t**3                # noqa: E731
lo, hi = R(-3, 2), R(3, 2)

# 1.1 cubo creciente y u decreciente
V.ok(sp.expand(b**3 - a**3 - (b - a) * (a**2 + a * b + b**2)) == 0
     and sp.expand(a**2 + a * b + b**2 - (a**2 + b**2 + (a + b)**2) / 2) == 0
     and all(p**2 + p * q + q**2 > 0 for p in malla(R(-3), R(3), R(1, 2)) for q in malla(R(-3), R(3), R(1, 2)) if p != q),
     "b³ − a³ = (b − a)(a² + ab + b²) y a² + ab + b² = [a² + b² + (a + b)²]/2 > 0 si a ≠ b (identidad y malla)",
     en=("solucion", "el segundo factor es positivo si"))
V.ok(creciente(lambda t: t**3, R(-3), R(3), R(1, 4)) and decreciente(u, R(-3), R(3), R(1, 4)),
     "a³ es creciente y u(a) = 4 − a³ decreciente (malla exacta de −3 a 3)",
     en=("solucion", "es decreciente"))
# 1.2 valores de u en los extremos y positividad
V.ok(u(lo) == R(59, 8) and u(hi) == R(5, 8) and lo**3 == R(-27, 8) and hi**3 == R(27, 8),
     "u(−3/2) = 4 + 27/8 = 59/8 y u(3/2) = 4 − 27/8 = 5/8",
     en=("solucion", "y $a^3$ es impar"))
V.ok(all(R(5, 8) <= u(t) <= R(59, 8) for t in malla(lo, hi, R(1, 16))) and decreciente(u, lo, hi)
     and sp.solve_univariate_inequality(4 - a**3 > 0, a, relational=False, domain=sp.S.Reals).contains(R(3, 2)),
     "5/8 ≤ 4 − a³ ≤ 59/8 en [−3/2, 3/2]: u es positiva en todo el intervalo",
     en=[("solucion", "$u > 0$ en todo el intervalo"), ("solucion", "sus valores van de $\\frac{59}{8}$ a $\\frac{5}{8}$")])
# 1.3 el inverso y la composición
V.ok(all(R(8, 59) <= f(t) <= R(8, 5) for t in malla(lo, hi, R(1, 16))) and R(1) / R(59, 8) == R(8, 59) and R(1) / R(5, 8) == R(8, 5),
     "8/59 ≤ 1/(4 − a³) ≤ 8/5 en [−3/2, 3/2] (malla exacta de paso 1/16)",
     en=("solucion", "el inverso invierte el orden entre números positivos"))
V.ok(creciente(f, lo, hi), "f = 1/u es creciente en [−3/2, 3/2]: decreciente compuesta con decreciente (malla exacta)",
     en=("solucion", "decreciente compuesta con decreciente"))
# 1.4 mínimo, valor y comprobación
mini = sp.minimum(f(a), a, I)
maxi = sp.maximum(f(a), a, I)
V.ok(mini == R(8, 59) and maxi == R(8, 5) and f(lo) == R(8, 59) and f(hi) == R(8, 5),
     "SymPy: mín de 1/(4 − a³) en [−3/2, 3/2] = 8/59 (en a = −3/2) y máx = 8/5 (en a = 3/2)")
V.ok(f(0) == R(1, 4) and R(8, 59) < f(0) < R(8, 5) and abs(float(R(8, 59)) - 0.136) < 5e-4 and float(R(8, 5)) == 1.6,
     "f(0) = 1/4 = 0.25 y 8/59 ≈ 0.136 < 0.25 < 1.6 = 8/5",
     en=("solucion", "un punto interior queda entre los dos extremos"))
V.clave([R(8, 59)])
V.ok(float(V.fila["puntos"]) == 4 and V.fila["casillas"] == "1", "una sola casilla de 4 puntos (sin reparto que anotar)")

# Figura de la solución (figuras/solucion.tex): ventana a ∈ [−2, 2.3], y ∈ [−0.2, 2.4]
c4 = sp.cbrt(4)
V.ok(abs(float(c4) - 1.5874011) < 1e-6 and abs(float(R(8, 59)) - 0.13559322) < 1e-8 and 2.3 > float(c4) > 1.5
     and all(-0.2 < float(f(t)) < 2.4 for t in malla(lo, hi, R(1, 16))) and float(c4) - 1.5 < 0.09,
     "figura: asíntota en ∛4 = 1.5874 (dentro de la ventana, a 0.087 del extremo derecho), 8/59 = 0.13559 y la curva cabe en la ventana",
     en=("solucion", "queda fuera del intervalo"))
V.ok(f(hi) == R(8, 5) and f(lo) == R(8, 59) and creciente(f, lo, hi) and float(c4) > 1.5 and abs(float(c4) - 1.59) < 5e-3,
     "pie de la figura: crece de 8/59 a 8/5 en [−3/2, 3/2]; la asíntota ∛4 ≈ 1.59 queda fuera del intervalo")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: el inverso y su cero
V.ok(sp.real_roots(a**3 - 4) == [c4] and all(sp.real_roots(a**3 - kv) == [sp.cbrt(kv)] for kv in (1, 2, 5, 9, 10))
     and creciente(lambda t: t**3, R(-4), R(4), R(1, 4)),
     "k − a³ = 0 ⇔ a = ∛k (único cero real porque a³ es creciente); con k = 4, a = ∛4",
     en=("solucion", "único cero del denominador"))
V.ok(float(c4) > 1.5 and R(3, 2)**3 == R(27, 8) and float(R(27, 8)) == 3.375 and R(27, 8) < 4 and abs(float(c4) - 1.587) < 5e-4,
     "∛4 ≈ 1.587 > 3/2 porque (3/2)³ = 27/8 = 3.375 < 4",
     en=("solucion", "Con $k = 4$: $\\sqrt[3]{4}"))
def _caso_general(kv, rv):
    """1/(k − a³) sobre [−r, r] con 0 < r³ < k: creciente, mín 1/(k + r³) en −r y máx 1/(k − r³) en r (SymPy y malla)."""
    rv = sp.sympify(rv)
    gk = lambda t: R(1) / (kv - t**3)                                       # noqa: E731
    return (rv**3 < kv and creciente(gk, -rv, rv, rv / 8)
            and sp.minimum(1 / (kv - a**3), a, sp.Interval(-rv, rv)) == R(1) / (kv + rv**3) == gk(-rv)
            and sp.maximum(1 / (kv - a**3), a, sp.Interval(-rv, rv)) == R(1) / (kv - rv**3) == gk(rv))


V.ok(all(_caso_general(kv, rv) for kv, rv in [(4, R(3, 2)), (5, R(3, 2)), (9, 2), (10, 2)]),
     "1/(k − a³) sobre [−r, r], con 0 < r³ < k: creciente, mín = 1/(k + r³) en −r y máx = 1/(k − r³) en r (casos k = 4, 5, 9, 10)",
     en=("solucion", "Si $0 < r^3 < k$"))
V.ok(R(1) / (4 + R(27, 8)) == R(8, 59) and R(1) / (4 - R(27, 8)) == R(8, 5),
     "con k = 4 y r = 3/2: 1/(4 + 27/8) = 8/59 y 1/(4 − 27/8) = 8/5")
V.ok(abs(float(c4) - 1.5) < 0.09 and abs(float(c4) - 1.5) > 0.08,
     "el intervalo se detiene a 0.09 del cero del denominador (∛4 − 3/2 ≈ 0.087)")
V.ok(sp.limit(1 / (4 - a**3), a, c4, "-") == sp.oo and sp.limit(1 / (4 - a**3), a, c4, "+") == -sp.oo and 2 > float(c4),
     "sobre [−3/2, 2]: f → +∞ a la izquierda de ∛4 y f → −∞ a la derecha: sin máximo ni mínimo")

# 2.2 Método directo
V.ok(hi**3 == R(27, 8) and R(27, 8) < 4 and all(t**3 <= R(27, 8) for t in malla(lo, hi, R(1, 16)))
     and all(u(t) > 0 for t in malla(lo, hi, R(1, 16))),
     "método directo: a³ ≤ (3/2)³ = 27/8 < 4, luego 4 − a³ > 0 en todo el intervalo (el signo se comprueba en el extremo derecho)",
     en=("solucion", "signo comprobado en $a = \\frac{3}{2}$"))
V.ok(u(lo) == max(u(t) for t in malla(lo, hi, R(1, 16))) and f(lo) == R(1, 59) * 8 == R(1) / R(59, 8) == R(8, 59)
     and decreciente(u, lo, hi) and R(8, 59) == mini,
     "método directo: con denominador positivo, la fracción es mínima donde u es máximo (a = −3/2): f(−3/2) = 1/(59/8) = 8/59 "
     "(un solo extremo evaluado)",
     en=("solucion", "$4 - a^3$ es máximo en el extremo izquierdo"))
# 2.3 Método general
V.ok(all(u(t) >= R(5, 8) for t in malla(lo, hi, R(1, 16))) and R(4) - R(27, 8) == R(5, 8) > 0
     and sp.denom(sp.together(f(a))) == 4 - a**3 and not sp.solveset(4 - a**3, a, sp.Interval(lo, hi)),
     "método general: 4 − a³ ≥ 4 − 27/8 = 5/8 > 0 en [−3/2, 3/2]: el denominador no se anula y f es continua y derivable "
     "(el cero ∛4 queda fuera del intervalo)",
     en=("solucion", "el denominador no se anula"))
fp = sp.diff(1 / (4 - a**3), a)
V.ok(sp.simplify(fp - 3 * a**2 / (4 - a**3)**2) == 0 and sp.diff(4 - a**3, a) == -3 * a**2,
     "f′(a) = 3a²/(4 − a³)² y (4 − a³)′ = −3a²",
     en=("solucion", "regla del cociente"))
V.ok(sp.solve(3 * a**2, a) == [0] and all(fp.subs(a, t) >= 0 for t in malla(lo, hi, R(1, 16)))
     and all(fp.subs(a, t) > 0 for t in malla(lo, hi, R(1, 16)) if t != 0),
     "f′ ≥ 0 en [−3/2, 3/2] y f′(a) = 0 solo en a = 0 (numerador 3a² ≥ 0, denominador un cuadrado positivo)",
     en=("solucion", "numerador $3a^2 \\ge 0$"))
V.ok(fp.subs(a, 0) == 0 and fp.subs(a, R(-1, 10)) > 0 and fp.subs(a, R(1, 10)) > 0 and creciente(f, lo, hi),
     "f es creciente en [−3/2, 3/2] aunque f′(0) = 0: f′ no cambia de signo en 0 (como a³)",
     en=("solucion", "es creciente, aunque"))

# 2.4 Remisiones de la Discusión: claims contra el enunciado y la clave del corpus; ninguna imprime un valor de la clave
import re  # noqa: E402

sol_txt = (Path(__file__).resolve().parent / "solucion.tex").read_text(encoding="utf-8")
sol_sin_com = re.sub(r"(?m)(?<!\\)%.*$", "", sol_txt)
ROOT = Path(__file__).resolve().parents[3]
import csv  # noqa: E402

with open(ROOT / "datos" / "problemas.csv", encoding="utf-8-sig", newline="") as fh:
    corpus = {r["id"]: r for r in csv.DictReader(fh)}


def enun(pid):
    return corpus[pid]["enunciado"].replace("\\(", "").replace("\\)", "")


tt = sp.symbols("tt", real=True)
cuadr = (2 + tt) * (5 - tt)
mm = sp.symbols("mm", positive=True)
V.ok("(2 + \\sin x)(5 - \\sin x)" in enun("B2013-1-1")
     and sp.solve(sp.diff(cuadr, tt), tt) == [R(3, 2)] and all(sp.diff(cuadr, tt).subs(tt, t0) > 0 for t0 in (-1, 0, 1))
     and "range of \\(s(m)\\)" in corpus["B2013-3"]["enunciado"] and "0 < m < 3 - 2\\sqrt{2}" in corpus["B2013-3"]["clave"]
     and "\\dfrac{1}{xy}" in corpus["B2018-1-1"]["enunciado"] and "x > 0" in enun("B2018-1-1")
     and "0 \\le x \\le \\log_2 7" in enun("B2014-3") and "\\sin x + \\cos x" in enun("B2019-1-5")
     and sp.solve(sp.diff(sp.sin(x) + sp.cos(x), x), x)[0] == sp.pi / 4 and -sp.pi / 2 < sp.pi / 4 < sp.pi / 2,
     "remisiones de la Discusión: B2013-1-1 es una cuadrática en sin x (vértice 3/2 fuera de [−1, 1]); B2013-3 (3) pide un rango "
     "con m en un intervalo abierto; B2018-1-1 acota 1/(xy) con x, y > 0; B2014-3 (3) y B2019-1-5 no son monótonos (punto "
     "crítico dentro del intervalo)")
# La frase de cada remisión no puede contener un valor de su clave (se intentan en frío después)
frases = re.split(r"(?<=[.:;])\s+", sol_sin_com)
revelan = []
for m_ in re.finditer(r"\\VerProblema\{([^}]+)\}", sol_sin_com):
    pid = m_.group(1)
    fr = next(fr_ for fr_ in frases if m_.group(0) in fr_)
    valores = [v.strip() for v in corpus[pid]["clave"].split("|") if v.strip()]
    en_fr = [v for v in valores if re.search(r"\$\s*%s\s*\$" % re.escape(v), fr)]
    if en_fr:
        revelan.append(f"{pid}: {en_fr}")
V.ok(not revelan, "ninguna remisión de la solución imprime un valor de la clave del problema citado"
     + (f" (falla: {revelan})" if revelan else ""))
V.ok({"B2013-1-1", "B2013-3", "B2018-1-1", "B2014-3", "B2019-1-5"} <= set(re.findall(r"\\VerProblema\{([^}]+)\}", sol_sin_com)),
     "la Discusión remite a los cinco oficiales más parecidos (B2013-1-1, B2013-3, B2018-1-1, B2014-3, B2019-1-5)")
# B2018-1-1 se resuelve por AM-GM (2 = x + 3y ≥ 2√(3xy), xy ≤ 1/3); la inversión 1/(xy) ≥ 3 solo la cierra
V.ok("cierra \\VerProblema{B2018-1-1}" in sol_sin_com and "decide \\VerProblema{B2018-1-1}" not in sol_sin_com
     and "con la variable $\\sin x$" not in sol_sin_com
     and "$1/u$ invierte el orden si $u$ es continua y no se anula en el intervalo. Para $u$ monótona, "
         "$u(\\alpha)\\,u(\\beta) > 0$ garantiza que $u$ no se anula en el intervalo" in sol_sin_com,
     "remisiones: la monotonía «cierra» B2018-1-1 (lo decide AM-GM); la de B2013-1-1 no adelanta la sustitución; "
     "la regla del inverso exige u continua y que no se anule, y u(α)u(β) > 0 solo con u monótona")
# Hipótesis de la Regla 2: sin monotonía, u(α)u(β) > 0 no basta (x² − 1 en [−2, 2]); sin continuidad, «u no se anula» no basta
# para que 1/u invierta el orden (u = −1 si x < 0, 1 si x ≥ 0 es creciente, no se anula y 1/u = u no invierte nada)
u_par = a**2 - 1
u_salto = lambda t: -1 if t < 0 else 1                                       # noqa: E731
pts = malla(R(-2), R(2), R(1, 4))
V.ok(u_par.subs(a, -2) * u_par.subs(a, 2) == 9 and sorted(sp.real_roots(u_par)) == [-1, 1]
     and not decreciente(lambda t: t**2 - 1, R(-2), R(2)) and not creciente(lambda t: t**2 - 1, R(-2), R(2))
     and all(u_salto(t) != 0 for t in pts) and all(u_salto(p) <= u_salto(q) for p in pts for q in pts if p < q)
     and u_salto(-1) < u_salto(1) and R(1, u_salto(-1)) < R(1, u_salto(1)),
     "hipótesis de la Regla 2: x² − 1 en [−2, 2] (no monótona) tiene u(−2)·u(2) = 9 > 0 y se anula en ±1; "
     "u = −1 si x < 0 y 1 si x ≥ 0 (monótona, sin continuidad) no se anula y 1/u = u sigue siendo creciente")
# Sin continuidad f' ≥ 0 no basta: sobre [−3/2, 2], f' ≥ 0 donde f está definida, pero f salta de +∞ a −∞ en ∛4
fp2 = sp.diff(1 / (4 - a**3), a)
V.ok(all(fp2.subs(a, t0) >= 0 for t0 in malla(R(-3, 2), R(2), R(1, 16)) if t0 != c4 and 4 - t0**3 != 0)
     and sp.limit(f(a), a, c4, "-") == sp.oo and sp.limit(f(a), a, c4, "+") == -sp.oo and 2 > float(c4),
     "sin continuidad f′ ≥ 0 no basta: sobre [−3/2, 2], f′ = 3a²/(4 − a³)² ≥ 0 donde f está definida, pero f salta de +∞ a −∞ "
     "en ∛4 y no tiene máximo ni mínimo")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(4 - R(27, 8) == R(5, 8) and R(1) / (4 - R(27, 8)) == R(8, 5) and 4 - (-R(27, 8)) == 4 + R(27, 8) == R(59, 8)
     and lo**3 == -R(27, 8) and (-lo)**3 == R(27, 8),
     "Trampa, segunda vía: con a = −3/2 bien elegido, calcular 4 − 27/8 (cubo sin signo) da 5/8 y 8/5; lo correcto es 4 + 27/8 = 59/8")
V.ok(u(hi) == R(5, 8) and R(1) / R(5, 8) == R(8, 5) and R(8, 5) == f(hi) and f(0) == R(1, 4) and R(1, 4) < R(8, 5)
     and float(f(0)) == 0.25 and float(R(8, 5)) == 1.6 and u(lo) == R(59, 8),
     "Trampa: el denominador mínimo 5/8 da 8/5, que es el máximo; f(0) = 1/4 = 0.25 < 1.6; el denominador máximo es 59/8")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela: −2 ≤ a ≤ 1, 1/(5 − a³)
g = lambda t: R(1) / (5 - t**3)          # noqa: E731
ug = lambda t: 5 - t**3               # noqa: E731
V.ok(decreciente(ug, R(-2), R(1)) and creciente(lambda t: t**3, R(-2), R(1)),
     "gemela: 5 − a³ es decreciente en [−2, 1]",
     en=("respuestas", "$a^3$ es creciente; cambiar de signo invierte el orden"))
V.ok(ug(-2) == 13 and ug(1) == 4 and (-2)**3 == -8,
     "gemela: 5 − (−2)³ = 13 y 5 − 1³ = 4", en=("respuestas", "valores del denominador en los extremos"))
V.ok(all(4 <= ug(t) <= 13 for t in malla(R(-2), R(1), R(1, 16))) and 1.7 < float(sp.cbrt(5)) < 1.72 and sp.cbrt(5) > 1,
     "gemela: 4 ≤ 5 − a³ ≤ 13 en [−2, 1]; ∛5 ≈ 1.71 > 1, el denominador no se anula",
     en=("respuestas", "$\\sqrt[3]{5} \\approx 1.71 > 1$"))
V.ok(all(R(1, 13) <= g(t) <= R(1, 4) for t in malla(R(-2), R(1), R(1, 16))) and creciente(g, R(-2), R(1)),
     "gemela: 1/13 ≤ 1/(5 − a³) ≤ 1/4, f creciente",
     en=[("respuestas", "el inverso invierte el orden entre números positivos"), ("respuestas", "el menor valor está en el extremo izquierdo")])
mg = sp.minimum(g(a), a, sp.Interval(-2, 1))
V.ok(mg == R(1, 13) and g(-2) == R(1, 13) and sp.maximum(g(a), a, sp.Interval(-2, 1)) == R(1, 4) and R(1, 13) != R(8, 59),
     "gemela: mínimo = 1/13 (en a = −2) y máximo = 1/4 (en a = 1); distinto del oficial 8/59")
V.ok(g(0) == R(1, 5) and float(R(1, 13)) < 0.077 + 1e-3 and abs(float(R(1, 13)) - 0.077) < 5e-4 and R(1, 13) < g(0) < R(1, 4) and float(R(1, 4)) == 0.25,
     "gemela: f(0) = 1/5 = 0.2 y 1/13 ≈ 0.077 < 0.2 < 0.25",
     en=("respuestas", "\\approx 0.077 < 0.2"))
V.ok(g(1) == R(1, 4) and g(1) == sp.maximum(g(a), a, sp.Interval(-2, 1)),
     "gemela, «Si se obtuvo 1/4»: es el valor en a = 1, el máximo")

# Variación: máximo y mínimo de 1/(a³ − 4) en [−3/2, 3/2]
gv = lambda t: R(1) / (t**3 - 4)         # noqa: E731
wv = lambda t: t**3 - 4               # noqa: E731
V.ok(wv(lo) == R(-59, 8) and wv(hi) == R(-5, 8),
     "variación: a³ − 4 vale −59/8 en −3/2 y −5/8 en 3/2", en=("respuestas", "valores de $a^3 - 4$ en los dos extremos"))
V.ok(creciente(wv, lo, hi) and all(R(-59, 8) <= wv(t) <= R(-5, 8) for t in malla(lo, hi, R(1, 16))),
     "variación: a³ − 4 es creciente y −59/8 ≤ a³ − 4 ≤ −5/8 (negativo en todo el intervalo)",
     en=("respuestas", "negativo en todo el intervalo"))
V.ok(R(1) / R(-5, 8) == R(-8, 5) and R(1) / R(-59, 8) == R(-8, 59)
     and all(R(-8, 5) <= gv(t) <= R(-8, 59) for t in malla(lo, hi, R(1, 16)))
     and all(1 / p > 1 / q for p in malla(R(-4), R(-1, 4), R(1, 4)) for q in malla(R(-4), R(-1, 4), R(1, 4)) if p < q),
     "variación: −8/5 ≤ 1/(a³ − 4) ≤ −8/59; si s < t < 0, 1/s > 1/t (malla exacta)",
     en=("respuestas", "si $s < t < 0$"))
gvmin = sp.minimum(gv(a), a, I)
gvmax = sp.maximum(gv(a), a, I)
V.ok(gvmin == R(-8, 5) and gvmax == R(-8, 59) and gv(lo) == gvmax and gv(hi) == gvmin and decreciente(gv, lo, hi)
     and abs(float(R(-8, 59)) + 0.136) < 5e-4 and float(R(-8, 5)) == -1.6,
     "variación: máx −8/59 ≈ −0.136 en a = −3/2; mín −8/5 = −1.6 en a = 3/2; g decreciente",
     en=[("respuestas", "$g$ es decreciente")])
V.ok(sp.simplify(gv(a) + f(a)) == 0 and gvmax == -R(8, 59) and gvmin == -R(8, 5)
     and gvmax != R(8, 59) and gvmin != R(8, 59),
     "variación: 1/(a³ − 4) = −1/(4 − a³); sus extremos son los del oficial con el signo cambiado e intercambiados",
     en=("respuestas", "es la función opuesta a la del problema"))
V.ok(R(-8, 5) < R(-8, 59) and abs(float(R(-8, 5))) > abs(float(R(-8, 59))),
     "variación, «Si se obtuvo máximo −8/5»: −8/5 = −1.6 < −8/59 ≈ −0.136; el de mayor valor absoluto es el menor")

# Variación (2): 1/(4 − a²) en [−3/2, 1]: a² no es monótona (el 0 está dentro); mín 1/4 interior, máx 4/7 en −3/2
hv = lambda t: R(1) / (4 - t**2)         # noqa: E731
uv = lambda t: 4 - t**2                  # noqa: E731
Iv = sp.Interval(R(-3, 2), 1)
V.ok(uv(R(-3, 2)) == R(7, 4) and uv(0) == 4 and uv(1) == 3 and 4 - R(9, 4) == R(7, 4),
     "variación (2): 4 − a² vale 7/4 en −3/2, 4 en 0 y 3 en 1",
     en=("respuestas", "valores de $4 - a^2$ en los extremos y en $a = 0$"))
V.ok(all(R(7, 4) <= uv(t) <= 4 for t in malla(R(-3, 2), R(1), R(1, 16)))
     and creciente(uv, R(-3, 2), R(0)) and decreciente(uv, R(0), R(1)) and not creciente(uv, R(-3, 2), R(1))
     and not decreciente(uv, R(-3, 2), R(1)),
     "variación (2): 7/4 ≤ 4 − a² ≤ 4 en [−3/2, 1]; 4 − a² crece hasta a = 0 y decrece después (no es monótona en el intervalo)",
     en=("respuestas", "$a^2$ decrece hasta $a = 0$ y crece después"))
V.ok(all(R(1, 4) <= hv(t) <= R(4, 7) for t in malla(R(-3, 2), R(1), R(1, 16))) and hv(R(-3, 2)) == R(4, 7) and hv(0) == R(1, 4),
     "variación (2): 1/4 ≤ 1/(4 − a²) ≤ 4/7 en [−3/2, 1] (malla exacta)",
     en=("respuestas", "con denominador positivo, el inverso invierte el orden"))
V.ok(sp.minimum(hv(a), a, Iv) == R(1, 4) and sp.maximum(hv(a), a, Iv) == R(4, 7) and hv(R(-3, 2)) == R(4, 7) and hv(0) == R(1, 4)
     and R(-3, 2) < 0 < 1,
     "variación (2): SymPy confirma mín 1/4 en a = 0 (interior) y máx 4/7 en a = −3/2",
     en=("respuestas", "el mínimo está en el interior, donde $4 - a^2$ es máximo"))
V.ok(hv(1) == R(1, 3) and R(1, 4) < hv(1) < R(4, 7) and hv(1) > hv(0),
     "variación (2): h(1) = 1/3 y 1/4 < 1/3 < 4/7; «Si se obtuvo 1/3»: es el valor en el extremo derecho, no el mínimo",
     en=("respuestas", "el otro extremo queda entre los dos valores"))
V.ok(R(1, 4) != R(8, 59) and R(4, 7) != R(8, 59) and R(4, 7) != R(8, 5),
     "variación (2): ninguna respuesta coincide con la del oficial (8/59)")

# Transferencia: h(x) = 1/(1 + ∛x) − x en [1, 8]
h = lambda t: 1 / (1 + sp.cbrt(t)) - t        # noqa: E731
h1, h8, h4 = h(sp.Integer(1)), h(sp.Integer(8)), h(sp.Integer(4))
V.ok(h1 == R(-1, 2) and h8 == R(-23, 3) and sp.cbrt(8) == 2 and sp.cbrt(1) == 1,
     "transferencia: h(1) = 1/2 − 1 = −1/2 y h(8) = 1/3 − 8 = −23/3",
     en=[("respuestas", "máximo, en el extremo izquierdo"), ("respuestas", "mínimo, en el extremo derecho")])
dh = sp.diff(1 / (1 + x**R(1, 3)) - x, x)
V.ok(all(dh.subs(x, t) < 0 for t in malla(R(1), R(8), R(1, 8)))
     and all(sp.diff(1 / (1 + x**R(1, 3)), x).subs(x, t) < 0 for t in malla(R(1), R(8), R(1, 4)))
     and sp.diff(-x, x) == -1,
     "transferencia: 1/(1 + ∛x) y −x son decrecientes en [1, 8] (derivadas negativas), y h también",
     en=[("respuestas", "inverso de una función creciente y positiva"),
         ("respuestas", "$-x$ es decreciente"),
         ("respuestas", "la suma de dos decrecientes es decreciente")])
V.ok(all(1 + sp.cbrt(t) >= 2 for t in (1, 2, 4, 8)) and sp.cbrt(1) == 1 and sp.diff(x**R(1, 3), x).subs(x, 2) > 0,
     "transferencia: ∛x es creciente y 1 + ∛x ≥ 2 > 0 en [1, 8]",
     en=("respuestas", "$\\sqrt[3]{1} = 1$; el denominador no se anula"))
hmax = max(float(h(R(i, 8))) for i in range(8, 65))
hmin = min(float(h(R(i, 8))) for i in range(8, 65))
V.ok(abs(hmax - float(R(-1, 2))) < 1e-12 and abs(hmin - float(R(-23, 3))) < 1e-12,
     "transferencia: máx h = −1/2 (en x = 1) y mín h = −23/3 (en x = 8), por muestreo con paso 1/8")
V.ok(abs(float(h4) + 3.6135) < 1e-3 and float(R(-23, 3)) < float(h4) < float(R(-1, 2)) and abs(float(R(-23, 3)) + 7.667) < 1e-3,
     "transferencia: h(4) ≈ −3.61 y −7.67 < −3.61 < −0.5",
     en=("respuestas", "\\approx -3.61"))
V.ok(h8 < h1 and h8 == R(-23, 3), "transferencia, «Si se obtuvo máximo −23/3»: es h(8), el mínimo, pues h decrece")
V.ok(all(v not in (R(8, 59), R(8, 5)) for v in (R(1, 13), R(-8, 59), R(-8, 5), R(-1, 2), R(-23, 3))),
     "prácticas: ninguna respuesta coincide con la del oficial (8/59)")

# Propiedad que la gemela conserva: el denominador 5 − a³ sigue siendo positivo en todo el intervalo,
# con el cero ∛5 fuera de él (como ∛4 queda fuera de [−3/2, 3/2] en el oficial)
V.ok(all(ug(t) > 0 for t in malla(R(-2), R(1), R(1, 16))) and sp.real_roots(a**3 - 5) == [sp.cbrt(5)] and sp.cbrt(5) > 1
     and sp.limit(g(a), a, sp.cbrt(5), "-") == sp.oo,
     "gemela: conserva la propiedad del oficial: 5 − a³ > 0 en [−2, 1] y su único cero real, ∛5 ≈ 1.71, queda fuera (a la derecha del intervalo)")


def claves_que_contienen(valores):
    """Ids de los oficiales del corpus cuya clave contiene alguno de `valores` (comparación numérica con cada casilla)."""
    hits = []
    for pid, fila in corpus.items():
        casillas = [p.strip() for p in fila["clave"].split(" | ")]
        if any(V._coincide(v, o) for v in valores for o in casillas):
            hits.append(pid)
    return hits


# Combinada (d): f(a) = 1/(5 + √(8 − a³)) en {a ≥ −1} ∩ {8 − a³ ≥ 0} (monotonía del cubo, del opuesto, de la raíz y del inverso)
fc = lambda t: R(1) / (5 + sp.sqrt(8 - t**3))          # noqa: E731
uc = lambda t: 8 - t**3                               # noqa: E731
Ic = sp.Interval(-1, 2)
dom_c = sp.solve_univariate_inequality(8 - a**3 >= 0, a, relational=False, domain=sp.S.Reals)
V.ok(dom_c == sp.Interval(-sp.oo, 2) and (dom_c & sp.Interval(-1, sp.oo)) == Ic and 2**3 == 8
     and creciente(lambda t: t**3, R(-3), R(3), R(1, 4)),
     "combinada: 8 − a³ ≥ 0 ⇔ a³ ≤ 8 ⇔ a ≤ 2 (a³ creciente y 2³ = 8)",
     en=("respuestas:combinada", "radicando no negativo; $a^3$ es creciente"))
V.ok((dom_c & sp.Interval(-1, sp.oo)) == Ic and Ic == sp.Interval(-1, 2),
     "combinada: con a ≥ −1 el conjunto de definición es el intervalo [−1, 2]",
     en=("respuestas:combinada", "el conjunto de definición es el intervalo"))
V.ok(uc(-1) == 9 and uc(2) == 0 and (-1)**3 == -1 and decreciente(uc, R(-1), R(2), R(1, 8)),
     "combinada: u(a) = 8 − a³ es decreciente en [−1, 2], u(−1) = 9 y u(2) = 0",
     en=("respuestas:combinada", "$u(a) = 8 - a^3$ es decreciente en"))
V.ok(all(0 <= uc(t) <= 9 and 0 <= sp.sqrt(uc(t)) <= 3 for t in malla(R(-1), R(2), R(1, 16)))
     and creciente(lambda t: sp.sqrt(t), R(0), R(9), R(1, 2)),
     "combinada: 0 ≤ 8 − a³ ≤ 9, de donde 0 ≤ √(8 − a³) ≤ 3 (la raíz es creciente)",
     en=("respuestas:combinada", "la raíz es creciente: conserva el orden entre números no negativos"))
V.ok(all(5 <= 5 + sp.sqrt(uc(t)) <= 8 for t in malla(R(-1), R(2), R(1, 16))),
     "combinada: 5 ≤ 5 + √(8 − a³) ≤ 8 en [−1, 2] (denominador positivo)",
     en=("respuestas:combinada", "sumar $5$ conserva el orden; el denominador no se anula"))
V.ok(all(R(1, 8) <= fc(t) <= R(1, 5) for t in malla(R(-1), R(2), R(1, 16))) and R(1) / 8 == R(1, 8) and R(1) / 5 == R(1, 5),
     "combinada: 1/8 ≤ f(a) ≤ 1/5 en [−1, 2]",
     en=("respuestas:combinada", "el inverso invierte el orden si el denominador es positivo"))
dfc = sp.diff(1 / (5 + sp.sqrt(8 - a**3)), a)
etapas = [(lambda t: t**3, True), (uc, False), (lambda t: sp.sqrt(uc(t)), False),
          (lambda t: 5 + sp.sqrt(uc(t)), False), (fc, True)]
V.ok(all((creciente if sube else decreciente)(g_, R(-1), R(2), R(1, 16)) for g_, sube in etapas)
     and all(dfc.subs(a, t) > 0 for t in malla(R(-1), R(2), R(1, 16))[:-1] if t != 0) and dfc.subs(a, 0) == 0,
     "combinada: f creciente en [−1, 2]: a³ ↑, 8 − a³ ↓, raíz de eso ↓, 5 + raíz ↓, inverso ↑ (malla exacta de cada etapa; f′ > 0 salvo en a = 0, y f′ no existe en a = 2)",
     en=("respuestas:combinada", "dos cambios de sentido se compensan"))
mc, Mc = sp.minimum(fc(a), a, Ic), sp.maximum(fc(a), a, Ic)
V.ok(mc == R(1, 8) and Mc == R(1, 5) and fc(-1) == R(1, 8) and fc(2) == R(1, 5) and sp.sqrt(9) == 3 and sp.sqrt(0) == 0,
     "combinada: SymPy confirma mín 1/8 (en a = −1) y máx 1/5 (en a = 2, radicando nulo)",
     en=("respuestas:combinada", "$f$ creciente: mínimo en el extremo izquierdo y máximo en el derecho"))
V.ok(abs(float(fc(0)) - 0.128) < 5e-4 and R(1, 8) < fc(0) < R(1, 5) and float(R(1, 8)) == 0.125 and float(R(1, 5)) == 0.2,
     "combinada: f(0) = 1/(5 + √8) ≈ 0.128 y 0.125 < 0.128 < 0.2",
     en=("respuestas:combinada", "un punto interior queda entre los dos extremos"))
V.ok(fc(-1) < fc(2) and R(1, 5) > R(1, 8),
     "combinada, «Si se obtuvo mínimo 1/5 y máximo 1/8»: f(−1) = 1/8 < f(2) = 1/5; con f decreciente se habrían intercambiado")
# Combinada (2): f(a) ≥ 1/6 en todo el dominio de f, a ≤ 2 (desigualdad con radical: la condición A ≥ 0 no es gratuita)
c7 = sp.cbrt(7)
fsym = 1 / (5 + sp.sqrt(8 - a**3))
dom_f = sp.solve_univariate_inequality(8 - a**3 >= 0, a, relational=False, domain=sp.S.Reals)
M2 = [t_ for t_ in malla(R(-4), R(2), R(1, 32))]
V.ok(dom_f == sp.Interval(-sp.oo, 2) and all(5 + sp.sqrt(uc(t_)) > 0 for t_ in M2)
     and all((fc(t_) >= R(1, 6)) == (5 + sp.sqrt(uc(t_)) <= 6) == (sp.sqrt(uc(t_)) <= 1) for t_ in M2),
     "combinada (2): f está definida ⇔ a ≤ 2, con denominador positivo; f(a) ≥ 1/6 ⇔ 5 + √(8 − a³) ≤ 6 ⇔ √(8 − a³) ≤ 1 "
     "(malla exacta de a = −4 a 2 en pasos de 1/32)",
     en=("respuestas:combinada", "entre números positivos, el inverso invierte el orden; restar $5$"))
V.ok(all((sp.sqrt(uc(t_)) <= 1) == (0 <= uc(t_) <= 1) for t_ in M2)
     and all((uc(t_) <= 1) != (0 <= uc(t_) <= 1) for t_ in (R(9, 4), R(5, 2), R(3)))
     and sp.solve_univariate_inequality(8 - a**3 <= 1, a, relational=False) == sp.Interval(c7, sp.oo),
     "combinada (2): √(8 − a³) ≤ 1 ⇔ 0 ≤ 8 − a³ ≤ 1 en todo el dominio; sin la condición 8 − a³ ≥ 0, 8 − a³ ≤ 1 la cumplen también "
     "a = 9/4, 5/2, 3, donde f no está definida",
     en=("respuestas:combinada", "la condición $A \\ge 0$ no es gratuita"))
V.ok(sp.solve_univariate_inequality(8 - a**3 <= 1, a, relational=False) == sp.Interval(c7, sp.oo)
     and sp.solve_univariate_inequality(a**3 >= 7, a, relational=False) == sp.Interval(c7, sp.oo)
     and sp.solve_univariate_inequality(8 - a**3 >= 0, a, relational=False) == sp.Interval(-sp.oo, 2)
     and creciente(lambda t_: t_**3, R(-3), R(3), R(1, 4)),
     "combinada (2): 8 − a³ ≤ 1 ⇔ a³ ≥ 7 ⇔ a ≥ ∛7, y 8 − a³ ≥ 0 ⇔ a ≤ 2 (a³ creciente)",
     en=("respuestas:combinada", "restar $8$ y cambiar de signo; $a^3$ es creciente"))
S_c2 = sp.solve_univariate_inequality(fsym >= R(1, 6), a, relational=False, domain=dom_f)
V.ok(S_c2 == sp.Interval(c7, 2) and abs(float(c7) - 1.913) < 5e-4
     and all((fc(t_) >= R(1, 6)) == (c7 <= t_ <= 2) for t_ in M2),
     "combinada (2): SymPy da {a ≤ 2 : f(a) ≥ 1/6} = [∛7, 2], con ∛7 ≈ 1.913 (y la malla exacta lo confirma)",
     en=("respuestas:combinada", "las dos condiciones a la vez"))
V.ok(sp.simplify(fc(c7) - R(1, 6)) == 0 and 8 - c7**3 == 1 and abs(float(fc(R(39, 20))) - 0.173) < 5e-4 and fc(R(39, 20)) > R(1, 6)
     and abs(float(fc(1)) - 0.131) < 5e-4 and fc(1) < R(1, 6) and 1 < c7 < R(39, 20) < 2
     and all(dfc.subs(a, t_) >= 0 for t_ in malla(R(-4), R(2), R(1, 8))[:-1]),
     "combinada (2): f(∛7) = 1/(5 + √1) = 1/6, f(1.95) ≈ 0.173 > 1/6 y f(1) ≈ 0.131 < 1/6; f′ ≥ 0 en todo el dominio (f creciente)")
V.ok(sp.Interval(c7, sp.oo) != S_c2 and all(t_ not in dom_f and 8 - t_**3 < 0 and 8 - t_**3 <= 1 for t_ in (R(9, 4), R(3), R(4))),
     "combinada, «Si se obtuvo a ≥ ∛7»: sin 8 − a³ ≥ 0 entran los a > 2 (9/4, 3, 4: radicando negativo, f no definida)")
V.ok(not claves_que_contienen([R(1, 8), R(1, 5), c7]) and len({R(1, 8), R(1, 5)} & {R(8, 59)}) == 0,
     "combinada: ni 1/8, ni 1/5, ni ∛7 coinciden con casilla alguna de la clave de ningún oficial del corpus")

# Inversa (e): el máximo de 1/(4 − a³) en [−3/2, b] vale 1/2; hallar b (y para qué b hay máximo mayor que 1)
fi = lambda t: R(1) / (4 - t**3)          # noqa: E731
c2, c3 = sp.cbrt(2), sp.cbrt(3)
V.ok(sp.real_roots(a**3 - 4) == [c4] and creciente(lambda t: t**3, R(-3), R(3), R(1, 4)) and abs(float(c4) - 1.587) < 5e-4,
     "inversa: 4 − a³ = 0 ⇔ a = ∛4 ≈ 1.587 (único cero real; a³ creciente)",
     en=("respuestas:inversa", "cero del denominador; $a^3$ es creciente"))
V.ok(all(all(4 - t**3 > 0 for t in malla(R(-3, 2), bv, (bv + R(3, 2)) / 16)) and decreciente(lambda t: 4 - t**3, R(-3, 2), bv, (bv + R(3, 2)) / 16)
         and creciente(fi, R(-3, 2), bv, (bv + R(3, 2)) / 16) and sp.maximum(fi(a), a, sp.Interval(R(-3, 2), bv)) == fi(bv)
         for bv in (R(-1), R(0), R(1), R(3, 2), R(31, 20))),
     "inversa: con −3/2 ≤ a ≤ b < ∛4, 4 − a³ > 0 y decreciente, f creciente y su máximo es f(b) (b = −1, 0, 1, 3/2, 31/20; malla exacta y SymPy)",
     en=("respuestas:inversa", "al invertir un denominador positivo se invierte el orden"))
V.ok(sp.real_roots(b**3 - 2) == [c2] and fi(c2) == R(1, 2) and sp.simplify(4 - c2**3 - 2) == 0
     and all(fi(t) != R(1, 2) for t in malla(R(-3, 2), R(31, 20), R(1, 20))),
     "inversa (1): 1/(4 − b³) = 1/2 ⇔ 4 − b³ = 2 ⇔ b³ = 2, con b = ∛2 como única raíz real",
     en=("respuestas:inversa", "los inversos son iguales si y solo si los números lo son"))
V.ok(sp.real_roots(b**3 - 2) == [c2] and abs(float(c2) - 1.26) < 5e-3 and creciente(lambda t: t**3, R(-3), R(3), R(1, 4)),
     "inversa (1): b = ∛2 ≈ 1.26, única raíz cúbica real (b³ creciente)",
     en=("respuestas:inversa", "raíz cúbica real, única porque $b^3$ es creciente"))
V.ok(-R(3, 2) < c2 < c4 and 2 < 4 and sp.maximum(fi(a), a, sp.Interval(R(-3, 2), c2)) == R(1, 2) and fi(c2) == R(1, 2),
     "inversa (1): −3/2 < ∛2 < ∛4, y el máximo de f en [−3/2, ∛2] vale 1/2 (SymPy)",
     en=("respuestas:inversa", "$b$ está en el tramo donde $f$ es creciente, y el máximo vale lo dado"))
V.ok(sp.limit(fi(a), a, c4, "-") == sp.oo and c4 < 2 and creciente(fi, R(-3, 2), R(31, 20), R(1, 20))
     and sum(1 for t in malla(R(-3, 2), R(31, 20), R(1, 20)) if fi(t) == R(1, 2)) == 0,
     "inversa: con b = ∛4, f no está definida en a = b (4 − b³ = 0) y f → +∞ al acercarse por la izquierda; con b > ∛4 el intervalo "
     "contiene el cero: en los dos casos no hay máximo",
     en=("respuestas:inversa", "$f$ crece sin cota al acercarse"))
V.ok(4 - c4**3 == 0 and sp.limit(fi(a), a, c4, "-") == sp.oo
     and all(fi(c4 - R(1, 10**j)) > 10**(j - 1) for j in range(1, 7))
     and creciente(fi, R(-3, 2), R(31, 20), R(1, 20)) and sp.real_roots(4 - b**3 - 2) == [c2],
     "inversa (1): la respuesta es única: f es estrictamente creciente en −3/2 ≤ a < ∛4 y toma 1/2 una sola vez; para b ≥ ∛4 "
     "f no está acotada (f(∛4 − 10⁻ʲ) > 10ʲ⁻¹, j = 1…6)",
     en=("respuestas:inversa", "toma el valor $\\frac{1}{2}$ una sola vez"))
S2 = sp.solve_univariate_inequality(1 / (4 - b**3) > 1, b, relational=False, domain=sp.S.Reals)
V.ok(S2 == sp.Interval.open(c3, c4) and sp.solve_univariate_inequality(0 < 4 - b**3, b, relational=False) == sp.Interval.open(-sp.oo, c4)
     and all((fi(t) > 1) == (0 < 4 - t**3 < 1) for t in malla(R(-3), R(3), R(1, 8)) if 4 - t**3 != 0),
     "inversa (2): 1/(4 − b³) > 1 ⇔ 0 < 4 − b³ < 1 (denominador positivo; 1/s > 1 ⇔ 0 < s < 1)",
     en=("respuestas:inversa", "denominador positivo; $\\frac{1}{s} > 1"))
V.ok(sp.solve_univariate_inequality(3 < b**3, b, relational=False) == sp.Interval.open(c3, sp.oo)
     and sp.solve_univariate_inequality(b**3 < 4, b, relational=False) == sp.Interval.open(-sp.oo, c4)
     and S2 == sp.Interval.open(c3, c4) and sp.maximum(fi(a), a, sp.Interval(R(-3, 2), c3)) == 1
     and creciente(lambda t: t**3, R(-3), R(3), R(1, 4)),
     "inversa (2): 3 < b³ < 4 ⇔ ∛3 < b < ∛4 (b³ creciente); con b = ∛3 el máximo es exactamente 1, que no es mayor que 1",
     en=("respuestas:inversa", "restar $4$ y cambiar de signo; $b^3$ es creciente"))
V.ok(fi(R(7, 5)) == R(1) / (4 - R(2744, 1000)) and abs(float(fi(R(7, 5))) - 0.796) < 5e-4 and fi(R(7, 5)) < 1
     and R(31, 20)**3 == R(3723875, 1000000) and abs(float(fi(R(31, 20))) - 3.6216) < 5e-4 and fi(R(31, 20)) > 1
     and R(7, 5) < c3 < R(31, 20) < c4 and abs(float(c3) - 1.442) < 5e-4,
     "inversa (2): f(1.4) ≈ 0.80 < 1 y f(1.55) ≈ 3.62 > 1, con 1.4 < ∛3 ≈ 1.442 < 1.55 < ∛4")
V.ok(4 - 2**3 == -4 and 4 - 2 == 2 and 2 > c4 and sp.limit(fi(a), a, c4, "-") == sp.oo
     and 2 not in sp.Interval.open(c3, c4),
     "inversa, «Si se obtuvo b = 2» (resolviendo 4 − b = 2) y «b > ∛3 sin cota superior»: con b = 2 el intervalo contiene a ∛4 y no hay máximo; para b ≥ ∛4 tampoco")
V.ok(not claves_que_contienen([c2, c3, c4]),
     "inversa: ∛2, ∛3 y ∛4 no coinciden con ninguna casilla de una clave del corpus")

# =============================================================================================
# 5. Extensión de la Estrategia (§8, nivel 1: 3–5 líneas)
# =============================================================================================
# La banda va en 8 columnas, junto a la figura lateral, con el rótulo «Estrategia» al principio
# (≈ 12 caracteres). Calibrado con la vista previa: ≈ 52 caracteres por línea
# (242 caracteres estimados ocupan 4 líneas y media).
import re  # noqa: E402

_sol = (Path(__file__).resolve().parent / "solucion.tex").read_text(encoding="utf-8")
_estr = re.search(r"\\begin\{Estrategia\}(.*?)\\end\{Estrategia\}", _sol, re.S).group(1)


def _impreso(t_):
    """Estimación del texto impreso: fórmulas a su longitud aproximada, macros fuera."""
    t_ = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", t_)
    t_ = re.sub(r"\\(idea|textbf|textit)\{([^{}]*)\}", r"\2", t_)
    t_ = re.sub(r"\\VerHerramienta\{[^{}]*\}", "Herramienta, p. 29", t_)
    t_ = re.sub(r"\\[A-Za-z]+", "x", t_)
    t_ = re.sub(r"[{}$]", "", t_)
    return re.sub(r"\s+", " ", t_).strip()


_n = len(_impreso(_estr)) + 12
V.ok(_n <= 5 * 52, f"extensión: la Estrategia tiene ≈ {_n} caracteres impresos con el rótulo, "
     f"≈ {_n / 52:.1f} líneas (§8, nivel 1: 3–5)")

V.fin()
