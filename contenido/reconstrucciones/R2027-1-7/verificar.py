"""Verificación de R27 · MEXT 2027 · Sección 1 · Pregunta 7 (R2027-1-7), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (base, punto y forma del cociente, leídos de enunciado.tex) y la clave consensuada de
     contenido/reconstrucciones/reconstrucciones.csv (V.clave), con a deducido de la condición necesaria y el
     límite calculado por los dos lados, no supuestos;
  2. que con a distinto del hallado no hay límite ni finito ni infinito (límites laterales de signos opuestos);
  3. la Discusión (generalización con sus hipótesis y sus contraejemplos, método directo, límite notable), la
     Trampa, las reglas de «Lo que te llevas» con sus hipótesis y la cita, contra su enunciado y su solución;
  4. la práctica gemela, leída de practica.tex: misma estructura, respuesta única y limpia, su solución y
     V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2027-1-7/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
x, a, h, u, c = V.simbolos("x a h u c")
bp = sp.Symbol("b", positive=True)
R = sp.Rational
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}


def leer(nombre):
    return (CARPETA / nombre).read_text(encoding="utf-8")


def datos(texto):
    """Cociente de un enunciado con el esqueleto del problema: devuelve (expresión, punto, base, numerador,
    denominador), leídos de «\\lim_{x \\to p} \\dfrac{…}{…}»."""
    m = re.search(r"\\lim_\{x \\to (-?\d+)\} (\\dfrac\{(\d+)\^\{x\} - a\}\{[^{}]+\})", texto)
    punto, base = sp.Integer(m.group(1)), sp.Integer(m.group(3))
    expr = L.a_sympy(m.group(2), {})
    num, den = sp.fraction(sp.together(expr))
    return expr, punto, base, num, den


def laterales(expr, punto):
    return sp.limit(expr, x, punto, "-"), sp.limit(expr, x, punto, "+")


def analiza(expr, punto, num, den):
    """Valor de a que hace finito el límite (condición necesaria: el numerador tiende a 0) y el límite."""
    lim_num = sp.limit(num, x, punto)
    sols = sp.solve(sp.Eq(lim_num, 0), a)
    izq, der = laterales(expr.subs(a, sols[0]), punto) if len(sols) == 1 else (sp.nan, sp.oo)
    return lim_num, sols, izq, der


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
EXPR, C0, B0, NUM, DEN = datos(leer("enunciado.tex"))
f = 2**x
V.ok(B0 == 2 and C0 == -1 and sp.expand(NUM - (f - a)) == 0 and sp.expand(DEN - (x - C0)) == 0,
     "enunciado: el cociente es (2^x − a)/(x + 1), con x → −1; el denominador es x − (−1)")
lim_num, SOLS, IZQ, DER = analiza(EXPR, C0, NUM, DEN)
V.ok(sp.limit(DEN, x, C0) == 0 and lim_num == B0**C0 - a == R(1, 2) - a,
     "cuando x → −1: 2^x − a → 2^(−1) − a = 1/2 − a (2^x continua) y x + 1 → 0",
     en=("solucion", "Sea $f(x) = 2^x$, continua en todo"))
V.ok(sp.simplify(EXPR * DEN - NUM) == 0,
     "para x ≠ −1, 2^x − a = [(2^x − a)/(x + 1)]·(x + 1)",
     en=("solucion", "2^x - a = \\dfrac{2^x - a}{x + 1} \\cdot (x + 1)"))
V.ok(SOLS == [R(1, 2)] and SOLS[0] == f.subs(x, C0),
     "si el límite L es finito, 1/2 − a = L·0 = 0: a = 1/2 = 2^(−1) = f(−1), único",
     en=[("solucion", "Al tender $x \\to -1$"), ("solucion", "es decir, $a = f(-1)$")])
A0 = SOLS[0]
V.confirmar("solucion", "a", A0)
# Con a ≠ 1/2: el numerador tiende a K = 1/2 − a ≠ 0 y el cociente se comporta como K/(x + 1)
K = sp.Symbol("K", positive=True)
V.ok(sp.limit(K / DEN, x, C0, "+") == sp.oo and sp.limit(K / DEN, x, C0, "-") == -sp.oo
     and sp.limit(-K / DEN, x, C0, "+") == -sp.oo and sp.limit(-K / DEN, x, C0, "-") == sp.oo,
     "con numerador de límite K ≠ 0, K/(x + 1) tiene límites laterales ±∞ de signos opuestos (cualquier signo de K)",
     en=("solucion", "Los límites laterales son infinitos de signos opuestos"))
ej = {aa: laterales(EXPR.subs(a, aa), C0) for aa in (0, 1, R(1, 4), 2)}
V.ok(all(l * r == -sp.oo and l.is_infinite and r.is_infinite for l, r in ej.values())
     and all(sp.sign(r) == sp.sign(A0 - aa) for aa, (l, r) in ej.items()),
     "ejemplos a = 0, 1, 1/4, 2: límites laterales infinitos de signos opuestos; a la derecha, el signo de 1/2 − a",
     en=("solucion", "cerca de $-1$ el numerador tiene el signo"))
d = sp.Symbol("d", positive=True)
lat_mas = laterales(EXPR.subs(a, A0 + d), C0)      # a > 1/2: el numerador tiende a −d < 0
lat_menos = laterales(EXPR.subs(a, A0 - d), C0)    # a < 1/2: el numerador tiende a +d > 0
V.ok(lat_mas == (sp.oo, -sp.oo) and lat_menos == (-sp.oo, sp.oo),
     "a simbólico, a = 1/2 + d y a = 1/2 − d con d > 0: límites laterales infinitos de signos opuestos "
     "(a la izquierda +∞ y a la derecha −∞ si a > 1/2; al revés si a < 1/2), luego no hay límite",
     en=("solucion", "Los límites laterales son infinitos de signos opuestos"))
V.ok(sp.simplify(EXPR.subs(a, A0) - (f - f.subs(x, C0)) / (x - C0)) == 0,
     "con a = f(−1), el cociente es el cociente incremental (f(x) − f(−1))/(x − (−1))",
     en=("solucion", "Con $a = f(-1)$"))
fp = sp.diff(f, x)
V.ok(IZQ == DER == fp.subs(x, C0),
     "límite por los dos lados = f'(−1) (definición de derivada)",
     en=("solucion", "\\lim_{x \\to -1} \\dfrac{f(x) - f(-1)}{x - (-1)} = f'(-1)"))
eF = sp.exp(x * sp.log(B0))
V.ok(sp.simplify(eF - f) == 0 and sp.simplify(sp.diff(eF, x) - eF * sp.diff(x * sp.log(B0), x)) == 0
     and sp.simplify(eF * sp.log(B0) - fp) == 0,
     "2^x = e^(x ln 2); regla de la cadena: (e^(x ln 2))' = e^(x ln 2)·(x ln 2)' = e^(x ln 2)·ln 2 = 2^x ln 2 = f'(x)",
     en=("solucion", "f'(x) = e^{x \\ln 2} \\cdot \\ln 2 = 2^x \\ln 2"))
V.ok(fp.subs(x, C0) == sp.log(2) / 2 == DER, "f'(−1) = 2^(−1) ln 2 = (ln 2)/2 (casilla ②)",
     en=("solucion", "f'(-1) = 2^{-1} \\ln 2 = \\dfrac{\\ln 2}{2}"))
V.clave([A0, DER])
V.ok(sp.simplify(R(1, 2) * sp.log(2) - DER) == 0, "nota de la respuesta: (1/2) ln 2 es la misma cantidad que ②")

# =============================================================================================
# 2. Discusión
# =============================================================================================
G = (bp**x - a) / (x - c)
lim_G = sp.limit(bp**x - a, x, c)
V.ok(sp.simplify(lim_G - (bp**c - a)) == 0 and sp.solve(sp.Eq(lim_G, 0), a) == [bp**c],
     "generalización (b > 0): el numerador b^x − a tiende a b^c − a, que se anula solo si a = b^c",
     en=("solucion", "es finito si y solo si $a = b^c$"))
V.ok(sp.limit(K / (x - c), x, c, "+") == sp.oo and sp.limit(K / (x - c), x, c, "-") == -sp.oo
     and sp.limit(-K / (x - c), x, c, "+") == -sp.oo and sp.limit(-K / (x - c), x, c, "-") == sp.oo,
     "generalización, «solo si»: con numerador de límite K ≠ 0 (K > 0 y −K < 0), K/(x − c) tiene límites "
     "laterales ±∞ de signos opuestos y no tiene límite en c")
hb = sp.Symbol("hb", nonzero=True)
V.ok(sp.simplify((bp**(c + hb) - bp**c) / hb - bp**c * (bp**hb - 1) / hb) == 0
     and sp.limit((bp**hb - 1) / hb, hb, 0) == sp.log(bp)
     and sp.simplify(sp.diff(bp**x, x) - bp**x * sp.log(bp)) == 0,
     "generalización, en general: (b^(c+h) − b^c)/h = b^c (b^h − 1)/h → b^c ln b = (b^x)' en c",
     en=("solucion", "\\lim_{x \\to c} \\dfrac{b^x - b^c}{x - c} = b^c \\ln b"))
V.ok((bp**c).subs({bp: B0, c: C0}) == A0 and (bp**c * sp.log(bp)).subs({bp: B0, c: C0}) == DER,
     "generalización con b = 2, c = −1: a = 1/2 y límite (ln 2)/2, como en la Solución",
     en=("solucion", "Aquí $b = 2$ y $c = -1$"))
V.ok(not ((-2) ** R(-1, 2)).is_real and ((-2) ** R(-1, 2)).is_number,
     "hipótesis b > 0: con b = −2, b^x no es real en x = −1/2")
LIM_GEN = bp**c * sp.log(bp)                      # límite general b^c ln b (probado arriba)
V.ok((bp**c).subs(bp, 1) == 1 and LIM_GEN.subs(bp, 1) == 0
     and sp.simplify(((bp**x - bp**c) / (x - c)).subs(bp, 1)) == 0
     and sp.limit(((bp**x - bp**c) / (x - c)).subs(bp, 1), x, c) == LIM_GEN.subs(bp, 1),
     "caso b = 1 en la generalización: a = b^c = 1, el límite b^c ln b = 0 y el cociente es nulo, de modo que "
     "el límite del cociente coincide con b^c ln b")
# Método directo
V.ok(sp.limit(EXPR.subs(a, B0**C0), x, C0) == B0**C0 * sp.log(B0),
     "método directo: con a = b^c = 2^(−1) en el cociente del enunciado, el límite vale b^c ln b = 2^(−1) ln 2",
     en=("solucion", "a = 2^{-1} = \\dfrac{1}{2},\\qquad"))
# L'Hôpital: numerador y denominador → 0, derivada del denominador 1
V.ok(sp.limit(NUM.subs(a, A0), x, C0) == 0 and sp.diff(DEN, x) == 1
     and sp.limit(sp.diff(NUM.subs(a, A0), x) / sp.diff(DEN, x), x, C0) == DER,
     "L'Hôpital: 0/0, derivada del denominador 1, límite f'(−1)/1")
# Límite notable
V.ok(sp.simplify(EXPR.subs(a, A0) - (A0 * (B0**h - 1) / h).subs(h, x - C0)) == 0,
     "con h = x + 1: (2^x − 2^(−1))/(x + 1) = 2^(−1)(2^h − 1)/h",
     en=("solucion", "\\dfrac{2^x - 2^{-1}}{x + 1} = \\dfrac{2^{-1}\\left(2^{h} - 1\\right)}{h}"))
V.ok(sp.simplify((B0**h - 1) / h - (sp.exp(h * sp.log(B0)) - 1) / (h * sp.log(B0)) * sp.log(B0)) == 0
     and sp.log(B0) != 0,
     "(2^h − 1)/h = (e^(h ln 2) − 1)/(h ln 2) · ln 2, con ln 2 ≠ 0",
     en=("solucion", "\\dfrac{2^h - 1}{h} = \\dfrac{e^{h \\ln 2} - 1}{h \\ln 2} \\cdot \\ln 2"))
V.ok(sp.limit((sp.exp(u) - 1) / u, u, 0) == 1 and sp.limit(A0 * (B0**h - 1) / h, h, 0) == DER,
     "lim (e^u − 1)/u = 1 y el límite vale 2^(−1)·1·ln 2 = (ln 2)/2",
     en=[("solucion", "\\lim_{u \\to 0} \\dfrac{e^u - 1}{u} = 1"),
         ("solucion", "2^{-1} \\cdot 1 \\cdot \\ln 2 = \\dfrac{\\ln 2}{2}")])
bb = sp.Symbol("bb", positive=True)
V.ok(sp.limit((bb**h - 1) / h, h, 0) == sp.log(bb) and sp.diff(bb**x, x).subs(x, 0) == sp.log(bb)
     and sp.solve(sp.Eq(sp.log(bb), 1), bb) == [sp.E],
     "lim (b^h − 1)/h = ln b = pendiente de y = b^x en x = 0; vale 1 solo con b = e")
V.ok(fp.subs(x, C0) == DER and f.subs(x, C0) == R(1, 2),
     "el límite es la pendiente de la tangente a y = 2^x en (−1, 1/2)")
# Cita B2024-1-1: cociente de polinomios, se cancela el factor común
e24 = OFICIALES["B2024-1-1"]
sol24 = (RAIZ / "contenido" / "oficiales" / "B2024-1-1" / "solucion.tex").read_text(encoding="utf-8")
t = sp.Symbol("t")
V.ok("\\lim_{t \\to 5} \\dfrac{t - 5}{t^{2} - 2t - 15}" in e24["enunciado"] and e24["clave"].strip() == "8"
     and "(t - 5)(t + 3)" in sol24 and "se cancela $(t - 5)$" in sol24
     and sp.expand((t - 5) * (t + 3) - (t**2 - 2 * t - 15)) == 0,
     "cita B2024-1-1: cociente de polinomios (t − 5)/(t² − 2t − 15); su solución cancela el factor común (t − 5)")

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
mal = x * B0**(x - 1)
V.ok(mal.subs(x, C0) == -R(1, 4) and mal.subs(x, C0) != DER and sp.simplify(fp - mal) != 0,
     "Trampa: la «regla de la potencia» da (−1)·2^(−2) = −1/4, distinto del límite; (2^x)' ≠ x·2^(x−1)")
# 2^x creciente ⇒ 2^x − 1/2 y x + 1 del mismo signo ⇒ cociente positivo ⇒ límite ≥ 0
V.ok(fp.is_positive and sp.solve(sp.Eq(f, A0), x) == [C0] and DER > 0 and mal.subs(x, C0) < 0,
     "Trampa, comprobación: 2^x creciente, 2^x = 1/2 solo en x = −1; cociente positivo y límite positivo, "
     "mientras que el valor erróneo es negativo")
q = EXPR.subs(a, A0).subs(x, R(-99, 100))
V.ok(abs(sp.N(q) - sp.Float("0.348")) < 0.0005 and abs(sp.N(DER) - sp.Float("0.347")) < 0.0005,
     "Trampa: con x = −0.99 el cociente vale ≈ 0.348; (1/2) ln 2 ≈ 0.347")
# Regla 1: hipótesis de continuidad (contraejemplo: N = 0 salvo en c, N(c) = 1)
xn = sp.Symbol("xn", real=True, nonzero=True)       # cualquier x ≠ c, con c = 0
Nmal = sp.Piecewise((1, sp.Eq(x, 0)), (0, True))
V.ok(Nmal.subs(x, xn) / xn == 0 and Nmal.subs(x, 0) == 1 and sp.limit(Nmal.subs(x, xn), xn, 0) == 0,
     "regla 1, hipótesis «continua»: N = 0 fuera de c = 0 y N(0) = 1 da cociente nulo para todo x ≠ 0 (límite 0 "
     "finito), N(x) → 0 y, sin embargo, N(0) = 1 ≠ 0")
# Regla 1: hipótesis «existe y es finito» (contraejemplo: N(x) = 1/x, c = 0; el cociente tiende a +∞)
Ninf = 1 / x
V.ok(sp.limit(Ninf / x, x, 0, "+") == sp.oo and sp.limit(Ninf / x, x, 0, "-") == sp.oo
     and sp.limit(Ninf, x, 0, "+") == sp.oo,
     "regla 1, hipótesis «finito»: N(x) = 1/x da N(x)/x = 1/x² → +∞ (límite infinito) y N(x) no tiende a 0")
Nok = (x - 3)**2
V.ok(sp.limit(Nok / (x - 3), x, 3) == 0 and sp.limit(Nok, x, 3) == 0 == Nok.subs(x, 3),
     "regla 1, ejemplo continuo: N(x) = (x − 3)² da cociente de límite 0, N(x) → 0 y N(3) = 0")
V.ok(sp.simplify(sp.diff(sp.exp(x * sp.log(bp)), x) - bp**x * sp.log(bp)) == 0
     and sp.simplify(sp.exp(x * sp.log(bp)) - bp**x) == 0,
     "regla 2 (b > 0): b^x = e^(x ln b) y (b^x)' = b^x ln b")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
EG, CG, BG, NG, DG = datos(leer("practica.tex"))
g = BG**x
V.ok(sp.expand(NG - (g - a)) == 0 and sp.expand(DG - (x - CG)) == 0 and BG != sp.E and BG > 1 and CG < 0,
     "gemela: mismo esqueleto (b^x − a)/(x − c), base 3 ≠ e y punto −2 entero negativo")
lnG, SG, IG, DGR = analiza(EG, CG, NG, DG)
V.ok(lnG == BG**CG - a and SG == [BG**CG] and SG[0] == R(1, 9) and sp.limit(DG, x, CG) == 0,
     "gemela: numerador → 1/9 − a, denominador → 0; condición necesaria a = 3^(−2) = 1/9, única",
     en=[("respuestas", "Sea $g(x) = 3^x$"), ("respuestas", "de donde $a = \\frac{1}{9}$")])
ejg = [laterales(EG.subs(a, aa), CG) for aa in (0, 1)]
V.ok(all(l * r == -sp.oo for l, r in ejg),
     "gemela: con a ≠ 1/9 (a = 0, 1) límites laterales infinitos de signos opuestos",
     en=("respuestas", "Si $a \\neq \\frac{1}{9}$"))
V.ok(sp.simplify(EG.subs(a, SG[0]) - (g - g.subs(x, CG)) / (x - CG)) == 0,
     "gemela: con a = g(−2), cociente incremental de g en −2",
     en=("respuestas", "Con $a = 3^{-2} = g(-2)$"))
gp = sp.diff(g, x)
eG = sp.exp(x * sp.log(BG))
V.ok(sp.simplify(eG - g) == 0 and sp.simplify(sp.diff(eG, x) - eG * sp.log(BG)) == 0
     and sp.simplify(eG * sp.log(BG) - gp) == 0,
     "gemela: g'(x) = e^(x ln 3)·ln 3 = 3^x ln 3",
     en=("respuestas", "de donde $g'(x) = e^{x \\ln 3}"))
V.ok(IG == DGR == gp.subs(x, CG) == sp.log(3) / 9,
     "gemela: límite por los dos lados = g'(−2) = 3^(−2) ln 3 = (ln 3)/9; respuesta única y limpia",
     en=("respuestas", "= g'(-2) = 3^{-2} \\ln 3 = \\dfrac{\\ln 3}{9}"))
malg = x * BG**(x - 1)
V.ok(malg.subs(x, CG) == -R(2, 27) and malg.subs(x, CG) != DGR,
     "gemela, «Si se obtuvo −2/27»: (−2)·3^(−3) = −2/27 sale de derivar 3^x como potencia")
V.ok([SG[0], DGR] != [A0, DER], "la gemela no repite la respuesta del problema")
V.clave_ajena([SG[0], DGR])

V.fin()
