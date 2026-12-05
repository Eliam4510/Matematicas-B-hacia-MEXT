"""Verificación de los cálculos y las prácticas."""
import sys
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)

R = sp.Rational
k, j = sp.symbols("k j", integer=True, positive=True)
c = sp.Symbol("c", positive=True)  # umbral racional, no necesariamente entero
x = sp.Symbol("x", real=True)
T = k * (k + 1) / 2
maximo = (2 * k - 1) / k**2
valores = [R(2 * i - 1, bloque**2) for bloque in range(1, 22) for i in range(1, bloque + 1)]

V.ok(T.subs(k, 9) == 45 and T.subs(k, 10) == 55 and 45 < 50 <= 55
     and valores[49] == R(9, 100), "posición del término 50",
     en=[("solucion", r"T_k=\dfrac{k(k+1)}2"), ("solucion", r"T_9=45<50"), ("solucion", "j=50-45")])
V.igual(sp.summation(2 * k - 1, (k, 1, j)), j**2, "suma de impares",
        en=[("solucion", r"\sum_{j=1}^{r}"), ("solucion", r"\sum_{j=1}^k\dfrac")])
V.ok(sum(valores[:50]) == R(37, 4), "suma de los primeros 50",
     en=("solucion", r"\sum_{n=1}^{50}"))
V.igual(maximo, 2/k - 1/k**2, "máximo de bloque", en=("solucion", r"a_{T_k}="))
V.igual((R(1, 10) - 2/k).subs(k, 20 + j - 1), (j - 1)/(10*(j + 19)),
        "todos los bloques a partir de 20 quedan por debajo de la cota",
        en=("solucion", r"k\ge 20\ \Longrightarrow"))
ultimo = max(i for i, termino in enumerate(valores, 1) if termino >= R(1, 10))
V.ok(ultimo == T.subs(k, 19) == 190, "índice final admisible",
     en=("solucion", r"n=T_{19}"))
V.igual((c - maximo) * k**2, c * k**2 - 2*k + 1, "cota general multiplicada por k²",
        en=("solucion", r"\ge c\ \iff"))
V.igual(1 - maximo, (k-1)**2 / k**2, "todos los términos son a lo sumo 1",
        en=("solucion", r"1-\dfrac{2k-1}"))
# Método general con c = 1/10: k² - 20k + 10 ≤ 0 equivale a 10 - √90 ≤ k ≤ 10 + √90, y k ≤ 19.
V.igual(10 * (c * k**2 - 2*k + 1).subs(c, R(1, 10)), k**2 - 20*k + 10,
        "la cuadrática general con c = 1/10, multiplicada por 10",
        en=("solucion", r"k^2-20k+10\le0"))
V.ok(sp.solveset(x**2 - 20*x + 10 <= 0, x, sp.Reals) == sp.Interval(10 - sp.sqrt(90), 10 + sp.sqrt(90)),
     "raíces 10 ± √90 de la cuadrática", en=("solucion", r"10-\sqrt{90}\le k"))
V.ok(81 < 90 < 100 and 9 < sp.sqrt(90) < 10 and 19 < 10 + sp.sqrt(90) < 20 and 10 - sp.sqrt(90) < 1,
     "9 < √90 < 10 acota la raíz superior entre 19 y 20 y la inferior por debajo de 1",
     en=("solucion", r"9<\sqrt{90}<10"))
V.ok([m for m in range(1, 40) if m**2 - 20*m + 10 <= 0] == list(range(1, 20))
     and ultimo == T.subs(k, 19),
     "los bloques admisibles son 1,…,19 y el último índice cierra el bloque 19",
     en=("solucion", r"k\le19"))
