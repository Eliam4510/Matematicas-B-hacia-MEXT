"""Recalcula las claves y comprueba las condiciones que las determinan."""

import re
import sys
from itertools import combinations
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif_simulacro import Simulacro  # noqa: E402

V = Simulacro(__file__)
x = sp.Symbol("x", real=True)


def recíprocos():
    base_x, base_y, valor_común = 7, 5, 11
    exponente_x = sp.log(valor_común) / sp.log(base_x)
    exponente_y = sp.log(valor_común) / sp.log(base_y)
    for base, exponente in ((base_x, exponente_x), (base_y, exponente_y)):
        V.ok(exponente.is_positive, "El exponente de la potencia tiene recíproco")
        V.ok(sp.simplify(base**exponente - valor_común) == 0,
             "La potencia reconstruida alcanza el valor común")
    exponente = 2 / exponente_x - 1 / exponente_y
    argumento = sp.simplify(sp.exp(sp.expand(exponente * sp.log(valor_común))))
    V.clave("1 (1)", [argumento])


def inecuación():
    base, coeficiente, base_derecha, valor_derecho = 5, 2, 25, 15
    argumentos = (3 - x, 1 - x)
    dominio = sp.Intersection(*(
        sp.solve_univariate_inequality(arg > 0, x, relational=False) for arg in argumentos
    ))
    # Lado derecho k·log_{b^m}(c) expresado en la base b y devuelto como el valor del producto.
    logaritmo_derecho = coeficiente * sp.log(valor_derecho) / sp.log(base_derecha)
    límite = sp.simplify(sp.exp(sp.expand_log(sp.log(base) * logaritmo_derecho, force=True)))
    V.ok(límite == valor_derecho,
         "El lado derecho, escrito en la base de la suma, es el logaritmo del valor del producto")
    producto = sp.prod(argumentos)
    intervalo_cuadrático = sp.solve_univariate_inequality(
        producto < límite, x, relational=False
    )
    solución = dominio.intersect(intervalo_cuadrático)
    V.ok(intervalo_cuadrático.start < dominio.end < intervalo_cuadrático.end,
         "El dominio recorta el extremo derecho del intervalo de la cuadrática")
    V.ok(isinstance(solución, sp.Interval) and solución.left_open and solución.right_open,
         "La inecuación tiene como solución un solo intervalo abierto")
    V.ok(producto.subs(x, solución.start) == límite,
         "El extremo inferior queda excluido por igualdad")
    V.ok(any(arg.subs(x, solución.end) == 0 for arg in argumentos),
         "El extremo superior anula un argumento")
    prueba = (2 * intervalo_cuadrático.end + solución.end) / 3
    V.ok(0 < producto.subs(x, prueba) < límite and
         all(arg.subs(x, prueba) < 0 for arg in argumentos),
         "Existe un punto espurio admitido por el logaritmo del producto")
    V.clave("1 (2)", [solución.start, solución.end])


def ángulo():
    mitad = sp.Rational(1, 2)
    coseno = -sp.sqrt(mitad + sp.sqrt(3) / 4)
    seno = sp.sqrt(mitad - sp.sqrt(3) / 4)
    V.ok(sp.simplify(coseno**2 + seno**2) == 1, "Las coordenadas están en el círculo unidad")
    cuadrante = sp.Interval.open(sp.pi / 2, sp.pi)
    V.ok(coseno.is_negative and seno.is_positive,
         "Los signos sitúan el ángulo en el segundo cuadrante")
    dobles = sp.solveset(sp.cos(x) - (coseno**2 - seno**2), x,
                         domain=sp.Interval.open(2 * cuadrante.start, 2 * cuadrante.end))
    V.ok(isinstance(dobles, sp.FiniteSet) and len(dobles) == 1,
         "Hay un solo ángulo doble en el intervalo admitido")
    theta = next(iter(dobles)) / 2
    for valor, razón in ((coseno, sp.cos), (seno, sp.sin)):
        V.ok(sp.simplify(razón(theta) - valor) == 0, "El ángulo reproduce la razón trigonométrica dada")
    múltiplo = 5 * theta
    V.ok(múltiplo > 2 * sp.pi and sp.Mod(múltiplo, 2 * sp.pi) != múltiplo,
         "Reducir el múltiplo cambia la magnitud solicitada")
    V.ok(sp.Mod(múltiplo, 2 * sp.pi) == 7 * sp.pi / 12,
         "El valor reducido que la solución rechaza es 7π/12")
    erróneo = sp.pi / 6
    V.ok(sp.simplify(sp.cos(erróneo) - (coseno**2 - seno**2)) == 0 and erróneo / 2 not in cuadrante
         and sp.cos(erróneo / 2).is_positive and 5 * (erróneo / 2) / sp.pi == sp.Rational(5, 12),
         "Tomar 2θ = π/6 da el mismo coseno doble, un θ con coseno positivo y la respuesta errónea 5/12")
    V.clave("1 (3)", [múltiplo / sp.pi])


