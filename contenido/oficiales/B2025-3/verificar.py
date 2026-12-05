"""Verificación de los cálculos y las prácticas."""
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)

def conjuntos(m, n, inicio=1):
    return {3*k + inicio for k in range(1, m+1)}, {2*k for k in range(1, n+1)}


def cortes(m, suma, inicio=1):
    a, _ = conjuntos(m, 1, inicio)
    # Al alcanzar el tope fijo, la suma permanece constante.
    final = (max(a) + 1) // 2
    rangos = [n for n in range(1, final + 1) if sum(a & conjuntos(m, n, inicio)[1]) == suma]
    return rangos, final


j = sp.Symbol("j", integer=True, positive=True)
V.ok(all(((3*k + 1) % 2 == 0) == (k % 2 == 1) for k in range(1, 500)),
     "3k+1 es par exactamente cuando k es impar (k = 1, …, 499)", en=("solucion", "es par exactamente cuando"))
V.igual(3*(2*j-1)+1, 6*j-2, "progresión de valores comunes",
        en=("solucion", r"k=2j-1\ \Longrightarrow"))
A, B = conjuntos(18, 25)
maximo = max(A & B)
V.ok(min(max(A), max(B)) == 50 and maximo == 46 and 46 <= 50 < 52,
     "primer corte: 46 es el último valor común",
     en=[("solucion", "U=\\min(3\\cdot18"), ("solucion", "6\\cdot 8-2")])
A, B = conjuntos(44, 77)
inter, union = len(A & B), len(A | B)
V.ok(min(max(A), max(B)) == 133 and (inter, union) == (22, 99) and max(A & B) == 130,
     "segundo corte: 22 comunes y 99 en la unión",
     en=[("solucion", "U=\\min(3\\cdot44"), ("solucion", "6\\cdot22-2"),
         ("solucion", r"|A(44)\cup B(77)|")])
i = sp.Symbol("i", integer=True, positive=True)
V.igual(sp.summation(6*i-2, (i, 1, j)), j*(3*j+1), "suma del prefijo de comunes",
        en=("solucion", r"S_J=\dfrac{J}"))
V.igual(sp.factor(3*j**2 + j - 252), (j - 9)*(3*j + 28), "3J²+J−252 = (J−9)(3J+28)",
        en=("solucion", "3J^2+J-252"))
J_libre = sp.Symbol("J")
V.ok(sorted(sp.solve(sp.Eq(3*J_libre**2 + J_libre, 252), J_libre)) == [sp.Rational(-28, 3), 9]
     and round(float(sp.sqrt(84)), 1) == 9.2 and 9*28 == 252,
     "la ecuación de la suma tiene raíces −28/3 y 9 (solo 9 es positiva); método directo: √84 ≈ 9.2",
     en=("solucion", r"3J^2\approx252"))
rangos, tope = cortes(30, 252)
a, b = conjuntos(30, rangos[0])
extremo = max(a & b)
V.ok(rangos == [26, 27, 28] and rangos[-1] < tope and extremo == 52
     and 58 in a and 58 not in conjuntos(30, rangos[-1])[1] and max(a) == 91
     and sum(a & b) == 9*(3*9+1) and len(a & b) == 9,
     "único prefijo con suma 252 e intervalo de cortes",
     en=[("solucion", "252=9"), ("solucion", r"6\cdot9-2=52"), ("solucion", r"52\le2n<58")])
V.igual(3*(2*j-1)+1, 2*(3*j-1), "mismo valor común por índices",
        en=("solucion", r"3(2j-1)+1="))
V.ok(sum(a & conjuntos(30, 27)[1]) == 252 and 52 < 54 < 58,
     "la suma se conserva si aumenta el corte de 26 a 27")
V.clave([maximo, inter, union, rangos[0], rangos[-1], extremo])

A, B = conjuntos(17, 23, 2)
gemela_max = max(A & B)
V.igual(3*(2*j)+2, 6*j+2, "gemela: los índices pares dan los comunes",
        en=("respuestas:gemela", r"k=2j\ \Longrightarrow"))
