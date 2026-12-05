"""Verifica la codificación y el segundo momento con pesos simbólicos."""
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

c, h, u1, u2 = sp.symbols("c h u_1 u_2", real=True)
f1, f2 = sp.symbols("f_1 f_2", positive=True)
f, u = (f1, f2), (u1, u2)
x = tuple(c+h*ui for ui in u)
n = sum(f)
codigos = sum(fi*ui for fi,ui in zip(f,u))
u_media = codigos/n
suma_x = sum(fi*xi for fi,xi in zip(f,x))
media = suma_x/n
V.igual(suma_x, c*n+h*codigos, "suma de la codificación",
        en=("herramienta", "distribución de la suma"))
V.igual(media, c+h*u_media, "transformación de la media",
        en=("herramienta", r"$\mu=c+h\bar u$"))
V.ok(all(sp.simplify(xi-media-h*(ui-u_media)) == 0 for xi,ui in zip(x,u)),
     "las desviaciones se escalan y el origen se cancela",
     en=("herramienta", "se cancela al centrar"))
cuadrados = sum(fi*ui**2 for fi,ui in zip(f,u))
centrados = sum(fi*(ui-u_media)**2 for fi,ui in zip(f,u))
V.igual(centrados, cuadrados-2*u_media*codigos+n*u_media**2,
        "desarrollo de los cuadrados", en=[
            ("herramienta", "se desarrolla el cuadrado"),
            ("herramienta", r"-2\bar u\sum"),
        ])
V.igual(centrados, cuadrados-n*u_media**2, "reducción al segundo momento",
        en=("herramienta", r"$\sum_i f_i u_i=N\bar u$"))
varianza = sum(fi*(xi-media)**2 for fi,xi in zip(f,x))/n
V.igual(varianza, h**2*(cuadrados/n-u_media**2), "varianza codificada",
        en=("herramienta", "se restaura la escala"))
poblacion = (0, 2)
total_poblacion = len(poblacion)
media_poblacion = sp.Rational(sum(poblacion), total_poblacion)
suma_cuadrados = sum((x - media_poblacion)**2 for x in poblacion)
varianza_poblacion = suma_cuadrados / total_poblacion
V.ok(media_poblacion == 1 and suma_cuadrados == 2 and varianza_poblacion == 1
     and suma_cuadrados / (total_poblacion - 1) == 2,
     "para la población [0, 2] se obtiene 1 al dividir entre N y 2 entre N-1")
muestras = list(product(poblacion, repeat=2))


def varianza_muestral(muestra):
    media_muestral = sp.Rational(sum(muestra), len(muestra))
    return sum((valor-media_muestral)**2 for valor in muestra)/(len(muestra)-1)


V.igual(sum(map(varianza_muestral, muestras))/len(muestras), varianza_poblacion,
        "para dos extracciones independientes de [0, 2], el estimador tiene media uno")
muestras_dependientes = [(valor, valor) for valor in poblacion]
V.igual(sum(map(varianza_muestral, muestras_dependientes))/len(muestras_dependientes), 0,
        "contraejemplo: con dos observaciones iguales, el estimador siempre da cero")
V.fin()