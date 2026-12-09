"""Verifica las reglas y los cuatro problemas del repaso 7.7."""
import re
import sys
from itertools import combinations
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import comun as C  # noqa: E402
from verif import Item, sp, _grupo  # noqa: E402

V = Item(__file__)
x, t = V.simbolos("x t")
sol = "respuestas_dia7"


def norm(s):
    """Texto sin espacios, `\\,`, `\\!` ni `~`, para comparar fragmentos entre archivos."""
    return re.sub(r"\s+|\\,|\\!|~", "", s)


# «Lo esencial» sincronizado con las piezas de la semana: cada hipótesis de una regla aparece en la
# regla y en su fuente (la Herramienta y la solución del oficial que la usa). Un par (regla, fuente)
# recoge la misma hipótesis cuando la redacción difiere; si la fuente cambia, la comprobación falla.
dia7 = Path(__file__).with_name("dia7.tex").read_text(encoding="utf-8")
esencial_tex = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
entradas = [norm(_grupo(esencial_tex, m.end() - 1)[0]) for m in re.finditer(r"\\Esencial\{", esencial_tex)]
V.ok(8 <= len(entradas) <= 12, f"«Lo esencial» lleva {len(entradas)} reglas (8–12)")
H = lambda c: (C.CONTENIDO / "herramientas" / c / "herramienta.tex").read_text(encoding="utf-8")  # noqa: E731
S = lambda i: (C.CONTENIDO / "oficiales" / i / "solucion.tex").read_text(encoding="utf-8")  # noqa: E731
COPIAS = [
    (0, "CAL.VOLSEC", H("CAL.VOLSEC") + S("B2017-3"),
     [("planos perpendiculares al eje $x$", "perpendiculares al eje de integración"),
      ("tienen área continua $A(x)$", r"continua en $[p, q]$"),
      ("comprendido entre los planos extremos", "Si el sólido está entre los planos"),
      (r"$\int_a^b A(x)\,dx$", r"V = \int_a^b A(t)\,dt")]),
    (1, "CAL.PARAM", H("CAL.PARAM") + S("B2020-3"),
     [r"y $x'\ne 0$, la pendiente es $y'/x'$",
      "de clase $C^1$ y estrictamente monótona",
      ("e $y$ continua", "e $y$ es continua"),
      (r"$\lvert y\rvert", r"la altura $\lvert y\rvert$"),
      r"\lvert x'\rvert",
      ("se pide su unión", "se mide su unión"),
      ("la parte común se cuenta una vez", "parte común se cuenta una sola vez"),
      "entre dos ramas no negativas",
      ("la altura superior menos la inferior", "se resta la altura de la rama inferior de la superior"),
      "en el tramo común"]),
    (2, "VEC.PARAL", H("VEC.PARAL") + S("B2023-1-6"),
     ["vectores no nulos del plano",
      ("paralelos si y solo si su determinante es nulo", r"$u_1 v_2 - u_2 v_1 = 0$"),
      ("perpendiculares si y solo si su producto escalar es nulo",
       r"$\vec{u} \perp \vec{v}$ si y solo si $\vec{u} \cdot \vec{v} = 0$")]),
    (3, "VEC.PARAL (alineación)", H("VEC.PARAL") + S("B2006-1-4"),
     [(r"Para puntos distintos $\mathrm{A}$ y $\mathrm{B}$", r"si $\mathrm{A} \neq \mathrm{B}$"),
      r"$\mathrm{C}$ está en la recta $\mathrm{AB}$ si y solo si $\overrightarrow{\mathrm{AC}}=t\,\overrightarrow{\mathrm{AB}}$ para algún",
      ("también en el espacio", "vectores no nulos del plano o del espacio"),
      (r"Una componente no nula de $\overrightarrow{\mathrm{AB}}$ fija $t$",
       "en la que la dirección no sea nula, fija $t$")]),
    (4, "CPX.OPER", H("CPX.OPER") + S("B2018-1-5"),
     ["Si $z^n = 1$",
      ("$z^{k+n} = z^k$ para todo entero $k$", "$z^{qn + r} = z^r$ para todo entero $q$"),
      (r"Si además $z \ne 1$", r"si $z \neq 1$"),
      "$n$ potencias consecutivas"]),
    (5, "VEC.AREAS", H("VEC.AREAS") + S("B2009-3"),
     [r"Si $\mathrm{P}$ es interior a",
      r"triángulo no degenerado $\mathrm{ABC}$, su vector de posición es",
      "suma ponderada de los",
      ("el área del triángulo formado por $\\mathrm{P}$ y el lado opuesto", "pesa el área del triángulo opuesto"),
      r"por el área de $\mathrm{ABC}$"]),
    (6, "CPX.MOD", H("CPX.MOD") + S("B2024-1-4"),
     ["plano complejo",
      (r"su distancia es $\lvert z - u\rvert$", "$|z-w|$ es la distancia entre $z$ y $w$"),
      ("Para $r > 0$", "con $r>0$"),
      "la circunferencia de centro $u$"]),
    (7, "CPX.MOD (dos circunferencias)", H("CPX.MOD") + S("B2024-1-4"),
     ["centros distintos", "radios positivos $r$ y $R$", "tienen un único punto común",
      "r + R$ (tangencia exterior)", "(tangencia interior)",
      (r"dos puntos comunes si $\lvert r - R\rvert < d < r + R$", "dos soluciones si $|r-R|<d<r+R$"),
      ("ninguno en los demás casos", "ninguna si $d$ queda fuera de ese intervalo cerrado")]),
    (8, "CMB.PERM", H("CMB.PERM") + S("B2015-1-5"),
     ["con cifras prescritas", "la diferencia al sustraendo", "desde las unidades",
      ("se conservan las cifras ya usadas y el acarreo", "conservar las cifras usadas y el acarreo"),
      ("se excluye el cero inicial", "ningún orden deja un cero inicial")]),
    (9, "CMB.GRAFO", H("CMB.GRAFO") + S("B2016-1-5"),
     [("Con inicio fijo y repeticiones permitidas", "Con un inicio fijo, repeticiones permitidas"),
      ("los recorridos de $k-1$ pasos", "los recorridos de $j-1$ pasos"),
      "se prohíbe repetir vértices",
      ("el avance de la red no lo impide por sí solo", "el avance por columnas no es forzoso"),
      "registrar también los vértices",
      ("Un cruce sin vértice no permite cambiar de arista", "prohíbe cambiar de arista en un cruce")]),
    (10, "CMB.PASCAL", H("CMB.PASCAL") + S("B2019-2"),
     [("$T_{i,0}=T_{0,j}=1$", "$T(a,0)=T(0,b)=1$"),
      (r"para $i,j\ge 0$", r"índices enteros $a,b\geq 0$"),
      ("$T_{i,j}=T_{i-1,j}+T_{i,j-1}$", "la suma de las dos vecinas inmediatas $T(a-1,b)$ y $T(a,b-1)$"),
      (r"$T_{i,j}=\binom{i+j}{i}$", r"T(a,b)=\binom{a+b}{a}"),
      ("cuenta los caminos con $i$ pasos al este y $j$ al norte", "Los índices cuentan pasos a partir del origen")]),
    (11, "CMB.CUERDAS", H("CMB.CUERDAS") + S("B2015-2"),
     ["una cuerda nueva", "$k+1$ regiones", "$k$ puntos de corte",
      ("interiores distintos", "distintos en su interior"),
      "Dos cuerdas con cuatro extremos distintos se",
      "si y solo si sus extremos se alternan en la circunferencia"]),
]
V.ok([idx for idx, *_ in COPIAS] == list(range(len(entradas))),
     f"cada una de las {len(entradas)} reglas de «Lo esencial» tiene su lista de hipótesis a comprobar")