V.ok(all(((3*k + 2) % 2 == 0) == (k % 2 == 0) for k in range(1, 500)),
     "gemela: 3k+2 es par si y solo si k es par (k = 1, …, 499)",
     en=("respuestas:gemela", "es par si y solo si"))
V.ok(min(max(A), max(B)) == 46 and 46 in B and 46 not in A and (46 - 2) % 3 != 0
     and gemela_max == 44 and 44 <= 46 < 50 and 50 in A and 50 not in B,
     "gemela: el menor tope (46) no es común; el último común es 44 y el siguiente (50) excede el tope de B",
     en=[("respuestas:gemela", r"\min(3\cdot17"), ("respuestas:gemela", r"6\cdot7+2")])
A, B = conjuntos(35, 60, 2)
gemela_inter, gemela_union = len(A & B), len(A | B)
V.ok(min(max(A), max(B)) == 107 and max(A & B) == 104 and (gemela_inter, gemela_union) == (17, 78),
     "gemela: cardinalidades en el segundo corte",
     en=[("respuestas:gemela", r"\min(3\cdot35"), ("respuestas:gemela", r"6\cdot17+2")])
V.igual(sp.summation(6*i+2, (i, 1, j)), j*(3*j+5), "gemela: suma de comunes",
        en=("respuestas:gemela", r"S_J=\dfrac J2"))
rangos, tope = cortes(24, 232, 2)
A, B = conjuntos(24, rangos[0], 2)
gemela_extremo = max(A & B)
V.ok(rangos == [25, 26, 27] and rangos[-1] < tope and gemela_extremo == 50 and 56 in A
     and len(A & B) == 8 and sum(A & B) == 8*(3*8+5),
     "gemela: el prefijo de ocho términos determina tres cortes",
     en=[("respuestas:gemela", r"232=8"), ("respuestas:gemela", r"6\cdot8+2=50"),
         ("respuestas:gemela", r"50\le2n<56")])

rangos_var, tope = cortes(12, 114)
A, B = conjuntos(12, 17)
V.ok(rangos_var == list(range(17, tope+1)) and len(A & B) == 6 and max(A & B) == 34
     and sum(A & B) == sum(x for x in A if x % 2 == 0) == 114 and 40 not in A,
     "variación: la lista fija se agota con n=17; ningún tope superior",
     en=[("respuestas:variacion", r"2j-1\le12"), ("respuestas:variacion", r"2n\ge34")])
V.ok(sum(A & conjuntos(12, 20)[1]) == 114, "variación: 20 también vale, aunque se supera el siguiente par teórico")

comunes = sorted(set(range(3, 301, 7)) & set(range(5, 301, 9)))
V.ok(comunes == [59, 122, 185, 248] and (7*4) % 9 == 1
     and [k for k in range(9) if (7*k) % 9 == 2] == [8],
     "transferencia: residuo 8 y cuatro coincidencias",
     en=[("respuestas:transferencia", r"3+7k=5+9l"), ("respuestas:transferencia", r"7k\equiv"),
         ("respuestas:transferencia", "59+3\\cdot63")])
V.igual(sp.ilcm(7, 9), 63, "transferencia: paso entre destellos comunes",
        en=("respuestas:transferencia", r"\operatorname{mcm}(7,9)"))
def revisar_enunciado():
    """Comparar el inglés literal conservando las etiquetas de los incisos."""
    import re

    def plano(texto):
        texto = re.sub(r"\\Inciso\{([^}]*)\}", r"\1", texto)
        texto = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", "", texto)
        for marca in (r"\(", r"\)", r"\[", r"\]", "$", "<br>"):
            texto = texto.replace(marca, "")
        return re.sub(r"\s+", "", texto)

    tex = Path(__file__).with_name("enunciado.tex").read_text(encoding="utf-8")
    ingles = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", tex, re.S)[1]
    esperadas = [str(n) for n in range(1, int(float(V.fila["casillas"]))+1)]
    V.enunciado_difiere("el lector de cifras omite las etiquetas de \\Inciso que sí conserva el CSV")
    V.ok(plano(ingles) == plano(V.fila["enunciado"]), "inglés literal, incluidas las etiquetas de inciso")
    V.ok(re.findall(r"\\casilla\{(\d+)\}", ingles) == esperadas
         and re.findall(r"\\cnum\{(\d+)\}", tex) == esperadas, "casillas y traducción en orden")

