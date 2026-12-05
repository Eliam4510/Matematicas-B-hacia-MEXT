"""Recalcula las claves del simulacro 5 y comprueba las condiciones que las determinan."""

import re
import sys
from collections import Counter
from itertools import permutations, product
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif_simulacro import Simulacro, claves_ajenas, iguales  # noqa: E402

V = Simulacro(__file__)
R = sp.Rational
x = sp.Symbol("x", real=True)
AJENAS = claves_ajenas()


def final_distinta(pregunta, fuente, valor):
    """La casilla final de la pregunta no repite la última casilla de su fuente de ADN."""
    id_corpus = re.sub(r"^(R\d{4}-\d)-(\d)$", r"\1-(\2)", fuente)
    finales = [otros[-1] for origen, otros in AJENAS if origen == id_corpus and otros and otros[-1] is not None]
    V.ok(bool(finales), f"{pregunta}: la clave de la fuente de ADN está en el corpus")
    V.ok(not any(iguales(valor, f) for f in finales),
         f"{pregunta}: la casilla final repite la última casilla de su fuente de ADN")


def filtros():
    razon, umbral = R(4, 5), R(1, 100)
    exacto = next(n for n in range(1, 200) if razon**n < umbral)
    V.ok(razon**(exacto - 1) >= umbral, "Con un filtro menos todavía queda al menos el 1 % de las impurezas")
    V.ok(abs(sp.N(sp.log(2, 10)) - R(3010, 10000)) < R(5, 100000),
         "El dato log10(2) ≈ 0.3010 es el valor correcto redondeado a cuatro cifras")
    log_razon = 3 * R(3010, 10000) - 1
    V.ok(log_razon == R(-970, 10000) and log_razon < 0,
         "log10(4/5) = 3 log10(2) - 1 con el dato dado, y es negativo")
    aproximado = sp.floor(-2 / log_razon) + 1
    error = 3 * R(5, 100000)
    V.ok(all(abs(n * log_razon + 2) > n * error for n in (aproximado - 1, aproximado)),
         "El error de redondeo de los datos no cambia el entero en ninguno de los dos valores vecinos")
    V.ok(aproximado == exacto, "Con los datos redondeados sale el mismo entero que con logaritmos exactos")
    V.ok(abs(sp.N(razon**(exacto - 1)) - R(115, 10000)) < R(5, 10000) and (exacto - 1) == 20,
         "Con 20 filtros quedan cerca del 1.15 % de las impurezas: redondear hacia abajo la cota 20.6 da un intento que falla")
    cota = -2 / log_razon
    V.ok(20 < cota < 21 and sp.floor(cota) == 20,
         "La cota correcta n > 2/0.0970 está entre 20 y 21, de modo que su parte entera es 20 y el primer entero mayor es 21")
    V.ok(all((razon**n < umbral) == (n > cota) for n in range(1, 120)),
         "Con los datos dados, la desigualdad correcta es n > 20.6...: coincide con la condición original para todo n")
    V.ok(not any(razon**n < umbral for n in range(1, 21)),
         "Ningún n < 20.6 deja menos del 1 %: la desigualdad sin invertir describe justo los enteros que no sirven")
    V.ok(all(razon**(n + 1) < umbral for n in range(exacto, 200)),
         "Desde el menor n que sirve, todo n mayor también sirve: las soluciones son una cola y no una cota superior")
    final_distinta("1 (1)", "R2021-1-5", exacto)
    V.clave("1 (1)", [exacto])


