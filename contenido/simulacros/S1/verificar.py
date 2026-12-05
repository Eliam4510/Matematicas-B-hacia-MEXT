"""Recalcula las claves del simulacro y contrasta los pasos que deciden cada respuesta."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif_simulacro import Simulacro, claves_ajenas, iguales, sp  # noqa: E402

V = Simulacro(__file__)
x = sp.Symbol("x", real=True)


def binomio():
    base = 2*x - 1/x**2
    grado = 9
    exponentes = [k - 2*(grado - k) for k in range(grado + 1)]
    V.ok(exponentes.count(0) == 1, "Una sola elección del binomio da exponente cero")
    k = exponentes.index(0)
    por_binomio = sp.binomial(grado, k) * 2**k * (-1)**(grado - k)
    # Multiplicar por x**(2*grado) traslada el término constante a un polinomio.
    polinomio = sp.Poly((base*x**2).expand()**grado, x)
    por_expansion = polinomio.nth(2*grado)
    V.ok(por_binomio == por_expansion, "La expansión confirma las potencias de los coeficientes")
    V.clave("1 (1)", [por_expansion])


def vieta():
    ecuacion = sp.Poly(4*x**2 - 4*x + 5, x)
    a, b, c = ecuacion.all_coeffs()
    raices = list(sp.roots(ecuacion))
    alfa, beta = raices
    expresion = (alfa + 2*beta)**2 + (2*alfa + beta)**2
    V.ok(ecuacion.discriminant() < 0, "La cuadrática no tiene raíces reales")
    V.ok(sp.expand(expresion - ((beta + 2*alfa)**2 + (2*beta + alfa)**2)) == 0,
         "La elección del orden de las raíces no afecta al resultado")
    por_raices = sp.expand(expresion)
    V.ok(por_raices == 5*(-b/a)**2 - 2*c/a, "Vieta coincide con la evaluación en las raíces complejas")
    V.clave("1 (2)", [por_raices])


def logaritmos():
    t = sp.Symbol("t", real=True)
    base, otra_base = 5, sp.Rational(1, 125)
    funcion = (sp.log(x, base) - 1)**2 + 7*sp.log(x, otra_base) - 1
    cuadratica = (t - 1)**2 + 7*t/sp.log(otra_base, base).simplify() - 1
    criticos = sp.solveset(sp.diff(cuadratica, t), t, domain=sp.S.Reals)
    V.ok(len(criticos) == 1, "La cuadrática en el logaritmo tiene un único punto crítico")
    vertice, = criticos
    punto = base**vertice
    V.ok(punto.is_positive, "El vértice se alcanza en el dominio del logaritmo")
    valor = sp.expand_log(funcion.subs(x, punto), force=True).simplify()
    V.ok(sp.expand(cuadratica - valor - (t - vertice)**2) == 0,
         "La diferencia con el mínimo es un cuadrado que solo se anula en el vértice")
    V.clave("1 (3)", [valor])


def tangentes_a_circunferencia():
    y = sp.Symbol("y", real=True)
    ecuacion = x**2 + y**2 - 4*x + 6*y + 4
    p = sp.Point(-3, 1)
    centro_xy = sp.solve([sp.diff(ecuacion, x), sp.diff(ecuacion, y)], [x, y])
    centro = sp.Point(centro_xy[x], centro_xy[y])
    radio2 = -ecuacion.subs({x: centro.x, y: centro.y})
    V.ok(p.distance(centro)**2 > radio2, "El punto desde el que se trazan tangentes es exterior")
    radio_vector = sp.Point(x, y) - centro
    tangencia = radio_vector.dot(p - sp.Point(x, y))
    contactos = [sp.Point(*par) for par in sp.solve([ecuacion, tangencia], [x, y])]
    V.ok(len(contactos) == 2, "El sistema de incidencia y ortogonalidad da dos contactos")
    a, b = contactos
    area = sp.simplify(abs(sp.Polygon(p, a, centro, b).area))
    V.ok(sp.sign(sp.Triangle(p, centro, a).area) != sp.sign(sp.Triangle(p, centro, b).area),
         "Los dos contactos están en lados opuestos de la diagonal")
    V.ok(sp.simplify(area - sp.sqrt(radio2*(p.distance(centro)**2 - radio2))) == 0,
         "El área por coordenadas coincide con la deducida de los triángulos rectángulos")
    V.clave("1 (4)", [area])


def integral_absoluta():
    g = x**2 - 2*x - 3
    intervalo = sp.Interval(0, 4)
    cambios = sp.solveset(g, x, domain=intervalo.interior)
    V.ok(len(cambios) == 1, "Hay una sola raíz interior para dividir la integral")
    corte, = cambios
    negativo = sp.solve_univariate_inequality(g < 0, x, relational=False)
    V.ok(negativo.intersect(intervalo) == sp.Interval.Ropen(intervalo.start, corte),
         "El signo negativo del polinomio queda confinado al primer tramo")
    valor = sp.integrate(sp.Abs(g), (x, intervalo.start, intervalo.end))
    por_tramos = -sp.integrate(g, (x, intervalo.start, corte)) + sp.integrate(g, (x, corte, intervalo.end))
    V.ok(valor == por_tramos, "La integral de la función no negativa confirma el cambio de signo")
    V.clave("1 (5)", [valor])


def casi(a, b):
    """Igualdad numérica con 30 cifras, para cantidades con radicales anidados."""
    return abs(sp.N(a - b, 30)) < sp.Float("1e-25")


def cuadrilatero_ciclico():
    longitud_ab, longitud_bc = 4, 5*sp.sqrt(2)
    angulo = 3*sp.pi/4
    angulo_d = sp.pi - angulo
    b = sp.Point(0, 0)
    a = sp.Point(longitud_ab, 0)
    c = sp.Point(longitud_bc*sp.cos(angulo), longitud_bc*sp.sin(angulo))
    base = a.distance(c)
    V.ok(iguales(base**2, longitud_ab**2 + longitud_bc**2 - 2*longitud_ab*longitud_bc*sp.cos(angulo)),
         "La ley de cosenos en ABC coincide con la distancia entre A y C construidos por coordenadas")
    circunferencia = sp.Circle(a, b, c)
    centro = circunferencia.center
    radio = circunferencia.radius
    V.ok(iguales(base, 2*radio*sp.sin(angulo)),
         "La circunferencia construida por coordenadas confirma la ley de senos")

    def lado(p):
        """Signo del lado de la recta AC en el que está el punto p."""
        return sp.sign((c.x - a.x)*(p.y - a.y) - (c.y - a.y)*(p.x - a.x))

    def coseno_en(vertice, p, q):
        u, w = p - vertice, q - vertice
        return u.dot(w)/sp.sqrt(u.dot(u)*w.dot(w))

    # Los dos puntos de la circunferencia sobre la mediatriz de AC son los puntos medios de sus dos arcos.
    normal = sp.Point(-(c.y - a.y)/base, (c.x - a.x)/base)
    medios = [centro + radio*normal, centro - radio*normal]
    en_arco_sin_b = [m for m in medios if lado(m) == -lado(b)]
    V.ok(len(en_arco_sin_b) == 1, "Exactamente uno de los dos puntos medios de arco está del lado de AC opuesto a B")
    if len(en_arco_sin_b) != 1:
        return
    medio, = en_arco_sin_b
    V.ok(casi(coseno_en(medio, a, c), sp.cos(angulo_d)),
         "Desde el punto medio del arco sin B, la cuerda AC se ve bajo el suplemento del ángulo en B")
    V.ok(casi(coseno_en(a, c, medio), sp.cos(angulo/2)) and casi(coseno_en(c, a, medio), sp.cos(angulo/2)),
         "En ese punto los ángulos en A y en C del triángulo ACD son iguales, de medida la mitad del ángulo en B")

    # Con alfa = ángulo CAD, el ángulo en C vale angulo - alfa y la ley de senos con 2R = AC / sen D da AD y DC.
    alfa = sp.Symbol("alfa", real=True)
    por_senos = (2*radio)**2*sp.sin(alfa)*sp.sin(angulo - alfa)
    por_coseno = 2*radio**2*(sp.cos(2*alfa - angulo) - sp.cos(angulo))
    V.ok(iguales(base/sp.sin(angulo_d), 2*radio), "El circunradio de ACD es el de ABC: 2R = AC / sen D")
    V.ok(sp.simplify(sp.expand_trig(por_senos - por_coseno)) == 0,
         "El producto AD·DC es 2R²(cos(2α − B) − cos B) para cualquier posición del arco")
    admisibles = sp.Interval.open(-angulo, angulo)
    V.ok(sp.solveset(sp.cos(alfa) - 1, alfa, domain=admisibles) == sp.FiniteSet(0),
         "El coseno vale uno solo en 2α = B, el punto medio, y 2α − B recorre un intervalo de longitud menor que 2π")
    valor = sp.simplify(2*radio**2*(1 - sp.cos(angulo)))

    # La misma cota, por la ley de cosenos en ACD y x² + y² ≥ 2xy.
    x_lado, y_lado = sp.symbols("l_a l_c", positive=True)
    ley = x_lado**2 + y_lado**2 - 2*x_lado*y_lado*sp.cos(angulo_d)
    holgura = ley - (2 - 2*sp.cos(angulo_d))*x_lado*y_lado
    V.ok(sp.expand(holgura - (x_lado - y_lado)**2) == 0,
         "AC² − (2 − √2)·xy es el cuadrado (x − y)², no negativo y nulo solo con x = y")
    V.ok(iguales(sp.radsimp(base**2/(2 - 2*sp.cos(angulo_d))), valor),
         "La cota AC²/(2 − √2) racionalizada es el valor calculado con senos")
    x_medio, y_medio = medio.distance(a), medio.distance(c)
    V.ok(casi(x_medio, y_medio), "En el punto medio del arco, x = y: la desigualdad es una igualdad")
    V.ok(casi(base**2, x_medio**2 + y_medio**2 - 2*x_medio*y_medio*sp.cos(angulo_d)),
         "La ley de cosenos en ACD con el ángulo suplementario se cumple en el punto medio")
    V.ok(casi(x_medio*y_medio, valor), "El producto de las cuerdas en el punto medio es el valor calculado")

    # La posición ilustrada en la figura es genérica y cumple la misma relación sin llegar al máximo.
    figura = (Path(__file__).resolve().parent / "figuras" / "fig2.tex").read_text(encoding="utf-8")
    centro_figura = re.search(r"coordinate \(O\) at \(([-\d.]+),([-\d.]+)\)", figura)
    angulo_figura = re.search(r"\(O\)\+\(([-\d.]+):", figura)
    V.ok(bool(centro_figura and angulo_figura), "fig2.tex declara el centro O y la posición de D")
    if centro_figura and angulo_figura:
        V.ok(casi(sp.Rational(centro_figura.group(1)), centro.x) and casi(sp.Rational(centro_figura.group(2)), centro.y),
             "El centro dibujado en fig2.tex es el de la circunferencia circunscrita")
        fi = sp.rad(sp.Rational(angulo_figura.group(1)))
        d = centro + radio*sp.Point(sp.cos(fi), sp.sin(fi))
        x_d, y_d = d.distance(a), d.distance(c)
        V.ok(lado(d) == -lado(b), "La D dibujada está en el arco que no contiene a B")
        V.ok(casi(base**2, x_d**2 + y_d**2 - 2*x_d*y_d*sp.cos(angulo_d)),
             "La D dibujada cumple la ley de cosenos con el ángulo suplementario")
        V.ok(sp.N(x_d*y_d) < sp.N(valor) - 1 and not casi(x_d, y_d),
             "La D dibujada es una posición genérica, no la del máximo")

    # Trampa de la solución: con 135° en D la cota no es alcanzable.
    cota_trampa = sp.radsimp(base**2/(2 - 2*sp.cos(angulo)))
    V.ok(iguales(cota_trampa, 106 - 53*sp.sqrt(2)) and sp.N(cota_trampa) < sp.N(x_medio*y_medio),
         "Con 135° en D la cota sería 106 − 53√2, menor que un producto que se alcanza")
    V.clave("2", [base, radio, valor])


def tangentes_a_cubica():
    d = sp.Symbol("d", positive=True)
    u = sp.Symbol("u", positive=True)
    v = sp.Symbol("v", real=True)
    p = 2 - d
    t = 2 + v
    f = (x - 2)**3 - sp.Rational(3, 4)*(x - 2)
    derivada = sp.diff(f, x)
    # Una recta por P es tangente si su ecuación de intersección tiene raíz múltiple.
    m = sp.Symbol("m")
    interseccion = f - f.subs(x, p) - m*(x - p)
    discriminante = sp.factor(sp.discriminant(interseccion, x))
    candidatas = sp.solve(discriminante, m)
    V.ok(len(candidatas) == 2, "La condición de raíz múltiple da dos pendientes para p menor que dos")
    m1 = derivada.subs(x, p)
    m2, = [pendiente for pendiente in candidatas if not iguales(pendiente, m1)]
    contacto = f.subs(x, p) - f.subs(x, t) - derivada.subs(x, t)*(p - t)
    V.ok(sp.expand(contacto - (d + v)**2*(-d + 2*v)) == 0,
         "La ecuación de incidencia contiene la raíz doble del contacto conocido")
    V.ok(iguales(m2, derivada.subs(x, 2 + d/2)), "La otra pendiente corresponde al contacto del lado opuesto")
    V.ok(sp.factor(m1 - m2).is_positive, "Las pendientes son distintas y están en el orden usado")
    denominador = sp.Poly(16*(1 + m1*m2), d).as_expr().subs(d, sp.sqrt(u))
    cuadrado_mas_positivo = (6*u - 5)**2 + 15*u
    V.ok(sp.expand(denominador - cuadrado_mas_positivo) == 0,
         "El denominador del ángulo se escribe como un cuadrado más un término positivo")
    V.ok(cuadrado_mas_positivo.is_positive, "El ángulo entre las rectas es agudo incluso con pendientes de signos opuestos")
    tangente = sp.factor((m1 - m2)/(1 + m1*m2))
    cociente_u = tangente.subs(d, sp.sqrt(u))

    derivada_tangente = sp.factor(sp.diff(cociente_u, u))
    criticos = sp.solveset(derivada_tangente, u, domain=sp.Interval.open(0, sp.oo))
    V.ok(len(criticos) == 1, "La derivación directa da un solo punto crítico en el dominio")
    maximo_en, = criticos
    factor_positivo = 36**2*(u + maximo_en)/cuadrado_mas_positivo**2
    V.ok(sp.cancel(derivada_tangente - (maximo_en - u)*factor_positivo) == 0,
         "La derivada se anula con el factor lineal del punto crítico")
    V.ok(factor_positivo.is_positive, "El otro factor de la derivada es positivo en todo el dominio")
    V.ok(sp.sqrt(maximo_en).is_positive, "La igualdad corresponde a un único p menor que dos")
    valor = sp.simplify(cociente_u.subs(u, maximo_en))

    generico = sp.Symbol("p")
    V.clave("3", [m2.subs(d, 2 - generico), tangente.subs(d, 2 - generico), valor])


def fin():
    preguntas = V.preguntas
    origenes = dict(claves_ajenas())
    for pregunta in preguntas:
        origen = origenes[pregunta["fuente_adn"]]
        V.ok(origen[-1] is not None, "La última casilla de la fuente admite comparación exacta")
        V.ok(not iguales(V.calculadas[pregunta["pregunta"]][-1], origen[-1]),
             "La última casilla difiere de la última casilla de su fuente")
    V.ok(sum(q["t_estimado_min"] for q in preguntas) <= V.meta["tiempo_min"] - 8,
         "El tiempo estimado reserva al menos ocho minutos")
    V.fin()


if __name__ == "__main__":
    binomio()
    vieta()
    logaritmos()
    tangentes_a_circunferencia()
    integral_absoluta()
    cuadrilatero_ciclico()
    tangentes_a_cubica()
    fin()
