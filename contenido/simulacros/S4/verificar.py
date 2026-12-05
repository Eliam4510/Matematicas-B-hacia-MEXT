"""Recalcula las claves y comprueba las condiciones que las determinan."""

import math
import re
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif_simulacro import Simulacro  # noqa: E402

V = Simulacro(__file__)
x = sp.Symbol("x", real=True)


def resto():
    a, b = sp.symbols("a b", real=True)
    raíz = 3
    P = x**4 - 3*x**3 + a*x**2 + b*x + 9
    valor, pendiente = P.subs(x, raíz), sp.diff(P, x).subs(x, raíz)
    resto_general = sp.rem(P, (x - raíz)**2, x)
    V.ok(sp.expand(resto_general - (valor + pendiente*(x - raíz))) == 0,
         "El resto de dividir entre (x - 3)^2 es P(3) + P'(3)(x - 3): la divisibilidad equivale a P(3) = P'(3) = 0")
    soluciones = sp.solve([valor, pendiente], [a, b], dict=True)
    V.ok(len(soluciones) == 1, "P(3) = 0 y P'(3) = 0 determinan una única pareja (a, b)")
    s = soluciones[0]
    polinomio = sp.expand(P.subs(s))
    cociente, residuo = sp.div(polinomio, (x - raíz)**2, x)
    V.ok(residuo == 0 and sp.expand(cociente*(x - raíz)**2 - polinomio) == 0,
         "Con la pareja obtenida, el polinomio se factoriza como (x - 3)^2 por un cociente")
    V.ok(cociente.subs(x, raíz) != 0 and all(s[v].is_Integer for v in (a, b)),
         "La pareja es de enteros y 3 es raíz doble exacta porque el cociente no se anula en 3")
    libre = sp.solve(valor, a)
    V.ok(len(libre) == 1 and libre[0].has(b),
         "La condición P(3) = 0 sola deja libre a b: hace falta la derivada")
    contraejemplo = P.subs({a: 0, b: -3})
    V.ok(contraejemplo.subs(x, raíz) == 0 and sp.rem(contraejemplo, (x - raíz)**2, x) != 0,
         "Una pareja con P(3) = 0 puede no dar divisibilidad entre (x - 3)^2")
    V.clave("1 (1)", [s[a], s[b]])


def sinusoide():
    f = sp.cos(2*x + sp.pi/3)
    izquierda, derecha = -sp.pi/4, sp.pi/4
    críticos = list(sp.solveset(sp.diff(f, x), x, sp.Interval(izquierda, derecha)))
    V.ok(críticos == [-sp.pi/6], "Dentro del intervalo hay un solo punto crítico, en x = -pi/6")
    candidatos = [izquierda, derecha] + críticos
    valores = {c: sp.simplify(f.subs(x, c)) for c in candidatos}
    máximo = max(valores.values(), key=float)
    mínimo = min(valores.values(), key=float)
    V.ok(valores[-sp.pi/6] == máximo == 1, "El máximo vale 1 y se alcanza en el punto interior")
    V.ok(valores[derecha] == mínimo and mínimo != -1 and valores[izquierda] > mínimo,
         "El mínimo se alcanza solo en el extremo derecho y no es -1")
    V.ok(2*derecha + sp.pi/3 < sp.pi and 2*izquierda + sp.pi/3 > -sp.pi,
         "Ni u = pi ni u = -pi, donde el coseno vale -1, pertenecen al intervalo de u")
    pasos = 20000
    muestras = [math.cos(2*(-math.pi/4 + (math.pi/2)*k/pasos) + math.pi/3) for k in range(pasos + 1)]
    V.ok(abs(max(muestras) - float(máximo)) < 1e-6 and abs(min(muestras) - float(mínimo)) < 1e-6,
         "El muestreo denso del intervalo confirma el máximo y el mínimo")
    V.clave("1 (2)", [máximo, mínimo])


