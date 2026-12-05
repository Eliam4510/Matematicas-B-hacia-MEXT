import csv
import re
import sys
from itertools import product
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)


def probar(archivo, condicion, mensaje, *fragmentos):
    V.ok(condicion, mensaje, en=[(archivo, f) for f in fragmentos])


V.enunciado_difiere("el nombre digital de la imagen en el CSV contiene cifras ajenas al texto en papel")
enunciado = (CARPETA / "enunciado.tex").read_text(encoding="utf8")
original = enunciado.split(r"\begin{EnunciadoOriginal}")[1].split(r"\end{EnunciadoOriginal}")[0]


def normalizar(cuerpo):
    cuerpo = re.sub(r"\\Inciso\{[^}]+\}|\\casilla\{\d\}|\\Figura\{[^}]+\}", "", cuerpo)
    cuerpo = re.sub(r"\\boxed\{(?:[^{}]|\{[^{}]*\})*\}|<img[^>]*>|<br>", "", cuerpo)
    return re.sub(r"\\[()]|\$|\s", "", cuerpo)


V.ok(normalizar(original) == normalizar(V.fila["enunciado"])
     and re.findall(r"\\casilla\{(\d)\}", original) == ["1"]
     and re.findall(r"\\cnum\{(\d)\}", enunciado) == ["1"],
     "el texto, las fórmulas y la casilla del enunciado coinciden con el CSV")


def leer_figura(nombre):
    texto = (CARPETA / "figuras" / (nombre + ".tex")).read_text(encoding="utf8")
    coords = {v: (int(x),int(y)) for v,x,y in re.findall(r"\\coordinate \((\w)\) at \((\d),(-?\d)\);", texto)}
    aristas = re.findall(r"\\draw[^\n]* \((\w)\)--\((\w)\);", texto)
    assert len(set(coords.values())) == len(coords) and set(sum(aristas, ())) <= set(coords)
    return coords, aristas


def operador(coords, aristas, dirigido=False):
    vertices = list(coords)
    M = sp.zeros(len(coords))
    for origen, destino in aristas:
        i,j = vertices.index(origen), vertices.index(destino)
        M[j,i] = 1
        if not dirigido:
            M[i,j] = 1
    return M


def recuento(coords, aristas, inicio, longitud, dirigido=False):
    vertices = list(coords)
    operador_ = operador(coords,aristas,dirigido)
    vector = sp.eye(len(coords))[:, vertices.index(inicio)]
    return dict(zip(vertices, operador_**longitud * vector))


def por_columnas(coords, aristas):
    return {v: recuento(coords,aristas,"L",x,True)[v] for v,(x,y) in coords.items()}


coords, aristas = leer_figura("red")
original = {frozenset(e) for e in ["LA","LB","AC","AD","BC","BD","BE","CG","DF","EG","FH","FJ",
                                  "GI","HK","IK","IM","JK","JM","KR","MR"]}
V.ok({frozenset(e) for e in aristas} == original
     and coords == dict(zip("LABCDEFGHIJKMR", [(0,0),(1,1),(1,0),(2,1),(2,0),(2,-1),(3,1),
                                             (3,0),(4,2),(4,1),(4,0),(5,1),(5,0),(6,1)]))
     and leer_figura("rotulada") == (coords,aristas),
     "transcripción de la figura oficial: veinte aristas, los mismos vértices y cruces, y rótulos consistentes")
V.ok(all(coords[j][0]-coords[i][0] == 1 for i,j in aristas)
     and coords["R"][0]-coords["L"][0] == 6,
     "cada arista une columnas consecutivas y seis pasos no permiten retroceder")
n = por_columnas(coords,aristas)
total = recuento(coords,aristas,"L",6)["R"]
V.clave([total])
probar("solucion", n == dict(zip("LABCDEFGHIJKMR", [1,1,1,2,2,1,2,3,2,3,2,7,5,12])) and n["R"]==total,
       "potencia de la matriz: recuento en cada vértice, confirmado en la red no dirigida",
       r"n_{\mathrm L}=1", r"n_{\mathrm C}=n_{\mathrm D}", r"n_{\mathrm E}=n_{\mathrm B}",
       r"n_{\mathrm F}=n_{\mathrm D}", r"n_{\mathrm G}=n_{\mathrm C}", r"n_{\mathrm H}=n_{\mathrm J}",
       r"n_{\mathrm I}=n_{\mathrm G}", r"n_{\mathrm K}=2+3+2", r"n_{\mathrm M}=3+2", r"n_{\mathrm R}=7+5")
suffix = recuento(coords,[(j,i) for i,j in aristas],"R",3,True)
probar("solucion", suffix["F"]==3 and suffix["G"]==2
       and n["F"]*suffix["F"]+n["G"]*suffix["G"]==total==12,
       "recuento inverso: seis recorridos por F y seis por G",
       "Desde F hay", "Desde G hay", "$2\\cdot3+3\\cdot2=12$")
