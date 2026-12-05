"""Verificación exacta por enumeración de ternas y pares."""
import csv
import re
import sys
from collections import Counter
from itertools import product
from pathlib import Path

carpeta = Path(__file__).resolve().parent
raiz = carpeta.parents[2]
sys.path.insert(0, str(raiz / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

def contar(caras, divisor, diferencia):
    ternas = list(product(caras, repeat=3))
    xy = [(100*a + 10*b + c, 100*c + 10*b + a) for a, b, c in ternas]
    n = len(ternas)
    multiplos = [x for x, _ in xy if x % divisor == 0]
    return [
        sp.Rational(sum(a < b < c for a, b, c in ternas), n),
        min(multiplos),
        sp.Rational(len(multiplos), n),
        sp.Rational(sum(x == y for x, y in xy), n),
        sp.Rational(sum(x - y == diferencia for x, y in xy), n),
        max(x - y for x, y in xy),
    ]


caras = range(1, 7)
V.clave(contar(caras, 4, 198))
a, b, c = V.simbolos("a b c", integer=True)
X, Y = 100*a + 10*b + c, 100*c + 10*b + a
V.igual(X - Y, 99*(a - c), "cancelación de la decena", en=[
    ("solucion", "definición de los dos números"),
    ("solucion", "se cancela la contribución"),
    ("respuestas:gemela", "para la igualdad hay"),
])

pares_pares = [(b0, c0) for b0, c0 in product(caras, repeat=2)
               if b0 % 2 == 0 and (10*b0+c0) % 4 == 0]
pares_impares = [(b0, c0) for b0, c0 in product(caras, repeat=2)
                 if b0 % 2 == 1 and (10*b0+c0) % 4 == 0]
V.ok(pares_pares == [(2, 4), (4, 4), (6, 4)], "unidades con decena par",
     en=("solucion", r"$10b$ es múltiplo"))
V.ok(pares_impares == list(product((1, 3, 5), (2, 6))), "unidades con decena impar",
     en=("solucion", "deja residuo"))
diferencias = Counter(a0 - c0 for a0, c0 in product(caras, repeat=2))
V.ok(diferencias[0] == 6, "pares en la diagonal", en=("solucion", "una opción de"))
V.igual(sp.solve(99*(a-c)-198, a)[0], c+2, "ecuación de la diferencia",
        en=("solucion", "división entre"))
V.ok([c0 for c0 in caras if c0+2 in caras] == [1, 2, 3, 4],
     "pares con diferencia dos", en=("solucion", r"$a\le 6$"))
V.ok(max(diferencias) == 5 and 6-1 == 5, "cota alcanzable para la diferencia",
     en=("solucion", "extremos de los dos lanzamientos"))
V.ok(sp.Rational(1, 6) != contar(caras, 4, 198)[0],
     "contraejemplo al reparto en seis órdenes sin condicionar")

gemela = range(2, 10)
esperado = [sp.Rational(7, 64), 225, sp.Rational(1, 32), sp.Rational(1, 8),
            sp.Rational(5, 64), 693]
V.ok(contar(gemela, 25, 297) == esperado, "gemela: las seis casillas por enumeración", en=[
    ("respuestas:gemela", "la centena se puede elegir"),
    ("respuestas:gemela", "se alcanza con"),
])
V.ok([c0 for c0 in gemela if c0+3 in gemela] == [2, 3, 4, 5, 6],
     "gemela: unidades válidas con diferencia tres", en=("respuestas:gemela", r"$a=c+3"))
V.ok(all((99*d > 0) == (d > 0) and (99*d >= 297) == (d >= 3) for d in diferencias),
     "variación: se traducen los sucesos sobre X e Y a diferencias de caras",
     en=("respuestas:variacion", r"$X>Y$ equivale"))
prob_variacion = sp.Rational(sum(v for k, v in diferencias.items() if k >= 3),
                              sum(v for k, v in diferencias.items() if k > 0))
V.igual(prob_variacion, sp.Rational(2, 5), "variación: probabilidad condicional exacta")
sensores = list(product(range(7), repeat=2))
prob_sensores = sp.Rational(sum(abs(x-y) == 2 for x, y in sensores), len(sensores))
V.igual(prob_sensores, sp.Rational(10, 49), "transferencia: diferencia absoluta",
        en=("respuestas:transferencia", "favorables entre posibles"))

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

esperadas = [str(i) for i in range(1, 7)]
V.ok(re.findall(r"\\casilla\{(\d+)\}", original) == esperadas and
     re.findall(r"\\cnum\{(\d+)\}", traduccion) == esperadas,
     "casillas correlativas en el original y en la traducción")

cuatro = list(product(caras, repeat=4))
dos_seises = [t for t in cuatro if t.count(6) == 2]
V.igual(len(dos_seises), sp.binomial(4,2)*5**2, "posiciones para los seises",
        en=("respuestas:combinada", "dos posiciones para el seis y cinco"))
V.igual(sp.Rational(len(dos_seises), len(cuatro)), sp.Rational(25,216),
        "probabilidad de dos seises", en=("respuestas:combinada", "resultados ordenados"))


def decimal_4(t):
    return sum(cifra*10**i for i, cifra in enumerate(reversed(t)))


V.ok(all((decimal_4(t)%4 == 0) == (t[3] in ((4,) if t[2]%2 == 0 else (2,6)))
         for t in cuatro), "la divisibilidad depende de la terminación", en=[
    ("respuestas:combinada", "las dos primeras cifras"),
    ("respuestas:combinada", "el resto de"),
])
extremos = Counter(t[-2:] for t in dos_seises if decimal_4(t)%4 == 0)
V.ok({10*c0+d0: cantidad for (c0,d0), cantidad in extremos.items()} ==
     {12:1, 24:1, 32:1, 44:1, 52:1, 16:10, 36:10, 56:10, 64:10},
     "terminaciones y multiplicidades", en=[
         ("respuestas:combinada", "Sin seises sirven"),
         ("respuestas:combinada", "Con un seis sirven"),
         ("respuestas:combinada", "queda fuera"),
     ])
V.igual(sp.Rational(sum(extremos.values()), len(dos_seises)), sp.Rational(3,10),
        "probabilidad condicional por enumeración", en=[
    ("respuestas:combinada", "el denominador cuenta"),
])
V.ok({(b0,c0) for b0,c0 in product(gemela, repeat=2) if (10*b0+c0)%25 == 0}
     == {(2,5), (7,5)}, "gemela: terminaciones 25 y 75",
     en=("respuestas:gemela", "de las terminaciones posibles"))

respuestas = (carpeta / "respuestas.tex").read_text(encoding="utf-8")
practica = (carpeta / "practica.tex").read_text(encoding="utf-8")
numeradas = re.findall(r"\\Valor\{(\d+)\}\{(\$.*?\$|\d+)\}", respuestas)
V.ok([num for num, _ in numeradas] == ["1", "2", "3", "4", "5", "6", "1"]
     and all(V._coincide(valor, tex.strip("$"))
             for valor, (_, tex) in zip([*esperado, prob_sensores], numeradas))
     and r"in absolute value is \casilla{1}" in practica,
     "las seis casillas de la gemela y la casilla de la transferencia coinciden con la enumeración")
otras = re.findall(r"\$(\\dfrac\{\d+\}\{\d+\})\$", "\n".join(
    re.findall(r"\\Respuesta\{([^\n]+)\}", respuestas)[1::2]))
prob_combinada = (sp.Rational(len(dos_seises), len(cuatro)), sp.Rational(sum(extremos.values()), len(dos_seises)))
valores = (prob_variacion, *prob_combinada)
V.ok(len(otras) == len(valores) and all(V._coincide(valor, tex) for valor, tex in zip(valores, otras)),
     "las probabilidades impresas de la variación y la combinada coinciden con los recuentos")

with (raiz / "datos" / "problemas.csv").open(encoding="utf-8-sig", newline="") as archivo:
    grupos = [grupo for fila in csv.DictReader(archivo) for grupo in fila["clave"].split(" | ")]
casillas = [valor for grupo in grupos
            for valor in (grupo.split(", ") if re.fullmatch(r"\d+(?:, \d+)+", grupo) else [grupo])]
V.ok(not any(V._coincide(valor, casilla) for valor in [*esperado, prob_sensores, *valores] for casilla in casillas),
     "las respuestas impresas de las cuatro prácticas difieren de todas las casillas oficiales")
V.fin()