def inversa():
    p = sp.Symbol("p", real=True)
    f = (13*x - 3) / (4*x + 6)
    g = (-6*x - 3) / (4*x + p)
    composición = g.subs(x, f)
    numerador, _ = sp.together(composición - x).as_numer_denom()
    parámetros = sp.solve(sp.Poly(numerador, x).all_coeffs(), p, dict=True)
    V.ok(len(parámetros) == 1, "La identidad racional determina un único parámetro")
    valor = parámetros[0][p]
    polos_f = sp.singularities(f, x)
    V.ok(polos_f == sp.FiniteSet(-sp.Rational(3, 2)),
         "La primera función está definida en todo el dominio indicado")
    dominio = sp.S.Reals - polos_f
    polo_g = sp.solveset(4*x + valor, x, domain=sp.S.Reals)
    V.ok(sp.solveset(f - next(iter(polo_g)), x, domain=dominio) == sp.EmptySet,
         "Ninguna salida de la primera función es un polo de la segunda")
    V.ok(f.subs(x, 0) == -sp.Rational(1, 2)
         and sp.simplify(g.subs(x, f.subs(x, 0))) == 0
         and sp.solveset(4 * f.subs(x, 0) + p, p, sp.S.Reals) == sp.FiniteSet(2),
         "La sustitución x = 0 da g(f(0)) = 0 para todo p distinto de 2: no determina p")
    V.ok(f.subs(x, 1) == 1 and sp.solve(sp.Eq(g.subs(x, 1), 1), p) == [valor],
         "Con x = 1, f(1) = 1 y g(1) = 1 determinan el mismo parámetro")
    V.clave("1 (4)", [valor])


def caminos():
    figura = Path(__file__).with_name("figuras") / "diagrama.tex"
    dibujo = figura.read_text(encoding="utf-8")
    coordenadas = {
        etiqueta: sp.Point(int(columna), int(altura))
        for etiqueta, columna, altura in re.findall(
            r"\\coordinate \(([A-Z])\) at \((\d+),(-?\d+)\);", dibujo
        )
    }
    aristas = re.findall(r"\(([A-Z])\)--\(([A-Z])\)", dibujo)
    V.ok(len(set(map(frozenset, aristas))) == len(aristas), "No se dibujan aristas duplicadas")
    V.ok(all(coordenadas[b].x - coordenadas[a].x == 1 for a, b in aristas),
         "Cada arista avanza exactamente una columna al leerse de izquierda a derecha")
    segmentos = [sp.Segment(coordenadas[a], coordenadas[b]) for a, b in aristas]
    intersecciones = {
        punto
        for primero, segundo in combinations(segmentos, 2)
        for punto in primero.intersection(segundo)
        if punto not in coordenadas.values()
    }
    dibujados = re.search(r"\\abscisa/\\ordenada in \{([^}]+)\}", dibujo).group(1)
    marcas = {
        sp.Point(*map(sp.Rational, posición.split("/"))) for posición in dibujados.split(",")
    }
    V.ok(marcas == intersecciones, "Las marcas señalan exactamente los cruces sin vértice")

    grafo = {frozenset(arista) for arista in aristas}
    vértices = list(coordenadas)
    adyacencia = sp.Matrix([
        [int(frozenset((a, b)) in grafo) for b in vértices] for a in vértices
    ])
    inicio, destino = vértices.index("L"), vértices.index("R")
    tramos = 5
    V.ok(coordenadas["R"].x - coordenadas["L"].x == tramos,
         "Todo recorrido de la longitud pedida avanza sin retroceder")
    cuenta = adyacencia**tramos
    cuentas_intermedias = []
    for paso, columna in enumerate(("AB", "CDE", "FGH", "IJ"), 1):
        recorridos = adyacencia**paso
        cuentas_intermedias.append([recorridos[inicio, vértices.index(n)] for n in columna])
    V.ok(cuentas_intermedias == [[1, 1], [1, 2, 2], [3, 5, 4], [12, 9]],
         "Las cuentas intermedias de la solución coinciden con el diagrama")
    V.clave("1 (5)", [cuenta[inicio, destino]])


