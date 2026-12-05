"""Recalcula las claves y comprueba las condiciones que las determinan."""

import re
import sys
from itertools import product
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif_simulacro import Simulacro  # noqa: E402

V = Simulacro(__file__)
EXAMEN = (Path(__file__).with_name("examen.tex")).read_text(encoding="utf-8")
R = sp.Rational


def fila_tabla(nombre):
    """Enteros de la fila de la tabla del enunciado que empieza por «nombre»."""
    fila = re.search(re.escape(nombre) + r"[^&\n]*((?:&\s*\d+\s*)+)", EXAMEN)
    return [int(v) for v in re.findall(r"\d+", fila.group(1))]


# ----------------------------------------------------------------- 1 (1)
def estadistica():
    valores = fila_tabla(r"\text{Data value}")
    porcentajes = fila_tabla(r"\text{Relative frequency")
    V.ok(valores == [2, 5, 6, 9, 13] and porcentajes == [15, 20, 5, 35, 25],
         "La tabla del cuadernillo es la que se calcula")
    V.ok(sum(porcentajes) == 100 and all(p % 5 == 0 and p > 0 for p in porcentajes),
         "Los porcentajes suman 100 y son múltiplos de 5: 20 observaciones realizan la tabla")
    V.ok([p * 20 // 100 for p in porcentajes] == [3, 4, 1, 7, 5] and
         all(p * 20 % 100 == 0 for p in porcentajes),
         "Con 20 observaciones las frecuencias absolutas son enteras")
    peso = [R(p, 100) for p in porcentajes]
    media = sum(w * v for w, v in zip(peso, valores))
    varianza = sum(w * (v - media) ** 2 for w, v in zip(peso, valores))
    V.ok(varianza.is_integer and varianza == 14 and sp.factorint(int(varianza)) == {2: 1, 7: 1},
         "La varianza es un entero sin factores cuadrados: el radicando no se simplifica")
    # solución: códigos u = x - 6, medias de u y de u^2
    u = [v - 6 for v in valores]
    media_u = sum(w * c for w, c in zip(peso, u))
    segundo_u = sum(w * c**2 for w, c in zip(peso, u))
    V.ok(u == [-4, -1, 0, 3, 7] and media_u == 2 and segundo_u == 18,
         "Los códigos de la solución dan 2 y 18")
    V.ok(6 + media_u == media and segundo_u - media_u**2 == varianza,
         "La media y la varianza se recuperan de los códigos")
    V.ok([v - media for v in valores] == [-6, -3, -2, 1, 5] and
         sum(w * (v - media) ** 2 for w, v in zip(peso, valores)) == 14,
         "Las desviaciones respecto a la media de la solución son las que ahí se usan")
    V.ok(R(sum(valores), 5) == 7 and media != 7 and media != 6,
         "La media no es el promedio sin pesos (7) ni el dato central (6)")
    V.ok(not sp.sqrt(varianza).is_integer, "La desviación estándar no es un entero: la casilla 2 es el radicando")
    V.clave("1 (1)", [media, varianza])


# ----------------------------------------------------------------- 1 (2)
def logaritmos():
    t = sp.Symbol("t", real=True)
    texto = re.search(r"\$t - 1 = 5\^\{\\log_5 \(t\^2 - 4t - 37\)\}\$", EXAMEN)
    V.ok(texto is not None, "El enunciado del cuadernillo es la ecuación que se resuelve")
    argumento = t**2 - 4 * t - 37
    miembro = t - 1
    candidatos = sp.solve(sp.Eq(argumento, miembro), t)
    V.ok(sorted(candidatos) == [-4, 9], "La igualdad de argumentos da dos candidatos")
    admisibles = []
    for c in candidatos:
        dominio = argumento.subs(t, c) > 0
        if dominio:
            lado_izq = 5 ** sp.log(argumento.subs(t, c), 5)
            V.ok(sp.simplify(lado_izq - miembro.subs(t, c)) == 0,
                 "El candidato admitido cumple la ecuación original")
            admisibles.append(c)
        else:
            V.ok(argumento.subs(t, c) == -5 and miembro.subs(t, c) == -5,
                 "El candidato descartado deja el argumento y el miembro derecho en -5")
    V.ok(admisibles == [9] and argumento.subs(t, 9) == 8,
         "Solo un candidato está en el dominio del logaritmo, con argumento 8")
    # la potencia de 5 es positiva: t - 1 > 0 equivale al dominio en las soluciones
    V.ok(all((miembro.subs(t, c) > 0) == (argumento.subs(t, c) > 0) for c in candidatos),
         "En los candidatos, la positividad del miembro derecho coincide con el dominio")
    V.clave("1 (2)", [admisibles[0]])


# ----------------------------------------------------------------- 1 (3)
def sistema():
    a = sp.Symbol("a", real=True)
    x, y, z = sp.symbols("x y z")
    izquierda = [a * x + 2 * y + 3 * z, a * x + 2 * y + a * z, x + y + a * z]
    derecha = [3 * x, 2 * x + z, 4 * z]
    V.ok("ax + 2y + 3z = 3x" in EXAMEN and "ax + 2y + az = 2x + z" in EXAMEN and
         "x + y + az = 4z" in EXAMEN, "Las tres ecuaciones del cuadernillo son las que se calculan")
    matriz = sp.Matrix([[sp.diff(i - d, v) for v in (x, y, z)] for i, d in zip(izquierda, derecha)])
    det = sp.expand(matriz.det())
    V.ok(det == -(a**2 - 7 * a + 9), "El determinante es el menos del polinomio cuadrático de la solución")
    reduccion = matriz[1, :] - matriz[0, :] - matriz[2, :]
    V.ok(reduccion == sp.Matrix([[0, -1, 0]]), "La fila 2 menos las filas 1 y 3 es (0, -1, 0)")
    V.ok(sp.expand(-sp.Matrix([[matriz[0, 0], matriz[0, 2]], [matriz[2, 0], matriz[2, 2]]]).det()) == det,
         "El desarrollo por la fila reducida reproduce el determinante")
    raices = sp.solve(det, a)
    V.ok(len(raices) == 2 and all(r.is_real for r in raices) and raices[0] != raices[1],
         "Hay exactamente dos valores reales de a")
    V.ok(sp.discriminant(a**2 - 7 * a + 9, a) == 13, "El discriminante es 13 (positivo)")
    for r in raices:
        V.ok(len(matriz.subs(a, r).nullspace()) == 1,
             "Para cada valor de a el sistema tiene una recta de soluciones no triviales")
    otros = [v for v in (R(0), R(1), R(2), R(3), R(4), R(-1)) if matriz.subs(a, v).det() == 0]
    V.ok(otros == [], "Ningún entero pequeño más anula el determinante")
    V.ok(sum(raices) == 7 and sp.simplify(raices[0] * raices[1]) == 9, "Relaciones de Vieta")
    # trampa: la matriz de los lados izquierdos, sin trasladar los lados derechos
    mala = sp.Matrix([[sp.diff(i, v) for v in (x, y, z)] for i in izquierda])
    poli = sp.Poly(sp.expand(mala.det()), a)
    V.ok(sp.expand(poli.as_expr() + (a - 3) * (a - 2)) == 0 and sp.solve(poli.as_expr(), a) == [2, 3],
         "Sin trasladar los lados derechos, el determinante daría raíces 2 y 3")
    V.ok(sum(r**2 for r in sp.solve(poli.as_expr(), a)) == 13 and 13 != 31,
         "La suma de cuadrados con la matriz errónea es 13, distinta de la correcta")
    V.clave("1 (3)", [sp.simplify(sum(r**2 for r in raices))])


# ----------------------------------------------------------------- 1 (4)
def triangulo():
    V.ok(r"\cos(\gamma + \alpha) = -\dfrac{1}{3}" in EXAMEN, "El enunciado del cuadernillo es la condición que se resuelve")
    alfa = sp.acos(R(1, 3))
    # CA = CB: los ángulos en A y en B son iguales; gamma + 2 alfa = pi
    gamma = sp.pi - 2 * alfa
    V.ok(0 < alfa < sp.pi / 2 and 0 < gamma < sp.pi, "El triángulo existe con alfa agudo")
    V.ok(sp.simplify(sp.cos(gamma + alfa) + R(1, 3)) == 0, "El triángulo reproduce la condición del enunciado")
    # unicidad: los ángulos iguales son agudos, así que cos(alfa) = 1/3 fija alfa
    V.ok(sp.cos(gamma + alfa) == -sp.cos(alfa) and sp.cos(alfa) == R(1, 3),
         "cos(gamma + alfa) = -cos(alfa), y el coseno 1/3 de un ángulo agudo lo fija")
    tan_alfa = sp.tan(alfa)
    V.ok(sp.simplify(tan_alfa - 2 * sp.sqrt(2)) == 0, "tan(alfa) = 2 sqrt(2)")
    tan_gamma = sp.simplify(-2 * tan_alfa / (1 - tan_alfa**2))
    V.ok(abs(sp.N(sp.tan(gamma) - tan_gamma, 30)) < 1e-25, "tan(gamma) = -tan(2 alfa)")
    V.ok(abs(sp.N(sp.cos(gamma) - R(7, 9), 30)) < 1e-25 and abs(sp.N(sp.sin(gamma) - 4 * sp.sqrt(2) / 9, 30)) < 1e-25,
         "Comprobación: cos(gamma) = 7/9 y sin(gamma) = 4 sqrt(2)/9")
    V.ok(abs(sp.N(sp.tan(2 * alfa) + tan_gamma, 30)) < 1e-25 and tan_gamma > 0 and sp.N(sp.cos(gamma)) > 0,
         "tan(2 alfa) es negativa; gamma es agudo y su tangente positiva")
    V.clave("1 (4)", [sp.nsimplify(tan_gamma)])


# ----------------------------------------------------------------- 1 (5)
def angulo():
    V.ok(r"\tan\theta = \sqrt{15}" in EXAMEN and r"\pi < \theta < \dfrac{3\pi}{2}" in EXAMEN,
         "El enunciado del cuadernillo es el dato que se usa")
    theta = sp.pi + sp.atan(sp.sqrt(15))
    V.ok(sp.pi < theta < 3 * sp.pi / 2 and sp.simplify(sp.tan(theta) - sp.sqrt(15)) == 0,
         "Existe un único ángulo del tercer cuadrante con esa tangente")
    coseno, seno = sp.simplify(sp.cos(theta)), sp.simplify(sp.sin(theta))
    V.ok(coseno == -R(1, 4) and seno == -sp.sqrt(15) / 4,
         "En el tercer cuadrante, cos = -1/4 y sin = -sqrt(15)/4")
    V.ok(sp.simplify(1 + sp.tan(theta) ** 2 - 1 / coseno**2) == 0 and 1 / coseno**2 == 16,
         "1 + tan^2 = sec^2 = 16")
    medio = sp.simplify(sp.cos(theta / 2) ** 2)
    V.ok(medio == (1 + coseno) / 2 == R(3, 8), "cos^2(theta/2) = (1 + cos theta)/2")
    V.ok(sp.cos(theta / 2) < 0 and sp.simplify(sp.sin(theta / 2) ** 2 - R(5, 8)) == 0 and
         sp.simplify(2 * sp.sin(theta / 2) * sp.cos(theta / 2) - seno) == 0,
         "Comprobación con el ángulo mitad (segundo cuadrante): sin^2 = 5/8 y sin(theta) = 2 sin cos")
    # trampa: el coseno positivo cambia las dos casillas
    falso = R(1, 4)
    V.ok((1 + falso) / 2 == R(5, 8) and sp.sqrt(1 - falso**2) == sp.sqrt(15) / 4,
         "Con cos = +1/4 saldrían sin = +sqrt(15)/4 y cos^2(theta/2) = 5/8")
    V.clave("1 (5)", [seno, medio])


# ----------------------------------------------------------------- 1 (6)
def dados():
    V.ok(r"multiple of $5$" in EXAMEN and "product of the three numbers is $24$" in EXAMEN,
         "El enunciado del cuadernillo es el suceso que se cuenta")
    cara = range(1, 7)
    pares = list(product(cara, repeat=2))
    favorables = [p for p in pares if (p[0] + p[1]) % 5 == 0]
    V.ok(len(pares) == 36 and sorted({sum(p) for p in favorables}) == [5, 10],
         "Solo las sumas 5 y 10 son múltiplos de 5")
    V.ok(len([p for p in pares if sum(p) == 5]) == 4 and len([p for p in pares if sum(p) == 10]) == 3 and
         len(favorables) == 7, "Hay 4 parejas de suma 5 y 3 de suma 10")
    primera = R(len(favorables), 36)
    V.ok(primera != R(2, 11), "Las sumas posibles no son equiprobables: 2/11 no es la probabilidad")
    ternas = list(product(cara, repeat=3))
    producto = [t for t in ternas if t[0] * t[1] * t[2] == 24]
    V.ok(len(ternas) == 216, "Hay 216 ternas ordenadas equiprobables")
    multiconjuntos = sorted({tuple(sorted(t)) for t in producto})
    V.ok(multiconjuntos == [(1, 4, 6), (2, 2, 6), (2, 3, 4)], "Los tres multiconjuntos de producto 24")
    ordenes = {m: len({t for t in producto if tuple(sorted(t)) == m}) for m in multiconjuntos}
    V.ok(ordenes == {(1, 4, 6): 6, (2, 2, 6): 3, (2, 3, 4): 6} and len(producto) == 15,
         "6 + 3 + 6 ordenaciones dan 15 ternas")
    # segunda cuenta: por el valor del primer dado
    por_primero = {a: len([t for t in producto if t[0] == a]) for a in cara}
    V.ok(por_primero == {1: 2, 2: 4, 3: 2, 4: 4, 5: 0, 6: 3} and sum(por_primero.values()) == 15,
         "Segunda cuenta: por el primer dado se obtiene 2, 4, 2, 4, 0, 3")
    # tercera comprobación: exponentes de 2 y de 3, sin el cinco
    exponentes = {1: (0, 0), 2: (1, 0), 3: (0, 1), 4: (2, 0), 6: (1, 1)}
    cuenta = sum(1 for t in product(exponentes, repeat=3)
                 if sum(exponentes[v][0] for v in t) == 3 and sum(exponentes[v][1] for v in t) == 1)
    V.ok(cuenta == 15, "Los exponentes de 2 y 3 reproducen las 15 ternas")
    V.ok(R(3, 56) != R(15, 216), "Tomar los 3 multiconjuntos entre las 56 combinaciones sin orden daría otro valor")
    V.clave("1 (6)", [primera, R(len(producto), 216)])


# ----------------------------------------------------------------- 2
def tangente():
    x, t, m = sp.symbols("x t m", real=True)
    e = sp.E
    V.ok(r"C_1 : y = 4 - 3e^{-x}" in EXAMEN and r"C_2 : y = -\dfrac{x^{2}}{2} + a" in EXAMEN and
         r"If $a = -\dfrac{3}{2}$" in EXAMEN and r"If $a = 4 - \dfrac{9e^{2}}{2}$" in EXAMEN,
         "Las curvas y los valores de a del cuadernillo son los que se calculan")
    f = 4 - 3 * sp.exp(-x)
    g = lambda a: -x**2 / 2 + a
    # (1) tangente en x = 0
    pendiente, ordenada = sp.diff(f, x).subs(x, 0), f.subs(x, 0)
    recta = pendiente * x + ordenada
    V.ok(sp.diff(f, x, 2).subs(x, 0) < 0 and sp.simplify(f.subs(x, 0) - recta.subs(x, 0)) == 0,
         "La tangente pasa por el punto de contacto; C1 es cóncava")
    # área con a = -3/2
    a1 = -R(3, 2)
    dif = sp.expand(g(a1) - recta)
    V.ok(sp.expand(dif + (x + 1) * (x + 5) / 2) == 0, "C2 menos l factoriza como -(x+1)(x+5)/2")
    p, q = sorted(sp.solve(dif, x))
    V.ok((p, q) == (-5, -1) and dif.subs(x, -3) > 0, "Los cortes son -5 y -1 y C2 queda arriba entre ellos")
    area = sp.integrate(dif, (x, p, q))
    V.ok(area == R(1, 2) * (q - p) ** 3 / 6, "La integral directa coincide con la fórmula de 1/6")
    V.ok(R(3, 2) * (q - p) ** 3 / 6 == 16 and area != 16,
         "Con el parámetro a en lugar del coeficiente de x^2 saldría 16")
    # (2) tangente común
    a2 = 4 - 9 * e**2 / 2
    u1 = sp.simplify(f.subs(x, t) - t * sp.diff(f, x).subs(x, t))     # ordenada de la tangente en t
    V.ok(sp.simplify(sp.diff(f, x).subs(x, t) - 3 * sp.exp(-t)) == 0 and sp.simplify(u1 - (4 - 3 * sp.exp(-t) * (1 + t))) == 0,
         "La tangente a C1 en t tiene pendiente 3e^{-t} y ordenada 4 - 3(1+t)e^{-t}")
    # en función de la pendiente m > 0: t = -ln(m/3)
    u1m = sp.simplify(u1.subs(t, -sp.log(m / 3)))
    V.ok(sp.simplify(u1m - (4 - m + m * sp.log(m / 3))) == 0, "u1(m) = 4 - m + m ln(m/3)")
    s = sp.Symbol("s", real=True)
    pend_g = sp.diff(g(sp.Symbol("a")), x)
    V.ok(pend_g.subs(x, s) == -s, "La pendiente de C2 en s es -s")
    u2m = sp.simplify((g(sp.Symbol("a")).subs(x, -m) - (-m) * sp.diff(g(sp.Symbol("a")), x).subs(x, -m)))
    V.ok(sp.simplify(u2m - (sp.Symbol("a") + m**2 / 2)) == 0, "u2(m) = a + m^2/2")
    h = (u1m - u2m.subs(sp.Symbol("a"), a2))
    # las derivadas de las dos curvas son inyectivas: cada pendiente fija un único punto de tangencia
    mp = sp.Symbol("mp", positive=True)
    V.ok(sp.simplify(sp.diff(3 * sp.exp(-t), t) + 3 * sp.exp(-t)) == 0 and sp.diff(3 * sp.exp(-t), t) < 0 and
         sp.diff(-s, s) == -1 and
         [sp.simplify(r + sp.log(mp / 3)) for r in sp.solve(sp.Eq(3 * sp.exp(-t), mp), t)] == [0] and
         sp.solve(sp.Eq(-s, mp), s) == [-mp],
         "f'(t) = 3e^{-t} y g'(s) = -s son estrictamente decrecientes: una pendiente m > 0 fija un solo punto en cada curva")
    V.ok(sp.simplify(9 * e**2 / 2 - (3 * e) ** 2 / 2) == 0 and sp.simplify(sp.log(3 * e / 3)) == 1,
         "La constante 9e^2/2 es (3e)^2/2 y ln(3e/3) = 1: por eso se ensaya m = 3e")
    V.ok(sp.simplify(h.subs(m, 3 * e)) == 0, "m = 3e es raíz de la igualdad de ordenadas")
    h1 = sp.simplify(sp.diff(h, m))
    V.ok(sp.simplify(h1 - (sp.log(m / 3) - m)) == 0, "h'(m) = ln(m/3) - m")
    G = sp.log(m / 3) - m
    V.ok(sp.solve(sp.diff(G, m), m) == [1] and G.subs(m, 1) == -sp.log(3) - 1 and G.subs(m, 1) < 0,
         "g(m) = ln(m/3) - m alcanza su máximo en m = 1, con valor negativo")
    V.ok(all(h1.subs(m, v).evalf() < 0 for v in (0.01, 0.5, 1, 3, 3 * float(e), 50)),
         "h' es negativa en puntos de prueba de (0, oo)")
    V.ok(h.subs(m, sp.Rational(1, 10**6)).evalf() > 0 and h.subs(m, 100).evalf() < 0,
         "h pasa de positiva (m cerca de 0) a negativa (m grande): una raíz y solo una")
    V.ok(sp.limit(h, m, 0, "+") == 4 - a2, "Cuando m tiende a 0, h tiende a 4 - a, positivo")
    V.ok(a2 < 4, "a < 4: condición de existencia")
    pend, orden = 3 * e, sp.simplify(u1m.subs(m, 3 * e))
    V.ok(orden == 4, "La ordenada en el origen de la tangente común es 4")
    recta2 = pend * x + orden
    # comprobación con el discriminante en C2 y con el contacto en C1
    disc = sp.discriminant(sp.expand(g(a2) - recta2), x)
    V.ok(sp.simplify(disc) == 0, "La recta es tangente a C2 (discriminante nulo)")
    V.ok(sp.simplify(f.subs(x, -1) - recta2.subs(x, -1)) == 0 and sp.diff(f, x).subs(x, -1) == pend,
         "La recta toca a C1 en x = -1 con la misma pendiente")
    V.ok(sp.simplify(g(a2).subs(x, -3 * e) - recta2.subs(x, -3 * e)) == 0,
         "La recta toca a C2 en x = -3e")
    V.clave("2", [pendiente, ordenada, sp.nsimplify(area), sp.simplify(pend), orden])


# ----------------------------------------------------------------- 3
def conjuntos():
    # a_1 = 160 y a_{k+1} = a_k - 6 (recurrencia del enunciado); B(n) = {4k + 2}
    sucesion = [160]
    for _ in range(80):
        sucesion.append(sucesion[-1] - 6)
    termino_a = lambda k: sucesion[k - 1]
    termino_b = lambda k: 4 * k + 2
    V.ok("$a_1 = 160$ and $a_{k+1} = a_k - 6$" in EXAMEN and "B(n) = \\{4k + 2 \\mid k = 1, \\ldots, n\\}" in EXAMEN and
         "A(m) = \\{a_k \\mid k = 1, \\ldots, m\\}" in EXAMEN and
         all(s in EXAMEN for s in ("A(19) \\cap B(30)", "A(24) \\cap B(34)", "A(24) \\cup B(34)",
                                   "A(17) \\cap B(n)", "is $600$")),
         "Los datos del cuadernillo son los que se calculan")

    def A(m):
        return {termino_a(k) for k in range(1, m + 1)}

    def B(n):
        return {termino_b(k) for k in range(1, n + 1)}

    V.ok(all(termino_a(k) == 166 - 6 * k for k in range(1, 81)) and
         [termino_a(k) for k in (1, 2, 3)] == [160, 154, 148] and
         [termino_b(k) for k in (1, 2, 3)] == [6, 10, 14],
         "La recurrencia da a_k = 166 - 6k, y B empieza en 6 con paso 4")
    V.ok(all(len(A(m)) == m and max(A(m)) == 160 and min(A(m)) == 166 - 6 * m for m in range(1, 40)) and
         all(len(B(n)) == n and min(B(n)) == 6 and max(B(n)) == 4 * n + 2 for n in range(1, 60)),
         "A(m) decrece de 160 a 166 - 6m (el mayor no depende de m) y B(n) crece de 6 a 4n + 2")
    # pertenencia: congruencia y extremos
    V.ok(all((x in A(m)) == (x % 6 == 4 and 166 - 6 * m <= x <= 160)
             for m in (1, 5, 17, 21, 24, 40) for x in range(-300, 400)) and
         all((x in B(n)) == (x % 4 == 2 and 6 <= x <= 4 * n + 2)
             for n in (1, 5, 30, 34, 60) for x in range(-300, 400)),
         "Pertenencia a A(m): x = 4 (mód 6) entre 166 - 6m y 160; a B(n): x = 2 (mód 4) entre 6 y 4n + 2")
    V.ok(all((x % 6 == 4 and x % 4 == 2) == (x % 12 == 10) for x in range(-100, 400)),
         "Las dos congruencias equivalen a x = 10 (mód 12)")
    comunes = sorted(A(60) & B(200))
    V.ok(comunes == [12 * j - 2 for j in range(1, 14)],
         "Los términos comunes son 12j - 2, con j = 1, ..., 13 (el siguiente, 166, supera 160)")
    V.ok(all(termino_a(28 - 2 * j) == 12 * j - 2 == termino_b(3 * j - 1) for j in range(1, 14)),
         "El común j es el término 28 - 2j de A y el 3j - 1 de B")
    # (1) el menor común: el extremo inferior lo pone el último término de A(19)
    inter1 = A(19) & B(30)
    V.ok(termino_a(19) == 52 and termino_b(30) == 122 and 6 < 52,
         "Los extremos de (1) son a_19 = 52 y b_30 = 122")
    V.ok(min(inter1) == 58 and 46 < 52 < 58 and 58 == termino_a(18) == termino_b(14) and
         46 == termino_a(20) and 46 not in A(19) and min(A(19)) == 52 and 52 not in B(30),
         "El menor común es 58: 46 queda fuera de A(19), y el menor elemento de A(19), 52, no está en B(30)")
    # (2) intersección y unión: ambos extremos vienen de los últimos términos
    inter2, union2 = A(24) & B(34), A(24) | B(34)
    V.ok(termino_a(24) == 22 and termino_b(34) == 138 and 22 == 12 * 2 - 2 and 142 > 138,
         "Los extremos de (2) son a_24 = 22 (que es un común) y b_34 = 138")
    V.ok(len(inter2) == 10 and sorted(inter2) == [12 * j - 2 for j in range(2, 12)],
         "Hay 10 comunes: c_2 = 22 a c_11 = 130")
    V.ok(len([c for c in comunes if c <= 138]) == 11 and len([c for c in comunes if 22 < c <= 138]) == 9,
         "Sin el extremo inferior saldrían 11 comunes, y sin contar el extremo 22, 9")
    V.ok(len(A(24)) == 24 and len(B(34)) == 34 and len(union2) == 24 + 34 - 10 == 48,
         "La unión tiene 24 + 34 - 10 elementos")
    # (3) la suma fija cuántos comunes entran desde el primero admitido
    V.ok(termino_a(17) == 64 and termino_b(1) == 6 and 58 < 64 <= 70 and
         sorted(A(17) & B(300)) == [12 * j - 2 for j in range(6, 14)],
         "En A(17) el primer común admitido es c_6 = 70 (c_5 = 58 queda por debajo de 64) y el último es c_13 = 154")
    J, i = sp.symbols("J i", positive=True, integer=True)
    suma = sp.simplify(sp.summation(70 + 12 * i, (i, 0, J - 1)))
    V.ok(sp.expand(suma - (6 * J**2 + 64 * J)) == 0, "La suma de J comunes desde c_6 es 6J^2 + 64J")
    sol = sp.solve(sp.Eq(6 * J**2 + 64 * J, 600), J)
    V.ok(sol == [6] and sp.factor(3 * J**2 + 32 * J - 300) == (J - 6) * (3 * J + 50),
         "La ecuación 3J^2 + 32J - 300 = 0 tiene como única raíz positiva J = 6")
    V.ok(all(6 * (j + 1)**2 + 64 * (j + 1) > 6 * j**2 + 64 * j for j in range(1, 30)),
         "La suma crece estrictamente con J: el valor de J es único")
    V.ok(sum(70 + 12 * k for k in range(6)) == 600 == 70 + 82 + 94 + 106 + 118 + 130,
         "Los seis términos 70, ..., 130 suman 600")
    rango = [n for n in range(1, 300) if sum(A(17) & B(n)) == 600]
    V.ok(rango == [32, 33, 34], "Por enumeración, la suma es 600 exactamente para n = 32, 33, 34")
    V.ok(130 == termino_b(32) and termino_b(31) == 126 < 130 and
         142 == termino_a(4) and 4 <= 17 and 142 <= 160 and termino_b(34) == 138 < 142 == termino_b(35),
         "El sexto común (130) entra con n = 32, y el séptimo (142), que sí está en A(17), con n = 35")
    V.ok(all(max(A(17) & B(n)) == 130 for n in rango), "En todo el rango el mayor elemento común es 130")
    V.ok(max(sum(A(17) & B(n)) for n in range(1, 300)) == sum(12 * j - 2 for j in range(6, 14)) == 896 > 600,
         "Ningún n mayor da otra vez 600: la suma máxima (todos los comunes de A(17)) es 896")
    # trampas: sumar desde el primer común (10), o quedarse con el primer n
    V.ok(sp.discriminant(3 * J**2 + 2 * J - 300, J) == 3604 and sp.sqrt(3604).is_irrational and
         all(6 * j**2 + 4 * j != 600 for j in range(1, 100)),
         "Sumando desde c_1 = 10 no hay J entero: 6J^2 + 4J = 600 no tiene solución")
    V.ok(rango[0] == 32 and 4 * 33 + 2 < 142 and 4 * 34 + 2 < 142,
         "Los valores n = 33 y n = 34 tampoco alcanzan a 142: el rango no es solo n = 32")
    # trampa «A creciente»: con a_19 = 52 como mayor elemento, el menor común sería el primero, 10
    V.ok(min(x for x in comunes if x <= termino_a(19)) == 10 and 10 < termino_a(19) and 10 not in A(19) and
         10 != min(inter1),
         "Con A creciente, el menor común sale 10 (queda por debajo de a_19 = 52, no está en A(19)) y no 58")
    # trampa de índice: a_k = 160 - 6k en lugar de 166 - 6k
    a_mal = lambda k: 160 - 6 * k
    A_mal = lambda m: {a_mal(k) for k in range(1, m + 1)}
    V.ok(a_mal(19) == 46 and a_mal(19) != termino_a(19) and min(A_mal(19) & B(30)) == 46 != min(inter1),
         "Con a_k = 160 - 6k, a_19 = 46 y el menor común de (1) sale 46, no 58")
    V.ok(len(A_mal(24) & B(34)) == len(inter2) == 10 and len(A_mal(24) | B(34)) == len(union2) == 48,
         "Con ese desliz, las casillas 2 y 3 siguen siendo 10 y 48")
    V.ok(a_mal(17) == 58 and sp.discriminant(3 * J**2 + 26 * J - 300, J) == 4276 and
         sp.sqrt(4276).is_irrational and all(6 * j**2 + 52 * j != 600 for j in range(1, 100)) and
         not [n for n in range(1, 300) if sum(A_mal(17) & B(n)) == 600],
         "Con ese desliz, en (3) a_17 = 58, 6J^2 + 52J = 600 no tiene J entero y ningún n da suma 600")
    V.clave("3", [min(inter1), len(inter2), len(union2), rango[0], rango[-1], max(A(17) & B(rango[0]))])


estadistica()
logaritmos()
sistema()
triangulo()
angulo()
dados()
tangente()
conjuntos()

tiempos = [pregunta["t_estimado_min"] for pregunta in V.preguntas]
V.ok(all(isinstance(tiempo, int) and tiempo > 0 for tiempo in tiempos),
     "Cada pregunta tiene un tiempo estimado positivo")
V.ok(sum(tiempos) <= 52, "El estimado total deja al menos ocho minutos de margen")
V.ok(sum(q["puntos"] for q in V.preguntas if q["problema"] == 1) == 45 and
     sum(len(q["casillas"]) for q in V.preguntas) == 20 and
     all(q["puntos"] == 5 * len(q["casillas"]) for q in V.preguntas),
     "Cada casilla vale 5 puntos: 20 casillas, 100 puntos")
V.fin()
