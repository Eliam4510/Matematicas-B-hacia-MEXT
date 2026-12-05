"""Verificación de MEXT 2010 · Problema 3 (B2010-3).

Las condiciones son desigualdades con un parámetro a: la máquina no resuelve «⊆» ni las conjunciones, así
que cada renglón se cubre con conjuntos exactos de SymPy (intervalos y uniones) y con un barrido de a en una
malla racional (pasos de 1/8). Se comprueban:
  · la solución de la cuadrática, los intervalos Q y P(a), las dos inclusiones («necesaria» y «suficiente»)
    para todo a de la malla, y que la respuesta coincide con la clave oficial y con la opción marcada;
  · la Discusión: generalización con (α, β) y c (malla de enteros y mitades), los límites a = 4, 3.9, 3, 3.1,
    el punto medio 3/2 y a = 7/2, y que las opciones del examen casan una a una con los conjuntos;
  · la Trampa, la figura y las tres prácticas con sus soluciones.

Uso:  python contenido/oficiales/B2010-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, k = V.simbolos("x a k")
R = sp.S.Reals
OI = sp.Interval.open
Rat = sp.Rational


def rat(f):
    f = Fr(f)
    return Rat(f.numerator, f.denominator)


def P(c, aa):
    """Intervalo |x − c| < a."""
    return OI(c - aa, c + aa)


def nec(Q, c, aa):
    """|x − c| < a es necesaria para q (Q ⊆ P)."""
    return Q.is_subset(P(c, aa)) is True


def suf(Q, c, aa):
    """|x − c| < a es suficiente para q (P ⊆ Q)."""
    return P(c, aa).is_subset(Q) is True


def inter(*conds):
    """Conjunto de a que cumple todas las desigualdades (intersección de sus soluciones)."""
    res = sp.S.Reals
    for cnd in conds:
        res = res & sp.solveset(cnd, a, R)
    return res


MALLA = [rat(Fr(j, 8)) for j in range(1, 129)]          # a = 1/8, 2/8, …, 16
enun = V.fila["enunciado"]

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
Q = sp.solveset(x**2 - 3 * x - 10 < 0, x, R)
V.ok(sp.expand((x + 2) * (x - 5)) == x**2 - 3 * x - 10 and sp.solve(x**2 - 3 * x - 10, x) == [-2, 5]
     and (-2) + 5 == 3 and (-2) * 5 == -10,
     "x² − 3x − 10 = (x + 2)(x − 5), raíces −2 y 5 (suma 3, producto −10)")
V.ok(Q == OI(-2, 5) and sp.solveset((x + 2) * (x - 5) < 0, x, R) == OI(-2, 5),
     "(x + 2)(x − 5) < 0 ⇔ −2 < x < 5",
     en=("solucion", "\\M{(x + 2)(x - 5) < 0 \\iff -2 < x < 5}"))
V.ok(Q == OI(-2, 5) and "(−2)" in V.fila["respuesta_oficial"] and "(5)" in V.fila["respuesta_oficial"],
     "Q = (−2, 5): A vale −2 y B vale 5 (opciones ② y ①)",
     en=("solucion", "Luego $Q = (-2, 5)$: A vale"))
Pa = P(2, a)
V.ok(sp.solveset(sp.Abs(x - 2) < 4, x, R) == P(2, 4) and all(sp.solveset(sp.Abs(x - 2) < aa, x, R) == P(2, aa) for aa in MALLA[:16])
     and sp.simplify(Pa.start - (2 - a)) == 0 and sp.simplify(Pa.end - (2 + a)) == 0,
     "|x − 2| < a ⇔ 2 − a < x < 2 + a (centro 2, radio a): comprobado con a = 1/8, …, 2 y simbólicamente",
     en=("solucion", "\\M{|x - 2| < a \\iff 2 - a < x < 2 + a}"))
V.ok(all(nec(Q, 2, aa) == (aa >= 4) for aa in MALLA),
     "«necesaria» (Q ⊆ P) ⇔ a ≥ 4, para todo a de la malla 1/8, …, 16",
     en=("solucion", "(ii) Necesaria: $Q \\subseteq P$"))
sol_nec = sp.reduce_inequalities([2 - a <= -2, 5 <= 2 + a], a)
sol_nec2 = sp.reduce_inequalities([a >= 4, a >= 3], a)
V.ok(all((2 - aa <= -2 and 5 <= 2 + aa) == nec(Q, 2, aa) for aa in MALLA),
     "Q ⊆ P ⇔ 2 − a ≤ −2 y 5 ≤ 2 + a (extremos con ≤), sobre la malla")
V.ok(sol_nec == sol_nec2 and inter(a >= 4, a >= 3) == sp.Interval(4, sp.oo),
     "2 − a ≤ −2 y 5 ≤ 2 + a ⇔ a ≥ 4 y a ≥ 3 ⇔ a ≥ 4",
     en=("solucion", "\\M{2 - a \\le -2 \\quad\\text{y}\\quad 5 \\le 2 + a}, es decir"))
V.ok(all(suf(Q, 2, aa) == (aa <= 3) for aa in MALLA),
     "«suficiente» (P ⊆ Q) ⇔ a ≤ 3, para todo a > 0 de la malla",
     en=("solucion", "(iii) Suficiente: $P \\subseteq Q$"))
V.ok(all((-2 <= 2 - aa and 2 + aa <= 5) == suf(Q, 2, aa) for aa in MALLA),
     "P ⊆ Q ⇔ −2 ≤ 2 − a y 2 + a ≤ 5, sobre la malla")
V.ok(inter(a <= 4, a <= 3, a > 0) == sp.Interval.Lopen(0, 3)
     and sp.reduce_inequalities([-2 <= 2 - a, 2 + a <= 5], a) == sp.reduce_inequalities([a <= 4, a <= 3], a),
     "−2 ≤ 2 − a y 2 + a ≤ 5 ⇔ a ≤ 4 y a ≤ 3; con a > 0, 0 < a ≤ 3",
     en=("solucion", "\\M{-2 \\le 2 - a \\quad\\text{y}\\quad 2 + a \\le 5}, es decir"))
V.ok(P(2, 4) == OI(-2, 6) and OI(-2, 5).is_subset(P(2, 4)) and P(2, 3) == OI(-1, 5) and P(2, 3).is_subset(OI(-2, 5)),
     "comprobación: con a = 4, (−2, 6) ⊇ (−2, 5); con a = 3, (−1, 5) ⊆ (−2, 5)",
     en=("solucion", "Comprobación: con $a = 4$"))
# clave oficial y opciones del examen: ⓪ 2, ① 5, ② −2, ③ −5, ④ a ≥ 2, ⑤ a ≥ 3, ⑥ a ≥ 4, ⑦ 0 < a ≤ 2, ⑧ 0 < a ≤ 3, ⑨ 0 < a ≤ 5
OPC = {0: 2, 1: 5, 2: -2, 3: -5,
       4: sp.Interval(2, sp.oo), 5: sp.Interval(3, sp.oo), 6: sp.Interval(4, sp.oo),
       7: sp.Interval(0, 2), 8: sp.Interval(0, 3), 9: sp.Interval(0, 5)}
OPC[7], OPC[8], OPC[9] = sp.Interval.Lopen(0, 2), sp.Interval.Lopen(0, 3), sp.Interval.Lopen(0, 5)
conj_nec = {rat(aa) for aa in MALLA if nec(Q, 2, aa)}
conj_suf = {rat(aa) for aa in MALLA if suf(Q, 2, aa)}
casan = lambda conj_a: [i for i in range(4, 10) if {aa for aa in MALLA if aa in OPC[i]} == conj_a]  # noqa: E731
V.ok(casan(conj_nec) == [6] and casan(conj_suf) == [8]
     and (-2 == OPC[2] and Q.start == OPC[2]) and (5 == OPC[1] and Q.end == OPC[1])
     and "② (−2)" in V.fila["respuesta_oficial"] and "① (5)" in V.fila["respuesta_oficial"]
     and "⑥" in V.fila["respuesta_oficial"] and "⑧" in V.fila["respuesta_oficial"],
     "las opciones casan con los conjuntos: A = −2 → ②, B = 5 → ①, C = {a ≥ 4} → ⑥, D = {0 < a ≤ 3} → ⑧ (única opción que describe cada conjunto)")
V.clave([-2, 5, "a \\ge 4", "0 < a \\le 3"], oficial=["(−2)", "(5)", "a \\ge 4", "0 < a \\le 3"])
V.ok(float(V.fila["puntos"]) == 12 and V.fila["casillas"] == "4", "datos: 12 puntos y 4 casillas")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: Q = (u, v), centro x₀, malla de enteros y mitades
vals = [Rat(j, 2) for j in range(-8, 9)]
casos = [(A, B, C) for A in vals for B in vals for C in vals if A < B]
V.ok(all(nec(OI(A, B), C, aa) == (aa >= max(C - A, B - C))
         for A, B, C in casos for aa in (Rat(j, 2) for j in range(1, 13))),
     f"necesaria ⇔ x₀ − a ≤ u y v ≤ x₀ + a ⇔ a ≥ x₀ − u y a ≥ v − x₀ ⇔ a ≥ máx(x₀ − u, v − x₀) ({len(casos)} casos × 12 valores de a)",
     en=("solucion", "Necesaria: \\M{x_0 - a \\le u"))
V.ok(all(suf(OI(A, B), C, aa) == (aa <= min(C - A, B - C))
         for A, B, C in casos for aa in (Rat(j, 2) for j in range(1, 13))),
     "suficiente ⇔ u ≤ x₀ − a y x₀ + a ≤ v ⇔ a ≤ x₀ − u y a ≤ v − x₀ ⇔ a ≤ mín(x₀ − u, v − x₀) (con a > 0)",
     en=("solucion", "Suficiente: \\M{u \\le x_0 - a"))
V.ok(2 - (-2) == 4 and 5 - 2 == 3 and nec(Q, 2, 4) and not nec(Q, 2, Rat(399, 100)) and suf(Q, 2, 3)
     and not suf(Q, 2, Rat(301, 100)),
     "con x₀ = 2, u = −2 y v = 5: distancias 4 y 3; la necesaria empieza justo en a = 4 y la suficiente termina justo en a = 3")
fuera = [(A, B, C) for A, B, C in casos if not (A < C < B)]
V.ok(all(not suf(OI(A, B), C, aa) for A, B, C in fuera for aa in (Rat(j, 2) for j in range(1, 13)))
     and all(min(C - A, B - C) <= 0 for A, B, C in fuera)
     and all(nec(OI(A, B), C, aa) == (aa >= max(C - A, B - C)) for A, B, C in fuera for aa in (Rat(j, 2) for j in range(1, 13))),
     "si el centro no está en (u, v), una distancia no es positiva y «suficiente» no tiene solución con a > 0; la fórmula de la necesaria sigue valiendo")
V.ok(all(((P(C, aa) == OI(A, B)) == (C - aa == A and C + aa == B)) for A, B, C in casos for aa in (Rat(j, 2) for j in range(1, 13)))
     and all((C - A == B - C) == (C == (A + B) / 2) for A, B, C in casos)
     and (Rat(-2 + 5, 2) == Rat(3, 2) != 2)
     and not any(nec(Q, 2, aa) and suf(Q, 2, aa) for aa in MALLA),
     "«necesaria y suficiente» exige P = Q: las dos distancias iguales (x₀ = punto medio de Q); aquí el punto medio es 3/2 ≠ 2 y ningún a lo logra")
a72 = Rat(7, 2)
V.ok(P(2, a72) == OI(Rat(-3, 2), Rat(11, 2)) and 2 - a72 == Rat(-3, 2) and 2 + a72 == Rat(11, 2),
     "con a = 7/2: P = (−3/2, 11/2), de extremos 2 − 7/2 y 2 + 7/2")
V.ok(-2 < Rat(-3, 2) and Rat(11, 2) > 5 and not nec(Q, 2, a72) and not suf(Q, 2, a72)
     and 4 > a72 > 3,
     "con a = 7/2 entre 3 y 4, ni Q ⊆ P ni P ⊆ Q")
# 2.2 Los límites
V.ok(P(2, 4) == OI(-2, 6) and 2 - 4 == -2 and 2 + 4 == 6 and all(-2 < xx < 6 for xx in (Rat(j, 8) for j in range(-15, 40)))
     and OI(-2, 5).is_subset(OI(-2, 6)),
     "a = 4: P = (−2, 6); si −2 < x < 5, entonces −2 < x < 6 (Q ⊆ P, 5 < 6)")
P39 = P(2, Rat(39, 10))
V.ok(P39 == OI(Rat(-19, 10), Rat(59, 10)) and Rat(-39, 20) in Q and Rat(-39, 20) not in P39 and -2 < Rat(-39, 20) < Rat(-19, 10)
     and not nec(Q, 2, Rat(39, 10)),
     "a = 3.9: P = (−1.9, 5.9); x = −1.95 está en Q y no en P (−2 < −1.95 < −1.9)",
     en=("solucion", "Con $a = 3.9$:"))
V.ok(P(2, 3) == OI(-1, 5) and all(-2 < xx < 5 for xx in (Rat(j, 8) for j in range(-7, 40))) and -2 < -1
     and OI(-1, 5).is_subset(OI(-2, 5)),
     "a = 3: P = (−1, 5) y −1 < x < 5 implica −2 < x < 5 (P ⊆ Q, −2 < −1)")
P31 = P(2, Rat(31, 10))
V.ok(P31 == OI(Rat(-11, 10), Rat(51, 10)) and Rat(101, 20) in P31 and Rat(101, 20) not in Q and 5 < Rat(101, 20) < Rat(51, 10)
     and not suf(Q, 2, Rat(31, 10)),
     "a = 3.1: P = (−1.1, 5.1); x = 5.05 está en P y no en Q (5 < 5.05 < 5.1)",
     en=("solucion", "Con $a = 3.1$:"))
# monotonía y umbrales de las opciones
V.ok(all(P(2, a1).is_subset(P(2, a2)) for a1 in MALLA[:40] for a2 in MALLA[:40] if a1 <= a2)
     and sorted({OPC[i].start for i in range(4, 10)}) == [0, 2, 3, 4],
     "un a mayor da un P mayor (a más grande, más fácil de cumplir); los umbrales de las opciones son 2, 3 y 4 en los extremos finitos (y 5 en la cota superior de la opción ⑨)")
V.ok({OPC[i].end for i in (7, 8, 9)} == {2, 3, 5} and {OPC[i].start for i in (4, 5, 6)} == {2, 3, 4}
     and {2, 3, 4, 5} == {OPC[4].start, OPC[8].end, OPC[6].start, OPC[9].end},
     "umbrales que ofrecen las opciones: 2, 3, 4 y 5 (a ≥ 2, 3, 4 y a ≤ 2, 3, 5)")
# 2.3 Método directo
V.ok(2 - (-2) == 4 and 5 - 2 == 3,
     "método directo: distancias de 2 a −2 y a 5: 4 y 3",
     en=("solucion", "Distancias de $2$ a los extremos $-2$ y $5$"))
V.ok(conj_nec == {rat(aa) for aa in MALLA if aa >= 4} and conj_suf == {rat(aa) for aa in MALLA if aa <= 3},
     "método directo: necesaria a ≥ 4 (la mayor distancia); suficiente 0 < a ≤ 3 (la menor)",
     en=("solucion", "Necesaria: $a \\ge 4$ (la mayor)"))

# 2.4 Extremo cerrado, distractor ⑤, opciones y remisiones
def Pc(c, aa):
    """Intervalo cerrado |x − c| ≤ a."""
    return sp.Interval(c - aa, c + aa)


V.ok(all((Pc(2, aa).is_subset(Q) is True) == (aa < 3) for aa in MALLA)
     and all((Q.is_subset(Pc(2, aa)) is True) == (aa >= 4) for aa in MALLA)
     and 5 in Pc(2, 3) and 5 not in Q and Pc(2, 3) == sp.Interval(-1, 5) and Pc(2, 4) == sp.Interval(-2, 6)
     and Q.is_subset(Pc(2, 4)) is True,
     "con |x − 2| ≤ a: «suficiente» ⇔ 0 < a < 3 (con a = 3, x = 5 está en P y no en Q) y «necesaria» sigue siendo a ≥ 4 (malla 1/8, …, 16)")
V.ok(all((Pc(C, aa).is_subset(OI(A, B)) is True) == (C - aa > A and C + aa < B)
         for A, B, C in casos for aa in (Rat(j, 2) for j in range(1, 13)))
     and all((OI(A, B).is_subset(Pc(C, aa)) is True) == (C - aa <= A and B <= C + aa)
             for A, B, C in casos for aa in (Rat(j, 2) for j in range(1, 13)))
     and all((P(C, aa).is_subset(OI(A, B)) is True) == (C - aa >= A and C + aa <= B)
             for A, B, C in casos for aa in (Rat(j, 2) for j in range(1, 13))),
     "regla de «Lo que te llevas»: entre abiertos, ≤ en los extremos; con el contenido cerrado, |x − x₀| ≤ a dentro de (u, v) exige x₀ − a > u y x₀ + a < v (comparación estricta)",
     en=("solucion", "$x_0 - a > u$"))
V.ok(OPC[5] == sp.Interval(3, sp.oo) and P(2, 3) == OI(-1, 5) and 2 + 3 == 5 and 2 - 3 > -2
     and Rat(-3, 2) in Q and Rat(-3, 2) not in P(2, 3) and not nec(Q, 2, 3)
     and Rat(3) not in conj_nec,
     "distractor ⑤ (a ≥ 3): cubre el extremo 5 y no el −2; con a = 3, x = −1.5 está en Q y no en P = (−1, 5)")
forma_ge = [i for i in range(4, 10) if OPC[i].end == sp.oo]        # a ≥ …
forma_le = [i for i in range(4, 10) if OPC[i].start == 0]          # 0 < a ≤ …
V.ok(forma_ge == [4, 5, 6] and forma_le == [7, 8, 9] and casan(conj_nec) == [6] and casan(conj_suf) == [8]
     and conj_nec == {aa for aa in MALLA if aa >= 4} and conj_suf == {aa for aa in MALLA if 0 < aa <= 3}
     and not any(aa in conj_nec for aa in MALLA if aa < 4) and not any(aa in conj_suf for aa in MALLA if aa > 3),
     "control de sentido: la necesaria sale de la forma a ≥ … (④⑤⑥) y la suficiente de la forma 0 < a ≤ … (⑦⑧⑨); las opciones ofrecen las dos formas (tres de cada una), así que el control está en el resultado y no en la lista; si la necesaria saliera 0 < a ≤ …, la inclusión estaría invertida")
# remisiones, contra su clave oficial
r25 = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
m, = V.simbolos("m")
c194 = sp.solveset((3 - 5 * m) ** 2 - 9 * (m**2 + 1) <= 0, m, R)
conj_m = lambda rr: sp.solveset((3 - 5 * m) ** 2 - rr**2 * (m**2 + 1) <= 0, m, R)  # noqa: E731
V.ok("if and only if" in r25["B2019-1-4"]["enunciado"] and c194 == sp.Interval(0, Rat(15, 8))
     and conj_m(3) == sp.Interval(0, Rat(15, 8))
     and [rr for rr in (Rat(j, 2) for j in range(1, 41)) if conj_m(rr) == sp.Interval(0, Rat(15, 8))] == [3]
     and "\\dfrac{15}{8}" in r25["B2019-1-4"]["respuesta_oficial"] and "② 3" in r25["B2019-1-4"]["respuesta_oficial"],
     "cita B2019-1-4: la igualdad entre el conjunto de valores de m para los que la recta corta al círculo y un intervalo dado fija el radio r (única r de 1/2 a 20; clave oficial)")
en16 = r25["B2016-1-4"]["enunciado"]
dig = [(NN, MM) for NN in (1, 2) for MM in (1, 2)]
tablas = [(pp, qq) for pp in (False, True) for qq in (False, True)]
impl = lambda pp, qq: (not pp) or qq  # noqa: E731  (p ⇒ q)
V.ok("logically derived" in en16 and "If \\(M = 2\\), then \\(N = 2\\)" in en16
     and "If \\(N = 1\\), then \\(M = 1\\)" in en16 and r25["B2016-1-4"]["subtema_cod"] == "ALG.LOGICA"
     and all(((MM != 2) or (NN == 2)) == ((NN != 1) or (MM == 1)) for NN, MM in dig)
     and all(impl(pp, qq) == impl(not qq, not pp) for pp, qq in tablas)
     and not all(impl(pp, qq) == impl(qq, pp) for pp, qq in tablas),
     "cita B2016-1-4: con dígitos 1 o 2, «si M = 2, entonces N = 2» y «si N = 1, entonces M = 1» son contrapositivas (misma tabla de verdad); en general «si p, entonces q» equivale a «si no q, entonces no p» y no a «si q, entonces p»")
V.ok(sp.solveset(sp.Abs(2 * x - 1) < x + 2, x, R) == OI(Rat(-1, 3), 3)
     and sp.solveset((-(x + 2) < 2 * x - 1), x, R) & sp.solveset(2 * x - 1 < x + 2, x, R) == OI(Rat(-1, 3), 3)
     and "-\\dfrac{1}{3}" in r25["B2006-1-1"]["respuesta_oficial"] and "② 3" in r25["B2006-1-1"]["respuesta_oficial"],
     "cita B2006-1-1: |2x − 1| < x + 2 se abre en −(x + 2) < 2x − 1 < x + 2 y da (−1/3, 3) (clave oficial)")
V.ok(sp.solveset(-x < x**2, x, R) & sp.solveset(x**2 < 2 * x + 1, x, R) == OI(0, 1 + sp.sqrt(2))
     and "① 0" in r25["B2009-1-3"]["respuesta_oficial"] and "1+\\sqrt{2}" in r25["B2009-1-3"]["respuesta_oficial"],
     "cita B2009-1-3: −x < x² < 2x + 1 se resuelve por partes e intersecando: (0, 1 + √2) (clave oficial); aquí se interseca a ≥ 4 con a ≥ 3")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(P(2, 1) == OI(1, 3) and Rat(1) in sp.Interval.Lopen(0, 3) and Rat(0) in Q and Rat(0) not in P(2, 1)
     and not nec(Q, 2, 1) and (0**2 - 3 * 0 - 10) < 0 and abs(0 - 2) >= 1
     and suf(Q, 2, Rat(3)) and not nec(Q, 2, Rat(3)),
     "trampa, comprobación en 5 segundos: con a = 1 (en 0 < a ≤ 3), P = (1, 3) y x = 0 cumple x² − 3x − 10 < 0 y no |x − 2| < 1: «necesaria» no es 0 < a ≤ 3")
V.ok(not nec(Q, 2, Rat(7, 2)) and all(not nec(Q, 2, aa) for aa in MALLA if aa <= 3),
     "trampa: ningún a ≤ 3 hace necesaria la condición (el C erróneo no vale)")

# =============================================================================================
# 4. Figura (figuras/solucion.tex): P(4) = (−2, 6), Q = (−2, 5), P(3) = (−1, 5); ventana x ∈ [−2.7, 6.9]
# =============================================================================================
V.ok(P(2, 4) == OI(-2, 6) and Q == OI(-2, 5) and P(2, 3) == OI(-1, 5)
     and OI(-2, 5).is_subset(P(2, 4)) and P(2, 3).is_subset(OI(-2, 5)),
     "figura: P(4) = (−2, 6) contiene a Q = (−2, 5) y P(3) = (−1, 5) está dentro de Q, como dice el pie")
V.ok(all(-2.7 <= v <= 6.9 for v in (-2, -1, 2, 5, 6)) and 4 * (6.9 + 2.7) <= 41.9 + 1e-9,
     "figura: los extremos −2, −1, 5, 6 y el centro 2 caben en la ventana [−2.7, 6.9]; la recta mide 38.4 mm ≤ 41.9 mm")

# =============================================================================================
# 5. Prácticas
# =============================================================================================
# --- Gemela: x² − x − 6 < 0 y |x − 1| < a
Qg = sp.solveset(x**2 - x - 6 < 0, x, R)
V.ok(sp.expand((x - 3) * (x + 2)) == x**2 - x - 6 and sp.solve(x**2 - x - 6, x) == [-2, 3] and -2 + 3 == 1 and (-2) * 3 == -6,
     "gemela: x² − x − 6 = (x − 3)(x + 2), raíces −2 y 3 (suma 1, producto −6)")
V.ok(Qg == OI(-2, 3) and sp.solveset((x - 3) * (x + 2) < 0, x, R) == OI(-2, 3),
     "gemela: (x − 3)(x + 2) < 0 ⇔ −2 < x < 3: A = −2, B = 3",
     en=("respuestas", "\\M{(x - 3)(x + 2) < 0 \\iff -2 < x < 3}"))
V.ok(all(sp.solveset(sp.Abs(x - 1) < aa, x, R) == P(1, aa) for aa in MALLA[:16]) and P(1, a).start == 1 - a and P(1, a).end == 1 + a,
     "gemela: |x − 1| < a ⇔ 1 − a < x < 1 + a",
     en=("respuestas", "\\M{|x - 1| < a \\iff 1 - a < x < 1 + a}"))
V.ok(all(nec(Qg, 1, aa) == (1 - aa <= -2 and 3 <= 1 + aa) == (aa >= 3) for aa in MALLA),
     "gemela: Q ⊆ P ⇔ 1 − a ≤ −2 y 3 ≤ 1 + a ⇔ a ≥ 3",
     en=[("respuestas", "Necesaria: \\M{(-2, 3) \\subseteq (1 - a, 1 + a)}"),
         ("respuestas", "\\M{a \\ge 3 \\quad\\text{y}\\quad a \\ge 2}, es decir")])
V.ok(all(suf(Qg, 1, aa) == (-2 <= 1 - aa and 1 + aa <= 3) == (aa <= 2) for aa in MALLA)
     and inter(a <= 3, a <= 2, a > 0) == sp.Interval.Lopen(0, 2),
     "gemela: P ⊆ Q ⇔ −2 ≤ 1 − a y 1 + a ≤ 3 ⇔ a ≤ 3 y a ≤ 2; con a > 0, 0 < a ≤ 2",
     en=[("respuestas", "Suficiente: \\M{(1 - a, 1 + a) \\subseteq (-2, 3)}"),
         ("respuestas", "\\M{a \\le 3 \\quad\\text{y}\\quad a \\le 2}; con")])
V.ok(1 - (-2) == 3 and 3 - 1 == 2 and max(3, 2) == 3 and min(3, 2) == 2,
     "gemela: distancias de 1 a los extremos: 3 y 2", en=("respuestas", "Distancias de $1$ a los extremos"))
OPG = {0: 1, 1: 2, 2: 3, 3: -2, 4: -3, 5: sp.Interval(2, sp.oo), 6: sp.Interval(3, sp.oo),
       7: sp.Interval.Lopen(0, 2), 8: sp.Interval.Lopen(0, 3), 9: sp.Interval.Lopen(0, 6)}
cn = {aa for aa in MALLA if nec(Qg, 1, aa)}
cs = {aa for aa in MALLA if suf(Qg, 1, aa)}
casan_g = lambda conj_a: [i for i in range(5, 10) if {aa for aa in MALLA if aa in OPG[i]} == conj_a]  # noqa: E731
V.ok(OPG[3] == Qg.start and OPG[2] == Qg.end and casan_g(cn) == [6] and casan_g(cs) == [7],
     "gemela: las opciones casan una a una: A = −2 → ③, B = 3 → ②, C = {a ≥ 3} → ⑥, D = {0 < a ≤ 2} → ⑦")
V.ok(casan_g(cs) != casan(conj_suf) and (Qg != Q),
     "gemela: respuesta distinta de la del oficial (otra cuadrática, otro centro, otras opciones)")
V.ok(OI(0, 2) == P(1, 1) and Rat(1) in OI(0, 2) and Rat(-3, 2) in Qg and Rat(-3, 2) not in P(1, 1) and not nec(Qg, 1, 1)
     and casan_g(cs) == [7] and casan_g(cn) == [6],
     "gemela, «Si se obtuvo C: 0 < a ≤ 2»: con a = 1, P = (0, 2) y x = −1.5 está en Q y no en P; el intercambio da ⑦ y ⑥")

# --- Variación: |x − 1| < 3 necesaria y suficiente para x² − 2x − k < 0 (por Vieta)
V.ok(sp.solveset(sp.Abs(x - 1) < 3, x, R) == OI(-2, 4) and P(1, 3) == OI(-2, 4),
     "variación: |x − 1| < 3 ⇔ −2 < x < 4",
     en=("respuestas", "\\M{|x - 1| < 3 \\iff -2 < x < 4}"))
KV = [Rat(j, 2) for j in range(-8, 41)]
V.ok(sp.discriminant(x**2 - 2 * x - k, x) == 4 + 4 * k
     and all(sp.solveset(x**2 - 2 * x - kv < 0, x, R) == OI(1 - sp.sqrt(1 + kv), 1 + sp.sqrt(1 + kv)) for kv in KV if kv > -1)
     and all(sp.solveset(x**2 - 2 * x - kv < 0, x, R) == sp.EmptySet for kv in KV if kv <= -1)
     and sp.EmptySet != OI(-2, 4),
     "variación: con k > −1 (discriminante 4 + 4k > 0) hay dos raíces y x² − 2x − k < 0 es el intervalo entre ellas; con k ≤ −1 el conjunto es vacío y no es (−2, 4) (k = −4, …, 20 en pasos de 1/2)",
     en=("respuestas", "Si $k > -1$, $x^2 - 2x - k$ tiene dos raíces"))
V.ok(all((sp.solveset(x**2 - 2 * x - kv < 0, x, R) == OI(-2, 4)) == (kv > -1 and sorted(sp.solve(x**2 - 2 * x - kv, x)) == [-2, 4])
         for kv in KV)
     and all((sp.solveset(x**2 - 2 * x - kv < 0, x, R) == OI(-2, 4)) == (kv == 8) for kv in KV),
     "variación: los conjuntos son iguales ⇔ las raíces de x² − 2x − k son −2 y 4 (⇔ k = 8, en el barrido de k = −4, …, 20)",
     en=("respuestas", "Conjuntos iguales: las raíces de"))
V.ok(sp.Poly(x**2 - 2 * x - k, x).all_coeffs() == [1, -2, -k] and sp.expand((x + 2) * (x - 4)) == x**2 - 2 * x - 8
     and (-2) * 4 == -8 and sp.solve(sp.Eq(-k, (-2) * 4), k) == [8],
     "variación, Vieta: el término independiente −k es el producto de las raíces: −k = (−2)·4 = −8, k = 8",
     en=("respuestas", "Producto de las raíces:"))
suma_k = {sum(sp.solve(x**2 - 2 * x - kv, x)) for kv in KV if kv > -1}
da_k = lambda A, B: [kv for kv in KV if sp.solveset(x**2 - 2 * x - kv < 0, x, R) == OI(A, B)]  # noqa: E731
V.ok(-2 + 4 == 2 and suma_k == {2} and sp.Poly(x**2 - 2 * x - k, x).all_coeffs()[1] == -2
     and da_k(-2, 4) == [8] and da_k(-2, 5) == [] and da_k(-1, 4) == [] and da_k(-3, 4) == []
     and P(1, 3).start == -2 and P(1, 3).end == 4,
     "variación, Vieta: la suma de las raíces vale 2 para todo k, y −2 + 4 = 2 es compatible; con un intervalo cuya suma de extremos no es 2, como (−2, 5), (−1, 4) o (−3, 4), ningún k de −4, …, 20 lo da",
     en=("respuestas", "Suma de las raíces:"))
V.ok(sp.factor(x**2 - 2 * x - 8) == (x - 4) * (x + 2) and sp.solveset((x - 4) * (x + 2) < 0, x, R) == OI(-2, 4)
     and sp.solveset(x**2 - 2 * x - 8 < 0, x, R) == sp.solveset(sp.Abs(x - 1) < 3, x, R),
     "variación, comprobación: x² − 2x − 8 = (x − 4)(x + 2) < 0 ⇔ −2 < x < 4, igual que |x − 1| < 3",
     en=("respuestas", "Comprobación: \\M{x^2 - 2x - 8 = (x - 4)(x + 2) < 0"))
V.ok(sp.expand((x**2 - 2 * x - k).subs(k, -8)) == x**2 - 2 * x + 8 and sp.solveset(x**2 - 2 * x + 8 < 0, x, R) == sp.EmptySet
     and sp.discriminant(x**2 - 2 * x + 8, x) < 0,
     "variación, «Si se obtuvo k = −8»: se iguala k, y no −k, al producto −8; x² − 2x + 8 es siempre positivo y el conjunto es vacío")
V.ok(8 != -2 and 8 != 5, "variación: k = 8 no coincide con ninguna respuesta del oficial")

# --- Transferencia: cuatro pares (p, q)
R_ = R
p1 = sp.solveset(x**2 - 4 * x + 3, x, R_)
q1 = sp.solveset(x - 1, x, R_)
V.ok(sp.factor(x**2 - 4 * x + 3) == (x - 1) * (x - 3) and p1 == sp.FiniteSet(1, 3) and q1 == sp.FiniteSet(1),
     "transferencia (1): x² − 4x + 3 = (x − 1)(x − 3); P = {1, 3} y Q = {1}",
     en=("respuestas", "(1) \\M{x^2 - 4x + 3 = (x - 1)(x - 3)}"))
V.ok(q1.is_subset(p1) is True and p1.is_subset(q1) is False and 3 in p1 and 3 not in q1,
     "transferencia (1): Q ⊆ P y P ⊄ Q (x = 3 cumple p y no q): necesaria, no suficiente",
     en=("respuestas", "$Q \\subseteq P$ y $P \\not\\subseteq Q$: necesaria"))
p2 = sp.Interval.open(1, sp.oo)
q2 = sp.solveset(x**2 > 1, x, R_)
V.ok(q2 == sp.Union(sp.Interval.open(-sp.oo, -1), sp.Interval.open(1, sp.oo)) and sp.solveset(sp.Abs(x) > 1, x, R_) == q2,
     "transferencia (2): x² > 1 ⇔ x < −1 o x > 1; Q = (−∞, −1) ∪ (1, ∞)",
     en=("respuestas", "(2) \\M{x^2 > 1 \\iff x < -1"))
V.ok(p2.is_subset(q2) is True and q2.is_subset(p2) is False and -2 in q2 and -2 not in p2,
     "transferencia (2): P ⊆ Q y Q ⊄ P (x = −2 cumple q y no p): suficiente, no necesaria",
     en=("respuestas", "$P \\subseteq Q$ y $Q \\not\\subseteq P$: suficiente"))
p3 = sp.solveset(sp.Abs(x - 1) < 2, x, R_)
q3 = sp.solveset(x**2 - 2 * x - 3 < 0, x, R_)
V.ok(p3 == OI(-1, 3) and sp.solveset(sp.Abs(x - 1) < 2, x, R_) == OI(-1, 3),
     "transferencia (3): |x − 1| < 2 ⇔ −1 < x < 3",
     en=("respuestas", "(3) \\M{|x - 1| < 2 \\iff -1 < x < 3}"))
V.ok(sp.factor(x**2 - 2 * x - 3) == (x + 1) * (x - 3) and q3 == OI(-1, 3) and sp.solveset((x + 1) * (x - 3) < 0, x, R_) == OI(-1, 3),
     "transferencia (3): x² − 2x − 3 = (x + 1)(x − 3) < 0 ⇔ −1 < x < 3",
     en=("respuestas", "\\M{x^2 - 2x - 3 = (x + 1)(x - 3) < 0 \\iff -1 < x < 3}"))
V.ok(p3 == q3 and p3.is_subset(q3) and q3.is_subset(p3),
     "transferencia (3): P = Q: necesaria y suficiente",
     en=("respuestas", "$P = Q$: necesaria y suficiente ‖ doble inclusión"))
p4, q4 = OI(-2, 2), sp.Interval.open(1, sp.oo)
V.ok(sp.solveset(sp.Abs(x) < 2, x, R_) == p4 and sp.solveset(x > 1, x, R_) == q4
     and 3 in q4 and 3 not in p4 and -1 in p4 and -1 not in q4
     and p4.is_subset(q4) is False and q4.is_subset(p4) is False,
     "transferencia (4): P = (−2, 2), Q = (1, ∞); x = 3 está en Q y no en P; x = −1 está en P y no en Q: ninguna inclusión",
     en=("respuestas", "(4) $P = (-2, 2)$ y $Q = (1, +\\infty)$"))
p5 = sp.Interval(-1, 3)
V.ok(sp.solveset(sp.Abs(x - 1) <= 2, x, R_) == p5 and sp.solveset(-1 <= x, x, R_) & sp.solveset(x <= 3, x, R_) == p5
     and q3 == OI(-1, 3) and p5 != q3,
     "transferencia (5): |x − 1| ≤ 2 ⇔ −1 ≤ x ≤ 3: P = [−1, 3] y Q = (−1, 3), la de (3)",
     en=("respuestas", "(5) \\M{|x - 1| \\le 2 \\iff -1 \\le x \\le 3}"))
V.ok(q3.is_subset(p5) is True and p5.is_subset(q3) is False and -1 in p5 and -1 not in q3 and 3 in p5 and 3 not in q3,
     "transferencia (5): Q ⊆ P y P ⊄ Q (x = −1 cumple p y no q): necesaria, no suficiente",
     en=("respuestas", "$Q \\subseteq P$, pero $P \\not\\subseteq Q$: necesaria, no suficiente"))
V.ok([(q1.is_subset(p1) is True, p1.is_subset(q1) is True), (q2.is_subset(p2) is True, p2.is_subset(q2) is True),
      (q3.is_subset(p3) is True, p3.is_subset(q3) is True), (q4.is_subset(p4) is True, p4.is_subset(q4) is True),
      (q3.is_subset(p5) is True, p5.is_subset(q3) is True)]
     == [(True, False), (False, True), (True, True), (False, False), (True, False)],
     "transferencia: los cinco pares dan necesaria, suficiente, ambas, ninguna y, con el extremo cerrado, necesaria")
V.ok(abs(-1 - 1) == 2 and 2 <= 2 and (-1) ** 2 - 2 * (-1) - 3 == 0 and not (0 < 0) and -1 in p5 and -1 not in q3
     and p5 != q3,
     "transferencia, «Si se obtuvo (5) necesaria y suficiente»: x = −1 cumple |x − 1| ≤ 2 y no x² − 2x − 3 < 0 (da 0)")
V.ok(Rat(-2) in q2 and Rat(-2) not in p2 and q2.is_subset(p2) is False,
     "transferencia, «Si se obtuvo (2) necesaria»: x² > 1 no obliga a x > 1 (x = −2)")

# --- Propiedad que la gemela debe conservar: el centro de |x − c| < a no es el punto medio de las raíces
# (oficial: c = 2 frente a 3/2; gemela: c = 1 frente a 1/2); por eso las dos cotas no se tocan
V.ok(Rat(-2 + 5, 2) == Rat(3, 2) != 2 and Rat(-2 + 3, 2) == Rat(1, 2) != 1
     and 2 - (-2) != 5 - 2 and 1 - (-2) != 3 - 1 and not (cn & cs) and not (conj_nec & conj_suf)
     and all(OI(-2, 3) != P(1, aa) for aa in MALLA),
     "gemela: conserva la propiedad del oficial: el centro 1 no es el punto medio 1/2 de las raíces −2 y 3 (distancias 3 y 2); "
     "ningún a hace P = Q y las cotas a ≥ 3 y a ≤ 2 no se tocan, como en el oficial (4 y 3 con centro 2 frente a 3/2)")

# --- Combinada (d): lógica (necesaria / suficiente) + radicales con raíz extraña
def equiv_rad(c0):
    """√(x + c0) = x ⇔ x + c0 = x² y x ≥ 0, sobre una malla de medios que contiene las raíces."""
    return all(((t + c0 >= 0) and sp.sqrt(t + c0) == t) == (t + c0 == t**2 and t >= 0) for t in (Rat(j, 2) for j in range(-12, 13)))


V.ok(equiv_rad(2) and equiv_rad(6),
     "combinada: √(x + c) = x ⇔ x + c = x² y x ≥ 0 (c = 2 y c = 6; malla de medios de −6 a 6)",
     en=[("respuestas:combinada", "raíz no negativa: se eleva al cuadrado con la condición $x \\ge 0$"),
         ("respuestas:combinada", "misma regla")])
P1 = sp.solveset(sp.Eq(sp.sqrt(x + 2), x), x, R)
Q1 = sp.solveset(x**2 - x - 2, x, R)
V.ok(sp.factor(x**2 - x - 2) == (x - 2) * (x + 1) and Q1 == sp.FiniteSet(-1, 2) and -1 + 2 == 1 and (-1) * 2 == -2,
     "combinada (1): x² − x − 2 = (x − 2)(x + 1) = 0 ⇔ x = 2 o x = −1 (suma 1, producto −2)",
     en=("respuestas:combinada", "raíces: suma $1$, producto $-2$"))
V.ok(P1 == sp.FiniteSet(2) and sp.sqrt(4) == 2 and sp.sqrt(1) == 1 != -1 and (-1) < 0 and 2 >= 0,
     "combinada (1): P = {2}: x = 2 cumple √4 = 2 y x = −1 no cumple √1 = 1 ≠ −1 (raíz extraña)",
     en=("respuestas:combinada", "$\\sqrt{1} = 1 \\ne -1$: raíz extraña"))
V.ok(P1.is_subset(Q1) is True and Q1.is_subset(P1) is False and -1 in Q1 and -1 not in P1 and P1 != Q1,
     "combinada (1): P ⊆ Q y Q ⊄ P (x = −1 cumple q y no p): p suficiente, no necesaria",
     en=("respuestas:combinada", "$x = -1$ cumple $q$ y no $p$"))
P2 = sp.solveset(sp.Eq(sp.sqrt(x + 6), x), x, R)
Q2 = sp.solveset(x**2 - x - 6, x, R)
Q2c = Q2 & sp.Interval(0, sp.oo)
V.ok(sp.factor(x**2 - x - 6) == (x - 3) * (x + 2) and Q2 == sp.FiniteSet(-2, 3) and -2 + 3 == 1 and (-2) * 3 == -6,
     "combinada (2): x² − x − 6 = (x − 3)(x + 2) = 0 ⇔ x = 3 o x = −2 (suma 1, producto −6)",
     en=("respuestas:combinada", "raíces: suma $1$, producto $-6$"))
V.ok(P2 == sp.FiniteSet(3) and sp.sqrt(3 + 6) == 3 and -2 < 0 and sp.sqrt(-2 + 6) == 2 != -2 and Q2c == sp.FiniteSet(3),
     "combinada (2): P = {3} (√9 = 3; x = −2 no cumple x ≥ 0, pues √4 = 2 ≠ −2) y Q = {x : x² − x − 6 = 0 y x ≥ 0} = {3}",
     en=("respuestas:combinada", "$P = \\{3\\}$, pues $\\sqrt{3 + 6} = 3$"))
V.ok(P2 == Q2c and P2.is_subset(Q2c) is True and Q2c.is_subset(P2) is True and Q2 != P2,
     "combinada (2): P = Q: necesaria y suficiente; sin la condición x ≥ 0, Q = {−2, 3} sería mayor que P",
     en=[("respuestas:combinada", "la condición de $q$ elimina la raíz extraña $-2$"), ("respuestas:combinada", "doble inclusión")])
V.ok(Q1.is_subset(P1) is False and P1.is_subset(Q1) is True and Rat(-1) not in P1,
     "combinada, «Si se obtuvo (1) necesaria y suficiente / necesaria»: x = −1 está en Q y no en P (Q ⊄ P); solo vale P ⊆ Q (suficiente)")
V.ok(P1 != Q1 and P2 == Q2c and [P1.is_subset(Q1) is True, Q1.is_subset(P1) is True] != [P2.is_subset(Q2c) is True, Q2c.is_subset(P2) is True],
     "combinada: los dos incisos dan veredictos distintos (suficiente / necesaria y suficiente), distintos del veredicto sobre intervalos del oficial")

# --- Intención (e): el centro de |x − c| < a es (o no es) el punto medio de Q = (−3, 7)
Qi = sp.solveset(x**2 - 4 * x - 21 < 0, x, R)
V.ok(sp.factor(x**2 - 4 * x - 21) == (x - 7) * (x + 3) and Qi == OI(-3, 7) and sp.solveset((x - 7) * (x + 3) < 0, x, R) == OI(-3, 7)
     and -3 + 7 == 4 and (-3) * 7 == -21,
     "intención: x² − 4x − 21 = (x − 7)(x + 3) < 0 ⇔ −3 < x < 7 (suma 4, producto −21)",
     en=("respuestas:intencion", "raíces $-3$ y $7$: suma $4$, producto $-21$"))
V.ok(all(sp.solveset(sp.Abs(x - cc) < aa, x, R) == P(cc, aa) for cc in (1, 2) for aa in MALLA[:16])
     and sp.simplify(P(sp.Symbol("c", real=True), a).start - (sp.Symbol("c", real=True) - a)) == 0
     and sp.simplify(P(sp.Symbol("c", real=True), a).end - (sp.Symbol("c", real=True) + a)) == 0,
     "intención: |x − c| < a ⇔ c − a < x < c + a (c = 1, 2 con a = 1/8, …, 2, y simbólicamente)",
     en=("respuestas:intencion", "intervalo de centro $c$ y radio $a$"))
V.ok(2 - (-3) == 7 - 2 == 5 and Rat(-3 + 7, 2) == 2 and Rat(7 - (-3), 2) == 5,
     "intención (1): con c = 2 las distancias a los extremos son 5 y 5; 2 es el punto medio de Q y 5 su radio",
     en=("respuestas:intencion", "iguales: el $2$ es el punto medio de $Q$"))
V.ok(all(nec(Qi, 2, aa) == (2 - aa <= -3 and 7 <= 2 + aa) == (aa >= 5) for aa in MALLA)
     and inter(a >= 5, a >= 5) == sp.Interval(5, sp.oo),
     "intención (1): Q ⊆ P ⇔ 2 − a ≤ −3 y 7 ≤ 2 + a ⇔ a ≥ 5 y a ≥ 5 (malla de a de 1/8 a 16)",
     en=("respuestas:intencion", "Necesaria: \\M{2 - a \\le -3"))
V.ok(all(suf(Qi, 2, aa) == (-3 <= 2 - aa and 2 + aa <= 7) == (aa <= 5) for aa in MALLA)
     and inter(a <= 5, a <= 5, a > 0) == sp.Interval.Lopen(0, 5),
     "intención (1): P ⊆ Q ⇔ −3 ≤ 2 − a y 2 + a ≤ 7 ⇔ a ≤ 5; con a > 0, 0 < a ≤ 5",
     en=("respuestas:intencion", "Suficiente: \\M{-3 \\le 2 - a"))
V.ok([aa for aa in MALLA if nec(Qi, 2, aa) and suf(Qi, 2, aa)] == [5] and P(2, 5) == Qi and Qi.is_subset(P(2, 5)) and P(2, 5).is_subset(Qi),
     "intención (1): necesaria y suficiente solo para a = 5 (en la malla), y entonces P = (−3, 7) = Q",
     en=("respuestas:intencion", "las dos cotas se tocan en un solo valor"))
V.ok(1 - (-3) == 4 and 7 - 1 == 6 and 4 != 6 and Rat(-3 + 7, 2) != 1,
     "intención (2): con c = 1 las distancias a los extremos son 4 y 6; 1 no es el punto medio de Q",
     en=("respuestas:intencion", "distintas: el $1$ no es el punto medio de $Q$"))
V.ok(all(nec(Qi, 1, aa) == (1 - aa <= -3 and 7 <= 1 + aa) == (aa >= 6) for aa in MALLA)
     and inter(a >= 4, a >= 6) == sp.Interval(6, sp.oo),
     "intención (2): Q ⊆ P ⇔ 1 − a ≤ −3 y 7 ≤ 1 + a ⇔ a ≥ 4 y a ≥ 6 ⇔ a ≥ 6",
     en=("respuestas:intencion", "$Q \\subseteq P$: la mayor distancia"))
V.ok(all(suf(Qi, 1, aa) == (-3 <= 1 - aa and 1 + aa <= 7) == (aa <= 4) for aa in MALLA)
     and inter(a <= 4, a <= 6, a > 0) == sp.Interval.Lopen(0, 4),
     "intención (2): P ⊆ Q ⇔ −3 ≤ 1 − a y 1 + a ≤ 7 ⇔ a ≤ 4 y a ≤ 6; con a > 0, 0 < a ≤ 4",
     en=("respuestas:intencion", "$P \\subseteq Q$: la menor distancia"))
franja = [aa for aa in MALLA if not nec(Qi, 1, aa) and not suf(Qi, 1, aa)]
V.ok(not [aa for aa in MALLA if nec(Qi, 1, aa) and suf(Qi, 1, aa)] and franja == [aa for aa in MALLA if 4 < aa < 6]
     and all(P(1, aa) != Qi for aa in MALLA) and (inter(a >= 6, a <= 4) == sp.EmptySet),
     "intención (2): ningún a cumple a ≥ 6 y a ≤ 4, y para 4 < a < 6 no vale ninguna inclusión (malla de a de 1/8 a 16)",
     en=("respuestas:intencion", "las cotas no se tocan: queda una franja de valores"))
V.ok(P(1, 5) == OI(-4, 6) and Rat(13, 2) in Qi and Rat(13, 2) not in P(1, 5) and Rat(-7, 2) in P(1, 5) and Rat(-7, 2) not in Qi
     and 6 < Rat(13, 2) < 7 and -4 < Rat(-7, 2) < -3 and not nec(Qi, 1, 5) and not suf(Qi, 1, 5),
     "intención (2): con a = 5, P = (−4, 6); 6.5 ∈ Q ∖ P y −3.5 ∈ P ∖ Q; no vale ninguna inclusión, aunque en (1) a = 5 servía",
     en=("respuestas:intencion", "ni $Q \\subseteq P$ ni $P \\subseteq Q$"))
V.ok(Rat(-3 + 7, 2) == 2 and 2 - (-3) == 7 - 2 and 1 - (-3) != 7 - 1,
     "intención (3): propiedad: el centro 2 es el punto medio de Q = (−3, 7) y las dos distancias coinciden; el centro 1 no lo es",
     en=("respuestas:intencion", "propiedad: el centro es el punto medio de $Q$"))
CS = [Rat(j) for j in range(-4, 9)]
V.ok(all(nec(Qi, cc, aa) == (aa >= max(cc + 3, 7 - cc)) and suf(Qi, cc, aa) == (0 < aa <= min(cc + 3, 7 - cc))
         for cc in CS for aa in MALLA[::2]),
     "intención (3): para el centro c, Q ⊆ P ⇔ a ≥ máx(c + 3, 7 − c) y P ⊆ Q ⇔ 0 < a ≤ mín(c + 3, 7 − c) (13 centros, 64 valores de a)",
     en=("respuestas:intencion", "las desigualdades de (1) y (2) con el centro $c$"))
cc_ = sp.Symbol("c", real=True)
CSI = [Rat(j, 4) for j in range(-11, 28)]          # centros c = −11/4, …, 27/4, todos en (−3, 7)
V.ok(sp.simplify(cc_ - (-3) - (cc_ + 3)) == 0 and all(-3 < cc < 7 and cc + 3 > 0 and 7 - cc > 0 for cc in CSI)
     and (sp.solveset(cc_ + 3 > 0, cc_, R) & sp.solveset(7 - cc_ > 0, cc_, R)) == OI(-3, 7),
     "intención (3): con −3 < c < 7, las distancias a los extremos de Q son c − (−3) = c + 3 y 7 − c, ambas positivas (y solo entonces)",
     en=("respuestas:intencion", "las dos positivas"))
MALLA_F = [Rat(j, 8) for j in range(1, 129)]
franjas_ok = True
for cc in CSI:
    lo_, hi_ = min(cc + 3, 7 - cc), max(cc + 3, 7 - cc)
    ninguna = [aa for aa in MALLA_F if not nec(Qi, cc, aa) and not suf(Qi, cc, aa)]
    franjas_ok = franjas_ok and ninguna == [aa for aa in MALLA_F if lo_ < aa < hi_]
V.ok(franjas_ok,
     "intención (3): para cada centro c = −11/4, …, 27/4, |x − c| < a no es ni necesaria ni suficiente exactamente cuando "
     "mín(c + 3, 7 − c) < a < máx(c + 3, 7 − c) (malla de a de 1/8 a 16)",
     en=("respuestas:intencion", "no vale ninguna de las dos inclusiones"))
long_c = sp.Max(cc_ + 3, 7 - cc_) - sp.Min(cc_ + 3, 7 - cc_)
V.ok(all(long_c.subs(cc_, cc) == abs((cc + 3) - (7 - cc)) == abs(2 * cc - 4) == 2 * abs(cc - 2) for cc in CSI)
     and sp.simplify(sp.Abs(2 * cc_ - 4) - 2 * sp.Abs(cc_ - 2)) == 0 and sp.expand((cc_ + 3) - (7 - cc_)) == 2 * cc_ - 4,
     "intención (3): longitud = máx − mín = |(c + 3) − (7 − c)| = |2c − 4| = 2|c − 2| (39 centros exactos y SymPy)",
     en=("respuestas:intencion", "el mayor menos el menor de dos números"))
V.ok(all(2 * abs(cc - 2) == 2 * abs(cc - Rat(-3 + 7, 2)) for cc in CSI) and long_c.subs(cc_, 2) == 0
     and [aa for aa in MALLA_F if nec(Qi, 2, aa) and suf(Qi, 2, aa)] == [5]
     and not [aa for aa in MALLA_F if not nec(Qi, 2, aa) and not suf(Qi, 2, aa)],
     "intención (3): |c − 2| es la distancia de c al punto medio 2 de Q; con c = 2 la franja es vacía (longitud 0) y solo a = 5 es necesaria y suficiente",
     en=("respuestas:intencion", "la franja mide el doble de lo que el centro se aparta"))
V.ok(long_c.subs(cc_, 2) == 2 * 0 == 0 and long_c.subs(cc_, 1) == 2 * 1 == 2 == 6 - 4
     and franja == [aa for aa in MALLA if 4 < aa < 6],
     "intención (3): comprobación: c = 2 da 0 (inciso 1) y c = 1 da 2, la longitud de 4 < a < 6 (inciso 2)",
     en=("respuestas:intencion", "coincide con los incisos anteriores"))
sol6 = sp.solveset(sp.Eq(2 * sp.Abs(cc_ - 2), 6), cc_, R)
V.ok(sol6 == sp.FiniteSet(-1, 5) and sp.solveset(sp.Eq(sp.Abs(cc_ - 2), 3), cc_, R) == sol6
     and all(cc in OI(-3, 7) for cc in sol6) and [cc for cc in CSI if long_c.subs(cc_, cc) == 6] == [-1, 5],
     "intención (3): 2|c − 2| = 6 ⇔ |c − 2| = 3 ⇔ c = −1 o c = 5, ambos en (−3, 7) (SymPy y los 39 centros de la malla)",
     en=("respuestas:intencion", "los dos valores están entre $-3$ y $7$"))
fr5 = [aa for aa in MALLA_F if not nec(Qi, 5, aa) and not suf(Qi, 5, aa)]
frm1 = [aa for aa in MALLA_F if not nec(Qi, -1, aa) and not suf(Qi, -1, aa)]
V.ok((5 + 3, 7 - 5) == (8, 2) and (-1 + 3, 7 - (-1)) == (2, 8) and fr5 == frm1 == [aa for aa in MALLA_F if 2 < aa < 8] and 8 - 2 == 6,
     "intención (3): con c = 5 las distancias son 8 y 2, con c = −1 son 2 y 8; en los dos la franja es 2 < a < 8, de longitud 6 (malla de a)",
     en=("respuestas:intencion", "en los dos casos la franja es $2 < a < 8$"))
V.ok(sp.solveset(sp.Eq(2 * cc_ - 4, 6), cc_, R) == sp.FiniteSet(5) and all(long_c.subs(cc_, cc) == 4 - 2 * cc for cc in CSI if cc < 2)
     and 4 - 2 * (-1) == 6 and long_c.subs(cc_, -1) == 6,
     "intención, «Si se obtuvo solo c = 5»: 2c − 4 = 6 da solo c = 5; para c < 2 la longitud es 4 − 2c, que vale 6 en c = −1")
V.ok(not (Qi.is_subset(P(2, 1)) is True) and Rat(0) in Qi and Rat(0) not in P(2, 1) and suf(Qi, 2, 1) and P(2, 1) == OI(1, 3)
     and all(nec(Qi, 2, aa) != suf(Qi, 2, aa) for aa in MALLA if aa != 5),
     "intención, «Si se obtuvo (1) necesaria 0 < a ≤ 5»: con a = 1, P = (1, 3), x = 0 está en Q y no en P; fuera de a = 5, en (1) solo vale una de las dos inclusiones")
V.ok(P(1, 5) == OI(-4, 6) and not Qi.is_subset(P(1, 5)) and not P(1, 5).is_subset(Qi),
     "intención, «Si se obtuvo (2) necesaria y suficiente con a = 5»: P = (−4, 6) no contiene a Q ni está contenido en Q")
# --- Las respuestas nuevas frente a todo el corpus (datos/problemas.csv), no solo frente al oficial y a la gemela
import csv  # noqa: E402
import re  # noqa: E402

with open(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv", encoding="utf-8-sig", newline="") as fh:
    claves_corpus = {r_["id"]: [re.sub(r"^[⓪①②③④⑤⑥⑦⑧⑨]\s*", "", c_.strip()).strip("() ").replace("−", "-") for c_ in r_["clave"].split(" | ")]
                     for r_ in csv.DictReader(fh)}


def _norm_tex(s_):
    return re.sub(r"\s+", "", str(s_).replace("\\dfrac", "\\frac").replace("−", "-"))


def claves_iguales(resp):
    """Oficiales cuya clave completa (todas sus casillas, en orden) coincide con la respuesta `resp` de un inciso."""
    return [pid for pid, cas in claves_corpus.items()
            if len(cas) == len(resp) and all(_norm_tex(v_) == _norm_tex(o_) for v_, o_ in zip(resp, cas))]


def casillas_con(valor):
    """Oficiales con alguna casilla igual a `valor` (comparación de una sola casilla)."""
    return sorted(pid for pid, cas in claves_corpus.items() if any(_norm_tex(valor) == _norm_tex(o_) for o_ in cas))


RESP_INTENCION = {
    "(1)": ["a \\ge 5", "0 < a \\le 5", "5"],
    "(2)": ["a \\ge 6", "0 < a \\le 4"],
    "(3)": ["2\\,|c - 2|", "-1", "5"],
    "(3), solo los valores de c": ["-1", "5"],
}
iguales = {k_: claves_iguales(v_) for k_, v_ in RESP_INTENCION.items()}
intervalos = ["a \\ge 5", "0 < a \\le 5", "a \\ge 6", "0 < a \\le 4"]
sueltas = {v_: casillas_con(v_) for v_ in ("5", "-1")}
V.ok(claves_corpus["B2010-3"] == ["-2", "5", "a \\ge 4", "0 < a \\le 3"] and len(claves_corpus) > 100
     and not any(iguales.values()) and not any(casillas_con(v_) for v_ in intervalos)
     and casillas_con("a \\ge 4") == ["B2010-3"],
     "intención frente a las " + str(len(claves_corpus)) + " claves del corpus: ninguna clave completa coincide con la respuesta "
     "de un inciso, y ninguna casilla es a ≥ 5, 0 < a ≤ 5, a ≥ 6 ni 0 < a ≤ 4 (la comparación sí encuentra a ≥ 4 en B2010-3). "
     "Los valores sueltos 5 y −1 coinciden con casillas de una cifra de oficiales sin relación ("
     + "; ".join(f"{v_}: {len(p_)}" for v_, p_ in sueltas.items()) + ")")
with open(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv", encoding="utf-8-sig", newline="") as fh:
    enun_corpus = {r_["id"]: r_["enunciado"] for r_ in csv.DictReader(fh)}
solo_m1 = claves_iguales(["-1"])
V.ok(solo_m1 and all(r"\sqrt{x" not in enun_corpus[pid] and "necessary" not in enun_corpus[pid] for pid in solo_m1),
     "combinada: su respuesta es un veredicto (suficiente; necesaria y suficiente), no una casilla; la raíz extraña −1 solo "
     "coincide con la clave de una casilla de oficiales sin ecuaciones con radical ni condiciones necesarias (" + ", ".join(solo_m1) + ")")
resp_nuevas = [sp.Interval(5, sp.oo), sp.Interval.Lopen(0, 5), sp.Interval(6, sp.oo), sp.Interval.Lopen(0, 4)]
V.ok(all(rr not in (OPC[6], OPC[8]) for rr in resp_nuevas) and all(rr != sp.Interval(4, sp.oo) and rr != sp.Interval.Lopen(0, 3) for rr in resp_nuevas)
     and [sp.Interval(5, sp.oo), sp.Interval.Lopen(0, 5)] != [OPG[6], OPG[7]] and [sp.Interval(6, sp.oo), sp.Interval.Lopen(0, 4)] != [OPG[6], OPG[7]],
     "prácticas nuevas: sus respuestas (a ≥ 5, 0 < a ≤ 5, a ≥ 6, 0 < a ≤ 4) no son la clave del oficial (a ≥ 4, 0 < a ≤ 3) ni la de la gemela (a ≥ 3, 0 < a ≤ 2); "
     "el único valor que coincide con una opción del examen, 0 < a ≤ 5, es el distractor ⑨, no la clave")

V.fin()
