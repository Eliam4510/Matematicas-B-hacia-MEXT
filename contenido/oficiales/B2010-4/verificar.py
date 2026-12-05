"""Resuelve ambos valores de la diferencia desde el término conocido."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import casilla_de_algun_oficial, clave_de_algun_oficial  # noqa: E402

V = Item(__file__)

d, x = V.simbolos("d x")
n = sp.Symbol("n", real=True)
i = sp.Symbol("i", integer=True)


def cruzado(termino):
    return termino(5)*termino(7)-termino(4)*termino(9)


def serie(ancla):
    return lambda j: ancla+(j-11)*d


def suma_desde_ancla(ancla, diferencia):
    return sp.summation(ancla+(i-11)*diferencia, (i,1,n))


oficial = serie(25)
ecuacion = cruzado(oficial)-60
d_menor, d_mayor = sorted(sp.solve(ecuacion, d))
a1 = oficial(1).subs(d, d_mayor)
termino = oficial(n).subs(d, d_mayor)
suma = suma_desde_ancla(25, d_mayor)
indices = sp.solve(suma-195, n)
admisibles = [v for v in indices if v.is_Integer and v > 0]
V.ok(admisibles == [15], "un único índice admisible para la suma",
     en=("solucion", "debe ser entero positivo"))
V.clave([d_mayor,d_menor,a1,termino.coeff(n),-termino.subs(n,0),admisibles[0]])


def con_inicio(j):
    return x+(j-1)*d


V.igual(con_inicio(5)*con_inicio(7), x**2+10*x*d+24*d**2,
        "expansión del primer producto", en=("solucion", "producto de $x+4d$"))
V.igual(con_inicio(4)*con_inicio(9), x**2+11*x*d+24*d**2,
        "expansión del segundo producto", en=("solucion", "producto de $x+3d$"))
V.igual(cruzado(con_inicio), -x*d, "producto cruzado con cancelación", en=[
    ("solucion", "se cancelan los cuadrados"),
    ("respuestas:gemela", "se cancelan"),
])
V.igual(ecuacion/5, (d-4)*(2*d+3), "ecuación de las dos diferencias", en=[
    ("solucion", "y división entre"),
    ("solucion", "ambas raíces son admisibles"),
])
rama_menor = {x: oficial(1).subs(d, d_menor), d: d_menor}
V.ok(rama_menor[x] == 40 and con_inicio(11).subs(rama_menor) == 25
     and cruzado(con_inicio).subs(rama_menor) == 60,
     "la diferencia -3/2, con a_1 = 40, satisface por separado ambos datos",
     en=("solucion", "ambas raíces son admisibles"))

# Trampa: desfase de índice. Del término 1 al 11 hay diez saltos; con once, la ecuación pierde las raíces racionales.
primero_desfasado = 25-11*d
ecuacion_desfasada = sp.expand(-primero_desfasado*d-60)
disc_desfasado = sp.discriminant(ecuacion_desfasada, d)
V.ok(sp.expand((10*d**2-25*d-60) - ecuacion_desfasada) == -d**2
     and ecuacion_desfasada.subs(d, 0) != 0,
     "cada raíz del desfase aislado falla en el enunciado: el producto cruzado baja de 60 en d²")

V.ok(ecuacion_desfasada == 11*d**2-25*d-60 and disc_desfasado == 25**2+4*11*60
     and disc_desfasado == 3265 and not sp.integer_nthroot(3265, 2)[1],
     "Trampa: con once saltos la ecuación es 11d^2-25d-60=0 y su discriminante, 3265, no es un cuadrado",
     en=("solucion", r"25^2+4\cdot11\cdot60=3265"))
V.ok(sp.discriminant(2*d**2-5*d-12, d) == 121 and sorted(sp.solve(2*d**2-5*d-12, d)) == [d_menor, d_mayor]
     and (d_menor, d_mayor) == (-sp.Rational(3, 2), 4),
     "Trampa: con diez saltos el discriminante es 121 y las diferencias son 4 y -3/2")
def erronea(j):
    return x+j*d


ramas = [{x: -15, d: d_mayor}, rama_menor]
V.ok(sp.expand(erronea(1)-con_inicio(1)) == d
     and all(r[d] != 0 and (erronea(1)-con_inicio(1)).subs(r) == r[d] for r in ramas)
     and [r[d] for r in ramas] == [4, -sp.Rational(3, 2)]
     and erronea(11).subs(ramas[0]) == 29
     and all(con_inicio(11).subs(r) == 25 != erronea(11).subs(r) for r in ramas),
     "Trampa: a_1 + n d da a_1 + d en n = 1 (distinto de a_1 con d = 4 y con d = -3/2); con a_1 = -15 y d = 4 el término 11 vale 29 con la fórmula errónea y 25 con a_1 + (n-1)d",
     en=("solucion", "a_n=a_1+nd"))
V.igual(a1, -15, "primer término después de elegir rama",
        en=("solucion", "se toma la mayor"))
V.igual(termino, 4*n-19, "término general de la rama mayor",
        en=("solucion", "del primero"))
V.igual(suma, n*(2*n-17), "fórmula de la suma contrastada con SymPy",
        en=("solucion", "por la media de los extremos"))
V.igual(suma-195, (n-15)*(2*n+13), "ecuación exacta de la suma",
        en=("solucion", "se impone la suma pedida"))

gemela = serie(40)
eq_g = cruzado(gemela)-450
g_menor, g_mayor = sorted(sp.solve(eq_g, d))
V.ok((g_menor,g_mayor) == (-5,9), "gemela: las dos diferencias", en=[
    ("respuestas:gemela", "dato $a_{11}$"),
    ("respuestas:gemela", "se sustituye $x$"),
    ("respuestas:gemela", "es la diferencia mayor"),
])
V.igual(gemela(1).subs(d,g_mayor), -50, "gemela: ancla inicial",
        en=("respuestas:gemela", "se fija $d=9$"))
V.igual(gemela(n).subs(d,g_mayor), 9*n-59, "gemela: término general",
        en=("respuestas:gemela", "fórmula del término general"))
s_g = suma_desde_ancla(40, g_mayor)
V.igual(s_g, n*(9*n-109)/2, "gemela: expresión de la suma",
        en=("respuestas:gemela", "media de los extremos"))
V.igual(2*(s_g-840), (n-21)*(9*n+80), "gemela: ecuación del índice",
        en=("respuestas:gemela", "se iguala la suma"))
V.ok(sp.solve(s_g-840,n) == [-sp.Rational(80,9),21],
     "gemela: una raíz no natural y un único índice entero positivo",
     en=("respuestas:gemela", "solo el primer índice"))

V.igual(135-6*(n-1), 141-6*n, "variación: término de índice n",
        en=("respuestas:variacion", "término general"))
s_v = sp.summation(135-6*(i-1), (i,1,n))
V.igual(s_v, 3*n*(46-n), "variación: expresión de la suma",
        en=("respuestas:variacion", "suma con los extremos"))
V.ok(sp.solve(s_v-1479,n) == [17,29], "variación: dos índices positivos", en=[
    ("respuestas:variacion", "se impone el valor pedido"),
    ("respuestas:variacion", "ambas raíces son enteras positivas"),
])



def fila(j):
    return 41+3*(j-1)


V.igual(fila(n), 3*n+38, "transferencia: término de índice n",
        en=("respuestas:transferencia", "incrementos de la primera"))
V.igual(fila(31), 131, "transferencia: asientos de la última fila",
        en=("respuestas:transferencia", "asientos de la última fila"))
s_t = sp.summation(fila(i), (i,1,n))
V.igual(s_t, n*(3*n+79)/2, "transferencia: expresión de la capacidad",
        en=("respuestas:transferencia", "media de los extremos"))
V.igual(2*(s_t-2666), (n-31)*(3*n+172), "transferencia: ecuación de la capacidad",
        en=("respuestas:transferencia", "se impone la capacidad total"))
V.ok(sp.solve(s_t-2666,n) == [-sp.Rational(172,3),31] and fila(31) == 131,
     "transferencia: 31 filas, 131 asientos en la última",
     en=("respuestas:transferencia", "queda fuera del dominio"))

def normalizar_enunciado(texto):
    texto = re.sub(r"\\Inciso\{([^}]*)\}", r"\1", texto)
    texto = re.sub(r"\\casilla\{[A-F]\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", "", texto)
    for marca in (r"\(", r"\)", r"\[", r"\]", "$", "<br>"):
        texto = texto.replace(marca, "")
    return re.sub(r"\s+", "", texto)


original, traduccion = (Path(__file__).parent / "enunciado.tex").read_text(
    encoding="utf-8").split(r"\end{EnunciadoOriginal}", 1)
original = original.split(r"\begin{EnunciadoOriginal}", 1)[1]
V.enunciado_difiere(r"las etiquetas de inciso se componen con \Inciso; se coteja el original completo")
V.ok(normalizar_enunciado(original) == normalizar_enunciado(V.fila["enunciado"]),
     "enunciado original idéntico al CSV, una vez normalizada su composición")

esperadas = list("ABABACDEF")
V.ok(re.findall(r"\\casilla\{([A-F])\}", original) == esperadas and
     re.findall(r"\\cnum\{([A-F])\}", traduccion) == esperadas,
     "las referencias repetidas a A y B conservan su número de casilla")

primero_c, diferencia_c = sp.symbols("primero_c diferencia_c", real=True)


def exponente_c(j):
    return primero_c+(j-1)*diferencia_c


sistema_c = [exponente_c(2)+exponente_c(5)-17, exponente_c(4)-11]
soluciones_c = sp.solve(sistema_c, [primero_c, diferencia_c], dict=True)
V.ok(soluciones_c == [{primero_c:-4, diferencia_c:5}],
     "los dos datos logarítmicos determinan la progresión",
     en=[("respuestas:combinada", "logaritmo de un producto"),
         ("respuestas:combinada", "escala logarítmica")])
V.ok(exponente_c(2) == exponente_c(4)-2*diferencia_c and
     exponente_c(5) == exponente_c(4)+diferencia_c,
     "desplazamientos de los índices", en=("respuestas:combinada", "término de referencia"))
general_c = exponente_c(n).subs(soluciones_c[0])
V.igual(general_c, 5*n-9, "término general", en=("respuestas:combinada", "índice general"))
V.ok(2**general_c.subs(n,2)*2**general_c.subs(n,5) == 2**17 and
     sp.log(2**general_c.subs(n,4),2) == 11 and
     sp.simplify(2**general_c.subs(n,n+1)/2**general_c) == 32,
     "se recuperan los datos y el cociente es 32 para todo índice",
     en=[("respuestas:combinada", "diferencia constante")])
comprobacion_c = [general_c.subs(n, k) for k in (2, 4, 5)]
V.ok(comprobacion_c == [1, 11, 16] and comprobacion_c[0]+comprobacion_c[2] == 17,
     "comprobación de la combinada: a_2 = 1, a_4 = 11, a_5 = 16 y a_2 + a_5 = 17",
     en=[("respuestas:combinada", "comprobación: $1+16=17$"),
         ("respuestas:combinada", "coincide con el dato logarítmico")])
V.ok(not clave_de_algun_oficial(32) and not casilla_de_algun_oficial(32),
     "combinada: la razón 32 no es la clave ni la casilla de ningún oficial")
respuestas_practicas = [9, -5, -50, 59, 21, 17, 29, 31, 131, 32]
V.ok(all(not clave_de_algun_oficial(v) for v in respuestas_practicas),
     "ninguna respuesta numérica de las cuatro prácticas es la clave completa de un oficial")

divisores_admisibles = [j for j in sp.divisors(195) if 2*j-17 > 0]
V.ok(divisores_admisibles[:2] == [13, 15] and suma.subs(n, 13) == 117
     and [j for j in divisores_admisibles if suma.subs(n, j) == 195] == admisibles,
     "el filtro de divisibilidad conserva exactamente el índice de la solución")
V.igual(cruzado(erronea).subs(x, primero_desfasado)-60, ecuacion,
        "aplicar el desfase a todos los términos conserva la ecuación de las diferencias")
V.ok(primero_desfasado.subs(d, d_mayor) == -19 and
     erronea(1).subs(x, primero_desfasado).subs(d, d_mayor) == a1,
     "en la escritura desplazada el parámetro es a_0, y al evaluar en el índice 1 se recupera a_1")
V.fin()