def complejos():
    mp.mp.dps = 60
    n = 7
    cota = mp.mpf("1e-50")
    z = mp.mpc(mp.cos(2*mp.pi/n), mp.sin(2*mp.pi/n))
    V.ok(abs(z**n - 1) < cota, "z es raíz séptima de la unidad")
    V.ok(all(abs(z**k - 1) > mp.mpf("0.1") for k in range(1, n)),
         "z es primitiva: ninguna potencia z^k con 0 < k < 7 vale 1")
    V.ok(abs(sum(z**k for k in range(n))) < cota,
         "La suma de las siete primeras potencias de z se anula")
    V.ok(abs(sum(z**(2*k) for k in range(n))) < cota,
         "También se anula la suma de las siete primeras potencias de z^2")
    V.ok(abs(sum(z**(n*k) for k in range(n)) - n) < cota,
         "Si el exponente fuera múltiplo de 7, cada sumando valdría 1 y la suma no se anularía")
    directa = sum((1 + z**k)**2 for k in range(n))
    V.ok(abs(directa - n) < cota, "La suma calculada potencia a potencia con 60 cifras vale 7")
    w = sp.Symbol("w")
    polinomio = sp.expand(sum((1 + w**k)**2 for k in range(n)))
    reducido = sp.rem(polinomio, sp.cyclotomic_poly(n, w), w)
    V.ok(reducido == n, "Módulo el polinomio ciclotómico de 7, la suma exacta se reduce a 7")
    V.clave("1 (3)", [reducido])


def corte():
    t, X = sp.symbols("t X", real=True)
    punto = (4, 3)
    radio2 = 25
    V.ok(punto[0]**2 + punto[1]**2 == radio2, "El punto fijo pertenece a la circunferencia")
    recta = t*(X - punto[0]) + punto[1]
    cuadrática = sp.expand(X**2 + recta**2 - radio2)
    V.ok(sp.expand(cuadrática.subs(X, punto[0])) == 0, "x = 4 es raíz de la cuadrática para todo t")
    coeficientes = sp.Poly(cuadrática, X).all_coeffs()
    V.ok(len(coeficientes) == 3 and sp.expand(coeficientes[0] - (1 + t**2)) == 0,
         "El coeficiente principal de la cuadrática es 1 + t^2, siempre positivo")
    # Vieta: el producto de las raíces es el término independiente entre el principal
    a_expr = sp.simplify(coeficientes[2]/coeficientes[0]/punto[0])
    V.ok(sp.simplify(cuadrática.subs(X, a_expr)) == 0, "La raíz dada por Vieta anula la cuadrática")
    numerador, denominador = sp.fraction(sp.together(a_expr))
    V.ok(sp.expand(denominador - (1 + t**2)) == 0, "El denominador de la abscisa es 1 + t^2")
    c0, c1, c2 = sp.Poly(numerador, t).all_coeffs()[::-1]
    V.ok(sp.expand(a_expr*(1 + t**2) - (c0 + c1*t + c2*t**2)) == 0,
         "La abscisa admite la plantilla (c0 + c1 t + c2 t^2)/(1 + t^2)")
    V.ok(sp.solve(sp.discriminant(cuadrática, X), t) == [sp.Rational(-4, 3)],
         "t = -4/3 es la única pendiente tangente: no da un segundo punto")
    V.ok(a_expr.subs(t, sp.Rational(-4, 3)) == punto[0],
         "En la pendiente tangente la fórmula devuelve el propio punto fijo")
    for valor in (-3, -1, 0, 1, 2, sp.Rational(1, 3)):
        abscisa = a_expr.subs(t, valor)
        ordenada = recta.subs({t: valor, X: abscisa})
        V.ok(abscisa**2 + ordenada**2 == radio2 and abscisa != punto[0],
             "El punto hallado está en la circunferencia y es distinto del punto fijo")
    V.clave("1 (4)", [c0, c1, c2])


