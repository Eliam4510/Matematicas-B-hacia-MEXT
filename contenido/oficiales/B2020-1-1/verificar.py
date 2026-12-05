"""Verificación de MEXT 2020 · Sección 1 · Pregunta 1 (B2020-1-1).

Uso:  python contenido/oficiales/B2020-1-1/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
n = sp.Symbol("n", integer=True, positive=True)


def cero(expr):
    return abs(sp.N(expr, 50)) < sp.Float("1e-35")


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
P_exact = sp.log(2020, 2)
# Verificar la cancelación telescópica por producto directo de los 2018 factores (en aritmética exacta de cocientes)
# log_2(3)*log_3(4)*...*log_2019(2020) = (ln 3 / ln 2)*(ln 4 / ln 3)*...*(ln 2020 / ln 2019) = ln 2020 / ln 2
V.ok(cero(sp.log(3, 2) * sp.log(4, 3) * sp.log(5, 4) - sp.log(5, 2))
     and cero(sp.log(2020) / sp.log(2) - P_exact),
     "cancelación telescópica: P = ln(2020)/ln(2) = log_2 2020",
     en=[("solucion", "Sea $P = \\log_{2} 3"),
         ("solucion", "\\Ini{P}{= \\dfrac{\\ln 3}{\\ln 2}"),
         ("solucion", "\\Sig{= \\dfrac{\\ln 2020}{\\ln 2} = \\log_{2} 2020}")])
V.confirmar("solucion", "P", P_exact)
V.ok(2**10 == 1024 and 2**11 == 2048 and 1024 < 2020 < 2048,
     "2^10 = 1024 < 2020 < 2048 = 2^11")
V.ok(sp.S(10) < P_exact < sp.S(11), "10 < log_2 2020 < 11")
ans = int(sp.ceiling(P_exact) - 1)
V.ok(ans == 10 and sp.S(ans) < P_exact <= sp.S(ans + 1),
     "mayor natural estrictamente menor que P es 10",
     en=("solucion", "El mayor número natural menor que $P$ es $10$"))
V.clave([ans])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
# Caso límite N = 2048: log_2 2048 = 11, mayor entero estrictamente menor sigue siendo 10
V.ok(sp.log(2048, 2) == 11 and int(sp.ceiling(sp.log(2048, 2)) - 1) == 10,
     "generalización: con N = 2048 = 2^11, log_2 2048 = 11 y el mayor natural < 11 sigue siendo 10")
# La matemática detrás: mayor entero estrictamente menor que r es ceil(r) - 1 (= floor(r) salvo r entero)
V.ok(all(int(sp.ceiling(r)) - 1 == (int(sp.floor(r)) if not r.is_integer else int(r) - 1)
         for r in (sp.Rational(3, 2), sp.S(11), sp.log(2020, 2), sp.S(9), sp.Rational(-1, 2), sp.log(3, 2)))
     and all(sp.S(int(sp.ceiling(sp.log(Nv, 2))) - 1) < sp.log(Nv, 2) <= int(sp.ceiling(sp.log(Nv, 2)))
             for Nv in (3, 5, 1024, 2020, 2048, 4096)),
     "la matemática detrás: el mayor entero estrictamente menor que r es ⌈r⌉ − 1")
V.ok(len(bin(2020)) - 2 == 11 and int(sp.floor(P_exact)) + 1 == 11 and 2**10 > 10**3 and 2**11 == 2048,
     "la matemática detrás: 2020 tiene 11 cifras en base 2 (10 < log_2 2020 < 11); 2^10 = 1024 > 10^3")
# número de cifras en base 2 = floor(log_2 N) + 1; el encuadre estricto lo implica, pero no es equivalente (N = 1024)
V.ok(all(len(bin(Nv)) - 2 == int(sp.floor(sp.log(Nv, 2))) + 1 for Nv in (3, 1023, 1024, 2020, 2048))
     and len(bin(1024)) - 2 == 11 and sp.log(1024, 2) == 10,
     "la matemática detrás: 10 < log_2 N < 11 implica 11 cifras en base 2, no recíprocamente (N = 1024 tiene 11 cifras y log_2 N = 10)")
V.ok(len(str(6**100)) == 78 and int(sp.floor(100 * sp.log(6, 10))) + 1 == 78,
     "remisión a B2019-1-6: el mismo encuadre cuenta las cifras de 6^100 en base 10 (78, clave 78 | 6)")
# Comprobación de la Trampa: colapsar mal la cadena
V.ok(sp.S(6) < sp.log(2020, 3) < sp.S(7) and int(sp.ceiling(sp.log(2020, 3))) - 1 == 6 != ans
     and int(sp.ceiling(sp.log(2019, 2))) - 1 == 10,
     "Trampa: la cadena mal colapsada en log_3 2020 (≈ 6.93) cambia la respuesta; con log_2 2019 coincide por casualidad")
V.ok(cero(sp.log(9, 2) * sp.log(5, 3) * sp.log(8, 25) - 3),
     "método general: log_2 9 · log_3 5 · log_25 8 = 3")
# Remisiones del método general: reducción de bases potencia en B2016-1-1 y B2014-1-4
from pathlib import Path as _P  # noqa: E402
import comun  # noqa: E402
_probs = {rw["id"]: rw for rw in comun.leer_csv(_P(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_e = {i_: _probs[i_]["enunciado"].replace(" ", "") for i_ in ("B2016-1-1", "B2014-1-4")}
V.ok(r"\log_{9}x" in _e["B2016-1-1"] and r"\log_{16}8" in _e["B2014-1-4"]
     and cero(sp.log(8, 16) - sp.Rational(3, 4)),
     "remisiones: B2016-1-1 (log_9 x) y B2014-1-4 (log_16 8) reducen bases que son potencias, como el ejemplo del método general")
V.ok(abs(float(sp.N(P_exact, 10)) - 10.98014) < 1e-4 and float(sp.N(P_exact)) < 11,
     "Trampa: log_2 2020 ≈ 10.98 < 11, por lo que 11 supera a P")
V.ok(2**10 < 2020 <= 2**11 and not (2**11 < 2020),
     "Trampa, comprobación: 1024 < 2020 ≤ 2048; con k = 11 falla 2048 < 2020")
V.excepcion("solucion", "$2048 < 2020$", "desigualdad falsa a propósito en la comprobación de Trampa para descartar k = 11")

# =============================================================================================
# 3. Prácticas (ninguna repite claves del sub-tema LOG.BASE: 10, 6, 243)
# =============================================================================================
claves_subtema = {10, 6, 243}

# Gemela: log_3 3000 -> 7
Pg = sp.log(3000, 3)
V.confirmar("respuestas", "P", Pg)
ans_g = int(sp.ceiling(Pg) - 1)
V.ok(cero(sp.log(4, 3) * sp.log(5, 4) * sp.log(6, 5) - sp.log(6, 3))
     and cero(sp.log(3000) / sp.log(3) - Pg)
     and 3**7 == 2187 and 3**8 == 6561 and 2187 < 3000 < 6561 and sp.S(7) < Pg < sp.S(8) and ans_g == 7,
     "gemela: P = log_3 3000 ∈ (7, 8), respuesta 7",
     en=[("respuestas", "\\Ini{P}{= \\dfrac{\\ln 4}{\\ln 3}"),
         ("respuestas", "\\Sig{= \\dfrac{\\ln 3000}{\\ln 3} = \\log_{3} 3000}"),
         ("respuestas", "El mayor natural menor que $P$ es $7$")])
V.ok(ans_g not in claves_subtema, "gemela: 7 no repite ninguna clave de LOG.BASE (10, 6, 243)")

# Variación: progresión aritmética 2, 5, 8, ..., 509, 512 (3*j + 2, j = 0..170)
prog = [3 * j + 2 for j in range(171)]
V.ok(prog[0] == 2 and prog[1] == 5 and prog[2] == 8 and prog[-2] == 509 and prog[-1] == 512,
     "variación: la sucesión 2, 5, 8, …, 509, 512 es una progresión aritmética exacta (paso 3)")
prod_v = sp.Integer(1)
for j in range(len(prog) - 1):
    prod_v *= sp.log(prog[j + 1]) / sp.log(prog[j])
Qv = sp.log(512, 2)
V.confirmar("respuestas", "Q", Qv)
ans_v = int(sp.ceiling(Qv) - 1)
V.ok(cero(prod_v - Qv) and Qv == 9 and ans_v == 8 and ans_v not in claves_subtema,
     "variación: Q = log_2 512 = 9, mayor natural estrictamente menor es 8 (no repite LOG.BASE)",
     en=[("respuestas", "\\Ini{Q}{= \\dfrac{\\ln 5}{\\ln 2}"),
         ("respuestas", "\\Sig{= \\dfrac{\\ln 512}{\\ln 2} = \\log_{2} 512}"),
         ("respuestas", "El mayor natural estrictamente menor que $9$ es $8$")])

# Transferencia: log_2 n > log_4 2500 = log_2 50 -> menor entero n = 51
rhs = sp.log(2500, 4)
V.ok(cero(rhs - sp.log(50, 2)) and 50**2 == 2500,
     "transferencia: log_4 2500 = (1/2) log_2 2500 = log_2 50",
     en=[("respuestas:transferencia", "\\log_{2} 3 \\cdot \\log_{3} 4 \\cdots \\log_{n-1} n = \\log_{2} n"),
         ("respuestas:transferencia", "\\log_{2} n > \\log_{2} 50 \\iff n > 50")])
ans_t = 51
V.ok(sp.N(sp.log(ans_t, 2) - rhs, 30) > 0 and cero(sp.log(ans_t - 1, 2) - rhs) and ans_t not in claves_subtema,
     "transferencia: menor entero n ≥ 3 es 51 (n = 50 da igualdad; no repite LOG.BASE)",
     en=("respuestas", "El menor entero $n \\ge 3$ con $n > 50$ es $n = 51$"))

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e); propiedad que conserva la gemela
# =============================================================================================
mm_, tt_ = sp.symbols("mm_ tt_", positive=True)


def producto_cadena(base0, ultimo):
    """log_{base0}(base0+1) · log_{base0+1}(base0+2) ··· log_{ultimo-1}(ultimo), factor a factor."""
    prod = sp.Integer(1)
    for b_ in range(base0, ultimo):
        prod *= sp.log(b_ + 1) / sp.log(b_)
    return prod


def exponente_exacto(base, valor):
    """t entero con base**t == valor, o None (aritmética entera)."""
    t_, v_ = 0, 1
    while v_ < valor:
        v_ *= base
        t_ += 1
    return t_ if v_ == valor else None


# La gemela conserva la propiedad del oficial: el último argumento (3000) NO es potencia exacta de la base
# y queda entre dos potencias consecutivas, de modo que el «menor que» estricto no se confunde con el caso entero
V.ok(exponente_exacto(3, 3000) is None and 3**7 < 3000 < 3**8
     and exponente_exacto(2, 2020) is None and 2**10 < 2020 < 2**11,
     "gemela: 3000 no es potencia de 3 (3^7 < 3000 < 3^8), igual que 2020 no lo es de 2 en el oficial (2^10 < 2020 < 2^11)")

# ---- d combinada: m + n = 30 y log_m(m+1)···log_{n-1} n = log_m n entero
V.ok(all(cero(producto_cadena(m0, n0) - sp.log(n0, m0)) for m0, n0 in [(2, 28), (3, 27), (5, 25), (6, 24), (10, 20)]),
     "combinada: log_m(m+1)···log_{n-1} n = log_m n (producto factor a factor para los cinco candidatos con m + n = 30)",
     en=("respuestas:combinada", r"\log_{m}(m+1) \cdot \log_{m+1}(m+2) \cdots \log_{n-1} n = \log_{m} n"))
V.ok(all(sp.log(n0, m0) > 1 for m0, n0 in [(2, 3), (3, 27), (5, 25), (10, 11)]) and sp.log(7, 7) == 1,
     "combinada: n > m > 1 ⇒ log_m n > log_m m = 1, así que un valor entero es t ≥ 2",
     en=("respuestas:combinada", r"Sea $t = \log_{m} n$, entero."))
V.ok(all(sp.log(m0**t0, m0) == t0 and m0**sp.log(n0, m0) == n0 for m0, t0, n0 in [(3, 3, 27), (5, 2, 25), (2, 5, 32)]),
     "combinada: log_m n = t ⇔ n = m^t (definición de logaritmo)",
     en=("respuestas:combinada", r"\M{n = m^{t}}"))
V.ok(sp.simplify(sp.powsimp(sp.expand_power_exp(mm_ + mm_**tt_ - mm_ * (1 + mm_**(tt_ - 1))))) == 0,
     "combinada: m + m^t = m (1 + m^(t−1))",
     en=("respuestas:combinada", r"m + m^{t} = 30 \iff"))
V.ok([dv for dv in sp.divisors(30) if 2 <= dv < 15] == [2, 3, 5, 6, 10]
     and all((m0 < 30 - m0) == (m0 < 15) for m0 in range(2, 30)),
     "combinada: m divide a 30 y m < n = 30 − m ⇔ m < 15: los candidatos son 2, 3, 5, 6, 10",
     en=("respuestas:combinada", r"$m$ divide a $30$ y"))
# Casos: 1 + m^(t-1) = 30/m con t ≥ 2 entero
soluciones_t = {m0: [t0 for t0 in range(2, 20) if 1 + m0**(t0 - 1) == 30 // m0] for m0 in (2, 3, 5, 6, 10)}
V.ok(soluciones_t == {2: [], 3: [3], 5: [2], 6: [], 10: []},
     "combinada: de los candidatos 2, 3, 5, 6, 10 solo m = 3 (t = 3) y m = 5 (t = 2) cumplen 1 + m^(t−1) = 30/m")
V.ok(30 // 2 == 15 and 15 - 1 == 14 and exponente_exacto(2, 14) is None and 2**3 < 14 < 2**4,
     "combinada: m = 2 ⇒ 2^(t−1) = 14, que no es potencia de 2 (2^3 = 8 < 14 < 16 = 2^4)",
     en=("respuestas:combinada", r"$m = 2$: $1 + 2^{t-1} = 15$"))
V.ok(30 // 3 == 10 and 10 - 1 == 9 and exponente_exacto(3, 9) == 2 and 2 + 1 == 3,
     "combinada: m = 3 ⇒ 3^(t−1) = 9 = 3^2 ⇒ t = 3",
     en=("respuestas:combinada", r"$m = 3$: $1 + 3^{t-1} = 10$"))
V.ok(30 // 5 == 6 and 6 - 1 == 5 and exponente_exacto(5, 5) == 1 and 1 + 1 == 2,
     "combinada: m = 5 ⇒ 5^(t−1) = 5 ⇒ t = 2",
     en=("respuestas:combinada", r"$m = 5$: $1 + 5^{t-1} = 6$"))
V.ok(30 // 6 == 5 and 5 - 1 == 4 and min(6**e for e in range(1, 6)) == 6 > 4,
     "combinada: m = 6 ⇒ 6^(t−1) = 4, imposible con t ≥ 2 (6^(t−1) ≥ 6 > 4)",
     en=("respuestas:combinada", r"$m = 6$: $1 + 6^{t-1} = 5$"))
V.ok(30 // 10 == 3 and 3 - 1 == 2 and min(10**e for e in range(1, 6)) == 10 > 2,
     "combinada: m = 10 ⇒ 10^(t−1) = 2, imposible con t ≥ 2 (10^(t−1) ≥ 10 > 2)",
     en=("respuestas:combinada", r"$m = 10$: $1 + 10^{t-1} = 3$"))
# Respuesta completa: búsqueda exhaustiva, sin usar el análisis anterior
pares_d = [(m0, 30 - m0) for m0 in range(2, 15) if exponente_exacto(m0, 30 - m0) is not None]
V.ok(pares_d == [(3, 27), (5, 25)] and exponente_exacto(3, 27) == 3 and exponente_exacto(5, 25) == 2
     and sp.log(27, 3) == 3 and sp.log(25, 5) == 2 and 3 + 27 == 5 + 25 == 30,
     "combinada: búsqueda exhaustiva con 2 ≤ m < n, m + n = 30: solo (3, 27) y (5, 25) dan log_m n entero",
     en=[("respuestas:combinada", r"Los pares son \M{(m, n) = (3, 27)}"),
         ("respuestas:combinada", r"Comprobación: $\log_{3} 27 = 3$")])
V.ok(5 + 5**2 == 30 and sp.log(25, 5) == 2 and (5, 25) in pares_d and pares_d[0] == (3, 27),
     "combinada, «Si se obtuvo solo (3, 27)»: el par (5, 25) también cumple, 5 + 5² = 30 y log_5 25 = 2")

# ---- e inversa: Q(n) = log_5 6 · log_6 7 ··· log_{n−1} n = log_5 n
V.ok(all(cero(producto_cadena(5, n0) - sp.log(n0, 5)) for n0 in (6, 7, 25, 56, 125)),
     "inversa: Q(n) = log_5 6 · log_6 7 ··· log_{n−1} n = log_5 n (producto factor a factor)",
     en=("respuestas:inversa", r"\M{Q(n) = \log_{5} 6 \cdot \log_{6} 7 \cdots \log_{n-1} n = \log_{5} n}"))
n1 = sp.Symbol("n1", positive=True)
sol1 = sp.solve(sp.Eq(sp.log(n1, 5), 3), n1)
V.ok(sol1 == [125] and cero(producto_cadena(5, 125) - 3) and 125 > 5
     and all(not cero(sp.log(n0, 5) - 3) for n0 in (124, 126, 100, 150)),
     "inversa (1): log_5 n = 3 ⇔ n = 125 (único; el producto vale exactamente 3 con n = 125 y no con 124 ni 126)",
     en=[("respuestas:inversa", r"(1) \M{\log_{5} n = 3 \iff n = 5^{3} = 125}"),
         ("respuestas:inversa", r"Es el único valor, y cumple $n > 5$")])
# (2) Q(n) = 5/2
sol2 = sp.solve(sp.Eq(sp.log(n1, 5), sp.Rational(5, 2)), n1)
V.ok(len(sol2) == 1 and sp.simplify(sol2[0] - 25 * sp.sqrt(5)) == 0
     and sp.simplify(5**sp.Rational(5, 2) - 5**2 * sp.sqrt(5)) == 0,
     "inversa (2): log_5 n = 5/2 ⇔ n = 5^(5/2) = 25√5",
     en=("respuestas:inversa", r"(2) \M{\log_{5} n = \dfrac{5}{2} \iff n = 5^{5/2}"))
V.ok(sp.expand((25 * sp.sqrt(5))**2) == 5**5 == 3125 and 55**2 == 3025 < 3125 < 3136 == 56**2
     and sp.sqrt(3125).is_integer is False,
     "inversa (2): n² = 5^5 = 3125 está entre 55² = 3025 y 56² = 3136, así que no es cuadrado perfecto",
     en=[("respuestas:inversa", r"Si $n$ fuera entero, $n^{2} = 5^{5} = 3125$"),
         ("respuestas:inversa", r"\M{55^{2} = 3025 < 3125 < 3136 = 56^{2}}")])
V.ok(55 < 25 * sp.sqrt(5) < 56 and abs(float(25 * sp.sqrt(5)) - 55.9) < 0.05
     and not any(cero(sp.log(n0, 5) - sp.Rational(5, 2)) for n0 in range(6, 200)),
     "inversa (2): ningún entero n de 6 a 199 da Q(n) = 5/2; el único real es 25√5 ≈ 55.90, entre 55 y 56",
     en=("respuestas:inversa", r"No existe ningún entero $n$ con $Q(n) = \dfrac{5}{2}$"))
# (3) Q(n) racional ⇔ n potencia de 5
V.ok(all((n0**q0 == 5**p0) == cero(sp.log(n0, 5) - sp.Rational(p0, q0))
         for n0 in (25, 125, 56, 10) for p0 in range(1, 12) for q0 in range(1, 5) if sp.gcd(p0, q0) == 1)
     and all(sp.log(n0, 5) > 1 for n0 in range(6, 50)),
     "inversa (3): log_5 n = p/q ⇔ n^q = 5^p (casos de prueba), y log_5 n > 1 si n > 5",
     en=("respuestas:inversa", r"(3) Si $Q(n) = \log_{5} n = \dfrac{p}{q}$"))
V.ok(all(set(sp.primefactors(n0**q0)) == set(sp.primefactors(n0)) for n0 in range(2, 60) for q0 in (1, 2, 3))
     and all(sp.primefactors(5**p0) == [5] for p0 in range(1, 10)),
     "inversa (3): n y n^q tienen los mismos primos; 5^p solo tiene el primo 5, luego n = 5^s",
     en=("respuestas:inversa", r"Todo primo que divide a $n$ divide a $n^{q} = 5^{p}$"))
V.ok(all((s0 * q0 == p0) == (5**(s0 * q0) == 5**p0) for s0 in range(1, 6) for q0 in range(1, 5) for p0 in range(1, 25)),
     "inversa (3): 5^(sq) = 5^p ⇔ sq = p",
     en=("respuestas:inversa", r"\M{5^{sq} = 5^{p} \implies sq = p}"))
V.ok(all(q0 == 1 for p0 in range(1, 40) for q0 in range(1, 40) if p0 % q0 == 0 and sp.gcd(p0, q0) == 1),
     "inversa (3): si q divide a p y no tienen factores comunes, q = 1",
     en=("respuestas:inversa", r"$q$ divide a $p$ y no tienen factores comunes"))
V.ok(all(sp.log(5**s0, 5) == s0 for s0 in range(1, 8)),
     "inversa (3): log_5 5^s = s (recíproco)",
     en=("respuestas:inversa", r"Recíprocamente, si $n = 5^{s}$"))
racionales_3 = [n0 for n0 in range(6, 10**4 + 1) if exponente_exacto(5, n0) is not None]
V.ok(racionales_3 == [25, 125, 625, 3125] and 5**5 == 3125 <= 10**4 < 15625 == 5**6
     and [s0 for s0 in range(0, 10) if 5 < 5**s0 <= 10**4] == [2, 3, 4, 5],
     "inversa (3): de 6 a 10^4, Q(n) es racional solo para n = 25, 125, 625, 3125 (5 < 5^s ≤ 10^4 ⇔ s = 2, …, 5)",
     en=[("respuestas:inversa", r"\M{5 < 5^{s} \le 10^{4} \iff s \in \{2, 3, 4, 5\}}"),
         ("respuestas:inversa", r"Los enteros pedidos son $n = 25$")])
V.ok(round(float(5**sp.Rational(5, 2))) == 56 and 56**2 == 3136 != 3125 and not cero(sp.log(56, 5) - sp.Rational(5, 2)),
     "inversa (2), «Si se obtuvo n = 56»: 5^(5/2) ≈ 55.9 redondea a 56, pero 56² = 3136 ≠ 3125 y log_5 56 ≠ 5/2")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"3", "27", "5", "25"},
    "inversa (1)": {"125"},
    "inversa (3)": {"25", "125", "625", "3125"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