for idx, nombre, fuente, pares in COPIAS:
    nf = norm(fuente)
    pares = [(p, p) if isinstance(p, str) else p for p in pares]
    falt_regla = [e for e, _ in pares if norm(e) not in entradas[idx]]
    falt_fuente = [f for _, f in pares if norm(f) not in nf]
    V.ok(not falt_regla and not falt_fuente,
         f"«Lo esencial» {idx + 1} ({nombre}): {len(pares)} hipótesis presentes en la regla y en su fuente"
         + (f" · faltan en la regla: {falt_regla}" if falt_regla else "")
         + (f" · faltan en la fuente: {falt_fuente}" if falt_fuente else ""))

# Diferencias de redacción que no cambian la regla.
# Con n = 1, z^n = 1 solo admite z = 1: la periodicidad vale y la suma con z ≠ 1 queda vacía (la Herramienta pide n ≥ 2).
w = sp.Symbol("w")
V.ok([len(sp.solveset(w**n - 1, w, sp.S.Complexes) - {1}) for n in range(1, 5)] == [0, 1, 2, 3],
     "Raíces de la unidad: solo con n ≥ 2 hay soluciones z ≠ 1, así que «n ≥ 1» no añade casos con z ≠ 1")
# La recurrencia de Pascal con bordes unitarios da los binomiales; un obstáculo en la retícula la rompe.
tabla = {}
for i in range(9):
    for j in range(9):
        tabla[i, j] = 1 if i == 0 or j == 0 else tabla[i - 1, j] + tabla[i, j - 1]
