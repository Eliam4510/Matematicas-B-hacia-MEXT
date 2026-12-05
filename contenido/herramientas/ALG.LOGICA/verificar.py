"""Verificación de la Herramienta «Condición necesaria y condición suficiente» (ALG.LOGICA).

Los renglones de la demostración y de la tabla de premisas son afirmaciones lógicas con letras (p, q, P, Q,
a, b, c, d) que la máquina no comprueba sola. Se cubren con comprobaciones exhaustivas:
  · todos los subconjuntos P, Q de un universo de 4 elementos (y las tablas de verdad de p, q) para la
    definición de «suficiente», «necesaria», la doble inclusión, la contrapositiva, la recíproca, las
    premisas «no hay…» y «hay algún…» y la negación de cuantificadores;
  · una malla de extremos racionales (múltiplos de 1/2 en [−2, 2]) con los intervalos exactos de SymPy
    para (c, d) ⊆ (a, b) ⇔ a ≤ c y d ≤ b, y para los dos casos de la implicación contraria.
Además: la figura, las citas de «Cuándo sirve» (clave y enunciado de B2016-1-4 y de B2010-3) y los
ejemplos de «Cuándo no sirve».

Uso:  python contenido/herramientas/ALG.LOGICA/verificar.py
"""
import itertools
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")
R = sp.S.Reals

# =============================================================================================
# Universo finito y subconjuntos
# =============================================================================================
U = (0, 1, 2, 3)
SUBS = [frozenset(c) for r in range(len(U) + 1) for c in itertools.combinations(U, r)]
PARES = [(P, Q) for P in SUBS for Q in SUBS]


def implica(p, q):
    """Tabla de verdad de «si p, entonces q»."""
    return (not p) or q


def para_todo(P, Q, f):
    return all(f(u in P, u in Q) for u in U)


def comp(S):
    return frozenset(U) - S


# =============================================================================================
# Demostración
# =============================================================================================
V.ok(all(para_todo(P, Q, implica) == P.issubset(Q) for P, Q in PARES),
     "«p suficiente para q»: para todo x, p(x) ⇒ q(x) ⇔ P ⊆ Q (256 pares de subconjuntos de un universo de 4 elementos)",
     en=("herramienta", "«$p$ es suficiente para $q$»: basta"))
V.ok(all((not any((u in P) and (u not in Q) for u in U)) == P.issubset(Q) for P, Q in PARES),
     "«q necesaria para p»: p no puede cumplirse sin q (ningún x con p y sin q) ⇔ la misma inclusión P ⊆ Q",
     en=("herramienta", "«$q$ es necesaria para $p$»"))
V.ok(all((P.issubset(Q) and Q.issubset(P)) == (P == Q) for P, Q in PARES),
     "P ⊆ Q y Q ⊆ P ⇔ P = Q (doble inclusión)",
     en=("herramienta", "Si además $Q \\subseteq P$"))
V.ok(all(implica(p, q) == implica(not q, not p) for p in (True, False) for q in (True, False))
     and all(para_todo(P, Q, lambda p, q: implica(not q, not p)) == P.issubset(Q) for P, Q in PARES)
     and all(comp(Q).issubset(comp(P)) == P.issubset(Q) for P, Q in PARES),
     "un x con p y sin q refuta «si p, entonces q» y «si no q, entonces no p»: las dos tablas de verdad coinciden (contrapositiva) y Q^c ⊆ P^c ⇔ P ⊆ Q",
     en=("herramienta", "Un $x$ que cumple $p$ y no $q$"))
P1, Q1 = frozenset({1}), frozenset({1, 2})
V.ok(P1.issubset(Q1) and not Q1.issubset(P1) and implica(True, True) and not implica(True, False)
     and any(P.issubset(Q) and not Q.issubset(P) for P, Q in PARES),
     "con P = {1}, Q = {1, 2}: P ⊆ Q y no Q ⊆ P (la recíproca no es equivalente a la implicación)",
     en=("herramienta", "Con $P = \\{1\\}$"))

# Intervalos: malla de extremos múltiplos de 1/2 en [−2, 2]
malla = [Fr(k, 2) for k in range(-4, 5)]
OI = sp.Interval.open
triples = [(a, b, c, d) for a in malla for b in malla for c in malla for d in malla if c < d]