def fracciones_unitarias():
    objetivo = Fraction(19, 20)
    soluciones = []
    # x < 3/objetivo porque 1/x > objetivo/3; después y < 2/(objetivo - 1/x) por la misma razón
    for X in range(1, math.floor(3/objetivo) + 1):
        resto1 = objetivo - Fraction(1, X)
        if resto1 <= 0:
            continue
        for Y in range(X + 1, math.floor(2/resto1) + 1):
            resto2 = resto1 - Fraction(1, Y)
            if resto2 > 0 and resto2.numerator == 1 and resto2.denominator > Y:
                soluciones.append((X, Y, resto2.denominator))
    V.ok(len(soluciones) == 1, "La ecuación tiene una única solución con x < y < z")
    # control independiente por fuerza bruta en un rango amplio
    fuerza = [(X, Y, Z) for X in range(1, 40) for Y in range(X + 1, 120) for Z in range(Y + 1, 400)
              if Fraction(1, X) + Fraction(1, Y) + Fraction(1, Z) == objetivo]
    V.ok(fuerza == soluciones, "La fuerza bruta en un rango amplio coincide con la acotación")
    V.ok(3/objetivo == Fraction(60, 19) and math.floor(3/objetivo) == 3,
         "De 19/20 < 3/x se obtiene x < 60/19, es decir, x <= 3")
    V.ok(Fraction(1, 1) > objetivo, "Con x = 1 el primer sumando ya supera 19/20: se exige x >= 2")
    V.ok(Fraction(1, 4) + Fraction(1, 5) < objetivo - Fraction(1, 3),
         "Con x = 3 no hay solución: con 3 < y < z, la suma 1/y + 1/z es a lo sumo 1/4 + 1/5, menos que 37/60")
    resto_y3 = objetivo - Fraction(1, 2) - Fraction(1, 3)
    V.ok(resto_y3 == Fraction(7, 60) and resto_y3.numerator != 1,
         "Con x = 2 e y = 3, el valor 1/z = 7/60 no es una fracción unitaria")
    V.clave("1 (5)", [sp.Integer(c) for c in soluciones[0]])


def cifras():
    base, exponente = 45, 50
    l2_aprox, l3_aprox = sp.Rational("0.3010"), sp.Rational("0.4771")
    l2, l3 = sp.log(2, 10), sp.log(3, 10)
    # 45 = 3^2 * 5 y log 5 = 1 - log 2: el logaritmo de la base usa dos veces log 3 y una log 2.
    V.ok(base == 3**2*5 and sp.simplify(sp.log(base, 10) - (2*l3 + 1 - l2)) == 0,
         "log10 45 = 2 log10 3 + 1 - log10 2, porque 45 = 3^2 * 10/2")
    exacto = sp.N(exponente*(2*l3 + 1 - l2), 40)
    aprox = exponente*(2*l3_aprox + 1 - l2_aprox)
    cifras_exactas = math.floor(exacto) + 1
    V.ok(cifras_exactas == len(str(base**exponente)),
         "El número de cifras calculado con logaritmos coincide con el de la potencia entera")
    error_dato = sp.Rational(1, 20000)
    error = exponente*3*error_dato
    V.ok(abs(sp.N(exacto - aprox, 30)) <= error,
         "El valor exacto de 50 log10 45 cae en la banda de redondeo de los datos")
    parte_entera = math.floor(aprox)
    V.ok(parte_entera <= aprox - error and aprox + error < parte_entera + 1
         and parte_entera + 1 == cifras_exactas,
         "Toda la banda de redondeo tiene la misma parte entera y da el mismo número de cifras")
    mantisa = aprox - parte_entera
    l4_aprox = 2*l2_aprox
    l5_aprox = 1 - l2_aprox
    V.ok(l4_aprox + 2*error_dato < mantisa - error and mantisa + error < l5_aprox - error_dato,
         "Toda la banda de la mantisa queda entre las bandas de los umbrales log 4 y log 5")
    primera = int(str(base**exponente)[0])
    V.ok(4*10**(cifras_exactas - 1) < base**exponente < 5*10**(cifras_exactas - 1) and primera == 4,
         "La potencia entera confirma que la primera cifra es 4")
    V.clave("1 (6)", [sp.Integer(cifras_exactas), sp.Integer(primera)])