bloqueado = {(1, 1)}
caminos_obst = {}
for i in range(3):
    for j in range(3):
        caminos_obst[i, j] = (0 if (i, j) in bloqueado else 1 if (i, j) == (0, 0)
                              else caminos_obst.get((i - 1, j), 0) + caminos_obst.get((i, j - 1), 0))
V.ok(all(tabla[i, j] == comb(i + j, i) for i in range(9) for j in range(9))
     and caminos_obst[2, 2] == 2 != comb(4, 2),
     "Pascal: la tabla con bordes unitarios es binomial; con el punto (1, 1) bloqueado hay 2 caminos a (2, 2) y no 6")

# Curva y volumen. La integración en x confirma la sustitución en t.
abscisa, altura = 3 * t, 4 - t**2
dx, dy = sp.diff(abscisa, t), sp.diff(altura, t)
parametro = sp.solve(abscisa - 3, t)
y_cartesiana = altura.subs(t, sp.solve(abscisa - x, t)[0])
V.ok(parametro == [1] and dx == 3 and dy == -2 * t
     and (dy / dx).subs(t, parametro[0]) == sp.diff(y_cartesiana, x).subs(x, 3) == -sp.Rational(2, 3),
     "Mixto 1(a): parámetro y pendiente comprobados en las dos representaciones",
     en=(sol, r"En $x=3$ se tiene $t=1$"))

area = altura**2
primitiva = 16*t - 8*t**3/3 + t**5/5
V.ok(sp.solveset(altura >= 0, t, sp.S.Reals) == sp.Interval(-2, 2)
     and sp.expand(sp.diff(primitiva, t) - area) == 0 and area.subs(t, -t) == area,
     "Mixto 1(b): cortes, área del cuadrado y primitiva",
     en=[(sol, "La curva está sobre el eje"), (sol, "integrando par")])
volumen = sp.integrate(y_cartesiana**2, (x, -6, 6))
V.ok(volumen == sp.integrate(area * dx, (t, -2, 2)) == sp.Rational(512, 5)
     and volumen == 6 * primitiva.subs(t, 2)
     and sp.integrate(area, (t, -2, 2)) == sp.Rational(512, 15),
     "Mixto 1(b): el espesor en x multiplica por tres el resultado en t",
     en=[(sol, "sustitución $dx=3"), (sol, r"\Sig{=\dfrac{512}{5}}")])