def revisar_practicas(*respuestas):
    """Detectar una respuesta de práctica que repita una clave oficial completa."""
    filas = C.leer_csv(C.DATOS / "problemas.csv")
    for respuesta in respuestas:
        choques = []
        for fila in filas:
            clave = fila["clave"].split(" | ")
            if len(clave) != len(respuesta):
                continue
            for valor in respuesta:
                match = next((c for c in clave if V._coincide(valor, c)), None)
                if match is not None:
                    clave.remove(match)
            if not clave:
                choques.append(fila["id"])
        V.ok(not choques, f"clave de práctica {respuesta} sin coincidencias: {choques}")

revisar_enunciado()
revisar_practicas([gemela_max, gemela_inter, gemela_union, rangos[0], rangos[-1], gemela_extremo],
                  [r"n\ge17"], [len(comunes), comunes[-1]])

t_c = sp.Symbol("t_c", integer=True)
V.ok((sp.Mod(3*2-1,5) == 0) and [i for i in range(5) if (3*i-1)%5 == 0] == [2] and
     sp.expand(3*(2+5*t_c)-5*(1+3*t_c)-1) == 0,
     "parametrización desde la congruencia y sustitución",
     en=("respuestas:combinada", "al reducir módulo cinco"))
cota_t = max(sp.Rational(-2,5), sp.Rational(-1,3))
V.ok(sp.ceiling(cota_t) == 0 and sp.expand(3*(2+5*t_c)+1) == 7+15*t_c,
     "corte entero inferior y valor del elemento común",
     en=("respuestas:combinada", "no negatividad"))
h_c = sp.Symbol("h_c", integer=True, positive=True)
V.ok(sp.expand((2+5*t_c).subs(t_c,h_c-1)+1) == 5*h_c-2 and
     sp.expand((1+3*t_c).subs(t_c,h_c-1)+1) == 3*h_c-1,
     "longitudes mínimas por el último par requerido",
     en=("respuestas:combinada", "incluir el par de índices"))
V.igual(4*(5*5-2)+7*(3*5-1), 190, "presupuesto mínimo para cinco",
        en=("respuestas:combinada", "cotas crecen"))
for h, m0, n0, resto, residuos, factibles in [
    (4,18,11,17,[3],[]), (3,13,8,58,[2],[(11,2),(4,6)]),
]:
    texto = f"Para $h={h}$"
    V.ok((m0,n0,resto) == (5*h-2,3*h-1,166-4*m0-7*n0),
         f"coste residual al pedir {h} elementos", en=("respuestas:combinada", texto))
    V.ok([v for v in range(4) if 7*v%4 == resto%4] == residuos and
         [(u,v) for v in range(resto//7+1) for u in range(resto//4+1)
          if 4*u+7*v == resto] == factibles,
         f"soluciones residuales al pedir {h} elementos",
         en=("respuestas:combinada", rf"$v\equiv{residuos[0]}"))
V.ok([(58-7*v)//4 for v in (2,6)] == [11,4], "excesos posibles al pedir tres",
     en=("respuestas:combinada", "se despeja $u$"))
costes_c = {
    (m,n): len({3*k+1 for k in range(m)} & {5*l+2 for l in range(n)})
    for m,n in product(range(1,166//4+1),range(1,166//7+1)) if 4*m+7*n == 166
}
V.ok(max(costes_c.values()) == 3 and {par for par in costes_c if costes_c[par] == 3} ==
     {(24,10),(17,14)}, "máximo por enumeración de las longitudes con coste exacto",
     en=("respuestas:combinada", "se suman las longitudes"))

V.fin()