def integral():
    a = sp.Symbol("a", real=True)
    F = 2*x**3 + 3*x**2 - 12*x + 9*a**2 + 12*a
    candidatos = sp.solveset(F.subs(x, a), a, domain=sp.S.Reals)
    V.ok(0 in candidatos, "Sin la restricción habría una raíz adicional en cero")
    admisibles = candidatos - sp.FiniteSet(0)
    V.ok(len(admisibles) == 1, "La restricción deja un solo límite inferior")
    inferior = next(iter(admisibles))
    F = F.subs(a, inferior)
    f = sp.diff(F, x)
    t = sp.Dummy("t", real=True)
    V.ok(sp.expand(sp.integrate(f.subs(x, t), (t, inferior, x)) - F) == 0,
         "El límite inferior y el integrando reconstruyen la función en toda la recta")
    cociente, resto = sp.div(F, x - inferior, x)
    V.ok(resto == 0 and sp.LC(sp.Poly(cociente, x)) > 0 and sp.discriminant(cociente, x) < 0,
         "El factor que acompaña al lineal tiene signo estrictamente positivo")
    región_signo = sp.solve_univariate_inequality(F < 0, x, relational=False)
    V.ok(región_signo == sp.Interval.open(-sp.oo, inferior),
         "La inecuación estricta determina el intervalo declarado")
    raíces_f = sorted(sp.solveset(f, x, domain=sp.S.Reals))
    V.ok(len(raíces_f) == 2, "Solo dos cortes con el eje encierran la región acotada")
    izquierda, derecha = raíces_f
    V.ok(sp.solve_univariate_inequality(f < 0, x, relational=False) ==
         sp.Interval.open(izquierda, derecha), "Toda la región acotada queda bajo el eje")
    V.ok(región_signo != sp.Interval.open(izquierda, derecha),
         "El signo de f no coincide con el de F: confundirlos da otra respuesta en (2)")
    área = sp.integrate(abs(f), (x, izquierda, derecha))
    coeficiente = sp.LC(sp.Poly(f, x))
    V.ok(área == coeficiente * (derecha - izquierda)**3 / 6,
         "La integral coincide con la fórmula para la secante horizontal del eje x")
    fracción_inferior = sp.Rational(8, 27)
    ancho = sp.Symbol("w", positive=True)
    anchos = sp.solveset(coeficiente * ancho**3 / 6 - fracción_inferior * área, ancho,
                         domain=sp.Interval.open(0, derecha - izquierda))
    V.ok(isinstance(anchos, sp.FiniteSet) and len(anchos) == 1,
         "La proporción determina un único ancho de secante entre el vértice y el eje x")
    separación = next(iter(anchos))
    eje = (izquierda + derecha) / 2
    cortes = (eje - separación / 2, eje + separación / 2)
    h = -f.subs(x, cortes[1])
    V.ok(0 < h < -f.subs(x, eje) and
         sp.solveset(f + h, x, domain=sp.S.Reals) == sp.FiniteSet(*cortes),
         "La recta horizontal obtenida divide la región y sus cortes dan el ancho calculado")
    área_inferior = sp.integrate(-h - f, (x, *cortes))
    V.ok(área_inferior == fracción_inferior * área,
         "La integral entre la parábola y la nueva secante verifica la proporción pedida")
    # La casilla (2) contiene la condición completa sobre x, no solo su extremo.
    V.ok(región_signo.end == inferior,
         "La condición sobre x termina exactamente en el límite inferior, raíz de F")
    V.clave("2", [inferior, sp.StrictLessThan(x, región_signo.end), h])


