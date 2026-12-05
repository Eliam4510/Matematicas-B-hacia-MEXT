import csv
import re
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)


def probar(archivo, condicion, mensaje, *fragmentos):
    V.ok(condicion, mensaje, en=[(archivo, f) for f in fragmentos])


a, x, y = sp.symbols("a x y", real=True)
d = sp.symbols("d", positive=True)


def ecuaciones(r, R, distancia):
    return x**2 + y**2 - r**2, (x-distancia)**2 + y**2 - R**2


def unica(r, R, distancia, parametro):
    eq1, eq2 = ecuaciones(r, R, distancia)
    corte = sp.solve(eq2-eq1, x)[0]
    altura = sp.factor(-eq1.subs({x:corte, y:0}))
    return set(sp.solve(sp.together(altura).as_numer_denom()[0], parametro))


soluciones = sorted(unica(1, 5, sp.sqrt(2)*d, d))
V.clave(soluciones, orden_libre=True)
probar("solucion", sp.sqrt(d**2+d**2) == sp.sqrt(2)*d
       and soluciones == [2*sp.sqrt(2), 3*sp.sqrt(2)]
       and [d0*sp.sqrt(2) for d0 in soluciones] == [4, 6],
       "el cálculo cartesiano confirma las dos tangencias y los dos valores positivos",
       "$|z|=1$ y", "a^{2}+a^{2}", "$d=5-1", r"a=\dfrac{4}")
solucion_tex = (CARPETA / "solucion.tex").read_text(encoding="utf-8")
nota = re.search(r"\\Respuesta\[([^\]]+)\]", solucion_tex)
V.ok(float(V.fila["puntos"]) == 2*5 and "cualquier orden" in V.fila["respuesta_oficial"]
     and nota is not None and "ambos órdenes" in nota[1] and "5 puntos" in nota[1],
     "la nota de la respuesta reproduce el orden libre y los puntos de la clave oficial")
eq1, eq2 = ecuaciones(1, 5, d)
corte = sp.solve(eq2-eq1, x)[0]
altura = sp.factor(1-corte**2)
probar("solucion", sp.expand(eq2-eq1) == d**2-2*d*x-24 and sp.simplify(corte-(d**2-24)/(2*d)) == 0
       and sp.expand(4*d**2*altura + (d-6)*(d-4)*(d+4)*(d+6)) == 0 and sorted(sp.solve(altura,d)) == [4,6],
       "la altura factorizada demuestra los tres regímenes y los bordes",
       "$0<d<4$", "$4<d<6$", "$X^{2}+Y^{2}=1$", "$d^{2}-2dX=24$",
       "$X=(d^{2}-24)/(2d)$", "$Y^{2}=1-X^{2}$", r"$Y=0$ y $X=\pm1$")
probar("solucion", sp.solve((d-1)**2-25,d)==[6] and sp.solve((d+1)**2-25,d)==[4],
       "al sustituir X=1 y X=−1 se recuperan los centros separados 6 y 4",
       "$(d-1)^2=25$", "$d=6$ o $d=4$")
V.ok(sp.solve(ecuaciones(1,5,4),(x,y))==[(-1,0)] and sp.solve(ecuaciones(1,5,6),(x,y))==[(1,0)],
     "el punto cambia de lado al pasar de contacto interior a exterior")
figura = (CARPETA / "figuras/solucion.tex").read_text(encoding="utf8")
puntos = re.findall(r"\\coordinate \((O|Beta|T)\) at \(([-\d]+),0\)", figura)
radios = [sp.Rational(v) for v in re.findall(r"\\draw.*circle\[radius=([.\d]+)mm\]", figura)]
V.ok(puntos == [("O","0"),("Beta","6"),("T","1"),("O","0"),("Beta","4"),("T","-1")]
     and [rr / sp.Rational("1.7") for rr in radios] == [1,5,1,5]
     and "arriba, contacto exterior ($d=6$)" in solucion_tex
     and "abajo, contacto interior ($d=4$)" in solucion_tex,
     "figura a escala: centros y tangencias coinciden con el pie y los resultados")
V.ok(figura.count(r"at (O) {$0$}") == figura.count(r"at (Beta) {$\beta$}") == 2,
     "las dos configuraciones rotulan ambos centros")

gemela = unica(2,9,d*sp.sqrt(2),d)
probar("respuestas:gemela", gemela == {7*sp.sqrt(2)/2, 11*sp.sqrt(2)/2}
       and {val*sp.sqrt(2) for val in gemela} == {7,11},
       "gemela: las ecuaciones cartesianas confirman las dos tangencias",
       "$d="+r"\sqrt{a^2+a^2}", "$d=9-2=7$", "$d=9+2=11$", "$a=7/")