# Áreas por determinantes; la intersección se confirma con las ecuaciones cartesianas.
za, zb, zc = 1 + sp.I, 7 + sp.I, 1 + 7 * sp.I


def area_doble(a, b, c):
    return abs(sp.im(sp.conjugate(b - a) * (c - a)))


zp = sp.expand((2*za + 3*zb + zc) / 6)
areas = [area_doble(zp, b, c) for b, c in ((zb, zc), (zc, za), (za, zb))]
V.ok(zp == 4 + 2*sp.I and areas == [12, 18, 6] and sum(areas) == area_doble(za, zb, zc),
     "Mixto 2(a): posición de P y razón de áreas opuestas comprobadas por determinantes",
     en=(sol, "pesos normalizados"))
zq = sp.expand((3*zb + zc) / 4)
q_cart = sp.solve([x + t - 8, 3*(t - 1) - (x - 1)], [x, t])
V.ok(zq == q_cart[x] + sp.I*q_cart[t] == (11 + 5*sp.I)/2
     and sp.expand(za/3 + 2*zq/3) == zp,
     "Mixto 2(a): Q pertenece a BC y a AP",
     en=[(sol, "división interior del lado"), (sol, "colinealidad")])
desplazamiento = sp.expand(zq - zp)
V.ok(desplazamiento == (3 + sp.I)/2 and abs(desplazamiento) == sp.sqrt(10)/2
     and abs(zp - za) / abs(desplazamiento) == 2,
     "Mixto 2(b): módulo de PQ y razón AP:PQ",
     en=[(sol, "segmentos de una misma recta"), (sol, "módulo de la diferencia"),
         (sol, r"\Sig{=\left\lvert")])

# Recuento directo por secuencias de pasos y comprobación por elección de huecos.
caminos = [posiciones for posiciones in combinations(range(12), 4)
           if all(fin - inicio > 1 for inicio, fin in zip(posiciones, posiciones[1:]))]
V.ok(len(caminos) == comb(9, 4) == 126,
     "Mixto 3(a): enumerar caminos sin dos pasos norte seguidos confirma los nueve huecos",
     en=[(sol, "cada posición corresponde a una abscisa distinta"), (sol, r"\binom{9}{4}=126")])
norte_final = sum(posiciones[-1] == 11 for posiciones in caminos)
V.ok(norte_final == comb(8, 3) == 56 and len(caminos) - norte_final == comb(8, 4) == 70,
     "Mixto 3(b): ocupar el último hueco da los caminos que terminan al norte",
     en=(sol, r"\binom{8}{3}=56"))

# Las aristas paralelas distinguen recorridos, y el regreso a a repite su vértice.
aristas = (("a", "b"), ("a", "b"), ("b", "a"))
primer_paso = [(indice, destino) for indice, (origen, destino) in enumerate(aristas) if origen == "a"]
vueltas = [(paso, indice) for paso, visitado in primer_paso
           for indice, (origen, destino) in enumerate(aristas) if origen == visitado and destino == "a"]
sin_repeticion = [(paso, indice) for paso, visitado in primer_paso
                  for indice, (origen, destino) in enumerate(aristas)
                  if origen == visitado and destino not in {"a", visitado}]
reglas = Path(__file__).with_name("dia7.tex").read_text(encoding="utf-8")
V.ok(vueltas == [(0, 2), (1, 2)] and not sin_repeticion
     and "repeticiones permitidas, se cuentan secuencias de aristas" in reglas
     and "registrar también los vértices visitados" in reglas
     and "Un cruce sin vértice no permite cambiar de arista" in reglas,
     "Regla de la red: dos pasos por aristas paralelas dan dos regresos y ninguno evita repetir vértices")

# Enumerar cruces por alternancia para contrastar las combinaciones.
cuerdas = list(combinations(range(1, 8), 2))
omitida = (1, 4)
cruces = [(u, v) for u, v in combinations(cuerdas, 2)
          if u[0] < v[0] < u[1] < v[1] or v[0] < u[0] < v[1] < u[1]]