def sucesión():
    objetivo = 25
    umbral = sp.Rational(1, 18)
    k, j = sp.symbols("k j", positive=True)
    fuente = Path(__file__).with_name("examen.tex").read_text(encoding="utf-8")
    prefijo = fuente.split(r"\ProblemaSim{3}", 1)[1].split(r"\ldots", 1)[0]
    impresos = [tuple(map(int, par)) for par in
                re.findall(r"\\frac\{(\d+)\}\{(\d+)\}", prefijo)]
    bloques_impresos = []
    posición = 0
    while posición < len(impresos):
        tamaño = len(bloques_impresos) + 1
        bloques_impresos.append(impresos[posición:posición + tamaño])
        posición += tamaño

    # Las hipótesis del enunciado fijan las dos progresiones por sus valores iniciales.
    (inicio_1, denominador_1), (inicio_2, denominador_2), (_, denominador_3) = [
        bloque[0] for bloque in bloques_impresos[:3]
    ]
    paso_numerador = inicio_2 - inicio_1
    primera_diferencia = denominador_2 - denominador_1
    segunda_diferencia = (denominador_3 - denominador_2) - primera_diferencia
    numerador = inicio_1 + (k - 1) * paso_numerador + j - 1
    denominador = denominador_1 + primera_diferencia * (k - 1)
    denominador += segunda_diferencia * (k - 1) * (k - 2) / 2
    término = numerador / denominador
    reconstruidos = [
        (numerador.subs({k: número, j: lugar}), denominador.subs(k, número))
        for número, bloque in enumerate(bloques_impresos, 1)
        for lugar in range(1, len(bloque) + 1)
    ]
    V.ok(reconstruidos == impresos,
         "Las dos progresiones declaradas reconstruyen los numeradores y denominadores impresos sin cancelar")
    V.ok(sp.expand(numerador) == 2*k + j and sp.factor(denominador) == k*(5*k + 1),
         "Las progresiones derivadas del prefijo dan la ley general que usa el solucionario")

    V.ok(sp.factor(sp.diff(término, j)).is_positive, "Los términos dentro de un bloque son crecientes")
    mínimo = sp.simplify(término.subs(j, 1))
    máximo = sp.simplify(término.subs(j, k))
    segundo = término.subs(j, 2)
    tercero = término.subs(j, 3)
    bloques = sp.solve_univariate_inequality(
        mínimo < umbral, k, relational=False, domain=sp.Interval.open(0, sp.oo)
    )
    V.ok(bloques.right == sp.oo and bloques.left_open and bloques.start.is_irrational,
         "Los bloques cuyo primer término baja del umbral forman un tramo final cuyo extremo no es entero")
    primer_bloque = sp.floor(bloques.start) + 1
    V.ok(primer_bloque >= 3 and segundo.subs(k, primer_bloque) < umbral <= tercero.subs(k, primer_bloque),
         "El primer bloque que baja del umbral aporta solo dos términos y no admite una terna en su frontera")
    siguiente_bloque = primer_bloque + 1
    V.ok(tercero.subs(k, siguiente_bloque) < umbral <= máximo.subs(k, siguiente_bloque),
         "El siguiente bloque empieza con tres términos admisibles sin que todos sus términos lo sean")
    salto = sp.factor(máximo - mínimo.subs(k, k + 1))
    V.ok(salto.is_positive, "El primer término de cada bloque queda por debajo del último del bloque anterior")

    términos = [término.subs({k: bloque, j: lugar})
                for bloque in range(1, siguiente_bloque + 1)
                for lugar in range(1, bloque + 1)]
    V.ok(términos[objetivo - 1] == término.subs({k: 7, j: 4}),
         "La enumeración confirma la posición dentro del bloque")
    suma_bloque = sp.simplify(sp.summation(término, (j, 1, k)))
    V.ok(suma_bloque == sp.Rational(1, 2), "Todo bloque completo suma el valor usado en la solución")
    ternas = zip(términos, términos[1:], términos[2:])
    primero = next(n for n, terna in enumerate(ternas, 1) if max(terna) < umbral)
    V.ok(primero == siguiente_bloque * (siguiente_bloque - 1) / 2 + 1,
         "La enumeración confirma que la primera terna admisible abre el segundo bloque que baja del umbral")
    # Respuestas de los dos tropiezos que nombra la trampa.
    bloque_completo = next(b for b in range(1, 200) if máximo.subs(k, b) < umbral)
    extendidos = [término.subs({k: bloque, j: lugar})
                  for bloque in range(1, bloque_completo + 1)
                  for lugar in range(1, bloque + 1)]
    primer_término = next(n for n, valor in enumerate(extendidos, 1) if valor < umbral)
    inicio_completo = bloque_completo * (bloque_completo - 1) // 2 + 1
    V.ok(primer_término == 29 and primer_término < primero
         and sum(1 for valor in extendidos[primer_término - 1:primero - 1] if valor < umbral) == 2,
         "El primer término bajo el umbral es a_29; en su bloque solo bajan dos términos")
    V.ok(bloque_completo == 11 and inicio_completo == 56
         and all(valor < umbral for valor in extendidos[inicio_completo - 1:])
         and not all(término.subs({k: bloque_completo - 1, j: lugar}) < umbral
                     for lugar in range(1, bloque_completo)),
         "El primer bloque entero bajo el umbral es el 11, que empieza en n = 56")
    V.clave("3", [términos[objetivo - 1], sum(términos[:objetivo]), primero])


recíprocos()
inecuación()
ángulo()
inversa()
caminos()
integral()
sucesión()

tiempos = [pregunta["t_estimado_min"] for pregunta in V.preguntas]
V.ok(all(isinstance(tiempo, int) and tiempo > 0 for tiempo in tiempos),
     "Cada pregunta tiene un tiempo estimado positivo")
V.ok(sum(tiempos) <= 52, "El estimado total deja al menos ocho minutos de margen")
V.fin()
