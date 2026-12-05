"""Verifica el traslado por enteros y las cotas consecutivas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

q, j = V.simbolos("q j", integer=True)
u = sp.Symbol("u", real=True)
V.igual(sp.floor(q+u), q+sp.floor(u), "desplazamiento de una parte entera por un entero",
        en=("herramienta", "el extremo izquierdo es entero"))
r = sp.Rational
ejemplos = tuple(r(n, 4) for n in range(-9, 10))
V.ok(all(sp.floor(t) <= t < sp.floor(t)+1 for t in ejemplos),
     "la cota inferior es cerrada y la superior abierta",
     en=("herramienta", "definición de parte entera"))
V.ok(all(entero + sp.floor(t) <= entero + t < entero + sp.floor(t) + 1
         for entero in range(-5, 6) for t in ejemplos),
     "sumar el mismo entero en los tres miembros conserva la doble desigualdad",
     en=("herramienta", "sumar el mismo entero"))
residuos_monotonos = (
    [r(19, n+9) for n in range(1, 31)],
    [r(26, n+15) for n in range(1, 31)],
    [r(-11, n+5) for n in range(1, 31)],
)
bandas_consecutivas = True
for serie in residuos_monotonos:
    monotona = all(x >= y for x, y in zip(serie, serie[1:])) or \
               all(x <= y for x, y in zip(serie, serie[1:]))
    for banda in sorted({sp.floor(t) for t in serie}):
        pos = [k for k, t in enumerate(serie) if banda <= t < banda+1]
        bandas_consecutivas = bandas_consecutivas and monotona and \
            pos == list(range(pos[0], pos[-1]+1))
V.ok(bandas_consecutivas,
     "en varios residuos monótonos (19/(n+9), 26/(n+15), −11/(n+5)) los índices de cada banda son consecutivos",
     en=("herramienta", "cada valor intermedio"))
residuos = [r(17,n+9) for n in range(1,25)]
indices = [n for n,t in enumerate(residuos,1) if 1 <= t < 2]
V.ok(indices == list(range(1,9)),
     "ejemplo: 17/(n+9) está en [1,2) exactamente para n=1,…,8")
V.ok(sp.floor(r(3,4)+r(1,2)) != sp.floor(r(3,4))+sp.floor(r(1,2)),
     "contraejemplo para dos sumandos no enteros")
V.ok(sp.floor(r(-3,2)) == -2 and int(r(-3,2)) == -1,
     "la parte entera y el truncamiento divergen para un negativo no entero")
for serie in residuos_monotonos:
    frecuencias = {banda: sum(1 for t in serie if banda <= t < banda+1)
                   for banda in range(int(sp.floor(min(serie))), int(sp.floor(max(serie)))+1)}
    parte_entera = sum(range(len(serie)))
    V.igual(sum(sp.floor(n+t) for n, t in enumerate(serie)),
            parte_entera + sum(banda*cantidad for banda, cantidad in frecuencias.items()),
            "sumar término a término coincide con usar las longitudes de los tramos")
V.ok(sp.floor(r(-3, 10)) == -1 and int(r(-3, 10)) == 0 and
     all(sp.floor(t) == int(t)-1 for t in ejemplos if t < 0 and t.q != 1),
     "en negativos no enteros truncar hacia cero da una unidad más")
V.fin()