# Trampa: mirar solo el primer término de cada bloque da n = 6, pero a_10 = 7/16 también cumple la cota.
cota = R(1, 10)
primeros = [valores[b*(b-1)//2] for b in range(1, 6)]
V.ok(primeros == [R(1, b**2) for b in range(1, 6)] == sorted(primeros, reverse=True)
     and all(valores[b*(b-1)//2] == min(valores[b*(b-1)//2:b*(b+1)//2]) for b in range(1, 22)),
     "Trampa: los primeros términos 1, 1/4, 1/9, 1/16, … decrecen y son el mínimo de su bloque")
V.ok([b for b in range(1, 22) if R(1, b**2) >= cota] == [1, 2, 3] and T.subs(k, 3) == 6
     and valores[6] == R(1, 16) < cota,
     "Trampa: 1/k² ≥ 1/10 solo para k ≤ 3 (T_3 = 6) y a_7 = 1/16 < 1/10, de donde saldría n = 6",
     en=("solucion", r"a_7=\frac1{16}<\frac1{10}"))
V.ok(T.subs(k, 4) == 10 and valores[9] == R(7, 16) == maximo.subs(k, 4) and valores[9] >= cota
     and 10 > T.subs(k, 3) and any(i > 6 and t >= cota for i, t in enumerate(valores, 1))
     and ultimo == 190 > T.subs(k, 3),
     "Trampa: a_10 = 7/16 cumple la cota con 10 > 6, así que n = 6 no es el mayor; el correcto es 190",
     en=("solucion", r"a_{10}=\frac7{16}\ge\frac1{10}"))
V.clave([valores[49], sum(valores[:50]), ultimo])

gemela = (valores[39], sum(valores[:40]),
          max(i for i, termino in enumerate(valores, 1) if termino >= R(1, 8)))
V.ok(gemela == (R(7, 81), R(664, 81), 120) and T.subs(k, 15) == 120,
     "gemela: término, suma y último índice",
     en=[("respuestas:gemela", r"T_8=36<40"), ("respuestas:gemela", r"j=40-36"),
         ("respuestas:gemela", r"\sum_{n=1}^{40}"), ("respuestas:gemela", r"T_{15}=")])
for corte, bloque in [(8, "gemela"), (2, "variacion")]:
    diferencia = (1/sp.Integer(corte) - 2/k).subs(k, 2*corte + j - 1)
    V.igual(diferencia, (j-1)/(corte*(2*corte+j-1)), f"cota después del bloque {2*corte}",
            en=(f"respuestas:{bloque}", r"\Longrightarrow"))
variacion = [i for i, termino in enumerate(valores, 1) if termino >= R(5, 9)]
V.ok(variacion == [1, 3, 6] and valores[5] == R(5, 9),
     "variación: dos índices anteriores y el último, incluido por igualdad",
     en=[("respuestas:variacion", r"a_1=1"), ("respuestas:variacion", r"a_6")])
cajas = [11*i for lote in range(1, 13) for i in range(1, lote+1)]
transferencia = cajas[62]
V.ok(T.subs(k, 10) == 55 and T.subs(k, 11) == 66 and transferencia == 88,
     "transferencia: caja 63 del lote 11, con 88 piezas",
     en=[("respuestas:transferencia", r"T_{10}=55"), ("respuestas:transferencia", "j=63-55"),
         ("respuestas:transferencia", r"11j=11\cdot8")])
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

revisar_enunciado()
revisar_practicas(gemela, variacion, [transferencia])

bloques_c = [j for j in range(1,26) for _ in range(j)]
acumulada_c = list(accumulate(bloques_c))


def triangular_c(j):
    return j*(j+1)//2


def techo_c(indice):
    return int(sp.ceiling((sp.sqrt(8*indice+1)-1)/2))


V.ok([triangular_c(j) for j in range(26)] ==
     [sum(range(1,j+1)) for j in range(26)],
     "longitudes acumuladas", en=("respuestas:combinada", "bloques completos tienen"))
V.ok(all(triangular_c(j-1)<i<=triangular_c(j)
         for i,j in enumerate(bloques_c,1)), "intervalos de los bloques",
     en=("respuestas:combinada", "su primer índice"))
indice_c, k_c = sp.symbols("indice_c k_c", integer=True, positive=True)
V.igual((2*k_c+1)**2-(8*indice_c+1), 8*(k_c*(k_c+1)/2-indice_c),
        "transformación de la desigualdad", en=("respuestas:combinada", "se multiplica por ocho"))
V.ok(all(techo_c(i) == j for i,j in enumerate(bloques_c,1)),
     "fórmula del techo comparada índice a índice",
     en=("respuestas:combinada", "menor entero admisible"))
V.ok(all(techo_c(triangular_c(j)) == j and techo_c(triangular_c(j)+1) == j+1
         for j in range(1,25)), "último y primer índice de bloques consecutivos",
     en=("respuestas:combinada", r"En $n=T_k$"))
V.ok((triangular_c(13), bloques_c[99], triangular_c(14)) == (91,14,105),
     "bloque que contiene al índice cien", en=("respuestas:combinada", "bloque catorce"))
j_c = sp.Symbol("j_c", integer=True)
V.igual(sp.summation(j_c**2, (j_c,1,k_c-1)), (k_c-1)*k_c*(2*k_c-1)/6,
        "fórmula de suma de cuadrados", en=("respuestas:combinada", "válida también"))
V.ok(all(total == (j-1)*j*(2*j-1)//6+j*(i-triangular_c(j-1))
         for i,(total,j) in enumerate(zip(acumulada_c,bloques_c),1)),
     "fórmula de suma contra la concatenación explícita",
     en=("respuestas:combinada", "cada bloque completo de longitud"))
V.ok(acumulada_c[90] == 819 and acumulada_c[99] == 945,
     "sumas hasta el bloque trece y hasta el índice cien",
     en=("respuestas:combinada", "trece bloques completos"))

V.fin()
