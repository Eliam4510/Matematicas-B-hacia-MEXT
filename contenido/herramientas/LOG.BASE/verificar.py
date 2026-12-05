"""Verificación de la Herramienta «Cambio de base y productos telescópicos» (LOG.BASE).

Comprueba las cuatro identidades del Resultado (simbólicamente con símbolos positivos y sobre una
malla exhaustiva de bases y exponentes), cada renglón de la demostración, los contraejemplos de
hipótesis (b = 1, m = 0) y las citas a los oficiales del sub-tema.

Uso:  python contenido/herramientas/LOG.BASE/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
ap, bp, cp = sp.symbols("ap bp cp", positive=True)
m, n = sp.symbols("m n", real=True, nonzero=True)
u = sp.Symbol("u", real=True)


def cero(expr):
    return abs(sp.N(expr, 50)) < sp.Float("1e-35")


# =============================================================================================
# 1. Resultado y demostración
# =============================================================================================
bases = [sp.S(2), sp.S(3), sp.S(5), sp.S(10), sp.Rational(1, 2), sp.Rational(3, 2)]
args = [sp.Rational(1, 3), sp.S(2), sp.S(3), sp.S(5), sp.S(7), sp.S(9)]
exps = [sp.S(-2), -sp.Rational(1, 2), sp.Rational(1, 2), sp.S(2), sp.S(3)]

# Cambio de base: log_a b = log_c b / log_c a
V.ok(sp.simplify(sp.log(bp, ap) - sp.log(bp, cp) / sp.log(ap, cp)) == 0
     and all(cero(sp.log(bv, av) - sp.log(bv, cv) / sp.log(av, cv))
             for av in bases for cv in bases for bv in args),
     "cambio de base: log_a b = log_c b / log_c a (simbólico y malla de 6×6×6 valores)",
     en=[("herramienta", "Sea $u = \\log_a b$, de modo que $a^u = b$"),
         ("herramienta", "Tomando $\\log_c$ a ambos lados"),
         ("herramienta", "Como $a \\neq 1$, resulta $\\log_c a \\neq 0$")])

# Reciprocidad: log_a b = 1 / log_b a (b != 1)
V.ok(sp.simplify(sp.log(bp, ap) - 1 / sp.log(ap, bp)) == 0
     and all(cero(sp.log(bv, av) - 1 / sp.log(av, bv))
             for av in bases for bv in bases),
     "reciprocidad: log_a b = 1 / log_b a para a, b > 0, a, b ≠ 1",
     en=("herramienta", "Con $c = b$ (exige $b \\neq 1$)"))

# Potencias en base y argumento: log_{a^m}(b^n) = (n/m) log_a b
V.ok(sp.simplify(sp.expand_log(sp.log(bp**n, ap**m), force=True) - (n / m) * sp.log(bp, ap)) == 0
     and all(cero(sp.log(bv**nv, av**mv) - (nv / mv) * sp.log(bv, av))
             for av in bases[:4] for bv in args[:4] for mv in exps for nv in exps),
     "potencias en base y argumento: log_{a^m}(b^n) = (n/m) log_a b (m ≠ 0)",
     en=("herramienta", "\\log_{a^m} b^n = \\dfrac{\\log_a(b^n)}{\\log_a(a^m)}"))

# Caso particular: log_{a^m}(b^m) = log_a b (ejemplo del Resultado: log_9 25 = log_3 5)
V.ok(all(cero(sp.log(bv**mv, av**mv) - sp.log(bv, av))
         for av in bases[:4] for bv in args[:4] for mv in exps)
     and cero(sp.log(25, 9) - sp.log(5, 3)),
     "caso particular: log_{a^m} b^m = log_a b (m ≠ 0) y log_9 25 = log_3 5")

# Regla de la cadena de dos factores: log_a b · log_b c = log_a c (a, b ≠ 1)
V.ok(sp.simplify(sp.log(bp, ap) * sp.log(cp, bp) - sp.log(cp, ap)) == 0
     and all(cero(sp.log(bv, av) * sp.log(cv, bv) - sp.log(cv, av))
             for av in bases for bv in bases for cv in args + [sp.S(1)]),
     "regla de la cadena: log_a b · log_b d = log_a d (a, b ≠ 1; d > 0, también d = 1)")

# Producto telescópico para varios n >= 3 y cadenas generales (la demostración trata la cadena general)
tel_ok = True
for N in (3, 4, 5, 10, 25):
    prod = sp.Integer(1)
    for k in range(2, N):
        prod *= sp.log(k + 1, k)
    if not cero(prod - sp.log(N, 2)):
        tel_ok = False
cad = [sp.S(2), sp.S(5), sp.Rational(3, 2), sp.S(7), sp.S(11)]
prod_gen = sp.Integer(1)
for i in range(len(cad) - 1):
    prod_gen *= sp.log(cad[i + 1], cad[i])
# cancelación con base común c: cada log_c a_i (2 <= i <= k-1) aparece en numerador y denominador, y es no nulo
cc = sp.S(10)
cocientes = sp.Integer(1)
for i in range(len(cad) - 1):
    cocientes *= sp.log(cad[i + 1], cc) / sp.log(cad[i], cc)
V.ok(tel_ok and cero(prod_gen - sp.log(cad[-1], cad[0])) and cero(cocientes - sp.log(cad[-1], cc) / sp.log(cad[0], cc))
     and all(sp.log(ai, cc) != 0 for ai in cad[1:-1]),
     "producto telescópico: log_2 3 ··· log_{n-1} n = log_2 n (n = 3,4,5,10,25) y cadena general a_1,…,a_k",
     en=[("herramienta", "Para la cadena general"),
         ("herramienta", r"\SigA{= \dfrac{\log_c a_2}{\log_c a_1}"),
         ("herramienta", r"\SigA{= \dfrac{\log_c a_k}{\log_c a_1} = \log_{a_1} a_k}")])

# Lectura sin logaritmos: a^x = k ⇒ a = k^(1/x); si a^x = b^y = k, entonces ab = k^(1/x + 1/y)
xe, ye, ke = sp.symbols("xe ye ke", positive=True)
V.ok(all(cero((kv ** (1 / sp.log(kv, av))) - av) and cero(av * bv - kv ** (1 / sp.log(kv, av) + 1 / sp.log(kv, bv)))
         for kv in (sp.S(5), sp.S(7), sp.Rational(1, 3)) for av in (sp.S(2), sp.S(3), sp.S(10)) for bv in (sp.S(2), sp.S(6)))
     and sp.simplify(ke ** (1 / sp.log(ke, 2)) - 2) == 0,
     "lectura exponencial: a^x = k ⇒ a = k^{1/x}; con a^x = b^y = k, ab = k^{1/x + 1/y}")

# Hipótesis y contraejemplos de «Cuándo no sirve»
V.ok(sp.log(1, 2) == 0 and sp.log(1, 10) == 0,
     "hipótesis b ≠ 1 en reciprocidad: log_2 1 = 0 existe, pero log_1 2 no está definido (log 1 = 0 en denominador)")
V.ok(not cero(sp.log(3, 2) + sp.log(5, 3) - sp.log(15, 2))
     and not cero(sp.log(3, 2) + sp.log(5, 3) - sp.log(15, 3)),
     "cuándo no sirve: log_2 3 + log_3 5 no se reduce a log_2 15 ni a log_3 15")
x0 = sp.Symbol("x0", positive=True)
V.ok(sp.simplify(sp.expand_log(sp.log(x0, 4) + sp.log(x0, 8), force=True) - sp.Rational(5, 6) * sp.log(x0, 2)) == 0
     and all(cero(sp.log(xv, 4) + sp.log(xv, 8) - sp.Rational(5, 6) * sp.log(xv, 2)) for xv in args),
     "cuándo no sirve: log_4 x + log_8 x = (5/6) log_2 x, sí se reduce a una base (4 = 2^2, 8 = 2^3)")
V.ok(all(cero(sp.log(bv, cv) / sp.log(av, cv) - sp.log(bv, av)) for av in (sp.S(4), sp.S(2)) for bv in (sp.S(9), sp.S(3)) for cv in (sp.S(7), sp.S(10)))
     and all(cero(sp.log(bv, cv) - sp.log(av, cv) - sp.log(bv / av, cv)) for av in (sp.S(4),) for bv in (sp.S(9),) for cv in (sp.S(7),))
     and not cero(sp.log(9, 7) / sp.log(4, 7) - sp.log(sp.Rational(9, 4), 7)),
     "cuándo no sirve: cociente log_c b / log_c a = log_a b, pero diferencia log_c b − log_c a = log_c(b/a) (y ambas difieren: c = 7, a = 4, b = 9)")
V.ok(not cero(sp.log(3, 2) * sp.log(5, 4) - sp.log(5, 2))
     and 2**6 < 100 < 2**7 and 6 < sp.log(100, 2) < 7,
     "cuándo no sirve: log_2 3 · log_4 5 no es telescópico; 2^6 < 100 < 2^7 da 6 < log_2 100 < 7")

# =============================================================================================
# 2. Citas a oficiales en «Cuándo sirve»
# =============================================================================================
probs = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("2020" in probs["B2020-1-1"]["enunciado"] and probs["B2020-1-1"]["clave"].strip() == "10"
     and sp.S(10) < sp.log(2020, 2) < sp.S(11),
     "cita B2020-1-1: producto telescópico da log_2 2020 ∈ (10, 11) (clave 10)")
V.ok("3^x = 2^y = 5" in probs["B2013-1-5"]["enunciado"] and probs["B2013-1-5"]["clave"].strip() == "6"
     and cero(1 / sp.log(5, 3) + 1 / sp.log(5, 2) - sp.log(6, 5)),
     "cita B2013-1-5: 1/log_3 5 + 1/log_2 5 = log_5 3 + log_5 2 = log_5 6 (clave 6)")
V.ok("\\log_7 9" in probs["B2012-1-1"]["enunciado"] and probs["B2012-1-1"]["clave"].strip() == "243"
     and sp.simplify(2**(5 * sp.log(9, 7) / sp.log(4, 7))) == 243,
     "cita B2012-1-1: k = log_7 9 / log_7 4 = log_2 3, 2^(5k) = 243 (clave 243)")

# Remisiones de «Cuándo sirve»: oficiales que reducen bases potencia de un mismo número
enun = {i_: probs[i_]["enunciado"].replace(" ", "") for i_ in ("B2006-1-3", "B2016-1-1", "B2014-1-4", "B2025-1-1")}
V.ok(r"\log_4x" in enun["B2006-1-3"] and r"\log_2x" in enun["B2006-1-3"],
     "cita B2006-1-3: la función mezcla log_2 x y log_4 x (log_4 x = ½ log_2 x)")
V.ok(r"\log_{9}x" in enun["B2016-1-1"] and probs["B2016-1-1"]["clave"].strip() == "12"
     and cero(sp.log(6, 3) - sp.log(12, 9) - sp.Rational(1, 2)),
     "cita B2016-1-1: log_3 6 − log_9 x = 1/2 con x = 12 (log_9 x = ½ log_3 x)")
V.ok(r"4\log_{16}8" in enun["B2014-1-4"] and sp.simplify(4 * sp.log(8, 16) - 3) == 0,
     "cita B2014-1-4: 4 log_16 8 = 4 · 3/4 = 3")
V.ok(r"\log_{8}" in enun["B2025-1-1"] and sp.simplify(sp.log(4 * sp.sqrt(2), 8) - sp.Rational(5, 6)) == 0,
     "cita B2025-1-1: log_8(4√2) = log_{2^3} 2^{5/2} = 5/6 (misma reducción de bases)")

V.fin()
