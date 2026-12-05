"""Verifica la figura y distingue cortes interiores, compartidos y concurrentes."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
R = sp.Rational
p = sp.Point
tex = (Path(__file__).parent / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
numero = r"-?\d*\.?\d+"
coordenada = rf"\(({numero}),({numero})\)"


def puntos_en(fragmento):
    return [p(R(x), R(y)) for x, y in re.findall(coordenada, fragmento)]


escala_x, escala_y = map(R, re.search(rf"\[x=({numero})mm,y=({numero})mm", tex).groups())
cuadro = re.search(r"\\path\[use as bounding box\](.*?);", tex, re.S)[1]
esquina, opuesta = puntos_en(cuadro)
circulo = re.search(r"\\draw\[tinta,[^]]+\](.*?)circle\[radius=([^]]+)mm\];", tex, re.S)
centro, = puntos_en(circulo[1])
radio_mm = R(circulo[2])
marcas = puntos_en(re.search(r"\\foreach \\P in \{([^}]+)\}", tex)[1])
a, b = puntos_en(re.search(r"\\draw\[azul,[^]]+\](.*?);", tex, re.S)[1])
grises = puntos_en(re.search(r"\\draw\[gris60,[^]]+\](.*?);", tex, re.S)[1])
extremos = list(zip(grises[::2], grises[1::2]))
azules = puntos_en(re.search(r"\\fill\[azul\](.*?);", tex, re.S)[1])
nueva = sp.Segment(a, b)
previas = [sp.Segment(*par) for par in extremos]
intersecciones = [nueva.intersection(s) for s in previas]
cortes = sorted((punto for cruce in intersecciones for punto in cruce), key=lambda punto: punto.x)
posiciones = [min(a.x, b.x), *(punto.x for punto in cortes), max(a.x, b.x)]
tramos = list(zip(posiciones, posiciones[1:]))

radio = radio_mm / escala_x
V.ok(escala_x == escala_y and centro == p(0, 0) and radio == 1
     and len(marcas) == len(set(marcas)) == 6 and set(marcas) == {a, b, *grises}
     and all(punto.distance(centro) == radio for punto in marcas),
     "los seis extremos trazados y marcados pertenecen a la circunferencia unitaria del recurso")
V.ok(len(cortes) == len(set(cortes)) == len(azules) == 2 and set(cortes) == set(azules)
     and all(punto.distance(centro) < radio for punto in cortes)
     and (opuesta.x - esquina.x) * escala_x < R(419, 10)
     and esquina.x < -radio < radio < opuesta.x and esquina.y < -radio < radio < opuesta.y,
     "las marcas azules señalan los dos cortes interiores y la caja de la figura cabe en la columna lateral")
V.ok(len(tramos) == len(cortes) + 1 and all(inicio < fin for inicio, fin in tramos),
     "los dos cortes distintos separan tres tramos",
     en=("herramienta", r"Los $k$ cortes interiores dejan $k+1$ tramos"))
firmas = {tuple(sp.sign((inicio + fin) / 2 - corte.x) for corte in cortes) for inicio, fin in tramos}
V.ok(firmas == {(-1, -1), (1, -1), (1, 1)},
     "los tres tramos recorren regiones distintas de la figura")

for inferior, superior in extremos:
    V.ok(inferior.y * superior.y < 0 and nueva.intersection(sp.Segment(inferior, superior)),
         "extremos en arcos opuestos: corte interior")
mismo_arco = sp.Segment(*(max(par, key=lambda punto: punto.y) for par in extremos))
V.ok(all(punto.y > 0 for punto in mismo_arco.points) and not nueva.intersection(mismo_arco),
     "extremos en el mismo arco: el segmento permanece en el semiplano superior")

vertical = sp.Segment(p(0, -1), p(0, 1))
oblicua = sp.Segment(p(-R(3, 5), -R(4, 5)), p(R(3, 5), R(4, 5)))
cortes_concurrentes = [nueva.intersection(s)[0] for s in (vertical, oblicua)]
V.ok(cortes_concurrentes == [p(0, 0), p(0, 0)] and 1 + len(set(cortes_concurrentes)) == 2,
     "contraejemplo: dos cuerdas anteriores concurrentes producen un solo corte en la nueva")
frontera = sp.Segment(a, p(0, 1))
V.ok(nueva.intersection(frontera) == [a] and a.dot(a) == 1,
     "contraejemplo: un extremo común puede ser intersección sin ser un corte interior")

# Una trayectoria dentro del disco esquiva el extremo de un segmento interior.
corte_corto = sp.Segment(p(-R(1, 2), 0), p(R(1, 2), 0))
desvio = [p(0, R(1, 4)), p(R(3, 4), 0), p(0, -R(1, 4))]
V.ok(all(q.dot(q) < 1 for q in desvio)
     and desvio[0].y > 0 > desvio[-1].y
     and all(not corte_corto.intersection(sp.Segment(a, b))
             for a, b in zip(desvio, desvio[1:])),
     "un segmento interior admite un desvío dentro del disco entre sus dos lados")

V.fin()