def reflexion():
    t = sp.Symbol("t", real=True)
    P, Rr, y0 = sp.Point(-1, 4), sp.Point(5, 2), 1
    V.ok((P.y - y0) * (Rr.y - y0) > 0, "P y R están del mismo lado de la recta: hace falta reflejar")
    Pp = sp.Point(P.x, 2 * y0 - P.y)
    V.ok((Pp.y - y0) * (Rr.y - y0) < 0, "El simétrico y R quedan a lados opuestos, así que el segmento corta la recta")
    minimo = sp.simplify(Pp.distance(Rr))
    f = sp.sqrt((t - P.x)**2 + (y0 - P.y)**2) + sp.sqrt((t - Rr.x)**2 + (y0 - Rr.y)**2)
    # Q recorre la recta: f es estrictamente convexa (suma de dos raíces de cuadráticas con término constante positivo)
    d2 = sp.diff(f, t, 2)
    esperada = (y0 - P.y)**2 / ((t - P.x)**2 + (y0 - P.y)**2)**R(3, 2) \
        + (y0 - Rr.y)**2 / ((t - Rr.x)**2 + (y0 - Rr.y)**2)**R(3, 2)
    V.ok(sp.simplify(d2 - esperada) == 0 and (y0 - P.y) != 0 and (y0 - Rr.y) != 0,
         "f(t) = PQ + QR es estrictamente convexa en toda la recta: su único punto crítico es el mínimo global")
    s = sp.Symbol("s", real=True)
    cruce = sp.solve(Pp.y + s * (Rr.y - Pp.y) - y0, s)[0]
    V.ok(0 <= cruce <= 1, "El punto donde P'R corta la recta está dentro del segmento")
    q = Pp.x + cruce * (Rr.x - Pp.x)
    V.ok(sp.simplify(sp.diff(f, t).subs(t, q)) == 0, "La derivada de PQ + QR se anula en el punto de corte")
    V.ok(sp.simplify(f.subs(t, q) - minimo) == 0, "El valor de PQ + QR en ese punto es la distancia P'R")
    V.ok(sp.sqrt(sp.Integer(40)) < minimo and min(P.y, Rr.y) > y0,
         "La distancia directa PR es menor pero no se alcanza: el segmento PR no toca la recta")
    V.ok(sp.simplify(sp.Point(P.x, -P.y).distance(Rr) - 6 * sp.sqrt(2)) == 0,
         "Reflejar en el eje x en lugar de en la recta daría 6 sqrt(2), otro valor")
    final_distinta("1 (2)", "R2022-1-1", minimo)
    V.clave("1 (2)", [minimo])


def colinealidad():
    y = sp.Symbol("y", real=True)
    A = sp.Matrix([-3, -3])
    AB = sp.Matrix([x, -2]) - A
    AC = sp.Matrix([5, x + 2]) - A
    determinante = sp.expand(AB[0] * AC[1] - AB[1] * AC[0])
    raices = sorted(sp.solve(determinante, x))
    V.ok(raices == [-7, -1], "El determinante de AB y AC tiene exactamente dos raíces reales")
    dentro = []
    for r in raices:
        ab, ac = AB.subs(x, r), AC.subs(x, r)
        t = ab[0] / ac[0]
        V.ok(ab == t * ac, f"Con x = {r}, AB es múltiplo de AC (A, B y C alineados)")
        if 0 <= t <= 1:
            dentro.append((r, t))
    V.ok(len(dentro) == 1, "Solo una de las dos raíces deja a B en el segmento AC")
    valor, razon = dentro[0]
    V.ok(razon == R(1, 4), "Para la raíz admitida, AB = (1/4) AC como dice la solución")
    descartada = [r for r in raices if r != valor][0]
    ac = AC.subs(x, valor)
    V.ok(ac[1] != 0, "AC no es horizontal: la ortogonalidad determina un único valor de la segunda casilla")
    d = sp.solve(3 * ac[0] + y * ac[1], y)
    V.ok(len(d) == 1, "Hay un único vector (3, y) ortogonal a AC")
    ac_desc = AC.subs(x, descartada)
    d_desc = sp.solve(3 * ac_desc[0] + y * ac_desc[1], y)[0]
    V.ok(d_desc == 12 and d_desc != d[0],
         "La raíz descartada daría la segunda casilla 12, distinta de la correcta")
    final_distinta("1 (3)", "B2023-1-6", d[0])
    V.clave("1 (3)", [valor, d[0]])


