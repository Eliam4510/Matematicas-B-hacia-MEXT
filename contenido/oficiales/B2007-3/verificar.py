"""Comprueba división, umbrales y sumas por evaluación exacta punto a punto."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

n = sp.Symbol("n", integer=True, positive=True)


def comprobar_tramos(numerador, denominador, fin, corte, correcciones, bloque, etiquetas):
    cociente, resto = sp.div(numerador, denominador, n)
    indices = range(1, fin+1)
    valores = [sp.floor((numerador/denominador).subs(n,k)) for k in indices]
    residuos = [(resto/denominador).subs(n,k) for k in indices]
    esperadas = [correcciones[0] if k <= corte else correcciones[1] for k in indices]
    V.ok(cociente.is_integer and
         all(denominador.subs(n,k) > 0 for k in indices),
         f"{bloque}: cociente entero y denominador positivo", en=[(bloque,e) for e in etiquetas[0]])
    V.ok([sp.floor(r) for r in residuos] == esperadas,
         f"{bloque}: cota y cambio de rama en el índice exacto", en=[(bloque,e) for e in etiquetas[1]])
    V.ok([cociente.subs(n,k)+r for k,r in zip(indices,esperadas)] == valores,
         f"{bloque}: la fórmula por tramos concuerda índice por índice",
         en=[(bloque,e) for e in etiquetas[2]])
    return valores


valores = comprobar_tramos(n**2+8*n+10, n+9, 30, 10, (1,0), "solucion", (
    ("división polinomial", r"$n+9>0$", "es entero"),
    ("menor valor en", "se multiplica por el denominador positivo"),
    ("la parte entera del residuo vale",),
))
V.igual(sum(valores[:10]), 55, "suma de los diez primeros",
        en=("solucion", "primer tramo, diez términos"))
V.igual(sum(valores[10:]), 390, "suma de los veinte últimos",
        en=("solucion", "segundo tramo, veinte términos"))
V.clave([sum(valores)])
V.igual(sum(valores), sum(range(30))+10, "suma lineal más la corrección exacta",
        en=("solucion", "diez índices aportan una unidad"))
V.ok(valores[9] == 10 and valores[10] == 10,
     "se incluye el índice de igualdad en el tramo superior de la fracción")
V.ok(valores[0] != 1-1, "contraejemplo al descarte de la fracción en todo el dominio")

g = comprobar_tramos(n**2+9*n+29, n+7, 24, 8, (1,0), "respuestas:gemela", (
    ("división polinomial", "es entero"),
    ("se toma el menor denominador", "denominador positivo"),
    ("corrección de una unidad",),
))
V.igual(sum(g), 356, "gemela: suma directa de los 24 términos")
v = comprobar_tramos(n**2+8*n+4, n+5, 18, 5, (-2,-1), "respuestas:variacion", (
    ("división polinomial",),
    ("es al menos", "por $n+5>0$"),
    ("la igualdad cae en el segundo tramo",),
))
V.igual(sum(v), 202, "variación: suma directa con el doble tramo negativo")
V.igual(sum(n0+3+int(sp.Rational(-11,n0+5)) for n0 in range(1,19)), 219,
        "diagnóstico de la variación: truncamiento hacia cero")
t = comprobar_tramos(3*n+71, n+15, 27, 11, (1,0), "respuestas:transferencia", (
    ("el sobrante se retira", "dividir y sacar el cociente"),
    ("el menor denominador", "grupo adicional hasta"),
    (),
))
V.igual(sum(t), 92, "transferencia: cajas completas por día y total directo")

digitos_c = [len(str(j))-1 for j in range(1,201)]
logaritmos_c = [int(sp.floor(sp.log(j, 10))) for j in range(1,201)]
V.ok(logaritmos_c == digitos_c,
     "la parte entera exacta de log10(j) coincide con las cifras menos uno",
     en=("respuestas:combinada", "se aplica la potencia"))
V.ok(all(10**k <= j < 10**(k+1) for j,k in enumerate(digitos_c,1)),
     "intervalos entre potencias como caracterización de la parte entera",
     en=("respuestas:combinada", "se aplica la potencia"))
V.ok(digitos_c[:9] == [0]*9 and digitos_c[9:99] == [1]*90 and digitos_c[99:] == [2]*101,
     "los extremos y tamaños de cada tramo", en=[
         ("respuestas:combinada", "primer tramo termina"),
         ("respuestas:combinada", "se excluye"),
         ("respuestas:combinada", "ambos extremos"),
     ])
V.igual(sum(digitos_c), 292, "suma mediante la longitud decimal de cada entero",
        en=[("respuestas:combinada", "longitud de su tramo")])

V.fin()