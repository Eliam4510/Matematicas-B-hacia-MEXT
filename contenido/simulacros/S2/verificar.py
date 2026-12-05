"""Recalcula las claves del simulacro; no imprime el contenido."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif_simulacro import Simulacro, sp


V = Simulacro(__file__)
x, t = sp.symbols("x t", real=True)


def clave(problema, unidades):
    for indice, valores in enumerate(unidades, start=1):
        V.clave(f"Q {problema} ({indice})", valores)


# Q 1
k, h = sp.symbols("k h", real=True)
vertice = 3
punto_1, valor_1 = 4, -1
punto_2, valor_2 = -1, -31
cuadratica = k * (x - vertice)**2 + h
datos = [cuadratica.subs(x, punto_1) - valor_1, cuadratica.subs(x, punto_2) - valor_2]
ajuste = sp.solve(datos, (k, h), dict=True)
V.ok(len(ajuste) == 1, "Q 1: los datos fijan una única cuadrática")
V.ok(abs(punto_1 - vertice) != abs(punto_2 - vertice) and punto_1 != 0 and punto_2 != 0,
     "Q 1: los dos puntos están a distinta distancia del eje y ninguno es x = 0")
q = sp.Poly(cuadratica.subs(ajuste[0]), x)
V.ok(q.LC() < 0, "Q 1: la curvatura es compatible con el máximo")
V.ok(sp.solveset(q.diff().as_expr(), x, sp.S.Reals) == sp.FiniteSet(vertice),
     "Q 1: hay un solo punto estacionario en el eje indicado")
V.ok(q.eval(punto_1) == valor_1 and q.eval(punto_2) == valor_2,
     "Q 1: la cuadrática desarrollada toma los dos valores dados")
A, B, C = q.all_coeffs()
V.ok(C < 0, "Q 1: el término constante es negativo, como el signo impreso en la plantilla")
clave(1, [[-A, B, -C], [q.eval(vertice)]])


# Q 2
a = sp.Symbol("a", rational=True)
divisor = x**2 - 3*x - 2
polinomio = x**3 + (a - 2)*x**2 + x + 7
raices = sp.solve(divisor, x)
V.ok(len(raices) == 2 and all(r.is_real and r.is_irrational for r in raices),
     "Q 2: la ecuación tiene dos raíces reales irracionales")
resto = sp.Poly(sp.rem(polinomio, divisor, x), x)
V.ok(resto.degree() == 1, "Q 2: la reducción es lineal antes de fijar el parámetro")
parametros = sp.solveset(resto.nth(1), a, sp.S.Rationals)
V.ok(isinstance(parametros, sp.FiniteSet) and len(parametros) == 1,
     "Q 2: el coeficiente variable se anula para un único racional")
parametro = next(iter(parametros))
racionales = {sp.simplify(polinomio.subs({x: r, a: parametro})) for r in raices}
V.ok(len(racionales) == 1 and all(v.is_rational for v in racionales),
     "Q 2: las dos sustituciones dan el mismo racional")
clave(2, [[parametro], [racionales.pop()]])


# Q 3
centro = 6
cuadratica3 = x**2 - 5*x - 24
solucion = sp.solve_univariate_inequality(cuadratica3 < 0, x, relational=False)
V.ok(isinstance(solucion, sp.Interval) and solucion.left_open and solucion.right_open,
     "Q 3: la desigualdad determina un intervalo abierto")
u, v = solucion.start, solucion.end
V.ok(u < centro < v and centro - u != v - centro,
     "Q 3: el centro está dentro del intervalo y no es su punto medio")
V.ok(len({abs(u), abs(v), centro - u, v - centro}) == 4,
     "Q 3: los extremos y las dos distancias son cuatro números distintos")
radio = sp.Symbol("radio", positive=True)
semirrecta = sp.Interval.open(0, sp.oo)

# Suficiente: (c - a, c + a) dentro de {Q < 0}. Como Q es estrictamente convexa, Q < 0 en todo
# el intervalo abierto si y solo si Q <= 0 en sus dos extremos.
suficiente = sp.Intersection(
    sp.solve_univariate_inequality(cuadratica3.subs(x, centro - radio) <= 0, radio, relational=False),
    sp.solve_univariate_inequality(cuadratica3.subs(x, centro + radio) <= 0, radio, relational=False),
    semirrecta)
# Necesaria: {Q < 0} = (u, v) dentro de (c - a, c + a). La función a² - (x - c)² es cóncava, así que es
# positiva en (u, v) si y solo si no es negativa en u ni en v.
necesaria = sp.Intersection(
    sp.solve_univariate_inequality(radio**2 - (u - centro)**2 >= 0, radio, relational=False),
    sp.solve_univariate_inequality(radio**2 - (v - centro)**2 >= 0, radio, relational=False),
    semirrecta)
V.ok(isinstance(suficiente, sp.Interval) and isinstance(necesaria, sp.Interval),
     "Q 3: las desigualdades de inclusión dan un solo intervalo de radios en cada caso")


def entorno(valor):
    return sp.Interval.open(centro - valor, centro + valor)


rejilla = [sp.Rational(n, 4) for n in range(1, 81)]
V.ok(all((entorno(r).is_subset(solucion)) == (r in suficiente) for r in rejilla),
     "Q 3: para 80 radios (incluidos los umbrales) la inclusión real coincide con el rango suficiente")
V.ok(all((solucion.is_subset(entorno(r))) == (r in necesaria) for r in rejilla),
     "Q 3: para 80 radios (incluidos los umbrales) la inclusión real coincide con el rango necesario")
V.ok(suficiente.sup < necesaria.inf,
     "Q 3: ningún radio es a la vez suficiente y necesario")
opciones = (
    -3, 3, 8, -8,
    sp.Interval(8, sp.oo),
    sp.Interval.Lopen(0, 9), sp.Interval(2, sp.oo),
    sp.Interval.Lopen(0, 2), sp.Interval.Lopen(0, 8),
    sp.Interval(9, sp.oo),
)
V.ok(len(set(opciones)) == 10, "Q 3: las diez opciones son diferentes")
rangos = [o for o in opciones if isinstance(o, sp.Interval)]
V.ok(sum(1 for o in rangos if o == suficiente) == 1 and sum(1 for o in rangos if o == necesaria) == 1,
     "Q 3: entre las opciones hay exactamente un rango suficiente y uno necesario")
V.ok(all(o == suficiente or not o.is_subset(suficiente) for o in rangos if o.sup != sp.oo),
     "Q 3: los otros rangos 0 < a ≤ c incluyen radios que no cumplen la condición suficiente")
V.ok(all(o == necesaria or not o.is_subset(necesaria) for o in rangos if o.sup == sp.oo),
     "Q 3: los otros rangos a ≥ c incluyen radios que no cumplen la condición necesaria")
V.ok(u in opciones and v in opciones and -u in opciones and -v in opciones,
     "Q 3: los extremos del intervalo y sus opuestos están entre las opciones")
clave(3, [[opciones.index(u), opciones.index(v)],
          [opciones.index(suficiente)], [opciones.index(necesaria)]])


# Q 4
inicial, d = sp.symbols("inicial d", real=True)
n = sp.Symbol("n", integer=True, positive=True)


def termino(indice):
    return inicial + (indice - 1)*d


productos = sp.Poly(termino(3)*termino(10) - termino(4)*termino(7), inicial, d)
V.ok(set(productos.monoms()) == {(1, 1)}, "Q 4: solo queda el término mixto")
condiciones = [productos.as_expr() + 12, termino(6) - 13]
pares = sorted(sp.solve(condiciones, (inicial, d)), key=lambda par: par[1])
V.ok(len(pares) == 2, "Q 4: las condiciones fijan dos progresiones")
V.ok(pares[0][1].is_rational and not pares[0][1].is_integer,
     "Q 4: la diferencia menor es racional no entera")
V.ok(pares[1][1].is_integer, "Q 4: la diferencia mayor es entera")
menor, mayor = (par[1] for par in pares)
primero = pares[1][0]
general = sp.Poly(termino(n).subs({inicial: primero, d: mayor}), n)
indice = sp.Symbol("j", integer=True, positive=True)
suma = sp.summation(termino(indice).subs({inicial: primero, d: mayor}), (indice, 1, n))
V.ok(sp.expand(2*suma - n*(primero + general.as_expr())) == 0,
     "Q 4: la suma coincide con el promedio de los extremos por el número de términos")
indices_validos = sp.solveset(suma - 115, n, sp.S.Naturals)
V.ok(isinstance(indices_validos, sp.FiniteSet) and len(indices_validos) == 1,
     "Q 4: hay un único índice entero positivo")
V.ok(len(sp.solveset(suma - 115, n, sp.S.Reals)) == 2,
     "Q 4: la ecuación tiene otra raíz real fuera del dominio")
clave(4, [[mayor], [menor], [primero], [general.nth(1), -general.nth(0)], [next(iter(indices_validos))]])


# Q 5
ax, ay = 3, 4
bx, by = 4, 3
cx, dx = 3, 0
segmento = sp.Interval.open(dx, cx)
vector_a = sp.Matrix([ax - t, ay])
vector_b = sp.Matrix([bx - t, by])
pendiente_a = vector_a[1] / vector_a[0]
pendiente_b = vector_b[1] / vector_b[0]


def positivo_en_segmento(expr):
    return sp.solve_univariate_inequality(expr > 0, t, relational=False, domain=segmento) == segmento


V.ok(positivo_en_segmento(vector_a[0]), "Q 5: la primera visual apunta al semiplano derecho")
V.ok(positivo_en_segmento(vector_b[0]), "Q 5: la segunda visual apunta al semiplano derecho")
det = sp.det(sp.Matrix.hstack(vector_b, vector_a))
dot = vector_a.dot(vector_b)
V.ok(positivo_en_segmento(det), "Q 5: el orden de las inclinaciones es estricto")
V.ok(positivo_en_segmento(dot), "Q 5: el ángulo entre las visuales es agudo")
razon = sp.cancel(det / dot)
V.ok(sp.cancel(razon - (pendiente_a - pendiente_b)/(1 + pendiente_a*pendiente_b)) == 0,
     "Q 5: las fórmulas de la diferencia angular coinciden")
num, den = (sp.Poly(p, t) for p in razon.as_numer_denom())
# Forma impresa de la plantilla: (E - t)/(t^2 - 7t + F), con signos y coeficientes fijos.
V.ok(num.degree() == 1 and num.nth(1) == -1,
     "Q 5: el numerador de tan θ es E − t, con coeficiente −1 de t como en la plantilla")
V.ok(den.degree() == 2 and den.nth(2) == 1 and den.nth(1) == -7,
     "Q 5: el denominador de tan θ es t² − 7t + F, con los coeficientes impresos")
derivada = sp.factor(razon.diff(t))
num_derivada, den_derivada = (sp.Poly(p, t) for p in derivada.as_numer_denom())
V.ok(den_derivada == den**2, "Q 5: el denominador de la derivada es el cuadrado esperado")
V.ok(num_derivada.degree() == 2 and num_derivada.nth(2) == 1 and num_derivada.nth(0) == 25,
     "Q 5: el numerador de la derivada es t² − G t + 25, con los coeficientes impresos")
N, D = num.as_expr(), den.as_expr()
V.ok(sp.cancel(num_derivada.as_expr() - (N.diff(t)*D - N*D.diff(t))) == 0,
     "Q 5: el numerador impreso es el de la regla del cociente aplicada a E − t y t² − 7t + F")
criticos = sp.solveset(num_derivada.as_expr(), t, segmento)
V.ok(isinstance(criticos, sp.FiniteSet) and len(criticos) == 1,
     "Q 5: solo un punto crítico queda dentro del segmento abierto")
maximo = next(iter(criticos))
V.ok(len(sp.solveset(num_derivada.as_expr(), t, sp.S.Reals)) == 2,
     "Q 5: la derivada se anula en otra raíz real fuera del segmento")
positiva = sp.solve_univariate_inequality(num_derivada.as_expr() > 0, t, relational=False)
negativa = sp.solve_univariate_inequality(num_derivada.as_expr() < 0, t, relational=False)
V.ok(sp.Intersection(positiva, segmento) == sp.Interval.open(dx, maximo),
     "Q 5: la derivada es positiva en todo el tramo anterior al punto crítico")
V.ok(sp.Intersection(negativa, segmento) == sp.Interval.open(maximo, cx),
     "Q 5: la derivada es negativa en todo el tramo posterior al punto crítico")
clave(5, [[ay, ax], [by, bx], [num.nth(0), den.nth(0)],
          [-num_derivada.nth(1), den.nth(0)], [maximo]])


# Q 6
a, b, c, alfa = sp.symbols("a b c alfa", real=True)
cubica = 3*x**3 - 5*a*x**2 + b*x + c
primera = cubica.diff(x).subs(x, alfa)
segunda = cubica.diff(x, 2).subs(x, alfa)
trasladada = sp.Poly(cubica.subs(x, x + alfa) - cubica.subs(x, alfa), x)
V.ok(trasladada.nth(0) == 0, "Q 6: la gráfica trasladada pasa por el origen")
V.ok(trasladada.nth(3) == 3, "Q 6: la gráfica trasladada conserva el coeficiente principal impreso")
V.ok(sp.expand(trasladada.nth(1) - primera) == 0,
     "Q 6: el coeficiente lineal es la primera derivada en el punto")
divisor_taylor = sp.cancel(segunda / trasladada.nth(2))
V.ok(divisor_taylor.is_number and divisor_taylor != 0,
     "Q 6: el divisor del término cuadrático es una constante no nula")

ejemplo = 3*x**3 + 9*x**2 + 20*x + 1
ceros_segunda = sp.solveset(ejemplo.diff(x, 2), x, sp.S.Reals)
V.ok(isinstance(ceros_segunda, sp.FiniteSet) and len(ceros_segunda) == 1,
     "Q 6: el ejemplo tiene un único cero de la segunda derivada")
inflexion = next(iter(ceros_segunda))
altura = ejemplo.subs(x, inflexion)
pendiente = ejemplo.diff(x).subs(x, inflexion)
ejemplo_trasladado = sp.Poly(ejemplo.subs(x, x + inflexion) - altura, x)
V.ok(ejemplo_trasladado.nth(2) == 0, "Q 6: la traslación indicada elimina el término cuadrático")
V.ok(ejemplo_trasladado.nth(3) == 3 and ejemplo_trasladado.nth(0) == 0,
     "Q 6: la gráfica trasladada es y = 3x³ + I x, como la forma impresa")
V.ok(ejemplo_trasladado.nth(1) == pendiente and pendiente != 0,
     "Q 6: el ejemplo conserva un término lineal no nulo")
abscisas_sin_x2 = sp.solveset(sp.Poly(ejemplo.subs(x, x + alfa), x).nth(2), alfa, sp.S.Reals)
V.ok(abscisas_sin_x2 == sp.FiniteSet(inflexion),
     "Q 6: la única abscisa que lleva al origen sin término cuadrático es la del cero de f″")
clave(6, [[primera.coeff(alfa, 2), -primera.coeff(a).coeff(alfa)],
          [segunda.coeff(alfa), -segunda.coeff(a)], [divisor_taylor],
          [inflexion], [next(iter(abscisas_sin_x2))], [altura], [pendiente]])


# Q 7
coef_log, desplazamiento, paso = 4, -4, 4
f = coef_log*sp.log(x) + desplazamiento
tangente = f.subs(x, t) + f.diff(x).subs(x, t)*(x - t)
contactos = sp.solveset(tangente.subs(x, 0) - paso, t, sp.Interval.open(0, sp.oo))
V.ok(isinstance(contactos, sp.FiniteSet) and len(contactos) == 1,
     "Q 7: hay un solo contacto de una tangente que pasa por el punto exterior")
contacto = next(iter(contactos))
exponente = sp.log(contacto)
V.ok(exponente != coef_log,
     "Q 7: el logaritmo de la abscisa de contacto difiere del coeficiente de la curva")
ordenada = f.subs(x, contacto)
pendiente_en_t = f.diff(x).subs(x, t)
tangente_en_t = tangente.subs(sp.log(t), exponente)
clave_b = sp.simplify(t * pendiente_en_t)
V.ok(sp.simplify(tangente_en_t - (clave_b*x/t + paso)) == 0,
     "Q 7: la tangente es y = (B/t) x + 4, como la forma impresa")

normal_en_t = ordenada - (x - t) / pendiente_en_t
casilla_c, casilla_d, casilla_e = sp.symbols("C D E")
normal_impresa = -t*x/casilla_c + t**2/casilla_d + casilla_e
coeficientes_normal = sp.solve(
    (normal_impresa.diff(x) - normal_en_t.diff(x),
     normal_impresa.subs(x, t) - ordenada,
     casilla_e - ordenada),
    (casilla_c, casilla_d, casilla_e), dict=True)
V.ok(len(coeficientes_normal) == 1,
     "Q 7: la pendiente, el paso por P y su ordenada fijan C, D y E de forma única")
coeficientes_normal = coeficientes_normal[0]
V.ok(sp.simplify(normal_impresa.subs(coeficientes_normal) - normal_en_t) == 0,
     "Q 7: las casillas reproducen la normal con la abscisa t en la forma impresa")
normal = normal_en_t.subs(t, contacto)
pendiente_tangente = pendiente_en_t.subs(t, contacto)
V.ok(sp.simplify(normal.diff(x)*pendiente_tangente) == -1,
     "Q 7: normal y tangente son perpendiculares")
V.ok(sp.simplify(normal.subs(x, contacto) - ordenada) == 0,
     "Q 7: la normal pasa por el punto de contacto")
corte_curva = next(iter(sp.solveset(f, x, sp.Interval.open(0, sp.oo))))
corte_normal = next(iter(sp.solveset(normal, x, sp.S.Reals)))
V.ok(corte_curva < contacto < corte_normal,
     "Q 7: las tres abscisas determinan los dos tramos del área")
x_positivo = sp.Symbol("x_positivo", positive=True)
V.ok((f - normal).diff(x).subs(x, x_positivo).is_positive,
     "Q 7: la curva y la normal no vuelven a cruzarse en el dominio")
V.ok(corte_curva == sp.E and corte_curva != 1,
     "Q 7: el desplazamiento lleva el corte de la curva con el eje a x = e, no a x = 1")
V.ok(sp.integrate(f, (x, 1, corte_curva)) < 0,
     "Q 7: entre 1 y e la curva queda bajo el eje, así que integrar desde 1 cambia el área")
primitiva = x*sp.log(x) - x
V.ok(sp.simplify(primitiva.diff(x) - sp.log(x)) == 0,
     "Q 7: x log x − x es una primitiva de log x (integración por partes)")
primitiva_f = coef_log*primitiva + desplazamiento*x
V.ok(sp.simplify(primitiva_f.diff(x) - f) == 0,
     "Q 7: 4(x log x − x) − 4x es una primitiva de la curva")
area_curva = sp.simplify(primitiva_f.subs(x, contacto) - primitiva_f.subs(x, corte_curva))
V.ok(sp.simplify(area_curva - sp.integrate(f, (x, corte_curva, contacto))) == 0,
     "Q 7: el área bajo la curva por la primitiva coincide con la integral")
area_normal = sp.integrate(normal, (x, contacto, corte_normal))
triangulo = sp.simplify((corte_normal - contacto)*ordenada/2)
V.ok(sp.simplify(area_normal - triangulo) == 0,
     "Q 7: la integral del segundo tramo coincide con el área triangular")
area_curva_en_t = (primitiva_f.subs(x, t).subs(sp.log(t), exponente)
                   - primitiva_f.subs(x, corte_curva))
base_en_t = -ordenada / normal_en_t.diff(x)
area_normal_en_t = base_en_t*ordenada/2
# Plantilla impresa: S1 = F t + 4e y S2 = G/t, con t simbólico (t = e^3 trascendente).
constante_impresa = 4*sp.E
casilla_f, casilla_g = sp.symbols("F G")
coeficientes_area = sp.solve(
    (casilla_f*t + constante_impresa - area_curva_en_t, casilla_g/t - area_normal_en_t),
    (casilla_f, casilla_g), dict=True)
V.ok(len(coeficientes_area) == 1,
     "Q 7: cada contribución al área fija por separado y de forma única su casilla")
coeficientes_area = coeficientes_area[0]
clave_f, clave_g = coeficientes_area[casilla_f], coeficientes_area[casilla_g]
V.ok(sp.simplify(clave_f*contacto + constante_impresa - area_curva) == 0,
     "Q 7: la primera expresión impresa da el área bajo la curva")
V.ok(sp.simplify(clave_g/contacto - area_normal) == 0,
     "Q 7: la segunda expresión impresa da el área bajo la normal")
# Sin la descripción de S1 y S2, la suma sola debe fijar F y G: (F - F0) e^6 = G0 - G con enteros
# exige F = F0 y G = G0 porque e^6 es irracional (e es trascendente).
F_libre, G_libre = sp.symbols("F_libre G_libre", integer=True)
total = sp.expand(area_curva + area_normal)
resto_suma = sp.expand((F_libre*contacto + constante_impresa + G_libre/contacto - total)*contacto)
V.ok(sp.expand(resto_suma - ((F_libre - clave_f)*contacto**2 + (G_libre - clave_g))) == 0
     and contacto**2 == sp.exp(6) and sp.exp(6).is_irrational,
     "Q 7: la suma S = F t + 4e + G/t fija F y G sin decir qué parte es S1 y cuál S2")
terna_normal = [coeficientes_normal[casilla] for casilla in (casilla_c, casilla_d, casilla_e)]
unidades = [[exponente], [clave_b], terna_normal, [clave_f, clave_g]]
V.ok(all(valor.is_integer for unidad in unidades for valor in unidad),
     "Q 7: cada casilla tiene el tipo de número que exige el enunciado")
clave(7, unidades)


formato_calificacion = (
    (("ABC", 5), ("D", 5)),
    (("A", 4), ("B", 4)),
    (("AB", 4), ("C", 4), ("D", 4)),
    (("A", 4), ("B", 4), ("C", 4), ("DE", 4), ("F", 4)),
    (("AB", 4), ("CD", 4), ("EF", 4), ("GH", 4), ("I", 4)),
    (("AB", 2), ("CD", 2), ("E", 3), ("F", 2), ("G", 2), ("H", 2), ("I", 2)),
    (("A", 3), ("B", 4), ("CDE", 4), ("FG", 4)),
)
filas_esperadas = [
    (problema, letras, puntos)
    for problema, unidades in enumerate(formato_calificacion, start=1)
    for letras, puntos in unidades
]
filas_meta = [(q["problema"], "".join(q["casillas"]), q["puntos"]) for q in V.preguntas]
V.ok(filas_meta == filas_esperadas,
     "La hoja conserva la secuencia, las agrupaciones y los puntos del formato")
V.ok(sum(q["t_estimado_min"] for q in V.preguntas) <= V.meta["tiempo_min"] - 8,
     "La estimación deja margen suficiente para revisar")
V.fin()
