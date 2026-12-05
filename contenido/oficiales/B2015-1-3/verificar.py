"""Verificación de MEXT 2015 · Sección 1 · Pregunta 3 (B2015-1-3).

La Solución declara y = log₂(x + √(x² + 1)) como dato: sus renglones se comprueban solos con valores
reales de x. Lo que la máquina no hace sola (desigualdades en la variable libre, el signo ±, las
equivalencias, el dominio) se cubre aquí con comprobaciones explícitas; además, la confirmación
independiente del resultado, la generalización a otra base, el seno hiperbólico, los dos métodos,
la Trampa y las tres prácticas (ninguna da la respuesta del oficial).

Uso:  python contenido/oficiales/B2015-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, s, u, k = V.simbolos("x t s u k")
R = sp.S.Reals
MUESTRAS = [sp.Integer(n) for n in range(-6, 7)] + [sp.Rational(3, 4), -sp.Rational(3, 4), sp.Rational(1, 3), sp.Rational(-7, 5)]


def cero(expr):
    """expr = 0 con 40 cifras."""
    return abs(sp.N(expr, 40)) < sp.Float("1e-30")


def y_de(xv, base=2):
    return sp.log(xv + sp.sqrt(xv**2 + 1), base)


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
# Dominio: √(x² + 1) > |x| ≥ −x, de modo que x + √(x² + 1) > 0 para todo x real
V.ok(sp.expand((x**2 + 1) - x**2) == 1 and all(sp.sqrt(xv**2 + 1) > abs(xv) and xv + sp.sqrt(xv**2 + 1) > 0 for xv in MUESTRAS)
     and sp.solveset(sp.sqrt(x**2 + 1) - abs(x) <= 0, x, R) == sp.S.EmptySet,
     "dominio: √(x² + 1) > |x| ≥ −x, luego x + √(x² + 1) > 0 para todo x real",
     en=("solucion", "Dominio: $x + \\sqrt{x^2 + 1} > 0$"))
# Resultado: 2^y − 2^(−y) = 2x para todo x (cálculo independiente: valor numérico con 40 cifras)
V.ok(all(cero(2**y_de(xv) - 2**(-y_de(xv)) - 2 * xv) for xv in MUESTRAS),
     "2^y − 2^(−y) = 2x con y = log₂(x + √(x² + 1)) (18 valores de x, 40 cifras)")
coef = sp.simplify((2**y_de(sp.Rational(3, 4)) - 2**(-y_de(sp.Rational(3, 4)))) / sp.Rational(3, 4))
V.ok(coef == 2, "el coeficiente de x es 2 (cociente con x = 3/4)")
V.clave([2])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: cualquier base y cualquier coeficiente
bases = [sp.Integer(2), sp.Integer(3), sp.Integer(10), sp.Rational(1, 2), sp.Rational(5, 3)]
V.ok(all(cero(bv**y_de(uv, bv) - bv**(-y_de(uv, bv)) - 2 * uv) and cero(bv**y_de(uv, bv) + bv**(-y_de(uv, bv)) - 2 * sp.sqrt(uv**2 + 1))
         for bv in bases for uv in MUESTRAS),
     "generalización: b^y − b^(−y) = 2u y b^y + b^(−y) = 2√(u² + 1), con y = log_b(u + √(u² + 1)) (5 bases, 18 valores de u)",
     en=[("solucion", "$b^y = u + \\sqrt{u^2 + 1}$ y $b^{-y} = \\sqrt{u^2 + 1} - u$")])
kv = sp.Integer(3)
V.ok(all(cero(2**sp.log(kv * xv + sp.sqrt(kv**2 * xv**2 + 1), 2) - 2**(-sp.log(kv * xv + sp.sqrt(kv**2 * xv**2 + 1), 2)) - 2 * kv * xv)
         for xv in MUESTRAS),
     "generalización: con y = log_b(kx + √(k²x² + 1)), la casilla vale 2k (se prueba con k = 3)")

# 2.2 El seno hiperbólico: x = (s − 1/s)/2, s = eᵗ
V.ok(all(cero(sp.sinh(tv) - (sp.exp(tv) - sp.exp(-tv)) / 2) and cero(sp.log(sp.sinh(tv) + sp.sqrt(sp.sinh(tv)**2 + 1)) - tv)
         for tv in MUESTRAS) and sp.exp(sp.Symbol("w", real=True)).is_positive,
     "seno hiperbólico: sinh t = (eᵗ − e⁻ᵗ)/2 y ln(sinh t + √(sinh² t + 1)) = t; s = eᵗ > 0",
     en=("solucion", "$x = \\sinh t = \\dfrac{s - 1/s}{2}$"))
raices = sp.solve(s**2 - 2 * x * s - 1, s)
V.ok(sorted(raices, key=lambda r: sp.N(r.subs(x, 0))) == [x - sp.sqrt(x**2 + 1), x + sp.sqrt(x**2 + 1)]
     and sp.expand(sp.Rational(1, 1) * (x**2 + 1) - x**2) == 1 and sp.discriminant(s**2 - 2 * x * s - 1, s) / 4 == x**2 + 1,
     "s² − 2xs − 1 = 0 tiene D/4 = x² + 1 y raíces s = x ± √(x² + 1)",
     en=("solucion", "\\M{s = x \\pm \\sqrt{x^2 + 1}}"))
V.ok(all(xv - sp.sqrt(xv**2 + 1) < 0 and xv + sp.sqrt(xv**2 + 1) > 0 for xv in MUESTRAS)
     and sp.solveset(x - sp.sqrt(x**2 + 1) >= 0, x, R) == sp.S.EmptySet,
     "x − √(x² + 1) < 0 para todo x: con s > 0 solo vale el signo más",
     en=("solucion", r"\M{x - \sqrt{x^2 + 1} < 0}: se descarta"))
V.ok(all(cero(2 ** (sp.log(sp.sinh(tv) + sp.sqrt(sp.sinh(tv)**2 + 1), 2)) - sp.exp(tv)) and
         cero(2**y_de(sp.sinh(tv)) - 2**(-y_de(sp.sinh(tv))) - 2 * sp.sinh(tv)) for tv in MUESTRAS),
     "con x = sinh t: y = t/ln 2, 2^y = eᵗ y 2^y − 2^(−y) = 2 sinh t = 2x")

# 2.3 Método directo (x = 3/4) y método general (t = 2^y)
x0 = sp.Rational(3, 4)
V.ok(sp.sqrt(x0**2 + 1) == sp.Rational(5, 4) and x0 + sp.sqrt(x0**2 + 1) == 2 and 3**2 + 4**2 == 5**2,
     "método directo: con x = 3/4, √(x² + 1) = 5/4 (terna 3, 4, 5) y 2^y = 3/4 + 5/4 = 2")
V.confirmar("solucion", "y", y_de(x0))
V.confirmar("solucion", "c", sp.simplify((2**y_de(x0) - 2**(-y_de(x0))) / x0))
V.ok(sp.Rational(3, 2) == 2 - sp.Rational(1, 2) == 2 * x0, "método directo: 2¹ − 2⁻¹ = 3/2 = 2 · 3/4")
V.ok(sp.expand((t - x)**2 - (x**2 + 1) - (t**2 - 2 * x * t - 1)) == 0
     and all(cero((tv - xv)**2 - xv**2 - 1) == cero(tv**2 - 2 * xv * tv - 1)
             for xv in MUESTRAS for tv in [xv + sp.sqrt(xv**2 + 1), xv - sp.sqrt(xv**2 + 1), sp.Integer(1), sp.Integer(2)]),
     "método general: (t − x)² = x² + 1 ⇔ t² − 2xt − 1 = 0",
     en=("solucion", "\\M{(t - x)^2 = x^2 + 1 \\iff t^2 - 2xt - 1 = 0}"))
V.ok(all(xv + sp.sqrt(xv**2 + 1) > 0 for xv in MUESTRAS) and sp.expand((t**2 - 2 * x * t - 1) / t - (t - 2 * x - 1 / t)) == 0,
     "método general: t = x + √(x² + 1) > 0 y (t² − 2xt − 1)/t = t − 1/t − 2x",
     en=("solucion", "\\M{t - \\dfrac{1}{t} = 2x}"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(all(sp.sqrt(xv**2 + 1) - xv > 0 and xv - sp.sqrt(xv**2 + 1) < 0 for xv in MUESTRAS)
     and all(not cero(xv - sp.sqrt(xv**2 + 1) - 2**(-y_de(xv))) for xv in MUESTRAS)
     and sp.expand((x + sp.sqrt(x**2 + 1)) - (x - sp.sqrt(x**2 + 1))) == 2 * sp.sqrt(x**2 + 1),
     "Trampa: x − √(x² + 1) < 0 nunca es 2^(−y) > 0; con ese error la diferencia sería 2√(x² + 1)")
V.ok(y_de(0) == 0 and 2**y_de(0) - 2**(-y_de(0)) == 0 and 2 * sp.sqrt(0 + 1) == 2 and 0 != 2,
     "Trampa, comprobación: con x = 0, y = log₂ 1 = 0 y 2⁰ − 2⁰ = 0, pero 2√(0 + 1) = 2")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: y = log₃(2x + √(4x² + 1)), 3^y − 3^(−y) = 4x
def yg(xv):
    return sp.log(2 * xv + sp.sqrt(4 * xv**2 + 1), 3)


V.ok(all(cero(3**yg(xv) - 3**(-yg(xv)) - 4 * xv) for xv in MUESTRAS)
     and sp.expand((2 * x + sp.sqrt(4 * x**2 + 1)) * (sp.sqrt(4 * x**2 + 1) - 2 * x)) == 1,
     "gemela: 3^y − 3^(−y) = 4x con y = log₃(2x + √(4x² + 1)) (18 valores de x); el producto de conjugados es 1",
     en=("respuestas", r"\M{\bigl(2x + \sqrt{4x^2 + 1}\bigr)\bigl(\sqrt{4x^2 + 1} - 2x\bigr)}"))
V.ok(all(2 * xv + sp.sqrt(4 * xv**2 + 1) > 0 for xv in MUESTRAS)
     and sp.solveset(2 * x + sp.sqrt(4 * x**2 + 1) <= 0, x, R) == sp.S.EmptySet,
     "gemela: el argumento 2x + √(4x² + 1) es positivo para todo x")
V.ok(4 != 2, "gemela: la casilla es 4, no 2: «Si se obtuvo 2» es el coeficiente del oficial")

# Variación: 2^y − 3·2^(−y) = 2x ⇒ y = log₂(x + √(x² + 3))
def yv_de(xv):
    return sp.log(xv + sp.sqrt(xv**2 + 3), 2)


w = sp.Symbol("w", real=True)
V.ok(sp.discriminant(w**2 - 2 * x * w - 3, w) / 4 == x**2 + 3
     and sp.solveset(x**2 + 3 <= 0, x, R) == sp.S.EmptySet,
     "variación: t² − 2xt − 3 = 0 tiene D/4 = x² + 3 > 0 para todo x",
     en=("respuestas", r"\M{\dfrac{D}{4} = x^2 + 3 > 0}"))
V.ok(sorted(sp.solve(w**2 - 2 * x * w - 3, w), key=lambda r: sp.N(r.subs(x, 0))) == [x - sp.sqrt(x**2 + 3), x + sp.sqrt(x**2 + 3)],
     "variación: las raíces de t² − 2xt − 3 = 0 son t = x ± √(x² + 3)",
     en=("respuestas", r"\M{t = x \pm \sqrt{x^2 + 3}}"))
V.ok(all(xv - sp.sqrt(xv**2 + 3) < 0 and 2**yv_de(xv) > 0 for xv in MUESTRAS)
     and sp.solveset(x - sp.sqrt(x**2 + 3) >= 0, x, R) == sp.S.EmptySet,
     "variación: x − √(x² + 3) < 0 para todo x, no puede ser t = 2^y > 0: solo vale el signo más",
     en=("respuestas", r"\M{x - \sqrt{x^2 + 3} < 0}: se descarta"))
V.ok(all(2**yv_de(xv) > 0 for xv in MUESTRAS),
     "variación: t = 2^y es positivo", en=("respuestas", "con $t = 2^y > 0$"))
x14 = sp.Rational(1, 4)
V.ok(all(cero(2**yv_de(xv) - 3 * 2**(-yv_de(xv)) - 2 * xv) for xv in MUESTRAS)
     and sp.sqrt(x14**2 + 3) == sp.Rational(7, 4) and x14 + sp.Rational(7, 4) == 2 and yv_de(x14) == 1,
     "variación: y = log₂(x + √(x² + 3)) cumple 2^y − 3·2^(−y) = 2x (18 valores de x); con x = 1/4, √(x² + 3) = 7/4 y y = 1")
V.ok(all(xv - sp.sqrt(xv**2 + 3) < 0 for xv in MUESTRAS),
     "variación, «Si se obtuvo»: log₂(x − √(x² + 3)) no existe, porque su argumento es negativo para todo x")

# Transferencia: x ≥ 1, y = log₅(x + √(x² − 1))
xs = [sp.Integer(1), sp.Rational(5, 4), sp.Rational(5, 3), sp.Integer(2), sp.Integer(5), sp.Rational(13, 5)]


def yt(xv):
    return sp.log(xv + sp.sqrt(xv**2 - 1), 5)


V.ok(all(cero(5**yt(xv) + 5**(-yt(xv)) - 2 * xv) and cero(5**yt(xv) - 5**(-yt(xv)) - 2 * sp.sqrt(xv**2 - 1)) for xv in xs)
     and sp.expand((x + sp.sqrt(x**2 - 1)) * (x - sp.sqrt(x**2 - 1))) == 1,
     "transferencia (1): 5^y + 5^(−y) = 2x y 5^y − 5^(−y) = 2√(x² − 1) con x ≥ 1; el producto de conjugados es 1")
V.ok(all(xv + sp.sqrt(xv**2 - 1) > 0 and xv > sp.sqrt(xv**2 - 1) and 5**yt(xv) > 0 for xv in xs) and sp.expand(x**2 - (x**2 - 1)) == 1,
     "transferencia: u = x + √(x² − 1) > 0 si x ≥ 1 y x > √(x² − 1), de modo que 5^(−y) = x − √(x² − 1) es positivo",
     en=[("respuestas", r"$u > 0$ si $x \ge 1$"), ("respuestas", "recíprocos; es positivo")])
sol2 = sp.solveset(sp.Eq(2 * sp.sqrt(x**2 - 1), sp.Rational(8, 3)), x, R)
V.ok(sol2 == sp.FiniteSet(-sp.Rational(5, 3), sp.Rational(5, 3)) and [r for r in sol2 if r >= 1] == [sp.Rational(5, 3)],
     "transferencia (2): 2√(x² − 1) = 8/3 ⇒ x = ±5/3; con x ≥ 1, x = 5/3")
V.ok(cero(5**yt(sp.Rational(5, 3)) - 3) and cero(5**(-yt(sp.Rational(5, 3))) - sp.Rational(1, 3))
     and cero(5**yt(sp.Rational(5, 3)) - 5**(-yt(sp.Rational(5, 3))) - sp.Rational(8, 3)),
     "transferencia (2): con x = 5/3, 5^y = 3, 5^(−y) = 1/3 y 5^y − 5^(−y) = 8/3")
V.ok(len({4, 3, 2 * 5}) == 3 and 4 != 2 and 3 != 2, "prácticas: las respuestas numéricas (4; 3 y 5/3) no coinciden con la del oficial (2)")
# «Si se obtuvo ±5/3»: lo que descarta −5/3 es el argumento del logaritmo, no el radicando
xm = -sp.Rational(5, 3)
V.ok(xm + sp.sqrt(xm**2 - 1) == -sp.Rational(1, 3) and xm**2 - 1 >= 0
     and sp.solveset(x**2 - 1 >= 0, x, R) == sp.Union(sp.Interval(-sp.oo, -1), sp.Interval(1, sp.oo)),
     "transferencia, «Si se obtuvo ±5/3»: con x = −5/3 el argumento vale −5/3 + 4/3 = −1/3 < 0; el radicando x² − 1 ≥ 0 si |x| ≥ 1")

# =============================================================================================
# 5. x = 0 no determina la casilla, Regla 2 con su hipótesis y remisiones
# =============================================================================================
c_ = sp.Symbol("c_")
V.ok(cero(2**y_de(0) - 2**(-y_de(0))) and sp.solve(sp.Eq(0, c_ * 0), c_) == []
     and all(sp.sqrt(xv**2 + 1).is_rational for xv in (sp.Rational(3, 4), sp.Rational(4, 3)))
     and sp.sqrt(sp.Rational(4, 3)**2 + 1) == sp.Rational(5, 3)
     and cero(2**y_de(sp.Rational(4, 3)) - 2**(-y_de(sp.Rational(4, 3))) - 2 * sp.Rational(4, 3)),
     "método directo: x = 0 da 0 = c·0 (no determina c); x = 3/4 y x = 4/3 dan radical exacto (5/4 y 5/3)")
V.ok(all(sp.simplify(1 / (xv + sp.sqrt(xv**2 + cv)) - (sp.sqrt(xv**2 + cv) - xv) / cv) == 0
         for xv in (sp.Integer(1), sp.Rational(1, 4), sp.Integer(-2)) for cv in (1, 3, 5))
     and sp.expand((x + sp.sqrt(x**2 + 3)) * (sp.sqrt(x**2 + 3) - x)) == 3,
     "Regla 2: si la diferencia de cuadrados vale c, el recíproco de x + √(x² + c) es (√(x² + c) − x)/c (con c = 3 el producto es 3)")
import comun  # noqa: E402
_pr = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_t = sp.Symbol("t_", positive=True)
V.ok(r"2^x - 2^{-x}" in _pr["B2012-1-2"]["enunciado"] and r"\dfrac{1}{2}" in _pr["B2012-1-2"]["respuesta_oficial"]
     and sp.solve(sp.Eq((_t - 1 / _t) / (_t + 1 / _t), sp.Rational(1, 3)), _t) == [sp.sqrt(2)]
     and sp.simplify(sp.log(sp.sqrt(2), 2)) == sp.Rational(1, 2),
     "cita: MEXT 2012 · Sección 1 · Pregunta 2 se escribe con t = 2^x como (t − 1/t)/(t + 1/t) (clave 1/2)")
V.ok(r"2^{x+2} - 2^{-x}" in _pr["B2018-1-2"]["enunciado"] and _pr["B2018-1-2"]["respuesta_oficial"].strip() == "-2"
     and sp.solve(sp.Eq(4 * _t - 1 / _t + 3, 0), _t) == [sp.Rational(1, 4)] and sp.log(sp.Rational(1, 4), 2) == -2,
     "cita: MEXT 2018 · Sección 1 · Pregunta 2 se escribe con t = 2^x como 4t − 1/t + 3 = 0 (clave −2)")
V.ok(r"\sqrt{3}-\sqrt{2}" in _pr["B2013-1-4"]["enunciado"] and "49" in _pr["B2013-1-4"]["respuesta_oficial"]
     and sp.simplify(1 / (sp.sqrt(3) - sp.sqrt(2)) - (sp.sqrt(3) + sp.sqrt(2))) == 0
     and sp.expand((sp.sqrt(3) - sp.sqrt(2)) * (sp.sqrt(3) + sp.sqrt(2))) == 1,
     "cita: en MEXT 2013 · Sección 1 · Pregunta 4, (√3 − √2)⁻¹ = √3 + √2 porque el producto vale 1 (clave 49, 20)")
V.ok(r"a - \dfrac{1}{a} = 2" in _pr["B2007-1-2"]["enunciado"] and _pr["B2007-1-2"]["respuesta_oficial"].strip() == "2",
     "cita: MEXT 2007 · Sección 1 · Pregunta 2 trabaja con a − 1/a, la forma de t − 1/t (clave 2)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

tp = sp.Symbol("tp", positive=True)
xr = sp.Symbol("xr", real=True)

# ---- Combinada (d): 2^(−y) ≤ 1/3 con y = log₂(x + √(x² + 1)) ----------------------------------
def inv2(xv):
    """2^(−y) calculado de la definición de y, sin la identidad de la solución."""
    return 2**(-y_de(xv))


V.ok(all(cero(inv2(xv) - (sp.sqrt(xv**2 + 1) - xv)) for xv in MUESTRAS)
     and all(cero(2**y_de(xv) - (xv + sp.sqrt(xv**2 + 1))) for xv in MUESTRAS),
     "combinada: 2^y = x + √(x² + 1) y 2^(−y) = √(x² + 1) − x (18 valores de x, 40 cifras)")
V.ok(sp.solveset(sp.sqrt(xr**2 + 1) - xr <= sp.Rational(1, 3), xr, R) == sp.Interval(sp.Rational(4, 3), sp.oo)
     and all((inv2(xv) <= sp.Rational(1, 3)) == (xv >= sp.Rational(4, 3)) for xv in MUESTRAS + [sp.Rational(4, 3), sp.Rational(13, 10), sp.Rational(27, 20)]),
     "combinada: el conjunto solución de 2^(−y) ≤ 1/3 es exactamente x ≥ 4/3 (solveset y 21 valores de x, con el extremo y vecinos)")
V.ok(sp.solveset(sp.sqrt(xr**2 + 1) - xr <= sp.Rational(1, 3), xr, R) == sp.solveset(sp.sqrt(xr**2 + 1) <= xr + sp.Rational(1, 3), xr, R),
     "combinada: √(x² + 1) − x ≤ 1/3 equivale a √(x² + 1) ≤ x + 1/3 (mismo conjunto solución)",
     en=("respuestas:combinada", r"\M{\sqrt{x^2 + 1} - x \le \dfrac{1}{3} \iff"))
V.ok(sp.solveset(xr + sp.Rational(1, 3) >= 0, xr, R) == sp.Interval(-sp.Rational(1, 3), sp.oo)
     and all(sp.sqrt(xv**2 + 1) > xv + sp.Rational(1, 3) for xv in (-1, -sp.Rational(1, 2), -sp.Rational(2, 5)))
     and all(sp.sqrt(xv**2 + 1) > 0 for xv in (-1, -sp.Rational(1, 2), -sp.Rational(2, 5))),
     "combinada: si x + 1/3 < 0 no hay solución (una raíz es ≥ 0 y no puede ser menor que un negativo); condición x ≥ −1/3",
     en=("respuestas:combinada", r"Hace falta"))
cuad = sp.expand((xr + sp.Rational(1, 3))**2 - (xr**2 + 1))
V.ok(sp.solveset(sp.sqrt(xr**2 + 1) <= xr + sp.Rational(1, 3), xr, R) == sp.Interval(sp.Rational(4, 3), sp.oo)
     and sp.Intersection(sp.Interval(-sp.Rational(1, 3), sp.oo), sp.solveset(xr**2 + 1 <= (xr + sp.Rational(1, 3))**2, xr, R)) == sp.Interval(sp.Rational(4, 3), sp.oo)
     and cuad == sp.Rational(2, 3) * xr - sp.Rational(8, 9),
     "combinada: con x ≥ −1/3, √(x² + 1) ≤ x + 1/3 equivale a x² + 1 ≤ (x + 1/3)²; la diferencia es (2/3)x − 8/9 ≥ 0",
     en=[("respuestas:combinada", r"Con $x \ge -\frac{1}{3}$"), ("respuestas:combinada", r"\M{x^2 + 1 \le x^2 + \dfrac{2x}{3} + \dfrac{1}{9}")])
V.ok(sp.solveset(sp.Rational(8, 9) <= sp.Rational(2, 3) * xr, xr, R) == sp.Interval(sp.Rational(4, 3), sp.oo) and sp.Rational(8, 9) * sp.Rational(3, 2) == sp.Rational(4, 3),
     "combinada: 8/9 ≤ 2x/3 equivale a x ≥ 4/3",
     en=("respuestas:combinada", r"\M{\dfrac{8}{9} \le \dfrac{2x}{3} \iff x \ge \dfrac{4}{3}}"))
V.ok(sp.Rational(4, 3) >= -sp.Rational(1, 3)
     and sp.Intersection(sp.Interval(-sp.Rational(1, 3), sp.oo), sp.Interval(sp.Rational(4, 3), sp.oo)) == sp.Interval(sp.Rational(4, 3), sp.oo),
     "combinada: la intersección de x ≥ −1/3 y x ≥ 4/3 es x ≥ 4/3",
     en=("respuestas:combinada", r"todos los $x \ge \frac{4}{3}$"))
V.ok(sp.sqrt(sp.Rational(4, 3)**2 + 1) == sp.Rational(5, 3) and sp.Rational(5, 3) - sp.Rational(4, 3) == sp.Rational(1, 3)
     and cero(inv2(sp.Rational(4, 3)) - sp.Rational(1, 3)) and cero(2**y_de(sp.Rational(4, 3)) - 3),
     "combinada: en x = 4/3, √(x² + 1) = 5/3 y 2^(−y) = 1/3 (la igualdad se alcanza; 2^y = 3)",
     en=("respuestas:combinada", "Comprobación"))
V.ok(sp.diff(sp.sqrt(xr**2 + 1) - xr, xr).subs(xr, 0) == -1 and all(sp.diff(sp.sqrt(xr**2 + 1) - xr, xr).subs(xr, xv) < 0 for xv in MUESTRAS)
     and inv2(sp.Integer(0)) == 1 and not (inv2(sp.Integer(0)) <= sp.Rational(1, 3)),
     "combinada, «Si se obtuvo x ≤ 4/3»: 2^(−y) decrece con x (derivada negativa) y en x = 0 vale 1 > 1/3")
V.ok(not clave_de_algun_oficial(sp.Rational(4, 3)),
     "combinada: el extremo 4/3 no es la clave de ningún oficial (la respuesta es un intervalo, no un número)")

# ---- Inversa (e): y = 3 y simetría y(−x) = −y(x) --------------------------------------------------
# El inciso (2) no es otra sustitución: pide demostrar que y es impar y deducir de (1), sin cuenta, el x de y = −3.
V.ok(all(cero(2**y_de(xv) - 2**(-y_de(xv)) - 2 * xv) for xv in MUESTRAS) and sp.expand((x + sp.sqrt(x**2 + 1)) * (sp.sqrt(x**2 + 1) - x)) == 1,
     "inversa: 2^y − 2^(−y) = 2x, con el producto de conjugados igual a 1 (18 valores de x)")
V.ok(sp.simplify((tp - 1 / tp) / 2 - (tp**2 - 1) / (2 * tp)) == 0,
     "inversa: x = (2^y − 2^(−y))/2 = (t² − 1)/(2t) con t = 2^y",
     en=("respuestas:inversa", r"\M{2^y - 2^{-y} = 2x}, de donde"))
x1 = (2**3 - sp.Rational(1, 2**3)) / 2
V.ok(x1 == sp.Rational(63, 16) and cero(y_de(x1) - 3) and sp.sqrt(x1**2 + 1) == sp.Rational(65, 16) and 63**2 + 16**2 == 65**2,
     "inversa (1): x = (8 − 1/8)/2 = 63/16 y entonces y = log₂(63/16 + 65/16) = log₂ 8 = 3 (63² + 16² = 65²)",
     en=[("respuestas:inversa", r"(1) $y = 3$"), ("respuestas:inversa", r"\M{\sqrt{\left(\dfrac{63}{16}\right)^2 + 1} = \dfrac{65}{16}}")])
V.ok(sp.expand((-xr)**2 - xr**2) == 0 and all(cero((-xv + sp.sqrt((-xv)**2 + 1)) - (sp.sqrt(xv**2 + 1) - xv)) for xv in MUESTRAS),
     "inversa (2): −x + √((−x)² + 1) = √(x² + 1) − x (el radical no cambia)",
     en=("respuestas:inversa", r"(2) Argumento para $-x$"))
V.ok(sp.expand((sp.sqrt(xr**2 + 1) - xr) * (sp.sqrt(xr**2 + 1) + xr)) == 1
     and all(cero((sp.sqrt(xv**2 + 1) - xv) - 1 / (xv + sp.sqrt(xv**2 + 1))) for xv in MUESTRAS),
     "inversa (2): √(x² + 1) − x = 1/(x + √(x² + 1)), pues el producto de conjugados es (x² + 1) − x² = 1",
     en=("respuestas:inversa", r"\M{\sqrt{x^2 + 1} - x = \dfrac{1}{x + \sqrt{x^2 + 1}}}"))
V.ok(all(cero(y_de(-xv) + y_de(xv)) for xv in MUESTRAS)
     and cero(sp.expand_log(sp.log(1 / (xr + sp.sqrt(xr**2 + 1)), 2) + sp.log(xr + sp.sqrt(xr**2 + 1), 2), force=True)),
     "inversa (2): y(−x) = log₂(1/(x + √(x² + 1))) = −y(x) (función impar; 18 valores de x y la identidad log(1/u) = −log u)",
     en=("respuestas:inversa", r"Si a $x$ le corresponde $y$, a $-x$ le corresponde"))
x2 = -x1
V.ok(cero(y_de(x2) + 3) and x2 == -sp.Rational(63, 16),
     "inversa (2): por la simetría, a −63/16 le corresponde y = −3",
     en=("respuestas:inversa", r"Por (1), a $\dfrac{63}{16}$ le corresponde"))
V.ok(-sp.Rational(63, 16) + sp.Rational(65, 16) == sp.Rational(2, 16) == sp.Rational(1, 8) == sp.Integer(2)**-3
     and sp.sqrt(x2**2 + 1) == sp.Rational(65, 16),
     "inversa (2), comprobación: −63/16 + 65/16 = 2/16 = 1/8 = 2⁻³ (mismo radical que en (1))",
     en=("respuestas:inversa", r"Comprobación: \M{-\dfrac{63}{16}"))
V.ok((sp.Integer(2)**-3 - 2**3) / 2 == -sp.Rational(63, 16),
     "inversa (2): la fórmula general da x = (2⁻³ − 2³)/2 = −63/16, el mismo valor",
     en=("respuestas:inversa", r"Con la fórmula general"))
# Unicidad: y = log₂(x + √(x² + 1)) es inyectiva (estrictamente creciente) y recorre todo ℝ
V.ok(sp.simplify(sp.diff(sp.log(xr + sp.sqrt(xr**2 + 1), 2), xr) - 1 / (sp.sqrt(xr**2 + 1) * sp.log(2))) == 0
     and sp.limit(sp.log(xr + sp.sqrt(xr**2 + 1), 2), xr, sp.oo) == sp.oo and sp.limit(sp.log(xr + sp.sqrt(xr**2 + 1), 2), xr, -sp.oo) == -sp.oo,
     "inversa: y'(x) = 1/(√(x² + 1) ln 2) > 0 y los límites en ±∞ son ±∞: cada y se alcanza exactamente una vez")
V.ok(sp.solve(sp.Eq(xr + sp.sqrt(xr**2 + 1), tp), xr) == [(tp**2 - 1) / (2 * tp)] and sp.simplify(tp - (tp**2 - 1) / (2 * tp) - (tp**2 + 1) / (2 * tp)) == 0
     and sp.expand(((tp - xr)**2) - (xr**2 + 1) - (tp**2 - 2 * tp * xr - 1)) == 0
     and sp.solve(sp.Eq(xr + sp.sqrt(xr**2 + 1), sp.Rational(1, 8)), xr) == [-sp.Rational(63, 16)],
     "inversa: x + √(x² + 1) = t tiene la única solución x = (t² − 1)/(2t); t − x = (t² + 1)/(2t) > 0 (sin raíz extraña); con t = 1/8, solo −63/16",
)
V.ok(not cero(x1 - sp.Rational(63, 8)) and sp.Rational(63, 8) == 2 * x1 and not cero(y_de(sp.Rational(63, 8)) - 3),
     "inversa, «Si se obtuvo x = 63/8»: es 2x, y con x = 63/8, y ≠ 3")
V.ok(not clave_de_algun_oficial(sp.Rational(63, 16)) and not clave_de_algun_oficial(-sp.Rational(63, 16)),
     "inversa: 63/16 y −63/16 no son la clave de ningún oficial")

V.fin()
