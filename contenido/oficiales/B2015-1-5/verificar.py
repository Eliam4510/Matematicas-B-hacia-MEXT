from itertools import permutations
from collections import Counter
import csv
import re
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)


def probar(archivo, condicion, mensaje, *fragmentos):
    V.ok(condicion, mensaje, en=[(archivo, f) for f in fragmentos])


def cifras(n):
    return tuple(map(int,str(n)))


def operaciones(disponibles, longitud, diferencia):
    validas = []
    for d in permutations(disponibles,longitud):
        if d[0]==0:
            continue
        s = sp.Integer("".join(map(str,d)))
        m = s+diferencia
        if sorted(cifras(m)+d) == list(disponibles):
            validas.append((m,s))
    return validas


def construir(pares, inicial):
    p = list(reversed(pares))
    return (sp.Integer(str(inicial)+"".join(str(m) for _,m in p)),
            sp.Integer("".join(str(s) for s,_ in p)))


digitos = tuple(range(1,10))
parejas = ((2,3),(4,5),(6,7),(8,9))
clave = operaciones(digitos,4,11111)
V.clave([len(clave)])
probar("solucion", divmod(9+1,10)==(1,0) and all(divmod(k+1,10)[0]==0 for k in range(1,9))
       and set(clave)=={construir(p,1) for p in permutations(parejas)}
       and all(m==s+11111 and cifras(m)[0]==1 for m,s in clave)
       and len(clave)==sp.factorial(4)==24,
       "el primer acarreo produce cero; los cuatro pares disjuntos generan todas las restas",
       "$M=S+11111$", "su cifra de S es $9$", "$9+1=10$", "primera cifra de M es $1$",
       "$(d,d+1)$", "$(2,3)$, $(4,5)$", "$4!=4")
d = sp.Integer(11111)
car = sp.symbols("k", integer=True, nonnegative=True)
s, m = sp.symbols("s m")
ecuacion = sp.solve([m-s-sum(cifras(d))+9*car, m+s-sum(digitos)], (m,s))
probar("solucion", sp.expand(2*ecuacion[m])==50-9*car and sum(digitos)==45
       and {k for k in range(5) if (50-9*k)%2==0}=={0,2,4}
       and all(2*sum(cifras(m))==50 for m,s in clave),
       "conservación de cifra total: la paridad descarta acarreos impares",
       r"\sigma(M)=\sigma(S)", r"\sigma(M)+\sigma(S)=45", r"2\sigma(M)=50-9k", "$k$ es par")
V.ok(2**4*sp.factorial(4)==384 and all((m-s)%10==1 for m,s in clave) and (2-3)%10!=1,
     "trampa: invertir el par de unidades rompe la diferencia", en=("solucion", "$2^4\\cdot4!=384$"))

digitos_gemela = tuple(range(9))
restas_gemela = operaciones(digitos_gemela, 4, 81111)
gemela = [(m, s) for m, s in restas_gemela if cifras(s)[-1] > cifras(s)[-2]]
pares_gemela = ((0, 1), (2, 3), (4, 5), (6, 7))
ordenes_gemela = [p for p in permutations(pares_gemela) if p[-1][0] != 0]
gem = "respuestas:gemela"
probar(gem, cifras(81111) == (8, 1, 1, 1, 1)
       and max(digitos_gemela) + 1 == 9
       and all(cifras(m)[0] == 8 and m - s == 81111 for m, s in restas_gemela),
       "ninguna columna de las sumas puede generar acarreo y la primera cifra queda fija",
       "$M=S+81111$", "$8+1=9$", "La primera cifra de M es $8$")
probar(gem, set(restas_gemela) == {construir(p, 8) for p in ordenes_gemela}
       and len(restas_gemela) == 3 * sp.factorial(3) == 18,
       "las cuatro parejas forzadas reproducen todas las restas sin cero inicial",
       "$(0,1)$, $(2,3)$", r"$3\cdot3!=18$")
intercambiadas = {construir((p[1], p[0], *p[2:]), 8)
                  for p in ordenes_gemela if p[0][0] > p[1][0]}
probar(gem, intercambiadas == set(restas_gemela) - set(gemela)
       and len(intercambiadas) == len(gemela) == len(restas_gemela) // 2 == 9,
       "intercambiar las dos columnas finales empareja las nueve restas admitidas y las nueve restantes",
       "Al intercambiar los pares", "$18/2=9$")