cortes_omitida = sum(omitida in par for par in cruces)
regiones_con_omision = 1 + (len(cuerdas) - 1) + (len(cruces) - cortes_omitida)
V.ok(len(cuerdas) == comb(7, 2) == 21 and len(cruces) == comb(7, 4) == 35
     and 1 + len(cuerdas) + len(cruces) == 57,
     "Mixto 4: segmentos, pares que se cruzan y regiones con todas las cuerdas",
     en=[(sol, "sin concurrencias triples"), (sol, "una región inicial")])
V.ok(cortes_omitida == 2*3 == 6 and 57 - cortes_omitida == 51
     and 57 - (cortes_omitida + 1) == regiones_con_omision == 50,
     "Mixto 4: quitar la cuerda elimina seis cruces y siete regiones",
     en=[(sol, "alternancia de extremos"), (sol, "incremento de la última cuerda")])

# Casos frontera de las reglas no ejercitadas directamente en el mixto.
V.ok(sp.Matrix([[2, 3], [4, 6]]).det() == 0 and sp.Matrix([2, 3]).dot(sp.Matrix([-3, 2])) == 0
     and sp.Matrix([0, 0]).dot(sp.Matrix([2, 3])) == 0,
     "Vectores: el vector nulo también anula el producto escalar y carece de dirección")
V.ok(sp.I**4 == 1 and all(sp.I**(k+4) == sp.I**k for k in range(-3, 0))
     and sum(sp.I**k for k in range(4)) == 0 and sum(1**k for k in range(4)) == 4,
     "Raíces de la unidad: el caso z = 1 conserva el período y cambia la suma")
V.ok(abs((4 + 5*sp.I) - (1 + sp.I)) == 5
     and sp.solveset(sp.Abs(x - 1), x, sp.S.Reals) == {1},
     "Módulo: el radio cero fija solo el centro")
V.ok(divmod(8 + 7, 10) == (1, 5) and divmod(1 + 2 + 1, 10) == (0, 4)
     and 45 - 18 == 27 and 35 - 18 != 27,
     "Cifras: sumar 27 a 18 exige conservar el acarreo para reconstruir 45")

razon = abs(zp - za) / abs(desplazamiento)
valores = (
    ((dy / dx).subs(t, parametro[0]), volumen),
    (zp, zq, f"{razon}:1", abs(desplazamiento)),
    (len(caminos), norte_final),
    (regiones_con_omision,),
)
respuestas = Path(__file__).with_name("respuestas_dia7.tex").read_text(encoding="utf-8")
# Las respuestas se escriben en una sola línea y solo sus fragmentos matemáticos son resultados.
bloques = re.findall(r"\\begin\{SolucionIntercalado\}\{(\d+)\}.*?^\\Respuesta\{([^\n]*)\}$", respuestas, re.M | re.S)
V.ok([int(numero) for numero, _ in bloques] == list(range(1, 5)),
     "el solucionario imprime una respuesta para cada intercalado en orden")
for (numero, bloque), calculados in zip(bloques, valores):
    impresos = [texto.rsplit("=", 1)[-1] for texto in re.findall(r"\$([^$]+)\$", bloque)]
    V.ok(len(impresos) == len(calculados)
         and all(V._coincide(calculado, impreso) for calculado, impreso in zip(calculados, impresos)),
         f"Mixto {numero}: todos los resultados impresos coinciden con los valores calculados")

claves = []
for fila in C.leer_csv(C.DATOS / "problemas.csv"):
    separador = r"[|,]" if fila["id"] == "B2015-2" else r"\||\bor\b"
    claves.extend(casilla.rsplit("=", 1)[-1].strip()
                  for casilla in re.split(separador, fila["clave"]))
V.ok(not any(V._coincide(valor, casilla)
             for calculados in valores for valor in calculados for casilla in claves),
     "ninguna respuesta calculada e impresa coincide con una casilla oficial")

V.fin()
