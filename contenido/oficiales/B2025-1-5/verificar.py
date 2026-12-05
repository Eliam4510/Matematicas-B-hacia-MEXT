"""Verificación de los cálculos y las prácticas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)

R = sp.Rational
n = sp.Symbol("n", integer=True, positive=True)
actual, anterior, A, c = sp.symbols("actual anterior A c")


def comprobar(razon, inicial, aporte, formula):
    V.igual(formula.subs(n, 1), inicial, "dato inicial de la fórmula")
    V.igual(razon*formula - formula.subs(n, n-1), aporte, "la fórmula satisface la recurrencia")


def cubrir(razon, archivo, dato, numerador, fragmentos):
    b1 = razon**2 * dato
    V.igual(numerador.subs(n, 1), b1, "numerador en el primer índice")
    V.igual(numerador-numerador.subs(n, n-1), numerador.diff(n), "numerador afín: diferencia")
    V.igual(razon**n * (razon*actual - anterior), razon**(n+1)*actual - razon**n*anterior,
            "multiplicar por la potencia del índice", en=(archivo, fragmentos[0]))
    formula = numerador / razon**(n+1)
    V.igual(formula.subs(n, 3), (b1 + 2*numerador.diff(n))/razon**4, "tercer término",
            en=[(archivo, fr) for fr in fragmentos[1:]])
    return formula


oficial = cubrir(2, "solucion", 2, n+7,
                  [r"2^{k+1}a_k-", "Definimos", "b_1=2", "b_n=8", r"a_n=\dfrac{n+7}"])
comprobar(2, 2, 1/2**n, oficial)
V.clave([oficial.subs(n, 3), r"n + 7"])
# El símbolo n del verificador principal es real. La clave anterior se compara como expresión.
general = (4*A+(n-1)*c)/2**(n+1)
comprobar(2, A, c/2**n, general)
V.igual((general*2**(n+1)).diff(n), c, "diferencia con aporte constante",
        en=[("solucion", r"b_1=4A"), ("solucion", r"4A+(n-1)c")])
kk = sp.Symbol("kk", integer=True, positive=True)
aportes = sp.summation(1/(2**(kk+1)*2**(n-kk)), (kk, 2, n))
V.igual(aportes, (n-1)/2**(n+1), "los n−1 aportes posteriores tienen el mismo denominador",
        en=[("solucion", r"\sum_{k=2}^n\dfrac{1}"), ("solucion", r"=\dfrac{8}{2^{n+1}}")])
V.igual(2/2**(n-1) + aportes, oficial, "sustitución repetida: aporte inicial y los n−1 posteriores",
        en=[("solucion", r"\sum_{k=2}^n\dfrac{1}"), ("solucion", r"=\dfrac{8}{2^{n+1}}")])
V.ok((n+8).subs(n, 1) != (n+7).subs(n, 1), "contar un incremento de más incumple el dato inicial")

gemela = cubrir(5, "respuestas:gemela", R(3, 5), 3*n+12,
                 [r"5^{k+1}a_k-", "Con $b_k", "b_n=15", r"a_n=\dfrac"])
comprobar(5, R(3, 5), 3/5**n, gemela)
variacion = (8+n*(n+1)/2)/3**(n+1)
comprobar(3, 1, n/3**n, variacion)
V.igual(8+n*(n+1)/2 - (8+(n-1)*n/2), n, "variación: incremento no constante",
        en=[("respuestas:variacion", r"3^{k+1}u_k-"), ("respuestas:variacion", "Si $v_k"),
            ("respuestas:variacion", "v_n=9"), ("respuestas:variacion", "u_n=")])
V.ok((9+n*(n+1)/2).subs(n, 1) != 9, "variación: incluir k=1 da un numerador inicial incorrecto")
masa = sp.Integer(70)
for minuto in range(2, 9):
    anterior = masa
    masa = anterior/2 + R(14, 2**(minuto-1))
    V.igual(masa*2**(minuto-1)-anterior*2**(minuto-2), 14, "incremento en la escala de la masa",
            en=[("respuestas:transferencia", "m_k="), ("respuestas:transferencia", "2^{k-1}m_k-")] if minuto == 2 else None)
V.ok(masa == R(21, 16) and masa*128 == 168, "transferencia: masa tras siete actualizaciones",
     en=[("respuestas:transferencia", "2^7m_8"), ("respuestas:transferencia", r"m_8=\dfrac{168}")])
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

revisar_practicas([gemela.subs(n, 3), "3n+12"], [r"\dfrac{8+n(n+1)/2}{3^{n+1}}"], [masa])

indice_c = sp.Symbol("indice_c", integer=True, positive=True)
umbral_c = sp.Rational(1,10**6)


def combinado(j):
    return (2*j+4)/sp.Integer(3)**(j+1)


V.ok(3*combinado(1) == 2 and
     sp.simplify(3**indice_c*combinado(indice_c) -
                 3**(indice_c-1)*combinado(indice_c-1)) == sp.Rational(2,3),
     "incremento normalizado y valor inicial",
     en=("respuestas:combinada", "se multiplica la recurrencia"))
V.ok(combinado(1) == sp.Rational(2,3) and
     sp.simplify(3*combinado(indice_c)-combinado(indice_c-1)-2/3**indice_c) == 0,
     "fórmula verificada por sustitución en la recurrencia",
     en=("respuestas:combinada", "se vuelve a la escala inicial"))
V.igual(sp.simplify(combinado(indice_c)*3**indice_c-2), 2*(indice_c-1)/3,
        "la diferencia con la cota inferior es no negativa",
        en=("respuestas:combinada", "incrementos son positivos"))
revisar_practicas([combinado(n), 15])

# Datos del enunciado (cuatro decimales) y logaritmos exactos para contrastar el redondeo.
L2, L3 = sp.Rational(3010, 10**4), sp.Rational(4771, 10**4)
eps = sp.Rational(5, 10**5)


def log10_exacto(x):
    return sp.N(sp.log(x, 10), 40)


V.ok(abs(log10_exacto(2) - L2) <= eps and abs(log10_exacto(3) - L3) <= eps,
     "los datos redondeados distan de los logaritmos exactos a lo sumo 0.00005",
     en=("respuestas:combinada", "Cada dato tiene error"))
# log10 es creciente (base 10 > 1): comparar con 10^(-6) equivale a comparar log10 con -6.
cotas = [2/sp.Integer(3)**j for j in range(1, 41)]
V.ok(all(combinado(j) >= 2/sp.Integer(3)**j for j in range(1, 41)) and
     all(combinado(j) >= umbral_c or cotas[j-1] < umbral_c for j in range(1, 41)) and
     all(cotas[j-1] >= umbral_c for j in range(1, 14)) and
     all((cotas[j-1] < umbral_c) == (log10_exacto(2) - j*log10_exacto(3) < -6) for j in range(1, 41)),
     "si a_p < 10^-6, entonces 2/3^p < 10^-6, que equivale a log10 2 − p log10 3 < −6",
     en=("respuestas:combinada", r"\log_{10}2-p\log_{10}3<-6"))
V.ok(all((combinado(j) < umbral_c) == (log10_exacto(combinado(j)) < -6) for j in range(1, 41)),
     "log10 conserva el sentido: a_n < 10^-6 equivale a log10 a_n < −6",
     en=[("respuestas:combinada", r"\approx1.5050-7.1565"),
         ("respuestas:combinada", r"\approx0.6020-6.6794")])
cota_c = (6 + L2) / L3
V.ok(6 + L2 == sp.Rational(63010, 10**4) and sp.Rational(1315, 100) <= cota_c < sp.Rational(1325, 100) and
     13*L3 < 6 + L2 and 14*L3 > 6 + L2 and
     sp.floor(sp.N((6 + sp.log(2, 10)) / sp.log(3, 10), 40)) == 13 and
     min(j for j in range(1, 100) if j*L3 > 6 + L2) == 14 and
     not any(2/sp.Integer(3)**j < umbral_c for j in range(1, 14)),
     "cota del índice con los datos: p > 13.2, luego p ≥ 14 (y ningún p ≤ 13 cumple 2/3^p < 10^-6)",
     en=[("respuestas:combinada", r"p\log_{10}3>6+\log_{10}2\approx6.3010"),
         ("respuestas:combinada", r"p>\dfrac{6.3010}{0.4771}")])
V.ok(combinado(14) == 32/sp.Integer(3)**15 and 32 == 2**5 and
     5*L2 - 15*L3 == sp.Rational(-56515, 10**4) > -6 and
     log10_exacto(combinado(14)) > -6 and combinado(14) > umbral_c,
     "a_14: log10 a_14 = 5 log10 2 − 15 log10 3 ≈ −5.6515 > −6, luego a_14 > 10^-6",
     en=[("respuestas:combinada", r"a_{14}=\dfrac{32}{3^{15}}"),
         ("respuestas:combinada", r"{=5\log_{10}2-15\log_{10}3}"),
         ("respuestas:combinada", r"\approx1.5050-7.1565")])
V.ok(combinado(15) == 34/sp.Integer(3)**16 < 36/sp.Integer(3)**16 == 4/sp.Integer(3)**14 and
     34 == 2*17 and 36 == 4*9 and
     2*L2 - 14*L3 == sp.Rational(-60774, 10**4) < -6 and
     log10_exacto(4/sp.Integer(3)**14) < -6 and 4/sp.Integer(3)**14 < umbral_c and
     combinado(15) < umbral_c,
     "a_15 < 4/3^14 y log10(4/3^14) = 2 log10 2 − 14 log10 3 ≈ −6.0774 < −6",
     en=[("respuestas:combinada", r"a_{15}=\dfrac{34}{3^{16}}"),
         ("respuestas:combinada", r"{=2\log_{10}2-14\log_{10}3}"),
         ("respuestas:combinada", r"\approx0.6020-6.6794")])
margen_13 = 6 + L2 - 13*L3
margen_14 = (5*L2 - 15*L3) - (-6)
margen_15 = -6 - (2*L2 - 14*L3)
esquinas = [(L2 + s*eps, L3 + t*eps) for s in (-1, 1) for t in (-1, 1)]
V.ok(margen_13 == sp.Rational(987, 10**4) and margen_14 == sp.Rational(3485, 10**4) and
     margen_15 == sp.Rational(774, 10**4) and
     margen_13 > 14*eps == sp.Rational(7, 10**4) and
     margen_14 > 20*eps == sp.Rational(1, 10**3) and
     margen_15 > 16*eps == sp.Rational(8, 10**4) and
     all(13*b < 6 + a and 5*a - 15*b > -6 and 2*a - 14*b < -6 for a, b in esquinas),
     "márgenes 0.0987, 0.3485 y 0.0774 mayores que los errores 0.0007, 0.001 y 0.0008; las tres "
     "conclusiones valen con cualquier dato dentro del error",
     en=[("respuestas:combinada", r"0.0987>(1+13)"),
         ("respuestas:combinada", r"0.3485>(5+15)"),
         ("respuestas:combinada", r"0.0774>(2+14)")])
razon_c = (indice_c+3)/(3*(indice_c+2))
V.ok(sp.simplify(combinado(indice_c+1)/combinado(indice_c)-razon_c) == 0 and
     sp.simplify((1-razon_c)*3*(indice_c+2)-(2*indice_c+3)) == 0,
     "cociente exacto y estrictamente menor que uno",
     en=("respuestas:combinada", "estrictamente decreciente"))
V.ok(all(combinado(j) > combinado(j+1) for j in range(1, 80)) and
     all(combinado(j) > umbral_c for j in range(1, 15)) and
     all(combinado(j) < umbral_c for j in range(15, 80)) and
     min(j for j in range(1, 80) if combinado(j) < umbral_c) == 15,
     "control exacto: a_n > 10^-6 si n ≤ 14, a_n < 10^-6 si n ≥ 15 y el menor índice es 15",
     en=("respuestas:combinada", "a_n\\ge a_{14}"))

medio_i, tercio_i = sp.Rational(1,2), sp.Rational(1,3)
q_i = sp.Symbol("q_i", positive=True)


def intencion_u(j):
    return (6*j-1)*medio_i**(j+1)


def intencion_v(j):
    return 13*medio_i**(j+1)-6*tercio_i**j


V.ok(2*intencion_u(1) == 2*intencion_v(1) == sp.Rational(5,2),
     "datos iniciales normalizados", en=("respuestas:intencion", "ambas sucesiones"))
V.igual(sp.powsimp(2**indice_c*q_i**indice_c, force=True), (2*q_i)**indice_c,
        "la razón del incremento normalizado es el doble de la añadida",
        en=("respuestas:intencion", "se transforma en el incremento"))
dif_u = sp.simplify(2**indice_c*(intencion_u(indice_c)-medio_i*intencion_u(indice_c-1)))
dif_v = sp.simplify(2**indice_c*(intencion_v(indice_c)-medio_i*intencion_v(indice_c-1)))
V.ok(dif_u == 3 and sp.simplify(dif_v-3*(2*tercio_i)**indice_c) == 0 and
     dif_u.subs(indice_c,3) == dif_u.subs(indice_c,2) and
     dif_v.subs(indice_c,3)/dif_v.subs(indice_c,2) == 2*tercio_i,
     "los incrementos coinciden en el caso resonante y difieren en el otro",
     en=("respuestas:intencion", "da un incremento constante"))
j_i = sp.Symbol("j_i", integer=True, positive=True)
inic_i = sp.Rational(5,2)
acum_u = inic_i + sp.summation(dif_u, (j_i,2,indice_c))
acum_v = inic_i + sp.summation(3*(2*tercio_i)**j_i, (j_i,2,indice_c))
V.igual(acum_u, 3*indice_c-medio_i, "suma de incrementos constantes",
        en=("respuestas:intencion", "incrementos iguales"))
V.igual(acum_v, inic_i+4*(1-(2*tercio_i)**(indice_c-1)), "suma geométrica",
        en=[("respuestas:intencion", "desde el segundo término"),
            ("respuestas:intencion", "también vale para la suma vacía")])
V.ok(sp.simplify(acum_u*medio_i**indice_c-intencion_u(indice_c)) == 0 and
     sp.simplify(acum_v*medio_i**indice_c-intencion_v(indice_c)) == 0,
     "ambas fórmulas restablecen la escala original",
     en=("respuestas:intencion", "se divide cada expresión"))

dos_pasos = [sp.Integer(2)]
for j in (2, 3):
    dos_pasos.append((dos_pasos[-1]+sp.Rational(1, 2**j))/2)
V.ok(dos_pasos[1:] == [sp.Rational(9, 8), sp.Rational(10, 16)] and
     [valor*2**(j+1) for j, valor in enumerate(dos_pasos, 1)] == [8, 9, 10],
     "dos sustituciones directas dan a_2 y a_3 y verifican el patrón de los primeros numeradores",
     en=[("solucion", "sustituir $a_1=2$"), ("solucion", "sustituir $a_2$")])
V.fin()