probar("solucion", [u for u,v in aristas if v=="C"]==["A","B"] and coords["A"]==(1,1) and coords["D"]==(2,0)
       and coords["B"]==(1,0) and coords["C"]==(2,1) and (sp.Rational(3,2),sp.Rational(1,2)) not in coords.values(),
       "AD y BC se cruzan sin vértice: cambiar de arista añadiría una falsa llegada",
       r"$n_{\mathrm C}=2+1=3$")

practica = (CARPETA / "practica.tex").read_text(encoding="utf-8")
respuestas = (CARPETA / "respuestas.tex").read_text(encoding="utf-8")
gem_coords, gem_aristas = leer_figura("gemela")
g = por_columnas(gem_coords, gem_aristas)
gem = recuento(gem_coords, gem_aristas, "L", 6)["R"]
probar("respuestas:gemela", g == dict(zip("LABCDEFGHIJR", [1, 1, 1, 2, 2, 2, 4, 4, 6, 10, 4, 14]))
       and g["R"] == gem == 14
       and all(gem_coords[j][0] - gem_coords[i][0] == 1 for i, j in gem_aristas)
       and rf"\Respuesta{{\Valor{{1}}{{{gem}}}}}" in respuestas,
       "gemela: la figura da los recuentos impresos y cada recorrido avanza sin repetir vértices",
       r"n_{\mathrm A}=n_{\mathrm B}", r"n_{\mathrm C}=n_{\mathrm D}", r"n_{\mathrm E}=2",
       r"n_{\mathrm G}=4", r"n_{\mathrm I}=4+6", r"n_{\mathrm R}=10+4")
invertidas = [(j, i) for i, j in aristas]
nuevas = [("C", "D"), ("F", "G")]
var = recuento(coords, [*aristas, *nuevas], "L", 7)["R"]
futuros = {v: recuento(coords, invertidas, "R", 6 - x, True)[v] for v, (x, _) in coords.items()}
sentidos = [("C", "D"), ("D", "C"), ("F", "G"), ("G", "F")]
parciales = [n[u] * futuros[v] for u, v in sentidos]
probar("respuestas:variacion", "una que una C con D y otra que una F con G" in practica
       and all(coords[u][0] == coords[v][0] for u, v in nuevas)
       and [(n[u], futuros[v]) for u, v in sentidos] == [(2, 3), (2, 2), (2, 2), (3, 3)]
       and parciales == [6, 4, 4, 9] and sum(parciales) == var == 23
       and rf"\Respuesta{{{var} recorridos.}}" in respuestas,
       "variación: la matriz confirma la suma de los cuatro sentidos de las aristas nuevas",
       "$6-1=5$", "Seis avances y un solo paso", r"$n_{\mathrm C}=n_{\mathrm D}=2$",
       r"$s_{\mathrm C}=s_{\mathrm G}=2$", r"$s_{\mathrm D}=s_{\mathrm F}=3$", r"$2\cdot3=6$",
       r"por DC, $2\cdot2=4$", r"Por FG, $2\cdot2=4$", r"$3\cdot3=9$", "$6+4+4+9=23$")
celdas = {(i,j) for i in range(5) for j in range(4)} - {(2,1)}
cuentas = {(0,0):1}
for i,j in sorted(celdas):
    if (i,j) != (0,0):
        cuentas[i,j] = cuentas.get((i-1,j),0)+cuentas.get((i,j-1),0)
probar("respuestas:transferencia", sp.binomial(7,3)==35 and sp.binomial(3,1)==3
       and sp.binomial(4,2)==6 and cuentas[4,3]==35-3*6==17
       and rf"\Respuesta{{\Valor{{1}}{{{cuentas[4,3]}}}}}" in respuestas,
       "transferencia: resta de rutas prohibidas y confirmación por recuento de cuadrícula",
       r"\binom73=35", r"\binom31=3", r"\binom42=6", r"$3\cdot6=18$", "$35-18=17$")
with (RAIZ/"datos/problemas.csv").open(encoding="utf-8-sig") as archivo:
    claves = [fila["clave"].split(" | ") for fila in csv.DictReader(archivo)]
casillas = [casilla for clave in claves for casilla in clave]
casillas.extend(
    valor.strip() for grupo in tuple(casillas)
    if re.fullmatch(r"-?\d+(?:,\s*-?\d+)+", grupo.strip())
    for valor in grupo.split(",")
)
for nombre, valor in (("gemela", gem), ("variación", var), ("transferencia", cuentas[4, 3])):
    V.ok(not any(V._coincide(valor, casilla) for casilla in casillas),
         f"la respuesta numérica de la {nombre} difiere de todas las casillas oficiales")
