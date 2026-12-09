"""Verificación de MEXT 2008 · Sección 1 · Pregunta 5 (B2008-1-5).

La Solución declara (x, y, m, n) = (16, 80, 1, 5) («% verif»): sus renglones aritméticos se comprueban
solos con esos valores, y aquí se confirma la solución con una búsqueda independiente (todos los
x < y de suma 96, sin parametrizar). Los renglones con mcd, con la función φ de Euler o con pares
ordenados no los entiende la máquina: se cubren con comprobaciones explícitas, igual que la
generalización, el método directo, la Trampa y las prácticas.

Uso:  python contenido/oficiales/B2008-1-5/verificar.py      (código de salida 0 = verde)
"""
import sys
from fractions import Fraction as Fr
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)


def mcm(a, b):
    return a * b // gcd(a, b)


def pares_param(g, S):
    """Pares (x, y), x < y, de suma S y mcd g (búsqueda directa, sin parametrizar)."""
    return [(x, S - x) for x in range(1, S) if x < S - x and gcd(x, S - x) == g]


def pares_coprimos(N):
    """Pares (m, n), m < n, de suma N y coprimos."""
    return [(m, N - m) for m in range(1, N) if m < N - m and gcd(m, N - m) == 1]


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
sol = pares_param(16, 96)
V.ok(sol == [(16, 80)], "búsqueda directa: el único par x < y de suma 96 y mcd 16 es (16, 80)")
V.confirmar("solucion", "x", 16)
V.confirmar("solucion", "y", 80)
V.confirmar("solucion", "m", 1)
V.confirmar("solucion", "n", 5)
V.clave([16, 80])
V.ok(all(gcd(16 * m, 16 * n) == 16 * gcd(m, n) for m in range(1, 40) for n in range(1, 40))
     and all(x % 16 == 0 and y % 16 == 0 and gcd(x // 16, y // 16) == 1 for x, y in sol),
     "renglón 1: gcd(x, y) = 16 ⇒ x = 16m, y = 16n con gcd(m, n) = 1 (gcd(16m, 16n) = 16 gcd(m, n))",
     en=("solucion", "Como $\\operatorname{mcd}(x, y) = 16$, existen"))
V.ok(sorted(set((m, n) for m in range(1, 6) for n in range(m + 1, 6) if m + n == 6)) == [(1, 5), (2, 4)]
     and gcd(1, 5) == 1 and gcd(2, 4) == 2 and pares_coprimos(6) == [(1, 5)],
     "pares m < n con m + n = 6: (1, 5) y (2, 4); gcd(1, 5) = 1 sirve y gcd(2, 4) = 2 no",
     en=("solucion", "$\\operatorname{mcd}(1, 5) = 1$ sirve"))
V.ok(16 + 80 == 96 and 80 == 5 * 16 and gcd(16, 80) == 16 and gcd(16, 5 * 16) == 16,
     "comprobación: 16 + 80 = 96, 80 = 5 · 16 y gcd(16, 80) = 16",
     en=("solucion", "Comprobación: $16 + 80 = 96$"))

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
V.ok(all(gcd(m, n) == gcd(m, m + n) == gcd(m, m + n) for m in range(1, 80) for n in range(1, 80)),
     "generalización: gcd(m, n) = gcd(m, m + n) (= gcd(m, N) con N = m + n)",
     en=("solucion", "$\\operatorname{mcd}(m, n) = \\operatorname{mcd}(m, m + n) = \\operatorname{mcd}(m, N)$"))
cuenta_ok = True
for N in range(3, 301):
    cuenta_ok &= 2 * len(pares_coprimos(N)) == sp.totient(N)
V.ok(cuenta_ok, "generalización: el número de pares m < n coprimos de suma N es φ(N)/2 para 3 ≤ N ≤ 300",
     en=("solucion", "Pares $m < n$ de suma $N$ y coprimos"))
V.ok(all(sum(1 for m in range(1, N + 1) if gcd(m, N) == 1) == sp.totient(N) for N in range(1, 200))
     and all(gcd(N // 2, N // 2) == N // 2 > 1 for N in range(4, 200, 2))
     and gcd(1, 2) == 1 and gcd(1, 1) == 1,
     "generalización: φ(N) cuenta 1 ≤ m ≤ N coprimos con N; para N > 2 par, gcd(N/2, N/2) = N/2 > 1 evita m = n, mientras que para N = 2, m = 1 sí es coprimo")
V.ok(sp.totient(6) == 2 and [m for m in range(1, 7) if gcd(m, 6) == 1] == [1, 5] and pares_coprimos(6) == [(1, 5)]
     and sp.totient(6) / 2 == 1,
     "generalización: φ(6) = 2, los coprimos con 6 son 1 y 5 y queda un par (1, 5)",
     en=("solucion", "Aquí $\\varphi(6) = 2$"))
V.ok(96 == 16 * 6 and Fr(96, 16) == 6, "generalización: N = S/g = 96/16 = 6")
unicas = [N for N in range(3, 5000) if sp.totient(N) == 2]
V.ok(unicas == [3, 4, 6], "generalización: φ(N) = 2 solo para N = 3, 4, 6 (3 ≤ N < 5000)")
V.ok([(g, 96 // g) for g in range(1, 97) if 96 % g == 0 and len(pares_param(g, 96)) == 1] == [(16, 6), (24, 4), (32, 3)]
     and sp.totient(96) == 32 and sp.totient(96) // 2 == 16 and len(pares_param(1, 96)) == 16,
     "generalización: solo g = 32, 24 y 16 (N = 3, 4, 6) dan un par; con g = 1, N = 96 y hay φ(96)/2 = 16 pares")
V.ok(len(pares_param(32, 96)) == 1 and pares_param(32, 96) == [(32, 64)]
     and pares_param(24, 96) == [(24, 72)], "generalización: g = 32 da (32, 64) y g = 24 da (24, 72)")
# reparto completo por divisores de 96: ninguno con g = 48, 96; uno con g = 16, 24, 32; varios con el resto
reparto = {g: len(pares_param(g, 96)) for g in range(1, 97) if 96 % g == 0}
V.ok(reparto == {1: 16, 2: 8, 3: 8, 4: 4, 6: 4, 8: 2, 12: 2, 16: 1, 24: 1, 32: 1, 48: 0, 96: 0}
     and [g for g, c in reparto.items() if c == 0] == [48, 96] and (96 // 48, 96 // 96) == (2, 1)
     and pares_coprimos(2) == [] and pares_coprimos(1) == [] and not (1 < 1)
     and [g for g, c in reparto.items() if c >= 2] == [1, 2, 3, 4, 6, 8, 12]
     and all(c == len(pares_coprimos(96 // g)) for g, c in reparto.items()),
     "generalización: con g = 48 y 96 (N = 2 y 1) no hay par, pues (1, 1) incumple m < n; con g = 1, 2, 3, 4, 6, 8, 12 hay varios")
V.ok(all((len(pares_coprimos(N)) == 1) == (sp.totient(N) == 2) for N in range(1, 500)),
     "generalización: hay un único par exactamente cuando φ(N) = 2, también para N = 1 y N = 2 (φ = 1, ningún par), 1 ≤ N < 500")

V.ok(96 // 48 == 2 and 96 // 96 == 1 and [(m, 1 - m) for m in range(1, 1)] == [] and [(m, 2 - m) for m in range(1, 2)] == [(1, 1)]
     and not (1 < 1) and pares_param(48, 96) == [] and pares_param(96, 96) == [],
     "generalización: con g = 48 (N = 2) el único candidato (1, 1) incumple m < n; con g = 96 (N = 1) no hay naturales con m + n = 1")
V.ok(all((m in {j for j in range(1, N) if gcd(j, N) == 1}) == ((N - m) in {j for j in range(1, N) if gcd(j, N) == 1})
         for N in range(3, 120) for m in range(1, N))
     and all(gcd(N // 2, N) > 1 for N in range(4, 200, 2)) and gcd(1, 2) == 1,
     "generalización: los coprimos con N se agrupan en parejas {m, N − m} (m coprimo ⇔ N − m coprimo); para N > 2, m = N/2 no es coprimo con N")

# 2.2 La matemática detrás
V.ok(all(gcd(x, y) * mcm(x, y) == x * y for x in range(1, 80) for y in range(1, 80))
     and gcd(24, 36) == 12 and mcm(24, 36) == 72 and 12 * 2 * 3 == 72 and 24 // 12 == 2 and 36 // 12 == 3,
     "matemática detrás: gcd · mcm = xy; para 24 y 36, g = 12, m = 2, n = 3 y mcm = g m n = 72")
V.ok(all(mcm(g * m, g * n) == g * m * n for g in range(1, 12) for m in range(1, 25) for n in range(1, 25) if gcd(m, n) == 1),
     "matemática detrás: con m, n coprimos, mcm(gm, gn) = gmn")

# 2.3 Método directo
V.ok(all(gcd(x, y) == gcd(x, x + y) for x in range(1, 100) for y in range(1, 100))
     and gcd(16, 80) == gcd(16, 96) == 16,
     "método directo: gcd(x, y) = gcd(x, x + y) = gcd(x, 96)",
     en=("solucion", "$\\operatorname{mcd}(x, y) = \\operatorname{mcd}(x, x + y) = \\operatorname{mcd}(x, 96) = 16$"))
V.ok(all(gcd(x, y) == gcd(x, y - x) for x in range(1, 100) for y in range(x + 1, 200)),
     "método directo: gcd(x, y) = gcd(x, y − x) (análogo para la diferencia)")
# los dos métodos hacen la misma cuenta: gcd(x, S) = g con x < S/2 ⇔ x = gm, m < N/2, gcd(m, N) = 1 (g | S, N = S/g)
_misma = all({x for x in range(1, S // 2 + (S % 2)) if x < S - x and gcd(x, S) == g}
             == {g * m for m in range(1, S // g) if m < S // g - m and gcd(m, S // g) == 1}
             == {x for x, _ in pares_param(g, S)}
             for S in range(2, 130) for g in range(1, S + 1) if S % g == 0)
V.ok(_misma and [x for x in range(1, 48) if gcd(x, 96) == 16] == [16] and [16 * m for m in (1, 2) if gcd(m, 6) == 1] == [16],
     "método directo ≡ parametrización aplicada solo a x: gcd(x, 96) = 16 con x < 48 equivale a x = 16m, m < 3, gcd(m, 6) = 1 (también para todo S < 130 y g | S)")
V.ok([x for x in range(1, 48) if x % 16 == 0] == [16, 32] and gcd(16, 96) == 16 and gcd(32, 96) == 32 and 96 == 2**5 * 3,
     "método directo: múltiplos de 16 menores que 48: 16 y 32; gcd(16, 96) = 16 sirve y gcd(32, 96) = 32 no",
     en=("solucion", "$\\operatorname{mcd}(16, 96) = 16$ sirve"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(32 + 64 == 96 and gcd(2, 4) == 2 and gcd(32, 64) == 32 == 16 * 2 and gcd(32, 64) != 16 and gcd(16, 80) == 16,
     "Trampa: (m, n) = (2, 4) da (32, 64), de suma 96 pero con mcd 32 = 16 · 2 ≠ 16")

# =============================================================================================
# 4. Prácticas y sus soluciones
# =============================================================================================
# Gemela: x + y = 84, mcd 14 (N = 6: el único valor con un par no coprimo que descartar y respuesta única)
g_ = pares_param(14, 84)
V.ok(g_ == [(14, 70)] and pares_coprimos(6) == [(1, 5)] and 84 // 14 == 6,
     "gemela: el único par x < y de suma 84 y mcd 14 es (14, 70); m + n = 6 y el único par coprimo es (1, 5)")
V.confirmar("respuestas", "x", 14)
V.confirmar("respuestas", "y", 70)
V.confirmar("respuestas", "m", 1)
V.confirmar("respuestas", "n", 5)
V.ok(g_ != sol and (14, 70) != (16, 80), "gemela: la respuesta (14, 70) no es la del oficial (16, 80)")
V.ok(sorted((m, 6 - m) for m in range(1, 6) if m < 6 - m) == [(1, 5), (2, 4)]
     and gcd(1, 5) == 1 and gcd(2, 4) == 2 and gcd(3, 3) == 3 and not (3 < 3),
     "gemela: con m + n = 6 y m < n quedan (1, 5) y (2, 4); gcd(1, 5) = 1 sirve y gcd(2, 4) = 2 no; (3, 3) incumple m < n",
     en=("respuestas", "$\\operatorname{mcd}(1, 5) = 1$ sirve"))
V.ok(all(gcd(14 * m, 14 * n) == 14 * gcd(m, n) for m in range(1, 20) for n in range(1, 20)),
     "gemela: gcd(14m, 14n) = 14 gcd(m, n) (parametrización con g = 14)",
     en=("respuestas", "$x = 14m$, $y = 14n$ con $\\operatorname{mcd}(m, n) = 1$ y $m < n$"))
V.ok(14 + 70 == 84 and 70 == 5 * 14 and gcd(14, 70) == 14,
     "gemela: comprobación 14 + 70 = 84, 70 = 5 · 14 y gcd(14, 70) = 14",
     en=("respuestas", "Comprobación: $14 + 70 = 84$"))
V.ok(28 + 56 == 84 and gcd(28, 56) == 28 == 14 * 2 != 14 and gcd(2, 4) == 2,
     "gemela, «Si se obtuvo (28, 56)»: (m, n) = (2, 4) suma 6, pero el mcd de 28 y 56 es 28 = 14 · 2, no 14")
V.ok(len(pares_coprimos(6)) == 1 and len(pares_param(14, 84)) == 1 and len([(m, 6 - m) for m in range(1, 6) if m < 6 - m]) == 2,
     "gemela: ejercita el filtro de coprimalidad (de los 2 pares m < n de suma 6 solo 1 es coprimo)")

# Variación: mcd 6, mcm 72
v_ = [(x, y) for x in range(1, 100) for y in range(x + 1, 200) if gcd(x, y) == 6 and mcm(x, y) == 72]
V.ok(v_ == [(6, 72), (18, 24)], "variación: los pares x < y con mcd 6 y mcm 72 son (6, 72) y (18, 24)")
V.ok(all(gcd(6 * m, 6 * n) == 6 * gcd(m, n) for m in range(1, 20) for n in range(1, 20)),
     "variación: gcd(6m, 6n) = 6 gcd(m, n)",
     en=("respuestas", "$x = 6m$, $y = 6n$ con $\\operatorname{mcd}(m, n) = 1$ y $m < n$"))
V.ok(all(mcm(6 * m, 6 * n) == 6 * m * n for m in range(1, 25) for n in range(1, 25) if gcd(m, n) == 1),
     "variación: con m, n coprimos, mcm(6m, 6n) = 6mn",
     en=("respuestas", "El mínimo común múltiplo de $x$ e $y$ es $6mn$"))
V.ok([(m, n) for m in range(1, 13) for n in range(m + 1, 13) if m * n == 12] == [(1, 12), (2, 6), (3, 4)]
     and [(m, n) for m in range(1, 13) for n in range(m + 1, 13) if m * n == 12 and gcd(m, n) == 1] == [(1, 12), (3, 4)]
     and gcd(2, 6) == 2,
     "variación: pares m < n con mn = 12: (1, 12), (2, 6), (3, 4); coprimos (1, 12) y (3, 4)",
     en=("respuestas", "$\\operatorname{mcd}(1, 12) = 1$ y $\\operatorname{mcd}(3, 4) = 1$ sirven"))
V.ok(6 * 1 == 6 and 6 * 12 == 72 and 6 * 3 == 18 and 6 * 4 == 24,
     "variación: (x, y) = (6, 72) y (18, 24)",
     en=("respuestas", "$(x, y) = (6 \\cdot 1,\\ 6 \\cdot 12)"))
V.ok(6 * 72 == 432 == 18 * 24 and gcd(6, 72) * mcm(6, 72) == 432 and gcd(18, 24) * mcm(18, 24) == 432 and gcd(18, 24) == 6 and mcm(18, 24) == 72,
     "variación: comprobación 6 · 72 = 432 = 18 · 24 y gcd · mcm = xy",
     en=("respuestas", "Comprobación: $6 \\cdot 72 = 432 = 18 \\cdot 24$"))
V.ok(gcd(12, 36) == 12 and mcm(12, 36) == 36 and 12 * 36 // gcd(12, 36) == 36 and 2 * 6 == 12,
     "variación, «Si se obtuvo (12, 36)»: es (m, n) = (2, 6), de producto 12, con mcd 12 y mcm 36")

# Transferencia (1): fracciones irreducibles m/n < 1 con m + n = 30; (2): pares de suma 210 y mcd 7
t1 = pares_coprimos(30)
V.ok(t1 == [(1, 29), (7, 23), (11, 19), (13, 17)] and all(Fr(m, n) < 1 for m, n in t1),
     "transferencia (1): las fracciones irreducibles m/n < 1 con m + n = 30 son 1/29, 7/23, 11/19, 13/17")
V.ok(all(gcd(m, 30 - m) == gcd(m, 30) for m in range(1, 30)) and [m for m in range(1, 15) if gcd(m, 30) == 1] == [1, 7, 11, 13]
     and 30 == 2 * 3 * 5,
     "transferencia (1): gcd(m, n) = gcd(m, 30); los m < 15 coprimos con 30 = 2 · 3 · 5 son 1, 7, 11, 13",
     en=("respuestas", "(1) $\\operatorname{mcd}(m, n) = \\operatorname{mcd}(m, m + n) = \\operatorname{mcd}(m, 30)$"))
t2 = pares_param(7, 210)
V.ok(t2 == [(7, 203), (49, 161), (77, 133), (91, 119)] and len(t2) == 4 and [(7 * m, 7 * n) for m, n in t1] == t2,
     "transferencia (2): hay 4 pares x < y de suma 210 y mcd 7, que salen de los (m, n) del inciso (1) con g = 7",
     en=[("respuestas", "(2) $x = 7m$"), ("respuestas", "Son los mismos cuatro pares"),
         ("respuestas", "$(x, y) = (7, 203)$")])
V.ok(91 + 119 == 210 and 91 == 7 * 13 and 119 == 7 * 17 and gcd(13, 17) == 1 and gcd(91, 119) == 7,
     "transferencia (2): comprobación gcd(91, 119) = gcd(7 · 13, 7 · 17) = 7 y 91 + 119 = 210",
     en=("respuestas", "Comprobación: $91 + 119 = 210$"))
V.ok(gcd(2, 28) == 2 and gcd(4, 26) == 2 and 2 + 28 == 30 and 4 + 26 == 30 and Fr(2, 28) == Fr(1, 14),
     "transferencia, «Si se obtuvo 2/28 o 4/26»: m + n = 30 pero no son irreducibles (mcd 2)")
V.ok(all((16, 80) not in lista for lista in (g_, v_, t2)),
     "prácticas: ninguna respuesta coincide con la del oficial (16, 80)")

# =============================================================================================
# 5. Citas a otros problemas (contra su clave oficial)
# =============================================================================================
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
e14 = probs["B2014-1-5"]
V.ok("positive divisors of 600" in e14["enunciado"] and sp.divisor_count(600) == 24 and 96 == 2**5 * 3
     and sorted(sp.divisors(96)) == [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 96] and sp.divisor_count(96) == (5 + 1) * (1 + 1),
     "cita: MEXT 2014 · Sección 1 · Pregunta 5 lista y cuenta divisores a partir de la factorización en primos; aquí, 96 = 2^5 · 3 tiene 12 divisores")
e17 = probs["B2017-1-6"]
V.ok("x < y < z" in e17["enunciado"].replace("\\(", "").replace("\\)", "") and e17["clave"].replace(" ", "").startswith("2|3|6"),
     "cita: MEXT 2017 · Sección 1 · Pregunta 6 acota la menor incógnita y reduce a pocos casos (clave oficial 2, 3, 6)")
e25 = probs["B2025-1-6"]
V.ok("a(b + 1) = 2(b + 4)" in e25["enunciado"] and e25["clave"].replace(" ", "").startswith("-7|5"),
     "cita: MEXT 2025 · Sección 1 · Pregunta 6 se reduce a listar divisores y filtrar casos (clave oficial −7 y 5)")

# =============================================================================================
# 6. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
# --- Combinada: x < y naturales con x + y = 90; condición necesaria y suficiente sobre g = mcd ---
par90 = [(x_, 90 - x_) for x_ in range(1, 90) if x_ < 90 - x_]
V.ok(all(x_ % g_ == 0 and y_ % g_ == 0 and gcd(x_ // g_, y_ // g_) == 1 and x_ // g_ < y_ // g_
         for (x_, y_), g_ in ((p_, gcd(*p_)) for p_ in par90)) and len(par90) == 44,
     "combinada (1): en los 44 pares x < y de suma 90, x = g m, y = g n con m < n coprimos (g = mcd)",
     en=("respuestas:combinada", "(1) $g$ divide a $x$ y a $y$"))
V.ok(all((x_ // g_) + (y_ // g_) == 90 // g_ and g_ * ((x_ // g_) + (y_ // g_)) == 90
         for (x_, y_), g_ in ((p_, gcd(*p_)) for p_ in par90)),
     "combinada (1): x + y = g (m + n) = 90 en los 44 pares",
     en=("respuestas:combinada", "x + y = g(m + n) = 90"))
V.ok(all(90 % gcd(*p_) == 0 and (90 // gcd(*p_)) == p_[0] // gcd(*p_) + p_[1] // gcd(*p_) for p_ in par90)
     and all(S_ % gcd(x_, S_ - x_) == 0 for S_ in range(2, 200) for x_ in range(1, S_)),
     "combinada (1): g divide a 90 y m + n = 90/g (y, en general, mcd(x, y) divide a x + y para toda suma S < 200)",
     en=("respuestas:combinada", "Luego $g$ divide a 90"))
V.ok(90 % 45 == 0 and 90 // 45 == 2 and 90 % 90 == 0 and 90 // 90 == 1,
     "combinada (2): 45 divide a 90 y m + n = 90/45 = 2 (con 90, m + n = 1)",
     en=("respuestas:combinada", "(2) $g = 45$ divide a 90"))
V.ok(min(m_ + n_ for m_ in range(1, 40) for n_ in range(m_ + 1, 40)) == 3 and (1 + 2) == 3,
     "combinada (2): si m < n son naturales, m + n ≥ 1 + 2 = 3 (mínimo sobre 1 ≤ m < n < 40)",
     en=("respuestas:combinada", "Si $m < n$ son naturales"))
V.ok([(m_, n_) for m_ in range(1, 3) for n_ in range(1, 3) if m_ + n_ == 2] == [(1, 1)] and not (1 < 1)
     and [(m_, n_) for m_ in range(1, 3) for n_ in range(1, 3) if m_ + n_ == 1] == []
     and pares_coprimos(2) == [] and pares_coprimos(1) == [],
     "combinada (2): los naturales con m + n = 2 son solo (1, 1), que incumple m < n; con m + n = 1 no hay ninguno",
     en=("respuestas:combinada", "No hay par con $m + n = 2$"))
V.ok([p_ for p_ in par90 if gcd(*p_) == 45] == [] and [p_ for p_ in par90 if gcd(*p_) == 90] == [] and 90 % 45 == 0
     and len(sp.divisors(90)) == 12,
     "combinada (2): ningún par x < y de suma 90 tiene mcd 45 ni 90, aunque ambos dividen a 90",
     en=("respuestas:combinada", "Ningún par $x < y$ de suma 90 tiene"))
existe90 = sorted({gcd(*p_) for p_ in par90})
V.ok(all((90 % g_ == 0 and 90 // g_ >= 3) for g_ in existe90),
     "combinada (3): todo g que es mcd de un par cumple g | 90 y N = 90/g ≥ 3",
     en=("respuestas:combinada", "(3) Hace falta que $g$ divida a 90"))
V.ok(all(g_ < 90 - g_ and 90 - g_ == g_ * (90 // g_ - 1) and gcd(g_, 90 - g_) == g_
         for g_ in sp.divisors(90) if 90 // g_ >= 3),
     "combinada (3): si g | 90 y N = 90/g ≥ 3, el par (g, 90 − g) cumple x < y, 90 − g = g(N − 1) y tiene mcd g",
     en=("respuestas:combinada", "Basta con eso"))
V.ok(all(gcd(g_, g_ * (N_ - 1)) == g_ * gcd(1, N_ - 1) == g_ for g_ in range(1, 50) for N_ in range(3, 60)),
     "combinada (3): mcd(g, g(N − 1)) = g · mcd(1, N − 1) = g (g < 50, 3 ≤ N < 60)",
     en=("respuestas:combinada", r"\operatorname{mcd}(g,\ g(N - 1))"))
V.ok(all((90 // g_ >= 3) == (g_ <= 30) for g_ in sp.divisors(90)) and 90 // 30 == 3 and 90 // 45 == 2,
     "combinada (3): para g | 90, N = 90/g ≥ 3 ⇔ g ≤ 30",
     en=("respuestas:combinada", r"N \ge 3 \iff g"))
V.ok(existe90 == [1, 2, 3, 5, 6, 9, 10, 15, 18, 30]
     and existe90 == [g_ for g_ in sp.divisors(90) if g_ < 45]
     and all((g_ in existe90) == (90 % g_ == 0 and g_ < 45) for g_ in range(1, 91)),
     "combinada (3): g es mcd de algún par ⇔ g | 90 y g < 45; son 1, 2, 3, 5, 6, 9, 10, 15, 18, 30",
     en=("respuestas:combinada", "Los que no pasan de 30"))
V.ok(sorted(sp.divisors(90)) == [1, 2, 3, 5, 6, 9, 10, 15, 18, 30, 45, 90] and sp.divisor_count(90) == 2 * 3 * 2 == 12,
     "combinada: los doce divisores de 90 = 2 · 3² · 5",
     en=("respuestas:combinada", "Divisores de 90"))
V.ok((18, 72) in par90 and 18 + 72 == 90 and gcd(18, 72) == 18 and 72 == 4 * 18
     and (30, 60) in par90 and 30 + 60 == 90 and gcd(30, 60) == 30 and 60 == 2 * 30,
     "combinada: comprobación con (18, 72) y (30, 60)",
     en=("respuestas:combinada", "Comprobación: $g = 18$"))
V.ok(len(sp.divisors(90)) == 12 and [g_ for g_ in sp.divisors(90) if g_ not in existe90] == [45, 90],
     "combinada, «Si se obtuvo los doce divisores»: 45 y 90 dividen a 90 y no son mcd de ningún par")

# --- Inversa: x < y con x + y = 100 y exactamente cuatro pares → g ---
par100 = {g_: pares_param(g_, 100) for g_ in range(1, 101)}
V.ok(all(gcd(x_, y_) == g_ and x_ % g_ == 0 and y_ % g_ == 0 and gcd(x_ // g_, y_ // g_) == 1 and x_ < y_
         and g_ * (x_ // g_ + y_ // g_) == 100
         for g_, lista in par100.items() for x_, y_ in lista),
     "inversa: todo par x < y de suma 100 con mcd g es x = g m, y = g n, m < n coprimos, g(m + n) = 100",
     en=("respuestas:inversa", "$x = gm$, $y = gn$ con $m < n$ coprimos"))
V.ok(sp.divisors(100) == [1, 2, 4, 5, 10, 20, 25, 50, 100] and 100 == 2**2 * 5**2
     and all(100 % g_ == 0 for g_ in range(1, 101) if par100[g_]),
     "inversa: N = 100/g recorre los divisores de 100: 1, 2, 4, 5, 10, 20, 25, 50, 100 (y solo hay pares con g | 100)",
     en=("respuestas:inversa", "$N = m + n = 100/g$"))
V.ok(all(len(pares_coprimos(N_)) == (0 if N_ <= 2 else sp.totient(N_) // 2) for N_ in range(1, 400))
     and all(len(par100[g_]) == len(pares_coprimos(100 // g_)) for g_ in sp.divisors(100)),
     "inversa: el número de pares m < n coprimos de suma N es 0 si N ≤ 2 y φ(N)/2 si N > 2 (N < 400), y el de pares de suma 100 con mcd g es el de N = 100/g",
     en=("respuestas:inversa", "Número de pares"))
V.ok([N_ for N_ in range(3, 3000) if len(pares_coprimos(N_)) == 4] == [N_ for N_ in range(3, 3000) if sp.totient(N_) == 8]
     and 2 * 4 == 8,
     "inversa: cuatro pares ⇔ φ(N)/2 = 4 ⇔ φ(N) = 8 (3 ≤ N < 3000)",
     en=("respuestas:inversa", "Cuatro pares"))
V.ok([sp.totient(N_) for N_ in (4, 5, 10)] == [2, 4, 4]
     and sp.totient(4) == 2 ** 1 * (2 - 1) and sp.totient(5) == 4 and sp.totient(10) == sp.totient(2) * sp.totient(5),
     "inversa: φ(4) = 2, φ(5) = 4, φ(10) = 4",
     en=("respuestas:inversa", r"\varphi(4) = 2,\ \varphi(5) = 4"))
V.ok([sp.totient(N_) for N_ in (25, 50, 100)] == [20, 20, 40]
     and sp.totient(25) == 5 * 4 and sp.totient(50) == sp.totient(2) * sp.totient(25)
     and sp.totient(100) == sp.totient(4) * sp.totient(25),
     "inversa: φ(25) = 20, φ(50) = 20, φ(100) = 40",
     en=("respuestas:inversa", r"\varphi(25) = 20"))
V.ok(sp.totient(20) == sp.totient(4) * sp.totient(5) == 2 * 4 == 8 and gcd(4, 5) == 1,
     "inversa: φ(20) = φ(4) φ(5) = 2 · 4 = 8 (mcd(4, 5) = 1)",
     en=("respuestas:inversa", r"\varphi(20) = \varphi(4)"))
V.ok([N_ for N_ in sp.divisors(100) if sp.totient(N_) == 8] == [20] and 100 // 20 == 5
     and sorted({sp.totient(N_) for N_ in sp.divisors(100) if N_ != 20}) == [1, 2, 4, 20, 40]
     and [g_ for g_ in sp.divisors(100) if len(par100[g_]) == 4] == [5]
     and {g_: len(v_) for g_, v_ in par100.items() if 100 % g_ == 0}
         == {1: 20, 2: 10, 4: 10, 5: 4, 10: 2, 20: 2, 25: 1, 50: 0, 100: 0},
     "inversa: de los nueve divisores de 100, solo N = 20 tiene φ(N) = 8; el reparto de pares por g es 20, 10, 10, 4, 2, 2, 1, 0, 0 y solo g = 5 da cuatro",
     en=("respuestas:inversa", "Solo $N = 20$"))
V.ok([m_ for m_ in range(1, 10) if gcd(m_, 20) == 1] == [1, 3, 7, 9]
     and all(gcd(m_, 20 - m_) == gcd(m_, 20) for m_ in range(1, 20)),
     "inversa: con m + n = 20 y m < 10, mcd(m, n) = mcd(m, 20) = 1 ⇔ m = 1, 3, 7, 9",
     en=("respuestas:inversa", "Con $m + n = 20$"))
V.ok(par100[5] == [(5, 95), (15, 85), (35, 65), (45, 55)] == [(5 * m_, 5 * (20 - m_)) for m_ in (1, 3, 7, 9)]
     and all(gcd(x_, y_) == 5 and x_ + y_ == 100 and x_ < y_ for x_, y_ in par100[5]) and len(par100[5]) == 4,
     "inversa: los cuatro pares con mcd 5 y suma 100 son (5, 95), (15, 85), (35, 65), (45, 55)",
     en=("respuestas:inversa", "Pares: $(5, 95)$"))
V.ok(45 + 55 == 100 and 45 == 5 * 9 and 55 == 5 * 11 and gcd(9, 11) == 1 and gcd(45, 55) == gcd(5 * 9, 5 * 11) == 5,
     "inversa: comprobación mcd(45, 55) = mcd(5 · 9, 5 · 11) = 5 y 45 + 55 = 100",
     en=("respuestas:inversa", "Comprobación: $45 + 55 = 100$"))
V.ok([100 // N_ for N_ in sp.divisors(100) if sp.totient(N_) == 4] == [20, 10]
     and par100[10] == [(10, 90), (30, 70)] and par100[20] == [(20, 80), (40, 60)]
     and sp.totient(10) == sp.totient(5) == 4
     and len([(m_, 10 - m_) for m_ in range(1, 10) if gcd(m_, 10) == 1]) == 4
     and len([(m_, 5 - m_) for m_ in range(1, 5) if gcd(m_, 5) == 1]) == 4,
     "inversa, «Si se obtuvo g = 10 y g = 20»: tomar φ(N) por el número de pares lleva a φ(N) = 4, que entre los divisores de 100 da N = 5 y N = 10 (g = 20 y g = 10); cada uno tiene 4 coprimos (ordenados) pero solo 2 pares x < y: (10, 90) y (30, 70); (20, 80) y (40, 60)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {str(g_) for g_ in existe90},
    "combinada (contraejemplo)": {"45", "90"},
    "inversa": {"5", "95", "15", "85", "35", "65", "45", "55"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    # la contención solo tiene sentido con pocas respuestas (un conjunto de diez valores contiene por azar cualquier clave corta)
    _contenidas = [i for i, cl in _claves.items() if len(_resp) <= 4 and len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