def área():
    a, b = sp.symbols("a b", real=True)
    f = x**2/2
    pendiente = sp.simplify((f.subs(x, b) - f.subs(x, a))/(b - a))
    recta = f.subs(x, a) + pendiente*(x - a)
    V.ok(sp.simplify(pendiente - (a + b)/2) == 0, "La pendiente de la recta es (a + b)/2")
    V.ok(sp.factor(f - recta) == (x - a)*(x - b)/2,
         "La parábola menos la recta es (x - a)(x - b)/2, que es negativa entre a y b")
    área_ab = sp.simplify(sp.integrate(recta - f, (x, a, b)))
    V.ok(sp.simplify(área_ab - (b - a)**3/12) == 0, "El área es (b - a)^3/12")
    c, u = sp.symbols("c u", positive=True)
    V.ok(sp.integrate(u*(c - u), (u, 0, c)) == c**3/6,
         "La integral auxiliar de u(c - u) vale c^3/6, que da el factor 1/12")
    tangente = sp.diff(f, x).subs(x, a + 1)
    ecuación = sp.Eq(tangente*pendiente, -1)
    despeje = sp.solve(ecuación, b)
    V.ok(len(despeje) == 1, "La perpendicularidad despeja b de forma única")
    b_expr = sp.simplify(despeje[0])
    V.ok(sp.simplify(b_expr - (-a - 2/(a + 1))) == 0, "b = -a - 2/(a + 1)")
    V.ok((tangente*pendiente).subs(a, -1) == 0,
         "En a = -1 el producto de pendientes vale 0, no -1")
    diferencia = sp.simplify(b_expr - a)
    V.ok(sp.simplify(diferencia - 2*((a + sp.Rational(1, 2))**2 + sp.Rational(3, 4))/(-a - 1)) == 0,
         "El numerador positivo de b - a deja el signo determinado por -a - 1")
    dominio = sp.solve_univariate_inequality(b_expr - a > 0, a, relational=False)
    V.ok(dominio == sp.Interval.open(-sp.oo, -1), "La condición a < b equivale a a < -1")
    S_a = diferencia**3/12
    críticos = sp.solveset(sp.diff(S_a, a), a, dominio)
    V.ok(críticos == sp.FiniteSet(-2) and sp.limit(S_a, a, -1, "-") == sp.oo
         and sp.limit(S_a, a, -sp.oo) == sp.oo,
         "El único punto crítico es un mínimo global porque el área tiende a infinito en los extremos del dominio")
    V.ok(sp.simplify(diferencia - 6 - 2*(a + 2)**2/(-a - 1)) == 0,
         "b - a - 6 es no negativo para a < -1, con igualdad solo en a = -2")
    a_mínimo = next(iter(críticos))
    b_mínimo = b_expr.subs(a, a_mínimo)
    V.ok(a_mínimo < a_mínimo + 1 < b_mínimo
         and (tangente*pendiente).subs({a: a_mínimo, b: b_mínimo}) == -1,
         "El par minimizador satisface el orden y la perpendicularidad en el punto desplazado")
    V.clave("2", [área_ab, b_expr, sp.simplify(S_a.subs(a, a_mínimo)), a_mínimo])


def _orden(expresiones, puntos):
    """Letras f, g, h ordenadas de menor a mayor valor. Es la misma en todos los puntos de muestra, o None."""
    órdenes = set()
    for p in puntos:
        valores = [sp.N(e.subs(x, sp.Rational(p)), 40) for e in expresiones]
        if min(abs(a - b) for i, a in enumerate(valores) for b in valores[i + 1:]) < sp.Float("1e-20", 40):
            return None
        órdenes.add(tuple(letra for _, letra in sorted(zip(valores, "fgh"), key=lambda par: par[0])))
    return órdenes.pop() if len(órdenes) == 1 else None