variacion = unica(2, 5, sp.sqrt((a-23)**2+9), a)
probar("respuestas:variacion", variacion == {23-2*sp.sqrt(10), 23, 23+2*sp.sqrt(10)}
       and {(a0-23)**2+9 for a0 in variacion} == {9, 49},
       "variación: distancia mínima tres, con tres posiciones tangentes",
       r"|\beta|=\sqrt{(a-23)^2+9}", "$d=5-2=3$", "$(a-23)^2+9=9$", "$(a-23)^2+9=49$", r"$a=23\pm 2\sqrt{10}$")
transferencia = sp.solve(ecuaciones(13,5,12),(x,y))
probar("respuestas:transferencia", transferencia == [(12,-5),(12,5)]
       and sp.expand(ecuaciones(13,5,12)[0]-ecuaciones(13,5,12)[1]) == 24*x-288,
       "transferencia: solución de las dos distancias y recta común",
       "$x^2+y^2=169$", "$24x-144=169-25=144$", "$24x=288$", r"$y^2=25$, de donde $y=\pm5$")
with (RAIZ / "datos/problemas.csv").open(encoding="utf-8-sig") as archivo:
    casillas = [tex for fila in csv.DictReader(archivo) for tex in fila["clave"].split(" | ") if tex]
com = "respuestas:combinada"
e1, e2 = ecuaciones(1, 4, d)
x_corte = sp.solve(e2 - e1, x)[0]
y_cuadrado = -e1.subs({x: x_corte, y: 0})
positivos = sp.Interval.open(0, sp.oo)
secantes = sp.solve_univariate_inequality(y_cuadrado > 0, d, relational=False, domain=positivos)
secantes_a = sp.solve_univariate_inequality(
    y_cuadrado.subs(d, sp.sqrt(2) * d) > 0, d, relational=False, domain=positivos
)
probar(com, sp.Abs(d + d * sp.I) == sp.sqrt(2) * d and secantes == sp.Interval.open(3, 5),
       "la altura común es positiva exactamente entre las dos tangencias",
       r"$d=|\beta|=a\sqrt{2}$", r"$4-1<d<4+1$")
probar(com, secantes_a == sp.Interval.open(3 * sp.sqrt(2) / 2, 5 * sp.sqrt(2) / 2)
       and all(len(sp.solve(ecuaciones(1, 4, extremo), (x, y))) == 1 for extremo in (3, 5))
       and len(sp.solve(ecuaciones(1, 4, 4), (x, y))) == 2,
       "el intervalo es abierto y las intersecciones tienen alturas opuestas",
       r"$3<a\sqrt{2}<5$", r"3\sqrt{2}}{2}<a", "Las dos posiciones")

a_ortogonal = sp.sqrt(34) / 2
d_ortogonal = sp.sqrt(2) * a_ortogonal
intersecciones = sp.solve(ecuaciones(1, 4, d_ortogonal), (x, y))
probar(com, d_ortogonal**2 == 17 and secantes.contains(d_ortogonal)
       and len(intersecciones) == 2 and all(xx*(xx-d_ortogonal) + yy**2 == 0 for xx, yy in intersecciones),
       "en los dos puntos de corte los radios tienen producto escalar cero",
       r"girar ambas rectas $90^\circ$", r"d^2=1^2+4^2=17",
       r"2a^2=17 \iff a=\dfrac{\sqrt{34}}{2}", r"3<\sqrt{17}<5")

rho = sp.symbols("rho", positive=True)
d_fijo = sp.sqrt(6)
radios = unica(1, rho, d_fijo, rho)
inv = "respuestas:inversa"
probar(inv, sp.Abs(sp.sqrt(3) * (1 + sp.I)) == d_fijo,
       "la distancia del origen al centro fijo es raíz de seis", r"$d=|\beta|=\sqrt{6}$")
probar(inv, sp.solve(1 + rho - d_fijo, rho) == [d_fijo - 1]
       and sp.solve((rho - 1)**2 - d_fijo**2, rho) == [d_fijo + 1]
       and radios == {d_fijo - 1, d_fijo + 1},
       "el cálculo cartesiano confirma que solo un radio de cada tipo da un punto",
       r"$1+\rho=\sqrt{6}$", r"$|\rho-1|=\sqrt{6}$")
probar(inv, sp.solve(ecuaciones(1, d_fijo - 1, d_fijo), (x, y)) == [(1, 0)]
       and sp.solve(ecuaciones(1, d_fijo + 1, d_fijo), (x, y)) == [(-1, 0)],
       "el punto de contacto cambia de lado y los centros permanecen separados",
       "Los centros son distintos")
puntos_transferencia = [f"({xx},{yy})" for xx, yy in transferencia]
valores = [*gemela, *variacion, *puntos_transferencia, *radios, secantes_a.start, secantes_a.end, a_ortogonal]
repetidos = [(v, tex) for v in valores for tex in casillas if V._coincide(v, tex)]
V.ok(not repetidos, f"cada valor de práctica difiere de las casillas oficiales: {repetidos}")
V.fin()
