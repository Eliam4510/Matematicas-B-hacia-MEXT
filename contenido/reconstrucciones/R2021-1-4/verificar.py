"""Verificación de R3 · MEXT 2021 · Sección 1 · Pregunta 4 (R2021-1-4), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con cada casilla obtenida por una búsqueda independiente (el menor entero k con k² > 2021 y el
     menor divisor mayor que 1), no copiada de la solución;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (primalidad, unicidad de los primos
     divisores, cota de los primos que se prueban);
  3. la Discusión (método de Fermat con sus hipótesis y contraejemplos, división de prueba, cota p² ≤ q), la
     Trampa, «Lo que te llevas» con un contraejemplo por hipótesis y las citas a otros problemas, contra su
     clave oficial;
  4. la práctica gemela: misma estructura (número impar a 4 de un cuadrado perfecto con los dos factores de la
     diferencia de cuadrados primos), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor
     impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2021-1-4/verificar.py      (código de salida 0 = verde)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, m, s, n = V.simbolos("x m s n")
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def menor_entero_mayor_que_raiz(N):
    """El menor entero k con k > √N, buscado sin raíces: k² > N equivale a k > √N para k ≥ 0."""
    k = 0
    while k * k <= N:
        k += 1
    return k


def menor_divisor_primo(N):
    """El menor divisor de N mayor que 1, que es primo; búsqueda directa."""
    d = 2
    while N % d:
        d += 1
    return d


def es_cuadrado(N):
    return N >= 0 and math.isqrt(N) ** 2 == N


def primos_hasta(L):
    return list(sp.primerange(2, L + 1))


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
N = 2021
V.ok(44**2 == 1936 < N < 2025 == 45**2 and 44 < sp.sqrt(N) < 45 and sp.sqrt(N).is_irrational,
     "44² = 1936 < 2021 < 2025 = 45² y √2021 no es entero",
     en=("solucion", "44 < \\sqrt{2021} < 45"))
c1 = menor_entero_mayor_que_raiz(N)
V.ok(c1 == 45 == math.isqrt(N) + 1 and c1 > sp.sqrt(N) and (c1 - 1) < sp.sqrt(N),
     "casilla ①: 45 es el menor entero mayor que √2021 (44 queda por debajo de la raíz)",
     en=("solucion", "Casilla \\cnum{1}: $45$"))
V.ok(45**2 - N == 4 == 2**2 and N == (45 - 2) * (45 + 2) == 43 * 47 and sp.factorint(N) == {43: 1, 47: 1},
     "2021 = 45² − 2² = (45 − 2)(45 + 2) = 43 · 47, con factorización en primos {43, 47}",
     en=("solucion", "2025 - 4 = 45^2 - 2^2"))
V.ok(43 == 2 * 21 + 1 == 3 * 14 + 1 == 5 * 8 + 3 and 47 == 2 * 23 + 1 == 3 * 15 + 2 == 5 * 9 + 2
     and all(43 % p and 47 % p for p in (2, 3, 5)),
     "43 y 47 no son múltiplos de 2, 3 ni 5 (restos no nulos)",
     en=[("solucion", "2 \\cdot 21 + 1 = 3 \\cdot 14 + 1 = 5 \\cdot 8 + 3"),
         ("solucion", "2 \\cdot 23 + 1 = 3 \\cdot 15 + 2 = 5 \\cdot 9 + 2")])
V.ok([p for p in primos_hasta(47) if p * p <= 47] == [2, 3, 5] and 7**2 == 49 > 47 > 43
     and sp.isprime(43) and sp.isprime(47),
     "los primos p con p² ≤ 47 son 2, 3 y 5 (7² = 49 > 47) y 43 y 47 son primos",
     en=("solucion", "$7^2 = 49 > 47$: basta probar"))
V.ok(sp.primefactors(N) == [43, 47]
     and all(((43 * 47) % p == 0) == (43 % p == 0 or 47 % p == 0) for p in primos_hasta(N)),
     "un primo divide a 43 · 47 si y solo si divide a 43 o a 47: los únicos primos divisores son 43 y 47",
     en=("solucion", "Si un primo $p$ divide a $43 \\cdot 47$"))
c2 = menor_divisor_primo(N)
V.ok(c2 == 43 == min(sp.primefactors(N)) and sp.isprime(c2) and c2 < 47,
     "casilla ②: el menor divisor de 2021 mayor que 1 es 43, y es primo",
     en=("solucion", "Casilla \\cnum{2}: $43$"))
V.clave([c1, c2])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: método de Fermat
V.ok(sp.expand((m - s) * (m + s) - (m**2 - s**2)) == 0
     and sp.expand(((n + 1) / 2)**2 - ((n - 1) / 2)**2 - n) == 0,
     "generalización: m² − s² = (m − s)(m + s), y con m = (n + 1)/2, s = (n − 1)/2 se cumple m² − s² = n")
# Hipótesis «n impar»: para todo impar de 3 a 4001 la búsqueda desde el menor m con m² > n termina y da n = (m−s)(m+s)
ok_fermat, ok_par = True, True
for N_ in range(3, 4002, 2):
    m_ = menor_entero_mayor_que_raiz(N_)
    ok_fermat &= (m_ - 1) ** 2 <= N_ < m_**2
    while not es_cuadrado(m_**2 - N_):
        m_ += 1
    s_ = math.isqrt(m_**2 - N_)
    ok_fermat &= m_ <= (N_ + 1) // 2 and N_ == (m_ - s_) * (m_ + s_)
for N_ in range(2, 4002, 2):
    ok_par &= menor_divisor_primo(N_) == 2
V.ok(ok_fermat, "generalización: para todo n impar de 3 a 4001, el menor m con m² > n cumple (m − 1)² ≤ n < m², "
     "y la búsqueda m, m + 1, … termina a lo sumo en m = (n + 1)/2 con n = (m − s)(m + s)")
# Prueba general de «el m de partida no pasa de (n + 1)/2»: con u = √n, el m de partida es ⌊u⌋ + 1 ≤ u + 1, y
# u + 1 ≤ (u² + 1)/2 equivale a (u − 1)² ≥ 2, que con u > 0 es u ≥ 1 + √2, es decir, n ≥ 3 + 2√2 ≈ 5.83.
# Todo impar n ≥ 7 cae ahí; n = 3 y n = 5 se comprueban aparte. Como n es impar, (n + 1)/2 es entero y en él
# m² − n = ((n − 1)/2)² es un cuadrado, de modo que la búsqueda termina allí o antes.
u_ = sp.Symbol("u_", positive=True)
zona = sp.solve_univariate_inequality(u_ + 1 <= (u_**2 + 1) / 2, u_, relational=False).intersect(
    sp.Interval.open(0, sp.oo))   # u = √n > 0
equiv = sp.expand(2 * ((u_**2 + 1) / 2 - (u_ + 1)) - ((u_ - 1)**2 - 2)) == 0
umbral = sp.Interval(1 + sp.sqrt(2), sp.oo)
V.ok(equiv and zona == umbral and sp.expand((1 + sp.sqrt(2))**2) == 3 + 2 * sp.sqrt(2)
     and (sp.Integer(7) - (3 + 2 * sp.sqrt(2))).is_positive and (3 + 2 * sp.sqrt(2) - 5).is_positive
     and sp.sqrt(7) in zona
     and all(menor_entero_mayor_que_raiz(k) <= (k + 1) // 2 for k in (3, 5))
     and menor_entero_mayor_que_raiz(3) == 2 and menor_entero_mayor_que_raiz(5) == 3
     and sp.expand(((n + 1) / 2)**2 - n - ((n - 1) / 2)**2) == 0,
     "generalización, prueba general: el m de partida es ⌊√n⌋ + 1 ≤ √n + 1, y √n + 1 ≤ (n + 1)/2 equivale a "
     "(√n − 1)² ≥ 2, es decir, n ≥ 3 + 2√2 ≈ 5.83, que cumple todo impar n ≥ 7; para n = 3 y n = 5 el m de partida "
     "es 2 y 3, igual a (n + 1)/2; y en m = (n + 1)/2 se tiene m² − n = ((n − 1)/2)², un cuadrado")
# Hipótesis «n ≥ 3»: con n = 1 el m inicial es 2 > (n + 1)/2 = 1, y m² − 1 queda estrictamente entre (m − 1)² y m²
# para todo m ≥ 2, así que la búsqueda no llega nunca a un cuadrado
t_ = sp.Symbol("t_", integer=True, nonnegative=True)   # m = t + 2 recorre todos los enteros m ≥ 2
m_t = t_ + 2
m1 = menor_entero_mayor_que_raiz(1)
V.ok(m1 == 2 > sp.Rational(1 + 1, 2)
     and sp.expand((m_t**2 - 1) - (m_t - 1)**2).is_positive and sp.expand(m_t**2 - (m_t**2 - 1)).is_positive
     and all(not es_cuadrado(k * k - 1) for k in range(m1, 20001)),
     "generalización, hipótesis n ≥ 3: con n = 1 el menor m con m² > 1 es 2 > (n + 1)/2 = 1, y para todo m ≥ 2 "
     "se tiene (m − 1)² < m² − 1 < m² (diferencias 2(m − 1) > 0 y 1), de modo que m² − 1 nunca es un cuadrado")
V.ok(ok_par and menor_divisor_primo(2022) == 2, "generalización: si n es par, el menor primo divisor es 2 (n = 2 a 4000)")
V.ok((45 - 1)**2 <= N < 45**2 and N == 45**2 - 2**2 and es_cuadrado(45**2 - N),
     "generalización, caso del problema: m = 45 cumple (m − 1)² ≤ 2021 < m² y m² − n = 4 = 2²")
# Hipótesis 1 (m² − n cuadrado con m pequeño): 2019 = 3 · 673
o19 = OFICIALES["B2019-1-1"]
V.ok("2019" in o19["enunciado"] and o19["clave"].replace(" ", "") == "4|2696",
     "cita B2019-1-1: el número es 2019 (clave oficial 4 y 2696)")
m0 = menor_entero_mayor_que_raiz(2019)
mf = m0
while not es_cuadrado(mf**2 - 2019):
    mf += 1
V.ok(m0 == 45 and 45**2 - 2019 == 6 and not es_cuadrado(6) and mf == 338 and 338**2 - 2019 == 335**2
     and sp.factorint(2019) == {3: 1, 673: 1} and mf == (3 + 673) // 2,
     "hipótesis 1: para 2019, 45² − 2019 = 6 no es cuadrado y el primer m con m² − 2019 cuadrado es 338 "
     "(338² − 2019 = 335², que da 3 · 673): la diferencia de cuadrados no ahorra nada",
     en=("solucion", "no es un cuadrado, y el primer $m$ que lo logra"))
# Hipótesis 2 (factores primos): 2009 = 41 · 49
V.ok(2009 == 45**2 - 4**2 == (45 - 4) * (45 + 4) == 41 * 49 and sp.factorint(2009) == {7: 2, 41: 1},
     "hipótesis 2: 2009 = 45² − 4² = (45 − 4)(45 + 4) = 41 · 49 = 7² · 41",
     en=[("solucion", "45^2 - 4^2 = (45 - 4)(45 + 4) = 41 \\cdot 49")])
V.ok(sp.isprime(41) and not sp.isprime(49) and 49 == 7**2 and 2009 == 7**2 * 41,
     "hipótesis 2: m − s = 41 es primo, pero m + s = 49 = 7² no lo es",
     en=("solucion", "$m - s = 41$ es primo, pero"))
V.ok(menor_divisor_primo(2009) == 7 and 7 < 41 and min(sp.primefactors(2009)) != 41,
     "hipótesis 2: el menor primo divisor de 2009 es 7, no m − s = 41",
     en=("solucion", "El menor primo que divide a $2009$ es $7$"))

# 2.2 Método directo y método general
V.ok(45**2 - N == 4 == 2**2 and N == 43 * 47 and sp.isprime(43) and sp.isprime(47) and menor_divisor_primo(N) == 43,
     "método directo: 45² − 2021 = 2², 2021 = 43 · 47 con 43 y 47 primos, y el menor primo divisor es 43")
cota = [p for p in primos_hasta(60) if p * p <= N]
V.ok(math.isqrt(N) == 44 and not sp.isprime(44) and max(cota) == 43 and len(cota) == 14 and 45**2 > N,
     "método general: p² ≤ 2021 < 45² da p ≤ 44, y como 44 no es primo p ≤ 43; los candidatos son los 14 primos hasta 43")
divs = [(p, N // p, N % p) for p in cota]
V.ok(all(r != 0 for p, q, r in divs if p < 43) and divs[-1] == (43, 47, 0) and len(divs) == 14
     and [d[2] for d in divs] == [1, 2, 1, 5, 8, 6, 15, 7, 20, 20, 6, 23, 12, 0],
     "método general: los restos de dividir 2021 entre los primos hasta 43 son 1, 2, 1, 5, 8, 6, 15, 7, 20, 20, 6, 23, 12 y 0; "
     "el primero nulo es el de 43",
     en=[("solucion", "2 \\cdot 1010 + 1 = 3 \\cdot 673 + 2"), ("solucion", "= 7 \\cdot 288 + 5"),
         ("solucion", "= 17 \\cdot 118 + 15"), ("solucion", "= 29 \\cdot 69 + 20"),
         ("solucion", "= 41 \\cdot 49 + 12 = 43 \\cdot 47 + 0")])

# 2.3 La matemática detrás
spf_ok = True
for q in range(4, 6001):
    if not sp.isprime(q):
        p = menor_divisor_primo(q)
        spf_ok &= p * p <= q and p <= q // p
V.ok(spf_ok, "el menor primo divisor p de un compuesto q cumple p ≤ q/p, es decir, p² ≤ q (q de 4 a 6000)")
V.ok(sp.isprime(2027) and menor_divisor_primo(2027) == 2027 and 2027**2 > 2027
     and 47**2 == 2209 > N and 47 in sp.primefactors(N),
     "hipótesis «compuesto»: si q = 2027 es primo, su único primo divisor es q y q² > q; "
     "y el otro primo divisor de 2021, 47, cumple 47² = 2209 > 2021",
     en=("solucion", "$47^2 = 2209 > 2021$"))
oB = OFICIALES["B2012-1-5"]
A_ = sp.Symbol("A_")
V.ok("n^2 - 18n + 77" in oB["enunciado"] and oB["clave"].strip() == "5"
     and sp.expand((n - 9)**2 - 2**2 - (n**2 - 18 * n + 77)) == 0
     and sp.expand((A_ - 2) * (A_ + 2) - (A_**2 - 2**2)) == 0
     and sp.expand(((n - 9) - 2) * ((n - 9) + 2) - (n - 7) * (n - 11)) == 0,
     "cita B2012-1-5: n² − 18n + 77 = (n − 9)² − 2², la diferencia de cuadrados A² − 2² con A = n − 9 (clave oficial 5)")
V.ok(menor_entero_mayor_que_raiz(2025) == 46 == math.isqrt(2025) + 1 and sp.sqrt(2025) == 45,
     "«mayor que» es estricto: para 2025 = 45², el menor entero mayor que √2025 = 45 es 46")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(round(float(sp.sqrt(N)), 2) == 44.96 and math.isqrt(N) == 44 and 44**2 == 1936 < N and 44 < sp.sqrt(N),
     "Trampa: √2021 ≈ 44.96 y su parte entera es 44, que queda por debajo de la raíz (44² = 1936 < 2021)")
V.ok(all(N % p != 0 for p in (2, 3, 5, 7)) and N == 2 * 1010 + 1 == 3 * 673 + 2 == 5 * 404 + 1 == 7 * 288 + 5
     and not sp.isprime(N),
     "Trampa: 2021 no es múltiplo de 2, 3, 5 ni 7, pero no es primo; la conclusión «2021 es primo» es falsa")
V.ok(cota[-1] == 43 and N % 43 == 0 and 7 < 43 and 43 * 47 == N,
     "Trampa: el criterio exige probar hasta 43 (el mayor primo con p² ≤ 2021), y 43 divide a 2021")

# =============================================================================================
# 4. Lo que te llevas (una comprobación y un contraejemplo por hipótesis)
# =============================================================================================
reg1 = all(menor_entero_mayor_que_raiz(k) == math.isqrt(k) + 1 and math.isqrt(k)**2 <= k < (math.isqrt(k) + 1)**2
           for k in range(1, 6001))
V.ok(reg1 and menor_entero_mayor_que_raiz(2025) == 46 and math.ceil(sp.sqrt(2025)) == 45 != 46,
     "regla 1: k² ≤ n < (k + 1)² da k + 1 para n de 1 a 6000, también con n = k² (el redondeo hacia arriba daría 45 "
     "para n = 2025, y el entero buscado es 46)")
# Hipótesis «k entero»: k = 89/2 cumple k² ≤ 2021 < (k + 1)², pero k + 1 = 91/2 no es el entero buscado (45)
k_ = sp.Rational(89, 2)
V.ok(k_**2 <= N < (k_ + 1)**2 and k_**2 == sp.Rational(7921, 4) and not (k_ + 1).is_integer
     and k_ + 1 != menor_entero_mayor_que_raiz(N) == 45,
     "regla 1, hipótesis «k entero»: k = 89/2 cumple 1980.25 ≤ 2021 < 2070.25 y k + 1 = 45.5 no es el menor "
     "entero mayor que √2021, que es 45")
V.ok(sp.expand((m - s) * (m + s) - m**2 + s**2) == 0 and sp.factorint(2009) == {7: 2, 41: 1}
     and min(sp.primefactors(2009)) == 7 != 41 and not sp.isprime(49)
     and min(sp.primefactors(N)) == 43 and sp.isprime(43) and sp.isprime(47),
     "regla 2: m² − s² = (m − s)(m + s); con factores primos (2021 = 43 · 47) el menor es el menor primo divisor; "
     "con un factor compuesto (2009 = 41 · 49) no")
V.ok(spf_ok and sp.isprime(2027) and menor_divisor_primo(2027)**2 > 2027,
     "regla 3: p² ≤ q para el menor primo divisor de todo compuesto q ≤ 6000; para el primo 2027 no se cumple")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
G = 1517
g1, g2 = menor_entero_mayor_que_raiz(G), menor_divisor_primo(G)
V.ok(G % 2 == 1 and not es_cuadrado(G) and G == 39**2 - 2**2 == 37 * 41 and sp.factorint(G) == {37: 1, 41: 1}
     and 45**2 - N == 39**2 - G == 4 and sp.isprime(37) and sp.isprime(41),
     "gemela: igual esqueleto que el problema: número impar a 4 = 2² del cuadrado perfecto siguiente "
     "(1521 − 1517 = 4 = 2025 − 2021), con los dos factores de la diferencia de cuadrados primos")
V.ok(38**2 == 1444 < G < 1521 == 39**2 and 38 < sp.sqrt(G) < 39 and g1 == 39 == math.isqrt(G) + 1,
     "gemela: 38² = 1444 < 1517 < 1521 = 39², y el menor entero mayor que √1517 es 39",
     en=("respuestas", "Casilla \\cnum{1}: $39$"))
V.ok(G == 1521 - 4 == 39**2 - 2**2 == (39 - 2) * (39 + 2) == 37 * 41,
     "gemela: 1517 = 39² − 2² = 37 · 41",
     en=("respuestas", "1521 - 4 = 39^2 - 2^2"))
V.ok(37 == 2 * 18 + 1 == 3 * 12 + 1 == 5 * 7 + 2 and 41 == 2 * 20 + 1 == 3 * 13 + 2 == 5 * 8 + 1
     and all(37 % p and 41 % p for p in (2, 3, 5)),
     "gemela: 37 y 41 no son múltiplos de 2, 3 ni 5 (restos no nulos)",
     en=[("respuestas", "2 \\cdot 18 + 1 = 3 \\cdot 12 + 1 = 5 \\cdot 7 + 2"),
         ("respuestas", "2 \\cdot 20 + 1 = 3 \\cdot 13 + 2 = 5 \\cdot 8 + 1")])
V.ok([p for p in primos_hasta(41) if p * p <= 41] == [2, 3, 5] and 7**2 == 49 > 41 and sp.isprime(37) and sp.isprime(41),
     "gemela: los primos p con p² ≤ 41 son 2, 3 y 5 y 37 y 41 son primos",
     en=("respuestas", "$7^2 = 49 > 41$: basta probar"))
V.ok(sp.primefactors(G) == [37, 41]
     and all(((37 * 41) % p == 0) == (37 % p == 0 or 41 % p == 0) for p in primos_hasta(G)),
     "gemela: los únicos primos que dividen a 1517 son 37 y 41",
     en=("respuestas", "Si un primo $p$ divide a $37 \\cdot 41$"))
V.ok(g2 == 37 == min(sp.primefactors(G)) and sp.isprime(g2) and g2 < 41,
     "gemela: el menor divisor de 1517 mayor que 1 es 37, y es primo (respuesta única)",
     en=("respuestas", "Casilla \\cnum{2}: $37$"))
V.ok(g1 == 39 and g2 == 37 and (g1, g2) != (c1, c2),
     "gemela: respuesta limpia (39, 37), distinta de la del problema (45, 43)")
V.ok(math.isqrt(G) == 38 and 38**2 == 1444 < G and round(float(sp.sqrt(G)), 2) == 38.95,
     "gemela, «Si se obtuvo ① igual a 38»: es la parte entera de √1517 ≈ 38.95, que queda por debajo de la raíz")
V.clave_ajena([g1, g2])

V.fin()
