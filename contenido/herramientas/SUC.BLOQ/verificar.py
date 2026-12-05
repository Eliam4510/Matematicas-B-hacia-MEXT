"""Números triangulares, posición local, suma por bloques y contraejemplo de cota con un término aislado."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

k, s = sp.symbols("k s", integer=True, positive=True)
triangular = k * (k + 1) / 2
anterior = triangular.subs(k, k - 1)
V.igual(sp.summation(s, (s, 1, k)), triangular, "suma de tamaños",
        en=("herramienta", r"\sum_{i=1}^k i="))
V.igual(triangular - anterior, k, "un bloque aporta k índices",
        en=("herramienta", r"T_{k-1}<n"))
V.ok(all([n - int(anterior.subs(k, b)) for n in range(int(anterior.subs(k, b)) + 1, int(triangular.subs(k, b)) + 1)]
         == list(range(1, b + 1)) for b in range(1, 12)),
     "la posición j = n - T_{k-1} recorre 1,…,k cuando T_{k-1} < n ≤ T_k",
     en=("herramienta", r"T_{k-1}<n"))
for bloque, prefijo in [(1, 1), (4, 1), (4, 3), (7, 7)]:
    valores = [[r**2 + i for i in range(1, r + 1)] for r in range(1, bloque + 1)]
    sucesion = [v for grupo in valores for v in grupo]
    anteriores = sum(map(len, valores[:-1]))
    V.ok(len(sucesion) == triangular.subs(k, bloque)
         and sucesion[anteriores + prefijo - 1] == valores[-1][prefijo - 1]
         and sum(sucesion[:anteriores + prefijo]) ==
         sum(map(sum, valores[:-1])) + sum(valores[-1][:prefijo]),
         f"bloque {bloque}, prefijo {prefijo}: suma y posición",
         en=("herramienta", r"\sum_{i=1}^{n}a_i") if (bloque, prefijo) == (4, 3) else None)
V.ok(sum([4, 4, 4]) != triangular.subs(k, 3), "tres bloques de tamaño fijo no usan números triangulares")
# Contraejemplo con la sucesión de B2012-3: bloque b = (1/b², 3/b², …, (2b-1)/b²) y la cota c = 1/2.
R = sp.Rational
muestra = [R(2 * i - 1, b**2) for b in range(1, 6) for i in range(1, b + 1)]
cota = R(1, 2)
V.ok(muestra[3] == R(1, 9) < cota and muestra[5] == R(5, 9) >= cota
     and 6 in [i for i, t in enumerate(muestra, 1) if i > 4 and t >= cota],
     "con c = 1/2: a_4 = 1/9 < c y, después, a_6 = 5/9 ≥ c; un término por debajo de la cota "
     "no descarta los posteriores")
V.igual(sp.summation(2*s-1, (s, 1, k)), k**2, "índices de cierre para bloques de tamaños impares")
bloques = [[6], [5, 6], [4, 6, 3], [5, 5, 5, 5]]
ultimo_bloque = max(i for i, valores in enumerate(bloques) if max(valores) >= 6)
ultimo_local = max(j for j, v in enumerate(bloques[ultimo_bloque], 1) if v >= 6)
ultimo_global = sum(map(len, bloques[:ultimo_bloque])) + ultimo_local
V.ok(ultimo_global == max(i for i, v in enumerate(sum(bloques, []), 1) if v >= 6) == 5,
     "el corte por máximos y la búsqueda local recuperan el último índice, que no es el cierre del bloque")
maximo = 2 + 1/k
V.ok(maximo.is_positive and (maximo-2).is_positive and
     sp.factor(maximo-maximo.subs(k, k+1)).is_positive,
     "los máximos de la forma 2+1/b bajan y pueden quedar siempre por encima de la cota")
V.fin()
