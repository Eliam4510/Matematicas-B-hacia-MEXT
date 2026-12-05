"""Verificación de los cálculos y las prácticas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

from math import gcd, lcm

for primero, paso, cantidad, segundo, salto, total in [(1, 4, 8, 3, 6, 6), (1, 4, 8, 2, 6, 6),
                                                         (1, 2, 3, 7, 3, 4), (-5, 3, 7, -4, 2, 8)]:
    A = list(range(primero, primero + paso * cantidad, paso))
    B = list(range(segundo, segundo + salto * total, salto))
    periodo = lcm(paso, salto)
    inicio, fin = max(A[0], B[0]), min(A[-1], B[-1])
    candidatos = [x for x in range(periodo) if (x - primero) % paso == (x - segundo) % salto == 0]
    por_residuos = {x for x in range(inicio, fin + 1) if x % periodo in candidatos}
    V.ok(por_residuos == set(A) & set(B) and len(candidatos) <= 1, f"pasos {paso} y {salto}, extremos {inicio} y {fin}",
         en=[("herramienta", "x-x_0=j"), ("herramienta", r"L\le x_0"),
             ("herramienta", "Un entero es término de la primera")] if primero == -5 else None)
    V.ok(periodo % paso == periodo % salto == 0
         and all(m % periodo == 0 for m in range(-4*periodo, 4*periodo+1) if m % paso == m % salto == 0),
         f"pasos {paso} y {salto}: los múltiplos comunes tienen paso {periodo}",
         en=[("herramienta", "Dos soluciones simultáneas"),
             ("herramienta", "sumar cualquier múltiplo")] if primero == -5 else None)
V.ok(all(not any((x - a0) % d0 == 0 and (x - c0) % e0 == 0 for x in range(lcm(d0, e0)))
         for d0 in range(1, 9) for e0 in range(1, 9) for a0 in range(-6, 7) for c0 in range(-6, 7)
         if (a0 - c0) % gcd(d0, e0) != 0),
     "si a-c no es divisible por mcd(d,e), el sistema x≡a (mód d), x≡c (mód e) no tiene solución")
prefijos = [sum([-6, -2, 2, 6][:i]) for i in range(1, 5)]
V.ok(prefijos == [-6, -8, -6, 0], "con términos de ambos signos hay dos prefijos con suma −6")
fija = {1 + 4*i for i in range(5)}
def prefijo_con_tope(tope):
    return fija & set(range(1, tope+1, 6))


topes = list(range(1, 62, 6))
V.ok([tope for tope in topes if prefijo_con_tope(tope) == {1}] ==
     [tope for tope in topes if 1 <= tope < 13],
     "si el siguiente término común está en la progresión fija, hay dos cotas")
V.ok([tope for tope in topes if prefijo_con_tope(tope) == {1, 13}] ==
     [tope for tope in topes if tope >= 13],
     "al agotar los comunes de la progresión fija solo queda una cota inferior")
V.fin()