def comparación():
    f, g, h = sp.Integer(1), (1 - x)*sp.exp(x), 1 - x**2/2
    V.ok(sp.series(g, x, 0, 2).removeO() == f and sp.series(g, x, 0, 3).removeO() == h,
         "f y h son los polinomios de Taylor de g en 0 de grados 1 y 2")
    V.ok(f.subs(x, 0) == g.subs(x, 0) == h.subs(x, 0) == 1,
         "Las tres funciones coinciden en x = 0")
    df, dg, dh = (sp.diff(e, x) for e in (f, g, h))
    negativo = sp.Interval.open(-sp.oo, 0)
    # El signo de cada diferencia de derivadas sale de sus factores: g' - f' = (-x)e^x y h' - g' = (-x)(1 - e^x).
    V.ok(df == 0 and sp.expand(dg + x*sp.exp(x)) == 0 and dh == -x
         and sp.expand(dg - df - (-x)*sp.exp(x)) == 0 and sp.expand(dh - dg - (-x)*(1 - sp.exp(x))) == 0
         and sp.solve_univariate_inequality(-x > 0, x, relational=False) == negativo
         and sp.solve_univariate_inequality(sp.exp(x) < 1, x, relational=False) == negativo
         and sp.exp(x).is_positive,
         "g' - f' y h' - g' son positivas en x < 0: son (-x)e^x y (-x)(1 - e^x), y los factores -x, e^x y 1 - e^x son positivos ahí")
    # Con g - f y g - h nulas en 0 y de derivada de signo contrario al de la diferencia, el orden se invierte.
    V.ok((g - f).subs(x, 0) == (g - h).subs(x, 0) == 0
         and sp.expand(sp.diff(g - f, x) - (dg - df)) == 0 and sp.expand(sp.diff(g - h, x) - (dg - dh)) == 0,
         "g - f y g - h valen 0 en x = 0 y sus derivadas son g' - f' > 0 y g' - h' < 0: de ahí g < f y g > h para x < 0")
    s = sp.Symbol
    orden_derivadas = [s("f"), s("g"), s("h")]
    orden_funciones = [s("h"), s("g"), s("f")]
    inferior = -2
    primitiva = (2 - x)*sp.exp(x)
    V.ok(sp.expand(sp.diff(primitiva, x) - (1 - x)*sp.exp(x)) == 0, "La primitiva de (1 - x)e^x obtenida por partes es (2 - x)e^x")
    I1 = sp.simplify(sp.integrate(f - g, (x, inferior, 0)))
    I2 = sp.simplify(sp.integrate(g - h, (x, inferior, 0)))
    V.ok(sp.simplify(I1 + I2 - sp.integrate(f - h, (x, inferior, 0))) == 0
         and sp.integrate(f - h, (x, inferior, 0)) == sp.Rational(4, 3),
         "La suma de las dos integrales coincide con la integral de f - h, que vale 4/3")
    V.ok(I1.is_positive and I2.is_positive,
         "Las dos integrales son positivas, como corresponde a la integral de un valor absoluto")
    V.ok(I1 + I2 != sp.Rational(1, 6),
         "La suma I1 + I2 no es 1/6, la suma de las integrales del oficial B2019-3")
    para_mp = (sp.lambdify(x, expr, "mpmath") for expr in (f, g, h, df, dg, dh))
    f_mp, g_mp, h_mp, df_mp, dg_mp, dh_mp = para_mp
    muestras = [-mp.mpf(k)/50 for k in range(1, 400)]
    V.ok(all(df_mp(v) < dg_mp(v) < dh_mp(v) and h_mp(v) < g_mp(v) < f_mp(v) for v in muestras),
         "Las muestras en x < 0 (hasta x = -8) confirman ambos órdenes de la clave")
    V.ok(df_mp(-1) < dg_mp(-1) < dh_mp(-1) and not (f_mp(-1) < g_mp(-1) < h_mp(-1)),
         "Trampa: en x = -1 las derivadas están en el orden f, g, h y las funciones no")
    for diferencia, exacta in ((lambda v: f_mp(v) - g_mp(v), I1), (lambda v: g_mp(v) - h_mp(v), I2)):
        numérica = mp.quad(lambda v: abs(diferencia(v)), [-2, 0])
        V.ok(abs(numérica - mp.mpf(str(exacta.evalf(48)))) < mp.mpf("1e-45"),
             "La integración numérica del valor absoluto confirma la integral exacta")
    V.clave("3", [*orden_derivadas, *orden_funciones, I1, I2])
    return orden_derivadas, orden_funciones, g


