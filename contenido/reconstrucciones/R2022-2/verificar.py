"""Verificación de R13 · MEXT 2022 · Sección 2 (R2022-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (las tres funciones, la expresión de (3) y el límite inferior de (4), leídos de
     enunciado.tex) y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv (V.clave), con el
     orden de (1) deducido del signo de cada diferencia a cada lado de 0, no supuesto;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (desigualdades en un intervalo,
     límites, sustitución en la integral);
  3. la Discusión (imparidad y su contraejemplo, otro límite inferior con su caso frontera, prueba por áreas,
     método directo), la Trampa, las reglas de «Lo que te llevas» con sus hipótesis y contraejemplos, y la cita;
  4. la práctica gemela, leída de practica.tex: misma estructura, respuesta única y limpia, su solución y
     V.clave_ajena con los \\Valor impresos en respuestas.tex;
  5. las coordenadas y los rótulos de la figura.

El signo de una función continua en un intervalo abierto se decide así: si no se anula en él (solveset da el
conjunto vacío), por el teorema del valor intermedio tiene el signo de su valor en el punto medio.

Uso:  python contenido/reconstrucciones/R2022-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from functools import cmp_to_key
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
t, x, n, b, u, s, a = V.simbolos("t x n b u s a")
R = sp.Rational
PI2 = sp.pi / 2
DER = sp.Interval.open(0, PI2)
IZQ = sp.Interval.open(-PI2, 0)
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}


def leer(nombre):
    return (CARPETA / nombre).read_text(encoding="utf-8")


def entre(texto, ini, fin):
    """Subcadena de texto entre la primera aparición de ini y la siguiente de fin."""
    i = texto.index(ini) + len(ini)
    return texto[i:texto.index(fin, i)]


def datos(texto):
    """Datos de un enunciado con el esqueleto del problema: las tres funciones de (1) (expresión y forma impresa),
    la expresión de (3), el denominador de su resultado y el límite inferior de la integral de (4)."""
    m = re.search(r"Consider the three functions: \$(.+?)\$, \$(.+?)\$, and \$(.+?)\$", texto)
    impresas = list(m.groups())
    funciones = {L.a_sympy(f, {}): f for f in impresas}
    inc3 = entre(texto, r"\Inciso{(3)}", r"\Inciso{(4)}")
    expr = L.a_sympy(entre(inc3, r"\lim_{n \to \infty} ", r" = \dfrac{\casilla{8}}"), {})
    den = L.a_sympy(entre(inc3, r"\dfrac{\casilla{8}}{", r"} \]"), {})
    inc4 = texto[texto.index(r"\Inciso{(4)}"):]
    lim_inf = int(re.search(r"\\int_\{(-?\d+)\}\^\{b\}", inc4).group(1))
    expr4 = L.a_sympy(entre(inc4, r"\lim_{n \to \infty} ", r"\, dx = {}"), {})
    return funciones, expr, den, lim_inf, expr4


def signo(expr, intervalo, var=t):
    """+1 o −1 si expr, continua en el intervalo abierto, no se anula en él; None si se anula o no se decide."""
    ceros = sp.solveset(sp.Eq(expr, 0), var, intervalo)
    if ceros != sp.S.EmptySet:
        return None
    v = sp.nsimplify(expr.subs(var, (intervalo.start + intervalo.end) / 2))
    return 1 if v.is_positive else (-1 if v.is_negative else None)


def signo_diferencia(D, intervalo):
    """Signo de D en un lado de 0 (intervalo (0, π/2) o (−π/2, 0)). Directo si D no se anula en él; si no se decide,
    con la derivada (Herramienta de comparación): D(0) = 0 y D' de signo constante en el lado; a la derecha D tiene el
    signo de D' y a la izquierda el contrario (teorema del valor medio en [0, t] o [t, 0]). Si tampoco se decide, con
    tan t = sin t/cos t se escribe D = N/M y su signo es el producto de los signos de N y de M."""
    directo = signo(D, intervalo)
    if directo is not None:
        return directo
    if sp.simplify(D.subs(t, 0)) != 0:
        return None
    sd = signo(sp.diff(D, t), intervalo)
    if sd is not None:
        return sd if intervalo.start == 0 else -sd
    num, den = sp.fraction(sp.together(D.subs(sp.tan(t), sp.sin(t) / sp.cos(t))))
    if den == 1:
        return None
    sn, sm = signo_diferencia(num, intervalo), signo(den, intervalo)
    return None if sn is None or sm is None else sn * sm


def ordenar(funciones, intervalo):
    """Funciones de menor a mayor en el intervalo, comparando cada par por el signo de su diferencia; lista vacía si
    el signo de alguna diferencia no se decide o el orden no es total y estricto (los V.ok que lo usan fallan)."""
    def cmp(f, g):
        sg = signo_diferencia(f - g, intervalo)
        if sg is None:
            raise ValueError(f"no se decide el signo de {f - g}")
        return sg
    try:
        orden = sorted(funciones, key=cmp_to_key(cmp))
        total = all(cmp(orden[i], orden[j]) == -1 for i in range(len(orden)) for j in range(i + 1, len(orden)))
    except ValueError:
        return []
    return orden if total else []


def numerador_limite(expr, den):
    """Casilla del numerador: lim_{n→∞} expr = N(x)/den; se calcula N = lim · den (x genérico, x ≠ 0)."""
    lim = sp.limit(expr, n, sp.oo)
    return sp.factor(sp.simplify(lim * den)), lim


def integral_hasta_b(f, a0):
    """∫_{a0}^b f dx con b > a0 (b positivo) y su límite cuando b → ∞."""
    bp = sp.Symbol("bp", positive=True)
    Ib = sp.simplify(sp.integrate(f, (x, a0, bp + a0)).subs(bp, b - a0))
    return Ib, sp.limit(Ib, b, sp.oo)


# =============================================================================================
# 1. Solución (solucion.tex), con los datos leídos del enunciado
# =============================================================================================
enun = leer("enunciado.tex")
FUN, EXPR, DEN, A0, EXPR4 = datos(enun)
f_t, f_sin, f_tcos = t, sp.sin(t), t * sp.cos(t)
V.ok(set(FUN) == {f_t, f_sin, f_tcos} and len(FUN) == 3,
     "datos: las funciones de (1) son t, sin t y t cos t (leídas de enunciado.tex)")
V.ok(all(sp.simplify(f.subs(t, -t) + f) == 0 for f in FUN) and all(f.subs(t, 0) == 0 for f in FUN),
     "las tres funciones son impares y valen 0 en t = 0")
V.ok(sp.simplify(EXPR - EXPR4) == 0, "datos: la expresión dentro de la integral de (4) es la de (3)")

orden_der = ordenar(list(FUN), DER)
orden_izq = ordenar(list(FUN), IZQ)
V.ok(orden_der == [f_tcos, f_sin, f_t] and orden_izq == orden_der[::-1],
     "orden deducido del signo de cada diferencia: t cos t < sin t < t en (0, π/2) y el inverso en (−π/2, 0)")

g = t - sp.sin(t)
h = sp.sin(t) - t * sp.cos(t)
V.ok(sp.simplify(g + h - (t - t * sp.cos(t))) == 0 and g.subs(t, 0) == 0 and h.subs(t, 0) == 0,
     "g = t − sin t, h = sin t − t cos t, g(0) = h(0) = 0 y t − t cos t = g + h")
gp, hp = sp.diff(g, t), sp.diff(h, t)
V.ok(sp.simplify(gp - (1 - sp.cos(t))) == 0 and signo(gp, DER) == 1 and signo(gp, IZQ) == 1
     and sp.solveset(sp.Eq(sp.cos(t), 1), t, sp.Interval.open(-PI2, PI2)) == {0},
     "g'(t) = 1 − cos t > 0 para 0 < |t| < π/2: cos t = 1 solo en t = 0 dentro del intervalo",
     en=("solucion", "g'(t) = 1 - \\cos t > 0"))
V.ok(sp.simplify(hp - t * sp.sin(t)) == 0
     and sp.expand(sp.cos(t) - (sp.cos(t) - t * sp.sin(t)) - t * sp.sin(t)) == 0
     and signo(hp, DER) == 1 and signo(hp, IZQ) == 1
     and signo(sp.sin(t), DER) == 1 and signo(sp.sin(t), IZQ) == -1,
     "h'(t) = cos t − (cos t − t sin t) = t sin t > 0 para 0 < |t| < π/2 (t y sin t del mismo signo)",
     en=("solucion", "h'(t) = \\cos t - (\\cos t - t\\sin t) = t\\sin t > 0"))
V.ok(signo_diferencia(g, DER) == 1 and signo_diferencia(h, DER) == 1,
     "en (0, π/2): g > 0 y h > 0, es decir, sin t < t y t cos t < sin t",
     en=("solucion", "Si $0 < t < \\frac{\\pi}{2}$: $g(t) > g(0) = 0$"))
V.ok(signo_diferencia(g, IZQ) == -1 and signo_diferencia(h, IZQ) == -1,
     "en (−π/2, 0): g < 0 y h < 0, es decir, t < sin t y sin t < t cos t (el orden se invierte)",
     en=("solucion", "Si $-\\frac{\\pi}{2} < t < 0$: $g(t) < 0$"))
V.ok(orden_der == [f_tcos, f_sin, f_t], "casillas ① a ③: t cos t < sin t < t en (0, π/2)",
     en=("solucion", "Casillas \\cnum{1} a \\cnum{3}"))
V.ok(orden_izq == [f_t, f_sin, f_tcos], "casillas ④ a ⑥: t < sin t < t cos t en (−π/2, 0)",
     en=("solucion", "Casillas \\cnum{4} a \\cnum{6}"))

# (2) Acotación de sin t / t: se divide la cadena ordenada entre t (con su signo)
cot_der = [sp.simplify(f / t) for f in orden_der]           # t > 0: el sentido se conserva
cot_izq = [sp.simplify(f / t) for f in orden_izq][::-1]     # t < 0: el sentido se invierte
V.ok(cot_der == [sp.cos(t), sp.sin(t) / t, 1] and signo(t, DER) == 1,
     "en (0, π/2): al dividir t cos t < sin t < t entre t > 0 queda cos t < sin t/t < 1",
     en=("solucion", "se divide $t\\cos t < \\sin t < t$ entre $t > 0$"))
V.ok(cot_izq == cot_der and signo(t, IZQ) == -1,
     "en (−π/2, 0): al dividir t < sin t < t cos t entre t < 0 se invierte y queda la misma cos t < sin t/t < 1",
     en=("solucion", "se divide $t < \\sin t < t\\cos t$ entre $t < 0$"))
lim_inf = sp.limit(cot_der[0], t, 0) if len(cot_der) == 3 else sp.nan     # cota inferior
lim_sup = sp.limit(cot_der[2], t, 0) if len(cot_der) == 3 else sp.nan     # cota superior
V.ok(lim_inf == sp.cos(0) == 1 and lim_sup == 1, "lim cos t = cos 0 = 1 y la cota superior es la constante 1",
     en=("solucion", "\\lim_{t \\to 0} \\cos t = \\cos 0 = 1"))
L7 = lim_inf
V.ok(lim_inf == lim_sup and sp.limit(sp.sin(t) / t, t, 0, "+") == L7 == sp.limit(sp.sin(t) / t, t, 0, "-"),
     "sándwich: las dos cotas tienden a 1, luego lim sin t/t = 1 por los dos lados (casilla ⑦)",
     en=("solucion", "\\lim_{t \\to 0} \\dfrac{\\sin t}{t} = 1}: casilla"))

# (3) El límite en n, con x fijo distinto de 0 y de −2
C8, L3 = numerador_limite(EXPR, DEN)
num3 = n * (1 + 1 / x) * sp.sin(x / n)
V.ok(sp.simplify(EXPR * (x**2 + 2 * x + 3 / n)**2 - num3) == 0
     and sp.simplify(num3 - (x + 1) * sp.sin(x / n) / (x / n)) == 0,
     "n(1 + 1/x) sin(x/n) = (x + 1)·sin(x/n)/(x/n), porque n(1 + 1/x) = n(x + 1)/x",
     en=("solucion", "n\\left(1 + \\dfrac{1}{x}\\right)\\sin\\dfrac{x}{n} = (x + 1)\\cdot"))
xs = [R(-1, 2), R(1, 3), 1, 3, -5]
npos = sp.Symbol("npos", positive=True)                # n natural: positivo
V.ok(all(sp.limit(x0 / n, n, sp.oo) == 0 and sp.solve(sp.Eq(x0 / npos, 0), npos) == [] for x0 in xs),
     "con t = x/n: t ≠ 0 y t → 0 cuando n → ∞ (x ≠ 0 fijo; ejemplos con x positivo y negativo)",
     en=("solucion", "Con $t = x/n$"))
V.ok(all(sp.limit(sp.sin(x0 / n) / (x0 / n), n, sp.oo) == L7 for x0 in xs)
     and sp.limit(sp.sin(t) / t, t, 0, "-") == 1,
     "sin(x/n)/(x/n) → 1, también con x < 0 (t → 0 por la izquierda)",
     en=("solucion", "\\lim_{n \\to \\infty} \\dfrac{\\sin(x/n)}{x/n} = 1"))
V.ok(sp.limit((x**2 + 2 * x + 3 / n)**2, n, sp.oo) == (x**2 + 2 * x)**2 == DEN
     and sp.factor(x**2 + 2 * x) == x * (x + 2) and set(sp.solve(DEN, x)) == {0, -2},
     "(x² + 2x + 3/n)² → (x² + 2x)², no nulo salvo en x = 0 y x = −2",
     en=("solucion", "\\lim_{n \\to \\infty} \\left(x^2 + 2x + \\dfrac{3}{n}\\right)^2"))
V.ok(sp.simplify(L3 - (x + 1) / (x**2 + 2 * x)**2) == 0
     and all(sp.limit(EXPR.subs(x, x0), n, sp.oo) == ((x + 1) / (x**2 + 2 * x)**2).subs(x, x0) for x0 in xs),
     "el límite de (3) es (x + 1)/(x² + 2x)² (en general y con cinco valores de x)")
V.ok(sp.simplify(C8 - (x + 1)) == 0, "casilla ⑧: el numerador del resultado es x + 1",
     en=("solucion", "Casilla \\cnum{8}: $x + 1$"))
# x = −2: el límite no es finito (el denominador tiende a 0 y el numerador a −1)
V.ok(sp.limit(EXPR.subs(x, -2), n, sp.oo) == -sp.oo and sp.limit(num3.subs(x, -2), n, sp.oo) == -1,
     "x = −2 queda fuera: el numerador tiende a −1, el denominador a 0 y el límite es −∞")

# (4) La integral impropia
f4 = sp.limit(EXPR4, n, sp.oo)
C9 = sp.factor(sp.simplify(f4 * DEN))
V.ok(A0 == 1 and sp.simplify(C9 - C8) == 0 and sp.minimum(x**2 + 2 * x, x, sp.Interval(A0, sp.oo)) == 3,
     "integrando: el límite de (3) en cada x ∈ [1, b], con x² + 2x ≥ 3 > 0; casilla ⑨ = x + 1",
     en=("solucion", "Integrando: $\\dfrac{x + 1}{(x^2 + 2x)^2}$"))
V.ok(sp.diff(x**2 + 2 * x, x) == 2 * (x + 1) and (x**2 + 2 * x).subs(x, A0) == 3,
     "u = x² + 2x, du = 2(x + 1) dx; en x = 1, u = 3, y en x = b, u = b² + 2b",
     en=("solucion", "$u = x^2 + 2x$, $du = 2(x + 1)\\,dx$; $u$ va de $3$"))
Ib, L10 = integral_hasta_b(C9 / DEN, A0)
Iu = R(1, 2) * sp.integrate(1 / u**2, (u, 3, b**2 + 2 * b))
V.ok(sp.simplify(Ib - Iu) == 0, "∫₁^b (x + 1)/(x² + 2x)² dx = ½ ∫₃^{b²+2b} du/u²",
     en=("solucion", "\\Ini{\\int_1^b \\dfrac{x + 1}{(x^2 + 2x)^2}\\,dx}"))
V.ok(sp.diff(-1 / u, u) == 1 / u**2 and sp.simplify(Iu - R(1, 2) * ((-1 / u).subs(u, b**2 + 2 * b) - (-1 / u).subs(u, 3))) == 0,
     "−1/u es primitiva de u⁻²: ½[−1/u] entre 3 y b² + 2b",
     en=("solucion", "\\Sig{= \\dfrac{1}{2}\\left[-\\dfrac{1}{u}\\right]_3^{b^2 + 2b}}"))
V.ok(sp.simplify(Ib - (R(1, 6) - 1 / (2 * (b**2 + 2 * b)))) == 0 and L10 == R(1, 6),
     "∫₁^b = 1/6 − 1/(2(b² + 2b)) → 1/6 cuando b → ∞ (casilla ⑩)",
     en=("solucion", "\\lim_{b \\to \\infty} \\left(\\dfrac{1}{6}"))
V.ok(sp.integrate(C9 / DEN, (x, A0, sp.oo)) == L10, "comprobación: la integral impropia de 1 a ∞ vale 1/6")

V.clave([*orden_der, *orden_izq, L7, C8, C9, L10])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: imparidad (prueba general con funciones genéricas) y contraejemplo sin ella
P, Q = sp.Function("p"), sp.Function("q")
impar = {P(-s): -P(s), Q(-s): -Q(s)}
ps_ = sp.Symbol("ps_", real=True)                      # valor p(s), con 0 < s < c
dq = sp.Symbol("dq", positive=True)                    # q(s) − p(s) > 0: hipótesis p(s) < q(s)
dif_izq = (P(-s) - Q(-s)).subs(impar).subs({P(s): ps_, Q(s): ps_ + dq})
# Caso concreto, con las funciones impares t cos t < sin t de (1), en s = 1 y en t = −1
p1, q1 = t * sp.cos(t), sp.sin(t)
V.ok(sp.simplify(dif_izq - dq) == 0 and dif_izq.is_positive is True
     and (p1 - q1).subs(t, 1).is_negative is True and (p1 - q1).subs(t, -1).is_positive is True,
     "generalización: si p y q son impares y q(s) − p(s) = d > 0, entonces p(−s) − q(−s) = d > 0: p < q en (0, c) da "
     "p > q en (−c, 0) (ejemplo: t cos t − sin t < 0 en t = 1 y > 0 en t = −1)",
     en=("solucion", "p(t) = -p(s) > -q(s) = q(t)"))
contra = t + t**2
V.ok(signo(contra - t, DER) == 1 and signo(contra - t, IZQ) == 1 and sp.simplify(contra.subs(t, -t) + contra) != 0,
     "hipótesis de imparidad: t + t² no es impar y t < t + t² a los dos lados de 0, sin inversión")
# 2.2 Otro límite inferior a > 0, y el caso a ≤ 0
ap = sp.Symbol("ap", positive=True)
Ia = sp.integrate(C9 / DEN, (x, ap, sp.oo))
V.ok(sp.simplify(Ia - 1 / (2 * (ap**2 + 2 * ap))) == 0
     and sp.limit(R(1, 2) * ((-1 / u).subs(u, b**2 + 2 * b) - (-1 / u).subs(u, ap**2 + 2 * ap)), b, sp.oo)
     == 1 / (2 * (ap**2 + 2 * ap))
     and (1 / (2 * (a**2 + 2 * a))).subs(a, A0) == R(1, 6)
     and sp.minimum(x**2 + 2 * x, x, sp.Interval(ap, sp.oo)) > 0,
     "generalización: para a > 0, x² + 2x > 0 en [a, ∞) y ∫_a^∞ = 1/(2(a² + 2a)); con a = 1, 1/6",
     en=[("solucion", "\\Ini{\\int_a^\\infty \\dfrac{x + 1}{(x^2 + 2x)^2}\\,dx}"),
         ("solucion", "\\Sig{= \\dfrac{1}{2(a^2 + 2a)}}")])
V.ok(sp.limit(C9 / DEN * x**2, x, 0) == R(1, 4) and sp.integrate(1 / (4 * x**2), (x, 0, 1)) == sp.oo
     and C9.subs(x, 0) == 1 and DEN.subs(x, 0) == 0,
     "caso a ≤ 0: el intervalo contiene x = 0 y la integral diverge por comparación con 1/(4x²)")
V.ok((1 / (2 * (a**2 + 2 * a))).subs(a, -1) == R(-1, 2) and signo((C9 / DEN).subs(x, t), IZQ.intersect(
     sp.Interval.open(-1, 0))) == 1,
     "con a = −1 la fórmula daría −1/2, negativo, con integrando positivo en (−1, 0)")

# 2.3 La matemática detrás: áreas en la circunferencia unidad y cociente incremental del seno
O_, A_, P_, T_ = sp.Point(0, 0), sp.Point(1, 0), sp.Point(sp.cos(t), sp.sin(t)), sp.Point(1, sp.tan(t))
area_OAP = sp.simplify(sp.Polygon(O_, A_, P_).area)
area_OAT = sp.simplify(sp.Polygon(O_, A_, T_).area)
sector = t / 2                                        # sector de radio 1 y ángulo t
V.ok(sp.simplify(area_OAP - sp.sin(t) / 2) == 0 and sp.simplify(area_OAT - sp.tan(t) / 2) == 0
     and signo_diferencia(sector - sp.sin(t) / 2, DER) == 1 and signo_diferencia(sp.tan(t) / 2 - sector, DER) == 1,
     "áreas: OAP = ½ sin t < sector ½ t < OAT = ½ tan t en (0, π/2)",
     en=("solucion", "\\dfrac{1}{2}\\sin t < \\dfrac{1}{2}\\,t < \\dfrac{1}{2}\\tan t"))
V.ok(sp.simplify((sp.tan(t) - t) * sp.cos(t) - h) == 0 and signo(sp.cos(t), DER) == 1,
     "sin t < t < tan t, y por cos t > 0: (tan t − t) cos t = sin t − t cos t, de donde t cos t < sin t < t",
     en=("solucion", "\\M{\\sin t < t < \\tan t}, y al multiplicar por"))
d = sp.Symbol("delta", nonzero=True)                 # incremento δ
V.ok(sp.simplify(sp.expand_trig(sp.sin(t + d)) - sp.sin(t)
                 - d * (sp.sin(t) * (sp.cos(d) - 1) / d + sp.cos(t) * sp.sin(d) / d)) == 0
     and sp.limit((sp.cos(d) - 1) / d, d, 0) == 0 and sp.limit(sp.sin(d) / d, d, 0) == 1,
     "cociente incremental del seno: sin t·(cos δ − 1)/δ + cos t·(sin δ)/δ → cos t, con lim sin δ/δ = 1")

# 2.4 Método directo
V.ok(orden_der == [f_tcos, f_sin, f_t] and orden_izq == orden_der[::-1] and signo(sp.cos(t), DER) == 1,
     "método directo: t cos t < sin t < t en (0, π/2) y al revés para t < 0",
     en=("solucion", "$t\\cos t < \\sin t < t$; para $t < 0$, al revés"))
V.ok(sp.limit(n * sp.sin(x / n), n, sp.oo) == x and sp.limit(sp.sin(t) / t, t, 0) == 1,
     "método directo: n sin(x/n) → x, porque sin(x/n)/(x/n) → 1",
     en=("solucion", "\\M{n\\sin\\dfrac{x}{n} \\to x}"))
V.ok(sp.simplify(sp.limit(num3, n, sp.oo) - (1 + 1 / x) * x) == 0 and sp.expand((1 + 1 / x) * x) == x + 1
     and sp.simplify(C8 - (x + 1)) == 0 and sp.simplify(C9 - C8) == 0,
     "método directo: el numerador de (3) tiende a (1 + 1/x)x = x + 1, casillas ⑧ y ⑨",
     en=("solucion", "Numerador de (3):"))
prim = -1 / (2 * (x**2 + 2 * x))
V.ok(sp.simplify(C9 / DEN - R(1, 2) * sp.diff(x**2 + 2 * x, x) / (x**2 + 2 * x)**2) == 0,
     "método directo: (x + 1)/(x² + 2x)² = ½ φ'/φ² con φ = x² + 2x",
     en=("solucion", "\\dfrac{1}{2}\\cdot\\dfrac{(x^2 + 2x)'}{(x^2 + 2x)^2}"))
phi0 = x**2 + 2 * x
V.ok(sp.simplify(sp.diff(prim, x) - C9 / DEN) == 0 and sp.simplify(prim - R(1, 2) * (-1 / phi0)) == 0
     and sp.simplify(sp.diff(-1 / phi0, x) - sp.diff(phi0, x) / phi0**2) == 0,
     "método directo: −1/φ es primitiva de φ'/φ², y −1/(2(x² + 2x)) lo es del integrando",
     en=("solucion", "Primitiva: \\M{-\\dfrac{1}{2(x^2 + 2x)}}"))
V.ok(sp.limit(prim, x, sp.oo) == 0 and prim.subs(x, 1) == R(-1, 6) and 0 - prim.subs(x, 1) == L10,
     "método directo: 0 − (−1/(2·3)) = 1/6",
     en=("solucion", "\\int_1^\\infty \\dfrac{x + 1}{(x^2 + 2x)^2}\\,dx = 0 -"))
fm = sp.sin(t) * sp.cos(t)
dm = t - fm
var_m = [t, sp.sin(t), fm]
V.ok(sp.simplify(sp.diff(dm, t) - (1 - sp.cos(2 * t))) == 0 and sp.simplify(1 - sp.cos(2 * t) - 2 * sp.sin(t)**2) == 0
     and signo(sp.sin(t)**2, DER) == 1 and signo(sp.sin(t)**2, IZQ) == 1
     and all(sp.simplify(f.subs(t, -t) + f) == 0 and f.subs(t, 0) == 0 for f in var_m)
     and ordenar(var_m, DER) == [fm, sp.sin(t), t] and ordenar(var_m, IZQ) == [t, sp.sin(t), fm],
     "método general: con t, sin t y sin t cos t, (t − sin t cos t)' = 1 − cos 2t = 2 sin² t > 0 para t ≠ 0, y el "
     "orden sin t cos t < sin t < t se fija igual (invertido a la izquierda)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
tm = -sp.pi / 3
V.ok(signo_diferencia(g, IZQ) == -1 and signo_diferencia(h, IZQ) == -1
     and orden_izq != orden_der,
     "Trampa: copiar el orden de la derecha es falso: para t < 0, g < 0 y h < 0")
V.ok(abs(float(tm) + 1.05) < 0.005 and abs(float(sp.sin(tm)) + 0.87) < 0.005
     and tm * sp.cos(tm) == -sp.pi / 6 and abs(float(-sp.pi / 6) + 0.52) < 0.005
     and tm < sp.sin(tm) < tm * sp.cos(tm),
     "Trampa, comprobación: con t = −π/3, t ≈ −1.05 < sin t ≈ −0.87 < t cos t = −π/6 ≈ −0.52")

# =============================================================================================
# 4. Lo que te llevas
# =============================================================================================
V.ok(sp.simplify((sp.tan(t) - t) * sp.cos(t) - h) == 0 and signo(sp.cos(t), DER) == 1
     and cot_der == [sp.cos(t), sp.sin(t) / t, 1] and cot_izq == cot_der,
     "regla 1: t cos t < sin t equivale a t < tan t (cos t > 0); cos t < sin t/t < 1 en 0 < |t| < π/2")
V.ok(sp.limit(n * sp.sin(x / n), n, sp.oo) == x and sp.limit(n * sp.sin(0 / n), n, sp.oo) == 0,
     "regla 2: lim n sin(x/n) = x para todo real x (x simbólico real; x = 0 trivial)")
phi = sp.Function("phi")
V.ok(sp.simplify(sp.diff(-1 / phi(x), x) - sp.diff(phi(x), x) / phi(x)**2) == 0,
     "regla 3: −1/φ es primitiva de φ'/φ², luego ∫_a^b = 1/φ(a) − 1/φ(b) → 1/φ(a) si φ → ∞")
ph1 = 2 - 1 / x                                        # φ > 0 en [1, ∞) pero no tiende a ∞
V.ok(sp.integrate(sp.diff(ph1, x) / ph1**2, (x, 1, sp.oo)) == R(1, 2) and 1 / ph1.subs(x, 1) == 1
     and sp.limit(ph1, x, sp.oo) == 2,
     "regla 3, hipótesis φ → ∞: con φ = 2 − 1/x en [1, ∞), la integral vale 1/2 y no 1/φ(1) = 1")
V.ok(sp.integrate(1 / x**2, (x, -1, 1)) == sp.oo and 1 / x.subs(x, -1) == -1,
     "regla 3, hipótesis φ > 0: con φ = x en [−1, ∞), la fórmula daría −1 y la integral diverge en 0")
V.ok(sp.simplify(C9 - R(1, 2) * sp.diff(phi0, x)) == 0 and phi0.subs(x, A0) == 3
     and R(1, 2) / phi0.subs(x, A0) == L10,
     "regla 3: con numerador ½ φ' y φ(1) = 3, la integral es ½ · ⅓ = 1/6")

# Citas y remisiones
o19 = OFICIALES["B2019-3"]
sol19 = (RAIZ / "contenido" / "oficiales" / "B2019-3" / "solucion.tex").read_text(encoding="utf-8")
V.ok("ascending order" in o19["enunciado"] and "x < 0" in o19["enunciado"]
     and "\\VerHerramienta{CAL.COMPF}" in sol19 and "invers" in sol19,
     "cita B2019-3: ordena funciones para x < 0 con la Herramienta de comparación, y el orden se invierte")
herr = {c: (RAIZ / "contenido" / "herramientas" / c / "herramienta.tex").read_text(encoding="utf-8")
        for c in ("CAL.COMPF", "CAL.LIM", "CAL.INTDEF", "CAL.TFC")}
V.ok("invierte" in herr["CAL.COMPF"] and "\\frac{\\sin x}{x}" in entre(herr["CAL.LIM"], "CuandoNoSirve}", "\\end")
     and "sustitución" in herr["CAL.INTDEF"] and "integral impropia" in herr["CAL.TFC"],
     "remisiones: CAL.COMPF (inversión del orden), CAL.LIM (sin x/x fuera de la factorización), CAL.INTDEF "
     "(sustitución) y CAL.TFC (integral impropia)")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
pract = leer("practica.tex")
FUN_G, EXPR_G, DEN_G, A0_G, EXPR4_G = datos(pract)
f_sec = t / sp.cos(t)
V.ok(set(FUN_G) == {t, sp.tan(t), f_sec} and sp.simplify(EXPR_G - EXPR4_G) == 0 and A0_G == 1,
     "gemela: funciones t, tan t, t/cos t; la expresión de (4) es la de (3) y la integral empieza en 1")
V.ok(all(sp.simplify(f.subs(t, -t) + f) == 0 and f.subs(t, 0) == 0 for f in FUN_G),
     "gemela: las tres funciones son impares y valen 0 en t = 0 (se conserva la propiedad)")
og_der = ordenar(list(FUN_G), DER)
og_izq = ordenar(list(FUN_G), IZQ)
kg = sp.tan(t) - t
V.ok(sp.simplify(f_sec - sp.tan(t) - g / sp.cos(t)) == 0 and signo(sp.cos(t), DER) == 1 and signo(sp.cos(t), IZQ) == 1,
     "gemela: t/cos t − tan t = g(t)/cos t con cos t > 0 en (−π/2, π/2): tiene el signo de g(t)")
V.ok(sp.simplify(sp.diff(kg, t) - (1 / sp.cos(t)**2 - 1)) == 0 and sp.simplify(1 / sp.cos(t)**2 - 1 - sp.tan(t)**2) == 0
     and signo(sp.tan(t)**2, DER) == 1 and signo(sp.tan(t)**2, IZQ) == 1,
     "gemela: k'(t) = 1/cos² t − 1 = tan² t > 0 para 0 < |t| < π/2",
     en=("respuestas", "k'(t) = \\frac{1}{\\cos^2 t} - 1 = \\tan^2 t > 0"))
V.ok(sp.simplify(gp - (1 - sp.cos(t))) == 0 and signo(gp, DER) == 1 and signo(gp, IZQ) == 1,
     "gemela: g'(t) = 1 − cos t > 0 para 0 < |t| < π/2",
     en=("respuestas", "$g'(t) = 1 - \\cos t > 0$ si"))
V.ok(og_der == [t, sp.tan(t), f_sec] and signo_diferencia(kg, DER) == 1 and signo_diferencia(g, DER) == 1,
     "gemela: en (0, π/2), k > 0 y g > 0: t < tan t < t/cos t",
     en=("respuestas", "luego $t < \\tan t < \\frac{t}{\\cos t}$"))
V.ok(og_izq == og_der[::-1] and signo_diferencia(kg, IZQ) == -1 and signo_diferencia(g, IZQ) == -1,
     "gemela: en (−π/2, 0), k < 0 y g < 0: t/cos t < tan t < t",
     en=("respuestas", "luego $\\frac{t}{\\cos t} < \\tan t < t$"))
# (2) gemela: se divide la cadena de (1) entre t; a la izquierda (t < 0) se invierte y queda la misma acotación
cotg_der = [sp.simplify(f / t) for f in og_der]
cotg_izq = [sp.simplify(f / t) for f in og_izq][::-1]
cg = sp.tan(t) / t
V.ok(cotg_der == [1, cg, 1 / sp.cos(t)] and cotg_izq == cotg_der,
     "gemela: al dividir la cadena de (1) entre t (invirtiendo si t < 0) queda 1 < tan t/t < 1/cos t a los dos lados")
# cg − 1 = (tan t − t)/t = k/t y 1/cos t − cg = (t − sin t)/(t cos t) = g/(t cos t): signo de cociente
V.ok(sp.simplify(cg - 1 - kg / t) == 0 and sp.simplify(1 / sp.cos(t) - cg - g / (t * sp.cos(t))) == 0
     and all(signo_diferencia(kg, I_) * signo(t, I_) == 1 and signo_diferencia(g, I_) * signo(t * sp.cos(t), I_) == 1
             for I_ in (DER, IZQ))
     and signo(t * sp.cos(t), DER) == signo(t, DER) and signo(t * sp.cos(t), IZQ) == signo(t, IZQ),
     "gemela: 1 < tan t/t < 1/cos t en 0 < |t| < π/2 (t cos t tiene el signo de t)",
     en=("respuestas", "1 < \\dfrac{\\tan t}{t} < \\dfrac{1}{\\cos t}"))
L7g = sp.limit(1 / sp.cos(t), t, 0)
V.ok(L7g == 1 and sp.limit(cg, t, 0) == L7g, "gemela: sándwich, 1/cos t → 1 y tan t/t → 1 (casilla ⑦)",
     en=("respuestas", "\\lim_{t \\to 0} \\dfrac{\\tan t}{t} = 1"))
numg = n * (1 + 2 / x) * sp.tan(x / n)
V.ok(sp.simplify(numg - (x + 2) * sp.tan(x / n) / (x / n)) == 0
     and all(sp.limit(sp.tan(x0 / n) / (x0 / n), n, sp.oo) == 1 for x0 in xs),
     "gemela: n(1 + 2/x) tan(x/n) = (x + 2)·tan(x/n)/(x/n), y tan(x/n)/(x/n) → 1",
     en=("respuestas", "(x + 2)\\cdot\\dfrac{\\tan(x/n)}{x/n}"))
C8g, L3g = numerador_limite(EXPR_G, DEN_G)
V.ok(sp.simplify(L3g - (x + 2) / (x**2 + 4 * x)**2) == 0 and set(sp.solve(DEN_G, x)) == {0, -4}
     and sp.simplify(C8g - (x + 2)) == 0
     and all(sp.limit(EXPR_G.subs(x, x0), n, sp.oo) == ((x + 2) / (x**2 + 4 * x)**2).subs(x, x0) for x0 in xs),
     "gemela: el límite de (3) es (x + 2)/(x² + 4x)² (x ≠ 0, −4)",
     en=("respuestas", "\\lim_{n \\to \\infty} \\dfrac{n\\left(1 + \\frac{2}{x}\\right)\\tan\\frac{x}{n}}"))
f4g = sp.limit(EXPR4_G, n, sp.oo)
C9g = sp.factor(sp.simplify(f4g * DEN_G))
V.ok(sp.simplify(C8g - (x + 2)) == 0 and sp.simplify(C9g - C8g) == 0
     and sp.minimum(x**2 + 4 * x, x, sp.Interval(A0_G, sp.oo)) == 5,
     "gemela: casillas ⑧ y ⑨ = x + 2; el integrando de (4) es el límite de (3), con x² + 4x ≥ 5 en [1, b]",
     en=("respuestas", "Casillas \\cnum{8} y \\cnum{9}: $x + 2$"))
V.ok(sp.diff(x**2 + 4 * x, x) == 2 * (x + 2) and (x**2 + 4 * x).subs(x, A0_G) == 5
     and sp.minimum(x**2 + 4 * x, x, sp.Interval(A0_G, sp.oo)) == 5,
     "gemela: u = x² + 4x, du = 2(x + 2) dx; u va de 5 a b² + 4b (u ≥ 5 > 0 en [1, ∞))",
     en=("respuestas", "$u = x^2 + 4x$, $du = 2(x + 2)\\,dx$"))
Ibg, L10g = integral_hasta_b(C9g / DEN_G, A0_G)
V.ok(sp.simplify(Ibg - R(1, 2) * ((-1 / u).subs(u, b**2 + 4 * b) - (-1 / u).subs(u, 5))) == 0
     and sp.simplify(Ibg - (R(1, 10) - 1 / (2 * (b**2 + 4 * b)))) == 0,
     "gemela: ∫₁^b = ½[−1/u] entre 5 y b² + 4b = 1/10 − 1/(2(b² + 4b))",
     en=("respuestas", "\\dfrac{1}{2}\\left[-\\dfrac{1}{u}\\right]_5^{b^2 + 4b}"))
V.ok(L10g == R(1, 10) and sp.integrate(C9g / DEN_G, (x, 1, sp.oo)) == L10g,
     "gemela: el límite cuando b → ∞ es 1/10 (casilla ⑩), respuesta única y limpia",
     en=("respuestas", "\\lim_{b \\to \\infty}\\left(\\dfrac{1}{10}"))
V.ok(sp.integrate(sp.diff(x**2 + 4 * x, x) / (x**2 + 4 * x)**2, (x, 1, sp.oo)) == 2 * L10g == R(1, 5),
     "gemela, «Si se obtuvo 1/5»: sin el factor ½ se integra φ'/φ² y sale 1/φ(1) = 1/5, el doble")
V.ok(C8g != C8 and L10g != L10 and og_der != orden_der,
     "gemela: respuestas distintas de las del problema (funciones, numerador e integral)")
V.clave_ajena([*(FUN_G[f] for f in og_der), *(FUN_G[f] for f in og_izq), L7g, C8g, C9g, L10g])

# =============================================================================================
# 6. Figura (figuras/solucion.tex)
# =============================================================================================
fig = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
xmin, xmax, ymin, ymax = (float(v) for v in re.search(
    r"xmin=([-\d.]+), xmax=([-\d.]+), ymin=([-\d.]+), ymax=([-\d.]+)", fig).groups())
curvas = re.findall(r"domain=([-\d.]+):([-\d.]+)[^\]]*\]\s*\{([^}]*\)?)\}", fig)
pgf = {"x": t, "sin(deg(x))": sp.sin(t), "x*cos(deg(x))": t * sp.cos(t)}
V.ok(len(curvas) == 3 and {pgf.get(c[2]) for c in curvas} == set(FUN)
     and all(abs(float(c0) + float(PI2)) < 1e-4 and abs(float(c1) - float(PI2)) < 1e-4 for c0, c1, _ in curvas),
     "figura: se dibujan las tres funciones del problema en el dominio −π/2 < t < π/2 (±1.5708)")
huecos = [(float(p), float(q)) for p, q in re.findall(r"fill=papel\] \(axis cs:([-\d.]+),([-\d.]+)\)", fig)]
esperados = [(float(sg * PI2), float(f.subs(t, sg * PI2))) for sg in (1, -1) for f in (f_t, f_sin, f_tcos)]
V.ok(len(huecos) == 6 and all(min(abs(p - e0) + abs(q - e1) for p, q in huecos) < 2e-4 for e0, e1 in esperados),
     "figura: puntos huecos en los seis extremos excluidos (±π/2, f(±π/2)) de las tres curvas")
muestras = [i / 50 * float(PI2) for i in range(-50, 51)]
V.ok(all(xmin <= v <= xmax and all(ymin <= float(f.subs(t, v)) <= ymax for f in FUN) for v in muestras),
     f"figura: las tres curvas caben en la ventana [{xmin}, {xmax}] × [{ymin}, {ymax}]")
V.ok(all(sp.diff(f, t).subs(t, 0) == 1 and f.subs(t, 0) == 0 for f in FUN),
     "pie de la figura: las tres curvas pasan por el origen con pendiente 1")
V.ok(orden_der == [f_tcos, f_sin, f_t] and orden_izq == orden_der[::-1]
     and PI2 not in DER and -PI2 not in IZQ,
     "pie de la figura: t cos t < sin t < t a la derecha, al revés a la izquierda; ±π/2 no están en los intervalos abiertos")
# Rótulos de las curvas: anclados en el extremo derecho (π/2, f(π/2)) de su propia curva, a su derecha
rot = {txt: (float(p), float(q)) for p, q, txt in
       re.findall(r"text=\w+\] at \(axis cs:([-\d.]+),([-\d.]+)\) \{\$([^$]+)\$\}", fig)}
V.ok(set(rot) == set(FUN.values())
     and all(abs(rot[FUN[f]][0] - float(PI2)) < 1e-4 and abs(rot[FUN[f]][1] - float(f.subs(t, PI2))) < 1e-4
             for f in FUN)
     and min(abs(p[1] - q[1]) for k1, p in rot.items() for k2, q in rot.items() if k1 != k2) >= 0.5
     and all(xmin <= p <= xmax and ymin <= q <= ymax for p, q in rot.values()),
     "figura: cada rótulo («t», «sin t», «t cos t») está en el extremo derecho de su curva, separados ≥ 0.5 en altura")

V.fin()
