"""Verificación de R9 · MEXT 2022 · Sección 1 · Pregunta 3 (R2022-1-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv (V.clave), con las casillas
     deducidas de los datos del enunciado por logaritmos (ln b − ln a > 0, ln a de signo cualquiera) y
     contrastadas con una búsqueda directa sobre pares 0 < a < b de todo tipo (ambos menores que 1, a < 1 < b,
     ambos mayores que 1, a = 1, muy cercanos);
  2. cada equivalencia de la Solución, comprobada en esa misma rejilla de pares y de valores de x, junto con el
     argumento general (signo de la pendiente del exponente);
  3. la Discusión (generalización con m y n reales y sus casos a = b y a > b, método directo, método general por
     logaritmos con cotas positivas cualesquiera, monotonía de u ↦ c^u con c ≠ 1 y las citas a otros problemas
     contra su enunciado, su solución y su clave oficial), la Trampa y «Lo que te llevas», en simbólico en el caso
     general, con la rejilla como contraste y un contraejemplo por hipótesis;
  4. la práctica gemela: misma estructura (exponente de las cotas igual a la suma de los números que acompañan
     a x), respuesta deducida de su enunciado, única y limpia, su solución y V.clave_ajena con los \\Valor
     impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2022-1-3/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, m, n, la = V.simbolos("x m n la")           # la = ln a: cualquier signo
L, d = V.simbolos("L d", positive=True)       # L = ln b − ln a > 0; d = b − a > 0
ap, bp = V.simbolos("ap bp", positive=True)   # a y b positivos, para las identidades entre potencias
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}

# Pares 0 < a < b de todos los tipos y rejilla de x de cuarto en cuarto entre −6 y 6.
PARES = [(Fr(1, 3), Fr(1, 2)), (Fr(1, 2), Fr(3)), (Fr(2), Fr(5)), (Fr(3, 2), Fr(7, 4)), (Fr(1), Fr(2)),
         (Fr(9, 10), Fr(1))]
XS = [Fr(k, 4) for k in range(-24, 25)]


def pot(c, u):
    """c^u: exacto si u es entero; si no, en coma flotante. Con c ≠ 1 y bases positivas, las igualdades entre
    estas potencias y las cotas solo se dan con exponentes enteros en la rejilla, así que no hay empates dudosos."""
    u = Fr(u)
    if u.denominator == 1:
        return Fr(c) ** int(u)
    return float(c) ** float(u)


def equivalentes(*preds, pares=PARES, xs=XS):
    """Las condiciones dan el mismo valor de verdad en todos los pares y todos los x de la rejilla."""
    return all(len({bool(p(a, b, t)) for p in preds}) == 1 for a, b in pares for t in xs)


def ln(q):
    """Logaritmo natural exacto de un racional."""
    q = Fr(q)
    return sp.log(sp.Rational(q.numerator, q.denominator))


def conjunto(pred, a, b, xs=XS):
    return [t for t in xs if pred(a, b, t)]


# Datos del enunciado: cotas a^K0 y b^K0, miembro central a^(x+M0) b^(N0−x).
M0, N0, K0 = 1, 2, 3


def E(a, b, t, mm=M0, nn=N0):
    """Miembro central a^(x+m) b^(n−x); en el problema, m = M0 y n = N0."""
    return pot(a, t + mm) * pot(b, nn - t)


# =============================================================================================
# 1. Solución (solucion.tex): las casillas, deducidas de los datos
# =============================================================================================
# Datos: cotas a^K0 y b^K0, miembro central a^(x+M0) b^(N0−x). Con ln (estrictamente creciente) y lb = la + L:
lb = la + L
lnE = (x + M0) * la + (N0 - x) * lb
g_izq = sp.expand(lnE - K0 * la)     # a^K0 ≤ E  ⟺  g_izq ≥ 0
g_der = sp.expand(K0 * lb - lnE)     # E ≤ b^K0  ⟺  g_der ≥ 0
c2 = sp.solve(g_izq, x)[0]
c1 = sp.solve(g_der, x)[0]
V.ok(sp.diff(g_izq, x).is_negative and sp.diff(g_der, x).is_positive and g_izq.subs(x, c2) == 0
     and g_der.subs(x, c1) == 0 and c1 < c2,
     f"con L = ln b − ln a > 0: a³ ≤ E ⟺ (2 − x)L ≥ 0 ⟺ x ≤ {c2}, y E ≤ b³ ⟺ (x + 1)L ≥ 0 ⟺ x ≥ {c1} "
     "(pendientes −L < 0 y L > 0), cualquiera que sea el signo de ln a")
original = lambda a, b, t: pot(a, K0) <= E(a, b, t) <= pot(b, K0)  # noqa: E731
V.ok(all(conjunto(original, a, b) == [t for t in XS if c1 <= t <= c2] for a, b in PARES),
     f"búsqueda directa: para cada par 0 < a < b de la rejilla, los x que cumplen a³ ≤ a^(x+1) b^(2−x) ≤ b³ son "
     f"exactamente los de {c1} ≤ x ≤ {c2}",
     en=("solucion", "Las dos a la vez: \\M{-1 \\le x \\le 2}"))
V.clave([c1, c2])

V.ok((ap**3).is_positive and (bp**3).is_positive,
     "a > 0 y b > 0 dan a³ > 0 y b³ > 0", en=("solucion", "de donde $a^3 > 0$ y $b^3 > 0$"))
V.ok(sp.simplify((ap + d) / ap - 1).is_positive and all(b / a > 1 for a, b in PARES),
     "con 0 < a < b (b = a + d, d > 0), r = b/a = 1 + d/a > 1", en=("solucion", "se tiene $r > 1$"))
# Desigualdad de la izquierda
V.ok(sp.simplify(sp.powsimp(ap**(x + 1) * bp**(2 - x) / ap**3 - ap**(x - 2) * bp**(2 - x), force=True)) == 0
     and equivalentes(lambda a, b, t: pot(a, 3) <= E(a, b, t),
                      lambda a, b, t: 1 <= pot(a, t - 2) * pot(b, 2 - t)),
     "izquierda: a^(x+1) b^(2−x)/a³ = a^(x−2) b^(2−x), y a³ ≤ E ⟺ 1 ≤ a^(x−2) b^(2−x) en toda la rejilla",
     en=("solucion", "a^3 \\le a^{x+1} b^{2-x} \\iff 1 \\le a^{x-2} b^{2-x}"))
V.ok(equivalentes(lambda a, b, t: pot(b / a, 2 - t) >= 1, lambda a, b, t: 2 - t >= 0, lambda a, b, t: t <= 2)
     and sp.expand((2 - x) * L).coeff(x, 1).is_negative,
     "izquierda: con r > 1, r^(2−x) ≥ 1 ⟺ 2 − x ≥ 0 ⟺ x ≤ 2 (ln r^(2−x) = (2 − x) ln r con ln r > 0)",
     en=("solucion", "r^{2-x} \\ge 1 = r^{0} \\iff 2 - x \\ge 0 \\iff x \\le 2"))
# Desigualdad de la derecha
V.ok(sp.simplify(sp.powsimp(ap**(x + 1) * bp**(2 - x) / bp**3 - ap**(x + 1) * bp**(-1 - x), force=True)) == 0
     and equivalentes(lambda a, b, t: E(a, b, t) <= pot(b, 3),
                      lambda a, b, t: pot(a, t + 1) * pot(b, -1 - t) <= 1),
     "derecha: a^(x+1) b^(2−x)/b³ = a^(x+1) b^(−1−x), y E ≤ b³ ⟺ a^(x+1) b^(−1−x) ≤ 1 en toda la rejilla",
     en=("solucion", "a^{x+1} b^{2-x} \\le b^3 \\iff a^{x+1} b^{-1-x} \\le 1"))
V.ok(equivalentes(lambda a, b, t: pot(b / a, -(t + 1)) <= 1, lambda a, b, t: 1 <= pot(b / a, t + 1),
                  lambda a, b, t: t + 1 >= 0, lambda a, b, t: t >= -1)
     and sp.expand((x + 1) * L).coeff(x, 1).is_positive,
     "derecha: con r > 1, r^(−(x+1)) ≤ 1 ⟺ 1 ≤ r^(x+1) ⟺ x + 1 ≥ 0 ⟺ x ≥ −1",
     en=[("solucion", "r^{-(x+1)} \\le 1 \\iff 1 \\le r^{x+1}"),
         ("solucion", "r^{x+1} \\ge 1 \\iff x + 1 \\ge 0 \\iff x \\ge -1")])
V.ok(all(E(a, b, c1) == pot(b, 3) and E(a, b, c2) == pot(a, 3) for a, b in PARES)
     and sp.simplify(ap**(c1 + 1) * bp**(2 - c1) - bp**3) == 0 and sp.simplify(ap**(c2 + 1) * bp**(2 - c2) - ap**3) == 0,
     "comprobación: con x = −1 el miembro central es a⁰b³ = b³ y con x = 2 es a³b⁰ = a³",
     en=("solucion", "Comprobación: con $x = -1$, $a^{0} b^{3} = b^3$"))

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: a^(m+n) ≤ a^(x+m) b^(n−x) ≤ b^(m+n), con m y n reales
V.ok(K0 == M0 + N0 and c1 == -M0 and c2 == N0,
     f"generalización: en el enunciado el exponente de las cotas, {K0}, es la suma {M0} + {N0} de los números que "
     f"acompañan a x, y los extremos son −m = {-M0} y n = {N0}")
lnG = (x + m) * la + (n - x) * lb
gi = sp.expand(lnG - (m + n) * la)     # = (n − x) L
gd = sp.expand((m + n) * lb - lnG)     # = (x + m) L
V.ok(sp.expand(gi - (n - x) * L) == 0 and sp.expand(gd - (x + m) * L) == 0
     and sp.solve(gi, x) == [n] and sp.solve(gd, x) == [-m],
     "generalización, caso general: a^(m+n) ≤ a^(x+m) b^(n−x) ⟺ (n − x)L ≥ 0 ⟺ x ≤ n, y "
     "a^(x+m) b^(n−x) ≤ b^(m+n) ⟺ (x + m)L ≥ 0 ⟺ x ≥ −m, con L = ln b − ln a > 0",
     en=[("solucion", "a^{m+n} \\le a^{x+m} b^{n-x} \\iff 1 \\le r^{n-x} \\iff x \\le n"),
         ("solucion", "a^{x+m} b^{n-x} \\le b^{m+n} \\iff r^{-(x+m)} \\le 1 \\iff x \\ge -m")])
MN = [(1, 2), (3, 1), (-1, 4), (Fr(1, 2), Fr(3, 2)), (0, 3), (1, -3), (2, -2)]


def gen_pred(mm, nn):
    return lambda a, b, t: pot(a, mm + nn) <= E(a, b, t, mm, nn) <= pot(b, mm + nn)


ok_gen = all(conjunto(gen_pred(mm, nn), a, b) == [t for t in XS if -mm <= t <= nn] for mm, nn in MN for a, b in PARES)
V.ok(ok_gen and conjunto(gen_pred(1, -3), Fr(1, 2), Fr(3)) == [] and conjunto(gen_pred(2, -2), Fr(2), Fr(5)) == [-2],
     "generalización: en la rejilla, el conjunto es −m ≤ x ≤ n para (m, n) = (1, 2), (3, 1), (−1, 4), (1/2, 3/2), "
     "(0, 3), (1, −3) y (2, −2); vacío con m + n < 0 y un solo punto con m + n = 0",
     en=("solucion", "Las dos a la vez: \\M{-m \\le x \\le n}; aquí $m = 1$ y $n = 2$"))
# Hipótesis a < b: con a = b todo x cumple; con a > b el conjunto es n ≤ x ≤ −m
IGUALES = [(Fr(1, 2), Fr(1, 2)), (Fr(3), Fr(3))]
MAYORES = [(Fr(1, 2), Fr(1, 3)), (Fr(3), Fr(1, 2)), (Fr(5), Fr(2))]
# Con a = b, el miembro central es a^(x+m) a^(n−x) = a^(m+n) para todo x (ley de los exponentes, en simbólico),
# y en la rejilla se comprueba en los x con exponentes enteros, donde el cálculo es exacto.
ok_ig = sp.powsimp(ap**(x + m) * ap**(n - x)) == ap**(m + n) \
    and all(conjunto(gen_pred(mm, nn), a, b, [t for t in XS if Fr(t + mm).denominator == 1]) ==
            [t for t in XS if Fr(t + mm).denominator == 1] for mm, nn in MN for a, b in IGUALES)
ok_may = all(conjunto(gen_pred(mm, nn), a, b) == [t for t in XS if nn <= t <= -mm] for mm, nn in MN for a, b in MAYORES)
# Caso general 0 < b < a, en simbólico: ln b = ln a − L con L > 0 y los dos exponentes se factorizan.
lb_may = la - L
lnG_may = (x + m) * la + (n - x) * lb_may
gi_may = sp.expand(lnG_may - (m + n) * la)       # a^(m+n) ≤ E  ⟺  gi_may ≥ 0
gd_may = sp.expand((m + n) * lb_may - lnG_may)   # E ≤ b^(m+n)  ⟺  gd_may ≥ 0
V.ok(sp.expand(gi_may - (x - n) * L) == 0 and sp.expand(gd_may + (x + m) * L) == 0
     and sp.diff(gi_may, x).is_positive and sp.diff(gd_may, x).is_negative
     and sp.solve(gi_may, x) == [n] and sp.solve(gd_may, x) == [-m],
     "generalización, 0 < b < a (ln b = ln a − L, L > 0): a^(m+n) ≤ E ⟺ (x − n)L ≥ 0 ⟺ x ≥ n y "
     "E ≤ b^(m+n) ⟺ −(x + m)L ≥ 0 ⟺ x ≤ −m; el conjunto es n ≤ x ≤ −m")
V.ok(sp.expand(lnG.subs(L, 0) - (m + n) * la) == 0,
     "generalización, a = b (L = 0): ln del miembro central = (m + n) ln a para todo x, y los tres miembros coinciden")
V.ok(ok_ig and ok_may and all(conjunto(gen_pred(1, 2), a, b) == [] for a, b in MAYORES)
     and conjunto(gen_pred(1, -3), Fr(5), Fr(2)) == [t for t in XS if -3 <= t <= -1],
     "generalización, hipótesis a < b: con a = b todo x de la rejilla cumple la desigualdad; con a > b el conjunto "
     "es n ≤ x ≤ −m (vacío para m = 1, n = 2 porque 2 > −1; [−3, −1] para m = 1, n = −3)")

# 2.2 Método directo
V.ok(sp.simplify(sp.powsimp(ap**(x + 1) * bp**(2 - x) - ap * bp**2 * (ap / bp)**x, force=True)) == 0
     and sp.simplify(sp.expand_power_base(ap * bp**2 * (ap / bp)**x, force=True) - ap**(x + 1) * bp**(2 - x)) == 0,
     "método directo: a^(x+1) b^(2−x) = ab²(a/b)^x para a, b > 0",
     en=("solucion", "E(x) = a^{x+1} b^{2-x} = ab^2\\left(\\dfrac{a}{b}\\right)^{x}"))
E_sim = ap**(x + 1) * bp**(2 - x)
V.ok(E_sim.subs(x, c1) == bp**3 and E_sim.subs(x, c2) == ap**3
     and (x + 1).subs(x, c1) == 0 and (2 - x).subs(x, c2) == 0,
     "método directo: E(−1) = b³ y E(2) = a³ (x = −1 anula el exponente de a y x = 2 el de b)",
     en=("solucion", "$E(-1) = b^3$ y $E(2) = a^3$"))
decrece = all(E(a, b, t) > E(a, b, t + Fr(1, 4)) for a, b in PARES for t in XS[:-1])
V.ok(decrece and sp.diff((x + 1) * la + (2 - x) * lb, x) == -L
     and equivalentes(lambda a, b, t: E(a, b, t) <= E(a, b, -1), lambda a, b, t: t >= -1)
     and equivalentes(lambda a, b, t: E(a, b, t) >= E(a, b, 2), lambda a, b, t: t <= 2),
     "método directo: E es estrictamente decreciente ((ln E)' = ln a − ln b = −L < 0), E(x) ≤ E(−1) ⟺ x ≥ −1 y "
     "E(x) ≥ E(2) ⟺ x ≤ 2",
     en=("solucion", "$E$ es estrictamente decreciente"))
# 2.3 Método general (logaritmos)
V.ok(sp.expand(lnE - (la + 2 * lb - x * L)) == 0,
     "método general: ln E = (x + 1) ln a + (2 − x) ln b = ln a + 2 ln b − xL",
     en=[("solucion", "(x+1)\\ln a + (2-x)\\ln b}"), ("solucion", "\\Sig{= \\ln a + 2\\ln b - xL}")])
# Justificación del primer renglón: ln de un producto y de una potencia, con a, b > 0 (sin forzar: SymPy solo
# separa el logaritmo si los supuestos lo permiten). Contraejemplo de la hipótesis: con a = b = −1, el producto
# (−1)(−1) = 1 tiene ln 1 = 0, pero ln(−1) no es real, y lo mismo con (−1)^2 = 1 frente a 2 ln(−1).
V.ok(sp.expand(sp.expand_log(sp.log(ap**(x + M0) * bp**(N0 - x))) - ((x + M0) * sp.log(ap) + (N0 - x) * sp.log(bp))) == 0
     and sp.log(sp.Integer(-1) * sp.Integer(-1)) == 0 and sp.log(sp.Integer(-1) ** 2) == 0
     and not sp.log(sp.Integer(-1)).is_real,
     "método general, primer renglón: con a, b > 0, ln(a^(x+1) b^(2−x)) = (x + 1) ln a + (2 − x) ln b (ln de un "
     "producto y de una potencia); contraejemplo de la hipótesis a, b > 0: ln((−1)(−1)) = ln((−1)²) = 0 está "
     "definido y ln(−1) no es real",
     en=("solucion", "$\\ln$ de un producto y de una potencia, con $a, b > 0$"))
V.ok(sp.expand((la + 2 * lb - x * L - K0 * la) - (2 * L - x * L)) == 0 and sp.solve(2 * L - x * L, x) == [c2]
     and L.is_positive,
     "método general: 3 ln a ≤ ln E ⟺ 2L − xL ≥ 0 ⟺ xL ≤ 2L ⟺ x ≤ 2 (2 ln b − 2 ln a = 2L, se divide entre L > 0)",
     en=("solucion", "3\\ln a \\le \\ln E(x) \\iff xL \\le 2L \\iff x \\le 2"))
V.ok(sp.expand((K0 * lb - (la + 2 * lb - x * L)) - (x * L + L)) == 0 and sp.solve(x * L + L, x) == [c1]
     and L.is_positive,
     "método general: ln E ≤ 3 ln b ⟺ xL + L ≥ 0 ⟺ −L ≤ xL ⟺ x ≥ −1",
     en=("solucion", "\\ln E(x) \\le 3\\ln b \\iff -L \\le xL \\iff x \\ge -1"))
V.ok(ln(Fr(1, 3)) < 0 and ln(Fr(1, 2)) < 0 and ln(Fr(1, 2)) - ln(Fr(1, 3)) > 0
     and conjunto(original, Fr(1, 3), Fr(1, 2)) == [t for t in XS if -1 <= t <= 2],
     "método general: con a = 1/3 y b = 1/2, ln a y ln b son negativos, L > 0, y la solución sigue siendo [−1, 2]")
# Cotas positivas cualesquiera P ≤ E(x) ≤ Q: con lP = ln P y lQ = ln Q, cada mitad es lineal en x con pendiente
# −L < 0, así que despeja x entre (ln a + 2 ln b − ln Q)/L y (ln a + 2 ln b − ln P)/L.
lP, lQ = V.simbolos("lP lQ")
h_izq = sp.expand(lnE - lP)          # P ≤ E  ⟺  h_izq ≥ 0
h_der = sp.expand(lQ - lnE)          # E ≤ Q  ⟺  h_der ≥ 0
x_sup = (la + 2 * lb - lP) / L
x_inf = (la + 2 * lb - lQ) / L
V.ok(sp.Poly(h_izq, x).degree() == 1 and sp.Poly(h_der, x).degree() == 1
     and sp.diff(h_izq, x) == -L and sp.diff(h_der, x) == L
     and sp.simplify(h_izq.subs(x, x_sup)) == 0 and sp.simplify(h_der.subs(x, x_inf)) == 0
     and sp.expand(h_izq - L * (x_sup - x)) == 0 and sp.expand(h_der - L * (x - x_inf)) == 0
     and sp.expand(x_sup.subs(lP, K0 * la) - c2) == 0 and sp.expand(x_inf.subs(lQ, K0 * lb) - c1) == 0,
     "método general con cotas positivas cualesquiera P y Q: P ≤ E ⟺ L·((ln a + 2 ln b − ln P)/L − x) ≥ 0 ⟺ "
     "x ≤ (ln a + 2 ln b − ln P)/L, y E ≤ Q ⟺ x ≥ (ln a + 2 ln b − ln Q)/L; con P = a³ y Q = b³ da −1 y 2")
V.ok(not sp.log(-1).is_real and all(-1 <= E(a, b, t) for a, b in PARES for t in XS),
     "método general, hipótesis cotas positivas: con P = −1 no existe ln P real y P ≤ E se cumple para todo x")
# 2.4 La matemática detrás: monotonía estricta de u ↦ c^u con c > 0 y c ≠ 1
u, v = V.simbolos("u v")
cp, h = V.simbolos("cp h", positive=True)            # cp = base positiva; h = v − u > 0
lcp = V.simbolos("lcp", positive=True)[0]            # ln c > 0  (c > 1)
lcn = V.simbolos("lcn", negative=True)[0]            # ln c < 0  (0 < c < 1)
# c^v / c^u = c^(v−u) y ln c^(v−u) = (v − u) ln c: con v > u, el signo es el de ln c.
V.ok(sp.simplify(sp.powsimp(cp**v / cp**u) - cp**(v - u)) == 0
     and sp.expand_log(sp.log(cp**h), force=True) == h * sp.log(cp)
     and (h * lcp).is_positive and (h * lcn).is_negative
     and sp.log(sp.Integer(1)) == 0 and (h * sp.log(sp.Integer(1))) == 0,
     "con c > 0 y v > u: ln(c^v / c^u) = (v − u) ln c, positivo si c > 1 (creciente), negativo si 0 < c < 1 "
     "(decreciente) y nulo si c = 1 (constante)")
U1, V1 = 2, 1                                       # exponentes del contraejemplo con c = 1
w = V.simbolos("w")[0]                              # w = v − u
NO_NEG, NO_POS = sp.Interval(0, sp.oo), sp.Interval(-sp.oo, 0)
V.ok(sp.solve_univariate_inequality(w * lcp >= 0, w, relational=False) == NO_NEG
     and sp.solve_univariate_inequality(w * lcn >= 0, w, relational=False) == NO_POS
     and pot(1, U1) <= pot(1, V1) and U1 > V1,
     "con c ≠ 1: c^u ≤ c^v ⟺ (v − u) ln c ≥ 0 ⟺ u ≤ v si c > 1 y u ≥ v si 0 < c < 1; contraejemplo de la hipótesis "
     f"c ≠ 1: 1^{U1} ≤ 1^{V1} se cumple aunque {U1} > {V1}")
# 2.5 La matemática detrás: citas, contra enunciado, solución y clave oficial
V.ok(sp.expand_log(sp.log(sp.Integer(2)**u, 2), force=True) == u
     and sp.Integer(2)**sp.log(ap, 2) == ap
     and sp.diff(sp.log(ap, 2), ap).is_positive and sp.diff(sp.Integer(2)**u, u).is_positive,
     "log₂ es la inversa de u ↦ 2^u (log₂ 2^u = u y 2^(log₂ s) = s para s > 0) y, como ella, es estrictamente "
     "creciente: derivadas 1/(s ln 2) > 0 y 2^u ln 2 > 0, porque 2 > 1")
o08, o14 = OFICIALES["B2008-1-3"], OFICIALES["B2014-1-4"]
s08 = (RAIZ / "contenido" / "oficiales" / "B2008-1-3" / "solucion.tex").read_text(encoding="utf-8")
s14 = (RAIZ / "contenido" / "oficiales" / "B2014-1-4" / "solucion.tex").read_text(encoding="utf-8")
V.ok("\\log_2(x + 1) \\le 3" in o08["enunciado"] and o08["clave"].replace(" ", "") == "-1|7"
     and "estrictamente creciente ($2 > 1$): conserva $\\le$" in s08 and "Dominio: $x + 1 > 0$" in s08,
     "cita B2008-1-3: inecuación log₂(x + 1) ≤ 3; su solución quita log₂ porque es creciente (2 > 1) y el extremo "
     "izquierdo, abierto, −1, sale del dominio (clave oficial −1 y 7)")
V.ok("\\log_2 x + \\log_2 (x - 2) < 4 \\log_{16} 8" in o14["enunciado"] and o14["clave"].replace(" ", "") == "2|4"
     and "estrictamente creciente ($2 > 1$): conserva $<$" in s14 and "Dominio original" in s14
     and "Intersección con el dominio $x > 2$" in s14,
     "cita B2014-1-4: su solución quita log₂ porque es creciente (2 > 1) y el extremo izquierdo, abierto, 2, sale "
     "del dominio x > 2 (clave oficial 2 y 4)")
V.ok((ap**(x + M0) * bp**(N0 - x)).is_positive
     and all(isinstance(E(a, b, t), (Fr, float)) and E(a, b, t) > 0 for a, b in PARES for t in XS),
     "a^(x+1) b^(2−x) está definida y es positiva para todo x real si a, b > 0 (en simbólico, y en la rejilla como "
     "contraste): no hay dominio que imponer")

# =============================================================================================
# 3. Trampa
# =============================================================================================
mal = [t for t in XS if t <= -1 and t <= 2]
V.ok(all(conjunto(original, a, b) != mal for a, b in PARES)
     and all(pot(a / b, 1 + Fr(1, 4)) < 1 and not (Fr(1, 4) + 1 <= 0) for a, b in PARES),
     "Trampa: «x + 1 ≤ 0» no es equivalente a (a/b)^(x+1) ≤ 1 (con base a/b < 1 se invierte), y el conjunto x ≤ −1 "
     "no es la solución")
A_T, B_T, X_T = Fr(1), Fr(2), Fr(0)                 # valores de la comprobación impresa
cota_i, centro, cota_d = pot(A_T, K0), E(A_T, B_T, X_T), pot(B_T, K0)
V.ok(original(A_T, B_T, X_T) and (cota_i, centro, cota_d) == (1, 4, 8) and cota_i <= centro <= cota_d
     and pot(A_T, X_T + M0) == 1 and pot(B_T, N0 - X_T) == 4 and not (X_T <= int(c1)),
     "Trampa, comprobación: con a = 1, b = 2, x = 0 se cumple 1 ≤ 4 ≤ 8, y x = 0 no cumple x ≤ −1")
V.ok(ln(Fr(1, 2)) < 0 and conjunto(original, Fr(1, 2), Fr(3)) == [t for t in XS if -1 <= t <= 2],
     "Trampa: ln a es negativo con a = 1/2 < 1 (dividir entre él invierte el sentido)")

# =============================================================================================
# 4. Lo que te llevas (comprobación y contraejemplo de cada hipótesis)
# =============================================================================================
US = [Fr(k, 4) for k in range(-12, 13)]
ok_r1 = all((pot(c, u) >= 1) == (u >= 0) for c in (Fr(5, 4), Fr(2), Fr(7)) for u in US) \
    and all((pot(c, u) >= 1) == (u <= 0) for c in (Fr(1, 7), Fr(1, 2), Fr(4, 5)) for u in US)
# En simbólico: ln(c^u) = u ln c y c^u ≥ 1 ⟺ u ln c ≥ 0; el signo de ln c decide.
V.ok(sp.expand_log(sp.log(cp**u), force=True) == u * sp.log(cp)
     and sp.solve_univariate_inequality(u * lcp >= 0, u, relational=False) == NO_NEG
     and sp.solve_univariate_inequality(u * lcn >= 0, u, relational=False) == NO_POS
     and sp.log(sp.Rational(5, 4)).is_positive and sp.log(sp.Rational(4, 5)).is_negative,
     "regla 1 (simbólica): ln(c^u) = u ln c, y u ln c ≥ 0 ⟺ u ≥ 0 si ln c > 0 (c > 1) y ⟺ u ≤ 0 si ln c < 0 "
     "(0 < c < 1)")
V.ok(ok_r1 and all(pot(1, w) == 1 for w in US) and [w for w in US if pot(1, w) >= 1] == US
     and sp.expand_log(sp.log(sp.Integer(1)**u), force=True) == 0,
     "regla 1 (rejilla como contraste): c > 1 da c^u ≥ 1 ⟺ u ≥ 0; 0 < c < 1 da c^u ≥ 1 ⟺ u ≤ 0; contraejemplo "
     "de c ≠ 1: con c = 1, 1^u = 1 y todo u cumple")


def mitades(a, b):
    """Para bases enteras concretas y m, n simbólicos: ln del miembro central menos ln de la cota inferior, y ln de
    la cota superior menos ln del miembro central, calculados desde las potencias, no desde ln a y ln b sueltos."""
    lnc = sp.expand(sp.expand_log(sp.log(sp.Integer(a)**(x + m) * sp.Integer(b)**(n - x)), force=True))
    return (sp.expand(lnc - sp.expand_log(sp.log(sp.Integer(a)**(m + n)), force=True)),
            sp.expand(sp.expand_log(sp.log(sp.Integer(b)**(m + n)), force=True) - lnc))


iz23, de23 = mitades(2, 3)      # 0 < a < b
iz32, de32 = mitades(3, 2)      # 0 < b < a
iz33, de33 = mitades(3, 3)      # a = b
L23 = sp.log(3) - sp.log(2)
V.ok(L23.is_positive and sp.expand(iz23 - (n - x) * L23) == 0 and sp.expand(de23 - (x + m) * L23) == 0
     and sp.solve_univariate_inequality(iz23.subs({m: 1, n: 2}) >= 0, x, relational=False) == sp.Interval(-sp.oo, 2)
     and sp.expand(iz32 + (n - x) * L23) == 0 and sp.expand(de32 + (x + m) * L23) == 0
     and iz33 == 0 and de33 == 0,
     "regla 2, sobre su enunciado con m y n simbólicos: con a = 2 < b = 3, a^(m+n) ≤ a^(x+m) b^(n−x) ⟺ "
     "(n − x) ln(3/2) ≥ 0 ⟺ x ≤ n y a^(x+m) b^(n−x) ≤ b^(m+n) ⟺ (x + m) ln(3/2) ≥ 0 ⟺ x ≥ −m; con a = 3 > b = 2 "
     "los dos signos se invierten (n ≤ x ≤ −m) y con a = b = 3 las dos diferencias son 0 (todo x)")
# Regla 3 en simbólico: con p < q (q − p = δ > 0), q/k − p/k = δ/k tiene el signo de k.
dl = V.simbolos("dl", positive=True)[0]
kp = V.simbolos("kp", positive=True)[0]
kn = V.simbolos("kn", negative=True)[0]
V.ok(sp.simplify(dl / kp).is_positive and sp.simplify(dl / kn).is_negative
     and all((Fr(3) / k < Fr(5) / k) == (k > 0) for k in (Fr(-2), Fr(-1, 3), Fr(1, 2), Fr(4))),
     "regla 3: si p < q (q = p + δ, δ > 0), q/k − p/k = δ/k es positivo si k > 0 (se conserva) y negativo si "
     "k < 0 (se invierte); en la rejilla, dividir 3 < 5 entre k")
V.ok(sp.log(bp).subs(bp, ap + d).diff(d).is_positive and all(ln(b) - ln(a) > 0 for a, b in PARES)
     and ln(Fr(9, 10)) < 0,
     "regla 3: ln es estrictamente creciente (derivada 1/(a + d) > 0), así que ln b − ln a > 0 si b > a > 0; "
     "contraejemplo del signo de ln a: ln(9/10) < 0 con 0 < 9/10 < 1")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
# Datos de la gemela, leídos de su enunciado impreso (practica.tex): cotas a^k y b^k, miembro central a^(x+m) b^(n−x).
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
voz_g = re.search(r"\\begin\{VozExamen\}(.*?)\\end\{VozExamen\}", PRACTICA, re.S)
ENUN_G = voz_g.group(1) if voz_g else ""
m_g = re.search(r"\$a\^\{(\d+)\} \\le a\^\{x\+(\d+)\} b\^\{(\d+)-x\} \\le b\^\{\1\}\$", ENUN_G)
forma_g = (m_g is not None and "$a$ and $b$" in ENUN_G and "with $a < b$" in ENUN_G
           and re.search(r"\\casilla\{1\} \\le x \\le \\casilla\{2\}", ENUN_G) is not None
           and int(m_g.group(1)) == int(m_g.group(2)) + int(m_g.group(3)))
V.ok(forma_g, "gemela: el enunciado impreso en practica.tex tiene la forma a^k ≤ a^(x+m) b^(n−x) ≤ b^k, con a < b "
     "positivos, k = m + n y casillas 1 ≤ x ≤ 2")
if not forma_g:
    V.fin()                                            # sin la forma esperada no hay datos que leer: sale con falla
EXP_COTA, MG, NG = (int(g) for g in m_g.groups())     # exponente de las cotas, m y n
lnEg = (x + MG) * la + (NG - x) * lb
gg_izq = sp.expand(lnEg - EXP_COTA * la)
gg_der = sp.expand(EXP_COTA * lb - lnEg)
g2 = sp.solve(gg_izq, x)[0]
g1 = sp.solve(gg_der, x)[0]
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
K_S = str(EXP_COTA).translate(SUP)                    # exponente de las cotas en los mensajes (a⁴, b⁴)
G1_S, G2_S = str(g1).replace("-", "−"), str(g2).replace("-", "−")
V.ok(sp.diff(gg_izq, x).is_negative and sp.diff(gg_der, x).is_positive and g1 < g2,
     f"gemela: a{K_S} ≤ E ⟺ ({NG} − x)L ≥ 0 ⟺ x ≤ {G2_S}, y E ≤ b{K_S} ⟺ (x + {MG})L ≥ 0 ⟺ x ≥ {G1_S}")
gem = lambda a, b, t: pot(a, EXP_COTA) <= E(a, b, t, MG, NG) <= pot(b, EXP_COTA)  # noqa: E731
# k = m + n en la gemela lo garantiza la comprobación de forma de arriba, y k = m + n en el enunciado original, la de la
# generalización (sección 2.1); aquí solo se prueba el conjunto de soluciones por búsqueda directa.
V.ok(all(conjunto(gem, a, b) == [t for t in XS if g1 <= t <= g2] for a, b in PARES),
     f"gemela: mismo esqueleto (el exponente de las cotas, {EXP_COTA} = {MG} + {NG}, es la suma de los números que "
     f"acompañan a x, como {K0} = {M0} + {N0}) y, por búsqueda directa, el conjunto es {G1_S} ≤ x ≤ {G2_S} en todos los pares",
     en=("respuestas", f"Las dos a la vez: \\M{{{g1} \\le x \\le {g2}}}"))
V.ok(all(b / a > 1 for a, b in PARES) and (ap**EXP_COTA).is_positive and (bp**EXP_COTA).is_positive,
     f"gemela: a{K_S} > 0, b{K_S} > 0 y r = b/a > 1",
     en=("respuestas", f"$a^{EXP_COTA} > 0$, $b^{EXP_COTA} > 0$"))
V.ok(sp.simplify(sp.powsimp(ap**(x + MG) * bp**(NG - x) / ap**EXP_COTA - ap**(x - NG) * bp**(NG - x), force=True)) == 0
     and equivalentes(lambda a, b, t: pot(a, EXP_COTA) <= E(a, b, t, MG, NG),
                      lambda a, b, t: 1 <= pot(a, t - NG) * pot(b, NG - t), lambda a, b, t: 1 <= pot(b / a, NG - t)),
     f"gemela, izquierda: a{K_S} ≤ a^(x+{MG}) b^({NG}−x) ⟺ 1 ≤ a^(x−{NG}) b^({NG}−x) = r^({NG}−x)",
     en=("respuestas", f"a^{EXP_COTA} \\le a^{{x+{MG}}} b^{{{NG}-x}} \\iff 1 \\le a^{{x-{NG}}} b^{{{NG}-x}}"))
V.ok(equivalentes(lambda a, b, t: pot(b / a, NG - t) >= 1, lambda a, b, t: NG - t >= 0, lambda a, b, t: t <= NG),
     f"gemela: r^({NG}−x) ≥ 1 ⟺ {NG} − x ≥ 0 ⟺ x ≤ {NG}",
     en=("respuestas", f"r^{{{NG}-x}} \\ge 1 \\iff {NG} - x \\ge 0"))
V.ok(sp.simplify(sp.powsimp(ap**(x + MG) * bp**(NG - x) / bp**EXP_COTA - ap**(x + MG) * bp**(-MG - x), force=True)) == 0
     and equivalentes(lambda a, b, t: E(a, b, t, MG, NG) <= pot(b, EXP_COTA),
                      lambda a, b, t: pot(a, t + MG) * pot(b, -MG - t) <= 1,
                      lambda a, b, t: pot(b / a, -(t + MG)) <= 1),
     f"gemela, derecha: a^(x+{MG}) b^({NG}−x) ≤ b{K_S} ⟺ a^(x+{MG}) b^(−{MG}−x) = r^(−(x+{MG})) ≤ 1",
     en=("respuestas", f"a^{{x+{MG}}} b^{{{NG}-x}} \\le b^{EXP_COTA} \\iff a^{{x+{MG}}} b^{{-{MG}-x}}"))
V.ok(equivalentes(lambda a, b, t: pot(b / a, -(t + MG)) <= 1, lambda a, b, t: 1 <= pot(b / a, t + MG),
                  lambda a, b, t: t + MG >= 0, lambda a, b, t: t >= -MG),
     f"gemela: r^(−(x+{MG})) ≤ 1 ⟺ 1 ≤ r^(x+{MG}) ⟺ x + {MG} ≥ 0 ⟺ x ≥ {G1_S}",
     en=[("respuestas", f"r^{{-(x+{MG})}} \\le 1 \\iff 1 \\le r^{{x+{MG}}}"),
         ("respuestas", f"r^{{x+{MG}}} \\ge 1 \\iff x + {MG} \\ge 0 \\iff x \\ge {g1}")])
V.ok(all(E(a, b, g1, MG, NG) == pot(b, EXP_COTA) and E(a, b, g2, MG, NG) == pot(a, EXP_COTA) for a, b in PARES),
     f"gemela, comprobación: con x = {G1_S} el miembro central es b{K_S} y con x = {G2_S} es a{K_S}",
     en=("respuestas", f"Comprobación: con $x = {g1}$"))
# «Si se obtuvo…»: las cifras impresas en respuestas.tex se leen y se comparan con las calculadas con los datos de practica.tex.
RESPUESTAS = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
m_s = re.search(r"\\SiSeObtuvo\{\$x \\le (-?\d+)\$\}\{.*?con \$a = (\d+)\$, \$b = (\d+)\$ y \$x = (-?\d+)\$ se cumple "
                r"\$(\d+) \\le (\d+)\^\{(\d+)\} \\cdot (\d+)\^\{(\d+)\} = (\d+) \\le (\d+)\$", RESPUESTAS)
V.ok(m_s is not None,
     "gemela, «Si se obtuvo…»: respuestas.tex imprime la comprobación con las once cifras (umbral, a, b, x, cota "
     "izquierda, las dos potencias, miembro central y cota derecha)")
if m_s is None:
    V.fin()                                            # sin la comprobación impresa no hay cifras que comparar
gi_c, ce_c, gd_c = pot(A_T, EXP_COTA), E(A_T, B_T, X_T, MG, NG), pot(B_T, EXP_COTA)
impreso_s = tuple(int(g) for g in m_s.groups())
esperado_s = (int(g1), A_T, B_T, X_T, gi_c, A_T, X_T + MG, B_T, NG - X_T, ce_c, gd_c)
V.ok(impreso_s == esperado_s and gem(A_T, B_T, X_T) and gi_c <= ce_c <= gd_c
     and not (X_T <= int(g1)) and Fr(1, 4) - g1 > 0 and all(pot(a / b, Fr(1, 4) - g1) < 1 for a, b in PARES),
     f"gemela, «Si se obtuvo x ≤ {G1_S}»: con a = {A_T}, b = {B_T}, x = {X_T} se cumple {gi_c} ≤ "
     f"{A_T}{str(X_T + MG).translate(SUP)} · {B_T}{str(NG - X_T).translate(SUP)} = {ce_c} ≤ {gd_c} y x = {X_T} no cumple "
     f"x ≤ {G1_S}; la base a/b < 1 invierte el sentido",
     en=("respuestas", f"{gi_c} \\le {A_T}^{{{X_T + MG}}} \\cdot {B_T}^{{{NG - X_T}}} = {ce_c} \\le {gd_c}"))
V.ok((g1, g2) != (c1, c2) and all(v == int(v) for v in (g1, g2)),
     f"gemela: respuesta entera ({G1_S}, {G2_S}), distinta de la del problema "
     f"({str(c1).replace('-', '−')}, {str(c2).replace('-', '−')})")
V.clave_ajena([g1, g2])

V.fin()
