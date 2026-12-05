"""Verificación exhaustiva con comparaciones enteras y comprobación del esquema."""
import csv
import re
from collections import Counter
from math import isqrt
import sys
from itertools import product
from pathlib import Path

carpeta = Path(__file__).resolve().parent
raiz = carpeta.parents[2]
sys.path.insert(0, str(raiz / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

def existe(terna):
    x, y, z = sorted(terna)
    residuo = z - x - y
    return residuo < 0 or residuo**2 < 4*x*y


def rectangulo(terna):
    x, y, z = sorted(terna)
    return x + y == z


def angulo_60(p, q, r):
    diferencia = q + r - p
    return diferencia > 0 and diferencia**2 == q*r


def tiene_angulo_60(terna):
    a, b, c = terna
    return any(angulo_60(*orden) for orden in ((a, b, c), (b, a, c), (c, a, b)))


caras = range(1, 7)
ternas = list(product(caras, repeat=3))
fallos = [t for t in ternas if not existe(t)]
rectos = [t for t in ternas if rectangulo(t)]
distintos = [t for t in rectos if len(set(t)) == 3]
angulos = [t for t in ternas if tiene_angulo_60(t)]
maximo = max(sp.Rational(b*c, a) for a, b, c in angulos)
p1 = 1 - sp.Rational(len(fallos), len(ternas))
p2 = sp.Rational(len(distintos), len(rectos))
V.clave([p1, p2, maximo])
V.igual(p1, sp.Rational(67, 72), "probabilidad de un triángulo",
        en=("solucion", "complemento"))
V.igual(p2, sp.Rational(4, 5), "probabilidad condicional entre rectángulos",
        en=("solucion", "el denominador cuenta"))
pesos = {1: sp.Rational(1, 2), 2: sp.Rational(1, 3), 3: sp.Rational(1, 6)}
pares_suma_cuatro = [(x, y) for x, y in product(pesos, repeat=2) if x+y == 4]
peso_condicion = sum(pesos[x]*pesos[y] for x, y in pares_suma_cuatro)
V.ok(pesos[2]**2/peso_condicion == sp.Rational(2, 5) !=
     sp.Rational(1, len(pares_suma_cuatro)),
     "contraejemplo: con un dado cargado, condicionar exige sumar probabilidades")
V.ok(angulo_60(3, 1, 4) and existe((3, 1, 4)),
     "la terna no equilátera es realizable", en=("solucion", "el triángulo se construye"))
V.ok(all(existe(t) for t in ternas if min(t) >= 2),
     "lado menor con cuadrado al menos dos", en=("solucion", r"$y\ge x$"))
V.ok(all(existe(t) for t in ternas if sorted(t)[0] == 1 and sorted(t)[1] >= 3),
     "lado menor uno y cuadrado intermedio al menos tres", en=("solucion", r"$y\ge3$"))
V.ok({tuple(sorted(t)) for t in fallos} == {(1, 1, 4), (1, 1, 5), (1, 1, 6), (1, 2, 6)},
     "clasificación exacta de los fallos", en=[
         ("solucion", "fallan $z="), ("solucion", "falla $z=")])
pares = [(x, y) for x, y in product(caras, repeat=2) if x+y in caras]
catetos_iguales = [(x, y) for x, y in pares if x == y]
V.ok(len(pares) == 15 and len(rectos) == 3*len(pares),
     "se identifica el cuadrado de la hipotenusa por la suma y la posición", en=[
         ("solucion", "Pitágoras y su recíproco"),
         ("solucion", r"$z-1$ soluciones ordenadas"),
     ])
V.ok(catetos_iguales == [(1, 1), (2, 2), (3, 3)],
     "pares de catetos iguales", en=[
         ("solucion", "se exige $2x"),
         ("respuestas:variacion", "la suma no debe superar"),
     ])
q, r = sp.symbols("q r", positive=True)
V.igual(q+r-2*sp.sqrt(q*r)*sp.cos(sp.pi/3), q+r-sp.sqrt(q*r),
        "término mixto para 60 grados", en=[
            ("solucion", "ley de cosenos"),
            ("respuestas:gemela", "ley de cosenos"),
        ])
productos = {(q0,r0) for q0,r0 in product(caras, repeat=2)
             if sp.sqrt(q0*r0).is_integer}
V.ok(productos == {(c,c) for c in caras} | {(1,4),(4,1)},
     "pares admisibles con producto cuadrado", en=[
         ("solucion", "debe ser entero"),
         ("solucion", "misma parte libre de cuadrados"),
     ])
V.igual(q+q-sp.sqrt(q*q), q, "si los adyacentes coinciden, el tercer lado coincide",
        en=("solucion", "caso equilátero"))
V.ok(max(a for a,b,c in angulos if a == b == c) == 6,
     "máximo del cociente en los equiláteros", en=("solucion", r"$bc/a=a\le6$"))
V.ok(maximo == 12 and (1, 3, 4) in angulos and
     all(tuple(sorted(t)) == (1,3,4) for t in angulos if len(set(t)) > 1),
     "máximo alcanzable y clasificación del caso no equilátero",
     en=("solucion", "el producto es fijo"))
V.ok(not existe((1,1,4)) and existe((1,1,3)),
     "contraejemplo a admitir la igualdad triangular")
V.ok(not angulo_60(3, 1, 1) and (1+1-3)**2 == 1,
     "contraejemplo a elevar al cuadrado sin conservar el signo")

caras_gemela = (1, 2, 7, 9)
gemela = list(product(caras_gemela, repeat=3))
fallos_gemela = Counter(tuple(sorted(t)) for t in gemela if not existe(t))
prob_tri = sp.Rational(len(gemela) - sum(fallos_gemela.values()), len(gemela))
V.ok(dict(fallos_gemela) == {(1, 1, 7): 3, (1, 1, 9): 3, (1, 2, 7): 6,
                            (1, 2, 9): 6, (2, 2, 9): 3}
     and sum(fallos_gemela.values()) == 21 and prob_tri == sp.Rational(43, 64),
     "gemela: familias excluidas, sus multiplicidades y probabilidad de existencia", en=[
         ("respuestas:gemela", "basta comparar"),
         ("respuestas:gemela", r"Con $y\geq7$"),
         ("respuestas:gemela", r"Para $(x,y)=(1,1)$"),
         ("respuestas:gemela", r"Para $(x,y)=(1,2)$"),
         ("respuestas:gemela", r"Para $(x,y)=(2,2)$"),
     ])
rectos_gemela = [t for t in gemela if rectangulo(t)]
pares_gemela = [(x, y) for x, y in product(caras_gemela, repeat=2) if x + y in caras_gemela]
prob_dist = sp.Rational(sum(len(set(t)) == 3 for t in rectos_gemela), len(rectos_gemela))
V.ok(pares_gemela == [(1, 1), (2, 7), (7, 2)]
     and len(rectos_gemela) == 3 * len(pares_gemela)
     and prob_dist == sp.Rational(2, 3),
     "gemela: rectángulos y condicionamiento", en=("respuestas:gemela", "las sumas presentes"))
V.ok({(x, y) for x, y in product(caras_gemela, repeat=2) if x != y and sp.sqrt(x*y).is_integer}
     == {(1, 9), (9, 1)}, "gemela: pares adyacentes distintos con producto cuadrado",
     en=("respuestas:gemela", "parte libre de cuadrados"))
cocientes = {(a, b, c): sp.Rational(b*c, a) for a, b, c in gemela
             if existe((a, b, c)) and tiene_angulo_60((a, b, c))}
equilateros = [valor for terna, valor in cocientes.items() if len(set(terna)) == 1]
no_equilateros = {terna: valor for terna, valor in cocientes.items() if len(set(terna)) > 1}
V.ok(max(equilateros) == 9 and len(equilateros) == len(caras_gemela),
     "gemela: los equiláteros son admisibles y su máximo es nueve",
     en=("respuestas:gemela", "el cociente coincide"))
max_gemela = max(cocientes.values())
V.ok(angulo_60(7, 1, 9) and len(no_equilateros) == 6
     and all(tuple(sorted(terna)) == (1, 7, 9) and valor == sp.Rational(63, terna[0]**2)
             for terna, valor in no_equilateros.items())
     and max_gemela == 63
     and {t for t, valor in cocientes.items() if valor == max_gemela} == {(1, 7, 9), (1, 9, 7)},
     "gemela: el ángulo y los cocientes se comprueban para los seis órdenes, con máximo en a=1",
     en=[("respuestas:gemela", "lados adyacentes de longitudes"),
         ("respuestas:gemela", "cualquier orden de las caras"),
         ("respuestas:gemela", "se supera el máximo equilátero")])
V.igual(sp.Rational(len(distintos), sum(len(set(t)) == 3 for t in ternas)),
        sp.Rational(3,10), "variación: probabilidad al invertir el condicionamiento")
interiores = [(x,y) for x,y in product(range(1,5), repeat=2) if x*x+y*y < 13]
V.ok(interiores == [(1,1),(1,2),(1,3),(2,1),(2,2),(3,1)],
     "transferencia: lista exacta de puntos estrictamente interiores", en=[
         ("respuestas:transferencia", "interior del círculo"),
         ("respuestas:transferencia", r"$y^2<12$"),
         ("respuestas:transferencia", r"$y^2<4$"),
     ])
figura = (carpeta / "figuras" / "angulo.tex").read_text(encoding="utf-8")
coordenadas = {}
for vertice, s, separador, t in re.findall(r"\\coordinate \(([ABC])\) at \(([\d.-]+)([,:])([\d.-]+)\);", figura):
    s, t = sp.Rational(s), sp.Rational(t)
    if separador == ":":
        angulo = sp.pi * s / 180
        coordenadas[vertice] = sp.Matrix([t*sp.cos(angulo), t*sp.sin(angulo)])
    else:
        coordenadas[vertice] = sp.Matrix([s, t])

arco = re.search(r"\(([\d.-]+),([\d.-]+)\) arc\[start angle=([\d.-]+),end angle=([\d.-]+),radius=([\d.]+)mm\]", figura)
rotulo = re.search(r"\\node\[[^]]+\] at \(([\d.]+):([\d.]+)\) \{\$(\d+)\^\\circ\$\}", figura)
lados = re.search(r"\\draw\[[^]]+\]\s+\(([ABC])\)"
                  r"\s*-- node\[[^]]+\] \{\$\\sqrt ([pqr])\$\} \(([ABC])\)"
                  r"\s*-- node\[[^]]+\] \{\$\\sqrt ([pqr])\$\} \(([ABC])\)"
                  r"\s*-- node\[[^]]+\] \{\$\\sqrt ([pqr])\$\} cycle;", figura)
escala = re.search(r"x=([\d.]+)mm,y=([\d.]+)mm", figura)
if V.ok(set(coordenadas) == {"A", "B", "C"} and arco and rotulo and lados and escala,
        "figura: el TikZ contiene los vértices, el arco, la escala y los rótulos"):
    A, B, C = (coordenadas[punto] for punto in "ABC")
    AB, AC, BC = B - A, C - A, C - B
    x, y, inicio, fin, radio = map(sp.Rational, arco.groups())
    posicion, _, grados = map(sp.Rational, rotulo.groups())
    escala_x, escala_y = map(sp.Rational, escala.groups())
    origen, q_tex, medio, p_tex, final, r_tex = lados.groups()
    V.ok((origen, q_tex, medio, p_tex, final, r_tex) == ("A", "q", "B", "p", "C", "r"),
         "figura: el rótulo q está en AB, p en BC y r en CA")
    V.ok(escala_x == escala_y > 0 and inicio == 0 and fin == grados == 60
         and posicion == (inicio + fin) / 2
         and sp.Matrix([x, y]) == A + sp.Matrix([radio / escala_x, 0])
         and AB[0] > 0 and AB[1] == 0 and AC[1] > 0,
         "figura: arco orientado desde AB, con centro en A, y rótulo de 60 grados en la bisectriz")
    V.igual(AB.dot(AC)/(AB.norm()*AC.norm()), sp.cos(grados*sp.pi/180),
            "figura: el ángulo medido coincide con el rótulo")
    V.igual(BC.dot(BC), AB.dot(AB) + AC.dot(AC) - 2*AB.norm()*AC.norm()*sp.cos(grados*sp.pi/180),
            "figura: el lado opuesto con rótulo raíz de p satisface la ley de cosenos")

def normalizar_enunciado(texto):
    texto = re.sub(r"\\Inciso\{([^}]*)\}", r"\1", texto)
    texto = re.sub(r"\\casilla\{\d+\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", "", texto)
    for marca in (r"\(", r"\)", r"\[", r"\]", "$", "<br>"):
        texto = texto.replace(marca, "")
    return re.sub(r"\s+", "", texto)


original, traduccion = (Path(__file__).parent / "enunciado.tex").read_text(
    encoding="utf-8").split(r"\end{EnunciadoOriginal}", 1)
original = original.split(r"\begin{EnunciadoOriginal}", 1)[1]
V.enunciado_difiere(r"las etiquetas de inciso se componen con \Inciso; se coteja el original completo")
V.ok(normalizar_enunciado(original) == normalizar_enunciado(V.fila["enunciado"]),
     "enunciado original idéntico al CSV, una vez normalizada su composición")

esperadas = ["1", "2", "3"]
V.ok(re.findall(r"\\casilla\{(\d+)\}", original) == esperadas and
     re.findall(r"\\cnum\{(\d+)\}", traduccion) == esperadas,
     "casillas correlativas en el original y en la traducción")


conteos = []
for coef in caras:
    reales = [coef**2-4*aa*cc for aa, cc in product(caras, repeat=2) if coef**2>=4*aa*cc]
    racionales = [delta for delta in reales if isqrt(delta)**2 == delta]
    conteos.append((len(reales), len(racionales), set(racionales)))
for (b0, fila), esperada in zip(enumerate(conteos, 1), [
    (0,0,set()), (1,1,{0}), (3,2,{1}), (8,5,{0,4}), (14,7,{1,9}), (17,5,{0,4,16}),
]):
    etiqueta = r"$b=1$" if b0 <= 2 else rf"$b={b0}$"
    V.ok(fila == esperada, f"filas de discriminantes para b={b0}",
         en=("respuestas:combinada", etiqueta))
V.ok(all((b0**2-4*a0*c0 >= 0) == (sp.Rational(b0**2,4) >= a0*c0) and
         (sp.sqrt(b0**2-4*a0*c0).is_Rational == (
             b0**2-4*a0*c0 >= 0 and isqrt(b0**2-4*a0*c0)**2 == b0**2-4*a0*c0))
         for a0,b0,c0 in ternas), "discriminante: clasificación real y racional",
     en=[("respuestas:combinada", "si y solo si"), ("respuestas:combinada", "siempre es positivo")])
total_real = sum(fila[0] for fila in conteos)
total_racional = sum(fila[1] for fila in conteos)
V.ok((sp.Rational(total_real,len(ternas)), sp.Rational(total_racional,total_real)) ==
     (sp.Rational(43,216), sp.Rational(20,43)), "ambas probabilidades con raíz doble incluida",
     en=[("respuestas:combinada", "conservan los casos")])

respuestas = (carpeta / "respuestas.tex").read_text(encoding="utf-8")
practica = (carpeta / "practica.tex").read_text(encoding="utf-8")
gemela_impresa = respuestas.split(r"\begin{SolucionPractica}{gemela}", 1)[1].split(
    r"\end{SolucionPractica}", 1)[0]
valor_impreso = re.findall(r"\\Valor\{(\d+)\}\{(\$.*?\$|\d+)\}", gemela_impresa)
valores_gemela = (prob_tri, prob_dist, max_gemela)
prob_interior = sp.Rational(len(interiores), 4**2)
V.ok([num for num, _ in valor_impreso] == ["1", "2", "3"]
     and all(V._coincide(valor, tex.strip("$")) for valor, (_, tex) in zip(valores_gemela, valor_impreso))
     and r"faces labeled $1,2,7,9$" in practica
     and r"maximum value of $bc/a$ is $\casilla{3}$" in practica
     and rf"\Respuesta{{\Valor{{1}}{{$\dfrac{{{prob_interior.p}}}{{{prob_interior.q}}}$}}}}" in respuestas,
     "se cotejan las caras, el cociente y las respuestas impresas de gemela y transferencia")

with (raiz / "datos" / "problemas.csv").open(encoding="utf-8-sig", newline="") as archivo:
    grupos = [grupo for fila in csv.DictReader(archivo) for grupo in fila["clave"].split(" | ")]
casillas = [valor for grupo in grupos
            for valor in (grupo.split(", ") if re.fullmatch(r"\d+(?:, \d+)+", grupo) else [grupo])]
V.ok(not any(V._coincide(valor, casilla) for valor in valores_gemela + (prob_interior,) for casilla in casillas),
     "gemela y transferencia: ninguna respuesta coincide con una casilla oficial")
V.igual(sp.sqrt(1) + sp.sqrt(1), sp.sqrt(4), "la terna (1,1,4) cae en la igualdad degenerada",
        en=("solucion", "igualdad: triángulo degenerado"))
V.fin()