def doble():
    a = sp.acos(R(2, 3))
    V.ok(0 < sp.N(a) < sp.N(sp.pi / 2), "El ángulo a existe en el intervalo del enunciado")
    seno = sp.sqrt(1 - R(4, 9))
    V.ok(sp.simplify(sp.sin(a) - seno) == 0 and seno > 0, "sin a es la raíz positiva de 5/9")
    b = 2 * a - sp.pi / 2
    V.ok(0 < sp.N(b) < sp.N(sp.pi / 2), "El ángulo b queda en el primer cuadrante")
    valor = sp.simplify(sp.expand_trig(sp.cos(b)))
    V.ok(sp.simplify(valor - 2 * seno * R(2, 3)) == 0, "cos b coincide con sin 2a = 2 sin a cos a")
    V.ok(sp.simplify(sp.cos(2 * a) + R(1, 9)) == 0 and sp.simplify(sp.sin(b) - R(1, 9)) == 0,
         "cos 2a = -1/9 y sin b = -cos 2a = 1/9: es el valor de la otra magnitud")
    V.ok(sp.simplify(valor + 2 * (-seno) * R(2, 3)) == 0 and valor > 0,
         "La raíz negativa de sin a daría el valor opuesto, incompatible con b agudo")
    final_distinta("1 (4)", "R2022-1-2", valor)
    V.clave("1 (4)", [valor])