def no_repite_oficial(orden_derivadas, orden_funciones, g):
    """Las secuencias de letras y los polinomios de Taylor de 3 no repiten los de B2019-3 ni los de sus prácticas."""
    mía = {tuple(str(l) for l in orden_derivadas), tuple(str(l) for l in orden_funciones)}
    # Funciones (f, g, h) de cada fuente y puntos de muestra de su dominio; el orden se calcula, no se copia.
    fuentes = {
        "oficial": (sp.exp(x), 1 + x, 1 + x + x**2/2, ["-1/100", "-3/10", "-1", "-5/2", "-6"]),
        "gemela": (sp.exp(2*x), 1 + 2*x + 2*x**2, 1 + 2*x, ["-1/100", "-3/10", "-1", "-5/2", "-6"]),
        "variación": (sp.log(1 + x), x, x - x**2/2, ["1/100", "3/10", "1", "5/2", "6"]),
        "combinada": (sp.sqrt(x), (x + 1)/2, -x**2/8 + 3*x/4 + sp.Rational(3, 8), ["1/20", "3/10", "3/5", "4/5", "9/10"]),
    }
    calculadas, taylor = set(), {}
    for nombre, (F, G, H, puntos) in fuentes.items():
        d = _orden([sp.diff(e, x) for e in (F, G, H)], puntos)
        o = _orden([F, G, H], puntos)
        V.ok(d is not None and o is not None,
             f"{nombre}: el orden de las derivadas y el de las funciones son únicos en todos los puntos de muestra")
        calculadas |= {d, o}
        base = {"oficial": F, "gemela": F, "variación": F, "combinada": sp.sqrt(1 + x)}[nombre]
        taylor[nombre] = (sp.series(base, x, 0, 2).removeO(), sp.series(base, x, 0, 3).removeO())
    # Lo que imprimen los archivos de B2019-3: cadenas «a(x) < b(x) < c(x)» (con o sin prima) y \Valor{1..6}.
    carpeta = Path(__file__).resolve().parents[2] / "oficiales" / "B2019-3"
    texto = "\n".join(re.sub(r"(?<!\\)%.*", "", (carpeta / n).read_text(encoding="utf-8"))
                      for n in ("enunciado.tex", "solucion.tex", "practica.tex", "respuestas.tex", "profundizar.tex"))
    término = r"([fgh])\s*(?:'|\^\{\\prime\})?\s*\(x\)"
    leídas = {m.groups() for m in re.finditer(término + r"\s*<\s*" + término + r"\s*<\s*" + término, texto)}
    valores = {int(n): letra for n, letra in
               re.findall(r"\\Valor\{(\d)\}\{\$\s*([fgh])\s*(?:'|\^\{\\prime\})?\s*(?:\(x\))?\s*\$\}", texto)}
    V.ok(all(k in valores for k in range(1, 7)), "La respuesta de la gemela imprime sus seis letras como \\Valor{1} … \\Valor{6}")
    leídas |= {tuple(valores[k] for k in (1, 2, 3)), tuple(valores[k] for k in (4, 5, 6))}
    V.ok(calculadas <= leídas,
         "Los órdenes calculados de las cuatro fuentes están impresos en los archivos de B2019-3")
    previas = calculadas | leídas
    V.ok(len(mía) == 2 and not (mía & previas),
         "Ni la secuencia de las derivadas ni la de las funciones de 3 repiten un orden de letras del oficial, "
         "de la gemela, de la variación o de la combinada")
    # Polinomios de Taylor de g en 0: ni iguales ni equivalentes por x -> kx a los de las fuentes.
    mis_polinomios = (sp.series(g, x, 0, 2).removeO(), sp.series(g, x, 0, 3).removeO())
    V.ok(sp.diff(mis_polinomios[0], x) == 0 and all(sp.diff(p[0], x) != 0 for p in taylor.values()),
         "El polinomio de grado 1 de g es constante y los de las cuatro fuentes tienen pendiente no nula: "
         "ninguna sustitución x -> kx los hace coincidir")
    V.ok(all(mis_polinomios != p for p in taylor.values()),
         "Los polinomios de Taylor de grados 1 y 2 de g no son los de ninguna de las cuatro fuentes")


resto()
sinusoide()
complejos()
corte()
fracciones_unitarias()
cifras()
área()
no_repite_oficial(*comparación())

tiempos = [pregunta["t_estimado_min"] for pregunta in V.preguntas]
V.ok(all(isinstance(tiempo, int) and tiempo > 0 for tiempo in tiempos),
     "Cada pregunta tiene un tiempo estimado positivo")
V.ok(sum(tiempos) <= 52, "El estimado total deja al menos ocho minutos de margen")
V.fin()
