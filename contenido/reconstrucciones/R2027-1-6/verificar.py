"""Verificación de R26 · MEXT 2027 · Sección 1 · Pregunta 6 (R2027-1-6), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (c = 2 = e^(k ln t) con k = 1) y la clave consensuada de
     contenido/reconstrucciones/reconstrucciones.csv (V.clave), con la solución obtenida resolviendo la ecuación
     sobre el dominio t > 0, no copiada de la Solución;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (dominio, equivalencias);
  3. la Discusión (c = e^(k ln t) en general, con un contraejemplo por hipótesis: c ≤ 0, k = 0, k par sin
     dominio), la matemática detrás (dominios de las dos composiciones), «Lo que te llevas», la Trampa y las
     citas a otros problemas, contra su enunciado y su clave oficial;
  4. la práctica gemela: mismo esqueleto (potencia de e con ln t en el exponente, dominio t > 0 que además
     descarta una raíz), respuesta única y limpia, su solución, los «Si se obtuvo» y V.clave_ajena con el \\Valor
     impreso en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2027-1-6/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402
import claves_oficiales as K  # noqa: E402
import reconstrucciones as R  # noqa: E402

V = Item(__file__)
t, y, u = V.simbolos("t y u")
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
tp = sp.Symbol("tp", positive=True)        # t en el dominio de ln t
kk = sp.Symbol("kk", real=True, nonzero=True)
cp = sp.Symbol("cp", positive=True)
POS = sp.Interval.open(0, sp.oo)


def existe_ln(v):
    """ln v es un número real (v en el dominio del logaritmo natural)."""
    w = sp.log(v)
    return w.is_finite is True and w.is_real is True


def datos_de(texto, origen):
    """(c, k) de la ecuación «c = e^{k ln t}» tal como se imprime (k = 1 si no lleva coeficiente); fórmulas entre
    $…$ (practica.tex) o entre \\(…\\) (columna «enunciado» del CSV). None si no hay exactamente una."""
    hallados = re.findall(r"If (?:\$|\\\()(\d+) = e\^\{(\d*)\\ln t\}(?:\$|\\\))", texto)
    if not V.ok(len(hallados) == 1, f"{origen}: el texto tiene una sola ecuación c = e^(k ln t)"):
        return None, None
    c, k = hallados[0]
    return sp.Integer(c), sp.Integer(k or 1)


def resolver(c, k):
    """Soluciones reales de c = e^(k ln t): solo t con ln t real, es decir, t > 0; en (0, ∞), e^(k ln t) = t^k."""
    return sp.solveset(sp.Eq(t**k, c), t, POS)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
# Los datos salen de la columna «enunciado» del CSV, con la que V.fin() coteja enunciado.tex palabra por palabra.
C_DATO, K_DATO = datos_de(V.fila["enunciado"], "enunciado")    # «If \(2 = e^{\ln t}\)»: c = 2, k = 1
V.ok((C_DATO, K_DATO) == (2, 1), "datos del enunciado: 2 = e^(ln t), es decir, c = 2 y k = 1")
V.ok(not existe_ln(0) and not existe_ln(-2) and not existe_ln(-sp.Rational(1, 3)) and existe_ln(sp.Rational(1, 5))
     and all(existe_ln(v) for v in (1, 2, 7)),
     "dominio: ln t es real para t > 0 (1/5, 1, 2, 7) y no lo es para t ≤ 0 (0, −1/3, −2)",
     en=("solucion", "Dominio: $t > 0$"))
V.ok(sp.simplify(sp.exp(sp.log(tp)) - tp) == 0 and sp.exp(sp.log(sp.Rational(3, 7), evaluate=False)) == sp.Rational(3, 7),
     "para todo t > 0, e^(ln t) = t (caso b = e de b^(log_b x) = x)",
     en=("solucion", "Para todo $t > 0$: $e^{\\ln t} = t$"))
sol = resolver(C_DATO, K_DATO)
V.ok(sol == sp.FiniteSet(2) and sp.solveset(sp.Eq(sp.exp(sp.log(tp)), C_DATO), tp, POS) == sol,
     "en t > 0, la ecuación 2 = e^(ln t) equivale a 2 = t y su única solución es t = 2",
     en=("solucion", "La ecuación $2 = e^{\\ln t}$ equivale a $2 = t$"))
t_sol = list(sol)[0]
V.confirmar("solucion", "t", t_sol)
V.ok(t_sol > 0 and existe_ln(t_sol), "t = 2 > 0 está en el dominio de ln t",
     en=("solucion", "el valor está en el dominio"))
V.ok(sp.exp(sp.log(t_sol)) == C_DATO, "comprobación: e^(ln 2) = 2", en=("solucion", "Comprobación: $e^{\\ln 2} = 2$"))
V.clave([t_sol])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: c = e^(k ln t), k ≠ 0, t > 0
V.ok(sp.simplify(sp.exp(kk * sp.log(tp)) - tp**kk) == 0 and sp.simplify(sp.exp(kk * u) - sp.exp(u)**kk) == 0,
     "generalización: para t > 0 y k real, e^(k ln t) = (e^(ln t))^k = t^k",
     en=("solucion", "e^{k\\ln t} = \\left(e^{\\ln t}\\right)^k = t^k"))
V.ok(sp.exp(kk * sp.log(tp)).is_positive and resolver(-2, 1) == sp.EmptySet and resolver(0, 3) == sp.EmptySet
     and resolver(-5, -2) == sp.EmptySet,
     "generalización: e^(k ln t) > 0, así que con c ≤ 0 no hay solución (c = −2, k = 1; c = 0, k = 3; c = −5, k = −2)",
     en=("solucion", "Si $c \\le 0$, no hay solución"))
raiz = cp**(1 / kk)
deriv = sp.diff(tp**kk, tp)
V.ok(raiz.is_positive and sp.simplify(raiz**kk - cp) == 0
     and sp.simplify(deriv - kk * tp**(kk - 1)) == 0 and (tp**(kk - 1)).is_positive,
     "generalización, en general: si c > 0, t = c^(1/k) > 0 cumple t^k = c, y d(t^k)/dt = k·t^(k−1) tiene el signo "
     "fijo de k ≠ 0 en (0, ∞): t ↦ t^k es estrictamente monótona y la solución es única",
     en=("solucion", "Si $c > 0$, la única solución es $t = c^{1/k}$"))
ejemplos = {(2, 1): 2, (9, 2): 3, (8, 3): 2, (4, -2): sp.Rational(1, 2), (sp.Rational(1, 8), -1): 8, (5, 2): sp.sqrt(5)}
V.ok(all(resolver(c, k) == sp.FiniteSet(v) and v == sp.S(c)**(sp.Integer(1) / k) for (c, k), v in ejemplos.items()),
     "generalización, ejemplos: la única solución de c = e^(k ln t) es c^(1/k) para (c, k) = (2, 1), (9, 2), (8, 3), "
     "(4, −2), (1/8, −1), (5, 2)")
V.ok(sp.Integer(C_DATO)**sp.Rational(1, K_DATO) == t_sol,
     "generalización: con los datos del enunciado (c = 2, k = 1), c^(1/k) = 2^(1/1) = 2 es la solución del problema",
     en=("solucion", "Aquí $c = 2$ y $k = 1$"))
# Contraejemplo de la hipótesis «dominio»: con c > 0 y k par, t^k = c tiene también −c^(1/k), cuyo logaritmo no existe
V.ok(sp.solveset(sp.Eq(t**2, 5), t, sp.S.Reals) == sp.FiniteSet(sp.sqrt(5), -sp.sqrt(5))
     and sp.solveset(sp.Eq(t**4, 16), t, sp.S.Reals) == sp.FiniteSet(2, -2)
     and not existe_ln(-sp.sqrt(5)) and not existe_ln(-2)
     and resolver(5, 2) == sp.FiniteSet(sp.sqrt(5)) and resolver(16, 4) == sp.FiniteSet(2),
     "hipótesis «t > 0»: con c > 0 y k par, t^k = c tiene además −c^(1/k) (t² = 5: ±√5; t⁴ = 16: ±2), que el "
     "dominio descarta")
# Contraejemplo de la hipótesis «c > 0» en esa frase: con c ≤ 0 y k par, t^k = c no tiene raíces reales
V.ok(sp.solveset(sp.Eq(t**2, -4), t, sp.S.Reals) == sp.EmptySet
     and sp.solveset(sp.Eq(t**4, -1), t, sp.S.Reals) == sp.EmptySet
     and sp.solveset(sp.Eq(t**2, 0), t, sp.S.Reals) == sp.FiniteSet(0),
     "hipótesis «c > 0»: con k par y c < 0 no hay raíz real (t² = −4, t⁴ = −1); con c = 0 la única es t = 0, sin "
     "raíz negativa")
# Contraejemplo de la hipótesis «k ≠ 0»
V.ok(sp.exp(0 * sp.log(tp)) == 1 and all(sp.exp(0 * sp.log(v)) == 1 for v in (sp.Rational(1, 2), 1, 2, 10))
     and resolver(1, 0) == POS and resolver(2, 0) == sp.EmptySet and resolver(sp.Rational(1, 3), 0) == sp.EmptySet,
     "hipótesis «k ≠ 0»: con k = 0, e^(0·ln t) = 1 para todo t > 0; c = 1 admite todo t > 0 y c = 2 o 1/3, ninguno")

# 2.2 La matemática detrás
V.ok(sp.log(sp.exp(y)) == y and all(sp.log(sp.exp(v)) == v for v in (-3, 0, sp.Rational(5, 2)))
     and sp.exp(y).is_positive,
     "para todo y real, e^y > 0 y ln(e^y) = y (también y = −3, 0, 5/2)",
     en=("solucion", "$\\ln\\left(e^y\\right) = y$ para todo $y$ real"))
V.ok(sp.simplify(sp.exp(sp.log(tp)) - tp) == 0 and not existe_ln(0) and not existe_ln(-1) and not existe_ln(-sp.pi),
     "e^(ln t) = t para t > 0; para t ≤ 0 (0, −1, −π) ln t no es real",
     en=("solucion", "$e^{\\ln t} = t$ solo para $t > 0$"))
V.ok(resolver(-2, 1) == sp.EmptySet and sp.solveset(sp.Eq(t, -2), t, sp.S.Reals) == sp.FiniteSet(-2) and not existe_ln(-2),
     "−2 = e^(ln t) no tiene solución en t > 0, aunque t = −2 resolvería t = −2 sin el dominio (ln(−2) no es real)")
e23 = OFICIALES["B2023-1-1"]
X = sp.Symbol("X", positive=True)
sol23 = sp.solveset(sp.Eq(sp.log(X) / sp.log(81), sp.Rational(5, 8)), X, POS)
sol_oficial23 = sp.simplify(L.a_sympy(e23["clave"].strip(), {}))
V.ok("\\log_{81} X = \\dfrac{5}{8}" in e23["enunciado"] and "81^{5/8}" in e23["metodo"]
     and len(sol23) == 1 and sp.simplify(list(sol23)[0] - sp.Integer(81)**sp.Rational(5, 8)) == 0
     and sp.simplify(sp.Integer(81)**sp.Rational(5, 8) - sol_oficial23) == 0,
     "cita B2023-1-1: la ecuación es log_81 X = 5/8, equivale a X = 81^(5/8) y ese valor es su clave oficial")
sol23_tex = Path(__file__).resolve().parents[2] / "oficiales" / "B2023-1-1" / "solucion.tex"
V.ok("X = 81^{5/8}" in sol23_tex.read_text(encoding="utf-8"),
     "cita B2023-1-1: su Solución pasa a la forma exponencial X = 81^(5/8)")
e15 = OFICIALES["B2015-1-3"]
sol15_tex = (Path(__file__).resolve().parents[2] / "oficiales" / "B2015-1-3" / "solucion.tex").read_text(encoding="utf-8")
xx = sp.Symbol("xx", real=True)
arg15 = xx + sp.sqrt(xx**2 + 1)
renglones15 = [r for r in sol15_tex.splitlines() if r.startswith("\\F{")]
V.ok("y = \\log_{2}(x + \\sqrt{x^{2} + 1})" in e15["enunciado"]
     and len(renglones15) >= 2 and renglones15[0].startswith("\\F{Dominio")
     and "2^y = 2^{\\log_2\\left(x + \\sqrt{x^2 + 1}\\right)} = x + \\sqrt{x^2 + 1}" in renglones15[1]
     and sp.simplify(2**(sp.log(arg15, 2)) - arg15) == 0,
     "cita B2015-1-3: y = log_2(x + √(x² + 1)); en su Solución, tras el dominio, 2^y = 2^(log_2 v) = v (base 2, "
     "v = x + √(x² + 1) > 0) elimina el logaritmo")

# 2.3 «Lo que te llevas»
bb = sp.Symbol("bb", positive=True)
V.ok(sp.simplify(sp.expand_log(sp.log(bb**y)) / sp.log(bb) - y) == 0
     and all(sp.simplify(sp.log(sp.Integer(b0)**v, b0) - v) == 0 for b0 in (2, 10) for v in (-3, sp.Rational(1, 2), 4)),
     "regla 1, en general: para b > 0, b ≠ 1 e y real, log_b(b^y) = ln(b^y)/ln b = y (ejemplos con b = 2, 10)")
V.ok(all(sp.Integer(b0)**sp.log(xv, b0) == xv for b0 in (2, 10) for xv in (sp.Rational(1, 3), 5))
     and all(not existe_ln(v) for v in (0, -5)),
     "regla 1: b^(log_b x) = x para x > 0 (b = 2, 10; x = 1/3, 5); log_b x = ln x/ln b no existe si x ≤ 0 (x = 0, −5)")
V.ok(sp.log(5) / sp.log(1) == sp.zoo and sp.log(1) == 0,
     "hipótesis «b ≠ 1» de la regla 1: ln 1 = 0 y log_1 x = ln x/ln 1 no está definido")
V.ok((sp.Integer(-4)**sp.Rational(1, 2)).is_real is False,
     "hipótesis «b > 0» de la regla 1: con b = −4, b^(1/2) = 2i no es real y b^y no define una función real")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.solveset(sp.Eq(sp.exp(u), C_DATO), u, sp.S.Reals) == sp.FiniteSet(sp.log(2)) and sp.log(2) != sp.exp(2),
     "Trampa: e^u = 2 da u = ln 2, no e²")
V.ok(sp.solveset(sp.Eq(sp.log(tp), sp.log(2)), tp, POS) == sp.FiniteSet(2),
     "Trampa: ln t = ln 2 con ln inyectiva da t = 2")
t_mal = sp.exp(sp.exp(2))
V.ok(sp.exp(sp.log(t_mal)) == t_mal and sp.exp(2) > 7 and t_mal > sp.exp(7) and sp.exp(7) > 1000 and t_mal != C_DATO,
     "Trampa, comprobación: con t = e^(e²), e^(ln t) = e^(e²) > e^7 > 1000 (e² > 7), lejos de 2; con t = 2 vale 2")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
C_G, K_G = datos_de((Path(__file__).resolve().parent / "practica.tex").read_text(encoding="utf-8"),
                    "gemela")                # «If $6 = e^{2\ln t}$»: c = 6, k = 2
V.ok((C_G, K_G) == (6, 2), "datos de la gemela: 6 = e^(2 ln t), es decir, c = 6 y k = 2")
V.ok(not existe_ln(0) and not existe_ln(-1) and existe_ln(3), "gemela: dominio t > 0",
     en=("respuestas", "Dominio: $t > 0$"))
V.ok(sp.simplify(sp.exp(K_G * sp.log(tp)) - sp.exp(sp.log(tp**K_G))) == 0
     and sp.simplify(sp.exp(sp.log(tp**K_G)) - tp**K_G) == 0 and (tp**K_G).is_positive,
     "gemela: e^(2 ln t) = e^(ln t²) = t², con t² > 0",
     en=("respuestas", "e^{2\\ln t} = e^{\\ln t^2} = t^2"))
V.ok(sp.solveset(sp.Eq(sp.exp(K_G * sp.log(tp)), C_G), tp, POS) == resolver(C_G, K_G),
     "gemela: 6 = e^(2 ln t) equivale a t² = 6 con t > 0",
     en=("respuestas", "La ecuación $6 = e^{2\\ln t}$ equivale a"))
raices_g = sp.solveset(sp.Eq(t**K_G, C_G), t, sp.S.Reals)
V.ok(raices_g == sp.FiniteSet(sp.sqrt(C_G), -sp.sqrt(C_G)) and len(raices_g) == 2,
     "gemela: t² = 6 tiene las dos raíces ±√6",
     en=("respuestas", "tiene las raíces $\\sqrt{6}$ y $-\\sqrt{6}$"))
sol_g = resolver(C_G, K_G)
V.ok(len(sol_g) == 1 and sol_g.is_subset(raices_g) and all(v < 0 and not existe_ln(v) for v in raices_g - sol_g),
     "gemela: de las dos raíces, la negativa queda fuera del dominio y la única solución es la positiva "
     "(respuesta única)",
     en=("respuestas", "queda fuera del dominio: $t = \\sqrt{6}$"))
tg = list(sol_g)[0]
V.ok(tg > 0 and existe_ln(tg) and tg.is_Pow and tg.exp == sp.Rational(1, 2) and tg.base.is_Integer
     and tg**2 == C_G,
     "gemela: la respuesta, √6, es positiva, está en el dominio y es un radical limpio, √n con n entero "
     "(su cuadrado es 6)")
V.ok(sp.simplify(K_G * sp.log(tg) - sp.log(C_G)) == 0 and sp.simplify(sp.exp(K_G * sp.log(tg)) - C_G) == 0,
     "gemela, comprobación: 2 ln √6 = ln 6 y e^(2 ln √6) = 6",
     en=("respuestas", "Comprobación: $e^{2\\ln\\sqrt{6}} = e^{\\ln 6} = 6$"))
sobrantes_g = raices_g - sol_g
V.ok(sobrantes_g == sp.FiniteSet(-tg) and all(not existe_ln(v) for v in sobrantes_g),
     "gemela, «Si se obtuvo ±√6»: lo que sobra al resolver t² = 6 sin el dominio es exactamente −√6, cuyo "
     "logaritmo no existe",
     en=("respuestas", "$t = \\pm\\sqrt{6}$"))
t_lineal = sp.solveset(sp.Eq(K_G * t, C_G), t, POS)
V.ok(t_lineal == sp.FiniteSet(3) and all(sp.simplify(sp.exp(K_G * sp.log(v)) - C_G) != 0 for v in t_lineal)
     and sp.simplify(sp.exp(K_G * sp.log(tp)) - sp.exp(sp.log(tp))**K_G) == 0,
     "gemela, «Si se obtuvo 3»: sale de 2t = 6; pero e^(2 ln t) = (e^(ln t))² = t² y e^(2 ln 3) = 9 ≠ 6")
raices_dato = sp.solveset(sp.Eq(t**K_DATO, C_DATO), t, sp.S.Reals)
V.ok(None not in (C_G, K_G, C_DATO, K_DATO) and C_G != C_DATO and K_G != K_DATO and K_G % 2 == 0
     and not raices_g.is_subset(POS) and raices_dato.is_subset(POS),
     "gemela: el mismo esqueleto c = e^(k ln t) se reconoce en los dos textos, con otros números (c y k distintos); "
     "con k par el dominio t > 0 descarta una raíz de t^k = c, cosa que en el original (k = 1) no ocurre")
V.ok(tg != t_sol, "gemela: su respuesta √6 es distinta de la del problema")
# La respuesta impresa de la gemela frente a la clave de esta reconstrucción (reconstrucciones.csv), por valor; la
# clave del problema, 2, es también la de varios oficiales, y este renglón nombra el choque con la pieza propia.
impresa_g = dict(K.respuestas_de_practicas((Path(__file__).resolve().parent / "respuestas.tex")
                                           .read_text(encoding="utf-8"))).get("gemela", [])
propia = [K.valor_comparable(c) for c in R.clave(V.fila)]
choca = len(impresa_g) == len(propia) and all(K.iguales(K.valor_comparable(a), b) for a, b in zip(impresa_g, propia))
V.ok(bool(impresa_g) and not choca,
     f"gemela: su respuesta impresa {impresa_g} no es la clave de esta reconstrucción"
     + (f" (coincide con {V.fila['id']})" if choca else ""))
V.clave_ajena([tg])

V.fin()
