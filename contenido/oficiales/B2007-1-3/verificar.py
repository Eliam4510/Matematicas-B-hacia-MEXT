"""Verificación de MEXT 2007 · Sección 1 · Pregunta 3 (B2007-1-3).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (logaritmos con
     letras, un solo logaritmo, irracionalidad de log₂ 3), con en=(archivo, fragmento);
  3. la Trampa;
  4. las prácticas (respuesta única y limpia) y sus soluciones.

Uso:  python contenido/oficiales/B2007-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, r, s = V.simbolos("x a r s")
R = sp.Rational


def lb(arg, base):
    """Logaritmo en la base dada, en forma exacta."""
    return sp.log(arg) / sp.log(base)


def lg2(arg):
    return lb(arg, 2)


def l3(arg):
    return lb(arg, 3)


def l10(arg):
    return lb(arg, 10)


def cero(expr):
    """expr es idénticamente 0 (se simplifican los logaritmos)."""
    return sp.simplify(sp.expand_log(sp.expand(expr), force=True)) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
E = 4 * lg2(sp.sqrt(2)) - R(1, 2) * lg2(3) + lg2(sp.sqrt(3) / 2)
V.ok(cero(E - 1) and abs(float(E) - 1) < 1e-12, "4 log₂√2 − ½ log₂3 + log₂(√3/2) = 1, exacto y numérico")
V.clave([1])

# E (la expresión, declarada «% verif: E = 1» en la Solución) se confirma con el cálculo exacto de SymPy
V.confirmar("solucion", "E", sp.nsimplify(sp.simplify(sp.expand_log(E, force=True))))
V.ok(sp.sqrt(2) == 2**R(1, 2) and cero(lg2(sp.sqrt(2)) - lg2(2**R(1, 2))),
     "log₂√2 = log₂ 2^(1/2)", en=("solucion", r"\Ini[Primer término:]"))
V.ok(cero(lg2(2**R(1, 2)) - R(1, 2) * lg2(2)) and lg2(2) == 1,
     "log₂ 2^(1/2) = ½ log₂2 = ½", en=("solucion", r"\Sig{= \dfrac{1}{2}\log_2 2 = \dfrac{1}{2}}"))
V.ok(cero(4 * lg2(sp.sqrt(2)) - 2) and 4 * R(1, 2) == 2,
     "4 log₂√2 = 4 · ½ = 2", en=("solucion", r"Por tanto, $4\log_2 \sqrt{2}"))
V.ok(cero(lg2(sp.sqrt(3) / 2) - (lg2(sp.sqrt(3)) - lg2(2))),
     "log₂(√3/2) = log₂√3 − log₂2", en=("solucion", "Tercer término:"))
V.ok(sp.sqrt(3) == 3**R(1, 2) and cero(lg2(sp.sqrt(3)) - lg2(2) - (lg2(3**R(1, 2)) - 1)),
     "= log₂ 3^(1/2) − 1", en=("solucion", r"\Sig{= \log_2 3^{1/2} - 1}"))
V.ok(cero(lg2(3**R(1, 2)) - 1 - (R(1, 2) * lg2(3) - 1)) and cero(lg2(sp.sqrt(3) / 2) - (R(1, 2) * lg2(3) - 1)),
     "= ½ log₂3 − 1", en=("solucion", r"\Sig{= \dfrac{1}{2}\log_2 3 - 1}"))
V.ok(cero(E - (2 - R(1, 2) * lg2(3) + (R(1, 2) * lg2(3) - 1))),
     "suma: E = 2 − ½ log₂3 + (½ log₂3 − 1) (el segundo término no cambia)", en=("solucion", r"\Ini[Suma:]{E}"))
V.ok(cero(2 - R(1, 2) * lg2(3) + (R(1, 2) * lg2(3) - 1) - 1) and 2 - 1 == 1,
     "= 2 − 1 = 1: los términos con log₂3 se anulan", en=("solucion", r"\Sig{= 2 - 1 = 1}"))

# Un paso lógico por renglón y 6–10 renglones \F en nivel 2 (ESTANDAR §6.3 y §8).
_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
_cuenta = _sol.split(r"\begin{Solucion}")[1].split(r"\end{Solucion}")[0]
_nF = _cuenta.count(r"\F{")
V.ok(6 <= _nF <= 10, f"la Solución tiene {_nF} renglones \\F (nivel 2: 6–10, ESTANDAR §8)")
# De los argumentos, solo √2 y √3/2 son irracionales; 3 es entero. Lo irracional
# que debe cancelarse es log₂3 (demostrado en la Discusión).
V.ok(sp.sqrt(2).is_irrational and (sp.sqrt(3) / 2).is_irrational and sp.Integer(3).is_integer
     and all(set(sp.factorrat(sp.nsimplify(arg**2)).keys()) <= {2, 3} for arg in (sp.sqrt(2), sp.Integer(3), sp.sqrt(3) / 2)),
     "argumentos √2, 3 y √3/2: solo contienen los primos 2 y 3; 3 es entero, no irracional")
_estr = _sol.split(r"\begin{Estrategia}")[1].split(r"\end{Estrategia}")[0]
V.ok("irracionales:" not in _estr and "primos 2 y 3" in _estr and "Llamamos $E$" in _estr
     and "puestos para cancelarse" in _estr and "exige que" not in _estr,
     "la Estrategia define E, describe los argumentos por sus primos y presenta la cancelación como diseño, no como necesidad")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: log₂(2^r 3^s) = r + s log₂3 y los coeficientes
V.ok(cero(lg2(2**r * 3**s) - (r + s * lg2(3))), "log₂(2^r 3^s) = r + s log₂3 para r, s reales")
c = [4, R(-1, 2), 1]
exps = [(R(1, 2), 0), (0, 1), (-1, R(1, 2))]  # (r, s) de √2, 3 y √3/2
V.ok(sp.sqrt(2) == 2**R(1, 2) * 3**0 and 3 == 2**0 * 3**1 and cero(sp.sqrt(3) / 2 - 2**-1 * 3**R(1, 2)),
     "los argumentos son 2^r 3^s con (r, s) = (1/2, 0), (0, 1), (−1, 1/2)", en=("solucion", "$\\sqrt{2} = 2^{1/2}\\,3^{0}$"))
V.ok(sum(ci * ss for ci, (_, ss) in zip(c, exps)) == 0 and 4 * 0 - R(1, 2) * 1 + 1 * R(1, 2) == 0,
     "coeficiente de log₂3: 4·0 − ½·1 + 1·½ = 0", en=("solucion", "Coeficiente de $\\log_2 3$"))
V.ok(sum(ci * rr for ci, (rr, _) in zip(c, exps)) == 1 and 4 * R(1, 2) - R(1, 2) * 0 + 1 * (-1) == 1,
     "parte racional: 4·½ − ½·0 + 1·(−1) = 1", en=("solucion", "Parte racional"))

# 2.2 La matemática detrás: irracionalidad de log₂3
pp, qq = V.simbolos("pp qq", positive=True)
V.ok(sp.simplify(2**lg2(3)) == 3,
     "si log₂3 = p/q entonces 3 = 2^(p/q) (definición de logaritmo)", en=("solucion", "entonces $3 = 2^{p/q}$"))
V.ok(sp.simplify(sp.powsimp((2**(pp / qq))**qq, force=True) - 2**pp) == 0,
     "(2^(p/q))^q = 2^p, de modo que 3^q = 2^p", en=("solucion", "Elevando a $q$"))
# Paridad, sin rango: (2m + 1)(2n + 1) = 2(2mn + m + n) + 1 (el producto de impares es impar, de donde 3^q es
# impar por inducción desde 3 = 2·1 + 1) y 2^p = 2 · 2^(p−1) es par si p ≥ 1; un impar nunca es igual a un par
mm, nn = sp.symbols("mm nn", integer=True)
V.ok(sp.expand((2 * mm + 1) * (2 * nn + 1) - (2 * (2 * mm * nn + mm + nn) + 1)) == 0 and 3 == 2 * 1 + 1
     and sp.expand(2**pp - 2 * 2**(pp - 1)) == 0 and sp.simplify(2**pp / 2**(pp - 1)) == 2,
     "para p, q ≥ 1: 3^q es impar (producto de impares) y 2^p es par (2 · 2^(p−1)), de modo que 3^q ≠ 2^p",
     en=("solucion", r"Para $p, q \ge 1$"))
# p y q pueden tomarse enteros positivos porque log₂ 3 > 0
V.ok(sp.N(lg2(3), 30) > 0 and 3 > 1, "log₂ 3 > 0 (3 > 1): si log₂ 3 = p/q, se toman p, q enteros positivos")
# Irracional + racional: si A + B log₂3 = c con A, B, c racionales y B ≠ 0, entonces log₂3 = (c − A)/B sería racional;
# por tanto, con log₂3 irracional, A + B log₂3 es racional solo si B = 0 (y entonces es A, racional)
Aq, Bq, cq, L = sp.symbols("Aq Bq cq L")
V.ok(sp.solve(sp.Eq(Aq + Bq * L, cq), L) == [(cq - Aq) / Bq] and sp.solve(sp.Eq(Aq + Bq * L, cq), Bq) == [(cq - Aq) / L],
     "A + B log₂3 = c con B ≠ 0 daría log₂3 = (c − A)/B racional (contradicción); con B = 0 vale A, racional")
# «No es una ley»: hay casillas cuya respuesta es un logaritmo (MEXT 2014 · Sección 3)
import comun  # noqa: E402
_pr = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(r"\log_2 5" in _pr["B2014-3"]["respuesta_oficial"] and r"\log_2 7" in _pr["B2014-3"]["enunciado"],
     "cita: en MEXT 2014 · Sección 3 una casilla vale log₂ 5 (clave), y el intervalo llega a log₂ 7")
# Remisiones al final de la Discusión, contra enunciado y clave
V.ok(r"\log_{10}" in _pr["B2017-1-1"]["enunciado"] and _pr["B2017-1-1"]["respuesta_oficial"].strip() == "2"
     and cero(l10(R(4, 5)) + 2 * l10(5 * sp.sqrt(5)) - 2) and cero(l10(2) + l10(5) - 1),
     "cita: MEXT 2017 · Sección 1 · Pregunta 1, primos 2 y 5 de la base 10 (log₁₀ 2 + log₁₀ 5 = 1; clave 2)")
V.ok(r"\log_{8}\left(4\sqrt{2}\right)" in _pr["B2025-1-1"]["enunciado"] and cero(lb(4 * sp.sqrt(2), 8) - R(5, 6))
     and 4 * sp.sqrt(2) == 2**R(5, 2),
     "cita: MEXT 2025 · Sección 1 · Pregunta 1, log₈(4√2) por lectura de exponentes: 4√2 = 2^(5/2), log₈ = (5/2)/3")
V.ok(r"\log_{10}2 \approx 0.3010" in _pr["B2019-1-6"]["enunciado"] and r"\log_{10}3 \approx 0.4771" in _pr["B2019-1-6"]["enunciado"]
     and cero(l10(6**100) - 100 * (l10(2) + l10(3))),
     "cita: MEXT 2019 · Sección 1 · Pregunta 6, log₁₀ 2 y log₁₀ 3 son datos y no se cancelan")

# 2.3 Método directo y general
V.ok(cero(4 * R(1, 2) + (-R(1, 2) + R(1, 2)) * lg2(3) - 1 - 1), "directo: 4·½ + (−½ + ½) log₂3 − 1 = 1")
# Método general, renglón a renglón (E = 4 log₂√2 − ½ log₂3 + log₂(√3/2) es la expresión del enunciado)
V.ok(cero(E - (lg2(sp.sqrt(2)**4) + lg2(3**R(-1, 2)) + lg2(sp.sqrt(3) / 2)))
     and cero(4 * lg2(sp.sqrt(2)) - lg2(sp.sqrt(2)**4)) and sp.sqrt(2)**4 == 4
     and cero(-R(1, 2) * lg2(3) - lg2(3**R(-1, 2))) and 3**R(-1, 2) == 1 / sp.sqrt(3),
     "general, renglón 1: los coeficientes pasan al exponente, 4 log₂√2 = log₂(√2)⁴ y −½ log₂3 = log₂ 3^(−1/2)",
     en=("solucion", r"\Ini{E}{= \log_2\bigl[(\sqrt{2})^4\bigr]"))
V.ok(cero(lg2(sp.sqrt(2)**4) + lg2(3**R(-1, 2)) + lg2(sp.sqrt(3) / 2)
          - lg2(sp.sqrt(2)**4 * 3**R(-1, 2) * (sp.sqrt(3) / 2))),
     "general, renglón 2: la suma de logaritmos es el logaritmo del producto",
     en=("solucion", r"\Sig{= \log_2\Bigl[(\sqrt{2})^4"))
V.ok(sp.simplify(sp.sqrt(2)**4 * 3**R(-1, 2) * sp.sqrt(3) / 2) == 2
     and sp.simplify(3**R(-1, 2) * sp.sqrt(3)) == 1 and 4 * R(1, 2) == 2,
     "general, renglón 3: (√2)⁴ · 3^(−1/2) · √3/2 = 4 · ½ · (√3/√3) = 2; 3^(−1/2) · √3 = 1 (se cancela √3)",
     en=("solucion", r"(\sqrt{2})^4 \cdot 3^{-1/2} \cdot \dfrac{\sqrt{3}}{2} = 4"))
V.ok(lg2(2) == 1 and cero(E - lg2(2)) and cero(E - 1),
     "general, renglón 4: E = log₂ 2 = 1", en=("solucion", r"\M{E = \log_2 2 = 1}"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(cero(lg2(4 * sp.sqrt(2)) - R(5, 2)) and 4 * sp.sqrt(2) == 2**R(5, 2),
     "Trampa: log₂(4√2) = log₂ 2^(5/2) = 5/2")
V.ok(R(5, 2) - 1 == R(3, 2) and R(3, 2) != 1, "Trampa: 5/2 − 1 = 3/2, distinto de 1")
V.ok(cero(4 * lg2(sp.sqrt(2)) - 2) and cero(lg2(4) - 2) and cero(lg2(4 * sp.sqrt(2)) - R(5, 2)) and R(5, 2) != 2,
     "Trampa: 4 log₂√2 = log₂4 = 2, no log₂(4√2) = 5/2")
V.ok(cero(lg2(sp.sqrt(2)) - R(1, 2)) and 4 * R(1, 2) == 2 and R(5, 2) != 2,
     "Trampa, comprobación: log₂√2 = 1/2, cuatro veces 1/2 es 2; 3/2 exigiría un primer término de 5/2")
# Control cruzado con el método general y los dos errores de signo
V.ok(sp.simplify(sp.sqrt(2)**4 * 3**R(-1, 2) * sp.sqrt(3) / 2) == 2 and lg2(2) == 1
     and 2 - R(1, 2) * lg2(3) + (R(1, 2) * lg2(3) + 1) - 3 == 0
     and cero(2 - R(1, 2) * lg2(3) + R(1, 2) * lg2(3) - 2),
     "Trampa: log₂[(√2)⁴·3^(−1/2)·√3/2] = log₂ 2 = 1; con +log₂ 2 saldría 3 y sin él, 2")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
from claves_oficiales import casilla_de_algun_oficial, clave_de_algun_oficial  # noqa: E402

# Gemela: 10 log₃√3 − ½ log₃5 + log₃(√5/9) = 3
G = 10 * l3(sp.sqrt(3)) - R(1, 2) * l3(5) + l3(sp.sqrt(5) / 9)
V.ok(cero(G - 3) and abs(float(G) - 3) < 1e-12, "gemela: 10 log₃√3 − ½ log₃5 + log₃(√5/9) = 3")
V.ok(cero(l3(sp.sqrt(5) / 9) - (R(1, 2) * l3(5) - 2)), "gemela: log₃(√5/9) = ½ log₃5 − 2")
V.ok(cero(l3((sp.sqrt(3))**10 * 5**R(-1, 2) * sp.sqrt(5) / 9) - 3) and (sp.sqrt(3))**10 == 243 and R(243, 9) == 27
     and cero(l3(27) - 3),
     "gemela, comprobación: log₃[(√3)^10 · 5^(−1/2) · √5/9] = log₃27 = 3",
     en=("respuestas", "Comprobación: \\M{\\log_3 \\left["))
V.ok(cero(l3(9) - 2) and cero(5 - l3(9) - 3) and 5 != 3,
     "gemela, «Si se obtuvo 5»: sin el −log₃9 = −2 el valor sería 5, no 3")

# Variación: a = 48
a_sol = sp.solve(sp.Eq(1 + R(1, 2) * sp.log(a / 3, 2), 3), a)
V.ok(a_sol == [48], "variación: 1 + ½ log₂(a/3) = 3 tiene solución única a = 48 (a > 0)")
V.confirmar("respuestas", "a", a_sol[0])


def Ev(av):
    return 4 * lg2(sp.sqrt(2)) - R(1, 2) * lg2(3) + lg2(sp.sqrt(av) / 2)


V.ok(cero(lg2(sp.sqrt(a) / 2) - (R(1, 2) * lg2(a) - 1)) and cero(Ev(a) - (1 + R(1, 2) * lg2(a / 3))),
     "variación: log₂(√a/2) = ½ log₂ a − 1 y la expresión es 1 + ½ log₂(a/3) (a > 0)",
     en=[("respuestas:variacion", r"\M{\log_2 \dfrac{\sqrt{a}}{2} = \dfrac{1}{2}\log_2 a - 1}"),
         ("respuestas:variacion", r"= 1 + \dfrac{1}{2}\log_2 \dfrac{a}{3}}")])
V.ok(cero(Ev(48) - 3) and sp.sqrt(48) / 2 == 2 * sp.sqrt(3) and cero(lg2(2 * sp.sqrt(3)) - (1 + R(1, 2) * lg2(3))),
     "variación, comprobación: con a = 48 la expresión vale 3 (√48/2 = 2√3 y log₂ 2√3 = 1 + ½ log₂ 3)",
     en=("respuestas:variacion", "Comprobación"))
V.ok(cero(Ev(12) - 2) and not cero(Ev(12) - 3) and sp.solve(sp.Eq(1 + R(1, 2) * sp.Symbol("u"), 3), sp.Symbol("u")) == [4],
     "variación, «Si se obtuvo a = 12»: de ½ u = 2 sale u = 4, no 2; con a = 12 la expresión vale 2, no 3")

# Transferencia
p_, q_ = l10(2), l10(3)
V.ok(cero(l10(45) - (2 * q_ + 1 - p_)) and 45 == 3**2 * R(10, 2) and l10(10) == 1,
     "transferencia (1): log₁₀45 = 2q + 1 − p, con 45 = 3² · 10/2")
T2 = l10(sp.sqrt(18)) - l10(3) + l10(5000 * sp.sqrt(2))
V.ok(cero(T2 - 4) and abs(float(T2) - 4) < 1e-12 and sp.sqrt(18) == 3 * sp.sqrt(2)
     and sp.simplify(3 * sp.sqrt(2) * 5000 * sp.sqrt(2) / 3) == 10000 and cero(l10(10000) - 4),
     "transferencia (2): log₁₀√18 − log₁₀3 + log₁₀(5000√2) = log₁₀10000 = 4")
V.ok(abs(float(p_) - 0.30103) < 1e-5 and abs(float(q_) - 0.47712) < 1e-5 and abs(float(l10(45)) - 1.65321) < 1e-5
     and abs(float(2 * q_ - p_) - 0.65321) < 1e-5 and cero(l10(5) - (1 - p_)),
     "transferencia, «Si se obtuvo 2q − p»: log₁₀45 ≈ 1.653 y 2q − p ≈ 0.653; log₁₀5 = 1 − p")

V.exento("respuestas", "Inciso (2):", "reproduce la expresión del enunciado de la transferencia; su cadena se verifica en los renglones siguientes")

# Ninguna práctica da la respuesta de un oficial del subtema (1, 2, 2, 15/16) ni de ningún otro oficial
V.ok(all(v not in (1, 2, R(15, 16)) for v in (3, 48, 4)),
     "las respuestas de las tres prácticas (3, 48, 4) no coinciden con las de los oficiales del subtema (1, 2, 2, 15/16)")
V.ok(not any(clave_de_algun_oficial(v) for v in (3, 48, 4)) and not casilla_de_algun_oficial(48),
     "las respuestas de la gemela, la variación y la transferencia (3, 48, 4) no son la clave de ningún oficial; 48 tampoco es casilla de ninguno")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================

xp, yp, bp, up = (sp.Symbol(n_, positive=True) for n_ in ("xp", "yp", "bp", "up"))
ar = sp.Symbol("ar", real=True)

# ---- Combinada (d): log₂ x + log₂ y = 8, con x, y > 0 -----------------------------------------------
V.ok(cero(sp.expand_log(lg2(xp) + lg2(yp) - lg2(xp * yp), force=True)) and sp.solve(sp.Eq(lg2(up), 8), up) == [256],
     "combinada: log₂ x + log₂ y = log₂(xy) para x, y > 0 y log₂ u = 8 equivale a u = 256",
     en=[("respuestas:combinada", r"\log_2 x + \log_2 y = \log_2 (xy) = 8"), ("respuestas:combinada", r"xy = 2^8 = 256")])
# (1) x + y ≥ 32: AM-GM con xy = 256; x + 256/x − 32 = (x − 16)²/x ≥ 0 y se anula solo en x = 16
f1 = xp + 256 / xp
V.ok(sp.simplify(f1 - 32 - (xp - 16)**2 / xp) == 0 and sp.solve(sp.diff(f1, xp), xp) == [16]
     and sp.diff(f1, xp, 2).subs(xp, 16) > 0 and f1.subs(xp, 16) == 32 and sp.sqrt(256) == 16
     and sp.limit(f1, xp, sp.oo) == sp.oo,
     "combinada (1): con xy = 256, x + y − 32 = (x − 16)²/x ≥ 0, con igualdad solo en x = y = 16; mínimo 32 (derivada nula en 16, segunda positiva; sin máximo)",
     en=[("respuestas:combinada", r"\M{\dfrac{x + y}{2} \ge \sqrt{xy}"), ("respuestas:combinada", r"Igualdad si $x = y$")])
V.ok(cero(lg2(16) + lg2(16) - 8) and 16 + 16 == 32 and cero(lg2(16) - 4),
     "combinada (1), comprobación: log₂ 16 + log₂ 16 = 8 y 16 + 16 = 32 (la cota se alcanza)",
     en=("respuestas:combinada", "Comprobación"))
# (2) 1/x + 1/y = (x + y)/(xy) ≥ 32/256 = 1/8: con y = 256/x, 1/x + x/256 − 1/8 = (x − 16)²/(256x)
f2 = 1 / xp + xp / 256
V.ok(sp.simplify(f2 - sp.Rational(1, 8) - (xp - 16)**2 / (256 * xp)) == 0 and sp.simplify(1 / xp + 1 / (256 / xp) - (xp + 256 / xp) / 256) == 0
     and sp.Rational(32, 256) == sp.Rational(1, 8) and f2.subs(xp, 16) == sp.Rational(1, 8) and sp.solve(sp.diff(f2, xp), xp) == [16],
     "combinada (2): 1/x + 1/y = (x + y)/256 ≥ 32/256 = 1/8; 1/x + x/256 − 1/8 = (x − 16)²/(256x) ≥ 0, mínimo 1/8 en x = 16",
     en=[("respuestas:combinada", r"\M{\dfrac{1}{x} + \dfrac{1}{y} = \dfrac{x + y}{xy}"), ("respuestas:combinada", r"Mínimo $\dfrac{1}{8}$")])
# (3) a + b = 8 ⇒ ab ≤ 16, con a(8 − a) − 16 = −(a − 4)²; a = log₂ x recorre todo ℝ
f3 = ar * (8 - ar)
V.ok(sp.expand(f3 - 16 + (ar - 4)**2) == 0 and sp.expand(((ar + (8 - ar)) / 2)**2 - f3 - ((ar - (8 - ar)) / 2)**2) == 0
     and sp.solve(sp.diff(f3, ar), ar) == [4] and f3.subs(ar, 4) == 16 and sp.limit(f3, ar, sp.oo) == -sp.oo and sp.limit(f3, ar, -sp.oo) == -sp.oo,
     "combinada (3): con a + b = 8, ab = 16 − (a − 4)² ≤ 16, con igualdad solo en a = b = 4; máximo 16 y sin mínimo (el producto tiende a −∞)",
     en=[("respuestas:combinada", r"(3) Con $a = \log_2 x$"), ("respuestas:combinada", r"Igualdad si $a = b = 4$")])
V.ok(cero(lg2(16) * lg2(16) - 16) and cero(lg2(16) - 4) and cero(lg2(xp).subs(xp, 16) - 4),
     "combinada (3): en x = y = 16, log₂ x · log₂ y = 4·4 = 16",
     en=("respuestas:combinada", r"Máximo \M{\log_2 16 \cdot \log_2 16 = 4 \cdot 4 = 16}"))
# Usa de verdad las dos ideas: la condición logarítmica fija el producto 256, y la cota depende de ese 256 (no de 8)
V.ok(sp.solve(sp.diff(xp + 8 / xp, xp), xp) == [2 * sp.sqrt(2)] and sp.simplify((xp + 8 / xp).subs(xp, 2 * sp.sqrt(2)) - 2 * sp.sqrt(8)) == 0
     and abs(float(2 * sp.sqrt(8)) - 5.656854) < 1e-6 and 2 * sp.sqrt(8) != 32,
     "combinada, «Si se obtuvo xy = 8»: con xy = 8 el mínimo de x + y sería 2√8 ≈ 5.66, no 32",)
V.ok(not clave_de_algun_oficial(32) and not clave_de_algun_oficial(sp.Rational(1, 8)) and not clave_de_algun_oficial(16),
     "combinada: las respuestas 32, 1/8 y 16 no son la clave de ningún oficial (la del oficial es 1)")

# ---- Inversa (e): E(b) = 4 log_b √2 − ½ log_b 3 + log_b(√3/2) ------------------------------------
def E_de(base):
    return 4 * lb(sp.sqrt(2), base) - R(1, 2) * lb(3, base) + lb(sp.sqrt(3) / 2, base)


V.ok(sp.simplify(sp.expand_log(4 * lb(sp.sqrt(2), bp) - 2 * lb(2, bp), force=True)) == 0
     and sp.simplify(sp.expand_log(lb(sp.sqrt(3) / 2, bp) - (R(1, 2) * lb(3, bp) - lb(2, bp)), force=True)) == 0,
     "inversa: 4 log_b √2 = 2 log_b 2 y log_b(√3/2) = ½ log_b 3 − log_b 2 (para toda base b > 0)",
     en=[("respuestas:inversa", r"\M{4\log_b \sqrt{2} = 4 \cdot \dfrac{1}{2}\log_b 2 = 2\log_b 2}"),
         ("respuestas:inversa", r"\M{\log_b \dfrac{\sqrt{3}}{2} = \dfrac{1}{2}\log_b 3 - \log_b 2}")])
V.ok(sp.simplify(E_de(bp) - lb(2, bp)) == 0 and cero(E_de(2) - 1) and all(cero(E_de(bv) - lb(2, bv)) for bv in (3, 10, R(1, 2), 16, sp.sqrt(5))),
     "inversa: E(b) = log_b 2 para toda base b > 0, b ≠ 1 (simbólico y en b = 2, 3, 10, 1/2, 16, √5); E(2) = 1, el valor del problema original",
     en=[("respuestas:inversa", r"\Ini{E(b)}"), ("respuestas:inversa", r"\Sig{= \log_b 2}")])
V.ok(cero(E_de(2) - 1) and cero(lg2(2) - 1),
     "inversa: con b = 2, E(2) = log₂ 2 = 1, el valor del problema original",
     en=("respuestas:inversa", r"Con $b = 2$"))
V.ok(sp.solve(sp.Eq(lb(2, bp), R(1, 4)), bp) == [16] and sp.solve(sp.Eq(bp**R(1, 4), 2), bp) == [16] and 2**4 == 16,
     "inversa (1): log_b 2 = 1/4 equivale a b^(1/4) = 2, con solución única b = 16 (b > 0)",
     en=[("respuestas:inversa", r"\M{\log_b 2 = \dfrac{1}{4} \iff b^{1/4} = 2}"), ("respuestas:inversa", r"\M{b = 2^4 = 16}")])
V.ok(cero(E_de(16) - R(1, 4)) and cero(lb(2, 16) - R(1, 4)) and 16**R(1, 4) == 2,
     "inversa (1), comprobación: E(16) = 1/4, pues 16^(1/4) = 2 y log₁₆ 2 = 1/4",
     en=("respuestas:inversa", "Comprobación"))
neg = sp.solveset(lb(2, bp) < 0, bp, sp.Interval.open(0, sp.oo))
V.ok(neg == sp.Union(sp.Interval.open(0, 1)) and all(E_de(bv) < 0 for bv in (R(1, 10), R(1, 2), R(9, 10)))
     and all(E_de(bv) > 0 for bv in (R(11, 10), 2, 16, 1000)),
     "inversa (2): E(b) = log_b 2 < 0 exactamente para 0 < b < 1 (solveset y valores a ambos lados de 1)")
uu = sp.Symbol("uu", real=True)
V.ok(all(sp.diff(bv**uu, uu).subs(uu, 1) > 0 for bv in (R(3, 2), 2, 10)) and all(sp.diff(bv**uu, uu).subs(uu, 1) < 0 for bv in (R(1, 10), R(1, 2), R(9, 10)))
     and all(bv**lb(2, bv) == 2 for bv in (3, R(1, 2), 16)) and all(lb(2, bv) > 0 for bv in (R(3, 2), 2, 10)) and all(lb(2, bv) < 0 for bv in (R(1, 10), R(1, 2), R(9, 10))),
     "inversa (2): b^u es creciente si b > 1 y decreciente si 0 < b < 1; con b^u = 2 > 1 = b^0 resulta u > 0 en el primer caso y u < 0 en el segundo",
     en=[("respuestas:inversa", r"Si $b > 1$, $b^u$ es creciente"), ("respuestas:inversa", r"Si $0 < b < 1$, $b^u$ es decreciente")])
V.ok(cero(lb(2, 2**R(1, 4)) - 4) and sp.solve(sp.Eq(lg2(bp), R(1, 4)), bp) == [2**R(1, 4)] and not cero(lb(2, 2**R(1, 4)) - R(1, 4)),
     "inversa, «Si se obtuvo b = 2^(1/4)»: es la solución de log₂ b = 1/4, y con esa base log_b 2 = 4")
V.ok(not clave_de_algun_oficial(16) and not clave_de_algun_oficial(R(1, 4)),
     "inversa: la respuesta b = 16 no es la clave de ningún oficial (el dato 1/4 es del enunciado)")

V.fin()
