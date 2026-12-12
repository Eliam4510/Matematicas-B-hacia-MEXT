"""Verificación de R10 · MEXT 2022 · Sección 1 · Pregunta 4 (R2022-1-4), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con el número de pares obtenido por un recuento exhaustivo independiente, no copiado de la
     solución; cada fila impresa se reconstruye a partir de ese recuento;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (cotas, despejes, recuentos por
     filas, ningún punto sobre la recta, lectura con el cero);
  3. la Discusión (fórmula (a − 1)(b − 1)/2 con sus hipótesis y contraejemplos, teorema de Pick en
     triángulos y en un pentágono no convexo, con un contraejemplo por hipótesis: vértices no enteros y
     polígono con autointersección; métodos directo y general), la Trampa, «Lo que te llevas» con un
     contraejemplo por hipótesis y la cita a la Herramienta;
  4. la figura: los puntos dibujados son exactamente los pares que se cuentan;
  5. la práctica gemela: misma estructura (coeficientes primos entre sí, segundo miembro igual a su
     producto), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor impresos en
     respuestas.tex.

Uso:  python contenido/reconstrucciones/R2022-1-4/verificar.py      (código de salida 0 = verde)
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, a, b = V.simbolos("x y a b")
AQUI = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
R = sp.Rational


def pares(u, v, w, minimo=1, estricta=False, tope=None):
    """Pares enteros (x, y) con x, y ≥ minimo y u·x + v·y ≤ w (o < w); búsqueda exhaustiva en una caja."""
    tope = tope if tope is not None else abs(w) + 2
    return {(i, j) for i in range(minimo, tope + 1) for j in range(minimo, tope + 1)
            if (u * i + v * j < w if estricta else u * i + v * j <= w)}


def por_filas(conjunto):
    """{y: número de x} de un conjunto de pares."""
    filas = {}
    for (_, j) in conjunto:
        filas[j] = filas.get(j, 0) + 1
    return dict(sorted(filas.items()))


def fila_tex(u, v, w, j, cuenta):
    """Texto impreso de una fila: «$x \\le \\dfrac{n}{u} = e + \\dfrac{r}{u}$: $c$ par(es)», desde los datos."""
    n = w - v * j
    e, r = divmod(n, u)
    unidad = "par" if cuenta == 1 else "pares"
    return f"$y = {j}$: $x \\le \\dfrac{{{n}}}{{{u}}} = {e} + \\dfrac{{{r}}}{{{u}}}$" + (
        f", es decir, $x = 1, \\ldots, {e}$: ${cuenta}$ {unidad}" if j == 1 else f": ${cuenta}$ {unidad}")


def formula(aa, bb):
    return R((aa - 1) * (bb - 1), 2)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
U, VV, W = 7, 11, 77                       # 7x + 11y ≤ 77, x e y enteros positivos
P = pares(U, VV, W)
filas = por_filas(P)
total = len(P)

ymax = R(W - U, VV)
V.ok(ymax == R(70, 11) and ymax < 7 and math.floor(ymax) == max(filas) and sorted(filas) == list(range(1, 7))
     and pares(U, VV, W, tope=200) == P,
     "x ≥ 1 da 11y ≤ 70, y ≤ 70/11 < 7: los valores de y que aparecen son exactamente 1, …, 6",
     en=("solucion", "de donde $y \\le \\dfrac{70}{11} < 7$: $y = 1, 2, \\ldots, 6$"))
V.ok(all((U * i <= W - VV * j) == (i <= R(W - VV * j, U)) for i in range(-20, 21) for j in range(-5, 12)),
     "7x ≤ 77 − 11y ⇔ x ≤ (77 − 11y)/7 (se divide entre 7 > 0), comprobado en una rejilla de enteros",
     en=("solucion", "7x \\le 77 - 11y \\iff x \\le \\dfrac{77 - 11y}{7}"))
for j, c in filas.items():
    q = R(W - VV * j, U)
    V.ok(math.floor(q) == c and c == len([i for i in range(1, W) if U * i + VV * j <= W]),
         f"fila y = {j}: (77 − 11·{j})/7 = {q} y su parte entera, {c}, es el número de x enteros positivos de la fila",
         en=("solucion", fila_tex(U, VV, W, j, c)))
V.ok(total == sum(filas.values()) and total == len(pares(U, VV, W, tope=500)),
     f"total: la suma de las filas, {sum(filas.values())}, es el número de pares de un recuento exhaustivo ({total})",
     en=("solucion", "Total: $9 + 7 + 6 + 4 + 3 + 1 = 30$"))
V.ok(" + ".join(str(c) for c in filas.values()) == "9 + 7 + 6 + 4 + 3 + 1",
     "las filas impresas en el total salen del recuento, en el orden y = 1, …, 6")
sobre_recta = {(i, j) for (i, j) in pares(U, VV, W, tope=20) if U * i + VV * j == W}
V.ok(sp.expand(W - U * x - U * (VV - x)) == 0
     and all(((VV * j) % U == 0) == (j % U == 0) for j in range(0, 200)),
     "si 7x + 11y = 77, 11y = 7(11 − x); y 11y es múltiplo de 7 si y solo si y lo es (7 primo, 7 ∤ 11)",
     en=("solucion", "Si $7x + 11y = 77$, entonces $11y = 7(11 - x)$"))
V.ok(not sobre_recta and all(j % U for j in filas) and pares(U, VV, W, estricta=True) == P,
     "ningún par de enteros positivos está sobre la recta (y = 1, …, 6 no son múltiplos de 7): con < sale lo mismo",
     en=("solucion", "Entre $1$ y $6$ no hay múltiplos de $7$"))
P0 = pares(U, VV, W, minimo=0)
eje_x = {p for p in P0 if p[1] == 0}
eje_y = {p for p in P0 if p[0] == 0 and p[1] >= 1}
V.ok(len(eje_x) == 12 and {p[0] for p in eje_x} == set(range(0, 12)) and len(eje_y) == 7
     and {p[1] for p in eje_y} == set(range(1, 8)) and P0 == P | eje_x | eje_y,
     "con el cero: y = 0 da x = 0, …, 11 (12 pares) y x = 0, y ≥ 1 da y = 1, …, 7 (7 pares)",
     en=("solucion", "$y = 0$: $7x \\le 77$ da $x = 0, 1, \\ldots, 11$"))
V.ok(len(P0) == total + len(eje_x) + len(eje_y) == 49 and len(P0) != total,
     "con el cero serían 30 + 12 + 7 = 49 pares; con enteros positivos, 30: la lectura de la nota decide la casilla",
     en=("solucion", "Con el cero serían $30 + 12 + 7 = 49$"))
V.clave([total])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: (a − 1)(b − 1)/2 pares con bx + ay ≤ ab si mcd(a, b) = 1
gen_ok, rect_ok, caja_ok, recta_ok, lema_ok = True, True, True, True, True
for aa in range(1, 19):
    for bb in range(1, 19):
        Q = pares(bb, aa, aa * bb)
        if math.gcd(aa, bb) == 1:
            gen_ok &= len(Q) == formula(aa, bb) and pares(bb, aa, aa * bb, estricta=True) == Q
            recta_ok &= not any(bb * i + aa * j == aa * bb for i in range(1, aa) for j in range(1, bb))
            lema_ok &= all(((aa * j) % bb == 0) <= (j % bb == 0) for j in range(0, 3 * bb + 1))
        rect_ok &= all(i <= aa - 1 and j <= bb - 1 for (i, j) in Q)
        caja = {(i, j) for i in range(1, aa) for j in range(1, bb)}
        caja_ok &= len(caja) == (aa - 1) * (bb - 1) and {(aa - i, bb - j) for (i, j) in caja} == caja
V.ok(rect_ok, "todo par con x, y ≥ 1 y bx + ay ≤ ab está en el rectángulo 1 ≤ x ≤ a − 1, 1 ≤ y ≤ b − 1 (a, b ≤ 18)",
     en=("solucion", "todo par buscado está en el rectángulo"))
V.ok(caja_ok,
     "el rectángulo tiene (a − 1)(b − 1) puntos y (x, y) → (a − x, b − y) lo deja en sí mismo (a, b ≤ 18)",
     en=("solucion", "El rectángulo tiene $(a - 1)(b - 1)$ puntos"))
V.ok(sp.expand(b * (a - x) + a * (b - y) - 2 * a * b + (b * x + a * y)) == 0
     and all((bb * i + aa * j < aa * bb) == (bb * (aa - i) + aa * (bb - j) > aa * bb)
             for aa in range(1, 9) for bb in range(1, 9) for i in range(0, 10) for j in range(0, 10)),
     "b(a − x) + a(b − y) = 2ab − (bx + ay): la simetría cambia «menor que ab» por «mayor que ab»",
     en=("solucion", "b(a - x) + a(b - y) = 2ab - (bx + ay)"))
V.ok(lema_ok and recta_ok,
     "con mcd(a, b) = 1, si b divide a ay, b divide a y; y ningún punto del rectángulo está sobre la recta (a, b ≤ 18)",
     en=("solucion", "Si $bx + ay = ab$, $ay$ es múltiplo de $b$"))
V.ok(gen_ok, "con mcd(a, b) = 1 hay exactamente (a − 1)(b − 1)/2 pares con bx + ay ≤ ab, igual con < (a, b ≤ 18)",
     en=("solucion", "Los puntos del rectángulo se reparten a partes iguales"))
V.ok(formula(VV, U) == total and math.gcd(VV, U) == 1 and VV * U == W,
     "aquí a = 11, b = 7: 10 · 6/2 = 30, el recuento de la Solución")
CA, CB = 4, 2                              # contraejemplo de la coprimalidad: a = 4, b = 2
Q42 = pares(CB, CA, CA * CB)
Q42_recta = {(i, j) for (i, j) in Q42 if CB * i + CA * j == CA * CB}
V.ok(Q42 == {(1, 1), (2, 1)} and Q42_recta == {(2, 1)} and math.gcd(CA, CB) != 1
     and formula(CA, CB) == R(3, 2) and len(Q42) != formula(CA, CB),
     "hipótesis mcd(a, b) = 1: con a = 4, b = 2, 2x + 4y ≤ 8 tiene (1, 1) y (2, 1), el segundo sobre la recta; "
     "la fórmula daría 3/2")
V.ok(len(pares(U, VV, 70)) == 24 != formula(VV, U),
     "hipótesis «segundo miembro ab»: 7x + 11y ≤ 70 tiene 24 pares, no 30")

# 2.2 Teorema de Pick
def pick(vertices):
    """Área (fórmula del área de Gauss), puntos enteros interiores y del borde de un triángulo, por búsqueda."""
    (x1, y1), (x2, y2), (x3, y3) = vertices
    area = abs(R(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2), 2))
    def lado(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    xs = [v[0] for v in vertices]
    ys = [v[1] for v in vertices]
    dentro = borde = 0
    for i in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
        for j in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
            s = [lado(vertices[0], vertices[1], (i, j)), lado(vertices[1], vertices[2], (i, j)),
                 lado(vertices[2], vertices[0], (i, j))]
            if all(t > 0 for t in s) or all(t < 0 for t in s):
                dentro += 1
            elif all(t >= 0 for t in s) or all(t <= 0 for t in s):
                borde += 1
    return area, dentro, borde


VX, VY = (W // U, 0), (0, W // VV)          # vértices del triángulo sobre los ejes, desde los datos
S_, I_, B_ = pick([(0, 0), VX, VY])
V.ok(VX == (11, 0) and VY == (0, 7) and U * VX[0] == W and VV * VY[1] == W and S_ == R(77, 2),
     "área del triángulo de vértices (0, 0), (11, 0), (0, 7): 77/2",
     en=("solucion", "$S = \\dfrac{11 \\cdot 7}{2} = \\dfrac{77}{2}$"))
borde_x = {(i, 0) for i in range(0, W + 1) if U * i <= W}            # puntos enteros del lado sobre el eje x
borde_y = {(0, j) for j in range(0, W + 1) if VV * j <= W}           # puntos enteros del lado sobre el eje y
hipot = {(i, j) for i in range(0, W + 1) for j in range(0, W + 1) if U * i + VV * j == W}
V.ok(len(borde_x) == W // U + 1 == 12 and len(borde_y) == W // VV + 1 == 8 and borde_x & borde_y == {(0, 0)}
     and hipot == {VX, VY} and math.gcd(U, VV) == 1
     and B_ == len(borde_x | borde_y | hipot) == len(borde_x) + len(borde_y) - 1 == 19,
     "borde: 12 puntos en el eje x, 8 en el eje y, el origen una vez; la hipotenusa solo tiene sus extremos",
     en=("solucion", "$B = 12 + 8 - 1 = 19$"))
V.ok(I_ == total and S_ == I_ + R(B_, 2) - 1 and S_ - R(B_, 2) + 1 == total,
     "Pick: I = S − B/2 + 1 = 77/2 − 19/2 + 1 = 30, y los interiores son los 30 pares de la Solución",
     en=("solucion", "I = S - \\dfrac{B}{2} + 1"))
pick_ok = True
for vs in ([(0, 0), (5, 1), (2, 7)], [(-3, 2), (4, -1), (1, 6)], [(0, 0), (9, 0), (0, 4)], [(1, 1), (8, 3), (2, 9)]):
    s_, i_, b_ = pick(vs)
    pick_ok &= s_ == i_ + R(b_, 2) - 1
gen_pick = True
for aa in range(1, 15):
    for bb in range(1, 15):
        if math.gcd(aa, bb) == 1:
            s_, i_, b_ = pick([(0, 0), (aa, 0), (0, bb)])
            gen_pick &= b_ == aa + bb + 1 and i_ == formula(aa, bb)
V.ok(pick_ok and gen_pick and sp.expand(a * b / 2 - (a + b + 1) / 2 + 1 - (a - 1) * (b - 1) / 2) == 0,
     "Pick se cumple en triángulos de vértices enteros; con mcd(a, b) = 1, B = a + b + 1 e "
     "I = ab/2 − (a + b + 1)/2 + 1 = (a − 1)(b − 1)/2")


def area_gauss(vs):
    """Área de un polígono simple por la fórmula del área de Gauss."""
    n = len(vs)
    return abs(R(sum(vs[k][0] * vs[(k + 1) % n][1] - vs[(k + 1) % n][0] * vs[k][1] for k in range(n)), 2))


def sobre_segmento(p, q, t):
    """¿El punto t está en el segmento cerrado pq? (aritmética entera o racional exacta)"""
    cruz = (q[0] - p[0]) * (t[1] - p[1]) - (q[1] - p[1]) * (t[0] - p[0])
    return cruz == 0 and min(p[0], q[0]) <= t[0] <= max(p[0], q[0]) and min(p[1], q[1]) <= t[1] <= max(p[1], q[1])


def dentro_par_impar(t, vs):
    """Regla par-impar con un rayo horizontal hacia la derecha; solo se usa con t fuera del borde."""
    cuenta = 0
    for k in range(len(vs)):
        p, q = vs[k], vs[(k + 1) % len(vs)]
        if (p[1] > t[1]) != (q[1] > t[1]) and t[0] < p[0] + R((t[1] - p[1]) * (q[0] - p[0]), q[1] - p[1]):
            cuenta += 1
    return cuenta % 2 == 1


def interior_y_borde(vs):
    """(I, B): puntos de coordenadas enteras interiores y del borde de un polígono de vértices enteros, por búsqueda."""
    n = len(vs)
    caja_x = range(min(v[0] for v in vs), max(v[0] for v in vs) + 1)
    caja_y = range(min(v[1] for v in vs), max(v[1] for v in vs) + 1)
    borde_ = {(i, j) for i in caja_x for j in caja_y if any(sobre_segmento(vs[k], vs[(k + 1) % n], (i, j)) for k in range(n))}
    dentro_ = {(i, j) for i in caja_x for j in caja_y if (i, j) not in borde_ and dentro_par_impar((i, j), vs)}
    return len(dentro_), len(borde_)


def se_cruza(vs):
    """¿Dos lados no consecutivos del polígono se cortan o se tocan?"""
    n = len(vs)

    def orient(p, q, r):
        c = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return (c > 0) - (c < 0)
    for k in range(n):
        for m in range(k + 2, n):
            if k == 0 and m == n - 1:
                continue
            p1, p2, p3, p4 = vs[k], vs[(k + 1) % n], vs[m], vs[(m + 1) % n]
            if (orient(p1, p2, p3) != orient(p1, p2, p4) and orient(p3, p4, p1) != orient(p3, p4, p2)) or any(
                    sobre_segmento(*par, t) for par, t in (((p1, p2), p3), ((p1, p2), p4), ((p3, p4), p1), ((p3, p4), p2))):
                return True
    return False


# Pick en un polígono que no es un triángulo: pentágono no convexo (la muesca (3, 2) entra en el polígono)
PENT = [(0, 0), (6, 0), (6, 5), (3, 2), (0, 5)]
giros = [(PENT[(k + 1) % 5][0] - PENT[k][0]) * (PENT[(k + 2) % 5][1] - PENT[(k + 1) % 5][1])
         - (PENT[(k + 1) % 5][1] - PENT[k][1]) * (PENT[(k + 2) % 5][0] - PENT[(k + 1) % 5][0]) for k in range(5)]
S_p = area_gauss(PENT)
I_p, B_p = interior_y_borde(PENT)
V.ok(not se_cruza(PENT) and min(giros) < 0 < max(giros) and S_p == 21
     and interior_y_borde([(0, 0), VX, VY]) == (I_, B_) and (I_p, B_p) == (11, 22) and S_p == I_p + R(B_p, 2) - 1,
     "Pick en un polígono que no es triángulo: el pentágono (0, 0), (6, 0), (6, 5), (3, 2), (0, 5), simple y no convexo, "
     "tiene S = 21 (área de Gauss), I = 11, B = 22 por recuento directo, y S = I + B/2 − 1; "
     "el mismo recuento da I = 30 y B = 19 en el triángulo de la Solución")
s_, i_, b_ = pick([(0, 0), (R(1, 2), 0), (0, R(1, 2))])
V.ok(s_ == R(1, 8) and i_ == 0 and b_ == 1 and i_ + R(b_, 2) - 1 == R(-1, 2) != s_,
     "hipótesis «vértices enteros»: el triángulo (0, 0), (1/2, 0), (0, 1/2) tiene I = 0, B = 1 y "
     "I + B/2 − 1 = −1/2, distinto de su área 1/8")
# hipótesis «sin autointersecciones»: la pajarita (0, 0) → (2, 0) → (0, 2) → (2, 2) → (0, 0), de vértices enteros
PAJ = [(0, 0), (2, 0), (0, 2), (2, 2)]


def cruce(p1, p2, p3, p4):
    """Punto de corte de las rectas p1p2 y p3p4 (exacto)."""
    d = (p2[0] - p1[0]) * (p4[1] - p3[1]) - (p2[1] - p1[1]) * (p4[0] - p3[0])
    t = R((p3[0] - p1[0]) * (p4[1] - p3[1]) - (p3[1] - p1[1]) * (p4[0] - p3[0]), d)
    return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))


X_ = cruce(PAJ[1], PAJ[2], PAJ[3], PAJ[0])                          # lados (2, 0)-(0, 2) y (2, 2)-(0, 0)
S_paj = area_gauss([PAJ[0], PAJ[1], X_]) + area_gauss([PAJ[2], PAJ[3], X_])   # los dos triángulos que encierra
I_paj, B_paj = interior_y_borde(PAJ)
V.ok(se_cruza(PAJ) and X_ == (1, 1) and S_paj == 2 and area_gauss(PAJ) == 0 and (I_paj, B_paj) == (0, 7)
     and I_paj + R(B_paj, 2) - 1 == R(5, 2) != S_paj,
     "hipótesis «sin autointersecciones»: la pajarita (0, 0) → (2, 0) → (0, 2) → (2, 2) → (0, 0) se cruza en (1, 1), "
     "encierra dos triángulos de área 1 (total 2) y tiene I = 0, B = 7: I + B/2 − 1 = 5/2, distinto de 2")

# 2.3 Método directo y método general
rect = (VV - 1) * (U - 1)
V.ok(W == U * VV and math.gcd(U, VV) == 1 and rect == 60 and R(rect, 2) == total,
     "método directo: 77 = 7 · 11, mcd = 1, rectángulo de 10 · 6 = 60 puntos, mitad 30")
filas_x = {i for (i, _) in P}
V.ok(len(filas) == 6 and len(filas_x) == 9 and max(filas_x) == math.floor(R(W - VV, U)) == 9 and W - VV == 66,
     "método general: con y fijo hay 6 filas; con x fijo, 9 (7x ≤ 66 da x ≤ 9), con el mismo total")

# =============================================================================================
# 3. Trampa
# =============================================================================================
redondeo = {j: int(R(W - VV * j, U) + R(1, 2)) for j in filas}     # al entero más cercano (sin empates aquí)
extra = {(redondeo[j], j) for j in filas if redondeo[j] > filas[j]}
V.ok(list(redondeo.values()) == [9, 8, 6, 5, 3, 2] and sum(redondeo.values()) == 33 != total
     and [round(float(R(W - VV * j, U)), 1) for j in filas] == [9.4, 7.9, 6.3, 4.7, 3.1, 1.6],
     "Trampa: redondear al más cercano da 9 + 8 + 6 + 5 + 3 + 2 = 33, no 30")
V.ok(extra == {(8, 2), (5, 4), (2, 6)} and [U * i + VV * j for (i, j) in sorted(extra, key=lambda p: p[1])] == [78, 79, 80]
     and all(U * i + VV * j > W for (i, j) in extra),
     "Trampa: los pares que añade el redondeo, (8, 2), (5, 4) y (2, 6), dan 78, 79 y 80 > 77")
V.ok(all(U * filas[j] + VV * j <= W for j in filas) and formula(VV, U) == total,
     "Trampa: el último punto de cada fila cumple 7x + 11y ≤ 77, y (11 − 1)(7 − 1)/2 = 30")

# =============================================================================================
# 4. Lo que te llevas (una comprobación y un contraejemplo por hipótesis)
# =============================================================================================
r1, r1b = True, True
for u_ in range(1, 10):
    for v_ in range(1, 10):
        for w_ in range(1, 70):
            Q = pares(u_, v_, w_)
            ys = range(1, math.floor(R(w_ - u_, v_)) + 1) if w_ >= u_ + v_ else range(0)
            r1 &= len(Q) == sum(math.floor(R(w_ - v_ * j, u_)) for j in ys) and {j for (_, j) in Q} == set(ys)
            if v_ >= u_:
                r1b &= len({j for (_, j) in Q}) <= len({i for (i, _) in Q})
su, sv, sw = sp.symbols("u v w")
V.ok(r1 and r1b and sp.expand((sw - su) * su - (sw - sv) * sv - (su - sv) * (sw - su - sv)) == 0,
     "regla 1: el recuento por filas da el número de pares para u, v ≤ 9 y w < 70, y con v ≥ u fijar y nunca da más "
     "filas (las filas cumplen (w − u)u − (w − v)v = (u − v)(w − u − v))")
P_inv = pares(VV, U, W)                    # coeficientes intercambiados: 11x + 7y ≤ 77
V.ok(len({j for (_, j) in P_inv}) == 9 > len({i for (i, _) in P_inv}) == 6,
     "regla 1, hipótesis v ≥ u: con 11x + 7y ≤ 77 (v < u), fijar y da 9 filas y fijar x, 6")
V.ok(all(-U * i + VV * 1 <= W for i in range(1, 1001)),
     "regla 1, hipótesis «coeficientes positivos»: con −7x + 11y ≤ 77 todo (x, 1) con x ≥ 1 sirve: infinitos pares")
barrido_ok, sin_coprimos_ok = True, True
for aa in range(1, 25):
    for bb in range(1, 25):
        cerrada = pares(bb, aa, aa * bb)
        estricta = pares(bb, aa, aa * bb, estricta=True)
        if math.gcd(aa, bb) == 1:
            barrido_ok &= cerrada == estricta and len(cerrada) == formula(aa, bb) and not any(
                bb * i + aa * j == aa * bb for (i, j) in cerrada)
        else:
            g_ = math.gcd(aa, bb)
            punto = (aa // g_, bb - bb // g_)           # sobre la recta cuando mcd > 1
            sin_coprimos_ok &= bb * punto[0] + aa * punto[1] == aa * bb and punto in cerrada and punto not in estricta
V.ok(barrido_ok and sin_coprimos_ok and pares(CB, CA, CA * CB, estricta=True) == {(1, 1)},
     "regla 2: con mcd(a, b) = 1 (a, b ≤ 24) la cuenta es (a − 1)(b − 1)/2, ningún par está sobre la recta y con < sale "
     "lo mismo; con mcd > 1 siempre hay un par sobre la recta (el contraejemplo 2x + 4y ≤ 8 da 1 par con <)")
# regla 3: los puntos de los ejes se recuentan por filas y por columnas, sin pasar por pares()
con_cero_filas = sum(math.floor(R(W - VV * j, U)) + 1 for j in range(0, W // VV + 1))
con_cero_cols = sum(math.floor(R(W - U * i, VV)) + 1 for i in range(0, W // U + 1))
V.ok(con_cero_filas == con_cero_cols == 49 and con_cero_filas - total == (W // U + 1) + (W // VV) == 19,
     "regla 3: con el cero, el recuento por filas (y = 0, …, 7) y por columnas (x = 0, …, 11) da 49 en ambos casos; "
     "los 19 puntos de más son los de los ejes: 12 con y = 0 y 7 con x = 0, y ≥ 1")

# =============================================================================================
# 5. Figura (figuras/solucion.tex) y cita a la Herramienta
# =============================================================================================
fig = (AQUI / "figuras" / "solucion.tex").read_text(encoding="utf-8")
dib = {(int(i), int(j)) for i, j in re.findall(r"\(axis cs:(\d+),(\d+)\) circle\[radius=\.65mm\]", fig)}
recta = R(W, VV) - R(U, VV) * x
V.ok(dib == P and len(re.findall(r"circle\[radius=\.65mm\]", fig)) == total,
     "figura: los puntos azules son exactamente los 30 pares que se cuentan, sin repetidos")
V.ok(recta.subs(x, 0) == VY[1] and recta.subs(x, VX[0]) == 0 and sp.expand(U * x + VV * recta - W) == 0
     and "{7 - 7*x/11}" in fig and "xtick={11}, ytick={7}" in fig,
     "figura: la recta dibujada y = 7 − 7x/11 es 7x + 11y = 77 y pasa por los vértices (11, 0) y (0, 7)")
V.ok(all(-0.5 <= i <= 11.7 and -0.5 <= j <= 7.7 for (i, j) in dib | {(0, 0), VX, VY})
     and float(recta.subs(x, -0.3)) <= 7.7 and float(recta.subs(x, 11.4)) >= -0.5,
     "figura: todos los puntos marcados y la recta caben en la ventana [−0.5, 11.7] × [−0.5, 7.7]")
herr = (RAIZ / "contenido" / "herramientas" / "ALG.ENT" / "herramienta.tex").read_text(encoding="utf-8")
V.ok("$ux + vy = w$" in herr and "se acota ($y \\le w/v$) para probar por casos" in herr
     and "con incógnitas naturales" in herr,
     "cita a ALG.ENT: propone, para ux + vy = w con incógnitas naturales, acotar y probar por casos")

# =============================================================================================
# 6. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
gem = (AQUI / "practica.tex").read_text(encoding="utf-8")
m_ = re.search(r"\$(\d+)x \+ (\d+)y \\le (\d+)\$", gem)
GU, GV, GW = (int(t) for t in m_.groups())
G = pares(GU, GV, GW)
gfilas = por_filas(G)
gtotal = len(G)
V.ok(math.gcd(GU, GV) == 1 and GW == GU * GV and (GU, GV, GW) != (U, VV, W) and "positive integers" in gem,
     "gemela: igual esqueleto (coeficientes primos entre sí, segundo miembro igual a su producto), otros números "
     "y la lectura de la notación explícita")
gy = R(GW - GU, GV)
V.ok(GW - GU == 40 and gy == R(40, 9) and gy < 5 and math.floor(gy) == max(gfilas) and sorted(gfilas) == [1, 2, 3, 4],
     "gemela: x ≥ 1 da 9y ≤ 40, y ≤ 40/9 < 5: y = 1, 2, 3, 4",
     en=("respuestas", "de donde $y \\le \\dfrac{40}{9} < 5$"))
V.ok(all((GU * i <= GW - GV * j) == (i <= R(GW - GV * j, GU)) for i in range(-20, 21) for j in range(-5, 12)),
     "gemela: 5x ≤ 45 − 9y ⇔ x ≤ (45 − 9y)/5",
     en=("respuestas", "5x \\le 45 - 9y \\iff x \\le \\dfrac{45 - 9y}{5}"))
for j, c in gfilas.items():
    q = R(GW - GV * j, GU)
    n_ = GW - GV * j
    e, r = divmod(n_, GU)
    frag = f"$y = {j}$: $x \\le \\dfrac{{{n_}}}{{{GU}}} = {e} + \\dfrac{{{r}}}{{{GU}}}$: ${c}$ {'par' if c == 1 else 'pares'}"
    V.ok(math.floor(q) == c, f"gemela, fila y = {j}: (45 − 9·{j})/5 = {q}, parte entera {c}",
         en=("respuestas", frag))
V.ok(gtotal == sum(gfilas.values()) == len(pares(GU, GV, GW, tope=300))
     and " + ".join(str(c) for c in gfilas.values()) == "7 + 5 + 3 + 1",
     "gemela: total 7 + 5 + 3 + 1 = 16 pares, igual al recuento exhaustivo",
     en=("respuestas", "Total: $7 + 5 + 3 + 1 = 16$"))
V.ok(formula(GV, GU) == gtotal and not any(GU * i + GV * j == GW for (i, j) in G)
     and pares(GU, GV, GW, estricta=True) == G,
     "gemela, control: (9 − 1)(5 − 1)/2 = 16 y ningún punto sobre la recta (mcd(5, 9) = 1): respuesta única",
     en=("respuestas", "Control: $\\dfrac{(9 - 1)(5 - 1)}{2}"))
gred = {j: int(R(GW - GV * j, GU) + R(1, 2)) for j in gfilas}
V.ok(sum(gred.values()) == 18 and [round(float(R(GW - GV * j, GU)), 1) for j in (2, 3, 4)] == [5.4, 3.6, 1.8]
     and [gred[j] for j in (2, 3, 4)] == [5, 4, 2] and GU * 4 + GV * 3 == 47 > GW and (4, 3) not in G,
     "gemela, «Si se obtuvo 18»: el redondeo al más cercano da 7 + 5 + 4 + 2 = 18; el par (4, 3) da 47 > 45")
V.ok(gtotal != total, "gemela: respuesta limpia (16), distinta de la del problema (30)")
V.clave_ajena([gtotal])

V.fin()