def dentro(c, d, a, b):
    """(c, d) ⊆ (a, b) con intervalos exactos de SymPy."""
    return OI(sp.Rational(c.numerator, c.denominator), sp.Rational(d.numerator, d.denominator)).is_subset(
        OI(sp.Rational(a.numerator, a.denominator), sp.Rational(b.numerator, b.denominator)))


V.ok(all(bool(dentro(c, d, a, b)) == (a <= c and d <= b) for a, b, c, d in triples),
     f"resultado: (c, d) ⊆ (a, b) ⇔ a ≤ c y d ≤ b ({len(triples)} cuádruplas con extremos múltiplos de 1/2 en [−2, 2], c < d, incluidos a ≥ b y extremos iguales)")
V.ok(all((a < xx < b) for a, b, c, d in triples if a <= c and d <= b
         for xx in [c + (d - c) * Fr(k, 4) for k in (1, 2, 3)]),
     "si a ≤ c y d ≤ b, todo x con c < x < d cumple a ≤ c < x < d ≤ b y está en (a, b) (puntos de prueba c + (d − c)k/4)",
     en=("herramienta", "Si $u \\le c$ y $d \\le v$, todo"))


def punto_fuera(a, b, c, d):
    """Un x de (c, d) fuera de (a, b), si a > c o d > b (los de la demostración)."""
    if a > c:
        return (c + min(a, d)) / 2          # c < x < min(a, d)
    return (max(b, c) + d) / 2              # max(b, c) < x < d


malos = [(a, b, c, d) for a, b, c, d in triples if (a > c or d > b)]
V.ok(all((c < punto_fuera(a, b, c, d) < d) and not (a < punto_fuera(a, b, c, d) < b) for a, b, c, d in malos),
     f"si a > c o d > b, el x elegido (punto medio de c y min(a, d); o de max(b, c) y d) está en (c, d) y fuera de (a, b) ({len(malos)} cuádruplas); la inclusión exige a ≤ c y d ≤ b",
     en=("herramienta", "Si $u > c$, los"))
V.ok(all(c < min(a, d) for a, b, c, d in triples if a > c) and all(max(b, c) < d for a, b, c, d in triples if d > b),
     "los intervalos (c, min(a, d)) y (max(b, c), d) no son vacíos: c < a y c < d; b < d y c < d",
     en=("herramienta", "Si $u > c$, los"))

# =============================================================================================
# Tabla de premisas
# =============================================================================================
V.ok(all(para_todo(P, Q, lambda p, q: implica(p, q)) == P.issubset(Q)            # «si p, entonces q», «todo p es q»
         and para_todo(P, Q, lambda p, q: (not p) or q) == P.issubset(Q)          # «p solo si q»: no p sin q
         and all((u in Q) for u in P) == P.issubset(Q)
         for P, Q in PARES),
     "tabla: «si p, entonces q», «p solo si q» y «todo p es q» se leen igual: P ⊆ Q",
     en=("herramienta", "«Si $p$, entonces $q$», «$p$ solo si $q$»"))
V.ok(all(para_todo(P, Q, lambda p, q: implica(not q, not p)) == P.issubset(Q) for P, Q in PARES),
     "tabla: «si no q, entonces no p» ⇔ P ⊆ Q (contrapositiva)",
     en=("herramienta", "(contrapositiva)"))
V.ok(all(para_todo(P, Q, lambda p, q: implica(q, p)) == Q.issubset(P) for P, Q in PARES)
     and any(P.issubset(Q) and not Q.issubset(P) for P, Q in PARES),
     "tabla: «si q, entonces p» ⇔ Q ⊆ P, y existen P, Q con P ⊆ Q sin Q ⊆ P (la recíproca no equivale)",
     en=("herramienta", "(recíproca)"))
V.ok(all((not any((u in P) and (u in Q) for u in U)) == (P & Q == frozenset())
         == para_todo(P, Q, lambda p, q: implica(p, not q)) for P, Q in PARES),
     "tabla: «no hay casos con p y con q» ⇔ P ∩ Q = ∅ ⇔ «si p, entonces no q»",
     en=("herramienta", "«No hay casos con $p$ y con $q$»"))
V.ok(all(any(u in P for u in U) == (P != frozenset()) for P in SUBS),
     "tabla: «hay algún caso con p» ⇔ P ≠ ∅",
     en=("herramienta", "(premisa de existencia)"))


def se_deduce(premisas, conclusion, modelos):
    """C se deduce de las premisas ⇔ es verdadera en todo modelo que las cumple."""
    return all(conclusion(m) for m in modelos if premisas(m))


