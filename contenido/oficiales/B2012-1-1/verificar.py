"""Verificación de MEXT 2012 · Sección 1 · Pregunta 1 (B2012-1-1).

Uso:  python contenido/oficiales/B2012-1-1/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)


def cero(expr):
    return abs(sp.N(expr, 50)) < sp.Float("1e-35")


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
k_sol = sp.simplify(sp.log(9, 7) / sp.log(4, 7))
V.ok(cero(k_sol - sp.log(3, 2)) and cero(k_sol - sp.log(9, 4)),
     "k = log_7 9 / log_7 4 = log_4 9 = log_2 3")
V.confirmar("solucion", "k", sp.log(3, 2))
val = sp.simplify(2**(5 * k_sol))
V.ok(val == 243 and 3**5 == 243 and 3**4 == 81 and 81 * 3 == 243,
     "2^(5k) = (2^k)^5 = 3^5 = 243")
V.clave([val])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(abs(float(sp.N(sp.log(3, 2), 8)) - 1.5849625) < 1e-4,
     "la matemática detrás: k = log_2 3 ≈ 1.585")
V.ok(sp.simplify(4**k_sol) == 9 and sp.sqrt(9) == 3 and sp.simplify(2**k_sol) == 3,
     "método general: 4^k = 9 ⇒ 2^k = √9 = 3 (2^k > 0)",
     en=("solucion", "$2^k = \\sqrt{4^k} = \\sqrt{9} = 3$"))
V.ok(sp.simplify(k_sol * sp.log(4, 7) - sp.log(9, 7)) == 0 and sp.simplify(sp.log(4**k_sol, 7) - sp.log(9, 7)) == 0,
     "método general sin fórmula: k log_7 4 = log_7 9 ⇒ log_7(4^k) = log_7 9",
     en=("solucion", r"$k\log_7 4 = \log_7 9 \implies \log_7(4^k) = \log_7 9$"))
# Método general con exponentes distintos: k = log_7 27 / log_7 4
k27 = sp.log(27, 7) / sp.log(4, 7)
V.ok(cero(k27 - sp.Rational(3, 2) * sp.log(3, 2)) and cero(2**k27 - 3**sp.Rational(3, 2))
     and cero(4**k27 - 27) and cero(2**k27 - 3 * sp.sqrt(3)),
     "discusión: k = log_7 27 / log_7 4 = (3/2) log_2 3, 2^k = 3^(3/2) = 3√3 y 4^k = 27")
# Trampa: cociente leído como logaritmo del cociente o cambio de base invertido
V.ok(cero(sp.log(9, 7) - sp.log(4, 7) - sp.log(sp.Rational(9, 4), 7))
     and cero(sp.log(9, 7) / sp.log(4, 7) - sp.log(9, 4))
     and cero(sp.log(4, 9) - sp.log(2, 3))
     and k_sol > 1 and sp.log(sp.Rational(9, 4), 7) < 1 and sp.log(4, 9) < 1
     and 9 > 4 > 1 and sp.log(9, 7) > sp.log(4, 7) > 0,
     "Trampa: log_7 9 − log_7 4 = log_7(9/4), pero el cociente es log_4 9 > 1; log_7(9/4) < 1 y log_9 4 = log_3 2 < 1")
# «en ambos casos 2^(5k) no es un entero»
k_div = sp.log(sp.Rational(9, 4), 7)
k_inv = sp.log(4, 9)
no_ent = lambda v: abs(sp.N(v, 30) - round(float(sp.N(v, 30)))) > sp.Rational(1, 100)
V.ok(no_ent(2**(5 * k_div)) and no_ent(2**(5 * k_inv)) and cero(k_inv - sp.log(2, 3)),
     "Trampa: con k = log_7(9/4) ≈ 0.417 o k = log_9 4 = log_3 2 ≈ 0.631, 2^(5k) ≈ 4.2 y 8.9 no son enteros")
V.ok(sp.S(3)**2 == 9 and (sp.Rational(9, 2))**2 == sp.Rational(81, 4) != 9,
     "Trampa, comprobación: (2^k)^2 = 9 con 2^k = 3; 2^k = 9/2 daría 81/4")
# Remisiones de la matemática detrás
probs = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
enun = {i_: probs[i_]["enunciado"].replace(" ", "") for i_ in ("B2006-1-3", "B2016-1-1", "B2014-1-4", "B2025-1-1", "B2013-1-5")}
V.ok(r"\log_4x" in enun["B2006-1-3"] and r"\log_{9}x" in enun["B2016-1-1"] and r"\log_{16}8" in enun["B2014-1-4"]
     and r"\log_{8}" in enun["B2025-1-1"] and "3^x=2^y=5" in enun["B2013-1-5"],
     "remisiones: B2006-1-3 (log_4 x), B2016-1-1 (log_9 x), B2014-1-4 (log_16 8), B2025-1-1 (log_8) y B2013-1-5 existen con esas bases")
tx = sp.Symbol("tx", positive=True)
V.ok(cero(sp.log(8, 16) - sp.Rational(3, 4))
     and sp.simplify(sp.expand_log(sp.log(tx, 4), force=True) - sp.log(tx, 2) / 2) == 0
     and sp.simplify(sp.expand_log(sp.log(tx, 9), force=True) - sp.log(tx, 3) / 2) == 0,
     "remisiones: log_16 8 = 3/4, log_4 x = ½ log_2 x y log_9 x = ½ log_3 x (misma regla de bases potencia)")

# =============================================================================================
# 3. Prácticas (ninguna repite claves del sub-tema LOG.BASE: 10, 6, 243)
# =============================================================================================
claves_subtema = {10, 6, 243}

# Gemela: k = log_5 16 / log_5 9 = log_3 4 -> 3^(3k) = 64
kg = sp.log(16, 5) / sp.log(9, 5)
V.confirmar("respuestas", "k", sp.log(4, 3))
ans_g = sp.simplify(3**(3 * kg))
V.ok(ans_g == 64 and ans_g not in claves_subtema and 8**3 == 512,
     "gemela: 3^(3k) = 64 (no repite LOG.BASE); error 8^3 = 512 comprobado")

# Variación: k = log_11 25 / log_11 8 = (2/3) log_2 5 -> 2^(6k) = 625
kv_raw = sp.log(25, 11) / sp.log(8, 11)
kv = sp.expand_log(kv_raw, force=True)
V.confirmar("respuestas", "k", sp.Rational(2, 3) * sp.log(5, 2))
ans_v = sp.simplify(2**(6 * kv))
V.ok(cero(kv_raw - kv) and ans_v == 625 and ans_v not in claves_subtema
     and sp.simplify(2**(6 * sp.log(5, 2))) == 5**6 == 15625,
     "variación: 2^(6k) = 5^4 = 625 (no repite LOG.BASE); error log_{2^3} 5^2 = log_2 5 ⇒ 2^(6 log_2 5) = 5^6 = 15625 comprobado")
V.excepcion("respuestas", r"$\log_{2^3} 5^2 = \log_2 5$",
            "igualdad errónea citada a propósito en «Si se obtuvo»")

# Transferencia: a = log_5 75 / log_5 4, b = log_5 3 / log_5 8 -> 2^(2a - 3b) = 25
at = sp.log(75, 5) / sp.log(4, 5)
bt = sp.log(3, 5) / sp.log(8, 5)
V.confirmar("respuestas", "a", sp.log(75, 4))
V.confirmar("respuestas", "b", sp.log(3, 8))
ans_t = sp.simplify(2**(2 * at - 3 * bt))
V.ok(ans_t == 25 and ans_t not in claves_subtema and 75 * 3 == 225,
     "transferencia: 2^(2a - 3b) = 2^(log_2 25) = 25 (no repite LOG.BASE); error 75·3 = 225 comprobado")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d), inversa (e) y números con intención (f); propiedad de la gemela
# =============================================================================================
a_s, b_s, t_s = sp.symbols("a_s b_s t_s", positive=True)


def es_cuadrado(n_):
    """n_ es un cuadrado perfecto (aritmética entera)."""
    return sp.integer_nthroot(n_, 2)[1]


# La gemela conserva la propiedad del oficial: los argumentos 16 = 4² y 9 = 3² son cuadrados perfectos, la base de la
# potencia (3) es la raíz de la base 9 y el resultado final es entero
V.ok(es_cuadrado(16) and es_cuadrado(9) and 16 == 4**2 and 9 == 3**2
     and cero(3**(3 * sp.log(16, 5) / sp.log(9, 5)) - 64) and es_cuadrado(4) and es_cuadrado(9),
     "gemela: 16 = 4² y 9 = 3² son cuadrados perfectos (como 9 = 3² y 4 = 2² en el oficial) y 3^(3k) = 64 es entero")

# ---- d combinada: a > b > 1 y log_a b + log_b a = 5 ⇒ (log_a b)³ + (log_b a)³ = 110, log_a b − log_b a = −√21
u_sol = [r_ for r_ in sp.solve(sp.Eq(t_s + 1 / t_s, 5), t_s) if r_ < 1]
V.confirmar("respuestas:combinada", "u", u_sol[0])
u_c = u_sol[0]
b_c = sp.Integer(2)
a_c = b_c**(1 / u_c)                       # log_a b = u  ⇔  a^u = b
V.ok(a_c > b_c > 1 and cero(sp.log(b_c, a_c) - u_c) and cero(sp.log(b_c, a_c) + sp.log(a_c, b_c) - 5)
     and 0 < u_c < 1
     and all(0 < sp.log(bb, aa) < 1 and cero(sp.log(aa, bb) - 1 / sp.log(bb, aa))
             for aa, bb in [(4, 2), (9, 3), (10, 7), (50, 5)]),
     "combinada: con a > b > 1, 0 < log_a b < 1; con b = 2 y a = 2^(1/u) se cumplen a > b > 1 y la condición (suma 5)",
     en=("respuestas:combinada", r"Sea $u = \log_a b$. Como $a > b > 1$"))
V.ok(all(cero(sp.log(aa, bb) - 1 / sp.log(bb, aa)) for aa, bb in [(a_c, b_c), (4, 2), (7, 3), (100, 10)]),
     "combinada: log_b a = 1/u con u = log_a b (cambio de base inverso)",
     en=("respuestas:combinada", r"$\log_b a = \dfrac{1}{u}$"))
V.ok(cero(sp.log(b_c, a_c)**3 + sp.log(a_c, b_c)**3 - 110) and cero(sp.log(b_c, a_c) - sp.log(a_c, b_c) + sp.sqrt(21))
     and 5**3 - 3 * 5 == 110 and 25 - 4 == 21,
     "combinada: con a = 2^(1/u) y b = 2 (las dos condiciones), (log_a b)³ + (log_b a)³ = 110 y log_a b − log_b a = −√21",
     en=("respuestas:combinada", r"raíz negativa de $21$"))
V.ok(sp.simplify((u_c - 1 / u_c)**2 - 21) == 0 and u_c - 1 / u_c < 0 and 1 / u_c > 1 > u_c
     and sp.simplify(u_c * (5 + sp.sqrt(21)) / 2 - 1) == 0,
     "combinada: (u − 1/u)² = 21, con u < 1 resulta u − 1/u < 0, y 1/u = (5 + √21)/2",
     en=[("respuestas:combinada", r"Como $0 < u < 1$, es $\dfrac{1}{u} > 1 > u$"),
         ("respuestas:combinada", r"Comprobación: $u^2 - 5u + 1 = 0$")])
V.ok(not cero(sp.sqrt(21) - (u_c - 1 / u_c)) and sp.sqrt(21) > 0 and u_c < 1 / u_c,
     "combinada, «Si se obtuvo √21»: u < 1/u, así que u − 1/u = −√21 y no +√21")
# Los dos sub-temas son necesarios: sin la simetría (u + 1/u)^3 el cubo exigiría u = (5 − √21)/2 y raíces anidadas;
# con ella basta el dato 5 (comprobado: el resultado depende solo de la suma s = u + 1/u)
V.ok(all(sp.simplify(sp.expand(u_**3 + 1 / u_**3 - ((u_ + 1 / u_)**3 - 3 * (u_ + 1 / u_)))) == 0 for u_ in (t_s,))
     and sp.simplify((t_s + 1 / t_s)**3 - (t_s**3 + 1 / t_s**3 + 3 * (t_s + 1 / t_s))) == 0,
     "combinada: u³ + 1/u³ = (u + 1/u)³ − 3(u + 1/u) como identidad en u (solo depende de la suma)")

# ---- e inversa (1): k = log_5 a / log_5 4, 2^(3k) = 729 ⇒ a = 81
V.ok(all(cero(sp.log(aa, 5) / sp.log(4, 5) - sp.log(aa, 4)) and cero(sp.log(aa, 4) - sp.log(aa, 2) / 2) for aa in (3, 10, 81)),
     "inversa (1): log_5 a / log_5 4 = log_4 a = ½ log_2 a",
     en=("respuestas:inversa", r"\dfrac{\log_5 a}{\log_5 4} = \log_4 a"))
V.ok(sp.solve(sp.Eq(t_s**3, 729), t_s) == [9] and 9**3 == 729 and cero(2**(3 * sp.log(9, 2)) - 729),
     "inversa (1): (2^k)^3 = 729 = 9^3 ⇒ 2^k = 9 (la raíz cúbica real es única) ⇒ k = log_2 9",
     en=[("respuestas:inversa", r"\M{2^{3k} = (2^k)^3 = 729 = 9^3}"),
         ("respuestas:inversa", r"\M{2^k = 9}"),
         ("respuestas:inversa", r"\M{k = \log_2 9}")])
V.ok(cero(2 * sp.log(9, 2) - sp.log(81, 2)) and cero(sp.log(81, 4) - sp.log(9, 2))
     and sp.solve(sp.Eq(sp.log(a_s, 4), sp.log(9, 2)), a_s) == [81],
     "inversa (1): ½ log_2 a = log_2 9 ⇔ log_2 a = 2 log_2 9 = log_2 81 ⇒ a = 81 (única con a > 0)",
     en=[("respuestas:inversa", r"\log_2 a = 2\log_2 9 = \log_2 81"),
         ("respuestas:inversa", r"\M{a = 81}")])
V.ok(cero(sp.log(81, 4) - sp.log(9, 2)) and cero(2**(3 * sp.log(81, 5) / sp.log(4, 5)) - 729) and cero(4**sp.log(9, 2) - 81),
     "inversa (1): con a = 81, k = log_4 81 = log_2 9 y 2^(3k) = 9³ = 729; 4^(log_2 9) = 81",
     en=("respuestas:inversa", r"Comprobación: $k = \log_4 81"))
V.ok(sp.solve(sp.Eq(a_s**3, 729), a_s) == [9] and not cero(sp.log(9, 4) - sp.log(9, 2))
     and cero(2**(3 * sp.log(9, 4)) - 27),
     "inversa (1), «Si se obtuvo a = 9»: con k = log_2 a sale a³ = 729 y a = 9, pero con a = 9 el k correcto es log_4 9 y 2^(3k) = 27 ≠ 729")

# ---- e inversa (2): k = log_7 625 / log_7 b, b > 1, 2^(2k) = 25 ⇒ b = 16, único
V.ok(all(cero(sp.log(625, 7) / sp.log(bb, 7) - sp.log(625, bb)) and cero(sp.log(625, bb) - 4 * sp.log(5, bb)) for bb in (2, 5, 16, 30))
     and 625 == 5**4,
     "inversa (2): log_7 625 / log_7 b = log_b 625 = 4 log_b 5",
     en=[("respuestas:inversa", r"\dfrac{\log_7 625}{\log_7 b} = \log_b 625"),
         ("respuestas:inversa", r"\Sig{= \log_b 5^4 = 4\log_b 5}")])
V.ok(sp.solve(sp.Eq(t_s**2, 25), t_s) == [5] and cero(2**sp.log(5, 2) - 5),
     "inversa (2): (2^k)² = 25 con 2^k > 0 ⇒ 2^k = 5 ⇒ k = log_2 5",
     en=[("respuestas:inversa", r"\M{2^{2k} = (2^k)^2 = 25 \implies 2^k = 5}"),
         ("respuestas:inversa", r"\M{k = \log_2 5}")])
V.ok(sp.solve(sp.Eq(4 * sp.log(5) / sp.log(b_s), sp.log(5) / sp.log(2)), b_s) == [16] and cero(4 * sp.log(2) - sp.log(16)),
     "inversa (2): 4 ln5/ln b = ln5/ln2 ⇔ ln b = 4 ln 2 = ln 16 ⇒ b = 16",
     en=[("respuestas:inversa", r"\M{4\,\dfrac{\ln 5}{\ln b}"),
         ("respuestas:inversa", r"\M{b = 16}")])
valores_f = {bb: sp.N(2**(2 * sp.log(625, bb)), 30) for bb in range(2, 400)}
V.ok(all(valores_f[bb] > valores_f[bb + 1] for bb in range(2, 399))
     and [bb for bb in valores_f if abs(valores_f[bb] - 25) < sp.Float("1e-20")] == [16]
     and all(sp.log(bb) > 0 for bb in range(2, 400)),
     "inversa (2): b ↦ 2^(2 log_b 625) es estrictamente decreciente para b > 1 (b = 2, …, 399) y vale 25 solo en b = 16",
     en=("respuestas:inversa", r"Es el único valor: con $b > 1$"))
V.ok(cero(sp.log(625, 16) - sp.log(5, 2)) and cero(2**(2 * sp.log(625, 16)) - 25) and cero(16**sp.log(5, 2) - 625),
     "inversa (2): con b = 16, k = log_16 625 = log_2 5 y 2^(2k) = 25; 16^(log_2 5) = 625",
     en=("respuestas:inversa", r"Comprobación: $k = \log_{16} 625"))

# ---- f números con intención: k_N = log_7 N / log_7 4, 2^(5 k_N) = N^(5/2)
def kN(N_):
    return sp.log(N_, 7) / sp.log(4, 7)


V.ok(all(cero(kN(N0) - sp.log(N0, 4)) and cero(sp.log(N0, 4) - sp.log(N0, 2) / 2) for N0 in range(2, 41)),
     "intención: k_N = log_7 N / log_7 4 = log_4 N = ½ log_2 N para N = 2, …, 40",
     en=("respuestas:intencion", r"\M{k_N = \dfrac{\log_7 N}{\log_7 4} = \log_4 N"))
V.ok(all(cero(2**(5 * kN(N0)) - sp.Integer(N0)**sp.Rational(5, 2)) for N0 in range(2, 41)),
     "intención: 2^(5 k_N) = N^(5/2) para N = 2, …, 40",
     en=("respuestas:intencion", r"\M{2^{5k_N} = 2^{\frac{5}{2}\log_2 N}"))
V.ok(sp.Integer(25)**sp.Rational(5, 2) == 3125 == 5**5 and sp.Integer(10)**sp.Rational(5, 2) == 100 * sp.sqrt(10)
     and abs(float(100 * sp.sqrt(10)) - 316.2) < 0.05 and cero(2**(5 * kN(25)) - 3125) and cero(2**(5 * kN(10)) - 100 * sp.sqrt(10)),
     "intención (1): 2^(5k) vale 3125 con N = 25 y 100√10 ≈ 316.2 con N = 10",
     en=[("respuestas:intencion", r"\Sig{= 5^5 = 3125}"),
         ("respuestas:intencion", r"\Sig{= 100\sqrt{10} \approx 316.2}")])
# La propiedad: N cuadrado perfecto. La cumplen 9 (oficial) y 25; el contraejemplo, 10, no la cumple y da un irracional
V.ok(es_cuadrado(9) and es_cuadrado(25) and not es_cuadrado(10)
     and sp.Integer(25)**sp.Rational(5, 2) == 3125 and sp.Integer(10)**sp.Rational(5, 2) == 100 * sp.sqrt(10)
     and sp.sqrt(10).is_irrational and not (100 * sp.sqrt(10)).is_rational,
     "intención: la propiedad es «N cuadrado perfecto»; 9 y 25 la cumplen y dan enteros, 10 no la cumple y da 100√10 (irracional)",
     en=("respuestas:intencion", r"La propiedad que se aprovecha, la misma del problema"))
V.ok(all(sp.integer_nthroot(N0**5, 2)[1] == es_cuadrado(N0) for N0 in range(2, 400))
     and all(sp.sqrt(N0).is_rational == es_cuadrado(N0) for N0 in range(2, 400))
     and all(sp.simplify(sp.Integer(N0)**sp.Rational(5, 2) - N0**2 * sp.sqrt(N0)) == 0 for N0 in range(2, 41)),
     "intención (2): N^(5/2) = N²√N es entero ⇔ √N entero ⇔ N cuadrado perfecto (comprobado para N = 2, …, 399)",
     en=[("respuestas:intencion", r"\M{N^{5/2} = N^2\sqrt{N}}"),
         ("respuestas:intencion", r"es entero si y solo si $\sqrt{N}$ es entero")])
sirven = [N0 for N0 in range(2, 41) if sp.integer_nthroot(N0**5, 2)[1]]
V.ok(sirven == [4, 9, 16, 25, 36] == [n0**2 for n0 in range(2, 7)] and 7**2 == 49 > 40
     and all(cero(sp.N(2**(5 * kN(N0)), 40) - round(sp.N(2**(5 * kN(N0)), 40))) == (N0 in sirven) for N0 in range(2, 41)),
     "intención (2): los N de 2 a 40 con 2^(5k_N) entero son exactamente 4, 9, 16, 25, 36 (comprobado con el valor numérico de 2^(5k_N))",
     en=("respuestas:intencion", r"Cuadrados perfectos con $2 \le N \le 40$"))
a_p = sp.Symbol("a_p", positive=True)
V.ok(sp.simplify((a_p**2)**sp.Rational(5, 2) - a_p**5) == 0 and cero(2**(5 * kN(4)) - 32) and cero(2**(5 * kN(36)) - 7776)
     and 2**5 == 32 and 6**5 == 7776,
     "intención (2): con N = a², N^(5/2) = a^5; 4^(5/2) = 32 y 36^(5/2) = 7776",
     en=("respuestas:intencion", r"Comprobación: \M{4^{5/2} = 2^5 = 32}"))
V.ok(all(cero(2**(mm * kN(12)) - sp.Integer(12)**sp.Rational(mm, 2)) for mm in range(1, 13)),
     "intención (3): 2^(m k_12) = 12^(m/2) para m = 1, …, 12",
     en=("respuestas:intencion", r"(3) \M{2^{m k_{12}} = 12^{m/2}}"))
V.ok(all(sp.Integer(12)**sp.Rational(2 * j_, 2) == 12**j_ for j_ in range(1, 8)),
     "intención (3): con m = 2j, 12^(m/2) = 12^j",
     en=("respuestas:intencion", r"Si $m = 2j$"))
enteros_m = [mm for mm in range(1, 41) if sp.integer_nthroot(12**mm, 2)[1]]
V.ok(enteros_m == list(range(2, 41, 2))
     and all(not (sp.Integer(12)**sp.Rational(mm, 2)).is_rational for mm in range(1, 41, 2))
     and all(sp.simplify(sp.Integer(12)**sp.Rational(mm, 2) - 12**((mm - 1) // 2) * 2 * sp.sqrt(3)) == 0 for mm in range(1, 41, 2))
     and not es_cuadrado(12),
     "intención (3): con N = 12 (no cuadrado perfecto), 12^(m/2) es entero exactamente para m par (m = 1, …, 40)",
     en=("respuestas:intencion", r"Es entero si y solo si $m$ es par"))
V.ok(all(es_cuadrado(N0) and not (sp.log(N0, 4)).is_integer for N0 in (9, 25, 36)) and all(es_cuadrado(N0) for N0 in (4, 16))
     and [N0 for N0 in sirven if N0 not in (4, 16)] == [9, 25, 36],
     "intención, «Si se obtuvo N = 4 y N = 16»: los demás cuadrados perfectos, 9, 25 y 36, también dan entero y no son potencias de 4")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"110", r"-\sqrt{21}"},
    "inversa (1)": {"81"},
    "inversa (2)": {"16"},
    "intención (1)": {"3125", r"100\sqrt{10}"},
    "intención (2)": {"4", "9", "16", "25", "36"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
