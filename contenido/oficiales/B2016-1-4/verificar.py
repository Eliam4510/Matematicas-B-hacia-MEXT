"""Verificación de MEXT 2016 · Sección 1 · Pregunta 4 (B2016-1-4).

El problema es de lógica con cifras: la máquina no interpreta «si M = 2, entonces N = 2», así que cada
renglón se cubre con una enumeración exhaustiva. Un «modelo» es un conjunto S de números NML (cada cifra
1 o 2; hay 8 números y 256 conjuntos posibles). Se comprueban sobre los 256 conjuntos:
  · la lista de números permitidos, los 15 conjuntos que cumplen las cuatro premisas y qué conclusiones
    valen en todos ellos (se deduce) o fallan en alguno (no se deduce), con la clave oficial 1, 0, 0;
  · el conjunto de prueba S = {112, 211}, la contrapositiva y la recíproca, los dos métodos de la Discusión;
  · las tres prácticas (gemela, variación, transferencia) y sus soluciones, con sus conjuntos de prueba.

Uso:  python contenido/oficiales/B2016-1-4/verificar.py      (código de salida 0 = verde)
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

# =============================================================================================
# Modelos: números NML con cifras 1 o 2 y conjuntos de números
# =============================================================================================
NUMS = [(N, M, L) for N in (1, 2) for M in (1, 2) for L in (1, 2)]
CONJUNTOS = [frozenset(c) for r in range(len(NUMS) + 1) for c in itertools.combinations(NUMS, r)]


def n(t):
    """(N, M, L) → 'NML'."""
    return "".join(map(str, t))


def conj(*cadenas):
    return frozenset(tuple(int(c) for c in s) for s in cadenas)


def implica(p, q):
    return (not p) or q


def prem(S):
    """Las cuatro premisas del oficial: hay N = 1, hay N = 2, M = 2 ⇒ N = 2, L = 1 ⇒ N = 2."""
    return (any(N == 1 for N, M, L in S) and any(N == 2 for N, M, L in S)
            and all(implica(M == 2, N == 2) and implica(L == 1, N == 2) for N, M, L in S))


c1 = lambda S: all(implica(N == 1, M == 1) for N, M, L in S)        # noqa: E731  (1) si N = 1, entonces M = 1
c2 = lambda S: not any(M == 1 and N == 2 for N, M, L in S)          # noqa: E731  (2) no hay M = 1 y N = 2
c3 = lambda S: not any(M == 1 and L == 1 for N, M, L in S)          # noqa: E731  (3) no hay M = 1 y L = 1


def se_deduce(premisas, conclusion):
    """Verdadera en todo modelo que cumple las premisas."""
    return all(conclusion(S) for S in CONJUNTOS if premisas(S))


MODELOS = [S for S in CONJUNTOS if prem(S)]
S0 = conj("112", "211")        # conjunto de prueba del oficial
enun = V.fila["enunciado"]

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok("If \\(M = 2\\), then \\(N = 2\\)" in enun and "if \\(L = 1\\), then \\(N = 2\\)" in enun
     and "some numbers with \\(N = 1\\) and other numbers with \\(N = 2\\)" in enun
     and all(prem(S) == (any(N == 1 for N, M, L in S) and any(N == 2 for N, M, L in S)
                         and all(implica(M == 2, N == 2) for N, M, L in S) and all(implica(L == 1, N == 2) for N, M, L in S))
             for S in CONJUNTOS),
     "las cuatro premisas del enunciado, escritas como implicaciones y como premisas de existencia (modelo prem)",
     en=("solucion", "Premisas en forma de implicación"))
V.ok(all(implica(M == 2, N == 2) == implica(N != 2, M != 2) == implica(N == 1, M == 1) for N, M, L in NUMS)
     and all((M != 2) == (M == 1) and (N != 2) == (N == 1) for N, M, L in NUMS)
     and se_deduce(prem, c1) and all(c1(S) for S in CONJUNTOS if all(implica(M == 2, N == 2) for N, M, L in S)),
     "contrapositiva de la primera sobre los 8 números, con M ≠ 2 ⇔ M = 1 y N ≠ 2 ⇔ N = 1 (cifras 1 o 2); es la conclusión 1, que se deduce (vale en los 15 modelos)",
     en=("solucion", "Contrapositiva de la primera"))
V.ok(all(implica(L == 1, N == 2) == implica(N != 2, L != 1) == implica(N == 1, L == 2) for N, M, L in NUMS),
     "contrapositiva de la segunda sobre los 8 números: (L = 1 ⇒ N = 2) ⇔ (N = 1 ⇒ L = 2)",
     en=("solucion", "Contrapositiva de la segunda"))
con_N1 = [t for t in NUMS if t[0] == 1 and implica(t[1] == 2, t[0] == 2) and implica(t[2] == 1, t[0] == 2)]
V.ok(con_N1 == [(1, 1, 2)] and all((1, 1, 2) in S for S in MODELOS),
     "el único número con N = 1 que cumple las premisas es 112, y está en los 15 modelos (premisa de existencia)",
     en=("solucion", "Con \\cnum{1}: el único número con $N = 1$ es $112$"))
V.ok(all(implica(M == 2, N == 2) and implica(L == 1, N == 2) for N, M, L in NUMS if N == 2)
     and [n(t) for t in NUMS if t[0] == 2] == ["211", "212", "221", "222"],
     "con N = 2 las dos premisas se cumplen para los cuatro números 211, 212, 221, 222",
     en=("solucion", "Con $N = 2$ las dos premisas se cumplen"))
# Cómo se construye el testigo. Negar 2 y 3 pide un número posible con M = 1 y N = 2 y otro con
# M = 1 y L = 1; entre los cinco posibles, el 211 es el único que cumple las dos cosas.
posibles = [t for t in NUMS if implica(t[1] == 2, t[0] == 2) and implica(t[2] == 1, t[0] == 2)]
V.ok([n(t) for t in posibles if t[1] == 1 and t[0] == 2] == ["211", "212"]
     and [n(t) for t in posibles if t[1] == 1 and t[2] == 1] == ["211"]
     and all((not c2(S)) == any(M == 1 and N == 2 for N, M, L in S) for S in CONJUNTOS)
     and all((not c3(S)) == any(M == 1 and L == 1 for N, M, L in S) for S in CONJUNTOS),
     "negar 2 y 3 («no hay …» → «hay uno»): números posibles con M = 1 y N = 2: 211, 212; con M = 1 y L = 1: solo 211, "
     "que sirve para las dos y es posible porque N = 2",
     en=("solucion", "Negar \\cnum{2} y \\cnum{3}: hace falta un número posible"))
V.ok(prem(S0) and len(S0) == 2 and any(N == 1 for N, M, L in S0) and any(N == 2 for N, M, L in S0)
     and (2, 1, 1) in S0 and (1, 1, 2) in S0 and con_N1 == [(1, 1, 2)],
     "S = {112, 211} cumple las cuatro premisas: 211 es el testigo y 112 el único número con N = 1 (existencia)",
     en=("solucion", "Conjunto de prueba: $S = \\{112,\\ 211\\}$"))
V.ok(all(implica(M == 2, N == 2) and implica(L == 1, N == 2) for N, M, L in S0)
     and not any(M == 2 or L == 1 for N, M, L in S0 if N == 1) and (1, 1, 2) in S0 and (2, 1, 1) in S0,
     "en 112, M = 1 y L = 2: ninguna hipótesis se cumple; en 211, N = 2: las dos implicaciones valen en S",
     en=("solucion", "En $112$, $M = 1$ y $L = 2$"))
V.ok((2, 1, 1) in S0 and (2, 1, 1)[1] == 1 and (2, 1, 1)[0] == 2 and not c2(S0) and not se_deduce(prem, c2),
     "211 tiene M = 1 y N = 2, luego la conclusión 2 es falsa en S: no se deduce",
     en=("solucion", "\\cnum{2}: $211$ tiene $M = 1$ y $N = 2$, luego"))
V.ok((2, 1, 1)[1] == 1 and (2, 1, 1)[2] == 1 and not c3(S0) and not se_deduce(prem, c3),
     "211 tiene M = 1 y L = 1, luego la conclusión 3 es falsa en S: no se deduce",
     en=("solucion", "\\cnum{3}: $211$ tiene $M = 1$ y $L = 1$, luego"))
V.clave([int(se_deduce(prem, c)) for c in (c1, c2, c3)])
V.ok(len(MODELOS) == 15 and [sum(1 for S in MODELOS if not c(S)) for c in (c1, c2, c3)] == [0, 12, 8],
     "15 modelos; la conclusión 1 no falla en ninguno, la 2 falla en 12 y la 3 en 8")

# =============================================================================================
# 2. Discusión
# =============================================================================================
V.ok(con_N1 == [(1, 1, 2)] and [n(t) for t in NUMS if t[0] == 2] == ["211", "212", "221", "222"],
     "números posibles: con N = 1, solo 112; con N = 2, los cuatro")
cuatro = [t for t in NUMS if t[0] == 2]
V.ok(all(prem(S) == ((1, 1, 2) in S and any(t in S for t in cuatro) and S <= frozenset(cuatro + [(1, 1, 2)]))
         for S in CONJUNTOS),
     "un conjunto cumple las premisas ⇔ contiene a 112, al menos uno de los cuatro con N = 2 y ningún otro número")
V.ok(len(MODELOS) == 2**4 - 1 == 15, "hay 2⁴ − 1 = 15 conjuntos admisibles")
# afirmaciones de existencia de la Discusión
hay_L2 = lambda S: any(L == 2 for N, M, L in S)  # noqa: E731
hay_M2 = lambda S: any(M == 2 for N, M, L in S)  # noqa: E731
V.ok(se_deduce(prem, hay_L2) and not se_deduce(prem, hay_M2) and not hay_M2(S0) and all(hay_L2(S) for S in MODELOS),
     "«hay un número con L = 2» se deduce (112 siempre está); «hay un número con M = 2» no (S no tiene ninguno)")
# La lista decide cualquier conclusión: para toda propiedad φ (subconjunto de los 8 números):
#   «no hay números con φ» se deduce ⇔ ninguno de los cinco números permitidos la cumple;
#   «hay números con φ» se deduce ⇔ la cumple 112 o la cumplen los cuatro números con N = 2.
cinco = frozenset(cuatro + [(1, 1, 2)])
PROPIEDADES = [frozenset(c) for r in range(len(NUMS) + 1) for c in itertools.combinations(NUMS, r)]
V.ok(all(se_deduce(prem, lambda S, phi=phi: not any(t in phi for t in S)) == (not (phi & cinco)) for phi in PROPIEDADES),
     "«no hay números con φ» se deduce ⇔ ninguno de los cinco números permitidos cumple φ (las 256 propiedades φ)")
V.ok(all(se_deduce(prem, lambda S, phi=phi: any(t in phi for t in S)) == ((1, 1, 2) in phi or frozenset(cuatro) <= phi)
         for phi in PROPIEDADES),
     "«hay números con φ» se deduce ⇔ la cumple 112 o la cumplen los cuatro con N = 2 (las 256 propiedades φ)")
# contrapositiva con los números
viola_prem = [n(t) for t in NUMS if t[1] == 2 and t[0] == 1]
viola_c1 = [n(t) for t in NUMS if t[0] == 1 and t[1] == 2]
viola_c2 = [n(t) for t in NUMS if t[1] == 1 and t[0] == 2]
V.ok(viola_prem == ["121", "122"] and all(not implica(M == 2, N == 2) == (n((N, M, L)) in viola_prem) for N, M, L in NUMS),
     "violan «M = 2 ⇒ N = 2» los números con M = 2 y N = 1: 121 y 122",
     en=("solucion", "Violan «$M = 2 \\Rightarrow N = 2$»"))
V.ok(viola_c1 == ["121", "122"] and all((not implica(N == 1, M == 1)) == (n((N, M, L)) in viola_c1) for N, M, L in NUMS)
     and viola_c1 == viola_prem,
     "violan la conclusión 1 los números con N = 1 y M = 2: 121 y 122 (los mismos que la premisa)",
     en=("solucion", "Violan \\cnum{1} los números"))
V.ok(viola_c2 == ["211", "212"] and viola_c2 != viola_prem
     and all((M == 1 and N == 2) == (n((N, M, L)) in viola_c2) for N, M, L in NUMS)
     and all(implica(M == 1, N == 1) == (not (M == 1 and N == 2)) for N, M, L in NUMS),
     "violan la conclusión 2 los números con M = 1 y N = 2: 211 y 212 (otros distintos); la 2 es «M = 1 ⇒ N = 1», la recíproca de la 1",
     en=("solucion", "Violan \\cnum{2} los números"))
V.ok(prem(S0) and not c2(S0) and (1, 2, 1) not in S0 and (1, 2, 2) not in S0,
     "S cumple las premisas, no contiene 121 ni 122 y falla la conclusión 2")
V.ok(prem(conj("112", "211")) and prem(conj("112", "221")) and prem(conj("112", "222")) and prem(conj("112", "212")),
     "cuando N = 2, las dos premisas se cumplen con cualquier M y cualquier L (211, 212, 221, 222 pueden acompañar a 112)")
# Discusión: por qué no se deduce la 3 y qué pasa si «varios» fuera «tres o más»
V.ok(all(implica(M == 2, N == 2) == implica(N == 1, M == 1) and implica(L == 1, N == 2) == implica(N == 1, L == 2)
         for N, M, L in NUMS)
     and not se_deduce(prem, c3) and prem(S0) and not c3(S0)
     and se_deduce(lambda S: all(implica(L == 2, M == 2) and implica(M == 2, N == 2) for N, M, L in S),
                   lambda S: all(implica(L == 2, N == 2) for N, M, L in S)),
     "discusión: las dos premisas terminan en N = 2 y sus contrapositivas parten de N = 1, así que ninguna cadena lleva de "
     "M = 1 a L = 2 (la 3 no se deduce, testigo 211); en cambio L = 2 ⇒ M = 2 y M = 2 ⇒ N = 2, sin nombrar juntas L y N, "
     "dan L = 2 ⇒ N = 2 (práctica con variación)")
S3 = conj("112", "211", "222")
V.ok(len(S3) == 3 and prem(S3) and not c2(S3) and not c3(S3),
     "discusión: con «tres o más», {112, 211, 222} también cumple las premisas y contradice las conclusiones 2 y 3")
import comun  # noqa: E402
_p10 = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}["B2010-3"]
V.ok("necessary condition for" in _p10["enunciado"] and "sufficient condition for" in _p10["enunciado"]
     and "|x - 2| < a" in _p10["enunciado"],
     "cita: MEXT 2010 · Problema 3 pregunta por la misma condición |x − 2| < a como necesaria y como suficiente "
     "(inclusión leída en sentidos opuestos); no se revela su respuesta")
# Método directo
V.ok(all(implica(M == 2, N == 2) == implica(N != 2, M != 2) for N, M, L in NUMS) and se_deduce(prem, c1),
     "método directo: la conclusión 1 es la contrapositiva de «M = 2 ⇒ N = 2» y se deduce",
     en=("solucion", "\\cnum{1} es la contrapositiva de «$M = 2 \\Rightarrow N = 2$»: se deduce"))
V.ok(prem(S0) and not c2(S0) and not c3(S0) and (2, 1, 1) in S0 and (2, 1, 1) == (2, 1, 1),
     "método directo: S = {112, 211} cumple las premisas y falla las conclusiones 2 y 3 (211: M = 1, N = 2, L = 1)",
     en=("solucion", "$S = \\{112,\\ 211\\}$ cumple las premisas y falla"))
# Método general
tachados = sorted(n(t) for t in NUMS if not (implica(t[1] == 2, t[0] == 2) and implica(t[2] == 1, t[0] == 2)))
viola_l = sorted(n(t) for t in NUMS if t[0] == 1 and t[2] == 1)
viola_m = sorted(n(t) for t in NUMS if t[0] == 1 and t[1] == 2)
V.ok([n(t) for t in NUMS] == ["111", "112", "121", "122", "211", "212", "221", "222"]
     and viola_l == ["111", "121"] and viola_m == ["121", "122"] and tachados == ["111", "121", "122"],
     "método general: los ocho números, de 111 a 222; se tachan 111 y 121 (N = 1, L = 1) y 121 y 122 (N = 1, M = 2); en total 111, 121, 122",
     en=("solucion", "Los ocho números, de $111$ a $222$"))
quedan = sorted(n(t) for t in NUMS if implica(t[1] == 2, t[0] == 2) and implica(t[2] == 1, t[0] == 2))
V.ok(quedan == ["112", "211", "212", "221", "222"], "quedan 112, 211, 212, 221 y 222",
     en=("solucion", "Quedan $112$, $211$, $212$, $221$ y $222$"))
V.ok(all(implica(N == 1, M == 1) for N, M, L in (tuple(map(int, q)) for q in quedan))
     and [q for q in quedan if q[0] == "1"] == ["112"],
     "los cinco números cumplen la conclusión 1: solo 112 tiene N = 1 y su M es 1",
     en=("solucion", "\\cnum{1} la cumplen los cinco"))
V.ok([q for q in quedan if q[1] == "1" and q[0] == "2"] == ["211", "212"]
     and [q for q in quedan if q[1] == "1" and q[2] == "1"] == ["211"],
     "los números 211 y 212 violan la conclusión 2; el 211 viola la 3",
     en=("solucion", "\\cnum{2} la violan $211$ y $212$"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(c2(frozenset({(1, 1, 2)})) and not c2(S0) and prem(S0) and se_deduce(prem, c1) and not se_deduce(prem, c2),
     "trampa: marcar 1, 1, 0 es falso; con S = {112, 211} se cumplen las premisas y 211 tiene M = 1 y N = 2; 211 no viola ninguna premisa")
V.ok(all(implica(M == 2, N == 2) and implica(L == 1, N == 2) for N, M, L in [(2, 1, 1)]),
     "comprobación en 5 segundos: 211 no viola ninguna premisa porque su cifra N ya es 2")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# --- Gemela: premisas hay M = 1, hay M = 2, L = 2 ⇒ M = 2, N = 1 ⇒ M = 2
def premG(S):
    return (any(M == 1 for N, M, L in S) and any(M == 2 for N, M, L in S)
            and all(implica(L == 2, M == 2) and implica(N == 1, M == 2) for N, M, L in S))


g1 = lambda S: all(implica(M == 1, L == 1) for N, M, L in S)        # noqa: E731
g2 = lambda S: not any(L == 1 and M == 2 for N, M, L in S)          # noqa: E731
g3 = lambda S: not any(N == 1 and M == 1 for N, M, L in S)          # noqa: E731
SG = conj("211", "121")
modG = [S for S in CONJUNTOS if premG(S)]
V.ok(len(modG) == 15 and [se_deduce(premG, c) for c in (g1, g2, g3)] == [True, False, True],
     "gemela: 15 modelos y respuestas 1, 0, 1 (se deducen la 1 y la 3; la 2, no)")
V.ok(all(implica(L == 2, M == 2) == implica(M == 1, L == 1) and implica(N == 1, M == 2) == implica(M == 1, N == 2)
         for N, M, L in NUMS),
     "gemela: contrapositivas M = 1 ⇒ L = 1 y M = 1 ⇒ N = 2",
     en=[("respuestas", "\\M{L = 2 \\Rightarrow M = 2 \\qquad N = 1 \\Rightarrow M = 2}"),
         ("respuestas", "Contrapositivas: \\M{M = 1 \\Rightarrow L = 1")])
V.ok(se_deduce(premG, g1), "gemela: la conclusión 1 se deduce (contrapositiva de una premisa)",
     en=("respuestas", "La primera es la conclusión \\cnum{1}: se deduce"))
V.ok([n(t) for t in NUMS if implica(t[2] == 2, t[1] == 2) and implica(t[0] == 1, t[1] == 2) and t[1] == 1] == ["211"]
     and all((2, 1, 1) in S for S in modG),
     "gemela: el único número con M = 1 es 211 y está en los 15 modelos",
     en=("respuestas", "El único número con $M = 1$ es $211$"))
V.ok(premG(SG) and len(SG) == 2 and (2, 1, 1) in SG and (1, 2, 1) in SG,
     "gemela: S = {211, 121} cumple las cuatro premisas",
     en=("respuestas", "Conjunto de prueba: $S = \\{211,\\ 121\\}$"))
V.ok(all(implica(L == 2, M == 2) and implica(N == 1, M == 2) for N, M, L in SG)
     and (2, 1, 1)[1] == 1 and (2, 1, 1)[2] == 1 and (2, 1, 1)[0] == 2 and (1, 2, 1)[1] == 2,
     "gemela: en 211 ninguna hipótesis se cumple; en 121, M = 2",
     en=("respuestas", "En $211$ ninguna hipótesis se cumple"))
V.ok((1, 2, 1)[2] == 1 and (1, 2, 1)[1] == 2 and not g2(SG) and not se_deduce(premG, g2),
     "gemela: 121 tiene L = 1 y M = 2: la conclusión 2 falla en S",
     en=("respuestas", "\\cnum{2}: $121$ tiene $L = 1$ y $M = 2$"))
V.ok(all(implica(N == 1, M == 2) == g3(frozenset({(N, M, L)})) for N, M, L in NUMS) and g3(SG) and se_deduce(premG, g3),
     "gemela: «no hay números con N = 1 y M = 1» equivale a «N = 1 ⇒ M = 2» (la segunda premisa, con cifras 1 o 2) y se deduce",
     en=("respuestas", "\\cnum{3}: «no hay números con $N = 1$ y $M = 1$»"))
V.ok(all(implica(L == 1, M == 1) == g2(frozenset({(N, M, L)})) for N, M, L in NUMS)
     and all(implica(M == 1, L == 1) == g1(frozenset({(N, M, L)})) for N, M, L in NUMS) and not g2(SG),
     "gemela, «Si se obtuvo 1, 1, 1»: la conclusión 2 es «si L = 1, entonces M = 1», la recíproca de la 1, y 121 la contradice")
V.ok([int(se_deduce(premG, c)) for c in (g1, g2, g3)] != [int(se_deduce(prem, c)) for c in (c1, c2, c3)]
     and MODELOS != modG, "gemela: otras premisas y otra respuesta (1, 0, 1), distinta de la del oficial (1, 0, 0)")

# --- Variación: premisas hay N = 1, hay N = 2, M = 2 ⇒ N = 2, L = 2 ⇒ M = 2
def premV(S):
    return (any(N == 1 for N, M, L in S) and any(N == 2 for N, M, L in S)
            and all(implica(M == 2, N == 2) and implica(L == 2, M == 2) for N, M, L in S))


modV = [S for S in CONJUNTOS if premV(S)]
va = lambda S: any(L == 2 for N, M, L in S)                         # noqa: E731  (a) hay un número con L = 2
vb = lambda S: any(L == 1 for N, M, L in S)                         # noqa: E731  (b) hay un número con L = 1
vc = lambda S: all(implica(L == 2, N == 2) for N, M, L in S)        # noqa: E731  (c) si L = 2, entonces N = 2
SV = conj("111", "211")
permV = sorted(n(t) for t in NUMS if implica(t[1] == 2, t[0] == 2) and implica(t[2] == 2, t[1] == 2))
prohV = sorted(n(t) for t in NUMS if not (implica(t[1] == 2, t[0] == 2) and implica(t[2] == 2, t[1] == 2)))
tresV = [t for t in NUMS if t[0] == 2 and implica(t[1] == 2, t[0] == 2) and implica(t[2] == 2, t[1] == 2)]
V.ok([se_deduce(premV, c) for c in (va, vb, vc)] == [False, True, True] and len(modV) == 7
     and [int(se_deduce(premV, c)) for c in (va, vb, vc)] != [int(se_deduce(prem, c)) for c in (c1, c2, c3)]
     and [int(se_deduce(premV, c)) for c in (va, vb, vc)] != [int(se_deduce(premG, c)) for c in (g1, g2, g3)]
     and len(modV) != len(MODELOS),
     "variación: 7 conjuntos admisibles (≠ 15); (a) no se deduce, (b) se deduce, (c) se deduce (respuesta distinta del oficial y de la gemela)")
V.ok(all(implica(L == 2, N == 2) for N, M, L in NUMS if implica(M == 2, N == 2) and implica(L == 2, M == 2)),
     "variación: M = 2 ⇒ N = 2 y L = 2 ⇒ M = 2 se encadenan en L = 2 ⇒ N = 2",
     en=("respuestas", "\\M{M = 2 \\Rightarrow N = 2 \\qquad L = 2 \\Rightarrow M = 2}"))
V.ok(all(implica(M == 2, N == 2) == implica(N == 1, M == 1) and implica(L == 2, M == 2) == implica(M == 1, L == 1)
         for N, M, L in NUMS)
     and [n(t) for t in NUMS if t[0] == 1 and implica(t[1] == 2, t[0] == 2) and implica(t[2] == 2, t[1] == 2)] == ["111"],
     "variación: contrapositivas N = 1 ⇒ M = 1 ⇒ L = 1; el único número permitido con N = 1 es 111",
     en=("respuestas", "Contrapositivas: \\M{N = 1 \\Rightarrow M = 1 \\Rightarrow L = 1}"))
V.ok(permV == ["111", "211", "221", "222"] and prohV == ["112", "121", "122", "212"]
     and [n(t) for t in tresV] == ["211", "221", "222"] and not implica((2, 1, 2)[2] == 2, (2, 1, 2)[1] == 2),
     "variación: con N = 2, 212 viola L = 2 ⇒ M = 2; permitidos 211, 221, 222; prohibidos 112, 121, 122, 212",
     en=("respuestas", "Con $N = 2$, la segunda implicación prohíbe $212$"))
V.ok(premV(SV) and not va(SV) and not se_deduce(premV, va),
     "variación (1)(a): S = {111, 211} cumple las cuatro condiciones y no tiene ningún número con L = 2",
     en=("respuestas", "(1) (a) $S = \\{111,\\ 211\\}$ cumple"))
V.ok(all((1, 1, 1) in S and (1, 1, 1)[2] == 1 for S in modV) and se_deduce(premV, vb),
     "variación (1)(b): todo conjunto admisible contiene a 111, que tiene L = 1",
     en=("respuestas", "(b) Todo conjunto admisible contiene a $111$"))
V.ok(se_deduce(premV, vc) and not any(t[2] == 2 and t[0] == 1 for t in (tuple(map(int, q)) for q in permV)),
     "variación (1)(c): L = 2 ⇒ M = 2 ⇒ N = 2 se deduce; ningún número permitido tiene L = 2 y N = 1",
     en=("respuestas", "(c) Encadenar $L = 2 \\Rightarrow M = 2$"))
V.ok(all(premV(S) == ((1, 1, 1) in S and any(t in S for t in tresV) and S <= frozenset(tresV + [(1, 1, 1)]))
         for S in CONJUNTOS) and len(modV) == 2**3 - 1 == 7,
     "variación (2): hay que incluir a 111 y elegir al menos uno de {211, 221, 222}: 2³ − 1 = 7 conjuntos",
     en=[("respuestas", "(2) Hay que incluir a $111$"), ("respuestas", "\\M{2^3 - 1 = 7}")])
V.ok(2**4 - 1 == 15 and 2**3 == 8 and not premV(conj("111", "212")) and not premV(conj("111")),
     "variación, «Si se obtuvo 15»: con 212 (inválido) serían 2⁴ − 1 = 15; «Si se obtuvo 8»: {111} viola la existencia de N = 2")

# --- Transferencia: clientes de café = tipos (T, leche, azúcar); T ∈ {F, C}; leche, azúcar ∈ {sí, no}
TIPOS = [(t, le, az) for t in "FC" for le in (True, False) for az in (True, False)]
CONJ_T = [frozenset(c) for r in range(len(TIPOS) + 1) for c in itertools.combinations(TIPOS, r)]


def premT(S):
    return (any(t == "F" for t, le, az in S) and any(t == "C" for t, le, az in S)
            and all(implica(le, t == "F") and implica(az, t == "F") for t, le, az in S))


t1 = lambda S: all(implica(t == "C", not le) for t, le, az in S)     # noqa: E731
t2 = lambda S: all(implica(t == "F", le) for t, le, az in S)         # noqa: E731
t3 = lambda S: any(not az for t, le, az in S)                         # noqa: E731
se_deduce_T = lambda c: all(c(S) for S in CONJ_T if premT(S))        # noqa: E731
modT = [S for S in CONJ_T if premT(S)]
V.ok(len(modT) > 0 and [se_deduce_T(c) for c in (t1, t2, t3)] == [True, False, True],
     "transferencia: (1) se deduce, (2) no se deduce, (3) se deduce (256 conjuntos de tipos de cliente, "
     f"{len(modT)} cumplen las premisas)")
V.ok(all(implica(le, t == "F") == implica(t == "C", not le) and implica(az, t == "F") == implica(t == "C", not az)
         for t, le, az in TIPOS),
     "transferencia: contrapositivas «caliente ⇒ sin leche» y «caliente ⇒ sin azúcar»",
     en=("respuestas", "Contrapositivas: «caliente"))
V.ok(se_deduce_T(t1),
     "transferencia (1): coincide con la primera contrapositiva y se deduce",
     en=("respuestas", "(1) es la primera contrapositiva"))
V.ok(se_deduce_T(t3) and all(any(t == "C" and not az for t, le, az in S) for S in modT),
     "transferencia (3): en todo modelo hay un cliente de café caliente y no toma azúcar",
     en=("respuestas", "(3) Existe un cliente de café caliente"))
ST = frozenset({("F", False, False), ("C", False, False)})
V.ok(premT(ST) and not t2(ST) and not se_deduce_T(t2),
     "transferencia (2): un cliente de café frío sin leche y sin azúcar y otro de café caliente sin leche y sin azúcar cumplen las premisas y fallan (2)",
     en=[("respuestas", "(2) Conjunto de prueba"), ("respuestas", "En ese conjunto se cumplen"),
         ("respuestas", "El cliente de café frío no toma leche")])
V.ok(all(implica(le, t == "F") and implica(az, t == "F") for t, le, az in ST),
     "transferencia: en ese conjunto nadie toma leche ni azúcar y las dos implicaciones valen")
V.ok(not t2(frozenset({("F", False, False)})) and se_deduce_T(t1) and (not se_deduce_T(t2)),
     "transferencia, «Si se obtuvo (2) se deduce»: la premisa solo dice «con leche ⇒ frío»; su recíproca «frío ⇒ con leche» no se deduce",
     en=("respuestas", "Premisas: «con leche"))

# --- Combinada (d): lógica + AM-GM con x, y > 0
R = sp.Rational
x, y = V.simbolos("x y", positive=True)
grid = [R(i, 4) for i in range(1, 33)]                                   # 1/4, 1/2, …, 8
pares = [(p, q) for p in grid for q in grid]
cb1 = lambda p, q: (not p + q == 2) or p * q <= 1                        # noqa: E731  (1) x + y = 2 ⇒ xy ≤ 1
cb2 = lambda p, q: (not p * q <= 1) or p + q == 2                        # noqa: E731  (2) xy ≤ 1 ⇒ x + y = 2
cb3 = lambda p, q: (not p * q == 1) or p + q >= 2                        # noqa: E731  (3) xy = 1 ⇒ x + y ≥ 2
cb4 = lambda p, q: (not p * q > 1) or p + q > 2                          # noqa: E731  (4) xy > 1 ⇒ x + y > 2
cb5 = lambda p, q: (not p * q == 1) or p + q == 2                        # noqa: E731  (5) xy = 1 ⇒ x + y = 2
V.ok(sp.simplify(x + y - 2 * sp.sqrt(x * y) - (sp.sqrt(x) - sp.sqrt(y))**2) == 0
     and all(p + q >= 2 * sp.sqrt(p * q) for p, q in pares)
     and sp.simplify(x + 1 / x - 2 - (x - 1)**2 / x) == 0,
     "combinada: x + y − 2√(xy) = (√x − √y)² ≥ 0 (identidad en x, y > 0; 1024 pares exactos de racionales positivos)",
     en=("respuestas:combinada", "AM-GM: $\\bigl(\\sqrt{x} - \\sqrt{y}\\bigr)^2 \\ge 0$"))
V.ok(sp.solveset(x * (2 - x) <= 1, x, sp.Interval.open(0, 2)) == sp.Interval.open(0, 2)
     and sp.simplify(1 - x * (2 - x) - (x - 1)**2) == 0 and all(cb1(p, q) for p, q in pares)
     and all(2 >= 2 * sp.sqrt(p * q) and sp.sqrt(p * q) <= 1 and p * q <= 1 for p, q in pares if p + q == 2),
     "combinada (1): x + y = 2 ⇒ 2 ≥ 2√(xy) ⇒ √(xy) ≤ 1 ⇒ xy ≤ 1; con y = 2 − x, 1 − x(2 − x) = (x − 1)² ≥ 0 (SymPy y 1024 pares)",
     en=("respuestas:combinada", "AM-GM con la hipótesis; elevar al cuadrado conserva el orden"))
V.ok(R(1, 2) * R(1, 2) == R(1, 4) <= 1 and R(1, 2) + R(1, 2) == 1 != 2 and not cb2(R(1, 2), R(1, 2))
     and any(not cb2(p, q) for p, q in pares),
     "combinada (2): (1/2, 1/2) cumple xy = 1/4 ≤ 1 y x + y = 1 ≠ 2: no se deduce",
     en=("respuestas:combinada", "(2) Con $x = y = \\frac{1}{2}$"))
V.ok(sp.solveset(x + 1 / x >= 2, x, sp.Interval.open(0, sp.oo)) == sp.Interval.open(0, sp.oo)
     and all(cb3(p, q) for p, q in pares) and sp.sqrt(1) == 1,
     "combinada (3): xy = 1 ⇒ x + y ≥ 2√1 = 2; con y = 1/x, x + 1/x ≥ 2 para todo x > 0 (SymPy y 1024 pares)",
     en=("respuestas:combinada", "AM-GM con $xy = 1$"))
V.ok(all(cb4(p, q) for p, q in pares) and sp.sqrt(1) == 1
     and all(sp.sqrt(p * q) > 1 for p, q in pares if p * q > 1) and all(p + q >= 2 * sp.sqrt(p * q) > 2 for p, q in pares if p * q > 1),
     "combinada (4): xy > 1 ⇒ √(xy) > 1 ⇒ x + y ≥ 2√(xy) > 2 (raíz creciente; 1024 pares exactos)",
     en=("respuestas:combinada", "AM-GM; $\\sqrt{xy} > 1$ porque la raíz es creciente"))
V.ok(R(2) * R(1, 2) == 1 and R(2) + R(1, 2) == R(5, 2) != 2 and not cb5(R(2), R(1, 2)) and any(not cb5(p, q) for p, q in pares),
     "combinada (5): (2, 1/2) cumple xy = 1 y x + y = 5/2 ≠ 2: no se deduce",
     en=("respuestas:combinada", "(5) Con $x = 2$ e $y = \\frac{1}{2}$"))
V.ok(sp.solve(sp.Eq(x + 1 / x, 2), x) == [1] and R(2) + 1 / R(2) == R(5, 2)
     and [(p, q) for p, q in pares if p * q == 1 and p + q == 2] == [(1, 1)],
     "combinada: con xy = 1, x + y = 2 solo si x = y = 1 (x + 1/x = 2 ⇔ (x − 1)² = 0); caso de igualdad de AM-GM",
     en=("respuestas:combinada", "caso de igualdad de AM-GM; en (5)"))
vec_c = [all(f(p, q) for p, q in pares) for f in (cb1, cb2, cb3, cb4, cb5)]
V.ok(vec_c == [True, False, True, True, False] and [int(v) for v in vec_c] != [1, 0, 0],
     "combinada: respuestas (se deduce, no, se deduce, se deduce, no), distintas de la clave 1, 0, 0 del oficial y de la gemela (1, 0, 1)")
V.ok(R(1, 2) * 2 == 1 and R(1, 4) <= 1 and not cb2(R(1, 2), R(1, 2)) and cb1(R(1, 2), R(3, 2)),
     "combinada, «Si se obtuvo (2) se deduce»: la recíproca de (1) falla en (1/2, 1/2), aunque (1) valga en (1/2, 3/2)")

# --- Inversa (e): premisa «si X = x, entonces Y = y» que, añadida a las del oficial, hace deducible ③ y no ②
CIFRA = {"N": 0, "M": 1, "L": 2}
PREMISAS_XY = [(X, xv, Y, yv) for X in "NML" for Y in "NML" if X != Y for xv in (1, 2) for yv in (1, 2)]


def cumple_xy(t, pr):
    X, xv, Y, yv = pr
    return implica(t[CIFRA[X]] == xv, t[CIFRA[Y]] == yv)


def prem_mas(pr):
    return lambda S: prem(S) and all(cumple_xy(t, pr) for t in S)


def txt_xy(pr):
    X, xv, Y, yv = pr
    return f"{X}={xv}=>{Y}={yv}"


def posibles_con(pr):
    return [n(t) for t in NUMS if n(t) in cinco_n and cumple_xy(t, pr)]


cinco_n = [n(t) for t in posibles]
validas = [pr for pr in PREMISAS_XY if se_deduce(prem_mas(pr), c3) and not se_deduce(prem_mas(pr), c2)]
V.ok(len(PREMISAS_XY) == 24 and sorted(txt_xy(pr) for pr in validas) == sorted(["M=1=>L=2", "L=1=>M=2", "N=2=>L=2", "L=1=>N=1"]),
     "inversa (1): de las 24 premisas «si X = x, entonces Y = y» (X ≠ Y), exactamente cuatro hacen deducible ③ y no ② "
     "(enumeración de los 256 conjuntos con cada premisa añadida)",
     en=("respuestas:inversa", "(1) Son cuatro premisas, en dos pares de contrapositivas"))
V.ok(cinco_n == ["112", "211", "212", "221", "222"],
     "inversa: con las premisas del oficial los números posibles son 112, 211, 212, 221 y 222",
     en=("respuestas:inversa", "Números posibles con las premisas del problema"))
V.ok([q for q in cinco_n if q[1] == "1" and q[2] == "1"] == ["211"]
     and all(se_deduce(prem_mas(pr), c3) == ("211" not in posibles_con(pr) or not any(
         S for S in CONJUNTOS if prem_mas(pr)(S))) for pr in PREMISAS_XY),
     "inversa: ③ se deduce con la premisa añadida si y solo si esta prohíbe 211 (o deja las premisas sin modelos), el único posible con M = 1 y L = 1",
     en=("respuestas:inversa", "el único de la lista con esa propiedad"))
V.ok([q for q in cinco_n if q[1] == "1" and q[0] == "2"] == ["211", "212"]
     and all((not se_deduce(prem_mas(pr), c2)) == ("212" in posibles_con(pr) and "112" in posibles_con(pr))
             for pr in PREMISAS_XY if "211" not in posibles_con(pr)),
     "inversa: quitado 211, ② no se deduce si y solo si 212 (y 112) siguen siendo posibles",
     en=("respuestas:inversa", "es el testigo de que"))
sin_112 = [pr for pr in PREMISAS_XY if "112" not in posibles_con(pr)]
V.ok(sin_112 and all(not any(prem_mas(pr)(S) for S in CONJUNTOS) and se_deduce(prem_mas(pr), c2) for pr in sin_112)
     and all(any(t[0] == 2 for t in S) for S in [conj("112", "212")]),
     "inversa: una premisa que prohíbe 112 deja las premisas sin ningún conjunto que las cumpla, y entonces ② se deduce (vacuamente)",
     en=("respuestas:inversa", "Tampoco debe prohibirse $112$"))
V.ok(all([n(t) for t in NUMS if not cumple_xy(t, pr)] == [n(t) for t in NUMS if t[CIFRA[pr[0]]] == pr[1] and t[CIFRA[pr[2]]] != pr[3]]
         for pr in PREMISAS_XY),
     "inversa: «si X = x, entonces Y = y» prohíbe exactamente los números con X = x e Y ≠ y (las 24 premisas)",
     en=("respuestas:inversa", "una implicación solo falla con hipótesis cierta y tesis falsa"))
V.ok(all(cumple_xy((2, 1, 1), pr) == cumple_xy((2, 1, 2), pr) for pr in PREMISAS_XY if "L" not in (pr[0], pr[2])),
     "inversa: una premisa que no nombra a L trata igual a 211 y a 212 (8 premisas con N y M)",
     en=("respuestas:inversa", "solo difieren en $L$: una premisa que no nombre"))
cand_YL = [txt_xy(pr) for pr in PREMISAS_XY if pr[2] == "L" and not cumple_xy((2, 1, 1), pr)]
cand_XL = [txt_xy(pr) for pr in PREMISAS_XY if pr[0] == "L" and not cumple_xy((2, 1, 1), pr)]
V.ok(sorted(cand_YL) == ["M=1=>L=2", "N=2=>L=2"],
     "inversa: con Y = L, las premisas que prohíben 211 son N = 2 ⇒ L = 2 y M = 1 ⇒ L = 2",
     en=("respuestas:inversa", "Si $Y = L$: como $211$"))
V.ok(sorted(cand_XL) == ["L=1=>M=2", "L=1=>N=1"],
     "inversa: con X = L, las premisas que prohíben 211 son L = 1 ⇒ N = 1 y L = 1 ⇒ M = 2",
     en=("respuestas:inversa", "Si $X = L$: la hipótesis es $L = 1$"))
V.ok(all(cumple_xy((1, 1, 2), pr) and cumple_xy((2, 1, 2), pr) for pr in validas),
     "inversa: las cuatro premisas respetan 112 y 212 (los dos tienen L = 2)",
     en=("respuestas:inversa", "Las cuatro respetan $112$ y $212$"))
contrap = {"M=1=>L=2": "L=1=>M=2", "N=2=>L=2": "L=1=>N=1"}
V.ok(all(posibles_con(pr) == posibles_con(qr) for pr in validas for qr in validas
         if contrap.get(txt_xy(pr)) == txt_xy(qr))
     and all(cumple_xy(t, ("M", 1, "L", 2)) == c3(frozenset({t})) for t in NUMS),
     "inversa (2): «si M = 1, entonces L = 2» equivale número a número a ③; cada par de contrapositivas prohíbe los mismos números",
     en=[("respuestas:inversa", "cada premisa y su contrapositiva prohíben los mismos números"),
         ("respuestas:inversa", "añadir \\cnum{3} como premisa la hace deducible sin más")])
V.ok(posibles_con(("N", 2, "L", 2)) == ["112", "212", "222"]
     and [q for q in cinco_n if q not in posibles_con(("N", 2, "L", 2))] == ["211", "221"]
     and not any(q[1] == "1" and q[2] == "1" for q in posibles_con(("N", 2, "L", 2))),
     "inversa (2): con N = 2 ⇒ L = 2 quedan 112, 212 y 222 (se prohíben 211 y 221); ninguno tiene M = 1 y L = 1",
     en=("respuestas:inversa", "quedan prohibidos $211$ y $221$"))
SI = conj("112", "212")
V.ok(prem_mas(("N", 2, "L", 2))(SI) and prem_mas(("L", 1, "N", 1))(SI) and prem(SI)
     and not any(M == 2 or L == 1 or N == 2 for N, M, L in [(1, 1, 2)]),
     "inversa (2): {112, 212} cumple las dos premisas de existencia, las dos del oficial y la añadida",
     en=("respuestas:inversa", "se cumplen las cinco premisas"))
V.ok(not c2(SI) and (2, 1, 2) in SI and not se_deduce(prem_mas(("N", 2, "L", 2)), c2) and se_deduce(prem_mas(("N", 2, "L", 2)), c3),
     "inversa (2): 212 tiene M = 1 y N = 2: ② es falsa en {112, 212} y no se deduce; ③ sí se deduce",
     en=("respuestas:inversa", "es falsa en ese conjunto, y no se deduce"))
V.ok(not cumple_xy((2, 1, 1), ("N", 2, "M", 2)) and not cumple_xy((2, 1, 2), ("N", 2, "M", 2))
     and se_deduce(prem_mas(("N", 2, "M", 2)), c2) and se_deduce(prem_mas(("N", 2, "M", 2)), c3)
     and all(cumple_xy(t, ("M", 1, "N", 1)) == c2(frozenset({t})) for t in NUMS),
     "inversa, «Si se obtuvo N = 2 ⇒ M = 2»: prohíbe 211 y 212, y con ella se deducen ③ y también ②; es la contrapositiva de ② (M = 1 ⇒ N = 1)")
V.ok(("M", 1, "L", 2) in validas and len(validas) == 4,
     "inversa, «Si se obtuvo solo M = 1 ⇒ L = 2»: es ③ reescrita; las válidas son cuatro")


# Las respuestas nuevas no coinciden con la clave de ningún oficial: el vector (1, 0, 1, 1, 0) y el conjunto {112, 212} frente a todo el corpus
import csv  # noqa: E402

with open(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv", encoding="utf-8-sig", newline="") as fh:
    corpus_claves = {r["id"]: [p.strip() for p in r["clave"].split(" | ")] for r in csv.DictReader(fh)}


def claves_iguales(valores):
    """Ids de los oficiales cuya clave coincide casilla a casilla con `valores` (o, con uno solo, con su única casilla)."""
    return [pid for pid, cas in corpus_claves.items()
            if len(cas) == len(valores) and all(V._coincide(v, o) for v, o in zip(valores, cas))]


V.ok(not claves_iguales([1, 0, 1, 1, 0]) and not claves_iguales([{112, 212}]) and not claves_iguales([112, 212])
     and claves_iguales([1, 0, 0]) == ["B2016-1-4"],
     "las respuestas nuevas ((1, 0, 1, 1, 0) en la combinada; el conjunto {112, 212} de la inversa, cuyas premisas no son números) "
     "no son la clave de ningún oficial; "
     "el método encuentra la del oficial, (1, 0, 0), solo en B2016-1-4")

V.fin()
