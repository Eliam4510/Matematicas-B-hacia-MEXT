"""Verificación de MEXT 2013 · Sección 3 (B2013-3), problema largo de tres incisos.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. la figura y las citas.

Todas las cuentas de soluciones se contrastan con un conteo EXACTO e independiente de las
soluciones de |f(x)| = m x (raíces de f = ±mx filtradas por la ecuación original).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, m, t = V.simbolos("x m t")
a, b = V.simbolos("a b", positive=True)
S, P, r1, r2 = V.simbolos("S P r1 r2")
R = sp.Rational
s2 = sp.sqrt(2)

# Una respuesta escrita como «s(m)=…» en la casilla 2 se compara por su miembro derecho.
_coincide_original = V._coincide


def _coincide(valor, oficial_tex):
    return _coincide_original(valor, re.sub(r"^\s*s\(m\)\s*=\s*", "", str(oficial_tex)))


V._coincide = _coincide


def S_(archivo, frag):
    return (archivo, frag)


def soluciones(f, mv, var=x):
    """Soluciones reales EXACTAS de |f(var)| = mv·var (f polinomio cuadrático en var; mv número)."""
    sol = set()
    for signo in (1, -1):
        for r in sp.roots(sp.Poly(sp.expand(f - signo * mv * var), var), multiple=True):
            if r.is_real and sp.simplify(sp.Abs(f.subs(var, r)) - mv * r) == 0:
                sol.add(sp.nsimplify(r) if r.is_Rational else sp.simplify(r))
    return sorted(sol, key=lambda z: float(z))


def n_sol(f, mv, var=x):
    return len(soluciones(f, mv, var))


f = x**2 - 3 * x + 2
L = 3 - 2 * s2                       # límite superior de m en (1)

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# --- (1) cuántas soluciones --------------------------------------------------------------
V.ok(sp.Abs(f.subs(x, 0)) == 2 and sp.factor(f) == (x - 1) * (x - 2)
     and all(mv * z >= 0 for mv in (R(1, 10), R(1, 3), 1, 5, R(-1, 2), -6)
             for z in soluciones(f, mv)),
     "x = 0 no es solución (|f(0)| = 2) y toda solución cumple m·x ≥ 0 (muestras de m)",
     en=S_("solucion", "pues $|f(0)| = 2 \\ne 0$"))
V.ok(soluciones(f, 0) == [1, 2], "m = 0: |f(x)| = 0 ⇔ x = 1 o x = 2",
     en=S_("solucion", "Si $m \\le 0$ hay a lo sumo dos soluciones"))
neg_pos = sp.solveset(f > 0, x, domain=sp.Interval.open(-sp.oo, 0))
V.ok(neg_pos == sp.Interval.open(-sp.oo, 0)
     and all(n_sol(f, mv) <= 2 and all(z < 0 for z in soluciones(f, mv))
             for mv in (R(-1, 100), R(-1, 2), -1, -5, -6, -10)),
     "m < 0: las soluciones son negativas, f > 0 en x < 0 y hay a lo sumo dos (muestras)",
     en=S_("solucion", "Si $m \\le 0$ hay a lo sumo dos soluciones"))
muestras_pos = (R(1, 100), R(1, 10), R(3, 20), R(17, 100), R(1, 5), R(1, 2), 1, 3, 5, 6, 10)
V.ok(all(set(soluciones(f, mv)) ==
         {r for r in sp.roots(sp.Poly(sp.expand(f - mv * x), x), multiple=True) + sp.roots(sp.Poly(sp.expand(f + mv * x), x), multiple=True)
          if r.is_real and r > 0}
         for mv in muestras_pos),
     "m > 0: las soluciones son exactamente las raíces positivas de f = mx y de f = −mx (muestras de m)",
     en=S_("solucion", "Hace falta $m > 0$: las soluciones son positivas"))
I_ = sp.expand(f - m * x)
II_ = sp.expand(f + m * x)
V.ok(sp.expand(I_ - (x**2 - (3 + m) * x + 2)) == 0 and sp.expand(II_ - (x**2 - (3 - m) * x + 2)) == 0,
     "f − mx = x² − (3 + m)x + 2 y f + mx = x² − (3 − m)x + 2",
     en=S_("solucion", "(I) $x^2 - (3 + m)x + 2 = 0$, de $f(x) = mx$"))
V.ok(sp.expand(I_ - II_) == -2 * m * x and sp.solve(sp.Eq(I_, II_), x) == [0],
     "(I) − (II) = −2mx: una raíz común exige x = 0",
     en=S_("solucion", "(I) y (II) no comparten raíces"))
D_I = (3 + m)**2 - 8
D_II = (3 - m)**2 - 8
V.ok(sp.discriminant(I_, x) == sp.expand(D_I) and sp.expand((3 + m)**2 - 9 - m * (m + 6)) == 0
     and sp.solveset(D_I > 0, m, domain=sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.oo)
     and 3**2 == 9 > 8 and sp.Poly(I_, x).all_coeffs()[2] == 2,
     "(I): D = (3 + m)² − 8 = 1 + m(m + 6) > 0 para m > 0; suma 3 + m y producto 2 positivos",
     en=S_("solucion", "(I): $D_{\\,\\mathrm{I}} = (3 + m)^2 - 8 > 0$, pues $3 + m > 3$"))
V.ok(sp.discriminant(II_, x) == sp.expand(D_II) and sp.Poly(II_, x).all_coeffs()[2] == 2,
     "(II): D = (3 − m)² − 8, suma 3 − m y producto 2",
     en=S_("solucion", "(II): producto $2 > 0$, mismo signo"))
cond_II = sp.Intersection(sp.solveset((3 - m)**2 > 8, m, domain=sp.S.Reals), sp.Interval.open(-sp.oo, 3))
V.ok(cond_II == sp.Interval.open(-sp.oo, L) and sp.simplify(sp.sqrt(8) - 2 * s2) == 0,
     "3 − m > 0 y (3 − m)² > 8 ⇔ m < 3 − 2√2",
     en=S_("solucion", "$3 - m > 0$ y $(3 - m)^2 > 8 \\iff 3 - m > 2\\sqrt{2} \\iff m < 3 - 2\\sqrt{2}$"))
cuenta_4 = {mv: n_sol(f, mv) for mv in (R(1, 100), R(1, 10), R(17, 100), R(1, 5), R(1, 2), 1, 3, 6, 10, 0, -1, -6)}
V.ok(cuenta_4 == {R(1, 100): 4, R(1, 10): 4, R(17, 100): 4, R(1, 5): 2, R(1, 2): 2, 1: 2, 3: 2, 6: 2, 10: 2, 0: 2, -1: 0, -6: 2}
     and n_sol(f, L) == 3 and soluciones(f, L)[1] == s2 and n_sol(f, 3 - 2 * s2 + R(1, 1000)) == 2
     and n_sol(f, 3 - 2 * s2 - R(1, 1000)) == 4,
     "conteo exacto: 4 soluciones ⇔ 0 < m < 3 − 2√2; en m = 3 − 2√2 hay 3 y más allá, 2 (muestras)",
     en=S_("solucion", "Hay 4 soluciones distintas $\\iff$ $0 < m < 3 - 2\\sqrt{2}$"))
V.ok(sp.expand(D_II.subs(m, R(1, 10))) == R(41, 100) and R(29, 10)**2 - 8 == R(41, 100)
     and R(14, 5)**2 - 8 == R(-4, 25) and R(1, 10) < L < R(1, 5),
     "m = 1/10: D = 2.9² − 8 = 0.41 > 0; m = 1/5: D = 2.8² − 8 = −0.16 < 0; 0.1 < 0.1716 < 0.2",
     en=S_("solucion", "$D_{\\,\\mathrm{II}} = 0.41 > 0$ con $m = \\frac{1}{10}$"))
V.ok(all(abs(float(u) - float(v)) < 1e-12 for u, v in zip(
        sorted(sp.roots(sp.Poly(I_.subs(m, R(1, 10)), x), multiple=True) + sp.roots(sp.Poly(II_.subs(m, R(1, 10)), x), multiple=True), key=float),
        soluciones(f, R(1, 10))))
     and sp.solve(I_.subs(m, R(1, 10)), x) == [R(31, 20) - sp.sqrt(161) / 20, R(31, 20) + sp.sqrt(161) / 20]
     and sp.solve(II_.subs(m, R(1, 10)), x) == [R(29, 20) - sp.sqrt(41) / 20, R(29, 20) + sp.sqrt(41) / 20],
     "figura: las cuatro soluciones con m = 1/10 son (31 ± √161)/20 y (29 ± √41)/20")

# --- (2) la suma de los inversos de los cuadrados -----------------------------------------
V.ok(sp.simplify(1 / r1**2 + 1 / r2**2 - (r1**2 + r2**2) / (r1 * r2)**2) == 0
     and sp.expand(r1**2 + r2**2 - ((r1 + r2)**2 - 2 * r1 * r2)) == 0
     and sp.simplify(((r1 + r2)**2 - 2 * r1 * r2) / (r1 * r2)**2
                     - (S**2 - 2 * P) / P**2).subs({S: r1 + r2, P: r1 * r2}) == 0,
     "1/r₁² + 1/r₂² = (r₁² + r₂²)/(r₁r₂)² = (S² − 2P)/P²",
     en=S_("solucion", "\\M{\\dfrac{1}{r_1^2} + \\dfrac{1}{r_2^2} = \\dfrac{r_1^2 + r_2^2}{(r_1 r_2)^2} = \\dfrac{S^2 - 2P}{P^2}}"))
for mv in (R(1, 10), R(1, 20), R(1, 8)):
    raices_I = sp.roots(sp.Poly(I_.subs(m, mv), x), multiple=True)
    raices_II = sp.roots(sp.Poly(II_.subs(m, mv), x), multiple=True)
    V.ok(sp.simplify(sum(1 / r**2 for r in raices_I) - ((3 + mv)**2 - 4) / 4) == 0
         and sp.simplify(sum(1 / r**2 for r in raices_II) - ((3 - mv)**2 - 4) / 4) == 0
         and sp.simplify(sum(1 / z**2 for z in soluciones(f, mv)) - (mv**2 + 5) / 2) == 0,
         f"m = {mv}: Σ1/r² de (I) y de (II) y el total (m² + 5)/2, con las raíces reales",
         en=[S_("solucion", "(I): $S = 3 + m$; (II): $S = 3 - m$; $P = 2$ en ambas"), S_("solucion", "(I): $S = 3 + m$; (II): $S = 3 - m$; $P = 2$ en ambas")]
         if mv == R(1, 10) else None)
V.confirmar("solucion", "s", sp.Lambda(m, (m**2 + 5) / 2))
ar, br = V.simbolos("a b")
V.confirmar("solucion", "s", sp.Lambda(m, 2 * (ar**2 + br**2 + m**2) / (ar**2 * br**2)))
V.ok(sp.expand(((3 + m)**2 - 4) / 4 + ((3 - m)**2 - 4) / 4 - (m**2 + 5) / 2) == 0
     and sp.expand((3 + m)**2 + (3 - m)**2 - (18 + 2 * m**2)) == 0 and 18 - 8 == 10,
     "s(m) = [(3 + m)² − 4 + (3 − m)² − 4]/4 = (18 + 2m² − 8)/4 = (m² + 5)/2",
     en=S_("solucion", "\\Ini[Suma:]{s(m)}"))

# --- (3) el rango --------------------------------------------------------------------------
sm = (m**2 + 5) / 2
V.ok(sp.diff(sm, m) == m and sp.solveset(sp.diff(sm, m) > 0, m, domain=sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.oo),
     "s′(m) = m > 0 para m > 0: estrictamente creciente",
     en=S_("solucion", "es continua y estrictamente creciente en $m > 0$"))
V.ok(n_sol(f, 0) == 2 and n_sol(f, L) == 3,
     "los extremos m = 0 y m = 3 − 2√2 no dan 4 soluciones (dan 2 y 3): intervalo abierto",
     en=S_("solucion", "sin alcanzar los extremos"))
V.ok(sp.expand((3 - 2 * s2)**2) == 17 - 12 * s2, "(3 − 2√2)² = 17 − 12√2",
     en=S_("solucion", "con $(3 - 2\\sqrt{2})^2 = 17 - 12\\sqrt{2}$"))
V.ok(sp.simplify(sm.subs(m, L) - (11 - 6 * s2)) == 0 and 11 - 6 * s2 > R(5, 2) and abs(float(11 - 6 * s2) - 2.515) < 1e-3,
     "s(3 − 2√2) = 11 − 6√2 ≈ 2.515 > 5/2",
     en=S_("solucion", "$11 - 6\\sqrt{2} \\approx 2.515 > 2.5$"))
V.clave(["0 < m < 3 - 2\\sqrt{2}", sm, "\\dfrac{5}{2} < s(m) < 11 - 6\\sqrt{2}"])

# Enunciado fiel. verif.py compara las cifras sin las etiquetas (1), (2), (3) de los incisos, que el CSV
# conserva y que en enunciado.tex van en \Inciso; por eso se declara la diferencia y aquí se compara el
# texto completo, carácter a carácter.
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con las etiquetas de inciso y sin las casillas)")
V.ok(float(V.fila["puntos"]) == 30 and V.fila["pts_por_casilla"].startswith("10") and V.fila["casillas"].startswith("3"),
     "nota de la respuesta: 10 puntos por casilla = los 30 del problema")
# rango de s sobre muestras: con 0 < m < L, s(m) cae en (5/2, 11 − 6√2)
V.ok(all(R(5, 2) < sm.subs(m, mv) < 11 - 6 * s2 for mv in (R(1, 1000), R(1, 10), R(17, 100))),
     "muestras: s(m) ∈ (5/2, 11 − 6√2) para m ∈ (0, 3 − 2√2)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: |(x − a)(x − b)| = mx
fa = sp.expand((x - a) * (x - b))
I_g = sp.expand(fa - m * x)
II_g = sp.expand(fa + m * x)
V.ok(sp.expand(I_g - (x**2 - (a + b + m) * x + a * b)) == 0 and sp.expand(II_g - (x**2 - (a + b - m) * x + a * b)) == 0,
     "generalización: f ∓ mx = x² − (a + b ± m)x + ab")
V.ok(sp.expand((a + b + m)**2 - 4 * a * b - (a - b)**2 - (m**2 + 2 * m * (a + b))) == 0
     and sp.expand((a + b)**2 - 4 * a * b - (a - b)**2) == 0
     and all(sp.expand(((aa + bb + mm)**2 - 4 * aa * bb)) > 0
             for aa, bb, mm in [(1, 2, R(1, 10)), (1, 3, 1), (2, 5, R(1, 3)), (3, 4, 7)]),
     "generalización (I): D = (a + b + m)² − 4ab = (a − b)² + m² + 2m(a + b) > 0 para m > 0",
     en=S_("solucion", "(I), con $+m$: dos raíces positivas siempre"))


def cuenta_gen(aa, bb, mv):
    return n_sol(sp.expand((x - aa) * (x - bb)), mv)


puntos = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 5), (R(1, 2), 3)]
ok_II = True
for aa, bb in puntos:
    lim = (sp.sqrt(bb) - sp.sqrt(aa))**2
    for mv in (lim / 3, lim / 2, lim * R(9, 10), lim * R(11, 10), lim * 2, lim + 1):
        esperado = 4 if mv < lim else 2
        ok_II &= cuenta_gen(aa, bb, mv) == esperado
    ok_II &= cuenta_gen(aa, bb, lim) == 3
V.ok(ok_II, "generalización: 4 soluciones ⇔ 0 < m < (√b − √a)²; 3 en el límite; 2 si m es mayor (6 pares a, b)",
     en=S_("solucion", "(II), con $-m$: dos raíces positivas distintas $\\iff$ $a + b - m > 2\\sqrt{ab}$"))
V.ok(sp.simplify(a + b - 2 * sp.sqrt(a * b) - (sp.sqrt(b) - sp.sqrt(a))**2) == 0,
     "generalización: a + b − 2√(ab) = (√b − √a)²",
     en=S_("solucion", "$m < a + b - 2\\sqrt{ab} = (\\sqrt{b} - \\sqrt{a})^2$"))
V.ok(sp.expand((s2 - 1)**2) == 3 - 2 * s2, "(√2 − 1)² = 3 − 2√2",
     en=S_("solucion", "con $a = 1$ y $b = 2$: $(\\sqrt{2} - 1)^2 = 3 - 2\\sqrt{2}$"))
mlim = (sp.sqrt(b) - sp.sqrt(a))**2
V.ok(sp.simplify((a + b - mlim) / 2 - sp.sqrt(a * b)) == 0 and sp.simplify(sp.discriminant(II_g.subs(m, mlim), x)) == 0
     and all(aa < sp.sqrt(aa * bb) < bb for aa, bb in puntos),
     "generalización: con m = (√b − √a)², (II) tiene raíz doble √(ab), entre a y b",
     en=S_("solucion", "En el límite, (II) tiene la raíz doble"))
for aa, bb in puntos[:4]:
    mv = (sp.sqrt(bb) - sp.sqrt(aa))**2 / 5
    sv = sum(1 / z**2 for z in soluciones(sp.expand((x - aa) * (x - bb)), mv))
    V.ok(sp.simplify(sv - 2 * (aa**2 + bb**2 + mv**2) / (aa * bb)**2) == 0,
         f"generalización: s(m) = 2(a² + b² + m²)/(ab)² con a = {aa}, b = {bb}, m = (√b − √a)²/5")
V.ok(sp.simplify(((a + b + m)**2 - 2 * a * b) / (a * b)**2 + ((a + b - m)**2 - 2 * a * b) / (a * b)**2
                 - 2 * (a**2 + b**2 + m**2) / (a * b)**2) == 0,
     "generalización: suma de las dos parejas = 2(a² + b² + m²)/(ab)²",
     en=S_("solucion", "$s(m) = \\frac{(a + b + m)^2 + (a + b - m)^2 - 4ab}{(ab)^2}"))
V.ok(sp.simplify(2 * (1 + 4 + m**2) / 4 - (m**2 + 5) / 2) == 0,
     "generalización: con a = 1 y b = 2, 2(1 + 4 + m²)/4 = (m² + 5)/2",
     en=S_("solucion", "con $a = 1$ y $b = 2$: $\\frac{m^2 + 5}{2}$"))

# 2.2 La matemática detrás: cuártica y Vieta de grado 4 (comprobación independiente de (2))
quart = sp.expand(f**2 - m**2 * x**2)
V.ok(sp.expand(quart - I_ * II_) == 0 and sp.expand(f**2 - m**2 * x**2 - (f - m * x) * (f + m * x)) == 0,
     "f² − m²x² = (f − mx)(f + mx) = (I)·(II)",
     en=S_("solucion", "\\Ini{f(x)^2 - m^2x^2}{= x^4 - 6x^3 + (13 - m^2)x^2 - 12x + 4}"))
V.ok(sp.expand(f**2) == x**4 - 6 * x**3 + 13 * x**2 - 12 * x + 4,
     "(x² − 3x + 2)² = x⁴ − 6x³ + 13x² − 12x + 4")
cs = sp.Poly(quart, x).all_coeffs()
V.ok(cs == [1, -6, 13 - m**2, -12, 4],
     "la cuártica es x⁴ − 6x³ + (13 − m²)x² − 12x + 4",
     en=S_("solucion", "$(x^2 - 3x + 2)^2$ desarrollado, menos $m^2x^2$"))
c3, c2, c1, c0 = cs[1:]
rs = sp.symbols("q1:5")
gen = sp.expand(sp.prod([x - q for q in rs]))
cg = sp.Poly(gen, x).all_coeffs()
e1 = sum(rs)
e2 = sum(rs[i] * rs[j] for i in range(4) for j in range(i + 1, 4))
e3 = sum(rs[i] * rs[j] * rs[k] for i in range(4) for j in range(i + 1, 4) for k in range(j + 1, 4))
e4 = sp.prod(rs)
V.ok(sp.expand(cg[1] + e1) == 0 and sp.expand(cg[2] - e2) == 0 and sp.expand(cg[3] + e3) == 0 and sp.expand(cg[4] - e4) == 0,
     "Vieta de grado 4: c₃ = −e₁, c₂ = e₂, c₁ = −e₃, c₀ = e₄ (factorización simbólica)")
V.ok((c2, -c1, c0) == (13 - m**2, 12, 4),
     "e₂ = c₂ = 13 − m², e₃ = −c₁ = 12, e₄ = c₀ = 4",
     en=S_("solucion", "$e_2 = 13 - m^2$, $e_3 = 12$, $e_4 = 4$"))
V.ok((c3, -c3) == (-6, 6), "e₁ = 6: suma de las cuatro soluciones (comprobación con las raíces reales)")
mv = R(1, 10)
sol4 = soluciones(f, mv)
E1, E2, E3, E4 = sum(sol4), sum(sol4[i] * sol4[j] for i in range(4) for j in range(i + 1, 4)), \
    sum(sol4[i] * sol4[j] * sol4[k] for i in range(4) for j in range(i + 1, 4) for k in range(j + 1, 4)), sp.prod(sol4)
V.ok(all(sp.simplify(u - v) == 0 for u, v in zip((E1, E2, E3, E4), (6, 13 - mv**2, 12, 4)))
     and len(sol4) == 4,
     "con m = 1/10, las cuatro soluciones reales tienen e₁ = 6, e₂ = 13 − m², e₃ = 12, e₄ = 4")
# renglón s(m) = (e₃/e₄)² − 2e₂/e₄ = 3² − (13 − m²)/2 = (m² + 5)/2, con las dos sumas de inversos de la justificación
V.ok(sp.simplify(E3 / E4) == 3 and sp.simplify(sum(1 / z for z in sol4)) == 3
     and sp.simplify(E2 / E4 - sum(1 / (sol4[i] * sol4[j]) for i in range(4) for j in range(i + 1, 4))) == 0
     and sp.simplify(E2 / E4 - (13 - mv**2) / 4) == 0
     and sp.simplify(sum(1 / z for z in sol4)**2 - 2 * E2 / E4 - sum(1 / z**2 for z in sol4)) == 0
     and sp.simplify((e3 / e4)**2 - 2 * e2 / e4 - sum(1 / q**2 for q in rs)) == 0
     and sp.expand(sp.Integer(3)**2 - (13 - m**2) / 2 - (m**2 + 5) / 2) == 0
     and sp.expand((sp.Integer(12) / 4)**2 - 2 * (13 - m**2) / 4 - (3**2 - (13 - m**2) / 2)) == 0,
     "s(m) = (Σ1/rᵢ)² − 2Σ_{i<j} 1/(rᵢrⱼ) = (e₃/e₄)² − 2e₂/e₄ = 3² − (13 − m²)/2 = (m² + 5)/2 (identidad simbólica en "
     "cuatro raíces y comprobación con las raíces reales para m = 1/10)",
     en=S_("solucion", "\\M{s(m) = \\Bigl(\\dfrac{e_3}{e_4}\\Bigr)^2 - \\dfrac{2e_2}{e_4}"))
# «La matemática detrás»: las raíces de la cuártica son las soluciones en (1); con m > 3 + 2√2, las de (II) son negativas
V.ok(all(sorted(sp.roots(sp.Poly(quart.subs(m, mv), x), multiple=True), key=float) and
         all(abs(float(u) - float(v)) < 1e-12 for u, v in zip(sorted(sp.roots(sp.Poly(quart.subs(m, mv), x), multiple=True), key=float),
                                                               soluciones(f, mv)))
         for mv in (R(1, 1000), R(1, 10), R(17, 100)))
     and all(z < 0 for mv in (6, 10, 100) for z in sp.roots(sp.Poly(II_.subs(m, mv), x), multiple=True))
     and all(n_sol(f, mv) == 2 for mv in (6, 10, 100)),
     "cuártica: para 0 < m < 3 − 2√2 sus cuatro raíces son las soluciones; para m > 3 + 2√2, (II) tiene raíces negativas")

# 2.3 Método directo: sustitución t = x + 2/x, que resuelve (1) y (2)
xp, = V.simbolos("xp", positive=True)
tt, = V.simbolos("tt")
fp = xp**2 - 3 * xp + 2
V.ok(sp.simplify(sp.Abs(fp) / xp - sp.Abs(xp + 2 / xp - 3)) == 0
     and all(sorted(soluciones(f, mv), key=float) ==
             sorted([z for z in soluciones(f, mv) if z > 0 and sp.simplify(sp.Abs(z + 2 / z - 3) - mv) == 0], key=float)
             for mv in (R(1, 10), R(1, 2), 1, 6))
     and all(all(z > 0 for z in soluciones(f, mv)) for mv in (R(1, 10), R(1, 2), 1, 6))
     and all(n_sol(f, mv) <= 2 for mv in (0, R(-1, 2), -1, -6)),
     "método directo: con m > 0 las soluciones son positivas y |f(x)|/x = |x + 2/x − 3|; con m ≤ 0 hay a lo sumo dos",
     en=S_("solucion", "Con $m > 0$ las soluciones son positivas ($m \\le 0$ da a lo sumo dos)"))
V.ok(sp.simplify(xp + 2 / xp - 2 * s2 - (sp.sqrt(xp) - sp.sqrt(2 / xp))**2) == 0
     and sp.solve(sp.Eq(xp + 2 / xp, 2 * s2), xp) == [s2]
     and sp.discriminant(xp**2 - tt * xp + 2, xp) == tt**2 - 8
     and all(len(rr) == 2 and all(r.is_real and r > 0 for r in rr) and rr[0] != rr[1]
             and all(sp.simplify(r + 2 / r - tv) == 0 for r in rr)
             for tv in (3, R(29, 10), R(31, 10), 5) for rr in [sp.roots(sp.Poly(x**2 - tv * x + 2, x), multiple=True)]),
     "método directo: x + 2/x − 2√2 = (√x − √(2/x))² ≥ 0, igualdad solo en x = √2; para t > 2√2, x² − tx + 2 = 0 tiene "
     "D = t² − 8 > 0 y dos raíces positivas distintas, cada una con x + 2/x = t",
     en=S_("solucion", "$t = x + 2/x \\ge 2\\sqrt{2}$"))
V.ok(all(set(sp.solve(sp.Eq(sp.Abs(tt - 3), mv), tt)) == {3 + mv, 3 - mv} for mv in (R(1, 10), R(1, 2), 2))
     and 3 > 2 * s2 and all(3 + mv > 2 * s2 for mv in (R(1, 1000), R(1, 10), 1)),
     "método directo: |t − 3| = m ⇔ t = 3 ± m (m > 0), y 3 + m > 3 > 2√2; x determina t, así que valores distintos "
     "de t dan x distintas",
     en=S_("solucion", "$|t - 3| = m \\iff t = 3 + m$ o $t = 3 - m$"))
V.ok(sp.solveset(3 - m > 2 * s2, m, domain=sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, L)
     and all((n_sol(f, mv) == 4) == (3 - mv > 2 * s2) for mv in (R(1, 100), R(1, 10), R(17, 100), R(1, 5), 1, 6))
     and n_sol(f, L) == 3 and s2 in soluciones(f, L) and sp.simplify(3 - L - 2 * s2) == 0,
     "método directo: cuatro soluciones ⇔ 3 − m > 2√2 ⇔ m < 3 − 2√2 (contrastado con el conteo exacto); en el límite, "
     "t = 2√2 y la tangencia en x = √2",
     en=S_("solucion", "Cuatro soluciones $\\iff$ $3 - m > 2\\sqrt{2}$"))
V.ok(sp.simplify((tt**2 - 2 * 2) / 2**2 - (tt**2 - 4) / 4) == 0
     and all(sp.simplify(sum(1 / r**2 for r in sp.roots(sp.Poly(x**2 - tv * x + 2, x), multiple=True)) - (tv**2 - 4) / 4) == 0
             for tv in (3, R(31, 10), 5))
     and sp.expand(((3 + m)**2 - 4 + (3 - m)**2 - 4) / 4 - (m**2 + 5) / 2) == 0,
     "método directo: cada pareja (raíces de x² − tx + 2) aporta (t² − 4)/4 = (S² − 2P)/P² con S = t y P = 2; "
     "la suma con t = 3 ± m es (m² + 5)/2",
     en=S_("solucion", "Cada pareja aporta $\\frac{t^2 - 4}{4}$"))
# Tangencia y conteo por tramos (Estrategia y figura: la recta gira y pierde los cuatro cortes al tocar el tramo reflejado)
V.ok(sp.solve(sp.discriminant(II_, x), m) == sorted([3 - 2 * s2, 3 + 2 * s2], key=float)
     and all(z < 0 for z in sp.roots(sp.Poly(II_.subs(m, 3 + 2 * s2), x), multiple=True)),
     "tangencia: D = (3 − m)² − 8 = 0 ⇒ m = 3 ∓ 2√2; con 3 + 2√2 la raíz doble es negativa")
V.ok(n_sol(f, L / 2) == 4
     and all(abs(float(u) - float(v)) < 1e-12 for u, v in zip(soluciones(f, L / 2)[1:3],
                                                       sorted(sp.roots(sp.Poly(II_.subs(m, L / 2), x), multiple=True), key=float)))
     and all(0 < r < 3 for r in soluciones(f, L / 2)),
     "con 0 < m < 3 − 2√2: dos soluciones en el tramo reflejado (1, 2) y una en cada rama exterior")
V.ok([n_sol(f, mv) for mv in (R(1, 100), R(1, 10), R(17, 100), L, R(1, 5), R(1, 2))] == [4, 4, 4, 3, 2, 2]
     and sp.roots(sp.Poly(II_.subs(m, L), x)) == {s2: 2},
     "estrategia: al crecer m la recta gira; hay cuatro cortes hasta m = 3 − 2√2, donde toca el tramo reflejado "
     "(raíz doble √2 de (II): discriminante nulo), y después dos")
sol_g = soluciones(f, L / 2)
V.ok(sol_g[0] < 1 < sol_g[1] < sol_g[2] < 2 < sol_g[3],
     "método general: la solución de (I) queda fuera de (1, 2) y las de (II) dentro")
V.ok(sp.solveset(f >= 0, x, domain=sp.S.Reals) == sp.Union(sp.Interval(-sp.oo, 1), sp.Interval(2, sp.oo))
     and sp.solveset(f < 0, x, domain=sp.S.Reals) == sp.Interval.open(1, 2),
     "f ≥ 0 ⇔ x ≤ 1 o x ≥ 2; f < 0 ⇔ 1 < x < 2",
     en=S_("solucion", "En $f \\ge 0$ ($x \\le 1$ o $x \\ge 2$), vale (I)"))
g_ = I_
h_ = II_
V.ok(g_.subs(x, 0) == 2 and g_.subs(x, 1) == -m and g_.subs(x, 2) == -2 * m
     and sp.limit(g_.subs(m, R(1, 10)), x, sp.oo) == sp.oo
     and all(0 < sorted(sp.roots(sp.Poly(g_.subs(m, mv), x), multiple=True), key=float)[0] < 1
             and sorted(sp.roots(sp.Poly(g_.subs(m, mv), x), multiple=True), key=float)[1] > 2
             for mv in (R(1, 100), R(1, 10), 1, 5)),
     "con m > 0: g(0) = 2 > 0, g(1) = −m < 0, g(2) = −2m < 0 y g(x) → +∞ ⇒ una raíz en (0, 1) y otra en (2, ∞)",
     en=S_("solucion", "$g(0) = 2 > 0$, $g(1) = -m < 0$ y $g(2) = -2m < 0$"))
V.ok(sp.expand(h_.subs(x, 1) - m) == 0 and sp.expand(h_.subs(x, 2) - 2 * m) == 0,
     "h(1) = m > 0 y h(2) = 2m > 0",
     en=S_("solucion", "En $f < 0$ ($1 < x < 2$), vale (II)"))
V.ok(sp.solveset(D_II > 0, m, domain=sp.S.Reals) == sp.Union(sp.Interval.open(-sp.oo, L), sp.Interval.open(3 + 2 * s2, sp.oo))
     and sp.Intersection(sp.solveset(1 < (3 - m) / 2, m, domain=sp.S.Reals),
                         sp.solveset((3 - m) / 2 < 2, m, domain=sp.S.Reals)) == sp.Interval.open(-1, 1)
     and 3 + 2 * s2 > 1
     and sp.Intersection(sp.Interval.open(3 + 2 * s2, sp.oo), sp.Interval.open(-1, 1)) == sp.EmptySet
     and sp.Intersection(sp.solveset(D_II > 0, m, domain=sp.S.Reals), sp.Interval.open(-1, 1), sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, L),
     "D_II > 0 ⇔ m < 3 − 2√2 o m > 3 + 2√2; eje 1 < (3 − m)/2 < 2 ⇔ −1 < m < 1 descarta m > 3 + 2√2 (pues 3 + 2√2 > 1); con m > 0 queda 0 < m < 3 − 2√2",
     en=S_("solucion", "$D_{\\,\\mathrm{II}} > 0$ da $m < 3 - 2\\sqrt{2}$ o $m > 3 + 2\\sqrt{2}$"))
# Justificación del renglón: con h(1) > 0 y h(2) > 0, ambas raíces en (1, 2) ⇔ D_II > 0 y eje en (1, 2).
# («El vértice está entre las raíces» no justifica la condición sobre el eje.)
def _dos_en_12(pol):
    rr = sp.roots(sp.Poly(pol, x), multiple=True)
    return len(rr) == 2 and all(z.is_real for z in rr) and rr[0] != rr[1] and all(1 < z < 2 for z in rr)


_crit_ok = True
for bb in [R(k, 4) for k in range(-4, 21)]:          # x² − bb·x + cc con h(1) > 0 y h(2) > 0
    for cc in [R(k, 4) for k in range(-4, 21)]:
        hh = x**2 - bb * x + cc
        if hh.subs(x, 1) > 0 and hh.subs(x, 2) > 0:
            crit = (bb**2 - 4 * cc > 0) and (1 < bb / 2 < 2)
            _crit_ok &= (_dos_en_12(hh) == crit)
_mm_ok = all(_dos_en_12(II_.subs(m, mv)) == (mv < L)
             for mv in (R(1, 100), R(1, 10), R(17, 100), R(1, 5), R(1, 2), R(9, 10), 2))
V.ok(_crit_ok and _mm_ok and sp.expand(sp.diff(h_, x).subs(x, (3 - m) / 2)) == 0,
     "con h(1) > 0 y h(2) > 0: dos raíces distintas en (1, 2) ⇔ D_II > 0 y eje (3 − m)/2 en (1, 2) (barrido de cuadráticas mónicas y de m > 0)",
     en=S_("solucion", "1 y 2 quedan fuera de $[r_1, r_2]$, que contiene al eje"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(n_sol(f, 6) == 2 and sp.expand((x**2 - (3 - 6) * x + 2) - (x + 1) * (x + 2)) == 0
     and sp.Abs(f.subs(x, -1)) == 6 and 6 * (-1) == -6
     and all(not (sp.Abs(f.subs(x, z)) == 6 * z) for z in (-1, -2)),
     "Trampa: con m = 6, (II) es x² + 3x + 2 = 0, de raíces −1 y −2; |f(−1)| = 6 y m·(−1) = −6")
V.ok(6 > 3 + 2 * s2 and all(n_sol(f, mv) == 2 for mv in (6, 10)),
     "Trampa: para m > 3 + 2√2 no hay 4 soluciones (solo 2)")
V.ok(sp.solveset((3 - m)**2 > 8, m, domain=sp.S.Reals) == sp.Union(sp.Interval.open(-sp.oo, L), sp.Interval.open(3 + 2 * s2, sp.oo)),
     "Trampa: (3 − m)² − 8 > 0 ⇔ m < 3 − 2√2 o m > 3 + 2√2 (el razonamiento erróneo, sin el signo de las raíces)")

V.ok(soluciones(f, 0) == [1, 2] and n_sol(f, -1) == 0 and sp.expand(f - (-1) * x - (x**2 - 2 * x + 2)) == 0
     and sp.discriminant(x**2 - 2 * x + 2, x) == -4
     and sp.solveset(f > 0, x, domain=sp.Interval.open(-sp.oo, 0)) == sp.Interval.open(-sp.oo, 0)
     and all(n_sol(f, mv) <= 2 for mv in (0, R(-1, 100), R(-1, 2), -1, -5, -6, -10)),
     "Trampa: tampoco vale m ≤ 0; con m = 0 solo x = 1 y x = 2; con m = −1 haría falta x < 0 y "
     "x² − 2x + 2 = 0 (D = −4), sin raíces reales; con m ≤ 0 nunca hay cuatro")
V.ok(all(all(z > 0 for z in soluciones(f, mv)) for mv in (R(1, 10), 1, 6))
     and all(all(z < 0 for z in soluciones(f, mv)) for mv in (R(-1, 2), -6))
     and sp.Poly(II_, x).all_coeffs()[1] == -(3 - m),
     "Comprobación: con m > 0 las soluciones son positivas (en (II), suma 3 − m > 0); con m < 0, negativas")
V.ok(all(sp.sign(sum(rr)) == sp.sign(rr[0]) == sp.sign(rr[1])
         for mv in (R(1, 10), 6, 10) for rr in [sp.roots(sp.Poly(II_.subs(m, mv), x), multiple=True)]),
     "justificación «producto > 0: mismo signo, el de la suma» en (II) (muestras con D > 0)")

# Remisiones de la Discusión: se citan por la idea, sin revelar respuestas
import comun  # noqa: E402
_csv = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
al, be = sp.symbols("alpha beta")
_e7, _e20, _e19 = _csv["B2007-1-5"]["enunciado"], _csv["B2020-1-3"]["enunciado"], _csv["B2019-1-4"]["enunciado"]
V.ok("(2\\alpha - \\beta)(2\\beta - \\alpha)" in _e7
     and sp.expand((2 * al - be) * (2 * be - al) - (2 * be - al) * (2 * al - be)) == 0,
     "cita: MEXT 2007 · 1-(5) pide (2α − β)(2β − α), una expresión simétrica de las raíces")
V.ok("x^{4} + ax^{2} + b" in _e20 and "exactly two real solutions" in _e20,
     "cita: MEXT 2020 · 1-(3) cuenta soluciones de x⁴ + ax² + b = 0 (con t = x² decide el signo de las raíces en t)")
mm_ = sp.Symbol("mm_", real=True)
V.ok("y = m(x - 5) + 3" in _e19
     and set(sp.solve(sp.Eq((3 - 5 * mm_)**2, 9 * (mm_**2 + 1)), mm_)) == {0, sp.Rational(15, 8)},
     "cita: MEXT 2019 · 1-(4): la recta gira en torno a (5, 3) y los extremos del rango de m son tangencias "
     "(distancia al centro igual al radio 3)")
V.ok(all(k in _csv for k in ("B2007-1-5", "B2020-1-3", "B2019-1-4")), "las tres remisiones existen en problemas.csv")

# La cuártica se presenta como comprobación, no como método directo
_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
V.ok("Límite de (1)" not in _sol and "Con $m$ menor" not in _sol and "Método general para (1)" in _sol
     and "figura y Vieta de grado 4" not in _sol,
     "método directo con t = x + 2/x, cuártica como comprobación y método general rotulado «para (1)»")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# ---- gemela: |x² − 4x + 3| = mx --------------------------------------------------------------
fg = x**2 - 4 * x + 3
Lg = 4 - 2 * sp.sqrt(3)
Ig = sp.expand(fg - m * x)
IIg = sp.expand(fg + m * x)
V.ok(sp.expand(Ig - (x**2 - (4 + m) * x + 3)) == 0 and sp.expand(IIg - (x**2 - (4 - m) * x + 3)) == 0
     and sp.factor(fg) == (x - 1) * (x - 3),
     "gemela: f ∓ mx = x² − (4 ± m)x + 3, con f = (x − 1)(x − 3)",
     en=S_("respuestas", "(I) $x^2 - (4 + m)x + 3 = 0$, de $f(x) = mx$"))
muestras_g = {R(1, 100): 4, R(1, 4): 4, R(1, 2): 4, R(53, 100): 4, R(11, 20): 2, 1: 2, 4: 2, 8: 2, 0: 2, -1: 0, -8: 2}
V.ok(all(n_sol(fg, mv) == n for mv, n in muestras_g.items()) and n_sol(fg, Lg) == 3
     and soluciones(fg, Lg)[1] == sp.sqrt(3),
     "gemela: conteo exacto: 4 soluciones ⇔ 0 < m < 4 − 2√3 ≈ 0.536; 3 en el límite (raíz doble √3)",
     en=S_("respuestas", "Con $m \\le 0$ hay a lo sumo dos soluciones"))
V.ok(sp.discriminant(Ig, x) == sp.expand((4 + m)**2 - 12) and sp.expand((4 + m)**2 - 16 - m * (m + 8)) == 0
     and sp.Poly(Ig, x).all_coeffs()[2] == 3,
     "gemela (I): D = (4 + m)² − 12 = 4 + m(m + 8) > 0, suma 4 + m y producto 3",
     en=S_("respuestas", "(I): $D_{\\,\\mathrm{I}} = (4 + m)^2 - 12 > 0$"))
V.ok(sp.discriminant(IIg, x) == sp.expand((4 - m)**2 - 12) and sp.Poly(IIg, x).all_coeffs()[2] == 3,
     "gemela (II): D = (4 − m)² − 12, suma 4 − m, producto 3",
     en=S_("respuestas", "(II): suma $4 - m$ y producto $3$"))
V.ok(sp.sqrt(12) == 2 * sp.sqrt(3)
     and sp.Intersection(sp.solveset((4 - m)**2 > 12, m, domain=sp.S.Reals), sp.Interval.open(-sp.oo, 4)) == sp.Interval.open(-sp.oo, Lg),
     "gemela: 4 − m > 2√3 ⇔ m < 4 − 2√3",
     en=S_("respuestas", "$4 - m > \\sqrt{12} = 2\\sqrt{3} \\iff m < 4 - 2\\sqrt{3}$"))
mg = R(1, 4)
V.ok(sp.simplify(sum(1 / z**2 for z in sp.roots(sp.Poly(Ig.subs(m, mg), x), multiple=True)) - ((4 + mg)**2 - 6) / 9) == 0
     and sp.simplify(sum(1 / z**2 for z in sp.roots(sp.Poly(IIg.subs(m, mg), x), multiple=True)) - ((4 - mg)**2 - 6) / 9) == 0
     and sp.simplify(sum(1 / z**2 for z in soluciones(fg, mg)) - R(2, 9) * (mg**2 + 10)) == 0
     and sp.simplify((S**2 - 2 * 3) / 3**2 - (S**2 - 6) / 9) == 0,
     "gemela: Σ1/r² por pareja = (S² − 6)/9 y total 2(m² + 10)/9 (con m = 1/4, raíces reales)",
     en=S_("respuestas", "\\Ini[Suma:]{s(m)}{= \\dfrac{(4 + m)^2 - 6}{9} + \\dfrac{(4 - m)^2 - 6}{9}}"))
sg = R(2, 9) * (m**2 + 10)
V.confirmar("respuestas", "s", sp.Lambda(m, sg))
V.ok(sp.expand(((4 + m)**2 + (4 - m)**2 - 12) / 9 - sg) == 0 and sp.expand((4 + m)**2 + (4 - m)**2 - 32 - 2 * m**2) == 0,
     "gemela: [(4 + m)² + (4 − m)² − 12]/9 = (32 + 2m² − 12)/9 = (2m² + 20)/9",
     en=S_("respuestas", "\\Sig{= \\dfrac{32 + 2m^2 - 12}{9} = \\dfrac{2m^2 + 20}{9}}"))
V.ok(sp.expand((4 - 2 * sp.sqrt(3))**2) == 28 - 16 * sp.sqrt(3) and sg.subs(m, 0) == R(20, 9),
     "gemela: (4 − 2√3)² = 28 − 16√3 y s(0) = 20/9",
     en=S_("respuestas", "$s(0) = \\dfrac{20}{9}$ y"))
V.ok(sp.simplify(sg.subs(m, Lg) - (76 - 32 * sp.sqrt(3)) / 9) == 0
     and sp.simplify(2 * (28 - 16 * sp.sqrt(3)) + 20 - (76 - 32 * sp.sqrt(3))) == 0,
     "gemela: s(4 − 2√3) = (76 − 32√3)/9",
     en=S_("respuestas", "$s(4 - 2\\sqrt{3}) = \\dfrac{2(28 - 16\\sqrt{3}) + 20}{9}"))
V.ok(R(20, 9) < (76 - 32 * sp.sqrt(3)) / 9 and abs(float(R(20, 9)) - 2.222) < 1e-3
     and abs(float((76 - 32 * sp.sqrt(3)) / 9) - 2.286) < 1e-3
     and all(R(20, 9) < sg.subs(m, mv) < (76 - 32 * sp.sqrt(3)) / 9 for mv in (R(1, 100), R(1, 4), R(1, 2))),
     "gemela: 20/9 < s(m) < (76 − 32√3)/9 ≈ 2.286 (creciente; muestras)",
     en=S_("respuestas", "creciente en $m > 0$; $2.222 < s < 2.286$"))
V.ok(sg != sm and Lg != L and (76 - 32 * sp.sqrt(3)) / 9 != 11 - 6 * s2,
     "gemela: ninguna respuesta coincide con la del oficial")
V.ok(sp.expand((-1)**2 + 4 * (-1) + 3) == 0 and sp.expand((-3)**2 + 4 * (-3) + 3) == 0
     and sp.Abs(fg.subs(x, -1)) == 8 and 8 * (-1) == -8 and 8 > 4 + 2 * sp.sqrt(3),
     "gemela, «Si se obtuvo»: con m = 8, (II) es x² + 4x + 3 = 0 (raíces −1 y −3) y |f(−1)| = 8 ≠ −8")

# ---- variación: exactamente dos soluciones ------------------------------------------------
mc = 3 + 2 * s2
v_muestras = {-10: 2, -7: 2, -6: 2, -5: 0, -3: 0, R(-1, 100): 0, 0: 2, R(1, 100): 4, R(1, 10): 4, R(17, 100): 4,
              R(1, 5): 2, 1: 2, 5: 2}
V.ok(all(n_sol(f, mv) == n for mv, n in v_muestras.items())
     and n_sol(f, -3 - 2 * s2) == 1 and n_sol(f, L) == 3 and n_sol(f, mc) == 2
     and soluciones(f, -3 - 2 * s2) == [-s2],
     "variación: conteo exacto por tramos de m (2, 1, 0, 2, 4, 3, 2): exactamente dos ⇔ m < −3 − 2√2, m = 0 o m > 3 − 2√2",
     en=S_("respuestas", "Si $m = 0$: $|f(x)| = 0$ da $x = 1$ y $x = 2$"))
V.ok(all(z < 0 for mv in (-6, -10) for z in soluciones(f, mv)) and sp.Abs(f.subs(x, -1)) == 6 and sp.Abs(f.subs(x, -2)) == 12 == 6 * 2
     and sp.solveset(f > 0, x, domain=sp.Interval.open(-sp.oo, 0)) == sp.Interval.open(-sp.oo, 0),
     "variación: m < 0 ⇒ x < 0 y f > 0 allí: solo vale (I)",
     en=S_("respuestas", "Si $m < 0$: $mx \\ge 0$ obliga a $x < 0$"))
V.ok(sp.Intersection(sp.solveset(D_I > 0, m, domain=sp.S.Reals), sp.Interval.open(-sp.oo, -3)) == sp.Interval.open(-sp.oo, -3 - 2 * s2)
     and sp.Poly(I_, x).all_coeffs()[2] == 2,
     "variación: (I) con dos raíces negativas ⇔ 3 + m < 0 y D > 0 ⇔ m < −3 − 2√2",
     en=S_("respuestas", "Dos raíces negativas distintas $\\iff$ suma $3 + m < 0$"))
V.ok(sp.Intersection(sp.solveset((3 + m)**2 > 8, m, domain=sp.S.Reals), sp.Interval.open(-sp.oo, -3)) == sp.Interval.open(-sp.oo, -3 - 2 * s2),
     "variación: 3 + m < −2√2 ⇔ m < −3 − 2√2",
     en=S_("respuestas", "$3 + m < -2\\sqrt{2} \\iff m < -3 - 2\\sqrt{2}$"))
V.ok(sp.discriminant(I_.subs(m, -3 - 2 * s2), x) == 0 and sp.roots(sp.Poly(I_.subs(m, -3 - 2 * s2), x)) == {-s2: 2}
     and all(n_sol(f, mv) == 0 for mv in (-5, R(-1, 2), R(-29, 10)))
     and -3 - 2 * s2 < -5,
     "variación: en m = −3 − 2√2 raíz doble −√2 (una solución); entre −3 − 2√2 y 0, ninguna",
     en=S_("respuestas", "En $m = -3 - 2\\sqrt{2}$, (I) tiene raíz doble $-\\sqrt{2}$"))
# Justificación del renglón: en −3 − 2√2 < m < −3 + 2√2, D_I < 0 (no D_I = 0); en −3 + 2√2 ≤ m < 0,
# D_I ≥ 0 y la suma 3 + m > 0: raíces positivas, que m < 0 excluye. Las dos causas cubren todo el tramo.
_mI = -3 + 2 * s2
_pos_ok = all(all(z > 0 for z in sp.roots(sp.Poly(I_.subs(m, mv), x), multiple=True))
              for mv in (_mI, R(-1, 10), R(-1, 100)))
V.ok(sp.solveset(D_I < 0, m, domain=sp.S.Reals) == sp.Interval.open(-3 - 2 * s2, _mI)
     and sp.solveset(D_I >= 0, m, domain=sp.Interval.Ropen(_mI, 0)) == sp.Interval.Ropen(_mI, 0)
     and sp.solveset(3 + m > 0, m, domain=sp.Interval.Ropen(_mI, 0)) == sp.Interval.Ropen(_mI, 0)
     and _pos_ok and float(_mI) < 0
     and all(n_sol(f, mv) == 0 for mv in (-5, -3, -1, _mI, R(-1, 10), R(-1, 100))),
     "variación: D_I < 0 en (−3 − 2√2, −3 + 2√2) y, en [−3 + 2√2, 0), D_I ≥ 0 con suma 3 + m > 0 (raíces positivas): ninguna solución",
     en=S_("respuestas", "$D_{\\,\\mathrm{I}} < 0$ hasta $m = -3 + 2\\sqrt{2}$; después, suma $3 + m > 0$"))
V.ok(all(sum(1 for z in sp.roots(sp.Poly(I_.subs(m, mv), x), multiple=True) if z > 0) == 2
         for mv in (R(1, 100), R(1, 10), 1, 5, 50)) and sp.Poly(I_, x).all_coeffs()[2] == 2,
     "variación: con m > 0, (I) aporta siempre dos raíces positivas",
     en=S_("respuestas", "Si $m > 0$: (I) aporta siempre dos raíces positivas"))
V.ok(sp.solveset(D_II < 0, m, domain=sp.Interval(L, 3 + 2 * s2)) == sp.Interval.open(L, 3 + 2 * s2)
     and soluciones(f, L)[1] == s2 and sp.roots(sp.Poly(II_.subs(m, L), x)) == {s2: 2}
     and all(n_sol(f, mv) == 2 for mv in (R(1, 5), 4, 6, mc, 10)),
     "variación: (II) aporta dos si m < L, una (raíz doble √2) si m = L, y ninguna si m > L",
     en=S_("respuestas", "(II) aporta dos si $m < 3 - 2\\sqrt{2}$"))
V.ok(sp.solveset(D_II < 0, m, domain=sp.S.Reals) == sp.Interval.open(L, mc)
     and sp.solveset(3 - m < 0, m, domain=sp.Interval(mc, sp.oo)) == sp.Interval(mc, sp.oo)
     and all(all(z < 0 for z in sp.roots(sp.Poly(II_.subs(m, mv), x), multiple=True)) for mv in (mc, 6, 10)),
     "variación: D_II < 0 en (3 − 2√2, 3 + 2√2) y, desde 3 + 2√2, suma 3 − m < 0 (raíces negativas)",
     en=S_("respuestas", "$D_{\\,\\mathrm{II}} < 0$ hasta $m = 3 + 2\\sqrt{2}$; después, suma $3 - m < 0$"))
V.ok(sp.Interval.open(-sp.oo, -3 - 2 * s2).contains(-6) and not sp.Interval.open(-sp.oo, -3 - 2 * s2).contains(0)
     and n_sol(f, 0) == 2 and n_sol(f, R(1, 5)) == 2,
     "variación: unión final {m < −3 − 2√2} ∪ {0} ∪ {m > 3 − 2√2}",
     en=S_("respuestas", "Exactamente dos: $m < -3 - 2\\sqrt{2}$"))
V.ok(-6 < -3 - 2 * s2 and float(-3 - 2 * s2) > -5.83 and n_sol(f, -6) == 2 and soluciones(f, -6) == [-2, -1],
     "variación, «Si se obtuvo»: con m = −6 hay dos soluciones negativas, −2 y −1",
     )

# ---- transferencia: |4^x − 5·2^x + 4| = m·2^x -----------------------------------------------
ft = t**2 - 5 * t + 4
It = sp.expand(ft - m * t)
IIt = sp.expand(ft + m * t)
Lt = 1
V.ok(sp.expand(It - (t**2 - (5 + m) * t + 4)) == 0 and sp.expand(IIt - (t**2 - (5 - m) * t + 4)) == 0
     and sp.factor(ft) == (t - 1) * (t - 4) and sp.simplify(4**x - (2**x)**2) == 0,
     "transferencia: con t = 2ˣ, 4ˣ = t² y la ecuación es |t² − 5t + 4| = mt",
     en=S_("respuestas", "$t = 2^x > 0$ y $4^x = t^2$"))
tr_muestras = {R(1, 10): 4, R(1, 2): 4, R(9, 10): 4, 1: 3, R(11, 10): 2, 3: 2, 0: 2, -1: 0, -4: 0}
V.ok(all(n_sol(ft, mv, t) == n for mv, n in tr_muestras.items()) and soluciones(ft, 0, t) == [1, 4]
     and soluciones(ft, 1, t)[1] == 2,
     "transferencia: conteo exacto en t > 0: 4 soluciones ⇔ 0 < m < 1; 3 en m = 1 (raíz doble t = 2); 0 si m < 0",
     en=S_("respuestas", "Con $m = 0$: $t = 1$ o $t = 4$, dos soluciones."))
V.ok(sp.discriminant(It, t) == sp.expand((5 + m)**2 - 16) and sp.expand((5 + m)**2 - 16 - (m + 1) * (m + 9)) == 0
     and sp.Poly(It, t).all_coeffs()[2] == 4,
     "transferencia (I): D = (5 + m)² − 16 = (m + 1)(m + 9) > 0 para m > 0; suma y producto positivos",
     en=S_("respuestas", "(I): $D_{\\,\\mathrm{I}} = (5 + m)^2 - 16 > 0$"))
V.ok(sp.discriminant(IIt, t) == sp.expand((5 - m)**2 - 16) and sp.Poly(IIt, t).all_coeffs()[2] == 4,
     "transferencia (II): D = (5 − m)² − 16, suma 5 − m y producto 4",
     en=S_("respuestas", "(II): $D_{\\,\\mathrm{II}} = (5 - m)^2 - 16 > 0$ y $5 - m > 0$"))
V.ok(sp.Intersection(sp.solveset((5 - m)**2 > 16, m, domain=sp.S.Reals), sp.Interval.open(-sp.oo, 5)) == sp.Interval.open(-sp.oo, 1)
     and sp.Intersection(sp.Interval.open(0, sp.oo), sp.Interval.open(-sp.oo, 1)) == sp.Interval.open(0, 1),
     "transferencia: 5 − m > 4 ⇔ m < 1; con m > 0, 0 < m < 1",
     en=S_("respuestas", "$5 - m > 4 \\iff m < 1$"))
for mv in (R(1, 10), R(1, 2), R(9, 10)):
    ts = soluciones(ft, mv, t)
    xs = [sp.log(z, 2) for z in ts]
    V.ok(len(ts) == 4 and sp.simplify(sp.prod(ts) - 16) == 0 and sp.simplify(sum(xs) - 4) == 0
         and sp.simplify(sum(2**(-2 * xx) for xx in xs) - (mv**2 + 17) / 8) == 0,
         f"transferencia, m = {mv}: producto de t = 16, Σxᵢ = 4 y Σ2^(−2xᵢ) = (m² + 17)/8 con las raíces reales",
         en=[S_("respuestas", "Productos de raíces: $t_1 t_2 = 4$ en (I)"),
             S_("respuestas", "$2^{x_1 + x_2 + x_3 + x_4} = t_1 t_2 t_3 t_4 = 16 = 2^4$")] if mv == R(1, 10) else None)
V.ok(sp.simplify(2**(-2 * x) - 1 / (2**x)**2) == 0 and sp.simplify((S**2 - 2 * 4) / 4**2 - (S**2 - 8) / 16) == 0
     and all(sp.simplify(sum(1 / z**2 for z in sp.roots(sp.Poly(Pq.subs(m, R(1, 10)), t), multiple=True))
                         - ((5 + s * R(1, 10))**2 - 8) / 16) == 0
             for Pq, s in ((It, 1), (IIt, -1))),
     "transferencia: 2^(−2x) = 1/t² y, por pareja, (S² − 8)/16 con S = 5 ± m",
     en=S_("respuestas", "$2^{-2x_i} = \\dfrac{1}{t_i^2}$"))
V.ok(sp.expand(((5 + m)**2 - 8) / 16 + ((5 - m)**2 - 8) / 16 - (m**2 + 17) / 8) == 0,
     "transferencia: Σ = [(5 + m)² − 8 + (5 − m)² − 8]/16 = (m² + 17)/8",
     en=S_("respuestas", "\\Ini[Suma:]{\\sum_{i=1}^{4} 2^{-2x_i}}"))
V.ok(sp.expand((5 + m)**2 + (5 - m)**2 - (50 + 2 * m**2)) == 0 and sp.expand((50 + 2 * m**2 - 16) / 16 - (m**2 + 17) / 8) == 0,
     "transferencia: (5 + m)² + (5 − m)² = 50 + 2m² y (50 + 2m² − 16)/16 = (m² + 17)/8",
     en=S_("respuestas", "\\Sig{= \\dfrac{50 + 2m^2 - 16}{16} = \\dfrac{m^2 + 17}{8}}"))
V.ok(sp.log(16, 2) == 4 and sp.Integer(2)**4 == 16,
     "transferencia, «Si se obtuvo»: log₂ 16 = 4",
     )
V.ok(sm != (m**2 + 17) / 8 and Lt != L, "transferencia: ninguna respuesta coincide con la del oficial")

# ---- combinada: |x³ − 5x + 2| = mx con m > 0 (idea del oficial + ALG.AMGM de tres términos) ----------------
# Con |x² − 7x + 4| = m|x| se resolvería sin AM-GM (discriminante de
# x² − (7 ± m)x + 4) y sin el filtro de signo. Con una cúbica no hay discriminante de bachillerato: el umbral
# t = 3 lo da la desigualdad de las medias con tres términos, y la raíz negativa de cada cúbica se descarta.
fc = x**3 - 5 * x + 2
p_, q_ = V.simbolos("p_ q_", positive=True)
tc, = V.simbolos("tc")


def raices_reales(pol):
    """Raíces reales EXACTAS (racionales o CRootOf) de un polinomio en x."""
    return sp.Poly(sp.expand(pol), x).real_roots()


def sol_c(mv):
    """Soluciones EXACTAS de |fc(x)| = mv·x: raíces reales de fc = ±mv·x filtradas por la ecuación original.
    En una raíz r de fc − s·mv·x vale fc(r) = s·mv·r, luego |fc(r)| = mv·|r| y la ecuación pide mv·|r| = mv·r."""
    sol = set()
    for signo in (1, -1):
        for r in raices_reales(fc - signo * mv * x):
            if r > 0:
                sol.add(r)
    return sorted(sol, key=lambda z: float(z))


def n_c(mv):
    return len(sol_c(mv))


def n_num(mv):
    """Conteo numérico independiente: cambios de signo de |fc(x)| − m·x en una malla fina (sin tangencias)."""
    import numpy as np
    xs = np.linspace(-60, 60, 2400001)
    h = np.abs(xs**3 - 5 * xs + 2) - float(mv) * xs
    return int(np.sum(h[:-1] * h[1:] < 0))


def esperado_c(mv):
    return 4 if mv < 2 else (3 if mv == 2 else 2)


def tpos(tv):
    """Raíces positivas (exactas) de g(x) = x³ − t·x + 2."""
    return sorted({r for r in raices_reales(x**3 - tv * x + 2) if r > 0}, key=float)


mc_ = (R(1, 100), R(1, 2), R(3, 4), 1, R(19, 10), R(199, 100))
mg_ = (R(201, 100), 3, 5, 6, 20)

# (1) signo de las soluciones, x = 0 y la división entre x
V.ok(fc.subs(x, 0) == 2 and sp.Abs(fc.subs(x, 0)) != 0
     and all(z > 0 for mv in mc_ + (2,) + mg_ for z in sol_c(mv))
     and all(len([r for r in raices_reales(fc - s_ * mv * x) if r < 0]) == 1 for mv in mc_ + mg_ for s_ in (1, -1))
     and all(mv * r < 0 for mv in (R(1, 2), 1, 3) for s_ in (1, -1)
             for r in raices_reales(fc - s_ * mv * x) if r < 0),
     "combinada: |f(0)| = 2 ≠ 0; con m > 0 toda solución es positiva (y la raíz negativa de cada f = ±mx se rechaza)",
     en=S_("respuestas:combinada", r"y $x = 0$ no lo es, pues $|f(0)| = 2 \ne 0$"))
V.ok(sp.simplify(sp.Abs(fc.subs(x, p_)) / p_ - sp.Abs(sp.expand(fc.subs(x, p_) / p_))) == 0
     and sp.expand(fc / x - (x**2 + 2 / x - 5)) == 0
     and all(sp.Abs(fc.subs(x, z)) / z == sp.Abs(z**2 + 2 / z - 5) for z in (R(1, 3), R(1, 2), R(1), R(2), R(7, 2))),
     "combinada: para x > 0, |x³ − 5x + 2|/x = |x² + 2/x − 5| (identidad con x > 0 y 5 muestras)",
     en=S_("respuestas:combinada", r"Para $x > 0$, al dividir entre $x$"))
V.ok(all(sp.solveset(sp.Eq(sp.Abs(tc - 5), mv), tc, domain=sp.S.Reals) == {5 - mv, 5 + mv} and 5 + mv != 5 - mv
         for mv in (R(1, 10), 1, 2, 7))
     and all(sp.Abs(z**2 + 2 / z - 5) == mv for mv in (R(1, 2), 1) for z in sol_c(mv) if z.is_Rational),
     "combinada: con m > 0, |t − 5| = m ⇔ t = 5 ± m, dos valores distintos",
     en=S_("respuestas:combinada", r"la ecuación es $|t - 5| = m$"))

# la cota t ≥ 3 por AM-GM de tres términos (la de dos no sirve)
V.ok(sp.simplify(x**2 * (2 / x) - 2 * x) == 0 and sp.diff(2 * x, x) != 0
     and sp.simplify(x**2 * (1 / x) * (1 / x)) == 1 and sp.simplify(1 / x + 1 / x - 2 / x) == 0,
     "combinada: x²·(2/x) = 2x no es constante; con 2/x = 1/x + 1/x el producto x²·(1/x)·(1/x) = 1",
     en=S_("respuestas:combinada", r"La cota de dos términos no sirve, pues"))
V.ok(sp.factor(p_**2 + 2 / p_ - 3) == (p_ - 1)**2 * (p_ + 2) / p_
     and sp.solveset(sp.Eq(p_**2 + 2 / p_, 3), p_, domain=sp.Interval.open(0, sp.oo)) == {1}
     and sp.simplify(3 * sp.cbrt(p_**2 * (1 / p_) * (1 / p_)) - 3) == 0
     and sp.solveset(sp.Eq(p_**2, 1 / p_), p_, domain=sp.Interval.open(0, sp.oo)) == {1}
     and all(z**2 + 2 / z >= 3 for z in (R(1, 10), R(1, 2), R(9, 10), 1, R(11, 10), 2, 5)),
     "combinada: t − 3 = (x − 1)²(x + 2)/x ≥ 0 para x > 0 (prueba independiente de la cota de las medias), igualdad solo en x = 1",
     en=S_("respuestas:combinada", r"\Ini{t}{= x^2 + \dfrac{1}{x} + \dfrac{1}{x}"))
V.ok(all(tpos(tv) == [] for tv in (-4, 0, 1, R(5, 2), R(299, 100)))
     and tpos(3) == [1] and sp.factor(x**3 - 3 * x + 2) == (x - 1)**2 * (x + 2),
     "combinada: si t < 3 ninguna x > 0 da t (muestras), y t = 3 solo con x = 1 (x³ − 3x + 2 = (x − 1)²(x + 2))",
     en=S_("respuestas:combinada", r"Si $t < 3$, ninguna"))

# las x que dan cada t: g(x) = x³ − tx + 2 = 0, y sus tres raíces si t > 3
V.ok(sp.expand(x * (x**2 + 2 / x - tc) - (x**3 - tc * x + 2)) == 0
     and all(set(tpos(tv)) == {z for z in raices_reales(x**3 - tv * x + 2) if z > 0 and abs(sp.N(z**2 + 2 / z - tv, 50)) < 1e-40}
             for tv in (3, 4, R(17, 4), 7)),
     "combinada: x² + 2/x = t ⇔ x³ − tx + 2 = 0 para x ≠ 0",
     en=S_("respuestas:combinada", r"Dado $t$, las $x$ con"))
gt = x**3 - tc * x + 2
V.ok(gt.subs(x, 0) == 2 and sp.expand(gt.subs(x, 1) - (3 - tc)) == 0
     and sp.limit(gt.subs(tc, 4), x, -sp.oo) == -sp.oo and sp.limit(gt.subs(tc, 4), x, sp.oo) == sp.oo
     and sp.Poly(gt, x).LC() == 1 and sp.Poly(gt, x).degree() == 3
     and all(sp.Poly(x**3 - tv * x + 2, x).count_roots(-1000, 0) == 1
             and sp.Poly(x**3 - tv * x + 2, x).count_roots(0, 1) == 1
             and sp.Poly(x**3 - tv * x + 2, x).count_roots(1, 1000) == 1
             for tv in (R(301, 100), 4, R(17, 4), 6, 7, 25)),
     "combinada: g(0) = 2, g(1) = 3 − t, término dominante x³; con t > 3 una raíz en (−∞, 0), otra en (0, 1) y otra en (1, +∞)",
     en=S_("respuestas:combinada", r"Si $t > 3$: $g(0) = 2 > 0$"))
V.ok(all(len(raices_reales(x**3 - tv * x + 2)) == 3 and len([r for r in raices_reales(x**3 - tv * x + 2) if r < 0]) == 1
         and len(tpos(tv)) == 2 for tv in (R(301, 100), 4, R(17, 4), 6, 7, 25))
     and all(mv * r < 0 for mv in (R(1, 2), 1) for r in raices_reales(fc - mv * x) if r < 0),
     "combinada: a lo sumo tres raíces; con t > 3 son una negativa (rechazada: mx < 0) y dos positivas, que son soluciones",
     en=S_("respuestas:combinada", r"Una cúbica tiene a lo sumo tres raíces"))
V.ok(sp.solveset(5 + m > 3, m, domain=sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.oo)
     and all(len(tpos(5 + mv)) == 2 for mv in mc_ + (2,) + mg_),
     "combinada: t = 5 + m > 5 > 3 da siempre dos soluciones (muestras de m > 0)",
     en=S_("respuestas:combinada", r"$t = 5 + m > 5 > 3$"))
V.ok(sp.solveset(5 - m > 3, m, domain=sp.S.Reals) == sp.Interval.open(-sp.oo, 2)
     and all(len(tpos(5 - mv)) == 2 for mv in mc_) and tpos(5 - 2) == [1]
     and all(len(tpos(5 - mv)) == 0 for mv in mg_),
     "combinada: t = 5 − m da dos soluciones si m < 2, una (x = 1) si m = 2 y ninguna si m > 2 (también con t ≤ 0)",
     en=S_("respuestas:combinada", r"$t = 5 - m$ da dos soluciones si"))
# conteo total, exacto y numérico independiente
V.ok(all(n_c(mv) == esperado_c(mv) for mv in mc_ + (2,) + mg_ + (400,))
     and all(n_num(mv) == esperado_c(mv) for mv in (R(1, 100), R(1, 2), 1, R(19, 10), R(201, 100), 5, 20, 400))
     and all(set(sol_c(mv)) == set(tpos(5 + mv)) | set(tpos(5 - mv)) and not set(tpos(5 + mv)) & set(tpos(5 - mv))
             for mv in mc_)
     and sorted(sol_c(2), key=float)[1] == 1,
     "combinada: conteo exacto (y numérico independiente) de |x³ − 5x + 2| = mx: 4 ⇔ 0 < m < 2 (m = 2 da 3, con x = 1; m > 2, 2); las de 5 + m y 5 − m no se repiten",
     en=S_("respuestas:combinada", r"Cada solución da un solo $t$"))
V.ok([(x**3 - 6 * x + 2).subs(x, v) for v in (0, 1, 3)] == [2, -3, 11]
     and [(x**3 - 4 * x + 2).subs(x, v) for v in (0, 1, 2)] == [2, -1, 2]
     and sp.expand(fc - x - (x**3 - 6 * x + 2)) == 0 and sp.expand(fc + x - (x**3 - 4 * x + 2)) == 0 and n_c(1) == 4,
     "combinada: con m = 1, x³ − 6x + 2 vale 2, −3, 11 en 0, 1, 3 y x³ − 4x + 2 vale 2, −1, 2 en 0, 1, 2: cuatro soluciones",
     en=S_("respuestas:combinada", r"Comprobación con $m = 1$"))

# (2) pq(p + q) = 2 en cada pareja del mismo signo de f
V.ok(sp.expand(fc / x - (x**2 + 2 / x) + 5) == 0
     and all(sp.sign(fc.subs(x, z).evalf(50)) == sp.sign(sp.N(z**2 + 2 / z - 5, 50))
             and abs(sp.N(sp.Abs(z**2 + 2 / z - 5) - mv, 50)) < 1e-40 for mv in (R(1, 2), 1, 3) for z in sol_c(mv)),
     "combinada: f(x)/x = t − 5; en cada solución vale m si f > 0 y −m si f < 0, así que el signo de f fija t",
     en=S_("respuestas:combinada", r"(2) Como $f(x) = \pm mx \ne 0$"))
V.ok(sp.expand((p_**2 + 2 / p_ - q_**2 - 2 / q_) - ((p_**2 - q_**2) - (2 / q_ - 2 / p_))) == 0
     and sp.simplify(2 / q_ - 2 / p_ - 2 * (p_ - q_) / (p_ * q_)) == 0,
     "combinada: p² + 2/p = q² + 2/q ⇔ p² − q² = 2/q − 2/p = 2(p − q)/(pq)",
     en=S_("respuestas:combinada", r"\Ini{p^2 - q^2}"))
_parejas = []
for mv in (R(1, 100), R(1, 2), R(3, 4), 1, R(19, 10), 2, 3, 20):
    for grupo in (tpos(5 + mv), tpos(5 - mv)):
        if len(grupo) == 2:
            _parejas.append(grupo)
V.ok(sp.simplify((p_ - q_) * (p_ + q_) - 2 * (p_ - q_) / (p_ * q_) - (p_ - q_) * (p_ * q_ * (p_ + q_) - 2) / (p_ * q_)) == 0
     and len(_parejas) == 13
     and all(abs(sp.N(pp * qq * (pp + qq) - 2, 60)) < 1e-50 for pp, qq in _parejas)
     and all(sp.sign(fc.subs(x, pp).evalf(50)) == sp.sign(fc.subs(x, qq).evalf(50)) for pp, qq in _parejas)
     and all(abs(sp.N(pp * qq * (pp + qq) - 2, 50)) > R(1, 100)
             for pp in sol_c(1) for qq in sol_c(1)
             if pp != qq and sp.sign(fc.subs(x, pp).evalf(50)) != sp.sign(fc.subs(x, qq).evalf(50))),
     "combinada: (p − q)(p + q) − 2(p − q)/(pq) = (p − q)(pq(p + q) − 2)/(pq); pq(p + q) = 2 en las 13 parejas de 8 valores de m, y no con signos distintos",
     en=S_("respuestas:combinada", r"y, como $p \ne q$"))
q34 = (sp.sqrt(65) - 1) / 4
V.ok(fc.subs(x, R(1, 2)) == R(-3, 8) == -R(3, 4) * R(1, 2) and R(1, 8) - R(5, 2) + 2 == R(-3, 8)
     and 5 - R(3, 4) == R(17, 4) == R(1, 2)**2 + 2 / R(1, 2) and R(1, 2) in sol_c(R(3, 4)),
     "combinada: con m = 3/4, f(1/2) = −3/8 = −(3/4)(1/2) y t(1/2) = 17/4 = 5 − 3/4",
     en=S_("respuestas:combinada", r"Comprobación con $m = \frac{3}{4}$"))
V.ok(sp.expand((2 * x - 1) * (2 * x**2 + x - 8) - (4 * x**3 - 17 * x + 8)) == 0
     and sp.expand(4 * (fc + R(3, 4) * x) - (4 * x**3 - 17 * x + 8)) == 0
     and sp.expand(2 * q34**2 + q34 - 8) == 0 and q34 > 0
     and any(abs(sp.N(z - q34, 50)) < 1e-40 for z in sol_c(R(3, 4)))
     and sp.simplify(R(1, 2) * q34 * (R(1, 2) + q34) - (q34 + 2 * q34**2) / 4) == 0
     and sp.simplify((q34 + 2 * q34**2) / 4 - 2) == 0
     and sp.sign(sp.N(fc.subs(x, q34))) == -1,
     "combinada: 4x³ − 17x + 8 = (2x − 1)(2x² + x − 8), q = (√65 − 1)/4 es solución (f(q) < 0) y (1/2)q(1/2 + q) = (q + 2q²)/4 = 2",
     en=S_("respuestas:combinada", r"Su pareja es la otra raíz positiva"))
V.ok(sp.simplify(sp.cbrt(2)**2 - 2 / sp.cbrt(2)) == 0
     and sp.simplify(sp.cbrt(2)**2 + 2 / sp.cbrt(2) - 2 * sp.cbrt(4)) == 0
     and abs(float(2 * sp.cbrt(4)) - 3.17) < 0.005 and 2 * sp.cbrt(4) > 3
     and 5 - 2 * sp.cbrt(4) < R(19, 10) < 2
     and (x**3 - (5 - R(19, 10)) * x + 2).subs(x, 1) == R(-1, 10) and 5 - R(19, 10) == R(31, 10)
     and len(tpos(R(31, 10))) == 2 and n_c(R(19, 10)) == 4,
     "combinada, «Si se obtuvo 0 < m < 5 − 2∛4»: en x = ∛2, x² = 2/x y t = 2∛4 ≈ 3.17 > 3; con m = 19/10 (> 5 − 2∛4) hay cuatro soluciones")
# El filtro de signo importa: sin él se contarían seis raíces reales con 0 < m < 2
V.ok(all(len(raices_reales(fc - mv * x)) + len(raices_reales(fc + mv * x)) == 6 for mv in mc_)
     and all(n_c(mv) == 4 for mv in mc_),
     "combinada: con 0 < m < 2 las dos cúbicas f = ±mx tienen seis raíces reales; las dos negativas no son soluciones")
# Ninguna respuesta nueva coincide con la clave de un oficial, ni adelanta la de otro (claves normalizadas)
import csv  # noqa: E402


def _nc(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves_todas = {r_["id"]: [_nc(tk) for tk in r_["clave"].split("|")]
                 for r_ in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
V.ok(len(_claves_todas) == 125
     and not any(tk in ("0<m<2", "m<2", "pq(p+q)=2") or "pq(p+q)" in tk for cl in _claves_todas.values() for tk in cl),
     "combinada: «0 < m < 2» y «pq(p + q) = 2» no figuran en la clave de ningún oficial (125 claves)")
V.ok(len({"0<m<2", "pq(p+q)=2"} & {"0<m<4-2\\sqrt{3}", "20/9", "m<1", "0<m<1", "4", "m<-3-2\\sqrt{2}", "(m^2+17)/8"}) == 0,
     "combinada: sus respuestas no coinciden con las de las otras prácticas de este oficial (gemela, variación, transferencia)")
# AM-GM imprescindible (sin discriminante ni t = x + c/x), filtro de signo, letras sin doble sentido
_pr = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
_rc = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8").split(r"\begin{SolucionPractica}{combinada}")[1]
V.ok(r"m\,|x|" not in _pr and r"|x^3 - 5x + 2| = mx" in _pr
     and "CUA.DISC" not in _rc and "ALG.AMGM" in _rc and r"\dfrac{4}{x}" not in _rc and "discriminante" not in _rc
     and "con $A = " not in _rc and "no se resuelve en" not in _rc and "La negativa no es solución" in _rc,
     "combinada: |x³ − 5x + 2| = mx, sin discriminante ni t = x + 4/x; AM-GM citada; filtro de signo explícito; sin «A = » ni «no se resuelve en»")

# =============================================================================================
# 5. Figura (figuras/solucion.tex)
# =============================================================================================
V.ok(sp.simplify(0.171573 - float(L)) < 1e-6 and abs(0.171573 - float(L)) < 1e-6,
     "figura: la recta discontinua tiene pendiente 3 − 2√2 ≈ 0.171573")
pt = (s2, 3 * s2 - 4)
V.ok(sp.simplify(sp.Abs(f.subs(x, pt[0])) - pt[1]) == 0 and sp.simplify(L * pt[0] - pt[1]) == 0
     and abs(float(pt[0]) - 1.4142) < 1e-4 and abs(float(pt[1]) - 0.2426) < 1e-4,
     "figura: punto de tangencia (√2, 3√2 − 4) ≈ (1.4142, 0.2426) sobre |f| y sobre la recta límite")
ptsf = [(0.9156, 0.09156), (1.1298, 0.11298), (1.7702, 0.17702), (2.1844, 0.21844)]
ok_f = all(abs(float(sp.Abs(f.subs(x, px))) - py) < 2e-4 and abs(0.1 * px - py) < 1e-5 for px, py in ptsf)
V.ok(ok_f and sorted(px for px, _ in ptsf) == [px for px, _ in ptsf]
     and all(-0.25 < px < 3.0 and -0.15 < py < 2.15 for px, py in ptsf) and abs(float(f.subs(x, 0)) - 2) == 0,
     "figura: las cuatro soluciones con m = 1/10 caen sobre |f| y sobre y = x/10, dentro de la ventana [−0.25, 3] × [−0.15, 2.15]")
V.ok(abs(float(sp.Rational(1, 4)) - float(-f.subs(x, R(3, 2)))) == 0 and max(float(f.subs(x, 3)), 2) == 2,
     "figura: el tramo reflejado mide 1/4 en x = 3/2 y f(3) = 2 cabe en la ventana")

# =============================================================================================
# 6. Registro y justificaciones
# =============================================================================================
_textos = {n: (Path(__file__).parent / f"{n}.tex").read_text(encoding="utf-8")
           for n in ("solucion", "respuestas", "practica", "enunciado")}
_textos["figura"] = (Path(__file__).parent / "figuras" / "solucion.tex").read_text(encoding="utf-8")
V.ok(not any(re.search(r"joroba", tx, re.I) for tx in _textos.values()),
     "registro: «tramo reflejado» en lugar de «joroba» en todos los archivos del ítem")
V.ok("D_{\\,\\mathrm{I}} = 0$ o suma" not in _textos["respuestas"]
     and "el vértice está entre las raíces" not in _textos["solucion"],
     "el texto no contiene «D_I = 0 o suma positiva» ni «el vértice está entre las raíces»")

V.fin()
