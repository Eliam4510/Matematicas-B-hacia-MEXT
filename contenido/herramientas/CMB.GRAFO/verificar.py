import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)


# El grafo de cuatro vértices permite comprobar, de forma independiente,
# la suma por llegadas y los límites de la regla.
A = sp.Matrix([[0,1,1,0], [1,0,0,1], [1,0,0,1], [0,1,1,0]])
inicial = sp.Matrix([1,0,0,0])
paso = A*inicial
V.ok(paso==sp.Matrix([0,1,1,0]) and list(inicial)==[1,0,0,0],
     "una única ruta vacía en el origen y una llegada por arista en el primer paso",
     en=("herramienta", "$N_0(s)=1$"))
pasos = A**2*inicial
V.ok(pasos==sp.Matrix([2,0,0,2]) and pasos[3]==paso[1]+paso[2],
     "dos caminos hacia la última columna; el último paso los separa por origen",
     en=("herramienta", r"N_{j+1}(v)=\sum"))
cambios = [-1,1]
V.ok([(p,q) for p in cambios for q in cambios if p+q==2]==[(1,1)] and (A**4*inicial)[3]==8 > pasos[3],
     "si pasos y avance coinciden, todos son avances; con pasos de sobra el conteo directo falla")
V.ok(pasos[0]==2 and all(A[i,j]==0 or abs((0,1,1,2)[i]-(0,1,1,2)[j])==1
                       for i in range(4) for j in range(4)),
     "al contar rutas de longitud fija aparecen vueltas al origen, excluidas si no se repiten vértices")
ruta_con_salto = (0, 2, 1, 3)
cambios_con_salto = [v - u for u, v in zip(ruta_con_salto, ruta_con_salto[1:])]
V.ok(len(cambios_con_salto) == ruta_con_salto[-1] - ruta_con_salto[0]
     and any(cambio < 0 for cambio in cambios_con_salto)
     and any(cambio > 1 for cambio in cambios_con_salto),
     "0, 2, 1, 3 alcanza la meta en tres pasos y retrocede cuando se permiten saltos",
     en=("herramienta", "cada paso tiene que avanzar"))
V.fin()
