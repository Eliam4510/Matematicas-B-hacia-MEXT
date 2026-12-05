"""Contrasta la clave y las prácticas con intersecciones exactas de segmentos."""
import csv
import re
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

raiz = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(raiz / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
R = sp.Rational
n = sp.Symbol("n", real=True)
c, i = sp.symbols("c i", integer=True, nonnegative=True)


def producto_cruz(u, v):
    return u[0]*v[1] - u[1]*v[0]


def diferencia(u, v):
    return (u[0]-v[0], u[1]-v[1])


def cruce(primero, segundo):
    """Devuelve el corte estricto de los dos segmentos, excluidos los extremos."""
    a, b = primero
    p, q = segundo
    u, v = diferencia(b, a), diferencia(q, p)
    det = producto_cruz(u, v)
    if det == 0:
        return None
    w = diferencia(p, a)
    t, s = producto_cruz(w, v)/det, producto_cruz(w, u)/det
    if 0 < t < 1 and 0 < s < 1:
        return (sp.expand(a[0] + t*u[0]), sp.expand(a[1] + t*u[1]))
    return None


def recuento(segmentos):
    """Cuenta los cortes por coordenada y suma los tramos al insertar cada segmento."""
    pares = Counter()
    regiones = 1
    for j, nuevo in enumerate(segmentos):
        cortes = [p for anterior in segmentos[:j] if (p := cruce(nuevo, anterior)) is not None]
        pares.update(cortes)
        regiones += 1 + len(set(cortes))
    return len(segmentos), len(pares), regiones, pares


def circunferencia(t):
    return ((1-t*t)/(1+t*t), 2*t/(1+t*t))


def comprobar(condicion, mensaje, fragmentos, archivo="solucion"):
    V.ok(condicion, mensaje, en=[(archivo, fragmento) for fragmento in fragmentos])


puntos = [circunferencia(R(t)) for t in (-7, -4, -2, -1, 0, R(1, 2), 3, 5, 7, 10)]
V.ok(len(set(puntos)) == 10 and all(x*x + y*y == 1 for x, y in puntos),
     "la prueba usa diez puntos distintos de una circunferencia, con coordenadas exactas")

resultados = {k: recuento(list(combinations(puntos[:k], 2))) for k in range(1, 11)}
V.ok(all(set(pares.values()) <= {1} for _, _, _, pares in resultados.values()),
     "la circunferencia de prueba no contiene cruces triples")
cuentas = [resultados[k][:3] for k in range(1, 7)]
cuerdas, cruces, regiones = (list(columna) for columna in zip(*cuentas))
coef_c, coef_i = sp.binomial(n, 2), sp.binomial(n, 4)
coef_r = 1 + coef_c + coef_i

carpeta = Path(__file__).resolve().parent
figura = (carpeta / "figuras" / "solucion.tex").read_text(encoding="utf-8")
numero = r"-?\d*\.?\d+"
coordenada = rf"\(({numero}),({numero})\)"
escala_x, escala_y = map(R, re.search(rf"\[x=({numero})mm,y=({numero})mm", figura).groups())
caja = re.search(r"\\path\[use as bounding box\](.*?);", figura, re.S)[1]
esquina, opuesta = [tuple(map(R, p)) for p in re.findall(coordenada, caja)]
circulo = re.search(rf"\\draw\[tinta,[^]]+\]\s*{coordenada}\s*circle\[radius=({numero})mm\];", figura)
centro = tuple(map(R, circulo.groups()[:2]))
radio = R(circulo[3]) / escala_x
marcados = {nombre: (R(x), R(y)) for nombre, x, y in
            re.findall(rf"\\coordinate\s+\(([A-Z])\)\s+at\s+{coordenada};", figura)}
cuatro = [marcados[nombre] for nombre in "ABCD"]
A, B, C, D = cuatro
emparejamientos = [cruce((A, B), (C, D)), cruce((A, C), (B, D)), cruce((A, D), (B, C))]
lados = re.search(r"\\draw\[gris60,[^]]+\](.*?);", figura, re.S)[1]
diagonales = re.search(r"\\draw\[azul,[^]]+\](.*?);", figura, re.S)[1]
cruce_marcado = re.search(rf"\\fill\[azul\]\s*{coordenada}\s*circle", figura)
rotulos = re.search(r"\\foreach \\P/\\dir in \{([^}]+)\}", figura)[1].split(",")
V.ok(escala_x == escala_y and len(marcados) == len(set(cuatro)) == 4
     and all(sum(d**2 for d in diferencia(p, centro)) == radio**2 for p in cuatro)
     and rotulos == ["A/right", "B/above", "C/left", "D/below"]
     and r"node[\dir,inner sep=2pt] {$\mathrm{\P}$}" in figura
     and A[0] > centro[0] > C[0] and B[1] > centro[1] > D[1],
     "los cuatro rótulos corresponden a extremos de la circunferencia trazada")
V.ok(re.search(r"\(A\)\s*--\s*\(B\)\s*--\s*\(C\)\s*--\s*\(D\)\s*--\s*cycle", lados)
     and re.findall(r"\(([A-Z])\)\s*--\s*\(([A-Z])\)", diagonales) == [("A", "C"), ("B", "D")]
     and emparejamientos == [None, tuple(map(R, cruce_marcado.groups())), None]
     and (opuesta[0] - esquina[0]) * escala_x < R(419, 10)
     and all(esquina[j] < centro[j] - radio < centro[j] + radio < opuesta[j] for j in (0, 1)),
     "los trazos y la marca muestran un único cruce y la caja de la figura cabe en la columna lateral")

comprobar(cuerdas == [0, 1, 3, 6, 10, 15] == [coef_c.subs(n, k) for k in range(1, 7)],
          "las cuerdas enumeradas coinciden con todos los coeficientes del inciso (1)",
          ["cada par no ordenado", r"(c_1,c_2,c_3)", r"(c_4,c_5,c_6)"])
comprobar(cruces == [0, 0, 0, 1, 5, 15] == [coef_i.subs(n, k) for k in range(1, 7)]
          and sp.binomial(6, 4) == sp.binomial(6, 2) == 15,
          "los cruces interiores distintos coinciden con todos los coeficientes del inciso (2)",
          ["correspondencia entre grupos", r"(i_1,i_2,i_3)", r"i_4=\binom", r"i_6=\binom"])
comprobar(regiones == [1, 2, 4, 8, 16, 31]
          == [1 + c_k + i_k for c_k, i_k in zip(cuerdas, cruces)],
          "sumar los tramos cortados verifica todas las regiones del inciso (3)",
          [r"r_n=1+c_n+i_n", r"r_1=1+0+0", r"r_3=1+3+0", r"r_5=1+10+5"])
comprobar(all(coef_i.subs(n, k) == 0 for k in range(1, 4))
          and all((coef_c.subs(n, k), coef_i.subs(n, k), coef_r.subs(n, k)) == resultados[k][:3]
                  for k in resultados),
          "los tres binomiales reproducen los recuentos, incluidos los casos frontera sin cruces",
          [r"$c_n=\binom{n}{2}$ y $i_n=\binom{n}{4}$", r"r_n=1+\binom", r"Si $n<4$"])

def aristas_del_grafo(k):
    segmentos = list(combinations(puntos[:k], 2))
    cortes_por_cuerda = [{p for otra in segmentos if (p := cruce(cuerda, otra)) is not None}
                         for cuerda in segmentos]
    return k + sum(1 + len(cortes) for cortes in cortes_por_cuerda)


vertices, aristas, caras = n + i, n + c + 2*i, 2 + c + i
comprobar(sp.expand(vertices - aristas + caras) == 2
          and sp.expand(1 + aristas - vertices) == 1 + c + i
          and all(k + c_k + 2*i_k == aristas_del_grafo(k)
                  for k, (c_k, i_k, _) in enumerate(cuentas, 1)),
          "las cuentas del grafo satisfacen Euler y dan la misma fórmula de regiones",
          [r"V=n+i_n", r"E=n+c_n+2i_n", r"F=r_n+1", r"r_n=1+E-V"])
V.ok(cuerdas[5]-cuerdas[4] == 5 and cruces[5]-cruces[4] == sp.binomial(5, 3) == 10
     and regiones[5]-regiones[4] == 15 and 2*regiones[4] == 32 != regiones[5] == 31,
     "la extrapolación por duplicación falla al sexto punto; el aumento real es 15")

grupos_clave = V.fila["clave"].split(" | ")
clave_oficial = [valor.strip() for grupo in grupos_clave[:3] for valor in grupo.split(",")]
clave_oficial.extend(grupo.split("=", maxsplit=1)[1].strip() for grupo in grupos_clave[3].split(","))
V.clave(cuerdas + cruces + regiones + [coef_c, coef_i, coef_r], oficial=clave_oficial)

comprobar(resultados[9][:3] == (sp.binomial(9, 2), sp.binomial(9, 4), 1 + 36 + 126) == (36, 126, 163)
          and resultados[10][:3] == (sp.binomial(10, 2), sp.binomial(10, 4), 1 + 45 + 210) == (45, 210, 256),
          "la gemela coincide con la enumeración exacta de los cruces y la suma de tramos",
          [r"c_9=\binom", r"i_9=\binom", r"r_9=1+", r"c_{10}=\binom", r"i_{10}=\binom", r"r_{10}=1+"],
          "respuestas:gemela")

mitad, altura = R(1, 2), sp.sqrt(3)/2
hexagono = [(R(1), R(0)), (mitad, altura), (-mitad, altura), (R(-1), R(0)),
            (-mitad, -altura), (mitad, -altura)]
c_hex, i_hex, r_hex, pares_hex = recuento(list(combinations(hexagono, 2)))
V.ok(all(sp.simplify(x*x + y*y) == 1 for x, y in hexagono)
     and all(sp.simplify(producto_cruz(hexagono[(j+1) % 6], hexagono[j])**2) == R(3, 4)
             and hexagono[(j+3) % 6] == tuple(-v for v in hexagono[j]) for j in range(6)),
     "los seis vértices son regulares y cada par opuesto determina un diámetro")
comprobar(c_hex == sp.binomial(6, 2) == 15 and sum(pares_hex.values()) == sp.binomial(6, 4) == 15,
          "el hexágono contiene 15 cuerdas y 15 pares de cuerdas que se cortan",
          [r"c=\binom{6}{2}", r"\binom{6}{4}=15$ pares"],
          "respuestas:variacion")
multiples = {p: cantidad for p, cantidad in pares_hex.items() if cantidad > 1}
comprobar(multiples == {(0, 0): sp.binomial(3, 2)} and i_hex == 15 - sp.binomial(3, 2) + 1 == 13,
          "los tres pares de diámetros cuentan el centro tres veces y es el único cruce múltiple",
          [r"15-\binom{3}{2}+1=13"], "respuestas:variacion")
comprobar(r_hex == 1 + c_hex + (i_hex-1) + 2 == 30,
          "al trazar el hexágono hay 30 regiones; cada concurrencia aporta su multiplicidad menos uno",
          [r"r=1+15+(13-1)"], "respuestas:variacion")
V.ok(r_hex == 1 + c_hex + sum((sp.sqrt(1+8*q) - 1)/2 for q in pares_hex.values()),
     "sumar los aportes multiplicidad menos uno reproduce las regiones aun si hay concurrencia",
     en=("solucion", r"r=1+c+\sum_P"))
V.ok(1 + c_hex + i_hex == 29 != r_hex,
     "contar la concurrencia triple como un cruce simple pierde una región")

izquierdos = [(R(0), R(y)) for y in (0, 1, 3, 8)]
derechos = [(R(1), R(y)) for y in (0, 2, 5, 9, 18)]
c_rect, i_rect, r_rect, pares_rect = recuento(list(product(izquierdos, derechos)))
V.ok(len(set(izquierdos)) == 4 and len(set(derechos)) == 5
     and all(-1 < y < 20 for _, y in izquierdos + derechos)
     and set(pares_rect.values()) == {1},
     "existe una colocación de los puntos en los lados del rectángulo sin concurrencias triples")
comprobar(c_rect == len(izquierdos)*len(derechos) == 20 and i_rect == 60
          and sp.binomial(4, 2) == 6 and sp.binomial(5, 2) == 10,
          "los cruces enumerados en el rectángulo confirman el producto de elecciones",
          [r"4\cdot 5=20", r"\binom{4}{2}=6", r"6\cdot 10=60"],
          "respuestas:transferencia")
comprobar(r_rect == 1 + c_rect + i_rect == 81,
          "el trazado sucesivo de los segmentos comprueba las regiones del rectángulo",
          [r"1+20+60=81"], "respuestas:transferencia")


# El verificador genérico quita \Inciso antes de contar cifras, pero conserva
# sus etiquetas al leer el CSV. Aquí se coteja el original carácter a carácter.
V.enunciado_difiere("el lector genérico omite las etiquetas de los incisos; se coteja el original completo")
tex = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
original = tex.split(r"\begin{EnunciadoOriginal}", 1)[1].split(r"\end{EnunciadoOriginal}", 1)[0]
original = re.sub(r"\\Inciso\{([^}]+)\}", r"\1", original)
casillas = re.findall(r"\\casilla\{(\d+)\}", original)
original = re.sub(r"\\casilla\{\d+\}", "CASILLA", original).replace("$", "").replace(r"\qquad", " ")
csv_original = V.fila["enunciado"].replace("<br>", "").replace(r"\(", "").replace(r"\)", "")
csv_original = csv_original.replace(r"\boxed{\phantom{000}}", "CASILLA").replace(r"\quad", " ")
V.ok("".join(original.split()) == "".join(csv_original.split())
     and casillas == [str(j) for j in range(1, int(V.fila["casillas"]) + 1)],
     "enunciado original: coincide íntegramente con el CSV, con etiquetas y casillas consecutivas")

comprobar([2**(k - 5) * resultados[5][2] for k in (9, 10)] == [256, 512]
          and all(2**(k - 5) * resultados[5][2] != resultados[k][2] for k in (9, 10)),
          "la duplicación no reproduce los recuentos de nueve y diez puntos de la gemela",
          [r"La predicción daría $256$"], "respuestas:gemela")

com = "respuestas:combinada"
indices = range(1, 9)
ternas = [(j, k, l) for j, k, l in combinations(indices, 3) if k - j >= 2 and l - k >= 2]
antiguas = list(combinations(puntos[:8], 2))
nuevas = {j: (puntos[8], p) for j, p in enumerate(puntos[:8], 1)}
cortes = {j: [p for anterior in antiguas if (p := cruce(cuerda, anterior)) is not None]
          for j, cuerda in nuevas.items()}
aportes = [1 + len(cortes[j]) for j in indices]
comprobar(all(len(cortes[j]) == len(set(cortes[j])) == (j - 1) * (8 - j) for j in indices)
          and all(cruce(u, v) is None for u, v in combinations(nuevas.values(), 2))
          and aportes == [1, 7, 11, 13, 13, 11, 7, 1],
          "las nuevas cuerdas solo se cortan con las anteriores y sus aportes dependen de los dos arcos",
          [r"$i-1$ puntos en un arco", r"$a_i=1+(i-1)(8-i)$",
           r"El aporte $a_i$ es igual", r"(a_1,a_2,a_3,a_4)"], com)

U = {(m, h): int(h == 0 or m == h == 1) for m in (0, 1) for h in range(4)}
for m in range(2, 9):
    U[m, 0] = 1
    for h in range(1, 4):
        U[m, h] = U[m - 1, h] + U[m - 2, h - 1]
comprobar(all(U[m, h] == sum(all(b - a >= 2 for a, b in zip(t, t[1:]))
                            for t in combinations(range(m), h))
              for m, h in U)
          and all(U[m, 1] == m for m in range(9))
          and all(U[m, 2] == sp.binomial(m - 1, 2) for m in range(1, 9)),
          "la recurrencia para posiciones sin vecinos y sus primeras columnas coinciden con la enumeración",
          [r"U(m,h)=U(m-1,h)+U(m-2,h-1)", r"$U(m,1)=m$", r"U(m,2)=\binom"], com)

frecuencias = []
for j in indices:
    izq, der = max(0, j - 2), max(0, 7 - j)
    frecuencias.append(U[izq, 2] + izq * der + U[der, 2])
comprobar(frecuencias == [sum(j in terna for terna in ternas) for j in indices]
          == [10, 6, 7, 7, 7, 7, 6, 10] and U[8, 3] == len(ternas) == 20,
          "contar por lados reproduce las frecuencias de las veinte ternas admisibles",
          [r"f_i=U(L,2)+LR+U(R,2)", r"(f_1,f_2,f_3,f_4)"], com)
total = sum(recuento(antiguas + [nuevas[j] for j in terna])[2] - resultados[8][2] for terna in ternas)
comprobar(total == sum(f * a for f, a in zip(frecuencias, aportes))
          == 2 * sum(f * a for f, a in zip(frecuencias[:4], aportes[:4])) == 440,
          "el trazado de cada lámina confirma la suma ponderada y la reducción por simetría",
          [r"\Ini{\sum_{i=1}^8 f_i a_i}", r"\Sig{=440}"], com)

respuestas = (carpeta / "respuestas.tex").read_text(encoding="utf-8")
gemela, transferencia = [tuple(int(v) for v in re.findall(r"\\Valor\{\d+\}\{(\d+)\}", bloque))
                         for bloque in (respuestas.split(r"\end{SolucionPractica}", 1)[0],
                                        respuestas.split(r"\begin{SolucionPractica}{transferencia}")[1])]
V.ok(gemela == resultados[9][:3] + resultados[10][:3]
     and transferencia == (r_rect,)
     and r"\Respuesta{Hay $%d$ regiones.}" % r_hex in respuestas
     and r"\Respuesta{$%d$ regiones adicionales en total.}" % total in respuestas,
     "las cuatro respuestas impresas coinciden con los recuentos")
V.ok(r"\SiSeObtuvo{$%d$}" % len(ternas) in respuestas,
     "el error de contar una región por dibujo coincide con el número de ternas admisibles")
with (raiz / "datos" / "problemas.csv").open(encoding="utf-8-sig", newline="") as archivo:
    claves = []
    for fila in csv.DictReader(archivo):
        separador = r"[|,]" if fila["id"] == "B2015-2" else r"\||\bor\b"
        claves.extend(casilla.rsplit("=", 1)[-1].strip()
                      for casilla in re.split(separador, fila["clave"]))
V.ok(not any(V._coincide(valor, casilla) for casilla in claves
             for valor in (*gemela, *transferencia, r_hex, total)),
     "los resultados de las prácticas difieren de cada casilla oficial")
V.fin()