def puntos():
    N = 100
    ys = [yy for yy in range(1, N) if 3 + 13 * yy < N]
    V.ok(ys == list(range(1, 8)), "Con x >= 1 solo y = 1, ..., 7 dejan puntos")
    filas = [(N - 13 * yy - 1) // 3 for yy in ys]
    V.ok(filas == [28, 24, 20, 15, 11, 7, 2], "La tabla de x máximos de la solución es la correcta")
    V.ok([yy for yy in ys if (N - 13 * yy) % 3 == 0] == [1, 4, 7],
         "Las filas donde el cociente (100 - 13y)/3 es entero son y = 1, 4, 7")
    total = sum(filas)
    fuerza = sum(1 for xx in range(1, N) for yy in range(1, N) if 3 * xx + 13 * yy < N)
    V.ok(total == fuerza, "La suma por filas coincide con el recuento directo de pares")
    frontera = [(xx, yy) for xx in range(1, N) for yy in range(1, N) if 3 * xx + 13 * yy == N]
    V.ok(frontera == [(3, 7), (16, 4), (29, 1)] and fuerza + len(frontera) == 110,
         "Con <= entrarían 3 puntos más de la recta y el total sería 110")
    # Interior estricto del triángulo de vértices (0, 0), (100/3, 0), (0, 100/13), por coordenadas baricéntricas.
    vertices = [(R(0), R(0)), (R(N, 3), R(0)), (R(0), R(N, 13))]

    def interior(px, py):
        (x1, y1), (x2, y2), (x3, y3) = vertices
        signos = [(x2 - x1) * (py - y1) - (y2 - y1) * (px - x1),
                  (x3 - x2) * (py - y2) - (y3 - y2) * (px - x2),
                  (x1 - x3) * (py - y3) - (y1 - y3) * (px - x3)]
        return all(s > 0 for s in signos) or all(s < 0 for s in signos)

    caja = sum(1 for xx in range(-1, 40) for yy in range(-1, 10) if interior(xx, yy))
    V.ok(caja == fuerza,
         "Los puntos enteros estrictamente interiores del triángulo son los pares positivos con 3x + 13y < 100")
    V.ok(not any(interior(xx, yy) for xx, yy in frontera) and not interior(1, 0) and not interior(0, 1),
         "Los puntos de los lados (recta y ejes) no son interiores")
    pequeno = [(xx, yy) for xx in range(1, 30) for yy in range(1, 30) if 3 * xx + 13 * yy < 30]
    V.ok(sorted(pequeno, key=lambda par: (par[1], par[0])) == [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (1, 2)],
         "La enumeración pequeña 3x + 13y < 30 da los 6 pares de la solución")
    final_distinta("1 (5)", "R2022-1-4", total)
    V.clave("1 (5)", [total])


def raiz_doble():
    m = sp.Symbol("m", real=True)
    curva, recta = x**3 + 3 * x**2 - 4 * x, m * (1 - x)
    P = x**3 + 3 * x**2 + (m - 4) * x - m
    V.ok(sp.expand(curva - recta - P) == 0,
         "Igualar la curva y la recta da la cúbica x^3 + 3x^2 + (m - 4)x - m = 0")
    V.ok(curva.subs(x, 1) == 0 and recta.subs(x, 1) == 0,
         "La recta y la curva pasan las dos por (1, 0) para todo m")
    # Método del punto de contacto: la tangente en x = s pasa por (1, 0).
    s = sp.Symbol("s", real=True)
    pendiente = sp.diff(curva, x).subs(x, s)
    condicion = sp.expand(curva.subs(x, s) + pendiente * (1 - s))
    V.ok(sp.expand(condicion + 2 * (s - 1)**2 * (s + 2)) == 0,
         "La tangente en x = s pasa por (1, 0) si y solo si (s - 1)^2 (s + 2) = 0")
    por_contacto = sorted(-pendiente.subs(s, raiz) for raiz in sp.solve(condicion, s))
    contactos = {valor: [r for r, e in sp.roots(sp.Poly((curva - recta).subs(m, valor), x)).items() if e >= 2]
                 for valor in por_contacto}
    V.ok(por_contacto == [-5, 4] and contactos == {-5: [1], 4: [-2]}
         and curva.subs(x, -2) == 12 == recta.subs({m: 4, x: -2}),
         "Por el punto de contacto salen m = -5 (tangencia en (1, 0)) y m = 4 (tangencia en (-2, 12))")
    V.ok(sp.expand(P - (x - 1) * (x**2 + 4 * x + m)) == 0, "La cúbica se factoriza como (x - 1)(x^2 + 4x + m)")
    caso_a = sp.solve((x**2 + 4 * x + m).subs(x, 1), m)
    caso_b = sp.solve(sp.discriminant(x**2 + 4 * x + m, x), m)
    V.ok(caso_a == [-5] and caso_b == [4], "Los dos casos dan m = -5 (x = 1 anula el cuadrático) y m = 4 (discriminante nulo)")
    candidatos = sorted(sp.solve(sp.discriminant(P, x), m))
    V.ok(candidatos == [-5, 4], "El discriminante de la cúbica se anula exactamente en los dos valores de los casos")
    for valor, doble_esperada in ((-5, 1), (4, -2)):
        factores = sp.factor_list(P.subs(m, valor))[1]
        multiplicidades = sorted(e for _, e in factores)
        dobles = [-(f.subs(x, 0)) for f, e in factores if e == 2]
        V.ok(multiplicidades == [1, 2] and dobles == [doble_esperada],
             f"Con m = {valor} hay una raíz doble en x = {doble_esperada} y una simple, sin raíz triple")
    final_distinta("1 (6)", "R2021-1-1", candidatos[-1])
    V.clave("1 (6)", candidatos)


def estudio_cubica():
    f = -R(1, 3) * x**3 + 4 * x**2 + 33 * x - 270
    fp = sp.diff(f, x)
    dado = 6
    V.ok(f.subs(x, dado) == 0, "La raíz que da el enunciado, x = 6, es de verdad una raíz de f")
    cociente, resto = sp.div(sp.Poly(-3 * f, x), sp.Poly(x - dado, x))
    V.ok(resto == 0 and cociente.as_expr() == x**2 - 6 * x - 135,
         "La división de -3 f entre x - 6 es exacta y da x^2 - 6x - 135, como la solución")
    V.ok(sp.discriminant(cociente.as_expr(), x) == 576 == 24**2,
         "El discriminante del cociente es 576 = 24^2: las otras dos raíces son racionales")
    multiplicidades = sp.roots(f, x)
    raices = sorted(multiplicidades)
    V.ok(multiplicidades == {-9: 1, 6: 1, 15: 1} and sp.discriminant(f, x) != 0,
         "f tiene exactamente tres raíces reales, todas simples: -9, 6 y 15")
    V.ok(raices[0] < dado < raices[2],
         "La raíz dada es la intermedia: los tramos (casilla 1, 6) y (6, casilla 2) del enunciado son los dos tramos interiores")
    c1_raiz, c2_raiz = [r for r in raices if r != dado]
    V.ok(c1_raiz < c2_raiz and sp.expand(f + R(1, 3) * (x - dado) * (x - c1_raiz) * (x - c2_raiz)) == 0,
         "f = -(1/3)(x - 6)(x - casilla 1)(x - casilla 2) con casilla 1 < casilla 2")
    a3, a2, _, a0 = sp.Poly(f, x).all_coeffs()
    V.ok(-a2 / a3 == 12 == c1_raiz + dado + c2_raiz and -a0 / a3 == -810 == c1_raiz * dado * c2_raiz,
         "Vieta: la suma de las raíces es 12 y su producto -810, como usa la solución")
    V.ok(a3 == -R(1, 3), "El coeficiente principal de f es -1/3 (negativo)")
    fuente = R(1, 3) * x**3 - 2 * x**2 + 3 * x - R(4, 3)
    gemela = R(1, 3) * x**3 - 3 * x**2 + 8 * x - R(20, 3)
    V.ok(sp.discriminant(fuente, x) == 0 and sp.discriminant(gemela, x) == 0 and sp.discriminant(f, x) != 0,
         "B2023-2 y su gemela tienen raíz doble y f tiene tres raíces simples: ningún cambio afín de x las relaciona")
    positivo = sp.solve_univariate_inequality(f > 0, x, relational=False)
    negativo = sp.solve_univariate_inequality(f < 0, x, relational=False)
    V.ok(positivo == sp.Union(sp.Interval.open(-sp.oo, c1_raiz), sp.Interval.open(dado, c2_raiz)),
         "f es positiva exactamente en x < -9 y en 6 < x < 15")
    V.ok(negativo == sp.Union(sp.Interval.open(c1_raiz, dado), sp.Interval.open(c2_raiz, sp.oo)),
         "f es negativa exactamente en -9 < x < 6 y en x > 15")
    izquierda, derecha = sp.Interval.open(c1_raiz, dado), sp.Interval.open(dado, c2_raiz)
    palabras_signo = []
    for tramo in (izquierda, derecha):
        es_pos, es_neg = tramo.is_subset(positivo), tramo.is_subset(negativo)
        V.ok(es_pos != es_neg, "En cada tramo interior f tiene un signo constante y no nulo")
        palabras_signo.append("positive" if es_pos else "negative")
    V.ok(f.subs(x, 0) == -270 and f.subs(x, 10) == R(380, 3),
         "Valores de comprobación de la solución: f(0) = -270 < 0 y f(10) = 380/3 > 0")
    c2, c1, c0 = sp.Poly(fp, x).all_coeffs()
    V.ok(c2 == -1 and c1 > 0 and c0 > 0,
         "f' tiene coeficiente principal -1: la casilla 5 acompaña a x con signo positivo y la 6 se suma")
    raices_fp = sorted(sp.roots(fp, x))
    V.ok(raices_fp == [-3, 11] and sp.expand(fp + (x + 3) * (x - 11)) == 0,
         "f' = -(x - casilla 7)(x - casilla 8) con casilla 7 = -3 < casilla 8 = 11")
    a, b = raices_fp
    V.ok(raices[0] < a < dado < b < raices[2] and f.subs(x, a) == -324 and f.subs(x, b) == R(400, 3),
         "Los puntos críticos separan las raíces (-9 < -3 < 6 < 11 < 15) y f vale -324 en -3 y 400/3 en 11, como dice la trampa")
    V.ok(all(f.subs(x, r) != 0 for r in raices_fp),
         "Ninguna raíz de f' anula f: derivar primero no localiza ninguna raíz de f")
    crece = sp.solve_univariate_inequality(fp > 0, x, relational=False)
    decrece = sp.solve_univariate_inequality(fp < 0, x, relational=False)
    tramos = (sp.Interval.open(-sp.oo, a), sp.Interval.open(a, b), sp.Interval.open(b, sp.oo))
    palabras = []
    for tramo in tramos:
        sube, baja = tramo.is_subset(crece), tramo.is_subset(decrece)
        V.ok(sube != baja, "En cada uno de los tres tramos f' tiene un signo constante y no nulo")
        palabras.append("increasing" if sube else "decreasing")
    V.ok(palabras == ["decreasing", "increasing", "decreasing"],
         "El patrón de monotonía es el inverso del de una cúbica con coeficiente principal positivo")
    V.ok(f.subs(x, -5) < 0 and f.subs(x, 0) < 0 and fp.subs(x, -5) < 0 and fp.subs(x, 0) > 0,
         "En (-9, 6) f es negativa, pero decrece cerca de -5 y crece cerca de 0: signo y monotonía son propiedades distintas")
    final_distinta("2", "B2023-2", sp.Symbol(palabras[-1]))
    V.clave("2", [c1_raiz, c2_raiz, sp.Symbol(palabras_signo[0]), sp.Symbol(palabras_signo[1]), c1, c0, a, b,
                  sp.Symbol(palabras[0]), sp.Symbol(palabras[1]), sp.Symbol(palabras[2])])


def cartas():
    caras = range(1, 7)
    ternas = list(permutations(caras, 3))
    con_reposicion = list(product(caras, repeat=3))
    X = lambda a, b, c: 100 * a + 10 * b + c  # noqa: E731
    Y = lambda a, b, c: 100 * b + 10 * a + c  # noqa: E731
    n = len(ternas)
    V.ok(n == 6 * 5 * 4 == 120, "El espacio muestral tiene 6·5·4 = 120 ternas ordenadas de números distintos")
    V.ok(R(1, 6) * R(1, 5) * R(1, 4) == R(1, n),
         "La probabilidad secuencial de una terna concreta es 1/6 · 1/5 · 1/4 = 1/120: las 120 ternas son equiprobables")
    pares = Counter((t[0], t[1]) for t in ternas)
    V.ok(len(pares) == 30 and set(pares.values()) == {4},
         "Cada par ordenado (a, b) de números distintos aparece en 4 ternas: los 30 pares son equiprobables")
    # (1)
    progresiones = [t for t in ternas if t[1] - t[0] == t[2] - t[1]]
    V.ok(Counter(t[1] - t[0] for t in progresiones) == {1: 4, 2: 2, -1: 4, -2: 2} and len(progresiones) == 12,
         "Con tres números distintos la razón común es ±1 (4 ternas cada una) o ±2 (2 cada una): 12 ternas de 120")
    p1 = R(len(progresiones), n)
    V.ok(p1 == R(1, 10), "La probabilidad de que b - a = c - b es 12/120 = 1/10")
    V.ok(R(sum(1 for t in con_reposicion if t[1] - t[0] == t[2] - t[1]), len(con_reposicion)) == R(1, 12) != p1,
         "Con 216 ternas (extracciones independientes) saldría 18/216 = 1/12, una de las trampas de la solución")
    V.ok(R(sum(1 for t in progresiones if t[1] > t[0]), n) == R(1, 20) != p1,
         "Contar solo las progresiones crecientes daría 6/120 = 1/20, otra trampa de la solución")
    # (2)
    V.ok(all((X(*t) % 4 == 0) == ((2 * t[1] + t[2]) % 4 == 0) for t in ternas),
         "X es múltiplo de 4 exactamente cuando 2b + c lo es, sin intervención de a")
    mult4 = [t for t in ternas if X(*t) % 4 == 0]
    pares_bc = sorted({(t[1], t[2]) for t in mult4})
    V.ok(pares_bc == [(1, 2), (1, 6), (2, 4), (3, 2), (3, 6), (5, 2), (5, 6), (6, 4)]
         and len(mult4) == 4 * len(pares_bc) == 32,
         "Los pares (b, c) válidos son los ocho de la solución y a es cualquiera de las 4 cartas restantes")
    mayor = max(X(*t) for t in mult4)
    V.ok([t for t in mult4 if X(*t) == mayor] == [(6, 5, 2)],
         "El mayor X múltiplo de 4 se alcanza en una sola terna")
    V.ok(656 % 4 == 0 and 656 > mayor and 656 not in {X(*t) for t in ternas} and 654 % 4 == 2,
         "656 es múltiplo de 4 y mayor, pero repite el 6 y no es un valor de X; 654 deja resto 2")
    V.ok(max(X(*t) for t in mult4 if t[0] <= 5) < 600,
         "Con a <= 5 el valor de X queda por debajo de 600, como usa la solución")
    p2 = R(len(mult4), n)
    # (3)
    V.ok(all(X(*t) - Y(*t) == 90 * (t[0] - t[1]) for t in ternas), "X - Y = 90 (a - b) para todas las ternas: c no interviene")
    V.ok(all(t[0] != t[1] for t in ternas), "a y b son siempre distintos: X = Y es imposible")
    mayores = sum(1 for t in ternas if X(*t) > Y(*t))
    menores = sum(1 for t in ternas if X(*t) < Y(*t))
    V.ok(mayores == menores == n // 2, "X > Y y X < Y son complementarios y equiprobables en las 120 ternas")
    p3a = R(mayores, n)
    V.ok(R(sum(1 for t in con_reposicion if X(*t) > Y(*t)), len(con_reposicion)) == R(5, 12) != p3a,
         "Con 216 ternas (con reposición) P(X > Y) sería 15/36 = 5/12, la trampa de la solución")
    V.ok(90 * 2 < 200 < 90 * 3, "El umbral 200 queda entre 180 y 270")
    favorables = sorted({(t[0], t[1]) for t in ternas if X(*t) - Y(*t) > 200})
    V.ok(favorables == [(4, 1), (5, 1), (5, 2), (6, 1), (6, 2), (6, 3)],
         "Los pares (a, b) con X - Y > 200 son los seis de la solución")
    p3b = R(sum(1 for t in ternas if X(*t) - Y(*t) > 200), n)
    V.ok(R(sum(1 for t in ternas if X(*t) - Y(*t) >= 180), n) == R(1, 3),
         "Incluir la diferencia a - b = 2 (X - Y = 180) daría 10/30 = 1/3, la trampa de la solución")
    # (4)
    suma = lambda t: X(*t) + Y(*t)  # noqa: E731
    V.ok(all(suma(t) == 110 * (t[0] + t[1]) + 2 * t[2] for t in ternas), "X + Y = 110 (a + b) + 2c para todas las ternas")
    maximo = max(suma(t) for t in ternas)
    V.ok(sorted(t for t in ternas if suma(t) == maximo) == [(5, 6, 4), (6, 5, 4)],
         "El máximo de X + Y solo se alcanza en (5, 6, 4) y (6, 5, 4)")
    V.ok(max(suma(t) for t in ternas if t[0] + t[1] <= 10) <= 110 * 10 + 2 * 6 < maximo,
         "Con a + b <= 10 la suma no pasa de 1112, así que hay que tomar a + b = 11 primero")
    V.ok(max(suma(t) for t in con_reposicion) == 1332 == 666 + 666 != maximo,
         "Con reposición el máximo sería 666 + 666 = 1332, que exige tres cartas 6")
    final_distinta("3", "B2023-3", maximo)
    V.clave("3", [p1, mayor, p2, p3a, p3b, maximo])


filtros()
reflexion()
colinealidad()
doble()
puntos()
raiz_doble()
estudio_cubica()
cartas()

tiempos = [pregunta["t_estimado_min"] for pregunta in V.preguntas]
V.ok(all(isinstance(tiempo, int) and tiempo > 0 for tiempo in tiempos),
     "Cada pregunta tiene un tiempo estimado positivo")
V.ok(sum(tiempos) <= 52, "El estimado total deja al menos ocho minutos de margen")
V.ok(all(q["puntos"] == 4 * len(q["casillas"]) for q in V.preguntas),
     "Cada casilla vale 4 puntos en todas las preguntas")
V.fin()
