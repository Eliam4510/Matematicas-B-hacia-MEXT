"""Contrasta la recurrencia, las respuestas impresas y las prácticas de B2019-2."""
import csv
import re
import sys
from pathlib import Path

raiz = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(raiz / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
m, n = sp.symbols("m n", real=True)
a, b, k = sp.symbols("a b k", integer=True, positive=True)


def tabla(filas, columnas, borde_columna):
    """Calcula la tabla por sumas, sin usar la fórmula cerrada."""
    t = {(1, j): sp.Integer(1) for j in range(1, columnas + 1)}
    for i in range(2, filas + 1):
        t[i, 1] = sp.Integer(borde_columna(i))
        for j in range(2, columnas + 1):
            t[i, j] = t[i-1, j] + t[i, j-1]
    return t


def coeficiente(i, j):
    return sp.binomial(i + j - 2, i - 1)


def comprobar(condicion, mensaje, fragmentos, archivo="solucion"):
    V.ok(condicion, mensaje, en=[(archivo, fragmento) for fragmento in fragmentos])


t = tabla(12, 14, lambda _: 1)
segundo = sp.expand_func(coeficiente(2, n))
tercero = sp.factor(sp.expand_func(coeficiente(3, n)))
incrementos = sp.combsimp(coeficiente(a + 1, b + 1) - coeficiente(a + 1, b) - coeficiente(a, b + 1))
V.ok(incrementos == 0 and coeficiente(a, 1) == coeficiente(1, b) == 1
     and all(valor == coeficiente(*ij) for ij, valor in t.items()),
     "la fórmula general verifica simbólicamente la recurrencia y los bordes; coincide con la tabla calculada por sumas")
comprobar(segundo.subs(n, k) - segundo.subs(n, k-1) == 1 and t[2, 1] == 1,
          "la segunda fila empieza en uno y tiene incremento unitario",
          [r"I(2,k)-I(2,k-1)", r"I(2,1)=1"])
comprobar(sp.summation(1, (k, 2, b)) + 1 == b and segundo == n,
          "sumar los incrementos da la fórmula de la segunda fila",
          [r"I(2,n)=1+(n-1)"])
comprobar(sp.simplify(tercero.subs(n, k) - tercero.subs(n, k-1) - k) == 0 and t[3, 1] == 1,
          "la tercera fila empieza en uno y su incremento es el índice de llegada",
          [r"I(3,k)-I(3,k-1)", r"I(3,1)=1"])
suma = sp.summation(k, (k, 1, b))
comprobar(sp.simplify(1 + sp.summation(k, (k, 2, b)) - suma) == 0
          and sp.simplify(suma - tercero.subs(n, b)) == 0,
          "sumar los incrementos de la tercera fila da n(n+1)/2, incluido el borde",
          [r"\Ini{I(3,n)}", r"\Sig{=\sum_{k=1}"])
comprobar(sp.simplify(coeficiente(k, 2) - coeficiente(k-1, 2) - 1) == 0
          and t[1, 2] == 1 and sp.expand_func(coeficiente(m, 2)) == m,
          "la segunda columna también empieza en uno y aumenta una unidad por fila",
          [r"I(k,2)-I(k-1,2)", r"I(1,2)=1", r"I(m,2)=1+(m-1)"])
comprobar(t[3, 3] == tercero.subs(n, 3) == 6
          and (t[3, 3], t[4, 2], t[4, 3], t[5, 2], t[5, 3]) == (6, 4, 10, 5, 15)
          and t[4, 3] == t[3, 3] + t[4, 2] and t[5, 3] == t[4, 3] + t[5, 2],
          "la tabla calculada por sumas verifica los bordes vecinos y todas las entradas usadas",
          [r"I(3,3)=\dfrac", r"I(4,3)=I(3,3)", r"I(4,3)=6+4", r"I(5,3)=I(4,3)", r"I(5,3)=10+5"])
comprobar(incrementos == 0 and coeficiente(1, b) == coeficiente(a, 1) == 1,
          "el cambio de origen lleva a un binomial que satisface los bordes y la recurrencia",
          [r"I(m,n)=\binom{m+n-2}"])
comprobar(sp.combsimp(coeficiente(a, b) - coeficiente(b, a)) == 0,
          "la simetría se obtiene al intercambiar el tipo de paso elegido",
          [r"I(m,n)=I(n,m)"])
comprobar(t[5, 3] == t[3, 5] == 15,
          "la tercera fila del inciso (1) comprueba por simetría la entrada del inciso (2)",
          ["I(5,3)=I(3,5)=15"])
comprobar(t[5, 3] == coeficiente(5, 3) == sp.binomial(6, 2) == 15,
          "el coeficiente binomial y las sumas dan la misma entrada",
          [r"I(5,3)=\binom{6}"])
V.ok(sp.binomial(8, 5) == 56 != t[5, 3] and sp.binomial(3, 2) == 3 != t[2, 1],
     "el error de contar índices como pasos da 56 y falla en el borde")
V.clave([segundo, tercero, t[5, 3]])

cuarto = sp.factor(sp.expand_func(coeficiente(4, n)))
quinto = sp.factor(sp.expand_func(coeficiente(5, n)))
for fila, expresion, anterior in ((4, cuarto, tercero), (5, quinto, cuarto)):
    prueba = b + 1  # Las diferencias se aplican a partir de la segunda columna.
    borde = sp.binomial(fila - 1, fila - 1)
    comprobar(sp.simplify(expresion.subs(n, prueba) - expresion.subs(n, prueba - 1)
                          - anterior.subs(n, prueba)) == 0
              and expresion.subs(n, 1) == borde == t[fila, 1]
              and all(expresion.subs(n, j) == t[fila, j] for j in range(1, 15)),
              f"la fila {fila} se obtiene al sumar las diferencias que dicta la fila anterior",
              [fr"J({fila},k)-J({fila},k-1)", fr"\Ini{{J({fila},n)}}"], "respuestas:gemela")
comprobar(cuarto.subs(n, 6) == t[4, 6] == t[6, 4] == 56
          and quinto.subs(n, 5) == t[5, 5] == 70
          and t[6, 4] + t[5, 5] == t[6, 5] == coeficiente(6, 5) == 126,
          "las dos fórmulas, la simetría y la última suma dan la entrada aislada",
          ["J(6,4)=J(4,6)=56", "J(5,5)=70", "J(6,5)=J(6,4)+J(5,5)=56+70=126"],
          "respuestas:gemela")

s = tabla(9, 8, lambda i: i)
comprobar(sp.expand_func(coeficiente(m, 2)) == m and t[1, 2] == 1
          and sp.simplify(coeficiente(k, 2) - coeficiente(k-1, 2) - 1) == 0
          and coeficiente(1, b + 1) == 1,
          "los dos bordes de la tabla trasladada coinciden con los de A",
          [r"J(m,2)-J(m-1,2)", r"J(1,2)=1", r"J(1,n+1)=1"], "respuestas:variacion")
comprobar(incrementos == 0 and all(valor == t[i, j+1] for (i, j), valor in s.items()),
          "el traslado conserva la recurrencia y la tabla calculada con los nuevos bordes",
          [r"A(m,n)=J(m,n+1)"], "respuestas:variacion")
comprobar(s[7, 5] == t[7, 6] == sp.binomial(11, 6) == sp.binomial(11, 5) == 462,
          "la variación se confirma recalculando la tabla desde los bordes modificados",
          [r"A(7,5)=J(7,6)", r"\binom{11}{6}=\binom{11}{5}"], "respuestas:variacion")

arreglos = {tuple(vector) for vector in sp.utilities.iterables.multiset_permutations([0]*4 + [1]*7)}
negra = sum(vector[-1] == 0 for vector in arreglos)
blanca = sum(vector[-1] == 1 for vector in arreglos)
comprobar(len(arreglos) == negra + blanca
          and negra == sp.binomial(10, 3) and blanca == sp.binomial(10, 4),
          "el último color divide los arreglos enumerados en dos grupos que verifican la recurrencia",
          [r"H(b,w)=H(b-1,w)"], "respuestas:transferencia")
comprobar(coeficiente(1, b+1) == coeficiente(a+1, 1) == 1,
          "con un solo color solo hay un arreglo",
          [r"H(b,0)=H(0,w)=1"], "respuestas:transferencia")
comprobar(len(arreglos) == sp.binomial(11, 4) == sp.Rational(11*10*9*8, 4*3*2*1) == 330,
          "el conteo exhaustivo de arreglos confirma el binomial de la transferencia",
          [r"H(4,7)=\binom", r"\M{\binom{11}{4}"], "respuestas:transferencia")


respuestas = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
practica = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
gemela = re.search(r"\\begin\{SolucionPractica\}\{gemela\}(.*?)\\end\{SolucionPractica\}",
                   respuestas, re.S)[1]
casillas_gemela = re.findall(r"\\Valor\{(\d+)\}\{(\$.*?\$|\d+)\}", gemela)
valores_gemela = (cuarto, quinto, t[6, 5])
V.ok([numero for numero, _ in casillas_gemela] == ["1", "2", "3"]
     and all(V._coincide(valor, tex.strip("$")) for valor, (_, tex) in zip(valores_gemela, casillas_gemela))
     and r"$J(4,n)=\casilla{1}$ \quad $J(5,n)=\casilla{2}$" in practica
     and r"$J(6,5)=\casilla{3}$" in practica
     and rf"\Respuesta{{$A(7,5)={s[7, 5]}$.}}" in respuestas
     and rf"\Respuesta{{\Valor{{1}}{{{len(arreglos)}}}}}" in respuestas,
     "las casillas de la gemela y las respuestas impresas de las prácticas fijas coinciden con los cálculos")

with (raiz / "datos" / "problemas.csv").open(encoding="utf-8-sig", newline="") as archivo:
    problemas = {fila["id"]: fila for fila in csv.DictReader(archivo)}
casillas_oficiales = [casilla for fila in problemas.values() for casilla in fila["clave"].split(" | ")]
casillas_oficiales.extend(
    valor.strip() for grupo in tuple(casillas_oficiales)
    if re.fullmatch(r"-?\d+(?:,\s*-?\d+)+", grupo.strip())
    for valor in grupo.split(",")
)

red = (raiz / "contenido" / "oficiales" / "B2016-1-5" / "figuras" / "red.tex").read_text(encoding="utf-8")
aristas = re.findall(r"\\draw[^\n]* \((\w)\)--\((\w)\);", red)
columnas = {v: int(x) for v, x in re.findall(r"\\coordinate \((\w)\) at \((\d),-?\d\);", red)}
llegadas = {"L": sp.Integer(1)}
for vertice in sorted(columnas.keys() - {"L"}, key=columnas.get):
    llegadas[vertice] = sum(llegadas[u] for u, v in aristas if v == vertice)
V.ok(all(columnas[v] == columnas[u]+1 for u, v in aristas)
     and columnas["R"] - columnas["L"] == 6
     and V._coincide(llegadas["R"], problemas["B2016-1-5"]["clave"]),
     "la remisión a B2016-1-5 aplica la partición por la última arista y recupera su clave")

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

def evita(ruta, obstaculo):
    x = y = 0
    for paso in ruta:
        x += paso == "E"
        y += paso == "N"
        if (x, y) == obstaculo:
            return False
    return True


puertas = (1, 3)
obstaculo = (2, 2)
control = (4, 5)
meta = (7, 9)
llegadas = {(0, y): 1 for y in range(control[1] + 1)}
for x in range(1, control[0] + 1):
    for y in range(control[1] + 1):
        desde_oeste = int(y in puertas) if x == 1 else llegadas[x - 1, y]
        llegadas[x, y] = 0 if (x, y) == obstaculo else desde_oeste + llegadas.get((x, y - 1), 0)

com = "respuestas:combinada"
comprobar(tuple(llegadas[1, y] - llegadas.get((1, y - 1), 0) for y in range(control[1] + 1))
          == (0, 1, 0, 1, 0, 0)
          and llegadas[obstaculo] == 0
          and all(llegadas[x, 0] == 0 for x in range(1, control[0] + 1)),
          "las entradas de la izquierda, el borde inferior y el punto prohibido se fijan antes de sumar",
          [r"En $x=1$ se recibe", r"$T(x,0)=0$"], com)
comprobar(all(llegadas[x, y] == llegadas[x - 1, y] + llegadas[x, y - 1]
              for x in range(2, control[0] + 1) for y in range(1, control[1] + 1)
              if (x, y) != obstaculo),
          "fuera del punto prohibido, las dos vecinas aportan todas las llegadas interiores",
          [r"$T(x,y)=T(x-1,y)+T(x,y-1)$"], com)
for x, esperada in enumerate(((0, 1, 1, 2, 2, 2), (0, 1, 0, 2, 4, 6),
                              (0, 1, 1, 3, 7, 13), (0, 1, 2, 5, 12, 25)), 1):
    por_ordenes = tuple(
        sum(ruta.index("E") in puertas and evita(ruta, obstaculo)
            for ruta in sp.utilities.iterables.multiset_permutations("E" * x + "N" * y))
        for y in range(control[1] + 1)
    )
    fila_impresa = ",".join(map(str, esperada))
    comprobar(tuple(llegadas[x, y] for y in range(control[1] + 1)) == por_ordenes == esperada,
              f"la enumeración independiente confirma la columna {x} de Pascal",
              [f"Columna $x={x}$, de abajo arriba, ${fila_impresa}$"], com)

este, norte = (fin - paso for fin, paso in zip(meta, control))
marcados = 2
tipos = "N" * norte + "M" * marcados + "E" * (este - marcados)
ordenes_finales = list(sp.utilities.iterables.multiset_permutations(tipos))
por_permutaciones = sp.factorial(este + norte) / (
    sp.factorial(norte) * sp.factorial(marcados) * sp.factorial(este - marcados)
)
comprobar(len(ordenes_finales) == por_permutaciones == 105 and r"\VerHerramienta{CMB.PERM}" in respuestas,
          "el tramo final enumera 105 órdenes con cuatro pasos al norte y dos marcas iguales",
          [r"\dfrac{7!}{4!\,2!\,1!}=105"], com)

total = llegadas[control] * por_permutaciones
comprobar(r"Se va de $(0,0)$ a $(7,9)$" in practica
          and r"de $(0,1)$ o de $(0,3)$" in practica
          and r"pasar por $(4,5)$ y no puede visitar $(2,2)$" in practica
          and "se marcan exactamente dos pasos al este" in practica
          and llegadas[control] == 25 and total == 2625
          and rf"\Respuesta{{(1) ${llegadas[control]}$ tramos iniciales. (2) ${total}$ rutas con sus marcas.}}"
              in respuestas,
          "la combinada encadena la tabla y los órdenes marcados y los resultados coinciden con lo impreso",
          [r"$25\cdot105=2625$"], com)

for nombre, valores in (("gemela", valores_gemela), ("variación", (s[7, 5],)),
                         ("transferencia", (len(arreglos),)), ("combinada", (llegadas[control], total))):
    V.ok(not any(V._coincide(valor, casilla) for valor in valores for casilla in casillas_oficiales),
         f"las respuestas de la {nombre} difieren de todas las casillas oficiales")
V.fin()
