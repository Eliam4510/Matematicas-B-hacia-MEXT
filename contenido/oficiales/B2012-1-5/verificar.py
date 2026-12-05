"""Verificación de MEXT 2012 · Sección 1 · Pregunta 5 (B2012-1-5).

La Solución declara el dato p = n² − 18n + 77 y, caso por caso, el valor de n («% verif»): sus
renglones se comprueban solos con esos valores. Aquí se confirma cada valor de n de forma
independiente, se recorren por fuerza bruta los valores de n (el primo es único), y se cubren con
comprobaciones explícitas los renglones que la máquina no resuelve sola (divisores de un primo,
desigualdades con letras, tablas, generalización con raíces r y s, polinomios que se factorizan,
Trampa, prácticas y «Si se obtuvo»).

Uso:  python contenido/oficiales/B2012-1-5/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
n, r, s, d, u, t, a, b = V.simbolos("n r s d u t a b")
R = sp.S.Reals

p_of = n**2 - 18 * n + 77


def primos_positivos(expr, desde=-3000, hasta=3000):
    """{n: expr(n)} para los enteros n del rango (≥ 1 si se pide natural) con expr(n) primo y positivo."""
    res = {}
    for k in range(desde, hasta + 1):
        v = int(expr.subs(n, k))
        if v > 0 and sp.isprime(v):
            res[k] = v
    return res


def naturales(dic):
    return {k: v for k, v in dic.items() if k >= 1}


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(sp.expand((n - 9)**2 - 4) == p_of and sp.expand((n - 7) * (n - 11)) == p_of
     and 81 - 77 == 4 and sp.sqrt(4) == 2,
     "p = n² − 18n + 77 = (n − 9)² − 4 = (n − 7)(n − 11); discriminante reducido 81 − 77 = 4 = 2²",
     en=[("solucion", "Ini{p}{= n^2 - 18n + 77 = (n - 9)^2 - 4}"),
         ("solucion", "= \\bigl[(n - 9) - 2\\bigr]\\bigl[(n - 9) + 2\\bigr]")])
V.ok(sp.solve(p_of, n) == [7, 11] and sp.expand((n - 7) * (n - 11)) == p_of,
     "las raíces del trinomio son 7 y 11 (ambos factores enteros)")
# divisores enteros de un primo: ±1 y ±p
V.ok(all(sp.divisors(q) == [1, q] for q in sp.primerange(2, 400)),
     "los divisores positivos de un primo son 1 y p (por tanto los enteros, ±1 y ±p)",
     en=("solucion", "Los dos factores son enteros y su producto es el primo $p$"))
# los cuatro casos: n y p
casos = {}
for etiqueta, (ec, nv) in {"n−7 = 1": (n - 7 - 1, 8), "n−7 = −1": (n - 7 + 1, 6),
                           "n−11 = 1": (n - 11 - 1, 12), "n−11 = −1": (n - 11 + 1, 10)}.items():
    sol = sp.solve(ec, n)
    V.ok(sol == [nv], f"{etiqueta} ⇒ n = {nv}")
    V.confirmar("solucion", "n", sol[0])
    casos[sol[0]] = p_of.subs(n, sol[0])
V.ok(casos == {8: -3, 6: 5, 12: 5, 10: -3}, "valores de p en los cuatro casos: −3, 5, 5, −3")
V.ok((n - 7).subs(n, 8) == 1 and (n - 11).subs(n, 8) == -3 and (n - 7).subs(n, 6) == -1 and (n - 11).subs(n, 6) == -5
     and (n - 7).subs(n, 12) == 5 and (n - 11).subs(n, 12) == 1 and (n - 7).subs(n, 10) == 3 and (n - 11).subs(n, 10) == -1,
     "factores en cada caso: (1, −3), (−1, −5), (5, 1), (3, −1)")
V.ok(sp.isprime(5) and 5 > 0 and p_of.subs(n, 6) == 5 == p_of.subs(n, 12),
     "5 es primo y positivo; p(6) = p(12) = 5 (prosa tras la Cuenta)")
# por fuerza bruta: el primo positivo es único (n entero entre −3000 y 3000)
pp = primos_positivos(p_of)
V.ok(pp == {6: 5, 12: 5}, "fuerza bruta (|n| ≤ 3000): los únicos n con p primo y positivo son 6 y 12, con p = 5")
V.ok(naturales(pp) == {6: 5, 12: 5}, "los dos valores de n son números naturales")
V.clave([5])
# n ≥ 13 y n ≤ 5: ambos factores de valor absoluto ≥ 2
V.ok(all(abs(k - 7) >= 2 and abs(k - 11) >= 2 for k in list(range(13, 400)) + list(range(-400, 6))),
     "n ≥ 13 o n ≤ 5: los dos factores tienen valor absoluto ≥ 2 (p compuesto o no positivo)")
V.ok(all(((k - 7) * (k - 11) <= 0) for k in (7, 8, 9, 10, 11)), "7 ≤ n ≤ 11: p ≤ 0")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: p = (n − r)(n − s), d = s − r
V.ok(sp.expand((n - r) - (n - s) - (s - r)) == 0, "generalización: (n − r) − (n − s) = s − r = d")
V.confirmar("solucion", "n", s + 1)
V.confirmar("solucion", "n", r - 1)
V.ok(sp.expand((u * (u + d)).subs({u: n - s, d: s - r}) - (n - s) * (n - r)) == 0,
     "generalización: con u = n − s, p = u(u + d)")
V.ok(sp.expand(1 * (1 + d) - (1 + d)) == 0 and sp.expand((-1 - d) * (-1) - (1 + d)) == 0
     and sp.expand((-1) * (-1 + d) - (1 - d)) == 0 and sp.expand((1 - d) * 1 - (1 - d)) == 0,
     "generalización: valores 1 + d, 1 + d, 1 − d, 1 − d en los cuatro casos")
V.ok(all(1 - dv <= 0 for dv in range(1, 200)) and sp.expand((u + d).subs(u, -1) - (d - 1)) == 0,
     "generalización: u = −1 y u + d = 1 dan p = 1 − d ≤ 0 si d ≥ 1 (se descartan)")
# comprobación por fuerza bruta de la regla para muchos pares (r, s)
regla_ok = True
for rv in range(-6, 7):
    for sv in range(rv + 1, rv + 16):
        dv = sv - rv
        f = (n - rv) * (n - sv)
        encontrados = primos_positivos(f, -200, 200)
        esperado = {rv - 1: dv + 1, sv + 1: dv + 1} if sp.isprime(dv + 1) else {}
        regla_ok &= encontrados == esperado
V.ok(regla_ok, "generalización: para r < s enteros (−6 ≤ r ≤ 6, d ≤ 15) el único primo es 1 + d, en n = r − 1 y n = s + 1, y solo si 1 + d es primo")
V.ok(sp.sqrt(18**2 - 4 * 77) == 4 == 11 - 7 and 7 - 1 == 6 and 11 + 1 == 12 and 4 + 1 == 5 and sp.Rational(7 + 11, 2) == 9
     and 9 - 6 == 12 - 9,
     "generalización: d = √(18² − 4·77) = 4, r − 1 = 6, s + 1 = 12, p = 5, vértice en n = 9 (equidistante)")
V.ok(sp.expand((n - 3) * (n - 11) - (n**2 - 14 * n + 33)) == 0 and 11 - 3 == 8 and 1 + 8 == 9 and not sp.isprime(9)
     and primos_positivos(n**2 - 14 * n + 33) == {},
     "generalización: n² − 14n + 33 = (n − 3)(n − 11), d = 8, 1 + d = 9 no es primo y ningún n da un primo positivo")
# Con n natural, r − 1 y s + 1 deben ser naturales
f_neg = n**2 + 10 * n + 21
V.ok(sp.expand((n + 3) * (n + 7) - f_neg) == 0 and sp.solve(f_neg, n) == [-7, -3]
     and -3 - (-7) == 4 and 1 + 4 == 5 and sp.isprime(5) and -7 - 1 == -8 and -3 + 1 == -2
     and primos_positivos(f_neg, -200, 200) == {-8: 5, -2: 5} and naturales(primos_positivos(f_neg, -200, 3000)) == {}
     and all(k + 3 >= 4 and k + 7 >= 4 for k in range(1, 3000)),
     "generalización: n² + 10n + 21 = (n + 3)(n + 7), r = −7, s = −3, d = 4, 1 + d = 5 primo, pero solo en n = −8 y n = −2; "
     "para n ≥ 1 ambos factores valen ≥ 4 y ningún natural da un primo")
nat_ok = True
for rv in range(-8, 8):
    for sv in range(rv + 1, rv + 14):
        dv = sv - rv
        f = (n - rv) * (n - sv)
        esperado = {k: dv + 1 for k in (rv - 1, sv + 1) if k >= 1} if sp.isprime(dv + 1) else {}
        nat_ok &= naturales(primos_positivos(f, 1, 120)) == esperado
V.ok(nat_ok, "Regla 2 con n natural: el primo 1 + d se alcanza solo en los valores r − 1, s + 1 que son naturales; si ninguno lo es, no hay primo (−8 ≤ r ≤ 7, d ≤ 13)")

# 2.2 Polinomios que se factorizan
V.ok(all(sp.isprime(k**2 + k + 41) for k in range(0, 40)) and (40**2 + 40 + 41) == 41**2 == 1681 and not sp.isprime(1681),
     "n² + n + 41 es primo para n = 0, 1, …, 39 y vale 41² en n = 40")
V.ok(sp.Poly(n**2 + n + 41, n).is_irreducible and sp.discriminant(n**2 + n + 41, n) == -163,
     "n² + n + 41 es irreducible (discriminante −163, no cuadrado)")
gh = [((n - 2), (n + 5)), ((2 * n + 1), (n - 4)), ((n**2 + 1), (n - 3)), ((n - 1), (n**2 + n + 1))]
fact_ok = True
for g_, h_ in gh:
    for k in range(-60, 61):
        gv, hv = int(g_.subs(n, k)), int(h_.subs(n, k))
        if gv * hv > 1 and sp.isprime(gv * hv):
            fact_ok &= abs(gv) == 1 or abs(hv) == 1
V.ok(fact_ok, "polinomios factorizados g·h: un valor primo exige g(n) = ±1 o h(n) = ±1 (cuatro ejemplos, |n| ≤ 60)")
# La afirmación exige coeficientes enteros; contraejemplo con fracciones y reparto de constantes
V.ok(sp.expand(2 * (n - 5) - (2 * n - 10)) == 0 and (2 * 6 - 10) * (6 + sp.Rational(1, 2)) == 13 and sp.isprime(13)
     and abs(2 * 6 - 10) != 1 and abs(6 + sp.Rational(1, 2)) != 1,
     "matemática detrás: sin coeficientes enteros falla, (2n − 10)(n + 1/2) vale 13 en n = 6 con factores 2 y 13/2")
V.ok(sp.Poly(n**2 + n + 2, n).is_irreducible and all((k**2 + k + 2) % 2 == 0 for k in range(-200, 200))
     and sp.gcd_list([k**2 + 1 for k in range(0, 10)]) == 1 and sp.Poly(n**2 + 1, n).is_irreducible
     and sp.gcd_list([k**2 + k + 41 for k in range(0, 5)]) == 1,
     "Bunyakovsky: hacen falta grado ≥ 2 y valores sin divisor común (n² + n + 2 es irreducible y siempre par); "
     "n² + 1 y n² + n + 41 cumplen las hipótesis")
V.ok("grado al menos 2" in (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
     and "sin un divisor común mayor que 1" in (V.carpeta / "solucion.tex").read_text(encoding="utf-8"),
     "Bunyakovsky: el texto enuncia las hipótesis de grado y de divisor común")
# Estrategia: 77 = 7·11 y 7 + 11 = 18
V.ok(7 * 11 == 77 and 7 + 11 == 18 and sp.expand((n - 7) * (n - 11)) == n**2 - 18 * n + 77 and 81 - 77 == 4,
     "Estrategia: 77 = 7·11 y 7 + 11 = 18 dan (n − 7)(n − 11); discriminante reducido 81 − 77 = 4")
# Registro formal (§5): sin expresiones coloquiales
_texto_sol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok(not any(f in _texto_sol for f in ("Si no se ve", "delatan", "ni produce", "descuido"))
     and "Si la factorización no es inmediata" in _texto_sol and "indican un error" in _texto_sol
     and "no llega a producir" in _texto_sol,
     "registro formal (§5): el texto no usa «Si no se ve», «delatan», «descuido» ni «ni produce», y dice «Si la factorización no es inmediata», «indican un error» y «no llega a producir»")
filas = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# Remisión a MEXT 2025 · 1-(6): divisores con ambos signos; no se revela la ecuación factorizada
b25 = sorted(bv for bv in range(-300, 301) for av in range(-300, 301) if av * (bv + 1) == 2 * (bv + 4))
sol_tex = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
cola = sol_tex[sol_tex.index("\\VerProblema{B2025-1-6}"):sol_tex.index("\\Apartado{Método directo")]
V.ok(b25 == sorted(dv - 1 for dv in sp.divisors(6) + [-x for x in sp.divisors(6)])
     and filas["B2025-1-6"]["clave"].replace(" ", "") == f"{min(b25)}|{max(b25)}"
     and int(filas["B2025-1-6"]["semana"]) == 2 and not any(ch.isdigit() for ch in cola.replace("B2025-1-6", "")),
     "cita: en MEXT 2025 · 1-(6) un factor recorre los divisores de 6 con ambos signos (clave −7 | 5); el texto no revela la constante ni la factorización")
V.ok("number of positive divisors" in filas["B2019-1-1"]["enunciado"] and "sum of those divisors" in filas["B2019-1-1"]["enunciado"]
     and "number of positive divisors" in filas["B2014-1-5"]["enunciado"] and "sum of those divisors" in filas["B2014-1-5"]["enunciado"],
     "citas: MEXT 2019 · Sección 1 · Pregunta 1 y MEXT 2014 · Sección 1 · Pregunta 5 piden contar y sumar divisores")

# 2.3 Método directo y método general
# Método directo: usar p > 0 antes de plantear casos deja dos casos, no cuatro
pos = [k for k in range(-500, 501) if (k - 7) * (k - 11) > 0]
V.ok(pos == [k for k in range(-500, 501) if k > 11 or k < 7]
     and all(sp.sign(k - 7) == sp.sign(k - 11) for k in pos),
     "método directo: p > 0 ⇔ los dos factores tienen el mismo signo ⇔ n > 11 o n < 7",
     en=("solucion", "$p > 0$: factores del mismo signo"))
menor_abs = {k: min((k - 7, k - 11), key=abs) for k in pos}
V.ok(all(menor_abs[k] == (k - 11 if k > 11 else k - 7) for k in pos)
     and [k for k in pos if abs(menor_abs[k]) == 1] == [6, 12]
     and menor_abs[12] == 12 - 11 == 1 and menor_abs[6] == 6 - 7 == -1
     and all(sp.sign(k - 7) == sp.sign(k - 11) for k in (6, 12)),
     "método directo: con p > 0, el factor de menor valor absoluto es n − 11 (n > 11) o n − 7 (n < 7); vale ±1 solo en n = 12 (n − 11 = 1) y n = 6 (n − 7 = −1); el otro, ±p con el mismo signo",
     en=("solucion", "El de menor valor absoluto, $\\pm 1$"))
V.ok((n - 7 - (n - 11)) == 4 and 1 + 4 == 5 and -1 - 4 == -5 and 1 * 5 == 5 == (-1) * (-5)
     and (12 - 7, 6 - 11) == (5, -5) and p_of.subs(n, 12) == p_of.subs(n, 6) == 5
     and all(k * (k + 4) != -3 for k in (1, -5)),
     "método directo: el otro factor difiere en 4, vale 5 o −5, y p = 5 en ambos casos; el valor −3 no aparece",
     en=("solucion", "El otro difiere en 4"))
V.ok(sorted(k for k in range(-500, 501) if abs(k - 7) == 1 or abs(k - 11) == 1) == [6, 8, 10, 12]
     and [p_of.subs(n, k) for k in (8, 10)] == [-3, -3],
     "método general: las cuatro ecuaciones dan n = 6, 8, 10, 12, y dos de ellas (n = 8, 10) dan p = −3 ≤ 0")
V.ok((n - 9)**2 - 4 == sp.expand(p_of).subs(n, n) - 0 or sp.expand((n - 9)**2 - 4 - p_of) == 0,
     "método general: p = (n − 9)² − 4")
tabla = {5: 12, 6: 5, 7: 0, 8: -3, 9: -4, 10: -3, 11: 0, 12: 5, 13: 12}
V.ok(all(p_of.subs(n, k) == v and (k - 9)**2 - 4 == v for k, v in tabla.items())
     and all(p_of.subs(n, 18 - k) == p_of.subs(n, k) for k in range(-30, 40)),
     "método general: p(5..13) = 12, 5, 0, −3, −4, −3, 0, 5, 12 y p(18 − n) = p(n) (simetría respecto de n = 9)")
V.ok(all(k - 11 >= 2 and k - 7 >= 6 for k in range(13, 500)) and all(k - 7 <= -2 and k - 11 <= -2 for k in range(-500, 6)),
     "método general: n ≥ 13 ⇒ n − 11 ≥ 2 y n − 7 ≥ 6; n ≤ 5 ⇒ ambos factores ≤ −2")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok([p_of.subs(n, k) for k in (8, 6, 12, 10)] == [-3, 5, 5, -3] and abs(-3) == 3 and 8**2 - 18 * 8 + 77 == -3,
     "Trampa: n = 8, 6, 12, 10 dan p = −3, 5, 5, −3; |−3| = 3 y 8² − 18·8 + 77 = −3")
V.ok(sp.solve(n - 7 - 1, n) == [8] and sp.solve(n - 7 + 1, n) == [6] and sp.solve(n - 11 - 1, n) == [12]
     and sp.solve(n - 11 + 1, n) == [10], "Trampa: n − 7 = 1, −1 y n − 11 = 1, −1 dan n = 8, 6, 12, 10")
V.ok(not (-3 > 0) and sp.isprime(3), "Trampa: −3 incumple p > 0, aunque 3 sea primo")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: p = n² − 16n + 39 = (n − 3)(n − 13)
pg = n**2 - 16 * n + 39
V.ok(sp.expand((n - 8)**2 - 25 - pg) == 0 and sp.expand((n - 13) * (n - 3) - pg) == 0 and 8**2 - 39 == 25
     and sp.solve(pg, n) == [3, 13],
     "gemela: n² − 16n + 39 = (n − 8)² − 25 = (n − 13)(n − 3)",
     en=[("respuestas", "Ini{p}{= n^2 - 16n + 39 = (n - 8)^2 - 25}"),
         ("respuestas", "= \\bigl[(n - 8) - 5\\bigr]\\bigl[(n - 8) + 5\\bigr] = (n - 13)(n - 3)")])
for ec, nv in [(n - 3 - 1, 4), (n - 3 + 1, 2), (n - 13 - 1, 14), (n - 13 + 1, 12)]:
    V.confirmar("respuestas", "n", sp.solve(ec, n)[0])
V.ok([pg.subs(n, k) for k in (4, 2, 14, 12)] == [-9, 11, 11, -9]
     and [(n - 3).subs(n, 4) * (n - 13).subs(n, 4), (n - 3).subs(n, 2) * (n - 13).subs(n, 2)] == [-9, 11],
     "gemela: n = 4, 2, 14, 12 dan p = −9, 11, 11, −9; 2² − 16·2 + 39 = 11")
pgem = primos_positivos(pg)
V.ok(pgem == {2: 11, 14: 11} and sp.isprime(11) and 11 != 5 and sp.sqrt(16**2 - 4 * 39) == 10 and 1 + 10 == 11,
     "gemela: fuerza bruta, solo n = 2 y n = 14 dan un primo positivo, p = 11 = 1 + d con d = 10 (respuesta única, distinta de 5)")
V.ok(abs(-9) == 9 and not sp.isprime(9), "gemela, «Si se obtuvo 9»: |−9| = 9 no es primo y viene de p = −9")

# Variación: 2n² − 9n − 5 = (n − 5)(2n + 1)
pv = 2 * n**2 - 9 * n - 5
V.ok(sp.expand((n - 5) * (2 * n + 1) - pv) == 0 and sp.expand(2 * (n - 5) * (n + sp.Rational(1, 2)) - pv) == 0
     and sp.expand(2 * (n - 5) * (n + sp.Rational(1, 2)) - (n - 5) * (2 * n + 1)) == 0,
     "variación: 2n² − 9n − 5 = 2(n − 5)(n + 1/2) = (n − 5)(2n + 1)")
V.ok((-9)**2 - 4 * 2 * (-5) == 121 == 11**2 and sp.solve(pv, n) == [-sp.Rational(1, 2), 5]
     and sp.Rational(9 + 11, 4) == 5 and sp.Rational(9 - 11, 4) == -sp.Rational(1, 2),
     "variación: discriminante 121 = 11² y raíces 5 y −1/2",
     en=[("respuestas", "Discriminante: \\M{(-9)^2 - 4 \\cdot 2 \\cdot (-5)"),
         ("respuestas", "Raíces: $n = \\dfrac{9 + 11}{4} = 5$")])
V.ok(all(2 * k + 1 >= 3 for k in range(1, 500)),
     "variación: con n ≥ 1, 2n + 1 ≥ 3 (no puede valer ±1)", en=("respuestas", "Con $n \\ge 1$: $2n + 1 \\ge 3$"))
for ec in [n - 5 - 1, n - 5 + 1]:
    V.confirmar("respuestas", "n", sp.solve(ec, n)[0])
V.ok(pv.subs(n, 6) == 13 == (6 - 5) * (2 * 6 + 1) and pv.subs(n, 4) == -9 == (4 - 5) * (2 * 4 + 1)
     and 2 * 6**2 - 9 * 6 - 5 == 13 and sp.isprime(13),
     "variación: n = 6 da p = 1 · 13 = 13 (primo); n = 4 da (−1) · 9 = −9")
pvar = primos_positivos(pv, 1, 5000)
V.ok(pvar == {6: 13} and 13 not in (5,), "variación: fuerza bruta (1 ≤ n ≤ 5000), único n = 6 con p = 13 (distinta de 5)")
V.ok(pv.subs(n, 5) == 0 and not sp.isprime(0), "variación, «Si se obtuvo n = 5»: p(5) = 0 no es primo")

# Transferencia (1): n³ − 1
pt = n**3 - 1
V.ok(sp.expand((n - 1) * (n**2 + n + 1) - pt) == 0, "transferencia (1): n³ − 1 = (n − 1)(n² + n + 1)")
V.ok(all(k - 1 >= 2 and k**2 + k + 1 >= 13 for k in range(3, 800)),
     "transferencia (1): n ≥ 3 ⇒ n − 1 ≥ 2 y n² + n + 1 ≥ 13",
     en=("respuestas", "Para $n \\ge 3$: $n - 1 \\ge 2$"))
V.confirmar("respuestas", "n", 1)
V.confirmar("respuestas", "n", 2)
V.ok(pt.subs(n, 1) == 0 and not sp.isprime(0) and pt.subs(n, 2) == 7 == 1 * 7 and sp.isprime(7),
     "transferencia (1): n = 1 da 0 (no primo); n = 2 da 1 · 7 = 7 (primo)",
     en=[("respuestas", "$n = 1$: $p = 0$, que no es primo"), ("respuestas", "$n = 2$: $p = 1 \\cdot 7 = 7$, que es primo")])
ptt = primos_positivos(pt, 1, 5000)
V.ok(ptt == {2: 7}, "transferencia (1): fuerza bruta (1 ≤ n ≤ 5000), único n = 2 con n³ − 1 = 7")
V.ok(pt.subs(n, 1) == 0, "transferencia, «Si se obtuvo n = 1»: 1³ − 1 = 0 no es primo")
# Transferencia (2): a² − b² = 31
V.confirmar("respuestas", "a", 16)
V.confirmar("respuestas", "b", 15)
sols = [(av, bv) for av in range(1, 200) for bv in range(1, av) if av**2 - bv**2 == 31]
V.ok(sols == [(16, 15)] and sp.isprime(31) and sp.divisors(31) == [1, 31] and 16 - 15 == 1 and 16 + 15 == 31
     and sp.solve([a - b - 1, a + b - 31], [a, b]) == {a: 16, b: 15} and 2 * 16 == 32,
     "transferencia (2): a² − b² = 31 con a > b ≥ 1 tiene la única solución (16, 15)",
     en=[("respuestas", "$a - b < a + b$ y $31$ es primo"), ("respuestas", "Sumando: $2a = 32$")])
V.ok(sp.expand((a - b) * (a + b) - (a**2 - b**2)) == 0, "transferencia (2): a² − b² = (a − b)(a + b)")
V.ok({5, 11, 13, 7, 16, 15} and 5 not in (11, 13, 7) and (16, 15) != (5,),
     "prácticas: ninguna respuesta (11; 6 y 13; 2 y 7; 16 y 15) coincide con la del oficial (5)")


# =============================================================================================
# 3b. Prácticas adicionales — gemela: conserva la propiedad del oficial; práctica adicional (d combinada)
# =============================================================================================
def _no_choca(*valores):
    """La respuesta no es la clave completa de ningún oficial ni contiene la clave completa de uno de varias casillas."""
    mias = [str(sp.nsimplify(v)) for v in valores]
    for k in ([c.strip() for c in f["clave"].split("|")] for f in filas.values()):
        if len(k) == 1 and len(mias) == 1 and k == mias:
            return False
        if len(k) >= 2 and all(c in mias for c in k):
            return False
    return True


# Propiedad del oficial que la gemela conserva: las raíces distan d con d + 1 primo, y r − 1 y s + 1 son naturales,
# de modo que el mismo primo 1 + d sale por los dos lados. Oficial: d = 4, p = 5; gemela: d = 10, p = 11.
def propiedad(poli):
    rr, ss = sorted(sp.solve(poli, n))
    dd = ss - rr
    return dict(d=dd, uno_mas_d=1 + dd, primo=sp.isprime(1 + dd), lados=(rr - 1, ss + 1),
                naturales=rr - 1 >= 1 and ss + 1 >= 1,
                valores=sorted(set(primos_positivos(poli, 1, 5000).values())))


prop_of, prop_gem = propiedad(p_of), propiedad(pg)
V.ok(prop_of["d"] == 4 and prop_of["primo"] and prop_of["naturales"] and prop_of["valores"] == [5]
     and prop_gem["d"] == 10 and prop_gem["primo"] and prop_gem["naturales"] and prop_gem["valores"] == [11]
     and prop_gem["lados"] == (2, 14) and sorted(primos_positivos(pg, 1, 5000)) == [2, 14],
     "gemela: conserva la propiedad del oficial: d = 10 con 1 + d = 11 primo, y r − 1 = 2 y s + 1 = 14 son naturales "
     "(el oficial: d = 4, 1 + d = 5, n = 6 y 12); el mismo primo sale por ambos lados")

# --- Combinada (d): CUA.VERT con ALG.DIV — vértice (16, −81) → f = (x − 16)² − 81 = (x − 7)(x − 25) -------------------
x, = V.simbolos("x")
bb_, cc_ = sp.symbols("bb_ cc_", real=True)
sol_bc = sp.solve([sp.Eq(-bb_ / 2, 16), sp.Eq(cc_ - bb_**2 / 4, -81)], [bb_, cc_], dict=True)[0]
f_c = x**2 + sol_bc[bb_] * x + sol_bc[cc_]
V.ok(sol_bc == {bb_: -32, cc_: 175} and sp.expand((x - 16)**2 - 81 - f_c) == 0 and f_c.subs(x, 16) == -81
     and sp.diff(f_c, x).subs(x, 16) == 0,
     "combinada (1): vértice (16, −81) con coeficiente principal 1 ⇔ f(x) = (x − 16)² − 81 = x² − 32x + 175 (b = −32, c = 175)",
     en=("respuestas:combinada", r"\M{f(x) = (x - 16)^2 - 81}"))
V.ok(sp.expand((x - 16)**2 - 81) == x**2 - 32 * x + 175 and 16**2 == 256 and 256 - 81 == 175,
     "combinada (1): (x − 16)² − 81 = x² − 32x + 256 − 81 = x² − 32x + 175",
     en=("respuestas:combinada", r"\M{f(x) = x^2 - 32x + 256 - 81 = x^2 - 32x + 175}"))
V.ok(sp.expand((x - 16)**2 - 9**2 - f_c) == 0 and 9**2 == 81,
     "combinada (2): f(n) = (n − 16)² − 9²",
     en=("respuestas:combinada", r"\Ini{f(n)}{= (n - 16)^2 - 9^2}"))
V.ok(sp.expand(((x - 16) - 9) * ((x - 16) + 9) - f_c) == 0 and sp.expand((x - 25) * (x - 7) - f_c) == 0
     and sp.solve(f_c, x) == [7, 25],
     "combinada (2): (n − 16 − 9)(n − 16 + 9) = (n − 25)(n − 7); raíces 7 y 25",
     en=[("respuestas:combinada", r"\Sig{= \bigl[(n - 16) - 9\bigr]\bigl[(n - 16) + 9\bigr]}"),
         ("respuestas:combinada", r"\Sig{= (n - 25)(n - 7)}")])
primos_pos = primos_positivos(f_c.subs(x, n), 1, 5000)
V.ok(primos_pos == {6: 19, 26: 19} and all(sp.isprime(v) for v in primos_pos.values()),
     "combinada (2): por fuerza bruta (1 ≤ n ≤ 5000) f(n) es primo positivo solo en n = 6 y n = 26, con f = 19",
     en=("respuestas:combinada", "Si $f(n)$ es un primo positivo, uno de los dos factores"))
V.ok([kk for kk in range(-50, 100) if abs(kk - 7) == 1 or abs(kk - 25) == 1] == [6, 8, 24, 26]
     and {kk: f_c.subs(x, kk) for kk in (6, 8, 24, 26)} == {6: 19, 8: -17, 24: -17, 26: 19},
     "combinada (2): que un factor valga ±1 da exactamente n = 6, 8, 24, 26 (n − 7 = ±1 o n − 25 = ±1), con f = 19, −17, −17, 19")
valores_casos = {8: (-17, 1, -17), 6: (-19, -1, 19), 26: (1, 19, 19), 24: (-1, 17, -17)}
V.ok(all((kk - 7 if kk in (8, 6) else kk - 25) == (1 if kk in (8, 26) else -1) for kk in valores_casos)
     and all(f_c.subs(x, kk) == v[2] for kk, v in valores_casos.items())
     and (8 - 25, 8 - 7) == (-17, 1) and (6 - 25, 6 - 7) == (-19, -1) and (26 - 25, 26 - 7) == (1, 19) and (24 - 25, 24 - 7) == (-1, 17),
     "combinada (2): f(8) = (−17)·1 = −17; f(6) = (−19)(−1) = 19; f(26) = 1·19 = 19; f(24) = (−1)·17 = −17",
     en=[("respuestas:combinada", "$n - 7 = 1$: $n = 8$"), ("respuestas:combinada", "$n - 7 = -1$: $n = 6$"),
         ("respuestas:combinada", "$n - 25 = 1$: $n = 26$"), ("respuestas:combinada", "$n - 25 = -1$: $n = 24$")])
V.ok(sp.solveset(f_c < 0, x, sp.S.Reals) == sp.Interval.open(7, 25) and all(f_c.subs(x, kk) < 0 for kk in range(8, 25))
     and all(f_c.subs(x, kk) >= 0 for kk in list(range(1, 8)) + list(range(25, 60))),
     "combinada (3): f(n) < 0 ⇔ 7 < n < 25 (entre las raíces, parábola abierta hacia arriba)",
     en=("respuestas:combinada", r"(3) $f(n) < 0 \iff 7 < n < 25$"))
V.ok(sp.expand(-f_c - (81 - (x - 16)**2)) == 0 and sp.expand(-f_c - (x - 7) * (25 - x)) == 0
     and all(-f_c.subs(x, kk) > 0 and (kk - 7) > 0 and (25 - kk) > 0 for kk in range(8, 25)),
     "combinada (3): −f(n) = 81 − (n − 16)² = (n − 7)(25 − n), producto de dos naturales positivos si 7 < n < 25",
     en=("respuestas:combinada", r"\M{-f(n) = 81 - (n - 16)^2 = (n - 7)(25 - n)}"))
neg_primos = {kk: -f_c.subs(x, kk) for kk in range(1, 5000) if f_c.subs(x, kk) < 0 and sp.isprime(-f_c.subs(x, kk))}
V.ok(neg_primos == {8: 17, 24: 17} and 1 * 17 == 17 and 17 * 1 == 17 and (8 - 7, 25 - 8) == (1, 17) and (24 - 7, 25 - 24) == (17, 1),
     "combinada (3): por fuerza bruta (1 ≤ n ≤ 5000) −f(n) es primo solo en n = 8 y n = 24, con 1·17 y 17·1",
     en=("respuestas:combinada", "$-f(n)$ es primo si"))
V.ok(6 + 26 == 8 + 24 == 32 == 2 * 16 and all(f_c.subs(x, 16 + k) == f_c.subs(x, 16 - k) for k in range(0, 15))
     and f_c.subs(x, 6) == f_c.subs(x, 26) == 19 and f_c.subs(x, 8) == f_c.subs(x, 24) == -17,
     "combinada: simetría respecto de x = 16: f(16 + k) = f(16 − k); 6 + 26 = 8 + 24 = 32 = 2·16",
     en=("respuestas:combinada", "Comprobación: $6 + 26"))
# La combinada usa de verdad los dos sub-temas: los datos son un vértice (sin factorización a la vista),
# y la respuesta exige factorizar y razonar sobre divisores de primos; ninguno de los dos sirve solo
V.ok(f_c != p_of and sp.Poly(f_c, x).all_coeffs() == [1, -32, 175] and sp.Poly(f_c, x).all_coeffs() != [1, -18, 77]
     and sp.discriminant(f_c, x) == 18**2 and (25 - 7) == 18 and sp.isprime(1 + 18) and sp.isprime(18 - 1),
     "combinada: f no es el trinomio del oficial; d = 18 con 1 + d = 19 y d − 1 = 17 primos (primos por ambos lados de las raíces)")
V.ok(_no_choca(-32, 175) and _no_choca(6, 26, 19) and _no_choca(8, 24, 17) and 5 not in (6, 26, 19, 8, 24, 17, -32, 175)
     and 5 not in primos_pos.values(),
     "combinada: ninguna respuesta (b = −32, c = 175; n = 6, 26, p = 19; n = 8, 24, p = 17) coincide con la clave de un oficial; ninguna vale 5 (la del oficial)")
V.ok({abs(w) for w in (-17, 19)} == {17, 19} and 8 in [kk for kk in range(1, 40) if sp.isprime(abs(f_c.subs(x, kk)))]
     and f_c.subs(x, 8) < 0 and 8 not in primos_pos and 24 not in primos_pos
     and sorted(kk for kk in range(1, 40) if sp.isprime(abs(f_c.subs(x, kk)))) == [6, 8, 24, 26],
     "combinada, «Si se obtuvo n = 6, 8, 24 y 26»: son los n con |f(n)| primo; con n = 8 y 24, f(n) = −17 no es positivo")

V.fin()