# Las rutas simples se enumeran por coordenadas.
prisma = list(product((0, 1), (0, 2), (0, 3)))
inicio, destino = prisma[0], prisma[-1]
vecindad = {
    p: [(q, next(j for j in range(3) if p[j] != q[j]))
        for q in prisma if sum(x != y for x, y in zip(p, q)) == 1]
    for p in prisma
}


def rutas_prisma(camino, direcciones):
    if camino[-1] == destino:
        yield camino, direcciones
        return
    for siguiente, eje in vecindad[camino[-1]]:
        if siguiente not in camino:
            yield from rutas_prisma((*camino, siguiente), (*direcciones, eje))


rutas = list(rutas_prisma((inicio,), ()))
metricas = {
    dirs: sum(sum(abs(u - v) for u, v in zip(p, q)) for p, q in zip(camino, camino[1:]))
    for camino, dirs in rutas
}
largas = {dirs for dirs, distancia in metricas.items() if distancia == 12}
perfiles = {tuple(dirs.count(j) for j in range(3)) for dirs in largas}
com = "respuestas:combinada"
probar(com, all(len(dirs) <= 7 and all(dirs.count(j) % 2 == 1 for j in range(3)) for dirs in metricas)
       and all(distancia == sum((j + 1) * dirs.count(j) for j in range(3))
               for dirs, distancia in metricas.items()),
       "toda ruta enumera a lo sumo siete aristas y tiene número impar de pasos en cada dirección",
       r"$2a+1$, $2b+1$ y $2c+1$", r"$a+b+c\leq 2$", r"$a+2b+3c=3$")
probar(com, perfiles == {(1, 1, 3), (3, 3, 1)},
       "los únicos perfiles a distancia doce coinciden con las dos soluciones diofánticas",
       r"$(a,b,c)=(0,0,1)$ o $(1,1,0)$")
probar(com, {dirs for dirs in largas if len(dirs) == 5} == {(2, 0, 2, 1, 2), (2, 1, 2, 0, 2)},
       "las aristas de longitud tres están separadas por una de cada otra dirección",
       "Con cinco aristas")
probar(com, {dirs for dirs in largas if len(dirs) == 7} == {(0, 1, 0, 2, 1, 0, 1), (1, 0, 1, 2, 0, 1, 0)},
       "las dos rutas de siete aristas alternan longitudes uno y dos en cada cara",
       "Con siete aristas", "En cada cara se alternan")
respuesta_combinada = respuestas.split(r"\begin{SolucionPractica}{combinada}", 1)[1].split(
    r"\end{SolucionPractica}", 1)[0]
respuesta_impresa = re.search(r"\\Respuesta\{([^\n]+)\}", respuesta_combinada)[1]
longitudes_impresas = re.findall(r"\$\(([\d,]+)\)\$", respuesta_impresa)
longitudes_calculadas = {",".join(str(eje + 1) for eje in dirs) for dirs in largas}
V.ok(len(longitudes_impresas) == len(largas) and set(longitudes_impresas) == longitudes_calculadas
     and all(not V._coincide(f"({ruta})", casilla) for ruta in longitudes_calculadas for casilla in casillas),
     "la combinada imprime todas las secuencias enumeradas y ninguna coincide con una casilla oficial")

inv = "respuestas:inversa"
intermedios = [v for v in coords if v not in ("L", "R")]
sobreviven = {
    v: recuento(coords, [(i, j) for i, j in aristas if v not in (i, j)], "L", 6)["R"]
    for v in intermedios
}
probar(inv, all(sobreviven[v] == total - n[v] * futuros[v] for v in intermedios)
       and {v for v in intermedios if sobreviven[v] == 8} == {"C", "J"},
       "retirar las aristas de cada vértice confirma el producto y las dos eliminaciones",
       r"$12-8=4$", r"$n_Vs_V=4$")
for grupo, valores in zip(("A B", "C D E", "F G", "H I J", "K M"),
                          ((5, 7), (4, 6, 2), (6, 6), (2, 6, 4), (7, 5))):
    probar(inv, tuple(n[v] * futuros[v] for v in grupo.split()) == valores,
           f"rutas suprimidas en los vértices {grupo}",
           f"Vértices {grupo.replace(' ', ', ')}")
vertice_impreso = re.search(r"\\Respuesta\{([A-Z]) y ([A-Z])\.\}", respuestas)
eliminaciones = {v for v in intermedios if sobreviven[v] == 8}
V.ok(vertice_impreso and set(vertice_impreso.groups()) == eliminaciones
     and not any(V._coincide(frozenset(eliminaciones), casilla) for casilla in casillas),
     "la inversa imprime ambos vértices y el conjunto difiere de las casillas oficiales")
V.fin()
