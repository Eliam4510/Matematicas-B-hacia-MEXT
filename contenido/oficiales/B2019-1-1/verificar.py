"""Verificación de MEXT 2019 · Sección 1 · Pregunta 1 (B2019-1-1).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  3. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  4. la Discusión, la Trampa y las citas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from math import isqrt, prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
p, q = V.simbolos("p q")


def divisores(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def tau(n):
    return len(divisores(n))


def sigma(n):
    return sum(divisores(n))


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(2 + 0 + 1 + 9 == 12 and 12 % 3 == 0 and 2019 == 3 * 673,
     "2019: suma de cifras 12, múltiplo de 3, 2019 = 3 · 673", en=("solucion", "La suma de cifras es"))
V.ok(26**2 == 676 > 673 and 25**2 == 625 < 673 and list(sp.primerange(2, 26)) == [2, 3, 5, 7, 11, 13, 17, 19, 23],
     "26² = 676 > 673 y los primos hasta 25 son 2, 3, 5, 7, 11, 13, 17, 19, 23", en=("solucion", "basta probar los primos"))
V.ok(673 % 2 == 1 and 673 % 10 not in (0, 5) and 6 + 7 + 3 == 16 and 16 % 3 != 0 and 673 % 3 != 0 and 673 % 5 != 0,
     "673 no es divisible entre 2, 3 ni 5 (impar, cifras 6 + 7 + 3 = 16, no termina en 0 ni 5)",
     en=("solucion", "673 es impar"))
V.ok(7 * 96 + 1 == 673 == 11 * 61 + 2 == 13 * 51 + 10 and all(0 < r < d for r, d in [(1, 7), (2, 11), (10, 13)]),
     "673 = 7·96 + 1 = 11·61 + 2 = 13·51 + 10 (restos no nulos)", en=("solucion", "\\Ini{673}{= 7 \\cdot 96 + 1"))
V.ok(17 * 39 + 10 == 673 == 19 * 35 + 8 == 23 * 29 + 6 and all(0 < r < d for r, d in [(10, 17), (8, 19), (6, 23)]),
     "673 = 17·39 + 10 = 19·35 + 8 = 23·29 + 6 (restos no nulos)", en=("solucion", "\\Sig{= 17 \\cdot 39 + 10"))
V.ok(sp.isprime(673) and sp.isprime(3) and sp.factorint(2019) == {3: 1, 673: 1},
     "2019 = 3¹ · 673¹ con 3 y 673 primos distintos", en=("solucion", "$2019 = 3^1 \\cdot 673^1$"))
V.ok(divisores(2019) == [1, 3, 673, 2019] and sorted({3**b * 673**c for b in (0, 1) for c in (0, 1)}) == [1, 3, 673, 2019],
     "divisores de 2019: 3^b·673^c con b, c ∈ {0, 1} son 1, 3, 673, 2019", en=("solucion", "Los divisores son $3^b"))
V.ok(tau(2019) == (1 + 1) * (1 + 1) == 4, "τ(2019) = 4", en=("solucion", "\\tau(2019) = (1 + 1)(1 + 1) = 4"))
V.ok(sigma(2019) == (1 + 3) * (1 + 673) == 4 * 674 == 2696, "σ(2019) = 4 · 674 = 2696",
     en=("solucion", "\\sigma(2019) = (1 + 3)(1 + 673)"))
V.ok(1 + 3 + 673 + 2019 == 2696, "comprobación: 1 + 3 + 673 + 2019 = 2696", en=("solucion", "Comprobación: $1 + 3 + 673"))
V.clave([tau(2019), sigma(2019)])
V.ok(float(V.fila["puntos"]) == 5 + 5 and V.fila["pts_por_casilla"] == "5.0" and V.fila["casillas"] == "2",
     "nota de la respuesta: 5 puntos por casilla = los 10 del problema")

# =============================================================================================
# 2. Discusión
# =============================================================================================
V.ok(all(tau(a * b) == 4 and sigma(a * b) == (1 + a) * (1 + b)
         for a in sp.primerange(2, 30) for b in sp.primerange(2, 30) if a != b),
     "generalización: para primos distintos τ(pq) = 4 y σ(pq) = (1 + p)(1 + q)",
     en=("solucion", "\\tau(pq) = (1 + 1)(1 + 1) = 4"))
V.igual(1 + p + q + p * q, (1 + p) * (1 + q), "generalización: 1 + p + q + pq = (1 + p)(1 + q)",
        en=("solucion", "\\Ini{\\sigma(pq)}{= 1 + p + q + pq}"))
V.ok(all(tau(m * n) == tau(m) * tau(n) and sigma(m * n) == sigma(m) * sigma(n)
         for m in range(1, 40) for n in range(1, 40) if sp.gcd(m, n) == 1),
     "multiplicatividad: τ(uv) = τ(u)τ(v) y σ(uv) = σ(u)σ(v) si mcd(u, v) = 1 (u, v < 40)")
sol_tex0 = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok("si $u$ y $v$ no tienen factores primos comunes" in sol_tex0 and "Aquí $u = 3$ y $v = 673$" in sol_tex0
     and "si $m$ y $n$" not in sol_tex0,
     "notación: la multiplicatividad usa u, v (n ya designa el número completo en la Generalización)")
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(filas["B2014-1-5"]["enunciado"].replace("600", "2019") == filas["B2019-1-1"]["enunciado"]
     and any(e > 1 for e in sp.factorint(600).values()) and "\\VerProblema{B2014-1-5}" in sol_tex0
     and "1860" not in sol_tex0 and "24" not in sol_tex0.split("\\VerProblema{B2014-1-5}")[1][:200],
     "remisión: MEXT 2014 · 1-(5) tiene el mismo enunciado palabra por palabra con 600 = 2³·3·5² (algún exponente > 1); no se revela su clave")
V.ok("exponentes mayores que 1" not in sol_tex0 and "algún primo tiene exponente mayor que 1" in sol_tex0
     and sorted(sp.factorint(600).values()) == [1, 2, 3] and any(e == 1 for e in sp.factorint(600).values()),
     "remisión bien descrita: en 600 = 2³·3·5² el 3 tiene exponente 1, de modo que no todos los exponentes son mayores que 1")
V.ok(divisores(4) == [1, 2, 4] and tau(4) == 3 and tau(2) * tau(2) == 4 and tau(4) != tau(2) * tau(2),
     "sin coprimos falla: τ(4) = 3 ≠ 4 = τ(2)τ(2); los divisores de 4 son 1, 2, 4",
     en=("solucion", "\\tau(2 \\cdot 2) = \\tau(4) = 3"))
V.ok(tau(2**2) == 2 + 1 == 3, "τ(2²) = 2 + 1 = 3", en=("solucion", "\\tau(2^2) = 2 + 1 = 3"))
# Método directo y general
# El método directo no repite las cuentas de la Solución (es el mismo camino): solo lo describe
_md = sol_tex0[sol_tex0.index("\\begin{MetodoDirecto}"):sol_tex0.index("\\end{MetodoDirecto}")]
V.ok(2019 == 3 * 673 and sp.isprime(673) and all(673 % q != 0 for q in sp.primerange(2, 24)) and 26**2 == 676 > 673
     and list(sp.primerange(2, 26))[-1] == 23 and "\\F{" not in _md and "probar los primos hasta 23" in _md
     and "la fórmula exige factores primos" in _md and tau(2019) == 2 * 2 and sigma(2019) == 4 * 674 == 2696
     and "sin listar los divisores ni la comprobación final" in _md and "lista final" not in _md,
     "método directo: es el camino de la Solución (factorizar, primos hasta 23, τ y σ) sin listar los divisores "
     "ni la comprobación final (dice qué omite); sin cuentas repetidas; 673 primo y τ = 4, σ = 2696")
V.ok(44**2 == 1936 < 2019 < 2025 == 45**2 and isqrt(2019) == 44
     and all(min(d, 2019 // d) <= 44 for d in divisores(2019)),
     "método general: 44² = 1936 < 2019 < 2025 = 45²; en cada par el menor es ≤ 44",
     en=("solucion", "$44^2 = 1936 < 2019 < 2025 = 45^2$"))
V.ok([q for q in sp.primerange(2, 44) if 2019 % q == 0] == [3] and 9 * 224 + 3 == 2019 and 2019 % 9 == 3
     and list(sp.primerange(2, 45))[-1] == 43,
     "método general: entre los primos hasta 43 solo 3 divide a 2019; 2019 = 9·224 + 3",
     en=("solucion", "Entre los primos hasta 43"))
V.ok([d for d in range(1, 45) if 2019 % d == 0] == [1, 3] and (3, 673) == (3, 2019 // 3) and tau(2019) == 4
     and sigma(2019) == 2696,
     "método general: solo d = 1 y d = 3; pares (1, 2019) y (3, 673); τ = 4 y σ = 2696",
     en=("solucion", "Luego $d = 1$ o $d = 3$"))
# Trampa
_tr = sol_tex0[sol_tex0.index("\\begin{Trampa}"):sol_tex0.index("\\end{Trampa}")]
V.ok("prueba de 673" not in _tr and "$\\sigma(n) \\ge n + 1 = 2020$" in _tr and "$\\tau = 2$ solo ocurre si $n$ es primo" in _tr,
     "Trampa: la Comprobación detecta solo el error declarado (σ ≥ n + 1 y τ = 2 solo en primos), sin añadir otra comprobación (la de 673)")
V.ok(3 + 673 == 676 and 676 + 1 + 2019 == 2696 and 2019 + 1 == 2020 and 676 < 2020
     and sp.isprime(2019) is False and tau(2019) != 2 and all(tau(n) == 2 for n in sp.primerange(2, 100)),
     "Trampa: 3 + 673 = 676; 676 + 1 + 2019 = 2696; σ ≥ n + 1 = 2020 > 676; τ = 2 solo para primos y 2019 no lo es")
V.ok(all(tau(n) > 2 for n in range(4, 200) if not sp.isprime(n)) and all(sigma(n) >= n + 1 for n in range(2, 200)),
     "Trampa, comprobación: τ(n) = 2 ⇒ n primo; σ(n) ≥ n + 1")

# =============================================================================================
# 3. Prácticas y soluciones
# =============================================================================================
# Gemela
V.ok(2 + 0 > 0 and 1 + 0 + 0 + 3 == 4 and 4 % 3 != 0 and 1003 % 2 == 1 and 1003 % 5 != 0,
     "gemela: 1003 no es divisible entre 2, 3 ni 5", en=("respuestas", "1003 es impar"))
V.ok(7 * 143 + 2 == 1003 == 11 * 91 + 2 == 13 * 77 + 2 == 17 * 59 and sp.factorint(1003) == {17: 1, 59: 1},
     "gemela: 1003 = 7·143 + 2 = 11·91 + 2 = 13·77 + 2 = 17·59", en=("respuestas", "\\Ini{1003}{= 7 \\cdot 143 + 2"))
V.ok(17 * 59 == 1003, "gemela: 17 · 59 = 1003", en=("respuestas", "\\Sig{= 17 \\cdot 59}"))
V.ok(sp.isprime(59) and 8**2 == 64 > 59 and 59 == 7 * 8 + 3 and 59 % 2 == 1 and 5 + 9 == 14 and 14 % 3 != 0 and 59 % 5 != 0,
     "gemela: 59 es primo (8² = 64 > 59; 59 = 7·8 + 3; no lo dividen 2, 3, 5)", en=("respuestas", "59 es primo"))
V.ok(tau(1003) == 4 and sigma(1003) == (1 + 17) * (1 + 59) == 18 * 60 == 1080,
     "gemela: τ(1003) = 4, σ(1003) = 18 · 60 = 1080", en=[("respuestas", "\\tau(1003) = (1 + 1)(1 + 1) = 4"),
                                                      ("respuestas", "\\sigma(1003) = (1 + 17)(1 + 59)")])
V.ok(1 + 17 + 59 + 1003 == 1080, "gemela: 1 + 17 + 59 + 1003 = 1080", en=("respuestas", "Comprobación: $1 + 17 + 59"))
V.ok((tau(1003), sigma(1003)) != (tau(2019), sigma(2019)) and sp.factorint(1003) != sp.factorint(2019),
     "gemela: respuesta ① 4 ② 1080, distinta de la del oficial (4, 2696)")

# Variación (exponente 2, n = 9p)
V.ok(all(sigma(9 * pr) == 13 * (1 + pr) == (1 + 3 + 9) * (1 + pr) for pr in sp.primerange(2, 300) if pr != 3),
     "variación: σ(9p) = (1 + 3 + 9)(1 + p) = 13(1 + p) para primos p ≠ 3",
     en=("respuestas", "\\sigma(n) = (1 + 3 + 9)(1 + p) = 13(1 + p)"))
sol_v = [pr for pr in sp.primerange(2, 2000) if pr != 3 and sigma(9 * pr) == 104]
V.ok(sol_v == [7] and sp.solve(sp.Eq(13 * (1 + p), 104), p) == [7] and sigma(9 * 3) != 104,
     "variación: 13(1 + p) = 104 ⇔ p = 7, única solución prima", en=("respuestas", "13(1 + p) = 104 \\iff"))
V.ok(sp.isprime(7) and 7 != 3, "variación: 7 es primo y distinto de 3", en=("respuestas", "7 es primo y distinto de 3"))
V.ok(9 * 7 == 63 and tau(63) == (2 + 1) * (1 + 1) == 6 and sigma(63) == 104 and sp.factorint(63) == {3: 2, 7: 1},
     "variación: n = 63 = 3²·7, τ(63) = 6, σ(63) = 104", en=("respuestas", "n = 9 \\cdot 7 = 63"))
V.ok(divisores(63) == [1, 3, 7, 9, 21, 63] and 1 + 3 + 7 + 9 + 21 + 63 == 104,
     "variación: 1 + 3 + 7 + 9 + 21 + 63 = 104", en=("respuestas", "Comprobación: $1 + 3 + 7 + 9 + 21 + 63"))
V.ok(sp.Rational(104, 10) == sp.Rational(52, 5) and not sp.Rational(104, 10).is_integer and 1 + 9 == 10 and 1 + 3 + 9 == 13,
     "variación, «Si se obtuvo 1 + p = 10.4»: (1 + 9)(1 + p) = 104 no da un entero; el factor correcto es 13")
V.ok((tau(63), sigma(63)) != (4, 2696) and (6, 104) != (24, 1860) and 7 != 5,
     "variación: la respuesta (p = 7, n = 63, τ = 6) no es la de ningún oficial del sub-tema")

# Transferencia (n = 1309: la gemela no deja ver su factorización con 7·143, 11·91 y 13·77)
V.ok(1309 % 2 == 1 and 1309 % 10 not in (0, 5) and 1 + 3 + 0 + 9 == 13 and 1309 % 3 != 0,
     "transferencia: 1309 no es divisible entre 2, 3 ni 5", en=("respuestas", "1309 es impar"))
V.ok(7 * 187 == 1309 and 11 * 17 == 187 and sp.factorint(1309) == {7: 1, 11: 1, 17: 1},
     "transferencia: 1309 = 7·187 = 7·11·17", en=("respuestas", "\\Ini[(1)]{1309}{= 7 \\cdot 187"))
V.ok(tau(1309) == 8 == (1 + 1) * (1 + 1) * (1 + 1), "transferencia: τ(1309) = 8",
     en=("respuestas", "\\tau(1309) = (1 + 1)(1 + 1)(1 + 1) = 8"))
disp = [f for f in divisores(1309) if f >= 2 and 1309 // f >= 2]
V.ok(len(disp) == 6 and set(divisores(1309)) - set(disp) == {1, 1309},
     "transferencia: f = 1 y f = 1309 son los únicos descartados", en=("respuestas", "$f = 1$ y $f = 1309$ dan"))
V.ok(8 - 2 == 6 == len(disp), "transferencia: 8 − 2 = 6 arreglos", en=("respuestas", "\\M{8 - 2 = 6}"))
V.ok(sigma(1309) == (1 + 7) * (1 + 11) * (1 + 17) == 8 * 12 * 18 == 1728 and 8 * 12 == 96 and 96 * 18 == 1728,
     "transferencia: σ(1309) = 8·12·18 = 1728",
     en=[("respuestas", "\\Ini[(2)]{\\sigma(1309)}"), ("respuestas", "\\Sig{= 8 \\cdot 12 \\cdot 18 = 1728}")])
V.ok(1728 - 1 - 1309 == 418 == sum(disp), "transferencia: 1728 − 1 − 1309 = 418", en=("respuestas", "1728 - 1 - 1309 = 418"))
V.ok(sorted(disp) == [7, 11, 17, 77, 119, 187] and 7 + 11 + 17 + 77 + 119 + 187 == 418,
     "transferencia: 7 + 11 + 17 + 77 + 119 + 187 = 418", en=("respuestas", "Comprobación: $7 + 11 + 17"))
res_tex = (V.carpeta / "respuestas.tex").read_text(encoding="utf-8")
gem = res_tex[res_tex.index("{gemela}"):res_tex.index("{variacion}")]
V.ok(all(str(x) not in gem for x in (1309, 187, 119)) and 1309 % 143 != 0 and 1309 % 91 != 0 and 1309 % 77 == 0,
     "transferencia: la solución de la gemela (restos con 143, 91 y 77) no deja ver la factorización completa de 1309")
V.ok((len(disp), sum(disp)) != (4, 2696) and (6, 342) != (tau(2019), sigma(2019)),
     "ninguna práctica da la respuesta del oficial (4, 2696)")

# =============================================================================================
# 3b. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
import re as _re  # noqa: E402

t, = V.simbolos("t")


def _claves_oficiales():
    """Claves de todos los oficiales como listas de cadenas (la columna `clave` de problemas.csv)."""
    return {i: [c.strip() for c in f["clave"].split("|")] for i, f in filas.items()}


def _no_choca(*valores):
    """La respuesta (lista de valores impresos) no es la clave completa de ningún oficial,
    ni contiene la clave completa de uno de varias casillas."""
    mias = [str(sp.nsimplify(v)) for v in valores]
    for i, k in _claves_oficiales().items():
        if len(k) == 1 and len(mias) == 1 and k == mias:
            return False
        if len(k) >= 2 and all(c in mias for c in k):
            return False
    return True


def factorizaciones(m, minimo=2):
    """Todas las formas de escribir m como producto no decreciente de enteros >= 2."""
    res = [[m]] if m >= minimo else []
    for f in range(minimo, int(m**0.5) + 1):
        if m % f == 0:
            res += [[f] + r for r in factorizaciones(m // f, f)]
    return res


# --- Combinada (d): ALG.DIV con CUA.VIETA --------------------------------------------------
V.ok(all(sigma(a * b) == 1 + a + b + a * b == (1 + a) * (1 + b)
         for a in sp.primerange(2, 40) for b in sp.primerange(2, 40) if a != b),
     "combinada: σ(pq) = 1 + p + q + pq = (1 + p)(1 + q) para primos distintos (p, q < 40)",
     en=("respuestas:combinada", r"\Ini{\sigma(pq)}{= 1 + p + q + pq}"))
s_pq = sp.solve(sp.Eq(1 + t + 9991, 10192), t)
V.ok(s_pq == [200] and 10192 - 1 - 9991 == 200,
     "combinada: 10192 = 1 + (p + q) + 9991 ⇔ p + q = 200",
     en=("respuestas:combinada", r"\M{10192 = 1 + (p + q) + 9991}"))
raices = sp.solve(sp.Eq(t**2 - 200 * t + 9991, 0), t)
V.ok(sorted(raices) == [97, 103] and sum(raices) == 200 and sp.prod(raices) == 9991,
     "combinada: las raíces de t² − 200t + 9991 = 0 son 97 y 103 (suma 200, producto 9991)",
     en=("respuestas:combinada", r"son las raíces de \M{t^2 - 200t + 9991 = 0}"))
V.ok(100**2 - 9991 == 9 and sp.solve(sp.Eq((t - 100)**2, 9), t) == [97, 103]
     and sp.solve(sp.Eq(t**2 - 200 * t + 9991, 0), t) == [97, 103],
     "combinada: discriminante reducido 100² − 9991 = 9 y t = 100 ± 3",
     en=("respuestas:combinada", r"\M{t = 100 \pm \sqrt{100^2 - 9991}"))
V.ok(sorted(raices) == [100 - 3, 100 + 3] == [97, 103],
     "combinada: raíces 97 y 103, con p < q: p = 97 y q = 103",
     en=("respuestas:combinada", "Raíces $t = 97$"))
V.ok(sp.isprime(97) and sp.isprime(103) and 97 % 2 == 1 and 103 % 2 == 1 and 97 % 10 not in (0, 5) and 103 % 10 not in (0, 5)
     and 9 + 7 == 16 and 16 % 3 != 0 and 1 + 0 + 3 == 4 and 4 % 3 != 0
     and 7 * 13 + 6 == 97 and 7 * 14 + 5 == 103 and 11**2 == 121 > 103
     and list(sp.primerange(2, 11)) == [2, 3, 5, 7],
     "combinada: 97 y 103 son primos (no los dividen 2, 3, 5 ni 7; 97 = 7·13 + 6, 103 = 7·14 + 5; 11² = 121 > 103)",
     en=("respuestas:combinada", "97 y 103 son primos"))
V.ok(97 * 103 == 9991 and (1 + 97) * (1 + 103) == 98 * 104 == 10192 == sigma(9991) and tau(9991) == 4,
     "combinada: comprobación 97 · 103 = 9991 y (1 + 97)(1 + 103) = 98 · 104 = 10192 = σ(9991)",
     en=("respuestas:combinada", r"Comprobación: $97 \cdot 103 = 9991$"))
pares_c = [(a, 9991 // a) for a in sp.primerange(2, 9991) if 9991 % a == 0 and sp.isprime(9991 // a) and a < 9991 // a
           and sigma(9991) == 10192]
V.ok(pares_c == [(97, 103)] and [a for a in sp.primerange(2, 100) if 9991 % a == 0] == [97],
     "combinada: (97, 103) es el único par de primos p < q con pq = 9991")
V.ok(len(list(sp.primerange(2, 97))) == 24 and all(9991 % a != 0 for a in sp.primerange(2, 97)),
     "combinada: antes del 97 hay 24 primos y ninguno divide a 9991 (la prueba primo a primo sería larga)")
V.ok(100**2 - 3**2 == 9991 and (100 - 3) * (100 + 3) == 9991 and 10000 - 9991 == 9 == 3**2,
     "combinada: el discriminante reducido 10000 − 9991 = 9 es la diferencia de cuadrados 9991 = 100² − 3² = 97 · 103",
     en=[("respuestas:combinada", r"9991 = 100^2 - 3^2"),
         ("respuestas:combinada", r"9991 = (100 - 3)(100 + 3) = 97 \cdot 103")])
V.ok(sigma(9991) != sigma(1003) and (97, 103) != (17, 59) and _no_choca(97, 103),
     "combinada: la respuesta (97, 103) no es la de la gemela ni la de ningún oficial")
V.ok(10192 - 9991 == 201 and 201**2 - 4 * 9991 == 437 and sp.factorint(437) == {19: 1, 23: 1}
     and sp.sqrt(437).is_integer is False,
     "combinada, «Si se obtuvo p + q = 201»: 201² − 4·9991 = 437 = 19·23, no es un cuadrado",
     en=("respuestas:combinada", "437"))

# --- Inversa (e): τ(n) = 3 → forma de n; σ dada → primo ---------------------------------------
V.ok([n for n in range(1, 151) if tau(n) == 3] == [4, 9, 25, 49, 121]
     and [n for n in range(1, 151) if tau(n) == 3] == [pr**2 for pr in sp.primerange(2, 13)]
     and all(tau(n) == 3 for n in (4, 9, 25, 49, 121)),
     "inversa (1): los n ≤ 150 con τ(n) = 3 son exactamente 4, 9, 25, 49, 121 = p² con p primo ≤ 12",
     en=("respuestas:inversa", r"\M{n = 4,\ 9,\ 25,\ 49,\ 121}"))
V.ok(all(tau(n) == prod(e + 1 for e in sp.factorint(n).values()) for n in range(2, 300))
     and all(f >= 2 for n in range(2, 300) for f in [e + 1 for e in sp.factorint(n).values()]),
     "inversa (1): τ(n) = (a₁ + 1)⋯(a_k + 1) con cada factor ≥ 2 (n < 300)",
     en=("respuestas:inversa", r"$n = p_1^{a_1} \cdots p_k^{a_k}$ tiene"))
V.ok(all((tau(n) == 3) == (prod(e + 1 for e in sp.factorint(n).values()) == 3) for n in range(2, 3000)),
     "inversa (1): la condición τ(n) = 3 equivale a (a₁ + 1)⋯(a_k + 1) = 3 (n < 3000)",
     en=("respuestas:inversa", r"\M{(a_1 + 1) \cdots (a_k + 1) = 3}"))
V.ok(factorizaciones(3) == [[3]] and all(len(f) >= 2 and prod(f) >= 4 for m in range(4, 40) for f in factorizaciones(m) if len(f) >= 2),
     "inversa (1): 3 solo se escribe como un producto de enteros ≥ 2 de una manera, [3]; todo producto de dos o más factores ≥ 2 vale al menos 4",
     en=("respuestas:inversa", "hay un solo factor"))
V.ok(all(sp.factorint(n) == {list(sp.factorint(n))[0]: 2} and sp.isprime(list(sp.factorint(n))[0])
         for n in range(2, 5000) if tau(n) == 3)
     and all(tau(pr**2) == 3 for pr in sp.primerange(2, 70)),
     "inversa (1): τ(n) = 3 obliga a n = p² con p primo, y todo p² tiene 3 divisores (n < 5000)",
     en=("respuestas:inversa", "Luego $n = p^2$"))
V.ok(all(sp.factorint(n) == {pr: 2} for n, pr in ((4, 2), (9, 3), (25, 5), (49, 7), (121, 11), (169, 13))),
     "inversa (1): con a₁ = 2, n = p² (4, 9, 25, 49, 121 y 169 son los cuadrados de 2, 3, 5, 7, 11 y 13)",
     en=[("respuestas:inversa", "$n = p^2$ por (1)"), ("respuestas:inversa", "Luego $n = p^2$, con $p$ primo")])
V.ok(12**2 == 144 <= 150 < 169 == 13**2 and list(sp.primerange(2, 13)) == [2, 3, 5, 7, 11]
     and [pr for pr in sp.primerange(2, 20) if pr**2 <= 150] == [2, 3, 5, 7, 11],
     "inversa (1): p² ≤ 150 ⇔ p ≤ 12; los primos hasta 12 son 2, 3, 5, 7, 11",
     en=("respuestas:inversa", r"\M{p^2 \le 150 \iff p \le 12}"))
V.ok(divisores(4) == [1, 2, 4] and divisores(121) == [1, 11, 121],
     "inversa (1): los divisores de 4 son 1, 2, 4 y los de 121 son 1, 11, 121",
     en=("respuestas:inversa", "los divisores de 4 son"))
V.ok(tau(16) == 5 and tau(36) == 9 and all(tau(pr) == 2 for pr in sp.primerange(2, 100)) and 16 != 36,
     "inversa (1): τ de un primo es 2, τ(16) = 5, τ(36) = 9",
     en=("respuestas:inversa", "Ni un primo"))
V.ok(sp.expand((p - 13) * (p + 14) - (p**2 + p - 182)) == 0 and 13 * 14 == 182 and 14 - 13 == 1,
     "inversa (2): p² + p − 182 = (p − 13)(p + 14), pues 13·14 = 182 y 14 − 13 = 1",
     en=("respuestas:inversa", r"\M{p^2 + p - 182 = (p - 13)(p + 14)}"))
V.ok(sp.expand(1 + p + p**2 - 183 - (p**2 + p - 182)) == 0 and sp.solve(sp.Eq(1 + p + p**2, 183), p) == [-14, 13],
     "inversa (2): 1 + p + p² = 183 ⇔ p² + p − 182 = 0, con raíces −14 y 13",
     en=("respuestas:inversa", r"\M{1 + p + p^2 = 183 \iff"))
V.ok(sp.solve(sp.Eq(p**2 + p - 182, 0), p) == [-14, 13] and [r for r in sp.solve(sp.Eq(p**2 + p - 182, 0), p) if r > 0] == [13],
     "inversa (2): p = 13 porque la otra raíz, −14, no es positiva",
     en=("respuestas:inversa", "$p = 13$, porque"))
V.ok(divisores(169) == [1, 13, 169] and 13**2 == 169 and sp.isprime(13) and 13 % 2 != 0 and 1 + 3 == 4 and 4 % 3 != 0 and 4**2 == 16 > 13,
     "inversa (2): 13 es primo y 13² = 169 tiene tres divisores",
     en=("respuestas:inversa", "13 es primo y"))
V.ok(1 + 13 + 169 == 183 == sigma(169),
     "inversa (2): comprobación 1 + 13 + 169 = 183",
     en=("respuestas:inversa", "Comprobación: $1 + 13 + 169"))
V.ok([n for n in range(1, 20000) if tau(n) == 3 and sigma(n) == 183] == [169]
     and all(1 + a_ + a_**2 < 1 + (a_ + 1) + (a_ + 1)**2 for a_ in range(1, 200)),
     "inversa (2): n = 169 es el único con τ(n) = 3 y σ(n) = 183 (n < 20000); 1 + p + p² es creciente")
V.ok(169 > 150 and 169 not in [n for n in range(1, 151) if tau(n) == 3] and tau(169) == 3,
     "inversa: la respuesta (2), 169, es independiente de la lista (1) (supera 150)")
V.ok(_no_choca(4, 9, 25, 49, 121) and _no_choca(169) and _no_choca(4, 9, 25, 49, 121, 169),
     "inversa: ninguna respuesta (4, 9, 25, 49, 121; 169) es la clave de un oficial")
V.ok(all(tau(pr) == 2 and pr**2 != pr for pr in (2, 3, 5, 7, 11)) and tau(121) == 3 and divisores(11) == [1, 11],
     "inversa, «Si se obtuvo 2, 3, 5, 7, 11»: son los primos p, que solo tienen los divisores 1 y p")


# =============================================================================================
# 4. Extensión (§8): renglones \F de la Solución frente al rango del nivel, o exceso justificado en meta.json
# =============================================================================================
import json  # noqa: E402
import re  # noqa: E402

RANGO_F = {1: (4, 8), 2: (6, 10), 3: (8, 14), 4: (12, 20), 5: (14, 24)}
sol_tex = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
bloque = sol_tex[sol_tex.index("\\begin{Solucion}"):sol_tex.index("\\end{Solucion}")]
n_f = len(re.findall(r"^\s*\\F\{", bloque, flags=re.M))
nivel = int(V.fila["dificultad"])
lo, hi = RANGO_F[nivel]
notas = json.loads((V.carpeta / "meta.json").read_text(encoding="utf-8"))["notas"]
prueba_673 = [ln for ln in bloque.splitlines() if "673" in ln and ("primo" in ln or "\\cdot 96" in ln or "\\cdot 39" in ln)]
V.ok(lo <= n_f <= hi or (f"{n_f} renglones" in notas and f"{lo}–{hi}" in notas),
     f"extensión: la Solución tiene {n_f} renglones \\F (nivel {nivel}: {lo}–{hi}); el exceso está justificado en meta.json")
V.ok(n_f - hi <= 2 and len(prueba_673) >= 4 and "Comprobación: $1 + 3 + 673" in bloque,
     "extensión: el exceso (≤ 2 renglones) se debe a la prueba de que 673 es primo y al renglón de comprobación")

V.fin()
