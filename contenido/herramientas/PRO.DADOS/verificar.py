"""Verificación del modelo de dados equiprobables y de la probabilidad condicionada."""
import sys
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

m = sp.Symbol("m", positive=True, integer=True)
k = sp.Symbol("k", positive=True, integer=True)
e, h, i = sp.symbols("e h i", positive=True, integer=True)
V.igual((1 / m)**k, m**(-k), "probabilidad de una lista fija",
        en=("herramienta", "Probabilidad de una lista fija"))
V.igual(e * (1 / m)**k, e / m**k, "probabilidad de la unión disjunta",
        en=("herramienta", "Probabilidad de $E$"))
V.igual((i / m**k) / (h / m**k), i / h, "se cancela el peso común al condicionar",
        en=[("herramienta", r"definición de condicionamiento"),
            ("herramienta", "se cancela el factor común")])
pares = list(product(range(1, 5), repeat=2))
suma = Counter(a + b for a, b in pares)
V.ok(suma[2] == 1 and suma[5] == 4,
     "con listas equiprobables, la suma cinco pesa cuatro veces la suma dos")
dados = range(1, 7)
sumas = Counter(a + b for a, b in product(dados, repeat=2))
ternas = Counter(tuple(sorted(tirada)) for tirada in product(dados, repeat=3))
V.ok(len(sumas) == 11 and sumas[7] == 6 and sumas[2] == 1,
     "las once sumas no son equiprobables: la suma siete reúne seis listas y la suma dos solo una")
V.ok(all(n == {1: 1, 2: 3, 3: 6}[len(set(caras))] for caras, n in ternas.items()),
     "el peso de cada terna sin ordenar depende de cuántas caras se repiten")

pesos = {1: sp.Rational(1, 3), 2: sp.Rational(2, 3)}
tiros = list(product(pesos, repeat=2))
masas = {total: sum(pesos[a] * pesos[b] for a, b in tiros if a + b == total)
         for total in (2, 4)}
V.ok(masas == {2: sp.Rational(1, 9), 4: sp.Rational(4, 9)},
     "con un dado cargado, dos grupos de una lista pueden tener pesos distintos")
# El segundo resultado copia el primero, que se obtiene con un dado justo.
caras = range(1, 5)
copias = [(cara, cara) for cara in caras]
masas_conjuntas = {par: sp.Rational(copias.count(par), len(copias))
                   for par in product(caras, repeat=2)}
primera = {cara: sum(masas_conjuntas[cara, b] for b in caras) for cara in caras}
segunda = {cara: sum(masas_conjuntas[a, cara] for a in caras) for cara in caras}
V.ok(all(masas_conjuntas[a, b] == (sp.Rational(1, len(caras)) if a == b else 0)
         and masas_conjuntas[a, b] != primera[a] * segunda[b]
         for a, b in masas_conjuntas),
     "al copiar la primera cara, la masa se concentra en la diagonal y el producto marginal falla")
# Núcleo condicional definido aparte, desde el enunciado («la segunda cara copia la primera»),
# sin usar los recuentos: la masa conjunta contada debe coincidir con P(a)·P(b|a).
nucleo = lambda a, b: 1 if b == a else 0  # noqa: E731
V.ok(all(primera[a] > 0 and masas_conjuntas[a, b] == primera[a] * nucleo(a, b)
         for a, b in masas_conjuntas),
     "la masa conjunta de dos caras es P(a)·P(b|a), con P(b|a) = 1 si b = a y 0 si no")

# Modelo de tres tiradas: la primera justa, la segunda copia de la primera y la tercera
# justa e independiente. Sus 16 resultados son equiprobables y de ellos salen las masas
# de las 64 listas de tres caras, por recuento y sin aplicar ninguna fórmula de producto.
resultados3 = [(a, a, c) for a in caras for c in caras]


def probabilidad(suceso):
    return Fraction(sum(1 for r in resultados3 if suceso(r)), len(resultados3))


def empieza(lista):
    return lambda r: r[:len(lista)] == tuple(lista)


def condicionada(suceso, condicion):
    """P(suceso | condicion) = P(suceso y condicion) / P(condicion), sin proteger el denominador."""
    return probabilidad(lambda r: suceso(r) and condicion(r)) / probabilidad(condicion)


def indefinida(cuenta):
    """Verdadero si la cuenta se detiene por una división entre cero."""
    try:
        cuenta()
    except ZeroDivisionError:
        return True
    return False


def prefijo_nulo(lista):
    """Regla de la herramienta: primer prefijo propio de la lista con probabilidad nula, o None."""
    return next((lista[:n] for n in (1, 2) if probabilidad(empieza(lista[:n])) == 0), None)


listas = list(product(caras, repeat=3))
imposibles = [lista for lista in listas if prefijo_nulo(lista)]
posibles = [lista for lista in listas if not prefijo_nulo(lista)]
V.ok(imposibles
     and all(probabilidad(empieza(lista)) == 0
             and indefinida(lambda: condicionada(empieza(lista[:1]), empieza(lista)))
             and indefinida(lambda: condicionada(empieza(lista), empieza(prefijo_nulo(lista))))
             for lista in imposibles),
     "una lista de caras iniciales imposible tiene masa cero y no admite condicionamiento")
V.ok(posibles
     and all(probabilidad(empieza(lista)) > 0
             and condicionada(empieza(lista[:1]), empieza(lista)) == 1
             and condicionada(empieza(lista), empieza(lista[:2])) == Fraction(1, len(caras))
             for lista in posibles),
     "en cambio, una lista con todos los prefijos posibles pesa más que cero y sí admite condicionamiento")
resultados_equiprobables = list(product(dados, repeat=3))
al_menos_un_seis = sum(6 in tirada for tirada in resultados_equiprobables)
ningun_seis = len(list(product(range(1, 6), repeat=3)))
V.igual(Fraction(al_menos_un_seis, len(resultados_equiprobables)),
        1 - Fraction(ningun_seis, 6**3), "la enumeración directa coincide con el complemento")
V.fin()