# Ejemplo mínimo: modelos = subconjuntos S de {0, 1, 2, 3}; premisas «S no vacío» y «si 1 ∈ S, entonces 2 ∈ S»
prem = lambda S: len(S) > 0 and implica(1 in S, 2 in S)  # noqa: E731
concl_si = lambda S: implica(1 in S, 2 in S)              # noqa: E731
concl_no = lambda S: implica(2 in S, 1 in S)              # noqa: E731
contra = [S for S in SUBS if prem(S) and not concl_no(S)]
V.ok(se_deduce(prem, concl_si, SUBS) and not se_deduce(prem, concl_no, SUBS) and len(contra) > 0
     and all(prem(S) for S in contra),
     "tabla: C se deduce ⇔ vale en todo conjunto (o situación) que cumple las premisas; basta un conjunto que las cumpla y falle C para refutarla (ejemplo mínimo con subconjuntos de {0, 1, 2, 3})",
     en=("herramienta", "«La conclusión $C$ se deduce"))

# =============================================================================================
# Figura (figuras/herramienta.tex): Q = (a, b) = (0.5, 7), P = (c, d) = (2, 5.5); ventana x ∈ [−0.3, 7.9]
# =============================================================================================
fa, fb, fc, fd = sp.Rational(1, 2), sp.Integer(7), sp.Integer(2), sp.Rational(11, 2)
V.ok(fa <= fc and fd <= fb and OI(fc, fd).is_subset(OI(fa, fb)),
     "figura: a = 0.5 ≤ c = 2 y d = 5.5 ≤ b = 7: P = (c, d) ⊆ Q = (a, b), como dice el pie")
