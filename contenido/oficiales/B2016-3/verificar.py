"""Verificación de los cálculos y las prácticas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)

R = sp.Rational
a, b, x, p, n = V.simbolos("a b x p n")
k = sp.Symbol("k", integer=True, positive=True)
f = a*x+b
fijo, = sp.solve(f.subs(x, p)-p, p)
iteracion = fijo + a**n*(x-fijo)
q = sp.Symbol("q", nonzero=True)
centrada_anterior = fijo+q*(x-fijo)
centrada_siguiente = fijo+a*q*(x-fijo)
diferencia = (centrada_siguiente-centrada_anterior)/(a*q)
cociente = ((a-1)*x+b)/a
ax, = sp.solve(f-cociente, x)
ay = sp.factor(f.subs(x, ax))
denominador = a**2-a+1

V.igual(fijo, b/(1-a), "abscisa fija", en=("solucion", "p=ap+b"))
V.igual(f-fijo, a*(x-fijo), "centrar la iteración",
        en=("solucion", "f(x)-p=a"))
V.igual(iteracion.subs(n, 1), f, "inicio de la inducción")
V.igual(f.subs(x, centrada_anterior), centrada_siguiente, "paso inductivo de la composición",
        en=("solucion", "f^n(x)=p+"))
V.igual(iteracion, a**n*x+b*(1-a**n)/(1-a), "desarrollar la iteración",
        en=("solucion", "f^n(x)=a^n x+\\dfrac"))
V.igual(centrada_siguiente-centrada_anterior, q*(a-1)*(x-fijo),
        "resta de iteraciones consecutivas", en=("solucion", "f^n(x)-f^{n-1}(x)=a"))
V.igual(diferencia, (a-1)*(x-fijo)/a, "dividir por la potencia n-ésima",
        en=("solucion", r"=\dfrac{a-1}{a}(x-p)"))
V.igual(diferencia, cociente, "cociente independiente de n",
        en=("solucion", r"=\dfrac{(a-1)x+b}{a}"))
V.igual(a*(f-cociente), denominador*x-(1-a)*b, "ecuaciones del cruce equivalentes",
        en=[("solucion", "(a-1)x+b=a^2x+ab"), ("solucion", "(a^2-a+1)x=")])
V.igual(denominador, (a-R(1, 2))**2+R(3, 4), "denominador estrictamente positivo",
        en=("solucion", r"a^2-a+1=\left"))
V.igual(ax, (1-a)*b/denominador, "abscisa del cruce",
        en=("solucion", "x_n="))
V.igual(ay, b/denominador, "ordenada del cruce",
        en=[("solucion", r"y_n}{=a\cdot"), ("solucion", r"=\dfrac{b}{a^2-a+1}")])
V.ok(n not in (cociente.free_symbols | ax.free_symbols | ay.free_symbols),
     "el cociente del inciso (2) y las coordenadas del cruce no contienen a n",
     en=("solucion", "no contienen a"))
for razon in [R(-2, 3), R(1, 4)]:
    pares = razon**(2*k)
    V.ok(sp.limit(pares, k, sp.oo) == sp.limit(razon*pares, k, sp.oo) == 0,
         f"razón {razon}: ambas paridades convergen a cero",
         en=("solucion", r"|a|<1\ \Longrightarrow") if razon < 0 else None)
V.igual(iteracion.subs(a**n, 0), fijo, "queda el punto fijo al anularse la potencia",
        en=("solucion", r"\lim_{n\to\infty} f^n(x)=p"))
V.igual(cociente.subs(x, fijo), 0, "el cociente se anula en el punto fijo")
V.igual(ax-fijo, -a*b/((1-a)*denominador), "abscisa del cruce menos abscisa del punto fijo")
V.ok(sp.solve(sp.simplify(ax-fijo), b) == [0],
     "con a distinto de 0, la abscisa del cruce coincide con la del punto fijo solo si b es cero")
V.ok(ax.subs(b, 0) == fijo.subs(b, 0) == ay.subs(b, 0) == 0,
     "con b = 0 el cruce es (0, 0), el propio punto (p, p)")
for pasos in range(1, 7):
    explicita = a**pasos*x + b*sum(a**j for j in range(pasos))
    V.igual(explicita, iteracion.subs(n, pasos), f"expansión por sustitución, paso {pasos}",
            en=("solucion", r"x+b\sum_{j=0}") if pasos == 6 else None)
trampa_iteracion = a**n*x+b*(1-a**(n+1))/(1-a)
V.ok(all(sp.simplify(trampa_iteracion.subs(n, m) - (a**m*x+b*sum(a**j for j in range(m+1)))) == 0
         for m in range(1, 7)),
     "Trampa: la fórmula con exponente n+1 equivale a sumar n+1 aportes de b, de a^0 a a^n")
V.igual(trampa_iteracion.subs(n, 1), a*x+b*(1+a),
        "Trampa: con n = 1 la fórmula errónea da ax+b(1+a)")
V.igual(trampa_iteracion.subs(n, 1)-f, a*b,
        "Trampa, comprobación: con n = 1 debe salir ax+b, y la fórmula errónea se pasa en ab")
V.igual(trampa_iteracion-iteracion, b*a**n,
        "Trampa: el exponente n+1 añade un sumando b·a^n que no existe")
V.clave([iteracion, cociente, ax, ay, fijo])

gemela_f = f.subs({a: -R(1, 2), b: 35})
gemela_p, = sp.solve(gemela_f-x, x)
gemela_iter = gemela_p+(-R(1, 2))**n*(x-gemela_p)
gemela_cociente = cociente.subs({a: -R(1, 2), b: 35})
gemela_x, = sp.solve(gemela_cociente-gemela_f, x)
gemela_y = gemela_f.subs(x, gemela_x)
V.ok(gemela_p == R(70, 3) and gemela_f.subs(x, gemela_p) == gemela_p,
     "gemela: punto fijo y límite al decaer la potencia",
     en=[("respuestas:gemela", r"p=-\frac12"), ("respuestas:gemela", r"\lim_{n\to\infty}")])
V.igual(gemela_f-gemela_p, -R(1, 2)*(x-gemela_p), "gemela: centrar",
        en=("respuestas:gemela", "f(x)-p="))
V.igual(gemela_f.subs(x, gemela_iter), gemela_iter.subs(n, n+1), "gemela: paso inductivo",
        en=("respuestas:gemela", "f^n(x)=p+"))
V.igual(gemela_cociente, 3*(x-gemela_p), "gemela: cociente sin potencia",
        en=[("respuestas:gemela", r"=\dfrac{-1/2-1}"), ("respuestas:gemela", "=3(x-p)")])
V.ok((gemela_x, gemela_y) == (30, 20) and gemela_cociente.subs(x, gemela_x) == gemela_y,
     "gemela: cruce único en (30, 20)",
     en=[("respuestas:gemela", r"3x-70=-\dfrac"), ("respuestas:gemela", r"x=30,\qquad")])

g = 9-x
V.igual(g.subs(x, g), x, "variación: g es una involución",
        en=[("respuestas:variacion", "g(g(x))"), ("respuestas:variacion", "g^{2j}(x)")])
limite_var, = sp.solve(g-x, x)
V.igual(limite_var, R(9, 2), "variación: ambas paridades coinciden solo en 9/2",
        en=("respuestas:variacion", "x=9-x"))

sensor = x/3+18
equilibrio, = sp.solve(sensor-x, x)
V.igual(equilibrio, 27, "transferencia: lectura fija",
        en=("respuestas:transferencia", "p=p/3+18"))
V.igual(sensor-equilibrio, (x-equilibrio)/3, "transferencia: escala de la distancia",
        en=("respuestas:transferencia", "|x_j-p|"))
lectura = sp.Integer(25)
distancias = [abs(lectura-equilibrio)]
V.igual(distancias[0], 2, "transferencia: desviación inicial",
        en=("respuestas:transferencia", "|x_0-p|"))
for paso in range(1, 6):
    lectura = sensor.subs(x, lectura)
    distancias.append(abs(lectura-equilibrio))
pasos = min(j for j, distancia in enumerate(distancias) if distancia <= R(1, 27))
V.ok(pasos == 4 and distancias[4] == R(2, 81) <= R(1, 27) < R(2, 27) == distancias[3],
     "transferencia: cuarto paso es el mínimo admisible",
     en=[("respuestas:transferencia", r"\dfrac{2}{81}"), ("respuestas:transferencia", "El mínimo")])
def revisar_enunciado():
    """Comparar el inglés literal conservando las etiquetas de los incisos."""
    import re

    def plano(texto):
        texto = re.sub(r"\\Inciso\{([^}]*)\}", r"\1", texto)
        texto = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", "", texto)
        for marca in (r"\(", r"\)", r"\[", r"\]", "$", "<br>"):
            texto = texto.replace(marca, "")
        return re.sub(r"\s+", "", texto)

    tex = Path(__file__).with_name("enunciado.tex").read_text(encoding="utf-8")
    ingles = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", tex, re.S)[1]
    esperadas = [str(n) for n in range(1, int(float(V.fila["casillas"]))+1)]
    V.enunciado_difiere("el lector de cifras omite las etiquetas de \\Inciso que sí conserva el CSV")
    V.ok(plano(ingles) == plano(V.fila["enunciado"]), "inglés literal, incluidas las etiquetas de inciso")
    V.ok(re.findall(r"\\casilla\{(\d+)\}", ingles) == esperadas
         and re.findall(r"\\cnum\{(\d+)\}", tex) == esperadas, "casillas y traducción en orden")

def revisar_practicas(*respuestas):
    """Detectar una respuesta de práctica que repita una clave oficial completa."""
    filas = C.leer_csv(C.DATOS / "problemas.csv")
    for respuesta in respuestas:
        choques = []
        for fila in filas:
            clave = fila["clave"].split(" | ")
            if len(clave) != len(respuesta):
                continue
            for valor in respuesta:
                match = next((c for c in clave if V._coincide(valor, c)), None)
                if match is not None:
                    clave.remove(match)
            if not clave:
                choques.append(fila["id"])
        V.ok(not choques, f"clave de práctica {respuesta} sin coincidencias: {choques}")

revisar_enunciado()
revisar_practicas([gemela_iter, gemela_cociente, gemela_x, gemela_y, gemela_p],
                  [x, g, limite_var], [equilibrio, pasos])
for etiqueta, valor in [("gemela, abscisa del cruce", gemela_x), ("gemela, ordenada del cruce", gemela_y),
                        ("gemela, límite", gemela_p), ("variación, único límite", limite_var),
                        ("transferencia, lectura límite", equilibrio), ("transferencia, calibraciones", pasos)]:
    V.ok(not clave_de_algun_oficial(valor),
         f"{etiqueta}: {valor} no es la clave de una sola casilla de ningún oficial: {clave_de_algun_oficial(valor)}")

omega_c = sp.cos(2*sp.pi/3)+sp.I*sp.sin(2*sp.pi/3)
V.ok(sp.expand(omega_c**2) == -sp.Rational(1,2)-sp.I*sp.sqrt(3)/2 and
     omega_c == -sp.Rational(1,2)+sp.I*sp.sqrt(3)/2,
     "valores exactos de las dos primeras potencias",
     en=("respuestas:combinada", "se duplica el ángulo"))
V.ok([sp.expand(omega_c**j) == 1 for j in (1,2,3)] == [False,False,True],
     "orden exacto de la raíz de la unidad", en=("respuestas:combinada", "completan"))

despl_c, punto_c = sp.symbols("despl_c punto_c", complex=True)
fijo_c = despl_c/(1-omega_c)


def afin_c(z):
    return omega_c*z+despl_c


V.ok(sp.solve(afin_c(punto_c)-punto_c,punto_c)[0].equals(fijo_c),
     "punto fijo único", en=("respuestas:combinada", "se resuelve"))
V.igual(afin_c(punto_c)-fijo_c, omega_c*(punto_c-fijo_c),
        "conjugación por traslación", en=("respuestas:combinada", "se resta"))
omega_sim_c, etapa_c, diferencia_c = sp.symbols("omega_sim_c etapa_c diferencia_c")
V.igual(omega_sim_c*(omega_sim_c**etapa_c*diferencia_c),
        omega_sim_c**(etapa_c+1)*diferencia_c,
        "paso inductivo de la iteración centrada", en=("respuestas:combinada", "cada iteración"))
V.igual(afin_c(fijo_c), fijo_c, "la órbita del punto fijo tiene período uno",
        en=("respuestas:combinada", "primer retorno"))
V.ok([sp.expand(omega_c**j-1) == 0 for j in (1,2,3)] == [False,False,True],
     "el factor de retorno para puntos distintos del fijo se anula primero en tres",
     en=("respuestas:combinada", "se puede dividir"))
V.ok(all(sp.simplify(iterado-fijo_c-1) != 0 for iterado in [
         afin_c(fijo_c+1), afin_c(afin_c(fijo_c+1))]) and
     sp.simplify(afin_c(afin_c(afin_c(punto_c)))-punto_c) == 0,
     "orden del mapa: dos contraejemplos y tercera potencia idéntica",
     en=("respuestas:combinada", "desplazan el punto"))

V.fin()
