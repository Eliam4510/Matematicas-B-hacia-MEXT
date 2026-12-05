"""Comprueba por sumas simbólicas el anclaje y la media de los extremos."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

x, d = V.simbolos("x d")
j, k, n = V.simbolos("j k n", integer=True, positive=True)


def a(i):
    return x + (i-1)*d


V.igual(sp.summation(d, (j,k,n-1)), a(n)-a(k), "anclaje hacia delante",
        en=("herramienta", "diferencias consecutivas"))
V.igual(sp.summation(d, (j,n,k-1)), a(k)-a(n), "anclaje hacia atrás",
        en=("herramienta", "renglón anterior con"))
V.igual(a(n), a(k)+(n-k)*d, "despeje del anclaje hacia atrás",
        en=("herramienta", "despeje para"))
V.igual(a(j)+a(n+1-j), a(1)+a(n), "los extremos simétricos comparten suma",
        en=("herramienta", "desplazamientos desde los extremos"))
suma = sp.summation(a(j), (j,1,n))
V.igual(2*suma, n*(a(1)+a(n)), "suma directa e inversa",
        en=("herramienta", "lista en orden directo"))
V.igual(suma, n*(a(1)+a(n))/2, "media de extremos por número de términos",
        en=("herramienta", "total de ambas listas"))
variables = (1, 2, 4)
extremos_variables = sp.Rational(len(variables)*(variables[0]+variables[-1]), 2)
V.ok(sum(variables) == 7 and extremos_variables == sp.Rational(15, 2)
     and sum(variables) != extremos_variables,
     "contraejemplo (1, 2, 4): diferencias 1 y 2, suma 7 frente a 15/2 por la media de extremos",
     en=("herramienta", "1+2+4=7"))
V.fin()