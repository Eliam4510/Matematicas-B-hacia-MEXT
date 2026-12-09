"""Verificación de MEXT 2017 · Sección 1 · Pregunta 1 (B2017-1-1).

Los renglones numéricos de la Solución se comprueban solos (SymPy evalúa cada igualdad). Aquí van
la clave, el dominio, la descomposición en primos de la Discusión, los dos métodos, la Trampa y
las tres prácticas con sus datos (ninguna da la respuesta del oficial).

Uso:  python contenido/oficiales/B2017-1-1/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
a, b = V.simbolos("a b")


def L10(u):
    """log₁₀ u, exacto para SymPy."""
    return sp.log(u, 10)


def cero(expr):
    """expr = 0 exactamente (simplificación) o con 40 cifras."""
    e = sp.simplify(expr)
    return e == 0 or abs(sp.N(e, 40)) < sp.Float("1e-30")


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
total = L10(sp.Rational(4, 5)) + 2 * L10(5 * sp.sqrt(5))
V.ok(sp.Rational(4, 5) > 0 and 5 * sp.sqrt(5) > 0, "dominio: los dos argumentos son positivos")
V.ok(cero(total - 2) and sp.simplify(sp.expand_log(total, force=True) - 2) == 0 or cero(total - 2),
     "log₁₀(4/5) + 2·log₁₀(5√5) = 2 (cálculo independiente con SymPy)")
V.clave([2])

# Pasos de la Solución con letras: 2 log u = log u²; (5√5)² = 125; (4/5)·125 = 100
V.ok(sp.expand((5 * sp.sqrt(5))**2) == 125 and sp.Rational(4, 5) * 125 == 100 and 100 == 10**2,
     "(5√5)² = 25·5 = 125; (4/5)·125 = 100 = 10²")
V.ok(abs(sp.N(L10(sp.Rational(4, 5)), 6) + sp.Float("0.0969100", 6)) < 1e-6
     and abs(sp.N(2 * L10(5 * sp.sqrt(5)), 6) - sp.Float("2.0969100", 6)) < 1e-6
     and abs(sp.N(total, 30) - 2) < sp.Float("1e-25"),
     "comprobación decimal: log₁₀(4/5) ≈ −0.097, 2 log₁₀ 5√5 ≈ 2.097, suma 2.000")
# La comprobación decimal sale de log₁₀ 2 ≈ 0.3010, que el examen suele dar
V.ok(cero(L10(sp.Rational(4, 5)) - (3 * L10(2) - 1)) and sp.Rational(4, 5) == sp.Rational(2**3, 10)
     and cero(2 * L10(5 * sp.sqrt(5)) - 3 * (1 - L10(2)))
     and abs(3 * sp.Float("0.3010") - 1 - sp.Float("-0.097")) < 1e-9
     and abs(3 * (1 - sp.Float("0.3010")) - sp.Float("2.097")) < 1e-9
     and abs(sp.Float("-0.097") + sp.Float("2.097") - 2) < 1e-9,
     "comprobación con log₁₀ 2 ≈ 0.3010: log₁₀(4/5) = 3 log₁₀ 2 − 1 ≈ −0.097 y 2 log₁₀ 5√5 = 3(1 − log₁₀ 2) ≈ 2.097",
     en=[("solucion", r"Comprobación, con $\log_{10} 2 \approx 0.3010$"),
         ("solucion", r"y $2\log_{10} 5\sqrt{5} = 3(1 - \log_{10} 2)")])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Números 2^a·5^b
V.ok(sp.Rational(4, 5) == 2**2 * sp.Rational(1, 5) and (5 * sp.sqrt(5))**2 == 5**3
     and sp.Rational(4, 5) * (5 * sp.sqrt(5))**2 == 2**2 * 5**2 == 10**2,
     "4/5 = 2²·5⁻¹; (5√5)² = 5³; el producto es 2²·5² = 10²",
     en=[("solucion", r"$\dfrac{4}{5} = 2^2 \cdot 5^{-1}$"),
         ("solucion", "\\Ini{\\dfrac{4}{5} \\cdot \\bigl(5\\sqrt{5}\\bigr)^2}")])
ap = sp.Symbol("ap", positive=True)
V.ok(sp.simplify(sp.expand_log(sp.log(2**ap * 5**ap, 10), force=True) - ap * (sp.log(2, 10) + sp.log(5, 10))) == 0
     and cero(L10(2) + L10(5) - 1) and all(cero(L10(2**n * 5**n) - n) for n in range(0, 7)),
     "log₁₀(2^a·5^a) = a(log₁₀ 2 + log₁₀ 5) = a, con log₁₀ 2 + log₁₀ 5 = log₁₀ 10 = 1",
     en=("solucion", "\\M{\\log_{10}\\bigl(2^a 5^a\\bigr)"))
V.ok(not cero(L10(2**3 * 5**2) - 3) and not cero(L10(2**2 * 5) - 2),
     "con un 2 o un 5 sin pareja el resultado no es entero (log₁₀ 200 y log₁₀ 20 no son enteros)")
# Exponentes iguales NO bastan para un resultado entero;
# el resultado es el exponente común, entero solo si ese exponente lo es.
V.ok(cero(L10(sp.sqrt(2) * sp.sqrt(5)) - L10(sp.sqrt(10))) and cero(L10(sp.sqrt(10)) - sp.Rational(1, 2))
     and not sp.Rational(1, 2).is_integer,
     "exponente común 1/2: log₁₀(√2·√5) = log₁₀ √10 = 1/2, que no es entero",
     en=("solucion", r"\log_{10}\sqrt{10} = \frac{1}{2}"))
V.ok(all(cero(L10(2**q * 5**q) - q) and (q.is_integer is not True) == (q.q != 1)
         for q in (sp.Rational(1, 2), sp.Rational(3, 2), sp.Rational(-2, 3), sp.Integer(2), sp.Integer(-1))),
     "exponentes iguales a: log₁₀(2^a·5^a) = a, entero solo si a lo es (a = 1/2, 3/2, −2/3, 2, −1)")
# Condición necesaria (Discusión y Regla 2): log₁₀(2^a·5^b) = b + (a − b)·log₁₀ 2 (identidad), y con a ≠ b
# racionales el resultado es irracional. Demostración: si log₁₀ 2 = p/q (p, q enteros positivos), entonces
# 10^p = 2^q; 5 divide a 10^p pero no a 2^q (5 es primo y no divide a 2), contradicción: log₁₀ 2 es irracional;
# y si b + (a − b) log₁₀ 2 = c fuera racional con a ≠ b, log₁₀ 2 = (c − b)/(a − b) sería racional.
V.ok(all(cero(L10(2**ea * 5**eb) - (eb + (ea - eb) * L10(2)))
         for ea in (sp.Integer(3), sp.Rational(1, 2), sp.Integer(-1)) for eb in (sp.Integer(2), sp.Rational(3, 2))),
     "log₁₀(2^a·5^b) = b + (a − b)·log₁₀ 2 (identidad, con log₁₀ 5 = 1 − log₁₀ 2)")
pp_, qq_ = sp.symbols("pp_ qq_", positive=True, integer=True)
ea_, eb_, c_, l_ = sp.symbols("ea_ eb_ c_ l_")
# 5 | 10^p para todo p ≥ 1: identidad simbólica 10^p = 5 · (2 · 10^(p−1)).
# 5 ∤ 2^q para todo q ≥ 1: 2⁴ = 16 ≡ 1 (mod 5), de modo que 2^q = (2⁴)^m · 2^r ≡ 2^r (mod 5) con q = 4m + r y
# r ∈ {0, 1, 2, 3}; los cuatro residuos 1, 2, 4, 3 son no nulos (comprobación finita que cubre todo q, sin rango).
V.ok(sp.isprime(5) and sp.expand(10**pp_ - 5 * 2 * 10**(pp_ - 1)) == 0
     and pow(2, 4, 5) == 1 and [pow(2, r, 5) for r in range(4)] == [1, 2, 4, 3]
     and sp.solve(sp.Eq(eb_ + (ea_ - eb_) * l_, c_), l_) == [(c_ - eb_) / (ea_ - eb_)],
     "log₁₀ 2 es irracional (10^p = 2^q es imposible: 5 | 10^p y 5 ∤ 2^q); si b + (a − b) log₁₀ 2 = c fuese racional con "
     "a ≠ b, log₁₀ 2 = (c − b)/(a − b) lo sería: con exponentes racionales distintos el resultado nunca es racional, y menos entero "
     "· respalda la última frase del apartado 1 de la Discusión y la Regla 2")

# 2.2 Métodos
V.ok(cero(L10(sp.Rational(4, 5) * 125) - 2) and sp.Rational(4, 5) * 125 == 100,
     "método directo: log₁₀(4/5 · 125) = log₁₀ 100 = 2",
     en=("solucion", "\\M{\\log_{10}\\left(\\dfrac{4}{5} \\cdot 125\\right) = \\log_{10} 100 = 2}"))
V.ok(cero(L10(sp.Rational(4, 5)) - (2 * L10(2) - L10(5)))
     and cero(2 * L10(5 * sp.sqrt(5)) - 3 * L10(5)) and sp.Rational(2) * sp.Rational(3, 2) == 3
     and cero(2 * L10(2) + 2 * L10(5) - 2) and cero(L10(2) + L10(5) - L10(10)),
     "método general: log(4/5) = 2 log 2 − log 5; 2 log 5√5 = 3 log 5; 2 log 2 + 2 log 5 = 2",
     en=[("solucion", "\\M{\\log_{10}\\dfrac{4}{5} = 2\\log_{10} 2 - \\log_{10} 5}"),
         ("solucion", "\\M{2\\log_{10} 5\\sqrt{5} = 2 \\cdot"),
         ("solucion", r"\M{(2\log_{10} 2 - \log_{10} 5) + 3\log_{10} 5"),
         ("solucion", r"\SigA{= 2\log_{10} 10 = 2}")])
al = L10(2)
V.ok(cero(L10(5) - (1 - al)) and cero(L10(sp.Rational(4, 5)) - (3 * al - 1))
     and abs(sp.N(3 * al - 1, 20) - sp.N(L10(sp.Rational(4, 5)), 20)) < sp.Float("1e-15"),
     "en función de a = log₁₀ 2: log₁₀ 5 = 1 − a y log₁₀(4/5) = 2a − (1 − a) = 3a − 1")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(2 * 5 * sp.sqrt(5) == 10 * sp.sqrt(5) and sp.Rational(4, 5) * 10 * sp.sqrt(5) == 8 * sp.sqrt(5)
     and not cero(L10(8 * sp.sqrt(5)) - 2) and abs(sp.N(L10(8 * sp.sqrt(5)), 6) - sp.Float("1.2523", 5)) < 1e-3,
     "Trampa: el argumento erróneo 8√5 no es una potencia de 10 y da log₁₀ 8√5 ≈ 1.25 ≠ 2")
V.ok(2 * L10(10) == 2 and L10(2 * 10) == L10(20) and abs(sp.N(L10(20), 4) - sp.Float("1.301", 4)) < 1e-3,
     "Trampa, comprobación: 2 log₁₀ 10 = 2, pero log₁₀(2·10) = log₁₀ 20 ≈ 1.30")
# Segundo desliz (5√5)² = 25√5 → argumento 20√5, que no es potencia de 10
V.ok(sp.expand((5 * sp.sqrt(5))**2) == 125 and sp.expand((5 * sp.sqrt(5))**2) != 25 * sp.sqrt(5)
     and sp.Rational(4, 5) * 25 * sp.sqrt(5) == 20 * sp.sqrt(5)
     and not sp.N(L10(20 * sp.sqrt(5)), 30).equals(sp.floor(sp.N(L10(20 * sp.sqrt(5)), 30))) and 25 * 5 == 125,
     "Trampa: elevar solo el 5 da 25√5 y el argumento (4/5)·25√5 = 20√5, que no es potencia de 10; lo correcto es 25·5 = 125")

# Regla 2, con a = b el resultado es a (para todo a racional)
V.ok(all(cero(L10(2**q * 5**q) - q) for q in (sp.Rational(1, 2), sp.Integer(3), sp.Rational(-2, 3))),
     "Regla 2: con a = b, log₁₀(2^a 5^a) = a (el caso a ≠ b es la comprobación de irracionalidad de la Discusión)")

# Remisiones de la Discusión, contra enunciado y clave
_pr = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(r"\log_2" in _pr["B2007-1-3"]["enunciado"] and r"\sqrt{2}" in _pr["B2007-1-3"]["enunciado"]
     and _pr["B2007-1-3"]["respuesta_oficial"].strip() == "1"
     and cero(4 * sp.log(sp.sqrt(2), 2) - sp.log(3, 2) / 2 + sp.log(sp.sqrt(3) / 2, 2) - 1),
     "cita: MEXT 2007 · Sección 1 · Pregunta 3, misma mecánica en base 2 (clave 1)")
_e19 = _pr["B2019-1-6"]["enunciado"]
V.ok(r"\log_{10}2 \approx 0.3010" in _e19 and r"\log_{10}3 \approx 0.4771" in _e19 and "6^{100}" in _e19
     and cero(L10(6**100) - 100 * (L10(2) + L10(3))) and "① 78" in _pr["B2019-1-6"]["respuesta_oficial"],
     "cita: MEXT 2019 · Sección 1 · Pregunta 6 da log₁₀ 2 y log₁₀ 3 como datos: log₁₀ 6¹⁰⁰ = 100(log₁₀ 2 + log₁₀ 3) (clave 78)")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: log₁₀(5/4) + 2 log₁₀ 40√5 = 4
G = L10(sp.Rational(5, 4)) + 2 * L10(40 * sp.sqrt(5))
V.ok(cero(G - 4) and sp.expand((40 * sp.sqrt(5))**2) == 8000 == 1600 * 5 and sp.Rational(5, 4) * 8000 == 10**4
     and 8000 / sp.Integer(4) == 2000,
     "gemela: 2 log₁₀ 40√5 = log₁₀ 8000; (5/4)·8000 = 10⁴; el total es log₁₀ 10⁴ = 4")
V.ok(sp.Rational(5, 4) > 0 and 40 * sp.sqrt(5) > 0 and sp.simplify(G) != 2,
     "gemela: dominio positivo y respuesta 4 ≠ 2 (la del oficial)")
from claves_oficiales import clave_de_algun_oficial as _clave_gem  # noqa: E402
V.ok(_clave_gem(4) == [] and "B2007-1-3" in _clave_gem(1),
     "gemela: la respuesta 4 no es la clave de ningún oficial (la respuesta 1 sería la clave de MEXT 2007 · Sección 1 · Pregunta 3)")
V.ok(not cero(L10(100 * sp.sqrt(5)) - 4) and 2 * 40 * sp.sqrt(5) == 80 * sp.sqrt(5)
     and sp.Rational(5, 4) * 80 * sp.sqrt(5) == 100 * sp.sqrt(5),
     "gemela, «Si se obtuvo log₁₀ 100√5»: 2·40√5 = 80√5, (5/4)·80√5 = 100√5 y log₁₀ 100√5 no es 4"
)
# Variación: log₁₀(9√2/5) = (3/2)a + 2b − 1, con a = log₁₀ 2 y b = log₁₀ 3
aa, bb = L10(2), L10(3)
V.ok(cero(L10(9 * sp.sqrt(2) / 5) - (sp.Rational(3, 2) * aa + 2 * bb - 1))
     and cero(L10(sp.Rational(9, 1) * sp.sqrt(2) / 5) - (2 * bb + aa / 2 - L10(5)))
     and cero(L10(5) - (1 - aa)),
     "variación: log₁₀(9√2/5) = 2b + a/2 − log₁₀ 5, con log₁₀ 5 = 1 − a, es (3/2)a + 2b − 1")
V.ok(abs(sp.N(sp.Rational(3, 2) * sp.Float("0.3010") + 2 * sp.Float("0.4771") - 1, 6) - sp.Float("0.4057", 4)) < 1e-4
     and abs(sp.N(L10(sp.Rational(9, 1) * sp.sqrt(2) / 5), 6) - sp.Float("0.4058", 4)) < 1e-4
     and abs(sp.N(9 * sp.sqrt(2) / 5, 6) - sp.Float("2.5456", 5)) < 1e-4,
     "variación: con a ≈ 0.3010 y b ≈ 0.4771, 0.4515 + 0.9542 − 1 ≈ 0.406 y log₁₀ 2.5456 ≈ 0.406",
     en=("respuestas", "Comprobación, con $a \\approx 0.3010$"))
V.ok(cero(aa / 2 + 2 * bb - L10(5) - (sp.Rational(3, 2) * aa + 2 * bb - 1)),
     "variación, «Si se obtuvo»: a/2 + 2b − log₁₀ 5 es igual al resultado, pero aún contiene log₁₀ 5 y no está en a y b",
)
V.ok(sp.Rational(3, 2) * aa + 2 * bb - 1 != 2 and 2 != 1, "variación: el resultado depende de a y b; no es la respuesta del oficial")

# Transferencia
T1 = sp.log(sp.sqrt(12), 2) + sp.log(sp.sqrt(sp.Rational(16, 3)), 2)
V.ok(cero(T1 - 3) and 12 * sp.Rational(16, 3) == 64 == 2**6 and sp.Rational(1, 2) * 6 == 3,
     "transferencia (1): ½ log₂ 12 + ½ log₂ 16/3 = ½ log₂ 64 = 3")
T2 = 7**(2 * sp.log(3, 7) + sp.log(2, 7))
V.ok(sp.simplify(T2) == 18 and 3**2 * 2 == 18,
     "transferencia (2): 7^(2 log₇ 3 + log₇ 2) = 7^(log₇ 18) = 18")
V.ok(sp.log(64, 2) == 6 and sp.log(64, 2) != T1,
     "transferencia, «Si se obtuvo 6»: sin el factor ½, log₂ 64 = 6 ≠ 3")
V.ok(T1 != 2 and T2 != 2 and G != 2 and sp.Rational(3, 2) * aa + 2 * bb - 1 != 2,
     "prácticas: ninguna respuesta coincide con la del oficial (2)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (1 d), inversa (1 e) e intención (1 f)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

xp, yp, kp, cp, ap, up, mp = (sp.Symbol(n_, positive=True) for n_ in ("xp", "yp", "kp", "cp", "ap", "up", "mp"))
tq = sp.Symbol("tq")

# La gemela conserva la propiedad del oficial: el producto de los argumentos, tras pasar el coeficiente 2 al
# exponente, es una potencia de 10 (oficial: 4/5 · (5√5)² = 100; gemela: 5/4 · (40√5)² = 10⁴).
V.ok(sp.Rational(4, 5) * (5 * sp.sqrt(5))**2 == 100 == 10**2
     and sp.expand(sp.Rational(5, 4) * (40 * sp.sqrt(5))**2) == 10**4
     and sp.factorint(100) == {2: 2, 5: 2} and sp.factorint(10**4) == {2: 4, 5: 4},
     "gemela: el producto de los argumentos es una potencia de 10, como en el oficial (oficial 100 = 2²·5², gemela 10⁴ = 2⁴·5⁴)")

# ---- Combinada (1 d): log₁₀ x + log₁₀ y = 2 y x + y = 29, con x, y > 0 -------------------------
V.ok(cero(sp.expand_log(L10(xp) + L10(yp) - L10(xp * yp), force=True)) and sp.solve(sp.Eq(L10(up), 2), up) == [100],
     "combinada: log₁₀ x + log₁₀ y = log₁₀(xy) para x, y > 0, y log₁₀(xy) = 2 equivale a xy = 100",
     en=[("respuestas:combinada", r"\log_{10} x + \log_{10} y = \log_{10}(xy) = 2"),
         ("respuestas:combinada", r"xy = 10^2 = 100")])
V.ok(sp.expand((tq - xp) * (tq - yp) - (tq**2 - (xp + yp) * tq + xp * yp)) == 0
     and sp.expand((tq - 4) * (tq - 25)) == tq**2 - 29 * tq + 100,
     "combinada: (t − x)(t − y) = t² − (x + y)t + xy; con x + y = 29 y xy = 100, x e y son raíces de t² − 29t + 100",
     en=("respuestas:combinada", "son las raíces de"))
V.ok(sp.discriminant(tq**2 - 29 * tq + 100, tq) == 441 == 21**2,
     "combinada: D = 29² − 4·100 = 441 = 21²",
     en=("respuestas:combinada", r"\M{D = 29^2 - 4 \cdot 100 = 441 = 21^2}"))
V.ok(sorted(sp.solve(sp.Eq(tq**2 - 29 * tq + 100, 0), tq)) == [4, 25] and {(29 + 21) / sp.Integer(2), (29 - 21) / sp.Integer(2)} == {25, 4},
     "combinada: t = (29 ± 21)/2 da t = 25 o t = 4",
     en=("respuestas:combinada", r"\M{t = \dfrac{29 \pm 21}{2}}"))
sol_sist = sp.solve([sp.Eq(xp * yp, 100), sp.Eq(xp + yp, 29)], [xp, yp], dict=True)
V.ok(len(sol_sist) == 2 and {(d_[xp], d_[yp]) for d_ in sol_sist} == {(4, 25), (25, 4)}
     and all(cero(L10(d_[xp]) + L10(d_[yp]) - 2) and d_[xp] + d_[yp] == 29 and d_[xp] > 0 and d_[yp] > 0 for d_ in sol_sist),
     "combinada (2): el sistema tiene exactamente las soluciones (4, 25) y (25, 4), con x, y > 0, y cumplen las dos condiciones originales",
     en=("respuestas:combinada", "Las dos raíces son positivas"))
V.ok(sp.expand((xp + yp)**2 - 2 * xp * yp - (xp**2 + yp**2)) == 0 and 29**2 - 2 * 100 == 641 and 4**2 + 25**2 == 641,
     "combinada (1): x² + y² = (x + y)² − 2xy = 841 − 200 = 641, igual que 4² + 25²",
     en=("respuestas:combinada", r"\M{x^2 + y^2 = (x + y)^2 - 2xy = 29^2 - 2 \cdot 100 = 641}"))
# Usa de verdad las dos ideas: xy = 100 sola deja infinitos pares y la suma sola también; juntas fijan (4, 25)
V.ok(all(a_ * b_ == 100 and a_ + b_ != 29 for a_, b_ in ((5, 20), (10, 10), (1, 100)))
     and all(a_ + b_ == 29 and a_ * b_ != 100 for a_, b_ in ((9, 20), (14, 15), (1, 28))),
     "combinada: xy = 100 sola admite (5, 20), (10, 10), (1, 100) y x + y = 29 sola admite (9, 20), (14, 15), (1, 28): hacen falta las dos condiciones")
V.ok(not clave_de_algun_oficial(641) and 641 != 2 and {4, 25} != {2},
     "combinada: la respuesta 641 (y el par 4, 25) no es la clave de ningún oficial")
V.ok(sp.discriminant(tq**2 - 29 * tq + 2, tq) == 833 and not sp.sqrt(833).is_rational,
     "combinada, «Si se obtuvo xy = 2»: con xy = 2 y x + y = 29 el discriminante es 833, que no es cuadrado perfecto (raíces irracionales)")

# ---- Inversa (1 e): log₁₀(4/5) + 2 log₁₀ a = c ----------------------------------------------------
def f_inv(av):
    return L10(sp.Rational(4, 5)) + 2 * L10(av)


V.ok(cero(sp.expand_log(f_inv(ap) - L10(sp.Rational(4, 5) * ap**2), force=True)) and sp.solve(sp.Eq(L10(up), 3), up) == [1000],
     "inversa (1): log₁₀(4/5) + 2 log₁₀ a = log₁₀((4/5)a²) para a > 0, y log₁₀ u = 3 equivale a u = 1000",
     en=[("respuestas:inversa", r"\Sig{= \log_{10}\left(\dfrac{4}{5}\,a^2\right) = 3}"),
         ("respuestas:inversa", r"\M{\dfrac{4}{5}\,a^2 = 10^3 = 1000}")])
ar_ = sp.Symbol("ar_", real=True)
V.ok(sp.solve(sp.Eq(sp.Rational(4, 5) * ar_**2, 1000), ar_) == [-25 * sp.sqrt(2), 25 * sp.sqrt(2)] and 625 * 2 == 1250
     and sp.solve(sp.Eq(sp.Rational(4, 5) * ap**2, 1000), ap) == [25 * sp.sqrt(2)] and cero(f_inv(25 * sp.sqrt(2)) - 3),
     "inversa (1): (4/5)a² = 1000 da a² = 1250 = 625·2 y, con a > 0, a = 25√2 (−25√2 no está en el dominio); f(25√2) = 3",
     en=("respuestas:inversa", r"\M{a^2 = 1250 = 625 \cdot 2}, de donde"))
V.ok(sp.Rational(4, 5) * (25 * sp.sqrt(2))**2 == 1000 == 10**3,
     "inversa (1), comprobación: (4/5)(25√2)² = (4/5)·1250 = 1000 = 10³",
     en=("respuestas:inversa", "Comprobación"))
a_c = sp.sqrt(sp.Rational(5, 4) * 10**cp)
V.ok(sp.solve(sp.Eq(sp.Rational(4, 5) * ap**2, 10**cp), ap**2) == [sp.Rational(5, 4) * 10**cp]
     and sp.simplify(a_c - sp.sqrt(5) / 2 * 10**(cp / 2)) == 0 and cero(f_inv(a_c) - cp),
     "inversa (2): a² = (5/4)·10^c y a = (√5/2)·10^(c/2) cumple log₁₀(4/5) + 2 log₁₀ a = c para todo c",
     en=[("respuestas:inversa", r"\M{\dfrac{4}{5}\,a^2 = 10^c}, de donde"), ("respuestas:inversa", r"\M{a = \dfrac{\sqrt{5}}{2} \cdot 10^{c/2}}")])
V.ok(sp.simplify(a_c.subs(cp, 3) - 25 * sp.sqrt(2)) == 0 and sp.sqrt(50) == 5 * sp.sqrt(2),
     "inversa (2): con c = 3, (√5/2)·10^(3/2) = (√5/2)·10√10 = 5√50 = 25√2, igual que (1)",
     en=("respuestas:inversa", "Con $c = 3$"))
V.ok(sp.simplify(a_c.subs(cp, 2) - 5 * sp.sqrt(5)) == 0 and cero(f_inv(5 * sp.sqrt(5)) - 2),
     "inversa (2): con c = 2, a = (√5/2)·10 = 5√5, el número del problema original, y el resultado es 2",
     en=("respuestas:inversa", "Con $c = 2$"))
# Unicidad: a ↦ f(a) es estrictamente creciente en (0, ∞) y recorre todo ℝ (límites −∞ y +∞)
V.ok(sp.simplify(sp.diff(f_inv(ap), ap) - 2 / (ap * sp.log(10))) == 0
     and sp.limit(f_inv(ap), ap, 0, "+") == -sp.oo and sp.limit(f_inv(ap), ap, sp.oo) == sp.oo,
     "inversa: f'(a) = 2/(a ln 10) > 0 y los límites en 0⁺ y +∞ son −∞ y +∞: cada c se alcanza exactamente una vez con a > 0")
V.ok(sp.Rational(4, 5) * 1250 == 1000 and not cero(f_inv(1250) - 3) and sp.Rational(1250) == (25 * sp.sqrt(2))**2,
     "inversa, «Si se obtuvo a = 1250»: 1250 = a², y f(1250) ≠ 3")
V.ok(not clave_de_algun_oficial(25 * sp.sqrt(2)),
     "inversa: la respuesta 25√2 no es la clave de ningún oficial")

# ---- Intención (1 f): N(n) = log₁₀(4/5) + n·log₁₀(5√5), con n racional --------------------------
# La incógnita es el coeficiente n, y la propiedad de los números del oficial (exponentes de 2 y
# de 5 que se igualan solo con dos factores 5√5) fija n = 2 como único coeficiente racional que funciona.
nq = sp.Symbol("nq", rational=True)
l2 = sp.log(2, 10)


def N_n(nv):
    return L10(sp.Rational(4, 5)) + nv * L10(5 * sp.sqrt(5))


u_n = sp.Rational(3, 2) * nq - 1
v_n = 3 - sp.Rational(3, 2) * nq
# (1) coeficiente al exponente y descomposición en primos
V.ok(sp.simplify(sp.powsimp((5 * sp.sqrt(5))**nq, force=True) - 5**(sp.Rational(3, 2) * nq)) == 0
     and 5 * sp.sqrt(5) == 5**sp.Rational(3, 2) and sp.Rational(4, 5) == 2**2 * sp.Integer(5)**-1
     and all(cero(N_n(nv) - (L10(sp.Rational(4, 5)) + L10((5 * sp.sqrt(5))**nv))) for nv in (1, 2, sp.Rational(4, 3), sp.Rational(-3, 7), sp.Rational(5, 2))),
     "intención (1): n log₁₀ 5√5 = log₁₀(5√5)^n, con 4/5 = 2²·5⁻¹ y (5√5)^n = 5^(3n/2)",
     en=[("respuestas:intencion", r"\Ini[(1)]{N(n)}"),
         ("respuestas:intencion", r"$\dfrac{4}{5} = 2^2 \cdot 5^{-1}$ y $\bigl(5\sqrt{5}\bigr)^n")])
V.ok(sp.simplify(sp.Rational(4, 5) * 5**(sp.Rational(3, 2) * nq) - 2**2 * 5**(sp.Rational(3, 2) * nq - 1)) == 0
     and all(cero(N_n(nv) - L10(2**2 * sp.Integer(5)**(sp.Rational(3, 2) * nv - 1))) for nv in (1, 2, sp.Rational(4, 3), sp.Rational(-3, 7))),
     "intención (1): N(n) = log₁₀(2²·5^(3n/2 − 1)) (se suman los exponentes de 5)",
     en=("respuestas:intencion", r"\M{N(n) = \log_{10}\bigl(2^2 \cdot 5^{3n/2 - 1}\bigr)}"))
expr_1 = 2 * l2 + (sp.Rational(3, 2) * nq - 1) * L10(5)
expr_2 = u_n + v_n * l2
V.ok(cero(sp.expand_log(sp.log(2**2 * 5**(sp.Rational(3, 2) * nq - 1), 10), force=True) - expr_1)
     and cero(sp.expand(expr_1.subs(L10(5), 1 - l2)) - sp.expand(expr_2)) and cero(L10(5) - (1 - l2))
     and sp.expand(2 - (sp.Rational(3, 2) * nq - 1) - v_n) == 0
     and all(cero(N_n(nv) - expr_2.subs(nq, nv)) for nv in (0, 1, 2, sp.Rational(4, 3), sp.Rational(-3, 7), sp.Rational(5, 2))),
     "intención (1): N(n) = 2 log₁₀ 2 + (3n/2 − 1) log₁₀ 5 = (3n/2 − 1) + (3 − 3n/2) log₁₀ 2 (identidad en n; comprobada en seis valores)",
     en=[("respuestas:intencion", r"\Sig{= 2\log_{10} 2 + \left(\dfrac{3n}{2} - 1\right)\log_{10} 5}"),
         ("respuestas:intencion", r"\M{N(n) = \left(\dfrac{3n}{2} - 1\right) + \left(3 - \dfrac{3n}{2}\right)\log_{10} 2}")])
V.ok(u_n.subs(nq, sp.Rational(7, 3)).is_rational and v_n.subs(nq, sp.Rational(7, 3)).is_rational
     and sp.Poly(u_n, nq).all_coeffs() == [sp.Rational(3, 2), -1] and sp.Poly(v_n, nq).all_coeffs() == [sp.Rational(-3, 2), 3],
     "intención (1): u = 3n/2 − 1 y v = 3 − 3n/2 tienen coeficientes racionales: son racionales si n lo es",
     en=("respuestas:intencion", r"Con $u = \dfrac{3n}{2} - 1$ y $v = 3 - \dfrac{3n}{2}$"))
# (2) irracionalidad de log₁₀ 2: 10^r = 2^s imposible (5 | 10^r = 5·(2·10^(r−1)) y 5 ∤ 2^s)
rr, ss = sp.symbols("rr ss", integer=True, positive=True)
V.ok(sp.N(l2, 30) > 0 and sp.simplify(10**rr - 5 * (2 * 10**(rr - 1))) == 0
     and pow(2, 4, 5) == 1 and [pow(2, k_, 5) for k_ in range(4)] == [1, 2, 4, 3],
     "intención (2): log₁₀ 2 > 0; si fuera r/s, 10^r = 2^s; 10^r = 5·(2·10^(r−1)) es múltiplo de 5 y 2^s no (2⁴ ≡ 1 mod 5 y los residuos de 2^0..2^3 son 1, 2, 4, 3): log₁₀ 2 es irracional",
     en=[("respuestas:intencion", r"(2) Si $\log_{10} 2 = \dfrac{r}{s}$"),
         ("respuestas:intencion", r"Imposible: 5 divide a $10^r$")])
uu, vv, ww = sp.symbols("uu vv ww", rational=True)
V.ok(sp.simplify(((uu + vv * l2) - uu) / vv - l2) == 0,
     "intención (2): si v ≠ 0 y u + v log₁₀ 2 = w fuera racional, log₁₀ 2 = (w − u)/v sería racional (despeje idéntico)",
     en=("respuestas:intencion", r"Si $v \neq 0$ y $u + v\log_{10} 2$ fuera racional"))
V.ok(sp.solve(sp.Eq(v_n, 0), nq) == [2] and u_n.subs(nq, 2) == 2 and cero(N_n(2) - 2)
     and sp.solve(sp.Eq(sp.Rational(3, 2) * nq - 1, 2), nq) == [2],
     "intención (2): v = 0 solo con n = 2, y entonces N(2) = u = 2 (el número del oficial); 3n/2 − 1 = 2 da también n = 2",
     en=("respuestas:intencion", r"$N(n)$ es racional si y solo si $v = 3 - \dfrac{3n}{2} = 0$"))
V.ok(2**2 * 5**2 == 10**2 and sp.factorint(100) == {2: 2, 5: 2},
     "intención (2): con n = 2 el argumento es 2²·5² = 10²",
     en=("respuestas:intencion", r"Con $n = 2$: el argumento es"))
V.ok(u_n.subs(nq, 1) == sp.Rational(1, 2) and v_n.subs(nq, 1) == sp.Rational(3, 2)
     and cero(N_n(1) - (sp.Rational(1, 2) + sp.Rational(3, 2) * l2)) and cero(N_n(1) - L10(4 * sp.sqrt(5)))
     and sp.simplify(2**2 * 5**sp.Rational(1, 2) - 4 * sp.sqrt(5)) == 0,
     "intención (2): con n = 1, N(1) = 1/2 + (3/2) log₁₀ 2 = log₁₀ 4√5 (argumento 2²·5^(1/2)), v = 3/2 ≠ 0",
     en=("respuestas:intencion", r"Con $n = 1$: \M{N(1)"))
V.ok(u_n.subs(nq, sp.Rational(4, 3)) == 1 and v_n.subs(nq, sp.Rational(4, 3)) == 1
     and 2**2 * 5 == 20 and cero(N_n(sp.Rational(4, 3)) - L10(20)) and cero(L10(20) - (1 + l2)),
     "intención (2): con n = 4/3 el argumento es 2²·5 = 20 y N = 1 + log₁₀ 2 (v = 1 ≠ 0)",
     en=("respuestas:intencion", r"Con $n = \frac{4}{3}$: \M{N"))
V.ok(sp.Rational(4, 5) * (5 * sp.sqrt(5))**2 == 5**2 * 2**2 and sp.Rational(-1) + 3 == 2,
     "intención, párrafo final: dos factores 5√5 dan 5³, que con 5⁻¹ deja 5², la pareja de 2²")
# «Si se obtuvo n = 4/3»: olvidar el 5⁻¹ e igualar 3n/2 = 2
V.ok(sp.solve(sp.Eq(sp.Rational(3, 2) * nq, 2), nq) == [sp.Rational(4, 3)] and not cero(v_n.subs(nq, sp.Rational(4, 3))),
     "intención, «Si se obtuvo n = 4/3»: 3n/2 = 2 (sin el 5⁻¹) da n = 4/3, cuyo N = 1 + log₁₀ 2 es irracional")
# Contraste con la inversa (1 e): la incógnita aquí es el coeficiente n, no un argumento libre; para n ≠ 2 ningún
# racional sirve, mientras que la inversa (2) admite un a para cada c real.
V.ok(all(not cero(v_n.subs(nq, nv)) for nv in (0, 1, 3, sp.Rational(1, 2), sp.Rational(4, 3), sp.Rational(-2, 5))),
     "intención: para n racional distinto de 2 (0, 1, 3, 1/2, 4/3, −2/5) el coeficiente v no se anula")
# La respuesta n = 2 coincide en número con la clave del oficial, pero es otra magnitud (el coeficiente del enunciado,
# que el texto nombra como tal); las demás magnitudes de la práctica no son clave de ningún oficial.
V.ok(not clave_de_algun_oficial(sp.Rational(4, 3)) and not clave_de_algun_oficial(4 * sp.sqrt(5)),
     "intención: 4/3 y 4√5 no son la clave de ningún oficial; n = 2 es el coeficiente del enunciado (otra magnitud que la casilla)")

V.fin()