V.ok(all(-0.3 <= float(v) <= 7.9 for v in (fa, fb, fc, fd)) and 5 * (7.9 + 0.3) <= 41.9 + 1e-9,
     "figura: los cuatro extremos caben en la ventana [−0.3, 7.9] y la recta mide 41 mm ≤ 41.9 mm (4 columnas)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
p16, p10 = probs["B2016-1-4"], probs["B2010-3"]
# B2016-1-4: modelos = conjuntos de números NML con dígitos 1 o 2 que cumplen las cuatro premisas
nums = [(N, M, L) for N in (1, 2) for M in (1, 2) for L in (1, 2)]
conjuntos = [frozenset(c) for r in range(len(nums) + 1) for c in itertools.combinations(nums, r)]


def premisas16(S):
    return (any(n[0] == 1 for n in S) and any(n[0] == 2 for n in S)
            and all(implica(M == 2, N == 2) and implica(L == 1, N == 2) for N, M, L in S))


modelos16 = [S for S in conjuntos if premisas16(S)]
c1 = lambda S: all(implica(N == 1, M == 1) for N, M, L in S)           # noqa: E731
c2 = lambda S: not any(M == 1 and N == 2 for N, M, L in S)              # noqa: E731
c3 = lambda S: not any(M == 1 and L == 1 for N, M, L in S)              # noqa: E731
V.ok("logically derived" in p16["enunciado"] and p16["clave"] == "1 | 0 | 0"
     and [se_deduce(premisas16, c, conjuntos) for c in (c1, c2, c3)] == [True, False, False],
     "cita: MEXT 2016 · Sección 1 · Pregunta 4 pide qué conclusiones «se deducen» (clave oficial 1, 0, 0; comprobado sobre los 15 conjuntos que cumplen las premisas)")
# Cuándo sirve (punto 1), formulación precisa: encadenar dos premisas sí se deduce; no toda «mezcla» se refuta
V.ok(se_deduce(lambda m: implica(m[0], m[1]) and implica(m[1], m[2]), lambda m: implica(m[0], m[2]),
              list(itertools.product((True, False), repeat=3)))
     and all(implica(P.issubset(Q) and Q.issubset(Rr), P.issubset(Rr)) for P in SUBS for Q in SUBS for Rr in SUBS),
     "cuándo sirve: «si p, entonces q» y «si q, entonces r» dan «si p, entonces r» (tabla de verdad de 8 filas y 4096 ternas P ⊆ Q ⊆ R ⇒ P ⊆ R): una combinación de premisas puede deducirse")
c_cadena = lambda S: all(implica(N == 1, M == 1 and L == 2) for N, M, L in S)  # junta las contrapositivas de las dos premisas  # noqa: E731
solo_una = lambda S: (any(n[0] == 1 for n in S) and any(n[0] == 2 for n in S)  # noqa: E731
                      and all(implica(M == 2, N == 2) for N, M, L in S))
V.ok(se_deduce(premisas16, c_cadena, conjuntos) and not se_deduce(solo_una, c_cadena, conjuntos)
     and not se_deduce(premisas16, c3, conjuntos)
     and any(premisas16(S) and not c3(S) and frozenset({(2, 1, 1)}) <= S for S in conjuntos),
     "cuándo sirve: en B2016-1-4 una conclusión que combina las dos premisas («si N = 1, entonces M = 1 y L = 2») se deduce, y además alguna combinación no se deduce sin la otra premisa; la 3, que enlaza M con L (ninguna premisa los enlaza), no: la contradice un conjunto con 211 que cumple las premisas")
cuad = sp.solveset(x**2 - 3 * x - 10 < 0, x, R)
V.ok("necessary" in p10["enunciado"] and "sufficient" in p10["enunciado"] and "|x - 2| < a" in p10["enunciado"]
     and cuad == OI(-2, 5),
     "cita: MEXT 2010 · Problema 3 compara |x − 2| < a con x² − 3x − 10 < 0 (−2 < x < 5), con «necesaria» y «suficiente»")
# rangos de a de B2010-3: necesaria a ≥ 4, suficiente 0 < a ≤ 3 (se tocan nunca): «necesaria y suficiente» exige P = Q
a_nec = {a for a in (Fr(k, 4) for k in range(1, 41)) if OI(-2, 5).is_subset(OI(2 - sp.Rational(a.numerator, a.denominator), 2 + sp.Rational(a.numerator, a.denominator)))}
a_suf = {a for a in (Fr(k, 4) for k in range(1, 41)) if OI(2 - sp.Rational(a.numerator, a.denominator), 2 + sp.Rational(a.numerator, a.denominator)).is_subset(OI(-2, 5))}
V.ok(min(a_nec) == 4 and max(a_suf) == 3 and not (a_nec & a_suf)
     and all(((P == Q) == (P.issubset(Q) and Q.issubset(P))) for P, Q in PARES),
     "cuándo sirve (comprobación): en B2010-3 «necesaria» da a ≥ 4 y «suficiente» da a ≤ 3 (malla de pasos de 1/4): sin valores comunes, y P = Q exige las dos inclusiones")

V.ok(p10["clave"].replace(" ", "").find("a\\ge4") >= 0 and p10["clave"].replace(" ", "").find("0<a\\le3") >= 0
     and all(OI(-2, 5).is_subset(OI(2 - sp.Rational(a.numerator, a.denominator), 2 + sp.Rational(a.numerator, a.denominator)))
             for a in a_nec)
     and all(OI(2 - sp.Rational(a.numerator, a.denominator), 2 + sp.Rational(a.numerator, a.denominator)).is_subset(OI(-2, 5))
             for a in a_suf),
     "cuándo sirve (punto 2): la condición declarada necesaria contiene a la otra (|x − 2| < a ⊇ (−2, 5): a ≥ 4) y la "
     "suficiente queda dentro (0 < a ≤ 3); coincide con la clave oficial de B2010-3 (⑥ a ≥ 4, ⑧ 0 < a ≤ 3)")
# Punto 3: con un radio, el intervalo crece con a; «necesaria» da a ≥ …, «suficiente» da 0 < a ≤ …
radios = [Fr(k, 4) for k in range(1, 41)]
V.ok(all(OI(2 - sp.Rational(r1.numerator, r1.denominator), 2 + sp.Rational(r1.numerator, r1.denominator)).is_subset(
             OI(2 - sp.Rational(r2.numerator, r2.denominator), 2 + sp.Rational(r2.numerator, r2.denominator)))
         for r1 in radios for r2 in radios if r1 <= r2)
     and all((r in a_nec) == (r >= min(a_nec)) for r in radios)
     and all((r in a_suf) == (r <= max(a_suf)) for r in radios),
     "cuándo sirve (comprobación): |x − 2| < a crece con a; el rango de «necesaria» es del tipo a ≥ 4 (cerrado hacia arriba) "
     "y el de «suficiente» del tipo 0 < a ≤ 3 (cerrado hacia abajo); un rango al revés delata la inclusión invertida")

# Resultado: contrapositiva equivalente y recíproca no equivalente (también como frases del Resultado)
V.ok(all(para_todo(P, Q, lambda p, q: implica(not q, not p)) == P.issubset(Q)
         and para_todo(P, Q, lambda p, q: implica(q, p)) == Q.issubset(P) for P, Q in PARES)
     and any(P.issubset(Q) != Q.issubset(P) for P, Q in PARES),
     "resultado: «si p, entonces q» equivale a «si no q, entonces no p» y no a «si q, entonces p» (Q ⊆ P)")
# Tabla: la inversa
V.ok(all(para_todo(P, Q, lambda p, q: implica(not p, not q)) == Q.issubset(P)
         == para_todo(P, Q, lambda p, q: implica(q, p)) for P, Q in PARES)
     and any(para_todo(P, Q, lambda p, q: implica(not p, not q)) != P.issubset(Q) for P, Q in PARES),
     "tabla: «si no p, entonces no q» (inversa) ⇔ Q ⊆ P: es la contrapositiva de la recíproca y no equivale a P ⊆ Q",
     en=("herramienta", "(inversa)"))

# =============================================================================================
# Cuándo sirve (punto 1): listar y tachar combinaciones decide en los dos sentidos
# =============================================================================================
# Universo de 4 combinaciones; «restantes» R0 = las que ninguna premisa universal prohíbe; premisas de
# existencia «hay casos con ψ₁», «hay casos con ψ₂»; modelos = subconjuntos de R0 que las cumplen.
C4 = (0, 1, 2, 3)
SUB4 = [frozenset(cc) for r in range(5) for cc in itertools.combinations(C4, r)]
ok_univ = ok_exist = ok_refuta = True
n_casos = 0
for R0 in SUB4:
    for psi1 in SUB4:
        for psi2 in SUB4:
            modelos = [S for S in SUB4 if S <= R0 and (S & psi1) and (S & psi2)]
            if not modelos:          # premisas incompatibles: fuera del alcance de la regla
                continue
            for phi in SUB4:
                n_casos += 1
                ded_no_hay = all(not (S & phi) for S in modelos)
                ok_univ &= ded_no_hay == (not (R0 & phi))
                ded_hay = all(S & phi for S in modelos)
                ok_exist &= ded_hay == any((R0 & psi) <= phi for psi in (psi1, psi2))
                for z in R0 & phi:   # la combinación que contradice, con un testigo por premisa de existencia
                    S = frozenset({z, min(R0 & psi1), min(R0 & psi2)})
                    ok_refuta &= (S in modelos) and bool(S & phi)
V.ok(ok_univ and ok_exist and ok_refuta,
     "cuándo sirve: con las combinaciones restantes R, «no hay casos con φ» se deduce ⇔ ninguna de R cumple φ; "
     "si una la cumple, ella y un testigo por premisa de existencia forman un conjunto que la refuta; «hay casos con φ» "
     f"se deduce ⇔ para alguna premisa «hay casos con r», toda combinación de R con r cumple φ ({n_casos} casos: "
     "universo de 4 combinaciones, todas las R, dos premisas de existencia y todas las φ)")
# En B2016-1-4: restantes 112, 211, 212, 221, 222; la regla da 1, 0, 0 (las tres conclusiones son «no hay …»)
rest16 = [(N, M, L) for N, M, L in nums if implica(M == 2, N == 2) and implica(L == 1, N == 2)]
V.ok(sorted("".join(map(str, t)) for t in rest16) == ["112", "211", "212", "221", "222"]
     and [not any(N == 1 and M == 2 for N, M, L in rest16), not any(M == 1 and N == 2 for N, M, L in rest16),
          not any(M == 1 and L == 1 for N, M, L in rest16)] == [True, False, False]
     and premisas16(frozenset({(2, 1, 1), (1, 1, 2)})),
     "cuándo sirve: en B2016-1-4 quedan 112, 211, 212, 221, 222; la regla da 1, 0, 0 y {211, 112} (211 con el testigo de "
     "N = 1) refuta la 2 y la 3")

# =============================================================================================
# Tabla: negaciones
# =============================================================================================
V.ok(all((not all((u in P) for u in U)) == any((u not in P) for u in U)
         and (not any((u in P) for u in U)) == all((u not in P) for u in U) for P in SUBS),
     "tabla: ¬(para todo x, p) ⇔ existe x con ¬p, y ¬(existe x con p) ⇔ para todo x, ¬p",
     en=("herramienta", "Negación de «para todo $x$, $p$»"))
# Se cambia el cuantificador Y se niega la condición; cambiar solo el cuantificador no niega
no_hay = lambda P, Q: not any((u in P) and (u in Q) for u in U)            # «no hay casos con p y con q»  # noqa: E731
hay = lambda P, Q: any((u in P) and (u in Q) for u in U)                   # «hay un caso con p y con q»  # noqa: E731
solo_cuant = lambda P, Q: any(not ((u in P) and (u in Q)) for u in U)      # cambiar solo «para todo» por «existe»  # noqa: E731
V.ok(all((not no_hay(P, Q)) == hay(P, Q) for P, Q in PARES)
     and any((not no_hay(P, Q)) != solo_cuant(P, Q) for P, Q in PARES),
     "tabla: la negación de «no hay casos con p y con q» es «hay un caso con p y con q» (256 pares); «existe x con no (p y q)», que solo cambia el cuantificador, no es la negación",
     en=("herramienta", "su negación: «hay un caso con $p$ y con $q$»"))

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
V.ok(sp.solveset(x**2 > 4, x, R) == sp.Union(sp.Interval.open(-sp.oo, -2), sp.Interval.open(2, sp.oo)),
     "cuándo no sirve: x² > 4 es la unión de x < −2 y x > 2")


def Q_(v):
    return sp.Rational(v.numerator, v.denominator)


cuad4 = [(u, v, c, d) for u in malla for v in malla for c in malla for d in malla if u < v and c < d]
CI = sp.Interval
V.ok(all(bool(CI(Q_(c), Q_(d)).is_subset(OI(Q_(u), Q_(v)))) == (u < c and d < v) for u, v, c, d in cuad4),
     f"cuándo no sirve: [c, d] ⊆ (u, v) ⇔ u < c y d < v ({len(cuad4)} cuádruplas con extremos múltiplos de 1/2 en [−2, 2])")
V.ok(all(bool(CI(Q_(c), Q_(d)).is_subset(CI(Q_(u), Q_(v)))) == (u <= c and d <= v) for u, v, c, d in cuad4)
     and all(bool(OI(Q_(c), Q_(d)).is_subset(CI(Q_(u), Q_(v)))) == (u <= c and d <= v) for u, v, c, d in cuad4),
     "cuándo no sirve: entre dos cerrados (y con el abierto dentro de un cerrado) la comparación sigue siendo con ≤")
V.ok(not CI(1, 3).is_subset(OI(1, 5)) and OI(1, 3).is_subset(OI(1, 5)) and not CI(2, 5).is_subset(OI(1, 5)),
     "cuándo no sirve: el caso de igualdad decide: [1, 3] no está en (1, 5) y (1, 3) sí")
V.ok(all(OI(Q_(c), Q_(d)).is_empty and OI(Q_(c), Q_(d)).is_subset(OI(Q_(u), Q_(v)))
         for u in malla for v in malla for c in malla for d in malla if c >= d and u < v),
     "cuándo no sirve: con c ≥ d el intervalo (c, d) es vacío y está dentro de cualquiera")
p06, p19 = probs["B2006-1-2"], probs["B2019-1-4"]
aa, mm = sp.symbols("aa mm", real=True)
V.ok("necessary and sufficient condition" in p06["enunciado"] and "if and only if" in p19["enunciado"]
     and set(sp.solve(sp.discriminant(x**2 + aa * x + 1, x), aa)) == {-2, 2} and p06["clave"].replace(" ", "") == "2|-2"
     and sp.solveset(sp.discriminant(sp.expand(x**2 + (mm * (x - 5) + 3)**2 - 9), x) >= 0, mm, R) == sp.Interval(0, sp.Rational(15, 8)),
     "cuándo no sirve: B2006-1-2 («necessary and sufficient condition») pide el conjunto exacto a = ±2 y B2019-1-4 "
     "(«if and only if») el conjunto exacto 0 ≤ m ≤ 15/8 (con r = 3): no comparan dos condiciones")

# La letra a queda para el parámetro; el intervalo exterior es (u, v)
_tex = (Path(__file__).parent / "herramienta.tex").read_text(encoding="utf-8")
V.ok("(c, d) \\subseteq (u, v)" in _tex and "(c, d) \\subseteq (a, b)" not in _tex
     and "no hay intervalos que comparar" not in _tex,
     "intervalo exterior (u, v); el texto no contiene la frase que contradiría a «Cuándo sirve»")
V.fin()
