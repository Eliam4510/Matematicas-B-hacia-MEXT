"""Comprueba claves y prácticas al reconstruir las observaciones individuales."""
import csv
import re
import sys
from pathlib import Path

carpeta = Path(__file__).resolve().parent
raiz = carpeta.parents[2]
sys.path.insert(0, str(raiz / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

def momentos(valores, frecuencias):
    datos = [sp.Integer(x) for x, f in zip(valores, frecuencias) for _ in range(f)]
    media = sum(datos)/len(datos)
    cuadrados = sum((x-media)**2 for x in datos)
    return media, cuadrados/len(datos)


valores = (45, 55, 65, 75, 85)
frecuencias = (3, 6, 4, 2, 1)
mu, var = momentos(valores, frecuencias)
V.clave([mu, var])
V.igual(sum(frecuencias), 16, "total de observaciones del oficial",
        en=("solucion", "total de observaciones"))
u = [sp.Rational(x-65, 10) for x in valores]
V.igual(sum(f*u_i for f,u_i in zip(frecuencias,u)), -8, "suma ponderada de códigos",
        en=("solucion", "suma de los códigos con multiplicidad"))
V.igual(sum(f*u_i**2 for f,u_i in zip(frecuencias,u)), 24, "segundo momento sin normalizar",
        en=("solucion", "se eleva cada código"))
V.igual(mu, 60, "media reconstruida", en=[
    ("solucion", "se restaura origen y escala"), ("solucion", "media de los códigos")])
V.igual(var, 125, "varianza poblacional reconstruida",
        en=("solucion", "por el cuadrado de la escala"))
V.ok(mu < 65, "las frecuencias asimétricas desplazan la media por debajo de 65")

gemela_vals = (23, 35, 47, 59, 71)
gemela_freq = (1, 2, 4, 6, 3)
gm, gv = momentos(gemela_vals, gemela_freq)
V.igual(sum(gemela_freq), 16, "gemela: tamaño de la población",
        en=("respuestas:gemela", "total de observaciones"))
u_gem = tuple(sp.Rational(x-47, 12) for x in gemela_vals)
V.ok(u_gem == (-2,-1,0,1,2), "gemela: codificación de los valores",
     en=("respuestas:gemela", "codificación"))
V.igual(gm, 53, "gemela: media", en=[
    ("respuestas:gemela", "media ponderada de los códigos"),
    ("respuestas:gemela", "se restaura la escala"),
])
V.igual(gv, 180, "gemela: varianza", en=("respuestas:gemela", "la escala interviene"))

v_vals = (11, 17, 23)
v_freq = (1, 2, 1)
mx, vx = momentos(v_vals, v_freq)
my, vy = momentos(tuple(2*x+3 for x in v_vals), v_freq)
V.igual(mx, 17, "variación: media de x", en=("respuestas:variacion", "media de los datos originales"))
V.igual(vx, 18, "variación: varianza de x", en=("respuestas:variacion", "varianza de los datos originales"))
V.igual(my, 37, "variación: media de y", en=("respuestas:variacion", "la misma transformación"))
V.igual(vy, 72, "variación: varianza de y", en=("respuestas:variacion", "se duplican las distancias"))

t_vals, t_freq = (101,103,105,107), (2,3,2,3)
tm, tv = momentos(t_vals,t_freq)
V.ok(tuple(x-104 for x in t_vals) == (-3, -1, 1, 3),
     "transferencia: datos agrupados y centrados", en=("respuestas:transferencia", "frecuencias respectivas"))
V.igual(tm, sp.Rational(521,5), "transferencia: media de diez observaciones", en=[
    ("respuestas:transferencia", "media de las diez diferencias"),
    ("respuestas:transferencia", "se restaura el origen"),
])
V.igual(tv, sp.Rational(124,25), "transferencia: varianza sobre las diez observaciones",
        en=("respuestas:transferencia", "varianza poblacional"))

centro = sp.Symbol("centro", real=True)
datos_c = (8,12,12,12,16,16,16,20)
cuadrados_c = sum((x-centro)**2 for x in datos_c)
V.ok((len(datos_c), sum(datos_c), sum(x**2 for x in datos_c)) == (8,112,1664),
     "tres momentos sin normalizar", en=("respuestas:combinada", "sumas sobre los cuatro"))
V.igual(cuadrados_c, 8*centro**2-224*centro+1664,
        "expansión contrastada con la lista de observaciones",
        en=("respuestas:combinada", "se distribuye el cuadrado"))
V.igual(cuadrados_c, 8*(centro-14)**2+96, "cuadrado completado",
        en=("respuestas:combinada", "se completa el cuadrado"))
V.ok(sp.solve(sp.diff(cuadrados_c, centro), centro) == [14] and
     sp.diff(cuadrados_c, centro, 2) > 0 and cuadrados_c.subs(centro, 14) == 96,
     "vértice y mínimo único", en=[("respuestas:combinada", "alcanza solo")])
media_c, var_c = momentos((8, 12, 16, 20), (1, 3, 3, 1))
minimo_c = cuadrados_c.subs(centro, media_c)
V.ok(media_c == 14 and var_c == 12 and minimo_c == len(datos_c) * var_c == 96,
     "la media minimiza la suma, cuyo valor es el total de datos por la varianza",
     en=("respuestas:combinada", "la varianza es su promedio"))

p, q = sp.symbols("p q", real=True)
freq_i = (2, p, 17, q, 1)
desv_i = tuple(x-20 for x in (12,16,20,24,28))
total_i = sum(freq_i)
m1_i = sum(f*x for f,x in zip(freq_i,desv_i))
m2_i = sum(f*x**2 for f,x in zip(freq_i,desv_i))
V.ok(desv_i == (-8,-4,0,4,8) and total_i == 20+p+q,
     "datos centrados y tamaño de la población", en=("respuestas:inversa", "como origen"))
V.igual(m1_i, -16-4*p+4*q+8, "primer momento centrado",
        en=("respuestas:inversa", "suma ponderada de desviaciones"))
V.igual(m1_i, 4*(q-p-2), "reducción de la primera ecuación",
        en=("respuestas:inversa", "se agrupan constantes"))
V.igual(m2_i, 192+16*(p+q), "segundo momento centrado",
        en=("respuestas:inversa", "igual a varianza por total"))
V.igual(m2_i - 14*total_i, 2*(p+q-44), "reducción de la segunda ecuación",
        en=("respuestas:inversa", r"2(p+q)=88,\quad p+q=44"))
soluciones = sp.solve([m1_i, m2_i - 14*total_i], [p, q], dict=True)
V.ok(soluciones == [{p: 21, q: 23}],
     "solución única y admisible", en=("respuestas:inversa", "el sistema determina"))
solucion = soluciones[0]
freq_reconstruidas = (2, solucion[p], 17, solucion[q], 1)
V.ok(momentos((12, 16, 20, 24, 28), freq_reconstruidas) == (20, 14)
     and total_i.subs(solucion) == 64 and m1_i.subs(solucion) == 0 and m2_i.subs(solucion) == 896,
     "frecuencias reconstruidas producen el total, los momentos centrados y los estadísticos dados",
     en=("respuestas:inversa", "al reconstruir la tabla"))

respuestas = (carpeta / "respuestas.tex").read_text(encoding="utf-8")
practica = (carpeta / "practica.tex").read_text(encoding="utf-8")
numeradas = re.findall(r"\\Valor\{(\d+)\}\{(\$.*?\$|\d+)\}", respuestas)
V.ok([num for num, _ in numeradas] == ["1", "2", "1", "2"]
     and all(V._coincide(valor, tex.strip("$"))
             for valor, (_, tex) in zip((gm, gv, tm, tv), numeradas))
     and r"the mean is \casilla{1} and the population variance is \casilla{2}" in practica,
     "casillas impresas de la gemela y de la transferencia coinciden con las observaciones reconstruidas")
V.ok(r"\text{Frecuencia} & 2 & p & 17 & q & 1" in practica
     and r"media poblacional es $20$ y la varianza es $14$" in practica
     and rf"\Respuesta{{Media ${my}$ y varianza ${vy}$.}}" in respuestas
     and rf"\Respuesta{{$c={media_c}$. El mínimo es ${minimo_c}$ y equivale a $N\sigma^2$" in respuestas
     and rf"\Respuesta{{$p={solucion[p]}$ y $q={solucion[q]}$.}}" in respuestas,
     "respuestas impresas de la variación, la combinada y la inversa coinciden con los cálculos")
with (raiz / "datos" / "problemas.csv").open(encoding="utf-8-sig", newline="") as archivo:
    grupos = [grupo for fila in csv.DictReader(archivo) for grupo in fila["clave"].split(" | ")]
casillas = [valor for grupo in grupos
            for valor in (grupo.split(", ") if re.fullmatch(r"\d+(?:, \d+)+", grupo) else [grupo])]
valores = (gm, gv, my, vy, tm, tv, media_c, minimo_c, solucion[p], solucion[q])
V.ok(not any(V._coincide(valor, casilla) for valor in valores for casilla in casillas),
     "las respuestas numéricas impresas difieren de todas las casillas oficiales")
V.fin()