"""Verificación de MEXT 2013 · Sección 1 · Pregunta 5 (B2013-1-5).

Uso:  python contenido/oficiales/B2013-1-5/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
k_s = sp.Symbol("k_s", positive=True)


def cero(expr):
    return abs(sp.N(expr, 50)) < sp.Float("1e-35")


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
x_sol = sp.log(5, 3)
y_sol = sp.log(5, 2)
V.ok(3**0 == 1 != 5 and 2**0 == 1 != 5 and x_sol != 0 and y_sol != 0,
     "x = log_3 5 ≠ 0 e y = log_2 5 ≠ 0",
     en=("solucion", "$3^0 = 1 \\neq 5$ y $2^0 = 1 \\neq 5$"))
V.ok(sp.simplify(3**x_sol - 5) == 0 and sp.simplify(2**y_sol - 5) == 0,
     "3^x = 5 ⇔ x = log_3 5 y 2^y = 5 ⇔ y = log_2 5",
     en=("solucion", "$3^x = 5 \\iff x = \\log_3 5$"))
V.confirmar("solucion", "x", x_sol)
V.confirmar("solucion", "y", y_sol)
suma = 1 / x_sol + 1 / y_sol
arg = sp.simplify(5**suma)
V.ok(cero(suma - sp.log(6, 5)) and arg == 6,
     "1/x + 1/y = log_5 3 + log_5 2 = log_5 6; argumento = 6",
     en=("solucion", "El argumento del logaritmo en base $5$ es $6$"))
V.clave([arg])

# =============================================================================================
# 2. Discusión (método sin logaritmos y método general) y Trampa
# =============================================================================================
V.ok(cero(5**(1 / x_sol) - 3) and cero(5**(1 / y_sol) - 2)
     and cero(5**(1 / x_sol + 1 / y_sol) - 6),
     "método sin logaritmos: 5^(1/x) = 3, 5^(1/y) = 2 ⇒ 5^(1/x + 1/y) = 6",
     en=[("solucion", "$3^x = 5 \\implies 3 = 5^{1/x}$"),
         ("solucion", "$6 = 3 \\cdot 2 = 5^{1/x} \\cdot 5^{1/y} = 5^{1/x + 1/y}$")])
V.ok(cero(x_sol * sp.log(3, 5) - 1) and cero(y_sol * sp.log(2, 5) - 1),
     "método general: x log_5 3 = 1 y y log_5 2 = 1",
     en=[("solucion", "$x\\log_5 3 = \\log_5 5 = 1"),
         ("solucion", "$y\\log_5 2 = \\log_5 5 = 1")])
V.ok(not cero(sp.log(3, 5) + sp.log(2, 5) - sp.log(5, 5)) and sp.log(5, 5) == 1,
     "Trampa: log_5 3 + log_5 2 = log_5 6 ≠ log_5 5 = 1")
# Trampa, comprobación: invertir base y argumento (x = log_5 3 en vez de log_3 5)
V.ok(3**1 < 5 and x_sol > 1 and sp.log(3, 5) < 1,
     "Trampa: de 3^x = 5 con 3^1 < 5 se sigue x > 1, y log_5 3 < 1 no lo cumple")
# Criterio de elección: 5^(p/x + q/y) = 3^p 2^q; x/y = log_5 2 / log_5 3 = log_3 2
pp, qq = sp.Rational(3), sp.Rational(-2)
V.ok(cero(5**(pp / x_sol + qq / y_sol) - 3**pp * 2**qq)
     and cero(x_sol / y_sol - sp.log(2, 3))
     and cero(x_sol / y_sol - sp.log(2, 5) / sp.log(3, 5)),
     "Discusión: 5^(p/x + q/y) = 3^p · 2^q (p = 3, q = −2) y x/y = log_5 2 / log_5 3 = log_3 2",
     en=("solucion", r"$\frac{x}{y} = \frac{1/\log_5 3}{1/\log_5 2}"))
# Cociente por potencias: 2 = 5^(1/y) = (5^(1/x))^(x/y) = 3^(x/y); Regla 2: b = k^(1/y) = a^(x/y)
V.ok(cero(3**(x_sol / y_sol) - 2) and cero((5**(1 / x_sol))**(x_sol / y_sol) - 5**(1 / y_sol))
     and all(cero(av**(sp.log(kv, av) / sp.log(kv, bv)) - bv) and cero(sp.log(kv, av) / sp.log(kv, bv) - sp.log(bv, av))
             for av in (sp.S(2), sp.S(3), sp.Rational(1, 2)) for bv in (sp.S(5), sp.S(7)) for kv in (sp.S(6), sp.Rational(1, 3))),
     "cociente por potencias: 3^(x/y) = 2 y, en general, a^(x/y) = b, x/y = log_a b")
# La matemática detrás: 1/x = ln a / ln k y 1/x + 1/y = ln(ab) / ln k
V.ok(cero(1 / x_sol - sp.log(3) / sp.log(5)) and cero(1 / x_sol + 1 / y_sol - sp.log(6) / sp.log(5)),
     "la matemática detrás: 1/x = ln 3 / ln 5 y 1/x + 1/y = ln(3·2) / ln 5")

# Remisión: B2017-1-1 reúne logaritmos de igual base multiplicando los argumentos (clave 2)
from pathlib import Path as _P  # noqa: E402
import comun  # noqa: E402
_pr = {rw["id"]: rw for rw in comun.leer_csv(_P(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(_pr["B2017-1-1"]["clave"].strip() == "2" and r"\log_{10}\dfrac{4}{5}" in _pr["B2017-1-1"]["enunciado"].replace(" ", "")
     and cero(sp.log(sp.Rational(4, 5), 10) + 2 * sp.log(5 * sp.sqrt(5), 10) - 2)
     and cero(sp.log(sp.Rational(4, 5) * 125, 10) - 2),
     "remisión B2017-1-1: log_10(4/5) + 2 log_10(5√5) = log_10(4/5 · 125) = log_10 100 = 2 (clave 2)")

# =============================================================================================
# 3. Prácticas (ninguna repite claves del sub-tema LOG.BASE: 10, 6, 243)
# =============================================================================================
claves_subtema = {10, 6, 243}

# Gemela: 3^x = 5^y = 7 -> 1/x + 1/y = log_7 15
xg, yg = sp.log(7, 3), sp.log(7, 5)
V.confirmar("respuestas", "x", xg)
V.confirmar("respuestas", "y", yg)
ans_g = sp.simplify(7**(1 / xg + 1 / yg))
V.ok(ans_g == 15 and ans_g not in claves_subtema and cero(1 / xg + 1 / yg - sp.log(15, 7)),
     "gemela: 1/x + 1/y = log_7 15 (15 no repite LOG.BASE)",
     en=("respuestas", "$3^0 = 5^0 = 1 \\neq 7$"))
V.ok(3 + 5 == 8 != 15, "gemela, «Si se obtuvo 8»: 3 + 5 = 8 ≠ 3·5 = 15")

# Variación (pregunta inversa): 4^x = 3^y = k (k > 1) y 3/x + 2/y = 2 -> k = 24
sol_k = [r for r in sp.solve(sp.Eq(k_s**2, 4**3 * 3**2), k_s) if r > 1]
V.ok(sol_k == [24] and 4**3 * 3**2 == (2**3 * 3)**2 == 24**2 == 576,
     "variación: k^2 = 4^3 · 3^2 = (2^3 · 3)^2 = 24^2 ⇒ k = 24 (k > 1)",
     en=[("respuestas", r"Como $k > 1$, se tiene $x \neq 0$"),
         ("respuestas", r"\log_k(4^3 \cdot 3^2) = \log_k\bigl((2^3 \cdot 3)^2\bigr) = \log_k 24^2"),
         ("respuestas", r"$\log_k 24^2 = 2 \iff k^2 = 24^2$"),
         ("respuestas", "Como $k > 1$, la única solución es $k = 24$")])
V.excepcion("respuestas", "descarta $k = -24$", "la raíz descartada k = -24 no es la solución declarada k = 24")
kt = sp.S(24)
xt, yt = sp.log(kt, 4), sp.log(kt, 3)
V.confirmar("respuestas", "k", kt)
V.confirmar("respuestas", "x", xt)
V.confirmar("respuestas", "y", yt)
V.ok(cero(3 / xt + 2 / yt - 2) and kt not in claves_subtema and 576 != 24,
     "variación: comprobación 3/x + 2/y = 2 con k = 24 (no repite LOG.BASE)")
V.ok(cero(sp.log(576, 24) - 2) and not cero(sp.log(576, 576) - 2),
     "variación, «Si se obtuvo k = 576»: log_k 576 = 1 daría k = 576, pero la ecuación exige log_k 576 = 2")

# Transferencia: 2^x = 3^y = 12^z con x, y, z no nulos -> 2/x + 1/y = 1/z
kk = sp.Symbol("kk", positive=True)
ok_tr = True
for kv in (sp.S(24), sp.S(5), sp.Rational(7, 3), sp.S(100)):
    xs, ys, zs = sp.log(kv, 2), sp.log(kv, 3), sp.log(kv, 12)
    ok_tr = ok_tr and cero(2 / xs + 1 / ys - 1 / zs) and cero(1 / xs - sp.log(2, kv)) and cero(1 / zs - sp.log(12, kv))
V.ok(ok_tr and 12 == 2**2 * 3 and sp.simplify(2 * sp.log(2, kk) + sp.log(3, kk) - sp.log(12, kk)) == 0,
     "transferencia: 2/x + 1/y = 2 log_k 2 + log_k 3 = log_k 12 = 1/z (varios valores comunes k)")
t_r = sp.Symbol("t_r", real=True)
V.ok(all(sp.solve(sp.Eq(base**t_r, 1), t_r) == [0] for base in (2, 3, 12)),
     "transferencia: 2^t = 1, 3^t = 1 y 12^t = 1 solo con t = 0 (exponencial inyectiva); como x, y, z ≠ 0, k ≠ 1",
     en=("respuestas", r"Sea $k$ el valor común; como $x, y, z \neq 0$"))
kz = sp.S(24)
V.confirmar("respuestas", "k", kz)
V.confirmar("respuestas", "x", sp.log(kz, 2))
V.confirmar("respuestas", "y", sp.log(kz, 3))
V.confirmar("respuestas", "z", sp.log(kz, 12))
V.ok(2**2 + 3 == 7 != 2**2 * 3 == 12 and not cero(sp.log(7, kz) - 1 / sp.log(kz, 12)),
     "transferencia, «Si se obtuvo log_k 7»: 2² + 3 = 7 ≠ 12 y log_k 7 ≠ 1/z")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e); propiedad que conserva la gemela
# =============================================================================================
c_s, d_s = sp.symbols("c_s d_s", positive=True)

# La gemela conserva la propiedad del oficial: bases primas distintas elevadas a un valor común primo k,
# de modo que 1/x + 1/y = log_k(ab) con ab = 15 (no una suma)
V.ok(all(sp.isprime(p_) for p_ in (3, 5, 7)) and len({3, 5, 7}) == 3
     and cero(1 / sp.log(7, 3) + 1 / sp.log(7, 5) - sp.log(3 * 5, 7)),
     "gemela: 3, 5 y el valor común 7 son primos distintos y 1/x + 1/y = log_7(3·5)")

# ---- d combinada: (9/(√10 − 1))^x = (9/(√10 + 1))^y = 7 ⇒ 1/x + 1/y = log_7 9
a_c, b_c = sp.sqrt(10) + 1, sp.sqrt(10) - 1
base1, base2 = 9 / (sp.sqrt(10) - 1), 9 / (sp.sqrt(10) + 1)
x_c, y_c = sp.log(7, base1), sp.log(7, base2)          # base1**x = 7, base2**y = 7
V.ok(sp.radsimp(base1) == a_c and sp.radsimp(base2) == b_c and cero(base1 - a_c) and cero(base2 - b_c)
     and cero(a_c**x_c - 7) and cero(b_c**y_c - 7) and x_c != 0 and y_c != 0,
     "combinada: al racionalizar, 9/(√10 − 1) = √10 + 1 y 9/(√10 + 1) = √10 − 1; con x = log_{√10+1} 7 e y = log_{√10−1} 7 se cumplen las dos potencias",
     en=("respuestas:combinada", r"Con $a = \sqrt{10} + 1$ y $b = \sqrt{10} - 1$"))
V.ok(cero(7**(1 / x_c) - a_c) and cero(7**(1 / y_c) - b_c),
     "combinada: a^x = 7 ⇒ a = 7^(1/x) y b^y = 7 ⇒ b = 7^(1/y)",
     en=("respuestas:combinada", r"\M{a = 7^{1/x}}"))
V.ok(cero(a_c * b_c - 7**(1 / x_c + 1 / y_c)),
     "combinada: ab = 7^(1/x) · 7^(1/y) = 7^(1/x + 1/y)",
     en=("respuestas:combinada", r"\M{ab = 7^{1/x} \cdot 7^{1/y} = 7^{1/x + 1/y}}"))
V.ok(sp.expand(a_c * b_c) == 9 and (10 - 1) == 9,
     "combinada: (√10 + 1)(√10 − 1) = 10 − 1 = 9",
     en=("respuestas:combinada", r"\M{ab = (\sqrt{10} + 1)(\sqrt{10} - 1) = 10 - 1 = 9}"))
N_c = sp.simplify(7**(1 / x_c + 1 / y_c))
V.ok(N_c == 9 and cero(1 / x_c + 1 / y_c - sp.log(9, 7)) and cero(7**sp.log(9, 7) - 9),
     "combinada: 7^(1/x + 1/y) = 9 ⇔ 1/x + 1/y = log_7 9, de modo que N = 9",
     en=[("respuestas:combinada", r"\M{7^{1/x + 1/y} = 9 \iff"),
         ("respuestas:combinada", r"El número pedido es $N = 9$")])
V.ok(sp.expand(a_c * b_c) == 9 != 1 and sp.sqrt(10)**2 - 1**2 == 9,
     "combinada, «Si se obtuvo N = 1»: la suma por diferencia da (√10)² − 1² = 10 − 1 = 9, no 1: (√10 + 1)(√10 − 1) = 9")

# ---- e inversa (1): 3^x = c^y = 5 y 1/x + 1/y = log_5 42 ⇒ c = 14
x1, y1 = sp.log(5, 3), sp.log(5, 14)
V.ok(cero(1 / x1 - sp.log(3, 5)) and cero(1 / y1 - sp.log(14, 5)) and x1 != 0 and y1 != 0
     and all(cero(1 / sp.log(5, c0) - sp.log(c0, 5)) for c0 in (2, 7, 14, 39)),
     "inversa (1): 3^x = 5 ⇒ 1/x = log_5 3 y c^y = 5 ⇒ 1/y = log_5 c (comprobado con c = 2, 7, 14, 39)",
     en=("respuestas:inversa", r"(1) \M{3^x = 5 \implies"))
V.ok(sp.simplify(sp.expand_log(sp.log(3 * c_s, 5), force=True) - (sp.log(3, 5) + sp.log(c_s, 5))) == 0,
     "inversa (1): log_5 3 + log_5 c = log_5(3c) para c > 0",
     en=("respuestas:inversa", r"\log_{5} 3 + \log_{5} c = \log_{5}(3c)"))
sol_c = sp.solve(sp.Eq(sp.log(3 * c_s, 5), sp.log(42, 5)), c_s)
V.ok(sol_c == [14] and cero(sp.log(3 * 14, 5) - sp.log(42, 5)) and not cero(sp.log(3 * 13, 5) - sp.log(42, 5)),
     "inversa (1): log_5(3c) = log_5 42 ⇔ 3c = 42 ⇒ c = 14 (única solución con c > 0)",
     en=[("respuestas:inversa", r"\log_{5}(3c) = \log_{5} 42 \iff 3c = 42"),
         ("respuestas:inversa", r"\M{c = 14}, que cumple"),
         ("respuestas:inversa", "Es el único valor")])
V.ok(cero(5**(1 / x1) * 5**(1 / y1) - 42) and 3 * 14 == 42 and cero(1 / x1 + 1 / y1 - sp.log(42, 5)),
     "inversa (1): con c = 14, 5^(1/x) · 5^(1/y) = 3 · 14 = 42 y 1/x + 1/y = log_5 42",
     en=("respuestas:inversa", r"Comprobación: \M{5^{1/x} \cdot 5^{1/y} = 3 \cdot 14 = 42}"))
V.ok(3 + 39 == 42 and 3 * 39 != 42 and sp.log(3 * 39, 5) != sp.log(42, 5),
     "inversa (1), «Si se obtuvo c = 39»: 3 + 39 = 42, pero el producto 3 · 39 = 117 no es 42")

# ---- e inversa (2): a^x = b^y = 63 y 1/x + 1/y = 1, 2 ≤ a ≤ b enteros ⇒ ab = 63
V.ok(all(cero(1 / sp.log(63, a0) - sp.log(a0, 63)) for a0 in (3, 7, 9, 21)),
     "inversa (2): a^x = 63 ⇒ 1/x = log_63 a (y lo mismo con b)",
     en=("respuestas:inversa", r"(2) \M{\dfrac{1}{x} = \log_{63} a}"))
V.ok(all(cero(sp.log(a0 * b0, 63) - 1) == (a0 * b0 == 63) for a0 in range(1, 100) for b0 in range(1, 100))
     and sp.simplify(sp.expand_log(sp.log(c_s * d_s, 63), force=True) - sp.log(c_s, 63) - sp.log(d_s, 63)) == 0,
     "inversa (2): log_63(ab) = 1 ⇔ ab = 63 (comprobado para todo par de enteros de 1 a 99)",
     en=("respuestas:inversa", r"\log_{63}(ab) = 1 \iff ab = 63"))
V.ok(sp.divisors(63) == [1, 3, 7, 9, 21, 63] and sp.factorint(63) == {3: 2, 7: 1}
     and [d_ for d_ in sp.divisors(63) if d_ >= 2 and d_ * d_ <= 63] == [3, 7] and 7**2 <= 63 < 8**2,
     "inversa (2): con a ≤ b y ab = 63 se tiene a² ≤ 63, a ≤ 7, y a ≥ 2 divide a 63 = 3²·7: a ∈ {3, 7}",
     en=("respuestas:inversa", r"Como $a \le b$, es $a^2 \le ab = 63$"))
pares_e = [(a0, 63 // a0) for a0 in range(2, 64) if 63 % a0 == 0 and 63 // a0 >= a0]
V.ok(pares_e == [(3, 21), (7, 9)] and 63 // 3 == 21 and 63 // 7 == 9,
     "inversa (2): los pares 2 ≤ a ≤ b con ab = 63 son (3, 21) y (7, 9) y no hay otros",
     en=("respuestas:inversa", r"$a = 3$: $b = \dfrac{63}{3} = 21$"))
V.ok(all(cero(sp.log(a0, 63) + sp.log(b0, 63) - 1) and cero(1 / sp.log(63, a0) + 1 / sp.log(63, b0) - 1)
         for a0, b0 in pares_e),
     "inversa (2): con (3, 21) y (7, 9), 1/x + 1/y = log_63 a + log_63 b = log_63 63 = 1",
     en=("respuestas:inversa", r"Comprobación: \M{\log_{63} 3 + \log_{63} 21"))
V.ok(1 * 63 == 63 and (1, 63) not in pares_e and all(sp.Integer(1)**t0 == 1 for t0 in (-2, 0, 3, sp.Rational(1, 2))) and 1 != 63,
     "inversa (2), «Si se obtuvo también (1, 63)»: 1·63 = 63 cumple ab = 63, pero 1^x = 1 nunca vale 63")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"9"},
    "inversa (1)": {"14"},
    "inversa (2)": {"3", "21", "7", "9"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
