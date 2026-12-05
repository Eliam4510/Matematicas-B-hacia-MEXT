from itertools import permutations, product
from math import comb, factorial
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)




casos = [(x,y,c,divmod(x+y+c,10)) for x,y,c in product(range(10),range(10),range(2))]
V.ok(all(x+y+c == 10 * sale + m for x,y,c,(sale,m) in casos),
     "las 200 columnas posibles satisfacen el cociente y el resto",
     en=("herramienta", "$x_j+y_j+c_j=m_j+10c_{j+1}$"))
V.ok(all(0 <= m <= 9 and sale in (0,1) for *_,(sale,m) in casos)
     and max(x+y+c for x,y,c,_ in casos)==19, "el mayor total de columna es 19 y los únicos acarreos son 0 y 1",
     en=("herramienta", r"$0\le m_j\le 9$"))
V.ok(len(set(permutations([(0,1),(2,3),(4,5)]))) == sp.factorial(3)
     and len([p for p in permutations([(0,1),(2,3),(4,5)]) if p[0][0]!=0]) == 4,
     "caso con tres pares: un cero inicial reduce el total de seis a cuatro",
     en=("herramienta", "$k(k-1)"))
def sumar_por_columnas(acarreo):
    """Reconstruye 57 + 68 desde las unidades y conserva el acarreo final."""
    resultado = 0
    for posicion, (x, y) in enumerate(zip(reversed("57"), reversed("68"))):
        acarreo, cifra = divmod(int(x) + int(y) + acarreo, 10)
        resultado += cifra * 10**posicion
    return resultado + acarreo * 100


V.ok(sumar_por_columnas(0) == 57 + 68 == 125 and sumar_por_columnas(1) == 126,
     "un acarreo inicial cero reconstruye 125; comenzar con uno da 126",
     en=("herramienta", "$c_0=0$"))

ordenes = set(permutations("AAABBC"))
herramienta = (CARPETA / "herramienta.tex").read_text(encoding="utf-8")
V.ok(len(ordenes) == factorial(6) // (factorial(3) * factorial(2)) == comb(6, 3) * comb(3, 2)
     and r"\frac{n!}{n_1!\cdots n_k!}" in herramienta,
     "los órdenes de AAABBC coinciden por enumeración, etiquetado y elección de posiciones")
V.fin()