variacion = operaciones(tuple(range(10)),5,11111)
pares_var = [(0,1),*parejas]
esperadas_var = {
    (sp.Integer("".join(str(m) for _,m in p)),sp.Integer("".join(str(s) for s,_ in p)))
    for p in permutations(pares_var) if p[0][0]!=0
}
probar("respuestas:variacion", divmod(9+1,10)==divmod(8+1+1,10)==(1,0)
       and {v for v in range(10) if (v+1+1)//10}=={8,9}
       and all(sum(cifras(m))-sum(cifras(s))==5 for m,s in variacion)
       and all((50-9*k)%2==0 for k in [0,2,4])
       and all((50-9*k)%2!=0 for k in [1,3,5])
       and set(variacion)==esperadas_var and len(variacion)==4*sp.factorial(4)==96,
       "variación: el cero impide un segundo acarreo, la paridad excluye uno y la primera posición queda restringida",
       "Un primer acarreo", "En la columna siguiente", "Por tanto habría exactamente", r"$2\sigma(M)=45+5",
       "Así, $k$ es par", "$(0,1)$, $(2,3)$", r"$4\cdot4!=96$")
probar("respuestas:variacion", sum(range(10)) == 45 and sum(cifras(11111)) == 5
       and all(sum(cifras(m)) + sum(cifras(s)) == 45 for m, s in variacion),
       "las cifras de los dos números forman una permutación y la diferencia aporta cinco",
       r"\sigma(M)+\sigma(S)=45", r"\sigma(M)=\sigma(S)+5-9k")
tiles = tuple(range(1,13))


def parejas_consecutivas(libres):
    if not libres:
        return [()]
    return [((libres[0],y),)+p for y in libres[1:] if abs(y-libres[0])==1
            for p in parejas_consecutivas(tuple(z for z in libres if z not in (libres[0],y)))]


probar("respuestas:transferencia", parejas_consecutivas(tiles)==[tuple(zip(tiles[::2],tiles[1::2]))]
       and sp.factorial(6)==720, "transferencia: único emparejamiento y 720 órdenes",
       "$(1,2)$ es obligatorio", "$(3,4)$, $(5,6)$", "$(9,10)$ y $(11,12)$", "$6!=720$")
com = "respuestas:combinada"
cifras_com = tuple(range(6))
enteros_com = [(p, int("".join(map(str, p)))) for p in permutations(cifras_com, 5) if p[0] != 0]
multiplos_6 = [(p, n) for p, n in enteros_com if n % 6 == 0]
multiplos = len(multiplos_6)


def fuera(p):
    sobrante, = set(cifras_com) - set(p)
    return sobrante


def caso(d):
    return [(p, n) for p, n in multiplos_6 if fuera(p) == d]


enunciado_com = (CARPETA / "practica.tex").read_text(encoding="utf-8").split(r"\Combinada")[1].split(r"\Intencion")[0]
V.ok(all(t in enunciado_com for t in ("cinco cifras distintas", "$0$, $1$, $2$, $3$, $4$ y $5$", "múltiplos de $6$"))
     and len(enteros_com) == 5 * 5 * 4 * 3 * 2 == 600,
     "el enunciado describe lo que se enumera: números de cinco cifras distintas tomadas de 0 a 5, sin cero inicial")
probar(com, sum(cifras_com) == 15 == 3 * 5
       and all(fuera(p) == 15 - sum(p) for p, _ in enteros_com),
       "la cifra que queda fuera es 15 menos la suma de las cinco cifras usadas",
       r"$0+1+2+3+4+5=15=3\cdot5$", "suman $15-d$")
probar(com, {d for d in cifras_com if (15 - d) % 3 == 0} == {0, 3}
       and all(n % 3 == (15 - fuera(p)) % 3 for p, n in enteros_com)
       and all((n % 3 == 0) == (fuera(p) in (0, 3)) for p, n in enteros_com),
       "un número es múltiplo de 3 exactamente cuando la cifra que queda fuera es 0 o 3",
       "$15-d$ es múltiplo de $3$ solo si")
pares_com = sum(n % 2 == 0 for _, n in enteros_com)
tres_com = sum(n % 3 == 0 for _, n in enteros_com)
V.ok(multiplos < pares_com and multiplos < tres_com and multiplos == sum(n % 2 == 0 and n % 3 == 0 for _, n in enteros_com)
     and (pares_com, tres_com, multiplos) == (312, 216, 108),
     "las dos condiciones son necesarias: pares hay 312, múltiplos de tres 216 y múltiplos de seis 108")
c0, c3 = caso(0), caso(3)
probar(com, {fuera(p) for p, _ in multiplos_6} == {0, 3} and len(c0) + len(c3) == multiplos
       and all(0 not in p for p, _ in c0) and {p[-1] for p, _ in c0} == {2, 4},
       "con el 0 fuera, las cifras son 1 a 5 y la unidad de un múltiplo de seis es 2 o 4",
       "Si queda fuera el $0$")
probar(com, len(c0) == 2 * sp.factorial(4) == 48
       and all(sum(1 for p, _ in c0 if p[-1] == u) == sp.factorial(4) for u in (2, 4)),
       "con el 0 fuera hay dos unidades y 4! órdenes de las otras cuatro cifras cada una",
       r"$2\cdot4!=48$")
probar(com, {p[-1] for p, _ in c3} == {0, 2, 4}
       and all(set(p) == {0, 1, 2, 4, 5} for p, _ in c3),
       "con el 3 fuera, las cifras son 0, 1, 2, 4 y 5 y las unidades pares son 0, 2 y 4",
       "Si queda fuera el $3$")
u0 = [p for p, _ in c3 if p[-1] == 0]
probar(com, len(u0) == sp.factorial(4) == 24 and all(set(p[:-1]) == {1, 2, 4, 5} for p in u0),
       "con unidad 0, las otras cuatro cifras son 1, 2, 4 y 5 y se ordenan de 4! maneras",
       "Con unidad $0$ hay")
u24 = {u: [p for p, _ in c3 if p[-1] == u] for u in (2, 4)}
probar(com, all({p[0] for p in u24[u]} == {1, 2, 4, 5} - {u} and len(u24[u]) == 3 * sp.factorial(3)
                for u in (2, 4))
       and sum(len(v) for v in u24.values()) == 2 * 3 * sp.factorial(3) == 36,
       "con unidad 2 o 4, la primera cifra tiene tres opciones (no es 0 ni la unidad) y las otras tres se ordenan",
       r"$2\cdot3\cdot3!=36$")
probar(com, len(u0) + sum(len(v) for v in u24.values()) == len(c3) == 24 + 36 == 60,
       "los casos de unidad 0 y de unidad 2 o 4 suman los 60 múltiplos de seis con el 3 fuera",
       "$24+36=60$")
probar(com, len(c0) + len(c3) == multiplos == 48 + 60 == 108
       and multiplos == sum(n % 6 == 0 for _, n in enteros_com) and not set(c0) & set(c3),
       "los dos casos de cifra omitida son disjuntos y suman los múltiplos de seis contados por fuerza bruta",
       "$48+60=108$")

inte = "respuestas:intencion"
delta = 22222
restas = operaciones(digitos, 4, delta)
sumas_validas = {sum(cifras(m)) for m, _ in restas}
suma_delta = sum(cifras(delta))
cotas = sum(digitos[:5]), sum(digitos[-5:])
candidatas = {k for k in range(cotas[0], cotas[1] + 1) if (2 * k - 45 - delta) % 9 == 0}
probar(inte, sum(digitos) == 45 and delta % 9 == 1 and pow(2, -1, 9) == 5
       and all((sum(cifras(m)) - sum(cifras(s)) - delta) % 9 == 0 for m, s in restas),
       "la diferencia fija el residuo de la suma y todas las restas lo cumplen",
       r"$\sigma(M)-\sigma(S)\equiv 22222", r"$2\sigma(M)-45\equiv1\pmod 9$")
probar(inte, cotas == (15, 35) and candidatas == {23, 32},
       "las sumas extremas de cinco cifras dejan dos candidatos",
       r"$15\leq\sigma(M)\leq35$")
probar(inte, suma_delta == 10 and sum(digitos) + suma_delta == 55
       and all((suma_delta + sum(cifras(s)) - sum(cifras(m))) in {9, 27} for m, s in restas)
       and {k for k in candidatas if 2 * k <= 55} == sumas_validas == {23},
       "la suma por acarreos y la enumeración eliminan la suma congruente demasiado alta",
       r"$2\sigma(M)=55-9k\leq55$")
probar(inte, (25718, 3496) in restas and sum(cifras(25718)) == 23,
       "el testigo usa las nueve cifras una vez, da la diferencia y tiene suma veintitrés",
       "$25718-3496=22222$")
probar(inte, sum(cifras(25719)) == 24 and sum(cifras(25719)) % 9 != 5
       and all(m != 25719 for m, _ in restas),
       "el contraejemplo tiene cinco cifras distintas pero no pasa la criba",
       r"$2+5+7+1+9=24$")
sustraendo = 25619 - delta
probar(inte, sum(cifras(25619)) == next(iter(sumas_validas)) == 23
       and sustraendo == 3397 and Counter(cifras(sustraendo))[3] == 2
       and all(m != 25619 for m, _ in restas),
       "pasar la criba no basta: el único sustraendo del candidato repite la cifra tres",
       "$2+5+6+1+9=23$", "$25619-22222=3397$")

respuestas = (CARPETA / "respuestas.tex").read_text(encoding="utf-8")
valor_intencion = next(iter(sumas_validas))
impresas = (
    rf"\Respuesta{{\Valor{{1}}{{{len(gemela)}}}}}",
    rf"\Respuesta{{{len(variacion)} restas.}}",
    rf"\Respuesta{{\Valor{{1}}{{{sp.factorial(6)}}}}}",
    r"\Respuesta{$%d$ números.}" % multiplos,
    r"\Respuesta{La única suma posible es $%d$. La criba descarta $25719$. "
    r"El número $25619$ pasa la criba, pero tampoco puede ser el minuendo.}" % valor_intencion,
)
V.ok(all(texto in respuestas for texto in impresas),
     "las cinco respuestas impresas reflejan los recuentos y la criba comprobados")
with (RAIZ / "datos" / "problemas.csv").open(encoding="utf-8-sig", newline="") as archivo:
    claves = []
    for fila in csv.DictReader(archivo):
        separador = r"[|,]" if fila["id"] == "B2015-2" else r"\||\bor\b"
        claves.extend(casilla.rsplit("=", 1)[-1].strip()
                      for casilla in re.split(separador, fila["clave"]))
V.ok(not any(V._coincide(valor, casilla) for casilla in claves
             for valor in (len(gemela), len(variacion), sp.factorial(6), multiplos, valor_intencion)),
     "los resultados de las prácticas difieren de cada casilla oficial")
V.fin()
