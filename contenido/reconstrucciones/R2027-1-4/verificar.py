"""Verificación de R24 · MEXT 2027 · Sección 1 · Pregunta 4 (R2027-1-4), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (número de dados y sumas, leídos de la columna «enunciado» de
     contenido/reconstrucciones/reconstrucciones.csv) y la clave consensuada (V.clave), obtenida por
     enumeración exacta de los 36 pares y las 216 ternas ordenadas; cada renglón de la Solución, contra esa
     enumeración (listas de pares y de combinaciones, órdenes de cada combinación, comprobación por la primera cara);
  2. la hipótesis de dados equilibrados e independientes, con contraejemplos (dado cargado, dados dependientes);
  3. la Discusión (D2(s), D3(s), simetría, máximos, función generatriz, combinaciones sin orden, cotas con
     exclusión) en todos los enteros s pertinentes, y la cita a otros problemas contra su clave oficial;
  4. la Trampa y las reglas de «Lo que te llevas», con un contraejemplo de cada hipótesis;
  5. la práctica gemela, a partir de su enunciado: misma estructura, respuesta única y limpia, su solución y
     V.clave_ajena con los valores calculados, que son los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2027-1-4/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from collections import Counter
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
CARAS = range(1, 7)
R = sp.Rational
NUMEROS = {"two": 2, "three": 3}


def listas(k, caras=CARAS):
    """Listas ordenadas de caras de k dados."""
    return list(product(caras, repeat=k))


def D(k, s):
    """Número de listas ordenadas de k dados de seis caras con suma s (enumeración)."""
    return sum(1 for t in listas(k) if sum(t) == s)


def combinaciones(k, s):
    """Combinaciones de caras sin orden (multiconjuntos, escritos de menor a mayor) con suma s."""
    return sorted(m for m in combinations_with_replacement(CARAS, k) if sum(m) == s)


def ordenes(m):
    """Número de órdenes distintos de las caras de una combinación."""
    return len(set(permutations(m)))


def prob_suma(k, s, p):
    """Probabilidad de la suma s con k dados independientes de ley p (diccionario cara → probabilidad)."""
    return sum(sp.prod([p[c] for c in t]) for t in listas(k) if sum(t) == s)


def datos(texto, patron_dados, patron_suma):
    """(número de dados, suma) de cada frase del enunciado, en orden."""
    dados = [NUMEROS[w] for w in re.findall(patron_dados, texto)]
    sumas = [int(n) for n in re.findall(patron_suma, texto)]
    return list(zip(dados, sumas))


# =============================================================================================
# 1. Datos del enunciado y Solución (solucion.tex)
# =============================================================================================
enun = V.fila["enunciado"]
DATOS = datos(enun, r"rolling (two|three) dice", r"(?:a sum of|their faces is) \\\((\d+)\\\)")
V.ok(len(DATOS) == 2 and [k for k, _ in DATOS] == [2, 3],
     f"datos del enunciado: dos frases, con dos y con tres dados: {DATOS}")
(K1, S1), (K2, S2) = DATOS
justo = {c: R(1, 6) for c in CARAS}

pares = listas(K1)
V.ok(len(pares) == 6**K1 == 36 and all(sp.prod([justo[c] for c in t]) == R(1, 36) for t in pares),
     "con dos dados equilibrados e independientes hay 36 pares, cada uno con probabilidad (1/6)(1/6) = 1/36",
     en=("solucion", "pares $(a, b)$, cada uno con probabilidad"))
fav1 = [t for t in pares if sum(t) == S1]
V.ok(fav1 == [(1, 3), (2, 2), (3, 1)] and [a for a, _ in fav1] == [a for a in CARAS if 1 <= S1 - a <= 6],
     "a + b = 4: los pares son (1, 3), (2, 2) y (3, 1), uno por cada a con 1 ≤ 4 − a ≤ 6, es decir, 1 ≤ a ≤ 3",
     en=("solucion", "$(1, 3)$, $(2, 2)$ y $(3, 1)$"))
P1 = R(len(fav1), len(pares))
V.ok(P1 == prob_suma(K1, S1, justo) and (len(fav1), len(pares)) == (3, 36),
     "casilla ①: 3/36 = 1/12, igual a la suma de las probabilidades de los pares favorables",
     en=("solucion", "Casilla \\cnum{1}:"))

ternas = listas(K2)
fav2 = [t for t in ternas if sum(t) == S2]
comb = combinaciones(K2, S2)
por_menor = {m0: [m for m in comb if m[0] == m0] for m0 in CARAS}
V.ok(por_menor[1] == [(1, 3, 6), (1, 4, 5)] and all(m[1] + m[2] == S2 - 1 and m[2] <= 6 for m in por_menor[1]),
     "menor cara 1: {1, 3, 6} y {1, 4, 5}; las otras dos suman 9, ninguna mayor que 6",
     en=("solucion", "Menor cara $1$: $\\{1, 3, 6\\}$"))
V.ok(por_menor[2] == [(2, 2, 6), (2, 3, 5), (2, 4, 4)] and all(m[1] + m[2] == S2 - 2 for m in por_menor[2]),
     "menor cara 2: {2, 2, 6}, {2, 3, 5} y {2, 4, 4}; las otras dos suman 8",
     en=("solucion", "Menor cara $2$: $\\{2, 2, 6\\}$"))
V.ok(por_menor[3] == [(3, 3, 4)] and all(por_menor[m0] == [] for m0 in (4, 5, 6)) and 3 * 4 > S2,
     "menor cara 3: {3, 3, 4}; con menor cara 4 o más la suma es al menos 4 + 4 + 4 = 12 > 10",
     en=("solucion", "Menor cara $3$: $\\{3, 3, 4\\}$"))
V.ok(sorted(sum(por_menor.values(), [])) == comb == sorted({tuple(sorted(t)) for t in fav2}) and len(comb) == 6,
     "las seis combinaciones de la lista son todas: son exactamente las caras, sin orden, de las ternas con suma 10")
distintas = [m for m in comb if len(set(m)) == 3]
dobles = [m for m in comb if len(set(m)) == 2]
triples = [m for m in comb if len(set(m)) == 1]
V.ok(distintas == [(1, 3, 6), (1, 4, 5), (2, 3, 5)] and all(ordenes(m) == 6 for m in distintas)
     and sum(ordenes(m) for m in distintas) == 18,
     "caras distintas: {1, 3, 6}, {1, 4, 5}, {2, 3, 5}, con 3! = 6 órdenes cada una: 18 ternas",
     en=("solucion", "Caras distintas: $\\{1, 3, 6\\}$"))
V.ok(dobles == [(2, 2, 6), (2, 4, 4), (3, 3, 4)] and all(ordenes(m) == 3 for m in dobles)
     and sum(ordenes(m) for m in dobles) == 9,
     "dos caras iguales: {2, 2, 6}, {2, 4, 4}, {3, 3, 4}, con 3 órdenes cada una: 9 ternas",
     en=("solucion", "Dos caras iguales: $\\{2, 2, 6\\}$"))
V.ok(triples == [] and S2 % 3 != 0 and len(fav2) == sum(ordenes(m) for m in comb) == 27,
     "ninguna combinación con tres caras iguales (10 no es múltiplo de 3) y 18 + 9 = 27 = número de ternas "
     "con a + b + c = 10, por enumeración directa de las 216",
     en=("solucion", "ternas con $a + b + c = 10$"))
P2 = R(len(fav2), len(ternas))
V.ok(P2 == prob_suma(K2, S2, justo) and len(ternas) == 216,
     "casilla ②: 27/216 = 1/8, igual a la suma de las probabilidades de las ternas favorables",
     en=("solucion", "Casilla \\cnum{2}:"))
primera = [(S2 - a, D(K1, S2 - a)) for a in CARAS]
V.ok([s for s, _ in primera] == [9, 8, 7, 6, 5, 4] and [n for _, n in primera] == [4, 5, 6, 5, 4, 3]
     and all(sum(1 for t in fav2 if t[0] == a) == D(K1, S2 - a) for a in CARAS),
     "fijada la primera cara a = 1, …, 6, b + c vale 9, …, 4, con 4, 5, 6, 5, 4, 3 pares (las ternas favorables "
     "con esa primera cara)", en=("solucion", "Para $a = 1, \\ldots, 6$, la suma $b + c$ vale"))
V.ok(sum(n for _, n in primera) == len(fav2), "4 + 5 + 6 + 5 + 4 + 3 = 27 coincide con el recuento",
     en=("solucion", "coincide con el recuento anterior"))
V.clave([P1, P2])

# Hipótesis de dados equilibrados e independientes (la Solución dice que son necesarias: sin ellas la
# respuesta no queda determinada; basta un ejemplo de dados cargados con otras probabilidades)
cargado = {1: R(1, 2), **{c: R(1, 10) for c in range(2, 7)}}
V.ok(sum(cargado.values()) == 1 and all(v > 0 for v in cargado.values())
     and prob_suma(K1, S1, cargado) != P1 and prob_suma(K2, S2, cargado) != P2,
     f"hipótesis «equilibrados»: existen dados cargados (cada uno con P(1) = 1/2 y 1/10 en cada otra cara) con "
     f"probabilidades {prob_suma(K1, S1, cargado)} y {prob_suma(K2, S2, cargado)}, no 1/12 y 1/8")
copia = R(sum(1 for a in CARAS if 2 * a == S1), 6)
V.ok(copia != P1, f"hipótesis «independientes»: si el segundo dado repite la cara del primero, P(suma 4) = {copia}")
e20 = OFICIALES["B2020-2"]
sol20 = (Path(__file__).resolve().parents[2] / "oficiales" / "B2020-2" / "solucion.tex").read_text(encoding="utf-8")
V.ok("fair" not in e20["enunciado"].lower() and "Cast a dice 3 times" in e20["enunciado"]
     and "independ" not in e20["enunciado"].lower()
     and "Los lanzamientos se toman independientes y equiprobables" in sol20
     and e20["clave"].split(" | ")[0].strip() == r"\dfrac{67}{72}",
     "cita B2020-2, contra su enunciado y su solución: el enunciado lanza un dado tres veces sin decir que es "
     "equilibrado ni que los lanzamientos son independientes, y su solución los toma independientes y "
     "equiprobables (clave oficial de (1): 67/72)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
ENTEROS = range(-6, 28)


def D2f(s):
    return 6 - abs(s - 7) if 2 <= s <= 12 else 0


V.ok(all(D2f(s) == D(2, s) for s in ENTEROS)
     and all(D(2, s) == len([a for a in CARAS if 1 <= s - a <= 6]) for s in ENTEROS)
     and all([a for a in CARAS if 1 <= s - a <= 6] == list(range(1, s)) for s in range(2, 8))
     and all([a for a in CARAS if 1 <= s - a <= 6] == list(range(s - 6, 7)) for s in range(7, 13)),
     "D2(s) = 6 − |s − 7| para 2 ≤ s ≤ 12 y 0 para cualquier otro entero s; a va de 1 a s − 1 si s ≤ 7 y "
     "de s − 6 a 6 si s ≥ 7", en=("solucion", "$D_2(s) = 6 - \\lvert s - 7 \\rvert$ si"))
expr2 = {s: 6 - abs(s - 7) for s in ENTEROS}
V.ok([s for s in ENTEROS if expr2[s] == D(2, s)] == list(range(1, 14))
     and all(expr2[s] < 0 == D(2, s) for s in ENTEROS if s <= 0 or s >= 14)
     and expr2[14] == -1 and expr2[1] == expr2[13] == 0 == D(2, 1) == D(2, 13),
     "cota de D2: 6 − |s − 7| coincide con D2(s) exactamente para 1 ≤ s ≤ 13 (en s = 1 y s = 13 ambas valen 0); "
     "para s ≤ 0 o s ≥ 14 es negativa (s = 14 da −1) aunque D2(s) = 0")
V.ok(all(D(3, s) == sum(D(2, s - a) for a in CARAS) for s in ENTEROS),
     "D3(s) = D2(s − 1) + … + D2(s − 6) para todo entero s (se fija la primera cara)",
     en=("solucion", "D_3(s) = D_2(s - 1) + D_2(s - 2)"))
V.ok(all(D(3, s) == D(3, 21 - s) for s in ENTEROS)
     and all(sum(7 - c for c in t) == 21 - sum(t) for t in ternas) and len({tuple(7 - c for c in t) for t in ternas}) == 216,
     "D3(s) = D3(21 − s) para todo entero s: (a, b, c) ↦ (7 − a, 7 − b, 7 − c) es biyectiva y cambia s por 21 − s",
     en=("solucion", "$D_3(s) = D_3(21 - s)$ para todo entero $s$"))
tabla = [D(3, s) for s in range(3, 11)]
V.ok(tabla == [1, 3, 6, 10, 15, 21, 25, 27] and tabla == [sum(D2f(s - a) for a in CARAS) for s in range(3, 11)],
     f"D3(3), …, D3(10) = {tabla}, cada uno suma de seis valores consecutivos de D2",
     en=("solucion", "De $s = 3$ a $s = 10$"))
# Justificación impresa del máximo: la tabla de s = 3 a 10 es estrictamente creciente, la simetría lleva cada
# s de 11 a 18 a 21 − s, entre 3 y 10, y fuera de 3..18 no hay ternas; de ahí, máximo 27 solo en 10 y 11.
creciente = all(tabla[i] < tabla[i + 1] for i in range(len(tabla) - 1))
fuera = all(D(3, s) == 0 for s in ENTEROS if not 3 <= s <= 18)
maximo_tabla = tabla[-1]
modas_tabla = [s for s in range(3, 11) if D(3, s) == maximo_tabla] + \
    [s for s in range(11, 19) if D(3, 21 - s) == maximo_tabla]
maximo = max(D(3, s) for s in ENTEROS)
V.ok(creciente and fuera and modas_tabla == [10, 11] and maximo_tabla == maximo == 27
     and [s for s in ENTEROS if D(3, s) == maximo] == modas_tabla and R(maximo, 216) == P2,
     "las sumas más probables con tres dados son 10 y 11, con 27 ternas y probabilidad 1/8 cada una: la tabla crece "
     "estrictamente de s = 3 a s = 10 y la simetría lleva s = 11, …, 18 a 21 − s = 10, …, 3",
     en=("solucion", "la tabla crece hasta $s = 10$"))
todas = list(combinations_with_replacement(CARAS, 3))
V.ok(len(todas) == 56 == sp.binomial(8, 3) and R(len(comb), len(todas)) == R(3, 28) != P2,
     "56 combinaciones sin orden; tomarlas como equiprobables daría 6/56 = 3/28 ≠ 1/8")
V.ok(all(ordenes(m) == sum(1 for t in ternas if tuple(sorted(t)) == m) for m in todas),
     "cada combinación pesa tanto como el número de órdenes distintos de sus caras")
e23 = OFICIALES["B2023-3"]
V.ok("a < b < c" in e23["enunciado"] and e23["clave"].split(" | ")[0].strip() == r"\dfrac{5}{54}"
     and R(sp.binomial(6, 3), 216) == R(5, 54)
     and all(sum(1 for t in permutations(m) if t[0] < t[1] < t[2]) == 1 for m in todas if len(set(m)) == 3)
     and all(sum(1 for t in permutations(m) if t[0] < t[1] < t[2]) == 0 for m in todas if len(set(m)) < 3),
     "cita B2023-3: pide P(a < b < c) (clave oficial 5/54 = C(6, 3)/216); cada conjunto de tres caras distintas "
     "da exactamente una terna creciente entre sus seis órdenes")
zz = sp.Symbol("z")
gen = sp.Poly(sp.expand(sum(zz**c for c in CARAS)**3), zz)
V.ok(all(gen.coeff_monomial(zz**s) == D(3, s) for s in range(0, 19)) and gen.coeff_monomial(zz**S2) == 27,
     "los coeficientes de (z + … + z^6)^3 son D3(s); el de z^10 es 27")
# Método general: soluciones enteras con cotas
sin_cota = [t for t in product(range(0, 8), repeat=3) if sum(t) == S2 - 3]
V.ok(len(sin_cota) == sp.binomial(9, 2) == 36, "a' + b' + c' = 7 en enteros ≥ 0: C(9, 2) = 36 soluciones",
     en=("solucion", "Sin la cota superior:"))
con_a6 = [t for t in sin_cota if t[0] >= 6]
V.ok(len(con_a6) == sp.binomial(3, 2) == 3 == len([t for t in sin_cota if t[1] >= 6]) == len([t for t in sin_cota if t[2] >= 6])
     and all(sum((t[0] - 6, t[1], t[2])) == 1 for t in con_a6),
     "con a' ≥ 6: a' − 6 + b' + c' = 1, C(3, 2) = 3 soluciones, e igual con b' o c'",
     en=("solucion", "Con $a' \\ge 6$"))
V.ok(all(sum(1 for v in t if v >= 6) <= 1 for t in sin_cota) and 6 + 6 > S2 - 3,
     "dos variables no pasan de 5 a la vez: 6 + 6 = 12 > 7", en=("solucion", "Dos variables no pasan de"))
V.ok(len(sin_cota) - 3 * len(con_a6) == len([t for t in sin_cota if max(t) <= 5]) == len(fav2),
     "36 − 3 · 3 = 27 = número de soluciones con 0 ≤ a', b', c' ≤ 5 = ternas con suma 10",
     en=("solucion", "36 - 3 \\cdot 3 = 27"))

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
error = 6 * len(comb)
V.ok(error == 36 and R(error, 216) == R(1, 6) != P2 and error - len(fav2) == 3 * len(dobles) == 9
     and sorted(set(permutations((2, 2, 6)))) == [(2, 2, 6), (2, 6, 2), (6, 2, 2)],
     "Trampa: 6 combinaciones × 3! = 36 ternas daría 1/6; {2, 2, 6} solo tiene 3 órdenes y sobran 3 · 3 = 9")
comb_dos = sorted(m for m in combinations_with_replacement(CARAS, 2) if sum(m) == S1)
V.ok(comb_dos == [(1, 3), (2, 2)] and 2 * len(comb_dos) == 4 != len(fav1) == 3 and sum(n for _, n in primera) != 36,
     "Trampa, comprobación: el mismo error da 4 pares para la suma 4 con dos dados, pero son 3; y 27 ≠ 36")
# Regla 1: con k ≥ 2 dados, las sumas no son equiprobables (D(k, k) = 1 y D(k, k + 1) = k); con k = 1, sí
#   Caso general: (z + … + z^6)^k = z^k (1 + z + … + z^5)^k, así que D(k, k + j) es el coeficiente de w^j en
#   (1 + w + … + w^5)^k;
#   su serie con k simbólico da 1 + k·w + O(w²), es decir, D(k, k) = 1 y D(k, k + 1) = k para todo k ≥ 1.
kk, ww = sp.symbols("k w", positive=True, integer=True)
serie = sp.series(sum(ww**j for j in range(6))**kk, ww, 0, 2).removeO()
general = sp.expand(serie - (1 + kk * ww)) == 0
#   Contraste numérico con los coeficientes de (z + … + z^6)^k para k = 2, …, 8 y por enumeración para k = 2, 3, 4.
polis = {k: sp.Poly(sp.expand(sum(zz**c for c in CARAS)**k), zz) for k in range(2, 9)}
V.ok(general and all(polis[k].coeff_monomial(zz**k) == 1 and polis[k].coeff_monomial(zz**(k + 1)) == k
                     for k in polis)
     and all(D(k, k) == 1 and D(k, k + 1) == k for k in (2, 3, 4)) and len({D(1, s) for s in CARAS}) == 1,
     "regla 1, hipótesis k ≥ 2: para todo k (serie con k simbólico; coeficientes para k = 2, …, 8) la suma k sale "
     "con una sola lista y la k + 1 con k listas (exactamente una cara 2), distintas si k ≥ 2; con un dado, las seis "
     "sumas son equiprobables")
V.ok(all(any(prob_suma(k, s, cargado) != R(D(k, s), 6**k) for s in range(k, 6 * k + 1)) for k in (2, 3))
     and prob_suma(2, S1, cargado) != R(D(2, S1), 6**2) and prob_suma(3, S2, cargado) != R(D(3, S2), 6**3),
     "regla 1, hipótesis «equilibrados»: con el dado cargado la probabilidad de una suma no es (listas con esa suma) / 6^k, "
     "con k = 2 y con k = 3 (sumas 4 y 10)")


def ley_copia(k):
    """Ley conjunta de k dados que repiten la cara del primero, que es equilibrado."""
    return {t: (R(1, 6) if len(set(t)) == 1 else 0) for t in listas(k)}


def prob_copia(k, s):
    """Probabilidad de la suma s con la ley conjunta de ley_copia(k)."""
    return sum(p for t, p in ley_copia(k).items() if sum(t) == s)


V.ok(all(sum(prob_copia(k, s) for s in range(k, 6 * k + 1)) == 1 for k in (2, 3))
     and all(sum(p for t, p in ley_copia(k).items() if t[i] == c) == R(1, 6)
             for k in (2, 3) for i in range(k) for c in CARAS)
     and any(ley_copia(2)[t] != R(1, 36) for t in listas(2))
     and all(any(prob_copia(k, s) != R(D(k, s), 6**k) for s in range(k, 6 * k + 1)) for k in (2, 3))
     and prob_copia(2, S1) == copia != R(D(2, S1), 6**2) and prob_copia(3, S2) != R(D(3, S2), 6**3),
     f"regla 1, hipótesis «independientes»: si cada dado repite la cara del primero (cada uno equilibrado por "
     f"separado), P(suma 4) = {prob_copia(2, S1)} ≠ {R(D(2, S1), 36)} con k = 2 y P(suma 10) = "
     f"{prob_copia(3, S2)} ≠ {R(D(3, S2), 216)} con k = 3: no es (listas con esa suma) / 6^k")
V.ok(all(ordenes(m) == {3: sp.factorial(3), 2: 3, 1: 1}[len(set(m))] for m in todas),
     "regla 2: tres caras distintas, 3! = 6 órdenes; exactamente dos iguales, 3; tres iguales, 1 (las 56 combinaciones)")
V.ok(all(D(3, s) == D(3, 21 - s) for s in ENTEROS) and [s for s in ENTEROS if D(3, s) == maximo] == [10, 11],
     "regla 3: simetría s ↔ 21 − s para todo entero s y máximos 10 y 11 con 27 ternas")
SUMAS3 = range(3, 19)
pc = {s: prob_suma(3, s, cargado) for s in SUMAS3}
modas_c = [s for s in SUMAS3 if pc[s] == max(pc.values())]
V.ok(sum(pc.values()) == 1 and pc[3] != pc[18] and not set(modas_c) & {10, 11},
     f"regla 3, hipótesis «equilibrados»: con el dado cargado P(suma 3) = {pc[3]} ≠ P(suma 18) = {pc[18]} "
     f"y la suma más probable es {modas_c}, no 10 ni 11")
iguales = {s: R(sum(1 for a in CARAS if 3 * a == s), 6) for s in SUMAS3}
modas_i = [s for s in SUMAS3 if iguales[s] == max(iguales.values())]
V.ok(sum(iguales.values()) == 1 and not set(modas_i) & {10, 11},
     f"regla 3, hipótesis «independientes»: si los tres dados muestran siempre la misma cara (equilibrada), "
     f"las sumas más probables son {modas_i}, no 10 ni 11")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
prac = (CARPETA / "practica.tex").read_text(encoding="utf-8")
DG = datos(prac, r"rolling (two|three) dice", r"(?:a sum of|their faces is) \$(\d+)\$")
V.ok(len(DG) == 2 and [k for k, _ in DG] == [2, 3] and [s for _, s in DG] != [S1, S2],
     f"gemela: mismo esqueleto (dos y tres dados), otras sumas: {DG}")
(G1, T1), (G2, T2) = DG
favg1 = [t for t in listas(G1) if sum(t) == T1]
V.ok(favg1 == [(2, 6), (3, 5), (4, 4), (5, 3), (6, 2)] and [a for a, _ in favg1] == list(range(2, 7))
     and T1 % 2 == 0 and (T1 // 2, T1 // 2) in favg1,
     "gemela: a + b = 8 con (2, 6), (3, 5), (4, 4), (5, 3), (6, 2), 2 ≤ a ≤ 6; suma par con un par de caras iguales, "
     "como la suma 4", en=("respuestas", "$(2, 6)$, $(3, 5)$, $(4, 4)$"))
PG1 = R(len(favg1), 36)
V.ok(PG1 == prob_suma(G1, T1, justo) == R(5, 36), "gemela, casilla ①: 5/36",
     en=("respuestas", "Casilla \\cnum{1}:"))
combg = combinaciones(G2, T2)
pmg = {m0: [m for m in combg if m[0] == m0] for m0 in CARAS}
V.ok(pmg[1] == [(1, 6, 6)] and pmg[2] == [(2, 5, 6)], "gemela: menor cara 1, {1, 6, 6}; menor cara 2, {2, 5, 6}",
     en=("respuestas", "Menor cara $1$: $\\{1, 6, 6\\}$"))
V.ok(pmg[3] == [(3, 4, 6), (3, 5, 5)], "gemela: menor cara 3, {3, 4, 6} y {3, 5, 5}",
     en=("respuestas", "Menor cara $3$: $\\{3, 4, 6\\}$"))
V.ok(pmg[4] == [(4, 4, 5)] and pmg[5] == pmg[6] == [] and 3 * 5 > T2,
     "gemela: menor cara 4, {4, 4, 5}; con 5 o más la suma es al menos 15 > 13",
     en=("respuestas", "Menor cara $4$: $\\{4, 4, 5\\}$"))
dg = [m for m in combg if len(set(m)) == 3]
pg = [m for m in combg if len(set(m)) == 2]
V.ok(dg == [(2, 5, 6), (3, 4, 6)] and sum(ordenes(m) for m in dg) == 12,
     "gemela: caras distintas {2, 5, 6} y {3, 4, 6}: 2 · 6 = 12 ternas",
     en=("respuestas", "Caras distintas: $\\{2, 5, 6\\}$"))
V.ok(pg == [(1, 6, 6), (3, 5, 5), (4, 4, 5)] and sum(ordenes(m) for m in pg) == 9,
     "gemela: dos caras iguales {1, 6, 6}, {3, 5, 5}, {4, 4, 5}: 3 · 3 = 9 ternas",
     en=("respuestas", "Dos caras iguales: $\\{1, 6, 6\\}$"))
favg2 = [t for t in listas(G2) if sum(t) == T2]
V.ok(len(favg2) == 21 == sum(ordenes(m) for m in combg) and T2 % 3 != 0 and len(dg) > 0 and len(pg) > 0,
     "gemela: 12 + 9 = 21 ternas con suma 13 (no múltiplo de 3; combinaciones distintas y con cara repetida, "
     "como la suma 10)", en=("respuestas", "ternas con suma $13$"))
PG2 = R(len(favg2), 216)
V.ok(PG2 == prob_suma(G2, T2, justo), "gemela, casilla ②: 21/216 = 7/72", en=("respuestas", "Casilla \\cnum{2}:"))
V.ok([T2 - a for a in CARAS] == [12, 11, 10, 9, 8, 7] and [D(2, T2 - a) for a in CARAS] == [1, 2, 3, 4, 5, 6]
     and sum(D(2, T2 - a) for a in CARAS) == len(favg2),
     "gemela, comprobación por la primera cara: b + c = 12, …, 7, con 1 + 2 + … + 6 = 21 pares",
     en=("respuestas", "Por la primera cara"))
err_g = 6 * len(combg)
V.ok(len(combg) == 5 and err_g == 30 != len(favg2) == 21 and R(err_g, 216) == R(5, 36) == PG1 != PG2,
     "gemela, «Si se obtuvo 5/36»: 5 combinaciones × 3! = 30 ternas en lugar de 21; 30/216 = 5/36, el mismo "
     "valor que la casilla ①")
V.ok((PG1, PG2) != (P1, P2) and PG1.q <= 72 and PG2.q <= 72, "gemela: respuesta única y limpia, distinta de la clave")
V.clave_ajena([PG1, PG2])

V.fin()
